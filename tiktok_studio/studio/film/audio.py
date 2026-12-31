"""Film soundtrack: voice lines, timed SFX cues and music, normalised to -14 LUFS."""
import json
import re
import subprocess
from pathlib import Path

from studio.film.models import Line
from studio.film.timing import ShotTime
from studio.render.audio import generate_music, mix_track, read_wav, write_wav

LOUDNORM = "loudnorm=I=-14:TP=-3.0:LRA=11"  # AAC encoding overshoots the target by up to 1.1 dB


def film_cues(lines: list[Line], times: list[ShotTime]) -> list[tuple[float, str]]:
    """Each line's sfx land on its shots' start times in order; a whoosh marks every set change."""
    cues, prev_set = [], None
    for li, line in enumerate(lines):
        starts = [t.start for t in times if t.line == li]
        for si, t in enumerate(x for x in times if x.line == li):
            s = line.shots[t.shot].set
            if prev_set is not None and s != prev_set:
                cues.append((t.start, "whoosh"))
            prev_set = s
            if si == 0:
                cues += [(starts[min(k, len(starts) - 1)], kind) for k, kind in enumerate(line.sfx)]
    return sorted(cues, key=lambda c: c[0])


def film_mix(voice: list[tuple[float, Path]], cues: list[tuple[float, str]], mood: str, seconds: float, seed: int,
             out: Path, music: bool = True, bed=None, duck_to: float = 0.35) -> Path:
    """bed: ready-made music instead of the mood's own. duck_to: how far the music drops under a voice."""
    raw = out.with_suffix(".raw.wav")
    mix = mix_track(seconds, [(t, read_wav(p)) for t, p in voice], cues,
                    bed if bed is not None else generate_music(mood, seconds, seed) if music else None, duck_to=duck_to)
    write_wav(raw, mix)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(raw), "-af", LOUDNORM + ":print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True, check=True)
    m = json.loads(re.findall(r"\{[^{}]*\}", r.stderr)[-1])
    second = (f"{LOUDNORM}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
              f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
              ",aresample=48000,alimiter=limit=0.7:attack=2:release=60:level=disabled")  # loud hits otherwise overshoot by 2.5 dB in AAC
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af", second, "-ar", "48000", str(out)],
                   check=True, capture_output=True)
    raw.unlink()
    return out
