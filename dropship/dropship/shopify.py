"""Shopify back-office integration (GraphQL Admin API).

Shopify hosts the storefront, checkout and payments. This module pushes approved listings to
Shopify as draft products, imports paid Shopify orders into the approval workflow, and sends
tracking, refunds and price changes back.

Auth: a custom app's Admin API access token (SHOPIFY_ACCESS_TOKEN), or a Dev Dashboard app's
client id/secret exchanged with the client-credentials grant. Webhooks are signed with the
app's client secret (SHOPIFY_CLIENT_SECRET).

Written without network access to Shopify: query shapes follow the GraphQL Admin API docs and
are checked against recorded responses in tests. Run `dropship shopify-check` against the real
shop before going live.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import re
import sqlite3
import time

import httpx

from . import db, security

DEFAULT_API_VERSION = "2026-10"
SHOP_RE = re.compile(r"^[a-z0-9][a-z0-9-]*\.myshopify\.com$")
_TOKENS: dict[str, tuple[str, float]] = {}  # shop -> (client-credentials token, expiry)


class ShopifyError(RuntimeError):
    pass


def valid_shop(domain: str) -> bool:
    return bool(SHOP_RE.match(domain or ""))


def verify_webhook(body: bytes, hmac_b64: str, secret: str) -> bool:
    """X-Shopify-Hmac-Sha256 is base64(HMAC-SHA256(secret, raw body))."""
    if not hmac_b64 or not secret:
        return False
    expected = base64.b64encode(hmac.new(secret.encode(), body, hashlib.sha256).digest()).decode()
    return hmac.compare_digest(expected, hmac_b64)


def configured(conn: sqlite3.Connection) -> bool:
    return bool(db.get_setting(conn, "shopify_shop"))


class Client:
    def __init__(self, shop: str, version: str, token: str | None, client_id: str | None,
                 client_secret: str | None, transport: httpx.BaseTransport | None = None):
        self.shop, self.version = shop, version
        self._token, self._cid, self._csec = token, client_id, client_secret
        self._http = httpx.Client(timeout=30, transport=transport)

    def _access_token(self) -> str:
        if self._token:
            return self._token
        cached = _TOKENS.get(self.shop)
        if cached and cached[1] > time.time() + 60:
            return cached[0]
        r = self._http.post(f"https://{self.shop}/admin/oauth/access_token",
                            data={"grant_type": "client_credentials", "client_id": self._cid,
                                  "client_secret": self._csec})
        if r.status_code != 200 or "access_token" not in r.json():
            raise ShopifyError(f"token exchange failed: HTTP {r.status_code} {r.text[:200]}")
        body = r.json()
        _TOKENS[self.shop] = (body["access_token"], time.time() + int(body.get("expires_in", 3600)))
        return body["access_token"]

    def graphql(self, query: str, variables: dict | None = None) -> dict:
        """Run a query; raise ShopifyError on HTTP, GraphQL or mutation userErrors."""
        try:
            r = self._http.post(f"https://{self.shop}/admin/api/{self.version}/graphql.json",
                                json={"query": query, "variables": variables or {}},
                                headers={"X-Shopify-Access-Token": self._access_token()})
        except httpx.HTTPError as e:
            raise ShopifyError(f"Shopify unreachable: {e}") from e
        if r.status_code != 200:
            raise ShopifyError(f"Shopify HTTP {r.status_code}: {r.text[:200]}")
        body = r.json()
        if body.get("errors"):
            raise ShopifyError("; ".join(e.get("message", str(e)) for e in body["errors"]))
        data = body.get("data") or {}
        for v in data.values():
            if isinstance(v, dict) and v.get("userErrors"):
                raise ShopifyError("; ".join(e["message"] for e in v["userErrors"]))
        return data


def client(conn: sqlite3.Connection, transport: httpx.BaseTransport | None = None) -> Client:
    shop = db.get_setting(conn, "shopify_shop")
    if not shop:
        raise ShopifyError("Shopify not configured: set shopify_shop in Settings")
    if not valid_shop(shop):
        raise ShopifyError(f"invalid shopify_shop {shop!r}: expected name.myshopify.com")
    token = security.get_credential(conn, "SHOPIFY_ACCESS_TOKEN")
    cid = security.get_credential(conn, "SHOPIFY_CLIENT_ID")
    csec = security.get_credential(conn, "SHOPIFY_CLIENT_SECRET")
    if not token and not (cid and csec):
        raise ShopifyError("set SHOPIFY_ACCESS_TOKEN, or SHOPIFY_CLIENT_ID and SHOPIFY_CLIENT_SECRET")
    version = db.get_setting(conn, "shopify_api_version") or DEFAULT_API_VERSION
    return Client(shop, version, token, cid, csec, transport)
