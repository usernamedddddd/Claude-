# Blocky Cinematic Story Pipeline Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn a validated film script (story → lines → shots) into a QA-checked 60–90 s, 1080x1920 blocky 3D story video, rendered with Blender Eevee on CPU, resumable across container loss.

**Architecture:** A new `studio/film/` package. Pure-Python stages (models, timing, alignment, faces, audio, assembly, QA, driver) run in the studio venv. Everything touching `bpy` lives in `studio/film/blender/`. It runs only as a subprocess under the Blender venv's Python (3.11, `bpy==5.0.1`), one process per shot. The CLI `studio film` ties the stages together and returns the same dict as `produce_script`.

**Tech Stack:** Python 3.13 (studio), Python 3.11 + bpy 5.0.1 (Blender), Mesa software EGL, ffmpeg, Kokoro TTS (existing), faster-whisper (new, optional), Pillow, numpy, pydantic, pytest.

**Spec:** `docs/superpowers/specs/2026-12-14-blocky-cinematic-pipeline-design.md`

## Global Constraints

- Output: 1080x1920, 9:16, 30 fps, H.264 High CRF 18, AAC 192k; duration 60–90 s per part.
- Render: Eevee (`BLENDER_EEVEE`) only; 720x1280 internal; animation at 15 fps, every frame held twice; Lanczos upscale.
- Shot length 0.6–3.5 s; 1–4 shots per narration line; frames snapped to 1/15 s.
- Subtitles: one word at a time, bold white, black outline, centred at 58% of frame height; emphasis words in accent colour, 115% size.
- Loudness −14 ± 1.5 LUFS, true peak ≤ −1 dBTP.
- Audio: only procedural music/SFX (`render/audio.py`) and Kokoro narration. No downloaded audio, textures or models.
- No Roblox name, logo or assets in frames, titles or code identifiers shown to viewers.
- Every character, set, mesh and face is built from its spec only (deterministic, seeded by spec hash).
- Blender venv Python path: env `STUDIO_BLENDER_PY` (default `<data_dir>/blender-venv/bin/python`).
- One background job ≤ 2 h: `studio film --max-seconds` stops cleanly between shots.
- `CharacterSpec` changes are additive only; existing tests must keep passing.
- Commits end with the session's Co-Authored-By / Claude-Session trailer; no model IDs in commit text.

## Review Focus

1. **Narration overruns its shots.** A line longer than `len(shots) × 3.5 s` is rejected at timing, naming the line index, before any render starts. Test is in Task 3.
2. **Narration total outside 60–90 s after TTS.** `studio film` fails before rendering, with the measured length. Test is in Task 13.
3. **Shot references an unknown character or set id, or part ≥ 2 changes the series cast.** `FilmScript` validation rejects it with the id named. Tests are in Tasks 1 and 2.
4. **Blender crashes or times out on one shot.** That shot is recorded as failed, the other shots continue, no video is exported, and a re-run retries only that shot. Test is in Task 10.
5. **Container restart mid-shot leaves partial frames without `done.json`.** The shot is fully re-rendered, never assembled from partial frames. Test is in Task 10.

---

### Task 1: Film script models

**Files:**
- Create: `tiktok_studio/studio/film/__init__.py` (empty), `tiktok_studio/studio/film/models.py`
- Modify: `tiktok_studio/studio/models.py` (`CharacterSpec` additive fields)
- Test: `tiktok_studio/tests/test_film_models.py`

