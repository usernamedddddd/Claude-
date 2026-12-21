# Graph Report - Claude-  (2026-12-21)

## Corpus Check
- 93 files · ~56,363 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 4, .webmanifest 2, .example 1)

## Summary
- 1126 nodes · 2737 edges · 57 communities (39 shown, 18 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 170 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `383e7332`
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
- DealFinder
- partsflip/app.js
- gyd
- test_bot.py
- Http
- test_sources_geo.py
- admin.py
- PartsFlip GY
- Deal
- public.py
- telegram
- base.py
- partsflip/sw.js
- Subscriber
- app/config.py
- partsflip/logic.js
- renderOutgoing
- renderSales
- test_conversion.py
- JupiterExecutor
- num
- Bot
- bot.py
- Portfolio
- Position
- CART3R Creator — Discord + Telegram Subscription Platform
- CART3R Creator — Project Handoff
- init_db
- membership.py
- memebot — Solana memecoin scanner & trading bot
- static/sw.js
- run_local.sh script

## God Nodes (most connected - your core abstractions)
1. `num()` - 40 edges
2. `Deal` - 34 edges
3. `Subscriber` - 29 edges
4. `PairSnapshot` - 27 edges
5. `render()` - 27 edges
6. `Position` - 23 edges
7. `Portfolio` - 23 edges
8. `Config` - 22 edges
9. `Http` - 22 edges
10. `init_db()` - 20 edges

## Surprising Connections (you probably didn't know these)
- `Layout` --references--> `PaperExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Layout` --references--> `JupiterExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `6. Data Model (Summary)` --references--> `init_db()`  [INFERRED]
  cart3r_creator/docs/HANDOFF.md → cart3r_creator/app/models/base.py
- `8. Known Gaps / Next Work` --references--> `on_member_join()`  [INFERRED]
  cart3r_creator/docs/HANDOFF.md → cart3r_creator/app/bot_discord.py
- `Done in v2.1 (2026-12-21)` --references--> `_add_missing_columns()`  [INFERRED]
  cart3r_creator/docs/HANDOFF.md → cart3r_creator/app/models/base.py

## Import Cycles
- 2-file cycle: `cart3r_creator/app/models/base.py -> cart3r_creator/app/models/draft.py -> cart3r_creator/app/models/base.py`
- 2-file cycle: `cart3r_creator/app/models/base.py -> cart3r_creator/app/models/payment.py -> cart3r_creator/app/models/base.py`
- 2-file cycle: `cart3r_creator/app/models/base.py -> cart3r_creator/app/models/subscriber.py -> cart3r_creator/app/models/base.py`
- 2-file cycle: `cart3r_creator/app/models/activity.py -> cart3r_creator/app/models/base.py -> cart3r_creator/app/models/activity.py`

## Communities (57 total, 18 thin omitted)

### Community 0 - "PairSnapshot"
Cohesion: 0.17
Nodes (20): EntryConfig, ExitConfig, PairSnapshot, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap() (+12 more)

### Community 1 - "sources.py"
Cohesion: 0.18
Nodes (5): _id(), _parse_date(), _repair_xml(), _scan_feed(), _tag()

### Community 2 - "dealbot/cli.py"
Cohesion: 0.12
Nodes (19): Chain, display(), cmd_deals(), cmd_decode(), cmd_stores(), cmd_test_alert(), cmd_tips(), cmd_watch() (+11 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.17
Nodes (16): Config, load_config(), _load_file(), _matches_any(), rank_deals(), score_deal(), deal(), test_category_filter() (+8 more)

### Community 4 - "web/app.js"
Cohesion: 0.05
Nodes (66): ago(), CAT, catFilter, directionsUrl(), esc(), fetchJson(), geocode(), init() (+58 more)

### Community 5 - "entry"
Cohesion: 0.04
Nodes (45): chain, entry, allowed_quote_symbols, max_age_minutes, max_liquidity_usd, max_market_cap_usd, max_price_change_m5_pct, min_age_minutes (+37 more)

### Community 6 - "bot_telegram.py"
Cohesion: 0.06
Nodes (39): _apply_role(), _checkout_message(), claim_cmd(), main(), on_member_join(), on_ready(), _plan_autocomplete(), PlanButton (+31 more)

### Community 7 - "env"
Cohesion: 0.05
Nodes (39): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, DEALBOT_ALERT_MIN_SCORE (+31 more)

### Community 8 - "steps"
Cohesion: 0.06
Nodes (41): concurrency, cancel-in-progress, group, environment, if, needs, runs-on, steps (+33 more)

### Community 9 - "dealbot: find penny items and clearance deals near you"
Cohesion: 0.20
Nodes (9): Alerts on your phone, dealbot: find penny items and clearance deals near you, Hourly alerts on your phone, with no computer running, How it works, Layout, On your phone (iPhone or Android), Price-tag cheat sheet (`dealbot decode`), Quick start (computer) (+1 more)

### Community 20 - "DealFinder"
Cohesion: 0.26
Nodes (4): DealFinder, Store, State, test_finder_end_to_end()

### Community 21 - "partsflip/app.js"
Cohesion: 0.06
Nodes (43): backup(), blobToDataUrl(), dbp, delPhotos(), delUnused(), download(), expenses, expForm (+35 more)

### Community 22 - "gyd"
Cohesion: 0.29
Nodes (10): breakdownHtml(), formData(), ideaList(), tiersHtml(), updatePreview(), updateQuick(), gyd(), priceTiers() (+2 more)

### Community 23 - "test_bot.py"
Cohesion: 0.15
Nodes (11): Config, SafetyConfig, evaluate_report(), RugCheck, SafetyVerdict, make_bot(), Market, raw_pair() (+3 more)

### Community 24 - "Http"
Cohesion: 0.11
Nodes (13): cmd_export(), build(), export(), is_store_deal(), Http, feed_name(), Sources, run() (+5 more)

### Community 25 - "test_sources_geo.py"
Cohesion: 0.16
Nodes (16): chain_for_osm(), find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), parse_feed(), test_chain_for_osm() (+8 more)

### Community 26 - "admin.py"
Cohesion: 0.10
Nodes (16): root(), dashboard(), list_activity(), list_drafts(), list_payments(), list_subscribers(), overview(), _share_links() (+8 more)

### Community 27 - "PartsFlip GY"
Cohesion: 0.50
Nodes (3): PartsFlip GY, Run, Test

### Community 28 - "Deal"
Cohesion: 0.13
Nodes (21): detect_chains(), categorize(), clean_text(), enrich(), find_prices(), mentions_location(), Deal, Location (+13 more)

### Community 29 - "public.py"
Cohesion: 0.10
Nodes (20): checkout(), checkout_cancel(), checkout_success(), checkout_web(), health(), join_page(), manifest(), _page_context() (+12 more)

### Community 30 - "telegram"
Cohesion: 0.06
Nodes (30): build, command, depends_on, env_file, restart, volumes, interval, retries (+22 more)

### Community 31 - "base.py"
Cohesion: 0.14
Nodes (9): _utcnow(), Base, get_db(), Draft, _utcnow(), _utcnow(), WebhookEvent, _utcnow() (+1 more)

### Community 33 - "Subscriber"
Cohesion: 0.17
Nodes (15): PaymentEvent, Subscriber, summarize_event(), _handle_checkout_completed(), _handle_invoice_failed(), _handle_invoice_paid(), _handle_refund(), _handle_subscription_deleted() (+7 more)

### Community 34 - "app/config.py"
Cohesion: 0.11
Nodes (7): env(), get_settings(), plans(), Settings, Config, draft_reply(), test_settings_plans()

### Community 35 - "partsflip/logic.js"
Cohesion: 0.11
Nodes (34): openReceipt(), batchInfo(), batchOfItems(), CHANNELS, CONDITIONS, COUNTRIES, COURIERS, DEFAULT_SETTINGS (+26 more)

### Community 36 - "renderOutgoing"
Cohesion: 0.15
Nodes (21): esc(), renderIdeas(), renderIncoming(), renderMore(), renderOutgoing(), renderShip(), renderSources(), show() (+13 more)

### Community 37 - "renderSales"
Cohesion: 0.14
Nodes (16): day(), feeOf(), fillSettings(), load(), openSale(), renderSales(), save(), setDutyPlaceholders() (+8 more)

### Community 38 - "test_conversion.py"
Cohesion: 0.12
Nodes (7): claim(), client(), _event(), test_basil_invoice_and_period_fields(), test_claim_refused_when_not_active(), test_web_purchase_claim_flow(), _web_checkout()

### Community 39 - "JupiterExecutor"
Cohesion: 0.16
Nodes (3): ExecutionConfig, JupiterExecutor, test_buy_signs_and_sends()

### Community 40 - "num"
Cohesion: 0.24
Nodes (27): render(), backupDue(), buyers(), byChannel(), floorPrice(), keptQty(), landedCost(), leftOf() (+19 more)

### Community 41 - "Bot"
Cohesion: 0.15
Nodes (3): Bot, Candidate, DexScreener

### Community 42 - "bot.py"
Cohesion: 0.14
Nodes (6): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge()

### Community 43 - "Portfolio"
Cohesion: 0.21
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 44 - "Position"
Cohesion: 0.18
Nodes (4): Executor, PaperExecutor, Fill, Position

### Community 45 - "CART3R Creator — Discord + Telegram Subscription Platform"
Cohesion: 0.11
Nodes (18): AI, Architecture, CART3R Creator — Discord + Telegram Subscription Platform, Conversion channels, Conversion tips (recommended), Dashboard (black + dark crimson), Database, Docker / Cloud (+10 more)

### Community 46 - "CART3R Creator — Project Handoff"
Cohesion: 0.13
Nodes (14): 10. Quick Start for the Next Developer, 11. Contacts / Credentials, 12. Deliverable Manifest, 1. What This Project Is, 2. Current State (Honest), 3. Repository Layout, 4. Runtime Processes, 5. Environment Checklist (+6 more)

### Community 47 - "init_db"
Cohesion: 0.20
Nodes (6): check_production_secrets(), on_startup(), _add_missing_columns(), init_db(), _checkout_event(), test_checkout_activates_subscriber()

### Community 48 - "membership.py"
Cohesion: 0.25
Nodes (4): AdminActivity, create_draft(), draft_action(), log_activity()

### Community 49 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

## Knowledge Gaps
- **2 isolated node(s):** `dealbot`, `memebot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 417 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `JupiterExecutor` connect `JupiterExecutor` to `PairSnapshot`, `bot.py`, `Position`, `memebot — Solana memecoin scanner & trading bot`?**
  _High betweenness centrality (0.020) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `Deal` (e.g. with `build()` and `is_store_deal()`) actually correct?**
  _`Deal` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `dealbot/cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11522048364153627 - nodes in this community are weakly interconnected._
- **Why does `PairSnapshot` connect `PairSnapshot` to `JupiterExecutor`, `Bot`, `bot.py`, `Position`?**
  _High betweenness centrality (0.016) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `Subscriber` (e.g. with `_apply_role()` and `_sync_roles_once()`) actually correct?**
  _`Subscriber` has 15 INFERRED edges - model-reasoned connections that need verification._
- **Should `web/app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.05092592592592592 - nodes in this community are weakly interconnected._