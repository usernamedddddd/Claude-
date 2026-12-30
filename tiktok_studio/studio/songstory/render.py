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
from ..render.canvas import ease_in_out, ease_out_back, ease_out_cubic, font
from .art import H, INK, W, character, prop, rain_layer, scene
from .captions import active_word, chunk_at, chunks
from .motion import arm_angles, camera, kick_at, mouth_level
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


def _caption(words: tuple[str, ...], emph: tuple[str, ...], mood: str, active: int = -1, age: float = 1.0) -> Image.Image:
    """Caption block (RGBA, full width), up to two lines. The word being said is lit and pops; later ones wait dim."""
    size = 100
    f = font("Inter-Black", size)
    img = Image.new("RGBA", (W, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    up = [wd.upper() for wd in words]
    while d.textlength(" ".join(up), font=f) > W * 0.86 * 2 and size > 50:
        size -= 6
        f = font("Inter-Black", size)
    lines, cur = [], []
    for k, wd in enumerate(up):
        if cur and d.textlength(" ".join(x for _, x in cur + [(k, wd)]), font=f) > W * 0.86:
            lines.append(cur)
            cur = []
        cur.append((k, wd))
    lines.append(cur)
    norm = lambda s: re.sub(r"[^\w']", "", s).lower()  # noqa: E731
    hot = {norm(e) for e in emph}
    pop = 1.0 + 0.22 * (1 - ease_out_cubic(min(1.0, age / 0.16))) + 0.06
    big = font("Inter-Black", int(size * pop))
    y = 150 - (len(lines) - 1) * size * 0.55
    space = d.textlength(" ", font=f)
    for line in lines:
        widths = [d.textlength(wd, font=big if k == active else f) for k, wd in line]
        total = sum(widths) + space * (len(line) - 1)
        x = (W - total) / 2
        for (k, wd), wdt in zip(line, widths):
            col = HILITE[mood] if (norm(wd) in hot or k == active) else (255, 255, 255)
            fill = col + ((255,) if active < 0 or k <= active else (120,))
            ff = big if k == active else f
            cx = x + wdt / 2
            d.text((cx + 5, y + 7), wd, font=ff, fill=(0, 0, 0, 150 if fill[3] == 255 else 60), anchor="mm")
            d.text((cx, y), wd, font=ff, fill=fill, anchor="mm", stroke_width=7, stroke_fill=INK + (fill[3],))
            x += wdt + space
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


TALKY = {"talk", "mic", "point", "shrug", "celebrate", "phone"}


def _speaker(b) -> int:
    """Index of the actor who mouths the narration, or -1."""
    for j, a in enumerate(b.actors):
        if a.pose in TALKY:
            return j
    return 0 if len(b.actors) == 1 and b.actors[0].pose != "sit" else -1


def _crop(img: Image.Image, z: float, dx: float, dy: float) -> Image.Image:
    cw, ch = W / z, H / z
    x0 = min(max((W - cw) / 2 + dx, 0), W - cw)
    y0 = min(max((H - ch) / 2 + dy, 0), H - ch)
    return img.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))


