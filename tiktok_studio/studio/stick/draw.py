"""Widescreen stick-figure art: people with faces, animals, sets and time of day, all drawn with skia vectors.

Every element is a function ``f(c, t, p)``: canvas, seconds into the shot, and 0-1 progress through it.
"""
from __future__ import annotations

import math
import random
from functools import lru_cache

import skia

from ..mindset.figure import skeleton
from ..render.canvas import font_path

W, H, G = 1920, 1080, 880  # frame size and the ground line people stand on
S = math.sin


# ---- small helpers -----------------------------------------------------------
def rgb(h: str) -> tuple[int, int, int]:
    return int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)


def lerp(a: str, b: str, k: float) -> str:
    return "#" + "".join(f"{int(x + (y - x) * max(0, min(1, k))):02x}" for x, y in zip(rgb(a), rgb(b)))


def paint(h: str, a: float = 1.0, stroke: float = 0, blur: float = 0) -> skia.Paint:
    p = skia.Paint(AntiAlias=True, Color=skia.Color(*rgb(h), int(255 * max(0, min(1, a)))))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def rect(c, x, y, w, h, col, a=1.0, r=0, blur=0, stroke=0):
    c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, paint(col, a, stroke, blur))


def circ(c, x, y, r, col, a=1.0, blur=0, stroke=0):
    c.drawCircle(x, y, r, paint(col, a, stroke, blur))


def oval(c, x, y, rx, ry, col, a=1.0, blur=0, stroke=0):
    c.drawOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry), paint(col, a, stroke, blur))


def line(c, pts, col, w, a=1.0):
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    c.drawPath(p, paint(col, a, w))


def poly(c, pts, col, a=1.0, blur=0):
    p = skia.Path()
    p.addPoly([skia.Point(*q) for q in pts], True)
    c.drawPath(p, paint(col, a, 0, blur))


def curve(c, pts, col, w=0, a=1.0):
    """Smooth closed blob (w=0) or open stroke through control points."""
    p = skia.Path()
    n = len(pts)
    mid = lambda i, j: ((pts[i][0] + pts[j][0]) / 2, (pts[i][1] + pts[j][1]) / 2)  # noqa: E731
    if w:
        p.moveTo(*pts[0])
        for i in range(1, n - 1):
            p.quadTo(*pts[i], *(mid(i, i + 1) if i < n - 2 else pts[-1]))
    else:
        p.moveTo(*mid(n - 1, 0))
        for i in range(n):
            p.quadTo(*pts[i], *mid(i, (i + 1) % n))
    c.drawPath(p, paint(col, a, w))


def ease(k: float) -> float:
    k = max(0.0, min(1.0, k))
    return k * k * (3 - 2 * k)


@lru_cache(maxsize=64)
def _font(size: int, name: str = "Inter-Black") -> skia.Font:
    return skia.Font(skia.Typeface.MakeFromFile(font_path(name)), size)


def text(c, s, x, y, size, col="#ffffff", a=1.0, shadow=True):
    f = _font(int(size))
    x -= f.measureText(s) / 2
    if shadow:
        c.drawString(s, x + size * 0.05, y + size * 0.06, f, paint("#000000", 0.55 * a))
    c.drawString(s, x, y, f, paint(col, a))


# ---- time of day -------------------------------------------------------------
TOD = {  # sky top, middle, horizon, tint, how strongly things take the tint, are lamps on
    "night": ("#0b1238", "#1d2a66", "#46508f", "#1b2760", 0.62, True),
    "predawn": ("#17255e", "#4a5597", "#c08aa0", "#3a4480", 0.5, True),
    "dawn": ("#4569b0", "#f09a86", "#ffd691", "#f0906c", 0.28, False),
    "day": ("#3f9fe0", "#9ad6f2", "#e8f6f4", "#ffffff", 0.0, False),
    "dusk": ("#2b2d70", "#a9527f", "#f59a62", "#6a3f78", 0.45, True),
    "dark": ("#04060f", "#0a1129", "#16224a", "#0a1024", 0.82, False),
}


def tone(col: str, tod: str) -> str:
    return lerp(col, TOD[tod][3], TOD[tod][4])


def sky(c, tod: str, moon=(1500, 210), stars=True):
    top, mid, hor = (skia.Color(*rgb(x)) for x in TOD[tod][:3])
    p = skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, G)], [top, mid, hor], [0, 0.6, 1]))
    c.drawRect(skia.Rect.MakeWH(W, H), p)
    if stars and tod in ("night", "dark", "predawn"):
        rng = random.Random(4)
        n = {"night": 70, "dark": 900, "predawn": 25}[tod]
        if tod == "dark":  # the Milky Way only shows when the lamps are off
            for k in range(70):
                x = k * 30 - 60
                circ(c, x, 520 - x * 0.24 + 40 * S(k * 0.7), 70 + 30 * S(k * 1.9), ("#6f7fd8", "#a987d6", "#7fb6e8")[k % 3], 0.10, 40)
        for _ in range(n):
            x, y = rng.uniform(0, W), rng.uniform(0, 620)
            if tod == "dark" and rng.random() < 0.55:
                y = 520 - x * 0.24 + rng.gauss(0, 75)
            circ(c, x, y, rng.uniform(0.8, 2.6), "#ffffff", rng.uniform(0.35, 1))
    if moon and tod in ("night", "dark", "predawn"):
        circ(c, *moon, 120, "#cfd9ff", 0.25, 50)
        circ(c, *moon, 58, "#f3f1e2")
        for dx, dy, r in ((-18, -12, 13), (16, 14, 9), (12, -22, 7)):
            circ(c, moon[0] + dx, moon[1] + dy, r, "#dcd8c4")


def sun(x=960, y0=900, y1=700, r=90):
    def f(c, t, p):
        y = y0 + (y1 - y0) * ease(p)
        circ(c, x, y, r * 4.2, "#ffcf7a", 0.35, 110)
        circ(c, x, y, r, "#fff2c4")
    return f


# ---- sets: each has a far and a near layer, cached as pictures ------------------
def _skyline(c, tod, base=G - 90, lit=True, seed=2, tall=1.0):
    rng = random.Random(seed)
    col = lerp(TOD[tod][1], TOD[tod][3], 0.55) if tod != "day" else "#a9cfe0"
    x = -120
    while x < W + 120:
        w, h = rng.randint(70, 170), rng.randint(130, 430) * tall
        rect(c, x, base - h, w, h + 300, col)
        if lit and TOD[tod][5]:
            for wy in range(int(base - h + 20), int(base - 20), 30):
                for wx in range(int(x + 12), int(x + w - 18), 24):
                    if rng.random() < 0.4:
                        rect(c, wx, wy, 11, 15, "#ffd98a", rng.uniform(0.4, 0.95))
        x += w + rng.randint(0, 18)


