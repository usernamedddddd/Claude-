# Graph Report - Claude-  (2026-12-15)

## Corpus Check
- 143 files · ~121,778 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1807 nodes · 4854 edges · 87 communities (64 shown, 23 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 372 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c2483e5d`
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
- api.py
- Http
- studio/pipeline.py
- memebot/config.py
- DB
- Renderer
- Review Focus
- pytest
- offline.py
- studio/models.py
- test
- test_sources_geo.py
- DealFinder
- CharacterSpec
- math
- test_film_blender.py
- math
- tiktok_studio/tests/conftest.py
- canvas.py
- TikTok AI Studio
- hex_rgb
- world3d.py
- qa.py
- studio/models.py
- Progress
- install.sh script
- tiktok-studio
- Position
- film/pipeline.py
- CharacterSpec
- blender/sets.py
- Story bible + cinematic direction (design, approved 2026-12-03)
- World
- .frames
- Review Focus
- film/pipeline.py
- check_film
- JupiterExecutor
- Blocky cinematic story pipeline — design
- time
- Accounts
- toon.py
- hashlib
- paper_frame
- Agent
- bot.py
- plan_shots
- Production engine (2026-12-14)
- film/models.py
- Settings

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 77 edges
2. `box()` - 57 edges
3. `CharacterSpec` - 51 edges
4. `solid()` - 51 edges
5. `Renderer` - 43 edges
6. `Script` - 43 edges
7. `Orchestrator` - 41 edges
8. `_root()` - 37 edges
9. `Deal` - 34 edges
10. `run_shot()` - 34 edges

## Surprising Connections (you probably didn't know these)
- `Task 16: Worker hand-off (owner approval needed)` --references--> `FilmScript`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/models.py
- `Characters` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/specs/2026-12-14-blocky-cinematic-pipeline-design.md → tiktok_studio/studio/models.py
- `Task 3: Shot timing` --references--> `Line`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/models.py
- `Task 6: Blender environment and shot runner` --references--> `run_shot()`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/blender_env.py
- `Pipeline stages (each writes a checkpoint file; each can be re-run alone)` --references--> `TTS`  [INFERRED]
  docs/superpowers/specs/2026-12-14-blocky-cinematic-pipeline-design.md → tiktok_studio/studio/integrations/tts.py

## Import Cycles
- None detected.

## Communities (87 total, 23 thin omitted)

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
Nodes (41): material(), bed(), bench(), bush(), cabinet(), car(), clock(), cloud() (+33 more)

### Community 21 - "read_wav"
Cohesion: 0.11
Nodes (17): Task 4: Word alignment, align_words(), _model(), _norm(), estimate_word_times(), kokoro_engine(), syllables(), TTS (+9 more)

### Community 22 - "Orchestrator"
Cohesion: 0.12
Nodes (11): main(), Orchestrator, orch(), produced(), env(), test_job_retry_backoff_and_stale_recovery(), test_paused_worker_does_not_produce(), test_script_edit_revalidates_and_requeues() (+3 more)

### Community 23 - "numpy"
Cohesion: 0.13
Nodes (25): Task 11: Audio mix, loudness(), film_cues(), film_mix(), Line, ShotTime, _add(), _adsr() (+17 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.05
Nodes (26): create_app(), add_account(), analytics_manual(), approve(), calendar(), creator_info(), edit_character(), edit_script() (+18 more)

### Community 26 - "build_shot.py"
Cohesion: 0.08
Nodes (19): Task 7: Character rig and animation (Blender), Task 8: Camera, lighting and effects (Blender), main(), render(), add_shake(), bounds(), face_y(), head_frame() (+11 more)

### Community 28 - "TikTokClient"
Cohesion: 0.13
Nodes (5): chunk_plan(), TikTokClient, total_chunks(), test_authorize_url_and_error_mapping(), test_chunk_plan_follows_tiktok_rules()

### Community 29 - "Deal"
Cohesion: 0.11
Nodes (22): Chain, chain_for_osm(), detect_chains(), build(), is_store_deal(), categorize(), enrich(), find_prices() (+14 more)

### Community 30 - "cinematic.py"
Cohesion: 0.06
Nodes (50): Task 2: Sets, props, shots, lighting, transitions, captions, _ambient(), blurred_set(), _camera(), captions(), clock(), _clock_face(), _count_up() (+42 more)

### Community 31 - "api.py"
Cohesion: 0.13
Nodes (8): costs(), integrations(), overview(), _has(), _has_espeak(), project_cost(), report(), test_cost_tracking_and_tts_cache()

### Community 32 - "Http"
Cohesion: 0.15
Nodes (6): Http, feed_name(), Sources, run(), SourceStatus, test_fetch_all_reports_status_and_dedupes()

### Community 33 - "studio/pipeline.py"
Cohesion: 0.12
Nodes (4): AnalyticsManager, analytics(), expires_from(), TikTokError

### Community 34 - "memebot/config.py"
Cohesion: 0.15
Nodes (11): Config, SafetyConfig, evaluate_report(), RugCheck, SafetyVerdict, make_bot(), Market, raw_pair() (+3 more)

### Community 35 - "DB"
Cohesion: 0.10
Nodes (8): DB, _decode(), _encode(), LLM, LLMError, make_llm(), settings(), db()

### Community 36 - "Renderer"
Cohesion: 0.15
Nodes (4): ease_out_back(), font(), spring(), Renderer

### Community 37 - "Review Focus"
Cohesion: 0.29
Nodes (6): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 3: Character sheet, Task 5: QA, Task 6: Ops

### Community 38 - "pytest"
Cohesion: 0.14
Nodes (25): Draft: Clip Factory render worker prompt for blocky 3D films, Known risks, Owner decision, 2026-12-14, Owner decisions needed before applying, Proposed prompt, FilmScript, lock_series(), deep() (+17 more)

### Community 39 - "offline.py"
Cohesion: 0.33
Nodes (7): match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short(), _title_for()

### Community 40 - "studio/models.py"
Cohesion: 0.18
Nodes (9): BrandKit, Concept, ConceptBatch, _known(), _or(), QAReport, SceneTiming, SetSpec (+1 more)

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "test_sources_geo.py"
Cohesion: 0.21
Nodes (13): export(), find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), Location, parse_reddit() (+5 more)

### Community 43 - "DealFinder"
Cohesion: 0.23
Nodes (4): DealFinder, Store, State, test_finder_end_to_end()

### Community 44 - "CharacterSpec"
Cohesion: 0.13
Nodes (13): project_dir(), Animator, build_plan(), _srt(), VideoEditor, _bts_collage(), _slot_label(), StoryDesigner (+5 more)

### Community 45 - "math"
Cohesion: 0.21
Nodes (8): face_toward(), build_monster(), _cracks(), _eyes(), build_set(), draw_particles(), _rect(), _star()

### Community 46 - "test_film_blender.py"
Cohesion: 0.06
Nodes (58): blender_python(), run_shot(), _works(), _encode(), _kit_hash(), render_shots(), shot_key(), _bpy() (+50 more)

### Community 47 - "math"
Cohesion: 0.21
Nodes (4): build_layers(), Camera, _gradient(), view()

### Community 49 - "canvas.py"
Cohesion: 0.13
Nodes (14): clamp(), _draw_lines(), draw_text_block(), ease_in_out(), ease_out_cubic(), fit_text(), font_path(), wrap() (+6 more)

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "hex_rgb"
Cohesion: 0.25
Nodes (12): char_preview(), hex_rgb(), shade(), _accessory(), _blob(), _dot_face(), _face(), _hair() (+4 more)

### Community 52 - "world3d.py"
Cohesion: 0.15
Nodes (9): mix(), base_sprite(), Cam, camera_path(), clip_near(), fog(), self_check(), world_for() (+1 more)

### Community 53 - "qa.py"
Cohesion: 0.15
Nodes (11): Task 13: Film QA, detect(), ffprobe(), flicker_jumps(), ModerationVerdict, open_ending(), QualityAssurance, story_ending() (+3 more)

### Community 54 - "studio/models.py"
Cohesion: 0.13
Nodes (13): classify_niche(), ContentStrategist, hook_score(), hook_types(), novelty(), _terms(), TrendResearcher, TrendItem (+5 more)

### Community 55 - "Progress"
Cohesion: 0.33
Nodes (5): Benchmarks (this container), Blocky film benchmark (2026-12-14), Cost levers in place, Next, Progress

### Community 63 - "Position"
Cohesion: 0.26
Nodes (4): Bot, Executor, Fill, Position

### Community 64 - "film/pipeline.py"
Cohesion: 0.29
Nodes (11): assemble(), _norm(), subtitles_ass(), _ts(), duration(), _clip(), _probe(), test_ass_has_one_event_per_word() (+3 more)

### Community 65 - "CharacterSpec"
Cohesion: 0.11
Nodes (34): Task 1: Story bible models, Task 4: Per-story cast + SFX + pacing prompt, Blocky Cinematic Story Pipeline Implementation Plan, Global Constraints, Builder's calls (settled after the builder check; owner may correct), Pipeline stages (each writes a checkpoint file; each can be re-run alone), ArtDirector, cast_spec() (+26 more)

### Community 66 - "blender/sets.py"
Cohesion: 0.26
Nodes (14): apartment(), bedroom(), _ceiling_lights(), control_room(), corridor(), _ground(), lab(), _pal() (+6 more)

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 69 - ".frames"
Cohesion: 0.33
Nodes (3): encode_frames(), _init_worker(), _render_block()

### Community 70 - "Review Focus"
Cohesion: 0.13
Nodes (12): Review Focus, Task 12: Assembly and subtitles, Task 14: `studio film` command (end to end), Task 15: Real benchmark and tuning, Task 16: Worker hand-off (owner approval needed), Task 1: Film script models, Task 2: Series cast store, Task 3: Shot timing (+4 more)

### Community 71 - "film/pipeline.py"
Cohesion: 0.17
Nodes (16): _jobs(), produce_film(), _safe(), _thumb(), _voice(), FakeRunner, FakeTTS, script() (+8 more)

### Community 72 - "check_film"
Cohesion: 0.21
Nodes (14): check_film(), _contact_sheet(), _loud_peak(), narration_length_ok(), _vdetect(), _by_name(), good(), test_black_second_fails() (+6 more)

### Community 73 - "JupiterExecutor"
Cohesion: 0.12
Nodes (10): ExecutionConfig, JupiterExecutor, PaperExecutor, Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot (+2 more)

### Community 74 - "Blocky cinematic story pipeline — design"
Cohesion: 0.12
Nodes (16): Anti-goals (failure even if it technically works), Approaches, Blocky cinematic story pipeline — design, Camera and lighting, Characters, Constraints, Decided by the owner, Design (+8 more)

### Community 76 - "time"
Cohesion: 0.42
Nodes (11): PublishingManager, connect(), _ready_project(), test_approve_without_tiktok_connection(), test_direct_post_end_to_end(), test_duplicate_upload_prevented(), test_inbox_upload_is_not_reported_as_published(), test_privacy_must_be_allowed_and_is_not_retried() (+3 more)

### Community 77 - "Accounts"
Cohesion: 0.21
Nodes (6): Accounts, NotConnected, disconnect(), tiktok_callback(), SecretBox, test_not_connected_is_reported()

### Community 78 - "toon.py"
Cohesion: 0.10
Nodes (19): place_characters(), _accessory(), animate(), build_character(), _face_material(), _face_plane(), _hair(), _key() (+11 more)

### Community 79 - "hashlib"
Cohesion: 0.21
Nodes (10): Task 10: Render driver with resume, face_png(), face_set(), _rgb(), h(), test_deterministic(), test_expressions_and_mouth_differ(), test_face_set_keys() (+2 more)

### Community 80 - "paper_frame"
Cohesion: 0.22
Nodes (7): _paper(), paper_frame(), _wrap(), rounded(), test_frame_labels_the_story_as_fiction(), test_paper_frame_has_title_box_and_warm_paper(), test_part_pill_only_when_given()

### Community 82 - "bot.py"
Cohesion: 0.16
Nodes (6): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge()

### Community 83 - "plan_shots"
Cohesion: 0.40
Nodes (8): plan_shots(), line(), test_clamp_min_drops_trailing_shots(), test_frames_snap_to_15fps(), test_gaps_between_lines_go_to_previous_shot(), test_overrun_rejected(), test_shots_tile_the_line_exactly(), test_total_pins_first_cut_to_zero_and_last_to_audio_end()

### Community 84 - "Production engine (2026-12-14)"
Cohesion: 0.50
Nodes (3): Production engine (2026-12-14), Production engine prompt, Render worker prompt

### Community 85 - "film/models.py"
Cohesion: 0.39
Nodes (5): CameraSpec, CharInShot, FilmSet, Monster, Shot

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 532 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **23 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CharacterSpec` connect `CharacterSpec` to `Renderer`, `Review Focus`, `pytest`, `studio/models.py`, `Blocky cinematic story pipeline — design`, `CharacterSpec`, `test_film_blender.py`, `hashlib`, `canvas.py`, `hex_rgb`, `film/models.py`, `studio/models.py`, `create_app`, `cinematic.py`, `api.py`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12923076923076923 - nodes in this community are weakly interconnected._
- **Why does `create_app()` connect `create_app` to `CharacterSpec`, `studio/pipeline.py`, `Accounts`, `Agent`, `hex_rgb`, `Orchestrator`, `studio/models.py`, `Settings`, `api.py`?**
  _High betweenness centrality (0.047) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `CharacterSpec` (e.g. with `Task 1: Story bible models` and `Global Constraints`) actually correct?**
  _`CharacterSpec` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12436974789915967 - nodes in this community are weakly interconnected._