**Interfaces:**
- Produces:
  - `ShotType = Literal["wide","medium","close","extreme_close","over_shoulder","low_angle","aerial","pov","insert"]`
  - `CameraMove = Literal["hold","push_in","pull_out","dolly","orbit","track","tilt_reveal","crash_zoom","shake"]`
  - `LightingPreset = Literal["night_blue","warm_interior","lab_white","alarm_red","golden_hour","horror_dark","portal_glow"]`
  - `Effect = Literal["fog","light_pillars","portal","glowing_eyes","sparks","smoke","explosion","shake"]`
  - `FilmAction = Literal["idle","walk","run","talk","point","look_around","recoil","fall","sleep","type","carried"]`
  - `FilmExpression = Literal["neutral","happy","scared","shocked","angry","sad","sleeping","glowing"]`
  - `class CharInShot(BaseModel): name: str; action: FilmAction="idle"; expression: FilmExpression="neutral"; look_at: str = ""`
  - `class CameraSpec(BaseModel): type: ShotType="medium"; move: CameraMove="push_in"; subject: str = ""` (subject = character name or prop id; "" = set centre)
  - `class Shot(BaseModel): set: str; characters: list[CharInShot]=[]; camera: CameraSpec; lighting: LightingPreset; effects: list[Effect]=[]; beat: Literal["","hold","reveal","slow_mo"]=""; monster: str = ""`
  - `class Line(BaseModel): narration: str; shots: list[Shot] (1–4); emphasis: list[str]=[]; sfx: list[str]=[]`
  - `class FilmSet(BaseModel): id: str; kind: Literal["bedroom","apartment","corridor","lab","control_room","silo","street","town_night","plain"]; palette: list[str]=[] (hex); props: list[str]=[]`
  - `class Monster(BaseModel): id: str; kind: Literal["giant","crawler","shadow","eyes"]; color: str="#3a2a20"; glow: str="#ffb020"; scale: float=1.0`
  - `class FilmScript(BaseModel): title; series_id: str=""; part: int=1; parts: int=1; hook: str; cast: list[CharacterSpec]; sets: list[FilmSet]; monsters: list[Monster]=[]; lines: list[Line]; caption: str; hashtags: list[str]; music_mood: str="mysterious"`
- `CharacterSpec` gains optional `shirt: str=""`, `pants: str=""`, `shoes: str=""`, `head: Literal["block","round"]="block"`; `accessory` Literal gains `"lab_coat","hard_hat","backpack"`; `hair_style` gains `"cap"`.

- [ ] **Step 1: Write failing tests**
```python
def test_valid_script_roundtrips(): s = FilmScript.model_validate(SAMPLE); assert s.lines[0].shots[0].camera.type == "wide"
def test_unknown_set_rejected(): bad = deep(SAMPLE); bad["lines"][0]["shots"][0]["set"] = "nope"; with pytest.raises(ValidationError, match="nope"): FilmScript.model_validate(bad)
def test_unknown_character_rejected(): ...match="Ghost"
def test_unknown_monster_rejected(): ...
def test_shot_count_bounds(): 0 shots and 5 shots both raise
def test_parts_bounds(): part > parts raises
def test_old_characterspec_still_valid(): CharacterSpec(name="A", accessory="glasses", hair_style="bun")
```
`SAMPLE` is a module-level dict fixture: 2 cast, 2 sets (bedroom, lab), 1 monster, 3 lines.
- [ ] **Step 2: Run** `cd tiktok_studio && python -m pytest tests/test_film_models.py -q`. Expected: FAIL (import error).
- [ ] **Step 3: Implement** the models plus a `model_validator(mode="after")` on `FilmScript` that checks every shot's set, characters, `look_at`, `camera.subject` and `monster` against the defined ids, and raises with the bad id in the message.
- [ ] **Step 4: Run** the new tests plus `python -m pytest tests -q`. Expected: all PASS.
- [ ] **Step 5: Commit** `feat(film): film script models`

### Task 2: Series cast store

**Files:**
- Create: `tiktok_studio/studio/film/series.py`
- Modify: `tiktok_studio/studio/db.py` (schema: `CREATE TABLE IF NOT EXISTS series_casts (series_id TEXT PRIMARY KEY, cast TEXT NOT NULL, sets TEXT NOT NULL, created_at REAL NOT NULL)`)
- Test: `tiktok_studio/tests/test_film_series.py`

**Interfaces:**
- Consumes: `FilmScript` (Task 1), `DB` (`studio/db.py`).
- Produces: `lock_series(db, script: FilmScript) -> FilmScript`. Behaviour:
  - Scripts with `series_id == ""` pass through unchanged.
  - Part 1 stores its cast and sets.
  - Part ≥ 2 must have a stored row. Its cast specs must equal the stored ones by name, and its sets must be a superset of the stored sets. Otherwise it raises `ValueError("series <id>: cast changed: <name>")`.
  - Returns the script with stored specs substituted.

