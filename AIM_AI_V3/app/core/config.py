"""User settings stored as JSON in the user folder."""
from __future__ import annotations

import copy
import json
import logging
from pathlib import Path
from typing import Any

from . import paths

log = logging.getLogger(__name__)

DEFAULTS: dict[str, Any] = {
    "mouse": {"dpi": 800, "sensitivity": 0.35, "game_yaw": "valorant", "raw_input": True},
    "crosshair": {"color": "#00ffaa", "length": 6, "thickness": 2, "gap": 3,
                  "dot": True, "outline": True},
    "aim": {"difficulty": 5, "duration_s": 60, "sound": True},
    "ai": {
        "llm_enabled": False,
        "endpoint": "http://127.0.0.1:11434",
        "model": "llama3.1:8b-instruct-q4_K_M",
        "num_gpu": -1,          # -1 = let the runtime decide, 0 = CPU only
        "num_ctx": 4096,
        "timeout_s": 60,
        "allow_remote": False,  # local-only by default
    },
    "map_images": {},           # map id -> user-supplied minimap image path
    "ui": {"last_page": "command"},
    "sens_finder": {"history": []},
}


def _merge(base: dict, extra: dict) -> dict:
    out = copy.deepcopy(base)
    for k, v in extra.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _merge(out[k], v)
        else:
            out[k] = v
    return out


class Config:
    def __init__(self, path: Path | None = None):
        self.path = path or paths.config_path()
        self.data = copy.deepcopy(DEFAULTS)
        self.load()

    def load(self) -> None:
        if not self.path.exists():
            return
        try:
            loaded = json.loads(self.path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                self.data = _merge(DEFAULTS, loaded)
        except (OSError, ValueError) as exc:
            # Keep the broken file for the user; start from defaults.
            log.warning("settings unreadable (%s); using defaults", exc)
            self.path.replace(self.path.with_suffix(".broken.json"))  # replace: works on Windows when an old copy exists

    def save(self) -> None:
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.data, indent=2), encoding="utf-8")
        tmp.replace(self.path)

    def get(self, section: str, key: str | None = None, default: Any = None) -> Any:
        sec = self.data.get(section, {})
        if key is None:
            return sec
        return sec.get(key, default) if isinstance(sec, dict) else default

    def set(self, section: str, key: str, value: Any) -> None:
        self.data.setdefault(section, {})[key] = value
        self.save()
