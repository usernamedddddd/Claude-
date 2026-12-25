"""Flat vector art for song stories: big-head chibi characters, night-city scenes and pop-in props.

Everything is drawn with Pillow at 2x and downsampled, so edges stay smooth. Characters and props are
cached by their parameters; a video re-uses a few dozen sprites.
"""
from __future__ import annotations

import math
import random
from functools import lru_cache

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from ..render.canvas import font, hex_rgb, shade
from .models import Char

W, H = 1080, 1920
INK = (28, 22, 38)
SS = 2

# ---------------------------------------------------------------- characters

CH_W, CH_H = 760, 900  # sprite box at scale 1 (before supersampling)

# arm angles in degrees from the shoulder (0 = right, 90 = down): (left, right)
POSES = {
    "idle": (102, 78), "talk": (112, 28), "point": (102, -12), "shrug": (205, -25), "celebrate": (238, -58),
    "phone": (58, 122), "mic": (102, 214), "sit": (70, 110), "guitar": (40, 150),
}


def _rgb(c):
    return hex_rgb(c) if isinstance(c, str) else c


def _capsule(d, p0, p1, width, fill, o):
    for col, wd in ((INK, width + 2 * o), (fill, width)):
        d.line([p0, p1], fill=col, width=int(wd))
        for x, y in (p0, p1):
            r = wd / 2
            d.ellipse((x - r, y - r, x + r, y + r), fill=col)


def _oval(d, box, fill, o):
    d.ellipse(box, fill=fill, outline=INK, width=int(o))


def _rrect(d, box, r, fill, o):
    d.rounded_rectangle(box, radius=int(r), fill=fill, outline=INK, width=int(o))


