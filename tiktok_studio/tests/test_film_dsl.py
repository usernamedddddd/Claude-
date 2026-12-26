from studio.film.dsl import shot


def test_shot_string_fills_defaults_and_optional_fields():
    s = shot("hall|You,idle,scared;Mia,talk,,You|medium,push_in,You|horror_dark||thing")
    assert [c["expression"] for c in s["characters"]] == ["scared", "neutral"]
    assert s["characters"][1]["look_at"] == "You" and s["effects"] == [] and s["monster"] == "thing"
    assert shot("town||aerial,push_in|night_blue|fog,shake")["effects"] == ["fog", "shake"]
