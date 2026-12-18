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
  assert.equal(profit({ ...pads, priceGyd: 9000, soldGyd: 8500 }, S).each, 8500 - 4884);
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
