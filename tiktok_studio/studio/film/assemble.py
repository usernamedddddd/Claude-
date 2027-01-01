"""Join shot clips, upscale to 1080x1920 at 30 fps, burn one-word subtitles and lay the mix under it."""
import re
import subprocess
import textwrap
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
STYLES["cartoon"] = STYLES["lowpoly"] = "\n".join((
    STYLES["toon"],
    "Style: Title,Inter Black,62,&H00FFFFFF,&H000A0808,&H000A0808,-1,0,3,22,0,5",  # white on a solid dark box
    "Style: Tag,Inter ExtraBold,34,&H30FFFFFF,&H60000000,&H00000000,-1,0,1,2,0,5"))
STYLES["drama"] = STYLES["toon"]
STYLES["music"] = "\n".join((
    "Style: Word,Inter Display Black,84,&H00FFFFFF,&H00140A10,&H96000000,-1,0,1,8,3,5", STYLES["cartoon"].split("\n")[1],
    "Style: Tag,Inter ExtraBold,34,&H30FFFFFF,&H60000000,&H00000000,-1,0,1,2,0,5",
    "Style: Song,Inter ExtraBold,32,&H00FFFFFF,&H50140A10,&H50140A10,-1,0,3,14,0,5",
    "Style: Label,Inter Black,38,&H00140A10,&H0033D3FF,&H0033D3FF,-1,0,3,14,0,5"))
LABEL = {"theory": "THEORY, NOT CONFIRMED", "take": "OUR TAKE"}


def _groups(words: list[dict]) -> list[list[dict]]:
    """Up to three words that are read together: a group ends at punctuation, a pause or 17 letters."""
    out: list[list[dict]] = []
    for w in words:
        g = out[-1] if out else None
        if g and len(g) < 3 and g[-1]["word"][-1:] not in ".,!?:" and w["start"] - g[-1]["end"] < 0.35 and sum(len(x["word"]) for x in g) + len(w["word"]) <= 17:
            g.append(w)
        else:
            out.append([w])
    return out


def _music_ass(words: list[dict], emph: set[str], w: int, y: int, song: tuple, labels: list) -> list[str]:
    """Groups of words with the one being said lit and popped; the song's name and any theory label on top."""
    end = max((x["end"] for x in words), default=TITLE_S)
    esc = lambda s: s.replace("{", "(").replace("}", ")")  # noqa: E731
    rows = [f"Dialogue: 0,{_ts(TITLE_S)},{_ts(end + 1)},Song,{{\\pos({w // 2},150)}}{esc(song[0])}  |  {esc(song[1])}\n"] if song[0] else []
    rows += [f"Dialogue: 2,{_ts(a)},{_ts(b + 0.2)},Label,{{\\pos({w // 2},235)\\fscx70\\fscy70\\t(0,140,\\fscx100\\fscy100)}}{LABEL[k]}\n" for a, b, k in labels]
    groups = _groups(words)
    for g, after in zip(groups, [*groups[1:], [{"start": float("inf")}]]):
        for i, x in enumerate(g):
            to = g[i + 1]["start"] if i + 1 < len(g) else min(x["end"] + 0.08, after[0]["start"])  # never over the next group
            hot = "\\c&H0014D6FF&" if _norm(x["word"]) not in emph else "\\c&H004F5BFF&"
            text = " ".join(f"{{{hot}\\fscx112\\fscy112}}{esc(q['word']).upper()}{{\\r}}" if k == i else esc(q["word"]).upper() for k, q in enumerate(g))
            rows.append(f"Dialogue: 1,{_ts(x['start'])},{_ts(max(to, x['start'] + 0.05))},Word,{{\\pos({w // 2},{y})}}{text}\n")
    return rows


TITLE_S = 3.5  # seconds the title stays up


def _ts(s: float) -> str:
    cs = round(s * 100)
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def _norm(w: str) -> str:
    return re.sub(r"[^\w']", "", w).lower()


def subtitles_ass(words: list[dict], emphasis: set[str], out: Path, w: int = 1080, h: int = 1920,
                  style: str = "blocky", title: str = "", song: tuple = ("", ""), labels: list = ()) -> Path:
    emph = {_norm(e) for e in emphasis}
    lines = [HEADER.format(w=w, h=h, style=STYLES[style])]
    y = PANEL_Y + PANEL_H - 70 if style in ("toon", "drama") else round((0.71 if style == "music" else 0.66 if style in ("lowpoly", "cartoon") else 0.58) * h)
    if style in ("lowpoly", "cartoon", "music"):  # full screen: the title card and channel tag that the toon paper frame carries
        text = "\\N".join(textwrap.wrap(title, 24))
        end = max((wd["end"] for wd in words), default=TITLE_S)
        lines += [f"Dialogue: 1,{_ts(0)},{_ts(TITLE_S)},Title,{{\\pos({w // 2},340)}}{text}\n",
                  f"Dialogue: 0,{_ts(0)},{_ts(end + 1)},Tag,{{\\pos({w // 2},1450)}}After The Door{"" if style == "music" else " | fictional story"}\n"]
    if style == "music":
        words = lines.extend(_music_ass(words, emph, w, y, song, labels)) or []
    for wd in words:
        text = wd["word"].replace("{", "(").replace("}", ")")  # braces would open ASS override tags
        if style != "blocky":
            text = text.upper()
        tags = f"\\an5\\pos({w // 2},{y})"
        if _norm(wd["word"]) in emph:
            tags += "\\c&H0033CCFF&\\fs110"
        lines.append(f"Dialogue: 0,{_ts(wd['start'])},{_ts(wd['end'])},Word,{{{tags}}}{text}\n")
    out.write_text("".join(lines), encoding="utf-8")
    return out


def assemble(clips: list[Path], audio: Path, ass: Path, out: Path, frame: Path | None = None,
             card: Path | None = None, card_s: float = 0.0) -> Path:
    """card: full-frame PNG faded in over the held last frame for the final card_s seconds.
    frame: a 1080x1920 paper frame; the clips then fill its 16:9 panel instead of the whole screen."""
    listing = out.with_suffix(".concat.txt")
    listing.write_text("".join(f"file '{Path(c).resolve()}'\n" for c in clips))
    secs = duration(audio)
    # pad with the last frame so a short clip set never cuts the audio; -t trims to the audio length
    if card is not None:
        at = secs - card_s
        inputs, vmap = ["-loop", "1", "-framerate", "30", "-i", str(Path(card).resolve())], "[v]"
        filt = ["-filter_complex",
                f"[0:v]fps=30,scale=1080:1920:flags=lanczos,tpad=stop_mode=clone:stop_duration={card_s + 2:.2f},ass={ass.name}[p];"
                f"[2:v]format=rgba,fade=t=in:st={at:.2f}:d=0.3:alpha=1[c];[p][c]overlay=0:0:shortest=0[v]"]
    elif frame is None:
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
