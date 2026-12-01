# Graph Report - Claude-  (2026-12-01)

## Corpus Check
- 120 files · ~54,879 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: (none) 12, .bat 2, .ini 1)

## Summary
- 1204 nodes · 2981 edges · 73 communities (37 shown, 36 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 299 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ffbc0b4d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_strategy.py
- sources.py
- Portfolio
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
- AimSession
- pytest
- StrategyPage
- paths.py
- main_window.py
- json
- Card
- PairSnapshot
- LineupRepo
- test_extract_pricing.py
- Coach
- Analytics
- analytics.py
- Deal
- Bot
- memebot/cli.py
- Installing AIM.AI V3 on Windows 10/11
- DealFinder
- Progression
- test_bot.py
- SettingsPage
- Database
- LineupsPage
- geo.py
- Http
- Knowledge
- core/config.py
- recording.py
- AppContext
- StrategyRepo
- run_async
- PlaybookPage
- draw_crosshair
- AgentsPage
- CoachPage
- memebot — Solana memecoin scanner & trading bot
- make_zip.py

## God Nodes (most connected - your core abstractions)
1. `Database` - 43 edges
2. `Card` - 38 edges
3. `Deal` - 34 edges
4. `Page` - 32 edges
5. `label()` - 32 edges
6. `PairSnapshot` - 27 edges
7. `Analytics` - 25 edges
8. `now_iso()` - 25 edges
9. `Knowledge` - 25 edges
10. `hbox()` - 25 edges

## Surprising Connections (you probably didn't know these)
- `Layout` --references--> `PaperExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Layout` --references--> `JupiterExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `2. Architecture` --references--> `OllamaClient`  [INFERRED]
  AIM_AI_V3/docs/ARCHITECTURE.md → AIM_AI_V3/app/ai_coach/llm.py
- `1. Inspection and migration report (2026-12-01)` --references--> `heatmap()`  [INFERRED]
  AIM_AI_V3/docs/ARCHITECTURE.md → AIM_AI_V3/app/aim_engine/metrics.py
- `2. Architecture` --references--> `AimSession`  [INFERRED]
  AIM_AI_V3/docs/ARCHITECTURE.md → AIM_AI_V3/app/aim_engine/session.py

## Import Cycles
- None detected.

## Communities (73 total, 36 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.17
Nodes (19): EntryConfig, ExitConfig, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap(), snap() (+11 more)

### Community 1 - "sources.py"
Cohesion: 0.12
Nodes (19): clean_text(), _matches_any(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml() (+11 more)

### Community 2 - "Portfolio"
Cohesion: 0.18
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.15
Nodes (20): Config, load_config(), _load_file(), rank_deals(), score_deal(), deal(), test_category_filter(), test_cli_decode() (+12 more)

### Community 4 - "app.js"
Cohesion: 0.06
Nodes (63): ago(), CAT, catFilter, directionsUrl(), esc(), fetchJson(), geocode(), init() (+55 more)

### Community 5 - "entry"
Cohesion: 0.04
Nodes (45): chain, entry, allowed_quote_symbols, max_age_minutes, max_liquidity_usd, max_market_cap_usd, max_price_change_m5_pct, min_age_minutes (+37 more)

### Community 6 - "dealbot/cli.py"
Cohesion: 0.21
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

### Community 20 - "AimSession"
Cohesion: 0.05
Nodes (31): ExerciseSpec, scaled(), validate(), accuracy(), classify_miss(), click_score(), consistency(), heatmap() (+23 more)

### Community 21 - "pytest"
Cohesion: 0.06
Nodes (35): LLMError, OllamaClient, _check(), cm_per_360(), convert(), edpi(), sens_for_cm(), KnowledgeError (+27 more)

### Community 22 - "StrategyPage"
Cohesion: 0.09
Nodes (3): MapsPage, StrategyPage, AnnotationCanvas

### Community 23 - "paths.py"
Cohesion: 0.07
Nodes (17): probe(), recommend_num_gpu(), assets_dir(), bundle_root(), config_path(), data_dir(), db_path(), user_dir() (+9 more)

### Community 25 - "json"
Cohesion: 0.13
Nodes (5): now_iso(), _encode(), main(), main(), fake_http()

### Community 26 - "Card"
Cohesion: 0.17
Nodes (7): CommandPage, _combo(), MissionsPage, Card, Kpi, label(), page()

### Community 27 - "PairSnapshot"
Cohesion: 0.16
Nodes (8): ExecutionConfig, Executor, JupiterExecutor, PaperExecutor, Fill, PairSnapshot, Position, test_buy_signs_and_sends()

### Community 28 - "LineupRepo"
Cohesion: 0.10
Nodes (3): _clean(), LineupRepo, PlaybookRepo

### Community 29 - "test_extract_pricing.py"
Cohesion: 0.16
Nodes (17): detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Location, _cents(), decode_price() (+9 more)

### Community 30 - "Coach"
Cohesion: 0.16
Nodes (3): Coach, _avg(), _summarise()

### Community 31 - "Analytics"
Cohesion: 0.14
Nodes (3): Analytics, _decode(), 1. Inspection and migration report (2026-12-01)

### Community 32 - "analytics.py"
Cohesion: 0.15
Nodes (6): AnalyticsPage, done(), _fmt(), Heatmap, line_chart(), plot_series()

### Community 34 - "Deal"
Cohesion: 0.19
Nodes (8): build(), export(), is_store_deal(), Deal, Sources, run(), SourceStatus, test_export_keeps_store_deals_only()

### Community 35 - "Bot"
Cohesion: 0.16
Nodes (3): Bot, Candidate, DexScreener

### Community 36 - "memebot/cli.py"
Cohesion: 0.17
Nodes (11): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge(), SafetyConfig, evaluate_report() (+3 more)

### Community 37 - "Installing AIM.AI V3 on Windows 10/11"
Cohesion: 0.11
Nodes (16): 1. Install Python 3.12, 2. Get the project, 3. Run from source, 4. Build the .exe (optional), 5. Optional: local AI model (RTX 3080 12 GB), 6. Optional: GPU status through PyTorch, Backups and moving to a new PC, Installing AIM.AI V3 on Windows 10/11 (+8 more)

### Community 38 - "DealFinder"
Cohesion: 0.22
Nodes (4): DealFinder, Store, State, test_finder_end_to_end()

### Community 40 - "test_bot.py"
Cohesion: 0.21
Nodes (6): Config, make_bot(), Market, raw_pair(), test_buys_safe_token_skips_unsafe_and_takes_profit(), test_liquidity_pull_triggers_exit()

### Community 42 - "Database"
Cohesion: 0.27
Nodes (3): Database, test_migrations_create_schema(), test_session_persists_after_restart()

### Community 44 - "geo.py"
Cohesion: 0.21
Nodes (9): Chain, chain_for_osm(), find_stores(), haversine_miles(), overpass_query(), parse_overpass(), test_chain_for_osm(), test_haversine() (+1 more)

### Community 45 - "Http"
Cohesion: 0.25
Nodes (3): geocode(), Http, test_geocode_zip()

### Community 48 - "recording.py"
Cohesion: 0.27
Nodes (5): analyse(), _cv2(), VisionUnavailable, test_missing_file(), test_recording_analysis_finds_motion()

### Community 49 - "AppContext"
Cohesion: 0.25
Nodes (3): AppContext, ctx(), main()

### Community 50 - "StrategyRepo"
Cohesion: 0.29
Nodes (3): _decode(), StrategyRepo, to_markdown()

### Community 51 - "run_async"
Cohesion: 0.25
Nodes (3): _Job, run_async(), _Signals

### Community 56 - "CoachPage"
Cohesion: 0.57
Nodes (3): CoachPage, done(), fail()

### Community 57 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

## Knowledge Gaps
- **2 isolated node(s):** `dealbot`, `memebot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 372 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **36 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Database` connect `Database` to `Progression`, `Knowledge`, `AppContext`, `StrategyRepo`, `pytest`, `json`, `LineupRepo`, `Coach`, `Analytics`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `Database` (e.g. with `Coach` and `Analytics`) actually correct?**
  _`Database` has 8 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12121212121212122 - nodes in this community are weakly interconnected._
- **Why does `AppContext` connect `AppContext` to `Progression`, `Database`, `Knowledge`, `core/config.py`, `StrategyRepo`, `paths.py`, `main_window.py`, `json`, `Card`, `LineupRepo`, `Coach`, `Analytics`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._
- **Are the 11 inferred relationships involving `Card` (e.g. with `AgentsPage` and `AimLabPage`) actually correct?**
  _`Card` has 11 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14623655913978495 - nodes in this community are weakly interconnected._