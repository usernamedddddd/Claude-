"""`studio batch`: render several videos at the same time, whatever their kind. Each one is its own process with its own log,
so one that fails neither stops nor slows the others."""
from __future__ import annotations

import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path



def kind_of(script: Path) -> str:
    from .mindset.models import MindsetShort
    from .songstory.models import SongStory
    raw = json.loads(script.read_text())
    if isinstance(raw.get("voices"), dict) and "thumb" in raw:
        return "fantasy"
    for model, name in ((SongStory, "song"), (MindsetShort, "mindset")):
        try:
            model.model_validate(raw)
            return name
        except ValueError:
            pass
    return "film"  # the film command checks its own script and says what is wrong with it


def run_batch(scripts: list[Path], at_once: int, logs: Path) -> int:
    logs.mkdir(parents=True, exist_ok=True)
    jobs = [(s, kind_of(s)) for s in dict.fromkeys(scripts)]  # every file is read before anything starts

    def one(job) -> bool:
        script, kind = job
        cmd = [sys.executable, "-m", "studio.cli", kind, str(script)] + (["--workers", "1"] if kind == "fantasy" and len(jobs) > 1 else [])
        t0 = time.time()
        print(f"start  {kind:8} {script.name}", flush=True)
        with open(logs / f"{script.stem}.log", "w") as log:
            ok = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT).returncode == 0
        print(f"{'done  ' if ok else 'FAILED'} {kind:8} {script.name}  {(time.time() - t0) / 60:.1f} min  {logs / (script.stem + '.log')}", flush=True)
        return ok

    with ThreadPoolExecutor(max(1, at_once)) as pool:
        return 0 if all(list(pool.map(one, jobs))) else 1
