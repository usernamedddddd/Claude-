"""Conversion features: web checkout, claim codes, bot-only endpoints, PWA, Stripe basil payloads."""
import os
import sqlite3
import subprocess
import sys
import tempfile

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.main import app
from app.models.base import SessionLocal, init_db
from app.models.subscriber import Subscriber
from app.routers import auth
from app.services import membership, payments
from app.services.webhooks import process_stripe_event

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


@pytest.fixture(scope="module")
def client():
    os.chdir(ROOT)  # templates/static are relative paths
    with TestClient(app) as c:
        yield c


def _event(evt_id, typ, obj):
    return {"id": evt_id, "type": typ, "data": {"object": obj}}


def _web_checkout(sid, code):
    return _event(
        f"evt_{sid}",
        "checkout.session.completed",
        {
            "mode": "subscription",
            "subscription": sid,
            "customer": f"cus_{sid}",
            "customer_details": {"email": "buyer@example.com"},
            "metadata": {"plan_key": "vip", "source": "web", "ref": "tiktok", "claim_code": code},
        },
    )


def test_web_purchase_claim_flow():
    init_db()
    db = SessionLocal()
    try:
        process_stripe_event(db, _web_checkout("sub_web1", "CODE123abc"))
        row = db.scalar(select(Subscriber).where(Subscriber.stripe_subscription_id == "sub_web1"))
        assert (row.source, row.ref, row.email, row.discord_user_id) == ("web", "tiktok", "buyer@example.com", None)

        ok, _ = membership.claim(db, "CODE123abc", telegram_user_id="555")
        assert ok
        ok, _ = membership.claim(db, "CODE123abc", discord_user_id="777")
        assert ok  # same buyer may link both platforms
        ok, msg = membership.claim(db, "CODE123abc", telegram_user_id="666")
        assert not ok and "different Telegram" in msg
        ok, _ = membership.claim(db, "nope", telegram_user_id="555")
        assert not ok
        db.refresh(row)
        assert (row.telegram_user_id, row.discord_user_id) == ("555", "777")
    finally:
        db.close()


def test_claim_refused_when_not_active():
    init_db()
    db = SessionLocal()
    try:
        process_stripe_event(db, _web_checkout("sub_web2", "CODEcancel"))
        process_stripe_event(db, _event("evt_del2", "customer.subscription.deleted", {"id": "sub_web2"}))
        ok, msg = membership.claim(db, "CODEcancel", discord_user_id="1")
        assert not ok and "canceled" in msg
    finally:
        db.close()


def test_basil_invoice_and_period_fields():
    """Stripe API 2025-03-31.basil moved invoice.subscription and current_period_end."""
    init_db()
    db = SessionLocal()
    try:
        process_stripe_event(db, _web_checkout("sub_basil", "CODEbasil"))
        process_stripe_event(
            db,
            _event(
                "evt_fail_basil",
                "invoice.payment_failed",
                {"id": "in_1", "amount_due": 1500, "parent": {"subscription_details": {"subscription": "sub_basil"}}},
            ),
        )
        row = db.scalar(select(Subscriber).where(Subscriber.stripe_subscription_id == "sub_basil"))
        assert row.status == "past_due"

        process_stripe_event(
            db,
            _event(
                "evt_upd_basil",
                "customer.subscription.updated",
                {"id": "sub_basil", "status": "active", "items": {"data": [{"current_period_end": 1900000000}]}},
            ),
        )
        db.refresh(row)
        assert row.status == "active"
        assert int(row.current_period_end.timestamp()) == 1900000000
    finally:
        db.close()


def test_create_checkout_sends_trial_ref_and_claim(monkeypatch):
    captured = {}

    class FakeSession:
        url = "https://checkout.stripe.test/x"

    def fake_create(**kwargs):
        captured.update(kwargs)
        return FakeSession()

    monkeypatch.setattr(payments.stripe, "api_key", "sk_test_x")
    monkeypatch.setattr(payments.stripe.checkout.Session, "create", staticmethod(fake_create))
    url = payments.create_checkout("vip", source="web", ref=" TikTok!! ")
    assert url == FakeSession.url
    meta = captured["metadata"]
    assert meta["ref"] == "tiktok" and meta["source"] == "web" and len(meta["claim_code"]) == 10
    assert captured["subscription_data"]["trial_period_days"] == 7
    assert captured["allow_promotion_codes"] is True


