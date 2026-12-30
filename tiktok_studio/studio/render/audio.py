"""Audio: original procedural music, synthesized SFX, mixing with ducking, envelopes.

All music and SFX are generated here, so the studio owns them outright and no
third-party licence is involved.
"""
from __future__ import annotations

import subprocess
import wave
from pathlib import Path

import numpy as np

SR = 44100

MOODS = {
    #           bpm  progression (semitones from root)                    root   scale-type
    "upbeat":     (118, [0, 7, 9, 5], 57, "major"),
    "chill":      (84, [0, 5, 9, 7], 55, "major"),
    "epic":       (96, [0, 8, 3, 10], 50, "minor"),
    "mysterious": (78, [0, 8, 5, 7], 52, "minor"),
    "emotional":  (72, [0, 9, 5, 7], 53, "major"),
    "funny":      (128, [0, 5, 7, 5], 60, "major"),
}


def read_wav(path: str | Path) -> np.ndarray:
    """Read any audio file as mono float32 at SR (via ffmpeg when needed)."""
    path = Path(path)
    tmp = path.with_suffix(".norm.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-sample_fmt", "s16", str(tmp)], check=True)
    with wave.open(str(tmp), "rb") as w:
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    tmp.unlink(missing_ok=True)
    return data


def write_wav(path: str | Path, data: np.ndarray, sr: int = SR) -> None:
    data = np.clip(data, -1, 1)
    if data.ndim == 1:
        data = np.stack([data, data], axis=1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((data * 32767).astype(np.int16).tobytes())


def duration(path: str | Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(path)],
                         capture_output=True, text=True, check=True).stdout.strip()
    return float(out)


def envelope(data: np.ndarray, fps: int) -> np.ndarray:
    """Per-video-frame RMS normalised to 0..1 (drives lip sync)."""
    hop = SR // fps
    n = max(1, len(data) // hop)
    frames = data[: n * hop].reshape(n, hop)
    rms = np.sqrt((frames ** 2).mean(axis=1))
    peak = np.percentile(rms, 95) if rms.size else 1.0
    return np.clip(rms / (peak + 1e-6), 0, 1)


def _midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def _tone(freq, dur, kind="sine", amp=0.2):
    t = np.arange(int(dur * SR)) / SR
    if kind == "saw":
        x = 2 * (t * freq % 1) - 1
    elif kind == "square":
        x = np.sign(np.sin(2 * np.pi * freq * t))
    elif kind == "tri":
        x = 2 * np.abs(2 * (t * freq % 1) - 1) - 1
    else:
        x = np.sin(2 * np.pi * freq * t)
    return x * amp


def _adsr(n, a=0.01, d=0.1, s=0.6, r=0.2):
    env = np.ones(n) * s
    A, D, R = int(a * SR), int(d * SR), int(r * SR)
    A = min(A, n)
    env[:A] = np.linspace(0, 1, A)
    D2 = min(D, n - A)
    env[A:A + D2] = np.linspace(1, s, D2)
    if R < n:
        env[-R:] *= np.linspace(1, 0, R)
    return env


def _lowpass(x, cutoff_hz: float, taps: int = 101):
    """Windowed-sinc FIR low-pass (vectorised)."""
    fc = cutoff_hz / SR
    n = np.arange(taps) - (taps - 1) / 2
    h = np.sinc(2 * fc * n) * np.hamming(taps)
    h /= h.sum()
    return np.convolve(x, h, mode="same").astype(np.float32)


def generate_music(mood: str, seconds: float, seed: int = 0) -> np.ndarray:
    bpm, prog, root, scale = MOODS.get(mood, MOODS["upbeat"])
    rng = np.random.default_rng(seed)
    beat = 60 / bpm
    bar = beat * 4
    total = int((seconds + 1) * SR)
    out = np.zeros(total, np.float32)
    third = 4 if scale == "major" else 3
    n_bars = int(seconds / bar) + 2
    for b in range(n_bars):
        start = int(b * bar * SR)
        if start >= total:
            break
        deg = prog[b % len(prog)]
        chord = [root + deg, root + deg + third, root + deg + 7, root + deg + 12]
        # pad
        pad = sum(_tone(_midi(n), bar, "saw", 0.035) + _tone(_midi(n) * 1.004, bar, "saw", 0.03) for n in chord)
        pad *= _adsr(len(pad), 0.25, 0.3, 0.8, 0.35)
        _add(out, pad, start)
        # bass: eighth notes
        for e in range(8):
            s = start + int(e * beat / 2 * SR)
            note = _tone(_midi(root + deg - 12), beat / 2 * 0.9, "tri", 0.22)
            note *= _adsr(len(note), 0.005, 0.08, 0.5, 0.05)
            _add(out, note, s)
        # arpeggio for energetic moods
        if mood in ("upbeat", "funny", "epic"):
            steps = 16 if mood != "epic" else 8
            for e in range(steps):
                n = chord[(e * (1 if mood != "funny" else 3)) % len(chord)] + 12
                s = start + int(e * bar / steps * SR)
                pl = _tone(_midi(n), bar / steps * 0.9, "square" if mood == "funny" else "tri", 0.045)
                pl *= np.exp(-np.linspace(0, 6, len(pl)))
                _add(out, pl, s)
        # drums
        for q in range(4):
            s = start + int(q * beat * SR)
            if mood not in ("emotional", "mysterious") or q % 2 == 0:
                _add(out, _kick(), s)
            hs = start + int((q + 0.5) * beat * SR)
            if mood in ("upbeat", "funny", "chill", "epic"):
                _add(out, _hat(rng), hs)
            if q in (1, 3) and mood in ("upbeat", "funny", "epic"):
                _add(out, _snare(rng), s)
    out = _lowpass(out, 2500 if mood in ("chill", "mysterious", "emotional") else 6000)
    fade = int(1.5 * SR)
    out[:fade] *= np.linspace(0, 1, fade)
    out = out[: int(seconds * SR)]
    out[-fade:] *= np.linspace(1, 0, min(fade, len(out)))
    return out / (np.max(np.abs(out)) + 1e-6) * 0.5


def _add(buf, x, start):
    if start >= len(buf):
        return
    end = min(len(buf), start + len(x))
    buf[start:end] += x[: end - start]


def _kick():
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    f = 120 * np.exp(-t * 18) + 45
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14) * 0.55


