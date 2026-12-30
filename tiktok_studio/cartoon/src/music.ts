// Song breakdowns: 3D people (rig.ts) in music sets, lit and moving with the beat. Same job dict and post stack as index.tsx.
import * as THREE from "three";
import { Person, FACES, RIM, act, mat } from "./rig";
import type { Spec } from "./cast";
import { Light, LIGHT, buildSet, isIndoor } from "./sets";
import { Batch, V, boxGeo, lam, quad } from "./skill/build";
import { cobbleHD, ctex, planksHD, rep, stoneHD } from "./skill/paint";
import { NOINK, noInkFallback } from "./skill/ink";
import { TONE, CHAR, untone } from "./skill/shade";

type InShot = { name: string; action: string; expression: string; look_at: string; look: string; behind: boolean };
export type MJob = { shot: { set: string; characters: InShot[]; camera: { type: string; move: string; subject: string }; lighting: string; effects: string[]; hero: string };
  cast: (Spec & { outfit_type?: string })[]; sets: { kind: string; palette: string[]; props: string[] }[]; frames: number; sub?: number; seed: number; width: number; height: number; bpm: number; t0: number };
const { lerp, clamp, degToRad } = THREE.MathUtils, FPS = 30, FOV = 34;
const rnd = (a: number, b = 0) => { const v = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return v - Math.floor(v); };
const ease = (x: number) => { const u = clamp(x, 0, 1); return u * u * u * (u * (6 * u - 15) + 10); };
const glow = (c: string, k = 1.6) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), fog: false });
const add = (p: THREE.Object3D, g: THREE.BufferGeometry, m: THREE.Material, x = 0, y = 0, z = 0) => { const q = new THREE.Mesh(g, m); q.position.set(x, y, z); q.castShadow = q.receiveShadow = !(m instanceof THREE.MeshBasicMaterial); p.add(q); return q; };
const noInk = <T extends THREE.Object3D>(o: T) => { o.traverse((q) => q.layers.set(NOINK)); return o; };
const add2 = (color: string, k: number, map?: THREE.Texture) => new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(k), map, transparent: true, depthWrite: false, fog: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide });
const box = (w: number, h: number, d: number) => new THREE.BoxGeometry(w, h, d);
const cyl = (r0: number, r1: number, h: number, n = 28) => new THREE.CylinderGeometry(r1, r0, h, n);
const soft = () => ctex("softdot", 128, 128, (g) => { const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); g.clearRect(0, 0, 128, 128); r.addColorStop(0, "rgba(255,255,255,1)"); r.addColorStop(0.4, "rgba(255,255,255,.35)"); r.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = r; g.fillRect(0, 0, 128, 128); });
const beam = () => ctex("beamv", 8, 256, (g) => { const r = g.createLinearGradient(0, 0, 0, 256); g.clearRect(0, 0, 8, 256); r.addColorStop(0, "rgba(255,255,255,1)"); r.addColorStop(0.35, "rgba(255,255,255,.34)"); r.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = r; g.fillRect(0, 0, 8, 256); });
const label = (text: string, w: number, h: number, bg: string, fg: string, size = 0) => ctex(`lb${text}${w}${bg}${fg}`, w, h, (g) => {
  g.fillStyle = bg; g.fillRect(0, 0, w, h); g.fillStyle = fg; g.textAlign = "center"; g.textBaseline = "middle"; const rows = text.split("/"); let s = size || h / rows.length * 0.62; g.font = `900 ${s}px Inter`;
  const mw = Math.max(...rows.map((r) => g.measureText(r).width)); if (mw > w * 0.86) { s *= (w * 0.86) / mw; g.font = `900 ${s}px Inter`; } rows.forEach((r, i) => g.fillText(r, w / 2, h / 2 + (i - (rows.length - 1) / 2) * s * 1.12)); });
const flat = (map: THREE.Texture, k = 1) => new THREE.MeshBasicMaterial({ map, color: new THREE.Color(k, k, k), fog: false });

type Tick = (t: number, beat: number, u: number, f: number) => void;
type Built = { ticks: Tick[]; indoor: boolean };

const floor = (R: THREE.Object3D, m: THREE.Material, w: number, z0: number, z1: number, u: number, y = 0) => add(R, quad(V(-w, y, z1), V(w, y, z1), V(w, y, z0), V(-w, y, z0), u, u * (z1 - z0) / (2 * w)), m);
/** glossy floor: the lights above it, stretched toward the camera */
const sheen = (R: THREE.Object3D, x: number, z: number, w: number, d: number, c: string, k: number) => { const m = noInk(add(R, new THREE.PlaneGeometry(w, d).rotateX(-Math.PI / 2), add2(c, k, soft()), x, 0.02, z)); return m.material as THREE.MeshBasicMaterial; };
const neon = (R: THREE.Object3D, text: string, c: string, x: number, y: number, z: number, h: number) => {
  const t = ctex(`neon${text}${c}`, 1024, 256, (g) => { g.clearRect(0, 0, 1024, 256); g.font = "italic 900 150px Inter"; g.textAlign = "center"; g.textBaseline = "middle"; g.lineJoin = "round"; g.shadowColor = c; for (const [b, w, s] of [[46, 16, c], [18, 10, c], [0, 5, "#fff"]] as [number, number, string][]) { g.shadowBlur = b; g.lineWidth = w; g.strokeStyle = s; g.strokeText(text, 512, 128); } });
  const m = noInk(add(R, new THREE.PlaneGeometry(h * 4, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, fog: false, color: new THREE.Color(1.5, 1.5, 1.5) }), x, y, z)); return m.material as THREE.MeshBasicMaterial;
};
const speaker = (R: THREE.Object3D, x: number, y: number, z: number, s: number, yaw: number, T: Tick[], ring = "#ffb347") => {
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = yaw; g.scale.setScalar(s); R.add(g); add(g, box(0.62, 1.05, 0.5), mat("#23252f", 0.2), 0, 0.525, 0);
  const cones = [[0.36, 0.23], [0.8, 0.12]].map(([h, r]) => { add(g, new THREE.TorusGeometry(r, 0.022, 10, 36), mat(ring, 0.5), 0, h, 0.255); const c = add(g, new THREE.SphereGeometry(r * 0.95, 28, 14, 0, 7, 0, 1.2).rotateX(Math.PI / 2).scale(1, 1, 0.35), mat("#4a4d5c", 0.4), 0, h, 0.17); add(g, new THREE.SphereGeometry(r * 0.34, 18, 12).scale(1, 1, 0.5), mat("#16171d", 0.8), 0, h, 0.262); return c; });
  T.push((_, b) => cones.forEach((c) => c.position.setZ(0.17 + 0.045 * Math.exp(-6 * b))));
};

