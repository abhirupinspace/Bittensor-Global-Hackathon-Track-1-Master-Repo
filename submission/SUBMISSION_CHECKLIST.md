# Submission checklist (Track 1: Build a Subnet)

Deadline: **Jan 12, 2027, 15:59 UTC+8**. Submit on HackQuest.

| # | Deliverable | Done | Notes |
|---|---|---|---|
| 1 | Project name, one-line description, Track = **Build a Subnet** | [ ] | |
| 2 | Public GitHub repo with clear setup and technical docs | [ ] | README quickstart works on a fresh clone |
| 3 | Working prototype | [ ] | miners and a validator running, `make e2e` green |
| 4 | **Testnet NetUID** | [ ] | written in the README; neurons stay up through Jan 16 |
| 5 | Demo video (≤ 5 min recommended) | [ ] | see DEMO_VIDEO_SCRIPT.md |
| 6 | Short pitch: deck or written GTM | [ ] | PITCH_TEMPLATE.md + GTM_TEMPLATE.md |
| 7 | Pre-existing work disclosure (README and form) | [ ] | README_DISCLOSURE.md |
| 8 | Team roster (1–5 people; one project per person) | [ ] | locks at the deadline |

Final checks:
- [ ] `btcli query metagraph --netuid <N> -n test` shows miners with axons and incentive > 0
- [ ] The validator has set weights recently (`btcli query blocks-since-last-update`)
- [ ] The mechanism doc matches the code (judges check consistency)
- [ ] The repo has no secrets: no `.wallets/`, `.env` or mnemonics committed
