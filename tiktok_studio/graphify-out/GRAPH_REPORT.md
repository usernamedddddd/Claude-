# Graph Report - tiktok_studio  (2026-12-26)

## Corpus Check
- 125 files · ~120,532 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: .example 1, (none) 1)

## Summary
- 1302 nodes · 3812 edges · 51 communities (40 shown, 11 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 217 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `98211b85`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- time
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
- encode_frames
- Script
- CharacterSpec
- studio/pipeline.py
- llm.py
- test_units_and_api.py
- math
- agents/qa.py
- DB
- check_film
- math
- media_url
- compositor.py
- CharacterSpec
- test_film_driver.py
- ease_out_cubic
- subprocess
- blender/sets.py
- report
- pil
- Camera
- film/pipeline.py
- TikTok AI Studio
- Progress
- hex_rgb
- install.sh script
- tiktok-studio
- render/sets.py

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
- `Mindset shorts` --references--> `MindsetShort`  [INFERRED]
  songs_mindset/README.md → studio/mindset/models.py
- `Mindset shorts` --references--> `generate_music()`  [INFERRED]
  songs_mindset/README.md → studio/render/audio.py
- `ctx()` --uses--> `Context`  [INFERRED]
  tests/conftest.py → studio/agents/base.py
- `produced()` --uses--> `Context`  [INFERRED]
  tests/conftest.py → studio/agents/base.py

## Import Cycles
- None detected.

## Communities (51 total, 11 thin omitted)

### Community 0 - "time"
Cohesion: 0.06
Nodes (25): Accounts, AnalyticsManager, PublishingManager, analytics(), disconnect(), tiktok_callback(), chunk_plan(), expires_from() (+17 more)

### Community 1 - "songstory/render.py"
Cohesion: 0.05
Nodes (57): _capsule(), _cel(), _char_sprite(), character(), _face(), _glow(), _grad(), _moon() (+49 more)

### Community 2 - "pytest"
Cohesion: 0.09
Nodes (39): film_cues(), CameraSpec, CharInShot, FilmScript, FilmSet, Line, Monster, Shot (+31 more)

### Community 3 - "test_film_blender.py"
Cohesion: 0.06
Nodes (59): Mindset shorts, blender_python(), run_shot(), _add(), _adsr(), envelope(), generate_music(), _hat() (+51 more)

### Community 4 - "math"
Cohesion: 0.07
Nodes (21): face_toward(), main(), render(), add_shake(), bounds(), face_y(), head_frame(), head_point() (+13 more)

### Community 5 - "box"
Cohesion: 0.13
Nodes (42): material(), bed(), bench(), bush(), cabinet(), car(), clock(), cloud() (+34 more)

### Community 6 - "cinematic.py"
Cohesion: 0.09
Nodes (36): spring(), is_blinking(), _ambient(), blurred_set(), _camera(), clock(), _clock_face(), _dashboard() (+28 more)

### Community 7 - "tts.py"
Cohesion: 0.09
Nodes (17): align_words(), _model(), _norm(), estimate_word_times(), kokoro_engine(), syllables(), TTS, TTSResult (+9 more)

### Community 8 - "hex_rgb"
Cohesion: 0.12
Nodes (6): Cam, clip_near(), self_check(), World, world_for(), test_every_environment_has_a_world()

### Community 9 - "create_app"
Cohesion: 0.06
Nodes (16): create_app(), add_account(), analytics_manual(), approve(), creator_info(), edit_character(), edit_script(), get_settings() (+8 more)

### Community 10 - "Renderer"
Cohesion: 0.16
Nodes (4): ease_out_back(), font(), captions(), Renderer

### Community 11 - "rig.py"
Cohesion: 0.10
Nodes (20): add_extras(), place_characters(), _accessory(), animate(), build_character(), _face_material(), _face_plane(), _hair() (+12 more)

### Community 12 - "app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 13 - "FakeRunner"
Cohesion: 0.30
Nodes (10): FakeRunner, script(), test_blocky_jobs_unchanged(), runner(), test_deadline_then_resume(), test_full_film_passes_qa(), test_short_narration_fails_before_render(), test_toon_film_renders_panel_jobs_in_paper_frame() (+2 more)

### Community 14 - "Orchestrator"
Cohesion: 0.10
Nodes (9): Orchestrator, fake_tiktok(), FakeTikTok, orch(), produced(), test_job_retry_backoff_and_stale_recovery(), test_paused_worker_does_not_produce(), test_plan_fills_future_slots_once() (+1 more)

### Community 15 - "encode_frames"
Cohesion: 0.29
Nodes (4): encode_frames(), _init_worker(), _render_block(), test_flicker_detector()

### Community 16 - "Script"
Cohesion: 0.10
Nodes (24): cast_spec(), repair_bible(), Scriptwriter, match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd() (+16 more)

### Community 17 - "CharacterSpec"
Cohesion: 0.11
Nodes (8): Agent, project_dir(), Animator, build_plan(), _srt(), VideoEditor, VoiceActor, ImageGen

### Community 18 - "studio/pipeline.py"
Cohesion: 0.09
Nodes (9): NotConnected, classify_niche(), ContentStrategist, TrendResearcher, gen_concepts(), TrendItem, test_full_offline_production(), test_learned_weights_change_scores() (+1 more)

### Community 19 - "llm.py"
Cohesion: 0.22
Nodes (3): LLM, LLMError, make_llm()

### Community 20 - "test_units_and_api.py"
Cohesion: 0.12
Nodes (18): Context, ArtDirector, hook_score(), hook_types(), main(), produce_script(), _load_dotenv(), Settings (+10 more)

### Community 21 - "math"
Cohesion: 0.36
Nodes (5): arm_angles(), draw_particles(), _rect(), _star(), camera_path()

### Community 22 - "agents/qa.py"
Cohesion: 0.15
Nodes (13): detect(), ffprobe(), flicker_jumps(), loudness(), ModerationVerdict, open_ending(), QualityAssurance, story_ending() (+5 more)

### Community 23 - "DB"
Cohesion: 0.20
Nodes (3): DB, _decode(), _encode()

### Community 24 - "check_film"
Cohesion: 0.20
Nodes (14): check_film(), _contact_sheet(), _loud_peak(), narration_length_ok(), _vdetect(), _by_name(), good(), test_black_second_fails() (+6 more)

### Community 25 - "math"
Cohesion: 0.11
Nodes (26): _angles(), draw_figure(), glow_figure(), skeleton(), Beat, MindsetShort, backdrop(), _crowd() (+18 more)

### Community 26 - "media_url"
Cohesion: 0.29
Nodes (8): calendar(), media_url(), present(), project(), projects(), publications(), stories(), stories_for()

### Community 27 - "compositor.py"
Cohesion: 0.11
Nodes (9): _draw_lines(), draw_text_block(), fit_text(), font_path(), mix(), rounded(), wrap(), base_sprite() (+1 more)

### Community 28 - "CharacterSpec"
Cohesion: 0.14
Nodes (21): bible_problems(), _bts_collage(), _slot_label(), StoryDesigner, video(), CharacterSpec, RenderPlan, TimedScene (+13 more)

### Community 29 - "test_film_driver.py"
Cohesion: 0.12
Nodes (25): _kit_hash(), shot_key(), face_png(), face_set(), _rgb(), FakeRunner, jobs(), run() (+17 more)

### Community 30 - "ease_out_cubic"
Cohesion: 0.27
Nodes (7): clamp(), ease_in_out(), ease_out_cubic(), _count_up(), _insert_phone(), self_check(), camera()

### Community 31 - "subprocess"
Cohesion: 0.20
Nodes (14): assemble(), _norm(), subtitles_ass(), _ts(), _probe(), produce_mindset(), duration(), write_wav() (+6 more)

### Community 32 - "blender/sets.py"
Cohesion: 0.26
Nodes (14): apartment(), bedroom(), _ceiling_lights(), control_room(), corridor(), _ground(), lab(), _pal() (+6 more)

### Community 33 - "report"
Cohesion: 0.23
Nodes (9): costs(), integrations(), overview(), _has(), _has_espeak(), project_cost(), report(), db() (+1 more)

### Community 35 - "pil"
Cohesion: 0.23
Nodes (6): _paper(), paper_frame(), _wrap(), test_frame_labels_the_story_as_fiction(), test_paper_frame_has_title_box_and_warm_paper(), test_part_pill_only_when_given()

### Community 38 - "film/pipeline.py"
Cohesion: 0.17
Nodes (9): film_mix(), _works(), _encode(), render_shots(), _jobs(), produce_film(), _safe(), _thumb() (+1 more)

### Community 39 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 41 - "Progress"
Cohesion: 0.33
Nodes (5): Benchmarks (this container), Blocky film benchmark (2026-12-14), Cost levers in place, Next, Progress

### Community 42 - "hex_rgb"
Cohesion: 0.16
Nodes (16): char_preview(), hex_rgb(), shade(), _accessory(), _blob(), _dot_face(), _face(), _hair() (+8 more)

### Community 52 - "render/sets.py"
Cohesion: 0.17
Nodes (12): _glow(), _grad(), _set_base(), draw_prop(), draw_set(), dress_set(), glow(), grad() (+4 more)

## Knowledge Gaps
- **1 isolated node(s):** `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 313 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `time`, `report`, `hex_rgb`, `Orchestrator`, `studio/pipeline.py`, `test_units_and_api.py`, `media_url`, `CharacterSpec`?**
  _High betweenness centrality (0.081) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `tiktok-studio` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `time` be split into smaller, more focused modules?**
  _Cohesion score 0.05827505827505827 - nodes in this community are weakly interconnected._
- **Why does `CharacterSpec` connect `CharacterSpec` to `pytest`, `test_film_blender.py`, `cinematic.py`, `create_app`, `hex_rgb`, `Renderer`, `Script`, `CharacterSpec`, `studio/pipeline.py`, `test_units_and_api.py`, `compositor.py`, `test_film_driver.py`?**
  _High betweenness centrality (0.055) - this node is a cross-community bridge._
- **Should `songstory/render.py` be split into smaller, more focused modules?**
  _Cohesion score 0.054901960784313725 - nodes in this community are weakly interconnected._
- **Why does `DB` connect `DB` to `report`, `pytest`, `db.py`, `studio/pipeline.py`, `llm.py`, `test_units_and_api.py`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._