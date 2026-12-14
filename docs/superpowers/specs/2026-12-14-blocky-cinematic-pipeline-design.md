# Blocky cinematic story pipeline — design

Date: 2026-12-14. Status: draft for owner approval.

## Intent

The owner is switching the "After The Door" channel (TikTok @afterthedoor, YouTube Shorts) from horror
slideshow Shorts to 60–90 s 3D animated story films in a blocky, Roblox-like style. The goal is
engagement: fast, film-like shorts with a hook in the first 3 seconds, made for free on this machine.
Input is a story idea; output is a finished, QA-checked 1080x1920 MP4 plus title, description and hashtags,
handed to the existing Clip Factory → Buffer auto-publisher.

Reference: a 96.7 s TikTok from @larpniverse (576x1024, 30 fps), analysed on Dec 14.
- Look: blocky characters with painted 2D faces (eyes, mouth, brows, glasses), clean softly lit sets
  (town at night, brick apartment block, bedroom, underground silo, lab control panel, corridor),
  big set pieces (giant lava-cracked monster, light pillars, glowing eyes).
- Pacing: about 100 cuts in 97 s, so roughly one shot per second; most shots are a short held view with a
  slow camera move, not long animation.
- Subtitles: one word at a time, bold white, black outline, centred about 58% down the frame.
- Audio: narration over music, mean −17.6 dB.

## Goals

- Story idea → finished video with no manual steps, repeatable without rebuilding anything.
- Visual quality at or above the reference: lit 3D sets, fog and volumetric light, rigged blocky characters,
  expressive faces, varied camera work.
- Every narration line has a matching shot: the visuals show what the narrator says.
- Characters stay identical across shots and across episodes of a series.
- Modular stages, so any one (TTS, renderer, story writer) can be swapped.
- Free: local tools only, no paid AI.

## Non-goals

