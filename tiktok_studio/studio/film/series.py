"""Series cast lock: every part of a series uses part 1's characters and sets unchanged."""
from __future__ import annotations

import json
import time

from .models import FilmScript


def lock_series(db, script: FilmScript) -> FilmScript:
    if not script.series_id:
        return script
    sid = script.series_id
    row = db.one('SELECT "cast", sets FROM series_casts WHERE series_id=?', (sid,))
    if script.part == 1:  # part 1 defines the lock; a re-run after a fix replaces it
        db.execute('INSERT OR REPLACE INTO series_casts (series_id, "cast", sets, created_at) VALUES (?,?,?,?)',
                   (sid, json.dumps([c.model_dump() for c in script.cast]),
                    json.dumps([s.model_dump() for s in script.sets]), time.time()))
        return script
    if row is None:
        raise ValueError(f"series {sid}: part 1 not stored yet")
    stored_cast = {c["name"]: c for c in json.loads(row["cast"])}
    for c in script.cast:
        if c.name in stored_cast and c.model_dump() != stored_cast[c.name]:
            raise ValueError(f"series {sid}: cast changed: {c.name}")
    have = {s.id: s.model_dump() for s in script.sets}
    for s in json.loads(row["sets"]):
        if s["id"] not in have:
            raise ValueError(f"series {sid}: set missing: {s['id']}")
        if have[s["id"]] != s:
            raise ValueError(f"series {sid}: set changed: {s['id']}")
    return script
