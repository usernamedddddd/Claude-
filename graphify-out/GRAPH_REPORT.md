# Graph Report - Claude-  (2026-12-26)

## Corpus Check
- 182 files · ~154,405 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1945 nodes · 5311 edges · 94 communities (70 shown, 24 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 382 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3e3a57b9`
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
- test_units_and_api.py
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
- Renderer
- Script
- Review Focus
- TikTok AI Studio
- hex_rgb
- api.py
- render.py
- agents/qa.py
- Progress
- install.sh script
- tiktok-studio
- research.py
- json
- math
- blender/sets.py
- Story bible + cinematic direction (design, approved 2026-12-03)
- World
- pathlib
- test_film_audio.py
- film/pipeline.py
- check_film
- JupiterExecutor
- Blocky cinematic story pipeline — design
- mindset/render.py
- time
- Accounts
- toon.py
- Agent
- test_film_series.py
- memebot — Solana memecoin scanner & trading bot
- test_bot.py
- Production engine (2026-12-14)
- plan_shots
- Review Focus
- TrendResearcher
- film/models.py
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

## Communities (94 total, 24 thin omitted)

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
Cohesion: 0.13
Nodes (20): Config, load_config(), _load_file(), rank_deals(), fake_http(), deal(), test_category_filter(), test_cli_decode() (+12 more)

### Community 4 - "dealbot/web/app.js"
Cohesion: 0.06
Nodes (63): ago(), CAT, catFilter, directionsUrl(), esc(), fetchJson(), geocode(), init() (+55 more)

### Community 5 - "entry"
Cohesion: 0.04
Nodes (45): chain, entry, allowed_quote_symbols, max_age_minutes, max_liquidity_usd, max_market_cap_usd, max_price_change_m5_pct, min_age_minutes (+37 more)

### Community 6 - "dealbot/cli.py"
Cohesion: 0.16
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
Nodes (40): material(), bed(), bench(), bush(), cabinet(), car(), clock(), cloud() (+32 more)

### Community 21 - "read_wav"
Cohesion: 0.10
Nodes (16): Task 4: Word alignment, VoiceActor, align_words(), _model(), _norm(), estimate_word_times(), kokoro_engine(), syllables() (+8 more)

### Community 22 - "Orchestrator"
Cohesion: 0.09
Nodes (14): main(), Orchestrator, fake_tiktok(), FakeTikTok, make_settings(), orch(), produced(), env() (+6 more)

### Community 23 - "numpy"
Cohesion: 0.12
Nodes (20): Task 11: Audio mix, Pipeline stages (each writes a checkpoint file; each can be re-run alone), Mindset shorts, film_mix(), _add(), _adsr(), envelope(), generate_music() (+12 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.06
Nodes (18): create_app(), approve(), calendar(), edit_character(), edit_script(), get_settings(), media_url(), present() (+10 more)

### Community 26 - "build_shot.py"
Cohesion: 0.09
Nodes (19): Task 7: Character rig and animation (Blender), Task 8: Camera, lighting and effects (Blender), main(), render(), add_shake(), bounds(), face_y(), head_frame() (+11 more)

### Community 27 - ".open_new_positions"
Cohesion: 0.16
Nodes (3): Bot, Candidate, DexScreener

### Community 28 - "TikTokClient"
Cohesion: 0.14
Nodes (5): chunk_plan(), TikTokClient, total_chunks(), test_authorize_url_and_error_mapping(), test_chunk_plan_follows_tiktok_rules()

### Community 29 - "Deal"
Cohesion: 0.13
Nodes (20): Chain, chain_for_osm(), detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Deal (+12 more)

### Community 30 - "cinematic.py"
Cohesion: 0.09
Nodes (35): _ambient(), blurred_set(), _camera(), clock(), _clock_face(), _count_up(), _dashboard(), _figure() (+27 more)

### Community 31 - "render/sets.py"
Cohesion: 0.24
Nodes (9): draw_prop(), draw_set(), dress_set(), glow(), grad(), mix(), palette(), rgb() (+1 more)

### Community 32 - "Http"
Cohesion: 0.12
Nodes (9): build(), export(), is_store_deal(), Http, Sources, run(), SourceStatus, test_export_keeps_store_deals_only() (+1 more)

### Community 33 - "api.py"
Cohesion: 0.12
Nodes (3): expires_from(), TikTokError, SecretBox

### Community 34 - "test_units_and_api.py"
Cohesion: 0.11
Nodes (11): Blocky Cinematic Story Pipeline Implementation Plan, Global Constraints, Task 14: `studio film` command (end to end), Builder's calls (settled after the builder check; owner may correct), Context, Scriptwriter, produce_script(), _words_from_chars() (+3 more)

### Community 35 - "DB"
Cohesion: 0.10
Nodes (8): DB, _decode(), _encode(), LLM, LLMError, make_llm(), settings(), db()

### Community 36 - "Renderer"
Cohesion: 0.13
Nodes (14): clamp(), _draw_lines(), draw_text_block(), ease_out_back(), ease_out_cubic(), fit_text(), font(), font_path() (+6 more)

### Community 37 - "hashlib"
Cohesion: 0.28
Nodes (15): shot_key(), FakeRunner, jobs(), run(), test_all_jobs_produce_clips(), test_clip_keeps_the_job_frame_size(), test_clip_without_meta_is_rerendered(), test_failed_shot_retried_alone() (+7 more)

### Community 38 - "pytest"
Cohesion: 0.38
Nodes (11): FilmScript, deep(), test_old_characterspec_still_valid(), test_parts_bounds(), test_shot_count_bounds(), test_style_defaults_to_blocky_and_accepts_toon(), test_unknown_character_rejected(), test_unknown_look_at_and_subject_rejected() (+3 more)

### Community 39 - "subprocess"
Cohesion: 0.29
Nodes (11): assemble(), _norm(), subtitles_ass(), _ts(), duration(), _clip(), _probe(), test_ass_has_one_event_per_word() (+3 more)

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "bot.py"
Cohesion: 0.13
Nodes (11): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge(), SafetyConfig, evaluate_report() (+3 more)

### Community 43 - "finder.py"
Cohesion: 0.13
Nodes (14): DealFinder, _matches_any(), score_deal(), find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass() (+6 more)

### Community 45 - "compositor.py"
Cohesion: 0.15
Nodes (6): _init_worker(), _render_block(), build_layers(), Camera, _gradient(), view()

### Community 46 - "test_film_blender.py"
Cohesion: 0.05
Nodes (60): Task 10: Render driver with resume, blender_python(), run_shot(), _works(), face_png(), face_set(), _rgb(), _paper() (+52 more)

### Community 47 - "Renderer"
Cohesion: 0.15
Nodes (11): project_dir(), build_plan(), _bts_collage(), _slot_label(), StoryDesigner, video(), captions(), Renderer (+3 more)

### Community 48 - "Script"
Cohesion: 0.11
Nodes (36): Task 1: Story bible models, Task 2: Sets, props, shots, lighting, transitions, captions, Task 4: Per-story cast + SFX + pacing prompt, ArtDirector, cast_spec(), repair_bible(), bible_problems(), BrandKit (+28 more)

### Community 49 - "Review Focus"
Cohesion: 0.29
Nodes (6): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 3: Character sheet, Task 5: QA, Task 6: Ops

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "hex_rgb"
Cohesion: 0.20
Nodes (15): char_preview(), hex_rgb(), shade(), _accessory(), _blob(), _dot_face(), _face(), _hair() (+7 more)

### Community 52 - "api.py"
Cohesion: 0.17
Nodes (8): costs(), integrations(), overview(), _has(), _has_espeak(), project_cost(), report(), test_cost_tracking_and_tts_cache()

### Community 53 - "render.py"
Cohesion: 0.05
Nodes (59): ease_in_out(), _capsule(), _cel(), _char_sprite(), character(), _face(), _glow(), _grad() (+51 more)

### Community 54 - "agents/qa.py"
Cohesion: 0.10
Nodes (14): Task 13: Film QA, detect(), ffprobe(), flicker_jumps(), loudness(), ModerationVerdict, open_ending(), QualityAssurance (+6 more)

### Community 55 - "Progress"
Cohesion: 0.33
Nodes (5): Benchmarks (this container), Blocky film benchmark (2026-12-14), Cost levers in place, Next, Progress

### Community 63 - "research.py"
Cohesion: 0.16
Nodes (16): match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short(), _title_for(), ContentStrategist (+8 more)

### Community 64 - "json"
Cohesion: 0.16
Nodes (8): _encode(), _kit_hash(), render_shots(), _jobs(), produce_film(), _safe(), _thumb(), _voice()

### Community 65 - "math"
Cohesion: 0.25
Nodes (7): build_monster(), _cracks(), _eyes(), mountain(), draw_particles(), _rect(), _star()

### Community 66 - "blender/sets.py"
Cohesion: 0.26
Nodes (14): apartment(), bedroom(), _ceiling_lights(), control_room(), corridor(), _ground(), lab(), _pal() (+6 more)

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 68 - "World"
Cohesion: 0.11
Nodes (9): mix(), Cam, camera_path(), clip_near(), fog(), self_check(), World, world_for() (+1 more)

### Community 69 - "pathlib"
Cohesion: 0.13
Nodes (6): Animator, _srt(), VideoEditor, ImageGen, figure(), character_sheet()

### Community 70 - "test_film_audio.py"
Cohesion: 0.39
Nodes (6): film_cues(), Line, ShotTime, _shot(), test_cues_spread_over_shots_and_whoosh_on_set_change(), test_more_cues_than_shots_reuse_last_shot()

### Community 71 - "film/pipeline.py"
Cohesion: 0.24
Nodes (11): FakeRunner, FakeTTS, script(), test_blocky_jobs_unchanged(), runner(), test_deadline_then_resume(), test_full_film_passes_qa(), test_short_narration_fails_before_render() (+3 more)

### Community 72 - "check_film"
Cohesion: 0.21
Nodes (14): check_film(), _contact_sheet(), _loud_peak(), narration_length_ok(), _vdetect(), _by_name(), good(), test_black_second_fails() (+6 more)

### Community 73 - "JupiterExecutor"
Cohesion: 0.16
Nodes (8): ExecutionConfig, Executor, JupiterExecutor, PaperExecutor, Fill, PairSnapshot, Position, test_buy_signs_and_sends()

### Community 74 - "Blocky cinematic story pipeline — design"
Cohesion: 0.12
Nodes (16): Anti-goals (failure even if it technically works), Approaches, Blocky cinematic story pipeline — design, Camera and lighting, Characters, Constraints, Decided by the owner, Design (+8 more)

### Community 75 - "mindset/render.py"
Cohesion: 0.11
Nodes (29): _angles(), draw_figure(), glow_figure(), skeleton(), Beat, MindsetShort, backdrop(), _crowd() (+21 more)

### Community 76 - "time"
Cohesion: 0.42
Nodes (11): PublishingManager, connect(), _ready_project(), test_approve_without_tiktok_connection(), test_direct_post_end_to_end(), test_duplicate_upload_prevented(), test_inbox_upload_is_not_reported_as_published(), test_privacy_must_be_allowed_and_is_not_retried() (+3 more)

### Community 77 - "Accounts"
Cohesion: 0.17
Nodes (12): Accounts, NotConnected, add_account(), analytics_manual(), creator_info(), disconnect(), identity(), refresh_trends() (+4 more)

### Community 78 - "toon.py"
Cohesion: 0.08
Nodes (22): add_extras(), face_toward(), place_characters(), _accessory(), animate(), build_character(), _face_material(), _face_plane() (+14 more)

### Community 79 - "Agent"
Cohesion: 0.23
Nodes (3): Agent, AnalyticsManager, analytics()

### Community 80 - "test_film_series.py"
Cohesion: 0.44
Nodes (9): lock_series(), script(), test_no_series_is_noop(), test_part1_rerun_may_change_its_cast(), test_part1_stores_and_part2_identical_passes(), test_part2_dropping_a_set_rejected(), test_part2_recolouring_a_character_rejected(), test_part2_redefining_a_set_rejected() (+1 more)

### Community 82 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 83 - "test_bot.py"
Cohesion: 0.24
Nodes (6): Config, make_bot(), Market, raw_pair(), test_buys_safe_token_skips_unsafe_and_takes_profit(), test_liquidity_pull_triggers_exit()

### Community 84 - "Production engine (2026-12-14)"
Cohesion: 0.50
Nodes (3): Production engine (2026-12-14), Production engine prompt, Render worker prompt

### Community 85 - "plan_shots"
Cohesion: 0.40
Nodes (8): plan_shots(), line(), test_clamp_min_drops_trailing_shots(), test_frames_snap_to_15fps(), test_gaps_between_lines_go_to_previous_shot(), test_overrun_rejected(), test_shots_tile_the_line_exactly(), test_total_pins_first_cut_to_zero_and_last_to_audio_end()

### Community 86 - "Review Focus"
Cohesion: 0.20
Nodes (10): Review Focus, Task 12: Assembly and subtitles, Task 15: Real benchmark and tuning, Task 16: Worker hand-off (owner approval needed), Task 1: Film script models, Task 2: Series cast store, Task 3: Shot timing, Task 5: Face textures (+2 more)

### Community 89 - "TrendResearcher"
Cohesion: 0.36
Nodes (3): classify_niche(), TrendResearcher, TrendItem

### Community 90 - "film/models.py"
Cohesion: 0.39
Nodes (5): CameraSpec, CharInShot, FilmSet, Monster, Shot

### Community 91 - "Draft: Clip Factory render worker prompt for blocky 3D films"
Cohesion: 0.33
Nodes (5): Draft: Clip Factory render worker prompt for blocky 3D films, Known risks, Owner decision, 2026-12-14, Owner decisions needed before applying, Proposed prompt

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 560 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **24 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `api.py`, `test_units_and_api.py`, `studio/pipeline.py`, `Accounts`, `Agent`, `Script`, `hex_rgb`, `api.py`, `Orchestrator`, `TrendResearcher`, `research.py`?**
  _High betweenness centrality (0.053) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11586452762923351 - nodes in this community are weakly interconnected._
- **Why does `CharacterSpec` connect `Script` to `test_units_and_api.py`, `Renderer`, `pathlib`, `pytest`, `studio/models.py`, `Blocky cinematic story pipeline — design`, `compositor.py`, `test_film_blender.py`, `Renderer`, `hex_rgb`, `api.py`, `Review Focus`, `numpy`, `create_app`, `film/models.py`, `cinematic.py`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `CharacterSpec` (e.g. with `Task 1: Story bible models` and `Global Constraints`) actually correct?**
  _`CharacterSpec` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._