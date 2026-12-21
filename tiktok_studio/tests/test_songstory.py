import pytest
from pydantic import ValidationError

from studio.songstory.captions import chunks
from studio.songstory.models import SongStory


def w(word, s):
    return {"word": word, "start": s, "end": s + 0.2}


def test_chunks_group_three_words_and_break_on_punctuation():
    words = [w("He", 0), w("bought", .3), w("the", .6), w("beat.", .9), w("Thirty", 1.2), w("dollars", 1.5)]
    got = chunks(words, max_words=3)
    assert [[x["word"] for x in c["words"]] for c in got] == [["He", "bought", "the"], ["beat."], ["Thirty", "dollars"]]
    assert got[0]["start"] == 0 and got[0]["end"] == got[1]["start"]  # a chunk stays up until the next one
    assert got[-1]["end"] == pytest.approx(1.7)


def test_chunks_break_long_words():
    words = [w("Extraordinarily", 0), w("unbelievable", .5), w("story", 1)]
    got = chunks(words, max_words=3, max_chars=20)
    assert [[x["word"] for x in c["words"]] for c in got] == [["Extraordinarily"], ["unbelievable", "story"]]


def _story(**beat):
    b = {"text": "Hello there.", "scene": "club", "actors": [{"name": "Lil"}]} | beat
    return {"song": "S", "artist": "A", "title": "T", "caption": "c", "cast": [{"name": "Lil"}], "beats": [b],
            "sources": ["https://example.com"]}


def test_story_validates_actor_scene_and_prop():
    SongStory.model_validate(_story(prop="heart"))
    with pytest.raises(ValidationError):
        SongStory.model_validate(_story(actors=[{"name": "Nobody"}]))
    with pytest.raises(ValidationError):
        SongStory.model_validate(_story(scene="moon_base"))
    with pytest.raises(ValidationError):
        SongStory.model_validate(_story(prop="spaceship"))


def test_story_needs_sources():
    s = _story()
    s["sources"] = []
    with pytest.raises(ValidationError):
        SongStory.model_validate(s)


def test_frame_renders_at_full_size():
    from studio.songstory.render import draw_frame, beat_backdrop
    story = SongStory.model_validate(_story(prop="calendar", prop_text="2018"))
    bg = beat_backdrop(story, 0)
    img = draw_frame(story, 0, bg, t_in_beat=0.5, t=0.5, chunk={"words": [w("Hello", 0)], "start": 0, "end": 1})
    assert img.size == (1080, 1920)
