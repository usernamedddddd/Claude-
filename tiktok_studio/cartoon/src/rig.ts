// A true 3D cartoon person: sculpted hair, bending sleeves and legs, hands, a drawn face wrapped on the head.
// Units are metres, feet on y = 0, facing +z. `pose()` moves everything for one frame; nothing keeps state.
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { NOINK } from "./skill/ink";
import { CHAR, twoTone } from "./skill/shade";
import type { Spec } from "./cast";

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), { clamp, lerp } = THREE.MathUtils;
export const RIM = { value: new THREE.Vector3(0.25, 0.3, 0.5) };
const rnd = (a: number, b = 0) => { const v = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return v - Math.floor(v); };
const smooth = (x: number) => { const u = clamp(x, 0, 1); return u * u * (3 - 2 * u); };

const mats = new Map<string, THREE.Material>();
/** two-tone cloth, skin or gloss (hair, leather, metal), all with a coloured light on the silhouette */
export const mat = (color: string, gloss = 0, side: THREE.Side = THREE.FrontSide) => {
  const key = `${color}|${gloss}|${side}`; let m = mats.get(key);
  if (!m) {
    const c = new THREE.Color(color), t = twoTone(gloss ? new THREE.MeshPhongMaterial({ color, side, shininess: 34, specular: c.clone().lerp(new THREE.Color("#ffffff"), 0.35).multiplyScalar(gloss * 0.8) })
      : new THREE.MeshLambertMaterial({ color, side }));
    const base = t.onBeforeCompile;
    t.onBeforeCompile = (sh, r) => {
      base.call(t, sh, r); sh.uniforms.uRim = RIM;
      sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nuniform vec3 uRim;")
        .replace("#include <opaque_fragment>", "float rimK = pow(1.0 - max(dot(normal, normalize(vViewPosition)), 0.0), 3.2); outgoingLight += uRim * rimK * (0.35 + 0.65 * smoothstep(-0.2, 0.7, normal.y));\n#include <opaque_fragment>");
    };
    t.customProgramCacheKey = () => "rig1" + (gloss ? "g" : "");
    mats.set(key, (m = t));
  }
  return m;
};

const RAD = 12;
type Tube = { w: (t: number) => number; h?: (t: number) => number; out?: (p: THREE.Vector3) => THREE.Vector3; seg?: number };
/** a round-ended tube along a curve; w and h are its half width and half thickness, `out` says which way is "up" on it */
const fillTube = (g: THREE.BufferGeometry, c: THREE.Curve<THREE.Vector3>, o: Tube) => {
  const seg = o.seg ?? 14, rows = seg + 5, n = rows * (RAD + 1);
  let P = g.getAttribute("position") as THREE.BufferAttribute, N = g.getAttribute("normal") as THREE.BufferAttribute;
  if (!P) {
    P = new THREE.BufferAttribute(new Float32Array(n * 3), 3); N = new THREE.BufferAttribute(new Float32Array(n * 3), 3);
    g.setAttribute("position", P); g.setAttribute("normal", N); g.setAttribute("uv", new THREE.BufferAttribute(new Float32Array(n * 2), 2));
    const ix: number[] = [];
    for (let i = 0; i < rows - 1; i++) for (let j = 0; j < RAD; j++) { const a = i * (RAD + 1) + j, d = a + RAD + 1; ix.push(a, d, a + 1, a + 1, d, d + 1); }
    g.setIndex(ix);
  }
  const cap = [[1, 0.02], [0.72, 0.7]];
  for (let i = 0; i < rows; i++) {
    const e0 = i < 2 ? i : -1, e1 = i > rows - 3 ? rows - 1 - i : -1, t = clamp((i - 2) / seg, 0, 1);
    const p = c.getPoint(t), T = c.getTangent(clamp(t, 0.001, 0.999)), w0 = o.w(t), h0 = o.h ? o.h(t) : w0, e = e0 >= 0 ? cap[e0] : e1 >= 0 ? cap[e1] : [0, 1];
    p.addScaledVector(T, (e0 >= 0 ? -1 : 1) * e[0] * Math.min(w0, h0));
    const U = o.out ? o.out(p) : Math.abs(T.z) < 0.9 ? V(0, 0, 1) : V(1, 0, 0), Nn = U.addScaledVector(T, -U.dot(T)).normalize(), B = V().crossVectors(T, Nn);
    for (let j = 0; j <= RAD; j++) {
      const a = (j / RAD) * Math.PI * 2, cs = Math.cos(a), sn = Math.sin(a), k = i * (RAD + 1) + j;
      P.setXYZ(k, p.x + (B.x * cs * w0 + Nn.x * sn * h0) * e[1], p.y + (B.y * cs * w0 + Nn.y * sn * h0) * e[1], p.z + (B.z * cs * w0 + Nn.z * sn * h0) * e[1]);
      const q = V().addScaledVector(B, cs / w0).addScaledVector(Nn, sn / h0).normalize().addScaledVector(T, e0 >= 0 ? -e[0] * 1.4 : e1 >= 0 ? e[0] * 1.4 : 0).normalize();
      N.setXYZ(k, q.x, q.y, q.z);
    }
  }
  P.needsUpdate = N.needsUpdate = true;
  return g;
};
const curve = (...p: THREE.Vector3[]) => new THREE.CatmullRomCurve3(p, false, "centripetal");
const tube = (pts: THREE.Vector3[], o: Tube) => fillTube(new THREE.BufferGeometry(), curve(...pts), o);

// ---- head ----
const HR = V(0.232, 0.262, 0.232);
/** a sphere point to the head's surface: jaw a little narrower, back of the skull fuller */
const skull = (d: THREE.Vector3, k = 1) => { const j = d.y < 0 ? 1 - 0.16 * Math.pow(-d.y, 1.4) : 1; return V(d.x * HR.x * j * k, d.y * HR.y * k, d.z * HR.z * k * (d.z < 0 ? 1.04 : j)); };
const dir = (yaw: number, pitch: number) => V(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch));
const onHead = (yaw: number, pitch: number, k = 1) => skull(dir(yaw, pitch), k);
const bend = (g: THREE.BufferGeometry, k: number) => {
  const p = g.getAttribute("position"); for (let i = 0; i < p.count; i++) { const v = skull(V().fromBufferAttribute(p, i).normalize(), k); p.setXYZ(i, v.x, v.y, v.z); }
  g.computeVertexNormals(); return g;
};
const D = Math.PI / 180, away = (p: THREE.Vector3) => p.clone().normalize();

