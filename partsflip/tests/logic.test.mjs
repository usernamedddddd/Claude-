// Run with: node --test partsflip/tests/*.test.mjs
import assert from "node:assert/strict";
import test from "node:test";
import { DEFAULT_SETTINGS as S, landedCost, suggestedPrice, profit, listingTitle, listingText, totals, fitment } from "../logic.js";

const pads = { name: "Front Brake Pads", make: "Toyota", model: "Axio", yearFrom: "2012", yearTo: "2017", partNo: "04465-52260", unitUsd: 6, supplierShipUsd: 20, qty: 10, weightLb: 2, condition: "new" };

test("landed cost: duty on CIF, VAT on CIF+duty", () => {
  // goods 6 + 20/10 = 8 USD, freight 2*4.5 = 9 USD, CIF 17 USD = 3570 GYD
  const c = landedCost(pads, S);
  assert.equal(c.goods, 1680);
  assert.equal(c.freight, 1890);
  assert.equal(c.duty, 714);
  assert.equal(c.vat, 600); // (3570+714)*0.14 = 599.76
  assert.equal(c.total, 4884);
});

test("bad qty and blanks do not crash or divide by zero", () => {
  assert.equal(landedCost({ unitUsd: 1, qty: 0 }, S).total, landedCost({ unitUsd: 1, qty: 1 }, S).total);
  assert.equal(landedCost({}, S).total, 0);
});

test("suggested price hits margin and rounds up", () => {
  const p = suggestedPrice(4884, S); // 4884/0.65 = 7513.8 -> 8000
  assert.equal(p, 8000);
  assert.ok((p - 4884) / p >= 0.35);
});

test("profit uses sold price over asking over suggested", () => {
  assert.equal(profit(pads, S).price, 8000);
  assert.equal(profit({ ...pads, priceGyd: 9000 }, S).price, 9000);
  assert.equal(profit({ ...pads, priceGyd: 9000, sales: [{ qty: 1, priceGyd: 8000 }, { qty: 1, priceGyd: 9000 }] }, S).price, 8500);
  assert.equal(profit({ ...pads, priceGyd: 9000, soldQty: 1, soldGyd: 8500 }, S).each, 8500 - 4884); // old saves
});

