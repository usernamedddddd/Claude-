# Graph Report - Claude-  (2026-12-03)

## Corpus Check
- 146 files · ~95,518 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: (none) 11, .bat 2, .ico 1)

## Summary
- 1679 nodes · 4250 edges · 93 communities (49 shown, 44 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 415 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6fe8e065`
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
- test_analytics_coach_missions.py
- vscroll
- test_ui_smoke.py
- main_window.py
- GameSensePage
- Card
- Analytics
- LineupRepo
- test_extract_pricing.py
- MapsPage
- math
- analytics.py
- rawinput.py
- json
- DexScreener
- memebot/cli.py
- Installing AIM.AI V3 on Windows 10/11
- DealFinder
- Progression
- test_bot.py
- AppContext
- drills.py
- test_gamesense.py
- pytest
- Database
- geo.py
- SoundLibrary
- WorldSession
- .create
- CoachPage
- FakeHttp
- metrics.py
- sensitivity.py
- AgentsPage
- heatmap
- JupiterExecutor
- make_zip.py
- test_aim_engine.py
- AimLabPage
- Knowledge
- Http
- AnalyticsPage
- draw_crosshair
- paths.py
- ReconRound
- AimArena
- EmptyHint
- build_agents.py
- dot
- DrillCanvas
- OllamaClient
- UI redesign — implementation report

## God Nodes (most connected - your core abstractions)
1. `Database` - 44 edges
2. `Card` - 43 edges
3. `label()` - 42 edges
4. `GameSensePage` - 41 edges
5. `WorldSession` - 40 edges
6. `AimLabPage` - 35 edges
7. `Page` - 35 edges
8. `Deal` - 34 edges
9. `hbox()` - 34 edges
10. `SensFinderPage` - 32 edges

## Surprising Connections (you probably didn't know these)
- `Layout` --references--> `JupiterExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Layout` --references--> `PaperExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `1. Inspection and migration report (2026-12-01)` --references--> `heatmap()`  [INFERRED]
  AIM_AI_V3/docs/ARCHITECTURE.md → AIM_AI_V3/app/aim_engine/metrics.py
- `2. Architecture` --references--> `OllamaClient`  [INFERRED]
  AIM_AI_V3/docs/ARCHITECTURE.md → AIM_AI_V3/app/ai_coach/llm.py
- `What changed` --references--> `EmptyHint`  [INFERRED]
  AIM_AI_V3/docs/UI_REDESIGN.md → AIM_AI_V3/app/ui/widgets.py

## Import Cycles
- None detected.

## Communities (93 total, 44 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.17
Nodes (20): EntryConfig, ExitConfig, PairSnapshot, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap() (+12 more)

### Community 1 - "sources.py"
Cohesion: 0.12
Nodes (18): clean_text(), _matches_any(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml() (+10 more)

### Community 2 - "Portfolio"
Cohesion: 0.17
Nodes (11): cmd_status(), RiskConfig, ClosedTrade, Position, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss() (+3 more)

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

### Community 10 - "StrategyPage"
Cohesion: 0.08
Nodes (6): LineupsPage, SettingsPage, done(), probe(), reset(), StrategyPage

### Community 20 - "AimSession"
Cohesion: 0.24
Nodes (8): AimSession, 2. Architecture, test_flick_hits_and_misses(), test_microflick_spawns_near_previous(), test_moving_targets_expire_and_stay_in_bounds(), test_reaction_flow(), test_tracking_time_on_target(), seed()

### Community 21 - "test_analytics_coach_missions.py"
Cohesion: 0.20
Nodes (9): level_for_xp(), xp_for_level(), test_analytics_real_data(), test_coach_offline(), test_import_non_json_is_readable(), test_levels(), test_missions_and_xp(), test_streak_counts_consecutive_days() (+1 more)

### Community 23 - "test_ui_smoke.py"
Cohesion: 0.05
Nodes (34): MainWindow, Scenario3DDialog, run_first_time(), SetupWizard, _find_slot(), _play_finder(), _quick_3d_run(), test_2d_run_survives_layout_change_during_countdown() (+26 more)

### Community 26 - "Card"
Cohesion: 0.18
Nodes (8): CommandPage, _combo(), Card, Fullscreen, hbox(), Kpi, label(), page()

### Community 27 - "Analytics"
Cohesion: 0.10
Nodes (5): Coach, Analytics, _avg(), _summarise(), 1. Inspection and migration report (2026-12-01)

### Community 28 - "LineupRepo"
Cohesion: 0.09
Nodes (5): now_iso(), _clean(), _decode(), LineupRepo, PlaybookRepo

### Community 29 - "test_extract_pricing.py"
Cohesion: 0.16
Nodes (18): detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Deal, Location, _cents() (+10 more)

### Community 30 - "MapsPage"
Cohesion: 0.11
Nodes (3): _article(), MapsPage, AnnotationCanvas

### Community 31 - "math"
Cohesion: 0.07
Nodes (16): angle_between(), CameraSession, CamTarget, _dir(), score(), vertical_fov(), RoundResult, SensFinder (+8 more)

### Community 32 - "analytics.py"
Cohesion: 0.11
Nodes (8): exercise_name(), _Job, run_async(), _Signals, done(), MissionsPage, line_chart(), plot_series()

### Community 33 - "rawinput.py"
Cohesion: 0.12
Nodes (12): decode(), MSG, RAWINPUTDEVICE, RAWINPUTHEADER, RAWMOUSE, RawMouse, Sounds, _write() (+4 more)

### Community 34 - "json"
Cohesion: 0.14
Nodes (3): _encode(), main(), fake_http()

### Community 35 - "DexScreener"
Cohesion: 0.13
Nodes (4): Bot, Candidate, DexScreener, Executor

### Community 36 - "memebot/cli.py"
Cohesion: 0.21
Nodes (6): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge()

### Community 37 - "Installing AIM.AI V3 on Windows 10/11"
Cohesion: 0.11
Nodes (17): 1. Install Python 3.12, 2. Get the project, 3. Run from source, 4. Build the .exe (optional), 5. Optional: local AI model (RTX 3080 12 GB), 6. Optional: GPU status through PyTorch, 7. Installer and code signing (optional), Backups and moving to a new PC (+9 more)

### Community 38 - "DealFinder"
Cohesion: 0.23
Nodes (4): DealFinder, Store, State, test_finder_end_to_end()

### Community 40 - "test_bot.py"
Cohesion: 0.11
Nodes (11): Config, SafetyConfig, evaluate_report(), RugCheck, SafetyVerdict, make_bot(), Market, raw_pair() (+3 more)

### Community 41 - "AppContext"
Cohesion: 0.16
Nodes (5): Config, _merge(), AppContext, ctx(), main()

### Community 42 - "drills.py"
Cohesion: 0.19
Nodes (6): dist(), MoverRound, seg_circle_hit(), SmokeScene, test_mover_prediction(), test_smoke_geometry_and_greedy_benchmark()

### Community 43 - "test_gamesense.py"
Cohesion: 0.15
Nodes (8): answering_abilities(), counterplay(), matchup(), matchup_ref(), summary(), test_counterplay_and_matchups(), test_summary_is_storable(), test_utility_quiz()

### Community 44 - "pytest"
Cohesion: 0.07
Nodes (33): KnowledgeError, _load(), normalise_agents(), validate_agents(), validate_maps(), validate_playbooks(), adapt(), _mentions() (+25 more)

### Community 45 - "Database"
Cohesion: 0.21
Nodes (6): Database, test_backup_export_import_merge(), test_corrupt_database_is_moved_aside_not_deleted(), test_migrations_create_schema(), test_refuses_newer_database(), test_session_persists_after_restart()

### Community 47 - "geo.py"
Cohesion: 0.16
Nodes (11): Chain, chain_for_osm(), find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), test_chain_for_osm() (+3 more)

### Community 49 - "WorldSession"
Cohesion: 0.08
Nodes (24): rank(), thresholds(), ShotEvent, scaled(), Scenario3D, scenario_from_dict(), validate3d(), WorldSession (+16 more)

### Community 50 - ".create"
Cohesion: 0.29
Nodes (3): _decode(), StrategyRepo, to_markdown()

### Community 51 - "CoachPage"
Cohesion: 0.46
Nodes (3): CoachPage, done(), fail()

### Community 53 - "metrics.py"
Cohesion: 0.15
Nodes (9): accuracy(), classify_miss(), click_score(), consistency(), heatmap(), reaction_score(), tracking_score(), test_consistency_and_heatmap() (+1 more)

### Community 54 - "sensitivity.py"
Cohesion: 0.27
Nodes (7): _check(), cm_per_360(), convert(), edpi(), sens_for_cm(), raw_mouse(), test_cm360_roundtrip()

### Community 56 - "heatmap"
Cohesion: 0.33
Nodes (5): 3. Knowledge sources and verification, 3b. Additions (2026-12-03), 4. Development checklist, 5. Test results and limitations, AIM.AI V3 — Architecture, Migration Report and Status

### Community 57 - "JupiterExecutor"
Cohesion: 0.13
Nodes (11): ExecutionConfig, JupiterExecutor, PaperExecutor, Fill, Going live (only after paper results convince you), How it works, Layout, Limitations (+3 more)

### Community 61 - "test_aim_engine.py"
Cohesion: 0.19
Nodes (7): ExerciseSpec, scaled(), validate(), Target, ScenarioDialog, test_scaling_monotonic(), test_spec_validation()

### Community 73 - "AimLabPage"
Cohesion: 0.06
Nodes (3): CameraArena, AimLabPage, SensFinderPage

### Community 76 - "Http"
Cohesion: 0.12
Nodes (9): build(), export(), is_store_deal(), Http, Sources, run(), SourceStatus, test_export_keeps_store_deals_only() (+1 more)

### Community 78 - "AnalyticsPage"
Cohesion: 0.27
Nodes (3): AnalyticsPage, _fmt(), Heatmap

### Community 80 - "paths.py"
Cohesion: 0.10
Nodes (13): probe(), recommend_num_gpu(), assets_dir(), bundle_root(), config_path(), data_dir(), db_path(), user_dir() (+5 more)

### Community 84 - "build_agents.py"
Cohesion: 0.60
Nodes (4): ability(), flag(), main(), slug()

### Community 90 - "OllamaClient"
Cohesion: 0.36
Nodes (3): LLMError, OllamaClient, test_llm_local_only()

### Community 92 - "UI redesign — implementation report"
Cohesion: 0.33
Nodes (5): Bugs found while testing the redesign (fixed), Deliberate deviation from the handoff, Tests, UI redesign — implementation report, Unchanged constraints

## Knowledge Gaps
- **2 isolated node(s):** `dealbot`, `memebot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 493 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **44 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Page` connect `main_window.py` to `analytics.py`, `AimLabPage`, `StrategyPage`, `AnalyticsPage`, `CoachPage`, `EmptyHint`, `.refresh`, `AgentsPage`, `GameSensePage`, `Card`, `MapsPage`?**
  _High betweenness centrality (0.042) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `Database` (e.g. with `AppContext` and `SoundLibrary`) actually correct?**
  _`Database` has 5 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11764705882352941 - nodes in this community are weakly interconnected._
- **Why does `SensFinderPage` connect `AimLabPage` to `main_window.py`, `Card`, `math`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Are the 10 inferred relationships involving `Card` (e.g. with `AgentsPage` and `AnalyticsPage`) actually correct?**
  _`Card` has 10 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14623655913978495 - nodes in this community are weakly interconnected._