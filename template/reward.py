"""Scoring for the template task. Replace with your mechanism.

Rule of thumb: rewards in [0, 1], computed only from things the validator can
verify itself (ground truth, cheap verification, wall-clock latency it measured).
"""


def reward(expected: int, response: dict | None, latency: float, timeout: float) -> float:
    if response is None or response.get("result") != expected:
        return 0.0
    speed = max(0.0, 1.0 - latency / timeout)  # 1.0 when instant, 0.0 at timeout
    return 0.5 + 0.5 * speed  # correctness dominates; speed breaks ties
