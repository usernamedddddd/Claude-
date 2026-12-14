"""Render every shot of a film to its own clip, skipping shots already rendered."""
import hashlib
import json
import shutil
import subprocess
import time
from pathlib import Path

from studio.film.blender_env import run_shot

LIBRARY_VERSION = "1"  # bump when the Blender kit changes look, so cached clips re-render


def shot_key(job: dict) -> str:
    blob = json.dumps(job, sort_keys=True, separators=(",", ":")) + LIBRARY_VERSION
    return hashlib.sha1(blob.encode()).hexdigest()[:20]


def _encode(frames_dir: Path, out: Path) -> None:
    tmp = out.with_suffix(".part.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "15", "-i", str(frames_dir / "f_%04d.png"),
                    "-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p",
                    "-r", "15", str(tmp)], check=True, capture_output=True)
    tmp.replace(out)  # atomic, so a crash never leaves a half clip that looks done


def render_shots(settings, jobs: list[dict], clips_dir: Path, work_dir: Path, deadline: float | None,
                 runner=run_shot) -> dict:
    clips_dir.mkdir(parents=True, exist_ok=True)
    res = {"done": [], "failed": {}, "pending": [], "new_clips": []}
    for job in jobs:
        key = shot_key(job)
        clip = clips_dir / f"{key}.mp4"
        if clip.exists():
            res["done"].append(key)
            continue
        if deadline is not None and time.time() > deadline:
            res["pending"].append(key)
            continue
        out = work_dir / key
        shutil.rmtree(out, ignore_errors=True)
        r = runner(settings, job, out)
        made = len(list(out.glob("f_*.png"))) if out.exists() else 0
        if not r.get("ok") or r.get("frames") != job["frames"] or made != job["frames"]:
            res["failed"][key] = r.get("error") or f"expected {job['frames']} frames, got {made}"
            continue
        try:
            _encode(out, clip)
        except subprocess.CalledProcessError as e:
            res["failed"][key] = f"encode: {e.stderr.decode(errors='replace')[-300:]}"
            continue
        (clips_dir / f"{key}.json").write_text(json.dumps({"key": key, "signatures": r.get("signatures", {}),
                                                           "seconds": r.get("seconds", 0)}))
        shutil.rmtree(out, ignore_errors=True)
        res["done"].append(key)
        res["new_clips"].append(clip)
    return res
