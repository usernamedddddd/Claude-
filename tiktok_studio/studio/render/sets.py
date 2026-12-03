"""Story-bible sets and props for the cinematic style.

Each story names its own locations (``Script.sets``): a kind, a palette, a time of day and props.
``draw_set`` paints the new location kinds; ``dress_set`` adds props and the time-of-day grade to
any set (old kinds included). Coordinates are design px (1080x1920), multiplied by ``k``.
"""
from __future__ import annotations

import math

from PIL import Image, ImageDraw, ImageFilter

FLOOR_Y = 1250
GROUND_Y = 1330
W, H = 1080, 1920

# kind -> default (wall, floor, accent)
KINDS = {
    "apartment": ((54, 44, 64), (42, 31, 29), (255, 196, 120)),
    "restaurant": ((72, 36, 32), (38, 25, 23), (255, 180, 90)),
    "school": ((52, 72, 70), (62, 57, 50), (240, 220, 120)),
    "mall": ((58, 56, 82), (78, 76, 92), (120, 220, 255)),
    "parking_lot": ((16, 18, 30), (34, 34, 40), (255, 200, 90)),
    "car_interior": ((20, 22, 30), (12, 12, 16), (120, 200, 255)),
    "police_station": ((40, 50, 66), (34, 36, 42), (110, 170, 255)),
    "hospital": ((70, 96, 100), (54, 66, 70), (160, 255, 220)),
}
OUTDOOR = {"parking_lot", "street", "skyline", "house", "outdoor", "space", "void"}
SKY = {"day": ((120, 170, 225), (215, 232, 248)), "dusk": ((60, 44, 96), (255, 150, 92)),
       "night": ((10, 14, 34), (32, 38, 74)), "neon": ((28, 10, 52), (130, 34, 130))}
GRADE = {"day": ((255, 240, 220), 0.06), "dusk": ((255, 150, 90), 0.10), "night": ((20, 30, 80), 0.14), "neon": ((210, 40, 210), 0.12)}
# where background props stand along the floor (design px x), in order
SLOTS = [170, 905, 360, 720, 540]
GLOWING = {"lamp", "tv", "laptop", "phone"}
HAND_PROPS = {"phone", "money", "documents", "keys", "food", "laptop", "backpack"}  # carried; drawn in the foreground, not the set


def rgb(value, default):
    """'#RRGGBB' → tuple; anything else → default (bible colours come from the script: never trust them)."""
    v = str(value or "").lstrip("#")
    if len(v) == 6:
        try:
            return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))
        except ValueError:
            pass
    return default


def palette(kind: str, spec: dict):
    wall, floor, accent = KINDS.get(kind, KINDS["apartment"])
    return rgb(spec.get("wall"), wall), rgb(spec.get("floor"), floor), rgb(spec.get("accent"), accent)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def grad(w, h, stops):
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        p = y / max(1, h - 1)
        for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
            if p0 <= p <= p1:
                d.line((0, y, w, y), fill=mix(c0, c1, (p - p0) / max(1e-6, p1 - p0)))
                break
    return img


def glow(img, cx, cy, rx, ry, col, alpha):
    w, h = img.size
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=int(255 * alpha))
    m = m.filter(ImageFilter.GaussianBlur(max(2, rx * 0.35)))
    img.paste(Image.new(img.mode, (w, h), col if img.mode == "RGB" else (*col, 255)), (0, 0), m)


def _window(img, d, x0, y0, x1, y1, k, time):
    top, bot = SKY.get(time, SKY["night"])
    sky = grad(int((x1 - x0) * k), int((y1 - y0) * k), [(0, top), (1, bot)])
    img.paste(sky, (int(x0 * k), int(y0 * k)))
    if time in ("night", "neon"):
        d.ellipse([v * k for v in (x1 - 70, y0 + 30, x1 - 30, y0 + 70)], fill=(236, 232, 210))
    d.rectangle([v * k for v in (x0, y0, x1, y1)], outline=(30, 28, 36), width=int(12 * k))
    d.line([v * k for v in ((x0 + x1) / 2, y0, (x0 + x1) / 2, y1)], fill=(30, 28, 36), width=int(8 * k))


