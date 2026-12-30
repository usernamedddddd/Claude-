# Graph Report - Claude-  (2026-12-30)

## Corpus Check
- 264 files · ~294,916 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: (none) 6, .webmanifest 2, .toml 1)

## Summary
- 3334 nodes · 9118 edges · 133 communities (103 shown, 30 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 809 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b74dc907`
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
- numpy
- studio/web/app.js
- create_app
- random
- test_sources_geo.py
- TikTokClient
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
- pathlib
- compositor.py
- test_film_blender.py
- skill/cast.ts
- test_story_bible.py
- CharacterSpec
- TikTok AI Studio
- hex_rgb
- stick/render.py
- songstory/render.py
- Trend scan: 2026-12-26, about 10 AM US Central
- Progress
- install.sh script
- tiktok-studio
- agents/research.py
- draw.py
- blender/sets.py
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
- api.py
- steps
- test_film_audio.py
- renderOutgoing
- dsl.py
- MouseReports
- layout.py
- browser.e2e.mjs
- Setting
- renderSales
- shade.ts
- memebot/cli.py
- test_film_series.py
- Review Focus
- SettingTests
- environments.py
- plan_shots
- mock.luau
- gyd
- player.luau
- Daily run
- fetchJson
- Review Focus
- InkPass
- film/models.py
- InputDelay.csproj
- Draft: Clip Factory render worker prompt for blocky 3D films
- InputDelay.Tests.csproj
- App
- Strand
- draw_particles
- PartsFlip GY
- Input Delay
- partsflip/sw.js
- humans_at_night.md

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 79 edges
2. `box()` - 59 edges
3. `CharacterSpec` - 56 edges
4. `solid()` - 51 edges
5. `Orchestrator` - 50 edges
6. `Script` - 45 edges
7. `Renderer` - 43 edges
8. `ctex()` - 42 edges
9. `FilmScript` - 42 edges
10. `num()` - 40 edges

## Surprising Connections (you probably didn't know these)
- `Task 1: Story bible models` --references--> `Prop`  [INFERRED]
  docs/superpowers/plans/2026-12-03-story-bible.md → tiktok_studio/cartoon/src/skill/toon.ts
- `Task 8: Camera, lighting and effects (Blender)` --references--> `face_y()`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/blender/camera.py
- `Task 6: Blender environment and shot runner` --references--> `run_shot()`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/blender_env.py
- `Task 3: Shot timing` --references--> `Line`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/models.py
- `Task 16: Worker hand-off (owner approval needed)` --references--> `FilmScript`  [INFERRED]
  docs/superpowers/plans/2026-12-14-blocky-cinematic-pipeline.md → tiktok_studio/studio/film/models.py

## Import Cycles
- None detected.

## Communities (133 total, 30 thin omitted)

### Community 0 - "test_strategy.py"
Cohesion: 0.17
Nodes (19): EntryConfig, ExitConfig, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap(), snap() (+11 more)

### Community 1 - "re"
Cohesion: 0.13
Nodes (15): clean_text(), feed_name(), _id(), _parse_date(), parse_feed(), _repair_xml(), _scan_feed(), _tag() (+7 more)

### Community 2 - "Position"
Cohesion: 0.21
Nodes (11): cmd_status(), RiskConfig, ClosedTrade, Position, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss() (+3 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.14
Nodes (20): Config, load_config(), _load_file(), _matches_any(), rank_deals(), score_deal(), deal(), test_category_filter() (+12 more)

### Community 4 - "dealbot/web/app.js"
Cohesion: 0.12
Nodes (31): ago(), CAT, catFilter, directionsUrl(), esc(), init(), isApple, loadStores() (+23 more)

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
Cohesion: 0.17
Nodes (43): material(), bed(), bench(), bush(), cabinet(), car(), clock(), cloud() (+35 more)

### Community 21 - "tts.py"
Cohesion: 0.09
Nodes (20): Task 14: `studio film` command (end to end), Task 4: Word alignment, align_words(), _model(), _norm(), estimate_word_times(), kokoro_engine(), syllables() (+12 more)

### Community 22 - "Orchestrator"
Cohesion: 0.10
Nodes (17): Context, main(), Orchestrator, ctx(), fake_tiktok(), FakeTikTok, make_settings(), orch() (+9 more)

### Community 23 - "numpy"
Cohesion: 0.14
Nodes (21): Task 11: Audio mix, _srt(), loudness(), film_mix(), _add(), _adsr(), envelope(), generate_music() (+13 more)

### Community 24 - "studio/web/app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 25 - "create_app"
Cohesion: 0.06
Nodes (21): AnalyticsManager, create_app(), analytics(), analytics_manual(), approve(), calendar(), edit_character(), edit_script() (+13 more)

### Community 26 - "random"
Cohesion: 0.07
Nodes (23): add_extras(), main(), render(), add_shake(), bounds(), face_y(), head_frame(), head_point() (+15 more)

### Community 27 - "test_sources_geo.py"
Cohesion: 0.34
Nodes (9): find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), Location, test_geocode_zip(), test_haversine() (+1 more)

### Community 28 - "TikTokClient"
Cohesion: 0.14
Nodes (5): chunk_plan(), TikTokClient, total_chunks(), test_authorize_url_and_error_mapping(), test_chunk_plan_follows_tiktok_rules()

### Community 29 - "Deal"
Cohesion: 0.13
Nodes (20): Chain, chain_for_osm(), detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Deal (+12 more)

### Community 30 - "cinematic.py"
Cohesion: 0.10
Nodes (33): _ambient(), blurred_set(), _camera(), clock(), _clock_face(), _count_up(), _dashboard(), figure() (+25 more)

### Community 31 - "render/sets.py"
Cohesion: 0.14
Nodes (15): Task 2: Sets, props, shots, lighting, transitions, captions, captions(), _glow(), _grad(), _set_base(), draw_prop(), draw_set(), dress_set() (+7 more)

### Community 32 - "toon.ts"
Cohesion: 0.05
Nodes (81): ell(), EXPR, extras(), P2, ring(), draw(), soft(), P (+73 more)

### Community 33 - "world3d.py"
Cohesion: 0.16
Nodes (9): mix(), base_sprite(), Cam, camera_path(), clip_near(), fog(), self_check(), world_for() (+1 more)

### Community 34 - "build.ts"
Cohesion: 0.06
Nodes (84): box(), buildSet(), car(), col(), cyl(), DAY, floorQ(), glow() (+76 more)

### Community 35 - "DB"
Cohesion: 0.13
Nodes (6): DB, _encode(), LLM, LLMError, make_llm(), db()

### Community 36 - "Renderer"
Cohesion: 0.16
Nodes (4): ease_out_back(), font(), spring(), Renderer

### Community 37 - "test_film_driver.py"
Cohesion: 0.20
Nodes (17): _encode(), _kit_hash(), render_shots(), shot_key(), FakeRunner, jobs(), run(), test_all_jobs_produce_clips() (+9 more)

### Community 38 - "pytest"
Cohesion: 0.26
Nodes (11): FilmScript, deep(), test_old_characterspec_still_valid(), test_parts_bounds(), test_shot_count_bounds(), test_style_defaults_to_blocky_and_accepts_toon(), test_unknown_character_rejected(), test_unknown_look_at_and_subject_rejected() (+3 more)

### Community 39 - "subprocess"
Cohesion: 0.14
Nodes (19): assemble(), _groups(), _music_ass(), _norm(), subtitles_ass(), _ts(), duration(), _clip() (+11 more)

### Community 40 - "story.ts"
Cohesion: 0.05
Nodes (88): amp(), ANCHOR, boots(), BridgeState, bridgeState(), Cam, camAt(), CAMS (+80 more)

### Community 41 - "test"
Cohesion: 0.11
Nodes (17): run, jobs, test, name, on, pull_request, push, paths (+9 more)

### Community 42 - "bot.py"
Cohesion: 0.14
Nodes (11): Config, SafetyConfig, evaluate_report(), RugCheck, SafetyVerdict, make_bot(), Market, raw_pair() (+3 more)

### Community 43 - "DealFinder"
Cohesion: 0.24
Nodes (4): DealFinder, Store, State, test_finder_end_to_end()

### Community 44 - "pathlib"
Cohesion: 0.09
Nodes (15): Agent, project_dir(), Animator, build_plan(), VideoEditor, VoiceActor, _bts_collage(), _slot_label() (+7 more)

### Community 45 - "compositor.py"
Cohesion: 0.12
Nodes (12): clamp(), _draw_lines(), draw_text_block(), ease_out_cubic(), fit_text(), rounded(), wrap(), _figures() (+4 more)

### Community 46 - "test_film_blender.py"
Cohesion: 0.06
Nodes (55): Task 10: Render driver with resume, blender_python(), run_shot(), _works(), face_png(), face_set(), _rgb(), _bpy() (+47 more)

### Community 47 - "skill/cast.ts"
Cohesion: 0.05
Nodes (77): BARE, blank, blob(), BODY, CamInfo, CARD, CHEER, column() (+69 more)

### Community 48 - "test_story_bible.py"
Cohesion: 0.12
Nodes (19): bible_problems(), detect(), flicker_jumps(), ModerationVerdict, open_ending(), QualityAssurance, story_ending(), QAReport (+11 more)

### Community 49 - "CharacterSpec"
Cohesion: 0.08
Nodes (39): Task 1: Story bible models, Task 4: Per-story cast + SFX + pacing prompt, Blocky Cinematic Story Pipeline Implementation Plan, Global Constraints, Builder's calls (settled after the builder check; owner may correct), Pipeline stages (each writes a checkpoint file; each can be re-run alone), ArtDirector, cast_spec() (+31 more)

### Community 50 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 51 - "hex_rgb"
Cohesion: 0.22
Nodes (16): char_preview(), hex_rgb(), shade(), _accessory(), arm_angles(), _blob(), _dot_face(), _face() (+8 more)

### Community 52 - "stick/render.py"
Cohesion: 0.10
Nodes (15): _load_dotenv(), Settings, _camera(), _clip(), frame(), load(), produce(), sheet() (+7 more)

### Community 53 - "songstory/render.py"
Cohesion: 0.05
Nodes (59): ease_in_out(), _capsule(), _cel(), _char_sprite(), character(), _face(), _glow(), _grad() (+51 more)

### Community 55 - "Progress"
Cohesion: 0.33
Nodes (5): Benchmarks (this container), Blocky film benchmark (2026-12-14), Cost levers in place, Next, Progress

### Community 63 - "agents/research.py"
Cohesion: 0.14
Nodes (14): classify_niche(), ContentStrategist, hook_score(), hook_types(), novelty(), _terms(), TrendResearcher, gen_concepts() (+6 more)

### Community 65 - "draw.py"
Cohesion: 0.05
Nodes (96): font_path(), _animal(), make(), f(), at(), bar(), f(), _bear() (+88 more)

### Community 66 - "blender/sets.py"
Cohesion: 0.24
Nodes (12): mountain(), pipes(), _ceiling_lights(), control_room(), corridor(), _ground(), lab(), _pal() (+4 more)

### Community 67 - "Story bible + cinematic direction (design, approved 2026-12-03)"
Cohesion: 0.22
Nodes (8): Approaches, Constraints, Design, Intent, Left to the builder, Non-goals, Ops changes, Story bible + cinematic direction (design, approved 2026-12-03)

### Community 69 - "index.tsx"
Cohesion: 0.05
Nodes (45): outfit(), Card(), Cut(), ease(), Inner(), InShot, Job, LID (+37 more)

### Community 70 - "partsflip/app.js"
Cohesion: 0.06
Nodes (43): backup(), blobToDataUrl(), dbp, delPhotos(), delUnused(), download(), expenses, expForm (+35 more)

### Community 71 - "produce_film"
Cohesion: 0.32
Nodes (10): produce_film(), FakeRunner, script(), test_blocky_jobs_unchanged(), runner(), test_deadline_then_resume(), test_full_film_passes_qa(), test_short_narration_fails_before_render() (+2 more)

### Community 72 - "check_film"
Cohesion: 0.19
Nodes (16): ffprobe(), check_film(), _contact_sheet(), _loud_peak(), narration_length_ok(), _vdetect(), _by_name(), good() (+8 more)

### Community 73 - "PairSnapshot"
Cohesion: 0.17
Nodes (7): ExecutionConfig, Executor, JupiterExecutor, PaperExecutor, Fill, PairSnapshot, test_buy_signs_and_sends()

### Community 74 - "Blocky cinematic story pipeline — design"
Cohesion: 0.12
Nodes (16): Anti-goals (failure even if it technically works), Approaches, Blocky cinematic story pipeline — design, Camera and lighting, Characters, Constraints, Decided by the owner, Design (+8 more)

### Community 75 - "mindset/render.py"
Cohesion: 0.06
Nodes (45): Mindset shorts, What gets a channel paid (from "How I Monetized This YouTube Channel in 7 Days", mr miro), _angles(), draw_figure(), glow_figure(), skeleton(), Beat, MindsetShort (+37 more)

### Community 76 - "Catalog.Toggles"
Cohesion: 0.08
Nodes (5): Catalog, ISystem, IsWindows11, FakeSystem, IsWindows11

### Community 77 - "time"
Cohesion: 0.10
Nodes (21): Accounts, NotConnected, PublishingManager, creator_info(), disconnect(), tiktok_callback(), tiktok_connect(), expires_from() (+13 more)

### Community 78 - "math"
Cohesion: 0.07
Nodes (24): Task 7: Character rig and animation (Blender), face_toward(), place_characters(), _accessory(), animate(), build_character(), _face_material(), _face_plane() (+16 more)

### Community 79 - "rig.ts"
Cohesion: 0.08
Nodes (37): Spec, act(), away(), bend(), curve(), dir(), drawFace(), mouth() (+29 more)

### Community 80 - "paint.ts"
Cohesion: 0.11
Nodes (45): beam(), beamHD(), bed(), blotch(), brick(), brickCol(), cache, chainHD() (+37 more)

### Community 81 - "Bot"
Cohesion: 0.17
Nodes (3): Bot, Candidate, DexScreener

### Community 82 - "memebot — Solana memecoin scanner & trading bot"
Cohesion: 0.29
Nodes (6): Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start

### Community 83 - "json"
Cohesion: 0.09
Nodes (21): _chrome(), run_cartoon(), _jobs(), _safe(), _thumb(), _voice(), cutter(), find_picture() (+13 more)

### Community 84 - "Production engine (2026-12-14)"
Cohesion: 0.50
Nodes (3): Production engine (2026-12-14), Production engine prompt, Render worker prompt

### Community 85 - "three"
Cohesion: 0.06
Nodes (33): postprocessing, react, react-dom, @react-three/fiber, @react-three/postprocessing, remotion, @remotion/bundler, @remotion/renderer (+25 more)

### Community 86 - "music.ts"
Cohesion: 0.13
Nodes (38): add(), add2(), beam(), box(), Built, cyl(), dream(), ease() (+30 more)

### Community 88 - "partsflip/logic.js"
Cohesion: 0.11
Nodes (34): openReceipt(), batchInfo(), batchOfItems(), CHANNELS, CONDITIONS, COUNTRIES, COURIERS, DEFAULT_SETTINGS (+26 more)

### Community 89 - "Http"
Cohesion: 0.13
Nodes (11): build(), export(), is_store_deal(), Http, parse_reddit(), Sources, run(), SourceStatus (+3 more)

### Community 91 - "Channel playbook (TikTok, Facebook Reels, YouTube Shorts)"
Cohesion: 0.25
Nodes (7): A's seven steps, and how this studio runs each one, Before applying (what the reviewer looks at), Channel playbook (TikTok, Facebook Reels, YouTube Shorts), Lanes, The daily loop (all three platforms), Thresholds (checked Dec 2026), Trend-driven rules (owner's workflow file, Dec 26 2026; these win over anything above)

### Community 92 - "MainWindow.axaml.cs"
Cohesion: 0.11
Nodes (3): InputDelay, BackupJson, WindowsTests

### Community 94 - "web/logic.js"
Cohesion: 0.14
Nodes (24): categorize(), CATEGORY_RES, chainForOsm(), cleanText(), decodePrice(), DEFAULTS, detectChains(), enrich() (+16 more)

### Community 95 - "num"
Cohesion: 0.24
Nodes (27): render(), backupDue(), buyers(), byChannel(), floorPrice(), keptQty(), landedCost(), leftOf() (+19 more)

### Community 96 - "WindowsSystem"
Cohesion: 0.16
Nodes (3): WindowsSystem, FilterKeys, IsWindows11

### Community 97 - "api.py"
Cohesion: 0.12
Nodes (9): costs(), integrations(), overview(), _has(), _has_espeak(), project_cost(), report(), _decode() (+1 more)

### Community 98 - "steps"
Cohesion: 0.08
Nodes (23): run, jobs, windows, name, on, pull_request, workflow_dispatch, permissions (+15 more)

### Community 99 - "test_film_audio.py"
Cohesion: 0.18
Nodes (14): film_cues(), Line, runner_for(), main(), ShotTime, _shot(), test_cues_spread_over_shots_and_whoosh_on_set_change(), test_more_cues_than_shots_reuse_last_shot() (+6 more)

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
Cohesion: 0.19
Nodes (10): end_card(), _paper(), paper_frame(), _sunburst(), _torn(), _wrap(), test_end_card_is_a_small_panel_on_a_clear_frame(), test_frame_labels_the_story_as_fiction() (+2 more)

### Community 104 - "browser.e2e.mjs"
Cohesion: 0.12
Nodes (5): { chromium }, root, types, base, jobs

### Community 105 - "Setting"
Cohesion: 0.25
Nodes (4): Setting, Scope, WriteScoped, Tweaker

### Community 106 - "renderSales"
Cohesion: 0.14
Nodes (16): day(), feeOf(), fillSettings(), load(), openSale(), renderSales(), save(), setDutyPlaceholders() (+8 more)

### Community 107 - "shade.ts"
Cohesion: 0.15
Nodes (12): blobMaterial(), CARD_K, cardShade(), GRAD_K, GRAD_KB, TINT_K, CHAR, LFB (+4 more)

### Community 108 - "memebot/cli.py"
Cohesion: 0.22
Nodes (6): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge()

### Community 109 - "test_film_series.py"
Cohesion: 0.35
Nodes (9): lock_series(), script(), test_no_series_is_noop(), test_part1_rerun_may_change_its_cast(), test_part1_stores_and_part2_identical_passes(), test_part2_dropping_a_set_rejected(), test_part2_recolouring_a_character_rejected(), test_part2_redefining_a_set_rejected() (+1 more)

### Community 110 - "Review Focus"
Cohesion: 0.17
Nodes (12): Review Focus, Task 12: Assembly and subtitles, Task 13: Film QA, Task 15: Real benchmark and tuning, Task 16: Worker hand-off (owner approval needed), Task 1: Film script models, Task 2: Series cast store, Task 3: Shot timing (+4 more)

### Community 112 - "environments.py"
Cohesion: 0.21
Nodes (4): build_layers(), Camera, _gradient(), view()

### Community 113 - "plan_shots"
Cohesion: 0.40
Nodes (8): plan_shots(), line(), test_clamp_min_drops_trailing_shots(), test_frames_snap_to_15fps(), test_gaps_between_lines_go_to_previous_shot(), test_overrun_rejected(), test_shots_tile_the_line_exactly(), test_total_pins_first_cut_to_zero_and_last_to_audio_end()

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

### Community 118 - "fetchJson"
Cohesion: 0.32
Nodes (8): fetchJson(), geocode(), loadDeals(), loadFeed(), reverseGeocode(), setPlace(), useGps(), placeFromNominatim()

### Community 119 - "Review Focus"
Cohesion: 0.25
Nodes (7): Global Constraints, Review Focus, Story Bible + Cinematic Direction Implementation Plan, Task 3: Character sheet, Task 5: QA, Task 6: Ops, test_character_sheet_has_a_row_per_character()

### Community 121 - "film/models.py"
Cohesion: 0.39
Nodes (5): CameraSpec, CharInShot, FilmSet, Monster, Shot

### Community 122 - "InputDelay.csproj"
Cohesion: 0.29
Nodes (6): net10.0, Microsoft.NET.Sdk, Avalonia.Fonts.Inter (11.3.24), Avalonia.Skia (11.3.24), Avalonia.Themes.Simple (11.3.24), Avalonia.Win32 (11.3.24)

### Community 123 - "Draft: Clip Factory render worker prompt for blocky 3D films"
Cohesion: 0.33
Nodes (5): Draft: Clip Factory render worker prompt for blocky 3D films, Known risks, Owner decision, 2026-12-14, Owner decisions needed before applying, Proposed prompt

### Community 124 - "InputDelay.Tests.csproj"
Cohesion: 0.33
Nodes (5): net10.0, Microsoft.NET.Sdk, Microsoft.NET.Test.Sdk (17.14.1), xunit (2.9.3), xunit.runner.visualstudio (3.1.4)

### Community 127 - "draw_particles"
Cohesion: 0.60
Nodes (3): draw_particles(), _rect(), _star()

### Community 128 - "PartsFlip GY"
Cohesion: 0.50
Nodes (3): PartsFlip GY, Run, Test

## Knowledge Gaps
- **19 isolated node(s):** `dealbot`, `net10.0`, `Avalonia.Win32 (11.3.24)`, `Avalonia.Skia (11.3.24)`, `Avalonia.Themes.Simple (11.3.24)` (+14 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 925 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **30 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Task 1: Story bible models` connect `CharacterSpec` to `toon.ts`, `Review Focus`?**
  _High betweenness centrality (0.329) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `create_app()` (e.g. with `Context` and `Accounts`) actually correct?**
  _`create_app()` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `net10.0`, `Avalonia.Win32 (11.3.24)` to the rest of the system?**
  _19 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `re` be split into smaller, more focused modules?**
  _Cohesion score 0.13105413105413105 - nodes in this community are weakly interconnected._
- **Why does `Prop` connect `toon.ts` to `CharacterSpec`?**
  _High betweenness centrality (0.329) - this node is a cross-community bridge._
- **Should `test_finder_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14408602150537633 - nodes in this community are weakly interconnected._
- **Why does `CharacterSpec` connect `CharacterSpec` to `Orchestrator`, `create_app`, `cinematic.py`, `Renderer`, `pytest`, `pathlib`, `compositor.py`, `test_film_blender.py`, `test_story_bible.py`, `hex_rgb`, `Blocky cinematic story pipeline — design`, `api.py`, `Review Focus`, `Review Focus`, `film/models.py`?**
  _High betweenness centrality (0.222) - this node is a cross-community bridge._