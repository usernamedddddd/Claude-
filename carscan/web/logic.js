// Pure OBD2 / ELM327 decoding. No browser APIs here, so it runs under `node --test`.

const HEX_LINE = /^([0-9A-F]:)?[0-9A-F]+$/;

// Raw ELM327 text -> hex lines with spaces removed. Status words and errors drop out.
export function cleanResponse(raw) {
  return String(raw || "")
    .toUpperCase()
    .replace(/>/g, "")
    .split(/[\r\n]+/)
    .map((l) => l.replace(/\s+/g, ""))
    .filter((l) => l && HEX_LINE.test(l));
}

function hexBytes(s) {
  const out = [];
  for (let i = 0; i + 1 < s.length; i += 2) out.push(parseInt(s.slice(i, i + 2), 16));
  return out;
}

// One byte array per ECU message. CAN multi-frame replies (a length line, then "0:", "1:" ...)
// are joined into one message and cut to the announced length.
export function frames(raw) {
  const out = [];
  let multi = null;
  for (const line of cleanResponse(raw)) {
    if (/^[0-9A-F]{3}$/.test(line)) {
      multi = { len: parseInt(line, 16), bytes: [] };
      out.push(multi);
    } else if (line[1] === ":") {
      if (!multi) { multi = { len: Infinity, bytes: [] }; out.push(multi); }
      multi.bytes.push(...hexBytes(line.slice(2)));
    } else {
      multi = null;
      out.push({ len: Infinity, bytes: hexBytes(line) });
    }
  }
  return out.map((m) => m.bytes.slice(0, m.len));
}

// Data bytes for the first reply to `mode`/`pid`. Mode 02 replies carry a frame number first.
export function responseBytes(raw, mode, pid) {
  for (const f of frames(raw)) {
    if (f[0] === 0x40 + mode && f[1] === pid) return f.slice(mode === 2 ? 3 : 2);
  }
  return null;
}

const pct = (a) => (a * 100) / 255;
const trim = (a) => ((a - 128) * 100) / 128;
const word = (a, b) => a * 256 + b;
// Wide-band O2 sensors (PIDs 24-2B and 34-3B): first two bytes are the lambda value.
const wideband = (base, kind) => Object.fromEntries(["B1S1", "B1S2", "B1S3", "B1S4", "B2S1", "B2S2", "B2S3", "B2S4"].map((n, i) => [
  base + i, { name: `O2 ${n} lambda (${kind})`, unit: "λ", bytes: 2, decode: (a, b) => (2 * (a * 256 + b)) / 65536 },
]));
const o2 = (name) => ({ name, unit: "V", bytes: 1, decode: (a) => a / 200 });

