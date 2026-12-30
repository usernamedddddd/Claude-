// Browser tests for the whole app: node --test tests/browser.e2e.mjs
// Needs Playwright with Chromium (npm i playwright && npx playwright install chromium).
// Set SHOTS=/some/dir to also save screenshots.
import { test, before, after } from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import http from "node:http";
import fs from "node:fs";
import path from "node:path";

const { chromium } = createRequire(import.meta.url)("playwright");
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const types = { js: "text/javascript", html: "text/html", png: "image/png", svg: "image/svg+xml", webmanifest: "application/manifest+json" };
const DAY = 864e5;
let srv, url, browser;

before(async () => {
  srv = http.createServer((q, r) => {
    const f = path.join(root, q.url === "/" ? "index.html" : decodeURIComponent(q.url.split("?")[0]));
    if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.statusCode = 404; return r.end(); }
    r.setHeader("content-type", types[f.split(".").pop()] || "text/plain");
    r.end(fs.readFileSync(f));
  });
  await new Promise((res) => srv.listen(0, res));
  url = `http://localhost:${srv.address().port}/`;
  browser = await chromium.launch();
});
after(async () => { await browser?.close(); srv?.close(); });

// A fresh phone-sized page with seeded storage. The exchange-rate API is mocked.
async function open(seed = {}, { gyd = 210, ctxOpts = {} } = {}) {
  const ctx = await browser.newContext({ viewport: { width: 400, height: 860 }, acceptDownloads: true, ...ctxOpts });
  const rate = { calls: 0 };
  await ctx.route("https://open.er-api.com/**", (r) => { rate.calls++; r.fulfill({ contentType: "application/json", headers: { "access-control-allow-origin": "*" }, body: JSON.stringify({ result: "success", rates: { GYD: gyd } }) }); });
  const p = await ctx.newPage();
  const errs = [];
  p.on("pageerror", (e) => errs.push(e.message));
  p.on("console", (m) => m.type() === "error" && errs.push(m.text()));
  await p.goto(url + "manifest.webmanifest"); // same storage, but no app running that could save over the seed
  await p.evaluate((seed) => { for (const [k, v] of Object.entries(seed)) localStorage.setItem(k, JSON.stringify(v)); }, seed);
  await p.goto(url);
  return { p, ctx, errs, rate };
}
const shot = (p, name) => process.env.SHOTS && p.screenshot({ path: path.join(process.env.SHOTS, name), fullPage: true });
const monthLabel = (t) => new Date(new Date(t).toISOString().slice(0, 7) + "-15").toLocaleDateString("en-GB", { month: "short", year: "numeric" });
const pads = (extra = {}) => ({ id: "pads", name: "Front Brake Pads", partNo: "04465-52260", unitUsd: 6, qty: 10, supplierShipUsd: 20, weightLb: 2, status: "listed", created: Date.now(), sales: [], ...extra });

