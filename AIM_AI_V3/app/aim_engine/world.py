"""First-person 3D scenarios for the Aim Lab, in the style of dedicated aim trainers.

The view turns by mouse counts × sensitivity × game yaw (same maths as the Sens
Finder), so a session here matches your in-game sensitivity and FOV. Targets live
at fixed angles in the world and can strafe; tracking targets have health that
drains only while you hold fire on them. Scenario names and visuals are AIM.AI's
own. Qt-free so the scoring is unit-tested.
"""
from __future__ import annotations

import math
import random
from dataclasses import asdict, dataclass, field, replace

from . import metrics
from .camera import _dir, angle_between
from .session import ShotEvent

SAMPLE_MS = 100  # tracking sample interval for heatmaps and consistency
TURN_WINDOW_MS = 300  # tracking time right after a target changes direction
FLICK_BINS = ((0, 10, "short (<10°)"), (10, 25, "medium (10–25°)"), (25, 1e9, "long (>25°)"))


@dataclass(frozen=True)
class Scenario3D:
    key: str
    name: str
    kind: str                    # click | tracking | reflex | flash
    description: str
    radius: float = 1.2          # target angular radius, degrees
    targets: int = 1             # alive at once
    spawn: str = "random"        # random | grid | near
    yaw_range: float = 30.0      # spawn area half-width, degrees from the wall centre
    pitch_range: float = 12.0    # spawn area half-height
    speed: float = 0.0           # strafe speed, degrees per second
    strafe_ms: tuple[int, int] = (500, 1400)  # time between direction changes
    vertical: bool = False       # strafes also move up and down
    lifetime_ms: int = 0         # 0 = until killed
    hp_ms: int = 0               # tracking: ms of hold-fire on target to kill (0 = never dies)
    delay_ms: tuple[int, int] = (0, 0)  # reflex: wait before a target appears
    duration_s: int = 60
    fixed_pitch: float | None = None  # crosshair placement: targets appear on this head line
    dodge_angle: float = 90.0         # flash: degrees you must be turned away when it pops

    def to_dict(self) -> dict:
        return asdict(self)


SCENARIOS: dict[str, Scenario3D] = {s.key: s for s in [
    Scenario3D("w_grid", "Wall Grid", "click",
               "Three targets on a 3×3 wall grid. Clear them as fast as you can; a new one "
               "appears on a free cell.", radius=2.4, targets=3, spawn="grid",
               yaw_range=14, pitch_range=9),
    Scenario3D("w_wide", "Wide Flicks", "click",
               "One target at a time, anywhere across a wide arc. Big, committed flicks.",
               radius=1.8, yaw_range=50, pitch_range=14),
    Scenario3D("w_micro", "Micro Adjust", "click",
               "Small targets that spawn close to the last one. Fine corrections only.",
               radius=1.0, spawn="near", yaw_range=20, pitch_range=8),
    Scenario3D("w_precise", "Pinpoint", "click",
               "Tiny static targets near the centre. Accuracy over speed.",
               radius=0.7, yaw_range=10, pitch_range=5),
    Scenario3D("w_strafe_click", "Strafe Clicks", "click",
               "Strafing targets that expire. Lead and click before they vanish.",
               radius=1.6, targets=2, yaw_range=28, pitch_range=8, speed=22,
               lifetime_ms=2200),
    Scenario3D("w_smooth", "Smooth Track", "tracking",
               "Hold fire on a target that strafes smoothly. Score is time on target.",
               radius=2.0, yaw_range=30, pitch_range=4, speed=28, strafe_ms=(900, 1800)),
    Scenario3D("w_reactive", "Reactive Track", "tracking",
               "Hold fire on a target that changes direction often and without warning.",
               radius=1.9, yaw_range=30, pitch_range=6, speed=34, strafe_ms=(250, 700),
               vertical=True),
    Scenario3D("w_switch_track", "Switch Track", "tracking",
               "Three strafing targets with health. Hold fire to take one down, then switch.",
               radius=1.8, targets=3, yaw_range=30, pitch_range=8, speed=20,
               strafe_ms=(500, 1200), hp_ms=700),
    Scenario3D("w_headline", "Head Line", "click",
               "Targets peek out at head height after a short delay and vanish fast. Keep your "
               "crosshair on the head line while you wait; placement error is scored.",
               radius=1.4, yaw_range=32, pitch_range=0, fixed_pitch=0.0, lifetime_ms=1300,
               delay_ms=(300, 1100)),
    Scenario3D("w_flash", "Flash Dodge", "flash",
               "A bright orb appears and pops after a short fuse. Turn away before it pops; "
               "no shooting. Score is dodge rate and how fast you turn.",
               radius=1.6, yaw_range=40, pitch_range=10, lifetime_ms=750, delay_ms=(500, 1300)),
    Scenario3D("w_reflex", "Reflex Pop", "reflex",
               "A target pops up after a random delay and disappears fast. React, flick, click.",
               radius=1.8, yaw_range=22, pitch_range=8, lifetime_ms=900, delay_ms=(400, 1400)),
]}