// Mode 01 PIDs with standard SAE J1979 formulas.
export const PIDS = {
  0x04: { name: "Engine load", unit: "%", bytes: 1, decode: pct },
  0x05: { name: "Coolant temp", unit: "°C", bytes: 1, decode: (a) => a - 40 },
  0x06: { name: "Short fuel trim B1", unit: "%", bytes: 1, decode: trim },
  0x07: { name: "Long fuel trim B1", unit: "%", bytes: 1, decode: trim },
  0x08: { name: "Short fuel trim B2", unit: "%", bytes: 1, decode: trim },
  0x09: { name: "Long fuel trim B2", unit: "%", bytes: 1, decode: trim },
  0x0a: { name: "Fuel pressure", unit: "kPa", bytes: 1, decode: (a) => a * 3 },
  0x0b: { name: "Intake manifold pressure", unit: "kPa", bytes: 1, decode: (a) => a },
  0x0c: { name: "Engine RPM", unit: "rpm", bytes: 2, decode: (a, b) => word(a, b) / 4 },
  0x0d: { name: "Vehicle speed", unit: "km/h", bytes: 1, decode: (a) => a },
  0x0e: { name: "Timing advance", unit: "°", bytes: 1, decode: (a) => a / 2 - 64 },
  0x0f: { name: "Intake air temp", unit: "°C", bytes: 1, decode: (a) => a - 40 },
  0x10: { name: "MAF air flow", unit: "g/s", bytes: 2, decode: (a, b) => word(a, b) / 100 },
  0x11: { name: "Throttle position", unit: "%", bytes: 1, decode: pct },
  0x14: o2("O2 sensor B1S1"), 0x15: o2("O2 sensor B1S2"), 0x16: o2("O2 sensor B1S3"), 0x17: o2("O2 sensor B1S4"),
  0x18: o2("O2 sensor B2S1"), 0x19: o2("O2 sensor B2S2"), 0x1a: o2("O2 sensor B2S3"), 0x1b: o2("O2 sensor B2S4"),
  ...wideband(0x24, "voltage"), ...wideband(0x34, "current"),
  0x1f: { name: "Run time since start", unit: "s", bytes: 2, decode: word },
  0x21: { name: "Distance with MIL on", unit: "km", bytes: 2, decode: word },
  0x2c: { name: "Commanded EGR", unit: "%", bytes: 1, decode: pct },
  0x2e: { name: "Commanded EVAP purge", unit: "%", bytes: 1, decode: pct },
  0x2f: { name: "Fuel level", unit: "%", bytes: 1, decode: pct },
  0x30: { name: "Warm-ups since codes cleared", unit: "", bytes: 1, decode: (a) => a },
  0x31: { name: "Distance since codes cleared", unit: "km", bytes: 2, decode: word },
  0x33: { name: "Barometric pressure", unit: "kPa", bytes: 1, decode: (a) => a },
  0x3c: { name: "Catalyst temp B1S1", unit: "°C", bytes: 2, decode: (a, b) => word(a, b) / 10 - 40 },
  0x42: { name: "Control module voltage", unit: "V", bytes: 2, decode: (a, b) => word(a, b) / 1000 },
  0x43: { name: "Absolute load", unit: "%", bytes: 2, decode: (a, b) => (word(a, b) * 100) / 255 },
  0x44: { name: "Commanded air-fuel ratio", unit: "λ", bytes: 2, decode: (a, b) => (2 * word(a, b)) / 65536 },
  0x45: { name: "Relative throttle", unit: "%", bytes: 1, decode: pct },
  0x46: { name: "Ambient air temp", unit: "°C", bytes: 1, decode: (a) => a - 40 },
  0x47: { name: "Throttle position B", unit: "%", bytes: 1, decode: pct },
  0x49: { name: "Accelerator pedal D", unit: "%", bytes: 1, decode: pct },
  0x4c: { name: "Commanded throttle", unit: "%", bytes: 1, decode: pct },
  0x4d: { name: "Time run with MIL on", unit: "min", bytes: 2, decode: word },
  0x4e: { name: "Time since codes cleared", unit: "min", bytes: 2, decode: word },
  0x52: { name: "Ethanol fuel", unit: "%", bytes: 1, decode: pct },
  0x5c: { name: "Engine oil temp", unit: "°C", bytes: 1, decode: (a) => a - 40 },
  0x5e: { name: "Engine fuel rate", unit: "L/h", bytes: 2, decode: (a, b) => word(a, b) / 20 },
};

export function decodePid(pid, bytes) {
  const p = PIDS[pid];
  if (!p || !bytes || bytes.length < p.bytes) return null;
  return p.decode(...bytes);
}

const US = {
  "°C": ["°F", (v) => (v * 9) / 5 + 32],
  "km/h": ["mph", (v) => v * 0.621371],
  km: ["mi", (v) => v * 0.621371],
  kPa: ["psi", (v) => v * 0.145038],
  "L/h": ["gal/h", (v) => v * 0.264172],
};

export function convert(value, unit, system) {
  const c = system === "us" && US[unit];
  return c ? { value: c[1](value), unit: c[0] } : { value, unit };
}

// Reply to 01 00 / 01 20 / ... : 32 bits, MSB first, bit i means PID base+1+i is supported.
export function parseSupported(base, bytes) {
  const out = [];
  if (!bytes || bytes.length < 4) return out;
  for (let i = 0; i < 32; i++) {
    if (bytes[i >> 3] & (0x80 >> (i & 7))) out.push(base + 1 + i);
  }
  return out;
}

export function dtcCode(a, b) {
  const hex = (n) => n.toString(16).toUpperCase();
  return "PCBU"[a >> 6] + ((a >> 4) & 3) + hex(a & 0xf) + hex(b).padStart(2, "0");
}

// Mode 03 (stored), 07 (pending) or 0A (permanent). CAN replies carry a count byte after
// the mode byte, so their payload length is odd; legacy replies hold 3 codes (6 bytes) each.
export function parseDtcs(raw, mode) {
  const seen = new Set();
  for (const f of frames(raw)) {
    if (f[0] !== 0x40 + mode) continue;
    let data = f.slice(1);
    if (data.length % 2 === 1) data = data.slice(1);
    for (let i = 0; i + 1 < data.length; i += 2) {
      if (data[i] || data[i + 1]) seen.add(dtcCode(data[i], data[i + 1]));
    }
  }
  return [...seen];
}

