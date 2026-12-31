## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- When graphify-out/graph.json exists, run `graphify query "<question>"` before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. Read raw files only for lines the graph or an earlier read already located. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. When the answer is under a Markdown heading, `graphify section "<heading>"` prints that section's text, so the .md need not be opened. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.

## Claude Code add-ons

These add-ons are enabled in `.claude/settings.json` and installed by the "Claude- graphify" cloud environment (gstack is installed by the environment only). Use them whenever the task fits; do not wait to be asked.

- **Superpowers** — the default workflow for any change:
  - New feature or behavior change: `brainstorming` → `writing-plans` → `test-driven-development` → `requesting-code-review` → `verification-before-completion` → `finishing-a-development-branch`.
  - Bug or failing test: `systematic-debugging` first, then a failing test before the fix.
  - Independent subtasks: `dispatching-parallel-agents` or `subagent-driven-development`.
  - Small, obvious edits (typos, one-line config) can skip brainstorming and planning, but still verify before calling them done.
- **Ponytail** — always on, at the `lite` level by default (set in `~/.config/ponytail/config.json` by the cloud environments). Write only what the task needs, prefer the standard library, and never cut validation, error handling or security. Use `/ponytail-review` on diffs and `/ponytail-audit` / `/ponytail-debt` when asked about code quality.
- **Graphify** — first stop for finding code: run `graphify query` before grepping or reading files (rules above). After changing code, run `graphify update .` and commit the refreshed `graphify-out/graph.json` and `GRAPH_REPORT.md`.
- **Understand Anything** — for explaining and reviewing, not quick lookups:
  - `/understand-explain` or `/understand-chat` for "how does X work" explanations, `/understand-onboard` for a project tour.
  - `/understand-diff` before opening a pull request, to report impact.
  - These need `.ua/knowledge-graph.json`. If it is missing, run `/understand` once (it uses model tokens). Leave auto-update off.
- **gstack** — specialist jobs only. Superpowers stays the default process for planning, building, debugging and code review; do not use gstack's planning or review skills (`/gstack-office-hours`, `/gstack-plan-*`, `/gstack-autoplan`, `/gstack-review`) unless the user asks for them by name. Use gstack for:
  - **QA:** `/gstack-qa` to test the dealbot web page, API or CLI and fix what it finds; `/gstack-qa-only` to report without fixing. The first browser run installs its Chromium.
  - **Security audits:** gstack removed its `/cso` audit skill, so use Claude Code's built-in `/security-review` (or audit the code directly for security problems) when the user asks for a security check, and before shipping changes to secrets, auth, network calls or trading/wallet code.
  - **Design review:** `/gstack-design-review` for visual and UX problems in `dealbot/web`.
  - **Shipping:** `/gstack-ship` when the user asks to ship or release. It still follows this session's git rules: push only to the assigned branch, and open a pull request only when asked.
  - gstack's destructive-command guard is always on; if it blocks a command, stop and ask the user.
  - For web browsing, keep using the normal tools; gstack's browser is for `/gstack-qa` and design review.
- **Caveman** — always on. Keep replies terse; code, commands, paths, numbers and exact errors stay verbatim. Switch to normal prose for anything the user must act on carefully (security warnings, irreversible steps, decisions) and when the user says "normal mode". Use `/caveman-commit` style only if it fits the repo's existing commit messages.
- **claude-mem** — runs by itself, recording each session. At the start of a task, check its injected context and use its search (`smart_search`, `smart_outline`) for past decisions before re-deriving them; save a note with `save_memory` when the user states a lasting preference or a decision. In cloud sessions its memory resets with the machine, so anything that must last also goes in this file or the repo. Its analytics are off; do not turn them on or sign in to cmem.ai.
- **Anthropic example skills** — use the matching skill when a task fits: `webapp-testing` for quick Playwright checks of `dealbot/web` (gstack's `/gstack-qa` for full QA passes), `frontend-design` for new UI work, `mcp-builder` for MCP servers, `skill-creator` for new skills, `doc-coauthoring` for long docs. Skip the art, GIF, brand and theme skills unless asked.
- **Watch** (`claude-video`) — `/watch:watch` turns a video URL or local file into timestamped frames and a caption transcript. Run it automatically, without being asked, whenever the user pastes a link that is or may hold a video (YouTube, TikTok, Reels, X posts, direct video files) or shares a video file; with no question, summarize the video. Handle links with no video (repos, articles, shops) the normal way. Keep the `local` engine; the Gemini engine and the Groq/OpenAI transcription backends send the video or its audio to a third party, so use them only if the user asks. Needs `ffmpeg` and `yt-dlp`; URLs work only for hosts the environment's network allows, so ask for the file otherwise.
- **ContentSkills** (`contentskills`, by Blotato; replaces the older `blotato` plugin) — use automatically, without being asked, for all content creation (posts, captions, hooks, scripts, carousels, repurposing): `/contentskills:content-coach` when the user doesn't know what to post, `/contentskills:post-writer`, `/contentskills:post-grader`, `/contentskills:viral-hooks`, `/contentskills:repurpose`, `/contentskills:brand-brief`, `/contentskills:post-scheduler`.
  - The skills use `contentskills_*` tools from a local server (`http://localhost:4100/mcp`, web app on port 3000). The environment installs it in `~/contentskills` and a SessionStart hook starts it. If the tools are missing, search for them with ToolSearch, which reconnects the server; if it is not running, run `npm start` there in the background first.
  - Its data (`~/contentskills/.data`, brand brief included) is lost with a cloud machine. This repo is public: do not commit a brand brief or drafts unless the user asks.
  - Making a final video needs the user's approval in the web app, which they cannot open from a cloud session. Never approve for them; for video work, tell them to run ContentSkills on their own computer.
  - Scheduling needs the separate Blotato connector (`https://mcp.blotato.com/mcp`, paid plan). Publish or schedule only when the user asks.
  - `/contentskills:generate` makes paid kie.ai clips and needs `KIE_API_KEY`; quote the cost and get a yes before every paid run.
- **OpenMontage** — video production lives in its own private repo (`usernamedddddd/openmontage`) and the "OpenMontage" cloud environment, not here. If the user asks for a video, tell them to start a session on that repo in that environment.

## Channel playbook

`tiktok_studio/MONETIZE.md` is how every channel (TikTok, Facebook Reels, YouTube Shorts) is run, for every video
format. The owner set it from reference videos. Follow it for any new video, format or posting change.
