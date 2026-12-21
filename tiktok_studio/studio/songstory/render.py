"""Song-story pipeline: narration per beat -> word times -> 30 fps frames -> two cuts.

Two cuts share one picture track:
- ``*_youtube.mp4``: narration over an original generated beat (safe to upload anywhere).
- ``*_tiktok.mp4``: narration only, so the owner can add the real song from TikTok's licensed sound library.
"""
from __future__ import annotations

import json
import math
import random
import re
import subprocess
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw

from ..film.align import align_words
from ..film.audio import film_mix
from ..render.canvas import ease_out_back, ease_out_cubic, font
from .art import H, INK, W, character, prop, rain_layer, scene
from .captions import chunk_at, chunks
from .models import SongStory

FPS = 30
LEAD, GAP, TAIL = 0.35, 0.18, 0.9
FLOOR = {"stoop": 1700, "bedroom": 1640}
HILITE = {"warm": (255, 201, 74), "dark": (127, 211, 255)}


def _seed(story: SongStory, i: int) -> int:
    return sum(map(ord, story.song)) * 31 + i


def beat_backdrop(story: SongStory, i: int) -> Image.Image:
    b = story.beats[i]
    return scene(b.scene, b.mood, _seed(story, 0) % 7).convert("RGBA")


@lru_cache(maxsize=64)
def _caption(words: tuple[str, ...], emph: tuple[str, ...], mood: str) -> Image.Image:
    """Caption block (RGBA, full width): up to two lines, emphasis words coloured."""
    size = 100
    f = font("Inter-Black", size)
    img = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    up = [wd.upper() for wd in words]
    while d.textlength(" ".join(up), font=f) > W * 0.86 * 2 and size > 50:
        size -= 6
        f = font("Inter-Black", size)
    lines, cur = [], []
    for wd in up:
        if cur and d.textlength(" ".join(cur + [wd]), font=f) > W * 0.86:
            lines.append(cur)
            cur = []
        cur.append(wd)
    lines.append(cur)
    norm = lambda s: re.sub(r"[^\w']", "", s).lower()  # noqa: E731
    hot = {norm(e) for e in emph}
    y = 150 - (len(lines) - 1) * size * 0.55
    space = d.textlength(" ", font=f)
    for line in lines:
        total = sum(d.textlength(wd, font=f) for wd in line) + space * (len(line) - 1)
        x = (W - total) / 2
        for wd in line:
            col = HILITE[mood] if norm(wd) in hot else (255, 255, 255)
            d.text((x + 5, y + 7), wd, font=f, fill=(0, 0, 0, 150), anchor="lm")
            d.text((x, y), wd, font=f, fill=col, anchor="lm", stroke_width=7, stroke_fill=INK)
            x += d.textlength(wd, font=f) + space
        y += size * 1.1
    return img


