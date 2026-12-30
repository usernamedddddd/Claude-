/* TikTok AI Studio dashboard — vanilla JS, no build step. */
const $ = (s, el = document) => el.querySelector(s);
const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const TOKEN_KEY = "studio_token";
let TOKEN = "";
try { TOKEN = localStorage.getItem(TOKEN_KEY) || ""; } catch (e) {}
const S = { page: "overview", meta: null, timer: null, modal: null, accounts: [] };

async function api(path, opts = {}) {
  const headers = { "Content-Type": "application/json" };
  if (TOKEN) headers.Authorization = "Bearer " + TOKEN;
  const res = await fetch(path, { ...opts, headers: { ...headers, ...(opts.headers || {}) },
    body: opts.body && typeof opts.body !== "string" ? JSON.stringify(opts.body) : opts.body });
  if (res.status === 401) { askToken(); throw new Error("Unauthorized"); }
  const ct = res.headers.get("content-type") || "";
  const data = ct.includes("json") ? await res.json() : await res.text();
  if (!res.ok) throw new Error((data && data.detail) || res.statusText);
  return data;
}
const post = (p, b = {}) => api(p, { method: "POST", body: b });
const put = (p, b = {}) => api(p, { method: "PUT", body: b });
const media = (u) => (u ? u + (TOKEN ? (u.includes("?") ? "&" : "?") + "token=" + encodeURIComponent(TOKEN) : "") : "");

function askToken() {
  const t = prompt("This studio is protected. Enter the admin token (STUDIO_ADMIN_TOKEN):");
  if (t) { TOKEN = t.trim(); try { localStorage.setItem(TOKEN_KEY, TOKEN); } catch (e) {} location.reload(); }
}
function toast(msg, kind = "") {
  const d = document.createElement("div"); d.className = kind; d.textContent = msg;
  $("#toast").appendChild(d); setTimeout(() => d.remove(), 4500);
}
async function act(fn, okMsg) {
  try { const r = await fn(); if (okMsg) toast(okMsg, "ok"); await refresh(); return r; }
  catch (e) { toast(e.message, "err"); }
}
const ago = (ts) => { if (!ts) return "—"; const s = Date.now() / 1000 - ts, f = Math.abs(s);
  const u = f < 60 ? [f, "s"] : f < 3600 ? [f / 60, "m"] : f < 86400 ? [f / 3600, "h"] : [f / 86400, "d"];
  return s >= 0 ? `${Math.round(u[0])}${u[1]} ago` : `in ${Math.round(u[0])}${u[1]}`; };
