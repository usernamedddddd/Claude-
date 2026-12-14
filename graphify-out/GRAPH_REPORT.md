# Graph Report - Claude-  (2026-12-14)

## Corpus Check
- 143 files · ~118,083 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1766 nodes · 4718 edges · 86 communities (64 shown, 22 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 351 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7bf1f6a4`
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
- box
- read_wav
- Orchestrator
- numpy
- studio/web/app.js
- create_app
- build_shot.py
- Bot
- TikTokClient
- Deal
- cinematic.py
- sets.py
- Http
- studio/pipeline.py
- memebot/cli.py
- DB
- Renderer
- studio/cli.py
- pytest
- offline.py
- studio/models.py
- test
- api.py
- DealFinder
- CharacterSpec
- memebot — Solana memecoin scanner & trading bot
- test_film_blender.py
- sheet.py
- Settings
- canvas.py
- TikTok AI Studio
- hex_rgb
- compositor.py
- qa.py
- studio/models.py
- Progress
- install.sh script
- tiktok-studio
- test_bot.py
- film/pipeline.py
- CharacterSpec
- blender/sets.py
- Story bible + cinematic direction (design, approved 2026-12-03)
- World
- .frames
- rig.py
- film/pipeline.py
- check_film
- JupiterExecutor
- Blocky cinematic story pipeline — design
- test_film_audio.py
- time
- Accounts
- toon.py
- Random
- paper_frame
- Agent
- plan_shots
- AnalyticsManager
- Production engine (2026-12-14)

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 77 edges
2. `CharacterSpec` - 51 edges
3. `Renderer` - 43 edges
4. `Script` - 43 edges
5. `Orchestrator` - 41 edges
6. `box()` - 37 edges
7. `Deal` - 34 edges
8. `run_shot()` - 34 edges
9. `solid()` - 30 edges
10. `produce_film()` - 30 edges

## Surprising Connections (you probably didn't know these)
- `Task 3: Shot timing` --references--> `Line`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/models.py
- `Global Constraints` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/models.py
- `Characters` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/specs/2026-12-14-blocky-cinematic-pipeline-design.md → tiktok_studio/studio/models.py
- `Task 6: Blender environment and shot runner` --references--> `run_shot()`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/blender_env.py
- `Task 11: Audio mix` --references--> `film_mix()`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/audio.py

## Import Cycles
- None detected.

## Communities (86 total, 22 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.16
Nodes (19): EntryConfig, ExitConfig, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap(), snap() (+11 more)

### Community 1 - "sources.py"
Cohesion: 0.11
Nodes (19): clean_text(), haversine_miles(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml(), _scan_feed() (+11 more)

### Community 2 - "Portfolio"
Cohesion: 0.18
Nodes (11): cmd_status(), RiskConfig, ClosedTrade, Position, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss() (+3 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.13
Nodes (20): Config, load_config(), _load_file(), rank_deals(), fake_http(), deal(), test_category_filter(), test_cli_decode() (+12 more)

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

### Community 20 - "box"
Cohesion: 0.28
Nodes (20): material(), bed(), cabinet(), console(), crate(), desk(), door(), house() (+12 more)

### Community 21 - "read_wav"
Cohesion: 0.10
Nodes (18): Task 4: Word alignment, VoiceActor, align_words(), _model(), _norm(), estimate_word_times(), kokoro_engine(), syllables() (+10 more)

### Community 22 - "Orchestrator"
Cohesion: 0.10
Nodes (13): main(), Orchestrator, fake_tiktok(), FakeTikTok, orch(), produced(), env(), test_job_retry_backoff_and_stale_recovery() (+5 more)

### Community 23 - "numpy"
Cohesion: 0.22
Nodes (15): Task 11: Audio mix, _add(), _adsr(), envelope(), generate_music(), _hat(), _kick(), _lowpass() (+7 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.05
Nodes (26): create_app(), add_account(), analytics_manual(), approve(), calendar(), creator_info(), edit_character(), edit_script() (+18 more)

### Community 26 - "build_shot.py"
Cohesion: 0.09
Nodes (17): Task 7: Character rig and animation (Blender), Task 8: Camera, lighting and effects (Blender), face_toward(), main(), place_characters(), render(), bounds(), face_y() (+9 more)

### Community 27 - "Bot"
Cohesion: 0.14
Nodes (3): Bot, Candidate, DexScreener

### Community 28 - "TikTokClient"
Cohesion: 0.13
Nodes (5): chunk_plan(), TikTokClient, total_chunks(), test_authorize_url_and_error_mapping(), test_chunk_plan_follows_tiktok_rules()

### Community 29 - "Deal"
Cohesion: 0.11
Nodes (22): Chain, chain_for_osm(), detect_chains(), build(), is_store_deal(), categorize(), enrich(), find_prices() (+14 more)

### Community 30 - "cinematic.py"
Cohesion: 0.13
Nodes (27): _ambient(), blurred_set(), _camera(), clock(), _clock_face(), _dashboard(), _fit(), frame() (+19 more)

### Community 31 - "sets.py"
Cohesion: 0.17
Nodes (12): _glow(), _grad(), _set_base(), draw_prop(), draw_set(), dress_set(), glow(), grad() (+4 more)

### Community 32 - "Http"
Cohesion: 0.13
Nodes (8): export(), Http, feed_name(), Sources, run(), SourceStatus, test_export_keeps_store_deals_only(), test_fetch_all_reports_status_and_dedupes()

### Community 33 - "studio/pipeline.py"
Cohesion: 0.10
Nodes (3): expires_from(), TikTokError, SecretBox

### Community 34 - "memebot/cli.py"
Cohesion: 0.15
Nodes (11): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge(), SafetyConfig, evaluate_report() (+3 more)

### Community 35 - "DB"
Cohesion: 0.10
Nodes (7): DB, _decode(), _encode(), LLM, LLMError, make_llm(), db()

### Community 36 - "Renderer"
Cohesion: 0.16
Nodes (3): ease_out_back(), font(), Renderer

### Community 37 - "studio/cli.py"
Cohesion: 0.12
Nodes (11): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 3: Character sheet, Task 5: QA, Task 6: Ops, Blocky Cinematic Story Pipeline Implementation Plan, Global Constraints (+3 more)

### Community 38 - "pytest"
Cohesion: 0.08
Nodes (41): Review Focus, Task 12: Assembly and subtitles, Task 14: `studio film` command (end to end), Task 15: Real benchmark and tuning, Task 16: Worker hand-off (owner approval needed), Task 1: Film script models, Task 2: Series cast store, Task 3: Shot timing (+33 more)

### Community 39 - "offline.py"
Cohesion: 0.33
Nodes (7): match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short(), _title_for()

### Community 40 - "studio/models.py"
Cohesion: 0.18
Nodes (9): BrandKit, Concept, ConceptBatch, _known(), _or(), QAReport, SceneTiming, SetSpec (+1 more)

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "api.py"
Cohesion: 0.14
Nodes (8): costs(), integrations(), overview(), _has(), _has_espeak(), project_cost(), report(), test_cost_tracking_and_tts_cache()

### Community 43 - "DealFinder"
Cohesion: 0.14
Nodes (12): DealFinder, _matches_any(), score_deal(), find_stores(), geocode(), overpass_query(), parse_overpass(), Location (+4 more)

### Community 44 - "CharacterSpec"
Cohesion: 0.13
Nodes (13): project_dir(), Animator, build_plan(), _srt(), VideoEditor, _bts_collage(), _slot_label(), StoryDesigner (+5 more)

### Community 45 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 46 - "test_film_blender.py"
Cohesion: 0.05
Nodes (60): Task 10: Render driver with resume, blender_python(), run_shot(), _works(), _encode(), _kit_hash(), render_shots(), shot_key() (+52 more)

### Community 47 - "sheet.py"
Cohesion: 0.13
Nodes (14): Task 2: Sets, props, shots, lighting, transitions, captions, spring(), arm_angles(), is_blinking(), captions(), draw_face(), figure(), _figure() (+6 more)

### Community 49 - "canvas.py"
Cohesion: 0.16
Nodes (11): clamp(), _draw_lines(), draw_text_block(), ease_in_out(), ease_out_cubic(), fit_text(), font_path(), wrap() (+3 more)

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "hex_rgb"
Cohesion: 0.25
Nodes (13): char_preview(), hex_rgb(), shade(), _accessory(), _blob(), _dot_face(), _face(), _hair() (+5 more)

### Community 52 - "compositor.py"
Cohesion: 0.09
Nodes (15): mix(), draw_particles(), _rect(), _star(), build_layers(), Camera, _gradient(), view() (+7 more)

### Community 53 - "qa.py"
Cohesion: 0.15
Nodes (12): Task 13: Film QA, detect(), ffprobe(), flicker_jumps(), loudness(), ModerationVerdict, open_ending(), QualityAssurance (+4 more)

### Community 54 - "studio/models.py"
Cohesion: 0.13
Nodes (13): classify_niche(), ContentStrategist, hook_score(), hook_types(), novelty(), _terms(), TrendResearcher, TrendItem (+5 more)

### Community 55 - "Progress"
Cohesion: 0.33
Nodes (5): Benchmarks (this container), Blocky film benchmark (2026-12-14), Cost levers in place, Next, Progress

### Community 63 - "test_bot.py"
Cohesion: 0.26
Nodes (6): Config, make_bot(), Market, raw_pair(), test_buys_safe_token_skips_unsafe_and_takes_profit(), test_liquidity_pull_triggers_exit()

### Community 64 - "film/pipeline.py"
Cohesion: 0.19
Nodes (13): assemble(), _norm(), subtitles_ass(), _ts(), duration(), write_wav(), _clip(), _probe() (+5 more)

### Community 65 - "CharacterSpec"
Cohesion: 0.13
Nodes (30): Task 1: Story bible models, Task 4: Per-story cast + SFX + pacing prompt, ArtDirector, cast_spec(), repair_bible(), Scriptwriter, bible_problems(), CharacterSpec (+22 more)

### Community 66 - "blender/sets.py"
Cohesion: 0.26
Nodes (14): apartment(), bedroom(), _ceiling_lights(), control_room(), corridor(), _ground(), lab(), _pal() (+6 more)

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 69 - ".frames"
Cohesion: 0.33
Nodes (3): encode_frames(), _init_worker(), _render_block()

### Community 70 - "rig.py"
Cohesion: 0.19
Nodes (9): _accessory(), animate(), build_character(), _face_material(), _face_plane(), _hair(), hex_rgb(), _key() (+1 more)

### Community 71 - "film/pipeline.py"
Cohesion: 0.20
Nodes (15): _jobs(), produce_film(), _safe(), _thumb(), _voice(), FakeRunner, script(), test_blocky_jobs_unchanged() (+7 more)

### Community 72 - "check_film"
Cohesion: 0.20
Nodes (14): check_film(), _contact_sheet(), _loud_peak(), narration_length_ok(), _vdetect(), _by_name(), good(), test_black_second_fails() (+6 more)

### Community 73 - "JupiterExecutor"
Cohesion: 0.10
Nodes (7): ExecutionConfig, Executor, JupiterExecutor, PaperExecutor, Fill, PairSnapshot, test_buy_signs_and_sends()

### Community 74 - "Blocky cinematic story pipeline — design"
Cohesion: 0.12
Nodes (16): Anti-goals (failure even if it technically works), Approaches, Blocky cinematic story pipeline — design, Camera and lighting, Characters, Constraints, Decided by the owner, Design (+8 more)

### Community 75 - "test_film_audio.py"
Cohesion: 0.30
Nodes (8): film_cues(), film_mix(), Line, ShotTime, _shot(), test_cues_spread_over_shots_and_whoosh_on_set_change(), test_film_mix_hits_minus_14_lufs(), test_more_cues_than_shots_reuse_last_shot()

### Community 76 - "time"
Cohesion: 0.42
Nodes (11): PublishingManager, connect(), _ready_project(), test_approve_without_tiktok_connection(), test_direct_post_end_to_end(), test_duplicate_upload_prevented(), test_inbox_upload_is_not_reported_as_published(), test_privacy_must_be_allowed_and_is_not_retried() (+3 more)

### Community 77 - "Accounts"
Cohesion: 0.31
Nodes (5): Accounts, NotConnected, disconnect(), tiktok_callback(), test_not_connected_is_reported()

### Community 78 - "toon.py"
Cohesion: 0.20
Nodes (7): build_character(), _hull(), _mesh(), _pivot(), set_expression(), _toon_material(), toonify()

### Community 79 - "Random"
Cohesion: 0.21
Nodes (7): add_shake(), add_effect(), _glow_sphere(), build_monster(), _cracks(), _eyes(), build_set()

### Community 80 - "paper_frame"
Cohesion: 0.24
Nodes (6): _paper(), paper_frame(), _wrap(), rounded(), test_paper_frame_has_title_box_and_warm_paper(), test_part_pill_only_when_given()

### Community 82 - "plan_shots"
Cohesion: 0.40
Nodes (8): plan_shots(), line(), test_clamp_min_drops_trailing_shots(), test_frames_snap_to_15fps(), test_gaps_between_lines_go_to_previous_shot(), test_overrun_rejected(), test_shots_tile_the_line_exactly(), test_total_pins_first_cut_to_zero_and_last_to_audio_end()

### Community 84 - "Production engine (2026-12-14)"
Cohesion: 0.50
Nodes (3): Production engine (2026-12-14), Production engine prompt, Render worker prompt

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 525 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **22 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `CharacterSpec`, `studio/pipeline.py`, `studio/cli.py`, `api.py`, `Accounts`, `Settings`, `Agent`, `AnalyticsManager`, `hex_rgb`, `Orchestrator`, `studio/models.py`?**
  _High betweenness centrality (0.054) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10887096774193548 - nodes in this community are weakly interconnected._
- **Why does `CharacterSpec` connect `CharacterSpec` to `Renderer`, `studio/cli.py`, `pytest`, `studio/models.py`, `Blocky cinematic story pipeline — design`, `api.py`, `CharacterSpec`, `test_film_blender.py`, `sheet.py`, `hex_rgb`, `compositor.py`, `studio/models.py`, `create_app`, `cinematic.py`?**
  _High betweenness centrality (0.045) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `CharacterSpec` (e.g. with `Task 1: Story bible models` and `Global Constraints`) actually correct?**
  _`CharacterSpec` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._