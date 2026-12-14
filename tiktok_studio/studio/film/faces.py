"""Painted 2D faces for blocky characters: transparent PNGs swapped per expression and mouth state."""
from __future__ import annotations

from pathlib import Path
from typing import get_args

from PIL import Image, ImageDraw, ImageFilter

from ..models import CharacterSpec
from .models import FilmExpression

SS = 2  # supersample, then downscale for clean edges
INK = (24, 20, 28, 255)
WHITE = (255, 255, 255, 255)


def _rgb(hex_: str) -> tuple:
    h = hex_.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def face_png(spec: CharacterSpec, expression: str, mouth_open: bool, out: Path, size: int = 512) -> Path:
    S = size * SS
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    eye = _rgb(spec.eye)
    lw = S // 40
    ex, ey, r = (S * 0.32, S * 0.68), S * 0.44, S * 0.075

    def oval(cx, cy, rx, ry, fill, **kw):
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=fill, **kw)

    def brow(cx, tilt):  # tilt > 0: inner end lower (angry); < 0: inner end higher (sad/scared)
        side = 1 if cx < S / 2 else -1
        y = ey - r * 2.0
        d.line([(cx - side * r * 1.1, y), (cx + side * r * 1.1, y + tilt * r)], fill=INK, width=lw)

    if expression == "glowing":
        glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        g = ImageDraw.Draw(glow)
        for cx in ex:
            g.ellipse([cx - r * 2.2, ey - r * 1.6, cx + r * 2.2, ey + r * 1.6], fill=(255, 200, 60, 170))
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(S // 30)))
        for cx in ex:
            oval(cx, ey, r * 1.3, r * 0.8, (255, 250, 225, 255))
    elif expression == "sleeping":
        for cx in ex:
            d.arc([cx - r, ey - r * 0.6, cx + r, ey + r * 0.8], 20, 160, fill=INK, width=lw)
    elif expression == "happy":
        for cx in ex:
            d.arc([cx - r, ey - r, cx + r, ey + r * 1.2], 200, 340, fill=INK, width=lw + 2)
    elif expression in ("scared", "shocked"):
        k = 1.5 if expression == "shocked" else 1.25
        for cx in ex:
            oval(cx, ey, r * k, r * k * 1.15, WHITE, outline=INK, width=lw // 2)
            oval(cx, ey, r * 0.35, r * 0.35, eye)
            if expression == "scared":
                brow(cx, -0.8)
    else:  # neutral, angry, sad
        for cx in ex:
            oval(cx, ey, r * 0.75, r * 1.05, eye)
            oval(cx - r * 0.25, ey - r * 0.4, r * 0.22, r * 0.22, WHITE)
            if expression == "angry":
                brow(cx, 0.9)
            elif expression == "sad":
                brow(cx, -0.9)

    if spec.accessory == "glasses":
        for cx in ex:
            d.ellipse([cx - r * 1.8, ey - r * 1.6, cx + r * 1.8, ey + r * 1.6], outline=INK, width=lw)
        d.line([(ex[0] + r * 1.8, ey), (ex[1] - r * 1.8, ey)], fill=INK, width=lw)

    mx, my, mw = S * 0.5, S * 0.72, S * 0.11
    if mouth_open or expression == "shocked":
        oval(mx, my, mw * 0.7, mw * (0.75 if expression == "shocked" else 0.5), (70, 20, 30, 255), outline=INK, width=lw // 2)
    elif expression in ("happy", "neutral", "glowing"):
        span = 1.0 if expression == "happy" else 0.7
        d.arc([mx - mw * span, my - mw * 0.8, mx + mw * span, my + mw * 0.6], 20, 160, fill=INK, width=lw)
    elif expression in ("sad", "scared"):
        d.arc([mx - mw * 0.7, my, mx + mw * 0.7, my + mw], 200, 340, fill=INK, width=lw)
    elif expression == "angry":
        d.line([(mx - mw * 0.7, my + mw * 0.2), (mx + mw * 0.7, my + mw * 0.2)], fill=INK, width=lw)
    elif expression == "sleeping":
        oval(mx, my + mw * 0.2, mw * 0.18, mw * 0.18, INK)

    out.parent.mkdir(parents=True, exist_ok=True)
    im.resize((size, size), Image.LANCZOS).save(out, optimize=False)
    return out


def face_set(spec: CharacterSpec, out_dir: Path) -> dict[str, Path]:
    res = {}
    for e in get_args(FilmExpression):
        res[e] = face_png(spec, e, False, out_dir / f"{e}.png")
        res[f"{e}_open"] = face_png(spec, e, True, out_dir / f"{e}_open.png")
    return res
