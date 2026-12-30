"""`studio film`: a FilmScript JSON to a finished, QA-checked vertical film, resumable across runs."""
import hashlib
import json
import re
import subprocess
import time
from pathlib import Path

from studio.agents.base import project_dir
from studio.film.align import align_words
from studio.film.assemble import assemble, subtitles_ass
from studio.film.audio import film_cues, film_mix
from studio.film.blender_env import run_shot
from studio.film.cartoon_env import run_cartoon
from studio.film.driver import render_shots, shot_key
from studio.film.faces import face_set
from studio.film.layout import end_card, paper_frame
from studio.film.models import FilmScript
from studio.film.qa import check_film, narration_length_ok
from studio.film.series import lock_series
from studio.film.timing import plan_shots
from studio.render.audio import MOODS
from studio.integrations.tts import KOKORO_VOICES, TTS

LEAD, GAP, TAIL = 0.3, 0.25, 0.6  # seconds of air before, between and after narration lines
CARD_S = 2.6  # seconds the end card with the channel names stays up (low poly films)
ACCOUNTS = Path(__file__).resolve().parents[2] / "films" / "accounts.json"
SIZE = {"blocky": (720, 1280, 8), "toon": (800, 450, 4), "lowpoly": (1080, 1920, 0), "cartoon": (1080, 1920, 0), "drama": (1080, 608, 0), "music": (1080, 1920, 0)}  # width, height, Eevee samples per style


FULL = ("lowpoly", "cartoon", "music")  # full screen, 30 fps, title and end cards


def _safe(name: str) -> str:  # same rule as blender.rig.safe, which cannot be imported without bpy
    return re.sub(r"[^A-Za-z0-9_-]", "_", name)


def _voice(ctx, script: FilmScript, d: Path) -> dict:
    """Stage 3: one wav per line plus absolute word times; reused on resume when the narration is unchanged."""
    ck = d / "voice.json"
    narr = [[ln.narration, script.voices.get(ln.speaker, "")] for ln in script.lines]
    if bad := {v for _, v in narr if v} - set(KOKORO_VOICES):
        raise ValueError(f"unknown voice: {sorted(bad)}")
    if ck.exists():
        v = json.loads(ck.read_text())
        if v["narration"] == narr:
            return v
    tts = TTS(ctx.settings, ctx.db, project_id=None)
    voice_name = ((ctx.ops("voice", {}) or {}).get("voices") or [None])[0]
    t, spans, words, wavs = LEAD, [], [], []
    for i, (text, own) in enumerate(narr):
        r = tts.synth(text, d / f"line_{i:02d}.wav", style="calm" if script.style == "drama" else "dramatic", voice_name=own or voice_name)
        spans.append((t, t + r.duration))
        words += [w | {"start": w["start"] + t, "end": w["end"] + t} for w in align_words(r.path, text)]
        wavs.append(str(r.path))
        t += r.duration + GAP
    v = {"narration": narr, "spans": spans, "words": words, "wavs": wavs, "seconds": spans[-1][1] + TAIL}
    ck.write_text(json.dumps(v))
    return v


def _jobs(script: FilmScript, times, faces_dir: Path) -> list[dict]:
    sets = {s.id: s.model_dump() for s in script.sets}
    mons = {m.id: m.model_dump() for m in script.monsters}
    jobs = []
    w, h, samples = SIZE[script.style]
    for i, t in enumerate(times):
        shot = script.lines[t.line].shots[t.shot]
        seed = int(hashlib.sha1(f"{script.title}:{i}".encode()).hexdigest()[:6], 16)
        jobs.append({"shot": shot.model_dump(), "cast": [script.dressed(c.name, c.look).model_dump() for c in shot.characters], "sets": [sets[shot.set]],
                     "monsters": [mons[shot.monster]] if shot.monster else [], "faces_dir": str(faces_dir),
                     "frames": t.frames, "width": w, "height": h, "seed": seed, "samples": samples,
                     "style": script.style} | ({"sub": 2} if script.style in (*FULL, "drama") else {}))
    if script.style == "music":  # the sets move with the song's own beat, and a new place comes in with a whip or a flash
        ids = [(t.line, script.lines[t.line].shots[t.shot].set) for t in times]
        for i, (j, t) in enumerate(zip(jobs, times)):
            j |= {"bpm": MOODS[script.music_mood][0], "t0": round(t.start, 3)}
            for side, k in (("cut_in", i - 1), ("cut_out", i + 1)):
                if 0 <= k < len(jobs) and ids[k][1] != ids[i][1]:
                    new = script.lines[ids[max(i, k)][0]]  # the line that opens in the new place
                    j[side] = "flash" if {"boom", "impact"} & set(new.sfx) else "whip"
    return jobs


def runner_for(style: str):
    return run_cartoon if style in ("cartoon", "drama", "music") else run_shot


def _thumb(video: Path, at: float, out: Path) -> Path:
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{at:.2f}", "-i", str(video), "-frames:v", "1", str(out)],
                   check=True, capture_output=True)
    return out


