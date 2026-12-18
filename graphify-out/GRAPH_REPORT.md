# Graph Report - Claude-  (2026-12-18)

## Corpus Check
- 54 files · ~25,211 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 4 file(s) not represented in the graph (top: (none) 2, .toml 1, .webmanifest 1)

## Summary
- 620 nodes · 1444 edges · 28 communities (18 shown, 10 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 124 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ffbc0b4d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- PairSnapshot
- sources.py
- bot.py
- test_finder_cli.py
- web/app.js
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
- JupiterExecutor
- partsflip/app.js
- test_extract_pricing.py
- export.py
- geo.py
- Http
- Deal
- PartsFlip GY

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
- `pos()` --calls--> `Position`  [EXTRACTED]
  tests/test_strategy.py → memebot/models.py
- `test_cli_decode()` --calls--> `main()`  [EXTRACTED]
  dealbot/tests/test_finder_cli.py → dealbot/dealbot/cli.py
- `build()` --uses--> `Config`  [INFERRED]
  dealbot/dealbot/export.py → dealbot/dealbot/config.py

## Import Cycles
- None detected.

## Communities (28 total, 10 thin omitted)

### Community 0 - "PairSnapshot"
Cohesion: 0.17
Nodes (20): EntryConfig, ExitConfig, PairSnapshot, entry_rejection(), exit_signal(), ExitSignal, momentum_score(), make_snap() (+12 more)

### Community 1 - "sources.py"
Cohesion: 0.13
Nodes (16): clean_text(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml(), _scan_feed(), _tag() (+8 more)

### Community 2 - "bot.py"
Cohesion: 0.05
Nodes (34): Bot, Candidate, _build(), cmd_run(), cmd_scan(), cmd_status(), main(), Config (+26 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.10
Nodes (25): Config, load_config(), _load_file(), DealFinder, _matches_any(), rank_deals(), score_deal(), Store (+17 more)

### Community 4 - "web/app.js"
Cohesion: 0.06
Nodes (63): ago(), CAT, catFilter, directionsUrl(), esc(), fetchJson(), geocode(), init() (+55 more)

### Community 5 - "entry"
Cohesion: 0.04
Nodes (45): chain, entry, allowed_quote_symbols, max_age_minutes, max_liquidity_usd, max_market_cap_usd, max_price_change_m5_pct, min_age_minutes (+37 more)

### Community 6 - "dealbot/cli.py"
Cohesion: 0.17
Nodes (14): display(), cmd_deals(), cmd_decode(), cmd_export(), cmd_stores(), cmd_test_alert(), cmd_tips(), cmd_watch() (+6 more)

### Community 7 - "env"
Cohesion: 0.05
Nodes (39): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, DEALBOT_ALERT_MIN_SCORE (+31 more)

### Community 8 - "steps"
Cohesion: 0.06
Nodes (35): concurrency, cancel-in-progress, group, environment, if, needs, runs-on, steps (+27 more)

### Community 9 - "dealbot: find penny items and clearance deals near you"
Cohesion: 0.20
Nodes (9): Alerts on your phone, dealbot: find penny items and clearance deals near you, Hourly alerts on your phone, with no computer running, How it works, Layout, On your phone (iPhone or Android), Price-tag cheat sheet (`dealbot decode`), Quick start (computer) (+1 more)

### Community 20 - "JupiterExecutor"
Cohesion: 0.10
Nodes (9): ExecutionConfig, JupiterExecutor, Going live (only after paper results convince you), How it works, Layout, Limitations, memebot — Solana memecoin scanner & trading bot, Quick start (+1 more)

### Community 21 - "partsflip/app.js"
Cohesion: 0.20
Nodes (22): esc(), form, formData(), items, openForm(), render(), settings, sform (+14 more)

### Community 22 - "test_extract_pricing.py"
Cohesion: 0.16
Nodes (17): detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), Location, _cents(), decode_price() (+9 more)

### Community 23 - "export.py"
Cohesion: 0.20
Nodes (6): build(), export(), is_store_deal(), run(), SourceStatus, test_export_keeps_store_deals_only()

### Community 24 - "geo.py"
Cohesion: 0.20
Nodes (9): Chain, chain_for_osm(), find_stores(), haversine_miles(), overpass_query(), parse_overpass(), test_chain_for_osm(), test_haversine() (+1 more)

### Community 25 - "Http"
Cohesion: 0.25
Nodes (3): geocode(), Http, test_geocode_zip()

### Community 26 - "Deal"
Cohesion: 0.32
Nodes (4): Deal, feed_name(), Sources, test_fetch_all_reports_status_and_dedupes()

### Community 27 - "PartsFlip GY"
Cohesion: 0.50
Nodes (3): PartsFlip GY, Run, Test

## Knowledge Gaps
- **2 isolated node(s):** `dealbot`, `memebot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 229 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Deal` connect `Deal` to `sources.py`, `test_finder_cli.py`, `dealbot/cli.py`, `test_extract_pricing.py`, `export.py`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `Deal` (e.g. with `build()` and `is_store_deal()`) actually correct?**
  _`Deal` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._
- **Why does `JupiterExecutor` connect `JupiterExecutor` to `PairSnapshot`, `bot.py`?**
  _High betweenness centrality (0.022) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `PairSnapshot` (e.g. with `Candidate` and `DexScreener`) actually correct?**
  _`PairSnapshot` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `bot.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0510989010989011 - nodes in this community are weakly interconnected._