def _house(c, x, w, h, col, tod, door=True, sign="", seed=0):
    b = G - 34
    lamps = TOD[tod][5]
    rect(c, x, b - h, w, h, tone(col, tod))
    rect(c, x - 10, b - h - 22, w + 20, 30, tone(lerp(col, "#3a2a2a", 0.5), tod), r=6)
    rect(c, x, b - h, w * 0.08, h, "#000000", 0.08)
    glass = "#ffd884" if lamps else ("#cfeaf6" if tod in ("day", "dawn") else "#131c3c")
    rng = random.Random(seed)
    for row in range(int((h - 210) // 130)):
        for k in range(2):
            wx, wy = x + w * (0.16 + 0.42 * k), b - h + 36 + row * 130
            g = glass if (not lamps or rng.random() < 0.7) else tone("#26305e", tod)
            if lamps and g == glass:
                rect(c, wx - 14, wy - 14, w * 0.26 + 28, 108, glass, 0.25, 8, 18)
            rect(c, wx - 6, wy - 6, w * 0.26 + 12, 92, tone("#f4efe4", tod), r=4)
            rect(c, wx, wy, w * 0.26, 80, g, r=2)
            line(c, [(wx + w * 0.13, wy), (wx + w * 0.13, wy + 80)], tone("#f4efe4", tod), 5)
    if sign:
        rect(c, x + 18, b - 178, w - 36, 142, glass, r=4)
        rect(c, x + 18, b - 36, w - 36, 36, tone("#6b4a3a", tod))
        for k in range(8):
            ww = (w - 10) / 8
            poly(c, [(x + 5 + k * ww, b - 206), (x + 5 + (k + 1) * ww, b - 206), (x + 5 + (k + 1) * ww, b - 160), (x + 5 + k * ww, b - 160)],
                 tone("#e2584d" if k % 2 else "#fbf3e6", tod))
        rect(c, x + w / 2 - 95, b - 262, 190, 46, tone("#3b2a24", tod), r=8)
        text(c, sign, x + w / 2, b - 228, 30, tone("#ffe9c0", tod) if not lamps else "#ffe9c0", shadow=False)
    elif door:
        rect(c, x + w * 0.36, b - 172, w * 0.28, 172, tone("#f4efe4", tod), r=4)
        rect(c, x + w * 0.39, b - 164, w * 0.22, 164, tone(lerp(col, "#4a1f1f", 0.65), tod), r=3)
        circ(c, x + w * 0.575, b - 80, 5, "#e9c46a")


def _lamp(c, x, tod, base=G - 20, h=390):
    line(c, [(x, base), (x, base - h)], tone("#39405a", tod), 11)
    line(c, [(x, base - h), (x + 52, base - h - 16)], tone("#39405a", tod), 9)
    if TOD[tod][5]:
        poly(c, [(x + 40, base - h - 4), (x + 74, base - h - 4), (x + 210, base + 26), (x - 100, base + 26)], "#ffdf8f", 0.16, 14)
        circ(c, x + 57, base - h - 6, 40, "#ffe9a8", 0.55, 20)
    rect(c, x + 36, base - h - 22, 44, 16, tone("#39405a", tod), r=6)


def street_far(c, tod):
    sky(c, tod)
    _skyline(c, tod)


def street_near(c, tod):
    x = -190
    for k, (w, h, col, sign) in enumerate(((330, 470, "#d98c5f", ""), (300, 560, "#6fa3a0", ""), (360, 430, "#e3c07a", "BAKERY"),
                                           (310, 600, "#b8697a", ""), (340, 480, "#7f8fc0", ""), (320, 540, "#d7a08a", ""),
                                           (340, 450, "#88b088", ""))):
        _house(c, x, w, h, col, tod, sign=sign, seed=k)
        x += w + 6
    rect(c, -200, G - 36, W + 400, 100, tone("#b9b3aa", tod))
    rect(c, -200, G + 56, W + 400, 12, tone("#8d8880", tod))
    rect(c, -200, G + 68, W + 400, 300, tone("#575a66", tod))
    for k in range(12):
        rect(c, -150 + k * 200, G + 146, 110, 9, tone("#d8d4c4", tod))
    for lx in (210, 900, 1590):
        _lamp(c, lx, tod)


def room_far(c, tod):
    sky(c, tod, moon=(620, 300))
    _skyline(c, tod, base=G - 200)


def room_near(c, tod):
    lit = tod not in ("dark",)
    wall = "#c98f73" if tod == "day" else lerp("#4a3a68", "#c98f73", 0.35 if lit else 0.0)
    p = skia.Path()
    p.addRect(skia.Rect.MakeLTRB(-200, -200, W + 200, G - 10))
    p.addRect(skia.Rect.MakeLTRB(430, 190, 850, 560))  # the window is a hole in the wall
    p.setFillType(skia.PathFillType.kEvenOdd)
    c.drawPath(p, paint(wall))
    rect(c, 418, 178, 444, 394, "#f1e6d6", stroke=24, r=6)
    line(c, [(640, 190), (640, 560)], "#f1e6d6", 12)
    line(c, [(430, 375), (850, 375)], "#f1e6d6", 12)
    rect(c, 396, 566, 488, 26, "#e4d5c0", r=6)
    for x0, sgn in ((388, 1), (892, -1)):  # curtains
        poly(c, [(x0 - 60 * sgn, 150), (x0 + 60 * sgn, 150), (x0 + 24 * sgn, 640), (x0 - 70 * sgn, 640)], lerp("#b8504c", wall, 0.2))
    rect(c, 330, 138, 620, 14, "#5b3b31", r=7)
    rect(c, -200, G - 10, W + 400, 400, lerp("#8a5a42", "#2a2246", 0.0 if tod == "day" else 0.45))
    for k in range(5):
        line(c, [(-200, G + 30 + k * 44), (W + 200, G + 30 + k * 44)], "#000000", 3, 0.12)
    rect(c, 1010, 330, 260, 18, "#6b4636", r=4)  # shelf
    for k, (bw, bh, bc) in enumerate(((26, 90, "#e2584d"), (22, 74, "#e3c07a"), (30, 98, "#6fa3a0"), (24, 80, "#b8697a"), (26, 92, "#7f8fc0"))):
        rect(c, 1026 + k * 34, 330 - bh, bw, bh, bc, r=3)
    circ(c, 1232, 296, 32, "#6fae72")
    rect(c, 1212, 300, 40, 30, "#d98c5f", r=5)
    rect(c, 30, G - 150, 300, 118, "#6b4636", r=10)  # bed
    rect(c, -200, G - 270, 250, 260, "#5b3b31", r=16)
    rect(c, -60, G - 176, 420, 70, "#efe6da", r=22)
    rect(c, 120, G - 188, 270, 110, "#5f79b8", r=22)
    if lit:
        circ(c, 1140, 700, 330, "#ffc478", 0.16, 90)


def door(open_at=None, x=1440, tod_out="night", closed_at=None):
    """Room door on the right wall; it swings open (or shut) at the given progress."""
    def f(c, t, p):
        k = 0.0 if open_at is None else ease((p - open_at) / 0.12)
        if closed_at is not None:
            k = 1 - ease((p - closed_at) / 0.1)
        rect(c, x - 18, G - 478, 296, 470, "#f1e6d6", r=6)
        rect(c, x, G - 460, 260, 452, TOD[tod_out][1])
        rect(c, x, G - 200, 260, 192, TOD[tod_out][2])
        rect(c, x, G - 60, 260, 52, tone("#b9b3aa", tod_out))
        w = 260 * (1 - 0.82 * k)
        poly(c, [(x + 260, G - 460), (x + 260 - w, G - 460 - 26 * k), (x + 260 - w, G - 8 + 22 * k), (x + 260, G - 8)], "#8c3f3c")
        circ(c, x + 260 - w + 22, G - 230, 10, "#e9c46a")
    return f


def hill_far(c, tod):
    sky(c, tod, moon=(420, 230))
    curve(c, [(-300, 760), (300, 560), (900, 700), (1500, 540), (2300, 720), (2300, 1500), (-300, 1500)], tone("#5d8a77", tod))


def hill_near(c, tod):
    rng = random.Random(9)
    if TOD[tod][5]:
        for _ in range(90):
            circ(c, rng.uniform(900, 1900), rng.uniform(700, 800), rng.uniform(1.5, 4), "#ffd98a", rng.uniform(0.4, 1))
    rect(c, -200, G - 34, W + 400, 500, tone("#4f7f5a", tod))
    rect(c, -200, G - 10, W + 400, 110, tone("#5d606c", tod))
    for k in range(12):
        rect(c, -150 + k * 200, G + 38, 100, 8, tone("#d8d4c4", tod))
    for k in range(9):
        x = -60 + k * 250 + rng.randint(-40, 40)
        _tree(c, x, G - 30, rng.uniform(0.6, 1.0), tod)


def _tree(c, x, y, s, tod, col="#4c8a5e"):
    rect(c, x - 9 * s, y - 110 * s, 18 * s, 110 * s, tone("#6b4a3a", tod))
    for dx, dy, r in ((-42, -140, 58), (42, -145, 56), (0, -205, 70)):
        circ(c, x + dx * s, y + dy * s, r * s, tone(col, tod))


def meadow_far(c, tod):
    sky(c, tod, moon=(1540, 200))
    curve(c, [(-300, 720), (400, 600), (1100, 690), (1800, 560), (2300, 650), (2300, 1500), (-300, 1500)], tone("#6fa07a", tod))


def meadow_near(c, tod):
    rect(c, -200, G - 60, W + 400, 500, tone("#5f9a63", tod))
    rng = random.Random(3)
    for _ in range(230):
        x, y = rng.uniform(-100, W + 100), rng.uniform(G - 40, H + 60)
        line(c, [(x, y), (x + rng.uniform(-8, 8), y - rng.uniform(18, 44))], tone("#7fb878", tod), 4)


def forest_far(c, tod):
    sky(c, tod, moon=(1300, 190))
    rng = random.Random(8)
    for k in range(24):
        x = -80 + k * 90
        rect(c, x, 0, rng.randint(18, 42), G, lerp(tone("#3f5f58", tod), TOD[tod][1], 0.45))


def forest_near(c, tod):
    rng = random.Random(5)
    for x in (60, 330, 1560, 1810):
        rect(c, x, -100, rng.randint(70, 110), G + 100, tone("#4a3b3a", tod))
    for k in range(26):
        circ(c, -60 + k * 82, -10 + 40 * S(k * 2.1), 110, tone("#2f6a50", tod))
    rect(c, -200, G - 30, W + 400, 400, tone("#3d5a44", tod))
    for k in range(40):
        x = -100 + k * 54
        curve(c, [(x, G + 10), (x + 14, G - 50), (x + 40, G - 58 + 14 * S(k))], tone("#5a9466", tod), 6)


def city_far(c, tod):
    sky(c, tod, moon=None if tod == "dark" else (1500, 190))


def city_near(c, tod):
    _skyline(c, tod, base=G + 60, seed=12, tall=1.25)
    rect(c, -200, G + 20, W + 400, 400, tone("#4a5a63", tod))
    line(c, [(-200, G - 70), (W + 200, G - 70)], tone("#737a90", tod), 10)
    for k in range(30):
        line(c, [(-180 + k * 80, G - 70), (-180 + k * 80, G + 24)], tone("#737a90", tod), 6)


def plain_far(c, tod):
    a = {"night": ("#2c3a80", "#0a1030"), "dawn": ("#ffc58a", "#d0607a"), "day": ("#bfe6f5", "#4aa3e0")}.get(tod, ("#101a3e", "#04060f"))
    p = skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(960, 500), 1200, [skia.Color(*rgb(x)) for x in a]))
    c.drawRect(skia.Rect.MakeLTRB(-300, -300, W + 300, H + 300), p)


