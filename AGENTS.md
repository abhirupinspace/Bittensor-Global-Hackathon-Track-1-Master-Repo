# AGENTS.md: rules for AI coding agents in this repo

You are working on a Bittensor subnet for the 2026 Bittensor Global Hackathon, Track 1 (Build a Subnet).

## Hard rules (Bittensor 11)

1. **Bittensor 11 only** (`bittensor==11.3.11`). One package provides the SDK, `btcli` and the wallet. Never add `bittensor-cli` or `bittensor-wallet`.
2. **These no longer exist. Never generate them:**
   - `bt.Synapse`, `bt.Axon`, `bt.Dendrite`, `StreamingSynapse`, `bt.Tensor`
   - `bt.Config`, `bt.logging`
   - `bt.AsyncSubtensor`, `MockSubtensor`, `subtensor.set_weights(...)`
   - `--wallet.name` style flags
3. **Networking** is plain HTTP:
   - **Miners:** FastAPI routes protected by `core.auth.make_auth_dependency`, which wraps `bt.http_auth.verify`. Always pin `expected_crypto_type=bt.CRYPTO_SR25519`, and hash the *raw* body before parsing it.
   - **Validators:** `core.client.post_signed`, which wraps `bt.http_auth.sign`. The request is bound to the receiver hotkey and carries a fresh nonce per attempt.
   - **Discovery:** each neuron's `axon` field (`"ip:port"`) in `client.subnets.metagraph(netuid=...)`. Miners publish it with `bt.ServeAxon`.
4. **Chain access:**
   - Connect with `async with bt.Subtensor(network) as client`.
   - Read with typed calls, e.g. `client.subnets.metagraph(...)` or `client.hyperparameters.weights_rate_limit(netuid)`.
   - Write with intents: `await client.execute(bt.SetWeights(netuid=, uids=, weights=, version_key=), wallet)`. Check `result.success` and `result.error`.
   - `MetagraphNeuron` stake fields are `Balance` objects; use `.tao` for a float.
5. **CLI** uses `btcli tx ...` for transactions and `btcli query ...` for reads, with flags `-w` / `-H` / `--network` / `--wallet-path`. Check flags with `btcli <cmd> --help`; don't guess.
6. **Testing:** there are no mocks in v11. Write unit tests for pure logic and e2e tests on localnet (`make localnet && make bootstrap && make e2e`).
7. **Docs:** when unsure about the API, read https://www.bittensor.com/llms.txt and the page it lists (e.g. `/llms.mdx/docs/migration/content.md`). Don't rely on pre-2026 memory.

## Repo map

- `core/`: shared plumbing. Extend it; don't fork it into examples.
- `template/`: the minimal subnet. Copy it to `mysubnet/` and edit `protocol.py`, `miner.py`, `validator.py` and `reward.py`.
- `examples/compute_market/`: the reference mechanism (commit → challenge → verify).
- Settings come from environment variables or `.env` (see `.env.example`). Local runs use `ENV_FILE=.env.local`.

## Incentive-design rules (judged at 30%)

- Rewards must be in [0, 1] and based only on what the validator can verify itself: ground truth, cheap verification, or latency it measured. Never trust timings or claims the miner reports.
- Use fresh, per-miner, unpredictable tasks, so answers can't be shared, cached or precomputed.
- Commit before challenge whenever verification is sampled.
- The EMA resets when a UID's hotkey changes (`ScoreBook` handles this).
- `WEIGHTS_POWER > 1` makes Sybil copies unprofitable.
- Commit-reveal stops weight-copying only if rankings change within the reveal window. Say so honestly in the docs.

## Workflow

- Run `make test` after each change, and `make e2e` before you claim something works on chain.
- Keep changes small and code minimal. Update the docs when behaviour changes.
