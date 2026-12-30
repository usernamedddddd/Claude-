"""Render a MindsetShort: moody 2D scenes, a glowing hero, labelled struggles, one line per beat, music only."""
from __future__ import annotations

import json
import math
import random
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from ..render.audio import generate_music, write_wav
from ..render.canvas import ease_out_cubic, font
from ..render.compositor import encode_frames
from .figure import draw_figure, glow_figure, skeleton
from .models import MIN_SECONDS, MindsetShort

W, H, FPS = 1080, 1920, 30
GROUND = 1430
HERO_H = 470
HERO_X = 430
FADE = 0.35
PALETTE = {  # sky top, sky bottom, light colour
    "void": ((8, 10, 18), (24, 28, 44), (120, 150, 220)),
    "road": ((10, 12, 22), (40, 44, 62), (150, 170, 230)),
    "stairs": ((12, 10, 22), (44, 36, 64), (190, 150, 255)),
    "bedroom": ((10, 12, 26), (30, 34, 58), (255, 170, 110)),
    "office": ((14, 16, 20), (40, 44, 48), (230, 220, 160)),
    "arena": ((6, 8, 16), (30, 34, 52), (240, 240, 255)),
    "cliff": ((14, 12, 26), (70, 56, 84), (255, 160, 120)),
    "city": ((8, 10, 24), (36, 32, 60), (255, 120, 170)),
    "storm": ((6, 8, 12), (30, 34, 40), (170, 200, 255)),
}
GRAY = (92, 96, 110)
HILITE = (64, 224, 208)  # teal: the *keyword* the viewer must read first


def _grad(top, bot) -> Image.Image:
    y = np.linspace(0, 1, H)[:, None, None]
    a = np.array(top)[None, None] * (1 - y) + np.array(bot)[None, None] * y
    return Image.fromarray(np.repeat(a, W, axis=1).astype(np.uint8))


