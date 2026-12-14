"""Order lifecycle with approval gates, duplicate protection and failure detection.

pending_payment -> paid -> awaiting_approval -> (approved) -> submitted | awaiting_manual_fulfilment
  -> shipped -> delivered -> completed
side exits: failed, cancelled, refunded. Money-moving steps (supplier purchase,
refund) only run after an owner approves them; agents can only request.
"""
from __future__ import annotations

import json
import re
import secrets
import sqlite3
import time

from . import config, db, payments, pricing, shopify
from .suppliers import NotConfigured, SupplierError, adapter_for
from .suppliers.base import OrderLine, SupplierOrderRequest

TRANSITIONS = {
    "pending_payment": {"paid", "cancelled"},
    "paid": {"awaiting_approval", "failed", "cancelled", "refunded"},
    "awaiting_approval": {"approved", "cancelled", "failed", "refunded"},
    "approved": {"submitted", "awaiting_manual_fulfilment", "submission_failed"},
    "submission_failed": {"approved", "awaiting_approval", "cancelled", "refunded"},
    "awaiting_manual_fulfilment": {"submitted", "cancelled", "refunded"},
    "submitted": {"shipped", "failed", "refunded"},
    "shipped": {"delivered", "failed", "refunded"},
    "delivered": {"completed", "refunded"},
    "completed": {"refunded"},
    "failed": {"awaiting_approval", "refunded", "cancelled"},
    "cancelled": set(),
    "refunded": set(),
}

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")
DISPOSABLE = {"mailinator.com", "guerrillamail.com", "10minutemail.com", "tempmail.com", "yopmail.com"}
MAX_QTY = 10


class OrderError(ValueError):
    pass


def _set_status(conn: sqlite3.Connection, order: dict, new: str, note: str = "", **fields) -> None:
    if new not in TRANSITIONS[order["status"]]:
        raise OrderError(f"order {order['number']}: cannot go {order['status']} -> {new}")
    now = time.time()
    sets = {"status": new, "updated_at": now, **fields}
    conn.execute(f"UPDATE orders SET {', '.join(k + '=?' for k in sets)} WHERE id=?", [*sets.values(), order["id"]])
    conn.execute("INSERT INTO order_events(order_id, at, status, note) VALUES (?,?,?,?)", (order["id"], now, new, note))
    order.update(sets)


def get(conn: sqlite3.Connection, order_id: int | None = None, number: str | None = None) -> dict:
    o = db.row(conn, "SELECT * FROM orders WHERE id=? OR number=?", order_id, number)
    if not o:
        raise OrderError("order not found")
    return o


def items(conn: sqlite3.Connection, order_id: int) -> list[dict]:
    return db.rows(conn, "SELECT * FROM order_items WHERE order_id=?", order_id)


def email_customer(conn: sqlite3.Connection, order: dict, subject: str, body: str) -> None:
    if order.get("payment_provider") == "shopify":
        return  # Shopify sends its own order, shipping and refund emails
    email = db.row(conn, "SELECT email FROM customers WHERE id=?", order["customer_id"])["email"]
    conn.execute("INSERT INTO outbox(at, to_email, subject, body) VALUES (?,?,?,?)",
                 (time.time(), email, subject, body))


# --- checkout ------------------------------------------------------------------------


def fraud_check(conn: sqlite3.Connection, email: str, ip: str | None, total_cents: int, qty: int,
                ship_country: str) -> tuple[int, list[str]]:
    reasons = []
    if email.split("@")[-1].lower() in DISPOSABLE:
        reasons.append("disposable email domain")
    if qty > 5:
        reasons.append(f"high quantity ({qty})")
    if total_cents > 50000:
        reasons.append("order total over $500")
    hour_ago = time.time() - 3600
    recent = conn.execute(
        "SELECT COUNT(*) FROM orders o JOIN customers c ON c.id=o.customer_id "
        "WHERE o.created_at > ? AND (c.email=? OR (o.client_ip IS NOT NULL AND o.client_ip=?))",
        (hour_ago, email, ip),
    ).fetchone()[0]
    if recent >= 3:
        reasons.append(f"{recent} orders from same email/IP in the last hour")
    allowed = db.get_setting(conn, "ship_countries")
    if allowed and ship_country not in allowed.split(","):
        reasons.append(f"ships to unsupported country {ship_country}")
    return min(100, 25 * len(reasons)), reasons


