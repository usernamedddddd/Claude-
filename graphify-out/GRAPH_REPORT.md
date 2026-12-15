# Graph Report - Claude-  (2026-12-15)

## Corpus Check
- 146 files · ~127,407 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1814 nodes · 4874 edges · 80 communities (61 shown, 19 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 372 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b99ed353`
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
- Review Focus
- pytest
- offline.py
- studio/models.py
- test
- test_sources_geo.py
- DealFinder
- studio/pipeline.py
- CharacterSpec
- test_film_blender.py
- compositor.py
- test_story_bible.py
- canvas.py
- TikTok AI Studio
- hex_rgb
- world3d.py
- qa.py
- studio/models.py
- Progress
- install.sh script
- tiktok-studio
- render/sets.py
- film/pipeline.py
- Script
- blender/sets.py
- Story bible + cinematic direction (design, approved 2026-12-03)
- World
- stories.py
- AnalyticsManager
- film/pipeline.py
- check_film
- JupiterExecutor
- Blocky cinematic story pipeline — design
- time
- toon.py
- hashlib
- paper_frame
- Production engine (2026-12-14)

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 77 edges
2. `box()` - 57 edges
3. `CharacterSpec` - 51 edges
4. `solid()` - 51 edges
5. `Renderer` - 43 edges
6. `Script` - 43 edges
7. `Orchestrator` - 41 edges
8. `_root()` - 37 edges
9. `run_shot()` - 36 edges
10. `Deal` - 34 edges

## Surprising Connections (you probably didn't know these)
- `Task 3: Shot timing` --references--> `Line`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/models.py
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `test_captions_inside_safe_area()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/tests/test_story_bible.py
- `Task 6: Blender environment and shot runner` --references--> `run_shot()`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/blender_env.py
- `Task 16: Worker hand-off (owner approval needed)` --references--> `FilmScript`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/models.py
- `Proposed prompt` --references--> `FilmScript`  [INFERRED]
  docs/superpowers/plans/2026-12-14-worker-prompt-draft.md → tiktok_studio/studio/film/models.py

## Import Cycles
- None detected.

## Communities (80 total, 19 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.17
Nodes (20): EntryConfig, ExitConfig, PairSnapshot, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap() (+12 more)

### Community 1 - "sources.py"
Cohesion: 0.13
Nodes (14): clean_text(), _id(), _parse_date(), parse_feed(), _repair_xml(), _scan_feed(), _tag(), title_key() (+6 more)

### Community 2 - "Portfolio"
Cohesion: 0.18
Nodes (11): cmd_status(), RiskConfig, ClosedTrade, Position, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss() (+3 more)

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
Nodes (16): Task 14: `studio film` command (end to end), Task 4: Word alignment, align_words(), _model(), _norm(), estimate_word_times(), kokoro_engine(), syllables() (+8 more)

### Community 22 - "Orchestrator"
Cohesion: 0.07
Nodes (15): main(), _load_dotenv(), Settings, Orchestrator, fake_tiktok(), FakeTikTok, make_settings(), orch() (+7 more)

### Community 23 - "numpy"
Cohesion: 0.22
Nodes (15): Task 11: Audio mix, _add(), _adsr(), envelope(), generate_music(), _hat(), _kick(), _lowpass() (+7 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.05
Nodes (28): create_app(), add_account(), analytics_manual(), approve(), calendar(), creator_info(), edit_character(), edit_script() (+20 more)

### Community 26 - "build_shot.py"
Cohesion: 0.07
Nodes (24): Task 7: Character rig and animation (Blender), Task 8: Camera, lighting and effects (Blender), face_toward(), main(), render(), add_shake(), bounds(), face_y() (+16 more)

### Community 27 - "Bot"
Cohesion: 0.14
Nodes (3): Bot, Candidate, DexScreener

### Community 28 - "TikTokClient"
Cohesion: 0.13
Nodes (5): chunk_plan(), TikTokClient, total_chunks(), test_authorize_url_and_error_mapping(), test_chunk_plan_follows_tiktok_rules()

### Community 29 - "Deal"
Cohesion: 0.11
Nodes (22): Chain, chain_for_osm(), detect_chains(), build(), is_store_deal(), categorize(), enrich(), find_prices() (+14 more)

### Community 30 - "cinematic.py"
Cohesion: 0.10
Nodes (32): Task 2: Sets, props, shots, lighting, transitions, captions, _ambient(), blurred_set(), _camera(), captions(), clock(), _clock_face(), _dashboard() (+24 more)

### Community 31 - "test_film_audio.py"
Cohesion: 0.22
Nodes (10): film_cues(), film_mix(), Line, ShotTime, write_wav(), _shot(), test_cues_spread_over_shots_and_whoosh_on_set_change(), test_film_mix_hits_minus_14_lufs() (+2 more)

### Community 32 - "Http"
Cohesion: 0.15
Nodes (6): Http, feed_name(), Sources, run(), SourceStatus, test_fetch_all_reports_status_and_dedupes()

### Community 33 - "api.py"
Cohesion: 0.09
Nodes (3): expires_from(), TikTokError, SecretBox

### Community 34 - "memebot/config.py"
Cohesion: 0.10
Nodes (17): _build(), cmd_run(), cmd_scan(), main(), Config, load_config(), _merge(), SafetyConfig (+9 more)

### Community 35 - "DB"
Cohesion: 0.08
Nodes (12): costs(), project_cost(), report(), DB, _decode(), _encode(), LLM, LLMError (+4 more)

### Community 36 - "Renderer"
Cohesion: 0.15
Nodes (4): ease_out_back(), font(), spring(), Renderer

### Community 37 - "Review Focus"
Cohesion: 0.22
Nodes (8): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 4: Per-story cast + SFX + pacing prompt, Task 5: QA, Task 6: Ops, test_new_sfx_kinds_are_audible(), test_prompt_states_new_pacing()

### Community 38 - "pytest"
Cohesion: 0.07
Nodes (48): Review Focus, Task 12: Assembly and subtitles, Task 15: Real benchmark and tuning, Task 16: Worker hand-off (owner approval needed), Task 1: Film script models, Task 2: Series cast store, Task 3: Shot timing, Task 5: Face textures (+40 more)

### Community 39 - "offline.py"
Cohesion: 0.20
Nodes (10): cast_spec(), Scriptwriter, match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short() (+2 more)

### Community 40 - "studio/models.py"
Cohesion: 0.19
Nodes (8): BrandKit, Concept, ConceptBatch, _known(), _or(), SceneTiming, SetSpec, WordTiming

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "test_sources_geo.py"
Cohesion: 0.21
Nodes (13): export(), find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), Location, parse_reddit() (+5 more)

### Community 43 - "DealFinder"
Cohesion: 0.23
Nodes (4): DealFinder, Store, State, test_finder_end_to_end()

### Community 44 - "studio/pipeline.py"
Cohesion: 0.11
Nodes (8): Agent, Context, project_dir(), Animator, _srt(), VideoEditor, VoiceActor, ImageGen

### Community 45 - "CharacterSpec"
Cohesion: 0.15
Nodes (15): Task 3: Character sheet, Blocky Cinematic Story Pipeline Implementation Plan, Global Constraints, Builder's calls (settled after the builder check; owner may correct), Camera and lighting, Characters, Design, Hand-off to publishing (+7 more)

### Community 46 - "test_film_blender.py"
Cohesion: 0.06
Nodes (62): blender_python(), run_shot(), _works(), _encode(), _kit_hash(), render_shots(), shot_key(), _bpy() (+54 more)

### Community 47 - "compositor.py"
Cohesion: 0.11
Nodes (11): arm_angles(), encode_frames(), _init_worker(), _render_block(), draw_particles(), _rect(), _star(), build_layers() (+3 more)

### Community 48 - "test_story_bible.py"
Cohesion: 0.20
Nodes (13): flicker_jumps(), open_ending(), _bible_renderer(), test_captions_inside_safe_area(), test_every_set_kind_shot_and_transition_renders(), test_first_frame_is_not_faded_in(), test_flicker_detector(), test_horror_look_is_dark_desaturated_and_alive() (+5 more)

### Community 49 - "canvas.py"
Cohesion: 0.18
Nodes (11): clamp(), _draw_lines(), draw_text_block(), ease_in_out(), ease_out_cubic(), fit_text(), font_path(), wrap() (+3 more)

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "hex_rgb"
Cohesion: 0.13
Nodes (21): char_preview(), hex_rgb(), shade(), _accessory(), _blob(), _dot_face(), _face(), _hair() (+13 more)

### Community 52 - "world3d.py"
Cohesion: 0.14
Nodes (9): mix(), base_sprite(), Cam, camera_path(), clip_near(), fog(), self_check(), world_for() (+1 more)

### Community 53 - "qa.py"
Cohesion: 0.23
Nodes (8): Task 13: Film QA, detect(), ffprobe(), loudness(), ModerationVerdict, QualityAssurance, story_ending(), QAReport

### Community 54 - "studio/models.py"
Cohesion: 0.11
Nodes (17): classify_niche(), ContentStrategist, hook_score(), hook_types(), novelty(), _terms(), TrendResearcher, gen_concepts() (+9 more)

### Community 55 - "Progress"
Cohesion: 0.33
Nodes (5): Benchmarks (this container), Blocky film benchmark (2026-12-14), Cost levers in place, Next, Progress

### Community 63 - "render/sets.py"
Cohesion: 0.24
Nodes (9): draw_prop(), draw_set(), dress_set(), glow(), grad(), mix(), palette(), rgb() (+1 more)

### Community 64 - "film/pipeline.py"
Cohesion: 0.29
Nodes (11): assemble(), _norm(), subtitles_ass(), _ts(), duration(), _clip(), _probe(), test_ass_has_one_event_per_word() (+3 more)

### Community 65 - "Script"
Cohesion: 0.23
Nodes (14): Task 1: Story bible models, ArtDirector, repair_bible(), bible_problems(), Scene, Script, test_bible_models_tolerate_unknown_names(), test_bible_problems_name_each_gap() (+6 more)

### Community 66 - "blender/sets.py"
Cohesion: 0.26
Nodes (14): apartment(), bedroom(), _ceiling_lights(), control_room(), corridor(), _ground(), lab(), _pal() (+6 more)

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 69 - "stories.py"
Cohesion: 0.28
Nodes (9): build_plan(), _bts_collage(), _slot_label(), StoryDesigner, video(), self_check(), RenderPlan, TimedScene (+1 more)

### Community 71 - "film/pipeline.py"
Cohesion: 0.20
Nodes (15): _jobs(), produce_film(), _safe(), _thumb(), _voice(), FakeRunner, script(), test_blocky_jobs_unchanged() (+7 more)

### Community 72 - "check_film"
Cohesion: 0.21
Nodes (14): check_film(), _contact_sheet(), _loud_peak(), narration_length_ok(), _vdetect(), _by_name(), good(), test_black_second_fails() (+6 more)

### Community 73 - "JupiterExecutor"
Cohesion: 0.08
Nodes (12): ExecutionConfig, Executor, JupiterExecutor, PaperExecutor, Fill, Going live (only after paper results convince you), How it works, Layout (+4 more)

### Community 74 - "Blocky cinematic story pipeline — design"
Cohesion: 0.20
Nodes (9): Anti-goals (failure even if it technically works), Approaches, Blocky cinematic story pipeline — design, Constraints, Decided by the owner, Goals, Intent, Left to the builder (+1 more)

### Community 76 - "time"
Cohesion: 0.20
Nodes (16): Accounts, NotConnected, PublishingManager, disconnect(), tiktok_callback(), connect(), _ready_project(), test_approve_without_tiktok_connection() (+8 more)

### Community 78 - "toon.py"
Cohesion: 0.10
Nodes (20): add_extras(), place_characters(), _accessory(), animate(), build_character(), _face_material(), _face_plane(), _hair() (+12 more)

### Community 79 - "hashlib"
Cohesion: 0.23
Nodes (10): Task 10: Render driver with resume, face_png(), face_set(), _rgb(), h(), test_deterministic(), test_expressions_and_mouth_differ(), test_face_set_keys() (+2 more)

### Community 80 - "paper_frame"
Cohesion: 0.23
Nodes (7): _paper(), paper_frame(), _wrap(), rounded(), test_frame_labels_the_story_as_fiction(), test_paper_frame_has_title_box_and_warm_paper(), test_part_pill_only_when_given()

### Community 84 - "Production engine (2026-12-14)"
Cohesion: 0.50
Nodes (3): Production engine (2026-12-14), Production engine prompt, Render worker prompt

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 533 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CharacterSpec` connect `CharacterSpec` to `Script`, `api.py`, `Renderer`, `stories.py`, `pytest`, `offline.py`, `studio/models.py`, `studio/pipeline.py`, `test_film_blender.py`, `hashlib`, `compositor.py`, `test_story_bible.py`, `hex_rgb`, `studio/models.py`, `create_app`, `cinematic.py`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12923076923076923 - nodes in this community are weakly interconnected._
- **Why does `create_app()` connect `create_app` to `Script`, `api.py`, `DB`, `AnalyticsManager`, `studio/pipeline.py`, `time`, `CharacterSpec`, `hex_rgb`, `Orchestrator`, `studio/models.py`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `CharacterSpec` (e.g. with `Task 1: Story bible models` and `Global Constraints`) actually correct?**
  _`CharacterSpec` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12436974789915967 - nodes in this community are weakly interconnected._