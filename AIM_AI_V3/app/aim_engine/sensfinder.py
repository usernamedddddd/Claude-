"""Sensitivity finder: bisection between two candidate sensitivities.

Each round tests the low and high ends of the current interval in A-B-B-A
order (cancels warm-up and fatigue bias), keeps the better half, and repeats.
Splits happen at the geometric midpoint because sensitivity is felt as a ratio:
if the low end scores better, the optimum lies below sqrt(lo × hi). After n rounds
the hi/lo ratio is 3^(2^-n), so 10 rounds narrow the search to ±0.05%. The winner of each round is
chosen from measured scores; the user may override any round by feel.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from statistics import mean


@dataclass
class RoundResult:
    low: float
    high: float
    low_scores: list[float]
    high_scores: list[float]
    winner: str            # "low" | "high"
    overridden: bool = False


@dataclass
class SensFinder:
    base: float
    rounds: int = 10
    trials_per_side: int = 2
    spread: float = 0.5     # first round tests base × (1 ± spread)
    decimals: int = 3       # game's sensitivity step (Valorant: 3)
    lo: float = 0.0
    hi: float = 0.0
    history: list[RoundResult] = field(default_factory=list)
    _scores: dict = field(default_factory=lambda: {"low": [], "high": []})
    _trial: int = 0

    def __post_init__(self) -> None:
        if self.base <= 0:
            raise ValueError("starting sensitivity must be positive")
        if not 1 <= self.rounds <= 20:
            raise ValueError("rounds must be 1-20")
        if not 1 <= self.trials_per_side <= 5:
            raise ValueError("trials per side must be 1-5")
        if not 0.05 <= self.spread < 1:
            raise ValueError("spread must be 0.05-0.95")
        self.lo = self.base * (1 - self.spread)
        self.hi = self.base * (1 + self.spread)

    # ---- schedule ---------------------------------------------------------
    @property
    def order(self) -> list[str]:
        """A B B A A B B A … for the configured number of trials per side."""
        out = []
        for i in range(self.trials_per_side):
            out += ["low", "high"] if i % 2 == 0 else ["high", "low"]
        return out

    @property
    def done(self) -> bool:
        return len(self.history) >= self.rounds

    @property
    def round_ready(self) -> bool:
        """All trials of the current round have a score."""
        return self._trial >= len(self.order)

    def current(self) -> tuple[str, float]:
        """(side, sensitivity) to test next."""
        if self.done:
            raise RuntimeError("finder finished")
        if self.round_ready:
            raise RuntimeError("round complete; call decide()")
        side = self.order[self._trial]
        return side, self.candidate(side)

    def candidate(self, side: str) -> float:
        return self.lo if side == "low" else self.hi

    def record(self, score: float) -> None:
        side, _ = self.current()
        self._scores[side].append(float(score))
        self._trial += 1

    def means(self) -> tuple[float, float]:
        """Mean score of the low and high candidate in the current round."""
        return mean(self._scores["low"]), mean(self._scores["high"])

    def suggested_winner(self) -> str:
        lo, hi = self.means()
        if lo == hi:  # exact tie: the narrower interval step is tiny either way
            return "low"
        return "low" if lo > hi else "high"

    def decide(self, override: str | None = None) -> RoundResult:
        if not self.round_ready:
            raise RuntimeError("round not finished")
        if override not in (None, "low", "high"):
            raise ValueError("override must be low or high")
        winner = override or self.suggested_winner()
        res = RoundResult(self.lo, self.hi, list(self._scores["low"]), list(self._scores["high"]),
                          winner, override is not None and override != self.suggested_winner())
        self.history.append(res)
        mid = math.sqrt(self.lo * self.hi)
        if winner == "low":
            self.hi = mid
        else:
            self.lo = mid
        self._scores = {"low": [], "high": []}
        self._trial = 0
        return res

    # ---- saving progress --------------------------------------------------
    def to_dict(self) -> dict:
        """Everything needed to resume this search later (JSON-safe)."""
        return {"base": self.base, "rounds": self.rounds, "trials_per_side": self.trials_per_side,
                "spread": self.spread, "decimals": self.decimals, "lo": self.lo, "hi": self.hi,
                "scores": {k: list(v) for k, v in self._scores.items()}, "trial": self._trial,
                "history": [{"low": r.low, "high": r.high, "low_scores": r.low_scores,
                             "high_scores": r.high_scores, "winner": r.winner,
                             "overridden": r.overridden} for r in self.history]}

    @classmethod
    def from_dict(cls, d: dict) -> "SensFinder":
        f = cls(float(d["base"]), rounds=int(d["rounds"]), trials_per_side=int(d["trials_per_side"]),
                spread=float(d["spread"]), decimals=int(d.get("decimals", 3)))
        f.lo, f.hi = float(d["lo"]), float(d["hi"])
        if not (0 < f.lo < f.hi):
            raise ValueError("saved range is invalid")
        f._scores = {"low": [float(x) for x in d["scores"]["low"]],
                     "high": [float(x) for x in d["scores"]["high"]]}
        f._trial = int(d["trial"])
        f.history = [RoundResult(**r) for r in d["history"]]
        if len(f.history) > f.rounds or f._trial > len(f.order):
            raise ValueError("saved progress does not match its settings")
        return f

    # ---- results ----------------------------------------------------------
    @property
    def estimate(self) -> float:
        return round(math.sqrt(self.lo * self.hi), self.decimals)

    @property
    def precision(self) -> float:
        """Half-width of the remaining interval (± around the estimate)."""
        return (self.hi - self.lo) / 2

    @property
    def total_trials(self) -> int:
        return self.rounds * len(self.order)