const fmtTime = (ts) => ts ? new Date(ts * 1000).toLocaleString([], { weekday: "short", month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" }) : "—";
const num = (n) => n == null ? "—" : n >= 1e6 ? (n / 1e6).toFixed(1) + "M" : n >= 1e3 ? (n / 1e3).toFixed(1) + "K" : String(n);
const money = (n) => "$" + (n || 0).toFixed(n < 1 ? 3 : 2);

const STATUS = {
  queued: ["Queued", "info"], producing: ["Producing", "brand live"], awaiting_approval: ["Needs approval", "warn"],
  approved: ["Approved", "ok"], scheduled: ["Scheduled", "info"], publishing: ["Publishing", "brand live"],
  published: ["Published", "ok"], in_tiktok_drafts: ["In TikTok drafts", "info"], rejected: ["Rejected", ""],
  qa_failed: ["QA failed", "err"], failed: ["Failed", "err"], publish_failed: ["Publish failed", "err"],
  uploading: ["Uploading", "brand live"], processing: ["Processing", "brand live"], sent_to_inbox: ["Sent to inbox", "info"],
  cancelled: ["Cancelled", ""], unknown: ["Unconfirmed", "warn"], ready: ["Ready", "ok"], posted: ["Posted", "ok"], skipped: ["Skipped", ""],
  pending: ["Pending", "info"], running: ["Running", "brand live"], done: ["Done", "ok"], ok: ["OK", "ok"], error: ["Error", "err"],
};
const pill = (s) => { const [l, c] = STATUS[s] || [s, ""]; return `<span class="pill ${c}">${esc(l)}</span>`; };

const ICON = {
  overview: '<path d="M3 13h8V3H3zM13 21h8V11h-8zM3 21h8v-6H3zM13 3v6h8V3z"/>',
  studio: '<path d="M12 2l2.4 6.9H22l-6 4.6 2.3 7L12 16l-6.3 4.5 2.3-7-6-4.6h7.6z"/>',
  videos: '<path d="M4 4h12v16H4zM16 9l5-3v12l-5-3"/>',
  animation: '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4.5 4.5-7 8-7s7 2.5 8 7"/>',
  stories: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/>',
  calendar: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
  queue: '<path d="M4 6h16M4 12h16M4 18h10"/>',
  analytics: '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
  agents: '<rect x="4" y="8" width="16" height="12" rx="3"/><path d="M12 4v4M9 13h.01M15 13h.01"/>',
  settings: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.6 1.6 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.6 1.6 0 0 0-2.7 1.1V21a2 2 0 1 1-4 0v-.1a1.6 1.6 0 0 0-2.7-1.1l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1A1.6 1.6 0 0 0 3.6 14H3a2 2 0 1 1 0-4h.1a1.6 1.6 0 0 0 1.1-2.7l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1A1.6 1.6 0 0 0 10 3.6V3a2 2 0 1 1 4 0v.1a1.6 1.6 0 0 0 2.7 1.1l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.6 1.6 0 0 0 1.1 2.7H21a2 2 0 1 1 0 4h-.1a1.6 1.6 0 0 0-1.5 1.3z"/>',
  integrations: '<path d="M9 7V3M15 7V3M6 7h12v4a6 6 0 0 1-12 0zM12 17v4"/>',
};
const PAGES = [
  ["overview", "Overview"], ["studio", "AI Content Studio"], ["videos", "Video Generator"], ["animation", "Animation Studio"],
  ["stories", "Story Generator"], ["calendar", "Content Calendar"], ["queue", "Publishing Queue"], ["analytics", "TikTok Analytics"],
  ["agents", "AI Agents"], "-", ["settings", "Settings"], ["integrations", "API Integrations"],
];

function nav(badge = 0) {
  $("#nav").innerHTML = PAGES.map((p) => p === "-" ? '<div class="sep"></div>' :
    `<a href="#${p[0]}" class="${S.page === p[0] ? "on" : ""}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${ICON[p[0]]}</svg>${p[1]}${p[0] === "videos" && badge ? `<span class="badge-n">${badge}</span>` : ""}</a>`).join("");
}

function autoFoot(o) {
  const a = o.automation;
  $("#autoFoot").innerHTML = `<div class="row"><div class="grow"><div class="b">${a.paused ? "Automation paused" : "Automation running"}</div>
    <div class="small dim">${a.mode === "autonomous" ? "Autonomous mode" : "Approval required"} · ${a.daily_volume}/day</div></div>
    <button class="switch ${a.paused ? "" : "on"}" title="Pause / resume" onclick="toggleAuto(${a.paused})"></button></div>
    ${a.current_job ? `<div class="small muted" style="margin-top:8px"><span class="pill brand live">${esc(a.current_job.kind)}</span> job #${a.current_job.id}</div>` : ""}`;
}
window.toggleAuto = (paused) => act(() => post(`/api/automation/${paused ? "resume" : "pause"}`), paused ? "Automation resumed" : "Automation paused");

function header(title, sub = "", actions = "") { $("#title").textContent = title; $("#subtitle").innerHTML = sub; $("#actions").innerHTML = actions; }

// ---------------------------------------------------------------- pages
const VIEWS = {};

VIEWS.overview = async () => {
  const o = await api("/api/overview");
  S.overview = o; autoFoot(o); nav(o.awaiting_approval);
  header("Overview", "Your autonomous content company at a glance.",
    `<button class="btn" onclick="act(()=>post('/api/plan'),'Planned upcoming slots')">Plan slots now</button>
     <button class="btn pri" onclick="location.hash='studio'">＋ New video</button>`);
  const p = o.projects, pubs = o.publications;
  const total = Object.values(p).reduce((a, b) => a + b, 0);
  const ints = o.integrations;
  const intRow = (k, label) => `<div class="row" style="justify-content:space-between;padding:6px 0"><span>${label}</span>${ints[k].configured ? pill("ok") : '<span class="pill warn">Not set</span>'}</div>`;
  return `
  <div class="grid g4">
    ${kpi("Videos in pipeline", total, `${p.producing || 0} producing · ${p.queued || 0} queued`, "rgba(124,92,255,.22)")}
    ${kpi("Awaiting approval", o.awaiting_approval, "Review in Video Generator", "rgba(255,93,143,.22)")}
    ${kpi("Published", (pubs.published || 0), `${pubs.scheduled || 0} scheduled · ${pubs.failed || 0} failed`, "rgba(43,212,125,.2)")}
    ${kpi("Spend (30d)", money(o.cost_30d), o.costs.cost_per_published_video != null ? `${money(o.costs.cost_per_published_video)} per published video` : o.costs.avg_direct_cost_per_video != null ? `${money(o.costs.avg_direct_cost_per_video)} per produced video` : "No spend yet", "rgba(255,209,102,.2)")}
  </div>
  <div class="grid g-side" style="margin-top:16px">
    <div class="card"><div class="hd"><h2>Live production</h2><div class="r"><a class="btn sm" href="#videos">All videos</a></div></div>
      ${o.active.length ? o.active.map((a) => `<div style="margin-bottom:14px;cursor:pointer" onclick="openProject(${a.id})">
        <div class="row"><b class="grow ellipsis">${esc(a.title)}</b>${pill(a.status)}<span class="small muted">${esc(a.stage)}</span></div>
        <div class="progress" style="margin-top:8px"><i style="width:${Math.round(a.progress * 100)}%"></i></div></div>`).join("")
      : `<div class="empty"><div class="big">🎬</div>Nothing rendering. ${o.automation.paused ? "Automation is paused — resume it or create a video manually." : "The worker will plan the next slots shortly."}</div>`}
      <h3 style="margin:18px 0 10px">Pipeline</h3>
      <div class="flow">${["Trends", "Ideas", "Script", "Storyboard", "Voice", "Animation", "Edit", "QA", "Stories", "Approval", "Publish", "Analytics"].map((x) => `<span>${x}</span>`).join("<b>→</b>")}</div>
    </div>
    <div class="card"><div class="hd"><h2>Up next</h2></div>
      ${o.upcoming.length ? o.upcoming.map((u) => `<div class="row" style="margin-bottom:10px;cursor:pointer" onclick="openProject(${u.project_id})">
        ${u.thumb_url ? `<img src="${media(u.thumb_url)}" style="width:38px;aspect-ratio:9/16;object-fit:cover;border-radius:8px">` : ""}
        <div class="grow"><div class="b ellipsis">${esc(u.title)}</div><div class="small muted">${fmtTime(u.scheduled_for)}</div></div>${pill(u.status)}</div>`).join("")
      : '<div class="empty small">No scheduled posts yet.</div>'}
      <h3 style="margin:16px 0 6px">Integrations</h3>
      ${intRow("claude", "Claude (scripts)")}${intRow("tiktok", "TikTok API")}${intRow("elevenlabs", "ElevenLabs voice")}${intRow("espeak", "Local TTS")}
      <a class="small" href="#integrations">Configure →</a>
    </div>
  </div>
  <div class="grid g2" style="margin-top:16px">
    <div class="card"><div class="hd"><h2>Activity</h2></div>${eventLog(o.events)}</div>
    <div class="card"><div class="hd"><h2>Cost control (30 days)</h2></div>${costCard(o.costs)}</div>
  </div>`;
};
function costCard(c) {
  const cell = (k, v) => `<div><div class="small dim">${k}</div><div class="b">${v}</div></div>`;
  return `<div class="grid g4" style="gap:10px;margin-bottom:14px">${cell("Total", money(c.total_usd))}${cell("Per published", c.cost_per_published_video != null ? money(c.cost_per_published_video) : "—")}
    ${cell("Avg per video", c.avg_direct_cost_per_video != null ? money(c.avg_direct_cost_per_video) : "—")}${cell("Tokens in / out", num(c.tokens.in) + " / " + num(c.tokens.out))}</div>
    ${c.by_category.length ? `<table><tr><th>Category</th><th>Calls</th><th>Units</th><th>Tokens</th><th>Cost</th></tr>${c.by_category.map((r) =>
      `<tr><td>${esc(r.cat)}</td><td>${r.calls}</td><td>${num(r.units)}${r.cat === "compute" ? "s" : ""}</td><td>${r.tokens_in || r.tokens_out ? num(r.tokens_in) + " / " + num(r.tokens_out) : "—"}</td><td>${money(r.cost)}</td></tr>`).join("")}</table>` : '<div class="empty small">No usage recorded yet.</div>'}
    ${c.by_model.length ? `<div class="small dim" style="margin-top:8px">${c.by_model.map((m) => `${esc(m.model)}: ${m.calls} calls, ${money(m.cost)}`).join(" · ")}</div>` : ""}
    <div class="small dim" style="margin-top:6px">Overhead (research/ideation): ${money(c.overhead_usd)} · ${c.produced} produced · ${c.published} published</div>`;
}
const kpi = (l, v, t, glow) => `<div class="card kpi" style="--glow:${glow}"><div class="l">${l}</div><div class="v">${esc(v)}</div><div class="t">${esc(t)}</div></div>`;
const eventLog = (evs) => evs.length ? `<div class="log">${evs.map((e) => `<div class="e ${e.level}"><span class="dim small">${ago(e.ts)}</span><span class="muted small">${esc(e.source)}</span><span class="m">${esc(e.message)}</span></div>`).join("")}</div>` : '<div class="empty small">No events yet.</div>';

VIEWS.studio = async () => {
  const [concepts, trends] = await Promise.all([api("/api/concepts"), api("/api/trends")]);
  header("AI Content Studio", "Trend research → original concepts, scored for engagement potential.",
    `<button class="btn" onclick="act(()=>post('/api/trends/refresh'),'Trends refreshed')">↻ Research trends</button>
     <button class="btn pri" onclick="act(()=>post('/api/concepts/generate',{count:6}),'New concepts generated')">✦ Generate concepts</button>`);
  const fm = S.meta.formats;
  return `<div class="grid g-side">
    <div class="stack">
    <div class="card"><div class="hd"><h2>Concept board</h2><span class="muted small">${concepts.length} proposed</span></div>
      ${concepts.length ? `<div class="tablewrap"><table><tr><th>Score</th><th>Concept</th><th>Format</th><th></th></tr>${concepts.map((c) => `
        <tr><td><div class="b" style="font-size:18px">${Math.round(c.score)}</div><div class="small dim" title="${esc(JSON.stringify(c.breakdown))}">${Object.entries(c.breakdown || {}).map(([k, v]) => `${k[0].toUpperCase()}${Math.round(v * 100)}`).join(" ")}</div></td>
        <td><div class="b">${esc(c.title)}</div><div class="small muted">“${esc(c.hook)}”</div>${c.angle ? `<div class="small dim">${esc(c.angle)}</div>` : ""}</td>
        <td><span class="pill brand">${esc((fm.find((f) => f.id === c.format) || {}).label || c.format)}</span><div class="small dim" style="margin-top:4px">${esc(c.niche)}</div></td>
        <td style="white-space:nowrap"><button class="btn sm pri" onclick="act(()=>post('/api/concepts/${c.id}/produce'),'Production started')">Produce</button>
        <button class="btn sm ghost" onclick="act(()=>post('/api/concepts/${c.id}/reject'))">✕</button></td></tr>`).join("")}</table></div>`
      : '<div class="empty"><div class="big">💡</div>No concepts yet. Research trends, then generate concepts.</div>'}
    </div>
    <div class="card"><div class="hd"><h2>Create a video from your own idea</h2></div>
      <div class="grid g2"><div class="field"><label>Title / topic</label><input id="cTitle" placeholder="Why octopuses are basically aliens"></div>
      <div class="field"><label>Format</label><select id="cFormat">${fm.map((f) => `<option value="${f.id}">${esc(f.label)}</option>`).join("")}</select></div></div>
      <div class="grid g2"><div class="field"><label>Hook (optional)</label><input id="cHook" placeholder="Octopuses have nine brains. Kind of."></div>
      <div class="field"><label>Niche</label><input id="cNiche" placeholder="science facts"></div></div>
      <div class="field"><label>Angle / key payoff (optional)</label><input id="cAngle"></div>
      <button class="btn pri" onclick="createCustom()">Produce video</button>
    </div></div>
    <div class="card"><div class="hd"><h2>Trend radar</h2></div>
      <div class="row" style="margin-bottom:12px"><input id="mTrend" placeholder="Add a trend you spotted (e.g. a TikTok hashtag)"><button class="btn sm" onclick="addTrend()">Add</button></div>
      <div class="log" style="max-height:640px">${trends.length ? trends.map((t) => `<div class="row" style="padding:8px 0;border-bottom:1px solid var(--line)">
        <div style="width:40px" class="b">${Math.round(t.score)}</div><div class="grow"><div class="ellipsis">${t.url ? `<a href="${esc(t.url)}" target="_blank" rel="noopener">${esc(t.title)}</a>` : esc(t.title)}</div>
        <div class="small dim">${esc(t.source)}${t.niche ? " · " + esc(t.niche) : ""}</div></div></div>`).join("") : '<div class="empty small">No trends yet — click “Research trends”.</div>'}</div>
    </div></div>`;
};
window.createCustom = () => act(() => post("/api/projects", { title: $("#cTitle").value, format: $("#cFormat").value, hook: $("#cHook").value, niche: $("#cNiche").value, angle: $("#cAngle").value }), "Production started");
window.addTrend = () => act(() => post("/api/trends/manual", { title: $("#mTrend").value }), "Trend added");

function videoCard(p) {
  const busy = ["producing", "queued"].includes(p.status);
  return `<div class="vid" onclick="openProject(${p.id})"><div class="th">
    ${p.thumb_url ? `<img src="${media(p.thumb_url)}" loading="lazy">` : busy ? '<div class="spinner"></div>' : '<div class="dim">No preview</div>'}
    <div class="tag">${pill(p.status)}</div>
    ${busy ? `<div class="ov"><div class="small b" style="margin-bottom:5px;text-shadow:0 1px 4px #000">${esc(p.stage)} · ${Math.round(p.progress * 100)}%</div><div class="progress"><i style="width:${Math.round(p.progress * 100)}%"></i></div></div>` : ""}
  </div><div class="meta"><div class="ti">${esc(p.title)}</div><div class="small dim" style="margin-top:6px">${esc(p.format)} · ${p.slot_at ? fmtTime(p.slot_at) : "unscheduled"}</div></div></div>`;
}

VIEWS.videos = async () => {
  const f = S.videoFilter || "";
  const list = await api("/api/projects" + (f ? "?status=" + f : ""));
  header("Video Generator", "Every production, its pipeline stage and the approval queue.",
    `<select style="width:auto" onchange="S.videoFilter=this.value;refresh()">${[["", "All"], ["awaiting_approval", "Needs approval"], ["producing,queued", "In production"], ["scheduled,approved,publishing", "Scheduled"], ["published,in_tiktok_drafts", "Published"], ["failed,qa_failed,publish_failed", "Problems"], ["rejected", "Rejected"]].map(([v, l]) => `<option value="${v}" ${v === f ? "selected" : ""}>${l}</option>`).join("")}</select>
     <button class="btn pri" onclick="location.hash='studio'">＋ New video</button>`);
  return list.length ? `<div class="vids">${list.map(videoCard).join("")}</div>` : '<div class="card empty"><div class="big">🎞️</div>No videos here yet.</div>';
};

VIEWS.animation = async () => {
  const accts = await api("/api/accounts"); S.accounts = accts;
  const a = accts[0];
  if (!a.brand || !a.brand.primary) { await post(`/api/accounts/${a.id}/identity`); return VIEWS.animation(); }
  const recent = await api("/api/projects?limit=12");
  const withBoard = recent.find((p) => p.storyboard && p.storyboard.scenes && p.storyboard.scenes.some((s) => s.thumb_url));
  header("Animation Studio", "Visual identity, recurring characters and storyboards — consistent across every video and Story.");
  const b = a.brand;
  return `<div class="grid g-side">
    <div class="card"><div class="hd"><h2>Characters</h2><span class="small muted">Rigged: expressions, blinking, lip sync, gestures</span></div>
      <div class="chars">${a.characters.map((c) => charCard(c)).join("")}</div></div>
    <div class="card"><div class="hd"><h2>Brand kit</h2></div>
      <div class="field"><label>Channel name</label><input id="bName" value="${esc(b.name)}"></div>
      <div class="field"><label>Handle (shown in videos)</label><input id="bHandle" value="${esc(b.handle)}"></div>
      <label>Palette</label><div class="swatches" style="margin-bottom:12px">${["primary", "secondary", "accent", "dark"].map((k) => `<div><input type="color" id="b_${k}" value="${esc(b[k])}"><div class="small dim">${k}</div></div>`).join("")}</div>
      <button class="btn pri" onclick="saveBrand(${a.id})">Save brand kit</button>
      <p class="small dim">Changes apply to the next videos and Stories rendered.</p></div>
  </div>
  <div class="card" style="margin-top:16px"><div class="hd"><h2>Latest storyboard</h2>${withBoard ? `<span class="muted small">${esc(withBoard.title)}</span><div class="r"><button class="btn sm" onclick="openProject(${withBoard.id},'storyboard')">Open</button></div>` : ""}</div>
    ${withBoard ? board(withBoard.storyboard) : '<div class="empty small">Storyboards appear here once a video reaches the animation stage.</div>'}</div>`;
};
function charCard(c) {
  const s = c.spec, exprs = S.meta.expressions, acts = S.meta.actions;
  return `<div class="card charcard" style="padding:12px"><img id="cimg${c.id}" src="${media(`/api/characters/${c.id}/preview.png?expression=happy&action=wave&t=${Date.now()}`)}">
    <div class="row" style="margin:8px 0"><b class="grow">${esc(s.name)}</b><span class="pill brand">${esc(s.species)}</span></div>
    <div class="grid g2" style="gap:6px"><select onchange="prevChar(${c.id})" id="cex${c.id}">${exprs.map((e) => `<option ${e === "happy" ? "selected" : ""}>${e}</option>`).join("")}</select>
    <select onchange="prevChar(${c.id})" id="cac${c.id}">${acts.map((e) => `<option ${e === "wave" ? "selected" : ""}>${e}</option>`).join("")}</select></div>
    <details style="margin-top:8px"><summary class="small muted" style="cursor:pointer">Edit design</summary>
      <div class="grid g2" style="gap:6px;margin-top:8px">
      ${["skin", "hair", "outfit", "accent"].map((k) => `<div><label>${k}</label><input type="color" value="${esc(s[k])}" onchange="editChar(${c.id},'${k}',this.value)"></div>`).join("")}
      ${[["hair_style", ["short", "long", "spiky", "bun", "bald", "curly"]], ["accessory", ["none", "glasses", "cap", "headphones", "crown", "bow"]], ["body", ["round", "tall", "small"]], ["species", ["human", "robot", "blob", "cat"]]].map(([k, opts]) =>
        `<div><label>${k.replace("_", " ")}</label><select onchange="editChar(${c.id},'${k}',this.value)">${opts.map((o) => `<option ${o === s[k] ? "selected" : ""}>${o}</option>`).join("")}</select></div>`).join("")}
      </div></details></div>`;
}
window.prevChar = (id) => { $("#cimg" + id).src = media(`/api/characters/${id}/preview.png?expression=${$("#cex" + id).value}&action=${$("#cac" + id).value}&t=${Date.now()}`); };
window.editChar = async (id, k, v) => { try { await put(`/api/characters/${id}`, { [k]: v }); prevChar(id); } catch (e) { toast(e.message, "err"); } };
window.saveBrand = (id) => { const a = S.accounts.find((x) => x.id === id); const brand = { ...a.brand, name: $("#bName").value, handle: $("#bHandle").value };
  ["primary", "secondary", "accent", "dark"].forEach((k) => (brand[k] = $("#b_" + k).value));
  act(() => put(`/api/accounts/${id}`, { brand, handle: brand.handle, name: brand.name }), "Brand kit saved"); };
const board = (sb) => `<div class="board">${sb.scenes.map((s) => `<figure>${s.thumb_url ? `<img src="${media(s.thumb_url)}" loading="lazy">` : '<div class="player" style="aspect-ratio:9/16"></div>'}
  <figcaption><b>${s.index + 1}. ${esc(s.layout)}</b><br>${esc(s.environment)} · ${esc(s.camera)}${s.effect !== "none" ? " · " + esc(s.effect) : ""}<br>${esc(s.speaker)}: ${esc(s.expression)}/${esc(s.action)}</figcaption></figure>`).join("")}</div>`;

VIEWS.stories = async () => {
  const st = await api("/api/stories");
  header("Story Generator", "Matching 9:16 Stories for every campaign. TikTok's public API can't post Stories, so download each one and post it from the TikTok app, then mark it posted.");
  if (!st.length) return '<div class="card empty"><div class="big">⭕</div>Stories are generated automatically after each video passes QA.</div>';
  const byP = {}; st.forEach((s) => (byP[s.project_id] = byP[s.project_id] || { title: s.title, slot: s.slot_at, items: [] }).items.push(s));
  return Object.entries(byP).map(([pid, g]) => `<div class="card" style="margin-bottom:16px"><div class="hd"><h2>${esc(g.title)}</h2><span class="small muted">${g.slot ? "Main video " + fmtTime(g.slot) : ""}</span><div class="r"><button class="btn sm" onclick="openProject(${pid})">Open video</button></div></div>
    <div class="vids">${g.items.map(storyCard).join("")}</div></div>`).join("");
};
function storyCard(s) {
  const m = s.media_type === "video" ? `<video src="${media(s.url)}" muted loop playsinline onmouseenter="this.play()" onmouseleave="this.pause()" style="width:100%;height:100%;object-fit:cover"></video>` : `<img src="${media(s.url)}">`;
  return `<div class="vid" style="cursor:default"><div class="th">${m}<div class="tag">${pill(s.status)}</div></div><div class="meta">
    <div class="b" style="text-transform:capitalize">${esc(s.kind.replaceAll("_", " "))}</div><div class="small muted" style="margin:4px 0">${esc(s.caption)}</div>
    <div class="small dim">${esc(s.notes)}</div><div class="row wrap" style="margin-top:8px"><a class="btn sm" href="${media(s.url)}" download>Download</a>
    ${s.status !== "posted" ? `<button class="btn sm ok" onclick="act(()=>post('/api/stories/${s.id}/status',{status:'posted'}),'Marked as posted')">Mark posted</button>` : ""}</div></div></div>`;
}

VIEWS.calendar = async () => {
  const start = new Date(); start.setHours(0, 0, 0, 0); start.setDate(start.getDate() - 1 + (S.calOffset || 0) * 7);
  const c = await api(`/api/calendar?start=${start.getTime() / 1000}&days=7`);
  header("Content Calendar", `Slots run in <b>${esc(c.timezone)}</b>. Change slot times and formats in Settings.`,
    `<button class="btn" onclick="S.calOffset=(S.calOffset||0)-1;refresh()">‹ Prev</button><button class="btn" onclick="S.calOffset=0;refresh()">This week</button><button class="btn" onclick="S.calOffset=(S.calOffset||0)+1;refresh()">Next ›</button>`);
  const days = [...Array(7)].map((_, i) => { const d = new Date(start); d.setDate(d.getDate() + i); return d; });
  const today = new Date().toDateString();
  return `<div class="cal">${days.map((d) => {
    const ds = d.toDateString();
    const items = c.projects.filter((p) => new Date(p.slot_at * 1000).toDateString() === ds);
    const pubs = c.publications.filter((p) => new Date(p.scheduled_for * 1000).toDateString() === ds && !items.some((i) => i.id === p.project_id));
    const used = new Set(items.map((i) => new Date(i.slot_at * 1000).toTimeString().slice(0, 5)));
    const empties = d >= new Date(today) ? c.slots.filter((s) => !used.has(s.time)) : [];
    return `<div class="day ${ds === today ? "today" : ""}"><h4>${d.toLocaleDateString([], { weekday: "short", month: "short", day: "numeric" })}</h4>
      ${items.map((p) => `<div class="ev ${p.status === "published" ? "pub" : p.status === "awaiting_approval" ? "wait" : /fail/.test(p.status) ? "fail" : ""}" onclick="openProject(${p.id})">
        <div class="small dim">${new Date(p.slot_at * 1000).toTimeString().slice(0, 5)}</div><div class="b">${esc(p.title)}</div><div style="margin-top:5px">${pill(p.status)}</div></div>`).join("")}
      ${pubs.map((p) => `<div class="ev pub" onclick="openProject(${p.project_id})"><div class="small dim">${new Date(p.scheduled_for * 1000).toTimeString().slice(0, 5)}</div><div class="b">${esc(p.title)}</div>${pill(p.status)}</div>`).join("")}
      ${empties.map((s) => `<div class="ev slot"><div class="small">${s.time} · ${esc(s.label)}</div><div class="small">${esc(s.format)} — open</div></div>`).join("")}
    </div>`; }).join("")}</div>`;
};

VIEWS.queue = async () => {
  const pubs = await api("/api/publications");
  header("Publishing Queue", "Only TikTok's own status response marks a video as published.");
  return `<div class="card">${pubs.length ? `<div class="tablewrap"><table><tr><th></th><th>Video</th><th>When</th><th>Method</th><th>Privacy</th><th>Status</th><th></th></tr>${pubs.map((p) => `
    <tr><td>${p.thumb_url ? `<img src="${media(p.thumb_url)}" style="width:36px;aspect-ratio:9/16;object-fit:cover;border-radius:6px">` : ""}</td>
    <td><a href="javascript:openProject(${p.project_id})" class="b">${esc(p.title)}</a>${p.error ? `<div class="small" style="color:var(--err)">${esc(p.error)}</div>` : ""}${p.share_url ? `<div><a class="small" href="${esc(p.share_url)}" target="_blank" rel="noopener">View on TikTok ↗</a></div>` : ""}</td>
    <td>${fmtTime(p.scheduled_for)}<div class="small dim">${ago(p.scheduled_for)}</div></td><td>${p.method === "direct" ? "Direct Post" : "Drafts (inbox)"}</td>
    <td class="small">${esc(p.privacy_level || "—")}</td><td>${pill(p.status)}${p.publish_id ? `<div class="small dim mono">${esc(p.publish_id).slice(0, 18)}…</div>` : ""}</td>
    <td style="white-space:nowrap">${p.status === "scheduled" ? `<button class="btn sm" onclick="reschedule(${p.id},${p.scheduled_for})">Move</button> <button class="btn sm danger" onclick="act(()=>post('/api/publications/${p.id}/cancel'),'Cancelled')">Cancel</button>` : ""}
    ${["failed", "unknown"].includes(p.status) ? `<button class="btn sm" onclick="act(()=>post('/api/publications/${p.id}/retry'),'Retry queued')">Retry</button>` : ""}</td></tr>`).join("")}</table></div>`
    : '<div class="empty"><div class="big">📤</div>Nothing queued. Approve a video to schedule it.</div>'}</div>`;
};
window.reschedule = (id, cur) => { const v = prompt("New time (YYYY-MM-DD HH:MM, local)", new Date(cur * 1000 - new Date().getTimezoneOffset() * 60000).toISOString().slice(0, 16).replace("T", " "));
  if (v) act(() => post(`/api/publications/${id}/reschedule`, { when: new Date(v.replace(" ", "T")).getTime() / 1000 }), "Rescheduled"); };

VIEWS.analytics = async () => {
  const a = await api("/api/analytics"); const pubs = await api("/api/publications");
  header("TikTok Analytics", "Optimising for retention, engagement and audience growth, not views alone.", `<button class="btn" onclick="act(()=>post('/api/analytics/sync'),'Sync queued')">↻ Sync from TikTok</button>`);
  const t = a.totals, vids = a.videos;
  const er = t.views ? (100 * (t.likes + t.comments + t.shares + t.saves) / t.views).toFixed(2) + "%" : "—";
  const fol = a.followers; const lastF = fol.length ? fol[fol.length - 1].followers : null; const firstF = fol.length ? fol[0].followers : null;
  const learned = a.learned || {};
  return `<div class="grid g4">${kpi("Views", num(t.views), `${vids.length} tracked videos`, "rgba(124,92,255,.22)")}${kpi("Engagement rate", er, "(likes+comments+shares+saves)/views", "rgba(0,209,178,.2)")}
    ${kpi("Followers", num(lastF), lastF != null && firstF != null ? `${lastF - firstF >= 0 ? "+" : ""}${lastF - firstF} since tracking began` : "Connect TikTok to track", "rgba(255,93,143,.2)")}${kpi("Shares", num(t.shares), `${num(t.comments)} comments · ${num(t.likes)} likes`, "rgba(255,209,102,.2)")}</div>
  <div class="grid g2" style="margin-top:16px">
    <div class="card"><div class="hd"><h2>Follower growth</h2></div>${fol.length > 1 ? lineChart(fol.map((f) => f.followers)) : '<div class="empty small">Needs at least two syncs.</div>'}</div>
    <div class="card"><div class="hd"><h2>What the studio learned</h2><span class="small muted">multiplier vs. average · feeds the strategist</span></div>
      ${Object.keys(learned).length ? Object.entries(learned).map(([dim, vals]) => `<h3 style="margin:10px 0 8px">${esc(dim)}</h3>${Object.entries(vals).sort((x, y) => y[1] - x[1]).map(([k, v]) =>
        `<div class="bar-row"><span class="ellipsis">${esc(k)}</span><div class="bar"><i style="width:${Math.min(100, v * 50)}%"></i></div><span class="${v >= 1 ? "" : "dim"}">×${v}</span></div>`).join("")}`).join("")
      : '<div class="empty small">Insights appear once published videos have metrics.</div>'}</div></div>
  <div class="card" style="margin-top:16px"><div class="hd"><h2>Per-video performance</h2></div>
    ${vids.length ? `<div class="tablewrap"><table><tr><th>Video</th><th>Format</th><th>Length</th><th>Views</th><th>Likes</th><th>Comments</th><th>Shares</th><th>Saves</th><th>Avg watch</th><th>Completion</th><th>ER</th></tr>${vids.map((v) => `
      <tr><td class="b">${esc(v.title)}</td><td>${esc(v.format)}</td><td>${v.duration ? Math.round(v.duration) + "s" : "—"}</td><td>${num(v.views)}</td><td>${num(v.likes)}</td><td>${num(v.comments)}</td><td>${num(v.shares)}</td><td>${num(v.saves)}</td>
      <td>${v.avg_watch_s != null ? v.avg_watch_s + "s" : "—"}</td><td>${v.completion_rate != null ? v.completion_rate + "%" : "—"}</td><td>${v.engagement_rate}%</td></tr>`).join("")}</table></div>` : '<div class="empty small">No metrics yet.</div>'}
    <p class="small dim">${Object.entries(a.availability).map(([k, v]) => `<b>${esc(k)}</b>: ${esc(v)}`).join(" · ")}</p></div>
  <div class="card" style="margin-top:16px"><div class="hd"><h2>Import metrics from TikTok Studio</h2></div>
    <div class="grid g4"><div class="field"><label>Published video</label><select id="mPub">${pubs.filter((p) => ["published", "sent_to_inbox"].includes(p.status)).map((p) => `<option value="${p.id}">${esc(p.title)}</option>`).join("") || "<option value=''>No published videos</option>"}</select></div>
    ${["views", "likes", "comments", "shares", "saves", "avg_watch_s", "completion_rate"].map((k) => `<div class="field"><label>${k.replaceAll("_", " ")}</label><input id="m_${k}" type="number" step="any"></div>`).join("")}</div>
    <button class="btn pri" onclick="manualMetrics()">Save metrics</button></div>`;
};
window.manualMetrics = () => { const b = { publication_id: $("#mPub").value }; ["views", "likes", "comments", "shares", "saves", "avg_watch_s", "completion_rate"].forEach((k) => (b[k] = $("#m_" + k).value));
  if (!b.publication_id) return toast("No published video selected", "err"); act(() => post("/api/analytics/manual", b), "Metrics saved — insights updated"); };
function lineChart(vals) {
  const w = 600, h = 200, mn = Math.min(...vals), mx = Math.max(...vals), r = mx - mn || 1;
  const pts = vals.map((v, i) => [i * (w / (vals.length - 1)), h - 20 - ((v - mn) / r) * (h - 40)]);
  const d = pts.map((p, i) => (i ? "L" : "M") + p[0].toFixed(1) + " " + p[1].toFixed(1)).join(" ");
  return `<svg class="chart" viewBox="0 0 ${w} ${h}" preserveAspectRatio="none"><defs><linearGradient id="lg" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#7c5cff" stop-opacity=".45"/><stop offset="1" stop-color="#7c5cff" stop-opacity="0"/></linearGradient></defs>
    <path d="${d} L${w} ${h} L0 ${h} Z" fill="url(#lg)"/><path d="${d}" fill="none" stroke="#9d7bff" stroke-width="3"/></svg><div class="row small dim"><span>${num(mn)}</span><span style="margin-left:auto">${num(mx)}</span></div>`;
}

VIEWS.agents = async () => {
  const [agents, runs, jobs] = await Promise.all([api("/api/agents"), api("/api/agents/runs?limit=60"), api("/api/jobs")]);
  header("AI Agents", "Eleven specialised agents sharing project state through structured data.");
  const colors = ["#7c5cff", "#00d1b2", "#ff5d8f", "#ffb547", "#59a8ff", "#2bd47d", "#f72585", "#4cc9f0", "#ff7849", "#a78bfa", "#06d6a0"];
  return `<div class="grid g3">${agents.map((a, i) => `<div class="card agent ${a.running ? "run" : ""}"><div class="av" style="background:${colors[i % colors.length]}">${i + 1}</div>
    <div><div class="row"><b class="grow">${esc(a.title)}</b>${a.running ? pill("running") : a.last ? pill(a.last.status) : '<span class="pill">Idle</span>'}</div>
    <div class="small muted" style="margin:4px 0 8px">${esc(a.description)}</div>
    <div class="small dim">${a.stats.n || 0} runs · ${a.stats.err || 0} errors${a.stats.avg_s ? ` · avg ${a.stats.avg_s.toFixed(1)}s` : ""}${a.last ? ` · last ${ago(a.last.started_at)}` : ""}</div>
    ${a.last && a.last.summary ? `<div class="small mono" style="margin-top:6px;color:var(--muted)">${esc(a.last.summary)}</div>` : ""}</div></div>`).join("")}</div>
  <div class="grid g2" style="margin-top:16px">
    <div class="card"><div class="hd"><h2>Agent runs</h2></div><div class="log">${runs.map((r) => `<div class="e ${r.status === "error" ? "error" : ""}"><span class="dim small">${ago(r.started_at)}</span><span class="small b">${esc(r.agent)}</span>
      <span class="m small">${r.project_id ? `<a href="javascript:openProject(${r.project_id})">#${r.project_id}</a> ` : ""}${esc(r.status === "error" ? (r.error || "").split("\n")[0] : r.summary)}${r.finished_at ? ` <span class="dim">(${(r.finished_at - r.started_at).toFixed(1)}s)</span>` : ""}</span></div>`).join("") || '<div class="empty small">No runs yet.</div>'}</div></div>
    <div class="card"><div class="hd"><h2>Job queue</h2></div><div class="tablewrap"><table><tr><th>#</th><th>Kind</th><th>Status</th><th>Try</th><th>Run after</th></tr>${jobs.slice(0, 30).map((j) => `
      <tr><td>${j.id}</td><td>${esc(j.kind)}${j.project_id ? ` <a href="javascript:openProject(${j.project_id})" class="small">#${j.project_id}</a>` : ""}${j.last_error ? `<div class="small" style="color:var(--err)" title="${esc(j.last_error)}">${esc(j.last_error.split("\n")[0]).slice(0, 90)}</div>` : ""}</td><td>${pill(j.status)}</td><td>${j.attempts}/${j.max_attempts}</td><td class="small">${ago(j.run_after)}</td></tr>`).join("")}</table></div></div>
  </div>`;
};

VIEWS.settings = async () => {
  const s = await api("/api/settings"); S.settings = s;
  header("Settings", "Automation, schedule, niches, voice and publishing defaults.", `<button class="btn pri" onclick="saveSettings()">Save settings</button>`);
  const fm = S.meta.formats;
  return `<div class="grid g2">
  <div class="card"><div class="hd"><h2>Automation</h2></div>
    <div class="field"><label>Mode</label><select id="sMode"><option value="approval" ${s.mode === "approval" ? "selected" : ""}>Approval required (recommended until the pipeline is proven)</option><option value="autonomous" ${s.mode === "autonomous" ? "selected" : ""}>Autonomous — auto-approve videos that pass QA</option></select></div>
    <div class="grid g2"><div class="field"><label>Videos per day</label><input id="sVol" type="number" min="0" max="20" value="${s.daily_volume}"></div>
    <div class="field"><label>Timezone (IANA)</label><input id="sTz" value="${esc(s.timezone)}"></div></div>
    <div class="field"><label>Niches (comma separated)</label><input id="sNiches" value="${esc((s.niches || []).join(", "))}"></div>
    <div class="field"><label>Trend sources</label>${["google_trends", "wikipedia", "hackernews", "evergreen"].map((x) => `<label style="display:inline-flex;gap:6px;margin-right:14px;align-items:center"><input type="checkbox" class="sSrc" value="${x}" ${(s.trend_sources || []).includes(x) ? "checked" : ""}> ${x}</label>`).join("")}</div>
  </div>
  <div class="card"><div class="hd"><h2>Publishing schedule</h2><div class="r"><button class="btn sm" onclick="addSlot()">＋ Slot</button></div></div>
    <div id="slots">${(s.slots || []).map((sl, i) => slotRow(sl, i, fm)).join("")}</div>
    <p class="small dim">Example times only — the analytics page shows which hours actually perform for your audience.</p></div>
  <div class="card"><div class="hd"><h2>Voice</h2></div>
    <div class="grid g3"><div class="field"><label>Provider</label><select id="vProv">${["auto", "kokoro", "elevenlabs", "openai", "espeak"].map((x) => `<option ${s.voice.provider === x ? "selected" : ""}>${x}</option>`).join("")}</select></div>
    <div class="field"><label>Style</label><select id="vStyle">${["energetic", "calm", "dramatic", "funny"].map((x) => `<option ${s.voice.style === x ? "selected" : ""}>${x}</option>`).join("")}</select></div>
    <div class="field"><label>Language</label><input id="vLang" value="${esc(s.voice.language)}"></div></div>
    <p class="small dim">Only licensed stock voices are used. Voice cloning is intentionally not built in — use voices you own or have consent for.</p></div>
  <div class="card"><div class="hd"><h2>Publishing defaults</h2></div>
    <div class="grid g2"><div class="field"><label>Method</label><select id="pMethod"><option value="direct" ${s.publish.method === "direct" ? "selected" : ""}>Direct Post (video.publish)</option><option value="inbox" ${s.publish.method === "inbox" ? "selected" : ""}>Send to TikTok drafts (video.upload)</option></select></div>
    <div class="field"><label>Default privacy (autonomous mode)</label><select id="pPriv">${["", "PUBLIC_TO_EVERYONE", "MUTUAL_FOLLOW_FRIENDS", "FOLLOWER_OF_CREATOR", "SELF_ONLY"].map((x) => `<option value="${x}" ${s.publish.privacy_level === x ? "selected" : ""}>${x || "— ask each time —"}</option>`).join("")}</select></div></div>
    ${[["disable_comment", "Disable comments"], ["disable_duet", "Disable duets"], ["disable_stitch", "Disable stitches"], ["is_aigc", "Label as AI-generated content"]].map(([k, l]) => `<label style="display:flex;gap:8px;align-items:center;margin-bottom:8px"><input type="checkbox" id="p_${k}" ${s.publish[k] ? "checked" : ""}> ${l}</label>`).join("")}
    <div class="grid g3"><div class="field"><label>Min length (s)</label><input id="qMin" type="number" value="${s.qa.min_duration}"></div><div class="field"><label>Max length (s)</label><input id="qMax" type="number" value="${s.qa.max_duration}"></div><div class="field"><label>Target loudness (LUFS)</label><input id="qLufs" type="number" step="0.5" value="${s.qa.target_lufs}"></div></div>
  </div></div>`;
};
const slotRow = (sl, i, fm) => `<div class="row slot" style="margin-bottom:8px"><input type="time" class="slT" value="${esc(sl.time)}" style="width:120px"><input class="slL" value="${esc(sl.label)}" placeholder="Label">
  <select class="slF">${fm.map((f) => `<option value="${f.id}" ${f.id === sl.format ? "selected" : ""}>${esc(f.label)}</option>`).join("")}</select><button class="btn sm ghost" onclick="this.parentElement.remove()">✕</button></div>`;
window.addSlot = () => $("#slots").insertAdjacentHTML("beforeend", slotRow({ time: "12:00", label: "New slot", format: "facts" }, 0, S.meta.formats));
window.saveSettings = () => {
  const slots = [...document.querySelectorAll("#slots .slot")].map((r) => ({ time: $(".slT", r).value, label: $(".slL", r).value, format: $(".slF", r).value }));
  const pub = { method: $("#pMethod").value, privacy_level: $("#pPriv").value };
  ["disable_comment", "disable_duet", "disable_stitch", "is_aigc"].forEach((k) => (pub[k] = $("#p_" + k).checked));
  act(() => put("/api/settings", { mode: $("#sMode").value, daily_volume: +$("#sVol").value, timezone: $("#sTz").value.trim(),
    niches: $("#sNiches").value.split(",").map((x) => x.trim()).filter(Boolean), slots,
    trend_sources: [...document.querySelectorAll(".sSrc:checked")].map((x) => x.value),
    voice: { provider: $("#vProv").value, style: $("#vStyle").value, language: $("#vLang").value.trim() || "en" }, publish: pub,
    qa: { min_duration: +$("#qMin").value, max_duration: +$("#qMax").value, target_lufs: +$("#qLufs").value } }), "Settings saved");
};

VIEWS.integrations = async () => {
  const [i, accts] = await Promise.all([api("/api/integrations"), api("/api/accounts")]);
  header("API Integrations", "Secrets live in environment variables (or a local .env), never in the database or the browser.");
  const q = new URLSearchParams(location.hash.split("?")[1] || "");
  if (q.get("connected")) toast("TikTok account connected", "ok");
  if (q.get("error")) toast("TikTok connection failed: " + q.get("error"), "err");
  const row = (name, ok, body) => `<div class="card"><div class="hd"><h2>${name}</h2><div class="r">${ok ? pill("ok") : '<span class="pill warn">Not configured</span>'}</div></div>${body}</div>`;
  return `<div class="grid g2">
  ${row("TikTok (Login Kit + Content Posting API)", i.tiktok.configured && i.tiktok.secret_key_set, `
    <ol class="small muted" style="padding-left:18px;line-height:1.7">
      <li>Create an app at <a href="https://developers.tiktok.com" target="_blank" rel="noopener">developers.tiktok.com</a>, add <b>Login Kit</b> and <b>Content Posting API</b> (enable Direct Post), and request scopes <code>user.info.basic</code>, <code>user.info.stats</code>, <code>video.publish</code>, <code>video.upload</code>, <code>video.list</code>.</li>
      <li>Set the redirect URI to <code>${esc(i.tiktok.redirect_uri)}</code> (must be HTTPS in production).</li>
      <li>Set <code>TIKTOK_CLIENT_KEY</code>, <code>TIKTOK_CLIENT_SECRET</code>, <code>TIKTOK_REDIRECT_URI</code> and <code>STUDIO_SECRET_KEY</code> (run <code>studio keygen</code>), then restart.</li>
      <li>Until TikTok audits your app, Direct Posts are restricted to <b>private (SELF_ONLY)</b> visibility — that's a TikTok rule, not a studio limit.</li></ol>
    <table>${accts.map((a) => `<tr><td><b>${esc(a.name)}</b><div class="small dim">${esc(a.handle || "")}${a.connected ? ` · token ${ago(a.expires_at)}` : ""}</div></td>
      <td>${a.connected ? pill("ok") : '<span class="pill">Not connected</span>'}</td>
      <td style="text-align:right">${a.connected ? `<button class="btn sm danger" onclick="act(()=>post('/api/tiktok/${a.id}/disconnect'),'Disconnected')">Disconnect</button>` : `<button class="btn sm pri" ${i.tiktok.configured && i.tiktok.secret_key_set ? "" : "disabled"} onclick="connectTikTok(${a.id})">Connect TikTok</button>`}</td></tr>`).join("")}</table>
    <div class="row" style="margin-top:10px"><input id="newAcct" placeholder="Add another channel (multi-account)"><button class="btn sm" onclick="act(()=>post('/api/accounts',{name:$('#newAcct').value}),'Account added')">Add</button></div>`)}
  ${row("Claude — scripts, ideation, moderation", i.claude.configured, `<p class="small muted">Set <code>ANTHROPIC_API_KEY</code> (and optionally <code>STUDIO_LLM_MODEL</code>, default <code>${esc(i.claude.model)}</code>). Install with <code>pip install 'tiktok-studio[llm]'</code>. Without it the studio uses the ${esc(i.claude.fallback)} — fine for testing the pipeline, but limited to a built-in fact bank.</p>`)}
  ${row("ElevenLabs — natural voices with exact word timing", i.elevenlabs.configured, `<p class="small muted">Set <code>ELEVENLABS_API_KEY</code> and optionally <code>ELEVENLABS_VOICE_ID</code> (a stock or library voice you're licensed to use).</p>`)}
  ${row("OpenAI — voices & AI backgrounds", i.openai.configured, `<p class="small muted">Set <code>OPENAI_API_KEY</code>. Add <code>STUDIO_IMAGE_PROVIDER=openai</code> to generate illustrated backgrounds for scenes that ask for one (≈$0.06 each, tracked in costs). ${i.openai.images_enabled ? pill("ok") : ""}</p>`)}
  ${row("Local engines", i.ffmpeg.configured && i.espeak.configured, `<p class="small muted">FFmpeg ${i.ffmpeg.configured ? "✓" : "✗ (required)"} · espeak-ng ${i.espeak.configured ? "✓" : "✗ — <code>apt install espeak-ng</code>"}. Rendering, music, SFX, captions and QA all run locally at no cost.</p>`)}
  ${row("Dashboard protection", i.admin_token.configured, `<p class="small muted">Set <code>STUDIO_ADMIN_TOKEN</code> before exposing the dashboard beyond localhost. The browser asks for it once.</p>`)}
  </div>`;
};
window.connectTikTok = async (id) => { try { const r = await api(`/api/tiktok/connect?account_id=${id}`); location.href = r.url; } catch (e) { toast(e.message, "err"); } };

// ---------------------------------------------------------------- project modal
window.openProject = async (id, tab = "preview") => { S.modal = { id, tab }; await renderModal(); };
function closeModal() { S.modal = null; $("#modal")?.remove(); }
window.closeModal = closeModal;
async function renderModal(soft = false) {
  if (!S.modal) return;
  const p = await api(`/api/projects/${S.modal.id}`); S.modal.p = p;
  const busy = ["producing", "queued"].includes(p.status);
  const stages = S.meta.stages.filter((s) => s !== "done");
  const idx = S.meta.stages.indexOf(p.stage);
  const tabs = [["preview", "Preview"], ["script", "Script"], ["storyboard", "Storyboard"], ["qa", "Quality"], ["stories", `Stories (${p.stories.length})`], ["publish", "Publishing"], ["log", "Agent log"]];
  const body = MTAB[S.modal.tab](p);
  const html = `<div class="modal"><div class="mh"><div class="grow"><div class="row wrap">${pill(p.status)}<span class="small muted">${esc(p.format)} · #${p.id}${p.slot_at ? " · slot " + fmtTime(p.slot_at) : ""}</span></div><h2 style="margin-top:6px">${esc(p.title)}</h2></div>
    ${p.status === "awaiting_approval" ? `<button class="btn danger" onclick="rejectP(${p.id})">Reject</button><button class="btn ok" onclick="approveP(${p.id})">Approve & schedule</button>` : ""}
    ${["failed", "qa_failed", "publish_failed"].includes(p.status) ? `<button class="btn" onclick="act(()=>post('/api/projects/${p.id}/rerun',{}),'Re-running')">Retry from ${esc(p.stage)}</button>` : ""}
    <button class="btn ghost" onclick="closeModal()">✕</button></div>
    <div class="mb"><div class="stepper" style="margin-bottom:18px">${stages.map((s, i) => `<div class="step ${i < idx || p.stage === "done" ? "done" : i === idx && busy ? "cur" : ""}"><i></i>${s}</div>`).join("")}</div>
    ${p.error ? `<div class="card" style="border-color:var(--err);margin-bottom:14px"><b style="color:var(--err)">Problem:</b> ${esc(p.error)}</div>` : ""}
    <div class="tabs">${tabs.map(([k, l]) => `<button class="${S.modal.tab === k ? "on" : ""}" onclick="S.modal.tab='${k}';renderModal()">${l}</button>`).join("")}</div>
    <div id="mbody">${body}</div></div></div>`;
  let el = $("#modal");
  if (!el) { el = document.createElement("div"); el.id = "modal"; el.className = "modal-bg"; el.onclick = (e) => e.target === el && closeModal(); document.body.appendChild(el); }
  if (soft && ["script"].includes(S.modal.tab)) return; // don't clobber edits
  const playing = el.querySelector("video") && !el.querySelector("video").paused;
  if (soft && playing) return;
  el.innerHTML = html;
}
const MTAB = {
  preview: (p) => `<div class="grid g-side"><div style="max-width:360px;margin:0 auto;width:100%"><div class="phone">${p.video_url ? `<video class="player" src="${media(p.video_url)}" controls playsinline poster="${media(p.thumb_url)}"></video>`
      : `<div class="player" style="display:grid;place-items:center"><div class="stack" style="align-items:center"><div class="spinner"></div><div class="small muted">${esc(p.stage)} · ${Math.round(p.progress * 100)}%</div></div></div>`}</div></div>
    <div class="stack"><div class="card"><h3>Caption</h3><p>${esc(p.caption)}</p><p class="muted">${(p.hashtags || []).map((h) => "#" + esc(h)).join(" ")}</p></div>
      ${p.script ? `<div class="card"><h3>Hook</h3><p class="b" style="font-size:16px">“${esc(p.script.hook)}”</p><div class="small muted">${p.script.scenes.length} scenes · music: ${esc(p.script.music_mood)} · characters: ${esc((p.storyboard?.characters || []).map((c) => c.name).join(", "))}</div></div>` : ""}
      ${p.video_url ? `<div class="row wrap"><a class="btn" href="${media(p.video_url)}" download>⬇ Video</a><a class="btn" href="${media(p.srt_url)}" download>⬇ Subtitles (.srt)</a><a class="btn" href="${media(p.thumb_url)}" download>⬇ Thumbnail</a></div>` : ""}
      ${p.cost ? `<div class="card"><h3>Cost</h3><p><b>${money(p.cost.total)}</b> <span class="small muted">${Object.entries(p.cost.by_category).map(([k, v]) => `${esc(k)} ${money(v.cost)}`).join(" · ")} · ${num(p.cost.tokens)} tokens · ${Math.round(p.cost.compute_seconds)}s compute</span></p></div>` : ""}
      ${p.qa && p.qa.checks ? `<div class="card"><h3>QA</h3><p>${p.qa.passed ? pill("ok") : pill("qa_failed")} ${p.qa.checks.filter((c) => c.ok).length}/${p.qa.checks.length} checks passed${p.qa.warnings.length ? ` · ${p.qa.warnings.length} warnings` : ""}</p></div>` : ""}</div></div>`,
  script: (p) => !p.script ? '<div class="empty">Script not written yet.</div>' : `<p class="small muted">Edit narration, on-screen text or direction. Saving re-runs voice, animation, edit, QA and Stories.</p>
    <div class="grid g2"><div class="field"><label>Title</label><input id="sTitle" value="${esc(p.script.title)}"></div><div class="field"><label>Caption</label><input id="sCap" value="${esc(p.script.caption)}" maxlength="150"></div></div>
    <div class="field"><label>Hashtags (space separated)</label><input id="sTags" value="${esc(p.script.hashtags.join(" "))}"></div>
    ${p.script.scenes.map((s, i) => { const thumb = p.storyboard?.scenes?.[i]?.thumb_url;
      return `<div class="scene" data-i="${i}">${thumb ? `<img src="${media(thumb)}">` : '<div></div>'}<div><div class="row"><b>Scene ${i + 1}</b><span class="small dim">${esc(s.speaker || "narrator")}</span></div>
      <div class="field" style="margin:6px 0"><textarea class="scN" rows="2">${esc(s.narration)}</textarea></div><input class="scT" value="${esc(s.on_screen_text)}" placeholder="On-screen text">
      <div class="opts">${[["layout", "layouts"], ["expression", "expressions"], ["action", "actions"], ["camera", "cameras"], ["environment", "environments"], ["effect", "effects"], ["transition", "transitions"]].map(([k, m]) =>
        `<select class="sc_${k}" title="${k}">${S.meta[m].map((o) => `<option ${o === s[k] ? "selected" : ""}>${o}</option>`).join("")}</select>`).join("")}</div></div></div>`; }).join("")}
    <button class="btn pri" onclick="saveScript(${p.id})">Save & re-render</button>`,
  storyboard: (p) => p.storyboard ? board(p.storyboard) : '<div class="empty">No storyboard yet.</div>',
  qa: (p) => !p.qa || !p.qa.checks ? '<div class="empty">QA has not run yet.</div>' : `${p.qa.checks.map((c) => `<div class="check"><div class="ic ${c.ok ? "ok" : c.blocking ? "no" : "w"}">${c.ok ? "✓" : c.blocking ? "✕" : "!"}</div><div class="grow"><b>${esc(c.name)}</b>${c.blocking ? "" : ' <span class="small dim">(advisory)</span>'}<div class="small muted">${esc(c.detail)}</div></div></div>`).join("")}
    ${p.qa.warnings.map((w) => `<div class="check"><div class="ic w">!</div><div class="small">${esc(w)}</div></div>`).join("")}
    <h3 style="margin:18px 0 8px">Asset licences</h3>${(p.assets || []).map((a) => `<div class="small" style="margin-bottom:4px"><b>${esc(a.kind)}</b> (${esc(a.provider)}): <span class="muted">${esc(a.license)}</span></div>`).join("")}`,
  stories: (p) => p.stories.length ? `<div class="vids">${p.stories.map(storyCard).join("")}</div>` : '<div class="empty">Stories are generated after QA.</div>',
  publish: (p) => `${p.publications.length ? `<table><tr><th>When</th><th>Method</th><th>Privacy</th><th>Status</th><th>TikTok IDs</th></tr>${p.publications.map((u) => `<tr><td>${fmtTime(u.scheduled_for)}</td><td>${esc(u.method)}</td><td>${esc(u.privacy_level || "—")}</td><td>${pill(u.status)}${u.error ? `<div class="small" style="color:var(--err)">${esc(u.error)}</div>` : ""}</td><td class="mono small">${esc(u.publish_id || "")}${u.post_id ? "<br>post " + esc(u.post_id) : ""}</td></tr>`).join("")}</table>` : '<div class="empty">Not scheduled yet.</div>'}`,
  log: (p) => `<div class="log">${p.runs.map((r) => `<div class="e ${r.status === "error" ? "error" : ""}"><span class="dim small">${ago(r.started_at)}</span><span class="small b">${esc(r.agent)}</span><span class="m small">${esc(r.status === "error" ? r.error : r.summary)}${r.finished_at ? ` <span class="dim">(${(r.finished_at - r.started_at).toFixed(1)}s)</span>` : ""}</span></div>`).join("")}</div>`,
};
window.saveScript = (id) => {
  const s = JSON.parse(JSON.stringify(S.modal.p.script));
  s.title = $("#sTitle").value; s.caption = $("#sCap").value; s.hashtags = $("#sTags").value.split(/\s+/).map((x) => x.replace(/^#/, "")).filter(Boolean);
  document.querySelectorAll(".scene").forEach((el) => { const sc = s.scenes[+el.dataset.i]; sc.narration = $(".scN", el).value; sc.on_screen_text = $(".scT", el).value;
    ["layout", "expression", "action", "camera", "environment", "effect", "transition"].forEach((k) => (sc[k] = $(".sc_" + k, el).value)); });
  act(() => put(`/api/projects/${id}/script`, s), "Script saved — re-rendering").then(() => { S.modal.tab = "preview"; renderModal(); });
};
window.rejectP = (id) => { const r = prompt("Reason (optional) — helps the strategist avoid similar concepts:"); if (r === null) return;
  act(() => post(`/api/projects/${id}/reject`, { reason: r }), "Rejected").then(closeModal); };
window.approveP = async (id) => {
  const p = S.modal.p; const s = await api("/api/settings"); const accts = await api("/api/accounts");
  const acct = accts.find((a) => a.id === p.account_id) || accts[0];
  let info = null, err = "";
  if (acct.connected && s.publish.method === "direct") { try { info = await api(`/api/tiktok/${acct.id}/creator_info`); } catch (e) { err = e.message; } }
  const when = p.slot_at && p.slot_at > Date.now() / 1000 ? p.slot_at : Date.now() / 1000 + 300;
  const local = new Date(when * 1000 - new Date().getTimezoneOffset() * 60000).toISOString().slice(0, 16);
  $("#mbody").innerHTML = `<div class="card" style="max-width:620px">
    <h2 style="margin-bottom:12px">Approve & schedule</h2>
    ${!acct.connected ? `<p class="muted">This channel isn't connected to TikTok yet. Approving marks the video ready; connect TikTok under Integrations to publish it, or download it from Preview.</p>` : ""}
    ${info ? `<p class="small muted">Posting as <b>${esc(info.creator_nickname || info.creator_username)}</b> (@${esc(info.creator_username)}) · max ${esc(info.max_video_post_duration_sec)}s</p>` : ""}${err ? `<p class="small" style="color:var(--err)">${esc(err)}</p>` : ""}
    ${acct.connected && s.publish.method === "direct" ? `<div class="field"><label>Who can view this video? (required)</label><select id="apPriv"><option value="">— choose —</option>${(info?.privacy_level_options || []).map((o) => `<option>${esc(o)}</option>`).join("")}</select></div>` : ""}
    ${acct.connected && s.publish.method === "inbox" ? `<p class="small muted">Method: send to TikTok drafts — you'll finish posting in the TikTok app.</p>` : ""}
    <div class="field"><label>Publish at</label><input type="datetime-local" id="apWhen" value="${local}"></div>
    <p class="small dim">AI-generated content label: ${s.publish.is_aigc ? "on" : "off"} · comments ${s.publish.disable_comment ? "off" : "on"} · duet ${s.publish.disable_duet ? "off" : "on"} · stitch ${s.publish.disable_stitch ? "off" : "on"}. By posting you agree to TikTok's Music Usage Confirmation.</p>
    <div class="row"><button class="btn" onclick="renderModal()">Back</button><button class="btn ok" onclick="confirmApprove(${id})">Approve</button></div></div>`;
};
window.confirmApprove = (id) => {
  const priv = $("#apPriv") ? $("#apPriv").value : "";
  if ($("#apPriv") && !priv) return toast("Choose who can view the video", "err");
  act(() => post(`/api/projects/${id}/approve`, { privacy_level: priv, when: new Date($("#apWhen").value).getTime() / 1000 }), "Approved").then(() => renderModal());
};

// ---------------------------------------------------------------- router
async function refresh(soft = false) {
  try {
    if (!S.meta) S.meta = await api("/api/meta");
    const html = await VIEWS[S.page]();
    if (soft && (S.page === "settings" || document.activeElement?.closest?.("#view input,#view select,#view textarea"))) return;
    $("#view").innerHTML = html;
    if (S.page !== "overview") { api("/api/overview").then((o) => { autoFoot(o); nav(o.awaiting_approval); }).catch(() => {}); }
    if (S.modal && !soft) renderModal(true);
  } catch (e) { if (e.message !== "Unauthorized") $("#view").innerHTML = `<div class="card empty">Couldn't load: ${esc(e.message)}</div>`; }
}
function route() {
  const page = (location.hash.slice(1).split("?")[0]) || "overview";
  S.page = VIEWS[page] ? page : "overview"; $("#side").classList.remove("open"); nav(); refresh();
}
window.addEventListener("hashchange", route);
setInterval(() => { if (document.hidden) return; if (S.page !== "settings" && S.page !== "animation") refresh(true); if (S.modal && ["producing", "queued", "scheduled", "publishing"].includes(S.modal.p?.status)) renderModal(true); }, 4000);
document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeModal(); });
route();
