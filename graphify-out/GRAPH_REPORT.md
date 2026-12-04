# Graph Report - Claude-  (2026-12-04)

## Corpus Check
- 100 files · ~85,476 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1346 nodes · 3439 edges · 71 communities (50 shown, 21 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 255 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `4939d451`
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
- sets.py
- Deal
- test_units_and_api.py
- compositor.py
- DB
- Renderer
- canvas.py
- Http
- test_story_bible.py
- field_validator
- test
- Settings
- DealFinder
- Agent
- PaperExecutor
- hex_rgb
- World
- bot.py
- JupiterExecutor
- TikTok AI Studio
- geo.py
- TrendResearcher
- qa.py
- Script
- Progress
- install.sh script
- tiktok-studio
- memebot/cli.py
- time
- api.py
- _merge
- Story bible + cinematic direction (design, approved 2026-12-03)
- studio/models.py
- Review Focus
- SafetyConfig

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
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `test_every_set_kind_shot_and_transition_renders()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/tests/test_story_bible.py
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `test_missing_set_id_falls_back()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/tests/test_story_bible.py
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `test_captions_inside_safe_area()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/tests/test_story_bible.py
- `Task 3: Character sheet` --references--> `test_character_sheet_has_a_row_per_character()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/tests/test_story_bible.py
- `Task 4: Per-story cast + SFX + pacing prompt` --references--> `test_prompt_states_new_pacing()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/tests/test_story_bible.py

## Import Cycles
- None detected.

## Communities (71 total, 21 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.30
Nodes (14): ExitConfig, exit_signal(), make_snap(), snap(), pos(), test_entry_filters_reject(), test_hold_when_nothing_triggers(), test_liquidity_collapse_exits_first() (+6 more)

### Community 1 - "sources.py"
Cohesion: 0.12
Nodes (19): clean_text(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml(), _scan_feed() (+11 more)

### Community 2 - "Portfolio"
Cohesion: 0.19
Nodes (11): cmd_status(), RiskConfig, ClosedTrade, Position, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss() (+3 more)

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

### Community 20 - "studio/models.py"
Cohesion: 0.28
Nodes (7): match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short(), _title_for()

### Community 21 - "numpy"
Cohesion: 0.06
Nodes (30): project_dir(), Animator, build_plan(), _srt(), VideoEditor, VoiceActor, ImageGen, estimate_word_times() (+22 more)

### Community 22 - "Orchestrator"
Cohesion: 0.11
Nodes (9): main(), Orchestrator, fake_tiktok(), FakeTikTok, orch(), produced(), test_job_retry_backoff_and_stale_recovery(), test_paused_worker_does_not_produce() (+1 more)

### Community 23 - "cinematic.py"
Cohesion: 0.08
Nodes (41): Task 2: Sets, props, shots, lighting, transitions, captions, spring(), is_blinking(), _ambient(), blurred_set(), _camera(), captions(), clock() (+33 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.06
Nodes (22): create_app(), approve(), calendar(), edit_character(), edit_script(), get_settings(), integrations(), media_url() (+14 more)

### Community 26 - "Renderer"
Cohesion: 0.20
Nodes (5): ease_out_back(), font(), font_path(), arm_angles(), mouth_level()

### Community 28 - "TikTokClient"
Cohesion: 0.14
Nodes (4): chunk_plan(), TikTokClient, total_chunks(), test_chunk_plan_follows_tiktok_rules()

### Community 29 - "Deal"
Cohesion: 0.16
Nodes (17): detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Location, _cents(), decode_price() (+9 more)

### Community 30 - "Accounts"
Cohesion: 0.14
Nodes (11): Accounts, add_account(), analytics_manual(), creator_info(), disconnect(), identity(), refresh_trends(), tiktok_callback() (+3 more)

### Community 31 - "sets.py"
Cohesion: 0.20
Nodes (10): _hand_props(), draw_prop(), draw_set(), dress_set(), glow(), grad(), mix(), palette() (+2 more)

### Community 32 - "Deal"
Cohesion: 0.19
Nodes (7): build(), export(), is_store_deal(), Deal, Sources, run(), SourceStatus

### Community 33 - "test_units_and_api.py"
Cohesion: 0.23
Nodes (9): hook_score(), hook_types(), novelty(), _terms(), test_character_sprites_render_and_cache(), test_hook_heuristics(), test_no_two_identical_wide_shots_in_a_row(), test_produce_from_claude_written_script() (+1 more)

### Community 34 - "compositor.py"
Cohesion: 0.18
Nodes (7): draw_particles(), _rect(), _star(), build_layers(), Camera, _gradient(), view()

### Community 35 - "DB"
Cohesion: 0.09
Nodes (10): costs(), project_cost(), report(), DB, _decode(), _encode(), LLM, LLMError (+2 more)

### Community 36 - "Renderer"
Cohesion: 0.15
Nodes (11): _bts_collage(), _slot_label(), StoryDesigner, video(), encode_frames(), _render_block(), Renderer, RenderPlan (+3 more)

### Community 37 - "canvas.py"
Cohesion: 0.12
Nodes (11): clamp(), _draw_lines(), draw_text_block(), ease_in_out(), ease_out_cubic(), fit_text(), rounded(), wrap() (+3 more)

### Community 38 - "Http"
Cohesion: 0.25
Nodes (3): geocode(), Http, test_geocode_zip()

### Community 39 - "test_story_bible.py"
Cohesion: 0.21
Nodes (16): ArtDirector, CharacterSpec, character_sheet(), make_settings(), _bible_renderer(), test_bible_problems_name_each_gap(), test_character_sheet_has_a_row_per_character(), test_every_set_kind_shot_and_transition_renders() (+8 more)

### Community 40 - "field_validator"
Cohesion: 0.26
Nodes (6): Task 1: Story bible models, _known(), _or(), Scene, SetSpec, test_bible_models_tolerate_unknown_names()

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 43 - "DealFinder"
Cohesion: 0.22
Nodes (4): DealFinder, Store, State, test_finder_end_to_end()

### Community 44 - "Agent"
Cohesion: 0.17
Nodes (4): Agent, Context, AnalyticsManager, analytics()

### Community 45 - "PaperExecutor"
Cohesion: 0.15
Nodes (9): Executor, PaperExecutor, Fill, Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot (+1 more)

### Community 46 - "hex_rgb"
Cohesion: 0.25
Nodes (12): char_preview(), hex_rgb(), shade(), _accessory(), _blob(), _dot_face(), _face(), _hair() (+4 more)

### Community 47 - "World"
Cohesion: 0.11
Nodes (9): mix(), Cam, camera_path(), clip_near(), fog(), self_check(), World, world_for() (+1 more)

### Community 48 - "bot.py"
Cohesion: 0.15
Nodes (6): EntryConfig, PairSnapshot, entry_rejection(), ExitSignal, momentum_score(), test_good_pair_passes()

### Community 49 - "JupiterExecutor"
Cohesion: 0.16
Nodes (3): ExecutionConfig, JupiterExecutor, test_buy_signs_and_sends()

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "geo.py"
Cohesion: 0.21
Nodes (9): Chain, chain_for_osm(), find_stores(), haversine_miles(), overpass_query(), parse_overpass(), test_chain_for_osm(), test_haversine() (+1 more)

### Community 52 - "TrendResearcher"
Cohesion: 0.17
Nodes (8): classify_niche(), ContentStrategist, TrendResearcher, gen_concepts(), TrendItem, test_learned_weights_change_scores(), test_plan_fills_future_slots_once(), test_research_and_strategy_offline()

### Community 53 - "qa.py"
Cohesion: 0.20
Nodes (9): bible_problems(), detect(), ffprobe(), flicker_jumps(), loudness(), ModerationVerdict, QualityAssurance, QAReport (+1 more)

### Community 54 - "Script"
Cohesion: 0.22
Nodes (10): Task 4: Per-story cast + SFX + pacing prompt, cast_spec(), repair_bible(), Scriptwriter, produce_script(), Script, test_new_sfx_kinds_are_audible(), test_prompt_states_new_pacing() (+2 more)

### Community 55 - "Progress"
Cohesion: 0.40
Nodes (4): Benchmarks (this container), Cost levers in place, Next, Progress

### Community 63 - "memebot/cli.py"
Cohesion: 0.15
Nodes (14): Bot, _build(), cmd_run(), cmd_scan(), main(), Config, load_config(), DexScreener (+6 more)

### Community 64 - "time"
Cohesion: 0.27
Nodes (14): NotConnected, PublishingManager, connect(), _ready_project(), test_approve_without_tiktok_connection(), test_authorize_url_and_error_mapping(), test_direct_post_end_to_end(), test_duplicate_upload_prevented() (+6 more)

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 68 - "studio/models.py"
Cohesion: 0.33
Nodes (5): BrandKit, Concept, ConceptBatch, SceneTiming, WordTiming

### Community 69 - "Review Focus"
Cohesion: 0.29
Nodes (6): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 3: Character sheet, Task 5: QA, Task 6: Ops

### Community 70 - "SafetyConfig"
Cohesion: 0.38
Nodes (4): SafetyConfig, evaluate_report(), SafetyVerdict, test_safety_verdicts()

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 423 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `time`, `api.py`, `test_units_and_api.py`, `DB`, `test_story_bible.py`, `Settings`, `Agent`, `hex_rgb`, `TrendResearcher`, `Orchestrator`, `Script`, `Accounts`?**
  _High betweenness centrality (0.097) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.125 - nodes in this community are weakly interconnected._
- **Why does `Orchestrator` connect `Orchestrator` to `time`, `api.py`, `test_units_and_api.py`, `test_story_bible.py`, `Agent`, `TrendResearcher`, `Script`, `create_app`?**
  _High betweenness centrality (0.053) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `CharacterSpec` (e.g. with `Task 1: Story bible models` and `StoryDesigner`) actually correct?**
  _`CharacterSpec` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11904761904761904 - nodes in this community are weakly interconnected._