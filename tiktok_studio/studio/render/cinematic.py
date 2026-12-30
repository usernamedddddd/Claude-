"""Cinematic style: dark, minimal 2D storytelling ("what would you do?" shorts).

The look: simple figures with round black heads and white eyes, moody navy sets
(a room with a clock, a door and a wall screen; a sunset skyline; a lit house),
and full-screen inserts that carry the story: a big clock, a phone message,
a balance counter, a stat card ("5 MINUTES inside / 5 YEARS outside"), a face
close-up. Captions are uppercase, a few words at a time, the spoken word in gold.

Inserts take their text from ``on_screen_text`` split on "|":
  title    "ONE MINUTE|ONE MILLION DOLLARS"        line, gold line
  stat     "5 MINUTES|INSIDE|5 YEARS|OUTSIDE"      big, small[, big, small]
  counter  "BALANCE|$3,000,000|03:00"              label, value[, sub]
  clock    "06:00"                                 time under the clock
  phone    "MOM|Where have you been?"              sender, message
  closeup  (no text)                               the speaker's face, huge
Static parts are drawn at 2x and cached; per-frame work is small.
"""
from __future__ import annotations

import json
import math
import re
import random
import zlib
from functools import lru_cache

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from ..models import CharacterSpec
from . import characters as ch
from . import sets as bible
from .effects import draw_particles
from .canvas import H, W, clamp, ease_out_cubic, font, hex_rgb, mix, spring, wrap

SS = 2
INK = (12, 13, 18)
WHITE = (244, 241, 234)
GOLD = (242, 193, 78)
RED = (255, 90, 95)
LAVENDER = (201, 207, 248)
FLOOR_Y = 1250  # where feet stand in the room set; outdoor sets use GROUND_Y
GROUND_Y = 1330
FIG_H = 500     # figure height in design px
CAPTION_Y = 1380  # caption baseline band: inside the TikTok safe area, below standing faces
INDOOR = {"room", "creepy", "bedroom", "office"} | (set(bible.KINDS) - {"parking_lot"})
SHOT_SCALE = {"establishing": 0.6, "wide": 0.8, "close": 3.0}
SETS = {  # script environment → set
    "room": "room", "lab": "office", "office": "office", "bedroom": "bedroom", "abstract": "void",
    "space": "space", "creepy": "creepy", "street": "street", "night": "street",
    "city": "skyline", "desert": "skyline", "mountain": "skyline",
    "history": "house", "castle": "house",
    "nature": "outdoor", "forest": "outdoor", "snow": "outdoor", "ocean": "outdoor",
}
INSERTS = {"title", "stat", "counter", "clock", "phone", "closeup", "fact_card", "quote", "list_item", "outro"}


def _grad(w, h, stops):
    """Vertical gradient through (position 0..1, rgb) stops."""
    y = np.linspace(0, 1, h, dtype=np.float32)
    ps = [p for p, _ in stops]
    cols = np.stack([np.interp(y, ps, [c[i] for _, c in stops]) for i in range(3)], -1)
    return Image.fromarray(np.repeat(cols[:, None, :].astype(np.uint8), w, axis=1), "RGB")


def _glow(img, cx, cy, rx, ry, col, alpha):
    """Soft radial light (blurred ellipse) composited onto an RGB image."""
    w, h = img.size
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=int(255 * alpha))
    m = m.filter(ImageFilter.GaussianBlur(max(2, rx * 0.35)))
    img.paste(Image.new("RGB", (w, h), col), (0, 0), m)


# ---- sets -------------------------------------------------------------------
GRADES = [None, (90, 140, 255), (255, 170, 90), (80, 220, 200), (190, 110, 255), (255, 110, 140), (140, 230, 120)]


@lru_cache(maxsize=12)
def set_image(kind: str, seed: int, scale: float, grade: int = 0, spec_json: str = "") -> Image.Image:
    """The set for one scene, colour-graded per video so no two videos share a look.

    ``spec_json`` is a story-bible set (palette, time of day, props); empty for old scripts."""
    spec = json.loads(spec_json) if spec_json else {}
    img = _set_base(kind, seed, scale, spec)
    tint = GRADES[grade % len(GRADES)]
    return Image.blend(img, Image.new("RGB", img.size, tint), 0.10) if tint else img


@lru_cache(maxsize=6)
def blurred_set(kind: str, seed: int, scale: float, grade: int, spec_json: str, radius: int) -> Image.Image:
    """Shallow depth of field for close and over-the-shoulder shots."""
    return set_image(kind, seed, scale, grade, spec_json).filter(ImageFilter.GaussianBlur(radius))


def resolve_set(r, sc) -> tuple[str, dict]:
    """Scene → (set kind, bible spec). A missing or unknown set id falls back to the scene's environment."""
    sid = sc.data.get("set") or ""
    spec = (r.plan.extra.get("sets") or {}).get(sid)
    if spec:
        return spec.get("kind") or "apartment", spec
    return SETS.get(sc.data.get("environment", "room"), "room"), {}


