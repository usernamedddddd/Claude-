# Graph Report - tiktok_studio  (2026-12-26)

## Corpus Check
- 125 files · ~120,519 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: .example 1, (none) 1)

## Summary
- 1301 nodes · 3817 edges · 57 communities (46 shown, 11 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 225 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3e3a57b9`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- TikTokClient
- art.py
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
- Orchestrator
- compositor.py
- Script
- CharacterSpec
- studio/pipeline.py
- Accounts
- test_units_and_api.py
- studio/models.py
- numpy
- DB
- check_film
- math
- pathlib
- canvas.py
- test_story_bible.py
- test_film_driver.py
- songstory/render.py
- subprocess
- blender/sets.py
- integrations
- AnalyticsManager
- pil
- test_songstory.py
- time
- subprocess
- TikTok AI Studio
- TrendResearcher
- Progress
- ._frame
- install.sh script
- tiktok-studio
- ease_out_cubic
- render/sets.py
- draw_frame
- SecretBox
- songstory/models.py

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 77 edges
2. `box()` - 57 edges
3. `solid()` - 51 edges
4. `CharacterSpec` - 49 edges
5. `Orchestrator` - 48 edges
6. `Renderer` - 47 edges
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
- `test_every_script_in_the_repo_is_valid()` --uses--> `MindsetShort`  [INFERRED]
  tests/test_mindset.py → studio/mindset/models.py
- `test_old_characterspec_still_valid()` --calls--> `CharacterSpec`  [EXTRACTED]
  tests/test_film_models.py → studio/models.py

## Import Cycles
- None detected.

## Communities (57 total, 11 thin omitted)

### Community 0 - "TikTokClient"
Cohesion: 0.11
Nodes (6): chunk_plan(), TikTokClient, TikTokError, total_chunks(), test_authorize_url_and_error_mapping(), test_chunk_plan_follows_tiktok_rules()

### Community 1 - "art.py"
Cohesion: 0.14
Nodes (19): _capsule(), _cel(), _char_sprite(), character(), _face(), _glow(), _grad(), _moon() (+11 more)

### Community 2 - "pytest"
Cohesion: 0.07
Nodes (54): film_cues(), CameraSpec, CharInShot, FilmScript, FilmSet, Line, Monster, Shot (+46 more)

### Community 3 - "test_film_blender.py"
Cohesion: 0.07
Nodes (45): blender_python(), run_shot(), _works(), _bpy(), cam_job(), char_job(), dark_fraction(), job() (+37 more)

### Community 4 - "math"
Cohesion: 0.07
Nodes (21): face_toward(), main(), render(), add_shake(), bounds(), face_y(), head_frame(), head_point() (+13 more)

### Community 5 - "box"
Cohesion: 0.13
Nodes (42): material(), bed(), bench(), bush(), cabinet(), car(), clock(), cloud() (+34 more)

### Community 6 - "cinematic.py"
Cohesion: 0.11
Nodes (30): _ambient(), blurred_set(), _camera(), clock(), _clock_face(), _dashboard(), _fit(), frame() (+22 more)

### Community 7 - "tts.py"
Cohesion: 0.12
Nodes (9): estimate_word_times(), kokoro_engine(), syllables(), TTS, TTSResult, _words_from_chars(), FakeTTS, test_elevenlabs_alignment_to_words() (+1 more)

### Community 8 - "hex_rgb"
Cohesion: 0.07
Nodes (26): char_preview(), hex_rgb(), mix(), shade(), _accessory(), arm_angles(), _blob(), _dot_face() (+18 more)

### Community 9 - "create_app"
Cohesion: 0.06
Nodes (20): create_app(), approve(), calendar(), costs(), edit_character(), edit_script(), get_settings(), media_url() (+12 more)

### Community 10 - "Renderer"
Cohesion: 0.26
Nodes (3): ease_out_back(), font(), Renderer

### Community 11 - "rig.py"
Cohesion: 0.10
Nodes (20): add_extras(), place_characters(), _accessory(), animate(), build_character(), _face_material(), _face_plane(), _hair() (+12 more)

### Community 12 - "app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 14 - "Orchestrator"
Cohesion: 0.08
Nodes (20): Context, main(), _load_dotenv(), Settings, Orchestrator, fake_tiktok(), FakeTikTok, make_settings() (+12 more)

### Community 15 - "compositor.py"
Cohesion: 0.13
Nodes (7): encode_frames(), _init_worker(), _render_block(), draw_particles(), _rect(), _star(), Camera

### Community 16 - "Script"
Cohesion: 0.14
Nodes (16): ArtDirector, cast_spec(), repair_bible(), Scriptwriter, match_topic(), niche_bank(), offline_concepts(), offline_script() (+8 more)

### Community 17 - "CharacterSpec"
Cohesion: 0.10
Nodes (15): Agent, project_dir(), Animator, build_plan(), _srt(), VideoEditor, VoiceActor, _bts_collage() (+7 more)

### Community 18 - "studio/pipeline.py"
Cohesion: 0.08
Nodes (10): NotConnected, ffprobe(), ModerationVerdict, QualityAssurance, ContentStrategist, expires_from(), test_full_offline_production(), test_learned_weights_change_scores() (+2 more)

### Community 19 - "Accounts"
Cohesion: 0.38
Nodes (4): Accounts, disconnect(), tiktok_callback(), test_not_connected_is_reported()

### Community 20 - "test_units_and_api.py"
Cohesion: 0.29
Nodes (7): hook_score(), hook_types(), novelty(), _terms(), test_api_settings_auth_and_flow(), test_character_sprites_render_and_cache(), test_hook_heuristics()

### Community 21 - "studio/models.py"
Cohesion: 0.17
Nodes (12): Concept, ConceptBatch, _known(), _or(), QAReport, Scene, SceneTiming, SetSpec (+4 more)

### Community 22 - "numpy"
Cohesion: 0.18
Nodes (18): loudness(), _add(), _adsr(), envelope(), generate_music(), _hat(), _kick(), _lowpass() (+10 more)

### Community 23 - "DB"
Cohesion: 0.09
Nodes (9): project_cost(), report(), DB, _decode(), _encode(), LLM, LLMError, make_llm() (+1 more)

### Community 24 - "check_film"
Cohesion: 0.29
Nodes (11): check_film(), narration_length_ok(), _by_name(), good(), test_black_second_fails(), test_failed_or_pending_shots_fail(), test_good_video_passes(), test_narration_length_bounds() (+3 more)

### Community 25 - "math"
Cohesion: 0.10
Nodes (27): Mindset shorts, _angles(), draw_figure(), glow_figure(), skeleton(), Beat, MindsetShort, backdrop() (+19 more)

### Community 26 - "pathlib"
Cohesion: 0.21
Nodes (8): align_words(), _model(), _norm(), read_wav(), test_falls_back_to_estimate_without_whisper(), test_poor_match_falls_back(), test_whisper_words_mapped_onto_script_words(), wav()

### Community 27 - "canvas.py"
Cohesion: 0.21
Nodes (6): _draw_lines(), draw_text_block(), fit_text(), font_path(), rounded(), wrap()

### Community 28 - "test_story_bible.py"
Cohesion: 0.14
Nodes (14): bible_problems(), flicker_jumps(), open_ending(), story_ending(), _bible_renderer(), test_every_set_kind_shot_and_transition_renders(), test_first_frame_is_not_faded_in(), test_flicker_detector() (+6 more)

### Community 29 - "test_film_driver.py"
Cohesion: 0.11
Nodes (27): _encode(), _kit_hash(), render_shots(), shot_key(), face_png(), face_set(), _rgb(), FakeRunner (+19 more)

### Community 30 - "songstory/render.py"
Cohesion: 0.16
Nodes (14): ease_in_out(), chunk_at(), SongStory, camera(), kick_at(), beat_backdrop(), _encode(), _mux() (+6 more)

### Community 31 - "subprocess"
Cohesion: 0.24
Nodes (11): assemble(), _norm(), subtitles_ass(), _ts(), duration(), _clip(), _probe(), test_ass_has_one_event_per_word() (+3 more)

### Community 32 - "blender/sets.py"
Cohesion: 0.26
Nodes (14): apartment(), bedroom(), _ceiling_lights(), control_room(), corridor(), _ground(), lab(), _pal() (+6 more)

### Community 33 - "integrations"
Cohesion: 1.00
Nodes (3): integrations(), _has(), _has_espeak()

### Community 34 - "AnalyticsManager"
Cohesion: 0.18
Nodes (10): AnalyticsManager, add_account(), analytics(), analytics_manual(), creator_info(), gen_concepts(), identity(), refresh_trends() (+2 more)

### Community 35 - "pil"
Cohesion: 0.22
Nodes (6): _paper(), paper_frame(), _wrap(), test_frame_labels_the_story_as_fiction(), test_paper_frame_has_title_box_and_warm_paper(), test_part_pill_only_when_given()

### Community 36 - "test_songstory.py"
Cohesion: 0.16
Nodes (17): active_word(), chunks(), arm_angles(), mouth_level(), qa_checks(), _story(), test_active_word_follows_speech(), test_arms_ease_from_previous_pose() (+9 more)

### Community 37 - "time"
Cohesion: 0.40
Nodes (11): PublishingManager, connect(), _ready_project(), test_approve_without_tiktok_connection(), test_direct_post_end_to_end(), test_duplicate_upload_prevented(), test_inbox_upload_is_not_reported_as_published(), test_privacy_must_be_allowed_and_is_not_retried() (+3 more)

### Community 38 - "subprocess"
Cohesion: 0.25
Nodes (7): detect(), film_mix(), _contact_sheet(), _loud_peak(), _vdetect(), _probe(), produce_mindset()

### Community 39 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 40 - "TrendResearcher"
Cohesion: 0.36
Nodes (3): classify_niche(), TrendResearcher, TrendItem

### Community 41 - "Progress"
Cohesion: 0.33
Nodes (5): Benchmarks (this container), Blocky film benchmark (2026-12-14), Cost levers in place, Next, Progress

### Community 42 - "._frame"
Cohesion: 0.17
Nodes (5): video(), captions(), self_check(), TimedScene, test_cinematic_style_renders_every_shot()

### Community 51 - "ease_out_cubic"
Cohesion: 0.17
Nodes (13): clamp(), ease_out_cubic(), spring(), is_blinking(), _count_up(), draw_face(), figure(), _figure() (+5 more)

### Community 52 - "render/sets.py"
Cohesion: 0.24
Nodes (9): draw_prop(), draw_set(), dress_set(), glow(), grad(), mix(), palette(), rgb() (+1 more)

### Community 53 - "draw_frame"
Cohesion: 0.31
Nodes (6): _caption(), _crop(), draw_frame(), _header(), _speaker(), test_lit_word_keeps_its_spaces()

### Community 55 - "songstory/models.py"
Cohesion: 0.38
Nodes (3): Actor, Beat, Char

## Knowledge Gaps
- **1 isolated node(s):** `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 313 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CharacterSpec` connect `CharacterSpec` to `pytest`, `test_film_blender.py`, `cinematic.py`, `hex_rgb`, `create_app`, `Renderer`, `._frame`, `Orchestrator`, `compositor.py`, `Script`, `studio/pipeline.py`, `ease_out_cubic`, `test_units_and_api.py`, `studio/models.py`, `test_story_bible.py`, `test_film_driver.py`?**
  _High betweenness centrality (0.059) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `tiktok-studio` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `TikTokClient` be split into smaller, more focused modules?**
  _Cohesion score 0.11397849462365592 - nodes in this community are weakly interconnected._
- **Why does `create_app()` connect `create_app` to `TikTokClient`, `integrations`, `AnalyticsManager`, `TrendResearcher`, `hex_rgb`, `Orchestrator`, `Script`, `CharacterSpec`, `studio/pipeline.py`, `Accounts`, `test_units_and_api.py`, `DB`?**
  _High betweenness centrality (0.052) - this node is a cross-community bridge._
- **Should `art.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14245014245014245 - nodes in this community are weakly interconnected._
- **Why does `main()` connect `math` to `rig.py`, `subprocess`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._