# Graph Report - Claude-  (2026-12-14)

## Corpus Check
- 93 files · ~57,245 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1226 nodes · 3323 edges · 62 communities (46 shown, 16 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 191 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ef13d2de`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- PairSnapshot
- Deal
- evaluate_report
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
- orders.py
- dropship/cli.py
- app.py
- _admin_routes
- marketing.py
- dropship/__init__.py
- Position
- test_strategy.py
- Deployment
- test_extract_pricing.py
- admin.js
- SupplierError
- test_shopify.py
- research.py
- shopify.py
- finder.py
- client
- .scan
- bot.py
- export.py
- storefront.py
- PairSnapshot
- db.py
- dropship
- security.py
- list_product
- test_integrations.py
- json
- mark_paid
- finance.py
- time
- _bad
- sync_orders
- Dropship OS on Shopify — short design
- audit
- dropship/config.py
- test_api.py
- memebot — Solana memecoin scanner & trading bot
- verify_webhook
- .handler

## God Nodes (most connected - your core abstractions)
1. `_admin_routes()` - 66 edges
2. `row()` - 59 edges
3. `rows()` - 45 edges
4. `Deal` - 34 edges
5. `audit()` - 28 edges
6. `PairSnapshot` - 27 edges
7. `get()` - 26 edges
8. `import_order()` - 23 edges
9. `Position` - 23 edges
10. `Portfolio` - 23 edges

## Surprising Connections (you probably didn't know these)
- `Task 3: Order import` --references--> `email_customer()`  [INFERRED]
  docs/superpowers/plans/2026-12-14-dropship-shopify.md → dropship/dropship/orders.py
- `Task 5: Wiring: webhook, agent, settings, CLI, admin, docs` --references--> `sync_orders()`  [INFERRED]
  docs/superpowers/plans/2026-12-14-dropship-shopify.md → dropship/dropship/shopify.py
- `Layout` --references--> `JupiterExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Task 4: Fulfillment + refunds` --references--> `set_tracking()`  [INFERRED]
  docs/superpowers/plans/2026-12-14-dropship-shopify.md → dropship/dropship/orders.py
- `Task 1: Schema + Shopify client` --references--> `init()`  [INFERRED]
  docs/superpowers/plans/2026-12-14-dropship-shopify.md → dropship/dropship/db.py

## Import Cycles
- 2-file cycle: `dropship/dropship/orders.py -> dropship/dropship/shopify.py -> dropship/dropship/orders.py`
- 3-file cycle: `dropship/dropship/orders.py -> dropship/dropship/payments.py -> dropship/dropship/shopify.py -> dropship/dropship/orders.py`

## Communities (62 total, 16 thin omitted)

### Community 0 - "PairSnapshot"
Cohesion: 0.16
Nodes (3): ExecutionConfig, JupiterExecutor, test_buy_signs_and_sends()

### Community 1 - "Deal"
Cohesion: 0.13
Nodes (19): clean_text(), _matches_any(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml() (+11 more)

### Community 2 - "evaluate_report"
Cohesion: 0.67
Nodes (3): evaluate_report(), SafetyVerdict, test_safety_verdicts()

### Community 3 - "test_finder_cli.py"
Cohesion: 0.14
Nodes (20): Config, load_config(), _load_file(), rank_deals(), score_deal(), deal(), test_category_filter(), test_cli_decode() (+12 more)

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

### Community 20 - "orders.py"
Cohesion: 0.16
Nodes (28): Safety rules enforced in code, order_agent(), cancel(), notify(), tx(), cancel(), checkout(), complete_delivered() (+20 more)

### Community 21 - "dropship/cli.py"
Cohesion: 0.22
Nodes (11): cmd_backup(), cmd_cj_check(), cmd_create_user(), cmd_gen_key(), cmd_init(), cmd_report(), cmd_send_outbox(), cmd_serve() (+3 more)

### Community 22 - "app.py"
Cohesion: 0.07
Nodes (45): CampaignIn, CheckoutIn, ContactIn, create_app(), guard(), Cred, CsvImport, CsvText (+37 more)

### Community 23 - "_admin_routes"
Cohesion: 0.11
Nodes (26): _admin_routes(), agent_runs(), approvals(), audit_log(), creatives(), cred_set(), delivered(), listings() (+18 more)

### Community 24 - "marketing.py"
Cohesion: 0.15
Nodes (14): marketing_agent(), campaign_create(), campaigns(), creatives_make(), launch(), budget_advice(), create_campaign(), generate_creatives() (+6 more)

### Community 25 - "dropship/__init__.py"
Cohesion: 0.09
Nodes (22): breakeven_cpa(), charm(), payment_fee(), PriceQuote, quote(), _clamp(), _in_season(), score_product() (+14 more)

### Community 26 - "Position"
Cohesion: 0.15
Nodes (11): cmd_status(), RiskConfig, ClosedTrade, Position, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss() (+3 more)

### Community 27 - "test_strategy.py"
Cohesion: 0.20
Nodes (18): EntryConfig, ExitConfig, exit_signal(), ExitSignal, momentum_score(), make_snap(), snap(), pos() (+10 more)

### Community 28 - "Deployment"
Cohesion: 0.05
Nodes (35): API reference, Architecture and decisions, Decisions and why, Known limits, Order lifecycle, Overview, Scoring, 1. Server setup (Ubuntu example) (+27 more)

### Community 29 - "test_extract_pricing.py"
Cohesion: 0.12
Nodes (19): Chain, chain_for_osm(), detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), _cents() (+11 more)

### Community 30 - "admin.js"
Cohesion: 0.18
Nodes (22): act(), api(), can(), chart(), drawer(), esc(), get(), money() (+14 more)

### Community 31 - "SupplierError"
Cohesion: 0.09
Nodes (13): NotConfigured, SupplierAdapter, SupplierError, SupplierOrderResult, SupplierProduct, TrackingInfo, _cents(), CJAdapter (+5 more)

### Community 32 - "test_shopify.py"
Cohesion: 0.16
Nodes (23): import_order(), fulfilled(), fulfillment_orders(), gql(), order_node(), handler(), signed(), submitted() (+15 more)

### Community 33 - "research.py"
Cohesion: 0.20
Nodes (11): cj_search(), import_csv(), cmd_demo(), cmd_import_csv(), ensure_supplier(), niche_summary(), rescore(), upsert_products() (+3 more)

### Community 34 - "shopify.py"
Cohesion: 0.21
Nodes (13): _amount(), cents(), _client(), configured(), fetch_order(), money(), push_listing(), push_tracking() (+5 more)

### Community 35 - "finder.py"
Cohesion: 0.14
Nodes (12): DealFinder, find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), Location, Store (+4 more)

### Community 36 - "client"
Cohesion: 0.16
Nodes (14): agent_toggle(), settings_set(), set_setting(), Client, client(), _create_product(), valid_shop(), test_client_credentials_exchange_when_no_token() (+6 more)

### Community 38 - "bot.py"
Cohesion: 0.11
Nodes (15): Bot, _build(), cmd_run(), cmd_scan(), main(), Config, load_config(), _merge() (+7 more)

### Community 39 - "export.py"
Cohesion: 0.13
Nodes (10): build(), export(), is_store_deal(), Http, Deal, Sources, run(), SourceStatus (+2 more)

### Community 40 - "storefront.py"
Cohesion: 0.17
Nodes (9): logo(), generate(), generate_or(), LLMUnavailable, create_store(), listing_copy(), logo_svg(), slugify() (+1 more)

### Community 41 - "PairSnapshot"
Cohesion: 0.19
Nodes (6): Executor, PaperExecutor, Fill, PairSnapshot, entry_rejection(), Layout

### Community 42 - "db.py"
Cohesion: 0.26
Nodes (9): shopify_webhook(), stripe_webhook(), backup(), closing(), connect(), get_setting(), init(), get_credential() (+1 more)

### Community 45 - "security.py"
Cohesion: 0.09
Nodes (20): brand_ideas(), login(), logout(), settings_get(), role(), dep(), credential_status(), _fernet() (+12 more)

### Community 46 - "list_product"
Cohesion: 0.24
Nodes (11): Task 2: Product push + price sync, list_product(), api(), configured(), listed(), product_created(), test_half_pushed_listing_is_kept_and_retry_finishes_it(), test_list_product_pushes_draft_to_shopify() (+3 more)

### Community 47 - "test_integrations.py"
Cohesion: 0.11
Nodes (18): Task 4: Fulfillment + refunds, checkout(), items(), create_checkout(), PaymentError, provider(), refund(), verify_stripe_signature() (+10 more)

### Community 48 - "json"
Cohesion: 0.19
Nodes (13): ceo_cycle(), customer_service(), financial_agent(), market_research(), pricing_agent(), product_hunter(), run_agent(), store_builder() (+5 more)

### Community 49 - "mark_paid"
Cohesion: 0.28
Nodes (12): mark_paid(), _order(), test_checkout_is_idempotent(), test_checkout_validation(), test_detect_stuck_orders(), test_finance_uses_recorded_numbers_only(), test_fraud_flags(), test_full_manual_fulfilment_flow() (+4 more)

### Community 50 - "finance.py"
Cohesion: 0.34
Nodes (9): optimization_agent(), fin(), overview(), campaign_performance(), daily_series(), product_profitability(), _range(), report() (+1 more)

### Community 51 - "time"
Cohesion: 0.22
Nodes (14): agent_list(), listing_shopify_push(), order_get(), product_get(), ticket(), row(), lookup_order(), open_ticket() (+6 more)

### Community 52 - "_bad"
Cohesion: 0.25
Nodes (7): decide(), listing_create(), spend(), spend_csv(), store_create(), ticket_reply(), _bad()

### Community 53 - "sync_orders"
Cohesion: 0.20
Nodes (8): Dropship OS Shopify Integration Implementation Plan, Global Constraints, Review Focus, Task 1: Schema + Shopify client, Task 3: Order import, Task 5: Wiring: webhook, agent, settings, CLI, admin, docs, ShopifyError, sync_orders()

### Community 54 - "Dropship OS on Shopify — short design"
Cohesion: 0.50
Nodes (3): Approaches, Decided how, Dropship OS on Shopify — short design

### Community 55 - "audit"
Cohesion: 0.20
Nodes (9): campaign_status(), expense(), listing_patch(), product_status(), store_status(), user_create(), audit(), set_status() (+1 more)

### Community 56 - "dropship/config.py"
Cohesion: 0.22
Nodes (4): reload(), Settings, env(), owner()

### Community 57 - "test_api.py"
Cohesion: 0.33
Nodes (5): login(), test_auth_csrf_and_roles(), test_ceo_cycle_runs_without_credentials(), test_end_to_end_store_checkout_and_approval(), test_settings_only_known_keys()

### Community 58 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.33
Nodes (5): Going live (only after paper results convince you), How it works, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `dropship`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 363 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `decide()` connect `orders.py` to `shopify.py`, `list_product`, `json`, `mark_paid`, `time`, `_bad`, `audit`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._
- **What connects `dealbot`, `memebot`, `dropship` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Deal` be split into smaller, more focused modules?**
  _Cohesion score 0.13118279569892474 - nodes in this community are weakly interconnected._
- **Why does `_admin_routes()` connect `_admin_routes` to `research.py`, `client`, `security.py`, `json`, `finance.py`, `time`, `orders.py`, `_bad`, `app.py`, `audit`, `marketing.py`, `SupplierError`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1425287356321839 - nodes in this community are weakly interconnected._
- **Why does `Architecture and decisions` connect `Deployment` to `orders.py`?**
  _High betweenness centrality (0.029) - this node is a cross-community bridge._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.06479113384484228 - nodes in this community are weakly interconnected._