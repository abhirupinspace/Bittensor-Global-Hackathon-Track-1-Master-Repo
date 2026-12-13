# 03: Localnet

```bash
make localnet                 # fast blocks (0.25s)
FAST_BLOCKS=0 make localnet   # real 12s blocks: test timing-sensitive logic
TAG=testnet make localnet     # runtime matching testnet
make localnet-stop
```

- Image: `ghcr.io/raofoundation/subtensor-localnet:<devnet|testnet|main|sha-…>`
- Endpoint: `ws://127.0.0.1:9944` (network name `local`)
- Subnets 0 and 1 exist at genesis, so your first subnet is **netuid 2**.
- **Alice** has 1,000,000 TAO. Load her key with `btcli wallet regen-coldkey -w alice --no-password --seed 0xe5be9a5092b81bca64be81d212e7f2f9eba183bb7a90954f7b76361f6edb5c0a`. This is a public dev key; never use it outside localnet.
- Fast blocks make anything measured in blocks run 48× faster: tempo, rate limits, immunity, and the commit-reveal window.

## What `make bootstrap` does (scripts/bootstrap_local.sh)

| Step | Command |
|---|---|
| Create wallets in `./.wallets` (unencrypted, throwaway) | `alice`, `owner` (hotkey `validator`), `miners` (hotkeys `m1..mN`) |
| Fund owner and miners | `btcli tx transfer --dest <ss58> --amount-tao 2000 -w alice` |
| Register the subnet; the owner hotkey becomes UID 0 | `btcli tx register-subnet -w owner -H validator` |
| Start emissions | `btcli tx start-call --netuid N -w owner -H validator` |
| Register miners (retried; see MEV Shield note) | `btcli tx burned-register --netuid N -w miners -H m1` |
| Write `.env.local` | `BT_NETWORK=local`, `NETUID`, `BT_WALLET_PATH` |

The script is idempotent: re-running it reuses `NETUID` from `.env.local` and skips miners that are already registered. Use `N_MINERS=4 make bootstrap` for more miners.

## Inspecting state

```bash
btcli query metagraph --netuid 2 -n local
btcli query subnet-hyperparameters --netuid 2 -n local --json
btcli query weights --netuid 2 -n local
```

Reset everything with `make localnet-stop clean-local && make localnet bootstrap`.
