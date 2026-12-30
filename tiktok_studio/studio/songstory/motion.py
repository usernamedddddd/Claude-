"""Timing curves for song-story animation: lip sync, arm tweens and the per-beat camera."""
from __future__ import annotations

import math

from ..render.canvas import ease_in_out, ease_out_back, ease_out_cubic
from .art import POSES

W, H = 1080, 1920
TWEEN = 0.28  # seconds for arms to reach a new pose


def mouth_level(words: list[dict], t: float) -> int:
    """0 closed, 1 half, 2 open: flaps about 8 times a second while a word is being said."""
    for wd in words:
        if wd["start"] <= t < wd["end"]:
            return 1 + int(math.sin((t - wd["start"]) * 26) > 0)
    return 0


def arm_angles(prev_pose: str, pose: str, t: float) -> tuple[float, float]:
    """Arm angles easing (with a little overshoot) from the previous beat's pose to this one."""
    a, b = POSES.get(prev_pose, POSES["idle"]), POSES.get(pose, POSES["idle"])
    if t >= TWEEN:
        return b
    k = ease_out_back(t / TWEEN)
    return tuple(round(x + (y - x) * k, 1) for x, y in zip(a, b))


# per-beat camera moves: (start zoom, end zoom, start pan x, end pan x) in fractions of the safe margin
MOVES = [(1.04, 1.10, 0.0, 0.0), (1.10, 1.04, 0.0, 0.0), (1.08, 1.08, -0.8, 0.8), (1.08, 1.08, 0.8, -0.8),
         (1.05, 1.12, 0.5, 0.0), (1.05, 1.12, -0.5, 0.0)]


def camera(i: int, t_in_beat: float, kick: float = 0.0) -> tuple[float, float, float]:
    """Zoom and pan offset (px, of the crop centre) for beat ``i``; ``kick`` (0..1) adds an emphasis punch."""
    z0, z1, x0, x1 = MOVES[(i * 7 + 3) % len(MOVES)]
    k = ease_in_out(min(1.0, t_in_beat / 5.0))
    z = z0 + (z1 - z0) * k
    z += 0.05 * (1 - ease_out_cubic(min(1.0, t_in_beat / 0.35)))  # punch-in on the cut
    z += 0.035 * kick
    mx, my = (W - W / z) / 2, (H - H / z) / 2
    shake = kick * 0.35
    dx = mx * max(-1.0, min(1.0, (x0 + (x1 - x0) * k) * 0.8 + shake * math.sin(t_in_beat * 90)))
    dy = my * max(-1.0, min(1.0, shake * math.cos(t_in_beat * 77)))
    return z, dx, dy


def kick_at(words: list[dict], emphasis: list[str], t: float) -> float:
    """1 right when an emphasis word starts, fading over 0.3 s."""
    hot = {e.lower().strip(".,!?'\"") for e in emphasis}
    best = 0.0
    for wd in words:
        if wd["word"].lower().strip(".,!?'\"") in hot and 0 <= t - wd["start"] < 0.3:
            best = max(best, 1 - (t - wd["start"]) / 0.3)
    return best
