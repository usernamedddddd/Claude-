import base64
import hashlib
import hmac
import json

import httpx
import pytest

from dropship import db, security, shopify

SHOP = "kind-paws.myshopify.com"


def gql(data):
    return httpx.Response(200, json={"data": data})


@pytest.fixture
def configured(conn):
    db.set_setting(conn, "shopify_shop", SHOP)
    security.set_credential(conn, "SHOPIFY_ACCESS_TOKEN", "shpat_test", "test")
    security.set_credential(conn, "SHOPIFY_CLIENT_SECRET", "secret", "test")
    return conn


# --- Task 1: client -------------------------------------------------------------------


def test_graphql_sends_token_to_versioned_endpoint(configured):
    seen = {}

    def handler(req):
        seen["url"] = str(req.url)
        seen["token"] = req.headers.get("X-Shopify-Access-Token")
        seen["body"] = json.loads(req.content)
        return gql({"shop": {"name": "Kind Paws"}})

    c = shopify.client(configured, httpx.MockTransport(handler))
    assert c.graphql("{ shop { name } }", {"a": 1}) == {"shop": {"name": "Kind Paws"}}
    assert seen["url"] == f"https://{SHOP}/admin/api/2026-10/graphql.json"
    assert seen["token"] == "shpat_test"
    assert seen["body"] == {"query": "{ shop { name } }", "variables": {"a": 1}}


def test_client_credentials_exchange_when_no_token(conn):
    db.set_setting(conn, "shopify_shop", SHOP)
    security.set_credential(conn, "SHOPIFY_CLIENT_ID", "cid", "test")
    security.set_credential(conn, "SHOPIFY_CLIENT_SECRET", "csec", "test")
    calls = []

    def handler(req):
        calls.append(str(req.url))
        if req.url.path == "/admin/oauth/access_token":
            body = dict(x.split("=") for x in req.content.decode().split("&"))
            assert body == {"grant_type": "client_credentials", "client_id": "cid", "client_secret": "csec"}
            return httpx.Response(200, json={"access_token": "shpat_cc", "expires_in": 86399})
        assert req.headers["X-Shopify-Access-Token"] == "shpat_cc"
        return gql({"ok": True})

    shopify._TOKENS.clear()
    c = shopify.client(conn, httpx.MockTransport(handler))
    c.graphql("{x}")
    c.graphql("{x}")
    assert calls.count(f"https://{SHOP}/admin/oauth/access_token") == 1


def test_not_configured(conn):
    with pytest.raises(shopify.ShopifyError, match="shopify_shop"):
        shopify.client(conn)
    db.set_setting(conn, "shopify_shop", SHOP)
    with pytest.raises(shopify.ShopifyError, match="SHOPIFY_ACCESS_TOKEN"):
        shopify.client(conn)


@pytest.mark.parametrize("resp,msg", [
    (httpx.Response(500, text="boom"), "HTTP 500"),
    (httpx.Response(200, json={"errors": [{"message": "Throttled"}]}), "Throttled"),
    (httpx.Response(200, json={"data": {"productCreate": {"product": None,
                                                          "userErrors": [{"field": ["title"], "message": "blank"}]}}}),
     "blank"),
])
def test_graphql_errors_raise(configured, resp, msg):
    c = shopify.client(configured, httpx.MockTransport(lambda req: resp))
    with pytest.raises(shopify.ShopifyError, match=msg):
        c.graphql("mutation { productCreate { userErrors { message } } }")


def test_verify_webhook():
    body = b'{"id": 1}'
    good = base64.b64encode(hmac.new(b"secret", body, hashlib.sha256).digest()).decode()
    assert shopify.verify_webhook(body, good, "secret")
    assert not shopify.verify_webhook(body, good, "other")
    assert not shopify.verify_webhook(body + b" ", good, "secret")
    assert not shopify.verify_webhook(body, "", "secret")
    assert not shopify.verify_webhook(body, good, "")


@pytest.mark.parametrize("domain,ok", [
    ("kind-paws.myshopify.com", True),
    ("KIND.myshopify.com", False),
    ("evil.com/x.myshopify.com", False),
    ("kind-paws.myshopify.com.evil.com", False),
    ("", False),
])
def test_valid_shop(domain, ok):
    assert shopify.valid_shop(domain) is ok