test("core flow: legacy data, shipment, photo part, sale, requests, backup and restore", async () => {
  const { p, ctx, errs } = await open({ "pf.items": [{ id: "old", name: "Old Pads", unitUsd: 6, qty: 10, supplierShipUsd: 20, weightLb: 2, status: "listed", soldQty: 2, soldGyd: 8000, created: Date.now() - 5 * DAY }] });
  assert.match(await p.textContent("#stats"), /\$16,000 GYD/, "legacy sales migrated");
  await p.click("nav button[data-tab=ship]");
  await p.click("#ship-card summary");
  await p.fill("#ship-form [name=name]", "Dec air"); await p.fill("#ship-form [name=freightUsd]", "60"); await p.fill("#ship-form [name=otherGyd]", "5000");
  await p.click("#ship-save");
  await p.click("nav button[data-tab=edit]");
  await p.fill("#form [name=name]", "Side Mirror Left"); await p.fill("#form [name=make]", "Toyota"); await p.fill("#form [name=model]", "Axio");
  await p.selectOption("#form [name=condition]", "foreign-used");
  await p.fill("#form [name=unitUsd]", "20"); await p.fill("#form [name=qty]", "4"); await p.fill("#form [name=weightLb]", "3");
  await p.fill("#form [name=dutyPct]", "10");
  await p.selectOption("#form [name=shipmentId]", { label: "Dec air" });
  await p.selectOption("#form [name=status]", "listed");
  await p.fill("#form [name=url]", "https://www.alibaba.com/product-detail/x");
  await p.setInputFiles("#photo-input", path.join(root, "icon-512.png"));
  await p.waitForSelector('#form-photos img[src^="blob:"]');
  const prev = await p.textContent("#preview");
  assert.ok(prev.includes("Duty 10%"), "per-part duty in preview");
  assert.ok(prev.includes("$3,150 GYD"), "shipment freight split by weight");
  await p.click("#form button[type=submit]");
  await p.waitForSelector('.item img.cover[src^="blob:"]');
  p.once("dialog", (d) => d.accept("15000"));
  await p.click(".item[data-id]:not([data-id=old]) button[data-act=check]");
  assert.ok((await p.textContent("#list")).includes("FB avg (1)"), "FB price logged");
  await p.click(".item[data-id]:not([data-id=old]) button[data-act=sell]");
  await p.fill("#sale-form [name=qty]", "3"); await p.fill("#sale-form [name=priceGyd]", "14000"); await p.fill("#sale-form [name=buyer]", "Ravi"); await p.fill("#sale-form [name=phone]", "6001234");
  await p.click("#sale-form button[value=save]");
  await p.waitForSelector("#low:not(.hidden)");
  assert.ok((await p.textContent("#low-list")).includes("Side Mirror Left"), "reorder alert");
  await p.click(".item[data-id]:not([data-id=old]) button[data-act=copy]");
  assert.ok((await p.textContent(".item[data-id]:not([data-id=old]) pre")).includes("Foreign Used"), "listing says Foreign Used");
  await p.click("nav button[data-tab=sales]");
  assert.ok((await p.textContent("#sales-log")).includes("Ravi"), "sale in log");
  assert.ok((await p.getAttribute("#sales-log a", "href")).startsWith("https://wa.me/5926001234"), "WhatsApp link gets 592");
  await p.click("#sales-log button[data-sact=deliver] >> nth=0");
  assert.ok((await p.textContent("#sales-log")).includes("Delivered ✓"), "delivered toggle");
  await p.fill("#req-form [name=want]", "Headlight right"); await p.fill("#req-form [name=vehicle]", "Noah 2010"); await p.fill("#req-form [name=phone]", "6005555");
  await p.click("#req-form button[type=submit]");
  assert.ok((await p.textContent("#req-list")).includes("Headlight right"), "request saved");
  assert.ok((await p.textContent("#months")).includes(monthLabel(Date.now())), "monthly table");
  await p.fill("#exp-form [name=amountGyd]", "2000");
  await p.click("#exp-form button[type=submit]");
  await p.click("nav button[data-tab=ship]");
  assert.ok((await p.textContent("#in-list")).includes("1 part · 12 lb"), "shipment summary");
  await p.click("nav button[data-tab=more]");
  await p.click("text=Backup");
  const [dl] = await Promise.all([p.waitForEvent("download"), p.click("#export")]);
  const file = await dl.path();
  const backup = JSON.parse(fs.readFileSync(file, "utf8"));
  assert.ok(Object.values(backup.photos)[0].startsWith("data:image/jpeg"), "photo in backup");
  assert.deepEqual([backup.items.length, backup.shipments.length, backup.requests.length, backup.expenses.length], [2, 1, 1, 1], "backup complete");
  // Restore into a fresh profile, offline.
  const ctx2 = await browser.newContext({ viewport: { width: 400, height: 860 } });
  await ctx2.route("https://open.er-api.com/**", (r) => r.abort());
  const p2 = await ctx2.newPage();
  p2.on("pageerror", (e) => errs.push("restore: " + e.message));
  await p2.goto(url);
  await p2.click("nav button[data-tab=more]"); await p2.click("text=Backup");
  p2.on("dialog", (d) => d.accept());
  await p2.setInputFiles("#import", file);
  await p2.waitForSelector('.item img.cover[src^="blob:"]');
  await p.click("nav button[data-tab=stock]");
  assert.equal(await p2.textContent("#stats"), await p.textContent("#stats"), "restore matches, expenses included");
  assert.deepEqual(errs, []);
  await ctx.close(); await ctx2.close();
});

