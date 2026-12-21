# CART3R Creator — Project Handoff

**Version:** 2.1.0  
**Date:** 2026-12-21  
**Status:** Functional skeleton upgraded to modular multi-channel platform  
**Package:** `CART3R_CREATOR.zip`

---

## 1. What This Project Is

CART3R Creator is a **creator membership / subscription platform** that:

- Sells recurring plans via **Stripe Checkout**
- Grants access on **Discord** (roles) and optionally **Telegram**
- Provides a **dark crimson admin dashboard** for subscribers, payments, and AI drafts
- **Never auto-sends** customer messages — AI drafts require human approve, then manual send

Primary goal: convert community members into paying subscribers from Discord, Telegram, and any channel that can open a checkout link.

---

## 2. Current State (Honest)

| Area | Status | Notes |
|------|--------|--------|
| Discord bot (`/plans`, `/subscribe`, `/status`, `/portal`) | Implemented | Needs live token + Members Intent + role hierarchy |
| Telegram bot (same commands) | Implemented | Optional; needs `TELEGRAM_BOT_TOKEN` |
| Stripe Checkout + webhooks | Implemented | Needs real Price IDs + webhook endpoint |
| Billing portal (cancel / payment method) | Implemented | Via `/portal` and `/api/portal` |
| Admin dashboard | Implemented | Login, stats, plans, drafts, subs, payments, activity |
| AI drafts | Implemented | Draft-only; approve/reject; no outbound send |
| SQLite + Postgres URL support | Implemented | Default SQLite under `./data/` |
| Docker Compose | Implemented | `web` + `bot`; Telegram via `--profile telegram` |
| Automated tests | Partial | Models + webhook smoke tests; expand coverage |
| Alembic migrations | Scaffold only | `alembic/versions/` empty — using `create_all` for now |
| Production auth (OAuth/MFA) | Not done | Cookie + username/password starter only |
| Live end-to-end verification | Not done | Requires real Discord/Stripe/Telegram credentials |

**Do not claim production-hardened until** Postgres, real webhooks, TLS, rotated secrets, and full E2E tests are verified.

---

## 3. Repository Layout

```
CART3R_CREATOR/
├── app/
│   ├── main.py              # FastAPI entry (uvicorn app.main:app)
│   ├── web.py               # Alias → main.app (backward compatible)
│   ├── config.py            # pydantic-settings + PLANS_JSON
│   ├── bot_discord.py       # Discord slash commands + role sync loop
│   ├── bot_telegram.py      # Telegram commands (python-telegram-bot)
│   ├── models/              # SQLAlchemy models
│   │   ├── base.py          # engine, SessionLocal, init_db
│   │   ├── subscriber.py
│   │   ├── draft.py
│   │   ├── payment.py       # PaymentEvent + WebhookEvent
│   │   └── activity.py      # AdminActivity audit log
│   ├── routers/
│   │   ├── auth.py          # /login /logout cookie session
│   │   ├── public.py        # plans, checkout, portal, webhooks, health
│   │   └── admin.py         # dashboard HTML + admin APIs
│   ├── services/
│   │   ├── payments.py      # Stripe checkout + portal + verify
│   │   ├── webhooks.py      # Idempotent event → subscriber lifecycle
│   │   ├── ai.py            # OpenAI draft only
│   │   └── activity.py      # log_activity helper
│   ├── templates/           # login.html, dashboard.html
│   └── static/              # style.css, app.js
├── tests/                   # pytest
├── docs/                    # This handoff + future docs
├── .env.example
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── run_local.sh / run_local.ps1
└── README.md
```

---

## 4. Runtime Processes

You typically run **two or three** processes sharing the same `DATABASE_URL` and `.env`:

1. **Web** — `uvicorn app.main:app --host 0.0.0.0 --port 8000`
2. **Discord bot** — `python -m app.bot_discord`
3. **Telegram bot (optional)** — `python -m app.bot_telegram`

Docker:

```bash
docker compose up --build -d
docker compose --profile telegram up --build -d   # if using Telegram
```

---

## 5. Environment Checklist

Copy `.env.example` → `.env`. Required for a real launch:

| Variable | Required | Purpose |
|----------|----------|---------|
| `ADMIN_USERNAME` / `ADMIN_PASSWORD` | Yes | Dashboard login |
| `SESSION_SECRET` | Yes | Cookie signing (long random) |
| `DISCORD_BOT_TOKEN` | Yes (Discord) | Bot token |
| `DISCORD_GUILD_ID` | Yes (roles) | Server ID for role sync |
| `STRIPE_SECRET_KEY` | Yes (payments) | Stripe secret |
| `STRIPE_WEBHOOK_SECRET` | Yes (webhooks) | Endpoint signing secret |
| `PLANS_JSON` | Yes | Plans + `stripe_price_id` + `discord_role_id` |
| `PUBLIC_BASE_URL` | Yes | Bot calls this for `/api/checkout` |
| `DATABASE_URL` | Yes | SQLite path or Postgres URL |
| `TELEGRAM_BOT_TOKEN` | Optional | Enables Telegram bot |
| `OPENAI_API_KEY` | Optional | AI drafts (fallback text if missing) |

