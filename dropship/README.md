# Dropship OS

A semi-autonomous operating system for a dropshipping business: product
research and scoring, supplier integration, AI-written storefronts, order
fulfilment with approval gates, marketing, customer support and finance,
all run from one dashboard.

Agents do the research, drafting and monitoring. **Anything that spends or
returns money (supplier purchases, refunds, ad budgets, price changes) waits
for the owner's approval.**

Start with [docs/MARKET_RESEARCH.md](docs/MARKET_RESEARCH.md): the niche
decision (pet comfort and travel products at $40-$80) and the data behind it.

## Quick start (demo)

```bash
cd dropship
python3 -m venv .venv && . .venv/bin/activate
pip install -e '.[dev]'
export DROPSHIP_SECRET_KEY=$(python -m dropship gen-key) DROPSHIP_ALLOW_TEST_PAYMENTS=1
python -m dropship demo                      # example products + a live demo store
python -m dropship create-user you@example.com --role owner
python -m dropship serve                     # http://localhost:8000/admin
```

Open the storefront at `http://localhost:8000/s/kind-paws`, buy something
(test mode charges nothing), then approve the supplier purchase in
**Approvals**. The demo products in `samples/example_feed.csv` are
illustrative, not supplier data. No sales are invented: finance numbers
come only from orders you place.

Run the tests: `python -m pytest`.

## What's in it

| Area | What works | Where |
|---|---|---|
| Market research | Niche comparison from scored products, seasonal flags, written research with sources | `research.py`, `agents.market_research`, `docs/MARKET_RESEARCH.md` |
| Product research | 0-100 opportunity score (margin after fees and ad cost, demand, competition, supplier, shipping, returns, trend), price-history snapshots, daily opportunity list | `scoring.py`, `research.py` |
| Suppliers | CJdropshipping API (search, product, stock, freight, create order, tracking); CSV/feed import for AliExpress, Alibaba or any supplier; reliability from real outcomes | `suppliers/` |
| Storefronts | Multiple stores, brand name ideas, palette, SVG logo, SEO titles, JSON-LD, collections, product pages, cart, checkout, order tracking, contact form, mobile layout | `storefront.py`, `store_views.py`, `static/store/` |
| Orders | Payment, stock check, cost calculation, owner approval, supplier submission (API or manual), tracking sync, delivery, completion; idempotent checkout, duplicate-purchase guard, failure detection, refunds | `orders.py` |
| Payments | Stripe Checkout + signed webhooks, refunds; clearly labelled test mode | `payments.py` |
| Shopify | Shopify as storefront and checkout: draft product push, paid-order import (webhook + polling), fulfillment with tracking, refunds, price sync | `shopify.py`, [docs/SHOPIFY.md](docs/SHOPIFY.md) |
| Marketing | TikTok and Reels scripts, ad copy, emails, SVG promo graphics; campaigns with budget approval, UTM attribution, spend import, ROAS/CPA, budget advice | `marketing.py` |
| Support | Tickets, automatic order-status answers (only to the matching email), drafted replies, refund intake | `support.py` |
| Finance | Revenue, gross/net profit, product profitability, ad spend, CAC, AOV, conversion, refund rate, cash flow; daily/weekly/monthly reports | `finance.py` |
| Agents | CEO + market research, product hunter, supplier, store builder, pricing, order management, customer service, marketing, financial, optimization | `agents.py` |
| Command center | Overview, agents, research, suppliers, stores, orders, approvals, marketing, finance, support, notifications, settings; dark/light, charts, live counters | `static/admin/` |
| Security | Roles, scrypt passwords, encrypted credentials, CSRF header, rate limits, audit log, fraud checks, error alerts, backups | `security.py`, `app.py` |

AI copy uses the Claude API when `ANTHROPIC_API_KEY` is set and falls back
to templates when it isn't.

## Not built (and why)

- **AliExpress/Alibaba APIs**: need approved open-platform apps. Import their CSV exports instead.
- **Ad platform APIs and video generation**: campaigns launch in TikTok/Meta Ads Manager after approval; the system writes the scripts.
- **Customer accounts**: customers track orders by number and email.
- **CJ endpoint verification**: CJ's docs host was unreachable from the build environment. Run `dropship cj-check` with your key before going live. See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md#known-limits).

## Docs

- [Architecture and decisions](docs/ARCHITECTURE.md): stack choices, safety rules, order lifecycle, scoring
- [API reference](docs/API.md)
- [Selling on Shopify](docs/SHOPIFY.md): setup, what syncs where, limits
- [Deployment](docs/DEPLOYMENT.md): VPS, HTTPS, Stripe, cron, backups, Docker
- [Environment variables](.env.example)

## Commands

```
dropship init | gen-key | create-user EMAIL [--role]
dropship serve [--host --port]
dropship import-csv FILE --supplier NAME [--platform aliexpress]
dropship agents [ceo|product_hunter|...]     # schedule with cron
dropship report daily|weekly|monthly [--out FILE]
dropship cj-check [KEYWORD]                  # read-only CJ API test
dropship send-outbox                         # sends queued customer emails via SMTP
dropship backup [--dir backups]
dropship demo                                # from a source checkout
```
