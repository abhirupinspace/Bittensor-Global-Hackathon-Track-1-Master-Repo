# Prompt: adapt the template

```
Read AGENTS.md, docs/02-architecture.md and docs/mechanism.md.
Copy template/ to <mysubnet>/ and implement the mechanism in docs/mechanism.md:
- protocol.py: pydantic request and response models. Keep them small; derive large inputs from seeds.
- miner.py: a BaseMiner subclass with FastAPI routes using Depends(auth). Key per-validator
  state by caller.hotkey_ss58 and bound its memory.
- reward.py: pure functions returning values in [0,1].
- validator.py: a BaseValidator subclass. evaluate() gives each miner a fresh task, calls
  post_signed and scores the result.
- tests/unit/: one test per attack in the threat model.
- tests/e2e/: an honest miner is rewarded and a cheating miner gets 0 on localnet
  (copy tests/e2e/test_localnet.py).
Use Bittensor 11 APIs only (no Synapse/Axon/Dendrite). Run `make test`, then
`make localnet bootstrap`, and run `make miners EXAMPLE=<mysubnet>` + `make validator EXAMPLE=<mysubnet>`.
Point the copied e2e test at <mysubnet> (module path + cheat knob), run `make e2e`, and fix everything until it is green.
Show me the logs.
```