def checkout(conn: sqlite3.Connection, store_id: int, cart: list[dict], customer: dict, address: dict,
             idempotency_key: str, client_ip: str | None = None, utm_campaign: str | None = None) -> dict:
    """Create a pending_payment order. Same idempotency_key returns the same order."""
    if not idempotency_key or len(idempotency_key) > 100:
        raise OrderError("idempotency key required")
    existing = db.row(conn, "SELECT * FROM orders WHERE idempotency_key=?", idempotency_key)
    if existing:
        return existing
    email = (customer.get("email") or "").strip().lower()
    if not EMAIL_RE.match(email):
        raise OrderError("valid email required")
    for f in ("name", "line1", "city", "postal", "country"):
        if not (address.get(f) or "").strip():
            raise OrderError(f"address {f} required")
    country = address["country"].strip().upper()
    if not re.fullmatch(r"[A-Z]{2}", country):
        raise OrderError("country must be a 2-letter ISO code")
    if not cart:
        raise OrderError("cart is empty")

    merged: dict[int, int] = {}
    for line in cart:
        lid, qty = int(line.get("listing_id", 0)), int(line.get("quantity", 0))
        if qty < 1 or qty > MAX_QTY:
            raise OrderError(f"quantity must be 1-{MAX_QTY}")
        merged[lid] = merged.get(lid, 0) + qty
    lines = []
    for lid, qty in merged.items():
        if qty > MAX_QTY:
            raise OrderError(f"quantity must be 1-{MAX_QTY}")
        l = db.row(conn,
                   "SELECT l.*, p.cost_cents, p.shipping_cents AS p_ship, p.stock FROM listings l "
                   "JOIN products p ON p.id=l.product_id WHERE l.id=? AND l.store_id=? AND l.status='published'",
                   lid, store_id)
        if not l:
            raise OrderError(f"product {lid} is not available")
        if l["stock"] is not None and l["stock"] < qty:
            raise OrderError(f"only {l['stock']} of '{l['title']}' in stock")
        lines.append((l, qty))
    subtotal = sum(l["price_cents"] * q for l, q in lines)
    qty_total = sum(q for _, q in lines)
    score, reasons = fraud_check(conn, email, client_ip, subtotal, qty_total, country)
    now = time.time()
    with db.tx(conn):
        again = db.row(conn, "SELECT * FROM orders WHERE idempotency_key=?", idempotency_key)
        if again:
            return again
        cust = db.row(conn, "SELECT id FROM customers WHERE email=?", email)
        cid = cust["id"] if cust else conn.execute(
            "INSERT INTO customers(email, name, created_at) VALUES (?,?,?)",
            (email, (customer.get("name") or address["name"]).strip()[:100], now)).lastrowid
        number = "D" + time.strftime("%y%m%d") + secrets.token_hex(3).upper()
        oid = conn.execute(
            "INSERT INTO orders(number, store_id, customer_id, idempotency_key, status, subtotal_cents, "
            "shipping_cents, total_cents, ship_name, ship_line1, ship_line2, ship_city, ship_region, ship_postal, "
            "ship_country, ship_phone, fraud_score, fraud_reasons, utm_campaign, client_ip, created_at, updated_at) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (number, store_id, cid, idempotency_key, "pending_payment", subtotal, 0, subtotal,
             address["name"].strip()[:100], address["line1"].strip()[:200], (address.get("line2") or "")[:200],
             address["city"].strip()[:100], (address.get("region") or "")[:100], address["postal"].strip()[:20],
             country, (address.get("phone") or "")[:30], score, json.dumps(reasons),
             (utm_campaign or "")[:80] or None, client_ip, now, now),
        ).lastrowid
        for l, q in lines:
            conn.execute(
                "INSERT INTO order_items(order_id, listing_id, product_id, title, quantity, unit_price_cents, "
                "unit_cost_cents, unit_shipping_cents) VALUES (?,?,?,?,?,?,?,?)",
                (oid, l["id"], l["product_id"], l["title"], q, l["price_cents"], l["cost_cents"], l["p_ship"] or 0),
            )
        conn.execute("INSERT INTO order_events(order_id, at, status, note) VALUES (?,?,?,?)",
                     (oid, now, "pending_payment", "checkout"))
        if reasons:
            db.notify(conn, "warning", "fraud", f"Order {number} flagged: {'; '.join(reasons)}")
    return get(conn, oid)


# --- payment -----------------------------------------------------------------------


