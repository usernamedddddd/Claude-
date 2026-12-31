import numpy as np
import pytest

from studio.agents.qa import loudness
from studio.film.audio import film_cues, film_mix
from studio.film.models import Line
from studio.film.timing import ShotTime
from studio.render.audio import SR, sfx, write_wav


@pytest.mark.parametrize("kind", ["machine_hum", "explosion", "growl", "drone"])
def test_new_sfx_kinds_are_audible(kind):
    x = sfx(kind)
    assert len(x) > SR * 0.3 and np.abs(x).max() > 0.05


@pytest.mark.parametrize("kind,n,size,power,moment", [
    ("pop", 3969, 276.175309, 49.6979187, 251057.442),
    ("whoosh", 18522, 1224.45378, 195.258102, 12279878.9),
    ("door", 39690, 2117.92852, 329.654225, 39118513.5),
    ("impact", 30869, 3732.67298, 1275.5826, 25371048.2),
])
def test_existing_sfx_unchanged(kind, n, size, power, moment):
    x = sfx(kind).astype(np.float64)
    assert len(x) == n
    # not a hash of the bytes: numpy's last digit depends on the processor (with or without AVX-512)
    assert [np.abs(x).sum(), (x * x).sum(), (np.abs(x) * np.arange(n)).sum()] == pytest.approx([size, power, moment], rel=1e-6)


def _shot(set_id):
    return {"set": set_id, "camera": {"type": "wide"}, "lighting": "night_blue"}


def test_cues_spread_over_shots_and_whoosh_on_set_change():
    lines = [Line(narration="a b", shots=[_shot("x"), _shot("x")], sfx=["door", "footsteps"]),
             Line(narration="c d", shots=[_shot("y")], sfx=["growl"])]
    times = [ShotTime(0, 0, 0.0, 1.0, 15), ShotTime(0, 1, 1.0, 2.0, 15), ShotTime(1, 0, 2.0, 3.0, 15)]
    assert film_cues(lines, times) == [(0.0, "door"), (1.0, "footsteps"), (2.0, "whoosh"), (2.0, "growl")]


def test_more_cues_than_shots_reuse_last_shot():
    lines = [Line(narration="a", shots=[_shot("x")], sfx=["door", "impact"])]
    assert film_cues(lines, [ShotTime(0, 0, 0.5, 2.0, 22)]) == [(0.5, "door"), (0.5, "impact")]


def test_film_mix_hits_minus_14_lufs(tmp_path):
    t = np.arange(int(2.0 * SR)) / SR
    voice = (np.sin(2 * np.pi * 220 * t) * 0.05 * (1 + np.sin(2 * np.pi * 3 * t))).astype(np.float32)
    write_wav(tmp_path / "v.wav", voice)
    out = film_mix([(0.5, tmp_path / "v.wav"), (3.0, tmp_path / "v.wav")], [(1.0, "explosion"), (2.5, "whoosh")],
                   "mysterious", 6.0, 1, tmp_path / "mix.wav")
    assert abs(loudness(str(out)) - (-14)) <= 1.5
