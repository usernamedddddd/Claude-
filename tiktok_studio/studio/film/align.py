"""Word timings for one-word subtitles: local faster-whisper alignment, syllable estimate as fallback."""
from __future__ import annotations

import difflib
import functools
import re
from pathlib import Path

from ..integrations.tts import estimate_word_times
from ..render.audio import read_wav

MIN_MATCH = 0.6


@functools.lru_cache(maxsize=1)
def _model():
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return None
    return WhisperModel("base.en", device="cpu", compute_type="int8")


def _norm(w: str) -> str:
    return re.sub(r"[^a-z0-9']", "", w.lower())


def align_words(wav: Path, text: str) -> list[dict]:
    """Always returns exactly the script's words (as estimate_word_times spells them), times in seconds."""
    words = [w.rstrip(",;:") for w in text.split()]
    model = _model()
    if model is None or not words:
        return estimate_word_times(text, read_wav(wav))
    segments, _ = model.transcribe(str(wav), word_timestamps=True, language="en")
    heard = [(_norm(w.word), w.start, w.end) for s in segments for w in (s.words or []) if _norm(w.word)]
    sm = difflib.SequenceMatcher(a=[_norm(w) for w in words], b=[h[0] for h in heard], autojunk=False)
    times: list[tuple[float, float] | None] = [None] * len(words)
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            times[a + k] = (heard[b + k][1], heard[b + k][2])
    if sum(t is not None for t in times) < MIN_MATCH * len(words):
        return estimate_word_times(text, read_wav(wav))
    # Unheard words share the gap between their matched neighbours.
    i = 0
    while i < len(words):
        if times[i] is not None:
            i += 1
            continue
        j = i
        while j < len(words) and times[j] is None:
            j += 1
        lo = times[i - 1][1] if i else (times[j][0] if j < len(words) else 0.0)
        hi = times[j][0] if j < len(words) else lo + 0.25 * (j - i)
        step = max(hi - lo, 0.0) / (j - i)
        for k in range(i, j):
            times[k] = (lo + step * (k - i), lo + step * (k - i + 1))
        i = j
    return [{"word": w, "start": round(s, 3), "end": round(max(e, s), 3)} for w, (s, e) in zip(words, times)]
