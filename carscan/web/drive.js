// Driving math: fuel economy, trip computer, performance timer, battery test, CSV export.
import { PIDS, convert } from "./logic.js";

// Fuel flow from the fuel-rate PID if present, else from MAF at the gasoline stoichiometric
// ratio. Diesels run far leaner than stoichiometric, so MAF can't estimate their fuel.
export function fuelFlowLph({ rate, maf, diesel = false }) {
  if (rate != null) return rate;
  if (maf == null || diesel) return null;
  return (maf / (14.7 * 740)) * 3600; // 740 g per litre of gasoline
}

export function economy(speedKmh, lph) {
  if (!(speedKmh >= 1) || lph == null) return null;
  const l100 = (lph / speedKmh) * 100;
  return { l100, mpg: l100 > 0 ? 235.215 / l100 : Infinity };
}

// Trapezoid integration between samples. t in seconds, speed in km/h.
export function tripStep(trip, { t, speed, lph }) {
  if (!trip) return { start: t, last: { t, speed, lph }, km: 0, fuelL: 0, seconds: 0, idleSeconds: 0, maxSpeed: speed || 0 };
  const dt = t - trip.last.t;
  if (!(dt > 0)) return trip;
  if (dt > 30) return { ...trip, last: { t, speed, lph }, start: trip.start + dt }; // polling gap: skip it
  const avgSpeed = ((trip.last.speed || 0) + (speed || 0)) / 2;
  const avgFlow = lph != null && trip.last.lph != null ? (trip.last.lph + lph) / 2 : null;
  return {
    ...trip,
    last: { t, speed, lph },
    km: trip.km + (avgSpeed * dt) / 3600,
    fuelL: trip.fuelL + (avgFlow != null ? (avgFlow * dt) / 3600 : 0),
    seconds: t - trip.start,
    idleSeconds: trip.idleSeconds + ((trip.last.speed || 0) < 1 && (speed || 0) < 1 ? dt : 0),
    maxSpeed: Math.max(trip.maxSpeed, speed || 0),
  };
}

const MPH60 = 96.56064;
const QUARTER_M = 402.336;
const empty = () => ({ t60: null, t100: null, quarter: null, trap: null });

// Timer that arms at a standstill, starts when the car moves, and records 0-60 mph,
// 0-100 km/h and the quarter mile (time and trap speed). Crossings are interpolated.
export function perfStep(s, { t, speed }) {
  if (!s) return { phase: speed < 1 ? "armed" : "waiting", last: { t, speed }, startT: null, meters: 0, results: empty() };
  const prev = s.last;
  const next = { ...s, last: { t, speed } };
  if (s.phase === "waiting" || s.phase === "done") {
    return speed < 1 ? { ...next, phase: "armed", results: s.phase === "done" ? s.results : empty() } : next;
  }
  if (s.phase === "armed") {
    if (speed < 1) return next;
    next.phase = "running";
    next.startT = prev.t; // last moment the car was still
    next.meters = 0;
    next.results = empty();
  } else if (speed < 1) {
    return { ...next, phase: "armed", meters: 0, results: empty() };
  }
  const r = { ...next.results };
  const cross = (target) => prev.t + ((target - prev.speed) / (speed - prev.speed)) * (t - prev.t) - next.startT;
  if (r.t60 == null && speed >= MPH60) r.t60 = cross(MPH60);
  if (r.t100 == null && speed >= 100) r.t100 = cross(100);
  const seg = (((prev.speed + speed) / 2) * (t - prev.t)) / 3.6;
  if (r.quarter == null && next.meters + seg >= QUARTER_M) {
    const f = (QUARTER_M - next.meters) / seg;
    r.quarter = prev.t + f * (t - prev.t) - next.startT;
    r.trap = prev.speed + f * (speed - prev.speed);
  }
  next.meters += seg;
  next.results = r;
  if (r.t60 != null && r.t100 != null && r.quarter != null) next.phase = "done";
  return next;
}

// resting: volts with the engine off. samples: volts read quickly while starting the engine.
export function analyzeBattery(resting, samples) {
  const grade = (v, good, low) => (v >= good ? "good" : v >= low ? "low" : "weak");
  const min = Math.min(...samples);
  const tail = samples.slice(-3);
  const charging = tail.reduce((a, b) => a + b, 0) / tail.length;
  const cranked = min < resting - 0.3;
  return {
    resting: { value: resting, grade: grade(resting, 12.4, 12.0) },
    crank: { value: min, grade: cranked ? (min >= 9.6 ? "good" : "weak") : "none" },
    charging: { value: charging, grade: charging > 14.8 ? "high" : charging >= 13.2 ? "good" : "low" },
  };
}

export function toCsv(rec, units) {
  const cols = rec.pids.map((p) => {
    const unit = convert(0, PIDS[p].unit, units).unit;
    return unit ? `${PIDS[p].name} (${unit})` : PIDS[p].name;
  });
  const lines = [["time_s", ...cols].join(",")];
  for (const row of rec.rows) {
    const vals = rec.pids.map((p) => (row.v[p] == null ? "" : String(Number(convert(row.v[p], PIDS[p].unit, units).value.toFixed(2)))));
    lines.push([row.t.toFixed(1), ...vals].join(","));
  }
  return `${lines.join("\n")}\n`;
}
