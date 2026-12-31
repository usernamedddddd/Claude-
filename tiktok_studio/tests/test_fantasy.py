"""The fantasy studio's rules: scripts only use what the renderer can draw, cuts stay fast, and nothing is approved unchecked."""
import json
import re
from pathlib import Path
from typing import get_args

import pytest
from pydantic import ValidationError

from studio.batch import kind_of
from studio.film import fantasy as F
from studio.render.audio import SFX_KINDS

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = sorted((ROOT / "films" / "fantasy").glob("*.json"))
SRC = {p.stem: p.read_text() for p in (ROOT / "fantasy" / "src").glob("*.js")}


@pytest.mark.parametrize("path", SCRIPTS, ids=lambda p: p.stem)
def test_every_script_is_valid_and_hooks_and_ends_open(path):
    ep = F.Episode.model_validate_json(path.read_text())
    assert ep.end_card and ep.pinned_comment and ep.series
    assert len(ep.lines[0].text.split()) <= 20, "the hook must be said in the first seconds"


def test_hero_zero_has_six_parts_and_each_ends_by_naming_the_next():
    eps = [F.Episode.model_validate_json((ROOT / "films" / "fantasy" / f"hero_zero_{i}.json").read_text()) for i in range(1, 7)]
    words = "zero one two three four five six".split()
    for i, ep in enumerate(eps[:-1], 1):
        assert ep.part == i and f"part {words[i + 1]}" in ep.lines[-1].text.lower()
    lines = [ln.text for ep in eps for ln in ep.lines]
    assert len(lines) == len(set(lines)), "a line is said twice in the series"


def test_script_words_match_the_renderer():
    poses = SRC["hero"].split("const POSE = {")[1].split("\n};")[0]
    for act in get_args(F.Act):
        assert re.search(rf"\b{act}: ", poses), act
    for fx in get_args(F.FxKind):
        assert re.search(rf"^  {fx}\(", SRC["fx"], re.M) or f"'{fx}'" in SRC["fx"], fx
    for name in get_args(F.SetName):
        assert f"function {name}(" in SRC["sets"] + SRC["city"] + SRC["dress"], name
        assert all(re.search(rf"\b{s}: \[", SRC["sets"] + SRC["city"] + SRC["dress"]) for s in F.SPOTS[name]), name
    for light in get_args(F.Light):
        assert re.search(rf"^  {light}: \{{ sun", SRC["sets"], re.M), light
    for thing in get_args(F.Thing):
        assert re.search(rf"\b{thing}\b", SRC["city"].split("const THING = {")[1].split("};")[0] + SRC["dress"].split("const EXTRA = {")[1].split("\n};")[0] + SRC["dress"].split("const PAGE = {")[1].split("\n};")[0]), thing


def test_props_rooms_and_transitions_exist_in_the_renderer():
    assert all(re.search(rf"\b{h}\b", SRC["dress"].split("const HAND = {")[1]) for h in get_args(F.Hold))
    trans = SRC["stage"].split("trans: [")[1].split("]")[0]
    assert set(get_args(F.Trans)) == set(re.findall(r"'(\w+)'", trans))


def test_a_new_place_opens_with_a_transition_and_a_travelling_take_may_run_longer():
    ep = F.Episode.model_validate_json((ROOT / "films" / "fantasy" / "hero_zero_1.json").read_text())
    cuts = [{"line": i, "shot": k} for i, ln in enumerate(ep.lines) for k in range(len(ln.shots))]
    how, shots = F.transitions(ep, cuts), [s for ln in ep.lines for s in ln.shots]
    assert how[0] == ""
    for a, b, h in zip(shots, shots[1:], how[1:]):
        assert b.enter not in ("", "cut") or bool(h) == (b.enter == "" and (a.set, a.spot, a.light) != (b.set, b.spot, b.light))
    assert {F.longest(s) for s in shots} == {F.MAX_CUT, F.MAX_TAKE}


def test_hero_zero_parts_are_long_enough_to_tell_a_whole_story():
    for i in range(1, 7):
        ep = F.Episode.model_validate_json((ROOT / "films" / "fantasy" / f"hero_zero_{i}.json").read_text())
        assert sum(len(ln.text.split()) for ln in ep.lines) >= 230 and len({s.set for ln in ep.lines for s in ln.shots}) >= 2
        assert sum(bool(s.cam.then) for ln in ep.lines for s in ln.shots) >= 6, "too few long moving takes"


def test_scripts_only_ask_for_sounds_that_exist():
    for path in SCRIPTS:
        for ln in F.Episode.model_validate_json(path.read_text()).lines:
            assert all(k in SFX_KINDS or k == "silence" for _, k in ln.sfx), (path.stem, ln.sfx)


def test_a_prop_is_a_weapon_or_a_thing_and_nothing_unknown_gets_in():
    F.Prop(kind="bus", at=[0, 0, 0])
    for bad in ({"at": [0, 0, 0]}, {"kind": "bus", "weapon": "sword", "at": [0, 0, 0]}, {"kind": "rocket", "at": [0, 0, 0]}):
        with pytest.raises(ValidationError):
            F.Prop(**bad)


