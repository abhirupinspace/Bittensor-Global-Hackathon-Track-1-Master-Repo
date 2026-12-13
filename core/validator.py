"""BaseValidator: sample miners -> query -> reward -> EMA -> set weights.

Subclass and implement `evaluate(miners) -> {uid: reward in [0, 1]}`.
Everything else (metagraph sync, score bookkeeping, persistence, weight cadence,
rate-limit awareness) is handled here.
"""

from __future__ import annotations

import asyncio
import logging
import random

import bittensor as bt
import httpx

from .chain import MetagraphCache, hotkey_ss58, load_wallet
from .config import Settings
from .log import setup_logging
from .scoring import ScoreBook
from .weights import set_weights

log = logging.getLogger(__name__)


class BaseValidator:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.wallet = load_wallet(settings)
        self.hotkey = hotkey_ss58(self.wallet)
        self.scores = ScoreBook(alpha=settings.ema_alpha)
        self.scores.load(settings.state_path)
        self.client: bt.Subtensor | None = None
        self.cache: MetagraphCache | None = None
        self.http: httpx.AsyncClient | None = None
        self._last_set_block = 0

    # override ------------------------------------------------------------
    async def evaluate(self, miners: list[bt.MetagraphNeuron]) -> dict[int, float]:
        raise NotImplementedError

    # loop ----------------------------------------------------------------
    def sample(self, miners: list[bt.MetagraphNeuron]) -> list[bt.MetagraphNeuron]:
        k = min(self.settings.sample_size, len(miners))
        return random.sample(miners, k)

    async def step(self) -> None:
        mg = await self.cache.refresh()
        me = mg.by_hotkey(self.hotkey)
        if me is None:
            raise RuntimeError(f"validator hotkey {self.hotkey} not registered on netuid {self.settings.netuid}")
        self.scores.prune({n.uid: n.hotkey for n in mg.neurons})

        miners = self.cache.miners(exclude_hotkey=self.hotkey)
        if not miners:
            log.info("no miners with a published axon yet")
        else:
            batch = self.sample(miners)
            rewards = await self.evaluate(batch)
            by_uid = {n.uid: n for n in batch}
            for uid, reward in rewards.items():
                score = self.scores.update(uid, by_uid[uid].hotkey, reward)
                log.info("uid %3d reward %.3f ema %.3f", uid, reward, score)
            self.scores.save(self.settings.state_path)

        await self.maybe_set_weights(mg, me)

    async def maybe_set_weights(self, mg: bt.Metagraph, me: bt.MetagraphNeuron) -> None:
        rate_limit = await self.client.hyperparameters.weights_rate_limit(self.settings.netuid)
        last = max(me.last_update, self._last_set_block)
        if mg.block - last <= rate_limit:
            return
        ok = await set_weights(
            self.client,
            self.wallet,
            self.settings.netuid,
            self.scores.weights(self.settings.weights_power),
            version_key=self.settings.spec_version,
        )
        if ok:
            self._last_set_block = mg.block

    async def main(self) -> None:
        s = self.settings
        async with bt.Subtensor(s.network) as client, httpx.AsyncClient() as http:
            self.client, self.http = client, http
            self.cache = MetagraphCache(client, s.netuid, s.metagraph_refresh_seconds)
            await self.cache.refresh(force=True)
            log.info("validator %s on netuid %s (%s)", self.hotkey, s.netuid, s.network)
            while True:
                try:
                    await self.step()
                except Exception:
                    log.exception("validator step failed")
                await asyncio.sleep(s.step_seconds)

    def run(self) -> None:
        setup_logging(self.settings.log_level)
        asyncio.run(self.main())
