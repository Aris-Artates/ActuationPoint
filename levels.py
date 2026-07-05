"""
ACTUATION POINT — progression, per-level stats, and persistence.

LevelManager owns: which levels are unlocked, best stats per level, and the
live stats of the level currently being played. Progress persists to a JSON
file next to the game so the operator resumes where they left off.
"""

import json
import os

from curriculum import LEVELS, LEVEL_ORDER
from input_handler import to_stages

SAVE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "actuation_save.json")


def validate_curriculum():
    """Fail fast (with a useful message) if any payload spec won't tokenize.

    Runs once at startup so a curriculum typo shows up immediately rather
    than mid-level. Returns a list of problem descriptions (empty = OK).
    """
    problems = []
    for level_id in LEVEL_ORDER:
        level = LEVELS.get(level_id)
        if level is None:
            problems.append(f"{level_id}: in LEVEL_ORDER but not in LEVELS")
            continue
        if not level["spawn_pool"]:
            problems.append(f"{level_id}: empty spawn_pool")
        for spec in level["spawn_pool"]:
            try:
                stages = to_stages(spec)
                if not stages or any(not s for s in stages):
                    problems.append(f"{level_id}: empty stage in {spec!r}")
            except Exception as exc:
                problems.append(f"{level_id}: cannot tokenize {spec!r}: {exc}")
    return problems


class SessionStats:
    """Live stats for one level attempt."""

    def __init__(self):
        self.hits = 0            # correct tokens
        self.misses = 0          # wrong-on-target + stray keystrokes
        self.destroyed = 0
        self.breached = 0
        self.score = 0
        self.combo = 0
        self.best_combo = 0
        self.elapsed = 0.0

    @property
    def accuracy(self):
        total = self.hits + self.misses
        return self.hits / total if total else 1.0

    @property
    def wpm(self):
        # Standard convention: 5 tokens = 1 word. Chords count as one token
        # each — a defensible under-count given how much motion they take.
        minutes = self.elapsed / 60.0
        return (self.hits / 5.0) / minutes if minutes > 0.005 else 0.0

    def multiplier(self):
        """Combo multiplier: x1 at no combo, +1 per 10-streak, capped x5."""
        return 1 + min(self.combo, 40) // 10


class LevelManager:
    def __init__(self):
        self.order = LEVEL_ORDER
        self.levels = LEVELS
        self.unlocked = {self.order[0]}
        self.records = {}  # level_id -> {"best_accuracy","best_wpm","best_score","completed"}
        self.load()

    # ---- persistence ----------------------------------------------------
    def load(self):
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            self.unlocked = {lv for lv in data.get("unlocked", [])
                             if lv in self.levels}
            self.unlocked.add(self.order[0])
            self.records = {lv: rec for lv, rec in data.get("records", {}).items()
                            if lv in self.levels}
        except FileNotFoundError:
            pass
        except (json.JSONDecodeError, OSError, TypeError, ValueError):
            # Corrupt/unreadable save: start fresh rather than crash.
            self.unlocked = {self.order[0]}
            self.records = {}

    def save(self):
        try:
            with open(SAVE_FILE, "w", encoding="utf-8") as fh:
                json.dump({"unlocked": sorted(self.unlocked),
                           "records": self.records}, fh, indent=2)
        except OSError:
            pass  # read-only disk etc. — never crash the game over a save

    # ---- progression ------------------------------------------------------
    def is_unlocked(self, level_id):
        return level_id in self.unlocked

    def next_level_id(self, level_id):
        idx = self.order.index(level_id)
        return self.order[idx + 1] if idx + 1 < len(self.order) else None

    def complete(self, level_id, stats):
        """Record a successful run; unlock the next level; persist."""
        rec = self.records.setdefault(level_id, {
            "best_accuracy": 0.0, "best_wpm": 0.0, "best_score": 0,
            "completed": False,
        })
        rec["completed"] = True
        rec["best_accuracy"] = max(rec["best_accuracy"], stats.accuracy)
        rec["best_wpm"] = max(rec["best_wpm"], stats.wpm)
        rec["best_score"] = max(rec["best_score"], stats.score)
        nxt = self.next_level_id(level_id)
        if nxt:
            self.unlocked.add(nxt)
        self.save()

    def first_incomplete(self):
        """Menu cursor default: the furthest unlocked-but-uncleared level."""
        for level_id in self.order:
            rec = self.records.get(level_id)
            if self.is_unlocked(level_id) and not (rec and rec["completed"]):
                return level_id
        return self.order[-1]