const SPARK = ["Catalyst", "Heated catalyst", "Evaporative system", "Secondary air", null, "O2 sensor", "O2 sensor heater", "EGR / VVT"];
const COMPRESSION = ["NMHC catalyst", "NOx / SCR", null, "Boost pressure", null, "Exhaust gas sensor", "Particulate filter", "EGR / VVT"];
const CONTINUOUS = ["Misfire", "Fuel system", "Components"];

// Mode 01 PID 01: MIL, code count and readiness monitors.
export function decodeReadiness(bytes) {
  if (!bytes || bytes.length < 4) return null;
  const [a, b, c, d] = bytes;
  const compression = (b & 0x08) !== 0;
  const status = (sup, inc) => (sup ? (inc ? "incomplete" : "ready") : "na");
  const monitors = CONTINUOUS.map((name, i) => ({
    name, continuous: true, status: status(b & (1 << i), b & (1 << (i + 4))),
  }));
  (compression ? COMPRESSION : SPARK).forEach((name, i) => {
    if (name) monitors.push({ name, continuous: false, status: status(c & (1 << i), d & (1 << i)) });
  });
  return { mil: (a & 0x80) !== 0, dtcCount: a & 0x7f, ignition: compression ? "compression" : "spark", monitors };
}

// Typical US I/M rule: MIL off, and at most 1 incomplete monitor (2001+) or 2 (1996-2000).
// shortcut: states differ slightly, use the state's own rule when it matters.
export function readinessVerdict(r, year) {
  if (!r) return { verdict: "unknown", reason: "No readiness data" };
  const incomplete = r.monitors.filter((m) => m.status === "incomplete").map((m) => m.name);
  const allowed = year && year <= 2000 ? 2 : 1;
  if (r.mil) return { verdict: "fail", reason: "Check-engine light is on", incomplete };
  if (incomplete.length > allowed) {
    return { verdict: "not ready", reason: `${incomplete.length} monitors not ready (max ${allowed})`, incomplete };
  }
  return { verdict: "pass", reason: "Ready for emissions inspection", incomplete };
}

// Mode 09 payload: drop "49 pid count"; legacy cars send one line per chunk with a sequence byte.
export function parseMode09(raw, pid) {
  const out = [];
  let found = false;
  for (const f of frames(raw)) {
    if (f[0] === 0x49 && f[1] === pid) { found = true; out.push(...f.slice(3)); }
  }
  return found ? out : null;
}

export function parseMode09Strings(raw, pid) {
  const bytes = parseMode09(raw, pid) || [];
  return String.fromCharCode(...bytes)
    .split(/[^\x20-\x7e]+/)
    .map((s) => s.trim())
    .filter(Boolean);
}

// CAN cars answer in one message per ECU; legacy cars split one VIN over numbered lines.
export function parseVin(raw) {
  const fs = frames(raw).filter((f) => f[0] === 0x49 && f[1] === 0x02);
  const vinOf = (bytes) => {
    const text = String.fromCharCode(...bytes).replace(/[^A-Z0-9]/gi, "").toUpperCase();
    return text.length >= 17 ? text.slice(-17) : null;
  };
  for (const f of fs) {
    const v = vinOf(f.slice(3));
    if (v) return v;
  }
  return fs.length ? vinOf(fs.flatMap((f) => f.slice(3))) : null;
}

const YEAR_CODES = "ABCDEFGHJKLMNPRSTVWXY123456789";
const WMI = {
  "1G1": "Chevrolet", "1GC": "Chevrolet", "1GN": "Chevrolet", "1GT": "GMC", "1GK": "GMC", "1G6": "Cadillac",
  "1G": "General Motors", "2G": "General Motors", "3G": "General Motors",
  "1FA": "Ford", "1FM": "Ford", "1FT": "Ford", "1F": "Ford", "2F": "Ford", "3F": "Ford", "1L": "Lincoln",
  "1C": "Chrysler / Dodge / Jeep / Ram", "2C": "Chrysler / Dodge", "3C": "Chrysler / Dodge / Ram", "1J": "Jeep",
  "1HG": "Honda", "2HG": "Honda", "5J6": "Honda", "JH": "Honda / Acura", "19X": "Honda",
  "1N": "Nissan", "3N": "Nissan", "5N1": "Nissan", "JN": "Nissan / Infiniti",
  "4T": "Toyota", "5T": "Toyota", "2T": "Toyota", "JT": "Toyota / Lexus", "5Y": "Toyota",
  "KMH": "Hyundai", "5NP": "Hyundai", "KNA": "Kia", "KND": "Kia", "5XY": "Kia",
  "JM": "Mazda", "JF": "Subaru", "4S": "Subaru", "JA": "Mitsubishi", "JS": "Suzuki",
  "WBA": "BMW", "WBS": "BMW M", "5UX": "BMW", "WDB": "Mercedes-Benz", "WDD": "Mercedes-Benz", "W1K": "Mercedes-Benz",
  "4JG": "Mercedes-Benz", "WVW": "Volkswagen", "WVG": "Volkswagen", "3VW": "Volkswagen", "1VW": "Volkswagen",
  "WAU": "Audi", "WP0": "Porsche", "YV1": "Volvo", "SAL": "Land Rover", "SAJ": "Jaguar", "ZFF": "Ferrari",
  "5YJ": "Tesla", "7SA": "Tesla", "LRW": "Tesla", "1V": "Volkswagen", "3KP": "Kia", "KL": "Daewoo / GM Korea",
};

