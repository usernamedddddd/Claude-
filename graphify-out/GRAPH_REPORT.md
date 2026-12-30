# Graph Report - Claude-  (2026-12-30)

## Corpus Check
- 290 files · ~378,177 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: (none) 7, .webmanifest 2, .toml 1)

## Summary
- 3669 nodes · 10147 edges · 145 communities (113 shown, 32 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 932 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `eccca39f`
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
- studio/pipeline.py
- subprocess
- studio/web/app.js
- create_app
- camera.py
- dress.js
- stage.js
- Deal
- cinematic.py
- render/sets.py
- toon.ts
- pytest
- build.ts
- DB
- ._frame
- test_film_driver.py
- math
- json
- story.ts
- test
- Bot
- main
- studio/pipeline.py
- bodyFront
- test_film_blender.py
- skill/cast.ts
- sets.js
- Script
- TikTok AI Studio
- world3d.py
- stick/render.py
- songstory/render.py
- Trend scan: 2026-12-26, about 10 AM US Central
- Progress
- install.sh script
- tiktok-studio
- test_film_dsl.py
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
- Accounts
- math
- rig.ts
- paint.ts
- bot.py
- Orchestrator
- write_wav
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
- assemble.py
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
- DealFinder
- SettingTests
- city.js
- three
- mock.luau
- gyd
- player.luau
- Daily run
- test_film_faces.py
- kit.js
- test_publishing.py
- TikTokClient
- InputDelay.csproj
- blender/sets.py
- InputDelay.Tests.csproj
- App
- Strand
- hex_rgb
- PartsFlip GY
- Input Delay
- partsflip/sw.js
- humans_at_night.md
- Review Focus
- check.js
- preview_blender.py
- Agent
- test_bot.py
- Draft: Clip Factory render worker prompt for blocky 3D films
- film/models.py
- fantasy/package.json
- AnalyticsManager
- fetchJson
- font
- Pool

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 79 edges
2. `box()` - 59 edges
3. `mat()` - 58 edges
4. `CharacterSpec` - 56 edges
5. `solid()` - 51 edges
6. `Orchestrator` - 50 edges
7. `Script` - 45 edges
8. `Renderer` - 43 edges
9. `FilmScript` - 42 edges
10. `ctex()` - 42 edges

## Surprising Connections (you probably didn't know these)
- `Task 3: Shot timing` --references--> `Line`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/models.py
- `Task 1: Story bible models` --references--> `Prop`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/cartoon/src/skill/toon.ts
- `Task 16: Worker hand-off (owner approval needed)` --references--> `FilmScript`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/models.py
- `Proposed prompt` --references--> `FilmScript`  [INFERRED]
  docs/superpowers/plans/2026-12-14-worker-prompt-draft.md → tiktok_studio/studio/film/models.py
- `Global Constraints` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/models.py

## Import Cycles
- None detected.

## Communities (145 total, 32 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.22
Nodes (18): EntryConfig, ExitConfig, exit_signal(), ExitSignal, momentum_score(), make_snap(), snap(), pos() (+10 more)

### Community 1 - "re"
Cohesion: 0.14
Nodes (19): clean_text(), haversine_miles(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml() (+11 more)

### Community 2 - "Position"
Cohesion: 0.26
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.20
Nodes (15): Config, load_config(), _load_file(), rank_deals(), deal(), test_category_filter(), test_cli_decode(), test_env_overrides() (+7 more)

### Community 4 - "dealbot/web/app.js"
Cohesion: 0.14
Nodes (28): ago(), CAT, catFilter, directionsUrl(), esc(), init(), isApple, loadStores() (+20 more)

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
Nodes (41): concurrency, cancel-in-progress, group, environment, if, needs, runs-on, steps (+33 more)

### Community 9 - "dealbot: find penny items and clearance deals near you"
Cohesion: 0.20
Nodes (9): Alerts on your phone, dealbot: find penny items and clearance deals near you, Hourly alerts on your phone, with no computer running, How it works, Layout, On your phone (iPhone or Android), Price-tag cheat sheet (`dealbot decode`), Quick start (computer) (+1 more)

### Community 12 - "CLAUDE.md"
Cohesion: 0.50
Nodes (3): Channel playbook, Claude Code add-ons, graphify

### Community 20 - "box"
Cohesion: 0.16
Nodes (47): material(), bed(), bench(), bush(), cabinet(), car(), clock(), cloud() (+39 more)

### Community 21 - "read_wav"
Cohesion: 0.11
Nodes (16): Task 14: `studio film` command (end to end), Task 4: Word alignment, Pipeline stages (each writes a checkpoint file; each can be re-run alone), align_words(), _model(), _norm(), estimate_word_times(), kokoro_engine() (+8 more)

### Community 22 - "studio/pipeline.py"
Cohesion: 0.08
Nodes (4): fake_http(), NotConnected, expires_from(), TikTokError

### Community 23 - "subprocess"
Cohesion: 0.05
Nodes (44): Actor, approve(), build_jobs(), Cam, captions(), check_motion(), Crowd, cues() (+36 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.06
Nodes (23): create_app(), approve(), calendar(), edit_character(), edit_script(), gen_concepts(), get_settings(), integrations() (+15 more)

### Community 26 - "camera.py"
Cohesion: 0.16
Nodes (8): bounds(), face_y(), head_frame(), head_point(), hide_ceilings_below(), _key(), _move(), place_camera()

### Community 27 - "dress.js"
Cohesion: 0.17
Nodes (32): buildThing(), bakery(), beamOf(), buildSheet(), castOf(), cityView(), clock(), dark() (+24 more)

### Community 28 - "stage.js"
Cohesion: 0.06
Nodes (40): shot(), checker(), THINGS, HOLDS, setCast(), carry(), Post, buildSet() (+32 more)

### Community 29 - "Deal"
Cohesion: 0.11
Nodes (22): Chain, chain_for_osm(), detect_chains(), build(), is_store_deal(), categorize(), enrich(), find_prices() (+14 more)

### Community 30 - "cinematic.py"
Cohesion: 0.07
Nodes (44): Task 2: Sets, props, shots, lighting, transitions, captions, arm_angles(), is_blinking(), _ambient(), blurred_set(), _camera(), captions(), clock() (+36 more)

### Community 31 - "render/sets.py"
Cohesion: 0.24
Nodes (9): draw_prop(), draw_set(), dress_set(), glow(), grad(), mix(), palette(), rgb() (+1 more)

### Community 32 - "toon.ts"
Cohesion: 0.07
Nodes (51): soft(), creakFx(), snapFx(), splashFx(), Arms, Blob, swingArm(), Build (+43 more)

### Community 33 - "pytest"
Cohesion: 0.22
Nodes (20): FilmScript, lock_series(), deep(), test_old_characterspec_still_valid(), test_parts_bounds(), test_shot_count_bounds(), test_style_defaults_to_blocky_and_accepts_toon(), test_unknown_character_rejected() (+12 more)

### Community 34 - "build.ts"
Cohesion: 0.06
Nodes (83): box(), buildSet(), car(), col(), cyl(), DAY, floorQ(), glow() (+75 more)

### Community 35 - "DB"
Cohesion: 0.10
Nodes (11): costs(), project_cost(), report(), DB, _decode(), _encode(), LLM, LLMError (+3 more)

### Community 37 - "test_film_driver.py"
Cohesion: 0.27
Nodes (14): shot_key(), FakeRunner, jobs(), run(), test_all_jobs_produce_clips(), test_clip_keeps_the_job_frame_size(), test_clip_without_meta_is_rerendered(), test_failed_shot_retried_alone() (+6 more)

### Community 38 - "math"
Cohesion: 0.16
Nodes (9): add_shake(), add_effect(), _glow_sphere(), build_monster(), _cracks(), _eyes(), build_prop(), mountain() (+1 more)

### Community 39 - "json"
Cohesion: 0.06
Nodes (30): kind_of(), run_batch(), _works(), _chrome(), run_cartoon(), _encode(), _kit_hash(), render_shots() (+22 more)

### Community 40 - "story.ts"
Cohesion: 0.05
Nodes (80): ANCHOR, boots(), BridgeState, Cam, camAt(), CAMS, COUNT, CRANE (+72 more)

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "Bot"
Cohesion: 0.14
Nodes (4): Candidate, DexScreener, PairSnapshot, entry_rejection()

### Community 43 - "main"
Cohesion: 0.21
Nodes (10): _matches_any(), score_deal(), find_stores(), geocode(), overpass_query(), parse_overpass(), Location, Store (+2 more)

### Community 44 - "studio/pipeline.py"
Cohesion: 0.07
Nodes (32): project_dir(), Animator, build_plan(), _srt(), VideoEditor, bible_problems(), _bts_collage(), _slot_label() (+24 more)

### Community 45 - "bodyFront"
Cohesion: 0.11
Nodes (29): extras(), P, blobPts(), bodyFront(), drawArm(), hang(), sh(), bodySide() (+21 more)

### Community 46 - "test_film_blender.py"
Cohesion: 0.08
Nodes (44): blender_python(), run_shot(), _bpy(), cam_job(), char_job(), dark_fraction(), job(), mean() (+36 more)

### Community 47 - "skill/cast.ts"
Cohesion: 0.05
Nodes (81): BARE, blank, blob(), BODY, CamInfo, CARD, CHEER, column() (+73 more)

### Community 48 - "sets.js"
Cohesion: 0.25
Nodes (27): Batch, instances(), place(), banner(), boulder(), BUILD, bunting(), castle() (+19 more)

### Community 49 - "Script"
Cohesion: 0.07
Nodes (38): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 1: Story bible models, Task 3: Character sheet, Task 4: Per-story cast + SFX + pacing prompt, Task 5: QA, Task 6: Ops (+30 more)

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "world3d.py"
Cohesion: 0.15
Nodes (8): base_sprite(), Cam, camera_path(), clip_near(), fog(), self_check(), world_for(), test_every_environment_has_a_world()

### Community 52 - "stick/render.py"
Cohesion: 0.14
Nodes (14): layer(), _camera(), _clip(), frame(), load(), produce(), sheet(), Shot (+6 more)

### Community 53 - "songstory/render.py"
Cohesion: 0.08
Nodes (39): ease_in_out(), rain_layer(), active_word(), chunk_at(), chunks(), SongStory, arm_angles(), camera() (+31 more)

### Community 55 - "Progress"
Cohesion: 0.33
Nodes (5): Benchmarks (this container), Blocky film benchmark (2026-12-14), Cost levers in place, Next, Progress

### Community 63 - "test_film_dsl.py"
Cohesion: 0.25
Nodes (5): shot(), _script(), test_a_look_changes_clothes_but_not_the_person(), test_every_look_of_the_returning_cast_is_valid(), test_shot_string_fills_defaults_and_optional_fields()

### Community 64 - "executors.py"
Cohesion: 0.10
Nodes (11): ExecutionConfig, JupiterExecutor, PaperExecutor, Fill, Going live (only after paper results convince you), How it works, Layout, Limitations (+3 more)

### Community 65 - "draw.py"
Cohesion: 0.05
Nodes (96): pic(), font_path(), _animal(), make(), f(), at(), bar(), f() (+88 more)

### Community 66 - "art.py"
Cohesion: 0.12
Nodes (20): _capsule(), _cel(), _char_sprite(), character(), _face(), _glow(), _grad(), _moon() (+12 more)

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 69 - "index.tsx"
Cohesion: 0.03
Nodes (60): postprocessing, ell(), EXPR, outfit(), P2, ring(), Spec, Card() (+52 more)

### Community 70 - "partsflip/app.js"
Cohesion: 0.06
Nodes (43): backup(), blobToDataUrl(), dbp, delPhotos(), delUnused(), download(), expenses, expForm (+35 more)

### Community 71 - "produce_film"
Cohesion: 0.17
Nodes (17): produce_film(), _safe(), Checked, Known bug, not fixed, Next, Not checked, Roblox Studio film: handoff (paused Dec 28 2026, unfinished), What exists (+9 more)

### Community 72 - "check_film"
Cohesion: 0.11
Nodes (24): Task 13: Film QA, detect(), ffprobe(), flicker_jumps(), loudness(), ModerationVerdict, open_ending(), QualityAssurance (+16 more)

### Community 73 - "Position"
Cohesion: 0.18
Nodes (3): Bot, Executor, Position

### Community 74 - "Blocky cinematic story pipeline — design"
Cohesion: 0.11
Nodes (17): Anti-goals (failure even if it technically works), Approaches, Blocky cinematic story pipeline — design, Builder's calls (settled after the builder check; owner may correct), Camera and lighting, Characters, Constraints, Decided by the owner (+9 more)

### Community 75 - "mindset/render.py"
Cohesion: 0.06
Nodes (45): Mindset shorts, What gets a channel paid (from "How I Monetized This YouTube Channel in 7 Days", mr miro), _angles(), draw_figure(), glow_figure(), skeleton(), Beat, MindsetShort (+37 more)

### Community 76 - "Catalog.Toggles"
Cohesion: 0.08
Nodes (5): Catalog, ISystem, IsWindows11, FakeSystem, IsWindows11

### Community 77 - "Accounts"
Cohesion: 0.22
Nodes (8): Accounts, creator_info(), disconnect(), tiktok_callback(), tiktok_connect(), SecretBox, test_not_connected_is_reported(), test_tokens_encrypted_and_refreshed()

### Community 78 - "math"
Cohesion: 0.07
Nodes (28): Task 7: Character rig and animation (Blender), add_extras(), face_toward(), main(), place_characters(), render(), _colour(), restyle() (+20 more)

### Community 79 - "rig.ts"
Cohesion: 0.08
Nodes (36): act(), away(), bend(), curve(), dir(), drawFace(), mouth(), DRESS (+28 more)

### Community 80 - "paint.ts"
Cohesion: 0.11
Nodes (45): beam(), beamHD(), bed(), blotch(), brick(), brickCol(), cache, chainHD() (+37 more)

### Community 81 - "bot.py"
Cohesion: 0.18
Nodes (7): _build(), cmd_run(), cmd_scan(), main(), Config, load_config(), _merge()

### Community 82 - "Orchestrator"
Cohesion: 0.08
Nodes (21): Context, main(), _load_dotenv(), Settings, Orchestrator, ctx(), fake_tiktok(), FakeTikTok (+13 more)

### Community 83 - "write_wav"
Cohesion: 0.20
Nodes (10): film_cues(), film_mix(), Line, main(), ShotTime, write_wav(), _shot(), test_cues_spread_over_shots_and_whoosh_on_set_change() (+2 more)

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
Cohesion: 0.16
Nodes (7): export(), Http, Sources, run(), SourceStatus, test_export_keeps_store_deals_only(), test_fetch_all_reports_status_and_dedupes()

### Community 91 - "Channel playbook (TikTok, Facebook Reels, YouTube Shorts)"
Cohesion: 0.25
Nodes (7): A's seven steps, and how this studio runs each one, Before applying (what the reviewer looks at), Channel playbook (TikTok, Facebook Reels, YouTube Shorts), Lanes, The daily loop (all three platforms), Thresholds (checked Dec 2026), Trend-driven rules (owner's workflow file, Dec 26 2026; these win over anything above)

### Community 92 - "MainWindow.axaml.cs"
Cohesion: 0.11
Nodes (3): InputDelay, BackupJson, WindowsTests

### Community 94 - "web/logic.js"
Cohesion: 0.11
Nodes (29): renderDecode(), CATEGORIES, categorize(), CATEGORY_RES, CHAIN_KEYS, chainForOsm(), CHAINS, cleanText() (+21 more)

### Community 95 - "num"
Cohesion: 0.24
Nodes (27): render(), backupDue(), buyers(), byChannel(), floorPrice(), keptQty(), landedCost(), leftOf() (+19 more)

### Community 96 - "WindowsSystem"
Cohesion: 0.16
Nodes (3): WindowsSystem, FilterKeys, IsWindows11

### Community 97 - "assemble.py"
Cohesion: 0.13
Nodes (19): assemble(), _groups(), _music_ass(), _norm(), subtitles_ass(), _ts(), duration(), _clip() (+11 more)

### Community 98 - "steps"
Cohesion: 0.08
Nodes (23): run, jobs, windows, name, on, pull_request, workflow_dispatch, permissions (+15 more)

### Community 99 - "plan_shots"
Cohesion: 0.40
Nodes (8): plan_shots(), line(), test_clamp_min_drops_trailing_shots(), test_frames_snap_to_15fps(), test_gaps_between_lines_go_to_previous_shot(), test_overrun_rejected(), test_shots_tile_the_line_exactly(), test_total_pins_first_cut_to_zero_and_last_to_audio_end()

### Community 100 - "renderOutgoing"
Cohesion: 0.15
Nodes (21): esc(), renderIdeas(), renderIncoming(), renderMore(), renderOutgoing(), renderShip(), renderSources(), show() (+13 more)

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
Cohesion: 0.18
Nodes (19): Task 11: Audio mix, mouth_curve(), _add(), _adsr(), envelope(), generate_music(), _hat(), _kick() (+11 more)

### Community 108 - "hero.js"
Cohesion: 0.09
Nodes (36): PAGE, drawFace(), EXPR, EXPRESSIONS, eye(), faceTexture(), mouth(), ACTIONS (+28 more)

### Community 109 - "test_units_and_api.py"
Cohesion: 0.11
Nodes (19): classify_niche(), ContentStrategist, hook_score(), hook_types(), novelty(), _terms(), TrendResearcher, refresh_trends() (+11 more)

### Community 110 - "DealFinder"
Cohesion: 0.20
Nodes (7): DealFinder, State, test_finder_end_to_end(), test_test_alert(), test_watch_once_across_runs(), test_watch_quiet_hides_location_in_errors(), _watch_env()

### Community 112 - "city.js"
Cohesion: 0.24
Nodes (23): bus(), car(), city(), CITY_SETS, dark(), flat(), glass(), jar() (+15 more)

### Community 113 - "three"
Cohesion: 0.14
Nodes (14): three, three@^0.180.0, blobMaterial(), CARD_K, cardShade(), GRAD_K, GRAD_KB, TINT_K (+6 more)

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
Cohesion: 0.17
Nodes (10): Task 10: Render driver with resume, face_png(), face_set(), _rgb(), h(), test_deterministic(), test_expressions_and_mouth_differ(), test_face_set_keys() (+2 more)

### Community 119 - "kit.js"
Cohesion: 0.08
Nodes (27): cloud(), debris(), FX, MAKE, makeFx(), rays(), ringGeo, soft() (+19 more)

### Community 120 - "test_publishing.py"
Cohesion: 0.38
Nodes (10): PublishingManager, connect(), _ready_project(), test_approve_without_tiktok_connection(), test_direct_post_end_to_end(), test_duplicate_upload_prevented(), test_inbox_upload_is_not_reported_as_published(), test_privacy_must_be_allowed_and_is_not_retried() (+2 more)

### Community 121 - "TikTokClient"
Cohesion: 0.14
Nodes (5): chunk_plan(), TikTokClient, total_chunks(), test_authorize_url_and_error_mapping(), test_chunk_plan_follows_tiktok_rules()

### Community 122 - "InputDelay.csproj"
Cohesion: 0.29
Nodes (6): net10.0, Microsoft.NET.Sdk, Avalonia.Fonts.Inter (11.3.24), Avalonia.Skia (11.3.24), Avalonia.Themes.Simple (11.3.24), Avalonia.Win32 (11.3.24)

### Community 123 - "blender/sets.py"
Cohesion: 0.24
Nodes (8): hex_rgb(), control_room(), _ground(), _pal(), plain(), _room(), _shell(), silo()

### Community 124 - "InputDelay.Tests.csproj"
Cohesion: 0.33
Nodes (5): net10.0, Microsoft.NET.Sdk, Microsoft.NET.Test.Sdk (17.14.1), xunit (2.9.3), xunit.runner.visualstudio (3.1.4)

### Community 127 - "hex_rgb"
Cohesion: 0.14
Nodes (18): char_preview(), hex_rgb(), shade(), spring(), _accessory(), _blob(), _dot_face(), _face() (+10 more)

### Community 128 - "PartsFlip GY"
Cohesion: 0.50
Nodes (3): PartsFlip GY, Run, Test

### Community 133 - "Review Focus"
Cohesion: 0.18
Nodes (11): Review Focus, Task 12: Assembly and subtitles, Task 15: Real benchmark and tuning, Task 16: Worker hand-off (owner approval needed), Task 1: Film script models, Task 2: Series cast store, Task 3: Shot timing, Task 5: Face textures (+3 more)

### Community 134 - "check.js"
Cohesion: 0.28
Nodes (5): AIR, ray, thin(), V(), WAYS

### Community 137 - "test_bot.py"
Cohesion: 0.17
Nodes (10): SafetyConfig, evaluate_report(), RugCheck, SafetyVerdict, make_bot(), Market, raw_pair(), test_buys_safe_token_skips_unsafe_and_takes_profit() (+2 more)

### Community 138 - "Draft: Clip Factory render worker prompt for blocky 3D films"
Cohesion: 0.33
Nodes (5): Draft: Clip Factory render worker prompt for blocky 3D films, Known risks, Owner decision, 2026-12-14, Owner decisions needed before applying, Proposed prompt

### Community 139 - "film/models.py"
Cohesion: 0.39
Nodes (5): CameraSpec, CharInShot, FilmSet, Monster, Shot

### Community 140 - "fantasy/package.json"
Cohesion: 0.29
Nodes (7): playwright-core, dependencies, playwright-core@^1.56.0, three@0.180.0, name, private, type

### Community 141 - "AnalyticsManager"
Cohesion: 0.43
Nodes (3): AnalyticsManager, analytics(), analytics_manual()

### Community 142 - "fetchJson"
Cohesion: 0.47
Nodes (6): fetchJson(), geocode(), loadDeals(), loadFeed(), reverseGeocode(), placeFromNominatim()

### Community 144 - "font"
Cohesion: 0.15
Nodes (10): _draw_lines(), draw_text_block(), ease_out_back(), ease_out_cubic(), fit_text(), font(), rounded(), wrap() (+2 more)

### Community 147 - "Pool"
Cohesion: 0.33
Nodes (3): draw(), makeEntry(), Pool

## Knowledge Gaps
- **19 isolated node(s):** `Scope`, `WriteScoped`, `Avalonia.Fonts.Inter (11.3.24)`, `Avalonia.Skia (11.3.24)`, `Avalonia.Themes.Simple (11.3.24)` (+14 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1023 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **32 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Task 1: Story bible models` connect `Script` to `toon.ts`, `studio/pipeline.py`?**
  _High betweenness centrality (0.318) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `create_app()` (e.g. with `Context` and `Accounts`) actually correct?**
  _`create_app()` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Scope`, `WriteScoped`, `Avalonia.Fonts.Inter (11.3.24)` to the rest of the system?**
  _19 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `re` be split into smaller, more focused modules?**
  _Cohesion score 0.14022988505747128 - nodes in this community are weakly interconnected._
- **Why does `Prop` connect `toon.ts` to `Script`?**
  _High betweenness centrality (0.318) - this node is a cross-community bridge._
- **Should `dealbot/web/app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._
- **Why does `CharacterSpec` connect `studio/pipeline.py` to `read_wav`, `studio/pipeline.py`, `create_app`, `cinematic.py`, `pytest`, `test_film_blender.py`, `Script`, `test_film_dsl.py`, `Blocky cinematic story pipeline — design`, `Orchestrator`, `test_units_and_api.py`, `test_film_faces.py`, `hex_rgb`, `Review Focus`, `film/models.py`?**
  _High betweenness centrality (0.198) - this node is a cross-community bridge._