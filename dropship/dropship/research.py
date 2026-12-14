"""Product research engine: ingest supplier products, snapshot them, score them."""
from __future__ import annotations

import json
import sqlite3
import time
from dataclasses import asdict

from . import db, scoring
from .suppliers.base import SupplierProduct


def ensure_supplier(conn: sqlite3.Connection, name: str, platform: str, rating: float = 0.7) -> int:
    r = db.row(conn, "SELECT id FROM suppliers WHERE platform=? AND name=?", platform, name)
    if r:
        return r["id"]
    return conn.execute(
        "INSERT INTO suppliers(name, platform, rating, created_at) VALUES (?,?,?,?)",
        (name, platform, rating, time.time()),
    ).lastrowid


def upsert_products(conn: sqlite3.Connection, supplier_id: int, products: list[SupplierProduct]) -> list[int]:
    """Insert or update products and append a snapshot each time (trend history)."""
    ids = []
    now = time.time()
    with db.tx(conn):
        for p in products:
            d = asdict(p)
            existing = db.row(
                conn,
                "SELECT id FROM products WHERE supplier_id=? AND external_id=? AND variant_id IS ?",
                supplier_id, p.external_id, p.variant_id,
            )
            cols = ["title", "category", "image_url", "cost_cents", "shipping_cents", "shipping_days", "stock",
                    "demand_signal", "competitor_count", "competitor_price_cents", "weight_g", "description"]
            if existing:
                pid = existing["id"]
                conn.execute(
                    f"UPDATE products SET {', '.join(c + '=?' for c in cols)}, updated_at=? WHERE id=?",
                    [d[c] for c in cols] + [now, pid],
                )
            else:
                pid = conn.execute(
                    f"INSERT INTO products(supplier_id, external_id, variant_id, {', '.join(cols)}, updated_at) "
                    f"VALUES ({', '.join('?' * (len(cols) + 4))})",
                    [supplier_id, p.external_id, p.variant_id] + [d[c] for c in cols] + [now],
                ).lastrowid
            conn.execute(
                "INSERT INTO product_snapshots(product_id, at, cost_cents, stock, demand_signal, competitor_count) "
                "VALUES (?,?,?,?,?,?)",
                (pid, now, p.cost_cents, p.stock, p.demand_signal, p.competitor_count),
            )
            ids.append(pid)
    return ids


def rescore(conn: sqlite3.Connection, product_ids: list[int] | None = None) -> int:
    q = ("SELECT p.*, s.rating FROM products p JOIN suppliers s ON s.id=p.supplier_id "
         "WHERE p.status != 'retired'")
    prods = db.rows(conn, q)
    if product_ids is not None:
        wanted = set(product_ids)
        prods = [p for p in prods if p["id"] in wanted]
    for p in prods:
        hist = [r["demand_signal"] for r in db.rows(
            conn, "SELECT demand_signal FROM product_snapshots WHERE product_id=? AND demand_signal IS NOT NULL "
                  "ORDER BY at DESC LIMIT 14", p["id"])][::-1]
        res = scoring.score_product(p, p["rating"], hist)
        detail = {"components": res.components, "missing": res.missing,
                  "price_cents": res.quote.price_cents, "profit_cents": res.quote.profit_cents,
                  "margin": round(res.quote.margin, 3)}
        conn.execute("UPDATE products SET score=?, score_detail=?, flags=? WHERE id=?",
                     (res.score, json.dumps(detail), json.dumps(res.flags), p["id"]))
    return len(prods)


def opportunities(conn: sqlite3.Connection, limit: int = 20, min_score: float = 0) -> list[dict]:
    out = db.rows(
        conn,
        "SELECT p.id, p.title, p.category, p.cost_cents, p.shipping_cents, p.shipping_days, p.stock, "
        "p.score, p.score_detail, p.flags, p.status, p.image_url, s.name AS supplier, s.platform "
        "FROM products p JOIN suppliers s ON s.id=p.supplier_id "
        "WHERE p.score IS NOT NULL AND p.score >= ? AND p.status IN ('candidate','approved') "
        "ORDER BY p.score DESC LIMIT ?",
        min_score, limit,
    )
    for o in out:
        o["score_detail"] = json.loads(o["score_detail"] or "{}")
        o["flags"] = json.loads(o["flags"] or "[]")
    return out


def niche_summary(conn: sqlite3.Connection) -> list[dict]:
    """Aggregate scored products per category: the data-driven half of niche selection."""
    return db.rows(
        conn,
        "SELECT category, COUNT(*) AS products, ROUND(AVG(score),1) AS avg_score, ROUND(MAX(score),1) AS best, "
        "ROUND(AVG(shipping_days),1) AS avg_ship_days FROM products WHERE score IS NOT NULL "
        "GROUP BY category ORDER BY avg_score DESC",
    )