// Model year from the 10th character, which repeats every 30 years. A letter in the 7th
// position means the 2010+ cycle (North American rule). OBD2 starts with 1996, so earlier
// years move up a cycle; when both cycles are still possible, altYear holds the other one.
export function decodeVin(vin, now = new Date()) {
  if (!/^[A-HJ-NPR-Z0-9]{17}$/.test(vin || "")) return null;
  const idx = YEAR_CODES.indexOf(vin[9]);
  let year = null, altYear = null;
  if (idx >= 0) {
    const latest = now.getFullYear() + 1;
    year = 1980 + idx + (/[A-Z]/.test(vin[6]) ? 30 : 0);
    if (year > latest) year -= 30;
    if (year < 1996) year += 30;
    const other = year < 2010 ? year + 30 : year - 30;
    if (other >= 1996 && other <= latest) altYear = other;
  }
  let maker = "Unknown";
  for (const len of [3, 2]) {
    if (WMI[vin.slice(0, len)]) { maker = WMI[vin.slice(0, len)]; break; }
  }
  return altYear ? { year, maker, altYear } : { year, maker };
}

const DTC_TEXT = {
  P0100: "Mass air flow (MAF) circuit", P0101: "Mass air flow (MAF) sensor range/performance",
  P0102: "MAF sensor circuit low", P0103: "MAF sensor circuit high", P0106: "MAP sensor range/performance",
  P0110: "Intake air temp sensor circuit", P0113: "Intake air temp sensor circuit high",
  P0115: "Coolant temp sensor circuit", P0117: "Coolant temp sensor circuit low", P0118: "Coolant temp sensor circuit high",
  P0120: "Throttle position sensor circuit", P0121: "Throttle position sensor range/performance",
  P0122: "Throttle position sensor circuit low", P0123: "Throttle position sensor circuit high",
  P0125: "Coolant temp too low for closed-loop fuel control", P0128: "Coolant below thermostat temperature (thermostat)",
  P0130: "O2 sensor circuit (bank 1 sensor 1)", P0131: "O2 sensor low voltage (B1S1)", P0132: "O2 sensor high voltage (B1S1)",
  P0133: "O2 sensor slow response (B1S1)", P0134: "O2 sensor no activity (B1S1)", P0135: "O2 sensor heater circuit (B1S1)",
  P0136: "O2 sensor circuit (B1S2)", P0141: "O2 sensor heater circuit (B1S2)", P0155: "O2 sensor heater circuit (B2S1)",
  P0171: "System too lean (bank 1)", P0172: "System too rich (bank 1)", P0174: "System too lean (bank 2)",
  P0175: "System too rich (bank 2)", P0201: "Injector circuit cylinder 1", P0217: "Engine overheat",
  P0220: "Throttle position sensor B circuit", P0234: "Turbo overboost", P0299: "Turbo underboost",
  P0300: "Random / multiple cylinder misfire", P0325: "Knock sensor circuit (bank 1)",
  P0335: "Crankshaft position sensor circuit", P0340: "Camshaft position sensor circuit",
  P0341: "Camshaft position sensor range/performance", P0351: "Ignition coil A circuit",
  P0400: "EGR flow", P0401: "EGR flow insufficient", P0402: "EGR flow excessive",
  P0411: "Secondary air injection incorrect flow", P0420: "Catalyst efficiency below threshold (bank 1)",
  P0430: "Catalyst efficiency below threshold (bank 2)", P0440: "EVAP system malfunction",
  P0441: "EVAP incorrect purge flow", P0442: "EVAP small leak", P0443: "EVAP purge valve circuit",
  P0446: "EVAP vent control circuit", P0449: "EVAP vent valve circuit", P0451: "EVAP pressure sensor range/performance",
  P0452: "EVAP pressure sensor low", P0455: "EVAP large leak", P0456: "EVAP very small leak",
  P0457: "EVAP leak (fuel cap loose or off)", P0500: "Vehicle speed sensor", P0505: "Idle control system",
  P0506: "Idle speed lower than expected", P0507: "Idle speed higher than expected",
  P0562: "System voltage low", P0563: "System voltage high", P0600: "Serial communication link",
  P0601: "Engine control module memory checksum", P0606: "Engine control module processor",
  P0700: "Transmission control system (check transmission codes)", P0715: "Transmission input speed sensor",
  P0720: "Transmission output speed sensor", P0740: "Torque converter clutch circuit",
  P0741: "Torque converter clutch stuck off", P0750: "Shift solenoid A", P0755: "Shift solenoid B",
  U0001: "High-speed CAN communication bus", U0073: "Control module communication bus off",
  U0100: "Lost communication with ECM / PCM (engine control)", U0101: "Lost communication with TCM (transmission)",
  U0121: "Lost communication with ABS module", U0140: "Lost communication with body control module",
  U0155: "Lost communication with instrument cluster",
};

