"""Agent 8 — Quality Assurance: technical, audio, captions, moderation, licensing and duplicates."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import numpy as np
from pydantic import BaseModel

from ..models import QAReport, Script
from .base import Agent
from .research import novelty

BLOCKLIST = re.compile(
    r"\b(kill yourself|kys|suicide method|nazi|white power|porn|nude|cocaine|meth recipe|bomb making|"
    r"buy followers|guaranteed returns|crypto giveaway|miracle cure|cures cancer)\b", re.I)
SENSITIVE = re.compile(r"\b(cure|diagnos|dosage|invest|stock tip|lawsuit|election|vaccine)\w*", re.I)
REQUIRED_LICENSES = {"voice", "music", "art"}



def story_ending(script) -> str:
    """Narration of the last scene before the outro: where the story must resolve."""
    story = [sc for sc in script.scenes if sc.layout != "outro"]
    return story[-1].narration.strip() if story else ""


def open_ending(last: str) -> bool:
    return not last or last.endswith("?") or bool(re.search(r"to be continued|part (2|two)|find out", last, re.I))

class ModerationVerdict(BaseModel):
    safe: bool
    issues: list[str]
    factual_concerns: list[str]


def ffprobe(path: str) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def loudness(path: str) -> float | None:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    return float(m[-1]) if m else None


def flicker_jumps(path: str, fps: int = 6) -> int:
    """Sudden whole-frame brightness jumps (strobing) sampled at ``fps``; the first half second is ignored."""
    try:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={fps},scale=54:96,format=gray", "-f", "rawvideo", "-"],
                             capture_output=True, timeout=300).stdout
    except (OSError, subprocess.TimeoutExpired):
        return 0
    luma = np.frombuffer(raw, np.uint8)[: len(raw) // (54 * 96) * 54 * 96].reshape(-1, 54 * 96).mean(axis=1)
    return int((np.abs(np.diff(luma[fps // 2:])) > 60).sum())


def bible_problems(script: Script) -> list[str]:
    """Continuity gaps in a story bible (none for scripts without one)."""
    if not (script.cast or script.sets):
        return []
    names = {c.name for c in script.cast}
    sets = {x.id: x for x in script.sets}
    out = []
    for i, s in enumerate(script.scenes, 1):
        if s.speaker and s.speaker not in names:
            out.append(f"scene {i}: speaker {s.speaker} not in cast")
        if s.set not in sets:
            out.append(f"scene {i}: set {s.set or '(none)'} not in sets")
        else:
            out += [f"scene {i}: prop {p} not in set {s.set}" for p in s.props if p not in sets[s.set].props]
    return out


def detect(path: str, filt: str, key: str) -> list[float]:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vf" if "black" in filt else "-af", filt,
                        "-f", "null", "-"], capture_output=True, text=True)
    return [float(x) for x in re.findall(rf"{key}:\s*([\d.]+)", r.stderr)]


class QualityAssurance(Agent):
    compute_bound = True
    name = "qa"
    title = "Quality Assurance"
    description = "Checks format, audio loudness, black frames, silence, captions, moderation, licences and duplicates."

    def execute(self, project_id=None, **_):
        p = self.db.get("projects", project_id)
        cfg = self.ctx.ops("qa", {}) or {}
        checks, warnings = [], []

        def check(name, ok, detail="", blocking=True):
            checks.append({"name": name, "ok": bool(ok), "detail": str(detail), "blocking": blocking})

        path = p.get("video_path")
        exists = bool(path) and Path(path).is_file()
        check("Video file rendered", exists, path or "missing")
        if exists:
            info = ffprobe(path)
            v = next((s for s in info["streams"] if s["codec_type"] == "video"), {})
            a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
            scale = self.ctx.settings.render_scale
            ew, eh = int(1080 * scale) // 2 * 2, int(1920 * scale) // 2 * 2
            check("Resolution 9:16", (v.get("width"), v.get("height")) == (ew, eh), f"{v.get('width')}x{v.get('height')} (expected {ew}x{eh})")
            check("H.264 / yuv420p", v.get("codec_name") == "h264" and v.get("pix_fmt") == "yuv420p", f"{v.get('codec_name')} {v.get('pix_fmt')}")
            dur = float(info["format"].get("duration", 0))
            max_d = cfg.get("max_duration", 180)
            acct = self.db.get("accounts", p["account_id"]) or {}
            creator_max = (acct.get("creator_info") or {}).get("max_video_post_duration_sec")
            if creator_max:
                max_d = min(max_d, creator_max)
            check("Duration within limits", cfg.get("min_duration", 8) <= dur <= max_d, f"{dur:.1f}s (allowed {cfg.get('min_duration', 8)}–{max_d}s)")
            size = int(info["format"].get("size", 0))
            check("File size under 4 GB", 1000 < size < 4 * 1024 ** 3, f"{size / 1e6:.1f} MB")
            check("Audio track present", a is not None, a.get("codec_name") if a else "none")
            if a:
                lufs = loudness(path)
                target = cfg.get("target_lufs", -14.0)
                check("Loudness on target", lufs is not None and abs(lufs - target) <= 2.5, f"{lufs} LUFS (target {target})", blocking=False)
                silences = detect(path, "silencedetect=noise=-45dB:d=2.5", "silence_duration")
                check("No long silences", not silences, f"{len(silences)} silent gaps > 2.5s", blocking=False)
            blacks = detect(path, "blackdetect=d=0.5:pix_th=0.02", "black_duration")
            check("No black frames", not blacks, f"{len(blacks)} black segments", blocking=True)
            jumps = flicker_jumps(path)
            check("No flicker", jumps <= max(3, dur / 10 * 3), f"{jumps} brightness jumps", blocking=False)

        script = Script(**p["script"]) if p.get("script") else None
        tl = p.get("timeline") or {}
        if script:
            words = sum(len(s.get("words", [])) for s in tl.get("scenes", []))
            check("Captions synced to narration", words > 0 and all(s.get("words") for s in tl.get("scenes", [])), f"{words} timed words")
            caption = (p.get("caption") or "") + " " + " ".join("#" + h for h in p.get("hashtags") or [])
            check("Description length", len(caption) <= 2200, f"{len(caption)} chars")
            check("Hook in first scene", len(script.scenes[0].narration.split()) <= 12, script.scenes[0].narration[:80], blocking=False)
            last = story_ending(script)
            series = script.part < script.parts  # a non-final part may end on a cliffhanger; the last part resolves it
            check("Story has an ending", series or not open_ending(last),
                  f"part {script.part} of {script.parts}, continues" if series else last[-80:] or "no story scenes", blocking=False)
            dur = float(tl.get("duration") or 0)
            check("Length 45-65s", 45 <= dur <= 65, f"{dur:.1f}s", blocking=False)
            gaps = bible_problems(script)
            check("Story bible continuity", not gaps, "; ".join(gaps[:4]) or "consistent")
            text = " ".join([script.title, script.caption, *[s.narration + " " + s.on_screen_text for s in script.scenes]])
            bad = BLOCKLIST.findall(text)
            check("Content moderation (blocklist)", not bad, ", ".join(set(bad)) or "clean")
            sens = sorted({m.lower() for m in SENSITIVE.findall(text)})
            if sens:
                warnings.append(f"Sensitive topics mentioned ({', '.join(sens)}): review facts before approving.")
            if self.ctx.llm:
                try:
                    verdict = self.ctx.llm.structured(
                        "You are a strict trust & safety and fact-check reviewer for short-form video. Flag anything that breaks "
                        "TikTok Community Guidelines, infringes copyright/trademarks, imitates real creators, or states facts that "
                        "are false or misleading.", f"Review this script:\n{script.model_dump_json(indent=1)}", ModerationVerdict,
                        effort="low", fast=True, project_id=project_id)
                    check("Content moderation (Claude review)", verdict.safe, "; ".join(verdict.issues) or "safe")
                    warnings += [f"Fact check: {c}" for c in verdict.factual_concerns]
                except Exception as e:
                    warnings.append(f"Claude moderation unavailable: {e}")

        assets = p.get("assets") or []
        kinds = {a["kind"] for a in assets if a.get("license")}
        missing = REQUIRED_LICENSES - kinds
        check("Every asset has a licence", not missing and all(a.get("license") for a in assets),
              f"missing: {', '.join(sorted(missing))}" if missing else f"{len(assets)} assets licensed")

        dup = self.db.one("SELECT id FROM publications WHERE account_id=? AND content_hash=? AND status != 'failed'",
                          (p["account_id"], p.get("content_hash") or ""))
        check("Not a duplicate upload", dup is None, f"already in publication #{dup['id']}" if dup else "unique")
        published = [r["title"] for r in self.db.query(
            "SELECT pr.title FROM projects pr JOIN publications pu ON pu.project_id=pr.id WHERE pu.account_id=? AND pr.id != ?",
            (p["account_id"], project_id))]
        nov = novelty(p["title"], published)
        check("Title not repeated", nov > 0.25, f"novelty {nov}", blocking=False)

        passed = all(c["ok"] for c in checks if c["blocking"])
        report = QAReport(passed=passed, checks=checks, warnings=warnings)
        self.db.update("projects", project_id, qa=report.model_dump())
        return {"passed": passed, "failed": [c["name"] for c in checks if not c["ok"]], "warnings": len(warnings)}
