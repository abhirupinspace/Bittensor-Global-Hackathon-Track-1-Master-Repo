# Research notes: 2026 Bittensor Global Hackathon, Track 1 (as of 2026-12-13)

## Hackathon
- Page: https://www.hackquest.io/hackathons/2026-Bittensor-Global-Hackathon
- All times UTC+8.
  - Checkpoint #2 (working prototype): Dec 13 – Dec 22. **Live now.**
  - Holiday break: Dec 22 – Jan 3.
  - Phase 4 (finalize): Jan 3 – Jan 11.
  - Final submission: Jan 10 16:00 – **Jan 12 15:59**. The rules say the roster locks at Jan 12 23:59; the two times conflict, so treat 15:59 as the real deadline.
  - Winners announced Jan 16, 2027.
- Track 1 prizes ($11k): 7k / 2k / 1k plus 10 × $100 community prizes. The top 3 also get a Bitstarter incubation fast track.
- Judging weights:

  | Criterion | Weight |
  |---|---|
  | Incentive mechanism | **30%** |
  | Technical execution | **25%** |
  | Market | 15% |
  | Suitability for Bittensor | 10% |
  | Scalability / sustainability | 10% |
  | Go-to-market | 10% |

- Submission:
  - Name, description and track
  - Open-source repo with setup docs
  - Working prototype
  - Demo video
  - **Live subnet on testnet, with its NetUID**
  - Pitch or GTM write-up
- Rules:
  - Teams of 1–5 people, one project per person.
  - Pre-existing work must be disclosed in the README; only new work is judged.
  - Payout in USDC after KYC.
- Judges:

  | Judge | Organization |
  |---|---|
  | Paul Bernheim | Bitstarter |
  | Pap | General Tensor |
  | Lindsay Stone | Yuma Group |
  | Aleksander Muszyński | Dendrites, SN114 |
  | Max | Score, SN44 |
  | Cameron | Openroboto, SN80 |

- Resources:
  - Docs: docs.learnbittensor.org (create-a-subnet, miners, validators, delegation)
  - Code: github.com/raofoundation
  - Community: Telegram https://t.me/+duYu3Ym-dNIwMzFl

## Critical: Bittensor 11 changed the stack (Jul 2026)
- `bittensor==11.3.11` (released 2026-12-10, Python 3.10–3.14) is now a single package: SDK, `btcli` and wallet.
  - `bittensor-cli` and `bittensor-wallet` are legacy. Uninstall them, because they clash over the `btcli` command.
- The code lives in the monorepo RaoFoundation/subtensor, under `sdk/`. The repos `bittensor`, `btcli`, `btwallet` and `bittensor-subnet-template` are **archived**.
- **Removed:**
  - Axon, Dendrite, Synapse, `bt.Tensor`
  - `bt.Config`, `bt.logging`
  - `AsyncSubtensor`, `MockSubtensor`
  - `--wallet.name`-style flags
- **No official v11 subnet template exists.** Most tutorials and LLM knowledge are stale.
- New pattern:
  - The miner is a plain HTTP server (FastAPI) that uses `bt.http_auth.verify`. The header format is `btauth/1`, with nonce-based replay protection (use Redis when running several processes).
  - The validator sends requests with httpx and `bt.http_auth.sign(wallet, method, path, body, receiver_ss58)`.
  - Discovery: miners publish their endpoint with `btcli tx serve-axon`. Validators read `n.axon` ("ip:port") from `sub.subnets.metagraph(netuid=)`.
  - Weights: `bt.set_weights(netuid, {uid: w}, wallet=, hotkey=)` or `sub.execute(bt.SetWeights(netuid=, weights=, mechid=0), wallet)`. It switches to commit-reveal automatically (drand timelock, no reveal transaction).
  - Errors are returned, not raised: check `result.success` / `result.error.code`.
  - Environment variables: `BT_NETWORK`, `BT_WALLET`, `BT_WALLET_HOTKEY`, `BT_WALLET_PASSWORD`.

## Chain ops
- Localnet: `docker run --rm -p 9944:9944 -p 9945:9945 ghcr.io/raofoundation/subtensor-localnet:devnet`
  - Blocks are 0.25 s by default; append `False` for 12 s blocks. Use the `testnet` tag to match testnet.
  - Alice is pre-funded with 1M TAO: `btcli wallet regen-coldkey -w alice --no-password --seed 0xe5be9a5092b81bca64be81d212e7f2f9eba183bb7a90954f7b76361f6edb5c0a`
  - Dev loop: `tx transfer` → `tx register-subnet` (netuid 2) → `tx start-call` → `tx burned-register` (validator, miners) → `query metagraph`.
- Testnet: `wss://test.finney.opentensor.ai:443` (network name `test`).
  - Subnet registration costs about **τ1**, plus small burns for neurons.
  - There is **no faucet**. Testnet TAO comes from Discord or other people, so get it early.
  - Public RPC is limited to about 1 request/s per IP, so validators should cache.
  - Validator permit: top 128 by stake. The stake threshold is 0 on testnet.
- Subnet defaults:

  | Hyperparameter | Default |
  |---|---|
  | tempo | 360 |
  | immunity_period | 4096 |
  | commit-reveal | on, period 1 |
  | yuma3 | off |
  | liquid_alpha | off; requires yuma3 |
  | max_uids | 256 |
  | weights rate limit | 100 blocks |

  - Change a hyperparameter with `btcli sudo set --netuid N --name X --value V`. Each one can change about once per 2 tempos.
- dTAO: each subnet is a TAO/alpha AMM, and its emission share follows the price EMA.
  - The default split is 18% owner / 41% miners / 41% validators. The owner can change it.
  - Miner emission paid to owner hotkeys is burned.
- Mechanisms: up to 2 incentive mechanisms per subnet by default, each with separate weights and bonds (`mechid`). `max_uids × count ≤ 256`.
- Anti-copying toolkit:
  - commit-reveal plus fresh or rotating tasks each epoch
  - yuma3 plus liquid alpha
  - bonds_penalty
  - miner collateral
  - `weights_version` gate
  - `immunity_period > CR_period × tempo`

## Sources
- bittensor.com/docs (llms.txt, llms-full.txt, /docs/migration, guides/{local-development,subnets,mining,validating,signed-requests,mechanisms})
- GitHub API for RaoFoundation
- PyPI
