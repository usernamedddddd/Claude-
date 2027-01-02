import copy

import pytest
from pydantic import ValidationError

from studio.film.models import FilmScript
from studio.models import CharacterSpec

SAMPLE = {
    "title": "The Silo Under Maple Street",
    "hook": "Every house on Maple Street hums at 3 AM.",
    "cast": [{"name": "Max", "shirt": "#2a5bd7", "accessory": "glasses"},
             {"name": "Dr Vale", "accessory": "lab_coat", "head": "block"}],
    "sets": [{"id": "room", "kind": "bedroom"}, {"id": "lab", "kind": "lab", "props": ["console"]}],
    "monsters": [{"id": "giant", "kind": "giant"}],
    "lines": [
        {"narration": "Every house on Maple Street hums at 3 AM.",
         "shots": [{"set": "room", "characters": [{"name": "Max", "action": "sleep", "expression": "sleeping"}],
                    "camera": {"type": "wide", "move": "push_in"}, "lighting": "night_blue"}]},
        {"narration": "Max followed the sound.", "sfx": ["footsteps"],
         "shots": [{"set": "room", "characters": [{"name": "Max", "action": "walk"}],
                    "camera": {"type": "medium", "move": "track", "subject": "Max"}, "lighting": "night_blue"},
                   {"set": "lab", "characters": [{"name": "Dr Vale", "action": "type", "look_at": "Max"}],
                    "camera": {"type": "over_shoulder", "move": "hold", "subject": "Dr Vale"}, "lighting": "lab_white"}]},
        {"narration": "Something under the lab woke up.",
         "shots": [{"set": "lab", "monster": "giant", "camera": {"type": "low_angle", "move": "tilt_reveal", "subject": "giant"},
                    "lighting": "alarm_red", "effects": ["fog", "glowing_eyes"]}]},
    ],
    "caption": "Never follow the hum. (fictional story)",
    "hashtags": ["horrorstory", "fiction"],
}


def deep():
    return copy.deepcopy(SAMPLE)


def test_valid_script_roundtrips():
    s = FilmScript.model_validate(deep())
    assert s.lines[0].shots[0].camera.type == "wide"
    assert FilmScript.model_validate_json(s.model_dump_json()) == s


def test_unknown_set_rejected():
    bad = deep()
    bad["lines"][0]["shots"][0]["set"] = "nope"
    with pytest.raises(ValidationError, match="nope"):
        FilmScript.model_validate(bad)


def test_unknown_character_rejected():
    bad = deep()
    bad["lines"][0]["shots"][0]["characters"][0]["name"] = "Ghost"
    with pytest.raises(ValidationError, match="Ghost"):
        FilmScript.model_validate(bad)


def test_unknown_look_at_and_subject_rejected():
    bad = deep()
    bad["lines"][1]["shots"][1]["characters"][0]["look_at"] = "Nobody"
    with pytest.raises(ValidationError, match="Nobody"):
        FilmScript.model_validate(bad)
    bad = deep()
    bad["lines"][1]["shots"][0]["camera"]["subject"] = "Phantom"
    with pytest.raises(ValidationError, match="Phantom"):
        FilmScript.model_validate(bad)


def test_unknown_monster_rejected():
    bad = deep()
    bad["lines"][2]["shots"][0]["monster"] = "kraken"
    with pytest.raises(ValidationError, match="kraken"):
        FilmScript.model_validate(bad)


def test_shot_count_bounds():
    for n in (0, 5):
        bad = deep()
        bad["lines"][0]["shots"] = bad["lines"][0]["shots"][:1] * n
        with pytest.raises(ValidationError):
            FilmScript.model_validate(bad)


def test_parts_bounds():
    bad = deep()
    bad.update(part=3, parts=2)
    with pytest.raises(ValidationError, match="part"):
        FilmScript.model_validate(bad)


def test_old_characterspec_still_valid():
    c = CharacterSpec(name="A", accessory="glasses", hair_style="bun")
    assert c.shirt == "" and c.head == "block"


def test_style_defaults_to_blocky_and_accepts_toon():
    import pytest
    from pydantic import ValidationError
    assert FilmScript.model_validate(SAMPLE).style == "blocky"
    assert FilmScript.model_validate(SAMPLE | {"style": "toon"}).style == "toon"
    with pytest.raises(ValidationError):
        FilmScript.model_validate(SAMPLE | {"style": "anime"})


def test_new_say_entry_does_not_reuse_the_old_reading(tmp_path, monkeypatch):
    from unittest.mock import MagicMock

    from studio.integrations import tts as T
    said = []

    def fake(text, out, *a):
        said.append(T._spoken(text))
        out.write_bytes(b"x")
        return T.TTSResult(out, 1.0, [], "kokoro", "")
    t = T.TTS(MagicMock(media_dir=tmp_path, elevenlabs_voice_id=""), MagicMock())
    monkeypatch.setattr(t, "provider", lambda p: "kokoro")
    monkeypatch.setattr(t, "_kokoro", fake)
    for reading in ("Zed", "Zed", "Zee"):
        monkeypatch.setitem(T.SAY, "Zdd", reading)
        t.synth("Hi Zdd.", tmp_path / "o.wav")
    assert said == ["Hi Zed.", "Hi Zee."]
