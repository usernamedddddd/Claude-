import pytest

from studio.db import DB
from studio.film.models import FilmScript
from studio.film.series import lock_series

from .test_film_models import deep


def script(part=1, parts=2, series="maple", **edit):
    d = deep()
    d.update(series_id=series, part=part, parts=parts)
    for k, v in edit.items():
        d[k] = v
    return FilmScript.model_validate(d)


@pytest.fixture
def db(tmp_path):
    return DB(tmp_path / "s.db")


def test_part1_stores_and_part2_identical_passes(db):
    lock_series(db, script(1))
    assert db.one("SELECT series_id FROM series_casts WHERE series_id='maple'")
    out = lock_series(db, script(2))
    assert out.cast == script(1).cast


def test_part2_recolouring_a_character_rejected(db):
    lock_series(db, script(1))
    cast = deep()["cast"]
    cast[0]["shirt"] = "#ff0000"
    with pytest.raises(ValueError, match="Max"):
        lock_series(db, script(2, cast=cast))


def test_part2_dropping_a_set_rejected(db):
    lock_series(db, script(1))
    d = deep()
    sets = [s for s in d["sets"] if s["id"] == "room"]
    lines = [ln for ln in d["lines"] if all(sh["set"] == "room" for sh in ln["shots"])]
    with pytest.raises(ValueError, match="lab"):
        lock_series(db, script(2, sets=sets, lines=lines))


def test_part2_without_part1_rejected(db):
    with pytest.raises(ValueError, match="part 1"):
        lock_series(db, script(2))


def test_no_series_is_noop(db):
    s = script(1, 1, series="")
    assert lock_series(db, s) is s
    assert db.one("SELECT COUNT(*) n FROM series_casts")["n"] == 0


def test_part2_redefining_a_set_rejected(db):
    lock_series(db, script(1))
    sets = deep()["sets"]
    sets[0]["palette"] = ["#123456"]
    with pytest.raises(ValueError, match=sets[0]["id"]):
        lock_series(db, script(2, sets=sets))


def test_part1_rerun_may_change_its_cast(db):
    """Part 1 failing validation and being fixed must not lock the series to the broken cast."""
    lock_series(db, script(1))
    cast = deep()["cast"]
    cast[0]["shirt"] = "#ff0000"
    lock_series(db, script(1, cast=cast))
    lock_series(db, script(2, cast=cast))
