"""Locate the Blender (bpy) Python and run one shot per subprocess, so a crash costs one shot."""
from __future__ import annotations

import functools
import json
import os
import subprocess
import time
from pathlib import Path

PKG_ROOT = Path(__file__).resolve().parents[2]  # the directory holding the `studio` package


@functools.lru_cache(maxsize=8)
def _works(py: str) -> bool:
    try:
        return subprocess.run([py, "-c", "import bpy"], capture_output=True, timeout=120).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def blender_python(settings) -> Path | None:
    py = os.environ.get("STUDIO_BLENDER_PY") or str(Path(settings.data_dir) / "blender-venv" / "bin" / "python")
    return Path(py) if Path(py).exists() and _works(py) else None


def run_shot(settings, shot_job: dict, out_dir: Path, timeout: float = 1800) -> dict:
    """Render one shot's frames into out_dir. Never raises for a Blender failure."""
    t0 = time.time()
    py = blender_python(settings)
    if py is None:
        return {"ok": False, "frames": 0, "seconds": 0.0, "error": "blender python not found"}
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "job.json").write_text(json.dumps(shot_job))
    (out_dir / "result.json").unlink(missing_ok=True)
    env = dict(os.environ, PYTHONPATH=str(PKG_ROOT))
    try:
        p = subprocess.run([str(py), "-m", "studio.film.blender.build_shot", str(out_dir / "job.json")],
                           capture_output=True, text=True, timeout=timeout, env=env, cwd=str(PKG_ROOT))
    except subprocess.TimeoutExpired:
        return {"ok": False, "frames": 0, "seconds": time.time() - t0, "error": f"timeout after {timeout}s"}
    frames = len(list(out_dir.glob("f_*.png")))
    res = {"ok": p.returncode == 0 and frames == shot_job["frames"] * shot_job.get("sub", 1), "frames": frames,
           "seconds": round(time.time() - t0, 2), "error": ""}
    if (out_dir / "result.json").exists():
        res.update(json.loads((out_dir / "result.json").read_text()), ok=res["ok"])
    if not res["ok"]:
        res["error"] = (p.stderr or p.stdout)[-2000:].strip() or f"exit {p.returncode}, {frames} frames"
    return res
