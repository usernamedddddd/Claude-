"""SQLite storage for all user-generated data, with versioned migrations.

Bundled game knowledge is never stored here, so knowledge updates cannot
touch personal records.
"""
from __future__ import annotations

import json
import sqlite3
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable

MIGRATIONS: list[str] = [
    # v1: initial V3 schema
    """
    CREATE TABLE training_sessions (
        id INTEGER PRIMARY KEY,
        exercise TEXT NOT NULL,
        difficulty INTEGER NOT NULL,
        started_at TEXT NOT NULL,
        duration_s REAL NOT NULL,
        shots INTEGER NOT NULL,
        hits INTEGER NOT NULL,
        accuracy REAL NOT NULL,
        avg_reaction_ms REAL,
        score REAL NOT NULL,
        overshoot_pct REAL,
        undershoot_pct REAL,
        consistency REAL,
        tracking_pct REAL,
        settings_json TEXT NOT NULL DEFAULT '{}'
    );
    CREATE INDEX idx_sessions_started ON training_sessions(started_at);
    CREATE TABLE shot_events (
        id INTEGER PRIMARY KEY,
        session_id INTEGER NOT NULL REFERENCES training_sessions(id) ON DELETE CASCADE,
        t_ms REAL NOT NULL,
        dx REAL NOT NULL,
        dy REAL NOT NULL,
        x REAL NOT NULL,
        y REAL NOT NULL,
        hit INTEGER NOT NULL,
        reaction_ms REAL,
        miss_kind TEXT
    );
    CREATE INDEX idx_shots_session ON shot_events(session_id);
    CREATE TABLE lineups (
        id INTEGER PRIMARY KEY,
        title TEXT NOT NULL,
        map TEXT NOT NULL,
        agent TEXT NOT NULL,
        side TEXT NOT NULL DEFAULT 'attack',
        site TEXT NOT NULL DEFAULT '',
        ability TEXT NOT NULL DEFAULT '',
        ability_type TEXT NOT NULL DEFAULT '',
        category TEXT NOT NULL DEFAULT '',
        difficulty INTEGER NOT NULL DEFAULT 3,
        standing TEXT NOT NULL DEFAULT '',
        crosshair TEXT NOT NULL DEFAULT '',
        throw TEXT NOT NULL DEFAULT '',
        charge TEXT NOT NULL DEFAULT '',
        bounce TEXT NOT NULL DEFAULT '',
        landing TEXT NOT NULL DEFAULT '',
        expected_result TEXT NOT NULL DEFAULT '',
        images_json TEXT NOT NULL DEFAULT '[]',
        videos_json TEXT NOT NULL DEFAULT '[]',
        notes TEXT NOT NULL DEFAULT '',
        source TEXT NOT NULL DEFAULT '',
        favorite INTEGER NOT NULL DEFAULT 0,
        practiced_count INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    );
    CREATE TABLE strategies (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        map TEXT NOT NULL,
        side TEXT NOT NULL,
        kind TEXT NOT NULL,
        composition_json TEXT NOT NULL DEFAULT '[]',
        steps_json TEXT NOT NULL DEFAULT '[]',
        annotations_json TEXT NOT NULL DEFAULT '[]',
        notes TEXT NOT NULL DEFAULT '',
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    );
    CREATE TABLE playbook_entries (
        id INTEGER PRIMARY KEY,
        category TEXT NOT NULL,
        title TEXT NOT NULL,
        body TEXT NOT NULL DEFAULT '',
        map TEXT NOT NULL DEFAULT '',
        agent TEXT NOT NULL DEFAULT '',
        tags TEXT NOT NULL DEFAULT '',
        favorite INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    );
    CREATE TABLE knowledge_notes (
        scope TEXT NOT NULL,
        ref TEXT NOT NULL,
        section TEXT NOT NULL,
        body TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        PRIMARY KEY (scope, ref, section)
    );
    CREATE TABLE map_annotations (
        id INTEGER PRIMARY KEY,
        map TEXT NOT NULL,
        x REAL NOT NULL,
        y REAL NOT NULL,
        label TEXT NOT NULL,
        kind TEXT NOT NULL DEFAULT 'note',
        created_at TEXT NOT NULL
    );
    CREATE TABLE custom_scenarios (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL UNIQUE,
        spec_json TEXT NOT NULL,
        created_at TEXT NOT NULL
    );
    CREATE TABLE xp_events (
        id INTEGER PRIMARY KEY,
        at TEXT NOT NULL,
        source TEXT NOT NULL,
        amount INTEGER NOT NULL,
        note TEXT NOT NULL DEFAULT ''
    );
    CREATE TABLE missions (
        date TEXT NOT NULL,
        key TEXT NOT NULL,
        title TEXT NOT NULL,
        kind TEXT NOT NULL,
        target REAL NOT NULL,
        progress REAL NOT NULL DEFAULT 0,
        xp INTEGER NOT NULL,
        params_json TEXT NOT NULL DEFAULT '{}',
        completed_at TEXT,
        PRIMARY KEY (date, key)
    );
    CREATE TABLE achievements (
        key TEXT PRIMARY KEY,
        unlocked_at TEXT NOT NULL
    );
    CREATE TABLE quiz_results (
        id INTEGER PRIMARY KEY,
        at TEXT NOT NULL,
        kind TEXT NOT NULL,
        correct INTEGER NOT NULL,
        total INTEGER NOT NULL
    );
    CREATE TABLE coach_messages (
        id INTEGER PRIMARY KEY,
        at TEXT NOT NULL,
        role TEXT NOT NULL,
        content TEXT NOT NULL
    );
    """,
    # v2: user-recorded ability sound clips for the sound-recognition drill
    """
    CREATE TABLE sound_clips (
        id INTEGER PRIMARY KEY,
        agent TEXT NOT NULL,
        ability TEXT NOT NULL,
        path TEXT NOT NULL,
        note TEXT NOT NULL DEFAULT '',
        created_at TEXT NOT NULL
    );
    """,
]