def mark_paid(conn: sqlite3.Connection, number: str, provider: str, ref: str) -> dict:
    """Idempotent: a repeated webhook for an already-paid order is a no-op."""
    with db.tx(conn):
        o = get(conn, number=number)
        if o["status"] != "pending_payment":
            return o
        fee = pricing.payment_fee(o["total_cents"]) if provider != "test" else 0
        _set_status(conn, o, "paid", f"payment {provider}", paid_at=time.time(),
                    payment_provider=provider, payment_ref=ref, fee_cents=fee)
        email_customer(conn, o, f"Order {o['number']} confirmed",
                       f"Thanks! We received your payment for order {o['number']}. "
                       f"We'll email tracking as soon as it ships.")
    return prepare_fulfilment(conn, o["id"])


# --- fulfilment ----------------------------------------------------------------------


def _supplier_for_items(conn: sqlite3.Connection, order_id: int) -> list[dict]:
    return db.rows(
        conn,
        "SELECT oi.*, p.variant_id, p.external_id, p.stock, s.platform, s.id AS supplier_id, s.name AS supplier "
        "FROM order_items oi JOIN products p ON p.id=oi.product_id JOIN suppliers s ON s.id=p.supplier_id "
        "WHERE oi.order_id=?", order_id)


def prepare_fulfilment(conn: sqlite3.Connection, order_id: int) -> dict:
    """Check availability, compute fulfilment cost, then queue a purchase approval."""
    o = get(conn, order_id)
    if o["status"] != "paid":
        return o
    its = _supplier_for_items(conn, order_id)
    problems = []
    for it in its:
        stock = it["stock"]
        try:
            ad = adapter_for(conn, it["platform"])
            if ad and it["variant_id"]:
                stock = ad.stock(it["variant_id"])
        except (NotConfigured, SupplierError) as e:
            problems.append(f"stock check for '{it['title']}' failed: {e}")
            continue
        if stock is not None and stock < it["quantity"]:
            problems.append(f"'{it['title']}' has {stock} in stock, need {it['quantity']}")
    cogs = sum((it["unit_cost_cents"] + it["unit_shipping_cents"]) * it["quantity"] for it in its)
    with db.tx(conn):
        o = get(conn, order_id)
        if o["status"] != "paid":
            return o
        if any("in stock" in p for p in problems):
            _set_status(conn, o, "failed", "; ".join(problems), failure_reason="; ".join(problems), cogs_cents=cogs)
            db.notify(conn, "error", "orders", f"Order {o['number']} cannot be fulfilled: {'; '.join(problems)}")
            return o
        _set_status(conn, o, "awaiting_approval", "; ".join(problems) or "stock ok", cogs_cents=cogs)
        suppliers = sorted({it["supplier"] for it in its})
        summary = (f"Buy {sum(i['quantity'] for i in its)} item(s) for order {o['number']} from "
                   f"{', '.join(suppliers)}: est. cost ${cogs/100:.2f}, revenue ${o['total_cents']/100:.2f}")
        if problems:
            summary += f" (warning: {'; '.join(problems)})"
        if o["fraud_score"]:
            summary += f" (fraud score {o['fraud_score']}: {', '.join(json.loads(o['fraud_reasons']))})"
        request_approval(conn, "supplier_purchase", "order", o["id"], cogs, summary, "order-agent")
    return o


def request_approval(conn: sqlite3.Connection, kind: str, ref_type: str, ref_id: int, amount_cents: int,
                     summary: str, requested_by: str, payload: dict | None = None) -> int | None:
    """Create a pending approval; duplicate pending requests are ignored (unique index)."""
    try:
        aid = conn.execute(
            "INSERT INTO approvals(kind, ref_type, ref_id, amount_cents, summary, payload, requested_by, created_at) "
            "VALUES (?,?,?,?,?,?,?,?)",
            (kind, ref_type, ref_id, amount_cents, summary, json.dumps(payload or {}), requested_by, time.time()),
        ).lastrowid
    except sqlite3.IntegrityError:
        return None
    db.notify(conn, "info", "approvals", f"Approval needed: {summary}")
    return aid


