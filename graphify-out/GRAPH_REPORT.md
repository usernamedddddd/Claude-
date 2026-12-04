# Graph Report - Claude-  (2026-12-04)

## Corpus Check
- 100 files · ~85,508 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1348 nodes · 3442 edges · 64 communities (43 shown, 21 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 256 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `71264411`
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
- Position
- time
- Deal
- sets.py
- Deal
- test_units_and_api.py
- compositor.py
- DB
- Renderer
- canvas.py
- test_story_bible.py
- field_validator
- test
- Settings
- DealFinder
- Agent
- memebot — Solana memecoin scanner & trading bot
- hex_rgb
- World
- base.py
- JupiterExecutor
- TikTok AI Studio
- TrendResearcher
- qa.py
- creative.py
- Progress
- install.sh script
- tiktok-studio
- bot.py
- api.py
- Story bible + cinematic direction (design, approved 2026-12-03)
- Review Focus
- memebot/cli.py

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 77 edges
2. `Renderer` - 41 edges
3. `Orchestrator` - 39 edges
4. `CharacterSpec` - 36 edges
5. `Script` - 36 edges
6. `Deal` - 34 edges
7. `hex_rgb()` - 28 edges
8. `PairSnapshot` - 27 edges
9. `DB` - 25 edges
10. `World` - 25 edges

## Surprising Connections (you probably didn't know these)
- `Layout` --references--> `PaperExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Layout` --references--> `JupiterExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Story Bible + Cinematic Direction Implementation Plan` --references--> `Script`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/studio/models.py
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `draw_set()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/studio/render/sets.py
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `build_plan()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/studio/agents/production.py

## Import Cycles
- None detected.

## Communities (64 total, 21 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.17
Nodes (20): EntryConfig, ExitConfig, PairSnapshot, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap() (+12 more)

### Community 1 - "sources.py"
Cohesion: 0.11
Nodes (21): clean_text(), _matches_any(), haversine_miles(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit() (+13 more)

### Community 2 - "Portfolio"
Cohesion: 0.18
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
Cohesion: 0.06
Nodes (28): project_dir(), Animator, _srt(), VideoEditor, VoiceActor, ImageGen, estimate_word_times(), kokoro_engine() (+20 more)

### Community 22 - "Orchestrator"
Cohesion: 0.10
Nodes (12): main(), Orchestrator, fake_tiktok(), FakeTikTok, orch(), produced(), test_job_retry_backoff_and_stale_recovery(), test_paused_worker_does_not_produce() (+4 more)

### Community 23 - "cinematic.py"
Cohesion: 0.07
Nodes (47): Task 2: Sets, props, shots, lighting, transitions, captions, clamp(), ease_out_cubic(), spring(), is_blinking(), _ambient(), blurred_set(), _camera() (+39 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.06
Nodes (25): create_app(), add_account(), analytics_manual(), approve(), calendar(), creator_info(), edit_character(), edit_script() (+17 more)

### Community 27 - "Position"
Cohesion: 0.16
Nodes (3): Bot, Candidate, DexScreener

### Community 28 - "time"
Cohesion: 0.06
Nodes (26): Accounts, AnalyticsManager, NotConnected, PublishingManager, analytics(), disconnect(), tiktok_callback(), chunk_plan() (+18 more)

### Community 29 - "Deal"
Cohesion: 0.12
Nodes (19): Chain, chain_for_osm(), detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), _cents() (+11 more)

### Community 31 - "sets.py"
Cohesion: 0.24
Nodes (9): draw_prop(), draw_set(), dress_set(), glow(), grad(), mix(), palette(), rgb() (+1 more)

### Community 32 - "Deal"
Cohesion: 0.13
Nodes (10): build(), export(), is_store_deal(), Http, Deal, Sources, run(), SourceStatus (+2 more)

### Community 33 - "test_units_and_api.py"
Cohesion: 0.16
Nodes (13): ffprobe(), ContentStrategist, hook_score(), hook_types(), novelty(), _terms(), _words_from_chars(), test_full_offline_production() (+5 more)

### Community 34 - "compositor.py"
Cohesion: 0.11
Nodes (11): arm_angles(), encode_frames(), _init_worker(), _render_block(), draw_particles(), _rect(), _star(), build_layers() (+3 more)

### Community 36 - "Renderer"
Cohesion: 0.12
Nodes (9): _bts_collage(), _slot_label(), video(), ease_out_back(), font(), Renderer, RenderPlan, TimedScene (+1 more)

### Community 37 - "canvas.py"
Cohesion: 0.18
Nodes (7): _draw_lines(), draw_text_block(), ease_in_out(), fit_text(), font_path(), rounded(), wrap()

### Community 39 - "test_story_bible.py"
Cohesion: 0.18
Nodes (23): Task 1: Story bible models, build_plan(), bible_problems(), CharacterSpec, Scene, Script, SetSpec, make_settings() (+15 more)

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 43 - "DealFinder"
Cohesion: 0.16
Nodes (10): DealFinder, find_stores(), geocode(), overpass_query(), parse_overpass(), Location, Store, State (+2 more)

### Community 44 - "Agent"
Cohesion: 0.18
Nodes (3): Agent, Context, StoryDesigner

### Community 45 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 46 - "hex_rgb"
Cohesion: 0.25
Nodes (13): char_preview(), hex_rgb(), shade(), _accessory(), _blob(), _dot_face(), _face(), _hair() (+5 more)

### Community 48 - "base.py"
Cohesion: 0.14
Nodes (4): _decode(), LLM, LLMError, make_llm()

### Community 49 - "JupiterExecutor"
Cohesion: 0.11
Nodes (7): ExecutionConfig, Executor, JupiterExecutor, PaperExecutor, Fill, Position, test_buy_signs_and_sends()

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 52 - "TrendResearcher"
Cohesion: 0.36
Nodes (3): classify_niche(), TrendResearcher, TrendItem

### Community 53 - "qa.py"
Cohesion: 0.15
Nodes (12): detect(), flicker_jumps(), loudness(), ModerationVerdict, QualityAssurance, BrandKit, Concept, ConceptBatch (+4 more)

### Community 54 - "creative.py"
Cohesion: 0.13
Nodes (16): Task 4: Per-story cast + SFX + pacing prompt, ArtDirector, cast_spec(), repair_bible(), Scriptwriter, match_topic(), niche_bank(), offline_concepts() (+8 more)

### Community 55 - "Progress"
Cohesion: 0.40
Nodes (4): Benchmarks (this container), Cost levers in place, Next, Progress

### Community 63 - "bot.py"
Cohesion: 0.16
Nodes (6): Config, make_bot(), Market, raw_pair(), test_buys_safe_token_skips_unsafe_and_takes_profit(), test_liquidity_pull_triggers_exit()

### Community 65 - "api.py"
Cohesion: 0.18
Nodes (8): costs(), integrations(), overview(), _has(), _has_espeak(), project_cost(), report(), test_cost_tracking_and_tts_cache()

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
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 422 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `api.py`, `test_units_and_api.py`, `test_story_bible.py`, `Settings`, `Agent`, `hex_rgb`, `TrendResearcher`, `creative.py`, `Orchestrator`, `time`?**
  _High betweenness centrality (0.073) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1066066066066066 - nodes in this community are weakly interconnected._
- **Why does `Renderer` connect `Renderer` to `test_units_and_api.py`, `compositor.py`, `test_story_bible.py`, `Agent`, `numpy`?**
  _High betweenness centrality (0.028) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `CharacterSpec` (e.g. with `Task 1: Story bible models` and `StoryDesigner`) actually correct?**
  _`CharacterSpec` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.125 - nodes in this community are weakly interconnected._