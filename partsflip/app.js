import {
  DEFAULT_SETTINGS, STATUSES, IDEAS, landedCost, suggestedPrice, profit, listingText, fitment, totals, gyd,
  priceTiers, maxBuyUsd, rankIdeas, topSellers, roi, salesOf, soldQty, leftOf, qtyOf, applyShipments,
  shipmentSummary, monthly, fastMovers, lowStock, marketStats, whatsappLink,
  floorPrice, staleListings, matchRequests, parseRate, SORTS, sortItems, SOURCES, searchLinks,
  CHANNELS, byChannel, backupDue, batchKey, batchInfo, owing, saleRevenue, orderLines, receiptText, buyers, EXPENSE_CATS, salesCsv, expensesCsv, GLOBAL_IDEAS, IN_STAGES, OUT_STAGES, COUNTRIES, COURIERS, inStage, nextStage, isLate, trackingUrl, shipNet, intlOrders, intlSummary,
} from "./logic.js";

const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const load = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } };
const usd = (n) => "US$" + Number(n || 0).toFixed(2);
const uid = () => crypto.randomUUID();
const day = (t) => new Date(t).toLocaleDateString("en-GB", { day: "numeric", month: "short" });
const isUrl = (u) => /^https?:\/\//i.test(u || "");
// Today's date on the phone's clock (toISOString is UTC: wrong after 8 pm in Guyana).
const localDay = () => new Date(Date.now() - new Date().getTimezoneOffset() * 6e4).toISOString().slice(0, 10);
const host = (u) => { try { return new URL(u).hostname.replace(/^www\./, ""); } catch { return "Supplier"; } };

let settings = { ...DEFAULT_SETTINGS, ...load("pf.settings", {}) };
let items = load("pf.items", []);
let shipments = load("pf.shipments", []);
let requests = load("pf.requests", []);
let expenses = load("pf.expenses", []);
// Old saves kept one soldQty/soldGyd pair per part: turn it into the sales log.
for (const it of items) if (!Array.isArray(it.sales)) { it.sales = salesOf(it); delete it.soldQty; delete it.soldGyd; }

function save() {
  try {
    localStorage.setItem("pf.items", JSON.stringify(items));
    localStorage.setItem("pf.settings", JSON.stringify(settings));
    localStorage.setItem("pf.shipments", JSON.stringify(shipments));
    localStorage.setItem("pf.requests", JSON.stringify(requests));
    localStorage.setItem("pf.expenses", JSON.stringify(expenses));
  } catch (err) { alert("Could not save: phone storage is full. Export a backup and delete old parts.\n" + err.message); }
}
const view = () => applyShipments(items, shipments);
const viewOf = (it) => view()[items.indexOf(it)] || it;

function toast(msg) {
  document.querySelectorAll(".toast").forEach((x) => x.remove());
  const t = Object.assign(document.createElement("div"), { className: "toast", textContent: msg });
  document.body.append(t);
  setTimeout(() => t.remove(), 1800);
}

// ---------- Photos: kept in IndexedDB (localStorage is too small for images) ----------
const dbp = new Promise((res, rej) => {
  const r = indexedDB.open("partsflip", 1);
  r.onupgradeneeded = () => r.result.createObjectStore("photos");
  r.onsuccess = () => res(r.result);
  r.onerror = () => rej(r.error);
});
async function idb(mode, fn) {
  const db = await dbp;
  return new Promise((res, rej) => {
    const tx = db.transaction("photos", mode);
    const req = fn(tx.objectStore("photos"));
    tx.oncomplete = () => res(req?.result);
    tx.onerror = () => rej(tx.error);
  });
}
const putPhoto = (id, blob) => idb("readwrite", (s) => s.put(blob, id));
const getPhoto = (id) => idb("readonly", (s) => s.get(id));
const delPhotos = (ids) => ids.length ? idb("readwrite", (s) => { ids.forEach((id) => s.delete(id)); }) : null;
// Batches of one part share photos: delete only those no part uses any more.
const delUnused = (ids) => delPhotos(ids.filter((id) => !items.some((x) => (x.photos || []).includes(id))));
const urls = new Map();
async function photoUrl(id) {
  if (!urls.has(id)) { const b = await getPhoto(id); urls.set(id, b ? URL.createObjectURL(b) : ""); }
  return urls.get(id);
}
async function shrink(file, max = 1280) {
  const bmp = await createImageBitmap(file);
  const k = Math.min(1, max / Math.max(bmp.width, bmp.height));
  const c = Object.assign(document.createElement("canvas"), { width: Math.round(bmp.width * k), height: Math.round(bmp.height * k) });
  c.getContext("2d").drawImage(bmp, 0, 0, c.width, c.height);
  return new Promise((res) => c.toBlob(res, "image/jpeg", 0.82));
}
// Fill <img data-photo="id"> once their blobs load.
function hydrate(root) {
  root.querySelectorAll("img[data-photo]").forEach(async (img) => { img.src = await photoUrl(img.dataset.photo); });
}

// ---------- Tabs ----------
for (const st of STATUSES) { $("#form [name=status]").add(new Option(st, st)); $("#filter").add(new Option(st, st)); }
for (const [k, label] of Object.entries(SORTS)) $("#sort").add(new Option(label, k));
$("#sort").value = localStorage.getItem("pf.sort") || "newest";
const TABS = ["stock", "quick", "edit", "ship", "sales", "more"];
for (const c of COUNTRIES) $("#countries").append(new Option(c));
for (const c of COURIERS) $("#sale-form [name=courier]").add(new Option(c, c));
for (const c of CHANNELS) $("#sale-form [name=channel]").add(new Option(c, c));
function show(tab) {
  for (const b of document.querySelectorAll("nav.tabs button")) b.setAttribute("aria-pressed", b.dataset.tab === tab);
  for (const t of TABS) $("#tab-" + t).classList.toggle("hidden", t !== tab);
  ({ stock: render, sales: renderSales, more: renderMore, quick: updateQuick, ship: renderShip })[tab]?.();
  scrollTo({ top: 0 });
}
document.querySelectorAll("nav.tabs button").forEach((b) => b.addEventListener("click", () => { if (b.dataset.tab === "edit") openForm(null); show(b.dataset.tab); }));

// ---------- Shared pieces ----------
function breakdownHtml(c, price) {
  return [
    ["Goods + supplier shipping", c.goods], ["Freight to Guyana", c.freight], [`Duty ${c.dutyPct}%`, c.duty],
    [`VAT ${settings.vatPct}%`, c.vat], ["Other", c.other],
  ].filter(([k, v]) => v || k !== "Other").map(([k, v]) => `<span>${k}</span><span>${gyd(v)}</span>`).join("")
    + `<span class="sum">Landed cost / unit</span><span class="sum">${gyd(c.total)}</span>`
    + (price ? `<span class="sum">Your price</span><span class="sum pos">${gyd(price)} · +${gyd(price - c.total)}</span>` : "");
}
function tiersHtml(cost) {
  if (!cost) return "";
  return priceTiers(cost, settings).map((t, i) => `<div class="tier${i === 1 ? " best" : ""}">
    <span>${t.label}</span><b>${gyd(t.price).replace(" GYD", "")}</b><small>+${gyd(t.profit).replace(" GYD", "")} · ${t.marginPct}%</small></div>`).join("");
}
const setDutyPlaceholders = () => document.querySelectorAll(".duty-default").forEach((i) => { i.placeholder = `default ${settings.dutyPct}`; });

