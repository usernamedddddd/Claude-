# Graph Report - tiktok_studio  (2026-12-26)

## Corpus Check
- 125 files · ~121,006 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: .example 1, (none) 1)

## Summary
- 1302 nodes · 3818 edges · 56 communities (44 shown, 12 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 222 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2b20302e`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- publishing.py
- test_songstory.py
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
- test_units_and_api.py
- CharacterSpec
- studio/pipeline.py
- llm.py
- test_film_pipeline.py
- art.py
- TikTokClient
- DB
- check_film
- math
- media_url
- compositor.py
- Accounts
- test_film_driver.py
- ease_out_cubic
- numpy
- blender/sets.py
- report
- subprocess
- TTS
- Agent
- test_film_faces.py
- film/pipeline.py
- TikTok AI Studio
- songstory/render.py
- Progress
- time
- install.sh script
- tiktok-studio
- motion.py
- render/sets.py
- SongStory
- TrendResearcher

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
- `test_every_script_in_the_repo_is_valid()` --uses--> `MindsetShort`  [INFERRED]
  tests/test_mindset.py → studio/mindset/models.py
- `test_authorize_url_and_error_mapping()` --uses--> `TikTokError`  [INFERRED]
  tests/test_publishing.py → studio/integrations/tiktok.py

## Import Cycles
- None detected.

## Communities (56 total, 12 thin omitted)

### Community 0 - "publishing.py"
Cohesion: 0.10
Nodes (6): chunk_plan(), expires_from(), TikTokError, total_chunks(), SecretBox, test_chunk_plan_follows_tiktok_rules()

### Community 1 - "test_songstory.py"
Cohesion: 0.15
Nodes (21): rain_layer(), active_word(), arm_angles(), mouth_level(), _caption(), draw_frame(), qa_checks(), _story() (+13 more)

### Community 2 - "pytest"
Cohesion: 0.11
Nodes (33): CameraSpec, CharInShot, FilmScript, FilmSet, Monster, Shot, lock_series(), plan_shots() (+25 more)

### Community 3 - "test_film_blender.py"
Cohesion: 0.08
Nodes (45): blender_python(), run_shot(), _works(), _bpy(), cam_job(), char_job(), dark_fraction(), job() (+37 more)

### Community 4 - "math"
Cohesion: 0.07
Nodes (21): face_toward(), main(), render(), add_shake(), bounds(), face_y(), head_frame(), head_point() (+13 more)

### Community 5 - "box"
Cohesion: 0.13
Nodes (42): material(), bed(), bench(), bush(), cabinet(), car(), clock(), cloud() (+34 more)

### Community 6 - "cinematic.py"
Cohesion: 0.08
Nodes (39): spring(), is_blinking(), _ambient(), blurred_set(), _camera(), clock(), _clock_face(), _dashboard() (+31 more)

### Community 7 - "tts.py"
Cohesion: 0.15
Nodes (11): align_words(), _model(), _norm(), estimate_word_times(), syllables(), read_wav(), test_falls_back_to_estimate_without_whisper(), test_poor_match_falls_back() (+3 more)

### Community 8 - "hex_rgb"
Cohesion: 0.08
Nodes (22): char_preview(), hex_rgb(), mix(), shade(), _accessory(), _blob(), _dot_face(), _face() (+14 more)

### Community 9 - "create_app"
Cohesion: 0.06
Nodes (10): create_app(), approve(), edit_character(), edit_script(), get_settings(), project_or_404(), put_settings(), reject() (+2 more)

### Community 10 - "Renderer"
Cohesion: 0.29
Nodes (3): ease_out_back(), font(), Renderer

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
Cohesion: 0.13
Nodes (8): ContentStrategist, Orchestrator, test_job_retry_backoff_and_stale_recovery(), test_learned_weights_change_scores(), test_paused_worker_does_not_produce(), test_plan_fills_future_slots_once(), test_research_and_strategy_offline(), test_script_edit_revalidates_and_requeues()

### Community 15 - "encode_frames"
Cohesion: 0.24
Nodes (3): encode_frames(), _init_worker(), _render_block()

### Community 16 - "test_units_and_api.py"
Cohesion: 0.05
Nodes (59): ArtDirector, cast_spec(), repair_bible(), Scriptwriter, match_topic(), niche_bank(), offline_concepts(), offline_script() (+51 more)

### Community 17 - "CharacterSpec"
Cohesion: 0.14
Nodes (13): project_dir(), Animator, build_plan(), _srt(), VideoEditor, _bts_collage(), _slot_label(), StoryDesigner (+5 more)

### Community 20 - "test_film_pipeline.py"
Cohesion: 0.11
Nodes (11): Context, _load_dotenv(), Settings, fake_tiktok(), FakeTikTok, make_settings(), orch(), produced() (+3 more)

### Community 21 - "art.py"
Cohesion: 0.17
Nodes (16): _capsule(), _cel(), _char_sprite(), character(), _face(), _glow(), _grad(), _moon() (+8 more)

### Community 23 - "DB"
Cohesion: 0.19
Nodes (3): DB, _decode(), _encode()

### Community 24 - "check_film"
Cohesion: 0.19
Nodes (16): ffprobe(), check_film(), _contact_sheet(), _loud_peak(), narration_length_ok(), _vdetect(), _by_name(), good() (+8 more)

### Community 25 - "math"
Cohesion: 0.08
Nodes (33): Mindset shorts, What gets a channel paid (from "How I Monetized This YouTube Channel in 7 Days", mr miro), _angles(), draw_figure(), glow_figure(), skeleton(), Beat, MindsetShort (+25 more)

### Community 26 - "media_url"
Cohesion: 0.29
Nodes (8): calendar(), media_url(), present(), project(), projects(), publications(), stories(), stories_for()

### Community 27 - "compositor.py"
Cohesion: 0.10
Nodes (10): _draw_lines(), draw_text_block(), fit_text(), font_path(), rounded(), wrap(), build_layers(), Camera (+2 more)

### Community 28 - "Accounts"
Cohesion: 0.17
Nodes (13): Accounts, NotConnected, add_account(), analytics_manual(), creator_info(), disconnect(), gen_concepts(), identity() (+5 more)

### Community 29 - "test_film_driver.py"
Cohesion: 0.28
Nodes (15): shot_key(), FakeRunner, jobs(), run(), test_all_jobs_produce_clips(), test_clip_keeps_the_job_frame_size(), test_clip_without_meta_is_rerendered(), test_failed_shot_retried_alone() (+7 more)

### Community 30 - "ease_out_cubic"
Cohesion: 0.19
Nodes (6): clamp(), ease_out_cubic(), captions(), _count_up(), _insert_phone(), self_check()

### Community 31 - "numpy"
Cohesion: 0.07
Nodes (39): assemble(), _norm(), subtitles_ass(), _ts(), film_cues(), _paper(), paper_frame(), _wrap() (+31 more)

### Community 32 - "blender/sets.py"
Cohesion: 0.26
Nodes (14): apartment(), bedroom(), _ceiling_lights(), control_room(), corridor(), _ground(), lab(), _pal() (+6 more)

### Community 33 - "report"
Cohesion: 0.23
Nodes (9): costs(), integrations(), overview(), _has(), _has_espeak(), project_cost(), report(), db() (+1 more)

### Community 34 - "subprocess"
Cohesion: 0.24
Nodes (9): main(), produce_script(), film_mix(), _probe(), produce_mindset(), _mux(), _probe(), produce_song() (+1 more)

### Community 35 - "TTS"
Cohesion: 0.16
Nodes (7): VoiceActor, kokoro_engine(), TTS, TTSResult, _words_from_chars(), FakeTTS, test_elevenlabs_alignment_to_words()

### Community 36 - "Agent"
Cohesion: 0.23
Nodes (3): Agent, AnalyticsManager, analytics()

### Community 37 - "test_film_faces.py"
Cohesion: 0.25
Nodes (9): face_png(), face_set(), _rgb(), h(), test_deterministic(), test_expressions_and_mouth_differ(), test_face_set_keys(), test_glowing_eyes_are_bright() (+1 more)

### Community 38 - "film/pipeline.py"
Cohesion: 0.14
Nodes (8): _encode(), _kit_hash(), render_shots(), _jobs(), produce_film(), _safe(), _thumb(), _voice()

### Community 39 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 40 - "songstory/render.py"
Cohesion: 0.20
Nodes (9): scene(), chunk_at(), chunks(), beat_backdrop(), _crop(), _encode(), _header(), _seed() (+1 more)

### Community 41 - "Progress"
Cohesion: 0.33
Nodes (5): Benchmarks (this container), Blocky film benchmark (2026-12-14), Cost levers in place, Next, Progress

### Community 42 - "time"
Cohesion: 0.42
Nodes (11): PublishingManager, connect(), _ready_project(), test_approve_without_tiktok_connection(), test_direct_post_end_to_end(), test_duplicate_upload_prevented(), test_inbox_upload_is_not_reported_as_published(), test_privacy_must_be_allowed_and_is_not_retried() (+3 more)

### Community 51 - "motion.py"
Cohesion: 0.22
Nodes (5): ease_in_out(), camera(), kick_at(), whip(), test_camera_always_covers_the_frame()

### Community 52 - "render/sets.py"
Cohesion: 0.24
Nodes (9): draw_prop(), draw_set(), dress_set(), glow(), grad(), mix(), palette(), rgb() (+1 more)

### Community 53 - "SongStory"
Cohesion: 0.29
Nodes (4): Actor, Beat, Char, SongStory

### Community 54 - "TrendResearcher"
Cohesion: 0.36
Nodes (3): classify_niche(), TrendResearcher, TrendItem

## Knowledge Gaps
- **1 isolated node(s):** `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 314 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **12 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `publishing.py`, `report`, `subprocess`, `Agent`, `hex_rgb`, `Orchestrator`, `test_units_and_api.py`, `studio/pipeline.py`, `test_film_pipeline.py`, `TrendResearcher`, `media_url`, `Accounts`?**
  _High betweenness centrality (0.072) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `tiktok-studio` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `publishing.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09666666666666666 - nodes in this community are weakly interconnected._
- **Why does `CharacterSpec` connect `test_units_and_api.py` to `pytest`, `test_film_blender.py`, `test_film_faces.py`, `cinematic.py`, `hex_rgb`, `create_app`, `Renderer`, `CharacterSpec`, `studio/pipeline.py`, `compositor.py`?**
  _High betweenness centrality (0.070) - this node is a cross-community bridge._
- **Should `test_songstory.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1476923076923077 - nodes in this community are weakly interconnected._
- **Why does `Renderer` connect `Renderer` to `hex_rgb`, `encode_frames`, `test_units_and_api.py`, `CharacterSpec`, `compositor.py`, `ease_out_cubic`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._