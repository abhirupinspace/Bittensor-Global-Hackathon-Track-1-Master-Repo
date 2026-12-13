#!/usr/bin/env bash
# Run neurons against the testnet subnet in .env.testnet.
#   ./scripts/run_testnet.sh miners      # m1..mN in background, logs in .state/
#   ./scripts/run_testnet.sh validator   # foreground, on the owner hotkey
# EXTERNAL_IP defaults to auto (LAN IP): fine when your validator runs on the same
# network. For outside validators, run miners on a host with a public IP (VPS) and
# set EXTERNAL_IP=<public ip>.
set -euo pipefail
cd "$(dirname "$0")/.."
set -a; source .env.testnet; set +a
export ENV_FILE=.env.testnet
EXAMPLE="${EXAMPLE:-examples.compute_market}"
PY=.venv/bin/python
mkdir -p .state
case "${1:-}" in
  miners)
    N="${N_MINERS:-2}"
    for i in $(seq 1 "$N"); do
      BT_WALLET="$MINER_WALLET" BT_WALLET_HOTKEY="m$i" PORT=$((8090 + i)) EXTERNAL_IP="${EXTERNAL_IP:-auto}" \
        nohup "$PY" -m "$EXAMPLE.miner" > ".state/testnet-m$i.log" 2>&1 &
      echo "m$i -> port $((8090 + i)), log .state/testnet-m$i.log"
    done ;;
  validator)
    BT_WALLET="$OWNER_WALLET" BT_WALLET_HOTKEY="$OWNER_HOTKEY" STATE_PATH=".state/testnet_${EXAMPLE}_scores.json" \
      exec "$PY" -m "$EXAMPLE.validator" ;;
  *) echo "usage: $0 miners|validator"; exit 1 ;;
esac
