"""SQLite persistence (WAL mode). One connection per thread; all access via helpers.

The schema is intentionally plain SQL so it ports to PostgreSQL/Supabase later
(JSON columns become ``jsonb``).
"""
from __future__ import annotations

import json
import sqlite3
import threading
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterable

from .config import DEFAULT_OPS

SCHEMA = """
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS accounts (
  id INTEGER PRIMARY KEY, name TEXT NOT NULL, handle TEXT DEFAULT '',
  niches TEXT DEFAULT '[]', brand TEXT DEFAULT '{}',
  open_id TEXT, access_token_enc TEXT, refresh_token_enc TEXT,
  expires_at REAL, refresh_expires_at REAL, scopes TEXT DEFAULT '',
  creator_info TEXT DEFAULT '{}', created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS characters (
  id INTEGER PRIMARY KEY, account_id INTEGER NOT NULL, name TEXT NOT NULL,
  spec TEXT NOT NULL, created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS trends (
  id INTEGER PRIMARY KEY, source TEXT NOT NULL, title TEXT NOT NULL, url TEXT DEFAULT '',
  score REAL DEFAULT 0, niche TEXT DEFAULT '', fetched_at REAL NOT NULL, raw TEXT DEFAULT '{}',
  UNIQUE(source, title)
);
CREATE TABLE IF NOT EXISTS concepts (
  id INTEGER PRIMARY KEY, account_id INTEGER NOT NULL, trend_id INTEGER,
  title TEXT NOT NULL, format TEXT NOT NULL, niche TEXT DEFAULT '', hook TEXT DEFAULT '',
  angle TEXT DEFAULT '', score REAL DEFAULT 0, breakdown TEXT DEFAULT '{}',
  status TEXT DEFAULT 'proposed', created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS projects (
  id INTEGER PRIMARY KEY, account_id INTEGER NOT NULL, concept_id INTEGER,
  title TEXT NOT NULL, format TEXT NOT NULL, niche TEXT DEFAULT '',
  status TEXT NOT NULL DEFAULT 'queued', stage TEXT NOT NULL DEFAULT 'script',
  progress REAL DEFAULT 0, slot_at REAL,
  script TEXT, storyboard TEXT, timeline TEXT, assets TEXT DEFAULT '[]',
  video_path TEXT, thumb_path TEXT, srt_path TEXT,
  caption TEXT DEFAULT '', hashtags TEXT DEFAULT '[]', qa TEXT DEFAULT '{}',
  content_hash TEXT, error TEXT, approved_at REAL,
  created_at REAL NOT NULL, updated_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS stories (
  id INTEGER PRIMARY KEY, project_id INTEGER NOT NULL, kind TEXT NOT NULL,
  media_path TEXT NOT NULL, media_type TEXT NOT NULL, caption TEXT DEFAULT '',
  notes TEXT DEFAULT '', status TEXT DEFAULT 'ready', scheduled_for REAL, created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS jobs (
  id INTEGER PRIMARY KEY, kind TEXT NOT NULL, project_id INTEGER, payload TEXT DEFAULT '{}',
  status TEXT NOT NULL DEFAULT 'pending', attempts INTEGER DEFAULT 0, max_attempts INTEGER DEFAULT 3,
  run_after REAL NOT NULL, last_error TEXT, locked_at REAL,
  created_at REAL NOT NULL, updated_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS publications (
  id INTEGER PRIMARY KEY, project_id INTEGER NOT NULL, account_id INTEGER NOT NULL,
  scheduled_for REAL NOT NULL, method TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'scheduled',
  privacy_level TEXT DEFAULT '', publish_id TEXT, post_id TEXT, share_url TEXT,
  response TEXT DEFAULT '{}', error TEXT, content_hash TEXT NOT NULL,
  created_at REAL NOT NULL, updated_at REAL NOT NULL,
  UNIQUE(account_id, content_hash)
);
CREATE TABLE IF NOT EXISTS metrics (
  id INTEGER PRIMARY KEY, publication_id INTEGER NOT NULL, video_id TEXT NOT NULL,
  captured_at REAL NOT NULL, views INTEGER, likes INTEGER, comments INTEGER, shares INTEGER,
  saves INTEGER, avg_watch_s REAL, completion_rate REAL, raw TEXT DEFAULT '{}'
);
CREATE TABLE IF NOT EXISTS account_stats (
  id INTEGER PRIMARY KEY, account_id INTEGER NOT NULL, captured_at REAL NOT NULL,
  followers INTEGER, following INTEGER, likes INTEGER, videos INTEGER
);
CREATE TABLE IF NOT EXISTS agent_runs (
  id INTEGER PRIMARY KEY, agent TEXT NOT NULL, project_id INTEGER, status TEXT NOT NULL,
  summary TEXT DEFAULT '', input TEXT DEFAULT '{}', output TEXT DEFAULT '{}', error TEXT,
  started_at REAL NOT NULL, finished_at REAL
);
CREATE TABLE IF NOT EXISTS events (
  id INTEGER PRIMARY KEY, ts REAL NOT NULL, level TEXT NOT NULL, source TEXT NOT NULL,
  message TEXT NOT NULL, project_id INTEGER
);
CREATE TABLE IF NOT EXISTS usage (
  id INTEGER PRIMARY KEY, ts REAL NOT NULL, provider TEXT NOT NULL, kind TEXT NOT NULL,
  units REAL DEFAULT 0, cost_usd REAL DEFAULT 0, detail TEXT DEFAULT '',
  project_id INTEGER, tokens_in INTEGER DEFAULT 0, tokens_out INTEGER DEFAULT 0
);
CREATE TABLE IF NOT EXISTS oauth_states (state TEXT PRIMARY KEY, account_id INTEGER, created_at REAL NOT NULL);
CREATE TABLE IF NOT EXISTS series_casts (series_id TEXT PRIMARY KEY, "cast" TEXT NOT NULL, sets TEXT NOT NULL, created_at REAL NOT NULL);
CREATE INDEX IF NOT EXISTS idx_jobs_due ON jobs(status, run_after);
CREATE INDEX IF NOT EXISTS idx_projects_status ON projects(status);
"""

