# Graph Report - Claude-  (2026-12-03)

## Corpus Check
- 147 files · ~95,786 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: (none) 11, .bat 2, .ico 1)

## Summary
- 1709 nodes · 4282 edges · 106 communities (60 shown, 46 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 416 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `8544646a`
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
- .notify
- package.json
- CLAUDE.md
- .claude/CLAUDE.md
- sw.js
- dealbot
- memebot
- AimSession
- test_analytics_coach_missions.py
- Fullscreen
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
- DexScreener
- memebot/cli.py
- Installing AIM.AI V3 on Windows 10/11
- DealFinder
- Progression
- test_bot.py
- AppContext
- drills.py
- test_gamesense.py
- test_knowledge_and_repos.py
- Database
- steps
- Http
- SoundLibrary
- WorldSession
- .create
- run_async
- FakeHttp
- world.py
- sensitivity.py
- SensFinderPage
- heatmap
- JupiterExecutor
- make_zip.py
- test_sensfinder.py
- AimLabPage
- Knowledge
- test_ranks_and_details.py
- Http
- AnalyticsPage
- draw_crosshair
- os
- Analytics
- AimArena
- EmptyHint
- json
- strategies/repo.py
- CameraArena
- DrillCanvas
- OllamaClient
- UI redesign — implementation report
- LineupRepo
- LineupsPage
- pytest
- paths.py
- numpy
- qa_xvfb.py
- MainWindow
- main.py
- MoverRound
- heatmap
- SetupWizard
- memebot — Solana memecoin scanner & trading bot
- Scenario3DDialog

## God Nodes (most connected - your core abstractions)
1. `Database` - 44 edges
2. `Card` - 43 edges
3. `label()` - 42 edges
4. `GameSensePage` - 41 edges
5. `WorldSession` - 40 edges
6. `Page` - 35 edges
7. `AimLabPage` - 35 edges
8. `Deal` - 34 edges
9. `hbox()` - 34 edges
10. `SensFinderPage` - 32 edges

## Surprising Connections (you probably didn't know these)
- `Layout` --references--> `JupiterExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Layout` --references--> `PaperExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `2. Architecture` --references--> `OllamaClient`  [INFERRED]
  AIM_AI_V3/docs/ARCHITECTURE.md → AIM_AI_V3/app/ai_coach/llm.py
- `1. Inspection and migration report (2026-12-01)` --references--> `heatmap()`  [INFERRED]
  AIM_AI_V3/docs/ARCHITECTURE.md → AIM_AI_V3/app/aim_engine/metrics.py
- `make_snap()` --calls--> `PairSnapshot`  [EXTRACTED]
  tests/conftest.py → memebot/models.py

## Import Cycles
- None detected.

## Communities (106 total, 46 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.18
Nodes (19): EntryConfig, ExitConfig, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap(), snap() (+11 more)

### Community 1 - "sources.py"
Cohesion: 0.13
Nodes (18): clean_text(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml(), _scan_feed() (+10 more)

### Community 2 - "Portfolio"
Cohesion: 0.23
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.14
Nodes (21): Config, load_config(), _load_file(), _matches_any(), rank_deals(), score_deal(), deal(), test_category_filter() (+13 more)

### Community 4 - "app.js"
Cohesion: 0.06
Nodes (63): ago(), CAT, catFilter, directionsUrl(), esc(), fetchJson(), geocode(), init() (+55 more)

### Community 5 - "entry"
Cohesion: 0.04
Nodes (45): chain, entry, allowed_quote_symbols, max_age_minutes, max_liquidity_usd, max_market_cap_usd, max_price_change_m5_pct, min_age_minutes (+37 more)

### Community 6 - "dealbot/cli.py"
Cohesion: 0.17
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

### Community 10 - ".notify"
Cohesion: 0.18
Nodes (4): SettingsPage, done(), probe(), reset()

### Community 20 - "AimSession"
Cohesion: 0.25
Nodes (8): AimSession, 2. Architecture, test_flick_hits_and_misses(), test_microflick_spawns_near_previous(), test_moving_targets_expire_and_stay_in_bounds(), test_reaction_flow(), test_tracking_time_on_target(), seed()

### Community 21 - "test_analytics_coach_missions.py"
Cohesion: 0.22
Nodes (8): level_for_xp(), xp_for_level(), test_analytics_real_data(), test_coach_offline(), test_levels(), test_missions_and_xp(), test_streak_counts_consecutive_days(), play()

### Community 23 - "test_ui_smoke.py"
Cohesion: 0.13
Nodes (22): _find_slot(), _play_finder(), _quick_3d_run(), test_2d_run_survives_layout_change_during_countdown(), test_agents_counterplay_and_matchup_notes(), test_aim_lab_3d_session_pb_and_playlist(), test_aim_lab_fullscreen_roundtrip(), test_aim_session_through_ui() (+14 more)

### Community 26 - "Card"
Cohesion: 0.18
Nodes (7): CommandPage, _combo(), Card, hbox(), Kpi, label(), page()

### Community 28 - "LineupRepo"
Cohesion: 0.13
Nodes (4): now_iso(), _clean(), PlaybookRepo, _encode()

### Community 29 - "test_extract_pricing.py"
Cohesion: 0.12
Nodes (20): Chain, chain_for_osm(), detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Location (+12 more)

### Community 30 - "MapsPage"
Cohesion: 0.08
Nodes (4): _article(), MapsPage, StrategyPage, AnnotationCanvas

### Community 31 - "math"
Cohesion: 0.13
Nodes (5): RoundResult, SensFinder, test_finder_converges_on_true_optimum(), test_finder_progress_roundtrip(), test_override_and_validation()

### Community 32 - "analytics.py"
Cohesion: 0.17
Nodes (5): exercise_name(), done(), MissionsPage, line_chart(), plot_series()

### Community 33 - "rawinput.py"
Cohesion: 0.12
Nodes (12): decode(), MSG, RAWINPUTDEVICE, RAWINPUTHEADER, RAWMOUSE, RawMouse, Sounds, _write() (+4 more)

### Community 35 - "DexScreener"
Cohesion: 0.10
Nodes (4): Bot, Candidate, DexScreener, Position

### Community 36 - "memebot/cli.py"
Cohesion: 0.15
Nodes (11): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge(), SafetyConfig, evaluate_report() (+3 more)

### Community 37 - "Installing AIM.AI V3 on Windows 10/11"
Cohesion: 0.11
Nodes (17): 1. Install Python 3.12, 2. Get the project, 3. Run from source, 4. Build the .exe (optional), 5. Optional: local AI model (RTX 3080 12 GB), 6. Optional: GPU status through PyTorch, 7. Installer and code signing (optional), Backups and moving to a new PC (+9 more)

### Community 38 - "DealFinder"
Cohesion: 0.20
Nodes (4): DealFinder, Store, State, test_finder_end_to_end()

### Community 40 - "test_bot.py"
Cohesion: 0.21
Nodes (6): Config, make_bot(), Market, raw_pair(), test_buys_safe_token_skips_unsafe_and_takes_profit(), test_liquidity_pull_triggers_exit()

### Community 41 - "AppContext"
Cohesion: 0.26
Nodes (3): Config, _merge(), test_corrupt_settings_twice_keeps_starting()

### Community 42 - "drills.py"
Cohesion: 0.16
Nodes (9): dist(), ReconRound, seg_circle_hit(), SmokeScene, summary(), test_recon_matching_is_order_independent(), test_smoke_geometry_and_greedy_benchmark(), test_summary_is_storable() (+1 more)

### Community 43 - "test_gamesense.py"
Cohesion: 0.13
Nodes (7): answering_abilities(), counterplay(), matchup(), matchup_ref(), AgentsPage, _flags(), test_counterplay_and_matchups()

### Community 44 - "test_knowledge_and_repos.py"
Cohesion: 0.17
Nodes (10): KnowledgeError, _load(), normalise_agents(), validate_agents(), validate_maps(), validate_playbooks(), test_composition_warnings(), test_playbook_validation_rejects_bad_comp() (+2 more)

### Community 45 - "Database"
Cohesion: 0.24
Nodes (4): Database, test_corrupt_database_is_moved_aside_not_deleted(), test_migrations_create_schema(), test_session_persists_after_restart()

### Community 46 - "steps"
Cohesion: 0.07
Nodes (28): defaults, runs-on, steps, timeout-minutes, run, QT_QPA_PLATFORM, jobs, build (+20 more)

### Community 47 - "Http"
Cohesion: 0.16
Nodes (9): find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), Http, test_geocode_zip(), test_haversine() (+1 more)

### Community 49 - "WorldSession"
Cohesion: 0.16
Nodes (11): WorldSession, WTarget, test_best_score_and_history_per_difficulty(), test_flash_dodge_and_head_line(), test_tracking_after_turn_breakdown(), aim_at(), test_click_miss_and_overshoot(), test_grid_keeps_three_targets_on_free_cells() (+3 more)

### Community 50 - ".create"
Cohesion: 0.19
Nodes (5): AppContext, _decode(), StrategyRepo, to_markdown(), ctx()

### Community 51 - "run_async"
Cohesion: 0.18
Nodes (6): _Job, run_async(), _Signals, CoachPage, done(), fail()

### Community 53 - "world.py"
Cohesion: 0.17
Nodes (9): angle_between(), _dir(), classify_miss(), click_score(), reaction_score(), tracking_score(), ShotEvent, Target (+1 more)

### Community 54 - "sensitivity.py"
Cohesion: 0.38
Nodes (6): _check(), cm_per_360(), convert(), edpi(), sens_for_cm(), test_cm360_roundtrip()

### Community 56 - "heatmap"
Cohesion: 0.33
Nodes (5): 3. Knowledge sources and verification, 3b. Additions (2026-12-03), 4. Development checklist, 5. Test results and limitations, AIM.AI V3 — Architecture, Migration Report and Status

### Community 57 - "JupiterExecutor"
Cohesion: 0.11
Nodes (7): ExecutionConfig, Executor, JupiterExecutor, PaperExecutor, Fill, PairSnapshot, test_buy_signs_and_sends()

### Community 61 - "test_sensfinder.py"
Cohesion: 0.16
Nodes (10): CameraSession, CamTarget, score(), vertical_fov(), accuracy(), test_counts_turn_exactly_like_a_game(), test_hit_by_turning_onto_target(), test_overshoot_detected_in_angle_space() (+2 more)

### Community 75 - "test_ranks_and_details.py"
Cohesion: 0.12
Nodes (12): rank(), thresholds(), scaled(), Scenario3D, scenario_from_dict(), validate3d(), aim_at(), test_custom_3d_scenario_roundtrip_and_validation() (+4 more)

### Community 76 - "Http"
Cohesion: 0.19
Nodes (8): build(), export(), is_store_deal(), Deal, Sources, run(), SourceStatus, test_export_keeps_store_deals_only()

### Community 78 - "AnalyticsPage"
Cohesion: 0.27
Nodes (3): AnalyticsPage, _fmt(), Heatmap

### Community 80 - "os"
Cohesion: 0.18
Nodes (4): probe(), recommend_num_gpu(), draw(), main()

### Community 81 - "Analytics"
Cohesion: 0.18
Nodes (4): Analytics, _avg(), _summarise(), 1. Inspection and migration report (2026-12-01)

### Community 82 - "AimArena"
Cohesion: 0.11
Nodes (7): ExerciseSpec, scaled(), validate(), AimArena, ScenarioDialog, test_scaling_monotonic(), test_spec_validation()

### Community 83 - "EmptyHint"
Cohesion: 0.15
Nodes (4): PlaybookPage, EmptyHint, vscroll(), What changed

### Community 84 - "json"
Cohesion: 0.17
Nodes (7): test_backup_export_import_merge(), test_roster_and_maps(), ability(), flag(), main(), slug(), main()

### Community 85 - "strategies/repo.py"
Cohesion: 0.22
Nodes (11): adapt(), _mentions(), _swaps(), to_markdown(), validate_team(), composition_warnings(), role_balance(), test_adapt_bind_team() (+3 more)

### Community 90 - "OllamaClient"
Cohesion: 0.26
Nodes (3): LLMError, OllamaClient, test_llm_local_only()

### Community 92 - "UI redesign — implementation report"
Cohesion: 0.33
Nodes (5): Bugs found while testing the redesign (fixed), Deliberate deviation from the handoff, Tests, UI redesign — implementation report, Unchanged constraints

### Community 95 - "pytest"
Cohesion: 0.19
Nodes (9): test_import_non_json_is_readable(), test_generic_helpers_reject_unknown_table(), test_import_rejects_garbage(), test_refuses_newer_database(), test_annotations(), test_lineup_crud_and_filters(), test_lineup_image_attach(), test_playbook() (+1 more)

### Community 96 - "paths.py"
Cohesion: 0.30
Nodes (7): assets_dir(), bundle_root(), config_path(), data_dir(), db_path(), user_dir(), _icon()

### Community 97 - "numpy"
Cohesion: 0.27
Nodes (5): analyse(), _cv2(), VisionUnavailable, test_missing_file(), test_recording_analysis_finds_motion()

### Community 98 - "qa_xvfb.py"
Cohesion: 0.23
Nodes (5): check(), excepthook(), play_click_exercise(), shot(), wait()

### Community 99 - "MainWindow"
Cohesion: 0.18
Nodes (3): MainWindow, win(), main()

### Community 100 - "main.py"
Cohesion: 0.28
Nodes (3): run_first_time(), main(), _setup_logging()

### Community 102 - "heatmap"
Cohesion: 0.29
Nodes (3): consistency(), heatmap(), test_consistency_and_heatmap()

### Community 104 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

## Knowledge Gaps
- **2 isolated node(s):** `dealbot`, `memebot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 511 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **46 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Database` connect `Database` to `context.py`, `Progression`, `Knowledge`, `test_knowledge_and_repos.py`, `SoundLibrary`, `Analytics`, `.create`, `strategies/repo.py`, `OllamaClient`, `Analytics`, `LineupRepo`, `LineupRepo`, `pytest`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `Database` (e.g. with `AppContext` and `SoundLibrary`) actually correct?**
  _`Database` has 5 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._
- **Why does `AimLabPage` connect `AimLabPage` to `.notify`, `CameraArena`, `SensFinderPage`, `main_window.py`, `Card`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._
- **Are the 10 inferred relationships involving `Card` (e.g. with `AgentsPage` and `AnalyticsPage`) actually correct?**
  _`Card` has 10 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14112903225806453 - nodes in this community are weakly interconnected._