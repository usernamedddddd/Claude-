# Graph Report - Claude-  (2026-12-05)

## Corpus Check
- 100 files · ~86,001 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1356 nodes · 3466 edges · 67 communities (48 shown, 19 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 253 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d9694b0f`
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
- cinematic.py
- studio/web/app.js
- create_app
- bot.py
- DexScreener
- publishing.py
- Deal
- Position
- sets.py
- Deal
- test_units_and_api.py
- compositor.py
- DB
- Renderer
- Accounts
- time
- test_story_bible.py
- studio/models.py
- test
- api.py
- DealFinder
- production.py
- memebot — Solana memecoin scanner & trading bot
- hex_rgb
- World
- base.py
- JupiterExecutor
- TikTok AI Studio
- export.py
- math
- qa.py
- creative.py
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
3. `Orchestrator` - 39 edges
4. `CharacterSpec` - 36 edges
5. `Script` - 36 edges
6. `Deal` - 34 edges
7. `hex_rgb()` - 28 edges
8. `PairSnapshot` - 27 edges
9. `DB` - 25 edges
10. `World` - 25 edges

## Surprising Connections (you probably didn't know these)
- `Task 4: Per-story cast + SFX + pacing prompt` --references--> `cast_spec()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/studio/agents/creative.py
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `test_every_set_kind_shot_and_transition_renders()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/tests/test_story_bible.py
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `test_missing_set_id_falls_back()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/tests/test_story_bible.py
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `test_captions_inside_safe_area()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/tests/test_story_bible.py
- `Task 3: Character sheet` --references--> `test_character_sheet_has_a_row_per_character()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/tests/test_story_bible.py

## Import Cycles
- None detected.

## Communities (67 total, 19 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.32
Nodes (14): ExitConfig, exit_signal(), ExitSignal, make_snap(), snap(), pos(), test_hold_when_nothing_triggers(), test_liquidity_collapse_exits_first() (+6 more)

### Community 1 - "sources.py"
Cohesion: 0.11
Nodes (19): clean_text(), haversine_miles(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml(), _scan_feed() (+11 more)

### Community 2 - "Portfolio"
Cohesion: 0.25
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
Cohesion: 0.22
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
Cohesion: 0.14
Nodes (9): mix(), base_sprite(), Cam, camera_path(), clip_near(), fog(), self_check(), world_for() (+1 more)

### Community 21 - "numpy"
Cohesion: 0.20
Nodes (15): _add(), _adsr(), duration(), envelope(), generate_music(), _hat(), _kick(), _lowpass() (+7 more)

### Community 22 - "Orchestrator"
Cohesion: 0.07
Nodes (18): classify_niche(), ContentStrategist, TrendResearcher, main(), produce_script(), TrendItem, Orchestrator, fake_tiktok() (+10 more)

### Community 23 - "cinematic.py"
Cohesion: 0.08
Nodes (38): Task 2: Sets, props, shots, lighting, transitions, captions, mouth_level(), _ambient(), blurred_set(), _camera(), captions(), clock(), _clock_face() (+30 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.05
Nodes (26): create_app(), add_account(), analytics_manual(), approve(), calendar(), creator_info(), edit_character(), edit_script() (+18 more)

### Community 26 - "bot.py"
Cohesion: 0.15
Nodes (7): Candidate, EntryConfig, PairSnapshot, entry_rejection(), momentum_score(), test_entry_filters_reject(), test_good_pair_passes()

### Community 28 - "publishing.py"
Cohesion: 0.09
Nodes (7): chunk_plan(), expires_from(), TikTokClient, TikTokError, total_chunks(), test_authorize_url_and_error_mapping(), test_chunk_plan_follows_tiktok_rules()

### Community 29 - "Deal"
Cohesion: 0.13
Nodes (20): Chain, chain_for_osm(), detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Deal (+12 more)

### Community 30 - "Position"
Cohesion: 0.18
Nodes (5): Bot, Executor, PaperExecutor, Fill, Position

### Community 31 - "sets.py"
Cohesion: 0.24
Nodes (9): draw_prop(), draw_set(), dress_set(), glow(), grad(), mix(), palette(), rgb() (+1 more)

### Community 32 - "Deal"
Cohesion: 0.15
Nodes (6): Http, feed_name(), Sources, run(), SourceStatus, test_fetch_all_reports_status_and_dedupes()

### Community 33 - "test_units_and_api.py"
Cohesion: 0.11
Nodes (14): hook_score(), hook_types(), novelty(), _terms(), estimate_word_times(), kokoro_engine(), syllables(), TTS (+6 more)

### Community 34 - "compositor.py"
Cohesion: 0.09
Nodes (17): clamp(), _draw_lines(), draw_text_block(), ease_in_out(), ease_out_cubic(), fit_text(), font_path(), rounded() (+9 more)

### Community 35 - "DB"
Cohesion: 0.16
Nodes (7): costs(), project_cost(), report(), DB, _decode(), _encode(), test_cost_tracking_and_tts_cache()

### Community 36 - "Renderer"
Cohesion: 0.14
Nodes (7): video(), ease_out_back(), font(), self_check(), Renderer, TimedScene, test_cinematic_style_renders_every_shot()

### Community 37 - "Accounts"
Cohesion: 0.18
Nodes (6): Accounts, AnalyticsManager, analytics(), disconnect(), tiktok_callback(), SecretBox

### Community 38 - "time"
Cohesion: 0.29
Nodes (13): NotConnected, PublishingManager, connect(), _ready_project(), test_approve_without_tiktok_connection(), test_direct_post_end_to_end(), test_duplicate_upload_prevented(), test_inbox_upload_is_not_reported_as_published() (+5 more)

### Community 39 - "test_story_bible.py"
Cohesion: 0.14
Nodes (30): Task 1: Story bible models, Task 4: Per-story cast + SFX + pacing prompt, ArtDirector, repair_bible(), bible_problems(), CharacterSpec, Scene, Script (+22 more)

### Community 40 - "studio/models.py"
Cohesion: 0.16
Nodes (8): BrandKit, Concept, ConceptBatch, _known(), _or(), QAReport, SceneTiming, WordTiming

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "api.py"
Cohesion: 0.10
Nodes (6): integrations(), overview(), _has(), _has_espeak(), _load_dotenv(), Settings

### Community 43 - "DealFinder"
Cohesion: 0.16
Nodes (10): DealFinder, find_stores(), geocode(), overpass_query(), parse_overpass(), Location, Store, State (+2 more)

### Community 44 - "production.py"
Cohesion: 0.10
Nodes (12): Agent, project_dir(), Animator, build_plan(), _srt(), VideoEditor, VoiceActor, _bts_collage() (+4 more)

### Community 45 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 46 - "hex_rgb"
Cohesion: 0.25
Nodes (12): char_preview(), hex_rgb(), shade(), _accessory(), _blob(), _dot_face(), _face(), _hair() (+4 more)

### Community 48 - "base.py"
Cohesion: 0.12
Nodes (4): Context, LLM, LLMError, make_llm()

### Community 49 - "JupiterExecutor"
Cohesion: 0.16
Nodes (3): ExecutionConfig, JupiterExecutor, test_buy_signs_and_sends()

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "export.py"
Cohesion: 0.19
Nodes (4): build(), export(), is_store_deal(), test_export_keeps_store_deals_only()

### Community 52 - "math"
Cohesion: 0.20
Nodes (9): spring(), arm_angles(), is_blinking(), figure(), _figures(), _insert_closeup(), draw_particles(), _rect() (+1 more)

### Community 53 - "qa.py"
Cohesion: 0.15
Nodes (11): detect(), ffprobe(), flicker_jumps(), loudness(), ModerationVerdict, open_ending(), QualityAssurance, story_ending() (+3 more)

### Community 54 - "creative.py"
Cohesion: 0.20
Nodes (10): cast_spec(), Scriptwriter, match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short() (+2 more)

### Community 55 - "Progress"
Cohesion: 0.40
Nodes (4): Benchmarks (this container), Cost levers in place, Next, Progress

### Community 63 - "bot.py"
Cohesion: 0.26
Nodes (6): Config, make_bot(), Market, raw_pair(), test_buys_safe_token_skips_unsafe_and_takes_profit(), test_liquidity_pull_triggers_exit()

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 69 - "Review Focus"
Cohesion: 0.29
Nodes (6): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 3: Character sheet, Task 5: QA, Task 6: Ops

### Community 70 - "memebot/cli.py"
Cohesion: 0.15
Nodes (11): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge(), SafetyConfig, evaluate_report() (+3 more)

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 424 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `test_units_and_api.py`, `DB`, `Accounts`, `time`, `test_story_bible.py`, `api.py`, `hex_rgb`, `base.py`, `Orchestrator`, `publishing.py`?**
  _High betweenness centrality (0.087) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10887096774193548 - nodes in this community are weakly interconnected._
- **Why does `Renderer` connect `Renderer` to `test_units_and_api.py`, `compositor.py`, `test_story_bible.py`, `production.py`, `hex_rgb`, `qa.py`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `CharacterSpec` (e.g. with `Task 1: Story bible models` and `StoryDesigner`) actually correct?**
  _`CharacterSpec` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11942959001782531 - nodes in this community are weakly interconnected._