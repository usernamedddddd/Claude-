import copy
import json

import numpy as np
import pytest
from PIL import Image

import studio.film.align as align
import studio.film.pipeline as pipeline
from studio.agents.base import Context
from studio.film.pipeline import produce_film
from studio.integrations.tts import TTSResult
from studio.pipeline import Orchestrator
from studio.render.audio import SR, write_wav

from .conftest import make_settings
from .test_film_models import SAMPLE

LINE_S = 4.8


class FakeTTS:
    def __init__(self, *a, **k):
        pass

    def synth(self, text, out, **k):
        t = np.arange(int(LINE_S * SR)) / SR
        write_wav(out, (np.sin(2 * np.pi * 200 * t) * 0.2 * (1 + np.sin(2 * np.pi * 4 * t)) / 2).astype(np.float32))
        return TTSResult(path=out, duration=LINE_S, words=[], provider="kokoro", license="Apache-2.0")


class FakeRunner:
    def __init__(self):
        self.calls = 0

    def __call__(self, settings, job, out_dir, timeout=1800):
        self.calls += 1
        out_dir.mkdir(parents=True, exist_ok=True)
        for f in range(1, job["frames"] + 1):  # colour moves every frame so freezedetect stays quiet
            Image.new("RGB", (job["width"] // 4, job["height"] // 4),
                      (60 + job["seed"] * 7 % 150, 40 + f * 4, 90)).save(out_dir / f"f_{f:04d}.png")
        names = [c["name"] for c in job["shot"]["characters"]]
        return {"ok": True, "frames": job["frames"], "seconds": 0.1, "error": "",
                "signatures": {c["name"]: f"sig-{c['name']}" for c in job["cast"] if c["name"] in names}}


def script(n_lines):
    s = copy.deepcopy(SAMPLE)
    base = s["lines"]
    s["lines"] = [copy.deepcopy(base[i % 3]) | {"narration": f"Line {i} of the story keeps going here."}
                  for i in range(n_lines)]
    for ln in s["lines"]:
        ln["shots"] = (ln["shots"] * 2)[:2]
    return s


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setattr(pipeline, "TTS", FakeTTS)
    monkeypatch.setattr(align, "_model", lambda: None)
    ctx = Context.create(make_settings(tmp_path))
    orch = Orchestrator(ctx)
    return ctx, orch, orch.default_account(), tmp_path


def write(tmp_path, data):
    p = tmp_path / "film.json"
    p.write_text(json.dumps(data))
    return str(p)


def test_full_film_passes_qa(env):
    ctx, orch, acct, tmp = env
    out = produce_film(ctx, orch, acct, write(tmp, script(12)), tmp / "clips", None, runner=FakeRunner())
    assert out["status"] == "done" and out["qa_passed"], out["failed_checks"]
    assert out["video"].endswith(".mp4") and out["thumb"] and 60 <= out["duration"] <= 90
    assert (out["part"], out["parts"]) == (1, 1)
    p = ctx.db.get("projects", out["project_id"])
    assert p["format"] == "blocky_film" and p["video_path"] == out["video"]


def test_deadline_then_resume(env):
    ctx, orch, acct, tmp = env
    r = FakeRunner()
    first = produce_film(ctx, orch, acct, write(tmp, script(12)), tmp / "clips", 0.0, runner=r)
    assert first["status"] == "partial" and r.calls == 0 and first["new_clips"] == []
    done = produce_film(ctx, orch, acct, write(tmp, script(12)), tmp / "clips", None, resume=first["project_id"], runner=r)
    assert done["status"] == "done" and done["project_id"] == first["project_id"] and r.calls == 24


def test_short_narration_fails_before_render(env):
    ctx, orch, acct, tmp = env
    r = FakeRunner()
    with pytest.raises(ValueError, match=r"narration 4\d\.\d s outside 60–90 s"):
        produce_film(ctx, orch, acct, write(tmp, script(8)), tmp / "clips", None, runner=r)
    assert r.calls == 0


def test_cli_film_command(env, monkeypatch, capsys):
    ctx, orch, acct, tmp = env
    import studio.cli as cli
    seen = {}
    monkeypatch.setattr(pipeline, "produce_film", lambda c, o, a, path, clips, mx, resume: seen.update(
        path=path, clips=clips, mx=mx, resume=resume) or {"status": "partial"})
    monkeypatch.setenv("STUDIO_DATA_DIR", str(tmp))
    cli.main(["film", "x.json", "--max-seconds", "5", "--resume", "3"])
    assert json.loads(capsys.readouterr().out)["status"] == "partial"
    assert (seen["path"], seen["mx"], seen["resume"], seen["clips"].name) == ("x.json", 5.0, 3, "film_clips")


def test_toon_film_renders_panel_jobs_in_paper_frame(env):
    ctx, orch, acct, tmp = env
    s = script(12) | {"style": "toon"}
    r = FakeRunner()
    jobs = []
    def runner(settings, job, out_dir, timeout=1800):
        jobs.append(job)
        return r(settings, job, out_dir, timeout)
    out = produce_film(ctx, orch, acct, write(tmp, s), tmp / "clips", None, runner=runner)
    assert out["status"] == "done", out["failed_checks"]
    assert {(j["style"], j["width"], j["height"], j["samples"]) for j in jobs} == {("toon", 800, 450, 4)}
    assert ctx.db.get("projects", out["project_id"])["format"] == "toon_film"
    assert (tmp / "clips").exists()


def test_blocky_jobs_unchanged(env):
    ctx, orch, acct, tmp = env
    jobs = []
    def runner(settings, job, out_dir, timeout=1800):
        jobs.append(job)
        return FakeRunner()(settings, job, out_dir, timeout)
    produce_film(ctx, orch, acct, write(tmp, script(12)), tmp / "clips", None, runner=runner)
    assert {(j["style"], j["width"], j["height"], j["samples"]) for j in jobs} == {("blocky", 720, 1280, 8)}
