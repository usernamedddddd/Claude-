# Story Bible + Cinematic Direction Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Each Clip Factory video gets its own cast, sets, props, shots, SFX and pacing, rendered by the free procedural renderer.

**Architecture:** The `Script` model gains a story bible (`cast`, `sets`) and per-scene direction (`set`, `shot`, `props`, `sfx`).
New render modules draw sets/props (`render/sets.py`) and the character sheet (`render/sheet.py`); `cinematic.py` uses them.
Audio gains new SFX kinds; production schedules them; QA checks continuity, length, hook and flicker.

**Tech Stack:** Python 3, pydantic, Pillow, numpy, FFmpeg. Tests: pytest (`timeout 600 python3 -m pytest -q` in `tiktok_studio/`).

**Spec:** `docs/superpowers/specs/2026-12-03-story-bible-design.md`

## Global Constraints

- Free only: procedural Pillow/numpy/FFmpeg renderer and procedural audio. No paid AI generation.
- Old scripts without `cast`/`sets`/`shot` must render exactly as before.
- Output 1080×1920, H.264, 30 fps (existing encoder).
- Pacing: 45–65 s, 110–160 words, 9–16 scenes; hook line ≤ 12 words; ends on a twist or a question.
- Captions sit inside the TikTok safe area (y 150–1440) below the faces.
- Original fiction only; existing sourcing and Variety rules stay.

## Review Focus

1. Unknown prop, SFX, set kind or shot names written by the worker: dropped or mapped to a default, never a validation crash (Task 1 test).
2. A scene whose `set` id is missing from `sets`: renders with the environment's default set (Task 2 test).
3. A speaker missing from `cast`: gets `cast_spec(name)`, render does not fail (Task 4 test).
4. Close/ots shots with one character only: no crash, no empty frame (Task 2 test renders every shot with one character).
5. Render time: new drawing stays cached per scene; per-frame work small (Task 2 test renders a frame of every set kind at scale 0.2).

---

### Task 1: Story bible models

**Files:** Modify `tiktok_studio/studio/models.py`. Test: `tiktok_studio/tests/test_story_bible.py`.

**Interfaces — Produces:**
- `OutfitType = Literal["tee","hoodie","suit","dress","uniform","jacket"]`; `CharacterSpec` adds `outfit_type: OutfitType = "tee"`, `role: str = ""`, `personality: str = ""`.
- `SetKind` (new indoor kinds + existing set kinds), `Prop`, `Shot = Literal["auto","establishing","wide","medium","close","ots"]`, `Sfx = Literal["footsteps","door","phone","impact","riser","whoosh","silence","boom","pop","ding"]`, `TimeOfDay`.
- `SetSpec(id, kind, wall="", floor="", accent="", time="night", props=[])`.
- `Scene` adds `set=""`, `shot="auto"`, `props=[]`, `sfx=[]`; `Transition` adds `door`, `focus`, `match`.
- `Script` adds `cast: list[CharacterSpec] = []`, `sets: list[SetSpec] = []`.
- Unknown props/sfx are dropped; unknown kind → `"apartment"`; unknown shot → `"auto"`; unknown time → `"night"` (before-validators).

- [ ] Test `test_bible_models_tolerate_unknown_names`: `Scene(narration="a", props=["phone","sword"], sfx=["door","laser"], shot="drone")` → props `["phone"]`, sfx `["door"]`, shot `"auto"`; `SetSpec(id="a", kind="castle_moat")` → kind `"apartment"`; `Script` without bible fields validates.
- [ ] Run, see fail; implement; run, see pass; commit.

### Task 2: Sets, props, shots, lighting, transitions, captions

**Files:** Create `tiktok_studio/studio/render/sets.py`. Modify `render/cinematic.py` (`set_image`, `frame`, `_figure`, `_figures`, `captions`), `render/compositor.py` (`_transition`), `agents/production.py` (`build_plan` passes `extra["sets"]`).

