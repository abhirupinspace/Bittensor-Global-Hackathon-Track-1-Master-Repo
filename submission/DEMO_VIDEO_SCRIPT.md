# Demo video script (≤ 5 min)

| Time | Show | Say |
|---|---|---|
| 0:00–0:30 | Title slide | Problem, the commodity, and why it matters |
| 0:30–1:15 | Mechanism diagram | Task → commit → challenge → verify → reward; top 3 attacks and their defenses |
| 1:15–2:00 | Terminal: `btcli query metagraph --netuid N -n test` | Live testnet subnet: miners, validator, incentive |
| 2:00–3:00 | Validator logs (side by side with miner logs) | A real round: signed requests, verification, rewards, `weights set` |
| 3:00–3:45 | Start `CHEAT_FRACTION=0.5` miner | The cheater gets 0.000 and its EMA decays: the mechanism works |
| 3:45–4:30 | Pitch slides 7–9 | Economics, GTM, roadmap to mainnet |
| 4:30–5:00 | Repo README | How to run it in 5 commands; team |

Tips: record at 1080p and increase the terminal font size. Pre-run the validator so the weights and incentive are already visible. Keep the narration tight.
