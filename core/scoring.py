"""Moving-average miner scores -> weight vector.

Anti-gaming details baked in:
- scores are keyed by (uid, hotkey): when a UID is re-registered by a new hotkey,
  its score resets, so a newcomer never inherits a predecessor's reputation;
- EMA smooths noise so one lucky round can't dominate, but a miner that stops
  serving decays toward 0;
- `power > 1` sharpens the distribution: running N mediocre Sybil copies earns
  less than one strong miner.
"""

from __future__ import annotations

import json
from pathlib import Path


class ScoreBook:
    def __init__(self, alpha: float = 0.1):
        self.alpha = alpha
        self.scores: dict[int, float] = {}
        self.hotkeys: dict[int, str] = {}

    def update(self, uid: int, hotkey: str, reward: float) -> float:
        reward = min(max(float(reward), 0.0), 1.0)
        if self.hotkeys.get(uid) != hotkey:  # new owner of this UID: start fresh
            self.hotkeys[uid] = hotkey
            self.scores[uid] = 0.0
        self.scores[uid] = (1 - self.alpha) * self.scores[uid] + self.alpha * reward
        return self.scores[uid]

    def prune(self, live: dict[int, str]) -> None:
        """Drop UIDs whose hotkey changed or vanished from the metagraph."""
        for uid in list(self.scores):
            if live.get(uid) != self.hotkeys.get(uid):
                self.scores.pop(uid, None)
                self.hotkeys.pop(uid, None)

    def weights(self, power: float = 1.0) -> dict[int, float]:
        raw = {uid: s**power for uid, s in self.scores.items() if s > 0}
        total = sum(raw.values())
        return {uid: v / total for uid, v in raw.items()} if total > 0 else {}

    # persistence: a restarted validator should not forget everything ---------
    def save(self, path: str) -> None:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        data = {str(u): [self.hotkeys[u], s] for u, s in self.scores.items()}
        p.write_text(json.dumps(data))

    def load(self, path: str) -> None:
        p = Path(path)
        if not p.exists():
            return
        for uid, (hotkey, score) in json.loads(p.read_text()).items():
            self.hotkeys[int(uid)] = hotkey
            self.scores[int(uid)] = float(score)
