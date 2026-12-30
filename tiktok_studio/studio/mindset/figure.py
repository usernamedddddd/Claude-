"""Stick-figure skeleton: joint positions for each action over time, in units of the figure's height.

Angles are degrees from straight down; positive points forward (to the right, the way the hero faces).
Feet rest on y = 0 and the head is near y = -1.
"""
from __future__ import annotations

import math

from PIL import Image, ImageDraw

SHIN, THIGH, TORSO, NECK, HEAD_R, UPPER, FORE = 0.25, 0.25, 0.30, 0.10, 0.085, 0.17, 0.16
ACTIONS = ("stand", "walk", "run", "push", "pull", "climb", "kneel", "rise", "jump", "fight", "sit")


def _angles(action: str, t: float, prog: float) -> dict:
    s = math.sin
    if action == "walk":
        p = t * 2 * math.pi * 0.9
        return dict(lean=6, tl=26 * s(p), tr=-26 * s(p), kl=8 + 32 * max(0, -math.cos(p)),
                    kr=8 + 32 * max(0, math.cos(p)), al=-22 * s(p), ar=22 * s(p), bl=25, br=25, lift=0.012 * abs(s(p)))
    if action == "run":
        p = t * 2 * math.pi * 1.5
        return dict(lean=16, tl=42 * s(p), tr=-42 * s(p), kl=20 + 70 * max(0, -math.cos(p)),
                    kr=20 + 70 * max(0, math.cos(p)), al=-48 * s(p), ar=48 * s(p), bl=85, br=85, lift=0.05 * abs(s(p)))
    if action == "push":
        p = t * 2 * math.pi * 0.45
        return dict(lean=42, tl=8 + 16 * s(p), tr=-22 - 16 * s(p), kl=30, kr=12, al=96, ar=92, bl=8, br=14, lift=0)
    if action == "pull":
        j = 3 * s(t * 17)
        return dict(lean=-24 + j * 0.3, tl=24, tr=-18, kl=22, kr=10, al=78 + j, ar=74 + j, bl=0, br=4, lift=0)
    if action == "climb":
        p = t * 2 * math.pi * 0.7
        hl, hr = 52 * max(0, s(p)), 52 * max(0, -s(p))
        return dict(lean=12, tl=hl - 5, tr=hr - 5, kl=hl * 1.4, kr=hr * 1.4, al=-30 * s(p), ar=30 * s(p), bl=40,
                    br=40, lift=0)
    if action in ("kneel", "rise"):
        kneel = dict(lean=24, tl=82, tr=8, kl=82, kr=100, al=18, ar=10, bl=30, br=20, lift=0, head=20)
        if action == "kneel":
            kneel["lean"] += 2 * s(t * 1.4)
            return kneel
        k = 3 * prog * prog - 2 * prog ** 3  # ease in-out from kneeling to standing tall
        stand = dict(lean=-2, tl=4, tr=-4, kl=4, kr=4, al=-14, ar=14, bl=12, br=12, lift=0, head=-8)
        return {key: kneel[key] + (stand[key] - kneel[key]) * k for key in kneel}
    if action == "jump":
        c = (t % 1.6) / 1.6
        if c < 0.35:  # crouch
            d = math.sin(c / 0.35 * math.pi / 2)
            return dict(lean=10 + 20 * d, tl=40 * d, tr=34 * d, kl=80 * d, kr=74 * d, al=-40 * d, ar=-46 * d,
                        bl=20, br=20, lift=0)
        a = (c - 0.35) / 0.65
        return dict(lean=4, tl=30, tr=10, kl=60, kr=30, al=150, ar=160, bl=10, br=10,
                    lift=0.55 * math.sin(a * math.pi))
    if action == "fight":
        p = t * 2 * math.pi * 1.2
        punch_l = max(0, s(p)) ** 2
        punch_r = max(0, -s(p)) ** 2
        return dict(lean=12, tl=22, tr=-20, kl=22, kr=18, al=40 + 50 * punch_l, ar=40 + 50 * punch_r,
                    bl=120 * (1 - punch_l), br=120 * (1 - punch_r), lift=0.01 * abs(s(p)))
    if action == "sit":
        return dict(lean=-4 + 1.5 * s(t * 1.3), tl=88, tr=84, kl=90, kr=84, al=30, ar=40, bl=40, br=30, lift=0)
    b = s(t * 1.6)  # stand: slow breath
    return dict(lean=2 + b, tl=4, tr=-4, kl=4, kr=4, al=-10 - 2 * b, ar=10 + 2 * b, bl=14, br=14, lift=0)


