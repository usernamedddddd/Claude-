# Graph Report - Claude-  (2026-12-25)

## Corpus Check
- 168 files · ~148,431 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1899 nodes · 5150 edges · 86 communities (64 shown, 22 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 371 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3fdb15a9`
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
- plan_shots
- Http
- api.py
- memebot/config.py
- DB
- Renderer
- hashlib
- pytest
- offline.py
- studio/models.py
- test
- bot.py
- DealFinder
- studio/pipeline.py
- art.py
- test_film_blender.py
- compositor.py
- Script
- studio/cli.py
- TikTok AI Studio
- hex_rgb
- test_sources_geo.py
- render.py
- agents/qa.py
- Progress
- install.sh script
- tiktok-studio
- test_units_and_api.py
- hashlib
- Position
- blender/sets.py
- Story bible + cinematic direction (design, approved 2026-12-03)
- World
- CharacterSpec
- ctx
- film/pipeline.py
- check_film
- JupiterExecutor
- Blocky cinematic story pipeline — design
- film/models.py
- time
- Accounts
- toon.py
- math
- Review Focus
- TrendResearcher
- Production engine (2026-12-14)
- Draft: Clip Factory render worker prompt for blocky 3D films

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
- `Task 16: Worker hand-off (owner approval needed)` --references--> `FilmScript`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/models.py
- `Proposed prompt` --references--> `FilmScript`  [INFERRED]
  docs/superpowers/plans/2026-12-14-worker-prompt-draft.md → tiktok_studio/studio/film/models.py
- `Global Constraints` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/models.py
- `Characters` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/specs/2026-12-14-blocky-cinematic-pipeline-design.md → tiktok_studio/studio/models.py

## Import Cycles
- None detected.

## Communities (86 total, 22 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.16
Nodes (20): EntryConfig, ExitConfig, PairSnapshot, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap() (+12 more)

### Community 1 - "sources.py"
Cohesion: 0.13
Nodes (14): clean_text(), _id(), _parse_date(), parse_feed(), _repair_xml(), _scan_feed(), _tag(), title_key() (+6 more)

### Community 2 - "Portfolio"
Cohesion: 0.25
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
Nodes (40): material(), bed(), bench(), bush(), cabinet(), car(), clock(), cloud() (+32 more)

### Community 21 - "read_wav"
Cohesion: 0.12
Nodes (15): align_words(), _model(), _norm(), estimate_word_times(), kokoro_engine(), syllables(), TTSResult, _words_from_chars() (+7 more)

### Community 22 - "Orchestrator"
Cohesion: 0.10
Nodes (10): main(), Orchestrator, fake_tiktok(), FakeTikTok, orch(), produced(), test_job_retry_backoff_and_stale_recovery(), test_paused_worker_does_not_produce() (+2 more)

### Community 23 - "numpy"
Cohesion: 0.11
Nodes (25): Task 11: Audio mix, film_cues(), film_mix(), Line, ShotTime, _add(), _adsr(), envelope() (+17 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.06
Nodes (22): create_app(), approve(), calendar(), edit_character(), edit_script(), get_settings(), integrations(), media_url() (+14 more)

### Community 26 - "build_shot.py"
Cohesion: 0.09
Nodes (19): Task 7: Character rig and animation (Blender), Task 8: Camera, lighting and effects (Blender), main(), render(), add_shake(), bounds(), face_y(), head_frame() (+11 more)

### Community 29 - "Deal"
Cohesion: 0.11
Nodes (22): Chain, chain_for_osm(), detect_chains(), build(), is_store_deal(), categorize(), enrich(), find_prices() (+14 more)

### Community 30 - "cinematic.py"
Cohesion: 0.06
Nodes (52): Task 2: Sets, props, shots, lighting, transitions, captions, is_blinking(), _ambient(), blurred_set(), _camera(), captions(), clock(), _clock_face() (+44 more)

### Community 31 - "plan_shots"
Cohesion: 0.40
Nodes (8): plan_shots(), line(), test_clamp_min_drops_trailing_shots(), test_frames_snap_to_15fps(), test_gaps_between_lines_go_to_previous_shot(), test_overrun_rejected(), test_shots_tile_the_line_exactly(), test_total_pins_first_cut_to_zero_and_last_to_audio_end()

### Community 32 - "Http"
Cohesion: 0.15
Nodes (6): Http, feed_name(), Sources, run(), SourceStatus, test_fetch_all_reports_status_and_dedupes()

### Community 33 - "api.py"
Cohesion: 0.10
Nodes (6): chunk_plan(), expires_from(), TikTokError, total_chunks(), SecretBox, test_chunk_plan_follows_tiktok_rules()

### Community 34 - "memebot/config.py"
Cohesion: 0.15
Nodes (11): Config, SafetyConfig, evaluate_report(), RugCheck, SafetyVerdict, make_bot(), Market, raw_pair() (+3 more)

### Community 35 - "DB"
Cohesion: 0.09
Nodes (10): costs(), project_cost(), report(), DB, _decode(), _encode(), LLMError, settings() (+2 more)

### Community 36 - "Renderer"
Cohesion: 0.14
Nodes (7): clamp(), ease_out_back(), ease_out_cubic(), font(), spring(), _insert_phone(), Renderer

### Community 37 - "hashlib"
Cohesion: 0.19
Nodes (18): _encode(), _kit_hash(), render_shots(), shot_key(), FakeRunner, jobs(), run(), test_all_jobs_produce_clips() (+10 more)

### Community 38 - "pytest"
Cohesion: 0.18
Nodes (20): FilmScript, lock_series(), deep(), test_old_characterspec_still_valid(), test_parts_bounds(), test_shot_count_bounds(), test_style_defaults_to_blocky_and_accepts_toon(), test_unknown_character_rejected() (+12 more)

### Community 39 - "offline.py"
Cohesion: 0.33
Nodes (8): match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short(), _title_for(), Concept

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "bot.py"
Cohesion: 0.16
Nodes (6): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge()

### Community 43 - "DealFinder"
Cohesion: 0.23
Nodes (4): DealFinder, Store, State, test_finder_end_to_end()

### Community 44 - "studio/pipeline.py"
Cohesion: 0.11
Nodes (5): Context, _load_dotenv(), Settings, LLM, make_llm()

### Community 45 - "art.py"
Cohesion: 0.12
Nodes (20): _capsule(), _cel(), _char_sprite(), character(), _face(), _glow(), _grad(), _moon() (+12 more)

### Community 46 - "test_film_blender.py"
Cohesion: 0.05
Nodes (62): assemble(), _norm(), subtitles_ass(), _ts(), blender_python(), run_shot(), _works(), _paper() (+54 more)

### Community 47 - "compositor.py"
Cohesion: 0.08
Nodes (13): _draw_lines(), draw_text_block(), fit_text(), font_path(), wrap(), encode_frames(), _init_worker(), _render_block() (+5 more)

### Community 48 - "Script"
Cohesion: 0.11
Nodes (34): Task 1: Story bible models, Task 4: Per-story cast + SFX + pacing prompt, ArtDirector, cast_spec(), repair_bible(), bible_problems(), BrandKit, CharacterSpec (+26 more)

### Community 49 - "studio/cli.py"
Cohesion: 0.11
Nodes (14): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 3: Character sheet, Task 5: QA, Task 6: Ops, Blocky Cinematic Story Pipeline Implementation Plan, Global Constraints (+6 more)

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "hex_rgb"
Cohesion: 0.23
Nodes (14): char_preview(), hex_rgb(), shade(), _accessory(), arm_angles(), _blob(), _dot_face(), _face() (+6 more)

### Community 52 - "test_sources_geo.py"
Cohesion: 0.21
Nodes (13): export(), find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), Location, parse_reddit() (+5 more)

### Community 53 - "render.py"
Cohesion: 0.09
Nodes (36): ease_in_out(), rain_layer(), active_word(), chunk_at(), chunks(), SongStory, arm_angles(), camera() (+28 more)

### Community 54 - "agents/qa.py"
Cohesion: 0.13
Nodes (14): Task 13: Film QA, detect(), ffprobe(), flicker_jumps(), loudness(), ModerationVerdict, open_ending(), QualityAssurance (+6 more)

### Community 55 - "Progress"
Cohesion: 0.33
Nodes (5): Benchmarks (this container), Blocky film benchmark (2026-12-14), Cost levers in place, Next, Progress

### Community 63 - "test_units_and_api.py"
Cohesion: 0.22
Nodes (9): ContentStrategist, hook_score(), hook_types(), novelty(), _terms(), test_learned_weights_change_scores(), test_character_sprites_render_and_cache(), test_hook_heuristics() (+1 more)

### Community 64 - "hashlib"
Cohesion: 0.23
Nodes (9): face_png(), face_set(), _rgb(), h(), test_deterministic(), test_expressions_and_mouth_differ(), test_face_set_keys(), test_glowing_eyes_are_bright() (+1 more)

### Community 65 - "Position"
Cohesion: 0.26
Nodes (4): Bot, Executor, Fill, Position

### Community 66 - "blender/sets.py"
Cohesion: 0.26
Nodes (14): apartment(), bedroom(), _ceiling_lights(), control_room(), corridor(), _ground(), lab(), _pal() (+6 more)

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 68 - "World"
Cohesion: 0.10
Nodes (9): mix(), Cam, camera_path(), clip_near(), fog(), self_check(), World, world_for() (+1 more)

### Community 69 - "CharacterSpec"
Cohesion: 0.10
Nodes (16): Agent, project_dir(), Animator, build_plan(), _srt(), VideoEditor, VoiceActor, _bts_collage() (+8 more)

### Community 70 - "ctx"
Cohesion: 0.18
Nodes (10): AnalyticsManager, add_account(), analytics(), analytics_manual(), creator_info(), gen_concepts(), identity(), refresh_trends() (+2 more)

### Community 71 - "film/pipeline.py"
Cohesion: 0.17
Nodes (16): _jobs(), produce_film(), _safe(), _thumb(), _voice(), TTS, FakeRunner, script() (+8 more)

### Community 72 - "check_film"
Cohesion: 0.21
Nodes (14): check_film(), _contact_sheet(), _loud_peak(), narration_length_ok(), _vdetect(), _by_name(), good(), test_black_second_fails() (+6 more)

### Community 73 - "JupiterExecutor"
Cohesion: 0.12
Nodes (10): ExecutionConfig, JupiterExecutor, PaperExecutor, Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot (+2 more)

### Community 74 - "Blocky cinematic story pipeline — design"
Cohesion: 0.12
Nodes (16): Anti-goals (failure even if it technically works), Approaches, Blocky cinematic story pipeline — design, Camera and lighting, Characters, Constraints, Decided by the owner, Design (+8 more)

### Community 75 - "film/models.py"
Cohesion: 0.39
Nodes (5): CameraSpec, CharInShot, FilmSet, Monster, Shot

### Community 76 - "time"
Cohesion: 0.42
Nodes (11): PublishingManager, connect(), _ready_project(), test_approve_without_tiktok_connection(), test_direct_post_end_to_end(), test_duplicate_upload_prevented(), test_inbox_upload_is_not_reported_as_published(), test_privacy_must_be_allowed_and_is_not_retried() (+3 more)

### Community 77 - "Accounts"
Cohesion: 0.31
Nodes (5): Accounts, NotConnected, disconnect(), tiktok_callback(), test_not_connected_is_reported()

### Community 78 - "toon.py"
Cohesion: 0.08
Nodes (22): add_extras(), face_toward(), place_characters(), _accessory(), animate(), build_character(), _face_material(), _face_plane() (+14 more)

### Community 79 - "math"
Cohesion: 0.25
Nodes (7): build_monster(), _cracks(), _eyes(), mountain(), draw_particles(), _rect(), _star()

### Community 82 - "Review Focus"
Cohesion: 0.15
Nodes (13): Review Focus, Task 10: Render driver with resume, Task 12: Assembly and subtitles, Task 14: `studio film` command (end to end), Task 15: Real benchmark and tuning, Task 16: Worker hand-off (owner approval needed), Task 1: Film script models, Task 2: Series cast store (+5 more)

### Community 83 - "TrendResearcher"
Cohesion: 0.36
Nodes (3): classify_niche(), TrendResearcher, TrendItem

### Community 84 - "Production engine (2026-12-14)"
Cohesion: 0.50
Nodes (3): Production engine (2026-12-14), Production engine prompt, Render worker prompt

### Community 85 - "Draft: Clip Factory render worker prompt for blocky 3D films"
Cohesion: 0.33
Nodes (5): Draft: Clip Factory render worker prompt for blocky 3D films, Known risks, Owner decision, 2026-12-14, Owner decisions needed before applying, Proposed prompt

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 552 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **22 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CharacterSpec` connect `Script` to `hashlib`, `Renderer`, `CharacterSpec`, `pytest`, `studio/models.py`, `Blocky cinematic story pipeline — design`, `film/models.py`, `studio/pipeline.py`, `test_film_blender.py`, `compositor.py`, `studio/cli.py`, `Review Focus`, `hex_rgb`, `create_app`, `cinematic.py`, `test_units_and_api.py`?**
  _High betweenness centrality (0.055) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12923076923076923 - nodes in this community are weakly interconnected._
- **Why does `create_app()` connect `create_app` to `api.py`, `DB`, `ctx`, `studio/pipeline.py`, `Accounts`, `Script`, `studio/cli.py`, `TrendResearcher`, `hex_rgb`, `Orchestrator`, `test_units_and_api.py`?**
  _High betweenness centrality (0.050) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `CharacterSpec` (e.g. with `Task 1: Story bible models` and `Global Constraints`) actually correct?**
  _`CharacterSpec` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12436974789915967 - nodes in this community are weakly interconnected._