test("automation: auto rate, stale listing, request match, sort, haggle floor, shipment arrival, settings", async () => {
  const now = Date.now();
  const { p, ctx, errs, rate } = await open({
    "pf.items": [
      pads({ id: "old", make: "Toyota", model: "Axio", created: now - 30 * DAY, listedAt: now - 30 * DAY, url: "https://www.aliexpress.com/item/1.html" }),
      { id: "new", name: "Oil Filter", unitUsd: 1, qty: 20, weightLb: 0.6, status: "ordered", created: now - DAY, sales: [], shipmentId: "s1" },
    ],
    "pf.shipments": [{ id: "s1", name: "Jan sea", freightUsd: "", otherGyd: "", tracking: "GY123", eta: new Date(now + 60 * DAY).toISOString().slice(0, 10) }],
    "pf.requests": [{ id: "r1", date: now, want: "brake pads", vehicle: "Axio 2014", name: "Dev", phone: "6001111", done: false }],
  }, { gyd: 209.5 });
  await p.waitForFunction(() => JSON.parse(localStorage.getItem("pf.settings") || "{}").rate === 209.5);
  assert.equal(rate.calls, 1, "rate fetched once");
  assert.ok((await p.textContent("#stale-list")).includes("30 days"), "stale listing flagged");
  assert.match(await p.textContent("#stale-list"), /try \$\d/, "suggests a price cut");
  assert.ok((await p.textContent("#waiting-list")).includes("Dev wants brake pads"), "request match shown");
  assert.ok((await p.getAttribute("#waiting-list a", "href")).startsWith("https://wa.me/5926001111?text=Hi%20Dev"), "match WhatsApp link");
  const card = await p.textContent(".item[data-id=old]");
  assert.ok(card.includes("1 waiting") && card.includes("aliexpress.com ↗") && card.includes("Lowest"), "card badges");
  await p.selectOption("#sort", "left");
  assert.equal(await p.getAttribute(".item >> nth=0", "data-id"), "old", "sort fewest left");
  await p.click("#stale-list button[data-stale-act=drop]");
  assert.ok(await p.isHidden("#stale"), "stale cleared after drop");
  assert.ok((await p.textContent(".item[data-id=old]")).includes("$6,500 GYD"), "new price applied");
  await p.click(".item[data-id=old] button[data-act=sell]");
  await p.fill("#sale-form [name=priceGyd]", "3000");
  assert.ok((await p.textContent("#sale-floor")).includes("Under your lowest price"), "haggle floor warning");
  await p.click("#sale-form button[value=cancel]");
  await p.click("nav button[data-tab=ship]");
  assert.equal(await p.getAttribute("#in-list a", "href"), "https://t.17track.net/en#nums=GY123", "tracking link");
  for (let i = 0; i < 6; i++) await p.click("#in-list button[data-shact=next]");
  assert.ok((await p.textContent("#in-list")).includes("arrived"), "shipment arrived");
  assert.equal(await p.evaluate(() => JSON.parse(localStorage.getItem("pf.items")).find((x) => x.id === "new").status), "in stock", "parts moved to in stock");
  await p.click("nav button[data-tab=more]");
  await p.click("#sources-card summary");
  assert.ok((await p.locator("#sources .src").count()) >= 6, "sources listed");
  await p.click('details summary >> text="Your rates"');
  await p.uncheck("#settings [name=autoRate]"); await p.fill("#settings [name=rate]", "215");
  await p.click("#settings button[type=submit]");
  await p.waitForFunction(() => JSON.parse(localStorage.getItem("pf.settings")).rate === 215);
  assert.equal(await p.evaluate(() => JSON.parse(localStorage.getItem("pf.settings")).autoRate), false, "auto rate off");
  assert.ok((await p.textContent("#rate-info")).includes("by hand"), "rate info");
  assert.deepEqual(errs, []);
  await ctx.close();
});

