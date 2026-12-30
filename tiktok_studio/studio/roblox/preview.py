"""Run player.luau against mock.luau and draw frames in Blender, to check staging before opening Studio.

python -m studio.roblox.preview films/<slug>.json [t1,t2,...]   (default: the middle of every shot)
Needs the `luau` command (github.com/luau-lang/luau releases). Light and materials only roughly match Studio.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

from studio.agents.base import Context
from studio.config import Settings
from studio.film.models import FilmScript
from studio.roblox.film import HERE, lua_source, plan


def lua_value(x) -> str:
    if isinstance(x, dict):
        return "{" + ",".join(f"[{json.dumps(k)}]={lua_value(v)}" for k, v in x.items()) + "}"
    if isinstance(x, (list, tuple)):
        return "{" + ",".join(map(lua_value, x)) + "}"
    return json.dumps(x, ensure_ascii=False)


def frames(times, jobs, seconds, at: list[float]) -> list[dict]:
    """What the player would show at each time: camera and every visible part."""
    src = lua_source(times, jobs, seconds)
    film = json.loads(src.split("JSONDecode([==[")[1].split("]==]")[0])
    code = f"FILM_DATA={lua_value(film)}\nTIMES={lua_value(at)}\n(function()\n{(HERE / 'mock.luau').read_text()}\nend)()\n" + src
    with tempfile.NamedTemporaryFile("w", suffix=".luau", delete=False) as f:
        f.write(code)
    r = subprocess.run(["luau", f.name], capture_output=True, text=True)
    Path(f.name).unlink()
    if r.returncode or r.stderr:
        raise RuntimeError((r.stderr or r.stdout)[-2000:])
    return [json.loads(x) for x in r.stdout.splitlines()]


def main(path: str, at: str = "") -> None:
    ctx = Context.create(Settings.from_env())
    script = FilmScript.model_validate_json(Path(path).read_text())
    out = ctx.settings.data_dir / "preview" / Path(path).stem
    times, jobs, seconds = plan(ctx, script, ctx.settings.data_dir / "roblox" / Path(path).stem)
    ts = [float(x) for x in at.split(",")] if at else [(t.start + t.end) / 2 for t in times]
    out.mkdir(parents=True, exist_ok=True)
    (out / "frames.json").write_text(json.dumps(frames(times, jobs, seconds, ts)))
    subprocess.run([str(ctx.settings.data_dir / "blender-venv/bin/python"), str(HERE / "preview_blender.py"), str(out)], check=True,
                   stdout=subprocess.DEVNULL)
    w, h, cols = 270, 480, 7
    sheet = Image.new("RGB", (cols * w, -(-len(ts) // cols) * h))
    for i, t in enumerate(ts):
        im = Image.open(out / f"p_{i:03d}.png").convert("RGB").resize((w, h))
        ImageDraw.Draw(im).text((8, 8), f"{i} {t:.1f}s", fill="white", stroke_width=3, stroke_fill="black", font_size=22)
        sheet.paste(im, (i % cols * w, i // cols * h))
    sheet.save(out / "sheet.png")
    print(out / "sheet.png")


if __name__ == "__main__":
    main(*sys.argv[1:])