- [ ] **Step 1: Failing tests:** part 1 stores; part 2 with identical cast passes; part 2 recolouring a shirt raises a `ValueError` naming the character; part 2 with no stored part 1 raises; no series id is a no-op.
- [ ] **Step 2: Run.** Expected FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run.** Expected PASS.
- [ ] **Step 5: Commit** `feat(film): lock series cast across parts`

### Task 3: Shot timing

**Files:** Create `tiktok_studio/studio/film/timing.py`; Test `tiktok_studio/tests/test_film_timing.py`

**Interfaces:**
- Consumes: `Line` (Task 1).
- Produces:
  - `@dataclass ShotTime: line: int; shot: int; start: float; end: float; frames: int`, where `frames = round((end-start)*15)`.
  - `plan_shots(lines: list[Line], spans: list[tuple[float,float]], fps: int = 15) -> list[ShotTime]`, where `spans` are each line's (start, end) audio seconds.

- [ ] **Step 1: Failing tests:**
```python
def test_shots_tile_the_line_exactly(): times = plan_shots([line(3 shots)], [(0.0, 4.5)]); assert times[0].start == 0 and times[-1].end == 4.5 and all(a.end == b.start for a, b in zip(times, times[1:]))
def test_frames_snap_to_15fps(): all(abs(t.frames/15 - (t.end-t.start)) < 1e-9 for t in times)
def test_clamp_min_merges_short_shots(): 4 shots on a 1.2 s line -> every shot >= 0.6 s (extra shots dropped, keeping the first ones)
def test_overrun_rejected(): line with 1 shot on a 5 s span -> ValueError(match="line 0")
def test_gaps_between_lines_go_to_previous_shot(): spans [(0,2),(2.3,4)] -> shot of line 0 ends at 2.3
```
- [ ] **Step 2: Run.** FAIL.
- [ ] **Step 3: Implement.** Split the span equally. Merge shots under 0.6 s by dropping trailing shots. Raise if any shot is over 3.5 s. Snap boundaries to 1/15 s, then fix the last shot so the total is exact. Silence between lines extends the previous shot.
- [ ] **Step 4: Run.** PASS.
- [ ] **Step 5: Commit** `feat(film): shot timing from narration spans`

### Task 4: Word alignment

**Files:** Create `tiktok_studio/studio/film/align.py`; Test `tiktok_studio/tests/test_film_align.py`; Modify `tiktok_studio/pyproject.toml` (optional extra `film = ["faster-whisper>=1.0"]`)

**Interfaces:**
- Consumes: `estimate_word_times(text, audio)` from `studio/integrations/tts.py`, `read_wav` from `render/audio.py`.
- Produces: `align_words(wav: Path, text: str) -> list[dict]` with `[{"word","start","end"}]` relative to the wav start. It uses faster-whisper `base.en` (cpu, int8, `word_timestamps=True`), then maps recognised words onto the script's words in order, with fuzzy matching via `difflib`. It falls back to `estimate_word_times` when faster-whisper is not importable or matches fewer than 60% of words. The returned words are always exactly the script's words.

- [ ] **Step 1: Failing tests:** with faster-whisper monkeypatched away, the result equals `estimate_word_times`. With a fake model returning mis-cased or punctuated words, the output words equal the script tokens and the times are monotonic.
- [ ] **Step 2–4:** Run (FAIL), implement, run (PASS).
- [ ] **Step 5: Commit** `feat(film): word alignment with whisper fallback`

### Task 5: Face textures

**Files:** Create `tiktok_studio/studio/film/faces.py`; Test `tiktok_studio/tests/test_film_faces.py`

