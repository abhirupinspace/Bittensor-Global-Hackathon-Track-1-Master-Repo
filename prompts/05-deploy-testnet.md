# Prompt: deploy to testnet

```
Read docs/04-testnet-deploy.md. Help me deploy to Bittensor testnet.
1. Check the owner coldkey balance and the subnet registration cost (btcli query ...).
   Stop and tell me if I don't have enough testnet TAO.
2. Show me the exact commands before anything spends TAO, and wait for my OK.
3. Run OWNER_WALLET=<w> OWNER_HOTKEY=<h> make testnet-deploy and record the NETUID.
4. Set hyperparameters: commit-reveal on, yuma3 on, liquid alpha on. Verify them with
   btcli query subnet-hyperparameters.
5. Start the miners and the validator (make testnet-miners / testnet-validator) under pm2 or tmux.
6. Verify the miners' axons are published and weights have been set, then put the NetUID
   and hotkeys into the README.
Never print or store mnemonics or passwords.
```
