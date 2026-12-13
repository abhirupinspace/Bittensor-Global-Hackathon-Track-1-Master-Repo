# 08: Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `AttributeError: module 'bittensor' has no attribute 'Synapse'/'axon'/'dendrite'` | v10 code on v11 | See [01-bittensor-11-migration.md](01-bittensor-11-migration.md) |
| `btcli --version` shows 9.x | Legacy `bittensor-cli` installed | `pip uninstall -y bittensor-cli bittensor-wallet && pip install -U bittensor` |
| `No such option: -y` | Not every command takes `-y` (e.g. `wallet create`) | `btcli <cmd> --help` |
| `error[expired] … ShieldInnerExpired` on `burned-register` | MEV-shielded transaction expired (common on fast blocks) | Retry |
| `MEV shield is not active (MevShield.NextKey is unset)` | Shield key is rotating | Retry in a few seconds |
| `burned_register must be submitted MEV-shielded` | You passed `--no-mev-shield` | Remove the flag |
| Miner gets HTTP 500, `float() argument must be … not 'Balance'` | Stake is a `Balance` object | Use `.tao` (already fixed in `core/auth.py`) |
| Miner 401 `BadSignature` | Path or body mismatch: decoded path, re-serialized JSON, or wrong crypto type | Use `core.auth` / `core.client` unchanged; hash raw bytes |
| Miner 401 `WrongReceiver` | Request signed for another hotkey; stale metagraph after re-registration | Refresh the metagraph |
| Miner 401 `StaleRequest` | Clock skew > 2 s or request older than 10 s | Sync NTP; reduce queueing |
| Miner 401 `ReplayedRequest` | Transport-level retry resent the same nonce | Retry at application level (new signature) |
| Miner 403 | Caller has no validator permit or too little stake | Validator needs a permit (owner UID always has one) or stake; or set `REQUIRE_VALIDATOR_PERMIT=0` locally |
| `serve-axon` fails | `127.0.0.1` rejected; serving rate limit | `EXTERNAL_IP=auto` / public IP; wait `serving_rate_limit` blocks |
| Validator: "no miners with a published axon yet" | Miners not started, or metagraph cache stale | Start miners; `METAGRAPH_REFRESH_SECONDS=5` locally |
| `set_weights rejected … IncorrectWeightVersionKey` | Chain `weights_version` > your `SPEC_VERSION` | Update code / `SPEC_VERSION` |
| `NotEnoughStakeToSetWeights` | Below `StakeThreshold` (mainnet about 1000τ) | Stake or childkey; testnet threshold is 0 |
| Weight set "skipped" repeatedly | Rate limit (100 blocks) | Expected; about 20 min on testnet |
| Incentive still 0 after setting weights | Commit-reveal delay (about 1 tempo) | Wait about 72 min on testnet |
| Public RPC errors / 429 | Rate limit about 1 req/s/IP | Raise `METAGRAPH_REFRESH_SECONDS`; run your own lite node |
| `.env.local: Global: command not found` | Unquoted path with spaces | Quote values (scripts already do) |
| `register-subnet` → `RateLimitExceeded` / `rate_limited` | Network-wide limit: 1 subnet per 720 blocks; someone registered recently | `python scripts/subnet_slot.py test`; `WAIT_FOR_SLOT=1 REGISTER_ATTEMPTS=20` |
