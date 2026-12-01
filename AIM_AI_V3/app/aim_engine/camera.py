"""Qt-free first-person "camera" aim session for the Sens Finder.

Unlike the 2D arena, the view turns by mouse counts exactly like a shooter:
degrees turned = counts × sensitivity × yaw (degrees per count). Targets live at
fixed angles in the world and are drawn with a perspective projection, so a
sensitivity tested here maps 1:1 to the same game scale, DPI and FOV.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field

from . import metrics
from .session import ShotEvent


def _dir(yaw: float, pitch: float) -> tuple[float, float, float]:
    """Unit vector for yaw/pitch in degrees (x right, y up, z forward)."""
    y, p = math.radians(yaw), math.radians(pitch)
    return (math.cos(p) * math.sin(y), math.sin(p), math.cos(p) * math.cos(y))


def angle_between(a: tuple[float, float], b: tuple[float, float]) -> float:
    da, db = _dir(*a), _dir(*b)
    dot = max(-1.0, min(1.0, sum(x * y for x, y in zip(da, db))))
    return math.degrees(math.acos(dot))


def vertical_fov(hfov: float, width: float, height: float) -> float:
    return math.degrees(2 * math.atan(math.tan(math.radians(hfov) / 2) * height / width))


@dataclass
class CamTarget:
    yaw: float
    pitch: float
    radius: float          # angular radius, degrees
    spawned_ms: float
    origin: tuple[float, float]


@dataclass
class CameraSession:
    sensitivity: float
    yaw_per_count: float    # degrees per mouse count at sensitivity 1
    hfov: float = 103.0
    duration_ms: float = 12_000
    target_radius: float = 1.1
    min_turn: float = 4.0
    max_turn: float = 38.0
    max_pitch: float = 10.0
    seed: int | None = None
    view_yaw: float = 0.0
    view_pitch: float = 0.0
    now_ms: float = 0.0
    finished: bool = False
    target: CamTarget | None = None
    events: list[ShotEvent] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.sensitivity <= 0 or self.yaw_per_count <= 0:
            raise ValueError("sensitivity and yaw must be positive")
        self.rng = random.Random(self.seed)
        self._spawn()

    @property
    def deg_per_count(self) -> float:
        return self.sensitivity * self.yaw_per_count

    def _spawn(self) -> None:
        turn = self.rng.uniform(self.min_turn, self.max_turn) * self.rng.choice((-1, 1))
        pitch = self.rng.uniform(-self.max_pitch, self.max_pitch)
        self.target = CamTarget(self.view_yaw + turn, pitch, self.target_radius, self.now_ms,
                                (self.view_yaw, self.view_pitch))

    # ---- input ------------------------------------------------------------
    def look(self, dx_counts: float, dy_counts: float) -> None:
        """Mouse moved right/down by these counts (screen convention)."""
        if self.finished:
            return
        self.view_yaw += dx_counts * self.deg_per_count
        self.view_pitch = max(-89.0, min(89.0, self.view_pitch - dy_counts * self.deg_per_count))

    def click(self) -> ShotEvent | None:
        if self.finished or not self.target:
            return None
        t = self.target
        view = (self.view_yaw, self.view_pitch)
        err = angle_between(view, (t.yaw, t.pitch))
        dx = (self.view_yaw - t.yaw) / t.radius
        dy = (t.pitch - self.view_pitch) / t.radius   # screen-down positive, like the 2D arena
        if err <= t.radius:
            ev = ShotEvent(self.now_ms, dx, dy, 0.5, 0.5, True, self.now_ms - t.spawned_ms)
            self.events.append(ev)
            self._spawn()
        else:
            kind = metrics.classify_miss(t.origin, (t.yaw, t.pitch), view)
            ev = ShotEvent(self.now_ms, dx, dy, 0.5, 0.5, False, None, kind)
            self.events.append(ev)
        return ev

    def tick(self, now_ms: float) -> None:
        if self.finished:
            return
        self.now_ms = now_ms
        if now_ms >= self.duration_ms:
            self.finished = True

    # ---- drawing helper ---------------------------------------------------
    def project(self, yaw: float, pitch: float, width: float, height: float) -> tuple[float, float] | None:
        """Screen position of a world direction, or None if behind the camera."""
        x, y, z = _dir(yaw - self.view_yaw, pitch)
        # undo view pitch (rotate around the x axis)
        p = math.radians(self.view_pitch)
        y, z = y * math.cos(p) - z * math.sin(p), y * math.sin(p) + z * math.cos(p)
        if z <= 1e-6:
            return None
        f = (width / 2) / math.tan(math.radians(self.hfov) / 2)
        return width / 2 + f * x / z, height / 2 - f * y / z

    def radius_px(self, width: float) -> float:
        f = (width / 2) / math.tan(math.radians(self.hfov) / 2)
        return f * math.tan(math.radians(self.target_radius))

    def result(self) -> dict:
        evs = self.events
        hits = sum(e.hit for e in evs)
        reactions = [e.reaction_ms for e in evs if e.reaction_ms is not None]
        over = sum(e.miss_kind == "over" for e in evs)
        under = sum(e.miss_kind == "under" for e in evs)
        n = len(evs)
        return {
            "sensitivity": self.sensitivity,
            "shots": n, "hits": hits,
            "accuracy": round(metrics.accuracy(hits, n), 2),
            "avg_ttk_ms": round(sum(reactions) / len(reactions), 1) if reactions else None,
            "overshoot_pct": round(100 * over / n, 2) if n else None,
            "undershoot_pct": round(100 * under / n, 2) if n else None,
            "score": score(hits, n, reactions, self.now_ms or self.duration_ms),
        }


def score(hits: int, shots: int, reactions: list[float], elapsed_ms: float) -> float:
    """Kills per second weighted by accuracy squared: rewards speed, punishes spraying clicks."""
    if not shots or elapsed_ms <= 0:
        return 0.0
    acc = hits / shots
    return round(1000 * hits / elapsed_ms * acc * acc * 100, 2)
