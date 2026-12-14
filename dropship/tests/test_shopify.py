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
