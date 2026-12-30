# Graph Report - tiktok_studio  (2026-12-26)

## Corpus Check
- 132 files · ~125,787 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: .example 1, (none) 1)

## Summary
- 1334 nodes · 3864 edges · 54 communities (42 shown, 12 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 216 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `f8f167ae`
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
- film/pipeline.py
- Orchestrator
- art.py
- test_units_and_api.py
- stories.py
- base.py
- subprocess
- api.py
- math
- agents/qa.py
- DB
- check_film
- math
- CharacterSpec
- environments.py
- encode_frames
- test_film_driver.py
- test_units_and_api.py
- numpy
- blender/sets.py
- test_film_audio.py
- Trend scan: 2026-12-26, about 10 AM US Central
- paper_frame
- studio/pipeline.py
- studio/models.py
- field_validator
- TikTok AI Studio
- font
- Progress
- install.sh script
- tiktok-studio
- Monetization workflow (TikTok, Facebook Reels, YouTube Shorts)
- test_film_faces.py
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
- `test_style_defaults_to_blocky_and_accepts_toon()` --uses--> `FilmScript`  [INFERRED]
  tests/test_film_models.py → studio/film/models.py
- `ctx()` --uses--> `Context`  [INFERRED]
  tests/conftest.py → studio/agents/base.py

## Import Cycles
- None detected.

## Communities (54 total, 12 thin omitted)

### Community 0 - "time"
Cohesion: 0.06
Nodes (26): Accounts, AnalyticsManager, NotConnected, PublishingManager, analytics(), disconnect(), tiktok_callback(), chunk_plan() (+18 more)

### Community 1 - "songstory/render.py"
Cohesion: 0.09
Nodes (37): rain_layer(), active_word(), chunk_at(), chunks(), SongStory, arm_angles(), kick_at(), mouth_level() (+29 more)

### Community 2 - "pytest"
Cohesion: 0.10
Nodes (37): FilmScript, lock_series(), plan_shots(), deep(), test_parts_bounds(), test_shot_count_bounds(), test_style_defaults_to_blocky_and_accepts_toon(), test_unknown_character_rejected() (+29 more)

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
Cohesion: 0.06
Nodes (50): spring(), is_blinking(), _ambient(), blurred_set(), _camera(), clock(), _clock_face(), _count_up() (+42 more)

### Community 7 - "tts.py"
Cohesion: 0.10
Nodes (15): align_words(), _model(), _norm(), estimate_word_times(), kokoro_engine(), syllables(), TTS, TTSResult (+7 more)

### Community 8 - "hex_rgb"
Cohesion: 0.12
Nodes (8): mix(), Cam, clip_near(), fog(), self_check(), World, world_for(), test_every_environment_has_a_world()

### Community 9 - "create_app"
Cohesion: 0.06
Nodes (25): create_app(), add_account(), analytics_manual(), approve(), calendar(), creator_info(), edit_character(), edit_script() (+17 more)

### Community 10 - "Renderer"
Cohesion: 0.16
Nodes (4): ease_out_back(), font(), captions(), Renderer

### Community 11 - "rig.py"
Cohesion: 0.10
Nodes (20): add_extras(), place_characters(), _accessory(), animate(), build_character(), _face_material(), _face_plane(), _hair() (+12 more)

### Community 12 - "app.js"
Cohesion: 0.12
Nodes (34): act(), ago(), api(), askToken(), autoFoot(), board(), charCard(), closeModal() (+26 more)

### Community 13 - "film/pipeline.py"
Cohesion: 0.26
Nodes (8): loudness(), film_mix(), _jobs(), produce_film(), _safe(), _thumb(), _voice(), test_film_mix_hits_minus_14_lufs()

### Community 14 - "Orchestrator"
Cohesion: 0.09
Nodes (20): Context, ArtDirector, main(), produce_script(), Scene, Orchestrator, make_settings(), orch() (+12 more)

### Community 15 - "art.py"
Cohesion: 0.12
Nodes (20): _capsule(), _cel(), _char_sprite(), character(), _face(), _glow(), _grad(), _moon() (+12 more)

### Community 16 - "test_units_and_api.py"
Cohesion: 0.24
Nodes (9): cast_spec(), repair_bible(), Scriptwriter, Script, SetSpec, test_bible_models_tolerate_unknown_names(), test_only_the_last_part_must_resolve(), test_repair_bible_fills_gaps() (+1 more)

### Community 17 - "stories.py"
Cohesion: 0.35
Nodes (7): _bts_collage(), _slot_label(), StoryDesigner, video(), RenderPlan, TimedScene, test_cinematic_style_renders_every_shot()

### Community 18 - "base.py"
Cohesion: 0.09
Nodes (5): _load_dotenv(), Settings, LLMError, fake_tiktok(), FakeTikTok

### Community 19 - "subprocess"
Cohesion: 0.26
Nodes (12): assemble(), _norm(), subtitles_ass(), _ts(), duration(), write_wav(), _clip(), _probe() (+4 more)

### Community 20 - "api.py"
Cohesion: 0.14
Nodes (10): costs(), integrations(), overview(), _has(), _has_espeak(), project_cost(), report(), _decode() (+2 more)

### Community 21 - "math"
Cohesion: 0.13
Nodes (19): char_preview(), hex_rgb(), shade(), _accessory(), arm_angles(), _blob(), _dot_face(), _face() (+11 more)

### Community 22 - "agents/qa.py"
Cohesion: 0.18
Nodes (8): detect(), flicker_jumps(), ModerationVerdict, open_ending(), QualityAssurance, story_ending(), test_flicker_detector(), test_story_must_resolve_before_outro()

### Community 23 - "DB"
Cohesion: 0.17
Nodes (4): DB, _encode(), LLM, make_llm()

### Community 24 - "check_film"
Cohesion: 0.19
Nodes (16): ffprobe(), check_film(), _contact_sheet(), _loud_peak(), narration_length_ok(), _vdetect(), _by_name(), good() (+8 more)

### Community 25 - "math"
Cohesion: 0.06
Nodes (43): Mindset shorts, What gets a channel paid (from "How I Monetized This YouTube Channel in 7 Days", mr miro), _angles(), draw_figure(), glow_figure(), skeleton(), Beat, MindsetShort (+35 more)

### Community 26 - "CharacterSpec"
Cohesion: 0.16
Nodes (15): bible_problems(), CharacterSpec, character_sheet(), test_old_characterspec_still_valid(), _bible_renderer(), test_bible_problems_name_each_gap(), test_character_sheet_has_a_row_per_character(), test_every_set_kind_shot_and_transition_renders() (+7 more)

### Community 27 - "environments.py"
Cohesion: 0.21
Nodes (4): build_layers(), Camera, _gradient(), view()

### Community 28 - "encode_frames"
Cohesion: 0.33
Nodes (3): encode_frames(), _init_worker(), _render_block()

### Community 29 - "test_film_driver.py"
Cohesion: 0.19
Nodes (18): _encode(), _kit_hash(), render_shots(), shot_key(), FakeRunner, jobs(), run(), test_all_jobs_produce_clips() (+10 more)

### Community 30 - "test_units_and_api.py"
Cohesion: 0.12
Nodes (14): classify_niche(), ContentStrategist, hook_score(), hook_types(), novelty(), _terms(), TrendResearcher, _words_from_chars() (+6 more)

### Community 31 - "numpy"
Cohesion: 0.21
Nodes (14): _add(), _adsr(), envelope(), generate_music(), _hat(), _kick(), _lowpass(), _midi() (+6 more)

### Community 32 - "blender/sets.py"
Cohesion: 0.26
Nodes (14): apartment(), bedroom(), _ceiling_lights(), control_room(), corridor(), _ground(), lab(), _pal() (+6 more)

### Community 33 - "test_film_audio.py"
Cohesion: 0.22
Nodes (11): film_cues(), CameraSpec, CharInShot, FilmSet, Line, Monster, Shot, ShotTime (+3 more)

### Community 35 - "paper_frame"
Cohesion: 0.23
Nodes (6): _paper(), paper_frame(), _wrap(), test_frame_labels_the_story_as_fiction(), test_paper_frame_has_title_box_and_warm_paper(), test_part_pill_only_when_given()

### Community 36 - "studio/pipeline.py"
Cohesion: 0.13
Nodes (7): project_dir(), Animator, build_plan(), _srt(), VideoEditor, VoiceActor, ImageGen

### Community 37 - "studio/models.py"
Cohesion: 0.18
Nodes (13): match_topic(), niche_bank(), offline_concepts(), offline_script(), _rnd(), _short(), _title_for(), BrandKit (+5 more)

### Community 39 - "TikTok AI Studio"
Cohesion: 0.20
Nodes (9): Architecture, Cost control, Credentials, Quick start (manual), Roadmap, Run it on your PC, Setting up TikTok, TikTok AI Studio (+1 more)

### Community 40 - "font"
Cohesion: 0.13
Nodes (11): clamp(), _draw_lines(), draw_text_block(), ease_in_out(), ease_out_cubic(), fit_text(), font_path(), rounded() (+3 more)

### Community 41 - "Progress"
Cohesion: 0.33
Nodes (5): Benchmarks (this container), Blocky film benchmark (2026-12-14), Cost levers in place, Next, Progress

### Community 51 - "Monetization workflow (TikTok, Facebook Reels, YouTube Shorts)"
Cohesion: 0.25
Nodes (7): A's seven steps, and how this studio runs each one, Before applying (what the reviewer looks at), Channel playbook (TikTok, Facebook Reels, YouTube Shorts), Lanes, The daily loop (all three platforms), Thresholds (checked Dec 2026), Trend-driven rules (owner's workflow file, Dec 26 2026; these win over anything above)

