# Graph Report - tiktok_studio  (2026-12-26)

## Corpus Check
- 127 files · ~122,306 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: .example 1, (none) 1)

## Summary
- 1317 nodes · 3839 edges · 56 communities (46 shown, 10 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 223 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `34c62ccf`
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
- test_units_and_api.py
- CharacterSpec
- api.py
- subprocess
- base.py
- hex_rgb
- agents/qa.py
- DB
- check_film
- math
- CharacterSpec
- compositor.py
- AnalyticsManager
- test_film_driver.py
- studio/pipeline.py
- numpy
- blender/sets.py
- test_film_audio.py
- main
- paper_frame
- Agent
- offline.py
- field_validator
- TikTok AI Studio
- studio/models.py
- Progress
- ContentStrategist
- install.sh script
- tiktok-studio
- Monetization workflow (TikTok, Facebook Reels, YouTube Shorts)
- render/sets.py
- render/effects.py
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
- `test_scripts_never_reuse_a_title_or_line()` --uses--> `MindsetShort`  [INFERRED]
  tests/test_mindset.py → studio/mindset/models.py

## Import Cycles
- None detected.

## Communities (56 total, 10 thin omitted)

### Community 0 - "time"
Cohesion: 0.06
Nodes (24): Accounts, NotConnected, PublishingManager, disconnect(), tiktok_callback(), chunk_plan(), expires_from(), TikTokClient (+16 more)

### Community 1 - "songstory/render.py"
Cohesion: 0.05
Nodes (58): ease_in_out(), _capsule(), _cel(), _char_sprite(), character(), _face(), _glow(), _grad() (+50 more)

### Community 2 - "pytest"
Cohesion: 0.11
Nodes (33): CameraSpec, CharInShot, FilmScript, FilmSet, Monster, Shot, lock_series(), plan_shots() (+25 more)

### Community 3 - "test_film_blender.py"
Cohesion: 0.07
Nodes (45): blender_python(), run_shot(), _works(), _bpy(), cam_job(), char_job(), dark_fraction(), job() (+37 more)

### Community 4 - "math"
Cohesion: 0.07
Nodes (21): face_toward(), main(), render(), add_shake(), bounds(), face_y(), head_frame(), head_point() (+13 more)

### Community 5 - "box"
Cohesion: 0.15
Nodes (41): material(), bed(), bench(), bush(), cabinet(), car(), clock(), cloud() (+33 more)

### Community 6 - "cinematic.py"
Cohesion: 0.08
Nodes (39): spring(), is_blinking(), _ambient(), blurred_set(), _camera(), clock(), _clock_face(), _dashboard() (+31 more)

### Community 7 - "tts.py"
Cohesion: 0.09
Nodes (16): align_words(), _model(), _norm(), estimate_word_times(), kokoro_engine(), syllables(), TTSResult, _words_from_chars() (+8 more)

### Community 8 - "hex_rgb"
Cohesion: 0.10
Nodes (8): Cam, camera_path(), clip_near(), fog(), self_check(), World, world_for(), test_every_environment_has_a_world()

### Community 9 - "create_app"
Cohesion: 0.06
Nodes (20): create_app(), approve(), calendar(), costs(), edit_character(), edit_script(), get_settings(), media_url() (+12 more)

### Community 10 - "Renderer"
Cohesion: 0.12
Nodes (12): clamp(), ease_out_back(), ease_out_cubic(), font(), captions(), _count_up(), _insert_phone(), self_check() (+4 more)

### Community 11 - "rig.py"
Cohesion: 0.09
Nodes (21): add_extras(), place_characters(), _accessory(), animate(), build_character(), _face_material(), _face_plane(), _hair() (+13 more)

### Community 12 - "app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 13 - "FakeRunner"
Cohesion: 0.20
Nodes (15): _jobs(), produce_film(), _safe(), _thumb(), _voice(), FakeRunner, script(), test_blocky_jobs_unchanged() (+7 more)

### Community 14 - "Orchestrator"
Cohesion: 0.13
Nodes (7): Orchestrator, env(), test_job_retry_backoff_and_stale_recovery(), test_paused_worker_does_not_produce(), test_plan_fills_future_slots_once(), test_script_edit_revalidates_and_requeues(), test_produce_from_claude_written_script()

### Community 15 - "encode_frames"
Cohesion: 0.33
Nodes (3): encode_frames(), _init_worker(), _render_block()

### Community 16 - "test_units_and_api.py"
Cohesion: 0.16
Nodes (20): ArtDirector, cast_spec(), repair_bible(), Scriptwriter, bible_problems(), Scene, Script, SetSpec (+12 more)

### Community 17 - "CharacterSpec"
Cohesion: 0.12
Nodes (11): project_dir(), build_plan(), _srt(), VideoEditor, VoiceActor, _bts_collage(), _slot_label(), StoryDesigner (+3 more)

### Community 18 - "api.py"
Cohesion: 0.28
Nodes (3): integrations(), _has(), _has_espeak()

### Community 19 - "subprocess"
Cohesion: 0.24
Nodes (12): assemble(), _norm(), subtitles_ass(), _ts(), duration(), write_wav(), _clip(), _probe() (+4 more)

### Community 20 - "base.py"
Cohesion: 0.13
Nodes (5): Context, fake_tiktok(), FakeTikTok, orch(), produced()

### Community 21 - "hex_rgb"
Cohesion: 0.23
Nodes (14): char_preview(), hex_rgb(), shade(), _accessory(), arm_angles(), _blob(), _dot_face(), _face() (+6 more)

### Community 22 - "agents/qa.py"
Cohesion: 0.18
Nodes (10): detect(), flicker_jumps(), loudness(), ModerationVerdict, open_ending(), QualityAssurance, story_ending(), QAReport (+2 more)

### Community 23 - "DB"
Cohesion: 0.10
Nodes (9): project_cost(), report(), DB, _decode(), _encode(), LLM, LLMError, make_llm() (+1 more)

### Community 24 - "check_film"
Cohesion: 0.21
Nodes (14): check_film(), _contact_sheet(), _loud_peak(), narration_length_ok(), _vdetect(), _by_name(), good(), test_black_second_fails() (+6 more)

### Community 25 - "math"
Cohesion: 0.08
Nodes (36): Mindset shorts, What gets a channel paid (from "How I Monetized This YouTube Channel in 7 Days", mr miro), _angles(), draw_figure(), glow_figure(), skeleton(), Beat, MindsetShort (+28 more)

### Community 26 - "CharacterSpec"
Cohesion: 0.23
Nodes (11): CharacterSpec, character_sheet(), _bible_renderer(), test_character_sheet_has_a_row_per_character(), test_every_set_kind_shot_and_transition_renders(), test_first_frame_is_not_faded_in(), test_horror_look_is_dark_desaturated_and_alive(), test_like_subscribe_popup_in_last_seconds_only() (+3 more)

### Community 27 - "compositor.py"
Cohesion: 0.10
Nodes (11): _draw_lines(), draw_text_block(), fit_text(), font_path(), mix(), rounded(), wrap(), build_layers() (+3 more)

### Community 28 - "AnalyticsManager"
Cohesion: 0.20
Nodes (9): AnalyticsManager, add_account(), analytics(), analytics_manual(), creator_info(), identity(), refresh_trends(), tiktok_connect() (+1 more)

### Community 29 - "test_film_driver.py"
Cohesion: 0.11
Nodes (27): _encode(), _kit_hash(), render_shots(), shot_key(), face_png(), face_set(), _rgb(), FakeRunner (+19 more)

### Community 30 - "studio/pipeline.py"
Cohesion: 0.20
Nodes (6): hook_score(), hook_types(), novelty(), _terms(), test_learned_weights_change_scores(), test_hook_heuristics()

### Community 31 - "numpy"
Cohesion: 0.21
Nodes (15): _add(), _adsr(), envelope(), generate_music(), _hat(), _kick(), _lowpass(), _midi() (+7 more)

### Community 32 - "blender/sets.py"
Cohesion: 0.26
Nodes (14): apartment(), bedroom(), _ceiling_lights(), control_room(), corridor(), _ground(), lab(), _pal() (+6 more)

### Community 33 - "test_film_audio.py"
Cohesion: 0.30
Nodes (8): film_cues(), film_mix(), Line, ShotTime, _shot(), test_cues_spread_over_shots_and_whoosh_on_set_change(), test_film_mix_hits_minus_14_lufs(), test_more_cues_than_shots_reuse_last_shot()

### Community 34 - "main"
Cohesion: 0.18
Nodes (5): main(), produce_script(), _load_dotenv(), Settings, test_produce_presets_and_named_voice()

### Community 35 - "paper_frame"
Cohesion: 0.23
Nodes (6): _paper(), paper_frame(), _wrap(), test_frame_labels_the_story_as_fiction(), test_paper_frame_has_title_box_and_warm_paper(), test_part_pill_only_when_given()

### Community 36 - "Agent"
Cohesion: 0.23
Nodes (3): Agent, Animator, ImageGen

### Community 37 - "offline.py"
Cohesion: 0.33
Nodes (7): match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short(), _title_for()

### Community 39 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 40 - "studio/models.py"
Cohesion: 0.33
Nodes (5): BrandKit, Concept, ConceptBatch, SceneTiming, WordTiming

### Community 41 - "Progress"
Cohesion: 0.33
Nodes (5): Benchmarks (this container), Blocky film benchmark (2026-12-14), Cost levers in place, Next, Progress

### Community 42 - "ContentStrategist"
Cohesion: 0.31
Nodes (5): ffprobe(), ContentStrategist, gen_concepts(), test_full_offline_production(), test_research_and_strategy_offline()

### Community 51 - "Monetization workflow (TikTok, Facebook Reels, YouTube Shorts)"
Cohesion: 0.29
Nodes (6): A's seven steps, and how this studio runs each one, Before applying (what the reviewer looks at), Lanes, Monetization workflow (TikTok, Facebook Reels, YouTube Shorts), The daily loop (all three platforms), Thresholds (checked Dec 2026)

### Community 52 - "render/sets.py"
Cohesion: 0.24
Nodes (9): draw_prop(), draw_set(), dress_set(), glow(), grad(), mix(), palette(), rgb() (+1 more)

### Community 53 - "render/effects.py"
Cohesion: 0.60
Nodes (3): draw_particles(), _rect(), _star()

### Community 54 - "TrendResearcher"
Cohesion: 0.36
Nodes (3): classify_niche(), TrendResearcher, TrendItem

## Knowledge Gaps
- **1 isolated node(s):** `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 321 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `create_app()` connect `create_app` to `time`, `main`, `ContentStrategist`, `Orchestrator`, `test_units_and_api.py`, `api.py`, `base.py`, `hex_rgb`, `TrendResearcher`, `DB`, `CharacterSpec`, `AnalyticsManager`?**
  _High betweenness centrality (0.063) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `tiktok-studio` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `time` be split into smaller, more focused modules?**
  _Cohesion score 0.0624048706240487 - nodes in this community are weakly interconnected._
- **Why does `CharacterSpec` connect `CharacterSpec` to `pytest`, `test_film_blender.py`, `field_validator`, `cinematic.py`, `studio/models.py`, `create_app`, `Renderer`, `test_units_and_api.py`, `CharacterSpec`, `api.py`, `hex_rgb`, `compositor.py`, `test_film_driver.py`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._
- **Should `songstory/render.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05355276907001045 - nodes in this community are weakly interconnected._
- **Should `pytest` be split into smaller, more focused modules?**
  _Cohesion score 0.10904255319148937 - nodes in this community are weakly interconnected._