const studio = (R: THREE.Object3D, p: string[], T: Tick[]) => {
  const wall = p[0] ?? "#3d3a63", Z = -3.1;
  floor(R, lam("planksHD", () => ({ map: planksHD() })), 4.6, Z, 9, 3); add(R, box(9.2, 4.8, 0.1), lam("w" + wall, () => ({ color: wall })), 0, 2.4, Z - 0.05);
  for (const s of [-1, 1]) add(R, box(0.1, 4.8, 12), lam("w" + wall, () => ({ color: wall })), s * 4.6, 2.4, 3);
  const foam = new THREE.ConeGeometry(0.2, 0.14, 4).rotateY(Math.PI / 4).rotateX(Math.PI / 2), im = new THREE.InstancedMesh(foam, lam("foam" + wall, () => ({ color: new THREE.Color(wall).multiplyScalar(1.5) })), 400), M = new THREE.Matrix4(); let n = 0;
  for (let y = 0; y < 13; y++) for (let x = -15; x <= 15; x++) { const X = x * 0.285, Y = 0.55 + y * 0.285; if (Math.abs(X) < 1.5 && Y > 1.05 && Y < 2.95) continue; im.setMatrixAt(n++, M.makeTranslation(X, Y, Z + 0.07)); }
  im.count = n; im.receiveShadow = true; R.add(im);
  // the booth behind glass
  add(R, box(3.1, 2.0, 0.1), mat("#e8b26a", 0.2), 0, 2.0, Z + 0.03); add(R, new THREE.PlaneGeometry(2.86, 1.76), flat(ctex("booth", 1024, 640, (g) => { const r = g.createLinearGradient(0, 0, 0, 640); r.addColorStop(0, "#5a2f9c"); r.addColorStop(0.6, "#c2487f"); r.addColorStop(1, "#ff9d5c"); g.fillStyle = r; g.fillRect(0, 0, 1024, 640);
    g.fillStyle = "rgba(20,10,40,.4)"; for (let i = 0; i < 11; i++) g.fillRect(i * 96, 0, 48, 640); g.fillStyle = "#1a1028"; g.fillRect(500, 200, 12, 440); g.beginPath(); g.ellipse(506, 185, 44, 66, 0, 0, 7); g.fill(); g.lineWidth = 9; g.strokeStyle = "#1a1028"; g.beginPath(); g.arc(506, 190, 88, 0, 7); g.stroke();
    g.fillStyle = "rgba(255,255,255,.13)"; g.beginPath(); g.moveTo(120, 0); g.lineTo(330, 0); g.lineTo(90, 640); g.lineTo(-120, 640); g.fill(); })), 0, 2.0, Z + 0.09);
  const sign = neon(R, "ON AIR", "#ff4f7b", 0, 3.45, Z + 0.24, 0.62); T.push((t) => sign.color.setScalar(1.25 + 0.2 * Math.sin(t * 9) * (Math.sin(t * 1.7) > 0.8 ? 1 : 0.2)));
  for (const s of [-1, 1]) { speaker(R, s * 2.35, 0.95, -2.35, 1.0, -s * 0.35, T); add(R, box(0.7, 0.95, 0.6), mat("#7b4a30"), s * 2.35, 0.475, -2.35); }
  // the desk in front, close to the lens
  const d = new THREE.Group(); d.position.set(0, 0, 0.72); R.add(d); add(d, box(2.7, 0.08, 0.72), mat("#8a5334", 0.2), 0, 0.72, 0); for (const s of [-1, 1]) add(d, box(0.09, 0.72, 0.62), mat("#6d3f28"), s * 1.26, 0.36, 0); add(d, box(2.6, 0.56, 0.05), mat("#7b4a30", 0.1), 0, 0.42, 0.26); for (let i = -3; i <= 3; i++) add(d, box(0.03, 0.5, 0.03), mat("#5f3723"), i * 0.36, 0.42, 0.295);
  const deck = new THREE.Group(); deck.position.set(0, 0.79, 0); deck.rotation.x = -0.16; d.add(deck); add(deck, box(2.1, 0.07, 0.56), mat("#2a2c3a", 0.4)); const back = add(deck, box(2.1, 0.2, 0.05), mat("#363a4c", 0.3), 0, 0.09, 0.28);
  const leds: THREE.Mesh[] = [], knobs = ["#ff5a5f", "#ffc145", "#4cd4b0", "#5aa9ff"];
  for (let i = 0; i < 16; i++) { const x = -0.97 + i * 0.129; for (let k = 0; k < 2; k++) add(deck, cyl(0.022, 0.018, 0.035, 14), mat(knobs[(i + k) % 4], 0.4), x, 0.05, -0.18 + k * 0.08); add(deck, box(0.012, 0.005, 0.24), mat("#0f1016"), x, 0.037, 0.08); const fd = add(deck, box(0.055, 0.035, 0.034), mat("#f4efe4"), x, 0.055, 0.08); T.push((t) => fd.position.setZ(0.08 + 0.08 * Math.sin(t * (0.5 + rnd(i)) + i * 2)));
    for (let k = 0; k < 4; k++) { const L = add(back, box(0.07, 0.026, 0.01), glow(k > 2 ? "#ff5a5f" : k > 1 ? "#ffc145" : "#4cf0a0", 1.2), x, -0.06 + k * 0.038, 0.03); L.userData = { i, k }; leds.push(L); } }
  T.push((t, b) => leds.forEach((l) => { const { i, k } = l.userData; l.visible = k < 1 + 3.4 * (0.35 + 0.65 * Math.exp(-3 * b)) * (0.45 + 0.55 * Math.abs(Math.sin(t * 3 + i * 1.7))); }));
};

