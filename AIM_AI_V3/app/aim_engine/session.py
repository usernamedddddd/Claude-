"""Qt-free aim session state machine. The arena widget drives it with
`move`, `click` and `tick` calls and draws `targets`; tests drive it directly.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field

from . import metrics
from .exercises import ExerciseSpec

REACTION_TRIALS = 10
TRACK_SAMPLE_MS = 100


@dataclass
class Target:
    x: float
    y: float
    r: float
    vx: float = 0.0
    vy: float = 0.0
    spawned_ms: float = 0.0
    expires_ms: float = 0.0
    origin: tuple[float, float] = (0.0, 0.0)


@dataclass
class ShotEvent:
    t_ms: float
    dx: float          # offset from target centre in target radii
    dy: float
    x: float           # arena position, 0..1
    y: float
    hit: bool
    reaction_ms: float | None = None
    miss_kind: str | None = None  # over | under | early | expired


@dataclass
class AimSession:
    spec: ExerciseSpec
    width: float
    height: float
    duration_ms: float = 45_000
    seed: int | None = None
    targets: list[Target] = field(default_factory=list)
    events: list[ShotEvent] = field(default_factory=list)
    cursor: tuple[float, float] = (0.0, 0.0)
    now_ms: float = 0.0
    finished: bool = False
    expired: int = 0
    # tracking
    on_target_ms: float = 0.0
    tracked_ms: float = 0.0
    _next_sample_ms: float = 0.0
    _turn_ms: float = 0.0
    # reaction
    reaction_state: str = "wait"   # wait | go
    go_at_ms: float = 0.0
    trials: int = 0

    def __post_init__(self) -> None:
        self.rng = random.Random(self.seed)
        self.unit = min(self.width, self.height)
        self.cursor = (self.width / 2, self.height / 2)
        if self.spec.kind == "reaction":
            self._arm_reaction()
        else:
            for _ in range(self.spec.targets):
                self._spawn()

    def refit(self, width: float, height: float) -> None:
        """New arena size before any shot was taken: respawn targets for the new area."""
        if self.events:
            raise RuntimeError("cannot re-fit a run that has started")
        self.width, self.height = width, height
        self.unit = min(width, height)
        self.cursor = (width / 2, height / 2)
        n = len(self.targets)
        self.targets.clear()
        for _ in range(n):
            self._spawn()

    # ---- spawning ---------------------------------------------------------
    def _spawn(self) -> Target:
        r = self.spec.radius * self.unit
        cx, cy = self.width / 2, self.height / 2
        half_w = max(1.0, (self.width / 2 - r) * self.spec.spawn_spread)
        half_h = max(1.0, (self.height / 2 - r) * self.spec.spawn_spread)
        if self.spec.near_previous and self.events:
            last = self.events[-1]
            px, py = last.x * self.width, last.y * self.height
            reach = self.unit * 0.12
            x = min(max(px + self.rng.uniform(-reach, reach), cx - half_w), cx + half_w)
            y = min(max(py + self.rng.uniform(-reach, reach), cy - half_h), cy + half_h)
        else:
            x = cx + self.rng.uniform(-half_w, half_w)
            y = cy + self.rng.uniform(-half_h, half_h)
        vx = vy = 0.0
        if self.spec.speed:
            ang = self.rng.uniform(0, 2 * math.pi)
            if self.spec.kind == "tracking":
                ang = self.rng.choice((0.0, math.pi)) + self.rng.uniform(-0.4, 0.4)
            v = self.spec.speed * self.unit
            vx, vy = v * math.cos(ang), v * math.sin(ang)
        t = Target(x, y, r, vx, vy, self.now_ms,
                   self.now_ms + self.spec.lifetime_ms if self.spec.lifetime_ms else 0.0,
                   self.cursor)
        self.targets.append(t)
        return t

    def _arm_reaction(self) -> None:
        self.reaction_state = "wait"
        self.go_at_ms = self.now_ms + self.rng.uniform(1500, 4000)

    # ---- input ------------------------------------------------------------
    def move(self, x: float, y: float) -> None:
        self.cursor = (x, y)

    def click(self, x: float, y: float) -> ShotEvent | None:
        if self.finished:
            return None
        self.cursor = (x, y)
        nx, ny = x / self.width, y / self.height
        if self.spec.kind == "tracking":
            return None
        if self.spec.kind == "reaction":
            if self.reaction_state == "wait":
                ev = ShotEvent(self.now_ms, 0, 0, nx, ny, False, None, "early")
            else:
                ev = ShotEvent(self.now_ms, 0, 0, nx, ny, True, self.now_ms - self.go_at_ms)
                self.trials += 1
                if self.trials >= REACTION_TRIALS:
                    self.finished = True
            self.events.append(ev)
            if not self.finished:
                self._arm_reaction()
            return ev
        if not self.targets:
            return None
        hit = next((t for t in self.targets if math.hypot(x - t.x, y - t.y) <= t.r), None)
        target = hit or min(self.targets, key=lambda t: math.hypot(x - t.x, y - t.y))
        dx, dy = (x - target.x) / target.r, (y - target.y) / target.r
        if hit:
            ev = ShotEvent(self.now_ms, dx, dy, nx, ny, True, self.now_ms - hit.spawned_ms)
            self.targets.remove(hit)
            self.events.append(ev)
            self._spawn()
        else:
            kind = metrics.classify_miss(target.origin, (target.x, target.y), (x, y))
            ev = ShotEvent(self.now_ms, dx, dy, nx, ny, False, None, kind)
            self.events.append(ev)
        return ev

    # ---- time -------------------------------------------------------------
    def tick(self, now_ms: float) -> None:
        if self.finished:
            return
        dt = max(0.0, now_ms - self.now_ms)
        self.now_ms = now_ms
        if now_ms >= self.duration_ms:
            self.finished = True
            return
        if self.spec.kind == "reaction":
            if self.reaction_state == "wait" and now_ms >= self.go_at_ms:
                self.reaction_state = "go"
            return
        self._move_targets(dt / 1000.0)
        for t in list(self.targets):
            if t.expires_ms and now_ms >= t.expires_ms:
                self.targets.remove(t)
                self.expired += 1
                self._spawn()
        if self.spec.kind == "tracking" and self.targets:
            t = self.targets[0]
            inside = math.hypot(self.cursor[0] - t.x, self.cursor[1] - t.y) <= t.r
            self.tracked_ms += dt
            if inside:
                self.on_target_ms += dt
            if now_ms >= self._next_sample_ms:
                self._next_sample_ms = now_ms + TRACK_SAMPLE_MS
                self.events.append(ShotEvent(
                    now_ms, (self.cursor[0] - t.x) / t.r, (self.cursor[1] - t.y) / t.r,
                    self.cursor[0] / self.width, self.cursor[1] / self.height, inside))

    def _move_targets(self, dt: float) -> None:
        for t in self.targets:
            if self.spec.kind == "tracking" and self.now_ms >= self._turn_ms:
                # unpredictable strafes: reverse or re-angle every 0.4-1.2 s
                self._turn_ms = self.now_ms + self.rng.uniform(400, 1200)
                speed = math.hypot(t.vx, t.vy)
                ang = math.atan2(t.vy, t.vx) + math.pi + self.rng.uniform(-0.6, 0.6)
                t.vx, t.vy = speed * math.cos(ang), speed * math.sin(ang)
            t.x += t.vx * dt
            t.y += t.vy * dt
            if not t.r <= t.x <= self.width - t.r:
                t.vx = -t.vx
                t.x = min(max(t.x, t.r), self.width - t.r)
            if not t.r <= t.y <= self.height - t.r:
                t.vy = -t.vy
                t.y = min(max(t.y, t.r), self.height - t.r)

    # ---- results ----------------------------------------------------------
    def result(self) -> dict:
        evs = self.events
        hits = sum(e.hit for e in evs)
        shots = len(evs)
        reactions = [e.reaction_ms for e in evs if e.reaction_ms is not None]
        over = sum(e.miss_kind == "over" for e in evs)
        under = sum(e.miss_kind == "under" for e in evs)
        avg_rt = sum(reactions) / len(reactions) if reactions else None
        res = {
            "exercise": self.spec.key,
            "duration_s": round(self.now_ms / 1000, 2),
            "shots": shots,
            "hits": hits,
            "accuracy": round(metrics.accuracy(hits, shots), 2),
            "avg_reaction_ms": round(avg_rt, 1) if avg_rt is not None else None,
            "overshoot_pct": round(100 * over / shots, 2) if shots else None,
            "undershoot_pct": round(100 * under / shots, 2) if shots else None,
            "consistency": metrics.consistency(reactions),
            "tracking_pct": None,
            "expired": self.expired,
        }
        if self.spec.kind == "tracking":
            pct = 100 * self.on_target_ms / self.tracked_ms if self.tracked_ms else 0.0
            res["tracking_pct"] = round(pct, 2)
            res["accuracy"] = round(pct, 2)
            res["overshoot_pct"] = res["undershoot_pct"] = None
            # per-second on-target ratio -> steadiness
            buckets: dict[int, list[bool]] = {}
            for e in evs:
                buckets.setdefault(int(e.t_ms // 1000), []).append(e.hit)
            per_sec = [100 * sum(b) / len(b) + 1 for b in buckets.values()]
            res["consistency"] = metrics.consistency(per_sec)
            res["score"] = metrics.tracking_score(pct)
        elif self.spec.kind == "reaction":
            res["score"] = metrics.reaction_score(reactions, max(self.trials, 1))
            res["overshoot_pct"] = res["undershoot_pct"] = None
        else:
            res["score"] = metrics.click_score(hits, shots + self.expired, reactions)
        if res["consistency"] is not None:
            res["consistency"] = round(res["consistency"], 1)
        return res
