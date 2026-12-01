# Graph Report - Claude-  (2026-12-01)

## Corpus Check
- 94 files · ~68,767 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1204 nodes · 3004 edges · 64 communities (41 shown, 23 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 234 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c0ccb7c9`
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
- .frame
- canvas.py
- time
- Deal
- main
- PairSnapshot
- compositor.py
- qa.py
- stories.py
- DB
- world3d.py
- .scan
- Http
- Deal
- TrendResearcher
- test
- DealFinder
- test_units_and_api.py
- characters.py
- report
- memebot/config.py
- World
- TikTok AI Studio
- media_url
- memebot — Solana memecoin scanner & trading bot
- api.py
- .structured
- Progress
- install.sh script
- tiktok-studio
- integrations

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 77 edges
2. `Orchestrator` - 41 edges
3. `Renderer` - 37 edges
4. `Deal` - 34 edges
5. `PairSnapshot` - 27 edges
6. `World` - 25 edges
7. `DB` - 25 edges
8. `Script` - 23 edges
9. `CharacterSpec` - 23 edges
10. `Portfolio` - 23 edges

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

## Communities (64 total, 23 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.17
Nodes (20): EntryConfig, ExitConfig, PairSnapshot, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap() (+12 more)

### Community 1 - "sources.py"
Cohesion: 0.13
Nodes (18): clean_text(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml(), _scan_feed() (+10 more)

### Community 2 - "Portfolio"
Cohesion: 0.26
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.15
Nodes (20): Config, load_config(), _load_file(), _matches_any(), rank_deals(), score_deal(), deal(), test_category_filter() (+12 more)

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

### Community 20 - "studio/models.py"
Cohesion: 0.14
Nodes (19): ArtDirector, Scriptwriter, match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short() (+11 more)

### Community 21 - "audio.py"
Cohesion: 0.06
Nodes (30): project_dir(), Animator, build_plan(), _srt(), VideoEditor, VoiceActor, ImageGen, estimate_word_times() (+22 more)

### Community 22 - "Orchestrator"
Cohesion: 0.15
Nodes (5): Orchestrator, test_job_retry_backoff_and_stale_recovery(), test_paused_worker_does_not_produce(), test_plan_fills_future_slots_once(), test_script_edit_revalidates_and_requeues()

### Community 23 - "bot.py"
Cohesion: 0.13
Nodes (14): Bot, _build(), cmd_run(), cmd_scan(), main(), Config, load_config(), DexScreener (+6 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.07
Nodes (8): create_app(), approve(), edit_script(), get_settings(), project_or_404(), put_settings(), reject(), rerun()

### Community 26 - ".frame"
Cohesion: 0.27
Nodes (3): encode_frames(), Renderer, TimedScene

### Community 27 - "canvas.py"
Cohesion: 0.11
Nodes (14): clamp(), _draw_lines(), draw_text_block(), ease_in_out(), ease_out_back(), ease_out_cubic(), fit_text(), font() (+6 more)

### Community 28 - "time"
Cohesion: 0.05
Nodes (32): Accounts, AnalyticsManager, NotConnected, PublishingManager, analytics(), analytics_manual(), creator_info(), disconnect() (+24 more)

### Community 29 - "Deal"
Cohesion: 0.12
Nodes (18): Chain, detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Location, _cents() (+10 more)

### Community 30 - "main"
Cohesion: 0.11
Nodes (11): main(), produce_script(), _load_dotenv(), Settings, fake_tiktok(), FakeTikTok, make_settings(), orch() (+3 more)

### Community 31 - "PairSnapshot"
Cohesion: 0.15
Nodes (7): ExecutionConfig, Executor, JupiterExecutor, PaperExecutor, Fill, Position, test_buy_signs_and_sends()

### Community 32 - "compositor.py"
Cohesion: 0.17
Nodes (8): spring(), draw_particles(), _rect(), _star(), build_layers(), Camera, _gradient(), view()

### Community 33 - "qa.py"
Cohesion: 0.22
Nodes (6): detect(), ffprobe(), loudness(), ModerationVerdict, QualityAssurance, test_full_offline_production()

### Community 34 - "stories.py"
Cohesion: 0.19
Nodes (11): _bts_collage(), _slot_label(), StoryDesigner, video(), char_preview(), edit_character(), CharacterSpec, sprite() (+3 more)

### Community 36 - "world3d.py"
Cohesion: 0.16
Nodes (8): mix(), Cam, camera_path(), clip_near(), fog(), self_check(), world_for(), test_every_environment_has_a_world()

### Community 38 - "Http"
Cohesion: 0.14
Nodes (11): chain_for_osm(), find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), Http, test_chain_for_osm() (+3 more)

### Community 39 - "Deal"
Cohesion: 0.19
Nodes (8): build(), export(), is_store_deal(), Deal, Sources, run(), SourceStatus, test_export_keeps_store_deals_only()

### Community 40 - "TrendResearcher"
Cohesion: 0.20
Nodes (4): Agent, classify_niche(), TrendResearcher, TrendItem

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "DealFinder"
Cohesion: 0.26
Nodes (4): DealFinder, Store, State, test_finder_end_to_end()

### Community 43 - "test_units_and_api.py"
Cohesion: 0.22
Nodes (9): ContentStrategist, hook_score(), hook_types(), novelty(), _terms(), test_learned_weights_change_scores(), test_research_and_strategy_offline(), test_api_settings_auth_and_flow() (+1 more)

### Community 44 - "characters.py"
Cohesion: 0.45
Nodes (9): hex_rgb(), shade(), _accessory(), _blob(), _dot_face(), _face(), _hair(), _mouth() (+1 more)

### Community 45 - "report"
Cohesion: 0.21
Nodes (5): costs(), project_cost(), report(), _decode(), test_cost_tracking_and_tts_cache()

### Community 46 - "memebot/config.py"
Cohesion: 0.20
Nodes (5): _merge(), SafetyConfig, evaluate_report(), SafetyVerdict, test_safety_verdicts()

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "media_url"
Cohesion: 0.29
Nodes (8): calendar(), media_url(), present(), project(), projects(), publications(), stories(), stories_for()

### Community 52 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 53 - "api.py"
Cohesion: 0.12
Nodes (3): Context, LLM, make_llm()

### Community 55 - "Progress"
Cohesion: 0.40
Nodes (4): Benchmarks (this container), Cost levers in place, Next, Progress

### Community 63 - "integrations"
Cohesion: 0.67
Nodes (4): integrations(), overview(), _has(), _has_espeak()

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 383 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **23 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `stories.py`, `TrendResearcher`, `test_units_and_api.py`, `report`, `media_url`, `studio/models.py`, `api.py`, `Orchestrator`, `time`, `main`, `integrations`?**
  _High betweenness centrality (0.093) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13118279569892474 - nodes in this community are weakly interconnected._
- **Why does `CharacterSpec` connect `stories.py` to `compositor.py`, `test_units_and_api.py`, `characters.py`, `studio/models.py`, `api.py`, `audio.py`, `create_app`, `.frame`, `canvas.py`?**
  _High betweenness centrality (0.029) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `Orchestrator` (e.g. with `Context` and `AnalyticsManager`) actually correct?**
  _`Orchestrator` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14838709677419354 - nodes in this community are weakly interconnected._