"""Offline review of a recording the user chooses (e.g. a clip they saved).

User-initiated only: the user picks a video file and the app reads that file.
There is no screen capture and no live connection to any game. Produces a
motion-activity timeline and the busiest moments so the user can jump to them
when writing a round review. Requires the optional `opencv-python` package.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np


class VisionUnavailable(RuntimeError):
    pass


def _cv2():
    try:
        import cv2  # optional dependency
    except ImportError as exc:
        raise VisionUnavailable("Install opencv-python to analyse recordings.") from exc
    return cv2


def analyse(path: str | Path, sample_fps: float = 4.0, max_seconds: float = 1800,
            top: int = 8) -> dict:
    cv2 = _cv2()
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(path)
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise ValueError("cannot open video (unsupported codec?)")
    try:
        fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
        step = max(1, int(round(fps / sample_fps)))
        prev = None
        times, activity = [], []
        idx = 0
        while True:
            ok = cap.grab()
            if not ok:
                break
            if idx % step == 0:
                ok, frame = cap.retrieve()
                if not ok:
                    break
                small = cv2.cvtColor(cv2.resize(frame, (160, 90)), cv2.COLOR_BGR2GRAY)
                small = small.astype(np.float32)
                if prev is not None:
                    times.append(idx / fps)
                    activity.append(float(np.mean(np.abs(small - prev))))
                prev = small
            idx += 1
            if idx / fps > max_seconds:
                break
    finally:
        cap.release()
    if not activity:
        raise ValueError("video has too few frames to analyse")
    act = np.asarray(activity)
    threshold = float(act.mean() + act.std())
    order = np.argsort(-act)
    moments: list[float] = []
    for i in order:
        t = times[i]
        if all(abs(t - m) > 3 for m in moments):  # keep moments at least 3 s apart
            moments.append(t)
        if len(moments) >= top:
            break
    return {"file": str(path), "duration_s": round(idx / fps, 2), "fps": fps,
            "times": times, "activity": activity, "threshold": threshold,
            "moments": sorted(round(m, 2) for m in moments),
            "busy_fraction": round(float((act > threshold).mean()), 3)}
