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
