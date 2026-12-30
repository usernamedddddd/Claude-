# Progress

Status of each module. Update this file when one changes; don't redo completed work.

| Module | Status | Tests |
|---|---|---|
| Data layer (SQLite WAL, settings, encrypted tokens) | done | via all |
| Trend research (Google Trends, Wikipedia, HN, evergreen, manual) | done; live sources untested (sandbox blocked) | test_pipeline |
| Strategist (concepts, scoring, learned weights) | done | test_pipeline |
| Scriptwriter (Claude or offline) / Art Director | done; Claude path untested without key | test_pipeline |
| Voice (espeak / ElevenLabs / OpenAI, TTS cache) | done; paid providers untested | test_units_and_api |
| Renderer (characters, environments, camera, captions, transitions) | done | test_pipeline |
| World3D art style (2D storybook soldiers in a software-3D world; default `art_style`) | done | test_pipeline, world3d.self_check |
| Kokoro natural voice (default TTS, local, free) | done | test_units_and_api |
| PC install scripts (install.ps1 / install.sh) | install.sh checked on Linux; install.ps1 not run on Windows yet | manual |
| Editor (music, SFX, ducking, loudnorm, SRT, thumbnail) | done | test_pipeline |
| QA (format, loudness, black/silence, moderation, licences, duplicates) | done | test_pipeline |
| Stories (6 kinds, manual posting: no API) | done | test_pipeline |
| Publishing (Direct Post / inbox, status polling, no double posts) | done against fake API; real API untested | test_publishing |
| Analytics + learning | done (Display API + manual import) | test_publishing |
| Orchestrator (checkpoints, retries, recovery, 24h planner) | done | test_pipeline |
| Cost control (tokens, AI/image/compute cost, cost per published video) | done | test_units_and_api |
| Dashboard (11 pages + review modal) | done; checked with Playwright | test_units_and_api (API) |

## Cost levers in place
- Scripts use `STUDIO_LLM_MODEL` (default Opus 5.5, medium effort). Ideation and moderation use `STUDIO_LLM_MODEL_FAST` (Haiku 5.5, low effort).
- Rendering, music, SFX, captions and QA are local and deterministic (no AI cost).
- TTS cache: identical lines are never re-synthesized (script edits only pay for changed scenes).
- AI images are opt-in and cached by prompt. Trends are cached for 6h. Production resumes from its checkpoint.
- Video-generation APIs aren't used. The `video_gen` cost category is reserved if one is added.

## Benchmarks (this container)
- Full 1080×1920, 25 s video: ≈3 min 53 s end to end (render ≈125 s, 6 Stories ≈100 s, QA ≈6 s, voice ≈2 s). Half scale: ≈55 s.

## Next
1. First real run with TikTok sandbox credentials. Verify OAuth and Direct Post with SELF_ONLY.
2. Claude key: tune the script prompt on 5–10 real outputs.
3. Render speed: parallel frame rendering (multiprocessing) if 2 min per video is too slow.

## Blocky film benchmark (2026-12-14)

Test film `examples/film_smoke.json`: 63.4 s, 28 shots. The machine had 4 CPUs, ran Eevee at 8 samples, and rendered 720x1280 at 15 fps, upscaled to 1080x1920.
- run2, before the lighting fix: all shots rendered in 1 h 51 min, but QA failed on "black". The silo decks were solid, the walls and ceilings blocked the lights, and golden hour had only a sun.
- run3, after the fix in 158279c: 27 shots rendered in 112 min (this run shared the CPU with test runs), and 1 shot finished on resume. QA passed with no black stretches.
- Expect about 2 h for a 60–75 s film. The worker's 110-minute cap per run means a film often finishes on its second run.
- Known look issues: the silo aerial shows black void below the floor, room wide shots have a dark foreground floor, and the giant fills the frame in close and low_angle shots.
