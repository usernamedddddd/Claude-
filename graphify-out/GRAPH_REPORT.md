# Graph Report - Claude-  (2026-12-03)

## Corpus Check
- 100 files · ~84,793 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1337 nodes · 3425 edges · 70 communities (46 shown, 24 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 260 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3f867d87`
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
- TikTokClient
- Deal
- Accounts
- json
- export.py
- time
- compositor.py
- DB
- CharacterSpec
- canvas.py
- Http
- Script
- field_validator
- test
- api.py
- memebot/cli.py
- Context
- pipeline.py
- hex_rgb
- World
- Position
- TikTok AI Studio
- sets.py
- TrendResearcher
- Review Focus
- Progress
- install.sh script
- tiktok-studio
- time
- publishing.py
- bot.py
- Story bible + cinematic direction (design, approved 2026-12-03)
- memebot — Solana memecoin scanner & trading bot
- AnalyticsManager

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 77 edges
2. `Renderer` - 42 edges
3. `Orchestrator` - 39 edges
4. `CharacterSpec` - 38 edges
5. `Script` - 38 edges
6. `Deal` - 34 edges
7. `hex_rgb()` - 28 edges
8. `PairSnapshot` - 27 edges
9. `DB` - 25 edges
10. `World` - 25 edges

## Surprising Connections (you probably didn't know these)
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `test_captions_inside_safe_area()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/tests/test_story_bible.py
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `_figure()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/studio/render/cinematic.py
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `_figures()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/studio/render/cinematic.py
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `captions()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/studio/render/cinematic.py
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `test_every_set_kind_shot_and_transition_renders()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/tests/test_story_bible.py

## Import Cycles
- None detected.

## Communities (70 total, 24 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.17
Nodes (20): EntryConfig, ExitConfig, PairSnapshot, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap() (+12 more)

### Community 1 - "sources.py"
Cohesion: 0.11
Nodes (21): clean_text(), _matches_any(), haversine_miles(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit() (+13 more)

### Community 2 - "Portfolio"
Cohesion: 0.29
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.12
Nodes (21): Config, load_config(), _load_file(), rank_deals(), score_deal(), fake_http(), deal(), test_category_filter() (+13 more)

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

### Community 20 - "studio/models.py"
Cohesion: 0.21
Nodes (11): niche_bank(), offline_concepts(), offline_script(), _rnd(), _short(), _title_for(), BrandKit, Concept (+3 more)

### Community 21 - "audio.py"
Cohesion: 0.06
Nodes (31): VoiceActor, detect(), ffprobe(), flicker_jumps(), loudness(), ModerationVerdict, QualityAssurance, estimate_word_times() (+23 more)

### Community 22 - "Orchestrator"
Cohesion: 0.11
Nodes (10): main(), Orchestrator, fake_tiktok(), FakeTikTok, orch(), produced(), test_job_retry_backoff_and_stale_recovery(), test_paused_worker_does_not_produce() (+2 more)

### Community 23 - "cinematic.py"
Cohesion: 0.15
Nodes (23): mouth_level(), _ambient(), _camera(), clock(), _clock_face(), _dashboard(), _fit(), frame() (+15 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.05
Nodes (29): create_app(), add_account(), analytics_manual(), approve(), calendar(), creator_info(), edit_character(), edit_script() (+21 more)

### Community 26 - "Renderer"
Cohesion: 0.15
Nodes (6): ease_out_back(), font(), captions(), encode_frames(), Renderer, test_flicker_detector()

### Community 27 - "Position"
Cohesion: 0.11
Nodes (10): Bot, Candidate, Config, DexScreener, RugCheck, make_bot(), Market, raw_pair() (+2 more)

### Community 29 - "Deal"
Cohesion: 0.12
Nodes (19): Chain, chain_for_osm(), detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), _cents() (+11 more)

### Community 30 - "Accounts"
Cohesion: 0.24
Nodes (6): Accounts, PublishingManager, disconnect(), tiktok_callback(), expires_from(), test_inbox_upload_is_not_reported_as_published()

### Community 31 - "json"
Cohesion: 0.16
Nodes (10): DealFinder, find_stores(), geocode(), overpass_query(), parse_overpass(), Location, Store, State (+2 more)

### Community 32 - "export.py"
Cohesion: 0.21
Nodes (4): build(), export(), is_store_deal(), test_export_keeps_store_deals_only()

### Community 33 - "time"
Cohesion: 0.18
Nodes (11): ContentStrategist, hook_score(), hook_types(), novelty(), _terms(), gen_concepts(), test_full_offline_production(), test_learned_weights_change_scores() (+3 more)

### Community 34 - "compositor.py"
Cohesion: 0.15
Nodes (9): mix(), draw_particles(), _rect(), _star(), build_layers(), Camera, _gradient(), view() (+1 more)

### Community 35 - "DB"
Cohesion: 0.09
Nodes (10): costs(), project_cost(), report(), DB, _decode(), _encode(), LLM, LLMError (+2 more)

### Community 36 - "CharacterSpec"
Cohesion: 0.22
Nodes (20): Task 1: Story bible models, bible_problems(), CharacterSpec, Scene, Script, SetSpec, make_settings(), _bible_renderer() (+12 more)

### Community 37 - "canvas.py"
Cohesion: 0.13
Nodes (14): clamp(), _draw_lines(), draw_text_block(), ease_in_out(), ease_out_cubic(), fit_text(), font_path(), rounded() (+6 more)

### Community 38 - "Http"
Cohesion: 0.17
Nodes (6): Http, Deal, Sources, run(), SourceStatus, test_fetch_all_reports_status_and_dedupes()

### Community 39 - "Script"
Cohesion: 0.14
Nodes (12): Task 4: Per-story cast + SFX + pacing prompt, ArtDirector, cast_spec(), repair_bible(), Scriptwriter, match_topic(), produce_script(), test_new_sfx_kinds_are_audible() (+4 more)

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 43 - "memebot/cli.py"
Cohesion: 0.29
Nodes (6): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge()

### Community 44 - "Context"
Cohesion: 0.17
Nodes (4): Context, _load_dotenv(), Settings, test_produce_presets_and_named_voice()

### Community 45 - "pipeline.py"
Cohesion: 0.10
Nodes (16): project_dir(), Animator, build_plan(), _srt(), VideoEditor, _bts_collage(), _slot_label(), StoryDesigner (+8 more)

### Community 46 - "hex_rgb"
Cohesion: 0.16
Nodes (18): char_preview(), hex_rgb(), shade(), _accessory(), _blob(), _dot_face(), _face(), _hair() (+10 more)

### Community 47 - "World"
Cohesion: 0.11
Nodes (7): Cam, camera_path(), clip_near(), self_check(), World, world_for(), test_every_environment_has_a_world()

### Community 48 - "Position"
Cohesion: 0.14
Nodes (8): ExecutionConfig, Executor, JupiterExecutor, PaperExecutor, Fill, Position, Layout, test_buy_signs_and_sends()

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "sets.py"
Cohesion: 0.13
Nodes (15): Task 2: Sets, props, shots, lighting, transitions, captions, blurred_set(), _glow(), _grad(), _set_base(), set_image(), draw_prop(), draw_set() (+7 more)

### Community 52 - "TrendResearcher"
Cohesion: 0.36
Nodes (3): classify_niche(), TrendResearcher, TrendItem

### Community 54 - "Review Focus"
Cohesion: 0.29
Nodes (6): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 3: Character sheet, Task 5: QA, Task 6: Ops

### Community 55 - "Progress"
Cohesion: 0.40
Nodes (4): Benchmarks (this container), Cost levers in place, Next, Progress

### Community 64 - "time"
Cohesion: 0.24
Nodes (13): NotConnected, connect(), _ready_project(), test_approve_without_tiktok_connection(), test_authorize_url_and_error_mapping(), test_chunk_plan_follows_tiktok_rules(), test_direct_post_end_to_end(), test_duplicate_upload_prevented() (+5 more)

### Community 66 - "bot.py"
Cohesion: 0.16
Nodes (4): SafetyConfig, evaluate_report(), SafetyVerdict, test_safety_verdicts()

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 68 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.33
Nodes (5): Going live (only after paper results convince you), How it works, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 69 - "AnalyticsManager"
Cohesion: 0.28
Nodes (3): Agent, AnalyticsManager, analytics()

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 421 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **24 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `time`, `time`, `DB`, `CharacterSpec`, `AnalyticsManager`, `Script`, `api.py`, `Context`, `hex_rgb`, `TrendResearcher`, `Orchestrator`, `Accounts`?**
  _High betweenness centrality (0.072) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10952380952380952 - nodes in this community are weakly interconnected._
- **Why does `Orchestrator` connect `Orchestrator` to `time`, `time`, `CharacterSpec`, `Script`, `api.py`, `Context`, `create_app`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `Renderer` (e.g. with `Animator` and `VideoEditor`) actually correct?**
  _`Renderer` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.125 - nodes in this community are weakly interconnected._