# Graph Report - Claude-  (2026-12-09)

## Corpus Check
- 61 files · ~32,208 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 5 file(s) not represented in the graph (top: (none) 2, .webmanifest 2, .toml 1)

## Summary
- 708 nodes · 1644 edges · 36 communities (22 shown, 14 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 139 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ce96c0e1`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- JupiterExecutor
- export.py
- Bot
- test_finder_cli.py
- dealbot/web/app.js
- entry
- Deal
- env
- steps
- dealbot: find penny items and clearance deals near you
- FakeHttp
- dealbot/web/package.json
- CLAUDE.md
- .claude/CLAUDE.md
- dealbot/web/sw.js
- dealbot
- memebot
- carscan/web/app.js
- test_strategy.py
- dealbot/cli.py
- PairSnapshot
- Portfolio
- sources.py
- memebot/cli.py
- CarScan: OBD2 scanner web app for Veepeak BLE
- test_sources_geo.py
- CarScan Implementation Plan
- CarScan
- carscan/web/package.json
- carscan/web/sw.js
- Http
- memebot — Solana memecoin scanner & trading bot

## God Nodes (most connected - your core abstractions)
1. `Deal` - 34 edges
2. `PairSnapshot` - 27 edges
3. `Position` - 23 edges
4. `Portfolio` - 23 edges
5. `Http` - 22 edges
6. `Config` - 22 edges
7. `JupiterExecutor` - 19 edges
8. `Bot` - 19 edges
9. `parse_feed()` - 19 edges
10. `connect()` - 18 edges

## Surprising Connections (you probably didn't know these)
- `Layout` --references--> `JupiterExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Layout` --references--> `PaperExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `make_bot()` --calls--> `PaperExecutor`  [EXTRACTED]
  tests/test_bot.py → memebot/executors.py
- `make_snap()` --calls--> `PairSnapshot`  [EXTRACTED]
  tests/conftest.py → memebot/models.py
- `_pos()` --calls--> `Position`  [EXTRACTED]
  tests/test_risk_and_safety.py → memebot/models.py

## Import Cycles
- None detected.

## Communities (36 total, 14 thin omitted)

### Community 0 - "JupiterExecutor"
Cohesion: 0.16
Nodes (3): ExecutionConfig, JupiterExecutor, test_buy_signs_and_sends()

### Community 1 - "export.py"
Cohesion: 0.20
Nodes (8): build(), export(), is_store_deal(), Sources, run(), SourceStatus, test_export_keeps_store_deals_only(), test_fetch_all_reports_status_and_dedupes()

### Community 2 - "Bot"
Cohesion: 0.10
Nodes (9): Bot, Candidate, Config, DexScreener, make_bot(), Market, raw_pair(), test_buys_safe_token_skips_unsafe_and_takes_profit() (+1 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.07
Nodes (33): Config, load_config(), _load_file(), DealFinder, rank_deals(), score_deal(), find_stores(), geocode() (+25 more)

### Community 4 - "dealbot/web/app.js"
Cohesion: 0.07
Nodes (63): ago(), CAT, catFilter, directionsUrl(), esc(), fetchJson(), geocode(), init() (+55 more)

### Community 5 - "entry"
Cohesion: 0.04
Nodes (45): chain, entry, allowed_quote_symbols, max_age_minutes, max_liquidity_usd, max_market_cap_usd, max_price_change_m5_pct, min_age_minutes (+37 more)

### Community 6 - "Deal"
Cohesion: 0.13
Nodes (20): chain_for_osm(), detect_chains(), categorize(), clean_text(), enrich(), find_prices(), mentions_location(), Deal (+12 more)

### Community 7 - "env"
Cohesion: 0.05
Nodes (39): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, DEALBOT_ALERT_MIN_SCORE (+31 more)

### Community 8 - "steps"
Cohesion: 0.06
Nodes (35): concurrency, cancel-in-progress, group, environment, if, needs, runs-on, steps (+27 more)

### Community 9 - "dealbot: find penny items and clearance deals near you"
Cohesion: 0.20
Nodes (9): Alerts on your phone, dealbot: find penny items and clearance deals near you, Hourly alerts on your phone, with no computer running, How it works, Layout, On your phone (iPhone or Android), Price-tag cheat sheet (`dealbot decode`), Quick start (computer) (+1 more)

### Community 20 - "carscan/web/app.js"
Cohesion: 0.06
Nodes (78): bleTransport(), buildGraphs(), cleanText(), clearCodes(), codeList(), connect(), diagnose(), disconnect() (+70 more)

### Community 21 - "test_strategy.py"
Cohesion: 0.17
Nodes (19): EntryConfig, ExitConfig, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap(), snap() (+11 more)

### Community 22 - "dealbot/cli.py"
Cohesion: 0.15
Nodes (15): Chain, display(), cmd_deals(), cmd_decode(), cmd_export(), cmd_stores(), cmd_test_alert(), cmd_tips() (+7 more)

### Community 23 - "PairSnapshot"
Cohesion: 0.21
Nodes (5): Executor, PaperExecutor, Fill, PairSnapshot, Position

### Community 24 - "Portfolio"
Cohesion: 0.29
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 25 - "sources.py"
Cohesion: 0.18
Nodes (6): _matches_any(), _id(), _parse_date(), _repair_xml(), _scan_feed(), _tag()

### Community 26 - "memebot/cli.py"
Cohesion: 0.14
Nodes (11): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge(), SafetyConfig, evaluate_report() (+3 more)

### Community 27 - "CarScan: OBD2 scanner web app for Veepeak BLE"
Cohesion: 0.20
Nodes (9): Anti-goals, Approaches, CarScan: OBD2 scanner web app for Veepeak BLE, Constraints, Design, Goals, Intent, Left to the builder (+1 more)

### Community 28 - "test_sources_geo.py"
Cohesion: 0.20
Nodes (12): feed_name(), parse_feed(), parse_reddit(), title_key(), test_feed_name_and_title_key(), test_geocode_zip(), test_parse_atom(), test_parse_feed_repairs_sloppy_xml() (+4 more)

### Community 30 - "CarScan Implementation Plan"
Cohesion: 0.33
Nodes (5): CarScan Implementation Plan, Global Constraints, Review Focus, Task 1: logic.js decoders, Task 2: App shell, BLE transport, screens

### Community 31 - "CarScan"
Cohesion: 0.50
Nodes (3): CarScan, Tests, Use it

### Community 35 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

## Knowledge Gaps
- **2 isolated node(s):** `dealbot`, `memebot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 260 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Deal` connect `Deal` to `export.py`, `Http`, `test_finder_cli.py`, `dealbot/cli.py`, `sources.py`, `test_sources_geo.py`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `Deal` (e.g. with `build()` and `is_store_deal()`) actually correct?**
  _`Deal` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Bot` be split into smaller, more focused modules?**
  _Cohesion score 0.1006006006006006 - nodes in this community are weakly interconnected._
- **Why does `JupiterExecutor` connect `JupiterExecutor` to `memebot/cli.py`, `memebot — Solana memecoin scanner & trading bot`, `PairSnapshot`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `PairSnapshot` (e.g. with `Candidate` and `DexScreener`) actually correct?**
  _`PairSnapshot` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07281772953414745 - nodes in this community are weakly interconnected._