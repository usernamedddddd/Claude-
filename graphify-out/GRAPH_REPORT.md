# Graph Report - Claude-  (2026-12-21)

## Corpus Check
- 164 files · ~145,176 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1873 nodes · 5080 edges · 88 communities (64 shown, 24 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 382 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `fe34d6f7`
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
- test_film_audio.py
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
- ._frame
- TikTok AI Studio
- hex_rgb
- world3d.py
- render.py
- agents/qa.py
- Progress
- install.sh script
- tiktok-studio
- render/sets.py
- film/pipeline.py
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
- spring
- test_songstory.py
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
- `Characters` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/specs/2026-12-14-blocky-cinematic-pipeline-design.md → tiktok_studio/studio/models.py
- `Task 6: Blender environment and shot runner` --references--> `run_shot()`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/blender_env.py

## Import Cycles
- None detected.

## Communities (88 total, 24 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.16
Nodes (20): EntryConfig, ExitConfig, PairSnapshot, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap() (+12 more)

### Community 1 - "sources.py"
Cohesion: 0.11
Nodes (21): clean_text(), _matches_any(), haversine_miles(), feed_name(), _id(), _parse_date(), parse_feed(), _repair_xml() (+13 more)

### Community 2 - "Portfolio"
Cohesion: 0.25
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.15
Nodes (20): Config, load_config(), _load_file(), rank_deals(), score_deal(), deal(), test_category_filter(), test_cli_decode() (+12 more)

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
Nodes (41): material(), bed(), bench(), bush(), cabinet(), car(), clock(), cloud() (+33 more)

### Community 21 - "read_wav"
Cohesion: 0.10
Nodes (17): Task 4: Word alignment, align_words(), _model(), _norm(), estimate_word_times(), kokoro_engine(), syllables(), TTS (+9 more)

### Community 22 - "Orchestrator"
Cohesion: 0.09
Nodes (11): main(), produce_script(), Orchestrator, fake_tiktok(), FakeTikTok, orch(), produced(), test_job_retry_backoff_and_stale_recovery() (+3 more)

### Community 23 - "numpy"
Cohesion: 0.15
Nodes (18): Task 11: Audio mix, Pipeline stages (each writes a checkpoint file; each can be re-run alone), film_mix(), _add(), _adsr(), envelope(), generate_music(), _hat() (+10 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.06
Nodes (22): create_app(), approve(), calendar(), edit_character(), edit_script(), get_settings(), integrations(), media_url() (+14 more)

### Community 26 - "build_shot.py"
Cohesion: 0.08
Nodes (23): Task 7: Character rig and animation (Blender), Task 8: Camera, lighting and effects (Blender), face_toward(), main(), render(), add_shake(), bounds(), face_y() (+15 more)

### Community 29 - "Deal"
Cohesion: 0.12
Nodes (19): Chain, chain_for_osm(), detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), _cents() (+11 more)

### Community 30 - "cinematic.py"
Cohesion: 0.10
Nodes (32): _ambient(), blurred_set(), _camera(), clock(), _clock_face(), _count_up(), _dashboard(), _fit() (+24 more)

### Community 31 - "test_film_audio.py"
Cohesion: 0.21
Nodes (14): film_cues(), Line, plan_shots(), ShotTime, _shot(), test_cues_spread_over_shots_and_whoosh_on_set_change(), test_more_cues_than_shots_reuse_last_shot(), line() (+6 more)

### Community 32 - "Http"
Cohesion: 0.13
Nodes (10): build(), export(), is_store_deal(), Http, Deal, parse_reddit(), Sources, run() (+2 more)

### Community 33 - "api.py"
Cohesion: 0.10
Nodes (6): chunk_plan(), expires_from(), TikTokError, total_chunks(), SecretBox, test_chunk_plan_follows_tiktok_rules()

### Community 34 - "memebot/config.py"
Cohesion: 0.15
Nodes (11): Config, SafetyConfig, evaluate_report(), RugCheck, SafetyVerdict, make_bot(), Market, raw_pair() (+3 more)

### Community 35 - "DB"
Cohesion: 0.08
Nodes (12): costs(), project_cost(), report(), DB, _decode(), _encode(), LLM, LLMError (+4 more)

### Community 36 - "Renderer"
Cohesion: 0.14
Nodes (13): _bts_collage(), _draw_lines(), draw_text_block(), ease_in_out(), ease_out_back(), ease_out_cubic(), fit_text(), font() (+5 more)

### Community 37 - "hashlib"
Cohesion: 0.18
Nodes (19): Task 14: `studio film` command (end to end), _encode(), _kit_hash(), render_shots(), shot_key(), FakeRunner, jobs(), run() (+11 more)

### Community 38 - "pytest"
Cohesion: 0.22
Nodes (20): FilmScript, lock_series(), deep(), test_old_characterspec_still_valid(), test_parts_bounds(), test_shot_count_bounds(), test_style_defaults_to_blocky_and_accepts_toon(), test_unknown_character_rejected() (+12 more)

### Community 39 - "offline.py"
Cohesion: 0.22
Nodes (10): Scriptwriter, match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short(), _title_for() (+2 more)

### Community 40 - "studio/models.py"
Cohesion: 0.19
Nodes (8): BrandKit, ConceptBatch, _known(), _or(), QAReport, SceneTiming, SetSpec, WordTiming

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "bot.py"
Cohesion: 0.16
Nodes (6): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge()

### Community 43 - "DealFinder"
Cohesion: 0.16
Nodes (10): DealFinder, find_stores(), geocode(), overpass_query(), parse_overpass(), Location, Store, State (+2 more)

### Community 44 - "studio/pipeline.py"
Cohesion: 0.09
Nodes (5): Agent, Context, VoiceActor, _load_dotenv(), Settings

### Community 45 - "art.py"
Cohesion: 0.20
Nodes (17): _capsule(), _char_sprite(), character(), _face(), _glow(), _grad(), _moon(), _oval() (+9 more)

### Community 46 - "test_film_blender.py"
Cohesion: 0.05
Nodes (61): Task 10: Render driver with resume, blender_python(), run_shot(), _works(), face_png(), face_set(), _rgb(), _paper() (+53 more)

### Community 47 - "compositor.py"
Cohesion: 0.09
Nodes (10): encode_frames(), _init_worker(), _render_block(), draw_particles(), _rect(), _star(), build_layers(), Camera (+2 more)

### Community 48 - "Script"
Cohesion: 0.09
Nodes (39): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 1: Story bible models, Task 2: Sets, props, shots, lighting, transitions, captions, Task 3: Character sheet, Task 4: Per-story cast + SFX + pacing prompt, Task 5: QA (+31 more)

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "hex_rgb"
Cohesion: 0.30
Nodes (12): char_preview(), hex_rgb(), shade(), _accessory(), _blob(), _dot_face(), _face(), _hair() (+4 more)

### Community 52 - "world3d.py"
Cohesion: 0.16
Nodes (9): mix(), base_sprite(), Cam, camera_path(), clip_near(), fog(), self_check(), world_for() (+1 more)

### Community 53 - "render.py"
Cohesion: 0.24
Nodes (13): scene(), chunk_at(), SongStory, beat_backdrop(), _caption(), draw_frame(), _encode(), _header() (+5 more)

### Community 54 - "agents/qa.py"
Cohesion: 0.10
Nodes (19): fake_http(), Task 13: Film QA, bible_problems(), detect(), ffprobe(), loudness(), ModerationVerdict, QualityAssurance (+11 more)

### Community 55 - "Progress"
Cohesion: 0.33
Nodes (5): Benchmarks (this container), Blocky film benchmark (2026-12-14), Cost levers in place, Next, Progress

### Community 63 - "render/sets.py"
Cohesion: 0.24
Nodes (9): draw_prop(), draw_set(), dress_set(), glow(), grad(), mix(), palette(), rgb() (+1 more)

### Community 64 - "film/pipeline.py"
Cohesion: 0.20
Nodes (13): assemble(), _norm(), subtitles_ass(), _ts(), duration(), write_wav(), _clip(), _probe() (+5 more)

### Community 65 - "Position"
Cohesion: 0.26
Nodes (4): Bot, Executor, Fill, Position

### Community 66 - "blender/sets.py"
Cohesion: 0.26
Nodes (14): apartment(), bedroom(), _ceiling_lights(), control_room(), corridor(), _ground(), lab(), _pal() (+6 more)

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 69 - "CharacterSpec"
Cohesion: 0.10
Nodes (18): Blocky Cinematic Story Pipeline Implementation Plan, Global Constraints, project_dir(), cast_spec(), Animator, build_plan(), _srt(), VideoEditor (+10 more)

### Community 70 - "ctx"
Cohesion: 0.17
Nodes (10): AnalyticsManager, add_account(), analytics(), analytics_manual(), creator_info(), gen_concepts(), identity(), refresh_trends() (+2 more)

### Community 71 - "film/pipeline.py"
Cohesion: 0.20
Nodes (15): _jobs(), produce_film(), _safe(), _thumb(), _voice(), FakeRunner, script(), test_blocky_jobs_unchanged() (+7 more)

### Community 72 - "check_film"
Cohesion: 0.21
Nodes (14): check_film(), _contact_sheet(), _loud_peak(), narration_length_ok(), _vdetect(), _by_name(), good(), test_black_second_fails() (+6 more)

### Community 73 - "JupiterExecutor"
Cohesion: 0.12
Nodes (10): ExecutionConfig, JupiterExecutor, PaperExecutor, Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot (+2 more)

### Community 74 - "Blocky cinematic story pipeline — design"
Cohesion: 0.11
Nodes (17): Anti-goals (failure even if it technically works), Approaches, Blocky cinematic story pipeline — design, Builder's calls (settled after the builder check; owner may correct), Camera and lighting, Characters, Constraints, Decided by the owner (+9 more)

### Community 75 - "film/models.py"
Cohesion: 0.23
Nodes (7): CameraSpec, CharInShot, FilmSet, Monster, Shot, Actor, Beat

### Community 76 - "time"
Cohesion: 0.42
Nodes (11): PublishingManager, connect(), _ready_project(), test_approve_without_tiktok_connection(), test_direct_post_end_to_end(), test_duplicate_upload_prevented(), test_inbox_upload_is_not_reported_as_published(), test_privacy_must_be_allowed_and_is_not_retried() (+3 more)

### Community 77 - "Accounts"
Cohesion: 0.31
Nodes (5): Accounts, NotConnected, disconnect(), tiktok_callback(), test_not_connected_is_reported()

### Community 78 - "toon.py"
Cohesion: 0.09
Nodes (21): add_extras(), place_characters(), _accessory(), animate(), build_character(), _face_material(), _face_plane(), _hair() (+13 more)

### Community 79 - "spring"
Cohesion: 0.20
Nodes (10): spring(), arm_angles(), is_blinking(), draw_face(), figure(), _figure(), _figures(), _insert_closeup() (+2 more)

### Community 81 - "test_songstory.py"
Cohesion: 0.35
Nodes (8): chunks(), _story(), test_chunks_break_long_words(), test_chunks_group_three_words_and_break_on_punctuation(), test_frame_renders_at_full_size(), test_story_needs_sources(), test_story_validates_actor_scene_and_prop(), w()

### Community 82 - "Review Focus"
Cohesion: 0.20
Nodes (10): Review Focus, Task 12: Assembly and subtitles, Task 15: Real benchmark and tuning, Task 16: Worker hand-off (owner approval needed), Task 1: Film script models, Task 2: Series cast store, Task 3: Shot timing, Task 5: Face textures (+2 more)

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
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 541 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **24 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `api.py`, `DB`, `CharacterSpec`, `ctx`, `studio/pipeline.py`, `Accounts`, `Script`, `TrendResearcher`, `hex_rgb`, `agents/qa.py`, `Orchestrator`?**
  _High betweenness centrality (0.066) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10588235294117647 - nodes in this community are weakly interconnected._
- **Why does `CharacterSpec` connect `CharacterSpec` to `Renderer`, `pytest`, `offline.py`, `studio/models.py`, `Blocky cinematic story pipeline — design`, `film/models.py`, `studio/pipeline.py`, `test_film_blender.py`, `spring`, `Script`, `compositor.py`, `Review Focus`, `hex_rgb`, `agents/qa.py`, `numpy`, `create_app`, `cinematic.py`?**
  _High betweenness centrality (0.043) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `CharacterSpec` (e.g. with `Task 1: Story bible models` and `Global Constraints`) actually correct?**
  _`CharacterSpec` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `dealbot/web/app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.06479113384484228 - nodes in this community are weakly interconnected._