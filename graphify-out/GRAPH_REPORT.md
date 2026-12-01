# Graph Report - Claude-  (2026-12-01)

## Corpus Check
- 127 files · ~70,796 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: (none) 12, .bat 2, .ini 1)

## Summary
- 1326 nodes · 3294 edges · 63 communities (32 shown, 31 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 328 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `84bac6bd`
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
- Http
- package.json
- CLAUDE.md
- .claude/CLAUDE.md
- sw.js
- dealbot
- memebot
- AimSession
- pytest
- StrategyPage
- test_ui_smoke.py
- main_window.py
- json
- Card
- PairSnapshot
- LineupRepo
- test_extract_pricing.py
- Coach
- CameraSession
- AnalyticsPage
- hardware.py
- Deal
- Bot
- memebot/cli.py
- Installing AIM.AI V3 on Windows 10/11
- DealFinder
- Progression
- test_bot.py
- test_analytics_coach_missions.py
- build_agents.py
- context.py
- run_async
- AgentsPage
- memebot — Solana memecoin scanner & trading bot
- make_zip.py
- SensFinderPage

## God Nodes (most connected - your core abstractions)
1. `Database` - 42 edges
2. `Card` - 38 edges
3. `Page` - 34 edges
4. `Deal` - 34 edges
5. `label()` - 34 edges
6. `PairSnapshot` - 27 edges
7. `hbox()` - 27 edges
8. `Analytics` - 25 edges
9. `now_iso()` - 25 edges
10. `Knowledge` - 24 edges

## Surprising Connections (you probably didn't know these)
- `Layout` --references--> `JupiterExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Layout` --references--> `PaperExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `1. Inspection and migration report (2026-12-01)` --references--> `heatmap()`  [INFERRED]
  AIM_AI_V3/docs/ARCHITECTURE.md → AIM_AI_V3/app/aim_engine/metrics.py
- `2. Architecture` --references--> `OllamaClient`  [INFERRED]
  AIM_AI_V3/docs/ARCHITECTURE.md → AIM_AI_V3/app/ai_coach/llm.py
- `2. Architecture` --references--> `AimSession`  [INFERRED]
  AIM_AI_V3/docs/ARCHITECTURE.md → AIM_AI_V3/app/aim_engine/session.py

## Import Cycles
- None detected.

## Communities (63 total, 31 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.18
Nodes (19): EntryConfig, ExitConfig, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap(), snap() (+11 more)

### Community 1 - "sources.py"
Cohesion: 0.11
Nodes (21): clean_text(), _matches_any(), haversine_miles(), feed_name(), _id(), _parse_date(), parse_feed(), _repair_xml() (+13 more)

### Community 2 - "Portfolio"
Cohesion: 0.22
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
Nodes (29): ExerciseSpec, scaled(), validate(), classify_miss(), click_score(), consistency(), heatmap(), reaction_score() (+21 more)

### Community 21 - "pytest"
Cohesion: 0.06
Nodes (26): assets_dir(), bundle_root(), config_path(), data_dir(), db_path(), user_dir(), KnowledgeError, _load() (+18 more)

### Community 23 - "test_ui_smoke.py"
Cohesion: 0.11
Nodes (15): ShotEvent, MainWindow, main(), _setup_logging(), _play_finder(), test_aim_lab_fullscreen_roundtrip(), test_aim_session_through_ui(), test_coach_page_offline() (+7 more)

### Community 25 - "json"
Cohesion: 0.16
Nodes (6): now_iso(), test_backup_export_import_merge(), test_generic_helpers_reject_unknown_table(), test_import_rejects_garbage(), test_refuses_newer_database(), main()

### Community 26 - "Card"
Cohesion: 0.05
Nodes (16): CoachPage, done(), fail(), CommandPage, _combo(), LineupsPage, MissionsPage, PlaybookPage (+8 more)

### Community 27 - "PairSnapshot"
Cohesion: 0.11
Nodes (7): ExecutionConfig, Executor, JupiterExecutor, PaperExecutor, Fill, PairSnapshot, test_buy_signs_and_sends()

### Community 28 - "LineupRepo"
Cohesion: 0.07
Nodes (7): Database, _clean(), _decode(), LineupRepo, PlaybookRepo, test_migrations_create_schema(), test_session_persists_after_restart()

### Community 29 - "test_extract_pricing.py"
Cohesion: 0.12
Nodes (19): Chain, chain_for_osm(), detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), _cents() (+11 more)

### Community 30 - "Coach"
Cohesion: 0.08
Nodes (6): Coach, Analytics, _avg(), _summarise(), Knowledge, 1. Inspection and migration report (2026-12-01)

### Community 31 - "CameraSession"
Cohesion: 0.08
Nodes (16): angle_between(), CameraSession, CamTarget, _dir(), score(), vertical_fov(), accuracy(), RoundResult (+8 more)

### Community 32 - "AnalyticsPage"
Cohesion: 0.10
Nodes (11): AnalyticsPage, done(), _fmt(), Heatmap, line_chart(), plot_series(), analyse(), _cv2() (+3 more)

### Community 34 - "Deal"
Cohesion: 0.18
Nodes (9): build(), export(), is_store_deal(), Deal, parse_reddit(), Sources, run(), SourceStatus (+1 more)

### Community 35 - "Bot"
Cohesion: 0.10
Nodes (4): Bot, Candidate, DexScreener, Position

### Community 36 - "memebot/cli.py"
Cohesion: 0.16
Nodes (11): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge(), SafetyConfig, evaluate_report() (+3 more)

### Community 37 - "Installing AIM.AI V3 on Windows 10/11"
Cohesion: 0.11
Nodes (16): 1. Install Python 3.12, 2. Get the project, 3. Run from source, 4. Build the .exe (optional), 5. Optional: local AI model (RTX 3080 12 GB), 6. Optional: GPU status through PyTorch, Backups and moving to a new PC, Installing AIM.AI V3 on Windows 10/11 (+8 more)

### Community 38 - "DealFinder"
Cohesion: 0.16
Nodes (10): DealFinder, find_stores(), geocode(), overpass_query(), parse_overpass(), Location, Store, State (+2 more)

### Community 40 - "test_bot.py"
Cohesion: 0.21
Nodes (6): Config, make_bot(), Market, raw_pair(), test_buys_safe_token_skips_unsafe_and_takes_profit(), test_liquidity_pull_triggers_exit()

### Community 41 - "test_analytics_coach_missions.py"
Cohesion: 0.12
Nodes (11): LLMError, OllamaClient, level_for_xp(), xp_for_level(), test_analytics_real_data(), test_coach_offline(), test_levels(), test_llm_local_only() (+3 more)

### Community 42 - "build_agents.py"
Cohesion: 0.60
Nodes (4): ability(), flag(), main(), slug()

### Community 49 - "context.py"
Cohesion: 0.09
Nodes (9): Config, _merge(), AppContext, _decode(), _encode(), StrategyRepo, to_markdown(), ctx() (+1 more)

### Community 57 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 73 - "SensFinderPage"
Cohesion: 0.07
Nodes (11): _check(), cm_per_360(), convert(), edpi(), sens_for_cm(), draw_crosshair(), CameraArena, SensFinderPage (+3 more)

## Knowledge Gaps
- **2 isolated node(s):** `dealbot`, `memebot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 404 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **31 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AppContext` connect `context.py` to `Progression`, `test_ui_smoke.py`, `main_window.py`, `Card`, `LineupRepo`, `Coach`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `Database` (e.g. with `Coach` and `Analytics`) actually correct?**
  _`Database` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11229946524064172 - nodes in this community are weakly interconnected._
- **Why does `Page` connect `main_window.py` to `AnalyticsPage`, `SensFinderPage`, `context.py`, `AimSession`, `StrategyPage`, `AgentsPage`, `Card`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `Card` (e.g. with `AimLabPage` and `AnalyticsPage`) actually correct?**
  _`Card` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.06479113384484228 - nodes in this community are weakly interconnected._