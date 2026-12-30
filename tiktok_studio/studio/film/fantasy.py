"""`studio fantasy`: an Episode JSON to a finished In This Town video in the Three.js fantasy look (tiktok_studio/fantasy).

Voice first: every line is spoken, then its shots are cut to the real length of that audio, so pictures, mouths and
captions cannot drift. Finished shots are cached, so a stopped run picks up where it was.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Literal

import numpy as np
from pydantic import BaseModel, ConfigDict, Field, model_validator

from studio.film.align import align_words
from studio.film.audio import film_mix
from studio.film.layout import end_card
from studio.film.qa import check_film
from studio.integrations.tts import KOKORO_VOICES, TTS
from studio.render.audio import SFX_KINDS, SR, envelope, read_wav, score

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / "fantasy"
CAST = json.loads((KIT / "cast.json").read_text())
FPS, W, H = 30, 1080, 1920
LEAD, GAP, TAIL, CARD_S = 0.12, 0.12, 0.35, 2.0
MIN_CUT, MAX_CUT, MAX_TAKE = 1.4, 4.0, 7.0  # seconds a shot may stay up; a take whose camera travels to a second framing (`then`) may run longer
LENGTH = (90, 150)  # seconds a full episode runs, end card included
CAPTION_Y, CAPTION_Y_FACE = 1330, 1520  # lower third, above the apps' own caption and buttons; under the mouth when a face fills the picture

# The renderer's vocabulary; tests/test_fantasy.py checks these lists against the renderer itself.
SetName = Literal["village", "meadow", "cavern", "castle", "city", "vault", "under", "home", "hall", "bakery", "news", "penthouse"]
Light = Literal["day", "morning", "golden", "storm", "night", "cave", "vault", "home", "evening", "under"]
Act = Literal["idle", "walk", "run", "talk", "point", "laugh", "cheer", "reach", "pull", "raise", "look", "shock", "slump", "kneel", "fall",
              "stance", "slash", "power", "arms", "march", "punch", "hit", "block", "lift", "fly", "hover", "drop", "shake", "nod", "no", "wave", "clap", "gasp", "cower", "crouch", "carry", "trudge", "hold", "phone", "push", "sit", "land", "pump", "shrug",
              "facepalm", "sneak", "getup", "lie", "hug", "lookup", "glance", "scream", "picket", "sweep", "reel"]
Expr = Literal["neutral", "happy", "proud", "laugh", "shocked", "sad", "cry", "angry", "determined", "pain", "sparkle", "evil", "worried", "scared", "awe", "smug", "soft", "sleepy"]
Weapon = Literal["broken", "half", "awakened", "kings", "steel"]
Size = Literal["extreme", "close", "medium", "full", "wide", "epic"]
Move = Literal["push", "pull", "orbit", "crane", "rise", "dolly", "crash", "shake"]
FxKind = Literal["splash", "aura", "slash", "runes", "sparks", "motes", "confetti", "dust", "beam", "shock", "rubble", "smoke", "orbs", "flash", "shake", "lines",
                 "rays", "lamp", "rain", "debris", "dim", "flicker", "alarm", "lightning"]
Thing = Literal["car", "taxi", "bus", "jar", "sign", "bench", "barrier", "cone", "table", "chair", "crate", "plant", "dog", "stand", "rubblepile", "machine", "trophy",
                "newspaper", "phone", "tv", "poster", "card", "note", "label", "banner", "chalk"]  # from newspaper on: a picture with `text` and `face` on it
Hold = Literal["bag", "bags", "basket", "phone", "mug", "bread", "broom", "camera", "mic", "balloon", "umbrella", "box", "paper", "picket", "flag", "card"]
Trans = Literal["whip", "zoom", "wipe", "glow", "dark"]  # how a shot begins; the shot before it ends the same way
Mood = Literal["dramatic", "suspense", "epic", "mystery"]
SPOTS = {"village": ("dock", "square"), "meadow": ("field",), "cavern": ("hall", "altar"), "castle": ("field", "ranks", "gate"),
         "home": ("kitchen", "door"), "hall": ("floor", "machine"), "bakery": ("counter", "window"), "news": ("desk",), "penthouse": ("floor", "window"),
         "city": ("street", "crossing", "roof", "edge", "corner"), "vault": ("hall", "jar"), "under": ("hall", "deep")}


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)


class Swap(Strict):
    t: float = Field(ge=0, le=1)
    act: Act | None = None
    expr: Expr | None = None
    gaze: str | None = None


class Actor(Strict):
    who: str
    look: str = ""
    act: Act = "idle"
    expr: Expr = "neutral"
    weapon: Weapon | None = None
    at: list[float] = Field(default_factory=lambda: [0, 0, 0], min_length=3, max_length=3)
    turn: float = 0  # degrees; 0 faces the default camera
    to: list[float] | None = Field(None, min_length=3, max_length=4)  # travels this far during the shot; a 4th value of 1 means at steady speed
    num: list[str] | None = Field(None, min_length=1)  # number over the head; several take turns through the shot
    count: list[float] | None = Field(None, min_length=2, max_length=2)  # or a number that counts from, to
    move: float = 1  # how far walking and running carry the actor
    wind: float | None = None
    swap: Swap | list[Swap] | None = None  # changes of pose, face or gaze part-way through, in order
    gaze: str = ""  # who they look at: another actor in the shot, "cam", "up", "down", "left" or "right"
    hold: Hold | None = None  # carried in the hand
    says: list[str] = Field(default_factory=list)  # words on the picket sign or paper they hold
    face: str = ""  # portrait on that paper, for example "apex/proud"


class Crowd(Strict):
    n: int = Field(8, ge=1, le=16)
    act: Act = "idle"
    acts: list[Act] | None = None
    expr: Expr = "neutral"
    exprs: list[Expr] | None = None
    at: list[float] = Field(default_factory=lambda: [0, 0], min_length=2, max_length=2)
    radius: float = 9
    from_: float = Field(-70, alias="from")
    to: float = 70
    first: int = 0
    guards: bool = False
    nums: list[str] | None = None
    kids: bool = False
    deep: int = Field(0, ge=0, le=16)  # times six more people in rows behind, drawn as copies
    holds: list[Hold | None] | None = None  # take turns through the crowd
    says: list[str] | None = None


class Fx(Strict):
    k: FxKind
    t: float = Field(0, ge=0, le=1)  # share of the shot at which it starts
    on: str = ""
    at: list[float] | None = None
    color: str | None = Field(None, pattern=r"^#[0-9a-fA-F]{6}$")
    size: float | None = None
    a: float | None = None
    len: float | None = None
    n: int | None = None
    rise: float | None = None
    yaw: float | None = None
    roll: float | None = None
    water: bool = False


class Prop(Strict):
    weapon: Weapon | None = None
    kind: Thing | None = None
    text: list[str] = Field(default_factory=list)
    face: str = ""  # "who/expression" or "who:look/expression"
    turn: float = 0
    tilt: float = 0
    to: list[float] | None = Field(None, min_length=3, max_length=3)
    at: list[float] = Field(min_length=3, max_length=3)
    rise: float = 0
    t: float = 0
    over: float = 0.5
    spin: float = 0.8
    scale: float = 1
    down: bool = False

    @model_validator(mode="after")
    def _one(self):
        if bool(self.weapon) == bool(self.kind):
            raise ValueError("a prop is either a weapon or a kind")
        return self


class Then(Strict):
    """Where a long take ends up: the camera travels there without a cut."""
    size: Size | None = None
    on: str | None = None
    yaw: float | None = None
    pitch: float | None = None
    high: float | None = None
    shift: list[float] | None = Field(None, min_length=3, max_length=3)
    scale: float = Field(1, gt=0, le=4)
    at: float = Field(0.15, ge=0, le=0.8)  # share of the shot at which it sets off


class Cam(Strict):
    size: Size = "medium"
    move: Move = "push"
    on: str = ""
    yaw: float = 0
    pitch: float = 6
    high: float | None = None
    shift: list[float] | None = Field(None, min_length=3, max_length=3)
    follow: bool = False  # keep up with the actor in `on` while it travels
    amount: float = 1
    scale: float = Field(1, gt=0, le=4)  # times the usual distance
    roll: float = 0
    fov: float = Field(44, ge=15, le=90)
    lift: float = 0.05
    blur: float | None = None
    then: Then | None = None


def _gazes(a: Actor) -> list[str]:
    return [a.gaze, *(s.gaze or "" for s in ([a.swap] if isinstance(a.swap, Swap) else a.swap or []))]


class EpShot(Strict):
    set: SetName = "village"
    spot: str = ""
    light: Light | None = None
    actors: list[Actor] = Field(default_factory=list)
    crowd: Crowd | None = None
    props: list[Prop] = Field(default_factory=list)
    fx: list[Fx] = Field(default_factory=list)
    cam: Cam = Field(default_factory=Cam)
    exposure: float = 1
    weight: float = Field(1, gt=0)  # share of the line's time
    allow: list[str] = Field(default_factory=list)  # checker findings that are meant here, for example "hand in" for a grab
    enter: Trans | Literal["cut", ""] = ""  # "" picks one by itself when the place changes
    life: int | None = Field(None, ge=0, le=10)  # people walking by in the city; None picks by the light
    flashback: bool = False  # an older outfit is right here, so the continuity check skips this shot
    clip: str = ""  # your own (for example AI-made) video for this shot, beside the episode file; replaces the 3D render

    @model_validator(mode="after")
    def _refs(self):
        names = {a.who for a in self.actors}
        for a in self.actors:
            if a.who not in CAST or (a.look and a.look not in CAST[a.who].get("looks", {})):
                raise ValueError(f"unknown character or look '{a.who}:{a.look}'")
        if self.spot and self.spot not in SPOTS[self.set]:
            raise ValueError(f"'{self.set}' has no spot '{self.spot}', only {SPOTS[self.set]}")
        if bad := {self.cam.on, self.cam.then and self.cam.then.on or "", *(f.on for f in self.fx), *(g for a in self.actors for g in _gazes(a))} - {"", "cam", "up", "down", "left", "right"} - names:
            raise ValueError(f"not in this shot: {sorted(bad)}")
        return self


class Voice(Strict):
    voice: str
    pitch: float = Field(1, ge=0.6, le=1.5)
    echo: bool = False
    style: Literal["energetic", "calm", "dramatic", "funny"] = "energetic"


class EpLine(Strict):
    text: str = Field(min_length=1)
    speaker: str = ""  # a cast member whose mouth moves; "" = the narrator
    pause: float = Field(0, ge=0, le=2)  # seconds of held picture after the line, for a beat to land
    mood: Mood | None = None  # the music changes here
    sfx: list[tuple[float, str]] = Field(default_factory=list)  # (share of the line, sound)
    emphasis: list[str] = Field(default_factory=list)
    shots: list[EpShot] = Field(min_length=1, max_length=5)

    @model_validator(mode="after")
    def _sounds(self):
        if bad := {k for _, k in self.sfx} - set(SFX_KINDS):
            raise ValueError(f"unknown sfx {sorted(bad)}")
        return self


class Thumb(Strict):
    line: int
    shot: int = 0
    at: float = 0.6
    text: str


class Episode(Strict):
    slug: str = Field(pattern=r"^[a-z0-9_]+$")
    title: str
    series: str = ""
    label: str = ""  # shown small at the top with the part number
    part: int = 1
    voices: dict[str, Voice]  # "" is the narrator
    mood: Mood = "dramatic"
    lines: list[EpLine] = Field(min_length=1)
    thumb: Thumb
    caption: str
    hashtags: list[str]
    pinned_comment: str
    end_card: str = "Follow for part 2"

    @model_validator(mode="after")
    def _refs(self):
        for ln in self.lines:
            if ln.speaker not in self.voices:
                raise ValueError(f"no voice for speaker '{ln.speaker}'")
        if bad := {v.voice for v in self.voices.values()} - set(KOKORO_VOICES):
            raise ValueError(f"unknown voice {sorted(bad)}")
        if self.thumb.line >= len(self.lines) or self.thumb.shot >= len(self.lines[self.thumb.line].shots):
            raise ValueError("the thumbnail points at a shot that does not exist")
        return self


# ---------- voice ----------
def speak(ctx, ep: Episode, d: Path) -> dict:
    """One wav per line, with absolute word times. Kept until the words or voices change."""
    want = [[ln.text, ep.voices[ln.speaker].model_dump(), ln.pause, len(ln.shots)] for ln in ep.lines]
    ck = d / "voice.json"
    if ck.exists() and (v := json.loads(ck.read_text()))["want"] == want and all(Path(w).exists() for w in v["wavs"]):
        return v
    tts, t, spans, words, wavs, provider = TTS(ctx.settings, ctx.db), LEAD, [], [], [], ""
    for i, ln in enumerate(ep.lines):
        v, wav = ep.voices[ln.speaker], d / f"line_{i:02d}.wav"
        r = tts.synth(ln.text, d / f"raw_{i:02d}.wav", style=v.style, voice_name=v.voice, voice_index=list(ep.voices).index(ln.speaker))
        # silence off both ends, so the next line follows at once
        trim = "silenceremove=start_periods=1:start_threshold=-46dB,areverse,silenceremove=start_periods=1:start_threshold=-46dB,areverse"
        pitch = f",asetrate={round(SR * v.pitch)},aresample={SR},atempo={1 / v.pitch:.4f}" if v.pitch != 1 else ""
        echo = ",aecho=0.8:0.7:55|110:0.32|0.2,bass=g=5:f=130" if v.echo else ""
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(r.path), "-af", trim + pitch + echo, "-ar", str(SR), "-ac", "1", str(wav)], check=True)
        Path(r.path).unlink()
        secs, provider = len(read_wav(wav)) / SR, r.provider
        spans.append([t, t + secs])
        words += [w | {"start": w["start"] + t, "end": min(w["end"], secs) + t} for w in align_words(wav, ln.text)]
        wavs.append(str(wav))
        t += max(secs + GAP + ln.pause, len(ln.shots) * (MIN_CUT + 0.07) - (0 if i else LEAD))  # a short line waits until its shots have been seen
    out = {"want": want, "spans": spans, "words": words, "wavs": wavs, "seconds": spans[-1][1] + ep.lines[-1].pause + TAIL, "provider": provider}
    ck.write_text(json.dumps(out))
    return out


def mouth_curve(wav: Path, fps: int = FPS) -> list[list[float]]:
    """[open, wide] per video frame. Hissing sounds (s, f, t) show wide lips and teeth; vowels open the jaw."""
    x = read_wav(wav)
    env, hop = envelope(x, fps), SR // fps
    out = []
    for i, e in enumerate(env):
        seg = x[i * hop:(i + 1) * hop]
        p = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
        f = np.fft.rfftfreq(len(seg), 1 / SR)
        high = float(p[f > 2600].sum() / (p.sum() + 1e-9))
        out.append([round(float(np.clip((e - 0.1) * 1.15, 0, 1)) * (1 - 0.65 * high), 3), round(min(0.35 + high * 1.3, 1), 3)])
    return out


# ---------- cutting ----------
def longest(s: EpShot) -> float:
    return MAX_TAKE if s.cam.then else MAX_CUT


def cut(ep: Episode, spans: list, seconds: float) -> list[dict]:
    """Whole-frame shot times. A line owns the time until the next line starts; its shots share that by weight."""
    out = []
    for i, ln in enumerate(ep.lines):
        a = 0 if i == 0 else round(spans[i][0] * FPS)
        b = round((spans[i + 1][0] if i + 1 < len(spans) else seconds) * FPS)
        w = np.cumsum([0, *(s.weight for s in ln.shots)]) / sum(s.weight for s in ln.shots)
        edges = [a + round(float(k) * (b - a)) for k in w]
        for k in range(len(ln.shots)):
            out.append({"line": i, "shot": k, "f0": edges[k], "frames": edges[k + 1] - edges[k]})
    long = [f"line {c['line']} shot {c['shot']}: {c['frames'] / FPS:.1f} s" for c in out
            if not MIN_CUT * FPS <= c["frames"] <= longest(ep.lines[c["line"]].shots[c["shot"]]) * FPS]
    if long:
        raise ValueError(f"shots must last {MIN_CUT}-{MAX_CUT} s ({MAX_TAKE} s when the camera travels to a second framing); add or remove shots, or change weights: {long}")
    return out


def _kit_hash() -> str:
    h = hashlib.sha1()
    for p in sorted([*KIT.glob("src/*.js"), KIT / "render.mjs"]):
        h.update(p.name.encode() + p.read_bytes())
    return h.hexdigest()


def transitions(ep: Episode, cuts: list[dict]) -> list[str]:
    """How each shot begins. A cut inside one place stays a plain cut; a new place gets a move that hides it."""
    out, prev, turn = [], None, 0
    for c in cuts:
        s = ep.lines[c["line"]].shots[c["shot"]]
        here = (s.set, s.spot, s.light)
        kind = s.enter
        if not kind and prev and here != prev:
            kind, turn = ("whip", "wipe", "zoom")[turn % 3], turn + 1
        out.append("" if kind == "cut" or not prev else kind)
        prev = here
    return out


def build_jobs(ep: Episode, cuts: list[dict], v: dict, scale: int = 1) -> list[dict]:
    jobs, curves, how = [], {}, transitions(ep, cuts)
    for n, c in enumerate(cuts):
        ln = ep.lines[c["line"]]
        job = ln.shots[c["shot"]].model_dump(exclude_none=True, exclude={"weight", "clip", "flashback", "allow", "enter"}, by_alias=True)
        for k in ("spot",):
            if not job[k]:
                del job[k]
        job |= {"seed": int(hashlib.sha1(f"{ep.slug}:{n}".encode()).hexdigest()[:6], 16), "width": W // scale, "height": H // scale, "fps": FPS,
                "frames": c["frames"] + (round(CARD_S * FPS) if n == len(cuts) - 1 else 0)}  # the last shot keeps moving under the end card
        job |= {"enter": how[n], "leave": how[n + 1] if n + 1 < len(cuts) else ""}
        for a in job["actors"]:
            if ln.speaker and a["who"] == ln.speaker:
                curve = curves.setdefault(c["line"], mouth_curve(Path(v["wavs"][c["line"]])))
                off = c["f0"] - round(v["spans"][c["line"]][0] * FPS)
                a["talk"] = [curve[i] if 0 <= i < len(curve) else [0, 0] for i in range(off, off + job["frames"])]
        job["cast"] = {a["who"]: CAST[a["who"]] for a in job["actors"]}  # in the cache key: a changed design redraws its shots
        jobs.append(job)
    return jobs


# ---------- rendering ----------
def _node(jobs: list[dict], work: Path) -> list[dict]:
    f = work / f"jobs_{os.getpid()}_{hashlib.sha1(json.dumps(jobs).encode()).hexdigest()[:8]}.json"
    f.write_text(json.dumps(jobs))
    p = subprocess.run(["node", str(KIT / "render.mjs"), str(f)], capture_output=True, text=True)
    f.unlink()
    res = [json.loads(x) for x in p.stdout.splitlines() if x.startswith("{")]
    if len(res) != len(jobs):
        raise RuntimeError(f"the renderer stopped early: {(p.stderr or p.stdout)[-1500:]}")
    return res


def _spread(jobs: list[dict], workers: int, work: Path) -> list[dict]:
    """Balance by frame count, longest first; shots of one set stay together so each worker builds few sets."""
    lanes: list[list[dict]] = [[] for _ in range(max(1, min(workers, len(jobs))))]
    for j in sorted(jobs, key=lambda j: (-(j["frames"] if "still" not in j else 0))):
        min(lanes, key=lambda x: sum(q["frames"] for q in x)).append(j)
    for x in lanes:
        x.sort(key=lambda j: (j["set"], j.get("light", "")))
    with ThreadPoolExecutor(len(lanes)) as pool:
        return [r for part in pool.map(lambda x: _node(x, work), lanes) for r in part]


def _own_clip(src: Path, frames: int, out: Path) -> None:
    """Fit an outside clip to the shot: fill the 9:16 frame, 30 FPS, exact length (the last frame holds if it is short)."""
    tmp = out.with_suffix(".part.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-an", "-vf",
                    f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,tpad=stop_mode=clone:stop=-1,format=yuv420p",
                    "-frames:v", str(frames), "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", str(tmp)], check=True)
    tmp.replace(out)


def render_clips(ep: Episode, base: Path, jobs: list[dict], cuts: list[dict], clips: Path, work: Path, workers: int, say) -> list[Path]:
    clips.mkdir(parents=True, exist_ok=True)
    kit, out, todo = _kit_hash(), [], []
    for job, c in zip(jobs, cuts):
        own = ep.lines[c["line"]].shots[c["shot"]].clip
        if own:
            src = (base / own).resolve()
            if not src.is_relative_to(base.resolve()) or not src.is_file():
                raise ValueError(f"clip '{own}' must be a file beside the episode")
            p = clips / f"{hashlib.sha1(src.read_bytes() + str(job['frames']).encode()).hexdigest()[:20]}.mp4"
            if not p.exists():
                _own_clip(src, job["frames"], p)
        else:
            p = clips / f"{hashlib.sha1((json.dumps(job, sort_keys=True) + kit).encode()).hexdigest()[:20]}.mp4"
            if not p.exists():
                todo.append({k: v for k, v in job.items() if k != "cast"} | {"out": str(p.resolve())})
        out.append(p)
    say(f"{len(jobs) - len(todo)} of {len(jobs)} shots ready, drawing {len(todo)} ({sum(j['frames'] for j in todo)} frames)")
    (work / "plan.json").write_text(json.dumps({"title": ep.title, "part": ep.part, "sections": [
        {"name": ln.text, "clips": [str(p.resolve()) for p, c in zip(out, cuts) if c["line"] == i]} for i, ln in enumerate(ep.lines)]}))  # read by status()
    if todo and (bad := [r for r in _spread(todo, workers, work) if not r["ok"]]):
        raise RuntimeError(f"{len(bad)} shots failed: {bad[0]['error']}")
    return out


# ---------- captions, sound, assembly ----------
def _ts(s: float) -> str:
    cs = round(max(s, 0) * 100)
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def captions(ep: Episode, words: list[dict], out: Path, end: float = 600, cuts: list[dict] = ()) -> Path:
    """One bold word at a time that pops in, held until the next word so the eye never loses it."""
    t, film, spans = 0.0, end, []  # (from, to, is a face filling the picture)
    for c in cuts:
        t0, t = t, t + c["frames"] / FPS
        cam, face = ep.lines[c["line"]].shots[c["shot"]].cam, ("close", "extreme")
        turn = t if not cam.then else t0 + (t - t0) * (cam.then.at + (1 - cam.then.at) * 0.3)  # the camera is on its way to the second framing
        spans += [(a, b, z in face) for a, b, z in [(t0, turn, cam.size), (turn, t, cam.then.size or cam.size if cam.then else "")] if b > a]
    spans = spans or [(0.0, end, False)]
    spans[-1] = (*spans[-1][:1], 1e9, spans[-1][2])  # the last word may outlast the last shot by a hair
    norm = lambda w: re.sub(r"[^\w']", "", w).lower()  # noqa: E731
    hot = {norm(w) for ln in ep.lines for w in ln.emphasis}
    label = re.sub(r"[{}\\]", "", f"{ep.label} \u00b7 PART {ep.part}" if ep.label else "").upper()
    rows = ["[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n\n[V4+ Styles]\n"
            "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Italic, BorderStyle, Outline, Shadow, Alignment\n"
            "Style: Word,Anton,140,&H00FFFFFF,&H00000000,&H78000000,0,0,1,9,4,5\n"
            "Style: Tag,Anton,46,&H00FFFFFF,&H00000000,&H78000000,0,0,1,5,2,5\n\n[Events]\nFormat: Layer, Start, End, Style, Text\n"]
    if label:  # which series and which part, for viewers who land in the middle
        rows += [f"Dialogue: 1,{_ts(a)},{_ts(min(b, film))},Tag,{{\\pos(540,1475)}}{label}\n" for a, b, f in spans if not f and a < film]
    for i, w in enumerate(words):
        nxt = words[i + 1]["start"] if i + 1 < len(words) else w["end"] + 0.3
        end = nxt if nxt - w["end"] < 0.35 else w["end"] + 0.12
        text = re.sub(r"[{}\\]", "", w["word"]).upper().rstrip(".,;:")
        big, col = (118, "\\c&H002FD8FF&") if norm(w["word"]) in hot else (100, "")
        t0, t1 = w["start"], max(end, w["start"] + 0.05)
        for a, b, f in [(max(a, t0), min(b, t1), f) for a, b, f in spans if a < t1 and t0 < b]:  # a word that hangs over a cut moves with it
            pop = f"\\fscx72\\fscy72{col}\\t(0,70,\\fscx{big + 10}\\fscy{big + 10})\\t(70,130,\\fscx{big}\\fscy{big})" if a == t0 else f"\\fscx{big}\\fscy{big}{col}"
            rows.append(f"Dialogue: 0,{_ts(a)},{_ts(b)},Word,{{\\pos(540,{CAPTION_Y_FACE if f else CAPTION_Y}){pop}}}{text}\n")
    out.write_text("".join(rows), encoding="utf-8")
    return out


def music_bed(ep: Episode, spans: list, seconds: float, seed: int) -> np.ndarray:
    """The mood may change at any line; beds cross over in half a second."""
    marks = [(0.0, ep.mood)] + [(spans[i][0], ln.mood) for i, ln in enumerate(ep.lines) if ln.mood and i]
    if ep.lines[0].mood:
        marks[0] = (0.0, ep.lines[0].mood)
    out, x = np.zeros(int(seconds * SR), np.float32), 0.5
    for k, (a, mood) in enumerate(marks):
        b = marks[k + 1][0] + x if k + 1 < len(marks) else seconds
        seg, n = score(mood, b - a, seed + k), int(x * SR)
        if k:
            seg[:n] *= np.linspace(0, 1, n)
        seg[-n:] *= np.linspace(1, 0, n)
        i = int(a * SR)
        out[i:i + len(seg)] += seg[:len(out) - i]
    return out


def cues(ep: Episode, spans: list, cuts: list[dict]) -> list[tuple[float, str]]:
    got = [(spans[i][0] + k * (spans[i][1] - spans[i][0]), kind) for i, ln in enumerate(ep.lines) for k, kind in ln.sfx]
    prev = None
    for c in cuts:  # a whoosh carries every change of place
        s = ep.lines[c["line"]].shots[c["shot"]]
        if prev and (s.set, s.spot) != prev:
            got.append((max(c["f0"] / FPS - 0.12, 0), "whoosh"))
        prev = (s.set, s.spot)
    return sorted(got)


def join(clips: list[Path], mix: Path, ass: Path, card: Path, at: float, out: Path) -> Path:
    lst = out.with_suffix(".txt")
    lst.write_text("".join(f"file '{p.resolve()}'\n" for p in clips))
    tmp = out.with_suffix(".part.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst.resolve()), "-i", str(mix.resolve()),
                    "-loop", "1", "-framerate", str(FPS), "-i", str(card.resolve()), "-filter_complex",
                    f"[0:v]scale={W}:{H}:flags=lanczos,ass={ass.name}:fontsdir={KIT / 'fonts'}[p];"
                    f"[2:v]format=rgba,fade=t=in:st={at:.2f}:d=0.25:alpha=1[c];[p][c]overlay=0:0:shortest=0:enable='gte(t,{at:.2f})'[v]",
                    "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-profile:v", "high", "-pix_fmt", "yuv420p",
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k",
                    "-t", f"{at + CARD_S:.3f}", "-movflags", "+faststart", str(tmp.resolve())], check=True, cwd=ass.parent)
    tmp.replace(out)
    lst.unlink()
    return out


def thumbnail(ep: Episode, clip: Path, frames: int, out: Path) -> Path:
    import textwrap
    text = "\\N".join(textwrap.wrap(re.sub(r"[{}\\]", "", ep.thumb.text).upper(), 13))
    ass = out.with_suffix(".ass")
    ass.write_text("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n\n[V4+ Styles]\n"
                   "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Italic, BorderStyle, Outline, Shadow, Alignment\n"
                   "Style: T,Anton,158,&H00FFFFFF,&H00000000,&H78000000,0,0,1,13,6,5\n\n[Events]\nFormat: Layer, Start, End, Style, Text\n"
                   f"Dialogue: 0,0:00:00.00,0:10:00.00,T,{{\\pos(540,1420)}}{text}\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(clip.resolve()), "-vf",
                    f"select=eq(n\\,{int(ep.thumb.at * (frames - 1))}),scale={W}:{H},ass={ass.name}:fontsdir={KIT / 'fonts'}", "-frames:v", "1", str(out.resolve())],
                   check=True, cwd=out.parent)
    ass.unlink()
    return out


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check_motion(ep: Episode, cuts: list[dict], jobs: list[dict], workers: int, d: Path) -> dict:
    """Every frame of every shot, tested in 3D before anything is drawn: clipping, sinking, floating, jumps, blocked or cut-off faces."""
    todo = [{k: q for k, q in j.items() if k != "cast"} | {"check": str(n)} for n, j in enumerate(jobs) if not ep.lines[cuts[n]["line"]].shots[cuts[n]["shot"]].clip]
    res = _spread(todo, workers, d) if todo else []
    if bad := [r for r in res if not r["ok"]]:
        raise RuntimeError(bad[0]["error"])
    out = []
    for r in sorted(res, key=lambda r: int(r["shot"])):
        n, c = int(r["shot"]), cuts[int(r["shot"])]
        allow = ep.lines[c["line"]].shots[c["shot"]].allow
        out += [{"shot": n, "line": c["line"], "of": c["shot"]} | f for f in r["found"] if not any(a in f["kind"] for a in allow)]
    rep = {"frames": sum(r["frames"] for r in res), "shots": len(res), "found": out}
    (d / "motion_report.json").write_text(json.dumps(rep, indent=1))
    return rep


def produce_episode(ctx, script: Path, out_root: Path, workers: int = 2, preview: bool = False, draft: bool = False, check: bool = False) -> dict:
    ep = Episode.model_validate_json(script.read_text())  # trust boundary
    if not (KIT / "node_modules").exists():
        raise RuntimeError("run `npm ci --ignore-scripts` in tiktok_studio/fantasy first")
    d, t0 = out_root / ep.slug, time.time()
    d.mkdir(parents=True, exist_ok=True)
    say = lambda s: print(f"[{time.time() - t0:6.0f}s] {s}", flush=True)  # noqa: E731
    v = speak(ctx, ep, d)
    cuts = cut(ep, v["spans"], v["seconds"])
    say(f"voice: {v['provider']}, {v['seconds']:.1f} s, {len(cuts)} shots")
    jobs = build_jobs(ep, cuts, v, 2 if draft or preview else 1)
    if check:
        return {"ok": True} | check_motion(ep, cuts, jobs, workers, d)
    if preview:
        stills = d / "stills"
        stills.mkdir(exist_ok=True)
        for old in stills.glob("*.jpg"):
            old.unlink()
        res = _spread([{k: q for k, q in j.items() if k != "cast"} | {"still": [int(j["frames"] * 0.6), str((stills / f"{n:03d}.jpg").resolve())]} for n, j in enumerate(jobs)], workers, d)
        if bad := [r for r in res if not r["ok"]]:
            raise RuntimeError(bad[0]["error"])
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(stills / "%03d.jpg"), "-vf", f"scale=270:-1,tile=8x{-(-len(jobs) // 8)}", "-frames:v", "1", str(d / "preview.jpg")], check=True)
        return {"ok": True, "preview": str(d / "preview.jpg"), "seconds": round(v["seconds"], 1), "shots": len(jobs)}

    say("testing every frame in 3D")
    motion = check_motion(ep, cuts, jobs, workers, d)
    if motion["found"] and not draft:  # drawing takes half an hour: do not start it on a scene that is known to be wrong
        return {"ok": False, "failed_checks": [{"name": "motion", "ok": False, "detail": motion["found"]}], "fix": f"see {d / 'motion_report.json'}; contact that is meant goes in the shot's `allow`"}
    clips = render_clips(ep, script.parent, jobs, cuts, ctx.settings.data_dir / "fantasy_clips", d, workers, say)
    end = sum(c["frames"] for c in cuts) / FPS
    total = end + CARD_S
    seed = int(hashlib.sha1(ep.slug.encode()).hexdigest()[:6], 16)
    mix = film_mix([(a, Path(w)) for (a, _), w in zip(v["spans"], v["wavs"])], cues(ep, v["spans"], cuts), ep.mood, total, seed, d / "mix.wav",
                   bed=music_bed(ep, v["spans"], total, seed), duck_to=0.22)  # 0.22 is -13 dB
    ass = captions(ep, v["words"], d / "captions.ass", end, cuts)
    card = end_card(json.loads((ROOT / "films" / "accounts.json").read_text()), ep.end_card, d / "card.png")
    video = join(clips, mix, ass, card, end, d / f"{ep.slug}{'_draft' if draft else ''}.mp4")
    if draft:
        say("draft done")
        return {"ok": True, "video": str(video), "draft": True}
    th = cuts.index(next(c for c in cuts if (c["line"], c["shot"]) == (ep.thumb.line, ep.thumb.shot)))
    thumb = thumbnail(ep, clips[th], jobs[th]["frames"], d / "thumbnail.png")
    say("checking")

    class Style:
        style = "fantasy"
    qc = check_film(video, Style, v["words"], {}, v["seconds"])
    qc["checks"] = [c for c in qc["checks"] if c["name"] not in ("shots_complete", "cast_consistent")]  # these read the Blender renderer's data
    streams = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,pix_fmt", "-of", "json", str(video)], capture_output=True, text=True, check=True).stdout)["streams"]
    codecs = [s["codec_name"] for s in streams]
    lens = [c["frames"] / FPS for c in cuts]
    gone = [n for n, (p, j) in enumerate(zip(clips, jobs)) if _frames(p) != j["frames"]]
    looks = {}
    for ln in ep.lines:
        for s in ln.shots:
            for a in s.actors if not s.flashback else ():
                looks.setdefault(a.who, []).append(a.look)
    back = [w for w, seq in looks.items() if len([1 for x, y in zip(seq, seq[1:]) if x != y]) >= len(set(seq)) and len(set(seq)) > 1]
    qc["checks"] += [
        {"name": "codecs", "ok": codecs == ["h264", "aac"] and streams[0]["pix_fmt"] == "yuv420p", "detail": f"{codecs} {streams[0].get('pix_fmt')}"},
        {"name": "shots_complete", "ok": not gone, "detail": f"wrong length: {gone}" if gone else f"{len(clips)} shots, every frame present"},
        {"name": "motion", "ok": not motion["found"], "detail": f"{motion['frames']} frames in {motion['shots']} shots tested in 3D: nothing passes through, sinks, floats, jumps or is cut off"},
        {"name": "length", "ok": LENGTH[0] <= total <= LENGTH[1], "detail": f"{total:.1f} s, wanted {LENGTH[0]}-{LENGTH[1]} s"},
        {"name": "pacing", "ok": all(x <= longest(ep.lines[c["line"]].shots[c["shot"]]) for x, c in zip(lens, cuts)), "detail": f"cut every {np.mean(lens):.2f} s on average, {min(lens):.2f}-{max(lens):.2f} s"},
        {"name": "look_continuity", "ok": not back, "detail": f"goes back to an earlier outfit: {back}" if back else "each outfit is worn in one unbroken stretch"},
        {"name": "captions", "ok": len(v["words"]) == sum(len(ln.text.split()) for ln in ep.lines), "detail": f"{len(v['words'])} words, centre y={CAPTION_Y}, {CAPTION_Y_FACE} under a face, of {H}"},
        {"name": "neural_voice", "ok": v["provider"] in ("kokoro", "elevenlabs", "openai"), "detail": v["provider"]},
    ]
    qc["passed"] = all(c["ok"] for c in qc["checks"])
    (d / "qc_report.json").write_text(json.dumps(qc | {"video": video.name, "needs_eyes": ["faces", "framing", "caption placement", "story"]}, indent=1))
    (d / "publish_package.json").write_text(json.dumps({
        "status": "awaiting_approval", "approved_at": None, "title": ep.title, "series": ep.series, "part": ep.part, "caption": ep.caption, "hashtags": ep.hashtags,
        "pinned_comment": ep.pinned_comment, "video": video.name, "video_sha256": _sha(video), "thumbnail": thumb.name, "qc_passed": qc["passed"],
        "duration_s": round(total, 2), "ai_generated_label": True, "made_for_kids": False}, indent=1))
    say("done")
    return {"ok": qc["passed"], "video": str(video), "thumbnail": str(thumb), "failed_checks": [c for c in qc["checks"] if not c["ok"]], "minutes": round((time.time() - t0) / 60, 1)}


def status(d: Path) -> dict | None:
    """What an episode is doing right now, worked out from the files on disk, so it can be asked at any time."""
    try:
        plan = json.loads((d / "plan.json").read_text())
    except FileNotFoundError:
        return None
    sec = []
    for s in plan["sections"]:
        done = sum(Path(c).exists() for c in s["clips"])
        now = any(Path(c + ".part.mp4").exists() for c in s["clips"])
        sec.append({"name": s["name"], "done": done, "total": len(s["clips"]), "state": "done" if done == len(s["clips"]) else "now" if now else "wait"})
    n, total = sum(s["done"] for s in sec), sum(s["total"] for s in sec)
    pack = d / "publish_package.json"
    fresh = pack.exists() and pack.stat().st_mtime > (d / "plan.json").stat().st_mtime
    return {"title": plan["title"], "part": plan["part"], "kind": "Story", "done": n, "total": total, "sections": sec,
            "stage": "Finished" if fresh else "Drawing" if n < total else "Adding sound, captions and checks"}


def _frames(p: Path) -> int:
    return int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=nb_frames", "-of", "default=nw=1:nk=1", str(p)], capture_output=True, text=True, check=True).stdout)


def approve(d: Path) -> dict:
    """The human gate: refuses a video that failed its checks or changed after them."""
    f = d / "publish_package.json"
    p = json.loads(f.read_text())
    if not p["qc_passed"]:
        raise SystemExit("not approved: the video failed its checks, see qc_report.json")
    if _sha(d / p["video"]) != p["video_sha256"]:
        raise SystemExit("not approved: the video changed after it was checked; make it again")
    p |= {"status": "approved", "approved_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    f.write_text(json.dumps(p, indent=1))
    return p
