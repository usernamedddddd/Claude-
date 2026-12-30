"""Procedural environments rendered as two parallax layers (far + near).

Layers are larger than the frame (``OVERSCAN``) so the camera can pan and zoom.
An optional AI-generated image can replace the far layer.
"""
from __future__ import annotations

import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .canvas import H, W, hex_rgb, mix, shade

OVERSCAN = 1.3

PALETTES = {
    "space": ("#0B0B2B", "#3A1C71", "#FFD166"),
    "city": ("#FF8C61", "#3D2C8D", "#1B1B3A"),
    "nature": ("#8EE3F5", "#E8F9FD", "#3FA34D"),
    "lab": ("#062E3F", "#0E5E6F", "#3AF2C4"),
    "room": ("#F6D5B8", "#F0B894", "#7A4E3A"),
    "ocean": ("#0077B6", "#023E8A", "#90E0EF"),
    "abstract": (None, None, None),
    "desert": ("#FFB26B", "#FF6B6B", "#C9733A"),
    "history": ("#E9D8A6", "#CA9E5D", "#7B5B3A"),
}


ALIAS = {"forest": "nature", "mountain": "nature", "snow": "nature", "night": "city", "castle": "history", "creepy": "space", "street": "city", "bedroom": "room", "office": "lab"}  # flat style


def _gradient(w, h, top, bottom) -> Image.Image:
    t = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    a, b = np.array(top, np.float32), np.array(bottom, np.float32)
    rows = (a + (b - a) * t[..., None]).astype(np.uint8)  # h x 1 x 3
    return Image.fromarray(np.repeat(rows, w, axis=1), "RGB")


