# Graph Report - Claude-  (2026-12-03)

## Corpus Check
- 140 files · ~90,567 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 16 file(s) not represented in the graph (top: (none) 11, .bat 2, .ini 1)

## Summary
- 1583 nodes · 4005 edges · 91 communities (49 shown, 42 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 397 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `81c79e62`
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
- aim_lab.py
- test_ui_smoke.py
- main_window.py
- GameSensePage
- Card
- Analytics
- LineupRepo
- test_extract_pricing.py
- Coach
- math
- analytics.py
- os
- export.py
- DexScreener
- memebot/cli.py
- Installing AIM.AI V3 on Windows 10/11
- finder.py
- Progression
- test_bot.py
- AppContext
- drills.py
- test_gamesense.py
- pytest
- Database
- .notify
- SoundLibrary
- WorldSession
- .create
- CoachPage
- FakeHttp
- metrics.py
- screenshots.py
- AgentsPage
- heatmap
- JupiterExecutor
- make_zip.py
- test_aim_engine.py
- AimLabPage
- Knowledge
- qa_xvfb.py
- Http
- AnalyticsPage
- memebot — Solana memecoin scanner & trading bot
- context.py
- main.py
- AimArena
- EmptyHint
- test_database.py
- _find_slot
- Position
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
- `What changed` --references--> `EmptyHint`  [INFERRED]
  AIM_AI_V3/docs/UI_REDESIGN.md → AIM_AI_V3/app/ui/widgets.py
- `2. Architecture` --references--> `OllamaClient`  [INFERRED]
  AIM_AI_V3/docs/ARCHITECTURE.md → AIM_AI_V3/app/ai_coach/llm.py
- `What changed` --references--> `vscroll()`  [INFERRED]
  AIM_AI_V3/docs/UI_REDESIGN.md → AIM_AI_V3/app/ui/widgets.py

## Import Cycles
- None detected.

## Communities (91 total, 42 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.17
Nodes (20): EntryConfig, ExitConfig, PairSnapshot, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap() (+12 more)

### Community 1 - "sources.py"
Cohesion: 0.09
Nodes (23): clean_text(), haversine_miles(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml() (+15 more)

### Community 2 - "Portfolio"
Cohesion: 0.19
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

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
Cohesion: 0.19
Nodes (15): Chain, display(), cmd_deals(), cmd_decode(), cmd_export(), cmd_stores(), cmd_test_alert(), cmd_tips() (+7 more)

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
Cohesion: 0.06
Nodes (5): LineupsPage, _article(), MapsPage, StrategyPage, AnnotationCanvas

### Community 20 - "AimSession"
Cohesion: 0.19
Nodes (10): AimSession, ShotEvent, Target, 2. Architecture, test_flick_hits_and_misses(), test_microflick_spawns_near_previous(), test_moving_targets_expire_and_stay_in_bounds(), test_reaction_flow() (+2 more)

### Community 21 - "test_analytics_coach_missions.py"
Cohesion: 0.16
Nodes (9): level_for_xp(), xp_for_level(), test_analytics_real_data(), test_coach_offline(), test_import_non_json_is_readable(), test_levels(), test_missions_and_xp(), test_streak_counts_consecutive_days() (+1 more)

### Community 22 - "aim_lab.py"
Cohesion: 0.13
Nodes (5): exercise_name(), MissionsPage, Fullscreen, vscroll(), What changed

### Community 23 - "test_ui_smoke.py"
Cohesion: 0.17
Nodes (17): _play_finder(), test_2d_run_survives_layout_change_during_countdown(), test_agents_counterplay_and_matchup_notes(), test_aim_lab_3d_session_pb_and_playlist(), test_aim_lab_fullscreen_roundtrip(), test_aim_session_through_ui(), test_coach_page_offline(), test_every_page_builds_and_refreshes() (+9 more)

### Community 26 - "Card"
Cohesion: 0.20
Nodes (7): CommandPage, _combo(), Card, hbox(), Kpi, label(), page()

### Community 27 - "Analytics"
Cohesion: 0.11
Nodes (4): Analytics, _avg(), _summarise(), fake_http()

### Community 28 - "LineupRepo"
Cohesion: 0.09
Nodes (6): now_iso(), _clean(), _decode(), LineupRepo, PlaybookRepo, _encode()

### Community 29 - "test_extract_pricing.py"
Cohesion: 0.16
Nodes (17): detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Deal, _cents(), decode_price() (+9 more)

### Community 31 - "math"
Cohesion: 0.06
Nodes (18): angle_between(), CameraSession, CamTarget, _dir(), score(), vertical_fov(), accuracy(), RoundResult (+10 more)

### Community 32 - "analytics.py"
Cohesion: 0.13
Nodes (6): _Job, run_async(), _Signals, done(), line_chart(), plot_series()

### Community 34 - "export.py"
Cohesion: 0.33
Nodes (4): build(), export(), is_store_deal(), test_export_keeps_store_deals_only()

### Community 36 - "memebot/cli.py"
Cohesion: 0.18
Nodes (6): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge()

### Community 37 - "Installing AIM.AI V3 on Windows 10/11"
Cohesion: 0.11
Nodes (16): 1. Install Python 3.12, 2. Get the project, 3. Run from source, 4. Build the .exe (optional), 5. Optional: local AI model (RTX 3080 12 GB), 6. Optional: GPU status through PyTorch, Backups and moving to a new PC, Installing AIM.AI V3 on Windows 10/11 (+8 more)

### Community 38 - "finder.py"
Cohesion: 0.12
Nodes (15): chain_for_osm(), DealFinder, _matches_any(), score_deal(), find_stores(), geocode(), overpass_query(), parse_overpass() (+7 more)

### Community 40 - "test_bot.py"
Cohesion: 0.12
Nodes (11): Config, SafetyConfig, evaluate_report(), RugCheck, SafetyVerdict, make_bot(), Market, raw_pair() (+3 more)

### Community 41 - "AppContext"
Cohesion: 0.24
Nodes (3): Config, AppContext, ctx()

### Community 42 - "drills.py"
Cohesion: 0.19
Nodes (6): dist(), ReconRound, seg_circle_hit(), SmokeScene, test_recon_matching_is_order_independent(), test_smoke_geometry_and_greedy_benchmark()

### Community 43 - "test_gamesense.py"
Cohesion: 0.16
Nodes (8): answering_abilities(), counterplay(), matchup(), matchup_ref(), summary(), test_counterplay_and_matchups(), test_summary_is_storable(), test_utility_quiz()

### Community 44 - "pytest"
Cohesion: 0.05
Nodes (36): KnowledgeError, _load(), normalise_agents(), validate_agents(), validate_maps(), validate_playbooks(), adapt(), _mentions() (+28 more)

### Community 45 - "Database"
Cohesion: 0.25
Nodes (4): Database, test_corrupt_database_is_moved_aside_not_deleted(), test_migrations_create_schema(), test_session_persists_after_restart()

### Community 47 - ".notify"
Cohesion: 0.21
Nodes (4): SettingsPage, done(), probe(), reset()

### Community 49 - "WorldSession"
Cohesion: 0.14
Nodes (13): scaled(), Scenario3D, WorldSession, WTarget, test_best_score_and_history_per_difficulty(), test_flash_dodge_and_head_line(), aim_at(), test_click_miss_and_overshoot() (+5 more)

### Community 50 - ".create"
Cohesion: 0.27
Nodes (3): _decode(), StrategyRepo, to_markdown()

### Community 51 - "CoachPage"
Cohesion: 0.33
Nodes (3): CoachPage, done(), fail()

### Community 53 - "metrics.py"
Cohesion: 0.21
Nodes (7): classify_miss(), click_score(), consistency(), reaction_score(), tracking_score(), test_consistency_and_heatmap(), test_overshoot_classification()

### Community 54 - "screenshots.py"
Cohesion: 0.17
Nodes (3): MainWindow, win(), main()

### Community 56 - "heatmap"
Cohesion: 0.22
Nodes (6): heatmap(), 1. Inspection and migration report (2026-12-01), 3. Knowledge sources and verification, 4. Development checklist, 5. Test results and limitations, AIM.AI V3 — Architecture, Migration Report and Status

### Community 57 - "JupiterExecutor"
Cohesion: 0.14
Nodes (3): ExecutionConfig, JupiterExecutor, test_buy_signs_and_sends()

### Community 61 - "test_aim_engine.py"
Cohesion: 0.21
Nodes (6): ExerciseSpec, scaled(), validate(), ScenarioDialog, test_scaling_monotonic(), test_spec_validation()

### Community 73 - "AimLabPage"
Cohesion: 0.06
Nodes (9): _check(), cm_per_360(), convert(), edpi(), sens_for_cm(), CameraArena, AimLabPage, SensFinderPage (+1 more)

### Community 75 - "qa_xvfb.py"
Cohesion: 0.23
Nodes (5): check(), excepthook(), play_click_exercise(), shot(), wait()

### Community 78 - "AnalyticsPage"
Cohesion: 0.27
Nodes (3): AnalyticsPage, _fmt(), Heatmap

### Community 79 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 80 - "context.py"
Cohesion: 0.09
Nodes (10): _merge(), assets_dir(), bundle_root(), config_path(), data_dir(), db_path(), user_dir(), draw_crosshair() (+2 more)

### Community 84 - "test_database.py"
Cohesion: 0.40
Nodes (4): test_backup_export_import_merge(), test_generic_helpers_reject_unknown_table(), test_import_rejects_garbage(), test_refuses_newer_database()

### Community 86 - "Position"
Cohesion: 0.19
Nodes (5): Bot, Executor, PaperExecutor, Fill, Position

### Community 90 - "OllamaClient"
Cohesion: 0.36
Nodes (3): LLMError, OllamaClient, test_llm_local_only()

### Community 92 - "UI redesign — implementation report"
Cohesion: 0.33
Nodes (5): Bugs found while testing the redesign (fixed), Deliberate deviation from the handoff, Tests, UI redesign — implementation report, Unchanged constraints

## Knowledge Gaps
- **2 isolated node(s):** `dealbot`, `memebot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 467 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **42 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `AimLabPage` connect `AimLabPage` to `AnalyticsPage`, `AimArena`, `aim_lab.py`, `main_window.py`, `Card`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `Database` (e.g. with `AppContext` and `SoundLibrary`) actually correct?**
  _`Database` has 6 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09090909090909091 - nodes in this community are weakly interconnected._
- **Why does `Card` connect `Card` to `analytics.py`, `AimLabPage`, `StrategyPage`, `AnalyticsPage`, `.notify`, `context.py`, `CoachPage`, `EmptyHint`, `aim_lab.py`, `AgentsPage`, `main_window.py`, `GameSensePage`?**
  _High betweenness centrality (0.031) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `Card` (e.g. with `AgentsPage` and `AimLabPage`) actually correct?**
  _`Card` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.06479113384484228 - nodes in this community are weakly interconnected._