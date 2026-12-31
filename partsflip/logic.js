// Pricing and listing logic for reselling Alibaba car parts on FB Marketplace in Guyana.
// Pure functions only, so tests run in Node and the page imports the same code.

export const DEFAULT_SETTINGS = {
  rate: 210,             // GYD per USD; set to what your bank or cambio charges
  freightPerLb: 4.5,     // USD per lb by air, from your freight forwarder to Guyana
  seaFreightPerLb: 1.5,  // USD per lb by sea; ask your forwarder (often quoted per cubic foot)
  dutyPct: 20,           // default customs duty %; parts can override it
  vatPct: 14,            // Guyana VAT
  marginPct: 35,         // target profit as % of selling price
  roundTo: 500,          // round asking price up to this many GYD
  lowStock: 2,           // warn when a part that sells has this many or fewer left
  minMarginPct: 10,      // lowest profit % you accept when a buyer haggles
  staleDays: 14,         // flag a listing with no sale or repost for this many days
  autoRate: true,        // update the USD rate daily from open.er-api.com
  rateAddPct: 0,         // add this % to the official rate (cambio rates run higher)
  shipAbroad: false,     // listings say you ship overseas
  business: "",          // name on receipts
  location: "Georgetown",
  contact: "",
};

export const STATUSES = ["sourcing", "ordered", "in stock", "listed", "sold"];
export const CONDITIONS = { new: "Brand New", "foreign-used": "Foreign Used", used: "Used" };
const DAY = 86400000;

const num = (v) => (Number.isFinite(Number(v)) ? Number(v) : 0);
const isSet = (v) => v !== undefined && v !== null && v !== "" && Number.isFinite(Number(v));
export const qtyOf = (it) => Math.max(1, Math.floor(num(it.qty)) || 1);

// Every sale of a part. Older saves kept one soldQty/soldGyd pair: read that as one sale.
export function salesOf(it) {
  if (Array.isArray(it.sales)) return it.sales;
  const q = num(it.soldQty);
  return q > 0 ? [{ id: "legacy", date: num(it.created), qty: q, priceGyd: num(it.soldGyd) }] : [];
}
// A return: { qty, refundGyd, restock }. Restocked units go back on the shelf; others are written off.
const retQty = (x) => Math.min(num(x.qty), num(x.returned?.qty));
export const keptQty = (x) => num(x.qty) - retQty(x);                                 // units the buyer kept
const outQty = (x) => num(x.qty) - (x.returned?.restock ? retQty(x) : 0);           // units gone from stock
export const saleRevenue = (x) => num(x.priceGyd) * num(x.qty) - num(x.returned?.refundGyd);
// Profit on one sale line: money in, minus the cost of units that left stock, plus shipping margin, minus fees.
export const saleProfit = (x, cost) => saleRevenue(x) - cost * outQty(x) + saleExtra(x);
export const soldQty = (it) => salesOf(it).reduce((a, x) => a + outQty(x), 0);
export const leftOf = (it) => Math.max(0, qtyOf(it) - soldQty(it));

// Landed cost of one unit in GYD. Duty is charged on cost + freight (CIF);
// VAT on CIF + duty, which is how GRA assesses imports. freightUsdUnit and
// shipOtherGyd come from applyShipments when the part is in a shipment.
export function landedCost(item, s = DEFAULT_SETTINGS) {
  const qty = qtyOf(item);
  const goodsUsd = num(item.unitUsd) + num(item.supplierShipUsd) / qty;
  const perLb = item.freightMode === "sea" ? num(s.seaFreightPerLb) : num(s.freightPerLb);
  const freightUsd = isSet(item.freightUsdUnit) ? num(item.freightUsdUnit) : num(item.weightLb) * perLb;
  const dutyPct = isSet(item.dutyPct) ? num(item.dutyPct) : num(s.dutyPct);
  const cif = (goodsUsd + freightUsd) * num(s.rate);
  const duty = cif * dutyPct / 100;
  const vat = (cif + duty) * num(s.vatPct) / 100;
  const other = num(item.otherGyd) / qty + num(item.shipOtherGyd); // brokerage, local delivery, etc.
  const round = (x) => Math.round(x);
  return { goods: round(goodsUsd * num(s.rate)), freight: round(freightUsd * num(s.rate)), duty: round(duty), vat: round(vat), other: round(other), total: round(cif + duty + vat + other), dutyPct };
}

export function suggestedPrice(cost, s = DEFAULT_SETTINGS) {
  const m = Math.min(num(s.marginPct), 95) / 100;
  const step = Math.max(1, num(s.roundTo));
  return Math.ceil(cost / (1 - m) / step) * step;
}

