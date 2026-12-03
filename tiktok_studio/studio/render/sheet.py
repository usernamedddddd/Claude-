"""Character reference sheet for a story's cast: front, three-quarter, expressions and palette."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

from ..models import CharacterSpec
from .canvas import font, hex_rgb
from .cinematic import INK, WHITE, figure

ROW = 520
EXPRESSIONS = ["neutral", "happy", "sad", "angry", "surprised"]
BG = (20, 22, 32)


def character_sheet(cast: list[CharacterSpec], path) -> Path:
    img = Image.new("RGB", (1080, 120 + ROW * max(1, len(cast))), BG)
    d = ImageDraw.Draw(img)
    d.text((40, 60), "CAST", font=font("Inter-Black", 56), fill=WHITE, anchor="lm")
    rest = (90, 90)
    for i, spec in enumerate(cast):
        y = 120 + i * ROW
        d.rectangle((20, y + 10, 1060, y + ROW - 10), fill=(28, 31, 44))
        front = figure(spec, "neutral", 0, False, rest, 0, 440)
        img.paste(front, (40, y + 40), front)
        three = figure(spec, "neutral", 0, False, rest, 1, 440)
        three = three.resize((int(three.width * 0.82), three.height))
        img.paste(three, (230, y + 40), three)
        for j, expr in enumerate(EXPRESSIONS):  # head crops
            head = figure(spec, expr, 0, False, rest, 0, 700).crop((0, 0, 284, 270))
            head = head.resize((110, 104))
            x = 440 + j * 122
            d.rounded_rectangle((x - 4, y + 150, x + 114, y + 262), radius=12, fill=INK)
            img.paste(head, (x, y + 154), head)
            d.text((x + 55, y + 280), expr, font=font("Inter-SemiBold", 18), fill=(170, 174, 190), anchor="mm")
        d.text((440, y + 60), spec.name, font=font("Inter-Black", 44), fill=WHITE, anchor="lm")
        d.text((440, y + 110), " · ".join(x for x in (spec.role, spec.outfit_type, spec.personality) if x)[:60],
               font=font("Inter-SemiBold", 24), fill=(200, 204, 220), anchor="lm")
        for j, (label, col) in enumerate((("outfit", spec.outfit), ("accent", spec.accent))):
            x = 440 + j * 150
            d.rounded_rectangle((x, y + 330, x + 120, y + 410), radius=14, fill=hex_rgb(col))
            d.text((x + 60, y + 430), label, font=font("Inter-SemiBold", 18), fill=(170, 174, 190), anchor="mm")
    path = Path(path)
    img.save(path)
    return path
