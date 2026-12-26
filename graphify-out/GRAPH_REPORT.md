# Graph Report - Claude-  (2026-12-26)

## Corpus Check
- 168 files · ~149,054 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1901 nodes · 5158 edges · 87 communities (59 shown, 28 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 371 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ca3014f9`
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
- .open_new_positions
- TikTokClient
- Deal
- cinematic.py
- render/sets.py
- Http
- api.py
- SafetyConfig
- DB
- Renderer
- hashlib
- pytest
- subprocess
- studio/models.py
- test
- bot.py
- DealFinder
- studio/pipeline.py
- .render
- test_film_blender.py
- compositor.py
- Script
- CharacterSpec
- TikTok AI Studio
- math
- test_sources_geo.py
- render.py
- agents/qa.py
- Progress
- install.sh script
- tiktok-studio
- test_units_and_api.py
- json
- PairSnapshot
- blender/sets.py
- Story bible + cinematic direction (design, approved 2026-12-03)
- World
- pathlib
- AnalyticsManager
- film/pipeline.py
- check_film
- JupiterExecutor
- Blocky cinematic story pipeline — design
- paper_frame
- time
- Accounts
- toon.py
- Agent
- sheet.py
- memebot — Solana memecoin scanner & trading bot
- .handler
- Production engine (2026-12-14)

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 77 edges
2. `box()` - 57 edges
3. `CharacterSpec` - 51 edges
4. `solid()` - 51 edges
5. `Renderer` - 43 edges
6. `Script` - 42 edges
7. `Orchestrator` - 41 edges
8. `_root()` - 37 edges
9. `run_shot()` - 36 edges
10. `Deal` - 34 edges

## Surprising Connections (you probably didn't know these)
- `Task 3: Shot timing` --references--> `Line`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/models.py
- `Characters` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/specs/2026-12-14-blocky-cinematic-pipeline-design.md → tiktok_studio/studio/models.py
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `test_captions_inside_safe_area()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/tests/test_story_bible.py
- `Task 6: Blender environment and shot runner` --references--> `run_shot()`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/blender_env.py
- `Task 10: Render driver with resume` --references--> `ShotTime`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/timing.py

## Import Cycles
- None detected.

## Communities (87 total, 28 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.16
Nodes (19): EntryConfig, ExitConfig, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap(), snap() (+11 more)

### Community 1 - "sources.py"
Cohesion: 0.13
Nodes (14): clean_text(), _id(), _parse_date(), parse_feed(), _repair_xml(), _scan_feed(), _tag(), title_key() (+6 more)

### Community 2 - "Portfolio"
Cohesion: 0.27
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

### Community 20 - "box"
Cohesion: 0.15
Nodes (41): material(), bed(), bench(), bush(), cabinet(), car(), clock(), cloud() (+33 more)

### Community 21 - "read_wav"
Cohesion: 0.10
Nodes (17): Task 4: Word alignment, align_words(), _model(), _norm(), estimate_word_times(), kokoro_engine(), syllables(), TTS (+9 more)

### Community 22 - "Orchestrator"
Cohesion: 0.10
Nodes (16): main(), Orchestrator, fake_tiktok(), FakeTikTok, make_settings(), orch(), produced(), env() (+8 more)

### Community 23 - "numpy"
Cohesion: 0.14
Nodes (24): Task 11: Audio mix, film_cues(), film_mix(), Line, ShotTime, _add(), _adsr(), envelope() (+16 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.05
Nodes (30): create_app(), add_account(), analytics_manual(), approve(), calendar(), creator_info(), edit_character(), edit_script() (+22 more)

### Community 26 - "build_shot.py"
Cohesion: 0.07
Nodes (24): Task 7: Character rig and animation (Blender), Task 8: Camera, lighting and effects (Blender), face_toward(), main(), render(), add_shake(), bounds(), face_y() (+16 more)

### Community 29 - "Deal"
Cohesion: 0.11
Nodes (22): Chain, chain_for_osm(), detect_chains(), build(), is_store_deal(), categorize(), enrich(), find_prices() (+14 more)

### Community 30 - "cinematic.py"
Cohesion: 0.11
Nodes (35): clamp(), ease_out_cubic(), spring(), is_blinking(), _ambient(), _camera(), clock(), _clock_face() (+27 more)

### Community 31 - "render/sets.py"
Cohesion: 0.13
Nodes (15): Task 2: Sets, props, shots, lighting, transitions, captions, blurred_set(), _glow(), _grad(), _set_base(), set_image(), draw_prop(), draw_set() (+7 more)

### Community 32 - "Http"
Cohesion: 0.15
Nodes (6): Http, feed_name(), Sources, run(), SourceStatus, test_fetch_all_reports_status_and_dedupes()

### Community 33 - "api.py"
Cohesion: 0.10
Nodes (6): chunk_plan(), expires_from(), TikTokError, total_chunks(), SecretBox, test_chunk_plan_follows_tiktok_rules()

### Community 34 - "SafetyConfig"
Cohesion: 0.38
Nodes (4): SafetyConfig, evaluate_report(), SafetyVerdict, test_safety_verdicts()

### Community 35 - "DB"
Cohesion: 0.08
Nodes (12): costs(), project_cost(), report(), DB, _decode(), _encode(), LLM, LLMError (+4 more)

### Community 36 - "Renderer"
Cohesion: 0.11
Nodes (10): _draw_lines(), draw_text_block(), ease_out_back(), fit_text(), font(), font_path(), wrap(), mouth_level() (+2 more)

### Community 37 - "hashlib"
Cohesion: 0.28
Nodes (15): shot_key(), FakeRunner, jobs(), run(), test_all_jobs_produce_clips(), test_clip_keeps_the_job_frame_size(), test_clip_without_meta_is_rerendered(), test_failed_shot_retried_alone() (+7 more)

### Community 38 - "pytest"
Cohesion: 0.07
Nodes (48): Review Focus, Task 12: Assembly and subtitles, Task 15: Real benchmark and tuning, Task 16: Worker hand-off (owner approval needed), Task 1: Film script models, Task 2: Series cast store, Task 3: Shot timing, Task 5: Face textures (+40 more)

### Community 39 - "subprocess"
Cohesion: 0.26
Nodes (11): assemble(), _norm(), subtitles_ass(), _ts(), duration(), _clip(), _probe(), test_ass_has_one_event_per_word() (+3 more)

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "bot.py"
Cohesion: 0.13
Nodes (14): Bot, _build(), cmd_run(), cmd_scan(), main(), Config, load_config(), _merge() (+6 more)

### Community 43 - "DealFinder"
Cohesion: 0.23
Nodes (4): DealFinder, Store, State, test_finder_end_to_end()

### Community 45 - ".render"
Cohesion: 0.19
Nodes (6): Cam, camera_path(), clip_near(), self_check(), world_for(), test_every_environment_has_a_world()

### Community 46 - "test_film_blender.py"
Cohesion: 0.06
Nodes (54): Task 10: Render driver with resume, blender_python(), run_shot(), _works(), face_png(), face_set(), _rgb(), _bpy() (+46 more)

### Community 47 - "compositor.py"
Cohesion: 0.12
Nodes (11): build_plan(), _bts_collage(), _slot_label(), StoryDesigner, video(), _init_worker(), _render_block(), RenderPlan (+3 more)

### Community 48 - "Script"
Cohesion: 0.11
Nodes (28): Task 1: Story bible models, Task 4: Per-story cast + SFX + pacing prompt, ArtDirector, cast_spec(), repair_bible(), Scriptwriter, match_topic(), niche_bank() (+20 more)

### Community 49 - "CharacterSpec"
Cohesion: 0.10
Nodes (25): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 3: Character sheet, Task 5: QA, Task 6: Ops, Blocky Cinematic Story Pipeline Implementation Plan, Global Constraints (+17 more)

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "math"
Cohesion: 0.11
Nodes (23): char_preview(), ease_in_out(), hex_rgb(), mix(), shade(), _accessory(), arm_angles(), _blob() (+15 more)

### Community 52 - "test_sources_geo.py"
Cohesion: 0.21
Nodes (13): export(), find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), Location, parse_reddit() (+5 more)

### Community 53 - "render.py"
Cohesion: 0.06
Nodes (57): _capsule(), _cel(), _char_sprite(), character(), _face(), _glow(), _grad(), _moon() (+49 more)

### Community 54 - "agents/qa.py"
Cohesion: 0.16
Nodes (12): Task 13: Film QA, bible_problems(), detect(), ffprobe(), flicker_jumps(), loudness(), ModerationVerdict, open_ending() (+4 more)

### Community 55 - "Progress"
Cohesion: 0.33
Nodes (5): Benchmarks (this container), Blocky film benchmark (2026-12-14), Cost levers in place, Next, Progress

### Community 63 - "test_units_and_api.py"
Cohesion: 0.13
Nodes (14): classify_niche(), ContentStrategist, hook_score(), hook_types(), novelty(), _terms(), TrendResearcher, TrendItem (+6 more)

### Community 64 - "json"
Cohesion: 0.17
Nodes (10): Task 14: `studio film` command (end to end), project_dir(), _encode(), _kit_hash(), render_shots(), _jobs(), produce_film(), _safe() (+2 more)

### Community 65 - "PairSnapshot"
Cohesion: 0.26
Nodes (5): Executor, PaperExecutor, Fill, PairSnapshot, Position

### Community 66 - "blender/sets.py"
Cohesion: 0.26
Nodes (14): apartment(), bedroom(), _ceiling_lights(), control_room(), corridor(), _ground(), lab(), _pal() (+6 more)

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 69 - "pathlib"
Cohesion: 0.15
Nodes (5): Animator, _srt(), VideoEditor, VoiceActor, ImageGen

### Community 71 - "film/pipeline.py"
Cohesion: 0.24
Nodes (11): FakeRunner, FakeTTS, script(), test_blocky_jobs_unchanged(), runner(), test_deadline_then_resume(), test_full_film_passes_qa(), test_short_narration_fails_before_render() (+3 more)

### Community 72 - "check_film"
Cohesion: 0.21
Nodes (14): check_film(), _contact_sheet(), _loud_peak(), narration_length_ok(), _vdetect(), _by_name(), good(), test_black_second_fails() (+6 more)

### Community 73 - "JupiterExecutor"
Cohesion: 0.14
Nodes (4): ExecutionConfig, JupiterExecutor, Layout, test_buy_signs_and_sends()

### Community 74 - "Blocky cinematic story pipeline — design"
Cohesion: 0.12
Nodes (16): Anti-goals (failure even if it technically works), Approaches, Blocky cinematic story pipeline — design, Camera and lighting, Characters, Constraints, Decided by the owner, Design (+8 more)

### Community 75 - "paper_frame"
Cohesion: 0.23
Nodes (7): _paper(), paper_frame(), _wrap(), rounded(), test_frame_labels_the_story_as_fiction(), test_paper_frame_has_title_box_and_warm_paper(), test_part_pill_only_when_given()

### Community 76 - "time"
Cohesion: 0.25
Nodes (13): NotConnected, PublishingManager, connect(), _ready_project(), test_approve_without_tiktok_connection(), test_direct_post_end_to_end(), test_duplicate_upload_prevented(), test_inbox_upload_is_not_reported_as_published() (+5 more)

### Community 77 - "Accounts"
Cohesion: 0.44
Nodes (3): Accounts, disconnect(), tiktok_callback()

### Community 78 - "toon.py"
Cohesion: 0.10
Nodes (20): add_extras(), place_characters(), _accessory(), animate(), build_character(), _face_material(), _face_plane(), _hair() (+12 more)

### Community 80 - "sheet.py"
Cohesion: 0.25
Nodes (5): figure(), _figure(), _is_femme(), _outfit_details(), character_sheet()

### Community 82 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.33
Nodes (5): Going live (only after paper results convince you), How it works, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 84 - "Production engine (2026-12-14)"
Cohesion: 0.50
Nodes (3): Production engine (2026-12-14), Production engine prompt, Render worker prompt

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 552 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **28 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `api.py`, `DB`, `AnalyticsManager`, `studio/pipeline.py`, `Accounts`, `time`, `Agent`, `Script`, `CharacterSpec`, `math`, `Orchestrator`, `test_units_and_api.py`?**
  _High betweenness centrality (0.073) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12923076923076923 - nodes in this community are weakly interconnected._
- **Why does `CharacterSpec` connect `CharacterSpec` to `Renderer`, `pathlib`, `pytest`, `studio/models.py`, `Blocky cinematic story pipeline — design`, `studio/pipeline.py`, `test_film_blender.py`, `compositor.py`, `Script`, `sheet.py`, `math`, `Orchestrator`, `create_app`, `cinematic.py`, `test_units_and_api.py`?**
  _High betweenness centrality (0.058) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `CharacterSpec` (e.g. with `Task 1: Story bible models` and `Global Constraints`) actually correct?**
  _`CharacterSpec` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12436974789915967 - nodes in this community are weakly interconnected._