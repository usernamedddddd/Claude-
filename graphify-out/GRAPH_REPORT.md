# Graph Report - Claude-  (2026-12-26)

## Corpus Check
- 182 files · ~154,892 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1948 nodes · 5316 edges · 91 communities (67 shown, 24 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 383 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2b20302e`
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
- world3d.py
- film/models.py
- DB
- Renderer
- hashlib
- pytest
- subprocess
- studio/models.py
- test
- bot.py
- finder.py
- studio/pipeline.py
- compositor.py
- test_film_blender.py
- encode_frames
- CharacterSpec
- studio/cli.py
- TikTok AI Studio
- hex_rgb
- publishing.py
- art.py
- agents/qa.py
- Progress
- install.sh script
- tiktok-studio
- studio/pipeline.py
- json
- songstory/render.py
- blender/sets.py
- Story bible + cinematic direction (design, approved 2026-12-03)
- World
- pathlib
- offline.py
- film/pipeline.py
- check_film
- executors.py
- Blocky cinematic story pipeline — design
- mindset/render.py
- time
- Accounts
- toon.py
- Agent
- test_songstory.py
- PairSnapshot
- memebot — Solana memecoin scanner & trading bot
- Location
- Production engine (2026-12-14)
- TTS
- Review Focus
- AnalyticsManager
- songstory/models.py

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
- `Task 16: Worker hand-off (owner approval needed)` --references--> `FilmScript`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/models.py
- `Task 3: Shot timing` --references--> `Line`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/models.py
- `Global Constraints` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/models.py
- `Characters` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/specs/2026-12-14-blocky-cinematic-pipeline-design.md → tiktok_studio/studio/models.py
- `Task 6: Blender environment and shot runner` --references--> `run_shot()`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/blender_env.py

## Import Cycles
- None detected.

## Communities (91 total, 24 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.17
Nodes (19): EntryConfig, ExitConfig, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap(), snap() (+11 more)

### Community 1 - "sources.py"
Cohesion: 0.12
Nodes (18): clean_text(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml(), _scan_feed() (+10 more)

### Community 2 - "Portfolio"
Cohesion: 0.27
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.12
Nodes (18): Config, load_config(), _load_file(), _matches_any(), rank_deals(), score_deal(), fake_http(), deal() (+10 more)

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
Cohesion: 0.15
Nodes (41): material(), bed(), bench(), bush(), cabinet(), car(), clock(), cloud() (+33 more)

### Community 21 - "read_wav"
Cohesion: 0.11
Nodes (16): Task 4: Word alignment, align_words(), _model(), _norm(), estimate_word_times(), kokoro_engine(), syllables(), TTSResult (+8 more)

### Community 22 - "Orchestrator"
Cohesion: 0.10
Nodes (12): main(), Orchestrator, fake_tiktok(), FakeTikTok, orch(), produced(), env(), test_job_retry_backoff_and_stale_recovery() (+4 more)

### Community 23 - "numpy"
Cohesion: 0.17
Nodes (15): Task 11: Audio mix, _add(), _adsr(), envelope(), generate_music(), _hat(), _kick(), _lowpass() (+7 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.05
Nodes (27): create_app(), add_account(), analytics_manual(), approve(), calendar(), creator_info(), edit_character(), edit_script() (+19 more)

### Community 26 - "build_shot.py"
Cohesion: 0.08
Nodes (23): Task 7: Character rig and animation (Blender), Task 8: Camera, lighting and effects (Blender), face_toward(), main(), render(), add_shake(), bounds(), face_y() (+15 more)

### Community 27 - ".open_new_positions"
Cohesion: 0.10
Nodes (4): Bot, Candidate, DexScreener, Position

### Community 29 - "Deal"
Cohesion: 0.16
Nodes (17): detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Deal, _cents(), decode_price() (+9 more)

### Community 30 - "cinematic.py"
Cohesion: 0.09
Nodes (38): clamp(), ease_out_cubic(), _ambient(), blurred_set(), _camera(), clock(), _clock_face(), _count_up() (+30 more)

### Community 31 - "render/sets.py"
Cohesion: 0.14
Nodes (15): Task 2: Sets, props, shots, lighting, transitions, captions, captions(), _glow(), _grad(), _set_base(), draw_prop(), draw_set(), dress_set() (+7 more)

### Community 32 - "Http"
Cohesion: 0.12
Nodes (9): build(), export(), is_store_deal(), Http, Sources, run(), SourceStatus, test_export_keeps_store_deals_only() (+1 more)

### Community 33 - "world3d.py"
Cohesion: 0.17
Nodes (7): Cam, camera_path(), clip_near(), fog(), self_check(), world_for(), test_every_environment_has_a_world()

### Community 34 - "film/models.py"
Cohesion: 0.15
Nodes (19): film_cues(), CameraSpec, CharInShot, FilmSet, Line, Monster, Shot, plan_shots() (+11 more)

### Community 35 - "DB"
Cohesion: 0.08
Nodes (12): costs(), project_cost(), report(), DB, _decode(), _encode(), LLM, LLMError (+4 more)

### Community 36 - "Renderer"
Cohesion: 0.16
Nodes (3): ease_out_back(), font(), Renderer

### Community 37 - "hashlib"
Cohesion: 0.27
Nodes (14): FakeRunner, jobs(), run(), test_all_jobs_produce_clips(), test_clip_keeps_the_job_frame_size(), test_clip_without_meta_is_rerendered(), test_failed_shot_retried_alone(), test_key_changes_with_blender_kit_source() (+6 more)

### Community 38 - "pytest"
Cohesion: 0.15
Nodes (25): Draft: Clip Factory render worker prompt for blocky 3D films, Known risks, Owner decision, 2026-12-14, Owner decisions needed before applying, Proposed prompt, FilmScript, lock_series(), deep() (+17 more)

### Community 39 - "subprocess"
Cohesion: 0.21
Nodes (15): Task 13: Film QA, loudness(), assemble(), _norm(), subtitles_ass(), _ts(), duration(), write_wav() (+7 more)

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "bot.py"
Cohesion: 0.09
Nodes (17): _build(), cmd_run(), cmd_scan(), main(), Config, load_config(), _merge(), SafetyConfig (+9 more)

### Community 43 - "finder.py"
Cohesion: 0.20
Nodes (8): DealFinder, Store, State, test_finder_end_to_end(), test_test_alert(), test_watch_once_across_runs(), test_watch_quiet_hides_location_in_errors(), _watch_env()

### Community 44 - "studio/pipeline.py"
Cohesion: 0.14
Nodes (6): integrations(), _has(), _has_espeak(), _load_dotenv(), Settings, make_settings()

### Community 45 - "compositor.py"
Cohesion: 0.08
Nodes (13): _draw_lines(), draw_text_block(), fit_text(), font_path(), spring(), wrap(), draw_particles(), _rect() (+5 more)

### Community 46 - "test_film_blender.py"
Cohesion: 0.05
Nodes (60): Task 10: Render driver with resume, blender_python(), run_shot(), _works(), face_png(), face_set(), _rgb(), _paper() (+52 more)

### Community 47 - "encode_frames"
Cohesion: 0.29
Nodes (4): encode_frames(), _init_worker(), _render_block(), test_flicker_detector()

### Community 48 - "CharacterSpec"
Cohesion: 0.13
Nodes (32): Task 1: Story bible models, Task 4: Per-story cast + SFX + pacing prompt, ArtDirector, cast_spec(), repair_bible(), Scriptwriter, CharacterSpec, Scene (+24 more)

### Community 49 - "studio/cli.py"
Cohesion: 0.12
Nodes (11): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 3: Character sheet, Task 5: QA, Task 6: Ops, Blocky Cinematic Story Pipeline Implementation Plan, Global Constraints (+3 more)

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "hex_rgb"
Cohesion: 0.19
Nodes (16): char_preview(), hex_rgb(), shade(), _accessory(), arm_angles(), _blob(), _dot_face(), _face() (+8 more)

### Community 52 - "publishing.py"
Cohesion: 0.10
Nodes (6): chunk_plan(), expires_from(), TikTokError, total_chunks(), SecretBox, test_chunk_plan_follows_tiktok_rules()

### Community 53 - "art.py"
Cohesion: 0.14
Nodes (19): _capsule(), _cel(), _char_sprite(), character(), _face(), _glow(), _grad(), _moon() (+11 more)

### Community 54 - "agents/qa.py"
Cohesion: 0.13
Nodes (12): bible_problems(), detect(), flicker_jumps(), ModerationVerdict, open_ending(), QualityAssurance, story_ending(), BrandKit (+4 more)

### Community 55 - "Progress"
Cohesion: 0.33
Nodes (5): Benchmarks (this container), Blocky film benchmark (2026-12-14), Cost levers in place, Next, Progress

### Community 63 - "studio/pipeline.py"
Cohesion: 0.11
Nodes (15): ffprobe(), classify_niche(), ContentStrategist, hook_score(), hook_types(), novelty(), _terms(), TrendResearcher (+7 more)

### Community 64 - "json"
Cohesion: 0.25
Nodes (9): _encode(), _kit_hash(), render_shots(), shot_key(), _jobs(), produce_film(), _safe(), _thumb() (+1 more)

### Community 65 - "songstory/render.py"
Cohesion: 0.15
Nodes (12): ease_in_out(), arm_angles(), camera(), kick_at(), mouth_level(), _crop(), draw_frame(), _header() (+4 more)

### Community 66 - "blender/sets.py"
Cohesion: 0.26
Nodes (14): apartment(), bedroom(), _ceiling_lights(), control_room(), corridor(), _ground(), lab(), _pal() (+6 more)

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 69 - "pathlib"
Cohesion: 0.12
Nodes (14): project_dir(), Animator, build_plan(), _srt(), VideoEditor, VoiceActor, _bts_collage(), _slot_label() (+6 more)

### Community 70 - "offline.py"
Cohesion: 0.33
Nodes (8): match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short(), _title_for(), Concept

### Community 71 - "film/pipeline.py"
Cohesion: 0.24
Nodes (11): FakeRunner, FakeTTS, script(), test_blocky_jobs_unchanged(), runner(), test_deadline_then_resume(), test_full_film_passes_qa(), test_short_narration_fails_before_render() (+3 more)

### Community 72 - "check_film"
Cohesion: 0.19
Nodes (15): Task 14: `studio film` command (end to end), check_film(), _contact_sheet(), _loud_peak(), narration_length_ok(), _vdetect(), _by_name(), good() (+7 more)

### Community 73 - "executors.py"
Cohesion: 0.16
Nodes (3): ExecutionConfig, JupiterExecutor, test_buy_signs_and_sends()

### Community 74 - "Blocky cinematic story pipeline — design"
Cohesion: 0.12
Nodes (16): Anti-goals (failure even if it technically works), Approaches, Blocky cinematic story pipeline — design, Camera and lighting, Characters, Constraints, Decided by the owner, Design (+8 more)

### Community 75 - "mindset/render.py"
Cohesion: 0.09
Nodes (32): Mindset shorts, What gets a channel paid (from "How I Monetized This YouTube Channel in 7 Days", mr miro), _angles(), draw_figure(), glow_figure(), skeleton(), Beat, MindsetShort (+24 more)

### Community 76 - "time"
Cohesion: 0.42
Nodes (11): PublishingManager, connect(), _ready_project(), test_approve_without_tiktok_connection(), test_direct_post_end_to_end(), test_duplicate_upload_prevented(), test_inbox_upload_is_not_reported_as_published(), test_privacy_must_be_allowed_and_is_not_retried() (+3 more)

### Community 77 - "Accounts"
Cohesion: 0.27
Nodes (5): Accounts, NotConnected, disconnect(), tiktok_callback(), test_not_connected_is_reported()

### Community 78 - "toon.py"
Cohesion: 0.09
Nodes (21): add_extras(), place_characters(), _accessory(), animate(), build_character(), _face_material(), _face_plane(), _hair() (+13 more)

### Community 80 - "test_songstory.py"
Cohesion: 0.16
Nodes (17): active_word(), chunk_at(), chunks(), _caption(), qa_checks(), _story(), test_active_word_follows_speech(), test_chunks_break_long_words() (+9 more)

### Community 81 - "PairSnapshot"
Cohesion: 0.30
Nodes (4): Executor, PaperExecutor, Fill, PairSnapshot

### Community 82 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 83 - "Location"
Cohesion: 0.19
Nodes (11): Chain, chain_for_osm(), find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), Location (+3 more)

### Community 84 - "Production engine (2026-12-14)"
Cohesion: 0.50
Nodes (3): Production engine (2026-12-14), Production engine prompt, Render worker prompt

### Community 85 - "TTS"
Cohesion: 0.23
Nodes (10): film_mix(), TTS, SongStory, beat_backdrop(), _encode(), _mux(), _probe(), produce_song() (+2 more)

### Community 86 - "Review Focus"
Cohesion: 0.20
Nodes (10): Review Focus, Task 12: Assembly and subtitles, Task 15: Real benchmark and tuning, Task 16: Worker hand-off (owner approval needed), Task 1: Film script models, Task 2: Series cast store, Task 3: Shot timing, Task 5: Face textures (+2 more)

### Community 89 - "songstory/models.py"
Cohesion: 0.33
Nodes (3): Actor, Beat, Char

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 561 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **24 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `DB`, `studio/pipeline.py`, `Accounts`, `Agent`, `CharacterSpec`, `studio/cli.py`, `hex_rgb`, `publishing.py`, `Orchestrator`, `AnalyticsManager`, `studio/pipeline.py`?**
  _High betweenness centrality (0.065) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11586452762923351 - nodes in this community are weakly interconnected._
- **Why does `CharacterSpec` connect `CharacterSpec` to `film/models.py`, `Renderer`, `pathlib`, `pytest`, `studio/models.py`, `Blocky cinematic story pipeline — design`, `studio/pipeline.py`, `compositor.py`, `test_film_blender.py`, `studio/cli.py`, `hex_rgb`, `Review Focus`, `agents/qa.py`, `create_app`, `cinematic.py`, `studio/pipeline.py`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `CharacterSpec` (e.g. with `Task 1: Story bible models` and `Global Constraints`) actually correct?**
  _`CharacterSpec` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12012012012012012 - nodes in this community are weakly interconnected._