def _nothing(c, tod):
    pass


SETS = {"street": (street_far, street_near), "room": (room_far, room_near), "hill": (hill_far, hill_near),
        "meadow": (meadow_far, meadow_near), "forest": (forest_far, forest_near), "city": (city_far, city_near),
        "plain": (plain_far, _nothing)}
M = 160  # how far layers extend past the frame, so the camera can move


@lru_cache(maxsize=24)
def layer(name: str, tod: str, k: int) -> skia.Image:
    s = skia.Surface(W + 2 * M, H + 2 * M)
    c = s.getCanvas()
    if k == 0:  # the far layer has no edges to hide: stretch it over the margin
        c.scale((W + 2 * M) / W, (H + 2 * M) / H)
    else:
        c.translate(M, M)
    SETS[name][k](c, tod)
    return s.makeImageSnapshot()


# ---- people ------------------------------------------------------------------
WHO = {  # body, scarf, hat, hair, eye size
    "you": dict(col="#f4f7ff", scarf="#e5383b"),
    "max": dict(col="#ffe3a3", cap="#3f8f6b"),
    "teacher": dict(col="#ffd2c2", hair="#7a4a2f"),
    "kid": dict(col="#c9f0d8", cap="#f0a33c"),
    "daughter": dict(col="#f4f7ff", hair="#c97b4a"),
    "luma": dict(col="#e3dcff", scarf="#e5383b", hair="#59458f", eye=1.12),
    "girl": dict(col="#dfe6ff", scarf="#e5383b", hair="#2f2a55", eye=2.1),
    "a": dict(col="#ffc9b8"), "b": dict(col="#bfe3ff", cap="#d0607a"), "c": dict(col="#d9f2bd", hair="#6b4a3a"),
    "d": dict(col="#ffe0f0", hair="#30304a"), "e": dict(col="#ffe3a3"), "f": dict(col="#d4d0ff", cap="#444c7a"),
}
POSES = {
    "point": dict(lean=2, tl=6, tr=-6, kl=4, kr=4, al=88, ar=-12, bl=4, br=14, lift=0),
    "phone": dict(lean=2, tl=5, tr=-5, kl=4, kr=4, al=30, ar=-10, bl=138, br=14, lift=0),
    "arms_up": dict(lean=-3, tl=10, tr=-10, kl=4, kr=4, al=128, ar=-128, bl=20, br=-20, lift=0),
    "look_up": dict(lean=-4, tl=5, tr=-5, kl=4, kr=4, al=-8, ar=10, bl=12, br=12, lift=0, head=-16),
    "bike": dict(lean=34, tl=70, tr=30, kl=70, kr=50, al=62, ar=58, bl=10, br=14, lift=0),
    "hold": dict(lean=2, tl=5, tr=-5, kl=4, kr=4, al=42, ar=38, bl=50, br=50, lift=0),
    "slump": dict(lean=20, tl=5, tr=-5, kl=10, kr=10, al=2, ar=-6, bl=6, br=6, lift=0, head=24),
}


