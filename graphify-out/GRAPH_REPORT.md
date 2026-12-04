# Graph Report - Claude-  (2026-12-04)

## Corpus Check
- 100 files · ~85,208 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1342 nodes · 3430 edges · 69 communities (44 shown, 25 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 256 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d567b7a4`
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
- numpy
- Orchestrator
- cinematic.py
- studio/web/app.js
- create_app
- Renderer
- Position
- TikTokClient
- Deal
- Accounts
- world3d.py
- export.py
- test_units_and_api.py
- compositor.py
- DB
- CharacterSpec
- canvas.py
- Http
- Script
- field_validator
- test
- api.py
- .frame
- pipeline.py
- sheet.py
- hex_rgb
- World
- bot.py
- JupiterExecutor
- TikTok AI Studio
- geo.py
- TrendResearcher
- studio/cli.py
- Progress
- install.sh script
- tiktok-studio
- test_bot.py
- time
- publishing.py
- memebot/cli.py
- Story bible + cinematic direction (design, approved 2026-12-03)
- AnalyticsManager

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 77 edges
2. `Renderer` - 40 edges
3. `Orchestrator` - 39 edges
4. `CharacterSpec` - 38 edges
5. `Script` - 36 edges
6. `Deal` - 34 edges
7. `hex_rgb()` - 28 edges
8. `PairSnapshot` - 27 edges
9. `DB` - 25 edges
10. `World` - 25 edges

## Surprising Connections (you probably didn't know these)
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `_figures()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/studio/render/cinematic.py
- `Story Bible + Cinematic Direction Implementation Plan` --references--> `Script`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/studio/models.py
- `Layout` --references--> `PaperExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Task 4: Per-story cast + SFX + pacing prompt` --references--> `mix_track()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/studio/render/audio.py
- `Task 4: Per-story cast + SFX + pacing prompt` --references--> `sfx()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/studio/render/audio.py

## Import Cycles
- None detected.

## Communities (69 total, 25 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.26
Nodes (16): EntryConfig, ExitConfig, exit_signal(), make_snap(), snap(), pos(), test_entry_filters_reject(), test_good_pair_passes() (+8 more)

### Community 1 - "sources.py"
Cohesion: 0.14
Nodes (17): clean_text(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml(), _scan_feed() (+9 more)

### Community 2 - "Portfolio"
Cohesion: 0.19
Nodes (11): cmd_status(), RiskConfig, ClosedTrade, Position, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss() (+3 more)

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
Cohesion: 0.14
Nodes (19): display(), cmd_deals(), cmd_decode(), cmd_stores(), cmd_test_alert(), cmd_tips(), cmd_watch(), _finder() (+11 more)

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
Nodes (12): match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short(), _title_for(), BrandKit (+4 more)

### Community 21 - "numpy"
Cohesion: 0.06
Nodes (31): _srt(), detect(), ffprobe(), flicker_jumps(), loudness(), ModerationVerdict, QualityAssurance, estimate_word_times() (+23 more)

### Community 22 - "Orchestrator"
Cohesion: 0.11
Nodes (12): main(), Orchestrator, fake_tiktok(), FakeTikTok, orch(), produced(), test_job_retry_backoff_and_stale_recovery(), test_paused_worker_does_not_produce() (+4 more)

### Community 23 - "cinematic.py"
Cohesion: 0.06
Nodes (50): Task 2: Sets, props, shots, lighting, transitions, captions, _ambient(), blurred_set(), _camera(), captions(), clock(), _clock_face(), _count_up() (+42 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.05
Nodes (30): create_app(), add_account(), analytics_manual(), approve(), calendar(), creator_info(), edit_character(), edit_script() (+22 more)

### Community 26 - "Renderer"
Cohesion: 0.21
Nodes (7): ease_out_back(), font(), spring(), arm_angles(), is_blinking(), _figures(), Renderer

### Community 28 - "TikTokClient"
Cohesion: 0.14
Nodes (4): chunk_plan(), TikTokClient, total_chunks(), test_chunk_plan_follows_tiktok_rules()

### Community 29 - "Deal"
Cohesion: 0.16
Nodes (17): detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Location, _cents(), decode_price() (+9 more)

### Community 30 - "Accounts"
Cohesion: 0.44
Nodes (3): Accounts, disconnect(), tiktok_callback()

### Community 31 - "world3d.py"
Cohesion: 0.16
Nodes (9): mix(), base_sprite(), Cam, camera_path(), clip_near(), fog(), self_check(), world_for() (+1 more)

### Community 32 - "export.py"
Cohesion: 0.24
Nodes (7): cmd_export(), build(), export(), is_store_deal(), run(), SourceStatus, test_export_keeps_store_deals_only()

### Community 33 - "test_units_and_api.py"
Cohesion: 0.20
Nodes (9): ContentStrategist, hook_score(), hook_types(), novelty(), _terms(), test_full_offline_production(), test_learned_weights_change_scores(), test_research_and_strategy_offline() (+1 more)

### Community 34 - "compositor.py"
Cohesion: 0.19
Nodes (7): draw_particles(), _rect(), _star(), build_layers(), Camera, _gradient(), view()

### Community 35 - "DB"
Cohesion: 0.09
Nodes (10): costs(), project_cost(), report(), DB, _decode(), _encode(), LLM, LLMError (+2 more)

### Community 36 - "CharacterSpec"
Cohesion: 0.23
Nodes (8): build_plan(), _bts_collage(), _slot_label(), StoryDesigner, video(), RenderPlan, TimedScene, test_cinematic_style_renders_every_shot()

### Community 37 - "canvas.py"
Cohesion: 0.17
Nodes (10): clamp(), _draw_lines(), draw_text_block(), ease_in_out(), ease_out_cubic(), fit_text(), font_path(), rounded() (+2 more)

### Community 38 - "Http"
Cohesion: 0.14
Nodes (5): geocode(), Http, Sources, test_fetch_all_reports_status_and_dedupes(), test_geocode_zip()

### Community 39 - "Script"
Cohesion: 0.16
Nodes (26): Task 1: Story bible models, Task 4: Per-story cast + SFX + pacing prompt, ArtDirector, cast_spec(), repair_bible(), bible_problems(), CharacterSpec, Scene (+18 more)

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 44 - "pipeline.py"
Cohesion: 0.11
Nodes (7): Agent, Context, project_dir(), Animator, VideoEditor, VoiceActor, ImageGen

### Community 46 - "hex_rgb"
Cohesion: 0.25
Nodes (13): char_preview(), hex_rgb(), shade(), _accessory(), _blob(), _dot_face(), _face(), _hair() (+5 more)

### Community 48 - "bot.py"
Cohesion: 0.12
Nodes (9): Candidate, ExecutionConfig, Executor, PaperExecutor, Fill, PairSnapshot, entry_rejection(), ExitSignal (+1 more)

### Community 49 - "JupiterExecutor"
Cohesion: 0.10
Nodes (8): JupiterExecutor, Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start, test_buy_signs_and_sends()

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "geo.py"
Cohesion: 0.21
Nodes (9): Chain, chain_for_osm(), find_stores(), haversine_miles(), overpass_query(), parse_overpass(), test_chain_for_osm(), test_haversine() (+1 more)

### Community 52 - "TrendResearcher"
Cohesion: 0.36
Nodes (3): classify_niche(), TrendResearcher, TrendItem

### Community 54 - "studio/cli.py"
Cohesion: 0.18
Nodes (9): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 3: Character sheet, Task 5: QA, Task 6: Ops, Scriptwriter, produce_script() (+1 more)

### Community 55 - "Progress"
Cohesion: 0.40
Nodes (4): Benchmarks (this container), Cost levers in place, Next, Progress

### Community 63 - "test_bot.py"
Cohesion: 0.15
Nodes (11): Config, SafetyConfig, evaluate_report(), RugCheck, SafetyVerdict, make_bot(), Market, raw_pair() (+3 more)

### Community 64 - "time"
Cohesion: 0.25
Nodes (14): NotConnected, PublishingManager, connect(), _ready_project(), test_approve_without_tiktok_connection(), test_authorize_url_and_error_mapping(), test_direct_post_end_to_end(), test_duplicate_upload_prevented() (+6 more)

### Community 65 - "publishing.py"
Cohesion: 0.12
Nodes (3): expires_from(), TikTokError, SecretBox

### Community 66 - "memebot/cli.py"
Cohesion: 0.18
Nodes (6): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge()

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 422 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **25 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `time`, `test_units_and_api.py`, `publishing.py`, `DB`, `AnalyticsManager`, `Script`, `api.py`, `pipeline.py`, `hex_rgb`, `TrendResearcher`, `Orchestrator`, `studio/cli.py`, `Accounts`?**
  _High betweenness centrality (0.064) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13793103448275862 - nodes in this community are weakly interconnected._
- **Why does `Orchestrator` connect `Orchestrator` to `time`, `test_units_and_api.py`, `Script`, `api.py`, `pipeline.py`, `studio/cli.py`, `create_app`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Renderer` (e.g. with `StoryDesigner` and `CharacterSpec`) actually correct?**
  _`Renderer` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10917874396135266 - nodes in this community are weakly interconnected._