**Interfaces:**
- Produces:
  - `face_png(spec: CharacterSpec, expression: FilmExpression, mouth_open: bool, out: Path, size: int = 512) -> Path`. It draws a transparent PNG (eyes, brows, mouth, glasses if the accessory is glasses), uses `spec.eye` for the eye colour, and is deterministic.
  - `face_set(spec, out_dir) -> dict[str, Path]` for all expressions × mouth states, with keys `"<expr>"` and `"<expr>_open"`.

- [ ] **Step 1: Failing tests:** the same inputs give the same bytes; different expressions give different images; `glowing` has bright eye pixels (≥ 240 luminance); the background is transparent (alpha 0 at the corners).
- [ ] **Step 2–4:** Run, implement, run.
- [ ] **Step 5: Commit** `feat(film): painted face textures`

### Task 6: Blender environment and shot runner

**Files:** Create `tiktok_studio/studio/film/blender_env.py`, `tiktok_studio/studio/film/blender/__init__.py`, `tiktok_studio/studio/film/blender/build_shot.py` (minimal: empty set, camera, one light, renders N frames); Modify `tiktok_studio/install.sh`; Test `tiktok_studio/tests/test_film_blender.py`

**Interfaces:**
- Produces:
  - `blender_python(settings) -> Path | None`: env `STUDIO_BLENDER_PY`, else `settings.data_dir/"blender-venv/bin/python"`. Returns None if it is missing or `import bpy` fails.
  - `run_shot(settings, shot_job: dict, out_dir: Path, timeout: float = 1800) -> dict`. It writes `out_dir/job.json` and runs `<py> -m studio.film.blender.build_shot out_dir/job.json` with `PYTHONPATH` set to the repo package. It returns `{"ok": bool, "frames": int, "seconds": float, "error": str}` and never raises on a Blender crash or timeout.
  - The `shot_job` keys are fixed: `shot` (Shot dict), `cast` (list of CharacterSpec dict), `sets` (list of FilmSet dict), `monsters`, `faces_dir`, `frames`, `width`, `height`, `seed`, `samples` (default 16).
  - `build_shot.py` exits 0 only after writing `f_0001.png…f_NNNN.png`.
- `install.sh` additions:
  - `python3.11 -m venv "$DATA/blender-venv" && "$DATA/blender-venv/bin/pip" install bpy==5.0.1`
  - `apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri`

- [ ] **Step 1: Failing tests:** marked `@pytest.mark.skipif(blender_python(...) is None)`. `run_shot` of a 2-frame 180x320 empty-set job gives `ok` and 2 non-black PNGs. A job with an invalid set kind gives `ok False` and a non-empty `error`. A timeout of 0.01 gives `ok False` and "timeout" in the error.
- [ ] **Step 2–4:** Run, implement, run. Set `STUDIO_BLENDER_PY` to the venv made during the spike, or create it per `install.sh`.
- [ ] **Step 5: Commit** `feat(film): blender shot runner`

### Task 7: Character rig and animation (Blender)

**Files:** Create `tiktok_studio/studio/film/blender/rig.py`; Modify `build_shot.py`; Test in `tests/test_film_blender.py`

**Interfaces:**
- Produces (inside bpy):
  - `build_character(spec: dict, faces: dict[str,str], seed: int) -> bpy.types.Object` (root empty). Parts are bevelled boxes (head 0.66, torso 1.0×0.5×1.0, arms and legs 0.48 wide), parented with pivots at the neck, shoulders and hips. The hair or accessory mesh comes from `hair_style`/`accessory`. The face is an image-texture plane on the head front.
  - `animate(root, action: str, frames: int, path: tuple[tuple[float,float,float], tuple[float,float,float]] | None)`: keyframes for each of the 11 `FilmAction`s.
  - `set_expression(root, faces, expr, mouth_open_frames: list[int])`: swaps the face texture image per frame.
  - `mesh_signature(root) -> str`: sha1 of vertex counts, materials and colours.

- [ ] **Step 1: Failing tests:** the same spec built twice in separate runs gives an identical `mesh_signature`, reported by `build_shot` in its result JSON. A `walk` shot of 4 frames shows the character's legs in different positions (the frames differ).
- [ ] **Step 2–4:** Run, implement, run.
- [ ] **Step 5: Commit** `feat(film): blocky character rig and actions`

