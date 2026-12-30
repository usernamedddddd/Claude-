import json
import subprocess

import numpy as np

from studio.film.assemble import assemble, subtitles_ass
from studio.render.audio import SR, write_wav

WORDS = [{"word": "The", "start": 0.2, "end": 0.5}, {"word": "door,", "start": 0.5, "end": 1.0},
         {"word": "opened.", "start": 1.1, "end": 1.6}]


def _clip(path, color, secs):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color=c={color}:s=720x1280:r=15:d={secs}",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", str(path)], check=True)
    return path


def _probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:format=duration",
                          "-of", "json", str(path)], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def test_ass_has_one_event_per_word(tmp_path):
    ass = subtitles_ass(WORDS, {"opened"}, tmp_path / "s.ass").read_text()
    events = [l for l in ass.splitlines() if l.startswith("Dialogue:")]
    assert len(events) == 3
    assert "0:00:00.20,0:00:00.50" in events[0] and "0:00:01.10,0:00:01.60" in events[2]
    assert "\\pos(540,1114)" in events[0] and "\\an5" in events[0]
    assert "&H0033CCFF&" in events[2] and "&H0033CCFF&" not in events[0]


def test_assemble_upscales_and_matches_audio(tmp_path):
    clips = [_clip(tmp_path / "a.mp4", "0x203060", 1.0), _clip(tmp_path / "b.mp4", "0x302010", 1.0)]
    t = np.arange(int(2.0 * SR)) / SR
    write_wav(tmp_path / "mix.wav", (np.sin(2 * np.pi * 330 * t) * 0.3).astype(np.float32))
    ass = subtitles_ass(WORDS, set(), tmp_path / "s.ass")
    out = assemble(clips, tmp_path / "mix.wav", ass, tmp_path / "out.mp4")
    p = _probe(out)
    v = next(s for s in p["streams"] if s["codec_type"] == "video")
    assert (v["width"], v["height"], v["r_frame_rate"]) == (1080, 1920, "30/1")
    assert abs(float(p["format"]["duration"]) - 2.0) <= 0.05
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", "0.75", "-i", str(out), "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    img = np.frombuffer(raw, np.uint8).reshape(1920, 1080, 3)
    band = img[1060:1170].min(axis=-1)
    assert (band > 230).sum() > 200  # white word "door," near y=1114
    assert (img[300:400].min(axis=-1) > 230).sum() == 0  # no text elsewhere


def test_toon_subtitles_sit_on_panel_bottom_in_yellow_italic(tmp_path):
    from studio.film.layout import PANEL_H, PANEL_Y
    ass = subtitles_ass(WORDS, set(), tmp_path / "s.ass", style="toon").read_text()
    ev = [l for l in ass.splitlines() if l.startswith("Dialogue:")]
    assert f"\\pos(540,{PANEL_Y + PANEL_H - 70})" in ev[0]
    assert "DOOR," in ev[1]  # reference look: upper-case words
    style = next(l for l in ass.splitlines() if l.startswith("Style: Word"))
    assert "Inter Display Black" in style and "&H000AD6FF" in style and style.split(",")[7] == "-1"  # italic


def test_toon_assemble_puts_clips_in_paper_frame(tmp_path):
    from studio.film.layout import PANEL_H, PANEL_Y, paper_frame
    clips = [_clip(tmp_path / "a.mp4", "0x20a040", 1.0)]
    t = np.arange(int(1.0 * SR)) / SR
    write_wav(tmp_path / "mix.wav", (np.sin(2 * np.pi * 330 * t) * 0.3).astype(np.float32))
    ass = subtitles_ass([], set(), tmp_path / "s.ass", style="toon")
    frame = paper_frame("What If You Never Slept Again?", "", tmp_path / "frame.png")
    out = assemble(clips, tmp_path / "mix.wav", ass, tmp_path / "out.mp4", frame=frame)
    v = next(s for s in _probe(out)["streams"] if s["codec_type"] == "video")
    assert (v["width"], v["height"], v["r_frame_rate"]) == (1080, 1920, "30/1")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", "0.5", "-i", str(out), "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    img = np.frombuffer(raw, np.uint8).reshape(1920, 1080, 3).astype(int)
    mid = img[PANEL_Y + PANEL_H // 2, 540]
    assert abs(mid[0] - 0x20) < 20 and abs(mid[1] - 0xa0) < 20  # clip fills the panel
    assert not (abs(img[1700, 100] - mid) < 20).all()  # paper, not the clip, below the panel


def test_lowpoly_subtitles_carry_the_title_card_and_channel_tag(tmp_path):
    out = subtitles_ass([{"word": "town", "start": 0.0, "end": 9.0}], set(), tmp_path / "s.ass", style="lowpoly",
                        title="In This Town, Everybody Has the Same Dream (part 1)").read_text()
    assert out.count(",Title,") == 1 and "\\N" in out and "After The Door" in out and "TOWN" in out