// Price is the average actually sold at, else your asking price, else the suggested one.
export function profit(item, s = DEFAULT_SETTINGS) {
  const cost = landedCost(item, s).total;
  const sales = salesOf(item);
  const units = sales.reduce((a, x) => a + keptQty(x), 0);
  const avgSold = units ? sales.reduce((a, x) => a + num(x.priceGyd) * keptQty(x), 0) / units : 0;
  const price = Math.round(avgSold) || num(item.priceGyd) || suggestedPrice(cost, s);
  return { cost, price, each: price - cost, marginPct: price ? Math.round((price - cost) / price * 100) : 0 };
}

export const gyd = (n) => "$" + Math.round(num(n)).toLocaleString("en-US") + " GYD";

export function fitment(item) {
  const years = item.yearFrom && item.yearTo && item.yearFrom !== item.yearTo ? `${item.yearFrom}-${item.yearTo}` : item.yearFrom || item.yearTo || "";
  return [item.make, item.model, years].filter(Boolean).join(" ").trim();
}

// FB Marketplace titles are cut at 100 characters.
export function listingTitle(item) {
  const cond = item.condition === "used" ? "" : "- " + (CONDITIONS[item.condition] || CONDITIONS.new);
  const t = [fitment(item), item.name, cond].filter(Boolean).join(" ");
  return t.length > 100 ? t.slice(0, 99).trimEnd() + "…" : t;
}

export function listingText(item, s = DEFAULT_SETTINGS) {
  const price = num(item.priceGyd) || suggestedPrice(landedCost(item, s).total, s);
  const lines = [
    listingTitle(item),
    "",
    `Price: ${gyd(price)}`,
    fitment(item) && `Fits: ${fitment(item)}`,
    item.partNo && `Part #: ${item.partNo}`,
    `Condition: ${CONDITIONS[item.condition] || CONDITIONS.new}`,
    item.notes,
    "",
    `Pickup in ${s.location || "Georgetown"}. Delivery available.`,
    s.shipAbroad && "Ships worldwide by DHL / FedEx: message for a shipping quote.",
    "Send your vehicle year/model or VIN to confirm fit before buying.",
    s.contact && `Call/WhatsApp: ${s.contact}`,
  ];
  return lines.filter((l) => l !== undefined && l !== null && l !== false && l !== 0).join("\n").replace(/\n{3,}/g, "\n\n").trim();
}

// WhatsApp link. Guyana numbers are 7 digits: add the 592 country code.
export function whatsappLink(text, phone = "") {
  let d = String(phone).replace(/\D/g, "");
  if (d.length === 7) d = "592" + d;
  return `https://wa.me/${d}?text=${encodeURIComponent(text)}`;
}

export function totals(items, s = DEFAULT_SETTINGS, expenseList = []) {
  let invested = 0, revenue = 0, realized = 0, stockValue = 0, sold = 0;
  for (const it of items) {
    const cost = landedCost(it, s).total;
    if (it.status !== "sourcing") { invested += cost * qtyOf(it); stockValue += cost * leftOf(it); }
    for (const x of salesOf(it)) {
      sold += keptQty(x);
      revenue += saleRevenue(x);
      realized += saleProfit(x, cost);
    }
  }
  const expenses = expenseList.reduce((a, e) => a + num(e.amountGyd), 0);
  return { invested, revenue, realized, stockValue, sold, expenses, net: realized - expenses };
}

// Split each shipment's freight bill and fees across its parts by weight (by units if
// no weights). Returns copies with freightUsdUnit / shipOtherGyd set; save the originals.
export function applyShipments(items, shipments = []) {
  const alloc = new Map();
  for (const sh of shipments) {
    const members = items.filter((it) => it.shipmentId && it.shipmentId === sh.id);
    const weight = members.reduce((a, it) => a + num(it.weightLb) * qtyOf(it), 0);
    const units = members.reduce((a, it) => a + qtyOf(it), 0);
    for (const it of members) {
      const share = weight > 0 ? num(it.weightLb) * qtyOf(it) / weight : qtyOf(it) / units;
      const a = { shipOtherGyd: num(sh.otherGyd) * share / qtyOf(it) };
      if (num(sh.freightUsd) > 0) a.freightUsdUnit = num(sh.freightUsd) * share / qtyOf(it);
      alloc.set(it, a);
    }
  }
  return items.map((it) => (alloc.has(it) ? { ...it, ...alloc.get(it) } : it));
}