### Task 8: Camera, lighting and effects (Blender)

**Files:** Create `tiktok_studio/studio/film/blender/camera.py`, `lighting.py`, `effects.py`; Modify `build_shot.py`; Test in `tests/test_film_blender.py`

**Interfaces:**
- `place_camera(cam_spec: dict, subject_bbox, set_bbox, frames: int)`: auto-frames by shot type, then keyframes the move with Bezier easing. In close and extreme-close shots, faces stay outside 50–66% of the frame height.
- `apply_lighting(preset: str, set_bbox)`: key, fill and rim lights, world colour, fog density and bloom per preset.
- `add_effect(name: str, frames: int, anchor)`: one function per `Effect`.

- [ ] **Step 1: Failing tests:**
  - Every `ShotType` × `hold` renders a non-black frame.
  - In a `close` shot, the face plane's projected centre lies outside 0.50–0.66 of the frame height. `build_shot` reports `face_y` in its result.
  - `push_in` frame 1 ≠ frame 4.
  - Each lighting preset changes the mean frame colour against `lab_white`.
- [ ] **Step 2–4:** Run, implement, run.
- [ ] **Step 5: Commit** `feat(film): camera framing, lighting presets, effects`

### Task 9: Sets, props and monsters (Blender)

**Files:** Create `tiktok_studio/studio/film/blender/sets.py`, `props.py`, `materials.py`, `monsters.py`; Modify `build_shot.py`; Test in `tests/test_film_blender.py`

**Interfaces:**
- `build_set(film_set: dict, seed: int) -> bbox`: one builder per kind for all 9 kinds.
- `build_prop(name: str, loc)`: props include bed, lamp, desk, console, pipes, lockers, cabinet, window, door, streetlight, house, tower_block, silo_ring and crate.
- `material(kind: str, color: str)`: procedural brick, tile, wood, concrete, metal, fabric and glow (shader nodes only).
- `build_monster(spec: dict) -> root`: box-language giant, crawler, shadow and eyes; emission cracks use `glow`.

- [ ] **Step 1: Failing tests:** each set kind renders 1 frame at 180x320, non-black, and with at least 10 objects in the scene (reported count). Each monster kind renders with emission pixels present.
- [ ] **Step 2–4:** Run, implement, run.
- [ ] **Step 5: Commit** `feat(film): set kit, props, materials, monsters`

### Task 10: Render driver with resume

**Files:** Create `tiktok_studio/studio/film/driver.py`; Test `tiktok_studio/tests/test_film_driver.py`

**Interfaces:**
- Consumes: `run_shot` (Task 6), `ShotTime` (Task 3), `face_set` (Task 5).
- Produces:
  - `shot_key(job: dict) -> str`: sha1 of the canonical job JSON plus `LIBRARY_VERSION`.
  - `render_shots(settings, jobs: list[dict], clips_dir: Path, work_dir: Path, deadline: float | None, runner=run_shot) -> dict` returning `{"done": [...keys], "failed": {key: error}, "pending": [...keys], "new_clips": [Path]}`.
  - Per job:
    1. If `clips_dir/<key>.mp4` exists, it is done.
    2. Otherwise, wipe `work_dir/<key>/` and run.
    3. On `ok` with the expected frame count, encode the frames to `clips_dir/<key>.mp4` (720x1280, 15 fps, libx264 CRF 12, yuv420p) and write `clips_dir/<key>.json` with the spec hash and mesh signatures.
    4. Stop starting new shots once `time.time() > deadline`.
  - `runner` is injectable for tests.

- [ ] **Step 1: Failing tests (fake runner writes solid PNGs):**
  - All jobs produce clips.
  - A second call with the same jobs renders nothing (`runner` is not called).
  - A runner failing job 2 gives job 2 in `failed`, jobs 1 and 3 done, and a re-run calls the runner only for job 2.
  - A partial `work_dir/<key>/` with 1 of 4 frames and no clip is re-rendered from empty, so the work dir holds only the new frames.
  - A deadline already passed gives everything `pending` and the runner is not called.
