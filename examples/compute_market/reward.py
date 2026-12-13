"""Compute-market scoring.

- Any failed check (timeout, bad row, bad proof, missing opening) -> 0.
- Correct miners are ranked by *validator-measured* wall-clock latency, relative
  to the fastest correct miner in the same round (same n for everyone):
      reward = FLOOR + (1 - FLOOR) * fastest / latency
  so being correct is worth FLOOR, and speed earns the rest.
"""

FLOOR = 0.3


def round_rewards(results: dict[int, tuple[bool, float]]) -> dict[int, float]:
    """results: uid -> (passed_all_checks, total_latency_seconds)."""
    correct = {uid: lat for uid, (ok, lat) in results.items() if ok}
    if not correct:
        return {uid: 0.0 for uid in results}
    fastest = max(min(correct.values()), 1e-6)
    return {
        uid: (FLOOR + (1 - FLOOR) * fastest / max(lat, 1e-6)) if ok else 0.0
        for uid, (ok, lat) in results.items()
    }