def _set_base(kind: str, seed: int, scale: float, spec: dict | None = None) -> Image.Image:
    k = scale * SS
    w, h = int(W * k), int(H * k)
    P = lambda *v: [x * k for x in v]  # noqa: E731
    rnd = random.Random(seed)
    if kind in bible.KINDS:
        img = bible.draw_set(kind, w, h, k, spec or {}, rnd)
    elif kind == "room":
        img = _grad(w, h, [(0, (20, 25, 42)), (FLOOR_Y / H, (31, 38, 64)), (FLOOR_Y / H + 0.001, (19, 24, 41)), (1, (11, 14, 24))])
        _glow(img, 540 * k, 760 * k, 520 * k, 560 * k, (44, 54, 90), 0.55)
        _glow(img, 540 * k, 1265 * k, 420 * k, 70 * k, (40, 49, 82), 0.6)
        d = ImageDraw.Draw(img)
        d.line(P(0, FLOOR_Y, W, FLOOR_Y), fill=(42, 51, 82), width=int(3 * k))
        d.rounded_rectangle(P(96, 296, 474, 564), radius=14 * k, fill=(10, 13, 22), outline=(36, 43, 66), width=int(3 * k))
        d.rectangle(P(690, 560, 880, FLOOR_Y), fill=(14, 18, 29), outline=(30, 36, 56), width=int(4 * k))
        d.ellipse(P(842, 912, 858, 928), fill=(70, 80, 115))
        d.line(P(872, 572, 872, FLOOR_Y - 8), fill=(120, 116, 104), width=int(3 * k))  # light under/around the door
        for a, b in (((238, 1062), (346, 1062)), ((244, 880), (244, 1250)), ((340, 1062), (340, 1250)), ((244, 1062), (244, 1250))):
            d.line(P(*a, *b), fill=(26, 30, 44), width=int(12 * k))
    elif kind == "skyline":
        img = _grad(w, h, [(0, (38, 26, 58)), (0.42, (120, 62, 78)), (GROUND_Y / H, (240, 160, 92)), (GROUND_Y / H + 0.001, (30, 22, 32)), (1, (14, 11, 18))])
        _glow(img, 700 * k, 1060 * k, 230 * k, 230 * k, (255, 200, 130), 0.75)
        d = ImageDraw.Draw(img)
        d.ellipse(P(610, 970, 790, 1150), fill=(255, 214, 150))
        x = -20
        while x < W + 20:
            bw, bh = rnd.uniform(60, 140), rnd.uniform(260, 760)
            col = mix((26, 19, 32), (46, 32, 48), rnd.random())
            d.rectangle(P(x, GROUND_Y - bh, x + bw, GROUND_Y), fill=col)
            for wy in range(int(GROUND_Y - bh + 24), GROUND_Y - 30, 34):
                for wx in range(int(x + 12), int(x + bw - 14), 26):
                    if rnd.random() < 0.38:
                        d.rectangle(P(wx, wy, wx + 10, wy + 14), fill=(255, 205, 120) if rnd.random() < 0.8 else (255, 236, 190))
            x += bw + rnd.uniform(0, 18)
        d.line(P(0, GROUND_Y + 140, W, GROUND_Y + 140), fill=(48, 36, 46), width=int(4 * k))
    elif kind == "house":
        img = _grad(w, h, [(0, (36, 26, 30)), (0.18, (96, 66, 52)), (GROUND_Y / H, (112, 78, 60)), (GROUND_Y / H + 0.001, (34, 24, 22)), (1, (18, 13, 12))])
        d = ImageDraw.Draw(img)
        d.rectangle(P(0, 280, W, 320), fill=(70, 48, 40))
        for bx in (80, 760):
            d.rectangle(P(bx, 470, bx + 240, 760), fill=(255, 226, 160))
            d.line(P(bx + 120, 470, bx + 120, 760), fill=(110, 76, 58), width=int(8 * k))
        d.rectangle(P(80, 900, 320, 1190), fill=(255, 226, 160))
        d.rectangle(P(500, 860, 700, GROUND_Y), fill=(255, 232, 175))  # open, lit doorway
        d.rectangle(P(488, 848, 712, 860), fill=(70, 48, 40))
        _glow(img, 600 * k, GROUND_Y * k, 260 * k, 60 * k, (255, 220, 150), 0.35)
    elif kind == "outdoor":
        img = _grad(w, h, [(0, (30, 40, 74)), (0.5, (110, 98, 128)), (GROUND_Y / H, (232, 164, 106)), (GROUND_Y / H + 0.001, (24, 32, 36)), (1, (12, 16, 20))])
        d = ImageDraw.Draw(img)
        for i, (base, col) in enumerate(((1120, (44, 52, 74)), (1220, (30, 38, 52)), (GROUND_Y, (22, 28, 36)))):
            pts = [(0, GROUND_Y + 1)]
            for xx in range(0, W + 60, 60):
                pts.append((xx, base - 90 * math.sin(xx / (180 + 70 * i) + seed % 7 + i) - 40 * rnd.random()))
            pts.append((W, GROUND_Y + 1))
            d.polygon([(x * k, y * k) for x, y in pts], fill=col)
    elif kind == "creepy":  # long dark hallway, one bulb, doors receding, a red exit glow at the end
        img = _grad(w, h, [(0, (8, 8, 12)), (FLOOR_Y / H, (20, 18, 24)), (FLOOR_Y / H + 0.001, (12, 11, 14)), (1, (4, 4, 6))])
        d = ImageDraw.Draw(img)
        vx, vy = 540, 820  # vanishing point
        for xe in (0, W):
            d.line(P(xe, 0, vx, vy), fill=(26, 24, 30), width=int(3 * k))
            d.line(P(xe, H, vx, vy), fill=(26, 24, 30), width=int(3 * k))
        for i in range(5):  # doors on both walls, shrinking toward the end
            f = 0.82 ** i
            for sgn in (-1, 1):
                x0 = vx + sgn * 470 * f
                x1 = vx + sgn * 330 * f
                d.polygon(P(x0, vy - 200 * f - 140 * f, x1, vy - 200 * f - 98 * f, x1, vy + 430 * f * 0.69, x0, vy + 430 * f), fill=(16, 15, 20))
        d.rectangle(P(vx - 40, vy - 60, vx + 40, vy + 70), fill=(60, 10, 14))
        _glow(img, vx * k, vy * k, 120 * k, 140 * k, (180, 20, 30), 0.35)
        _glow(img, 540 * k, 260 * k, 260 * k, 200 * k, (230, 220, 180), 0.25)
        d.line(P(540, 0, 540, 220), fill=(30, 28, 32), width=int(3 * k))
        d.ellipse(P(526, 214, 554, 246), fill=(255, 240, 200))
    elif kind == "street":  # night street: buildings both sides, lamps, wet road
        img = _grad(w, h, [(0, (10, 12, 26)), (0.5, (26, 24, 52)), (GROUND_Y / H, (40, 34, 66)), (GROUND_Y / H + 0.001, (18, 18, 26)), (1, (8, 8, 14))])
        d = ImageDraw.Draw(img)
        for side in (-1, 1):
            x = 540 + side * 260
            while 0 <= x <= W:
                bw, bh = rnd.uniform(120, 200), rnd.uniform(500, 1000)
                x0, x1 = (x, x + bw) if side > 0 else (x - bw, x)
                d.rectangle(P(x0, GROUND_Y - bh, x1, GROUND_Y), fill=mix((22, 20, 36), (34, 30, 52), rnd.random()))
                for wy in range(int(GROUND_Y - bh + 30), GROUND_Y - 40, 46):
                    for wx in range(int(x0 + 16), int(x1 - 20), 34):
                        if rnd.random() < 0.3:
                            d.rectangle(P(wx, wy, wx + 14, wy + 20), fill=(255, 196, 110))
                x += side * (bw + 8)
        d.rectangle(P(0, GROUND_Y, W, H), fill=(20, 20, 28))
        d.polygon(P(330, GROUND_Y, 750, GROUND_Y, 1080, H, 0, H), fill=(30, 30, 40))
        for i in range(6):
            y0 = GROUND_Y + 40 + i * i * 22
            d.rectangle(P(532, y0, 548, y0 + 12 + i * 8), fill=(200, 190, 140))
        for lx in (230, 850):
            d.line(P(lx, GROUND_Y + 40, lx, GROUND_Y - 520), fill=(40, 40, 52), width=int(10 * k))
            _glow(img, lx * k, (GROUND_Y - 520) * k, 150 * k, 150 * k, (255, 210, 140), 0.45)
            ImageDraw.Draw(img).ellipse(P(lx - 18, GROUND_Y - 538, lx + 18, GROUND_Y - 502), fill=(255, 228, 170))
            _glow(img, lx * k, (GROUND_Y + 60) * k, 160 * k, 50 * k, (255, 210, 140), 0.3)
    elif kind == "bedroom":  # dark bedroom: bed, window with moon, warm lamp
        img = _grad(w, h, [(0, (18, 20, 38)), (FLOOR_Y / H, (30, 32, 58)), (FLOOR_Y / H + 0.001, (22, 20, 34)), (1, (12, 11, 20))])
        d = ImageDraw.Draw(img)
        d.rectangle(P(620, 300, 960, 700), fill=(16, 26, 58), outline=(46, 52, 84), width=int(10 * k))
        d.line(P(790, 300, 790, 700), fill=(46, 52, 84), width=int(8 * k))
        d.ellipse(P(840, 360, 910, 430), fill=(236, 232, 210))
        _glow(img, 875 * k, 395 * k, 90 * k, 90 * k, (200, 210, 255), 0.3)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle(P(60, 1000, 560, 1160), radius=20 * k, fill=(60, 52, 92))
        d.rounded_rectangle(P(60, 960, 200, 1020), radius=20 * k, fill=(210, 206, 226))
        d.rectangle(P(40, 860, 70, FLOOR_Y), fill=(44, 34, 40))
        d.rectangle(P(160, 1160, 180, FLOOR_Y), fill=(44, 34, 40))
        d.rectangle(P(460, 1160, 480, FLOOR_Y), fill=(44, 34, 40))
        d.polygon(P(640, 900, 720, 900, 700, 960, 660, 960), fill=(255, 214, 140))
        d.line(P(680, 960, 680, 1100), fill=(40, 34, 40), width=int(8 * k))
        _glow(img, 680 * k, 940 * k, 200 * k, 160 * k, (255, 200, 120), 0.35)
    elif kind == "office":  # late-night office: desk, glowing monitors, blinds
        img = _grad(w, h, [(0, (20, 24, 34)), (FLOOR_Y / H, (34, 40, 56)), (FLOOR_Y / H + 0.001, (24, 26, 34)), (1, (12, 13, 18))])
        d = ImageDraw.Draw(img)
        d.rectangle(P(120, 260, 960, 640), fill=(30, 46, 76))
        for y in range(270, 640, 22):
            d.line(P(120, y, 960, y), fill=(22, 30, 48), width=int(8 * k))
        d.rectangle(P(560, 980, 1040, 1010), fill=(70, 56, 48))
        d.rectangle(P(590, 1010, 610, FLOOR_Y), fill=(50, 40, 36))
        d.rectangle(P(990, 1010, 1010, FLOOR_Y), fill=(50, 40, 36))
        for mx in (640, 820):
            d.rounded_rectangle(P(mx, 800, mx + 160, 950), radius=10 * k, fill=(14, 16, 22))
            d.rectangle(P(mx + 70, 950, mx + 90, 980), fill=(30, 30, 36))
        _glow(img, 800 * k, 900 * k, 300 * k, 200 * k, (90, 170, 255), 0.25)
    elif kind == "space":  # deep space: stars, a ringed planet, a moon
        img = _grad(w, h, [(0, (4, 5, 16)), (1, (12, 10, 30))])
        _glow(img, 300 * k, 700 * k, 500 * k, 300 * k, (70, 40, 110), 0.35)
        d = ImageDraw.Draw(img)
        for _ in range(260):
            x, y, r_ = rnd.uniform(0, W), rnd.uniform(0, H), rnd.choice((1, 1, 1.5, 2.2))
            d.ellipse(P(x - r_, y - r_, x + r_, y + r_), fill=mix((255, 255, 255), (150, 160, 220), rnd.random()))
        d.ellipse(P(560, 420, 900, 760), fill=(214, 140, 90))
        d.chord(P(560, 420, 900, 760), 120, 300, fill=(170, 100, 70))
        d.arc(P(470, 540, 990, 640), 160, 380, fill=(240, 210, 170), width=int(10 * k))
        d.ellipse(P(-200, 1380, 1280, 2600), fill=(70, 72, 86))
        for cx, cy, cr in ((300, 1500, 60), (700, 1560, 40), (520, 1700, 80)):
            d.ellipse(P(cx - cr, cy - cr * 0.5, cx + cr, cy + cr * 0.5), fill=(56, 58, 70))
    else:  # void
        img = _grad(w, h, [(0, (12, 15, 26)), (1, (8, 10, 18))])
        _glow(img, 540 * k, 900 * k, 560 * k, 760 * k, (26, 32, 56), 0.7)
    if spec:
        img = bible.dress_set(img, kind, k, spec)
    return img.resize((int(W * scale), int(H * scale)), Image.LANCZOS)


