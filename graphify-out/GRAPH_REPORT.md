# Graph Report - Claude-  (2026-12-14)

## Corpus Check
- 137 files · ~108,339 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1698 nodes · 4534 edges · 79 communities (58 shown, 21 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 352 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `821029e5`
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
- Bot
- time
- Deal
- cinematic.py
- sets.py
- Http
- test_units_and_api.py
- canvas.py
- base.py
- Renderer
- studio/pipeline.py
- FilmScript
- CharacterSpec
- studio/models.py
- test
- api.py
- DealFinder
- production.py
- memebot — Solana memecoin scanner & trading bot
- test_film_blender.py
- numpy
- Context
- JupiterExecutor
- TikTok AI Studio
- pathlib
- compositor.py
- qa.py
- offline.py
- Progress
- install.sh script
- tiktok-studio
- bot.py
- film/pipeline.py
- Script
- json
- Story bible + cinematic direction (design, approved 2026-12-03)
- World
- Review Focus
- memebot/cli.py
- test_film_audio.py
- check_film
- Blocky cinematic story pipeline — design
- test_film_pipeline.py
- studio/models.py
- Design
- Blocky Cinematic Story Pipeline Implementation Plan

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 77 edges
2. `CharacterSpec` - 52 edges
3. `Script` - 43 edges
4. `Renderer` - 43 edges
5. `Orchestrator` - 41 edges
6. `box()` - 37 edges
7. `Deal` - 34 edges
8. `DB` - 28 edges
9. `solid()` - 28 edges
10. `FilmScript` - 28 edges

## Surprising Connections (you probably didn't know these)
- `Task 6: Blender environment and shot runner` --references--> `run_shot()`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/blender_env.py
- `Task 3: Shot timing` --references--> `Line`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/models.py
- `Global Constraints` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/models.py
- `Characters` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/specs/2026-12-14-blocky-cinematic-pipeline-design.md → tiktok_studio/studio/models.py
- `Task 3: Character sheet` --references--> `produce_script()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/studio/cli.py

## Import Cycles
- None detected.

## Communities (79 total, 21 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.16
Nodes (19): EntryConfig, ExitConfig, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap(), snap() (+11 more)

### Community 1 - "sources.py"
Cohesion: 0.12
Nodes (17): clean_text(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml(), _scan_feed(), _tag() (+9 more)

### Community 2 - "Portfolio"
Cohesion: 0.18
Nodes (11): cmd_status(), RiskConfig, ClosedTrade, Position, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss() (+3 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.13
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

### Community 20 - "world3d.py"
Cohesion: 0.13
Nodes (9): mix(), base_sprite(), Cam, camera_path(), clip_near(), fog(), self_check(), world_for() (+1 more)

### Community 21 - "numpy"
Cohesion: 0.08
Nodes (21): Task 14: `studio film` command (end to end), Task 4: Word alignment, VoiceActor, align_words(), _model(), _norm(), estimate_word_times(), kokoro_engine() (+13 more)

### Community 22 - "Orchestrator"
Cohesion: 0.13
Nodes (9): main(), Orchestrator, env(), test_job_retry_backoff_and_stale_recovery(), test_paused_worker_does_not_produce(), test_plan_fills_future_slots_once(), test_script_edit_revalidates_and_requeues(), test_produce_from_claude_written_script() (+1 more)

### Community 23 - "hex_rgb"
Cohesion: 0.23
Nodes (15): char_preview(), hex_rgb(), shade(), _accessory(), _blob(), _dot_face(), _face(), _hair() (+7 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.06
Nodes (25): create_app(), add_account(), analytics_manual(), approve(), calendar(), creator_info(), edit_character(), edit_script() (+17 more)

### Community 26 - "box"
Cohesion: 0.05
Nodes (65): Task 7: Character rig and animation (Blender), Task 8: Camera, lighting and effects (Blender), face_toward(), main(), place_characters(), render(), add_shake(), bounds() (+57 more)

### Community 27 - "Bot"
Cohesion: 0.14
Nodes (3): Bot, Candidate, DexScreener

### Community 28 - "time"
Cohesion: 0.06
Nodes (26): Accounts, AnalyticsManager, NotConnected, PublishingManager, analytics(), disconnect(), tiktok_callback(), chunk_plan() (+18 more)

### Community 29 - "Deal"
Cohesion: 0.15
Nodes (18): detect_chains(), is_store_deal(), categorize(), enrich(), find_prices(), mentions_location(), Deal, _cents() (+10 more)

### Community 30 - "cinematic.py"
Cohesion: 0.09
Nodes (36): Task 2: Sets, props, shots, lighting, transitions, captions, _ambient(), blurred_set(), _camera(), captions(), clock(), _clock_face(), _dashboard() (+28 more)

### Community 31 - "sets.py"
Cohesion: 0.24
Nodes (9): draw_prop(), draw_set(), dress_set(), glow(), grad(), mix(), palette(), rgb() (+1 more)

### Community 32 - "Http"
Cohesion: 0.15
Nodes (6): Http, feed_name(), Sources, run(), SourceStatus, test_fetch_all_reports_status_and_dedupes()

### Community 33 - "test_units_and_api.py"
Cohesion: 0.33
Nodes (6): hook_score(), hook_types(), novelty(), _terms(), test_character_sprites_render_and_cache(), test_hook_heuristics()

### Community 34 - "canvas.py"
Cohesion: 0.11
Nodes (16): clamp(), _draw_lines(), draw_text_block(), ease_in_out(), ease_out_cubic(), fit_text(), font_path(), rounded() (+8 more)

### Community 35 - "base.py"
Cohesion: 0.08
Nodes (8): Context, DB, _decode(), _encode(), LLM, LLMError, make_llm(), db()

### Community 36 - "Renderer"
Cohesion: 0.13
Nodes (10): _bts_collage(), _slot_label(), StoryDesigner, video(), ease_out_back(), font(), Renderer, RenderPlan (+2 more)

### Community 37 - "studio/pipeline.py"
Cohesion: 0.14
Nodes (8): classify_niche(), ContentStrategist, TrendResearcher, gen_concepts(), TrendItem, test_full_offline_production(), test_learned_weights_change_scores(), test_research_and_strategy_offline()

### Community 38 - "FilmScript"
Cohesion: 0.06
Nodes (46): Review Focus, Task 10: Render driver with resume, Task 12: Assembly and subtitles, Task 15: Real benchmark and tuning, Task 16: Worker hand-off (owner approval needed), Task 1: Film script models, Task 2: Series cast store, Task 3: Shot timing (+38 more)

### Community 39 - "CharacterSpec"
Cohesion: 0.21
Nodes (20): Task 1: Story bible models, CharacterSpec, Scene, SetSpec, _bible_renderer(), test_bible_models_tolerate_unknown_names(), test_bible_problems_name_each_gap(), test_character_sheet_has_a_row_per_character() (+12 more)

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "api.py"
Cohesion: 0.18
Nodes (8): costs(), integrations(), overview(), _has(), _has_espeak(), project_cost(), report(), test_cost_tracking_and_tts_cache()

### Community 43 - "DealFinder"
Cohesion: 0.14
Nodes (14): chain_for_osm(), DealFinder, find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), Location (+6 more)

### Community 44 - "production.py"
Cohesion: 0.14
Nodes (6): Agent, Animator, build_plan(), _srt(), VideoEditor, ImageGen

### Community 45 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 46 - "test_film_blender.py"
Cohesion: 0.15
Nodes (21): blender_python(), run_shot(), _works(), cam_job(), char_job(), job(), mean(), settings() (+13 more)

### Community 47 - "numpy"
Cohesion: 0.19
Nodes (17): Task 11: Audio mix, film_mix(), _add(), _adsr(), envelope(), generate_music(), _hat(), _kick() (+9 more)

### Community 48 - "Context"
Cohesion: 0.13
Nodes (7): _load_dotenv(), Settings, fake_tiktok(), FakeTikTok, make_settings(), orch(), produced()

### Community 49 - "JupiterExecutor"
Cohesion: 0.15
Nodes (7): ExecutionConfig, Executor, JupiterExecutor, PaperExecutor, Fill, PairSnapshot, test_buy_signs_and_sends()

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "pathlib"
Cohesion: 0.18
Nodes (4): Chain, build(), export(), test_export_keeps_store_deals_only()

### Community 52 - "compositor.py"
Cohesion: 0.11
Nodes (11): arm_angles(), encode_frames(), _init_worker(), _render_block(), draw_particles(), _rect(), _star(), build_layers() (+3 more)

### Community 53 - "qa.py"
Cohesion: 0.16
Nodes (13): Task 13: Film QA, bible_problems(), detect(), ffprobe(), flicker_jumps(), loudness(), ModerationVerdict, open_ending() (+5 more)

### Community 54 - "offline.py"
Cohesion: 0.33
Nodes (7): match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short(), _title_for()

### Community 55 - "Progress"
Cohesion: 0.40
Nodes (4): Benchmarks (this container), Cost levers in place, Next, Progress

### Community 63 - "bot.py"
Cohesion: 0.21
Nodes (6): Config, make_bot(), Market, raw_pair(), test_buys_safe_token_skips_unsafe_and_takes_profit(), test_liquidity_pull_triggers_exit()

### Community 64 - "film/pipeline.py"
Cohesion: 0.20
Nodes (15): project_dir(), assemble(), _norm(), subtitles_ass(), _ts(), _jobs(), produce_film(), _safe() (+7 more)

### Community 65 - "Script"
Cohesion: 0.18
Nodes (13): Task 4: Per-story cast + SFX + pacing prompt, Builder's calls (settled after the builder check; owner may correct), Pipeline stages (each writes a checkpoint file; each can be re-run alone), ArtDirector, cast_spec(), repair_bible(), Scriptwriter, produce_script() (+5 more)

### Community 66 - "json"
Cohesion: 0.23
Nodes (14): _encode(), render_shots(), shot_key(), FakeRunner, jobs(), run(), test_all_jobs_produce_clips(), test_failed_shot_retried_alone() (+6 more)

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 69 - "Review Focus"
Cohesion: 0.29
Nodes (6): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 3: Character sheet, Task 5: QA, Task 6: Ops

### Community 70 - "memebot/cli.py"
Cohesion: 0.15
Nodes (11): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge(), SafetyConfig, evaluate_report() (+3 more)

### Community 71 - "test_film_audio.py"
Cohesion: 0.23
Nodes (13): film_cues(), Line, plan_shots(), ShotTime, _shot(), test_cues_spread_over_shots_and_whoosh_on_set_change(), test_more_cues_than_shots_reuse_last_shot(), line() (+5 more)

### Community 72 - "check_film"
Cohesion: 0.21
Nodes (14): check_film(), _contact_sheet(), _loud_peak(), narration_length_ok(), _vdetect(), _by_name(), good(), test_black_second_fails() (+6 more)

### Community 74 - "Blocky cinematic story pipeline — design"
Cohesion: 0.20
Nodes (9): Anti-goals (failure even if it technically works), Approaches, Blocky cinematic story pipeline — design, Constraints, Decided by the owner, Goals, Intent, Left to the builder (+1 more)

### Community 75 - "test_film_pipeline.py"
Cohesion: 0.40
Nodes (6): FakeRunner, script(), test_deadline_then_resume(), test_full_film_passes_qa(), test_short_narration_fails_before_render(), write()

### Community 76 - "studio/models.py"
Cohesion: 0.39
Nodes (5): BrandKit, Concept, ConceptBatch, SceneTiming, WordTiming

### Community 77 - "Design"
Cohesion: 0.29
Nodes (7): Camera and lighting, Characters, Design, Hand-off to publishing, Module layout, Sets and props, Testing

## Knowledge Gaps
- **3 isolated node(s):** `tiktok-studio`, `dealbot`, `memebot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 503 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `Script`, `test_units_and_api.py`, `base.py`, `studio/pipeline.py`, `CharacterSpec`, `api.py`, `Context`, `Orchestrator`, `hex_rgb`, `time`?**
  _High betweenness centrality (0.056) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `tiktok-studio`, `dealbot`, `memebot` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11724137931034483 - nodes in this community are weakly interconnected._
- **Why does `CharacterSpec` connect `CharacterSpec` to `Script`, `canvas.py`, `test_units_and_api.py`, `Renderer`, `FilmScript`, `studio/models.py`, `api.py`, `production.py`, `Design`, `Blocky Cinematic Story Pipeline Implementation Plan`, `studio/models.py`, `test_film_blender.py`, `compositor.py`, `hex_rgb`, `create_app`, `cinematic.py`?**
  _High betweenness centrality (0.050) - this node is a cross-community bridge._
- **Are the 14 inferred relationships involving `CharacterSpec` (e.g. with `Task 1: Story bible models` and `Global Constraints`) actually correct?**
  _`CharacterSpec` has 14 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12878787878787878 - nodes in this community are weakly interconnected._