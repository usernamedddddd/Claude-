# Graph Report - Claude-  (2026-12-21)

## Corpus Check
- 98 files · ~58,928 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 4, .webmanifest 2, .example 1)

## Summary
- 1167 nodes · 2868 edges · 57 communities (36 shown, 21 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 176 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `db6bf2ee`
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
- bot.py
- Http
- test_sources_geo.py
- auth.py
- PartsFlip GY
- Deal
- public.py
- telegram
- base.py
- partsflip/sw.js
- test_conversion.py
- app/config.py
- partsflip/logic.js
- renderOutgoing
- renderSales
- services/shop.py
- PairSnapshot
- num
- Bot
- memebot/config.py
- Portfolio
- Settings
- CART3R Creator — Discord + Telegram Subscription Platform
- CART3R Creator — Project Handoff
- routers/shop.py
- admin.py
- static/sw.js
- run_local.sh script

## God Nodes (most connected - your core abstractions)
1. `num()` - 40 edges
2. `Deal` - 34 edges
3. `Subscriber` - 29 edges
4. `PairSnapshot` - 27 edges
5. `render()` - 27 edges
6. `Portfolio` - 23 edges
7. `Position` - 23 edges
8. `Http` - 22 edges
9. `Config` - 22 edges
10. `init_db()` - 20 edges

## Surprising Connections (you probably didn't know these)
- `6. Data Model (Summary)` --references--> `init_db()`  [INFERRED]
  cart3r_creator/docs/HANDOFF.md → cart3r_creator/app/models/base.py
- `Layout` --references--> `JupiterExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Layout` --references--> `PaperExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `8. Known Gaps / Next Work` --references--> `on_member_join()`  [INFERRED]
  cart3r_creator/docs/HANDOFF.md → cart3r_creator/app/bot_discord.py
- `Done in v2.1 (2026-12-21)` --references--> `_add_missing_columns()`  [INFERRED]
  cart3r_creator/docs/HANDOFF.md → cart3r_creator/app/models/base.py

## Import Cycles
- 2-file cycle: `cart3r_creator/app/models/base.py -> cart3r_creator/app/models/draft.py -> cart3r_creator/app/models/base.py`
- 2-file cycle: `cart3r_creator/app/models/base.py -> cart3r_creator/app/models/order.py -> cart3r_creator/app/models/base.py`
- 2-file cycle: `cart3r_creator/app/models/base.py -> cart3r_creator/app/models/payment.py -> cart3r_creator/app/models/base.py`
- 2-file cycle: `cart3r_creator/app/models/base.py -> cart3r_creator/app/models/subscriber.py -> cart3r_creator/app/models/base.py`
- 2-file cycle: `cart3r_creator/app/models/activity.py -> cart3r_creator/app/models/base.py -> cart3r_creator/app/models/activity.py`

## Communities (57 total, 21 thin omitted)

### Community 0 - "PairSnapshot"
Cohesion: 0.16
Nodes (19): EntryConfig, ExitConfig, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap(), snap() (+11 more)

### Community 1 - "sources.py"
Cohesion: 0.13
Nodes (18): clean_text(), _matches_any(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml() (+10 more)

### Community 2 - "dealbot/cli.py"
Cohesion: 0.17
Nodes (14): display(), cmd_deals(), cmd_decode(), cmd_export(), cmd_stores(), cmd_test_alert(), cmd_tips(), cmd_watch() (+6 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.11
Nodes (21): Config, load_config(), _load_file(), rank_deals(), score_deal(), fake_http(), deal(), test_category_filter() (+13 more)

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

### Community 20 - "DealFinder"
Cohesion: 0.26
Nodes (4): DealFinder, Store, State, test_finder_end_to_end()

### Community 21 - "partsflip/app.js"
Cohesion: 0.06
Nodes (43): backup(), blobToDataUrl(), dbp, delPhotos(), delUnused(), download(), expenses, expForm (+35 more)

### Community 22 - "gyd"
Cohesion: 0.29
Nodes (10): breakdownHtml(), formData(), ideaList(), tiersHtml(), updatePreview(), updateQuick(), gyd(), priceTiers() (+2 more)

### Community 23 - "bot.py"
Cohesion: 0.14
Nodes (14): Bot, _build(), cmd_run(), cmd_scan(), main(), Config, load_config(), DexScreener (+6 more)

### Community 24 - "Http"
Cohesion: 0.18
Nodes (9): build(), export(), is_store_deal(), Deal, Sources, run(), SourceStatus, test_export_keeps_store_deals_only() (+1 more)

### Community 25 - "test_sources_geo.py"
Cohesion: 0.16
Nodes (9): find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), Http, test_geocode_zip(), test_haversine() (+1 more)

### Community 26 - "auth.py"
Cohesion: 0.21
Nodes (8): is_signed_in(), login(), _login_error(), login_page(), logout(), require_admin(), _serializer(), _too_many_attempts()

### Community 27 - "PartsFlip GY"
Cohesion: 0.50
Nodes (3): PartsFlip GY, Run, Test

### Community 28 - "Deal"
Cohesion: 0.12
Nodes (20): Chain, chain_for_osm(), detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Location (+12 more)

### Community 29 - "public.py"
Cohesion: 0.11
Nodes (20): checkout(), checkout_cancel(), checkout_success(), checkout_web(), health(), join_page(), manifest(), _page_context() (+12 more)

### Community 30 - "telegram"
Cohesion: 0.06
Nodes (30): build, command, depends_on, env_file, restart, volumes, interval, retries (+22 more)

### Community 31 - "base.py"
Cohesion: 0.11
Nodes (10): AdminActivity, _utcnow(), _add_missing_columns(), Base, get_db(), _utcnow(), _utcnow(), _utcnow() (+2 more)

### Community 33 - "test_conversion.py"
Cohesion: 0.08
Nodes (25): init_db(), PaymentEvent, Subscriber, claim(), _handle_checkout_completed(), _handle_invoice_failed(), _handle_invoice_paid(), _handle_refund() (+17 more)

### Community 34 - "app/config.py"
Cohesion: 0.14
Nodes (6): env(), get_settings(), plans(), draft_reply(), test_settings_plans(), client()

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
Cohesion: 0.15
Nodes (9): Order, create_order(), pack_price(), set_status(), venmo_link(), _enter(), test_order_flow(), test_pack_price_validation() (+1 more)

### Community 39 - "PairSnapshot"
Cohesion: 0.09
Nodes (13): ExecutionConfig, Executor, JupiterExecutor, PaperExecutor, Fill, PairSnapshot, Going live (only after paper results convince you), How it works (+5 more)

### Community 40 - "num"
Cohesion: 0.24
Nodes (27): render(), backupDue(), buyers(), byChannel(), floorPrice(), keptQty(), landedCost(), leftOf() (+19 more)

### Community 42 - "memebot/config.py"
Cohesion: 0.20
Nodes (5): _merge(), SafetyConfig, evaluate_report(), SafetyVerdict, test_safety_verdicts()

### Community 43 - "Portfolio"
Cohesion: 0.15
Nodes (11): cmd_status(), RiskConfig, ClosedTrade, Position, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss() (+3 more)

### Community 45 - "CART3R Creator — Discord + Telegram Subscription Platform"
Cohesion: 0.10
Nodes (19): AI, Architecture, CART3R Creator — Discord + Telegram Subscription Platform, Conversion channels, Conversion tips (recommended), Dashboard (black + dark crimson), Database, Docker / Cloud (+11 more)

### Community 46 - "CART3R Creator — Project Handoff"
Cohesion: 0.13
Nodes (14): 10. Quick Start for the Next Developer, 11. Contacts / Credentials, 12. Deliverable Manifest, 1. What This Project Is, 2. Current State (Honest), 3. Repository Layout, 4. Runtime Processes, 5. Environment Checklist (+6 more)

### Community 47 - "routers/shop.py"
Cohesion: 0.11
Nodes (9): check_production_secrets(), on_startup(), root(), confirm_age(), create_order(), _ctx(), _order(), order_page() (+1 more)

### Community 48 - "admin.py"
Cohesion: 0.26
Nodes (12): Draft, create_draft(), dashboard(), draft_action(), list_activity(), list_drafts(), list_payments(), list_subscribers() (+4 more)

## Knowledge Gaps
- **2 isolated node(s):** `dealbot`, `memebot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 426 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `init_db()` connect `test_conversion.py` to `bot_telegram.py`, `base.py`, `app/config.py`, `CART3R Creator — Project Handoff`, `routers/shop.py`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `Deal` (e.g. with `build()` and `is_store_deal()`) actually correct?**
  _`Deal` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12701612903225806 - nodes in this community are weakly interconnected._
- **Why does `6. Data Model (Summary)` connect `CART3R Creator — Project Handoff` to `test_conversion.py`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Are the 15 inferred relationships involving `Subscriber` (e.g. with `_apply_role()` and `_sync_roles_once()`) actually correct?**
  _`Subscriber` has 15 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10897435897435898 - nodes in this community are weakly interconnected._