# ---- figures ----------------------------------------------------------------
def draw_face(d, cx, cy, r, expr, mouth, blink, look):
    u = r / 62
    lx = look * 4 * u
    for sgn in (-1, 1):
        ex, ey = cx + sgn * 24 * u + lx, cy - 8 * u
        if blink:
            d.line((ex - 11 * u, ey, ex + 11 * u, ey), fill=WHITE, width=max(1, int(4 * u)))
        elif expr in ("happy", "excited") and mouth == 0:
            d.arc((ex - 11 * u, ey - 9 * u, ex + 11 * u, ey + 11 * u), 200, 340, fill=WHITE, width=max(1, int(4 * u)))
        else:
            er = (17 if expr == "surprised" else 12) * u
            d.ellipse((ex - er, ey - er, ex + er, ey + er), fill=WHITE)
            pr = 5.5 * u
            d.ellipse((ex - pr + lx * 0.5, ey - pr, ex + pr + lx * 0.5, ey + pr), fill=INK)
            if expr == "smug":  # heavy lids
                d.rectangle((ex - er - 1, ey - er - 1, ex + er + 1, ey - er * 0.15), fill=INK)
        if expr in ("sad", "angry", "thinking", "surprised"):
            inner, outer = {"sad": (-7, 4), "angry": (6, -6), "thinking": (-8, 2), "surprised": (-8, -8)}[expr]
            if expr == "thinking" and sgn < 0:
                inner, outer = 0, 0
            by = ey - 22 * u
            d.line((ex - sgn * 4 * u, by + inner * u, ex + sgn * 16 * u, by + outer * u), fill=WHITE, width=max(1, int(4 * u)))
    my = cy + 26 * u
    if mouth:
        mh = (5 + mouth * 5) * u
        d.ellipse((cx - 10 * u + lx, my - mh / 2, cx + 10 * u + lx, my + mh / 2), fill=WHITE)
    elif expr == "surprised":
        d.ellipse((cx - 7 * u, my - 8 * u, cx + 7 * u, my + 8 * u), outline=WHITE, width=max(1, int(4 * u)))
    elif expr in ("happy", "excited", "smug"):
        d.arc((cx - 14 * u + lx, my - 14 * u, cx + 14 * u + lx, my + 6 * u), 20, 160, fill=WHITE, width=max(1, int(4 * u)))
    elif expr == "sad":
        d.arc((cx - 12 * u, my - 2 * u, cx + 12 * u, my + 16 * u), 200, 340, fill=WHITE, width=max(1, int(4 * u)))
    else:
        d.line((cx - 9 * u + lx, my, cx + 9 * u + lx, my), fill=WHITE, width=max(1, int(4 * u)))