**Discord Developer Portal:** enable **Server Members Intent**.  
**Roles:** bot’s highest role must sit **above** subscriber roles; need Manage Roles.

**Stripe webhook URL:** `https://<PUBLIC>/webhooks/stripe`  
Events: `checkout.session.completed`, `customer.subscription.updated`, `customer.subscription.deleted`, `invoice.paid`, `invoice.payment_failed`, `charge.refunded`.

---

## 6. Data Model (Summary)

- **Subscriber** — Discord and/or Telegram user IDs, plan_key, Stripe customer/subscription IDs, status (`pending|active|past_due|canceled|incomplete`), period/cancel timestamps, source
- **Draft** — AI body, channel, status (`pending|approved|rejected`), approval metadata
- **PaymentEvent** — normalized payment/invoice/refund rows for dashboard
- **WebhookEvent** — Stripe event_id idempotency log
- **AdminActivity** — login, draft create/approve/reject, etc.

Schema is created via `init_db()` → `Base.metadata.create_all`. For production, add Alembic revisions before changing columns in the wild.

---

## 7. Conversion Flow (Happy Path)

1. User runs `/plans` on Discord or Telegram  
2. User runs `/subscribe <plan_key>`  
3. Bot POSTs `/api/checkout` → Stripe Checkout Session URL  
4. User pays → Stripe sends `checkout.session.completed`  
5. Webhook creates/activates **Subscriber** (`status=active`)  
6. Discord role sync loop (~45s) adds the plan’s `discord_role_id`  
7. User can `/status` or `/portal` (billing portal for cancel/update card)

AI path: Admin pastes customer question → Generate draft → Approve → **copy and send manually**. System never DMs or posts for you.

---

## 8. Known Gaps / Next Work

Prioritized backlog for the next owner:

1. **E2E verification** with real Discord + Stripe test mode + (optional) Telegram  
2. **Alembic** migrations + documented upgrade path  
3. **Pytest expansion** — auth cookie, checkout error paths, portal, admin draft actions  
4. **CSRF / rate limiting** on login and public APIs  
5. **Stronger admin auth** (OAuth/SSO + MFA) for production  
6. **Member join re-sync** — on Discord `on_member_join`, re-apply active roles  
7. **Past-due dunning drafts** — optional queue of draft suggestions (still approval-gated)  
8. **Multi-guild** if the creator runs more than one Discord server  
9. **Backup script** for SQLite/Postgres  
10. **Landing / link-in-bio** page that deep-links to bot commands or checkout

---

### Done in v2.1 (2026-12-21)

- #6 member join re-sync, #10 landing page (`/join`), part of #3 (tests) and #4 (login rate limit)
- Security: `/api/portal` used to hand anyone a billing-portal link for any Discord/Telegram user ID (IDs are public). It and `/api/checkout` now require `X-Bot-Secret`; the bots call the services directly.
- Stripe API `2025-04-30.basil` (pinned by `stripe==12.1.0`) moved `invoice.subscription` and `subscription.current_period_end`. Failed payments were never marking members `past_due`. Fixed with fallbacks for both shapes.
- New: web checkout + claim codes, Discord buttons/`/post_panel`/`/claim`/autocomplete, Telegram inline buttons/deep links/`/access` private-chat invites with auto-removal/Mini App menu button, free trials, `?ref=` attribution, dashboard share kit, installable iPhone web app (manifest, service worker, icons).
- Existing databases get the new `subscribers` columns automatically on startup (additive ALTER TABLE, see `_add_missing_columns`).

## 9. Guardrails (Do Not Break)

- No automatic outbound customer messaging  
- No hardcoding of API keys or secrets  
- Clear recurring-billing language on checkout paths and bot replies  
- Human approval required before any draft is considered “ready to send”  
- Preserve working checkout + webhook + role paths when refactoring  

---

## 10. Quick Start for the Next Developer

```bash
# Extract CART3R_CREATOR.zip
cd CART3R_CREATOR
python3.11 -m venv .venv
source .venv/bin/activate   # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
# Edit .env

mkdir -p data
uvicorn app.main:app --host 127.0.0.1 --port 8000
# other terminal:
python -m app.bot_discord
```

Dashboard: http://127.0.0.1:8000/login  

Tests: `pytest -q`

---

## 11. Contacts / Credentials

- Secrets live only in `.env` (never commit)  
- Stripe Dashboard → Developers → Webhooks / API keys  
- Discord Developer Portal → Application → Bot / OAuth2  
- Telegram: @BotFather token  

No production credentials are included in this repository.

---

## 12. Deliverable Manifest

| Item | Location |
|------|----------|
| Source | Entire `CART3R_CREATOR/` tree |
| Env template | `.env.example` |
| README | `README.md` |
| This handoff | `docs/HANDOFF.md` |
| Tests | `tests/` |
| ZIP | `CART3R_CREATOR.zip` (parent artifacts folder) |

---

**Handoff complete.**  
Next owner: start with Section 5 (env) + Section 10 (quick start), then close gaps in Section 8 in order.