// ---------- Parts ----------
function render() {
  const v = view();
  const t = totals(v, settings, expenses);
  $("#stats").innerHTML = [
    ["Invested", gyd(t.invested)], ["Stock at cost", gyd(t.stockValue)],
    ["Sales", gyd(t.revenue)], [t.expenses ? "Profit after expenses" : "Profit made", gyd(t.net), t.net >= 0 ? "hl" : ""],
  ].map(([k, val, c]) => `<div class="stat ${c || ""}"><b>${esc(val)}</b><span>${k}</span></div>`).join("");

  const last = Number(localStorage.getItem("pf.lastBackup")) || 0, due = backupDue(last, items.length);
  $("#backup-due").classList.toggle("hidden", !due);
  $("#backup-due").innerHTML = due ? `<div class="list-row"><div class="grow"><b>Back up your data</b>
    <span class="muted">${last ? `Last backup ${Math.floor((Date.now() - last) / 864e5)} days ago` : "Never backed up"}. Everything lives only on this phone.</span></div>
    <button class="primary" id="backup-now">Back up now</button></div>` : "";

  const low = lowStock(v, settings);
  $("#low").classList.toggle("hidden", !low.length);
  $("#low-list").innerHTML = low.map((it) => `<div class="list-row"><div class="grow"><b>${esc(it.name)}</b>
    <span class="muted">${leftOf(it)} left · ${soldQty(it)} sold</span></div>
    ${isUrl(it.url) ? `<a class="btn ghost" href="${esc(it.url)}" target="_blank" rel="noopener noreferrer">Supplier ↗</a>` : ""}
    <button class="gold" data-low-reorder="${esc(it.id)}">Reorder</button></div>`).join("");

  const waiting = v.filter((it) => leftOf(it) > 0).flatMap((it) => matchRequests(it, requests).map((r) => ({ it, r })));
  $("#waiting").classList.toggle("hidden", !waiting.length);
  $("#waiting-list").innerHTML = waiting.map(({ it, r }) => `<div class="list-row"><div class="grow"><b>${esc(r.name || "Someone")} wants ${esc(r.want)}</b>
    <span class="muted">You have: ${esc(it.name)} · ${gyd(profit(it, settings).price)}</span></div>
    ${r.phone ? `<a class="btn primary" href="${esc(whatsappLink(`Hi${r.name ? " " + r.name : ""}, I have the ${it.name} you asked about${r.vehicle ? " for your " + r.vehicle : ""}. Price: ${gyd(profit(it, settings).price)}.`, r.phone))}" target="_blank" rel="noopener">WhatsApp</a>` : ""}
    <button class="ghost" data-req-done="${esc(r.id)}">Done</button></div>`).join("");

  const stale = staleListings(v, settings);
  $("#stale").classList.toggle("hidden", !stale.length);
  $("#stale-list").innerHTML = stale.map((x) => `<div class="list-row" data-stale="${esc(x.item.id)}"><div class="grow"><b>${esc(x.item.name)}</b>
    <span class="muted">${x.days} days · asking ${gyd(x.asking)}${x.newPrice ? ` · try ${gyd(x.newPrice)}` : " · already at your lowest price"}</span></div>
    ${x.newPrice ? `<button class="gold" data-stale-act="drop" data-price="${x.newPrice}">Drop price</button>` : ""}
    <button class="primary" data-stale-act="repost">Reposted</button></div>`).join("");

  const top = topSellers(v, settings, 3);
  $("#top").classList.toggle("hidden", !top.length);
  const best = Math.max(1, ...top.map((r) => r.made));
  $("#top-list").innerHTML = top.map((r) => `<div style="margin-bottom:10px">
    <div class="row"><b style="flex:1;font-size:14px">${esc(r.item.name)}</b><span class="muted">${r.sold} sold · ROI ${r.roi}%</span><b class="${r.made >= 0 ? "pos" : "neg"}">${gyd(r.made)}</b></div>
    <div class="bar"><i style="width:${Math.max(4, r.made / best * 100)}%"></i></div></div>`).join("");

  const q = $("#search").value.trim().toLowerCase();
  const f = $("#filter").value;
  const shown = sortItems(v, $("#sort").value, settings).filter((it) => (!f || it.status === f) && (!q || [it.name, it.make, it.model, it.partNo].join(" ").toLowerCase().includes(q)));
  $("#list").innerHTML = shown.length ? shown.map((it) => {
    const p = profit(it, settings);
    const left = leftOf(it);
    const mk = marketStats(it);
    const ship = shipments.find((s) => s.id === it.shipmentId);
    const bt = batchInfo(v, it);
    return `<div class="card item" data-id="${esc(it.id)}" data-status="${esc(it.status)}">
      <div class="row" style="flex-wrap:nowrap;align-items:flex-start">
        ${it.photos?.length ? `<img class="cover" data-photo="${esc(it.photos[0])}" alt="">` : ""}
        <div style="flex:1;min-width:0"><div class="row"><h3>${esc(it.name)}</h3>${matchRequests(it, requests).length && leftOf(it) ? `<span class="badge">${matchRequests(it, requests).length} waiting</span>` : ""}${bt.of > 1 ? `<span class="tag">batch ${bt.n} of ${bt.of}</span>` : ""}<span class="pill ${esc(it.status)}">${esc(it.status)}</span></div>
        <div class="muted">${esc(fitment(it) || "No fitment set")}${it.partNo ? " · #" + esc(it.partNo) : ""}${ship ? " · 📦 " + esc(ship.name) : ""}${it.freightMode === "sea" ? " · sea" : ""}</div></div>
      </div>
      <div class="money">
        <div>Cost<b>${gyd(p.cost)}</b></div>
        <div>Sell<b>${gyd(p.price)}</b></div>
        <div>Profit<b class="${p.each >= 0 ? "pos" : "neg"}">${p.each >= 0 ? "+" : ""}${gyd(p.each)}</b></div>
        <div>ROI<b class="${p.each >= 0 ? "pos" : "neg"}">${roi(p.cost, p.price)}%</b></div>
        <div>Left<b>${left} / ${qtyOf(it)}</b></div>
        <div>Lowest<b>${gyd(floorPrice(p.cost, settings))}</b></div>
        ${mk ? `<div>FB avg (${mk.n})<b>${gyd(mk.avg)}</b></div>` : ""}
      </div>
      <div class="row">
        <button data-act="copy" class="primary">Copy listing</button>
        <button data-act="share">Share</button>
        ${left ? `<button data-act="sell" class="gold">Record sale</button>` : ""}
      </div>
      <div class="sub">
        <button data-act="wa" class="ghost">WhatsApp</button>
        <button data-act="check" class="ghost">Log FB price</button>
        <button data-act="edit" class="ghost">Edit</button>
        <button data-act="reorder" class="ghost">Reorder</button>
        ${isUrl(it.url) ? `<a class="btn ghost" href="${esc(it.url)}" target="_blank" rel="noopener noreferrer">${esc(host(it.url))} ↗</a>` : ""}
        <button data-act="del" class="ghost danger">Delete</button>
      </div>
      <pre class="hidden"></pre>
    </div>`;
  }).join("") : items.length
    ? `<div class="card empty muted">No parts match.</div>`
    : `<div class="card empty"><b>No parts yet</b><span class="muted">Price a part in <b>Price</b>, pick one from <b>More → Best parts to buy</b>, or tap <b>+</b>.</span></div>`;
  hydrate($("#list"));
}
$("#search").addEventListener("input", render);
$("#filter").addEventListener("change", render);
$("#sort").addEventListener("change", () => { localStorage.setItem("pf.sort", $("#sort").value); render(); });

$("#backup-due").addEventListener("click", (e) => { if (e.target.closest("#backup-now")) backup(); });
$("#low-list").addEventListener("click", (e) => {
  const it = items.find((x) => x.id === e.target.closest("[data-low-reorder]")?.dataset.lowReorder);
  if (it) reorder(it);
});
// A reorder is a new batch: same part details, its own price, qty and shipment, so old stock keeps its cost.
let pendingBatch = null;
function reorder(it) {
  const { id, created, sales, listedAt, repostedAt, priceChecks, shipmentId, batchOf, ...rest } = it;
  openForm(null, { ...rest, status: "ordered" });
  pendingBatch = batchKey(it);
  $("#form-title").textContent = "Reorder: new batch";
  show("edit");
  toast("Set this batch's price, quantity and shipment");
}

