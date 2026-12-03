"""Short hit / miss / kill sounds, synthesised once into the user folder.

Uses QtMultimedia's QSoundEffect when available; if audio is missing or fails,
everything stays silent rather than raising.
"""
from __future__ import annotations

import logging
import math
import struct
import wave
from pathlib import Path

from PySide6.QtCore import QUrl

log = logging.getLogger(__name__)
RATE = 44100

# name: list of (frequency Hz, duration ms, volume 0-1)
TONES = {
    "hit": [(1320, 45, 0.55)],
    "miss": [(220, 35, 0.35)],
    "kill": [(990, 40, 0.5), (1480, 60, 0.5)],
}


def _write(path: Path, parts) -> None:
    frames = bytearray()
    for freq, ms, vol in parts:
        n = int(RATE * ms / 1000)
        for i in range(n):
            env = min(1.0, i / 200) * (1 - i / n) ** 2  # click-free attack, fast decay
            frames += struct.pack("<h", int(32767 * vol * env * math.sin(2 * math.pi * freq * i / RATE)))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(bytes(frames))


class Sounds:
    def __init__(self, folder: Path, volume: float = 0.6):
        self.enabled = True
        self.effects = {}
        try:
            from PySide6.QtMultimedia import QSoundEffect
        except ImportError:
            log.info("QtMultimedia not available; sounds disabled")
            return
        folder.mkdir(parents=True, exist_ok=True)
        for name, parts in TONES.items():
            path = folder / f"{name}.wav"
            if not path.exists():
                _write(path, parts)
            fx = QSoundEffect()
            fx.setSource(QUrl.fromLocalFile(str(path)))
            fx.setVolume(volume)
            self.effects[name] = fx

    def play(self, name: str) -> None:
        fx = self.effects.get(name)
        if self.enabled and fx is not None:
            try:
                fx.play()
            except RuntimeError:  # audio device vanished: stay silent
                pass