def build_layers(env: str, brand: dict, scale: float, seed: int, bg_image: str | None = None) -> tuple[Image.Image, Image.Image]:
    w, h = int(W * OVERSCAN * scale), int(H * OVERSCAN * scale)
    rnd = random.Random(seed)
    env = ALIAS.get(env, env)
    top, bottom, acc = PALETTES.get(env, PALETTES["abstract"])
    if top is None:
        top, bottom, acc = brand.get("primary", "#7C5CFF"), brand.get("dark", "#0E0E1A"), brand.get("secondary", "#00D1B2")
    far = _gradient(w, h, hex_rgb(top), hex_rgb(bottom))
    near = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fd, nd = ImageDraw.Draw(far), ImageDraw.Draw(near)
    S = lambda v: v * scale  # noqa: E731  (layer design space is 1404x2496)
    accent = hex_rgb(acc)

    if bg_image:
        try:
            src = Image.open(bg_image).convert("RGB")
            r = max(w / src.width, h / src.height)
            src = src.resize((int(src.width * r) + 1, int(src.height * r) + 1), Image.LANCZOS)
            far = src.crop(((src.width - w) // 2, (src.height - h) // 2, (src.width - w) // 2 + w, (src.height - h) // 2 + h))
            # darken slightly for text legibility
            far = Image.blend(far, Image.new("RGB", far.size, (0, 0, 0)), 0.22)
            return far, near
        except OSError:
            pass

    if env == "space":
        for _ in range(int(260)):
            x, y, r = rnd.uniform(0, w), rnd.uniform(0, h), rnd.choice([1, 1, 2, 3]) * scale * 1.6
            fd.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255))
        cx, cy, r = S(820), S(380), S(150)
        fd.ellipse((cx - r, cy - r, cx + r, cy + r), fill=hex_rgb("#FF8FAB"))
        fd.arc((cx - r * 1.8, cy - r * 0.45, cx + r * 1.8, cy + r * 0.45), 160, 380, fill=accent, width=int(S(14)))
        R = S(900)
        nd.ellipse((S(540) - R, S(2350) - R * 0.55, S(540) + R, S(2350) + R), fill=hex_rgb("#5E3BB2"))
        for _ in range(14):
            x, y, r = rnd.uniform(0, w), rnd.uniform(S(1700), S(2000)), S(rnd.uniform(20, 70))
            nd.ellipse((x - r, y - r * 0.6, x + r, y + r * 0.6), fill=hex_rgb("#4A2C99"))
    elif env == "city":
        x = 0
        while x < w:
            bw, bh = S(rnd.uniform(90, 200)), S(rnd.uniform(500, 1100))
            fd.rectangle((x, h - bh - S(300), x + bw, h), fill=mix(hex_rgb(bottom), (255, 255, 255), 0.15))
            x += bw + S(10)
        fd.ellipse((S(160), S(320), S(400), S(560)), fill=hex_rgb("#FFE29A"))
        x = -S(30)
        while x < w:
            bw, bh = S(rnd.uniform(140, 260)), S(rnd.uniform(400, 900))
            y0 = h - bh
            nd.rectangle((x, y0, x + bw, h), fill=hex_rgb("#1B1B3A"))
            for wy in range(int(y0 + S(40)), int(h - S(40)), int(S(70))):
                for wx in range(int(x + S(25)), int(x + bw - S(40)), int(S(55))):
                    if rnd.random() < 0.55:
                        nd.rectangle((wx, wy, wx + S(28), wy + S(38)), fill=hex_rgb("#FFD166"))
            x += bw + S(18)
    elif env == "nature":
        fd.ellipse((S(700), S(250), S(920), S(470)), fill=(255, 236, 160))
        for i, col in enumerate(("#9DB4C0", "#7D98A1")):
            pts = [0, h]
            for xi in range(0, 9):
                pts += [w * xi / 8, h - S(900 - i * 150) - S(rnd.uniform(0, 380))]
            pts += [w, h]
            fd.polygon(pts, fill=hex_rgb(col))
        nd.ellipse((-S(300), S(1850), S(900), S(2700)), fill=hex_rgb("#3FA34D"))
        nd.ellipse((S(400), S(1950), S(1700), S(2800)), fill=hex_rgb("#2D8A3E"))
        for tx in (S(90), S(1150), S(1270)):
            nd.rectangle((tx - S(14), S(1820), tx + S(14), S(2050)), fill=hex_rgb("#6B4226"))
            nd.ellipse((tx - S(110), S(1560), tx + S(110), S(1880)), fill=hex_rgb("#2F7D32"))
    elif env == "lab":
        step = int(S(90))
        for gx in range(0, w, step):
            fd.line((gx, 0, gx, h), fill=mix(hex_rgb(top), accent, 0.15), width=max(1, int(S(2))))
        for gy in range(0, h, step):
            fd.line((0, gy, w, gy), fill=mix(hex_rgb(top), accent, 0.15), width=max(1, int(S(2))))
        nd.rectangle((0, S(1950), w, h), fill=hex_rgb("#04202C"))
        for i in range(7):
            fx = S(80 + i * 190)
            col = rnd.choice(["#3AF2C4", "#FF6B9A", "#FFD166", "#8C7CFF"])
            nd.rectangle((fx + S(30), S(1760), fx + S(70), S(1860)), fill=(200, 230, 240, 180))
            nd.ellipse((fx, S(1830), fx + S(100), S(1950)), fill=hex_rgb(col))
    elif env == "room":
        fd.rectangle((S(620), S(380), S(1100), S(900)), fill=hex_rgb("#BEE3F8"), outline=hex_rgb("#7A4E3A"), width=int(S(22)))
        fd.line((S(860), S(380), S(860), S(900)), fill=hex_rgb("#7A4E3A"), width=int(S(14)))
        fd.rectangle((S(120), S(700), S(480), S(730)), fill=hex_rgb("#7A4E3A"))
        for i, c in enumerate(("#E76F51", "#2A9D8F", "#E9C46A", "#264653")):
            fd.rectangle((S(140 + i * 60), S(600), S(190 + i * 60), S(700)), fill=hex_rgb(c))
        nd.rectangle((0, S(1980), w, h), fill=hex_rgb("#A47148"))
        nd.rectangle((S(1100), S(1700), S(1250), S(1980)), fill=hex_rgb("#C1666B"))
        nd.ellipse((S(1060), S(1500), S(1290), S(1740)), fill=hex_rgb("#3FA34D"))
    elif env == "ocean":
        for i in range(6):
            x = S(100 + i * 230)
            fd.polygon((x, 0, x + S(120), 0, x + S(380), h, x + S(160), h), fill=mix(hex_rgb(top), (255, 255, 255), 0.08))
        nd.ellipse((-S(200), S(2050), S(800), S(2600)), fill=hex_rgb("#03045E"))
        nd.ellipse((S(600), S(2100), S(1600), S(2700)), fill=hex_rgb("#023047"))
        for sx in (S(120), S(260), S(1180), S(1320)):
            pts = []
            for yy in range(0, 12):
                pts.append((sx + S(30) * math.sin(yy * 0.9), S(2150) - yy * S(55)))
            nd.line(pts, fill=hex_rgb("#2A9D8F"), width=int(S(26)), joint="curve")
    elif env == "desert":
        fd.ellipse((S(560), S(300), S(880), S(620)), fill=(255, 240, 200))
        nd.ellipse((-S(400), S(1800), S(900), S(2700)), fill=hex_rgb("#E09F3E"))
        nd.ellipse((S(500), S(1900), S(1800), S(2800)), fill=hex_rgb("#C9733A"))
        cx = S(1200)
        nd.rounded_rectangle((cx - S(30), S(1500), cx + S(30), S(1960)), radius=S(30), fill=hex_rgb("#2D6A4F"))
        nd.rounded_rectangle((cx - S(110), S(1620), cx - S(60), S(1760)), radius=S(25), fill=hex_rgb("#2D6A4F"))
    elif env == "history":
        for i in range(5):
            cx = S(120 + i * 290)
            fd.rectangle((cx - S(45), S(600), cx + S(45), S(1700)), fill=hex_rgb("#D9C49A"))
            fd.rectangle((cx - S(70), S(560), cx + S(70), S(610)), fill=hex_rgb("#CDB68A"))
        fd.polygon((S(0), S(560), S(700), S(250), S(1400), S(560)), fill=hex_rgb("#CDB68A"))
        nd.rectangle((0, S(1980), w, h), fill=hex_rgb("#8C6A43"))
    else:  # abstract
        blobs = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        bd = ImageDraw.Draw(blobs)
        cols = [brand.get("primary", "#7C5CFF"), brand.get("secondary", "#00D1B2"), brand.get("accent", "#FFD166")]
        for i in range(6):
            r = S(rnd.uniform(220, 420))
            x, y = rnd.uniform(0, w), rnd.uniform(0, h)
            bd.ellipse((x - r, y - r, x + r, y + r), fill=(*hex_rgb(cols[i % 3]), 120))
        blobs = blobs.filter(ImageFilter.GaussianBlur(S(90)))
        far.paste(blobs, (0, 0), blobs)
        for _ in range(10):
            x, y, r = rnd.uniform(0, w), rnd.uniform(0, h), S(rnd.uniform(18, 46))
            if rnd.random() < 0.5:
                nd.ellipse((x - r, y - r, x + r, y + r), outline=(255, 255, 255, 90), width=max(1, int(S(6))))
            else:
                nd.regular_polygon((x, y, r), 3, rotation=rnd.uniform(0, 360), outline=(255, 255, 255, 90), width=max(1, int(S(6))))
    return far, near


