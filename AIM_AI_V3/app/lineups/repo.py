"""Lineup Laboratory storage. Every lineup is created by the user; none are preloaded."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from app.database.db import Database, now_iso

SIDES = ("attack", "defense")
CATEGORIES = ("execute", "retake", "post-plant", "defensive", "info", "other")
ABILITY_TYPES = ("smoke", "flash", "molly", "recon", "damage", "trap", "wall", "other")
TEXT_FIELDS = ("title", "map", "agent", "side", "site", "ability", "ability_type", "category",
               "standing", "crosshair", "throw", "charge", "bounce", "landing",
               "expected_result", "notes", "source")


def _clean(data: dict) -> dict:
    row = {k: str(data.get(k, "") or "").strip() for k in TEXT_FIELDS if k in data}
    if "difficulty" in data:
        d = int(data["difficulty"])
        if not 1 <= d <= 5:
            raise ValueError("difficulty must be 1-5")
        row["difficulty"] = d
    if "side" in row and row["side"] not in SIDES:
        raise ValueError("side must be attack or defense")
    for key in ("images", "videos"):
        if key in data:
            items = [str(x).strip() for x in data[key] if str(x).strip()]
            row[f"{key}_json"] = json.dumps(items)
    if "favorite" in data:
        row["favorite"] = int(bool(data["favorite"]))
    return row


def _decode(row: dict) -> dict:
    row["images"] = json.loads(row.pop("images_json") or "[]")
    row["videos"] = json.loads(row.pop("videos_json") or "[]")
    row["favorite"] = bool(row["favorite"])
    return row


class LineupRepo:
    def __init__(self, db: Database, image_dir: Path | None = None):
        self.db = db
        self.image_dir = image_dir

    def create(self, data: dict) -> int:
        row = _clean(data)
        for req in ("title", "map", "agent"):
            if not row.get(req):
                raise ValueError(f"{req} is required")
        row["created_at"] = row["updated_at"] = now_iso()
        return self.db.insert("lineups", row)

    def update(self, lineup_id: int, data: dict) -> None:
        row = _clean(data)
        for req in ("title", "map", "agent"):
            if req in row and not row[req]:
                raise ValueError(f"{req} is required")
        row["updated_at"] = now_iso()
        self.db.update("lineups", lineup_id, row)

    def delete(self, lineup_id: int) -> None:
        self.db.delete("lineups", lineup_id)

    def get(self, lineup_id: int) -> dict | None:
        row = self.db.one("SELECT * FROM lineups WHERE id = ?", [lineup_id])
        return _decode(row) if row else None

    def set_favorite(self, lineup_id: int, fav: bool) -> None:
        self.db.update("lineups", lineup_id, {"favorite": int(fav)})

    def mark_practiced(self, lineup_id: int) -> None:
        self.db.execute("UPDATE lineups SET practiced_count = practiced_count + 1 WHERE id = ?",
                        [lineup_id])

    def search(self, text: str = "", map: str = "", agent: str = "", side: str = "",
               site: str = "", ability_type: str = "", category: str = "",
               difficulty: int | None = None, favorites_only: bool = False) -> list[dict]:
        sql, args = "SELECT * FROM lineups WHERE 1=1", []
        for col, val in (("map", map), ("agent", agent), ("side", side), ("site", site),
                         ("ability_type", ability_type), ("category", category)):
            if val:
                sql += f" AND lower({col}) = lower(?)"
                args.append(val)
        if difficulty:
            sql += " AND difficulty = ?"
            args.append(int(difficulty))
        if favorites_only:
            sql += " AND favorite = 1"
        if text.strip():
            like = f"%{text.strip()}%"
            sql += (" AND (title LIKE ? OR ability LIKE ? OR notes LIKE ? OR standing LIKE ?"
                    " OR landing LIKE ? OR expected_result LIKE ? OR site LIKE ?)")
            args += [like] * 7
        sql += " ORDER BY favorite DESC, updated_at DESC"
        return [_decode(r) for r in self.db.query(sql, args)]

    def attach_image(self, src: str) -> str:
        """Copy a user image into the user data folder; return the stored path."""
        if not self.image_dir:
            return src
        src_p = Path(src)
        if not src_p.is_file():
            raise ValueError("image not found")
        if src_p.suffix.lower() not in (".png", ".jpg", ".jpeg", ".bmp", ".webp", ".gif"):
            raise ValueError("unsupported image type")
        self.image_dir.mkdir(parents=True, exist_ok=True)
        dest = self.image_dir / f"{now_iso().replace(':', '')}_{src_p.name}"
        shutil.copy2(src_p, dest)
        return str(dest)