export function shipmentSummary(sh, items) {
  const members = items.filter((it) => it.shipmentId === sh.id);
  const weight = members.reduce((a, it) => a + num(it.weightLb) * qtyOf(it), 0);
  return { parts: members.length, units: members.reduce((a, it) => a + qtyOf(it), 0), weight: Math.round(weight * 10) / 10, perLb: weight > 0 ? Math.round(num(sh.freightUsd) / weight * 100) / 100 : 0 };
}

// Sales and profit per month, newest first. Pass items through applyShipments first.
// Month on the phone's own calendar, not UTC.
const monthOf = (t) => { const d = new Date(num(t)); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}`; };
export function monthly(items, s = DEFAULT_SETTINGS, expenseList = []) {
  const m = new Map();
  const row = (key) => m.get(key) || m.set(key, { month: key, units: 0, revenue: 0, profit: 0, expenses: 0, net: 0 }).get(key);
  for (const it of items) {
    const cost = landedCost(it, s).total;
    for (const x of salesOf(it)) {
      const r = row(monthOf(x.date));
      r.units += keptQty(x); r.revenue += saleRevenue(x); r.profit += saleProfit(x, cost);
    }
  }
  for (const e of expenseList) row(monthOf(e.date)).expenses += num(e.amountGyd);
  for (const r of m.values()) r.net = r.profit - r.expenses;
  return [...m.values()].sort((a, b) => b.month.localeCompare(a.month));
}

// Average days from listing to each sale; null when unknown.
export function daysToSell(it) {
  const start = num(it.listedAt) || num(it.created);
  // Sales carried over from old saves have no real date: skip them.
  const ds = salesOf(it).filter((x) => x.id !== "legacy" && start && num(x.date) >= start).map((x) => (num(x.date) - start) / DAY);
  return ds.length ? Math.round(ds.reduce((a, b) => a + b, 0) / ds.length * 10) / 10 : null;
}
export const fastMovers = (items, n = 5) => items.map((item) => ({ item, days: daysToSell(item) }))
  .filter((r) => r.days !== null).sort((a, b) => a.days - b.days).slice(0, n);

// Parts that have sold and are nearly gone: time to reorder.
export const lowStock = (items, s = DEFAULT_SETTINGS) => items
  .filter((it) => soldQty(it) > 0 && leftOf(it) <= num(s.lowStock) && !hasNewerBatch(items, it))
  .sort((a, b) => leftOf(a) - leftOf(b));

// ---------- Batches ----------
// A reorder at a new price is a new part linked by batchOf, so each batch keeps its own cost
// and profit already made doesn't change.
export const batchKey = (it) => it.batchOf || it.id;
const batchOfItems = (items, it) => items.filter((x) => batchKey(x) === batchKey(it)).sort((a, b) => num(a.created) - num(b.created));
const hasNewerBatch = (items, it) => items.some((x) => x !== it && batchKey(x) === batchKey(it) && num(x.created) > num(it.created));
export function batchInfo(items, it) {
  const g = batchOfItems(items, it);
  return { n: g.indexOf(it) + 1, of: g.length };
}

// FB prices you logged for a part: the newest 5 count.
export function marketStats(it) {
  const checks = (it.priceChecks || []).filter((c) => num(c.gyd) > 0).sort((a, b) => num(b.date) - num(a.date)).slice(0, 5);
  if (!checks.length) return null;
  const vals = checks.map((c) => num(c.gyd));
  return { n: vals.length, avg: Math.round(vals.reduce((a, b) => a + b, 0) / vals.length), min: Math.min(...vals), max: Math.max(...vals), last: num(checks[0].date) };
}

// Asking prices at a few margins, so you can pick between a fast sale and max profit.
export const TIERS = [
  { label: "Quick sale", marginPct: 20 },
  { label: "Target", marginPct: null }, // uses settings.marginPct
  { label: "Premium", marginPct: 50 },
];
export function priceTiers(cost, s = DEFAULT_SETTINGS) {
  return TIERS.map((t) => {
    const marginPct = t.marginPct ?? num(s.marginPct);
    const price = suggestedPrice(cost, { ...s, marginPct });
    return { label: t.label, marginPct, price, profit: price - cost };
  });
}

// Reverse of landedCost: most you can pay per unit on Alibaba (USD) and still make
// your target margin when selling at marketGyd. 0 means it can't work at that price.
export function maxBuyUsd(marketGyd, item, s = DEFAULT_SETTINGS) {
  const qty = Math.max(1, Math.floor(num(item.qty)) || 1);
  const m = Math.min(num(s.marginPct), 95) / 100;
  const allowed = num(marketGyd) * (1 - m) - num(item.otherGyd) / qty;
  const dutyPct = isSet(item.dutyPct) ? num(item.dutyPct) : num(s.dutyPct);
  const perUsd = num(s.rate) * (1 + dutyPct / 100) * (1 + num(s.vatPct) / 100);
  if (perUsd <= 0) return 0;
  const perLb = item.freightMode === "sea" ? num(s.seaFreightPerLb) : num(s.freightPerLb);
  const usd = allowed / perUsd - num(item.supplierShipUsd) / qty - num(item.weightLb) * perLb;
  return Math.max(0, Math.floor(usd * 100) / 100);
}

export const roi = (cost, price) => (cost > 0 ? Math.round((price - cost) / cost * 100) : 0);

// Starter ideas: parts that wear fast on Guyana roads and heat, for cars common there.
// Prices and weights are rough Alibaba estimates: check the real quote before buying.
export const IDEAS = [
  { name: "Front brake pads (set)", fits: "Axio, Allion, Premio, Fielder", usdLow: 4, usdHigh: 10, weightLb: 2.5, demand: 3 },
  { name: "Oil filter", fits: "Toyota 1NZ/2NZ/1ZZ engines", usdLow: 0.8, usdHigh: 2, weightLb: 0.6, demand: 3 },
  { name: "Air filter", fits: "Axio, Fielder, Premio", usdLow: 2, usdHigh: 5, weightLb: 1, demand: 3 },
  { name: "Iridium spark plug", fits: "Most Toyota / Honda", usdLow: 1.5, usdHigh: 4, weightLb: 0.2, demand: 3 },
  { name: "Stabilizer link", fits: "Axio, Allion, Fit, Note", usdLow: 3, usdHigh: 8, weightLb: 1, demand: 3 },
  { name: "Ignition coil", fits: "Toyota 1NZ/2NZ, Honda L-series", usdLow: 6, usdHigh: 15, weightLb: 1, demand: 2 },
  { name: "Cabin AC filter", fits: "Most Toyota", usdLow: 1, usdHigh: 3, weightLb: 0.5, demand: 2 },
  { name: "LED headlight bulbs (pair)", fits: "H4 / H11 / 9005 cars", usdLow: 8, usdHigh: 20, weightLb: 0.8, demand: 2 },
  { name: "Wiper blades (pair)", fits: "Universal sizes", usdLow: 2, usdHigh: 5, weightLb: 0.8, demand: 2 },
  { name: "O2 sensor", fits: "Toyota / Nissan", usdLow: 8, usdHigh: 20, weightLb: 0.5, demand: 2 },
  { name: "Lower control arm", fits: "Axio, Premio, Hilux", usdLow: 10, usdHigh: 25, weightLb: 5, demand: 2 },
  { name: "Engine mount", fits: "Axio, Fit, Noah", usdLow: 8, usdHigh: 20, weightLb: 3, demand: 2 },
  { name: "Shock absorber", fits: "Axio, Fielder, Noah", usdLow: 15, usdHigh: 35, weightLb: 7, demand: 2 },
  { name: "Wheel hub bearing", fits: "Axio, Premio, Fit", usdLow: 12, usdHigh: 30, weightLb: 5, demand: 2 },
  { name: "CV axle", fits: "Axio, Fielder, Fit", usdLow: 25, usdHigh: 45, weightLb: 12, demand: 2 },
  { name: "Side mirror", fits: "Axio, Premio", usdLow: 15, usdHigh: 35, weightLb: 3, demand: 1 },
  { name: "Alternator", fits: "Toyota 1NZ/2NZ", usdLow: 40, usdHigh: 80, weightLb: 12, demand: 1 },
];

// Score ideas: demand first, then how little of the landed cost goes to freight.
// Heavy parts lose money to air freight; light, fast-wearing parts win.
export function rankIdeas(ideas = IDEAS, s = DEFAULT_SETTINGS) {
  return ideas.map((it) => {
    const unitUsd = (num(it.usdLow) + num(it.usdHigh)) / 2;
    const c = landedCost({ unitUsd, weightLb: it.weightLb, qty: 1 }, s);
    const price = suggestedPrice(c.total, s);
    const freightShare = c.total ? Math.round(c.freight / c.total * 100) : 0;
    const score = Math.round(num(it.demand) * 30 + (100 - freightShare) * 0.7);
    return { ...it, unitUsd, cost: c.total, price, profit: price - c.total, freightShare, score };
  }).sort((a, b) => b.score - a.score);
}

// Your own parts ranked by money actually made, then by expected ROI.
export function topSellers(items, s = DEFAULT_SETTINGS, n = 5) {
  return items.map((it) => {
    const p = profit(it, s);
    const made = salesOf(it).reduce((a, x) => a + saleProfit(x, p.cost), 0);
    return { item: it, sold: soldQty(it), made, roi: roi(p.cost, p.price) };
  }).filter((r) => r.sold > 0).sort((a, b) => b.made - a.made || b.roi - a.roi).slice(0, n);
}

// Lowest price to accept when haggling: still makes minMarginPct.
export const floorPrice = (cost, s = DEFAULT_SETTINGS) => suggestedPrice(cost, { ...s, marginPct: num(s.minMarginPct) });

// Listings with no sale or repost for staleDays: suggest a 10% cut, never under the floor.
export function staleListings(items, s = DEFAULT_SETTINGS, now = Date.now()) {
  const out = [];
  for (const it of items) {
    if (it.status !== "listed" || leftOf(it) === 0) continue;
    const lastSale = Math.max(0, ...salesOf(it).filter((x) => x.id !== "legacy").map((x) => num(x.date)));
    const since = Math.max(num(it.listedAt) || num(it.created), num(it.repostedAt), lastSale);
    const days = Math.floor((now - since) / DAY);
    if (!since || days < num(s.staleDays)) continue;
    const p = profit(it, s);
    const step = Math.max(1, num(s.roundTo));
    const asking = num(it.priceGyd) || p.price;
    const floor = floorPrice(p.cost, s);
    const newPrice = Math.max(floor, Math.floor(asking * 0.9 / step) * step);
    out.push({ item: it, days, asking, newPrice: newPrice < asking ? newPrice : null });
  }
  return out.sort((a, b) => b.days - a.days);
}

// Open customer requests that a part answers: most of the request's words appear in the part.
const STOP = new Set(["the", "and", "for", "with", "set", "pair", "car", "part", "new", "used"]);
const words = (t) => String(t || "").toLowerCase().split(/[^a-z0-9]+/).filter((w) => w.length > 2 && !STOP.has(w));
export function matchRequests(item, requests) {
  const have = new Set(words([item.name, item.make, item.model, item.partNo, item.notes].join(" ")));
  return requests.filter((r) => {
    if (r.done) return false;
    const want = words(r.want);
    return want.length > 0 && want.filter((w) => have.has(w)).length / want.length >= 0.6;
  });
}

// Parse open.er-api.com's answer; null unless it is a believable GYD rate.
export function parseRate(json) {
  const r = Number(json?.rates?.GYD);
  return json?.result === "success" && r > 100 && r < 1000 ? r : null;
}

export const SORTS = {
  newest: "Newest",
  profit: "Most profit each",
  roi: "Best ROI",
  left: "Fewest left",
  slow: "Slowest to sell",
};
export function sortItems(items, by = "newest", s = DEFAULT_SETTINGS, now = Date.now()) {
  const key = {
    newest: (it) => -num(it.created),
    profit: (it) => -profit(it, s).each,
    roi: (it) => { const p = profit(it, s); return -roi(p.cost, p.price); },
    left: (it) => leftOf(it),
    slow: (it) => -(now - Math.max(num(it.listedAt) || num(it.created), ...salesOf(it).map((x) => num(x.date)))),
  }[by] || ((it) => -num(it.created));
  return [...items].sort((a, b) => key(a) - key(b));
}

// Chinese sites for sourcing parts. Search links only where the URL format is stable.
export const SOURCES = [
  { name: "Alibaba", url: "https://www.alibaba.com", search: "https://www.alibaba.com/trade/search?SearchText=",
    best: "Wholesale from factories, MOQ 10+", tip: "Use Trade Assurance and Verified Supplier filters. Ask for photos showing the OEM number." },
  { name: "AliExpress", url: "https://www.aliexpress.com", search: "https://www.aliexpress.com/wholesale?SearchText=",
    best: "Testing a part, 1–5 units", tip: "Retail prices, no MOQ. Buy one to check fit and quality before a bulk order on Alibaba." },
  { name: "1688", url: "https://www.1688.com",
    best: "Cheapest factory prices", tip: "China's domestic site, in Chinese, paid in yuan. Use a buying agent such as Superbuy to order and ship." },
  { name: "Made-in-China", url: "https://www.made-in-china.com",
    best: "Comparing more factories", tip: "B2B like Alibaba with fewer resellers. Look for audited suppliers." },
  { name: "DHgate", url: "https://www.dhgate.com", search: "https://www.dhgate.com/wholesale/search.do?searchkey=",
    best: "Small wholesale lots", tip: "Lower MOQs than Alibaba with buyer protection. Quality varies by seller: read reviews." },
  { name: "Global Sources", url: "https://www.globalsources.com",
    best: "Verified exporters", tip: "Fewer sellers, more checked. Good for bigger orders like shocks and CV axles." },
  { name: "Superbuy (agent)", url: "https://www.superbuy.com",
    best: "Buying from 1688 / Taobao", tip: "Agent buys for you, checks items, combines parcels and ships to your forwarder." },
];
export const searchLinks = (q) => SOURCES.filter((x) => x.search).map((x) => ({ name: x.name, url: x.search + encodeURIComponent(q) }));

// ---------- International shipping ----------
// Incoming: an order from a Chinese supplier, followed leg by leg to Georgetown.
export const IN_STAGES = ["ordered", "paid", "shipped", "at forwarder", "to Guyana", "customs", "arrived"];
// Outgoing: a sale shipped to a buyer in another country.
export const OUT_STAGES = ["packed", "shipped", "in transit", "delivered"];
export const COUNTRIES = ["Suriname", "Trinidad and Tobago", "Barbados", "Jamaica", "Brazil", "Antigua and Barbuda", "St. Lucia", "Grenada", "St. Vincent", "Dominica", "St. Kitts and Nevis", "Belize", "USA", "Canada", "UK"];
export const COURIERS = ["DHL Express", "FedEx", "Guyana Post (EMS)", "Air cargo", "Sea cargo", "Other"];

export const inStage = (sh) => (IN_STAGES.includes(sh.stage) ? sh.stage : sh.arrived ? "arrived" : "ordered");
export const nextStage = (stages, cur) => stages[Math.min(stages.indexOf(cur) + 1, stages.length - 1)] || stages[0];
// Late: expected date has passed (end of that day) and it hasn't arrived.
export const isLate = (sh, now = Date.now()) => !!sh.eta && inStage(sh) !== "arrived" && now > Date.parse(sh.eta + "T23:59:59");

// One tracking page for most carriers (China Post, Cainiao, DHL, FedEx, EMS...).
export const trackingUrl = (n) => `https://t.17track.net/en#nums=${encodeURIComponent(String(n || "").trim())}`;