### Community 55 - "test_film_faces.py"
Cohesion: 0.25
Nodes (9): face_png(), face_set(), _rgb(), h(), test_deterministic(), test_expressions_and_mouth_differ(), test_face_set_keys(), test_glowing_eyes_are_bright() (+1 more)

## Knowledge Gaps
- **1 isolated node(s):** `tiktok-studio`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 327 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **12 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CharacterSpec` connect `CharacterSpec` to `test_film_audio.py`, `pytest`, `test_film_blender.py`, `studio/pipeline.py`, `studio/models.py`, `field_validator`, `cinematic.py`, `font`, `create_app`, `Renderer`, `Orchestrator`, `test_units_and_api.py`, `stories.py`, `api.py`, `math`, `test_film_faces.py`, `test_units_and_api.py`?**
  _High betweenness centrality (0.051) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `create_app()` (e.g. with `Context` and `NotConnected`) actually correct?**
  _`create_app()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `tiktok-studio` to the rest of the system?**
  _1 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `time` be split into smaller, more focused modules?**
  _Cohesion score 0.0558641975308642 - nodes in this community are weakly interconnected._
- **Why does `create_app()` connect `create_app` to `time`, `Orchestrator`, `base.py`, `api.py`, `math`, `CharacterSpec`, `test_units_and_api.py`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Should `songstory/render.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08748114630467571 - nodes in this community are weakly interconnected._
- **Should `pytest` be split into smaller, more focused modules?**
  _Cohesion score 0.09713487071977638 - nodes in this community are weakly interconnected._