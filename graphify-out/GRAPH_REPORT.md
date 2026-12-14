# Graph Report - Claude-  (2026-12-14)

## Corpus Check
- 88 files · ~50,802 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1119 nodes · 2984 edges · 45 communities (31 shown, 14 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 171 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ffbc0b4d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- PairSnapshot
- Deal
- bot.py
- test_finder_cli.py
- app.js
- entry
- dealbot/cli.py
- env
- steps
- dealbot: find penny items and clearance deals near you
- FakeHttp
- package.json
- CLAUDE.md
- .claude/CLAUDE.md
- sw.js
- dealbot
- memebot
- time
- dropship/cli.py
- app.py
- _admin_routes
- json
- dropship/__init__.py
- Position
- test_strategy.py
- Deployment
- test_extract_pricing.py
- admin.js
- csv_feed.py
- DealFinder
- base.py
- SupplierError
- geo.py
- Http
- .scan
- memebot/cli.py
- export.py
- test_integrations.py
- memebot — Solana memecoin scanner & trading bot
- RateLimiter
- dropship

## God Nodes (most connected - your core abstractions)
1. `_admin_routes()` - 65 edges
2. `rows()` - 42 edges
3. `row()` - 42 edges
4. `Deal` - 34 edges
5. `audit()` - 27 edges
6. `SupplierError` - 27 edges
7. `PairSnapshot` - 27 edges
8. `get()` - 23 edges
9. `CJAdapter` - 23 edges
10. `Position` - 23 edges

## Surprising Connections (you probably didn't know these)
- `Layout` --references--> `PaperExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Layout` --references--> `JupiterExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Scoring` --references--> `score_product()`  [INFERRED]
  dropship/docs/ARCHITECTURE.md → dropship/dropship/scoring.py
- `What's in it` --references--> `market_research()`  [INFERRED]
  dropship/README.md → dropship/dropship/agents.py
- `Safety rules enforced in code` --references--> `request_approval()`  [INFERRED]
  dropship/docs/ARCHITECTURE.md → dropship/dropship/orders.py

## Import Cycles
- None detected.

## Communities (45 total, 14 thin omitted)

### Community 0 - "PairSnapshot"
Cohesion: 0.11
Nodes (7): ExecutionConfig, Executor, JupiterExecutor, PaperExecutor, Fill, PairSnapshot, test_buy_signs_and_sends()

### Community 1 - "Deal"
Cohesion: 0.11
Nodes (19): Deal, feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml(), _scan_feed() (+11 more)

### Community 2 - "bot.py"
Cohesion: 0.12
Nodes (13): Bot, Config, SafetyConfig, DexScreener, evaluate_report(), RugCheck, SafetyVerdict, make_bot() (+5 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.14
Nodes (21): Config, load_config(), _load_file(), _matches_any(), rank_deals(), score_deal(), deal(), test_category_filter() (+13 more)

### Community 4 - "app.js"
Cohesion: 0.06
Nodes (63): ago(), CAT, catFilter, directionsUrl(), esc(), fetchJson(), geocode(), init() (+55 more)

### Community 5 - "entry"
Cohesion: 0.04
Nodes (45): chain, entry, allowed_quote_symbols, max_age_minutes, max_liquidity_usd, max_market_cap_usd, max_price_change_m5_pct, min_age_minutes (+37 more)

### Community 6 - "dealbot/cli.py"
Cohesion: 0.17
Nodes (14): display(), cmd_deals(), cmd_decode(), cmd_export(), cmd_stores(), cmd_test_alert(), cmd_tips(), cmd_watch() (+6 more)

### Community 7 - "env"
Cohesion: 0.05
Nodes (39): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, DEALBOT_ALERT_MIN_SCORE (+31 more)

### Community 8 - "steps"
Cohesion: 0.06
Nodes (35): concurrency, cancel-in-progress, group, environment, if, needs, runs-on, steps (+27 more)

### Community 9 - "dealbot: find penny items and clearance deals near you"
Cohesion: 0.20
Nodes (9): Alerts on your phone, dealbot: find penny items and clearance deals near you, Hourly alerts on your phone, with no computer running, How it works, Layout, On your phone (iPhone or Android), Price-tag cheat sheet (`dealbot decode`), Quick start (computer) (+1 more)

### Community 20 - "time"
Cohesion: 0.06
Nodes (68): Safety rules enforced in code, order_agent(), cancel(), order_get(), ticket(), user_create(), stripe_webhook(), audit() (+60 more)

### Community 21 - "dropship/cli.py"
Cohesion: 0.06
Nodes (46): ceo_cycle(), customer_service(), financial_agent(), market_research(), product_hunter(), run_agent(), store_builder(), supplier_agent() (+38 more)

### Community 22 - "app.py"
Cohesion: 0.06
Nodes (55): CampaignIn, CheckoutIn, ContactIn, create_app(), guard(), Cred, CsvImport, CsvText (+47 more)

### Community 23 - "_admin_routes"
Cohesion: 0.05
Nodes (58): marketing_agent(), optimization_agent(), _admin_routes(), agent_runs(), agent_toggle(), approvals(), audit_log(), campaign_create() (+50 more)

### Community 24 - "json"
Cohesion: 0.06
Nodes (33): clean_text(), Architecture and decisions, Decisions and why, Known limits, Order lifecycle, Overview, Scoring, brand_ideas() (+25 more)

### Community 25 - "dropship/__init__.py"
Cohesion: 0.12
Nodes (19): pricing_agent(), breakeven_cpa(), charm(), payment_fee(), PriceQuote, quote(), _clamp(), _in_season() (+11 more)

### Community 26 - "Position"
Cohesion: 0.15
Nodes (11): cmd_status(), RiskConfig, ClosedTrade, Position, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss() (+3 more)

### Community 27 - "test_strategy.py"
Cohesion: 0.16
Nodes (19): EntryConfig, ExitConfig, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap(), snap() (+11 more)

### Community 28 - "Deployment"
Cohesion: 0.07
Nodes (23): API reference, 1. Server setup (Ubuntu example), 2. Run the app (systemd), 3. HTTPS (Caddy), 4. Payments, 5. Scheduled jobs (crontab of the service user), 6. Docker (alternative), Deployment (+15 more)

### Community 29 - "test_extract_pricing.py"
Cohesion: 0.16
Nodes (17): detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Location, _cents(), decode_price() (+9 more)

### Community 30 - "admin.js"
Cohesion: 0.18
Nodes (22): act(), api(), can(), chart(), drawer(), esc(), get(), money() (+14 more)

### Community 31 - "csv_feed.py"
Cohesion: 0.14
Nodes (6): NotConfigured, _cents(), CsvFeedAdapter, _num(), parse(), test_csv_parse_validates()

### Community 32 - "DealFinder"
Cohesion: 0.22
Nodes (4): DealFinder, Store, State, test_finder_end_to_end()

### Community 33 - "base.py"
Cohesion: 0.19
Nodes (5): SupplierAdapter, SupplierOrderRequest, SupplierOrderResult, SupplierProduct, TrackingInfo

### Community 34 - "SupplierError"
Cohesion: 0.30
Nodes (4): SupplierError, _cents(), CJAdapter, create_order()

### Community 35 - "geo.py"
Cohesion: 0.21
Nodes (9): Chain, chain_for_osm(), find_stores(), haversine_miles(), overpass_query(), parse_overpass(), test_chain_for_osm(), test_haversine() (+1 more)

### Community 36 - "Http"
Cohesion: 0.25
Nodes (3): geocode(), Http, test_geocode_zip()

### Community 38 - "memebot/cli.py"
Cohesion: 0.29
Nodes (6): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge()

### Community 39 - "export.py"
Cohesion: 0.27
Nodes (6): build(), export(), is_store_deal(), run(), SourceStatus, test_export_keeps_store_deals_only()

### Community 40 - "test_integrations.py"
Cohesion: 0.31
Nodes (9): OrderLine, cj(), ok(), _sign(), test_cj_auth_then_search_and_order(), handler(), test_cj_errors_surface(), test_cj_requires_key() (+1 more)

### Community 41 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `dropship`, `memebot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 340 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `_admin_routes()` connect `_admin_routes` to `time`, `dropship/cli.py`, `app.py`, `json`, `csv_feed.py`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **What connects `dealbot`, `dropship`, `memebot` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `PairSnapshot` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._
- **Why does `PairSnapshot` connect `PairSnapshot` to `test_strategy.py`, `bot.py`, `Position`, `.scan`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Should `Deal` be split into smaller, more focused modules?**
  _Cohesion score 0.11379800853485064 - nodes in this community are weakly interconnected._
- **Should `bot.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11746031746031746 - nodes in this community are weakly interconnected._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14112903225806453 - nodes in this community are weakly interconnected._