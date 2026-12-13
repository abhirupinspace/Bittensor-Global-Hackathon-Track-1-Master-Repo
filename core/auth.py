"""Server-side btauth/1 verification + caller policy (replaces Axon blacklist_fn).

Authentication (who sent it) comes from `bt.http_auth.verify`.
Authorization (may they call us) is our policy: registered on the subnet, holds a
validator permit, and has at least a minimum stake — a metagraph lookup.
"""

from __future__ import annotations

import logging
from typing import Callable

import bittensor as bt
from fastapi import HTTPException, Request

from .chain import MetagraphCache

log = logging.getLogger(__name__)

CallerPolicy = Callable[[bt.http_auth.Caller], bool]


def request_target(request: Request) -> str:
    """The percent-encoded request target exactly as the client signed it.

    ASGI's `path` is decoded; signatures cover the wire form, so use `raw_path`.
    """
    target = request.scope["raw_path"].decode()
    if request.scope.get("query_string"):
        target += "?" + request.scope["query_string"].decode()
    return target


def metagraph_policy(
    cache: MetagraphCache, require_permit: bool = True, min_stake_tao: float = 0.0
) -> CallerPolicy:
    def allowed(caller: bt.http_auth.Caller) -> bool:
        n = cache.neuron(caller.hotkey_ss58)
        if n is None:
            return False
        if require_permit and not n.validator_permit:
            return False
        # total_stake is a Balance (alpha + TAO stake weight); `.tao` gives a float
        return min_stake_tao <= 0 or n.total_stake.tao >= min_stake_tao

    return allowed


def make_auth_dependency(
    my_hotkey: str,
    policy: CallerPolicy,
    nonce_store: bt.http_auth.NonceStore | None = None,
):
    """FastAPI dependency: `caller = Depends(make_auth_dependency(...))`.

    Standard (non-hashed) hotkeys are sr25519, so we pin that scheme explicitly.
    Never read the scheme from the request's X-Bittensor-Crypto header.
    """

    async def authenticated(request: Request) -> bt.http_auth.Caller:
        body = await request.body()  # raw bytes, hashed before any parsing
        try:
            caller = bt.http_auth.verify(
                request.headers,
                body,
                method=request.method,
                path=request_target(request),
                self_hotkey_ss58=my_hotkey,
                expected_crypto_type=bt.CRYPTO_SR25519,
                nonce_store=nonce_store,
            )
        except bt.http_auth.AuthError as exc:
            raise HTTPException(status_code=401, detail=str(exc)) from None
        if not policy(caller):
            log.info("rejected caller %s (policy)", caller.hotkey_ss58)
            raise HTTPException(status_code=403, detail="caller not allowed")
        return caller

    return authenticated