/** hair in head space: every style is real geometry, so it catches light and turns with the head */
const hairGeo = (style: string): THREE.BufferGeometry[] => {
  const out: THREE.BufferGeometry[] = [], cap = (from: number, k: number) => out.push(bend(new THREE.SphereGeometry(1, 40, 24, 0, Math.PI * 2, 0, from * D).rotateX(-0.42), k));
  if (style === "bald") return out;
  if (style === "locs") {
    cap(82, 1.05);  // every loc starts at the middle part and falls over the side it is on
    for (const e of [-1, 1]) for (let r = 0; r < 3; r++) for (let i = 0; i < 13; i++) {
      const v = (i + 0.33 * r) / 12.7, y = e * lerp(40, 176, v) * D, j = rnd(i + 13 * r, e + 4), px = lerp(43, 128, v), roots = px <= 90 ? onHead(e * (3 + r * 9) * D, px * D, 1.06) : onHead(e * (177 - r * 9) * D, (180 - px) * D, 1.06);
      const mid = onHead(y * (0.52 + 0.12 * r), (lerp(38, 44, v) - r * 5) * D, 1.13 + 0.035 * r), ear = onHead(y, (6 - r * 2) * D, 1.15 + 0.05 * (r % 2) + 0.03 * j), l = 0.21 + 0.1 * j + 0.05 * v;
      out.push(tube([roots, mid, ear, V(Math.sin(y) * (0.295 + 0.03 * (r % 2)), ear.y - l * 0.6, Math.cos(y) * 0.27), V(Math.sin(y) * (0.275 + 0.05 * j), ear.y - l, Math.cos(y) * 0.255 + 0.02 * j)], { w: (t) => 0.0265 - 0.007 * t + 0.002 * Math.sin(t * 40 + i * 2), seg: 24 }));
    }
  } else if (style === "long") {
    cap(88, 1.075);
    for (let s = -1; s <= 1; s += 2) for (let i = 0; i < 9; i++) {
      const u = i / 8, y = s * lerp(26, 172, u) * D, wv = 0.02 * Math.sin(i * 2.1);
      out.push(tube([onHead(s * 5 * D, lerp(66, 80, u) * D, 1.06), onHead(y * 0.75, lerp(38, 30, u) * D, 1.13), onHead(y, -4 * D, 1.19), V(Math.sin(y) * (0.3 + wv), -0.34, Math.cos(y) * 0.22 - 0.03), V(Math.sin(y) * (0.25 - wv), -0.5 - 0.05 * rnd(i, s), Math.cos(y) * 0.2 + 0.02)],
        { w: (t) => 0.07 * (0.45 + 0.9 * Math.sin(Math.PI * Math.min(1, t * 0.82 + 0.12))), h: (t) => 0.03 * (1 - 0.6 * t) + 0.006, out: away, seg: 22 }));
    }
  } else if (style === "curly") {
    cap(82, 1.06);
    for (let i = 0; i < 95; i++) { const p = Math.acos(1 - 1.12 * ((i + 0.5) / 95)), y = i * 2.39996, q = V(Math.sin(p) * Math.cos(y), Math.cos(p), Math.sin(p) * Math.sin(y)).applyAxisAngle(V(1, 0, 0), -0.42); out.push(new THREE.SphereGeometry(0.052 + 0.016 * rnd(i), 12, 9).translate(...skull(q, 1.14).toArray())); }
  } else if (style === "spiky" || style === "swoop") {
    cap(86, 1.06);
    for (let i = 0; i < 17; i++) {
      const u = i / 16, y = lerp(-150, 100, u) * D, up = lerp(1.18, 1.3, Math.sin(u * Math.PI));
      out.push(tube([onHead(120 * D, 62 * D, 1.05), onHead(y * 0.4 + 0.3, 72 * D, up), onHead(y, 40 * D, up), onHead(y - 0.18, (Math.abs(y) < 0.9 ? 24 : 0) * D, 1.16)],
        { w: (t) => 0.062 * (0.5 + 0.9 * Math.sin(Math.PI * t)) * (1 - 0.4 * t), h: (t) => 0.036 * (1 - 0.75 * t) + 0.004, out: away, seg: 18 }));
    }
  } else {
    cap(style === "bun" ? 88 : 83, 1.045);
    if (style === "bun") out.push(new THREE.SphereGeometry(0.1, 24, 18).scale(1, 0.86, 1).translate(0, 0.3, -0.1), new THREE.TorusGeometry(0.066, 0.018, 10, 24).rotateX(Math.PI / 2 - 0.3).translate(0, 0.235, -0.075));
    else for (let i = 0; i < 330; i++) { const p = Math.acos(1 - 1.05 * ((i + 0.5) / 330)), y = i * 2.39996, q = V(Math.sin(p) * Math.cos(y), Math.cos(p), Math.sin(p) * Math.sin(y)).applyAxisAngle(V(1, 0, 0), -0.42); out.push(new THREE.SphereGeometry(0.023, 8, 6).translate(...skull(q, 1.05).toArray())); }
  }
  return out;
};

