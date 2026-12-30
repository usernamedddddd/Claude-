"""Procedural 2D character rig.

Characters are fully described by a ``CharacterSpec`` stored per account, so the
same character looks identical in every scene, video and Story. The rig supports
expressions, blinking, eye direction, 4-level lip sync and arm gestures.

Poses are rendered at 2x and downsampled (anti-aliasing), then cached: a video
re-uses a few dozen distinct sprites, so rendering stays fast.
"""
from __future__ import annotations

import math
from functools import lru_cache

from PIL import Image, ImageDraw

from ..models import CharacterSpec
from .canvas import hex_rgb, shade

SPRITE_W, SPRITE_H = 600, 780
SS = 2  # supersampling factor

# Arm angles in degrees (0 = pointing right, 90 = down). (left_arm, right_arm)
ARM_POSES = {
    "idle": (112, 68),
    "talk": (118, 62),
    "wave": (112, -55),
    "point": (112, -8),
    "shrug": (200, -20),
    "celebrate": (-125, -55),
    "facepalm": (112, -128),
}

BROWS = {  # (inner_y_offset, outer_y_offset) relative to brow line; negative = up
    "neutral": (0, 0), "happy": (-6, -6), "excited": (-16, -12), "surprised": (-26, -22),
    "thinking": (-14, 6), "sad": (-14, 10), "angry": (14, -10), "smug": (4, -10),
}


def arm_angles(action: str, t: float) -> tuple[float, float]:
    left, right = ARM_POSES.get(action, ARM_POSES["idle"])
    if action == "wave":
        right += 28 * math.sin(t * 2 * math.pi * 2.2)
    elif action == "talk":
        right += 10 * math.sin(t * 2 * math.pi * 0.9)
        left -= 8 * math.sin(t * 2 * math.pi * 0.7 + 1)
    elif action == "celebrate":
        left += 14 * math.sin(t * 2 * math.pi * 2.5)
        right -= 14 * math.sin(t * 2 * math.pi * 2.5)
    elif action == "idle":
        right += 3 * math.sin(t * 2 * math.pi * 0.5)
        left -= 3 * math.sin(t * 2 * math.pi * 0.5)
    # quantize so the sprite cache stays small
    return round(left / 6) * 6, round(right / 6) * 6


def sprite(spec: CharacterSpec, expression: str, mouth: int, blink: bool, arms: tuple[float, float],
           look: int, scale: float) -> Image.Image:
    return _sprite(spec.model_dump_json(), expression, mouth, blink, arms, look, round(scale, 3))


