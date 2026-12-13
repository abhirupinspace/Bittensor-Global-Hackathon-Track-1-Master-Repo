"""Blocks until the next subnet registration is allowed (network-wide rate limit).

Subnet registration is limited to one per `NetworkRateLimit` blocks across the WHOLE
network (720 on testnet, about 2.4 h). Other teams compete for the same slot.

    python scripts/subnet_slot.py [network]          # prints remaining blocks (0 = open now)
    python scripts/subnet_slot.py test --wait        # sleeps until the slot opens
"""

import asyncio
import sys

import bittensor as bt


async def remaining(client) -> int:
    block = await client.block()
    limit = int(await client.query(("SubtensorModule", "NetworkRateLimit")))
    last = int(await client.query(("SubtensorModule", "LastRateLimitedBlock"), [{"NetworkLastRegistered": None}]))
    return max(0, last + limit - block)


async def main(network: str, wait: bool) -> None:
    async with bt.Subtensor(network) as client:
        while True:
            left = await remaining(client)
            print(f"blocks until subnet registration opens on {network}: {left} (~{left * 12 // 60} min)", flush=True)
            if not wait or left == 0:
                return
            await asyncio.sleep(min(600, max(12, left * 12 - 30)))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    asyncio.run(main(args[0] if args else "test", "--wait" in sys.argv))
