# Graph Report - Claude-  (2026-12-02)

## Corpus Check
- 95 files · ~77,171 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1250 nodes · 3168 edges · 64 communities (44 shown, 20 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 225 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7f92d9f0`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_strategy.py
- sources.py
- Portfolio
- test_finder_cli.py
- dealbot/web/app.js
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
- studio/models.py
- audio.py
- Orchestrator
- cinematic.py
- studio/web/app.js
- create_app
- Renderer
- Position
- time
- Deal
- Context
- json
- export.py
- qa.py
- compositor.py
- DB
- ContentStrategist
- canvas.py
- Http
- Script
- TrendResearcher
- test
- integrations
- bot.py
- Settings
- pipeline.py
- hex_rgb
- World
- PairSnapshot
- TikTok AI Studio
- geo.py
- .execute
- test_bot.py
- spring
- Progress
- install.sh script
- tiktok-studio
- Agent

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 77 edges
2. `Renderer` - 38 edges
3. `Orchestrator` - 35 edges
4. `Deal` - 34 edges
5. `PairSnapshot` - 27 edges
6. `CharacterSpec` - 26 edges
7. `hex_rgb()` - 26 edges
8. `DB` - 25 edges
9. `World` - 25 edges
10. `Script` - 24 edges

## Surprising Connections (you probably didn't know these)
- `Architecture` --references--> `RenderPlan`  [INFERRED]
  tiktok_studio/README.md → tiktok_studio/studio/render/compositor.py
- `Layout` --references--> `JupiterExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Layout` --references--> `PaperExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `make_bot()` --calls--> `Portfolio`  [EXTRACTED]
  tests/test_bot.py → memebot/portfolio.py
- `test_buys_safe_token_skips_unsafe_and_takes_profit()` --calls--> `Portfolio`  [EXTRACTED]
  tests/test_bot.py → memebot/portfolio.py

## Import Cycles
- None detected.

## Communities (64 total, 20 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.17
Nodes (20): EntryConfig, ExitConfig, PairSnapshot, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap() (+12 more)

### Community 1 - "sources.py"
Cohesion: 0.12
Nodes (17): clean_text(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml(), _scan_feed() (+9 more)

### Community 2 - "Portfolio"
Cohesion: 0.18
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.14
Nodes (21): Config, load_config(), _load_file(), _matches_any(), rank_deals(), score_deal(), deal(), test_category_filter() (+13 more)

### Community 4 - "dealbot/web/app.js"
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

### Community 20 - "studio/models.py"
Cohesion: 0.16
Nodes (15): cast_spec(), match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short(), _title_for() (+7 more)

### Community 21 - "audio.py"
Cohesion: 0.08
Nodes (27): hook_score(), hook_types(), estimate_word_times(), kokoro_engine(), syllables(), TTS, TTSResult, _words_from_chars() (+19 more)

### Community 22 - "Orchestrator"
Cohesion: 0.13
Nodes (9): main(), Orchestrator, test_job_retry_backoff_and_stale_recovery(), test_paused_worker_does_not_produce(), test_plan_fills_future_slots_once(), test_script_edit_revalidates_and_requeues(), test_no_two_identical_wide_shots_in_a_row(), test_produce_from_claude_written_script() (+1 more)

### Community 23 - "cinematic.py"
Cohesion: 0.14
Nodes (25): mouth_level(), _ambient(), _camera(), clock(), _clock_face(), _count_up(), _fit(), frame() (+17 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.06
Nodes (17): create_app(), approve(), calendar(), edit_character(), edit_script(), get_settings(), media_url(), present() (+9 more)

### Community 26 - "Renderer"
Cohesion: 0.22
Nodes (6): video(), captions(), encode_frames(), Renderer, TimedScene, test_cinematic_style_renders_every_shot()

### Community 27 - "Position"
Cohesion: 0.13
Nodes (6): Bot, Candidate, DexScreener, Executor, Fill, Position

### Community 28 - "time"
Cohesion: 0.05
Nodes (26): Accounts, AnalyticsManager, NotConnected, PublishingManager, analytics(), disconnect(), tiktok_callback(), chunk_plan() (+18 more)

### Community 29 - "Deal"
Cohesion: 0.16
Nodes (18): detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Deal, Location, _cents() (+10 more)

### Community 30 - "Context"
Cohesion: 0.11
Nodes (11): Context, analytics_manual(), creator_info(), gen_concepts(), refresh_trends(), tiktok_connect(), ctx(), fake_tiktok() (+3 more)

### Community 31 - "json"
Cohesion: 0.23
Nodes (4): DealFinder, Store, State, test_finder_end_to_end()

### Community 32 - "export.py"
Cohesion: 0.21
Nodes (6): build(), export(), is_store_deal(), run(), SourceStatus, test_export_keeps_store_deals_only()

### Community 33 - "qa.py"
Cohesion: 0.18
Nodes (6): fake_http(), detect(), ffprobe(), loudness(), ModerationVerdict, QualityAssurance

### Community 34 - "compositor.py"
Cohesion: 0.14
Nodes (10): mix(), arm_angles(), draw_particles(), _rect(), _star(), build_layers(), Camera, _gradient() (+2 more)

### Community 35 - "DB"
Cohesion: 0.09
Nodes (10): costs(), project_cost(), report(), DB, _decode(), _encode(), LLM, LLMError (+2 more)

### Community 36 - "ContentStrategist"
Cohesion: 0.36
Nodes (4): ContentStrategist, test_full_offline_production(), test_learned_weights_change_scores(), test_research_and_strategy_offline()

### Community 37 - "canvas.py"
Cohesion: 0.14
Nodes (12): clamp(), _draw_lines(), draw_text_block(), ease_in_out(), ease_out_back(), ease_out_cubic(), fit_text(), font() (+4 more)

### Community 38 - "Http"
Cohesion: 0.19
Nodes (5): geocode(), Http, Sources, test_fetch_all_reports_status_and_dedupes(), test_geocode_zip()

### Community 39 - "Script"
Cohesion: 0.26
Nodes (7): ArtDirector, Scriptwriter, add_account(), identity(), produce_script(), Script, test_cast_specs_are_stable_and_capped()

### Community 40 - "TrendResearcher"
Cohesion: 0.23
Nodes (5): classify_niche(), novelty(), _terms(), TrendResearcher, TrendItem

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "integrations"
Cohesion: 0.67
Nodes (4): integrations(), overview(), _has(), _has_espeak()

### Community 43 - "bot.py"
Cohesion: 0.12
Nodes (11): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge(), SafetyConfig, evaluate_report() (+3 more)

### Community 44 - "Settings"
Cohesion: 0.33
Nodes (3): _load_dotenv(), Settings, make_settings()

### Community 45 - "pipeline.py"
Cohesion: 0.13
Nodes (11): project_dir(), Animator, build_plan(), _srt(), VideoEditor, VoiceActor, _bts_collage(), _slot_label() (+3 more)

### Community 46 - "hex_rgb"
Cohesion: 0.23
Nodes (13): char_preview(), hex_rgb(), shade(), _accessory(), _blob(), _dot_face(), _face(), _hair() (+5 more)

### Community 47 - "World"
Cohesion: 0.11
Nodes (7): Cam, camera_path(), clip_near(), self_check(), World, world_for(), test_every_environment_has_a_world()

### Community 49 - "PairSnapshot"
Cohesion: 0.12
Nodes (10): ExecutionConfig, JupiterExecutor, PaperExecutor, Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot (+2 more)

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "geo.py"
Cohesion: 0.21
Nodes (9): Chain, chain_for_osm(), find_stores(), haversine_miles(), overpass_query(), parse_overpass(), test_chain_for_osm(), test_haversine() (+1 more)

### Community 53 - "test_bot.py"
Cohesion: 0.26
Nodes (6): Config, make_bot(), Market, raw_pair(), test_buys_safe_token_skips_unsafe_and_takes_profit(), test_liquidity_pull_triggers_exit()

### Community 54 - "spring"
Cohesion: 0.28
Nodes (8): spring(), is_blinking(), draw_face(), figure(), _figure(), _figures(), _insert_closeup(), _is_femme()

### Community 55 - "Progress"
Cohesion: 0.40
Nodes (4): Benchmarks (this container), Cost levers in place, Next, Progress

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 391 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **20 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `DB`, `ContentStrategist`, `Script`, `TrendResearcher`, `integrations`, `Settings`, `pipeline.py`, `hex_rgb`, `audio.py`, `Orchestrator`, `time`, `Context`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.125 - nodes in this community are weakly interconnected._
- **Why does `DB` connect `DB` to `pipeline.py`, `Context`, `Orchestrator`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Renderer` (e.g. with `StoryDesigner` and `CharacterSpec`) actually correct?**
  _`Renderer` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14112903225806453 - nodes in this community are weakly interconnected._