# Tables included in export/import, in dependency order.
USER_TABLES = (
    "training_sessions", "shot_events", "lineups", "strategies", "playbook_entries",
    "knowledge_notes", "map_annotations", "custom_scenarios", "xp_events", "missions",
    "achievements", "quiz_results", "coach_messages", "sound_clips",
)


def now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


class Database:
    def __init__(self, path: Path | str):
        self.path = Path(path)
        self.recovered_from: Path | None = None
        try:
            self._open()
        except sqlite3.DatabaseError as exc:
            # "Can't open" (missing folder, permissions, locked) is not corruption: report it.
            if isinstance(exc, sqlite3.OperationalError) or not self.path.is_file():
                raise
            # Unreadable file: keep it for the user (never delete), start a fresh database.
            if getattr(self, "conn", None) is not None:
                self.conn.close()
            stamp = time.strftime("%Y%m%d-%H%M%S")
            self.recovered_from = self.path.with_name(f"{self.path.stem}.corrupt-{stamp}{self.path.suffix}")
            self.path.rename(self.recovered_from)
            for side in ("-wal", "-shm"):
                extra = Path(str(self.path) + side)
                if extra.exists():
                    extra.rename(Path(str(self.recovered_from) + side))
            self._open()

    def _open(self) -> None:
        self.conn = sqlite3.connect(str(self.path), check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.execute("PRAGMA journal_mode = WAL")
        self.migrate()

    # ---- schema -----------------------------------------------------------
    @property
    def version(self) -> int:
        return self.conn.execute("PRAGMA user_version").fetchone()[0]

    def migrate(self) -> None:
        current = self.version
        if current > len(MIGRATIONS):
            raise RuntimeError(
                f"database version {current} is newer than this app ({len(MIGRATIONS)})")
        if current < len(MIGRATIONS) and current > 0:
            self.backup(tag=f"pre-migration-v{current}")
        for i in range(current, len(MIGRATIONS)):
            with self.conn:
                self.conn.executescript(MIGRATIONS[i])
                self.conn.execute(f"PRAGMA user_version = {i + 1}")

    # ---- generic helpers --------------------------------------------------
    def query(self, sql: str, params: Iterable[Any] = ()) -> list[dict]:
        return [dict(r) for r in self.conn.execute(sql, tuple(params)).fetchall()]

    def one(self, sql: str, params: Iterable[Any] = ()) -> dict | None:
        row = self.conn.execute(sql, tuple(params)).fetchone()
        return dict(row) if row else None

    def execute(self, sql: str, params: Iterable[Any] = ()) -> int:
        with self.conn:
            cur = self.conn.execute(sql, tuple(params))
        return cur.lastrowid

    def insert(self, table: str, row: dict) -> int:
        self._check_table(table)
        cols = ", ".join(row)
        marks = ", ".join("?" for _ in row)
        return self.execute(f"INSERT INTO {table} ({cols}) VALUES ({marks})", row.values())

    def update(self, table: str, row_id: int, fields: dict) -> None:
        self._check_table(table)
        sets = ", ".join(f"{k} = ?" for k in fields)
        self.execute(f"UPDATE {table} SET {sets} WHERE id = ?", [*fields.values(), row_id])

    def delete(self, table: str, row_id: int) -> None:
        self._check_table(table)
        self.execute(f"DELETE FROM {table} WHERE id = ?", [row_id])

    @staticmethod
    def _check_table(table: str) -> None:
        if table not in USER_TABLES:
            raise ValueError(f"unknown table {table!r}")

    # ---- backup / export --------------------------------------------------
    def backup(self, dest: Path | None = None, tag: str = "manual") -> Path:
        if dest is None:
            stamp = time.strftime("%Y%m%d-%H%M%S")
            dest = self.path.parent / "backups" / f"aimai-{tag}-{stamp}.sqlite3"
        dest.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(str(dest)) as out:
            self.conn.backup(out)
        return dest

    def export_json(self, dest: Path) -> Path:
        payload = {"app": "AIM.AI", "schema_version": self.version, "exported_at": now_iso(),
                   "tables": {t: self.query(f"SELECT * FROM {t}") for t in USER_TABLES}}
        dest.write_text(json.dumps(payload, indent=1), encoding="utf-8")
        return dest

    def import_json(self, src: Path, replace: bool = False) -> dict[str, int]:
        """Import an export file. Validates structure; backs up first."""
        try:
            payload = json.loads(Path(src).read_text(encoding="utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError(f"{Path(src).name} is not a valid AIM.AI JSON file") from exc
        if not isinstance(payload, dict) or payload.get("app") != "AIM.AI":
            raise ValueError("not an AIM.AI export file")
        if int(payload.get("schema_version", 0)) > self.version:
            raise ValueError("export was made by a newer AIM.AI version")
        tables = payload.get("tables")
        if not isinstance(tables, dict):
            raise ValueError("export has no tables")
        self.backup(tag="pre-import")
        counts: dict[str, int] = {}
        session_ids: dict[Any, int] = {}  # old -> new training_sessions id on merge
        with self.conn:
            if replace:
                for table in reversed(USER_TABLES):
                    self.conn.execute(f"DELETE FROM {table}")
            for table in USER_TABLES:
                rows = tables.get(table) or []
                cols = {r[1] for r in self.conn.execute(f"PRAGMA table_info({table})")}
                n = 0
                for row in rows:
                    if not isinstance(row, dict):
                        continue
                    row = {k: v for k, v in row.items() if k in cols}
                    old_id = row.get("id")
                    if not replace:
                        row.pop("id", None)  # merge: let SQLite assign new ids
                        if table == "shot_events":
                            if row.get("session_id") not in session_ids:
                                continue
                            row["session_id"] = session_ids[row["session_id"]]
                    if not row:
                        continue
                    keys = ", ".join(row)
                    marks = ", ".join("?" for _ in row)
                    cur = self.conn.execute(
                        f"INSERT OR IGNORE INTO {table} ({keys}) VALUES ({marks})",
                        tuple(row.values()))
                    if table == "training_sessions" and not replace:
                        session_ids[old_id] = cur.lastrowid
                    n += cur.rowcount
                counts[table] = n
        return counts

    def close(self) -> None:
        self.conn.close()
