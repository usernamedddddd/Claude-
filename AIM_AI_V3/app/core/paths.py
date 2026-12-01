"""Filesystem locations.

Bundled (read-only) knowledge lives next to the code (or inside the PyInstaller
bundle). User data lives in a separate, writable folder so that updating the
bundled game knowledge can never overwrite personal lineups or notes.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path


def bundle_root() -> Path:
    """Root that holds the bundled `data/` and `assets/` folders."""
    frozen = getattr(sys, "_MEIPASS", None)
    if frozen:
        return Path(frozen)
    return Path(__file__).resolve().parents[2]


def data_dir() -> Path:
    return bundle_root() / "data"


def assets_dir() -> Path:
    return bundle_root() / "assets"


def user_dir() -> Path:
    """Writable per-user folder. Override with the AIMAI_HOME env var."""
    override = os.environ.get("AIMAI_HOME")
    if override:
        base = Path(override)
    elif sys.platform == "win32":
        base = Path(os.environ.get("APPDATA", Path.home())) / "AIM_AI_V3"
    else:
        base = Path.home() / ".aim_ai_v3"
    for sub in ("", "backups", "playbook", "training_history", "custom_lineups", "exports", "logs"):
        (base / sub).mkdir(parents=True, exist_ok=True)
    return base


def db_path() -> Path:
    return user_dir() / "aimai.sqlite3"


def config_path() -> Path:
    return user_dir() / "settings.json"
