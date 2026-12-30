"""Voice actor, Agent 5 — Animator, Agent 6 — Video Editor."""
from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np

from ..integrations.images import ImageGen
from ..integrations.tts import TTS
from ..models import CharacterSpec, Script
from ..render import audio as A
from ..render.compositor import RenderPlan, Renderer, TimedScene
from ..render.sheet import character_sheet
from .base import Agent, project_dir

SCENE_GAP = 0.18
OUTRO_TAIL = 0.8


class VoiceActor(Agent):
    compute_bound = True
    name = "voice"
    title = "Voice Actor"
    description = "Narrates every scene (one voice per character), measures word timings for captions and lip sync."

    def execute(self, project_id=None, **_):
        p = self.db.get("projects", project_id)
        script = Script(**p["script"])
        board = p["storyboard"]
        names = [c["name"] for c in board["characters"]]
        vcfg = self.ctx.ops("voice", {}) or {}
        tts = TTS(self.ctx.settings, self.db, self.ctx.transport, project_id=project_id)
        d = project_dir(self.ctx, project_id) / "voice"
        d.mkdir(exist_ok=True)
        t = 0.0
        scenes, providers, licenses = [], set(), set()
        for i, s in enumerate(script.scenes):
            speaker = s.speaker or board["host"]
            vi = names.index(speaker) if speaker in names else 0
            style = vcfg.get("style", "energetic")
            names_cfg = vcfg.get("voices") or []  # optional [host voice, sidekick voice] preset
            res = tts.synth(s.narration, d / f"scene_{i:02d}.wav", style=style, voice_index=vi,
                            preferred=vcfg.get("provider", "auto"), language=vcfg.get("language", "en"),
                            voice_name=names_cfg[vi] if vi < len(names_cfg) else None)
            providers.add(res.provider)
            licenses.add(res.license)
            dur = res.duration + SCENE_GAP + (OUTRO_TAIL if i == len(script.scenes) - 1 else 0)
            words = [{"word": w["word"], "start": round(t + w["start"], 3), "end": round(t + w["end"], 3)} for w in res.words]
            scenes.append({"index": i, "start": round(t, 3), "end": round(t + dur, 3), "audio": str(res.path), "words": words})
            t += dur
        assets = [a for a in (p.get("assets") or []) if a.get("kind") != "voice"]
        assets += [{"kind": "voice", "provider": prov, "license": lic} for prov, lic in zip(sorted(providers), sorted(licenses))]
        self.db.update("projects", project_id, timeline={"scenes": scenes, "duration": round(t, 3)}, assets=assets)
        return {"duration": round(t, 2), "scenes": len(scenes), "provider": ",".join(sorted(providers))}


def build_plan(ctx, project: dict, fps: int) -> tuple[RenderPlan, np.ndarray]:
    board, tl, script = project["storyboard"], project["timeline"], Script(**project["script"])
    voice = np.zeros(int((tl["duration"] + 1) * A.SR), np.float32)
    for sc in tl["scenes"]:
        data = A.read_wav(sc["audio"])
        start = int(sc["start"] * A.SR)
        voice[start:start + len(data)] += data[: len(voice) - start]
    env = A.envelope(voice, fps)
    scenes = []
    for sc, s, b in zip(tl["scenes"], script.scenes, board["scenes"]):
        data = s.model_dump()
        data.update({k: b[k] for k in ("camera", "transition", "speaker") if b.get(k)})
        scenes.append(TimedScene(sc["index"], sc["start"], sc["end"], data, sc["words"], env, b.get("bg_image")))
    chars = {c["name"]: CharacterSpec(**c) for c in board["characters"]}
    brand = board["brand"]
    seed = int(hashlib.sha1(project["title"].encode()).hexdigest()[:6], 16)
    plan = RenderPlan(scenes=scenes, duration=tl["duration"], brand=brand, characters=chars, host=board["host"],
                      handle=brand.get("handle", "@yourhandle"), seed=seed,
                      extra={"style": ctx.ops("art_style", "world3d"), "format": script.format, "sets": {x.id: x.model_dump() for x in script.sets}})
    return plan, voice