- [ ] **Step 2–4:** Run, implement, run.
- [ ] **Step 5: Commit** `feat(film): resumable shot render driver`

### Task 11: Audio mix

**Files:** Modify `tiktok_studio/studio/render/audio.py` (new `sfx` kinds: footsteps, door, machine_hum, explosion, growl, impact, whoosh, drone; existing kinds unchanged); Create `tiktok_studio/studio/film/audio.py`; Test `tiktok_studio/tests/test_film_audio.py`

**Interfaces:**
- `film_mix(voice: list[tuple[float, Path]], cues: list[tuple[float, str]], mood: str, seconds: float, seed: int, out: Path) -> Path`. It uses `generate_music` and `mix_track`, then ffmpeg `loudnorm=I=-14:TP=-1.5:LRA=11` (two-pass) to `out` (wav, 48 kHz).
- Cue times: a line's `sfx` list is spread over its shots' start times. A whoosh is added on every set change.

- [ ] **Step 1: Failing tests:** each new sfx kind returns a non-empty, non-silent array, and `sfx("pop")` is unchanged (same hash as before). The `film_mix` output measures −14 ± 1.5 LUFS using `qa.loudness`.
- [ ] **Step 2–4:** Run, implement, run.
- [ ] **Step 5: Commit** `feat(film): sfx kinds and loudness-normalised mix`

### Task 12: Assembly and subtitles

**Files:** Create `tiktok_studio/studio/film/assemble.py`; Test `tiktok_studio/tests/test_film_assemble.py`

**Interfaces:**
- `subtitles_ass(words: list[dict], emphasis: set[str], out: Path, w=1080, h=1920) -> Path`: one dialogue event per word, bold white, 6 px black outline, `\an5` at x=540, y=round(0.58*1920), font size 96, emphasis words in `&H0033CCFF&` at 110 px.
- `assemble(clips: list[Path], audio: Path, ass: Path, out: Path) -> Path`: concat demuxer, then `fps=30` (duplicates each 15 fps frame), `scale=1080:1920:flags=lanczos`, `ass=`, then H.264 High CRF 18, AAC 192k, `-shortest` guarded so the video length equals the audio length ± 1 frame.

- [ ] **Step 1: Failing tests (solid-colour clips, sine audio):** the output is 1080x1920, 30 fps, and its duration matches the audio within 0.05 s. The ASS file has one event per word with times equal to the input. A white subtitle pixel appears near y = 1114 at a word's midpoint frame.
- [ ] **Step 2–4:** Run, implement, run.
- [ ] **Step 5: Commit** `feat(film): assembly, upscale and one-word subtitles`

### Task 13: Film QA

**Files:** Create `tiktok_studio/studio/film/qa.py`; Test `tiktok_studio/tests/test_film_qa.py`

**Interfaces:**
- Consumes: `ffprobe`, `loudness`, `detect` from `studio/agents/qa.py`.
- Produces: `check_film(video: Path, script: FilmScript, words: list[dict], render: dict, audio_seconds: float) -> dict` with `{"passed": bool, "checks": [{"name","ok","detail"}]}`. The checks:

  | Check | Passes when |
  |---|---|
  | `format` | 1080x1920, 30 fps |
  | `duration` | 60–90 s |
  | `shots_complete` | no failed or pending shots |
  | `black` | blackdetect finds no black stretch ≥ 0.3 s |
  | `freeze` | freezedetect finds no freeze ≥ 3.6 s |
  | `av_sync` | audio and video lengths are within 0.1 s |
  | `subs_in_span` | every word falls inside the narration span |
  | `loudness` | −14 ± 1.5 LUFS |
  | `peak` | true peak ≤ −1 dBTP |
  | `cast_consistent` | each character has one mesh signature across all shot JSONs |

  It also writes a contact sheet `contact.png` (4x4 tiles) next to the video.
- Also `narration_length_ok(seconds) -> bool` (60 ≤ s ≤ 90), used before rendering (Review Focus 2).

