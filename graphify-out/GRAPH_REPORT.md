# Graph Report - Claude-  (2026-12-01)

## Corpus Check
- 94 files · ~67,280 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1193 nodes · 2961 edges · 59 communities (39 shown, 20 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 230 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `5c31e717`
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
- test_units_and_api.py
- audio.py
- Orchestrator
- bot.py
- studio/web/app.js
- create_app
- .frame
- Renderer
- time
- Deal
- Context
- PairSnapshot
- compositor.py
- json
- .handler
- DB
- world3d.py
- Position
- Http
- test_sources_geo.py
- TrendResearcher
- test
- DealFinder
- ContentStrategist
- characters.py
- canvas.py
- Settings
- World
- TikTok AI Studio
- memebot — Solana memecoin scanner & trading bot
- api.py
- Progress
- install.sh script
- tiktok-studio

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 77 edges
2. `Orchestrator` - 41 edges
3. `Renderer` - 37 edges
4. `Deal` - 34 edges
5. `PairSnapshot` - 27 edges
6. `DB` - 25 edges
7. `Portfolio` - 23 edges
8. `Agent` - 23 edges
9. `Position` - 23 edges
10. `CharacterSpec` - 22 edges

## Surprising Connections (you probably didn't know these)
- `Layout` --references--> `JupiterExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Layout` --references--> `PaperExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Architecture` --references--> `RenderPlan`  [INFERRED]
  tiktok_studio/README.md → tiktok_studio/studio/render/compositor.py
- `make_bot()` --calls--> `Portfolio`  [EXTRACTED]
  tests/test_bot.py → memebot/portfolio.py
- `test_buys_safe_token_skips_unsafe_and_takes_profit()` --calls--> `Portfolio`  [EXTRACTED]
  tests/test_bot.py → memebot/portfolio.py

## Import Cycles
- None detected.

## Communities (59 total, 20 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.19
Nodes (19): EntryConfig, ExitConfig, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap(), snap() (+11 more)

### Community 1 - "sources.py"
Cohesion: 0.13
Nodes (14): clean_text(), _id(), _parse_date(), parse_feed(), _repair_xml(), _scan_feed(), _tag(), title_key() (+6 more)

### Community 2 - "Portfolio"
Cohesion: 0.24
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.12
Nodes (21): Config, load_config(), _load_file(), _matches_any(), rank_deals(), score_deal(), fake_http(), deal() (+13 more)

### Community 4 - "dealbot/web/app.js"
Cohesion: 0.06
Nodes (63): ago(), CAT, catFilter, directionsUrl(), esc(), fetchJson(), geocode(), init() (+55 more)

### Community 5 - "entry"
Cohesion: 0.04
Nodes (45): chain, entry, allowed_quote_symbols, max_age_minutes, max_liquidity_usd, max_market_cap_usd, max_price_change_m5_pct, min_age_minutes (+37 more)

### Community 6 - "dealbot/cli.py"
Cohesion: 0.15
Nodes (15): display(), cmd_deals(), cmd_decode(), cmd_export(), cmd_stores(), cmd_test_alert(), cmd_tips(), cmd_watch() (+7 more)

### Community 7 - "env"
Cohesion: 0.05
Nodes (39): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, DEALBOT_ALERT_MIN_SCORE (+31 more)

### Community 8 - "steps"
Cohesion: 0.06
Nodes (35): concurrency, cancel-in-progress, group, environment, if, needs, runs-on, steps (+27 more)

### Community 9 - "dealbot: find penny items and clearance deals near you"
Cohesion: 0.20
Nodes (9): Alerts on your phone, dealbot: find penny items and clearance deals near you, Hourly alerts on your phone, with no computer running, How it works, Layout, On your phone (iPhone or Android), Price-tag cheat sheet (`dealbot decode`), Quick start (computer) (+1 more)

### Community 20 - "test_units_and_api.py"
Cohesion: 0.05
Nodes (41): Agent, project_dir(), Scriptwriter, match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd() (+33 more)

### Community 21 - "audio.py"
Cohesion: 0.09
Nodes (23): estimate_word_times(), kokoro_engine(), syllables(), TTS, TTSResult, _words_from_chars(), _add(), _adsr() (+15 more)

### Community 22 - "Orchestrator"
Cohesion: 0.13
Nodes (9): main(), Orchestrator, produced(), test_job_retry_backoff_and_stale_recovery(), test_paused_worker_does_not_produce(), test_plan_fills_future_slots_once(), test_script_edit_revalidates_and_requeues(), test_produce_from_claude_written_script() (+1 more)

### Community 23 - "bot.py"
Cohesion: 0.10
Nodes (18): Bot, _build(), cmd_run(), cmd_scan(), main(), Config, load_config(), _merge() (+10 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.06
Nodes (18): create_app(), approve(), calendar(), edit_character(), edit_script(), get_settings(), media_url(), present() (+10 more)

### Community 27 - "Renderer"
Cohesion: 0.25
Nodes (4): ease_out_back(), font(), spring(), Renderer

### Community 28 - "time"
Cohesion: 0.06
Nodes (26): Accounts, AnalyticsManager, NotConnected, PublishingManager, analytics(), disconnect(), tiktok_callback(), chunk_plan() (+18 more)

### Community 29 - "Deal"
Cohesion: 0.11
Nodes (22): Chain, chain_for_osm(), detect_chains(), build(), is_store_deal(), categorize(), enrich(), find_prices() (+14 more)

### Community 30 - "Context"
Cohesion: 0.12
Nodes (10): Context, analytics_manual(), creator_info(), gen_concepts(), refresh_trends(), tiktok_connect(), ctx(), fake_tiktok() (+2 more)

### Community 31 - "PairSnapshot"
Cohesion: 0.11
Nodes (6): ExecutionConfig, JupiterExecutor, PaperExecutor, Fill, PairSnapshot, test_buy_signs_and_sends()

### Community 32 - "compositor.py"
Cohesion: 0.16
Nodes (8): arm_angles(), draw_particles(), _rect(), _star(), build_layers(), Camera, _gradient(), view()

### Community 33 - "json"
Cohesion: 0.24
Nodes (4): ArtDirector, add_account(), identity(), produce_script()

### Community 35 - "DB"
Cohesion: 0.10
Nodes (6): DB, _decode(), _encode(), LLM, LLMError, make_llm()

### Community 36 - "world3d.py"
Cohesion: 0.16
Nodes (7): mix(), base_sprite(), Cam, camera_path(), clip_near(), fog(), self_check()

### Community 37 - "Position"
Cohesion: 0.09
Nodes (3): Candidate, Executor, Position

### Community 38 - "Http"
Cohesion: 0.15
Nodes (6): Http, feed_name(), Sources, run(), SourceStatus, test_fetch_all_reports_status_and_dedupes()

### Community 39 - "test_sources_geo.py"
Cohesion: 0.21
Nodes (13): export(), find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), Location, parse_reddit() (+5 more)

### Community 40 - "TrendResearcher"
Cohesion: 0.36
Nodes (3): classify_niche(), TrendResearcher, TrendItem

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "DealFinder"
Cohesion: 0.23
Nodes (4): DealFinder, Store, State, test_finder_end_to_end()

### Community 43 - "ContentStrategist"
Cohesion: 0.36
Nodes (4): ContentStrategist, test_full_offline_production(), test_learned_weights_change_scores(), test_research_and_strategy_offline()

### Community 44 - "characters.py"
Cohesion: 0.23
Nodes (14): char_preview(), hex_rgb(), shade(), _accessory(), _blob(), _dot_face(), _face(), _hair() (+6 more)

### Community 45 - "canvas.py"
Cohesion: 0.17
Nodes (9): clamp(), _draw_lines(), draw_text_block(), ease_in_out(), ease_out_cubic(), fit_text(), font_path(), rounded() (+1 more)

### Community 46 - "Settings"
Cohesion: 0.33
Nodes (3): _load_dotenv(), Settings, make_settings()

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 52 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 53 - "api.py"
Cohesion: 0.18
Nodes (8): costs(), integrations(), overview(), _has(), _has_espeak(), project_cost(), report(), test_cost_tracking_and_tts_cache()

### Community 55 - "Progress"
Cohesion: 0.40
Nodes (4): Benchmarks (this container), Cost levers in place, Next, Progress

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 384 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **20 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `json`, `TrendResearcher`, `ContentStrategist`, `characters.py`, `Settings`, `test_units_and_api.py`, `api.py`, `Orchestrator`, `audio.py`, `time`, `Context`?**
  _High betweenness centrality (0.053) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12923076923076923 - nodes in this community are weakly interconnected._
- **Why does `Renderer` connect `Renderer` to `compositor.py`, `.frame`, `test_units_and_api.py`, `characters.py`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `Orchestrator` (e.g. with `Context` and `AnalyticsManager`) actually correct?**
  _`Orchestrator` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12436974789915967 - nodes in this community are weakly interconnected._