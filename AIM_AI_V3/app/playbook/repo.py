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
                data = json.loads(r["spec_json"])
                if data.get("engine") == "3d":
                    continue  # 3D scenarios are listed by scenarios3d()
                out.append(ExerciseSpec.from_dict(data))
            except (ValueError, TypeError):
                continue  # skip corrupted rows instead of breaking the Aim Lab
        return out

    # ---- custom 3D scenarios -------------------------------------------------
    def save_scenario3d(self, sc) -> None:
        from app.aim_engine.world import validate3d
        validate3d(sc)
        data = dict(sc.to_dict(), engine="3d")
        self.db.execute(
            "INSERT INTO custom_scenarios (name, spec_json, created_at) VALUES (?,?,?)"
            " ON CONFLICT(name) DO UPDATE SET spec_json = excluded.spec_json",
            [sc.name, json.dumps(data), now_iso()])

    def scenarios3d(self) -> list:
        from app.aim_engine.world import scenario_from_dict
        out = []
        for r in self.db.query("SELECT * FROM custom_scenarios ORDER BY name"):
            try:
                data = json.loads(r["spec_json"])
                if data.get("engine") == "3d":
                    out.append(scenario_from_dict(data))
            except (ValueError, TypeError):
                continue  # skip corrupted rows instead of breaking the Aim Lab
        return out

    @staticmethod
    def export_scenario3d(sc, dest) -> None:
        from pathlib import Path
        Path(dest).write_text(json.dumps({"app": "AIM.AI", "type": "scenario3d",
                                          "scenario": sc.to_dict()}, indent=2), encoding="utf-8")

    @staticmethod
    def read_scenario3d(src):
        """Parse a shared scenario file (validated; never executed)."""
        from pathlib import Path

        from app.aim_engine.world import scenario_from_dict
        try:
            payload = json.loads(Path(src).read_text(encoding="utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError, OSError) as exc:
            raise ValueError("not a valid AIM.AI scenario file") from exc
        if not isinstance(payload, dict) or payload.get("type") != "scenario3d":
            raise ValueError("not an AIM.AI 3D scenario file")
        return scenario_from_dict(payload.get("scenario"))

    def delete_scenario(self, name: str) -> None:
        self.db.execute("DELETE FROM custom_scenarios WHERE name = ?", [name])
