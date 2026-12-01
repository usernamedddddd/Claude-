"""Read-only bundled game knowledge (maps and agents) plus user notes on top.

Bundled JSON is versioned (`knowledge_version`, `patch`). User notes live in
SQLite keyed by map/agent id and section, so a knowledge update never removes
them.
"""
from __future__ import annotations

import json
from pathlib import Path

from app.core import paths
from app.database.db import Database, now_iso

ROLES = ("Duelist", "Controller", "Initiator", "Sentinel")
AGENT_SECTIONS = ["Tactical applications", "Map strengths", "Map weaknesses",
                  "Attack strategies", "Defensive strategies", "Agent synergies",
                  "Team compositions", "Beginner tips", "Advanced tips"]


class KnowledgeError(ValueError):
    pass


def _load(path: Path, key: str) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise KnowledgeError(f"cannot read {path.name}: {exc}") from exc
    for field in ("knowledge_version", "patch", key):
        if field not in data:
            raise KnowledgeError(f"{path.name} missing {field!r}")
    return data


AGENT_FIELDS = ("agent_id", "display_name", "role", "abilities", "patch_version_verified",
                "last_verified_date", "source_url")
ABILITY_FIELDS = ("ability_id", "display_name", "slot_type", "description", "tactical_tags",
                  "affects_allies", "affects_enemies", "deployable", "recoverable",
                  "requires_line_of_sight", "can_pass_through_walls", "notes")
TRISTATE = (True, False, "unknown")


def normalise_agents(data: dict) -> None:
    """Check the stored schema, then add the short aliases the app uses in memory."""
    for a in data["agents"]:
        missing = [f for f in AGENT_FIELDS if f not in a]
        if missing:
            raise KnowledgeError(f"agent {a.get('display_name')} missing {missing}")
        a["id"], a["name"] = a["agent_id"], a["display_name"]
        for ab in a["abilities"]:
            missing = [f for f in ABILITY_FIELDS if f not in ab]
            if missing:
                raise KnowledgeError(f"{a['name']}.{ab.get('display_name')} missing {missing}")
            for f in ABILITY_FIELDS[5:11]:
                if ab[f] not in TRISTATE:
                    raise KnowledgeError(f"{a['name']}.{ab['display_name']}: {f} must be true/false/unknown")
            ab["name"], ab["slot"] = ab["display_name"], ab["slot_type"]


def validate_agents(data: dict) -> None:
    seen = set()
    for a in data["agents"]:
        for f in ("id", "name", "role", "abilities"):
            if f not in a:
                raise KnowledgeError(f"agent missing {f}: {a}")
        if a["role"] not in ROLES:
            raise KnowledgeError(f"{a['name']}: bad role {a['role']}")
        if a["id"] in seen:
            raise KnowledgeError(f"duplicate agent id {a['id']}")
        seen.add(a["id"])
        if not any(ab["slot"] == "ultimate" for ab in a["abilities"]):
            raise KnowledgeError(f"{a['name']}: no ultimate")


def validate_maps(data: dict) -> None:
    ids = {m["id"] for m in data["maps"]}
    if len(ids) != len(data["maps"]):
        raise KnowledgeError("duplicate map id")
    missing = set(data.get("competitive_pool", [])) - ids
    if missing:
        raise KnowledgeError(f"competitive pool lists unknown maps: {missing}")
    for m in data["maps"]:
        if not m.get("sites"):
            raise KnowledgeError(f"{m['id']}: no sites")


PLAYBOOK_SECTIONS = [("attack", "Attack"), ("defense", "Defense"), ("retake", "Retake"),
                     ("post_plant", "Post-plant"), ("general", "General")]


def validate_playbooks(maps: dict, agents: dict) -> None:
    names = {a["name"] for a in agents["agents"]}
    for m in maps["maps"]:
        pb = m.get("playbook")
        if not pb:
            continue
        for comp in pb.get("comps", []):
            if len(comp["agents"]) != 5 or len(set(comp["agents"])) != 5:
                raise KnowledgeError(f"{m['id']}: comp must be 5 different agents: {comp['agents']}")
            unknown = set(comp["agents"]) - names
            if unknown:
                raise KnowledgeError(f"{m['id']}: unknown agents in comp: {unknown}")
            if not comp.get("source"):
                raise KnowledgeError(f"{m['id']}: comp without source")
        for key, _ in PLAYBOOK_SECTIONS:
            for item in pb.get(key, []):
                if not item.get("text") or not item.get("source"):
                    raise KnowledgeError(f"{m['id']}: playbook item without text or source")


