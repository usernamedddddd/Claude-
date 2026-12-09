// Full system scan over UDS (ISO 14229) on 11-bit CAN: ReadDTCInformation 19 02 to each module.
import { dtcCode, frames } from "./logic.js";

const hex2 = (n) => n.toString(16).toUpperCase().padStart(2, "0");

// Status bits: 0 test failed now, 2 pending, 3 confirmed, 5 failed since last clear.
const SHOWN = 0x01 | 0x04 | 0x08 | 0x20;

export function parseUdsDtcs(raw) {
  const fs = frames(raw);
  const ok = fs.find((f) => f[0] === 0x59 && f[1] === 0x02);
  const neg = fs.find((f) => f[0] === 0x7f && f[1] === 0x19 && f[2] !== 0x78);
  const pendingOnly = fs.some((f) => f[0] === 0x7f && f[1] === 0x19 && f[2] === 0x78);
  if (!ok) return { present: !!(neg || pendingOnly), nrc: neg ? neg[2] : null, dtcs: [] };
  const dtcs = [];
  for (let i = 3; i + 4 <= ok.length; i += 4) {
    const [a, b, ftb, status] = ok.slice(i, i + 4);
    if (!(status & SHOWN) || (!a && !b)) continue;
    const code = dtcCode(a, b);
    dtcs.push({
      code, ftb, text: ftb ? `${code}-${hex2(ftb)}` : code, status,
      active: !!(status & 0x01), pending: !!(status & 0x04), confirmed: !!(status & 0x08),
    });
  }
  return { present: true, nrc: null, dtcs };
}

// ReadDataByIdentifier reply "62 DID_HI DID_LO data..." as text (e.g. F197 system name).
export function parseUdsString(raw, did) {
  const f = frames(raw).find((x) => x[0] === 0x62 && x[1] === did >> 8 && x[2] === (did & 0xff));
  if (!f) return null;
  const s = String.fromCharCode(...f.slice(3)).replace(/[^\x20-\x7e]+/g, " ").trim();
  return s || null;
}

const VW_GROUP = /^(WVW|WVG|WV1|WV2|3VW|1VW|WAU|WA1|TRU|TMB|VSS|WP0|WP1)/;

// Every 11-bit request ID from 0x700 to 0x7F7, engine/transmission (0x7E0-0x7E7) first.
// Most makes answer on request + 8; VW group modules below 0x780 answer on request + 0x6A.
export function udsTargets(vin) {
  const vw = VW_GROUP.test(vin || "");
  const out = [];
  for (let tx = 0x7e0; tx <= 0x7e7; tx++) out.push({ tx, rx: tx + 8 });
  for (let tx = 0x700; tx <= 0x7f7; tx++) {
    if (tx === 0x7df || (tx >= 0x7e0 && tx <= 0x7ef)) continue;
    out.push({ tx, rx: vw && tx < 0x780 ? tx + 0x6a : tx + 8 });
  }
  return out;
}

const GENERIC = { 0x7e0: "Engine", 0x7e1: "Transmission", 0x7e2: "Hybrid / auxiliary", 0x7e3: "Auxiliary" };
const BY_MAKE = {
  Toyota: { 0x7b0: "ABS / brakes", 0x780: "Airbag", 0x7c0: "Instrument cluster", 0x750: "Body / gateway", 0x7a1: "Power steering", 0x7c4: "Air conditioning" },
  Ford: { 0x760: "ABS / brakes", 0x737: "Airbag", 0x726: "Body control", 0x720: "Instrument cluster", 0x730: "Power steering", 0x7a7: "Climate control" },
  Lincoln: { 0x760: "ABS / brakes", 0x737: "Airbag", 0x726: "Body control", 0x720: "Instrument cluster" },
  Chrysler: { 0x747: "ABS / brakes", 0x744: "Airbag", 0x740: "Body control", 0x742: "Instrument cluster" },
  Jeep: { 0x747: "ABS / brakes", 0x744: "Airbag", 0x740: "Body control", 0x742: "Instrument cluster" },
  Hyundai: { 0x7d1: "ABS / brakes", 0x7d2: "Airbag", 0x770: "Body control", 0x7c6: "Instrument cluster", 0x7d4: "Power steering" },
  Kia: { 0x7d1: "ABS / brakes", 0x7d2: "Airbag", 0x770: "Body control", 0x7c6: "Instrument cluster", 0x7d4: "Power steering" },
  Mazda: { 0x760: "ABS / brakes", 0x737: "Airbag", 0x726: "Body control", 0x720: "Instrument cluster", 0x730: "Power steering" },
  Volkswagen: { 0x713: "ABS / brakes", 0x715: "Airbag", 0x70e: "Body control", 0x714: "Instrument cluster", 0x712: "Power steering", 0x710: "Gateway" },
  Audi: { 0x713: "ABS / brakes", 0x715: "Airbag", 0x70e: "Body control", 0x714: "Instrument cluster", 0x712: "Power steering", 0x710: "Gateway" },
};

export function moduleName(tx, maker = "") {
  if (GENERIC[tx]) return GENERIC[tx];
  for (const [make, table] of Object.entries(BY_MAKE)) {
    if (maker.includes(make) && table[tx]) return table[tx];
  }
  return `Module ${tx.toString(16).toUpperCase()}`;
}
