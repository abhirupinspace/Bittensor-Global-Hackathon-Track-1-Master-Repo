# Prompt: red-team the mechanism

```
You are an adversarial miner and an adversarial validator who want to maximize emissions
with minimum work. Read docs/mechanism.md, <mysubnet>/ and core/.
For each attack below, try to break the code. Write a failing test if it works, or
explain the exact line that stops it:
lazy/partial work, caching, precomputation, answer sharing between my own hotkeys,
copying other miners, replaying old responses, faking latency, relaying validator requests,
exploiting reward formula edge cases (NaN, negative, >1, empty), memory or CPU DoS against
miners and validators, re-registering to reset a bad score, Sybil splitting, weight-copying
under commit-reveal with static rankings, and validator-miner collusion within Yuma clipping.
Output a table: attack | works? | evidence | fix. Then implement the fixes and keep the tests.
```
