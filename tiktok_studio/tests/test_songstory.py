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


def test_active_word_follows_speech():
    from studio.songstory.captions import active_word
    ch = {"words": [w("He", 0), w("bought", .3), w("it", .6)], "start": 0, "end": 1}
    assert active_word(ch, 0.1) == 0
    assert active_word(ch, 0.45) == 1  # between words: the last spoken one stays lit
    assert active_word(ch, 0.9) == 2


def test_mouth_opens_only_while_a_word_is_spoken():
    from studio.songstory.motion import mouth_level
    words = [w("Hello", 1.0)]
    assert mouth_level(words, 0.5) == 0
    assert mouth_level(words, 1.1) > 0
    assert mouth_level(words, 1.5) == 0


def test_arms_ease_from_previous_pose():
    from studio.songstory.art import POSES
    from studio.songstory.motion import arm_angles
    assert arm_angles("idle", "celebrate", 0.0) == POSES["idle"]
    assert arm_angles("idle", "celebrate", 1.0) == POSES["celebrate"]
    mid = arm_angles("idle", "celebrate", 0.1)
    assert POSES["idle"][0] < mid[0] < POSES["celebrate"][0] + 30


def test_camera_always_covers_the_frame():
    from studio.songstory.motion import camera
    for i in range(8):
        for tb in (0, 0.2, 1, 3, 6):
            z, dx, dy = camera(i, tb, kick=1.0)
            assert z >= 1.0
            assert abs(dx) <= (1080 - 1080 / z) / 2 + 1e-6
            assert abs(dy) <= (1920 - 1920 / z) / 2 + 1e-6


def test_frame_with_speech_renders_two_actors():
    from studio.songstory.render import draw_frame, beat_backdrop
    s = _story(actors=[{"name": "Lil", "pose": "talk"}, {"name": "Lil", "x": .7, "pose": "celebrate"}])
    story = SongStory.model_validate(s)
    words = [w("Hello", 0.4), w("there.", 0.7)]
    img = draw_frame(story, 0, beat_backdrop(story, 0), t_in_beat=0.5, t=0.5,
                     chunk={"words": words, "start": 0.4, "end": 1}, words=words)
    assert img.size == (1080, 1920)


def test_rain_streaks_never_span_the_frame():
    from studio.songstory.art import rain_layer
    for t in (0.0, 0.37, 1.9, 4.2):
        a = rain_layer(t, 3).getchannel("A")
        for y in range(0, 1920, 7):
            row = [a.getpixel((x, y)) for x in range(0, 1080, 4)]
            assert sum(v > 0 for v in row) < 60


def test_lit_word_keeps_its_spaces():
    import numpy as np
    from studio.songstory.render import _caption
    img = np.array(_caption(("HE", "RECORDED", "IT"), (), "warm", active=1, age=0.0).getchannel("A"))
    cols = img[100:200].max(axis=0) > 0
    runs = np.flatnonzero(np.diff(cols.astype(int)) == 1)  # starts of inked runs
    assert len(runs) >= 3  # three separate words, not one smeared block


def test_qa_needs_over_a_minute_for_tiktok_rewards():
    from studio.songstory.render import qa_checks
    assert qa_checks({"width": 1080, "height": 1920, "duration": 61.5}) == []
    assert qa_checks({"width": 1080, "height": 1920, "duration": 48.0}) == ["duration"]
    assert qa_checks({"width": 1080, "height": 1920, "duration": 130.0}) == ["duration"]
