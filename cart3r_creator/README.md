# CART3R Creator — Discord + Telegram Subscription Platform

Polished creator membership platform: Discord bot, Telegram bot, FastAPI admin dashboard, Stripe recurring subscriptions, AI message drafts with **mandatory human approval**, and role synchronization.

**Never auto-sends customer messages.** Drafts are for human review only.

---

## Features

### Conversion channels
- **Web / link-in-bio** — `/join` page with plan cards and one-tap Stripe Checkout (card, Apple Pay, Google Pay). Tag links with `?ref=tiktok` etc. to see which platform sells.
- **Discord** — `/plans` with tap-to-buy buttons, `/post_panel` (admin) posts a permanent public plans panel, `/subscribe` with plan autocomplete, `/status`, `/portal`, `/claim`. Roles sync automatically and come back instantly when a member rejoins.
- **Telegram** — tap-to-buy inline buttons, deep links (`t.me/<bot>?start=vip` opens checkout for VIP), `/access` sends single-use invites to private paid groups, and lapsed members are removed automatically. On HTTPS the bot's menu button opens `/join` as a Telegram Mini App.
- **Web buyers → bots** — after paying on the web, the confirmation page shows a claim code. `/claim CODE` in Discord or the "Unlock in Telegram" button links the membership.
- Free trials (`trial_days`) and Stripe promotion codes on every checkout.
- Shared subscriber records across platforms

### Image pack shop (18+, Throne, manual delivery)
- `/shop` is behind an 18+ confirmation. Buyers pick a pack and enter where to send it (Snapchat, Discord, Telegram or email), then get an order page with a 6-character code to copy and a button to your payment page (`PAYMENT_URL`, e.g. your Throne). They pay the pack price with the code in their message.
- Dashboard **Pack orders**: match the code in the payment message, tap **Paid**, send the pack yourself, tap **Sent**. The buyer's order page updates at each step. **Pack sales by traffic source** shows revenue per `?ref=` tag.
- Discord `/shop` and the Telegram start menu only link to the site; no explicit content goes through the bots.
- Limits: 5 unpaid orders per IP per hour. The 18+ gate is a click-through, which some US states and the UK don't accept for adult sites.
- Risk: check your payment platform's rules on selling content. If it treats gifts as not being payment for goods, accounts can be closed with funds held. Withdraw often and keep a backup.

### iPhone / iOS
- `/join` and `/admin` are an installable web app: open in Safari, tap **Share → Add to Home Screen**. It launches full-screen with its own icon. The join page shows this hint to iPhone visitors.
- Apple Pay shows on Stripe Checkout automatically once it's enabled in Stripe Dashboard → Settings → Payment methods.
- The Discord and Telegram bots work in the iOS Discord/Telegram apps as-is; in Telegram the **Join** menu button opens the plans page inside the app (needs an HTTPS `PUBLIC_BASE_URL`).
- No App Store app needed: purchases happen on Stripe's web checkout, outside Apple in-app purchase.

### Dashboard (black + dark crimson)
- Subscriber analytics (total / active / past due)
- Membership list with source (Discord / Telegram)
- Payment event history
- AI Draft Studio with approve / reject
- Admin activity audit log
- Mobile-responsive

### Payments
- Stripe Checkout (subscription mode)
- Verified webhooks with idempotency
- Customer Billing Portal (self-service cancel / payment method)
- Failed payment → `past_due`
- Refund event recording
- Clear recurring-billing language in bot responses and success pages

### AI
- Context-aware draft generation
- Never sends outbound messages
- Approval required before any manual send

### Database
- SQLite (local/dev) or PostgreSQL (production)
- Subscribers, payment events, drafts, webhook log, admin activity
- Automatic table creation; Alembic-ready structure

---

## Quick start (Windows)

1. Extract the project and open PowerShell in the folder.
2. `py -3.11 -m venv .venv`
3. `.\.venv\Scripts\Activate.ps1`
4. `pip install -r requirements.txt`
5. `Copy-Item .env.example .env` and edit secrets.
6. Create a Discord application → Bot → enable **Server Members Intent**.
7. Invite bot with scopes `bot` + `applications.commands` and permissions: View Channels, Send Messages, Manage Roles.
8. Create subscriber role(s). Place the bot’s highest role **above** those roles.
9. Create recurring Prices in Stripe. Put the Price IDs into `PLANS_JSON`.
10. Stripe webhook endpoint: `https://YOUR-PUBLIC-URL/webhooks/stripe`  
    Events: `checkout.session.completed`, `customer.subscription.updated`, `customer.subscription.deleted`, `invoice.paid`, `invoice.payment_failed`, `charge.refunded`.
