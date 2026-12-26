"""Scene compositor: turns a timed render plan into 1080x1920 frames and an H.264 file.

Layer order per frame: far environment → near environment (parallax) → particles →
characters → layout graphics (headline sticker, list badge, fact card…) →
animated captions → retention progress bar. Scene changes use real transitions
(whip, zoom, slide, flash, fade) blended from the previous scene's last frame.

TikTok safe zone respected: key content stays inside x 60–960, y 150–1440.
"""
from __future__ import annotations

import math
import zlib
import multiprocessing
import os
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from ..models import CharacterSpec
from . import characters as ch
from . import cinematic, world3d
from .canvas import H, W, clamp, draw_text_block, ease_out_back, ease_out_cubic, font, hex_rgb, shade, spring, wrap
from .effects import draw_particles
from .environments import Camera, build_layers, view

TRANSITION_S = 0.28
SUBJECT_Z = 6.0  # world3d: metres from the origin to where the speaker stands
SAFE = (60, 150, 960, 1440)


END_CARD_S = 2.5  # like + subscribe popup length at the end of every short


@dataclass
class TimedScene:
    index: int
    start: float
    end: float
    data: dict                       # Scene model as dict
    words: list[dict]                # [{word,start,end}] absolute times
    amp: np.ndarray                  # per-frame mouth amplitude (absolute frame index from 0)
    bg_image: str | None = None


@dataclass
class RenderPlan:
    scenes: list[TimedScene]
    duration: float
    brand: dict
    characters: dict[str, CharacterSpec]
    host: str
    handle: str = "@yourhandle"
    seed: int = 1
    show_progress: bool = True
    captions: bool = True
    extra: dict = field(default_factory=dict)


