"""Personal Playbook: free-form entries grouped by category."""
from __future__ import annotations

import json

from app.aim_engine.exercises import ExerciseSpec
from app.database.db import Database, now_iso

CATEGORIES = {
    "agent_setup": "Agent setups",
    "map_note": "Map notes",
    "round_review": "Round reviews",
    "mistake": "Mistakes",
    "success": "Successful strategies",
    "lesson": "Practice lessons",
    "routine": "Training routines",
}


class PlaybookRepo:
    def __init__(self, db: Database):
        self.db = db

    def create(self, category: str, title: str, body: str = "", map: str = "",
               agent: str = "", tags: str = "") -> int:
        if category not in CATEGORIES:
            raise ValueError(f"unknown category {category}")
        if not title.strip():
            raise ValueError("title is required")
        ts = now_iso()
        return self.db.insert("playbook_entries", {
            "category": category, "title": title.strip(), "body": body, "map": map,
            "agent": agent, "tags": tags, "created_at": ts, "updated_at": ts})

    def update(self, eid: int, **fields) -> None:
        allowed = {k: v for k, v in fields.items()
                   if k in ("category", "title", "body", "map", "agent", "tags", "favorite")}
        if "category" in allowed and allowed["category"] not in CATEGORIES:
            raise ValueError("unknown category")
        if "title" in allowed and not str(allowed["title"]).strip():
            raise ValueError("title is required")
        allowed["updated_at"] = now_iso()
        self.db.update("playbook_entries", eid, allowed)

    def delete(self, eid: int) -> None:
        self.db.delete("playbook_entries", eid)

    def list(self, category: str = "", text: str = "") -> list[dict]:
        sql, args = "SELECT * FROM playbook_entries WHERE 1=1", []
        if category:
            sql += " AND category = ?"
            args.append(category)
        if text:
            sql += " AND (title LIKE ? OR body LIKE ? OR tags LIKE ? OR map LIKE ? OR agent LIKE ?)"
            args += [f"%{text}%"] * 5
        return self.db.query(sql + " ORDER BY favorite DESC, updated_at DESC", args)

    # ---- custom aim scenarios ---------------------------------------------
    def save_scenario(self, spec: ExerciseSpec) -> int:
        ExerciseSpec.from_dict(spec.to_dict())  # validates
        return self.db.execute(
            "INSERT INTO custom_scenarios (name, spec_json, created_at) VALUES (?,?,?)"
            " ON CONFLICT(name) DO UPDATE SET spec_json = excluded.spec_json",
            [spec.name, json.dumps(spec.to_dict()), now_iso()])

    def scenarios(self) -> list[ExerciseSpec]:
        out = []
        for r in self.db.query("SELECT * FROM custom_scenarios ORDER BY name"):
            try:
                out.append(ExerciseSpec.from_dict(json.loads(r["spec_json"])))
            except (ValueError, TypeError):
                continue  # skip corrupted rows instead of breaking the Aim Lab
        return out

    def delete_scenario(self, name: str) -> None:
        self.db.execute("DELETE FROM custom_scenarios WHERE name = ?", [name])
