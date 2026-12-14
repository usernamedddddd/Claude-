# Dropship OS Shopify Integration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Run Dropship OS as the back office of a Shopify shop.
**Architecture:** New `dropship/shopify.py` (GraphQL Admin client + sync functions) called from
storefront (product push), orders (import, fulfillment, refund), agents (polling) and app (webhook, settings).
**Tech Stack:** Python 3.11, httpx, SQLite, FastAPI, pytest with httpx.MockTransport.
**Spec:** `docs/superpowers/specs/2026-12-14-dropship-shopify-design.md`

## Global Constraints
- Money in integer cents; Shopify money strings ("49.99") converted with Decimal, never float.
- No supplier purchase or refund without an owner approval (unchanged).
- Credentials via vault: `SHOPIFY_ACCESS_TOKEN`, `SHOPIFY_CLIENT_ID`, `SHOPIFY_CLIENT_SECRET`.
- Settings: `shopify_shop` (`name.myshopify.com`, validated), `shopify_api_version` (default `2026-10`).
- SKU format `DS-<product id>`; import idempotency key `shopify:<order gid>`.

## Review Focus
1. Duplicate `orders/paid` deliveries / webhook + poll racing -> one local order (test: import twice).
2. Forged webhook (bad or missing HMAC) -> 401, nothing imported (test in API tests).
3. Order with a line not created by us -> imported lines only, notification names the rest; order with no
   matching line -> skipped, not imported (tests).
4. Shopify GraphQL `userErrors` / top-level `errors` / HTTP 5xx -> `ShopifyError`, local state unchanged or
   marked, owner notified (tests on product push and fulfillment).
5. Shop domain injection (`evil.com/x`) in settings -> rejected (test).

---

### Task 1: Schema + Shopify client
**Files:** Modify `dropship/db.py`; Create `dropship/shopify.py`; Test `tests/test_shopify.py`
**Produces:** columns `stores.platform` ('own'|'shopify'), `listings.shopify_product_id`,
`listings.shopify_variant_id`, `orders.tax_cents` (default 0), `orders.shopify_fulfillment_id`; `db.init`
adds them to existing DBs. `shopify.ShopifyError`, `shopify.client(conn, transport=None) -> Client`,
`Client.graphql(query, variables) -> dict`, `shopify.verify_webhook(body: bytes, hmac_b64: str, secret: str) -> bool`,
`shopify.valid_shop(domain) -> bool`.
- [ ] Tests: token from vault sent as `X-Shopify-Access-Token` to `https://<shop>/admin/api/<ver>/graphql.json`;
      client-credentials exchange when only id/secret set; userErrors/errors/HTTP 500 raise; HMAC ok/bad; shop validation.
- [ ] Implement, run `pytest tests/test_shopify.py`, commit.

### Task 2: Product push + price sync
**Files:** Modify `dropship/storefront.py`, `dropship/orders.py` (price_change), `dropship/shopify.py`
**Produces:** `shopify.push_listing(conn, listing_id, transport=None) -> dict` (productCreate DRAFT + media,
then productVariantsBulkUpdate price/compareAt/sku, untracked inventory); `shopify.update_price(conn, listing_id, price_cents)`.
`list_product` on a Shopify store pushes; failure -> listing stays local draft, notification, error re-raised as ValueError.
- [ ] Tests: push sends expected variables and stores ids; userErrors -> no ids, notification. Price approval calls Shopify.

### Task 3: Order import
**Files:** `dropship/shopify.py`, `dropship/orders.py`
**Produces:** `shopify.import_order(conn, node: dict) -> dict | None`, `shopify.fetch_order(conn, gid)`,
`shopify.sync_orders(conn, transport=None) -> list[str]` (paid orders updated since setting `shopify_synced_at`).
Imported orders: status pending_payment -> `mark_paid(provider='shopify', ref=gid)` -> approval queued.
`email_customer` skips Shopify orders. tax in `tax_cents`; finance revenue excludes tax.
- [ ] Tests: import creates order + approval; second import same gid returns same; unmatched lines; all unmatched -> None.

### Task 4: Fulfillment + refunds
**Files:** `dropship/shopify.py`, `dropship/orders.py`, `dropship/payments.py`
**Produces:** `shopify.fulfill(conn, order) -> str` (fulfillmentOrders query, fulfillmentCreate with tracking, notifyCustomer);
`set_tracking` calls it for Shopify orders; failure keeps local `shipped`, notifies, retried by order agent.
`payments.refund` for provider 'shopify' -> refundCreate against the sale transaction.
- [ ] Tests: tracking pushes fulfillment and stores id; failure notifies and retry succeeds; refund mutation variables.

### Task 5: Wiring: webhook, agent, settings, CLI, admin, docs
**Files:** `dropship/app.py`, `dropship/agents.py`, `dropship/cli.py`, `dropship/static/admin/admin.js`, docs, README
**Produces:** `POST /webhooks/shopify` (HMAC with client secret, topic `orders/paid`, fetch+import);
order agent calls `sync_orders` and retries unfulfilled pushes; settings keys + credentials allowed; store
create accepts `platform`; storefront routes 404 for Shopify stores; `dropship shopify-check`.
- [ ] API tests: forged webhook 401; valid webhook imports; Shopify store storefront 404.
- [ ] Full suite, `graphify update .`, commit, push.
