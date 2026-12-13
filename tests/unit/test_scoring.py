from core.scoring import ScoreBook
from examples.compute_market.reward import FLOOR, round_rewards
from template.reward import reward


def test_ema_and_weights_normalize():
    sb = ScoreBook(alpha=0.5)
    sb.update(1, "hk1", 1.0)
    sb.update(2, "hk2", 0.5)
    w = sb.weights(power=1.0)
    assert abs(sum(w.values()) - 1) < 1e-9 and w[1] > w[2]


def test_power_sharpens_against_sybils():
    sb = ScoreBook(alpha=1.0)
    sb.update(1, "strong", 1.0)
    for uid in range(2, 6):  # four mediocre copies
        sb.update(uid, f"sybil{uid}", 0.5)
    flat, sharp = sb.weights(1.0), sb.weights(2.0)
    assert sharp[1] > flat[1]


def test_new_hotkey_on_uid_resets_score():
    sb = ScoreBook(alpha=0.5)
    sb.update(7, "old", 1.0)
    sb.update(7, "new", 0.0)
    assert sb.scores[7] == 0.0


def test_prune_drops_replaced_uids(tmp_path):
    sb = ScoreBook()
    sb.update(1, "a", 1.0)
    sb.update(2, "b", 1.0)
    sb.prune({1: "a", 2: "changed"})
    assert set(sb.scores) == {1}
    path = tmp_path / "s.json"
    sb.save(str(path))
    sb2 = ScoreBook()
    sb2.load(str(path))
    assert sb2.scores == sb.scores and sb2.hotkeys == sb.hotkeys


def test_round_rewards():
    r = round_rewards({1: (True, 1.0), 2: (True, 2.0), 3: (False, 0.1)})
    assert r[1] == 1.0 and abs(r[2] - (FLOOR + (1 - FLOOR) * 0.5)) < 1e-9 and r[3] == 0.0
    assert round_rewards({1: (False, 1.0)}) == {1: 0.0}


def test_template_reward():
    assert reward(10, {"result": 10}, 0.0, 10.0) == 1.0
    assert reward(10, {"result": 11}, 0.0, 10.0) == 0.0
    assert reward(10, None, 0.0, 10.0) == 0.0
