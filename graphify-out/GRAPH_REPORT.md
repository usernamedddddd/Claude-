# Graph Report - Claude-  (2026-12-26)

## Corpus Check
- 189 files · ~159,709 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 3, .toml 1, .webmanifest 1)

## Summary
- 1979 nodes · 5363 edges · 89 communities (62 shown, 27 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 377 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `f8f167ae`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_strategy.py
- re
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
- test_sources_geo.py
- TikTokClient
- Deal
- cinematic.py
- render/sets.py
- Http
- world3d.py
- dataclasses
- DB
- Renderer
- hashlib
- pytest
- subprocess
- studio/models.py
- test
- bot.py
- finder.py
- studio/pipeline.py
- compositor.py
- test_film_blender.py
- tiktok.py
- CharacterSpec
- ArtDirector
- TikTok AI Studio
- hex_rgb
- api.py
- test_songstory.py
- Trend scan: 2026-12-26, about 10 AM US Central
- Progress
- install.sh script
- tiktok-studio
- test_units_and_api.py
- pathlib
- canvas.py
- blender/sets.py
- Story bible + cinematic direction (design, approved 2026-12-03)
- World
- film/pipeline.py
- check_film
- executors.py
- Blocky cinematic story pipeline — design
- mindset/render.py
- time
- Accounts
- toon.py
- art.py
- .open_new_positions
- memebot — Solana memecoin scanner & trading bot
- json
- Production engine (2026-12-14)
- Agent
- Deal
- Monetization workflow (TikTok, Facebook Reels, YouTube Shorts)
- SafetyConfig

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 77 edges
2. `box()` - 57 edges
3. `CharacterSpec` - 51 edges
4. `solid()` - 51 edges
5. `Renderer` - 43 edges
6. `Script` - 42 edges
7. `Orchestrator` - 41 edges
8. `_root()` - 37 edges
9. `run_shot()` - 36 edges
10. `Deal` - 34 edges

## Surprising Connections (you probably didn't know these)
- `Global Constraints` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/models.py
- `Characters` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/specs/2026-12-14-blocky-cinematic-pipeline-design.md → tiktok_studio/studio/models.py
- `Task 3: Shot timing` --references--> `Line`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/models.py
- `Task 6: Blender environment and shot runner` --references--> `run_shot()`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/blender_env.py
- `Pipeline stages (each writes a checkpoint file; each can be re-run alone)` --references--> `TTS`  [INFERRED]
  docs/superpowers/specs/2026-12-14-blocky-cinematic-pipeline-design.md → tiktok_studio/studio/integrations/tts.py

## Import Cycles
- None detected.

## Communities (89 total, 27 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.17
Nodes (19): EntryConfig, ExitConfig, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap(), snap() (+11 more)

### Community 1 - "re"
Cohesion: 0.14
Nodes (13): clean_text(), _matches_any(), _id(), _parse_date(), parse_feed(), _repair_xml(), _scan_feed(), _tag() (+5 more)

### Community 2 - "Portfolio"
Cohesion: 0.17
Nodes (11): cmd_status(), RiskConfig, ClosedTrade, Position, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss() (+3 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.15
Nodes (20): Config, load_config(), _load_file(), rank_deals(), score_deal(), deal(), test_category_filter(), test_cli_decode() (+12 more)

### Community 4 - "dealbot/web/app.js"
Cohesion: 0.06
Nodes (63): ago(), CAT, catFilter, directionsUrl(), esc(), fetchJson(), geocode(), init() (+55 more)

### Community 5 - "entry"
Cohesion: 0.04
Nodes (45): chain, entry, allowed_quote_symbols, max_age_minutes, max_liquidity_usd, max_market_cap_usd, max_price_change_m5_pct, min_age_minutes (+37 more)

### Community 6 - "dealbot/cli.py"
Cohesion: 0.19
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

### Community 12 - "CLAUDE.md"
Cohesion: 0.50
Nodes (3): Channel playbook, Claude Code add-ons, graphify

### Community 20 - "box"
Cohesion: 0.15
Nodes (41): material(), bed(), bench(), bush(), cabinet(), car(), clock(), cloud() (+33 more)

### Community 21 - "read_wav"
Cohesion: 0.10
Nodes (18): Task 4: Word alignment, align_words(), _model(), _norm(), _voice(), estimate_word_times(), kokoro_engine(), syllables() (+10 more)

### Community 22 - "Orchestrator"
Cohesion: 0.10
Nodes (16): main(), Orchestrator, fake_tiktok(), FakeTikTok, make_settings(), orch(), produced(), env() (+8 more)

### Community 23 - "numpy"
Cohesion: 0.12
Nodes (25): Task 11: Audio mix, Pipeline stages (each writes a checkpoint file; each can be re-run alone), film_cues(), film_mix(), Line, ShotTime, _add(), _adsr() (+17 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.05
Nodes (30): create_app(), add_account(), analytics_manual(), approve(), calendar(), creator_info(), edit_character(), edit_script() (+22 more)

### Community 26 - "build_shot.py"
Cohesion: 0.07
Nodes (24): Task 7: Character rig and animation (Blender), Task 8: Camera, lighting and effects (Blender), face_toward(), main(), render(), add_shake(), bounds(), face_y() (+16 more)

### Community 27 - "test_sources_geo.py"
Cohesion: 0.30
Nodes (11): find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), Location, title_key(), test_feed_name_and_title_key() (+3 more)

### Community 28 - "TikTokClient"
Cohesion: 0.13
Nodes (3): TikTokClient, TikTokError, test_authorize_url_and_error_mapping()

### Community 29 - "Deal"
Cohesion: 0.12
Nodes (19): Chain, chain_for_osm(), detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), _cents() (+11 more)

### Community 30 - "cinematic.py"
Cohesion: 0.08
Nodes (43): Task 2: Sets, props, shots, lighting, transitions, captions, arm_angles(), is_blinking(), mouth_level(), _ambient(), blurred_set(), _camera(), captions() (+35 more)

### Community 31 - "render/sets.py"
Cohesion: 0.24
Nodes (9): draw_prop(), draw_set(), dress_set(), glow(), grad(), mix(), palette(), rgb() (+1 more)

### Community 33 - "world3d.py"
Cohesion: 0.14
Nodes (9): mix(), base_sprite(), Cam, camera_path(), clip_near(), fog(), self_check(), world_for() (+1 more)

### Community 35 - "DB"
Cohesion: 0.09
Nodes (10): costs(), project_cost(), report(), DB, _decode(), _encode(), LLMError, settings() (+2 more)

### Community 36 - "Renderer"
Cohesion: 0.13
Nodes (9): video(), clamp(), ease_out_back(), spring(), _count_up(), self_check(), Renderer, TimedScene (+1 more)

### Community 37 - "hashlib"
Cohesion: 0.18
Nodes (19): Task 14: `studio film` command (end to end), _encode(), _kit_hash(), render_shots(), shot_key(), FakeRunner, jobs(), run() (+11 more)

### Community 38 - "pytest"
Cohesion: 0.05
Nodes (60): Review Focus, Task 10: Render driver with resume, Task 12: Assembly and subtitles, Task 15: Real benchmark and tuning, Task 16: Worker hand-off (owner approval needed), Task 1: Film script models, Task 2: Series cast store, Task 3: Shot timing (+52 more)

### Community 39 - "subprocess"
Cohesion: 0.24
Nodes (11): assemble(), _norm(), subtitles_ass(), _ts(), duration(), _clip(), _probe(), test_ass_has_one_event_per_word() (+3 more)

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "bot.py"
Cohesion: 0.14
Nodes (14): Bot, _build(), cmd_run(), cmd_scan(), main(), Config, load_config(), DexScreener (+6 more)

### Community 43 - "finder.py"
Cohesion: 0.26
Nodes (4): DealFinder, Store, State, test_finder_end_to_end()

### Community 44 - "studio/pipeline.py"
Cohesion: 0.09
Nodes (15): Agent, Context, project_dir(), Animator, build_plan(), _srt(), VideoEditor, VoiceActor (+7 more)

### Community 45 - "compositor.py"
Cohesion: 0.12
Nodes (10): encode_frames(), _init_worker(), _render_block(), draw_particles(), _rect(), _star(), build_layers(), Camera (+2 more)

### Community 46 - "test_film_blender.py"
Cohesion: 0.07
Nodes (50): blender_python(), run_shot(), _works(), _paper(), paper_frame(), _wrap(), _bpy(), cam_job() (+42 more)

### Community 47 - "tiktok.py"
Cohesion: 0.29
Nodes (4): chunk_plan(), expires_from(), total_chunks(), test_chunk_plan_follows_tiktok_rules()

### Community 48 - "CharacterSpec"
Cohesion: 0.09
Nodes (37): Task 1: Story bible models, Task 13: Film QA, bible_problems(), detect(), flicker_jumps(), loudness(), ModerationVerdict, open_ending() (+29 more)

### Community 49 - "ArtDirector"
Cohesion: 0.10
Nodes (19): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 3: Character sheet, Task 4: Per-story cast + SFX + pacing prompt, Task 5: QA, Task 6: Ops, Blocky Cinematic Story Pipeline Implementation Plan (+11 more)

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "hex_rgb"
Cohesion: 0.27
Nodes (11): char_preview(), hex_rgb(), shade(), _accessory(), _blob(), _dot_face(), _face(), _hair() (+3 more)

### Community 52 - "api.py"
Cohesion: 0.11
Nodes (3): NotConnected, _load_dotenv(), Settings

### Community 53 - "test_songstory.py"
Cohesion: 0.09
Nodes (36): ease_in_out(), rain_layer(), active_word(), chunk_at(), chunks(), Char, SongStory, arm_angles() (+28 more)

### Community 55 - "Progress"
Cohesion: 0.33
Nodes (5): Benchmarks (this container), Blocky film benchmark (2026-12-14), Cost levers in place, Next, Progress

### Community 63 - "test_units_and_api.py"
Cohesion: 0.11
Nodes (19): match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short(), _title_for(), classify_niche() (+11 more)

### Community 65 - "canvas.py"
Cohesion: 0.18
Nodes (8): _draw_lines(), draw_text_block(), ease_out_cubic(), fit_text(), font(), font_path(), wrap(), _insert_phone()

### Community 66 - "blender/sets.py"
Cohesion: 0.26
Nodes (14): apartment(), bedroom(), _ceiling_lights(), control_room(), corridor(), _ground(), lab(), _pal() (+6 more)

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 71 - "film/pipeline.py"
Cohesion: 0.20
Nodes (14): _jobs(), produce_film(), _safe(), FakeRunner, FakeTTS, script(), test_blocky_jobs_unchanged(), runner() (+6 more)

### Community 72 - "check_film"
Cohesion: 0.17
Nodes (17): ffprobe(), _thumb(), check_film(), _contact_sheet(), _loud_peak(), narration_length_ok(), _vdetect(), _by_name() (+9 more)

### Community 73 - "executors.py"
Cohesion: 0.17
Nodes (7): ExecutionConfig, Executor, JupiterExecutor, PaperExecutor, Fill, PairSnapshot, test_buy_signs_and_sends()

### Community 74 - "Blocky cinematic story pipeline — design"
Cohesion: 0.12
Nodes (16): Anti-goals (failure even if it technically works), Approaches, Blocky cinematic story pipeline — design, Camera and lighting, Characters, Constraints, Decided by the owner, Design (+8 more)

### Community 75 - "mindset/render.py"
Cohesion: 0.06
Nodes (42): Mindset shorts, What gets a channel paid (from "How I Monetized This YouTube Channel in 7 Days", mr miro), _angles(), draw_figure(), glow_figure(), skeleton(), Beat, MindsetShort (+34 more)

### Community 76 - "time"
Cohesion: 0.40
Nodes (11): PublishingManager, connect(), _ready_project(), test_approve_without_tiktok_connection(), test_direct_post_end_to_end(), test_duplicate_upload_prevented(), test_inbox_upload_is_not_reported_as_published(), test_privacy_must_be_allowed_and_is_not_retried() (+3 more)

### Community 77 - "Accounts"
Cohesion: 0.25
Nodes (5): Accounts, disconnect(), tiktok_callback(), SecretBox, test_not_connected_is_reported()

### Community 78 - "toon.py"
Cohesion: 0.10
Nodes (20): add_extras(), place_characters(), _accessory(), animate(), build_character(), _face_material(), _face_plane(), _hair() (+12 more)

### Community 80 - "art.py"
Cohesion: 0.16
Nodes (17): _capsule(), _cel(), _char_sprite(), character(), _face(), _glow(), _grad(), _moon() (+9 more)

### Community 82 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 83 - "json"
Cohesion: 0.50
Nodes (6): _probe(), produce_mindset(), _mux(), _probe(), produce_song(), _voice()

### Community 84 - "Production engine (2026-12-14)"
Cohesion: 0.50
Nodes (3): Production engine (2026-12-14), Production engine prompt, Render worker prompt

### Community 89 - "Deal"
Cohesion: 0.15
Nodes (12): build(), export(), is_store_deal(), Deal, feed_name(), parse_reddit(), Sources, run() (+4 more)

### Community 91 - "Monetization workflow (TikTok, Facebook Reels, YouTube Shorts)"
Cohesion: 0.25
Nodes (7): A's seven steps, and how this studio runs each one, Before applying (what the reviewer looks at), Channel playbook (TikTok, Facebook Reels, YouTube Shorts), Lanes, The daily loop (all three platforms), Thresholds (checked Dec 2026), Trend-driven rules (owner's workflow file, Dec 26 2026; these win over anything above)

