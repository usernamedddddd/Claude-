"""Join shot clips, upscale to 1080x1920 at 30 fps, burn one-word subtitles and lay the mix under it."""
import re
import subprocess
from pathlib import Path

from studio.film.layout import PANEL_H, PANEL_Y
from studio.render.audio import duration

HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Italic, BorderStyle, Outline, Shadow, Alignment
{style}

[Events]
Format: Layer, Start, End, Style, Text
"""
STYLES = {  # Name, Fontname, Fontsize, Primary, Outline, Back, Bold, Italic, BorderStyle, Outline, Shadow, Alignment
    "blocky": "Style: Word,Inter,96,&H00FFFFFF,&H00000000,&H00000000,-1,0,1,6,0,5",
    "toon": "Style: Word,Inter Display Black,92,&H000AD6FF,&H00000000,&H00000000,-1,-1,1,8,0,5",
}


def _ts(s: float) -> str:
    cs = round(s * 100)
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def _norm(w: str) -> str:
    return re.sub(r"[^\w']", "", w).lower()


def subtitles_ass(words: list[dict], emphasis: set[str], out: Path, w: int = 1080, h: int = 1920,
                  style: str = "blocky") -> Path:
    emph = {_norm(e) for e in emphasis}
    lines = [HEADER.format(w=w, h=h, style=STYLES[style])]
    y = PANEL_Y + PANEL_H - 70 if style == "toon" else round(0.58 * h)
    for wd in words:
        text = wd["word"].replace("{", "(").replace("}", ")")  # braces would open ASS override tags
        if style == "toon":
            text = text.upper()
        tags = f"\\an5\\pos({w // 2},{y})"
        if _norm(wd["word"]) in emph:
            tags += "\\c&H0033CCFF&\\fs110"
        lines.append(f"Dialogue: 0,{_ts(wd['start'])},{_ts(wd['end'])},Word,{{{tags}}}{text}\n")
    out.write_text("".join(lines), encoding="utf-8")
    return out


def assemble(clips: list[Path], audio: Path, ass: Path, out: Path, frame: Path | None = None) -> Path:
    """frame: a 1080x1920 paper frame; the clips then fill its 16:9 panel instead of the whole screen."""
    listing = out.with_suffix(".concat.txt")
    listing.write_text("".join(f"file '{Path(c).resolve()}'\n" for c in clips))
    secs = duration(audio)
    # pad with the last frame so a short clip set never cuts the audio; -t trims to the audio length
    if frame is None:
        filt = ["-vf", f"fps=30,scale=1080:1920:flags=lanczos,tpad=stop_mode=clone:stop_duration=2,ass={ass.name}"]
        inputs, vmap = [], "0:v"
    else:
        inputs, vmap = ["-loop", "1", "-framerate", "30", "-i", str(Path(frame).resolve())], "[v]"
        filt = ["-filter_complex",
                f"[0:v]fps=30,scale=1080:{PANEL_H}:flags=lanczos,tpad=stop_mode=clone:stop_duration=2[p];"
                f"[2:v][p]overlay=0:{PANEL_Y}:shortest=0,ass={ass.name}[v]"]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(listing.resolve()),
                    "-i", str(Path(audio).resolve()), *inputs, "-map", vmap, "-map", "1:a", *filt,
                    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-profile:v", "high", "-pix_fmt", "yuv420p",
                    "-r", "30", "-c:a", "aac", "-b:a", "192k", "-t", f"{secs:.3f}", "-movflags", "+faststart",
                    str(Path(out).resolve())], check=True, capture_output=True, cwd=ass.parent)
    listing.unlink()
    return out
