import {
  PIDS, buildReport, cleanResponse, convert, decodePid, decodeReadiness, decodeVin, describeDtc, dtcCode,
  parseDtcs, parseMode09Strings, parseSupported, parseVin, readinessVerdict, responseBytes,
} from "./logic.js";
import { demoTransport } from "./demo.js";

// ---------- Bluetooth LE transport ----------
// Veepeak BLE adapters use service FFF0 (notify FFF1, write FFF2); many ELM327 clones use FFE0/FFE1.
const SERVICES = [0xfff0, 0xffe0, 0x18f0, "e7810a71-73ae-499d-8c15-faa9aef0c3f2"];

async function bleTransport() {
  const device = await navigator.bluetooth.requestDevice({ acceptAllDevices: true, optionalServices: SERVICES });
  const server = await device.gatt.connect();
  let write = null, notify = null;
  for (const svc of await server.getPrimaryServices()) {
    let chars;
    try { chars = await svc.getCharacteristics(); } catch { continue; }
    const w = chars.find((c) => c.properties.write || c.properties.writeWithoutResponse);
    const n = chars.find((c) => c.properties.notify || c.properties.indicate);
    if (w && n) { write = w; notify = n; break; }
  }
  if (!write) {
    server.disconnect();
    throw new Error("This device has no serial service. Pick your OBD adapter (often named VEEPEAK or OBDII).");
  }
  const t = {
    name: device.name || "OBD adapter",
    onData: () => {},
    onClose: () => {},
    async write(text) {
      const bytes = new TextEncoder().encode(text);
      for (let i = 0; i < bytes.length; i += 20) {
        const chunk = bytes.slice(i, i + 20);
        if (write.properties.writeWithoutResponse) await write.writeValueWithoutResponse(chunk);
        else await write.writeValue(chunk);
      }
    },
    async disconnect() { if (device.gatt.connected) device.gatt.disconnect(); },
  };
  const decoder = new TextDecoder();
  notify.addEventListener("characteristicvaluechanged", (e) => t.onData(decoder.decode(e.target.value)));
  await notify.startNotifications();
  device.addEventListener("gattserverdisconnected", () => t.onClose());
  return t;
}

// ---------- ELM327 command queue: one command at a time, reply ends at the ">" prompt ----------
class Elm {
  constructor(transport) {
    this.t = transport;
    this.buf = "";
    this.pending = null;
    this.chain = Promise.resolve();
    transport.onData = (s) => {
      this.buf += s;
      if (this.pending && this.buf.includes(">")) {
        const p = this.pending, out = this.buf;
        this.pending = null;
        this.buf = "";
        clearTimeout(p.timer);
        p.resolve(out);
      }
    };
  }
  send(cmd, ms = 4000) {
    const run = () => new Promise((resolve, reject) => {
      if (this.closed) return reject(new Error("Adapter disconnected"));
      this.buf = "";
      const timer = setTimeout(() => { this.pending = null; reject(new Error(`No reply to ${cmd}`)); }, ms);
      this.pending = { resolve, reject, timer };
      this.t.write(`${cmd}\r`).catch((e) => { clearTimeout(timer); this.pending = null; reject(e); });
    });
    const p = this.chain.then(run, run);
    this.chain = p.catch(() => {});
    return p;
  }
  close() {
    this.closed = true;
    if (this.pending) { clearTimeout(this.pending.timer); this.pending.reject(new Error("Adapter disconnected")); this.pending = null; }
  }
}

// ---------- state ----------
const S = {
  elm: null, transport: null, busy: false,
  units: localStorage.getItem("carscan-units") || "us",
  supported: [], vin: null, vinInfo: null, ecuName: null, calIds: [], protocol: null, voltage: null, adapter: null,
  dtcs: null, readiness: null, freeze: null,
  pinned: JSON.parse(localStorage.getItem("carscan-pinned") || "[12,13,5,66]"),
  history: {}, values: {}, view: "home", polling: false,
};

const $ = (sel) => document.querySelector(sel);
function h(tag, attrs = {}, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (v === true) el.setAttribute(k, "");
    else if (v !== false && v != null) el.setAttribute(k, v);
  }
  for (const k of kids.flat()) if (k != null && k !== false) el.append(k instanceof Node ? k : String(k));
  return el;
}