def submit_to_supplier(conn: sqlite3.Connection, order_id: int) -> dict:
    """Place the supplier order once. The approved->submitted transition is the duplicate guard."""
    o = get(conn, order_id)
    if o["status"] != "approved":
        raise OrderError(f"order {o['number']} is {o['status']}, not approved")
    its = _supplier_for_items(conn, order_id)
    platforms = {it["platform"] for it in its}
    if len(platforms) != 1:
        with db.tx(conn):
            _set_status(conn, get(conn, order_id), "awaiting_manual_fulfilment", "mixed suppliers: fulfil manually")
        return get(conn, order_id)
    try:
        ad = adapter_for(conn, platforms.pop())
    except NotConfigured as e:
        ad = None
        reason = str(e)
    else:
        reason = "supplier has no ordering API"
    if ad is None or not getattr(ad, "can_order", False) or any(not it["variant_id"] for it in its):
        with db.tx(conn):
            _set_status(conn, get(conn, order_id), "awaiting_manual_fulfilment", reason)
            db.notify(conn, "info", "orders", f"Order {o['number']}: place it with the supplier manually ({reason})")
        return get(conn, order_id)
    email = db.row(conn, "SELECT email FROM customers WHERE id=?", o["customer_id"])["email"]
    req = SupplierOrderRequest(
        order_number=o["number"], lines=[OrderLine(it["variant_id"], it["quantity"]) for it in its],
        ship_name=o["ship_name"], ship_line1=o["ship_line1"], ship_line2=o["ship_line2"] or "",
        ship_city=o["ship_city"], ship_region=o["ship_region"] or "", ship_postal=o["ship_postal"],
        ship_country=o["ship_country"], ship_phone=o["ship_phone"] or "", email=email)
    try:
        res = ad.create_order(req)
    except (SupplierError, NotConfigured) as e:
        with db.tx(conn):
            _set_status(conn, get(conn, order_id), "submission_failed", str(e), failure_reason=str(e))
            db.notify(conn, "error", "orders", f"Supplier order for {o['number']} failed: {e}")
        return get(conn, order_id)
    with db.tx(conn):
        _set_status(conn, get(conn, order_id), "submitted", f"supplier ref {res.supplier_order_ref} ({res.status})",
                    supplier_order_ref=res.supplier_order_ref, submitted_at=time.time())
    return get(conn, order_id)


def record_manual_submission(conn: sqlite3.Connection, order_id: int, supplier_ref: str, actor: str) -> dict:
    if not supplier_ref.strip():
        raise OrderError("supplier order reference required")
    with db.tx(conn):
        o = get(conn, order_id)
        _set_status(conn, o, "submitted", f"manual by {actor}", supplier_order_ref=supplier_ref.strip()[:100],
                    submitted_at=time.time())
        db.audit(conn, actor, "order.manual_submit", o["number"], {"ref": supplier_ref})
    return o


def set_tracking(conn: sqlite3.Connection, order_id: int, tracking: str, carrier: str | None, actor: str) -> dict:
    with db.tx(conn):
        o = get(conn, order_id)
        if o["status"] == "shipped" and o["tracking_number"] == tracking:
            return o
        _set_status(conn, o, "shipped", f"tracking {tracking}", tracking_number=tracking.strip()[:60],
                    carrier=(carrier or "")[:60] or None, shipped_at=time.time())
        email_customer(conn, o, f"Order {o['number']} shipped",
                       f"Your order is on the way. Tracking: {tracking}" + (f" ({carrier})" if carrier else ""))
        db.audit(conn, actor, "order.tracking", o["number"], {"tracking": tracking})
    if o["payment_provider"] == "shopify":
        shopify.try_push_tracking(conn, o)
    return get(conn, order_id)


def mark_delivered(conn: sqlite3.Connection, order_id: int, actor: str) -> dict:
    with db.tx(conn):
        o = get(conn, order_id)
        _set_status(conn, o, "delivered", actor, delivered_at=time.time())
        email_customer(conn, o, f"Order {o['number']} delivered",
                       "Your order was delivered. Reply to this email if anything is wrong.")
    return o


def sync_tracking(conn: sqlite3.Connection) -> list[str]:
    """Pull tracking for submitted/shipped API orders. Returns a log of changes."""
    log = []
    for o in db.rows(conn, "SELECT * FROM orders WHERE status IN ('submitted','shipped') AND supplier_order_ref IS NOT NULL"):
        platforms = {i["platform"] for i in _supplier_for_items(conn, o["id"])}
        if len(platforms) != 1:
            continue
        try:
            ad = adapter_for(conn, platforms.pop())
            if ad is None:
                continue
            t = ad.tracking(o["supplier_order_ref"])
        except (NotConfigured, SupplierError) as e:
            log.append(f"{o['number']}: tracking error {e}")
            continue
        if o["status"] == "submitted" and t.tracking_number:
            set_tracking(conn, o["id"], t.tracking_number, t.carrier, "tracking-sync")
            log.append(f"{o['number']}: shipped {t.tracking_number}")
        elif o["status"] == "shipped" and t.status == "delivered":
            mark_delivered(conn, o["id"], "tracking-sync")
            log.append(f"{o['number']}: delivered")
    return log


