"""Stateless particle systems: positions are a pure function of (seed, i, t)."""
from __future__ import annotations

import math
import random

from PIL import ImageDraw

CONFETTI = [(255, 107, 107), (255, 209, 102), (6, 214, 160), (17, 138, 178), (124, 92, 255), (255, 255, 255)]


def draw_particles(img, kind: str, t: float, seed: int, scale: float, intensity: float = 1.0):
    if kind in ("none", "", None):
        return
    w, h = img.size
    d = ImageDraw.Draw(img, "RGBA")
    rnd = random.Random(seed)
    n = int({"confetti": 70, "sparkles": 26, "stars": 60, "dust": 40, "rain": 90, "bubbles": 30, "embers": 45}.get(kind, 30) * intensity)
    for i in range(n):
        bx, by = rnd.random() * w, rnd.random() * h
        sp = rnd.uniform(0.5, 1.5)
        ph = rnd.random() * 6.28
        sz = rnd.uniform(0.6, 1.4) * scale
        if kind == "confetti":
            y = (by + t * 520 * sp * scale) % (h + 40) - 20
            x = bx + math.sin(t * 3 + ph) * 30 * scale
            a = t * 6 * sp + ph
            c = CONFETTI[i % len(CONFETTI)]
            rw, rh = 18 * sz, 10 * sz * abs(math.cos(a))
            d.polygon(_rect(x, y, rw, rh + 1, a), fill=(*c, 235))
        elif kind == "sparkles":
            tw = (math.sin(t * 4 * sp + ph) + 1) / 2
            r = 26 * sz * tw
            if r > 1:
                x, y = bx, (by - t * 40 * scale * sp) % h
                d.polygon(_star(x, y, r, r * 0.25), fill=(255, 245, 200, int(230 * tw)))
        elif kind == "stars":
            tw = (math.sin(t * 3 * sp + ph) + 1) / 2
            r = 4 * sz * (0.5 + tw)
            d.ellipse((bx - r, by - r, bx + r, by + r), fill=(255, 255, 255, int(120 + 135 * tw)))
        elif kind == "dust":
            x = (bx + t * 25 * sp * scale) % w
            y = by + math.sin(t + ph) * 20 * scale
            r = 5 * sz
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 70))
        elif kind == "rain":
            y = (by + t * 1800 * sp * scale) % h
            d.line((bx, y, bx - 8 * scale, y + 46 * sz), fill=(200, 220, 255, 120), width=max(1, int(3 * scale)))
        elif kind == "bubbles":
            y = (by - t * 160 * sp * scale) % (h + 60)
            x = bx + math.sin(t * 2 + ph) * 18 * scale
            r = 16 * sz
            d.ellipse((x - r, y - r, x + r, y + r), outline=(220, 245, 255, 170), width=max(1, int(3 * scale)))
        elif kind == "embers":
            y = (by - t * 220 * sp * scale) % h
            x = bx + math.sin(t * 2.3 + ph) * 25 * scale
            r = 4.5 * sz
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 150 + int(60 * math.sin(ph)), 60, 200))


def _rect(x, y, w, h, a):
    c, s = math.cos(a), math.sin(a)
    pts = []
    for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)):
        pts.append((x + dx * c - dy * s, y + dx * s + dy * c))
    return pts


def _star(x, y, r, ri):
    pts = []
    for i in range(8):
        rr = r if i % 2 == 0 else ri
        a = i * math.pi / 4 - math.pi / 2
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    return pts
