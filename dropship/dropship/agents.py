"""Business agents and the CEO orchestrator.

Each agent is a plain function over the database. Agents may read anything,
draft content, and *request* approvals. They never move money, publish
listings, launch ads or change credentials: those paths require a human role
checked in orders.decide / the API layer.
"""
from __future__ import annotations

import json
import sqlite3
import time
import traceback
from typing import Callable

from . import db, finance, marketing, orders, pricing, research, shopify, storefront
from .suppliers import NotConfigured, SupplierError, adapter_for


def market_research(conn: sqlite3.Connection) -> dict:
    niches = research.niche_summary(conn)
    eligible = [n for n in niches if n["products"] >= 3]
    pick = eligible[0] if eligible else None
    seasonal = [o for o in research.opportunities(conn, 100) if any(f.startswith("seasonal") for f in o["flags"])]
    return {
        "summary": (f"Best-scoring niche from {sum(n['products'] for n in niches)} scored products: "
                    f"{pick['category']} (avg {pick['avg_score']})" if pick else
                    "Not enough scored products (need 3+ per category). Import a supplier feed or configure CJ."),
        "niches": niches,
        "seasonal": [{"id": s["id"], "title": s["title"], "flags": s["flags"]} for s in seasonal[:10]],
    }


def product_hunter(conn: sqlite3.Connection) -> dict:
    keywords = [k.strip() for k in (db.get_setting(conn, "hunt_keywords") or "").split(",") if k.strip()]
    found, errors = 0, []
    if keywords:
        try:
            cj = adapter_for(conn, "cjdropshipping")
            sid = research.ensure_supplier(conn, "CJdropshipping", "cjdropshipping", 0.75)
            for kw in keywords[:5]:
                prods = [p for p in cj.search(kw, 1, 20) if p.cost_cents > 0]
                found += len(research.upsert_products(conn, sid, prods))
        except (NotConfigured, SupplierError) as e:
            errors.append(str(e))
    n = research.rescore(conn)
    top = research.opportunities(conn, 10, 50)
    summary = f"Scored {n} products; {len(top)} at 50+." + (f" Pulled {found} from CJ." if found else "")
    if errors:
        summary += f" CJ: {errors[0]}"
    elif not keywords:
        summary += " No hunt keywords set (Settings)."
    return {"summary": summary, "top": [{"id": t["id"], "title": t["title"], "score": t["score"]} for t in top]}


def supplier_agent(conn: sqlite3.Connection) -> dict:
    changes, errors = [], []
    cj = None
    for p in db.rows(conn, "SELECT p.*, s.platform FROM products p JOIN suppliers s ON s.id=p.supplier_id "
                           "WHERE p.status='approved' AND s.platform='cjdropshipping' LIMIT 25"):
        try:
            cj = cj or adapter_for(conn, "cjdropshipping")
            fresh = cj.refresh(p["external_id"], p["variant_id"])
        except (NotConfigured, SupplierError) as e:
            errors.append(str(e))
            break
        if fresh.cost_cents and abs(fresh.cost_cents - p["cost_cents"]) > p["cost_cents"] * 0.10:
            changes.append(f"{p['title'][:40]}: cost {p['cost_cents']/100:.2f} -> {fresh.cost_cents/100:.2f}")
            db.notify(conn, "warning", "supplier", f"Cost change on {p['title'][:60]}")
        fresh.demand_signal, fresh.competitor_price_cents = p["demand_signal"], p["competitor_price_cents"]
        research.upsert_products(conn, p["supplier_id"], [fresh])
    # Supplier reliability from real outcomes (5+ paid orders).
    for s in db.rows(conn, "SELECT s.id, s.name, s.rating, COUNT(DISTINCT o.id) AS n, "
                           "COUNT(DISTINCT CASE WHEN o.status IN ('failed','submission_failed') THEN o.id END) AS bad "
                           "FROM suppliers s JOIN products p ON p.supplier_id=s.id JOIN order_items oi ON oi.product_id=p.id "
                           "JOIN orders o ON o.id=oi.order_id WHERE o.paid_at IS NOT NULL GROUP BY s.id"):
        if s["n"] >= 5:
            rating = round(0.3 * s["rating"] + 0.7 * (1 - s["bad"] / s["n"]), 3)
            conn.execute("UPDATE suppliers SET rating=? WHERE id=?", (rating, s["id"]))
    return {"summary": f"{len(changes)} cost changes" + (f"; {errors[0]}" if errors else ""), "changes": changes}


