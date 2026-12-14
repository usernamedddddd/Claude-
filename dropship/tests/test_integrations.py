import hashlib
import hmac
import json
import time
from urllib.parse import parse_qs

import httpx
import pytest

from conftest import ADDRESS
from dropship import db, orders, payments, research, security
from dropship.suppliers import NotConfigured
from dropship.suppliers.base import OrderLine, SupplierError, SupplierOrderRequest
from dropship.suppliers.cj import CJAdapter


def cj(handler):
    a = CJAdapter("key-123", transport=httpx.MockTransport(handler))
    a.min_interval_s = 0
    return a


def ok(data):
    return httpx.Response(200, json={"code": 200, "result": True, "message": "Success", "data": data})


def test_cj_requires_key():
    with pytest.raises(NotConfigured):
        CJAdapter(None)


def test_cj_auth_then_search_and_order():
    seen = []

    def handler(req: httpx.Request):
        seen.append(req)
        path = req.url.path
        if path.endswith("getAccessToken"):
            assert json.loads(req.content) == {"apiKey": "key-123"}
            return ok({"accessToken": "tok"})
        assert req.headers["CJ-Access-Token"] == "tok"
        if path.endswith("listV2"):
            return ok({"content": [{"productList": [{"pid": "P1", "productNameEn": "Dog Bowl", "sellPrice": "3.10 -- 4.00",
                                                    "listedNum": 12}]}]})
        if path.endswith("createOrderV2"):
            body = json.loads(req.content)
            assert body["payType"] == 3 and body["orderNumber"] == "D1" and body["products"] == [{"vid": "V1", "quantity": 2}]
            return ok({"orderId": "CJ-9"})
        raise AssertionError(path)

    a = cj(handler)
    [p] = a.search("dog")
    assert (p.external_id, p.cost_cents, p.competitor_count) == ("P1", 310, 12)
    r = a.create_order(SupplierOrderRequest("D1", [OrderLine("V1", 2)], "Ana", "1 Main", "Austin", "78701", "US"))
    assert r.supplier_order_ref == "CJ-9" and r.status == "created_unpaid"
    assert sum(1 for s in seen if s.url.path.endswith("getAccessToken")) == 1  # token reused


def test_cj_errors_surface():
    a = cj(lambda req: httpx.Response(200, json={"code": 1600001, "result": False, "message": "Invalid key"}))
    with pytest.raises(SupplierError, match="Invalid key"):
        a.search("x")
    b = cj(lambda req: httpx.Response(500, text="boom"))
    with pytest.raises(SupplierError, match="HTTP 500"):
        b.search("x")


def test_cj_order_submission_failure_marks_order(conn, shop, owner, monkeypatch):
    sid = research.ensure_supplier(conn, "CJdropshipping", "cjdropshipping")
    conn.execute("UPDATE products SET supplier_id=?, variant_id='V1'", (sid,))
    security.set_credential(conn, "CJ_API_KEY", "k", "test")

    class Broken:
        can_order = True
        def stock(self, vid): return 100
        def create_order(self, req): raise SupplierError("insufficient balance")

    monkeypatch.setattr(orders, "adapter_for", lambda c, p: Broken())
    o = orders.checkout(conn, shop["store"]["id"], [{"listing_id": shop["listings"][0]["id"], "quantity": 1}],
                        {"email": "a@example.com"}, ADDRESS, "key-cj-1")
    orders.mark_paid(conn, o["number"], "test", "T")
    a = db.row(conn, "SELECT id FROM approvals")
    res = orders.decide(conn, a["id"], True, owner)
    assert res["status"] == "failed"
    assert orders.get(conn, o["id"])["status"] == "submission_failed"
    orders.retry_submission(conn, o["id"], "op")
    assert db.row(conn, "SELECT COUNT(*) AS n FROM approvals WHERE status='pending'")["n"] == 1


def _sign(payload: bytes, secret: str, ts: int) -> str:
    sig = hmac.new(secret.encode(), f"{ts}.".encode() + payload, hashlib.sha256).hexdigest()
    return f"t={ts},v1={sig}"


def test_stripe_signature():
    body, secret, now = b'{"type":"x"}', "whsec_test", int(time.time())
    assert payments.verify_stripe_signature(body, _sign(body, secret, now), secret)["type"] == "x"
    with pytest.raises(payments.PaymentError, match="mismatch"):
        payments.verify_stripe_signature(body, _sign(body, "other", now), secret)
    with pytest.raises(payments.PaymentError, match="tolerance"):
        payments.verify_stripe_signature(body, _sign(body, secret, now - 3600), secret)
    with pytest.raises(payments.PaymentError):
        payments.verify_stripe_signature(body, "garbage", secret)


def test_stripe_checkout_request(conn, shop):
    security.set_credential(conn, "STRIPE_SECRET_KEY", "sk_test_x", "t")
    captured = {}

    def handler(req):
        captured["form"] = parse_qs(req.content.decode())
        captured["idem"] = req.headers.get("Idempotency-Key")
        return httpx.Response(200, json={"id": "cs_1", "url": "https://checkout.stripe.com/c/cs_1"})

    o = orders.checkout(conn, shop["store"]["id"], [{"listing_id": shop["listings"][0]["id"], "quantity": 2}],
                        {"email": "a@example.com"}, ADDRESS, "key-stripe-1")
    r = payments.create_checkout(conn, o, orders.items(conn, o["id"]), shop["store"], httpx.MockTransport(handler))
    assert r == {"provider": "stripe", "ref": "cs_1", "redirect_url": "https://checkout.stripe.com/c/cs_1"}
    f = captured["form"]
    assert f["client_reference_id"] == [o["number"]] and f["line_items[0][quantity]"] == ["2"]
    assert f["line_items[0][price_data][unit_amount]"] == [str(shop["listings"][0]["price_cents"])]
    assert captured["idem"] == f"checkout-{o['number']}"
