# Graph Report - Claude-  (2026-12-21)

## Corpus Check
- 98 files · ~58,963 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 4, .webmanifest 2, .example 1)

## Summary
- 1166 nodes · 2862 edges · 59 communities (37 shown, 22 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 175 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `19a1f3ad`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- PairSnapshot
- sources.py
- dealbot/cli.py
- test_finder_cli.py
- web/app.js
- entry
- bot_telegram.py
- env
- steps
- dealbot: find penny items and clearance deals near you
- FakeHttp
- package.json
- CLAUDE.md
- .claude/CLAUDE.md
- web/sw.js
- dealbot
- memebot
- finder.py
- partsflip/app.js
- gyd
- bot.py
- Http
- Http
- auth.py
- PartsFlip GY
- Deal
- public.py
- telegram
- base.py
- partsflip/sw.js
- test_conversion.py
- test_conversion.py
- partsflip/logic.js
- renderOutgoing
- renderSales
- services/shop.py
- JupiterExecutor
- num
- Bot
- memebot/cli.py
- Portfolio
- Settings
- CART3R Creator — Discord + Telegram Subscription Platform
- CART3R Creator — Project Handoff
- routers/shop.py
- admin.py
- static/sw.js
- run_local.sh script
- Position
- memebot — Solana memecoin scanner & trading bot

## God Nodes (most connected - your core abstractions)
1. `num()` - 40 edges
2. `Deal` - 34 edges
3. `Subscriber` - 29 edges
4. `PairSnapshot` - 27 edges
5. `render()` - 27 edges
6. `Position` - 23 edges
7. `Portfolio` - 23 edges
8. `Http` - 22 edges
9. `Config` - 22 edges
10. `init_db()` - 20 edges

## Surprising Connections (you probably didn't know these)
- `Layout` --references--> `JupiterExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Layout` --references--> `PaperExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `6. Data Model (Summary)` --references--> `init_db()`  [INFERRED]
  cart3r_creator/docs/HANDOFF.md → cart3r_creator/app/models/base.py
- `Done in v2.1 (2026-12-21)` --references--> `_add_missing_columns()`  [INFERRED]
  cart3r_creator/docs/HANDOFF.md → cart3r_creator/app/models/base.py
- `8. Known Gaps / Next Work` --references--> `on_member_join()`  [INFERRED]
  cart3r_creator/docs/HANDOFF.md → cart3r_creator/app/bot_discord.py

## Import Cycles
- 2-file cycle: `cart3r_creator/app/models/base.py -> cart3r_creator/app/models/order.py -> cart3r_creator/app/models/base.py`
- 2-file cycle: `cart3r_creator/app/models/base.py -> cart3r_creator/app/models/draft.py -> cart3r_creator/app/models/base.py`
- 2-file cycle: `cart3r_creator/app/models/base.py -> cart3r_creator/app/models/payment.py -> cart3r_creator/app/models/base.py`
- 2-file cycle: `cart3r_creator/app/models/base.py -> cart3r_creator/app/models/subscriber.py -> cart3r_creator/app/models/base.py`
- 2-file cycle: `cart3r_creator/app/models/activity.py -> cart3r_creator/app/models/base.py -> cart3r_creator/app/models/activity.py`

## Communities (59 total, 22 thin omitted)

### Community 0 - "PairSnapshot"
Cohesion: 0.17
Nodes (20): EntryConfig, ExitConfig, PairSnapshot, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap() (+12 more)

### Community 1 - "sources.py"
Cohesion: 0.12
Nodes (20): clean_text(), _matches_any(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml() (+12 more)

### Community 2 - "dealbot/cli.py"
Cohesion: 0.17
Nodes (14): display(), cmd_deals(), cmd_decode(), cmd_export(), cmd_stores(), cmd_test_alert(), cmd_tips(), cmd_watch() (+6 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.15
Nodes (20): Config, load_config(), _load_file(), rank_deals(), score_deal(), deal(), test_category_filter(), test_cli_decode() (+12 more)

### Community 4 - "web/app.js"
Cohesion: 0.05
Nodes (66): ago(), CAT, catFilter, directionsUrl(), esc(), fetchJson(), geocode(), init() (+58 more)

### Community 5 - "entry"
Cohesion: 0.04
Nodes (45): chain, entry, allowed_quote_symbols, max_age_minutes, max_liquidity_usd, max_market_cap_usd, max_price_change_m5_pct, min_age_minutes (+37 more)

### Community 6 - "bot_telegram.py"
Cohesion: 0.06
Nodes (41): _apply_role(), _checkout_message(), claim_cmd(), main(), on_member_join(), on_ready(), _plan_autocomplete(), PlanButton (+33 more)

### Community 7 - "env"
Cohesion: 0.05
Nodes (39): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, DEALBOT_ALERT_MIN_SCORE (+31 more)

### Community 8 - "steps"
Cohesion: 0.06
Nodes (41): concurrency, cancel-in-progress, group, environment, if, needs, runs-on, steps (+33 more)

### Community 9 - "dealbot: find penny items and clearance deals near you"
Cohesion: 0.20
Nodes (9): Alerts on your phone, dealbot: find penny items and clearance deals near you, Hourly alerts on your phone, with no computer running, How it works, Layout, On your phone (iPhone or Android), Price-tag cheat sheet (`dealbot decode`), Quick start (computer) (+1 more)

### Community 20 - "finder.py"
Cohesion: 0.15
Nodes (11): DealFinder, find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), Location, Store (+3 more)

### Community 21 - "partsflip/app.js"
Cohesion: 0.06
Nodes (43): backup(), blobToDataUrl(), dbp, delPhotos(), delUnused(), download(), expenses, expForm (+35 more)

### Community 22 - "gyd"
Cohesion: 0.29
Nodes (10): breakdownHtml(), formData(), ideaList(), tiersHtml(), updatePreview(), updateQuick(), gyd(), priceTiers() (+2 more)

### Community 23 - "bot.py"
Cohesion: 0.12
Nodes (13): Bot, Config, SafetyConfig, DexScreener, evaluate_report(), RugCheck, SafetyVerdict, make_bot() (+5 more)

### Community 24 - "Http"
Cohesion: 0.18
Nodes (9): build(), export(), is_store_deal(), Deal, Sources, run(), SourceStatus, test_export_keeps_store_deals_only() (+1 more)

### Community 26 - "auth.py"
Cohesion: 0.20
Nodes (8): is_signed_in(), login(), _login_error(), login_page(), logout(), require_admin(), _serializer(), _too_many_attempts()

### Community 27 - "PartsFlip GY"
Cohesion: 0.50
Nodes (3): PartsFlip GY, Run, Test

### Community 28 - "Deal"
Cohesion: 0.12
Nodes (19): Chain, chain_for_osm(), detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), _cents() (+11 more)

### Community 29 - "public.py"
Cohesion: 0.08
Nodes (26): checkout(), checkout_cancel(), checkout_success(), checkout_web(), health(), join_page(), manifest(), _page_context() (+18 more)

### Community 30 - "telegram"
Cohesion: 0.06
Nodes (30): build, command, depends_on, env_file, restart, volumes, interval, retries (+22 more)

### Community 31 - "base.py"
Cohesion: 0.12
Nodes (11): _add_missing_columns(), Base, get_db(), init_db(), Draft, _utcnow(), _utcnow(), WebhookEvent (+3 more)

### Community 33 - "test_conversion.py"
Cohesion: 0.17
Nodes (17): PaymentEvent, Subscriber, summarize_event(), _handle_checkout_completed(), _handle_invoice_failed(), _handle_invoice_paid(), _handle_refund(), _handle_subscription_deleted() (+9 more)

### Community 34 - "test_conversion.py"
Cohesion: 0.11
Nodes (7): env(), client(), _event(), test_basil_invoice_and_period_fields(), test_claim_refused_when_not_active(), _web_checkout(), client()

### Community 35 - "partsflip/logic.js"
Cohesion: 0.11
Nodes (34): openReceipt(), batchInfo(), batchOfItems(), CHANNELS, CONDITIONS, COUNTRIES, COURIERS, DEFAULT_SETTINGS (+26 more)

### Community 36 - "renderOutgoing"
Cohesion: 0.15
Nodes (21): esc(), renderIdeas(), renderIncoming(), renderMore(), renderOutgoing(), renderShip(), renderSources(), show() (+13 more)

### Community 37 - "renderSales"
Cohesion: 0.14
Nodes (16): day(), feeOf(), fillSettings(), load(), openSale(), renderSales(), save(), setDutyPlaceholders() (+8 more)

### Community 38 - "services/shop.py"
Cohesion: 0.13
Nodes (8): Order, _utcnow(), pack_price(), set_status(), _enter(), test_order_flow(), test_pack_price_validation(), test_pending_order_limit_per_ip()

### Community 40 - "num"
Cohesion: 0.24
Nodes (27): render(), backupDue(), buyers(), byChannel(), floorPrice(), keptQty(), landedCost(), leftOf() (+19 more)

### Community 42 - "memebot/cli.py"
Cohesion: 0.29
Nodes (6): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge()

### Community 43 - "Portfolio"
Cohesion: 0.23
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 44 - "Settings"
Cohesion: 0.27
Nodes (3): plans(), Settings, Config

### Community 45 - "CART3R Creator — Discord + Telegram Subscription Platform"
Cohesion: 0.10
Nodes (19): AI, Architecture, CART3R Creator — Discord + Telegram Subscription Platform, Conversion channels, Conversion tips (recommended), Dashboard (black + dark crimson), Database, Docker / Cloud (+11 more)

### Community 46 - "CART3R Creator — Project Handoff"
Cohesion: 0.13
Nodes (14): 10. Quick Start for the Next Developer, 11. Contacts / Credentials, 12. Deliverable Manifest, 1. What This Project Is, 2. Current State (Honest), 3. Repository Layout, 4. Runtime Processes, 5. Environment Checklist (+6 more)

### Community 47 - "routers/shop.py"
Cohesion: 0.11
Nodes (5): get_settings(), check_production_secrets(), on_startup(), root(), test_settings_plans()

### Community 48 - "admin.py"
Cohesion: 0.12
Nodes (15): AdminActivity, _utcnow(), create_draft(), dashboard(), draft_action(), list_activity(), list_drafts(), list_payments() (+7 more)

### Community 57 - "Position"
Cohesion: 0.20
Nodes (5): ExecutionConfig, Executor, PaperExecutor, Fill, Position

### Community 58 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

## Knowledge Gaps
- **2 isolated node(s):** `dealbot`, `memebot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 427 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **22 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Portfolio` connect `Portfolio` to `bot.py`, `Bot`, `memebot/cli.py`, `Position`?**
  _High betweenness centrality (0.013) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `Deal` (e.g. with `build()` and `is_store_deal()`) actually correct?**
  _`Deal` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11586452762923351 - nodes in this community are weakly interconnected._
- **Why does `JupiterExecutor` connect `JupiterExecutor` to `PairSnapshot`, `memebot/cli.py`, `Position`, `memebot — Solana memecoin scanner & trading bot`?**
  _High betweenness centrality (0.011) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `Subscriber` (e.g. with `_apply_role()` and `_sync_roles_once()`) actually correct?**
  _`Subscriber` has 15 INFERRED edges - model-reasoned connections that need verification._
- **Should `web/app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.05092592592592592 - nodes in this community are weakly interconnected._