### Community 96 - "SafetyConfig"
Cohesion: 0.33
Nodes (4): SafetyConfig, evaluate_report(), SafetyVerdict, test_safety_verdicts()

## Knowledge Gaps
- **3 isolated node(s):** `dealbot`, `memebot`, `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 575 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **27 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `DB`, `studio/pipeline.py`, `Accounts`, `CharacterSpec`, `ArtDirector`, `hex_rgb`, `api.py`, `Orchestrator`, `Agent`, `TikTokClient`, `test_units_and_api.py`?**
  _High betweenness centrality (0.041) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot`, `tiktok-studio` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `re` be split into smaller, more focused modules?**
  _Cohesion score 0.14130434782608695 - nodes in this community are weakly interconnected._
- **Why does `CharacterSpec` connect `CharacterSpec` to `canvas.py`, `Renderer`, `pytest`, `studio/models.py`, `Blocky cinematic story pipeline — design`, `studio/pipeline.py`, `compositor.py`, `test_film_blender.py`, `ArtDirector`, `hex_rgb`, `api.py`, `numpy`, `create_app`, `cinematic.py`, `test_units_and_api.py`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `CharacterSpec` (e.g. with `Task 1: Story bible models` and `Global Constraints`) actually correct?**
  _`CharacterSpec` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14623655913978495 - nodes in this community are weakly interconnected._