def test_schema_columns_added_to_existing_db(conn):
    cols = lambda t: {r[1] for r in conn.execute(f"PRAGMA table_info({t})")}
    assert "platform" in cols("stores")
    assert {"shopify_product_id", "shopify_variant_id"} <= cols("listings")
    assert {"tax_cents", "shopify_fulfillment_id"} <= cols("orders")
    db.init()  # running init again must not fail on existing columns


# --- Task 2: product push + price sync --------------------------------------------------


@pytest.fixture
def shopify_store(configured, monkeypatch):
    """A Shopify-platform store plus a recorder that answers GraphQL calls from `answers`."""
    from dropship import research, storefront
    from conftest import SAMPLE
    from dropship.suppliers.csv_feed import CsvFeedAdapter

    sid = research.ensure_supplier(configured, "Sample", "csv", 0.8)
    research.rescore(configured, research.upsert_products(configured, sid, CsvFeedAdapter(SAMPLE).search("")))
    s = storefront.create_store(configured, "Kind Paws", "Pet supplies", "help@example.com", "test", platform="shopify")
    calls, answers = [], []

    def handler(req):
        if req.url.path.endswith("/graphql.json"):
            body = json.loads(req.content)
            calls.append(body)
            return answers.pop(0)(body) if answers else gql({})
        raise AssertionError(req.url)

    monkeypatch.setattr(shopify, "_transport", httpx.MockTransport(handler))
    return {"store": s, "calls": calls, "answers": answers}


def product_created(body):
    return gql({"productCreate": {"product": {"id": "gid://shopify/Product/11",
                                              "variants": {"nodes": [{"id": "gid://shopify/ProductVariant/22"}]}},
                                  "userErrors": []}})


def variants_updated(body):
    return gql({"productVariantsBulkUpdate": {"productVariants": [{"id": "gid://shopify/ProductVariant/22"}],
                                              "userErrors": []}})


def test_list_product_pushes_draft_to_shopify(conn, shopify_store):
    from dropship import storefront
    shopify_store["answers"] += [product_created, variants_updated]
    pid = db.row(conn, "SELECT id FROM products ORDER BY id LIMIT 1")["id"]
    l = storefront.list_product(conn, shopify_store["store"]["id"], pid, "test")
    assert l["shopify_product_id"] == "gid://shopify/Product/11"
    assert l["shopify_variant_id"] == "gid://shopify/ProductVariant/22"
    create, update = shopify_store["calls"]
    assert create["variables"]["product"]["status"] == "DRAFT"
    assert create["variables"]["product"]["title"] == l["title"]
    v = update["variables"]
    assert v["productId"] == "gid://shopify/Product/11"
    assert v["variants"][0]["price"] == f"{l['price_cents'] / 100:.2f}"
    assert v["variants"][0]["inventoryItem"] == {"sku": f"DS-{pid}", "tracked": False}


def test_list_product_shopify_failure_leaves_no_listing(conn, shopify_store):
    from dropship import storefront
    shopify_store["answers"].append(lambda b: gql({"productCreate": {"product": None,
                                                                    "userErrors": [{"field": ["title"], "message": "bad"}]}}))
    pid = db.row(conn, "SELECT id FROM products ORDER BY id LIMIT 1")["id"]
    with pytest.raises(shopify.ShopifyError, match="bad"):
        storefront.list_product(conn, shopify_store["store"]["id"], pid, "test")
    assert not db.row(conn, "SELECT 1 FROM listings WHERE product_id=?", pid)


