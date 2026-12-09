# Graph Report - Claude-  (2026-12-09)

## Corpus Check
- 59 files · ~31,561 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 5 file(s) not represented in the graph (top: (none) 2, .webmanifest 2, .toml 1)

## Summary
- 701 nodes · 1622 edges · 34 communities (20 shown, 14 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 139 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `999abcf3`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- JupiterExecutor
- sources.py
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
- bot.py
- PairSnapshot
- Portfolio
- test_bot.py
- memebot/cli.py
- CarScan: OBD2 scanner web app for Veepeak BLE
- safety.py
- CarScan Implementation Plan
- CarScan
- carscan/web/package.json
- carscan/web/sw.js

## God Nodes (most connected - your core abstractions)
1. `Deal` - 34 edges
2. `PairSnapshot` - 27 edges
3. `Position` - 23 edges
4. `Portfolio` - 23 edges
5. `Config` - 22 edges
6. `Http` - 22 edges
7. `parse_feed()` - 19 edges
8. `Bot` - 19 edges
9. `JupiterExecutor` - 19 edges
10. `Sources` - 18 edges

## Surprising Connections (you probably didn't know these)
- `Layout` --references--> `PaperExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Layout` --references--> `JupiterExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `make_bot()` --calls--> `Bot`  [EXTRACTED]
  tests/test_bot.py → memebot/bot.py
- `test_buy_signs_and_sends()` --calls--> `ExecutionConfig`  [EXTRACTED]
  tests/test_jupiter.py → memebot/config.py
- `make_bot()` --calls--> `DexScreener`  [EXTRACTED]
  tests/test_bot.py → memebot/dexscreener.py

## Import Cycles
- None detected.

## Communities (34 total, 14 thin omitted)

### Community 0 - "JupiterExecutor"
Cohesion: 0.10
Nodes (8): JupiterExecutor, Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start, test_buy_signs_and_sends()

### Community 1 - "sources.py"
Cohesion: 0.06
Nodes (27): build(), export(), is_store_deal(), clean_text(), Http, feed_name(), _id(), _parse_date() (+19 more)

### Community 2 - "Bot"
Cohesion: 0.16
Nodes (3): Bot, Candidate, DexScreener

### Community 3 - "test_finder_cli.py"
Cohesion: 0.08
Nodes (32): Config, load_config(), _load_file(), DealFinder, _matches_any(), rank_deals(), score_deal(), find_stores() (+24 more)

### Community 4 - "dealbot/web/app.js"
Cohesion: 0.06
Nodes (63): ago(), CAT, catFilter, directionsUrl(), esc(), fetchJson(), geocode(), init() (+55 more)

### Community 5 - "entry"
Cohesion: 0.04
Nodes (45): chain, entry, allowed_quote_symbols, max_age_minutes, max_liquidity_usd, max_market_cap_usd, max_price_change_m5_pct, min_age_minutes (+37 more)

### Community 6 - "Deal"
Cohesion: 0.09
Nodes (35): Chain, chain_for_osm(), detect_chains(), display(), cmd_deals(), cmd_decode(), cmd_export(), cmd_stores() (+27 more)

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
Nodes (76): bleTransport(), buildGraphs(), cleanText(), clearCodes(), codeList(), connect(), diagnose(), disconnect() (+68 more)

### Community 21 - "test_strategy.py"
Cohesion: 0.23
Nodes (17): EntryConfig, ExitConfig, entry_rejection(), exit_signal(), ExitSignal, make_snap(), pos(), test_entry_filters_reject() (+9 more)

### Community 23 - "PairSnapshot"
Cohesion: 0.22
Nodes (7): ExecutionConfig, Executor, PaperExecutor, Fill, PairSnapshot, Position, momentum_score()

### Community 24 - "Portfolio"
Cohesion: 0.35
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 25 - "test_bot.py"
Cohesion: 0.24
Nodes (6): Config, make_bot(), Market, raw_pair(), test_buys_safe_token_skips_unsafe_and_takes_profit(), test_liquidity_pull_triggers_exit()

### Community 26 - "memebot/cli.py"
Cohesion: 0.29
Nodes (6): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge()

### Community 27 - "CarScan: OBD2 scanner web app for Veepeak BLE"
Cohesion: 0.20
Nodes (9): Anti-goals, Approaches, CarScan: OBD2 scanner web app for Veepeak BLE, Constraints, Design, Goals, Intent, Left to the builder (+1 more)

### Community 28 - "safety.py"
Cohesion: 0.36
Nodes (5): SafetyConfig, evaluate_report(), RugCheck, SafetyVerdict, test_safety_verdicts()

### Community 30 - "CarScan Implementation Plan"
Cohesion: 0.33
Nodes (5): CarScan Implementation Plan, Global Constraints, Review Focus, Task 1: logic.js decoders, Task 2: App shell, BLE transport, screens

### Community 31 - "CarScan"
Cohesion: 0.50
Nodes (3): CarScan, Tests, Use it

## Knowledge Gaps
- **2 isolated node(s):** `dealbot`, `memebot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 261 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Deal` connect `Deal` to `sources.py`, `test_finder_cli.py`?**
  _High betweenness centrality (0.020) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `Deal` (e.g. with `build()` and `is_store_deal()`) actually correct?**
  _`Deal` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `JupiterExecutor` be split into smaller, more focused modules?**
  _Cohesion score 0.09852216748768473 - nodes in this community are weakly interconnected._
- **Why does `JupiterExecutor` connect `JupiterExecutor` to `memebot/cli.py`, `PairSnapshot`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `PairSnapshot` (e.g. with `Candidate` and `DexScreener`) actually correct?**
  _`PairSnapshot` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06086956521739131 - nodes in this community are weakly interconnected._