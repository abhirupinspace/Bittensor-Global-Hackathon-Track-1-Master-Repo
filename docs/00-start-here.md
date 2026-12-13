# 00: Start here

## The 6 steps to a winning submission

1. **Pick a commodity.** What do miners produce that someone would pay for? Run [prompts/01-ideate-subnet.md](../prompts/01-ideate-subnet.md).
2. **Design the mechanism on paper first.** Decide how a validator verifies it *cheaply* and how a miner could cheat. See [05-incentive-design.md](05-incentive-design.md). This is worth 30%.
3. **Build from the template.** `cp -r template mysubnet`, then edit `protocol.py`, `miner.py`, `reward.py` and `validator.py`. See [02-architecture.md](02-architecture.md).
4. **Prove it locally.** Use `make localnet bootstrap`, then the miners, the validator and an e2e test that shows a cheater losing.
5. **Deploy to testnet.** This step is mandatory: you must submit your NetUID. Get testnet TAO early. See [04-testnet-deploy.md](04-testnet-deploy.md).
6. **Package it.** Fill in the demo video, pitch and GTM using the [submission/](../submission/) templates.

## Prerequisites

| Need | Why | Check |
|---|---|---|
| Python 3.10–3.14 | bittensor 11 | `python3 --version` |
| Docker | local chain | `docker info` |
| macOS or Linux (Windows: WSL 2) | validators aren't supported on Windows | |
| Testnet TAO (about 1τ subnet lock + small burns) | testnet deploy | `btcli query balance --coldkey <ss58> -n test` |

## Install

```bash
git clone <this repo> && cd <repo>
make install                # python3 -m venv .venv && pip install -r requirements-dev.txt -e .
source .venv/bin/activate   # puts btcli 11 on PATH
btcli --version             # 11.3.x
```

> If `btcli --version` prints 9.x, a legacy `bittensor-cli` is shadowing it. Run `pip uninstall -y bittensor-cli bittensor-wallet`, then `pip install -U bittensor`.

## First run (localnet)

```bash
make localnet     # docker: ghcr.io/raofoundation/subtensor-localnet:devnet
make bootstrap    # alice funds owner + miners, registers subnet (netuid 2), start-call, registers m1, m2
make miners       # background; logs in .state/m1.log, .state/m2.log
make validator    # foreground; Ctrl-C to stop
```

The validator logs should look like this:

```
round n=512: 2/2 miners passed
uid   1 reward 1.000 ema 0.879
weights set on netuid 2 for 2 uids (0x…)
```

Now watch a cheater lose:

```bash
pkill -f examples.compute_market.miner
CHEAT_FRACTION=0.5 make miner HK=m2 PORT=8092 &   # skips half the rows
make miner HK=m1 PORT=8091 &
make validator                                    # m2 gets 0.000 every round
```

## Timeline (UTC+8)

| When | What |
|---|---|
| Dec 13 – 22 | Checkpoint #2: working prototype |
| Dec 22 – Jan 3 | Holiday break |
| Jan 3 – 11 | Testing and finalization |
| **Jan 12, 15:59** | **Final submission** |