def _is_femme(spec: CharacterSpec) -> bool:
    return spec.hair_style in ("long", "bun") or spec.accessory == "bow"


@lru_cache(maxsize=512)
def _figure(spec_json: str, expr: str, mouth: int, blink: bool, arms: tuple, look: int, height: int,
            rim: tuple | None = None) -> Image.Image:
    spec = CharacterSpec.model_validate_json(spec_json)
    k = height / 740 * SS
    img = Image.new("RGBA", (int(300 * k), int(760 * k)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    P = lambda *v: [x * k for x in v]  # noqa: E731
    shirt = hex_rgb(spec.outfit)
    ot = spec.outfit_type
    dark = mix(shirt, (0, 0, 0), 0.4)
    legs = {"suit": dark, "uniform": dark}.get(ot, (29, 32, 48))
    femme = _is_femme(spec) or ot == "dress"
    hip = 470 if femme else 400
    for x0, x1 in ((134, 128), (166, 172)):
        d.line(P(x0, hip - 10, x1, 718), fill=legs, width=int(22 * k))
        d.ellipse(P(x1 - 18, 706, x1 + 18, 732), fill=INK)
    if femme:
        d.polygon(P(114, 180, 186, 180, 214, 470, 86, 470), fill=shirt)
    else:
        d.rounded_rectangle(P(112, 180, 188, 410), radius=26 * k, fill=shirt)
    _outfit_details(d, P, k, ot, shirt, dark, hex_rgb(spec.accent))
    for (sx, sy), ang in zip(((116, 202), (184, 202)), arms):
        a = math.radians(ang)
        ex, ey = sx + math.cos(a) * 185, sy + math.sin(a) * 185
        d.line(P(sx, sy, ex, ey), fill=shirt, width=int(18 * k))
        d.ellipse(P(ex - 13, ey - 13, ex + 13, ey + 13), fill=INK)
    hs = spec.hair_style
    if ot == "hoodie":  # hood behind the head
        d.ellipse(P(80, 44, 220, 196), fill=dark)
    if hs == "bun":
        d.ellipse(P(176, 28, 230, 82), fill=INK)
    elif hs == "long":  # hair falling to the shoulders, behind the head
        d.rounded_rectangle(P(80, 70, 220, 240), radius=50 * k, fill=INK)
    d.ellipse(P(88, 48, 212, 172), fill=INK)
    if hs == "spiky":
        for x in range(96, 206, 22):
            d.polygon(P(x, 70, x + 11, 30, x + 22, 70), fill=INK)
    elif hs == "curly":
        for x in range(92, 212, 24):
            d.ellipse(P(x, 34, x + 30, 64), fill=INK)
    if spec.accessory == "cap" or (ot == "uniform" and spec.accessory == "none"):
        cap = hex_rgb(spec.accent) if spec.accessory == "cap" else dark
        d.chord(P(86, 38, 214, 130), 180, 360, fill=cap)
        d.rounded_rectangle(P(150, 76, 246, 92), radius=8 * k, fill=cap)
    elif spec.accessory == "headphones":
        d.arc(P(80, 30, 220, 150), 180, 360, fill=(60, 64, 80), width=int(12 * k))
        for x in (78, 206):
            d.rounded_rectangle(P(x, 96, x + 18, 136), radius=8 * k, fill=hex_rgb(spec.accent))
    elif spec.accessory == "bow":
        d.polygon(P(180, 50, 214, 32, 214, 68), fill=hex_rgb(spec.accent))
        d.polygon(P(180, 50, 146, 32, 146, 68), fill=hex_rgb(spec.accent))
    draw_face(d, 150 * k, 110 * k, 62 * k, expr, mouth, blink, look)
    if spec.accessory == "glasses":
        for sgn in (-1, 1):
            cx = 150 + sgn * 24 + look * 4
            d.ellipse(P(cx - 19, 83, cx + 19, 121), outline=WHITE, width=max(1, int(3 * k)))
        d.line(P(145 + look * 4, 100, 155 + look * 4, 100), fill=WHITE, width=max(1, int(3 * k)))
    if rim:  # key light from the left: a thin coloured edge along the figure's lit side
        a = img.getchannel("A")
        edge = ImageChops.subtract(a, ImageChops.offset(a, max(1, int(6 * k)), max(1, int(3 * k))))
        img.paste(Image.new("RGBA", img.size, (*rim, 255)), (0, 0), edge.point(lambda v: int(v * 0.85)))
    return img.resize((int(300 * k / SS), int(760 * k / SS)), Image.LANCZOS)


def _outfit_details(d, P, k, ot, shirt, dark, accent):
    """What makes a hoodie, suit, uniform or jacket read as one at a glance."""
    if ot == "suit":
        d.polygon(P(136, 182, 164, 182, 150, 246), fill=(236, 234, 228))
        d.polygon(P(146, 192, 154, 192, 158, 300, 150, 318, 142, 300), fill=accent)
        d.line(P(124, 186, 146, 270), fill=dark, width=int(5 * k))
        d.line(P(176, 186, 154, 270), fill=dark, width=int(5 * k))
    elif ot == "hoodie":
        d.rounded_rectangle(P(122, 318, 178, 372), radius=10 * k, fill=dark)
        for x0, x1 in ((140, 138), (160, 162)):
            d.line(P(x0, 188, x1, 252), fill=(236, 234, 228), width=max(1, int(3 * k)))
    elif ot == "uniform":
        d.ellipse(P(160, 222, 178, 240), fill=accent)
        d.rectangle(P(112, 390, 188, 404), fill=(20, 20, 26))
        d.line(P(150, 186, 150, 390), fill=dark, width=max(1, int(3 * k)))
    elif ot == "jacket":
        d.rectangle(P(140, 184, 160, 408), fill=accent)
        d.line(P(140, 184, 132, 300), fill=dark, width=int(5 * k))
        d.line(P(160, 184, 168, 300), fill=dark, width=int(5 * k))
    elif ot == "dress":
        d.line(P(118, 300, 182, 300), fill=accent, width=int(6 * k))


def figure(spec, expr, mouth, blink, arms, look, height_px, rim=None):
    return _figure(spec.model_dump_json(), expr, mouth, blink, tuple(arms), look, int(height_px), rim)


@lru_cache(maxsize=64)
def _clock_face(size: int) -> Image.Image:
    k = SS
    s = size * k
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((0, 0, s - 1, s - 1), fill=(136, 144, 192))
    d.ellipse((s * 0.04, s * 0.04, s * 0.96, s * 0.96), fill=LAVENDER)
    for i in range(12):
        a = math.radians(i * 30)
        r0, r1 = s * (0.36 if i % 3 else 0.32), s * 0.43
        d.line((s / 2 + math.cos(a) * r0, s / 2 + math.sin(a) * r0, s / 2 + math.cos(a) * r1, s / 2 + math.sin(a) * r1),
               fill=INK, width=max(1, int(s * (0.018 if i % 3 else 0.028))))
    return img


def clock(size: int, minute_deg: float, hour_deg: float) -> Image.Image:
    face = _clock_face(size).copy()
    s = face.width
    d = ImageDraw.Draw(face)
    for deg, ln, wd, col in ((hour_deg, 0.25, 0.035, INK), (minute_deg, 0.38, 0.022, INK), (minute_deg * 12, 0.4, 0.01, (220, 60, 60))):
        a = math.radians(deg - 90)
        d.line((s / 2, s / 2, s / 2 + math.cos(a) * s * ln, s / 2 + math.sin(a) * s * ln), fill=col, width=max(1, int(s * wd)))
    d.ellipse((s * 0.47, s * 0.47, s * 0.53, s * 0.53), fill=INK)
    return face.resize((size, size), Image.LANCZOS)


# ---- frame ------------------------------------------------------------------
def _parts(sc):
    return [p.strip() for p in str(sc.data.get("on_screen_text") or "").split("|")]


def _text(d, xy, text, size, fill, anchor="mm", weight="Inter-Black", s=1.0):
    d.text((xy[0] * s, xy[1] * s), text, font=font(weight, int(size * s)), fill=fill, anchor=anchor)


def _fit(text, size, max_w, weight="Inter-Black", s=1.0):
    f = font(weight, int(size * s))
    while f.getlength(text) > max_w * s and size > 18:
        size -= 4
        f = font(weight, int(size * s))
    return size


def frame(r, sc, t, lt, u) -> Image.Image:
    """One frame in the cinematic style. ``r`` is the compositor's Renderer."""
    s = r.s
    layout = sc.data.get("layout", "character")
    kind, spec = resolve_set(r, sc)
    spec_json = json.dumps(spec, sort_keys=True) if spec else ""
    shot = sc.data.get("shot") or "auto"
    grade = r.plan.seed % len(GRADES)  # one colour grade per video
    # a bible set looks the same in every scene that uses it (continuity); old scripts vary per scene
    seed = r.plan.seed + (zlib.crc32(str(sc.data.get("set")).encode()) % 997 if spec else (0 if kind == "room" else sc.index))
    if shot in ("close", "ots") and layout not in INSERTS:
        base = blurred_set(kind, seed, s, grade, spec_json, max(2, int(9 * s))).copy()
    else:
        base = set_image(kind, seed, s, grade, spec_json).copy()
    spk = sc.data.get("speaker") or r.plan.host
    fi = int(t * r.fps)
    amp = float(sc.amp[fi]) if fi < len(sc.amp) else 0.0
    mouth = ch.mouth_level(amp)
    expr = sc.data.get("expression", "neutral")
    act = sc.data.get("action", "talk")

    if kind == "creepy" and layout not in INSERTS:  # the bulb flickers (not under full-screen cards: keeps them readable)
        if (math.sin(t * 13.1) + math.sin(t * 7.3 + 1.7)) > 1.55:
            base = Image.blend(base, Image.new("RGB", base.size, (0, 0, 0)), 0.55)
    if layout not in INSERTS:
        img = base.convert("RGBA")
        _ambient(img, kind, t, s, r.plan.seed + sc.index)
        _room_props(img, sc, t, lt, s, kind)
        accent = bible.palette(kind, spec)[2] if spec else None
        _figures(img, r, sc, t, lt, s, kind, spk, expr, act, mouth, layout == "dialogue", shot, accent)
        if kind == "car_interior":
            _dashboard(img, s, accent or (120, 200, 255))
        _hand_props(img, sc, t, s, accent or GOLD, (spec or {}).get("time", "night"))
    else:
        dim = base.filter(ImageFilter.GaussianBlur(10 * s)) if layout not in ("stat",) else set_image("void", 0, s, grade)
        img = Image.blend(dim, Image.new("RGB", dim.size, (8, 10, 18)), 0.45 if layout != "stat" else 0).convert("RGBA")
        globals().get(f"_insert_{layout}", _insert_title)(img, r, sc, t, lt, s, spk, expr, mouth)
    draw_particles(img, sc.data.get("effect", "none"), t, r.plan.seed + sc.index, s)
    out = _camera(img, sc.data.get("camera", "static"), u, t)
    if r.plan.extra.get("format") == "horror":
        out = horror_look(out, t, r.plan.seed)
    if sc.index == 0 and layout not in INSERTS and any(_parts(sc)):
        _hook_headline(out, sc, s)
    return out


# Horror look: charcoal / navy / forest-green gradient map, kept dark-red accents, vignette, drifting fog, film grain.
HORROR_SHADOW, HORROR_MID, HORROR_HIGH = np.array((12, 14, 20.0)), np.array((44, 58, 62.0)), np.array((176, 172, 158.0))


def _horror_lut():
    """Per-luminance palette colour, pre-scaled by its 0.82 blend weight."""
    l = np.arange(256, dtype=np.float32)[:, None] / 255
    lo, hi = np.clip(l * 2, 0, 1), np.clip(l * 2 - 1, 0, 1)
    return np.where(l < 0.5, HORROR_SHADOW + (HORROR_MID - HORROR_SHADOW) * lo, HORROR_MID + (HORROR_HIGH - HORROR_MID) * hi).astype(np.float32) * 0.82


HORROR_LUT = _horror_lut()


@lru_cache(maxsize=2)
def _horror_layers(w, h, seed):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))
    vignette = np.clip(1.15 - 0.55 * r ** 2, 0.35, 1.0)[..., None]
    small = np.random.default_rng(seed).random((12, 8)).astype(np.float32)  # low-frequency fog, tiled 2x wide to scroll
    fog = np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
    fog = np.concatenate([fog, fog[:, ::-1]], axis=1) * np.linspace(0.35, 1.0, h, dtype=np.float32)[:, None]  # thicker near the floor
    fog = fog[..., None] * np.array((70, 78, 80), np.float32) * 0.35
    rng = np.random.default_rng(seed)
    grain = [rng.normal(0, 7, (h, w, 1)).astype(np.float32) for _ in range(6)]  # cycled: fresh noise per frame cost ~0.1s
    return vignette, fog, grain