- [ ] **Step 1: Failing tests:** a good synthetic video passes. A synthetic black second fails `black`. Two signatures for one name fail `cast_consistent`. 59 s fails `duration`.
- [ ] **Step 2–4:** Run, implement, run.
- [ ] **Step 5: Commit** `feat(film): pre-export QA`

### Task 14: `studio film` command (end to end)

**Files:** Create `tiktok_studio/studio/film/pipeline.py`; Modify `tiktok_studio/studio/cli.py` (subcommand `film`); Test `tiktok_studio/tests/test_film_pipeline.py`

**Interfaces:**
- `produce_film(ctx, orch, acct: int, script_path: str, clips_dir: Path, max_seconds: float | None, resume: int | None = None, runner=run_shot) -> dict`. In order:
  1. Validate the script and call `lock_series`.
  2. Create the concept and project rows the same way `produce_script` does (`format="blocky_film"`).
  3. Run TTS per line via `TTS.synth`.
  4. Align the words.
  5. Check `narration_length_ok` and fail early if it doesn't pass.
  6. Plan the shots, build the jobs and call `render_shots`.
  7. If shots are still pending, return `status: "partial"` with `project_id` and `new_clips`.
  8. Otherwise, mix the audio, assemble, run QA, write a thumbnail (a frame from the middle of the hook shot) and update the project row.
  9. Return the `produce_script` dict plus `status`, `new_clips`, `part`, `parts`, `series_id`.
- CLI: `studio film <script.json> [--clips-dir DIR] [--max-seconds N] [--resume PROJECT_ID]`. It prints JSON.

- [ ] **Step 1: Failing tests (fake runner, Kokoro mocked to a fixed-length sine, a 62 s script):**
  - Status `done`, the video passes QA, and the dict has `video`, `thumb` and `qa_passed=True`.
  - With `max_seconds=0.0` the status is `partial` and the runner is never called. Resume with the same project id gives `done`.
  - A 40 s script fails with "narration 40.0 s outside 60–90 s" and the runner is never called.
- [ ] **Step 2–4:** Run, implement, run. Then run `python -m pytest tests -q` and expect all to pass.
- [ ] **Step 5: Commit** `feat(film): studio film command`

### Task 15: Real benchmark and tuning

**Files:** Create `tiktok_studio/examples/film_smoke.json` (an original 62 s two-character story covering 4 set kinds and 1 monster); Modify `tiktok_studio/PROGRESS.md`, and Eevee defaults in `build_shot.py` if needed.

- [ ] **Step 1:** Run `studio film examples/film_smoke.json --max-seconds 6600` in the background (run_in_background) with real Blender. Record s/frame per shot from the driver log.
- [ ] **Step 2:** If the projected time for 90 s is over 4 h, lower the samples (16→8), volumetric tile size and shadow resolution until it fits. Re-measure. Record the final settings and s/frame in `PROGRESS.md`.
- [ ] **Step 3:** Send the owner the contact sheet and the video, and confirm QA passed.
- [ ] **Step 4:** Run `graphify update .` from the repo root, then commit `chore(film): benchmark, tuned Eevee defaults, progress notes` with `graphify-out/`.

### Task 16: Worker hand-off (owner approval needed)

**Files:** Create `docs/superpowers/plans/2026-12-14-worker-prompt-draft.md`.

- [ ] **Step 1:** Draft the new studio-worker prompt. It writes an original `FilmScript` (60–90 s, or a series split into parts with the cast locked) and runs `studio film`. It uploads `new_clips` to Clip Factory assets, and on the next firing downloads them and runs with `--resume`. When done, it uploads the video with `format: "blocky_film"` and deletes that project's shot clips. For a series: every part except the last ends on a cliffhanger; part 2 onward opens with a 2–3 s "previously" line whose shot copies part 1's key shot, then a fresh hook.
- [ ] **Step 2:** Show the draft to the owner and ask for approval to update the scheduled worker and stop horror renders. Do not change any scheduled task before the owner says yes.
- [ ] **Step 3:** Commit `docs(film): worker prompt draft`.