function toast(msg, kind = "") {
  const el = $("#toast");
  el.textContent = msg;
  el.className = `toast show ${kind}`;
  clearTimeout(toast.t);
  toast.t = setTimeout(() => { el.className = "toast"; }, 4000);
}

// ---------- connecting ----------
async function connect(demo = false) {
  if (S.busy) return;
  if (!demo && !navigator.bluetooth) {
    toast("This browser can't use Bluetooth. Open the app in Chrome on Android or a computer.", "bad");
    return;
  }
  S.busy = true;
  show("home");
  renderStatus("Connecting…");
  try {
    const t = demo ? demoTransport() : await bleTransport();
    t.name = t.name || "Demo car";
    S.transport = t;
    S.elm = new Elm(t);
    t.onClose = () => onDisconnected("Adapter disconnected");
    renderStatus("Starting adapter…");
    S.adapter = cleanText(await S.elm.send("ATZ", 8000));
    for (const c of ["ATE0", "ATL0", "ATH0", "ATSP0"]) await S.elm.send(c);
    renderStatus("Talking to the car…");
    // First request makes the adapter search for the car's protocol, which can take a while.
    const first = await S.elm.send("0100", 20000);
    if (!responseBytes(first, 1, 0x00)) throw new Error("The car didn't answer. Turn the ignition on and try again.");
    S.supported = parseSupported(0x00, responseBytes(first, 1, 0x00));
    for (let base = 0x20; S.supported.includes(base) && base < 0xe0; base += 0x20) {
      const b = responseBytes(await S.elm.send(`01${hex(base)}`), 1, base);
      if (!b) break;
      S.supported.push(...parseSupported(base, b));
    }
    S.protocol = cleanText(await S.elm.send("ATDP")).replace(/^AUTO,\s*/, "");
    await readVoltage();
    await readVehicleInfo();
    await readReadiness();
    S.busy = false;
    show("home");
  } catch (e) {
    S.busy = false;
    const msg = e.name === "NotFoundError" ? "No adapter picked" : e.message;
    await disconnect(true);
    toast(msg, "bad");
  }
}

async function disconnect(silent) {
  stopPolling();
  if (S.elm) S.elm.close();
  if (S.transport) await S.transport.disconnect().catch(() => {});
  Object.assign(S, { elm: null, transport: null, supported: [], vin: null, vinInfo: null, ecuName: null, calIds: [],
    protocol: null, voltage: null, adapter: null, dtcs: null, readiness: null, freeze: null, history: {}, values: {} });
  if (!silent) toast("Disconnected");
  show("home");
}

function onDisconnected(msg) {
  if (!S.elm) return;
  disconnect(true);
  toast(msg, "bad");
}

const hex = (n) => n.toString(16).toUpperCase().padStart(2, "0");
const cleanText = (raw) => String(raw).replace(/>/g, "").split(/[\r\n]+/).map((s) => s.trim()).filter(Boolean).join(" ");

async function readVoltage() {
  const v = cleanText(await S.elm.send("ATRV"));
  S.voltage = /\d/.test(v) ? v : null;
}

async function readVehicleInfo() {
  const vinRaw = await S.elm.send("0902", 6000);
  S.vin = parseVin(vinRaw);
  S.vinInfo = S.vin ? decodeVin(S.vin) : null;
  S.calIds = parseMode09Strings(await S.elm.send("0904", 6000), 0x04);
  S.ecuName = parseMode09Strings(await S.elm.send("090A", 6000), 0x0a).join(" ") || null;
}

async function readReadiness() {
  S.readiness = decodeReadiness(responseBytes(await S.elm.send("0101"), 1, 0x01));
}

async function scanCodes() {
  const dtcs = {};
  dtcs.stored = parseDtcs(await S.elm.send("03", 8000), 3);
  dtcs.pending = parseDtcs(await S.elm.send("07", 8000), 7);
  dtcs.permanent = parseDtcs(await S.elm.send("0A", 8000), 0x0a);
  S.dtcs = dtcs;
  await readReadiness();
}

