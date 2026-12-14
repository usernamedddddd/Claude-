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


# --- products ------------------------------------------------------------------------------

_transport: httpx.BaseTransport | None = None  # tests swap in a MockTransport


def _client(conn: sqlite3.Connection) -> Client:
    return client(conn, _transport)


def money(cents: int | None) -> str | None:
    return None if cents is None else f"{cents // 100}.{cents % 100:02d}"


def cents(amount: str | None) -> int:
    """Shopify money string -> integer cents, without float rounding."""
    from decimal import Decimal
    return int((Decimal(amount or "0") * 100).to_integral_value())


def sku(product_id: int) -> str:
    return f"DS-{product_id}"


PRODUCT_CREATE = """mutation($product: ProductCreateInput!, $media: [CreateMediaInput!]) {
  productCreate(product: $product, media: $media) {
    product { id variants(first: 1) { nodes { id } } }
    userErrors { field message }
  }
}"""

VARIANTS_UPDATE = """mutation($productId: ID!, $variants: [ProductVariantsBulkInput!]!) {
  productVariantsBulkUpdate(productId: $productId, variants: $variants) {
    productVariants { id }
    userErrors { field message }
  }
}"""


def push_listing(conn: sqlite3.Connection, listing_id: int) -> dict:
    """Create the listing in Shopify as a DRAFT product; the owner publishes it there."""
    import html
    import json
    l = db.row(conn, "SELECT l.*, p.image_url FROM listings l JOIN products p ON p.id=l.product_id WHERE l.id=?",
               listing_id)
    if l["shopify_product_id"]:
        return l
    bullets = json.loads(l["bullets"] or "[]")
    body = "".join(f"<p>{html.escape(par)}</p>" for par in l["description"].split("\n\n") if par.strip())
    if bullets:
        body += "<ul>" + "".join(f"<li>{html.escape(b)}</li>" for b in bullets) + "</ul>"
    c = _client(conn)
    media = [{"originalSource": l["image_url"], "mediaContentType": "IMAGE", "alt": l["title"]}] \
        if (l["image_url"] or "").startswith("https://") else []
    product = c.graphql(PRODUCT_CREATE, {
        "product": {"title": l["title"], "descriptionHtml": body, "status": "DRAFT",
                    "productType": l["collection"], "seo": {"title": l["seo_title"], "description": l["seo_description"]}},
        "media": media,
    })["productCreate"]["product"]
    pid, vid = product["id"], product["variants"]["nodes"][0]["id"]
    # Save ids before the second call so a failure there can't orphan the Shopify product.
    conn.execute("UPDATE listings SET shopify_product_id=?, shopify_variant_id=? WHERE id=?", (pid, vid, listing_id))
    c.graphql(VARIANTS_UPDATE, {"productId": pid, "variants": [{
        "id": vid, "price": money(l["price_cents"]), "compareAtPrice": money(l["compare_at_cents"]),
        "inventoryItem": {"sku": sku(l["product_id"]), "tracked": False}}]})
    return db.row(conn, "SELECT * FROM listings WHERE id=?", listing_id)


def update_price(conn: sqlite3.Connection, listing_id: int, price_cents: int) -> None:
    l = db.row(conn, "SELECT shopify_product_id, shopify_variant_id FROM listings WHERE id=?", listing_id)
    _client(conn).graphql(VARIANTS_UPDATE, {"productId": l["shopify_product_id"],
                                            "variants": [{"id": l["shopify_variant_id"], "price": money(price_cents)}]})
