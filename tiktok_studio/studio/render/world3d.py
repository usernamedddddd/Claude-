"""2D characters in a 3D world: a tiny software 3D renderer (Pillow polygons).

The look: flat cartoon characters as billboards standing in a perspective world
(cobblestone streets, bridges, villages, interiors) with a cinematic camera
(dolly, truck, crane, orbit, handheld) and distance fog for depth.

Units are metres; Y is up; the camera looks down +Z when yaw = 0.
Drawn at 2x and downsampled for clean edges.
"""
from __future__ import annotations

import math
import random

import numpy as np
from functools import lru_cache

from PIL import Image, ImageDraw

from . import characters as ch
from .canvas import H, W, hex_rgb, mix

NEAR = 0.15
SS = 2

PRESETS = {  # environment name in scripts → world preset (each picked to match what the scene is about)
    "city": "street", "night": "night", "creepy": "night", "street": "night", "bedroom": "interior", "office": "lab", "history": "bridge", "castle": "castle", "ocean": "beach",
    "nature": "village", "forest": "forest", "mountain": "mountain", "snow": "snow", "desert": "desert",
    "lab": "lab", "room": "interior", "abstract": "plaza", "space": "moon",
}
SKY = {  # (zenith, horizon, fog)
    "street": ("#7FA7D9", "#F3D9B1", "#E9D7BC"), "bridge": ("#86B3E0", "#F6E2C0", "#E8DCC6"),
    "village": ("#8EC5F0", "#E8F4F8", "#DDEBF0"), "plaza": ("#5B6CC9", "#F5B98A", "#E5B79A"),
    "interior": ("#3A2E2A", "#5A463C", "#4B3B33"), "night": ("#0B1030", "#3A2C6E", "#2D2650"),
    "moon": ("#02030A", "#141a33", "#1a1f33"), "beach": ("#4FA3E0", "#DFF3FB", "#D6ECF5"),
    "desert": ("#5DA9E9", "#FBE3B5", "#F2D8AE"), "lab": ("#DDE7EE", "#F4F8FA", "#E8EEF2"),
    "forest": ("#7DB8D8", "#DCEBD9", "#C9DCC6"), "mountain": ("#5E8FD0", "#E6EEF6", "#D9E3EE"),
    "snow": ("#9FB8D0", "#EEF3F7", "#E6ECF2"), "castle": ("#6F8FC4", "#F2D7B3", "#E6D3B9"),
}
STARRY = {"moon", "night"}


class Cam:
    def __init__(self, x, y, z, yaw=0.0, pitch=0.0, f=None):
        self.x, self.y, self.z, self.yaw, self.pitch = x, y, z, yaw, pitch
        self.f = f or H * 0.95
        self.cy, self.sy = math.cos(yaw), math.sin(yaw)
        self.cp, self.sp = math.cos(pitch), math.sin(pitch)

    def to_cam(self, p):
        x, y, z = p[0] - self.x, p[1] - self.y, p[2] - self.z
        x, z = x * self.cy - z * self.sy, x * self.sy + z * self.cy
        y, z = y * self.cp - z * self.sp, y * self.sp + z * self.cp
        return x, y, z

    def proj(self, c, k):
        x, y, z = c
        return (W / 2 + self.f * x / z) * k, (H / 2 - self.f * y / z) * k


def clip_near(poly):
    """Sutherland–Hodgman clip of a camera-space polygon against z = NEAR."""
    out = []
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        ain, bin_ = a[2] >= NEAR, b[2] >= NEAR
        if ain:
            out.append(a)
        if ain != bin_:
            t = (NEAR - a[2]) / (b[2] - a[2])
            out.append(tuple(a[j] + (b[j] - a[j]) * t for j in range(3)))
    return out


def fog(col, dist, fogc, far=60.0):
    return mix(col, fogc, min(0.85, max(0.0, (dist - 4) / far)))