// What you made or lost on shipping for a sale: charged to the buyer minus paid to the courier.
export const shipNet = (sale) => (sale?.intl ? num(sale.intl.chargedGyd) - num(sale.intl.paidGyd) : 0);

// Every overseas order, newest first. Shipping lives on the order's first line; lines has every part.
export function intlOrders(items) {
  return items.flatMap((item) => salesOf(item).filter((x) => x.intl).map((sale) => ({ item, sale, lines: orderLines(items, sale) })))
    .sort((a, b) => num(b.sale.date) - num(a.sale.date));
}
export function intlSummary(items) {
  const orders = intlOrders(items);
  return {
    open: orders.filter((o) => o.sale.intl.stage !== "delivered").length,
    unpaid: orders.filter((o) => !o.sale.intl.buyerPaid).length,
    shipProfit: orders.reduce((a, o) => a + shipNet(o.sale), 0),
    countries: [...new Set(orders.map((o) => o.sale.intl.country).filter(Boolean))].length,
  };
}

// ---------- Sales channels ----------
// Where a part sold. Fees differ by platform and change often: the app remembers the % you enter.
export const CHANNELS = ["FB Marketplace", "WhatsApp", "Instagram", "eBay", "Amazon", "Own website", "Walk-in", "Other"];
// Extra profit or cost on one sale beyond the part itself: shipping margin minus platform fee.
export const saleExtra = (x) => shipNet(x) - num(x?.feeGyd);
export function byChannel(items) {
  const m = new Map();
  for (const it of items) for (const x of salesOf(it)) {
    const ch = x.channel || "Not recorded";
    const r = m.get(ch) || { channel: ch, units: 0, revenue: 0, fees: 0 };
    r.units += keptQty(x); r.revenue += saleRevenue(x); r.fees += num(x.feeGyd);
    m.set(ch, r);
  }
  return [...m.values()].sort((a, b) => b.revenue - a.revenue);
}

