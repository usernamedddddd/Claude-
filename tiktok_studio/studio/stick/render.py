"""Render a narrated widescreen stick-figure story: one voice line per shot, vector frames, sound effects, music.

A story file defines ``SLUG``, ``TITLE`` and ``SHOTS``. Run ``python -m studio.stick.render longform/<slug>.py``;
``--sheet`` draws a contact sheet of every shot instead of the video.
"""
from __future__ import annotations

import argparse
import json
import runpy
import subprocess
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import skia

from ..film.audio import LOUDNORM
from ..render.audio import SR, _add, generate_music, read_wav, sfx, write_wav
from . import draw as D

FPS = 24
W, H = D.W, D.H
GAP = 0.32  # breath after each line
MIN_SECONDS = 8 * 60  # YouTube allows mid-roll ads from 8 minutes


@dataclass
class Shot:
    say: str
    bg: str = "plain"
    tod: str | tuple = "night"
    els: list = field(default_factory=list)  # drawn in the world, moved by the camera
    hud: list = field(default_factory=list)  # drawn flat on the frame
    cam: tuple = (1.0, 960, 540, 1.06, 960, 540)  # zoom and centre at the start, then at the end
    sfx: list = field(default_factory=list)  # (progress, kind)
    hold: float = 0.0  # extra seconds after the line, or the whole length when nothing is said
    mood: str = ""  # starts new music
    fade: str = ""  # "in" and/or "out" through black
    shake: float = 0.0
    tilt: float = 0.0  # degrees, for rolling downhill


def _camera(c, s: Shot, t: float, p: float, par: float) -> None:
    k = D.ease(p)
    z, x, y = (s.cam[i] + (s.cam[i + 3] - s.cam[i]) * k for i in range(3))
    if s.shake:
        x += s.shake * np.sin(t * 31)
        y += s.shake * np.cos(t * 37)
    z = 1 + (z - 1) * par
    hw, hh = W / 2 / z, H / 2 / z
    x = min(max(960 + (x - 960) * par, hw - D.M + 4), W + D.M - 4 - hw)  # never show past the painted edge
    y = min(max(540 + (y - 540) * par, hh - D.M + 4), H + D.M - 4 - hh)
    c.translate(W / 2, H / 2)
    c.scale(z, z)
    c.rotate(s.tilt)
    c.translate(-x, -y)


def frame(surface: skia.Surface, s: Shot, t: float, dur: float) -> np.ndarray:
    c = surface.getCanvas()
    p = min(1.0, t / dur)
    a, b = s.tod if isinstance(s.tod, tuple) else (s.tod, s.tod)
    opt = skia.SamplingOptions(skia.CubicResampler.Mitchell())
    for k, par in ((0, 0.45), (1, 1.0)):
        c.save()
        _camera(c, s, t, p, par)
        c.drawImage(D.layer(s.bg, a, k), -D.M, -D.M, opt)
        if a != b:
            c.drawImage(D.layer(s.bg, b, k), -D.M, -D.M, opt, skia.Paint(Alphaf=D.ease(p)))
        if k == 1:
            for f in s.els:
                f(c, t, p)
        c.restore()
    _vignette(c)
    for f in s.hud:
        f(c, t, p)
    dark = 0.0
    if "in" in s.fade:
        dark = max(dark, 1 - t / 0.5)
    if "out" in s.fade:
        dark = max(dark, 1 - (dur - t) / 0.6)
    if dark > 0:
        D.rect(c, 0, 0, W, H, "#000000", dark)
    return surface.toarray(colorType=skia.kRGBA_8888_ColorType)


def _vignette(c) -> None:
    p = skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(960, 520), 1250,
                                                         [skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, 0), skia.Color(0, 0, 10, 120)], [0, 0.55, 1]))
    c.drawRect(skia.Rect.MakeWH(W, H), p)


def voice(shots: list[Shot], d: Path) -> list[dict]:
    """Voice every line; returns each shot's start, length and wav."""
    from ..agents.base import Context
    from ..config import Settings
    from ..integrations.tts import TTS
    ctx = Context.create(Settings.from_env())
    tts = TTS(ctx.settings, ctx.db, project_id=None)
    out, frames = [], 0
    for i, s in enumerate(shots):
        w = d / f"line_{i:03d}.wav"
        speech = tts.synth(s.say, w, style="calm", preferred="kokoro").duration if s.say else 0.0
        n = round((speech + (GAP if s.say else 0) + s.hold) * FPS)  # whole frames, so voice and picture never drift apart
        out.append({"start": frames / FPS, "dur": n / FPS, "wav": str(w) if s.say else "", "speech": speech})
        frames += n
    return out


