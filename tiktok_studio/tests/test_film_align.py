from types import SimpleNamespace

import numpy as np

from studio.film import align
from studio.integrations.tts import estimate_word_times
from studio.render.audio import SR, write_wav

TEXT = "Max followed the hum, down the stairs."


def wav(tmp_path):
    t = np.arange(int(2.5 * SR)) / SR
    p = tmp_path / "a.wav"
    write_wav(p, (0.3 * np.sin(2 * np.pi * 220 * t)).astype(np.float32))
    return p


def test_falls_back_to_estimate_without_whisper(tmp_path, monkeypatch):
    monkeypatch.setattr(align, "_model", lambda: None)
    p = wav(tmp_path)
    from studio.render.audio import read_wav
    assert align.align_words(p, TEXT) == estimate_word_times(TEXT, read_wav(p))


def test_whisper_words_mapped_onto_script_words(tmp_path, monkeypatch):
    heard = [(" max", 0.1, 0.4), (" Followed", 0.45, 0.9), (" the", 0.95, 1.05), (" hum.", 1.1, 1.4),
             (" down", 1.6, 1.8), (" stairs", 2.0, 2.4)]  # "the" before stairs was missed
    seg = SimpleNamespace(words=[SimpleNamespace(word=w, start=s, end=e) for w, s, e in heard])
    fake = SimpleNamespace(transcribe=lambda *a, **k: ([seg], None))
    monkeypatch.setattr(align, "_model", lambda: fake)
    out = align.align_words(wav(tmp_path), TEXT)
    assert [w["word"] for w in out] == ["Max", "followed", "the", "hum", "down", "the", "stairs."]
    assert out[0]["start"] == 0.1 and out[-1]["end"] == 2.4
    starts = [w["start"] for w in out]
    assert starts == sorted(starts) and all(w["end"] >= w["start"] for w in out)


def test_poor_match_falls_back(tmp_path, monkeypatch):
    seg = SimpleNamespace(words=[SimpleNamespace(word=" banana", start=0.1, end=0.5)])
    monkeypatch.setattr(align, "_model", lambda: SimpleNamespace(transcribe=lambda *a, **k: ([seg], None)))
    p = wav(tmp_path)
    from studio.render.audio import read_wav
    assert align.align_words(p, TEXT) == estimate_word_times(TEXT, read_wav(p))