// Parts that sell well online worldwide (eBay, Amazon, Shopify stores): light, high-margin,
// common cars or universal fit. Rough estimates from general market knowledge, not live data.
export const GLOBAL_IDEAS = [
  { name: "LED headlight bulbs (pair)", fits: "Universal: H11, 9005, H4, H7", usdLow: 8, usdHigh: 20, weightLb: 0.8, demand: 3, tip: "Top online seller. List every bulb size you stock." },
  { name: "OBD2 Bluetooth scanner", fits: "Most cars 1996+ (US), 2001+ (EU)", usdLow: 5, usdHigh: 15, weightLb: 0.4, demand: 3, tip: "Universal fit, tiny, ships cheap." },
  { name: "Remote key fob / shell", fits: "Toyota, Honda, Ford, VW", usdLow: 2, usdHigh: 8, weightLb: 0.2, demand: 3, tip: "Very light, big markup. List the button count and FCC ID." },
  { name: "Ignition coil", fits: "Corolla, Civic, F-150, Golf", usdLow: 6, usdHigh: 15, weightLb: 1, demand: 3, tip: "Sells in sets of 4 or 6." },
  { name: "Front brake pads (set)", fits: "Corolla, Camry, Civic, Accord", usdLow: 4, usdHigh: 10, weightLb: 2.5, demand: 3, tip: "Constant demand. Ceramic sells for more." },
  { name: "Dash cam", fits: "Universal", usdLow: 15, usdHigh: 35, weightLb: 0.8, demand: 3, tip: "Strong on Amazon and Instagram." },
  { name: "O2 sensor", fits: "Toyota, Honda, Nissan, Ford", usdLow: 8, usdHigh: 20, weightLb: 0.5, demand: 2, tip: "List the OEM number: buyers search by it." },
  { name: "MAF sensor", fits: "Toyota, Nissan, Ford, GM", usdLow: 10, usdHigh: 25, weightLb: 0.5, demand: 2, tip: "Light and high-value." },
  { name: "Iridium spark plugs (set of 4)", fits: "Most petrol engines", usdLow: 6, usdHigh: 14, weightLb: 0.6, demand: 2, tip: "Sell as a set, not single plugs." },
  { name: "Side mirror glass (heated)", fits: "F-150, Silverado, Camry, Civic", usdLow: 3, usdHigh: 8, weightLb: 0.5, demand: 2, tip: "Light replacement for the whole mirror." },
  { name: "Exterior door handle", fits: "Corolla, Civic, Silverado", usdLow: 3, usdHigh: 8, weightLb: 0.5, demand: 2, tip: "Cheap, breaks often, easy to ship." },
  { name: "Wheel hub bearing", fits: "Corolla, Civic, F-150", usdLow: 12, usdHigh: 30, weightLb: 5, demand: 2, tip: "Good margin, but heavier to ship." },
  { name: "Fuel pump module", fits: "Toyota, Honda, Ford, GM", usdLow: 15, usdHigh: 40, weightLb: 3, demand: 2, tip: "High value. Match the exact part number." },
  { name: "Tail light assembly", fits: "Corolla, Civic, Tacoma", usdLow: 15, usdHigh: 40, weightLb: 4, demand: 2, tip: "Bulky box. Pack well: cracks lose the sale." },
  { name: "Lower control arm", fits: "Camry, Accord, F-150", usdLow: 10, usdHigh: 25, weightLb: 5, demand: 1, tip: "Heavy: better for local or Caribbean sales." },
  { name: "CV axle", fits: "Corolla, Civic, RAV4", usdLow: 25, usdHigh: 45, weightLb: 12, demand: 1, tip: "Heavy to ship abroad. Sell locally." },
];

