// Run with: node --test carscan/web/tests/*.test.mjs
import assert from "node:assert/strict";
import test from "node:test";
import { MID_NAMES, parseMode06, scaleUas } from "../mode06.js";
import { moduleName, parseUdsDtcs, parseUdsString, udsTargets } from "../uds.js";
import { analyzeBattery, economy, fuelFlowLph, perfStep, toCsv, tripStep } from "../drive.js";

const close = (a, b, eps = 0.01) => assert.ok(Math.abs(a - b) <= eps, `${a} != ${b}`);

test("parseMode06 reads supported MIDs and 9-byte test records", () => {
  assert.deepEqual(parseMode06("46 00 C0 00 00 01\r>").supported, [0x01, 0x02, 0x20]);
  const r = parseMode06("46 01 80 0A 0D 3E 0B B8 0F A0\r>").tests;
  assert.equal(r.length, 1);
  assert.equal(r[0].mid, 0x01);
  assert.equal(r[0].tid, 0x80);
  assert.equal(r[0].unit, "mV");
  close(r[0].value, 413.58);
  close(r[0].min, 366);
  close(r[0].max, 488);
  assert.equal(r[0].pass, true);
  assert.match(MID_NAMES[0x01], /O2/);
});

test("parseMode06 handles multi-frame, signed and unknown units, and failures", () => {
  const raw = "013\r0: 46 A2 0B 24 00 05\r1: 00 00 FF FF 21 01 96\r2: FF 38 00 00 01 F4 00\r>";
  const t = parseMode06(raw).tests;
  assert.equal(t.length, 2);
  assert.equal(t[0].value, 5);
  assert.equal(t[0].unit, "counts");
  close(t[1].value, -20);
  assert.equal(t[1].pass, false); // below min 0
  assert.deepEqual(scaleUas(0x7e, 1234), { value: 1234, unit: "" });
  assert.deepEqual(parseMode06("NO DATA\r>"), { supported: [], tests: [] });
});

test("parseUdsDtcs decodes DTC, failure type and status", () => {
  const r = parseUdsDtcs("59 02 FF 40 35 1C 2F\r>");
  assert.equal(r.dtcs.length, 1);
  assert.deepEqual(r.dtcs[0], { code: "C0035", ftb: 0x1c, text: "C0035-1C", status: 0x2f, active: true, pending: true, confirmed: true });
  const multi = "00B\r0: 59 02 FF 04 20 00\r1: 08 03 00 00 08 00 00\r>";
  assert.deepEqual(parseUdsDtcs(multi).dtcs.map((d) => d.text), ["P0420", "P0300"]);
  // supported-but-never-failed codes are skipped
  assert.deepEqual(parseUdsDtcs("59 02 FF 04 20 00 50\r>").dtcs, []);
});

test("parseUdsDtcs reports refusals and absent modules", () => {
  assert.deepEqual(parseUdsDtcs("7F 19 11\r>"), { present: true, nrc: 0x11, dtcs: [] });
  assert.deepEqual(parseUdsDtcs("7F 19 78\r59 02 FF\r>"), { present: true, nrc: null, dtcs: [] });
  assert.deepEqual(parseUdsDtcs("NO DATA\r>"), { present: false, nrc: null, dtcs: [] });
});

test("parseUdsString reads ASCII identifiers", () => {
  assert.equal(parseUdsString("62 F1 97 41 42 53 00\r>", 0xf197), "ABS");
  assert.equal(parseUdsString("7F 22 31\r>", 0xf197), null);
});

test("udsTargets sweeps 11-bit request IDs with the right reply IDs", () => {
  const t = udsTargets("1HGCV1F34LA000000");
  assert.ok(t.length > 200);
  assert.ok(!t.some((x) => x.tx === 0x7df || (x.tx >= 0x7e8 && x.tx <= 0x7ef)));
  assert.equal(t[0].tx, 0x7e0); // engine and transmission first
  assert.equal(t.find((x) => x.tx === 0x7b0).rx, 0x7b8);
  assert.equal(udsTargets("WVWZZZ1KZFW000000").find((x) => x.tx === 0x713).rx, 0x77d);
  assert.equal(moduleName(0x7e0, "Toyota / Lexus"), "Engine");
  assert.equal(moduleName(0x7b0, "Toyota / Lexus"), "ABS / brakes");
  assert.equal(moduleName(0x6f1, "Ford"), "Module 6F1");
});

