# Phase 1: market research and niche selection

Researched 2026-12-14 with web search. Most figures come from research firms or
vendor blogs with different methods. Treat them as direction, not fact, and
check them against your own supplier quotes and ad results.

## What the numbers say

### Customer acquisition cost sets the minimum price

Paid social is the main traffic source for a new store, and in 2026 it is not cheap:

| Channel | Median cost per purchase | Source |
|---|---|---|
| TikTok (DTC panel, 5,900+ brands) | $17.07 (CPM $4.08, conversion rate 1.56%, ROAS 1.51) | Triple Whale via [topgrowthmarketing](https://topgrowthmarketing.com/dtc-ecommerce-benchmarks/tiktok-ads-benchmarks/) |
| Meta, e-commerce (Nov 2025 to Oct 2026) | $39.73 (CPM $15.72) | [Triple Whale](https://triplewhale.com/blog/facebook-ads-benchmarks) |
| Meta, DTC panel of 15 brands | $49.04 | [topgrowthmarketing](https://topgrowthmarketing.com/dtc-ecommerce-benchmarks/meta-ads-benchmarks/) |

At a $20 acquisition cost, a $15 impulse product loses money on every
first order. The pricing engine therefore defaults to $20 ad cost per order
(`DROPSHIP_AD_COST_PER_ORDER=2000`), and the scorer penalises products that
would have to sell far above the market price to cover it. This is the most
important finding: **choose products that can carry a $40-$80 price**, or
plan for repeat purchases that spread the acquisition cost.

### Return rates by category

| Category | Typical online return rate | Sources |
|---|---|---|
| Apparel | 25-40% | [ShipNetwork](https://www.shipnetwork.com/post/return-rates-by-industry), [Statista](https://statista.com/chart/34373/most-returned-product-categories-purchased-online) |
| Electronics | 8-15% | [Red Stag](https://redstagfulfillment.com/average-return-rates-for-ecommerce/), [ECDB](https://ecdb.com/blog/e-commerce-return-rate-by-category/5252) |
| Home and furniture | 8-23% (transit damage is a big share) | [Corso](https://www.corso.com/post-purchase-resource-center/ecommerce-return-rate-benchmarks-by-industry), [Richpanel](https://www.richpanel.com/learn/ecommerce-return-rates) |
| All US online orders | about 19-20% | NRF via [TrackingMore](https://www.trackingmore.com/blog/ecommerce-returns-benchmark) |

Returns are expensive in dropshipping: the item usually cannot go back to an
overseas supplier economically, so a return is close to a full refund. These
baselines feed `scoring.RETURN_RISK`. Pet, automotive and beauty rates there
are assumptions (no category source found); replace them with your own data.

### Market size and growth (pet)

- Pet food e-commerce: $22.1B in 2026, 7.9% CAGR to 2033 ([Grand View Research](https://www.grandviewresearch.com/industry-analysis/pet-food-ecommerce-market-report)).
- Pet care e-commerce: $38.7B (2026, [The Business Research Company](https://www.thebusinessresearchcompany.com/report/pet-care-e-commerce-global-market-report)) to $105B (2026, [Research and Markets](https://www.researchandmarkets.com/report/pet-care-e-commerce)), depending on definition.
- US online pet food and supply sales: $25.6B in 2026, up 2.3%, growth cooling and driven by existing customers spending more ([IBISWorld](https://www.ibisworld.com/united-states/industry/online-pet-food-pet-supply-sales/5086/)).
- E-commerce share of pet care in Western Europe: 23% in mid-2026, up from 20% in 2021 ([eMarketer](https://www.emarketer.com/content/infopack-pets-2026)).

### Shipping

CJdropshipping says US-warehouse stock delivers in 2-7 days and China-shipped
CJPacket averages 7-12 days to the US ([CJ](https://www.cjdropshipping.com/blogs/cj-news/CJ-s-Global-Warehouses),
[CJ US warehouses](https://blog.cjdropshipping.cn/detail/Unlock-3-Day-Delivery-with-CJ-s-New-US-Warehouses)).
These are the supplier's own claims; Shopify app reviews are mixed. The
scorer gives full shipping credit at 5 days or less and none at 20 or more.

## Niches compared

| Niche | Demand | Competition | Margin room | Returns | Shipping | Verdict |
|---|---|---|---|---|---|---|
| Fashion and accessories | high | very high | ok | 25-40% returns | sizes complicate it | avoid as a first niche |
| Electronics accessories | high | very high, commoditised | thin | 8-15% | light, easy | only with a differentiated angle |
| Home and kitchen | high | high | good | 8-23%, breakage | bulky items lose margin | good second niche |
| Automotive accessories | steady | medium | good (cited 54-71%) | low | mostly small | strong candidate |
| Fitness | seasonal (January) | high | ok | moderate | bulky gear is costly | seasonal add-on |
| Beauty | high | high, regulated claims | good | moderate | small | needs compliance care |
| **Pet supplies** | steady, non-seasonal, emotional purchase | high on cheap toys, lower on comfort and travel gear | good on $40+ items | lowish (assumed ~10%) | mixed; avoid heavy food | **selected** |

## Decision

**Start with pet supplies, focused on comfort and travel products in the
$40-$80 range** (orthopedic beds, car seat covers and hammocks, travel
carriers, feeding stations), sourced from suppliers with US stock.

Why:
1. Steady demand across the year and growing online share, so the store isn't a seasonal bet.
2. Higher-ticket comfort and travel items can absorb a $20-$40 acquisition cost; $10-$15 toys cannot.
3. Pet owners buy repeatedly, which lets email marketing recover acquisition cost.
4. Return rates are lower than apparel's, and there are no sizes beyond S/M/L for pets.

Risks: cheap pet toys are saturated (Doba calls pet products "fiercely
competitive"), heavy items like food lose margin to shipping, and some pet
products face import restrictions.

**Validate before spending:** add a CJ API key, set hunt keywords such as
`dog bed, car seat cover dog, pet carrier, cat tree`, run the product hunter,
and check that real supplier costs and stock support the price points above.
Then test 3-5 products with small TikTok budgets ($20-$30/day each) and keep
only those whose cost per purchase stays under the break-even shown in Marketing.

The system's Market Research agent recomputes niche scores from whatever
products you import, so this decision gets revisited with your own data.

## The demo data

`samples/example_feed.csv` holds illustrative products with made-up prices,
used for the demo and tests. It is not supplier data and not market evidence.
Even so, scoring it shows the pattern above: the $60 dog bed ranks first
because it is the only product that covers ad cost without being priced far
above its market.