class World:
    """Static scene geometry for one scene (built once, rendered every frame)."""

    def __init__(self, preset: str, seed: int, brand: dict):
        self.preset = preset
        self.rnd = random.Random(seed)
        self.quads: list[tuple[list, tuple, str]] = []  # (corners, colour, kind)
        self.billboards: list[tuple] = []                # trees, lamps: (x, y, z, kind)
        self.ground = "#9C8F80"
        self.accent = hex_rgb(brand.get("accent", "#FFD166"))
        getattr(self, "_" + preset, self._street)()

    # ---- geometry helpers -------------------------------------------------
    def box(self, x0, y0, z0, x1, y1, z1, col, windows=False, roof=None):
        c = hex_rgb(col) if isinstance(col, str) else col
        P = lambda x, y, z: (x, y, z)  # noqa: E731
        faces = [
            ([P(x0, y0, z0), P(x1, y0, z0), P(x1, y1, z0), P(x0, y1, z0)], (0, 0, -1)),  # front (−z)
            ([P(x1, y0, z1), P(x0, y0, z1), P(x0, y1, z1), P(x1, y1, z1)], (0, 0, 1)),
            ([P(x0, y0, z1), P(x0, y0, z0), P(x0, y1, z0), P(x0, y1, z1)], (-1, 0, 0)),
            ([P(x1, y0, z0), P(x1, y0, z1), P(x1, y1, z1), P(x1, y1, z0)], (1, 0, 0)),
            ([P(x0, y1, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y1, z1)], (0, 1, 0)),
        ]
        for pts, n in faces:
            light = {(0, 1, 0): 0.18, (-1, 0, 0): -0.12, (1, 0, 0): -0.22, (0, 0, -1): 0.0, (0, 0, 1): -0.3}[n]
            shade = mix(c, (255, 255, 255), light) if light > 0 else mix(c, (0, 0, 0), -light)
            self.quads.append((pts, shade, "face", n))
            if windows and n[1] == 0 and (y1 - y0) > 2.5:
                self._windows(pts, n, shade)
        if roof:
            r = hex_rgb(roof)
            ym = y1 + (x1 - x0) * 0.45
            xm = (x0 + x1) / 2
            self.quads.append(([(x0, y1, z0), (xm, ym, z0), (xm, ym, z1), (x0, y1, z1)], mix(r, (0, 0, 0), 0.1), "face", (-1, 1, 0)))
            self.quads.append(([(xm, ym, z0), (x1, y1, z0), (x1, y1, z1), (xm, ym, z1)], mix(r, (0, 0, 0), 0.3), "face", (1, 1, 0)))
            self.quads.append(([(x0, y1, z0), (x1, y1, z0), (xm, ym, z0)], mix(r, (255, 255, 255), 0.05), "face", (0, 0, -1)))

    def _windows(self, pts, n, wall):
        (ax, ay, az), (bx, by, bz) = pts[0], pts[1]
        top = pts[2][1]
        width = math.hypot(bx - ax, bz - az)
        cols = max(1, int(width / 1.6))
        rows = max(1, int((top - ay - 0.8) / 1.8))
        win = mix(wall, (255, 214, 130), 0.75) if self.preset == "night" else mix(wall, (60, 80, 110), 0.38)
        off = 0.02 * (-1 if n[2] < 0 or n[0] < 0 else 1)
        for r in range(rows):
            for c in range(cols):
                u0, u1 = (c + 0.3) / cols, (c + 0.7) / cols
                v0, v1 = ay + 0.9 + r * 1.8, ay + 0.9 + r * 1.8 + 1.0
                q = [(ax + (bx - ax) * u + n[0] * abs(off), v, az + (bz - az) * u + n[2] * abs(off)) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
                self.quads.append((q, win, "detail", n))

    def flat(self, x0, z0, x1, z1, y, col, kind="ground"):
        self.quads.append(([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], hex_rgb(col), kind, (0, 1, 0)))

    def row_of_houses(self, x_side, z_from, z_to):
        z = z_from
        palette = ["#E8C9A0", "#D98E73", "#C9D6DF", "#F2E3C6", "#B8C99B", "#E6B8A2"]
        while z < z_to:
            d = self.rnd.uniform(4, 7)
            h = self.rnd.uniform(5, 11)
            x0, x1 = (x_side, x_side + 5) if x_side > 0 else (x_side - 5, x_side)
            self.box(x0, 0, z, x1, h, z + d - 0.3, self.rnd.choice(palette), windows=True,
                     roof=self.rnd.choice(["#8B4A3C", "#6E5A4B", "#9A5B45"]) if self.rnd.random() < 0.6 else None)
            z += d

    # ---- presets -----------------------------------------------------------
    def _street(self):
        self.ground = "#A39282"
        self.flat(-60, -10, 60, 140, 0, "#B7A895")
        self.flat(-4, -10, 4, 140, 0.01, "#9C8B79", "road")
        self.row_of_houses(5, -6, 120)
        self.row_of_houses(-5, -4, 120)
        for z in range(4, 100, 12):
            self.billboards.append((4.3, 0, z, "lamp"))

    def _bridge(self):
        self.ground = "#8FA0A8"
        self.flat(-80, -10, 80, 160, -1.2, "#4E8FB8", "water")
        self.flat(-3, -10, 3, 60, 0, "#B9A88E", "road")
        for side in (-3, 3):
            self.box(side - 0.25, 0, -10, side + 0.25, 1.0, 60, "#A8957A")
            for z in range(-8, 60, 6):
                self.box(side - 0.4, -1.2, z, side + 0.4, 1.3, z + 0.8, "#9A866C")
        self.box(-4, 0, 22, -2.6, 9, 24, "#A08A6E", roof="#6E4B3A")
        self.box(2.6, 0, 22, 4, 9, 24, "#A08A6E", roof="#6E4B3A")
        self.flat(-80, 60, 80, 160, 0, "#B8C99B")
        self.row_of_houses(8, 66, 140)
        self.row_of_houses(-8, 66, 140)

    def _village(self):
        self.ground = "#8DB86B"
        self.flat(-80, -10, 80, 160, 0, "#9CC57A")
        self.flat(-2, -10, 2, 160, 0.01, "#D6C29A", "road")
        for _ in range(14):
            x = self.rnd.choice([-1, 1]) * self.rnd.uniform(6, 30)
            z = self.rnd.uniform(5, 110)
            self.box(x - 2.5, 0, z, x + 2.5, 3.2, z + 4, self.rnd.choice(["#F2E3C6", "#E8C9A0", "#F5F0E6"]), roof="#A3523E")
        for _ in range(40):
            self.billboards.append((self.rnd.choice([-1, 1]) * self.rnd.uniform(3, 40), 0, self.rnd.uniform(2, 120), "tree"))

    def _interior(self):
        self.ground = "#8A6A52"
        self.flat(-6, -2, 6, 14, 0, "#A67C5B")
        self.box(-6.2, 0, 14, 6.2, 5, 14.3, "#E9D8C0")
        self.box(-6.3, 0, -2, -6, 5, 14, "#DCC8AE")
        self.box(6, 0, -2, 6.3, 5, 14, "#DCC8AE")
        self.box(-1.6, 0, 8, 1.6, 0.9, 9.4, "#7A5238")
        self.box(-5.5, 0, 10, -3.5, 2.6, 13.6, "#6B4A35")
        self.box(3.5, 1.6, 13.9, 5.2, 3.0, 14.0, "#BEE3F8")

    def _plaza(self):
        self.ground = "#C9B79E"
        self.flat(-80, -10, 80, 160, 0, "#D2C2AA")
        for i in range(8):  # octagonal fountain
            a0, a1 = i * math.pi / 4, (i + 1) * math.pi / 4
            r, cx, cz = 2.4, 0, 18
            p0, p1 = (cx + r * math.cos(a0), cz + r * math.sin(a0)), (cx + r * math.cos(a1), cz + r * math.sin(a1))
            self.quads.append(([(p0[0], 0, p0[1]), (p1[0], 0, p1[1]), (p1[0], 0.8, p1[1]), (p0[0], 0.8, p0[1])], hex_rgb("#BFAF96"), "face", (math.cos(a0), 0, math.sin(a0))))
        self.flat(-2.2, 15.8, 2.2, 20.2, 0.6, "#6FB3D9", "water")
        self.row_of_houses(14, 0, 90)
        self.row_of_houses(-14, 0, 90)

    def _night(self):
        self._street()
        self.billboards = [(x, y, z, "glowlamp") for x, y, z, _ in self.billboards]

    def _moon(self):
        self.ground = "#8C8C94"
        self.flat(-90, -10, 90, 170, 0, "#9A9AA2")
        for _ in range(26):  # craters: dark rim + lighter floor
            x, z, r = self.rnd.uniform(-30, 30), self.rnd.uniform(10, 120), self.rnd.uniform(0.6, 2.6)
            self.disc(x, z, r, "#77777F", 0.005)
            self.disc(x + r * 0.08, z + r * 0.08, r * 0.78, "#A6A6AE", 0.01)
        self.box(2.4, 0, 16, 4.0, 1.6, 17.6, "#E7E7EC", roof="#C8102E")  # a small lander module
        self.billboards.append((-14, 26, 160, "planet"))

    def _beach(self):
        self.ground = "#E9D6A9"
        self.flat(-90, -10, 90, 30, 0, "#EBD9AE")
        self.flat(-90, 30, 90, 34, 0.005, "#F7F3E6", "road")  # foam line
        self.flat(-160, 34, 160, 260, -0.05, "#2F8FC9", "water")
        for _ in range(9):
            self.billboards.append((self.rnd.choice([-1, 1]) * self.rnd.uniform(2.5, 9), 0, self.rnd.uniform(7, 28), "palm"))
        self.box(9, -0.05, 70, 12, 1.2, 76, "#F4F1EA", roof="#E76F51")  # distant boat

    def _desert(self):
        self.ground = "#E3C089"
        self.flat(-120, -10, 120, 220, 0, "#E6C48E")
        for i, (x, z, r) in enumerate(((-26, 90, 14), (-6, 120, 20), (22, 105, 11))):  # pyramids
            self.pyramid(x, z, r, "#D9B072")
        for _ in range(10):
            self.billboards.append((self.rnd.choice([-1, 1]) * self.rnd.uniform(4, 30), 0, self.rnd.uniform(4, 60), "cactus"))

    def _lab(self):
        self.ground = "#C9D3DA"
        self.flat(-6, -2, 6, 14, 0, "#D5DEE4")
        self.box(-6.2, 0, 14, 6.2, 5, 14.3, "#F2F6F8")
        self.box(-6.3, 0, -2, -6, 5, 14, "#E6ECF0")
        self.box(6, 0, -2, 6.3, 5, 14, "#E6ECF0")
        for x in (-3.1, 1.3):  # lab benches with glowing screens, just behind the characters
            self.box(x, 0, 10.5, x + 1.8, 0.95, 11.7, "#F4F6F8")
            self.box(x + 0.3, 0.95, 11.4, x + 1.5, 1.8, 11.5, "#1F2A36")
            self.box(x + 0.4, 1.05, 11.38, x + 1.4, 1.7, 11.4, "#4CC9F0")
        self.box(-1.2, 1.6, 13.9, 1.2, 3.4, 14.0, "#BEE3F8")

    def _forest(self):
        self.ground = "#5E8C4A"
        self.flat(-90, -10, 90, 170, 0, "#6A9A52")
        self.flat(-1.6, -10, 1.6, 170, 0.01, "#B39B72", "road")
        for _ in range(110):
            x = self.rnd.choice([-1, 1]) * self.rnd.uniform(2.6, 40)
            self.billboards.append((x, 0, self.rnd.uniform(1, 140), self.rnd.choice(["tree", "pine", "pine"])))

    def _mountain(self):
        self.ground = "#7FA36A"
        self.flat(-160, -10, 160, 260, 0, "#86AB70")
        for x, z, r in ((-60, 180, 48), (10, 220, 70), (70, 170, 44), (-10, 150, 30)):
            self.pyramid(x, z, r, "#7D8AA0", snow=True)
        for _ in range(30):
            self.billboards.append((self.rnd.choice([-1, 1]) * self.rnd.uniform(4, 40), 0, self.rnd.uniform(3, 80), "pine"))

    def _snow(self):
        self.ground = "#EEF3F7"
        self.flat(-120, -10, 120, 200, 0, "#F2F6F9")
        for x, z, r in ((-40, 160, 40), (30, 190, 55)):
            self.pyramid(x, z, r, "#B9C6D6", snow=True)
        for _ in range(45):
            self.billboards.append((self.rnd.choice([-1, 1]) * self.rnd.uniform(3, 40), 0, self.rnd.uniform(3, 110), "snowpine"))
        self.box(-9, 0, 20, -4, 3, 24, "#8B5E3C", roof="#F4F7FA")  # cabin

    def _castle(self):
        self.ground = "#9BB07E"
        self.flat(-100, -10, 100, 200, 0, "#A3B886")
        self.flat(-2.5, -10, 2.5, 34, 0.01, "#C7B79A", "road")
        stone = "#B9AE9A"
        self.box(-14, 0, 34, -2.5, 7, 36, stone)  # curtain wall with a gate gap
        self.box(2.5, 0, 34, 14, 7, 36, stone)
        self.box(-2.5, 5, 34, 2.5, 7, 36, stone)
        for x in (-16, 12):  # corner towers with pointed roofs
            self.box(x, 0, 32.5, x + 4, 12, 37.5, "#ADA28E", roof="#3D5A80")
        self.box(-5, 0, 44, 5, 16, 52, "#A89C86", windows=True)  # keep, with battlements
        for x in range(-5, 5, 2):
            self.box(x, 16, 44, x + 1, 17, 44.6, "#A89C86")
        for _ in range(20):
            self.billboards.append((self.rnd.choice([-1, 1]) * self.rnd.uniform(6, 40), 0, self.rnd.uniform(4, 30), "tree"))

    # ---- shapes -----------------------------------------------------------------
    def disc(self, x, z, r, col, y=0.0, n=14):
        pts = [(x + r * math.cos(2 * math.pi * i / n), y, z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        self.quads.append((pts[::-1], hex_rgb(col), "road", (0, 1, 0)))

    def pyramid(self, x, z, r, col, snow=False):
        c = hex_rgb(col)
        apex = (x, r * 0.9, z)
        base = [(x - r, 0, z - r), (x + r, 0, z - r), (x + r, 0, z + r), (x - r, 0, z + r)]
        for i, light in enumerate((0.0, -0.25, -0.35, 0.12)):
            a, b = base[i], base[(i + 1) % 4]
            shade = mix(c, (255, 255, 255), light) if light > 0 else mix(c, (0, 0, 0), -light)
            self.quads.append(([a, b, apex], shade, "face", (0, 0, 0)))
            if snow:  # snow cap: top 30% of each face
                t = 0.7
                a2 = tuple(a[j] + (apex[j] - a[j]) * t for j in range(3))
                b2 = tuple(b[j] + (apex[j] - b[j]) * t for j in range(3))
                self.quads.append(([a2, b2, apex], mix((250, 252, 255), shade, 0.15), "detail", (0, 0, 0)))

    # ---- render ---------------------------------------------------------------
    def render(self, cam: Cam, k: float, sky: str, actors: list[tuple]) -> Image.Image:
        """actors: (x, z, sprite RGBA at reference height, height_m)."""
        zen, hor, fogc = (hex_rgb(c) for c in SKY.get(sky, SKY["street"]))
        w, h = int(W * k), int(H * k)
        img = Image.new("RGB", (w, h), hor)
        d = ImageDraw.Draw(img)
        # sky gradient down to the horizon line
        hy = (H / 2 - cam.f * math.tan(-cam.pitch)) * k if abs(cam.pitch) < 1.2 else h / 2
        hy_i = int(max(1, min(h, hy)))
        t = np.linspace(0, 1, hy_i, dtype=np.float32)[:, None, None] ** 1.4  # smooth, no banding
        a, b = np.array(zen, np.float32), np.array(hor, np.float32)
        img.paste(Image.fromarray(np.repeat((a + (b - a) * t).astype(np.uint8), w, axis=1), "RGB"), (0, 0))
        if sky in STARRY:  # fixed star field that drifts with the camera's yaw
            rs = random.Random(7)
            for _ in range(160):
                sx = (rs.random() * 1.6 - 0.3 - cam.yaw * 0.25) % 1.0 * w
                sy = rs.random() ** 1.6 * hy_i * 0.9
                rr = rs.choice((1, 1, 1, 2)) * k * 0.6
                d.ellipse((sx - rr, sy - rr, sx + rr, sy + rr), fill=mix((255, 255, 255), zen, rs.random() * 0.5))
        d.rectangle((0, hy, w, h), fill=fog(hex_rgb(self.ground), 70, fogc))

        items = []
        for pts, col, kind, _n in self.quads:
            cpts = [cam.to_cam(p) for p in pts]
            if all(c[2] < NEAR for c in cpts):
                continue
            if kind in ("face", "detail"):  # back-face cull in camera space (windows and snow caps follow their face)
                (ax, ay, az), (bx, by, bz), (cx, cy, cz) = cpts[0], cpts[1], cpts[2]
                nx = (by - ay) * (cz - az) - (bz - az) * (cy - ay)
                ny = (bz - az) * (cx - ax) - (bx - ax) * (cz - az)
                nz = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
                if nx * ax + ny * ay + nz * az > 0:
                    continue
            cl = clip_near(cpts)
            if len(cl) < 3:
                continue
            depth = sum(c[2] for c in cl) / len(cl)
            if kind in ("ground", "water"):
                depth += 1e5  # always behind standing things
            elif kind == "road":
                depth += 9e4
            elif kind == "detail":
                depth -= 0.05
            items.append((depth, "poly", cl, fog(col, depth % 1e4, fogc)))
        for x, y, z, kind in self.billboards:
            c = cam.to_cam((x, y, z))
            if c[2] > NEAR:
                items.append((c[2], kind, c, None))
        for a in actors:
            x, z, spr, hm = a[:4]
            lift = a[4] if len(a) > 4 else 0.0  # hop / bob in metres
            c = cam.to_cam((x, 0, z))
            if c[2] > NEAR:
                items.append((c[2], "actor", c, (spr, hm, lift)))
        items.sort(key=lambda it: -it[0])

        for depth, kind, data, extra in items:
            if kind == "poly":
                d.polygon([cam.proj(c, k) for c in data], fill=extra)
            elif kind == "actor":
                spr, hm, lift = extra
                fx, fy = cam.proj(data, k)
                ph = cam.f * hm / data[2] * k
                if ph < 2 or ph > h * 3:
                    continue
                sw = max(1, int(spr.width * ph / spr.height))
                s2 = spr.resize((sw, max(1, int(ph))), Image.LANCZOS)
                sh = 1 - min(0.5, lift * 1.5)  # shadow shrinks as the character hops
                d.ellipse((fx - sw * 0.26 * sh, fy - ph * 0.018, fx + sw * 0.26 * sh, fy + ph * 0.022),
                          fill=mix(hex_rgb(self.ground), (0, 0, 0), 0.22))
                dy = cam.f * lift / data[2] * k
                img.paste(s2, (int(fx - sw / 2), int(fy - ph * 0.985 - dy)), s2)
            else:
                fx, fy = cam.proj(data, k)
                sc = cam.f / data[2] * k
                if kind == "tree":
                    d.rectangle((fx - 0.12 * sc, fy - 1.6 * sc, fx + 0.12 * sc, fy), fill=fog(hex_rgb("#6B4A35"), depth, fogc))
                    d.ellipse((fx - 1.1 * sc, fy - 3.6 * sc, fx + 1.1 * sc, fy - 1.2 * sc), fill=fog(hex_rgb("#4F8A3C"), depth, fogc))
                elif kind == "pine" or kind == "snowpine":
                    g = hex_rgb("#2F5D3A") if kind == "pine" else hex_rgb("#3E6B52")
                    d.rectangle((fx - 0.1 * sc, fy - 0.8 * sc, fx + 0.1 * sc, fy), fill=fog(hex_rgb("#5A3E2B"), depth, fogc))
                    for i, (wd, y0) in enumerate(((1.1, 0.6), (0.85, 1.6), (0.6, 2.5))):
                        col = g if kind == "pine" or i < 2 else (240, 245, 250)
                        d.polygon([(fx - wd * sc, fy - y0 * sc), (fx + wd * sc, fy - y0 * sc), (fx, fy - (y0 + 1.6) * sc)], fill=fog(col, depth, fogc))
                elif kind == "palm":
                    d.line((fx, fy, fx + 0.35 * sc, fy - 3.4 * sc), fill=fog(hex_rgb("#8A6A44"), depth, fogc), width=max(1, int(0.18 * sc)))
                    tx, ty = fx + 0.35 * sc, fy - 3.4 * sc
                    for ang in (-160, -120, -60, -20, 200):
                        a = math.radians(ang)
                        d.line((tx, ty, tx + math.cos(a) * 1.4 * sc, ty + math.sin(a) * 0.7 * sc + 0.4 * sc), fill=fog(hex_rgb("#3F8F4A"), depth, fogc), width=max(1, int(0.22 * sc)))
                elif kind == "cactus":
                    col = fog(hex_rgb("#4E8B4A"), depth, fogc)
                    d.rounded_rectangle((fx - 0.16 * sc, fy - 1.8 * sc, fx + 0.16 * sc, fy), radius=0.16 * sc, fill=col)
                    d.rounded_rectangle((fx - 0.55 * sc, fy - 1.3 * sc, fx - 0.3 * sc, fy - 0.7 * sc), radius=0.12 * sc, fill=col)
                    d.rectangle((fx - 0.45 * sc, fy - 0.8 * sc, fx, fy - 0.68 * sc), fill=col)
                elif kind == "planet":  # far away: fixed size, no fog
                    r = 0.07 * h
                    d.ellipse((fx - r, fy - r, fx + r, fy + r), fill=(70, 130, 200))
                    d.chord((fx - r, fy - r, fx + r, fy + r), 200, 320, fill=(110, 170, 90))
                    d.chord((fx - r * 0.6, fy - r, fx + r, fy + r * 0.2), 300, 30, fill=(235, 240, 248))
                elif kind == "glowlamp":
                    d.rectangle((fx - 0.05 * sc, fy - 3.6 * sc, fx + 0.05 * sc, fy), fill=(35, 32, 55))
                    for rr, a in ((0.9, 0.82), (0.5, 0.6), (0.22, 0.0)):
                        d.ellipse((fx - rr * sc, fy - (3.7 + rr) * sc, fx + rr * sc, fy - (3.7 - rr) * sc), fill=mix((255, 214, 120), (45, 38, 80), a))
                else:  # lamp
                    d.rectangle((fx - 0.05 * sc, fy - 3.6 * sc, fx + 0.05 * sc, fy), fill=fog((45, 45, 55), depth, fogc))
                    d.ellipse((fx - 0.2 * sc, fy - 3.9 * sc, fx + 0.2 * sc, fy - 3.5 * sc), fill=fog(self.accent, depth, fogc))
        return img


@lru_cache(maxsize=24)
def world_for(env: str, seed: int, brand_key: tuple) -> World:
    return World(PRESETS.get(env, "street"), seed, dict(brand_key))


def camera_path(kind: str, u: float, t: float, subject_z: float) -> Cam:
    """Cinematic moves around a subject standing at (0, 0, subject_z)."""
    e = 3 * u * u - 2 * u * u * u
    eye = 1.45
    if kind in ("zoom_in", "push_in"):
        z = subject_z - (7.5 - (3.5 if kind == "zoom_in" else 4.5) * e)
        return Cam(0.3 * math.sin(t * 0.4), eye, z, 0.0, -0.04)
    if kind == "zoom_out":
        return Cam(0, eye + 1.8 * e, subject_z - 4 - 5 * e, 0.0, -0.06 - 0.12 * e)
    if kind in ("pan_left", "pan_right"):
        s = 1 if kind == "pan_right" else -1
        return Cam(s * (-2.2 + 4.4 * e), eye, subject_z - 5.2, -s * (0.25 - 0.5 * e) * 0.6, -0.03)
    if kind == "tilt_up":  # crane down onto the subject
        return Cam(0, 6 - 4.4 * e, subject_z - 7 + 1.5 * e, 0.0, -0.55 + 0.5 * e)
    if kind == "shake":
        return Cam(0.05 * math.sin(t * 37), eye + 0.04 * math.cos(t * 29), subject_z - 3.6, 0.01 * math.sin(t * 23), -0.03)
    # static / orbit-ish slow arc
    a = -0.35 + 0.7 * e
    r = 5.5
    return Cam(r * math.sin(a), eye + 0.3, subject_z - r * math.cos(a), -a, -0.05)


def base_sprite(spec, expression, mouth, blink, arms, look):
    """Character sprite at a fixed reference size; the world rescales it per frame."""
    return ch.sprite(spec, expression, mouth, blink, arms, look, 0.6)


def self_check():
    """Projection sanity: a point straight ahead lands at screen centre; behind is clipped."""
    cam = Cam(0, 0, 0)
    c = cam.to_cam((0, 0, 5))
    assert cam.proj(c, 1.0) == (W / 2, H / 2)
    assert clip_near([(0, 0, -1), (1, 0, -1), (1, 1, -1)]) == []
    return True
