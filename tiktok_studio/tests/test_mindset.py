import pytest
from pydantic import ValidationError

from studio.mindset.models import MindsetShort


def _short(n=10, secs=6.2, **beat):
    b = {"text": "Discipline doesn't wait.", "scene": "road", "action": "walk"} | beat
    return {"slug": "t", "title": "T", "caption": "c", "beats": [b | {"seconds": secs}] * n}


def test_short_must_run_over_a_minute():
    MindsetShort.model_validate(_short())
    with pytest.raises(ValidationError):
        MindsetShort.model_validate(_short(n=6))


def test_short_rejects_unknown_foe_and_long_lines():
    with pytest.raises(ValidationError):
        MindsetShort.model_validate(_short(foe="dragon"))
    with pytest.raises(ValidationError):
        MindsetShort.model_validate(_short(text="x" * 60))


def test_poses_keep_limbs_attached():
    from studio.mindset.figure import ACTIONS, skeleton
    for act in ACTIONS:
        for t in (0, 0.3, 1.1, 2.7):
            j = skeleton(act, t, 0.0, 1.0)
            for a, b in (("hip", "neck"), ("neck", "elbow_l"), ("elbow_l", "hand_l"), ("hip", "knee_r"),
                         ("knee_r", "foot_r")):
                d = ((j[a][0] - j[b][0]) ** 2 + (j[a][1] - j[b][1]) ** 2) ** 0.5
                assert 0.1 < d < 0.5, (act, t, a, b, d)


def test_frame_renders_every_scene_and_foe():
    from studio.mindset.render import draw_frame, backdrop
    from studio.mindset.models import Beat
    import typing
    scenes = typing.get_args(Beat.model_fields["scene"].annotation)
    foes = typing.get_args(Beat.model_fields["foe"].annotation)
    for i, (sc, fo) in enumerate(zip(scenes, foes + foes)):
        s = MindsetShort.model_validate(_short(scene=sc, foe=fo, foe_label="COMFORT", labels=["DOUBT"]))
        img = draw_frame(s, 0, backdrop(s, 0), 1.0, 1.0)
        assert img.size == (1080, 1920)


def test_qa_needs_vertical_and_over_a_minute():
    from studio.mindset.render import qa_checks
    assert qa_checks({"width": 1080, "height": 1920, "duration": 75}) == []
    assert qa_checks({"width": 1080, "height": 1920, "duration": 45}) == ["duration"]
    assert qa_checks({"width": 1920, "height": 1080, "duration": 75}) == ["size"]


def test_every_script_in_the_repo_is_valid():
    from pathlib import Path
    files = [f for f in sorted(Path(__file__).parents[1].glob("songs_mindset/*.json")) if f.name != "queue.json"]
    assert files
    for f in files:
        MindsetShort.model_validate_json(f.read_text())


def test_first_beat_must_hook_with_a_foe_or_motion():
    # an opener of a figure standing still gets swiped away; open on the struggle instead
    with pytest.raises(ValidationError):
        MindsetShort.model_validate(_short(action="stand"))
    MindsetShort.model_validate(_short(action="stand", foe="shadow"))
    MindsetShort.model_validate(_short(action="run"))


def test_scripts_never_reuse_a_title_or_line():
    # YouTube refuses templated, mass-produced content: every short is written fresh
    from pathlib import Path
    seen_titles, seen_lines = set(), {}
    for f in sorted(Path(__file__).parents[1].glob("songs_mindset/*.json")):
        if f.name == "queue.json":
            continue
        s = MindsetShort.model_validate_json(f.read_text())
        assert s.title.lower() not in seen_titles, f.name
        seen_titles.add(s.title.lower())
        for b in s.beats:
            key = b.text.lower().strip(" .!?")
            assert seen_lines.setdefault(key, f.name) == f.name, (f.name, b.text, seen_lines[key])


def test_starred_keyword_is_highlighted_and_unstarred():
    import numpy as np
    from PIL import Image
    from studio.mindset.render import HILITE, _headline
    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 255))
    _headline(img, "Comfort is the *trap*", 5.0)
    a = np.asarray(img.convert("RGB")).reshape(-1, 3)
    assert (np.abs(a - np.array(HILITE)).sum(axis=1) < 30).sum() > 500  # keyword drawn in the highlight colour
    plain = Image.new("RGBA", (1080, 1920), (0, 0, 0, 255))
    _headline(plain, "Comfort is the trap", 5.0)
    b = np.asarray(plain.convert("RGB")).reshape(-1, 3)
    assert (np.abs(b - np.array(HILITE)).sum(axis=1) < 30).sum() == 0


def test_research_reads_titles_and_views_from_a_channel_page():
    from studio.mindset.research import parse_shorts
    page = ('<script>var ytInitialData = {"a": [{"accessibilityText": "Hard Work Beats Money, 64 million views - '
            'play Short"}, {"accessibilityText": "Be kind for no reason, 709 thousand views - play Short"}, '
            '{"accessibilityText": "Rise, 830 views - play Short"}]};</script>')
    assert parse_shorts(page) == [("Hard Work Beats Money", 64_000_000), ("Be kind for no reason", 709_000),
                                  ("Rise", 830)]


def test_rising_ranks_only_the_newest_uploads():
    from studio.mindset.research import rising
    newest_first = [("New hit", 900_000), ("New flop", 2_000), ("Old giant", 60_000_000)]
    assert rising(newest_first, recent=2) == [("New hit", 900_000), ("New flop", 2_000)]


def test_trend_score_weights_criteria_and_counts_risk_against():
    from studio.mindset.score import CRITERIA, score
    assert len(CRITERIA) == 10
    best = dict.fromkeys(CRITERIA, 10) | {"risk": 1}
    worst = dict.fromkeys(CRITERIA, 1) | {"risk": 10}
    assert score(best) == 10.0 and score(worst) == 1.0
    assert score(best | {"risk": 10}) < score(best)


def test_scan_reads_google_trends_and_news_feeds():
    from studio.mindset.research import parse_feed
    gt = ('<rss><channel><item><title>bill parcells</title><ht:approx_traffic>20000+</ht:approx_traffic></item>'
          '<item><title>ted &amp; danson</title><ht:approx_traffic>500+</ht:approx_traffic></item></channel></rss>')
    assert parse_feed(gt) == ["bill parcells (20000+)", "ted & danson (500+)"]
    gn = "<rss><channel><title>Top</title><item><title>Storm hits - NBC</title></item></channel></rss>"
    assert parse_feed(gn) == ["Storm hits - NBC"]