// ---------- Orders with several parts ----------
// Each part in an order is its own sale line (so stock and profit stay per part), linked by orderId.
export function orderLines(items, sale) {
  const same = sale.orderId ? (x) => x.orderId === sale.orderId : (x) => x === sale;
  return items.flatMap((item) => salesOf(item).filter(same).map((x) => ({ item, sale: x })));
}

export function receiptText(lines, s = DEFAULT_SETTINGS) {
  // Shipping and tracking live on one line of the order, not always the first.
  const head = lines.find((l) => l.sale.intl)?.sale || lines[0]?.sale || {};
  const ship = num(head.intl?.chargedGyd);
  const payer = lines.find((l) => l.sale.paidGyd != null)?.sale;
  const refunds = lines.reduce((a, l) => a + num(l.sale.returned?.refundGyd), 0);
  const total = lines.reduce((a, l) => a + num(l.sale.priceGyd) * num(l.sale.qty), 0) + ship - refunds;
  const out = [
    s.business ? `${s.business} · Receipt` : "Receipt",
    `Date: ${new Date(num(head.date)).toLocaleDateString("en-GB")}`,
    head.buyer && `Buyer: ${head.buyer}`,
    "",
    ...lines.map((l) => `${l.sale.qty} × ${l.item.name} @ ${gyd(l.sale.priceGyd)} = ${gyd(num(l.sale.priceGyd) * num(l.sale.qty))}`),
    ship && `Shipping to ${head.intl.country || "you"}: ${gyd(ship)}`,
    refunds && `Refunded: −${gyd(refunds)}`,
    `Total: ${gyd(total)}${num(s.rate) ? ` (≈ US$${(total / num(s.rate)).toFixed(2)})` : ""}`,
    payer && `Paid: ${gyd(payer.paidGyd)}`,
    payer && total - num(payer.paidGyd) > 0 && `Balance due: ${gyd(total - num(payer.paidGyd))}`,
    head.intl?.tracking && `Tracking: ${head.intl.tracking}`,
    "",
    "Thank you for your business!",
    s.contact && `Call/WhatsApp: ${s.contact}`,
  ];
  return out.filter((l) => l !== undefined && l !== null && l !== false && l !== 0).join("\n").replace(/\n{3,}/g, "\n\n").trim();
}