CUSTOM_PREFIX = "c3d:"
KINDS_3D = ("click", "tracking", "reflex")
SPAWNS = ("random", "grid", "near")


def validate3d(sc: Scenario3D) -> None:
    checks = [
        (bool(sc.name.strip()), "name is required"),
        (sc.kind in KINDS_3D, f"type must be one of {', '.join(KINDS_3D)}"),
        (sc.spawn in SPAWNS, f"spawn must be one of {', '.join(SPAWNS)}"),
        (0.2 <= sc.radius <= 6, "target size must be 0.2–6°"),
        (1 <= sc.targets <= 6, "targets at once must be 1–6"),
        (0 <= sc.yaw_range <= 80 and 0 <= sc.pitch_range <= 40, "spawn area must be within ±80° × ±40°"),
        (0 <= sc.speed <= 120, "speed must be 0–120°/s"),
        (50 <= sc.strafe_ms[0] <= sc.strafe_ms[1] <= 5000, "strafe change must be 50–5000 ms, min ≤ max"),
        (0 <= sc.lifetime_ms <= 10000 and 0 <= sc.hp_ms <= 10000, "lifetime and health must be 0–10000 ms"),
        (0 <= sc.delay_ms[0] <= sc.delay_ms[1] <= 5000, "delay must be 0–5000 ms, min ≤ max"),
        (10 <= sc.duration_s <= 600, "duration must be 10–600 s"),
    ]
    for ok, msg in checks:
        if not ok:
            raise ValueError(msg)


def scenario_from_dict(d: dict) -> Scenario3D:
    """Build and validate a 3D scenario from stored or imported JSON."""
    if not isinstance(d, dict):
        raise ValueError("not a scenario")
    fields = Scenario3D.__dataclass_fields__
    data = {k: v for k, v in d.items() if k in fields and k not in ("fixed_pitch", "dodge_angle")}
    for k in ("strafe_ms", "delay_ms"):
        if k in data:
            data[k] = tuple(int(x) for x in data[k])
    try:
        sc = Scenario3D(**data)
    except TypeError as exc:
        raise ValueError(f"incomplete scenario: {exc}") from exc
    if not sc.key.startswith(CUSTOM_PREFIX):
        sc = replace(sc, key=CUSTOM_PREFIX + sc.name.strip())
    validate3d(sc)
    return sc


def scaled(sc: Scenario3D, level: int) -> Scenario3D:
    """Difficulty 1-10; 5 is the base scenario."""
    level = max(1, min(10, int(level)))
    f = 1.0 + (level - 5) * 0.12
    return replace(sc, radius=sc.radius / f, speed=sc.speed * f,
                   lifetime_ms=int(sc.lifetime_ms / f) if sc.lifetime_ms else 0,
                   hp_ms=int(sc.hp_ms * f) if sc.hp_ms else 0)


@dataclass
class WTarget:
    yaw: float
    pitch: float
    radius: float
    spawned_ms: float
    origin: tuple[float, float]
    vyaw: float = 0.0
    vpitch: float = 0.0
    turn_at: float = 0.0
    expires_ms: float = 0.0
    hp_left: float = 0.0
    cell: int | None = None
    visible_at: float = 0.0   # reflex: hidden until this time