11. Terminal A: `uvicorn app.main:app --host 127.0.0.1 --port 8000`
12. Terminal B: `python -m app.bot_discord`
13. (Optional) Terminal C: `python -m app.bot_telegram`
14. Open http://127.0.0.1:8000/login (dashboard) and http://127.0.0.1:8000/join (public page)
15. Telegram private group: add the bot as an admin with "Invite users" and "Ban users", then put the group ID in the plan's `telegram_chat_id`.

Or run `.\run_local.ps1` to launch web + Discord bot in separate windows.

### Linux / macOS
```bash
chmod +x run_local.sh
./run_local.sh
```

---

## Environment

See `.env.example`. Critical keys:

| Variable | Purpose |
|----------|---------|
| `DISCORD_BOT_TOKEN` / `DISCORD_GUILD_ID` | Discord bot |
| `TELEGRAM_BOT_TOKEN` | Optional Telegram bot |
| `STRIPE_SECRET_KEY` / `STRIPE_WEBHOOK_SECRET` | Payments |
| `OPENAI_API_KEY` | AI drafts (optional) |
| `PLANS_JSON` | Plan catalog + Stripe Price IDs + Discord role IDs |
| `DATABASE_URL` | `sqlite:///./data/cart3r_creator.db` or Postgres URL |
| `ADMIN_USERNAME` / `ADMIN_PASSWORD` / `SESSION_SECRET` | Dashboard auth (the app refuses to start with weak values when `ENVIRONMENT=production`) |
| `DISCORD_INVITE_URL` / `TELEGRAM_BOT_USERNAME` | Links on `/join` and in the share kit |
| `BOT_API_SECRET` | Required header for `/api/checkout` and `/api/portal` by user ID |

---

## Plans JSON example

```json
[
  {
    "key": "supporter",
    "name": "Supporter",
    "description": "Community access",
    "price_label": "$5/month",
    "stripe_price_id": "price_xxxxx",
    "discord_role_id": "123456789012345678",
    "features": ["Discord role", "Monthly updates"]
  }
]
```

---

## Docker / Cloud

```bash
# Web + Discord bot (shared volume for SQLite)
docker compose up --build -d

# Also start Telegram bot
docker compose --profile telegram up --build -d
```

**Production recommendations**
- Use PostgreSQL (`DATABASE_URL=postgresql+psycopg://...`)
- Terminate TLS in front of the web service
- Point Stripe webhooks at the public HTTPS URL
- Rotate `SESSION_SECRET` and admin password
- Enable Discord Server Members Intent
- Do not rely on ephemeral disk for the database

---

## Architecture

```
app/
  main.py              FastAPI entry
  config.py            Settings
  bot_discord.py       Discord slash commands + role sync
  bot_telegram.py      Telegram commands
  models/              SQLAlchemy models
  routers/             auth, public API, admin
  services/            Stripe, AI, webhooks, activity log
  templates/           Dashboard + login
  static/              CSS / JS
```

---

## Conversion tips (recommended)

1. Run `/post_panel` in your Discord welcome channel and pin it — members subscribe with one tap.
2. Put `https://YOUR-DOMAIN/join?ref=tiktok` (or instagram, youtube, x …) in each bio. The dashboard **Share kit** has every link ready to copy, and **Active members by channel** shows which one sells.
3. Pin `t.me/<your_bot>?start=vip` in your Telegram channel: one tap opens checkout for that plan.
4. Give the VIP plan a short free trial (`"trial_days": 7`) and mark it `"featured": true`.
3. Use the AI Draft Studio for consistent, honest replies to sales questions — always approve before sending.
4. Offer a clear entry-level plan ($5–$10) and a VIP tier.
5. After payment, role sync runs within ~45–60 seconds; users can run `/status` to confirm.
6. `/portal` lets members self-serve cancel or update cards (reduces support load and builds trust).

---

## Tests

```bash
pip install -r requirements.txt
pytest -q
```

---

## Guardrails

- Truthful creator identity and clear recurring-billing terms
- Consent-based communications only
- No unsolicited bulk DMs, impersonation, or deceptive sales
- AI drafts never leave the approval queue automatically
- Admin password is a starter gate — replace with stronger auth for production

---

## License / use

Built for creators who want transparent memberships across Discord and Telegram.