// ---------- Deposits ----------
// A sale with paidGyd was part-paid; paidGyd covers its whole order. No paidGyd means paid in full.
export const orderTotal = (lines) => lines.reduce((a, l) => a + saleRevenue(l.sale), 0) + num(lines.find((l) => l.sale.intl)?.sale.intl.chargedGyd);
export function owing(items) {
  return items.flatMap((item) => salesOf(item).filter((x) => x.paidGyd != null).map((sale) => {
    const lines = orderLines(items, sale), total = orderTotal(lines), paid = num(sale.paidGyd);
    return { item, sale, lines, total, paid, due: total - paid };
  })).filter((o) => o.due > 0).sort((a, b) => num(a.sale.date) - num(b.sale.date));
}

export const backupDue = (lastAt, hasData, now = Date.now(), days = 7) => !!hasData && (!lastAt || now - num(lastAt) > days * 864e5);

// ---------- Buyers ----------
// Grouped by phone number (digits), else by name. Spent includes shipping, less refunds.
export function buyers(items) {
  const m = new Map();
  for (const it of items) for (const x of salesOf(it)) {
    const phone = String(x.phone || "").replace(/\D/g, "");
    const name = String(x.buyer || "").trim();
    const key = phone || name.toLowerCase();
    if (!key) continue;
    const b = m.get(key) || { key, name, phone: x.phone || "", orders: new Set(), units: 0, spent: 0, last: 0 };
    b.name ||= name;
    b.orders.add(x.orderId || x.id);
    b.units += keptQty(x);
    b.spent += saleRevenue(x) + num(x.intl?.chargedGyd);
    b.last = Math.max(b.last, num(x.date));
    m.set(key, b);
  }
  return [...m.values()].map((b) => ({ ...b, orders: b.orders.size })).sort((a, b) => b.spent - a.spent);
}

