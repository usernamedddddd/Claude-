# Graph Report - Claude-  (2026-12-03)

## Corpus Check
- 140 files · ~90,484 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 16 file(s) not represented in the graph (top: (none) 11, .bat 2, .ini 1)

## Summary
- 1580 nodes · 4002 edges · 94 communities (51 shown, 43 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 398 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `41746b85`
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
- MapsPage
- test_ui_smoke.py
- main_window.py
- GameSensePage
- Card
- Analytics
- LineupRepo
- test_extract_pricing.py
- Coach
- math
- AnalyticsPage
- os
- Http
- PairSnapshot
- memebot/cli.py
- Installing AIM.AI V3 on Windows 10/11
- DealFinder
- Progression
- test_bot.py
- context.py
- drills.py
- test_gamesense.py
- knowledge.py
- Database
- numpy
- SoundLibrary
- WorldSession
- .create
- SettingsPage
- FakeHttp
- metrics.py
- geo.py
- AgentsPage
- heatmap
- JupiterExecutor
- make_zip.py
- test_aim_engine.py
- AimLabPage
- Knowledge
- qa_xvfb.py
- Http
- LineupRepo
- adapter.py
- draw_crosshair
- test_knowledge_and_repos.py
- AimArena
- EmptyHint
- pytest
- sound.py
- Position
- dot
- json
- DrillCanvas
- OllamaClient
- MoverRound
- UI redesign — implementation report

## God Nodes (most connected - your core abstractions)
1. `Database` - 45 edges
2. `Card` - 44 edges
3. `GameSensePage` - 41 edges
4. `label()` - 40 edges
5. `AimLabPage` - 37 edges
6. `Page` - 36 edges
7. `hbox()` - 34 edges
8. `Deal` - 34 edges
9. `WorldSession` - 33 edges
10. `PairSnapshot` - 27 edges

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

## Communities (94 total, 43 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.35
Nodes (13): ExitConfig, exit_signal(), make_snap(), snap(), pos(), test_hold_when_nothing_triggers(), test_liquidity_collapse_exits_first(), test_max_hold_time() (+5 more)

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
Cohesion: 0.22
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
Cohesion: 0.05
Nodes (14): assets_dir(), bundle_root(), config_path(), data_dir(), db_path(), user_dir(), LineupsPage, PlaybookPage (+6 more)

### Community 20 - "AimSession"
Cohesion: 0.22
Nodes (9): AimSession, Target, 2. Architecture, test_flick_hits_and_misses(), test_microflick_spawns_near_previous(), test_moving_targets_expire_and_stay_in_bounds(), test_reaction_flow(), test_tracking_time_on_target() (+1 more)

### Community 21 - "test_analytics_coach_missions.py"
Cohesion: 0.22
Nodes (8): level_for_xp(), xp_for_level(), test_analytics_real_data(), test_coach_offline(), test_levels(), test_missions_and_xp(), test_streak_counts_consecutive_days(), play()

### Community 22 - "MapsPage"
Cohesion: 0.10
Nodes (3): _article(), MapsPage, AnnotationCanvas

### Community 23 - "test_ui_smoke.py"
Cohesion: 0.09
Nodes (23): MainWindow, _find_slot(), main(), _setup_logging(), _play_finder(), test_2d_run_survives_layout_change_during_countdown(), test_agents_counterplay_and_matchup_notes(), test_aim_lab_3d_session_pb_and_playlist() (+15 more)

### Community 26 - "Card"
Cohesion: 0.17
Nodes (7): CommandPage, _combo(), Card, hbox(), Kpi, label(), page()

### Community 29 - "test_extract_pricing.py"
Cohesion: 0.16
Nodes (17): detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Location, _cents(), decode_price() (+9 more)

### Community 30 - "Coach"
Cohesion: 0.18
Nodes (4): Coach, _avg(), _summarise(), 1. Inspection and migration report (2026-12-01)

### Community 31 - "math"
Cohesion: 0.07
Nodes (16): angle_between(), CameraSession, CamTarget, _dir(), score(), vertical_fov(), accuracy(), RoundResult (+8 more)

### Community 32 - "AnalyticsPage"
Cohesion: 0.12
Nodes (8): exercise_name(), AnalyticsPage, done(), _fmt(), MissionsPage, Heatmap, line_chart(), plot_series()

### Community 34 - "Http"
Cohesion: 0.19
Nodes (8): build(), export(), is_store_deal(), Deal, Sources, run(), SourceStatus, test_export_keeps_store_deals_only()

### Community 35 - "PairSnapshot"
Cohesion: 0.13
Nodes (8): Candidate, EntryConfig, PairSnapshot, entry_rejection(), ExitSignal, momentum_score(), test_entry_filters_reject(), test_good_pair_passes()

### Community 36 - "memebot/cli.py"
Cohesion: 0.14
Nodes (10): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge(), SafetyConfig, evaluate_report() (+2 more)

### Community 37 - "Installing AIM.AI V3 on Windows 10/11"
Cohesion: 0.11
Nodes (16): 1. Install Python 3.12, 2. Get the project, 3. Run from source, 4. Build the .exe (optional), 5. Optional: local AI model (RTX 3080 12 GB), 6. Optional: GPU status through PyTorch, Backups and moving to a new PC, Installing AIM.AI V3 on Windows 10/11 (+8 more)

### Community 38 - "DealFinder"
Cohesion: 0.20
Nodes (4): DealFinder, Store, State, test_finder_end_to_end()

### Community 40 - "test_bot.py"
Cohesion: 0.18
Nodes (9): Bot, Config, DexScreener, RugCheck, make_bot(), Market, raw_pair(), test_buys_safe_token_skips_unsafe_and_takes_profit() (+1 more)

### Community 41 - "context.py"
Cohesion: 0.08
Nodes (6): scaled(), Config, _merge(), AppContext, ctx(), main()

### Community 42 - "drills.py"
Cohesion: 0.19
Nodes (6): dist(), ReconRound, seg_circle_hit(), SmokeScene, test_recon_matching_is_order_independent(), test_smoke_geometry_and_greedy_benchmark()

### Community 43 - "test_gamesense.py"
Cohesion: 0.16
Nodes (8): answering_abilities(), counterplay(), matchup(), matchup_ref(), summary(), test_counterplay_and_matchups(), test_summary_is_storable(), test_utility_quiz()

### Community 44 - "knowledge.py"
Cohesion: 0.26
Nodes (9): KnowledgeError, _load(), normalise_agents(), validate_agents(), validate_maps(), validate_playbooks(), test_playbook_validation_rejects_bad_comp(), test_schema_rejects_bad_flag() (+1 more)

### Community 45 - "Database"
Cohesion: 0.25
Nodes (4): Database, test_corrupt_database_is_moved_aside_not_deleted(), test_migrations_create_schema(), test_session_persists_after_restart()

### Community 47 - "numpy"
Cohesion: 0.27
Nodes (5): analyse(), _cv2(), VisionUnavailable, test_missing_file(), test_recording_analysis_finds_motion()

### Community 49 - "WorldSession"
Cohesion: 0.14
Nodes (14): ShotEvent, scaled(), Scenario3D, WorldSession, WTarget, test_best_score_and_history_per_difficulty(), test_flash_dodge_and_head_line(), aim_at() (+6 more)

### Community 50 - ".create"
Cohesion: 0.22
Nodes (4): _decode(), _encode(), StrategyRepo, to_markdown()

### Community 51 - "SettingsPage"
Cohesion: 0.18
Nodes (6): _Job, run_async(), _Signals, CoachPage, done(), fail()

### Community 53 - "metrics.py"
Cohesion: 0.17
Nodes (8): classify_miss(), click_score(), consistency(), heatmap(), reaction_score(), tracking_score(), test_consistency_and_heatmap(), test_overshoot_classification()

### Community 54 - "geo.py"
Cohesion: 0.21
Nodes (9): Chain, chain_for_osm(), find_stores(), haversine_miles(), overpass_query(), parse_overpass(), test_chain_for_osm(), test_haversine() (+1 more)

### Community 56 - "heatmap"
Cohesion: 0.40
Nodes (4): 3. Knowledge sources and verification, 4. Development checklist, 5. Test results and limitations, AIM.AI V3 — Architecture, Migration Report and Status

### Community 57 - "JupiterExecutor"
Cohesion: 0.09
Nodes (11): ExecutionConfig, JupiterExecutor, PaperExecutor, Fill, Going live (only after paper results convince you), How it works, Layout, Limitations (+3 more)

### Community 61 - "test_aim_engine.py"
Cohesion: 0.28
Nodes (5): ExerciseSpec, validate(), ScenarioDialog, test_scaling_monotonic(), test_spec_validation()

### Community 73 - "AimLabPage"
Cohesion: 0.06
Nodes (10): _check(), cm_per_360(), convert(), edpi(), sens_for_cm(), CameraArena, AimLabPage, SensFinderPage (+2 more)

### Community 75 - "qa_xvfb.py"
Cohesion: 0.23
Nodes (5): check(), excepthook(), play_click_exercise(), shot(), wait()

### Community 76 - "Http"
Cohesion: 0.25
Nodes (3): geocode(), Http, test_geocode_zip()

### Community 78 - "LineupRepo"
Cohesion: 0.21
Nodes (3): _clean(), _decode(), LineupRepo

### Community 79 - "adapter.py"
Cohesion: 0.29
Nodes (8): adapt(), _mentions(), _swaps(), to_markdown(), validate_team(), test_adapt_bind_team(), test_partial_team_and_kayo_matching(), test_team_validation()

### Community 81 - "test_knowledge_and_repos.py"
Cohesion: 0.23
Nodes (4): composition_warnings(), role_balance(), test_composition_warnings(), test_strategy_save_export_import()

### Community 83 - "EmptyHint"
Cohesion: 0.21
Nodes (3): EmptyHint, vscroll(), What changed

### Community 84 - "pytest"
Cohesion: 0.23
Nodes (9): test_import_non_json_is_readable(), test_backup_export_import_merge(), test_generic_helpers_reject_unknown_table(), test_import_rejects_garbage(), test_refuses_newer_database(), test_annotations(), test_lineup_crud_and_filters(), test_lineup_image_attach() (+1 more)

### Community 88 - "json"
Cohesion: 0.15
Nodes (7): test_roster_and_maps(), ability(), flag(), main(), slug(), main(), fake_http()

### Community 90 - "OllamaClient"
Cohesion: 0.36
Nodes (3): LLMError, OllamaClient, test_llm_local_only()

### Community 92 - "UI redesign — implementation report"
Cohesion: 0.33
Nodes (5): Bugs found while testing the redesign (fixed), Deliberate deviation from the handoff, Tests, UI redesign — implementation report, Unchanged constraints

## Knowledge Gaps
- **2 isolated node(s):** `dealbot`, `memebot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 465 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **43 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Database` connect `Database` to `Progression`, `context.py`, `Knowledge`, `knowledge.py`, `LineupRepo`, `SoundLibrary`, `test_knowledge_and_repos.py`, `.create`, `pytest`, `Analytics`, `LineupRepo`?**
  _High betweenness centrality (0.051) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `Database` (e.g. with `AppContext` and `SoundLibrary`) actually correct?**
  _`Database` has 6 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12121212121212122 - nodes in this community are weakly interconnected._
- **Why does `Page` connect `main_window.py` to `AnalyticsPage`, `AimLabPage`, `StrategyPage`, `context.py`, `SettingsPage`, `MapsPage`, `AgentsPage`, `GameSensePage`, `Card`, `.refresh`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `Card` (e.g. with `AgentsPage` and `AimLabPage`) actually correct?**
  _`Card` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14623655913978495 - nodes in this community are weakly interconnected._