$("#stale-list").addEventListener("click", (e) => {
  const btn = e.target.closest("button[data-stale-act]");
  if (!btn) return;
  const it = items.find((x) => x.id === btn.closest("[data-stale]").dataset.stale);
  if (!it) return;
  if (btn.dataset.staleAct === "drop") { it.priceGyd = Number(btn.dataset.price); toast("Price dropped. Update the FB listing and repost."); }
  it.repostedAt = Date.now(); // a price drop means a fresh listing too
  save(); render();
});
$("#waiting-list").addEventListener("click", (e) => {
  const r = requests.find((x) => x.id === e.target.closest("[data-req-done]")?.dataset.reqDone);
  if (r) { r.done = true; save(); render(); }
});

async function photoFiles(it) {
  const files = [];
  for (const [i, id] of (it.photos || []).entries()) {
    const b = await getPhoto(id);
    if (b) files.push(new File([b], `part-${i + 1}.jpg`, { type: "image/jpeg" }));
  }
  return files;
}

$("#list").addEventListener("click", async (e) => {
  const btn = e.target.closest("button[data-act]");
  if (!btn) return;
  const card = btn.closest(".item");
  const it = items.find((x) => x.id === card.dataset.id);
  if (!it) return;
  const text = () => listingText(viewOf(it), settings);
  const act = btn.dataset.act;
  if (act === "copy") {
    const pre = card.querySelector("pre");
    pre.textContent = text();
    pre.classList.remove("hidden");
    try { await navigator.clipboard.writeText(text()); toast("Listing copied. Paste it into FB Marketplace."); } catch { toast("Copy blocked. Select the text below."); }
  } else if (act === "share") {
    const files = await photoFiles(it);
    const data = { title: it.name, text: text(), ...(files.length && navigator.canShare?.({ files }) ? { files } : {}) };
    if (navigator.share) { try { await navigator.share(data); } catch (err) { if (err.name !== "AbortError") toast("Share failed"); } }
    else open(whatsappLink(text()), "_blank", "noopener");
  } else if (act === "wa") {
    open(whatsappLink(text()), "_blank", "noopener");
  } else if (act === "sell") {
    openSale(it);
  } else if (act === "check") {
    const v = prompt(`What price is ${it.name} listed for on FB (GYD)?`);
    if (v === null) return;
    if (!(Number(v) > 0)) return toast("Enter a price in GYD");
    (it.priceChecks ||= []).push({ date: Date.now(), gyd: Number(v) });
    save(); render(); toast("FB price logged");
  } else if (act === "edit") {
    openForm(it); show("edit");
  } else if (act === "reorder") {
    reorder(it);
  } else if (act === "del" && confirm(`Delete “${it.name}” and its sales history?`)) {
    items = items.filter((x) => x !== it); save(); delUnused(it.photos || []); render();
  }
});

// ---------- Record a sale ----------
const saleDlg = $("#sale-dlg"), saleForm = $("#sale-form");
let saleItem = null, saleFloor = 0;
const usdOf = (g) => usd(Number(g || 0) / Number(settings.rate || 1));
function updateSaleFloor() {
  const price = Number(saleForm.elements.priceGyd.value);
  $("#intl-fields").classList.toggle("hidden", !saleForm.elements.abroad.checked);
  $("#sale-floor").innerHTML = price && price < saleFloor
    ? `<span class="neg">Under your lowest price (${gyd(saleFloor)}): below ${settings.minMarginPct}% profit.</span>`
    : `Lowest you should accept: ${gyd(saleFloor)}`;
  if (feeOf()) $("#sale-floor").innerHTML += `<br>${esc(saleForm.elements.channel.value)} fee: −${gyd(feeOf())}`;
  if (saleForm.elements.abroad.checked) {
    const qty = Number(saleForm.elements.qty.value) || 1, ship = Number(saleForm.elements.chargedGyd.value) || 0;
    $("#sale-floor").innerHTML += `<br>Buyer pays ${gyd(price * qty + ship)} ≈ <b>${usdOf(price * qty + ship)}</b>`;
  }
}
saleForm.addEventListener("input", updateSaleFloor);
// Remembered fee % per channel: picking a channel fills in its last fee.
saleForm.elements.channel.addEventListener("change", () => { saleForm.elements.feePct.value = load("pf.channelFees", {})[saleForm.elements.channel.value] ?? ""; updateSaleFloor(); });
const feeOf = () => Math.round((Number(saleForm.elements.priceGyd.value) || 0) * (Number(saleForm.elements.qty.value) || 1) * (Number(saleForm.elements.feePct.value) || 0) / 100);
const extraLines = $("#extra-lines");
$("#add-line").addEventListener("click", () => {
  const opts = items.filter((x) => x !== saleItem && leftOf(x) > 0);
  if (!opts.length) return toast("No other parts in stock");
  const row = Object.assign(document.createElement("div"), { className: "line-row" });
  row.innerHTML = `<select aria-label="Part">${opts.map((x) => `<option value="${esc(x.id)}">${esc(x.name)} (${leftOf(x)} left)</option>`).join("")}</select>
    <input type="number" min="1" step="1" value="1" aria-label="Units" inputmode="numeric">
    <input type="number" min="0" step="1" aria-label="Price each (GYD)" inputmode="numeric">
    <button type="button" class="ghost danger" aria-label="Remove part">×</button>`;
  const [sel, , price] = row.children;
  const fill = () => { const x = items.find((y) => y.id === sel.value); price.value = Number(x.priceGyd) || profit(viewOf(x), settings).price; };
  sel.addEventListener("change", fill); fill();
  row.lastElementChild.addEventListener("click", () => row.remove());
  extraLines.append(row);
});
function openSale(it, abroad = false) {
  saleItem = it;
  saleForm.reset();
  extraLines.replaceChildren();
  saleForm.elements.abroad.checked = abroad;
  const ch = localStorage.getItem("pf.lastChannel") || CHANNELS[0];
  saleForm.elements.channel.value = ch;
  saleForm.elements.feePct.value = load("pf.channelFees", {})[ch] ?? "";
  $("#sale-title").textContent = "Sold: " + it.name;
  saleForm.elements.qty.max = leftOf(it);
  saleForm.elements.priceGyd.value = Number(it.priceGyd) || profit(viewOf(it), settings).price;
  saleForm.elements.date.value = localDay();
  saleFloor = floorPrice(profit(viewOf(it), settings).cost, settings);
  updateSaleFloor();
  saleDlg.returnValue = ""; // Escape / back closes without setting it
  saleDlg.showModal();
}
saleDlg.addEventListener("close", () => {
  if (saleDlg.returnValue !== "save" || !saleItem) return;
  const d = Object.fromEntries(new FormData(saleForm));
  const it = saleItem;
  const qty = Math.min(leftOf(it), Math.max(1, Math.floor(Number(d.qty)) || 1));
  // Date input is local midday so the month never shifts across time zones.
  const feePct = Math.max(0, Number(d.feePct) || 0);
  const sale = { id: uid(), date: new Date(d.date + "T12:00").getTime() || Date.now(), qty, priceGyd: Number(d.priceGyd) || 0, buyer: d.buyer, phone: d.phone, delivered: !!d.delivered,
    channel: d.channel, feeGyd: Math.round((Number(d.priceGyd) || 0) * qty * feePct / 100) };
  if (d.deposit !== "") sale.paidGyd = Math.max(0, Number(d.deposit) || 0);
  localStorage.setItem("pf.lastChannel", d.channel);
  localStorage.setItem("pf.channelFees", JSON.stringify({ ...load("pf.channelFees", {}), [d.channel]: feePct }));
  if (d.abroad) {
    const stage = d.tracking ? "shipped" : "packed";
    sale.intl = { country: d.country, courier: d.courier, tracking: d.tracking, paidGyd: Number(d.paidGyd) || 0, chargedGyd: Number(d.chargedGyd) || 0, buyerPaid: !!d.buyerPaid, stage, stageAt: { [stage]: Date.now() } };
    sale.delivered = false;
  }
  // Other parts in the same order: one sale line each, linked by orderId. Shipping stays on the first line.
  const lines = [[it, sale]];
  for (const row of extraLines.children) {
    const [sel, q, p] = row.children, x = items.find((y) => y.id === sel.value);
    const n = Math.min(x ? leftOf(x) - lines.filter(([y]) => y === x).reduce((s, [, l]) => s + l.qty, 0) : 0, Math.max(1, Math.floor(Number(q.value)) || 1));
    if (n > 0) lines.push([x, { id: uid(), date: sale.date, qty: n, priceGyd: Number(p.value) || 0, buyer: sale.buyer, phone: sale.phone, delivered: sale.delivered,
      channel: sale.channel, feeGyd: Math.round((Number(p.value) || 0) * n * feePct / 100) }]);
  }
  const orderId = lines.length > 1 ? uid() : null;
  for (const [x, l] of lines) {
    if (orderId) l.orderId = orderId;
    x.sales.push(l);
    if (x.status === "sourcing" || x.status === "ordered" || x.status === "in stock") x.status = "listed";
    if (leftOf(x) === 0) x.status = "sold";
  }
  save();
  if (!$("#tab-ship").classList.contains("hidden")) renderShip(); else render();
  toast(sale.intl ? `Overseas order to ${sale.intl.country || "abroad"} saved` : "Sale recorded");
});