def skeleton(action: str | dict, t: float, prog: float = 0.0, height: float = 1.0) -> dict[str, tuple[float, float]]:
    a = action if isinstance(action, dict) else _angles(action, t, prog)  # a dict is a custom pose
    v = lambda deg, ln: (math.sin(math.radians(deg)) * ln, math.cos(math.radians(deg)) * ln)  # noqa: E731
    add = lambda p, d: (p[0] + d[0], p[1] + d[1])  # noqa: E731
    hip = (0.0, -(SHIN + THIGH))
    up = (math.sin(math.radians(a["lean"])) * TORSO, -math.cos(math.radians(a["lean"])) * TORSO)
    neck = add(hip, up)
    hl = math.radians(a["lean"] + a.get("head", 0))
    head = add(neck, (math.sin(hl) * NECK, -math.cos(hl) * NECK))
    j = {"hip": hip, "neck": neck, "head": head}
    for side in ("l", "r"):
        knee = add(hip, v(a["t" + side], THIGH))
        j["knee_" + side] = knee
        j["foot_" + side] = add(knee, v(a["t" + side] - a["k" + side], SHIN))
        elbow = add(neck, v(a["a" + side], UPPER))
        j["elbow_" + side] = elbow
        j["hand_" + side] = add(elbow, v(a["a" + side] + a["b" + side], FORE))
    ground = max(y for k, (_, y) in j.items() if k.startswith(("foot", "knee")))
    dy = -ground - a["lift"]
    return {k: (x * height, (y + dy) * height) for k, (x, y) in j.items()}


BONES = (("hip", "neck"), ("neck", "elbow_l"), ("elbow_l", "hand_l"), ("neck", "elbow_r"), ("elbow_r", "hand_r"),
         ("hip", "knee_l"), ("knee_l", "foot_l"), ("hip", "knee_r"), ("knee_r", "foot_r"))


def draw_figure(d: ImageDraw.ImageDraw, j: dict, ox: float, oy: float, height: float, col, flip: bool = False,
                order: str = "lr") -> None:
    """Draw a skeleton (from ``skeleton(..., height=1)``) with its feet at (ox, oy), ``height`` px tall."""
    w = max(2, int(height * 0.052))
    P = lambda k: (ox + (-1 if flip else 1) * j[k][0] * height, oy + j[k][1] * height)  # noqa: E731
    for a, b in BONES:
        p0, p1 = P(a), P(b)
        d.line([p0, p1], fill=col, width=w)
        for x, y in (p0, p1):
            d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=col)
    hx, hy = P("head")
    r = HEAD_R * height
    d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=col)


def glow_figure(j: dict, height: int, col=(245, 248, 255), glow=(150, 200, 255)) -> tuple[Image.Image, tuple[int, int]]:
    """The hero: a white figure with a soft blue glow. Returns the sprite and the feet anchor inside it."""
    W, H = int(height * 1.5), int(height * 2.4)
    ax, ay = W // 2, int(H * 0.9)  # headroom for jumps
    core = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_figure(ImageDraw.Draw(core), j, ax, ay, height, col + (255,))
    small = core.getchannel("A").resize((W // 6, H // 6), Image.BILINEAR)
    from PIL import ImageFilter
    halo = small.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR).point(lambda v: min(255, v * 2))
    out = Image.new("RGBA", (W, H), glow + (0,))
    out.putalpha(halo)
    out.alpha_composite(core)
    return out, (ax, ay)
