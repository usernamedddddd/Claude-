"""Join shot clips, upscale to 1080x1920 at 30 fps, burn one-word subtitles and lay the mix under it."""
import re
import subprocess
from pathlib import Path

from studio.render.audio import duration

HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment
Style: Word,Inter,96,&H00FFFFFF,&H00000000,&H00000000,-1,1,6,0,5

[Events]
Format: Layer, Start, End, Style, Text
"""


def _ts(s: float) -> str:
    cs = round(s * 100)
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def _norm(w: str) -> str:
    return re.sub(r"[^\w']", "", w).lower()


def subtitles_ass(words: list[dict], emphasis: set[str], out: Path, w: int = 1080, h: int = 1920) -> Path:
    emph = {_norm(e) for e in emphasis}
    lines = [HEADER.format(w=w, h=h)]
    for wd in words:
        text = wd["word"].replace("{", "(").replace("}", ")")  # braces would open ASS override tags
        tags = f"\\an5\\pos({w // 2},{round(0.58 * h)})"
        if _norm(wd["word"]) in emph:
            tags += "\\c&H0033CCFF&\\fs110"
        lines.append(f"Dialogue: 0,{_ts(wd['start'])},{_ts(wd['end'])},Word,{{{tags}}}{text}\n")
    out.write_text("".join(lines), encoding="utf-8")
    return out


def assemble(clips: list[Path], audio: Path, ass: Path, out: Path) -> Path:
    listing = out.with_suffix(".concat.txt")
    listing.write_text("".join(f"file '{Path(c).resolve()}'\n" for c in clips))
    secs = duration(audio)
    # pad with the last frame so a short clip set never cuts the audio; -t trims to the audio length
    vf = f"fps=30,scale=1080:1920:flags=lanczos,tpad=stop_mode=clone:stop_duration=2,ass={ass.name}"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(listing.resolve()),
                    "-i", str(Path(audio).resolve()), "-map", "0:v", "-map", "1:a", "-vf", vf,
                    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-profile:v", "high", "-pix_fmt", "yuv420p",
                    "-r", "30", "-c:a", "aac", "-b:a", "192k", "-t", f"{secs:.3f}", "-movflags", "+faststart",
                    str(Path(out).resolve())], check=True, capture_output=True, cwd=ass.parent)
    listing.unlink()
    return out
