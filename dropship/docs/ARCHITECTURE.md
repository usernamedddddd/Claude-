# Architecture and decisions

## Overview

```
               ┌──────────── FastAPI app (dropship/app.py) ────────────┐
 Owner/team ──>│ /admin   command center (static HTML/JS, SVG charts)   │
 Customers  ──>│ /s/{slug} storefronts (server-rendered HTML + cart JS) │
 Stripe     ──>│ /webhooks/stripe, /webhooks/shopify (signed)           │
               └───────┬──────────────────────────────────┬────────────┘
                       │                                  │
     domain modules: research, scoring, pricing,     agents.py (CEO + 10 agents)
     storefront, orders, payments, marketing,        run by cron: `dropship agents`
     support, finance, security                      or from the dashboard
                       │
               SQLite (WAL)  ── suppliers/ (CJ API, CSV feeds)
                             ── llm.py (Claude API, optional)
```

Every module is plain functions over a `sqlite3.Connection`, so each can be
replaced or called from a script, a cron job or n8n (through the HTTP API).

## Decisions and why

| Topic | Brief suggested | Chosen | Reason |
|---|---|---|---|
| Frontend | Next.js + TypeScript | Static HTML/CSS/JS served by FastAPI | One process to deploy, no build step, nothing to keep in sync. Storefront pages are server-rendered for SEO. Move to Next.js if the UI grows beyond what one JS file handles well. |
| Backend | FastAPI | FastAPI | As suggested. |
| Database | PostgreSQL | SQLite in WAL mode | Zero ops cost for one store owner; the schema uses standard SQL. Move to PostgreSQL for several app servers or heavy write load (marked `shortcut:` in `db.py`). |
| Jobs | Redis + Celery | cron + `dropship agents` / `send-outbox` | Agent cycles run every few hours, not per second. No broker to run or pay for. |
| Automation | n8n | HTTP API usable from n8n | n8n can call any endpoint with a session cookie; nothing in the core depends on it. |
| AI | Claude API | Claude API via the official SDK, optional | Every AI step has a template fallback, so the system runs without a key and never blocks on the model. Model set by `DROPSHIP_CLAUDE_MODEL`. |
| Payments | region-compatible | Stripe Checkout (hosted) + signed webhooks | Card data never touches this server (PCI scope stays minimal). Swap by writing a module with `create_checkout`, `refund` and a webhook check. |
| Storefront | Shopify (owner's choice) or built-in | Shopify for storefront, checkout and payments; Dropship OS as back office over the GraphQL Admin API | Trusted checkout and Shopify Payments without hosting a store. Supplier purchases still go through owner approval, so no supplier auto-fulfilment app is used. Built-in storefront kept for stores with `platform='own'`. |
| Money | — | integer cents everywhere | No float rounding errors. |

## Safety rules enforced in code

- **Agents can only request.** `orders.request_approval` is the only path agents have to money. `orders.decide` checks the owner role itself, not just the HTTP layer.
- **Supplier purchases happen once.** The `approved -> submitted` state transition is checked inside an `IMMEDIATE` transaction; CJ orders also carry our order number, which CJ rejects if reused. CJ orders use `payType=3` (create without paying), so paying from your CJ balance stays a manual step.
- **Checkout is idempotent** on a client key; duplicate Stripe webhooks are no-ops; a webhook whose amount or session id doesn't match the order raises an alert instead of marking it paid.
- **Refunds** need an owner approval and can't exceed the unrefunded total.
- **Ad budgets** need an owner approval; operators can pause or end campaigns but cannot resume one above its approved budget.
- **Credentials** are Fernet-encrypted at rest (`DROPSHIP_SECRET_KEY`), write-only in the UI, and never written to the audit log.
- **Auth:** scrypt password hashes, random session tokens stored hashed, HttpOnly SameSite=Strict cookies, a custom header required on every state-changing admin call (CSRF), roles owner/operator/viewer, login and public-endpoint rate limits.
- **Fraud checks** flag disposable emails, high quantities, large totals, bursts from one email/IP and unsupported countries. Flags show on the purchase approval; nothing ships before the owner approves.
- **Failure detection:** stuck paid orders, missing tracking, failed submissions, supplier failure rates; unhandled server errors become notifications.
- **Audit log** of logins, approvals, settings, credentials, listings, orders.

## Order lifecycle

```
pending_payment ─paid─> paid ─stock ok─> awaiting_approval ─owner─> approved
   │                     └─out of stock─> failed                      │
   └─> cancelled                                   ┌──────────────────┤
                         awaiting_manual_fulfilment (CSV supplier)    submitted (CJ API)
                                   └───── supplier ref entered ──────>│
                                                                      ├─> submission_failed ─retry─> awaiting_approval
                                                    shipped <─tracking┘
                                                    delivered ─14 days─> completed
                          any paid state ─approved refund─> refunded
```

## Scoring

`scoring.score_product` combines, with weights: margin after fees and ad cost
(30%), demand (20%, log scale, reduced when the price must sit above the
market), competition (15%, from sellers listing the product), supplier
reliability (10%, updated from real order outcomes), shipping days (10%),
category return risk (10%) and demand trend from snapshots (5%). Missing
inputs score 0.5 and are listed in `missing`. Unprofitable products are
capped at 20.

## Known limits

- **Shopify** calls were written from the GraphQL Admin API and tested against recorded responses; the build environment could not reach Shopify. Check with `dropship shopify-check` and one real order. See [SHOPIFY.md](SHOPIFY.md).

- **CJ endpoints** were written from CJ's documentation as remembered; the docs site was unreachable during the build. The auth and order endpoints match search results; product/stock/freight/tracking paths should be checked with `dropship cj-check` before relying on them. Paths live in `suppliers/cj.py` `PATHS`.
- **AliExpress and Alibaba APIs are not implemented**: both need approved apps on their open platforms. Use their CSV exports meanwhile.
- **No ad platform API**: campaigns are launched in TikTok/Meta Ads Manager by a person; spend is imported by CSV.
- **No video generation**: the marketing agent writes shot-by-shot TikTok/Reels scripts and an SVG promo graphic.
- **Customer accounts** are not built; customers track orders with order number + email.
- **Emails** queue in an outbox and are sent by `dropship send-outbox` over SMTP.
- **Rate limits** are in-process memory; use a shared store with more than one worker.
