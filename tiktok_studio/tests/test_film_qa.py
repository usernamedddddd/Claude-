import subprocess

import pytest

from studio.film.qa import check_film, narration_length_ok

WORDS = [{"word": "hi", "start": 0.5, "end": 0.9}]
RENDER = {"failed": {}, "pending": [], "signatures": [{"Mia": "a1"}, {"Mia": "a1", "Leo": "b2"}]}


def _video(path, secs, vf="", size="1080x1920"):
    src = f"testsrc2=s={size}:r=30:d={secs}"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", src, "-f", "lavfi", "-i",
                    f"sine=f=220:d={secs},volume=0.3", "-filter_complex",
                    f"[0:v]{vf or 'null'}[v];[1:a]loudnorm=I=-14:TP=-1.5:LRA=11[a]", "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000",
                    "-t", str(secs), str(path)], check=True)
    return path


def _by_name(res):
    return {c["name"]: c for c in res["checks"]}


@pytest.fixture(scope="module")
def good(tmp_path_factory):
    return _video(tmp_path_factory.mktemp("qa") / "good.mp4", 61)


def test_good_video_passes(good):
    res = check_film(good, None, WORDS, RENDER, 61.0)
    assert res["passed"], [c for c in res["checks"] if not c["ok"]]
    assert (good.parent / "contact.png").exists()


def test_black_second_fails(tmp_path):
    v = _video(tmp_path / "b.mp4", 4, vf="drawbox=enable='between(t,1,2)':c=black:t=fill")
    c = _by_name(check_film(v, None, WORDS, RENDER, 4.0))
    assert not c["black"]["ok"] and not c["duration"]["ok"]


def test_two_signatures_for_one_character_fail(tmp_path):
    v = _video(tmp_path / "c.mp4", 2)
    bad = RENDER | {"signatures": [{"Mia": "a1"}, {"Mia": "zz"}]}
    c = _by_name(check_film(v, None, WORDS, bad, 2.0))
    assert not c["cast_consistent"]["ok"] and "Mia" in c["cast_consistent"]["detail"]


def test_failed_or_pending_shots_fail(tmp_path):
    v = _video(tmp_path / "d.mp4", 2)
    c = _by_name(check_film(v, None, WORDS, RENDER | {"pending": ["k"]}, 2.0))
    assert not c["shots_complete"]["ok"]


def test_words_outside_span_and_wrong_format_fail(tmp_path):
    v = _video(tmp_path / "e.mp4", 2, size="720x1280")
    c = _by_name(check_film(v, None, [{"word": "x", "start": 1.5, "end": 2.6}], RENDER, 2.0))
    assert not c["subs_in_span"]["ok"] and not c["format"]["ok"]


@pytest.mark.parametrize("s,ok", [(59.9, False), (60.0, True), (90.0, True), (90.1, False)])
def test_narration_length_bounds(s, ok):
    assert narration_length_ok(s) is ok
