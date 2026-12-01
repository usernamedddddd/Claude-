# Graph Report - Claude-  (2026-12-01)

## Corpus Check
- 95 files · ~73,072 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1243 nodes · 3146 edges · 66 communities (44 shown, 22 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 239 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `4c85132c`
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
- bot.py
- studio/web/app.js
- create_app
- Renderer
- canvas.py
- time
- Deal
- main
- PairSnapshot
- compositor.py
- research.py
- pipeline.py
- DB
- world3d.py
- cinematic.py
- Http
- Deal
- TrendResearcher
- test
- geo.py
- memebot/cli.py
- characters.py
- Agent
- memebot/config.py
- World
- JupiterExecutor
- TikTok AI Studio
- media_url
- memebot — Solana memecoin scanner & trading bot
- api.py
- AnalyticsManager
- Progress
- install.sh script
- tiktok-studio
- integrations
- ctx
- project_or_404

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 77 edges
2. `Orchestrator` - 41 edges
3. `Renderer` - 38 edges
4. `Deal` - 34 edges
5. `CharacterSpec` - 27 edges
6. `PairSnapshot` - 27 edges
7. `hex_rgb()` - 26 edges
8. `DB` - 25 edges
9. `World` - 25 edges
10. `Script` - 24 edges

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

## Communities (66 total, 22 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.17
Nodes (20): EntryConfig, ExitConfig, PairSnapshot, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap() (+12 more)

### Community 1 - "sources.py"
Cohesion: 0.11
Nodes (20): clean_text(), Deal, feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml() (+12 more)

### Community 2 - "Portfolio"
Cohesion: 0.25
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.11
Nodes (20): Config, load_config(), _load_file(), DealFinder, _matches_any(), rank_deals(), score_deal(), Store (+12 more)

### Community 4 - "dealbot/web/app.js"
Cohesion: 0.06
Nodes (63): ago(), CAT, catFilter, directionsUrl(), esc(), fetchJson(), geocode(), init() (+55 more)

### Community 5 - "entry"
Cohesion: 0.04
Nodes (45): chain, entry, allowed_quote_symbols, max_age_minutes, max_liquidity_usd, max_market_cap_usd, max_price_change_m5_pct, min_age_minutes (+37 more)

### Community 6 - "dealbot/cli.py"
Cohesion: 0.18
Nodes (17): display(), cmd_deals(), cmd_decode(), cmd_stores(), cmd_test_alert(), cmd_tips(), cmd_watch(), _finder() (+9 more)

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
Cohesion: 0.14
Nodes (18): ArtDirector, Scriptwriter, match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short() (+10 more)

### Community 21 - "audio.py"
Cohesion: 0.09
Nodes (23): estimate_word_times(), kokoro_engine(), syllables(), TTS, TTSResult, _words_from_chars(), _add(), _adsr() (+15 more)

### Community 22 - "Orchestrator"
Cohesion: 0.14
Nodes (8): main(), Orchestrator, test_job_retry_backoff_and_stale_recovery(), test_paused_worker_does_not_produce(), test_plan_fills_future_slots_once(), test_script_edit_revalidates_and_requeues(), test_produce_from_claude_written_script(), test_produce_presets_and_named_voice()

### Community 23 - "bot.py"
Cohesion: 0.11
Nodes (10): Bot, Candidate, Config, DexScreener, RugCheck, make_bot(), Market, raw_pair() (+2 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.07
Nodes (5): create_app(), edit_character(), get_settings(), put_settings(), test_api_settings_auth_and_flow()

### Community 26 - "Renderer"
Cohesion: 0.14
Nodes (9): video(), ease_out_back(), font(), captions(), self_check(), encode_frames(), Renderer, TimedScene (+1 more)

### Community 27 - "canvas.py"
Cohesion: 0.16
Nodes (11): clamp(), _draw_lines(), draw_text_block(), ease_in_out(), ease_out_cubic(), fit_text(), font_path(), rounded() (+3 more)

### Community 28 - "time"
Cohesion: 0.06
Nodes (23): Accounts, PublishingManager, disconnect(), tiktok_callback(), chunk_plan(), expires_from(), TikTokClient, TikTokError (+15 more)

### Community 29 - "Deal"
Cohesion: 0.16
Nodes (17): detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Location, _cents(), decode_price() (+9 more)

### Community 30 - "main"
Cohesion: 0.13
Nodes (7): _load_dotenv(), Settings, fake_tiktok(), FakeTikTok, make_settings(), orch(), produced()

### Community 31 - "PairSnapshot"
Cohesion: 0.20
Nodes (5): ExecutionConfig, Executor, PaperExecutor, Fill, Position

### Community 32 - "compositor.py"
Cohesion: 0.17
Nodes (8): spring(), draw_particles(), _rect(), _star(), build_layers(), Camera, _gradient(), view()

### Community 33 - "research.py"
Cohesion: 0.13
Nodes (14): detect(), ffprobe(), loudness(), ModerationVerdict, QualityAssurance, ContentStrategist, hook_score(), hook_types() (+6 more)

### Community 34 - "pipeline.py"
Cohesion: 0.12
Nodes (12): project_dir(), Animator, build_plan(), _srt(), VideoEditor, VoiceActor, _bts_collage(), _slot_label() (+4 more)

### Community 35 - "DB"
Cohesion: 0.09
Nodes (10): costs(), project_cost(), report(), DB, _decode(), _encode(), LLM, LLMError (+2 more)

### Community 36 - "world3d.py"
Cohesion: 0.14
Nodes (9): mix(), base_sprite(), Cam, camera_path(), clip_near(), fog(), self_check(), world_for() (+1 more)

### Community 37 - "cinematic.py"
Cohesion: 0.14
Nodes (28): arm_angles(), is_blinking(), _camera(), clock(), _clock_face(), draw_face(), figure(), _figure() (+20 more)

### Community 38 - "Http"
Cohesion: 0.16
Nodes (4): geocode(), Http, HttpError, test_geocode_zip()

### Community 39 - "Deal"
Cohesion: 0.24
Nodes (7): cmd_export(), build(), export(), is_store_deal(), run(), SourceStatus, test_export_keeps_store_deals_only()

### Community 40 - "TrendResearcher"
Cohesion: 0.36
Nodes (3): classify_niche(), TrendResearcher, TrendItem

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "geo.py"
Cohesion: 0.21
Nodes (9): Chain, chain_for_osm(), find_stores(), haversine_miles(), overpass_query(), parse_overpass(), test_chain_for_osm(), test_haversine() (+1 more)

### Community 43 - "memebot/cli.py"
Cohesion: 0.22
Nodes (6): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge()

### Community 44 - "characters.py"
Cohesion: 0.23
Nodes (13): char_preview(), hex_rgb(), shade(), _accessory(), _blob(), _dot_face(), _face(), _hair() (+5 more)

### Community 46 - "memebot/config.py"
Cohesion: 0.33
Nodes (4): SafetyConfig, evaluate_report(), SafetyVerdict, test_safety_verdicts()

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "media_url"
Cohesion: 0.29
Nodes (8): calendar(), media_url(), present(), project(), projects(), publications(), stories(), stories_for()

### Community 52 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 54 - "AnalyticsManager"
Cohesion: 0.43
Nodes (3): AnalyticsManager, analytics(), analytics_manual()

### Community 55 - "Progress"
Cohesion: 0.40
Nodes (4): Benchmarks (this container), Cost levers in place, Next, Progress

### Community 63 - "integrations"
Cohesion: 0.67
Nodes (4): integrations(), overview(), _has(), _has_espeak()

### Community 64 - "ctx"
Cohesion: 0.29
Nodes (7): add_account(), creator_info(), gen_concepts(), identity(), refresh_trends(), tiktok_connect(), ctx()

### Community 65 - "project_or_404"
Cohesion: 0.40
Nodes (5): approve(), edit_script(), project_or_404(), reject(), rerun()

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 389 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **22 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `ctx`, `research.py`, `project_or_404`, `DB`, `pipeline.py`, `TrendResearcher`, `characters.py`, `Agent`, `media_url`, `studio/models.py`, `api.py`, `Orchestrator`, `AnalyticsManager`, `audio.py`, `time`, `main`, `integrations`?**
  _High betweenness centrality (0.077) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1076923076923077 - nodes in this community are weakly interconnected._
- **Why does `Orchestrator` connect `Orchestrator` to `research.py`, `pipeline.py`, `TrendResearcher`, `Agent`, `studio/models.py`, `api.py`, `AnalyticsManager`, `audio.py`, `create_app`, `time`, `main`?**
  _High betweenness centrality (0.032) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `Orchestrator` (e.g. with `Context` and `AnalyticsManager`) actually correct?**
  _`Orchestrator` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10917874396135266 - nodes in this community are weakly interconnected._