export type Face = { brow: number; tilt: number; lid: number; low: number; eye: number; mouth: "flat" | "smile" | "grin" | "frown" | "o" | "wavy" | "smirk"; open: number; tear?: boolean };
export const FACES: Record<string, Face> = {
  neutral: { brow: 0, tilt: 0.05, lid: 0.26, low: 0, eye: 1, mouth: "flat", open: 0 }, smug: { brow: 0.1, tilt: 0.22, lid: 0.48, low: 0.1, eye: 1, mouth: "smirk", open: 0 },
  happy: { brow: 0.5, tilt: -0.12, lid: 0.05, low: 0.2, eye: 1, mouth: "grin", open: 0.6 }, sad: { brow: 0.15, tilt: -0.55, lid: 0.4, low: 0, eye: 1, mouth: "frown", open: 0, tear: true },
  angry: { brow: -0.5, tilt: 0.75, lid: 0.34, low: 0.14, eye: 1, mouth: "frown", open: 0.25 }, shocked: { brow: 1, tilt: -0.15, lid: 0, low: 0, eye: 1.14, mouth: "o", open: 0.8 },
  scared: { brow: 0.8, tilt: -0.5, lid: 0, low: 0, eye: 1.05, mouth: "wavy", open: 0.1 }, sleeping: { brow: 0.1, tilt: -0.15, lid: 1, low: 0, eye: 1, mouth: "flat", open: 0 },
};
const TX = 768;
/** the face on a 768 px sheet covering +-72 deg across and -62..+50 deg up */
const drawFace = (g: CanvasRenderingContext2D, F: Face, s: { blink: number; lx: number; ly: number; open: number; skin: string; hair: string; lashes: boolean; beard: boolean }) => {
  const px = (yaw: number) => TX / 2 + (yaw / 72) * (TX / 2), py = (p: number) => ((50 - p) / 112) * TX, ink = "#1b1018";
  g.clearRect(0, 0, TX, TX); g.lineCap = g.lineJoin = "round";
  const lidC = new THREE.Color(s.skin).multiplyScalar(0.72).getStyle();
  if (s.beard) {
    g.fillStyle = s.hair; g.beginPath(); g.moveTo(px(-60), py(-8)); g.quadraticCurveTo(px(-52), py(-34), px(-25), py(-31)); g.quadraticCurveTo(px(-19), py(-20), px(0), py(-19)); g.quadraticCurveTo(px(19), py(-20), px(25), py(-31)); g.quadraticCurveTo(px(52), py(-34), px(60), py(-8));
    g.lineTo(px(66), py(-62)); g.lineTo(px(-66), py(-62)); g.closePath(); g.globalAlpha = 0.93; g.fill(); g.globalAlpha = 1;
    g.fillStyle = s.skin; g.beginPath(); g.ellipse(px(0), py(-28), 64, 30, 0, 0, 7); g.fill();
  }
  for (const e of [-1, 1]) {
    const x = px(e * 23), y = py(3), w = 66 * F.eye, h = 76 * F.eye, lid = Math.max(F.lid, s.blink);
    if (lid > 0.93) { g.strokeStyle = ink; g.lineWidth = 11; g.beginPath(); g.arc(x, y - 22, w * 0.95, 0.5, Math.PI - 0.5); g.stroke(); }
    else {
      g.save(); g.beginPath(); g.ellipse(x, y, w, h, 0, 0, 7); g.fillStyle = "#fffaf0"; g.fill(); g.lineWidth = 9; g.strokeStyle = ink; g.stroke(); g.clip();
      const ix = x + s.lx * 27, iy = y + 6 - s.ly * 24; g.fillStyle = "#2a1510"; g.beginPath(); g.ellipse(ix, iy, 31, 35, 0, 0, 7); g.fill(); g.fillStyle = "#6b3a1f"; g.beginPath(); g.ellipse(ix, iy + 9, 20, 20, 0, 0, 7); g.fill();
      g.fillStyle = "#120808"; g.beginPath(); g.ellipse(ix, iy, 16, 18, 0, 0, 7); g.fill(); g.fillStyle = "#fff"; g.beginPath(); g.ellipse(ix + 11, iy - 13, 9, 10, 0, 0, 7); g.fill();
      g.fillStyle = lidC; g.strokeStyle = ink; g.lineWidth = 10; const top = y - h + 2 * h * lid, k = e * F.tilt * 30;  // upper lid, slanted with the mood
      g.beginPath(); g.moveTo(x - w - 12, y - h - 20); g.lineTo(x + w + 12, y - h - 20); g.lineTo(x + w + 12, top - k); g.quadraticCurveTo(x, top - 14, x - w - 12, top + k); g.closePath(); g.fill(); g.stroke();
      if (F.low) { g.beginPath(); g.moveTo(x - w - 9, y + h + 20); g.lineTo(x + w + 9, y + h + 20); g.lineTo(x + w + 9, y + h - 2 * h * F.low); g.quadraticCurveTo(x, y + h - 2 * h * F.low - 14, x - w - 9, y + h - 2 * h * F.low); g.closePath(); g.fill(); g.stroke(); }
      g.restore();
      if (s.lashes) { g.strokeStyle = ink; g.lineWidth = 8; for (const [a, b] of [[0.75, 24], [1, 30], [1.25, 24]]) { const t = -Math.PI / 2 + e * a; g.beginPath(); g.moveTo(x + Math.cos(t) * w, y + Math.sin(t) * h * (1 - lid)); g.lineTo(x + Math.cos(t) * (w + b), y + Math.sin(t) * h * (1 - lid) - b * 0.4); g.stroke(); } }
    }
    g.strokeStyle = s.hair === "#D8D8D8" ? "#c4c4c4" : "#160c0a"; g.lineWidth = s.lashes ? 13 : 19;  // brow
    const by = py(27) - F.brow * 26, t = e * F.tilt * 40; g.beginPath(); g.moveTo(x - 58, by + t + 7); g.quadraticCurveTo(x, by - 17, x + 58, by - t + 7); g.stroke();
    if (F.tear) { g.fillStyle = "#a9defa"; g.strokeStyle = "#4b8fc0"; g.lineWidth = 4; g.beginPath(); g.ellipse(x + e * 20, y + h + 16, 11, 17, 0, 0, 7); g.fill(); g.stroke(); }
  }
  g.strokeStyle = new THREE.Color(s.skin).multiplyScalar(0.42).getStyle(); g.lineWidth = 7; g.beginPath(); g.arc(px(0), py(-9), 17, 0.35, Math.PI - 0.35); g.stroke();
  const mx = px(0), my = py(-28), o = Math.max(F.open * 0.6, s.open), lip = "#5b2430"; g.strokeStyle = ink; g.lineWidth = 10;
  const mouth = (w: number, up: number, h: number) => { const path = () => { g.beginPath(); g.moveTo(mx - w, my - up); g.quadraticCurveTo(mx, my + up - h * 0.12, mx + w, my - up); g.quadraticCurveTo(mx, my + up + h * 2, mx - w, my - up); g.closePath(); }; path(); g.fillStyle = "#3a0f18"; g.fill();
    g.save(); g.clip(); g.fillStyle = "#fffaf0"; g.fillRect(mx - w, my - up - 30, 2 * w, 30 + up + Math.min(15, h * 0.5)); g.fillStyle = "#d9606b"; g.beginPath(); g.ellipse(mx, my + up + h * 1.05, w * 0.55, h * 0.55, 0, 0, 7); g.fill(); g.restore(); path(); g.stroke(); };
  if (o > 0.12) mouth(F.mouth === "o" ? 30 : F.mouth === "grin" ? 72 : 46, F.mouth === "grin" ? 20 : F.mouth === "frown" ? -11 : 4, 14 + 42 * o);
  else { g.strokeStyle = s.lashes ? lip : ink; g.beginPath(); const c = { flat: 0, smile: 18, grin: 22, frown: -20, o: 0, wavy: 0, smirk: 10 }[F.mouth];
    if (F.mouth === "wavy") { g.moveTo(mx - 48, my); for (let i = 1; i <= 6; i++) g.lineTo(mx - 48 + i * 16, my + (i % 2 ? -9 : 7)); } else { g.moveTo(mx - 45, my - c * 0.5 + (F.mouth === "smirk" ? 9 : 0)); g.quadraticCurveTo(mx, my + c, mx + 45, my - c * 0.5 - (F.mouth === "smirk" ? 15 : 0)); } g.stroke(); }
};

