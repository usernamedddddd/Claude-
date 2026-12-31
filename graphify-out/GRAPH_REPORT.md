# Graph Report - Claude-  (2026-12-31)

## Corpus Check
- 290 files · ~378,623 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: (none) 7, .webmanifest 2, .toml 1)

## Summary
- 3670 nodes · 10148 edges · 139 communities (110 shown, 29 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 932 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `050f0265`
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
- test_story_bible.py
- subprocess
- studio/web/app.js
- create_app
- random
- dress.js
- stage.js
- Deal
- cinematic.py
- render/sets.py
- toon.ts
- pytest
- build.ts
- DB
- sets.ts
- test_film_driver.py
- grade.ts
- json
- story.ts
- test
- Bot
- main
- Renderer
- test_fantasy.py
- test_film_blender.py
- skill/cast.ts
- sets.js
- CharacterSpec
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
- test_film_cartoon.py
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
- lensblur.ts
- kit.js
- memebot — Solana memecoin scanner & trading bot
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
- three
- studio/pipeline.py
- test_bot.py
- Draft: Clip Factory render worker prompt for blocky 3D films
- film/models.py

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
- `Task 4: Per-story cast + SFX + pacing prompt` --references--> `test_prompt_states_new_pacing()`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/tests/test_story_bible.py

## Import Cycles
- None detected.

## Communities (139 total, 29 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.22
Nodes (18): EntryConfig, ExitConfig, exit_signal(), ExitSignal, momentum_score(), make_snap(), snap(), pos() (+10 more)

### Community 1 - "re"
Cohesion: 0.13
Nodes (14): clean_text(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml(), _scan_feed(), _tag() (+6 more)

### Community 2 - "Position"
Cohesion: 0.16
Nodes (12): Bot, cmd_status(), RiskConfig, ClosedTrade, Position, open_rejection(), Portfolio, _pos() (+4 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.16
Nodes (17): Config, load_config(), _load_file(), _matches_any(), rank_deals(), score_deal(), deal(), test_category_filter() (+9 more)

### Community 4 - "dealbot/web/app.js"
Cohesion: 0.12
Nodes (36): ago(), CAT, catFilter, directionsUrl(), esc(), fetchJson(), geocode(), init() (+28 more)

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
Cohesion: 0.17
Nodes (43): material(), bed(), bench(), bush(), cabinet(), car(), clock(), cloud() (+35 more)

### Community 21 - "read_wav"
Cohesion: 0.07
Nodes (18): Task 14: `studio film` command (end to end), Task 4: Word alignment, align_words(), _model(), _norm(), _safe(), estimate_word_times(), kokoro_engine() (+10 more)

### Community 22 - "test_story_bible.py"
Cohesion: 0.10
Nodes (22): Task 1: Story bible models, bible_problems(), flicker_jumps(), open_ending(), story_ending(), _known(), _or(), Scene (+14 more)

### Community 23 - "subprocess"
Cohesion: 0.06
Nodes (42): build_plan(), Actor, approve(), build_jobs(), Cam, captions(), check_motion(), Crowd (+34 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.04
Nodes (26): create_app(), approve(), calendar(), costs(), edit_script(), get_settings(), integrations(), media_url() (+18 more)

### Community 26 - "random"
Cohesion: 0.07
Nodes (23): add_extras(), main(), render(), add_shake(), bounds(), face_y(), head_frame(), head_point() (+15 more)

### Community 27 - "dress.js"
Cohesion: 0.20
Nodes (27): buildThing(), bakery(), beamOf(), buildSheet(), cityView(), clock(), dark(), fit() (+19 more)

### Community 28 - "stage.js"
Cohesion: 0.06
Nodes (42): checker(), THINGS, HOLDS, setCast(), carry(), hold(), weapon(), Post (+34 more)

### Community 29 - "Deal"
Cohesion: 0.11
Nodes (22): Chain, chain_for_osm(), detect_chains(), build(), is_store_deal(), categorize(), enrich(), find_prices() (+14 more)

### Community 30 - "cinematic.py"
Cohesion: 0.08
Nodes (46): Task 2: Sets, props, shots, lighting, transitions, captions, clamp(), ease_out_cubic(), is_blinking(), _ambient(), blurred_set(), _camera(), clock() (+38 more)

### Community 31 - "render/sets.py"
Cohesion: 0.24
Nodes (9): draw_prop(), draw_set(), dress_set(), glow(), grad(), mix(), palette(), rgb() (+1 more)

### Community 32 - "toon.ts"
Cohesion: 0.06
Nodes (68): splashFx(), Arms, Blob, blobPts(), bodyFront(), drawArm(), hang(), sh() (+60 more)

### Community 33 - "pytest"
Cohesion: 0.22
Nodes (20): FilmScript, lock_series(), deep(), test_old_characterspec_still_valid(), test_parts_bounds(), test_shot_count_bounds(), test_style_defaults_to_blocky_and_accepts_toon(), test_unknown_character_rejected() (+12 more)

### Community 34 - "build.ts"
Cohesion: 0.06
Nodes (57): addVeg(), put(), ring(), trunk(), U(), BANNER_COL, bannerGeo(), bannerProp() (+49 more)

### Community 35 - "DB"
Cohesion: 0.13
Nodes (6): DB, _encode(), LLM, LLMError, make_llm(), db()

### Community 36 - "sets.ts"
Cohesion: 0.17
Nodes (26): box(), buildSet(), car(), col(), cyl(), DAY, floorQ(), glow() (+18 more)

### Community 37 - "test_film_driver.py"
Cohesion: 0.27
Nodes (14): shot_key(), FakeRunner, jobs(), run(), test_all_jobs_produce_clips(), test_clip_keeps_the_job_frame_size(), test_clip_without_meta_is_rerendered(), test_failed_shot_retried_alone() (+6 more)

### Community 38 - "grade.ts"
Cohesion: 0.08
Nodes (17): Inner(), makeBloom(), E_CB, E_CR, GRADE_DAY, GRADE_DAY2, GRADE_GOLDEN, GRADE_GOLDEN2 (+9 more)

### Community 39 - "json"
Cohesion: 0.09
Nodes (20): _load_dotenv(), Settings, produce_film(), _thumb(), _voice(), cutter(), find_picture(), is_magenta() (+12 more)

### Community 40 - "story.ts"
Cohesion: 0.05
Nodes (84): amp(), ANCHOR, boots(), Cam, camAt(), CAMS, COUNT, CRANE (+76 more)

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 43 - "main"
Cohesion: 0.28
Nodes (11): find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), Location, title_key(), test_feed_name_and_title_key() (+3 more)

### Community 44 - "Renderer"
Cohesion: 0.11
Nodes (11): video(), ease_out_back(), font(), spring(), captions(), encode_frames(), _init_worker(), _render_block() (+3 more)

### Community 45 - "test_fantasy.py"
Cohesion: 0.10
Nodes (9): kind_of(), run_batch(), status(), test_a_prop_is_a_weapon_or_a_thing_and_nothing_unknown_gets_in(), test_batch_knows_each_kind_of_script(), test_cuts_fill_the_voice_and_never_drag(), test_every_script_is_valid_and_hooks_and_ends_open(), test_frame_check_reports_faults_except_the_contact_a_shot_allows() (+1 more)

### Community 46 - "test_film_blender.py"
Cohesion: 0.06
Nodes (55): Task 10: Render driver with resume, blender_python(), run_shot(), _works(), face_png(), face_set(), _rgb(), _bpy() (+47 more)

### Community 47 - "skill/cast.ts"
Cohesion: 0.05
Nodes (81): BARE, blank, blob(), BODY, CamInfo, CARD, CHEER, column() (+73 more)

### Community 48 - "sets.js"
Cohesion: 0.25
Nodes (27): Batch, instances(), place(), banner(), boulder(), BUILD, bunting(), castle() (+19 more)

### Community 49 - "CharacterSpec"
Cohesion: 0.07
Nodes (40): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 3: Character sheet, Task 4: Per-story cast + SFX + pacing prompt, Task 5: QA, Task 6: Ops, Blocky Cinematic Story Pipeline Implementation Plan (+32 more)

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "world3d.py"
Cohesion: 0.21
Nodes (6): Cam, camera_path(), clip_near(), fog(), self_check(), test_every_environment_has_a_world()

### Community 52 - "stick/render.py"
Cohesion: 0.14
Nodes (13): layer(), _camera(), _clip(), frame(), load(), produce(), sheet(), Shot (+5 more)

### Community 53 - "songstory/render.py"
Cohesion: 0.09
Nodes (37): ease_in_out(), active_word(), chunk_at(), chunks(), SongStory, arm_angles(), camera(), kick_at() (+29 more)

### Community 55 - "Progress"
Cohesion: 0.33
Nodes (5): Benchmarks (this container), Blocky film benchmark (2026-12-14), Cost levers in place, Next, Progress

### Community 63 - "test_film_dsl.py"
Cohesion: 0.25
Nodes (5): shot(), _script(), test_a_look_changes_clothes_but_not_the_person(), test_every_look_of_the_returning_cast_is_valid(), test_shot_string_fills_defaults_and_optional_fields()

### Community 64 - "executors.py"
Cohesion: 0.15
Nodes (3): ExecutionConfig, JupiterExecutor, test_buy_signs_and_sends()

### Community 65 - "draw.py"
Cohesion: 0.05
Nodes (96): pic(), font_path(), _animal(), make(), f(), at(), bar(), f() (+88 more)

### Community 66 - "art.py"
Cohesion: 0.11
Nodes (22): _capsule(), _cel(), _char_sprite(), character(), _face(), _glow(), _grad(), _moon() (+14 more)

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 68 - "World"
Cohesion: 0.19
Nodes (3): mix(), World, world_for()

### Community 69 - "index.tsx"
Cohesion: 0.05
Nodes (44): ell(), EXPR, extras(), outfit(), P2, ring(), Spec, Card() (+36 more)

### Community 70 - "partsflip/app.js"
Cohesion: 0.06
Nodes (43): backup(), blobToDataUrl(), dbp, delPhotos(), delUnused(), download(), expenses, expForm (+35 more)

### Community 71 - "produce_film"
Cohesion: 0.31
Nodes (9): FakeRunner, script(), test_blocky_jobs_unchanged(), runner(), test_deadline_then_resume(), test_full_film_passes_qa(), test_short_narration_fails_before_render(), test_toon_film_renders_panel_jobs_in_paper_frame() (+1 more)

### Community 72 - "check_film"
Cohesion: 0.19
Nodes (16): ffprobe(), check_film(), _contact_sheet(), _loud_peak(), narration_length_ok(), _vdetect(), _by_name(), good() (+8 more)

### Community 73 - "PairSnapshot"
Cohesion: 0.15
Nodes (5): Executor, PaperExecutor, Fill, PairSnapshot, entry_rejection()

### Community 74 - "Blocky cinematic story pipeline — design"
Cohesion: 0.20
Nodes (9): Anti-goals (failure even if it technically works), Approaches, Blocky cinematic story pipeline — design, Constraints, Decided by the owner, Goals, Intent, Left to the builder (+1 more)

### Community 75 - "mindset/render.py"
Cohesion: 0.06
Nodes (45): Mindset shorts, What gets a channel paid (from "How I Monetized This YouTube Channel in 7 Days", mr miro), _angles(), draw_figure(), glow_figure(), skeleton(), Beat, MindsetShort (+37 more)

### Community 76 - "Catalog.Toggles"
Cohesion: 0.08
Nodes (5): Catalog, ISystem, IsWindows11, FakeSystem, IsWindows11

### Community 77 - "time"
Cohesion: 0.09
Nodes (24): Accounts, AnalyticsManager, NotConnected, PublishingManager, analytics(), analytics_manual(), creator_info(), disconnect() (+16 more)

### Community 78 - "math"
Cohesion: 0.07
Nodes (24): Task 7: Character rig and animation (Blender), face_toward(), place_characters(), _accessory(), animate(), build_character(), _face_material(), _face_plane() (+16 more)

### Community 79 - "rig.ts"
Cohesion: 0.08
Nodes (36): act(), away(), bend(), curve(), dir(), drawFace(), mouth(), DRESS (+28 more)

### Community 80 - "paint.ts"
Cohesion: 0.10
Nodes (47): win(), flagTex(), beam(), beamHD(), bed(), blotch(), brick(), brickCol() (+39 more)

### Community 81 - "bot.py"
Cohesion: 0.15
Nodes (12): _build(), cmd_run(), cmd_scan(), main(), Config, load_config(), _merge(), SafetyConfig (+4 more)

### Community 82 - "Orchestrator"
Cohesion: 0.10
Nodes (19): Context, main(), Orchestrator, ctx(), fake_tiktok(), FakeTikTok, make_settings(), orch() (+11 more)

### Community 83 - "test_film_cartoon.py"
Cohesion: 0.11
Nodes (19): _chrome(), run_cartoon(), _encode(), _kit_hash(), render_shots(), _jobs(), runner_for(), main() (+11 more)

### Community 84 - "Production engine (2026-12-14)"
Cohesion: 0.50
Nodes (3): Production engine (2026-12-14), Production engine prompt, Render worker prompt

### Community 85 - "three"
Cohesion: 0.12
Nodes (23): postprocessing, react, react-dom, @react-three/fiber, @react-three/postprocessing, remotion, @remotion/bundler, @remotion/renderer (+15 more)

### Community 86 - "music.ts"
Cohesion: 0.12
Nodes (40): add(), add2(), beam(), box(), Built, cyl(), dream(), ease() (+32 more)

### Community 88 - "partsflip/logic.js"
Cohesion: 0.11
Nodes (34): openReceipt(), batchInfo(), batchOfItems(), CHANNELS, CONDITIONS, COUNTRIES, COURIERS, DEFAULT_SETTINGS (+26 more)

### Community 89 - "Http"
Cohesion: 0.15
Nodes (8): export(), Http, feed_name(), Sources, run(), SourceStatus, test_export_keeps_store_deals_only(), test_fetch_all_reports_status_and_dedupes()

### Community 91 - "Channel playbook (TikTok, Facebook Reels, YouTube Shorts)"
Cohesion: 0.25
Nodes (7): A's seven steps, and how this studio runs each one, Before applying (what the reviewer looks at), Channel playbook (TikTok, Facebook Reels, YouTube Shorts), Lanes, The daily loop (all three platforms), Thresholds (checked Dec 2026), Trend-driven rules (owner's workflow file, Dec 26 2026; these win over anything above)

### Community 92 - "MainWindow.axaml.cs"
Cohesion: 0.11
Nodes (3): InputDelay, BackupJson, WindowsTests

### Community 94 - "web/logic.js"
Cohesion: 0.12
Nodes (27): categorize(), CATEGORY_RES, CHAIN_KEYS, chainForOsm(), CHAINS, cleanText(), decodePrice(), DEFAULTS (+19 more)

### Community 95 - "num"
Cohesion: 0.24
Nodes (27): render(), backupDue(), buyers(), byChannel(), floorPrice(), keptQty(), landedCost(), leftOf() (+19 more)

### Community 96 - "WindowsSystem"
Cohesion: 0.16
Nodes (3): WindowsSystem, FilterKeys, IsWindows11

### Community 97 - "assemble.py"
Cohesion: 0.20
Nodes (15): assemble(), _groups(), _music_ass(), _norm(), subtitles_ass(), _ts(), duration(), _clip() (+7 more)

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
Nodes (10): { chromium }, root, shot(), types, base, jobs, errs, jobs (+2 more)

### Community 105 - "Setting"
Cohesion: 0.25
Nodes (4): Setting, Scope, WriteScoped, Tweaker

### Community 106 - "renderSales"
Cohesion: 0.14
Nodes (16): day(), feeOf(), fillSettings(), load(), openSale(), renderSales(), save(), setDutyPlaceholders() (+8 more)

### Community 107 - "numpy"
Cohesion: 0.11
Nodes (29): Task 11: Audio mix, Task 13: Film QA, detect(), loudness(), film_cues(), film_mix(), Line, _add() (+21 more)

### Community 108 - "hero.js"
Cohesion: 0.08
Nodes (37): castOf(), HELD, PAGE, portrait(), drawFace(), EXPR, EXPRESSIONS, eye() (+29 more)

### Community 109 - "test_units_and_api.py"
Cohesion: 0.08
Nodes (26): match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short(), _title_for(), classify_niche() (+18 more)

### Community 110 - "DealFinder"
Cohesion: 0.22
Nodes (8): DealFinder, Store, State, test_finder_end_to_end(), test_test_alert(), test_watch_once_across_runs(), test_watch_quiet_hides_location_in_errors(), _watch_env()

### Community 112 - "city.js"
Cohesion: 0.23
Nodes (24): bus(), car(), city(), CITY_SETS, dark(), flat(), glass(), jar() (+16 more)

### Community 113 - "three"
Cohesion: 0.16
Nodes (11): blobMaterial(), CARD_K, cardShade(), GRAD_K, GRAD_KB, TINT_K, CHAR, LFB (+3 more)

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

### Community 118 - "lensblur.ts"
Cohesion: 0.12
Nodes (6): GrainEffect, LensBlur, LensBlurEffect, MAIN, PRE, Stage

### Community 119 - "kit.js"
Cohesion: 0.08
Nodes (27): cloud(), debris(), FX, MAKE, makeFx(), rays(), ringGeo, soft() (+19 more)

### Community 120 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 121 - "TikTokClient"
Cohesion: 0.14
Nodes (5): chunk_plan(), TikTokClient, total_chunks(), test_authorize_url_and_error_mapping(), test_chunk_plan_follows_tiktok_rules()

### Community 122 - "InputDelay.csproj"
Cohesion: 0.29
Nodes (6): net10.0, Microsoft.NET.Sdk, Avalonia.Fonts.Inter (11.3.24), Avalonia.Skia (11.3.24), Avalonia.Themes.Simple (11.3.24), Avalonia.Win32 (11.3.24)

### Community 123 - "blender/sets.py"
Cohesion: 0.24
Nodes (12): mountain(), pipes(), _ceiling_lights(), control_room(), corridor(), _ground(), lab(), _pal() (+4 more)

### Community 124 - "InputDelay.Tests.csproj"
Cohesion: 0.33
Nodes (5): net10.0, Microsoft.NET.Sdk, Microsoft.NET.Test.Sdk (17.14.1), xunit (2.9.3), xunit.runner.visualstudio (3.1.4)

### Community 127 - "hex_rgb"
Cohesion: 0.08
Nodes (26): char_preview(), _draw_lines(), draw_text_block(), fit_text(), hex_rgb(), rounded(), shade(), wrap() (+18 more)

### Community 128 - "PartsFlip GY"
Cohesion: 0.50
Nodes (3): PartsFlip GY, Run, Test

### Community 133 - "Review Focus"
Cohesion: 0.18
Nodes (11): Review Focus, Task 12: Assembly and subtitles, Task 15: Real benchmark and tuning, Task 16: Worker hand-off (owner approval needed), Task 1: Film script models, Task 2: Series cast store, Task 3: Shot timing, Task 5: Face textures (+3 more)

### Community 134 - "three"
Cohesion: 0.14
Nodes (13): playwright-core, three, dependencies, playwright-core@^1.56.0, three@0.180.0, name, private, type (+5 more)

### Community 136 - "studio/pipeline.py"
Cohesion: 0.10
Nodes (9): Agent, project_dir(), Animator, _srt(), VideoEditor, VoiceActor, ModerationVerdict, QualityAssurance (+1 more)

### Community 137 - "test_bot.py"
Cohesion: 0.27
Nodes (5): make_bot(), Market, raw_pair(), test_buys_safe_token_skips_unsafe_and_takes_profit(), test_liquidity_pull_triggers_exit()

### Community 138 - "Draft: Clip Factory render worker prompt for blocky 3D films"
Cohesion: 0.33
Nodes (5): Draft: Clip Factory render worker prompt for blocky 3D films, Known risks, Owner decision, 2026-12-14, Owner decisions needed before applying, Proposed prompt

### Community 139 - "film/models.py"
Cohesion: 0.39
Nodes (5): CameraSpec, CharInShot, FilmSet, Monster, Shot

## Knowledge Gaps
- **19 isolated node(s):** `Scope`, `WriteScoped`, `Avalonia.Fonts.Inter (11.3.24)`, `Avalonia.Skia (11.3.24)`, `Avalonia.Themes.Simple (11.3.24)` (+14 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1024 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **29 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Task 1: Story bible models` connect `test_story_bible.py` to `toon.ts`, `CharacterSpec`?**
  _High betweenness centrality (0.327) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `create_app()` (e.g. with `Context` and `Accounts`) actually correct?**
  _`create_app()` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Scope`, `WriteScoped`, `Avalonia.Fonts.Inter (11.3.24)` to the rest of the system?**
  _19 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `re` be split into smaller, more focused modules?**
  _Cohesion score 0.13438735177865613 - nodes in this community are weakly interconnected._
- **Why does `Prop` connect `toon.ts` to `test_story_bible.py`?**
  _High betweenness centrality (0.327) - this node is a cross-community bridge._
- **Should `dealbot/web/app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.11861861861861862 - nodes in this community are weakly interconnected._
- **Why does `CharacterSpec` connect `CharacterSpec` to `test_story_bible.py`, `subprocess`, `create_app`, `cinematic.py`, `pytest`, `Renderer`, `test_film_blender.py`, `test_film_dsl.py`, `Orchestrator`, `test_units_and_api.py`, `hex_rgb`, `Review Focus`, `studio/pipeline.py`, `film/models.py`?**
  _High betweenness centrality (0.229) - this node is a cross-community bridge._