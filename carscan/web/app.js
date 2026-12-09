import {
  PIDS, buildReport, cleanResponse, convert, decodePid, decodeReadiness, decodeVin, describeDtc, dtcCode,
  parseDtcs, parseMode09Strings, parseSupported, parseVin, readinessVerdict, responseBytes, yearText,
} from "./logic.js";
import { MID_NAMES, parseMode06 } from "./mode06.js";
import { moduleName, parseUdsDtcs, parseUdsString, udsTargets } from "./uds.js";
import { analyzeBattery, economy, fuelFlowLph, perfStep, toCsv, tripStep } from "./drive.js";
import { demoTransport } from "./demo.js";
import { Elm } from "./elm.js";
import { bluetooth, canBluetooth, canWifi, isNative, plugin, wifi } from "./transports.js";

// ---------- state ----------
const store = {
  get: (k, d) => { try { return JSON.parse(localStorage.getItem(`carscan-${k}`)) ?? d; } catch { return d; } },
  set: (k, v) => {
    try { localStorage.setItem(`carscan-${k}`, JSON.stringify(v)); return true; } catch { return false; }
  },
};

const S = {
  elm: null, transport: null, busy: false,
  units: store.get("units", "us"),
  supported: [], vin: null, vinInfo: null, ecuName: null, calIds: [], protocol: null, protocolNum: null,
  voltage: null, adapter: null, dtcs: null, readiness: null, freeze: null, modules: null,
  pinned: store.get("pinned", [12, 13, 5, 66]),
  history: {}, values: {}, view: "home", pollGen: 0, recording: null, scanStop: false,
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

const hex = (n) => n.toString(16).toUpperCase().padStart(2, "0");
const hex3 = (n) => n.toString(16).toUpperCase();
const cleanText = (raw) => String(raw).replace(/>/g, "").split(/[\r\n]+/).map((s) => s.trim()).filter(Boolean).join(" ");
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const isCan = () => ["6", "7", "8", "9"].includes(S.protocolNum);
const isCan11 = () => ["6", "8"].includes(S.protocolNum);

// Save a text file: a download in the browser, the share sheet in the app.
async function saveFile(name, text, mime = "text/plain") {
  if (isNative()) {
    const Filesystem = plugin("Filesystem"), Share = plugin("Share");
    const { uri } = await Filesystem.writeFile({ path: name, data: text, directory: "CACHE", encoding: "utf8" });
    await Share.share({ title: name, url: uri }).catch(() => {});
    return;
  }
  const a = h("a", { href: URL.createObjectURL(new Blob([text], { type: mime })), download: name });
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}

// ---------- connecting ----------
async function connect(kind) {
  if (S.busy) return;
  S.busy = true;
  show("home");
  renderStatus("Connecting…");
  try {
    let t;
    if (kind === "demo") t = Object.assign(demoTransport(), { name: "Demo car" });
    else if (kind === "wifi") {
      const w = store.get("wifi", { host: "192.168.0.10", port: 35000 });
      t = await wifi(w.host, Number(w.port));
    } else t = await bluetooth();
    S.transport = t;
    S.elm = new Elm(t);
    t.onClose = () => onDisconnected("Adapter disconnected");
    renderStatus("Starting adapter…");
    S.adapter = cleanText(await send("ATZ", 8000));
    for (const c of ["ATE0", "ATL0", "ATH0", "ATST32", "ATSP0"]) await send(c); // ATST32: 200 ms reply window
    renderStatus("Talking to the car…");
    // First request makes the adapter search for the car's protocol, which can take a while.
    const first = await send("0100", 20000);
    if (!responseBytes(first, 1, 0x00)) throw new Error("The car didn't answer. Turn the ignition on and try again.");
    S.supported = parseSupported(0x00, responseBytes(first, 1, 0x00));
    for (let base = 0x20; S.supported.includes(base) && base < 0xe0; base += 0x20) {
      const b = responseBytes(await send(`01${hex(base)}`), 1, base);
      if (!b) break;
      S.supported.push(...parseSupported(base, b));
    }
    S.protocol = cleanText(await optional("ATDP")).replace(/^AUTO,\s*/, "") || null;
    S.protocolNum = cleanText(await optional("ATDPN")).replace(/^A/, "").slice(0, 1) || null;
    await readVoltage();
    await readVehicleInfo();
    S.readiness = decodeReadiness(responseBytes(await optional("0101"), 1, 0x01));
    S.busy = false;
    show("home");
  } catch (e) {
    S.busy = false;
    const msg = e.name === "NotFoundError" || /cancel/i.test(e.message || "") ? "No adapter picked" : e.message;
    await disconnect(true);
    toast(msg, "bad");
  }
}

async function disconnect(silent) {
  stopPolling();
  S.scanStop = true;
  if (S.elm) S.elm.close();
  if (S.transport) await S.transport.disconnect().catch(() => {});
  Object.assign(S, { elm: null, transport: null, supported: [], vin: null, vinInfo: null, ecuName: null, calIds: [],
    protocol: null, protocolNum: null, voltage: null, adapter: null, dtcs: null, readiness: null, freeze: null,
    modules: null, modulesPartial: false, trip: null, history: {}, values: {} });
  if (!silent) toast("Disconnected");
  show("home");
}

function onDisconnected(msg) {
  if (!S.elm) return;
  if (S.recording) stopRecording();
  disconnect(true);
  toast(msg, "bad");
}

// Every command outside the system scan goes through here. While a scan (or a module clear)
// has the adapter pointed at another module, commands wait until it is restored.
async function send(cmd, ms) {
  while (S.scanning) await S.scanning;
  if (!S.elm) throw new Error("Adapter disconnected");
  return S.elm.send(cmd, ms);
}

// Runs fn with the adapter to itself; restores normal OBD addressing afterwards.
async function exclusive(fn) {
  while (S.scanning) await S.scanning;
  const run = (async () => {
    try { return await fn(); } finally {
      if (S.elm) for (const c of ["ATSH7DF", "ATCRA", "ATST32"]) await S.elm.send(c).catch(() => {});
    }
  })();
  S.scanning = run.catch(() => {});
  try { return await run; } finally { S.scanning = null; }
}

// Optional reads: a car that doesn't answer one still gets a working session.
async function optional(cmd, ms = 6000) {
  try { return await send(cmd, ms); } catch (e) { if (!S.elm) throw e; return ""; }
}

async function readVoltage() {
  const v = cleanText(await optional("ATRV"));
  S.voltage = /\d/.test(v) ? v : null;
}

async function readVehicleInfo() {
  S.vin = parseVin(await optional("0902"));
  S.vinInfo = S.vin ? decodeVin(S.vin) : null;
  S.calIds = parseMode09Strings(await optional("0904"), 0x04);
  S.ecuName = parseMode09Strings(await optional("090A"), 0x0a).join(" ") || null;
}

async function readReadiness() {
  S.readiness = decodeReadiness(responseBytes(await send("0101"), 1, 0x01));
}

// ---------- scan history (per vehicle, newest first) ----------
function saveHistory(kind) {
  const list = store.get("history", []);
  list.unshift({
    time: Date.now(), kind, vin: S.vin, car: S.vinInfo ? `${yearText(S.vinInfo)} ${S.vinInfo.maker}` : S.transport?.name,
    codes: kind === "system"
      ? S.modules.reduce((n, m) => n + m.dtcs.length, 0)
      : S.dtcs.stored.length + S.dtcs.pending.length + S.dtcs.permanent.length,
    report: buildReport({ ...S, modules: kind === "system" ? S.modules : null, time: new Date() }),
  });
  // shortcut: keeps the newest 50 scans in localStorage; move to a database if people want more.
  const keep = list.slice(0, 50);
  while (keep.length > 1 && !store.set("history", keep)) keep.pop();
  if (keep.length === 1 && !store.set("history", keep)) toast("Storage is full, so this scan wasn't saved to history", "bad");
}

async function scanCodes() {
  const dtcs = {};
  dtcs.stored = parseDtcs(await send("03", 8000), 3);
  dtcs.pending = parseDtcs(await send("07", 8000), 7);
  dtcs.permanent = parseDtcs(await send("0A", 8000), 0x0a);
  S.dtcs = dtcs;
  await readReadiness();
  saveHistory("codes");
}

async function clearCodes() {
  const ok = confirm(
    "Clear trouble codes?\n\nThis turns off the check-engine light and also erases freeze frame data and "
    + "resets the readiness monitors, so the car may not pass inspection until it has been driven for a while.\n\n"
    + "Engine off, ignition on.",
  );
  if (!ok) return;
  let r;
  try { r = cleanResponse(await send("04", 10000)); } catch (e) {
    if (!S.elm) return;
    toast("No answer from the car, so the result is unknown. Scanning again.", "bad");
    await scanCodes().catch(() => {});
    return;
  }
  if (!r.some((l) => l.startsWith("44"))) { toast("The car refused to clear codes. Turn the engine off, ignition on.", "bad"); return; }
  toast("Codes cleared", "good");
  await scanCodes();
}

const FREEZE_PIDS = [0x04, 0x05, 0x06, 0x07, 0x08, 0x09, 0x0a, 0x0b, 0x0c, 0x0d, 0x0e, 0x0f, 0x10, 0x11, 0x42];

async function readFreeze() {
  const cause = responseBytes(await send("020200"), 2, 0x02);
  const code = cause && (cause[0] || cause[1]) ? dtcCode(cause[0], cause[1]) : null;
  const rows = [];
  if (code) {
    for (const pid of FREEZE_PIDS.filter((p) => S.supported.includes(p))) {
      const b = responseBytes(await send(`02${hex(pid)}00`), 2, pid);
      const v = b && decodePid(pid, b);
      if (v != null) rows.push({ pid, value: v });
    }
  }
  S.freeze = { code, rows };
}

// ---------- full system scan (UDS over CAN 11-bit) ----------
const NRC_TEXT = { 0x11: "doesn't support code reading", 0x12: "doesn't support code reading", 0x22: "busy or locked", 0x31: "rejected the request", 0x33: "locked (security)", 0x7f: "needs a manufacturer session" };

async function systemScan(onProgress) {
  const found = [];
  const targets = udsTargets(S.vin);
  S.scanStop = false;
  await exclusive(async () => {
    for (let i = 0; i < targets.length && !S.scanStop; i++) {
      const { tx, rx } = targets[i];
      onProgress(i + 1, targets.length, found.length);
      await S.elm.send(`ATSH${hex3(tx)}`);
      await S.elm.send(`ATCRA${hex3(rx)}`);
      const r = parseUdsDtcs(await S.elm.send("1902FF", 3000).catch((e) => { if (!S.elm) throw e; return ""; }));
      if (!r.present) continue;
      const sysName = parseUdsString(await S.elm.send("22F197", 3000).catch(() => ""), 0xf197);
      const known = moduleName(tx, S.vinInfo ? S.vinInfo.maker : "");
      found.push({ tx, rx, name: known.startsWith("Module") && sysName ? sysName : known, sysName, dtcs: r.dtcs, nrc: r.nrc });
    }
  });
  S.modules = found;
  S.modulesPartial = S.scanStop;
  if (!S.scanStop) saveHistory("system"); // a stopped scan isn't a full picture
  return found;
}

async function clearModule(m) {
  if (!confirm(`Clear codes in ${m.name}?\n\nEngine off, ignition on. Some warning lights only go out after a short drive.`)) return;
  let ok = false;
  try {
    await exclusive(async () => {
      await S.elm.send(`ATSH${hex3(m.tx)}`);
      await S.elm.send(`ATCRA${hex3(m.rx)}`);
      ok = cleanResponse(await S.elm.send("14FFFFFF", 8000)).some((l) => l.startsWith("54"));
      const again = parseUdsDtcs(await S.elm.send("1902FF", 3000));
      if (again.present) m.dtcs = again.dtcs;
    });
  } catch (e) {
    if (!S.elm) return;
  }
  toast(ok ? `${m.name} codes cleared` : `${m.name} didn't clear its codes`, ok ? "good" : "bad");
}

// ---------- polling ----------
// Polls pids in a loop until the view changes. onSample(values, t) runs after each pass.
async function poll(pidsFn, onSample, ms = 120) {
  const gen = ++S.pollGen;
  const view = S.view;
  const t0 = performance.now();
  while (gen === S.pollGen && S.elm && S.view === view) {
    const sample = {};
    for (const pid of pidsFn()) {
      if (gen !== S.pollGen) break;
      try {
        const v = decodePid(pid, responseBytes(await send(`01${hex(pid)}`, 3000), 1, pid));
        if (v == null) continue;
        sample[pid] = v;
        S.values[pid] = v;
        const hist = (S.history[pid] ||= []);
        hist.push(v);
        if (hist.length > 120) hist.shift();
      } catch {
        if (!S.elm) break;
      }
    }
    if (gen !== S.pollGen) break;
    onSample(sample, (performance.now() - t0) / 1000);
    await sleep(ms);
  }
}
function stopPolling() { S.pollGen++; }
const livePids = () => S.supported.filter((p) => PIDS[p]);

function fmt(pid, raw) {
  const { value, unit } = convert(raw, PIDS[pid].unit, S.units);
  const whole = ["rpm", "s", "min", "km", "mi", "km/h", "mph", ""];
  const digits = unit === "λ" ? 2 : Math.abs(value) >= 100 || whole.includes(unit) ? 0 : 1;
  return { text: value.toFixed(digits), unit };
}

// ---------- rendering ----------
const ICONS = {
  diagnose: '<path d="M4 15h3l2-6 4 12 2-6h5" />',
  system: '<rect x="3" y="4" width="7" height="7" rx="1.5" /><rect x="14" y="4" width="7" height="7" rx="1.5" /><rect x="3" y="14" width="7" height="7" rx="1.5" /><rect x="14" y="14" width="7" height="7" rx="1.5" />',
  live: '<path d="M4 19a8 8 0 1 1 16 0" /><path d="M12 19l4-6" /><circle cx="12" cy="19" r="1.2" />',
  freeze: '<path d="M12 3v18M4.5 7.5l15 9M19.5 7.5l-15 9" />',
  readiness: '<path d="M5 12l4 4 10-10" /><path d="M5 20h14" />',
  tests: '<path d="M9 3v6l-5 9a2 2 0 0 0 1.7 3h12.6a2 2 0 0 0 1.7-3l-5-9V3" /><path d="M8 3h8M7 15h10" />',
  battery: '<rect x="3" y="7" width="18" height="12" rx="2" /><path d="M7 7V5h3v2M14 7V5h3v2M7 13h4M15 11v4M13 13h4" />',
  perf: '<path d="M13 3L5 14h6l-1 7 8-11h-6z" />',
  trip: '<path d="M5 20V6a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v14M3 20h14M15 9h2a2 2 0 0 1 2 2v5a1.5 1.5 0 0 0 3 0V8l-3-3" /><path d="M8 8h4" />',
  recordings: '<circle cx="12" cy="12" r="8" /><circle cx="12" cy="12" r="3" fill="currentColor" />',
  history: '<path d="M4 12a8 8 0 1 0 2.3-5.6L4 8.7" /><path d="M4 4v4.7h4.7M12 8v4l3 2" />',
  info: '<rect x="3" y="7" width="18" height="10" rx="2" /><path d="M7 11h6M7 14h3" />',
  report: '<path d="M7 3h7l4 4v14H7z" /><path d="M10 12h5M10 16h5" />',
};
const icon = (name) => {
  const s = h("span", { class: "ico", "aria-hidden": "true" });
  s.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${ICONS[name]}</svg>`;
  return s;
};

// [key, name, description, needs a connected car]
const TOOLS = [
  ["diagnose", "Diagnose", "Engine trouble codes", true],
  ["system", "Full system scan", "ABS, airbag, body and more", true],
  ["live", "Live data", "Sensors, graphs, recording", true],
  ["freeze", "Freeze frame", "Snapshot when the light came on", true],
  ["readiness", "Inspection readiness", "Emissions monitors", true],
  ["tests", "Sensor tests", "Mode 06 results and O2 sensors", true],
  ["battery", "Battery test", "Resting, cranking, charging", true],
  ["perf", "Performance", "0-60, 0-100 and quarter mile", true],
  ["trip", "Trip and fuel", "Live fuel economy", true],
  ["recordings", "Recordings", "Play back and export CSV", false],
  ["history", "Scan history", "Past scans for your cars", false],
  ["info", "Vehicle info", "VIN, ECU and calibration", true],
  ["report", "Health report", "Summary to save or share", true],
];

function renderStatus(text) {
  const bar = $("#status");
  bar.replaceChildren();
  const mil = S.readiness ? S.readiness.mil : null;
  const lamp = h("span", { class: `lamp ${mil ? "on" : mil === false ? "off" : ""}`, title: "Check-engine light" });
  lamp.innerHTML = '<svg viewBox="0 0 32 24" aria-hidden="true"><path d="M5 9h3V6h6V4h6v2h3l3 4h3v7h-3v3H11l-3-3H5v-3H2V9h3z" fill="currentColor"/></svg>';
  const v = S.vinInfo;
  const title = text || (S.elm ? (v ? `${v.year ? yearText(v) : ""} ${v.maker}`.trim() : S.transport.name) : "Not connected");
  const sub = S.elm
    ? [mil == null ? "Check-engine light unknown" : mil ? "Check-engine light ON" : "Check-engine light off", S.voltage && `Battery ${S.voltage}`].filter(Boolean).join(", ")
    : text ? "" : "Plug the adapter in, turn the ignition on, then connect";
  bar.append(lamp, h("div", { class: "who" }, h("strong", {}, title), h("span", {}, sub)));
  if (S.recording) bar.append(h("span", { class: "rec", title: "Recording" }, "REC"));
  if (S.elm && !text) bar.append(h("button", { class: "ghost small", onclick: () => disconnect() }, "Disconnect"));
}

function show(view) {
  if (view !== S.view) stopPolling();
  if (S.recording && view !== "live") stopRecording(); // samples only come from the Live data screen
  if (view !== "system") S.scanStop = true;
  S.view = view;
  renderStatus();
  const main = $("#main");
  main.replaceChildren();
  $("#back").hidden = view === "home";
  $("#title").textContent = view === "home" ? "CarScan" : TOOLS.find((t) => t[0] === view)[1];
  VIEWS[view](main);
  main.focus({ preventScroll: true });
  window.scrollTo(0, 0);
}

function home(main) {
  if (!S.elm) {
    const w = store.get("wifi", { host: "192.168.0.10", port: 35000 });
    const box = h("section", { class: "connect" });
    if (canBluetooth()) box.append(h("button", { class: "primary big", disabled: S.busy, onclick: () => connect("ble") }, "Connect Bluetooth adapter"));
    if (canWifi()) {
      box.append(
        h("button", { class: canBluetooth() ? "ghost big" : "primary big", disabled: S.busy, onclick: () => connect("wifi") }, "Connect Wi-Fi adapter"),
        h("details", { class: "wifi" }, h("summary", {}, "Wi-Fi adapter address"),
          h("p", { class: "muted" }, "Join the adapter's Wi-Fi network in Settings first (often named WiFi_OBDII or V-LINK)."),
          h("div", { class: "fields" },
            h("label", {}, "IP address", h("input", { value: w.host, inputmode: "decimal", onchange: (e) => store.set("wifi", { ...w, host: e.target.value.trim() }) })),
            h("label", {}, "Port", h("input", { value: String(w.port), inputmode: "numeric", onchange: (e) => store.set("wifi", { ...store.get("wifi", w), port: Number(e.target.value) || 35000 }) })))),
      );
    }
    if (!canBluetooth()) {
      box.append(h("p", { class: "muted" }, "This browser can't use Bluetooth. On iPhone, install the CarScan app. On Android or a computer, use Chrome."));
    }
    box.append(h("button", { class: "ghost", disabled: S.busy, onclick: () => connect("demo") }, "Try with a demo car"));
    main.append(box);
  }
  const grid = h("nav", { class: "tools", "aria-label": "Tools" });
  for (const [key, name, desc, needsCar] of TOOLS) {
    grid.append(h("button", { class: "tool", disabled: needsCar && !S.elm, onclick: () => show(key) },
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
    h("p", { class: "muted" }, "These are engine and emissions codes. Use Full system scan for ABS, airbag and body modules."),
    h("div", { class: "actions" },
      h("button", { class: "ghost", onclick: async () => { S.dtcs = null; show("diagnose"); } }, "Scan again"),
      h("button", { class: "danger", disabled: !total, onclick: async () => {
        try { await clearCodes(); } catch (e) { toast(e.message, "bad"); }
        if (S.elm && S.view === "diagnose") show("diagnose");
      } }, "Clear codes")),
  );
}

function system(main) {
  if (!isCan11()) {
    main.append(h("div", { class: "banner warn" }, h("strong", {}, "Not available for this car"),
      h("span", {}, "Full system scan needs a car that uses 11-bit CAN (most cars from 2008 on). Diagnose still reads engine codes.")));
    return;
  }
  const results = h("div", {});
  const progress = h("progress", { max: 1, value: 0, hidden: true });
  const note = h("p", { class: "muted" }, "Checks every module address for trouble codes. Takes about two minutes with the engine off and ignition on. Beta: some makes use addresses or sessions this scan can't reach.");
  const start = h("button", { class: "primary", onclick: run }, S.modules ? "Scan again" : "Start full scan");
  const stop = h("button", { class: "ghost", hidden: true, onclick: () => { S.scanStop = true; } }, "Stop");
  main.append(note, h("div", { class: "actions" }, start, stop), progress, results);
  if (S.modules) renderModules(results);

  async function run() {
    start.disabled = true;
    stop.hidden = false;
    progress.hidden = false;
    results.replaceChildren();
    try {
      await systemScan((i, n, f) => { progress.max = n; progress.value = i; note.textContent = `Checking address ${i} of ${n}. Found ${f} module${f === 1 ? "" : "s"}.`; });
    } catch (e) { toast(e.message, "bad"); }
    if (S.view !== "system") return;
    show("system");
  }
}

function renderModules(box) {
  const mods = S.modules;
  const total = mods.reduce((n, m) => n + m.dtcs.length, 0);
  if (S.modulesPartial) box.append(h("div", { class: "banner warn" }, "Scan stopped early. Some modules weren't checked."));
  box.append(h("div", { class: `banner ${total ? "bad" : "good"}` },
    h("strong", {}, `${mods.length} module${mods.length === 1 ? "" : "s"} found`),
    h("span", {}, total ? `${total} trouble code${total > 1 ? "s" : ""}` : "No trouble codes")));
  for (const m of mods) {
    const sec = h("section", { class: "panel" }, h("h2", {}, m.name, h("span", { class: "count" }, hex3(m.tx))));
    if (m.nrc != null) sec.append(h("p", { class: "muted" }, `This module ${NRC_TEXT[m.nrc] || `refused (code ${hex(m.nrc)})`}.`));
    else if (!m.dtcs.length) sec.append(h("p", { class: "muted" }, "No codes."));
    for (const d of m.dtcs) {
      const state = d.active ? "active" : d.confirmed ? "stored" : d.pending ? "pending" : "history";
      sec.append(h("div", { class: "dtc" }, h("code", {}, d.text), h("span", {}, describeDtc(d.code), h("small", { class: "muted" }, ` (${state})`))));
    }
    if (m.dtcs.length) {
      sec.append(h("div", { class: "actions" }, h("button", { class: "danger small", onclick: async () => { await clearModule(m); if (S.view === "system") show("system"); } }, "Clear codes")));
    }
    box.append(sec);
  }
}

function live(main) {
  const pids = livePids();
  if (!pids.length) { main.append(h("p", { class: "muted" }, "The car reported no live sensors.")); return; }
  const recBtn = h("button", { class: S.recording ? "danger" : "primary", onclick: () => {
    if (S.recording) stopRecording(); else startRecording();
    show("live");
  } }, S.recording ? "Stop recording" : "Record");
  main.append(
    h("div", { class: "actions" }, recBtn,
      h("button", { class: "ghost", onclick: () => setUnits(S.units === "us" ? "metric" : "us") }, S.units === "us" ? "Metric units" : "US units")),
    h("p", { class: "muted" }, "Tap a sensor to graph it (up to 4)."),
    h("section", { id: "graphs", class: "graphs" }),
  );
  const list = h("section", { class: "panel list", id: "pidlist" });
  for (const pid of pids) {
    list.append(h("button", {
      class: "row", "data-pid": pid, "aria-pressed": String(S.pinned.includes(pid)),
      onclick: () => togglePin(pid),
    }, h("span", {}, PIDS[pid].name), h("span", { class: "val" }, "–")));
  }
  main.append(list);
  buildGraphs();
  // Graphed sensors every pass, plus 3 others in turn (all of them while recording).
  let rr = 0;
  poll(() => {
    const pinned = S.pinned.filter((p) => S.supported.includes(p));
    if (S.recording) return S.recording.pids;
    const others = pids.filter((p) => !pinned.includes(p));
    const batch = [...pinned];
    for (let i = 0; i < 3 && others.length; i++) batch.push(others[rr++ % others.length]);
    return batch;
  }, (sample, t) => {
    if (S.recording) {
      S.recording.rows.push({ t: (Date.now() - S.recording.time) / 1000, v: sample });
      if (S.recording.rows.length >= 3600) { stopRecording(); toast("Recording stopped at its 3600-sample limit"); }
    }
    updateLive();
  });
}

function startRecording() {
  // Records only the graphed sensors so each one is sampled about once a second.
  const pids = S.pinned.filter((p) => S.supported.includes(p) && PIDS[p]);
  if (!pids.length) { toast("Pick at least one sensor to graph first", "bad"); return; }
  S.recording = { id: Date.now(), time: Date.now(), vin: S.vin, car: S.vinInfo ? `${yearText(S.vinInfo)} ${S.vinInfo.maker}` : S.transport.name, pids, rows: [] };
}

function stopRecording() {
  const rec = S.recording;
  S.recording = null;
  if (!rec || !rec.rows.length) return;
  const list = [rec, ...store.get("recordings", [])].slice(0, 10);
  // shortcut: newest 10 recordings in localStorage (about 5 MB limit); export CSV to keep more.
  while (list.length > 1 && !store.set("recordings", list)) list.pop();
  if (list.length === 1 && !store.set("recordings", list)) toast("Recording too large to save on this device", "bad");
  else toast("Recording saved", "good");
}

function togglePin(pid) {
  if (S.recording) { toast("Stop recording to change graphed sensors"); return; }
  const i = S.pinned.indexOf(pid);
  if (i >= 0) S.pinned.splice(i, 1);
  else { if (S.pinned.length >= 4) S.pinned.shift(); S.pinned.push(pid); }
  store.set("pinned", S.pinned);
  for (const b of document.querySelectorAll("#pidlist .row")) b.setAttribute("aria-pressed", String(S.pinned.includes(Number(b.dataset.pid))));
  buildGraphs();
}

function setUnits(u) {
  S.units = u;
  store.set("units", u);
  show(S.view);
}

function gauge(pid) {
  return h("div", { class: "gauge", "data-pid": pid },
    h("div", { class: "glabel" }, PIDS[pid].name),
    h("div", { class: "gval" }, h("b", {}, "–"), h("small", {}, "")),
    h("canvas", { "aria-hidden": "true" }));
}

function buildGraphs() {
  const box = $("#graphs");
  if (!box) return;
  box.replaceChildren(...S.pinned.filter((p) => S.supported.includes(p) && PIDS[p]).map(gauge));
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
    setGauge(g, pid, S.values[pid], S.history[pid] || [], 120);
  }
}

function setGauge(g, pid, value, data, span) {
  const f = fmt(pid, value);
  g.querySelector("b").textContent = f.text;
  g.querySelector("small").textContent = f.unit;
  drawSpark(g.querySelector("canvas"), data, span);
}

function drawSpark(cv, data, span = 120, marker = null) {
  const dpr = window.devicePixelRatio || 1;
  if (cv.width !== Math.round(cv.clientWidth * dpr)) { cv.width = Math.round(cv.clientWidth * dpr); cv.height = Math.round(cv.clientHeight * dpr); }
  const ctx = cv.getContext("2d");
  const { width: w, height: hgt } = cv;
  ctx.clearRect(0, 0, w, hgt);
  if (data.length < 2) return;
  let lo = Math.min(...data), hi = Math.max(...data);
  if (hi - lo < 1e-6) { lo -= 1; hi += 1; }
  const x = (i) => (i / (span - 1)) * w;
  const y = (v) => hgt - 6 * dpr - ((v - lo) / (hi - lo)) * (hgt - 12 * dpr);
  const off = span - data.length;
  const css = getComputedStyle(document.documentElement);
  ctx.lineWidth = 2 * dpr;
  ctx.strokeStyle = css.getPropertyValue("--amber").trim() || "#ffb547";
  ctx.beginPath();
  data.forEach((v, i) => (i ? ctx.lineTo(x(i + off), y(v)) : ctx.moveTo(x(i + off), y(v))));
  ctx.stroke();
  if (marker != null) {
    ctx.strokeStyle = css.getPropertyValue("--text").trim() || "#fff";
    ctx.lineWidth = dpr;
    ctx.beginPath();
    ctx.moveTo(x(marker), 0);
    ctx.lineTo(x(marker), hgt);
    ctx.stroke();
  }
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

// ---------- Mode 06 and O2 sensors ----------
const O2_PIDS = [0x14, 0x15, 0x16, 0x17, 0x18, 0x19, 0x1a, 0x1b, 0x24, 0x25, 0x26, 0x27, 0x28, 0x29, 0x2a, 0x2b, 0x34, 0x35, 0x36, 0x37, 0x38, 0x39, 0x3a, 0x3b];

async function readMode06() {
  const mids = [];
  for (let base = 0; base < 0x100; base += 0x20) {
    const sup = parseMode06(await send(`06${hex(base)}`, 5000)).supported;
    mids.push(...sup.filter((m) => m % 0x20 !== 0));
    if (!sup.includes(base + 0x20)) break;
  }
  const out = [];
  for (const mid of mids) {
    const { tests } = parseMode06(await send(`06${hex(mid)}`, 5000));
    if (tests.length) out.push({ mid, tests });
  }
  return out;
}

async function tests(main) {
  const o2 = O2_PIDS.filter((p) => S.supported.includes(p));
  main.append(h("div", { class: "actions" }, h("button", { class: "ghost", disabled: !o2.length, onclick: () => {
    S.pinned = o2.slice(0, 4);
    store.set("pinned", S.pinned);
    show("live");
  } }, o2.length ? "Graph O2 sensors" : "No O2 sensors reported")));
  if (!isCan()) {
    main.append(h("p", { class: "muted" }, "Mode 06 test results need a CAN car (most cars from 2008 on)."));
    return;
  }
  let groups = [];
  await task(main, async () => { groups = await readMode06(); }, "Reading test results…");
  if (S.view !== "tests") return;
  if (!groups.length) { main.append(h("p", { class: "muted" }, "The car reported no Mode 06 test results.")); return; }
  const fails = groups.reduce((n, g) => n + g.tests.filter((t) => !t.pass).length, 0);
  main.append(h("div", { class: `banner ${fails ? "bad" : "good"}` }, fails ? `${fails} test${fails > 1 ? "s" : ""} outside limits` : "All tests within limits"),
    h("p", { class: "muted" }, "Results of the car's own self-tests. A value close to a limit can point to a part that is wearing out."));
  for (const g of groups) {
    const sec = h("section", { class: "panel" }, h("h2", {}, MID_NAMES[g.mid] || `Monitor ${hex(g.mid)}`));
    for (const t of g.tests) {
      const n = (x) => Number(x.toFixed(3)).toString();
      sec.append(h("div", { class: "row static" },
        h("span", {}, `Test ${hex(t.tid)}`, h("small", { class: "muted" }, ` limits ${n(t.min)} to ${n(t.max)}`)),
        h("span", { class: `chip ${t.pass ? "ready" : "fail"}` }, `${n(t.value)} ${t.unit}`.trim())));
    }
    main.append(sec);
  }
}

// ---------- battery and cranking test ----------
function battery(main) {
  const readV = async () => {
    const m = /(\d+(?:\.\d+)?)\s*V/i.exec(cleanText(await send("ATRV", 2000)));
    return m ? Number(m[1]) : null;
  };
  const big = h("div", { class: "bignum" }, h("b", {}, "–"), h("small", {}, "V"));
  const step = h("p", {}, "1. Engine off, ignition on. Wait a minute, then read the resting voltage.");
  const out = h("div", {});
  let resting = null;
  const readBtn = h("button", { class: "primary", onclick: async () => {
    readBtn.disabled = true;
    resting = await readV().catch(() => null);
    readBtn.disabled = false;
    if (resting == null) { toast("The adapter didn't report a voltage", "bad"); return; }
    big.querySelector("b").textContent = resting.toFixed(1);
    step.textContent = "2. Tap Start cranking test, then start the engine within 5 seconds.";
    crankBtn.disabled = false;
  } }, "Read resting voltage");
  const crankBtn = h("button", { class: "primary", disabled: true, onclick: async () => {
    crankBtn.disabled = readBtn.disabled = true;
    step.textContent = "Start the engine now. Keep it running.";
    S.transport.demoCrank?.();
    const samples = [];
    const end = Date.now() + 10000;
    while (Date.now() < end && S.view === "battery" && S.elm) {
      const v = await readV().catch(() => null);
      if (v != null) { samples.push(v); big.querySelector("b").textContent = v.toFixed(1); }
    }
    readBtn.disabled = false;
    if (S.view !== "battery") return;
    if (samples.length < 3) {
      crankBtn.disabled = false;
      step.textContent = "The adapter didn't send enough voltage readings. Try again.";
      return;
    }
    const r = analyzeBattery(resting, samples);
    const GRADE = { good: ["ready", "Good"], low: ["incomplete", "Low"], weak: ["fail", "Weak"], high: ["fail", "Too high"], none: ["na", "No crank seen"] };
    const row = (label, x, hint) => h("div", { class: "row static" }, h("span", {}, label, h("small", { class: "muted" }, ` ${hint}`)),
      h("span", { class: `chip ${GRADE[x.grade][0]}` }, `${x.value.toFixed(1)} V, ${GRADE[x.grade][1]}`));
    step.textContent = "Done.";
    out.replaceChildren(h("section", { class: "panel" },
      row("Resting", r.resting, "12.4 V or more is good"),
      row("Cranking low point", r.crank, "9.6 V or more is good"),
      row("Charging", r.charging, "13.2 to 14.8 V is good")),
    h("p", { class: "muted" }, "Measured at the OBD port, so readings can be a little lower than at the battery. A weak result is worth a proper load test at a parts store."));
  } }, "Start cranking test");
  main.append(big, step, h("div", { class: "actions" }, readBtn, crankBtn), out);
}

// ---------- performance timer ----------
function perf(main) {
  if (!S.supported.includes(0x0d)) { main.append(h("p", { class: "muted" }, "The car doesn't report its speed.")); return; }
  const speedU = S.units === "us" ? "mph" : "km/h";
  const big = h("div", { class: "bignum" }, h("b", {}, "–"), h("small", {}, speedU));
  const phase = h("div", { class: "banner" }, "");
  const res = h("section", { class: "panel" });
  const PHASE = {
    waiting: ["warn", "Stop the car to arm the timer"],
    armed: ["good", "Ready. The timer starts when you move."],
    running: ["warn", "Timing…"],
    done: ["good", "Run complete. Stop to arm again."],
  };
  const best = store.get("perf-best", {});
  let state = null;
  const show1 = (label, secs, extra, bestKey) => h("div", { class: "row static" }, h("span", {}, label,
    best[bestKey] ? h("small", { class: "muted" }, ` best ${best[bestKey].toFixed(2)} s`) : null),
  h("span", { class: "val" }, secs == null ? "–" : `${secs.toFixed(2)} s${extra || ""}`));
  const render = () => {
    const r = state ? state.results : {};
    const [cls, text] = PHASE[state ? state.phase : "waiting"];
    phase.className = `banner ${cls}`;
    phase.textContent = text;
    const trap = r.trap != null ? ` at ${Math.round(convert(r.trap, "km/h", S.units).value)} ${speedU}` : "";
    res.replaceChildren(show1("0-60 mph", r.t60, "", "t60"), show1("0-100 km/h", r.t100, "", "t100"), show1("Quarter mile", r.quarter, trap, "quarter"));
  };
  main.append(phase, big, res,
    h("p", { class: "muted" }, "Use only on a closed course, never on public roads. Times come from the car's speed sensor and are accurate to about 0.2 s."));
  render();
  poll(() => [0x0d], (sample, t) => {
    if (sample[0x0d] == null) return;
    big.querySelector("b").textContent = Math.round(convert(sample[0x0d], "km/h", S.units).value);
    const before = state && state.phase;
    state = perfStep(state, { t, speed: sample[0x0d] });
    if (state.phase === "done" && before !== "done") {
      for (const k of ["t60", "t100", "quarter"]) if (state.results[k] != null && !(best[k] <= state.results[k])) best[k] = state.results[k];
      store.set("perf-best", best);
    }
    render();
  }, 20);
}

// ---------- trip computer ----------
function trip(main) {
  const rate = S.supported.includes(0x5e) ? 0x5e : null;
  const maf = S.supported.includes(0x10) ? 0x10 : null;
  const diesel = S.readiness && S.readiness.ignition === "compression";
  const us = S.units === "us";
  const big = h("div", { class: "bignum" }, h("b", {}, "–"), h("small", {}, us ? "mpg" : "L/100 km"));
  const rows = h("section", { class: "panel" });
  const econText = (e) => (e ? (us ? e.mpg.toFixed(1) : e.l100.toFixed(1)) : "–");
  const dist = (km) => (us ? `${(km * 0.621371).toFixed(2)} mi` : `${km.toFixed(2)} km`);
  const vol = (l) => (us ? `${(l * 0.264172).toFixed(2)} gal` : `${l.toFixed(2)} L`);
  const time = (s) => `${Math.floor(s / 60)} min ${Math.round(s % 60)} s`;
  const row = (a, b) => h("div", { class: "row static" }, h("span", {}, a), h("span", { class: "val" }, b));
  main.append(big, h("p", { class: "muted center" }, "Right now"), rows,
    h("div", { class: "actions" }, h("button", { class: "ghost", onclick: () => { S.trip = null; } }, "Reset trip")));
  if (!rate && (!maf || diesel)) main.append(h("p", { class: "muted" }, "The car doesn't report a fuel rate that CarScan can use, so only distance and time are shown."));
  else main.append(h("p", { class: "muted" }, `Fuel use is estimated from ${rate ? "the fuel rate sensor" : "air flow"}. Expect it to be within about 10% of the pump.`));
  poll(() => [0x0d, rate || maf].filter(Boolean), (sample) => {
    if (sample[0x0d] == null) return;
    const lph = fuelFlowLph({ rate: rate ? sample[0x5e] : undefined, maf: maf ? sample[0x10] : undefined, diesel });
    // poll() restarts its clock per visit, so carry the trip on a wall clock.
    const t = S.trip = tripStep(S.trip, { t: Date.now() / 1000, speed: sample[0x0d], lph });
    big.querySelector("b").textContent = econText(economy(sample[0x0d], lph));
    const avg = t.km > 0.05 && t.fuelL > 0 ? { l100: (t.fuelL / t.km) * 100, mpg: 235.215 / ((t.fuelL / t.km) * 100) } : null;
    rows.replaceChildren(
      row("Trip average", `${econText(avg)} ${us ? "mpg" : "L/100 km"}`),
      row("Distance", dist(t.km)),
      row("Fuel used", vol(t.fuelL)),
      row("Driving time", time(t.seconds)),
      row("Idle time", time(t.idleSeconds)),
      row("Top speed", `${Math.round(convert(t.maxSpeed, "km/h", S.units).value)} ${us ? "mph" : "km/h"}`),
      row("Average speed", t.seconds > 0 ? `${Math.round(convert((t.km / t.seconds) * 3600, "km/h", S.units).value)} ${us ? "mph" : "km/h"}` : "–"),
    );
  }, 250);
}

// ---------- recordings ----------
function recordings(main) {
  const list = store.get("recordings", []);
  if (!list.length) {
    main.append(h("p", { class: "muted" }, "No recordings yet. Open Live data, graph up to 4 sensors and tap Record."));
    return;
  }
  const sec = h("section", { class: "panel" });
  for (const rec of list) {
    sec.append(h("button", { class: "row", onclick: () => playback(main, rec) },
      h("span", {}, rec.car || "Vehicle", h("small", { class: "muted" }, ` ${new Date(rec.time).toLocaleString()}`)),
      h("span", { class: "val" }, `${Math.round(rec.rows.at(-1).t)} s`)));
  }
  main.append(sec);
}

function playback(main, rec) {
  main.replaceChildren();
  const span = rec.rows.length;
  const series = Object.fromEntries(rec.pids.map((p) => {
    let last = rec.rows.find((r) => r.v[p] != null)?.v[p] ?? 0;
    return [p, rec.rows.map((r) => (last = r.v[p] ?? last))];
  }));
  const graphs = h("section", { class: "graphs" }, rec.pids.map(gauge));
  const clock = h("p", { class: "muted center" }, "");
  const slider = h("input", { type: "range", min: 0, max: span - 1, value: 0, "aria-label": "Playback position", oninput: () => draw(Number(slider.value)) });
  let timer = null;
  const play = h("button", { class: "primary", onclick: () => {
    if (timer) { clearInterval(timer); timer = null; play.textContent = "Play"; return; }
    play.textContent = "Pause";
    timer = setInterval(() => {
      if (!document.body.contains(slider) || Number(slider.value) >= span - 1) { clearInterval(timer); timer = null; play.textContent = "Play"; return; }
      slider.value = Number(slider.value) + 1;
      draw(Number(slider.value));
    }, 250);
  } }, "Play");
  function draw(i) {
    clock.textContent = `${rec.rows[i].t.toFixed(1)} s of ${rec.rows.at(-1).t.toFixed(1)} s`;
    for (const g of graphs.querySelectorAll(".gauge")) {
      const pid = Number(g.dataset.pid);
      const f = fmt(pid, series[pid][i]);
      g.querySelector("b").textContent = f.text;
      g.querySelector("small").textContent = f.unit;
      drawSpark(g.querySelector("canvas"), series[pid], span, i);
    }
  }
  const name = `carscan-${rec.vin || "recording"}-${new Date(rec.time).toISOString().slice(0, 19).replace(/[:T]/g, "-")}.csv`;
  main.append(h("h2", {}, rec.car || "Recording", h("small", { class: "muted" }, ` ${new Date(rec.time).toLocaleString()}`)), graphs, slider, clock,
    h("div", { class: "actions" }, play,
      h("button", { class: "ghost", onclick: () => saveFile(name, toCsv(rec, S.units), "text/csv").catch((e) => toast(e.message, "bad")) }, "Export CSV"),
      h("button", { class: "danger", onclick: () => {
        if (!confirm("Delete this recording?")) return;
        store.set("recordings", store.get("recordings", []).filter((r) => r.id !== rec.id));
        show("recordings");
      } }, "Delete")));
  requestAnimationFrame(() => draw(0));
}

// ---------- scan history ----------
function history(main) {
  const list = store.get("history", []);
  if (!list.length) { main.append(h("p", { class: "muted" }, "No saved scans yet. Every code scan and full system scan is saved here.")); return; }
  const byCar = {};
  for (const e of list) (byCar[e.car || "Unknown vehicle"] ||= []).push(e);
  for (const [car, entries] of Object.entries(byCar)) {
    const sec = h("section", { class: "panel" }, h("h2", {}, car));
    for (const e of entries) {
      sec.append(h("button", { class: "row", onclick: () => {
        main.replaceChildren(h("pre", { class: "panel report" }, e.report), h("div", { class: "actions" },
          h("button", { class: "primary", onclick: () => saveFile(`carscan-${e.vin || "scan"}-${new Date(e.time).toISOString().slice(0, 10)}.txt`, e.report).catch((x) => toast(x.message, "bad")) }, "Save or share"),
          h("button", { class: "ghost", onclick: () => show("history") }, "All scans")));
      } },
      h("span", {}, e.kind === "system" ? "Full system scan" : "Code scan", h("small", { class: "muted" }, ` ${new Date(e.time).toLocaleString()}`)),
      h("span", { class: `chip ${e.codes ? "fail" : "ready"}` }, e.codes ? `${e.codes} code${e.codes > 1 ? "s" : ""}` : "No codes")));
    }
    main.append(sec);
  }
  main.append(h("div", { class: "actions" }, h("button", { class: "danger", onclick: () => {
    if (confirm("Delete all saved scans?")) { store.set("history", []); show("history"); }
  } }, "Delete all")));
}

function kv(label, value) {
  return h("div", { class: "row static" }, h("span", {}, label), h("span", { class: "val text" }, value || "Not reported"));
}

async function info(main) {
  await task(main, readVoltage, "Reading…");
  if (S.view !== "info") return;
  main.append(h("section", { class: "panel" },
    kv("VIN", S.vin),
    kv("Model year", S.vinInfo && S.vinInfo.year ? yearText(S.vinInfo) : null),
    kv("Make", S.vinInfo && S.vinInfo.maker),
    kv("ECU", S.ecuName),
    kv("Calibration ID", S.calIds.join(", ")),
    kv("Protocol", S.protocol),
    kv("Battery", S.voltage),
    kv("Adapter", S.adapter),
    kv("Connection", S.transport && S.transport.name),
    kv("Supported sensors", String(livePids().length))));
}

async function report(main) {
  if (!S.dtcs) await task(main, scanCodes, "Scanning codes…");
  if (S.view !== "report") return;
  const text = buildReport({ ...S, time: new Date() });
  const name = `carscan-${S.vin || "report"}-${new Date().toISOString().slice(0, 10)}.txt`;
  main.append(h("pre", { class: "panel report" }, text), h("div", { class: "actions" },
    h("button", { class: "primary", onclick: () => saveFile(name, text).catch((e) => toast(e.message, "bad")) }, isNative() ? "Save or share" : "Save report"),
    !isNative() && navigator.share ? h("button", { class: "ghost", onclick: () => navigator.share({ title: "Car health report", text }).catch(() => {}) }, "Share report") : null));
}

const VIEWS = { home, diagnose, system, live, freeze, readiness, tests, battery, perf, trip, recordings, history, info, report };

$("#back").addEventListener("click", () => show("home"));
show("home");

if ("serviceWorker" in navigator && location.protocol === "https:" && !isNative()) navigator.serviceWorker.register("sw.js").catch(() => {});