def test_bot_endpoints_require_secret(client):
    body = {"telegram_user_id": "42"}
    assert client.post("/api/portal", json=body).status_code == 403
    assert client.post("/api/portal", json=body, headers={"X-Bot-Secret": "wrong"}).status_code == 403
    assert client.post("/api/portal", json=body, headers={"X-Bot-Secret": "bot-secret"}).status_code == 404
    assert client.post("/api/checkout", json={"plan_key": "vip", "telegram_user_id": "1"}).status_code == 403


def test_web_checkout_reports_missing_stripe(client):
    r = client.post("/api/checkout/web", json={"plan_key": "vip"})
    assert r.status_code == 400 and "Stripe is not configured" in r.json()["detail"]


def test_join_page_and_pwa(client):
    r = client.get("/join?ref=TikTok")
    assert r.status_code == 200
    html = r.text
    assert "Start 7-day free trial" in html and "Subscribe to Supporter" in html
    assert "https://t.me/cart3r_test_bot?start=vip" in html
    assert 'rel="manifest"' in html and "apple-touch-icon" in html
    assert '"tiktok"' in html
    assert client.get("/", follow_redirects=False).headers["location"] == "/shop"  # packs configured
    m = client.get("/manifest.webmanifest").json()
    assert m["display"] == "standalone"
    for icon in m["icons"]:
        assert client.get(icon["src"]).status_code == 200
    assert "serviceWorker" not in client.get("/sw.js").text  # it's the worker itself
    assert client.get("/static/icons/apple-touch-icon.png").status_code == 200


def test_success_page_without_session(client):
    r = client.get("/checkout/success")
    assert r.status_code == 200 and "Payment received" in r.text


def test_login_rate_limit(client):
    auth._FAILED.clear()
    for _ in range(auth.MAX_FAILS):
        assert client.post("/login", data={"username": "admin", "password": "bad"}).status_code == 401
    r = client.post("/login", data={"username": "admin", "password": "testpass"})
    assert r.status_code == 429
    auth._FAILED.clear()
    r = client.post("/login", data={"username": "admin", "password": "testpass"}, follow_redirects=False)
    assert r.status_code == 303
    dash = client.get("/admin")
    assert dash.status_code == 200 and "Share kit" in dash.text and "join?ref=tiktok" in dash.text


def test_existing_v2_database_gets_new_columns():
    path = os.path.join(tempfile.mkdtemp(), "old.db")
    con = sqlite3.connect(path)
    con.execute(
        "CREATE TABLE subscribers (id INTEGER PRIMARY KEY, discord_user_id VARCHAR(32), telegram_user_id VARCHAR(32),"
        " display_name VARCHAR(128), email VARCHAR(255), plan_key VARCHAR(64), stripe_customer_id VARCHAR(128),"
        " stripe_subscription_id VARCHAR(128), status VARCHAR(32), current_period_end DATETIME, cancel_at DATETIME,"
        " canceled_at DATETIME, source VARCHAR(32), notes TEXT, created_at DATETIME, updated_at DATETIME)"
    )
    con.execute("INSERT INTO subscribers (plan_key, status, source) VALUES ('vip', 'active', 'discord')")
    con.commit()
    con.close()
    env = {**os.environ, "DATABASE_URL": f"sqlite:///{path}"}
    subprocess.run(
        [sys.executable, "-c", "from app.models.base import init_db; init_db(); init_db()"],
        cwd=ROOT, env=env, check=True,
    )
    con = sqlite3.connect(path)
    cols = {r[1] for r in con.execute("PRAGMA table_info(subscribers)")}
    assert {"ref", "claim_code", "telegram_access"} <= cols
    assert con.execute("SELECT telegram_access FROM subscribers").fetchone()[0] == 0
    con.close()
