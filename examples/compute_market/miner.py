"""Compute-market miner. Run: python -m examples.compute_market.miner

Optimize `compute()` (GPU, native BLAS, batching) to earn more.
"""

from __future__ import annotations

import asyncio
import os
from collections import OrderedDict

import numpy as np

from fastapi import Depends, FastAPI, HTTPException

import bittensor as bt
from core.config import load_settings
from core.miner import BaseMiner

from .protocol import ChallengeRequest, ChallengeResponse, ComputeRequest, ComputeResponse, RowOpening
from .task import commit, derive_inputs, matmul_mod, merkle_proof, merkle_root

MAX_JOBS = 32  # bounded memory: each job holds an n x n result + tree
# Demo knob for videos/tests: fraction of rows a "lazy" miner skips (fills with junk).
# Leave at 0. With 8 challenged rows, cheating on 50% is caught 99.6% of rounds.
CHEAT_FRACTION = float(os.environ.get("CHEAT_FRACTION", "0"))


class Miner(BaseMiner):
    def __init__(self, settings):
        super().__init__(settings)
        # (caller hotkey, job_id) -> (C, merkle levels). Keyed by caller so one
        # validator can never open another validator's job.
        self.jobs: OrderedDict[tuple[str, str], tuple] = OrderedDict()

    def compute(self, req: ComputeRequest):
        a, b = derive_inputs(req.seed, req.n, req.modulus)
        c = matmul_mod(a, b, req.modulus)
        if CHEAT_FRACTION > 0:
            skipped = np.random.random(req.n) < CHEAT_FRACTION
            c[skipped] = 0
        return c, commit(c)

    def register_routes(self, app: FastAPI, auth) -> None:
        @app.post("/compute")
        async def compute(req: ComputeRequest, caller: bt.http_auth.Caller = Depends(auth)) -> ComputeResponse:
            c, levels = await asyncio.to_thread(self.compute, req)  # keep the event loop free
            self.jobs[(caller.hotkey_ss58, req.job_id)] = (c, levels)
            while len(self.jobs) > MAX_JOBS:
                self.jobs.popitem(last=False)
            return ComputeResponse(job_id=req.job_id, merkle_root=merkle_root(levels))

        @app.post("/challenge")
        async def challenge(req: ChallengeRequest, caller: bt.http_auth.Caller = Depends(auth)) -> ChallengeResponse:
            job = self.jobs.pop((caller.hotkey_ss58, req.job_id), None)  # one challenge per job
            if job is None:
                raise HTTPException(404, "unknown job")
            c, levels = job
            n = c.shape[0]
            if any(not 0 <= i < n for i in req.rows):
                raise HTTPException(400, "row out of range")
            openings = [RowOpening(index=i, values=c[i].tolist(), proof=merkle_proof(levels, i)) for i in req.rows]
            return ChallengeResponse(job_id=req.job_id, openings=openings)


if __name__ == "__main__":
    Miner(load_settings()).run()
