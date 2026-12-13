"""Client side: hotkey-signed HTTP calls to miners (replaces Dendrite)."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from typing import Any

import bittensor as bt
import httpx


class HotkeyAuth(httpx.Auth):
    """Signs each request (fresh nonce per attempt) for one receiver hotkey."""

    requires_request_body = True

    def __init__(self, wallet: bt.Wallet, receiver_ss58: str):
        self.wallet = wallet
        self.receiver = receiver_ss58

    def auth_flow(self, request: httpx.Request):
        request.headers.update(
            bt.http_auth.sign(
                self.wallet,
                method=request.method,
                path=request.url.raw_path.decode(),  # path + query, as sent
                body=request.content,
                receiver_ss58=self.receiver,
            )
        )
        yield request


@dataclass
class Response:
    ok: bool
    data: dict[str, Any] | None
    latency: float  # seconds, measured by the caller (never trust miner-reported timings)
    error: str | None = None


async def post_signed(
    http: httpx.AsyncClient,
    wallet: bt.Wallet,
    neuron: bt.MetagraphNeuron,
    path: str,
    payload: dict[str, Any],
    timeout: float,
) -> Response:
    body = json.dumps(payload, separators=(",", ":")).encode()
    start = time.perf_counter()
    try:
        r = await http.post(
            f"http://{neuron.axon}{path}",
            content=body,
            headers={"content-type": "application/json"},
            auth=HotkeyAuth(wallet, receiver_ss58=neuron.hotkey),
            timeout=timeout,
        )
        latency = time.perf_counter() - start
        if r.status_code != 200:
            return Response(False, None, latency, f"HTTP {r.status_code}: {r.text[:200]}")
        return Response(True, r.json(), latency)
    except (httpx.HTTPError, ValueError) as exc:
        return Response(False, None, time.perf_counter() - start, f"{type(exc).__name__}: {exc}")
