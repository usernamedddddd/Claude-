"""Weighted 1-10 trend opportunity score. A ranking aid, not a view prediction."""
# Weights: momentum, demand and timing say "is anyone looking now"; faceless and speed say "can this studio make it
# in time with free local tools"; risk (copyright, misinformation, sensitive events) counts against.
WEIGHTS = {"momentum": 1.5, "demand": 1.5, "timing": 1.0, "competition": 0.75, "differentiation": 1.0,
           "faceless": 1.0, "speed": 0.75, "retention": 1.25, "monetization": 1.0, "risk": 1.25}
CRITERIA = tuple(WEIGHTS)


def score(s: dict[str, int]) -> float:
    vals = {k: (11 - s[k] if k == "risk" else s[k]) for k in CRITERIA}
    return round(sum(WEIGHTS[k] * v for k, v in vals.items()) / sum(WEIGHTS.values()), 2)
