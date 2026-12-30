# Graph Report - Claude-  (2026-12-30)

## Corpus Check
- 288 files · ~345,304 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: (none) 7, .webmanifest 2, .toml 1)

## Summary
- 3581 nodes · 9871 edges · 138 communities (111 shown, 27 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 892 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a6a46633`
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
- tts.py
- Orchestrator
- subprocess
- studio/web/app.js
- create_app
- random
- test_sources_geo.py
- stage.js
- Deal
- cinematic.py
- render/sets.py
- toon.ts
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
- DealFinder
- CharacterSpec
- canvas.py
- test_film_blender.py
- skill/cast.ts
- sets.js
- CharacterSpec
- TikTok AI Studio
- hex_rgb
- stick/render.py
- songstory/render.py
- Trend scan: 2026-12-26, about 10 AM US Central
- Progress
- install.sh script
- tiktok-studio
- test_units_and_api.py
- executors.py
- draw.py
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
- Bot
- memebot — Solana memecoin scanner & trading bot
- json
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
- film/models.py
- renderOutgoing
- dsl.py
- MouseReports
- layout.py
- browser.e2e.mjs
- Setting
- renderSales
- circ
- hero.js
- Agent
- ease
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
- rng
- InputDelay.csproj
- Http
- InputDelay.Tests.csproj
- App
- Strand
- math
- PartsFlip GY
- Input Delay
- partsflip/sw.js
- humans_at_night.md
- paint
- three
- .addFx
- Song breakdowns: how a video is made
- fig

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
- `Global Constraints` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/models.py
- `Characters` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/specs/2026-12-14-blocky-cinematic-pipeline-design.md → tiktok_studio/studio/models.py
- `Task 3: Shot timing` --references--> `Line`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/models.py
- `Task 8: Camera, lighting and effects (Blender)` --references--> `face_y()`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/blender/camera.py

## Import Cycles
- None detected.

## Communities (138 total, 27 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.22
Nodes (18): EntryConfig, ExitConfig, exit_signal(), ExitSignal, momentum_score(), make_snap(), snap(), pos() (+10 more)

### Community 1 - "re"
Cohesion: 0.15
Nodes (17): clean_text(), _matches_any(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml(), _scan_feed() (+9 more)

### Community 2 - "Position"
Cohesion: 0.30
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.14
Nodes (19): Config, load_config(), _load_file(), rank_deals(), fake_http(), deal(), test_category_filter(), test_cli_decode() (+11 more)

### Community 4 - "dealbot/web/app.js"
Cohesion: 0.13
Nodes (34): ago(), CAT, catFilter, directionsUrl(), esc(), fetchJson(), geocode(), init() (+26 more)

### Community 5 - "entry"
Cohesion: 0.04
Nodes (45): chain, entry, allowed_quote_symbols, max_age_minutes, max_liquidity_usd, max_market_cap_usd, max_price_change_m5_pct, min_age_minutes (+37 more)

### Community 6 - "dealbot/cli.py"
Cohesion: 0.16
Nodes (15): display(), cmd_deals(), cmd_decode(), cmd_export(), cmd_stores(), cmd_test_alert(), cmd_tips(), cmd_watch() (+7 more)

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

### Community 21 - "tts.py"
Cohesion: 0.06
Nodes (39): Task 11: Audio mix, align_words(), _model(), _norm(), film_mix(), mouth_curve(), estimate_word_times(), kokoro_engine() (+31 more)

### Community 22 - "Orchestrator"
Cohesion: 0.09
Nodes (21): Context, main(), _load_dotenv(), Settings, Orchestrator, ctx(), fake_tiktok(), FakeTikTok (+13 more)

### Community 23 - "subprocess"
Cohesion: 0.09
Nodes (33): _works(), Actor, approve(), build_jobs(), Cam, captions(), Crowd, cues() (+25 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.05
Nodes (25): create_app(), approve(), calendar(), costs(), edit_character(), edit_script(), get_settings(), integrations() (+17 more)

### Community 26 - "random"
Cohesion: 0.08
Nodes (16): Task 7: Character rig and animation (Blender), main(), render(), bounds(), face_y(), head_frame(), head_point(), hide_ceilings_below() (+8 more)

### Community 27 - "test_sources_geo.py"
Cohesion: 0.21
Nodes (9): Chain, chain_for_osm(), find_stores(), haversine_miles(), overpass_query(), parse_overpass(), test_chain_for_osm(), test_haversine() (+1 more)

### Community 28 - "stage.js"
Cohesion: 0.07
Nodes (33): THINGS, ACTIONS, flutter(), poseHero(), Post, buildSet(), LIGHTS, lin() (+25 more)

### Community 29 - "Deal"
Cohesion: 0.16
Nodes (17): detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Location, _cents(), decode_price() (+9 more)

### Community 30 - "cinematic.py"
Cohesion: 0.08
Nodes (41): Task 2: Sets, props, shots, lighting, transitions, captions, spring(), is_blinking(), _ambient(), blurred_set(), _camera(), captions(), clock() (+33 more)

### Community 31 - "render/sets.py"
Cohesion: 0.17
Nodes (12): _glow(), _grad(), _set_base(), draw_prop(), draw_set(), dress_set(), glow(), grad() (+4 more)

### Community 32 - "toon.ts"
Cohesion: 0.06
Nodes (78): ell(), EXPR, extras(), P2, ring(), P, Arms, Blob (+70 more)

### Community 33 - "world3d.py"
Cohesion: 0.21
Nodes (6): Cam, camera_path(), clip_near(), fog(), self_check(), test_every_environment_has_a_world()

### Community 34 - "build.ts"
Cohesion: 0.06
Nodes (82): BED, box(), car(), col(), cyl(), DAY, floorQ(), glow() (+74 more)

### Community 35 - "DB"
Cohesion: 0.12
Nodes (6): DB, _encode(), LLM, LLMError, make_llm(), db()

### Community 36 - "Renderer"
Cohesion: 0.13
Nodes (6): clamp(), ease_out_back(), arm_angles(), mouth_level(), Renderer, Camera

### Community 37 - "test_film_driver.py"
Cohesion: 0.27
Nodes (14): shot_key(), FakeRunner, jobs(), run(), test_all_jobs_produce_clips(), test_clip_keeps_the_job_frame_size(), test_clip_without_meta_is_rerendered(), test_failed_shot_retried_alone() (+6 more)

### Community 38 - "pytest"
Cohesion: 0.08
Nodes (42): Review Focus, Task 12: Assembly and subtitles, Task 15: Real benchmark and tuning, Task 16: Worker hand-off (owner approval needed), Task 1: Film script models, Task 2: Series cast store, Task 3: Shot timing, Task 4: Word alignment (+34 more)

### Community 39 - "subprocess"
Cohesion: 0.19
Nodes (14): assemble(), _groups(), _music_ass(), _norm(), subtitles_ass(), _ts(), _clip(), _probe() (+6 more)

### Community 40 - "story.ts"
Cohesion: 0.05
Nodes (88): amp(), ANCHOR, boots(), BridgeState, bridgeState(), Cam, camAt(), CAMS (+80 more)

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "bot.py"
Cohesion: 0.13
Nodes (11): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge(), SafetyConfig, evaluate_report() (+3 more)

### Community 43 - "DealFinder"
Cohesion: 0.23
Nodes (3): score_deal(), Store, State

### Community 44 - "CharacterSpec"
Cohesion: 0.07
Nodes (30): project_dir(), build_plan(), _srt(), VideoEditor, VoiceActor, bible_problems(), flicker_jumps(), _bts_collage() (+22 more)

### Community 45 - "canvas.py"
Cohesion: 0.16
Nodes (10): _draw_lines(), draw_text_block(), ease_out_cubic(), fit_text(), font(), rounded(), wrap(), _insert_phone() (+2 more)

### Community 46 - "test_film_blender.py"
Cohesion: 0.08
Nodes (44): blender_python(), run_shot(), _bpy(), cam_job(), char_job(), dark_fraction(), job(), mean() (+36 more)

### Community 47 - "skill/cast.ts"
Cohesion: 0.05
Nodes (78): BARE, blank, blob(), BODY, CamInfo, CARD, CHEER, column() (+70 more)

### Community 48 - "sets.js"
Cohesion: 0.27
Nodes (30): car(), city(), glass(), streetLamp(), streetTree(), tower(), mat(), place() (+22 more)

### Community 49 - "CharacterSpec"
Cohesion: 0.07
Nodes (39): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 1: Story bible models, Task 3: Character sheet, Task 4: Per-story cast + SFX + pacing prompt, Task 5: QA, Task 6: Ops (+31 more)

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "hex_rgb"
Cohesion: 0.18
Nodes (15): char_preview(), hex_rgb(), shade(), _accessory(), _blob(), _dot_face(), _face(), _hair() (+7 more)

### Community 52 - "stick/render.py"
Cohesion: 0.13
Nodes (13): layer(), _camera(), _clip(), frame(), load(), produce(), sheet(), Shot (+5 more)

### Community 53 - "songstory/render.py"
Cohesion: 0.09
Nodes (37): ease_in_out(), active_word(), chunk_at(), chunks(), SongStory, arm_angles(), camera(), kick_at() (+29 more)

### Community 55 - "Progress"
Cohesion: 0.33
Nodes (5): Benchmarks (this container), Blocky film benchmark (2026-12-14), Cost levers in place, Next, Progress

### Community 63 - "test_units_and_api.py"
Cohesion: 0.08
Nodes (25): Task 13: Film QA, detect(), ffprobe(), loudness(), ModerationVerdict, open_ending(), QualityAssurance, story_ending() (+17 more)

### Community 64 - "executors.py"
Cohesion: 0.13
Nodes (3): ExecutionConfig, JupiterExecutor, test_buy_signs_and_sends()

### Community 65 - "draw.py"
Cohesion: 0.08
Nodes (40): _animal(), make(), f(), at(), bike(), city_far(), city_near(), clock() (+32 more)

### Community 66 - "art.py"
Cohesion: 0.13
Nodes (20): _capsule(), _cel(), _char_sprite(), character(), _face(), _glow(), _grad(), _moon() (+12 more)

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 68 - "World"
Cohesion: 0.19
Nodes (3): mix(), World, world_for()

### Community 69 - "index.tsx"
Cohesion: 0.04
Nodes (53): outfit(), Card(), Cut(), ease(), Inner(), InShot, Job, LID (+45 more)

### Community 70 - "partsflip/app.js"
Cohesion: 0.06
Nodes (43): backup(), blobToDataUrl(), dbp, delPhotos(), delUnused(), download(), expenses, expForm (+35 more)

### Community 71 - "produce_film"
Cohesion: 0.15
Nodes (18): produce_film(), _safe(), _thumb(), Checked, Known bug, not fixed, Next, Not checked, Roblox Studio film: handoff (paused Dec 28 2026, unfinished) (+10 more)

### Community 72 - "check_film"
Cohesion: 0.21
Nodes (13): check_film(), _contact_sheet(), _loud_peak(), _vdetect(), _by_name(), good(), test_black_second_fails(), test_failed_or_pending_shots_fail() (+5 more)

### Community 73 - "PairSnapshot"
Cohesion: 0.14
Nodes (6): Executor, PaperExecutor, Fill, PairSnapshot, Position, entry_rejection()

### Community 74 - "Blocky cinematic story pipeline — design"
Cohesion: 0.11
Nodes (18): Anti-goals (failure even if it technically works), Approaches, Blocky cinematic story pipeline — design, Builder's calls (settled after the builder check; owner may correct), Camera and lighting, Characters, Constraints, Decided by the owner (+10 more)

### Community 75 - "mindset/render.py"
Cohesion: 0.06
Nodes (45): Mindset shorts, What gets a channel paid (from "How I Monetized This YouTube Channel in 7 Days", mr miro), _angles(), draw_figure(), glow_figure(), skeleton(), Beat, MindsetShort (+37 more)

### Community 76 - "Catalog.Toggles"
Cohesion: 0.08
Nodes (5): Catalog, ISystem, IsWindows11, FakeSystem, IsWindows11

### Community 77 - "time"
Cohesion: 0.06
Nodes (29): Accounts, AnalyticsManager, NotConnected, PublishingManager, analytics(), analytics_manual(), creator_info(), disconnect() (+21 more)

### Community 78 - "math"
Cohesion: 0.09
Nodes (22): add_extras(), place_characters(), _accessory(), animate(), build_character(), _face_material(), _face_plane(), _hair() (+14 more)

### Community 79 - "rig.ts"
Cohesion: 0.08
Nodes (37): Spec, act(), away(), bend(), curve(), dir(), drawFace(), mouth() (+29 more)

### Community 80 - "paint.ts"
Cohesion: 0.10
Nodes (47): win(), chapelTex(), clockTex(), flagTex(), beam(), beamHD(), bed(), blotch() (+39 more)

### Community 81 - "Bot"
Cohesion: 0.11
Nodes (9): Bot, Candidate, Config, DexScreener, make_bot(), Market, raw_pair(), test_buys_safe_token_skips_unsafe_and_takes_profit() (+1 more)

### Community 82 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 83 - "json"
Cohesion: 0.11
Nodes (13): _decode(), status(), _voice(), cutter(), find_picture(), is_magenta(), lua_source(), main() (+5 more)

### Community 84 - "Production engine (2026-12-14)"
Cohesion: 0.50
Nodes (3): Production engine (2026-12-14), Production engine prompt, Render worker prompt

### Community 85 - "three"
Cohesion: 0.12
Nodes (23): postprocessing, react, react-dom, @react-three/fiber, @react-three/postprocessing, remotion, @remotion/bundler, @remotion/renderer (+15 more)

### Community 86 - "music.ts"
Cohesion: 0.13
Nodes (38): add(), add2(), beam(), box(), Built, cyl(), dream(), ease() (+30 more)

### Community 88 - "partsflip/logic.js"
Cohesion: 0.11
Nodes (34): openReceipt(), batchInfo(), batchOfItems(), CHANNELS, CONDITIONS, COUNTRIES, COURIERS, DEFAULT_SETTINGS (+26 more)

### Community 89 - "Http"
Cohesion: 0.13
Nodes (12): build(), export(), is_store_deal(), DealFinder, Deal, feed_name(), Sources, run() (+4 more)

### Community 91 - "Channel playbook (TikTok, Facebook Reels, YouTube Shorts)"
Cohesion: 0.25
Nodes (7): A's seven steps, and how this studio runs each one, Before applying (what the reviewer looks at), Channel playbook (TikTok, Facebook Reels, YouTube Shorts), Lanes, The daily loop (all three platforms), Thresholds (checked Dec 2026), Trend-driven rules (owner's workflow file, Dec 26 2026; these win over anything above)

### Community 92 - "MainWindow.axaml.cs"
Cohesion: 0.11
Nodes (3): InputDelay, BackupJson, WindowsTests

### Community 94 - "web/logic.js"
Cohesion: 0.11
Nodes (29): CATEGORIES, categorize(), CATEGORY_RES, CHAIN_KEYS, chainForOsm(), CHAINS, cleanText(), decodePrice() (+21 more)

### Community 95 - "num"
Cohesion: 0.24
Nodes (27): render(), backupDue(), buyers(), byChannel(), floorPrice(), keptQty(), landedCost(), leftOf() (+19 more)

### Community 96 - "WindowsSystem"
Cohesion: 0.16
Nodes (3): WindowsSystem, FilterKeys, IsWindows11

### Community 97 - "film/pipeline.py"
Cohesion: 0.11
Nodes (16): Task 14: `studio film` command (end to end), _chrome(), run_cartoon(), _encode(), _kit_hash(), render_shots(), _jobs(), runner_for() (+8 more)

### Community 98 - "steps"
Cohesion: 0.08
Nodes (23): run, jobs, windows, name, on, pull_request, workflow_dispatch, permissions (+15 more)

### Community 99 - "film/models.py"
Cohesion: 0.15
Nodes (19): film_cues(), CameraSpec, CharInShot, FilmSet, Line, Monster, Shot, plan_shots() (+11 more)

### Community 100 - "renderOutgoing"
Cohesion: 0.15
Nodes (21): esc(), renderIdeas(), renderIncoming(), renderMore(), renderOutgoing(), renderShip(), renderSources(), show() (+13 more)

### Community 101 - "dsl.py"
Cohesion: 0.15
Nodes (5): film(), _films_dir(), make(), test_a_breakdown_without_sources_or_in_another_style_is_refused(), test_labels_props_beat_and_cuts_reach_the_renderer()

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

### Community 107 - "circ"
Cohesion: 0.23
Nodes (24): _bear(), f(), _bird(), body(), circ(), f(), curve(), _deer() (+16 more)

### Community 108 - "hero.js"
Cohesion: 0.15
Nodes (23): drawFace(), EXPR, EXPRESSIONS, eye(), faceTexture(), mouth(), add(), buildHero() (+15 more)

### Community 109 - "Agent"
Cohesion: 0.13
Nodes (7): Agent, Animator, classify_niche(), TrendResearcher, refresh_trends(), ImageGen, TrendItem

### Community 110 - "ease"
Cohesion: 0.12
Nodes (16): font_path(), bar(), f(), car(), f(), cctv(), f(), countdown() (+8 more)

### Community 112 - "city.js"
Cohesion: 0.22
Nodes (16): buildThing(), bus(), CITY_SETS, dark(), flat(), jar(), lampM(), panel() (+8 more)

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
Cohesion: 0.18
Nodes (15): asphalt(), blotch(), E, facade(), M, matCache, PAINT, paving() (+7 more)

### Community 120 - "test_fantasy.py"
Cohesion: 0.16
Nodes (6): kind_of(), run_batch(), test_a_prop_is_a_weapon_or_a_thing_and_nothing_unknown_gets_in(), test_batch_knows_each_kind_of_script(), test_every_script_is_valid_and_hooks_and_ends_open(), test_script_words_match_the_renderer()

### Community 121 - "rng"
Cohesion: 0.19
Nodes (11): cloud(), FX, MAKE, makeFx(), ringGeo, soft(), canvas(), rng() (+3 more)

### Community 122 - "InputDelay.csproj"
Cohesion: 0.29
Nodes (6): net10.0, Microsoft.NET.Sdk, Avalonia.Fonts.Inter (11.3.24), Avalonia.Skia (11.3.24), Avalonia.Themes.Simple (11.3.24), Avalonia.Win32 (11.3.24)

### Community 123 - "Http"
Cohesion: 0.36
Nodes (3): geocode(), Http, test_geocode_zip()

### Community 124 - "InputDelay.Tests.csproj"
Cohesion: 0.33
Nodes (5): net10.0, Microsoft.NET.Sdk, Microsoft.NET.Test.Sdk (17.14.1), xunit (2.9.3), xunit.runner.visualstudio (3.1.4)

### Community 127 - "math"
Cohesion: 0.15
Nodes (12): face_toward(), add_shake(), add_effect(), _glow_sphere(), build_monster(), _cracks(), _eyes(), build_prop() (+4 more)

### Community 128 - "PartsFlip GY"
Cohesion: 0.50
Nodes (3): PartsFlip GY, Run, Test

### Community 133 - "paint"
Cohesion: 0.22
Nodes (9): moths(), f(), paint(), panels(), f(), poly(), rays(), f() (+1 more)

### Community 134 - "three"
Cohesion: 0.28
Nodes (8): playwright-core, three, dependencies, playwright-core@^1.56.0, three@0.180.0, name, private, type

### Community 135 - ".addFx"
Cohesion: 0.29
Nodes (4): draw(), soft(), fxPuff(), fxStars()

### Community 136 - "Song breakdowns: how a video is made"
Cohesion: 0.29
Nodes (6): Limits, Make one, Parts, Rules, Song breakdowns: how a video is made, Words for shots

### Community 137 - "fig"
Cohesion: 0.29
Nodes (6): birds(), crowd(), fig(), sun(), f(), test_a_sleeper_stops_where_they_drop()

## Knowledge Gaps
- **19 isolated node(s):** `Scope`, `WriteScoped`, `Avalonia.Fonts.Inter (11.3.24)`, `Avalonia.Skia (11.3.24)`, `Avalonia.Themes.Simple (11.3.24)` (+14 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 996 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **27 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Task 1: Story bible models` connect `CharacterSpec` to `toon.ts`, `CharacterSpec`?**
  _High betweenness centrality (0.325) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `create_app()` (e.g. with `Context` and `Accounts`) actually correct?**
  _`create_app()` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Scope`, `WriteScoped`, `Avalonia.Fonts.Inter (11.3.24)` to the rest of the system?**
  _19 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `re` be split into smaller, more focused modules?**
  _Cohesion score 0.1455026455026455 - nodes in this community are weakly interconnected._
- **Why does `Prop` connect `toon.ts` to `CharacterSpec`?**
  _High betweenness centrality (0.325) - this node is a cross-community bridge._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.135632183908046 - nodes in this community are weakly interconnected._
- **Why does `CharacterSpec` connect `CharacterSpec` to `Orchestrator`, `create_app`, `cinematic.py`, `Renderer`, `pytest`, `test_film_blender.py`, `CharacterSpec`, `hex_rgb`, `test_units_and_api.py`, `Blocky cinematic story pipeline — design`, `film/models.py`, `test_film_faces.py`?**
  _High betweenness centrality (0.209) - this node is a cross-community bridge._