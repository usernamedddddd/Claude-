"""Library of ability sound clips the user recorded themselves, plus a recognition quiz.

AIM.AI ships no game audio. Users import their own short clips (e.g. recorded from
their own gameplay videos) and tag each with the agent and ability it belongs to.
"""
from __future__ import annotations

import random
import shutil
import time
from pathlib import Path

from app.database.db import Database, now_iso

AUDIO_TYPES = (".wav", ".mp3", ".ogg", ".m4a", ".flac")
MAX_BYTES = 20 * 1024 * 1024


class SoundLibrary:
    def __init__(self, db: Database, folder: Path):
        self.db = db
        self.folder = folder

    def add(self, src: str, agent: str, ability: str, note: str = "") -> int:
        p = Path(src)
        if not p.is_file():
            raise ValueError("audio file not found")
        if p.suffix.lower() not in AUDIO_TYPES:
            raise ValueError(f"unsupported audio type (use {', '.join(AUDIO_TYPES)})")
        if p.stat().st_size > MAX_BYTES:
            raise ValueError("clip is larger than 20 MB; trim it to a few seconds")
        if not agent or not ability:
            raise ValueError("pick the agent and ability this clip belongs to")
        self.folder.mkdir(parents=True, exist_ok=True)
        dest = self.folder / f"{time.strftime('%Y%m%d-%H%M%S')}_{p.name}"
        shutil.copy2(p, dest)
        return self.db.insert("sound_clips", {"agent": agent, "ability": ability, "path": str(dest),
                                              "note": note, "created_at": now_iso()})

    def clips(self) -> list[dict]:
        return self.db.query("SELECT * FROM sound_clips ORDER BY agent, ability, id")

    def delete(self, clip_id: int) -> None:
        row = self.db.one("SELECT path FROM sound_clips WHERE id = ?", [clip_id])
        self.db.delete("sound_clips", clip_id)
        if row:
            Path(row["path"]).unlink(missing_ok=True)

    def question(self, knowledge, rng: random.Random | None = None) -> dict | None:
        """Pick a clip; choices are its ability plus three others from the roster."""
        rng = rng or random.Random()
        usable = [c for c in self.clips() if Path(c["path"]).is_file()]
        if not usable:
            return None
        clip = rng.choice(usable)
        answer = f"{clip['agent']} – {clip['ability']}"
        pool = [f"{a['name']} – {ab['name']}" for a in knowledge.agents.values()
                for ab in a["abilities"] if ab["slot"] != "passive"]
        own = list({f"{c['agent']} – {c['ability']}" for c in usable} - {answer})
        others = rng.sample(own, min(len(own), 2))
        others += rng.sample([x for x in pool if x != answer and x not in others], 3 - len(others))
        choices = [answer] + others
        rng.shuffle(choices)
        return {"clip": clip, "choices": choices, "answer": answer}
