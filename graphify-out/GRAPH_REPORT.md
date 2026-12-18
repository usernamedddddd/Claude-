# Graph Report - Claude-  (2026-12-18)

## Corpus Check
- 55 files · ~36,236 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 5 file(s) not represented in the graph (top: (none) 2, .webmanifest 2, .toml 1)

## Summary
- 721 nodes · 1791 edges · 35 communities (19 shown, 16 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 129 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `abde58f6`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- PairSnapshot
- sources.py
- dealbot/cli.py
- test_finder_cli.py
- web/app.js
- entry
- JupiterExecutor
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
- DealFinder
- partsflip/app.js
- finder.py
- test_bot.py
- Deal
- Http
- bot.py
- PartsFlip GY
- test_extract_pricing.py
- Bot
- Portfolio
- memebot/cli.py
- partsflip/sw.js

## God Nodes (most connected - your core abstractions)
1. `Deal` - 34 edges
2. `num()` - 27 edges
3. `PairSnapshot` - 27 edges
4. `render()` - 24 edges
5. `Position` - 23 edges
6. `Portfolio` - 23 edges
7. `Http` - 22 edges
8. `Config` - 22 edges
9. `Bot` - 19 edges
10. `JupiterExecutor` - 19 edges

## Surprising Connections (you probably didn't know these)
- `Layout` --references--> `PaperExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Layout` --references--> `JupiterExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `make_snap()` --calls--> `PairSnapshot`  [EXTRACTED]
  tests/conftest.py → memebot/models.py
- `make_bot()` --calls--> `Bot`  [EXTRACTED]
  tests/test_bot.py → memebot/bot.py
- `test_buy_signs_and_sends()` --calls--> `ExecutionConfig`  [EXTRACTED]
  tests/test_jupiter.py → memebot/config.py

## Import Cycles
- None detected.

## Communities (35 total, 16 thin omitted)

### Community 0 - "PairSnapshot"
Cohesion: 0.13
Nodes (24): EntryConfig, ExitConfig, entry_rejection(), exit_signal(), ExitSignal, Going live (only after paper results convince you), How it works, Layout (+16 more)

### Community 1 - "sources.py"
Cohesion: 0.12
Nodes (16): clean_text(), _matches_any(), feed_name(), _id(), _parse_date(), parse_feed(), _repair_xml(), _scan_feed() (+8 more)

### Community 2 - "dealbot/cli.py"
Cohesion: 0.19
Nodes (15): Chain, display(), cmd_deals(), cmd_decode(), cmd_export(), cmd_stores(), cmd_test_alert(), cmd_tips() (+7 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.13
Nodes (20): Config, load_config(), _load_file(), rank_deals(), fake_http(), deal(), test_category_filter(), test_cli_decode() (+12 more)

### Community 4 - "web/app.js"
Cohesion: 0.06
Nodes (63): ago(), CAT, catFilter, directionsUrl(), esc(), fetchJson(), geocode(), init() (+55 more)

### Community 5 - "entry"
Cohesion: 0.04
Nodes (45): chain, entry, allowed_quote_symbols, max_age_minutes, max_liquidity_usd, max_market_cap_usd, max_price_change_m5_pct, min_age_minutes (+37 more)

### Community 7 - "env"
Cohesion: 0.05
Nodes (39): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, DEALBOT_ALERT_MIN_SCORE (+31 more)

### Community 8 - "steps"
Cohesion: 0.06
Nodes (35): concurrency, cancel-in-progress, group, environment, if, needs, runs-on, steps (+27 more)

### Community 9 - "dealbot: find penny items and clearance deals near you"
Cohesion: 0.20
Nodes (9): Alerts on your phone, dealbot: find penny items and clearance deals near you, Hourly alerts on your phone, with no computer running, How it works, Layout, On your phone (iPhone or Android), Price-tag cheat sheet (`dealbot decode`), Quick start (computer) (+1 more)

### Community 20 - "DealFinder"
Cohesion: 0.26
Nodes (4): DealFinder, Store, State, test_finder_end_to_end()

### Community 21 - "partsflip/app.js"
Cohesion: 0.05
Nodes (116): breakdownHtml(), day(), dbp, delPhotos(), esc(), feeOf(), fillSettings(), fillShipmentSelect() (+108 more)

### Community 22 - "finder.py"
Cohesion: 0.20
Nodes (10): score_deal(), find_stores(), geocode(), haversine_miles(), overpass_query(), parse_overpass(), Location, test_geocode_zip() (+2 more)

### Community 23 - "test_bot.py"
Cohesion: 0.15
Nodes (11): Config, SafetyConfig, evaluate_report(), RugCheck, SafetyVerdict, make_bot(), Market, raw_pair() (+3 more)

### Community 24 - "Deal"
Cohesion: 0.15
Nodes (11): build(), export(), is_store_deal(), Deal, parse_reddit(), Sources, run(), SourceStatus (+3 more)

### Community 26 - "bot.py"
Cohesion: 0.15
Nodes (8): Candidate, ExecutionConfig, Executor, PaperExecutor, Fill, PairSnapshot, Position, momentum_score()

### Community 27 - "PartsFlip GY"
Cohesion: 0.50
Nodes (3): PartsFlip GY, Run, Test

### Community 28 - "test_extract_pricing.py"
Cohesion: 0.13
Nodes (18): chain_for_osm(), detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), _cents(), decode_price() (+10 more)

### Community 30 - "Portfolio"
Cohesion: 0.29
Nodes (10): cmd_status(), RiskConfig, ClosedTrade, open_rejection(), Portfolio, _pos(), test_cooldown_blacklist_and_daily_loss(), test_exposure_limit() (+2 more)

### Community 31 - "memebot/cli.py"
Cohesion: 0.21
Nodes (6): _build(), cmd_run(), cmd_scan(), main(), load_config(), _merge()

## Knowledge Gaps
- **2 isolated node(s):** `dealbot`, `memebot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 250 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Deal` connect `Deal` to `sources.py`, `dealbot/cli.py`, `test_finder_cli.py`, `DealFinder`, `finder.py`, `test_extract_pricing.py`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `Deal` (e.g. with `build()` and `is_store_deal()`) actually correct?**
  _`Deal` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `PairSnapshot` be split into smaller, more focused modules?**
  _Cohesion score 0.13306451612903225 - nodes in this community are weakly interconnected._
- **Why does `JupiterExecutor` connect `JupiterExecutor` to `PairSnapshot`, `test_jupiter.py`, `bot.py`, `memebot/cli.py`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `PairSnapshot` (e.g. with `Candidate` and `DexScreener`) actually correct?**
  _`PairSnapshot` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11822660098522167 - nodes in this community are weakly interconnected._