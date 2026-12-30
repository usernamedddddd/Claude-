import hashlib

import numpy as np

from PIL import Image

from studio.film.faces import face_png, face_set
from studio.film.models import FilmExpression
from studio.models import CharacterSpec

from typing import get_args

SPEC = CharacterSpec(name="Max", eye="#1D1D2B", accessory="glasses")


def h(p):
    return hashlib.sha1(p.read_bytes()).hexdigest()


def test_deterministic(tmp_path):
    a = face_png(SPEC, "scared", False, tmp_path / "a.png")
    b = face_png(SPEC, "scared", False, tmp_path / "b.png")
    assert h(a) == h(b)


def test_expressions_and_mouth_differ(tmp_path):
    hashes = {h(face_png(SPEC, e, False, tmp_path / f"{e}.png")) for e in get_args(FilmExpression)}
    assert len(hashes) == len(get_args(FilmExpression))
    assert h(face_png(SPEC, "neutral", True, tmp_path / "o.png")) != h(tmp_path / "neutral.png")


def test_glowing_eyes_are_bright(tmp_path):
    im = Image.open(face_png(SPEC, "glowing", False, tmp_path / "g.png")).convert("RGBA")
    a = np.asarray(im, dtype=float)
    lum = (a[..., :3] @ [0.299, 0.587, 0.114])[a[..., 3] > 200]
    assert lum.max() >= 240


def test_transparent_background(tmp_path):
    im = Image.open(face_png(SPEC, "neutral", False, tmp_path / "n.png")).convert("RGBA")
    w, hgt = im.size
    assert all(im.getpixel(p)[3] == 0 for p in [(0, 0), (w - 1, 0), (0, hgt - 1), (w - 1, hgt - 1)])


def test_face_set_keys(tmp_path):
    fs = face_set(SPEC, tmp_path)
    assert set(fs) == {k for e in get_args(FilmExpression) for k in (e, f"{e}_open")}
    assert all(p.exists() for p in fs.values())
