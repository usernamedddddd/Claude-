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


MAX = {"name": "Max", "shirt": "#2a5bd7", "hair_style": "spiky", "accessory": "glasses"}


def char_job(tmp_path, action="idle", frames=2, **kw):
    from studio.film.faces import face_set
    from studio.models import CharacterSpec
    faces = tmp_path / "faces"
    face_set(CharacterSpec(**MAX), faces / "Max")
    shot = job()["shot"] | {"characters": [{"name": "Max", "action": action, "expression": "scared", "look_at": ""}],
                            "camera": {"type": "medium", "move": "hold", "subject": "Max"}}
    return job(shot=shot, cast=[MAX], faces_dir=str(faces), frames=frames, **kw)


def test_character_signature_stable_across_runs(settings, tmp_path):
    a = run_shot(settings, char_job(tmp_path), tmp_path / "a")
    b = run_shot(settings, char_job(tmp_path), tmp_path / "b")
    assert a["ok"] and b["ok"], a["error"] or b["error"]
    assert a["signatures"]["Max"] and a["signatures"] == b["signatures"]


def test_walk_moves_between_frames(settings, tmp_path):
    res = run_shot(settings, char_job(tmp_path, "walk", 4), tmp_path / "w")
    assert res["ok"], res["error"]
    f1, f4 = (np.asarray(Image.open(tmp_path / "w" / f"f_000{i}.png").convert("L"), dtype=float) for i in (1, 4))
    assert np.abs(f1 - f4).mean() > 0.5
