# Graph Report - tiktok_studio  (2026-12-26)

## Corpus Check
- 127 files · ~122,699 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: .example 1, (none) 1)

## Summary
- 1319 nodes · 3836 edges · 59 communities (47 shown, 12 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 216 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7de7a80e`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- TikTokClient
- songstory/render.py
- pytest
- test_film_blender.py
- math
- box
- cinematic.py
- tts.py
- hex_rgb
- create_app
- Renderer
- rig.py
- app.js
- FakeRunner
- Orchestrator
- time
- test_units_and_api.py
- CharacterSpec
- studio/pipeline.py
- subprocess
- conftest.py
- hex_rgb
- agents/qa.py
- DB
- check_film
- math
- CharacterSpec
- compositor.py
- AnalyticsManager
- test_film_driver.py
- test_units_and_api.py
- numpy
- blender/sets.py
- test_film_audio.py
- Context
- paper_frame
- .execute
- studio/models.py
- field_validator
- TikTok AI Studio
- font
- Progress
- read_wav
- install.sh script
- tiktok-studio
- Monetization workflow (TikTok, Facebook Reels, YouTube Shorts)
- render/sets.py
- camera.py
- TrendResearcher
- test_film_faces.py
- spring
- Agent

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 77 edges
2. `box()` - 57 edges
3. `solid()` - 51 edges
4. `Orchestrator` - 48 edges
5. `CharacterSpec` - 47 edges
6. `Renderer` - 45 edges
7. `Script` - 39 edges
8. `_root()` - 37 edges
9. `run_shot()` - 34 edges
10. `material()` - 33 edges

## Surprising Connections (you probably didn't know these)
- `Architecture` --references--> `RenderPlan`  [INFERRED]
  README.md → studio/render/compositor.py
- `Mindset shorts` --references--> `generate_music()`  [INFERRED]
  songs_mindset/README.md → studio/render/audio.py
- `Mindset shorts` --references--> `MindsetShort`  [INFERRED]
  songs_mindset/README.md → studio/mindset/models.py
- `test_not_connected_is_reported()` --uses--> `NotConnected`  [INFERRED]
  tests/test_publishing.py → studio/agents/publishing.py
- `test_produce_presets_and_named_voice()` --uses--> `TTS`  [INFERRED]
  tests/test_units_and_api.py → studio/integrations/tts.py

## Import Cycles
- None detected.

## Communities (59 total, 12 thin omitted)

### Community 0 - "TikTokClient"
Cohesion: 0.11
Nodes (6): chunk_plan(), TikTokClient, TikTokError, total_chunks(), test_authorize_url_and_error_mapping(), test_chunk_plan_follows_tiktok_rules()

### Community 1 - "songstory/render.py"
Cohesion: 0.05
Nodes (57): _capsule(), _cel(), _char_sprite(), character(), _face(), _glow(), _grad(), _moon() (+49 more)

### Community 2 - "pytest"
Cohesion: 0.11
Nodes (33): CameraSpec, CharInShot, FilmScript, FilmSet, Monster, Shot, lock_series(), plan_shots() (+25 more)

### Community 3 - "test_film_blender.py"
Cohesion: 0.07
Nodes (45): blender_python(), run_shot(), _works(), _bpy(), cam_job(), char_job(), dark_fraction(), job() (+37 more)

### Community 4 - "math"
Cohesion: 0.09
Nodes (13): face_toward(), main(), render(), add_shake(), add_effect(), _glow_sphere(), apply_lighting(), _light() (+5 more)

### Community 5 - "box"
Cohesion: 0.15
Nodes (41): material(), bed(), bench(), bush(), cabinet(), car(), clock(), cloud() (+33 more)

### Community 6 - "cinematic.py"
Cohesion: 0.09
Nodes (32): mouth_level(), _ambient(), blurred_set(), clock(), _clock_face(), _count_up(), _dashboard(), _fit() (+24 more)

### Community 7 - "tts.py"
Cohesion: 0.13
Nodes (8): VoiceActor, estimate_word_times(), kokoro_engine(), syllables(), TTS, TTSResult, FakeTTS, test_word_timing_estimation_is_monotonic()

### Community 8 - "hex_rgb"
Cohesion: 0.12
Nodes (6): Cam, clip_near(), self_check(), World, world_for(), test_every_environment_has_a_world()

### Community 9 - "create_app"
Cohesion: 0.05
Nodes (27): create_app(), add_account(), analytics_manual(), approve(), calendar(), costs(), edit_character(), edit_script() (+19 more)

### Community 10 - "Renderer"
Cohesion: 0.11
Nodes (8): clamp(), ease_out_back(), captions(), encode_frames(), _init_worker(), _render_block(), Renderer, base_sprite()

### Community 11 - "rig.py"
Cohesion: 0.10
Nodes (20): add_extras(), place_characters(), _accessory(), animate(), build_character(), _face_material(), _face_plane(), _hair() (+12 more)

### Community 12 - "app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 13 - "FakeRunner"
Cohesion: 0.19
Nodes (16): project_dir(), _jobs(), produce_film(), _safe(), _thumb(), _voice(), FakeRunner, script() (+8 more)

### Community 14 - "Orchestrator"
Cohesion: 0.10
Nodes (12): ContentStrategist, main(), produce_script(), Orchestrator, orch(), produced(), test_job_retry_backoff_and_stale_recovery(), test_learned_weights_change_scores() (+4 more)

### Community 15 - "time"
Cohesion: 0.18
Nodes (17): Accounts, PublishingManager, _slot_label(), creator_info(), disconnect(), tiktok_callback(), connect(), _ready_project() (+9 more)

### Community 16 - "test_units_and_api.py"
Cohesion: 0.19
Nodes (12): ArtDirector, cast_spec(), repair_bible(), Scriptwriter, bible_problems(), Script, SetSpec, test_bible_problems_name_each_gap() (+4 more)

### Community 17 - "CharacterSpec"
Cohesion: 0.20
Nodes (11): build_plan(), _srt(), VideoEditor, StoryDesigner, video(), CharacterSpec, RenderPlan, TimedScene (+3 more)

### Community 18 - "studio/pipeline.py"
Cohesion: 0.09
Nodes (5): NotConnected, integrations(), _has(), _has_espeak(), expires_from()

### Community 19 - "subprocess"
Cohesion: 0.26
Nodes (12): assemble(), _norm(), subtitles_ass(), _ts(), duration(), write_wav(), _clip(), _probe() (+4 more)

### Community 20 - "conftest.py"
Cohesion: 0.14
Nodes (3): SecretBox, fake_tiktok(), FakeTikTok

### Community 21 - "hex_rgb"
Cohesion: 0.30
Nodes (12): char_preview(), hex_rgb(), shade(), _accessory(), _blob(), _dot_face(), _face(), _hair() (+4 more)

### Community 22 - "agents/qa.py"
Cohesion: 0.21
Nodes (9): detect(), loudness(), ModerationVerdict, open_ending(), QualityAssurance, story_ending(), _terms(), QAReport (+1 more)

### Community 23 - "DB"
Cohesion: 0.11
Nodes (9): project_cost(), report(), DB, _decode(), _encode(), LLM, LLMError, make_llm() (+1 more)

### Community 24 - "check_film"
Cohesion: 0.19
Nodes (16): ffprobe(), check_film(), _contact_sheet(), _loud_peak(), narration_length_ok(), _vdetect(), _by_name(), good() (+8 more)

### Community 25 - "math"
Cohesion: 0.07
Nodes (36): Mindset shorts, What gets a channel paid (from "How I Monetized This YouTube Channel in 7 Days", mr miro), _angles(), draw_figure(), glow_figure(), skeleton(), Beat, MindsetShort (+28 more)

### Community 26 - "CharacterSpec"
Cohesion: 0.21
Nodes (10): flicker_jumps(), _bible_renderer(), test_every_set_kind_shot_and_transition_renders(), test_first_frame_is_not_faded_in(), test_flicker_detector(), test_horror_look_is_dark_desaturated_and_alive(), test_like_subscribe_popup_in_last_seconds_only(), test_missing_set_id_falls_back() (+2 more)

### Community 27 - "compositor.py"
Cohesion: 0.11
Nodes (10): mix(), draw_particles(), _rect(), _star(), build_layers(), Camera, _gradient(), view() (+2 more)

### Community 29 - "test_film_driver.py"
Cohesion: 0.19
Nodes (18): _encode(), _kit_hash(), render_shots(), shot_key(), FakeRunner, jobs(), run(), test_all_jobs_produce_clips() (+10 more)

### Community 30 - "test_units_and_api.py"
Cohesion: 0.31
Nodes (7): hook_score(), hook_types(), novelty(), _words_from_chars(), test_api_settings_auth_and_flow(), test_elevenlabs_alignment_to_words(), test_hook_heuristics()

### Community 31 - "numpy"
Cohesion: 0.21
Nodes (15): _add(), _adsr(), envelope(), generate_music(), _hat(), _kick(), _lowpass(), _midi() (+7 more)

### Community 32 - "blender/sets.py"
Cohesion: 0.22
Nodes (15): apartment(), bedroom(), build_set(), _ceiling_lights(), control_room(), corridor(), _ground(), lab() (+7 more)

### Community 33 - "test_film_audio.py"
Cohesion: 0.30
Nodes (8): film_cues(), film_mix(), Line, ShotTime, _shot(), test_cues_spread_over_shots_and_whoosh_on_set_change(), test_film_mix_hits_minus_14_lufs(), test_more_cues_than_shots_reuse_last_shot()

### Community 34 - "Context"
Cohesion: 0.18
Nodes (10): Context, _load_dotenv(), Settings, make_settings(), env(), test_opening_scene_is_never_a_static_card(), test_story_cast_replaces_recurring_hosts(), test_no_two_identical_wide_shots_in_a_row() (+2 more)

### Community 35 - "paper_frame"
Cohesion: 0.23
Nodes (6): _paper(), paper_frame(), _wrap(), test_frame_labels_the_story_as_fiction(), test_paper_frame_has_title_box_and_warm_paper(), test_part_pill_only_when_given()

### Community 37 - "studio/models.py"
Cohesion: 0.18
Nodes (12): match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short(), _title_for(), BrandKit (+4 more)

### Community 38 - "field_validator"
Cohesion: 0.27
Nodes (4): _known(), _or(), Scene, test_bible_models_tolerate_unknown_names()

### Community 39 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 40 - "font"
Cohesion: 0.13
Nodes (13): _bts_collage(), _draw_lines(), draw_text_block(), ease_in_out(), ease_out_cubic(), fit_text(), font(), font_path() (+5 more)

### Community 41 - "Progress"
Cohesion: 0.33
Nodes (5): Benchmarks (this container), Blocky film benchmark (2026-12-14), Cost levers in place, Next, Progress

### Community 42 - "read_wav"
Cohesion: 0.20
Nodes (8): align_words(), _model(), _norm(), read_wav(), test_falls_back_to_estimate_without_whisper(), test_poor_match_falls_back(), test_whisper_words_mapped_onto_script_words(), wav()

### Community 51 - "Monetization workflow (TikTok, Facebook Reels, YouTube Shorts)"
Cohesion: 0.29
Nodes (6): A's seven steps, and how this studio runs each one, Before applying (what the reviewer looks at), Channel playbook (TikTok, Facebook Reels, YouTube Shorts), Lanes, The daily loop (all three platforms), Thresholds (checked Dec 2026)

### Community 52 - "render/sets.py"
Cohesion: 0.24
Nodes (9): draw_prop(), draw_set(), dress_set(), glow(), grad(), mix(), palette(), rgb() (+1 more)

### Community 53 - "camera.py"
Cohesion: 0.17
Nodes (8): bounds(), face_y(), head_frame(), head_point(), hide_ceilings_below(), _key(), _move(), place_camera()

### Community 54 - "TrendResearcher"
Cohesion: 0.36
Nodes (3): classify_niche(), TrendResearcher, TrendItem

### Community 55 - "test_film_faces.py"
Cohesion: 0.23
Nodes (9): face_png(), face_set(), _rgb(), h(), test_deterministic(), test_expressions_and_mouth_differ(), test_face_set_keys(), test_glowing_eyes_are_bright() (+1 more)

### Community 57 - "spring"
Cohesion: 0.20
Nodes (10): spring(), arm_angles(), is_blinking(), draw_face(), figure(), _figure(), _figures(), _insert_closeup() (+2 more)

## Knowledge Gaps
- **1 isolated node(s):** `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 323 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **12 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CharacterSpec` connect `CharacterSpec` to `pytest`, `test_film_blender.py`, `Context`, `studio/models.py`, `field_validator`, `cinematic.py`, `font`, `create_app`, `Renderer`, `test_units_and_api.py`, `studio/pipeline.py`, `hex_rgb`, `test_film_faces.py`, `spring`, `CharacterSpec`, `compositor.py`, `test_units_and_api.py`?**
  _High betweenness centrality (0.061) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `tiktok-studio` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `TikTokClient` be split into smaller, more focused modules?**
  _Cohesion score 0.10695187165775401 - nodes in this community are weakly interconnected._
- **Why does `create_app()` connect `create_app` to `TikTokClient`, `Context`, `Orchestrator`, `time`, `test_units_and_api.py`, `CharacterSpec`, `studio/pipeline.py`, `hex_rgb`, `TrendResearcher`, `DB`, `AnalyticsManager`, `test_units_and_api.py`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Should `songstory/render.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05450372920252438 - nodes in this community are weakly interconnected._
- **Why does `World` connect `hex_rgb` to `compositor.py`?**
  _High betweenness centrality (0.029) - this node is a cross-community bridge._