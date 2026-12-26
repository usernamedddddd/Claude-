# Graph Report - Claude-  (2026-12-26)

## Corpus Check
- 56 files · ~43,052 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 5 file(s) not represented in the graph (top: (none) 2, .webmanifest 2, .toml 1)

## Summary
- 774 nodes · 1946 edges · 35 communities (23 shown, 12 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 129 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `628a2cdd`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- PairSnapshot
- sources.py
- dealbot/cli.py
- test_finder_cli.py
- web/app.js
- entry
- browser.e2e.mjs
- env
- steps
- dealbot: find penny items and clearance deals near you
- FakeHttp
- package.json
- CLAUDE.md
- .claude/CLAUDE.md
- web/sw.js
- dealbot
- memebot
- DealFinder
- partsflip/app.js
- gyd
- bot.py
- Deal
- Http
- dealbot/tests/conftest.py
- PartsFlip GY
- test_extract_pricing.py
- partsflip/sw.js
- partsflip/logic.js
- renderOutgoing
- renderSales
- num
- export.py

## God Nodes (most connected - your core abstractions)
1. `num()` - 40 edges
2. `Deal` - 34 edges
3. `PairSnapshot` - 27 edges
4. `render()` - 27 edges
5. `Position` - 23 edges
6. `Portfolio` - 23 edges
7. `Http` - 22 edges
8. `Config` - 22 edges
9. `JupiterExecutor` - 19 edges
10. `Bot` - 19 edges

## Surprising Connections (you probably didn't know these)
- `Layout` --references--> `PaperExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `Layout` --references--> `JupiterExecutor`  [INFERRED]
  README.md → memebot/executors.py
- `test_buy_signs_and_sends()` --calls--> `ExecutionConfig`  [EXTRACTED]
  tests/test_jupiter.py → memebot/config.py
- `pos()` --calls--> `Position`  [EXTRACTED]
  tests/test_strategy.py → memebot/models.py
- `test_entry_filters_reject()` --calls--> `EntryConfig`  [EXTRACTED]
  tests/test_strategy.py → memebot/config.py

## Import Cycles
- None detected.

## Communities (35 total, 12 thin omitted)

### Community 0 - "PairSnapshot"
Cohesion: 0.07
Nodes (28): EntryConfig, ExitConfig, JupiterExecutor, PairSnapshot, entry_rejection(), exit_signal(), ExitSignal, momentum_score() (+20 more)

### Community 1 - "sources.py"
Cohesion: 0.13
Nodes (17): clean_text(), feed_name(), _id(), _parse_date(), parse_feed(), _repair_xml(), _scan_feed(), _tag() (+9 more)

### Community 2 - "dealbot/cli.py"
Cohesion: 0.14
Nodes (20): Chain, display(), cmd_deals(), cmd_decode(), cmd_export(), cmd_stores(), cmd_test_alert(), cmd_tips() (+12 more)

### Community 3 - "test_finder_cli.py"
Cohesion: 0.18
Nodes (16): Config, load_config(), _load_file(), _matches_any(), rank_deals(), score_deal(), deal(), test_category_filter() (+8 more)

### Community 4 - "web/app.js"
Cohesion: 0.07
Nodes (63): ago(), CAT, catFilter, directionsUrl(), esc(), fetchJson(), geocode(), init() (+55 more)

### Community 5 - "entry"
Cohesion: 0.04
Nodes (45): chain, entry, allowed_quote_symbols, max_age_minutes, max_liquidity_usd, max_market_cap_usd, max_price_change_m5_pct, min_age_minutes (+37 more)

### Community 6 - "browser.e2e.mjs"
Cohesion: 0.14
Nodes (3): { chromium }, root, types

### Community 7 - "env"
Cohesion: 0.05
Nodes (39): env, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, DEALBOT_ALERT_MIN_SCORE (+31 more)

### Community 8 - "steps"
Cohesion: 0.06
Nodes (41): concurrency, cancel-in-progress, group, environment, if, needs, runs-on, steps (+33 more)

### Community 9 - "dealbot: find penny items and clearance deals near you"
Cohesion: 0.20
Nodes (9): Alerts on your phone, dealbot: find penny items and clearance deals near you, Hourly alerts on your phone, with no computer running, How it works, Layout, On your phone (iPhone or Android), Price-tag cheat sheet (`dealbot decode`), Quick start (computer) (+1 more)

### Community 20 - "DealFinder"
Cohesion: 0.17
Nodes (10): DealFinder, find_stores(), haversine_miles(), overpass_query(), parse_overpass(), Location, Store, State (+2 more)

### Community 21 - "partsflip/app.js"
Cohesion: 0.06
Nodes (43): backup(), blobToDataUrl(), dbp, delPhotos(), delUnused(), download(), expenses, expForm (+35 more)

### Community 22 - "gyd"
Cohesion: 0.29
Nodes (10): breakdownHtml(), formData(), ideaList(), tiersHtml(), updatePreview(), updateQuick(), gyd(), priceTiers() (+2 more)

### Community 23 - "bot.py"
Cohesion: 0.05
Nodes (35): Bot, Candidate, _build(), cmd_run(), cmd_scan(), cmd_status(), main(), Config (+27 more)

### Community 24 - "Deal"
Cohesion: 0.26
Nodes (6): Deal, parse_reddit(), Sources, run(), SourceStatus, test_fetch_all_reports_status_and_dedupes()

### Community 25 - "Http"
Cohesion: 0.28
Nodes (3): geocode(), Http, test_geocode_zip()

### Community 27 - "PartsFlip GY"
Cohesion: 0.50
Nodes (3): PartsFlip GY, Run, Test

### Community 28 - "test_extract_pricing.py"
Cohesion: 0.13
Nodes (18): chain_for_osm(), detect_chains(), categorize(), enrich(), find_prices(), mentions_location(), _cents(), decode_price() (+10 more)

### Community 35 - "partsflip/logic.js"
Cohesion: 0.11
Nodes (34): openReceipt(), batchInfo(), batchOfItems(), CHANNELS, CONDITIONS, COUNTRIES, COURIERS, DEFAULT_SETTINGS (+26 more)

### Community 36 - "renderOutgoing"
Cohesion: 0.15
Nodes (21): esc(), renderIdeas(), renderIncoming(), renderMore(), renderOutgoing(), renderShip(), renderSources(), show() (+13 more)

### Community 37 - "renderSales"
Cohesion: 0.14
Nodes (16): day(), feeOf(), fillSettings(), load(), openSale(), renderSales(), save(), setDutyPlaceholders() (+8 more)

### Community 40 - "num"
Cohesion: 0.24
Nodes (27): render(), backupDue(), buyers(), byChannel(), floorPrice(), keptQty(), landedCost(), leftOf() (+19 more)

### Community 42 - "export.py"
Cohesion: 0.16
Nodes (4): build(), export(), is_store_deal(), test_export_keeps_store_deals_only()

## Knowledge Gaps
- **2 isolated node(s):** `dealbot`, `memebot`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 269 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **12 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Deal` connect `Deal` to `sources.py`, `dealbot/cli.py`, `test_finder_cli.py`, `DealFinder`, `test_extract_pricing.py`, `export.py`?**
  _High betweenness centrality (0.016) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `Deal` (e.g. with `build()` and `is_store_deal()`) actually correct?**
  _`Deal` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `dealbot`, `memebot` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `PairSnapshot` be split into smaller, more focused modules?**
  _Cohesion score 0.06861239119303636 - nodes in this community are weakly interconnected._
- **Why does `JupiterExecutor` connect `PairSnapshot` to `bot.py`?**
  _High betweenness centrality (0.014) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `PairSnapshot` (e.g. with `Candidate` and `DexScreener`) actually correct?**
  _`PairSnapshot` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `sources.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12688172043010754 - nodes in this community are weakly interconnected._