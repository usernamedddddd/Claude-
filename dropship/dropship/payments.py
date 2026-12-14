"""Payments: Stripe Checkout (hosted page) + signed webhooks, or labelled test mode.

Stripe is the default provider (supported in 45+ countries). Swap by adding
another module with the same three functions.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import sqlite3
import time
from urllib.parse import urlencode

import httpx

from . import config, security


class PaymentError(RuntimeError):
    pass


def provider(conn: sqlite3.Connection) -> str:
    if security.get_credential(conn, "STRIPE_SECRET_KEY"):
        return "stripe"
    if config.settings.allow_test_payments:
        return "test"
    return "none"


def create_checkout(conn: sqlite3.Connection, order: dict, items: list[dict], store: dict,
                    transport: httpx.BaseTransport | None = None) -> dict:
    """Returns {"provider", "redirect_url", "ref"}."""
    p = provider(conn)
    if p == "none":
        raise PaymentError("No payment provider configured. Set STRIPE_SECRET_KEY.")
    base = config.settings.base_url.rstrip("/")
    if p == "test":
        return {"provider": "test", "ref": f"TEST-{order['number']}",
                "redirect_url": f"/s/{store['slug']}/order/{order['number']}"}
    form: list[tuple[str, str]] = [
        ("mode", "payment"),
        ("client_reference_id", order["number"]),
        ("metadata[order_number]", order["number"]),
        ("success_url", f"{base}/s/{store['slug']}/order/{order['number']}?paid=1"),
        ("cancel_url", f"{base}/s/{store['slug']}/cart"),
    ]
    for i, it in enumerate(items):
        form += [
            (f"line_items[{i}][quantity]", str(it["quantity"])),
            (f"line_items[{i}][price_data][currency]", store["currency"]),
            (f"line_items[{i}][price_data][unit_amount]", str(it["unit_price_cents"])),
            (f"line_items[{i}][price_data][product_data][name]", it["title"][:250]),
        ]
    if order["shipping_cents"]:
        n = len(items)
        form += [
            (f"line_items[{n}][quantity]", "1"),
            (f"line_items[{n}][price_data][currency]", store["currency"]),
            (f"line_items[{n}][price_data][unit_amount]", str(order["shipping_cents"])),
            (f"line_items[{n}][price_data][product_data][name]", "Shipping"),
        ]
    key = security.get_credential(conn, "STRIPE_SECRET_KEY")
    with httpx.Client(timeout=30, transport=transport) as c:
        r = c.post("https://api.stripe.com/v1/checkout/sessions", content=urlencode(form), auth=(key, ""),
                   headers={"Idempotency-Key": f"checkout-{order['number']}",
                            "Content-Type": "application/x-www-form-urlencoded"})
    if r.status_code != 200:
        raise PaymentError(f"Stripe error {r.status_code}: {r.json().get('error', {}).get('message', r.text[:200])}")
    s = r.json()
    return {"provider": "stripe", "ref": s["id"], "redirect_url": s["url"]}


def verify_stripe_signature(payload: bytes, header: str, secret: str, tolerance_s: int = 300,
                            now: float | None = None) -> dict:
    """Stripe-Signature: t=<unix>,v1=<hex hmac_sha256(secret, f"{t}.{payload}")>[,v1=...]"""
    if not header or not secret:
        raise PaymentError("missing signature or webhook secret")
    parts = [p.split("=", 1) for p in header.split(",") if "=" in p]
    ts = next((v for k, v in parts if k == "t"), None)
    sigs = [v for k, v in parts if k == "v1"]
    if not ts or not sigs:
        raise PaymentError("malformed Stripe-Signature header")
    try:
        ts_i = int(ts)
    except ValueError as e:
        raise PaymentError("bad timestamp") from e
    if abs((now or time.time()) - ts_i) > tolerance_s:
        raise PaymentError("signature timestamp outside tolerance")
    expected = hmac.new(secret.encode(), f"{ts}.".encode() + payload, hashlib.sha256).hexdigest()
    if not any(hmac.compare_digest(expected, s) for s in sigs):
        raise PaymentError("signature mismatch")
    return json.loads(payload)


def refund(conn: sqlite3.Connection, order: dict, amount_cents: int,
           transport: httpx.BaseTransport | None = None) -> str:
    """Issue a refund through the provider. Callers must hold an approved approval."""
    if order["payment_provider"] == "test":
        return f"TEST-REFUND-{order['number']}"
    if order["payment_provider"] == "shopify":
        from . import shopify
        try:
            return shopify.refund(conn, order, amount_cents)
        except shopify.ShopifyError as e:
            raise PaymentError(f"Shopify refund failed: {e}") from e
    if order["payment_provider"] != "stripe":
        raise PaymentError("order has no refundable payment")
    key = security.get_credential(conn, "STRIPE_SECRET_KEY")
    if not key:
        raise PaymentError("STRIPE_SECRET_KEY not configured")
    with httpx.Client(timeout=30, transport=transport) as c:
        s = c.get(f"https://api.stripe.com/v1/checkout/sessions/{order['payment_ref']}", auth=(key, ""))
        if s.status_code != 200:
            raise PaymentError(f"Stripe session lookup failed: {s.status_code}")
        pi = s.json().get("payment_intent")
        r = c.post("https://api.stripe.com/v1/refunds", auth=(key, ""),
                   data={"payment_intent": pi, "amount": str(amount_cents)},
                   headers={"Idempotency-Key": f"refund-{order['number']}-{amount_cents}-{order['refunded_cents']}"})
    if r.status_code != 200:
        raise PaymentError(f"Stripe refund failed: {r.status_code} {r.text[:200]}")
    return r.json()["id"]
