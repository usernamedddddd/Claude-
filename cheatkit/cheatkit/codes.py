"""Classic cheat codes: secret key sequences typed during play.

Feed every key press into the detector from your input loop::

    codes = CheatCodeDetector()
    codes.add(["up", "up", "down", "down", "left", "right"], lambda: give_lives(30))
    codes.add("iddqd", lambda: console.execute("god on"))   # a string = its letters

    def on_key(key):
        codes.feed(key)

A code must be typed with no more than ``timeout`` seconds between key presses.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Callable, Iterable


@dataclass
class _Code:
    keys: tuple[str, ...]
    action: Callable[[], object]
    name: str


class CheatCodeDetector:
    def __init__(self, timeout: float = 1.5, clock: Callable[[], float] = time.monotonic) -> None:
        self.timeout = timeout
        self._clock = clock
        self._codes: list[_Code] = []
        self._buffer: list[str] = []
        self._last_press: float | None = None
        self.enabled = True

    def add(
        self, keys: str | Iterable[str], action: Callable[[], object], name: str | None = None
    ) -> None:
        seq = tuple(k.lower() for k in keys)  # a str iterates as its characters
        if not seq:
            raise ValueError("a cheat code needs at least one key")
        self._codes.append(_Code(seq, action, name or "".join(seq)))

    @property
    def _max_len(self) -> int:
        return max((len(c.keys) for c in self._codes), default=0)

    def feed(self, key: str) -> list[str]:
        """Record one key press. Returns the names of codes it completed."""
        if not self.enabled or not self._codes:
            return []
        now = self._clock()
        if self._last_press is not None and now - self._last_press > self.timeout:
            self._buffer.clear()
        self._last_press = now
        self._buffer.append(key.lower())
        del self._buffer[: -self._max_len]

        fired = []
        for code in self._codes:
            n = len(code.keys)
            if tuple(self._buffer[-n:]) == code.keys:
                code.action()
                fired.append(code.name)
        if fired:
            self._buffer.clear()
        return fired

    def reset(self) -> None:
        self._buffer.clear()
        self._last_press = None