test("listing title and text", () => {
  assert.equal(fitment(pads), "Toyota Axio 2012-2017");
  assert.equal(listingTitle(pads), "Toyota Axio 2012-2017 Front Brake Pads - Brand New");
  assert.ok(listingTitle({ name: "x".repeat(150) }).length <= 100);
  const t = listingText(pads, { ...S, contact: "600-0000" });
  assert.match(t, /Price: \$8,000 GYD/);
  assert.match(t, /Part #: 04465-52260/);
  assert.match(t, /WhatsApp: 600-0000/);
  assert.doesNotMatch(t, /undefined|\n\n\n/);
});

test("totals count sold units and skip sourcing items", () => {
  const t = totals([{ ...pads, status: "listed", soldQty: 3, soldGyd: 8000 }, { ...pads, status: "sourcing" }], S);
  assert.equal(t.invested, 48840);
  assert.equal(t.sold, 3);
  assert.equal(t.revenue, 24000);
  assert.equal(t.realized, 3 * (8000 - 4884));
  assert.equal(t.stockValue, 7 * 4884);
});

import { priceTiers, maxBuyUsd, rankIdeas, topSellers, roi, IDEAS } from "../logic.js";

test("price tiers: quick < target < premium, target uses settings margin", () => {
  const t = priceTiers(4884, S);
  assert.deepEqual(t.map((x) => x.marginPct), [20, 35, 50]);
  assert.equal(t[1].price, 8000);
  assert.ok(t[0].price < t[1].price && t[1].price < t[2].price);
});

test("maxBuyUsd round-trips with landedCost", () => {
  const usd = maxBuyUsd(8000, pads, S);
  const cost = landedCost({ ...pads, unitUsd: usd }, S).total;
  assert.ok(cost <= 8000 * 0.65 + 1, `cost ${cost}`);
  assert.ok(landedCost({ ...pads, unitUsd: usd + 0.05 }, S).total > 8000 * 0.65 - 10);
  assert.equal(maxBuyUsd(100, { weightLb: 20 }, S), 0); // freight alone too much
});

test("ideas: every idea ranked, light high-demand parts beat heavy ones", () => {
  const r = rankIdeas(IDEAS, S);
  assert.equal(r.length, IDEAS.length);
  const at = (n) => r.findIndex((x) => x.name === n);
  assert.ok(at("Iridium spark plug") < at("Alternator"));
  assert.ok(r.every((x) => x.price > x.cost && x.freightShare >= 0 && x.freightShare <= 100));
});

test("top sellers sorted by profit made, unsold skipped", () => {
  const a = { ...pads, id: "a", soldQty: 2, soldGyd: 8000 };
  const b = { ...pads, id: "b", soldQty: 5, soldGyd: 7000 };
  const r = topSellers([a, b, { ...pads, id: "c", soldQty: 0 }], S);
  assert.deepEqual(r.map((x) => x.item.id), ["b", "a"]);
  assert.equal(roi(100, 150), 50);
  assert.equal(roi(0, 150), 0);
});

import { salesOf, soldQty, leftOf, applyShipments, shipmentSummary, monthly, daysToSell, fastMovers, lowStock, marketStats, whatsappLink, CONDITIONS } from "../logic.js";
const D = (y, m, d) => Date.UTC(y, m - 1, d);

test("legacy soldQty/soldGyd reads as one sale", () => {
  assert.deepEqual(salesOf({ soldQty: 2, soldGyd: 100, created: 5 }), [{ id: "legacy", date: 5, qty: 2, priceGyd: 100 }]);
  assert.deepEqual(salesOf({}), []);
  const it = { qty: 10, sales: [{ qty: 3 }, { qty: 2 }] };
  assert.equal(soldQty(it), 5);
  assert.equal(leftOf(it), 5);
});

test("per-part duty and sea freight change landed cost", () => {
  assert.equal(landedCost({ ...pads, dutyPct: 0 }, S).duty, 0);
  assert.equal(landedCost({ ...pads, dutyPct: "" }, S).duty, 714); // blank = default
  assert.equal(landedCost({ ...pads, freightMode: "sea" }, S).freight, 2 * 1.5 * 210);
  const usd = maxBuyUsd(8000, { ...pads, freightMode: "sea", dutyPct: 5 }, S);
  assert.ok(landedCost({ ...pads, unitUsd: usd, freightMode: "sea", dutyPct: 5 }, S).total <= 5201);
});

test("shipment freight and fees split by weight", () => {
  const a = { id: "a", shipmentId: "s1", weightLb: 1, qty: 10 };  // 10 lb
  const b = { id: "b", shipmentId: "s1", weightLb: 3, qty: 10 };  // 30 lb
  const c = { id: "c", weightLb: 1, qty: 1 };
  const [va, vb, vc] = applyShipments([a, b, c], [{ id: "s1", freightUsd: 100, otherGyd: 4000 }]);
  assert.equal(va.freightUsdUnit, 2.5);   // 25% of 100 over 10 units
  assert.equal(vb.freightUsdUnit, 7.5);
  assert.equal(va.shipOtherGyd, 100);
  assert.equal(vc, c);                    // not in a shipment: untouched
  assert.equal(a.freightUsdUnit, undefined); // originals not mutated
  assert.equal(landedCost(va, S).freight, Math.round(2.5 * 210));
  // no freight bill yet: keep per-lb estimate, still split fees
  const [nf] = applyShipments([a], [{ id: "s1", freightUsd: "", otherGyd: 1000 }]);
  assert.equal(nf.freightUsdUnit, undefined);
  assert.deepEqual(shipmentSummary({ id: "s1", freightUsd: 100 }, [a, b, c]), { parts: 2, units: 20, weight: 40, perLb: 2.5 });
});

test("monthly report, days to sell, fast movers", () => {
  const it = { ...pads, created: D(2026, 1, 1), listedAt: D(2026, 1, 1), sales: [
    { date: D(2026, 1, 5), qty: 2, priceGyd: 8000 }, { date: D(2026, 2, 1), qty: 1, priceGyd: 9000 }] };
  const m = monthly([it], S);
  assert.deepEqual(m.map((r) => r.month), ["2026-02", "2026-01"]);
  assert.equal(m[1].revenue, 16000);
  assert.equal(m[1].profit, 2 * (8000 - 4884));
  assert.equal(daysToSell(it), 17.5); // (4 + 31) / 2
  const slow = { ...it, id: "s", sales: [{ date: D(2026, 3, 1), qty: 1, priceGyd: 1 }] };
  assert.deepEqual(fastMovers([slow, it, pads]).map((r) => r.days), [17.5, 59]);
  assert.equal(daysToSell({ created: 1, soldQty: 1, soldGyd: 5 }), null); // old save: no real sale date
});

test("low stock only for parts that sell", () => {
  const sells = { qty: 5, sales: [{ qty: 3 }] };
  const gone = { qty: 2, sales: [{ qty: 2 }] };
  assert.deepEqual(lowStock([{ qty: 1 }, sells, gone, { qty: 10, sales: [{ qty: 1 }] }], S), [gone, sells]);
});

test("market stats use newest 5 checks", () => {
  assert.equal(marketStats({}), null);
  const checks = [1, 2, 3, 4, 5, 6].map((i) => ({ date: i, gyd: i * 1000 }));
  assert.deepEqual(marketStats({ priceChecks: checks }), { n: 5, avg: 4000, min: 2000, max: 6000, last: 6 });
});

test("conditions and WhatsApp links", () => {
  assert.equal(listingTitle({ name: "Mirror", condition: "foreign-used" }), "Mirror - Foreign Used");
  assert.match(listingText({ name: "Mirror", condition: "foreign-used" }, S), /Condition: Foreign Used/);
  assert.equal(CONDITIONS.new, "Brand New");
  assert.equal(whatsappLink("hi there", "600-1234"), "https://wa.me/5926001234?text=hi%20there");
  assert.equal(whatsappLink("x"), "https://wa.me/?text=x");
});

import { floorPrice, staleListings, matchRequests, parseRate, sortItems, searchLinks, SOURCES } from "../logic.js";

test("floor price keeps the minimum margin", () => {
  assert.equal(floorPrice(4884, S), 5500); // 4884/0.9 = 5426.7 -> 5500
  assert.ok(floorPrice(4884, S) < suggestedPrice(4884, S));
});

test("stale listings: old, unsold, not reposted; price cut never under floor", () => {
  const now = D(2026, 3, 1);
  const old = { ...pads, id: "old", status: "listed", listedAt: D(2026, 2, 1), sales: [] };
  const fresh = { ...old, id: "fresh", listedAt: D(2026, 2, 25) };
  const reposted = { ...old, id: "rep", repostedAt: D(2026, 2, 26) };
  const soldRecently = { ...old, id: "sr", sales: [{ id: "x", date: D(2026, 2, 27), qty: 1, priceGyd: 8000 }] };
  const r = staleListings([old, fresh, reposted, soldRecently, { ...old, id: "ord", status: "ordered" }], S, now);
  assert.deepEqual(r.map((x) => x.item.id), ["old"]);
  assert.equal(r[0].days, 28);
  assert.equal(r[0].asking, 8000);
  assert.equal(r[0].newPrice, 7000); // 7200 -> rounded down to 7000, above 5500 floor
  assert.equal(staleListings([{ ...old, priceGyd: 5600 }], S, now)[0].newPrice, 5500); // cut stops at floor
  assert.equal(staleListings([{ ...old, priceGyd: 5500 }], S, now)[0].newPrice, null); // already at floor
});

test("request matching", () => {
  const reqs = [
    { id: 1, want: "Side mirror, left", done: false },
    { id: 2, want: "brake pads", done: true },
    { id: 3, want: "Headlight right", done: false },
    { id: 4, want: "the new", done: false },
  ];
  assert.deepEqual(matchRequests({ name: "Side Mirror Left", make: "Toyota" }, reqs).map((r) => r.id), [1]);
  assert.deepEqual(matchRequests({ name: "Front Brake Pads" }, reqs), []); // done ones skipped
  assert.deepEqual(matchRequests({ name: "Mirror glass" }, reqs), []);     // 1 of 3 words is not enough
});

test("parseRate rejects junk", () => {
  assert.equal(parseRate({ result: "success", rates: { GYD: 209.1 } }), 209.1);
  assert.equal(parseRate({ result: "error" }), null);
  assert.equal(parseRate({ result: "success", rates: { GYD: 2 } }), null);
  assert.equal(parseRate(null), null);
});

test("sorting", () => {
  const a = { ...pads, id: "a", created: 1, priceGyd: 9000, qty: 10, sales: [] };
  const b = { ...pads, id: "b", created: 2, priceGyd: 6000, qty: 3, sales: [] };
  assert.deepEqual(sortItems([a, b], "newest", S).map((x) => x.id), ["b", "a"]);
  assert.deepEqual(sortItems([b, a], "profit", S).map((x) => x.id), ["a", "b"]);
  assert.deepEqual(sortItems([a, b], "left", S).map((x) => x.id), ["b", "a"]);
  assert.deepEqual(sortItems([b, a], "slow", S, 100).map((x) => x.id), ["a", "b"]);
});

test("sources and search links", () => {
  assert.ok(SOURCES.length >= 6 && SOURCES.every((x) => x.url.startsWith("https://")));
  const l = searchLinks("brake pads axio");
  assert.equal(l[0].url, "https://www.alibaba.com/trade/search?SearchText=brake%20pads%20axio");
});

import { IN_STAGES, OUT_STAGES, inStage, nextStage, isLate, trackingUrl, shipNet, intlOrders, intlSummary } from "../logic.js";

test("incoming stages: old arrived shipments read as arrived, next stage stops at the end", () => {
  assert.equal(inStage({}), "ordered");
  assert.equal(inStage({ arrived: 5 }), "arrived");
  assert.equal(inStage({ stage: "customs" }), "customs");
  assert.equal(nextStage(IN_STAGES, "ordered"), "paid");
  assert.equal(nextStage(IN_STAGES, "arrived"), "arrived");
  assert.equal(nextStage(OUT_STAGES, "in transit"), "delivered");
});

test("late only after the ETA day ends and before arrival", () => {
  const eta = "2027-01-10";
  assert.equal(isLate({ eta }, Date.parse("2027-01-10T20:00:00")), false);
  assert.equal(isLate({ eta }, Date.parse("2027-01-11T01:00:00")), true);
  assert.equal(isLate({ eta, stage: "arrived" }, Date.parse("2027-02-01")), false);
  assert.equal(isLate({}, Date.now()), false);
});

test("overseas sales: shipping margin counts in profit", () => {
  const it = { ...pads, sales: [
    { id: "a", date: D(2026, 5, 2), qty: 1, priceGyd: 8000, intl: { country: "Suriname", chargedGyd: 6000, paidGyd: 4500, stage: "shipped", buyerPaid: true } },
    { id: "b", date: D(2026, 5, 9), qty: 1, priceGyd: 8000, intl: { country: "Barbados", chargedGyd: 3000, paidGyd: 3500, stage: "delivered" } },
    { id: "c", date: D(2026, 5, 3), qty: 1, priceGyd: 8000 },
  ] };
  assert.equal(shipNet(it.sales[0]), 1500);
  assert.equal(shipNet(it.sales[2]), 0);
  assert.equal(totals([it], S).realized, 3 * (8000 - 4884) + 1500 - 500);
  assert.equal(monthly([it], S)[0].profit, 3 * (8000 - 4884) + 1000);
  assert.deepEqual(intlOrders([it]).map((o) => o.sale.id), ["b", "a"]);
  assert.deepEqual(intlSummary([it]), { open: 1, unpaid: 1, shipProfit: 1000, countries: 2 });
  assert.equal(trackingUrl(" LX123CN "), "https://t.17track.net/en#nums=LX123CN");
});

import { CHANNELS, saleExtra, byChannel, GLOBAL_IDEAS } from "../logic.js";

test("platform fees come off profit; sales grouped by channel", () => {
  const it = { ...pads, sales: [
    { id: "a", date: D(2026, 6, 1), qty: 2, priceGyd: 8000, channel: "eBay", feeGyd: 2000 },
    { id: "b", date: D(2026, 6, 2), qty: 1, priceGyd: 9000, channel: "FB Marketplace" },
    { id: "c", date: D(2026, 6, 3), qty: 1, priceGyd: 8000, channel: "eBay", feeGyd: 1000, intl: { chargedGyd: 3000, paidGyd: 2000 } },
  ] };
  assert.equal(saleExtra(it.sales[0]), -2000);
  assert.equal(saleExtra(it.sales[2]), 0); // +1000 shipping, -1000 fee
  const raw = 2 * (8000 - 4884) + (9000 - 4884) + (8000 - 4884);
  assert.equal(totals([it], S).realized, raw - 2000);
  assert.equal(monthly([it], S)[0].profit, raw - 2000);
  assert.deepEqual(byChannel([it]), [
    { channel: "eBay", units: 3, revenue: 24000, fees: 3000 },
    { channel: "FB Marketplace", units: 1, revenue: 9000, fees: 0 },
  ]);
  assert.ok(CHANNELS.includes("FB Marketplace") && CHANNELS.includes("eBay"));
});

test("global ideas rank and listing ship-abroad line", () => {
  const r = rankIdeas(GLOBAL_IDEAS, S);
  assert.equal(r.length, GLOBAL_IDEAS.length);
  assert.ok(r.findIndex((x) => x.name.startsWith("Remote key")) < r.findIndex((x) => x.name === "CV axle"));
  assert.ok(GLOBAL_IDEAS.every((x) => x.tip && x.usdLow < x.usdHigh));
  assert.match(listingText(pads, { ...S, shipAbroad: true }), /Ships worldwide/);
  assert.doesNotMatch(listingText(pads, S), /Ships worldwide/);
});

import { keptQty, saleRevenue, saleProfit, orderLines, receiptText, buyers, toCsv, salesCsv, expensesCsv, EXPENSE_CATS } from "../logic.js";

test("returns: restocked refund undoes the sale, write-off loses the part", () => {
  const sale = (returned) => ({ id: "s", date: D(2026, 7, 1), qty: 1, priceGyd: 8000, returned });
  assert.equal(saleProfit(sale(), 4884), 3116);
  assert.equal(saleProfit(sale({ qty: 1, refundGyd: 8000, restock: true }), 4884), 0);
  assert.equal(saleProfit(sale({ qty: 1, refundGyd: 8000, restock: false }), 4884), -4884);
  assert.equal(saleProfit(sale({ qty: 0, refundGyd: 2000 }), 4884), 1116); // partial refund, buyer keeps it
  const it = { ...pads, qty: 10, sales: [{ ...sale({ qty: 1, refundGyd: 8000, restock: true }), qty: 2 }] };
  assert.equal(soldQty(it), 1);       // one unit back on the shelf
  assert.equal(leftOf(it), 9);
  assert.equal(keptQty(it.sales[0]), 1);
  assert.equal(saleRevenue(it.sales[0]), 8000);
  assert.equal(totals([it], S).sold, 1);
  assert.equal(totals([it], S).realized, 8000 - 4884);
  assert.equal(profit(it, S).price, 8000);
});

test("expenses come off net profit, by month too", () => {
  const it = { ...pads, sales: [{ id: "a", date: D(2026, 7, 5), qty: 1, priceGyd: 8000 }] };
  const ex = [{ date: D(2026, 7, 9), amountGyd: 1000 }, { date: D(2026, 8, 1), amountGyd: 500 }];
  const t = totals([it], S, ex);
  assert.equal(t.expenses, 1500);
  assert.equal(t.net, 3116 - 1500);
  const m = monthly([it], S, ex);
  assert.deepEqual(m.map((r) => [r.month, r.profit, r.expenses, r.net]), [["2026-08", 0, 500, -500], ["2026-07", 3116, 1000, 2116]]);
  assert.ok(EXPENSE_CATS.includes("Ads"));
});

test("multi-part orders: lines, overseas card, receipt", () => {
  const a = { ...pads, id: "a", name: "Brake Pads", sales: [{ id: "1", orderId: "o1", date: D(2026, 7, 1), qty: 2, priceGyd: 8000, buyer: "Anil", phone: "+597 812 3456",
    intl: { country: "Suriname", chargedGyd: 6000, paidGyd: 5000, tracking: "LX1" } }] };
  const b = { ...pads, id: "b", name: "Oil Filter", sales: [{ id: "2", orderId: "o1", date: D(2026, 7, 1), qty: 3, priceGyd: 2000, buyer: "Anil", phone: "+597 812 3456" }] };
  const c = { ...pads, id: "c", name: "Mirror", sales: [{ id: "3", date: D(2026, 7, 2), qty: 1, priceGyd: 9000, buyer: "Dev" }] };
  const lines = orderLines([a, b, c], a.sales[0]);
  assert.deepEqual(lines.map((l) => l.item.id), ["a", "b"]);
  assert.deepEqual(orderLines([a, b, c], c.sales[0]).map((l) => l.item.id), ["c"]);
  const io = intlOrders([a, b, c]);
  assert.equal(io.length, 1);
  assert.equal(io[0].lines.length, 2);
  const r = receiptText(lines, { ...S, business: "PF Auto", contact: "600-0000" });
  assert.match(r, /^PF Auto · Receipt/);
  assert.match(r, /2 × Brake Pads @ \$8,000 GYD = \$16,000 GYD/);
  assert.match(r, /3 × Oil Filter/);
  assert.match(r, /Shipping to Suriname: \$6,000 GYD/);
  assert.match(r, /Total: \$28,000 GYD \(≈ US\$133\.33\)/);
  assert.match(r, /Tracking: LX1/);
  assert.doesNotMatch(r, /undefined|Refunded/);
});

test("buyers grouped by phone, else name", () => {
  const it = { ...pads, sales: [
    { id: "1", orderId: "o1", date: 1, qty: 1, priceGyd: 8000, buyer: "Anil", phone: "6001234" },
    { id: "2", orderId: "o1", date: 1, qty: 1, priceGyd: 2000, buyer: "Anil", phone: "600-1234" },
    { id: "3", date: 5, qty: 1, priceGyd: 3000, buyer: "anil k", phone: "600 1234", intl: { chargedGyd: 1000 } },
    { id: "4", date: 3, qty: 1, priceGyd: 9000, buyer: "Dev" },
    { id: "5", date: 3, qty: 1, priceGyd: 9000 },
  ] };
  const b = buyers([it]);
  assert.equal(b.length, 2);
  assert.deepEqual([b[0].name, b[0].orders, b[0].units, b[0].spent, b[0].last], ["Anil", 2, 3, 14000, 5]);
  assert.deepEqual([b[1].name, b[1].spent], ["Dev", 9000]);
});

test("CSV escaping and formula guard", () => {
  assert.equal(toCsv([["a,b", 'say "hi"', "line\nbreak", 1.25, -5]]), "\"a,b\",\"say \"\"hi\"\"\",\"line\nbreak\",1.25,-5");
  assert.equal(toCsv([["=SUM(A1)", "+1", "-x", "@cmd", "ok"]]), "'=SUM(A1),'+1,'-x,'@cmd,ok");
  const it = { ...pads, name: "Pads, front", sales: [{ id: "1", date: D(2026, 7, 1), qty: 2, priceGyd: 8000, channel: "eBay", feeGyd: 2080, returned: { qty: 1, refundGyd: 8000, restock: true } }] };
  const lines = salesCsv([it], S).split("\r\n");
  assert.equal(lines.length, 2);
  assert.match(lines[0], /^Date,Order,Part/);
  assert.equal(lines[1], '2026-07-01,,"Pads, front",04465-52260,2,8000,1,8000,8000,4884,2080,0,0,1036,eBay,,,');
  assert.equal(expensesCsv([{ date: D(2026, 7, 9), category: "Ads", amountGyd: 1000, note: "FB boost" }]), "Date,Category,Amount (GYD),Note\r\n2026-07-09,Ads,1000,FB boost");
});

test("receipt takes shipping from whichever line holds it", () => {
  const a = { name: "Mirror", sales: [{ id: "a", orderId: "o", date: 0, qty: 1, priceGyd: 10000, intl: { country: "Suriname", chargedGyd: 5000, tracking: "T1" } }] };
  const b = { name: "Bulb", sales: [{ id: "b", orderId: "o", date: 0, qty: 2, priceGyd: 1000 }] };
  const r = receiptText(orderLines([b, a], b.sales[0]), S);   // newest part first, as the app stores them
  assert.match(r, /Shipping to Suriname: \$5,000 GYD/);
  assert.match(r, /Total: \$17,000 GYD/);
  assert.match(r, /Tracking: T1/);
});

import { backupDue, batchKey, batchInfo, owing, orderTotal } from "../logic.js";

test("backup reminder: due with data and no backup in 7 days", () => {
  const now = Date.UTC(2027, 0, 10);
  assert.equal(backupDue(null, false, now), false, "nothing to back up");
  assert.equal(backupDue(null, true, now), true, "never backed up");
  assert.equal(backupDue(now - 3 * 864e5, true, now), false);
  assert.equal(backupDue(now - 8 * 864e5, true, now), true);
});

test("batches: reorder at a new price keeps each batch's cost; only the newest batch raises reorder alerts", () => {
  const old = { id: "a", name: "Pads", unitUsd: 6, qty: 4, weightLb: 2, created: 1, status: "listed", sales: [{ id: "s", date: 1, qty: 3, priceGyd: 8000 }] };
  const neu = { id: "b", batchOf: "a", name: "Pads", unitUsd: 9, qty: 10, weightLb: 2, created: 2, status: "ordered", sales: [] };
  assert.equal(batchKey(neu), "a");
  assert.deepEqual(batchInfo([neu, old], neu), { n: 2, of: 2 });
  assert.deepEqual(batchInfo([old], old), { n: 1, of: 1 });
  assert.notEqual(landedCost(old, S).total, landedCost(neu, S).total, "own cost per batch");
  const before = totals([old], S).realized;
  assert.equal(totals([neu, old], S).realized, before, "new batch doesn't change profit already made");
  assert.deepEqual(lowStock([old], S).map((x) => x.id), ["a"]);
  assert.deepEqual(lowStock([neu, old], S).map((x) => x.id), [], "reordered: no alert for the old batch");
});

test("deposits: what a buyer still owes, across an order", () => {
  const a = { id: "a", name: "Mirror", sales: [{ id: "x", orderId: "o", date: 1, qty: 1, priceGyd: 10000, paidGyd: 4000, buyer: "Kim", phone: "6007777", intl: { chargedGyd: 2000 } }] };
  const b = { id: "b", name: "Bulb", sales: [{ id: "y", orderId: "o", date: 1, qty: 2, priceGyd: 1000 }] };
  const c = { id: "c", name: "Paid", sales: [{ id: "z", date: 2, qty: 1, priceGyd: 500 }] };
  assert.equal(orderTotal(orderLines([b, a], a.sales[0])), 14000);
  const o = owing([b, a, c]);
  assert.equal(o.length, 1);
  assert.deepEqual([o[0].total, o[0].paid, o[0].due, o[0].lines.length], [14000, 4000, 10000, 2]);
  a.sales[0].paidGyd = 14000;
  assert.equal(owing([b, a]).length, 0, "paid in full");
  a.sales[0].paidGyd = 4000;
  const r = receiptText(orderLines([b, a], a.sales[0]), S);
  assert.match(r, /Paid: \$4,000 GYD/);
  assert.match(r, /Balance due: \$10,000 GYD/);
});
