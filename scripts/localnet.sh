#!/usr/bin/env bash
# Start a local subtensor chain (Bittensor 11 image lives under ghcr.io/raofoundation).
#   FAST_BLOCKS=1 (default): 0.25s blocks — great for dev; timing logic runs 48x faster.
#   FAST_BLOCKS=0: real 12s blocks — use to test timing-sensitive logic.
#   TAG=devnet|testnet|main  (testnet tag matches the testnet runtime)
set -euo pipefail
NAME="${LOCALNET_NAME:-bt-localnet}"
TAG="${TAG:-devnet}"
FAST="True"; [[ "${FAST_BLOCKS:-1}" == "0" ]] && FAST="False"
docker rm -f "$NAME" >/dev/null 2>&1 || true
docker run -d --name "$NAME" -p 9944:9944 -p 9945:9945 \
  "ghcr.io/raofoundation/subtensor-localnet:${TAG}" "$FAST"
echo "localnet '$NAME' starting on ws://127.0.0.1:9944 (fast_blocks=$FAST). Logs: docker logs -f $NAME"
for i in $(seq 1 60); do
  if btcli query is-fast-blocks --network local >/dev/null 2>&1; then echo "chain is up"; exit 0; fi
  sleep 2
done
echo "chain did not come up in time; check: docker logs $NAME" >&2; exit 1
