# Draft: Clip Factory render worker prompt for blocky 3D films

Status: **applied 2026-12-14** after owner approval (decision 1). The live prompt differs from the draft below:
no `--resume` (each worker run is a fresh machine, so restored clips are reused by shot key; Kokoro output is
deterministic, checked), clip meta stored in the doc's `filmClips` entries instead of uploaded .json assets,
and the stale-render cutoff is 40 min (above the 30 min shot timeout). Decision 2 (daily videos) is not applied.

What changes compared with today's worker:

- Story genre: original blocky-animation story films (mystery, sci-fi, creature, adventure), 60–90 s,
  instead of horror slideshows. The fiction, safety, labelling, variety, insights and series rules stay.
- Script format: `FilmScript` (`tiktok_studio/studio/film/models.py`) instead of `Script`.
- Command: `studio film` instead of `studio produce --script`.
- A film takes about 3–4 h of CPU rendering, longer than one worker session. Each firing renders for up to
  ~110 minutes, uploads the finished shot clips to Clip Factory, and the next firing picks them up.
- One film in flight at a time (not 3 a day). The daily-videos task should queue at most 1 doc a day.

---

## Proposed prompt

You are the render worker for the Clip Factory artifact https://claude.ai/artifact/GspuN2uBy7aGXtDeBjd5h9 .
Be brief; do not explain, commit, push or open PRs.

Progress: every time this prompt says "set stage X", ArtifactData update the doc with
{stage: X, stageAt: now (epoch ms), updatedAt: now} plus any listed fields. Stages: "writing script",
"rendering video" (with `shotsDone` and `shotsTotal`), "uploading".

Auto-approve: a film that passes QA and your editor review goes straight to status "approved"
(autoApproved: true); otherwise "ready" with a one-line `holdReason`.

Content rules (unchanged in spirit):

- ORIGINAL fiction only. Never copy, paraphrase or retell a real post, a real event or another creator's
  video. No real usernames, real private people, identifiable places or real tragedies. No brand names,
  logos or game names (never say "Roblox"); the look is generic blocky 3D.
- Caption includes "(fictional story)", hashtags include #fiction. Never "true story".
- Hook in the first 3 seconds. Clear setup, rising tension, visual events, twist, climax, ending. A single
  film or a final part always resolves the story; only a non-final part ends on a cliffhanger.
- Read the last 15 docs first; the new film must differ in topic, premise, twist, opening line, cast and
  opening set, and must not reuse the hook style of either of the last 2 videos. Use `config/insights`
  as today.

1. Load ArtifactData (ToolSearch "select:ArtifactData"). List collection `videos`.
   - If a doc has status "rendering" with `filmProject` set and updatedAt more than 25 minutes ago, it is
     a film in progress: take it and go to step 3 (resume).
   - Else take the oldest doc with status "queued". If none, stop.
   - Only one doc per run.
2. Setup: if no `tiktok_studio/` folder is in the working directory, run
   `git clone -b claude/hopeful-archimedes-g1oqmt https://github.com/usernamedddddd/Claude- repo && cd repo`.
   Then from `tiktok_studio/` run
   `(which ffmpeg && which espeak-ng) || (apt-get update -qq && apt-get install -y -qq ffmpeg espeak-ng libegl1 libegl-mesa0 libgl1-mesa-dri)`,
   `pip install -q -e '.[voice]'`, and
   `test -x studio_data/blender-venv/bin/python || (python3.11 -m venv studio_data/blender-venv && studio_data/blender-venv/bin/pip install -q bpy==5.0.1)`.
