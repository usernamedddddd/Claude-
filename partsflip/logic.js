// Pricing and listing logic for reselling Alibaba car parts on FB Marketplace in Guyana.
// Pure functions only, so tests run in Node and the page imports the same code.

export const DEFAULT_SETTINGS = {
  rate: 210,          // GYD per USD; set to what your bank or cambio charges
  freightPerLb: 4.5,  // USD per lb charged by your freight forwarder to Guyana
  dutyPct: 20,        // customs duty %; check GRA's rate for the part's tariff code
  vatPct: 14,         // Guyana VAT
  marginPct: 35,      // target profit as % of selling price
  roundTo: 500,       // round asking price up to this many GYD
  location: "Georgetown",
  contact: "",
};

export const STATUSES = ["sourcing", "ordered", "in stock", "listed", "sold"];

const num = (v) => (Number.isFinite(Number(v)) ? Number(v) : 0);

// Landed cost of one unit in GYD. Duty is charged on cost + freight (CIF);
// VAT on CIF + duty, which is how GRA assesses imports.
export function landedCost(item, s = DEFAULT_SETTINGS) {
  const qty = Math.max(1, Math.floor(num(item.qty)) || 1);
  const goodsUsd = num(item.unitUsd) + num(item.supplierShipUsd) / qty;
  const freightUsd = num(item.weightLb) * num(s.freightPerLb);
  const cif = (goodsUsd + freightUsd) * num(s.rate);
  const duty = cif * num(s.dutyPct) / 100;
  const vat = (cif + duty) * num(s.vatPct) / 100;
  const other = num(item.otherGyd) / qty; // brokerage, local delivery, etc.
  const round = (x) => Math.round(x);
  return { goods: round(goodsUsd * num(s.rate)), freight: round(freightUsd * num(s.rate)), duty: round(duty), vat: round(vat), other: round(other), total: round(cif + duty + vat + other) };
}

export function suggestedPrice(cost, s = DEFAULT_SETTINGS) {
  const m = Math.min(num(s.marginPct), 95) / 100;
  const step = Math.max(1, num(s.roundTo));
  return Math.ceil(cost / (1 - m) / step) * step;
}

export function profit(item, s = DEFAULT_SETTINGS) {
  const cost = landedCost(item, s).total;
  const price = num(item.soldGyd) || num(item.priceGyd) || suggestedPrice(cost, s);
  return { cost, price, each: price - cost, marginPct: price ? Math.round((price - cost) / price * 100) : 0 };
}

export const gyd = (n) => "$" + Math.round(num(n)).toLocaleString("en-US") + " GYD";

export function fitment(item) {
  const years = item.yearFrom && item.yearTo && item.yearFrom !== item.yearTo ? `${item.yearFrom}-${item.yearTo}` : item.yearFrom || item.yearTo || "";
  return [item.make, item.model, years].filter(Boolean).join(" ").trim();
}

// FB Marketplace titles are cut at 100 characters.
export function listingTitle(item) {
  const t = [fitment(item), item.name, item.condition === "used" ? "" : "- Brand New"].filter(Boolean).join(" ");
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
    `Condition: ${item.condition === "used" ? "Used" : "Brand new"}`,
    item.notes,
    "",
    `Pickup in ${s.location || "Georgetown"}. Delivery available.`,
    "Send your vehicle year/model or VIN to confirm fit before buying.",
    s.contact && `Call/WhatsApp: ${s.contact}`,
  ];
  return lines.filter((l) => l !== undefined && l !== null && l !== false && l !== 0).join("\n").replace(/\n{3,}/g, "\n\n").trim();
}

export function totals(items, s = DEFAULT_SETTINGS) {
  let invested = 0, revenue = 0, realized = 0, stockValue = 0, sold = 0;
  for (const it of items) {
    const qty = Math.max(1, Math.floor(num(it.qty)) || 1);
    const p = profit(it, s);
    if (it.status !== "sourcing") invested += p.cost * qty;
    const soldQty = Math.min(qty, num(it.soldQty));
    sold += soldQty;
    revenue += num(it.soldGyd) * soldQty;
    realized += (num(it.soldGyd) - p.cost) * soldQty;
    if (it.status !== "sourcing") stockValue += p.cost * (qty - soldQty);
  }
  return { invested, revenue, realized, stockValue, sold };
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
  const perUsd = num(s.rate) * (1 + num(s.dutyPct) / 100) * (1 + num(s.vatPct) / 100);
  if (perUsd <= 0) return 0;
  const usd = allowed / perUsd - num(item.supplierShipUsd) / qty - num(item.weightLb) * num(s.freightPerLb);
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
    const sold = Math.min(Math.max(1, num(it.qty)), num(it.soldQty));
    return { item: it, sold, made: (num(it.soldGyd) - p.cost) * sold, roi: roi(p.cost, p.price) };
  }).filter((r) => r.sold > 0).sort((a, b) => b.made - a.made || b.roi - a.roi).slice(0, n);
}
