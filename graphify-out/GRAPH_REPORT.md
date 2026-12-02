# Graph Report - Claude-  (2026-12-02)

## Corpus Check
- 95 files · ~76,122 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1245 nodes · 3148 edges · 59 communities (40 shown, 19 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 232 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `52e69988`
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
- Bot
- studio/web/app.js
- create_app
- Renderer
- canvas.py
- time
- Deal
- main
- json
- compositor.py
- qa.py
- CharacterSpec
- DB
- test_units_and_api.py
- cinematic.py
- Http
- Script
- TrendResearcher
- test
- geo.py
- bot.py
- characters.py
- Agent
- test_bot.py
- World
- PairSnapshot
- TikTok AI Studio
- Progress
- install.sh script
- tiktok-studio

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 77 edges
2. `Renderer` - 38 edges
3. `Orchestrator` - 34 edges
4. `Deal` - 34 edges
5. `CharacterSpec` - 27 edges
6. `PairSnapshot` - 27 edges
7. `hex_rgb()` - 26 edges
8. `World` - 25 edges
9. `DB` - 25 edges
10. `Script` - 24 edges

## Surprising Connections (you probably didn't know these)
- `Layout` --references--> `PaperExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Architecture` --references--> `RenderPlan`  [INFERRED]
  tiktok_studio/README.md → tiktok_studio/studio/render/compositor.py
- `Layout` --references--> `JupiterExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `make_snap()` --calls--> `PairSnapshot`  [EXTRACTED]
  tests/conftest.py → memebot/models.py
- `make_bot()` --calls--> `Portfolio`  [EXTRACTED]
  tests/test_bot.py → memebot/portfolio.py

## Import Cycles
- None detected.

## Communities (59 total, 19 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.19
Nodes (18): EntryConfig, ExitConfig, entry_rejection(), exit_signal(), momentum_score(), make_snap(), snap(), pos() (+10 more)

### Community 1 - "sources.py"
Cohesion: 0.12
Nodes (18): clean_text(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml(), _scan_feed() (+10 more)

### Community 2 - "Portfolio"
Cohesion: 0.19
Nodes (11): cmd_status(), RiskConfig, ClosedTrade, Position, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss() (+3 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.12
Nodes (22): Config, load_config(), _load_file(), _matches_any(), rank_deals(), score_deal(), fake_http(), deal() (+14 more)

### Community 4 - "dealbot/web/app.js"
Cohesion: 0.06
Nodes (63): ago(), CAT, catFilter, directionsUrl(), esc(), fetchJson(), geocode(), init() (+55 more)

### Community 5 - "entry"
Cohesion: 0.04
Nodes (45): chain, entry, allowed_quote_symbols, max_age_minutes, max_liquidity_usd, max_market_cap_usd, max_price_change_m5_pct, min_age_minutes (+37 more)

### Community 6 - "dealbot/cli.py"
Cohesion: 0.16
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
Cohesion: 0.18
Nodes (13): match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short(), _title_for(), BrandKit (+5 more)

### Community 21 - "audio.py"
Cohesion: 0.06
Nodes (30): project_dir(), Animator, build_plan(), _srt(), VideoEditor, VoiceActor, ImageGen, estimate_word_times() (+22 more)

### Community 22 - "Orchestrator"
Cohesion: 0.14
Nodes (8): main(), Orchestrator, test_job_retry_backoff_and_stale_recovery(), test_paused_worker_does_not_produce(), test_plan_fills_future_slots_once(), test_script_edit_revalidates_and_requeues(), test_produce_from_claude_written_script(), test_produce_presets_and_named_voice()

### Community 23 - "Bot"
Cohesion: 0.14
Nodes (3): Bot, Candidate, DexScreener

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.06
Nodes (21): create_app(), approve(), calendar(), edit_character(), edit_script(), get_settings(), integrations(), media_url() (+13 more)

### Community 26 - "Renderer"
Cohesion: 0.16
Nodes (5): ease_out_back(), font(), captions(), encode_frames(), Renderer

### Community 27 - "canvas.py"
Cohesion: 0.18
Nodes (7): _draw_lines(), draw_text_block(), ease_in_out(), fit_text(), font_path(), rounded(), wrap()

### Community 28 - "time"
Cohesion: 0.05
Nodes (26): Accounts, AnalyticsManager, NotConnected, PublishingManager, analytics(), disconnect(), tiktok_callback(), chunk_plan() (+18 more)

### Community 29 - "Deal"
Cohesion: 0.12
Nodes (20): Chain, detect_chains(), build(), is_store_deal(), categorize(), enrich(), find_prices(), mentions_location() (+12 more)

### Community 30 - "main"
Cohesion: 0.10
Nodes (15): add_account(), analytics_manual(), creator_info(), gen_concepts(), identity(), refresh_trends(), tiktok_connect(), _load_dotenv() (+7 more)

### Community 31 - "json"
Cohesion: 0.21
Nodes (4): DealFinder, Store, State, test_finder_end_to_end()

### Community 32 - "compositor.py"
Cohesion: 0.15
Nodes (7): draw_particles(), _rect(), _star(), build_layers(), Camera, _gradient(), view()

### Community 33 - "qa.py"
Cohesion: 0.21
Nodes (7): detect(), ffprobe(), loudness(), ModerationVerdict, QualityAssurance, QAReport, test_full_offline_production()

### Community 34 - "CharacterSpec"
Cohesion: 0.21
Nodes (12): _bts_collage(), _slot_label(), StoryDesigner, video(), char_preview(), CharacterSpec, sprite(), RenderPlan (+4 more)

### Community 35 - "DB"
Cohesion: 0.09
Nodes (10): costs(), project_cost(), report(), DB, _decode(), _encode(), LLM, LLMError (+2 more)

### Community 36 - "test_units_and_api.py"
Cohesion: 0.22
Nodes (9): ContentStrategist, hook_score(), hook_types(), novelty(), _terms(), test_learned_weights_change_scores(), test_research_and_strategy_offline(), test_api_settings_auth_and_flow() (+1 more)

### Community 37 - "cinematic.py"
Cohesion: 0.12
Nodes (34): clamp(), ease_out_cubic(), spring(), is_blinking(), _ambient(), _camera(), clock(), _clock_face() (+26 more)

### Community 38 - "Http"
Cohesion: 0.14
Nodes (7): export(), Http, Sources, run(), SourceStatus, test_export_keeps_store_deals_only(), test_fetch_all_reports_status_and_dedupes()

### Community 39 - "Script"
Cohesion: 0.38
Nodes (4): ArtDirector, Scriptwriter, produce_script(), Script

### Community 40 - "TrendResearcher"
Cohesion: 0.36
Nodes (3): classify_niche(), TrendResearcher, TrendItem

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "geo.py"
Cohesion: 0.24
Nodes (10): chain_for_osm(), find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), Location, test_chain_for_osm() (+2 more)

### Community 43 - "bot.py"
Cohesion: 0.12
Nodes (7): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge(), ExitSignal

### Community 44 - "characters.py"
Cohesion: 0.35
Nodes (11): hex_rgb(), shade(), _accessory(), arm_angles(), _blob(), _dot_face(), _face(), _hair() (+3 more)

### Community 46 - "test_bot.py"
Cohesion: 0.15
Nodes (11): Config, SafetyConfig, evaluate_report(), RugCheck, SafetyVerdict, make_bot(), Market, raw_pair() (+3 more)

### Community 47 - "World"
Cohesion: 0.10
Nodes (9): mix(), Cam, camera_path(), clip_near(), fog(), self_check(), World, world_for() (+1 more)

### Community 49 - "PairSnapshot"
Cohesion: 0.12
Nodes (13): ExecutionConfig, Executor, JupiterExecutor, PaperExecutor, Fill, PairSnapshot, Going live (only after paper results convince you), How it works (+5 more)

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 55 - "Progress"
Cohesion: 0.40
Nodes (4): Benchmarks (this container), Cost levers in place, Next, Progress

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 390 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `CharacterSpec`, `DB`, `test_units_and_api.py`, `Script`, `TrendResearcher`, `Agent`, `Orchestrator`, `time`, `main`?**
  _High betweenness centrality (0.081) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11586452762923351 - nodes in this community are weakly interconnected._
- **Why does `Renderer` connect `Renderer` to `compositor.py`, `CharacterSpec`, `test_units_and_api.py`, `audio.py`?**
  _High betweenness centrality (0.029) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Renderer` (e.g. with `StoryDesigner` and `CharacterSpec`) actually correct?**
  _`Renderer` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11904761904761904 - nodes in this community are weakly interconnected._