def soundtrack(shots: list[Shot], tm: list[dict], out: Path) -> None:
    total = tm[-1]["start"] + tm[-1]["dur"]
    n = int(total * SR)
    v, fx, m = (np.zeros(n, np.float32) for _ in range(3))
    for s, x in zip(shots, tm):
        if x["wav"]:
            _add(v, read_wav(x["wav"]), int(x["start"] * SR))
        for k, (at, kind) in enumerate(s.sfx):
            _add(fx, sfx(kind, k), int((x["start"] + at * x["dur"]) * SR))
    marks = [(x["start"], s.mood) for s, x in zip(shots, tm) if s.mood] + [(total, "")]
    for (a, mood), (b, _) in zip(marks, marks[1:]):
        if mood != "none":
            _add(m, generate_music(mood, b - a, seed=int(a)), int(a * SR))
    hop = 1024
    env = np.sqrt((v[: n // hop * hop].reshape(-1, hop) ** 2).mean(axis=1))
    env = np.convolve(np.clip(env / (env.max() + 1e-6) * 4, 0, 1), np.ones(24) / 24, mode="same")
    env = np.pad(np.repeat(env, hop), (0, n - n // hop * hop), mode="edge")
    write_wav(out.with_suffix(".raw.wav"), np.clip(v + fx * 0.42 + m * 0.2 * (1 - 0.6 * env), -1, 1))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(out.with_suffix(".raw.wav")), "-af", LOUDNORM,
                    "-ar", "48000", str(out)], check=True)


def load(path: str) -> dict:
    ns = runpy.run_path(path)
    return {k: ns[k] for k in ("SLUG", "TITLE", "SHOTS")}


def _clip(job: tuple) -> str:
    path, i, dur, out = job
    s = load(path)["SHOTS"][i]
    surf = skia.Surface(W, H)
    tmp = out + ".part.mp4"
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-threads", "1", tmp],
                          stdin=subprocess.PIPE)
    for f in range(round(dur * FPS)):
        pr.stdin.write(frame(surf, s, f / FPS, dur).tobytes())
    pr.stdin.close()
    if pr.wait():
        raise RuntimeError(f"ffmpeg failed on shot {i}")
    Path(tmp).rename(out)
    return out


def srt(shots: list[Shot], tm: list[dict]) -> str:
    ts = lambda s: f"{int(s // 3600):02d}:{int(s // 60 % 60):02d}:{int(s % 60):02d},{int(s * 1000 % 1000):03d}"  # noqa: E731
    rows = [(s.say, x) for s, x in zip(shots, tm) if s.say]
    return "\n".join(f"{i}\n{ts(x['start'])} --> {ts(x['start'] + x['speech'])}\n{say}\n" for i, (say, x) in enumerate(rows, 1))


def sheet(shots: list[Shot], out: Path, only: list[int], at=(0.2, 0.75)) -> list[Path]:
    """Contact sheets: two moments of every shot, twelve shots a page."""
    surf, paths = skia.Surface(W, H), []
    for pg in range(0, len(only), 12):
        page = skia.Surface(4 * 480, 6 * 270)
        for n, i in enumerate(only[pg:pg + 12]):
            for k, p in enumerate(at):
                img = skia.Image.fromarray(frame(surf, shots[i], p * 5, 5.0), colorType=skia.kRGBA_8888_ColorType)
                x, y = (n % 2 * 2 + k) * 480, n // 2 * 270
                page.getCanvas().drawImageRect(img, skia.Rect.MakeXYWH(x, y, 480, 270), skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
                if k == 0:
                    D.text(page.getCanvas(), str(i), x + 26, y + 260, 26, "#ffff00")
        paths.append(out / f"sheet_{pg // 12}.png")
        page.makeImageSnapshot().save(str(paths[-1]), skia.kPNG)
    return paths


def produce(path: str, root: Path = Path("out_longform"), only: list[int] | None = None) -> dict:
    """Render the whole story, or redo the shots in ``only`` and keep the other clips (their lines must be unchanged)."""
    st = load(path)
    d = root / st["SLUG"]
    (d / "clips").mkdir(parents=True, exist_ok=True)
    tm = voice(st["SHOTS"], d)
    soundtrack(st["SHOTS"], tm, d / "audio.wav")
    (d / f"{st['SLUG']}.srt").write_text(srt(st["SHOTS"], tm))
    jobs = [(path, i, x["dur"], str(d / "clips" / f"{i:03d}.mp4")) for i, x in enumerate(tm)]
    todo = [j for j in jobs if only is None or j[1] in only]
    with ProcessPoolExecutor(2) as ex:
        for k, _ in enumerate(ex.map(_clip, todo), 1):
            print(f"shot {k}/{len(todo)}", flush=True)
    (d / "clips.txt").write_text("".join(f"file '{Path(c).resolve()}'\n" for *_, c in jobs))
    out = d / f"{st['SLUG']}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(d / "clips.txt"), "-i", str(d / "audio.wav"),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height", "-of", "json", str(out)],
                                     capture_output=True, text=True, check=True).stdout)
    secs = float(info["format"]["duration"])
    failed = [n for n, ok in (("size", info["streams"][0].get("width") == W), ("under 8 minutes", secs >= MIN_SECONDS),
                              ("sound and picture differ", abs(secs - tm[-1]["start"] - tm[-1]["dur"]) < 0.3)) if not ok]
    return {"video": str(out), "seconds": round(secs, 1), "shots": len(jobs), "qa_passed": not failed, "failed_checks": failed}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("--sheet", help="folder for contact sheets; no video is made")
    ap.add_argument("--only", help="shot numbers to draw or redo, e.g. 3,8,20")
    ap.add_argument("--time", action="store_true", help="voice the script and print its length")
    a = ap.parse_args()
    only = [int(x) for x in a.only.split(",")] if a.only else None
    if a.sheet:
        sh = load(a.story)["SHOTS"]
        Path(a.sheet).mkdir(parents=True, exist_ok=True)
        print(*sheet(sh, Path(a.sheet), only or list(range(len(sh)))))
    elif a.time:
        d = Path("out_longform") / "timing"
        d.mkdir(parents=True, exist_ok=True)
        x = voice(load(a.story)["SHOTS"], d)
        print(round(x[-1]["start"] + x[-1]["dur"], 1), "s;", " ".join(f"{i}:{r['dur']:.1f}" for i, r in enumerate(x)))
    else:
        print(json.dumps(produce(a.story, only=only)))