def _face(c, x, y, r, face, eye, t, flip, look):
    d = -1 if flip else 1
    ink = "#1a1c2e"
    blink = face not in ("sleep",) and (t * 0.31 + x * 0.013) % 1 < 0.035
    big = eye > 1.4
    for k in (-1, 1):
        ex, ey = x + d * r * 0.16 + k * r * (0.36 if not big else 0.42), y - r * 0.02
        if face == "sleep" or blink:
            curve(c, [(ex - r * 0.17, ey), (ex, ey + r * 0.13), (ex + r * 0.17, ey)], ink, r * 0.09)
            continue
        er = r * 0.125 * eye * (1.35 if face in ("shock", "scared") else 1)
        if big or face in ("shock", "scared"):
            circ(c, ex, ey, er * 1.25, "#ffffff")
            circ(c, ex, ey, er * 1.25, ink, stroke=r * 0.045)
            circ(c, ex + d * er * 0.2 + look * er * 0.4, ey, er * (0.85 if big else 0.55), "#7a4b1e" if big else ink)
            if big:
                circ(c, ex + d * er * 0.2 + look * er * 0.4, ey, er * 0.55, ink)
            circ(c, ex - er * 0.2, ey - er * 0.35, er * 0.24, "#ffffff")
        else:
            circ(c, ex + look * r * 0.05, ey, er, ink)
        if face in ("sad", "scared", "tired"):
            line(c, [(ex - k * r * 0.18, ey - r * 0.40), (ex + k * r * 0.16, ey - r * 0.26)], ink, r * 0.07)
    if face == "tired":
        for k in (-1, 1):
            curve(c, [(x + d * r * 0.16 + k * r * 0.36 - r * 0.15, y + r * 0.2), (x + d * r * 0.16 + k * r * 0.36, y + r * 0.3),
                      (x + d * r * 0.16 + k * r * 0.36 + r * 0.15, y + r * 0.2)], "#8b86b8", r * 0.07)
    mx, my = x + d * r * 0.18, y + r * 0.48
    if face == "talk":
        oval(c, mx, my, r * 0.17, r * (0.06 + 0.12 * abs(S(t * 11))), ink)
    elif face in ("shock", "scared"):
        oval(c, mx, my + r * 0.05, r * 0.12, r * 0.17, ink)
    elif face == "sleep":
        oval(c, mx, my, r * 0.07, r * (0.05 + 0.03 * S(t * 2)), ink)
    else:
        b = {"happy": 0.24, "ok": 0.07, "sad": -0.17, "tired": -0.05}.get(face, 0.05) * r
        curve(c, [(mx - r * 0.24, my - b * 0.4), (mx, my + b), (mx + r * 0.24, my - b * 0.4)], ink, r * 0.085)


def body(c, who, x, y, h, pose, face, t, p, flip=False, look=0.0, grey=0.0, eye=None, rot=0.0):
    w = WHO[who]
    d = -1 if flip else 1
    g = lambda col: lerp(col, "#8a8f9f", grey)  # noqa: E731
    col = g(w["col"])
    j = skeleton(pose if isinstance(pose, dict) else POSES.get(pose, pose), t, p)
    c.save()
    c.translate(x, y)
    c.rotate(rot * d)
    P = lambda k: (d * j[k][0] * h, j[k][1] * h)  # noqa: E731
    th = h * 0.058
    dark = lerp(col, "#3a4270", 0.28)
    limb = lambda ks, cc: curve(c, [P(k) for k in ks], cc, th)  # noqa: E731
    bent = lambda ks, cc: line(c, [P(k) for k in ks], cc, th)  # noqa: E731
    bent(("neck", "elbow_r", "hand_r"), dark)
    bent(("hip", "knee_r", "foot_r"), dark)
    line(c, [P("hip"), P("neck")], col, th * 1.1)
    bent(("hip", "knee_l", "foot_l"), col)
    r = h * 0.128
    hx, hy = P("head")
    nx, ny = P("neck")
    hx, hy = hx + (hx - nx) * 0.25, hy + (hy - ny) * 0.25
    if "scarf" in w:
        sc = g(w["scarf"])
        wave = S(t * 5) * h * 0.02
        curve(c, [(nx, ny), (nx - d * h * 0.10, ny + h * 0.02 + wave), (nx - d * h * 0.20, ny + h * 0.05 - wave), (nx - d * h * 0.27, ny + h * 0.10 + wave)],
              lerp(sc, "#000000", 0.18), h * 0.052)
        line(c, [(nx - h * 0.05, ny - h * 0.005), (nx + h * 0.05, ny + h * 0.005)], sc, h * 0.066)
    if "hair" in w:  # behind the head
        curve(c, [(hx - d * r * 0.5, hy - r * 0.6), (hx - d * r * 1.5, hy - r * 0.3), (hx - d * r * 1.55, hy + r * 1.1)], g(w["hair"]), r * 0.55)
    circ(c, hx, hy, r, col)
    if "hair" in w:
        path = skia.Path()
        path.addArc(skia.Rect.MakeLTRB(hx - r * 1.05, hy - r * 1.08, hx + r * 1.05, hy + r), 180, 180)
        path.quadTo(hx + d * r * 0.2, hy - r * 0.2, hx - r * 1.05 if d > 0 else hx - r * 1.05, hy)
        c.drawPath(path, paint(g(w["hair"])))
    if "cap" in w:
        path = skia.Path()
        path.addArc(skia.Rect.MakeLTRB(hx - r * 1.06, hy - r * 1.12, hx + r * 1.06, hy + r * 0.6), 180, 180)
        path.close()
        c.drawPath(path, paint(g(w["cap"])))
        line(c, [(hx + d * r * 0.3, hy - r * 0.27), (hx + d * r * 1.5, hy - r * 0.24)], lerp(g(w["cap"]), "#000000", 0.2), r * 0.2)
    _face(c, hx, hy + r * 0.12, r, face, eye or w.get("eye", 1.0), t, flip, look)
    bent(("neck", "elbow_l", "hand_l"), col)
    c.restore()


