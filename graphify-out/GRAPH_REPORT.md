# Graph Report - Claude-  (2026-12-26)

## Corpus Check
- 184 files · ~156,621 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1965 nodes · 5335 edges · 105 communities (76 shown, 29 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 377 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7de7a80e`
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
- PairSnapshot
- TikTokClient
- Deal
- cinematic.py
- render/sets.py
- Http
- world3d.py
- plan_shots
- DB
- Renderer
- hashlib
- pytest
- subprocess
- studio/models.py
- test
- bot.py
- finder.py
- base.py
- compositor.py
- test_film_blender.py
- test_film_faces.py
- CharacterSpec
- produce_script
- TikTok AI Studio
- hex_rgb
- studio/pipeline.py
- test_songstory.py
- agents/qa.py
- Progress
- install.sh script
- tiktok-studio
- test_units_and_api.py
- json
- canvas.py
- blender/sets.py
- Story bible + cinematic direction (design, approved 2026-12-03)
- World
- .execute
- paper_frame
- film/pipeline.py
- check_film
- executors.py
- Blocky cinematic story pipeline — design
- mindset/render.py
- time
- Accounts
- toon.py
- Context
- art.py
- .open_new_positions
- memebot — Solana memecoin scanner & trading bot
- songstory/render.py
- Production engine (2026-12-14)
- test_film_audio.py
- Review Focus
- Agent
- export.py
- film/models.py
- Monetization workflow (TikTok, Facebook Reels, YouTube Shorts)
- settings
- test_mindset.py
- studio/models.py
- SafetyConfig
- character_sheet
- Draft: Clip Factory render worker prompt for blocky 3D films
- .handler
- integrations
- songstory/models.py
- Mindset shorts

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
- `Global Constraints` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/models.py
- `Characters` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/specs/2026-12-14-blocky-cinematic-pipeline-design.md → tiktok_studio/studio/models.py
- `Task 3: Shot timing` --references--> `Line`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/models.py
- `Task 16: Worker hand-off (owner approval needed)` --references--> `FilmScript`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/models.py
- `Proposed prompt` --references--> `FilmScript`  [INFERRED]
  docs/superpowers/plans/2026-12-14-worker-prompt-draft.md → tiktok_studio/studio/film/models.py

## Import Cycles
- None detected.

## Communities (105 total, 29 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.17
Nodes (19): EntryConfig, ExitConfig, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap(), snap() (+11 more)

### Community 1 - "sources.py"
Cohesion: 0.08
Nodes (24): clean_text(), haversine_miles(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml() (+16 more)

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
Cohesion: 0.16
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

### Community 12 - "CLAUDE.md"
Cohesion: 0.50
Nodes (3): Channel playbook, Claude Code add-ons, graphify

### Community 20 - "box"
Cohesion: 0.15
Nodes (41): material(), bed(), bench(), bush(), cabinet(), car(), clock(), cloud() (+33 more)

### Community 21 - "read_wav"
Cohesion: 0.08
Nodes (21): Task 14: `studio film` command (end to end), Task 4: Word alignment, VoiceActor, align_words(), _model(), _norm(), _voice(), estimate_word_times() (+13 more)

### Community 22 - "Orchestrator"
Cohesion: 0.11
Nodes (12): ContentStrategist, gen_concepts(), main(), Orchestrator, test_full_offline_production(), test_job_retry_backoff_and_stale_recovery(), test_learned_weights_change_scores(), test_paused_worker_does_not_produce() (+4 more)

### Community 23 - "numpy"
Cohesion: 0.19
Nodes (17): Task 11: Audio mix, film_mix(), _add(), _adsr(), envelope(), generate_music(), _hat(), _kick() (+9 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.06
Nodes (25): create_app(), add_account(), analytics_manual(), approve(), calendar(), creator_info(), edit_character(), edit_script() (+17 more)

### Community 26 - "build_shot.py"
Cohesion: 0.07
Nodes (24): Task 7: Character rig and animation (Blender), Task 8: Camera, lighting and effects (Blender), face_toward(), main(), render(), add_shake(), bounds(), face_y() (+16 more)

### Community 27 - "PairSnapshot"
Cohesion: 0.14
Nodes (5): Executor, PaperExecutor, Fill, PairSnapshot, Position

### Community 28 - "TikTokClient"
Cohesion: 0.13
Nodes (5): chunk_plan(), TikTokClient, total_chunks(), test_authorize_url_and_error_mapping(), test_chunk_plan_follows_tiktok_rules()

### Community 29 - "Deal"
Cohesion: 0.13
Nodes (20): Chain, chain_for_osm(), detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Deal (+12 more)

### Community 30 - "cinematic.py"
Cohesion: 0.08
Nodes (46): Task 2: Sets, props, shots, lighting, transitions, captions, clamp(), ease_out_cubic(), spring(), is_blinking(), _ambient(), blurred_set(), _camera() (+38 more)

### Community 31 - "render/sets.py"
Cohesion: 0.24
Nodes (9): draw_prop(), draw_set(), dress_set(), glow(), grad(), mix(), palette(), rgb() (+1 more)

### Community 33 - "world3d.py"
Cohesion: 0.14
Nodes (8): base_sprite(), Cam, camera_path(), clip_near(), fog(), self_check(), world_for(), test_every_environment_has_a_world()

### Community 34 - "plan_shots"
Cohesion: 0.40
Nodes (8): plan_shots(), line(), test_clamp_min_drops_trailing_shots(), test_frames_snap_to_15fps(), test_gaps_between_lines_go_to_previous_shot(), test_overrun_rejected(), test_shots_tile_the_line_exactly(), test_total_pins_first_cut_to_zero_and_last_to_audio_end()

### Community 35 - "DB"
Cohesion: 0.15
Nodes (7): costs(), project_cost(), report(), DB, _decode(), _encode(), test_cost_tracking_and_tts_cache()

### Community 36 - "Renderer"
Cohesion: 0.13
Nodes (11): project_dir(), _bts_collage(), _slot_label(), StoryDesigner, video(), ease_out_back(), font(), Renderer (+3 more)

### Community 37 - "hashlib"
Cohesion: 0.28
Nodes (15): shot_key(), FakeRunner, jobs(), run(), test_all_jobs_produce_clips(), test_clip_keeps_the_job_frame_size(), test_clip_without_meta_is_rerendered(), test_failed_shot_retried_alone() (+7 more)

### Community 38 - "pytest"
Cohesion: 0.22
Nodes (20): FilmScript, lock_series(), deep(), test_old_characterspec_still_valid(), test_parts_bounds(), test_shot_count_bounds(), test_style_defaults_to_blocky_and_accepts_toon(), test_unknown_character_rejected() (+12 more)

### Community 39 - "subprocess"
Cohesion: 0.29
Nodes (11): assemble(), _norm(), subtitles_ass(), _ts(), duration(), _clip(), _probe(), test_ass_has_one_event_per_word() (+3 more)

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "bot.py"
Cohesion: 0.13
Nodes (14): Bot, _build(), cmd_run(), cmd_scan(), main(), Config, load_config(), _merge() (+6 more)

### Community 43 - "finder.py"
Cohesion: 0.16
Nodes (10): DealFinder, find_stores(), geocode(), overpass_query(), parse_overpass(), Location, Store, State (+2 more)

### Community 44 - "base.py"
Cohesion: 0.15
Nodes (3): LLM, LLMError, make_llm()

### Community 45 - "compositor.py"
Cohesion: 0.12
Nodes (8): encode_frames(), _init_worker(), _render_block(), build_layers(), Camera, _gradient(), view(), test_flicker_detector()

### Community 46 - "test_film_blender.py"
Cohesion: 0.08
Nodes (43): blender_python(), run_shot(), _bpy(), cam_job(), char_job(), dark_fraction(), job(), mean() (+35 more)

### Community 47 - "test_film_faces.py"
Cohesion: 0.23
Nodes (10): Task 10: Render driver with resume, face_png(), face_set(), _rgb(), h(), test_deterministic(), test_expressions_and_mouth_differ(), test_face_set_keys() (+2 more)

### Community 48 - "CharacterSpec"
Cohesion: 0.13
Nodes (32): Task 1: Story bible models, Task 4: Per-story cast + SFX + pacing prompt, Pipeline stages (each writes a checkpoint file; each can be re-run alone), ArtDirector, cast_spec(), repair_bible(), Scriptwriter, bible_problems() (+24 more)

### Community 49 - "produce_script"
Cohesion: 0.14
Nodes (11): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 3: Character sheet, Task 5: QA, Task 6: Ops, Blocky Cinematic Story Pipeline Implementation Plan, Global Constraints (+3 more)

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "hex_rgb"
Cohesion: 0.18
Nodes (16): char_preview(), hex_rgb(), shade(), _accessory(), arm_angles(), _blob(), _dot_face(), _face() (+8 more)

### Community 52 - "studio/pipeline.py"
Cohesion: 0.12
Nodes (4): NotConnected, expires_from(), TikTokError, test_not_connected_is_reported()

### Community 53 - "test_songstory.py"
Cohesion: 0.13
Nodes (20): active_word(), chunks(), arm_angles(), mouth_level(), _caption(), qa_checks(), _story(), test_active_word_follows_speech() (+12 more)

### Community 54 - "agents/qa.py"
Cohesion: 0.20
Nodes (10): Task 13: Film QA, detect(), ffprobe(), flicker_jumps(), loudness(), ModerationVerdict, open_ending(), QualityAssurance (+2 more)

### Community 55 - "Progress"
Cohesion: 0.33
Nodes (5): Benchmarks (this container), Blocky film benchmark (2026-12-14), Cost levers in place, Next, Progress

### Community 63 - "test_units_and_api.py"
Cohesion: 0.16
Nodes (10): classify_niche(), hook_score(), hook_types(), novelty(), _terms(), TrendResearcher, TrendItem, test_character_sprites_render_and_cache() (+2 more)

### Community 64 - "json"
Cohesion: 0.13
Nodes (8): build_plan(), _works(), _encode(), _kit_hash(), render_shots(), _jobs(), _safe(), _thumb()

### Community 65 - "canvas.py"
Cohesion: 0.15
Nodes (7): _draw_lines(), draw_text_block(), ease_in_out(), fit_text(), font_path(), wrap(), camera()

### Community 66 - "blender/sets.py"
Cohesion: 0.26
Nodes (14): apartment(), bedroom(), _ceiling_lights(), control_room(), corridor(), _ground(), lab(), _pal() (+6 more)

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 70 - "paper_frame"
Cohesion: 0.23
Nodes (7): _paper(), paper_frame(), _wrap(), rounded(), test_frame_labels_the_story_as_fiction(), test_paper_frame_has_title_box_and_warm_paper(), test_part_pill_only_when_given()

### Community 71 - "film/pipeline.py"
Cohesion: 0.25
Nodes (12): produce_film(), FakeRunner, FakeTTS, script(), test_blocky_jobs_unchanged(), runner(), test_deadline_then_resume(), test_full_film_passes_qa() (+4 more)

### Community 72 - "check_film"
Cohesion: 0.21
Nodes (14): check_film(), _contact_sheet(), _loud_peak(), narration_length_ok(), _vdetect(), _by_name(), good(), test_black_second_fails() (+6 more)

### Community 73 - "executors.py"
Cohesion: 0.16
Nodes (3): ExecutionConfig, JupiterExecutor, test_buy_signs_and_sends()

### Community 74 - "Blocky cinematic story pipeline — design"
Cohesion: 0.12
Nodes (16): Anti-goals (failure even if it technically works), Approaches, Blocky cinematic story pipeline — design, Camera and lighting, Characters, Constraints, Decided by the owner, Design (+8 more)

### Community 75 - "mindset/render.py"
Cohesion: 0.17
Nodes (20): _angles(), draw_figure(), glow_figure(), skeleton(), MindsetShort, backdrop(), _crowd(), draw_frame() (+12 more)

### Community 76 - "time"
Cohesion: 0.42
Nodes (11): PublishingManager, connect(), _ready_project(), test_approve_without_tiktok_connection(), test_direct_post_end_to_end(), test_duplicate_upload_prevented(), test_inbox_upload_is_not_reported_as_published(), test_privacy_must_be_allowed_and_is_not_retried() (+3 more)

### Community 77 - "Accounts"
Cohesion: 0.21
Nodes (4): Accounts, disconnect(), tiktok_callback(), SecretBox

### Community 78 - "toon.py"
Cohesion: 0.10
Nodes (20): add_extras(), place_characters(), _accessory(), animate(), build_character(), _face_material(), _face_plane(), _hair() (+12 more)

### Community 79 - "Context"
Cohesion: 0.10
Nodes (10): Context, _load_dotenv(), Settings, fake_tiktok(), FakeTikTok, make_settings(), orch(), produced() (+2 more)

### Community 80 - "art.py"
Cohesion: 0.15
Nodes (19): _capsule(), _cel(), _char_sprite(), character(), _face(), _glow(), _grad(), _moon() (+11 more)

### Community 82 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 83 - "songstory/render.py"
Cohesion: 0.17
Nodes (16): scene(), chunk_at(), SongStory, kick_at(), beat_backdrop(), _crop(), draw_frame(), _encode() (+8 more)

### Community 84 - "Production engine (2026-12-14)"
Cohesion: 0.50
Nodes (3): Production engine (2026-12-14), Production engine prompt, Render worker prompt

### Community 85 - "test_film_audio.py"
Cohesion: 0.39
Nodes (6): film_cues(), Line, ShotTime, _shot(), test_cues_spread_over_shots_and_whoosh_on_set_change(), test_more_cues_than_shots_reuse_last_shot()

### Community 86 - "Review Focus"
Cohesion: 0.20
Nodes (10): Review Focus, Task 12: Assembly and subtitles, Task 15: Real benchmark and tuning, Task 16: Worker hand-off (owner approval needed), Task 1: Film script models, Task 2: Series cast store, Task 3: Shot timing, Task 5: Face textures (+2 more)

### Community 88 - "Agent"
Cohesion: 0.28
Nodes (3): Agent, AnalyticsManager, analytics()

### Community 89 - "export.py"
Cohesion: 0.33
Nodes (4): build(), export(), is_store_deal(), test_export_keeps_store_deals_only()

### Community 90 - "film/models.py"
Cohesion: 0.39
Nodes (5): CameraSpec, CharInShot, FilmSet, Monster, Shot

### Community 91 - "Monetization workflow (TikTok, Facebook Reels, YouTube Shorts)"
Cohesion: 0.29
Nodes (6): A's seven steps, and how this studio runs each one, Before applying (what the reviewer looks at), Channel playbook (TikTok, Facebook Reels, YouTube Shorts), Lanes, The daily loop (all three platforms), Thresholds (checked Dec 2026)

### Community 94 - "test_mindset.py"
Cohesion: 0.13
Nodes (14): Beat, qa_checks(), parse_shorts(), rising(), shorts(), _short(), test_first_beat_must_hook_with_a_foe_or_motion(), test_frame_renders_every_scene_and_foe() (+6 more)

### Community 95 - "studio/models.py"
Cohesion: 0.20
Nodes (12): match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short(), _title_for(), BrandKit (+4 more)

### Community 96 - "SafetyConfig"
Cohesion: 0.38
Nodes (4): SafetyConfig, evaluate_report(), SafetyVerdict, test_safety_verdicts()

### Community 97 - "character_sheet"
Cohesion: 0.29
Nodes (3): _srt(), VideoEditor, character_sheet()

### Community 98 - "Draft: Clip Factory render worker prompt for blocky 3D films"
Cohesion: 0.33
Nodes (5): Draft: Clip Factory render worker prompt for blocky 3D films, Known risks, Owner decision, 2026-12-14, Owner decisions needed before applying, Proposed prompt

### Community 101 - "integrations"
Cohesion: 0.67
Nodes (4): integrations(), overview(), _has(), _has_espeak()

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 570 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **29 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `DB`, `integrations`, `Accounts`, `Context`, `CharacterSpec`, `hex_rgb`, `studio/pipeline.py`, `Orchestrator`, `Agent`, `test_units_and_api.py`?**
  _High betweenness centrality (0.069) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0821256038647343 - nodes in this community are weakly interconnected._
- **Why does `CharacterSpec` connect `CharacterSpec` to `create_app`, `cinematic.py`, `Renderer`, `pytest`, `studio/models.py`, `compositor.py`, `test_film_blender.py`, `test_film_faces.py`, `produce_script`, `hex_rgb`, `studio/pipeline.py`, `test_units_and_api.py`, `json`, `canvas.py`, `Blocky cinematic story pipeline — design`, `Review Focus`, `film/models.py`, `studio/models.py`, `character_sheet`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `CharacterSpec` (e.g. with `Task 1: Story bible models` and `Global Constraints`) actually correct?**
  _`CharacterSpec` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.125 - nodes in this community are weakly interconnected._