class Knowledge:
    def __init__(self, db: Database | None = None, data_dir: Path | None = None):
        root = data_dir or paths.data_dir()
        self.db = db
        self.maps_data = _load(root / "maps" / "maps.json", "maps")
        self.agents_data = _load(root / "agents" / "agents.json", "agents")
        validate_maps(self.maps_data)
        normalise_agents(self.agents_data)
        validate_agents(self.agents_data)
        glossary = root / "agents" / "status_effects.json"
        self.status_effects = json.loads(glossary.read_text(encoding="utf-8"))["effects"] \
            if glossary.exists() else []
        validate_playbooks(self.maps_data, self.agents_data)
        self.maps = {m["id"]: m for m in self.maps_data["maps"]}
        self.agents = {a["id"]: a for a in self.agents_data["agents"]}

    @property
    def patch(self) -> str:
        return self.agents_data["patch"]

    # ---- maps -------------------------------------------------------------
    def map_list(self, query: str = "", competitive_only: bool = False) -> list[dict]:
        q = query.strip().lower()
        out = []
        for m in self.maps.values():
            if competitive_only and not m["competitive"]:
                continue
            hay = " ".join([m["name"], m["mechanics"], m.get("setting") or "",
                            " ".join(c["name"] for c in m["callouts"])]).lower()
            if q and q not in hay:
                continue
            out.append(m)
        return sorted(out, key=lambda m: m["name"])

    def competitive_pool(self) -> list[dict]:
        return [self.maps[i] for i in self.maps_data["competitive_pool"]]

    def map_by_name(self, name: str) -> dict | None:
        key = name.strip().lower()
        return self.maps.get(key) or next(
            (m for m in self.maps.values() if m["name"].lower() == key), None)

    # ---- agents -----------------------------------------------------------
    def agent_list(self, query: str = "", role: str | None = None) -> list[dict]:
        q = query.strip().lower()
        out = []
        for a in self.agents.values():
            if role and a["role"] != role:
                continue
            hay = " ".join([a["name"], a["role"], " ".join(a.get("tags", []))] + [
                f"{ab['name']} {ab['description']} {' '.join(ab['tactical_tags'])}"
                for ab in a["abilities"]]).lower()
            if q and q not in hay:
                continue
            out.append(a)
        return sorted(out, key=lambda a: (ROLES.index(a["role"]), a["name"]))

    def agent_by_name(self, name: str) -> dict | None:
        key = name.strip().lower().replace("/", "")
        return self.agents.get(key) or next(
            (a for a in self.agents.values() if a["name"].lower() == name.strip().lower()), None)

    def abilities(self, agent_name: str) -> list[dict]:
        a = self.agent_by_name(agent_name)
        return a["abilities"] if a else []

    # ---- free-text retrieval for the coach --------------------------------
    def search(self, text: str, limit: int = 5) -> list[str]:
        """Return short knowledge snippets mentioning words from `text`."""
        words = {w.strip("?.,!'\"").lower() for w in text.split()}
        words = {w for w in words if len(w) > 2}
        hits: list[tuple[int, str]] = []
        for a in self.agents.values():
            names = {a["name"].lower(), a["id"]}
            ab_hits = [ab for ab in a["abilities"] if ab["name"].lower() in text.lower()]
            score = 3 * bool(names & words) + 2 * len(ab_hits)
            if score:
                kit = "; ".join(f"{ab['key']} {ab['name']}: {ab['description']}"
                                for ab in (ab_hits or a["abilities"]))
                hits.append((score, f"{a['name']} ({a['role']}). {kit}"))
        for m in self.maps.values():
            if m["id"] in words:
                calls = ", ".join(c["name"] for c in m["callouts"][:12]) or "none bundled"
                pool = "in" if m["competitive"] else "not in"
                hits.append((3, f"{m['name']}: sites {'/'.join(m['sites'])}. {m['mechanics']} "
                                f"Currently {pool} the Competitive pool. Callouts: {calls}."))
                pb = m.get("playbook") or {}
                if pb.get("comps"):
                    comps = "; ".join(f"{', '.join(c['agents'])} ({c['label']})" for c in pb["comps"][:3])
                    hits.append((3, f"{m['name']} community comps: {comps}."))
                for key, title in PLAYBOOK_SECTIONS:
                    if pb.get(key) and (key in words or title.lower() in words or key == "general"):
                        tips = " ".join(i["text"] for i in pb[key][:3])
                        hits.append((2, f"{m['name']} {title.lower()}: {tips}"))
        for role in ROLES:
            if role.lower() in words or role.lower() + "s" in words:
                members = ", ".join(a["name"] for a in self.agent_list(role=role))
                hits.append((2, f"{role}s: {self.agents_data['role_guides'][role]} "
                                f"Agents: {members}."))
        hits.sort(key=lambda h: -h[0])
        return [h[1] for h in hits[:limit]]

    # ---- user notes layered on top ----------------------------------------
    def note(self, scope: str, ref: str, section: str) -> str:
        if not self.db:
            return ""
        row = self.db.one("SELECT body FROM knowledge_notes WHERE scope=? AND ref=? AND section=?",
                          [scope, ref, section])
        return row["body"] if row else ""

    def set_note(self, scope: str, ref: str, section: str, body: str) -> None:
        if not self.db:
            raise RuntimeError("no database")
        if body.strip():
            self.db.execute(
                "INSERT INTO knowledge_notes (scope, ref, section, body, updated_at) VALUES (?,?,?,?,?)"
                " ON CONFLICT(scope, ref, section) DO UPDATE SET body=excluded.body,"
                " updated_at=excluded.updated_at", [scope, ref, section, body, now_iso()])
        else:
            self.db.execute("DELETE FROM knowledge_notes WHERE scope=? AND ref=? AND section=?",
                            [scope, ref, section])

    # ---- map annotations --------------------------------------------------
    def annotations(self, map_id: str) -> list[dict]:
        return self.db.query("SELECT * FROM map_annotations WHERE map=? ORDER BY id", [map_id])

    def add_annotation(self, map_id: str, x: float, y: float, label: str, kind: str = "note") -> int:
        if not (0 <= x <= 1 and 0 <= y <= 1):
            raise ValueError("annotation position must be normalised 0..1")
        return self.db.insert("map_annotations", {"map": map_id, "x": x, "y": y, "label": label,
                                                  "kind": kind, "created_at": now_iso()})

    def delete_annotation(self, ann_id: int) -> None:
        self.db.delete("map_annotations", ann_id)
