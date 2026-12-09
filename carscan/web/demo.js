// Simulated ELM327 + car, so the app can be tried without an adapter.
import { PIDS } from "./logic.js";

const hex = (n) => n.toString(16).toUpperCase().padStart(2, "0");
const line = (bytes) => bytes.map(hex).join(" ");

// CAN multi-frame reply in the format an ELM327 prints with headers off.
function multiFrame(bytes) {
  const out = [bytes.length.toString(16).toUpperCase().padStart(3, "0")];
  out.push(`0: ${line(bytes.slice(0, 6))}`);
  for (let i = 6, n = 1; i < bytes.length; i += 7, n++) {
    out.push(`${(n % 16).toString(16).toUpperCase()}: ${line(bytes.slice(i, i + 7).concat(Array(7).fill(0)).slice(0, 7))}`);
  }
  return out.join("\r");
}
const ascii = (s) => [...s].map((c) => c.charCodeAt(0));

export function demoTransport() {
  const t0 = Date.now();
  let codes = true;
  const wave = (period, lo, hi) => lo + ((hi - lo) * (1 + Math.sin(((Date.now() - t0) / period) * 2 * Math.PI))) / 2;
  // 30 s cycle: stopped 3 s, full throttle to 180 km/h over 15 s, then brake to a stop.
  const speedCycle = () => {
    const s = ((Date.now() - t0) / 1000) % 30;
    return s < 3 ? 0 : s < 18 ? (s - 3) * 12 : Math.max(0, 180 - (s - 18) * 15);
  };
  let crankAt = 0;
  let header = 0x7df;
  const live = {
    0x04: () => [Math.round(wave(7000, 40, 160))],
    0x05: () => [Math.round(Math.min(90, 20 + (Date.now() - t0) / 1500)) + 40],
    0x06: () => [Math.round(wave(3000, 120, 140))],
    0x0c: () => { const r = Math.round(wave(6000, 750, 3200) * 4); return [r >> 8, r & 255]; },
    0x0d: () => [Math.round(speedCycle())],
    0x0f: () => [68],
    0x10: () => { const v = Math.round(wave(6000, 250, 1800)); return [v >> 8, v & 255]; },
    0x11: () => [Math.round(wave(7000, 30, 120))],
    0x14: () => [Math.round(wave(900, 20, 170)), 0x80],
    0x2f: () => [160],
    0x0b: () => [Math.round(wave(7000, 30, 90))],
    0x1f: () => { const v = Math.round((Date.now() - t0) / 1000) + 240; return [v >> 8, v & 255]; },
    0x21: () => (codes ? [0, 37] : [0, 0]),
    0x30: () => [codes ? 14 : 0],
    0x31: () => (codes ? [0x02, 0x10] : [0, 0]),
    0x33: () => [100],
    0x3c: () => [0x13, 0x24],
    0x43: () => [0, Math.round(wave(7000, 50, 120))],
    0x44: () => [0x80, 0x00],
    0x4d: () => (codes ? [0, 52] : [0, 0]),
    0x4e: () => (codes ? [0x0e, 0x10] : [0, 0]),
    0x42: () => { const v = Math.round(wave(5000, 13800, 14300)); return [v >> 8, v & 255]; },
  };
  const t = {
    onData: () => {},
    async write(cmd) {
      const c = cmd.trim().toUpperCase().replace(/\s+/g, "");
      setTimeout(() => t.onData(`${reply(c)}\r\r>`), 25 + Math.random() * 40);
    },
    async disconnect() {},
    demoCrank() { crankAt = Date.now(); },
  };
  // Modules that answer a full system scan, keyed by request ID.
  const modules = {
    0x7e0: { dtcs: () => (codes ? "59 02 FF 01 71 00 08 04 20 00 08" : "59 02 FF"), name: "PGM-FI" },
    0x7e1: { dtcs: () => "7F 19 11", name: "AT" },
    0x7b0: { dtcs: () => (codes ? "59 02 FF 40 35 1C 2F" : "59 02 FF"), name: "VSA" },
    0x780: { dtcs: () => (codes ? "59 02 FF 90 01 13 09" : "59 02 FF"), name: "SRS" },
    0x7c0: { dtcs: () => "59 02 FF", name: "METER" },
  };
  const mode06 = {
    0x00: "46 00 C0 00 00 01",
    0x20: "46 20 80 00 00 00",
    0x01: multiFrame([0x46, 0x01, 0x80, 0x0a, 0x0d, 0x3e, 0x0b, 0xb8, 0x0f, 0xa0, 0x01, 0x81, 0x0a, 0x06, 0x00, 0x00, 0x00, 0x08, 0x00]),
    0x02: multiFrame([0x46, 0x02, 0x01, 0x0b, 0x01, 0xf4, 0x00, 0x00, 0x03, 0xe8]),
    0x21: multiFrame([0x46, 0x21, 0x80, 0x01, 0x00, 0xc8, 0x00, 0x00, 0x01, 0x90]),
  };
  function reply(c) {
    if (c === "ATZ" || c === "ATI") return "ELM327 v1.5 (demo)";
    if (c === "ATDP") return "AUTO, ISO 15765-4 (CAN 11/500)";
    if (c === "ATRV") {
      const dt = (Date.now() - crankAt) / 1000;
      if (crankAt && dt > 1 && dt < 2.5) return `${(9.8 + Math.random() * 0.4).toFixed(1)}V`;
      if (crankAt && dt >= 2.5) return `${(14.0 + Math.random() * 0.2).toFixed(1)}V`;
      return `${(12.5 + Math.random() * 0.1).toFixed(1)}V`;
    }
    if (c === "ATDPN") return "A6";
    if (c.startsWith("ATSH")) { header = parseInt(c.slice(4), 16); return "OK"; }
    if (header !== 0x7df && !c.startsWith("AT")) {
      const m = modules[header];
      if (!m) return "NO DATA";
      if (c === "1902FF") return m.dtcs();
      if (c === "22F197") return line([0x62, 0xf1, 0x97, ...ascii(m.name)]);
      if (c === "14FFFFFF") { codes = false; return "54"; }
      return "7F 00 11";
    }
    if (c.startsWith("06")) return mode06[parseInt(c.slice(2), 16)] || "NO DATA";
    if (c.startsWith("AT")) return "OK";
    if (c === "0100") return "41 00 BE 3F A8 13";
    if (c === "0120") return "41 20 80 05 B0 15";
    if (c === "0140") return "41 40 7A 1C 80 00";
    if (c === "0101") return codes ? "41 01 81 07 65 04" : "41 01 00 07 65 65";
    if (c === "03") return codes ? "43 02 01 71 04 20" : "43 00";
    if (c === "07") return codes ? "47 01 03 02" : "47 00";
    if (c === "0A") return codes ? "4A 01 01 71" : "4A 00";
    if (c === "04") { codes = false; return "44"; }
    if (c === "0902") return multiFrame([0x49, 0x02, 0x01, ...ascii("1HGCV1F34LA000000")]);
    if (c === "0904") return multiFrame([0x49, 0x04, 0x01, ...ascii("DEMOCAL01"), 0, 0, 0, 0, 0, 0, 0]);
    if (c === "090A") return multiFrame([0x49, 0x0a, 0x01, ...ascii("ECM-EngineControl"), 0, 0, 0]);
    if (c === "020200") return codes ? "42 02 00 01 71" : "42 02 00 00 00";
    let m = /^02([0-9A-F]{2})00$/.exec(c);
    if (m) {
      const pid = parseInt(m[1], 16);
      if (!codes || !PIDS[pid]) return "NO DATA";
      return `42 ${m[1]} 00 ${line(Array(PIDS[pid].bytes).fill(0x6a))}`;
    }
    m = /^01([0-9A-F]{2})$/.exec(c);
    if (m) {
      const pid = parseInt(m[1], 16);
      if (!PIDS[pid]) return "NO DATA";
      const bytes = live[pid] ? live[pid]() : Array(PIDS[pid].bytes).fill(0x80);
      return `41 ${m[1]} ${line(bytes)}`;
    }
    return "?";
  }
  return t;
}