async function clearCodes() {
  const ok = confirm(
    "Clear trouble codes?\n\nThis turns off the check-engine light and also erases freeze frame data and "
    + "resets the readiness monitors, so the car may not pass inspection until it has been driven for a while.\n\n"
    + "Engine off, ignition on.",
  );
  if (!ok) return;
  const r = cleanResponse(await S.elm.send("04", 10000));
  if (!r.some((l) => l.startsWith("44"))) { toast("The car refused to clear codes. Turn the engine off, ignition on.", "bad"); return; }
  toast("Codes cleared", "good");
  await scanCodes();
}

const FREEZE_PIDS = [0x04, 0x05, 0x06, 0x07, 0x08, 0x09, 0x0a, 0x0b, 0x0c, 0x0d, 0x0e, 0x0f, 0x10, 0x11, 0x42];

async function readFreeze() {
  const cause = responseBytes(await S.elm.send("020200"), 2, 0x02);
  const code = cause && (cause[0] || cause[1]) ? dtcCode(cause[0], cause[1]) : null;
  const rows = [];
  if (code) {
    for (const pid of FREEZE_PIDS.filter((p) => S.supported.includes(p))) {
      const b = responseBytes(await S.elm.send(`02${hex(pid)}00`), 2, pid);
      const v = b && decodePid(pid, b);
      if (v != null) rows.push({ pid, value: v });
    }
  }
  S.freeze = { code, rows };
}

// ---------- live data polling ----------
async function startPolling() {
  if (S.polling) return;
  S.polling = true;
  const others = livePids().filter((p) => !S.pinned.includes(p));
  let rr = 0;
  while (S.polling && S.elm && S.view === "live") {
    const batch = S.pinned.filter((p) => S.supported.includes(p));
    for (let i = 0; i < 3 && others.length; i++) batch.push(others[rr++ % others.length]);
    for (const pid of batch) {
      if (!S.polling) break;
      try {
        const v = decodePid(pid, responseBytes(await S.elm.send(`01${hex(pid)}`, 3000), 1, pid));
        if (v == null) continue;
        S.values[pid] = v;
        const hist = (S.history[pid] ||= []);
        hist.push(v);
        if (hist.length > 120) hist.shift();
      } catch (e) {
        if (!S.elm) break;
      }
    }
    updateLive();
    await new Promise((r) => setTimeout(r, 150));
  }
  S.polling = false;
}
function stopPolling() { S.polling = false; }
const livePids = () => S.supported.filter((p) => PIDS[p]);

function fmt(pid, raw) {
  const { value, unit } = convert(raw, PIDS[pid].unit, S.units);
  const whole = ["rpm", "s", "min", "km", "mi", "km/h", "mph", ""];
  const digits = Math.abs(value) >= 100 || whole.includes(unit) ? 0 : 1;
  return { text: value.toFixed(digits), unit };
}

