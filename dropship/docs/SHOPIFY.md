# Running Dropship OS behind Shopify

Shopify hosts the storefront, checkout and payments. Dropship OS is the back office: it
researches and prices products, pushes them to Shopify as drafts, takes in paid orders, asks
the owner before buying from the supplier, and sends tracking and refunds back to Shopify.

## What happens where

| Step | Where | Notes |
|---|---|---|
| Product research, scoring, pricing | Dropship OS | unchanged |
| List a product | Dropship OS -> Shopify | Created as a **draft** product with title, description, price, compare-at price, image and SKU `DS-<id>`. Inventory is not tracked. |
| Publish a product | Shopify admin | You choose sales channels and publish. |
| Checkout, payment, order emails | Shopify | Dropship OS does not email Shopify customers. |
| Paid order arrives | Shopify -> Dropship OS | `orders/paid` webhook, plus polling every agent run as a safety net. Imports are idempotent. |
| Buy from supplier | Dropship OS | Only after you approve it in Approvals. |
| Tracking | Dropship OS -> Shopify | Creates a fulfillment with tracking for our lines; Shopify emails the customer. Failed pushes are retried each agent run. |
| Price change | Dropship OS -> Shopify | Approved or manual price edits update Shopify first; if Shopify refuses, the local price stays. |
| Refund | Dropship OS -> Shopify | After your approval, refunded against the order's captured payment, customer notified by Shopify. |

**Do not** install a supplier auto-fulfilment app (CJ's Shopify app, DSers and similar) for
products Dropship OS lists: both would place the supplier order and you would pay twice.
Lines on an order that Dropship OS did not create (other products, gift cards) are reported in
Notifications and left for you to fulfil in Shopify. Orders with none of our products are skipped.

## Setup

1. **Create an app** for your shop in the Shopify Dev Dashboard (or, if your shop still has one,
   a custom app made in the admin). Give it these Admin API scopes:
   `write_products`, `read_orders`, `write_orders`, `write_merchant_managed_fulfillment_orders`.
   Install it on your shop.
2. **Settings > Automation**: set *Shopify shop domain* to `your-store.myshopify.com`.
   *Shopify API version* defaults to `2026-10`; set a newer supported version when Shopify retires it.
3. **Settings > Connections**:
   - Dev Dashboard app: *Shopify app client ID* and *Shopify app client secret*. Dropship OS
     gets short-lived access tokens itself (client-credentials grant).
   - Admin-created custom app: *Shopify Admin API access token* (`shpat_...`) and the app's
     *client secret* (used to check webhooks).
4. **Webhook**: subscribe the app to `orders/paid` with the URL
   `https://yourdomain/webhooks/shopify` (in the app's configuration). Webhooks are checked with
   the client secret; unsigned or wrongly signed calls get 401. Without a webhook, orders still
   arrive on the next agent run (every 4 hours with the suggested cron; run it more often if you like).
5. **Stores > New store**: choose *Sells on: Shopify*. Set it as `default_store_id` so the store
   builder drafts products there. Only one Shopify shop per Dropship OS install.
6. Run `dropship shopify-check`. It reads the shop name, currency and the app's scopes, and
   changes nothing. It exits non-zero if a scope is missing.
7. Test end to end: list one product, publish it in Shopify, place a real order, approve the
   purchase, add tracking, and refund it from Approvals.

## Money

Order totals come from Shopify. Tax is stored separately (`tax_cents`) and excluded from revenue.
Payment fees use the configured estimate (`DROPSHIP_PAYMENT_FEE_PCT`/`_FIXED`); set them to your
Shopify Payments plan's rates.

## Limits

- Checked against a live shop's Admin API schema (2026-12): every read query ran successfully, and
  every mutation's arguments and input types were matched against the schema (mutations were not
  run, so no test products or refunds were made). `dropship shopify-check` and the test order above
  confirm your own app's token, scopes and webhook.
- Title and description edits in Dropship OS are not sent to Shopify after the first push; edit
  them in Shopify.
- Cancellations and order edits made in Shopify are not synced back; cancel the order in
  Dropship OS too.
