# Graph Report - Claude-  (2026-12-15)

## Corpus Check
- 143 files · ~120,200 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1787 nodes · 4773 edges · 85 communities (64 shown, 21 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 355 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `95bbe23e`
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
- memebot/config.py
- DB
- Renderer
- Review Focus
- pytest
- offline.py
- field_validator
- test
- test_film_driver.py
- DealFinder
- CharacterSpec
- memebot — Solana memecoin scanner & trading bot
- test_film_blender.py
- math
- Context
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
- rig.py
- film/pipeline.py
- check_film
- JupiterExecutor
- Blocky cinematic story pipeline — design
- test_film_audio.py
- time
- Accounts
- toon.py
- hashlib
- paper_frame
- Agent
- memebot/cli.py
- AnalyticsManager
- Production engine (2026-12-14)

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 77 edges
2. `CharacterSpec` - 51 edges
3. `Renderer` - 43 edges
4. `Script` - 43 edges
5. `Orchestrator` - 41 edges
6. `box()` - 41 edges
7. `Deal` - 34 edges
8. `solid()` - 34 edges
9. `run_shot()` - 34 edges
10. `produce_film()` - 30 edges

## Surprising Connections (you probably didn't know these)
- `Characters` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/specs/2026-12-14-blocky-cinematic-pipeline-design.md → tiktok_studio/studio/models.py
- `Task 3: Shot timing` --references--> `Line`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/models.py
- `Task 6: Blender environment and shot runner` --references--> `run_shot()`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/blender_env.py
- `Task 8: Camera, lighting and effects (Blender)` --references--> `face_y()`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/blender/camera.py
- `Pipeline stages (each writes a checkpoint file; each can be re-run alone)` --references--> `TTS`  [INFERRED]
  docs/superpowers/specs/2026-12-14-blocky-cinematic-pipeline-design.md → tiktok_studio/studio/integrations/tts.py

## Import Cycles
- None detected.

## Communities (85 total, 21 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.22
Nodes (18): EntryConfig, ExitConfig, exit_signal(), ExitSignal, momentum_score(), make_snap(), snap(), pos() (+10 more)

### Community 1 - "sources.py"
Cohesion: 0.10
Nodes (20): clean_text(), haversine_miles(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml() (+12 more)

### Community 2 - "Portfolio"
Cohesion: 0.22
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.12
Nodes (22): Config, load_config(), _load_file(), _matches_any(), rank_deals(), score_deal(), fake_http(), deal() (+14 more)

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
Cohesion: 0.24
Nodes (24): material(), bed(), cabinet(), cloud(), console(), crate(), desk(), door() (+16 more)

### Community 21 - "read_wav"
Cohesion: 0.08
Nodes (21): Task 14: `studio film` command (end to end), Task 4: Word alignment, align_words(), _model(), _norm(), _voice(), estimate_word_times(), kokoro_engine() (+13 more)

### Community 22 - "Orchestrator"
Cohesion: 0.13
Nodes (9): main(), Orchestrator, test_full_offline_production(), test_job_retry_backoff_and_stale_recovery(), test_paused_worker_does_not_produce(), test_plan_fills_future_slots_once(), test_research_and_strategy_offline(), test_script_edit_revalidates_and_requeues() (+1 more)

### Community 23 - "numpy"
Cohesion: 0.22
Nodes (15): Task 11: Audio mix, _add(), _adsr(), envelope(), generate_music(), _hat(), _kick(), _lowpass() (+7 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.05
Nodes (31): create_app(), add_account(), analytics_manual(), approve(), calendar(), costs(), creator_info(), edit_character() (+23 more)

### Community 26 - "build_shot.py"
Cohesion: 0.08
Nodes (20): Task 8: Camera, lighting and effects (Blender), main(), render(), add_shake(), bounds(), face_y(), head_frame(), head_point() (+12 more)

### Community 27 - "Bot"
Cohesion: 0.14
Nodes (4): Candidate, DexScreener, PairSnapshot, entry_rejection()

### Community 29 - "Deal"
Cohesion: 0.13
Nodes (20): Chain, chain_for_osm(), detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Deal (+12 more)

### Community 30 - "cinematic.py"
Cohesion: 0.08
Nodes (40): Task 2: Sets, props, shots, lighting, transitions, captions, arm_angles(), is_blinking(), _ambient(), blurred_set(), _camera(), clock(), _clock_face() (+32 more)

### Community 31 - "sets.py"
Cohesion: 0.24
Nodes (9): draw_prop(), draw_set(), dress_set(), glow(), grad(), mix(), palette(), rgb() (+1 more)

### Community 32 - "Http"
Cohesion: 0.13
Nodes (9): build(), export(), is_store_deal(), Http, Sources, run(), SourceStatus, test_export_keeps_store_deals_only() (+1 more)

### Community 33 - "studio/pipeline.py"
Cohesion: 0.10
Nodes (6): chunk_plan(), expires_from(), TikTokError, total_chunks(), SecretBox, test_chunk_plan_follows_tiktok_rules()

### Community 34 - "memebot/config.py"
Cohesion: 0.13
Nodes (11): Config, SafetyConfig, evaluate_report(), RugCheck, SafetyVerdict, make_bot(), Market, raw_pair() (+3 more)

### Community 35 - "DB"
Cohesion: 0.08
Nodes (11): project_cost(), report(), DB, _decode(), _encode(), LLM, LLMError, make_llm() (+3 more)

### Community 36 - "Renderer"
Cohesion: 0.15
Nodes (5): ease_out_back(), font(), spring(), captions(), Renderer

### Community 37 - "Review Focus"
Cohesion: 0.29
Nodes (6): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 3: Character sheet, Task 5: QA, Task 6: Ops

### Community 38 - "pytest"
Cohesion: 0.06
Nodes (58): Review Focus, Task 12: Assembly and subtitles, Task 15: Real benchmark and tuning, Task 16: Worker hand-off (owner approval needed), Task 1: Film script models, Task 2: Series cast store, Task 3: Shot timing, Task 5: Face textures (+50 more)

### Community 39 - "offline.py"
Cohesion: 0.20
Nodes (12): match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short(), _title_for(), BrandKit (+4 more)

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "test_film_driver.py"
Cohesion: 0.28
Nodes (15): shot_key(), FakeRunner, jobs(), run(), test_all_jobs_produce_clips(), test_clip_keeps_the_job_frame_size(), test_clip_without_meta_is_rerendered(), test_failed_shot_retried_alone() (+7 more)

### Community 43 - "DealFinder"
Cohesion: 0.16
Nodes (10): DealFinder, find_stores(), geocode(), overpass_query(), parse_overpass(), Location, Store, State (+2 more)

### Community 44 - "CharacterSpec"
Cohesion: 0.10
Nodes (15): project_dir(), Animator, build_plan(), _srt(), VideoEditor, _bts_collage(), _slot_label(), StoryDesigner (+7 more)

### Community 45 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 46 - "test_film_blender.py"
Cohesion: 0.09
Nodes (39): blender_python(), run_shot(), _works(), _bpy(), cam_job(), char_job(), dark_fraction(), job() (+31 more)

### Community 47 - "math"
Cohesion: 0.17
Nodes (7): draw_particles(), _rect(), _star(), build_layers(), Camera, _gradient(), view()

### Community 48 - "Context"
Cohesion: 0.10
Nodes (10): Context, _load_dotenv(), Settings, fake_tiktok(), FakeTikTok, make_settings(), orch(), produced() (+2 more)

### Community 49 - "canvas.py"
Cohesion: 0.18
Nodes (11): clamp(), _draw_lines(), draw_text_block(), ease_in_out(), ease_out_cubic(), fit_text(), font_path(), wrap() (+3 more)

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "hex_rgb"
Cohesion: 0.25
Nodes (12): char_preview(), hex_rgb(), shade(), _accessory(), _blob(), _dot_face(), _face(), _hair() (+4 more)

### Community 52 - "world3d.py"
Cohesion: 0.15
Nodes (8): base_sprite(), Cam, camera_path(), clip_near(), fog(), self_check(), world_for(), test_every_environment_has_a_world()

### Community 53 - "qa.py"
Cohesion: 0.18
Nodes (11): Task 13: Film QA, detect(), ffprobe(), flicker_jumps(), loudness(), ModerationVerdict, open_ending(), QualityAssurance (+3 more)

### Community 54 - "studio/models.py"
Cohesion: 0.14
Nodes (8): ContentStrategist, hook_score(), hook_types(), novelty(), _terms(), test_learned_weights_change_scores(), test_character_sprites_render_and_cache(), test_hook_heuristics()

### Community 55 - "Progress"
Cohesion: 0.33
Nodes (5): Benchmarks (this container), Blocky film benchmark (2026-12-14), Cost levers in place, Next, Progress

### Community 63 - "Position"
Cohesion: 0.19
Nodes (3): Bot, Executor, Position

### Community 64 - "film/pipeline.py"
Cohesion: 0.29
Nodes (11): assemble(), _norm(), subtitles_ass(), _ts(), duration(), _clip(), _probe(), test_ass_has_one_event_per_word() (+3 more)

### Community 65 - "CharacterSpec"
Cohesion: 0.10
Nodes (36): Task 1: Story bible models, Task 4: Per-story cast + SFX + pacing prompt, Blocky Cinematic Story Pipeline Implementation Plan, Global Constraints, Builder's calls (settled after the builder check; owner may correct), Pipeline stages (each writes a checkpoint file; each can be re-run alone), ArtDirector, cast_spec() (+28 more)

### Community 66 - "blender/sets.py"
Cohesion: 0.26
Nodes (14): apartment(), bedroom(), _ceiling_lights(), control_room(), corridor(), _ground(), lab(), _pal() (+6 more)

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 69 - ".frames"
Cohesion: 0.29
Nodes (4): encode_frames(), _init_worker(), _render_block(), test_flicker_detector()

### Community 70 - "rig.py"
Cohesion: 0.17
Nodes (9): Task 7: Character rig and animation (Blender), _accessory(), build_character(), _face_material(), _face_plane(), _hair(), hex_rgb(), mesh_signature() (+1 more)

### Community 71 - "film/pipeline.py"
Cohesion: 0.25
Nodes (7): _encode(), _kit_hash(), render_shots(), _jobs(), produce_film(), _safe(), _thumb()

### Community 72 - "check_film"
Cohesion: 0.20
Nodes (14): check_film(), _contact_sheet(), _loud_peak(), narration_length_ok(), _vdetect(), _by_name(), good(), test_black_second_fails() (+6 more)

### Community 73 - "JupiterExecutor"
Cohesion: 0.11
Nodes (5): ExecutionConfig, JupiterExecutor, PaperExecutor, Fill, test_buy_signs_and_sends()

### Community 74 - "Blocky cinematic story pipeline — design"
Cohesion: 0.12
Nodes (16): Anti-goals (failure even if it technically works), Approaches, Blocky cinematic story pipeline — design, Camera and lighting, Characters, Constraints, Decided by the owner, Design (+8 more)

### Community 75 - "test_film_audio.py"
Cohesion: 0.35
Nodes (8): film_cues(), film_mix(), Line, ShotTime, _shot(), test_cues_spread_over_shots_and_whoosh_on_set_change(), test_film_mix_hits_minus_14_lufs(), test_more_cues_than_shots_reuse_last_shot()

### Community 76 - "time"
Cohesion: 0.42
Nodes (11): PublishingManager, connect(), _ready_project(), test_approve_without_tiktok_connection(), test_direct_post_end_to_end(), test_duplicate_upload_prevented(), test_inbox_upload_is_not_reported_as_published(), test_privacy_must_be_allowed_and_is_not_retried() (+3 more)

### Community 77 - "Accounts"
Cohesion: 0.31
Nodes (5): Accounts, NotConnected, disconnect(), tiktok_callback(), test_not_connected_is_reported()

### Community 78 - "toon.py"
Cohesion: 0.11
Nodes (14): face_toward(), place_characters(), animate(), _key(), safe(), animate(), build_character(), _hull() (+6 more)

### Community 79 - "hashlib"
Cohesion: 0.21
Nodes (10): Task 10: Render driver with resume, face_png(), face_set(), _rgb(), h(), test_deterministic(), test_expressions_and_mouth_differ(), test_face_set_keys() (+2 more)

### Community 80 - "paper_frame"
Cohesion: 0.23
Nodes (7): _paper(), paper_frame(), _wrap(), rounded(), test_frame_labels_the_story_as_fiction(), test_paper_frame_has_title_box_and_warm_paper(), test_part_pill_only_when_given()

### Community 81 - "Agent"
Cohesion: 0.20
Nodes (5): Agent, VoiceActor, classify_niche(), TrendResearcher, TrendItem

### Community 82 - "memebot/cli.py"
Cohesion: 0.29
Nodes (6): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge()

### Community 84 - "Production engine (2026-12-14)"
Cohesion: 0.50
Nodes (3): Production engine (2026-12-14), Production engine prompt, Render worker prompt

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 529 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `CharacterSpec`, `studio/pipeline.py`, `DB`, `Accounts`, `Context`, `Agent`, `AnalyticsManager`, `hex_rgb`, `studio/models.py`, `Orchestrator`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10084033613445378 - nodes in this community are weakly interconnected._
- **Why does `CharacterSpec` connect `CharacterSpec` to `Renderer`, `pytest`, `offline.py`, `field_validator`, `Blocky cinematic story pipeline — design`, `CharacterSpec`, `test_film_blender.py`, `hashlib`, `hex_rgb`, `studio/models.py`, `create_app`, `cinematic.py`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `CharacterSpec` (e.g. with `Task 1: Story bible models` and `Global Constraints`) actually correct?**
  _`CharacterSpec` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11942959001782531 - nodes in this community are weakly interconnected._