def test_price_change_approval_updates_shopify_first(conn, owner, shopify_store):
    from dropship import orders, storefront
    shopify_store["answers"] += [product_created, variants_updated]
    pid = db.row(conn, "SELECT id FROM products ORDER BY id LIMIT 1")["id"]
    l = storefront.list_product(conn, shopify_store["store"]["id"], pid, "test")
    aid = orders.request_approval(conn, "price_change", "listing", l["id"], 5999, "reprice", "test", {"price_cents": 5999})
    shopify_store["answers"].append(variants_updated)
    a = orders.decide(conn, aid, True, owner)
    assert a["status"] == "executed"
    assert shopify_store["calls"][-1]["variables"]["variants"] == [{"id": "gid://shopify/ProductVariant/22", "price": "59.99"}]
    assert db.row(conn, "SELECT price_cents FROM listings WHERE id=?", l["id"])["price_cents"] == 5999

    aid = orders.request_approval(conn, "price_change", "listing", l["id"], 6999, "reprice", "test", {"price_cents": 6999})
    shopify_store["answers"].append(lambda b: httpx.Response(500, text="down"))
    a = orders.decide(conn, aid, True, owner)
    assert a["status"] == "failed" and "HTTP 500" in a["result"]
    assert db.row(conn, "SELECT price_cents FROM listings WHERE id=?", l["id"])["price_cents"] == 5999


# --- Task 3: order import ------------------------------------------------------------------


@pytest.fixture
def listed(conn, shopify_store):
    from dropship import storefront
    pids = [r["id"] for r in db.rows(conn, "SELECT id FROM products ORDER BY id LIMIT 2")]
    for _ in pids:
        shopify_store["answers"] += [product_created, variants_updated]
    shopify_store["listings"] = [storefront.list_product(conn, shopify_store["store"]["id"], p, "test") for p in pids]
    shopify_store["pids"] = pids
    return shopify_store


def order_node(pid, gid="gid://shopify/Order/1", name="#1001", extra_lines=(), status="PAID"):
    m = lambda a: {"shopMoney": {"amount": a}}
    return {
        "id": gid, "name": name, "email": "Ana@Example.com", "displayFinancialStatus": status,
        "subtotalPriceSet": m("49.99"), "totalShippingPriceSet": m("0.0"), "totalTaxSet": m("4.12"),
        "totalPriceSet": m("54.11"),
        "shippingAddress": {"name": "Ana Lee", "address1": "1 Main St", "address2": None, "city": "Austin",
                            "provinceCode": "TX", "zip": "78701", "countryCodeV2": "US", "phone": None},
        "lineItems": {"nodes": [{"sku": f"DS-{pid}", "title": "Calming bed", "quantity": 1,
                                 "originalUnitPriceSet": m("49.99")}, *extra_lines]},
    }


def test_import_paid_order_queues_approval_once(conn, listed):
    from dropship import orders
    o = shopify.import_order(conn, order_node(listed["pids"][0]))
    assert o["number"] == "S1001" and o["status"] == "awaiting_approval"
    assert (o["total_cents"], o["tax_cents"], o["subtotal_cents"]) == (5411, 412, 4999)
    assert o["payment_provider"] == "shopify" and o["payment_ref"] == "gid://shopify/Order/1"
    assert orders.items(conn, o["id"])[0]["product_id"] == listed["pids"][0]
    assert db.row(conn, "SELECT COUNT(*) n FROM approvals WHERE kind='supplier_purchase'")["n"] == 1
    assert db.row(conn, "SELECT COUNT(*) n FROM outbox")["n"] == 0  # Shopify emails the customer itself
    again = shopify.import_order(conn, order_node(listed["pids"][0]))
    assert again["id"] == o["id"]
    assert db.row(conn, "SELECT COUNT(*) n FROM orders")["n"] == 1


def test_import_reports_unmatched_lines(conn, listed):
    gift = {"sku": "GIFTCARD", "title": "Gift card", "quantity": 1, "originalUnitPriceSet": {"shopMoney": {"amount": "10.00"}}}
    o = shopify.import_order(conn, order_node(listed["pids"][0], extra_lines=[gift]))
    assert len(db.rows(conn, "SELECT * FROM order_items WHERE order_id=?", o["id"])) == 1
    assert db.row(conn, "SELECT 1 FROM notifications WHERE message LIKE '%Gift card%'")


def test_import_skips_orders_without_our_products(conn, listed):
    gift = {"sku": None, "title": "Gift card", "quantity": 1, "originalUnitPriceSet": {"shopMoney": {"amount": "10.00"}}}
    node = order_node(listed["pids"][0])
    node["lineItems"]["nodes"] = [gift]
    assert shopify.import_order(conn, node) is None
    assert shopify.import_order(conn, node) is None
    assert db.row(conn, "SELECT COUNT(*) n FROM orders")["n"] == 0
    assert db.row(conn, "SELECT COUNT(*) n FROM notifications WHERE message LIKE '%#1001%'")["n"] == 1


