"""Shopify back-office integration (GraphQL Admin API).

Shopify hosts the storefront, checkout and payments. This module pushes approved listings to
Shopify as draft products, imports paid Shopify orders into the approval workflow, and sends
tracking, refunds and price changes back.

Auth: a custom app's Admin API access token (SHOPIFY_ACCESS_TOKEN), or a Dev Dashboard app's
client id/secret exchanged with the client-credentials grant. Webhooks are signed with the
app's client secret (SHOPIFY_CLIENT_SECRET).

Read queries were run against a live shop and mutations matched to its Admin API schema
(2026-12); tests use recorded responses. Run `dropship shopify-check` against your shop before
going live.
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
        # shortcut: one httpx client per Client, closed by GC; share one if sync volume grows.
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


PRODUCT_VARIANT = "query($id: ID!) { product(id: $id) { variants(first: 1) { nodes { id } } } }"


def push_listing(conn: sqlite3.Connection, listing_id: int) -> dict:
    """Create the listing in Shopify as a DRAFT product; the owner publishes it there.

    Resumable: shopify_product_id is saved once the product exists, shopify_variant_id once price
    and SKU are set, so calling this again after a failure finishes the job without a duplicate.
    """
    l = db.row(conn, "SELECT l.*, p.image_url FROM listings l JOIN products p ON p.id=l.product_id WHERE l.id=?",
               listing_id)
    if l["shopify_variant_id"]:
        return l
    c = _client(conn)
    if l["shopify_product_id"]:
        pid = l["shopify_product_id"]
        vid = c.graphql(PRODUCT_VARIANT, {"id": pid})["product"]["variants"]["nodes"][0]["id"]
    else:
        pid, vid = _create_product(conn, c, l)
    c.graphql(VARIANTS_UPDATE, {"productId": pid, "variants": [{
        "id": vid, "price": money(l["price_cents"]), "compareAtPrice": money(l["compare_at_cents"]),
        "inventoryItem": {"sku": sku(l["product_id"]), "tracked": False}}]})
    conn.execute("UPDATE listings SET shopify_variant_id=? WHERE id=?", (vid, listing_id))
    return db.row(conn, "SELECT * FROM listings WHERE id=?", listing_id)


def _create_product(conn: sqlite3.Connection, c: Client, l: dict) -> tuple[str, str]:
    import html
    import json
    bullets = json.loads(l["bullets"] or "[]")
    body = "".join(f"<p>{html.escape(par)}</p>" for par in l["description"].split("\n\n") if par.strip())
    if bullets:
        body += "<ul>" + "".join(f"<li>{html.escape(b)}</li>" for b in bullets) + "</ul>"
    media = [{"originalSource": l["image_url"], "mediaContentType": "IMAGE", "alt": l["title"]}] \
        if (l["image_url"] or "").startswith("https://") else []
    product = c.graphql(PRODUCT_CREATE, {
        "product": {"title": l["title"], "descriptionHtml": body, "status": "DRAFT",
                    "productType": l["collection"], "seo": {"title": l["seo_title"], "description": l["seo_description"]}},
        "media": media,
    })["productCreate"]["product"]
    # Saved before price/SKU are set, so a failure there leaves a retryable listing, not an orphan.
    conn.execute("UPDATE listings SET shopify_product_id=? WHERE id=?", (product["id"], l["id"]))
    return product["id"], product["variants"]["nodes"][0]["id"]


def update_price(conn: sqlite3.Connection, listing_id: int, price_cents: int) -> None:
    l = db.row(conn, "SELECT shopify_product_id, shopify_variant_id FROM listings WHERE id=?", listing_id)
    _client(conn).graphql(VARIANTS_UPDATE, {"productId": l["shopify_product_id"],
                                            "variants": [{"id": l["shopify_variant_id"], "price": money(price_cents)}]})


# --- orders --------------------------------------------------------------------------------

ORDER_FIELDS = """id name email displayFinancialStatus
  subtotalPriceSet { shopMoney { amount } } totalShippingPriceSet { shopMoney { amount } }
  totalTaxSet { shopMoney { amount } } totalPriceSet { shopMoney { amount } }
  shippingAddress { name address1 address2 city provinceCode zip countryCodeV2 phone }
  lineItems(first: 50) { nodes { sku title quantity originalUnitPriceSet { shopMoney { amount } } } }"""

ORDER_QUERY = f"query($id: ID!) {{ order(id: $id) {{ {ORDER_FIELDS} }} }}"
ORDERS_QUERY = f"""query($query: String!, $after: String) {{
  orders(first: 50, after: $after, sortKey: UPDATED_AT, query: $query) {{
    nodes {{ {ORDER_FIELDS} }} pageInfo {{ hasNextPage endCursor }} }}
}}"""


def _amount(node: dict, key: str) -> int:
    return cents(((node.get(key) or {}).get("shopMoney") or {}).get("amount"))


def import_order(conn: sqlite3.Connection, node: dict) -> dict | None:
    """Bring one paid Shopify order into the approval workflow. Idempotent per Shopify order id.

    Returns the local order, or None when the order is unpaid or has none of our products.
    """
    from . import orders
    gid, name = node["id"], node.get("name") or node["id"]
    if node.get("displayFinancialStatus") != "PAID":
        return None
    key = f"shopify:{gid}"
    existing = db.row(conn, "SELECT * FROM orders WHERE idempotency_key=?", key)
    if existing:
        return existing
    store = db.row(conn, "SELECT * FROM stores WHERE platform='shopify' ORDER BY id LIMIT 1")
    if not store:
        raise ShopifyError("no Shopify store set up in Dropship OS")
    matched, unmatched = [], []
    for li in node["lineItems"]["nodes"]:
        m = re.fullmatch(r"DS-(\d+)", li.get("sku") or "")
        l = m and db.row(conn, "SELECT l.*, p.cost_cents, p.shipping_cents AS p_ship FROM listings l "
                               "JOIN products p ON p.id=l.product_id WHERE l.store_id=? AND l.product_id=?",
                          store["id"], int(m.group(1)))
        if l:
            matched.append((l, li))
        else:
            unmatched.append(f"{li.get('title')} x{li.get('quantity')}")
    if not matched:
        flag = f"shopify_skip:{gid}"
        if not db.get_setting(conn, flag):
            db.set_setting(conn, flag, "1")
            db.notify(conn, "info", "shopify", f"Shopify order {name} has no Dropship OS products; fulfil it in Shopify")
        return None
    a = node.get("shippingAddress") or {}
    email = (node.get("email") or "").strip().lower() or f"no-email+{gid.rsplit('/', 1)[-1]}@shopify.invalid"
    now = time.time()
    with db.tx(conn):
        if db.row(conn, "SELECT 1 FROM orders WHERE idempotency_key=?", key):  # webhook and poll raced
            return db.row(conn, "SELECT * FROM orders WHERE idempotency_key=?", key)
        cust = db.row(conn, "SELECT id FROM customers WHERE email=?", email)
        cid = cust["id"] if cust else conn.execute(
            "INSERT INTO customers(email, name, created_at) VALUES (?,?,?)",
            (email, (a.get("name") or "")[:100], now)).lastrowid
        number = "S" + re.sub(r"[^A-Za-z0-9-]", "", name)[:20]
        if db.row(conn, "SELECT 1 FROM orders WHERE number=?", number):
            number = f"{number}-{gid.rsplit('/', 1)[-1]}"
        oid = conn.execute(
            "INSERT INTO orders(number, store_id, customer_id, idempotency_key, status, subtotal_cents, shipping_cents, "
            "tax_cents, total_cents, ship_name, ship_line1, ship_line2, ship_city, ship_region, ship_postal, ship_country, "
            "ship_phone, fraud_score, fraud_reasons, created_at, updated_at) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (number, store["id"], cid, key, "pending_payment", _amount(node, "subtotalPriceSet"),
             _amount(node, "totalShippingPriceSet"), _amount(node, "totalTaxSet"), _amount(node, "totalPriceSet"),
             (a.get("name") or "")[:100], (a.get("address1") or "")[:200], (a.get("address2") or "")[:200],
             (a.get("city") or "")[:100], (a.get("provinceCode") or "")[:100], (a.get("zip") or "")[:20],
             (a.get("countryCodeV2") or "")[:2], (a.get("phone") or "")[:30], 0, "[]", now, now),
        ).lastrowid
        for l, li in matched:
            conn.execute(
                "INSERT INTO order_items(order_id, listing_id, product_id, title, quantity, unit_price_cents, "
                "unit_cost_cents, unit_shipping_cents) VALUES (?,?,?,?,?,?,?,?)",
                (oid, l["id"], l["product_id"], l["title"], int(li["quantity"]),
                 cents(li["originalUnitPriceSet"]["shopMoney"]["amount"]), l["cost_cents"], l["p_ship"] or 0))
        note = f"imported from Shopify {name}" + (f"; not ours: {', '.join(unmatched)}" if unmatched else "")
        conn.execute("INSERT INTO order_events(order_id, at, status, note) VALUES (?,?,?,?)",
                     (oid, now, "pending_payment", note))
        if unmatched:
            db.notify(conn, "warning", "shopify",
                      f"Order {number}: fulfil these lines in Shopify yourself: {', '.join(unmatched)}")
    return orders.mark_paid(conn, number, "shopify", gid)


def fetch_order(conn: sqlite3.Connection, gid: str) -> dict | None:
    return _client(conn).graphql(ORDER_QUERY, {"id": gid}).get("order")


def sync_orders(conn: sqlite3.Connection) -> list[str]:
    """Safety net for missed webhooks: import paid orders updated since the last run (first run: 3 days)."""
    import datetime as dt
    started = dt.datetime.now(dt.timezone.utc)
    since = db.get_setting(conn, "shopify_synced_at") or \
        (started - dt.timedelta(days=3)).strftime("%Y-%m-%dT%H:%M:%SZ")
    c, nodes, after = _client(conn), [], None
    for _ in range(100):  # 5,000 orders per run at most; the rest come next run
        page = c.graphql(ORDERS_QUERY, {"query": f"financial_status:paid updated_at:>'{since}'", "after": after})["orders"]
        nodes += page["nodes"]
        info = page.get("pageInfo") or {}
        if not info.get("hasNextPage"):
            break
        after = info["endCursor"]
    else:
        started = None  # stopped early: keep the old window so the rest are fetched next run
    log = []
    for n in nodes:
        known = db.row(conn, "SELECT 1 FROM orders WHERE idempotency_key=?", f"shopify:{n['id']}")
        o = import_order(conn, n)
        if o and not known:
            log.append(f"{o['number']} imported")
    # Next window starts 5 minutes early: imports are idempotent, so overlap is harmless.
    if started:
        db.set_setting(conn, "shopify_synced_at", (started - dt.timedelta(minutes=5)).strftime("%Y-%m-%dT%H:%M:%SZ"))
    return log


# --- fulfillment and refunds -----------------------------------------------------------------

FULFILLMENT_ORDERS = """query($id: ID!) { order(id: $id) { fulfillmentOrders(first: 10) { nodes {
  id status lineItems(first: 50) { nodes { id remainingQuantity lineItem { sku } } } } } } }"""

FULFILLMENT_CREATE = """mutation($fulfillment: FulfillmentInput!) {
  fulfillmentCreate(fulfillment: $fulfillment) { fulfillment { id } userErrors { field message } }
}"""


def push_tracking(conn: sqlite3.Connection, order: dict) -> str:
    """Fulfil our lines of a Shopify order with tracking; Shopify emails the customer."""
    c = _client(conn)
    fos = c.graphql(FULFILLMENT_ORDERS, {"id": order["payment_ref"]})["order"]["fulfillmentOrders"]["nodes"]
    groups = []
    for fo in fos:
        if fo["status"] not in ("OPEN", "IN_PROGRESS"):
            continue
        lines = [{"id": li["id"], "quantity": li["remainingQuantity"]} for li in fo["lineItems"]["nodes"]
                 if li["remainingQuantity"] > 0 and re.fullmatch(r"DS-\d+", (li.get("lineItem") or {}).get("sku") or "")]
        if lines:
            groups.append({"fulfillmentOrderId": fo["id"], "fulfillmentOrderLineItems": lines})
    if not groups:
        raise ShopifyError("no open Shopify fulfillment order lines for our products")
    tracking = {"number": order["tracking_number"]}
    if order.get("carrier"):
        tracking["company"] = order["carrier"]
    fid = c.graphql(FULFILLMENT_CREATE, {"fulfillment": {
        "lineItemsByFulfillmentOrder": groups, "trackingInfo": tracking, "notifyCustomer": True,
    }})["fulfillmentCreate"]["fulfillment"]["id"]
    conn.execute("UPDATE orders SET shopify_fulfillment_id=? WHERE id=?", (fid, order["id"]))
    return fid


def try_push_tracking(conn: sqlite3.Connection, order: dict) -> bool:
    try:
        push_tracking(conn, order)
        return True
    except ShopifyError as e:
        db.notify(conn, "error", "shopify", f"Order {order['number']}: tracking {order['tracking_number']} "
                                            f"not sent to Shopify ({e}); will retry")
        return False


def retry_tracking(conn: sqlite3.Connection) -> int:
    pending = db.rows(conn, "SELECT * FROM orders WHERE payment_provider='shopify' AND tracking_number IS NOT NULL "
                            "AND shopify_fulfillment_id IS NULL AND status IN ('shipped','delivered','completed')")
    return sum(try_push_tracking(conn, o) for o in pending)


TRANSACTIONS = """query($id: ID!) { order(id: $id) { transactions { id kind status gateway } } }"""

# Since API 2026-04 refundCreate requires an idempotency key (checked against the live schema).
REFUND_CREATE = """mutation($input: RefundInput!, $key: String!) {
  refundCreate(input: $input) @idempotent(key: $key) { refund { id } userErrors { field message } }
}"""


def refund(conn: sqlite3.Connection, order: dict, amount_cents: int) -> str:
    """Refund against the order's captured payment. Callers must hold an approved approval."""
    c = _client(conn)
    txs = c.graphql(TRANSACTIONS, {"id": order["payment_ref"]})["order"]["transactions"]
    parent = next((t for t in txs if t["kind"] in ("SALE", "CAPTURE") and t["status"] == "SUCCESS"), None)
    if not parent:
        raise ShopifyError(f"order {order['number']} has no captured payment in Shopify")
    # Same order, amount and prior refunds -> same key, so a retried request can't refund twice.
    key = f"refund-{order['number']}-{amount_cents}-{order['refunded_cents']}"
    return c.graphql(REFUND_CREATE, {"key": key, "input": {
        "orderId": order["payment_ref"], "notify": True,
        "transactions": [{"orderId": order["payment_ref"], "parentId": parent["id"], "amount": money(amount_cents),
                          "gateway": parent["gateway"], "kind": "REFUND"}],
    }})["refundCreate"]["refund"]["id"]
