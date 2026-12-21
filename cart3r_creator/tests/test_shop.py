"""Image pack shop: 18+ gate, Venmo orders, admin status updates."""
import os
from urllib.parse import parse_qs, urlparse

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.main import app
from app.models.base import SessionLocal
from app.models.order import Order
from app.routers import auth
from app.services import shop

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


@pytest.fixture()
def client():
    os.chdir(ROOT)
    with TestClient(app) as c:
        yield c


def _enter(client):
    r = client.post("/shop/age", data={"ref": "TikTok"}, follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/shop?ref=tiktok"


def test_age_gate_blocks_shop_and_orders(client):
    r = client.get("/shop")
    assert "Adults only" in r.text and "Pack One" not in r.text
    assert client.post("/api/orders", json={"pack_key": "pack1", "contact": "me@x.com"}).status_code == 403


def test_order_flow(client):
    _enter(client)
    page = client.get("/shop?ref=tiktok").text
    assert "Pack One" in page and "$15.00" in page and "No price" not in page

    assert client.post("/api/orders", json={"pack_key": "nope", "contact": "me@x.com"}).status_code == 400
    assert client.post("/api/orders", json={"pack_key": "pack1", "contact": " "}).status_code == 400

    r = client.post("/api/orders", json={"pack_key": "pack1", "contact": "@buyer", "ref": "tiktok"})
    assert r.status_code == 200
    url = r.json()["order_url"]
    db = SessionLocal()
    try:
        order = db.scalar(select(Order).where(Order.token == url.rsplit("/", 1)[1]))
        assert (order.price, order.contact, order.ref, order.status) == ("15.00", "@buyer", "tiktok", "pending")
        q = parse_qs(urlparse(shop.venmo_link(order)).query)
        assert q == {"txn": ["pay"], "recipients": ["creator-test"], "amount": ["15.00"], "note": [order.code]}
        oid = order.id
    finally:
        db.close()

    page = client.get(url).text
    assert order.code in page and "Pay $15.00 on Venmo" in page
    assert client.get("/orders/not-a-real-token").status_code == 404

    # Admin only
    assert client.post(f"/api/admin/orders/{oid}/paid").status_code == 401
    auth._FAILED.clear()
    client.post("/login", data={"username": "admin", "password": "testpass"})
    dash = client.get("/admin").text
    assert order.code in dash and "@buyer" in dash and "shop?ref=tiktok" in dash
    assert client.post(f"/api/admin/orders/{oid}/bogus").status_code == 400
    assert client.post(f"/api/admin/orders/{oid}/paid").json()["status"] == "paid"
    assert "on its way" in client.get(url).text
    assert client.post(f"/api/admin/orders/{oid}/sent").json()["status"] == "sent"
    assert "was sent to" in client.get(url).text
    assert "$15.00" in client.get("/admin").text  # sales by source


def test_pending_order_limit_per_ip():
    db = SessionLocal()
    try:
        for _ in range(shop.MAX_PENDING_PER_IP_PER_HOUR):
            shop.create_order(db, "pack1", contact="@xyz", ip="9.9.9.9")
        with pytest.raises(ValueError, match="Too many unpaid"):
            shop.create_order(db, "pack1", contact="@xyz", ip="9.9.9.9")
    finally:
        db.close()


def test_pack_price_validation():
    assert shop.pack_price({"price": "9.5"}) == "9.50"
    for bad in ({}, {"price": "free"}, {"price": "0"}, {"price": "-3"}):
        with pytest.raises(ValueError):
            shop.pack_price(bad)