def test_import_ignores_unpaid(conn, listed):
    assert shopify.import_order(conn, order_node(listed["pids"][0], status="PENDING")) is None


def test_sync_orders_polls_since_last_run(conn, listed):
    listed["answers"].append(lambda b: gql({"orders": {"nodes": [order_node(listed["pids"][0])]}}))
    log = shopify.sync_orders(conn)
    assert log == ["S1001 imported"]
    q = listed["calls"][-1]["variables"]["query"]
    assert "financial_status:paid" in q and "updated_at:>" in q
    assert db.get_setting(conn, "shopify_synced_at")


def test_finance_revenue_excludes_tax(conn, listed):
    from dropship import finance
    shopify.import_order(conn, order_node(listed["pids"][0]))
    assert finance.summary(conn, 30)["revenue_cents"] == 4999


# --- Task 4: fulfillment + refunds ---------------------------------------------------------


def fulfillment_orders(body):
    li = lambda i, sku, q: {"id": f"gid://shopify/FulfillmentOrderLineItem/{i}", "remainingQuantity": q,
                            "lineItem": {"sku": sku}}
    return gql({"order": {"fulfillmentOrders": {"nodes": [
        {"id": "gid://shopify/FulfillmentOrder/7", "status": "OPEN",
         "lineItems": {"nodes": [li(1, body["_sku"], 1), li(2, "GIFTCARD", 1)]}},
        {"id": "gid://shopify/FulfillmentOrder/8", "status": "CLOSED", "lineItems": {"nodes": []}},
    ]}}})


def fulfilled(body):
    return gql({"fulfillmentCreate": {"fulfillment": {"id": "gid://shopify/Fulfillment/9"}, "userErrors": []}})


def submitted(conn, listed):
    o = shopify.import_order(conn, order_node(listed["pids"][0]))
    conn.execute("UPDATE orders SET status='submitted' WHERE id=?", (o["id"],))
    return o


def test_tracking_creates_shopify_fulfillment_for_our_lines_only(conn, listed):
    from dropship import orders
    o = submitted(conn, listed)
    sku = f"DS-{listed['pids'][0]}"
    listed["answers"] += [lambda b: fulfillment_orders({**b, "_sku": sku}), fulfilled]
    orders.set_tracking(conn, o["id"], "1Z999", "UPS", "test")
    o = orders.get(conn, o["id"])
    assert o["status"] == "shipped" and o["shopify_fulfillment_id"] == "gid://shopify/Fulfillment/9"
    f = listed["calls"][-1]["variables"]["fulfillment"]
    assert f["lineItemsByFulfillmentOrder"] == [{"fulfillmentOrderId": "gid://shopify/FulfillmentOrder/7",
        "fulfillmentOrderLineItems": [{"id": "gid://shopify/FulfillmentOrderLineItem/1", "quantity": 1}]}]
    assert f["trackingInfo"] == {"number": "1Z999", "company": "UPS"} and f["notifyCustomer"] is True


def test_failed_fulfillment_push_notifies_and_retries(conn, listed):
    from dropship import agents, orders
    o = submitted(conn, listed)
    listed["answers"].append(lambda b: httpx.Response(503, text="maintenance"))
    orders.set_tracking(conn, o["id"], "1Z999", None, "test")
    assert orders.get(conn, o["id"])["status"] == "shipped"
    assert db.row(conn, "SELECT 1 FROM notifications WHERE source='shopify' AND message LIKE '%1Z999%'")
    sku = f"DS-{listed['pids'][0]}"
    listed["answers"] += [lambda b: gql({"orders": {"nodes": []}}),
                          lambda b: fulfillment_orders({**b, "_sku": sku}), fulfilled]
    agents.order_agent(conn)
    assert orders.get(conn, o["id"])["shopify_fulfillment_id"] == "gid://shopify/Fulfillment/9"