test("shipping: incoming stages and an overseas order", async () => {
  const { p, ctx, errs } = await open({ "pf.items": [pads(), { id: "coil", name: "Ignition Coil", unitUsd: 10, qty: 8, weightLb: 1, status: "ordered", created: Date.now(), sales: [] }] });
  await p.click("nav button[data-tab=ship]");
  await p.click("#ship-card summary");
  await p.fill("#ship-form [name=name]", "Coils order"); await p.fill("#ship-form [name=supplier]", "Ruian Parts Co");
  await p.fill("#ship-form [name=tracking]", "LX998CN"); await p.fill("#ship-form [name=eta]", new Date(Date.now() - 5 * DAY).toISOString().slice(0, 10));
  await p.click("#ship-save");
  assert.ok((await p.textContent("#in-list")).includes("late"), "late flag");
  await p.click("#in-list button[data-shact=next]"); await p.click("#in-list button[data-shact=next]");
  assert.equal((await p.textContent("#in-list .pill.listed")).trim(), "shipped");
  await p.click("#in-list button[data-shact=edit]"); await p.fill("#ship-form [name=eta]", new Date(Date.now() + 60 * DAY).toISOString().slice(0, 10)); await p.click("#ship-save");
  assert.ok(!(await p.textContent("#in-list")).includes("late"), "late cleared after edit");
  assert.equal((await p.textContent("#in-list .pill.listed")).trim(), "shipped", "edit keeps stage");
  await p.click(".seg button[data-dir=out]");
  await p.selectOption("#out-part", "pads");
  await p.click("#out-start");
  await p.fill("#sale-form [name=qty]", "2"); await p.fill("#sale-form [name=priceGyd]", "9000");
  await p.fill("#sale-form [name=buyer]", "Anil"); await p.fill("#sale-form [name=phone]", "+597 812 3456");
  await p.fill("#sale-form [name=country]", "Suriname"); await p.selectOption("#sale-form [name=courier]", "DHL Express");
  await p.fill("#sale-form [name=paidGyd]", "5000"); await p.fill("#sale-form [name=chargedGyd]", "6000");
  assert.ok((await p.textContent("#sale-floor")).includes("US$114.29"), "USD total shown");
  await p.click("#sale-form button[value=save]");
  await p.waitForSelector("#out-list [data-sale]");
  const t = await p.textContent("#out-list");
  assert.ok(t.includes("Suriname") && t.includes("unpaid") && t.includes("packed") && t.includes("+$1,000 GYD"), "order card");
  p.once("dialog", (d) => d.accept("1234567890"));
  await p.click("#out-list button[data-oact=tracking]");
  assert.equal((await p.textContent("#out-list .pill.listed")).trim(), "shipped", "tracking moves to shipped");
  assert.ok((await p.getAttribute("#out-list a[href*=wa]", "href")).includes("wa.me/5978123456"), "foreign WhatsApp number");
  await p.click("#out-list button[data-oact=paid]");
  await p.click("#out-list button[data-oact=next]"); await p.click("#out-list button[data-oact=next]");
  assert.equal((await p.textContent("#out-list .pill.sold >> nth=1")).trim(), "delivered");
  await p.click("nav button[data-tab=stock]");
  assert.ok((await p.textContent(".item[data-id=pads]")).includes("8 / 10"), "stock reduced");
  assert.deepEqual(errs, []);
  await ctx.close();
});

test("channels: platform fees, remembered fee, global ideas", async () => {
  const { p, ctx, errs } = await open({ "pf.items": [pads()] });
  await p.click(".item button[data-act=sell]");
  await p.selectOption("#sale-form [name=channel]", "eBay");
  await p.fill("#sale-form [name=feePct]", "13"); await p.fill("#sale-form [name=priceGyd]", "10000");
  assert.ok((await p.textContent("#sale-floor")).includes("eBay fee: −$1,300 GYD"), "fee shown");
  await p.click("#sale-form button[value=save]");
  await p.click(".item button[data-act=sell]");
  assert.equal(await p.inputValue("#sale-form [name=feePct]"), "13", "fee remembered");
  await p.selectOption("#sale-form [name=channel]", "FB Marketplace");
  await p.fill("#sale-form [name=priceGyd]", "8000");
  await p.click("#sale-form button[value=save]");
  // (10000 − 4884) − 1300 + (8000 − 4884)
  await p.waitForFunction(() => document.querySelector("#stats").textContent.includes("$6,932 GYD"));
  await p.click("nav button[data-tab=sales]");
  assert.ok((await p.textContent("#channel-table")).includes("−$1,300 GYD"), "by-channel table");
  await p.click("nav button[data-tab=more]");
  await p.click("[data-market=global]");
  const g = await p.textContent("#ideas");
  assert.ok(g.includes("OBD2 Bluetooth scanner") && !g.includes("Stabilizer link"), "global list");
  assert.deepEqual(errs, []);
  await ctx.close();
});

