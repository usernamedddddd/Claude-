# UI redesign — implementation report

Source: `AIM_AI_V3_UI_HANDOFF.zip` (design handoff + UI brief), implemented 2026-12-03.

## What changed

- **Theme** (`app/ui/theme.py`): handoff palette (app_bg #0B0D11, sidebar #08090C,
  cards #11141A, raised #171B22, hover #202630, border #292F39, crimson #E0193A /
  #FF3355 / #50101D, text #F1F3F6, muted #929AA6, success/warning/danger/info, role
  colours). Old token names stay as aliases. Cards 12 px radius; KPI tiles with a crimson
  top edge; primary / secondary / danger buttons with hover, pressed, focus and disabled
  states; inputs with focus ring; custom combo/spin arrows and checkbox tick
  (`assets/icons/*.svg`); styled sliders, tabs (incl. overflow arrows), tables, lists,
  scrollbars, progress bars, tooltips, menus.
- **Shell** (`app/ui/main_window.py`): 220 px sidebar with group labels (Overview,
  Training, Knowledge, Progress, System) in the existing order; footer
  "STANDALONE · LOCAL FIRST" + patch/app version; page header bar with title, context
  line and status chips (AI mode, local first, knowledge patch); colour-coded toasts in
  the status bar (success / warning / error / info), auto-hiding, non-blocking.
- **Components** (`app/ui/widgets.py`): `EmptyHint` overlay for empty lists/tables,
  `vscroll` fixed-width scrolling columns, page bodies without duplicate titles.
- **Pages**: every page has a header title + context line; deliberate empty states
  (recent sessions, analytics table, lineups, strategies, playbook, notes editors,
  coach chat, Game Sense idle); coach answers labelled "offline coach" or "local
  model"; Settings connection test disables itself while running; quick-ask buttons and
  long labels shortened so nothing overflows.
- **Responsive**: every page fits the 1100×700 minimum without horizontal scrolling
  (Aim Lab and finder side columns scroll; Start / Stop / Full screen stay pinned and
  visible); checked at 1440×900 and 1920×1080.

## Deliberate deviation from the handoff

The handoff's navigation list (12 items with "Sens Finder" as its own page) predates two
later requests: the finder was moved into the Aim Lab ("Find my sensitivity" tab) and the
Game Sense page was added. Both are kept; navigation is Command Center, Aim Lab, Game
Sense, Analytics, AI Coach, Map Intelligence, Agents, Lineup Lab, Strategy Builder,
Playbook, Daily Missions, Settings. The old "sens" route opens the finder tab.

## Bugs found while testing the redesign (fixed)

- At 1440×900 the Aim Lab Start button sat below the fold of the controls column.
  Actions are now pinned below the scrolling options.
- Selecting a 2D drill and starting in the same instant ended the run when the arena was
  laid out. During the countdown the run now re-fits to the new size; a resize after the
  countdown still ends the run cleanly.
- The QA script exited silently on an uncaught error; it now prints it.

## Tests

- `pytest`: 89 passed.
- `tools/qa_xvfb.py` on a real X display with real mouse/keyboard input: no problems.
- Layout checks at 1100×700, 1440×900, 1920×1080 (all pages fit, no horizontal scroll).
- No whole-page opacity/fade effects; nothing is drawn over a live arena.

## Unchanged constraints

No game file, process, memory or anti-cheat access; no input automation or overlays;
local-first AI; UNKNOWN / DISPUTED markers and source links kept; user data separate from
bundled knowledge; no database schema change in this work.
