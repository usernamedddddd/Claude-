"""Strategy Builder storage and export."""
from __future__ import annotations

import json
from pathlib import Path

from app.database.db import Database, now_iso

KINDS = ("execute", "default", "defensive setup", "retake", "post-plant")
SIDES = ("attack", "defense")


def _encode(data: dict) -> dict:
    row = {}
    for k in ("name", "map", "side", "kind", "notes"):
        if k in data:
            row[k] = str(data[k] or "").strip()
    if "side" in row and row["side"] not in SIDES:
        raise ValueError("side must be attack or defense")
    if "kind" in row and row["kind"] not in KINDS:
        raise ValueError(f"kind must be one of {KINDS}")
    if "composition" in data:
        comp = list(data["composition"])
        if len(comp) > 5:
            raise ValueError("a composition has at most five slots")
        picked = [c.get("agent") for c in comp if c.get("agent")]
        if len(picked) != len(set(picked)):
            raise ValueError("an agent can only be picked once")
        row["composition_json"] = json.dumps(comp)
    if "steps" in data:
        row["steps_json"] = json.dumps(list(data["steps"]))
    if "annotations" in data:
        for a in data["annotations"]:
            if not (0 <= a["x"] <= 1 and 0 <= a["y"] <= 1):
                raise ValueError("annotation position must be normalised 0..1")
        row["annotations_json"] = json.dumps(list(data["annotations"]))
    return row


def _decode(row: dict) -> dict:
    row["composition"] = json.loads(row.pop("composition_json"))
    row["steps"] = json.loads(row.pop("steps_json"))
    row["annotations"] = json.loads(row.pop("annotations_json"))
    return row


def role_balance(composition: list[dict], agents: dict) -> dict[str, int]:
    counts = {"Duelist": 0, "Controller": 0, "Initiator": 0, "Sentinel": 0}
    for slot in composition:
        a = agents.get((slot.get("agent") or "").lower().replace("/", ""))
        if a:
            counts[a["role"]] += 1
    return counts


def composition_warnings(composition: list[dict], agents: dict) -> list[str]:
    c = role_balance(composition, agents)
    out = []
    if sum(c.values()) == 5:
        if c["Controller"] == 0:
            out.append("No Controller: the team has no smokes to cut vision.")
        if c["Initiator"] == 0:
            out.append("No Initiator: little information or flash support for entries.")
        if c["Sentinel"] == 0:
            out.append("No Sentinel: flanks and site anchoring are weaker.")
        if c["Duelist"] >= 3:
            out.append("Three or more Duelists: utility for executes may be thin.")
    return out


class StrategyRepo:
    def __init__(self, db: Database):
        self.db = db

    def create(self, data: dict) -> int:
        row = _encode(data)
        if not row.get("name") or not row.get("map"):
            raise ValueError("name and map are required")
        row.setdefault("side", "attack")
        row.setdefault("kind", "execute")
        row["created_at"] = row["updated_at"] = now_iso()
        return self.db.insert("strategies", row)

    def update(self, sid: int, data: dict) -> None:
        row = _encode(data)
        row["updated_at"] = now_iso()
        self.db.update("strategies", sid, row)

    def delete(self, sid: int) -> None:
        self.db.delete("strategies", sid)

    def get(self, sid: int) -> dict | None:
        row = self.db.one("SELECT * FROM strategies WHERE id = ?", [sid])
        return _decode(row) if row else None

    def list(self, map: str = "", text: str = "") -> list[dict]:
        sql, args = "SELECT * FROM strategies WHERE 1=1", []
        if map:
            sql += " AND map = ?"
            args.append(map)
        if text:
            sql += " AND (name LIKE ? OR notes LIKE ?)"
            args += [f"%{text}%"] * 2
        return [_decode(r) for r in self.db.query(sql + " ORDER BY updated_at DESC", args)]

    def export(self, sid: int, dest: Path) -> Path:
        s = self.get(sid)
        if not s:
            raise ValueError("strategy not found")
        if dest.suffix.lower() == ".md":
            dest.write_text(to_markdown(s), encoding="utf-8")
        else:
            dest.write_text(json.dumps({"app": "AIM.AI", "strategy": s}, indent=2), encoding="utf-8")
        return dest

    def import_file(self, src: Path) -> int:
        try:
            payload = json.loads(Path(src).read_text(encoding="utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError(f"{Path(src).name} is not a valid AIM.AI JSON file") from exc
        s = payload.get("strategy") if isinstance(payload, dict) else None
        if not isinstance(s, dict):
            raise ValueError("not an AIM.AI strategy file")
        return self.create({k: s[k] for k in ("name", "map", "side", "kind", "notes",
                                               "composition", "steps", "annotations") if k in s})


def to_markdown(s: dict) -> str:
    lines = [f"# {s['name']}", "", f"**Map:** {s['map']}  ", f"**Side:** {s['side']}  ",
             f"**Type:** {s['kind']}", "", "## Composition"]
    for i, slot in enumerate(s["composition"], 1):
        lines.append(f"{i}. {slot.get('agent') or '—'} — {slot.get('player') or 'unassigned'}"
                     + (f" ({slot['role_note']})" if slot.get("role_note") else ""))
    lines += ["", "## Utility sequence"]
    for i, st in enumerate(s["steps"], 1):
        lines.append(f"{i}. [{st.get('timing', '')}] {st.get('player') or st.get('agent', '')}: "
                     f"{st.get('ability', '')} — {st.get('target', '')}")
    if s["annotations"]:
        lines += ["", "## Annotations"]
        lines += [f"- {a['label']} ({a.get('kind', 'note')})" for a in s["annotations"]]
    if s["notes"]:
        lines += ["", "## Notes", s["notes"]]
    return "\n".join(lines) + "\n"
