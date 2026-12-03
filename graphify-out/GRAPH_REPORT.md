# Graph Report - Claude-  (2026-12-03)

## Corpus Check
- 100 files · ~84,449 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1332 nodes · 3412 edges · 70 communities (47 shown, 23 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 266 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `be5e91bd`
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
- audio.py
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
- export.py
- qa.py
- compositor.py
- DB
- CharacterSpec
- canvas.py
- Http
- Script
- world3d.py
- test
- api.py
- memebot/cli.py
- Settings
- pipeline.py
- hex_rgb
- World
- PairSnapshot
- PairSnapshot
- TikTok AI Studio
- sets.py
- .execute
- test_bot.py
- bot.py
- Progress
- install.sh script
- tiktok-studio
- Agent
- time
- publishing.py
- safety.py
- Story bible + cinematic direction (design, approved 2026-12-03)
- memebot — Solana memecoin scanner & trading bot
- AnalyticsManager

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 77 edges
2. `Renderer` - 42 edges
3. `CharacterSpec` - 40 edges
4. `Script` - 39 edges
5. `Orchestrator` - 38 edges
6. `Deal` - 34 edges
7. `hex_rgb()` - 28 edges
8. `PairSnapshot` - 27 edges
9. `DB` - 25 edges
10. `World` - 25 edges

## Surprising Connections (you probably didn't know these)
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `test_captions_inside_safe_area()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/tests/test_story_bible.py
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `build_plan()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/studio/agents/production.py
- `Task 1: Story bible models` --references--> `Script`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/studio/models.py
- `Task 4: Per-story cast + SFX + pacing prompt` --references--> `sfx()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/studio/render/audio.py
- `Task 4: Per-story cast + SFX + pacing prompt` --references--> `mix_track()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/studio/render/audio.py

## Import Cycles
- None detected.

## Communities (70 total, 23 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.35
Nodes (13): ExitConfig, exit_signal(), make_snap(), snap(), pos(), test_hold_when_nothing_triggers(), test_liquidity_collapse_exits_first(), test_max_hold_time() (+5 more)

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

### Community 20 - "studio/models.py"
Cohesion: 0.17
Nodes (12): match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short(), _title_for(), BrandKit (+4 more)

### Community 21 - "audio.py"
Cohesion: 0.08
Nodes (25): estimate_word_times(), kokoro_engine(), syllables(), TTS, TTSResult, _words_from_chars(), _add(), _adsr() (+17 more)

### Community 22 - "Orchestrator"
Cohesion: 0.06
Nodes (26): classify_niche(), ContentStrategist, hook_score(), hook_types(), novelty(), _terms(), TrendResearcher, gen_concepts() (+18 more)

### Community 23 - "cinematic.py"
Cohesion: 0.10
Nodes (37): clamp(), ease_out_cubic(), is_blinking(), mouth_level(), _ambient(), blurred_set(), _camera(), clock() (+29 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.06
Nodes (17): create_app(), approve(), calendar(), edit_character(), edit_script(), get_settings(), media_url(), present() (+9 more)

### Community 26 - "Renderer"
Cohesion: 0.24
Nodes (3): encode_frames(), Renderer, test_flicker_detector()

### Community 27 - "Position"
Cohesion: 0.16
Nodes (3): Bot, Candidate, DexScreener

### Community 28 - "TikTokClient"
Cohesion: 0.11
Nodes (6): chunk_plan(), TikTokClient, TikTokError, total_chunks(), test_authorize_url_and_error_mapping(), test_chunk_plan_follows_tiktok_rules()

### Community 29 - "Deal"
Cohesion: 0.12
Nodes (19): Chain, chain_for_osm(), detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), _cents() (+11 more)

### Community 30 - "Accounts"
Cohesion: 0.20
Nodes (10): Accounts, add_account(), analytics_manual(), creator_info(), disconnect(), identity(), refresh_trends(), tiktok_callback() (+2 more)

### Community 31 - "json"
Cohesion: 0.16
Nodes (10): DealFinder, find_stores(), geocode(), overpass_query(), parse_overpass(), Location, Store, State (+2 more)

### Community 32 - "export.py"
Cohesion: 0.19
Nodes (4): build(), export(), is_store_deal(), test_export_keeps_store_deals_only()

### Community 33 - "qa.py"
Cohesion: 0.22
Nodes (8): bible_problems(), detect(), ffprobe(), flicker_jumps(), loudness(), ModerationVerdict, QualityAssurance, QAReport

### Community 34 - "compositor.py"
Cohesion: 0.17
Nodes (8): spring(), draw_particles(), _rect(), _star(), build_layers(), Camera, _gradient(), view()

### Community 35 - "DB"
Cohesion: 0.09
Nodes (10): costs(), project_cost(), report(), DB, _decode(), _encode(), LLM, LLMError (+2 more)

### Community 36 - "CharacterSpec"
Cohesion: 0.15
Nodes (18): Task 1: Story bible models, CharacterSpec, _known(), _or(), Scene, SetSpec, character_sheet(), make_settings() (+10 more)

### Community 37 - "canvas.py"
Cohesion: 0.11
Nodes (11): _draw_lines(), draw_text_block(), ease_in_out(), ease_out_back(), fit_text(), font(), font_path(), rounded() (+3 more)

### Community 38 - "Http"
Cohesion: 0.17
Nodes (6): Http, Deal, Sources, run(), SourceStatus, test_fetch_all_reports_status_and_dedupes()

### Community 39 - "Script"
Cohesion: 0.15
Nodes (15): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 3: Character sheet, Task 4: Per-story cast + SFX + pacing prompt, Task 5: QA, Task 6: Ops, ArtDirector (+7 more)

### Community 40 - "world3d.py"
Cohesion: 0.14
Nodes (9): mix(), base_sprite(), Cam, camera_path(), clip_near(), fog(), self_check(), world_for() (+1 more)

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "api.py"
Cohesion: 0.20
Nodes (5): NotConnected, integrations(), overview(), _has(), _has_espeak()

### Community 43 - "memebot/cli.py"
Cohesion: 0.29
Nodes (6): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge()

### Community 45 - "pipeline.py"
Cohesion: 0.13
Nodes (13): project_dir(), Animator, build_plan(), _srt(), VideoEditor, VoiceActor, _bts_collage(), _slot_label() (+5 more)

### Community 46 - "hex_rgb"
Cohesion: 0.27
Nodes (12): char_preview(), hex_rgb(), shade(), _accessory(), _blob(), _dot_face(), _face(), _hair() (+4 more)

### Community 48 - "PairSnapshot"
Cohesion: 0.22
Nodes (5): Executor, PaperExecutor, Fill, PairSnapshot, Position

### Community 49 - "PairSnapshot"
Cohesion: 0.16
Nodes (3): ExecutionConfig, JupiterExecutor, test_buy_signs_and_sends()

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "sets.py"
Cohesion: 0.16
Nodes (13): Task 2: Sets, props, shots, lighting, transitions, captions, _glow(), _grad(), _set_base(), draw_prop(), draw_set(), dress_set(), glow() (+5 more)

### Community 53 - "test_bot.py"
Cohesion: 0.21
Nodes (6): Config, make_bot(), Market, raw_pair(), test_buys_safe_token_skips_unsafe_and_takes_profit(), test_liquidity_pull_triggers_exit()

### Community 54 - "bot.py"
Cohesion: 0.16
Nodes (6): EntryConfig, entry_rejection(), ExitSignal, momentum_score(), test_entry_filters_reject(), test_good_pair_passes()

### Community 55 - "Progress"
Cohesion: 0.40
Nodes (4): Benchmarks (this container), Cost levers in place, Next, Progress

### Community 64 - "time"
Cohesion: 0.35
Nodes (12): PublishingManager, connect(), _ready_project(), test_approve_without_tiktok_connection(), test_direct_post_end_to_end(), test_duplicate_upload_prevented(), test_inbox_upload_is_not_reported_as_published(), test_not_connected_is_reported() (+4 more)

### Community 66 - "safety.py"
Cohesion: 0.36
Nodes (5): SafetyConfig, evaluate_report(), RugCheck, SafetyVerdict, test_safety_verdicts()

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 68 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 420 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **23 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `DB`, `CharacterSpec`, `AnalyticsManager`, `Script`, `api.py`, `Settings`, `hex_rgb`, `audio.py`, `Orchestrator`, `TikTokClient`, `Accounts`, `Agent`?**
  _High betweenness centrality (0.055) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1140819964349376 - nodes in this community are weakly interconnected._
- **Why does `Orchestrator` connect `Orchestrator` to `time`, `CharacterSpec`, `Script`, `api.py`, `pipeline.py`, `audio.py`, `create_app`?**
  _High betweenness centrality (0.042) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `Renderer` (e.g. with `Animator` and `VideoEditor`) actually correct?**
  _`Renderer` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.125 - nodes in this community are weakly interconnected._