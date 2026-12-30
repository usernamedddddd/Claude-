"""One frame of every shot on numbered contact sheets, to catch staging mistakes before a full render.

python -m studio.film.preview films/<slug>.json [out_dir]   (run from tiktok_studio, STUDIO_DATA_DIR set)
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from studio.config import Settings
from studio.film.models import FilmScript
from studio.film.pipeline import _jobs, runner_for
from studio.film.timing import ShotTime

FRAMES, PER_SHEET, COLS, W, H = 30, 20, 4, 400, 225  # landscape toon panels
TALL = (30, 18, 9, 216, 384)  # full-screen styles


def main(script_path: str, out_dir: str = "") -> None:
    global FRAMES, PER_SHEET, COLS, W, H
    script = FilmScript.model_validate_json(Path(script_path).read_text())
    if script.style == "drama":
        FRAMES, PER_SHEET, COLS, W, H = 30, 20, 4, 480, 270
    elif script.style != "toon":
        FRAMES, PER_SHEET, COLS, W, H = TALL
    out = Path(out_dir or f"studio_data/preview/{Path(script_path).stem}")
    out.mkdir(parents=True, exist_ok=True)
    times = [ShotTime(i, k, 0, 2, FRAMES) for i, ln in enumerate(script.lines) for k in range(len(ln.shots))]
    tiles = []
    for t, job in zip(times, _jobs(script, times, out)):
        r = runner_for(script.style)(SETTINGS, job | {"only": FRAMES // 2}, out / f"{t.line:02d}_{t.shot}")
        png = out / f"{t.line:02d}_{t.shot}" / f"f_{FRAMES // 2:04d}.png"
        im = Image.open(png).convert("RGB").resize((W, H)) if png.exists() else Image.new("RGB", (W, H), "red")
        if not png.exists():
            print(f"line {t.line} shot {t.shot}: {r['error'][-300:]}")
        ImageDraw.Draw(im).text((8, 8), f"{t.line}.{t.shot}", fill="white", stroke_width=3, stroke_fill="black", font_size=26)
        tiles.append(im)
    for n in range(0, len(tiles), PER_SHEET):
        part = tiles[n:n + PER_SHEET]
        sheet = Image.new("RGB", (COLS * W, -(-len(part) // COLS) * H))
        for i, im in enumerate(part):
            sheet.paste(im, (i % COLS * W, i // COLS * H))
        sheet.save(out / f"sheet_{n // PER_SHEET}.png")
        print(out / f"sheet_{n // PER_SHEET}.png")


if __name__ == "__main__":
    SETTINGS = Settings.from_env()
    main(*sys.argv[1:])
