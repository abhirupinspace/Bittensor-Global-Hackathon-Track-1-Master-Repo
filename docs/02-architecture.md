# 02: Architecture and adapting the template

## Data flow

```
                 chain (subtensor)
        ┌──────── metagraph: hotkeys, stake, permits, axon "ip:port"
        │                ▲                         ▲
        │ read           │ ServeAxon (miner)       │ SetWeights (validator, commit-reveal)
        ▼                │                         │
  ┌───────────┐  signed HTTP (btauth/1)   ┌────────────────┐
  │ Validator │ ────────────────────────▶ │ Miner (FastAPI)│
  │ httpx     │ ◀──────────────────────── │ verify + policy│
  └───────────┘        JSON response      └────────────────┘
     │ reward() → ScoreBook (EMA) → weights (power-sharpened)
```

## core/: the shared plumbing

| Module | Responsibility |
|---|---|
| `config.py` | `Settings` from env / `ENV_FILE`; `EXTERNAL_IP=auto` → LAN IP |
| `chain.py` | `load_wallet`, `MetagraphCache` (time-gated refresh; public RPC allows about 1 req/s) |
| `auth.py` | `make_auth_dependency(my_hotkey, policy)`: raw-body hash, `raw_path`, sr25519 pinned, 401/403 |
| `client.py` | `HotkeyAuth` (httpx.Auth), `post_signed()` returns `Response(ok, data, latency, error)` with latency measured by the validator |
| `scoring.py` | `ScoreBook`: EMA per (uid, hotkey), prune on re-registration, `weights(power)`, save/load |
| `weights.py` | `set_weights()`: `bt.SetWeights` with `version_key`; logs error code and remediation |
| `miner.py` | `BaseMiner`: FastAPI app, lifespan opens chain, auto `ServeAxon`, `/health` |
| `validator.py` | `BaseValidator`: loop sample → `evaluate()` → EMA → `maybe_set_weights()` (rate-limit aware) |

## Adapting the template (about 30 minutes)

```bash
cp -r template mysubnet
```

1. **`protocol.py`**: define the request and response models, and keep them small. Put large inputs behind a seed (see the compute-market example) or a URL.
2. **`miner.py`**: implement the route. Use `caller = Depends(auth)` when you need the caller's hotkey, for example to key per-validator state.
3. **`reward.py`**: write a pure function that returns a value in [0, 1]. Unit-test it with honest and adversarial inputs.
4. **`validator.py`**: in `evaluate(miners)`, build a fresh task per miner, call `post_signed`, and score the result. Use `asyncio.gather` for fan-out.
5. Run it:

   ```bash
   make miners EXAMPLE=mysubnet
   make validator EXAMPLE=mysubnet
   ```

6. Add a `tests/e2e` case that proves a cheating miner gets less. Judges love this.

### Multi-round protocols

Use a multi-round protocol, like compute_market's commit → challenge, when verification is sampled:

- Keep per-job miner state keyed by `(caller.hotkey_ss58, job_id)`, so one validator can't open another validator's job.
- Bound the memory used by that state.
- Allow one challenge per job.

### Organic traffic (GTM story)

Validators are the gateway: customers call a validator API, and the validator routes each job to top-scoring miners. Make organic requests use **the same format as synthetic ones**, so miners can't tell them apart and serve only the scored traffic well.

### Multiple mechanisms

v11 supports up to 2 incentive mechanisms per subnet by default (`mechid`), each with separate weights and bonds. Pass `mechid=` to `core.weights.set_weights`. See [06-hyperparameters.md](06-hyperparameters.md).