@lru_cache(maxsize=4)
def _header(song: str, artist: str) -> Image.Image:
    txt = f"{song.upper()}   /   {artist.upper()}"
    f = font("Inter-Black", 34)
    img = Image.new("RGBA", (W, 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tw = d.textlength(txt, font=f)
    d.rounded_rectangle(((W - tw) / 2 - 28, 18, (W + tw) / 2 + 28, 72), radius=27, fill=(12, 10, 24, 150))
    d.text((W / 2, 45), txt, font=f, fill=(245, 222, 160), anchor="mm")
    return img


def draw_frame(story: SongStory, i: int, bg: Image.Image, t_in_beat: float, t: float, chunk: dict | None) -> Image.Image:
    b = story.beats[i]
    frame = bg.copy()
    if b.rain:
        frame.alpha_composite(rain_layer(t, i))
    floor = FLOOR.get(b.scene, 1600)
    n = len(b.actors)
    base_h = (820 if not b.prop else 640) if n <= 2 else 600
    for j, a in enumerate(b.actors):
        c = story.char(a.name)
        rnd = random.Random(hash((a.name, j)))
        blink = (t + rnd.random() * 3) % 3.6 < 0.13
        sway = round(math.sin(t * 1.3 + j) * 1.2)
        hgt = int(base_h * a.scale)
        spr = character(c, a.expr, a.pose, blink, sway, hgt)
        bob = 5 * math.sin(t * 2.2 + j * 1.7)
        x = int(a.x * W - spr.width / 2)
        y = int(floor - spr.height * 0.97 + bob)
        if a.ghost:
            spr = spr.copy()
            spr.putalpha(spr.getchannel("A").point(lambda v: v * 45 // 100))
        frame.alpha_composite(spr, (x, y))
    if b.prop:
        p = prop(b.prop, b.prop_text)
        k = (1.25 if not n else 1.0) * ease_out_back(min(1.0, t_in_beat / 0.4))
        if k > 0.02:
            s = max(1, int(p.width * k))
            ps = p.resize((s, s), Image.BILINEAR)
            cy = (980 if not n else 790) + 10 * math.sin(t * 1.8)
            frame.alpha_composite(ps, (int(W / 2 - s / 2), int(cy - s / 2)))
    # camera: a small punch-in on each cut, then a slow push
    z = 1.0 + 0.05 * (1 - ease_out_cubic(min(1.0, t_in_beat / 0.35))) + 0.012 * min(t_in_beat, 4)
    cw, ch = W / z, H / z
    frame = frame.crop(((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H - ch) / 2 + ch)).resize((W, H), Image.BILINEAR)
    frame.alpha_composite(_header(story.song, story.artist), (0, 150))
    if chunk:
        frame.alpha_composite(_caption(tuple(w["word"] for w in chunk["words"]), tuple(b.emphasis), b.mood), (0, 260))
    return frame.convert("RGB")


def _voice(ctx, story: SongStory, d: Path) -> dict:
    from ..integrations.tts import TTS
    ck = d / "voice.json"
    narr = [b.text for b in story.beats]
    if ck.exists():
        v = json.loads(ck.read_text())
        if v["narration"] == narr:
            return v
    tts = TTS(ctx.settings, ctx.db, project_id=None)
    voice_name = ((ctx.ops("voice", {}) or {}).get("voices") or [None])[0]
    t, spans, words, wavs = LEAD, [], [], []
    for i, text in enumerate(narr):
        r = tts.synth(text, d / f"beat_{i:02d}.wav", style="calm", voice_name=voice_name)
        spans.append((t, t + r.duration))
        words.append([w | {"start": w["start"] + t, "end": w["end"] + t} for w in align_words(r.path, text)])
        wavs.append(str(r.path))
        t += r.duration + GAP
    v = {"narration": narr, "spans": spans, "words": words, "wavs": wavs, "seconds": spans[-1][1] + TAIL}
    ck.write_text(json.dumps(v))
    return v


def _encode(story: SongStory, v: dict, out: Path) -> None:
    starts = [0.0] + [s for s, _ in v["spans"][1:]]
    starts = [max(0.0, s - GAP / 2) if i else 0.0 for i, s in enumerate(starts)]
    chs = [chunks(ws) for ws in v["words"]]
    n_frames = int(math.ceil(v["seconds"] * FPS))
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                             "-crf", "18", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    bgs: dict[int, Image.Image] = {}
    try:
        for f in range(n_frames):
            t = f / FPS
            i = max(k for k, s in enumerate(starts) if s <= t)
            if i not in bgs:
                bgs = {i: beat_backdrop(story, i)}
            proc.stdin.write(draw_frame(story, i, bgs[i], t - starts[i], t, chunk_at(chs[i], t)).tobytes())
    finally:
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("ffmpeg failed while encoding frames")


def _mux(video: Path, audio: Path, out: Path) -> None:
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(audio), "-map", "0:v", "-map",
                    "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                    str(out)], check=True)


def _probe(path: Path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height:format=duration", "-of", "json",
                        str(path)], capture_output=True, text=True, check=True)
    j = json.loads(r.stdout)
    vs = next(s for s in j["streams"] if s.get("width"))
    return {"width": vs["width"], "height": vs["height"], "duration": float(j["format"]["duration"])}


def produce_song(ctx, script_path: str, out_root: Path) -> dict:
    story = SongStory.model_validate_json(Path(script_path).read_text())
    slug = re.sub(r"[^a-z0-9]+", "_", f"{story.song} {story.artist}".lower()).strip("_")
    d = Path(out_root) / slug
    d.mkdir(parents=True, exist_ok=True)
    v = _voice(ctx, story, d)
    silent = d / "picture.mp4"
    _encode(story, v, silent)
    voice = [(s, Path(p)) for (s, _), p in zip(v["spans"], v["wavs"])]
    seed = _seed(story, 0)
    yt_wav = film_mix(voice, [], story.music_mood, v["seconds"], seed, d / "mix_youtube.wav")
    tt_wav = film_mix(voice, [], story.music_mood, v["seconds"], seed, d / "mix_tiktok.wav", music=False)
    yt, tt = d / f"{slug}_youtube.mp4", d / f"{slug}_tiktok.mp4"
    _mux(silent, yt_wav, yt)
    _mux(silent, tt_wav, tt)
    thumb_at = next((s for (s, _), b in zip(v["spans"], story.beats) if b.prop), 1.0) + 0.8
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{thumb_at:.2f}", "-i", str(yt), "-frames:v", "1",
                    str(d / "thumb.jpg")], check=True)
    (d / "script.json").write_text(story.model_dump_json(indent=1))
    (d / "sources.txt").write_text("\n".join(story.sources) + "\n")
    info = _probe(yt)
    failed = [k for k, ok in (("size", (info["width"], info["height"]) == (W, H)),
                              ("duration", 20 <= info["duration"] <= 90)) if not ok]
    return {"youtube": str(yt), "tiktok": str(tt), "thumb": str(d / "thumb.jpg"), "duration": round(info["duration"], 2),
            "qa_passed": not failed, "failed_checks": failed}
