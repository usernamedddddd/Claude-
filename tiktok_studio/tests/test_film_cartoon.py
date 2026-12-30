import json

import pytest

from studio.film import cartoon_env, driver
from studio.film.dsl import film
from studio.film.pipeline import _jobs, runner_for
from studio.film.qa import narration_length_ok
from studio.film.timing import ShotTime


def _job(tmp_path, monkeypatch, style="cartoon"):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "films").mkdir()
    f = film("x", ["You"], [("Hi.", [], [], ["road|You:pj,walk,happy|wide,track,You|golden_hour"])], {"road": "street+car"},
             style=style, title="T", hook="H", caption="c", hashtags=[])
    return _jobs(f, [ShotTime(0, 0, 0, 1, 15)], tmp_path)[0]


def test_cartoon_job_is_full_screen_30fps_with_the_set_prop(tmp_path, monkeypatch):
    j = _job(tmp_path, monkeypatch)
    assert (j["width"], j["height"], j["sub"]) == (1080, 1920, 2)
    assert j["sets"][0]["kind"] == "street" and j["sets"][0]["props"] == ["car"]
    assert runner_for("cartoon") is cartoon_env.run_cartoon and runner_for("lowpoly") is not cartoon_env.run_cartoon


def test_each_style_is_keyed_by_its_own_renderer():
    assert driver._kit_hash("cartoon") != driver._kit_hash("lowpoly") == driver._kit_hash()


def test_monsters_are_refused_not_ignored(tmp_path, monkeypatch):
    r = cartoon_env.run_cartoon(None, _job(tmp_path, monkeypatch) | {"monsters": [{"id": "m"}]}, tmp_path / "o")
    assert not r["ok"] and "monsters" in r["error"]
    json.dumps(r)


def _drama(line, **k):
    meta = dict(voices={"Ben": "am_fenrir"}, style="drama", title="T", hook="H", caption="c", hashtags=[]) | k
    return film("x", ["You", "Ben"], [line], {"room": "bedroom#c98fb0"}, **meta)


def test_drama_is_a_wide_panel_with_speakers_and_cards(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "films").mkdir()
    f = _drama(("Ben: Hi.", [], [], ["room|[paper] PAGE 4 / Read me / !SOLD"]))
    assert (f.lines[0].speaker, f.lines[0].narration, f.sets[0].palette) == ("Ben", "Hi.", ["#c98fb0"])
    j = _jobs(f, [ShotTime(0, 0, 0, 1, 15)], tmp_path)[0]
    assert (j["width"], j["height"], j["sub"], j["shot"]["card"]) == (1080, 608, 2, "paper: PAGE 4 / Read me / !SOLD")
    assert _drama(("Note: this is narration.", [], [], ["room|You,idle|medium,push_in,You|night_blue"])).lines[0].speaker == ""
    with pytest.raises(ValueError, match="card needs style drama"):
        _drama(("Hi.", [], [], ["room|[paper] X"]), style="cartoon")
    assert runner_for("drama") is cartoon_env.run_cartoon and driver._kit_hash("drama") == driver._kit_hash("cartoon")
    assert narration_length_ok(150, "drama") and not narration_length_ok(150, "cartoon")
