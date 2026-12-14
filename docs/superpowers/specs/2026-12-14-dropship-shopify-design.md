# Dropship OS on Shopify — short design

**Intent.** The owner sells through Shopify. Shopify hosts the storefront, checkout and payments
(trusted checkout, Shopify Payments, app ecosystem). Dropship OS becomes the back office:
research, scoring, pricing, supplier ordering behind owner approval, finance, support.

**Goals**
- Approved products are pushed to Shopify as **draft** products (title, description, price,
  compare-at price, image, SKU). The owner publishes them in Shopify.
- Paid Shopify orders appear in Dropship OS and go through the existing approval step before
  any supplier purchase.
- Tracking numbers flow back to Shopify as fulfillments; Shopify emails the customer.
- Approved price changes and refunds are applied in Shopify.
- Finance uses Shopify's real order totals (tax tracked separately and excluded from revenue).

**Non-goals.** Multiple Shopify shops per install; Shopify theme work; inventory sync (dropship
variants are untracked); syncing Shopify-side cancellations/edits back (owner handles those in
Shopify and cancels in Dropship OS).

**Anti-goals.** Double fulfilment: no CJ/DSers auto-ordering app alongside Dropship OS.
No money moves without owner approval. No fake success: if a Shopify call fails, the owner is
notified and the local state says so.

**Constraints.** The build session cannot reach `*.myshopify.com`; the client is tested against
recorded responses (httpx MockTransport) and the owner runs `dropship shopify-check` against the
real shop. GraphQL Admin API version is a setting (`shopify_api_version`, default `2026-10`).

## Approaches
1. **Back-office behind Shopify (picked).** Shopify for storefront/checkout; Dropship OS imports
   paid orders (webhook + polling safety net), places supplier orders after approval, pushes
   tracking/refunds/prices back. Keeps the approval rule. Owner approved this.
2. Supplier Shopify app (CJ/DSers) places orders; Dropship OS only researches and reports.
   Less code, but loses the approval gate and duplicates fulfilment logic. Rejected.
3. Keep the own storefront and add Shopify as a sales channel only. More moving parts for no gain.

## Decided how
- New module `dropship/shopify.py`: GraphQL client (access token, or client-credentials grant from
  `SHOPIFY_CLIENT_ID`/`SHOPIFY_CLIENT_SECRET`), webhook HMAC check (base64 HMAC-SHA256 of raw body
  with the client secret, constant-time), order import, product push, fulfillment, refund, price.
- Stores get `platform` (`own`|`shopify`); public storefront routes 404 for Shopify stores.
- Order import is idempotent (`idempotency_key = shopify:<order gid>`); lines map to our products
  by SKU `DS-<product id>`; unmatched lines are reported, orders with no matched line are skipped.
- `orders/paid` webhook at `/webhooks/shopify` fetches the order by id and imports it; the order
  agent also polls recent paid orders every cycle.
- Our own customer emails are suppressed for Shopify orders (Shopify sends its own).
