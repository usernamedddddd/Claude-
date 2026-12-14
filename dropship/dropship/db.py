"""SQLite storage. One connection per call site; WAL mode for concurrent readers.

shortcut: SQLite, single node. Move to PostgreSQL when you run more than one
app process or need >~50 writes/s; the SQL here is plain and ports with minor edits.
"""
from __future__ import annotations

import json
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from . import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY,
  email TEXT UNIQUE NOT NULL,
  password_hash TEXT NOT NULL,
  role TEXT NOT NULL CHECK (role IN ('owner','operator','viewer')),
  created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS sessions (
  token_hash TEXT PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  expires_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS credentials (
  name TEXT PRIMARY KEY,
  ciphertext BLOB NOT NULL,
  updated_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS settings_kv (
  key TEXT PRIMARY KEY,
  value TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS audit_log (
  id INTEGER PRIMARY KEY,
  at REAL NOT NULL,
  actor TEXT NOT NULL,
  action TEXT NOT NULL,
  target TEXT,
  detail TEXT
);
CREATE TABLE IF NOT EXISTS suppliers (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  platform TEXT NOT NULL,
  rating REAL NOT NULL DEFAULT 0.7,
  notes TEXT,
  created_at REAL NOT NULL,
  UNIQUE(platform, name)
);
CREATE TABLE IF NOT EXISTS products (
  id INTEGER PRIMARY KEY,
  supplier_id INTEGER NOT NULL REFERENCES suppliers(id),
  external_id TEXT NOT NULL,
  variant_id TEXT,
  title TEXT NOT NULL,
  category TEXT NOT NULL DEFAULT 'general',
  image_url TEXT,
  cost_cents INTEGER NOT NULL,
  shipping_cents INTEGER NOT NULL DEFAULT 0,
  shipping_days INTEGER NOT NULL DEFAULT 12,
  stock INTEGER,
  demand_signal REAL,
  competitor_count INTEGER,
  competitor_price_cents INTEGER,
  weight_g INTEGER,
  description TEXT,
  score REAL,
  score_detail TEXT,
  flags TEXT,
  status TEXT NOT NULL DEFAULT 'candidate' CHECK (status IN ('candidate','approved','rejected','retired')),
  updated_at REAL NOT NULL,
  UNIQUE(supplier_id, external_id, variant_id)
);
CREATE TABLE IF NOT EXISTS product_snapshots (
  id INTEGER PRIMARY KEY,
  product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
  at REAL NOT NULL,
  cost_cents INTEGER NOT NULL,
  stock INTEGER,
  demand_signal REAL,
  competitor_count INTEGER
);
CREATE TABLE IF NOT EXISTS stores (
  id INTEGER PRIMARY KEY,
  slug TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  niche TEXT NOT NULL,
  tagline TEXT,
  palette TEXT,
  seo_title TEXT,
  seo_description TEXT,
  currency TEXT NOT NULL DEFAULT 'usd',
  support_email TEXT,
  status TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft','live','paused')),
  platform TEXT NOT NULL DEFAULT 'own' CHECK (platform IN ('own','shopify')),
  created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS listings (
  id INTEGER PRIMARY KEY,
  store_id INTEGER NOT NULL REFERENCES stores(id) ON DELETE CASCADE,
  product_id INTEGER NOT NULL REFERENCES products(id),
  slug TEXT NOT NULL,
  title TEXT NOT NULL,
  description TEXT NOT NULL,
  bullets TEXT,
  seo_title TEXT,
  seo_description TEXT,
  collection TEXT NOT NULL DEFAULT 'All',
  price_cents INTEGER NOT NULL,
  compare_at_cents INTEGER,
  status TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft','published','hidden')),
  shopify_product_id TEXT,
  shopify_variant_id TEXT,
  updated_at REAL NOT NULL,
  UNIQUE(store_id, slug),
  UNIQUE(store_id, product_id)
);
CREATE TABLE IF NOT EXISTS customers (
  id INTEGER PRIMARY KEY,
  email TEXT UNIQUE NOT NULL,
  name TEXT,
  created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS orders (
  id INTEGER PRIMARY KEY,
  number TEXT UNIQUE NOT NULL,
  store_id INTEGER NOT NULL REFERENCES stores(id),
  customer_id INTEGER NOT NULL REFERENCES customers(id),
  idempotency_key TEXT UNIQUE,
  status TEXT NOT NULL,
  subtotal_cents INTEGER NOT NULL,
  shipping_cents INTEGER NOT NULL DEFAULT 0,
  total_cents INTEGER NOT NULL,
  cogs_cents INTEGER,
  fee_cents INTEGER,
  refunded_cents INTEGER NOT NULL DEFAULT 0,
  ship_name TEXT, ship_line1 TEXT, ship_line2 TEXT, ship_city TEXT,
  ship_region TEXT, ship_postal TEXT, ship_country TEXT, ship_phone TEXT,
  payment_provider TEXT,
  payment_ref TEXT,
  fraud_score INTEGER NOT NULL DEFAULT 0,
  fraud_reasons TEXT,
  utm_campaign TEXT,
  client_ip TEXT,
  supplier_order_ref TEXT,
  tracking_number TEXT,
  carrier TEXT,
  failure_reason TEXT,
  tax_cents INTEGER NOT NULL DEFAULT 0,
  shopify_fulfillment_id TEXT,
  created_at REAL NOT NULL,
  paid_at REAL,
  submitted_at REAL,
  shipped_at REAL,
  delivered_at REAL,
  updated_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS order_items (
  id INTEGER PRIMARY KEY,
  order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
  listing_id INTEGER NOT NULL REFERENCES listings(id),
  product_id INTEGER NOT NULL REFERENCES products(id),
  title TEXT NOT NULL,
  quantity INTEGER NOT NULL CHECK (quantity > 0),
  unit_price_cents INTEGER NOT NULL,
  unit_cost_cents INTEGER NOT NULL,
  unit_shipping_cents INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS order_events (
  id INTEGER PRIMARY KEY,
  order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
  at REAL NOT NULL,
  status TEXT NOT NULL,
  note TEXT
);
CREATE TABLE IF NOT EXISTS approvals (
  id INTEGER PRIMARY KEY,
  kind TEXT NOT NULL CHECK (kind IN ('supplier_purchase','refund','ad_budget','price_change')),
  ref_type TEXT NOT NULL,
  ref_id INTEGER NOT NULL,
  amount_cents INTEGER NOT NULL DEFAULT 0,
  summary TEXT NOT NULL,
  payload TEXT,
  requested_by TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','approved','rejected','executed','failed')),
  decided_by TEXT,
  decided_at REAL,
  result TEXT,
  created_at REAL NOT NULL
);
CREATE UNIQUE INDEX IF NOT EXISTS approvals_one_pending
  ON approvals(kind, ref_type, ref_id) WHERE status = 'pending';
CREATE TABLE IF NOT EXISTS campaigns (
  id INTEGER PRIMARY KEY,
  store_id INTEGER NOT NULL REFERENCES stores(id),
  listing_id INTEGER REFERENCES listings(id),
  name TEXT NOT NULL,
  channel TEXT NOT NULL,
  utm TEXT UNIQUE NOT NULL,
  daily_budget_cents INTEGER NOT NULL DEFAULT 0,
  status TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft','pending_approval','approved','running','paused','ended')),
  created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS creatives (
  id INTEGER PRIMARY KEY,
  campaign_id INTEGER REFERENCES campaigns(id) ON DELETE CASCADE,
  listing_id INTEGER REFERENCES listings(id),
  kind TEXT NOT NULL,
  content TEXT NOT NULL,
  source TEXT NOT NULL,
  created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS ad_spend (
  id INTEGER PRIMARY KEY,
  campaign_id INTEGER NOT NULL REFERENCES campaigns(id),
  day TEXT NOT NULL,
  spend_cents INTEGER NOT NULL,
  impressions INTEGER NOT NULL DEFAULT 0,
  clicks INTEGER NOT NULL DEFAULT 0,
  UNIQUE(campaign_id, day)
);
CREATE TABLE IF NOT EXISTS expenses (
  id INTEGER PRIMARY KEY,
  day TEXT NOT NULL,
  category TEXT NOT NULL,
  amount_cents INTEGER NOT NULL,
  note TEXT
);
CREATE TABLE IF NOT EXISTS page_views (
  store_id INTEGER NOT NULL REFERENCES stores(id),
  day TEXT NOT NULL,
  views INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (store_id, day)
);
CREATE TABLE IF NOT EXISTS tickets (
  id INTEGER PRIMARY KEY,
  store_id INTEGER REFERENCES stores(id),
  order_id INTEGER REFERENCES orders(id),
  email TEXT NOT NULL,
  subject TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open','answered','closed')),
  created_at REAL NOT NULL,
  updated_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS ticket_messages (
  id INTEGER PRIMARY KEY,
  ticket_id INTEGER NOT NULL REFERENCES tickets(id) ON DELETE CASCADE,
  at REAL NOT NULL,
  author TEXT NOT NULL,
  body TEXT NOT NULL,
  is_draft INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS notifications (
  id INTEGER PRIMARY KEY,
  at REAL NOT NULL,
  level TEXT NOT NULL CHECK (level IN ('info','warning','error')),
  source TEXT NOT NULL,
  message TEXT NOT NULL,
  read INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS agent_runs (
  id INTEGER PRIMARY KEY,
  agent TEXT NOT NULL,
  started_at REAL NOT NULL,
  finished_at REAL,
  status TEXT NOT NULL,
  summary TEXT,
  detail TEXT
);
CREATE TABLE IF NOT EXISTS outbox (
  id INTEGER PRIMARY KEY,
  at REAL NOT NULL,
  to_email TEXT NOT NULL,
  subject TEXT NOT NULL,
  body TEXT NOT NULL,
  sent_at REAL
);
CREATE INDEX IF NOT EXISTS orders_status ON orders(status);
CREATE INDEX IF NOT EXISTS orders_created ON orders(created_at);
CREATE INDEX IF NOT EXISTS snapshots_product ON product_snapshots(product_id, at);
"""


def connect(path: Path | str | None = None) -> sqlite3.Connection:
    # check_same_thread=False: FastAPI may open and close a request's connection on different
    # worker threads; each connection is still used by one request at a time.
    conn = sqlite3.connect(str(path or config.settings.db_path), timeout=10, isolation_level=None,
                           check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA busy_timeout = 10000")
    return conn


# Columns added after the first release: (table, column, definition). CREATE TABLE IF NOT EXISTS
# leaves existing tables alone, so init() adds any that an older database lacks.
MIGRATIONS = [
    ("stores", "platform", "TEXT NOT NULL DEFAULT 'own' CHECK (platform IN ('own','shopify'))"),
    ("listings", "shopify_product_id", "TEXT"),
    ("listings", "shopify_variant_id", "TEXT"),
    ("orders", "tax_cents", "INTEGER NOT NULL DEFAULT 0"),
    ("orders", "shopify_fulfillment_id", "TEXT"),
]


def init(path: Path | str | None = None) -> None:
    with closing(connect(path)) as conn:
        conn.executescript(SCHEMA)
        for table, col, ddl in MIGRATIONS:
            if col not in {r[1] for r in conn.execute(f"PRAGMA table_info({table})")}:
                conn.execute(f"ALTER TABLE {table} ADD COLUMN {col} {ddl}")


@contextmanager
def closing(conn: sqlite3.Connection) -> Iterator[sqlite3.Connection]:
    try:
        yield conn
    finally:
        conn.close()


@contextmanager
def tx(conn: sqlite3.Connection) -> Iterator[sqlite3.Connection]:
    """IMMEDIATE transaction: takes the write lock up front so check-then-write is atomic."""
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield conn
    except BaseException:
        conn.execute("ROLLBACK")
        raise
    conn.execute("COMMIT")


def rows(conn: sqlite3.Connection, sql: str, *args: Any) -> list[dict]:
    return [dict(r) for r in conn.execute(sql, args).fetchall()]


def row(conn: sqlite3.Connection, sql: str, *args: Any) -> dict | None:
    r = conn.execute(sql, args).fetchone()
    return dict(r) if r else None


def audit(conn: sqlite3.Connection, actor: str, action: str, target: str = "", detail: Any = None) -> None:
    conn.execute(
        "INSERT INTO audit_log(at, actor, action, target, detail) VALUES (?,?,?,?,?)",
        (time.time(), actor, action, target, json.dumps(detail) if detail is not None else None),
    )


def notify(conn: sqlite3.Connection, level: str, source: str, message: str) -> None:
    conn.execute(
        "INSERT INTO notifications(at, level, source, message) VALUES (?,?,?,?)",
        (time.time(), level, source, message),
    )


def get_setting(conn: sqlite3.Connection, key: str, default: str | None = None) -> str | None:
    r = conn.execute("SELECT value FROM settings_kv WHERE key=?", (key,)).fetchone()
    return r["value"] if r else default


def set_setting(conn: sqlite3.Connection, key: str, value: str) -> None:
    conn.execute(
        "INSERT INTO settings_kv(key, value) VALUES (?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
        (key, value),
    )


def backup(dest_dir: Path | str, path: Path | str | None = None) -> Path:
    dest_dir = Path(dest_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / f"dropship-{time.strftime('%Y%m%d-%H%M%S')}.db"
    with closing(connect(path)) as src, closing(sqlite3.connect(str(dest))) as dst:
        src.backup(dst)
    return dest