JSON_COLUMNS = {
    "niches", "brand", "creator_info", "spec", "raw", "breakdown", "script", "storyboard",
    "timeline", "assets", "hashtags", "qa", "payload", "response", "input", "output", "value",
}


def _decode(row: sqlite3.Row | None) -> dict | None:
    if row is None:
        return None
    out = {}
    for k in row.keys():
        v = row[k]
        if k in JSON_COLUMNS and isinstance(v, str):
            try:
                v = json.loads(v)
            except json.JSONDecodeError:
                pass
        out[k] = v
    return out


def _encode(v: Any) -> Any:
    if isinstance(v, (dict, list)):
        return json.dumps(v, default=str)
    if isinstance(v, Path):
        return str(v)
    return v


class DB:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._local = threading.local()
        self._write_lock = threading.RLock()
        with self.tx() as c:
            c.executescript(SCHEMA)
            cols = {r[1] for r in c.execute("PRAGMA table_info(usage)")}
            for col, typ in (("project_id", "INTEGER"), ("tokens_in", "INTEGER DEFAULT 0"), ("tokens_out", "INTEGER DEFAULT 0")):
                if col not in cols:  # migrate databases created before cost tracking
                    c.execute(f"ALTER TABLE usage ADD COLUMN {col} {typ}")
        for k, v in DEFAULT_OPS.items():
            if self.get_setting(k, None) is None:
                self.set_setting(k, v)

    @property
    def conn(self) -> sqlite3.Connection:
        c = getattr(self._local, "conn", None)
        if c is None:
            c = sqlite3.connect(self.path, timeout=30, check_same_thread=False)
            c.row_factory = sqlite3.Row
            c.execute("PRAGMA journal_mode=WAL")
            c.execute("PRAGMA foreign_keys=ON")
            self._local.conn = c
        return c

    @contextmanager
    def tx(self):
        with self._write_lock:
            c = self.conn
            try:
                yield c
                c.commit()
            except Exception:
                c.rollback()
                raise

    # ---- generic helpers -------------------------------------------------
    def insert(self, table: str, **values) -> int:
        cols = ", ".join(values)
        qs = ", ".join("?" for _ in values)
        with self.tx() as c:
            cur = c.execute(f"INSERT INTO {table} ({cols}) VALUES ({qs})", [_encode(v) for v in values.values()])
            return int(cur.lastrowid)

    def update(self, table: str, row_id: int, **values) -> None:
        if not values:
            return
        if table == "projects" or table == "jobs" or table == "publications":
            values.setdefault("updated_at", time.time())
        sets = ", ".join(f"{k} = ?" for k in values)
        with self.tx() as c:
            c.execute(f"UPDATE {table} SET {sets} WHERE id = ?", [*map(_encode, values.values()), row_id])

    def get(self, table: str, row_id: int) -> dict | None:
        return _decode(self.conn.execute(f"SELECT * FROM {table} WHERE id = ?", (row_id,)).fetchone())

    def query(self, sql: str, params: Iterable = ()) -> list[dict]:
        return [_decode(r) for r in self.conn.execute(sql, tuple(params)).fetchall()]

    def one(self, sql: str, params: Iterable = ()) -> dict | None:
        return _decode(self.conn.execute(sql, tuple(params)).fetchone())

    def execute(self, sql: str, params: Iterable = ()) -> int:
        with self.tx() as c:
            return c.execute(sql, tuple(params)).rowcount

    # ---- settings --------------------------------------------------------
    def get_setting(self, key: str, default: Any = None) -> Any:
        row = self.conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
        return json.loads(row["value"]) if row else default

    def set_setting(self, key: str, value: Any) -> None:
        with self.tx() as c:
            c.execute(
                "INSERT INTO settings(key, value) VALUES(?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                (key, json.dumps(value)),
            )

    def all_settings(self) -> dict:
        return {r["key"]: json.loads(r["value"]) for r in self.conn.execute("SELECT * FROM settings")}

    # ---- logging & accounting -------------------------------------------
    def log(self, source: str, message: str, level: str = "info", project_id: int | None = None) -> None:
        self.insert("events", ts=time.time(), level=level, source=source, message=message[:2000], project_id=project_id)

    def record_usage(self, provider: str, kind: str, units: float = 0, cost_usd: float = 0, detail: str = "",
                     project_id: int | None = None, tokens_in: int = 0, tokens_out: int = 0) -> None:
        self.insert("usage", ts=time.time(), provider=provider, kind=kind, units=units, cost_usd=round(cost_usd, 6),
                    detail=detail, project_id=project_id, tokens_in=tokens_in, tokens_out=tokens_out)