def test_cuts_fill_the_voice_and_never_drag():
    ep = F.Episode.model_validate_json(SCRIPTS[0].read_text())
    spans = [(i * 5.0, i * 5.0 + 4.8) for i in range(len(ep.lines))]
    with pytest.raises(ValueError, match="shots must last"):
        F.cut(ep, spans, len(ep.lines) * 5.0)  # a five second line on one shot is too slow


def test_status_reads_progress_from_files(tmp_path):
    assert F.status(tmp_path) is None
    clips = [str(tmp_path / f"{i}.mp4") for i in range(3)]
    Path(clips[0]).touch()
    Path(clips[1] + ".part.mp4").touch()
    (tmp_path / "plan.json").write_text(json.dumps({"title": "T", "part": 1, "sections": [{"name": "a", "clips": clips[:1]}, {"name": "b", "clips": clips[1:2]}, {"name": "c", "clips": clips[2:]}]}))
    st = F.status(tmp_path)
    assert [s["state"] for s in st["sections"]] == ["done", "now", "wait"] and (st["done"], st["total"]) == (1, 3)


def test_only_a_checked_and_unchanged_video_can_be_approved(tmp_path):
    (tmp_path / "v.mp4").write_bytes(b"video")
    pack = {"status": "awaiting_approval", "video": "v.mp4", "video_sha256": F._sha(tmp_path / "v.mp4"), "qc_passed": False}
    save = lambda: (tmp_path / "publish_package.json").write_text(json.dumps(pack))  # noqa: E731
    save()
    with pytest.raises(SystemExit, match="failed its checks"):
        F.approve(tmp_path)
    pack["qc_passed"] = True
    save()
    assert F.approve(tmp_path)["status"] == "approved"
    save()
    (tmp_path / "v.mp4").write_bytes(b"other")
    with pytest.raises(SystemExit, match="changed"):
        F.approve(tmp_path)


def test_batch_knows_each_kind_of_script():
    got = {kind_of(ROOT / p) for p in ("films/fantasy/hero_zero_1.json", "songs/dont.json", "songs_mindset/ego_vs_growth.json", "films/town_no_secrets.json")}
    assert got == {"fantasy", "song", "mindset", "film"}


def test_frame_check_reports_faults_except_the_contact_a_shot_allows(tmp_path, monkeypatch):
    ep = F.Episode.model_validate_json((ROOT / "films" / "fantasy" / "hero_zero_1.json").read_text())
    ep.lines[0] = next(ln for ln in ep.lines if len(ln.shots) == 2)
    ep.lines[0].shots[0].allow = ["feet in the ground"]
    cuts = [{"line": 0, "shot": 0}, {"line": 0, "shot": 1}]
    fault = [{"kind": "feet in the ground"}, {"kind": "floats"}]
    monkeypatch.setattr(F, "_spread", lambda jobs, workers, d: [{"ok": True, "shot": j["check"], "frames": 10, "found": fault} for j in jobs])
    rep = F.check_motion(ep, cuts, [{"cast": {}}, {"cast": {}}], 1, tmp_path)
    assert rep["frames"] == 20
    assert [(f["shot"], f["kind"]) for f in rep["found"]] == [(0, "floats"), (1, "feet in the ground"), (1, "floats")]


def test_captions_move_under_the_mouth_while_a_face_fills_the_picture(tmp_path):
    ep = F.Episode.model_validate_json((ROOT / "films" / "fantasy" / "hero_zero_1.json").read_text())
    ep.lines[0] = next(ln for ln in ep.lines if len(ln.shots) == 2)
    ep.lines[0].shots[0].cam.size, ep.lines[0].shots[1].cam.size = "wide", "close"
    cuts = [{"line": 0, "shot": 0, "frames": 60}, {"line": 0, "shot": 1, "frames": 60}]
    ass = F.captions(ep, [{"word": "one", "start": 0.5, "end": 0.9}, {"word": "over", "start": 1.8, "end": 2.2}, {"word": "two", "start": 2.5, "end": 2.9}], tmp_path / "c.ass", 4, cuts).read_text()
    assert f"540,{F.CAPTION_Y})" in ass.split("ONE")[0].splitlines()[-1] and f"540,{F.CAPTION_Y_FACE})" in ass.split("TWO")[0].splitlines()[-1]
    over = [r for r in ass.splitlines() if r.endswith("}OVER")]  # said over the cut: high before it, low after it
    assert len(over) == 2 and f"540,{F.CAPTION_Y})" in over[0] and f"540,{F.CAPTION_Y_FACE})" in over[1]
    assert ass.count(",Tag,") == 1


def test_captions_drop_when_a_travelling_camera_arrives_at_a_face(tmp_path):
    ep = F.Episode.model_validate_json((ROOT / "films" / "fantasy" / "hero_zero_1.json").read_text())
    i, ln = next((i, ln) for i, ln in enumerate(ep.lines) if ln.shots[0].cam.then and ln.shots[0].cam.then.size == "close" and ln.shots[0].cam.size != "close")
    ass = F.captions(ep, [{"word": "one", "start": 0.2, "end": 0.5}, {"word": "two", "start": 3.4, "end": 3.8}], tmp_path / "c.ass", 4, [{"line": i, "shot": 0, "frames": 120}]).read_text()
    assert f"540,{F.CAPTION_Y})" in ass.split("}ONE")[0].splitlines()[-1] and f"540,{F.CAPTION_Y_FACE})" in ass.split("}TWO")[0].splitlines()[-1]