def produce_film(ctx, orch, acct: int, script_path: str, clips_dir: Path, max_seconds: float | None,
                 resume: int | None = None, runner=None) -> dict:
    script = FilmScript.model_validate_json(Path(script_path).read_text())  # trust boundary
    runner = runner or runner_for(script.style)
    script = lock_series(ctx.db, script)
    if resume:
        pid = resume
        if not ctx.db.get("projects", pid):
            raise ValueError(f"project {pid} not found")
    else:
        cid = ctx.db.insert("concepts", account_id=acct, title=script.title, format=f"{script.style}_film", niche="",
                            hook=script.hook, angle="", score=0, status="selected", created_at=time.time())
        pid = orch.create_project(cid, enqueue=False)
    ctx.db.update("projects", pid, script=script.model_dump(), caption=script.caption, hashtags=script.hashtags,
                  stage="film_voice", status="producing")
    d = project_dir(ctx, pid) / "film"
    d.mkdir(parents=True, exist_ok=True)
    clips_dir = Path(clips_dir)

    v = _voice(ctx, script, d)
    if not narration_length_ok(v["seconds"], script.style):
        msg = f"narration {v['seconds']:.1f} s outside {'60–175' if script.style == 'drama' else '60–90'} s"
        ctx.db.update("projects", pid, status="failed", error=msg)
        raise ValueError(msg)

    times = plan_shots(script.lines, [tuple(s) for s in v["spans"]], total=v["seconds"])
    faces_dir = clips_dir / "faces"
    for c in script.cast if script.style == "blocky" else ():  # toon faces are modelled dot eyes
        face_set(c, faces_dir / _safe(c.name))
    jobs = _jobs(script, times, faces_dir)
    ctx.db.update("projects", pid, stage="film_render")
    deadline = time.time() + max_seconds if max_seconds is not None else None
    res = render_shots(ctx.settings, jobs, clips_dir, d / "work", deadline, runner=runner)
    base = {"project_id": pid, "new_clips": [str(p) for p in res["new_clips"]], "part": script.part,
            "parts": script.parts, "series_id": script.series_id, "duration": round(v["seconds"], 2),
            "video": None, "thumb": None, "qa_passed": False, "failed_checks": [], "cast_sheet": None, "stories": []}
    if res["failed"]:
        err = "; ".join(f"{k}: {e}" for k, e in res["failed"].items())[:2000]
        ctx.db.update("projects", pid, status="failed", error=f"shots failed: {err}")
        return base | {"status": "failed", "failed_shots": res["failed"]}
    if res["pending"]:
        ctx.db.update("projects", pid, stage="film_render", status="partial")
        return base | {"status": "partial", "pending": len(res["pending"])}

    keys = [shot_key(j) for j in jobs]
    hold = CARD_S if script.style in FULL else 0.0
    mix = film_mix([(s[0], Path(w)) for s, w in zip(v["spans"], v["wavs"])], film_cues(script.lines, times),
                   script.music_mood, v["seconds"] + hold, pid, d / "mix.wav")
    emphasis = {w for ln in script.lines for w in ln.emphasis}
    ass = subtitles_ass(v["words"], emphasis, d / "subs.ass", style=script.style, song=(script.song, script.artist),
                        labels=[(a, b, ln.claim) for ln, (a, b) in zip(script.lines, v["spans"]) if ln.claim != "fact"],
                        title=script.title + (f" (part\u00a0{script.part})" if script.parts > 1 else ""))
    frame = None
    if script.style in ("toon", "drama"):
        frame = paper_frame(script.title, f"Part {script.part}" if script.parts > 1 else "", d / "frame.png", burst=script.style == "drama")
    video = assemble([clips_dir / f"{k}.mp4" for k in keys], mix, ass, d / "film.mp4", frame=frame, card_s=hold,
                     card=end_card(json.loads(ACCOUNTS.read_text()),
                                   f"Part {script.part + 1} is next" if script.part < script.parts else "Follow the story",
                                   d / "card.png") if hold else None)
    if script.style == "music":  # the same pictures with the voice alone, for the owner to add the real song in the app
        voice = film_mix([(s[0], Path(w)) for s, w in zip(v["spans"], v["wavs"])], [], script.music_mood, v["seconds"] + hold, pid, d / "voice_only.wav", music=False)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(voice), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                        "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(d / "film_voice.mp4")], check=True, capture_output=True)
    sigs = [json.loads((clips_dir / f"{k}.json").read_text()).get("signatures", {}) for k in keys]
    for sig, job in zip(sigs, jobs):  # a character must look the same in every shot of the same look
        for c in job["shot"]["characters"]:
            if c["look"] and c["name"] in sig:
                sig[f"{c['name']}:{c['look']}"] = sig.pop(c["name"])
    qa = check_film(video, script, v["words"], res | {"signatures": sigs}, v["seconds"])
    hook = times[0]
    thumb = _thumb(video, (hook.start + hook.end) / 2, d / "thumb.jpg")
    status = "done" if qa["passed"] else "qa_failed"
    ctx.db.update("projects", pid, video_path=str(video), thumb_path=str(thumb), qa=qa, stage="done", status=status,
                  timeline={"duration": v["seconds"]})
    return base | {"status": status, "video": str(video), "thumb": str(thumb), "qa_passed": qa["passed"],
                   "failed_checks": [c["name"] for c in qa["checks"] if not c["ok"]]}