@dataclass
class WorldSession:
    scenario: Scenario3D
    sensitivity: float
    yaw_per_count: float
    hfov: float = 103.0
    duration_ms: float | None = None
    seed: int | None = None
    view_yaw: float = 0.0
    view_pitch: float = 0.0
    now_ms: float = 0.0
    finished: bool = False
    firing: bool = False
    targets: list[WTarget] = field(default_factory=list)
    events: list[ShotEvent] = field(default_factory=list)
    kills: int = 0
    expired: int = 0
    on_target_ms: float = 0.0
    firing_ms: float = 0.0
    _next_sample: float = 0.0
    placement_errors: list = field(default_factory=list)
    flicks: list = field(default_factory=list)        # (flick distance °, time to kill ms) per kill
    track_samples: list = field(default_factory=list)  # (t ms, error °, on target, just after a direction change)
    _last_turn: float = -1e9  # head line: pitch error when a target appears
    flashed_until: float = 0.0
    dodges: int = 0
    flashes: int = 0
    _last_cell: int | None = None
    _last_spot: tuple[float, float] = (0.0, 0.0)

    def __post_init__(self) -> None:
        if self.sensitivity <= 0 or self.yaw_per_count <= 0:
            raise ValueError("sensitivity and yaw must be positive")
        if self.duration_ms is None:
            self.duration_ms = self.scenario.duration_s * 1000
        self.rng = random.Random(self.seed)
        for _ in range(self.scenario.targets):
            self._spawn()

    # compatibility with the Sens Finder arena
    @property
    def deg_per_count(self) -> float:
        return self.sensitivity * self.yaw_per_count

    @property
    def target(self) -> WTarget | None:
        return self.targets[0] if self.targets else None

    @property
    def target_radius(self) -> float:
        return self.scenario.radius

    # ---- spawning ---------------------------------------------------------
    def _spawn(self) -> WTarget:
        sc = self.scenario
        cell = None
        if sc.spawn == "grid":
            taken = {t.cell for t in self.targets} | {self._last_cell}
            free = [c for c in range(9) if c not in taken] or list(range(9))
            cell = self.rng.choice(free)
            yaw = (cell % 3 - 1) * sc.yaw_range
            pitch = (1 - cell // 3) * sc.pitch_range
        elif sc.spawn == "near" and self.events:
            ly, lp = self._last_spot
            reach = max(3.0, sc.radius * 6)
            yaw = max(-sc.yaw_range, min(sc.yaw_range, ly + self.rng.uniform(-reach, reach)))
            pitch = max(-sc.pitch_range, min(sc.pitch_range, lp + self.rng.uniform(-reach, reach)))
        else:
            for _ in range(20):  # keep new targets from stacking on top of alive ones
                yaw = self.rng.uniform(-sc.yaw_range, sc.yaw_range)
                pitch = self.rng.uniform(-sc.pitch_range, sc.pitch_range)
                if all(angle_between((yaw, pitch), (t.yaw, t.pitch)) > 3 * sc.radius for t in self.targets):
                    break
        if sc.fixed_pitch is not None:
            pitch = sc.fixed_pitch
        if sc.kind == "flash":  # pops up in front of you, wherever you are looking
            yaw = self.view_yaw + self.rng.uniform(-sc.yaw_range, sc.yaw_range) * 0.6
            pitch = max(-20.0, min(20.0, self.view_pitch + self.rng.uniform(-sc.pitch_range, sc.pitch_range)))
        visible_at = self.now_ms + (self.rng.uniform(*sc.delay_ms) if sc.delay_ms[1] else 0)
        t = WTarget(yaw, pitch, sc.radius, visible_at, (self.view_yaw, self.view_pitch),
                    cell=cell, hp_left=sc.hp_ms, visible_at=visible_at,
                    expires_ms=visible_at + sc.lifetime_ms if sc.lifetime_ms else 0.0)
        if sc.speed:
            self._new_heading(t)
        self.targets.append(t)
        return t

    def _new_heading(self, t: WTarget, turning: bool = False) -> None:
        sc = self.scenario
        if turning:
            self._last_turn = self.now_ms
        if sc.vertical:
            ang = self.rng.uniform(0, 2 * math.pi)
            t.vyaw, t.vpitch = sc.speed * math.cos(ang), sc.speed * math.sin(ang) * 0.5
        else:
            direction = -1 if t.vyaw > 0 else 1 if t.vyaw < 0 else self.rng.choice((-1, 1))
            t.vyaw, t.vpitch = direction * sc.speed * self.rng.uniform(0.7, 1.3), 0.0
        t.turn_at = self.now_ms + self.rng.uniform(*sc.strafe_ms)

    def visible(self) -> list[WTarget]:
        return [t for t in self.targets if self.now_ms >= t.visible_at]

    # ---- input ------------------------------------------------------------
    def look(self, dx_counts: float, dy_counts: float) -> None:
        if self.finished:
            return
        self.view_yaw += dx_counts * self.deg_per_count
        self.view_pitch = max(-89.0, min(89.0, self.view_pitch - dy_counts * self.deg_per_count))

    def _aimed(self) -> tuple[WTarget | None, WTarget | None, float]:
        """(target under the crosshair or None, nearest visible target, its angular error)."""
        view = (self.view_yaw, self.view_pitch)
        best, err = None, float("inf")
        for t in self.visible():
            e = angle_between(view, (t.yaw, t.pitch))
            if e < err:
                best, err = t, e
        return (best if best and err <= best.radius else None), best, err

    def fire(self, down: bool) -> None:
        self.firing = down and not self.finished

    def click(self) -> ShotEvent | None:
        """A single shot. Click scenarios score on clicks; tracking uses fire()."""
        if self.finished or self.scenario.kind in ("tracking", "flash"):
            return None
        hit, near, _err = self._aimed()
        if not near:
            return None
        dx = (self.view_yaw - near.yaw) / near.radius
        dy = (near.pitch - self.view_pitch) / near.radius
        if hit:
            ev = ShotEvent(self.now_ms, dx, dy, 0.5, 0.5, True, self.now_ms - hit.spawned_ms)
            self.flicks.append((angle_between(hit.origin, (hit.yaw, hit.pitch)), self.now_ms - hit.spawned_ms))
            self._kill(hit)
        else:
            kind = metrics.classify_miss(near.origin, (near.yaw, near.pitch),
                                         (self.view_yaw, self.view_pitch))
            ev = ShotEvent(self.now_ms, dx, dy, 0.5, 0.5, False, None, kind)
        self.events.append(ev)
        return ev

    def _kill(self, t: WTarget) -> None:
        self.kills += 1
        self._last_cell, self._last_spot = t.cell, (t.yaw, t.pitch)
        self.targets.remove(t)
        self._spawn()

    # ---- time -------------------------------------------------------------
    def tick(self, now_ms: float) -> None:
        if self.finished:
            return
        dt = max(0.0, now_ms - self.now_ms)
        self.now_ms = now_ms
        if now_ms >= self.duration_ms:
            self.finished = True
            self.firing = False
            return
        sc = self.scenario
        for t in self.targets:
            if sc.speed and now_ms >= t.visible_at:
                if now_ms >= t.turn_at:
                    self._new_heading(t, turning=True)
                t.yaw += t.vyaw * dt / 1000
                t.pitch += t.vpitch * dt / 1000
                if abs(t.yaw) > sc.yaw_range:
                    t.yaw = math.copysign(sc.yaw_range, t.yaw)
                    t.vyaw = -t.vyaw
                if abs(t.pitch) > sc.pitch_range:
                    t.pitch = math.copysign(sc.pitch_range, t.pitch)
                    t.vpitch = -t.vpitch
        if sc.fixed_pitch is not None:
            for t in self.targets:
                if now_ms >= t.visible_at and t.cell is None:
                    t.cell = -1  # mark: placement error recorded for this target
                    self.placement_errors.append(abs(self.view_pitch - t.pitch))
        for t in list(self.targets):
            if sc.kind == "flash" and t.expires_ms and now_ms >= t.expires_ms:
                away = angle_between((self.view_yaw, self.view_pitch), (t.yaw, t.pitch))
                dodged = away >= sc.dodge_angle
                self.flashes += 1
                self.dodges += dodged
                turn = t.hp_left if t.hp_left > 0 else None  # time it took to get turned away
                self.events.append(ShotEvent(now_ms, 0, 0, .5, .5, dodged, turn if dodged else None,
                                             None if dodged else "flashed"))
                if not dodged:
                    self.flashed_until = now_ms + 700
                self.targets.remove(t)
                self._spawn()
                continue
            if t.expires_ms and now_ms >= t.expires_ms:
                self.expired += 1
                if sc.kind == "reflex":  # a missed pop-up counts as a missed shot
                    self.events.append(ShotEvent(now_ms, 0, 0, .5, .5, False, None, "expired"))
                self.targets.remove(t)
                self._spawn()
        if sc.kind == "tracking":
            self._track(dt)
        if sc.kind == "flash":  # remember when you first got turned away from each live orb
            for t in self.visible():
                if t.hp_left <= 0 and angle_between((self.view_yaw, self.view_pitch),
                                                    (t.yaw, t.pitch)) >= sc.dodge_angle:
                    t.hp_left = max(1.0, now_ms - t.visible_at)

    def _track(self, dt: float) -> None:
        if not self.firing:
            return
        hit, near, err = self._aimed()
        self.firing_ms += dt
        if near:
            self.track_samples.append((self.now_ms, err, bool(hit), self.now_ms - self._last_turn < TURN_WINDOW_MS))
        if hit:
            self.on_target_ms += dt
            if self.scenario.hp_ms:
                hit.hp_left -= dt
                if hit.hp_left <= 0:
                    self.events.append(ShotEvent(self.now_ms, 0, 0, .5, .5, True,
                                                 self.now_ms - hit.spawned_ms))
                    self._kill(hit)
                    return
        if near and self.now_ms >= self._next_sample:
            self._next_sample = self.now_ms + SAMPLE_MS
            self.events.append(ShotEvent(
                self.now_ms, (self.view_yaw - near.yaw) / near.radius,
                (near.pitch - self.view_pitch) / near.radius, .5, .5, bool(hit)))

    # ---- drawing helpers --------------------------------------------------
    def project(self, yaw: float, pitch: float, width: float, height: float):
        x, y, z = _dir(yaw - self.view_yaw, pitch)
        p = math.radians(self.view_pitch)
        y, z = y * math.cos(p) - z * math.sin(p), y * math.sin(p) + z * math.cos(p)
        if z <= 1e-6:
            return None
        f = (width / 2) / math.tan(math.radians(self.hfov) / 2)
        return width / 2 + f * x / z, height / 2 - f * y / z

    def radius_px(self, width: float, radius: float | None = None) -> float:
        f = (width / 2) / math.tan(math.radians(self.hfov) / 2)
        return f * math.tan(math.radians(radius if radius is not None else self.scenario.radius))

    def hud(self) -> str:
        left = max(0.0, (self.duration_ms - self.now_ms) / 1000)
        if self.scenario.kind == "flash":
            return f"dodged {self.dodges}/{self.flashes}   ·   {left:4.1f}s"
        if self.scenario.kind == "tracking":
            acc = 100 * self.on_target_ms / self.firing_ms if self.firing_ms else 0
            extra = f"kills {self.kills}   ·   " if self.scenario.hp_ms else ""
            return f"{extra}on target {acc:4.1f}%   ·   {left:4.1f}s"
        shots = len(self.events)
        acc = 100 * sum(e.hit for e in self.events) / shots if shots else 0
        return f"kills {self.kills}   ·   accuracy {acc:4.1f}%   ·   {left:4.1f}s"

    # ---- detailed stats ---------------------------------------------------
    def details(self) -> dict:
        """Breakdowns the coach can use: flick speed by distance, tracking around direction changes."""
        out: dict = {}
        if self.flicks:
            bins = {}
            for lo, hi, name in FLICK_BINS:
                ttk = [t for d, t in self.flicks if lo <= d < hi]
                if ttk:
                    bins[name] = {"kills": len(ttk), "avg_ttk_ms": round(sum(ttk) / len(ttk), 1)}
            out["flick_ttk_by_distance"] = bins
        if self.track_samples:
            after = [s for s in self.track_samples if s[3]]
            steady = [s for s in self.track_samples if not s[3]]
            pct = lambda xs: round(100 * sum(s[2] for s in xs) / len(xs), 1) if xs else None
            out["on_target_after_turn_pct"] = pct(after)
            out["on_target_steady_pct"] = pct(steady)
            per_sec: dict[int, list[float]] = {}
            for t, e, _hit, _turn in self.track_samples:
                per_sec.setdefault(int(t // 1000), []).append(e)
            out["error_per_second_deg"] = [round(sum(v) / len(v), 2) for _k, v in sorted(per_sec.items())]
        return out

    # ---- results ----------------------------------------------------------
    def result(self) -> dict:
        res = self._result()
        res["details"] = self.details()
        return res

    def _result(self) -> dict:
        sc = self.scenario
        evs = self.events
        elapsed = max(self.now_ms, 1.0)
        kill_times = [e.reaction_ms for e in evs if e.reaction_ms is not None]
        res = {"exercise": sc.key, "duration_s": round(elapsed / 1000, 2), "kills": self.kills,
               "expired": self.expired, "tracking_pct": None}
        if sc.kind == "tracking":
            pct = 100 * self.on_target_ms / self.firing_ms if self.firing_ms else 0.0
            per_sec: dict[int, list[bool]] = {}
            for e in evs:
                if e.reaction_ms is None:
                    per_sec.setdefault(int(e.t_ms // 1000), []).append(e.hit)
            cons = metrics.consistency([100 * sum(b) / len(b) + 1 for b in per_sec.values()])
            samples = [e for e in evs if e.reaction_ms is None]
            res.update(shots=len(samples), hits=sum(e.hit for e in samples), accuracy=round(pct, 2),
                       tracking_pct=round(pct, 2), overshoot_pct=None, undershoot_pct=None,
                       avg_reaction_ms=round(sum(kill_times) / len(kill_times), 1) if kill_times else None,
                       consistency=round(cons, 1) if cons is not None else None,
                       # on-target seconds per minute, plus a bonus per kill
                       score=round(self.on_target_ms / elapsed * 60_000 / 10 + self.kills * 25, 1))
            return res
        if sc.kind == "flash":
            turns = [e.reaction_ms for e in evs if e.reaction_ms is not None]
            rate = self.dodges / self.flashes if self.flashes else 0.0
            res.update(shots=self.flashes, hits=self.dodges, accuracy=round(100 * rate, 2),
                       avg_reaction_ms=round(sum(turns) / len(turns), 1) if turns else None,
                       overshoot_pct=None, undershoot_pct=None,
                       consistency=round(metrics.consistency(turns), 1) if metrics.consistency(turns) else None,
                       # dodge rate, with a bonus for turning away early
                       score=round(1000 * rate * (1 + max(0, 500 - (sum(turns) / len(turns) if turns else 500)) / 500), 1))
            return res
        shots = len(evs)
        hits = sum(e.hit for e in evs)
        acc = hits / shots if shots else 0.0
        over = sum(e.miss_kind == "over" for e in evs)
        under = sum(e.miss_kind == "under" for e in evs)
        cons = metrics.consistency(kill_times)
        res.update(shots=shots, hits=hits, accuracy=round(100 * acc, 2),
                   avg_reaction_ms=round(sum(kill_times) / len(kill_times), 1) if kill_times else None,
                   overshoot_pct=round(100 * over / shots, 2) if shots else None,
                   undershoot_pct=round(100 * under / shots, 2) if shots else None,
                   consistency=round(cons, 1) if cons is not None else None,
                   # kills per minute × 10, weighted by accuracy so spraying clicks doesn't pay
                   score=round(hits / elapsed * 60_000 * 10 * acc, 1))
        if self.placement_errors:  # head line: reward crosshair already at head height
            err = sum(self.placement_errors) / len(self.placement_errors)
            res["placement_err_deg"] = round(err, 2)
            res["score"] = round(res["score"] / (1 + err / 2), 1)
        return res


def exercise_name(key: str) -> str:
    """Display name for any stored exercise key (2D, 3D or custom)."""
    from .exercises import EXERCISES
    from app.gamesense.drills import DRILL_NAMES
    if key in DRILL_NAMES:
        return DRILL_NAMES[key]
    if key in SCENARIOS:
        return SCENARIOS[key].name
    if key in EXERCISES:
        return EXERCISES[key].name
    return key.split(":", 1)[-1]
