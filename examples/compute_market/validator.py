"""Compute-market validator. Run: python -m examples.compute_market.validator

Per round:
 1. pick one size n for the round; give each miner its *own* random seed
    (miners can't share answers or precompute);
 2. /compute -> miner commits a Merkle root of C = A @ B mod p;
 3. /challenge -> k random rows chosen only after the commitment;
 4. verify each row in O(n^2) + its Merkle proof; score correctness and latency.
A miner that skips a fraction f of rows survives one round with prob (1-f)^k.
"""

from __future__ import annotations

import asyncio
import logging
import random
import secrets

from core.client import post_signed
from core.config import load_settings
from core.validator import BaseValidator

from .protocol import ChallengeRequest, ComputeRequest
from .reward import round_rewards
from .task import verify_openings

log = logging.getLogger(__name__)

SIZES = (256, 384, 512, 768, 1024)
CHALLENGE_ROWS = 8


class Validator(BaseValidator):
    async def check_miner(self, neuron, n: int) -> tuple[bool, float]:
        timeout = self.settings.query_timeout
        req = ComputeRequest(job_id=secrets.token_hex(8), seed=secrets.token_hex(16), n=n)
        r1 = await post_signed(self.http, self.wallet, neuron, "/compute", req.model_dump(), timeout)
        if not r1.ok or r1.data.get("job_id") != req.job_id or not isinstance(r1.data.get("merkle_root"), str):
            log.debug("uid %s compute failed: %s", neuron.uid, r1.error)
            return False, r1.latency
        rows = random.sample(range(n), CHALLENGE_ROWS)
        ch = ChallengeRequest(job_id=req.job_id, rows=rows)
        r2 = await post_signed(self.http, self.wallet, neuron, "/challenge", ch.model_dump(), timeout)
        if not r2.ok:
            log.debug("uid %s challenge failed: %s", neuron.uid, r2.error)
            return False, r1.latency + r2.latency
        try:
            ok = await asyncio.to_thread(
                verify_openings, req.seed, n, r1.data["merkle_root"], r2.data.get("openings", []), rows
            )
        except Exception as exc:  # malformed payloads are just failures
            log.debug("uid %s verification error: %s", neuron.uid, exc)
            ok = False
        return ok, r1.latency + r2.latency

    async def evaluate(self, miners):
        n = random.choice(SIZES)
        results = await asyncio.gather(*(self.check_miner(m, n) for m in miners))
        by_uid = {m.uid: res for m, res in zip(miners, results)}
        log.info("round n=%d: %d/%d miners passed", n, sum(ok for ok, _ in results), len(results))
        return round_rewards(by_uid)


if __name__ == "__main__":
    Validator(load_settings()).run()