def _hat(rng):
    n = int(0.05 * SR)
    x = rng.standard_normal(n) * np.exp(-np.linspace(0, 9, n)) * 0.07
    return np.diff(x, prepend=0)


def _snare(rng):
    n = int(0.18 * SR)
    t = np.arange(n) / SR
    return (rng.standard_normal(n) * 0.18 + np.sin(2 * np.pi * 190 * t) * 0.15) * np.exp(-t * 22)


# ---- SFX ---------------------------------------------------------------------
def sfx(kind: str, seed: int = 0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    if kind == "whoosh":
        n = int(0.42 * SR)
        noise = rng.standard_normal(n)
        env = np.sin(np.linspace(0, np.pi, n)) ** 2
        # sweep: crossfade a dark and a bright filtered copy
        dark, bright = _lowpass(noise, 400), _lowpass(noise, 5000)
        ramp = np.linspace(0, 1, n)
        out = dark * (1 - ramp) + bright * ramp
        return out * env * 0.6
    if kind == "pop":
        n = int(0.09 * SR)
        t = np.arange(n) / SR
        f = 900 * np.exp(-t * 40) + 300
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 45) * 0.45
    if kind == "ding":
        n = int(0.7 * SR)
        t = np.arange(n) / SR
        x = np.sin(2 * np.pi * 1320 * t) + 0.4 * np.sin(2 * np.pi * 2640 * t) + 0.2 * np.sin(2 * np.pi * 3960 * t)
        return x * np.exp(-t * 6) * 0.25
    if kind == "footsteps":  # four soft heel strikes
        n = int(1.5 * SR)
        out = np.zeros(n)
        for i in range(4):
            m = int(0.12 * SR)
            t = np.arange(m) / SR
            step = _lowpass(rng.standard_normal(m), 700) * np.exp(-t * 40) * 1.6 + np.sin(2 * np.pi * 90 * t) * np.exp(-t * 50) * 0.5
            _add(out, step, int(i * 0.36 * SR))
        return out * 0.8
    if kind == "door":  # creak, then the latch thud
        n = int(0.9 * SR)
        t = np.arange(n) / SR
        f = 320 - 140 * t / 0.9
        creak = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * t)) * 0.12
        creak *= np.clip(t / 0.05, 0, 1) * np.clip((0.6 - t) / 0.1, 0, 1)
        thud_t = t[: int(0.3 * SR)]
        thud = np.sin(2 * np.pi * 70 * thud_t) * np.exp(-thud_t * 25) * 0.7
        out = _lowpass(creak, 2500)
        _add(out, thud, int(0.6 * SR))
        return out
    if kind == "phone":  # two vibration buzzes
        n = int(1.0 * SR)
        t = np.arange(n) / SR
        gate = ((t % 0.5) < 0.3).astype(float)
        return np.tanh(3 * np.sin(2 * np.pi * 175 * t)) * gate * 0.3
    if kind == "impact":  # low hit plus a crack
        n = int(0.7 * SR)
        t = np.arange(n) / SR
        f = 110 * np.exp(-t * 6) + 40
        hit = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6) * 0.8
        crack = rng.standard_normal(n) * np.exp(-t * 60) * 0.5
        return hit + crack
    if kind == "riser":  # tension swell into the scene
        n = int(1.6 * SR)
        t = np.arange(n) / SR
        f = 180 * (8 ** (t / 1.6))
        tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25 + _lowpass(rng.standard_normal(n), 3000) * 0.4
        return tone * (t / 1.6) ** 2 * 0.8
    if kind == "boom":
        n = int(0.8 * SR)
        t = np.arange(n) / SR
        f = 80 * np.exp(-t * 4) + 30
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.7 + rng.standard_normal(n) * 0.05) * np.exp(-t * 5)
    if kind == "machine_hum":  # mains hum with harmonics and a slow wobble
        n = int(2.0 * SR)
        t = np.arange(n) / SR
        x = sum(np.sin(2 * np.pi * 60 * k * t) / k for k in (1, 2, 3, 5)) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.7 * t))
        return x * np.clip(t / 0.2, 0, 1) * np.clip((2.0 - t) / 0.3, 0, 1) * 0.18
    if kind == "explosion":  # sub drop plus a long noise roar
        n = int(2.2 * SR)
        t = np.arange(n) / SR
        f = 60 * np.exp(-t * 3) + 25
        sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.5) * 0.8
        roar = _lowpass(rng.standard_normal(n), 1200) * np.exp(-t * 1.6) * 1.2
        return np.tanh((sub + roar) * 1.5) * 0.8
    if kind == "growl":  # rough low voice: amplitude-modulated buzz
        n = int(1.4 * SR)
        t = np.arange(n) / SR
        f = 70 + 15 * np.sin(2 * np.pi * 1.3 * t)
        buzz = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 9 * t)))
        x = _lowpass(buzz + rng.standard_normal(n) * 0.3, 900)
        return x * np.sin(np.linspace(0, np.pi, n)) * 0.7
    if kind == "drone":  # dark detuned pad for tension
        n = int(3.0 * SR)
        t = np.arange(n) / SR
        x = np.sin(2 * np.pi * 55 * t) + np.sin(2 * np.pi * 55.7 * t) + 0.5 * np.sin(2 * np.pi * 82.6 * t)
        return x * np.sin(np.linspace(0, np.pi, n)) * 0.2
    if kind == "vine_boom":  # the meme bass drop: a hard, saturated low hit with a long tail
        n = int(1.5 * SR)
        t = np.arange(n) / SR
        f = 46 + 70 * np.exp(-t * 26)
        x = np.tanh(3.2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 3.1)
        return _lowpass(x + rng.standard_normal(n) * np.exp(-t * 90) * 0.5, 1400) * 1.25
    if kind == "splash":  # bright burst, then falling droplets
        n = int(1.3 * SR)
        t = np.arange(n) / SR
        noise = rng.standard_normal(n)
        x = (_lowpass(noise, 6500) * np.exp(-t * 7) + _lowpass(noise, 900) * np.exp(-t * 4) * 1.4) * np.clip(t / 0.012, 0, 1) * 0.75
        for _ in range(16):
            m = int(0.06 * SR)
            q = np.arange(m) / SR
            f0 = rng.uniform(700, 1900)
            _add(x, np.sin(2 * np.pi * (f0 * q + f0 * 5 * q * q)) * np.exp(-q * 60) * rng.uniform(0.05, 0.2), int(rng.uniform(0.25, 1.1) * SR))
        return x
    if kind == "sword_clash":  # struck steel: inharmonic partials over a click
        n = int(1.1 * SR)
        t = np.arange(n) / SR
        x = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * a * np.exp(-t * d) for f, a, d in
                ((1180, .4, 6), (2310, .5, 5), (3490, .45, 7), (4870, .35, 9), (6620, .3, 12), (8210, .2, 16)))
        return (x + rng.standard_normal(n) * np.exp(-t * 110)) * 0.42
    if kind == "sparkle":  # a rising run of small bells
        out = np.zeros(int(1.2 * SR))
        for i, note in enumerate((84, 88, 91, 96, 100, 103)):
            t = np.arange(int(0.6 * SR)) / SR
            _add(out, (np.sin(2 * np.pi * _midi(note) * t) + 0.35 * np.sin(2 * np.pi * _midi(note) * 2.76 * t)) * np.exp(-t * 9) * 0.17, int(i * 0.065 * SR))
        return out
    if kind == "gasp_sting":  # a stabbed diminished chord that bends up
        n = int(0.95 * SR)
        t = np.arange(n) / SR
        x = sum(2 * ((_midi(k) * (t + 0.02 * t * t)) % 1) - 1 for k in (62, 65, 68, 71, 74)) / 5
        return _lowpass(x, 4200) * np.exp(-t * 3.6) * np.clip(t / 0.008, 0, 1) * 0.8
    if kind == "heartbeat":  # two lub-dubs
        out = np.zeros(int(1.5 * SR))
        for at, a in ((0, 1), (0.24, 0.7), (0.76, 1), (1.0, 0.7)):
            t = np.arange(int(0.22 * SR)) / SR
            _add(out, np.sin(2 * np.pi * np.cumsum(48 + 40 * np.exp(-t * 30)) / SR) * np.exp(-t * 17) * a, int(at * SR))
        return out * 1.1
    return np.zeros(1)


