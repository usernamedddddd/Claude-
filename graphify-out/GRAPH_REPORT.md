# Graph Report - Claude-  (2026-12-01)

## Corpus Check
- 50 files · ~22,028 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 4 file(s) not represented in the graph (top: (none) 2, .toml 1, .webmanifest 1)

## Summary
- 588 nodes · 1366 edges · 20 communities (10 shown, 10 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 120 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `bcaa3dd7`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- bot.py
- Deal
- memebot/cli.py
- test_finder_cli.py
- app.js
- entry
- dealbot/cli.py
- env
- steps
- dealbot: find penny items and clearance deals near you
- FakeHttp
- package.json
- CLAUDE.md
- .claude/CLAUDE.md
- sw.js
- dealbot
- memebot

## God Nodes (most connected - your core abstractions)
1. `Deal` - 34 edges
2. `PairSnapshot` - 27 edges
3. `Position` - 23 edges
4. `Portfolio` - 23 edges
5. `Config` - 22 edges
6. `Http` - 22 edges
7. `parse_feed()` - 19 edges
8. `Bot` - 19 edges
9. `JupiterExecutor` - 19 edges
10. `Sources` - 18 edges

## Surprising Connections (you probably didn't know these)
- `Layout` --references--> `PaperExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Layout` --references--> `JupiterExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `make_bot()` --calls--> `PaperExecutor`  [EXTRACTED]
  tests/test_bot.py → memebot/executors.py
- `_pos()` --calls--> `Position`  [EXTRACTED]
  tests/test_risk_and_safety.py → memebot/models.py
- `test_cli_decode()` --calls--> `main()`  [EXTRACTED]
  dealbot/tests/test_finder_cli.py → dealbot/dealbot/cli.py

## Import Cycles
- None detected.

## Communities (20 total, 10 thin omitted)

### Community 0 - "bot.py"
Cohesion: 0.06
Nodes (34): Candidate, EntryConfig, ExecutionConfig, ExitConfig, Executor, JupiterExecutor, PaperExecutor, Fill (+26 more)

### Community 1 - "Deal"
Cohesion: 0.05
Nodes (43): detect_chains(), build(), export(), is_store_deal(), categorize(), clean_text(), enrich(), find_prices() (+35 more)

### Community 2 - "memebot/cli.py"
Cohesion: 0.06
Nodes (29): Bot, _build(), cmd_run(), cmd_scan(), cmd_status(), main(), Config, load_config() (+21 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.07
Nodes (36): chain_for_osm(), Config, load_config(), _load_file(), DealFinder, rank_deals(), score_deal(), find_stores() (+28 more)

### Community 4 - "app.js"
Cohesion: 0.06
Nodes (63): ago(), CAT, catFilter, directionsUrl(), esc(), fetchJson(), geocode(), init() (+55 more)

### Community 5 - "entry"
Cohesion: 0.04
Nodes (45): chain, entry, allowed_quote_symbols, max_age_minutes, max_liquidity_usd, max_market_cap_usd, max_price_change_m5_pct, min_age_minutes (+37 more)

### Community 6 - "dealbot/cli.py"
Cohesion: 0.11
Nodes (16): Chain, display(), cmd_deals(), cmd_decode(), cmd_export(), cmd_stores(), cmd_test_alert(), cmd_tips() (+8 more)

### Community 7 - "env"
Cohesion: 0.05
Nodes (39): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, DEALBOT_ALERT_MIN_SCORE (+31 more)

### Community 8 - "steps"
Cohesion: 0.06
Nodes (35): concurrency, cancel-in-progress, group, environment, if, needs, runs-on, steps (+27 more)

### Community 9 - "dealbot: find penny items and clearance deals near you"
Cohesion: 0.20
Nodes (9): Alerts on your phone, dealbot: find penny items and clearance deals near you, Hourly alerts on your phone, with no computer running, How it works, Layout, On your phone (iPhone or Android), Price-tag cheat sheet (`dealbot decode`), Quick start (computer) (+1 more)

## Knowledge Gaps
- **2 isolated node(s):** `dealbot`, `memebot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 221 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Deal` connect `Deal` to `test_finder_cli.py`, `dealbot/cli.py`?**
  _High betweenness centrality (0.029) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `Deal` (e.g. with `build()` and `is_store_deal()`) actually correct?**
  _`Deal` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `bot.py` be split into smaller, more focused modules?**
  _Cohesion score 0.055900621118012424 - nodes in this community are weakly interconnected._
- **Why does `JupiterExecutor` connect `bot.py` to `memebot/cli.py`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `PairSnapshot` (e.g. with `Candidate` and `DexScreener`) actually correct?**
  _`PairSnapshot` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `Deal` be split into smaller, more focused modules?**
  _Cohesion score 0.05348101265822785 - nodes in this community are weakly interconnected._