class Renderer:
    def __init__(self, plan: RenderPlan, scale: float = 1.0, fps: int = 30):
        self.plan, self.s, self.fps = plan, scale, fps
        self.size = (int(W * scale), int(H * scale))
        self._layers: dict[int, tuple] = {}
        self._prev_frame: Image.Image | None = None
        self._prev_scene = -1
        self.brand = plan.brand
        self.primary = hex_rgb(self.brand.get("primary", "#7C5CFF"))
        self.accent = hex_rgb(self.brand.get("accent", "#FFD166"))
        self.dark = hex_rgb(self.brand.get("dark", "#0E0E1A"))

    # ---- helpers ------------------------------------------------------------
    def S(self, v):
        return int(v * self.s)

    def scene_at(self, t: float) -> TimedScene:
        for sc in self.plan.scenes:
            if t < sc.end:
                return sc
        return self.plan.scenes[-1]

    def layers(self, sc: TimedScene):
        if sc.index not in self._layers:
            if len(self._layers) > 3:
                self._layers.pop(next(iter(self._layers)))
            self._layers[sc.index] = build_layers(sc.data.get("environment", "abstract"), self.brand, self.s,
                                                  self.plan.seed * 100 + sc.index, sc.bg_image)
        return self._layers[sc.index]

    def char_spec(self, name: str) -> CharacterSpec:
        cs = self.plan.characters
        return cs.get(name) or cs.get(self.plan.host) or next(iter(cs.values()))

    # ---- frame --------------------------------------------------------------
    def frame(self, t: float) -> Image.Image:
        return self._end_card(self._frame(t), t)

    def _end_card(self, img: Image.Image, t: float) -> Image.Image:
        """Like + subscribe popup over the last END_CARD_S seconds, after transitions so their blend stays clean."""
        lt = t - (self.plan.duration - END_CARD_S)
        if lt < 0:
            return img
        S, (w, h) = self.S, img.size
        f = font("Inter-Black", S(52))
        pills = [("LIKE", (255, 255, 255), (20, 20, 20), 0.0), ("SUBSCRIBE", (204, 0, 0), (255, 255, 255), 0.25)]
        sizes = [(int(f.getlength(txt)) + S(110), S(104)) for txt, *_ in pills]
        x = (w - sum(pw for pw, _ in sizes) - S(30)) // 2
        cy = int(h * 0.8)
        img = img.convert("RGBA")
        for (txt, bg, fg, delay), (pw, ph) in zip(pills, sizes):
            k = ease_out_back(clamp((lt - delay) / 0.4))
            if txt == "SUBSCRIBE" and lt > 0.8:
                k *= 1 + 0.06 * math.sin((lt - 0.8) * 2 * math.pi * 1.5)  # pulse to draw the tap
            if k > 0.02:
                pill = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
                d = ImageDraw.Draw(pill)
                d.rounded_rectangle((0, 0, pw - 1, ph - 1), radius=ph // 2, fill=(*bg, 245), outline=(0, 0, 0, 160), width=S(4))
                d.text((pw // 2, ph // 2), txt, font=f, fill=fg, anchor="mm")
                sw, sh = max(1, int(pw * k)), max(1, int(ph * k))
                img.alpha_composite(pill.resize((sw, sh)), (x + (pw - sw) // 2, cy - sh // 2))
            x += pw + S(30)
        return img.convert("RGB")

    def _frame(self, t: float) -> Image.Image:
        sc = self.scene_at(t)
        lt = t - sc.start
        dur = max(0.01, sc.end - sc.start)
        u = clamp(lt / dur)
        far, near = self.layers(sc)
        if self.plan.extra.get("style") == "cinematic":
            img = cinematic.frame(self, sc, t, lt, u)
            img.alpha_composite(self._vignette())
            if self.plan.captions:
                cinematic.captions(self, img, sc, t)
            if self.plan.show_progress:
                self._progress(img, t)
            return self._transition(img.convert("RGB"), sc, lt)
        if self.plan.extra.get("style") == "world3d":
            return self._transition(self._world_frame(sc, t, lt, u).convert("RGB"), sc, lt)
        z, px, py = Camera(sc.data.get("camera", "static")).at(u, t)
        img = view(far, z, px, py, 0.0, self.size).convert("RGBA")
        nv = view(near, z, px, py, 1.0, self.size)
        img.alpha_composite(nv)

        draw_particles(img, sc.data.get("effect", "none"), t, self.plan.seed + sc.index, self.s)
        # gentle vignette for depth & legibility
        img.alpha_composite(self._vignette())

        layout = sc.data.get("layout", "character")
        getattr(self, f"_layout_{layout}", self._layout_character)(img, sc, t, lt, z)

        if self.plan.captions:
            self._captions(img, sc, t)
        if self.plan.show_progress:
            self._progress(img, t)
        self._hook_punch(img, sc, lt)

        out = img.convert("RGB")
        out = self._transition(out, sc, lt)
        return out

    def _world_frame(self, sc: TimedScene, t, lt, u) -> Image.Image:
        """world3d style: layouts draw onto a transparent overlay; their characters become actors in the 3D world."""
        self._actors = []
        overlay = Image.new("RGBA", self.size, (0, 0, 0, 0))
        draw_particles(overlay, sc.data.get("effect", "none"), t, self.plan.seed + sc.index, self.s)
        layout = sc.data.get("layout", "character")
        getattr(self, f"_layout_{layout}", self._layout_character)(overlay, sc, t, lt, 1.0)
        world = world3d.world_for(sc.data.get("environment", "city"), self.plan.seed * 100 + sc.index,
                                  tuple(sorted((k, str(v)) for k, v in self.brand.items())))
        cam = world3d.camera_path(sc.data.get("camera", "static"), u, t, SUBJECT_Z)
        img = world.render(cam, self.s * world3d.SS, world.preset, self._actors)
        img = img.resize(self.size, Image.LANCZOS).convert("RGBA")
        img.alpha_composite(self._vignette())
        img.alpha_composite(overlay)
        if self.plan.captions:
            self._captions(img, sc, t)
        if self.plan.show_progress:
            self._progress(img, t)
        self._hook_punch(img, sc, lt)
        self._actors = None
        return img

    def _vignette(self):
        if not hasattr(self, "_vig"):
            w, h = self.size
            y, x = np.ogrid[:h, :w]
            d = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2)
            a = np.clip((d - 0.75) * 160, 0, 120).astype(np.uint8)
            v = np.zeros((h, w, 4), np.uint8)
            v[..., 3] = a
            self._vig = Image.fromarray(v, "RGBA")
        return self._vig

    # ---- characters ---------------------------------------------------------
    def _draw_char(self, img, name, x, y_feet, scale, sc: TimedScene, t, lt, z=1.0, speaking=True,
                   expression=None, action=None, look=0):
        spec = self.char_spec(name)
        fi = int(t * self.fps)
        amp = float(sc.amp[fi]) if speaking and fi < len(sc.amp) else 0.0
        mouth = ch.mouth_level(amp) if speaking else 0
        blink = ch.is_blinking(t, zlib.crc32(spec.name.encode()) % 97)
        expr = expression or sc.data.get("expression", "neutral")
        act = action or sc.data.get("action", "talk")
        if not speaking and act in ("talk", "wave", "point"):
            act = "idle"
        arms = ch.arm_angles(act, t)
        if getattr(self, "_actors", None) is not None:  # world3d: stand in the world instead of on the overlay
            spr = world3d.base_sprite(spec, expr, mouth, blink, arms, look)
            wx = (x - W / 2) / (W / 2) * 1.8
            wz = SUBJECT_Z + (0 if speaking else 0.5)
            pop = spring(lt / 0.45) if lt < 0.9 else 1.0  # same entrance pop as the flat style
            lift = 0.025 * (1 + math.sin(t * 2 * math.pi * 1.1))  # gentle idle bob
            if act == "celebrate":
                lift += 0.35 * abs(math.sin(t * 2 * math.pi * 2.5))
            hm = 1.75 * min(1.0, scale / 0.75) * (1 + (0.02 * amp if speaking else 0)) * pop
            self._actors.append((wx, wz, spr, hm, lift))
            return
        scale *= z
        spr = ch.sprite(spec, expr, mouth, blink, arms, look, self.s * scale)
        # entrance pop + idle bob + talking squash
        pop = spring(lt / 0.45) if lt < 0.9 else 1.0
        bob = math.sin(t * 2 * math.pi * 1.1) * 6 * self.s
        squash = 1 + (0.03 * amp if speaking else 0)
        if act == "celebrate":
            bob -= abs(math.sin(t * 2 * math.pi * 2.5)) * 30 * self.s
        sw, sh = max(1, int(spr.width * (2 - squash) * pop)), max(1, int(spr.height * squash * pop))
        if (sw, sh) != spr.size:
            spr = spr.resize((sw, sh), Image.BILINEAR)
        X = int(self.S(x) - sw / 2)
        Y = int(self.S(y_feet) - sh + bob)
        img.alpha_composite(spr, (X, Y)) if 0 <= X and X + sw <= img.width and Y + sh <= img.height and Y >= 0 else img.paste(spr, (X, Y), spr)

    # ---- layouts ------------------------------------------------------------
    def _headline(self, img, text, lt, box=(80, 190, 1000, 520), size=92, color=None, rot=-2.0):
        if not text:
            return
        p = spring(lt / 0.5)
        if p <= 0.02:
            return
        col = color or self.primary
        S = self.S
        f = font(self.brand.get("font_heading", "Inter-ExtraBold"), S(size))
        lines = wrap(text.upper(), f, S(box[2] - box[0] - 80))
        lh = int(f.size * 1.12)
        tw = int(max(f.getlength(l) for l in lines)) + S(70)
        th = lh * len(lines) + S(50)
        layer = Image.new("RGBA", (tw + S(20), th + S(20)), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        d.rounded_rectangle((S(10), S(16), tw + S(10), th + S(16)), radius=S(34), fill=(0, 0, 0, 90))
        d.rounded_rectangle((0, 0, tw, th), radius=S(34), fill=(*col, 255))
        y = S(25)
        for l in lines:
            lw = f.getlength(l)
            d.text(((tw - lw) / 2, y), l, font=f, fill=(255, 255, 255), stroke_width=max(1, S(3)), stroke_fill=shade(col, -0.5))
            y += lh
        layer = layer.rotate(rot, resample=Image.BICUBIC, expand=True)
        if p != 1:
            layer = layer.resize((max(1, int(layer.width * p)), max(1, int(layer.height * p))), Image.BILINEAR)
        cx, cy = S((box[0] + box[2]) / 2), S((box[1] + box[3]) / 2)
        img.alpha_composite(layer, (max(0, cx - layer.width // 2), max(0, cy - layer.height // 2)))

    def _layout_character(self, img, sc, t, lt, z):
        self._headline(img, sc.data.get("on_screen_text", ""), lt)
        self._draw_char(img, sc.data.get("speaker") or self.plan.host, 540, 1330, 1.0, sc, t, lt, z)

    def _layout_title(self, img, sc, t, lt, z):
        self._headline(img, sc.data.get("on_screen_text", "") or sc.data.get("narration", "")[:40], lt,
                       box=(70, 200, 1010, 760), size=104, rot=-3)
        self._draw_char(img, sc.data.get("speaker") or self.plan.host, 780, 1420, 0.62, sc, t, lt, z, look=-1)

    def _layout_list_item(self, img, sc, t, lt, z):
        S = self.S
        n = sc.data.get("list_number")
        p = ease_out_back(lt / 0.45)
        if n is not None and p > 0.02:
            r = S(105) * p
            cx, cy = S(190), S(330)
            d = ImageDraw.Draw(img)
            d.ellipse((cx - r + S(8), cy - r + S(12), cx + r + S(8), cy + r + S(12)), fill=(0, 0, 0, 90))
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(*self.accent, 255), outline=(255, 255, 255), width=max(1, S(8)))
            f = font("Inter-Black", int(S(110) * p) or 1)
            txt = f"#{n}"
            d.text((cx - f.getlength(txt) / 2, cy - f.size * 0.62), txt, font=f, fill=self.dark)
        self._headline(img, sc.data.get("on_screen_text", ""), max(0, lt - 0.15), box=(300, 190, 1010, 500), size=80, rot=2)
        self._draw_char(img, sc.data.get("speaker") or self.plan.host, 540, 1340, 0.95, sc, t, lt, z,
                        action=sc.data.get("action") if sc.data.get("action") != "talk" else "point")

    def _layout_fact_card(self, img, sc, t, lt, z):
        S = self.S
        p = ease_out_cubic(lt / 0.5)
        y_off = int((1 - p) * S(120))
        card = (S(90), S(200) + y_off, S(990), S(700) + y_off)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((card[0] + S(10), card[1] + S(16), card[2] + S(10), card[3] + S(16)), radius=S(44), fill=(0, 0, 0, int(80 * p)))
        d.rounded_rectangle(card, radius=S(44), fill=(255, 255, 255, int(245 * p)))
        d.rounded_rectangle((card[0], card[1], card[2], card[1] + S(24)), radius=S(12), fill=(*self.primary, int(255 * p)))
        bx, by = card[0] + S(70), card[1] + S(90)
        d.ellipse((bx - S(42), by - S(42), bx + S(42), by + S(42)), fill=(*self.accent, int(255 * p)))
        f = font("Inter-Black", S(60))
        d.text((bx - f.getlength("!") / 2, by - S(38)), "!", font=f, fill=self.dark)
        txt = sc.data.get("on_screen_text") or sc.data.get("narration", "")
        draw_text_block(img, txt, (card[0] + S(140), card[1] + S(50), card[2] - S(50), card[3] - S(40)),
                        self.brand.get("font_heading", "Inter-ExtraBold"), S(74), fill=self.dark, shadow=False, alpha=p)
        self._draw_char(img, sc.data.get("speaker") or self.plan.host, 540, 1360, 0.82, sc, t, lt, z)

    def _layout_quote(self, img, sc, t, lt, z):
        S = self.S
        p = ease_out_cubic(lt / 0.6)
        f = font("Inter-Black", S(260))
        d = ImageDraw.Draw(img)
        d.text((S(70), S(150)), "“", font=f, fill=(*self.accent, int(255 * p)))
        txt = sc.data.get("on_screen_text") or sc.data.get("narration", "")
        draw_text_block(img, txt, (S(100), S(330), S(980), S(900)), self.brand.get("font_heading", "Inter-ExtraBold"),
                        S(84), fill=(255, 255, 255), stroke=(0, 0, 0), stroke_w=S(4), alpha=p)
        self._draw_char(img, sc.data.get("speaker") or self.plan.host, 540, 1370, 0.7, sc, t, lt, z)

    def _layout_dialogue(self, img, sc, t, lt, z):
        names = list(self.plan.characters)
        speaker = sc.data.get("speaker") or self.plan.host
        other = next((n for n in names if n != speaker), None)
        self._headline(img, sc.data.get("on_screen_text", ""), lt, size=80)
        left_is_speaker = names.index(speaker) % 2 == 0 if speaker in names else True
        lx, rx = 290, 790
        if other:
            self._draw_char(img, other, rx if left_is_speaker else lx, 1340, 0.72, sc, t, 9, z, speaking=False,
                            expression="neutral", look=-1 if left_is_speaker else 1)
        self._draw_char(img, speaker, lx if left_is_speaker else rx, 1340, 0.78, sc, t, lt, z,
                        look=1 if left_is_speaker else -1)

    def _layout_outro(self, img, sc, t, lt, z):
        S = self.S
        self._headline(img, sc.data.get("on_screen_text") or "FOLLOW FOR MORE", lt, size=96)
        p = ease_out_back((lt - 0.3) / 0.5)
        if p > 0.02:
            f = font("Inter-Black", S(64))
            txt = self.plan.handle
            tw = f.getlength(txt) + S(90)
            cx, cy = S(540), S(600)
            d = ImageDraw.Draw(img)
            d.rounded_rectangle((cx - tw / 2 * p, cy - S(55) * p, cx + tw / 2 * p, cy + S(55) * p), radius=S(55), fill=(255, 255, 255, 240))
            if p > 0.6:
                d.text((cx - f.getlength(txt) / 2, cy - S(40)), txt, font=f, fill=self.primary)
        self._draw_char(img, sc.data.get("speaker") or self.plan.host, 540, 1360, 0.8, sc, t, lt, z,
                        action=sc.data.get("action") if sc.data.get("action") not in ("talk", None) else "wave",
                        expression=sc.data.get("expression") if sc.data.get("expression") != "neutral" else "happy")

    # ---- story-only layouts ---------------------------------------------------
    def _layout_countdown(self, img, sc, t, lt, z):
        S = self.S
        start = int(sc.data.get("list_number") or 3)
        n = max(1, start - int(lt))
        frac = lt % 1.0
        p = ease_out_back(frac / 0.35)
        f = font("Inter-Black", max(1, int(S(520) * p)))
        d = ImageDraw.Draw(img)
        txt = str(n)
        cx, cy = S(540), S(720)
        r = S(330)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, 90), width=S(18))
        d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * (1 - frac), fill=(*self.accent, 255), width=S(18))
        d.text((cx - f.getlength(txt) / 2, cy - f.size * 0.62), txt, font=f, fill=(255, 255, 255),
               stroke_width=S(8), stroke_fill=self.dark)
        self._headline(img, sc.data.get("on_screen_text", ""), lt, box=(80, 1130, 1000, 1330), size=84, rot=2)
        self._draw_char(img, sc.data.get("speaker") or self.plan.host, 540, 1860, 0.5, sc, t, lt, z, speaking=False,
                        expression="excited", action="celebrate")

    def _layout_poll(self, img, sc, t, lt, z):
        S = self.S
        self._headline(img, sc.data.get("on_screen_text", ""), lt, box=(80, 220, 1000, 600), size=86)
        opts = sc.data.get("options") or ["YES", "NO WAY"]
        d = ImageDraw.Draw(img)
        f = font("Inter-Black", S(64))
        for i, o in enumerate(opts[:2]):
            p = ease_out_back((lt - 0.3 - i * 0.15) / 0.4)
            if p <= 0.02:
                continue
            y = S(700 + i * 190)
            w = S(760) * p
            d.rounded_rectangle((S(540) - w / 2, y, S(540) + w / 2, y + S(150)), radius=S(75),
                                fill=(255, 255, 255, 240), outline=(*self.primary, 255), width=S(8))
            if p > 0.7:
                d.text((S(540) - f.getlength(o) / 2, y + S(38)), o, font=f, fill=self.primary)
        self._draw_char(img, sc.data.get("speaker") or self.plan.host, 540, 1500, 0.55, sc, t, lt, z, speaking=False,
                        expression="thinking", action="shrug")

    def _layout_announcement(self, img, sc, t, lt, z):
        S = self.S
        thumb = sc.data.get("thumb")
        if thumb:
            if not hasattr(self, "_thumb"):
                im = Image.open(thumb).convert("RGB")
                self._thumb = im.resize((S(600), int(S(600) * im.height / im.width)), Image.LANCZOS)
            p = ease_out_back(lt / 0.5)
            th = self._thumb
            tw = max(1, int(th.width * p)), max(1, int(th.height * p))
            card = th.resize(tw, Image.BILINEAR).rotate(-4, expand=True, resample=Image.BICUBIC, fillcolor=None)
            frame = Image.new("RGBA", card.size, (0, 0, 0, 0))
            frame.paste(card, (0, 0))
            img.alpha_composite(frame, (S(540) - frame.width // 2, S(920) - frame.height // 2))
        self._headline(img, sc.data.get("on_screen_text") or "NEW VIDEO", lt, box=(80, 130, 1000, 330), size=84)
        self._headline(img, "TAP TO WATCH", max(0, lt - 0.6), box=(200, 1560, 880, 1720), size=70, rot=3,
                       color=self.accent)

    # ---- captions -----------------------------------------------------------
    def _caption_chunks(self, sc: TimedScene):
        key = ("chunks", sc.index)
        if key not in self._layers:
            chunks, cur = [], []
            for w in sc.words:
                cur.append(w)
                text = " ".join(x["word"] for x in cur)
                if len(cur) >= 3 or len(text) > 16 or w["word"][-1:] in ".!?,":
                    chunks.append(cur)
                    cur = []
            if cur:
                chunks.append(cur)
            self._layers[key] = chunks
        return self._layers[key]

    def _captions(self, img, sc, t):
        chunks = self._caption_chunks(sc)
        active = None
        for c in chunks:
            if c[0]["start"] - 0.05 <= t <= c[-1]["end"] + 0.12:
                active = c
        if not active:
            return
        S = self.S
        emph = {e.lower().strip(".,!?") for e in sc.data.get("emphasis_words", [])}
        f = font("Inter-Black", S(84))
        words = [w["word"].upper() for w in active]
        space = f.getlength(" ")
        widths = [f.getlength(w) for w in words]
        total = sum(widths) + space * (len(words) - 1)
        if total > S(900):
            f = font("Inter-Black", int(S(84) * S(900) / total))
            widths = [f.getlength(w) for w in words]
            space = f.getlength(" ")
            total = sum(widths) + space * (len(words) - 1)
        pop = spring((t - active[0]["start"]) / 0.3)
        x = S(540) - total / 2
        y = S(1450) - f.size
        d = ImageDraw.Draw(img)
        for w, ww, word in zip(active, widths, words):
            on = w["start"] <= t <= w["end"] + 0.05
            is_emph = word.lower().strip(".,!?") in emph
            fill = self.accent if (on or is_emph) else (255, 255, 255)
            yy = y - (S(10) if on else 0) + (1 - pop) * S(30)
            d.text((x + S(4), yy + S(7)), word, font=f, fill=(0, 0, 0, 140))
            d.text((x, yy), word, font=f, fill=fill, stroke_width=S(7), stroke_fill=(0, 0, 0))
            x += ww + space

    def _progress(self, img, t):
        S = self.S
        d = ImageDraw.Draw(img)
        frac = clamp(t / max(0.01, self.plan.duration))
        d.rectangle((0, 0, img.width, S(12)), fill=(255, 255, 255, 60))
        d.rectangle((0, 0, int(img.width * frac), S(12)), fill=(*self.accent, 255))

    def _hook_punch(self, img, sc, lt):
        if sc.index != 0 or lt > 0.35:
            return
        a = int(200 * (1 - lt / 0.35))
        img.alpha_composite(Image.new("RGBA", img.size, (255, 255, 255, a)))

    # ---- transitions --------------------------------------------------------
    def _transition(self, out: Image.Image, sc: TimedScene, lt: float) -> Image.Image:
        kind = sc.data.get("transition", "cut")
        if sc.index != self._prev_scene:
            # first frame of a new scene: remember previous scene's last frame
            self._from = self._prev_frame
            self._prev_scene = sc.index
        self._prev_frame = out
        prev = getattr(self, "_from", None)
        if prev is None or lt >= TRANSITION_S or kind == "cut" or sc.index == 0:
            return out
        p = ease_out_cubic(lt / TRANSITION_S)
        w, h = out.size
        if kind == "fade":
            return Image.blend(prev, out, p)
        if kind == "door":  # the old scene splits down the middle and swings open
            res = out.copy()
            off = int(w / 2 * p)
            res.paste(prev.crop((0, 0, w // 2, h)), (-off, 0))
            res.paste(prev.crop((w // 2, 0, w, h)), (w // 2 + off, 0))
            return res
        if kind == "focus":  # rack focus: the old scene blurs away, the new one sharpens in
            r = max(1, int(24 * self.s * (1 - abs(p - 0.5) * 2)))
            return (prev if p < 0.5 else out).filter(ImageFilter.GaussianBlur(r))
        if kind == "match":  # match cut: push into the old frame while the new one takes its place
            zs = 1 + p * 0.15
            zw, zh = int(w * zs), int(h * zs)
            big = prev.resize((zw, zh), Image.BILINEAR).crop(((zw - w) // 2, (zh - h) // 2, (zw - w) // 2 + w, (zh - h) // 2 + h))
            return Image.blend(big, out, p)
        if kind == "flash":
            base = prev if p < 0.5 else out
            white = Image.new("RGB", out.size, (255, 255, 255))
            return Image.blend(base, white, 1 - abs(p - 0.5) * 2)
        if kind == "zoom":
            zs = 1 + p * 0.6
            zw, zh = int(w * zs), int(h * zs)
            big = prev.resize((zw, zh), Image.BILINEAR).crop(((zw - w) // 2, (zh - h) // 2, (zw - w) // 2 + w, (zh - h) // 2 + h))
            return Image.blend(big, out, p)
        if kind == "slide_up":
            res = out.copy()
            off = int(h * p)
            res.paste(prev.crop((0, off, w, h)), (0, 0))
            res.paste(out.crop((0, 0, w, off)), (0, h - off))
            return res
        # whip pan: horizontal slide with motion blur
        off = int(w * p)
        res = Image.new("RGB", out.size)
        res.paste(prev, (-off, 0))
        res.paste(out, (w - off, 0))
        blur = max(1, int(30 * self.s * (1 - abs(p - 0.5) * 2)))
        return res.filter(ImageFilter.BoxBlur(blur)) if blur > 1 else res

    # ---- output -------------------------------------------------------------
    def render(self, out_path: str | Path, audio_path: str | Path | None,
               progress: Callable[[float], None] | None = None, lufs: float = -14.0) -> Path:
        out_path = Path(out_path)
        n_frames = int(math.ceil(self.plan.duration * self.fps))
        return encode_frames(self.frames(n_frames), n_frames, self.size, self.fps, out_path, audio_path, progress, lufs)

    def frames(self, n_frames: int, workers: int | None = None, block: int = 15):
        """Frames in order, drawn in blocks across CPU cores. Identical to drawing them one by one."""
        workers = workers or os.cpu_count() or 1
        if workers < 2 or n_frames <= block:
            yield from (self.frame(i / self.fps) for i in range(n_frames))
            return
        starts = range(0, n_frames, block)
        # spawn, not fork: the pipeline runs threads, and forking a threaded process can deadlock
        with multiprocessing.get_context("spawn").Pool(workers, _init_worker, (self,)) as pool:
            it = pool.imap(_render_block, [(a, min(a + block, n_frames)) for a in starts])
            for _ in starts:
                raw = it.next(timeout=600)  # a killed worker loses its block; fail instead of hanging
                yield from (Image.frombytes("RGB", self.size, b) for b in raw)

    def _block(self, a: int, b: int) -> list[bytes]:
        # Transitions blend from the previous scene's last raw frame, so rebuild that state first.
        k = self.scene_at(a / self.fps).index
        f0 = a
        while f0 > 0 and self.scene_at((f0 - 1) / self.fps).index == k:
            f0 -= 1
        self._prev_frame, self._prev_scene = None, -1
        if f0 > 0:
            self.frame((f0 - 1) / self.fps)
        if f0 < a:  # enter scene k so frame a sees the scene change already made
            self.frame(f0 / self.fps)
        return [self.frame(i / self.fps).tobytes() for i in range(a, b)]

    def still(self, t: float, path: str | Path) -> Path:
        self._prev_frame = None
        self._prev_scene = self.scene_at(t).index
        img = self.frame(t)
        img.save(path, quality=90)
        return Path(path)


def encode_frames(frames, n_frames: int, size: tuple[int, int], fps: int, out_path: Path, audio_path=None,
                  progress=None, lufs: float = -14.0, crf: int = 19) -> Path:
    w, h = size
    w2, h2 = w - w % 2, h - h % 2
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-"]
    if audio_path:
        cmd += ["-i", str(audio_path)]
    vf = []
    if (w2, h2) != (w, h):
        vf.append(f"crop={w2}:{h2}:0:0")
    if vf:
        cmd += ["-vf", ",".join(vf)]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p", "-profile:v", "high",
            "-r", str(fps), "-g", str(fps * 2)]
    if audio_path:
        cmd += ["-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-af", f"loudnorm=I={lufs}:TP=-1.5:LRA=11", "-shortest"]
    cmd += ["-movflags", "+faststart", str(out_path)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for i, img in enumerate(frames):
            proc.stdin.write(img.tobytes())
            if progress and i % 10 == 0:
                progress(i / n_frames)
        proc.stdin.close()
        err = proc.stderr.read().decode(errors="replace")
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed: {err[-800:]}")
    except BrokenPipeError:
        err = proc.stderr.read().decode(errors="replace")
        proc.wait()
        raise RuntimeError(f"ffmpeg closed the pipe: {err[-800:]}")
    if progress:
        progress(1.0)
    return out_path


_RENDERER: "Renderer | None" = None


def _init_worker(renderer):
    global _RENDERER
    _RENDERER = renderer


def _render_block(span):
    return _RENDERER._block(*span)