SFX_KINDS = ("whoosh", "pop", "ding", "footsteps", "door", "phone", "impact", "riser", "boom", "machine_hum", "explosion", "growl",
             "drone", "vine_boom", "splash", "sword_clash", "sparkle", "gasp_sting", "heartbeat", "silence")


def score(mood: str, seconds: float, seed: int = 0) -> np.ndarray:
    """An orchestral bed for story films: strings, choir-like pad, ostinato and low drums, with a hall reverb."""
    bpm, prog, root, drums, ost = {
        "dramatic": (92, [0, 8, 3, 7], 50, 0.7, 0.5), "suspense": (76, [0, 1, 0, -2], 45, 0.35, 0.22),
        "epic": (126, [0, 8, 3, 10], 50, 1.0, 1.0), "mystery": (70, [0, 3, 8, 7], 52, 0.0, 0.3)}[mood]
    rng = np.random.default_rng(seed)
    beat, n = 60 / bpm, int(seconds * SR)
    out, dry = np.zeros(n, np.float32), np.zeros(n, np.float32)
    for b in range(int(seconds / (beat * 4)) + 1):
        at, deg = b * beat * 4, prog[b % 4]
        third = 4 if deg in (8, 3, 10) else 3
        chord = [root + deg - 12, root + deg, root + deg + 7, root + deg + 12, root + deg + 12 + third]
        dur = beat * 4 * 1.08
        t = np.arange(int(dur * SR)) / SR
        pad = np.zeros(len(t))
        for k in chord:
            for det in (0.996, 1.0, 1.0045):
                pad += 2 * ((_midi(k) * det * t + rng.random()) % 1) - 1
        swell = np.clip(t / (0.6 if mood != "epic" else 0.12), 0, 1) * np.clip((dur - t) / 0.35, 0, 1)
        _add(out, _lowpass(pad, 1500 if mood == "epic" else 1000) * swell * 0.032, int(at * SR))
        for e in range(8):  # short strings
            k = [chord[1], chord[2], chord[3], chord[2]][e % 4] + (12 if e % 8 == 6 else 0)
            q = np.arange(int(beat * 0.45 * SR)) / SR
            note = _lowpass(2 * ((_midi(k) * q) % 1) - 1, 2600) * np.exp(-q * 11) * np.clip(q / 0.006, 0, 1)
            _add(out, note * 0.2 * ost * (1.25 if e % 4 == 0 else 0.8), int((at + e * beat / 2) * SR))
        for q, a in ((0, 1), (1.5, 0.6), (2, 0.85), (3, 0.6), (3.5, 0.75)):  # big drums
            if drums:
                u = np.arange(int(0.6 * SR)) / SR
                hit = np.sin(2 * np.pi * np.cumsum(52 + 60 * np.exp(-u * 28)) / SR) * np.exp(-u * 7) + _lowpass(rng.standard_normal(len(u)), 900) * np.exp(-u * 24) * 0.7
                _add(dry, hit * 0.42 * drums * a, int((at + q * beat) * SR))
        if mood in ("mystery", "suspense"):  # lonely bells
            for q in (0, 1.5, 2.5):
                u = np.arange(int(1.4 * SR)) / SR
                k = chord[int(rng.integers(2, 5))] + 12
                _add(out, np.sin(2 * np.pi * _midi(k) * u) * np.exp(-u * 3) * 0.085, int((at + q * beat) * SR))
    ir = rng.standard_normal(int(1.8 * SR)) * np.exp(-np.arange(int(1.8 * SR)) / SR * 3.2)
    size = 1 << int(np.ceil(np.log2(n + len(ir))))
    wet = np.fft.irfft(np.fft.rfft(out + dry * 0.5, size) * np.fft.rfft(_lowpass(ir, 3800), size), size)[:n]
    x = out + dry + wet / (np.abs(wet).max() + 1e-6) * np.abs(out).max() * 0.55
    return (x / (np.abs(x).max() + 1e-6) * 0.5).astype(np.float32)