// ---------- Add / edit form ----------
const form = $("#form");
const formData = () => Object.fromEntries(new FormData(form));
let editingId = null, formPhotos = [], newPhotos = [];
function fillShipmentSelect(sel) {
  const cur = sel.value;
  sel.length = 1;
  for (const s of shipments) sel.add(new Option(s.name, s.id));
  sel.value = cur;
}
function openForm(it, prefill = {}) {
  if (newPhotos.length) delPhotos(newPhotos); // abandoned edit
  editingId = it?.id ?? null;
  pendingBatch = null;
  form.reset();
  fillShipmentSelect(form.elements.shipmentId);
  $("#form-title").textContent = it ? "Edit part" : "Add part";
  for (const [k, v] of Object.entries(it || prefill)) if (form.elements[k] && typeof v !== "object") form.elements[k].value = v ?? "";
  formPhotos = [...((it || prefill).photos || [])];
  newPhotos = [];
  renderFormPhotos();
  updatePreview();
}
function renderFormPhotos() {
  $("#form-photos").innerHTML = formPhotos.map((id) => `<div class="ph"><img data-photo="${esc(id)}" alt=""><button type="button" data-rm="${esc(id)}" aria-label="Remove photo">×</button></div>`).join("");
  hydrate($("#form-photos"));
}
$("#form-photos").addEventListener("click", (e) => {
  const id = e.target.closest("[data-rm]")?.dataset.rm;
  if (id) { formPhotos = formPhotos.filter((x) => x !== id); renderFormPhotos(); }
});
$("#add-photo").addEventListener("click", () => $("#photo-input").click());
$("#photo-input").addEventListener("change", async (e) => {
  for (const file of e.target.files) {
    try {
      const id = uid();
      await putPhoto(id, await shrink(file));
      formPhotos.push(id); newPhotos.push(id);
    } catch (err) { toast("Could not add photo: " + err.message); }
  }
  e.target.value = "";
  renderFormPhotos();
});
function updatePreview() {
  const d = formData();
  const probe = applyShipments([...items.filter((x) => x.id !== editingId), d], shipments).at(-1);
  const c = landedCost(probe, settings);
  const price = Number(d.priceGyd) || suggestedPrice(c.total, settings);
  form.elements.priceGyd.placeholder = c.total ? "auto: " + price : "auto";
  $("#preview").innerHTML = breakdownHtml(c, c.total ? price : 0);
  $("#form-tiers").innerHTML = tiersHtml(c.total);
}
form.addEventListener("input", updatePreview);
$("#form-tiers").addEventListener("click", (e) => {
  const tier = e.target.closest(".tier");
  if (!tier) return;
  form.elements.priceGyd.value = tier.querySelector("b").textContent.replace(/\D/g, "");
  updatePreview();
});
form.addEventListener("submit", (e) => {
  e.preventDefault();
  const data = { ...formData(), photos: formPhotos };
  let it = items.find((x) => x.id === editingId);
  if (it) {
    const removed = (it.photos || []).filter((id) => !formPhotos.includes(id));
    Object.assign(it, data);
    delUnused(removed);
  } else {
    it = { id: uid(), created: Date.now(), sales: [], ...data, ...(pendingBatch ? { batchOf: pendingBatch } : {}) };
    items.unshift(it);
  }
  pendingBatch = null;
  if (it.status === "listed" && !it.listedAt) it.listedAt = Date.now();
  newPhotos = [];
  save(); show("stock");
  const m = matchRequests(it, requests);
  toast(m.length ? `${m.length} customer${m.length > 1 ? "s" : ""} asked for this. See “Customers waiting”.` : "Part saved");
});
$("#cancel").addEventListener("click", () => { delPhotos(newPhotos); newPhotos = []; show("stock"); });

// ---------- Quick USD -> GYD converter ----------
const quick = $("#quick");
function updateQuick() {
  const d = Object.fromEntries(new FormData(quick));
  const c = landedCost(d, settings);
  $("#quick-breakdown").innerHTML = c.total ? breakdownHtml(c, 0) : `<span class="muted">Enter a USD price to see your landed cost and best sell price.</span><span></span>`;
  $("#quick-tiers").innerHTML = tiersHtml(c.total);
  const market = Number(d.marketGyd);
  const box = $("#quick-max");
  box.classList.toggle("hidden", !market);
  if (market) {
    const max = maxBuyUsd(market, d, settings);
    const paying = Number(d.unitUsd);
    const verdict = !max ? `<span class="neg">Freight and taxes alone eat that price. Skip it or find a lighter part.</span>`
      : paying ? (paying <= max ? `<span class="pos">✓ Worth it: you're ${usd(max - paying)} under the limit.</span>` : `<span class="neg">✗ Too dear: ${usd(paying - max)} over the limit. Negotiate or skip.</span>`) : "";
    box.innerHTML = `Pay at most <b>${usd(max)}</b> per unit on Alibaba to make ${settings.marginPct}% selling at ${gyd(market)}.<br>${verdict}`;
  }
}
quick.addEventListener("input", updateQuick);
$("#quick-add").addEventListener("click", () => {
  const { marketGyd, ...d } = Object.fromEntries(new FormData(quick));
  if (!Number(d.unitUsd)) return toast("Enter a USD price first");
  openForm(null, { ...d, priceGyd: marketGyd || "" }); show("edit");
  if (Number(marketGyd) > 0) toast("Tip: tap Log FB price on the part to keep tracking it");
  form.elements.name.focus();
});