**Interfaces:**
- `sets.draw_set(kind: str, w: int, h: int, k: float, spec: dict, rnd) -> Image.Image` (RGB, at 2x supersample like `_set_base`); `sets.draw_prop(d, img, name, x, y, k, accent)`; `sets.FLOOR` set of indoor kinds; `sets.KINDS` dict kind → default palette.
- `cinematic.set_image(kind, seed, scale, grade=0, spec_json="")`; new kinds route to `sets.draw_set`.
- `cinematic.resolve_set(r, sc) -> tuple[str, dict]`: scene `set` id → (kind, spec) from `r.plan.extra["sets"]`, else `(SETS[environment], {})`.
- `cinematic.CAPTION_Y = 1380` (inside SAFE, below standing faces).
- Shots: `establishing` 0.6× figures, `wide` 0.8×, `medium`/`auto` 1×, `close` 2.1× with feet off-frame and background blur, `ots` listener's blurred back in the foreground + speaker, background blur.
- Rim light in set accent colour; breathing (±2 px); outfit types drawn on the figure; practical glow behind phone/laptop/tv/lamp props.
- Transitions `door` (prev splits open from the centre), `focus` (blur out, blur in), `match` (prev scales 1→1.15 while fading).

- [ ] Test `test_every_set_kind_shot_and_transition_renders`: one scene per set kind × cycling shots/transitions/props, one cast member; each `r.frame(i + 0.5)` has the right size and is not flat (`getextrema` spread > 20).
- [ ] Test `test_missing_set_id_falls_back`: scene `set="nope"` renders.
- [ ] Test `test_captions_inside_safe_area`: `SAFE[1] < CAPTION_Y < SAFE[3]`.
- [ ] Run, see fail; implement; run, see pass; commit.

### Task 3: Character sheet

**Files:** Create `tiktok_studio/studio/render/sheet.py`; modify `agents/production.py` (VideoEditor writes `cast_sheet.png`, asset kind `art`), `cli.py` (`produce_script` returns `cast_sheet`).

**Interfaces:** `sheet.character_sheet(cast: list[CharacterSpec], path) -> Path` — per character: front, three-quarter, 5-expression row, palette swatches, name + role. 1080 wide.

- [ ] Test `test_character_sheet_has_a_row_per_character`: 3 specs → PNG width 1080, height grows with rows.
- [ ] Implement; pass; commit.

### Task 4: Per-story cast + SFX + pacing prompt

**Files:** Modify `agents/creative.py` (`SCRIPT_SYSTEM`, `Scriptwriter._normalise`, `ArtDirector.execute`, new `repair_bible(script)`), `render/audio.py` (`sfx` kinds footsteps, door, phone, impact, riser; `silence` mutes music 1 s in `mix_track`), `agents/production.py` (scene `sfx` events at scene start; `door` transition adds door SFX).

**Interfaces:** `creative.repair_bible(script: Script) -> Script` — adds `cast_spec` for speakers missing from `cast`; adds a default set per environment for scenes with unknown `set`; adds scene props to their set. `ArtDirector` uses `script.cast` (host = first) when present, else the account's recurring characters.

- [ ] Test `test_repair_bible_fills_gaps`: speaker "Stranger" not in cast → cast gets "Stranger"; scene `set="x"` unknown → set created; scene prop added to its set.
- [ ] Test `test_new_sfx_kinds_are_audible`: each new kind has peak > 0.05; `silence` mutes music around its time.
- [ ] Test `test_prompt_states_new_pacing`: `"110-160"` and `"45-65"` in `SCRIPT_SYSTEM`.
- [ ] Implement; pass; commit.

### Task 5: QA

**Files:** Modify `agents/qa.py`.

- Blocking `Story bible continuity` (speakers in cast, sets exist, props in set) — only when the script has a bible.
- Non-blocking `Length 45-65s`, `Hook in first scene` ≤ 12 words, `No flicker` (6 fps grey 54×96 decode; > 3 jumps of mean luma > 60 per 10 s fails).

- [ ] Test `test_qa_flags_broken_bible`: QA on a script with an unknown speaker in a bible fails `Story bible continuity`.
- [ ] Implement; pass; commit.

### Task 6: Ops

- [ ] Update the render worker trigger prompt: story bible fields, 45–65 s pacing, auto-approve 30–90 s, repair-and-rerun once on a failed fixable check, upload `cast_sheet`.
- [ ] Update Clip Factory RULES/SCHEMA text and republish.
- [ ] `graphify update .`, full test run, commit, push.
