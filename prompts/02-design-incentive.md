# Prompt: design the incentive mechanism

```
Read AGENTS.md, docs/05-incentive-design.md and examples/compute_market/.
Our commodity is: <...>.
Write docs/mechanism.md containing:
1. The task: how it is generated (fresh, per-miner, unpredictable), its inputs and outputs.
2. Verification: the exact algorithm and its cost versus the miner's cost. If verification
   is sampled, use a commit-then-challenge design.
3. The reward formula in [0,1], with every input measured or verified by the validator.
4. A threat model table (attack | defense | test that proves it), covering: lazy or partial
   work, caching or precomputation, copying between miners, Sybils, re-registration,
   fake timing, validator weight-copying, validator-miner collusion, relaying, and DoS.
5. Chain settings: commit-reveal, yuma3, liquid alpha, immunity vs reveal window,
   SPEC_VERSION, and the emission split, each with a rationale.
6. Honest limitations and roadmap.
Do not write code yet. Flag any defense that is weak.
```