test("fuel flow and economy", () => {
  close(fuelFlowLph({ maf: 10 }), 3.309);
  // diesels run lean, so air flow can't give fuel flow; only the fuel-rate PID counts
  assert.equal(fuelFlowLph({ maf: 10, diesel: true }), null);
  assert.equal(fuelFlowLph({ rate: 1.5, maf: 10, diesel: true }), 1.5);
  assert.equal(fuelFlowLph({ rate: 2.5, maf: 10 }), 2.5);
  assert.equal(fuelFlowLph({}), null);
  const e = economy(100, 6);
  close(e.l100, 6);
  close(e.mpg, 39.2, 0.05);
  assert.equal(economy(0, 1), null);
});

test("tripStep integrates distance, fuel and idle time", () => {
  let trip = null;
  trip = tripStep(trip, { t: 0, speed: 36, lph: 3.6 });
  trip = tripStep(trip, { t: 10, speed: 36, lph: 3.6 });
  trip = tripStep(trip, { t: 20, speed: 0, lph: 0.8 });
  close(trip.km, 0.15);
  close(trip.fuelL, 0.01 + 0.0061, 0.001);
  assert.equal(trip.seconds, 20);
  assert.equal(trip.maxSpeed, 36);
  close(trip.idleSeconds, 0);
  trip = tripStep(trip, { t: 30, speed: 0, lph: 0.8 });
  close(trip.idleSeconds, 10);
  // a long gap (stalled polling, reconnect) is skipped, not integrated
  const before = trip.km;
  trip = tripStep(trip, { t: 90, speed: 100, lph: 8 });
  assert.equal(trip.km, before);
  trip = tripStep(trip, { t: 91, speed: 100, lph: 8 });
  close(trip.km - before, 100 / 3600, 0.001);
});

test("perfStep times 0-60, 0-100 and the quarter mile from a standstill", () => {
  let s = perfStep(null, { t: 0, speed: 0 });
  assert.equal(s.phase, "armed");
  for (let t = 1; t <= 13; t++) s = perfStep(s, { t, speed: 20 * t });
  close(s.results.t60, 4.828);
  close(s.results.t100, 5.0);
  close(s.results.quarter, 12.03, 0.05);
  assert.ok(s.results.trap > 230 && s.results.trap < 245);
  assert.equal(s.phase, "done");
});

test("perfStep waits for a stop and resets when the car stops early", () => {
  let s = perfStep(null, { t: 0, speed: 30 });
  assert.equal(s.phase, "waiting");
  s = perfStep(s, { t: 1, speed: 0 });
  s = perfStep(s, { t: 2, speed: 20 });
  assert.equal(s.phase, "running");
  s = perfStep(s, { t: 3, speed: 0 });
  assert.equal(s.phase, "armed");
  assert.equal(s.results.t60, null);
});

test("analyzeBattery grades resting, cranking and charging voltage", () => {
  const r = analyzeBattery(12.6, [12.6, 12.5, 10.2, 9.9, 11.8, 13.9, 14.2, 14.1]);
  assert.equal(r.resting.grade, "good");
  assert.equal(r.crank.value, 9.9);
  assert.equal(r.crank.grade, "good");
  close(r.charging.value, 14.07);
  assert.equal(r.charging.grade, "good");
  const weak = analyzeBattery(11.9, [11.9, 8.7, 12.4, 12.6, 12.7]);
  assert.equal(weak.resting.grade, "weak");
  assert.equal(weak.crank.grade, "weak");
  assert.equal(weak.charging.grade, "low");
  assert.equal(analyzeBattery(12.5, [12.5, 12.5, 12.4]).crank.grade, "none");
});

test("toCsv writes one column per sensor, in the chosen units", () => {
  const rec = { pids: [0x0c, 0x0d], rows: [{ t: 0, v: { 12: 800, 13: 0 } }, { t: 1.5, v: { 12: 900 } }] };
  assert.equal(toCsv(rec, "metric"), "time_s,Engine RPM (rpm),Vehicle speed (km/h)\n0.0,800,0\n1.5,900,\n");
  assert.match(toCsv(rec, "us").split("\n")[0], /Vehicle speed \(mph\)/);
});
