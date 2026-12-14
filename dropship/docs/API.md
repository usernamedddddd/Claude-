# API reference

Interactive docs with request/response schemas: `/docs` (Swagger) and `/openapi.json` on a running server.

Admin endpoints need the `ds_session` cookie from `POST /api/auth/login`. Every admin POST/PATCH also needs the header
`X-Requested-With: dropship`. Roles: **viewer** reads, **operator** acts, **owner** approves money, edits settings, credentials and users.
`/api/store/*` endpoints are public and rate limited. Amounts are integer cents.

| Method | Path | What it does |
|---|---|---|
| POST | `/api/auth/login` | Login |
| POST | `/api/auth/logout` | Logout |
| GET | `/api/me` | Me |
| GET | `/api/overview` | Overview |
| GET | `/api/agents` | Agent List |
| POST | `/api/agents/{name}/run` | Agent Run |
| POST | `/api/agents/{name}/toggle` | Agent Toggle |
| GET | `/api/agents/runs` | Agent Runs |
| GET | `/api/research/opportunities` | Opps |
| GET | `/api/research/niches` | Niches |
| POST | `/api/research/import-csv` | Import Csv |
| POST | `/api/research/cj-search` | Cj Search |
| POST | `/api/research/rescore` | Rescore |
| POST | `/api/products/{pid}/status` | Product Status |
| GET | `/api/products/{pid}` | Product Get |
| GET | `/api/suppliers` | Suppliers |
| GET | `/api/stores` | Stores |
| POST | `/api/stores` | Store Create |
| GET | `/api/brand-ideas` | Brand Ideas |
| POST | `/api/stores/{sid}/status` | Store Status |
| GET | `/api/stores/{sid}/listings` | Listings |
| POST | `/api/stores/{sid}/listings` | Listing Create |
| PATCH | `/api/listings/{lid}` | Listing Patch |
| GET | `/api/orders` | Order List |
| GET | `/api/orders/{oid}` | Order Get |
| POST | `/api/orders/{oid}/manual-submit` | Manual Submit |
| POST | `/api/orders/{oid}/tracking` | Tracking |
| POST | `/api/orders/{oid}/delivered` | Delivered |
| POST | `/api/orders/{oid}/cancel` | Cancel |
| POST | `/api/orders/{oid}/refund-request` | Refund Request |
| POST | `/api/orders/{oid}/retry` | Retry |
| POST | `/api/orders/{oid}/prepare` | Prepare |
| GET | `/api/approvals` | Approvals |
| POST | `/api/approvals/{aid}/decide` | Decide |
| GET | `/api/campaigns` | Campaigns |
| POST | `/api/campaigns` | Campaign Create |
| POST | `/api/campaigns/{cid}/launch-request` | Launch |
| POST | `/api/campaigns/{cid}/status` | Campaign Status |
| POST | `/api/campaigns/{cid}/spend` | Spend |
| POST | `/api/campaigns/spend-csv` | Spend Csv |
| POST | `/api/listings/{lid}/creatives` | Creatives Make |
| GET | `/api/creatives` | Creatives |
| GET | `/api/finance` | Fin |
| GET | `/api/finance/report/{period}` | Report |
| POST | `/api/expenses` | Expense |
| GET | `/api/tickets` | Tickets |
| GET | `/api/tickets/{tid}` | Ticket |
| POST | `/api/tickets/{tid}/reply` | Ticket Reply |
| GET | `/api/notifications` | Notifications |
| POST | `/api/notifications/read` | Notifications Read |
| GET | `/api/outbox` | Outbox |
| GET | `/api/settings` | Settings Get |
| POST | `/api/settings` | Settings Set |
| POST | `/api/credentials` | Cred Set |
| GET | `/api/users` | Users |
| POST | `/api/users` | User Create |
| GET | `/api/audit` | Audit Log |
| POST | `/api/store/{slug}/checkout` | Checkout |
| GET | `/api/store/{slug}/order` | Order Lookup |
| POST | `/api/store/{slug}/contact` | Contact |

Not in the schema: `GET /s/{slug}` storefront pages, `GET /logo/{slug}.svg`, `POST /webhooks/stripe` (Stripe-signed), `POST /webhooks/shopify` (`orders/paid`, HMAC-signed with the Shopify client secret).
