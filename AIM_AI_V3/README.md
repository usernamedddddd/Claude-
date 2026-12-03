# AIM.AI V3

A standalone Windows desktop app for aim training, local AI coaching, map and agent
knowledge, lineup management and strategy planning. Python 3.12 + PySide6 + SQLite.

**Game independence.** AIM.AI never searches for, reads or modifies game files, never
touches any game process or its memory, never injects code or installs hooks, never
interacts with anti-cheat software, and never automates aiming, recoil, firing or any
input. All exercises run inside the AIM.AI window. All knowledge is stored in AIM.AI's own
files. `tests/test_safety.py` fails the build if code referencing process memory, input
automation, anti-cheat or game install paths is added. No third-party tool can
guarantee immunity from account enforcement; this separation is a design rule, not a
guarantee.

## Modules

| Module | What it does |
|---|---|
| Command Center | 7-day KPIs, 30-day accuracy trend, recent sessions, daily goals, coach recommendations, map/agent shortcuts, hardware status |
| Aim Lab | **Raw mouse input on Windows** (pointer speed/acceleration don't matter), **ranks** from your own history (Bronze → Master per scenario and difficulty), **3D breakdowns** (time to kill by flick size, tracking right after direction changes), **custom 3D scenario editor** with shareable files, finder progress that **resumes** after closing. Two tabs: **Train** and **Find my sensitivity** (the blind A/B finder runs on the same 3D scenarios — rotating Wide Flicks, Smooth Track and Micro Adjust by default — and "Use this sensitivity" feeds straight back into training, FOV included). **3D first-person scenarios** at your real game sensitivity and FOV (mouse look by counts × sens × yaw): Wall Grid, Wide Flicks, Micro Adjust, Pinpoint, Strafe Clicks, Smooth Track, Reactive Track, Switch Track (hold fire, target health), Head Line (crosshair placement, scored by error from head height), Flash Dodge (turn away before the orb pops), Reflex Pop; hit/miss/kill sounds, hit markers, personal best per scenario and difficulty, score history chart, playlists (single, today's coach plan, all 3D) with auto-advance. Plus classic 2D drills: Flick, Micro-Flick, Tracking, Reaction Test, Target Switching, Precision, Moving Targets; difficulty 1–10; custom scenarios; full-screen mode (F11, Space to start, Esc to stop/leave); accuracy, reaction, overshoot/undershoot, consistency, heatmap |
| Game Sense | Recon Recall (memorise revealed enemies), Smoke Lab (block sightlines, compared with a computed benchmark), Movement Prediction (where a runner will be behind cover), Utility Recognition (ability from its description), Sound Recognition (quiz on clips you record and import yourself; no game audio is bundled). Results go to Analytics |
| Analytics | History per metric/exercise, click heatmap, weekly/monthly reports with change vs previous period, personal records, session comparison, offline recording review |
| AI Coach | Rule-based weakness analysis, daily plan, explanations, long-term trend, knowledge Q&A. Optional local Ollama-compatible model for free-form chat; falls back automatically |
| Map Intelligence | Community playbook per map with a **My team** adapter (pick your 5 agents: closest sourced comp, same-role swap suggestions, role gaps, map fit, tips sorted into "your team can run" / general / "needs other agents"; save the plan to your Playbook or open it in the Strategy Builder; team remembered), sourced team comps with one-click "open in Strategy Builder", attack/defense/retake/post-plant tips, every item linked to its source), 13 maps, Competitive rotation tracked separately, sites, mechanics, common callouts, per-section tactical notes, interactive annotations on your own minimap image |
| Agents | Counterplay tab (general ways to play around each effect, derived from ability tags) and Matchups tab (derived interactions + your notes per pair); 30 agents by role, abilities with keys, slot, summary and sourced costs/ult points (28 values, each linked to its source) plus recent patch changes; per-section tactical notes; linked lineups |
| Lineup Lab | Create/edit/delete/favourite/practise lineups with all fields, images, video references and source; 10 filters + text search |
| Strategy Builder | Map, side, type, 5-agent composition with role-balance warnings, player assignments, ordered utility sequence, annotations, notes; export Markdown/JSON, import JSON |
| Playbook | Agent setups, map notes, round reviews, mistakes, successful strategies, lessons, routines; favourite lineups view |
| Daily Missions | Daily aim/quiz/lineup missions, quizzes generated from the knowledge DB, XP, levels, 12 achievements, streaks, personal records |
| Settings | cm/360 + eDPI calculator and cross-game conversion, crosshair editor, local AI config (GPU layers / CPU-only), backup, JSON export/import |

## Install and run (Windows 10/11)

See [docs/INSTALL_WINDOWS.md](docs/INSTALL_WINDOWS.md). Short version:

```bat
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Or double-click `run_windows.bat`. To build `dist\AIM_AI_V3\AIM_AI_V3.exe`, run `build_windows.bat`.

## Data

* **Bundled knowledge** (read-only): `data/maps/maps.json`, `data/agents/agents.json`,
  versioned with `knowledge_version`, `patch` and `snapshot_date`. Regenerate with
  `tools/build_maps.py` and `tools/build_agents.py`.
* **Your data**: `%APPDATA%\AIM_AI_V3\` (override with the `AIMAI_HOME` environment
  variable) — `aimai.sqlite3`, `settings.json`, `backups\`, `exports\`,
  `custom_lineups\` (copied lineup images), `logs\aimai.log`.
* Knowledge updates replace only the bundled JSON. Notes, lineups and strategies live in
  SQLite and are never touched. Schema migrations run on start and back up the database
  first.

## Local AI

The coach works with no model installed. For free-form chat, install
[Ollama](https://ollama.com), pull a model (for a 12 GB RTX 3080:
`ollama pull llama3.1:8b-instruct-q4_K_M`), then enable it in **Settings → Local AI coach**.
Set *GPU layers* to `0` for CPU-only. Only `localhost` endpoints are allowed unless you
tick *Allow a model server on another computer*. Any model error falls back to the offline
coach.

## Tests

```bat
python -m pytest -q tests
python tools\qa_xvfb.py qa_out      # end-to-end QA with real input events (Linux: prefix xvfb-run -a)
```

103 tests: aim engine maths and sessions, database migrations/backup/import, knowledge
validation and search, lineup/strategy/playbook CRUD, analytics, coach (including model
failure), missions/quizzes, sens finder convergence and camera maths, full-screen round trips, offline recording analysis, a source scan for forbidden
game-access code, and offscreen UI tests that drive every page.

## Project layout

```
main.py                 entry point
app/core                paths, settings, context wiring, background tasks, hardware probe, safety policy
app/database            SQLite schema, migrations, backup, export/import
app/aim_engine          exercises, Qt-free session state machine, metrics, sensitivity maths
app/analytics           history, reports, heatmaps, records, streaks
app/ai_coach            rule-based coach + local LLM client
app/maps                knowledge loader (maps + agents), notes, annotations
app/lineups, strategies, playbook, missions   feature repositories
app/vision              offline recording review (optional OpenCV)
app/ui                  theme, widgets, arena, pages, main window
data/                   bundled knowledge JSON
build/aim_ai.spec       PyInstaller spec
tools/                  knowledge generators, screenshots, ZIP packager
docs/                   architecture report, install guide, status report
```

AIM.AI is not affiliated with or endorsed by Riot Games. Game, map, agent and ability
names belong to Riot Games and are used for reference only.
