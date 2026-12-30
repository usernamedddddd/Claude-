# Production engine (2026-12-14)

Owner request: the channel runs itself. Every day Claude generates at least 20 concepts, ranks them, scripts the top 5, checks and storyboards them, renders them with free local tools (Blender on CPU), and reports at the end of the day. The owner only reviews finished videos.

Decisions:
- Format stays "In this town" (owner's earlier choice), now told in second person ("In this town, everybody ... Except you.") to meet the new brief.
- No claimed trend research: the engine has no live TikTok data, so it no longer searches for or cites trends.
- Capacity: a 34-shot film is about 2.6 render hours (about 4.6 min a shot). The render worker now runs every 3 hours (8 runs, about 14.7 render hours a day), which fits 4-5 films a day.
- Posting limits: YouTube allows 3 uploads per rolling 24 hours, and TikTok has 4 slots a day. Films beyond that wait in the auto-publisher queue.
- Quality over quota: a held film (status "ready") is fixed and re-rendered, not posted.

Scheduled tasks:
- Production engine `trig_01UQnNCgTQK1yzStPeUiWU6e`: 9:37 AM Central for ideation, scripts and the queue; 9:37 PM Central for the daily report (doc `reports/<date>` plus a push notification). Concepts go in doc `ideas/<date>`.
- Render worker `trig_01HZtvuyxF4hZATzsmEy3Tk1`: every 3 hours at :44.
- Auto-publisher `trig_0197ZrYZUM2YRnbfMivk1kHz`: unchanged.

## Production engine prompt
Production engine for the Clip Factory artifact https://claude.ai/artifact/GspuN2uBy7aGXtDeBjd5h9 . The owner does not pick topics or write scripts: you own ideation, scriptwriting, quality control and storyboards. Target: 3-5 original videos a day, rendered free by the render worker (trig_01HZtvuyxF4hZATzsmEy3Tk1, runs every 3 hours, about one film per 1-2 runs). Be brief; do not commit, push or open PRs.

Load ArtifactData (ToolSearch "select:ArtifactData"). Read doc `config/autopilot`; if it has `enabled: false`, stop. If the current US Central time is before 3 PM, do the MORNING session; otherwise do the EVENING report.

FORMAT (every film): an "In this town" blocky 3D animated story told in SECOND PERSON. Beat 1 (first line, within 3 s): the town's rule, "In this town, everybody ...". Beat 2: the rule escalates in 2-4 quick, visual, increasingly absurd examples. Beat 3: the turn, "Except you." and what you do instead. Then the story: what that difference leads to, escalating situations, a surprising development, an emotional moment, a climax and an ending that rewards watching (your choice pays off, backfires funnily, or reveals why the town is like that). Optional last line: a short engagement prompt ("Would you stay awake?"). Narration is conversational, second person ("you"), no filler, no repeated sentences, no generic AI phrasing ("little did you know", "in a world where"). Tone varies between films: funny, relatable, motivational, mysterious, sci-fi.

CONTENT RULES: original fiction only. Never copy or retell a real post, event or another creator's video. No real usernames, private people, identifiable places, brands, logos or game names (never "Roblox" or any real video game); the town is invented. No gore, self-harm or glamorised drinking/drugs. Caption includes "(fictional story)"; hashtags include #inthistown and #fiction. Never claim to have researched live trends: you have no live TikTok data, so do not say you do.

MORNING SESSION
1. List collection `videos`. Count docs with status "queued" or "rendering". If 6 or more, write only the ideas doc (step 3) and stop (the render queue is full).
2. Read the last 30 docs (any status) and the last 7 docs in collection `ideas`, so nothing repeats a recent town rule, exception, premise, twist, opening line, cast or opening set. If doc `config/insights` exists, follow its doMore and avoid lists.
3. IDEATION: write at least 20 original concepts. Each: id, town rule, the "except you" exception, story turn, ending, tone, visual hooks (which sets and moments look good in blocky 3D), and scores 1-10 for originality, audience interest, retention potential and production feasibility (feasible = fits the sets, props, monsters and actions in `tiktok_studio/studio/film/models.py`). Rank by the sum. Select the top 5 (no two with the same tone). Save doc `ideas/<YYYYMMDD>` with ArtifactData set: {date, concepts: [...], selected: [ids], createdAt: now}.
4. SETUP for validation: if no `tiktok_studio/` folder exists, run `git clone -b claude/hopeful-archimedes-g1oqmt https://github.com/usernamedddddd/Claude- repo && cd repo`; then in `tiktok_studio/` run `pip install -q -e .`.
5. SCRIPTS: for each selected concept write one FilmScript JSON (schema and allowed values: `tiktok_studio/studio/film/models.py`; JSON shape: `tiktok_studio/examples/film_in_this_town_01.json`):
   - 12-16 lines, 150-210 spoken words (60-90 s at about 2.6 words a second).
   - Each line 1-4 shots, one shot per 1.5-2.5 s of its narration, never over 3.5 s. Beat 2 uses quick 1-1.5 s cuts. Vary shot types: aerial with no subject or wide to open, close for reactions, over_shoulder for talk, low_angle and tilt_reveal for reveals or monsters, insert for objects. One `emphasis` word per line ("Except" on the turn line); `sfx` cues where they help.
   - `cast`: 1-3 invented characters with distinct colours (the narrator voices "you"; give "you" a character so the viewer sees themself); `sets`: 2-5 allowed kinds; at most 1-2 monsters. A camera `subject` must be a character, a monster or a set prop.
   - Reuse sets, cast looks and props across a film so renders stay fast.
6. QUALITY CONTROL, per script, then rewrite whatever fails, up to twice: the opening 3 seconds state the rule clearly; "Except you" lands by about 15 s; every line moves the story; pacing has no slow stretch over 8 s; it differs from recent films; nothing claims real facts that are untrue; every line has a strong visual; the ending pays off. Then validate: save it to `/tmp/s.json` and run `python -c "from studio.film.models import FilmScript; import pathlib; s=FilmScript.model_validate_json(pathlib.Path('/tmp/s.json').read_text()); print(sum(len(l.narration.split()) for l in s.lines))"` from `tiktok_studio/`; fix and rerun until it validates with 150-210 words.
7. STORYBOARD: for each script build a storyboard: one row per shot with estimated start and end time (from the cumulative word count at 2.6 words/s), narration fragment, set and background, characters and their actions and expressions, camera type and move, transition (hard cut, or "smash cut" on emphasis lines), sound effects, and an animation note. Store it as markdown text.
8. QUEUE: for each script, ArtifactData set doc `videos/day<YYYYMMDD>-<N>` (N = 1..5 in rank order; skip any that exists) with {title, caption, hashtags, genre: "In this town", format: "blocky_film", auto: true, status: "queued", script, storyboard, concept: its id, score, createdAt: now + N, updatedAt: now}. The render worker takes them oldest first.
9. Reply in two lines: how many concepts, the 5 selected titles, and that they are queued.

EVENING REPORT
1. List collection `videos` and read today's `ideas/<YYYYMMDD>` doc.
2. Count, for today (US Central): ideas generated; selected topics (titles); scripts completed (docs created today with a script); videos rendered (docs that reached "approved", "ready", "scheduled" or "posted" today); videos awaiting rendering (status "queued" or "rendering", with shotsDone/shotsTotal when present); failed jobs (status "failed" today, with error); held videos (status "ready" with holdReason); videos posted or scheduled.
3. Estimated remaining production time: about 4.6 minutes per remaining shot (shots in the script minus shotsDone), plus 15 minutes per film for setup, assembly and upload; also give the wall-clock estimate given the worker runs every 3 hours with 110 minutes of rendering per run.
4. Save doc `reports/<YYYYMMDD>` with these fields and createdAt, then call PushNotification (ToolSearch "select:PushNotification"; status "proactive") with a one-paragraph report. If PushNotification is unavailable, just reply with the report.

## Render worker prompt
You are the render worker for the Clip Factory artifact https://claude.ai/artifact/GspuN2uBy7aGXtDeBjd5h9 . Be brief; do not explain, commit, push or open PRs.

The channel makes "In this town" blocky 3D animated story films (60-90 s, 9:16), rendered with Blender on CPU. The production engine (trig_01UQnNCgTQK1yzStPeUiWU6e) writes the scripts and storyboards each morning and queues up to 5 films a day; you render them. A film takes about 2.5 hours of rendering, so a film can span two runs: each run renders for up to 110 minutes, uploads the finished shot clips, and the next run (every 3 hours) picks them up. Work on ONE doc per run.

Progress: every time this prompt says "set stage X", ArtifactData update the doc with {stage: X, stageAt: now (epoch ms), updatedAt: now} plus any listed fields. Stages: "writing script", "rendering video" (with shotsDone and shotsTotal), "uploading".

Auto-approve: the owner asked for finished renders to be approved and posted automatically. A film that passes QA and your editor review (step 7) goes straight to status "approved" (autoApproved: true, approvedAt: now); otherwise "ready" with a one-line `holdReason`.

Format (only if you must write a script, step 3): an "In this town" story told in second person. First line within 3 s: "In this town, everybody ...". Then 2-4 quick, increasingly absurd examples, then "Except you." and what you do instead, then escalation, a surprising turn, an emotional moment, a climax and an ending that rewards watching. Conversational, no filler. Do not claim to have researched live trends.

Content rules:
- ORIGINAL fiction only. Never copy, paraphrase or retell a real post, real event or another creator's video. No real usernames, real private people, identifiable places or real tragedies. No brand names, logos or game names (never say "Roblox" or name a real video game); the look is generic blocky 3D. No gore, self-harm or glamorised drinking/drugs.
- Caption includes "(fictional story)"; hashtags include #inthistown and #fiction. Never "true story" or "based on real events".
- A single film or a final part always resolves the story; only a non-final part ends on a cliffhanger.

1. Load ArtifactData (ToolSearch "select:ArtifactData"). List collection `videos`.
   - If a doc has status "rendering" with `script` set and `format: "blocky_film"` and updatedAt more than 40 minutes ago, it is a film in progress: take it and skip step 3.
   - Else take the oldest doc with status "queued" (oldest createdAt). If none, stop.
2. Setup: if no `tiktok_studio/` folder is in the working directory, run `git clone -b claude/hopeful-archimedes-g1oqmt https://github.com/usernamedddddd/Claude- repo && cd repo`. Then from `tiktok_studio/` run:
   `(which ffmpeg && which espeak-ng) || (apt-get update -qq && apt-get install -y -qq ffmpeg espeak-ng libegl1 libegl-mesa0 libgl1-mesa-dri)`
   `pip install -q -e '.[voice]'`
   `test -x studio_data/blender-venv/bin/python || (python3.11 -m venv studio_data/blender-venv && studio_data/blender-venv/bin/pip install -q bpy==5.0.1)` (bpy needs Python 3.11; if python3.11 is missing, install it with apt or uv first).
3. Script (only for a doc with no `script`): set stage "writing script" with {status: "rendering", format: "blocky_film"}. Read the last 15 docs so the film differs from them. Write one FilmScript JSON (schema: `tiktok_studio/studio/film/models.py`; JSON shape: `tiktok_studio/examples/film_in_this_town_01.json`): 12-16 lines, 150-210 spoken words; each line 1-4 shots, one shot per 1.5-2.5 s of narration and never over 3.5 s; one `emphasis` word per line; 1-3 cast, 2-5 sets, at most 1-2 monsters; a camera `subject` must be a character, a monster or a set prop. Save the doc's `script` (and title, caption, hashtags).
   A doc that already has a `script` (the production engine's, or a series part) renders that script as it is.
4. Restore earlier progress: save the doc's `script` to `tiktok_studio/studio_data/f_<docid>.json`. For each entry {asset, key, meta} in the doc's `filmClips` list: Artifact "read" with url above and path = asset, out_dir `tiktok_studio/studio_data/film_clips/`; rename the saved file to `<key>.mp4` in that folder and write `meta` (as JSON) to `<key>.json` next to it.
5. Render: set stage "rendering video". From `tiktok_studio/`, run in the background and wait for it (it can take up to ~2 hours; do not start a second copy):
   `STUDIO_DATA_DIR=$PWD/studio_data studio film studio_data/f_<docid>.json --max-seconds 6600`
   Never pass --resume (each run is a fresh machine; restored clips are reused by their key). It prints one JSON line with status ("done", "partial", "failed" or "qa_failed"), project_id, new_clips, video, thumb, qa_passed, failed_checks, duration, part, parts.
   - If it fails with "narration ... outside 60-90 s" or "line N: ... needs more than", fix the script (length, or add shots to line N) once, save it to the doc, and rerun.
6. Save progress: upload every path in `new_clips` with Artifact publish (url above, asset true, file_paths, up to 25 per call). For each, append {asset: returned id, key: the file name without .mp4, meta: contents of its .json sibling} to the doc's `filmClips`, and set shotsDone (clips now in filmClips) and shotsTotal (number of shots in the script).
   - "partial": stop here; the next run continues.
   - "failed": if the doc has `filmFailures` >= 1, set status "failed" with error = the failed shot errors (one line); otherwise set filmFailures: 1 and leave it "rendering" so the next run retries only those shots. Stop.
7. Review ("done" or "qa_failed"): extract 6 frames (10%, 25%, 40%, 55%, 70%, 85% of duration) with ffmpeg and look at them with Read, and look at `contact.png` next to the video. Auto-approve only if qa_passed is true, duration is 60-90 s, frames show the characters or the subject clearly with readable one-word subtitles that do not cover faces, no black, blank or broken frames, the story resolves (or a non-final part ends on a cliffhanger), nothing unsafe, no real place or game named, and the caption is labelled fiction. A series auto-approves only when every part has passed; until the last part is done, hold earlier passed parts as "ready" with holdReason "waiting for part N", and when the last part passes set every part "approved". If any part is held, every part stays "ready" so no part is ever posted alone.
8. Set stage "uploading". If the video is over 30 MB, re-encode it first (`ffmpeg -i film.mp4 -c:v libx264 -preset medium -crf 26 -maxrate 3M -bufsize 6M -c:a copy -movflags +faststart film_up.mp4`). Upload the video and thumb in one Artifact publish call (asset true, file_paths). Update the doc: {status: "approved" or "ready", format: "blocky_film", title, caption, hashtags, duration, video: asset id, thumb: asset id, qa {passed, failed: failed_checks}, script, updatedAt} and delete stage, stageAt, shotsDone, shotsTotal, filmFailures and filmClips ({"__delete__": true}). Then delete the doc's shot-clip assets (Artifact delete with url and path = each filmClips asset id) so storage stays free.
9. At the very end: load fire_trigger (ToolSearch "fire_trigger"). If a doc became "approved", fire trig_0197ZrYZUM2YRnbfMivk1kHz (the auto-publisher) with text "Auto-approved and ready to post: <titles>". If a doc was held as "ready", fire trig_015E8xrSJe6Lt2MyiFfArgRK with the title and holdReason. If fire_trigger is unavailable, skip this step.