// ---------- rendering ----------
const ICONS = {
  diagnose: '<path d="M4 15h3l2-6 4 12 2-6h5" />',
  live: '<path d="M4 19a8 8 0 1 1 16 0" /><path d="M12 19l4-6" /><circle cx="12" cy="19" r="1.2" />',
  freeze: '<path d="M12 3v18M4.5 7.5l15 9M19.5 7.5l-15 9" />',
  readiness: '<path d="M5 12l4 4 10-10" /><path d="M5 20h14" />',
  info: '<rect x="3" y="7" width="18" height="10" rx="2" /><path d="M7 11h6M7 14h3" />',
  report: '<path d="M7 3h7l4 4v14H7z" /><path d="M10 12h5M10 16h5" />',
};
const icon = (name) => {
  const s = h("span", { class: "ico", "aria-hidden": "true" });
  s.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${ICONS[name]}</svg>`;
  return s;
};

const TOOLS = [
  ["diagnose", "Diagnose", "Read and clear trouble codes"],
  ["live", "Live data", "Sensors and graphs"],
  ["freeze", "Freeze frame", "Snapshot when the light came on"],
  ["readiness", "Inspection readiness", "Emissions monitors"],
  ["info", "Vehicle info", "VIN, ECU and calibration"],
  ["report", "Health report", "Summary to save or share"],
];

function renderStatus(text) {
  const bar = $("#status");
  bar.replaceChildren();
  const mil = S.readiness ? S.readiness.mil : null;
  const lamp = h("span", { class: `lamp ${mil ? "on" : mil === false ? "off" : ""}`, title: "Check-engine light" });
  lamp.innerHTML = '<svg viewBox="0 0 32 24" aria-hidden="true"><path d="M5 9h3V6h6V4h6v2h3l3 4h3v7h-3v3H11l-3-3H5v-3H2V9h3z" fill="currentColor"/></svg>';
  const v = S.vinInfo;
  const title = text || (S.elm ? (v ? `${v.year || ""} ${v.maker}`.trim() : S.transport.name) : "Not connected");
  const sub = S.elm
    ? [mil == null ? "Check-engine light unknown" : mil ? "Check-engine light ON" : "Check-engine light off", S.voltage && `Battery ${S.voltage}`].filter(Boolean).join(", ")
    : text ? "" : "Plug the adapter in, turn the ignition on, then connect";
  bar.append(lamp, h("div", { class: "who" }, h("strong", {}, title), h("span", {}, sub)));
  if (S.elm && !text) bar.append(h("button", { class: "ghost small", onclick: () => disconnect() }, "Disconnect"));
}

function show(view) {
  if (view !== "live") stopPolling();
  S.view = view;
  renderStatus();
  const main = $("#main");
  main.replaceChildren();
  $("#back").hidden = view === "home";
  $("#title").textContent = view === "home" ? "CarScan" : TOOLS.find((t) => t[0] === view)[1];
  ({ home, diagnose, live, freeze, readiness, info, report })[view](main);
  main.focus({ preventScroll: true });
  window.scrollTo(0, 0);
}

function home(main) {
  if (!S.elm) {
    main.append(h("section", { class: "connect" },
      h("button", { class: "primary big", disabled: S.busy, onclick: () => connect(false) }, "Connect adapter"),
      h("button", { class: "ghost", disabled: S.busy, onclick: () => connect(true) }, "Try with a demo car"),
      h("p", { class: "muted" }, "Works in Chrome on Android or a computer with Bluetooth. iPhone browsers can't use Bluetooth."),
    ));
  }
  const grid = h("nav", { class: "tools", "aria-label": "Tools" });
  for (const [key, name, desc] of TOOLS) {
    grid.append(h("button", { class: "tool", disabled: !S.elm, onclick: () => show(key) },
      icon(key), h("strong", {}, name), h("span", {}, desc)));
  }
  main.append(grid);
}

async function task(main, fn, label) {
  const note = h("p", { class: "muted working" }, label);
  main.append(note);
  try { await fn(); } catch (e) { toast(e.message, "bad"); }
  note.remove();
}

function codeList(title, list, hint) {
  const sec = h("section", { class: "panel" }, h("h2", {}, title, h("span", { class: "count" }, String(list.length))));
  if (!list.length) sec.append(h("p", { class: "muted" }, hint));
  for (const c of list) sec.append(h("div", { class: "dtc" }, h("code", {}, c), h("span", {}, describeDtc(c))));
  return sec;
}

async function diagnose(main) {
  if (!S.dtcs) await task(main, scanCodes, "Reading codes…");
  if (S.view !== "diagnose" || !S.dtcs) return;
  const d = S.dtcs;
  const total = d.stored.length + d.pending.length + d.permanent.length;
  main.append(
    h("div", { class: `banner ${total ? "bad" : "good"}` }, total ? `${total} trouble code${total > 1 ? "s" : ""} found` : "No trouble codes"),
    codeList("Stored", d.stored, "None. These turn on the check-engine light."),
    codeList("Pending", d.pending, "None. Pending codes are faults seen once that aren't confirmed yet."),
    codeList("Permanent", d.permanent, "None. Permanent codes clear themselves after the car confirms the repair."),
    h("p", { class: "muted" }, "Only engine and emissions modules are read. ABS, airbag and body modules need a manufacturer tool."),
    h("div", { class: "actions" },
      h("button", { class: "ghost", onclick: async () => { S.dtcs = null; show("diagnose"); } }, "Scan again"),
      h("button", { class: "danger", disabled: !total, onclick: async () => { await clearCodes(); show("diagnose"); } }, "Clear codes")),
  );
}

function live(main) {
  const pids = livePids();
  if (!pids.length) { main.append(h("p", { class: "muted" }, "The car reported no live sensors.")); return; }
  main.append(h("p", { class: "muted" }, "Tap a sensor to graph it (up to 4)."));
  main.append(h("section", { id: "graphs", class: "graphs" }));
  const list = h("section", { class: "panel list", id: "pidlist" });
  for (const pid of pids) {
    list.append(h("button", {
      class: "row", "data-pid": pid, "aria-pressed": String(S.pinned.includes(pid)),
      onclick: () => togglePin(pid),
    }, h("span", {}, PIDS[pid].name), h("span", { class: "val" }, "–")));
  }
  main.append(list, h("div", { class: "actions" },
    h("button", { class: "ghost", onclick: () => setUnits(S.units === "us" ? "metric" : "us") },
      S.units === "us" ? "Show metric units" : "Show US units")));
  buildGraphs();
  startPolling();
}

function togglePin(pid) {
  const i = S.pinned.indexOf(pid);
  if (i >= 0) S.pinned.splice(i, 1);
  else { if (S.pinned.length >= 4) S.pinned.shift(); S.pinned.push(pid); }
  localStorage.setItem("carscan-pinned", JSON.stringify(S.pinned));
  for (const b of document.querySelectorAll("#pidlist .row")) b.setAttribute("aria-pressed", String(S.pinned.includes(Number(b.dataset.pid))));
  buildGraphs();
}

function setUnits(u) {
  S.units = u;
  localStorage.setItem("carscan-units", u);
  show(S.view);
}

function buildGraphs() {
  const box = $("#graphs");
  if (!box) return;
  box.replaceChildren();
  for (const pid of S.pinned.filter((p) => S.supported.includes(p) && PIDS[p])) {
    box.append(h("div", { class: "gauge", "data-pid": pid },
      h("div", { class: "glabel" }, PIDS[pid].name),
      h("div", { class: "gval" }, h("b", {}, "–"), h("small", {}, "")),
      h("canvas", { width: 600, height: 120, "aria-hidden": "true" })));
  }
  updateLive();
}

function updateLive() {
  for (const row of document.querySelectorAll("#pidlist .row")) {
    const pid = Number(row.dataset.pid);
    if (S.values[pid] != null) {
      const f = fmt(pid, S.values[pid]);
      row.querySelector(".val").textContent = `${f.text} ${f.unit}`;
    }
  }
  for (const g of document.querySelectorAll("#graphs .gauge")) {
    const pid = Number(g.dataset.pid);
    if (S.values[pid] == null) continue;
    const f = fmt(pid, S.values[pid]);
    g.querySelector("b").textContent = f.text;
    g.querySelector("small").textContent = f.unit;
    drawSpark(g.querySelector("canvas"), S.history[pid] || []);
  }
}

function drawSpark(cv, data) {
  const dpr = window.devicePixelRatio || 1;
  if (cv.width !== Math.round(cv.clientWidth * dpr)) { cv.width = Math.round(cv.clientWidth * dpr); cv.height = Math.round(cv.clientHeight * dpr); }
  const ctx = cv.getContext("2d");
  const { width: w, height: hgt } = cv;
  ctx.clearRect(0, 0, w, hgt);
  if (data.length < 2) return;
  let lo = Math.min(...data), hi = Math.max(...data);
  if (hi - lo < 1e-6) { lo -= 1; hi += 1; }
  const x = (i) => (i / 119) * w;
  const y = (v) => hgt - 6 - ((v - lo) / (hi - lo)) * (hgt - 12);
  const off = 120 - data.length;
  ctx.lineWidth = 2 * dpr;
  ctx.strokeStyle = getComputedStyle(document.documentElement).getPropertyValue("--amber").trim() || "#ffb547";
  ctx.beginPath();
  data.forEach((v, i) => (i ? ctx.lineTo(x(i + off), y(v)) : ctx.moveTo(x(i + off), y(v))));
  ctx.stroke();
}

async function freeze(main) {
  await task(main, readFreeze, "Reading freeze frame…");
  if (S.view !== "freeze" || !S.freeze) return;
  if (!S.freeze.code) {
    main.append(h("div", { class: "banner good" }, "No freeze frame stored"),
      h("p", { class: "muted" }, "The car saves a freeze frame when a fault turns the check-engine light on."));
    return;
  }
  const sec = h("section", { class: "panel" },
    h("h2", {}, "Saved when ", h("code", {}, S.freeze.code), " was set"),
    h("p", { class: "muted" }, describeDtc(S.freeze.code)));
  for (const r of S.freeze.rows) {
    const f = fmt(r.pid, r.value);
    sec.append(h("div", { class: "row static" }, h("span", {}, PIDS[r.pid].name), h("span", { class: "val" }, `${f.text} ${f.unit}`)));
  }
  main.append(sec);
}

const STATUS_TEXT = { ready: "Ready", incomplete: "Not ready", na: "Not supported" };

async function readiness(main) {
  await task(main, readReadiness, "Reading monitors…");
  if (S.view !== "readiness") return;
  const r = S.readiness;
  if (!r) { main.append(h("p", { class: "muted" }, "The car didn't report readiness.")); return; }
  const v = readinessVerdict(r, S.vinInfo && S.vinInfo.year);
  const cls = { pass: "good", fail: "bad", "not ready": "warn" }[v.verdict] || "";
  main.append(h("div", { class: `banner ${cls}` }, h("strong", {}, v.verdict === "pass" ? "Likely to pass" : v.verdict === "fail" ? "Will fail" : "Not ready yet"), h("span", {}, v.reason)));
  const sec = h("section", { class: "panel" },
    h("p", { class: "muted" }, `${r.ignition === "spark" ? "Gas" : "Diesel"} engine. Check-engine light ${r.mil ? "on" : "off"}, ${r.dtcCount} code${r.dtcCount === 1 ? "" : "s"} stored.`));
  for (const m of r.monitors) {
    sec.append(h("div", { class: "row static" }, h("span", {}, m.name), h("span", { class: `chip ${m.status}` }, STATUS_TEXT[m.status])));
  }
  main.append(sec, h("p", { class: "muted" }, "A guide only. Rules vary by state. Not-ready monitors usually finish after a few days of normal driving."));
}

function kv(label, value) {
  return h("div", { class: "row static" }, h("span", {}, label), h("span", { class: "val text" }, value || "Not reported"));
}

async function info(main) {
  await task(main, readVoltage, "Reading…");
  if (S.view !== "info") return;
  main.append(h("section", { class: "panel" },
    kv("VIN", S.vin),
    kv("Model year", S.vinInfo && S.vinInfo.year ? String(S.vinInfo.year) : null),
    kv("Make", S.vinInfo && S.vinInfo.maker),
    kv("ECU", S.ecuName),
    kv("Calibration ID", S.calIds.join(", ")),
    kv("Protocol", S.protocol),
    kv("Battery", S.voltage),
    kv("Adapter", S.adapter),
    kv("Supported sensors", String(livePids().length))));
}

async function report(main) {
  if (!S.dtcs) await task(main, scanCodes, "Scanning codes…");
  if (S.view !== "report") return;
  const text = buildReport({ ...S, time: new Date() });
  const name = `carscan-${S.vin || "report"}-${new Date().toISOString().slice(0, 10)}.txt`;
  const actions = h("div", { class: "actions" },
    h("button", { class: "primary", onclick: () => {
      const a = h("a", { href: URL.createObjectURL(new Blob([text], { type: "text/plain" })), download: name });
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 1000);
    } }, "Save report"));
  if (navigator.share) {
    actions.append(h("button", { class: "ghost", onclick: () => navigator.share({ title: "Car health report", text }).catch(() => {}) }, "Share report"));
  }
  main.append(h("pre", { class: "panel report" }, text), actions);
}

$("#back").addEventListener("click", () => show("home"));
show("home");

if ("serviceWorker" in navigator && location.protocol === "https:") navigator.serviceWorker.register("sw.js").catch(() => {});
