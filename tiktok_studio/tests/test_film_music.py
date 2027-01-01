import pytest

from studio.film.assemble import _groups, subtitles_ass
from studio.film.dsl import film
from studio.film.pipeline import _jobs
from studio.film.timing import ShotTime

GOOD = dict(style="music", song="S", artist="A", sources=["https://a.test", "https://b.test"], title="T", hook="H", caption="c", hashtags=[])
LINES = [("One.", [], [], ["dream||medium,push_in|portal_glow|dust|tape: MONSTER / 2014"]),
         ("[theory] Two.", [], ["boom"], ["stage|You,rap,smug|medium,orbit,You|portal_glow"]), ("[take] Three.", [], [], ["dream||medium,push_in|portal_glow"])]


@pytest.fixture(autouse=True)
def _films_dir(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "films").mkdir()


def make(lines=LINES, **k):
    return film("x", ["You"], lines, {"dream": "dream", "stage": "stage"}, **(GOOD | k))


def test_labels_props_beat_and_cuts_reach_the_renderer(tmp_path):
    f = make()
    assert [(x.claim, x.narration) for x in f.lines] == [("fact", "One."), ("theory", "Two."), ("take", "Three.")]
    j = _jobs(f, [ShotTime(i, 0, i * 2.0, i * 2.0 + 2, 30) for i in range(3)], tmp_path)
    assert j[0]["shot"]["hero"] == "tape: MONSTER/2014" and j[0]["bpm"] > 0 and j[2]["t0"] == 4.0
    assert "cut_in" not in j[0] and (j[0]["cut_out"], j[1]["cut_in"]) == ("flash", "flash") and (j[1]["cut_out"], j[2]["cut_in"]) == ("whip", "whip")


@pytest.mark.parametrize("bad,why", [(dict(sources=["https://a.test"]), "two sources"), (dict(song=""), "needs song"), (dict(style="cartoon"), "unknown hero")])
def test_a_breakdown_without_sources_or_in_another_style_is_refused(bad, why):
    with pytest.raises(ValueError, match=why):
        make(**bad)


def test_captions_group_words_and_label_theories(tmp_path):
    w = [dict(word=x, start=i * 0.3, end=i * 0.3 + 0.25) for i, x in enumerate("The beat switches. Then he sings".split())]
    assert [[x["word"] for x in g] for g in _groups(w)] == [["The", "beat", "switches."], ["Then", "he", "sings"]]
    ass = subtitles_ass(w, {"beat"}, tmp_path / "s.ass", style="music", title="T", song=("S", "A"), labels=[(0, 1, "theory")]).read_text()
    assert "THEORY, NOT CONFIRMED" in ass and "S  |  A" in ass and ass.count(",Word,") == len(w)


def test_caption_groups_never_overlap():
    from studio.film.assemble import _music_ass
    words = [{"word": w, "start": a, "end": b} for w, a, b in (("at", 0.0, 0.3), ("home.", 0.3, 0.6), ("He", 0.6, 0.9))]
    rows = [r.split(",")[1:3] for r in _music_ass(words, set(), 1080, 1363, ("", ""), [])]
    assert all(end <= start for (_, end), (start, _) in zip(rows, rows[1:]))
