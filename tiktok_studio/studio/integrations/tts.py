"""Text-to-speech providers.

- ``kokoro``: local Kokoro-82M neural voices (Apache-2.0): natural, free, no API key. Default.
- ``espeak``: local espeak-ng (GPL tool; generated audio is yours). Robotic; last-resort fallback.
- ``elevenlabs``: natural voices with real character-level timestamps (needs ELEVENLABS_API_KEY).
- ``openai``: natural voices, timings estimated (needs OPENAI_API_KEY).

Only stock/licensed voices are used. Voice cloning is not implemented: if you add
it, use only voices you own or have written consent for.
"""
from __future__ import annotations

import base64
import importlib.util
import os
import hashlib
import json
import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

import httpx
import numpy as np

from ..render.audio import SR, read_wav


@dataclass
class TTSResult:
    path: Path
    duration: float
    words: list[dict]  # relative [{word,start,end}]
    provider: str
    license: str


STYLES = {  # espeak speed (wpm), openai instructions
    "energetic": (182, "Energetic, upbeat, fast-paced social media narrator."),
    "calm": (158, "Calm, warm and reassuring narrator."),
    "dramatic": (150, "Dramatic, suspenseful documentary narrator with pauses."),
    "funny": (178, "Playful, comedic, expressive."),
}
ESPEAK_VOICES = ["en-us+m3", "en-us+f3", "en-us+m7", "en-us+f4"]
KOKORO_VOICES = ["am_michael", "af_heart", "am_puck", "bf_emma", "am_adam", "af_bella", "bm_george", "af_nova", "am_fenrir"]  # host, sidekick, … (most natural first)
KOKORO_SPEED = {"energetic": 1.08, "calm": 0.95, "dramatic": 0.92, "funny": 1.1}
KOKORO_DIR = Path(os.environ.get("STUDIO_KOKORO_DIR", Path.home() / ".cache" / "kokoro"))
KOKORO_FILES = {"kokoro-v1.0.int8.onnx": "model", "voices-v1.0.bin": "voices"}
KOKORO_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
_kokoro = None


def kokoro_engine(transport=None):
    """Load Kokoro once, downloading the ~120 MB model files on first use."""
    global _kokoro
    if _kokoro is None:
        from kokoro_onnx import Kokoro  # optional: pip install 'tiktok-studio[voice]'
        KOKORO_DIR.mkdir(parents=True, exist_ok=True)
        for name in KOKORO_FILES:
            f = KOKORO_DIR / name
            if not f.exists():
                with httpx.Client(timeout=600, follow_redirects=True, transport=transport) as c, c.stream("GET", KOKORO_URL + name) as r:
                    r.raise_for_status()
                    tmp = f.with_suffix(".part")
                    with tmp.open("wb") as out:
                        for chunk in r.iter_bytes(1 << 20):
                            out.write(chunk)
                    tmp.rename(f)
        _kokoro = Kokoro(str(KOKORO_DIR / "kokoro-v1.0.int8.onnx"), str(KOKORO_DIR / "voices-v1.0.bin"))
    return _kokoro
OPENAI_VOICES = ["alloy", "nova", "echo", "shimmer"]


def syllables(word: str) -> int:
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 1 if re.search(r"\d", word) else 0
    n = len(re.findall(r"[aeiouy]+", w))
    if w.endswith("e") and n > 1 and not w.endswith("le"):
        n -= 1
    return max(1, n)


