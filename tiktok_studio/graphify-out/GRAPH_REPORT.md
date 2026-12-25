# Graph Report - tiktok_studio  (2026-12-25)

## Corpus Check
- 111 files · ~114,545 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: .example 1, (none) 1)

## Summary
- 1251 nodes · 3664 edges · 51 communities (42 shown, 9 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 228 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3fdb15a9`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- time
- render.py
- pytest
- test_film_blender.py
- math
- box
- cinematic.py
- tts.py
- World
- create_app
- Renderer
- rig.py
- app.js
- Context
- Orchestrator
- compositor.py
- Script
- CharacterSpec
- test_units_and_api.py
- film/pipeline.py
- hex_rgb
- studio/models.py
- numpy
- DB
- check_film
- base.py
- production.py
- canvas.py
- test_story_bible.py
- test_film_driver.py
- agents/qa.py
- subprocess
- blender/sets.py
- api.py
- render/sets.py
- pil
- test_film_pipeline.py
- media_url
- test_film_audio.py
- TikTok AI Studio
- TrendResearcher
- Progress
- materials.py
- install.sh script
- tiktok-studio

## God Nodes (most connected - your core abstractions)
1. `create_app()` - 77 edges
2. `box()` - 57 edges
3. `solid()` - 51 edges
4. `CharacterSpec` - 49 edges
5. `Orchestrator` - 48 edges
6. `Renderer` - 47 edges
7. `Script` - 40 edges
8. `_root()` - 37 edges
9. `run_shot()` - 34 edges
10. `material()` - 33 edges

## Surprising Connections (you probably didn't know these)
- `Architecture` --references--> `RenderPlan`  [INFERRED]
  README.md → studio/render/compositor.py
- `ctx()` --uses--> `Context`  [INFERRED]
  tests/conftest.py → studio/agents/base.py
- `analytics()` --indirect_call--> `ctx()`  [INFERRED]
  studio/api.py → tests/conftest.py
- `tiktok_callback()` --indirect_call--> `ctx()`  [INFERRED]
  studio/api.py → tests/conftest.py
- `disconnect()` --indirect_call--> `ctx()`  [INFERRED]
  studio/api.py → tests/conftest.py

## Import Cycles
- None detected.

## Communities (51 total, 9 thin omitted)

### Community 0 - "time"
Cohesion: 0.05
Nodes (27): Agent, Accounts, AnalyticsManager, NotConnected, PublishingManager, analytics(), disconnect(), tiktok_callback() (+19 more)

### Community 1 - "render.py"
Cohesion: 0.06
Nodes (54): _capsule(), _cel(), _char_sprite(), character(), _face(), _glow(), _grad(), _moon() (+46 more)

### Community 2 - "pytest"
Cohesion: 0.08
Nodes (41): face_png(), face_set(), _rgb(), CameraSpec, CharInShot, FilmScript, FilmSet, Monster (+33 more)

### Community 3 - "test_film_blender.py"
Cohesion: 0.08
Nodes (45): blender_python(), run_shot(), _works(), _bpy(), cam_job(), char_job(), dark_fraction(), job() (+37 more)

### Community 4 - "math"
Cohesion: 0.07
Nodes (21): face_toward(), main(), render(), add_shake(), bounds(), face_y(), head_frame(), head_point() (+13 more)

### Community 5 - "box"
Cohesion: 0.15
Nodes (41): material(), bed(), bench(), bush(), cabinet(), car(), clock(), cloud() (+33 more)

### Community 6 - "cinematic.py"
Cohesion: 0.09
Nodes (34): mouth_level(), _ambient(), blurred_set(), _camera(), clock(), _clock_face(), _count_up(), _dashboard() (+26 more)

### Community 7 - "tts.py"
Cohesion: 0.08
Nodes (19): VoiceActor, align_words(), _model(), _norm(), estimate_word_times(), kokoro_engine(), syllables(), TTS (+11 more)

### Community 8 - "World"
Cohesion: 0.11
Nodes (9): mix(), Cam, camera_path(), clip_near(), fog(), self_check(), World, world_for() (+1 more)

### Community 9 - "create_app"
Cohesion: 0.06
Nodes (17): create_app(), add_account(), analytics_manual(), approve(), creator_info(), edit_character(), edit_script(), gen_concepts() (+9 more)

### Community 10 - "Renderer"
Cohesion: 0.14
Nodes (6): clamp(), ease_out_back(), font(), spring(), captions(), Renderer

### Community 11 - "rig.py"
Cohesion: 0.10
Nodes (20): add_extras(), place_characters(), _accessory(), animate(), build_character(), _face_material(), _face_plane(), _hair() (+12 more)

### Community 12 - "app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 13 - "Context"
Cohesion: 0.12
Nodes (15): Context, _load_dotenv(), Settings, fake_tiktok(), FakeTikTok, make_settings(), orch(), produced() (+7 more)

### Community 14 - "Orchestrator"
Cohesion: 0.13
Nodes (6): main(), Orchestrator, test_job_retry_backoff_and_stale_recovery(), test_paused_worker_does_not_produce(), test_plan_fills_future_slots_once(), test_script_edit_revalidates_and_requeues()

### Community 15 - "compositor.py"
Cohesion: 0.10
Nodes (11): encode_frames(), _init_worker(), _render_block(), draw_particles(), _rect(), _star(), build_layers(), Camera (+3 more)

### Community 16 - "Script"
Cohesion: 0.17
Nodes (15): ArtDirector, cast_spec(), repair_bible(), Scriptwriter, match_topic(), niche_bank(), offline_concepts(), offline_script() (+7 more)

### Community 17 - "CharacterSpec"
Cohesion: 0.13
Nodes (17): build_plan(), VideoEditor, _bts_collage(), _slot_label(), StoryDesigner, video(), CharacterSpec, figure() (+9 more)

### Community 18 - "test_units_and_api.py"
Cohesion: 0.16
Nodes (9): ContentStrategist, hook_score(), hook_types(), novelty(), _terms(), test_learned_weights_change_scores(), test_research_and_strategy_offline(), test_api_settings_auth_and_flow() (+1 more)

### Community 19 - "film/pipeline.py"
Cohesion: 0.19
Nodes (11): project_dir(), film_mix(), _encode(), _kit_hash(), render_shots(), shot_key(), _jobs(), produce_film() (+3 more)

### Community 20 - "hex_rgb"
Cohesion: 0.17
Nodes (18): char_preview(), hex_rgb(), shade(), _accessory(), arm_angles(), _blob(), _dot_face(), _face() (+10 more)

### Community 21 - "studio/models.py"
Cohesion: 0.17
Nodes (11): Concept, ConceptBatch, _known(), _or(), Scene, SceneTiming, SetSpec, WordTiming (+3 more)

### Community 22 - "numpy"
Cohesion: 0.21
Nodes (15): _add(), _adsr(), envelope(), generate_music(), _hat(), _kick(), _lowpass(), _midi() (+7 more)

### Community 23 - "DB"
Cohesion: 0.18
Nodes (3): DB, _decode(), _encode()

### Community 24 - "check_film"
Cohesion: 0.21
Nodes (14): check_film(), _contact_sheet(), _loud_peak(), narration_length_ok(), _vdetect(), _by_name(), good(), test_black_second_fails() (+6 more)

### Community 25 - "base.py"
Cohesion: 0.15
Nodes (3): LLM, LLMError, make_llm()

### Community 26 - "production.py"
Cohesion: 0.16
Nodes (3): Animator, _srt(), ImageGen

### Community 27 - "canvas.py"
Cohesion: 0.16
Nodes (9): _draw_lines(), draw_text_block(), ease_in_out(), ease_out_cubic(), fit_text(), font_path(), rounded(), wrap() (+1 more)

### Community 28 - "test_story_bible.py"
Cohesion: 0.17
Nodes (12): bible_problems(), story_ending(), _bible_renderer(), test_bible_problems_name_each_gap(), test_every_set_kind_shot_and_transition_renders(), test_first_frame_is_not_faded_in(), test_horror_look_is_dark_desaturated_and_alive(), test_like_subscribe_popup_in_last_seconds_only() (+4 more)

### Community 29 - "test_film_driver.py"
Cohesion: 0.27
Nodes (14): FakeRunner, jobs(), run(), test_all_jobs_produce_clips(), test_clip_keeps_the_job_frame_size(), test_clip_without_meta_is_rerendered(), test_failed_shot_retried_alone(), test_key_changes_with_blender_kit_source() (+6 more)

### Community 30 - "agents/qa.py"
Cohesion: 0.19
Nodes (10): detect(), ffprobe(), flicker_jumps(), loudness(), ModerationVerdict, open_ending(), QualityAssurance, QAReport (+2 more)

### Community 31 - "subprocess"
Cohesion: 0.29
Nodes (11): assemble(), _norm(), subtitles_ass(), _ts(), duration(), _clip(), _probe(), test_ass_has_one_event_per_word() (+3 more)

### Community 32 - "blender/sets.py"
Cohesion: 0.26
Nodes (14): apartment(), bedroom(), _ceiling_lights(), control_room(), corridor(), _ground(), lab(), _pal() (+6 more)

### Community 33 - "api.py"
Cohesion: 0.18
Nodes (6): integrations(), _has(), _has_espeak(), project_cost(), report(), test_cost_tracking_and_tts_cache()

### Community 34 - "render/sets.py"
Cohesion: 0.24
Nodes (9): draw_prop(), draw_set(), dress_set(), glow(), grad(), mix(), palette(), rgb() (+1 more)

### Community 35 - "pil"
Cohesion: 0.22
Nodes (6): _paper(), paper_frame(), _wrap(), test_frame_labels_the_story_as_fiction(), test_paper_frame_has_title_box_and_warm_paper(), test_part_pill_only_when_given()

### Community 36 - "test_film_pipeline.py"
Cohesion: 0.32
Nodes (10): FakeRunner, script(), test_blocky_jobs_unchanged(), runner(), test_deadline_then_resume(), test_full_film_passes_qa(), test_short_narration_fails_before_render(), test_toon_film_renders_panel_jobs_in_paper_frame() (+2 more)

### Community 37 - "media_url"
Cohesion: 0.20
Nodes (11): calendar(), costs(), media_url(), overview(), present(), project(), projects(), publications() (+3 more)

### Community 38 - "test_film_audio.py"
Cohesion: 0.39
Nodes (6): film_cues(), Line, ShotTime, _shot(), test_cues_spread_over_shots_and_whoosh_on_set_change(), test_more_cues_than_shots_reuse_last_shot()

### Community 39 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 40 - "TrendResearcher"
Cohesion: 0.36
Nodes (3): classify_niche(), TrendResearcher, TrendItem

### Community 41 - "Progress"
Cohesion: 0.33
Nodes (5): Benchmarks (this container), Blocky film benchmark (2026-12-14), Cost levers in place, Next, Progress

## Knowledge Gaps
- **1 isolated node(s):** `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 303 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `time`, `api.py`, `media_url`, `TrendResearcher`, `Context`, `Orchestrator`, `Script`, `CharacterSpec`, `test_units_and_api.py`, `hex_rgb`?**
  _High betweenness centrality (0.094) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `tiktok-studio` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `time` be split into smaller, more focused modules?**
  _Cohesion score 0.050817160367722165 - nodes in this community are weakly interconnected._
- **Why does `CharacterSpec` connect `CharacterSpec` to `api.py`, `pytest`, `test_film_blender.py`, `cinematic.py`, `create_app`, `Renderer`, `Context`, `compositor.py`, `Script`, `test_units_and_api.py`, `hex_rgb`, `studio/models.py`, `production.py`, `test_story_bible.py`?**
  _High betweenness centrality (0.063) - this node is a cross-community bridge._
- **Are the 12 inferred relationships involving `CharacterSpec` (e.g. with `ArtDirector` and `StoryDesigner`) actually correct?**
  _`CharacterSpec` has 12 INFERRED edges - model-reasoned connections that need verification._
- **Should `render.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05730238025271819 - nodes in this community are weakly interconnected._