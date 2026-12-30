"""Pre-export checks for a finished film: format, length, gaps, sync, loudness and cast continuity."""
import re
import subprocess
from pathlib import Path

from studio.agents.qa import ffprobe

MIN_S, MAX_S = 60.0, 90.0


def narration_length_ok(seconds: float, style: str = "") -> bool:
    if style == "fantasy":
        return 40.0 <= seconds <= 180.0
    return (45.0 if style == "music" else MIN_S) <= seconds <= (175.0 if style == "drama" else MAX_S)  # a Short may run 3 minutes


def _vdetect(path: Path, filt: str, key: str) -> list[float]:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vf", filt, "-an", "-f", "null", "-"],
                       capture_output=True, text=True)
    return [float(x) for x in re.findall(rf"{key}:\s*([\d.]+)", r.stderr)]


def _loud_peak(path: Path) -> tuple[float | None, float | None]:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vn", "-af", "ebur128=peak=true",
                        "-f", "null", "-"], capture_output=True, text=True)
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    p = re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", r.stderr)
    return (float(i[-1]) if i else None, float(p[-1]) if p else None)


def _contact_sheet(path: Path, seconds: float) -> None:
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(path), "-vf",
                    f"fps={16 / max(seconds, 1):.5f},scale=270:480,tile=4x4", "-frames:v", "1",
                    str(path.parent / "contact.png")], capture_output=True)


def check_film(video: Path, script, words: list[dict], render: dict, audio_seconds: float) -> dict:
    """``render`` is the render_shots result plus ``signatures``: one {name: mesh_signature} per shot."""
    video = Path(video)
    info = ffprobe(str(video))
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    dur = float(info["format"]["duration"])
    v_dur = float(v.get("duration", dur))
    a_dur = float(a.get("duration", 0)) if a else 0.0
    lufs, peak = _loud_peak(video)
    blacks = _vdetect(video, "blackdetect=d=0.3:pix_th=0.05", "black_duration")
    freezes = _vdetect(video, "freezedetect=n=0.001:d=3.6", "freeze_duration")
    seen: dict[str, set] = {}
    for sigs in render.get("signatures", []):
        for name, sig in sigs.items():
            seen.setdefault(name, set()).add(sig)
    drift = sorted(n for n, s in seen.items() if len(s) > 1)
    late = [w["word"] for w in words if w["start"] < 0 or w["end"] > audio_seconds + 0.05]
    checks = [
        ("format", (v["width"], v["height"], v["r_frame_rate"]) == (1080, 1920, "30/1"),
         f"{v['width']}x{v['height']} @ {v['r_frame_rate']}"),
        ("duration", narration_length_ok(dur, getattr(script, "style", "")), f"{dur:.1f} s"),
        ("shots_complete", not render.get("failed") and not render.get("pending"),
         f"failed {len(render.get('failed', {}))}, pending {len(render.get('pending', []))}"),
        ("black", not blacks, f"black stretches {blacks}"),
        ("freeze", not freezes, f"freezes {freezes}"),
        ("av_sync", a is not None and abs(v_dur - a_dur) <= 0.1, f"video {v_dur:.2f} s, audio {a_dur:.2f} s"),
        ("subs_in_span", not late, f"outside span: {late[:5]}"),
        ("loudness", lufs is not None and abs(lufs + 14) <= 1.5, f"{lufs} LUFS"),
        ("peak", peak is not None and peak <= -1.0, f"{peak} dBTP"),
        ("cast_consistent", not drift, f"changed look: {drift}"),
    ]
    _contact_sheet(video, dur)
    out = [{"name": n, "ok": bool(ok), "detail": d} for n, ok, d in checks]
    return {"passed": all(c["ok"] for c in out), "checks": out}
