"""A film shot in Roblox Studio on the owner's computer.

python -m studio.roblox.film films/<slug>.json                 writes out_roblox/<slug>.rbxlx: open it, press Play, record
python -m studio.roblox.film films/<slug>.json recording.mp4   cuts the recording into shots, then voice, subtitles, music, QA
(run from tiktok_studio, STUDIO_DATA_DIR set)
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from xml.sax.saxutils import escape

import numpy as np

from studio.agents.base import Context
from studio.config import Settings
from studio.film.models import FilmScript
from studio.film.pipeline import _jobs, _voice, produce_film
from studio.film.timing import plan_shots
from studio.pipeline import Orchestrator

HERE = Path(__file__).parent
PLACE = """<roblox version="4">
<Item class="Players"><Properties><bool name="CharacterAutoLoads">false</bool></Properties></Item>
<Item class="StarterPlayer"><Item class="StarterPlayerScripts"><Item class="LocalScript"><Properties>
<string name="Name">Film</string><ProtectedString name="Source">{source}</ProtectedString>
</Properties></Item></Item></Item>
</roblox>
"""


def plan(ctx, script: FilmScript, d: Path) -> tuple[list, list, float]:
    d.mkdir(parents=True, exist_ok=True)
    v = _voice(ctx, script, d)
    times = plan_shots(script.lines, [tuple(s) for s in v["spans"]], total=v["seconds"])
    return times, _jobs(script, times, d), v["seconds"]


def lua_source(times, jobs, seconds: float) -> str:
    shots = [{"s": round(t.start, 4), "e": round(t.end, 4)} | {k: j[k] for k in ("shot", "cast", "monsters")} for t, j in zip(times, jobs)]
    return (HERE / "player.luau").read_text().replace("__FILM__", json.dumps({"seconds": seconds, "shots": shots}))


def is_magenta(rgb: np.ndarray) -> np.ndarray:
    r, g, b = (rgb[..., i].astype(int) for i in range(3))
    return (r > 170) & (b > 170) & (g < 110)


def find_picture(video: Path) -> tuple[float, tuple[int, int, int, int]]:
    """When the film starts in the recording, and its 9:16 box (w, h, x, y): the player fills its view with magenta until then."""
    size = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                           "-of", "csv=p=0:s=x", str(video)], capture_output=True, text=True, check=True).stdout.strip()
    w, h = map(int, size.split("x")[:2])
    fps, sw = 60, 320
    sh = round(h * sw / w)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-t", "120", "-i", str(video), "-vf", f"fps={fps},scale={sw}:{sh}", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    peak, last, i = 0.0, None, 0
    while len(buf := p.stdout.read(sw * sh * 3)) == sw * sh * 3:
        share = is_magenta(np.frombuffer(buf, np.uint8).reshape(sh, sw, 3)).mean()
        peak = max(peak, share)
        if peak > 0.15 and share > 0.95 * peak:
            last = i
        elif last is not None:
            break
        i += 1
    p.kill()
    if last is None:
        raise ValueError("no magenta start screen in the recording: start recording before the countdown ends")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, last - 6) / fps:.3f}", "-i", str(video), "-frames:v", "1", "-f",
                          "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    m = is_magenta(np.frombuffer(raw, np.uint8).reshape(h, w, 3))
    ys, xs = np.where(m.mean(1) > 0.1)[0], np.where(m.mean(0) > 0.1)[0]
    x0, y0, vw, vh = xs[0], ys[0], xs[-1] - xs[0] + 1, ys[-1] - ys[0] + 1
    ph = min(vh, vw * 16 / 9)
    pw = ph * 9 / 16
    cw, ch = int(pw) // 2 * 2 - 4, int(ph) // 2 * 2 - 4  # 2 px inside the bars
    return (last + 1) / fps, (cw, ch, int(x0 + (vw - cw) / 2), int(y0 + (vh - ch) / 2))


def cutter(video: Path, starts: dict[str, float]):
    t0, (w, h, x, y) = find_picture(video)
    print(f"film starts at {t0:.2f} s, picture {w}x{h} at {x},{y}")

    def run(settings, job, out: Path) -> dict:
        n = job["frames"] * job["sub"]
        out.mkdir(parents=True, exist_ok=True)
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0 + starts[json.dumps(job)] + 0.02:.3f}", "-i", str(video), "-vf",
                            f"fps=30,crop={w}:{h}:{x}:{y},scale={job['width']}:{job['height']}:flags=lanczos", "-frames:v", str(n),
                            "-start_number", "0", str(out / "f_%04d.png")], capture_output=True, text=True)
        made = len(list(out.glob("f_*.png")))
        return {"ok": r.returncode == 0 and made == n, "frames": made, "error": r.stderr[-500:] or f"recording too short: {made}/{n} frames"}
    return run


def main(path: str, recording: str = "") -> None:
    script = FilmScript.model_validate_json(Path(path).read_text())
    ctx = Context.create(Settings.from_env())
    slug = Path(path).stem
    times, jobs, seconds = plan(ctx, script, ctx.settings.data_dir / "roblox" / slug)
    if not recording:
        out = Path("out_roblox") / f"{slug}.rbxlx"
        out.parent.mkdir(exist_ok=True)
        out.write_text(PLACE.format(source=escape(lua_source(times, jobs, seconds))))
        print(out, f"{seconds:.1f} s, {len(jobs)} shots")
        return
    video = Path(recording)
    orch = Orchestrator(ctx)
    clips = ctx.settings.data_dir / "roblox" / slug / hashlib.sha1(video.read_bytes()).hexdigest()[:12]
    run = cutter(video, {json.dumps(j): t.start for j, t in zip(jobs, times)})
    print(json.dumps(produce_film(ctx, orch, orch.default_account(), path, clips, None, runner=run)))


if __name__ == "__main__":
    main(*sys.argv[1:])
