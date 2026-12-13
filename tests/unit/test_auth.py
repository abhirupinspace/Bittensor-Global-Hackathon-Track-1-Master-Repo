"""btauth/1 round trip through a real FastAPI app (no chain needed)."""

import httpx
import pytest
from bittensor.wallet import Keypair
from fastapi import Depends, FastAPI

from core.auth import make_auth_dependency
from core.client import HotkeyAuth

ALICE = Keypair.create_from_uri("//Alice")  # validator
BOB = Keypair.create_from_uri("//Bob")  # miner
EVE = Keypair.create_from_uri("//Eve")  # someone without a permit


def make_app(allowed: set[str]):
    app = FastAPI()
    auth = make_auth_dependency(BOB.ss58_address, lambda c: c.hotkey_ss58 in allowed)

    @app.post("/task")
    async def task(payload: dict, caller=Depends(auth)):
        return {"caller": caller.hotkey_ss58, "echo": payload}

    return app


async def _post(app, signer, receiver, body=b'{"x":1}'):
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://miner") as http:
        return await http.post(
            "/task", content=body, headers={"content-type": "application/json"},
            auth=HotkeyAuth(signer, receiver) if signer else None,
        )


@pytest.mark.asyncio
async def test_signed_request_accepted():
    r = await _post(make_app({ALICE.ss58_address}), ALICE, BOB.ss58_address)
    assert r.status_code == 200 and r.json()["caller"] == ALICE.ss58_address


@pytest.mark.asyncio
async def test_unsigned_rejected():
    r = await _post(make_app({ALICE.ss58_address}), None, BOB.ss58_address)
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_wrong_receiver_rejected():
    """A miner can't relay a validator's request to another miner."""
    r = await _post(make_app({ALICE.ss58_address}), ALICE, EVE.ss58_address)
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_policy_rejects_unknown_caller():
    r = await _post(make_app({ALICE.ss58_address}), EVE, BOB.ss58_address)
    assert r.status_code == 403