test("business: multi-part order, receipt, return, expenses, buyers, CSV", async () => {
  const { p, ctx, errs } = await open({
    "pf.items": [pads(), { id: "filt", name: "Oil Filter", unitUsd: 1, qty: 20, weightLb: 0.6, status: "listed", priceGyd: 1500, created: Date.now(), sales: [] }],
    "pf.settings": { business: "Ravi Auto Parts", contact: "600-9999" },
  }, { ctxOpts: { permissions: ["clipboard-read", "clipboard-write"] } });
  // One order with two parts
  await p.click(".item[data-id=pads] button[data-act=sell]");
  await p.fill("#sale-form [name=qty]", "2"); await p.fill("#sale-form [name=priceGyd]", "9000");
  await p.fill("#sale-form [name=buyer]", "Kim"); await p.fill("#sale-form [name=phone]", "6007777");
  await p.click("#add-line");
  await p.selectOption("#extra-lines select", "filt");
  await p.fill("#extra-lines input >> nth=0", "3");
  assert.equal(await p.inputValue("#extra-lines input >> nth=1"), "1500", "line price prefilled");
  await p.click("#sale-form button[value=save]");
  await p.waitForFunction(() => JSON.parse(localStorage.getItem("pf.items")).every((x) => x.sales.length === 1));
  const saved = await p.evaluate(() => JSON.parse(localStorage.getItem("pf.items")));
  assert.ok(saved[0].sales[0].orderId && saved[0].sales[0].orderId === saved[1].sales[0].orderId, "lines share an order");
  assert.equal(saved[1].sales[0].qty, 3);
  // Receipt lists both parts
  await p.click("nav button[data-tab=sales]");
  await p.click("#sales-log button[data-sact=receipt] >> nth=0");
  const r = await p.textContent("#rcpt-text");
  assert.ok(r.startsWith("Ravi Auto Parts · Receipt"), "business name on receipt");
  assert.ok(r.includes("2 × Front Brake Pads") && r.includes("3 × Oil Filter") && r.includes("Total: $22,500 GYD"), "both lines and total");
  assert.ok((await p.getAttribute("#rcpt-wa", "href")).startsWith("https://wa.me/5926007777?text="), "receipt WhatsApp");
  await p.click("#rcpt-copy");
  assert.equal(await p.evaluate(() => navigator.clipboard.readText()), r, "receipt copied");
  await shot(p, "v8-receipt.png");
  await p.click("#rcpt-dlg button[value=close]");
  // Return one pad, restocked, refund 9000
  const padRow = p.locator("#sales-log [data-item=pads]");
  await padRow.locator("button[data-sact=return]").click();
  await p.fill("#ret-form [name=qty]", "1"); await p.fill("#ret-form [name=refundGyd]", "9000");
  await p.click("#ret-form button[value=save]");
  await p.waitForSelector("#sales-log .tag.warn");
  assert.ok((await padRow.textContent()).includes("1 returned · −$9,000 GYD · restocked"), "return tag");
  // Expense comes off profit
  await p.selectOption("#exp-form [name=category]", "Ads");
  await p.fill("#exp-form [name=amountGyd]", "1000"); await p.fill("#exp-form [name=note]", "FB boost");
  await p.click("#exp-form button[type=submit]");
  assert.ok((await p.textContent("#exp-list")).includes("Ads · $1,000 GYD"), "expense listed");
  assert.ok((await p.textContent("#months")).includes("−$1,000 GYD"), "expense in monthly table");
  assert.ok((await p.textContent("#buyer-list")).includes("Kim"), "buyer listed");
  await shot(p, "v8-sales.png");
  // CSV downloads
  const [csv] = await Promise.all([p.waitForEvent("download"), p.click("#csv-sales")]);
  const rows = fs.readFileSync(await csv.path(), "utf8").replace(/^\ufeff/, "").split("\r\n");
  assert.equal(rows.length, 3, "header + 2 lines");
  assert.ok(rows.some((x) => x.includes("Front Brake Pads,04465-52260,2,9000,1,9000,9000")), "return in CSV");
  const [ecsv] = await Promise.all([p.waitForEvent("download"), p.click("#csv-exp")]);
  assert.ok(fs.readFileSync(await ecsv.path(), "utf8").includes("Ads,1000,FB boost"), "expenses CSV");
  // Stock and profit on the Parts tab: 1 pad back on the shelf
  await p.click("nav button[data-tab=stock]");
  assert.ok((await p.textContent(".item[data-id=pads]")).includes("9 / 10"), "restocked unit back");
  assert.ok((await p.textContent("#stats")).includes("Profit after expenses"), "net profit stat");
  assert.deepEqual(errs, []);
  await ctx.close();
});

