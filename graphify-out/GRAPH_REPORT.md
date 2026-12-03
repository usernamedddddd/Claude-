# Graph Report - Claude-  (2026-12-03)

## Corpus Check
- 139 files · ~88,421 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: (none) 12, .bat 2, .ini 1)

## Summary
- 1554 nodes · 3929 edges · 90 communities (45 shown, 45 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 372 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `4c016555`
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
- LineupRepo
- test_extract_pricing.py
- Coach
- SensFinder
- AnalyticsPage
- os
- Http
- DexScreener
- bot.py
- Installing AIM.AI V3 on Windows 10/11
- DealFinder
- Progression
- test_bot.py
- json
- drills.py
- test_gamesense.py
- math
- Database
- numpy
- SoundLibrary
- WorldSession
- .create
- SettingsPage
- FakeHttp
- metrics.py
- SettingsPage
- AgentsPage
- heatmap
- JupiterExecutor
- make_zip.py
- test_aim_engine.py
- AimLabPage
- Knowledge
- qa_xvfb.py
- user_dir
- CoachPage
- MainWindow
- aim_lab.py
- CameraSession
- AimArena
- paths.py
- PlaybookPage
- sound.py
- ReconRound
- dot
- _find_slot

## God Nodes (most connected - your core abstractions)
1. `Database` - 45 edges
2. `GameSensePage` - 44 edges
3. `label()` - 41 edges
4. `Page` - 36 edges
5. `Card` - 34 edges
6. `Deal` - 34 edges
7. `hbox()` - 34 edges
8. `WorldSession` - 33 edges
9. `AimLabPage` - 32 edges
10. `PairSnapshot` - 27 edges

## Surprising Connections (you probably didn't know these)
- `Layout` --references--> `PaperExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Layout` --references--> `JupiterExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `1. Inspection and migration report (2026-12-01)` --references--> `heatmap()`  [INFERRED]
  AIM_AI_V3/docs/ARCHITECTURE.md → AIM_AI_V3/app/aim_engine/metrics.py
- `2. Architecture` --references--> `OllamaClient`  [INFERRED]
  AIM_AI_V3/docs/ARCHITECTURE.md → AIM_AI_V3/app/ai_coach/llm.py
- `2. Architecture` --references--> `AimSession`  [INFERRED]
  AIM_AI_V3/docs/ARCHITECTURE.md → AIM_AI_V3/app/aim_engine/session.py

## Import Cycles
- None detected.

## Communities (90 total, 45 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.17
Nodes (20): EntryConfig, ExitConfig, PairSnapshot, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap() (+12 more)

### Community 1 - "sources.py"
Cohesion: 0.10
Nodes (23): ability(), flag(), main(), slug(), clean_text(), _matches_any(), feed_name(), _id() (+15 more)

### Community 2 - "Portfolio"
Cohesion: 0.19
Nodes (11): cmd_status(), RiskConfig, ClosedTrade, Position, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss() (+3 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.16
Nodes (19): Config, load_config(), _load_file(), rank_deals(), deal(), test_category_filter(), test_cli_decode(), test_env_overrides() (+11 more)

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
Cohesion: 0.26
Nodes (9): AimSession, ShotEvent, 2. Architecture, test_flick_hits_and_misses(), test_microflick_spawns_near_previous(), test_moving_targets_expire_and_stay_in_bounds(), test_reaction_flow(), test_tracking_time_on_target() (+1 more)

### Community 21 - "pytest"
Cohesion: 0.05
Nodes (40): LLMError, OllamaClient, KnowledgeError, _load(), normalise_agents(), validate_agents(), validate_maps(), validate_playbooks() (+32 more)

### Community 22 - "MapsPage"
Cohesion: 0.08
Nodes (4): DrillCanvas, _article(), MapsPage, AnnotationCanvas

### Community 23 - "test_ui_smoke.py"
Cohesion: 0.18
Nodes (16): _play_finder(), test_agents_counterplay_and_matchup_notes(), test_aim_lab_3d_session_pb_and_playlist(), test_aim_lab_fullscreen_roundtrip(), test_aim_session_through_ui(), test_coach_page_offline(), test_every_page_builds_and_refreshes(), test_finder_inside_aim_lab_uses_3d_scenarios_and_feeds_training() (+8 more)

### Community 26 - "Card"
Cohesion: 0.19
Nodes (7): CommandPage, _combo(), Card, hbox(), Kpi, label(), page()

### Community 28 - "LineupRepo"
Cohesion: 0.09
Nodes (4): _clean(), _decode(), LineupRepo, PlaybookRepo

### Community 29 - "test_extract_pricing.py"
Cohesion: 0.13
Nodes (20): Chain, chain_for_osm(), detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Deal (+12 more)

### Community 30 - "Coach"
Cohesion: 0.11
Nodes (5): Coach, Analytics, _avg(), _summarise(), 1. Inspection and migration report (2026-12-01)

### Community 31 - "SensFinder"
Cohesion: 0.19
Nodes (3): SensFinder, test_finder_converges_on_true_optimum(), test_override_and_validation()

### Community 32 - "AnalyticsPage"
Cohesion: 0.12
Nodes (8): exercise_name(), AnalyticsPage, done(), _fmt(), MissionsPage, Heatmap, line_chart(), plot_series()

### Community 34 - "Http"
Cohesion: 0.12
Nodes (9): build(), export(), is_store_deal(), Http, Sources, run(), SourceStatus, test_export_keeps_store_deals_only() (+1 more)

### Community 35 - "DexScreener"
Cohesion: 0.14
Nodes (3): Bot, Candidate, DexScreener

### Community 36 - "bot.py"
Cohesion: 0.14
Nodes (7): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge(), Executor

### Community 37 - "Installing AIM.AI V3 on Windows 10/11"
Cohesion: 0.11
Nodes (16): 1. Install Python 3.12, 2. Get the project, 3. Run from source, 4. Build the .exe (optional), 5. Optional: local AI model (RTX 3080 12 GB), 6. Optional: GPU status through PyTorch, Backups and moving to a new PC, Installing AIM.AI V3 on Windows 10/11 (+8 more)

### Community 38 - "DealFinder"
Cohesion: 0.14
Nodes (13): DealFinder, score_deal(), find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), Location (+5 more)

### Community 40 - "test_bot.py"
Cohesion: 0.15
Nodes (11): Config, SafetyConfig, evaluate_report(), RugCheck, SafetyVerdict, make_bot(), Market, raw_pair() (+3 more)

### Community 41 - "json"
Cohesion: 0.14
Nodes (4): now_iso(), _encode(), main(), fake_http()

### Community 42 - "drills.py"
Cohesion: 0.19
Nodes (6): dist(), MoverRound, seg_circle_hit(), SmokeScene, test_mover_prediction(), test_smoke_geometry_and_greedy_benchmark()

### Community 43 - "test_gamesense.py"
Cohesion: 0.16
Nodes (8): answering_abilities(), counterplay(), matchup(), matchup_ref(), summary(), test_counterplay_and_matchups(), test_summary_is_storable(), test_utility_quiz()

### Community 44 - "math"
Cohesion: 0.20
Nodes (7): angle_between(), _dir(), score(), vertical_fov(), RoundResult, test_projection_centre_and_edge(), test_score_rewards_speed_and_accuracy()

### Community 45 - "Database"
Cohesion: 0.21
Nodes (6): Database, test_backup_export_import_merge(), test_corrupt_database_is_moved_aside_not_deleted(), test_migrations_create_schema(), test_refuses_newer_database(), test_session_persists_after_restart()

### Community 47 - "numpy"
Cohesion: 0.27
Nodes (5): analyse(), _cv2(), VisionUnavailable, test_missing_file(), test_recording_analysis_finds_motion()

### Community 49 - "WorldSession"
Cohesion: 0.14
Nodes (13): scaled(), Scenario3D, WorldSession, WTarget, test_best_score_and_history_per_difficulty(), test_flash_dodge_and_head_line(), aim_at(), test_click_miss_and_overshoot() (+5 more)

### Community 50 - ".create"
Cohesion: 0.16
Nodes (6): AppContext, _decode(), StrategyRepo, to_markdown(), ctx(), main()

### Community 51 - "SettingsPage"
Cohesion: 0.15
Nodes (4): _Job, run_async(), _Signals, CrosshairPreview

### Community 53 - "metrics.py"
Cohesion: 0.13
Nodes (9): accuracy(), classify_miss(), click_score(), consistency(), heatmap(), reaction_score(), tracking_score(), test_consistency_and_heatmap() (+1 more)

### Community 56 - "heatmap"
Cohesion: 0.40
Nodes (4): 3. Knowledge sources and verification, 4. Development checklist, 5. Test results and limitations, AIM.AI V3 — Architecture, Migration Report and Status

### Community 57 - "JupiterExecutor"
Cohesion: 0.12
Nodes (11): ExecutionConfig, JupiterExecutor, PaperExecutor, Fill, Going live (only after paper results convince you), How it works, Layout, Limitations (+3 more)

### Community 61 - "test_aim_engine.py"
Cohesion: 0.22
Nodes (6): ExerciseSpec, validate(), Target, ScenarioDialog, test_scaling_monotonic(), test_spec_validation()

### Community 73 - "AimLabPage"
Cohesion: 0.06
Nodes (10): _check(), cm_per_360(), convert(), edpi(), sens_for_cm(), CameraArena, AimLabPage, SensFinderPage (+2 more)

### Community 75 - "qa_xvfb.py"
Cohesion: 0.23
Nodes (5): check(), excepthook(), play_click_exercise(), shot(), wait()

### Community 78 - "CoachPage"
Cohesion: 0.39
Nodes (3): CoachPage, done(), fail()

### Community 79 - "MainWindow"
Cohesion: 0.16
Nodes (4): MainWindow, main(), _setup_logging(), win()

### Community 81 - "CameraSession"
Cohesion: 0.28
Nodes (5): CameraSession, CamTarget, test_counts_turn_exactly_like_a_game(), test_hit_by_turning_onto_target(), test_overshoot_detected_in_angle_space()

### Community 83 - "paths.py"
Cohesion: 0.30
Nodes (6): assets_dir(), bundle_root(), config_path(), data_dir(), db_path(), user_dir()

## Knowledge Gaps
- **2 isolated node(s):** `dealbot`, `memebot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 452 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **45 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Page` connect `main_window.py` to `AnalyticsPage`, `AimLabPage`, `StrategyPage`, `CoachPage`, `aim_lab.py`, `.create`, `SettingsPage`, `PlaybookPage`, `SettingsPage`, `AgentsPage`, `MapsPage`, `GameSensePage`, `Card`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `Database` (e.g. with `AppContext` and `SoundLibrary`) actually correct?**
  _`Database` has 6 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0951219512195122 - nodes in this community are weakly interconnected._
- **Why does `SensFinderPage` connect `AimLabPage` to `aim_lab.py`, `main_window.py`, `Card`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `GameSensePage` (e.g. with `MoverRound` and `ReconRound`) actually correct?**
  _`GameSensePage` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.06479113384484228 - nodes in this community are weakly interconnected._