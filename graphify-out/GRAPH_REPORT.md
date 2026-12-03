# Graph Report - Claude-  (2026-12-03)

## Corpus Check
- 133 files · ~79,325 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: (none) 12, .bat 2, .ini 1)

## Summary
- 1433 nodes · 3597 edges · 81 communities (44 shown, 37 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 348 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `471a17ba`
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
- StrategyPage
- package.json
- CLAUDE.md
- .claude/CLAUDE.md
- sw.js
- dealbot
- memebot
- AimSession
- test_knowledge_and_repos.py
- MapsPage
- test_ui_smoke.py
- main_window.py
- json
- Card
- PairSnapshot
- LineupRepo
- test_extract_pricing.py
- Coach
- math
- AnalyticsPage
- hardware.py
- Deal
- Bot
- memebot/cli.py
- Installing AIM.AI V3 on Windows 10/11
- DealFinder
- Progression
- test_bot.py
- pytest
- paths.py
- MainWindow
- geo.py
- Database
- Http
- numpy
- AimArena
- WorldSession
- strategies/repo.py
- run_async
- FakeHttp
- draw_crosshair
- .notify
- AgentsPage
- sensitivity.py
- memebot — Solana memecoin scanner & trading bot
- make_zip.py
- AimLabPage
- Knowledge
- qa_xvfb.py
- context.py
- AnnotationCanvas
- CoachPage
- exercise_name

## God Nodes (most connected - your core abstractions)
1. `Database` - 41 edges
2. `Card` - 35 edges
3. `label()` - 34 edges
4. `Page` - 34 edges
5. `Deal` - 34 edges
6. `AimLabPage` - 33 edges
7. `WorldSession` - 29 edges
8. `hbox()` - 27 edges
9. `PairSnapshot` - 27 edges
10. `Analytics` - 26 edges

## Surprising Connections (you probably didn't know these)
- `Layout` --references--> `JupiterExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Layout` --references--> `PaperExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `2. Architecture` --references--> `OllamaClient`  [INFERRED]
  AIM_AI_V3/docs/ARCHITECTURE.md → AIM_AI_V3/app/ai_coach/llm.py
- `1. Inspection and migration report (2026-12-01)` --references--> `heatmap()`  [INFERRED]
  AIM_AI_V3/docs/ARCHITECTURE.md → AIM_AI_V3/app/aim_engine/metrics.py
- `2. Architecture` --references--> `AimSession`  [INFERRED]
  AIM_AI_V3/docs/ARCHITECTURE.md → AIM_AI_V3/app/aim_engine/session.py

## Import Cycles
- None detected.

## Communities (81 total, 37 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.18
Nodes (19): EntryConfig, ExitConfig, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap(), snap() (+11 more)

### Community 1 - "sources.py"
Cohesion: 0.12
Nodes (19): clean_text(), _matches_any(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml() (+11 more)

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
Cohesion: 0.06
Nodes (30): ExerciseSpec, scaled(), validate(), accuracy(), classify_miss(), click_score(), consistency(), heatmap() (+22 more)

### Community 21 - "test_knowledge_and_repos.py"
Cohesion: 0.17
Nodes (10): KnowledgeError, _load(), normalise_agents(), validate_agents(), validate_maps(), validate_playbooks(), test_composition_warnings(), test_playbook_validation_rejects_bad_comp() (+2 more)

### Community 23 - "test_ui_smoke.py"
Cohesion: 0.17
Nodes (15): _find_slot(), _play_finder(), test_aim_lab_3d_session_pb_and_playlist(), test_aim_lab_fullscreen_roundtrip(), test_aim_session_through_ui(), test_coach_page_offline(), test_every_page_builds_and_refreshes(), test_fullscreen_returns_widget_to_its_nested_slot() (+7 more)

### Community 25 - "json"
Cohesion: 0.19
Nodes (6): test_roster_and_maps(), ability(), flag(), main(), slug(), main()

### Community 26 - "Card"
Cohesion: 0.21
Nodes (7): CommandPage, _combo(), Card, hbox(), Kpi, label(), page()

### Community 27 - "PairSnapshot"
Cohesion: 0.11
Nodes (7): ExecutionConfig, Executor, JupiterExecutor, PaperExecutor, Fill, PairSnapshot, test_buy_signs_and_sends()

### Community 28 - "LineupRepo"
Cohesion: 0.12
Nodes (3): now_iso(), _clean(), _encode()

### Community 29 - "test_extract_pricing.py"
Cohesion: 0.16
Nodes (17): detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Location, _cents(), decode_price() (+9 more)

### Community 30 - "Coach"
Cohesion: 0.09
Nodes (4): Coach, Analytics, _avg(), _summarise()

### Community 31 - "math"
Cohesion: 0.08
Nodes (15): angle_between(), CameraSession, CamTarget, _dir(), score(), vertical_fov(), RoundResult, SensFinder (+7 more)

### Community 32 - "AnalyticsPage"
Cohesion: 0.16
Nodes (6): AnalyticsPage, done(), _fmt(), Heatmap, line_chart(), plot_series()

### Community 34 - "Deal"
Cohesion: 0.19
Nodes (8): build(), export(), is_store_deal(), Deal, Sources, run(), SourceStatus, test_export_keeps_store_deals_only()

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
Cohesion: 0.22
Nodes (4): DealFinder, Store, State, test_finder_end_to_end()

### Community 40 - "test_bot.py"
Cohesion: 0.21
Nodes (6): Config, make_bot(), Market, raw_pair(), test_buys_safe_token_skips_unsafe_and_takes_profit(), test_liquidity_pull_triggers_exit()

### Community 41 - "pytest"
Cohesion: 0.10
Nodes (19): level_for_xp(), xp_for_level(), test_analytics_real_data(), test_coach_offline(), test_import_non_json_is_readable(), test_levels(), test_missions_and_xp(), test_streak_counts_consecutive_days() (+11 more)

### Community 42 - "paths.py"
Cohesion: 0.35
Nodes (6): assets_dir(), bundle_root(), config_path(), data_dir(), db_path(), user_dir()

### Community 43 - "MainWindow"
Cohesion: 0.16
Nodes (4): MainWindow, main(), _setup_logging(), win()

### Community 44 - "geo.py"
Cohesion: 0.21
Nodes (9): Chain, chain_for_osm(), find_stores(), haversine_miles(), overpass_query(), parse_overpass(), test_chain_for_osm(), test_haversine() (+1 more)

### Community 45 - "Database"
Cohesion: 0.24
Nodes (3): Database, test_corrupt_database_is_moved_aside_not_deleted(), test_migrations_create_schema()

### Community 46 - "Http"
Cohesion: 0.25
Nodes (3): geocode(), Http, test_geocode_zip()

### Community 47 - "numpy"
Cohesion: 0.27
Nodes (5): analyse(), _cv2(), VisionUnavailable, test_missing_file(), test_recording_analysis_finds_motion()

### Community 49 - "WorldSession"
Cohesion: 0.09
Nodes (16): LLMError, OllamaClient, ShotEvent, scaled(), Scenario3D, WorldSession, WTarget, test_best_score_and_history_per_difficulty() (+8 more)

### Community 50 - "strategies/repo.py"
Cohesion: 0.14
Nodes (14): adapt(), _mentions(), _swaps(), to_markdown(), validate_team(), composition_warnings(), _decode(), role_balance() (+6 more)

### Community 51 - "run_async"
Cohesion: 0.25
Nodes (3): _Job, run_async(), _Signals

### Community 54 - ".notify"
Cohesion: 0.16
Nodes (3): PlaybookPage, SettingsPage, probe()

### Community 56 - "sensitivity.py"
Cohesion: 0.42
Nodes (6): _check(), cm_per_360(), convert(), edpi(), sens_for_cm(), test_cm360_roundtrip()

### Community 57 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 73 - "AimLabPage"
Cohesion: 0.06
Nodes (6): CameraArena, AimLabPage, SensFinderPage, Sounds, _write(), Fullscreen

### Community 75 - "qa_xvfb.py"
Cohesion: 0.23
Nodes (5): check(), excepthook(), play_click_exercise(), shot(), wait()

### Community 76 - "context.py"
Cohesion: 0.10
Nodes (7): Config, _merge(), AppContext, _decode(), LineupRepo, ctx(), main()

### Community 78 - "CoachPage"
Cohesion: 0.39
Nodes (3): CoachPage, done(), fail()

## Knowledge Gaps
- **2 isolated node(s):** `dealbot`, `memebot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 427 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **37 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Analytics` connect `Coach` to `Progression`, `pytest`, `Knowledge`, `context.py`, `WorldSession`, `LineupRepo`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `Database` (e.g. with `AppContext` and `LineupRepo`) actually correct?**
  _`Database` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12121212121212122 - nodes in this community are weakly interconnected._
- **Why does `AimLabPage` connect `AimLabPage` to `main_window.py`, `Card`, `AnalyticsPage`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `Card` (e.g. with `AimLabPage` and `AnalyticsPage`) actually correct?**
  _`Card` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14623655913978495 - nodes in this community are weakly interconnected._