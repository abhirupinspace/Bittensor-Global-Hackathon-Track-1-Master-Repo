"""End-to-end on a local chain: real registration, signed HTTP, verification.

Prereqs: make localnet && make bootstrap   (writes .env.local)
Run:     make e2e
"""

import os
import subprocess
import sys
import time

import httpx
import pytest

pytestmark = pytest.mark.e2e

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _start_miner(hotkey: str, port: int, cheat: float) -> subprocess.Popen:
    env = dict(os.environ, ENV_FILE=".env.local", BT_WALLET="miners", BT_WALLET_HOTKEY=hotkey,
               PORT=str(port), EXTERNAL_IP="auto", CHEAT_FRACTION=str(cheat))
    proc = subprocess.Popen([sys.executable, "-m", "examples.compute_market.miner"], cwd=ROOT, env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    for _ in range(60):
        try:
            if httpx.get(f"http://127.0.0.1:{port}/health", timeout=1).status_code == 200:
                return proc
        except httpx.HTTPError:
            pass
        time.sleep(0.5)
    proc.kill()
    raise RuntimeError(f"miner {hotkey} did not start")


@pytest.fixture(scope="module")
def miners():
    if not os.path.exists(os.path.join(ROOT, ".env.local")):
        pytest.skip("run `make localnet && make bootstrap` first")
    procs = [_start_miner("m1", 18091, 0.0), _start_miner("m2", 18092, 0.5)]
    time.sleep(2)  # serve-axon lands on chain
    yield
    for p in procs:
        p.terminate()


@pytest.mark.asyncio
async def test_honest_miner_rewarded_lazy_miner_zeroed(miners, monkeypatch):
    monkeypatch.chdir(ROOT)
    monkeypatch.setenv("ENV_FILE", ".env.local")
    import bittensor as bt

    from core.chain import MetagraphCache
    from core.config import load_settings
    from examples.compute_market.validator import Validator

    v = Validator(load_settings(wallet_name="owner", wallet_hotkey="validator", state_path=".state/e2e_scores.json"))
    async with bt.Subtensor(v.settings.network) as client, httpx.AsyncClient() as http:
        v.client, v.http = client, http
        v.cache = MetagraphCache(client, v.settings.netuid, 1)
        mg = await v.cache.refresh(force=True)
        ports = {"18091": "honest", "18092": "lazy"}
        miners = [n for n in v.cache.miners(exclude_hotkey=v.hotkey) if n.axon and n.axon.split(":")[1] in ports]
        assert len(miners) == 2, f"expected both miners' axons on chain, got {[n.axon for n in mg.neurons]}"
        role = {n.uid: ports[n.axon.split(":")[1]] for n in miners}
        totals = {uid: 0.0 for uid in role}
        for _ in range(3):
            for uid, r in (await v.evaluate(miners)).items():
                totals[uid] += r
    for uid, kind in role.items():
        if kind == "honest":
            assert totals[uid] > 0.9 * 1, totals
        else:
            assert totals[uid] == 0.0, totals
