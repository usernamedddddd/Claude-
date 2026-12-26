# Graph Report - Claude-  (2026-12-26)

## Corpus Check
- 184 files · ~156,192 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1962 nodes · 5337 edges · 95 communities (70 shown, 25 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 384 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `34c62ccf`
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
- Position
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
- Review Focus
- TikTok AI Studio
- hex_rgb
- publishing.py
- songstory/render.py
- agents/qa.py
- Progress
- install.sh script
- tiktok-studio
- studio/pipeline.py
- json
- canvas.py
- blender/sets.py
- Story bible + cinematic direction (design, approved 2026-12-03)
- World
- pathlib
- paper_frame
- film/pipeline.py
- check_film
- executors.py
- Blocky cinematic story pipeline — design
- mindset/render.py
- time
- Accounts
- toon.py
- Agent
- memebot/cli.py
- PairSnapshot
- memebot — Solana memecoin scanner & trading bot
- Location
- Production engine (2026-12-14)
- test_film_audio.py
- Review Focus
- ctx
- export.py
- film/models.py
- Monetization workflow (TikTok, Facebook Reels, YouTube Shorts)
- settings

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
- `Global Constraints` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/models.py
- `Characters` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/specs/2026-12-14-blocky-cinematic-pipeline-design.md → tiktok_studio/studio/models.py
- `Task 8: Camera, lighting and effects (Blender)` --references--> `face_y()`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/blender/camera.py
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `test_captions_inside_safe_area()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/tests/test_story_bible.py

## Import Cycles
- None detected.

## Communities (95 total, 25 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.22
Nodes (18): EntryConfig, ExitConfig, exit_signal(), ExitSignal, momentum_score(), make_snap(), snap(), pos() (+10 more)

### Community 1 - "sources.py"
Cohesion: 0.11
Nodes (20): clean_text(), Deal, feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml() (+12 more)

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
Cohesion: 0.19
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
Cohesion: 0.08
Nodes (20): Task 4: Word alignment, align_words(), _model(), _norm(), _voice(), estimate_word_times(), kokoro_engine(), syllables() (+12 more)

### Community 22 - "Orchestrator"
Cohesion: 0.08
Nodes (15): main(), _load_dotenv(), Settings, Orchestrator, fake_tiktok(), FakeTikTok, make_settings(), orch() (+7 more)

### Community 23 - "numpy"
Cohesion: 0.22
Nodes (15): Task 11: Audio mix, _add(), _adsr(), envelope(), generate_music(), _hat(), _kick(), _lowpass() (+7 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.06
Nodes (22): create_app(), approve(), calendar(), edit_character(), edit_script(), get_settings(), integrations(), media_url() (+14 more)

### Community 26 - "build_shot.py"
Cohesion: 0.08
Nodes (22): Task 7: Character rig and animation (Blender), face_toward(), main(), render(), add_shake(), bounds(), face_y(), head_frame() (+14 more)

### Community 27 - "Position"
Cohesion: 0.19
Nodes (3): Bot, Executor, Position

### Community 29 - "Deal"
Cohesion: 0.16
Nodes (17): detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Location, _cents(), decode_price() (+9 more)

### Community 30 - "cinematic.py"
Cohesion: 0.09
Nodes (33): _ambient(), blurred_set(), _camera(), clock(), _clock_face(), _count_up(), _dashboard(), figure() (+25 more)

### Community 31 - "render/sets.py"
Cohesion: 0.16
Nodes (13): Task 2: Sets, props, shots, lighting, transitions, captions, _glow(), _grad(), _set_base(), draw_prop(), draw_set(), dress_set(), glow() (+5 more)

### Community 32 - "Http"
Cohesion: 0.25
Nodes (3): geocode(), Http, test_geocode_zip()

### Community 33 - "world3d.py"
Cohesion: 0.14
Nodes (9): mix(), base_sprite(), Cam, camera_path(), clip_near(), fog(), self_check(), world_for() (+1 more)

### Community 34 - "plan_shots"
Cohesion: 0.32
Nodes (8): plan_shots(), line(), test_clamp_min_drops_trailing_shots(), test_frames_snap_to_15fps(), test_gaps_between_lines_go_to_previous_shot(), test_overrun_rejected(), test_shots_tile_the_line_exactly(), test_total_pins_first_cut_to_zero_and_last_to_audio_end()

### Community 35 - "DB"
Cohesion: 0.14
Nodes (9): costs(), project_cost(), report(), DB, _decode(), _encode(), LLM, make_llm() (+1 more)

### Community 36 - "Renderer"
Cohesion: 0.15
Nodes (5): ease_out_back(), font(), spring(), captions(), Renderer

### Community 37 - "hashlib"
Cohesion: 0.28
Nodes (15): shot_key(), FakeRunner, jobs(), run(), test_all_jobs_produce_clips(), test_clip_keeps_the_job_frame_size(), test_clip_without_meta_is_rerendered(), test_failed_shot_retried_alone() (+7 more)

### Community 38 - "pytest"
Cohesion: 0.24
Nodes (18): lock_series(), deep(), test_old_characterspec_still_valid(), test_parts_bounds(), test_shot_count_bounds(), test_unknown_character_rejected(), test_unknown_look_at_and_subject_rejected(), test_unknown_monster_rejected() (+10 more)

### Community 39 - "subprocess"
Cohesion: 0.29
Nodes (11): assemble(), _norm(), subtitles_ass(), _ts(), duration(), _clip(), _probe(), test_ass_has_one_event_per_word() (+3 more)

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "bot.py"
Cohesion: 0.13
Nodes (11): Config, SafetyConfig, evaluate_report(), RugCheck, SafetyVerdict, make_bot(), Market, raw_pair() (+3 more)

### Community 43 - "finder.py"
Cohesion: 0.22
Nodes (4): DealFinder, Store, State, test_finder_end_to_end()

### Community 45 - "compositor.py"
Cohesion: 0.10
Nodes (10): encode_frames(), _init_worker(), _render_block(), draw_particles(), _rect(), _star(), build_layers(), Camera (+2 more)

### Community 46 - "test_film_blender.py"
Cohesion: 0.08
Nodes (44): blender_python(), run_shot(), _works(), _bpy(), cam_job(), char_job(), dark_fraction(), job() (+36 more)

### Community 47 - "test_film_faces.py"
Cohesion: 0.23
Nodes (10): Task 10: Render driver with resume, face_png(), face_set(), _rgb(), h(), test_deterministic(), test_expressions_and_mouth_differ(), test_face_set_keys() (+2 more)

### Community 48 - "CharacterSpec"
Cohesion: 0.13
Nodes (33): Task 1: Story bible models, Task 4: Per-story cast + SFX + pacing prompt, Pipeline stages (each writes a checkpoint file; each can be re-run alone), ArtDirector, cast_spec(), repair_bible(), BrandKit, CharacterSpec (+25 more)

### Community 49 - "Review Focus"
Cohesion: 0.29
Nodes (6): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 3: Character sheet, Task 5: QA, Task 6: Ops

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "hex_rgb"
Cohesion: 0.19
Nodes (16): char_preview(), hex_rgb(), shade(), _accessory(), _blob(), _dot_face(), _face(), _hair() (+8 more)

### Community 52 - "publishing.py"
Cohesion: 0.10
Nodes (6): chunk_plan(), expires_from(), TikTokError, total_chunks(), SecretBox, test_chunk_plan_follows_tiktok_rules()

### Community 53 - "songstory/render.py"
Cohesion: 0.06
Nodes (57): _capsule(), _cel(), _char_sprite(), character(), _face(), _glow(), _grad(), _moon() (+49 more)

### Community 54 - "agents/qa.py"
Cohesion: 0.16
Nodes (13): Task 13: Film QA, bible_problems(), detect(), ffprobe(), flicker_jumps(), loudness(), ModerationVerdict, open_ending() (+5 more)

### Community 55 - "Progress"
Cohesion: 0.33
Nodes (5): Benchmarks (this container), Blocky film benchmark (2026-12-14), Cost levers in place, Next, Progress

### Community 63 - "studio/pipeline.py"
Cohesion: 0.08
Nodes (25): match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short(), _title_for(), classify_niche() (+17 more)

### Community 64 - "json"
Cohesion: 0.20
Nodes (7): _encode(), _kit_hash(), render_shots(), _jobs(), produce_film(), _safe(), _thumb()

### Community 65 - "canvas.py"
Cohesion: 0.16
Nodes (12): clamp(), _draw_lines(), draw_text_block(), ease_in_out(), ease_out_cubic(), fit_text(), font_path(), wrap() (+4 more)

### Community 66 - "blender/sets.py"
Cohesion: 0.26
Nodes (14): apartment(), bedroom(), _ceiling_lights(), control_room(), corridor(), _ground(), lab(), _pal() (+6 more)

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 69 - "pathlib"
Cohesion: 0.11
Nodes (14): project_dir(), Animator, build_plan(), _srt(), VideoEditor, VoiceActor, _bts_collage(), _slot_label() (+6 more)

### Community 70 - "paper_frame"
Cohesion: 0.23
Nodes (7): _paper(), paper_frame(), _wrap(), rounded(), test_frame_labels_the_story_as_fiction(), test_paper_frame_has_title_box_and_warm_paper(), test_part_pill_only_when_given()

### Community 71 - "film/pipeline.py"
Cohesion: 0.32
Nodes (10): FakeRunner, script(), test_blocky_jobs_unchanged(), runner(), test_deadline_then_resume(), test_full_film_passes_qa(), test_short_narration_fails_before_render(), test_toon_film_renders_panel_jobs_in_paper_frame() (+2 more)

### Community 72 - "check_film"
Cohesion: 0.19
Nodes (15): Task 14: `studio film` command (end to end), check_film(), _contact_sheet(), _loud_peak(), narration_length_ok(), _vdetect(), _by_name(), good() (+7 more)

### Community 73 - "executors.py"
Cohesion: 0.11
Nodes (5): ExecutionConfig, JupiterExecutor, PaperExecutor, Fill, test_buy_signs_and_sends()

### Community 74 - "Blocky cinematic story pipeline — design"
Cohesion: 0.11
Nodes (17): Anti-goals (failure even if it technically works), Approaches, Blocky cinematic story pipeline — design, Builder's calls (settled after the builder check; owner may correct), Camera and lighting, Characters, Constraints, Decided by the owner (+9 more)

### Community 75 - "mindset/render.py"
Cohesion: 0.08
Nodes (36): Mindset shorts, What gets a channel paid (from "How I Monetized This YouTube Channel in 7 Days", mr miro), _angles(), draw_figure(), glow_figure(), skeleton(), Beat, MindsetShort (+28 more)

### Community 76 - "time"
Cohesion: 0.42
Nodes (11): PublishingManager, connect(), _ready_project(), test_approve_without_tiktok_connection(), test_direct_post_end_to_end(), test_duplicate_upload_prevented(), test_inbox_upload_is_not_reported_as_published(), test_privacy_must_be_allowed_and_is_not_retried() (+3 more)

### Community 77 - "Accounts"
Cohesion: 0.31
Nodes (5): Accounts, NotConnected, disconnect(), tiktok_callback(), test_not_connected_is_reported()

### Community 78 - "toon.py"
Cohesion: 0.09
Nodes (21): add_extras(), place_characters(), _accessory(), animate(), build_character(), _face_material(), _face_plane(), _hair() (+13 more)

### Community 79 - "Agent"
Cohesion: 0.13
Nodes (6): Blocky Cinematic Story Pipeline Implementation Plan, Global Constraints, Agent, Context, Scriptwriter, produce_script()

### Community 80 - "memebot/cli.py"
Cohesion: 0.29
Nodes (6): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge()

### Community 81 - "PairSnapshot"
Cohesion: 0.14
Nodes (4): Candidate, DexScreener, PairSnapshot, entry_rejection()

### Community 82 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 83 - "Location"
Cohesion: 0.21
Nodes (9): Chain, chain_for_osm(), find_stores(), haversine_miles(), overpass_query(), parse_overpass(), test_chain_for_osm(), test_haversine() (+1 more)

### Community 84 - "Production engine (2026-12-14)"
Cohesion: 0.50
Nodes (3): Production engine (2026-12-14), Production engine prompt, Render worker prompt

### Community 85 - "test_film_audio.py"
Cohesion: 0.35
Nodes (8): film_cues(), film_mix(), Line, ShotTime, _shot(), test_cues_spread_over_shots_and_whoosh_on_set_change(), test_film_mix_hits_minus_14_lufs(), test_more_cues_than_shots_reuse_last_shot()

### Community 86 - "Review Focus"
Cohesion: 0.13
Nodes (18): Review Focus, Task 12: Assembly and subtitles, Task 15: Real benchmark and tuning, Task 16: Worker hand-off (owner approval needed), Task 1: Film script models, Task 2: Series cast store, Task 3: Shot timing, Task 5: Face textures (+10 more)

### Community 88 - "ctx"
Cohesion: 0.20
Nodes (9): AnalyticsManager, add_account(), analytics(), analytics_manual(), creator_info(), identity(), refresh_trends(), tiktok_connect() (+1 more)

### Community 89 - "export.py"
Cohesion: 0.27
Nodes (6): build(), export(), is_store_deal(), run(), SourceStatus, test_export_keeps_store_deals_only()

### Community 90 - "film/models.py"
Cohesion: 0.29
Nodes (5): CameraSpec, CharInShot, FilmSet, Monster, Shot

### Community 91 - "Monetization workflow (TikTok, Facebook Reels, YouTube Shorts)"
Cohesion: 0.29
Nodes (6): A's seven steps, and how this studio runs each one, Before applying (what the reviewer looks at), Lanes, Monetization workflow (TikTok, Facebook Reels, YouTube Shorts), The daily loop (all three platforms), Thresholds (checked Dec 2026)

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 567 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **25 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `DB`, `pathlib`, `Accounts`, `Agent`, `CharacterSpec`, `hex_rgb`, `publishing.py`, `Orchestrator`, `ctx`, `studio/pipeline.py`?**
  _High betweenness centrality (0.061) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1076923076923077 - nodes in this community are weakly interconnected._
- **Why does `CharacterSpec` connect `CharacterSpec` to `Renderer`, `pathlib`, `pytest`, `studio/models.py`, `Blocky cinematic story pipeline — design`, `compositor.py`, `test_film_blender.py`, `Agent`, `test_film_faces.py`, `hex_rgb`, `Review Focus`, `create_app`, `film/models.py`, `cinematic.py`, `studio/pipeline.py`?**
  _High betweenness centrality (0.047) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `CharacterSpec` (e.g. with `Task 1: Story bible models` and `Global Constraints`) actually correct?**
  _`CharacterSpec` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11904761904761904 - nodes in this community are weakly interconnected._