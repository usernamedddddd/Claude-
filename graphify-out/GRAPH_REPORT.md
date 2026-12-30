# Graph Report - Claude-  (2026-12-30)

## Corpus Check
- 289 files · ~347,839 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: (none) 7, .webmanifest 2, .toml 1)

## Summary
- 3602 nodes · 9904 edges · 140 communities (111 shown, 29 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 894 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d6a88609`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_strategy.py
- re
- Position
- test_finder_cli.py
- dealbot/web/app.js
- entry
- dealbot/cli.py
- env
- steps
- dealbot: find penny items and clearance deals near you
- FakeHttp
- web/package.json
- CLAUDE.md
- .claude/CLAUDE.md
- web/sw.js
- dealbot
- memebot
- box
- read_wav
- Orchestrator
- subprocess
- studio/web/app.js
- create_app
- random
- Http
- stage.js
- Deal
- cinematic.py
- render/sets.py
- bodyFront
- world3d.py
- build.ts
- DB
- Renderer
- test_film_driver.py
- pytest
- subprocess
- story.ts
- test
- bot.py
- main
- studio/pipeline.py
- toon.ts
- test_film_blender.py
- skill/cast.ts
- sets.js
- CharacterSpec
- TikTok AI Studio
- canvas.py
- stick/render.py
- songstory/render.py
- Trend scan: 2026-12-26, about 10 AM US Central
- Progress
- install.sh script
- tiktok-studio
- agents/qa.py
- executors.py
- draw.py
- art.py
- Story bible + cinematic direction (design, approved 2026-12-03)
- World
- index.tsx
- partsflip/app.js
- produce_film
- check_film
- Position
- Blocky cinematic story pipeline — design
- mindset/render.py
- Catalog.Toggles
- time
- math
- rig.ts
- paint.ts
- PairSnapshot
- Orchestrator
- find_picture
- Production engine (2026-12-14)
- three
- music.ts
- partsflip/logic.js
- Http
- MainWindow
- Channel playbook (TikTok, Facebook Reels, YouTube Shorts)
- MainWindow.axaml.cs
- web/logic.js
- num
- WindowsSystem
- film/pipeline.py
- steps
- plan_shots
- renderOutgoing
- dsl.py
- MouseReports
- layout.py
- browser.e2e.mjs
- Setting
- renderSales
- numpy
- hero.js
- test_units_and_api.py
- material
- SettingTests
- city.js
- lensblur.ts
- mock.luau
- gyd
- player.luau
- Daily run
- test_film_faces.py
- kit.js
- test_fantasy.py
- TikTokClient
- InputDelay.csproj
- pathlib
- InputDelay.Tests.csproj
- App
- Strand
- compositor.py
- PartsFlip GY
- Input Delay
- partsflip/sw.js
- humans_at_night.md
- FilmScript
- three
- rad
- Song breakdowns: how a video is made
- test_bot.py
- shade.ts
- film/models.py

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 79 edges
2. `box()` - 59 edges
3. `CharacterSpec` - 56 edges
4. `solid()` - 51 edges
5. `Orchestrator` - 50 edges
6. `Script` - 45 edges
7. `Renderer` - 43 edges
8. `FilmScript` - 42 edges
9. `ctex()` - 42 edges
10. `mat()` - 40 edges

## Surprising Connections (you probably didn't know these)
- `Task 1: Story bible models` --references--> `Prop`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/cartoon/src/skill/toon.ts
- `Characters` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/specs/2026-12-14-blocky-cinematic-pipeline-design.md → tiktok_studio/studio/models.py
- `Task 2: Sets, props, shots, lighting, transitions, captions` --references--> `test_captions_inside_safe_area()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/tests/test_story_bible.py
- `Task 6: Blender environment and shot runner` --references--> `run_shot()`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/blender_env.py
- `Task 14: `studio film` command (end to end)` --references--> `produce_script()`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/cli.py

## Import Cycles
- None detected.

## Communities (140 total, 29 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.22
Nodes (18): EntryConfig, ExitConfig, exit_signal(), ExitSignal, momentum_score(), make_snap(), snap(), pos() (+10 more)

### Community 1 - "re"
Cohesion: 0.15
Nodes (17): clean_text(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml(), _scan_feed() (+9 more)

### Community 2 - "Position"
Cohesion: 0.26
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.19
Nodes (16): cmd_export(), Config, load_config(), _load_file(), _matches_any(), rank_deals(), score_deal(), deal() (+8 more)

### Community 4 - "dealbot/web/app.js"
Cohesion: 0.12
Nodes (36): ago(), CAT, catFilter, directionsUrl(), esc(), fetchJson(), geocode(), init() (+28 more)

### Community 5 - "entry"
Cohesion: 0.04
Nodes (45): chain, entry, allowed_quote_symbols, max_age_minutes, max_liquidity_usd, max_market_cap_usd, max_price_change_m5_pct, min_age_minutes (+37 more)

### Community 6 - "dealbot/cli.py"
Cohesion: 0.20
Nodes (13): Chain, display(), cmd_deals(), cmd_decode(), cmd_stores(), cmd_test_alert(), cmd_tips(), cmd_watch() (+5 more)

### Community 7 - "env"
Cohesion: 0.05
Nodes (39): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, DEALBOT_ALERT_MIN_SCORE (+31 more)

### Community 8 - "steps"
Cohesion: 0.06
Nodes (41): concurrency, cancel-in-progress, group, environment, if, needs, runs-on, steps (+33 more)

### Community 9 - "dealbot: find penny items and clearance deals near you"
Cohesion: 0.20
Nodes (9): Alerts on your phone, dealbot: find penny items and clearance deals near you, Hourly alerts on your phone, with no computer running, How it works, Layout, On your phone (iPhone or Android), Price-tag cheat sheet (`dealbot decode`), Quick start (computer) (+1 more)

### Community 12 - "CLAUDE.md"
Cohesion: 0.50
Nodes (3): Channel playbook, Claude Code add-ons, graphify

### Community 20 - "box"
Cohesion: 0.18
Nodes (35): bench(), bush(), cabinet(), car(), cloud(), coffee_table(), crate(), desk() (+27 more)

### Community 21 - "read_wav"
Cohesion: 0.11
Nodes (15): Task 4: Word alignment, Pipeline stages (each writes a checkpoint file; each can be re-run alone), align_words(), _model(), _norm(), estimate_word_times(), kokoro_engine(), TTS (+7 more)

### Community 22 - "Orchestrator"
Cohesion: 0.08
Nodes (27): Context, main(), _load_dotenv(), Settings, approve(), status(), _probe(), produce_mindset() (+19 more)

### Community 23 - "subprocess"
Cohesion: 0.09
Nodes (32): Actor, build_jobs(), Cam, captions(), check_motion(), Crowd, cues(), cut() (+24 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.05
Nodes (25): create_app(), approve(), calendar(), costs(), edit_character(), edit_script(), get_settings(), integrations() (+17 more)

### Community 26 - "random"
Cohesion: 0.06
Nodes (26): Task 7: Character rig and animation (Blender), Task 8: Camera, lighting and effects (Blender), face_toward(), main(), render(), add_shake(), bounds(), face_y() (+18 more)

### Community 27 - "Http"
Cohesion: 0.12
Nodes (12): chain_for_osm(), find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), Http, HttpError (+4 more)

### Community 28 - "stage.js"
Cohesion: 0.07
Nodes (38): shot(), checker(), THINGS, hold(), weapon(), hash(), Post, buildSet() (+30 more)

### Community 29 - "Deal"
Cohesion: 0.16
Nodes (17): detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Location, _cents(), decode_price() (+9 more)

### Community 30 - "cinematic.py"
Cohesion: 0.09
Nodes (39): clamp(), ease_out_cubic(), is_blinking(), _ambient(), blurred_set(), _camera(), clock(), _clock_face() (+31 more)

### Community 31 - "render/sets.py"
Cohesion: 0.16
Nodes (13): Task 2: Sets, props, shots, lighting, transitions, captions, _glow(), _grad(), _set_base(), draw_prop(), draw_set(), dress_set(), glow() (+5 more)

### Community 32 - "bodyFront"
Cohesion: 0.13
Nodes (31): extras(), P, shakoAlone(), blobPts(), bodyFront(), drawArm(), hang(), sh() (+23 more)

### Community 33 - "world3d.py"
Cohesion: 0.18
Nodes (7): Cam, camera_path(), clip_near(), fog(), self_check(), world_for(), test_every_environment_has_a_world()

### Community 34 - "build.ts"
Cohesion: 0.06
Nodes (84): box(), buildSet(), car(), col(), cyl(), DAY, floorQ(), glow() (+76 more)

### Community 35 - "DB"
Cohesion: 0.11
Nodes (7): DB, _decode(), _encode(), LLM, LLMError, make_llm(), db()

### Community 36 - "Renderer"
Cohesion: 0.15
Nodes (5): ease_out_back(), font(), spring(), captions(), Renderer

### Community 37 - "test_film_driver.py"
Cohesion: 0.19
Nodes (18): _encode(), _kit_hash(), render_shots(), shot_key(), test_each_style_is_keyed_by_its_own_renderer(), FakeRunner, jobs(), run() (+10 more)

### Community 38 - "pytest"
Cohesion: 0.21
Nodes (18): lock_series(), deep(), test_old_characterspec_still_valid(), test_parts_bounds(), test_shot_count_bounds(), test_unknown_character_rejected(), test_unknown_look_at_and_subject_rejected(), test_unknown_monster_rejected() (+10 more)

### Community 39 - "subprocess"
Cohesion: 0.18
Nodes (16): assemble(), _groups(), _music_ass(), _norm(), subtitles_ass(), _ts(), duration(), write_wav() (+8 more)

### Community 40 - "story.ts"
Cohesion: 0.05
Nodes (79): ANCHOR, boots(), BridgeState, Cam, camAt(), CAMS, CRANE, Crowd (+71 more)

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "bot.py"
Cohesion: 0.18
Nodes (7): _build(), cmd_run(), cmd_scan(), main(), Config, load_config(), _merge()

### Community 43 - "main"
Cohesion: 0.16
Nodes (10): main(), DealFinder, Store, State, test_cli_decode(), test_finder_end_to_end(), test_test_alert(), test_watch_once_across_runs() (+2 more)

### Community 44 - "studio/pipeline.py"
Cohesion: 0.11
Nodes (13): Agent, project_dir(), Animator, VideoEditor, VoiceActor, _bts_collage(), _slot_label(), StoryDesigner (+5 more)

### Community 45 - "toon.ts"
Cohesion: 0.05
Nodes (41): ell(), EXPR, P2, ring(), Arms, Blob, Build, BUILD (+33 more)

### Community 46 - "test_film_blender.py"
Cohesion: 0.07
Nodes (45): blender_python(), run_shot(), _works(), _bpy(), cam_job(), char_job(), dark_fraction(), job() (+37 more)

### Community 47 - "skill/cast.ts"
Cohesion: 0.05
Nodes (81): BARE, blank, blob(), BODY, CamInfo, CARD, CHEER, column() (+73 more)

### Community 48 - "sets.js"
Cohesion: 0.26
Nodes (28): buildThing(), streetTree(), Batch, instances(), mat(), place(), banner(), boulder() (+20 more)

### Community 49 - "CharacterSpec"
Cohesion: 0.06
Nodes (53): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 1: Story bible models, Task 3: Character sheet, Task 4: Per-story cast + SFX + pacing prompt, Task 5: QA, Task 6: Ops (+45 more)

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "canvas.py"
Cohesion: 0.10
Nodes (21): char_preview(), _draw_lines(), draw_text_block(), fit_text(), hex_rgb(), rounded(), shade(), wrap() (+13 more)

### Community 52 - "stick/render.py"
Cohesion: 0.15
Nodes (13): _camera(), _clip(), frame(), load(), produce(), sheet(), Shot, soundtrack() (+5 more)

### Community 53 - "songstory/render.py"
Cohesion: 0.08
Nodes (39): ease_in_out(), rain_layer(), active_word(), chunk_at(), chunks(), SongStory, arm_angles(), camera() (+31 more)

### Community 55 - "Progress"
Cohesion: 0.33
Nodes (5): Benchmarks (this container), Blocky film benchmark (2026-12-14), Cost levers in place, Next, Progress

### Community 63 - "agents/qa.py"
Cohesion: 0.15
Nodes (13): Task 13: Film QA, bible_problems(), detect(), ffprobe(), flicker_jumps(), loudness(), ModerationVerdict, open_ending() (+5 more)

### Community 64 - "executors.py"
Cohesion: 0.10
Nodes (11): ExecutionConfig, JupiterExecutor, PaperExecutor, Fill, Going live (only after paper results convince you), How it works, Layout, Limitations (+3 more)

### Community 65 - "draw.py"
Cohesion: 0.05
Nodes (96): font_path(), _animal(), make(), f(), at(), bar(), f(), _bear() (+88 more)

### Community 66 - "art.py"
Cohesion: 0.12
Nodes (20): _capsule(), _cel(), _char_sprite(), character(), _face(), _glow(), _grad(), _moon() (+12 more)

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 69 - "index.tsx"
Cohesion: 0.05
Nodes (45): postprocessing, postprocessing@^6.39.6, outfit(), Card(), Cut(), ease(), Inner(), InShot (+37 more)

### Community 70 - "partsflip/app.js"
Cohesion: 0.06
Nodes (43): backup(), blobToDataUrl(), dbp, delPhotos(), delUnused(), download(), expenses, expForm (+35 more)

### Community 71 - "produce_film"
Cohesion: 0.31
Nodes (9): FakeRunner, script(), test_blocky_jobs_unchanged(), runner(), test_deadline_then_resume(), test_full_film_passes_qa(), test_short_narration_fails_before_render(), test_toon_film_renders_panel_jobs_in_paper_frame() (+1 more)

### Community 72 - "check_film"
Cohesion: 0.21
Nodes (13): check_film(), _contact_sheet(), _loud_peak(), _vdetect(), _by_name(), good(), test_black_second_fails(), test_failed_or_pending_shots_fail() (+5 more)

### Community 73 - "Position"
Cohesion: 0.18
Nodes (3): Bot, Executor, Position

### Community 74 - "Blocky cinematic story pipeline — design"
Cohesion: 0.11
Nodes (17): Anti-goals (failure even if it technically works), Approaches, Blocky cinematic story pipeline — design, Builder's calls (settled after the builder check; owner may correct), Camera and lighting, Characters, Constraints, Decided by the owner (+9 more)

### Community 75 - "mindset/render.py"
Cohesion: 0.06
Nodes (43): Mindset shorts, What gets a channel paid (from "How I Monetized This YouTube Channel in 7 Days", mr miro), _angles(), draw_figure(), glow_figure(), skeleton(), Beat, MindsetShort (+35 more)

### Community 76 - "Catalog.Toggles"
Cohesion: 0.08
Nodes (5): Catalog, ISystem, IsWindows11, FakeSystem, IsWindows11

### Community 77 - "time"
Cohesion: 0.09
Nodes (24): Accounts, AnalyticsManager, NotConnected, PublishingManager, analytics(), analytics_manual(), creator_info(), disconnect() (+16 more)

### Community 78 - "math"
Cohesion: 0.09
Nodes (21): add_extras(), place_characters(), _accessory(), animate(), build_character(), _face_material(), _face_plane(), _hair() (+13 more)

### Community 79 - "rig.ts"
Cohesion: 0.08
Nodes (37): Spec, act(), away(), bend(), curve(), dir(), drawFace(), mouth() (+29 more)

### Community 80 - "paint.ts"
Cohesion: 0.11
Nodes (45): beam(), beamHD(), bed(), blotch(), brick(), brickCol(), cache, chainHD() (+37 more)

### Community 81 - "PairSnapshot"
Cohesion: 0.14
Nodes (4): Candidate, DexScreener, PairSnapshot, entry_rejection()

### Community 82 - "Orchestrator"
Cohesion: 0.12
Nodes (9): ContentStrategist, gen_concepts(), Orchestrator, test_job_retry_backoff_and_stale_recovery(), test_learned_weights_change_scores(), test_paused_worker_does_not_produce(), test_plan_fills_future_slots_once(), test_research_and_strategy_offline() (+1 more)

### Community 83 - "find_picture"
Cohesion: 0.15
Nodes (9): cutter(), find_picture(), is_magenta(), Checked, Known bug, not fixed, Next, Not checked, Roblox Studio film: handoff (paused Dec 28 2026, unfinished) (+1 more)

### Community 84 - "Production engine (2026-12-14)"
Cohesion: 0.50
Nodes (3): Production engine (2026-12-14), Production engine prompt, Render worker prompt

### Community 85 - "three"
Cohesion: 0.13
Nodes (21): react, react-dom, @react-three/fiber, @react-three/postprocessing, remotion, @remotion/bundler, @remotion/renderer, @remotion/three (+13 more)

### Community 86 - "music.ts"
Cohesion: 0.13
Nodes (38): add(), add2(), beam(), box(), Built, cyl(), dream(), ease() (+30 more)

### Community 88 - "partsflip/logic.js"
Cohesion: 0.11
Nodes (34): openReceipt(), batchInfo(), batchOfItems(), CHANNELS, CONDITIONS, COUNTRIES, COURIERS, DEFAULT_SETTINGS (+26 more)

### Community 89 - "Http"
Cohesion: 0.17
Nodes (9): build(), export(), is_store_deal(), Deal, Sources, run(), SourceStatus, test_export_keeps_store_deals_only() (+1 more)

### Community 91 - "Channel playbook (TikTok, Facebook Reels, YouTube Shorts)"
Cohesion: 0.25
Nodes (7): A's seven steps, and how this studio runs each one, Before applying (what the reviewer looks at), Channel playbook (TikTok, Facebook Reels, YouTube Shorts), Lanes, The daily loop (all three platforms), Thresholds (checked Dec 2026), Trend-driven rules (owner's workflow file, Dec 26 2026; these win over anything above)

### Community 92 - "MainWindow.axaml.cs"
Cohesion: 0.11
Nodes (3): InputDelay, BackupJson, WindowsTests

### Community 94 - "web/logic.js"
Cohesion: 0.12
Nodes (27): CATEGORIES, categorize(), CATEGORY_RES, CHAIN_KEYS, chainForOsm(), CHAINS, cleanText(), DEFAULTS (+19 more)

### Community 95 - "num"
Cohesion: 0.24
Nodes (27): render(), backupDue(), buyers(), byChannel(), floorPrice(), keptQty(), landedCost(), leftOf() (+19 more)

### Community 96 - "WindowsSystem"
Cohesion: 0.16
Nodes (3): WindowsSystem, FilterKeys, IsWindows11

### Community 97 - "film/pipeline.py"
Cohesion: 0.11
Nodes (27): Task 14: `studio film` command (end to end), Task 3: Shot timing, film_cues(), film_mix(), Line, _jobs(), produce_film(), runner_for() (+19 more)

### Community 98 - "steps"
Cohesion: 0.08
Nodes (23): run, jobs, windows, name, on, pull_request, workflow_dispatch, permissions (+15 more)

### Community 99 - "plan_shots"
Cohesion: 0.40
Nodes (8): plan_shots(), line(), test_clamp_min_drops_trailing_shots(), test_frames_snap_to_15fps(), test_gaps_between_lines_go_to_previous_shot(), test_overrun_rejected(), test_shots_tile_the_line_exactly(), test_total_pins_first_cut_to_zero_and_last_to_audio_end()

### Community 100 - "renderOutgoing"
Cohesion: 0.15
Nodes (21): esc(), renderIdeas(), renderIncoming(), renderMore(), renderOutgoing(), renderShip(), renderSources(), show() (+13 more)

### Community 101 - "dsl.py"
Cohesion: 0.16
Nodes (6): film(), shot(), _script(), test_a_look_changes_clothes_but_not_the_person(), test_every_look_of_the_returning_cast_is_valid(), test_shot_string_fills_defaults_and_optional_fields()

### Community 102 - "MouseReports"
Cohesion: 0.17
Nodes (4): MouseReports, RawDevice, PollingMeter, PollingTests

### Community 103 - "layout.py"
Cohesion: 0.11
Nodes (17): 3D story episodes (`studio fantasy`), Adding to the world, Better pictures than this renderer, Hero Zero (season 1, six parts), How a part is built (the rules the code checks), Several videos at once, The workflow, from idea to post, end_card() (+9 more)

### Community 104 - "browser.e2e.mjs"
Cohesion: 0.10
Nodes (9): { chromium }, root, types, base, jobs, errs, jobs, MIME (+1 more)

### Community 105 - "Setting"
Cohesion: 0.25
Nodes (4): Setting, Scope, WriteScoped, Tweaker

### Community 106 - "renderSales"
Cohesion: 0.14
Nodes (16): day(), feeOf(), fillSettings(), load(), openSale(), renderSales(), save(), setDutyPlaceholders() (+8 more)

### Community 107 - "numpy"
Cohesion: 0.16
Nodes (19): Task 11: Audio mix, _srt(), _add(), _adsr(), envelope(), generate_music(), _hat(), _kick() (+11 more)

### Community 108 - "hero.js"
Cohesion: 0.11
Nodes (30): drawFace(), EXPR, EXPRESSIONS, eye(), faceTexture(), mouth(), cloud(), soft() (+22 more)

### Community 109 - "test_units_and_api.py"
Cohesion: 0.14
Nodes (15): classify_niche(), hook_score(), hook_types(), novelty(), _terms(), TrendResearcher, refresh_trends(), syllables() (+7 more)

### Community 110 - "material"
Cohesion: 0.19
Nodes (21): material(), bed(), clock(), console(), door(), frame(), pipes(), shelf() (+13 more)

### Community 112 - "city.js"
Cohesion: 0.24
Nodes (19): bus(), car(), city(), CITY_SETS, dark(), flat(), glass(), jar() (+11 more)

### Community 113 - "lensblur.ts"
Cohesion: 0.12
Nodes (6): GrainEffect, LensBlur, LensBlurEffect, MAIN, PRE, Stage

### Community 114 - "mock.luau"
Cohesion: 0.25
Nodes (6): cross(), m(), n(), rot(), unit(), vec()

### Community 115 - "gyd"
Cohesion: 0.29
Nodes (10): breakdownHtml(), formData(), ideaList(), tiersHtml(), updatePreview(), updateQuick(), gyd(), priceTiers() (+2 more)

### Community 116 - "player.luau"
Cohesion: 0.38
Nodes (6): clamp(), drawFrame(), key(), pose(), poseMoon(), smooth()

### Community 117 - "Daily run"
Cohesion: 0.22
Nodes (8): 0. Start, 1. Song of the day (the daily video since Dec 30 2026, owner's request), 1b. Stories (paused), 2. Preview, then render (stories only), 3. Check before posting (stories; songs have their own checks in step 1), 4. Post, 5. Record, Daily run

### Community 118 - "test_film_faces.py"
Cohesion: 0.23
Nodes (10): Task 10: Render driver with resume, face_png(), face_set(), _rgb(), h(), test_deterministic(), test_expressions_and_mouth_differ(), test_face_set_keys() (+2 more)

### Community 119 - "kit.js"
Cohesion: 0.11
Nodes (24): FX, MAKE, makeFx(), ringGeo, asphalt(), blotch(), canvas(), E (+16 more)

### Community 120 - "test_fantasy.py"
Cohesion: 0.12
Nodes (8): kind_of(), run_batch(), test_batch_knows_each_kind_of_script(), test_cuts_fill_the_voice_and_never_drag(), test_every_script_is_valid_and_hooks_and_ends_open(), test_frame_check_reports_faults_except_the_contact_a_shot_allows(), test_only_a_checked_and_unchanged_video_can_be_approved(), test_status_reads_progress_from_files()

### Community 121 - "TikTokClient"
Cohesion: 0.14
Nodes (5): chunk_plan(), TikTokClient, total_chunks(), test_authorize_url_and_error_mapping(), test_chunk_plan_follows_tiktok_rules()

### Community 122 - "InputDelay.csproj"
Cohesion: 0.29
Nodes (6): net10.0, Microsoft.NET.Sdk, Avalonia.Fonts.Inter (11.3.24), Avalonia.Skia (11.3.24), Avalonia.Themes.Simple (11.3.24), Avalonia.Win32 (11.3.24)

### Community 124 - "InputDelay.Tests.csproj"
Cohesion: 0.33
Nodes (5): net10.0, Microsoft.NET.Sdk, Microsoft.NET.Test.Sdk (17.14.1), xunit (2.9.3), xunit.runner.visualstudio (3.1.4)

### Community 127 - "compositor.py"
Cohesion: 0.10
Nodes (10): encode_frames(), _init_worker(), _render_block(), draw_particles(), _rect(), _star(), build_layers(), Camera (+2 more)

### Community 128 - "PartsFlip GY"
Cohesion: 0.50
Nodes (3): PartsFlip GY, Run, Test

### Community 133 - "FilmScript"
Cohesion: 0.12
Nodes (16): Review Focus, Task 12: Assembly and subtitles, Task 15: Real benchmark and tuning, Task 16: Worker hand-off (owner approval needed), Task 1: Film script models, Task 2: Series cast store, Task 5: Face textures, Task 6: Blender environment and shot runner (+8 more)

### Community 134 - "three"
Cohesion: 0.14
Nodes (13): playwright-core, three, dependencies, playwright-core@^1.56.0, three@0.180.0, name, private, type (+5 more)

### Community 135 - "rad"
Cohesion: 0.14
Nodes (15): draw(), soft(), flotsam(), snapFx(), swingArm(), ellPts(), fxBurst(), fxDrum() (+7 more)

### Community 136 - "Song breakdowns: how a video is made"
Cohesion: 0.29
Nodes (6): Limits, Make one, Parts, Rules, Song breakdowns: how a video is made, Words for shots

### Community 137 - "test_bot.py"
Cohesion: 0.17
Nodes (10): SafetyConfig, evaluate_report(), RugCheck, SafetyVerdict, make_bot(), Market, raw_pair(), test_buys_safe_token_skips_unsafe_and_takes_profit() (+2 more)

### Community 138 - "shade.ts"
Cohesion: 0.18
Nodes (11): blobMaterial(), CARD_K, GRAD_K, GRAD_KB, TINT_K, CHAR, LFB, neutral() (+3 more)

### Community 139 - "film/models.py"
Cohesion: 0.39
Nodes (5): CameraSpec, CharInShot, FilmSet, Monster, Shot

## Knowledge Gaps
- **19 isolated node(s):** `Scope`, `WriteScoped`, `Avalonia.Fonts.Inter (11.3.24)`, `Avalonia.Skia (11.3.24)`, `Avalonia.Themes.Simple (11.3.24)` (+14 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1005 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **29 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Task 1: Story bible models` connect `CharacterSpec` to `toon.ts`?**
  _High betweenness centrality (0.323) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `create_app()` (e.g. with `Context` and `Accounts`) actually correct?**
  _`create_app()` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Scope`, `WriteScoped`, `Avalonia.Fonts.Inter (11.3.24)` to the rest of the system?**
  _19 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `re` be split into smaller, more focused modules?**
  _Cohesion score 0.14532019704433496 - nodes in this community are weakly interconnected._
- **Why does `Prop` connect `toon.ts` to `CharacterSpec`?**
  _High betweenness centrality (0.323) - this node is a cross-community bridge._
- **Should `dealbot/web/app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.12012012012012012 - nodes in this community are weakly interconnected._
- **Why does `CharacterSpec` connect `CharacterSpec` to `read_wav`, `Orchestrator`, `create_app`, `cinematic.py`, `Renderer`, `pytest`, `studio/pipeline.py`, `test_film_blender.py`, `canvas.py`, `Blocky cinematic story pipeline — design`, `test_units_and_api.py`, `test_film_faces.py`, `compositor.py`, `FilmScript`, `film/models.py`?**
  _High betweenness centrality (0.217) - this node is a cross-community bridge._