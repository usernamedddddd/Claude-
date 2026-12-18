import { DEFAULT_SETTINGS, STATUSES, landedCost, suggestedPrice, profit, listingText, fitment, totals, gyd } from "./logic.js";

const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const load = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } };

let settings = { ...DEFAULT_SETTINGS, ...load("pf.settings", {}) };
let items = load("pf.items", []);
let editingId = null;
const save = () => { localStorage.setItem("pf.items", JSON.stringify(items)); localStorage.setItem("pf.settings", JSON.stringify(settings)); };

for (const st of STATUSES) {
  $("#form [name=status]").add(new Option(st, st));
  $("#filter").add(new Option(st, st));
}

function show(tab) {
  for (const b of document.querySelectorAll("nav button")) b.setAttribute("aria-pressed", b.dataset.tab === tab);
  for (const t of ["stock", "edit", "settings"]) $("#tab-" + t).classList.toggle("hidden", t !== tab);
  if (tab === "stock") render();
}
document.querySelectorAll("nav button").forEach((b) => b.addEventListener("click", () => { if (b.dataset.tab === "edit") openForm(null); show(b.dataset.tab); }));

function render() {
  const t = totals(items, settings);
  $("#stats").innerHTML = [
    ["Invested", gyd(t.invested)], ["Stock at cost", gyd(t.stockValue)], ["Sales", gyd(t.revenue)],
    ["Profit made", gyd(t.realized)], ["Units sold", t.sold],
  ].map(([k, v]) => `<div class="stat"><b>${esc(v)}</b><span>${k}</span></div>`).join("");

  const q = $("#search").value.trim().toLowerCase();
  const f = $("#filter").value;
  const shown = items.filter((it) => (!f || it.status === f) && (!q || [it.name, it.make, it.model, it.partNo].join(" ").toLowerCase().includes(q)));
  $("#list").innerHTML = shown.length ? shown.map((it) => {
    const p = profit(it, settings);
    const left = Math.max(0, (Number(it.qty) || 1) - (Number(it.soldQty) || 0));
    return `<div class="card item" data-id="${esc(it.id)}">
      <div class="row"><h3 style="flex:1">${esc(it.name)}</h3><span class="pill">${esc(it.status)}</span></div>
      <div class="muted">${esc(fitment(it) || "No fitment set")}${it.partNo ? " · #" + esc(it.partNo) : ""} · ${left} of ${esc(it.qty)} left</div>
      <div class="row" style="margin:6px 0">Cost ${gyd(p.cost)} → Sell ${gyd(p.price)} <b class="${p.each >= 0 ? "profit-pos" : "profit-neg"}">${p.each >= 0 ? "+" : ""}${gyd(p.each)} (${p.marginPct}%)</b></div>
      <div class="row">
        <button data-act="copy" class="primary">Copy FB listing</button>
        <button data-act="sell">Sold 1</button>
        <button data-act="edit">Edit</button>
        ${it.url ? `<a href="${esc(it.url)}" target="_blank" rel="noopener noreferrer"><button tabindex="-1">Alibaba</button></a>` : ""}
        <button data-act="del" class="danger">Delete</button>
      </div>
      <pre class="hidden"></pre>
    </div>`;
  }).join("") : `<div class="card muted">No parts yet. Tap “+ Add” to price your first Alibaba part.</div>`;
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
    try { await navigator.clipboard.writeText(text); btn.textContent = "Copied ✓"; } catch { btn.textContent = "Select text below"; }
  } else if (act === "sell") {
    const price = prompt("Sold for how much (GYD)?", it.soldGyd || profit(it, settings).price);
    if (price === null || !(Number(price) >= 0)) return;
    // shortcut: one sold price per part (latest sale wins); track per-sale history if prices vary a lot.
    it.soldGyd = Number(price);
    it.soldQty = Math.min(Number(it.qty) || 1, (Number(it.soldQty) || 0) + 1);
    if (it.status === "sourcing" || it.status === "ordered") it.status = "listed";
    if (it.soldQty >= (Number(it.qty) || 1)) it.status = "sold";
    save(); render();
  } else if (act === "edit") {
    openForm(it); show("edit");
  } else if (act === "del" && confirm(`Delete “${it.name}”?`)) {
    items = items.filter((x) => x !== it); save(); render();
  }
});

const form = $("#form");
const formData = () => Object.fromEntries(new FormData(form));
function openForm(it) {
  editingId = it?.id ?? null;
  form.reset();
  $("#form-title").textContent = it ? "Edit part" : "Add part";
  if (it) for (const [k, v] of Object.entries(it)) if (form.elements[k]) form.elements[k].value = v ?? "";
  updatePreview();
}
function updatePreview() {
  const it = formData();
  const c = landedCost(it, settings);
  const price = Number(it.priceGyd) || suggestedPrice(c.total, settings);
  form.elements.priceGyd.placeholder = "auto: " + price;
  $("#preview").innerHTML = [
    ["Goods (incl. supplier shipping)", c.goods], ["Freight to Guyana", c.freight], [`Duty ${settings.dutyPct}%`, c.duty],
    [`VAT ${settings.vatPct}%`, c.vat], ["Other", c.other],
  ].map(([k, v]) => `<span>${k}</span><span>${gyd(v)}</span>`).join("")
    + `<span class="sum">Landed cost / unit</span><span class="sum">${gyd(c.total)}</span>`
    + `<span class="sum">Sell at</span><span class="sum">${gyd(price)} (profit ${gyd(price - c.total)})</span>`;
}
form.addEventListener("input", updatePreview);
form.addEventListener("submit", (e) => {
  e.preventDefault();
  const data = formData();
  if (editingId) Object.assign(items.find((x) => x.id === editingId), data);
  else items.unshift({ id: crypto.randomUUID(), created: Date.now(), ...data });
  save(); show("stock");
});
$("#cancel").addEventListener("click", () => show("stock"));

const sform = $("#settings");
for (const [k, v] of Object.entries(settings)) if (sform.elements[k]) sform.elements[k].value = v;
sform.addEventListener("submit", (e) => {
  e.preventDefault();
  const d = Object.fromEntries(new FormData(sform));
  for (const k of Object.keys(DEFAULT_SETTINGS)) settings[k] = typeof DEFAULT_SETTINGS[k] === "number" ? Number(d[k]) || 0 : d[k];
  save(); show("stock");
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
    for (const [k, v] of Object.entries(settings)) if (sform.elements[k]) sform.elements[k].value = v;
    save(); show("stock");
  } catch (err) { alert("Could not read backup: " + err.message); }
  e.target.value = "";
});

render();