// ---------- Sales tab ----------
function renderSales() {
  const v = view();
  const months = monthly(v, settings, expenses);
  const now = localDay().slice(0, 7);
  const cur = months.find((m) => m.month === now) || { units: 0, revenue: 0, profit: 0, net: 0 };
  const open = requests.filter((r) => !r.done).length;
  $("#month-stats").innerHTML = [
    ["Sales this month", gyd(cur.revenue)], ["Profit after expenses", gyd(cur.net), cur.net >= 0 ? "hl" : ""],
    ["Units this month", cur.units], ["Open requests", open],
  ].map(([k, val, c]) => `<div class="stat ${c || ""}"><b>${esc(val)}</b><span>${k}</span></div>`).join("");

  const label = (m) => new Date(m + "-15").toLocaleDateString("en-GB", { month: "short", year: "numeric" });
  $("#months").innerHTML = months.length
    ? `<table><tr><th>Month</th><th>Sales</th><th>Profit</th><th>Expenses</th><th>Net</th></tr>${months.slice(0, 12).map((m) =>
      `<tr><td>${label(m.month)}</td><td>${gyd(m.revenue)}</td><td class="${m.profit >= 0 ? "pos" : "neg"}">${gyd(m.profit)}</td><td class="${m.expenses ? "neg" : ""}">${m.expenses ? "−" + gyd(m.expenses) : "—"}</td><td class="${m.net >= 0 ? "pos" : "neg"}">${gyd(m.net)}</td></tr>`).join("")}</table>`
    : `<p class="muted" style="margin:0">No sales yet. Tap <b>Record sale</b> on a part.</p>`;

  const owed = owing(items);
  $("#owed").classList.toggle("hidden", !owed.length);
  $("#owed-list").innerHTML = owed.map((o) => {
    const names = o.lines.map((l) => l.item.name).join(", ");
    return `<div class="list-row" data-item="${esc(o.item.id)}" data-sale="${esc(o.sale.id)}"><div class="grow"><b>${esc(o.sale.buyer || "Buyer")} owes ${gyd(o.due)}</b>
      <span class="muted">${day(o.sale.date)} · ${esc(names)} · paid ${gyd(o.paid)} of ${gyd(o.total)}</span></div>
      ${o.sale.phone ? `<a class="btn ghost" href="${esc(whatsappLink(`Hi${o.sale.buyer ? " " + o.sale.buyer : ""}, a friendly reminder: ${gyd(o.due)} is still due for the ${names}. Thank you!`, o.sale.phone))}" target="_blank" rel="noopener">Remind</a>` : ""}
      <button class="primary" data-pay>Payment</button></div>`;
  }).join("");

  const ch = byChannel(v);
  $("#channels").classList.toggle("hidden", !ch.length);
  $("#channel-table").innerHTML = `<table><tr><th>Channel</th><th>Units</th><th>Sales</th><th>Fees</th></tr>${ch.map((r) =>
    `<tr><td>${esc(r.channel)}</td><td>${r.units}</td><td>${gyd(r.revenue)}</td><td class="${r.fees ? "neg" : ""}">${r.fees ? "−" + gyd(r.fees) : "—"}</td></tr>`).join("")}</table>`;

  const fast = fastMovers(v, 5);
  $("#fast").classList.toggle("hidden", !fast.length);
  $("#fast-list").innerHTML = fast.map((r) => `<div class="list-row"><div class="grow"><b>${esc(r.item.name)}</b></div><span class="pill">${r.days} days</span></div>`).join("");

  const log = items.flatMap((it) => salesOf(it).map((s) => ({ it, s }))).sort((a, b) => b.s.date - a.s.date).slice(0, 50);
  $("#sales-log").innerHTML = log.length ? log.map(({ it, s }) => `<div class="list-row" data-item="${esc(it.id)}" data-sale="${esc(s.id)}">
    <div class="grow"><b>${esc(it.name)}</b><span class="muted">${day(s.date)} · ${s.qty} × ${gyd(s.priceGyd)}${s.buyer ? " · " + esc(s.buyer) : ""}${s.channel ? " · " + esc(s.channel) : ""}${s.intl ? " · ✈ " + esc(s.intl.country || "abroad") : ""}${s.orderId ? " · order" : ""}</span>
      ${s.returned ? `<span class="tag warn">${s.returned.qty} returned · −${gyd(s.returned.refundGyd)}${s.returned.restock ? " · restocked" : ""}</span>` : ""}</div>
    ${s.phone ? `<a class="btn ghost" href="${esc(whatsappLink(`Hi${s.buyer ? " " + s.buyer : ""}, about the ${it.name} you bought:`, s.phone))}" target="_blank" rel="noopener">WhatsApp</a>` : ""}
    <button data-sact="deliver" class="${s.delivered ? "ghost" : "gold"}">${s.delivered ? "Delivered ✓" : "Mark delivered"}</button>
    <button data-sact="receipt" class="ghost">Receipt</button>
    ${s.id === "legacy" ? "" : `<button data-sact="return" class="ghost">${s.returned ? "Edit return" : "Return"}</button>`}
    <button data-sact="del" class="ghost danger" aria-label="Delete sale">×</button></div>`).join("")
    : `<p class="muted" style="margin:0">Sales you record show here.</p>`;

  $("#exp-list").innerHTML = [...expenses].sort((x, y) => y.date - x.date).slice(0, 50).map((e) => `<div class="list-row" data-exp="${esc(e.id)}">
    <div class="grow"><b>${esc(e.category)} · ${gyd(e.amountGyd)}</b><span class="muted">${day(e.date)}${e.note ? " · " + esc(e.note) : ""}</span></div>
    <button data-eact="del" class="ghost danger" aria-label="Delete expense">×</button></div>`).join("") || `<p class="muted" style="margin:0">Costs that aren't one part: ads, data, gas, bags. They come off your profit.</p>`;

  const bs = buyers(items);
  $("#buyers").classList.toggle("hidden", !bs.length);
  $("#buyer-list").innerHTML = bs.slice(0, 30).map((b) => `<div class="list-row"><div class="grow"><b>${esc(b.name || b.phone)}</b>
    <span class="muted">${b.orders} order${b.orders === 1 ? "" : "s"} · ${b.units} part${b.units === 1 ? "" : "s"} · ${gyd(b.spent)} · last ${day(b.last)}</span></div>
    ${b.orders > 1 ? `<span class="pill sold">repeat</span>` : ""}
    ${b.phone ? `<a class="btn ghost" href="${esc(whatsappLink(`Hi${b.name ? " " + b.name : ""}, thanks for buying from ${settings.business || "us"}! New parts just came in.`, b.phone))}" target="_blank" rel="noopener">WhatsApp</a>` : ""}</div>`).join("");

  $("#req-list").innerHTML = [...requests].sort((a, b) => a.done - b.done || b.date - a.date).map((r) => `<div class="list-row ${r.done ? "done" : ""}" data-req="${esc(r.id)}">
    <div class="grow"><b>${esc(r.want)}${r.vehicle ? " · " + esc(r.vehicle) : ""}</b><span class="muted">${day(r.date)}${r.name ? " · " + esc(r.name) : ""}${r.phone ? " · " + esc(r.phone) : ""}</span></div>
    ${r.phone ? `<a class="btn ghost" href="${esc(whatsappLink(`Hi${r.name ? " " + r.name : ""}, I have the ${r.want}${r.vehicle ? " for your " + r.vehicle : ""}. Still need it?`, r.phone))}" target="_blank" rel="noopener">WhatsApp</a>` : ""}
    ${r.done ? "" : `<button data-ract="part" class="ghost">Add part</button>`}
    <button data-ract="done" class="${r.done ? "ghost" : "primary"}">${r.done ? "Reopen" : "Done"}</button>
    <button data-ract="del" class="ghost danger" aria-label="Delete request">×</button></div>`).join("");
}
$("#sales-log").addEventListener("click", (e) => {
  const btn = e.target.closest("button[data-sact]");
  if (!btn) return;
  const row = btn.closest("[data-sale]");
  const it = items.find((x) => x.id === row.dataset.item);
  const s = it?.sales.find((x) => x.id === row.dataset.sale);
  if (!s) return;
  if (btn.dataset.sact === "receipt") return openReceipt(s);
  if (btn.dataset.sact === "return") return openReturn(it, s);
  if (btn.dataset.sact === "deliver") {
    s.delivered = !s.delivered;
    if (s.intl) { s.intl.stage = s.delivered ? "delivered" : "in transit"; (s.intl.stageAt ||= {})[s.intl.stage] = Date.now(); }
  }
  else if (confirm("Delete this sale?")) {
    it.sales = it.sales.filter((x) => x !== s);
    if (it.status === "sold" && leftOf(it) > 0) it.status = "listed";
  } else return;
  save(); renderSales();
});
$("#req-form").addEventListener("submit", (e) => {
  e.preventDefault();
  requests.unshift({ id: uid(), date: Date.now(), done: false, ...Object.fromEntries(new FormData(e.target)) });
  e.target.reset(); save(); renderSales(); toast("Request saved");
});
$("#req-list").addEventListener("click", (e) => {
  const btn = e.target.closest("button[data-ract]");
  if (!btn) return;
  const r = requests.find((x) => x.id === btn.closest("[data-req]").dataset.req);
  if (!r) return;
  const act = btn.dataset.ract;
  if (act === "done") r.done = !r.done;
  else if (act === "del") { if (!confirm("Delete this request?")) return; requests = requests.filter((x) => x !== r); }
  else if (act === "part") { openForm(null, { name: r.want, notes: r.vehicle ? `Fits ${r.vehicle}.` : "" }); return show("edit"); }
  save(); renderSales();
});