// ---- body ----
const profile = (rows: [number, number][]) => rows.map(([r, y]) => new THREE.Vector2(r, y));
const TORSO: [number, number][] = [[0.001, 0.66], [0.145, 0.665], [0.172, 0.72], [0.166, 0.83], [0.176, 0.96], [0.188, 1.06], [0.168, 1.135], [0.11, 1.175], [0.062, 1.19], [0.001, 1.192]];
const DRESS: [number, number][] = [[0.001, 0.46], [0.27, 0.46], [0.235, 0.6], [0.17, 0.76], [0.128, 0.88], [0.156, 1.0], [0.16, 1.07], [0.142, 1.135], [0.1, 1.17], [0.055, 1.185], [0.001, 1.187]];
const grow = (p: [number, number][], k: number) => p.map(([r, y]) => [r + (r > 0.01 ? k : 0), y] as [number, number]);
const lathe = (p: [number, number][], open = 0) => new THREE.LatheGeometry(profile(p), 44, open / 2, Math.PI * 2 - open).scale(1, 1, 0.76);

export type HandPose = "open" | "fist" | "point";
const handGeo = (h: HandPose) => {  // palm along -y, thumb toward +x
  const f = [-0.026, -0.009, 0.009, 0.026], g = [new THREE.SphereGeometry(0.045, 16, 12).scale(0.95, 1.05, 0.62).translate(0, -0.036, 0)];
  f.forEach((x, i) => { const out = h === "open" || (h === "point" && i === 3), l = 0.062 - 0.01 * Math.abs(i - 1.6);
    g.push(tube(out ? [V(x, -0.06, 0), V(x * 1.25, -0.06 - l * 0.6, 0.004), V(x * 1.4, -0.06 - l, 0.012)] : [V(x, -0.062, 0.002), V(x, -0.086, 0.022), V(x, -0.06, 0.036)], { w: () => 0.0125, seg: 6 })); });
  g.push(tube(h === "open" ? [V(0.03, -0.02, 0.004), V(0.058, -0.042, 0.012), V(0.066, -0.066, 0.016)] : [V(0.03, -0.02, 0.012), V(0.044, -0.045, 0.032), V(0.012, -0.056, 0.05)], { w: () => 0.0145, seg: 6 }));
  return mergeGeometries(g.map((q) => { q.deleteAttribute("uv"); return q.index ? q.toNonIndexed() : q; }));
};
const HANDS = new Map<HandPose, THREE.BufferGeometry>();

/** where the hands are (in body space, before lean), how the body leans, where the head looks */
export type Move = { lh: THREE.Vector3; rh: THREE.Vector3; le?: THREE.Vector3; re?: THREE.Vector3; lp?: HandPose; rp?: HandPose; lean?: number; twist?: number; sway?: number; bob?: number; crouch?: number;
  hy?: number; hp?: number; hr?: number; lf?: THREE.Vector3; rf?: THREE.Vector3; sit?: boolean; hold?: "mic" | "phone" | "shades"; open?: number; lx?: number; ly?: number };

const joint = (a: THREE.Vector3, c: THREE.Vector3, l1: number, l2: number, hint: THREE.Vector3) => {  // elbow or knee; c is pulled in when out of reach
  const d = c.clone().sub(a), len = Math.min(d.length(), (l1 + l2) * 0.985); d.normalize(); c.copy(a).addScaledVector(d, len);
  const x = (l1 * l1 - l2 * l2 + len * len) / (2 * len), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)), n = hint.clone().addScaledVector(d, -hint.dot(d)).normalize();
  return a.clone().addScaledVector(d, x).addScaledVector(n, h);
};

export class Person {
  root = new THREE.Group(); private body = new THREE.Group(); head = new THREE.Group(); private hair = new THREE.Group();
  private arm: THREE.Mesh[]; private fore: THREE.Mesh[]; private leg: THREE.Mesh[]; private shoe: THREE.Group[] = []; private hand: THREE.Mesh[]; private held: Record<string, THREE.Group> = {};
  private g: CanvasRenderingContext2D; private tex: THREE.CanvasTexture; private faceM: THREE.MeshBasicMaterial; private dress: boolean; private seed: number;

