"""Run one shot through the cartoon renderer (cartoon/, three.js in Remotion). Same contract as blender_env.run_shot."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import time
from pathlib import Path

KIT = Path(__file__).resolve().parents[2] / "cartoon"
CHROMES = ("/usr/bin/google-chrome", "/usr/bin/chromium", "/opt/pw-browsers/chromium")


def _chrome() -> str:
    return os.environ.get("STUDIO_CHROME") or next((c for c in CHROMES if Path(c).is_file()), "") or shutil.which("chromium") or ""


def run_cartoon(settings, shot_job: dict, out_dir: Path, timeout: float = 1800) -> dict:
    """Render one shot's frames into out_dir. Never raises for a renderer failure."""
    t0 = time.time()
    fail = {"ok": False, "frames": 0, "seconds": 0.0}
    if shot_job["monsters"]:
        return fail | {"error": "the cartoon style has no monsters"}
    if not (KIT / "node_modules").exists():
        return fail | {"error": "run `npm ci --ignore-scripts` in tiktok_studio/cartoon first"}
    if not (chrome := _chrome()):
        return fail | {"error": "no Chrome found: set STUDIO_CHROME"}
    out_dir.mkdir(parents=True, exist_ok=True)
    job = out_dir / "job.json"
    job.write_text(json.dumps(shot_job))
    try:
        p = subprocess.run(["node", str(KIT / "render.mjs"), str(job.resolve())], capture_output=True, text=True, timeout=timeout,
                           env=os.environ | {"STUDIO_CHROME": chrome})
    except subprocess.TimeoutExpired:
        return fail | {"seconds": time.time() - t0, "error": f"timeout after {timeout}s"}
    frames = len(list(out_dir.glob("f_*.png")))
    want = 1 if "only" in shot_job else shot_job["frames"] * shot_job.get("sub", 1)
    ok = p.returncode == 0 and frames == want
    names = [c["name"] for c in shot_job["shot"]["characters"]]
    sigs = {n: hashlib.sha1(json.dumps(c, sort_keys=True).encode()).hexdigest()[:12] for n, c in zip(names, shot_job["cast"])}
    return {"ok": ok, "frames": frames, "seconds": round(time.time() - t0, 2), "signatures": sigs,
            "error": "" if ok else (p.stderr or p.stdout)[-2000:].strip() or f"exit {p.returncode}, {frames} frames"}