def store_builder(conn: sqlite3.Connection) -> dict:
    store_id = db.get_setting(conn, "default_store_id")
    store = db.row(conn, "SELECT * FROM stores WHERE id=?", int(store_id)) if store_id else \
        db.row(conn, "SELECT * FROM stores ORDER BY id LIMIT 1")
    if not store:
        return {"summary": "No store yet. Create one in Stores."}
    threshold = float(db.get_setting(conn, "auto_list_min_score") or 60)
    drafted = []
    for o in research.opportunities(conn, 20, threshold):
        if len(drafted) >= 5:
            break
        if db.row(conn, "SELECT 1 FROM listings WHERE product_id=? AND store_id=?", o["id"], store["id"]):
            continue
        if "unprofitable-at-target-price" in o["flags"] or "saturated" in o["flags"]:
            continue
        try:
            l = storefront.list_product(conn, store["id"], o["id"], "store-builder-agent", publish=False)
            drafted.append(l["title"])
        except ValueError:
            continue
    return {"summary": f"Drafted {len(drafted)} listings in {store['name']} (publish them in Stores).", "drafted": drafted}


def pricing_agent(conn: sqlite3.Connection) -> dict:
    proposals = []
    for l in db.rows(conn, "SELECT l.*, p.cost_cents, p.shipping_cents, p.competitor_price_cents FROM listings l "
                           "JOIN products p ON p.id=l.product_id "
                           "WHERE l.status='published' OR l.shopify_product_id IS NOT NULL"):
        q = pricing.quote(l["cost_cents"], l["shipping_cents"], l["competitor_price_cents"])
        fee = pricing.payment_fee(l["price_cents"])
        cur_profit = l["price_cents"] - l["cost_cents"] - l["shipping_cents"] - fee - q.ad_cost_cents
        if cur_profit <= 0 or abs(q.price_cents - l["price_cents"]) > l["price_cents"] * 0.10:
            aid = orders.request_approval(
                conn, "price_change", "listing", l["id"], q.price_cents,
                f"Reprice '{l['title'][:50]}' ${l['price_cents']/100:.2f} -> ${q.price_cents/100:.2f} "
                f"(profit/order now ${cur_profit/100:.2f}, after ${q.profit_cents/100:.2f})",
                "pricing-agent", {"price_cents": q.price_cents})
            if aid:
                proposals.append(l["title"])
    return {"summary": f"{len(proposals)} price changes proposed", "proposals": proposals}


def order_agent(conn: sqlite3.Connection) -> dict:
    shop_log = []
    if shopify.configured(conn):
        try:
            shop_log = shopify.sync_orders(conn)
        except shopify.ShopifyError as e:
            db.notify(conn, "error", "shopify", f"Shopify order sync failed: {e}")
    prepared = [orders.prepare_fulfilment(conn, o["id"])["number"]
                for o in db.rows(conn, "SELECT id FROM orders WHERE status='paid'")]
    tracking = orders.sync_tracking(conn)
    closed = orders.complete_delivered(conn)
    pushed = shopify.retry_tracking(conn) if shopify.configured(conn) else 0
    problems = orders.detect_problems(conn)
    for p in problems:
        if p["status"] in ("failed", "submission_failed", "supplier"):
            continue  # already notified when they happened
        db.notify(conn, "warning", "orders", f"{p['order']}: {p['problem']}")
    return {"summary": f"{len(shop_log)} Shopify orders imported, {pushed} Shopify tracking retries sent, "
                       f"{len(prepared)} queued for approval, {len(tracking)} tracking updates, "
                       f"{closed} completed, {len(problems)} problems", "problems": problems, "tracking": tracking}


def customer_service(conn: sqlite3.Connection) -> dict:
    open_t = db.rows(conn, "SELECT t.id, t.subject, t.email FROM tickets t WHERE t.status='open' ORDER BY t.created_at")
    return {"summary": f"{len(open_t)} open tickets need a human reply (drafts ready)", "open": open_t[:20]}


def marketing_agent(conn: sqlite3.Connection) -> dict:
    made = []
    for l in db.rows(conn, "SELECT l.id, l.title FROM listings l WHERE (l.status='published' OR l.shopify_product_id IS NOT NULL) "
                           "AND NOT EXISTS "
                           "(SELECT 1 FROM creatives c WHERE c.listing_id=l.id) LIMIT 3"):
        marketing.generate_creatives(conn, l["id"])
        made.append(l["title"])
    advice = marketing.budget_advice(conn, finance.campaign_performance(conn, 14))
    return {"summary": f"Creatives for {len(made)} listings; {len(advice)} budget recommendations",
            "created_for": made, "advice": advice}


def financial_agent(conn: sqlite3.Connection) -> dict:
    d, w, m = (finance.summary(conn, n) for n in (1, 7, 30))
    return {"summary": f"30d revenue ${m['revenue_cents']/100:,.2f}, net ${m['net_profit_cents']/100:,.2f}, "
                       f"{m['orders']} orders", "day": d, "week": w, "month": m}


