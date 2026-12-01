## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- When graphify-out/graph.json exists, run `graphify query "<question>"` before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. Read raw files only for lines the graph or an earlier read already located. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. When the answer is under a Markdown heading, `graphify section "<heading>"` prints that section's text, so the .md need not be opened. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.

## Claude Code add-ons

This repo enables four add-ons in `.claude/settings.json`. Use them whenever the task fits; do not wait to be asked.

- **Superpowers** — the default workflow for any change:
  - New feature or behavior change: `brainstorming` → `writing-plans` → `test-driven-development` → `requesting-code-review` → `verification-before-completion` → `finishing-a-development-branch`.
  - Bug or failing test: `systematic-debugging` first, then a failing test before the fix.
  - Independent subtasks: `dispatching-parallel-agents` or `subagent-driven-development`.
  - Small, obvious edits (typos, one-line config) can skip brainstorming and planning, but still verify before calling them done.
- **Ponytail** — always on. Write only what the task needs, prefer the standard library, and never cut validation, error handling or security. Use `/ponytail-review` on diffs and `/ponytail-audit` / `/ponytail-debt` when asked about code quality.
- **Graphify** — first stop for finding code: run `graphify query` before grepping or reading files (rules above). After changing code, run `graphify update .` and commit the refreshed `graphify-out/graph.json` and `GRAPH_REPORT.md`.
- **Understand Anything** — for explaining and reviewing, not quick lookups:
  - `/understand-explain` or `/understand-chat` for "how does X work" explanations, `/understand-onboard` for a project tour.
  - `/understand-diff` before opening a pull request, to report impact.
  - These need `.ua/knowledge-graph.json`. If it is missing, run `/understand` once (it uses model tokens). Leave auto-update off.
