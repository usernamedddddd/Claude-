"""Drawing primitives shared by the renderer: fonts, colours, easing, text layout."""
from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920  # design space; everything is authored in these units

FONT_DIRS = [
    Path(__file__).resolve().parent.parent / "web" / "fonts",
    Path("/usr/share/fonts/opentype/inter"),
    Path("/usr/share/fonts/truetype/inter"),
    Path("/usr/share/fonts/truetype/dejavu"),
    Path("/usr/share/fonts/truetype/liberation"),
    Path("/Library/Fonts"),
    Path("C:/Windows/Fonts"),
]
FALLBACKS = {
    "Inter-ExtraBold": ["Inter-ExtraBold.otf", "Inter-Bold.otf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf", "arialbd.ttf"],
    "Inter-Bold": ["Inter-Bold.otf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf", "arialbd.ttf"],
    "Inter-SemiBold": ["Inter-SemiBold.otf", "Inter-Medium.otf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf", "arial.ttf"],
    "Inter-Black": ["Inter-Black.otf", "Inter-ExtraBold.otf", "DejaVuSans-Bold.ttf", "arialbd.ttf"],
}


@lru_cache(maxsize=16)
def font_path(name: str) -> str | None:
    for fname in FALLBACKS.get(name, [name, f"{name}.otf", f"{name}.ttf"]):
        for d in FONT_DIRS:
            p = d / fname
            if p.is_file():
                return str(p)
    return None


@lru_cache(maxsize=256)
def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    p = font_path(name)
    size = max(4, int(size))
    if p:
        return ImageFont.truetype(p, size)
    return ImageFont.load_default(size=size)


def hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def mix(a, b, t: float):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def shade(c: str | tuple, f: float):
    rgb = hex_rgb(c) if isinstance(c, str) else c
    if f >= 0:
        return mix(rgb, (255, 255, 255), f)
    return mix(rgb, (0, 0, 0), -f)


# ---- easing -------------------------------------------------------------
def clamp(x, lo=0.0, hi=1.0):
    return lo if x < lo else hi if x > hi else x


def ease_out_cubic(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_in_out(t):
    t = clamp(t)
    return 3 * t * t - 2 * t * t * t


def ease_out_back(t, s=1.70158):
    t = clamp(t) - 1
    return t * t * ((s + 1) * t + s) + 1


def spring(t, freq=4.5, decay=6.0):
    """Overshooting spring from 0 to 1 (pop-in animation)."""
    if t <= 0:
        return 0.0
    return 1 - math.exp(-decay * t) * math.cos(freq * 2 * math.pi * t * 0.5)


# ---- text ---------------------------------------------------------------
def wrap(text: str, fnt: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if fnt.getlength(trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_text(text: str, name: str, max_w: int, max_h: int, start: int, min_size: int = 20):
    size = start
    while size > min_size:
        f = font(name, size)
        lines = wrap(text, f, max_w)
        lh = int(size * 1.12)
        if len(lines) * lh <= max_h and all(f.getlength(l) <= max_w for l in lines):
            return f, lines, lh
        size = int(size * 0.92)
    f = font(name, min_size)
    return f, wrap(text, f, max_w), int(min_size * 1.12)


def draw_text_block(img: Image.Image, text: str, box: tuple[int, int, int, int], name: str, size: int,
                    fill=(255, 255, 255), stroke=(0, 0, 0), stroke_w: int = 0, align="center",
                    shadow: bool = True, scale: float = 1.0, alpha: float = 1.0):
    """Draw wrapped text centred in ``box`` with optional pop ``scale`` and ``alpha``."""
    x0, y0, x1, y1 = box
    f, lines, lh = fit_text(text, name, x1 - x0, y1 - y0, size)
    if scale != 1.0 or alpha < 1.0:
        layer = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
        _draw_lines(layer, lines, f, lh, (0, 0, x1 - x0, y1 - y0), fill, stroke, stroke_w, align, shadow)
        if alpha < 1.0:
            a = layer.getchannel("A").point(lambda v: int(v * alpha))
            layer.putalpha(a)
        if scale != 1.0 and scale > 0.01:
            nw, nh = max(1, int(layer.width * scale)), max(1, int(layer.height * scale))
            layer = layer.resize((nw, nh), Image.BILINEAR)
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        img.alpha_composite(layer, (cx - layer.width // 2, cy - layer.height // 2)) if img.mode == "RGBA" else img.paste(layer, (cx - layer.width // 2, cy - layer.height // 2), layer)
        return
    _draw_lines(img, lines, f, lh, box, fill, stroke, stroke_w, align, shadow)


def _draw_lines(img, lines, f, lh, box, fill, stroke, stroke_w, align, shadow):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    total = lh * len(lines)
    y = y0 + (y1 - y0 - total) // 2
    for line in lines:
        lw = f.getlength(line)
        x = x0 + (x1 - x0 - lw) / 2 if align == "center" else x0
        if shadow:
            off = max(2, f.size // 18)
            d.text((x + off, y + off * 1.5), line, font=f, fill=(0, 0, 0, 110))
        d.text((x, y), line, font=f, fill=fill, stroke_width=stroke_w, stroke_fill=stroke)
        y += lh


def rounded(d: ImageDraw.ImageDraw, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)
