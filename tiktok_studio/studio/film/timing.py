"""Stage 4: cut each narration line's audio span into its shots, on whole 15 fps frames."""
from __future__ import annotations

from dataclasses import dataclass

MIN_S, MAX_S = 0.6, 3.5


@dataclass
class ShotTime:
    line: int
    shot: int
    start: float
    end: float
    frames: int


def plan_shots(lines, spans: list[tuple[float, float]], fps: int = 15, total: float | None = None) -> list[ShotTime]:
    """A line runs until the next line starts (silence goes to its last shot). Shots shorter than
    MIN_S are dropped from the end; a shot longer than MAX_S means the line needs more shots.
    With `total` (audio length), the first shot starts at 0 and the last ends at `total`, so the
    clips, joined from t=0, stay in sync with the audio."""
    if len(lines) != len(spans):
        raise ValueError("one span per line")
    out = []
    lo, hi = round(MIN_S * fps), MAX_S * fps
    for i, (line, (start, end)) in enumerate(zip(lines, spans)):
        f0 = 0 if i == 0 and total is not None else round(start * fps)
        last = total if total is not None else end
        f1 = round((spans[i + 1][0] if i + 1 < len(spans) else last) * fps)
        if f1 <= f0:
            raise ValueError(f"line {i}: empty span")
        n = max(1, min(len(line.shots), (f1 - f0) // lo))
        if (f1 - f0) / n > hi:
            raise ValueError(f"line {i}: {(f1 - f0) / fps:.2f} s needs more than {n} shot(s) of <= {MAX_S} s")
        cuts = [f0 + round(k * (f1 - f0) / n) for k in range(n + 1)]
        for k in range(n):
            out.append(ShotTime(i, k, cuts[k] / fps, cuts[k + 1] / fps, cuts[k + 1] - cuts[k]))
    return out
