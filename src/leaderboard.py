"""Local high-score leaderboard persisted to scores.json."""

import json
import os

from . import settings


class Leaderboard:
    """Loads, saves, and queries the top-N high scores.

    Each entry is a dict: {"name": str, "score": int, "wave": int}.
    The file is kept sorted by score (descending), capped at MAX_SCORES.
    """

    def __init__(self, path=None):
        self.path = path or settings.SCORES_FILE
        self.scores = []
        self.load()

    def load(self):
        if not os.path.exists(self.path):
            self.scores = []
            return
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                data = json.load(f)
            # Validate shape defensively in case the file was hand-edited.
            cleaned = []
            for entry in data:
                if not isinstance(entry, dict):
                    continue
                cleaned.append({
                    "name": str(entry.get("name", "AAA"))[:12],
                    "score": int(entry.get("score", 0)),
                    "wave": int(entry.get("wave", 0)),
                })
            self.scores = self._sorted(cleaned)
        except (json.JSONDecodeError, ValueError, OSError):
            # Corrupt file: start fresh rather than crash.
            self.scores = []

    def _sorted(self, scores):
        return sorted(scores, key=lambda e: e["score"],
                      reverse=True)[:settings.MAX_SCORES]

    def save(self):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.scores, f, indent=2)
        except OSError:
            pass  # Read-only filesystem: don't crash the game.

    def qualifies(self, score):
        """True if ``score`` would make the top-N board."""
        if score <= 0:
            return False
        if len(self.scores) < settings.MAX_SCORES:
            return True
        return score > self.scores[-1]["score"]

    def add_score(self, name, score, wave):
        """Insert a new score, re-sort, persist, and return its rank (1-based)
        or None if it didn't make the board."""
        entry = {"name": str(name)[:12] or "AAA", "score": int(score),
                 "wave": int(wave)}
        self.scores = self._sorted(self.scores + [entry])
        self.save()
        # Find the rank of the entry we just added.
        for i, e in enumerate(self.scores):
            if e is entry or (e["name"] == entry["name"]
                              and e["score"] == entry["score"]
                              and e["wave"] == entry["wave"]):
                return i + 1
        return None

    def top(self, n=settings.MAX_SCORES):
        return self.scores[:n]
