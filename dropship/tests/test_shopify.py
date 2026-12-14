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
