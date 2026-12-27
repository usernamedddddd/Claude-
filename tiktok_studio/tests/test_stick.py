"""The widescreen stick-figure stories: every shot draws, and the timing helpers hold."""
from pathlib import Path

import pytest

skia = pytest.importorskip("skia")

from studio.render.audio import sfx  # noqa: E402
from studio.stick import draw as D  # noqa: E402
from studio.stick.render import Shot, frame, load, srt  # noqa: E402

STORIES = sorted((Path(__file__).parents[1] / "longform").glob("*.py"))


@pytest.mark.parametrize("path", STORIES, ids=lambda p: p.stem)
def test_every_shot_draws_and_every_sound_exists(path):
    surf = skia.Surface(D.W, D.H)
    for i, s in enumerate(load(str(path))["SHOTS"]):
        assert s.say or s.hold > 0, i
        assert frame(surf, s, 2.0, 4.0).shape == (1080, 1920, 4)
        for _, kind in s.sfx:
            assert kind == "silence" or len(sfx(kind)) > 1, (i, kind)


def test_a_sleeper_stops_where_they_drop(monkeypatch):
    drawn = []
    monkeypatch.setattr(D, "body", lambda c, who, x, *a, **k: drawn.append(x))
    f = D.fig("you", 0, "walk", to=100, fall_at=0.5)
    for p in (0.25, 0.5, 1.0):
        f(skia.Surface(8, 8).getCanvas(), p * 4, p)
    assert drawn == [50, 100, 100]


def test_subtitles_skip_silent_shots():
    out = srt([Shot("Hello."), Shot("", hold=1), Shot("Bye.")],
              [{"start": 0, "speech": 1.5}, {"start": 2, "speech": 0}, {"start": 63, "speech": 1}])
    assert out.count("-->") == 2 and "00:01:03,000 --> 00:01:04,000" in out
