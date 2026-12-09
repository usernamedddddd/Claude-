// Run with: node --test carscan/web/tests/*.test.mjs
import assert from "node:assert/strict";
import test from "node:test";
import {
  buildReport, cleanResponse, convert, decodePid, decodeReadiness, decodeVin, describeDtc, frames,
  parseDtcs, parseMode09, parseMode09Strings, parseSupported, parseVin, readinessVerdict, responseBytes, yearText,
} from "../logic.js";

test("cleanResponse drops prompts, echoes and status words", () => {
  assert.deepEqual(cleanResponse("SEARCHING...\r41 0C 1A F8\r\r>"), ["410C1AF8"]);
  assert.deepEqual(cleanResponse("NO DATA\r\r>"), []);
  assert.deepEqual(cleanResponse("?\r>"), []);
  assert.deepEqual(cleanResponse("UNABLE TO CONNECT\r>"), []);
  assert.deepEqual(cleanResponse("BUS INIT: ...OK\r41 05 7B\r>"), ["41057B"]);
  assert.deepEqual(cleanResponse(""), []);
});

test("frames joins CAN multi-frame messages", () => {
  const raw = "014\r0: 49 02 01 31 47 31\r1: 4A 43 35 34 34 34 52\r2: 37 32 35 32 33 36 37\r>";
  const f = frames(raw);
  assert.equal(f.length, 1);
  assert.equal(f[0].length, 20);
  assert.deepEqual(f[0].slice(0, 3), [0x49, 0x02, 0x01]);
});

test("frames keeps one message per ECU line", () => {
  assert.deepEqual(frames("41 0D 32\r41 0D 33\r>"), [[0x41, 0x0d, 0x32], [0x41, 0x0d, 0x33]]);
});

test("responseBytes finds data for a mode/pid and tolerates errors", () => {
  assert.deepEqual(responseBytes("41 0C 1A F8\r>", 1, 0x0c), [0x1a, 0xf8]);
  assert.equal(responseBytes("NO DATA\r>", 1, 0x0c), null);
  // freeze frame reply carries the frame number before the data
  assert.deepEqual(responseBytes("42 05 00 7B\r>", 2, 0x05), [0x7b]);
});

test("decodePid applies standard formulas", () => {
  assert.equal(decodePid(0x0c, [0x1a, 0xf8]), 1726);
  assert.equal(decodePid(0x05, [0x7b]), 83);
  assert.equal(decodePid(0x0d, [0x32]), 50);
  assert.equal(Math.round(decodePid(0x04, [0xff])), 100);
  assert.equal(decodePid(0x42, [0x36, 0xb0]), 14);
  assert.equal(decodePid(0x06, [0x80]), 0);
  assert.equal(decodePid(0x0c, []), null);
  assert.equal(decodePid(0x99, [1]), null);
});

test("convert switches to US units", () => {
  assert.deepEqual(convert(100, "°C", "us"), { value: 212, unit: "°F" });
  assert.equal(Math.round(convert(100, "km/h", "us").value), 62);
  assert.deepEqual(convert(5, "%", "us"), { value: 5, unit: "%" });
  assert.deepEqual(convert(100, "°C", "metric"), { value: 100, unit: "°C" });
});

test("parseSupported reads the 32-bit PID bitmap", () => {
  const pids = parseSupported(0x00, [0xbe, 0x1f, 0xa8, 0x13]);
  for (const p of [0x01, 0x03, 0x04, 0x05, 0x06, 0x07, 0x0c, 0x0d, 0x0e, 0x0f, 0x10, 0x11, 0x13, 0x15, 0x1c, 0x1f, 0x20]) {
    assert.ok(pids.includes(p), `missing ${p.toString(16)}`);
  }
  assert.ok(!pids.includes(0x02));
  assert.deepEqual(parseSupported(0x20, [0x80, 0, 0, 0]), [0x21]);
});

test("parseDtcs handles legacy, CAN, multiple ECUs and padding", () => {
  assert.deepEqual(parseDtcs("43 01 33 00 00 00 00\r>", 3), ["P0133"]);
  assert.deepEqual(parseDtcs("43 02 01 33 C1 00\r>", 3), ["P0133", "U0100"]);
  assert.deepEqual(parseDtcs("43 01 01 71\r43 01 01 71\r>", 3), ["P0171"]);
  assert.deepEqual(parseDtcs("43 00\r>", 3), []);
  assert.deepEqual(parseDtcs("NO DATA\r>", 3), []);
  assert.deepEqual(parseDtcs("47 01 04 20\r>", 7), ["P0420"]);
  assert.deepEqual(parseDtcs("4A 01 93 00\r>", 0x0a), ["B1300"]);
  const multi = "00A\r0: 43 04 01 33 03 00\r1: 04 20 41 23 00 00 00\r>";
  assert.deepEqual(parseDtcs(multi, 3), ["P0133", "P0300", "P0420", "C0123"]);
});