def horror_look(img, t, seed):
    rgb = img.convert("RGB")
    a = np.asarray(rgb, np.float32)
    h, w = a.shape[:2]
    out = HORROR_LUT[np.asarray(rgb.convert("L"))]
    out += a * 0.18
    redness = a[..., 0] - np.maximum(a[..., 1], a[..., 2])
    m = redness > 40  # strong reds survive as dark-red accents
    if m.any():
        k = np.clip((redness[m] - 40) / 80, 0, 1)[:, None]
        out[m] = out[m] * (1 - k) + a[m] * np.array((0.7, 0.12, 0.12), np.float32) * k
    vignette, fog, grain = _horror_layers(w, h, seed)
    shift = int(t * w * 0.02) % w
    out *= vignette
    out += fog[:, shift:shift + w]
    out += grain[int(t * 30) % len(grain)]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")


def _hook_headline(img, sc, s):
    """The opener's headline sits at the top from frame 0, so a scroller reads the hook before a word is spoken."""
    p = [x.upper() for x in _parts(sc) if x]
    d = ImageDraw.Draw(img)
    _text(d, (540, 205), p[0], _fit(p[0], 84, 900, s=s), WHITE, s=s)
    if len(p) > 1:
        _text(d, (540, 290), p[1], _fit(p[1], 56, 900, s=s), GOLD, s=s)


