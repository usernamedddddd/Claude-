"""Benchmarks from your own history: where a run sits among your earlier runs of the same
scenario at the same difficulty. No outside score tables are used or invented."""
from __future__ import annotations

MIN_RUNS = 5
TIERS = (  # (percentile you must beat, name, colour)
    (0, "Bronze", "#b07a4a"),
    (25, "Silver", "#b8c0cc"),
    (50, "Gold", "#f5c542"),
    (75, "Platinum", "#4fd1c5"),
    (90, "Diamond", "#6ea8ff"),
)
MASTER = ("Master", "#ff3355")  # beat every earlier run


def rank(score: float, earlier: list[float]) -> dict:
    """Rank a new score against earlier scores (same scenario and difficulty)."""
    n = len(earlier)
    if n < MIN_RUNS:
        return {"tier": "Unranked", "colour": "#929AA6", "percentile": None, "runs": n,
                "needed": MIN_RUNS - n}
    beaten = sum(s < score for s in earlier)
    pct = 100 * beaten / n
    if beaten == n:
        name, colour = MASTER
    else:
        name, colour = next((t[1], t[2]) for t in reversed(TIERS) if pct >= t[0])
    return {"tier": name, "colour": colour, "percentile": round(pct, 1), "runs": n, "needed": 0}


def thresholds(earlier: list[float]) -> list[tuple[str, float]]:
    """Score needed for each tier, from your own history (for display)."""
    if len(earlier) < MIN_RUNS:
        return []
    xs = sorted(earlier)
    out = []
    for p, name, _c in TIERS[1:]:
        idx = min(len(xs) - 1, int(len(xs) * p / 100))
        out.append((name, xs[idx]))
    out.append((MASTER[0], xs[-1]))
    return out
