# Graph Report - Claude-  (2026-12-14)

## Corpus Check
- 137 files · ~108,650 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1708 nodes · 4563 edges · 86 communities (62 shown, 24 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 349 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6b4841a9`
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
- world3d.py
- numpy
- Orchestrator
- sprite
- studio/web/app.js
- create_app
- box
- Bot
- TikTokClient
- Deal
- cinematic.py
- sets.py
- Http
- publishing.py
- draw_text_block
- DB
- Renderer
- test_units_and_api.py
- FilmScript
- test_story_bible.py
- studio/models.py
- test
- api.py
- DealFinder
- CharacterSpec
- Position
- test_film_blender.py
- numpy
- .create
- JupiterExecutor
- TikTok AI Studio
- bot.py
- compositor.py
- qa.py
- studio/models.py
- Progress
- install.sh script
- tiktok-studio
- bot.py
- film/pipeline.py
- Script
- json
- Story bible + cinematic direction (design, approved 2026-12-03)
- World
- base.py
- memebot/cli.py
- test_film_audio.py
- check_film
- pathlib
- Blocky cinematic story pipeline — design
- film/pipeline.py
- time
- Accounts
- test_film_series.py
- Review Focus
- report
- .frames
- AnalyticsManager
- Draft: Clip Factory render worker prompt for blocky 3D films
- .structured
- Context

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 77 edges
2. `CharacterSpec` - 52 edges
3. `Renderer` - 43 edges
4. `Script` - 43 edges
5. `Orchestrator` - 41 edges
6. `box()` - 37 edges
7. `Deal` - 34 edges
8. `DB` - 28 edges
9. `hex_rgb()` - 28 edges
10. `solid()` - 28 edges

## Surprising Connections (you probably didn't know these)
- `Task 16: Worker hand-off (owner approval needed)` --references--> `FilmScript`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/models.py
- `Proposed prompt` --references--> `FilmScript`  [INFERRED]
  docs/superpowers/plans/2026-12-14-worker-prompt-draft.md → tiktok_studio/studio/film/models.py
- `Characters` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/specs/2026-12-14-blocky-cinematic-pipeline-design.md → tiktok_studio/studio/models.py
- `Task 3: Shot timing` --references--> `Line`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/models.py
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `test_captions_inside_safe_area()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/tests/test_story_bible.py

## Import Cycles
- None detected.

## Communities (86 total, 24 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.32
Nodes (14): ExitConfig, exit_signal(), ExitSignal, make_snap(), snap(), pos(), test_hold_when_nothing_triggers(), test_liquidity_collapse_exits_first() (+6 more)

### Community 1 - "sources.py"
Cohesion: 0.08
Nodes (26): export(), clean_text(), haversine_miles(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit() (+18 more)

### Community 2 - "Portfolio"
Cohesion: 0.18
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.14
Nodes (19): Config, load_config(), _load_file(), rank_deals(), fake_http(), deal(), test_category_filter(), test_env_overrides() (+11 more)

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

### Community 20 - "world3d.py"
Cohesion: 0.22
Nodes (5): Cam, clip_near(), self_check(), world_for(), test_every_environment_has_a_world()

### Community 21 - "numpy"
Cohesion: 0.09
Nodes (20): Task 14: `studio film` command (end to end), Task 4: Word alignment, align_words(), _model(), _norm(), estimate_word_times(), kokoro_engine(), syllables() (+12 more)

### Community 22 - "Orchestrator"
Cohesion: 0.10
Nodes (10): main(), Orchestrator, fake_tiktok(), FakeTikTok, orch(), produced(), test_job_retry_backoff_and_stale_recovery(), test_paused_worker_does_not_produce() (+2 more)

### Community 23 - "sprite"
Cohesion: 0.33
Nodes (4): char_preview(), sprite(), base_sprite(), test_character_sprites_render_and_cache()

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.05
Nodes (26): create_app(), add_account(), analytics_manual(), approve(), calendar(), creator_info(), edit_character(), edit_script() (+18 more)

### Community 26 - "box"
Cohesion: 0.05
Nodes (66): Task 7: Character rig and animation (Blender), Task 8: Camera, lighting and effects (Blender), face_toward(), main(), place_characters(), render(), add_shake(), bounds() (+58 more)

### Community 28 - "TikTokClient"
Cohesion: 0.13
Nodes (3): TikTokClient, TikTokError, test_authorize_url_and_error_mapping()

### Community 29 - "Deal"
Cohesion: 0.11
Nodes (22): Chain, chain_for_osm(), detect_chains(), build(), is_store_deal(), categorize(), enrich(), find_prices() (+14 more)

### Community 30 - "cinematic.py"
Cohesion: 0.08
Nodes (39): spring(), is_blinking(), mouth_level(), _ambient(), blurred_set(), _camera(), captions(), clock() (+31 more)

### Community 31 - "sets.py"
Cohesion: 0.14
Nodes (14): Task 2: Sets, props, shots, lighting, transitions, captions, _glow(), _grad(), _set_base(), set_image(), draw_prop(), draw_set(), dress_set() (+6 more)

### Community 33 - "publishing.py"
Cohesion: 0.12
Nodes (5): chunk_plan(), expires_from(), total_chunks(), SecretBox, test_chunk_plan_follows_tiktok_rules()

### Community 34 - "draw_text_block"
Cohesion: 0.29
Nodes (4): _draw_lines(), draw_text_block(), fit_text(), wrap()

### Community 35 - "DB"
Cohesion: 0.21
Nodes (4): DB, _encode(), LLM, make_llm()

### Community 36 - "Renderer"
Cohesion: 0.13
Nodes (8): clamp(), ease_in_out(), ease_out_back(), ease_out_cubic(), font(), font_path(), _insert_phone(), Renderer

### Community 37 - "test_units_and_api.py"
Cohesion: 0.18
Nodes (10): ContentStrategist, hook_score(), hook_types(), novelty(), _terms(), test_full_offline_production(), test_learned_weights_change_scores(), test_plan_fills_future_slots_once() (+2 more)

### Community 38 - "FilmScript"
Cohesion: 0.33
Nodes (10): FilmScript, deep(), test_old_characterspec_still_valid(), test_parts_bounds(), test_shot_count_bounds(), test_unknown_character_rejected(), test_unknown_look_at_and_subject_rejected(), test_unknown_monster_rejected() (+2 more)

### Community 39 - "test_story_bible.py"
Cohesion: 0.24
Nodes (11): _bible_renderer(), test_captions_inside_safe_area(), test_every_set_kind_shot_and_transition_renders(), test_first_frame_is_not_faded_in(), test_horror_look_is_dark_desaturated_and_alive(), test_like_subscribe_popup_in_last_seconds_only(), test_missing_set_id_falls_back(), test_new_sfx_kinds_are_audible() (+3 more)

### Community 40 - "studio/models.py"
Cohesion: 0.22
Nodes (6): _known(), _or(), Scene, test_bible_problems_name_each_gap(), test_only_the_last_part_must_resolve(), test_no_two_identical_wide_shots_in_a_row()

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "api.py"
Cohesion: 0.22
Nodes (4): integrations(), overview(), _has(), _has_espeak()

### Community 43 - "DealFinder"
Cohesion: 0.14
Nodes (12): DealFinder, _matches_any(), score_deal(), find_stores(), geocode(), overpass_query(), parse_overpass(), Location (+4 more)

### Community 44 - "CharacterSpec"
Cohesion: 0.09
Nodes (21): Blocky Cinematic Story Pipeline Implementation Plan, Global Constraints, Agent, project_dir(), Animator, build_plan(), _srt(), VideoEditor (+13 more)

### Community 45 - "Position"
Cohesion: 0.15
Nodes (10): Executor, PaperExecutor, Fill, Position, Going live (only after paper results convince you), How it works, Layout, Limitations (+2 more)

### Community 46 - "test_film_blender.py"
Cohesion: 0.09
Nodes (35): Task 10: Render driver with resume, blender_python(), run_shot(), face_png(), face_set(), _rgb(), cam_job(), char_job() (+27 more)

### Community 47 - "numpy"
Cohesion: 0.21
Nodes (16): Task 11: Audio mix, Pipeline stages (each writes a checkpoint file; each can be re-run alone), _add(), _adsr(), envelope(), generate_music(), _hat(), _kick() (+8 more)

### Community 48 - ".create"
Cohesion: 0.18
Nodes (8): _load_dotenv(), Settings, make_settings(), env(), test_new_set_or_shot_is_not_a_repeated_wide_shot(), test_opening_scene_is_never_a_static_card(), test_story_cast_replaces_recurring_hosts(), test_produce_presets_and_named_voice()

### Community 49 - "JupiterExecutor"
Cohesion: 0.16
Nodes (3): ExecutionConfig, JupiterExecutor, test_buy_signs_and_sends()

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "bot.py"
Cohesion: 0.15
Nodes (7): Candidate, EntryConfig, PairSnapshot, entry_rejection(), momentum_score(), test_entry_filters_reject(), test_good_pair_passes()

### Community 52 - "compositor.py"
Cohesion: 0.11
Nodes (21): hex_rgb(), mix(), rounded(), shade(), _accessory(), arm_angles(), _blob(), _dot_face() (+13 more)

### Community 53 - "qa.py"
Cohesion: 0.16
Nodes (13): Task 13: Film QA, bible_problems(), detect(), ffprobe(), flicker_jumps(), loudness(), ModerationVerdict, open_ending() (+5 more)

### Community 54 - "studio/models.py"
Cohesion: 0.14
Nodes (15): match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short(), _title_for(), classify_niche() (+7 more)

### Community 55 - "Progress"
Cohesion: 0.40
Nodes (4): Benchmarks (this container), Cost levers in place, Next, Progress

### Community 63 - "bot.py"
Cohesion: 0.15
Nodes (11): Config, SafetyConfig, evaluate_report(), RugCheck, SafetyVerdict, make_bot(), Market, raw_pair() (+3 more)

### Community 64 - "film/pipeline.py"
Cohesion: 0.29
Nodes (9): assemble(), _norm(), subtitles_ass(), _ts(), duration(), _clip(), _probe(), test_ass_has_one_event_per_word() (+1 more)

### Community 65 - "Script"
Cohesion: 0.13
Nodes (20): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 1: Story bible models, Task 3: Character sheet, Task 4: Per-story cast + SFX + pacing prompt, Task 5: QA, Task 6: Ops (+12 more)

### Community 66 - "json"
Cohesion: 0.23
Nodes (14): _encode(), render_shots(), shot_key(), FakeRunner, jobs(), run(), test_all_jobs_produce_clips(), test_failed_shot_retried_alone() (+6 more)

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 69 - "base.py"
Cohesion: 0.16
Nodes (5): CameraSpec, CharInShot, FilmSet, Monster, Shot

### Community 70 - "memebot/cli.py"
Cohesion: 0.24
Nodes (6): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge()

### Community 71 - "test_film_audio.py"
Cohesion: 0.22
Nodes (14): film_cues(), Line, plan_shots(), ShotTime, _shot(), test_cues_spread_over_shots_and_whoosh_on_set_change(), test_film_mix_hits_minus_14_lufs(), test_more_cues_than_shots_reuse_last_shot() (+6 more)

### Community 72 - "check_film"
Cohesion: 0.29
Nodes (11): check_film(), narration_length_ok(), _by_name(), good(), test_black_second_fails(), test_failed_or_pending_shots_fail(), test_good_video_passes(), test_narration_length_bounds() (+3 more)

### Community 74 - "Blocky cinematic story pipeline — design"
Cohesion: 0.12
Nodes (16): Anti-goals (failure even if it technically works), Approaches, Blocky cinematic story pipeline — design, Camera and lighting, Characters, Constraints, Decided by the owner, Design (+8 more)

### Community 75 - "film/pipeline.py"
Cohesion: 0.20
Nodes (12): film_mix(), _jobs(), produce_film(), _safe(), _thumb(), _voice(), FakeRunner, script() (+4 more)

### Community 76 - "time"
Cohesion: 0.42
Nodes (11): PublishingManager, connect(), _ready_project(), test_approve_without_tiktok_connection(), test_direct_post_end_to_end(), test_duplicate_upload_prevented(), test_inbox_upload_is_not_reported_as_published(), test_privacy_must_be_allowed_and_is_not_retried() (+3 more)

### Community 77 - "Accounts"
Cohesion: 0.31
Nodes (5): Accounts, NotConnected, disconnect(), tiktok_callback(), test_not_connected_is_reported()

### Community 78 - "test_film_series.py"
Cohesion: 0.31
Nodes (8): lock_series(), db(), script(), test_no_series_is_noop(), test_part1_stores_and_part2_identical_passes(), test_part2_dropping_a_set_rejected(), test_part2_recolouring_a_character_rejected(), test_part2_without_part1_rejected()

### Community 79 - "Review Focus"
Cohesion: 0.20
Nodes (10): Review Focus, Task 12: Assembly and subtitles, Task 15: Real benchmark and tuning, Task 16: Worker hand-off (owner approval needed), Task 1: Film script models, Task 2: Series cast store, Task 3: Shot timing, Task 5: Face textures (+2 more)

### Community 80 - "report"
Cohesion: 0.27
Nodes (5): costs(), project_cost(), report(), _decode(), test_cost_tracking_and_tts_cache()

### Community 81 - ".frames"
Cohesion: 0.29
Nodes (4): encode_frames(), _init_worker(), _render_block(), test_flicker_detector()

### Community 83 - "Draft: Clip Factory render worker prompt for blocky 3D films"
Cohesion: 0.40
Nodes (4): Draft: Clip Factory render worker prompt for blocky 3D films, Known risks, Owner decisions needed before applying, Proposed prompt

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 506 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **24 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `Script`, `test_units_and_api.py`, `api.py`, `CharacterSpec`, `Accounts`, `.create`, `report`, `AnalyticsManager`, `Context`, `studio/models.py`, `sprite`, `Orchestrator`, `TikTokClient`?**
  _High betweenness centrality (0.070) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07712765957446809 - nodes in this community are weakly interconnected._
- **Why does `CharacterSpec` connect `CharacterSpec` to `Script`, `Renderer`, `base.py`, `FilmScript`, `test_story_bible.py`, `studio/models.py`, `test_units_and_api.py`, `Blocky cinematic story pipeline — design`, `api.py`, `test_film_blender.py`, `numpy`, `Review Focus`, `.create`, `compositor.py`, `studio/models.py`, `sprite`, `create_app`, `cinematic.py`?**
  _High betweenness centrality (0.054) - this node is a cross-community bridge._
- **Are the 14 inferred relationships involving `CharacterSpec` (e.g. with `Task 1: Story bible models` and `Global Constraints`) actually correct?**
  _`CharacterSpec` has 14 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14022988505747128 - nodes in this community are weakly interconnected._