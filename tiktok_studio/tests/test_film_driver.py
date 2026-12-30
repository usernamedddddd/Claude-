import json
import time

from PIL import Image

from studio.film.driver import render_shots, shot_key


def jobs(n=3, frames=4):
    return [{"shot": {"set": "s", "i": i}, "frames": frames, "width": 72, "height": 128, "seed": i} for i in range(n)]


class FakeRunner:
    def __init__(self, fail=()):
        self.calls, self.fail = [], set(fail)

    def __call__(self, settings, job, out_dir, timeout=1800):
        self.calls.append(job["seed"])
        if job["seed"] in self.fail:
            return {"ok": False, "frames": 0, "seconds": 0.1, "error": "boom"}
        out_dir.mkdir(parents=True, exist_ok=True)
        for f in range(1, job["frames"] + 1):
            Image.new("RGB", (job["width"], job["height"]), (40 * f, 20, 90)).save(out_dir / f"f_{f:04d}.png")
        return {"ok": True, "frames": job["frames"], "seconds": 0.1, "error": "", "signatures": {"A": "abc"}}


def run(tmp_path, js, runner, deadline=None):
    return render_shots(None, js, tmp_path / "clips", tmp_path / "work", deadline, runner=runner)


def test_all_jobs_produce_clips(tmp_path):
    res = run(tmp_path, jobs(), FakeRunner())
    assert len(res["done"]) == 3 and not res["failed"] and not res["pending"]
    for k in res["done"]:
        assert (tmp_path / "clips" / f"{k}.mp4").stat().st_size > 0
        assert json.loads((tmp_path / "clips" / f"{k}.json").read_text())["signatures"] == {"A": "abc"}
    assert len(res["new_clips"]) == 3


def test_second_call_renders_nothing(tmp_path):
    run(tmp_path, jobs(), FakeRunner())
    r = FakeRunner()
    res = run(tmp_path, jobs(), r)
    assert r.calls == [] and len(res["done"]) == 3 and res["new_clips"] == []


def test_failed_shot_retried_alone(tmp_path):
    res = run(tmp_path, jobs(), FakeRunner(fail={1}))
    k1 = shot_key(jobs()[1])
    assert list(res["failed"]) == [k1] and "boom" in res["failed"][k1] and len(res["done"]) == 2
    r = FakeRunner()
    res = run(tmp_path, jobs(), r)
    assert r.calls == [1] and len(res["done"]) == 3


def test_partial_frames_rerendered_from_empty(tmp_path):
    j = jobs(1)[0]
    stale = tmp_path / "work" / shot_key(j)
    stale.mkdir(parents=True)
    (stale / "f_0001.png").write_bytes(b"junk")
    (stale / "f_0099.png").write_bytes(b"junk")
    res = run(tmp_path, [j], FakeRunner())
    assert len(res["done"]) == 1
    assert not (stale / "f_0099.png").exists()


def test_short_frame_count_is_failure(tmp_path):
    class Short(FakeRunner):
        def __call__(self, settings, job, out_dir, timeout=1800):
            r = super().__call__(settings, job | {"frames": 2}, out_dir)
            return r | {"frames": 2}
    res = run(tmp_path, jobs(1), Short())
    assert len(res["failed"]) == 1 and not res["done"]


def test_past_deadline_leaves_all_pending(tmp_path):
    r = FakeRunner()
    res = run(tmp_path, jobs(), r, deadline=time.time() - 1)
    assert r.calls == [] and len(res["pending"]) == 3


def test_key_changes_with_job(tmp_path):
    a, b = jobs(2)
    assert shot_key(a) != shot_key(b) and shot_key(a) == shot_key(dict(reversed(list(a.items()))))


def test_clip_without_meta_is_rerendered(tmp_path):
    """Crash between clip rename and meta write must not leave a shot that counts as done forever."""
    run(tmp_path, jobs(1), FakeRunner())
    k = shot_key(jobs(1)[0])
    (tmp_path / "clips" / f"{k}.json").unlink()
    r = FakeRunner()
    res = run(tmp_path, jobs(1), r)
    assert r.calls == [0] and (tmp_path / "clips" / f"{k}.json").exists() and res["done"] == [k]


def test_key_changes_with_blender_kit_source(tmp_path, monkeypatch):
    import studio.film.driver as drv
    kit = tmp_path / "kit"
    kit.mkdir()
    (kit / "a.py").write_text("x = 1\n")
    monkeypatch.setattr(drv, "KIT_DIR", kit)
    before = shot_key(jobs(1)[0])
    (kit / "a.py").write_text("x = 2\n")
    assert shot_key(jobs(1)[0]) != before


def test_clip_keeps_the_job_frame_size(tmp_path):
    import subprocess
    js = [{"shot": {"set": "s"}, "frames": 2, "width": 160, "height": 90, "seed": 0}]
    k = run(tmp_path, js, FakeRunner())["done"][0]
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0",
                          str(tmp_path / "clips" / f"{k}.mp4")], capture_output=True, text=True).stdout.strip()
    assert out == "160,90"  # a 16:9 toon panel must not be stretched to portrait