test("bug fixes: Escape doesn't save, hostile/broken backups, evening date in Guyana", async () => {
  const { p, ctx, errs } = await open({ "pf.items": [pads()] }, { ctxOpts: { timezoneId: "America/Guyana" } });
  // Escape after an earlier save must not record a sale.
  await p.click(".item button[data-act=sell]");
  await p.click("#sale-form button[value=save]");
  await p.waitForFunction(() => JSON.parse(localStorage.getItem("pf.items"))[0].sales.length === 1);
  await p.click(".item button[data-act=sell]");
  await p.keyboard.press("Escape");
  await p.waitForTimeout(200);
  assert.equal(await p.evaluate(() => JSON.parse(localStorage.getItem("pf.items"))[0].sales.length), 1, "Escape saved nothing");
  // Same for the return dialog.
  await p.click("nav button[data-tab=sales]");
  await p.click("#sales-log button[data-sact=return]");
  await p.click("#ret-form button[value=save]");
  await p.waitForSelector("#sales-log .tag.warn");
  await p.evaluate(() => { const it = JSON.parse(localStorage.getItem("pf.items")); delete it[0].sales[0].returned; localStorage.setItem("pf.items", JSON.stringify(it)); });
  await p.reload();
  await p.click("nav button[data-tab=sales]");
  await p.click("#sales-log button[data-sact=return]");
  await p.keyboard.press("Escape");
  await p.waitForTimeout(200);
  assert.equal(await p.evaluate(() => JSON.parse(localStorage.getItem("pf.items"))[0].sales[0].returned), undefined, "Escape saved no return");

  // A backup with markup in number fields: imported as numbers, no script runs.
  const dir = fs.mkdtempSync(path.join(process.env.RUNNER_TEMP || "/tmp", "pf-"));
  const bad = path.join(dir, "bad.json");
  const xss = "<img src=x onerror=window.pwned=1>";
  fs.writeFileSync(bad, JSON.stringify({ items: [pads({ sales: [{ id: "s", date: Date.now(), qty: xss, priceGyd: 5000, returned: { qty: xss, refundGyd: 1 } }] })], settings: { vatPct: xss, minMarginPct: xss, marginPct: xss } }));
  p.on("dialog", (d) => d.accept());
  await p.click("nav button[data-tab=more]"); await p.click("text=Backup");
  await p.setInputFiles("#import", bad);
  await p.waitForFunction(() => JSON.parse(localStorage.getItem("pf.settings")).vatPct === 0);
  await p.click("nav button[data-tab=quick]"); await p.click("nav button[data-tab=sales]");
  assert.equal(await p.evaluate(() => window.pwned), undefined, "no script ran");
  assert.equal(await p.evaluate(() => typeof JSON.parse(localStorage.getItem("pf.items"))[0].sales[0].qty), "number");

  // A backup whose photo can't be read leaves the current data alone.
  const before = await p.evaluate(() => localStorage.getItem("pf.items"));
  const broken = path.join(dir, "broken.json");
  fs.writeFileSync(broken, JSON.stringify({ items: [{ id: "z", name: "Other" }], photos: { p1: "data:image/png;base64,%%%" } }));
  await p.click("nav button[data-tab=more]");
  await p.setInputFiles("#import", broken);
  await p.waitForTimeout(500);
  await p.click("nav button[data-tab=stock]");
  await p.click(".item button[data-act=sell]"); await p.click("#sale-form button[value=save]");
  await p.waitForTimeout(200);
  assert.deepEqual(await p.evaluate(() => JSON.parse(localStorage.getItem("pf.items")).map((x) => x.id)), ["pads"], "old parts kept after failed import");
  assert.ok(before.includes("pads"));

  // 21:30 on Jan 31 in Georgetown is already Feb 1 in UTC: the default date must still be Jan 31.
  await p.clock.setFixedTime(new Date("2027-01-31T21:30:00-04:00"));
  await p.click(".item button[data-act=sell]");
  assert.equal(await p.inputValue("#sale-form [name=date]"), "2027-01-31", "sale date is local");
  await p.click("#sale-form button[value=cancel]");
  assert.deepEqual(errs.filter((e) => !/Could not read backup|ERR_|Failed to fetch|net::/.test(e)), []);
  await ctx.close();
});

