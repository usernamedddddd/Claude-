import {
  DEFAULT_SETTINGS, STATUSES, IDEAS, landedCost, suggestedPrice, profit, listingText, fitment, totals, gyd,
  priceTiers, maxBuyUsd, rankIdeas, topSellers, roi,
} from "./logic.js";

const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const load = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } };
const usd = (n) => "US$" + Number(n || 0).toFixed(2);

let settings = { ...DEFAULT_SETTINGS, ...load("pf.settings", {}) };
let items = load("pf.items", []);
let editingId = null;
const save = () => { localStorage.setItem("pf.items", JSON.stringify(items)); localStorage.setItem("pf.settings", JSON.stringify(settings)); };

function toast(msg) {
  const t = Object.assign(document.createElement("div"), { className: "toast", textContent: msg });
  document.body.append(t);
  setTimeout(() => t.remove(), 1800);
}

for (const st of STATUSES) {
  $("#form [name=status]").add(new Option(st, st));
  $("#filter").add(new Option(st, st));
}

const TABS = ["stock", "quick", "edit", "ideas", "settings"];
function show(tab) {
  for (const b of document.querySelectorAll("nav.tabs button")) b.setAttribute("aria-pressed", b.dataset.tab === tab);
  for (const t of TABS) $("#tab-" + t).classList.toggle("hidden", t !== tab);
  if (tab === "stock") render();
  if (tab === "ideas") renderIdeas();
  if (tab === "quick") updateQuick();
  scrollTo({ top: 0 });
}
document.querySelectorAll("nav.tabs button").forEach((b) => b.addEventListener("click", () => { if (b.dataset.tab === "edit") openForm(null); show(b.dataset.tab); }));

// Shared pieces
function breakdownHtml(c, price) {
  return [
    ["Goods + supplier shipping", c.goods], ["Freight to Guyana", c.freight], [`Duty ${settings.dutyPct}%`, c.duty],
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

// Parts list
function render() {
  const t = totals(items, settings);
  $("#stats").innerHTML = [
    ["Invested", gyd(t.invested)], ["Stock at cost", gyd(t.stockValue)],
    ["Sales", gyd(t.revenue)], ["Profit made", gyd(t.realized), "hl"],
  ].map(([k, v, c]) => `<div class="stat ${c || ""}"><b>${esc(v)}</b><span>${k}</span></div>`).join("");

  const top = topSellers(items, settings, 3);
  $("#top").classList.toggle("hidden", !top.length);
  const best = Math.max(1, ...top.map((r) => r.made));
  $("#top-list").innerHTML = top.map((r) => `<div style="margin-bottom:10px">
    <div class="row"><b style="flex:1;font-size:14px">${esc(r.item.name)}</b><span class="muted">${r.sold} sold · ROI ${r.roi}%</span><b class="${r.made >= 0 ? "pos" : "neg"}">${gyd(r.made)}</b></div>
    <div class="bar"><i style="width:${Math.max(4, r.made / best * 100)}%"></i></div></div>`).join("");

  const q = $("#search").value.trim().toLowerCase();
  const f = $("#filter").value;
  const shown = items.filter((it) => (!f || it.status === f) && (!q || [it.name, it.make, it.model, it.partNo].join(" ").toLowerCase().includes(q)));
  $("#list").innerHTML = shown.length ? shown.map((it) => {
    const p = profit(it, settings);
    const qty = Number(it.qty) || 1;
    const left = Math.max(0, qty - (Number(it.soldQty) || 0));
    return `<div class="card item" data-id="${esc(it.id)}" data-status="${esc(it.status)}">
      <div class="row"><h3>${esc(it.name)}</h3><span class="pill ${esc(it.status)}">${esc(it.status)}</span></div>
      <div class="muted">${esc(fitment(it) || "No fitment set")}${it.partNo ? " · #" + esc(it.partNo) : ""}</div>
      <div class="money">
        <div>Cost<b>${gyd(p.cost)}</b></div>
        <div>Sell<b>${gyd(p.price)}</b></div>
        <div>Profit<b class="${p.each >= 0 ? "pos" : "neg"}">${p.each >= 0 ? "+" : ""}${gyd(p.each)}</b></div>
        <div>ROI<b class="${p.each >= 0 ? "pos" : "neg"}">${roi(p.cost, p.price)}%</b></div>
        <div>Left<b>${left} / ${qty}</b></div>
      </div>
      <div class="row">
        <button data-act="copy" class="primary">Copy FB listing</button>
        ${left ? `<button data-act="sell" class="gold">Sold 1</button>` : ""}
        <button data-act="edit">Edit</button>
        ${/^https?:\/\//i.test(it.url || "") ? `<a class="btn ghost" href="${esc(it.url)}" target="_blank" rel="noopener noreferrer">Alibaba ↗</a>` : ""}
        <button data-act="del" class="ghost danger" >Delete</button>
      </div>
      <pre class="hidden"></pre>
    </div>`;
  }).join("") : items.length
    ? `<div class="card empty muted">No parts match.</div>`
    : `<div class="card empty"><b>No parts yet</b><span class="muted">Price a part in <b>Price</b>, pick one from <b>Buy ideas</b>, or tap <b>+</b>.</span></div>`;
}
$("#search").addEventListener("input", render);
$("#filter").addEventListener("change", render);

$("#list").addEventListener("click", async (e) => {
  const btn = e.target.closest("button[data-act]");
  if (!btn) return;
  const card = btn.closest(".item");
  const it = items.find((x) => x.id === card.dataset.id);
  if (!it) return;
  const act = btn.dataset.act;
  if (act === "copy") {
    const text = listingText(it, settings);
    const pre = card.querySelector("pre");
    pre.textContent = text;
    pre.classList.remove("hidden");
    try { await navigator.clipboard.writeText(text); toast("Listing copied. Paste it into FB Marketplace."); } catch { toast("Copy blocked. Select the text below."); }
  } else if (act === "sell") {
    const price = prompt("Sold for how much (GYD)?", it.soldGyd || profit(it, settings).price);
    if (price === null || !(Number(price) >= 0) || price.trim() === "") return;
    // shortcut: one sold price per part (latest sale wins); track per-sale history if prices vary a lot.
    it.soldGyd = Number(price);
    it.soldQty = Math.min(Number(it.qty) || 1, (Number(it.soldQty) || 0) + 1);
    if (it.status === "sourcing" || it.status === "ordered") it.status = "listed";
    if (it.soldQty >= (Number(it.qty) || 1)) it.status = "sold";
    save(); render(); toast("Sale recorded");
  } else if (act === "edit") {
    openForm(it); show("edit");
  } else if (act === "del" && confirm(`Delete “${it.name}”?`)) {
    items = items.filter((x) => x !== it); save(); render();
  }
});

// Add / edit form
const form = $("#form");
const formData = () => Object.fromEntries(new FormData(form));
function openForm(it, prefill = {}) {
  editingId = it?.id ?? null;
  form.reset();
  $("#form-title").textContent = it ? "Edit part" : "Add part";
  for (const [k, v] of Object.entries(it || prefill)) if (form.elements[k]) form.elements[k].value = v ?? "";
  updatePreview();
}
function updatePreview() {
  const it = formData();
  const c = landedCost(it, settings);
  const price = Number(it.priceGyd) || suggestedPrice(c.total, settings);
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
  const data = formData();
  if (editingId) Object.assign(items.find((x) => x.id === editingId), data);
  else items.unshift({ id: crypto.randomUUID(), created: Date.now(), ...data });
  save(); show("stock"); toast("Part saved");
});
$("#cancel").addEventListener("click", () => show("stock"));

// Quick USD -> GYD converter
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
  form.elements.name.focus();
});

