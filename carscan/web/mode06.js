// OBD Mode 06: on-board monitor test results (CAN format, SAE J1979).
import { frames, parseSupported } from "./logic.js";

// Unit and scaling IDs. Codes 0x80+ are the signed versions.
const UAS = {
  0x01: [1, ""], 0x02: [0.1, ""], 0x03: [0.01, ""], 0x04: [0.001, ""], 0x05: [0.0000305, ""], 0x06: [0.000305, ""],
  0x07: [0.25, "rpm"], 0x08: [0.01, "km/h"], 0x09: [1, "km/h"], 0x0a: [0.122, "mV"], 0x0b: [0.001, "V"],
  0x0c: [0.01, "V"], 0x0d: [0.00390625, "mA"], 0x0e: [0.001, "A"], 0x0f: [0.01, "A"], 0x10: [1, "ms"],
  0x11: [100, "ms"], 0x12: [1, "s"], 0x13: [1, "mΩ"], 0x14: [1, "Ω"], 0x15: [1, "kΩ"], 0x16: [0.1, "°C", -40],
  0x17: [0.01, "kPa"], 0x18: [0.0117, "kPa"], 0x19: [0.079, "kPa"], 0x1a: [1, "kPa"], 0x1b: [10, "kPa"],
  0x1c: [0.01, "°"], 0x1d: [0.5, "°"], 0x1e: [0.0000305, "λ"], 0x1f: [0.05, "A/F"], 0x20: [0.0039062, ""],
  0x21: [1, "mHz"], 0x22: [1, "Hz"], 0x23: [1, "kHz"], 0x24: [1, "counts"], 0x25: [1, "km"], 0x26: [0.1, "mV/ms"],
  0x27: [0.01, "g/s"], 0x28: [1, "g/s"], 0x29: [0.25, "Pa/s"], 0x2a: [0.001, "kg/h"], 0x2b: [1, "switches"],
  0x2c: [0.01, "g/cyl"], 0x2d: [0.01, "mg/stroke"], 0x2e: [1, ""], 0x2f: [0.01, "%"], 0x30: [0.001526, "%"],
  0x31: [0.001, "L"], 0x33: [0.00024414, ""], 0x34: [1, "min"], 0x35: [10, "ms"], 0x36: [0.01, "g"],
  0x37: [0.1, "g"], 0x38: [1, "g"], 0x39: [0.01, "%", -327.68], 0x3a: [0.001, "g"], 0x3b: [0.0001, "g"],
  0x3c: [0.1, "µs"], 0x3d: [0.01, "mA"], 0x3f: [0.01, "L"], 0x40: [1, "ppm"], 0x41: [0.01, "µA"],
  0x81: [1, ""], 0x82: [0.1, ""], 0x83: [0.01, ""], 0x84: [0.001, ""], 0x85: [0.0000305, ""], 0x86: [0.000305, ""],
  0x8a: [0.122, "mV"], 0x8b: [0.001, "V"], 0x8c: [0.01, "V"], 0x8d: [0.00390625, "mA"], 0x8e: [0.001, "A"],
  0x90: [1, "ms"], 0x96: [0.1, "°C"], 0x99: [0.1, "kPa"], 0x9c: [0.01, "°"], 0x9d: [0.5, "°"],
  0xa8: [1, "g/s"], 0xa9: [0.25, "Pa/s"], 0xad: [0.01, "mg/stroke"], 0xae: [0.1, "mg/stroke"],
  0xaf: [0.01, "%"], 0xb0: [0.003052, "%"], 0xb1: [2, "mV/s"], 0xfc: [0.01, "kPa"], 0xfd: [0.001, "kPa"], 0xfe: [0.25, "Pa"],
};

export function scaleUas(uas, raw) {
  const u = UAS[uas];
  if (!u) return { value: raw, unit: "" };
  const v = uas >= 0x80 && raw >= 0x8000 ? raw - 0x10000 : raw;
  return { value: v * u[0] + (u[2] || 0), unit: u[1] };
}

const o2 = (n) => `O2 sensor monitor ${["B1S1", "B1S2", "B1S3", "B1S4", "B2S1", "B2S2", "B2S3", "B2S4"][n]}`;
export const MID_NAMES = {
  0x21: "Catalyst monitor bank 1", 0x22: "Catalyst monitor bank 2", 0x31: "EGR monitor bank 1", 0x32: "EGR monitor bank 2",
  0x35: "VVT monitor bank 1", 0x36: "VVT monitor bank 2", 0x39: "EVAP monitor (cap off)", 0x3a: "EVAP monitor (0.090\")",
  0x3b: "EVAP monitor (0.040\")", 0x3c: "EVAP monitor (0.020\")", 0x3d: "Purge flow monitor",
  0x61: "Heated catalyst bank 1", 0x62: "Heated catalyst bank 2", 0x71: "Secondary air monitor 1", 0x72: "Secondary air monitor 2",
  0x81: "Fuel system bank 1", 0x82: "Fuel system bank 2", 0x85: "Boost pressure bank 1", 0x86: "Boost pressure bank 2",
  0x90: "NOx absorber bank 1", 0x98: "NOx catalyst bank 1", 0xa0: "Misfire monitor (general)", 0xa1: "Misfire counts (all cylinders)",
  0xb0: "Particulate filter bank 1", 0xb1: "Particulate filter bank 2",
};
for (let i = 0; i < 8; i++) MID_NAMES[0x01 + i] = o2(i);
for (let i = 0; i < 8; i++) MID_NAMES[0x41 + i] = `${o2(i).replace("monitor", "heater")}`;
for (let i = 0; i < 12; i++) MID_NAMES[0xa2 + i] = `Misfire cylinder ${i + 1}`;

const word = (b, i) => b[i] * 256 + b[i + 1];

// Replies to "06 00"/"06 20"... are bitmaps; replies to a test MID are 9-byte records
// [MID TID UASID value min max], repeated, one record per test.
export function parseMode06(raw) {
  const out = { supported: [], tests: [] };
  for (const f of frames(raw)) {
    if (f[0] !== 0x46) continue;
    const d = f.slice(1);
    if (d.length === 5 && d[0] % 0x20 === 0) { out.supported.push(...parseSupported(d[0], d.slice(1))); continue; }
    for (let i = 0; i + 9 <= d.length; i += 9) {
      const [mid, tid, uas] = d.slice(i, i + 3);
      const v = scaleUas(uas, word(d, i + 3));
      const min = scaleUas(uas, word(d, i + 5)).value;
      const max = scaleUas(uas, word(d, i + 7)).value;
      out.tests.push({ mid, tid, unit: v.unit, value: v.value, min, max, pass: v.value >= min && v.value <= max });
    }
  }
  return out;
}
