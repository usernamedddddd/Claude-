# Graph Report - Claude-  (2026-12-14)

## Corpus Check
- 138 files · ~110,992 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1718 nodes · 4589 edges · 79 communities (56 shown, 23 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 347 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `f53c8233`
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
- hex_rgb
- studio/web/app.js
- create_app
- box
- .scan
- TikTokClient
- Deal
- cinematic.py
- sets.py
- Http
- publishing.py
- canvas.py
- DB
- Renderer
- studio/cli.py
- pytest
- test_story_bible.py
- studio/models.py
- test
- api.py
- DealFinder
- CharacterSpec
- memebot — Solana memecoin scanner & trading bot
- test_film_blender.py
- numpy
- tiktok_studio/tests/conftest.py
- PairSnapshot
- TikTok AI Studio
- SafetyConfig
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
- .handler
- test_film_audio.py
- check_film
- Blocky cinematic story pipeline — design
- film/pipeline.py
- time
- Accounts
- AnalyticsManager
- Agent

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 77 edges
2. `CharacterSpec` - 52 edges
3. `Renderer` - 43 edges
4. `Script` - 43 edges
5. `Orchestrator` - 41 edges
6. `box()` - 37 edges
7. `Deal` - 34 edges
8. `DB` - 28 edges
9. `solid()` - 28 edges
10. `run_shot()` - 28 edges

## Surprising Connections (you probably didn't know these)
- `Global Constraints` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/models.py
- `Characters` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/specs/2026-12-14-blocky-cinematic-pipeline-design.md → tiktok_studio/studio/models.py
- `Task 3: Shot timing` --references--> `Line`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/models.py
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `test_captions_inside_safe_area()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/tests/test_story_bible.py
- `Task 4: Per-story cast + SFX + pacing prompt` --references--> `test_prompt_states_new_pacing()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/tests/test_story_bible.py

## Import Cycles
- None detected.

## Communities (79 total, 23 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.16
Nodes (19): EntryConfig, ExitConfig, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap(), snap() (+11 more)

### Community 1 - "sources.py"
Cohesion: 0.12
Nodes (18): clean_text(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml(), _scan_feed() (+10 more)

### Community 2 - "Portfolio"
Cohesion: 0.20
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.12
Nodes (21): Config, load_config(), _load_file(), rank_deals(), score_deal(), fake_http(), deal(), test_category_filter() (+13 more)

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

### Community 20 - "world3d.py"
Cohesion: 0.16
Nodes (9): mix(), base_sprite(), Cam, camera_path(), clip_near(), fog(), self_check(), world_for() (+1 more)

### Community 21 - "numpy"
Cohesion: 0.10
Nodes (17): _matches_any(), align_words(), _model(), _norm(), estimate_word_times(), kokoro_engine(), syllables(), TTS (+9 more)

### Community 22 - "Orchestrator"
Cohesion: 0.14
Nodes (8): main(), Orchestrator, env(), test_job_retry_backoff_and_stale_recovery(), test_paused_worker_does_not_produce(), test_script_edit_revalidates_and_requeues(), test_produce_from_claude_written_script(), test_produce_presets_and_named_voice()

### Community 23 - "hex_rgb"
Cohesion: 0.23
Nodes (13): char_preview(), hex_rgb(), shade(), _accessory(), _blob(), _dot_face(), _face(), _hair() (+5 more)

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
Cohesion: 0.15
Nodes (4): chunk_plan(), TikTokClient, test_authorize_url_and_error_mapping(), test_chunk_plan_follows_tiktok_rules()

### Community 29 - "Deal"
Cohesion: 0.12
Nodes (20): Chain, chain_for_osm(), detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Deal (+12 more)

### Community 30 - "cinematic.py"
Cohesion: 0.08
Nodes (41): Task 2: Sets, props, shots, lighting, transitions, captions, spring(), arm_angles(), is_blinking(), _ambient(), blurred_set(), _camera(), captions() (+33 more)

### Community 31 - "sets.py"
Cohesion: 0.24
Nodes (9): draw_prop(), draw_set(), dress_set(), glow(), grad(), mix(), palette(), rgb() (+1 more)

### Community 32 - "Http"
Cohesion: 0.12
Nodes (9): build(), export(), is_store_deal(), Http, Sources, run(), SourceStatus, test_export_keeps_store_deals_only() (+1 more)

### Community 33 - "publishing.py"
Cohesion: 0.10
Nodes (4): expires_from(), TikTokError, total_chunks(), SecretBox

### Community 34 - "canvas.py"
Cohesion: 0.15
Nodes (12): clamp(), _draw_lines(), draw_text_block(), ease_in_out(), ease_out_cubic(), fit_text(), font_path(), rounded() (+4 more)

### Community 35 - "DB"
Cohesion: 0.11
Nodes (6): DB, _decode(), _encode(), LLM, LLMError, make_llm()

### Community 36 - "Renderer"
Cohesion: 0.16
Nodes (3): ease_out_back(), font(), Renderer

### Community 37 - "studio/cli.py"
Cohesion: 0.13
Nodes (10): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 3: Character sheet, Task 5: QA, Task 6: Ops, Task 14: `studio film` command (end to end), Builder's calls (settled after the builder check; owner may correct) (+2 more)

### Community 38 - "pytest"
Cohesion: 0.07
Nodes (49): Blocky Cinematic Story Pipeline Implementation Plan, Global Constraints, Review Focus, Task 12: Assembly and subtitles, Task 15: Real benchmark and tuning, Task 16: Worker hand-off (owner approval needed), Task 1: Film script models, Task 2: Series cast store (+41 more)

### Community 39 - "test_story_bible.py"
Cohesion: 0.19
Nodes (13): flicker_jumps(), _bible_renderer(), test_captions_inside_safe_area(), test_every_set_kind_shot_and_transition_renders(), test_first_frame_is_not_faded_in(), test_flicker_detector(), test_horror_look_is_dark_desaturated_and_alive(), test_like_subscribe_popup_in_last_seconds_only() (+5 more)

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "api.py"
Cohesion: 0.15
Nodes (8): costs(), integrations(), overview(), _has(), _has_espeak(), project_cost(), report(), test_cost_tracking_and_tts_cache()

### Community 43 - "DealFinder"
Cohesion: 0.15
Nodes (12): DealFinder, find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), Location, Store (+4 more)

### Community 44 - "CharacterSpec"
Cohesion: 0.12
Nodes (17): project_dir(), Animator, build_plan(), _srt(), VideoEditor, _bts_collage(), _slot_label(), StoryDesigner (+9 more)

### Community 45 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.33
Nodes (5): Going live (only after paper results convince you), How it works, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 46 - "test_film_blender.py"
Cohesion: 0.08
Nodes (37): Task 10: Render driver with resume, blender_python(), run_shot(), _works(), face_png(), face_set(), _rgb(), cam_job() (+29 more)

### Community 47 - "numpy"
Cohesion: 0.19
Nodes (16): Task 11: Audio mix, Pipeline stages (each writes a checkpoint file; each can be re-run alone), _add(), _adsr(), envelope(), generate_music(), _hat(), _kick() (+8 more)

### Community 48 - "tiktok_studio/tests/conftest.py"
Cohesion: 0.14
Nodes (7): _load_dotenv(), Settings, fake_tiktok(), FakeTikTok, make_settings(), orch(), produced()

### Community 49 - "PairSnapshot"
Cohesion: 0.15
Nodes (9): ExecutionConfig, Executor, JupiterExecutor, PaperExecutor, Fill, PairSnapshot, Position, Layout (+1 more)

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "SafetyConfig"
Cohesion: 0.38
Nodes (4): SafetyConfig, evaluate_report(), SafetyVerdict, test_safety_verdicts()

### Community 52 - "compositor.py"
Cohesion: 0.11
Nodes (10): encode_frames(), _init_worker(), _render_block(), draw_particles(), _rect(), _star(), build_layers(), Camera (+2 more)

### Community 53 - "qa.py"
Cohesion: 0.13
Nodes (13): Task 13: Film QA, bible_problems(), detect(), ModerationVerdict, open_ending(), QualityAssurance, story_ending(), Concept (+5 more)

### Community 54 - "studio/models.py"
Cohesion: 0.11
Nodes (21): match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short(), _title_for(), ffprobe() (+13 more)

### Community 55 - "Progress"
Cohesion: 0.33
Nodes (5): Benchmarks (this container), Blocky film benchmark (2026-12-14), Cost levers in place, Next, Progress

### Community 63 - "bot.py"
Cohesion: 0.13
Nodes (14): Bot, _build(), cmd_run(), cmd_scan(), main(), Config, load_config(), _merge() (+6 more)

### Community 64 - "film/pipeline.py"
Cohesion: 0.30
Nodes (9): assemble(), _norm(), subtitles_ass(), _ts(), duration(), _clip(), _probe(), test_ass_has_one_event_per_word() (+1 more)

### Community 65 - "Script"
Cohesion: 0.19
Nodes (19): Task 1: Story bible models, Task 4: Per-story cast + SFX + pacing prompt, ArtDirector, cast_spec(), repair_bible(), Scriptwriter, BrandKit, Scene (+11 more)

### Community 66 - "json"
Cohesion: 0.19
Nodes (17): _encode(), _kit_hash(), render_shots(), shot_key(), FakeRunner, jobs(), run(), test_all_jobs_produce_clips() (+9 more)

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 71 - "test_film_audio.py"
Cohesion: 0.21
Nodes (11): loudness(), film_cues(), film_mix(), Line, ShotTime, write_wav(), _shot(), test_cues_spread_over_shots_and_whoosh_on_set_change() (+3 more)

### Community 72 - "check_film"
Cohesion: 0.21
Nodes (14): check_film(), _contact_sheet(), _loud_peak(), narration_length_ok(), _vdetect(), _by_name(), good(), test_black_second_fails() (+6 more)

### Community 74 - "Blocky cinematic story pipeline — design"
Cohesion: 0.12
Nodes (16): Anti-goals (failure even if it technically works), Approaches, Blocky cinematic story pipeline — design, Camera and lighting, Characters, Constraints, Decided by the owner, Design (+8 more)

### Community 75 - "film/pipeline.py"
Cohesion: 0.22
Nodes (11): _jobs(), produce_film(), _safe(), _thumb(), _voice(), FakeRunner, script(), test_deadline_then_resume() (+3 more)

### Community 76 - "time"
Cohesion: 0.42
Nodes (11): PublishingManager, connect(), _ready_project(), test_approve_without_tiktok_connection(), test_direct_post_end_to_end(), test_duplicate_upload_prevented(), test_inbox_upload_is_not_reported_as_published(), test_privacy_must_be_allowed_and_is_not_retried() (+3 more)

### Community 77 - "Accounts"
Cohesion: 0.27
Nodes (5): Accounts, NotConnected, disconnect(), tiktok_callback(), test_not_connected_is_reported()

### Community 85 - "Agent"
Cohesion: 0.24
Nodes (3): Agent, Context, VoiceActor

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 509 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **23 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `Script`, `publishing.py`, `studio/cli.py`, `api.py`, `CharacterSpec`, `Accounts`, `tiktok_studio/tests/conftest.py`, `AnalyticsManager`, `hex_rgb`, `Agent`, `Orchestrator`, `studio/models.py`, `numpy`?**
  _High betweenness centrality (0.070) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11827956989247312 - nodes in this community are weakly interconnected._
- **Why does `CharacterSpec` connect `CharacterSpec` to `Script`, `Renderer`, `studio/cli.py`, `pytest`, `test_story_bible.py`, `studio/models.py`, `Blocky cinematic story pipeline — design`, `api.py`, `test_film_blender.py`, `numpy`, `compositor.py`, `qa.py`, `numpy`, `hex_rgb`, `create_app`, `cinematic.py`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Are the 14 inferred relationships involving `CharacterSpec` (e.g. with `Task 1: Story bible models` and `Global Constraints`) actually correct?**
  _`CharacterSpec` has 14 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.125 - nodes in this community are weakly interconnected._