  constructor(private s: Spec & { outfit_type?: string }) {
    const W = new Set(s.wear), skin = mat(s.skin, 0.1), top = s.accessory === "lab_coat" ? "#eef1f4" : s.shirt || s.outfit, cloth = mat(top), add = (p: THREE.Object3D, g: THREE.BufferGeometry, m: THREE.Material) => { const q = new THREE.Mesh(g, m); q.castShadow = q.receiveShadow = true; p.add(q); return q; };
    this.dress = s.outfit_type === "dress"; this.seed = [...s.name].reduce((a, c) => (a * 31 + c.charCodeAt(0)) % 997, 7);
    const B = this.body, H = this.head, gold = mat("#f2b632", 0.9), dark = mat(new THREE.Color(top).multiplyScalar(0.62).getStyle());
    this.root.add(B); B.add(H); H.position.y = 1.4; H.add(this.hair);
    // clothes: an open jacket over a shirt, a hoodie, or a dress
    const jacket = s.outfit_type === "jacket" || s.outfit_type === "suit";
    if (this.dress) { add(B, lathe(DRESS), mat(top, 0.25)); add(B, new THREE.TorusGeometry(0.128, 0.013, 8, 40).rotateX(Math.PI / 2).scale(1.02, 1, 0.78).translate(0, 0.885, 0), mat(s.accent, 0.6)); }
    else {
      add(B, lathe(TORSO), jacket ? mat(s.accent) : cloth);
      if (jacket) {
        add(B, lathe(grow(TORSO.slice(1, 8), 0.017), 0.95), mat(top, 0.35, THREE.DoubleSide));
        for (const e of [-1, 1]) add(B, tube([V(e * 0.05, 1.19, 0.06), V(e * 0.082, 1.1, 0.136), V(e * 0.088, 0.98, 0.15)], { w: (t) => 0.034 * (1 - 0.72 * t), h: () => 0.009, out: () => V(e * 0.3, 0, 1) }), dark);
        for (const e of [-1, 1]) add(B, tube([V(e * 0.093, 0.97, 0.146), V(e * 0.09, 0.85, 0.137), V(e * 0.088, 0.69, 0.132)], { w: () => 0.006 }), gold);
      } else {
        add(B, new THREE.TorusGeometry(0.158, 0.02, 10, 40).rotateX(Math.PI / 2).scale(1, 1, 0.78).translate(0, 0.685, 0), dark);
        add(B, tube([V(-0.1, 0.8, 0.128), V(0, 0.79, 0.142), V(0.1, 0.8, 0.128)], { w: () => 0.05, h: () => 0.011, out: () => V(0, 0, 1) }), cloth);  // front pocket
        for (const e of [-1, 1]) add(B, tube([V(e * 0.034, 1.15, 0.092), V(e * 0.04, 1.08, 0.142), V(e * 0.037, 0.99, 0.15)], { w: () => 0.0055 }), mat("#f4efe4"));
      }
      if (W.has("hood") || !jacket) { add(B, new THREE.TorusGeometry(0.098, 0.036, 14, 36).rotateX(Math.PI / 2 - 0.28).scale(1.12, 0.9, 1.05).translate(0, 1.187, -0.012), cloth); add(B, new THREE.SphereGeometry(0.115, 24, 16).scale(1.1, 0.72, 0.62).translate(0, 1.135, -0.13), cloth); }
    }
    if (s.accessory === "chain" || W.has("chain" as never)) {
      const n = 26; for (let i = 0; i <= n; i++) { const a = lerp(-1.25, 1.25, i / n), b = V(Math.sin(a) * 0.118, 1.16 - 0.17 * Math.cos(a) ** 1.4, 0.075 + 0.088 * Math.cos(a)); add(B, new THREE.SphereGeometry(0.0125, 10, 8).translate(b.x, b.y, b.z), gold); }
      add(B, new THREE.CylinderGeometry(0.034, 0.034, 0.014, 6).rotateX(Math.PI / 2).translate(0, 0.955, 0.168), gold);
    }
    if (W.has("scarf")) { add(B, new THREE.TorusGeometry(0.092, 0.042, 14, 36).rotateX(Math.PI / 2 - 0.12).translate(0, 1.2, 0.004), mat(s.accent)); add(B, tube([V(0.07, 1.18, 0.12), V(0.085, 1.08, 0.165), V(0.09, 0.93, 0.158)], { w: () => 0.036, h: () => 0.013, out: () => V(0, 0, 1) }), mat(s.accent)); }
    add(B, new THREE.CylinderGeometry(0.058, 0.066, 0.16, 20).translate(0, 1.2, 0), skin);
    // head
    add(H, bend(new THREE.SphereGeometry(1, 48, 36), 1), skin);
    for (const e of [-1, 1]) add(H, new THREE.SphereGeometry(0.044, 16, 12).scale(0.5, 1, 0.8).translate(e * 0.232, -0.012, -0.004), skin);
    const c = document.createElement("canvas"); c.width = c.height = TX; this.g = c.getContext("2d")!; this.tex = new THREE.CanvasTexture(c); this.tex.colorSpace = THREE.SRGBColorSpace; this.tex.anisotropy = 4;
    this.faceM = new THREE.MeshBasicMaterial({ map: this.tex, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 });
    const n = 40, fp: number[] = [], fu: number[] = [], fi: number[] = [];
    for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) { const p = onHead(lerp(-72, 72, i / n) * D, lerp(50, -62, j / n) * D, 1.006); fp.push(p.x, p.y, p.z); fu.push(i / n, 1 - j / n); if (i < n && j < n) { const a = j * (n + 1) + i; fi.push(a, a + n + 1, a + 1, a + 1, a + n + 1, a + n + 2); } }
    const fg = new THREE.BufferGeometry(); fg.setAttribute("position", new THREE.Float32BufferAttribute(fp, 3)); fg.setAttribute("uv", new THREE.Float32BufferAttribute(fu, 2)); fg.setIndex(fi); fg.computeVertexNormals();
    const fm = new THREE.Mesh(fg, this.faceM); fm.layers.set(NOINK); H.add(fm);
    const hg = hairGeo(s.hair_style); if (hg.length) add(this.hair, mergeGeometries(hg.map((q) => { q.deleteAttribute("uv"); return q.index ? q.toNonIndexed() : q; })), mat(s.hair, 0.3));
    if (s.accessory === "cap" || s.accessory === "beanie" as never) {
      add(H, bend(new THREE.SphereGeometry(1, 40, 24, 0, Math.PI * 2, 0, 78 * D).rotateX(-0.3), 1.16), mat(s.accent));
      if (s.accessory === "cap") add(H, tube([V(0, 0.115, 0.2), V(0, 0.105, 0.3), V(0, 0.08, 0.37)], { w: (t) => 0.17 * Math.sqrt(1 - 0.6 * t * t), h: () => 0.012, out: () => V(0, 1, 0) }), mat(s.accent));
      else add(H, new THREE.TorusGeometry(0.262, 0.032, 12, 44).rotateX(Math.PI / 2 - 0.3).translate(0, 0.09, 0), mat(s.accent));
    }
    if (s.accessory === "cowboy_hat" as never) {  // brim curls up at the sides, crown is pinched along the top
      const h = new THREE.Group(), warp = (g: THREE.BufferGeometry, f: (v: THREE.Vector3) => void) => { const a = g.attributes.position, v = V(0, 0, 0); for (let i = 0; i < a.count; i++) { v.fromBufferAttribute(a, i); f(v); a.setXYZ(i, v.x, v.y, v.z); } g.computeVertexNormals(); return g; };
      h.position.set(0, 0.1, -0.015); h.rotation.x = -0.14; H.add(h); const felt = mat(s.accent, 0.1);
      add(h, warp(new THREE.CylinderGeometry(0.46, 0.46, 0.018, 56, 6), (v) => { v.y += 0.75 * v.x * v.x - 0.18 * v.z * v.z; v.x *= 0.95; }), felt);
      add(h, warp(new THREE.CylinderGeometry(0.215, 0.285, 0.27, 48, 8).translate(0, 0.135, 0), (v) => { if (v.y > 0.2) v.y -= 0.07 * Math.exp(-((v.x / 0.07) ** 2)) * (v.y - 0.2) / 0.07; }), felt);
      add(h, new THREE.CylinderGeometry(0.278, 0.291, 0.045, 48), mat("#2a1a14", 0.3), 0, 0.035, 0);
    }
    if (s.accessory === "headphones" || W.has("headphones")) { add(H, new THREE.TorusGeometry(0.292, 0.021, 10, 40, Math.PI), mat("#20222c", 0.5)); for (const e of [-1, 1]) add(H, new THREE.CylinderGeometry(0.075, 0.082, 0.065, 28).rotateZ(Math.PI / 2).translate(e * 0.285, -0.01, 0), mat(s.accent, 0.5)); }
    if (W.has("glasses")) this.shades(H, add, 0);
    // limbs
    const sl = s.long_sleeves || jacket || (!this.dress && s.outfit_type !== "tee"), mk = (m: THREE.Material) => [0, 1].map(() => { const q = add(B, new THREE.BufferGeometry(), m); q.frustumCulled = false; return q; });
    this.arm = mk(this.dress ? skin : jacket ? mat(top, 0.35) : cloth); this.fore = mk(sl ? (jacket ? mat(top, 0.35) : cloth) : skin); this.leg = mk(this.dress ? skin : mat(s.pants || "#2b3042"));
    for (const h of ["open", "fist", "point"] as HandPose[]) if (!HANDS.has(h)) HANDS.set(h, handGeo(h));
    this.hand = [0, 1].map(() => add(B, HANDS.get("open")!, skin));
    for (let i = 0; i < 2; i++) { const g = new THREE.Group(), sh = mat(s.shoes || "#f4f4f4", 0.2); add(g, new THREE.SphereGeometry(1, 24, 16).scale(0.064, 0.062, 0.122).translate(0, 0.055, 0.045), sh); add(g, tube([V(0, 0.018, -0.03), V(0, 0.018, 0.12)], { w: () => 0.058, h: () => 0.018, out: () => V(0, 1, 0) }), mat("#fbf6ea")); this.shoe.push(g); this.root.add(g); }
    const held = (k: string) => { const g = new THREE.Group(); this.held[k] = g; B.add(g); return g; };
    const mic = held("mic"); add(mic, new THREE.CylinderGeometry(0.017, 0.024, 0.15, 16).translate(0, 0.02, 0), mat("#24262f", 0.7)); add(mic, new THREE.SphereGeometry(0.036, 18, 14).translate(0, 0.115, 0), mat("#c9ced8", 0.9));
    const ph = held("phone"); add(ph, new THREE.BoxGeometry(0.086, 0.165, 0.012), mat("#14151c", 0.6)); const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.074, 0.148), new THREE.MeshBasicMaterial({ color: new THREE.Color("#9fd8ff").multiplyScalar(1.3), side: THREE.DoubleSide })); scr.position.z = -0.0075; ph.add(scr);
    this.shades(held("shades"), add, 0.232);
  }
  private shades(p: THREE.Object3D, add: (p: THREE.Object3D, g: THREE.BufferGeometry, m: THREE.Material) => void, back: number) {
    const m = mat("#0d0d14", 1), f = (yaw: number, pit: number, k = 1.05) => { const v = onHead(yaw * D, pit * D, k); v.z -= back; return v; };
    for (const e of [-1, 1]) { add(p, tube([f(e * 9, 4), f(e * 24, 4, 1.06), f(e * 41, 4)], { w: (t) => 0.058 * (0.72 + 0.32 * Math.sin(Math.PI * t)), h: () => 0.009, out: (q) => q.clone().setY(0).add(V(0, 0, back)).normalize() }), m); if (!back) add(p, tube([f(e * 42, 9, 1.06), V(e * 0.25, 0.02, 0.0)], { w: () => 0.0085 }), m); }
    add(p, tube([f(-10, 9), f(10, 9)], { w: () => 0.009 }), m);
  }

  pose(m: Move, F: Face, t: number, f: number, light: { x: number; y: number }) {
    const B = this.body, breathe = 0.006 * Math.sin(t * 2.2 + this.seed), drop = (m.crouch ?? 0) + (m.sit ? 0.3 : 0), sh = [V(-0.178, 1.105 + breathe, 0), V(0.178, 1.105 + breathe, 0)];
    B.position.set(m.sway ?? 0, (m.bob ?? 0) - drop, 0); B.rotation.set(m.lean ?? 0, m.twist ?? 0, -(m.sway ?? 0) * 1.2);
    const hint = [m.le ?? V(-1, -0.5, -0.5), m.re ?? V(1, -0.5, -0.5)], pose = [m.lp ?? "open", m.rp ?? "open"];
    [m.lh, m.rh].forEach((q, i) => {
      const w = q.clone(), a = sh[i], e = joint(a, w, 0.255, 0.25, hint[i]), along = w.clone().sub(e).normalize(), up = e.clone().lerp(w, 0.84);
      fillTube(this.arm[i].geometry, curve(a.clone().lerp(V(0, 1.1, 0), 0.2), a.clone().lerp(e, 0.5), e, e.clone().lerp(w, 0.2)), { w: (k) => (this.dress ? 0.036 : lerp(0.07, 0.057, k)) });
      fillTube(this.fore[i].geometry, curve(e.clone().lerp(a, 0.12), e.clone().lerp(w, 0.35), up), { w: (k) => (this.dress ? lerp(0.034, 0.028, k) : lerp(0.057, 0.045, k) + 0.006 * smooth((k - 0.86) / 0.1)) });
      const h = this.hand[i], x = V().crossVectors(along, V(0, 0, 1)).normalize().multiplyScalar(-1); if (x.lengthSq() < 0.1) x.set(1, 0, 0);
      if (i === 0) x.multiplyScalar(1); h.geometry = HANDS.get(pose[i])!; h.position.copy(up).addScaledVector(along, 0.02);
      const y = along.clone().negate(), z = V().crossVectors(x, y); h.matrixAutoUpdate = true; h.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z)); h.scale.set(i ? -1.25 : 1.25, 1.25, 1.25);
    });
    // legs: hips move with the body, feet stay where they are planted
    const lf = m.lf ?? V(-0.105, 0, 0.02), rf = m.rf ?? V(0.105, 0, 0.0); B.updateMatrix(); const inv = B.matrix.clone().invert();
    [lf, rf].forEach((q, i) => {
      const s = i ? 1 : -1, hip = V(s * 0.082, 0.74, 0), an = q.clone().add(V(0, 0.09, 0)).applyMatrix4(inv), k = joint(hip, an, 0.36, 0.36, V(s * 0.12, 0, 1));
      fillTube(this.leg[i].geometry, curve(hip, hip.clone().lerp(k, 0.5), k, k.clone().lerp(an, 0.5), an), { w: (u) => (this.dress ? lerp(0.058, 0.034, u) : lerp(0.088, 0.058, u)) });
      this.shoe[i].position.copy(q); this.shoe[i].rotation.set(clamp(q.y * 2.2, 0, 0.7), s * 0.16, 0);
    });
    for (const [k, g] of Object.entries(this.held)) {
      g.visible = m.hold === k; if (!g.visible) continue; const h = this.hand[1]; g.position.copy(h.position).addScaledVector(V(0, -1, 0).applyQuaternion(h.quaternion), 0.062);
      if (k === "mic") { g.position.z += 0.028; g.quaternion.setFromUnitVectors(V(0, 1, 0), V(0, 1.3, 0.12).sub(g.position).normalize()); } else if (k === "phone") { g.position.y += 0.05; g.rotation.set(-0.35, 0.15, 0.06); } else g.rotation.set(0.2, 0, 0.12);
    }
    const H = this.head; H.position.set(0, 1.4 + breathe * 1.4, 0.008); H.rotation.set(-(m.hp ?? 0), m.hy ?? 0, m.hr ?? 0, "YXZ");
    this.hair.rotation.set(0.018 * Math.sin(t * 2.7 + 1), 0, 0.02 * Math.sin(t * 2.1 + this.seed));
    let s0 = 14 + Math.round(30 * rnd(this.seed, 9)), bl = 0; for (let n = 0; s0 <= f; n++) { if (f - s0 < 5) bl = [0.55, 1, 1, 0.8, 0.4][f - s0]; s0 += Math.round(46 + 60 * rnd(this.seed * 31 + n, 13)); }
    const ct = CHAR.uCharTint.value, lx = m.lx ?? 0.3 * Math.sin(t * 0.9 + this.seed); this.faceM.color.setRGB(ct.x, ct.y, ct.z).multiplyScalar(0.98 + 0 * light.x);
    drawFace(this.g, F, { blink: bl, lx, ly: m.ly ?? 0, open: m.open ?? 0, skin: this.s.skin, hair: this.s.hair, lashes: this.dress || this.s.hair_style === "long", beard: this.s.face === "beard" });
    this.tex.needsUpdate = true;
  }
}