@lru_cache(maxsize=512)
def _sprite(spec_json: str, expression: str, mouth: int, blink: bool, arms: tuple, look: int, scale: float) -> Image.Image:
    spec = CharacterSpec.model_validate_json(spec_json)
    k = scale * SS
    img = Image.new("RGBA", (int(SPRITE_W * k), int(SPRITE_H * k)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    P = lambda *v: [x * k for x in v]  # noqa: E731

    skin, outfit, hair, accent = hex_rgb(spec.skin), hex_rgb(spec.outfit), hex_rgb(spec.hair), hex_rgb(spec.accent)
    outline = shade(spec.outfit, -0.55)
    ow = max(1, int(7 * k))

    # ---- geometry by body type
    if spec.body == "tall":
        body, head_c, head_r = (175, 400, 425, 780), (300, 255), 150
    elif spec.body == "small":
        body, head_c, head_r = (185, 480, 415, 780), (300, 290), 180
    else:
        body, head_c, head_r = (145, 430, 455, 780), (300, 270), 165
    shoulders = ((body[0] + 22, body[1] + 60), (body[2] - 22, body[1] + 60))

    # shadow on the ground
    d.ellipse(P(150, 752, 450, 790), fill=(0, 0, 0, 70))

    if spec.species == "blob":
        _blob(d, P, k, spec, expression, mouth, blink, look, arms, shoulders)
        return img.resize((int(SPRITE_W * scale), int(SPRITE_H * scale)), Image.LANCZOS)

    # long hair goes behind the head
    if spec.hair_style == "long" and spec.species == "human":
        d.rounded_rectangle(P(head_c[0] - head_r - 12, head_c[1] - 40, head_c[0] + head_r + 12, head_c[1] + head_r + 90),
                            radius=90 * k, fill=hair)

    # body
    d.rounded_rectangle(P(*body), radius=120 * k, fill=outfit, outline=outline, width=ow)
    d.rounded_rectangle(P(body[0] + 40, body[1] + 140, body[2] - 40, body[1] + 165), radius=12 * k, fill=shade(spec.outfit, 0.18))
    d.polygon(P(255, body[1] + 4, 300, body[1] + 58, 345, body[1] + 4), fill=accent)  # collar

    # arms (drawn over the body)
    arm_col = shade(spec.outfit, -0.1) if spec.species != "robot" else skin
    hand_col = skin
    for (sx, sy), ang in zip(shoulders, arms):
        a = math.radians(ang)
        ex, ey = sx + math.cos(a) * 165, sy + math.sin(a) * 165
        d.line(P(sx, sy, ex, ey), fill=arm_col, width=int(46 * k))
        d.ellipse(P(sx - 23, sy - 23, sx + 23, sy + 23), fill=arm_col)
        d.ellipse(P(ex - 31, ey - 31, ex + 31, ey + 31), fill=hand_col, outline=shade(hand_col, -0.35), width=max(1, int(5 * k)))

    # head
    hx, hy = head_c
    if spec.species == "robot":
        d.line(P(hx, hy - head_r, hx, hy - head_r - 55), fill=shade(spec.skin, -0.4), width=int(10 * k))
        d.ellipse(P(hx - 20, hy - head_r - 80, hx + 20, hy - head_r - 40), fill=accent)
        d.rounded_rectangle(P(hx - head_r, hy - head_r * 0.85, hx + head_r, hy + head_r * 0.85), radius=60 * k,
                            fill=skin, outline=shade(spec.skin, -0.45), width=ow)
    else:
        if spec.species == "cat":
            for sgn in (-1, 1):
                d.polygon(P(hx + sgn * 150, hy - 60, hx + sgn * 120, hy - 215, hx + sgn * 40, hy - 140), fill=hair)
                d.polygon(P(hx + sgn * 125, hy - 85, hx + sgn * 112, hy - 175, hx + sgn * 70, hy - 132), fill=shade(spec.hair, 0.35))
        d.ellipse(P(hx - head_r, hy - head_r, hx + head_r, hy + head_r), fill=skin, outline=shade(spec.skin, -0.35), width=ow)
        # ears
        if spec.species == "human":
            for sgn in (-1, 1):
                d.ellipse(P(hx + sgn * head_r - 26, hy - 10, hx + sgn * head_r + 26, hy + 50), fill=skin, outline=shade(spec.skin, -0.35), width=ow)
        _hair(d, P, k, spec, hx, hy, head_r, hair)

    if spec.accessory == "shako":  # cross-straps over the tunic
        strap = (245, 240, 228)
        for a, b in (((body[0] + 45, body[1] + 20), (body[2] - 55, body[3] - 120)),
                     ((body[2] - 45, body[1] + 20), (body[0] + 55, body[3] - 120))):
            d.line(P(*a, *b), fill=strap, width=int(22 * k))
    if spec.face == "dots" and spec.species == "human":
        _dot_face(d, P, k, spec, expression, mouth, blink, look, hx, hy)
    else:
        _face(d, P, k, spec, expression, mouth, blink, look, hx, hy)
    _accessory(d, P, k, spec, hx, hy, head_r, accent)

    return img.resize((int(SPRITE_W * scale), int(SPRITE_H * scale)), Image.LANCZOS)


def _hair(d, P, k, spec, hx, hy, r, hair):
    st = spec.hair_style
    if st in ("short", "long"):
        d.chord(P(hx - r - 4, hy - r - 10, hx + r + 4, hy + r * 0.5), 180, 360, fill=hair)
        d.pieslice(P(hx - r, hy - r - 6, hx + 40, hy + 30), 180, 260, fill=hair)
    elif st == "spiky":
        pts = []
        for i in range(9):
            a = math.radians(180 + i * 22.5)
            rr = r + (55 if i % 2 else 5)
            pts += [hx + math.cos(a) * rr, hy - 20 + math.sin(a) * rr]
        d.polygon(P(*pts, hx + r, hy - 10, hx - r, hy - 10), fill=hair)
    elif st == "bun":
        d.chord(P(hx - r - 4, hy - r - 6, hx + r + 4, hy + r * 0.4), 180, 360, fill=hair)
        d.ellipse(P(hx - 60, hy - r - 95, hx + 60, hy - r + 20), fill=hair)
    elif st == "curly":
        for i in range(11):
            a = math.radians(180 + i * 18)
            cx, cy = hx + math.cos(a) * (r - 5), hy - 15 + math.sin(a) * (r - 5)
            d.ellipse(P(cx - 48, cy - 48, cx + 48, cy + 48), fill=hair)


def _face(d, P, k, spec, expr, mouth, blink, look, hx, hy):
    eye = hex_rgb(spec.eye)
    lx = look * 9
    robot = spec.species == "robot"
    big = 1.25 if expr == "surprised" else 1.0
    for sgn in (-1, 1):
        ex, ey = hx + sgn * 62, hy - 4
        if robot:
            if blink:
                d.rectangle(P(ex - 34, ey - 4, ex + 34, ey + 4), fill=hex_rgb(spec.accent))
            else:
                d.rounded_rectangle(P(ex - 34, ey - 30 * big, ex + 34, ey + 30 * big), radius=10 * k, fill=hex_rgb(spec.accent))
                d.rounded_rectangle(P(ex - 12 + lx, ey - 14, ex + 12 + lx, ey + 14), radius=4 * k, fill=(255, 255, 255))
            continue
        if blink:
            d.arc(P(ex - 32, ey - 18, ex + 32, ey + 22), 200, 340, fill=eye, width=int(8 * k))
        elif expr in ("happy", "excited") and mouth == 0:
            d.arc(P(ex - 32, ey - 10, ex + 32, ey + 36), 200, 340, fill=eye, width=int(9 * k))
        else:
            rx, ry = 34 * big, 42 * big
            d.ellipse(P(ex - rx, ey - ry, ex + rx, ey + ry), fill=(255, 255, 255), outline=shade(spec.skin, -0.5), width=max(1, int(4 * k)))
            pr = 19 if expr != "surprised" else 15
            d.ellipse(P(ex - pr + lx, ey - pr + 4, ex + pr + lx, ey + pr + 4), fill=eye)
            d.ellipse(P(ex - 6 + lx + 6, ey - 8, ex + 4 + lx + 6, ey + 2), fill=(255, 255, 255))
        # brows
        inner, outer = BROWS.get(expr, (0, 0))
        by = ey - 68
        x_in, x_out = ex - sgn * 18, ex + sgn * 36
        d.line(P(x_in, by + inner, x_out, by + outer), fill=hex_rgb(spec.hair) if spec.hair_style != "bald" else eye, width=int(11 * k))
    # cheeks
    if expr in ("happy", "excited", "smug") and not robot:
        for sgn in (-1, 1):
            cx = hx + sgn * 105
            d.ellipse(P(cx - 26, hy + 40, cx + 26, hy + 66), fill=(255, 120, 130, 90))
    if spec.species == "cat":
        d.polygon(P(hx - 14, hy + 38, hx + 14, hy + 38, hx, hy + 54), fill=(240, 110, 130))
        for sgn in (-1, 1):
            for dy in (-6, 10):
                d.line(P(hx + sgn * 60, hy + 50 + dy, hx + sgn * 150, hy + 40 + dy * 2), fill=(60, 50, 50), width=int(4 * k))
    _mouth(d, P, k, expr, mouth, hx, hy + 92, robot, spec)


def _dot_face(d, P, k, spec, expr, mouth, blink, look, hx, hy):
    """Storybook face: small black dot eyes, rosy cheeks, simple mouth."""
    eye = hex_rgb(spec.eye)
    lx = look * 6
    for sgn in (-1, 1):
        ex, ey = hx + sgn * 52 + lx, hy + 2
        if blink:
            d.line(P(ex - 14, ey, ex + 14, ey), fill=eye, width=int(7 * k))
        else:
            r = 17 if expr == "surprised" else 13
            d.ellipse(P(ex - r, ey - r, ex + r, ey + r), fill=eye)
        if expr in ("angry", "sad", "thinking", "surprised"):
            inner, outer = BROWS[expr]
            d.line(P(ex - sgn * 12, ey - 40 + inner, ex + sgn * 22, ey - 40 + outer), fill=eye, width=int(6 * k))
        cx = hx + sgn * 98
        d.ellipse(P(cx - 24, hy + 36, cx + 24, hy + 60), fill=(240, 120, 120, 110))
    _mouth(d, P, k, expr, mouth, hx, hy + 78, False, spec)


def _mouth(d, P, k, expr, level, mx, my, robot, spec):
    dark = (70, 25, 35)
    if robot:
        segs = 5
        for i in range(segs):
            h = 6 + (level * 9 if abs(i - 2) <= level else 0)
            x = mx - 50 + i * 22
            d.rounded_rectangle(P(x, my - h, x + 14, my + h), radius=4 * k, fill=hex_rgb(spec.accent))
        return
    if level == 0:
        if expr in ("happy", "excited", "smug"):
            d.chord(P(mx - 52, my - 34, mx + 52, my + 26), 0, 180, fill=dark)
            d.chord(P(mx - 30, my + 2, mx + 30, my + 24), 0, 180, fill=(235, 100, 110))
        elif expr in ("sad",):
            d.arc(P(mx - 40, my - 6, mx + 40, my + 40), 200, 340, fill=dark, width=int(9 * k))
        elif expr == "angry":
            d.line(P(mx - 36, my + 6, mx + 36, my), fill=dark, width=int(9 * k))
        elif expr == "surprised":
            d.ellipse(P(mx - 20, my - 14, mx + 20, my + 30), fill=dark)
        elif expr == "thinking":
            d.line(P(mx - 30, my + 8, mx + 26, my - 2), fill=dark, width=int(9 * k))
        else:
            d.arc(P(mx - 36, my - 22, mx + 36, my + 14), 20, 160, fill=dark, width=int(9 * k))
        return
    h = {1: 16, 2: 30, 3: 44}[level]
    w = {1: 40, 2: 46, 3: 50}[level]
    d.ellipse(P(mx - w, my - h * 0.6, mx + w, my + h), fill=dark)
    d.ellipse(P(mx - w * 0.6, my + h * 0.25, mx + w * 0.6, my + h * 0.95), fill=(235, 100, 110))
    d.rectangle(P(mx - w * 0.7, my - h * 0.6 + 2, mx + w * 0.7, my - h * 0.6 + 2 + h * 0.25), fill=(255, 255, 255))


def _accessory(d, P, k, spec, hx, hy, r, accent):
    acc = spec.accessory
    if acc == "glasses":
        for sgn in (-1, 1):
            ex = hx + sgn * 62
            d.ellipse(P(ex - 50, hy - 50, ex + 50, hy + 46), outline=(25, 25, 35), width=int(9 * k))
        d.line(P(hx - 12, hy - 8, hx + 12, hy - 8), fill=(25, 25, 35), width=int(8 * k))
    elif acc == "cap":
        d.chord(P(hx - r - 6, hy - r - 20, hx + r + 6, hy + r * 0.3), 180, 360, fill=accent)
        d.rounded_rectangle(P(hx - 20, hy - 60, hx + r + 90, hy - 30), radius=14 * k, fill=shade(accent, -0.2))
    elif acc == "headphones":
        d.arc(P(hx - r - 20, hy - r - 30, hx + r + 20, hy + r), 180, 360, fill=(30, 30, 40), width=int(20 * k))
        for sgn in (-1, 1):
            cx = hx + sgn * (r + 8)
            d.rounded_rectangle(P(cx - 30, hy - 40, cx + 30, hy + 60), radius=20 * k, fill=accent)
    elif acc == "crown":
        y = hy - r - 10
        d.polygon(P(hx - 80, y + 30, hx - 80, y - 40, hx - 40, y, hx, y - 60, hx + 40, y, hx + 80, y - 40, hx + 80, y + 30), fill=(255, 200, 40))
    elif acc == "shako":  # tall soldier hat: drum, peak, badge, plume
        base = hy - r + 40
        top = max(48, hy - r - 150)  # stay inside the sprite canvas so the plume isn't cropped
        d.polygon(P(hx - 100, base, hx - 112, top, hx + 112, top, hx + 100, base), fill=(28, 30, 40))
        d.rectangle(P(hx - 101, base - 30, hx + 101, base), fill=shade(accent, -0.15))
        d.chord(P(hx - 140, base - 26, hx + 140, base + 40), 0, 180, fill=(18, 18, 24))
        d.ellipse(P(hx - 24, top + 34, hx + 24, top + 82), fill=accent)
        d.ellipse(P(hx - 26, top - 46, hx + 26, top + 14), fill=(232, 52, 52))
    elif acc == "bow":
        y = hy - r + 20
        d.polygon(P(hx + 40, y, hx + 120, y - 50, hx + 120, y + 50), fill=accent)
        d.polygon(P(hx + 40, y, hx - 40, y - 50, hx - 40, y + 50), fill=accent)
        d.ellipse(P(hx + 20, y - 20, hx + 60, y + 20), fill=shade(accent, -0.2))


def _blob(d, P, k, spec, expr, mouth, blink, look, arms, shoulders):
    skin = hex_rgb(spec.skin)
    d.ellipse(P(110, 230, 490, 780), fill=skin, outline=shade(spec.skin, -0.4), width=int(7 * k))
    d.ellipse(P(160, 280, 300, 400), fill=shade(spec.skin, 0.35))
    for (sx, sy), ang in zip(((150, 560), (450, 560)), arms):
        a = math.radians(ang)
        ex, ey = sx + math.cos(a) * 120, sy + math.sin(a) * 120
        d.line(P(sx, sy, ex, ey), fill=skin, width=int(40 * k))
        d.ellipse(P(ex - 26, ey - 26, ex + 26, ey + 26), fill=skin)
    _face(d, P, k, spec, expr, mouth, blink, look, 300, 470)
    _accessory(d, P, k, spec, 300, 420, 190, hex_rgb(spec.accent))


def mouth_level(amplitude: float) -> int:
    if amplitude < 0.08:
        return 0
    if amplitude < 0.3:
        return 1
    if amplitude < 0.6:
        return 2
    return 3


def is_blinking(t: float, seed: int) -> bool:
    period = 3.1 + (seed % 7) * 0.23
    return (t + seed * 0.37) % period < 0.12