def fig(who, x, do="stand", face="ok", flip=False, to=None, y=G, h=360, show=0.0, until=1.01, look=0.0, grey=0.0, eye=None,
        fall_at=None, rise_at=None, face2=None, at2=0.5, speed=1.0):
    """A person. ``to`` walks them there; ``fall_at``/``rise_at`` drop them asleep or stand them up at that progress."""
    def f(c, t, p):
        if not show <= p < until:
            return
        xx = x if to is None else x + (to - x) * min(1.0, p / (fall_at or 1.0))  # a sleeper stops where they drop
        fc = face2 if face2 and p >= at2 else face
        rot, dy, act = 0.0, 0.0, do
        if do == "lie":
            rot, dy, act, fc = -88, -h * 0.075, "stand", ("sleep" if face == "ok" else face)
        if fall_at is not None and p >= fall_at:
            k = min(1.0, (t - fall_at * t / max(p, 1e-6)) / 0.7)
            k = k * k
            rot, dy, act, fc = -88 * k, -h * 0.075 * k, "slump" if k < 1 else "stand", "sleep"
        if rise_at is not None:
            k = ease((p - rise_at) / 0.25)
            rot, dy, act = -88 * (1 - k), -h * 0.075 * (1 - k), "stand" if k < 1 else do
            fc = "sleep" if p < rise_at else fc
        oval(c, xx - (-1 if flip else 1) * h * 0.45 * (-rot / 88), y + 6, h * (0.17 + 0.33 * -rot / 88), h * 0.03, "#000000", 0.28, 5)
        body(c, who, xx, y + dy, h, act, fc, t * speed, p, flip, look, grey, eye, rot)
        if fc == "sleep" and rot < -60:
            for k in range(3):
                a = (t * 0.45 + k / 3 + x * 0.001) % 1
                hx = xx - (-1 if flip else 1) * h * 0.95 + 16 * S(a * 7)
                text(c, "z", hx + a * 26, y - h * 0.22 - a * 110, 24 + 16 * a, "#cfe0ff", (1 - a) * 0.85, shadow=False)
    return f


def crowd(xs, do="walk", face="happy", v=0, y=G, h=330, **kw):
    fs = [fig("abcdef"[i % 6], x, do, face, flip=(v < 0) if v else i % 2 == 1, to=x + v if v else None, y=y + (i * 37 % 3) * 8,
              h=h * (0.92 + (i * 29 % 5) * 0.04), **kw) for i, x in enumerate(xs)]
    return lambda c, t, p: [f(c, t + i * 0.43, p) for i, f in enumerate(fs)]


# ---- animals (all face right; feet at x, y) --------------------------------------
def _animal(draw):
    def make(x, s=1.0, flip=False, to=None, y=G, show=0.0, until=1.01, tod="night", still=False, shadow=True, **kw):
        def f(c, t, p):
            if not show <= p < until:
                return
            xx = x if to is None else x + (to - x) * p
            c.save()
            c.translate(xx, y)
            c.scale(-s if flip else s, s)
            if shadow:
                oval(c, 0, 4, 90, 9, "#000000", 0.25, 5)
            draw(c, t, 0.0 if to is None or still else 1.0, lambda h: lerp(h, TOD[tod][3], TOD[tod][4] * 0.45), **kw)
            c.restore()
        return f
    return make


def _legs(c, xs, top, col, w, t, walk, amp=22):
    for i, x in enumerate(xs):
        a = walk * amp * S(t * 6 + i * math.pi * (1 if i % 2 else 0.5))
        line(c, [(x, top), (x + a * 0.4, top / 2), (x + a, 0)], col, w)


def _eye(c, x, y, r=5, glow=False):
    if glow:
        circ(c, x, y, r * 2.6, "#d9ffb0", 0.6, 7)
        circ(c, x, y, r * 1.25, "#f3ffd6")
    else:
        circ(c, x, y, r, "#15131c")
        circ(c, x + r * 0.3, y - r * 0.35, r * 0.35, "#ffffff")


def _deer(c, t, walk, k, glow=False, antlers=True):
    col, dk = k("#b9794a"), k("#8a5536")
    _legs(c, (-58, 48), -96, dk, 11, t + 0.4, walk)
    curve(c, [(-100, -150), (-40, -172), (50, -166), (88, -150), (74, -96), (0, -84), (-86, -92)], col)
    _legs(c, (-70, 60), -98, col, 12, t, walk)
    b = 3 * S(t * 1.5)
    line(c, [(66, -140), (104, -214 + b)], col, 36)
    curve(c, [(84, -246 + b), (124, -252 + b), (164, -224 + b), (158, -204 + b), (110, -200 + b), (84, -214 + b)], col)
    circ(c, 161, -216 + b, 7, k("#2c1d1a"))
    curve(c, [(92, -238 + b), (62, -262 + b), (58, -240 + b), (88, -222 + b)], dk)
    circ(c, -100, -140, 13, k("#f3e6d6"))
    if antlers:
        for dx in (0, 16):
            curve(c, [(100 + dx, -246 + b), (84 + dx, -290 + b), (108 + dx, -326 + b)], k("#e6d3b3"), 7)
            line(c, [(92 + dx, -286 + b), (124 + dx, -304 + b)], k("#e6d3b3"), 6)
    _eye(c, 124, -231 + b, 6, glow)


def _fox(c, t, walk, k, glow=False):
    col = k("#e2783a")
    w = 8 * S(t * 3)
    curve(c, [(-60, -58), (-110, -80 + w), (-150, -60 + w)], col, 28)
    circ(c, -152, -60 + w, 14, k("#fbf0e2"))
    _legs(c, (-38, 40, -46, 48), -46, k("#6b3a24"), 8, t * 1.3, walk, 16)
    curve(c, [(-66, -72), (0, -84), (60, -76), (62, -42), (0, -34), (-60, -40)], col)
    curve(c, [(46, -104), (80, -116), (122, -82), (84, -68), (50, -72)], col)
    curve(c, [(76, -80), (122, -82), (86, -66)], k("#fbf0e2"))
    poly(c, [(54, -104), (58, -138), (78, -108)], col)
    circ(c, 118, -82, 5, k("#1c1518"))
    _eye(c, 86, -92, 4.5, glow)


def _bear(c, t, walk, k, sit=False, glow=False):
    col, dk = k("#6e4a38"), k("#4f3428")
    if sit:
        curve(c, [(-78, 0), (-104, -120), (-60, -236), (24, -250), (74, -150), (84, 0)], col)
        oval(c, 12, -90, 52, 74, k("#86604a"))
        for x in (-40, 62):
            oval(c, x + 18, -12, 42, 20, dk)
        line(c, [(48, -180), (72, -92)], dk, 34)
        hx, hy = 22, -292 + 3 * S(t * 1.4)
    else:
        _legs(c, (-88, 72), -92, dk, 42, t * 0.75 + 0.6, walk, 26)
        curve(c, [(-140, -110), (-116, -202), (-20, -216), (56, -236), (128, -190), (120, -96), (0, -74), (-118, -76)], col)
        _legs(c, (-104, 88), -94, col, 44, t * 0.75, walk, 26)
        hx, hy = 156, -186 + 5 * S(t * 2) * walk
    for dx in (-34, 30):
        circ(c, hx + dx, hy - 44, 19, dk)
    circ(c, hx, hy, 58, col)
    oval(c, hx + 40, hy + 18, 34, 24, k("#a37a5e"))
    oval(c, hx + 66, hy + 8, 11, 8, k("#17131a"))
    _eye(c, hx + 22, hy - 14, 6.5, glow)


