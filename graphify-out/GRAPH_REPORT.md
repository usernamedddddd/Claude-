# Graph Report - Claude-  (2026-12-18)

## Corpus Check
- 55 files · ~31,307 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 5 file(s) not represented in the graph (top: (none) 2, .webmanifest 2, .toml 1)

## Summary
- 683 nodes · 1637 edges · 33 communities (20 shown, 13 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 128 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7218c406`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- bot.py
- sources.py
- Bot
- test_finder_cli.py
- web/app.js
- entry
- finder.py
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
- dealbot/cli.py
- partsflip/app.js
- test_extract_pricing.py
- bot.py
- finder.py
- Http
- Deal
- PartsFlip GY
- test_bot.py
- memebot/cli.py
- safety.py
- partsflip/sw.js

## God Nodes (most connected - your core abstractions)
1. `Deal` - 34 edges
2. `PairSnapshot` - 27 edges
3. `Position` - 23 edges
4. `Portfolio` - 23 edges
5. `Http` - 22 edges
6. `Config` - 22 edges
7. `num()` - 20 edges
8. `JupiterExecutor` - 19 edges
9. `Bot` - 19 edges
10. `parse_feed()` - 19 edges

## Surprising Connections (you probably didn't know these)
- `Layout` --references--> `JupiterExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Layout` --references--> `PaperExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `make_bot()` --calls--> `PaperExecutor`  [EXTRACTED]
  tests/test_bot.py → memebot/executors.py
- `_pos()` --calls--> `Position`  [EXTRACTED]
  tests/test_risk_and_safety.py → memebot/models.py
- `make_bot()` --calls--> `Bot`  [EXTRACTED]
  tests/test_bot.py → memebot/bot.py

## Import Cycles
- None detected.

## Communities (33 total, 13 thin omitted)

### Community 0 - "bot.py"
Cohesion: 0.06
Nodes (33): EntryConfig, ExecutionConfig, ExitConfig, Executor, JupiterExecutor, PaperExecutor, Fill, PairSnapshot (+25 more)

### Community 1 - "sources.py"
Cohesion: 0.12
Nodes (18): clean_text(), feed_name(), _id(), _parse_date(), parse_feed(), parse_reddit(), _repair_xml(), _scan_feed() (+10 more)

### Community 2 - "Bot"
Cohesion: 0.16
Nodes (3): Bot, Candidate, DexScreener

### Community 3 - "test_finder_cli.py"
Cohesion: 0.11
Nodes (21): Config, load_config(), _load_file(), rank_deals(), score_deal(), fake_http(), deal(), test_category_filter() (+13 more)

### Community 4 - "web/app.js"
Cohesion: 0.06
Nodes (63): ago(), CAT, catFilter, directionsUrl(), esc(), fetchJson(), geocode(), init() (+55 more)

### Community 5 - "entry"
Cohesion: 0.04
Nodes (45): chain, entry, allowed_quote_symbols, max_age_minutes, max_liquidity_usd, max_market_cap_usd, max_price_change_m5_pct, min_age_minutes (+37 more)

### Community 6 - "finder.py"
Cohesion: 0.20
Nodes (4): DealFinder, Store, State, test_finder_end_to_end()

### Community 7 - "env"
Cohesion: 0.05
Nodes (39): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, DEALBOT_ALERT_MIN_SCORE (+31 more)

### Community 8 - "steps"
Cohesion: 0.06
Nodes (35): concurrency, cancel-in-progress, group, environment, if, needs, runs-on, steps (+27 more)

### Community 9 - "dealbot: find penny items and clearance deals near you"
Cohesion: 0.20
Nodes (9): Alerts on your phone, dealbot: find penny items and clearance deals near you, Hourly alerts on your phone, with no computer running, How it works, Layout, On your phone (iPhone or Android), Price-tag cheat sheet (`dealbot decode`), Quick start (computer) (+1 more)

### Community 20 - "dealbot/cli.py"
Cohesion: 0.22
Nodes (14): display(), cmd_deals(), cmd_decode(), cmd_export(), cmd_stores(), cmd_test_alert(), cmd_tips(), cmd_watch() (+6 more)

### Community 21 - "partsflip/app.js"
Cohesion: 0.07
Nodes (77): breakdownHtml(), day(), dbp, delPhotos(), esc(), fillSettings(), fillShipmentSelect(), form (+69 more)

### Community 22 - "test_extract_pricing.py"
Cohesion: 0.13
Nodes (15): Chain, chain_for_osm(), detect_chains(), categorize(), find_prices(), mentions_location(), _cents(), decode_price() (+7 more)

### Community 23 - "bot.py"
Cohesion: 0.27
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 24 - "finder.py"
Cohesion: 0.17
Nodes (9): _matches_any(), find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), Location, test_geocode_zip() (+1 more)

### Community 26 - "Deal"
Cohesion: 0.15
Nodes (13): build(), export(), is_store_deal(), enrich(), Deal, Sources, run(), SourceStatus (+5 more)

### Community 27 - "PartsFlip GY"
Cohesion: 0.50
Nodes (3): PartsFlip GY, Run, Test

### Community 28 - "test_bot.py"
Cohesion: 0.21
Nodes (6): Config, make_bot(), Market, raw_pair(), test_buys_safe_token_skips_unsafe_and_takes_profit(), test_liquidity_pull_triggers_exit()

### Community 29 - "memebot/cli.py"
Cohesion: 0.29
Nodes (6): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge()

### Community 30 - "safety.py"
Cohesion: 0.36
Nodes (5): SafetyConfig, evaluate_report(), RugCheck, SafetyVerdict, test_safety_verdicts()

## Knowledge Gaps
- **2 isolated node(s):** `dealbot`, `memebot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 249 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Deal` connect `Deal` to `sources.py`, `test_finder_cli.py`, `finder.py`, `dealbot/cli.py`, `test_extract_pricing.py`, `finder.py`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `Deal` (e.g. with `build()` and `is_store_deal()`) actually correct?**
  _`Deal` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `bot.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0608250526949714 - nodes in this community are weakly interconnected._
- **Why does `JupiterExecutor` connect `bot.py` to `memebot/cli.py`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `PairSnapshot` (e.g. with `Candidate` and `DexScreener`) actually correct?**
  _`PairSnapshot` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11764705882352941 - nodes in this community are weakly interconnected._