class Camera:
    """Per-scene camera path → (zoom, pan_x, pan_y, rotation_deg) for time ``u`` in [0,1]."""

    def __init__(self, kind: str):
        self.kind = kind

    def at(self, u: float, t: float) -> tuple[float, float, float]:
        k = self.kind
        e = 3 * u * u - 2 * u * u * u
        z, px, py = 1.0, 0.0, 0.0
        if k == "zoom_in":
            z = 1.0 + 0.12 * e
        elif k == "zoom_out":
            z = 1.12 - 0.12 * e
        elif k == "push_in":
            z = 1.0 + 0.22 * e
        elif k == "pan_left":
            px, z = 0.08 - 0.16 * e, 1.06
        elif k == "pan_right":
            px, z = -0.08 + 0.16 * e, 1.06
        elif k == "tilt_up":
            py, z = 0.07 - 0.14 * e, 1.06
        elif k == "shake":
            z = 1.05
            amp = 0.012 * max(0.0, 1 - u * 1.5)
            px, py = amp * math.sin(t * 61), amp * math.cos(t * 47)
        # constant subtle drift so frames never look frozen
        px += 0.004 * math.sin(t * 0.8)
        py += 0.003 * math.cos(t * 0.6)
        return z, px, py


def view(layer: Image.Image, zoom: float, px: float, py: float, depth: float, out_size: tuple[int, int]) -> Image.Image:
    """Crop a parallax layer for the current camera. ``depth`` 0=far (moves less) … 1=near."""
    ow, oh = out_size
    eff_zoom = 1 + (zoom - 1) * (0.5 + 0.5 * depth)
    cw, ch = ow / eff_zoom, oh / eff_zoom
    cx = layer.width / 2 + px * ow * (0.4 + 0.8 * depth)
    cy = layer.height / 2 + py * oh * (0.4 + 0.8 * depth)
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    return layer.resize(out_size, Image.BILINEAR, box=box)