const stage = (R: THREE.Object3D, p: string[], T: Tick[]) => {
  const c1 = p[0] ?? "#ff4f9a", c2 = p[1] ?? "#5ac8ff";
  floor(R, mat("#26213f", 0.5), 9, -5, 2.2, 1); add(R, box(18, 0.9, 0.2), mat("#15122a"), 0, -0.46, 2.2); add(R, box(18, 0.03, 0.06), glow(c1, 1.4), 0, -0.04, 2.32);
  const W = 21, H = 11, cells = new THREE.InstancedMesh(box(0.4, 0.4, 0.06), new THREE.MeshBasicMaterial({ fog: false }), W * H), M = new THREE.Matrix4(), col = new THREE.Color(), a = new THREE.Color(c1), z = new THREE.Color(c2); cells.frustumCulled = false; noInk(cells); R.add(cells);
  for (let i = 0; i < W * H; i++) cells.setMatrixAt(i, M.makeTranslation(((i % W) - (W - 1) / 2) * 0.46, 0.62 + Math.floor(i / W) * 0.46, -4.6)); add(R, box(10.2, 5.5, 0.2), mat("#120f22"), 0, 2.9, -4.75);
  T.push((t, b) => { for (let i = 0; i < W * H; i++) { const x = i % W, y = Math.floor(i / W), q = Math.abs(x - 10) / 10, lv = (0.3 + 0.7 * Math.exp(-2.4 * b)) * (0.35 + 0.65 * Math.abs(Math.sin(t * 2.3 + x * 0.9) * Math.cos(t * 1.1 + x * 0.37))) * (1.15 - 0.5 * q) * H; cells.setColorAt(i, col.copy(a).lerp(z, y / H).multiplyScalar(y < lv ? 1.0 : 0.07)); } cells.instanceColor!.needsUpdate = true; });
  const steel = mat("#6d7390", 0.6); for (const y of [5.5, 5.85]) add(R, cyl(0.05, 0.05, 11, 10).rotateZ(Math.PI / 2), steel, 0, y, -1.5); for (let i = -12; i <= 12; i++) add(R, cyl(0.025, 0.025, 0.5, 6).rotateZ(i % 2 ? 0.7 : -0.7), steel, i * 0.43, 5.67, -1.5); for (const s of [-1, 1]) { add(R, box(0.3, 6, 0.3), steel, s * 5.3, 3, -1.5); speaker(R, s * 3.5, 0, -2.6, 1.35, -s * 0.3, T, c1); speaker(R, s * 3.5, 1.42, -2.6, 1.1, -s * 0.3, T, c2); }
  for (let i = 0; i < 6; i++) { const g = new THREE.Group(); g.position.set(-3.6 + i * 1.44, 5.4, -1.5); R.add(g); add(g, cyl(0.13, 0.17, 0.3, 18), mat("#1b1c26", 0.5)); const m = noInk(add(g, new THREE.ConeGeometry(0.95, 7, 40, 1, true).translate(0, -3.5, 0), add2(i % 2 ? c1 : c2, 0.3, beam()))); T.push((t, b) => { g.rotation.set(0.32 + 0.26 * Math.sin(t * 0.9 + i), 0, 0.42 * Math.sin(t * 1.1 + i * 1.3)); (m.material as THREE.MeshBasicMaterial).opacity = 0.65 + 0.5 * Math.exp(-4 * b); }); }
  // the crowd, dark against the light
  const dark = new THREE.MeshBasicMaterial({ color: "#0b0818", fog: false });
  for (let i = 0; i < 26; i++) { const g = new THREE.Group(), r = i % 2; g.position.set(-4.2 + (i / 25) * 8.4 + 0.2 * rnd(i), -0.5 - 0.2 * r, 1.95 + 0.45 * r); R.add(g); add(g, new THREE.SphereGeometry(0.15, 14, 10).scale(0.9, 1.1, 0.9), dark, 0, 0.62, 0); add(g, new THREE.SphereGeometry(0.27, 14, 10).scale(1, 0.75, 0.6), dark, 0, 0.32, 0);
    if (rnd(i, 4) > 0.35) for (const s of rnd(i, 5) > 0.6 ? [-1, 1] : [1]) add(g, new THREE.CapsuleGeometry(0.045, 0.42, 4, 8).rotateZ(-s * 0.22), dark, s * 0.24, 0.72, 0); noInk(g); const y0 = g.position.y; T.push((t, b) => g.position.setY(y0 + 0.09 * Math.exp(-3 * b) * (0.5 + rnd(i, 7)))); }
};

const skyline = (R: THREE.Object3D, z: number, n: number, span: number, seed: number, y0 = -9) => {
  const win = (k: number) => ctex("win" + k, 128, 256, (g, r) => { g.fillStyle = ["#1b2352", "#232a63", "#182048"][k]; g.fillRect(0, 0, 128, 256); for (let y = 6; y < 250; y += 15) for (let x = 7; x < 118; x += 15) { const q = r(); g.fillStyle = q > 0.62 ? (q > 0.9 ? "#ffe9b0" : q > 0.8 ? "#ffc46b" : "#7fb0ff") : "#101638"; g.fillRect(x, y, 8, 9); } });
  for (let i = 0; i < n; i++) { const h = 7 + 15 * rnd(i, seed), w = 2.2 + 2.2 * rnd(i, seed + 1), t = win(i % 3).clone(); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(Math.round(w / 1.4), Math.round(h / 3.2)); t.needsUpdate = true; const m = add(R, box(w, h, 2), flat(t, 0.95), -span / 2 + (i / (n - 1)) * span, y0 + h / 2, z - 3 * rnd(i, seed + 2)); noInk(m); }
};
const penthouse = (R: THREE.Object3D, p: string[], T: Tick[]) => {
  const acc = p[0] ?? "#a35bff"; floor(R, mat("#3a3358", 0.6), 5, -3.2, 9, 1); skyline(R, -16, 17, 44, 3); skyline(R, -26, 15, 62, 8, -12); sheen(R, 0, -1.5, 7, 5, acc, 0.35);
  const fr = mat("#1a1830", 0.4); for (const y of [0.06, 3.0, 4.6]) add(R, box(10, y > 4 ? 0.5 : 0.1, 0.16), fr, 0, y, -3.2); for (let i = -3; i <= 3; i++) add(R, box(0.09, 4.6, 0.16), fr, i * 1.62, 2.3, -3.2); add(R, box(10, 0.05, 0.07), glow(acc, 1.8), 0, 4.3, -3.08);
  for (const s of [-1, 1]) add(R, box(0.1, 4.8, 12), lam("pw", () => ({ color: "#4a3f7c" })), s * 5, 2.4, 3);
  const so = mat(p[1] ?? "#e9e2f7", 0.15), g = new THREE.Group(); g.position.set(0, 0, -1.75); R.add(g); const cap = (w: number, h: number, d: number, x: number, y: number, z: number) => add(g, new THREE.CapsuleGeometry(h / 2, w - h, 8, 20).rotateZ(Math.PI / 2).scale(1, 1, d / h), so, x, y, z);
  add(g, box(3.3, 0.26, 0.9), so, 0, 0.23, 0); for (const x of [-1.05, 0, 1.05]) { cap(1.05, 0.24, 0.86, x, 0.44, 0.03); add(g, new THREE.CapsuleGeometry(0.15, 0.72, 8, 20).rotateZ(Math.PI / 2).scale(1, 1.75, 1), so, x, 0.82, -0.34); } for (const s of [-1, 1]) add(g, new THREE.CapsuleGeometry(0.17, 0.6, 8, 18).rotateX(Math.PI / 2).scale(1, 1.4, 1), so, s * 1.68, 0.5, 0);
  add(g, box(0.4, 0.36, 0.13).rotateZ(0.3), mat(acc), 1.2, 0.8, -0.08); add(R, cyl(0.03, 0.03, 1.7, 10), fr, 2.55, 0.85, -2.1); add(R, cyl(0.3, 0.2, 0.42), glow("#ffdca0", 1.25), 2.55, 1.85, -2.1); noInk(add(R, new THREE.PlaneGeometry(2.6, 2.6), add2("#ffb864", 0.5, soft()), 2.55, 1.8, -2.0));
  add(R, cyl(0.5, 0.5, 0.05, 36), mat("#f2b632", 0.8), -1.75, 0.45, -0.7); add(R, cyl(0.2, 0.05, 0.43, 20), mat("#f2b632", 0.8), -1.75, 0.22, -0.7);
};