def _tarsier(c, t, walk, k, eye=1.0):
    col, dk = k("#a9825f"), k("#7d5c43")
    curve(c, [(20, -30), (70, 40), (40, 140)], dk, 9)
    oval(c, 0, -60, 52, 74, col)
    for d in (-1, 1):
        line(c, [(d * 40, -80), (d * 74, -30), (d * 52, 6)], dk, 14)
        oval(c, d * 78, -204, 26, 38, dk)
        oval(c, d * 78, -204, 15, 26, k("#d9ab93"))
    oval(c, 0, -170, 78, 66, col)
    for d in (-1, 1):
        circ(c, d * 36, -172, 37 * eye, k("#20140f"))
        circ(c, d * 36, -172, 34 * eye, "#f0a63a")
        circ(c, d * 36 + 3 * S(t), -172, 13, "#120c10")
        circ(c, d * 36 - 9, -184, 7, "#ffffff")
    oval(c, 0, -134, 9, 6, dk)
    curve(c, [(-14, -122), (0, -115), (14, -122)], "#3a2620", 4)


def _shrew(c, t, walk, k):
    curve(c, [(-50, -20), (-100, -34 + 8 * S(t * 3)), (-140, -14)], k("#b58a7a"), 6)
    curve(c, [(-60, -6), (-54, -52), (10, -58), (70, -30), (88, -16), (50, -2)], k("#8d7a78"))
    circ(c, 22, -52, 13, k("#c49c94"))
    circ(c, 88, -18, 5, "#241a1e")
    _eye(c, 52, -32, 5.5)
    _legs(c, (-30, 30), -8, k("#b58a7a"), 6, t * 2, walk, 9)


def _dino(c, t, walk, k):
    col, dk = k("#5f8f7a"), k("#456b5c")
    _legs(c, (-110, 70), -170, dk, 52, t * 0.4 + 1, walk, 34)
    curve(c, [(-150, -210), (-330, -170), (-480, -70 + 14 * S(t))], col, 54)
    curve(c, [(-190, -190), (-120, -300), (60, -300), (150, -220), (110, -130), (-140, -130)], col)
    _legs(c, (-130, 90), -170, col, 56, t * 0.4, walk, 34)
    n = 10 * S(t * 0.8)
    curve(c, [(100, -240), (240, -330), (270 + n, -540)], col, 58)
    curve(c, [(236 + n, -580), (300 + n, -592), (372 + n, -548), (350 + n, -516), (250 + n, -520)], col)
    _eye(c, 300 + n, -556, 8)


def _bird(c, t, walk, k, col="#e9eef8"):
    hop = abs(S(t * 3.1)) * 7
    c.translate(0, -hop)
    curve(c, [(-34, -26), (-8, -42), (18, -30), (8, -8), (-14, -8)], k(col))
    circ(c, 18, -40, 12, k(col))
    poly(c, [(28, -42), (42, -37), (28, -33)], "#f0a33c")
    _eye(c, 21, -42, 2.6)
    line(c, [(-4, -8), (-4, 0)], "#c07a3a", 3)
    line(c, [(4, -8), (4, 0)], "#c07a3a", 3)


deer, fox, bear, tarsier, shrew, dino, bird = map(_animal, (_deer, _fox, _bear, _tarsier, _shrew, _dino, _bird))


def birds(n, x0, x1, y=G, seed=1, **kw):
    rng = random.Random(seed)
    fs = [bird(rng.uniform(x0, x1), rng.uniform(0.8, 1.25), rng.random() < 0.5, y=y + rng.uniform(-4, 10),
               col=rng.choice(("#e9eef8", "#8fb3d9", "#5a5f78", "#e8b0a0")), **kw) for _ in range(n)]
    return lambda c, t, p: [f(c, t + i * 0.7, p) for i, f in enumerate(fs)]


def moths(n, x, y, spread=130, fade=False, seed=2):
    rng = random.Random(seed)
    q = [(rng.uniform(0, 7), rng.uniform(0.4, 1), rng.uniform(1.2, 2.4)) for _ in range(n)]

    def f(c, t, p):
        for i, (o, r, v) in enumerate(q):
            a = 1.0 if not fade else max(0.0, 1 - p * 1.5 + (i % 5) * 0.12)
            mx, my = x + spread * r * S(t * v + o), y + spread * 0.7 * r * math.cos(t * v * 1.3 + o * 2)
            fl = abs(S(t * 22 + o)) * 9 + 3
            for d in (-1, 1):
                poly(c, [(mx, my - 4), (mx + d * fl, my - 10), (mx + d * fl * 0.8, my + 7)], "#fff3cf", 0.9 * a)
    return f


# ---- props and overlays --------------------------------------------------------
def at(k, f, until=1.01):
    """Show an element only from progress ``k``."""
    return lambda c, t, p: f(c, t, p) if k <= p < until else None


def stat(big, small="", x=960, y=300, size=150, col="#ffd166", show=0.12):
    def f(c, t, p):
        k = ease((p - show) / 0.10)
        if k > 0:
            text(c, big, x, y + 30 * (1 - k), size, col, k)
            if small:
                text(c, small, x, y + size * 0.52 + 30 * (1 - k), size * 0.34, "#ffffff", k)
    return f


def light(x0, x1, tod="#ffd78a"):
    """The edge of the sunlight crossing the ground."""
    def f(c, t, p):
        x = x0 + (x1 - x0) * p
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(-M, 0, x, H + M))
        rect(c, -M, 0, x + M, H + M, tod, 0.26)
        rect(c, -M, G - 34, x + M, 400, "#fff0bf", 0.38)
        c.restore()
        line(c, [(x, G - 34), (x - 40, H + M)], "#fffbe6", 8, 0.9)
        rect(c, x - 60, 0, 60, H, "#fff6d0", 0.22, 0, 30)
    return f


def tint(col, a0, a1=None):
    return lambda c, t, p: rect(c, -M, -M, W + 2 * M, H + 2 * M, col, a0 + ((a0 if a1 is None else a1) - a0) * p)


def title(big, small="", col="#ffffff"):
    def f(c, t, p):
        k = ease(t / 0.5)
        lines = big.split("|")
        for i, s in enumerate(lines):
            text(c, s, 960, 520 + (i - (len(lines) - 1) / 2) * 150 + 20 * (1 - k), 132, col, k)
        if small:
            text(c, small, 960, 520 + len(lines) * 76 + 60, 52, "#ffd166", k)
    return f


def moonphase(k):
    """Chapter cards count the hours with a row of moons."""
    def f(c, t, p):
        for i in range(8):
            x = 960 + (i - 3.5) * 84
            circ(c, x, 760, 24, "#f3f1e2", 0.95 if i < k else 0.18)
            if i < k:
                circ(c, x, 760, 40, "#cfd9ff", 0.2, 14)
    return f


