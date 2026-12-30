# Graph Report - Claude-  (2026-12-30)

## Corpus Check
- 289 files · ~347,876 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: (none) 7, .webmanifest 2, .toml 1)

## Summary
- 3602 nodes · 9908 edges · 142 communities (112 shown, 30 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 894 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6d5eebb2`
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
- pytest
- subprocess
- story.ts
- test
- bot.py
- main
- studio/pipeline.py
- src/cast.ts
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
- time
- math
- rig.ts
- paint.ts
- bot.py
- Orchestrator
- fantasy/package.json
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
- blender/sets.py
- SettingTests
- city.js
- 3D story episodes (`studio fantasy`)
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
- compositor.py
- PartsFlip GY
- Input Delay
- partsflip/sw.js
- humans_at_night.md
- Review Focus
- check.js
- fetchJson
- Song breakdowns: how a video is made
- test_bot.py
- Draft: Clip Factory render worker prompt for blocky 3D films
- film/models.py
- Pool
- film/audio.py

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
- `Task 3: Shot timing` --references--> `Line`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/models.py
- `Task 1: Story bible models` --references--> `Prop`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/cartoon/src/skill/toon.ts
- `Task 16: Worker hand-off (owner approval needed)` --references--> `FilmScript`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/models.py
- `Proposed prompt` --references--> `FilmScript`  [INFERRED]
  docs/superpowers/plans/2026-12-14-worker-prompt-draft.md → tiktok_studio/studio/film/models.py
- `Characters` --references--> `CharacterSpec`  [INFERRED]
  docs/superpowers/specs/2026-12-14-blocky-cinematic-pipeline-design.md → tiktok_studio/studio/models.py

## Import Cycles
- None detected.

## Communities (142 total, 30 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.33
Nodes (14): ExitConfig, exit_signal(), make_snap(), snap(), pos(), test_entry_filters_reject(), test_hold_when_nothing_triggers(), test_liquidity_collapse_exits_first() (+6 more)

### Community 1 - "re"
Cohesion: 0.12
Nodes (19): clean_text(), haversine_miles(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml(), _scan_feed() (+11 more)

### Community 2 - "Position"
Cohesion: 0.30
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.17
Nodes (16): Config, load_config(), _load_file(), _matches_any(), rank_deals(), score_deal(), deal(), test_category_filter() (+8 more)

### Community 4 - "dealbot/web/app.js"
Cohesion: 0.14
Nodes (28): ago(), CAT, catFilter, directionsUrl(), esc(), init(), isApple, loadStores() (+20 more)

### Community 5 - "entry"
Cohesion: 0.04
Nodes (45): chain, entry, allowed_quote_symbols, max_age_minutes, max_liquidity_usd, max_market_cap_usd, max_price_change_m5_pct, min_age_minutes (+37 more)

### Community 6 - "dealbot/cli.py"
Cohesion: 0.18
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
Cohesion: 0.17
Nodes (43): material(), bed(), bench(), bush(), cabinet(), car(), clock(), cloud() (+35 more)

### Community 21 - "read_wav"
Cohesion: 0.09
Nodes (18): Task 14: `studio film` command (end to end), Task 4: Word alignment, align_words(), _model(), _norm(), estimate_word_times(), kokoro_engine(), syllables() (+10 more)

### Community 22 - "json"
Cohesion: 0.07
Nodes (22): main(), _load_dotenv(), Settings, status(), _voice(), _probe(), produce_mindset(), cutter() (+14 more)

### Community 23 - "subprocess"
Cohesion: 0.08
Nodes (35): Actor, approve(), build_jobs(), Cam, captions(), check_motion(), Crowd, cues() (+27 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.05
Nodes (26): create_app(), approve(), calendar(), costs(), edit_character(), edit_script(), get_settings(), integrations() (+18 more)

### Community 26 - "random"
Cohesion: 0.07
Nodes (23): add_extras(), main(), render(), add_shake(), bounds(), face_y(), head_frame(), head_point() (+15 more)

### Community 27 - "grade.ts"
Cohesion: 0.13
Nodes (14): E_CB, E_CR, GRADE_DAY, GRADE_DAY2, GRADE_GOLDEN, GRADE_GOLDEN2, GRADE_STRENGTH, GradeEffect (+6 more)

### Community 28 - "stage.js"
Cohesion: 0.07
Nodes (34): shot(), checker(), THINGS, Post, buildSet(), LIGHTS, lin(), makeSky() (+26 more)

### Community 29 - "Deal"
Cohesion: 0.13
Nodes (20): Chain, chain_for_osm(), detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Deal (+12 more)

### Community 30 - "cinematic.py"
Cohesion: 0.08
Nodes (46): Task 2: Sets, props, shots, lighting, transitions, captions, clamp(), ease_out_cubic(), is_blinking(), _ambient(), blurred_set(), _camera(), captions() (+38 more)

### Community 31 - "render/sets.py"
Cohesion: 0.24
Nodes (9): draw_prop(), draw_set(), dress_set(), glow(), grad(), mix(), palette(), rgb() (+1 more)

### Community 32 - "toon.ts"
Cohesion: 0.06
Nodes (75): extras(), P, creakFx(), puddle(), splashFx(), Arms, Blob, blobPts() (+67 more)

### Community 33 - "pytest"
Cohesion: 0.38
Nodes (11): FilmScript, deep(), test_old_characterspec_still_valid(), test_parts_bounds(), test_shot_count_bounds(), test_style_defaults_to_blocky_and_accepts_toon(), test_unknown_character_rejected(), test_unknown_look_at_and_subject_rejected() (+3 more)

### Community 34 - "build.ts"
Cohesion: 0.05
Nodes (83): BED, box(), car(), col(), cyl(), DAY, floorQ(), glow() (+75 more)

### Community 35 - "DB"
Cohesion: 0.10
Nodes (7): DB, _decode(), _encode(), LLM, LLMError, make_llm(), db()

### Community 36 - "Renderer"
Cohesion: 0.12
Nodes (8): _draw_lines(), draw_text_block(), ease_out_back(), fit_text(), font(), spring(), wrap(), Renderer

### Community 37 - "test_film_driver.py"
Cohesion: 0.27
Nodes (14): shot_key(), FakeRunner, jobs(), run(), test_all_jobs_produce_clips(), test_clip_keeps_the_job_frame_size(), test_clip_without_meta_is_rerendered(), test_failed_shot_retried_alone() (+6 more)

### Community 38 - "pytest"
Cohesion: 0.35
Nodes (9): lock_series(), script(), test_no_series_is_noop(), test_part1_rerun_may_change_its_cast(), test_part1_stores_and_part2_identical_passes(), test_part2_dropping_a_set_rejected(), test_part2_recolouring_a_character_rejected(), test_part2_redefining_a_set_rejected() (+1 more)

### Community 39 - "subprocess"
Cohesion: 0.18
Nodes (16): assemble(), _groups(), _music_ass(), _norm(), subtitles_ass(), _ts(), _works(), duration() (+8 more)

### Community 40 - "story.ts"
Cohesion: 0.05
Nodes (82): amp(), ANCHOR, boots(), BridgeState, Cam, camAt(), CAMS, COUNT (+74 more)

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "bot.py"
Cohesion: 0.14
Nodes (7): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge(), DexScreener

### Community 43 - "main"
Cohesion: 0.14
Nodes (14): DealFinder, find_stores(), geocode(), overpass_query(), parse_overpass(), Location, Store, State (+6 more)

### Community 44 - "studio/pipeline.py"
Cohesion: 0.09
Nodes (18): Blocky Cinematic Story Pipeline Implementation Plan, Global Constraints, Agent, project_dir(), Animator, build_plan(), _srt(), VideoEditor (+10 more)

### Community 45 - "src/cast.ts"
Cohesion: 0.17
Nodes (10): ell(), EXPR, P2, ring(), Spec, Expr, Extra, fxBlob() (+2 more)

### Community 46 - "test_film_blender.py"
Cohesion: 0.08
Nodes (44): blender_python(), run_shot(), _bpy(), cam_job(), char_job(), dark_fraction(), job(), mean() (+36 more)

### Community 47 - "skill/cast.ts"
Cohesion: 0.05
Nodes (79): BARE, blank, blob(), BODY, CamInfo, CARD, CHEER, column() (+71 more)

### Community 48 - "sets.js"
Cohesion: 0.31
Nodes (25): streetTree(), mat(), place(), banner(), boulder(), BUILD, bunting(), castle() (+17 more)

### Community 49 - "CharacterSpec"
Cohesion: 0.06
Nodes (49): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 1: Story bible models, Task 3: Character sheet, Task 4: Per-story cast + SFX + pacing prompt, Task 5: QA, Task 6: Ops (+41 more)

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "canvas.py"
Cohesion: 0.08
Nodes (24): _bts_collage(), char_preview(), hex_rgb(), rounded(), shade(), _accessory(), arm_angles(), _blob() (+16 more)

### Community 52 - "stick/render.py"
Cohesion: 0.15
Nodes (13): _camera(), _clip(), frame(), load(), produce(), sheet(), Shot, soundtrack() (+5 more)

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
Cohesion: 0.13
Nodes (3): ExecutionConfig, JupiterExecutor, test_buy_signs_and_sends()

### Community 65 - "draw.py"
Cohesion: 0.05
Nodes (96): font_path(), _animal(), make(), f(), at(), bar(), f(), _bear() (+88 more)

### Community 66 - "art.py"
Cohesion: 0.12
Nodes (22): _capsule(), _cel(), _char_sprite(), character(), _face(), _glow(), _grad(), _moon() (+14 more)

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 69 - "index.tsx"
Cohesion: 0.05
Nodes (44): three, three@^0.180.0, outfit(), Card(), Cut(), ease(), Inner(), InShot (+36 more)

### Community 70 - "partsflip/app.js"
Cohesion: 0.06
Nodes (43): backup(), blobToDataUrl(), dbp, delPhotos(), delUnused(), download(), expenses, expForm (+35 more)

### Community 71 - "produce_film"
Cohesion: 0.25
Nodes (12): produce_film(), _safe(), _thumb(), FakeRunner, script(), test_blocky_jobs_unchanged(), runner(), test_deadline_then_resume() (+4 more)

### Community 72 - "check_film"
Cohesion: 0.12
Nodes (20): Task 13: Film QA, detect(), ffprobe(), flicker_jumps(), loudness(), ModerationVerdict, open_ending(), check_film() (+12 more)

### Community 73 - "Position"
Cohesion: 0.15
Nodes (5): Bot, Executor, PaperExecutor, Fill, Position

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
Cohesion: 0.10
Nodes (21): Accounts, AnalyticsManager, NotConnected, PublishingManager, analytics(), analytics_manual(), creator_info(), disconnect() (+13 more)

### Community 78 - "math"
Cohesion: 0.07
Nodes (24): Task 7: Character rig and animation (Blender), face_toward(), place_characters(), _accessory(), animate(), build_character(), _face_material(), _face_plane() (+16 more)

### Community 79 - "rig.ts"
Cohesion: 0.08
Nodes (37): ease(), act(), away(), bend(), curve(), dir(), drawFace(), mouth() (+29 more)

### Community 80 - "paint.ts"
Cohesion: 0.09
Nodes (50): draw(), soft(), win(), flagTex(), roofMat(), beam(), beamHD(), bed() (+42 more)

### Community 81 - "bot.py"
Cohesion: 0.14
Nodes (7): Candidate, EntryConfig, PairSnapshot, entry_rejection(), ExitSignal, momentum_score(), test_good_pair_passes()

### Community 82 - "Orchestrator"
Cohesion: 0.09
Nodes (22): Context, ArtDirector, add_account(), identity(), Orchestrator, ctx(), fake_tiktok(), FakeTikTok (+14 more)

### Community 83 - "fantasy/package.json"
Cohesion: 0.29
Nodes (7): playwright-core, dependencies, playwright-core@^1.56.0, three@0.180.0, name, private, type

### Community 84 - "Production engine (2026-12-14)"
Cohesion: 0.50
Nodes (3): Production engine (2026-12-14), Production engine prompt, Render worker prompt

### Community 85 - "three"
Cohesion: 0.06
Nodes (28): postprocessing, react, react-dom, @react-three/fiber, @react-three/postprocessing, remotion, @remotion/bundler, @remotion/renderer (+20 more)

### Community 86 - "music.ts"
Cohesion: 0.16
Nodes (32): add(), add2(), beam(), box(), Built, cyl(), dream(), flat() (+24 more)

### Community 88 - "partsflip/logic.js"
Cohesion: 0.11
Nodes (34): openReceipt(), batchInfo(), batchOfItems(), CHANNELS, CONDITIONS, COUNTRIES, COURIERS, DEFAULT_SETTINGS (+26 more)

### Community 89 - "Http"
Cohesion: 0.13
Nodes (10): build(), export(), is_store_deal(), Http, feed_name(), Sources, run(), SourceStatus (+2 more)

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

### Community 97 - "film/pipeline.py"
Cohesion: 0.12
Nodes (15): _chrome(), run_cartoon(), _encode(), _kit_hash(), render_shots(), _jobs(), runner_for(), main() (+7 more)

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
Cohesion: 0.19
Nodes (10): end_card(), _paper(), paper_frame(), _sunburst(), _torn(), _wrap(), test_end_card_is_a_small_panel_on_a_clear_frame(), test_frame_labels_the_story_as_fiction() (+2 more)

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
Nodes (20): Task 11: Audio mix, film_mix(), _add(), _adsr(), envelope(), generate_music(), _hat(), _kick() (+12 more)

### Community 108 - "hero.js"
Cohesion: 0.11
Nodes (32): drawFace(), EXPR, EXPRESSIONS, eye(), faceTexture(), mouth(), ACTIONS, add() (+24 more)

### Community 109 - "test_units_and_api.py"
Cohesion: 0.11
Nodes (18): classify_niche(), ContentStrategist, hook_score(), hook_types(), novelty(), _terms(), TrendResearcher, gen_concepts() (+10 more)

### Community 110 - "blender/sets.py"
Cohesion: 0.24
Nodes (12): mountain(), pipes(), _ceiling_lights(), control_room(), corridor(), _ground(), lab(), _pal() (+4 more)

### Community 112 - "city.js"
Cohesion: 0.20
Nodes (22): buildThing(), bus(), car(), city(), CITY_SETS, dark(), flat(), glass() (+14 more)

### Community 113 - "3D story episodes (`studio fantasy`)"
Cohesion: 0.25
Nodes (7): 3D story episodes (`studio fantasy`), Adding to the world, Better pictures than this renderer, Hero Zero (season 1, six parts), How a part is built (the rules the code checks), Several videos at once, The workflow, from idea to post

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
Cohesion: 0.10
Nodes (26): cloud(), FX, MAKE, makeFx(), ringGeo, soft(), asphalt(), blotch() (+18 more)

### Community 120 - "test_fantasy.py"
Cohesion: 0.14
Nodes (6): kind_of(), run_batch(), test_batch_knows_each_kind_of_script(), test_every_script_is_valid_and_hooks_and_ends_open(), test_frame_check_reports_faults_except_the_contact_a_shot_allows(), test_status_reads_progress_from_files()

### Community 121 - "TikTokClient"
Cohesion: 0.11
Nodes (7): chunk_plan(), expires_from(), TikTokClient, TikTokError, total_chunks(), test_authorize_url_and_error_mapping(), test_chunk_plan_follows_tiktok_rules()

### Community 122 - "InputDelay.csproj"
Cohesion: 0.29
Nodes (6): net10.0, Microsoft.NET.Sdk, Avalonia.Fonts.Inter (11.3.24), Avalonia.Skia (11.3.24), Avalonia.Themes.Simple (11.3.24), Avalonia.Win32 (11.3.24)

### Community 123 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 124 - "InputDelay.Tests.csproj"
Cohesion: 0.33
Nodes (5): net10.0, Microsoft.NET.Sdk, Microsoft.NET.Test.Sdk (17.14.1), xunit (2.9.3), xunit.runner.visualstudio (3.1.4)

### Community 127 - "compositor.py"
Cohesion: 0.10
Nodes (11): encode_frames(), _init_worker(), _render_block(), draw_particles(), _rect(), _star(), build_layers(), Camera (+3 more)

### Community 128 - "PartsFlip GY"
Cohesion: 0.50
Nodes (3): PartsFlip GY, Run, Test

### Community 133 - "Review Focus"
Cohesion: 0.18
Nodes (11): Review Focus, Task 12: Assembly and subtitles, Task 15: Real benchmark and tuning, Task 16: Worker hand-off (owner approval needed), Task 1: Film script models, Task 2: Series cast store, Task 3: Shot timing, Task 5: Face textures (+3 more)

### Community 134 - "check.js"
Cohesion: 0.28
Nodes (5): AIR, ray, thin(), V(), WAYS

### Community 135 - "fetchJson"
Cohesion: 0.47
Nodes (6): fetchJson(), geocode(), loadDeals(), loadFeed(), reverseGeocode(), placeFromNominatim()

### Community 136 - "Song breakdowns: how a video is made"
Cohesion: 0.33
Nodes (5): Limits, Make one, Rules, Song breakdowns: how a video is made, Words for shots

### Community 137 - "test_bot.py"
Cohesion: 0.14
Nodes (11): Config, SafetyConfig, evaluate_report(), RugCheck, SafetyVerdict, make_bot(), Market, raw_pair() (+3 more)

### Community 138 - "Draft: Clip Factory render worker prompt for blocky 3D films"
Cohesion: 0.33
Nodes (5): Draft: Clip Factory render worker prompt for blocky 3D films, Known risks, Owner decision, 2026-12-14, Owner decisions needed before applying, Proposed prompt

### Community 139 - "film/models.py"
Cohesion: 0.39
Nodes (5): CameraSpec, CharInShot, FilmSet, Monster, Shot

### Community 141 - "film/audio.py"
Cohesion: 0.22
Nodes (10): film_cues(), Line, ShotTime, _shot(), test_cues_spread_over_shots_and_whoosh_on_set_change(), test_more_cues_than_shots_reuse_last_shot(), _films_dir(), make() (+2 more)

## Knowledge Gaps
- **19 isolated node(s):** `Scope`, `WriteScoped`, `Avalonia.Fonts.Inter (11.3.24)`, `Avalonia.Skia (11.3.24)`, `Avalonia.Themes.Simple (11.3.24)` (+14 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1005 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **30 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Task 1: Story bible models` connect `CharacterSpec` to `toon.ts`, `studio/pipeline.py`?**
  _High betweenness centrality (0.329) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `create_app()` (e.g. with `Context` and `Accounts`) actually correct?**
  _`create_app()` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Scope`, `WriteScoped`, `Avalonia.Fonts.Inter (11.3.24)` to the rest of the system?**
  _19 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `re` be split into smaller, more focused modules?**
  _Cohesion score 0.11954022988505747 - nodes in this community are weakly interconnected._
- **Why does `Prop` connect `toon.ts` to `CharacterSpec`?**
  _High betweenness centrality (0.329) - this node is a cross-community bridge._
- **Should `dealbot/web/app.js` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._
- **Why does `CharacterSpec` connect `studio/pipeline.py` to `create_app`, `cinematic.py`, `pytest`, `Renderer`, `test_film_blender.py`, `CharacterSpec`, `canvas.py`, `test_film_dsl.py`, `Blocky cinematic story pipeline — design`, `Orchestrator`, `test_units_and_api.py`, `test_film_faces.py`, `compositor.py`, `Review Focus`, `film/models.py`?**
  _High betweenness centrality (0.228) - this node is a cross-community bridge._