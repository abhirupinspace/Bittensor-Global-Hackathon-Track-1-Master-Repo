from types import SimpleNamespace

import bittensor as bt

from core.auth import metagraph_policy


class FakeCache:
    def __init__(self, neurons):
        self.neurons = {n.hotkey: n for n in neurons}

    def neuron(self, hotkey):
        return self.neurons.get(hotkey)


def _n(hotkey, permit, stake_tao):
    return SimpleNamespace(hotkey=hotkey, validator_permit=permit, total_stake=bt.Balance.from_tao(stake_tao))


def _caller(hk):
    return bt.http_auth.Caller(hotkey_ss58=hk, nonce_ns=0, crypto_type=bt.CRYPTO_SR25519)


def test_policy():
    cache = FakeCache([_n("val", True, 50), _n("poor", True, 1), _n("miner", False, 100)])
    p = metagraph_policy(cache, require_permit=True, min_stake_tao=10)
    assert p(_caller("val"))
    assert not p(_caller("poor"))  # below stake floor
    assert not p(_caller("miner"))  # no permit
    assert not p(_caller("stranger"))  # not registered
    assert metagraph_policy(cache, require_permit=False)(_caller("miner"))