// ---------- Ship tab: incoming from suppliers, outgoing to buyers abroad ----------
const shipForm = $("#ship-form");
let editingShip = null, shipDir = "in";
const trackHtml = (stages, cur) => `<div class="track">${stages.map((_, i) => `<i class="${i <= stages.indexOf(cur) ? "on" : ""}"></i>`).join("")}</div>
  <div class="track-labels"><span>${esc(stages[0])}</span><span style="color:var(--ink);font-weight:700">${cur === stages[0] || cur === stages.at(-1) ? "" : esc(cur)}</span><span>${esc(stages.at(-1))}</span></div>`;
document.querySelectorAll(".seg button").forEach((b) => b.addEventListener("click", () => { shipDir = b.dataset.dir; renderShip(); }));

function renderShip() {
  document.querySelectorAll(".seg button").forEach((b) => b.setAttribute("aria-pressed", b.dataset.dir === shipDir));
  $("#ship-in").classList.toggle("hidden", shipDir !== "in");
  $("#ship-out").classList.toggle("hidden", shipDir !== "out");
  if (shipDir === "in") renderIncoming(); else renderOutgoing();
}

function renderIncoming() {
  const open = shipments.filter((s) => inStage(s) !== "arrived");
  $("#in-stats").innerHTML = [
    ["On the way", open.length], ["Late", open.filter((s) => isLate(s)).length],
    ["At customs", open.filter((s) => inStage(s) === "customs").length], ["Arrived", shipments.length - open.length, "hl"],
  ].map(([k, val, c]) => `<div class="stat ${c || ""}"><b>${val}</b><span>${k}</span></div>`).join("");
  const order = [...shipments].sort((a, b) => (inStage(a) === "arrived") - (inStage(b) === "arrived") || (b.date || 0) - (a.date || 0));
  $("#in-list").innerHTML = order.map((s) => {
    const sum = shipmentSummary(s, items), st = inStage(s), done = st === "arrived";
    const meta = [s.supplier && esc(s.supplier), s.orderNo && "order #" + esc(s.orderNo), s.forwarder && "via " + esc(s.forwarder),
      sum.parts ? `${sum.parts} part${sum.parts > 1 ? "s" : ""} · ${sum.weight} lb` : "no parts linked yet", Number(s.freightUsd) > 0 ? usd(s.freightUsd) + (sum.perLb ? ` (${usd(sum.perLb)}/lb)` : "") : "no freight bill yet",
      Number(s.otherGyd) ? "fees " + gyd(s.otherGyd) : "", !done && s.eta ? "due " + day(new Date(s.eta + "T12:00")) : "", done && s.arrived ? "arrived " + day(s.arrived) : ""].filter(Boolean).join(" · ");
    return `<div class="card${done ? " done" : ""}" data-ship="${esc(s.id)}">
      <div class="row"><h3 style="margin:0;font-size:15px;flex:1">${esc(s.name)}</h3>${isLate(s) ? `<span class="pill late">late</span>` : ""}<span class="pill ${done ? "sold" : "listed"}">${esc(st)}</span></div>
      <div class="muted">${meta}</div>
      ${trackHtml(IN_STAGES, st)}
      <div class="row" style="margin-top:10px">
        ${done ? "" : `<button data-shact="next" class="primary">Mark ${esc(nextStage(IN_STAGES, st))}</button>`}
        ${s.tracking ? `<a class="btn ghost" href="${esc(trackingUrl(s.tracking))}" target="_blank" rel="noopener noreferrer">Track ↗</a>` : ""}
        <button data-shact="edit" class="ghost">Edit</button><button data-shact="del" class="ghost danger">Delete</button>
      </div></div>`;
  }).join("") || `<div class="card empty"><b>No incoming shipments</b><span class="muted">Add your next China order below to track it to Georgetown.</span></div>`;
}
function arrive(s) {
  s.arrived = Date.now();
  let n = 0;
  for (const it of items) if (it.shipmentId === s.id && (it.status === "sourcing" || it.status === "ordered")) { it.status = "in stock"; n++; }
  return n;
}
shipForm.addEventListener("submit", (e) => {
  e.preventDefault();
  const d = Object.fromEntries(new FormData(shipForm));
  const s = shipments.find((x) => x.id === editingShip);
  if (s) Object.assign(s, d); else shipments.unshift({ id: uid(), date: Date.now(), stage: "ordered", stageAt: { ordered: Date.now() }, ...d });
  resetShipForm(); save(); renderShip(); toast("Shipment saved");
});
function resetShipForm() {
  editingShip = null; shipForm.reset();
  $("#ship-save").textContent = "Add shipment"; $("#ship-cancel").classList.add("hidden");
  $("#ship-summary").firstChild.textContent = "New incoming shipment ";
}
$("#ship-cancel").addEventListener("click", resetShipForm);
$("#in-list").addEventListener("click", (e) => {
  const btn = e.target.closest("button[data-shact]");
  if (!btn) return;
  const s = shipments.find((x) => x.id === btn.closest("[data-ship]").dataset.ship);
  if (!s) return;
  const act = btn.dataset.shact;
  if (act === "next") {
    const st = nextStage(IN_STAGES, inStage(s));
    s.stage = st;
    (s.stageAt ||= {})[st] = Date.now();
    if (st === "arrived") { const n = arrive(s); toast(`Arrived: ${n} part${n === 1 ? "" : "s"} moved to in stock`); } else toast(`${s.name}: ${st}`);
    save(); renderShip();
  } else if (act === "edit") {
    editingShip = s.id;
    for (const k of ["name", "supplier", "orderNo", "forwarder", "freightUsd", "otherGyd", "tracking", "eta"]) shipForm.elements[k].value = s[k] ?? "";
    $("#ship-save").textContent = "Save shipment"; $("#ship-cancel").classList.remove("hidden");
    $("#ship-summary").firstChild.textContent = "Edit shipment ";
    $("#ship-card").open = true;
    $("#ship-card").scrollIntoView({ behavior: "smooth" });
  } else if (confirm(`Delete shipment “${s.name}”? Its parts go back to per-lb estimates.`)) {
    shipments = shipments.filter((x) => x !== s);
    for (const it of items) if (it.shipmentId === s.id) it.shipmentId = "";
    save(); renderShip();
  }
});

