"""Pure metric functions used by sessions and analytics."""
from __future__ import annotations

import math
from statistics import mean, pstdev
from typing import Sequence

import numpy as np


def accuracy(hits: int, shots: int) -> float:
    return 100.0 * hits / shots if shots else 0.0


def consistency(values: Sequence[float]) -> float | None:
    """0-100: 100 means every value identical (low coefficient of variation)."""
    vals = [v for v in values if v is not None]
    if len(vals) < 3:
        return None
    m = mean(vals)
    if m <= 0:
        return None
    return max(0.0, min(100.0, 100.0 * (1.0 - pstdev(vals) / m)))


def classify_miss(origin: tuple[float, float], target: tuple[float, float],
                  click: tuple[float, float]) -> str:
    """'over' if the click went past the target along the flick direction."""
    dx, dy = target[0] - origin[0], target[1] - origin[1]
    length = math.hypot(dx, dy)
    if length < 1e-9:
        return "under"
    ox, oy = click[0] - target[0], click[1] - target[1]
    return "over" if (ox * dx + oy * dy) / length > 0 else "under"


def heatmap(offsets: Sequence[tuple[float, float]], bins: int = 21,
            extent: float = 3.0) -> np.ndarray:
    """2D histogram of click offsets in target-radius units, centred on 0."""
    if not offsets:
        return np.zeros((bins, bins))
    arr = np.clip(np.asarray(offsets, dtype=float), -extent, extent)
    hist, _, _ = np.histogram2d(arr[:, 0], arr[:, 1], bins=bins,
                                range=[[-extent, extent], [-extent, extent]])
    return hist


def click_score(hits: int, shots: int, reactions: Sequence[float]) -> float:
    if not shots:
        return 0.0
    speed = sum(100 + max(0.0, 1000 - r) / 10 for r in reactions)
    return round(speed * hits / shots, 1)


def tracking_score(pct_on_target: float) -> float:
    return round(pct_on_target * 10, 1)


def reaction_score(reactions: Sequence[float], trials: int) -> float:
    if not trials:
        return 0.0
    return round(sum(max(0.0, 1000 - r) for r in reactions) / trials, 1)