def complete_delivered(conn: sqlite3.Connection, days: int = 14) -> int:
    """Close orders delivered more than `days` ago (return window passed)."""
    n = 0
    for o in db.rows(conn, "SELECT * FROM orders WHERE status='delivered' AND delivered_at < ?",
                     time.time() - days * 86400):
        with db.tx(conn):
            _set_status(conn, o, "completed", "return window closed")
        n += 1
    return n


# --- refunds, cancellations ------------------------------------------------------------


def request_refund(conn: sqlite3.Connection, order_id: int, amount_cents: int, reason: str, actor: str) -> int | None:
    o = get(conn, order_id)
    if not o["paid_at"]:
        raise OrderError("order was never paid")
    refundable = o["total_cents"] - o["refunded_cents"]
    if amount_cents <= 0 or amount_cents > refundable:
        raise OrderError(f"refund must be between $0.01 and ${refundable/100:.2f}")
    return request_approval(conn, "refund", "order", order_id, amount_cents,
                            f"Refund ${amount_cents/100:.2f} on order {o['number']}: {reason[:200]}", actor,
                            {"reason": reason[:500]})


def execute_refund(conn: sqlite3.Connection, order_id: int, amount_cents: int) -> str:
    o = get(conn, order_id)
    if amount_cents > o["total_cents"] - o["refunded_cents"]:
        raise OrderError("refund exceeds refundable amount")
    ref = payments.refund(conn, o, amount_cents)
    with db.tx(conn):
        o = get(conn, order_id)
        new_total = o["refunded_cents"] + amount_cents
        conn.execute("UPDATE orders SET refunded_cents=?, updated_at=? WHERE id=?", (new_total, time.time(), o["id"]))
        if new_total >= o["total_cents"] and "refunded" in TRANSITIONS[o["status"]]:
            _set_status(conn, o, "refunded", f"refund {ref}")
        else:
            conn.execute("INSERT INTO order_events(order_id, at, status, note) VALUES (?,?,?,?)",
                         (o["id"], time.time(), o["status"], f"partial refund ${amount_cents/100:.2f} ({ref})"))
        email_customer(conn, o, f"Refund for order {o['number']}",
                       f"We refunded ${amount_cents/100:.2f}. It can take 5-10 business days to appear.")
    return ref


def cancel(conn: sqlite3.Connection, order_id: int, actor: str, reason: str) -> dict:
    with db.tx(conn):
        o = get(conn, order_id)
        _set_status(conn, o, "cancelled", f"{actor}: {reason}")
        conn.execute("UPDATE approvals SET status='rejected', decided_by=?, decided_at=?, result='order cancelled' "
                     "WHERE ref_type='order' AND ref_id=? AND status='pending'", (actor, time.time(), order_id))
        db.audit(conn, actor, "order.cancel", o["number"], {"reason": reason})
    return o


# --- approvals -------------------------------------------------------------------------


