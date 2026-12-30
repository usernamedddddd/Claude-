# Graph Report - Claude-  (2026-12-30)

## Corpus Check
- 289 files · ~348,150 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: (none) 7, .webmanifest 2, .toml 1)

## Summary
- 3603 nodes · 9910 edges · 150 communities (116 shown, 34 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 894 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a817c2c9`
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
- json
- subprocess
- studio/web/app.js
- create_app
- random
- grade.ts
- stage.js
- Deal
- cinematic.py
- render/sets.py
- toon.ts
- pytest
- build.ts
- DB
- Renderer
- test_film_driver.py
- math
- json
- story.ts
- test
- Bot
- main
- studio/pipeline.py
- src/cast.ts
- test_film_blender.py
- skill/cast.ts
- sets.js
- studio/models.py
- TikTok AI Studio
- world3d.py
- skia
- songstory/render.py
- Trend scan: 2026-12-26, about 10 AM US Central
- Progress
- install.sh script
- tiktok-studio
- test_film_dsl.py
- executors.py
- ease
- art.py
- Story bible + cinematic direction (design, approved 2026-12-03)
- World
- index.tsx
- partsflip/app.js
- produce_film
- check_film
- PairSnapshot
- Blocky cinematic story pipeline — design
- mindset/render.py
- Catalog.Toggles
- time
- math
- rig.ts
- paint.ts
- bot.py
- Orchestrator
- circ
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
- test_film_cartoon.py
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
- draw.py
- SettingTests
- city.js
- rect
- mock.luau
- gyd
- player.luau
- Daily run
- test_film_faces.py
- kit.js
- test_fantasy.py
- TikTokClient
- InputDelay.csproj
- memebot — Solana memecoin scanner & trading bot
- InputDelay.Tests.csproj
- App
- Strand
- hex_rgb
- PartsFlip GY
- Input Delay
- partsflip/sw.js
- humans_at_night.md
- Review Focus
- three
- line
- Song breakdowns: how a video is made
- test_bot.py
- Draft: Clip Factory render worker prompt for blocky 3D films
- film/models.py
- lensblur.ts
- Agent
- Http
- mindset/research.py
- canvas.py
- Review Focus
- FakeTikTok
- .addFx
- f
- moonphase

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
- `Task 16: Worker hand-off (owner approval needed)` --references--> `FilmScript`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/models.py
- `Proposed prompt` --references--> `FilmScript`  [INFERRED]
  docs/superpowers/plans/2026-12-14-worker-prompt-draft.md → tiktok_studio/studio/film/models.py
- `Characters` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/specs/2026-12-14-blocky-cinematic-pipeline-design.md → tiktok_studio/studio/models.py
- `Task 8: Camera, lighting and effects (Blender)` --references--> `face_y()`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/blender/camera.py

## Import Cycles
- None detected.

## Communities (150 total, 34 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.17
Nodes (17): EntryConfig, ExitConfig, exit_signal(), ExitSignal, make_snap(), snap(), pos(), test_entry_filters_reject() (+9 more)

### Community 1 - "re"
Cohesion: 0.12
Nodes (22): clean_text(), _matches_any(), haversine_miles(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit() (+14 more)

### Community 2 - "Position"
Cohesion: 0.21
Nodes (11): cmd_status(), RiskConfig, ClosedTrade, Position, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss() (+3 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.15
Nodes (19): cmd_export(), Config, load_config(), _load_file(), rank_deals(), score_deal(), deal(), test_category_filter() (+11 more)

### Community 4 - "dealbot/web/app.js"
Cohesion: 0.12
Nodes (36): ago(), CAT, catFilter, directionsUrl(), esc(), fetchJson(), geocode(), init() (+28 more)

### Community 5 - "entry"
Cohesion: 0.04
Nodes (45): chain, entry, allowed_quote_symbols, max_age_minutes, max_liquidity_usd, max_market_cap_usd, max_price_change_m5_pct, min_age_minutes (+37 more)

### Community 6 - "dealbot/cli.py"
Cohesion: 0.19
Nodes (15): Chain, display(), cmd_deals(), cmd_decode(), cmd_stores(), cmd_test_alert(), cmd_tips(), cmd_watch() (+7 more)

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
Cohesion: 0.14
Nodes (55): material(), bed(), bench(), bush(), cabinet(), car(), clock(), cloud() (+47 more)

### Community 21 - "read_wav"
Cohesion: 0.10
Nodes (16): Task 4: Word alignment, align_words(), _model(), _norm(), estimate_word_times(), kokoro_engine(), syllables(), TTSResult (+8 more)

### Community 22 - "json"
Cohesion: 0.09
Nodes (17): _load_dotenv(), Settings, cutter(), find_picture(), is_magenta(), lua_source(), main(), plan() (+9 more)

### Community 23 - "subprocess"
Cohesion: 0.08
Nodes (33): Actor, build_jobs(), Cam, captions(), check_motion(), Crowd, cues(), cut() (+25 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.05
Nodes (25): create_app(), approve(), calendar(), costs(), edit_character(), edit_script(), get_settings(), integrations() (+17 more)

### Community 26 - "random"
Cohesion: 0.08
Nodes (16): Task 7: Character rig and animation (Blender), main(), render(), bounds(), face_y(), head_frame(), head_point(), hide_ceilings_below() (+8 more)

### Community 27 - "grade.ts"
Cohesion: 0.13
Nodes (14): E_CB, E_CR, GRADE_DAY, GRADE_DAY2, GRADE_GOLDEN, GRADE_GOLDEN2, GRADE_STRENGTH, GradeEffect (+6 more)

### Community 28 - "stage.js"
Cohesion: 0.07
Nodes (38): shot(), checker(), THINGS, hold(), weapon(), hash(), Post, buildSet() (+30 more)

### Community 29 - "Deal"
Cohesion: 0.15
Nodes (14): chain_for_osm(), detect_chains(), categorize(), find_prices(), mentions_location(), _cents(), decode_price(), PriceSignal (+6 more)

### Community 30 - "cinematic.py"
Cohesion: 0.08
Nodes (43): Task 2: Sets, props, shots, lighting, transitions, captions, clamp(), ease_out_cubic(), is_blinking(), _ambient(), blurred_set(), _camera(), captions() (+35 more)

### Community 31 - "render/sets.py"
Cohesion: 0.17
Nodes (12): _glow(), _grad(), _set_base(), draw_prop(), draw_set(), dress_set(), glow(), grad() (+4 more)

### Community 32 - "toon.ts"
Cohesion: 0.06
Nodes (70): extras(), Arms, Blob, blobPts(), bodyFront(), drawArm(), hang(), sh() (+62 more)

### Community 33 - "pytest"
Cohesion: 0.22
Nodes (20): FilmScript, lock_series(), deep(), test_old_characterspec_still_valid(), test_parts_bounds(), test_shot_count_bounds(), test_style_defaults_to_blocky_and_accepts_toon(), test_unknown_character_rejected() (+12 more)

### Community 34 - "build.ts"
Cohesion: 0.06
Nodes (82): box(), car(), col(), cyl(), DAY, floorQ(), glow(), mk() (+74 more)

### Community 35 - "DB"
Cohesion: 0.12
Nodes (7): DB, _decode(), _encode(), LLM, LLMError, make_llm(), db()

### Community 36 - "Renderer"
Cohesion: 0.11
Nodes (7): ease_out_back(), font(), spring(), _init_worker(), _render_block(), Renderer, Camera

### Community 37 - "test_film_driver.py"
Cohesion: 0.27
Nodes (14): shot_key(), FakeRunner, jobs(), run(), test_all_jobs_produce_clips(), test_clip_keeps_the_job_frame_size(), test_clip_without_meta_is_rerendered(), test_failed_shot_retried_alone() (+6 more)

### Community 38 - "math"
Cohesion: 0.15
Nodes (12): face_toward(), add_shake(), add_effect(), _glow_sphere(), build_monster(), _cracks(), _eyes(), build_prop() (+4 more)

### Community 39 - "json"
Cohesion: 0.08
Nodes (26): assemble(), _groups(), _music_ass(), _norm(), subtitles_ass(), _ts(), blender_python(), run_shot() (+18 more)

### Community 40 - "story.ts"
Cohesion: 0.05
Nodes (82): ANCHOR, boots(), BridgeState, Cam, camAt(), CAMS, COUNT, CRANE (+74 more)

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "Bot"
Cohesion: 0.15
Nodes (3): Bot, Candidate, DexScreener

### Community 43 - "main"
Cohesion: 0.17
Nodes (10): DealFinder, find_stores(), geocode(), overpass_query(), parse_overpass(), Location, Store, State (+2 more)

### Community 44 - "studio/pipeline.py"
Cohesion: 0.08
Nodes (30): Blocky Cinematic Story Pipeline Implementation Plan, Global Constraints, Builder's calls (settled after the builder check; owner may correct), project_dir(), Animator, build_plan(), _srt(), VideoEditor (+22 more)

### Community 45 - "src/cast.ts"
Cohesion: 0.18
Nodes (9): ell(), EXPR, P2, ring(), Expr, Extra, fxBlob(), mix() (+1 more)

### Community 46 - "test_film_blender.py"
Cohesion: 0.07
Nodes (40): _bpy(), cam_job(), char_job(), dark_fraction(), job(), mean(), settings(), test_aerial_without_subject_establishes_the_town() (+32 more)

### Community 47 - "skill/cast.ts"
Cohesion: 0.05
Nodes (82): BARE, blank, blob(), BODY, CamInfo, CARD, CHEER, column() (+74 more)

### Community 48 - "sets.js"
Cohesion: 0.26
Nodes (28): buildThing(), streetTree(), Batch, instances(), mat(), place(), banner(), boulder() (+20 more)

### Community 49 - "studio/models.py"
Cohesion: 0.12
Nodes (14): match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short(), _title_for(), BrandKit (+6 more)

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "world3d.py"
Cohesion: 0.15
Nodes (8): base_sprite(), Cam, camera_path(), clip_near(), fog(), self_check(), world_for(), test_every_environment_has_a_world()

### Community 52 - "skia"
Cohesion: 0.24
Nodes (6): layer(), scene_inner(), f(), frame(), sheet(), _vignette()

### Community 53 - "songstory/render.py"
Cohesion: 0.07
Nodes (41): ease_in_out(), character(), active_word(), chunk_at(), chunks(), Actor, Beat, Char (+33 more)

### Community 55 - "Progress"
Cohesion: 0.33
Nodes (5): Benchmarks (this container), Blocky film benchmark (2026-12-14), Cost levers in place, Next, Progress

### Community 63 - "test_film_dsl.py"
Cohesion: 0.25
Nodes (5): shot(), _script(), test_a_look_changes_clothes_but_not_the_person(), test_every_look_of_the_returning_cast_is_valid(), test_shot_string_fills_defaults_and_optional_fields()

### Community 64 - "executors.py"
Cohesion: 0.13
Nodes (3): ExecutionConfig, JupiterExecutor, test_buy_signs_and_sends()

### Community 65 - "ease"
Cohesion: 0.11
Nodes (19): font_path(), bar(), f(), birds(), countdown(), f(), crowd(), ease() (+11 more)

### Community 66 - "art.py"
Cohesion: 0.15
Nodes (18): _capsule(), _cel(), _char_sprite(), _face(), _glow(), _grad(), _moon(), _oval() (+10 more)

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 69 - "index.tsx"
Cohesion: 0.05
Nodes (50): postprocessing, postprocessing@^6.39.6, outfit(), Card(), Cut(), ease(), Inner(), InShot (+42 more)

### Community 70 - "partsflip/app.js"
Cohesion: 0.06
Nodes (43): backup(), blobToDataUrl(), dbp, delPhotos(), delUnused(), download(), expenses, expForm (+35 more)

### Community 71 - "produce_film"
Cohesion: 0.15
Nodes (15): VoiceActor, produce_film(), _thumb(), _voice(), TTS, voice(), FakeRunner, script() (+7 more)

### Community 72 - "check_film"
Cohesion: 0.21
Nodes (14): check_film(), _contact_sheet(), _loud_peak(), narration_length_ok(), _vdetect(), _by_name(), good(), test_black_second_fails() (+6 more)

### Community 73 - "PairSnapshot"
Cohesion: 0.18
Nodes (6): Executor, PaperExecutor, Fill, PairSnapshot, entry_rejection(), momentum_score()

### Community 74 - "Blocky cinematic story pipeline — design"
Cohesion: 0.12
Nodes (16): Anti-goals (failure even if it technically works), Approaches, Blocky cinematic story pipeline — design, Camera and lighting, Characters, Constraints, Decided by the owner, Design (+8 more)

### Community 75 - "mindset/render.py"
Cohesion: 0.08
Nodes (33): Mindset shorts, What gets a channel paid (from "How I Monetized This YouTube Channel in 7 Days", mr miro), _angles(), draw_figure(), glow_figure(), skeleton(), Beat, MindsetShort (+25 more)

### Community 76 - "Catalog.Toggles"
Cohesion: 0.08
Nodes (5): Catalog, ISystem, IsWindows11, FakeSystem, IsWindows11

### Community 77 - "time"
Cohesion: 0.09
Nodes (24): Accounts, NotConnected, PublishingManager, creator_info(), disconnect(), tiktok_callback(), tiktok_connect(), chunk_plan() (+16 more)

### Community 78 - "math"
Cohesion: 0.09
Nodes (22): add_extras(), place_characters(), _accessory(), animate(), build_character(), _face_material(), _face_plane(), _hair() (+14 more)

### Community 79 - "rig.ts"
Cohesion: 0.08
Nodes (36): Spec, ease(), act(), away(), bend(), curve(), dir(), drawFace() (+28 more)

### Community 80 - "paint.ts"
Cohesion: 0.11
Nodes (46): soft(), beam(), beamHD(), bed(), blotch(), brick(), brickCol(), cache (+38 more)

### Community 81 - "bot.py"
Cohesion: 0.22
Nodes (6): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge()

### Community 82 - "Orchestrator"
Cohesion: 0.07
Nodes (38): Task 1: Story bible models, Task 4: Per-story cast + SFX + pacing prompt, Pipeline stages (each writes a checkpoint file; each can be re-run alone), Context, ArtDirector, cast_spec(), repair_bible(), Scriptwriter (+30 more)

### Community 83 - "circ"
Cohesion: 0.25
Nodes (19): _bear(), _bird(), circ(), f(), curve(), _deer(), _dino(), f() (+11 more)

### Community 84 - "Production engine (2026-12-14)"
Cohesion: 0.50
Nodes (3): Production engine (2026-12-14), Production engine prompt, Render worker prompt

### Community 85 - "three"
Cohesion: 0.13
Nodes (21): react, react-dom, @react-three/fiber, @react-three/postprocessing, remotion, @remotion/bundler, @remotion/renderer, @remotion/three (+13 more)

### Community 86 - "music.ts"
Cohesion: 0.14
Nodes (35): add(), add2(), beam(), box(), Built, cyl(), dream(), flat() (+27 more)

### Community 88 - "partsflip/logic.js"
Cohesion: 0.11
Nodes (34): openReceipt(), batchInfo(), batchOfItems(), CHANNELS, CONDITIONS, COUNTRIES, COURIERS, DEFAULT_SETTINGS (+26 more)

### Community 89 - "Http"
Cohesion: 0.14
Nodes (13): build(), export(), is_store_deal(), enrich(), Deal, Sources, run(), SourceStatus (+5 more)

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

### Community 97 - "test_film_cartoon.py"
Cohesion: 0.18
Nodes (15): _kit_hash(), _jobs(), runner_for(), main(), ShotTime, _drama(), _job(), test_cartoon_job_is_full_screen_30fps_with_the_set_prop() (+7 more)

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
Cohesion: 0.08
Nodes (39): Task 11: Audio mix, Task 3: Shot timing, loudness(), film_cues(), film_mix(), mouth_curve(), Line, _add() (+31 more)

### Community 108 - "hero.js"
Cohesion: 0.11
Nodes (30): drawFace(), EXPR, EXPRESSIONS, eye(), faceTexture(), mouth(), cloud(), soft() (+22 more)

### Community 109 - "test_units_and_api.py"
Cohesion: 0.07
Nodes (27): Task 13: Film QA, bible_problems(), detect(), ffprobe(), flicker_jumps(), ModerationVerdict, open_ending(), QualityAssurance (+19 more)

### Community 110 - "draw.py"
Cohesion: 0.15
Nodes (16): at(), car(), city_far(), city_near(), clock(), earth(), flowers(), hill_far() (+8 more)

### Community 112 - "city.js"
Cohesion: 0.24
Nodes (19): bus(), car(), city(), CITY_SETS, dark(), flat(), glass(), jar() (+11 more)

### Community 113 - "rect"
Cohesion: 0.19
Nodes (19): f(), door(), f(), forest_far(), hill_near(), _house(), _lamp(), lerp() (+11 more)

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
Cohesion: 0.25
Nodes (9): face_png(), face_set(), _rgb(), h(), test_deterministic(), test_expressions_and_mouth_differ(), test_face_set_keys(), test_glowing_eyes_are_bright() (+1 more)

### Community 119 - "kit.js"
Cohesion: 0.11
Nodes (24): FX, MAKE, makeFx(), ringGeo, asphalt(), blotch(), canvas(), E (+16 more)

### Community 120 - "test_fantasy.py"
Cohesion: 0.12
Nodes (8): kind_of(), run_batch(), test_batch_knows_each_kind_of_script(), test_captions_move_under_the_mouth_while_a_face_fills_the_picture(), test_cuts_fill_the_voice_and_never_drag(), test_every_script_is_valid_and_hooks_and_ends_open(), test_frame_check_reports_faults_except_the_contact_a_shot_allows(), test_only_a_checked_and_unchanged_video_can_be_approved()

### Community 122 - "InputDelay.csproj"
Cohesion: 0.29
Nodes (6): net10.0, Microsoft.NET.Sdk, Avalonia.Fonts.Inter (11.3.24), Avalonia.Skia (11.3.24), Avalonia.Themes.Simple (11.3.24), Avalonia.Win32 (11.3.24)

### Community 123 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 124 - "InputDelay.Tests.csproj"
Cohesion: 0.33
Nodes (5): net10.0, Microsoft.NET.Sdk, Microsoft.NET.Test.Sdk (17.14.1), xunit (2.9.3), xunit.runner.visualstudio (3.1.4)

### Community 127 - "hex_rgb"
Cohesion: 0.17
Nodes (16): char_preview(), hex_rgb(), shade(), _accessory(), arm_angles(), _blob(), _dot_face(), _face() (+8 more)

### Community 128 - "PartsFlip GY"
Cohesion: 0.50
Nodes (3): PartsFlip GY, Run, Test

### Community 133 - "Review Focus"
Cohesion: 0.17
Nodes (12): Review Focus, Task 10: Render driver with resume, Task 12: Assembly and subtitles, Task 14: `studio film` command (end to end), Task 15: Real benchmark and tuning, Task 16: Worker hand-off (owner approval needed), Task 1: Film script models, Task 2: Series cast store (+4 more)

### Community 134 - "three"
Cohesion: 0.14
Nodes (13): playwright-core, three, dependencies, playwright-core@^1.56.0, three@0.180.0, name, private, type (+5 more)

### Community 135 - "line"
Cohesion: 0.13
Nodes (15): bike(), f(), body(), cctv(), f(), eye_diagram(), f(), light() (+7 more)

### Community 136 - "Song breakdowns: how a video is made"
Cohesion: 0.33
Nodes (5): Limits, Make one, Rules, Song breakdowns: how a video is made, Words for shots

### Community 137 - "test_bot.py"
Cohesion: 0.16
Nodes (11): Config, SafetyConfig, evaluate_report(), RugCheck, SafetyVerdict, make_bot(), Market, raw_pair() (+3 more)

### Community 138 - "Draft: Clip Factory render worker prompt for blocky 3D films"
Cohesion: 0.33
Nodes (5): Draft: Clip Factory render worker prompt for blocky 3D films, Known risks, Owner decision, 2026-12-14, Owner decisions needed before applying, Proposed prompt

### Community 139 - "film/models.py"
Cohesion: 0.39
Nodes (5): CameraSpec, CharInShot, FilmSet, Monster, Shot

### Community 140 - "lensblur.ts"
Cohesion: 0.12
Nodes (6): GrainEffect, LensBlur, LensBlurEffect, MAIN, PRE, Stage

### Community 141 - "Agent"
Cohesion: 0.22
Nodes (4): Agent, AnalyticsManager, analytics(), analytics_manual()

### Community 143 - "mindset/research.py"
Cohesion: 0.24
Nodes (10): _get(), parse_feed(), parse_shorts(), rising(), scan(), shorts(), suggestions(), test_research_reads_titles_and_views_from_a_channel_page() (+2 more)

### Community 144 - "canvas.py"
Cohesion: 0.24
Nodes (5): _draw_lines(), draw_text_block(), fit_text(), rounded(), wrap()

### Community 145 - "Review Focus"
Cohesion: 0.29
Nodes (6): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 3: Character sheet, Task 5: QA, Task 6: Ops

### Community 148 - "f"
Cohesion: 0.67
Nodes (3): _animal(), make(), f()

## Knowledge Gaps
- **19 isolated node(s):** `Scope`, `WriteScoped`, `Avalonia.Fonts.Inter (11.3.24)`, `Avalonia.Skia (11.3.24)`, `Avalonia.Themes.Simple (11.3.24)` (+14 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1005 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **34 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Task 1: Story bible models` connect `Orchestrator` to `toon.ts`, `studio/pipeline.py`, `Review Focus`?**
  _High betweenness centrality (0.306) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `create_app()` (e.g. with `Context` and `Accounts`) actually correct?**
  _`create_app()` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Scope`, `WriteScoped`, `Avalonia.Fonts.Inter (11.3.24)` to the rest of the system?**
  _19 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `re` be split into smaller, more focused modules?**
  _Cohesion score 0.12121212121212122 - nodes in this community are weakly interconnected._
- **Why does `Prop` connect `toon.ts` to `Orchestrator`?**
  _High betweenness centrality (0.306) - this node is a cross-community bridge._
- **Should `dealbot/web/app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.12012012012012012 - nodes in this community are weakly interconnected._
- **Why does `CharacterSpec` connect `studio/pipeline.py` to `create_app`, `cinematic.py`, `pytest`, `Renderer`, `test_film_blender.py`, `studio/models.py`, `test_film_dsl.py`, `Blocky cinematic story pipeline — design`, `Orchestrator`, `test_units_and_api.py`, `test_film_faces.py`, `hex_rgb`, `Review Focus`, `film/models.py`?**
  _High betweenness centrality (0.206) - this node is a cross-community bridge._