# 04: Testnet deploy (required for Track 1)

Your submission must include a **live testnet NetUID**. Judges will look it up on chain, checking for registered miners, a validator setting weights, and incentive flowing. Keep your neurons running through judging (Jan 12–16, 2027).

## 0. Get testnet TAO early

There is **no faucet** on testnet; the faucet extrinsic is disabled on real networks. Ask in the hackathon Telegram (https://t.me/+duYu3Ym-dNIwMzFl) or the Bittensor Discord, or ask a teammate. Budget:

| Item | Cost (Dec 2026) |
|---|---|
| Subnet registration (lock) | **τ1.0** (`btcli query subnet-registration-cost -n test`), not refundable |
| Miner / validator registration burn | about τ0.0005 each (`btcli query burn --netuid N -n test`) |
| Fees | small |

**Subnet registration is rate limited network-wide**: one subnet per 720 blocks (about 2.4 h) across all of testnet. Other teams race for the same slot, and a `RateLimitExceeded` / `rate_limited` error means someone else registered recently.
- Check the window with `python scripts/subnet_slot.py test`.
- Register unattended with `WAIT_FOR_SLOT=1 REGISTER_ATTEMPTS=20 YES=1` and a non-interactive password (`PASSWORD_FLAG=--keychain-password` after `btcli wallet keychain save -w <wallet>`, or `BT_WALLET_PASSWORD_FILE`).
- **Register early in the hackathon, not on deadline day.**

## 1. Deploy

```bash
source .venv/bin/activate
btcli config set network test        # optional default
OWNER_WALLET=<coldkey> OWNER_HOTKEY=<hotkey> PASSWORD_FLAG=--macos-password make testnet-deploy
```

`scripts/testnet_deploy.sh`:

1. Shows the owner balance and the subnet registration cost, then asks for confirmation.
2. Registers the subnet with `btcli tx register-subnet`. The owner hotkey becomes **UID 0**, which is your validator and always holds a permit.
3. Starts emissions with `btcli tx start-call`.
4. Creates `<owner>_miners` with hotkeys `m1..mN`. This must be a *separate coldkey*, because miner emission paid to owner hotkeys is burned.
5. Funds that coldkey with `MINER_FUND_TAO` and registers the miners with `burned-register`.
6. Writes `.env.testnet` with `NETUID`, the wallets and the wallet path.

Coldkey password options:
- `PASSWORD_FLAG=--macos-password` opens a native macOS dialog.
- `BT_WALLET_PASSWORD_FILE=/path`
- `btcli wallet keychain save` plus `PASSWORD_FLAG=--keychain-password`

To reuse an existing subnet, prefix the command with `NETUID=<n>`.

## 2. Run the neurons

```bash
make testnet-miners       # m1, m2 in background → .state/testnet-m*.log
make testnet-validator    # owner hotkey, foreground (use tmux/pm2/systemd for long runs)
```

**Reachability.** By default `EXTERNAL_IP=auto` publishes your LAN IP. That works when your own validator runs on the same network, which is enough for the demo. For other validators to reach your miners, run the miners on a VPS with a public IP and set `EXTERNAL_IP=<public ip>`. The chain rejects `127.0.0.1`.

**Long-running processes.** Use pm2 or systemd:

```bash
# pm2 inherits the shell environment at start time
pm2 start scripts/run_testnet.sh --name validator --interpreter bash -- validator
# or simply: tmux new -s validator 'make testnet-validator'
```

## 3. Verify (screenshot this for the demo)

```bash
btcli query metagraph --netuid $NETUID -n test         # miners have axons; incentive > 0 after reveal
btcli query subnet-hyperparameters --netuid $NETUID -n test --json
btcli query weights --netuid $NETUID -n test
btcli query blocks-since-last-update --netuid $NETUID --uid 0 -n test
```

Testnet timing works on 12 s blocks:
- tempo 360 is about 72 minutes;
- the weights rate limit of 100 blocks is about 20 minutes;
- commit-reveal shows weights about 1 tempo after they are committed.

Allow a couple of hours before incentive shows up on chain.

## 4. Recommended hyperparameters for submission

```bash
btcli tx set-hyperparameter --netuid $NETUID --name commit_reveal_weights_enabled --value true -w <owner> -n test
btcli tx set-hyperparameter --netuid $NETUID --name yuma3_enabled --value true -w <owner> -n test
btcli tx set-hyperparameter --netuid $NETUID --name liquid_alpha_enabled --value true -w <owner> -n test
```

See [06-hyperparameters.md](06-hyperparameters.md) for the reasoning behind each one.

## Reference deployment

The compute-market example in this repo is deployed on testnet. The NetUID and hotkeys are listed in the [README](../README.md#live-testnet-deployment-of-the-example).
