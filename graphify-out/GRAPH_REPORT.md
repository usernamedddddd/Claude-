# Graph Report - Claude-  (2026-12-30)

## Corpus Check
- 68 files · ~47,804 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: (none) 3, .webmanifest 2, .toml 1)

## Summary
- 1007 nodes · 2455 edges · 45 communities (32 shown, 13 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 226 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `176d1cc4`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- PairSnapshot
- sources.py
- dealbot/cli.py
- test_finder_cli.py
- web/app.js
- entry
- MainWindow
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
- Deal
- Http
- dealbot/tests/conftest.py
- PartsFlip GY
- test_extract_pricing.py
- WindowsSystem
- MainWindow.axaml.cs
- executors.py
- partsflip/sw.js
- Position
- steps
- partsflip/logic.js
- renderOutgoing
- renderSales
- Portfolio
- InputDelay.csproj
- num
- InputDelay.Tests.csproj
- memebot/config.py
- memebot — Solana memecoin scanner & trading bot
- Input Delay

## God Nodes (most connected - your core abstractions)
1. `num()` - 40 edges
2. `MainWindow` - 36 edges
3. `Deal` - 34 edges
4. `WindowsSystem` - 33 edges
5. `PairSnapshot` - 27 edges
6. `render()` - 27 edges
7. `ISystem` - 23 edges
8. `Position` - 23 edges
9. `Portfolio` - 23 edges
10. `Config` - 22 edges

## Surprising Connections (you probably didn't know these)
- `Input Delay: design and plan` --references--> `MainWindow`  [INFERRED]
  docs/superpowers/specs/2026-12-30-inputdelay-design.md → inputdelay/MainWindow.axaml.cs
- `Input Delay: design and plan` --references--> `ISystem`  [INFERRED]
  docs/superpowers/specs/2026-12-30-inputdelay-design.md → inputdelay/Settings.cs
- `Layout` --references--> `PaperExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Layout` --references--> `JupiterExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `make_bot()` --uses--> `PaperExecutor`  [INFERRED]
  tests/test_bot.py → memebot/executors.py

## Import Cycles
- None detected.

## Communities (45 total, 13 thin omitted)

### Community 0 - "PairSnapshot"
Cohesion: 0.17
Nodes (20): EntryConfig, ExitConfig, PairSnapshot, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap() (+12 more)

### Community 1 - "sources.py"
Cohesion: 0.13
Nodes (18): clean_text(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml(), _scan_feed() (+10 more)

### Community 2 - "dealbot/cli.py"
Cohesion: 0.17
Nodes (16): Chain, display(), cmd_deals(), cmd_decode(), cmd_export(), cmd_stores(), cmd_test_alert(), cmd_tips() (+8 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.15
Nodes (19): Config, load_config(), _load_file(), _matches_any(), rank_deals(), score_deal(), deal(), test_category_filter() (+11 more)

### Community 4 - "web/app.js"
Cohesion: 0.05
Nodes (66): ago(), CAT, catFilter, directionsUrl(), esc(), fetchJson(), geocode(), init() (+58 more)

### Community 5 - "entry"
Cohesion: 0.04
Nodes (45): chain, entry, allowed_quote_symbols, max_age_minutes, max_liquidity_usd, max_market_cap_usd, max_price_change_m5_pct, min_age_minutes (+37 more)

### Community 6 - "MainWindow"
Cohesion: 0.06
Nodes (10): MainWindow, MouseReports, RawDevice, PollingMeter, Setting, Scope, WriteScoped, Tweaker (+2 more)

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
Cohesion: 0.17
Nodes (10): DealFinder, find_stores(), haversine_miles(), overpass_query(), parse_overpass(), Location, Store, State (+2 more)

### Community 21 - "partsflip/app.js"
Cohesion: 0.06
Nodes (43): backup(), blobToDataUrl(), dbp, delPhotos(), delUnused(), download(), expenses, expForm (+35 more)

### Community 22 - "gyd"
Cohesion: 0.29
Nodes (10): breakdownHtml(), formData(), ideaList(), tiersHtml(), updatePreview(), updateQuick(), gyd(), priceTiers() (+2 more)

### Community 23 - "bot.py"
Cohesion: 0.13
Nodes (14): Bot, _build(), cmd_run(), cmd_scan(), main(), Config, load_config(), DexScreener (+6 more)

### Community 24 - "Deal"
Cohesion: 0.18
Nodes (9): build(), export(), is_store_deal(), Deal, Sources, run(), SourceStatus, test_export_keeps_store_deals_only() (+1 more)

### Community 25 - "Http"
Cohesion: 0.18
Nodes (4): geocode(), Http, HttpError, test_geocode_zip()

### Community 27 - "PartsFlip GY"
Cohesion: 0.50
Nodes (3): PartsFlip GY, Run, Test

### Community 28 - "test_extract_pricing.py"
Cohesion: 0.13
Nodes (18): chain_for_osm(), detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), _cents(), decode_price() (+10 more)

### Community 29 - "WindowsSystem"
Cohesion: 0.06
Nodes (9): Input Delay: design and plan, Catalog, ISystem, IsWindows11, FakeSystem, IsWindows11, WindowsSystem, FilterKeys (+1 more)

### Community 30 - "MainWindow.axaml.cs"
Cohesion: 0.09
Nodes (4): InputDelay, App, BackupJson, WindowsTests

### Community 31 - "executors.py"
Cohesion: 0.12
Nodes (6): ExecutionConfig, JupiterExecutor, PaperExecutor, Fill, Layout, test_buy_signs_and_sends()

### Community 33 - "Position"
Cohesion: 0.10
Nodes (3): Candidate, Executor, Position

### Community 34 - "steps"
Cohesion: 0.08
Nodes (23): run, jobs, windows, name, on, pull_request, workflow_dispatch, permissions (+15 more)

### Community 35 - "partsflip/logic.js"
Cohesion: 0.11
Nodes (34): openReceipt(), batchInfo(), batchOfItems(), CHANNELS, CONDITIONS, COUNTRIES, COURIERS, DEFAULT_SETTINGS (+26 more)

### Community 36 - "renderOutgoing"
Cohesion: 0.15
Nodes (21): esc(), renderIdeas(), renderIncoming(), renderMore(), renderOutgoing(), renderShip(), renderSources(), show() (+13 more)

### Community 37 - "renderSales"
Cohesion: 0.14
Nodes (16): day(), feeOf(), fillSettings(), load(), openSale(), renderSales(), save(), setDutyPlaceholders() (+8 more)

### Community 38 - "Portfolio"
Cohesion: 0.26
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 39 - "InputDelay.csproj"
Cohesion: 0.29
Nodes (6): net10.0, Microsoft.NET.Sdk, Avalonia.Fonts.Inter (11.3.24), Avalonia.Skia (11.3.24), Avalonia.Themes.Simple (11.3.24), Avalonia.Win32 (11.3.24)

### Community 40 - "num"
Cohesion: 0.24
Nodes (27): render(), backupDue(), buyers(), byChannel(), floorPrice(), keptQty(), landedCost(), leftOf() (+19 more)

### Community 41 - "InputDelay.Tests.csproj"
Cohesion: 0.33
Nodes (5): net10.0, Microsoft.NET.Sdk, Microsoft.NET.Test.Sdk (17.14.1), xunit (2.9.3), xunit.runner.visualstudio (3.1.4)

### Community 42 - "memebot/config.py"
Cohesion: 0.15
Nodes (5): _merge(), SafetyConfig, evaluate_report(), SafetyVerdict, test_safety_verdicts()

### Community 43 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.33
Nodes (5): Going live (only after paper results convince you), How it works, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

## Knowledge Gaps
- **18 isolated node(s):** `dealbot`, `net10.0`, `Avalonia.Win32 (11.3.24)`, `Avalonia.Skia (11.3.24)`, `Avalonia.Themes.Simple (11.3.24)` (+13 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 326 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Http` connect `Http` to `sources.py`, `dealbot/cli.py`, `test_finder_cli.py`, `DealFinder`, `Deal`?**
  _High betweenness centrality (0.009) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `MainWindow` (e.g. with `Input Delay: design and plan` and `App.OnFrameworkInitializationCompleted()`) actually correct?**
  _`MainWindow` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `net10.0`, `Avalonia.Win32 (11.3.24)` to the rest of the system?**
  _18 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12903225806451613 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `WindowsSystem`, `MainWindow.axaml.cs`?**
  _High betweenness centrality (0.009) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `Deal` (e.g. with `build()` and `is_store_deal()`) actually correct?**
  _`Deal` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Should `web/app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.05092592592592592 - nodes in this community are weakly interconnected._