def decide(conn: sqlite3.Connection, approval_id: int, approve: bool, user: dict) -> dict:
    """Owner decision on an approval; on approve, execute the action exactly once."""
    if user.get("role") != "owner":
        raise PermissionError("only the owner can decide approvals")
    with db.tx(conn):
        a = db.row(conn, "SELECT * FROM approvals WHERE id=?", approval_id)
        if not a:
            raise OrderError("approval not found")
        if a["status"] != "pending":
            raise OrderError(f"approval already {a['status']}")
        status = "approved" if approve else "rejected"
        conn.execute("UPDATE approvals SET status=?, decided_by=?, decided_at=? WHERE id=?",
                     (status, user["email"], time.time(), approval_id))
        db.audit(conn, user["email"], f"approval.{status}", f"{a['kind']}#{a['id']}",
                 {"amount_cents": a["amount_cents"], "summary": a["summary"]})
        if a["kind"] == "supplier_purchase":
            o = get(conn, a["ref_id"])
            if approve and o["status"] == "awaiting_approval":
                _set_status(conn, o, "approved", f"approved by {user['email']}")
        elif a["kind"] == "ad_budget" and approve:
            conn.execute("UPDATE campaigns SET status='approved' WHERE id=? AND status='pending_approval'", (a["ref_id"],))
        elif a["kind"] == "ad_budget":
            conn.execute("UPDATE campaigns SET status='draft' WHERE id=? AND status='pending_approval'", (a["ref_id"],))
    if not approve:
        return db.row(conn, "SELECT * FROM approvals WHERE id=?", approval_id)
    result, final = "", "executed"
    try:
        if a["kind"] == "supplier_purchase":
            o = submit_to_supplier(conn, a["ref_id"])
            result = f"order {o['number']} -> {o['status']}"
            final = "failed" if o["status"] == "submission_failed" else "executed"
        elif a["kind"] == "refund":
            result = execute_refund(conn, a["ref_id"], a["amount_cents"])
        elif a["kind"] == "price_change":
            p = json.loads(a["payload"] or "{}")
            listing = db.row(conn, "SELECT shopify_variant_id FROM listings WHERE id=?", a["ref_id"])
            if listing and listing["shopify_variant_id"]:
                shopify.update_price(conn, a["ref_id"], int(p["price_cents"]))  # Shopify first: no local-only price
            conn.execute("UPDATE listings SET price_cents=?, updated_at=? WHERE id=?",
                         (int(p["price_cents"]), time.time(), a["ref_id"]))
            result = f"listing {a['ref_id']} price -> {p['price_cents']}"
        elif a["kind"] == "ad_budget":
            result = "campaign approved; launch it in the ad platform"
    except (OrderError, payments.PaymentError, SupplierError, shopify.ShopifyError) as e:
        result, final = str(e), "failed"
        db.notify(conn, "error", "approvals", f"Approval #{approval_id} failed: {e}")
    conn.execute("UPDATE approvals SET status=?, result=? WHERE id=?", (final, result[:500], approval_id))
    return db.row(conn, "SELECT * FROM approvals WHERE id=?", approval_id)


def retry_submission(conn: sqlite3.Connection, order_id: int, actor: str) -> int | None:
    """After submission_failed, re-queue an approval (never auto-retry a purchase)."""
    with db.tx(conn):
        o = get(conn, order_id)
        _set_status(conn, o, "awaiting_approval", f"retry requested by {actor}")
        return request_approval(conn, "supplier_purchase", "order", o["id"], o["cogs_cents"] or 0,
                                f"Retry supplier purchase for order {o['number']} (last error: {o['failure_reason']})",
                                actor)


# --- failure detection --------------------------------------------------------------------


def detect_problems(conn: sqlite3.Connection, now: float | None = None) -> list[dict]:
    now = now or time.time()
    s = config.settings
    out = []
    for o in db.rows(conn, "SELECT number, status, paid_at FROM orders WHERE status IN "
                           "('paid','awaiting_approval','approved','awaiting_manual_fulfilment') AND paid_at < ?",
                     now - s.stuck_paid_hours * 3600):
        out.append({"order": o["number"], "problem": f"paid but not submitted after {s.stuck_paid_hours}h",
                    "status": o["status"]})
    for o in db.rows(conn, "SELECT number, status FROM orders WHERE status='submitted' AND submitted_at < ?",
                     now - s.stuck_tracking_days * 86400):
        out.append({"order": o["number"], "problem": f"no tracking {s.stuck_tracking_days} days after submission",
                    "status": o["status"]})
    for o in db.rows(conn, "SELECT number, status, failure_reason FROM orders WHERE status IN ('failed','submission_failed')"):
        out.append({"order": o["number"], "problem": o["failure_reason"] or "failed", "status": o["status"]})
    for r in db.rows(conn, "SELECT s.name, COUNT(*) AS n, SUM(o.status IN ('failed','submission_failed')) AS bad "
                           "FROM orders o JOIN order_items oi ON oi.order_id=o.id JOIN products p ON p.id=oi.product_id "
                           "JOIN suppliers s ON s.id=p.supplier_id WHERE o.paid_at IS NOT NULL GROUP BY s.id"):
        if r["n"] >= 5 and r["bad"] / r["n"] > 0.1:
            out.append({"order": None, "problem": f"supplier {r['name']} failure rate {r['bad']}/{r['n']}",
                        "status": "supplier"})
    return out
