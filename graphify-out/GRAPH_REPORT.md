# Graph Report - Claude-  (2026-12-03)

## Corpus Check
- 139 files · ~87,885 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: (none) 12, .bat 2, .ini 1)

## Summary
- 1547 nodes · 3913 edges · 80 communities (44 shown, 36 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 372 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1707a71d`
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
- pytest
- MapsPage
- test_ui_smoke.py
- main_window.py
- GameSensePage
- Card
- memebot/config.py
- LineupRepo
- test_extract_pricing.py
- Coach
- math
- AnalyticsPage
- context.py
- export.py
- DexScreener
- memebot/cli.py
- Installing AIM.AI V3 on Windows 10/11
- DealFinder
- Progression
- test_bot.py
- pytest
- drills.py
- test_gamesense.py
- Position
- Database
- Http
- numpy
- SoundLibrary
- WorldSession
- .create
- SettingsPage
- FakeHttp
- CrosshairPreview
- OllamaClient
- AgentsPage
- heatmap
- JupiterExecutor
- make_zip.py
- AimLabPage
- Knowledge
- qa_xvfb.py
- user_dir
- CoachPage
- world.py

## God Nodes (most connected - your core abstractions)
1. `Database` - 45 edges
2. `GameSensePage` - 44 edges
3. `label()` - 41 edges
4. `Page` - 36 edges
5. `Card` - 35 edges
6. `Deal` - 34 edges
7. `hbox()` - 34 edges
8. `WorldSession` - 31 edges
9. `AimLabPage` - 29 edges
10. `now_iso()` - 27 edges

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

## Communities (80 total, 36 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.15
Nodes (21): Candidate, EntryConfig, ExitConfig, PairSnapshot, entry_rejection(), exit_signal(), ExitSignal, momentum_score() (+13 more)

### Community 1 - "sources.py"
Cohesion: 0.09
Nodes (25): clean_text(), _matches_any(), haversine_miles(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit() (+17 more)

### Community 2 - "Portfolio"
Cohesion: 0.19
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.19
Nodes (15): Config, load_config(), _load_file(), rank_deals(), score_deal(), deal(), test_category_filter(), test_env_overrides() (+7 more)

### Community 4 - "app.js"
Cohesion: 0.06
Nodes (63): ago(), CAT, catFilter, directionsUrl(), esc(), fetchJson(), geocode(), init() (+55 more)

### Community 5 - "entry"
Cohesion: 0.04
Nodes (45): chain, entry, allowed_quote_symbols, max_age_minutes, max_liquidity_usd, max_market_cap_usd, max_price_change_m5_pct, min_age_minutes (+37 more)

### Community 6 - "dealbot/cli.py"
Cohesion: 0.16
Nodes (18): Chain, display(), cmd_deals(), cmd_decode(), cmd_stores(), cmd_test_alert(), cmd_tips(), cmd_watch() (+10 more)

### Community 7 - "env"
Cohesion: 0.05
Nodes (39): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, DEALBOT_ALERT_MIN_SCORE (+31 more)

### Community 8 - "steps"
Cohesion: 0.06
Nodes (35): concurrency, cancel-in-progress, group, environment, if, needs, runs-on, steps (+27 more)

### Community 9 - "dealbot: find penny items and clearance deals near you"
Cohesion: 0.20
Nodes (9): Alerts on your phone, dealbot: find penny items and clearance deals near you, Hourly alerts on your phone, with no computer running, How it works, Layout, On your phone (iPhone or Android), Price-tag cheat sheet (`dealbot decode`), Quick start (computer) (+1 more)

### Community 10 - "StrategyPage"
Cohesion: 0.09
Nodes (3): LineupsPage, PlaybookPage, StrategyPage

### Community 20 - "AimSession"
Cohesion: 0.06
Nodes (24): ExerciseSpec, scaled(), validate(), classify_miss(), click_score(), consistency(), reaction_score(), tracking_score() (+16 more)

### Community 21 - "pytest"
Cohesion: 0.06
Nodes (35): KnowledgeError, _load(), normalise_agents(), validate_agents(), validate_maps(), validate_playbooks(), adapt(), _mentions() (+27 more)

### Community 22 - "MapsPage"
Cohesion: 0.08
Nodes (4): DrillCanvas, _article(), MapsPage, AnnotationCanvas

### Community 23 - "test_ui_smoke.py"
Cohesion: 0.09
Nodes (21): MainWindow, _find_slot(), main(), _setup_logging(), _play_finder(), test_agents_counterplay_and_matchup_notes(), test_aim_lab_3d_session_pb_and_playlist(), test_aim_lab_fullscreen_roundtrip() (+13 more)

### Community 26 - "Card"
Cohesion: 0.19
Nodes (6): _combo(), Card, hbox(), Kpi, label(), page()

### Community 28 - "LineupRepo"
Cohesion: 0.10
Nodes (5): now_iso(), _clean(), _decode(), LineupRepo, _encode()

### Community 29 - "test_extract_pricing.py"
Cohesion: 0.16
Nodes (17): detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Deal, _cents(), decode_price() (+9 more)

### Community 30 - "Coach"
Cohesion: 0.10
Nodes (4): Coach, Analytics, _avg(), _summarise()

### Community 31 - "math"
Cohesion: 0.06
Nodes (18): angle_between(), CameraSession, CamTarget, _dir(), score(), vertical_fov(), accuracy(), RoundResult (+10 more)

### Community 32 - "AnalyticsPage"
Cohesion: 0.16
Nodes (6): AnalyticsPage, done(), _fmt(), Heatmap, line_chart(), plot_series()

### Community 33 - "context.py"
Cohesion: 0.11
Nodes (5): AppContext, probe(), recommend_num_gpu(), ctx(), main()

### Community 34 - "export.py"
Cohesion: 0.29
Nodes (5): cmd_export(), build(), export(), is_store_deal(), test_export_keeps_store_deals_only()

### Community 36 - "memebot/cli.py"
Cohesion: 0.23
Nodes (6): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge()

### Community 37 - "Installing AIM.AI V3 on Windows 10/11"
Cohesion: 0.11
Nodes (16): 1. Install Python 3.12, 2. Get the project, 3. Run from source, 4. Build the .exe (optional), 5. Optional: local AI model (RTX 3080 12 GB), 6. Optional: GPU status through PyTorch, Backups and moving to a new PC, Installing AIM.AI V3 on Windows 10/11 (+8 more)

### Community 38 - "DealFinder"
Cohesion: 0.14
Nodes (12): chain_for_osm(), DealFinder, find_stores(), geocode(), overpass_query(), parse_overpass(), Location, Store (+4 more)

### Community 40 - "test_bot.py"
Cohesion: 0.15
Nodes (11): Config, SafetyConfig, evaluate_report(), RugCheck, SafetyVerdict, make_bot(), Market, raw_pair() (+3 more)

### Community 41 - "pytest"
Cohesion: 0.16
Nodes (9): level_for_xp(), xp_for_level(), test_analytics_real_data(), test_coach_offline(), test_import_non_json_is_readable(), test_levels(), test_missions_and_xp(), test_streak_counts_consecutive_days() (+1 more)

### Community 42 - "drills.py"
Cohesion: 0.16
Nodes (8): dist(), MoverRound, ReconRound, seg_circle_hit(), SmokeScene, test_mover_prediction(), test_recon_matching_is_order_independent(), test_smoke_geometry_and_greedy_benchmark()

### Community 43 - "test_gamesense.py"
Cohesion: 0.16
Nodes (8): answering_abilities(), counterplay(), matchup(), matchup_ref(), summary(), test_counterplay_and_matchups(), test_summary_is_storable(), test_utility_quiz()

### Community 44 - "Position"
Cohesion: 0.23
Nodes (4): Bot, Executor, Fill, Position

### Community 45 - "Database"
Cohesion: 0.17
Nodes (5): Database, test_corrupt_database_is_moved_aside_not_deleted(), test_migrations_create_schema(), test_refuses_newer_database(), test_session_persists_after_restart()

### Community 47 - "numpy"
Cohesion: 0.27
Nodes (5): analyse(), _cv2(), VisionUnavailable, test_missing_file(), test_recording_analysis_finds_motion()

### Community 49 - "WorldSession"
Cohesion: 0.14
Nodes (14): ShotEvent, scaled(), Scenario3D, WorldSession, WTarget, test_best_score_and_history_per_difficulty(), test_flash_dodge_and_head_line(), aim_at() (+6 more)

### Community 50 - ".create"
Cohesion: 0.21
Nodes (3): _decode(), StrategyRepo, to_markdown()

### Community 51 - "SettingsPage"
Cohesion: 0.15
Nodes (4): _Job, run_async(), _Signals, SettingsPage

### Community 54 - "OllamaClient"
Cohesion: 0.27
Nodes (4): LLMError, OllamaClient, probe(), test_llm_local_only()

### Community 56 - "heatmap"
Cohesion: 0.22
Nodes (6): heatmap(), 1. Inspection and migration report (2026-12-01), 3. Knowledge sources and verification, 4. Development checklist, 5. Test results and limitations, AIM.AI V3 — Architecture, Migration Report and Status

### Community 57 - "JupiterExecutor"
Cohesion: 0.16
Nodes (8): JupiterExecutor, Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start, test_buy_signs_and_sends()

### Community 73 - "AimLabPage"
Cohesion: 0.06
Nodes (10): _check(), cm_per_360(), convert(), edpi(), sens_for_cm(), CameraArena, AimLabPage, SensFinderPage (+2 more)

### Community 75 - "qa_xvfb.py"
Cohesion: 0.23
Nodes (5): check(), excepthook(), play_click_exercise(), shot(), wait()

### Community 76 - "user_dir"
Cohesion: 0.13
Nodes (8): Config, _merge(), assets_dir(), bundle_root(), config_path(), data_dir(), db_path(), user_dir()

### Community 78 - "CoachPage"
Cohesion: 0.57
Nodes (3): CoachPage, done(), fail()

### Community 80 - "world.py"
Cohesion: 0.18
Nodes (3): exercise_name(), CommandPage, MissionsPage

## Knowledge Gaps
- **2 isolated node(s):** `dealbot`, `memebot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 449 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **36 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Database` connect `Database` to `context.py`, `Progression`, `pytest`, `Knowledge`, `SoundLibrary`, `.create`, `AimSession`, `pytest`, `LineupRepo`, `Coach`?**
  _High betweenness centrality (0.041) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `Database` (e.g. with `AppContext` and `SoundLibrary`) actually correct?**
  _`Database` has 6 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_strategy.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14509246088193456 - nodes in this community are weakly interconnected._
- **Why does `Page` connect `main_window.py` to `AnalyticsPage`, `context.py`, `AimLabPage`, `StrategyPage`, `CoachPage`, `world.py`, `SettingsPage`, `MapsPage`, `AgentsPage`, `GameSensePage`, `Card`, `.refresh`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `GameSensePage` (e.g. with `MoverRound` and `ReconRound`) actually correct?**
  _`GameSensePage` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0851063829787234 - nodes in this community are weakly interconnected._