/** a stage made of the record itself: two tones, split down the middle */
const vinyl = (R: THREE.Object3D, p: string[], T: Tick[]) => {
  const a = p[0] ?? "#ff7a3c", b = p[1] ?? "#3f63ff", disc = new THREE.Group(); R.add(disc); const g = add(disc, cyl(4.4, 4.4, 0.16, 96), mat("#17151f", 0.7), 0, -0.08, 0);
  for (let i = 0; i < 17; i++) add(disc, new THREE.TorusGeometry(1.65 + i * 0.16, 0.012, 6, 120).rotateX(Math.PI / 2), mat(i % 4 ? "#302c40" : "#4a4562", 0.6), 0, 0.004, 0);
  const lab = (c: string, s: number) => add(disc, new THREE.CylinderGeometry(1.42, 1.42, 0.03, 48, 1, false, s, Math.PI), mat(c, 0.15), 0, 0.012, 0); lab(a, 0); lab(b, Math.PI); g.receiveShadow = true;
  T.push((t) => (disc.rotation.y = -t * 0.55)); for (const [c, x] of [[a, -1], [b, 1]] as [string, number][]) { noInk(add(R, new THREE.PlaneGeometry(16, 16), add2(c, 0.62, soft()), x * 4.6, 2.6, -9)); sheen(R, x * 2, 0.6, 4, 5, c, 0.35); }
  const arm = new THREE.Group(); arm.position.set(3.7, 0.5, -2.9); R.add(arm); add(arm, cyl(0.34, 0.3, 0.7), mat("#c9ced8", 0.8), 0, -0.15, 0); add(arm, new THREE.CapsuleGeometry(0.06, 3.0, 6, 12).rotateX(Math.PI / 2 - 0.05), mat("#e6e9f0", 0.9), -0.9, 0.22, 1.45).rotation.y = -0.56; T.push((t) => (arm.rotation.y = 0.03 * Math.sin(t * 1.3)));
};
/** a dream space: a lit podium, a ring of meters dancing to the beat, a shaft of light and drifting dust */
const dream = (R: THREE.Object3D, p: string[], T: Tick[]) => { const c0 = p[0] ?? "#4a6cff", hue = new THREE.Color(c0), warm = new THREE.Color("#ff6aa8"), n = 46;
  for (const [r, y, m] of [[1.15, 0.12, "#2c2f6b"], [0.92, 0.26, "#393d86"]] as [number, number, string][]) { add(R, cyl(r, r, 0.15, 64), mat(m, 0.5), 0, y, 0); noInk(add(R, new THREE.TorusGeometry(r, 0.014, 8, 80).rotateX(Math.PI / 2), glow(c0, 2), 0, y + 0.075, 0)); }
  const bars = new THREE.InstancedMesh(new THREE.BoxGeometry(0.2, 1, 0.12).translate(0, 0.5, 0), new THREE.MeshBasicMaterial({ fog: false }), n), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), Y = V(0, 1, 0); bars.frustumCulled = false; noInk(bars); R.add(bars);
  for (let i = 0; i < n; i++) bars.setColorAt(i, new THREE.Color().copy(hue).lerp(warm, 0.5 + 0.5 * Math.sin(i * 0.41)).multiplyScalar(0.95));
  T.push((t, b) => { for (let i = 0; i < n; i++) { const a = (i / (n - 1) - 0.5) * 2.6, h = 0.35 + (0.35 + 0.65 * Math.exp(-3 * b)) * 2.5 * Math.abs(Math.sin(t * 1.9 + i * 1.3) * Math.cos(t * 0.8 + i * 0.5)); bars.setMatrixAt(i, M.compose(V(Math.sin(a) * 4.2, 0, -Math.cos(a) * 4.2), Q.setFromAxisAngle(Y, -a), V(1, h, 1))); } bars.instanceMatrix.needsUpdate = true; });
  noInk(add(R, new THREE.ConeGeometry(1.5, 6, 48, 1, true).translate(0, 3, 0), add2("#dfe6ff", 0.34, beam()))); const c = c0; add(R, new THREE.CircleGeometry(30, 64).rotateX(-Math.PI / 2), mat(p[1] ?? "#20264f", 0.3)); sheen(R, 0, 0, 7, 7, c, 0.6); noInk(add(R, new THREE.PlaneGeometry(20, 20), add2(c, 0.55, soft()), 0, 2.4, -9)); };
const street = (R: THREE.Object3D, L: Light, T: Tick[]) => { buildSet(R, "street", [], L); for (const [x, z] of [[-1.7, -3.4], [2.6, -2.2], [0.4, 0.9]]) sheen(R, x, z, 2.6, 3.4, L.night ? "#ffd08a" : "#ffffff", 0.4); };