function renderOutgoing() {
  const sum = intlSummary(items);
  $("#out-stats").innerHTML = [
    ["Open orders", sum.open], ["Not paid yet", sum.unpaid],
    ["Shipping profit", gyd(sum.shipProfit), sum.shipProfit >= 0 ? "hl" : ""], ["Countries", sum.countries],
  ].map(([k, val, c]) => `<div class="stat ${c || ""}"><b>${esc(val)}</b><span>${k}</span></div>`).join("");
  const sel = $("#out-part"), cur = sel.value;
  sel.innerHTML = items.filter((it) => leftOf(it) > 0).map((it) => `<option value="${esc(it.id)}">${esc(it.name)} (${leftOf(it)} left)</option>`).join("") || `<option value="">No parts in stock</option>`;
  if ([...sel.options].some((o) => o.value === cur)) sel.value = cur;
  $("#out-list").innerHTML = intlOrders(items).map(({ item, sale, lines }) => {
    const x = sale.intl, st = OUT_STAGES.includes(x.stage) ? x.stage : "packed", done = st === "delivered";
    const total = lines.reduce((t, l) => t + saleRevenue(l.sale), 0) + Number(x.chargedGyd || 0), net = shipNet(sale);
    const names = lines.map((l) => l.item.name).join(", ");
    const msg = `Hi${sale.buyer ? " " + sale.buyer : ""}, your ${names} ${lines.length > 1 ? "are" : "is"} ${st}${x.tracking ? `. Tracking: ${x.tracking} (${trackingUrl(x.tracking)})` : ""}.`;
    return `<div class="card${done ? " done" : ""}" data-item="${esc(item.id)}" data-sale="${esc(sale.id)}">
      <div class="row"><h3 style="margin:0;font-size:15px;flex:1">✈ ${esc(x.country || "Abroad")} · ${esc(names)}</h3>
        ${x.buyerPaid ? `<span class="pill sold">paid</span>` : `<span class="pill late">unpaid</span>`}<span class="pill ${done ? "sold" : "listed"}">${esc(st)}</span></div>
      <div class="muted">${day(sale.date)}${sale.buyer ? " · " + esc(sale.buyer) : ""} · ${lines.map((l) => `${l.sale.qty} × ${gyd(l.sale.priceGyd)}`).join(" + ")} · ${esc(x.courier || "")}${x.tracking ? " #" + esc(x.tracking) : ""}</div>
      <div class="money"><div>Buyer pays<b>${gyd(total)}</b></div><div>≈ USD<b>${usdOf(total)}</b></div>
        <div>Shipping +/-<b class="${net >= 0 ? "pos" : "neg"}">${net >= 0 ? "+" : ""}${gyd(net)}</b></div></div>
      ${trackHtml(OUT_STAGES, st)}
      <div class="row" style="margin-top:10px">
        ${done ? "" : `<button data-oact="next" class="primary">Mark ${esc(nextStage(OUT_STAGES, st))}</button>`}
        ${x.buyerPaid ? "" : `<button data-oact="paid" class="gold">Buyer paid</button>`}
        ${x.tracking ? `<a class="btn ghost" href="${esc(trackingUrl(x.tracking))}" target="_blank" rel="noopener noreferrer">Track ↗</a>` : `<button data-oact="tracking" class="ghost">Add tracking</button>`}
        ${sale.phone ? `<a class="btn ghost" href="${esc(whatsappLink(msg, sale.phone))}" target="_blank" rel="noopener">Update buyer</a>` : ""}
      </div></div>`;
  }).join("") || `<div class="card empty"><b>No overseas orders yet</b><span class="muted">Pick a part above, or tick “Ship to a buyer abroad” when recording a sale.</span></div>`;
}
$("#out-start").addEventListener("click", () => {
  const it = items.find((x) => x.id === $("#out-part").value);
  if (it) openSale(it, true); else toast("Add a part with stock first");
});
$("#out-list").addEventListener("click", (e) => {
  const btn = e.target.closest("button[data-oact]");
  if (!btn) return;
  const card = btn.closest("[data-sale]");
  const sale = items.find((x) => x.id === card.dataset.item)?.sales.find((x) => x.id === card.dataset.sale);
  if (!sale?.intl) return;
  const x = sale.intl, act = btn.dataset.oact;
  if (act === "next") {
    x.stage = nextStage(OUT_STAGES, OUT_STAGES.includes(x.stage) ? x.stage : "packed");
    (x.stageAt ||= {})[x.stage] = Date.now();
    sale.delivered = x.stage === "delivered";
  } else if (act === "paid") x.buyerPaid = true;
  else if (act === "tracking") {
    const t = prompt("Tracking number");
    if (!t?.trim()) return;
    x.tracking = t.trim();
    if (x.stage === "packed") { x.stage = "shipped"; (x.stageAt ||= {}).shipped = Date.now(); }
  }
  save(); renderOutgoing();
});

$("#owed-list").addEventListener("click", (e) => {
  const row = e.target.closest("button[data-pay]")?.closest("[data-sale]");
  const s = items.find((x) => x.id === row?.dataset.item)?.sales.find((x) => x.id === row.dataset.sale);
  if (!s) return;
  const v = prompt("Amount received (GYD)");
  if (v === null) return;
  if (!(Number(v) > 0)) return toast("Enter an amount in GYD");
  s.paidGyd = Number(s.paidGyd || 0) + Number(v);
  save(); renderSales();
  const left = owing(items).find((o) => o.sale === s);
  toast(left ? `${gyd(left.due)} still due` : "Paid in full");
});

// ---------- Returns ----------
const retDlg = $("#ret-dlg"), retForm = $("#ret-form");
let retSale = null;
function openReturn(it, s) {
  retSale = [it, s];
  retForm.reset();
  $("#ret-title").textContent = "Return: " + it.name;
  retForm.elements.qty.max = s.qty;
  retForm.elements.qty.value = s.returned?.qty || s.qty;
  retForm.elements.refundGyd.value = s.returned?.refundGyd ?? s.priceGyd * s.qty;
  retForm.elements.restock.checked = s.returned ? !!s.returned.restock : true;
  retDlg.returnValue = "";
  retDlg.showModal();
}
retDlg.addEventListener("close", () => {
  if (retDlg.returnValue !== "save" || !retSale) return;
  const [it, s] = retSale, d = Object.fromEntries(new FormData(retForm));
  const qty = Math.min(s.qty, Math.max(1, Math.floor(Number(d.qty)) || 1));
  s.returned = { qty, refundGyd: Math.max(0, Number(d.refundGyd) || 0), restock: !!d.restock, date: Date.now() };
  if (it.status === "sold" && leftOf(it) > 0) it.status = "listed";
  save(); renderSales(); toast("Return saved");
});

// ---------- Receipts ----------
const rcptDlg = $("#rcpt-dlg");
function openReceipt(s) {
  const text = receiptText(orderLines(items, s), settings);
  $("#rcpt-text").textContent = text;
  $("#rcpt-wa").href = whatsappLink(text, s.phone);
  rcptDlg.showModal();
}
$("#rcpt-copy").addEventListener("click", async () => {
  try { await navigator.clipboard.writeText($("#rcpt-text").textContent); toast("Receipt copied"); }
  catch { toast("Copy blocked: select the text instead"); }
});
$("#rcpt-print").addEventListener("click", () => print());

// ---------- Expenses ----------
const expForm = $("#exp-form");
$("#exp-cat").innerHTML = EXPENSE_CATS.map((c) => `<option>${esc(c)}</option>`).join("");
expForm.elements.date.value = localDay();
expForm.addEventListener("submit", (e) => {
  e.preventDefault();
  const d = Object.fromEntries(new FormData(expForm));
  expenses.push({ id: uid(), date: new Date(d.date + "T12:00").getTime() || Date.now(), category: d.category, amountGyd: Math.max(0, Number(d.amountGyd) || 0), note: d.note.trim() });
  save();
  expForm.reset(); expForm.elements.date.value = localDay();
  renderSales(); toast("Expense added");
});
$("#exp-list").addEventListener("click", (e) => {
  const row = e.target.closest("button[data-eact]")?.closest("[data-exp]");
  if (!row || !confirm("Delete this expense?")) return;
  expenses = expenses.filter((x) => x.id !== row.dataset.exp);
  save(); renderSales();
});

