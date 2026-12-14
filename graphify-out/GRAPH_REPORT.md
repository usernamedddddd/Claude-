# Graph Report - Claude-  (2026-12-14)

## Corpus Check
- 138 files · ~111,277 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1721 nodes · 4600 edges · 79 communities (58 shown, 21 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 347 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `39da2218`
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
- read_wav
- Orchestrator
- bot.py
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
- memebot/cli.py
- DB
- Renderer
- Review Focus
- pytest
- creative.py
- studio/models.py
- test
- api.py
- DealFinder
- CharacterSpec
- memebot — Solana memecoin scanner & trading bot
- test_film_blender.py
- Http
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
- test_bot.py
- film/pipeline.py
- CharacterSpec
- json
- Story bible + cinematic direction (design, approved 2026-12-03)
- World
- .frames
- Camera
- test_film_pipeline.py
- check_film
- JupiterExecutor
- Blocky cinematic story pipeline — design
- film/pipeline.py
- time
- Accounts
- TTS

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 77 edges
2. `CharacterSpec` - 52 edges
3. `Renderer` - 43 edges
4. `Script` - 43 edges
5. `Orchestrator` - 41 edges
6. `box()` - 37 edges
7. `Deal` - 34 edges
8. `run_shot()` - 29 edges
9. `DB` - 28 edges
10. `hex_rgb()` - 28 edges

## Surprising Connections (you probably didn't know these)
- `Task 8: Camera, lighting and effects (Blender)` --references--> `face_y()`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/blender/camera.py
- `Global Constraints` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/models.py
- `Characters` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/specs/2026-12-14-blocky-cinematic-pipeline-design.md → tiktok_studio/studio/models.py
- `Task 6: Blender environment and shot runner` --references--> `run_shot()`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/blender_env.py
- `Pipeline stages (each writes a checkpoint file; each can be re-run alone)` --references--> `TTS`  [INFERRED]
  docs/superpowers/specs/2026-12-14-blocky-cinematic-pipeline-design.md → tiktok_studio/studio/integrations/tts.py

## Import Cycles
- None detected.

## Communities (79 total, 21 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.35
Nodes (13): ExitConfig, exit_signal(), make_snap(), snap(), pos(), test_hold_when_nothing_triggers(), test_liquidity_collapse_exits_first(), test_max_hold_time() (+5 more)

### Community 1 - "sources.py"
Cohesion: 0.10
Nodes (14): clean_text(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml(), _scan_feed(), _tag() (+6 more)

### Community 2 - "Portfolio"
Cohesion: 0.18
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.14
Nodes (21): Config, load_config(), _load_file(), _matches_any(), rank_deals(), score_deal(), deal(), test_category_filter() (+13 more)

### Community 4 - "dealbot/web/app.js"
Cohesion: 0.06
Nodes (63): ago(), CAT, catFilter, directionsUrl(), esc(), fetchJson(), geocode(), init() (+55 more)

### Community 5 - "entry"
Cohesion: 0.04
Nodes (45): chain, entry, allowed_quote_symbols, max_age_minutes, max_liquidity_usd, max_market_cap_usd, max_price_change_m5_pct, min_age_minutes (+37 more)

### Community 6 - "dealbot/cli.py"
Cohesion: 0.15
Nodes (15): Chain, display(), cmd_deals(), cmd_decode(), cmd_export(), cmd_stores(), cmd_test_alert(), cmd_tips() (+7 more)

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

### Community 21 - "read_wav"
Cohesion: 0.16
Nodes (12): Task 4: Word alignment, align_words(), _model(), _norm(), estimate_word_times(), syllables(), read_wav(), test_falls_back_to_estimate_without_whisper() (+4 more)

### Community 22 - "Orchestrator"
Cohesion: 0.12
Nodes (10): main(), Orchestrator, produced(), env(), test_job_retry_backoff_and_stale_recovery(), test_paused_worker_does_not_produce(), test_plan_fills_future_slots_once(), test_script_edit_revalidates_and_requeues() (+2 more)

### Community 23 - "bot.py"
Cohesion: 0.16
Nodes (6): EntryConfig, entry_rejection(), ExitSignal, momentum_score(), test_entry_filters_reject(), test_good_pair_passes()

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.06
Nodes (18): create_app(), approve(), calendar(), edit_character(), edit_script(), get_settings(), media_url(), present() (+10 more)

### Community 26 - "box"
Cohesion: 0.05
Nodes (66): Task 7: Character rig and animation (Blender), face_toward(), main(), place_characters(), render(), add_shake(), bounds(), face_y() (+58 more)

### Community 27 - "Bot"
Cohesion: 0.16
Nodes (3): Bot, Candidate, DexScreener

### Community 28 - "TikTokClient"
Cohesion: 0.11
Nodes (7): chunk_plan(), expires_from(), TikTokClient, TikTokError, total_chunks(), test_authorize_url_and_error_mapping(), test_chunk_plan_follows_tiktok_rules()

### Community 29 - "Deal"
Cohesion: 0.14
Nodes (19): chain_for_osm(), detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Deal, _cents() (+11 more)

### Community 30 - "cinematic.py"
Cohesion: 0.08
Nodes (42): Task 2: Sets, props, shots, lighting, transitions, captions, spring(), is_blinking(), mouth_level(), _ambient(), blurred_set(), _camera(), captions() (+34 more)

### Community 31 - "sets.py"
Cohesion: 0.17
Nodes (12): _glow(), _grad(), _set_base(), draw_prop(), draw_set(), dress_set(), glow(), grad() (+4 more)

### Community 32 - "Http"
Cohesion: 0.14
Nodes (11): build(), export(), is_store_deal(), feed_name(), Sources, run(), SourceStatus, title_key() (+3 more)

### Community 34 - "memebot/cli.py"
Cohesion: 0.29
Nodes (6): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge()

### Community 35 - "DB"
Cohesion: 0.09
Nodes (8): DB, _decode(), _encode(), LLM, LLMError, make_llm(), settings(), db()

### Community 36 - "Renderer"
Cohesion: 0.11
Nodes (12): clamp(), _draw_lines(), draw_text_block(), ease_in_out(), ease_out_back(), ease_out_cubic(), fit_text(), font() (+4 more)

### Community 37 - "Review Focus"
Cohesion: 0.29
Nodes (6): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 3: Character sheet, Task 5: QA, Task 6: Ops

### Community 38 - "pytest"
Cohesion: 0.06
Nodes (54): Review Focus, Task 12: Assembly and subtitles, Task 15: Real benchmark and tuning, Task 16: Worker hand-off (owner approval needed), Task 1: Film script models, Task 2: Series cast store, Task 3: Shot timing, Task 5: Face textures (+46 more)

### Community 39 - "creative.py"
Cohesion: 0.11
Nodes (17): Task 4: Per-story cast + SFX + pacing prompt, Blocky Cinematic Story Pipeline Implementation Plan, Global Constraints, cast_spec(), repair_bible(), Scriptwriter, match_topic(), niche_bank() (+9 more)

### Community 40 - "studio/models.py"
Cohesion: 0.18
Nodes (7): BrandKit, Concept, ConceptBatch, _known(), _or(), SceneTiming, WordTiming

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "api.py"
Cohesion: 0.18
Nodes (8): costs(), integrations(), overview(), _has(), _has_espeak(), project_cost(), report(), test_cost_tracking_and_tts_cache()

### Community 43 - "DealFinder"
Cohesion: 0.15
Nodes (13): DealFinder, find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), Location, Store (+5 more)

### Community 44 - "CharacterSpec"
Cohesion: 0.13
Nodes (14): Agent, project_dir(), Animator, build_plan(), _srt(), VideoEditor, _bts_collage(), _slot_label() (+6 more)

### Community 45 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 46 - "test_film_blender.py"
Cohesion: 0.07
Nodes (51): Task 10: Render driver with resume, Task 11: Audio mix, Pipeline stages (each writes a checkpoint file; each can be re-run alone), blender_python(), run_shot(), face_png(), face_set(), _rgb() (+43 more)

### Community 48 - "tiktok_studio/tests/conftest.py"
Cohesion: 0.10
Nodes (7): Context, _load_dotenv(), Settings, fake_tiktok(), FakeTikTok, make_settings(), orch()

### Community 49 - "PairSnapshot"
Cohesion: 0.22
Nodes (5): Executor, PaperExecutor, Fill, PairSnapshot, Position

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "SafetyConfig"
Cohesion: 0.36
Nodes (5): SafetyConfig, evaluate_report(), RugCheck, SafetyVerdict, test_safety_verdicts()

### Community 52 - "compositor.py"
Cohesion: 0.09
Nodes (23): char_preview(), hex_rgb(), mix(), rounded(), shade(), _accessory(), arm_angles(), _blob() (+15 more)

### Community 53 - "qa.py"
Cohesion: 0.15
Nodes (14): Task 13: Film QA, bible_problems(), detect(), ffprobe(), flicker_jumps(), loudness(), ModerationVerdict, open_ending() (+6 more)

### Community 54 - "studio/models.py"
Cohesion: 0.13
Nodes (14): classify_niche(), ContentStrategist, hook_score(), hook_types(), novelty(), _terms(), TrendResearcher, gen_concepts() (+6 more)

### Community 55 - "Progress"
Cohesion: 0.33
Nodes (5): Benchmarks (this container), Blocky film benchmark (2026-12-14), Cost levers in place, Next, Progress

### Community 63 - "test_bot.py"
Cohesion: 0.21
Nodes (6): Config, make_bot(), Market, raw_pair(), test_buys_safe_token_skips_unsafe_and_takes_profit(), test_liquidity_pull_triggers_exit()

### Community 64 - "film/pipeline.py"
Cohesion: 0.19
Nodes (12): assemble(), _norm(), subtitles_ass(), _ts(), film_mix(), duration(), write_wav(), _clip() (+4 more)

### Community 65 - "CharacterSpec"
Cohesion: 0.18
Nodes (25): Task 1: Story bible models, ArtDirector, CharacterSpec, Scene, Script, SetSpec, character_sheet(), _bible_renderer() (+17 more)

### Community 66 - "json"
Cohesion: 0.29
Nodes (14): shot_key(), FakeRunner, jobs(), run(), test_all_jobs_produce_clips(), test_clip_without_meta_is_rerendered(), test_failed_shot_retried_alone(), test_key_changes_with_blender_kit_source() (+6 more)

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 69 - ".frames"
Cohesion: 0.29
Nodes (4): encode_frames(), _init_worker(), _render_block(), test_flicker_detector()

### Community 71 - "test_film_pipeline.py"
Cohesion: 0.27
Nodes (7): FakeRunner, FakeTTS, script(), test_deadline_then_resume(), test_full_film_passes_qa(), test_short_narration_fails_before_render(), write()

### Community 72 - "check_film"
Cohesion: 0.29
Nodes (11): check_film(), narration_length_ok(), _by_name(), good(), test_black_second_fails(), test_failed_or_pending_shots_fail(), test_good_video_passes(), test_narration_length_bounds() (+3 more)

### Community 73 - "JupiterExecutor"
Cohesion: 0.16
Nodes (3): ExecutionConfig, JupiterExecutor, test_buy_signs_and_sends()

### Community 74 - "Blocky cinematic story pipeline — design"
Cohesion: 0.11
Nodes (17): Anti-goals (failure even if it technically works), Approaches, Blocky cinematic story pipeline — design, Builder's calls (settled after the builder check; owner may correct), Camera and lighting, Characters, Constraints, Decided by the owner (+9 more)

### Community 75 - "film/pipeline.py"
Cohesion: 0.14
Nodes (9): _works(), _encode(), _kit_hash(), render_shots(), _jobs(), produce_film(), _safe(), _thumb() (+1 more)

### Community 76 - "time"
Cohesion: 0.23
Nodes (13): NotConnected, PublishingManager, connect(), _ready_project(), test_approve_without_tiktok_connection(), test_direct_post_end_to_end(), test_duplicate_upload_prevented(), test_inbox_upload_is_not_reported_as_published() (+5 more)

### Community 77 - "Accounts"
Cohesion: 0.16
Nodes (12): Accounts, AnalyticsManager, add_account(), analytics(), analytics_manual(), creator_info(), disconnect(), identity() (+4 more)

### Community 85 - "TTS"
Cohesion: 0.17
Nodes (7): Task 14: `studio film` command (end to end), VoiceActor, kokoro_engine(), TTS, TTSResult, _words_from_chars(), test_elevenlabs_alignment_to_words()

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 510 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `CharacterSpec`, `creative.py`, `api.py`, `time`, `Accounts`, `tiktok_studio/tests/conftest.py`, `compositor.py`, `Orchestrator`, `studio/models.py`, `TikTokClient`?**
  _High betweenness centrality (0.058) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10317460317460317 - nodes in this community are weakly interconnected._
- **Why does `CharacterSpec` connect `CharacterSpec` to `Renderer`, `pytest`, `creative.py`, `studio/models.py`, `Blocky cinematic story pipeline — design`, `api.py`, `CharacterSpec`, `test_film_blender.py`, `compositor.py`, `studio/models.py`, `create_app`, `cinematic.py`?**
  _High betweenness centrality (0.052) - this node is a cross-community bridge._
- **Are the 14 inferred relationships involving `CharacterSpec` (e.g. with `Task 1: Story bible models` and `Global Constraints`) actually correct?**
  _`CharacterSpec` has 14 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1425287356321839 - nodes in this community are weakly interconnected._