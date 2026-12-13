"""Chain helpers: wallet loading and a periodically refreshed metagraph.

Bittensor 11: one `bt.Subtensor` class; use it as an async context manager and
call typed reads such as `client.subnets.metagraph(netuid=...)`.
Public RPC endpoints are rate limited (~1 req/s/IP), so cache reads.
"""

from __future__ import annotations

import asyncio
import logging
import time

import bittensor as bt

from .config import Settings

log = logging.getLogger(__name__)


def load_wallet(settings: Settings) -> bt.Wallet:
    return bt.Wallet(name=settings.wallet_name, hotkey=settings.wallet_hotkey, path=settings.wallet_path)


def hotkey_ss58(wallet: bt.Wallet) -> str:
    return wallet.hotkey.ss58_address


class MetagraphCache:
    """Holds the latest metagraph; refresh() is cheap to call often (time-gated)."""

    def __init__(self, client: bt.Subtensor | None, netuid: int, refresh_seconds: float = 60.0):
        self.client = client
        self.netuid = netuid
        self.refresh_seconds = refresh_seconds
        self.metagraph: bt.Metagraph | None = None
        self._last_refresh = 0.0
        self._lock = asyncio.Lock()

    async def refresh(self, force: bool = False) -> bt.Metagraph:
        async with self._lock:
            stale = time.monotonic() - self._last_refresh > self.refresh_seconds
            if force or stale or self.metagraph is None:
                mg = await self.client.subnets.metagraph(netuid=self.netuid, commitments=False)
                if mg is None:
                    raise RuntimeError(f"subnet {self.netuid} does not exist on this network")
                self.metagraph = mg
                self._last_refresh = time.monotonic()
                log.debug("metagraph refreshed: block=%s n=%s", mg.block, mg.num_uids)
            return self.metagraph

    async def run_forever(self) -> None:
        while True:
            await asyncio.sleep(self.refresh_seconds)
            try:
                await self.refresh(force=True)
            except Exception as exc:  # keep serving with the last good snapshot
                log.warning("metagraph refresh failed: %s", exc)

    # convenience views ---------------------------------------------------
    def neuron(self, hotkey: str) -> bt.MetagraphNeuron | None:
        return self.metagraph.by_hotkey(hotkey) if self.metagraph else None

    def miners(self, exclude_hotkey: str | None = None) -> list[bt.MetagraphNeuron]:
        """Neurons that published an endpoint (serve-axon), excluding ourselves."""
        if not self.metagraph:
            return []
        return [n for n in self.metagraph.neurons if n.axon and n.hotkey != exclude_hotkey]