def _cel(img, box, r, base, o, ell=False):
    """Cel shading inside a shape: a shadow on the lower right and a thin rim light on the upper left."""
    x0, y0, x1, y1 = box[0] + o, box[1] + o, box[2] - o, box[3] - o
    sz = (x1 - x0) * 0.16

    def mask(dx, dy):
        m = Image.new("L", img.size, 0)
        md = ImageDraw.Draw(m)
        b = (x0 + dx, y0 + dy, x1 + dx, y1 + dy)
        md.ellipse(b, fill=255) if ell else md.rounded_rectangle(b, radius=int(max(1, r - o)), fill=255)
        return m

    inside = mask(0, 0)
    img.paste(shade(base, -0.2), mask=ImageChops.subtract(inside, mask(-sz * 0.55, -sz * 0.4)).point(
        lambda v: v * 4 // 5))
    img.paste(shade(base, 0.32), mask=ImageChops.subtract(inside, mask(sz * 0.22, sz * 0.22)).point(
        lambda v: v * 3 // 4))


@lru_cache(maxsize=320)
def _char_sprite(spec_json: str, expr: str, pose: str, blink: bool, arms: tuple, mouth: int) -> Image.Image:
    c = Char.model_validate_json(spec_json)
    w, h = CH_W * SS, CH_H * SS
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    u = h / 100  # one unit = 1% of sprite height
    o = 0.55 * u  # outline width
    P = lambda x, y: (w / 2 + (x - 50) * u, y * u)  # noqa: E731  (x and y share one unit)
    skin, outfit, pants = _rgb(c.skin), _rgb(c.outfit), _rgb(c.pants)
    hair = _rgb(c.hair)
    cx = 50
    sit = pose == "sit"

    # hair / hood behind the head
    hx, hy, hr = cx, 25, 21
    hr_px = hr * u
    hcx, hcy = P(hx, hy)
    if c.accessory == "hood_up":
        _oval(d, (hcx - hr_px * 1.18, hcy - hr_px * 1.15, hcx + hr_px * 1.18, hcy + hr_px * 1.2), outfit, o)
    elif c.hair_style == "locs":
        tip = _rgb(c.hair_tip) if c.hair_tip else hair
        for i in range(-5, 6):
            x = hcx + i * hr_px * 0.2
            top = hcy - hr_px * 0.6
            bot = hcy + hr_px * (0.95 - abs(i) * 0.02)
            _capsule(d, (x, top), (x, bot), 0.11 * hr_px * 2, hair, o * 0.6)
            r = 0.11 * hr_px
            d.ellipse((x - r * 1.05, bot - r * 2.2, x + r * 1.05, bot + r * 0.9), fill=tip)
    elif c.hair_style == "long":
        _rrect(d, (hcx - hr_px * 1.08, hcy - hr_px * 0.6, hcx + hr_px * 1.08, hcy + hr_px * 1.55), hr_px * 0.6, hair, o)

    # legs and shoes
    shoes = _rgb(c.shoes)
    if sit:
        for sx in (-1, 1):
            x0 = cx + sx * 7
            _capsule(d, P(x0, 70), P(x0 + sx * 2, 84), 11 * u, pants, o)
            sxc, syc = P(x0 + sx * 3, 87)
            _oval(d, (sxc - 7 * u, syc - 3.2 * u, sxc + 7 * u, syc + 3.2 * u), shoes, o)
    elif c.outfit_type != "dress":
        for sx in (-1, 1):
            x0 = cx + sx * 6.5
            _capsule(d, P(x0, 70), P(x0, 89), 11 * u, pants, o)
            sxc, syc = P(x0 + sx * 1.5, 93)
            _oval(d, (sxc - 7.5 * u, syc - 3.4 * u, sxc + 7.5 * u, syc + 3.4 * u), shoes, o)
    else:
        for sx in (-1, 1):
            x0 = cx + sx * 5
            _capsule(d, P(x0, 76), P(x0, 89), 6 * u, skin, o)
            sxc, syc = P(x0 + sx * 1.5, 93)
            _oval(d, (sxc - 6 * u, syc - 3 * u, sxc + 6 * u, syc + 3 * u), shoes, o)

    # torso
    tx0, tx1, ty0, ty1 = cx - 17, cx + 17, 43, 73
    if c.outfit_type == "dress":
        d.polygon([P(tx0 + 2, ty0), P(tx1 - 2, ty0), P(tx1 + 6, 80), P(tx0 - 6, 80)], fill=outfit, outline=INK,
                  width=int(o))
        d.polygon([P(cx + 7, ty0 + 0.6), P(tx1 - 2.4, ty0 + 0.6), P(tx1 + 5.2, 79.4), P(cx + 11, 79.4)],
                  fill=shade(outfit, -0.16))
    else:
        _rrect(d, (*P(tx0, ty0), *P(tx1, ty1)), 7 * u, outfit, o)
        _cel(img, (*P(tx0, ty0), *P(tx1, ty1)), 7 * u, outfit, o)
    if c.outfit_type == "hoodie":
        _rrect(d, (*P(cx - 9, 60), *P(cx + 9, 69)), 3 * u, shade(outfit, 0.85), o * 0.7)
        for sx in (-1, 1):
            d.line([P(cx + sx * 3, 45), P(cx + sx * 3.5, 54)], fill=shade(outfit, 0.7), width=int(o))
    elif c.outfit_type in ("jacket", "suit"):
        inner = (245, 245, 245)
        d.polygon([P(cx - 6, ty0 + 0.5), P(cx + 6, ty0 + 0.5), P(cx, 62)], fill=inner)
        for sx in (-1, 1):
            d.line([P(cx + sx * 6, ty0 + 0.5), P(cx, 62)], fill=INK, width=int(o))
        if c.outfit_type == "suit":
            d.polygon([P(cx - 1.3, 47), P(cx + 1.3, 47), P(cx + 1.6, 58), P(cx, 61), P(cx - 1.6, 58)], fill=(40, 40, 60))
    elif c.outfit_type == "tee":
        d.arc((*P(cx - 6, 40), *P(cx + 6, 48)), 0, 180, fill=INK, width=int(o))
    if c.accessory == "chain":
        d.arc((*P(cx - 9, 38), *P(cx + 9, 56)), 20, 160, fill=(240, 196, 70), width=int(1.1 * u))
        px, py = P(cx, 56)
        d.ellipse((px - 1.8 * u, py - 1.8 * u, px + 1.8 * u, py + 1.8 * u), fill=(240, 196, 70), outline=INK,
                  width=int(o * 0.6))

    # arms
    la, ra = arms
    for (sx, ang) in ((-1, la), (1, ra)):
        sh = P(cx + sx * 15.5, 47)
        length = 20 * u
        end = (sh[0] + math.cos(math.radians(ang)) * length, sh[1] + math.sin(math.radians(ang)) * length)
        _capsule(d, sh, end, 8.5 * u, outfit, o)
        r = 4.3 * u
        d.ellipse((end[0] - r, end[1] - r, end[0] + r, end[1] + r), fill=skin, outline=INK, width=int(o))
    if pose == "phone":
        px, py = P(cx, 58)
        _rrect(d, (px - 4.5 * u, py - 7.5 * u, px + 4.5 * u, py + 6 * u), 1.6 * u, (25, 25, 35), o * 0.7)
        d.rounded_rectangle((px - 3.4 * u, py - 6.4 * u, px + 3.4 * u, py + 4.8 * u), radius=int(u),
                            fill=(120, 190, 255))
    elif pose == "guitar":
        gx, gy = P(cx + 2, 64)
        _oval(d, (gx - 12 * u, gy - 7 * u, gx + 4 * u, gy + 9 * u), (190, 110, 50), o)
        d.ellipse((gx - 6 * u, gy - 2 * u, gx - 2 * u, gy + 2 * u), fill=INK)
        _capsule(d, (gx - 2 * u, gy), P(cx + 24, 46), 2.6 * u, (110, 70, 40), o * 0.6)

    # head
    _oval(d, (hcx - hr_px, hcy - hr_px, hcx + hr_px, hcy + hr_px), skin, o)
    for sx in (-1, 1):  # ears
        ex = hcx + sx * hr_px * 0.98
        _oval(d, (ex - 2.6 * u, hcy - 2.6 * u, ex + 2.6 * u, hcy + 2.6 * u), skin, o * 0.8)
    _oval(d, (hcx - hr_px, hcy - hr_px, hcx + hr_px, hcy + hr_px), skin, o)
    _cel(img, (hcx - hr_px, hcy - hr_px, hcx + hr_px, hcy + hr_px), 0, skin, o, ell=True)

    # hair on top
    if c.hair_style in ("short", "buzz", "locs", "long", "bun", "puffs"):
        # hair = head disc minus a face oval, so the hairline curves instead of cutting straight across
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        ld.ellipse((hcx - hr_px * 1.03, hcy - hr_px * 1.05, hcx + hr_px * 1.03, hcy + hr_px * 1.01), fill=hair,
                   outline=INK, width=int(o))
        line = {"buzz": 0.62, "locs": 0.5, "long": 0.42, "puffs": 0.55}.get(c.hair_style, 0.48)
        ld.ellipse((hcx - hr_px * 0.9, hcy - hr_px * line, hcx + hr_px * 0.9, hcy + hr_px * (2.2 - line)),
                   fill=(0, 0, 0, 0))
        img.alpha_composite(lay)
        # glossy highlight on the hair
        d.arc((hcx - hr_px * 0.86, hcy - hr_px * 0.9, hcx + hr_px * 0.86, hcy + hr_px * 0.7), 215, 260,
              fill=shade(hair, 0.28), width=int(0.9 * u))
    if c.hair_style == "locs":
        for i in range(-4, 5):
            x = hcx + i * hr_px * 0.21
            _oval(d, (x - 0.13 * hr_px, hcy - hr_px * 1.12, x + 0.13 * hr_px, hcy - hr_px * 0.62), hair, o * 0.5)
    elif c.hair_style == "curly":
        for k in range(11):
            a = math.radians(190 + k * 16)
            x, y = hcx + math.cos(a) * hr_px * 0.92, hcy + math.sin(a) * hr_px * 0.92
            _oval(d, (x - 0.3 * hr_px, y - 0.3 * hr_px, x + 0.3 * hr_px, y + 0.3 * hr_px), hair, o * 0.6)
    elif c.hair_style == "puffs":
        for sx in (-1, 1):
            x, y = hcx + sx * hr_px * 0.72, hcy - hr_px * 0.95
            _oval(d, (x - 0.42 * hr_px, y - 0.42 * hr_px, x + 0.42 * hr_px, y + 0.42 * hr_px), hair, o)
    elif c.hair_style == "bun":
        x, y = hcx, hcy - hr_px * 1.15
        _oval(d, (x - 0.35 * hr_px, y - 0.35 * hr_px, x + 0.35 * hr_px, y + 0.35 * hr_px), hair, o)

    # face
    _face(d, hcx, hcy, hr_px, u, o, expr, blink, skin, mouth)

    if pose == "mic":  # hand and mic in front of the chin
        mx, my = hcx + hr_px * 0.42, hcy + hr_px * 0.78
        _capsule(d, P(cx + 15.5, 47), (mx + 2 * u, my + 6 * u), 8.5 * u, outfit, o)
        _capsule(d, (mx, my), (mx + 2.5 * u, my + 10 * u), 2.4 * u, (40, 40, 50), o * 0.6)
        _oval(d, (mx - 3 * u, my - 3.4 * u, mx + 3 * u, my + 2.6 * u), (150, 150, 165), o * 0.7)
        r = 4.3 * u
        hx2, hy2 = mx + 2 * u, my + 6 * u
        d.ellipse((hx2 - r, hy2 - r, hx2 + r, hy2 + r), fill=skin, outline=INK, width=int(o))

    # headwear
    if c.accessory == "cap":
        d.chord((hcx - hr_px * 1.05, hcy - hr_px * 1.12, hcx + hr_px * 1.05, hcy + hr_px * 0.6), 180, 360,
                fill=(200, 40, 50), outline=INK, width=int(o))
        _rrect(d, (hcx - hr_px * 0.2, hcy - hr_px * 0.3, hcx + hr_px * 1.35, hcy - hr_px * 0.12), u, (170, 30, 40), o)
    elif c.accessory == "cowboy_hat":
        brown = (150, 95, 50)
        _oval(d, (hcx - hr_px * 1.7, hcy - hr_px * 0.85, hcx + hr_px * 1.7, hcy - hr_px * 0.45), brown, o)
        _rrect(d, (hcx - hr_px * 0.75, hcy - hr_px * 1.75, hcx + hr_px * 0.75, hcy - hr_px * 0.6), hr_px * 0.3, brown, o)
        d.rectangle((hcx - hr_px * 0.74, hcy - hr_px * 0.85, hcx + hr_px * 0.74, hcy - hr_px * 0.7), fill=(60, 35, 20))
    elif c.accessory == "beanie":
        d.chord((hcx - hr_px * 1.06, hcy - hr_px * 1.2, hcx + hr_px * 1.06, hcy + hr_px * 0.55), 180, 360,
                fill=(60, 60, 80), outline=INK, width=int(o))
        _rrect(d, (hcx - hr_px * 1.08, hcy - hr_px * 0.45, hcx + hr_px * 1.08, hcy - hr_px * 0.18), u, (80, 80, 105), o)
    elif c.accessory == "hood_up":
        d.arc((hcx - hr_px * 1.18, hcy - hr_px * 1.15, hcx + hr_px * 1.18, hcy + hr_px * 1.2), 200, 340,
              fill=shade(outfit, 0.75), width=int(2.2 * u))
    elif c.accessory == "headphones":
        d.arc((hcx - hr_px * 1.08, hcy - hr_px * 1.2, hcx + hr_px * 1.08, hcy + hr_px * 0.9), 190, 350,
              fill=(40, 40, 50), width=int(2 * u))
        for sx in (-1, 1):
            x = hcx + sx * hr_px * 1.02
            _rrect(d, (x - 3.2 * u, hcy - 5 * u, x + 3.2 * u, hcy + 5 * u), 2 * u, (210, 60, 70), o)
    elif c.accessory == "glasses":
        for sx in (-1, 1):
            x = hcx + sx * hr_px * 0.4
            d.rounded_rectangle((x - 4.6 * u, hcy - 1.6 * u, x + 4.6 * u, hcy + 4.4 * u), radius=int(1.5 * u),
                                outline=INK, width=int(o * 1.2))
        d.line([(hcx - 0.5 * u, hcy + 0.8 * u), (hcx + 0.5 * u, hcy + 0.8 * u)], fill=INK, width=int(o))

    return img.resize((CH_W, CH_H), Image.LANCZOS)


def _face(d, hx, hy, r, u, o, expr, blink, skin, mouth=0):
    ey = hy + r * 0.08
    for sx in (-1, 1):
        ex = hx + sx * r * 0.38
        if blink or expr == "sleepy":
            d.arc((ex - 3 * u, ey - 1.5 * u, ex + 3 * u, ey + 2.5 * u), 20, 160, fill=INK, width=int(o * 1.2))
        else:
            big = 1.25 if expr == "shocked" else 1.0
            d.ellipse((ex - 3 * u * big, ey - 3.4 * u * big, ex + 3 * u * big, ey + 3.4 * u * big), fill=(255, 255, 255),
                      outline=INK, width=int(o * 0.8))
            d.ellipse((ex - 1.9 * u, ey - 1.6 * u, ex + 1.9 * u, ey + 2.2 * u), fill=(70, 42, 30))
            d.ellipse((ex - 0.9 * u, ey - 0.9 * u, ex + 0.9 * u, ey + 1.3 * u), fill=INK)
            d.ellipse((ex + 0.1 * u, ey - 1.2 * u, ex + 1.0 * u, ey - 0.3 * u), fill=(255, 255, 255))
        # brows
        by = ey - 5.4 * u
        inner, outer = {"sad": (-1.6, 1.0), "crying": (-1.8, 1.2), "angry": (1.4, -1.4), "shocked": (-1.6, -1.6),
                        "happy": (-0.6, -0.6), "smug": (0.6, -1.2)}.get(expr, (0, 0))
        d.line([(ex - sx * 1.0 * u, by + inner * u), (ex + sx * 3.4 * u, by + outer * u)], fill=INK, width=int(o * 1.4))
    my = hy + r * 0.55
    if mouth and expr != "shocked":  # talking: an open mouth with a tongue, sized by how wide it opens
        mw, mh = (3.6, 2.4) if mouth == 1 else (4.4, 4.4)
        d.ellipse((hx - mw * u, my - mh * 0.45 * u, hx + mw * u, my + mh * 0.55 * u), fill=(110, 34, 40), outline=INK,
                  width=int(o))
        d.chord((hx - mw * 0.7 * u, my, hx + mw * 0.7 * u, my + mh * 0.5 * u), 0, 180, fill=(225, 105, 115))
        if expr == "happy":
            for sx in (-1, 1):
                bx = hx + sx * r * 0.62
                d.ellipse((bx - 2.6 * u, my - 2.4 * u, bx + 2.6 * u, my + 0.2 * u), fill=(240, 120, 120))
    elif expr in ("happy",):
        d.chord((hx - 4.5 * u, my - 3 * u, hx + 4.5 * u, my + 3.4 * u), 0, 180, fill=(120, 40, 40), outline=INK,
                width=int(o))
        for sx in (-1, 1):
            bx = hx + sx * r * 0.62
            d.ellipse((bx - 2.6 * u, my - 2.4 * u, bx + 2.6 * u, my + 0.2 * u), fill=(240, 120, 120))
    elif expr in ("sad", "crying"):
        d.arc((hx - 3.4 * u, my - 0.2 * u, hx + 3.4 * u, my + 4.4 * u), 200, 340, fill=INK, width=int(o * 1.3))
        if expr == "crying":
            for sx in (-1, 1):
                tx = hx + sx * r * 0.42
                d.polygon([(tx - 1.2 * u, ey + 3 * u), (tx + 1.2 * u, ey + 3 * u), (tx + 1.6 * u, ey + 12 * u),
                           (tx - 1.6 * u, ey + 12 * u)], fill=(110, 190, 255))
    elif expr == "shocked":
        d.ellipse((hx - 2.4 * u, my - 1.2 * u, hx + 2.4 * u, my + 3.6 * u), fill=(120, 40, 40), outline=INK,
                  width=int(o))
    elif expr == "angry":
        d.line([(hx - 3.4 * u, my + 1.2 * u), (hx + 3.4 * u, my + 1.2 * u)], fill=INK, width=int(o * 1.3))
    elif expr == "smug":
        d.arc((hx - 2 * u, my - 2.6 * u, hx + 4.6 * u, my + 1.6 * u), 20, 140, fill=INK, width=int(o * 1.3))
    else:
        d.arc((hx - 2.8 * u, my - 2.4 * u, hx + 2.8 * u, my + 1.6 * u), 30, 150, fill=INK, width=int(o * 1.2))


def character(c: Char, expr: str, pose: str, blink: bool, height: int, arms: tuple | None = None,
              mouth: int = 0) -> Image.Image:
    """Sprite at ``height`` px. ``arms`` (left, right degrees) overrides the pose's arms; round them to cache well."""
    arms = tuple(int(a) for a in (arms or POSES.get(pose, POSES["idle"])))
    img = _char_sprite(c.model_dump_json(), expr, pose, blink, arms, mouth)
    k = height / CH_H
    return img.resize((max(1, int(CH_W * k)), height), Image.BILINEAR) if k != 1 else img


# ---------------------------------------------------------------- scenes

def _grad(w, h, top, bottom):
    t, b = _rgb(top), _rgb(bottom)
    col = Image.new("RGB", (1, h))
    for y in range(h):
        k = y / (h - 1)
        col.putpixel((0, y), tuple(int(t[i] + (b[i] - t[i]) * k) for i in range(3)))
    return col.resize((w, h))


def _glow(img, cx, cy, r, col, alpha):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse((cx - r, cy - r, cx + r, cy + r), fill=_rgb(col) + (alpha,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r * 0.45)))


def _skyline(d, w, base_y, rnd, body, lit, max_h, k):
    x = -20 * k
    while x < w:
        bw = rnd.randint(70, 150) * k
        bh = rnd.randint(int(max_h * 0.35), int(max_h)) * k
        d.rectangle((x, base_y - bh, x + bw, base_y), fill=body)
        if rnd.random() < 0.25:  # spire
            d.polygon([(x + bw * 0.35, base_y - bh), (x + bw * 0.65, base_y - bh), (x + bw * 0.5, base_y - bh - 60 * k)],
                      fill=body)
        for wy in range(int(base_y - bh + 18 * k), int(base_y - 10 * k), int(26 * k)):
            for wx in range(int(x + 12 * k), int(x + bw - 12 * k), int(22 * k)):
                if rnd.random() < 0.45:
                    d.rectangle((wx, wy, wx + 9 * k, wy + 12 * k), fill=lit)
        x += bw + rnd.randint(4, 20) * k


def _moon(img, cx, cy, r, col):
    _glow(img, cx, cy, r * 1.8, col, 90)
    ImageDraw.Draw(img).ellipse((cx - r, cy - r, cx + r, cy + r), fill=_rgb(col))


def _spotlights(img, k, col):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    w, h = img.size
    for x0, x1 in ((0.08, 0.42), (0.92, 0.58)):
        d.polygon([(w * x0 - 40 * k, 0), (w * x0 + 40 * k, 0), (w * x1 + 120 * k, h * 0.62), (w * x1 - 120 * k, h * 0.62)],
                  fill=_rgb(col) + (70,))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(14 * k)))


def scene(kind: str, mood: str, seed: int) -> Image.Image:
    """Full-frame backdrop (RGB), drawn at 2x then downsampled."""
    return _scene(kind, mood, seed).copy()


@lru_cache(maxsize=32)
def _scene(kind: str, mood: str, seed: int) -> Image.Image:
    k = SS
    w, h = W * k, H * k
    rnd = random.Random(seed)
    dark = mood == "dark"
    floor_y = int(h * 0.80)
    if kind in ("club", "city_night", "stage"):
        top, bot = (("#0B1330", "#1B2A55") if dark else ("#2A1240", "#7A2A6A"))
        img = _grad(w, h, top, bot).convert("RGBA")
        moon_col = "#E8F0FF" if dark else "#FFC48C"
        _moon(img, w * 0.72, h * 0.30, 95 * k, moon_col)
        d = ImageDraw.Draw(img)
        _skyline(d, w, floor_y - 40 * k, rnd, (22, 26, 52) if dark else (70, 30, 80), (255, 214, 120) if not dark
                 else (240, 220, 150), 620, k)
        if kind == "club":
            for x in range(0, w, int(270 * k)):  # window mullions
                d.rectangle((x, 0, x + 16 * k, floor_y), fill=(15, 12, 30))
            d.rectangle((0, int(h * 0.12), w, int(h * 0.12) + 12 * k), fill=(15, 12, 30))
            if not dark:
                _spotlights(img, k, "#FF8FB8")
        if kind == "stage":
            _spotlights(img, k, "#FFFFFF" if dark else "#FFD38A")
        d = ImageDraw.Draw(img)
        fl = (18, 22, 44) if dark else (60, 20, 60)
        d.rectangle((0, floor_y, w, h), fill=fl)
        for i in range(9):
            d.line([(w / 2, floor_y), (w * (i / 8) * 2 - w / 2, h)], fill=shade(fl, 1.4), width=2 * k)
        d.line([(0, floor_y), (w, floor_y)], fill=(255, 120, 170) if not dark else (90, 140, 220), width=4 * k)
        if kind == "stage":
            for i in range(26):  # crowd + phone lights
                x = rnd.randint(0, w)
                y = h - rnd.randint(20, 170) * k
                d.ellipse((x - 46 * k, y - 46 * k, x + 46 * k, y + 120 * k), fill=(10, 8, 20))
                if rnd.random() < 0.5:
                    d.rectangle((x - 6 * k, y - 90 * k, x + 6 * k, y - 70 * k), fill=(255, 250, 220))
    elif kind == "stoop":
        img = _grad(w, h, "#2C1E4A", "#7B4E8C" if not dark else "#2A3060").convert("RGBA")
        d = ImageDraw.Draw(img)
        _skyline(d, w, int(h * 0.55), rnd, (50, 36, 80), (255, 214, 120), 420, k)
        d.rectangle((0, int(h * 0.30), int(w * 0.32), h), fill=(120, 60, 60))  # brick building left
        for y in range(int(h * 0.30), h, int(34 * k)):
            off = 0 if (y // int(34 * k)) % 2 else int(40 * k)
            for x in range(-off, int(w * 0.32), int(80 * k)):
                d.rectangle((x + 3 * k, y + 3 * k, x + 77 * k, y + 31 * k), fill=(140, 72, 70))
        d.rectangle((int(w * 0.06), int(h * 0.42), int(w * 0.24), int(h * 0.62)), fill=(240, 220, 160), outline=INK,
                    width=6 * k)
        for i, y in enumerate((0.70, 0.76, 0.82, 0.88)):  # steps
            d.rectangle((int(w * (0.1 - i * 0.03)), int(h * y), int(w * (0.9 + i * 0.03)), int(h * (y + 0.06))),
                        fill=(150, 130, 140) if i % 2 else (170, 150, 160), outline=INK, width=4 * k)
        d.rectangle((0, int(h * 0.94), w, h), fill=(60, 50, 70))
    elif kind == "bedroom":
        img = _grad(w, h, "#1D2448", "#2B3566").convert("RGBA")
        d = ImageDraw.Draw(img)
        wx0, wy0 = int(w * 0.66), int(h * 0.26)
        d.rectangle((wx0, wy0, wx0 + 300 * k, wy0 + 360 * k), fill=(14, 18, 40), outline=(230, 230, 240), width=10 * k)
        d.line([(wx0 + 150 * k, wy0), (wx0 + 150 * k, wy0 + 360 * k)], fill=(230, 230, 240), width=8 * k)
        _moon(img, wx0 + 220 * k, wy0 + 90 * k, 36 * k, "#F4F0D8")
        d = ImageDraw.Draw(img)
        d.rectangle((0, int(h * 0.74), w, h), fill=(40, 48, 90))
        d.rounded_rectangle((int(w * 0.04), int(h * 0.70), int(w * 0.96), int(h * 0.86)), radius=40 * k,
                            fill=(70, 90, 160), outline=INK, width=6 * k)
        d.rounded_rectangle((int(w * 0.10), int(h * 0.66), int(w * 0.34), int(h * 0.72)), radius=30 * k,
                            fill=(200, 210, 240), outline=INK, width=6 * k)
    elif kind == "studio":
        img = _grad(w, h, "#1A1A2A", "#2C2C44").convert("RGBA")
        d = ImageDraw.Draw(img)
        for x in range(0, w, int(180 * k)):  # foam panels
            for y in range(0, int(h * 0.7), int(180 * k)):
                d.rectangle((x + 10 * k, y + 10 * k, x + 170 * k, y + 170 * k), fill=(40, 40, 62))
        d.rectangle((0, int(h * 0.70), w, h), fill=(30, 26, 40))
        d.rounded_rectangle((int(w * 0.05), int(h * 0.62), int(w * 0.95), int(h * 0.72)), radius=20 * k,
                            fill=(55, 55, 75), outline=INK, width=6 * k)
        for i in range(24):  # console faders
            x = int(w * 0.08 + i * w * 0.036)
            d.rectangle((x, int(h * 0.635), x + 10 * k, int(h * 0.70)), fill=(25, 25, 35))
            ky = int(h * (0.645 + rnd.random() * 0.04))
            d.rectangle((x - 6 * k, ky, x + 16 * k, ky + 14 * k), fill=rnd.choice([(255, 200, 80), (120, 220, 255)]))
        _glow(img, w * 0.5, h * 0.3, 260 * k, "#6A5ACD", 70)
    elif kind in ("sunset", "ranch"):
        img = _grad(w, h, "#FF9A5A", "#FFD08A").convert("RGBA")
        _moon(img, w * 0.5, h * 0.50, 190 * k, "#FFF1C2")
        d = ImageDraw.Draw(img)
        d.polygon([(0, h * 0.62), (w * 0.3, h * 0.55), (w * 0.6, h * 0.6), (w, h * 0.54), (w, h), (0, h)],
                  fill=(200, 110, 80))
        d.rectangle((0, floor_y, w, h), fill=(170, 90, 60))
        if kind == "ranch":
            for x in range(0, w, int(160 * k)):  # fence
                d.rectangle((x, floor_y - 130 * k, x + 18 * k, floor_y + 10 * k), fill=(110, 60, 35), outline=INK,
                            width=3 * k)
            for y in (floor_y - 110 * k, floor_y - 60 * k):
                d.rectangle((0, y, w, y + 16 * k), fill=(130, 75, 45), outline=INK, width=3 * k)
            for cx in (w * 0.1, w * 0.88):  # cacti
                d.rounded_rectangle((cx - 26 * k, h * 0.52, cx + 26 * k, floor_y), radius=26 * k, fill=(70, 140, 80),
                                    outline=INK, width=5 * k)
                d.rounded_rectangle((cx + 10 * k, h * 0.58, cx + 70 * k, h * 0.61), radius=14 * k, fill=(70, 140, 80))
                d.rounded_rectangle((cx + 46 * k, h * 0.53, cx + 72 * k, h * 0.61), radius=13 * k, fill=(70, 140, 80),
                                    outline=INK, width=5 * k)
    elif kind == "thrift":
        img = _grad(w, h, "#5A3A2A", "#3A2418").convert("RGBA")
        d = ImageDraw.Draw(img)
        for row in range(4):
            y = int(h * (0.12 + row * 0.15))
            d.rectangle((0, y + 230 * k, w, y + 250 * k), fill=(90, 60, 40), outline=INK, width=4 * k)
            x = 20 * k
            while x < w:
                bw = rnd.randint(40, 70) * k
                col = rnd.choice([(200, 80, 70), (80, 130, 190), (230, 190, 90), (90, 160, 110), (220, 220, 200)])
                d.rectangle((x, y + 20 * k + rnd.randint(0, 40) * k, x + bw, y + 230 * k), fill=col, outline=INK,
                            width=3 * k)
                x += bw + 4 * k
        d.rectangle((0, floor_y, w, h), fill=(70, 45, 30))
    elif kind == "burst":
        base = ("#2B1E5A", "#6A2CB0") if dark else ("#E0442E", "#FF9A3C")
        img = Image.new("RGBA", (w, h), _rgb(base[0]) + (255,))
        d = ImageDraw.Draw(img)
        cx, cy = w / 2, h * 0.42
        for i in range(24):
            a0, a1 = math.radians(i * 15), math.radians(i * 15 + 7.5)
            d.polygon([(cx, cy), (cx + math.cos(a0) * 3 * h, cy + math.sin(a0) * 3 * h),
                       (cx + math.cos(a1) * 3 * h, cy + math.sin(a1) * 3 * h)], fill=_rgb(base[1]))
    else:  # plain
        img = _grad(w, h, "#241A44" if not dark else "#0E1630", "#5A2A6A" if not dark else "#1E2E58").convert("RGBA")
        for _ in range(14):
            _glow(img, rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(30, 90) * k, "#FFFFFF", 22)
    vign = Image.new("L", (w, h), 0)
    ImageDraw.Draw(vign).ellipse((-w * 0.4, -h * 0.15, w * 1.4, h * 1.15), fill=255)
    vign = vign.filter(ImageFilter.GaussianBlur(120 * k))
    out = Image.composite(img.convert("RGB"), Image.new("RGB", (w, h), (8, 6, 16)), vign)
    return out.resize((W, H), Image.LANCZOS)


def rain_layer(t: float, seed: int) -> Image.Image:
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    rnd = random.Random(seed)
    for _ in range(140):
        x0, y0, sp = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(900, 1500)
        y = (y0 + t * sp) % H
        x = (x0 - t * sp * 0.12) % W
        d.line([(x, y), (x - 8, y + 38)], fill=(200, 220, 255, 110), width=2)  # never wrap mid-streak
    return lay


# ---------------------------------------------------------------- props

PROP_PX = 460


@lru_cache(maxsize=64)
def prop(name: str, text: str) -> Image.Image:
    k = SS
    s = PROP_PX * k
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    o = 7 * k
    c = s / 2
    red, gold, white = (240, 70, 80), (245, 195, 70), (250, 248, 240)

    def heart(cx, cy, r, col, crack=False):
        pts = [(cx + r * 16 * math.sin(t) ** 3 / 17, cy - r * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t)
                - math.cos(4 * t)) / 17) for t in [i * 2 * math.pi / 120 for i in range(120)]]
        d.polygon(pts, fill=col, outline=INK, width=o)
        d.ellipse((cx - r * 0.55, cy - r * 0.55, cx - r * 0.3, cy - r * 0.3), fill=(255, 170, 170))
        if crack:
            d.line([(cx, cy - r * 0.6), (cx - r * 0.15, cy - r * 0.2), (cx + r * 0.15, cy + r * 0.1),
                    (cx - r * 0.05, cy + r * 0.45), (cx, cy + r * 0.95)], fill=INK, width=o * 2)

    def label(txt, cy, size, col=INK, box=None, maxw=0.8):
        if not txt:
            return
        f = font("Inter-Black", size * k)
        while d.textlength(txt, font=f) > s * maxw and size > 20:
            size -= 4
            f = font("Inter-Black", size * k)
        if box:
            tw = d.textlength(txt, font=f)
            d.rounded_rectangle((c - tw / 2 - 26 * k, cy - size * k * 0.75, c + tw / 2 + 26 * k, cy + size * k * 0.75),
                                radius=14 * k, fill=box, outline=INK, width=o)
        d.text((c, cy), txt, font=f, fill=col, anchor="mm")

    if name == "heart":
        heart(c, c, s * 0.42, red)
    elif name == "broken_heart":
        heart(c, c, s * 0.42, red, crack=True)
    elif name == "calendar":
        d.rounded_rectangle((s * 0.14, s * 0.16, s * 0.86, s * 0.86), radius=30 * k, fill=white, outline=INK, width=o)
        d.rounded_rectangle((s * 0.14, s * 0.16, s * 0.86, s * 0.36), radius=30 * k, fill=red, outline=INK, width=o)
        for x in (0.32, 0.68):
            d.rounded_rectangle((s * x - 10 * k, s * 0.10, s * x + 10 * k, s * 0.22), radius=8 * k, fill=INK)
        label(text or "DAY 1", s * 0.62, 96, maxw=0.62)
    elif name == "phone":
        d.rounded_rectangle((s * 0.26, s * 0.06, s * 0.74, s * 0.94), radius=46 * k, fill=(30, 30, 40), outline=INK,
                            width=o)
        d.rounded_rectangle((s * 0.30, s * 0.12, s * 0.70, s * 0.88), radius=30 * k, fill=(90, 170, 250))
        heart(c, s * 0.40, s * 0.12, red)
        label(text, s * 0.66, 44, white)
    elif name in ("record", "platinum"):
        n = 5 if name == "platinum" else 1
        spots = [(c, c)] if n == 1 else [(s * 0.26, s * 0.27), (s * 0.5, s * 0.22), (s * 0.74, s * 0.27),
                                         (s * 0.37, s * 0.5), (s * 0.63, s * 0.5)]
        r = s * (0.38 if n == 1 else 0.13)
        for x, y in spots:
            d.ellipse((x - r, y - r, x + r, y + r), fill=(230, 232, 240) if name == "platinum" else (25, 25, 30),
                      outline=INK, width=o)
            for rr in (0.8, 0.62):
                d.ellipse((x - r * rr, y - r * rr, x + r * rr, y + r * rr), outline=(160, 160, 175), width=2 * k)
            d.ellipse((x - r * 0.3, y - r * 0.3, x + r * 0.3, y + r * 0.3), fill=red)
        label(text, s * (0.78 if n > 1 else 0.5), 70, INK, box=(250, 236, 200) if n > 1 else None)
    elif name == "money":
        for i, dy in enumerate((40, 0)):
            d.rounded_rectangle((s * 0.08, s * 0.28 + dy * k, s * 0.92, s * 0.68 + dy * k), radius=24 * k,
                                fill=(120, 200, 120) if i else (90, 175, 95), outline=INK, width=o)
        d.ellipse((c - s * 0.12, s * 0.36, c + s * 0.12, s * 0.60), outline=INK, width=o)
        label(text or "$", s * 0.48, 92, INK)
    elif name == "chart":
        d.rounded_rectangle((s * 0.08, s * 0.10, s * 0.92, s * 0.90), radius=30 * k, fill=white, outline=INK, width=o)
        for i, hgt in enumerate((0.16, 0.26, 0.37, 0.48)):
            x = s * (0.18 + i * 0.18)
            d.rectangle((x, s * (0.80 - hgt), x + s * 0.12, s * 0.80), fill=(90, 170, 250) if i < 3 else gold,
                        outline=INK, width=o // 2)
        label(text or "#1", s * 0.22, 70, red, maxw=0.72)
    elif name == "trophy":
        d.polygon([(s * 0.25, s * 0.16), (s * 0.75, s * 0.16), (s * 0.66, s * 0.52), (s * 0.34, s * 0.52)], fill=gold,
                  outline=INK, width=o)
        for sx in (-1, 1):
            d.arc((c + sx * s * 0.26 - s * 0.1, s * 0.2, c + sx * s * 0.26 + s * 0.1, s * 0.4), 0, 360, fill=INK,
                  width=o)
        d.rectangle((s * 0.45, s * 0.52, s * 0.55, s * 0.68), fill=gold, outline=INK, width=o)
        d.rounded_rectangle((s * 0.28, s * 0.68, s * 0.72, s * 0.80), radius=12 * k, fill=(80, 60, 40), outline=INK,
                            width=o)
        label(text, s * 0.90, 54, white)
    elif name == "laptop":
        d.rounded_rectangle((s * 0.16, s * 0.18, s * 0.84, s * 0.64), radius=20 * k, fill=(50, 50, 64), outline=INK,
                            width=o)
        d.rectangle((s * 0.21, s * 0.23, s * 0.79, s * 0.59), fill=(30, 30, 44))
        for i in range(14):  # waveform
            hgt = (0.04 + 0.1 * abs(math.sin(i * 1.7))) * s
            x = s * (0.25 + i * 0.038)
            d.rectangle((x, s * 0.41 - hgt / 2, x + 8 * k, s * 0.41 + hgt / 2), fill=(120, 220, 255))
        d.polygon([(s * 0.06, s * 0.72), (s * 0.94, s * 0.72), (s * 0.84, s * 0.64), (s * 0.16, s * 0.64)],
                  fill=(150, 150, 165), outline=INK, width=o)
        label(text, s * 0.86, 56, white)
    elif name == "guitar":
        d.ellipse((s * 0.18, s * 0.42, s * 0.62, s * 0.86), fill=(200, 130, 60), outline=INK, width=o)
        d.ellipse((s * 0.26, s * 0.30, s * 0.56, s * 0.60), fill=(200, 130, 60), outline=INK, width=o)
        d.ellipse((s * 0.34, s * 0.50, s * 0.46, s * 0.62), fill=INK)
        d.line([(s * 0.40, s * 0.56), (s * 0.84, s * 0.10)], fill=(110, 70, 40), width=26 * k)
        label(text, s * 0.94, 50, white)
    elif name == "contract":
        d.polygon([(s * 0.2, s * 0.08), (s * 0.68, s * 0.08), (s * 0.8, s * 0.2), (s * 0.8, s * 0.92), (s * 0.2, s * 0.92)],
                  fill=white, outline=INK, width=o)
        for i in range(7):
            y = s * (0.30 + i * 0.075)
            d.line([(s * 0.28, y), (s * (0.72 - (i % 3) * 0.08), y)], fill=(170, 170, 180), width=6 * k)
        label(text, s * 0.18, 44, red)
        d.line([(s * 0.5, s * 0.84), (s * 0.72, s * 0.80)], fill=(40, 60, 160), width=5 * k)
    elif name == "bubble":
        d.rounded_rectangle((s * 0.06, s * 0.22, s * 0.94, s * 0.70), radius=60 * k, fill=white, outline=INK, width=o)
        d.polygon([(s * 0.30, s * 0.68), (s * 0.44, s * 0.68), (s * 0.26, s * 0.86)], fill=white, outline=INK, width=o)
        d.rectangle((s * 0.31, s * 0.66, s * 0.43, s * 0.71), fill=white)
        label(text, s * 0.46, 64)
    elif name == "crossed":
        label(text, c, 92, white, box=(60, 60, 80))
        d.line([(s * 0.06, s * 0.62), (s * 0.94, s * 0.38)], fill=red, width=22 * k)
    elif name == "big_text":
        f = font("Inter-Black", 150 * k)
        size = 150
        while d.textlength(text, font=f) > s * 0.95 and size > 40:
            size -= 6
            f = font("Inter-Black", size * k)
        d.text((c + 8 * k, c + 8 * k), text, font=f, fill=INK, anchor="mm")
        d.text((c, c), text, font=f, fill=gold, anchor="mm", stroke_width=6 * k, stroke_fill=INK)
    elif name == "cowboy_hat":
        brown = (160, 100, 55)
        d.ellipse((s * 0.04, s * 0.50, s * 0.96, s * 0.74), fill=brown, outline=INK, width=o)
        d.rounded_rectangle((s * 0.26, s * 0.18, s * 0.74, s * 0.64), radius=60 * k, fill=brown, outline=INK, width=o)
        d.rectangle((s * 0.27, s * 0.50, s * 0.73, s * 0.58), fill=(70, 40, 20))
    elif name == "moon_dream":
        d.ellipse((s * 0.14, s * 0.14, s * 0.86, s * 0.86), fill=(250, 236, 190), outline=INK, width=o)
        d.ellipse((s * 0.34, s * 0.06, s * 0.98, s * 0.70), fill=(0, 0, 0, 0))
        for x, y in ((0.2, 0.2), (0.82, 0.78), (0.86, 0.3)):
            d.text((s * x, s * y), "z", font=font("Inter-Black", 60 * k), fill=white, anchor="mm")
        label(text, s * 0.5, 60)
    elif name == "mic":
        d.rounded_rectangle((s * 0.38, s * 0.08, s * 0.62, s * 0.44), radius=60 * k, fill=(170, 170, 185), outline=INK,
                            width=o)
        d.rectangle((s * 0.47, s * 0.44, s * 0.53, s * 0.86), fill=(50, 50, 60), outline=INK, width=o // 2)
        d.rounded_rectangle((s * 0.32, s * 0.84, s * 0.68, s * 0.92), radius=12 * k, fill=(50, 50, 60), outline=INK,
                            width=o)
    return img.resize((PROP_PX, PROP_PX), Image.LANCZOS)
