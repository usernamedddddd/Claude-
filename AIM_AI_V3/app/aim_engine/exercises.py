"""Aim exercise definitions and difficulty scaling.

Sizes are fractions of the arena's shorter side so exercises behave the same
on any window size. Speeds are arena-fractions per second.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace


@dataclass(frozen=True)
class ExerciseSpec:
    key: str
    name: str
    kind: str              # click | tracking | reaction
    description: str
    radius: float          # target radius, fraction of arena short side
    targets: int = 1       # targets alive at once
    speed: float = 0.0     # movement speed, fraction/s
    lifetime_ms: int = 0   # 0 = target waits until hit
    spawn_spread: float = 0.8  # how far from centre targets may spawn (0-1)
    near_previous: bool = False  # micro-flick: spawn close to the last target

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "ExerciseSpec":
        fields = cls.__dataclass_fields__
        spec = cls(**{k: v for k, v in d.items() if k in fields})
        validate(spec)
        return spec


EXERCISES: dict[str, ExerciseSpec] = {s.key: s for s in [
    ExerciseSpec("flick", "Flick", "click",
                 "Single static targets anywhere on screen. Snap and click.", 0.035),
    ExerciseSpec("microflick", "Micro-Flick", "click",
                 "Small targets that spawn close to the previous one.", 0.02,
                 spawn_spread=0.8, near_previous=True),
    ExerciseSpec("tracking", "Tracking", "tracking",
                 "Hold the crosshair on a strafing target. Score is time on target.",
                 0.04, speed=0.35),
    ExerciseSpec("reaction", "Reaction Test", "reaction",
                 "Wait for the screen to turn green, then click as fast as you can.", 0.0),
    ExerciseSpec("switching", "Target Switching", "click",
                 "Three targets alive at once. Clear them quickly in any order.", 0.03,
                 targets=3),
    ExerciseSpec("precision", "Precision", "click",
                 "Very small, static targets close to centre. Accuracy over speed.", 0.012,
                 spawn_spread=0.35),
    ExerciseSpec("moving", "Moving Targets", "click",
                 "Targets drift across the arena and expire. Click them before they vanish.",
                 0.03, targets=2, speed=0.25, lifetime_ms=1800),
]}


def validate(spec: ExerciseSpec) -> None:
    if spec.kind not in ("click", "tracking", "reaction"):
        raise ValueError("kind must be click, tracking or reaction")
    if spec.kind != "reaction" and not 0.003 <= spec.radius <= 0.2:
        raise ValueError("radius must be between 0.003 and 0.2")
    if not 1 <= spec.targets <= 8:
        raise ValueError("targets must be 1-8")
    if not 0 <= spec.speed <= 3:
        raise ValueError("speed must be 0-3")
    if not 0 <= spec.lifetime_ms <= 10000:
        raise ValueError("lifetime must be 0-10000 ms")
    if not 0.05 <= spec.spawn_spread <= 1:
        raise ValueError("spawn spread must be 0.05-1")


def scaled(spec: ExerciseSpec, level: int) -> ExerciseSpec:
    """Difficulty 1 (easy) .. 10 (hard). Level 5 returns the base spec."""
    level = max(1, min(10, int(level)))
    f = 1.0 + (level - 5) * 0.12          # 0.52 .. 1.6
    return replace(
        spec,
        radius=spec.radius / f if spec.radius else 0.0,
        speed=spec.speed * f,
        lifetime_ms=int(spec.lifetime_ms / f) if spec.lifetime_ms else 0,
    )
