# Graph Report - Claude-  (2026-12-04)

## Corpus Check
- 100 files · ~85,167 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1340 nodes · 3428 edges · 70 communities (50 shown, 20 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 256 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c688683e`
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
- studio/models.py
- numpy
- Orchestrator
- cinematic.py
- studio/web/app.js
- create_app
- Renderer
- Position
- TikTokClient
- Deal
- Accounts
- json
- Deal
- test_units_and_api.py
- compositor.py
- DB
- CharacterSpec
- canvas.py
- Http
- Script
- field_validator
- test
- pipeline.py
- math
- Agent
- production.py
- spring
- World
- bot.py
- JupiterExecutor
- TikTok AI Studio
- sets.py
- frame
- api.py
- Review Focus
- Progress
- install.sh script
- tiktok-studio
- test_bot.py
- time
- publishing.py
- memebot/cli.py
- Story bible + cinematic direction (design, approved 2026-12-03)
- memebot — Solana memecoin scanner & trading bot
- AnalyticsManager

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 77 edges
2. `Renderer` - 40 edges
3. `Orchestrator` - 39 edges
4. `CharacterSpec` - 38 edges
5. `Script` - 36 edges
6. `Deal` - 34 edges
7. `hex_rgb()` - 28 edges
8. `PairSnapshot` - 27 edges
9. `DB` - 25 edges
10. `World` - 25 edges

## Surprising Connections (you probably didn't know these)
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `set_image()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/studio/render/cinematic.py
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `_set_base()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/studio/render/cinematic.py
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `_figure()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/studio/render/cinematic.py
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `_figures()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/studio/render/cinematic.py
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `captions()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/studio/render/cinematic.py

## Import Cycles
- None detected.

## Communities (70 total, 20 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.22
Nodes (18): EntryConfig, ExitConfig, exit_signal(), ExitSignal, momentum_score(), make_snap(), snap(), pos() (+10 more)

### Community 1 - "sources.py"
Cohesion: 0.12
Nodes (19): clean_text(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml(), _scan_feed() (+11 more)

### Community 2 - "Portfolio"
Cohesion: 0.20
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

### Community 20 - "studio/models.py"
Cohesion: 0.16
Nodes (13): cast_spec(), match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short(), _title_for() (+5 more)

### Community 21 - "numpy"
Cohesion: 0.15
Nodes (18): flicker_jumps(), _add(), _adsr(), duration(), envelope(), generate_music(), _hat(), _kick() (+10 more)

### Community 22 - "Orchestrator"
Cohesion: 0.06
Nodes (28): bible_problems(), detect(), ffprobe(), loudness(), ModerationVerdict, QualityAssurance, classify_niche(), ContentStrategist (+20 more)

### Community 23 - "cinematic.py"
Cohesion: 0.20
Nodes (20): clock(), _clock_face(), _count_up(), _fit(), _hook_headline(), _horror_layers(), horror_look(), _insert_clock() (+12 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.06
Nodes (18): create_app(), approve(), calendar(), edit_character(), edit_script(), get_settings(), media_url(), present() (+10 more)

### Community 26 - "Renderer"
Cohesion: 0.29
Nodes (3): ease_out_back(), font(), Renderer

### Community 27 - "Position"
Cohesion: 0.14
Nodes (3): Bot, Candidate, DexScreener

### Community 28 - "TikTokClient"
Cohesion: 0.13
Nodes (3): TikTokClient, TikTokError, test_authorize_url_and_error_mapping()

### Community 29 - "Deal"
Cohesion: 0.12
Nodes (20): Chain, chain_for_osm(), detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Location (+12 more)

### Community 30 - "Accounts"
Cohesion: 0.22
Nodes (10): Accounts, add_account(), analytics_manual(), creator_info(), disconnect(), identity(), refresh_trends(), tiktok_callback() (+2 more)

### Community 31 - "json"
Cohesion: 0.20
Nodes (4): DealFinder, Store, State, test_finder_end_to_end()

### Community 32 - "Deal"
Cohesion: 0.19
Nodes (7): build(), export(), is_store_deal(), Deal, Sources, run(), SourceStatus

### Community 33 - "test_units_and_api.py"
Cohesion: 0.11
Nodes (10): VoiceActor, estimate_word_times(), kokoro_engine(), syllables(), TTS, TTSResult, _words_from_chars(), test_elevenlabs_alignment_to_words() (+2 more)

### Community 34 - "compositor.py"
Cohesion: 0.17
Nodes (4): build_layers(), Camera, _gradient(), view()

### Community 35 - "DB"
Cohesion: 0.09
Nodes (10): costs(), project_cost(), report(), DB, _decode(), _encode(), LLM, LLMError (+2 more)

### Community 36 - "CharacterSpec"
Cohesion: 0.19
Nodes (17): Task 2: Sets, props, shots, lighting, transitions, captions, project_dir(), build_plan(), _slot_label(), StoryDesigner, video(), CharacterSpec, RenderPlan (+9 more)

### Community 37 - "canvas.py"
Cohesion: 0.15
Nodes (11): clamp(), _draw_lines(), draw_text_block(), ease_in_out(), ease_out_cubic(), fit_text(), font_path(), rounded() (+3 more)

### Community 38 - "Http"
Cohesion: 0.16
Nodes (9): find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), Http, test_geocode_zip(), test_haversine() (+1 more)

### Community 39 - "Script"
Cohesion: 0.17
Nodes (21): Task 1: Story bible models, Task 4: Per-story cast + SFX + pacing prompt, ArtDirector, repair_bible(), Scriptwriter, produce_script(), Scene, Script (+13 more)

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "pipeline.py"
Cohesion: 0.12
Nodes (4): _load_dotenv(), Settings, fake_tiktok(), FakeTikTok

### Community 43 - "math"
Cohesion: 0.17
Nodes (7): captions(), draw_particles(), _rect(), _star(), camera_path(), world_for(), test_every_environment_has_a_world()

### Community 45 - "production.py"
Cohesion: 0.14
Nodes (5): Animator, _srt(), VideoEditor, ImageGen, character_sheet()

### Community 46 - "spring"
Cohesion: 0.20
Nodes (10): spring(), arm_angles(), is_blinking(), draw_face(), figure(), _figure(), _figures(), _insert_closeup() (+2 more)

### Community 47 - "World"
Cohesion: 0.08
Nodes (21): _bts_collage(), char_preview(), hex_rgb(), mix(), shade(), _accessory(), _blob(), _dot_face() (+13 more)

### Community 48 - "bot.py"
Cohesion: 0.14
Nodes (7): Executor, PaperExecutor, Fill, PairSnapshot, Position, entry_rejection(), Layout

### Community 49 - "JupiterExecutor"
Cohesion: 0.16
Nodes (3): ExecutionConfig, JupiterExecutor, test_buy_signs_and_sends()

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "sets.py"
Cohesion: 0.24
Nodes (9): draw_prop(), draw_set(), dress_set(), glow(), grad(), mix(), palette(), rgb() (+1 more)

### Community 52 - "frame"
Cohesion: 0.13
Nodes (10): _ambient(), blurred_set(), _dashboard(), frame(), _glow(), _grad(), _hand_props(), resolve_set() (+2 more)

### Community 53 - "api.py"
Cohesion: 0.20
Nodes (5): NotConnected, integrations(), overview(), _has(), _has_espeak()

### Community 54 - "Review Focus"
Cohesion: 0.25
Nodes (7): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 3: Character sheet, Task 5: QA, Task 6: Ops, test_character_sheet_has_a_row_per_character()

### Community 55 - "Progress"
Cohesion: 0.40
Nodes (4): Benchmarks (this container), Cost levers in place, Next, Progress

### Community 63 - "test_bot.py"
Cohesion: 0.26
Nodes (6): Config, make_bot(), Market, raw_pair(), test_buys_safe_token_skips_unsafe_and_takes_profit(), test_liquidity_pull_triggers_exit()

### Community 64 - "time"
Cohesion: 0.35
Nodes (12): PublishingManager, connect(), _ready_project(), test_approve_without_tiktok_connection(), test_direct_post_end_to_end(), test_duplicate_upload_prevented(), test_inbox_upload_is_not_reported_as_published(), test_not_connected_is_reported() (+4 more)

### Community 65 - "publishing.py"
Cohesion: 0.13
Nodes (5): chunk_plan(), expires_from(), total_chunks(), SecretBox, test_chunk_plan_follows_tiktok_rules()

### Community 66 - "memebot/cli.py"
Cohesion: 0.15
Nodes (11): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge(), SafetyConfig, evaluate_report() (+3 more)

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 68 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.33
Nodes (5): Going live (only after paper results convince you), How it works, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 421 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **20 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `test_units_and_api.py`, `DB`, `CharacterSpec`, `AnalyticsManager`, `Script`, `pipeline.py`, `Agent`, `World`, `api.py`, `Orchestrator`, `TikTokClient`, `Accounts`?**
  _High betweenness centrality (0.070) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.125 - nodes in this community are weakly interconnected._
- **Why does `Renderer` connect `Renderer` to `test_units_and_api.py`, `compositor.py`, `CharacterSpec`, `canvas.py`, `Script`, `math`, `production.py`, `World`, `numpy`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Renderer` (e.g. with `StoryDesigner` and `CharacterSpec`) actually correct?**
  _`Renderer` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11904761904761904 - nodes in this community are weakly interconnected._