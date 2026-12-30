# TikTok AI Studio

A self-hosted, autonomous short-form video studio. It researches trends, writes original
scripts, animates recurring cartoon characters, narrates, edits, quality-checks, makes
matching Stories, schedules and publishes through TikTok's official API, then learns from the
analytics.

```
TREND RESEARCH → IDEATION → SCRIPT → STORYBOARD → VOICE → ANIMATION → EDIT (music, SFX, captions)
→ QA → STORIES → APPROVAL → SCHEDULING → TIKTOK PUBLISHING → ANALYTICS → OPTIMISATION → repeat
```

Everything up to "approval" runs locally with **no API keys** (offline writer, espeak-ng voice,
procedural art and music). Add keys to upgrade each stage.

## Run it on your PC

From the `tiktok_studio` folder:

- **Windows** (PowerShell): `powershell -ExecutionPolicy Bypass -File install.ps1`
- **macOS / Linux**: `./install.sh`

Each script installs ffmpeg if it is missing, makes a `.venv`, installs the studio with natural Kokoro
voices, writes a `.env` with a new secret key, and starts the dashboard at http://127.0.0.1:8000.
Run the same script again to start the studio later. The first video downloads the voice model
(about 120 MB).

## Quick start (manual)

```bash
sudo apt install ffmpeg espeak-ng          # macOS: brew install ffmpeg espeak-ng
cd tiktok_studio
python -m venv .venv && source .venv/bin/activate
pip install -e '.[llm,dev]'
cp .env.example .env                       # fill in what you have (see below)
studio keygen                              # paste into STUDIO_SECRET_KEY in .env
studio serve                               # http://127.0.0.1:8000
```

The worker starts **paused** and in **approval-required** mode. In the dashboard:
1. **AI Content Studio** → *Research trends* → *Generate concepts* → *Produce* one (≈1–3 min per video).
2. **Video Generator** → open it, watch it, edit the script if needed, then **Approve & schedule**.
3. Once you trust the output, flip the automation switch (sidebar) to let the worker fill your
   daily slots. You can later turn on autonomous mode in **Settings**.

CLI: `studio produce --title "..." --format top_list`, `studio plan`, `studio research`, `studio worker`.
Tests: `pytest` (27 tests; these render real videos at reduced resolution and use a fake TikTok API).

## Credentials

| What | Env vars | Without it |
|---|---|---|
| Claude (ideation, scripts, moderation and fact-check review) | `ANTHROPIC_API_KEY`, optional `STUDIO_LLM_MODEL` (default `claude-opus-5-5`) | Offline template writer built on a small fact bank. Good for testing the pipeline only |
| TikTok Login Kit + Content Posting API + Display API | `TIKTOK_CLIENT_KEY`, `TIKTOK_CLIENT_SECRET`, `TIKTOK_REDIRECT_URI`, `STUDIO_SECRET_KEY` | Videos are produced and approved; you download and post them by hand |
| ElevenLabs voices (exact word timestamps) | `ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID` | espeak-ng (robotic but free) |
| OpenAI voices / illustrated backgrounds | `OPENAI_API_KEY`, `STUDIO_IMAGE_PROVIDER=openai` | Procedural environments |
| Dashboard password | `STUDIO_ADMIN_TOKEN` | Open to anyone who can reach the port (bind to 127.0.0.1) |

### Setting up TikTok

1. Create an app at <https://developers.tiktok.com>. Add **Login Kit** and **Content Posting API**
   (enable *Direct Post*), and request the scopes `user.info.basic`, `user.info.stats`,
   `video.publish`, `video.upload` and `video.list`.
2. Set the redirect URI to `TIKTOK_REDIRECT_URI`. Production needs HTTPS, e.g. a reverse proxy
   in front of `studio serve`.
3. Restart, then go to **API Integrations → Connect TikTok**. Tokens are stored encrypted (Fernet)
   and refreshed automatically.
4. **Until TikTok audits your app, Direct Posts can only be private (`SELF_ONLY`).** That's
   TikTok's rule. Apply for the audit in the developer portal. Meanwhile you can use
   *Settings → Publishing method → Send to TikTok drafts*, which uploads to your inbox so you
   can finish posting in the app.

## What's real and what isn't

