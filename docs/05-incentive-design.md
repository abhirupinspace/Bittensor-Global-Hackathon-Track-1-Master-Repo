# 05: Incentive design and anti-gaming (30% of the score)

Judges score "soundness, economic efficiency, and robustness … against gaming, collusion, and adversarial behavior." The strongest submissions **name each attack, explain the defense, and show a test or a log proving the defense works.**

## The core loop

```
validator: task → miner: answer → validator: verify → reward ∈ [0,1]
          → EMA per (uid, hotkey) → weights^power → SetWeights (commit-reveal)
chain:    Yuma Consensus over all validators' weights → incentive (miners) + dividends (validators)
```

## Design checklist

### A. Verifiability
- [ ] The validator can check an answer **far more cheaply** than producing it. Typical routes: ground truth, a cheap verifier (Freivalds, Merkle sampling, proof checking), a reference model, or delayed real-world outcomes.
- [ ] If verification is sampled, the miner **commits before** the validator picks what to sample.
- [ ] Rewards come only from data the validator measured or verified itself. Miner-reported timings, scores or claims are never trusted.

### B. Freshness and uniqueness (anti-caching, anti-copying)
- [ ] Each task is **fresh and unpredictable**, with seeds generated per round, so nothing can be precomputed or replayed.
- [ ] Each miner gets **its own task instance**, so miners can't share answers or run one solver behind N hotkeys for free.
- [ ] Organic requests (from real customers) are indistinguishable from synthetic ones.

### C. Sybil resistance
- [ ] Rewards are not linear in hotkey count. Use `WEIGHTS_POWER > 1` and top-heavy weighting; registration burn adds cost.
- [ ] Every hotkey must do real work per task, which comes from per-miner seeds.
- [ ] Optional: miner collateral (`bt.AddCollateral`, `collateral_lock_share`), with validators ignoring under-collateralized miners.

### D. Validator-side gaming
- [ ] **Weight copying:** keep commit-reveal on. Copiers then see stale weights, which only hurts them if **rankings change within the reveal window**. Static rankings make copying profitable, so add rotating task types or sizes, or continuously improving SOTA targets.
- [ ] Turn on `yuma3_enabled` and `liquid_alpha_enabled`. This makes bonds reward validators who find good miners early.
- [ ] Open-source the validator and make it deterministic given its randomness, so honest validators converge (vtrust).
- [ ] Use `weights_version` to force upgrades when the scoring logic changes (`SPEC_VERSION`).

### E. Miner-side gaming
- [ ] Keep the EMA keyed by hotkey, so a re-registered UID starts at 0 (`ScoreBook`).
- [ ] Timeouts and errors score 0, and an unavailable miner decays.
- [ ] Bound resource use per request (max sizes, per-caller job caches, one challenge per job).
- [ ] Bind requests to the receiver (`btauth/1`), so a miner can't relay a validator's signed request to another miner.

### F. Collusion
- [ ] A validator-miner pair could collude, with the validator over-weighting its own miner. Yuma clipping toward consensus limits this; show the math or a simulation for your subnet.
- [ ] A colluding validator could leak tasks between miners. Per-miner seeds mean a leaked task is useless to anyone else.

### G. Economics
- [ ] The emission split is owner / miners / validators, 18/41/41 by default and changeable once a week by the owner. Justify your choice.
- [ ] Revenue beyond emissions: who pays, for what, and how that value flows to alpha (buybacks, fees, staking).

## Worked example: compute_market

| Attack | Defense | Evidence |
|---|---|---|
| Skip most of the computation | Merkle commitment over all rows, then 8 random rows challenged; P(escape) = (1−f)⁸ | `tests/unit/test_merkle_task.py::test_lazy_miner_fails`, e2e `CHEAT_FRACTION=0.5` → reward 0 |
| Compute only the challenged rows after the challenge | The root was committed first, and rows must match it | `test_correct_rows_but_wrong_root_fails` |
| Copy another miner's result | Per-miner seeds | `test_answer_from_other_seed_fails` |
| Precompute or cache | Fresh 128-bit seeds and a random `n` each round | n/a |
| Report a fake fast `compute_ms` | Latency is measured by the validator's clock | `core/client.py` |
| Sybil with N copies of one GPU | Each hotkey must do the full matmul for its own seed; power-2 weighting | `test_power_sharpens_against_sybils` |
| Re-register to dodge a bad score | Score resets on hotkey change | `test_new_hotkey_on_uid_resets_score` |
| Relay the validator's request to another miner | `btauth/1` receiver binding | `tests/unit/test_auth.py::test_wrong_receiver_rejected` |
| Weight copying | Commit-reveal. Honest caveat: speed rankings are fairly static, so the roadmap adds rotating workloads | docs |

**Limitations** (state them honestly; judges reward candor):
- Latency includes network distance, which favors miners close to the validator. Mitigations: multiple geographically spread validators, and scoring throughput on larger tasks.
- Matmul is a narrow workload. The roadmap generalizes it to verifiable jobs: hash-chains, ZK-friendly proofs, and inference with logit spot-checks.

## Ideas by Track 1 theme

| Theme | Cheap verification idea |
|---|---|
| ML training | Validator evaluates checkpoints on a held-out set; commit to a gradient hash, spot-check steps |
| Inference | Logit/top-k spot-checks against a reference model on sampled tokens; timelocked responses |
| Storage | Proof-of-retrievability: random chunk challenges against committed Merkle roots |
| Data curation | Dedup via MinHash, quality via held-out model gain, poisoning via canaries |
| Predictions | Score against delayed ground truth (Brier/CRPS); commit forecasts via timelock before resolution |
| Privacy/ZK | Verify SNARK proofs on chain-cheap verifiers; reward proving speed |
| Cross-chain | Miners relay headers or events; validators verify light-client proofs; slash via collateral |
