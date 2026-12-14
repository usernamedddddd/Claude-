import os
from pathlib import Path

import pytest
from cryptography.fernet import Fernet

from dropship import config, db, research, security, storefront
from dropship.suppliers.csv_feed import CsvFeedAdapter

SAMPLE = Path(__file__).resolve().parent.parent / "samples" / "example_feed.csv"


@pytest.fixture(autouse=True)
def env(tmp_path, monkeypatch):
    monkeypatch.setenv("DROPSHIP_DB", str(tmp_path / "t.db"))
    monkeypatch.setenv("DROPSHIP_SECRET_KEY", Fernet.generate_key().decode())
    monkeypatch.setenv("DROPSHIP_ALLOW_TEST_PAYMENTS", "1")
    for k in ("ANTHROPIC_API_KEY", "CJ_API_KEY", "STRIPE_SECRET_KEY", "STRIPE_WEBHOOK_SECRET",
              "SHOPIFY_ACCESS_TOKEN", "SHOPIFY_CLIENT_ID", "SHOPIFY_CLIENT_SECRET"):
        monkeypatch.delenv(k, raising=False)
    config.reload()
    db.init()
    yield
    config.reload()


@pytest.fixture
def conn():
    c = db.connect()
    yield c
    c.close()


@pytest.fixture
def owner(conn):
    security.create_user(conn, "owner@example.com", "correct horse battery", "owner")
    return {"id": 1, "email": "owner@example.com", "role": "owner"}


@pytest.fixture
def shop(conn):
    """Store with the sample feed imported and three published listings."""
    sid = research.ensure_supplier(conn, "Sample", "csv", 0.8)
    research.rescore(conn, research.upsert_products(conn, sid, CsvFeedAdapter(SAMPLE).search("")))
    s = storefront.create_store(conn, "Kind Paws", "Pet supplies", "help@example.com", "test")
    conn.execute("UPDATE stores SET status='live' WHERE id=?", (s["id"],))
    pids = [r["id"] for r in db.rows(conn, "SELECT id FROM products ORDER BY id LIMIT 3")]
    listings = [storefront.list_product(conn, s["id"], p, "test", publish=True) for p in pids]
    return {"store": db.row(conn, "SELECT * FROM stores WHERE id=?", s["id"]), "listings": listings}


ADDRESS = {"name": "Ana Lee", "line1": "1 Main St", "city": "Austin", "region": "TX", "postal": "78701", "country": "US"}
