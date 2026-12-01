"""Mouse sensitivity maths (cm/360, eDPI, cross-game conversion).

Yaw values are the commonly published degrees-per-count constants for each
game's sensitivity scale. They are plain numbers typed in by the user's choice;
nothing here reads any game file or setting.
"""
from __future__ import annotations

CM_PER_INCH = 2.54

GAME_YAW = {
    "valorant": 0.07,
    "cs2": 0.022,
    "apex": 0.022,
    "overwatch2": 0.0066,
    "fortnite": 0.5555,  # per 1% sensitivity step, as commonly published
}


def _check(dpi: float, sens: float, yaw: float) -> None:
    if dpi <= 0 or sens <= 0 or yaw <= 0:
        raise ValueError("DPI, sensitivity and yaw must be positive")


def cm_per_360(dpi: float, sens: float, yaw: float = GAME_YAW["valorant"]) -> float:
    _check(dpi, sens, yaw)
    counts = 360.0 / (sens * yaw)
    return counts / dpi * CM_PER_INCH


def sens_for_cm(cm360: float, dpi: float, yaw: float = GAME_YAW["valorant"]) -> float:
    if cm360 <= 0:
        raise ValueError("cm/360 must be positive")
    _check(dpi, 1, yaw)
    return 360.0 * CM_PER_INCH / (cm360 * dpi * yaw)


def edpi(dpi: float, sens: float) -> float:
    return dpi * sens


def convert(sens: float, from_game: str, to_game: str) -> float:
    return sens * GAME_YAW[from_game] / GAME_YAW[to_game]
