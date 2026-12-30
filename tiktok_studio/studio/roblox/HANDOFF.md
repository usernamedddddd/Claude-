# Roblox Studio film: handoff (paused Dec 28 2026, unfinished)

The owner asked for an In This Town video shot in Roblox Studio, which he has open on his computer. The cloud session
could not reach that computer. He then said "Pause" and "Move this over to Claude code". Nothing here has been posted.

## What exists
- `films/src/town_look_up.py`, `films/town_look_up.json`: the story, "In This Town, Nobody Ever Looks Up" (189 words, 27 shots, 69.5 s).
- `player.luau`: LocalScript that builds the town, people and moon from plain parts and plays the film on a clock.
  Magenta fills the view for 8 s before and after the film, and covers the sides during it.
- `film.py`: writes `out_roblox/<slug>.rbxlx` (git-ignored); given a recording, finds the magenta, cuts the shots and
  hands them to `studio.film.pipeline.produce_film` for voice, subtitles, music, end card and QA.
- `mock.luau`, `preview.py`, `preview_blender.py`: run the player without Studio and draw a contact sheet.

## Checked
- The player compiles and runs through all 27 shots against the mock. The Blender contact sheet looked right.

## Not checked
- Never opened in Roblox Studio: light, neon, bloom, speed and the `.rbxlx` itself are untested there.
- The finishing step has never completed. No finished video exists.

## Known bug, not fixed
- `film.py` `cutter`: `KeyError` on `starts[json.dumps(job)]`. The job includes `faces_dir`, which differs between `plan()`
  and `produce_film()`. Leave `faces_dir` out of the key on both sides (`seed` is already unique per shot).
- After fixing, retest with a fake recording (grey screen, magenta view, preview frames), then add a small test.

## Next
1. Set up as in `DAILY.md` step 0; the preview also needs `luau` (github.com/luau-lang/luau releases).
2. `python -m studio.roblox.film films/town_look_up.json`. Build it again: earlier copies predate the staging fixes.
3. In Studio: open the file, press Play, start recording during the countdown, stop at "Done".
4. `python -m studio.roblox.film films/town_look_up.json <recording>`, then look at the frames.
