# Graph Report - Claude-  (2026-12-01)

## Corpus Check
- 94 files · ~65,499 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1192 nodes · 2972 edges · 63 communities (42 shown, 21 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 243 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0cbc9bbd`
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
- production.py
- Renderer
- TikTokClient
- Deal
- api.py
- PairSnapshot
- compositor.py
- tiktok_studio/tests/conftest.py
- Accounts
- DB
- world3d.py
- Bot
- Http
- test_sources_geo.py
- export.py
- test
- DealFinder
- time
- characters.py
- canvas.py
- media_url
- World
- memebot/cli.py
- TikTok AI Studio
- SecretBox
- memebot — Solana memecoin scanner & trading bot
- report
- .structured
- Progress
- install.sh script
- tiktok-studio

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 77 edges
2. `Orchestrator` - 41 edges
3. `Renderer` - 39 edges
4. `Deal` - 34 edges
5. `PairSnapshot` - 27 edges
6. `Script` - 26 edges
7. `DB` - 25 edges
8. `Position` - 23 edges
9. `Portfolio` - 23 edges
10. `Agent` - 23 edges

## Surprising Connections (you probably didn't know these)
- `Layout` --references--> `PaperExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Layout` --references--> `JupiterExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Architecture` --references--> `RenderPlan`  [INFERRED]
  tiktok_studio/README.md → tiktok_studio/studio/render/compositor.py
- `make_bot()` --calls--> `Bot`  [EXTRACTED]
  tests/test_bot.py → memebot/bot.py
- `make_bot()` --calls--> `DexScreener`  [EXTRACTED]
  tests/test_bot.py → memebot/dexscreener.py

## Import Cycles
- None detected.

## Communities (63 total, 21 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.18
Nodes (19): EntryConfig, ExitConfig, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap(), snap() (+11 more)

### Community 1 - "sources.py"
Cohesion: 0.13
Nodes (12): clean_text(), feed_name(), _id(), _parse_date(), parse_feed(), _repair_xml(), _scan_feed(), run() (+4 more)

### Community 2 - "Portfolio"
Cohesion: 0.18
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.13
Nodes (21): Config, load_config(), _load_file(), _matches_any(), rank_deals(), score_deal(), deal(), test_category_filter() (+13 more)

### Community 4 - "dealbot/web/app.js"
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

### Community 20 - "test_units_and_api.py"
Cohesion: 0.05
Nodes (35): Agent, ArtDirector, Scriptwriter, match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd() (+27 more)

### Community 21 - "audio.py"
Cohesion: 0.09
Nodes (23): estimate_word_times(), kokoro_engine(), syllables(), TTS, TTSResult, _words_from_chars(), _add(), _adsr() (+15 more)

### Community 22 - "Orchestrator"
Cohesion: 0.12
Nodes (12): Context, ContentStrategist, TrendResearcher, main(), Orchestrator, test_job_retry_backoff_and_stale_recovery(), test_learned_weights_change_scores(), test_paused_worker_does_not_produce() (+4 more)

### Community 23 - "bot.py"
Cohesion: 0.11
Nodes (11): Config, SafetyConfig, evaluate_report(), RugCheck, SafetyVerdict, make_bot(), Market, raw_pair() (+3 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.07
Nodes (9): create_app(), approve(), edit_character(), edit_script(), get_settings(), project_or_404(), put_settings(), reject() (+1 more)

### Community 26 - "production.py"
Cohesion: 0.13
Nodes (17): project_dir(), Animator, build_plan(), _srt(), VideoEditor, VoiceActor, _bts_collage(), _slot_label() (+9 more)

### Community 27 - "Renderer"
Cohesion: 0.16
Nodes (6): clamp(), ease_out_back(), ease_out_cubic(), font(), encode_frames(), Renderer

### Community 28 - "TikTokClient"
Cohesion: 0.11
Nodes (6): chunk_plan(), TikTokClient, TikTokError, total_chunks(), test_authorize_url_and_error_mapping(), test_chunk_plan_follows_tiktok_rules()

### Community 29 - "Deal"
Cohesion: 0.12
Nodes (20): Chain, chain_for_osm(), detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Deal (+12 more)

### Community 30 - "api.py"
Cohesion: 0.10
Nodes (4): NotConnected, expires_from(), LLM, make_llm()

### Community 31 - "PairSnapshot"
Cohesion: 0.16
Nodes (8): ExecutionConfig, Executor, JupiterExecutor, PaperExecutor, Fill, PairSnapshot, Position, test_buy_signs_and_sends()

### Community 32 - "compositor.py"
Cohesion: 0.15
Nodes (9): spring(), arm_angles(), draw_particles(), _rect(), _star(), build_layers(), Camera, _gradient() (+1 more)

### Community 33 - "tiktok_studio/tests/conftest.py"
Cohesion: 0.14
Nodes (7): _load_dotenv(), Settings, fake_tiktok(), FakeTikTok, make_settings(), orch(), produced()

### Community 34 - "Accounts"
Cohesion: 0.17
Nodes (11): Accounts, AnalyticsManager, analytics(), analytics_manual(), creator_info(), disconnect(), gen_concepts(), refresh_trends() (+3 more)

### Community 35 - "DB"
Cohesion: 0.18
Nodes (3): DB, _decode(), _encode()

### Community 36 - "world3d.py"
Cohesion: 0.15
Nodes (8): mix(), base_sprite(), Cam, camera_path(), clip_near(), fog(), self_check(), world_for()

### Community 37 - "Bot"
Cohesion: 0.16
Nodes (3): Bot, Candidate, DexScreener

### Community 38 - "Http"
Cohesion: 0.19
Nodes (5): Http, parse_reddit(), Sources, test_fetch_all_reports_status_and_dedupes(), test_parse_reddit()

### Community 39 - "test_sources_geo.py"
Cohesion: 0.20
Nodes (15): find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), Location, test_export_keeps_store_deals_only(), test_geocode_zip() (+7 more)

### Community 40 - "export.py"
Cohesion: 0.15
Nodes (4): build(), export(), is_store_deal(), fake_http()

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "DealFinder"
Cohesion: 0.22
Nodes (4): DealFinder, Store, State, test_finder_end_to_end()

### Community 43 - "time"
Cohesion: 0.35
Nodes (12): PublishingManager, connect(), _ready_project(), test_approve_without_tiktok_connection(), test_direct_post_end_to_end(), test_duplicate_upload_prevented(), test_inbox_upload_is_not_reported_as_published(), test_not_connected_is_reported() (+4 more)

### Community 44 - "characters.py"
Cohesion: 0.30
Nodes (12): hex_rgb(), shade(), _accessory(), _blob(), _dot_face(), _face(), _hair(), is_blinking() (+4 more)

### Community 45 - "canvas.py"
Cohesion: 0.19
Nodes (7): _draw_lines(), draw_text_block(), ease_in_out(), fit_text(), font_path(), rounded(), wrap()

### Community 46 - "media_url"
Cohesion: 0.20
Nodes (12): calendar(), integrations(), media_url(), overview(), present(), project(), projects(), publications() (+4 more)

### Community 48 - "memebot/cli.py"
Cohesion: 0.29
Nodes (6): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge()

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 52 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 53 - "report"
Cohesion: 0.43
Nodes (4): costs(), project_cost(), report(), test_cost_tracking_and_tts_cache()

### Community 55 - "Progress"
Cohesion: 0.40
Nodes (4): Benchmarks (this container), Cost levers in place, Next, Progress

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 383 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `tiktok_studio/tests/conftest.py`, `Accounts`, `media_url`, `test_units_and_api.py`, `report`, `Orchestrator`, `production.py`, `TikTokClient`, `api.py`?**
  _High betweenness centrality (0.066) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13227513227513227 - nodes in this community are weakly interconnected._
- **Why does `Renderer` connect `Renderer` to `compositor.py`, `production.py`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `Orchestrator` (e.g. with `Context` and `AnalyticsManager`) actually correct?**
  _`Orchestrator` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13446969696969696 - nodes in this community are weakly interconnected._