test("backup reminder, reorder as a new batch, deposits and payments", async () => {
  const { p, ctx, errs } = await open({ "pf.items": [pads({ qty: 4, sales: [{ id: "s0", date: Date.now() - 864e5, qty: 3, priceGyd: 9000 }] })] });
  // Never backed up: reminder shows; backing up clears it.
  assert.ok((await p.textContent("#backup-due")).includes("Never backed up"));
  const [dl] = await Promise.all([p.waitForEvent("download"), p.click("#backup-now")]);
  assert.ok(JSON.parse(fs.readFileSync(await dl.path(), "utf8")).items.length === 1, "backup file");
  await p.waitForSelector("#backup-due.hidden", { state: "attached" });

  // Reorder at a new price: new batch, old profit unchanged, no reorder alert for the old batch.
  const profitOf = async () => (await p.textContent("#stats")).match(/(\$[\d,]+ GYD)Profit/)[1];
  const profitBefore = await profitOf();
  assert.ok((await p.textContent("#low-list")).includes("Front Brake Pads"));
  await p.click("#low-list button[data-low-reorder]");
  assert.equal(await p.inputValue("#form [name=name]"), "Front Brake Pads", "details copied");
  assert.equal(await p.inputValue("#form [name=partNo]"), "04465-52260");
  await p.fill("#form [name=unitUsd]", "9"); await p.fill("#form [name=qty]", "10");
  await p.click("#form button[type=submit]");
  const saved = await p.evaluate(() => JSON.parse(localStorage.getItem("pf.items")));
  assert.equal(saved.length, 2);
  assert.equal(saved[0].batchOf, "pads", "linked batch");
  assert.equal(saved[0].status, "ordered");
  assert.equal(await profitOf(), profitBefore, "profit already made is unchanged");
  assert.ok(await p.isHidden("#low"), "no reorder alert once reordered");
  assert.ok((await p.textContent(".item[data-id=pads]")).includes("batch 1 of 2"));

  // Part-paid sale: shows as owed; payments settle it.
  await p.click(".item[data-id=pads] button[data-act=sell]");
  await p.fill("#sale-form [name=priceGyd]", "10000"); await p.fill("#sale-form [name=buyer]", "Lee"); await p.fill("#sale-form [name=phone]", "6002222");
  await p.fill("#sale-form [name=deposit]", "4000");
  await p.click("#sale-form button[value=save]");
  await p.click("nav button[data-tab=sales]");
  assert.ok((await p.textContent("#owed-list")).includes("Lee owes $6,000 GYD"));
  assert.ok((await p.getAttribute("#owed-list a", "href")).startsWith("https://wa.me/5926002222?text="), "reminder link");
  p.once("dialog", (d) => d.accept("2000"));
  await p.click("#owed-list button[data-pay]");
  assert.ok((await p.textContent("#owed-list")).includes("Lee owes $4,000 GYD"));
  await p.click("#sales-log button[data-sact=receipt] >> nth=0");
  assert.match(await p.textContent("#rcpt-text"), /Paid: \$6,000 GYD\nBalance due: \$4,000 GYD/);
  await p.click("#rcpt-dlg button[value=close]");
  p.once("dialog", (d) => d.accept("4000"));
  await p.click("#owed-list button[data-pay]");
  await p.waitForSelector("#owed.hidden", { state: "attached" });
  assert.deepEqual(errs, []);
  await ctx.close();
});
