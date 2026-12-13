#!/usr/bin/env bash
# Deploy a subnet on Bittensor TESTNET and register miners. Writes .env.testnet.
#
#   OWNER_WALLET=mywallet OWNER_HOTKEY=default ./scripts/testnet_deploy.sh
#
# Coldkey-signed steps (register-subnet, start-call, transfer) need the owner's
# coldkey password. On macOS, add PASSWORD_FLAG=--macos-password for a native dialog,
# or set BT_WALLET_PASSWORD_FILE. Reuse an existing subnet with NETUID=<n>.
set -euo pipefail
cd "$(dirname "$0")/.."

OWNER_WALLET="${OWNER_WALLET:?set OWNER_WALLET (coldkey that owns the subnet)}"
OWNER_HOTKEY="${OWNER_HOTKEY:-default}"           # becomes UID 0 = your validator
MINER_WALLET="${MINER_WALLET:-${OWNER_WALLET}_miners}"  # MUST differ from owner coldkey
N_MINERS="${N_MINERS:-2}"
MINER_FUND_TAO="${MINER_FUND_TAO:-2}"
WP="${BT_WALLET_PATH:-$HOME/.bittensor/wallets}"
PASSWORD_FLAG="${PASSWORD_FLAG:-}"
NET=test

bt() { btcli "$@" --network "$NET" --wallet-path "$WP"; }
ss58() { python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['ss58Address'])" "$1"; }
retry() { local t; for t in 1 2 3 4; do "$@" && return 0; echo "    retry $t..."; sleep 6; done; return 1; }

OWNER_CK=$(ss58 "$WP/$OWNER_WALLET/coldkeypub.txt")
echo "==> owner $OWNER_WALLET ($OWNER_CK), hotkey $OWNER_HOTKEY"
echo "    balance: $(bt query balance --coldkey "$OWNER_CK" 2>/dev/null | tail -1)"
echo "    subnet registration cost: $(bt query subnet-registration-cost --json 2>/dev/null | tail -1)"

NETUID="${NETUID:-}"
if [[ -z "$NETUID" ]]; then
  if [[ "${YES:-0}" != "1" ]]; then
    read -r -p "Register a NEW testnet subnet now (spends the cost above)? [y/N] " ok
    [[ "$ok" == "y" ]] || { echo "aborted"; exit 1; }
  fi
  # Registration is rate limited network-wide (1 per 720 blocks on testnet).
  # WAIT_FOR_SLOT=1 sleeps until the window opens, then keeps retrying (other teams race for it).
  for attempt in $(seq 1 "${REGISTER_ATTEMPTS:-1}"); do
    [[ "${WAIT_FOR_SLOT:-0}" == "1" ]] && .venv/bin/python scripts/subnet_slot.py test --wait
    if OUT=$(bt tx register-subnet -w "$OWNER_WALLET" -H "$OWNER_HOTKEY" -y --json $PASSWORD_FLAG); then break; fi
    echo "register-subnet failed (attempt $attempt):"; echo "$OUT" | grep -E '"message"|"code"' | head -2
    [[ "$attempt" == "${REGISTER_ATTEMPTS:-1}" ]] && exit 1
    sleep 12
  done
  NETUID=$(python3 -c "import json,sys;print(json.loads(sys.argv[1])['data']['netuid'])" "$OUT")
  echo "==> registered NETUID=$NETUID"
  echo "NETUID=$NETUID" > .env.testnet   # save early in case later steps fail
  bt tx start-call --netuid "$NETUID" -w "$OWNER_WALLET" -H "$OWNER_HOTKEY" -y $PASSWORD_FLAG \
    || echo "    start-call failed (may need to wait for the start schedule): btcli query subnet-start-schedule --netuid $NETUID -n test"
fi

echo "==> miner wallet $MINER_WALLET (separate coldkey: miner emission to owner hotkeys is burned)"
[[ -f "$WP/$MINER_WALLET/coldkey" ]] || btcli wallet create -w "$MINER_WALLET" -H m1 --no-password --wallet-path "$WP" </dev/null >/dev/null
for i in $(seq 1 "$N_MINERS"); do
  [[ -f "$WP/$MINER_WALLET/hotkeys/m$i" ]] || btcli wallet new-hotkey -w "$MINER_WALLET" -H "m$i" --wallet-path "$WP" </dev/null >/dev/null
done
MINER_CK=$(ss58 "$WP/$MINER_WALLET/coldkeypub.txt")
BAL=$(bt query balance --coldkey "$MINER_CK" --json 2>/dev/null | python3 -c "import json,sys,re;print(float(re.sub('[^0-9.]','',str(json.load(sys.stdin)))))" || echo 0)
if python3 -c "import sys;sys.exit(0 if float('$BAL') < 1 else 1)"; then
  echo "    funding $MINER_FUND_TAO TAO -> $MINER_CK"
  bt tx transfer --dest "$MINER_CK" --amount-tao "$MINER_FUND_TAO" -w "$OWNER_WALLET" -y $PASSWORD_FLAG >/dev/null
fi

registered() { bt query metagraph --netuid "$NETUID" --json 2>/dev/null | python3 -c "import json,sys;print(sys.argv[1] in json.load(sys.stdin)['hotkeys'])" "$1" | grep -q True; }
for i in $(seq 1 "$N_MINERS"); do
  HK=$(ss58 "$WP/$MINER_WALLET/hotkeys/m${i}pub.txt")
  if registered "$HK"; then echo "    m$i already registered"; continue; fi
  echo "    burn: $(bt query burn --netuid "$NETUID" 2>/dev/null | tail -1)"
  retry bt tx burned-register --netuid "$NETUID" -w "$MINER_WALLET" -H "m$i" -y >/dev/null
  echo "    m$i registered"
done

cat > .env.testnet <<EOT
BT_NETWORK=test
NETUID=$NETUID
BT_WALLET_PATH="$WP"
OWNER_WALLET=$OWNER_WALLET
OWNER_HOTKEY=$OWNER_HOTKEY
MINER_WALLET=$MINER_WALLET
EOT
echo
echo "==> TESTNET NETUID = $NETUID   (saved to .env.testnet)"
echo "    hyperparameters: btcli query subnet-hyperparameters --netuid $NETUID -n test"
echo "    run:  make testnet-miners   then   make testnet-validator"
