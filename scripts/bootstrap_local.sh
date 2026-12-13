#!/usr/bin/env bash
# One-shot local subnet: wallets -> funding -> subnet -> start -> register miners.
# Wallets go to ./.wallets (throwaway, unencrypted) so your real ~/.bittensor is untouched.
# Writes the resulting NETUID to .env.local.
set -euo pipefail
cd "$(dirname "$0")/.."

WP="${BT_WALLET_PATH:-$PWD/.wallets}"
NET="${BT_NETWORK:-local}"
N_MINERS="${N_MINERS:-2}"
ALICE_SEED=0xe5be9a5092b81bca64be81d212e7f2f9eba183bb7a90954f7b76361f6edb5c0a  # well-known dev key, localnet only

bt() { btcli "$@" --network "$NET" --wallet-path "$WP"; }
# burned-register must go through MEV Shield; on fast blocks the shield key rotates
# quickly and a submission can expire. Retrying is the documented remedy.
retry() { local t; for t in 1 2 3 4 5 6; do "$@" && return 0; echo "    retry $t..."; sleep 3; done; return 1; }
registered() { bt query metagraph --netuid "$NETUID" --json 2>/dev/null | python3 -c "import json,sys;print(sys.argv[1] in json.load(sys.stdin)['hotkeys'])" "$1" | grep -q True; }
ss58() { python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['ss58Address'])" "$1"; }

echo "==> wallets in $WP"
[[ -f "$WP/alice/coldkey" ]] || btcli wallet regen-coldkey -w alice --no-password --seed "$ALICE_SEED" --wallet-path "$WP" >/dev/null
[[ -f "$WP/owner/coldkey" ]] || btcli wallet create -w owner -H validator --no-password --wallet-path "$WP" </dev/null >/dev/null
[[ -f "$WP/miners/coldkey" ]] || btcli wallet create -w miners -H m1 --no-password --wallet-path "$WP" </dev/null >/dev/null
for i in $(seq 1 "$N_MINERS"); do
  [[ -f "$WP/miners/hotkeys/m$i" ]] || btcli wallet new-hotkey -w miners -H "m$i" --wallet-path "$WP" </dev/null >/dev/null
done

echo "==> funding owner + miners from alice"
[[ -f .env.local ]] && source .env.local
retry bt tx transfer --dest "$(ss58 "$WP/owner/coldkeypub.txt")" --amount-tao 2000 -w alice -y >/dev/null 2>&1
retry bt tx transfer --dest "$(ss58 "$WP/miners/coldkeypub.txt")" --amount-tao 200 -w alice -y >/dev/null 2>&1

NETUID="${NETUID:-}"
if [[ -z "$NETUID" ]]; then
  echo "==> registering subnet (owner hotkey becomes UID 0 = our validator)"
  OUT=$(bt tx register-subnet -w owner -H validator -y --json)
  NETUID=$(python3 -c "import json,sys;print(json.loads(sys.argv[1])['data']['netuid'])" "$OUT")
  echo "    netuid = $NETUID"
  echo "==> starting emissions (start-call)"
  bt tx start-call --netuid "$NETUID" -w owner -H validator -y >/dev/null
else
  echo "==> reusing NETUID=$NETUID"
fi

echo "==> registering $N_MINERS miners (separate coldkey: owner-hotkey miner emission is burned)"
for i in $(seq 1 "$N_MINERS"); do
  HK=$(ss58 "$WP/miners/hotkeys/m${i}pub.txt")
  if registered "$HK"; then echo "    m$i already registered"; continue; fi
  retry bt tx burned-register --netuid "$NETUID" -w miners -H "m$i" -y >/dev/null 2>&1
  echo "    m$i registered"
done

cat > .env.local <<EOT
BT_NETWORK=$NET
NETUID=$NETUID
BT_WALLET_PATH="$WP"
EOT
echo "==> done. metagraph:"
bt query metagraph --netuid "$NETUID" 2>/dev/null | head -20 || true
echo
echo "Next: make miners  (terminal 1)   make validator  (terminal 2)"