// ---------- Downloads ----------
function download(name, text, type) {
  const a = Object.assign(document.createElement("a"), { href: URL.createObjectURL(new Blob([text], { type })), download: name });
  a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
// BOM so Excel opens the GYD/× characters correctly.
$("#csv-sales").addEventListener("click", () => download(`partsflip-sales-${localDay()}.csv`, "\ufeff" + salesCsv(view(), settings), "text/csv"));
$("#csv-exp").addEventListener("click", () => download(`partsflip-expenses-${localDay()}.csv`, "\ufeff" + expensesCsv(expenses), "text/csv"));

// ---------- More: sources, ideas, settings, backup ----------
function renderMore() {
  renderIdeas();
  renderSources();
}
function renderSources() {
  $("#sources").innerHTML = SOURCES.map((x) => `<div class="src"><b><a href="${esc(x.url)}" target="_blank" rel="noopener noreferrer">${esc(x.name)} ↗</a></b>
    <span class="tag" style="margin-left:6px">${esc(x.best)}</span><div class="muted">${esc(x.tip)}</div></div>`).join("");
}
let market = "gy";
const INTRO = {
  gy: "Parts that wear fast on Guyana roads and heat, for cars common there (Axio, Premio, Fielder, Fit, Noah, Hilux). Sell on FB Marketplace and WhatsApp.",
  global: "Parts that sell well online worldwide (eBay, Amazon, your own site): light, high-margin, universal fit or for the most common cars (Corolla, Civic, Camry, F-150). Light parts win because you pay shipping twice: China to Guyana, then to the buyer.",
};
const ideaList = () => rankIdeas(market === "gy" ? IDEAS : GLOBAL_IDEAS, settings);
document.querySelectorAll("[data-market]").forEach((b) => b.addEventListener("click", (e) => { e.preventDefault(); market = b.dataset.market; renderIdeas(); }));
function renderIdeas() {
  document.querySelectorAll("[data-market]").forEach((b) => b.setAttribute("aria-pressed", b.dataset.market === market));
  $("#ideas-intro").innerHTML = esc(INTRO[market]) + " Ranked by demand, then by how little of the cost goes to freight. <b>Prices and demand are rough estimates from general market knowledge, not live data.</b> Check real quotes and listings before you buy.";
  $("#ideas").innerHTML = ideaList().map((r, i) => `<div class="idea">
    <div class="rank">${i + 1}</div>
    <div>
      <h4>${esc(r.name)} <span class="dots" title="Demand">${"●".repeat(r.demand)}${"○".repeat(3 - r.demand)}</span></h4>
      <div class="muted">${esc(r.fits)} · ${usd(r.usdLow)}–${usd(r.usdHigh)} · ${r.weightLb} lb</div>
      ${r.tip ? `<div class="muted" style="color:var(--ink)">${esc(r.tip)}</div>` : ""}
      <div class="links">${searchLinks(r.name.replace(/\(.*?\)/g, "").trim() + (market === "gy" ? " " + r.fits.split(",")[0] : "")).map((l) => `<a href="${esc(l.url)}" target="_blank" rel="noopener noreferrer">${esc(l.name)} ↗</a>`).join("")}</div>
      <div class="row" style="margin-top:4px;gap:6px">
        <span class="tag">cost ${gyd(r.cost)}</span><span class="tag">sell ${gyd(r.price)}</span>
        <span class="tag ${r.freightShare > 40 ? "warn" : ""}">freight ${r.freightShare}% of cost</span>
      </div>
    </div>
    <button data-idea="${i}" class="primary" aria-label="Add ${esc(r.name)}">+ Add</button>
  </div>`).join("");
}
$("#ideas").addEventListener("click", (e) => {
  const btn = e.target.closest("button[data-idea]");
  if (!btn) return;
  const r = ideaList()[Number(btn.dataset.idea)];
  openForm(null, { name: r.name, unitUsd: r.unitUsd, weightLb: r.weightLb, qty: 10, notes: `Fits ${r.fits}.`, status: "sourcing" });
  show("edit");
});

const sform = $("#settings");
// Each setting gets its default's type, so a backup file can't put markup where a number goes.
function cleanSettings(d) {
  const out = {};
  for (const [k, def] of Object.entries(DEFAULT_SETTINGS)) {
    const t = typeof def;
    out[k] = t === "number" ? Number(d[k]) || 0 : t === "boolean" ? !!d[k] && d[k] !== "false" : String(d[k] ?? "");
  }
  return out;
}
const fillSettings = () => {
  for (const [k, v] of Object.entries(settings)) {
    const el = sform.elements[k];
    if (el) el.type === "checkbox" ? (el.checked = !!v) : (el.value = v);
  }
  const meta = load("pf.rateMeta", null);
  $("#rate-info").textContent = settings.autoRate
    ? (meta ? `Official rate ${meta.official} on ${day(meta.at)}${settings.rateAddPct ? ` + ${settings.rateAddPct}%` : ""} (open.er-api.com).` : "Rate updates the next time you're online.")
    : "Rate is set by hand.";
  setDutyPlaceholders();
};
fillSettings();
sform.addEventListener("submit", async (e) => {
  e.preventDefault();
  settings = cleanSettings(Object.fromEntries(new FormData(sform)));
  save(); renderIdeas();
  if (settings.autoRate) await updateRate(true);
  fillSettings(); toast("Rates saved");
});

const blobToDataUrl = (b) => new Promise((res) => { const r = new FileReader(); r.onload = () => res(r.result); r.readAsDataURL(b); });
async function backup() {
  const photos = {};
  for (const id of new Set(items.flatMap((it) => it.photos || []))) { const b = await getPhoto(id); if (b) photos[id] = await blobToDataUrl(b); }
  const name = `partsflip-${localDay()}.json`, text = JSON.stringify({ version: 3, settings, items, shipments, requests, expenses, photos });
  const file = new File([text], name, { type: "application/json" });
  // The share sheet can save straight to Google Drive, Files or WhatsApp.
  if (navigator.canShare?.({ files: [file] })) {
    try { await navigator.share({ files: [file], title: "PartsFlip backup" }); }
    catch (err) { if (err.name === "AbortError") return; download(name, text, "application/json"); }
  } else download(name, text, "application/json");
  localStorage.setItem("pf.lastBackup", String(Date.now()));
  toast("Backup saved");
  render();
}
$("#export").addEventListener("click", backup);
$("#import-btn").addEventListener("click", () => $("#import").click());
$("#import").addEventListener("change", async (e) => {
  const file = e.target.files[0];
  e.target.value = "";
  if (!file) return;
  try {
    const data = JSON.parse(await file.text());
    if (!Array.isArray(data.items)) throw new Error("no items list");
    if (!confirm(`Replace your ${items.length} parts with ${data.items.length} from the backup?`)) return;
    const arr = (x) => (Array.isArray(x) ? x.filter((o) => o && typeof o === "object") : []);
    const n = (v) => Number(v) || 0;
    // Numbers in sales get shown as-is, so force them to numbers.
    const cleanSale = (x) => ({ ...x, id: String(x.id || uid()), qty: n(x.qty), priceGyd: n(x.priceGyd), feeGyd: n(x.feeGyd), date: n(x.date),
      ...(x.returned && typeof x.returned === "object" ? { returned: { qty: n(x.returned.qty), refundGyd: n(x.returned.refundGyd), restock: !!x.returned.restock, date: n(x.returned.date) } } : { returned: undefined }) });
    const next = {
      items: arr(data.items).map((x) => ({ ...x, id: String(x.id || uid()), sales: arr(salesOf(x)).map(cleanSale), photos: Array.isArray(x.photos) ? x.photos.filter((p) => typeof p === "string") : [] })),
      shipments: arr(data.shipments), requests: arr(data.requests), expenses: arr(data.expenses).map((e) => ({ ...e, amountGyd: n(e.amountGyd), date: n(e.date) })),
      settings: cleanSettings({ ...DEFAULT_SETTINGS, ...(data.settings && typeof data.settings === "object" ? data.settings : {}) }),
    };
    // Photos first: if one fails, nothing else has changed.
    for (const [id, url] of Object.entries(data.photos || {})) {
      if (typeof url === "string" && url.startsWith("data:image/")) await putPhoto(id, await (await fetch(url)).blob());
    }
    ({ items, shipments, requests, expenses, settings } = next);
    urls.clear();
    fillSettings(); save(); show("stock"); toast("Backup restored");
  } catch (err) { alert("Could not read backup: " + err.message); }
});

// Daily USD -> GYD from open.er-api.com (free, no key). Offline or bad data: keep the last rate.
async function updateRate(force = false) {
  if (!settings.autoRate) return;
  const meta = load("pf.rateMeta", null);
  if (!force && meta && Date.now() - meta.at < 864e5) return;
  try {
    const res = await fetch("https://open.er-api.com/v6/latest/USD");
    const official = parseRate(await res.json());
    if (!official) return;
    settings.rate = Math.round(official * (1 + Number(settings.rateAddPct || 0) / 100) * 100) / 100;
    localStorage.setItem("pf.rateMeta", JSON.stringify({ official, at: Date.now() }));
    save(); fillSettings();
    if (!$("#tab-stock").classList.contains("hidden")) render();
  } catch { /* offline: keep the saved rate */ }
}

setDutyPlaceholders();
render();
updateRate();
if ("serviceWorker" in navigator && (location.protocol === "https:" || location.hostname === "localhost")) navigator.serviceWorker.register("sw.js").catch(() => {});