def _ambient(img, kind, t, s, seed):
    """Small looping motion so no set is ever a still: stars, clouds, cars, dust, screens, windows."""
    d = ImageDraw.Draw(img)
    rnd = random.Random(seed)
    if kind in ("space", "bedroom", "street", "skyline"):  # twinkling stars
        n = {"space": 40, "bedroom": 10, "street": 24, "skyline": 18}[kind]
        for i in range(n):
            x = rnd.uniform(0, W) if kind != "bedroom" else rnd.uniform(630, 950)
            y = rnd.uniform(0, 900) if kind != "bedroom" else rnd.uniform(310, 690)
            a = 0.5 + 0.5 * math.sin(t * rnd.uniform(1.5, 4) + i)
            if a > 0.6:
                rr = (1.5 + 2.5 * a) * s
                d.ellipse((x * s - rr, y * s - rr, x * s + rr, y * s + rr), fill=(255, 255, 240, int(255 * a)))
    if kind in ("outdoor", "skyline"):  # drifting clouds
        for i in range(3):
            cy = 200 + i * 170
            cx = ((t * (14 + i * 6) + i * 400) % (W + 600)) - 300
            for dx, dy, rr in ((0, 0, 70), (70, -20, 90), (150, 0, 60)):
                d.ellipse(((cx + dx - rr) * s, (cy + dy - rr * 0.5) * s, (cx + dx + rr) * s, (cy + dy + rr * 0.5) * s), fill=(255, 220, 200, 50))
    if kind in ("street", "skyline"):  # cars passing: headlights + tail lights sweep across
        period = 6.0
        p = (t % period) / period
        x = -200 + p * (W + 400)
        y = GROUND_Y + 160
        d.rounded_rectangle(((x - 120) * s, (y - 40) * s, (x + 120) * s, (y + 20) * s), radius=24 * s, fill=(14, 14, 20, 230))
        d.ellipse(((x + 100) * s, (y - 16) * s, (x + 124) * s, (y + 6) * s), fill=(255, 244, 200))
        d.ellipse(((x - 124) * s, (y - 16) * s, (x - 104) * s, (y + 4) * s), fill=(255, 60, 60))
    if kind in INDOOR and kind != "car_interior":  # dust in the light
        for i in range(22):
            bx, by = rnd.uniform(200, 900), rnd.uniform(400, 1200)
            x = bx + 30 * math.sin(t * 0.4 + i)
            y = by - (t * 12 + i * 37) % 300
            rr = rnd.uniform(1.5, 3.5) * s
            d.ellipse((x * s - rr, y * s - rr, x * s + rr, y * s + rr), fill=(255, 240, 210, 70))
    if kind == "office":  # monitors flicker with scrolling lines
        for mx in (640, 820):
            glow = 150 + int(30 * math.sin(t * 9 + mx))
            d.rectangle(((mx + 10) * s, 810 * s, (mx + 150) * s, 940 * s), fill=(40, 120, glow))
            for j in range(5):
                ly = 820 + ((j * 24 + t * 30) % 110)
                d.line(((mx + 20) * s, ly * s, (mx + 20 + 40 + (j * 17) % 80) * s, ly * s), fill=(200, 240, 255), width=max(1, int(3 * s)))
    if kind == "skyline":  # a few windows switch on and off
        for i in range(8):
            if math.sin(t * 0.7 + i * 1.9) > 0.6:
                x, y = rnd.uniform(40, 1040), rnd.uniform(700, 1250)
                d.rectangle((x * s, y * s, (x + 10) * s, (y + 14) * s), fill=(255, 236, 190))


def _camera(img, cam, u, t):
    e = ease_out_cubic(u)
    z, dx = 1.02 + 0.02 * u, 0.0
    if cam in ("zoom_in", "push_in"):
        z = 1.0 + 0.07 * e
    elif cam == "zoom_out":
        z = 1.07 - 0.07 * e
    elif cam in ("pan_left", "pan_right"):
        z, dx = 1.06, (0.025 - 0.05 * e) * (1 if cam == "pan_right" else -1)
    elif cam == "tilt_up":
        z = 1.05
    w, h = img.size
    if cam == "shake":
        z, dx = 1.04, 0.004 * math.sin(t * 41)
    cw, chh = w / z, h / z
    x0 = (w - cw) / 2 + dx * w
    y0 = (h - chh) / 2 + ((1 - e) * 0.02 * h if cam == "tilt_up" else 0)
    return img.resize((w, h), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + chh))


def _room_props(img, sc, t, lt, s, kind):
    if kind != "room":
        return
    d = ImageDraw.Draw(img)
    c = clock(int(120 * s), (t * 6) % 360, (t * 0.5) % 360)  # the wall clock keeps ticking all video long
    img.alpha_composite(c, (int(700 * s), int(270 * s)))
    p = _parts(sc)
    if p and p[0]:
        txt = p[-1] if len(p) > 1 else p[0]
        size = _fit(txt.upper(), 46, 330, s=s)
        _text(d, (285, 430), txt.upper(), size, GOLD, s=s)