// ---- things that carry the story, floating beside or above people ----
const heartGeo = (d = 0.16) => { const s = new THREE.Shape(); s.moveTo(0, -0.5); s.bezierCurveTo(-0.75, 0.02, -0.55, 0.55, -0.24, 0.5); s.bezierCurveTo(-0.08, 0.48, 0, 0.36, 0, 0.28); s.bezierCurveTo(0, 0.36, 0.08, 0.48, 0.24, 0.5); s.bezierCurveTo(0.55, 0.55, 0.75, 0.02, 0, -0.5); return new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: true, bevelSize: 0.06, bevelThickness: 0.06, bevelSegments: 5, curveSegments: 24 }).translate(0, 0, -d / 2); };
const halfHeart = (side: number) => { const s = new THREE.Shape(), e = side; s.moveTo(0, -0.5); s.bezierCurveTo(e * 0.75, 0.02, e * 0.55, 0.55, e * 0.24, 0.5); s.bezierCurveTo(e * 0.08, 0.48, 0, 0.36, 0, 0.28); s.lineTo(0.08, 0.1); s.lineTo(-0.07, -0.05); s.lineTo(0.06, -0.22); s.lineTo(0, -0.5); return new THREE.ExtrudeGeometry(s, { depth: 0.16, bevelEnabled: true, bevelSize: 0.045, bevelThickness: 0.05, bevelSegments: 4, curveSegments: 24 }).translate(0, 0, -0.08); };
const tubeRib = (a: number) => new THREE.CylinderGeometry(0.014, 0.014, 0.74, 8).rotateZ(-0.1).translate(0.385, 0, 0).rotateY(a);
const HERO: Record<string, (G: THREE.Group, text: string) => Tick> = {
  record: (G, text) => { const s = new THREE.Group(); G.add(s); add(s, cyl(0.62, 0.62, 0.035, 64).rotateX(Math.PI / 2), mat("#16141d", 0.8)); for (let i = 0; i < 6; i++) add(s, new THREE.TorusGeometry(0.29 + i * 0.055, 0.006, 6, 72), mat("#3b374d", 0.7), 0, 0, 0.02); add(s, cyl(0.22, 0.22, 0.05, 40).rotateX(Math.PI / 2), mat("#ff6a3c", 0.2)); add(s, new THREE.CircleGeometry(0.2, 40), flat(label(text || "SIDE A", 256, 256, "#ff6a3c", "#fff")), 0, 0, 0.028); return (t) => (s.rotation.z = -t * 2.2); },
  split: (G) => { const h = [0, 1].map((k) => { const g = new THREE.Group(); G.add(g); const c = k ? "#3f63ff" : "#ff7a3c"; add(g, new THREE.CylinderGeometry(0.66, 0.66, 0.05, 48, 1, false, k * Math.PI, Math.PI).rotateX(Math.PI / 2), mat("#16141d", 0.8)); for (let i = 0; i < 5; i++) add(g, new THREE.TorusGeometry(0.33 + i * 0.065, 0.007, 6, 48, Math.PI).rotateZ(k ? Math.PI / 2 : -Math.PI / 2), mat("#47425c", 0.7), 0, 0, 0.028); add(g, new THREE.CylinderGeometry(0.25, 0.25, 0.07, 32, 1, false, k * Math.PI, Math.PI).rotateX(Math.PI / 2), mat(c, 0.2)); return g; }); return (t, _, u) => { const k = ease((u - 0.25) / 0.35); h.forEach((g, i) => { const s = i ? -1 : 1; g.position.set(s * 0.1 * k, 0.05 * s * k, 0); g.rotation.z = -s * 0.2 * k; }); }; },
  tape: (G, text) => { const g = new THREE.Group(); G.add(g); add(g, box(1.25, 0.8, 0.14), mat("#2b2740", 0.4)); add(g, new THREE.PlaneGeometry(1.1, 0.34), flat(label(text || "MIXTAPE", 700, 216, "#fbf3df", "#241726")), 0, 0.17, 0.072); add(g, box(0.72, 0.24, 0.02), mat("#0f0d18", 0.5), 0, -0.13, 0.07); const w = [-1, 1].map((s) => add(g, new THREE.CylinderGeometry(0.085, 0.085, 0.03, 6).rotateX(Math.PI / 2), mat("#f4efe4"), s * 0.22, -0.13, 0.08)); return (t) => w.forEach((q) => (q.rotation.z = t * 3)); },
  heart: (G) => { const h = add(G, heartGeo(), mat("#e8304f", 0.6)); return (_, b) => h.scale.setScalar(0.92 + 0.14 * Math.exp(-5 * b)); },
  broken: (G) => { const h = [-1, 1].map((s) => add(G, halfHeart(s), mat("#e8304f", 0.6))); return (_, __, u) => { const k = ease((u - 0.15) / 0.3); h.forEach((q, i) => { const s = i ? 1 : -1; q.position.set(s * 0.17 * k, -0.07 * k * i, 0); q.rotation.z = -s * 0.24 * k; }); }; },
  bin: (G) => { const g = new THREE.Group(); G.add(g); g.position.y = -0.35; add(g, new THREE.CylinderGeometry(0.42, 0.34, 0.8, 32, 1, true), mat("#8f98b3", 0.6, THREE.DoubleSide)); for (let i = 0; i < 14; i++) { const a = (i / 14) * 6.283; add(g, tubeRib(a), mat("#6c7490", 0.5)); } add(g, new THREE.TorusGeometry(0.43, 0.035, 10, 40).rotateX(Math.PI / 2), mat("#b9c1d6", 0.7), 0, 0.4, 0); const h = add(G, heartGeo(), mat("#e8304f", 0.6)); h.scale.setScalar(0.55); return (t, _, u) => { const k = clamp((u - 0.05) / 0.72, 0, 1); h.position.set(lerp(-0.62, 0, Math.min(1, k * 1.25)), 0.35 + 0.62 * Math.sin(Math.PI * Math.min(1, k * 1.05)) - 0.85 * k ** 3, 0); h.rotation.set(0, k * 5, -k * 1.2); }; },
  ring: (G) => { const g = new THREE.Group(); G.add(g); add(g, new THREE.TorusGeometry(0.4, 0.065, 18, 60), mat("#f2b632", 1)); add(g, new THREE.OctahedronGeometry(0.21, 0).scale(1, 0.8, 1), mat("#c9f1ff", 1), 0, 0.56, 0); const s = noInk(add(g, new THREE.PlaneGeometry(1, 1), add2("#ffffff", 1, soft()), 0.08, 0.62, 0.2)); return (t) => { g.rotation.y = Math.sin(t * 0.9) * 0.6; s.scale.setScalar(0.35 + 0.3 * Math.max(0, Math.sin(t * 3.1)) ** 6); }; },
  mask: (G) => { const g = new THREE.Group(); G.add(g); const f = add(g, new THREE.SphereGeometry(0.55, 40, 24, 0, Math.PI).scale(0.85, 1.08, 0.5), mat("#f2b632", 0.9, THREE.DoubleSide)); f.rotation.y = 0; const tx = ctex("maskface", 512, 512, (c) => { c.clearRect(0, 0, 512, 512); c.fillStyle = "#1b1018"; for (const s of [-1, 1]) { c.beginPath(); c.ellipse(256 + s * 92, 205, 58, 34, s * 0.25, 0, 7); c.fill(); } c.beginPath(); c.moveTo(120, 305); c.quadraticCurveTo(256, 345, 392, 305); c.quadraticCurveTo(256, 470, 120, 305); c.fill(); }); noInk(add(g, new THREE.PlaneGeometry(0.86, 1.1), new THREE.MeshBasicMaterial({ map: tx, transparent: true, depthWrite: false }), 0, 0, 0.3)); return (t, _, u) => { g.rotation.set(0.1, 0.35 * Math.sin(t * 1.2), 0.08); }; },
  paper: (G, text) => { const g = new THREE.Group(); G.add(g); add(g, box(1.15, 1.45, 0.025), mat("#fbf3df")); add(g, new THREE.PlaneGeometry(1.08, 1.38), flat(ctex("pp" + text, 540, 690, (c) => { c.fillStyle = "#fbf3df"; c.fillRect(0, 0, 540, 690); c.fillStyle = "#d7263d"; c.fillRect(0, 0, 540, 120); c.fillStyle = "#fff"; c.font = "900 66px Inter"; c.textAlign = "center"; c.textBaseline = "middle"; const [h, ...r] = text.split("/"); c.fillText(h, 270, 62); c.fillStyle = "#241726"; c.font = "900 78px Inter"; r.forEach((x, i) => c.fillText(x, 270, 230 + i * 88)); c.fillStyle = "#c9bda8"; for (let i = 0; i < 5; i++) c.fillRect(56, 470 + i * 38, 428 - 90 * (i % 2), 14); })), 0, 0, 0.014); return (t) => { g.rotation.set(-0.05, 0.16 * Math.sin(t * 0.8), 0.05); }; },
  question: (G) => { const g = new THREE.Group(); G.add(g); const m = mat("#ffd33d", 0.7); add(g, new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(-0.28, 0.22, 0), V(-0.18, 0.5, 0), V(0.13, 0.55, 0), V(0.3, 0.3, 0), V(0.13, 0.06, 0), V(0, -0.08, 0), V(0, -0.28, 0)]), 48, 0.1, 16), m); add(g, new THREE.SphereGeometry(0.12, 22, 16), m, 0, -0.54, 0); for (const [x, y] of [[-0.28, 0.22], [0, -0.28]]) add(g, new THREE.SphereGeometry(0.1, 16, 12), m, x, y, 0); return (t) => (g.rotation.y = 0.5 * Math.sin(t * 1.4)); },
  big: (G, text) => { const g = new THREE.Group(); G.add(g); const rows = text.split("/"), tx = ctex("big" + text, 1024, 512, (c) => { c.clearRect(0, 0, 1024, 512); c.textAlign = "center"; c.textBaseline = "middle"; c.lineJoin = "round"; let s = 430 / rows.length; c.font = `italic 900 ${s}px Inter`; const w = Math.max(...rows.map((r) => c.measureText(r).width)); if (w > 930) { s *= 930 / w; c.font = `italic 900 ${s}px Inter`; } rows.forEach((r, i) => { const y = 256 + (i - (rows.length - 1) / 2) * s * 1.05; c.lineWidth = s * 0.2; c.strokeStyle = "#1b1018"; c.strokeText(r, 512, y + s * 0.05); c.strokeText(r, 512, y); c.fillStyle = i % 2 ? "#ffffff" : "#ffd33d"; c.fillText(r, 512, y); }); }); noInk(add(g, new THREE.PlaneGeometry(1.9, 0.95), new THREE.MeshBasicMaterial({ map: tx, transparent: true, depthWrite: false, fog: false }))); return (t, b) => g.scale.setScalar((1 + 0.05 * Math.exp(-5 * b)) * lerp(1.5, 1, ease(t / 0.25))); },
};

