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