def _glow_spot(img: Image.Image, xy, r: int, col, a: int) -> None:
    layer = Image.new("RGBA", (W // 4, H // 4), col + (0,))
    d = ImageDraw.Draw(layer)
    x, y = xy[0] // 4, xy[1] // 4
    d.ellipse((x - r // 4, y - r // 4, x + r // 4, y + r // 4), fill=col + (a,))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(r // 10)).resize((W, H), Image.BILINEAR))


@lru_cache(maxsize=12)
def _scene(name: str, seed: int) -> Image.Image:
    top, bot, light = PALETTE[name]
    img = _grad(top, bot).convert("RGBA")
    rng = random.Random(seed)
    d = ImageDraw.Draw(img)
    far, mid = tuple(min(255, c + 12) for c in top), tuple(c + 6 for c in bot)
    if name in ("city", "road", "storm", "void"):
        x = 0
        while x < W:  # skyline far layer
            w, h = rng.randint(60, 150), rng.randint(120, 520) if name == "city" else rng.randint(40, 200)
            d.rectangle((x, GROUND - 260 - h, x + w, GROUND), fill=far)
            if name == "city":
                for wy in range(GROUND - 240 - h, GROUND - 260, 34):
                    for wx in range(x + 10, x + w - 14, 26):
                        if rng.random() < 0.18:
                            d.rectangle((wx, wy, wx + 10, wy + 14), fill=(230, 190, 120, 255))
            x += w + rng.randint(4, 30)
    if name == "stairs":
        for k in range(9):
            sx, sy = 520 + k * 70, GROUND - k * 90
            d.rectangle((sx, sy - 90, W, sy), fill=mid, outline=tuple(c + 20 for c in bot), width=3)
    if name == "bedroom":
        d.rectangle((640, 520, 900, 820), fill=(18, 22, 40), outline=(70, 76, 110), width=8)  # window
        d.line((770, 520, 770, 820), fill=(70, 76, 110), width=6)
        d.line((640, 670, 900, 670), fill=(70, 76, 110), width=6)
        d.ellipse((800, 560, 850, 610), fill=(220, 225, 240))  # moon
        d.rounded_rectangle((560, GROUND - 120, 1060, GROUND), 18, fill=(50, 46, 80))  # bed
        d.rounded_rectangle((580, GROUND - 160, 720, GROUND - 110), 20, fill=(150, 150, 190))
        _glow_spot(img, (180, 900), 500, light, 70)  # lamp
    if name == "office":
        for row in range(3):
            y = GROUND - 330 + row * 120
            for col in range(6):
                x = 60 + col * 170 + row * 30
                d.rectangle((x, y, x + 120, y + 14), fill=(60, 64, 72))
                d.rectangle((x + 30, y - 70, x + 90, y - 6), fill=(36, 40, 46), outline=(140, 150, 120), width=3)
        for x in range(80, W, 200):
            d.rectangle((x, 140, x + 120, 150), fill=(240, 236, 190))
    if name == "arena":
        for row in range(14):  # crowd in the stands
            y = 420 + row * 46
            for x in range(-20, W + 20, 26):
                c = 26 + rng.randint(0, 34)
                x += rng.randint(-8, 8)
                d.ellipse((x + 3, y, x + 17, y + 14), fill=(c, c, c + 14))  # head
                d.rounded_rectangle((x - 2, y + 14, x + 22, y + 40), 8, fill=(c - 6, c - 6, c + 6))  # shoulders
        for x in (140, 540, 940):
            _glow_spot(img, (x, 300), 220, light, 80)
        for k in range(1, 5):  # running lanes
            d.line((0, GROUND - 60 + k * 70, W, GROUND - 60 + k * 70), fill=(200, 200, 220, 120), width=3)
    if name == "cliff":
        d.polygon([(0, GROUND), (760, GROUND), (720, H), (0, H)], fill=(20, 18, 30))
        _glow_spot(img, (900, GROUND - 120), 700, light, 140)  # sunrise past the edge
    if name == "storm":
        for _ in range(9):
            x, y = rng.randint(-200, W), rng.randint(80, 520)
            d.ellipse((x, y, x + rng.randint(300, 600), y + rng.randint(120, 220)), fill=(24, 28, 34))
    _glow_spot(img, (HERO_X, GROUND - 260), 900, light, 55)  # rim light behind the hero
    d = ImageDraw.Draw(img)
    floor = tuple(max(0, c - 6) for c in bot)
    if name != "cliff":
        d.rectangle((0, GROUND, W, H), fill=floor)
    d.line((0, GROUND, W if name != "cliff" else 760, GROUND), fill=tuple(c + 40 for c in bot), width=4)
    return img


def backdrop(short: MindsetShort, i: int) -> Image.Image:
    return _scene(short.beats[i].scene, i % 3)


def _crowd(d, t, n, x0, x1, act, scale, seed, flip=True, col=GRAY):
    rng = random.Random(seed)
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n + rng.uniform(-30, 30)
        y = GROUND + rng.uniform(-30, 40) * (1 if scale < 1 else 0)
        h = HERO_H * scale * rng.uniform(0.9, 1.05)
        draw_figure(d, skeleton(act, t + k * 0.37), x, y, h, col, flip=flip)


def _label(img: Image.Image, text: str, xy, size: int = 58, alpha: int = 235) -> None:
    if not text:
        return
    f = font("Inter-Black", size)
    d = ImageDraw.Draw(img)
    w = d.textlength(text.upper(), font=f)
    d.text((xy[0] - w / 2 + 3, xy[1] + 3), text.upper(), font=f, fill=(0, 0, 0, alpha // 2))
    d.text((xy[0] - w / 2, xy[1]), text.upper(), font=f, fill=(255, 255, 255, alpha))


def _foe(img: Image.Image, b, t: float) -> None:
    d = ImageDraw.Draw(img)
    lab = b.foe_label
    if b.foe == "crowd":  # everyone walks the other way
        off = (t * 90) % 140
        _crowd(d, t, 7, 120 - off, W + 140 - off, "walk", 0.82, 7)
        _label(img, lab, (W // 2, GROUND - HERO_H - 160))
    elif b.foe == "wall":
        x = HERO_X + 190
        d.rectangle((x, 380, W, GROUND), fill=(36, 38, 50), outline=(80, 84, 100), width=6)
        for y in range(420, GROUND, 70):
            for xx in range(x + (35 if (y // 70) % 2 else 0), W, 140):
                d.rectangle((xx, y, xx + 130, y + 60), outline=(56, 58, 72), width=3)
        _label(img, lab, (x + (W - x) // 2, 820))
    elif b.foe == "shadow":
        sx = W - 260 + 10 * math.sin(t)
        draw_figure(d, skeleton("stand", t), sx, GROUND, HERO_H * 1.6, (14, 14, 20), flip=True)
        hy = GROUND - HERO_H * 1.6 * 0.93
        for ex in (-18, 14):
            d.ellipse((sx + ex - 7, hy - 6, sx + ex + 7, hy + 6), fill=(230, 40, 50))
        _label(img, lab, (sx, hy - 170))
    elif b.foe == "rope":
        j = skeleton("pull", t)
        hand = (HERO_X + j["hand_l"][0] * HERO_H, GROUND + j["hand_l"][1] * HERO_H)
        d.line([hand, (W + 20, hand[1] + 30)], fill=(170, 140, 100), width=9)
        _crowd(d, t, 3, W - 330, W - 20, "pull", 0.9, 3, flip=True)
        _label(img, lab, (W - 270, GROUND - HERO_H - 120))
    elif b.foe == "boulder":
        cx, cy, r = HERO_X + 330, GROUND - 230, 230
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(58, 56, 66), outline=(96, 94, 110), width=6)
        _label(img, lab, (cx, cy - 20))
    elif b.foe == "gate":
        x = HERO_X + 240
        d.rectangle((x, 520, x + 60, GROUND), fill=(40, 40, 52))
        d.rectangle((W - 80, 520, W, GROUND), fill=(40, 40, 52))
        for bx in range(x + 80, W - 80, 60):
            d.line((bx, 560, bx, GROUND), fill=(70, 72, 86), width=10)
        _label(img, lab, ((x + W) // 2, 460))
    elif b.foe == "rivals":
        _crowd(d, t, 3, 640, W - 40, "run", 0.85, 11, flip=False, col=(26, 28, 36))
        _label(img, lab, (840, GROUND - HERO_H - 120))
    elif b.foe == "chains":
        j = skeleton(b.action, t)
        foot = (HERO_X + j["foot_l"][0] * HERO_H, GROUND + j["foot_l"][1] * HERO_H)
        anchor = (HERO_X - 260, GROUND + 40)
        for k in range(9):
            u = k / 8
            x = foot[0] + (anchor[0] - foot[0]) * u
            y = foot[1] + (anchor[1] - foot[1]) * u + 40 * math.sin(u * math.pi)
            d.ellipse((x - 16, y - 10, x + 16, y + 10), outline=(150, 150, 165), width=6)
        _label(img, lab, (anchor[0] + 60, GROUND + 90))


def _floating(img: Image.Image, labels: list[str], t: float) -> None:
    for k, w in enumerate(labels):
        x = HERO_X + (-170, 190, -60, 250)[k] + 20 * math.sin(t * 0.8 + k)
        y = GROUND - HERO_H - (140, 200, 280, 330)[k] + 12 * math.sin(t * 1.1 + k * 2)
        a = int(200 * min(1.0, max(0.0, (t - 0.4 - k * 0.25) / 0.5)))
        _label(img, w, (x, y), 50, a)


def _headline(img: Image.Image, text: str, t: float, instant: bool = False) -> None:
    words = text.split()
    f = font("Inter-Black", 74)
    d = ImageDraw.Draw(img)
    lines, cur = [], ""
    for w in words:  # wrap to 920 px
        nxt = f"{cur} {w}".strip()
        if d.textlength(nxt.replace("*", ""), font=f) > 920 and cur:
            lines.append(cur)
            cur = w
        else:
            cur = nxt
    lines.append(cur)
    shown = len(words) if instant else int(min(len(words), t / 0.22 + 1))  # words appear one at a time
    i = 0
    for n, line in enumerate(lines):
        y = 230 + n * 92
        x = (W - d.textlength(line.replace("*", ""), font=f)) / 2
        for w in line.split():
            key = w.startswith("*") or w.rstrip(".,!?").endswith("*")
            w = w.replace("*", "")
            if i < shown:
                k = 1.0 if instant else ease_out_cubic(min(1.0, (t - i * 0.22) / 0.25))
                col = HILITE if key else (255, 255, 255)
                d.text((x + 4, y + 4 + 20 * (1 - k)), w, font=f, fill=(0, 0, 0, int(140 * k)))
                d.text((x, y + 20 * (1 - k)), w, font=f, fill=col + (int(255 * k),))
            x += d.textlength(w + " ", font=f)
            i += 1


@lru_cache(maxsize=1)
def _vignette() -> Image.Image:
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H * 0.55) / (H * 0.62)) ** 2)
    a = (np.clip(r - 0.55, 0, 1) * 330).clip(0, 210).astype(np.uint8)
    v = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    v.putalpha(Image.fromarray(a))
    return v


def draw_frame(short: MindsetShort, i: int, bg: Image.Image, t_in_beat: float, t: float) -> Image.Image:
    b = short.beats[i]
    img = bg.copy()
    d = ImageDraw.Draw(img)
    if b.action in ("walk", "run"):  # scrolling floor marks sell forward motion
        sp = 260 if b.action == "walk" else 620
        for k in range(8):
            x = W - ((t * sp + k * 170) % (W + 200))
            d.line((x, GROUND + 60, x + 90, GROUND + 60), fill=(255, 255, 255, 40), width=4)
    _foe(img, b, t)
    prog = min(1.0, t_in_beat / max(0.1, b.seconds - 1.0))
    spr, (ax, ay) = glow_figure(skeleton(b.action, t, prog), HERO_H)
    hx, hy = HERO_X, GROUND
    if b.scene == "stairs" and b.action == "climb":  # step up the flight one stair at a time
        k = int(prog * 6) - 1  # six stairs: higher ones are at the edge of the frame
        if k >= 0:
            hx, hy = 520 + k * 70 + 35, GROUND - (k + 1) * 90
    img.alpha_composite(spr, (int(hx - ax), int(hy - ay)))
    _floating(img, b.labels, t_in_beat)
    img.alpha_composite(_vignette())
    _headline(img, b.text, t_in_beat, instant=i == 0)  # the hook line is on screen from frame one
    z = 1.0 + 0.05 * (t_in_beat / b.seconds)  # slow push-in
    if z > 1.001:
        cw, ch = int(W / z), int(H / z)
        img = img.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H))
    return img


def frames(short: MindsetShort):
    starts = np.cumsum([0] + [b.seconds for b in short.beats])
    n = int(starts[-1] * FPS)
    prev = None
    for f in range(n):
        t = f / FPS
        i = int(np.searchsorted(starts, t, side="right") - 1)
        img = draw_frame(short, i, backdrop(short, i), t - starts[i], t).convert("RGB")
        if i > 0 and t - starts[i] < FADE and prev is not None:  # crossfade from the last frame of the beat before
            img = Image.blend(prev, img, (t - starts[i]) / FADE)
        elif i + 1 < len(short.beats) and starts[i + 1] - t <= 1 / FPS + 1e-6:
            prev = img
        if t > starts[-1] - 0.6:  # fade out the end
            img = Image.blend(img, Image.new("RGB", (W, H)), (t - (starts[-1] - 0.6)) / 0.6)
        yield img


def _probe(path: Path) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height",
                          "-of", "json", str(path)], capture_output=True, text=True).stdout
    j = json.loads(out)
    s = j["streams"][0]
    return {"width": s["width"], "height": s["height"], "duration": round(float(j["format"]["duration"]), 2)}


def qa_checks(info: dict) -> list[str]:
    failed = [] if (info["width"], info["height"]) == (W, H) else ["size"]
    return failed + ([] if MIN_SECONDS <= info["duration"] <= 120 else ["duration"])


def produce_mindset(script_path: str, out_root: Path) -> dict:
    short = MindsetShort.model_validate_json(Path(script_path).read_text())
    d = out_root / short.slug
    d.mkdir(parents=True, exist_ok=True)
    wav = d / "music.wav"
    write_wav(wav, generate_music(short.music_mood, short.seconds + 1, seed=len(short.slug)) * 0.9)
    out = d / f"{short.slug}.mp4"
    encode_frames(frames(short), int(short.seconds * FPS), (W, H), FPS, out, audio_path=wav, crf=24)  # flat art: half the size, same look
    info = _probe(out)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "2.5", "-i", str(out), "-frames:v", "1",
                    str(d / "thumb.jpg")], check=True)
    failed = qa_checks(info)
    res = {"slug": short.slug, "video": str(out), "thumb": str(d / "thumb.jpg"), **info, "qa_passed": not failed,
           "failed_checks": failed}
    (d / "result.json").write_text(json.dumps(res, indent=1))
    return res
