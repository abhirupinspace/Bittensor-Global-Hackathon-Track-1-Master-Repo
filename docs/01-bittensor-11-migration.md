# 01: Bittensor 11 migration (v10 → v11)

In July 2026 Bittensor merged the SDK, `btcli` and the wallet into **one `bittensor` package (v11)**. The code moved to the [RaoFoundation/subtensor](https://github.com/RaoFoundation/subtensor) monorepo (`sdk/`). The old `bittensor`, `btcli`, `btwallet` and `bittensor-subnet-template` repos are **archived**.

Official mapping: https://www.bittensor.com/llms.mdx/docs/migration/content.md

## What was removed, and what replaces it

| v10 | v11 / this repo |
|---|---|
| `class MySynapse(bt.Synapse)` | pydantic models (`template/protocol.py`) |
| `bt.Axon` + `blacklist_fn` / `priority_fn` | FastAPI + `core.auth.make_auth_dependency` (`bt.http_auth.verify` + metagraph policy) |
| `bt.Dendrite` | httpx + `core.client.post_signed` (`bt.http_auth.sign`) |
| `axon.serve(netuid, subtensor)` | `bt.ServeAxon(netuid, ip, port)` / `btcli tx serve-axon` (publishes ip:port only) |
| `metagraph.axons[uid]` | `neuron.axon` → `"ip:port"` or `None` |
| `bt.subtensor(network=...)`, `bt.AsyncSubtensor` | `async with bt.Subtensor("local"\|"test"\|"finney") as client:` |
| `subtensor.metagraph(netuid)` | `await client.subnets.metagraph(netuid=N)` |
| `subtensor.set_weights(...)` | `await client.execute(bt.SetWeights(netuid=, uids=, weights=), wallet)` or `bt.set_weights(...)` |
| `bt.config()`, `add_args` | env vars (`BT_NETWORK`, `BT_WALLET`, `BT_WALLET_HOTKEY`, …): `core/config.py` |
| `bt.logging` | stdlib `logging`: `core/log.py` |
| `MockSubtensor`, `mock=True` | localnet (`make localnet`) |
| `bt.wallet(name=, hotkey=)` | `bt.Wallet(name, hotkey, path)` |
| `--wallet.name x --wallet.hotkey y` | `-w x -H y` |
| `btcli subnets create` | `btcli tx register-subnet` |
| `btcli subnets start` | `btcli tx start-call` |
| `btcli subnets register` | `btcli tx burned-register` |
| `btcli sudo set --param` | `btcli tx set-hyperparameter --name X --value V` |
| `opentensor/subtensor-localnet` image | `ghcr.io/raofoundation/subtensor-localnet:devnet` |

## Gotchas we hit building this repo

- **Transaction failures usually don't raise.** `client.execute` returns an `ExtrinsicResult`, so check `.success`, `.message` and `.error.code`. The exception is `bt.set_weights()`, which raises.
- **Stake fields are `Balance` objects.** Use `n.total_stake.tao`; `float(balance)` raises a `TypeError`.
- **The chain rejects `127.0.0.1` axons** (`serving.rs: is_valid_ip_address`). For local runs, publish your LAN IP (`EXTERNAL_IP=auto`).
- **`burned-register` must go through MEV Shield** (`--no-mev-shield` is refused). On 0.25 s fast blocks the shielded transaction sometimes expires (`ShieldInnerExpired`) or the shield key is momentarily unset. Retry; `bootstrap_local.sh` already does.
- **`btauth/1` signs the percent-encoded path.** Rebuild the path from `scope["raw_path"]`, and hash the *raw* body before parsing JSON. `core/auth.py` does both.
- **Never read the crypto scheme from the request header.** Pin `expected_crypto_type=bt.CRYPTO_SR25519` for standard hotkeys.
- **Transport-level retries replay the same nonce** and get rejected as replays. Retry at the application level instead; `HotkeyAuth` signs a fresh nonce on every attempt.
- **`bt.set_weights()` defaults to `network="finney"`.** Pass the network explicitly, or use `client.execute(bt.SetWeights(...))`.
- **`btcli` flags:** most commands take `-y` (skip prompts) but `wallet create` does not. Check `btcli <group> <cmd> --help`.
- **Legacy `bittensor-cli` shadowing `btcli`:** `pip uninstall -y bittensor-cli bittensor-wallet`.
- **Owner-hotkey miners:** miner emission paid to the owner's hotkeys is burned. Mine from a different coldkey, and validate with the owner hotkey (it always gets a permit).