- **Publishing:** official endpoints only (`/v2/post/publish/creator_info/query/`,
  `video/init`, chunked `PUT` upload, `status/fetch`). A post is marked *published* only after
  TikTok returns `PUBLISH_COMPLETE`. Inbox uploads show as *in TikTok drafts*, never as
  published. The `publish_id` is saved before the upload starts, so a crash can't cause a
  double post. Identical files can't be scheduled twice on the same account. Rate-limit and
  posting-cap errors are surfaced to you, never worked around.
- **TikTok UX rules:** the creator's nickname and privacy options come live from
  `creator_info`. You pick the privacy level per post (there's no hidden default). The
  AI-generated label (`is_aigc`) is on by default.
- **Stories:** TikTok's public API **cannot post Stories**, add stickers, or pick sounds. The
  Story Designer renders six ready-to-post 9:16 assets per video (teaser, countdown, poll,
  behind-the-scenes, announcement, follow reminder), each with posting notes. You post them
  from the app and click *Mark posted*.
- **Analytics:** views, likes, comments, shares and followers come from the Display API.
  **Saves, average watch time and completion rate aren't exposed by TikTok's public APIs.**
  Enter them from TikTok Studio using the form on the Analytics page and the learner uses
  them. Insights are shrunk toward neutral until there's enough data, and they feed the
  strategist's scoring.
- **Trend research:** Google Trends daily RSS, Wikipedia top pageviews, Hacker News, an
  evergreen bank, plus trends you add by hand (e.g. hashtags you spot in TikTok's Creative
  Center, which has no public API and isn't scraped).
- **Licensing:** music and SFX are synthesized by the studio and art is procedural, so the
  studio owns all of them. Every asset carries a licence record and QA fails any video with an
  unlicensed asset. Voice cloning is deliberately not included.

## Cost control

The overview page and `GET /api/costs` show spend by category (LLM, TTS, images, video
generation, compute), tokens in and out per model, overhead not tied to a video, the average
cost per produced video, and **all-in cost per published video**. Each video's review screen
shows its own cost. Simple LLM tasks use `STUDIO_LLM_MODEL_FAST`. Set
`STUDIO_COMPUTE_USD_PER_HOUR` to include server time. Module status lives in `PROGRESS.md`.

## Architecture

```
studio/
  config.py, db.py, secrets.py     settings, SQLite (WAL) schema, token encryption
  llm.py                           Claude structured outputs + cost tracking + refusal handling
  models.py                        shared data contracts between agents (Script, Scene, CharacterSpec…)
  agents/
    research.py     1 Trend Researcher · 2 Content Strategist (scoring + learned weights)
    creative.py     3 Scriptwriter · 4 Art Director (brand kit, recurring characters, storyboard)
    production.py   Voice Actor · 5 Animator · 6 Video Editor
    stories.py      7 Story Designer
    qa.py           8 Quality Assurance (ffprobe, EBU R128 loudness, black/silence detect, moderation, licences, duplicates)
    publishing.py   9 Publishing Manager · 10 Analytics Manager
    offline.py      no-key fallback writer
  render/
    characters.py   procedural rig: 8 expressions, blink, 4-level lip sync from voice energy, 7 gestures, 4 species
    environments.py 9 parallax environments + camera paths (zoom/pan/push/tilt/shake)
    effects.py      particle systems · compositor.py layouts, captions, transitions, H.264 encode
    audio.py        procedural music (6 moods), SFX, ducking mix
  integrations/     tiktok.py · tts.py (espeak / ElevenLabs / OpenAI) · images.py
  pipeline.py       orchestrator: stage checkpoints, job queue, retries, recovery, slot planner
  api.py + web/     FastAPI + no-build dashboard
```

Agents talk only through structured rows (projects, concepts, trends, jobs, publications,
metrics), and every agent run is logged in `agent_runs`. Projects checkpoint their stage, so a
restart resumes production where it stopped. Jobs retry with exponential backoff, and stale
locks are recovered on startup.

**Why not Next.js, Remotion and Blender?** For the MVP, one Python process with a no-build
dashboard and a Pillow + FFmpeg renderer is easier to deploy and fully testable. The data model
maps directly onto Postgres/Supabase, and the renderer sits behind `RenderPlan`, so a Remotion
or Blender backend can be added without touching the agents.

## Roadmap

1. Run for a week in approval mode. Tune niches, slots and the brand kit.
2. Get the TikTok app audited so Direct Posts can be public.
3. Swap espeak for ElevenLabs. Enable AI backgrounds for selected formats.
4. Postgres + S3 storage for multi-machine deployments. A separate render worker pool.
5. More character rigs (walk cycles, props), A/B hook variants, per-account strategies.
