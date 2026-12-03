"""Qt-free logic for the game-sense drills. All drills use abstract scenes (unit
square coordinates, 0..1), not game maps or assets.

- Recon Recall: enemies are revealed briefly; click where they were.
- Smoke Lab: place smokes to block sightlines; compared with a greedy best.
- Movement Prediction: a mover goes behind cover; click where it reappears.
"""
from __future__ import annotations

import itertools
import math
import random
from dataclasses import dataclass, field

Point = tuple[float, float]

DRILL_NAMES = {"gs_recon": "Recon Recall", "gs_smoke": "Smoke Lab", "gs_predict": "Movement Prediction",
               "gs_utility": "Utility Recognition", "gs_sound": "Sound Recognition"}


def dist(a: Point, b: Point) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


# ---------------------------------------------------------------- recon recall
@dataclass
class ReconRound:
    enemies: list[Point]
    reveal_ms: int
    hit_radius: float = 0.07

    @classmethod
    def generate(cls, difficulty: int = 5, rng: random.Random | None = None) -> "ReconRound":
        rng = rng or random.Random()
        d = max(1, min(10, difficulty))
        n = 2 + (d + 1) // 3                      # 2..5 enemies
        reveal = int(1400 - d * 100)              # 1300..400 ms
        pts: list[Point] = []
        while len(pts) < n:
            p = (rng.uniform(0.08, 0.92), rng.uniform(0.08, 0.92))
            if all(dist(p, q) > 0.18 for q in pts):
                pts.append(p)
        return cls(pts, reveal)

    def score(self, guesses: list[Point]) -> dict:
        """Best one-to-one matching of guesses to enemies (n <= 5, brute force is fine)."""
        n = len(self.enemies)
        guesses = guesses[:n]
        best = (math.inf, ())
        for perm in itertools.permutations(range(n), len(guesses)):
            total = sum(dist(g, self.enemies[i]) for g, i in zip(guesses, perm))
            if total < best[0]:
                best = (total, perm)
        errors = [dist(g, self.enemies[i]) for g, i in zip(guesses, best[1])]
        found = sum(e <= self.hit_radius for e in errors)
        return {"enemies": n, "guesses": len(guesses), "found": found,
                "accuracy": round(100 * found / n, 1),
                "avg_error": round(sum(errors) / len(errors), 4) if errors else None,
                "pairs": [(g, self.enemies[i]) for g, i in zip(guesses, best[1])]}


# ---------------------------------------------------------------- smoke lab
def seg_circle_hit(a: Point, b: Point, c: Point, r: float) -> bool:
    """True if segment a-b passes within r of point c."""
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((c[0] - ax) * dx + (c[1] - ay) * dy) / L2))
    return dist((ax + t * dx, ay + t * dy), c) < r


@dataclass
class SmokeScene:
    watchers: list[Point]      # defender angles (left side)
    entries: list[Point]       # where attackers cross (right side)
    smokes_allowed: int
    radius: float

    @property
    def lines(self) -> list[tuple[Point, Point]]:
        return [(w, e) for w in self.watchers for e in self.entries]

    @classmethod
    def generate(cls, difficulty: int = 5, rng: random.Random | None = None) -> "SmokeScene":
        rng = rng or random.Random()
        d = max(1, min(10, difficulty))
        watchers = [(rng.uniform(0.05, 0.3), rng.uniform(0.1, 0.9)) for _ in range(2 + d // 3)]
        entries = [(rng.uniform(0.7, 0.95), rng.uniform(0.1, 0.9)) for _ in range(2 + d // 4)]
        return cls(watchers, entries, smokes_allowed=2 if d < 7 else 3, radius=0.09 - d * 0.003)

    def blocked(self, smokes: list[Point]) -> list[bool]:
        return [any(seg_circle_hit(a, b, s, self.radius) for s in smokes) for a, b in self.lines]

    def coverage(self, smokes: list[Point]) -> float:
        bl = self.blocked(smokes)
        return 100 * sum(bl) / len(bl) if bl else 0.0

    def greedy_best(self, grid: int = 30) -> tuple[list[Point], float]:
        """Greedy placement over a grid: a strong (not always optimal) benchmark."""
        cands = [((i + 0.5) / grid, (j + 0.5) / grid) for i in range(grid) for j in range(grid)]
        chosen: list[Point] = []
        for _ in range(self.smokes_allowed):
            base = sum(self.blocked(chosen))
            best = max(cands, key=lambda c: sum(self.blocked(chosen + [c])) - base)
            chosen.append(best)
        return chosen, self.coverage(chosen)


# ---------------------------------------------------------------- movement prediction
@dataclass
class MoverRound:
    start: Point
    velocity: Point            # units per second
    visible_ms: int
    hidden_ms: int
    cover: tuple[float, float] = field(default=(0.0, 0.0))  # x-range of the cover band

    @classmethod
    def generate(cls, difficulty: int = 5, rng: random.Random | None = None) -> "MoverRound":
        rng = rng or random.Random()
        d = max(1, min(10, difficulty))
        visible = int(1300 - d * 70)
        hidden = int(500 + d * 90)
        speed = rng.uniform(0.18, 0.28) + d * 0.01
        direction = rng.choice((-1, 1))
        angle = rng.uniform(-0.35, 0.35)
        vx, vy = direction * speed * math.cos(angle), speed * math.sin(angle)
        x0 = 0.08 if direction > 0 else 0.92
        y0 = rng.uniform(0.3, 0.7)
        r = cls((x0, y0), (vx, vy), visible, hidden)
        hide_x = r.position(visible)[0]
        # cover runs past the answer by a random margin, so its edge doesn't give the answer away
        far = r.answer[0] + direction * rng.uniform(0.08, 0.25)
        far = min(0.98, max(0.02, far))
        r.cover = (min(hide_x, far), max(hide_x, far))
        return r

    def position(self, t_ms: float) -> Point:
        t = t_ms / 1000
        return (self.start[0] + self.velocity[0] * t, self.start[1] + self.velocity[1] * t)

    @property
    def answer(self) -> Point:
        return self.position(self.visible_ms + self.hidden_ms)

    def score(self, guess: Point) -> dict:
        err = dist(guess, self.answer)
        return {"error": round(err, 4), "hit": err <= 0.06,
                "points": round(max(0.0, 100 * (1 - err / 0.3)), 1)}


def summary(name: str, key: str, hits: int, shots: int, score: float, duration_s: float,
            avg_error: float | None = None) -> dict:
    """A result dict the Analytics store accepts (game-sense drills have no aim metrics)."""
    return {"exercise": key, "duration_s": round(duration_s, 1), "shots": shots, "hits": hits,
            "accuracy": round(100 * hits / shots, 2) if shots else 0.0, "avg_reaction_ms": None,
            "score": round(score, 1), "overshoot_pct": None, "undershoot_pct": None,
            "consistency": None, "tracking_pct": None,
            "name": name, "avg_error": avg_error}