def draw_set(kind: str, w: int, h: int, k: float, spec: dict, rnd) -> Image.Image:
    """Paint one of the new location kinds at pixel size (w, h)."""
    wall, floor, accent = palette(kind, spec)
    time = spec.get("time") or "night"
    P = lambda *v: [x * k for x in v]  # noqa: E731
    if kind == "parking_lot":
        top, bot = SKY.get(time, SKY["night"])
        img = grad(w, h, [(0, top), (GROUND_Y / H, bot), (GROUND_Y / H + 0.001, floor), (1, mix(floor, (0, 0, 0), 0.5))])
        d = ImageDraw.Draw(img)
        for x in (60, 420, 780):  # concrete deck pillars and the slab above
            d.rectangle(P(x, 380, x + 70, GROUND_Y), fill=mix(wall, (90, 90, 100), 0.5))
        d.rectangle(P(0, 330, W, 400), fill=mix(wall, (80, 80, 92), 0.55))
        for i in range(7):
            x = 40 + i * 170
            d.polygon(P(x, GROUND_Y + 40, x + 10, GROUND_Y + 40, x - 60 + 10, H, x - 60, H), fill=(210, 206, 180))
        for lx in (250, 830):
            glow(img, lx * k, 420 * k, 160 * k, 120 * k, accent, 0.5)
            ImageDraw.Draw(img).rectangle(P(lx - 40, 400, lx + 40, 416), fill=(255, 236, 200))
        return img
    if kind == "car_interior":
        top, bot = SKY.get(time, SKY["night"])
        img = grad(w, h, [(0, wall), (1, floor)])
        d = ImageDraw.Draw(img)
        sky = grad(int(980 * k), int(520 * k), [(0, top), (1, bot)])
        img.paste(sky, (int(50 * k), int(260 * k)))
        d = ImageDraw.Draw(img)
        d.polygon(P(380, 780, 700, 780, 1030, 780, 50, 780), fill=(30, 30, 36))
        d.polygon(P(500, 780, 580, 780, 760, 780, 320, 780), fill=(40, 40, 48))
        for i in range(4):  # road lines rushing toward the windshield
            y = 640 + i * 36
            d.rectangle(P(532, y, 548, y + 14 + i * 4), fill=(220, 210, 150))
        d.rounded_rectangle(P(440, 300, 640, 350), radius=12 * k, fill=(16, 16, 20))  # rear-view mirror
        d.line(P(40, 250, 1040, 250), fill=(16, 16, 22), width=int(30 * k))
        return img
    img = grad(w, h, [(0, mix(wall, (0, 0, 0), 0.45)), (FLOOR_Y / H, wall), (FLOOR_Y / H + 0.001, floor), (1, mix(floor, (0, 0, 0), 0.6))])
    glow(img, 540 * k, 700 * k, 520 * k, 520 * k, mix(wall, accent, 0.35), 0.35)
    d = ImageDraw.Draw(img)
    d.line(P(0, FLOOR_Y, W, FLOOR_Y), fill=mix(floor, (255, 255, 255), 0.12), width=int(3 * k))
    d.rectangle(P(0, FLOOR_Y - 26, W, FLOOR_Y), fill=mix(wall, (0, 0, 0), 0.35))  # baseboard
    if kind == "apartment":
        _window(img, d, 90, 330, 420, 760, k, time)
        d = ImageDraw.Draw(img)
        d.rectangle(P(760, 640, 950, FLOOR_Y), fill=mix(wall, (0, 0, 0), 0.5))
        d.ellipse(P(912, 940, 930, 958), fill=accent)
        d.rounded_rectangle(P(560, 380, 700, 520), radius=6 * k, outline=accent, width=int(6 * k))
        d.rounded_rectangle(P(70, 1060, 460, 1200), radius=30 * k, fill=mix(wall, accent, 0.25))
        d.rounded_rectangle(P(50, 1000, 120, 1210), radius=24 * k, fill=mix(wall, accent, 0.2))
    elif kind == "restaurant":
        d.rectangle(P(0, 1000, W, 1110), fill=mix(wall, (0, 0, 0), 0.4))  # booth backs
        for x in (180, 540, 900):
            d.line(P(x, 0, x, 300), fill=(20, 16, 16), width=int(4 * k))
            d.chord(P(x - 70, 260, x + 70, 360), 180, 360, fill=mix(accent, (0, 0, 0), 0.3))
            glow(img, x * k, 360 * k, 160 * k, 140 * k, accent, 0.45)
            d = ImageDraw.Draw(img)
        d.rounded_rectangle(P(360, 470, 720, 700), radius=10 * k, fill=(22, 20, 18), outline=accent, width=int(4 * k))
        for i in range(4):
            d.line(P(400, 520 + i * 44, 560 + (i * 37) % 120, 520 + i * 44), fill=(230, 220, 200), width=int(6 * k))
    elif kind == "school":
        d.rectangle(P(70, 360, 600, 720), fill=(26, 52, 40), outline=(120, 90, 60), width=int(14 * k))
        for i in range(3):
            d.line(P(120, 430 + i * 70, 300 + i * 70, 430 + i * 70), fill=(220, 225, 215), width=int(5 * k))
        for i in range(5):  # lockers
            x = 700 + i * 76
            d.rectangle(P(x, 560, x + 70, FLOOR_Y - 26), fill=mix(accent, wall, 0.55), outline=(30, 34, 36), width=int(4 * k))
            for j in range(3):
                d.line(P(x + 18, 600 + j * 14, x + 52, 600 + j * 14), fill=(30, 34, 36), width=int(3 * k))
    elif kind == "mall":
        for i, x in enumerate((40, 400, 760)):
            d.rectangle(P(x, 420, x + 300, FLOOR_Y - 26), fill=mix(wall, (255, 240, 220), 0.25), outline=(30, 30, 40), width=int(8 * k))
            d.rectangle(P(x, 340, x + 300, 410), fill=mix(accent, (0, 0, 0), 0.15 * i))
            glow(img, (x + 150) * k, 800 * k, 170 * k, 260 * k, (255, 240, 220), 0.25)
            d = ImageDraw.Draw(img)
        d.line(P(0, 260, W, 260), fill=(200, 210, 230), width=int(6 * k))
        d.line(P(0, 300, W, 300), fill=(120, 130, 150), width=int(3 * k))
    elif kind == "police_station":
        d.rectangle(P(100, 300, 560, 700), fill=mix(wall, (190, 200, 230), 0.35))
        for y in range(310, 700, 20):  # blinds
            d.line(P(100, y, 560, y), fill=mix(wall, (0, 0, 0), 0.3), width=int(8 * k))
        d.ellipse(P(700, 330, 900, 530), fill=mix(accent, wall, 0.4), outline=(220, 200, 120), width=int(10 * k))
        d.polygon(P(800, 370, 840, 450, 800, 500, 760, 450), fill=(220, 200, 120))
        d.rectangle(P(640, 620, 980, 860), fill=(120, 90, 60))  # notice board
        for i in range(5):
            x, y = 660 + (i * 63) % 300, 640 + (i * 47) % 180
            d.rectangle(P(x, y, x + 60, y + 70), fill=(235, 232, 220))
    elif kind == "hospital":
        d.line(P(40, 300, 1040, 300), fill=(180, 190, 196), width=int(8 * k))
        for x in range(60, 400, 34):  # curtain folds
            d.rectangle(P(x, 310, x + 30, 1100), fill=mix(accent, wall, 0.65 if (x // 34) % 2 else 0.55))
        d.rounded_rectangle(P(620, 420, 900, 620), radius=12 * k, fill=(12, 18, 20))
        pts = [(640 + i * 13, 520 - (60 if i % 7 == 3 else 0) + (20 if i % 7 == 4 else 0)) for i in range(20)]
        d.line([v * k for p in pts for v in p], fill=accent, width=int(5 * k))
        d.line(P(960, 360, 960, FLOOR_Y), fill=(170, 176, 180), width=int(6 * k))
        d.rounded_rectangle(P(930, 380, 990, 460), radius=10 * k, fill=(200, 230, 240))
    return img


# ---- props -------------------------------------------------------------------
def draw_prop(img, name: str, x: float, y: float, k: float, accent, time: str = "night", scale: float = 1.0):
    """Draw a prop standing on (x, y) design px; ``scale`` enlarges hand/focus props."""
    q = k * scale
    P = lambda *v: [(x + v[i]) * k if i % 2 == 0 else (y + v[i]) * k for i in range(len(v))]  # noqa: E731
    S = lambda *v: [(x * k + v[i] * q) if i % 2 == 0 else (y * k + v[i] * q) for i in range(len(v))]  # noqa: E731
    if name in GLOWING:
        cy = {"lamp": -260, "tv": -200, "laptop": -90, "phone": -60}[name]
        glow(img, x * k, y * k + cy * q, 200 * q, 160 * q, accent, 0.35)
    d = ImageDraw.Draw(img)
    dark = (18, 18, 24)
    if name == "phone":
        d.rounded_rectangle(S(-34, -120, 34, 0), radius=12 * q, fill=dark)
        d.rounded_rectangle(S(-28, -112, 28, -8), radius=8 * q, fill=mix(accent, (255, 255, 255), 0.4))
    elif name == "laptop":
        d.rectangle(S(-90, -130, 90, -20), fill=dark)
        d.rectangle(S(-80, -122, 80, -28), fill=mix(accent, (255, 255, 255), 0.3))
        d.polygon(S(-110, -20, 110, -20, 120, 0, -120, 0), fill=(60, 60, 70))
    elif name == "door":
        d.rectangle(P(-95, -400, 95, 0), fill=(30, 24, 22), outline=(16, 12, 12), width=int(6 * k))
        d.ellipse(P(55, -210, 75, -190), fill=accent)
    elif name == "window":
        _window(img, d, x - 120, y - 720, x + 120, y - 420, k, time)
    elif name == "bed":
        d.rounded_rectangle(P(-230, -150, 230, -40), radius=20 * k, fill=(70, 60, 96))
        d.rounded_rectangle(P(-230, -190, -100, -140), radius=20 * k, fill=(214, 210, 228))
        d.rectangle(P(-240, -260, -210, 0), fill=(44, 34, 40))
    elif name in ("desk", "table"):
        if name == "desk":
            d.rectangle(P(-160, -170, 160, -146), fill=(84, 64, 50))
            for lx in (-150, 130):
                d.rectangle(P(lx, -146, lx + 20, 0), fill=(60, 44, 36))
        else:
            d.ellipse(P(-130, -170, 130, -140), fill=(230, 222, 206))
            d.rectangle(P(-10, -150, 10, 0), fill=(40, 34, 30))
    elif name == "car":
        body = mix(accent, (30, 30, 40), 0.6)
        d.rounded_rectangle(P(-200, -130, 200, -30), radius=30 * k, fill=body)
        d.polygon(P(-120, -130, -70, -200, 90, -200, 140, -130), fill=body)
        d.polygon(P(-100, -134, -62, -188, 80, -188, 118, -134), fill=(90, 120, 160))
        for wx in (-120, 120):
            d.ellipse(P(wx - 38, -70, wx + 38, 6), fill=dark)
        d.ellipse(P(178, -110, 200, -90), fill=(255, 240, 200))
    elif name == "shelf":
        d.rectangle(P(-110, -320, 110, 0), outline=(70, 52, 40), width=int(10 * k))
        for j, sy in enumerate((-230, -140, -50)):
            d.line(P(-110, sy + 40, 110, sy + 40), fill=(70, 52, 40), width=int(8 * k))
            for b in range(6):
                col = [(180, 70, 60), (60, 110, 160), (200, 170, 80), (90, 150, 100)][(b + j) % 4]
                d.rectangle(P(-96 + b * 32, sy - 10 + (b % 2) * 8, -72 + b * 32, sy + 36), fill=col)
    elif name == "lamp":
        d.line(P(0, 0, 0, -250), fill=(50, 46, 50), width=int(8 * k))
        d.polygon(P(-50, -250, 50, -250, 30, -320, -30, -320), fill=mix(accent, (255, 255, 255), 0.4))
    elif name == "money":
        for i in range(4):
            d.rectangle(S(-60, -24 - i * 18, 60, -8 - i * 18), fill=(90, 160, 90), outline=(50, 100, 50), width=max(1, int(3 * q)))
    elif name == "documents":
        for i, dx in enumerate((-30, 0, 30)):
            d.polygon(S(dx - 50, -10 - i * 6, dx + 40, -16 - i * 6, dx + 50, -130 - i * 6, dx - 40, -124 - i * 6), fill=(236, 232, 222))
        for j in range(4):
            d.line(S(-20, -100 + j * 20, 50, -104 + j * 20), fill=(120, 120, 130), width=max(1, int(3 * q)))
    elif name == "keys":
        d.ellipse(S(-24, -60, 24, -12), outline=(220, 190, 90), width=max(1, int(6 * q)))
        d.line(S(10, -30, 60, 0), fill=(220, 190, 90), width=max(1, int(10 * q)))
        d.line(S(-6, -20, 20, 30), fill=(200, 200, 210), width=max(1, int(10 * q)))
    elif name == "backpack":
        d.rounded_rectangle(S(-60, -170, 60, 0), radius=30 * q, fill=mix(accent, (40, 40, 60), 0.5))
        d.rounded_rectangle(S(-40, -80, 40, -20), radius=14 * q, fill=mix(accent, (20, 20, 30), 0.7))
    elif name == "food":
        d.ellipse(S(-80, -30, 80, 0), fill=(236, 232, 222))
        d.chord(S(-50, -90, 50, -30), 180, 360, fill=(200, 140, 70))
        d.rectangle(S(-50, -52, 50, -40), fill=(90, 160, 80))
        d.rectangle(S(-50, -40, 50, -30), fill=(120, 70, 50))
    elif name == "tv":
        d.rectangle(P(-140, -300, 140, -130), fill=dark)
        d.rectangle(P(-128, -290, 128, -140), fill=mix(accent, (255, 255, 255), 0.25))
        d.rectangle(P(-12, -130, 12, -60), fill=dark)
        d.rectangle(P(-90, -60, 90, 0), fill=(50, 40, 36))
    elif name == "plant":
        d.polygon(P(-40, -90, 40, -90, 30, 0, -30, 0), fill=(150, 90, 60))
        for a in range(-60, 61, 30):
            r = math.radians(a - 90)
            d.ellipse(P(math.cos(r) * 70 - 22, -90 + math.sin(r) * 110 - 40, math.cos(r) * 70 + 22, -90 + math.sin(r) * 110 + 40),
                      fill=(70, 140, 80))


def dress_set(img: Image.Image, kind: str, k: float, spec: dict) -> Image.Image:
    """Props in floor slots plus the time-of-day grade, on any set."""
    _, _, accent = palette(kind, spec)
    time = spec.get("time") or "night"
    floor = GROUND_Y if kind in OUTDOOR else FLOOR_Y
    for name, x in zip([p for p in spec.get("props") or [] if p not in HAND_PROPS], SLOTS):
        draw_prop(img, name, x, floor + (30 if name == "car" else 0), k, accent, time)
    col, a = GRADE.get(time, GRADE["night"])
    return Image.blend(img, Image.new("RGB", img.size, col), a)