def eye_diagram(hole=False):
    def f(c, t, p):
        x, y = 960, 560
        k = ease(t / 0.8)
        c.save()
        path = skia.Path()
        path.moveTo(x - 430, y)
        path.quadTo(x, y - 390 * k, x + 430, y)
        path.quadTo(x, y + 390 * k, x - 430, y)
        c.drawPath(path, paint("#f7f4ea"))
        c.clipPath(path, skia.ClipOp.kIntersect, True)
        circ(c, x, y, 176, "#3f7fb0")
        circ(c, x, y, 176, "#24527a", stroke=16)
        for i in range(36):
            a = i * math.pi / 18
            line(c, [(x + 90 * math.cos(a), y + 90 * S(a)), (x + 164 * math.cos(a), y + 164 * S(a))], "#7fb8de", 5, 0.6)
        circ(c, x, y, 80 + 22 * ease(p * 2), "#0b0d18")
        circ(c, x - 46, y - 58, 24, "#ffffff", 0.9)
        rng = random.Random(6)
        if hole:
            for _ in range(420):
                a, r = rng.uniform(0, 6.283), rng.uniform(34, 170)
                circ(c, x + r * math.cos(a), y + r * S(a), 4, "#a9c8ff", 0.35 + 0.5 * ((t * 1.7 + r) % 1))
            circ(c, x, y, 34 + 4 * S(t * 4), "#ff5d5d", 1, stroke=9)
        c.restore()
        c.drawPath(path, paint("#0b0d18", 1, 12))
    return f


def bar(x, y, w, k_to, col, label, show=0.1):
    def f(c, t, p):
        k = ease((p - show) / 0.35)
        rect(c, x, y, w, 58, "#ffffff", 0.12, 29)
        if k * k_to * w > 6:
            rect(c, x, y, max(58, w * k_to * k), 58, col, 1, 29)
        c.drawString(label, x, y - 20, _font(44), paint("#ffffff"))
    return f


def clock(h0, h1, x=300, y=290, r=130):
    def f(c, t, p):
        h = h0 + (h1 - h0) * p
        circ(c, x, y, r + 12, "#0b1030", 0.55, 16)
        circ(c, x, y, r, "#fbf6e9")
        circ(c, x, y, r, "#39405a", stroke=12)
        for i in range(12):
            a = i * math.pi / 6
            line(c, [(x + r * 0.78 * S(a), y - r * 0.78 * math.cos(a)), (x + r * 0.88 * S(a), y - r * 0.88 * math.cos(a))], "#39405a", 6)
        for v, ln, w, cc in ((h / 12, 0.5, 13, "#1a1c2e"), (h, 0.72, 8, "#e5383b")):
            a = v * 2 * math.pi
            line(c, [(x, y), (x + r * ln * S(a), y - r * ln * math.cos(a))], cc, w)
    return f


def countdown(m0, m1, x=1620, y=190):
    """Minutes and seconds left until sunrise."""
    def f(c, t, p):
        s = max(0, int(m0 * 60 + (m1 - m0) * 60 * p))
        rect(c, x - 190, y - 100, 380, 168, "#0b0d18", 0.72, 24)
        text(c, f"{s // 60}:{s % 60:02d}", x, y + 6, 104, "#ff6b5e" if s < 240 else "#ffd166")
        text(c, "TO SUNRISE", x, y + 48, 32, "#ffffff", shadow=False)
    return f


def cctv(hour, blink=True):
    """Security-camera frame around the shot."""
    def f(c, t, p):
        for y in range(0, H, 6):
            line(c, [(0, y), (W, y)], "#000000", 1.6, 0.13)
        if (t % 1.2) < 0.7:
            circ(c, 96, 92, 17, "#ff3b3b")
        c.drawString("REC", 128, 110, _font(48), paint("#ffffff"))
        f_ = _font(48)
        c.drawString(hour, W - 90 - f_.measureText(hour), 110, f_, paint("#ffffff"))
        for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            x, y = (50 if sx > 0 else W - 50), (46 if sy > 0 else H - 46)
            line(c, [(x + 90 * sx, y), (x, y), (x, y + 90 * sy)], "#ffffff", 6, 0.8)
    return f


def bike(x, to=None, who=("you",), y=G + 20, h=330, face="scared", wob=0.0, lamp=True, v=1.0, grey=0.0):
    def f(c, t, p):
        xx = x if to is None else x + (to - x) * p
        c.save()
        c.translate(xx, y + 4 * abs(S(t * 9)) * v)
        c.rotate(wob * S(t * 7))
        for wx in (-92, 92):
            circ(c, wx, -56, 54, "#c9d2ea", stroke=9)
            for i in range(6):
                a = t * 11 * v + i * math.pi / 3
                line(c, [(wx, -56), (wx + 50 * math.cos(a), -56 + 50 * S(a))], "#c9d2ea", 3, 0.7)
        for a_, b_ in (((-92, -56), (-24, -128)), ((-24, -128), (70, -132)), ((70, -132), (92, -56)), ((-92, -56), (0, -56)), ((0, -56), (70, -132)), ((0, -56), (-34, -150))):
            line(c, [a_, b_], "#4fb0a5", 10)
        line(c, [(70, -132), (62, -176), (92, -186)], "#39405a", 9)
        line(c, [(-56, -154), (-14, -154)], "#2a2f48", 14)
        if lamp:
            poly(c, [(100, -160), (620, -250), (620, 30)], "#fff0b0", 0.22, 10)
            circ(c, 100, -160, 13, "#fff6cf")
        q = t * 11 * v
        pose = lambda o: dict(lean=30, tl=62 + 20 * S(q + o), tr=62 - 20 * S(q + o), kl=80 + 18 * math.cos(q + o), kr=80 - 18 * math.cos(q + o),  # noqa: E731
                              al=62, ar=58, bl=14, br=18, lift=0)
        if len(who) > 1:
            body(c, who[1], -86, -62, h * 0.95, pose(1.5) | dict(lean=16, al=70, ar=74, bl=0, br=0), face, t + 1, p)
        body(c, who[0], -30, -66, h, pose(0), face, t, p, grey=grey)
        c.restore()
    return f