def _figures(img, r, sc, t, lt, s, kind, spk, expr, act, mouth, dialogue, shot="auto", rim=None):
    feet = FLOOR_Y if kind in INDOOR else GROUND_Y
    names = list(r.plan.characters)
    cast = [spk]
    if dialogue or shot == "ots":  # talk to whoever spoke last before this scene, else the next cast member
        prev = [x.data.get("speaker") for x in r.plan.scenes[:sc.index] if x.data.get("speaker") not in (None, "", spk)]
        other = prev[-1] if prev and prev[-1] in r.plan.characters else next((n for n in names if n != spk), None)
        if other:
            cast = [spk, other]
    # vary blocking from scene to scene so consecutive shots never look the same
    solo = ([440, 330, 560] if kind == "room" else [540, 360, 720])[(sc.index + r.plan.seed) % 3]
    pair = [380, 720] if (sc.index + r.plan.seed) % 2 == 0 else [300, 640]
    if shot == "establishing":
        pair = [300, 780]
    if shot == "close":
        cast, xs = [spk], [540]
    elif shot == "ots":
        xs = [700, 250][:len(cast)]
    else:
        xs = {1: [solo], 2: pair}[len(cast)]
    pop = spring(lt / 0.5) if lt < 1.0 else 1.0
    walk = shot not in ("close", "ots")
    slide = (1 - ease_out_cubic(clamp(lt / 0.45))) * 160 if walk else 0  # characters walk in from the side
    for i, (name, x) in enumerate(zip(cast, xs)):
        x = x + slide * (-1 if x < 540 else 1)
        spec = r.char_spec(name)
        speaking = name == spk
        back = shot == "ots" and i == 1  # the listener's shoulder, out of focus in the foreground
        a = act if speaking else "idle"
        if not speaking and a in ("talk", "wave", "point"):
            a = "idle"
        arms = ch.arm_angles(a, t)
        look = (1 if x < 540 else -1) if len(cast) > 1 else 0
        blink = ch.is_blinking(t, zlib.crc32(name.encode()) % 97)
        e = expr if speaking else "neutral"
        m, f = SHOT_SCALE.get(shot, 1.0), feet
        if shot == "close":
            f = 1990  # crop at the chest: the face sits around y 720
        elif kind == "car_interior":
            f = 1500  # seated: the dashboard hides everything below the shoulders
        elif shot == "ots":
            m, f = (1.15, feet + 60) if i == 0 else (2.5, 2080)
        breath = round(math.sin(t * 1.9 + i)) * 3 * s  # three cached sizes: chest rises and falls
        hpx = FIG_H * s * m * (0.94 + 0.06 * pop) * {"small": 0.72, "tall": 1.08}.get(spec.body, 1.0) + breath
        spr = figure(spec, e, mouth if speaking else 0, blink, arms, look, hpx, None if back else rim)
        if back:
            sil = Image.new("RGBA", spr.size, (6, 7, 12, 0))
            sil.putalpha(spr.getchannel("A").point(lambda v: int(v * 0.92)))
            spr = sil.filter(ImageFilter.GaussianBlur(max(1, int(7 * s))))
        bob = math.sin(t * 2 * math.pi * 0.6 + i) * 3 * s
        if a == "celebrate":
            bob -= abs(math.sin(t * 2 * math.pi * 2.2)) * 40 * s
        d = ImageDraw.Draw(img)
        if shot not in ("close", "ots"):
            d.ellipse((x * s - 70 * s * m, f * s - 10 * s, x * s + 70 * s * m, f * s + 12 * s), fill=(6, 8, 14, 150))
        img.alpha_composite(spr, (int(x * s - spr.width / 2), int(f * s - spr.height * 0.985 + bob)))


def _hand_props(img, sc, t, s, accent, time):
    """Props in hand or in focus this scene, in the foreground above the captions."""
    names = [p for p in (sc.data.get("props") or []) if p in bible.HAND_PROPS][:2]
    for j, name in enumerate(names):
        bible.draw_prop(img, name, 900 - j * 190, 1320 + 6 * math.sin(t * 2 + j), s, accent, time, scale=1.4)


def _dashboard(img, s, accent):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((-40 * s, 1190 * s, 1120 * s, 1990 * s), radius=60 * s, fill=(14, 14, 18, 255))
    d.arc((150 * s, 1120 * s, 450 * s, 1420 * s), 180, 360, fill=(30, 30, 36, 255), width=max(1, int(26 * s)))
    for i in range(3):
        d.ellipse(((620 + i * 110) * s, 1260 * s, (690 + i * 110) * s, 1330 * s), outline=(*accent, 255), width=max(1, int(4 * s)))


def _panel(img, box, s, glow=True):
    x0, y0, x1, y1 = (v * s for v in box)
    if glow:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 18 * s, x1, y1 + 18 * s), radius=28 * s, fill=(0, 0, 0, 150))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24 * s)))
    ImageDraw.Draw(img).rounded_rectangle((x0, y0, x1, y1), radius=28 * s, fill=(11, 13, 21), outline=(34, 40, 62), width=max(1, int(3 * s)))


def _pop_in(lt):
    return clamp(lt / 0.35), (1 - spring(lt / 0.5)) * 40


def _insert_title(img, r, sc, t, lt, s, *_):
    p = [x for x in _parts(sc) if x] or [sc.data.get("narration", "")[:40]]
    a, dy = _pop_in(lt)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    _panel(layer, (90, 560, 990, 1000), s)
    d = ImageDraw.Draw(layer)
    l1 = p[0].upper()
    size = _fit(l1, 76, 800, s=s)
    _text(d, (540, 720 if len(p) > 1 else 780), l1, size, WHITE, s=s)
    if len(p) > 1:
        l2 = p[1].upper()
        _text(d, (540, 850), l2, _fit(l2, 48, 800, s=s), GOLD, s=s)
    _place(img, layer, a, dy * s)


def _insert_stat(img, r, sc, t, lt, s, *_):
    p = _parts(sc) + ["", "", "", ""]
    d0 = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(d0)
    a1, dy1 = _pop_in(lt)
    two = bool(p[2])
    y = 720 if two else 860
    _text(d, (540, y), p[0].upper(), _fit(p[0].upper(), 112, 900, s=s), GOLD, s=s)
    if p[1]:
        _text(d, (540, y + 92), p[1].upper(), 34, WHITE, weight="Inter-Bold", s=s)
    _place(img, d0, a1, dy1 * s)
    if two:
        a2, dy2 = _pop_in(lt - 0.6)  # the comparison lands a beat later
        d1 = Image.new("RGBA", img.size, (0, 0, 0, 0))
        dd = ImageDraw.Draw(d1)
        dd.line((300 * s, 900 * s, 780 * s, 900 * s), fill=(52, 60, 90), width=max(1, int(3 * s)))
        _text(dd, (540, 1040), p[2].upper(), _fit(p[2].upper(), 112, 900, s=s), RED, s=s)
        if p[3]:
            _text(dd, (540, 1132), p[3].upper(), 34, WHITE, weight="Inter-Bold", s=s)
        _place(img, d1, a2, dy2 * s)


def _insert_counter(img, r, sc, t, lt, s, *_):
    p = _parts(sc)
    label, value, sub = (p + ["", "", ""])[:3] if len(p) > 1 else ("", p[0] if p else "", "")
    a, dy = _pop_in(lt)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    _panel(layer, (130, 600, 950, 1040), s)
    d = ImageDraw.Draw(layer)
    if label:
        _text(d, (540, 690), label.upper(), 30, (150, 156, 186), weight="Inter-Bold", s=s)
    shown = _count_up(value, lt)
    _text(d, (540, 810), shown, _fit(value, 116, 740, s=s), GOLD, s=s)
    if sub:
        _text(d, (540, 935), sub, 44, WHITE, weight="Inter-Bold", s=s)
    _place(img, layer, a, dy * s)


