# Prompt: pre-submission review

```
Act as a Track 1 judge. Read docs/07-judging-checklist.md and submission/SUBMISSION_CHECKLIST.md,
then audit the whole repo:
1. Score each criterion out of 10 using the official weights and explain each score.
2. List inconsistencies between docs/mechanism.md and the code.
3. Follow the README quickstart literally on a fresh venv and report every failure.
4. Check that the testnet NetUID in the README exists and shows incentive
   (btcli query metagraph --netuid N -n test).
5. Check for secrets (wallets, .env, mnemonics) in git.
6. Give the top 5 fixes ranked by score impact per hour of work.
```
