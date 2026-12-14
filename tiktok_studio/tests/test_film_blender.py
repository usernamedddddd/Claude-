"""Blender stage tests: run only where the Blender venv exists (STUDIO_BLENDER_PY or <data_dir>/blender-venv)."""
import os
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from studio.film.blender_env import blender_python, run_shot

from .conftest import make_settings

pytestmark = pytest.mark.skipif(not os.environ.get("STUDIO_BLENDER_PY"), reason="Blender venv not configured")

ROOM = {"id": "room", "kind": "bedroom"}


def job(**kw):
    j = {"shot": {"set": "room", "characters": [], "camera": {"type": "wide", "move": "hold", "subject": ""},
                  "lighting": "warm_interior", "effects": [], "beat": "", "monster": ""},
         "cast": [], "sets": [ROOM], "monsters": [], "faces_dir": "", "frames": 2, "width": 180, "height": 320,
         "seed": 1, "samples": 4}
    j.update(kw)
    return j


@pytest.fixture
def settings(tmp_path):
    return make_settings(tmp_path)


def mean(p: Path) -> float:
    return float(np.asarray(Image.open(p).convert("RGB"), dtype=float).mean())


def test_blender_python_found(settings):
    assert blender_python(settings) is not None


def test_run_shot_renders_frames(settings, tmp_path):
    res = run_shot(settings, job(), tmp_path / "s")
    assert res["ok"], res["error"]
    frames = sorted((tmp_path / "s").glob("f_*.png"))
    assert res["frames"] == 2 and len(frames) == 2
    assert all(mean(f) > 3 for f in frames)
    assert Image.open(frames[0]).size == (180, 320)


def test_bad_set_kind_reports_error(settings, tmp_path):
    res = run_shot(settings, job(sets=[{"id": "room", "kind": "moonbase"}]), tmp_path / "s")
    assert not res["ok"] and res["error"]


def test_timeout_reported(settings, tmp_path):
    res = run_shot(settings, job(), tmp_path / "s", timeout=0.01)
    assert not res["ok"] and "timeout" in res["error"]