def _count_up(value: str, lt: float) -> str:
    """Roll the number in ``value`` up to its final amount over ~0.9 s ("$3,000,000")."""
    m = re.fullmatch(r"([+\-]?[$€£]?)([\d,]+)", value.strip())
    if not m or len(m.group(2)) > 19:  # only plain amounts roll; "5 YEARS" stays as written
        return value
    n = int(m.group(2).replace(",", ""))
    cur = int(n * ease_out_cubic(clamp(lt / 0.9)))
    return m.group(1) + (f"{cur:,}" if "," in m.group(2) else str(cur))


def _insert_clock(img, r, sc, t, lt, s, *_):
    p = _parts(sc)
    a, dy = _pop_in(lt)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    c = clock(int(520 * s), (lt * 120) % 360, (lt * 10) % 360)  # time visibly racing
    layer.alpha_composite(c, (int(540 * s - c.width / 2), int(520 * s)))
    if p and p[0]:
        _text(ImageDraw.Draw(layer), (540, 1150), p[0], 104, GOLD, s=s)
    _place(img, layer, a, dy * s)


def _insert_phone(img, r, sc, t, lt, s, spk, *_):
    p = _parts(sc)
    sender, msg = (p + [""])[:2] if len(p) > 1 else ("MESSAGE", p[0] if p else "")
    k = s * SS
    ph = Image.new("RGBA", (int(420 * k), int(780 * k)), (0, 0, 0, 0))
    d = ImageDraw.Draw(ph)
    d.rounded_rectangle((0, 0, ph.width - 1, ph.height - 1), radius=60 * k, fill=(18, 21, 31), outline=(48, 56, 80), width=int(6 * k))
    d.rounded_rectangle((22 * k, 22 * k, ph.width - 22 * k, ph.height - 22 * k), radius=44 * k, fill=(33, 40, 58))
    d.text((ph.width / 2, 90 * k), sender.upper(), font=font("Inter-Bold", int(34 * k)), fill=WHITE, anchor="mm")
    d.line((60 * k, 140 * k, ph.width - 60 * k, 140 * k), fill=(58, 66, 92), width=int(2 * k))
    f = font("Inter-SemiBold", int(30 * k))
    lines = wrap(msg, f, int(300 * k))[:5]
    bh = (len(lines) * 40 + 40) * k
    d.rounded_rectangle((50 * k, 180 * k, ph.width - 50 * k, 180 * k + bh), radius=24 * k, fill=(58, 68, 96))
    for i, ln in enumerate(lines):
        d.text((ph.width / 2, 220 * k + i * 40 * k), ln, font=f, fill=(214, 218, 236), anchor="mm")
    ph = ph.resize((int(ph.width / SS), int(ph.height / SS)), Image.LANCZOS).rotate(8, expand=True, resample=Image.BICUBIC)
    slide = (1 - ease_out_cubic(clamp(lt / 0.45))) * 700 * s
    d2 = ImageDraw.Draw(img)
    sleeve = hex_rgb(r.char_spec(spk).outfit)
    d2.line((-40 * s, 1980 * s + slide, 330 * s, 1250 * s + slide), fill=sleeve, width=int(90 * s))
    img.alpha_composite(ph, (int(540 * s - ph.width / 2), int(470 * s + slide)))


def _insert_closeup(img, r, sc, t, lt, s, spk, expr, mouth):
    spec = r.char_spec(spk)
    k = s * SS
    size = int(1080 * k)
    lay = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.ellipse((140 * k, 760 * k, 940 * k, 1500 * k), fill=hex_rgb(spec.outfit))
    d.ellipse((240 * k, 150 * k, 840 * k, 750 * k), fill=INK, outline=(70, 80, 130), width=int(10 * k))
    blink = ch.is_blinking(t, zlib.crc32(spk.encode()) % 97)
    draw_face(d, 540 * k, 450 * k, 300 * k, expr, mouth, blink, 0)
    lay = lay.resize((int(1080 * s), int(1080 * s)), Image.LANCZOS)
    zoom = 1 + 0.06 * spring(lt / 0.5)
    lay = lay.resize((int(lay.width * zoom), int(lay.height * zoom)), Image.BICUBIC)
    img.alpha_composite(lay, (int(540 * s - lay.width / 2), int(1500 * s - lay.height)))


def _insert_fact_card(img, r, sc, t, lt, s, *a):
    _insert_stat(img, r, sc, t, lt, s, *a)


def _insert_outro(img, r, sc, t, lt, s, *a):
    if not _parts(sc)[0]:
        sc.data["on_screen_text"] = "WHAT WOULD YOU DO?|FOLLOW FOR MORE"
    _insert_title(img, r, sc, t, lt, s, *a)


_insert_quote = _insert_title
_insert_list_item = _insert_title


def _place(img, layer, alpha, dy):
    if alpha <= 0:
        return
    if dy:
        layer = layer.transform(layer.size, Image.AFFINE, (1, 0, 0, 0, 1, -dy))
    if alpha < 1:
        a = layer.getchannel("A").point(lambda v: int(v * alpha))
        layer.putalpha(a)
    img.alpha_composite(layer)


# ---- captions -----------------------------------------------------------------
def captions(r, img, sc, t):
    words = sc.words
    if not words:
        return
    chunks = [words[i:i + 4] for i in range(0, len(words), 4)]
    active = next((c for c in chunks if c[0]["start"] - 0.05 <= t <= c[-1]["end"] + 0.15), None)
    if not active:
        return
    s = r.s
    emph = {e.lower().strip(".,!?\"'") for e in sc.data.get("emphasis_words", [])}
    toks = [w["word"].upper() for w in active]
    f = font("Inter-Black", int(56 * s))
    sp = f.getlength(" ")
    total = sum(f.getlength(w) for w in toks) + sp * (len(toks) - 1)
    if total > 960 * s:
        f = font("Inter-Black", int(56 * s * 960 * s / total))
        sp = f.getlength(" ")
        total = sum(f.getlength(w) for w in toks) + sp * (len(toks) - 1)
    x, y = W * s / 2 - total / 2, CAPTION_Y * s
    d = ImageDraw.Draw(img)
    for w, tok in zip(active, toks):
        on = w["start"] <= t <= w["end"] + 0.05
        gold = on or tok.lower().strip(".,!?\"'") in emph
        d.text((x + 3 * s, y + 4 * s), tok, font=f, fill=(0, 0, 0, 160))
        d.text((x, y), tok, font=f, fill=GOLD if gold else WHITE)
        x += f.getlength(tok) + sp


def self_check():
    assert _count_up("$3,000,000", 10) == "$3,000,000" and _count_up("$3,000,000", 0) == "$0"
    assert _count_up("+$1,000,000", 10) == "+$1,000,000" and _count_up("5 YEARS", 0) == "5 YEARS"
    json.dumps(SETS)
    return True