// ---------- Expenses ----------
export const EXPENSE_CATS = ["Ads", "Phone / data", "Transport / gas", "Packaging", "Platform subscription", "Storage / rent", "Other"];

// ---------- CSV export ----------
// Text that starts like a formula gets a leading ' so spreadsheets don't run it.
export function toCsv(rows) {
  const cell = (v) => {
    if (typeof v === "number") return Number.isFinite(v) ? String(Math.round(v * 100) / 100) : "";
    let t = String(v ?? "");
    if (/^[=+\-@\t\r]/.test(t)) t = "'" + t;
    return /[",\r\n]/.test(t) ? `"${t.replace(/"/g, '""')}"` : t;
  };
  return rows.map((r) => r.map(cell).join(",")).join("\r\n");
}
const isoDay = (t) => new Date(num(t)).toISOString().slice(0, 10);
export function salesCsv(items, s = DEFAULT_SETTINGS) {
  const rows = [["Date", "Order", "Part", "Part #", "Qty", "Price each (GYD)", "Returned qty", "Refund (GYD)", "Revenue (GYD)", "Cost each (GYD)", "Platform fee (GYD)", "Shipping charged (GYD)", "Shipping paid (GYD)", "Profit (GYD)", "Channel", "Buyer", "Phone", "Country"]];
  const lines = items.flatMap((it) => { const cost = landedCost(it, s).total; return salesOf(it).map((x) => ({ it, x, cost })); })
    .sort((a, b) => num(a.x.date) - num(b.x.date));
  for (const { it, x, cost } of lines) rows.push([isoDay(x.date), x.orderId || "", it.name || "", it.partNo || "", num(x.qty), num(x.priceGyd), retQty(x), num(x.returned?.refundGyd), saleRevenue(x), cost, num(x.feeGyd), num(x.intl?.chargedGyd), num(x.intl?.paidGyd), saleProfit(x, cost), x.channel || "", x.buyer || "", x.phone || "", x.intl?.country || ""]);
  return toCsv(rows);
}
export const expensesCsv = (list) => toCsv([["Date", "Category", "Amount (GYD)", "Note"],
  ...[...list].sort((a, b) => num(a.date) - num(b.date)).map((e) => [isoDay(e.date), e.category || "", num(e.amountGyd), e.note || ""])]);
