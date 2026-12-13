# 06: Hyperparameters

Read them all with `btcli query subnet-hyperparameters --netuid N -n test --json`.

Set one with `btcli tx set-hyperparameter --netuid N --name <name> --value <v> -w <owner> -n test`. Two restrictions apply:
- each parameter can change about once every 2 tempos;
- changes are rejected in the last ~10 blocks of a tempo.

| Name | Default | Owner? | Notes |
|---|---|---|---|
| `tempo` | 360 | yes (360–50,400) | Blocks per epoch. Testnet: 360 × 12 s ≈ 72 min |
| `commit_reveal_weights_enabled` | true | yes | Anti weight-copying; the SDK commits through a drand timelock automatically |
| `commit_reveal_period` | 1 | yes (1–100) | In tempos. Keep `immunity_period > period × tempo` |
| `immunity_period` | 4096 | yes | Blocks a new neuron can't be pruned |
| `yuma3_enabled` | false | yes | Newer bond and dividend maths; **required for liquid alpha** |
| `liquid_alpha_enabled` | false | yes | Per-pair bond EMA in `[alpha_low, alpha_high]` (0.7/0.9) |
| `bonds_moving_avg` | 900,000 | yes | Slower means more stable bonds |
| `bonds_penalty`, `bonds_reset_enabled` | | yes | Penalize or reset bonds of validators that diverge from consensus |
| `max_allowed_uids` | 256 | yes | With mechanisms: `max_uids × mechanism_count ≤ 256` |
| `activity_cutoff_factor` | 13,889 | yes | Per-mille of tempo. A validator that hasn't set weights within it is masked |
| `registration_allowed` | true | yes | |
| `network_pow_registration_allowed` | false | yes | |
| `weights_version` | 0 | yes | Validators sending a lower `version_key` are rejected, which forces upgrades |
| `weights_set_rate_limit` | 100 | root | Blocks between weight sets per UID |
| `kappa`, `max_allowed_validators` | | root | |

## Recommended for a hackathon subnet

- Leave commit-reveal on.
- Turn on `yuma3_enabled` and `liquid_alpha_enabled`.
- Keep `immunity_period` at or above 4096, comfortably more than `commit_reveal_period × tempo` (360).
- Set `weights_version` to your `SPEC_VERSION` once the validator logic is final.

## Emission split (dTAO)

- Each subnet is a TAO/alpha AMM, and its emission share follows the EMA of its alpha price.
- Alpha emissions are split 18% owner / 41% miners / 41% validators by default.
- Owners may change the split once a week with `btcli subnets emission`, within these limits: owner ≤ 33%, validators ≤ 50%, miners ≥ 33%.

## Multiple incentive mechanisms

```bash
btcli hparams mechanisms count --netuid N --value 2 -w <owner> -n test
btcli call AdminUtils.sudo_set_mechanism_emission_split \
  --args '{"netuid": N, "maybe_split": [32767, 32768]}' -w <owner> -n test   # u16s summing to 65535
```

- Miners keep one UID across all mechanisms.
- Validators set weights per mechanism: `bt.SetWeights(netuid=N, mechid=1, ...)`.
- The count and the split can each change once per 7,200 blocks, and changing the count resets the split to equal.
- The CLI paths differ between doc pages, so verify them with `btcli --help`.