const P_SYSTEMS = [
  "Fuel and air metering", "Fuel and air metering", "Fuel and air metering (injectors)", "Ignition system or misfire",
  "Auxiliary emission controls", "Vehicle speed, idle control or auxiliary inputs", "Computer or output circuits",
  "Transmission", "Transmission", "Transmission",
];
const AREA = { P: "Powertrain", C: "Chassis", B: "Body", U: "Network" };

export function describeDtc(code) {
  if (DTC_TEXT[code]) return DTC_TEXT[code];
  const misfire = /^P030([1-9])$/.exec(code) || /^P031([0-2])$/.exec(code);
  if (misfire) return `Cylinder ${code.startsWith("P031") ? 10 + Number(misfire[1]) : misfire[1]} misfire detected`;
  const area = AREA[code[0]] || "Unknown";
  if (code[1] !== "0" && code[1] !== "2") return `${area}: manufacturer-specific code (look up for your make)`;
  if (code[0] === "P") return `Powertrain: ${P_SYSTEMS[Number(code[2])] || "generic"}`;
  return `${area}: generic code`;
}

export const yearText = (v) => (v && v.year ? (v.altYear ? `${v.year} or ${v.altYear}` : String(v.year)) : "?");

const fmtStatus = { ready: "Ready", incomplete: "NOT READY", na: "n/a" };

export function buildReport(s) {
  const lines = ["CarScan health report", `Date: ${(s.time || new Date()).toISOString().slice(0, 16).replace("T", " ")} UTC`, ""];
  lines.push(`VIN: ${s.vin || "not read"}`);
  if (s.vinInfo) lines.push(`Vehicle: ${yearText(s.vinInfo)} ${s.vinInfo.maker}`);
  if (s.ecuName) lines.push(`ECU: ${s.ecuName}`);
  if (s.calIds && s.calIds.length) lines.push(`Calibration IDs: ${s.calIds.join(", ")}`);
  if (s.protocol) lines.push(`Protocol: ${s.protocol}`);
  if (s.voltage) lines.push(`Battery: ${s.voltage}`);
  lines.push("");
  if (s.readiness) {
    lines.push(`MIL (check-engine light): ${s.readiness.mil ? "ON" : "off"}`);
    const v = readinessVerdict(s.readiness, s.vinInfo && s.vinInfo.year);
    lines.push(`Inspection readiness: ${v.verdict.toUpperCase()} - ${v.reason}`);
    for (const m of s.readiness.monitors) lines.push(`  ${m.name}: ${fmtStatus[m.status]}`);
    lines.push("");
  }
  const dtcs = s.dtcs || {};
  for (const [key, label] of [["stored", "Stored codes"], ["pending", "Pending codes"], ["permanent", "Permanent codes"]]) {
    const list = dtcs[key];
    if (!list) continue;
    lines.push(`${label}: ${list.length ? "" : "none"}`);
    for (const c of list) lines.push(`  ${c}  ${describeDtc(c)}`);
  }
  if (!dtcs.stored) lines.push("Codes: not scanned");
  if (s.modules && s.modules.length) {
    lines.push("", "Full system scan:");
    for (const m of s.modules) {
      const id = m.tx.toString(16).toUpperCase();
      if (m.nrc != null) { lines.push(`  ${m.name} (${id}): codes not readable`); continue; }
      lines.push(`  ${m.name} (${id}): ${m.dtcs.length ? `${m.dtcs.length} code${m.dtcs.length > 1 ? "s" : ""}` : "no codes"}`);
      for (const d of m.dtcs) lines.push(`    ${d.text}  ${describeDtc(d.code)}`);
    }
  }
  return lines.join("\n");
}
