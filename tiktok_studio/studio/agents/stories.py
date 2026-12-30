"""Agent 7 — Story Designer.

TikTok's public Content Posting API does not offer Story publishing, so this
agent produces ready-to-post 9:16 Story assets (same brand, characters, fonts and
animation style as the main video) plus posting notes. The dashboard lists them,
lets you download each one and mark it posted once you publish it in the app.
"""
from __future__ import annotations

import time

import numpy as np
from PIL import Image, ImageDraw

from ..models import CharacterSpec, Script
from ..render import audio as A
from ..render.canvas import H, W, font, hex_rgb
from ..render.compositor import RenderPlan, Renderer, TimedScene
from .base import Agent, project_dir

STORY_KINDS = ["teaser", "countdown", "poll", "behind_the_scenes", "announcement", "follow_reminder"]


class StoryDesigner(Agent):
    compute_bound = True
    name = "story_designer"
    title = "Story Designer"
    description = "Creates teaser, countdown, poll, behind-the-scenes, announcement and follow-reminder Stories."

    def execute(self, project_id=None, **_):
        p = self.db.get("projects", project_id)
        board = p["storyboard"]
        script = Script(**p["script"])
        brand = board["brand"]
        chars = {c["name"]: CharacterSpec(**c) for c in board["characters"]}
        d = project_dir(self.ctx, project_id) / "stories"
        d.mkdir(exist_ok=True)
        self.db.execute("DELETE FROM stories WHERE project_id=?", (project_id,))
        when = _slot_label(p.get("slot_at"))
        topic = script.scenes[0].on_screen_text or script.title
        env = script.scenes[1].environment if len(script.scenes) > 1 else "abstract"
        made = []

        def video(kind, scenes_data, dur, caption, notes, mood="upbeat"):
            n = len(scenes_data)
            seg = dur / n
            amp = np.zeros(int(dur * 30) + 30)
            tscenes = [TimedScene(i, i * seg, (i + 1) * seg, sd, [], amp) for i, sd in enumerate(scenes_data)]
            plan = RenderPlan(tscenes, dur, brand, chars, board["host"], handle=brand.get("handle", ""), seed=project_id,
                              show_progress=False, captions=False, extra={"style": self.ctx.ops("art_style", "world3d")})
            music = A.generate_music(mood, dur, seed=project_id)
            mix = A.mix_track(dur, [], [(0.0, "pop")] + [(s.start + 0.05, "whoosh") for s in tscenes[1:]], music, music_gain=0.6)
            wav = d / f"{kind}.wav"
            A.write_wav(wav, mix)
            out = d / f"{kind}.mp4"
            Renderer(plan, scale=self.ctx.settings.render_scale, fps=self.ctx.settings.fps).render(out, wav)
            wav.unlink(missing_ok=True)
            made.append(self.db.insert("stories", project_id=project_id, kind=kind, media_path=str(out), media_type="video",
                                       caption=caption, notes=notes, status="ready", created_at=time.time()))

        video("teaser", [
            dict(layout="title", on_screen_text=topic, environment=env, camera="push_in", effect="sparkles",
                 expression="excited", action="point", transition="cut"),
            dict(layout="outro", on_screen_text=f"NEW VIDEO {when}", environment="abstract", camera="zoom_in",
                 effect="confetti", expression="happy", action="wave", transition="whip"),
        ], 6.0, f"Something wild drops {when.lower()} 👀", "Post 2-4 hours before the main video.")

        video("countdown", [dict(layout="countdown", list_number=3, on_screen_text=f"DROPPING {when}", environment="abstract",
                                 camera="zoom_in", effect="sparkles", transition="cut")],
              3.0, "3… 2… 1…", "Post ~30 minutes before the main video.", mood="epic")

        claim = next((s.on_screen_text for s in script.scenes[1:] if s.on_screen_text and s.layout != "outro"), "")
        q = f"{claim.rstrip('…')} — true or false?" if claim else "Can you guess the answer?"
        video("poll", [dict(layout="poll", on_screen_text=q, options=["TRUE", "FALSE"], environment=env, camera="zoom_in",
                            transition="cut")], 5.0, q,
              "Add TikTok's native Poll sticker in the app (options: True / False) — stickers can't be added via API.")

        bts = d / "behind_the_scenes.jpg"
        _bts_collage([b.get("thumb") for b in board["scenes"] if b.get("thumb")], brand, bts, self.ctx.settings.render_scale)
        made.append(self.db.insert("stories", project_id=project_id, kind="behind_the_scenes", media_path=str(bts),
                                   media_type="image", caption="How today's video was made 🎬",
                                   notes="Storyboard frames straight from the production pipeline.", status="ready",
                                   created_at=time.time()))

        video("announcement", [dict(layout="announcement", on_screen_text="NEW VIDEO OUT NOW", thumb=p.get("thumb_path"),
                                    environment="abstract", camera="zoom_in", effect="confetti", transition="cut")],
              5.0, "It's live! Go watch 🔥", "Post right after the main video is confirmed published.")

        video("follow_reminder", [dict(layout="outro", on_screen_text="DON'T MISS PART 2", environment="abstract",
                                       camera="zoom_in", effect="confetti", expression="excited", action="wave",
                                       transition="cut")],
              4.0, "Follow so you don't miss the next one", "Post the evening after the video.")
        return {"stories": len(made)}


def _slot_label(ts: float | None) -> str:
    if not ts:
        return "TODAY"
    return time.strftime("%-I %p", time.localtime(ts)).replace(" ", "")


def _bts_collage(thumbs: list[str], brand: dict, out, scale: float):
    w, h = int(W * scale), int(H * scale)
    img = Image.new("RGB", (w, h), hex_rgb(brand.get("dark", "#0E0E1A")))
    d = ImageDraw.Draw(img)
    f = font("Inter-Black", int(86 * scale))
    title = "BEHIND THE SCENES"
    d.text(((w - f.getlength(title)) / 2, int(140 * scale)), title, font=f, fill=hex_rgb(brand.get("accent", "#FFD166")))
    cols, pad = 3, int(30 * scale)
    tw = (w - pad * (cols + 1)) // cols
    th = int(tw * 16 / 9)
    for i, t in enumerate(thumbs[:9]):
        try:
            im = Image.open(t).convert("RGB").resize((tw, th), Image.LANCZOS)
        except OSError:
            continue
        x = pad + (i % cols) * (tw + pad)
        y = int(300 * scale) + (i // cols) * (th + pad)
        if y + th > h:
            break
        img.paste(im, (x, y))
        fs = font("Inter-Black", int(40 * scale))
        d.rounded_rectangle((x + 8, y + 8, x + 8 + int(70 * scale), y + 8 + int(56 * scale)), radius=int(14 * scale),
                            fill=hex_rgb(brand.get("primary", "#7C5CFF")))
        d.text((x + 8 + int(18 * scale), y + 8 + int(6 * scale)), str(i + 1), font=fs, fill=(255, 255, 255))
    img.save(out, quality=90)
