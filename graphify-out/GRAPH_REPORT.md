# Graph Report - Claude-  (2026-12-01)

## Corpus Check
- 129 files · ~72,231 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: (none) 12, .bat 2, .ini 1)

## Summary
- 1345 nodes · 3348 edges · 74 communities (42 shown, 32 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 329 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0ae99864`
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
- LineupsPage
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
- json
- Card
- PairSnapshot
- LineupRepo
- test_extract_pricing.py
- Coach
- SensFinder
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
- paths.py
- test_aim_engine.py
- camera.py
- Database
- metrics.py
- CameraSession
- AimArena
- context.py
- strategies/repo.py
- run_async
- FakeHttp
- draw_crosshair
- PlaybookPage
- AgentsPage
- AIM.AI V3 — Architecture, Migration Report and Status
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

## Communities (74 total, 32 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.18
Nodes (19): EntryConfig, ExitConfig, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap(), snap() (+11 more)

### Community 1 - "sources.py"
Cohesion: 0.11
Nodes (21): clean_text(), _matches_any(), haversine_miles(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit() (+13 more)

### Community 2 - "Portfolio"
Cohesion: 0.23
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.20
Nodes (15): Config, load_config(), _load_file(), rank_deals(), deal(), test_category_filter(), test_cli_decode(), test_env_overrides() (+7 more)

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

### Community 10 - "LineupsPage"
Cohesion: 0.11
Nodes (3): LineupsPage, SettingsPage, probe()

### Community 20 - "AimSession"
Cohesion: 0.26
Nodes (9): AimSession, ShotEvent, 2. Architecture, test_flick_hits_and_misses(), test_microflick_spawns_near_previous(), test_moving_targets_expire_and_stay_in_bounds(), test_reaction_flow(), test_tracking_time_on_target() (+1 more)

### Community 21 - "pytest"
Cohesion: 0.07
Nodes (31): KnowledgeError, _load(), normalise_agents(), validate_agents(), validate_maps(), validate_playbooks(), adapt(), _mentions() (+23 more)

### Community 22 - "MapsPage"
Cohesion: 0.08
Nodes (4): _article(), MapsPage, StrategyPage, AnnotationCanvas

### Community 23 - "test_ui_smoke.py"
Cohesion: 0.11
Nodes (15): MainWindow, main(), _setup_logging(), _play_finder(), test_aim_lab_fullscreen_roundtrip(), test_aim_session_through_ui(), test_coach_page_offline(), test_every_page_builds_and_refreshes() (+7 more)

### Community 25 - "json"
Cohesion: 0.11
Nodes (10): test_backup_export_import_merge(), test_generic_helpers_reject_unknown_table(), test_import_rejects_garbage(), test_refuses_newer_database(), ability(), flag(), main(), slug() (+2 more)

### Community 26 - "Card"
Cohesion: 0.15
Nodes (8): CommandPage, _combo(), MissionsPage, Card, hbox(), Kpi, label(), page()

### Community 27 - "PairSnapshot"
Cohesion: 0.11
Nodes (7): ExecutionConfig, Executor, JupiterExecutor, PaperExecutor, Fill, PairSnapshot, test_buy_signs_and_sends()

### Community 28 - "LineupRepo"
Cohesion: 0.10
Nodes (5): now_iso(), _clean(), _decode(), LineupRepo, _encode()

### Community 29 - "test_extract_pricing.py"
Cohesion: 0.13
Nodes (20): Chain, chain_for_osm(), detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Deal (+12 more)

### Community 30 - "Coach"
Cohesion: 0.09
Nodes (4): Analytics, _avg(), _summarise(), 1. Inspection and migration report (2026-12-01)

### Community 31 - "SensFinder"
Cohesion: 0.19
Nodes (3): SensFinder, test_finder_converges_on_true_optimum(), test_override_and_validation()

### Community 32 - "AnalyticsPage"
Cohesion: 0.15
Nodes (6): AnalyticsPage, done(), _fmt(), Heatmap, line_chart(), plot_series()

### Community 34 - "Deal"
Cohesion: 0.12
Nodes (9): build(), export(), is_store_deal(), Http, Sources, run(), SourceStatus, test_export_keeps_store_deals_only() (+1 more)

### Community 35 - "Bot"
Cohesion: 0.10
Nodes (4): Bot, Candidate, DexScreener, Position

### Community 36 - "memebot/cli.py"
Cohesion: 0.15
Nodes (11): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge(), SafetyConfig, evaluate_report() (+3 more)

### Community 37 - "Installing AIM.AI V3 on Windows 10/11"
Cohesion: 0.11
Nodes (16): 1. Install Python 3.12, 2. Get the project, 3. Run from source, 4. Build the .exe (optional), 5. Optional: local AI model (RTX 3080 12 GB), 6. Optional: GPU status through PyTorch, Backups and moving to a new PC, Installing AIM.AI V3 on Windows 10/11 (+8 more)

### Community 38 - "DealFinder"
Cohesion: 0.12
Nodes (15): DealFinder, score_deal(), find_stores(), geocode(), overpass_query(), parse_overpass(), Location, Store (+7 more)

### Community 40 - "test_bot.py"
Cohesion: 0.21
Nodes (6): Config, make_bot(), Market, raw_pair(), test_buys_safe_token_skips_unsafe_and_takes_profit(), test_liquidity_pull_triggers_exit()

### Community 41 - "test_analytics_coach_missions.py"
Cohesion: 0.11
Nodes (11): LLMError, OllamaClient, level_for_xp(), xp_for_level(), test_analytics_real_data(), test_coach_offline(), test_levels(), test_llm_local_only() (+3 more)

### Community 42 - "paths.py"
Cohesion: 0.16
Nodes (8): Config, _merge(), assets_dir(), bundle_root(), config_path(), data_dir(), db_path(), user_dir()

### Community 43 - "test_aim_engine.py"
Cohesion: 0.22
Nodes (7): ExerciseSpec, scaled(), validate(), Target, PlaybookRepo, test_scaling_monotonic(), test_spec_validation()

### Community 44 - "camera.py"
Cohesion: 0.20
Nodes (7): angle_between(), _dir(), score(), vertical_fov(), RoundResult, test_projection_centre_and_edge(), test_score_rewards_speed_and_accuracy()

### Community 45 - "Database"
Cohesion: 0.21
Nodes (3): Database, test_migrations_create_schema(), test_session_persists_after_restart()

### Community 46 - "metrics.py"
Cohesion: 0.13
Nodes (9): accuracy(), classify_miss(), click_score(), consistency(), heatmap(), reaction_score(), tracking_score(), test_consistency_and_heatmap() (+1 more)

### Community 47 - "CameraSession"
Cohesion: 0.28
Nodes (5): CameraSession, CamTarget, test_counts_turn_exactly_like_a_game(), test_hit_by_turning_onto_target(), test_overshoot_detected_in_angle_space()

### Community 49 - "context.py"
Cohesion: 0.12
Nodes (5): Coach, AppContext, Knowledge, ctx(), main()

### Community 50 - "strategies/repo.py"
Cohesion: 0.27
Nodes (3): _decode(), StrategyRepo, to_markdown()

### Community 51 - "run_async"
Cohesion: 0.18
Nodes (6): _Job, run_async(), _Signals, CoachPage, done(), fail()

### Community 56 - "AIM.AI V3 — Architecture, Migration Report and Status"
Cohesion: 0.40
Nodes (4): 3. Knowledge sources and verification, 4. Development checklist, 5. Test results and limitations, AIM.AI V3 — Architecture, Migration Report and Status

### Community 57 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 73 - "SensFinderPage"
Cohesion: 0.06
Nodes (11): _check(), cm_per_360(), convert(), edpi(), sens_for_cm(), CameraArena, AimLabPage, ScenarioDialog (+3 more)

## Knowledge Gaps
- **2 isolated node(s):** `dealbot`, `memebot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 406 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **32 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Page` connect `main_window.py` to `AnalyticsPage`, `SensFinderPage`, `LineupsPage`, `context.py`, `run_async`, `MapsPage`, `AgentsPage`, `PlaybookPage`, `Card`, `.refresh`?**
  _High betweenness centrality (0.042) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `Database` (e.g. with `Coach` and `Analytics`) actually correct?**
  _`Database` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10510510510510511 - nodes in this community are weakly interconnected._
- **Why does `Analytics` connect `Coach` to `context.py`, `LineupRepo`, `Database`, `Progression`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `Card` (e.g. with `AimLabPage` and `AnalyticsPage`) actually correct?**
  _`Card` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.06479113384484228 - nodes in this community are weakly interconnected._