def draw_frame(story: SongStory, i: int, bg: Image.Image, t_in_beat: float, t: float, chunk: dict | None,
               words: list[dict] | None = None) -> Image.Image:
    b = story.beats[i]
    words = words or (chunk["words"] if chunk else [])
    prev = {a.name: a for a in story.beats[i - 1].actors} if i else {}
    kick = kick_at(words, b.emphasis, t)
    z, dx, dy = camera(i, t_in_beat, kick)

    # background moves slower than the cast: cheap parallax depth
    back = bg.copy()
    if b.rain:
        back.alpha_composite(rain_layer(t, i))
    frame = _crop(back, 1 + (z - 1) * 0.6, dx * 0.5, dy * 0.5)

    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(layer)
    floor = FLOOR.get(b.scene, 1600)
    n = len(b.actors)
    base_h = (820 if not b.prop else 640) if n <= 2 else 600
    talker = _speaker(b)
    for j, a in enumerate(b.actors):
        c = story.char(a.name)
        rnd = random.Random(hash((a.name, j)))
        blink = (t + rnd.random() * 3) % 3.6 < 0.13
        p = prev.get(a.name)
        la, ra = arm_angles(p.pose if p else a.pose, a.pose, t_in_beat)
        breath = math.sin(t * 1.3 + j) * 4
        arms = (round((la + breath) / 3) * 3, round((ra - breath) / 3) * 3)
        mouth = mouth_level(words, t) if j == talker else 0
        hgt = int(base_h * a.scale)
        spr = character(c, a.expr, a.pose, blink, hgt, arms=arms, mouth=mouth)
        # squash and stretch on a slow breath, a hop on emphasis words, a pop-in for new arrivals
        sq = 0.018 * math.sin(t * 2.6 + j * 1.7)
        enter = 1.0 if p else ease_out_back(min(1.0, t_in_beat / 0.32))
        sx, sy = (1 - sq) * enter, (1 + sq) * enter
        if sx < 0.05:
            continue
        spr = spr.resize((max(1, int(spr.width * sx)), max(1, int(spr.height * sy))), Image.BILINEAR)
        hop = 34 * kick if j == talker else 0
        ax = a.x if not p else p.x + (a.x - p.x) * ease_out_cubic(min(1.0, t_in_beat / 0.4))
        x = int(ax * W - spr.width / 2)
        y = int(floor - spr.height * 0.97 - hop + (1 - min(1.0, enter)) * 90)
        sw = spr.width * 0.5 * (1 - hop / 140)
        sd.ellipse((ax * W - sw / 2, floor - 16, ax * W + sw / 2, floor + 16), fill=(0, 0, 0, 70 if not a.ghost else 25))
        if a.ghost:
            spr = spr.copy()
            spr.putalpha(spr.getchannel("A").point(lambda v: v * 45 // 100))
        layer.alpha_composite(spr, (x, y))
    if b.prop:
        pi = prop(b.prop, b.prop_text)
        k = (1.25 if not n else 1.0) * ease_out_back(min(1.0, t_in_beat / 0.4))
        if k > 0.02:
            s = max(1, int(pi.width * k))
            ps = pi.resize((s, s), Image.BILINEAR)
            wob = math.sin(t * 2.4) * 4  # gentle rocking
            ps = ps.rotate(wob, resample=Image.BICUBIC)
            cy = (980 if not n else 790) + 10 * math.sin(t * 1.8)
            layer.alpha_composite(ps, (int(W / 2 - ps.width / 2), int(cy - ps.height / 2)))
    frame.alpha_composite(_crop(layer, z, dx, dy))
    frame.alpha_composite(_header(story.song, story.artist), (0, 150))
    if chunk:
        ws = tuple(w["word"] for w in chunk["words"])
        act = active_word(chunk, t)
        cap = _caption(ws, tuple(b.emphasis), b.mood, act, t - chunk["words"][act]["start"])
        k = ease_out_back(min(1.0, (t - chunk["start"]) / 0.14)) * 0.15 + 0.85
        if k < 0.999:
            cw, chh = int(W * k), int(300 * k)
            cap = cap.resize((cw, chh), Image.BILINEAR)
        frame.alpha_composite(cap, ((W - cap.width) // 2, 260 + (300 - cap.height) // 2))
    return frame.convert("RGB")


WHIP = 0.22  # seconds of whip-pan when the scene changes


def whip(old: Image.Image, new: Image.Image, k: float) -> Image.Image:
    """Slide the new shot in from the right over the old one, smeared by horizontal motion blur."""
    off = int(W * ease_in_out(k))
    out = Image.new("RGB", (W, H))
    out.paste(old.crop((off, 0, W, H)), (0, 0))
    out.paste(new.crop((0, 0, off, H)), (W - off, 0))
    blur = math.sin(math.pi * k)
    if blur > 0.05:
        f = max(2, int(24 * blur))
        out = out.resize((W // f, H), Image.BILINEAR).resize((W, H), Image.BILINEAR)
    return out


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
                bgs = {k: v for k, v in bgs.items() if k == i - 1} | {i: beat_backdrop(story, i)}
            img = draw_frame(story, i, bgs[i], t - starts[i], t, chunk_at(chs[i], t), v["words"][i])
            tb = t - starts[i]
            if i and tb < WHIP and story.beats[i].scene != story.beats[i - 1].scene and i - 1 in bgs:
                old = draw_frame(story, i - 1, bgs[i - 1], t - starts[i - 1], t, None, v["words"][i - 1])
                img = whip(old, img, tb / WHIP)
            proc.stdin.write(img.tobytes())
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


MIN_SECONDS, MAX_SECONDS = 61, 120  # TikTok Creator Rewards pays only for videos over one minute


def qa_checks(info: dict) -> list[str]:
    return [k for k, ok in (("size", (info["width"], info["height"]) == (W, H)),
                            ("duration", MIN_SECONDS <= info["duration"] <= MAX_SECONDS)) if not ok]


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
    failed = qa_checks(info)
    return {"youtube": str(yt), "tiktok": str(tt), "thumb": str(d / "thumb.jpg"), "duration": round(info["duration"], 2),
            "qa_passed": not failed, "failed_checks": failed}
