# AIM.AI V3 — Architecture, Migration Report and Status

## 1. Inspection and migration report (2026-12-01)

* The repository (`usernamedddddd/claude-`) contained two unrelated Python projects
  (`dealbot/`, `memebot/`) and no AIM.AI code.
* `AIM_AI_Valorant_V2.zip` was searched for across the filesystem and was **not present**.
  No V2 source could be migrated.
* V3 was therefore built fresh. The V2 concepts listed in the hand-off were re-implemented:

| V2 concept | V3 location |
|---|---|
| Sensitivity calculator, cm/360 | `app/aim_engine/sensitivity.py`, Settings page |
| Flick and tracking exercises | `app/aim_engine/exercises.py`, `session.py`, Aim Lab |
| Crosshair customisation | Settings page, `app/ui/aim_arena.draw_crosshair` |
| Hit/miss heatmaps | `metrics.heatmap`, Aim Lab + Analytics |
| Performance comparisons | `Analytics.compare`, Analytics page |
| Training plans | `Coach.daily_plan`, AI Coach page |
| SQLite storage | `app/database/db.py` with migrations |
| Dark desktop UI | `app/ui/theme.py` |

If the V2 archive turns up, its training history can be brought in by writing an export
file in the format produced by `Database.export_json` and importing it.

## 2. Architecture

```
               ┌───────────── app/ui (PySide6) ─────────────┐
               │ MainWindow → lazily built pages            │
               │ AimArena (QWidget, 125 Hz QTimer)          │
               └───────────────┬────────────────────────────┘
                               │ AppContext (app/core/context.py)
   ┌──────────────┬────────────┼─────────────┬──────────────┬─────────────┐
   │ Analytics    │ Knowledge  │ Lineup/Strat/│ Progression  │ Coach       │
   │ (history,    │ (bundled   │ Playbook     │ (missions,   │ (rules +    │
   │  reports)    │  JSON +    │ repos        │  XP, quizzes)│  local LLM) │
   │              │  notes)    │              │              │             │
   └──────┬───────┴─────┬──────┴──────┬───────┴──────┬───────┴──────┬──────┘
          └─────────────┴── Database (SQLite, WAL, user_version migrations)
   aim_engine: Qt-free AimSession + metrics (unit-tested without a display)
   core/tasks.run_async: QThreadPool jobs for LLM calls, hardware probe, video analysis
```

Key decisions:

* **Bundled vs user data.** Knowledge is JSON in `data/` (inside the exe bundle). User data is
  SQLite in `%APPDATA%\AIM_AI_V3`. Notes on maps/agents are keyed by id + section in
  `knowledge_notes`, so swapping the JSON never removes them.
* **Migrations.** `PRAGMA user_version` + an ordered `MIGRATIONS` list. Before upgrading an
  existing database a backup is written. A database newer than the app is refused rather
  than corrupted.
* **Qt-free engine.** `AimSession` is a pure state machine (`move`, `click`, `tick`), so
  scoring, overshoot classification and tracking maths are tested directly.
* **Non-blocking UI.** Model calls, hardware probing and video analysis run in
  `QThreadPool`; failures are delivered as signals and shown as messages.
* **Local-only AI.** `OllamaClient` refuses non-loopback endpoints unless the user opts in.
  Any error falls back to the rule-based coach. GPU usage is controlled with Ollama's
  `num_gpu` (0 = CPU).
* **No fabricated content.** No lineups, strategies, coordinates or map geometry are
  bundled. Tactical sections are user-written. Annotations use a minimap image the user
  supplies and store normalised positions.

## 3. Knowledge sources and verification

* Roster (30 agents: 9 Duelists, 7 Controllers, 7 Initiators, 7 Sentinels; newest Hush,
  patch 13.09) and Competitive pool (Abyss, Bind, Corrode, Haven, Lotus, Summit, Sunset;
  patch 13.08, Season 2026 Act 6) were cross-checked on 2026-12-01 against community
  sources listed inside the JSON files. Riot's official patch notes were not fetched
  directly.
* Ability names and keys are marked `names_cross_checked`. Harbor is marked `disputed`
  because sources disagree on Q/E after the patch 11.10 rework.
* Ability **costs** are filled only where a source reported them (Hush, Veto, Harbor's High
  Tide). All other costs show "verify in-game". Ability descriptions are short summaries
  written for AIM.AI, not exact mechanics.
* Callouts are common community names for 10 maps. Abyss, Corrode and Summit have no
  bundled callouts.

## 4. Development checklist

| Phase | Item | Status |
|---|---|---|
| 1 | App foundation, navigation, theme, settings, DB + migrations | Done |
| 2 | Map database (13 maps, rotation, callouts, notes, annotations) | Done (tactical content user-written) |
| 2 | Agent database (30 agents, roles, abilities, notes, lineups link) | Done (costs mostly unverified) |
| 3 | Lineup Laboratory (CRUD, 10 filters, images, videos, source, favourites) | Done |
| 3 | Personal Playbook (7 categories, search, favourites) | Done |
| 4 | Strategy Builder (comp, roles, sequence, annotations, export/import) | Done |
| 5 | Aim Lab (7 exercises, difficulty, custom scenarios) | Done |
| 5 | Analytics (history, heatmaps, reports, comparisons, records) | Done |
| 6 | AI Coach (rules, plan, explanations, Q&A, optional local LLM) | Done |
| 7 | Daily missions, quizzes, XP, levels, achievements, streaks | Done |
| 5+ | Aim Lab full screen; Sens Finder (camera arena + bisection) | Done |
| 8 | UI refinement, automated tests, PyInstaller spec, docs, ZIP | Done (Windows exe not built here, see §5) |

## 5. Test results and limitations

Verified in this environment (Linux container, Python 3.13, PySide6 6.12, offscreen Qt):

* `pytest`: 54 passed (engine, DB, knowledge, repos, analytics, coach incl. unreachable
  model, missions, vision, safety scan, offscreen UI tests that drive every page).
* PyInstaller one-folder build of `build/aim_ai.spec` succeeded on Linux and the frozen app
  started, created its database and ran until stopped.
* Every page was rendered and visually checked through offscreen screenshots.

Not verified here — needs a Windows machine:

* Launching on Windows 10/11 and building the `.exe` with `build_windows.bat`.
* Real mouse feel in the arena at high refresh rates (the arena ticks at ~125 Hz with a
  precise timer; paint rate follows the display).
* A real Ollama model answering (only the failure/fallback path was exercised).
* `nvidia-smi`/PyTorch GPU detection on the RTX 3080.

Known limitations:

* The Sens Finder reads mouse motion by re-centring the cursor in its own window. One
  pixel equals one mouse count only with Windows pointer speed 6/11 and "Enhance pointer
  precision" off (the page says so). It does not use raw input, so very high polling rates
  may lose sub-pixel motion. Not verified on real hardware here (offscreen Qt cannot move
  or grab the cursor).
* The Aim Lab arena uses the desktop cursor position, not raw input with pointer lock, so it is
  not a 1:1 match for in-game sensitivity. The cm/360 calculator is separate.
* Coach thresholds are fixed heuristics, not a trained model.
* Recording review is a motion-activity timeline, not round/kill detection.
* No application icon is shipped (`assets/aimai.ico` is picked up automatically if added).
* The knowledge snapshot will age; update the generators in `tools/` and bump
  `knowledge_version` after patches.