/** every action as body movement; `b` is the beat phase (0..1) of the music, x01 = how far through the shot */
export const act = (a: string, t: number, b: number, side: number, seed: number, u: number): Move => {
  const kick = Math.exp(-5 * b), nod = 0.1 * kick, s = Math.sin, m: Move = { lh: V(-0.25, 0.68, 0.06), rh: V(0.25, 0.68, 0.06), sway: 0.012 * s(t * 1.3 + seed), hr: 0.03 * s(t * 1.1 + seed), hp: 0.02 * s(t * 1.7) };
  const flap = Math.max(0, s(t * 15 + seed) * 0.5 + 0.3 * s(t * 23)) * 0.8;
  switch (a) {
    case "talk": return { ...m, rh: V(0.3 + 0.05 * s(t * 3.7), 1.0 + 0.07 * s(t * 4.6), 0.26), lh: V(-0.29, 0.86 + 0.06 * s(t * 3.1 + 2), 0.2), open: flap, hy: 0.1 * s(t * 2.3), hr: 0.06 * s(t * 2.9) };
    case "hips": return { ...m, lh: V(-0.2, 0.82, 0.08), rh: V(0.2, 0.82, 0.08), le: V(-1, 0, -0.3), re: V(1, 0, -0.3), lp: "fist", rp: "fist", hp: 0.09 - nod * 1.1, hr: 0.07 + 0.06 * s(t * 1.5), hy: 0.16 * s(t * 1.2 + seed), twist: 0.2 * s(t * 1.5 + seed), sway: 0.03 * s(t * 1.5 + seed), bob: -0.022 * kick, crouch: 0.03 * kick };
    case "point": return { ...m, rh: V(0.22 + 0.1 * side, 1.12, 0.46), rp: "point", re: V(1, -0.6, 0), lean: 0.05 + 0.03 * kick, hp: -0.02 - nod, hy: 0.1 * s(t * 1.6), twist: 0.1 * s(t * 1.6), bob: -0.02 * kick };
    case "sing": return { ...m, rh: V(0.1, 1.2, 0.24), rp: "fist", re: V(1, -0.6, 0.1), lh: V(-0.36 - 0.08 * s(t * 2.1), 1.06 + 0.12 * s(t * 2.1), 0.22), hold: "mic", open: 0.25 + 0.6 * Math.abs(s(t * 5.2)), hp: 0.1 + 0.08 * s(t * 1.9), hr: 0.1 * s(t * 1.5), sway: 0.04 * s(t * 2.1), lean: -0.05 };
    case "rap": return { ...m, rh: V(0.1, 1.19, 0.25), rp: "fist", re: V(1, -0.6, 0.1), lh: V(-0.3, 1.0 + 0.16 * kick, 0.36), lp: "point", hold: "mic", open: flap, hp: -0.02 - nod, bob: -0.03 * kick, crouch: 0.04 * kick, twist: 0.16 * s(t * 2.6), lean: 0.06 };
    case "faders": return { ...m, lh: V(-0.2 + 0.04 * s(t * 2), 0.9, 0.36 + 0.04 * s(t * 3.1)), rh: V(0.2 + 0.05 * s(t * 1.6), 0.9, 0.36 + 0.04 * s(t * 2.5 + 1)), lean: 0.16, hp: -0.12 - nod, bob: -0.02 * kick, ly: -0.6 };
    case "headphones": return { ...m, rh: V(0.3, 1.42, 0.05), re: V(1, -0.4, 0.2), lh: V(-0.2, 0.9, 0.34), hp: -0.06 - nod, hr: 0.12, bob: -0.02 * kick };
    case "sad": return { ...m, lh: V(-0.21, 0.7, 0.1), rh: V(0.21, 0.7, 0.1), lean: 0.13 + 0.03 * s(t * 1.1), hp: -0.2 - 0.12 * smooth(u * 1.4) + 0.03 * s(t * 1.7), hy: 0.2 * s(t * 0.9 + seed), hr: 0.07 * s(t * 0.8), sway: 0.02 * s(t * 0.9), crouch: 0.02 + 0.014 * s(t * 2.1), lx: 0.6 * s(t * 0.9 + seed), ly: -0.3 - 0.5 * smooth(u * 1.4) };
    case "sit": return { ...m, sit: true, lh: V(-0.13, 0.84, 0.36), rh: V(0.13, 0.84, 0.36), lp: "fist", rp: "fist", lean: 0.2 + 0.04 * s(t * 1.2), hy: 0.2 * s(t * 1.1), hp: -0.1 - nod, lf: V(-0.15, 0, 0.36), rf: V(0.15, 0, 0.36), ly: -0.4 };
    case "phone": return { ...m, rh: V(0.13, 1.08, 0.34), rp: "fist", re: V(1, -0.8, 0), hold: "phone", hp: -0.2 + 0.05 * s(t * 1.4), hy: -0.1 + 0.08 * s(t), hr: 0.06 * s(t * 0.9), lx: 0.25, ly: -0.7 };
    case "reach": { const k = smooth(u * 1.6); return { ...m, rh: V(lerp(0.25, 0.12, k), lerp(0.7, 1.16, k), lerp(0.1, 0.5, k)), lean: 0.12 * k, hp: 0.05, crouch: 0.02 }; }
    case "unmask": { const k = smooth((u - 0.12) / 0.5); return { ...m, rh: V(lerp(0.17, 0.12, k), lerp(1.38, 0.99, k), lerp(0.3, 0.36, k)), rp: "fist", re: V(1, -0.5, 0.1), hold: "shades", hp: lerp(-0.16, 0.0, k), ly: 0 }; }
    case "cover": return { ...m, lh: V(-0.1, 1.36, 0.28), rh: V(0.1, 1.36, 0.28), le: V(-0.6, -1, 0.3), re: V(0.6, -1, 0.3), lean: 0.16, hp: -0.26, hr: 0.03 * s(t * 2) };
    case "celebrate": return { ...m, lh: V(-0.36, 1.52 + 0.07 * kick, 0.06), rh: V(0.36, 1.52 + 0.07 * kick, 0.06), lp: "fist", rp: "fist", le: V(-1, 0, 0), re: V(1, 0, 0), bob: 0.07 * Math.abs(s(t * 6)), hp: 0.12, open: 0.5 };
    case "dance": return { ...m, lh: V(-0.3, 0.98 + 0.13 * s(t * 6), 0.24), rh: V(0.3, 0.98 - 0.13 * s(t * 6), 0.24), lp: "fist", rp: "fist", sway: 0.07 * s(t * 3), twist: 0.2 * s(t * 3), bob: -0.03 * kick, crouch: 0.05, hp: -nod };
    case "walk": { const p = t * 1.55 * Math.PI, st = 0.2, ft = (q: number, x: number) => V(x, 0.09 * Math.max(0, Math.cos(q)), st * s(q)); return { ...m, lf: ft(p, -0.08), rf: ft(p + Math.PI, 0.08), lh: V(-0.25, 0.74, 0.04 - 0.2 * s(p)), rh: V(0.25, 0.74, 0.04 + 0.2 * s(p)), lp: "fist", rp: "fist", bob: -0.02 + 0.016 * Math.abs(s(p)), twist: 0.07 * s(p), lean: 0.05 }; }
    case "recoil": { const k = Math.exp(-2.4 * t) * smooth(t / 0.12); return { ...m, lh: V(-0.32, 1.12, 0.26), rh: V(0.32, 1.12, 0.26), lean: -0.2 * k - 0.05, bob: 0.05 * k, hp: 0.06 }; }
    default: return m;
  }
};