def test_refund_goes_through_shopify(conn, owner, listed):
    from dropship import orders
    o = shopify.import_order(conn, order_node(listed["pids"][0]))
    aid = orders.request_refund(conn, o["id"], 1000, "damaged", "test")
    listed["answers"] += [
        lambda b: gql({"order": {"transactions": [
            {"id": "gid://shopify/OrderTransaction/5", "kind": "AUTHORIZATION", "status": "SUCCESS", "gateway": "shopify_payments"},
            {"id": "gid://shopify/OrderTransaction/6", "kind": "CAPTURE", "status": "SUCCESS", "gateway": "shopify_payments"}]}}),
        lambda b: gql({"refundCreate": {"refund": {"id": "gid://shopify/Refund/3"}, "userErrors": []}}),
    ]
    a = orders.decide(conn, aid, True, owner)
    assert a["status"] == "executed" and a["result"] == "gid://shopify/Refund/3"
    assert "@idempotent(key: $key)" in listed["calls"][-1]["query"]
    assert listed["calls"][-1]["variables"]["key"] == f"refund-{o['number']}-1000-0"
    t = listed["calls"][-1]["variables"]["input"]
    assert t["orderId"] == o["payment_ref"] and t["notify"] is True
    assert t["transactions"] == [{"orderId": o["payment_ref"], "parentId": "gid://shopify/OrderTransaction/6",
                                  "amount": "10.00", "gateway": "shopify_payments", "kind": "REFUND"}]
    assert orders.get(conn, o["id"])["refunded_cents"] == 1000


# --- Task 5: webhook, settings, storefront --------------------------------------------------


@pytest.fixture
def api(conn):
    from fastapi.testclient import TestClient
    from dropship import app as app_mod
    security.create_user(conn, "owner@example.com", "correct horse battery", "owner")
    app_mod.login_limiter._hits.clear()
    app_mod.public_limiter._hits.clear()
    c = TestClient(app_mod.create_app())
    H = {"X-Requested-With": "dropship"}
    assert c.post("/api/auth/login", json={"email": "owner@example.com", "password": "correct horse battery"},
                  headers=H).status_code == 200
    c.headers.update(H)
    return c


def signed(body: bytes, secret="secret"):
    return base64.b64encode(hmac.new(secret.encode(), body, hashlib.sha256).digest()).decode()


def test_webhook_rejects_forged_and_imports_signed(conn, api, listed):
    body = json.dumps({"id": 1, "admin_graphql_api_id": "gid://shopify/Order/1"}).encode()
    hdr = {"X-Shopify-Topic": "orders/paid", "X-Shopify-Shop-Domain": SHOP}
    r = api.post("/webhooks/shopify", content=body, headers={**hdr, "X-Shopify-Hmac-Sha256": signed(body, "wrong")})
    assert r.status_code == 401
    assert db.row(conn, "SELECT COUNT(*) n FROM orders")["n"] == 0
    listed["answers"].append(lambda b: gql({"order": order_node(listed["pids"][0])}))
    r = api.post("/webhooks/shopify", content=body, headers={**hdr, "X-Shopify-Hmac-Sha256": signed(body)})
    assert r.status_code == 200
    assert listed["calls"][-1]["variables"] == {"id": "gid://shopify/Order/1"}
    assert db.row(conn, "SELECT status FROM orders")["status"] == "awaiting_approval"


def test_webhook_ignores_other_topics_and_shops(conn, api, listed):
    body = b'{"admin_graphql_api_id": "gid://shopify/Order/1"}'
    for hdr in ({"X-Shopify-Topic": "orders/create", "X-Shopify-Shop-Domain": SHOP},
                {"X-Shopify-Topic": "orders/paid", "X-Shopify-Shop-Domain": "other.myshopify.com"}):
        r = api.post("/webhooks/shopify", content=body, headers={**hdr, "X-Shopify-Hmac-Sha256": signed(body)})
        assert r.status_code == 200
    assert not listed["calls"][4:]  # only the two listing pushes' calls (2 each)


def test_settings_validate_shop_domain(api):
    assert api.post("/api/settings", json={"shopify_shop": "evil.com/x"}).status_code == 400
    assert api.post("/api/settings", json={"shopify_shop": SHOP}).status_code == 200
    s = api.get("/api/settings").json()
    assert s["settings"]["shopify_shop"] == SHOP
    assert "SHOPIFY_CLIENT_SECRET" in s["credentials"]