export class MusicStage {
  root = new THREE.Group(); private T: Tick[] = []; private people: Person[]; private marks: THREE.Vector3[]; private L: Light; private indoor: boolean; private sun = new THREE.DirectionalLight(); private dir: THREE.Vector3; private sky: THREE.Mesh; private fog: THREE.Fog;
  private hero: THREE.Group | null = null; private heroTick: Tick | null = null; private walk: boolean; private rim: THREE.Color;
  constructor(private j: MJob) {
    const R = this.root, { shot } = j, set = j.sets[0], C = shot.characters, kind = set.kind; this.L = LIGHT[shot.lighting]; const { p, k } = this.L;
    this.indoor = isIndoor(kind) && !["vinyl", "dream", "stage"].includes(kind);
    ({ studio: () => studio(R, set.palette, this.T), stage: () => stage(R, set.palette, this.T), penthouse: () => penthouse(R, set.palette, this.T), vinyl: () => vinyl(R, set.palette, this.T), dream: () => dream(R, set.palette, this.T), street: () => street(R, this.L, this.T), town_night: () => street(R, this.L, this.T) }[kind] ?? (() => buildSet(R, kind, set.palette, this.L)))();
    const front = C.filter((c) => !c.behind), back = C.filter((c) => c.behind), z0 = kind === "studio" ? 0.05 : 0;
    this.marks = C.map((c) => { const row = c.behind ? back : front, i = row.indexOf(c); return V((i - (row.length - 1) / 2) * 0.98 + (c.behind ? 0.75 : 0), 0, (c.behind ? -1.35 : 0) + z0 + (c.action === "sit" ? (kind === "penthouse" ? -1.22 : 0) : 0)); });
    this.people = j.cast.map((s) => { const q = new Person(s); R.add(q.root); return q; }); this.walk = C.length > 0 && C.every((c) => c.action === "walk");
    const az = degToRad(this.indoor ? 148 : p.az), el = degToRad(this.indoor ? 44 : Math.max(p.el, 26)); this.dir = V(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el));
    const s = this.sun, c = s.shadow.camera, r = this.indoor ? 5 : 9; s.castShadow = true; s.shadow.mapSize.set(2048, 2048); s.color.set(p.sunCol); s.intensity = p.sunI; c.left = c.bottom = -r; c.right = c.top = r; c.near = 20; c.far = 200; s.shadow.bias = -0.0006; s.shadow.normalBias = 0.02; s.shadow.radius = 3; R.add(s, s.target);
    this.fog = new THREE.Fog(untone(p.fog), this.indoor ? 200 : p.fogNear, this.indoor ? 400 : p.fogFar); if (shot.effects.includes("fog")) { this.fog.near = 3.5; this.fog.far = 24; }
    const e = k.sky.e.map(degToRad); this.sky = new THREE.Mesh(new THREE.SphereGeometry(900, 40, 20), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { c: { value: k.sky.c.map((h) => untone(h)) }, e: { value: new THREE.Vector4(e[1], e[2], e[3], e[4]) } },
      vertexShader: "varying vec3 vP; void main(){ vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }", fragmentShader: "uniform vec3 c[5]; uniform vec4 e; varying vec3 vP; void main(){ float a=asin(clamp(normalize(vP).y,-1.0,1.0)); vec3 o=mix(c[0],c[1],smoothstep(0.0,e.x,a)); o=mix(o,c[2],smoothstep(e.x,e.y,a)); o=mix(o,c[3],smoothstep(e.y,e.z,a)); o=mix(o,c[4],smoothstep(e.z,e.w,a)); gl_FragColor=vec4(o,1.0); }" }));
    this.sky.renderOrder = -1; this.sky.frustumCulled = false; noInk(this.sky); R.add(this.sky);
    this.rim = new THREE.Color({ warm_interior: "#ff9a54", golden_hour: "#ff8a3c", night_blue: "#5a8cff", horror_dark: "#4a6cc8", portal_glow: "#b06cff", alarm_red: "#ff4a4a", lab_white: "#9fc8ff" }[shot.lighting] ?? "#8fa8ff");
    if (shot.hero) { const [h, ...x] = shot.hero.split(":"); if (!HERO[h]) throw new Error(`no hero prop '${h}'`); this.hero = new THREE.Group(); R.add(this.hero); this.heroTick = HERO[h](this.hero, x.join(":").trim()); }
    this.particles(shot.effects); noInkFallback(R);
  }
  private particles(fx: string[]) {
    const R = this.root, M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler();
    const cloud = (n: number, g: THREE.BufferGeometry, m: THREE.Material, at: (i: number, t: number) => [THREE.Vector3, number, number, number, number], tint?: string[]) => { const im = new THREE.InstancedMesh(g, m, n); im.frustumCulled = false; noInk(im); R.add(im); if (tint) for (let i = 0; i < n; i++) im.setColorAt(i, new THREE.Color(tint[i % tint.length])); this.T.push((t) => { for (let i = 0; i < n; i++) { const [p, a, b, c, s] = at(i, t); im.setMatrixAt(i, M.compose(p, Q.setFromEuler(E.set(a, b, c)), V(s, s, s))); } im.instanceMatrix.needsUpdate = true; }); };
    const fall = (i: number, t: number, v: number, h: number) => h - ((rnd(i, 3) * h + t * v * (0.8 + 0.4 * rnd(i, 4))) % h), X = (i: number, w: number) => (rnd(i, 1) - 0.5) * w, Z = (i: number) => -4 + 5.6 * rnd(i, 2);
    if (fx.includes("rain")) { cloud(420, new THREE.PlaneGeometry(0.011, 0.42), add2("#b9d4ff", 0.42), (i, t) => [V(X(i, 11), fall(i, t, 11, 6), Z(i)), 0, 0, 0.06, 1]); cloud(60, new THREE.RingGeometry(0.05, 0.065, 18).rotateX(-Math.PI / 2), add2("#cfe2ff", 0.5), (i, t) => { const q = (t * 2.2 + rnd(i, 8)) % 1; return [V(X(i + Math.floor(t * 2.2 + rnd(i, 8)) * 7, 8), 0.03, -2.6 + 3.8 * rnd(i, 2)), 0, 0, 0, 0.3 + 1.6 * q]; }); }
    if (fx.includes("confetti") || fx.includes("money")) { const $ = fx.includes("money"); cloud($ ? 70 : 150, new THREE.PlaneGeometry($ ? 0.26 : 0.075, $ ? 0.12 : 0.05), new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, map: $ ? label("$", 128, 60, "#6fc98a", "#1f5a36") : null, fog: false }), (i, t) => [V(X(i, 6) + 0.2 * Math.sin(t * 2 + i), fall(i, t, $ ? 1.1 : 1.4, 5), Z(i)), t * 3 + i, t * 2.1 + i * 2, i, 1], $ ? undefined : ["#ffd33d", "#ff4f7b", "#5ac8ff", "#7bf0a8", "#ffffff"]); }
    if (fx.includes("dust") || fx.includes("sparks")) { const s = fx.includes("sparks"); cloud(s ? 90 : 70, new THREE.PlaneGeometry(0.05, 0.05), add2(s ? "#ffb347" : "#cfd8ff", s ? 2 : 0.8, soft()), (i, t) => [V(X(i, 6) + 0.25 * Math.sin(t * 0.7 + i), (rnd(i, 3) * 4.4 + t * (s ? 0.75 : 0.13)) % 4.4, Z(i)), 0, 0, 0, 0.6 + 0.9 * rnd(i, 6) * (0.6 + 0.4 * Math.sin(t * 3 + i))]); }
  }
  update(f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const { j } = this, { shot, seed } = j, N = j.frames * (j.sub ?? 1), u = N > 1 ? f / (N - 1) : 0, t = f / FPS, T = j.t0 + t, beat = (T * j.bpm / 60) % 1, C = shot.characters, cs = shot.camera, { p, k: K } = this.L;
    const st = (q: { value: THREE.Vector3 }, a: number[]) => q.value.set(a[0], a[1], a[2]);
    st(TONE.uLitCol, p.lit); st(TONE.uShadeCol, p.shade); st(TONE.uShadeLift, p.lift); st(TONE.uBounce, K.bounce); TONE.uLambert.value = p.lambert; TONE.uSideK.value = p.sideK; TONE.uTerm.value = p.term; TONE.uSat.value = K.sat; st(CHAR.uCharTint, p.charTint); RIM.value.set(this.rim.r, this.rim.g, this.rim.b).multiplyScalar(0.75);
    const xs = this.marks.map((m) => m.x), mid = xs.length ? (Math.min(...xs) + Math.max(...xs)) / 2 : 0, si = C.findIndex((c) => c.name === cs.subject), tight = ["close", "extreme_close", "insert"].includes(cs.type), sub = si >= 0 ? this.marks[si] : null, sit = C.some((c) => c.action === "sit");
    // people
    C.forEach((c, i) => {
      const q = this.people[i], m = this.marks[i], at = C.findIndex((o) => o.name === c.look_at), seedN = [...c.name].reduce((a, x) => (a * 31 + x.charCodeAt(0)) % 997, 7), side = at >= 0 ? Math.sign(this.marks[at].x - m.x) : 0, away = c.look_at === "" && c.expression === "sad" && c.behind;
      const mv = act(c.action, t, beat, side, seedN, u), F = FACES[c.expression] ?? FACES.neutral;
      if (c.action === "look_around") { mv.hy = 0.5 * Math.sin(t * 2); mv.lx = 0.8 * Math.sin(t * 2); }
      q.root.position.copy(m); q.root.rotation.y = side * (tight && i === si ? 0.3 : 0.55) + (this.walk ? 0.42 : 0) + (away ? 2.5 : 0); if (side) { mv.hy = (mv.hy ?? 0) + side * 0.28; mv.lx = side * 0.5; }
      q.pose(mv, F, t, f, { x: 0, y: 0 });
    });
    // camera: H = metres of world from top to bottom of the frame
    let H = { wide: 4.1, medium: 2.35, close: 1.28, extreme_close: 0.86, over_shoulder: 2.2, low_angle: 2.9, aerial: 7, pov: 2.4, insert: 1.9 }[cs.type] ?? 2.35;
    if (!tight && xs.length > 1) H = Math.max(H, ((Math.max(...xs) - Math.min(...xs) + 0.95) * j.height) / j.width);
    const heroOnly = !!this.hero && !C.length, head = sit ? 1.12 : 1.4; if (heroOnly) H = 2.9 * (cs.type === "close" ? 0.8 : 1);
    if (this.hero && C.length && !tight) H = Math.max(H, 3.15);
    const E = ease(u), mix = 0.55 * E + 0.45 * u; let z = 1, orb = 0, dx = 0, dy = 0, roll = 0.008 * Math.sin(t * 0.8 + seed);
    ({ push_in: () => (z = lerp(1.13, 0.9, mix)), pull_out: () => (z = lerp(0.8, 1.12, mix)), crash_zoom: () => (z = lerp(0.5, 1, ease(u / 0.22)) * lerp(1, 0.86, u)), orbit: () => (orb = lerp(-0.55, 0.5, mix)), dolly: () => (dx = lerp(-0.42, 0.42, mix)), tilt_reveal: () => (dy = lerp(-1.1, 0, ease(u / 0.75))), track: () => (orb = lerp(0.12, -0.12, u)) } as Record<string, () => void>)[cs.move]?.();
    if (cs.move === "shake" || shot.effects.includes("shake")) { const a = 0.045 * Math.exp(-2 * t) * H; dx += a * (rnd(f, 1) - 0.5) * 2; dy += a * (rnd(f, 2) - 0.5) * 2; roll += 0.03 * (rnd(f, 3) - 0.5) * Math.exp(-2 * t); }
    H *= z * (1 - 0.012 * Math.exp(-6 * beat)); const dist = H / 2 / Math.tan(degToRad(FOV / 2)), cx = tight && sub ? sub.x : mid, cz = sub?.z ?? 0, top = this.hero && C.length ? 0.55 : 0.36, ly = heroOnly ? 1.45 : head - (0.5 - top) * H + dy, el = { aerial: 0.75, low_angle: -0.14 }[cs.type] ?? 0.07, base = tight ? 0.24 * (rnd(seed, 8) > 0.5 ? 1 : -1) : (rnd(seed, 8) - 0.5) * 0.3, yaw = base + orb;
    cam.position.set(cx + dx + Math.sin(yaw) * dist * Math.cos(el) + 0.006 * Math.sin(t * 1.7), Math.max(0.16, ly + Math.sin(el) * dist + 0.006 * Math.sin(t * 2.3)), cz + Math.cos(yaw) * dist * Math.cos(el)); cam.up.set(0, 1, 0); cam.lookAt(cx + dx, ly, cz); cam.rotateZ(roll);
    if (this.walk) { const w = t * 1.45, d = V(Math.sin(0.42), 0, Math.cos(0.42)).multiplyScalar(w); this.people.forEach((q) => q.root.position.add(d)); cam.position.add(d); }
    cam.fov = FOV; cam.near = 0.12; cam.far = 1500; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); cam.layers.enable(NOINK);
    const sx = this.walk ? cam.position.x : cx; this.sun.target.position.set(sx, 0.6, cz - 0.8); this.sun.position.copy(this.sun.target.position).addScaledVector(this.dir, 90); this.sky.position.copy(cam.position); scene.fog = this.fog; scene.background = null;
    if (this.hero) { const G = this.hero, s = heroOnly ? 0.92 : 0.72, inn = ease(t / 0.3); G.position.set(heroOnly ? 0 : cx, (heroOnly ? 1.5 : head + 0.86) + 0.035 * Math.sin(t * 1.9), heroOnly ? 0 : cz - 0.1); G.scale.setScalar(s * (inn + 0.12 * Math.sin(Math.PI * inn))); G.rotation.y = yaw * 0.8; this.heroTick!(t, beat, u, f); }
    this.T.forEach((q) => q(t, beat, u, f));
    return { focus: cam.position.distanceTo(V(cx, ly, heroOnly ? 0.1 : cz + 0.2)), blur: tight ? 17 : heroOnly ? 13 : H < 2.9 ? 11 : 5 };
  }
}
