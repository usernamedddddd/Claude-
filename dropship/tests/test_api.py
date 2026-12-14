import hashlib
import hmac
import json
import time

import pytest
from fastapi.testclient import TestClient

from conftest import SAMPLE
from dropship import app as app_mod, db, security

H = {"X-Requested-With": "dropship"}


@pytest.fixture
def client(conn):
    security.create_user(conn, "owner@example.com", "correct horse battery", "owner")
    security.create_user(conn, "viewer@example.com", "correct horse battery", "viewer")
    app_mod.login_limiter._hits.clear()
    app_mod.public_limiter._hits.clear()
    return TestClient(app_mod.create_app())


def login(c, who="owner"):
    r = c.post("/api/auth/login", json={"email": f"{who}@example.com", "password": "correct horse battery"}, headers=H)
    assert r.status_code == 200


def test_auth_csrf_and_roles(client):
    assert client.get("/api/overview").status_code == 401
    assert client.post("/api/auth/login", json={"email": "owner@example.com", "password": "nope nope nope"},
                       headers=H).status_code == 401
    assert client.post("/api/agents/ceo/run").status_code == 403  # no CSRF header
    login(client, "viewer")
    assert client.get("/api/overview").status_code == 200
    assert client.post("/api/agents/ceo/run", headers=H).status_code == 403
    assert client.post("/api/credentials", json={"name": "CJ_API_KEY", "value": "x"}, headers=H).status_code == 403


def test_end_to_end_store_checkout_and_approval(client, conn):
    login(client)
    r = client.post("/api/research/import-csv", headers=H,
                    json={"supplier_name": "Sample", "csv": SAMPLE.read_text()})
    assert r.json()["imported"] == 12
    opps = client.get("/api/research/opportunities").json()
    assert opps[0]["score"] >= opps[-1]["score"]
    store = client.post("/api/stores", headers=H, json={"name": "Kind Paws", "niche": "Pet supplies"}).json()
    lst = client.post(f"/api/stores/{store['id']}/listings", headers=H,
                      json={"product_id": opps[0]["id"], "publish": True}).json()
    # draft store hidden from the public, previewable by staff
    anon = TestClient(app_mod.create_app())
    assert anon.get(f"/s/{store['slug']}").status_code == 404
    assert client.get(f"/s/{store['slug']}").status_code == 200
    client.post(f"/api/stores/{store['id']}/status", headers=H, json={"value": "live"})
    page = anon.get(f"/s/{store['slug']}/p/{lst['slug']}")
    assert page.status_code == 200 and "application/ld+json" in page.text

    body = {"cart": [{"listing_id": lst["id"], "quantity": 1}], "email": "ana@example.com", "name": "Ana",
            "line1": "1 Main", "city": "Austin", "postal": "78701", "country": "US", "idempotency_key": "abcdefgh1"}
    r = anon.post(f"/api/store/{store['slug']}/checkout", json=body)
    assert r.status_code == 200 and r.json()["test_mode"] is True
    number = r.json()["order"]
    assert anon.post(f"/api/store/{store['slug']}/checkout", json=body).json()["order"] == number
    assert anon.get(f"/api/store/{store['slug']}/order", params={"number": number, "email": "x@example.com"}).status_code == 404
    st = anon.get(f"/api/store/{store['slug']}/order", params={"number": number, "email": "ana@example.com"}).json()
    assert st["status"] == "awaiting_approval"

    [a] = client.get("/api/approvals").json()
    r = client.post(f"/api/approvals/{a['id']}/decide", headers=H, json={"approve": True})
    assert r.json()["status"] == "executed"
    assert client.get("/api/overview").json()["finance"]["orders"] == 1
    assert "Revenue" in client.get("/api/finance/report/weekly").text
    audit = client.get("/api/audit").json()
    assert any(x["action"] == "approval.approved" for x in audit)


def test_storefront_escapes_html(client, conn, shop):
    conn.execute("UPDATE listings SET title='<script>alert(1)</script>' WHERE id=?", (shop["listings"][0]["id"],))
    html = client.get(f"/s/{shop['store']['slug']}").text
    assert "<script>alert(1)</script>" not in html and "&lt;script&gt;" in html


def test_checkout_refused_without_payment_provider(client, shop, monkeypatch):
    monkeypatch.setattr(app_mod.config.settings, "allow_test_payments", False)
    r = client.post(f"/api/store/{shop['store']['slug']}/checkout",
                    json={"cart": [{"listing_id": shop["listings"][0]["id"], "quantity": 1}], "email": "a@example.com",
                          "name": "A", "line1": "1", "city": "c", "postal": "1", "country": "US",
                          "idempotency_key": "zzzzzzzz1"})
    assert r.status_code == 503


def test_stripe_webhook(client, conn, shop):
    security.set_credential(conn, "STRIPE_WEBHOOK_SECRET", "whsec_1", "t")
    from dropship import orders
    o = orders.checkout(conn, shop["store"]["id"], [{"listing_id": shop["listings"][0]["id"], "quantity": 1}],
                        {"email": "a@example.com"}, {"name": "A", "line1": "1", "city": "c", "postal": "1", "country": "US"},
                        "webhook-key-1")
    conn.execute("UPDATE orders SET payment_provider='stripe', payment_ref='cs_9' WHERE id=?", (o["id"],))
    evt = json.dumps({"type": "checkout.session.completed", "data": {"object": {
        "id": "cs_9", "client_reference_id": o["number"], "payment_status": "paid", "amount_total": o["total_cents"]}}}).encode()
    assert client.post("/webhooks/stripe", content=evt, headers={"stripe-signature": "t=1,v1=bad"}).status_code == 400
    ts = int(time.time())
    sig = hmac.new(b"whsec_1", f"{ts}.".encode() + evt, hashlib.sha256).hexdigest()
    assert client.post("/webhooks/stripe", content=evt, headers={"stripe-signature": f"t={ts},v1={sig}"}).status_code == 200
    assert orders.get(conn, o["id"])["status"] == "awaiting_approval"


def test_ceo_cycle_runs_without_credentials(client, shop):
    login(client)
    r = client.post("/api/agents/ceo/run", headers=H).json()
    assert r["errors"] == []
    assert "approvals waiting" in r["briefing"]
    runs = client.get("/api/agents").json()
    assert all(a["last"] for a in runs)


def test_settings_only_known_keys(client):
    login(client)
    assert client.post("/api/settings", headers=H, json={"evil": 1}).status_code == 400
    assert client.post("/api/settings", headers=H, json={"hunt_keywords": "dog toy"}).status_code == 200
    s = client.get("/api/settings").json()
    assert s["settings"]["hunt_keywords"] == "dog toy" and s["credentials"]["CJ_API_KEY"] == "missing"
