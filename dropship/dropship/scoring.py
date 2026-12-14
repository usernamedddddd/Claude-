"""Product opportunity scoring (0-100) from supplier data plus market signals.

Every input is something the system actually has: supplier cost, shipping,
stock, supplier rating, an optional demand signal (orders/searches from a feed),
an optional competitor count (e.g. CJ's "listed by N stores") and price.
Missing inputs score neutral (0.5) and are reported as missing, never invented.
"""
from __future__ import annotations

import datetime as dt
import math
from dataclasses import dataclass, field

from . import pricing

# Category return-rate baselines. Sources in docs/MARKET_RESEARCH.md
# (apparel ~25-40%, electronics ~8-15%, home ~8-20%). Others are assumptions.
RETURN_RISK = {
    "apparel": 0.30, "fashion": 0.30, "shoes": 0.30, "beauty": 0.12, "electronics": 0.10,
    "home": 0.15, "kitchen": 0.12, "pet": 0.10, "automotive": 0.08, "fitness": 0.12,
    "toys": 0.10, "general": 0.15,
}

WEIGHTS = {
    "margin": 0.30, "demand": 0.20, "competition": 0.15, "supplier": 0.10,
    "shipping": 0.10, "returns": 0.10, "trend": 0.05,
}

SEASONAL = {
    "christmas": (10, 12), "xmas": (10, 12), "halloween": (8, 10), "valentine": (1, 2),
    "pool": (4, 8), "beach": (4, 8), "summer": (4, 8), "winter": (9, 1), "heated": (9, 1),
    "snow": (10, 2), "back to school": (7, 9), "easter": (2, 4), "mother": (4, 5),
}


@dataclass
class ScoreResult:
    score: float
    components: dict[str, float]
    flags: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)
    quote: pricing.PriceQuote | None = None


def _clamp(x: float) -> float:
    return max(0.0, min(1.0, x))


def _in_season(start: int, end: int, month: int) -> bool:
    return start <= month <= end if start <= end else (month >= start or month <= end)


def seasonal_flags(title: str, month: int) -> list[str]:
    t = title.lower()
    out = []
    for kw, (a, b) in SEASONAL.items():
        if kw in t:
            out.append(f"seasonal:{kw}:{'in' if _in_season(a, b, month) else 'off'}-season")
    return out


def trend_slope(history: list[float]) -> float | None:
    """Least-squares slope of a demand series, normalised by its mean. None if <3 points."""
    n = len(history)
    if n < 3:
        return None
    mean_y = sum(history) / n
    if mean_y == 0:
        return 0.0
    mean_x = (n - 1) / 2
    num = sum((i - mean_x) * (y - mean_y) for i, y in enumerate(history))
    den = sum((i - mean_x) ** 2 for i in range(n))
    return (num / den) / mean_y


def score_product(p: dict, supplier_rating: float = 0.7, demand_history: list[float] | None = None,
                  today: dt.date | None = None) -> ScoreResult:
    month = (today or dt.date.today()).month
    q = pricing.quote(p["cost_cents"], p.get("shipping_cents") or 0, p.get("competitor_price_cents"))
    c: dict[str, float] = {}
    missing: list[str] = []
    flags: list[str] = list(q.warnings)

    # Margin: 0 at <=0% net margin, 1 at >=35%.
    c["margin"] = _clamp(q.margin / 0.35)
    if q.margin < 0.10:
        flags.append("thin-margin")

    # Demand: log scale, 1.0 at ~1000 signal units (e.g. monthly orders).
    if p.get("demand_signal") is None:
        c["demand"] = 0.5
        missing.append("demand_signal")
    else:
        c["demand"] = _clamp(math.log10(1 + max(0.0, p["demand_signal"])) / 3)
    # Demand at the market price doesn't transfer to a much higher price: scale it down.
    ref = p.get("competitor_price_cents")
    if ref and q.price_cents > ref:
        c["demand"] *= (ref / q.price_cents) ** 2
        if q.price_cents > ref * 1.5:
            flags.append("priced-far-above-market")

    # Competition: 1.0 with 0 sellers, 0 at >=3000 sellers listing it.
    if p.get("competitor_count") is None:
        c["competition"] = 0.5
        missing.append("competitor_count")
    else:
        c["competition"] = _clamp(1 - math.log10(1 + p["competitor_count"]) / math.log10(3001))
        if p["competitor_count"] >= 1000:
            flags.append("saturated")

    c["supplier"] = _clamp(supplier_rating)
    if p.get("stock") is not None and p["stock"] < 20:
        c["supplier"] *= 0.5
        flags.append("low-stock")

    days = p.get("shipping_days") or 12
    c["shipping"] = _clamp((20 - days) / 15)  # 1.0 at <=5 days, 0 at >=20
    if days > 15:
        flags.append("slow-shipping")

    rr = RETURN_RISK.get((p.get("category") or "general").lower(), RETURN_RISK["general"])
    c["returns"] = _clamp(1 - rr / 0.4)

    slope = trend_slope(demand_history or [])
    if slope is None:
        c["trend"] = 0.5
    else:
        c["trend"] = _clamp(0.5 + slope * 2.5)
        if slope > 0.1:
            flags.append("rising")
        elif slope < -0.1:
            flags.append("declining")

    flags += seasonal_flags(p.get("title", ""), month)
    total = sum(WEIGHTS[k] * c[k] for k in WEIGHTS) * 100
    if q.profit_cents <= 0:
        total = min(total, 20.0)
        flags.append("unprofitable-at-target-price")
    return ScoreResult(round(total, 1), {k: round(v, 3) for k, v in c.items()}, flags, missing, q)