test("decodeReadiness reports MIL, count and monitors", () => {
  // MIL on, 2 codes, spark; misfire+fuel+comp supported, fuel incomplete; cat, evap, O2, heater supported; evap incomplete
  const r = decodeReadiness([0x82, 0x27, 0x65, 0x04]);
  assert.equal(r.mil, true);
  assert.equal(r.dtcCount, 2);
  assert.equal(r.ignition, "spark");
  const by = Object.fromEntries(r.monitors.map((m) => [m.name, m.status]));
  assert.equal(by["Misfire"], "ready");
  assert.equal(by["Fuel system"], "incomplete");
  assert.equal(by["Catalyst"], "ready");
  assert.equal(by["Evaporative system"], "incomplete");
  assert.equal(by["EGR / VVT"], "na");
  assert.equal(decodeReadiness([1, 2]), null);
});

test("readinessVerdict follows inspection rules", () => {
  const r = decodeReadiness([0x00, 0x07, 0x65, 0x04]);
  assert.equal(readinessVerdict(r, 2015).verdict, "pass"); // one incomplete allowed for 2001+
  const two = decodeReadiness([0x00, 0x07, 0x65, 0x24]);
  assert.equal(readinessVerdict(two, 2015).verdict, "not ready");
  assert.equal(readinessVerdict(two, 1999).verdict, "pass");
  const mil = decodeReadiness([0x81, 0x07, 0x65, 0x00]);
  assert.equal(readinessVerdict(mil, 2015).verdict, "fail");
});

test("parseVin reads CAN and legacy replies", () => {
  const can = "014\r0: 49 02 01 31 47 31\r1: 4A 43 35 34 34 34 52\r2: 37 32 35 32 33 36 37\r>";
  assert.equal(parseVin(can), "1G1JC5444R7252367");
  const legacy = "49 02 01 00 00 00 31\r49 02 02 47 31 4A 43\r49 02 03 35 34 34 34\r49 02 04 52 37 32 35\r49 02 05 32 33 36 37\r>";
  assert.equal(parseVin(legacy), "1G1JC5444R7252367");
  assert.equal(parseVin("NO DATA\r>"), null);
  // engine and transmission both answer; the transmission's reply is short
  assert.equal(parseVin(`${can}\r49 02 01 00 00 41 42`), "1G1JC5444R7252367");
});

test("parseMode09 and strings give ECU name and calibration IDs", () => {
  const ecu = "017\r0: 49 0A 01 45 43 4D\r1: 00 2D 45 6E 67 69 6E\r2: 65 43 6F 6E 74 72 6F\r3: 6C 00 00 00 00 00 00\r>";
  assert.deepEqual(parseMode09Strings(ecu, 0x0a), ["ECM", "-EngineControl"]);
  assert.deepEqual(parseMode09("49 0A 01 41 42\r>", 0x0a), [0x41, 0x42]);
  assert.deepEqual(parseMode09Strings("NO DATA\r>", 0x04), []);
});

test("decodeVin finds year and maker", () => {
  // OBD2 cars are 1996+, so "R" with a digit in position 7 means 2024, not 1994
  assert.deepEqual(decodeVin("1G1JC5444R7252367"), { year: 2024, maker: "Chevrolet" });
  assert.equal(decodeVin("WVWZZZ1KZFW000000").year, 2015);
  const both = decodeVin("1G1JC5444W7252367"); // W = 1998 or 2028; 2028 is in the future
  assert.equal(both.year, 1998);
  assert.equal(both.altYear, undefined);
  const amb = decodeVin("1G1JC5444V7252367", new Date(2026, 5, 1)); // V = 1997 or 2027
  assert.equal(yearText(amb), "1997 or 2027");
  assert.equal(decodeVin("5YJ3E1EA7KF317000").year, 2019);
  assert.equal(decodeVin("5YJ3E1EA7KF317000").maker, "Tesla");
  assert.equal(decodeVin("JTDKBRFU0P3000000").year, 2023);
  assert.equal(decodeVin("short"), null);
  assert.equal(decodeVin("1G1JC5444R72523IO"), null);
});

test("describeDtc gives specific or system descriptions", () => {
  assert.match(describeDtc("P0301"), /cylinder 1/i);
  assert.match(describeDtc("P0420"), /catalyst/i);
  assert.match(describeDtc("P0599"), /speed|idle/i);
  assert.match(describeDtc("P1234"), /manufacturer/i);
  assert.match(describeDtc("U0100"), /ECM|engine control/i);
  assert.match(describeDtc("B1300"), /body/i);
});

test("buildReport summarizes a scan", () => {
  const text = buildReport({
    vin: "1G1JC5444R7252367", vinInfo: { year: 2024, maker: "Chevrolet" },
    dtcs: { stored: ["P0420"], pending: [], permanent: [] },
    readiness: decodeReadiness([0x81, 0x07, 0x65, 0x00]), time: new Date(Date.UTC(2026, 11, 9)),
  });
  assert.match(text, /1G1JC5444R7252367/);
  assert.match(text, /P0420/);
  assert.match(text, /MIL.*ON/i);
  assert.ok(!text.includes("undefined"));
  assert.ok(buildReport({}).length > 0);
  const sys = buildReport({ modules: [
    { name: "ABS / brakes", tx: 0x7b0, dtcs: [{ code: "C0035", text: "C0035-1C" }], nrc: null },
    { name: "Transmission", tx: 0x7e1, dtcs: [], nrc: 0x11 },
  ] });
  assert.match(sys, /ABS \/ brakes \(7B0\): 1 code/);
  assert.match(sys, /C0035-1C/);
  assert.match(sys, /Transmission \(7E1\): codes not readable/);
});