def optimization_agent(conn: sqlite3.Connection) -> dict:
    recs = []
    now = time.time()
    for r in db.rows(conn, """SELECT oi.product_id, MAX(oi.title) AS title,
            SUM(CASE WHEN o.paid_at >= ? THEN oi.quantity ELSE 0 END) AS last7,
            SUM(CASE WHEN o.paid_at < ? THEN oi.quantity ELSE 0 END) AS prev7
            FROM order_items oi JOIN orders o ON o.id=oi.order_id
            WHERE o.paid_at >= ? GROUP BY oi.product_id""", now - 7 * 86400, now - 7 * 86400, now - 14 * 86400):
        if r["prev7"] >= 5 and r["last7"] < r["prev7"] * 0.6:
            recs.append({"type": "declining", "target": r["title"],
                         "detail": f"units {r['prev7']} -> {r['last7']} week over week; refresh creatives or price"})
    for p in finance.product_profitability(conn, 30):
        if p["contribution_cents"] < 0:
            recs.append({"type": "unprofitable", "target": p["title"], "detail": "negative contribution; reprice or delist"})
    for l in db.rows(conn, "SELECT l.title, p.score FROM listings l JOIN products p ON p.id=l.product_id "
                           "WHERE l.status='published' AND p.score < 40"):
        recs.append({"type": "weak-product", "target": l["title"], "detail": f"opportunity score {l['score']}"})
    better = db.rows(conn, """SELECT a.title, a.cost_cents + a.shipping_cents AS cur, b.cost_cents + b.shipping_cents AS alt,
            sb.name AS alt_supplier FROM listings l JOIN products a ON a.id=l.product_id
            JOIN products b ON b.id != a.id AND lower(b.title)=lower(a.title) JOIN suppliers sb ON sb.id=b.supplier_id
            WHERE l.status='published' AND b.cost_cents + b.shipping_cents < (a.cost_cents + a.shipping_cents) * 0.9""")
    for b in better:
        recs.append({"type": "cheaper-supplier", "target": b["title"],
                     "detail": f"{b['alt_supplier']} at ${b['alt']/100:.2f} vs ${b['cur']/100:.2f}"})
    m = finance.summary(conn, 30)
    if m["store_views"] >= 500 and m["conversion_rate"] is not None and m["conversion_rate"] < 0.01:
        recs.append({"type": "conversion", "target": "storefront",
                     "detail": f"conversion {m['conversion_rate']:.2%} on {m['store_views']} views; test pricing and product pages"})
    if m["refund_rate"] > 0.1 and m["orders"] >= 10:
        recs.append({"type": "refunds", "target": "operations", "detail": f"refund rate {m['refund_rate']:.1%}; check supplier quality"})
    return {"summary": f"{len(recs)} recommendations", "recommendations": recs}


AGENTS: dict[str, Callable[[sqlite3.Connection], dict]] = {
    "market_research": market_research,
    "product_hunter": product_hunter,
    "supplier": supplier_agent,
    "store_builder": store_builder,
    "pricing": pricing_agent,
    "order_management": order_agent,
    "customer_service": customer_service,
    "marketing": marketing_agent,
    "financial": financial_agent,
    "optimization": optimization_agent,
}


def run_agent(conn: sqlite3.Connection, name: str) -> dict:
    if name not in AGENTS:
        raise KeyError(name)
    if db.get_setting(conn, f"agent_disabled:{name}") == "1":
        return {"agent": name, "status": "disabled", "summary": "disabled in Agent Control"}
    rid = conn.execute("INSERT INTO agent_runs(agent, started_at, status) VALUES (?,?,?)",
                       (name, time.time(), "running")).lastrowid
    try:
        out = AGENTS[name](conn)
        status = "ok"
    except Exception as e:  # one agent failing must not stop the cycle
        out = {"summary": f"error: {e}", "trace": traceback.format_exc()[-2000:]}
        status = "error"
        db.notify(conn, "error", f"agent:{name}", str(e)[:300])
    conn.execute("UPDATE agent_runs SET finished_at=?, status=?, summary=?, detail=? WHERE id=?",
                 (time.time(), status, out.get("summary", ""), json.dumps(out, default=str)[:100_000], rid))
    return {"agent": name, "status": status, **out}


def ceo_cycle(conn: sqlite3.Connection) -> dict:
    """Run every agent in dependency order and produce one briefing."""
    order = ["product_hunter", "supplier", "market_research", "pricing", "store_builder", "order_management",
             "customer_service", "marketing", "financial", "optimization"]
    results = [run_agent(conn, n) for n in order]
    pending = db.row(conn, "SELECT COUNT(*) AS n, COALESCE(SUM(amount_cents),0) AS amt FROM approvals WHERE status='pending'")
    briefing = [f"- {r['agent']}: {r['summary']}" for r in results]
    briefing.append(f"- approvals waiting for you: {pending['n']} (${pending['amt']/100:,.2f})")
    out = {"summary": f"Cycle done; {pending['n']} approvals waiting", "briefing": "\n".join(briefing),
           "errors": [r["agent"] for r in results if r["status"] == "error"]}
    conn.execute("INSERT INTO agent_runs(agent, started_at, finished_at, status, summary, detail) VALUES (?,?,?,?,?,?)",
                 ("ceo", time.time(), time.time(), "ok", out["summary"], json.dumps(out)))
    return out
