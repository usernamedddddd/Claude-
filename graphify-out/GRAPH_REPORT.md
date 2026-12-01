# Graph Report - Claude-  (2026-12-01)

## Corpus Check
- 126 files · ~64,890 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 17 file(s) not represented in the graph (top: (none) 12, .bat 2, .ini 1)

## Summary
- 1318 nodes · 3274 edges · 77 communities (44 shown, 33 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 327 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2ee9f879`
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
- ExerciseSpec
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
- SensFinder
- analytics.py
- AimLabPage
- Deal
- Bot
- memebot/cli.py
- Installing AIM.AI V3 on Windows 10/11
- DealFinder
- Progression
- test_bot.py
- OllamaClient
- Database
- SettingsPage
- test_sources_geo.py
- LineupsPage
- Knowledge
- CameraSession
- AimSession
- AppContext
- StrategyRepo
- run_async
- CoachPage
- draw_crosshair
- AgentsPage
- metrics.py
- memebot — Solana memecoin scanner & trading bot
- make_zip.py
- SensFinderPage
- test_analytics_coach_missions.py
- camera.py
- AIM.AI V3 — Architecture, Migration Report and Status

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

## Communities (77 total, 33 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.18
Nodes (19): EntryConfig, ExitConfig, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap(), snap() (+11 more)

### Community 1 - "sources.py"
Cohesion: 0.16
Nodes (10): clean_text(), feed_name(), _id(), _parse_date(), parse_feed(), _repair_xml(), _scan_feed(), _tag() (+2 more)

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
Cohesion: 0.20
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

### Community 20 - "ExerciseSpec"
Cohesion: 0.11
Nodes (7): ExerciseSpec, scaled(), validate(), AimArena, ScenarioDialog, test_scaling_monotonic(), test_spec_validation()

### Community 21 - "pytest"
Cohesion: 0.09
Nodes (21): KnowledgeError, _load(), validate_agents(), validate_maps(), validate_playbooks(), composition_warnings(), role_balance(), analyse() (+13 more)

### Community 22 - "StrategyPage"
Cohesion: 0.09
Nodes (3): MapsPage, StrategyPage, AnnotationCanvas

### Community 23 - "test_ui_smoke.py"
Cohesion: 0.07
Nodes (23): ShotEvent, probe(), recommend_num_gpu(), assets_dir(), bundle_root(), config_path(), data_dir(), db_path() (+15 more)

### Community 25 - "json"
Cohesion: 0.12
Nodes (6): now_iso(), _encode(), ability(), main(), main(), fake_http()

### Community 26 - "Card"
Cohesion: 0.17
Nodes (7): CommandPage, _combo(), MissionsPage, Card, Kpi, label(), page()

### Community 27 - "PairSnapshot"
Cohesion: 0.11
Nodes (7): ExecutionConfig, Executor, JupiterExecutor, PaperExecutor, Fill, PairSnapshot, test_buy_signs_and_sends()

### Community 28 - "LineupRepo"
Cohesion: 0.08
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

### Community 32 - "analytics.py"
Cohesion: 0.24
Nodes (5): AnalyticsPage, done(), _fmt(), line_chart(), plot_series()

### Community 33 - "AimLabPage"
Cohesion: 0.16
Nodes (3): AimLabPage, Fullscreen, Heatmap

### Community 34 - "Deal"
Cohesion: 0.13
Nodes (8): build(), export(), is_store_deal(), Http, Sources, run(), SourceStatus, test_fetch_all_reports_status_and_dedupes()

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
Cohesion: 0.21
Nodes (4): DealFinder, Store, State, test_finder_end_to_end()

### Community 40 - "test_bot.py"
Cohesion: 0.21
Nodes (6): Config, make_bot(), Market, raw_pair(), test_buys_safe_token_skips_unsafe_and_takes_profit(), test_liquidity_pull_triggers_exit()

### Community 41 - "OllamaClient"
Cohesion: 0.18
Nodes (4): LLMError, OllamaClient, probe(), test_llm_local_only()

### Community 42 - "Database"
Cohesion: 0.23
Nodes (3): Database, test_migrations_create_schema(), test_session_persists_after_restart()

### Community 44 - "test_sources_geo.py"
Cohesion: 0.16
Nodes (17): find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), Location, parse_reddit(), test_export_keeps_store_deals_only() (+9 more)

### Community 47 - "CameraSession"
Cohesion: 0.28
Nodes (5): CameraSession, CamTarget, test_counts_turn_exactly_like_a_game(), test_hit_by_turning_onto_target(), test_overshoot_detected_in_angle_space()

### Community 48 - "AimSession"
Cohesion: 0.29
Nodes (8): AimSession, 2. Architecture, test_flick_hits_and_misses(), test_microflick_spawns_near_previous(), test_moving_targets_expire_and_stay_in_bounds(), test_reaction_flow(), test_tracking_time_on_target(), seed()

### Community 49 - "AppContext"
Cohesion: 0.14
Nodes (5): Config, _merge(), AppContext, ctx(), main()

### Community 50 - "StrategyRepo"
Cohesion: 0.29
Nodes (3): _decode(), StrategyRepo, to_markdown()

### Community 51 - "run_async"
Cohesion: 0.25
Nodes (3): _Job, run_async(), _Signals

### Community 52 - "CoachPage"
Cohesion: 0.46
Nodes (3): CoachPage, done(), fail()

### Community 56 - "metrics.py"
Cohesion: 0.11
Nodes (10): accuracy(), classify_miss(), click_score(), consistency(), heatmap(), reaction_score(), tracking_score(), RoundResult (+2 more)

### Community 57 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 73 - "SensFinderPage"
Cohesion: 0.08
Nodes (8): _check(), cm_per_360(), convert(), edpi(), sens_for_cm(), CameraArena, SensFinderPage, test_cm360_roundtrip()

### Community 74 - "test_analytics_coach_missions.py"
Cohesion: 0.16
Nodes (12): level_for_xp(), xp_for_level(), test_analytics_real_data(), test_coach_offline(), test_levels(), test_missions_and_xp(), test_streak_counts_consecutive_days(), play() (+4 more)

### Community 77 - "camera.py"
Cohesion: 0.19
Nodes (7): angle_between(), _dir(), score(), vertical_fov(), Target, test_projection_centre_and_edge(), test_score_rewards_speed_and_accuracy()

### Community 78 - "AIM.AI V3 — Architecture, Migration Report and Status"
Cohesion: 0.40
Nodes (4): 3. Knowledge sources and verification, 4. Development checklist, 5. Test results and limitations, AIM.AI V3 — Architecture, Migration Report and Status

## Knowledge Gaps
- **2 isolated node(s):** `dealbot`, `memebot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 401 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **33 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Page` connect `main_window.py` to `analytics.py`, `AimLabPage`, `SensFinderPage`, `SettingsPage`, `LineupsPage`, `AppContext`, `CoachPage`, `StrategyPage`, `AgentsPage`, `Card`, `.refresh`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `Database` (e.g. with `Coach` and `Analytics`) actually correct?**
  _`Database` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14112903225806453 - nodes in this community are weakly interconnected._
- **Why does `MapsPage` connect `StrategyPage` to `main_window.py`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `Card` (e.g. with `AimLabPage` and `AnalyticsPage`) actually correct?**
  _`Card` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Should `app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.06479113384484228 - nodes in this community are weakly interconnected._