def mix_track(seconds: float, voice: list[tuple[float, np.ndarray]], sfx_events: list[tuple[float, str]],
              music: np.ndarray | None, music_gain: float = 0.22, duck_to: float = 0.35) -> np.ndarray:
    n = int(seconds * SR)
    v = np.zeros(n, np.float32)
    for start, data in voice:
        _add(v, data, int(start * SR))
    fx = np.zeros(n, np.float32)
    for i, (t, kind) in enumerate(sfx_events):
        _add(fx, sfx(kind, i), int(t * SR))
    mix = v * 1.0 + fx * 0.6
    if music is not None:
        m = np.zeros(n, np.float32)
        _add(m, music, 0)
        for t, kind in sfx_events:  # "silence": the music drops out for a beat (before a reveal)
            if kind == "silence":
                a, b = int(t * SR), int((t + 1.0) * SR)
                fade = int(0.08 * SR)
                m[a:b] = 0
                m[max(0, a - fade):a] *= np.linspace(1, 0, len(m[max(0, a - fade):a]), dtype=np.float32)
                m[b:b + fade] *= np.linspace(0, 1, len(m[b:b + fade]), dtype=np.float32)
        # sidechain-style ducking: smoothed voice envelope lowers the music
        hop = 1024
        k = max(1, n // hop)
        env = np.sqrt((v[: k * hop].reshape(k, hop) ** 2).mean(axis=1))
        env = np.clip(env / (env.max() + 1e-6) * 3, 0, 1)
        env = np.convolve(env, np.ones(8) / 8, mode="same")
        env = np.repeat(env, hop)
        env = np.pad(env, (0, n - len(env)), mode="edge")
        gain = music_gain * (1 - (1 - duck_to) * env)
        mix += m * gain
    peak = np.max(np.abs(mix)) + 1e-6
    return mix / peak * 0.9 if peak > 0.9 else mix
