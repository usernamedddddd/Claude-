import pytest

from studio.film.dsl import CAST, LOOKS, shot
from studio.film.models import FilmScript


def test_shot_string_fills_defaults_and_optional_fields():
    s = shot("hall|You,idle,scared;Mia,talk,,You|medium,push_in,You|horror_dark||thing")
    assert [c["expression"] for c in s["characters"]] == ["scared", "neutral"]
    assert s["characters"][1]["look_at"] == "You" and s["effects"] == [] and s["monster"] == "thing"
    assert shot("town||aerial,push_in|night_blue|fog,shake")["effects"] == ["fog", "shake"]


def _script(char: str) -> dict:
    line = dict(narration="Hi.", shots=[shot(f"bed|{char}|medium,push_in,You|night_blue")])
    return dict(title="t", hook="h", cast=[CAST["You"]], looks={"You": LOOKS["You"]}, sets=[dict(id="bed", kind="bedroom")],
                lines=[line], caption="c", hashtags=[])


def test_a_look_changes_clothes_but_not_the_person():
    f = FilmScript(**_script("You:pj,idle"))
    day, night = f.dressed("You"), f.dressed("You", "pj")
    assert (day.skin, day.hair) == (night.skin, night.hair) and day.shirt != night.shirt and "scarf" not in night.wear
    with pytest.raises(ValueError, match="unknown look"):
        FilmScript(**_script("You:tuxedo,idle"))


def test_every_look_of_the_returning_cast_is_valid():
    for name, looks in LOOKS.items():
        base = _script("You,idle") | dict(cast=[CAST["You"]] + ([CAST[name]] if name != "You" else []), looks={name: looks})
        assert FilmScript(**base)
