# Graph Report - Claude-  (2026-12-05)

## Corpus Check
- 100 files · ~86,166 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1357 nodes · 3475 edges · 66 communities (48 shown, 18 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 261 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `75d94c4a`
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
- hex_rgb
- numpy
- Orchestrator
- cinematic.py
- studio/web/app.js
- create_app
- bot.py
- Bot
- time
- Deal
- frame
- sets.py
- Http
- test_units_and_api.py
- canvas.py
- base.py
- Renderer
- Agent
- geo.py
- test_story_bible.py
- studio/models.py
- test
- api.py
- DealFinder
- production.py
- memebot — Solana memecoin scanner & trading bot
- Settings
- Context
- JupiterExecutor
- TikTok AI Studio
- json
- font
- qa.py
- offline.py
- Progress
- install.sh script
- tiktok-studio
- bot.py
- Story bible + cinematic direction (design, approved 2026-12-03)
- Review Focus
- memebot/cli.py

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 77 edges
2. `Renderer` - 43 edges
3. `Script` - 40 edges
4. `Orchestrator` - 39 edges
5. `CharacterSpec` - 37 edges
6. `Deal` - 34 edges
7. `hex_rgb()` - 28 edges
8. `PairSnapshot` - 27 edges
9. `DB` - 25 edges
10. `World` - 25 edges

## Surprising Connections (you probably didn't know these)
- `Story Bible + Cinematic Direction Implementation Plan` --references--> `Script`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/studio/models.py
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `test_every_set_kind_shot_and_transition_renders()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/tests/test_story_bible.py
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `test_missing_set_id_falls_back()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/tests/test_story_bible.py
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `test_captions_inside_safe_area()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/tests/test_story_bible.py
- `Task 4: Per-story cast + SFX + pacing prompt` --references--> `test_prompt_states_new_pacing()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/tests/test_story_bible.py

## Import Cycles
- None detected.

## Communities (66 total, 18 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.22
Nodes (17): EntryConfig, ExitConfig, entry_rejection(), exit_signal(), make_snap(), snap(), pos(), test_entry_filters_reject() (+9 more)

### Community 1 - "sources.py"
Cohesion: 0.10
Nodes (21): clean_text(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml(), _scan_feed() (+13 more)

### Community 2 - "Portfolio"
Cohesion: 0.18
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.13
Nodes (21): Config, load_config(), _load_file(), _matches_any(), rank_deals(), score_deal(), deal(), test_category_filter() (+13 more)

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

### Community 20 - "hex_rgb"
Cohesion: 0.06
Nodes (28): char_preview(), hex_rgb(), mix(), shade(), _accessory(), _blob(), _dot_face(), _face() (+20 more)

### Community 21 - "numpy"
Cohesion: 0.09
Nodes (23): estimate_word_times(), kokoro_engine(), syllables(), TTS, TTSResult, _words_from_chars(), _add(), _adsr() (+15 more)

### Community 22 - "Orchestrator"
Cohesion: 0.13
Nodes (9): main(), Orchestrator, test_full_offline_production(), test_job_retry_backoff_and_stale_recovery(), test_paused_worker_does_not_produce(), test_plan_fills_future_slots_once(), test_research_and_strategy_offline(), test_script_edit_revalidates_and_requeues() (+1 more)

### Community 23 - "cinematic.py"
Cohesion: 0.14
Nodes (24): _count_up(), draw_face(), figure(), _figure(), _fit(), _hook_headline(), _horror_layers(), horror_look() (+16 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.06
Nodes (18): create_app(), approve(), calendar(), edit_character(), edit_script(), get_settings(), media_url(), present() (+10 more)

### Community 26 - "bot.py"
Cohesion: 0.16
Nodes (7): Executor, PaperExecutor, Fill, PairSnapshot, Position, ExitSignal, momentum_score()

### Community 27 - "Bot"
Cohesion: 0.16
Nodes (3): Bot, Candidate, DexScreener

### Community 28 - "time"
Cohesion: 0.06
Nodes (26): Accounts, AnalyticsManager, NotConnected, PublishingManager, analytics(), disconnect(), tiktok_callback(), chunk_plan() (+18 more)

### Community 29 - "Deal"
Cohesion: 0.14
Nodes (20): detect_chains(), build(), is_store_deal(), categorize(), enrich(), find_prices(), mentions_location(), Deal (+12 more)

### Community 30 - "frame"
Cohesion: 0.10
Nodes (17): Task 2: Sets, props, shots, lighting, transitions, captions, mouth_level(), _ambient(), blurred_set(), _camera(), captions(), clock(), _clock_face() (+9 more)

### Community 31 - "sets.py"
Cohesion: 0.24
Nodes (9): draw_prop(), draw_set(), dress_set(), glow(), grad(), mix(), palette(), rgb() (+1 more)

### Community 32 - "Http"
Cohesion: 0.29
Nodes (3): geocode(), Http, test_geocode_zip()

### Community 33 - "test_units_and_api.py"
Cohesion: 0.19
Nodes (10): ContentStrategist, hook_score(), hook_types(), novelty(), _terms(), gen_concepts(), test_learned_weights_change_scores(), test_character_sprites_render_and_cache() (+2 more)

### Community 34 - "canvas.py"
Cohesion: 0.15
Nodes (12): clamp(), _draw_lines(), draw_text_block(), ease_in_out(), ease_out_cubic(), fit_text(), rounded(), spring() (+4 more)

### Community 35 - "base.py"
Cohesion: 0.10
Nodes (6): DB, _decode(), _encode(), LLM, LLMError, make_llm()

### Community 36 - "Renderer"
Cohesion: 0.16
Nodes (5): encode_frames(), _init_worker(), _render_block(), Renderer, test_flicker_detector()

### Community 37 - "Agent"
Cohesion: 0.22
Nodes (4): Agent, classify_niche(), TrendResearcher, TrendItem

### Community 38 - "geo.py"
Cohesion: 0.21
Nodes (9): Chain, chain_for_osm(), find_stores(), haversine_miles(), overpass_query(), parse_overpass(), test_chain_for_osm(), test_haversine() (+1 more)

### Community 39 - "test_story_bible.py"
Cohesion: 0.12
Nodes (32): Task 1: Story bible models, Task 3: Character sheet, Task 4: Per-story cast + SFX + pacing prompt, ArtDirector, cast_spec(), repair_bible(), Scriptwriter, produce_script() (+24 more)

### Community 40 - "studio/models.py"
Cohesion: 0.18
Nodes (7): Concept, ConceptBatch, _known(), _or(), SceneTiming, SetSpec, WordTiming

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "api.py"
Cohesion: 0.18
Nodes (8): costs(), integrations(), overview(), _has(), _has_espeak(), project_cost(), report(), test_cost_tracking_and_tts_cache()

### Community 43 - "DealFinder"
Cohesion: 0.26
Nodes (4): DealFinder, Store, State, test_finder_end_to_end()

### Community 44 - "production.py"
Cohesion: 0.09
Nodes (15): project_dir(), Animator, build_plan(), _srt(), VideoEditor, VoiceActor, _bts_collage(), _slot_label() (+7 more)

### Community 45 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.33
Nodes (5): Going live (only after paper results convince you), How it works, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 48 - "Context"
Cohesion: 0.11
Nodes (13): Context, add_account(), analytics_manual(), creator_info(), identity(), refresh_trends(), tiktok_connect(), ctx() (+5 more)

### Community 49 - "JupiterExecutor"
Cohesion: 0.13
Nodes (4): ExecutionConfig, JupiterExecutor, Layout, test_buy_signs_and_sends()

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "json"
Cohesion: 0.20
Nodes (3): export(), fake_http(), test_export_keeps_store_deals_only()

### Community 52 - "font"
Cohesion: 0.22
Nodes (5): ease_out_back(), font(), font_path(), arm_angles(), is_blinking()

### Community 53 - "qa.py"
Cohesion: 0.17
Nodes (11): bible_problems(), detect(), ffprobe(), flicker_jumps(), loudness(), ModerationVerdict, open_ending(), QualityAssurance (+3 more)

### Community 54 - "offline.py"
Cohesion: 0.36
Nodes (7): match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short(), _title_for()

### Community 55 - "Progress"
Cohesion: 0.40
Nodes (4): Benchmarks (this container), Cost levers in place, Next, Progress

### Community 63 - "bot.py"
Cohesion: 0.24
Nodes (6): Config, make_bot(), Market, raw_pair(), test_buys_safe_token_skips_unsafe_and_takes_profit(), test_liquidity_pull_triggers_exit()

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 69 - "Review Focus"
Cohesion: 0.33
Nodes (5): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 5: QA, Task 6: Ops

### Community 70 - "memebot/cli.py"
Cohesion: 0.16
Nodes (11): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge(), SafetyConfig, evaluate_report() (+3 more)

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 424 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `test_units_and_api.py`, `Agent`, `test_story_bible.py`, `api.py`, `Settings`, `Context`, `hex_rgb`, `Orchestrator`, `time`?**
  _High betweenness centrality (0.079) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09634551495016612 - nodes in this community are weakly interconnected._
- **Why does `Orchestrator` connect `Orchestrator` to `test_units_and_api.py`, `test_story_bible.py`, `api.py`, `production.py`, `Context`, `create_app`, `time`?**
  _High betweenness centrality (0.042) - this node is a cross-community bridge._
- **Are the 10 inferred relationships involving `Script` (e.g. with `Story Bible + Cinematic Direction Implementation Plan` and `Task 1: Story bible models`) actually correct?**
  _`Script` has 10 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13446969696969696 - nodes in this community are weakly interconnected._