def test_shopify_store_has_no_public_storefront(conn, api, shopify_store):
    slug = shopify_store["store"]["slug"]
    conn.execute("UPDATE stores SET status='live' WHERE slug=?", (slug,))
    assert api.get(f"/s/{slug}").status_code == 404


def test_store_create_with_platform_and_push_error_is_502(conn, api, shopify_store):
    r = api.post("/api/stores", json={"name": "Second Shop", "niche": "Pets", "platform": "shopify"})
    assert r.status_code == 200 and r.json()["platform"] == "shopify"
    shopify_store["answers"].append(lambda b: httpx.Response(500, text="down"))
    pid = db.row(conn, "SELECT id FROM products ORDER BY id LIMIT 1")["id"]
    r = api.post(f"/api/stores/{shopify_store['store']['id']}/listings", json={"product_id": pid})
    assert r.status_code == 502 and "HTTP 500" in r.json()["detail"]


def test_manual_price_edit_reaches_shopify(conn, api, listed):
    lid = listed["listings"][0]["id"]
    listed["answers"].append(variants_updated)
    assert api.patch(f"/api/listings/{lid}", json={"price_cents": 4499}).status_code == 200
    assert listed["calls"][-1]["variables"]["variants"][0]["price"] == "44.99"
    listed["answers"].append(lambda b: httpx.Response(500, text="down"))
    assert api.patch(f"/api/listings/{lid}", json={"price_cents": 3999}).status_code == 502
    assert db.row(conn, "SELECT price_cents FROM listings WHERE id=?", lid)["price_cents"] == 4499


def test_shopify_check_cli(conn, configured, monkeypatch, capsys):
    from dropship import cli
    scopes = ["write_products", "read_orders", "write_orders"]
    resp = lambda req: gql({"shop": {"name": "Kind Paws", "myshopifyDomain": SHOP, "currencyCode": "USD"},
                            "currentAppInstallation": {"accessScopes": [{"handle": h} for h in scopes]}})
    monkeypatch.setattr(shopify, "_transport", httpx.MockTransport(resp))
    with pytest.raises(SystemExit):
        cli.main(["shopify-check"])
    assert "Missing scopes: write_merchant_managed_fulfillment_orders" in capsys.readouterr().out
    scopes.append("write_merchant_managed_fulfillment_orders")
    cli.main(["shopify-check"])
    assert "Scopes OK" in capsys.readouterr().out


def test_half_pushed_listing_is_kept_and_retry_finishes_it(conn, api, shopify_store):
    shopify_store["answers"] += [product_created, lambda b: httpx.Response(500, text="down")]
    pid = db.row(conn, "SELECT id FROM products ORDER BY id LIMIT 1")["id"]
    r = api.post(f"/api/stores/{shopify_store['store']['id']}/listings", json={"product_id": pid})
    assert r.status_code == 502
    l = db.row(conn, "SELECT * FROM listings WHERE product_id=?", pid)
    assert l["shopify_product_id"] == "gid://shopify/Product/11" and l["shopify_variant_id"] is None
    shopify_store["answers"] += [
        lambda b: gql({"product": {"variants": {"nodes": [{"id": "gid://shopify/ProductVariant/22"}]}}}),
        variants_updated]
    assert api.post(f"/api/listings/{l['id']}/shopify-push").status_code == 200
    assert db.row(conn, "SELECT shopify_variant_id FROM listings WHERE id=?", l["id"])["shopify_variant_id"] \
        == "gid://shopify/ProductVariant/22"
    assert not [c for c in shopify_store["calls"] if "productCreate" in c["query"]][1:]  # created once


def test_sync_orders_follows_pages(conn, listed):
    page = lambda nodes, nxt: gql({"orders": {"nodes": nodes, "pageInfo": {"hasNextPage": bool(nxt), "endCursor": nxt}}})
    p = listed["pids"][0]
    listed["answers"] += [lambda b: page([order_node(p)], "c1"),
                          lambda b: page([order_node(p, gid="gid://shopify/Order/2", name="#1002")], None)]
    assert shopify.sync_orders(conn) == ["S1001 imported", "S1002 imported"]
    assert listed["calls"][-1]["variables"]["after"] == "c1"
