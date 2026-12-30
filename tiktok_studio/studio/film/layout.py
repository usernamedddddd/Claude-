"""Toon films: the 9:16 torn-paper frame around a 16:9 scene panel, with a title box and an optional part pill."""
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
PANEL_Y, PANEL_H = 520, 608  # the scene clip is scaled to 1080x608 and laid here
ORANGE, CREAM, RIM = (218, 78, 28), (236, 224, 203), (22, 18, 16)
BURST = (72, 62, 190), (104, 92, 236)  # dark and light rays of the drama sheet
FONTS = Path("/usr/share/fonts/opentype/inter")


def _paper(rgb, seed: int) -> Image.Image:
    n = np.random.default_rng(seed).normal(0, 1, (H // 4, W // 4))
    n = np.asarray(Image.fromarray((n * 18 + 128).clip(0, 255).astype("uint8")).resize((W, H), Image.BICUBIC), float) - 128
    return Image.fromarray((np.array(rgb, float) + n[..., None] * 0.35).clip(0, 255).astype("uint8"))


def _wrap(text: str, font, d: ImageDraw.ImageDraw, width: float) -> list[str]:
    lines, cur = [], ""
    for w in text.split():
        if cur and d.textlength(f"{cur} {w}", font=font) > width:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return lines + [cur] if cur else lines


def _sunburst() -> Image.Image:
    """Paper with light rays fanning out from behind the panel."""
    bg, mask = _paper(BURST[0], 1), Image.new("L", (W, H), 0)
    d, c, r = ImageDraw.Draw(mask), (W / 2, PANEL_Y + PANEL_H / 2), 2200
    for a in range(0, 360, 24):
        d.polygon([c, *((c[0] + r * math.cos(math.radians(a + o)), c[1] + r * math.sin(math.radians(a + o))) for o in (0, 12))], fill=255)
    bg.paste(_paper(BURST[1], 2), (0, 0), mask.filter(ImageFilter.GaussianBlur(1.5)))
    return bg


def _torn() -> Image.Image:
    rnd = random.Random(7)
    bg, cream = _paper(ORANGE, 1), _paper(CREAM, 2)
    pts, y, x0 = [], -40.0, 700.0
    while y < H + 40:
        x0 += rnd.uniform(-38, 30)
        pts.append((x0 - y * 0.22, y))
        y += rnd.uniform(18, 42)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).polygon(pts + [(W + 50, H + 50), (W + 50, -50)], fill=255)
    bg.paste(Image.new("RGB", (W, H), RIM), (0, 0), mask.filter(ImageFilter.MaxFilter(15)))  # dark torn fibre rim
    bg.paste(cream, (0, 0), mask)
    return bg.filter(ImageFilter.GaussianBlur(0.6))


def paper_frame(title: str, part_label: str, out: Path, burst: bool = False) -> Path:
    """Orange sheet with a cream sheet torn diagonally over it, or a sunburst; the panel area is left for the clip overlay."""
    bg, ink, accent = (_sunburst(), (255, 255, 255), (255, 214, 10)) if burst else (_torn(), (28, 24, 22), ORANGE)
    d = ImageDraw.Draw(bg)
    d.rectangle((0, PANEL_Y - 6, W, PANEL_Y + PANEL_H + 6), fill=RIM)

    tf = ImageFont.truetype(str(FONTS / "Inter-Black.otf"), 50)
    lines, lh = _wrap(title, tf, d, W - 200), 64
    width = W - 200
    while len(tight := _wrap(title, tf, d, width - 20)) == len(lines) and max(d.textlength(t, font=tf) for t in tight) <= width - 20:
        lines, width = tight, width - 20  # even lines, so no single word is left alone
    tw = max(d.textlength(t, font=tf) for t in lines)
    x0b, y1 = (W - tw) / 2 - 30, PANEL_Y - 34
    y0 = y1 - lh * len(lines) - 30
    d.rounded_rectangle((x0b, y0, W - x0b, y1), 12, fill=(8, 8, 10))
    for i, t in enumerate(lines):
        d.text((W / 2, y0 + 15 + i * lh + lh / 2), t, font=tf, fill=(255, 255, 255), anchor="mm")

    if part_label:
        pf = ImageFont.truetype(str(FONTS / "Inter-ExtraBold.otf"), 40)
        pw, top = d.textlength(part_label, font=pf), PANEL_Y + PANEL_H + 30
        d.rounded_rectangle((W / 2 - pw / 2 - 30, top, W / 2 + pw / 2 + 30, top + 68), 34, fill=(8, 8, 10))
        d.text((W / 2, top + 34), part_label, font=pf, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 1330), "After The Door", font=ImageFont.truetype(str(FONTS / "Inter-Black.otf"), 72), fill=ink, anchor="mm")
    d.text((W / 2, 1400), "Follow for the next story", font=ImageFont.truetype(str(FONTS / "Inter-ExtraBold.otf"), 36), fill=accent, anchor="mm")
    lf = ImageFont.truetype(str(FONTS / "Inter-ExtraBold.otf"), 34)
    d.text((W / 2, 1740), "FICTIONAL STORY", font=lf, fill=ink, anchor="mm")  # the story is labelled fiction on screen too
    bg.save(out)
    return Path(out)


def end_card(accounts: dict[str, str], heading: str, out: Path) -> Path:
    """Transparent full-frame PNG with a small panel naming the channel on each app; shown over the held last frame."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    big, app, user = (ImageFont.truetype(str(FONTS / f), n) for f, n in
                      (("Inter-Black.otf", 54), ("Inter-ExtraBold.otf", 38), ("Inter-Black.otf", 42)))
    x0, x1, row = 130, W - 130, 78
    y0 = 1010
    y1 = y0 + 130 + row * len(accounts) + 24
    d.rounded_rectangle((x0, y0, x1, y1), 28, fill=(10, 8, 10, 236))
    d.text((W / 2, y0 + 68), heading, font=big, fill=(255, 214, 10), anchor="mm")
    for i, (name, handle) in enumerate(accounts.items()):
        y = y0 + 130 + row * i + row / 2
        d.text((x0 + 48, y), name, font=app, fill=(190, 182, 176), anchor="lm")
        d.text((x1 - 48, y), handle, font=user, fill=(255, 255, 255), anchor="rm")
    im.save(out)
    return Path(out)