- Using Roblox itself, Roblox Studio, Roblox assets, logos or the Roblox name in the video.
- Copying the reference creator's stories, characters, sets or frames. Style only.
- Lip sync beyond simple mouth flaps on stressed words (the reference doesn't lip sync).
- Physics simulation (destruction uses keyframed or scripted pieces).
- Instagram/Facebook posting (the auto-publisher already handles extra channels if connected).

## Anti-goals (failure even if it technically works)

- Looks like gameplay capture: static camera, flat lighting, one angle.
- Characters change face, colours or proportions between shots.
- Narration describes something the frame doesn't show.
- A render dies at hour 3 and starts again from zero.
- Ships a video with black frames, missing shots, desynced subtitles or clipped audio.
- Stories end without resolving (unless it's a declared multi-part series), or feel like filler.

## Constraints

- Machine: 4 CPU cores, 15 GB RAM, no GPU. Cloud container is reclaimed after inactivity; one background
  job may run at most 2 hours.
- Renderer: Blender 5.0.1 as the `bpy` Python module in a Python 3.11 venv (PyPI); Eevee through Mesa
  software EGL (`libegl1 libegl-mesa0 libgl1-mesa-dri`). Measured: 18 s/frame at 1080x1920, 16 samples,
  with volumetrics. Cycles was 67 s/frame and is not used.
- Render budget (owner's choice): 3–4 hours per video. Achieved by rendering at 720x1280 and upscaling
  to 1080x1920, and animating at 15 fps with every frame held twice for 30 fps output. These are estimates
  until stage-2 benchmarks confirm them.
- Audio: only original or properly licensed sound. Music and SFX stay procedural (existing
  `render/audio.py`); narration is Kokoro (local, free, existing `integrations/tts.py`).
- Content: original fiction only, labelled as fiction; `isAiGenerated` true on every post.
- Free tier only. No model IDs in commits.

## Approaches

| | Approach | Trade-off | Decision |
|---|---|---|---|
| A | New Blender pipeline: shot list → bpy scene builder from a code-built asset library → Eevee per shot (resumable) → existing voice/captions/mix/QA/publish | Most new code (the asset library); highest quality ceiling | **Chosen by owner** |
| B | Feed the existing slideshow render plan into Blender | Less rework, but the plan has no camera moves, animation or shot direction; caps quality well below the reference | Rejected |
| C | AI video generation (Higgsfield) per shot | Costs credits (breaks free tier); poor character consistency | Rejected |

## Decided by the owner

- Approach A; Blender Eevee on CPU; 720p render + upscale; 15 fps on twos; about 3–4 h per video.
- Videos are capped at 60–90 s, so renders stay within 3–4 h at full quality (the reference is 97 s).
- Multi-part stories: a story that needs more than 90 s is split into parts of 60–90 s each
  (`part`/`parts`, `seriesId` as today). Every part except the last ends on a cliffhanger; the last
  part resolves the story. All parts share the series cast and sets. Part 2+ opens with a 2–3 s
  "previously" recap shot reusing part 1's key shot spec, then a fresh hook. The auto-publisher's existing
  series rules post parts in order.
- This replaces the horror pipeline: horror renders stop; new videos go to Clip Factory and the same
  channels. Horror videos already scheduled in Buffer still go out. (Stated as the builder's reading of
  "switch"; owner may correct.)

## Design

### Pipeline stages (each writes a checkpoint file; each can be re-run alone)

```
idea ─▶ 1 story ─▶ 2 film script (shots) ─▶ 3 voice + word times ─▶ 4 shot timing
     ─▶ 5 build + render shots (Blender, resumable) ─▶ 6 upscale + assemble ─▶ 7 subtitles
     ─▶ 8 music + SFX + mix ─▶ 9 QA ─▶ 10 export + metadata ─▶ Clip Factory
```

1. **Story** — the worker session (Claude in the scheduled studio worker, as today) writes an original story
   with hook, setup, rising tension, visual events, twist, climax, ending. Same rules as now: fiction,
   resolved ending unless `parts > 1`.
2. **Film script** — a new `FilmScript` model (pydantic, validated at the trust boundary like `Script`):
   - `cast`: `CharacterSpec`s extended with blocky-rig fields (see Characters).
   - `sets`: ids → set kind + palette + time of day + props.
   - `lines`: one per narration sentence, each with `narration`, `subtitle_emphasis` words, `sfx` cues and
     1–4 `shots`. A shot has `set`, `characters` with `action` and `expression`, `camera`
     (shot type + move), `lighting` preset, `effects`, and an optional `beat` (hold, reveal, slow-mo).
   Shot durations are not authored; stage 4 derives them from the voice timing.
3. **Voice** — existing `TTS` (Kokoro) per line, one consistent narrator voice per series; word times
   from Kokoro, with `estimate_word_times` as fallback.
4. **Shot timing** — split each line's audio span across its shots, weighted toward the shot carrying
   the line's key nouns; clamp each shot to 0.6–3.5 s; snap to 15 fps frames.
5. **Build + render** — one Blender process per shot (isolation: a crash loses one shot). The builder
   assembles the set, places and animates characters, sets camera and lights, adds effects, renders PNG
   frames at 720x1280 / 15 fps to `shots/<n>/`. A shot is done when its frame count matches and a
   `done.json` (hash of its shot spec + library version) exists; a re-run skips done shots and redoes a
   shot whose spec changed. A driver runs shots in background jobs under 2 h each and resumes after a
   container restart.
6. **Assemble** — ffmpeg: each shot's frames → 30 fps by holding each frame twice → Lanczos upscale to
   1080x1920 → concatenate with hard cuts (the reference cuts hard; a whoosh SFX covers big jumps).
7. **Subtitles** — one word at a time from word timings, bold white with black outline, centred at 58%
   height, emphasis words in accent colour and slightly larger; burned in by the existing caption drawer
   (adapted) or ASS subtitles via ffmpeg. The shot builder keeps faces out of the 50–66% height band in
   close-ups, so subtitles never cover them.
8. **Audio** — existing `generate_music(mood)` and `sfx(kind)` plus new kinds (footsteps, door, machine
   hum, explosion, creature growl, impact, whoosh, drone); `mix_track` with ducking under narration;
   loudness normalised to −14 LUFS for TikTok.
9. **QA** — before export, all must pass, else the video is marked failed with the reasons:
   1080x1920, 9:16, 30 fps; duration 60–90 s (owner cap, keeps renders within 3–4 h); every shot rendered with the expected frame count;
   no black or frozen frames beyond intended holds (ffmpeg blackdetect/freezedetect); audio and video
   lengths within 0.1 s; every subtitle word inside the narration time span; loudness −14 ± 1.5 LUFS,
   true peak ≤ −1 dB; character consistency (each character's spec hash identical in every shot that uses
   it); a contact sheet saved for the owner's review.
10. **Export** — H.264 High, CRF 18, AAC 192k, plus thumbnail, title, description, hashtags (existing
    caption/hashtag fields). Output goes through the existing `produce_script` hand-off so the worker uploads
    it to Clip Factory as today.

### Characters

- One rig, built in code once per run and cached as a `.blend` library: head, torso, two arms,
  two legs as bevelled boxes, pivots at shoulders and hips, Roblox-like proportions.
- Identity from `CharacterSpec` plus new fields: head shape, hair mesh (from a small library: short,
  bun, spiky, curly, cap, bald), clothing colours for shirt, pants and shoes, accessory (glasses, lab coat,
  hard hat, backpack).
- Faces are 2D textures drawn with Pillow (matches the reference): eyes, brows, mouth per
  expression (neutral, happy, scared, shocked, angry, sad, sleeping, glowing-eyes). Swapping the face
  texture changes the expression; the mouth flaps on stressed words.
- Actions are a small keyframe library: idle, walk, run, talk, point, look around, recoil, fall,
  sleep, type at console, carried. Head tracking: the head turns toward a target.
- Consistency: a character's mesh, colours and face set are built only from its spec. QA hashes the spec
  per shot.
- Monsters and creatures: a separate parametric library (giant, crawler, shadow figure, glowing-eyed
  thing), built from the same box language plus emission cracks.

### Sets and props

- Parts-based procedural sets: room shells (walls, floor, ceiling, door and window cut-outs), furniture
  and props kits (bed, lamp, desk, console with blinking buttons, pipes, lockers, cabinets), and exteriors
  (street, houses, apartment block, town grid, desert or plain, facility exterior).
- At least these kinds for the first release: bedroom, apartment, corridor, lab, control room, silo shaft,
  street, town at night, open plain. More get added as stories need them.
- Materials: simple procedural textures (brick, tile, wood, concrete, metal) via Blender shader nodes,
  so there are no external texture downloads.

### Camera and lighting

- Shot types: wide establishing, medium, close-up, extreme close-up, over-the-shoulder, low-angle
  (monster), high or aerial, first-person, insert (an object).
- Moves: static-hold, slow push-in, pull-out, dolly side, orbit, tracking (follow a character), tilt-up
  reveal, crash zoom, shake. Eased with Bezier keyframes.
- The builder places the camera from the shot type and its subjects' bounding boxes (auto-framing), so the
  script names intent, not coordinates.
- Lighting presets: night-blue, warm-interior, lab-white, alarm-red, golden-hour, horror-dark, portal-glow;
  each sets key, fill and rim lights, world colour, fog density and bloom. Effects: volumetric fog,
  light pillars, portals, glowing eyes, sparks, smoke, explosions (scaled spheres plus emission plus debris
  boxes), screen shake.

### Module layout

```
tiktok_studio/studio/film/
  models.py      FilmScript, Line, Shot, CameraSpec, extended character fields
  timing.py      stage 4
  faces.py       Pillow face textures
  driver.py      stages 5–10 orchestration, resume, background job split
  assemble.py    ffmpeg assemble, upscale, subtitles, mux
  qa.py          film QA checks
  blender/       runs inside bpy only (Python 3.11 venv)
    build_shot.py  entry: shot JSON → frames
    rig.py, sets.py, props.py, monsters.py, camera.py, lighting.py, effects.py
```

CLI: `studio film <film_script.json>` runs the whole pipeline (resumable);
`studio film-shot <project> <n>` re-renders one shot. The Blender venv path comes from settings
(`STUDIO_BLENDER_PY`). The machine setup (venv, `bpy==5.0.1`, Mesa EGL packages) is added to `install.sh`
and the cloud environment setup script.

### Testing

- Unit tests (normal venv, no Blender): FilmScript validation, timing split and clamps, face textures,
  QA checks against small generated test videos.
- Blender tests (marked, run where `bpy` exists): build one shot of each set kind at 180x320, 2 frames;
  assert the frame count and a non-black image; rig consistency (the same spec gives the same mesh hash).
- One end-to-end smoke at low resolution (a 10 s script) to prove resume: kill mid-render, re-run,
  check only the missing shots render.

### Hand-off to publishing

- The studio worker's scheduled prompt changes from writing a horror `Script` to writing a `FilmScript`,
  then calling `studio film`. Its output is uploaded to Clip Factory with `format: "blocky_film"`.
  The auto-publisher (trig_0197ZrYZUM2YRnbfMivk1kHz) treats it like any approved video. The "Fictional
  story." line applies to this format too.
- Because one video takes 3–4 h, the worker produces about 2 a day. The publisher's slots stay
  as they are; YouTube is limited to about 2 a day by Buffer anyway.

## Builder's calls (settled after the builder check; owner may correct)

- **Resume across container loss.** A reclaimed container loses its disk. Each finished shot is
  encoded straight away to a high-quality clip (720x1280, 15 fps, CRF 12, about 1–3 MB) and uploaded to
  the Clip Factory asset store under the project, with its spec hash. The studio worker's next
  firing runs `studio film --resume <project>`: it downloads the finished clips and renders only the
  missing shots. Each firing runs at most one 2 h render job, so a video completes over 2–3 firings.
  Once the video is exported, its shot clips are deleted.
- **Hand-off.** `studio film` creates the same concept and project DB rows as `produce_script` and
  returns the same dict, so the worker's upload step is unchanged apart from `format: "blocky_film"`.
  Changing the worker's scheduled prompt and the Clip Factory page is in scope, but each change is shown to
  the owner before it is applied.
- **Series cast.** A new `series_casts` table (series id → cast and sets as JSON). Part 1 writes it,
  and later parts must load it. The film script for parts after part 1 may not redefine the cast; the
  validator rejects any change.
- **Subtitle timing.** Kokoro word times are only estimated (`estimate_word_times`). Real word
  timestamps come from local forced alignment with `faster-whisper` (`base.en`, CPU int8, about 1–2 min
  per video), with the estimate as fallback.
- **Horror code.** Kept, only unscheduled. `CharacterSpec` changes are additive: new optional
  fields and new `Literal` values (cap, lab_coat, hard_hat, backpack), with old values still valid.

## Left to the builder

- Exact Eevee settings (samples, shadow resolution, volumetric tile size) to hit the time budget.
- Hair and prop mesh details, palettes, face drawing style within the reference's look.
- The shot-duration weighting formula.
- Whether subtitles are drawn with Pillow or ASS.
- Exact new SFX recipes.
