"""BaseMiner: a FastAPI app with btauth/1 verification, metagraph-backed caller
policy, and optional auto `serve-axon` (publishing ip:port on chain).

Subclass it and add routes in `register_routes(app, auth)`.
"""

from __future__ import annotations

import asyncio
import contextlib
import logging

import bittensor as bt
import uvicorn
from fastapi import FastAPI

from .auth import make_auth_dependency, metagraph_policy
from .chain import MetagraphCache, hotkey_ss58, load_wallet
from .config import Settings
from .log import setup_logging

log = logging.getLogger(__name__)


class BaseMiner:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.wallet = load_wallet(settings)
        self.hotkey = hotkey_ss58(self.wallet)
        self.client: bt.Subtensor | None = None
        # client is attached in the app lifespan; the policy holds this same object
        self.cache = MetagraphCache(None, settings.netuid, settings.metagraph_refresh_seconds)

    # override ------------------------------------------------------------
    def register_routes(self, app: FastAPI, auth) -> None:
        """Add routes. `auth` is a FastAPI dependency returning the verified
        `bt.http_auth.Caller`: use `caller = Depends(auth)` on every route."""
        raise NotImplementedError

    # plumbing ------------------------------------------------------------
    async def _serve_axon_if_needed(self) -> None:
        s = self.settings
        if not (s.auto_serve_axon and s.external_ip):
            log.info("AUTO_SERVE_AXON off or EXTERNAL_IP unset; publish manually with `btcli tx serve-axon`")
            return
        me = self.cache.neuron(self.hotkey)
        if me is None:
            raise RuntimeError(f"hotkey {self.hotkey} is not registered on netuid {s.netuid}")
        wanted = f"{s.external_ip}:{s.port}"
        if me.axon == wanted:
            log.info("axon already published at %s", wanted)
            return
        result = await self.client.execute(bt.ServeAxon(netuid=s.netuid, ip=s.external_ip, port=s.port), self.wallet)
        if result.success:
            log.info("published axon %s on netuid %s", wanted, s.netuid)
        else:
            log.warning("serve-axon failed: %s", result.message)

    def build_app(self) -> FastAPI:
        s = self.settings

        @contextlib.asynccontextmanager
        async def lifespan(app: FastAPI):
            async with bt.Subtensor(s.network) as client:
                self.client = self.cache.client = client
                await self.cache.refresh(force=True)
                await self._serve_axon_if_needed()
                task = asyncio.create_task(self.cache.run_forever())
                log.info("miner %s serving on %s:%s (netuid %s, %s)", self.hotkey, s.host, s.port, s.netuid, s.network)
                yield
                task.cancel()

        app = FastAPI(lifespan=lifespan, title=type(self).__name__)
        policy = metagraph_policy(self.cache, s.require_validator_permit, s.min_validator_stake_tao)
        auth = make_auth_dependency(self.hotkey, policy)

        @app.get("/health")
        async def health():
            return {"ok": True, "hotkey": self.hotkey}

        self.register_routes(app, auth)
        return app

    def run(self) -> None:
        setup_logging(self.settings.log_level)
        uvicorn.run(self.build_app(), host=self.settings.host, port=self.settings.port, log_level="warning")