class Animator(Agent):
    compute_bound = True
    name = "animator"
    title = "Animator"
    description = "Generates backgrounds (AI or procedural), stages characters and renders storyboard frames."

    def execute(self, project_id=None, **_):
        p = self.db.get("projects", project_id)
        board = p["storyboard"]
        script = Script(**p["script"])
        d = project_dir(self.ctx, project_id)
        img = ImageGen(self.ctx.settings, self.db, self.ctx.transport, project_id=project_id)
        assets = [a for a in (p.get("assets") or []) if a.get("kind") not in ("background", "character", "art")]
        ai = 0
        for b, s in zip(board["scenes"], script.scenes):
            if b.get("use_ai_image") and img.enabled:
                try:
                    res = img.background(s.image_prompt, self.ctx.settings.media_dir / "image_cache")
                    if res:
                        b["bg_image"], lic = str(res[0]), res[1]
                        assets.append({"kind": "background", "provider": "openai", "license": lic, "path": b["bg_image"]})
                        ai += 1
                except Exception as e:  # fall back to procedural environment
                    self.log(f"AI background failed for scene {b['index']}: {e}", "warning", project_id)
        assets.append({"kind": "art", "provider": "procedural", "license": "Original procedural artwork generated by the studio."})
        self.db.update("projects", project_id, storyboard=board, assets=assets)
        p = self.db.get("projects", project_id)
        plan, _ = build_plan(self.ctx, p, self.ctx.settings.fps)
        r = Renderer(plan, scale=0.3, fps=self.ctx.settings.fps)
        sb = d / "storyboard"
        sb.mkdir(exist_ok=True)
        for b, sc in zip(board["scenes"], plan.scenes):
            t = sc.start + min(1.2, (sc.end - sc.start) * 0.6)
            path = r.still(t, sb / f"scene_{b['index']:02d}.jpg")
            b["thumb"] = str(path)
        self.db.update("projects", project_id, storyboard=board)
        return {"frames": len(board["scenes"]), "ai_backgrounds": ai}


class VideoEditor(Agent):
    compute_bound = True
    name = "editor"
    title = "Video Editor"
    description = "Composes music, SFX and narration, renders the final 1080x1920 H.264 video, thumbnail and subtitles."

    def execute(self, project_id=None, **_):
        p = self.db.get("projects", project_id)
        fps = self.ctx.settings.fps
        plan, voice = build_plan(self.ctx, p, fps)
        d = project_dir(self.ctx, project_id)
        mood = p["storyboard"].get("music_mood", "upbeat")
        music = A.generate_music(mood, plan.duration + 0.5, seed=plan.seed)
        events = [(0.0, "boom")]
        for sc in plan.scenes:
            if sc.index and sc.data.get("transition") in ("whip", "zoom", "slide_up"):
                events.append((max(0, sc.start - 0.12), "whoosh"))
            if sc.data.get("layout") == "list_item":
                events.append((sc.start + 0.05, "ding"))
            elif sc.data.get("on_screen_text"):
                events.append((sc.start + 0.08, "pop"))
            cues = list(sc.data.get("sfx") or [])
            if sc.index and sc.data.get("transition") == "door" and "door" not in cues:
                cues.append("door")
            events += [(max(0, sc.start - (1.5 if c == "riser" else 0.05)), c) for c in cues]  # a riser ends as the scene lands
        mixed = A.mix_track(plan.duration, [(0.0, voice)], events, music)
        mix_path = d / "mix.wav"
        A.write_wav(mix_path, mixed)

        def progress(f):
            self.db.update("projects", project_id, progress=round(0.55 + 0.35 * f, 3))

        out = d / "video.mp4"
        lufs = (self.ctx.ops("qa", {}) or {}).get("target_lufs", -14.0)
        Renderer(plan, scale=self.ctx.settings.render_scale, fps=fps).render(out, mix_path, progress, lufs)
        thumb = Renderer(plan, scale=self.ctx.settings.render_scale, fps=fps).still(min(1.0, plan.duration / 3), d / "thumb.jpg")
        srt = d / "captions.srt"
        srt.write_text(_srt(p["timeline"]["scenes"]))
        sheet = character_sheet(list(plan.characters.values()), d / "cast_sheet.png")
        assets = [a for a in (p.get("assets") or []) if a.get("kind") not in ("music", "sfx", "cast_sheet")]
        assets.append({"kind": "cast_sheet", "provider": "procedural", "path": str(sheet),
                       "license": "Original procedural artwork generated by the studio."})
        assets += [{"kind": "music", "provider": "procedural", "license": f"Original music generated by the studio ({mood})."},
                   {"kind": "sfx", "provider": "procedural", "license": "Original synthesized sound effects."}]
        h = hashlib.sha256(out.read_bytes()).hexdigest()
        self.db.update("projects", project_id, video_path=str(out), thumb_path=str(thumb), srt_path=str(srt),
                       assets=assets, content_hash=h)
        return {"video": out.name, "duration": round(plan.duration, 2), "mood": mood}


def _srt(scenes: list[dict]) -> str:
    def ts(x):
        ms = int(round(x * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    out, n = [], 1
    for sc in scenes:
        words = sc["words"]
        for i in range(0, len(words), 6):
            grp = words[i:i + 6]
            out.append(f"{n}\n{ts(grp[0]['start'])} --> {ts(grp[-1]['end'] + 0.1)}\n{' '.join(w['word'] for w in grp)}\n")
            n += 1
    return "\n".join(out)
