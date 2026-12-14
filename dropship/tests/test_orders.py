import time

import pytest

from conftest import ADDRESS
from dropship import db, finance, orders, support


def _order(conn, shop, key="k-000001", qty=1, email="ana@example.com"):
    l = shop["listings"][0]
    return orders.checkout(conn, shop["store"]["id"], [{"listing_id": l["id"], "quantity": qty}],
                           {"email": email, "name": "Ana"}, ADDRESS, key, "1.2.3.4")


def test_checkout_is_idempotent(conn, shop):
    a, b = _order(conn, shop), _order(conn, shop)
    assert a["id"] == b["id"]
    assert conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == 1
    assert a["total_cents"] == shop["listings"][0]["price_cents"]


@pytest.mark.parametrize("bad", [
    {"cart": [{"listing_id": 999, "quantity": 1}]},
    {"cart": [{"listing_id": "L", "quantity": 0}]},
    {"cart": [{"listing_id": "L", "quantity": 11}]},
    {"email": "nope"},
    {"address": {**ADDRESS, "country": "USA"}},
    {"address": {**ADDRESS, "line1": " "}},
])
def test_checkout_validation(conn, shop, bad):
    lid = shop["listings"][0]["id"]
    cart = [{**c, "listing_id": lid if c["listing_id"] == "L" else c["listing_id"]}
            for c in bad.get("cart", [{"listing_id": "L", "quantity": 1}])]
    with pytest.raises(orders.OrderError):
        orders.checkout(conn, shop["store"]["id"], cart, {"email": bad.get("email", "a@example.com")},
                        bad.get("address", ADDRESS), "key-xyz-1")


def test_unpublished_listing_cannot_be_bought(conn, shop):
    conn.execute("UPDATE listings SET status='draft'")
    with pytest.raises(orders.OrderError, match="not available"):
        _order(conn, shop)


def test_full_manual_fulfilment_flow(conn, shop, owner):
    o = _order(conn, shop)
    o = orders.mark_paid(conn, o["number"], "test", "TEST-1")
    assert o["status"] == "awaiting_approval"
    again = orders.mark_paid(conn, o["number"], "test", "TEST-1")  # duplicate webhook
    assert again["status"] == "awaiting_approval"
    appr = db.rows(conn, "SELECT * FROM approvals WHERE status='pending'")
    assert len(appr) == 1 and appr[0]["kind"] == "supplier_purchase"
    assert appr[0]["amount_cents"] == o["cogs_cents"] > 0

    with pytest.raises(PermissionError):
        orders.decide(conn, appr[0]["id"], True, {"email": "op@x.com", "role": "operator"})
    res = orders.decide(conn, appr[0]["id"], True, owner)
    assert res["status"] == "executed"
    o = orders.get(conn, o["id"])
    assert o["status"] == "awaiting_manual_fulfilment"  # CSV supplier: no ordering API
    with pytest.raises(orders.OrderError, match="already"):
        orders.decide(conn, appr[0]["id"], True, owner)

    orders.record_manual_submission(conn, o["id"], "ALI-123", "op@x.com")
    orders.set_tracking(conn, o["id"], "1Z999", "UPS", "op@x.com")
    orders.mark_delivered(conn, o["id"], "op@x.com")
    assert orders.get(conn, o["id"])["status"] == "delivered"
    with pytest.raises(orders.OrderError):
        orders.record_manual_submission(conn, o["id"], "again", "op")
    subjects = [r["subject"] for r in db.rows(conn, "SELECT subject FROM outbox ORDER BY id")]
    assert any("confirmed" in s for s in subjects) and any("shipped" in s for s in subjects)
    conn.execute("UPDATE orders SET delivered_at=? WHERE id=?", (time.time() - 20 * 86400, o["id"]))
    assert orders.complete_delivered(conn) == 1


def test_out_of_stock_fails_and_notifies(conn, shop):
    o = _order(conn, shop)
    conn.execute("UPDATE products SET stock=0")
    o = orders.mark_paid(conn, o["number"], "test", "T")
    assert o["status"] == "failed"
    assert db.row(conn, "SELECT * FROM notifications WHERE level='error'")
    assert not db.rows(conn, "SELECT * FROM approvals")


def test_refund_requires_approval_and_is_bounded(conn, shop, owner):
    o = orders.mark_paid(conn, _order(conn, shop)["number"], "test", "T")
    with pytest.raises(orders.OrderError):
        orders.request_refund(conn, o["id"], o["total_cents"] + 1, "too much", "op")
    aid = orders.request_refund(conn, o["id"], 500, "damaged", "cs-agent")
    assert orders.request_refund(conn, o["id"], 500, "dup", "cs-agent") is None  # one pending per order
    assert orders.get(conn, o["id"])["refunded_cents"] == 0
    res = orders.decide(conn, aid, True, owner)
    assert res["status"] == "executed" and res["result"].startswith("TEST-REFUND")
    assert orders.get(conn, o["id"])["refunded_cents"] == 500


def test_rejecting_purchase_leaves_order_waiting(conn, shop, owner):
    o = orders.mark_paid(conn, _order(conn, shop)["number"], "test", "T")
    a = db.row(conn, "SELECT id FROM approvals")
    orders.decide(conn, a["id"], False, owner)
    assert orders.get(conn, o["id"])["status"] == "awaiting_approval"


def test_fraud_flags(conn, shop):
    o = _order(conn, shop, email="x@mailinator.com", qty=6)
    assert o["fraud_score"] >= 50


def test_detect_stuck_orders(conn, shop):
    o = orders.mark_paid(conn, _order(conn, shop)["number"], "test", "T")
    conn.execute("UPDATE orders SET paid_at=? WHERE id=?", (time.time() - 3 * 86400, o["id"]))
    assert any("not submitted" in p["problem"] for p in orders.detect_problems(conn))


def test_finance_uses_recorded_numbers_only(conn, shop):
    assert finance.summary(conn, 30)["revenue_cents"] == 0
    o = orders.mark_paid(conn, _order(conn, shop, qty=2)["number"], "test", "T")
    m = finance.summary(conn, 30)
    assert m["orders"] == 1 and m["revenue_cents"] == o["total_cents"]
    assert m["gross_profit_cents"] == o["total_cents"] - o["cogs_cents"]
    assert "No paid orders" not in finance.report(conn, "daily")


def test_support_reveals_order_only_to_matching_email(conn, shop):
    o = _order(conn, shop)
    r = support.open_ticket(conn, shop["store"]["id"], "ana@example.com", "Where is it?", f"Status of {o['number']}?")
    assert o["number"] in r["auto_reply"]
    r2 = support.open_ticket(conn, shop["store"]["id"], "eve@example.com", "Hi", f"Status of {o['number']}?")
    assert r2["auto_reply"] is None
    draft = db.row(conn, "SELECT body FROM ticket_messages WHERE ticket_id=? AND is_draft=1", r2["ticket_id"])
    assert o["number"] not in draft["body"]
    assert support.lookup_order(conn, o["number"], "eve@example.com") is None
