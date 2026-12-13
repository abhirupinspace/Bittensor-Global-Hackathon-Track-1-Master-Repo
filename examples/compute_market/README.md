# Example: Verifiable Compute Marketplace (easy version)

**Commodity:** verified dense compute (modular matrix multiplication), delivered by the miners that are fastest and honest.

**Customers (roadmap):** batch jobs that need cheap, verifiable FLOPs. Verifiable compute is also the building block for verifiable inference.

## Protocol

```
Validator                                   Miner
---------                                   -----
seed_i ← random 128 bit (per miner)
n ← random {256..1024} (same for the round)
POST /compute {job_id, seed_i, n, p} ─────▶ A,B = SHAKE256(seed_i‖"A"/"B") mod p
                                            C = A·B mod p   (float64 BLAS is exact here)
                 ◀───────────────────────── {merkle_root over rows of C}
rows ← 8 random indices (chosen AFTER commit)
POST /challenge {job_id, rows} ───────────▶ open rows + Merkle proofs (one challenge per job)
                 ◀───────────────────────── {openings}
verify: row_i == A[i]·B mod p   (O(n²) each)
        Merkle proof → root
reward = 0                                     if any check fails or times out
       = 0.3 + 0.7 · fastest/latency           otherwise (latency measured by validator)
EMA (α=0.1) per (uid, hotkey) → weights ∝ ema² → SetWeights (commit-reveal)
```

- Spec: `task.py`. It is language-neutral: SHAKE-256 → little-endian u32 → mod p. Leaves are `sha256(0x00‖row_le_u32)` and nodes are `sha256(0x01‖L‖R)`; an odd node is duplicated.
- `p = 65521`. Every partial sum stays below 2⁵³ for n ≤ 1024, so miners can use fast float64 BLAS or a GPU and still get exact results.

## Why it's robust

See the attack table in [docs/05-incentive-design.md](../../docs/05-incentive-design.md#worked-example-compute_market). Summary:

- **Lazy miner.** A miner that skips a fraction f of the rows is caught with probability 1 − (1−f)⁸ per round. At f = 0.5 that is 99.6%, and the EMA keeps it near zero.
- **Copying.** Seeds are unique per miner, so a copied answer fails verification.
- **Precomputation.** Seeds are fresh and `n` is random each round.
- **Fake speed.** Latency comes from the validator's clock.
- **Sybils.** Each hotkey must do the full job, and power-2 weighting favors one strong miner over N weak ones.

## Try the attacks

```bash
CHEAT_FRACTION=0.5 make miner HK=m2 PORT=8092   # lazy: reward 0.000
make e2e                                        # asserts honest > 0, lazy == 0
```

## How miners compete

- GPU matmul (cuBLAS float64, or split int8/fp16 schemes with exact reconstruction).
- Lower network latency, by running close to validators.
- Faster Merkle hashing, using native code.

## Limits and roadmap

| Limit | Next step |
|---|---|
| Latency favors miners close to the validator | Multi-region validators; score throughput on bigger batched jobs |
| Matmul is one narrow workload | Generic verifiable jobs: hash-chains, proof generation, inference with sampled logit checks |
| Synthetic demand only | Validator gateway API: customers submit jobs, validators route them to top miners, and organic jobs are indistinguishable from synthetic ones |
| Static speed rankings weaken commit-reveal | Rotate workload types per epoch so the rankings move |