def estimate_word_times(text: str, audio: np.ndarray) -> list[dict]:
    """Spread words over the voiced region weighted by syllables + punctuation pauses."""
    words = text.split()
    if not words:
        return []
    hop = SR // 100
    n = max(1, len(audio) // hop)
    rms = np.sqrt((audio[: n * hop].reshape(n, hop) ** 2).mean(axis=1)) if len(audio) >= hop else np.zeros(1)
    thr = max(1e-4, rms.max() * 0.06)
    voiced = np.where(rms > thr)[0]
    start = voiced[0] / 100 if voiced.size else 0.0
    end = (voiced[-1] + 1) / 100 if voiced.size else len(audio) / SR
    weights = []
    for w in words:
        wt = syllables(w) + 0.5
        if w[-1:] in ",;:":
            wt += 1.2
        elif w[-1:] in ".!?":
            wt += 2.0
        weights.append(wt)
    total = sum(weights)
    t, out = start, []
    for w, wt in zip(words, weights):
        d = (end - start) * wt / total
        clean = w.rstrip(",;:")
        speak = d * (syllables(w) + 0.5) / wt
        out.append({"word": clean, "start": round(t, 3), "end": round(t + speak, 3)})
        t += d
    return out


class TTS:
    def __init__(self, settings, db, transport=None, project_id=None):
        self.s, self.db, self.transport, self.project_id = settings, db, transport, project_id
        self.cache_dir = settings.media_dir / "tts_cache"

    def provider(self, preferred: str = "auto") -> str:
        if preferred in ("elevenlabs", "auto") and self.s.elevenlabs_api_key:
            return "elevenlabs"
        if preferred in ("openai", "auto") and self.s.openai_api_key:
            return "openai"
        if preferred in ("kokoro", "auto") and importlib.util.find_spec("kokoro_onnx"):
            return "kokoro"
        if shutil.which("espeak-ng") or shutil.which("espeak"):
            return "espeak"
        if "flite" in subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout:
            return "flite"
        raise RuntimeError("No TTS available: install espeak-ng or set ELEVENLABS_API_KEY / OPENAI_API_KEY.")

    def synth(self, text: str, out: Path, style: str = "energetic", voice_index: int = 0,
              preferred: str = "auto", language: str = "en", voice_name: str | None = None) -> TTSResult:
        prov = self.provider(preferred)
        out = Path(out)
        if voice_name not in KOKORO_VOICES or prov != "kokoro":
            voice_name = None  # a named voice only applies to Kokoro's stock voices
        voice = self.s.elevenlabs_voice_id if prov == "elevenlabs" else (voice_name or "")
        key = hashlib.sha1(json.dumps([prov, voice, text, style, voice_index, language]).encode()).hexdigest()
        wav, meta = self.cache_dir / f"{key}.wav", self.cache_dir / f"{key}.json"
        if wav.exists() and meta.exists():  # identical line already voiced: reuse, no API cost
            shutil.copyfile(wav, out)
            m = json.loads(meta.read_text())
            self.db.record_usage(prov, "tts_cache_hit", units=len(text), cost_usd=0, project_id=self.project_id)
            return TTSResult(out, m["duration"], m["words"], m["provider"], m["license"])
        args = (text, out, style, voice_index, language) + ((voice_name,) if voice_name else ())
        res = getattr(self, f"_{prov}")(*args)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(out, wav)
        meta.write_text(json.dumps({"duration": res.duration, "words": res.words, "provider": res.provider, "license": res.license}))
        return res

    def _kokoro(self, text, out, style, vi, language, voice_name=None):
        import soundfile as sf
        samples, sr = kokoro_engine().create(text, voice=voice_name or KOKORO_VOICES[vi % len(KOKORO_VOICES)],
                                             speed=KOKORO_SPEED.get(style, 1.0), lang="en-us" if language == "en" else language)
        raw = out.with_suffix(".raw.wav")
        sf.write(raw, samples, sr)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af", "loudnorm=I=-16",
                        "-ar", str(SR), "-ac", "1", str(out)], check=True)
        raw.unlink(missing_ok=True)
        audio = read_wav(out)
        self.db.record_usage("kokoro", "tts", units=len(text), cost_usd=0, detail="local", project_id=self.project_id)
        return TTSResult(out, len(audio) / SR, estimate_word_times(text, audio), "kokoro",
                         "Kokoro-82M voice (Apache-2.0), generated locally; output owned by you.")

    def _espeak(self, text, out, style, vi, language):
        exe = shutil.which("espeak-ng") or shutil.which("espeak")
        speed = STYLES.get(style, STYLES["energetic"])[0]
        voice = ESPEAK_VOICES[vi % len(ESPEAK_VOICES)] if language == "en" else language
        raw = out.with_suffix(".raw.wav")
        subprocess.run([exe, "-v", voice, "-s", str(speed), "-p", str(48 + vi * 8), "-w", str(raw), text], check=True,
                       capture_output=True)
        # light polish: high-pass, gentle compression, normalise
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af",
                        "highpass=f=90,acompressor=threshold=-18dB:ratio=3:attack=5:release=60,loudnorm=I=-16",
                        "-ar", str(SR), "-ac", "1", str(out)], check=True)
        raw.unlink(missing_ok=True)
        audio = read_wav(out)
        self.db.record_usage("espeak", "tts", units=len(text), cost_usd=0, detail="local", project_id=self.project_id)
        return TTSResult(out, len(audio) / SR, estimate_word_times(text, audio), "espeak-ng",
                         "Generated locally with espeak-ng; output owned by you.")

    def _flite(self, text, out, style, vi, language):  # last resort: the voice built into ffmpeg, fully offline
        src = out.with_suffix(".txt")
        src.write_text(text)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"flite=textfile={src.name}:voice={('rms', 'slt', 'awb', 'kal16')[vi % 4]}",
                        "-af", "loudnorm=I=-16", "-ar", str(SR), "-ac", "1", str(out.resolve())], check=True, cwd=src.parent)
        src.unlink()
        audio = read_wav(out)
        return TTSResult(out, len(audio) / SR, estimate_word_times(text, audio), "flite", "Generated locally with FFmpeg's libflite; output owned by you.")

    def _elevenlabs(self, text, out, style, vi, language):
        voice = self.s.elevenlabs_voice_id or "21m00Tcm4TlvDq8ikWAM"
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps"
        stability = {"energetic": 0.35, "calm": 0.7, "dramatic": 0.45, "funny": 0.3}.get(style, 0.45)
        with httpx.Client(timeout=120, transport=self.transport) as c:
            r = c.post(url, headers={"xi-api-key": self.s.elevenlabs_api_key},
                       json={"text": text, "model_id": "eleven_multilingual_v2",
                             "voice_settings": {"stability": stability, "similarity_boost": 0.75, "style": 0.3}})
            r.raise_for_status()
        data = r.json()
        mp3 = out.with_suffix(".mp3")
        mp3.write_bytes(base64.b64decode(data["audio_base64"]))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3), "-ar", str(SR), "-ac", "1", str(out)], check=True)
        mp3.unlink(missing_ok=True)
        audio = read_wav(out)
        words = _words_from_chars(data.get("alignment") or {})
        self.db.record_usage("elevenlabs", "tts", units=len(text), cost_usd=len(text) * 0.00018, detail=voice, project_id=self.project_id)
        return TTSResult(out, len(audio) / SR, words or estimate_word_times(text, audio), "elevenlabs",
                         "ElevenLabs stock voice; commercial use per your ElevenLabs plan.")

    def _openai(self, text, out, style, vi, language):
        with httpx.Client(timeout=120, transport=self.transport) as c:
            r = c.post("https://api.openai.com/v1/audio/speech",
                       headers={"Authorization": f"Bearer {self.s.openai_api_key}"},
                       json={"model": "gpt-4o-mini-tts", "voice": OPENAI_VOICES[vi % len(OPENAI_VOICES)], "input": text,
                             "instructions": STYLES.get(style, STYLES["energetic"])[1], "response_format": "wav"})
            r.raise_for_status()
        tmp = out.with_suffix(".src.wav")
        tmp.write_bytes(r.content)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp), "-ar", str(SR), "-ac", "1", str(out)], check=True)
        tmp.unlink(missing_ok=True)
        audio = read_wav(out)
        self.db.record_usage("openai", "tts", units=len(text), cost_usd=len(text) * 0.000015, detail="gpt-4o-mini-tts", project_id=self.project_id)
        return TTSResult(out, len(audio) / SR, estimate_word_times(text, audio), "openai",
                         "OpenAI TTS preset voice; disclose AI voice per OpenAI usage policies.")


def _words_from_chars(al: dict) -> list[dict]:
    chars = al.get("characters") or []
    st = al.get("character_start_times_seconds") or []
    en = al.get("character_end_times_seconds") or []
    words, cur, ws, we = [], "", None, None
    for c, s, e in zip(chars, st, en):
        if c.isspace():
            if cur:
                words.append({"word": cur, "start": ws, "end": we})
            cur, ws = "", None
            continue
        if ws is None:
            ws = s
        cur += c
        we = e
    if cur:
        words.append({"word": cur, "start": ws, "end": we})
    return words
