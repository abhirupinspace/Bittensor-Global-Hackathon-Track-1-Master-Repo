# 07: Judging checklist (Track 1)

The judges are Bitstarter (Paul Bernheim), General Tensor (Pap), Yuma Group (Lindsay Stone), Dendrites SN114 (Aleksander Muszyński), Score SN44 (Max) and Openroboto SN80 (Cameron). They are subnet operators and incubators, so they will read your validator code.

| Criterion | Weight | What convinces them | Where in your repo |
|---|---|---|---|
| **Incentive mechanism design** | **30%** | Attack → defense → evidence table; honest limitations; Yuma/bond reasoning; Sybil and collusion analysis | `docs/mechanism.md` (based on [05](05-incentive-design.md)), unit tests for each attack, e2e cheater test |
| **Technical execution** | **25%** | Live testnet NetUID with incentive flowing; code matches the described mechanism; tests; clean setup | README quickstart, `make e2e`, metagraph screenshot, logs |
| Market relevance & commercial potential | 15% | Who buys the commodity, how big the market is, what the alternatives cost | pitch slides 2–4 |
| Scalability & economic sustainability | 10% | How miners scale out; revenue beyond emissions (fees, buybacks); miner retention | pitch slide 7, `submission/GTM_TEMPLATE.md` |
| Suitability for Bittensor | 10% | Why open competition plus incentives beat a company doing it in-house: verifiable output, diverse hardware, global supply | pitch slide 5 |
| Go-to-market | 10% | First 3 customers by name or type, channels, pricing, mainnet roadmap with dates | `submission/GTM_TEMPLATE.md` |

## Pre-submission self-check

- [ ] `git clone && make install && make test` works on a fresh machine
- [ ] README has the **testnet NetUID**, owner/validator hotkey and miner hotkeys
- [ ] The validator is still running on testnet; `btcli query metagraph --netuid N -n test` shows incentive > 0
- [ ] The mechanism doc has an attack table, each attack with a test
- [ ] The demo video shows: the problem → a live metagraph → a validator round → a cheater getting 0 → the pitch (≤ 5 min)
- [ ] The pre-existing work disclosure is in the README
- [ ] Pitch deck or written GTM is attached
- [ ] Code matches the docs (judges check consistency)
