# Bittensor Global Hackathon 2026: Track 1 Master Repo

**A starter kit for building a subnet on Bittensor 11.** It includes a working template, a full example subnet, docs, submission templates and prompts for AI coding agents.

> ⚠️ **Bittensor 11 (released July 2026) removed `Axon`, `Dendrite` and `Synapse`.** The classic `bittensor-subnet-template` is archived and does not run on current `bittensor`. Most tutorials, and most LLM answers, still teach the old API. This repo targets v11 (`bittensor==11.3.11`): a plain FastAPI miner, an httpx validator, `btauth/1` signed requests, and `bt.SetWeights`. See [docs/01-bittensor-11-migration.md](docs/01-bittensor-11-migration.md).

| | |
|---|---|
| Hackathon | [2026 Bittensor Global Hackathon](https://www.hackquest.io/hackathons/2026-Bittensor-Global-Hackathon) |
| Track | **Build a Subnet**: $11k prize pool plus a Bitstarter incubation fast track for the top 3 |
| Final deadline | **Jan 12, 2027, 15:59 UTC+8** (see [hackathon info](docs/09-hackathon-info.md)) |
| Must submit | Repo, demo video, **live testnet NetUID**, pitch/GTM |
| Judging | Incentive mechanism **30%**, technical execution **25%**, market 15%, Bittensor fit 10%, scalability 10%, GTM 10% |
| ⚠️ Register early | Testnet allows **one new subnet per 720 blocks (~2.4 h) network-wide**, and every team races for the same slots. Get testnet TAO and register **now**, not on deadline day: `python scripts/subnet_slot.py test` |

## What's inside

```
core/                     reusable Bittensor 11 building blocks (~400 LOC)
  config.py               env-based settings (BT_NETWORK, NETUID, BT_WALLET, ...)
  chain.py                wallet loading + cached metagraph
  auth.py                 btauth/1 FastAPI dependency + caller policy (replaces Axon blacklist)
  client.py               hotkey-signed httpx calls (replaces Dendrite)
  scoring.py              EMA score book, hotkey-change resets, persistence
  weights.py              bt.SetWeights (auto commit-reveal)
  miner.py / validator.py BaseMiner (FastAPI) / BaseValidator (query → reward → EMA → weights)
template/                 blank subnet: copy it and replace the task
examples/compute_market/  full example: verifiable compute marketplace (Merkle commit → challenge)
scripts/                  localnet, local bootstrap, testnet deploy, run on testnet
tests/                    unit tests (no chain) + e2e on a local chain
docs/                     guides (start at docs/00-start-here.md)
submission/               checklist, pitch, GTM, demo video script, README disclosure
prompts/                  prompts to paste into Claude Code / Cursor / Codex
AGENTS.md                 context for AI coding agents (v11 rules)
```

## Quickstart (about 5 minutes, needs Docker and Python 3.10–3.14)

```bash
make install            # .venv + pip install (bittensor 11 includes btcli)
make test               # unit tests, no chain needed
make localnet           # local subtensor in Docker (0.25s blocks)
make bootstrap          # wallets + subnet + 2 miners -> .env.local
make miners             # 2 compute-market miners in the background
make validator          # validator: queries, verifies, sets weights
make e2e                # honest miner rewarded, lazy miner zeroed, on a real chain
```

Use the blank template instead: `make miners EXAMPLE=template` and `make validator EXAMPLE=template`.

Ship to testnet: [docs/04-testnet-deploy.md](docs/04-testnet-deploy.md)
```bash
OWNER_WALLET=<your wallet> OWNER_HOTKEY=<hotkey> PASSWORD_FLAG=--macos-password make testnet-deploy
make testnet-miners && make testnet-validator
```

## Example: compute marketplace subnet

The validator gives each miner its own random seed. The miner derives matrices A and B from the seed, computes C = A·B mod p, and **commits** to a Merkle root over C's rows. Only after that commitment does the validator **challenge** 8 random rows. It checks each one in O(n²) and verifies its Merkle proof, then scores correct miners by measured latency.

- A miner that skips a fraction f of the work survives one round with probability (1−f)⁸.
- Copying another miner's answer fails, because every miner has a unique seed.
- Precomputation is impossible because the seeds are fresh each round.

Full threat model: [examples/compute_market/README.md](examples/compute_market/README.md).

## Live testnet deployment of the example

| Network | NetUID | Owner/validator hotkey | Miners |
|---|---|---|---|
| testnet | _see [docs/04-testnet-deploy.md](docs/04-testnet-deploy.md#reference-deployment)_ | | |

## Docs

0. [Start here](docs/00-start-here.md)
1. [Bittensor 11 migration (read this first if you know v10)](docs/01-bittensor-11-migration.md)
2. [Architecture & adapting the template](docs/02-architecture.md)
3. [Localnet](docs/03-localnet.md)
4. [Testnet deploy](docs/04-testnet-deploy.md)
5. [Incentive design & anti-gaming checklist](docs/05-incentive-design.md)
6. [Hyperparameters](docs/06-hyperparameters.md)
7. [Judging checklist](docs/07-judging-checklist.md)
8. [Troubleshooting](docs/08-troubleshooting.md)
9. [Hackathon info (dates, rules, judges)](docs/09-hackathon-info.md)

## Using an AI coding agent

Point your agent at [AGENTS.md](AGENTS.md) (Claude Code reads `CLAUDE.md`, which points there). It pins the v11 rules so the agent doesn't generate Synapse code. Ready-made prompts are in [prompts/](prompts/).

## Pre-existing work disclosure

The hackathon requires disclosure. If you fork this repo, keep this section and state which parts you built during the hackathon. Template: [submission/README_DISCLOSURE.md](submission/README_DISCLOSURE.md).

## License

MIT