def earth(cx=960, cy=560, r=360, a0=0.0, a1=1.2, zz=False):
    def f(c, t, p):
        circ(c, cx, cy, r + 40, "#7fc4ff", 0.35, 50)
        c.save()
        clip = skia.Path()
        clip.addCircle(cx, cy, r)
        c.clipPath(clip, skia.ClipOp.kIntersect, True)
        circ(c, cx, cy, r, "#2f7fc0")
        off = (a0 + (a1 - a0) * p) * r
        for k in range(3):
            ox = cx - off + (k - 0.5) * r * 2.1
            curve(c, [(ox - 170, cy - 250), (ox + 60, cy - 290), (ox + 130, cy - 120), (ox + 10, cy - 20), (ox + 80, cy + 150), (ox - 10, cy + 290), (ox - 90, cy + 90), (ox - 190, cy - 60)], "#6fb06a")
            curve(c, [(ox + 260, cy - 180), (ox + 430, cy - 220), (ox + 470, cy - 40), (ox + 380, cy + 170), (ox + 290, cy + 20)], "#86bb6a")
        oval(c, cx - r * 0.95, cy, r * 1.05, r * 1.35, "#040817", 0.78, 34)
        rng = random.Random(3)
        for _ in range(60):
            circ(c, cx - r * rng.uniform(0.15, 0.95), cy + r * rng.uniform(-0.8, 0.8), rng.uniform(2, 4), "#ffd98a", 0.9)
        c.restore()
        if zz:
            for k in range(6):
                a = (t * 0.35 + k / 6) % 1
                text(c, "Z", cx + 260 + 60 * k * 0.6 + 30 * S(a * 6 + k), cy - 160 - a * 260, 60 + 40 * a, "#ffffff", 1 - a, shadow=False)
    return f


def car(x, to=None, col="#d0607a", y=G + 96, lamp=True, tilt=0.0, asleep=None):
    def f(c, t, p):
        xx = x if to is None else x + (to - x) * ease(p)
        c.save()
        c.translate(xx, y)
        c.rotate(tilt)
        if lamp:
            poly(c, [(190, -74), (640, -130), (640, 30), (190, -44)], "#fff0b0", 0.25, 12)
        curve(c, [(-206, -20), (-210, -96), (-120, -104), (-70, -176), (70, -176), (118, -104), (204, -88), (208, -20)], col)
        rect(c, -200, -52, 402, 36, lerp(col, "#000000", 0.18), r=14)
        poly(c, [(-92, -108), (-58, -160), (-6, -160), (-6, -108)], "#bfe3f2")
        poly(c, [(8, -108), (8, -160), (58, -160), (90, -108)], "#bfe3f2")
        if asleep:
            circ(c, 38, -124, 22, WHO[asleep]["col"])
            _face(c, 38, -122, 22, "sleep", 1, t, False, 0)
        circ(c, 196, -66, 11, "#fff0b0")
        for wx in (-116, 116):
            circ(c, wx, -14, 40, "#20222e")
            circ(c, wx, -14, 17, "#9aa2b8")
        c.restore()
    return f


def flowers(n=26, droop=0.0, y0=G - 10, seed=4, grey=(0.0, 0.0)):
    rng = random.Random(seed)
    q = [(rng.uniform(40, W - 40), y0 + rng.uniform(-10, 120), rng.uniform(70, 130), rng.choice(("#f3c6e0", "#fff0b8", "#c9b8ff"))) for _ in range(n)]
    q.sort(key=lambda z: z[1])

    def f(c, t, p):
        gk = grey[0] + (grey[1] - grey[0]) * p
        for i, (x, y, h, col) in enumerate(q):
            col = lerp(col, "#8f94a6", gk)
            dr = droop * ease(p * 1.4)
            hx, hy = x + 6 * S(t + i) + 34 * dr, y - h * (1 - 0.35 * dr)
            curve(c, [(x, y), (x + 2, y - h * 0.6), (hx, hy)], lerp("#5c9a62", "#4a5060", gk), 6)
            for k in range(5):
                a = k * 1.2566 + i
                circ(c, hx + 13 * math.cos(a), hy + 13 * S(a), 10, lerp(col, "#8a7a70", dr * 0.7))
            circ(c, hx, hy, 8, lerp("#f0a33c", "#6d7183", gk))
    return f


def panels(y=G - 20):
    def f(c, t, p):
        for k in range(6):
            x = 130 + k * 300
            line(c, [(x + 90, y - 60), (x + 90, y + 20)], "#6b7288", 12)
            poly(c, [(x, y - 40), (x + 60, y - 170), (x + 250, y - 170), (x + 190, y - 40)], "#24407c")
            for i in range(1, 4):
                line(c, [(x + 47 * i, y - 40), (x + 60 + 47 * i, y - 170)], "#8fb3e8", 3)
            line(c, [(x + 30, y - 105), (x + 220, y - 105)], "#8fb3e8", 3)
            g = (t * 0.5 + k * 0.13) % 1.6
            if g < 1:
                poly(c, [(x + 190 * g, y - 40), (x + 60 + 190 * g, y - 170), (x + 90 + 190 * g, y - 170), (x + 30 + 190 * g, y - 40)], "#ffffff", 0.35)
    return f


def tv(x=960, y=600, w=760, h=430, inner=None):
    """A screen that shows another element, clipped."""
    def f(c, t, p):
        circ(c, x, y, w * 0.62, "#9fc4ff", 0.22, 90)
        rect(c, x - w / 2 - 18, y - h / 2 - 18, w + 36, h + 36, "#15182a", r=22)
        c.save()
        c.clipRect(skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h))
        c.translate(x - w / 2, y - h / 2)
        c.scale(w / W, h / H)
        inner(c, t, p)
        c.restore()
        line(c, [(x, y + h / 2 + 18), (x, y + h / 2 + 70)], "#15182a", 22)
        line(c, [(x - 110, y + h / 2 + 72), (x + 110, y + h / 2 + 72)], "#15182a", 16)
    return f


def scene_inner(name, tod, *els):
    def f(c, t, p):
        for k in (0, 1):
            c.drawImage(layer(name, tod, k), -M, -M)
        for e in els:
            e(c, t, p)
    return f


def pawprints(show=0.2, step=0.03, cx=1350):
    """Bear tracks: in through the door, once around the sleeper, and out again. A negative ``show`` has them all down."""
    path = [(1700, G + 40), (1650, G + 74)] + [(cx + 330 * math.cos(a), G + 74 + 74 * S(a)) for a in [0.45 + k * 0.42 for k in range(15)]] + [(1660, G + 20), (1725, G + 8)]

    def f(c, t, p):
        for i in range(len(path) - 1):
            if show >= 0 and p <= show + i * step:
                break
            (x, y), (x2, y2) = path[i], path[i + 1]
            c.save()
            c.translate(x, y)
            c.scale(1, 0.72)  # the floor is seen at an angle
            c.rotate(math.degrees(math.atan2((y2 - y) / 0.72, x2 - x)))
            c.translate(0, 13 if i % 2 else -13)
            oval(c, 0, 0, 15, 19, "#2e1b16", 0.9)
            for k in range(5):
                a = (k - 2) * 0.48
                circ(c, 27 * math.cos(a), 29 * S(a), 5.2, "#2e1b16", 0.9)
            c.restore()
    return f


def rays(x=960, y=700, a=0.10):
    def f(c, t, p):
        for k in range(14):
            q = k * math.pi / 7 + t * 0.05
            poly(c, [(x, y), (x + 1900 * math.cos(q), y + 1900 * S(q)), (x + 1900 * math.cos(q + 0.16), y + 1900 * S(q + 0.16))], "#fff3c4", a)
    return f
