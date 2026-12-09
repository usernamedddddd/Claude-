# Graph Report - Claude-  (2026-12-09)

## Corpus Check
- 89 files · ~43,754 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 31 file(s) not represented in the graph (top: .xml 10, (none) 7, .properties 2)

## Summary
- 915 nodes · 2034 edges · 56 communities (30 shown, 26 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 150 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `19ac4aeb`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_jupiter.py
- PairSnapshot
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
- carscan/web/logic.js
- test_strategy.py
- memebot/cli.py
- PairSnapshot
- Portfolio
- Bot
- memebot/cli.py
- CarScan: OBD2 scanner web app for Veepeak BLE
- CarScan Implementation Plan
- CarScan
- carscan/web/package.json
- carscan/web/sw.js
- memebot — Solana memecoin scanner & trading bot
- with
- AppDelegate
- carscan/package.json
- transports.js
- carscan/web/app.js
- features.test.mjs
- h
- uds.js
- ExampleInstrumentedTest.java
- connect
- demo.js
- Review Focus
- MainActivity.java
- Package.swift
- CapApp-SPM/README.md

## God Nodes (most connected - your core abstractions)
1. `Deal` - 34 edges
2. `PairSnapshot` - 27 edges
3. `h()` - 24 edges
4. `Position` - 23 edges
5. `Portfolio` - 23 edges
6. `Config` - 22 edges
7. `Http` - 22 edges
8. `connect()` - 20 edges
9. `JupiterExecutor` - 19 edges
10. `Bot` - 19 edges

## Surprising Connections (you probably didn't know these)
- `Layout` --references--> `JupiterExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Layout` --references--> `PaperExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `make_bot()` --calls--> `Bot`  [EXTRACTED]
  tests/test_bot.py → memebot/bot.py
- `make_bot()` --calls--> `RugCheck`  [EXTRACTED]
  tests/test_bot.py → memebot/safety.py
- `make_bot()` --calls--> `PaperExecutor`  [EXTRACTED]
  tests/test_bot.py → memebot/executors.py

## Import Cycles
- None detected.

## Communities (56 total, 26 thin omitted)

### Community 1 - "PairSnapshot"
Cohesion: 0.21
Nodes (7): Candidate, EntryConfig, PairSnapshot, entry_rejection(), momentum_score(), test_entry_filters_reject(), test_good_pair_passes()

### Community 2 - "Bot"
Cohesion: 0.13
Nodes (7): Config, DexScreener, make_bot(), Market, raw_pair(), test_buys_safe_token_skips_unsafe_and_takes_profit(), test_liquidity_pull_triggers_exit()

### Community 3 - "test_finder_cli.py"
Cohesion: 0.05
Nodes (49): display(), cmd_deals(), cmd_decode(), cmd_export(), cmd_stores(), cmd_test_alert(), cmd_tips(), cmd_watch() (+41 more)

### Community 4 - "dealbot/web/app.js"
Cohesion: 0.07
Nodes (63): ago(), CAT, catFilter, directionsUrl(), esc(), fetchJson(), geocode(), init() (+55 more)

### Community 5 - "entry"
Cohesion: 0.04
Nodes (45): chain, entry, allowed_quote_symbols, max_age_minutes, max_liquidity_usd, max_market_cap_usd, max_price_change_m5_pct, min_age_minutes (+37 more)

### Community 6 - "Deal"
Cohesion: 0.05
Nodes (46): Chain, chain_for_osm(), detect_chains(), build(), export(), is_store_deal(), categorize(), clean_text() (+38 more)

### Community 7 - "env"
Cohesion: 0.05
Nodes (39): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, DEALBOT_ALERT_MIN_SCORE (+31 more)

### Community 8 - "steps"
Cohesion: 0.06
Nodes (35): concurrency, cancel-in-progress, group, environment, if, needs, runs-on, steps (+27 more)

### Community 9 - "dealbot: find penny items and clearance deals near you"
Cohesion: 0.20
Nodes (9): Alerts on your phone, dealbot: find penny items and clearance deals near you, Hourly alerts on your phone, with no computer running, How it works, Layout, On your phone (iPhone or Android), Price-tag cheat sheet (`dealbot decode`), Quick start (computer) (+1 more)

### Community 20 - "carscan/web/logic.js"
Cohesion: 0.12
Nodes (20): readVehicleInfo(), startRecording(), AREA, buildReport(), COMPRESSION, CONTINUOUS, decodeReadiness(), decodeVin() (+12 more)

### Community 21 - "test_strategy.py"
Cohesion: 0.47
Nodes (12): ExitConfig, exit_signal(), make_snap(), pos(), test_hold_when_nothing_triggers(), test_liquidity_collapse_exits_first(), test_max_hold_time(), test_momentum_ranks_turnover_and_buy_pressure() (+4 more)

### Community 22 - "memebot/cli.py"
Cohesion: 0.29
Nodes (6): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge()

### Community 23 - "PairSnapshot"
Cohesion: 0.15
Nodes (7): ExecutionConfig, Executor, JupiterExecutor, PaperExecutor, Fill, Position, test_buy_signs_and_sends()

### Community 24 - "Portfolio"
Cohesion: 0.29
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 26 - "memebot/cli.py"
Cohesion: 0.15
Nodes (6): SafetyConfig, evaluate_report(), RugCheck, SafetyVerdict, ExitSignal, test_safety_verdicts()

### Community 27 - "CarScan: OBD2 scanner web app for Veepeak BLE"
Cohesion: 0.18
Nodes (10): Anti-goals, Approaches, CarScan: OBD2 scanner web app for Veepeak BLE, Constraints, Design, Goals, Intent, Left to the builder (+2 more)

### Community 30 - "CarScan Implementation Plan"
Cohesion: 0.33
Nodes (5): CarScan Implementation Plan, Global Constraints, Review Focus, Task 1: logic.js decoders, Task 2: App shell, BLE transport, screens

### Community 31 - "CarScan"
Cohesion: 0.40
Nodes (4): CarScan, Get the apps, Tests, Use it

### Community 35 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 36 - "with"
Cohesion: 0.05
Nodes (42): defaults, needs, runs-on, steps, concurrency, cancel-in-progress, group, run (+34 more)

### Community 37 - "AppDelegate"
Cohesion: 0.09
Nodes (4): Capacitor, AppDelegate, SceneDelegate, UIKit

### Community 38 - "carscan/package.json"
Cohesion: 0.11
Nodes (24): dependencies, @capacitor/android@^8.3.8, @capacitor-community/bluetooth-le@8.4.0, @capacitor/core@^8.3.8, @capacitor/filesystem@^8.0.0, @capacitor/ios@^8.3.8, @capacitor/share@^8.0.0, capacitor-tcp-socket@8.0.0 (+16 more)

### Community 39 - "transports.js"
Cohesion: 0.13
Nodes (16): Elm, base(), bluetooth(), canBluetooth(), canWifi(), cap(), fromHex(), isNative() (+8 more)

### Community 40 - "carscan/web/app.js"
Cohesion: 0.13
Nodes (27): buildGraphs(), drawSpark(), fmt(), FREEZE_PIDS, hex(), ICONS, isCan(), live() (+19 more)

### Community 41 - "features.test.mjs"
Cohesion: 0.18
Nodes (16): perf(), trip(), analyzeBattery(), economy(), empty(), fuelFlowLph(), perfStep(), toCsv() (+8 more)

### Community 42 - "h"
Cohesion: 0.20
Nodes (22): battery(), clearCodes(), codeList(), diagnose(), freeze(), gauge(), h(), history() (+14 more)

### Community 43 - "uds.js"
Cohesion: 0.16
Nodes (20): clearModule(), exclusive(), hex3(), isCan11(), renderModules(), system(), run(), systemScan() (+12 more)

### Community 45 - "connect"
Cohesion: 0.30
Nodes (12): cleanText(), connect(), disconnect(), home(), icon(), onDisconnected(), optional(), readVoltage() (+4 more)

### Community 47 - "demo.js"
Cohesion: 0.46
Nodes (7): ascii(), demoTransport(), reply(), hex(), line(), multiFrame(), PIDS

### Community 48 - "Review Focus"
Cohesion: 0.29
Nodes (6): CarScan v2 Implementation Plan, Review Focus, Task 1: `mode06.js`, `uds.js`, `drive.js` + tests, Task 2: `transports.js` (web BLE, native BLE, TCP, demo) + demo support for new commands, Task 3: screens: system scan, tests, battery, performance, trip, recordings, history, Task 4: Capacitor project, permissions, CI build workflow

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `PackageDescription`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 332 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **26 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Deal` connect `Deal` to `test_finder_cli.py`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `Deal` (e.g. with `build()` and `is_store_deal()`) actually correct?**
  _`Deal` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `PackageDescription` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Bot` be split into smaller, more focused modules?**
  _Cohesion score 0.13043478260869565 - nodes in this community are weakly interconnected._
- **Why does `JupiterExecutor` connect `PairSnapshot` to `test_jupiter.py`, `PairSnapshot`, `memebot — Solana memecoin scanner & trading bot`, `memebot/cli.py`?**
  _High betweenness centrality (0.010) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `PairSnapshot` (e.g. with `Candidate` and `DexScreener`) actually correct?**
  _`PairSnapshot` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05025568682771998 - nodes in this community are weakly interconnected._