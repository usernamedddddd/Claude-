# Song breakdowns: how a video is made

Set by the owner's brief and reference video (Dec 30 2026). 3D cartoon people in music sets, 9:16, 1080x1920, 30 fps, 45-90 s.
No Blender, no game engine, no AI video service: the pictures are drawn by code (three.js in Remotion).

## Parts
| Step | Where |
|---|---|
| Script: lines, shots, sources, theory labels | `films/src/song_<slug>.py` (copy `song_throw_away.py`), checked by `studio/film/models.py` |
| People: sculpted hair, faces, sleeves, hands, 30 moves | `cartoon/src/rig.ts` |
| Sets, story props, camera, weather, beat sync | `cartoon/src/music.ts` |
| Cuts between places (whip, flash) | `Cut` in `cartoon/src/index.tsx`, chosen in `studio/film/pipeline.py` |
| Ink lines, depth of field, glow, color | `cartoon/src/skill/` (mromidev, MIT) |
| Voice (Kokoro), word timing, captions, original music, sound effects, mix | `studio/film/` |
| Checks: size, length, loudness, black or frozen frames, sync | `studio/film/qa.py` |

## Make one
1. Pick a song: an owner request first, then a song with a real story. Say "trending" only with evidence.
2. Research: search, then open the pages. Each fact needs a reliable source in `sources`; two agree on anything about a person.
3. Write 12-15 lines, 160-190 words: hook under 13 words, song and artist by second 8, the breakdown, the turn in the middle, a question.
   Start a line with `[theory]` when critics or fans say it, and `[take]` when it is our reading: both get a label on screen.
4. Every line gets a picture of what it says. A line over 3.5 s needs two shots, over 7 s three. Change place or prop every shot.
5. `PYTHONPATH=. python3 films/src/song_<slug>.py`, then `python3 -m studio.film.preview films/song_<slug>.json`: look at every sheet.
   Names the voice reads wrong (it spelled out "Ms.") go in `SAY` in `studio/integrations/tts.py`: transcribe the lines before the long render.
6. `studio film films/song_<slug>.json` in the background: about 3 minutes a shot on 2 CPUs, 80-90 minutes a video.
7. Look at 30 frames, transcribe the sound and compare it with the script, then read the facts against the sources once more.

## Words for shots
- Sets: `studio stage penthouse street vinyl dream`, and the older `bedroom apartment corridor lab`. Colors: `stage#ff4f9a#5ac8ff`.
- Moves: `talk rap sing faders headphones hips point reach unmask cover sad sit phone walk dance celebrate look_around recoil`. `^Name` with `sad` stands behind, turned away.
- Props (last field): `record split tape heart broken bin ring mask paper question big`, with text as `tape: MONSTER / 2014`.
- Weather and air: `rain confetti money dust sparks fog shake`.
- Hair: `locs long curly swoop short bun bald`. Clothes: `outfit_type` hoodie, jacket, dress. Extras: `glasses` (shades), `chain`, `beard`, cap, beanie, headphones, `cowboy_hat` (accent color). `long` hair covers the face from the front: use `swoop`.
- Give each person two looks, and change them where the story turns.

## Rules
- Never quote lyrics: say what a part is about in our own words. Never put the real recording in a file.
- Artists are drawn as cartoons, never as realistic likenesses, and never speak: no made-up quotes, thoughts or scenes shown as fact.
- No rumors about private life, health, crime or death. If sources disagree, say so or leave it out.

## Limits
- Close to the reference, not equal to it: its characters were posed by hand, ours move by formula, and there is no true lip sync to words.
- Every render needs a machine with Chrome, ffmpeg and Python. A Claude chat page alone cannot make an MP4.
- One video takes about 90 minutes, so three a day is the most one run can finish. YouTube takes one upload a day through Buffer.