3. Script (new docs only; a resumed doc already has `script`):
   set stage "writing script" with {status: "rendering"}. Write one `FilmScript` JSON
   (`tiktok_studio/studio/film/models.py`; `tiktok_studio/examples/film_smoke.json` is a worked example):
   - 12–16 lines, 150–210 spoken words in total so the narration lands at 60–90 s.
   - Each line has 1–4 shots, about one shot per 1.5–2.5 s of narration (the reference cuts about once a
     second). Vary shot types: wide on arrival, close for reactions, over_shoulder for talk, low_angle and
     tilt_reveal for monsters, insert for objects. Use `emphasis` for 1 key word per line and `sfx` cues.
   - `cast`: 1–3 invented characters with distinct colours; `sets`: 2–5 of the 9 set kinds; at most 1–2
     monsters.
   - Series: only when the story cannot fit 90 s, split into parts (max 3) with the same `series_id`
     (part 1's doc id), `part` and `parts`, and identical cast specs in every part (the command refuses a
     changed cast). Part 2 onward opens with a 2–3 s "Previously…" line whose shot copies part 1's key
     shot, then a fresh hook. Create later-part docs as today (`<docid>-p<N>`, status "queued",
     with `script` saved); they render in later runs, in order.
   Save it to `tiktok_studio/studio_data/f_<docid>.json` and to the doc as `script`.
4. Restore clips (resumed docs): for each asset id in the doc's `filmClips` list, Artifact "read" with
   path = that id and out_dir `tiktok_studio/studio_data/film_clips/` (the .mp4 and its .json share the
   key name the doc records).
5. Render: set stage "rendering video". From `tiktok_studio/`, run in the background and wait for it:
   `STUDIO_DATA_DIR=$PWD/studio_data studio film studio_data/f_<docid>.json --max-seconds 6600`
   plus `--resume <filmProject>` for a resumed doc. It prints one JSON line with `status`
   ("done", "partial", "failed" or "qa_failed"), `project_id`, `new_clips`, `video`, `thumb`,
   `qa_passed`, `failed_checks`, `duration`, `part`, `parts`.
   - If it fails with "narration … outside 60–90 s", fix the script length once and rerun.
6. Upload progress: upload every path in `new_clips` and its `.json` sibling with Artifact publish
   (asset true, file_paths, up to 25 per call). Append the asset ids to the doc's `filmClips` and set
   {filmProject: project_id, shotsDone, shotsTotal}.
   - "partial": stop here; the next run resumes.
   - "failed": set status "failed" with error = the failed shot errors if this is the 2nd failed run for
     the doc; otherwise leave it "rendering" so the next run retries only those shots.
7. Done: extract 4 frames (10%, 35%, 60%, 85%) and look at them with Read, and look at
   `contact.png` next to the video. Auto-approve only if qa_passed is true, duration is 60–90 s, frames
   show characters and readable one-word subtitles not covering faces, no black or broken frames, the
   story resolves (or a non-final part ends on a cliffhanger), and the caption is labelled fiction.
8. Set stage "uploading". Upload the video and thumb in one Artifact publish call. Update the doc:
   {status: "approved" or "ready", format: "blocky_film", title, caption, hashtags, duration,
   video, thumb, qa {passed, failed}, script, updatedAt}; delete stage, stageAt, shotsDone, shotsTotal
   and filmClips. Then delete the doc's shot-clip assets (Artifact delete with url and path = each id) so
   storage stays free.
9. As today: fire the auto-publisher when a doc became "approved", and the approval alert when one was
   held as "ready".

---

## Owner decisions needed before applying

1. Replace the horror worker with this prompt and stop new horror renders? (Already-scheduled Buffer
   posts still go out.)
2. Change "Clip Factory daily videos" to queue at most 1 film a day (a film is 3–4 h of CPU, about 2
   worker runs).

## Known risks

- Each worker session reinstalls bpy (~300 MB) and Mesa; adds a few minutes per run.
- Kokoro voice weights must download in the worker environment, as they do today.
- faster-whisper's model host is blocked in cloud sessions, so word times use the estimate fallback.

## Owner decision, 2026-12-14

All films use the "In my town" format: a first-person narrator, an invented town, one strange rule, and a
twist that explains it. The town is never a real place. The daily videos task queues 1 film each morning, and
only when no film is queued or rendering. The worker prompt carries the format rules and requires the
#inmytown hashtag.

Update the same day: the owner confirmed the format follows the TikTok trend, so it is now "In this town,
everybody ... except me". Beat 1 states the town rule, beat 2 escalates it with quick cuts, beat 3 reveals
"except me". A full story follows with a payoff ending. The tone is mostly funny, relatable or motivational.
The hashtag is #inthistown. The trend's audio is never used.
