# Graph Report - Claude-  (2026-12-18)

## Corpus Check
- 56 files · ~40,641 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 5 file(s) not represented in the graph (top: (none) 2, .webmanifest 2, .toml 1)

## Summary
- 763 nodes · 1897 edges · 43 communities (28 shown, 15 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 129 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `92f6a115`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- PairSnapshot
- sources.py
- dealbot/cli.py
- test_finder_cli.py
- web/app.js
- entry
- JupiterExecutor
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
- DealFinder
- partsflip/app.js
- finder.py
- test_bot.py
- Deal
- Http
- bot.py
- PartsFlip GY
- test_extract_pricing.py
- Bot
- Portfolio
- memebot/cli.py
- partsflip/sw.js
- partsflip/logic.js
- renderOutgoing
- render
- gyd
- safety.py
- renderSales
- memebot — Solana memecoin scanner & trading bot

## God Nodes (most connected - your core abstractions)
1. `num()` - 35 edges
2. `Deal` - 34 edges
3. `PairSnapshot` - 27 edges
4. `render()` - 24 edges
5. `Position` - 23 edges
6. `Portfolio` - 23 edges
7. `Http` - 22 edges
8. `Config` - 22 edges
9. `Bot` - 19 edges
10. `JupiterExecutor` - 19 edges

## Surprising Connections (you probably didn't know these)
- `Layout` --references--> `PaperExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Layout` --references--> `JupiterExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `make_bot()` --calls--> `Config`  [EXTRACTED]
  tests/test_bot.py → memebot/config.py
- `make_bot()` --calls--> `RugCheck`  [EXTRACTED]
  tests/test_bot.py → memebot/safety.py
- `make_bot()` --calls--> `PaperExecutor`  [EXTRACTED]
  tests/test_bot.py → memebot/executors.py

## Import Cycles
- None detected.

## Communities (43 total, 15 thin omitted)

### Community 0 - "PairSnapshot"
Cohesion: 0.17
Nodes (19): EntryConfig, ExitConfig, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap(), snap() (+11 more)

### Community 1 - "sources.py"
Cohesion: 0.18
Nodes (10): clean_text(), feed_name(), _id(), _parse_date(), parse_feed(), _repair_xml(), _scan_feed(), _tag() (+2 more)

### Community 2 - "dealbot/cli.py"
Cohesion: 0.12
Nodes (21): Chain, display(), cmd_deals(), cmd_decode(), cmd_export(), cmd_stores(), cmd_test_alert(), cmd_tips() (+13 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.17
Nodes (16): Config, _matches_any(), rank_deals(), score_deal(), fake_http(), deal(), test_category_filter(), test_notifier_sends() (+8 more)

### Community 4 - "web/app.js"
Cohesion: 0.05
Nodes (66): ago(), CAT, catFilter, directionsUrl(), esc(), fetchJson(), geocode(), init() (+58 more)

### Community 5 - "entry"
Cohesion: 0.04
Nodes (45): chain, entry, allowed_quote_symbols, max_age_minutes, max_liquidity_usd, max_market_cap_usd, max_price_change_m5_pct, min_age_minutes (+37 more)

### Community 6 - "JupiterExecutor"
Cohesion: 0.26
Nodes (3): ExecutionConfig, JupiterExecutor, test_buy_signs_and_sends()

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
Cohesion: 0.21
Nodes (4): DealFinder, Store, State, test_finder_end_to_end()

### Community 21 - "partsflip/app.js"
Cohesion: 0.05
Nodes (43): day(), dbp, delPhotos(), expenses, expForm, extraLines, fillSettings(), fillShipmentSelect() (+35 more)

### Community 22 - "finder.py"
Cohesion: 0.18
Nodes (16): find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), Location, parse_reddit(), test_geocode_zip() (+8 more)

### Community 23 - "test_bot.py"
Cohesion: 0.22
Nodes (5): make_bot(), Market, raw_pair(), test_buys_safe_token_skips_unsafe_and_takes_profit(), test_liquidity_pull_triggers_exit()

### Community 24 - "Deal"
Cohesion: 0.17
Nodes (9): build(), export(), is_store_deal(), Deal, Sources, run(), SourceStatus, test_export_keeps_store_deals_only() (+1 more)

### Community 26 - "bot.py"
Cohesion: 0.26
Nodes (5): Executor, PaperExecutor, Fill, PairSnapshot, Position

### Community 27 - "PartsFlip GY"
Cohesion: 0.50
Nodes (3): PartsFlip GY, Run, Test

### Community 28 - "test_extract_pricing.py"
Cohesion: 0.13
Nodes (18): chain_for_osm(), detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), _cents(), decode_price() (+10 more)

### Community 29 - "Bot"
Cohesion: 0.16
Nodes (3): Bot, Candidate, DexScreener

### Community 30 - "Portfolio"
Cohesion: 0.35
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 31 - "memebot/cli.py"
Cohesion: 0.16
Nodes (7): _build(), cmd_run(), cmd_scan(), main(), Config, load_config(), _merge()

### Community 35 - "partsflip/logic.js"
Cohesion: 0.14
Nodes (40): applyShipments(), buyers(), byChannel(), CHANNELS, CONDITIONS, daysToSell(), DEFAULT_SETTINGS, EXPENSE_CATS (+32 more)

### Community 36 - "renderOutgoing"
Cohesion: 0.15
Nodes (22): esc(), feeOf(), ideaList(), renderIdeas(), renderIncoming(), renderMore(), renderOutgoing(), renderShip() (+14 more)

### Community 37 - "render"
Cohesion: 0.34
Nodes (14): host(), isUrl(), openSale(), render(), floorPrice(), leftOf(), lowStock(), profit() (+6 more)

### Community 38 - "gyd"
Cohesion: 0.29
Nodes (11): breakdownHtml(), formData(), tiersHtml(), updatePreview(), updateQuick(), fitment(), gyd(), listingText() (+3 more)

### Community 39 - "safety.py"
Cohesion: 0.36
Nodes (5): SafetyConfig, evaluate_report(), RugCheck, SafetyVerdict, test_safety_verdicts()

### Community 40 - "renderSales"
Cohesion: 0.29
Nodes (7): openReceipt(), renderSales(), view(), viewOf(), orderLines(), receiptText(), whatsappLink()

### Community 41 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

## Knowledge Gaps
- **2 isolated node(s):** `dealbot`, `memebot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 272 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **15 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Deal` connect `Deal` to `sources.py`, `dealbot/cli.py`, `test_finder_cli.py`, `DealFinder`, `finder.py`, `test_extract_pricing.py`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `Deal` (e.g. with `build()` and `is_store_deal()`) actually correct?**
  _`Deal` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `dealbot/cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11875843454790823 - nodes in this community are weakly interconnected._
- **Why does `JupiterExecutor` connect `JupiterExecutor` to `memebot — Solana memecoin scanner & trading bot`, `bot.py`, `test_jupiter.py`, `memebot/cli.py`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `PairSnapshot` (e.g. with `Candidate` and `DexScreener`) actually correct?**
  _`PairSnapshot` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `web/app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.05092592592592592 - nodes in this community are weakly interconnected._