// Buy ideas
function renderIdeas() {
  $("#ideas").innerHTML = rankIdeas(IDEAS, settings).map((r, i) => `<div class="idea">
    <div class="rank">${i + 1}</div>
    <div>
      <h4>${esc(r.name)} <span class="dots" title="Demand">${"●".repeat(r.demand)}${"○".repeat(3 - r.demand)}</span></h4>
      <div class="muted">${esc(r.fits)} · ${usd(r.usdLow)}–${usd(r.usdHigh)} · ${r.weightLb} lb</div>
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
  const r = rankIdeas(IDEAS, settings)[Number(btn.dataset.idea)];
  openForm(null, { name: r.name, unitUsd: r.unitUsd, weightLb: r.weightLb, qty: 10, notes: `Fits ${r.fits}.` });
  show("edit");
});

// Settings + backup
const sform = $("#settings");
const fillSettings = () => { for (const [k, v] of Object.entries(settings)) if (sform.elements[k]) sform.elements[k].value = v; };
fillSettings();
sform.addEventListener("submit", (e) => {
  e.preventDefault();
  const d = Object.fromEntries(new FormData(sform));
  for (const k of Object.keys(DEFAULT_SETTINGS)) settings[k] = typeof DEFAULT_SETTINGS[k] === "number" ? Number(d[k]) || 0 : d[k];
  save(); show("stock"); toast("Rates saved");
});

$("#export").addEventListener("click", () => {
  const blob = new Blob([JSON.stringify({ settings, items }, null, 2)], { type: "application/json" });
  const a = Object.assign(document.createElement("a"), { href: URL.createObjectURL(blob), download: `partsflip-${new Date().toISOString().slice(0, 10)}.json` });
  a.click(); URL.revokeObjectURL(a.href);
});
$("#import-btn").addEventListener("click", () => $("#import").click());
$("#import").addEventListener("change", async (e) => {
  const file = e.target.files[0];
  if (!file) return;
  try {
    const data = JSON.parse(await file.text());
    if (!Array.isArray(data.items)) throw new Error("no items list");
    if (!confirm(`Replace your ${items.length} parts with ${data.items.length} from the backup?`)) return;
    items = data.items.filter((x) => x && typeof x === "object").map((x) => ({ ...x, id: String(x.id || crypto.randomUUID()) }));
    settings = { ...DEFAULT_SETTINGS, ...(data.settings || {}) };
    fillSettings(); save(); show("stock"); toast("Backup restored");
  } catch (err) { alert("Could not read backup: " + err.message); }
  e.target.value = "";
});

render();
