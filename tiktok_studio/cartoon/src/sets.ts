// Places a shot can happen in, and the light for each lighting preset. Ground is y = 0, people stand at z = 0, camera at +z.
import * as THREE from "three";
import { Batch, V, boxGeo, house, lam, prop, quad } from "./skill/build";
import { cobbleHD, ctex, grassHD, planksHD, rep, stoneHD } from "./skill/paint";
import { LIGHTS, LOOK, LightPreset, WorldLook } from "./skill/lights";

export type Light = { p: LightPreset; k: WorldLook; night: boolean; grade: "day" | "golden" };
const NIGHT: LightPreset = { ...LIGHTS.day, az: -130, el: 42, lit: [0.5, 0.62, 1.12], shade: [0.13, 0.15, 0.36], lift: [0.02, 0.03, 0.1], charTint: [0.72, 0.82, 1.0],
  charShade: 0.8, sideTint: [0.7, 0.72, 0.95], fog: "#2b3f7a", fogNear: 18, fogFar: 160 };
const night = (c: string[]): WorldLook => ({ ...LOOK.day, sky: { c, e: [0, 4, 12, 26, 50] }, sat: 1.0, cloud: LOOK.golden.cloud });
const DAY = { p: LIGHTS.day, k: LOOK.day, night: false, grade: "day" as const };
const mk = (o: Partial<LightPreset>, sky: string[]): Light => ({ p: { ...NIGHT, ...o }, k: night(sky), night: true, grade: "day" });
export const LIGHT: Record<string, Light> = {
  warm_interior: DAY, lab_white: DAY,
  golden_hour: { p: { ...LIGHTS.golden, az: 128, el: 24, lit: [1.62, 1.02, 0.56], shade: [0.3, 0.24, 0.42] }, k: LOOK.golden, night: false, grade: "golden" },
  night_blue: mk({}, ["#4a63b0", "#38509c", "#263a80", "#182660", "#0e1840"]),
  horror_dark: mk({ lit: [0.42, 0.5, 0.78], shade: [0.1, 0.11, 0.24], fog: "#26304f", fogNear: 6, fogFar: 60 }, ["#39456b", "#2c3758", "#1f2844", "#151b30", "#0c1020"]),
  portal_glow: mk({ lit: [0.72, 0.56, 1.2], shade: [0.2, 0.13, 0.42], charTint: [0.86, 0.76, 1.0], fog: "#4a2f86" }, ["#7a55c8", "#5f3fae", "#43298a", "#2a1a60", "#180f3c"]),
  alarm_red: mk({ lit: [1.3, 0.42, 0.36], shade: [0.34, 0.09, 0.14], charTint: [1.0, 0.72, 0.68], fog: "#6b1f2a" }, ["#a83a3a", "#842c33", "#5f1f2b", "#3d1420", "#220b14"]),
};

const col = (c: string) => lam("c" + c, () => ({ color: c }));
const glow = (c: string, k = 1.4) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), fog: false });
const box = (b: Batch, x: number, y: number, z: number, w: number, h: number, d: number, m: THREE.Material, bottom = false) =>
  b.add(boxGeo(V(x - w / 2, y, z - d / 2), V(x + w / 2, y + h, z + d / 2), 0, bottom), m);
const cyl = (b: Batch, x: number, y: number, z: number, r0: number, r1: number, h: number, m: THREE.Material) =>
  b.add(new THREE.CylinderGeometry(r1, r0, h, 20).translate(0, h / 2, 0), m, new THREE.Matrix4().makeTranslation(x, y, z));
const floorQ = (x: number, z0: number, z1: number, u: number, v: number, y = 0) => quad(V(-x, y, z1), V(x, y, z1), V(x, y, z0), V(-x, y, z0), u, v);
const pal = (p: string[], i: number, d: string) => p[i] ?? d;
const wallTex = (c: string, kind: string) => ctex(`wp${c}${kind}`, 512, 512, (g, r) => {
  g.fillStyle = c; g.fillRect(0, 0, 512, 512);
  g.fillStyle = "rgba(255,255,255,.10)"; for (let x = 0; x < 512; x += 128) g.fillRect(x, 0, 60, 512);
  g.fillStyle = "rgba(60,30,60,.05)"; for (let i = 0; i < 40; i++) g.fillRect(r() * 512, r() * 512, 30 + r() * 80, 3);
  if (kind === "panel") { g.strokeStyle = "rgba(40,40,70,.35)"; g.lineWidth = 5; for (let x = 0; x <= 512; x += 256) for (let y = 0; y <= 512; y += 256) g.strokeRect(x, y, 256, 256); }
});

export const BED = { x: 0, z: -1.35, top: 0.62 };

/** indoor set: floor, back and side walls, a window showing the sky, and furniture by kind */
const room = (root: THREE.Object3D, kind: string, p: string[], L: Light) => {
  const shell = new Batch(), b = new Batch(), hall = kind === "corridor", X = hall ? 1.9 : 4.2, Z = hall ? -14 : -3.2, H = 4.8;
  const tech = ["lab", "control_room", "silo"].includes(kind);
  const wc = pal(p, 0, { bedroom: "#8fb0c9", apartment: "#e0b27c", corridor: "#c9b48a", lab: "#dfe8ec", control_room: "#6f7f9c", silo: "#8d8f98" }[kind] ?? "#d9c3a0");
  const wall = lam("wall" + wc + tech, () => ({ map: rep(wallTex(wc, tech ? "panel" : "stripe"), 1, 1) }));
  const fl = tech ? lam("tile", () => ({ map: stoneHD("tileHD", ["#c9d2d8", "#bfc9d0", "#d3dbe0", "#b6c1c9"], "#8e9aa4") })) : lam("planksHD", () => ({ map: planksHD() }));
  shell.add(floorQ(X, Z, 9, 3, 4), fl);
  shell.add(quad(V(-X, 0, Z), V(X, 0, Z), V(X, H, Z), V(-X, H, Z), X / 1.2, H / 2.4), wall);
  shell.add(quad(V(-X, 0, 9), V(-X, 0, Z), V(-X, H, Z), V(-X, H, 9), 6, H / 2.4), wall);
  shell.add(quad(V(X, 0, Z), V(X, 0, 9), V(X, H, 9), V(X, H, Z), 6, H / 2.4), wall);
  const trim = col("#f3ead8"), wood = col("#a8683e"), dark = col("#6b4430");
  box(shell, 0, 0, Z + 0.05, 2 * X, 0.2, 0.1, trim); box(shell, 0, H - 0.16, Z + 0.05, 2 * X, 0.16, 0.12, trim);
  if (hall) {
    for (let i = 0; i < 4; i++) for (const s of [-1, 1]) {
      const z = -1.2 - i * 3.2; box(b, s * (X - 0.05), 0, z, 0.12, 2.25, 1.15, trim); box(b, s * (X - 0.09), 0, z, 0.12, 2.12, 0.95, col("#7a4a35"));
      cyl(b, s * (X - 0.18), 1.0, z + 0.36, 0.04, 0.04, 0.08, col("#e8c45a"));
    }
    shell.add(floorQ(0.7, Z, 9, 1, 1, 0.012), col(pal(p, 1, "#9c3f46")));
  } else if (!tech) {
    const wx = kind === "bedroom" ? 1.0 : -0.95, wy = 1.35, sky = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 1.45), glow(L.night ? "#3c56a8" : L.grade === "golden" ? "#ffb877" : "#9fd0f5", L.night ? 0.7 : 1.0));
    sky.position.set(wx, wy + 0.72, Z + 0.02); root.add(sky);
    for (const [x, y, w, h] of [[0, -0.1, 1.8, 0.12], [0, 1.45, 1.7, 0.1], [-0.8, 0, 0.1, 1.45], [0.8, 0, 0.1, 1.45], [0, 0, 0.06, 1.45], [0, 0.7, 1.5, 0.06]]) box(b, wx + x, wy + y, Z + 0.09, w, h, 0.12, trim);
    const cur = col(pal(p, 1, kind === "bedroom" ? "#d9705f" : "#3f8c84"));
    for (const s of [-1, 1]) for (let i = 0; i < 3; i++) cyl(b, wx + s * (0.86 + i * 0.13), 0.75, Z + 0.24, 0.09, 0.07, 2.25, cur);
    box(b, wx, 3.0, Z + 0.24, 2.7, 0.06, 0.06, dark);
  }
  if (kind === "bedroom") {
    const { x, z, top } = BED;
    box(b, x, 0.2, z, 2.4, 0.22, 1.2, wood); box(b, x - 1.22, 0, z, 0.12, 1.25, 1.3, dark); box(b, x + 1.22, 0, z, 0.1, 0.72, 1.3, dark);
    box(b, x, 0.42, z, 2.3, 0.2, 1.14, col("#f4efe4")); box(b, x - 0.88, top, z - 0.3, 0.56, 0.22, 0.6, col("#ffffff"));
    box(b, 2.0, 0, -2.5, 0.7, 0.6, 0.6, wood); cyl(b, 2.0, 0.6, -2.5, 0.05, 0.05, 0.3, dark); cyl(b, 2.0, 0.86, -2.5, 0.24, 0.14, 0.3, L.night ? glow("#ffd98a", 1.5) : col("#ffe0a0"));
    shell.add(new THREE.CircleGeometry(1.35, 40).rotateX(-Math.PI / 2), col(pal(p, 2, "#e8b84a")), new THREE.Matrix4().makeTranslation(0, 0.013, 0.7));
    box(b, -1.1, 1.75, Z + 0.06, 0.8, 0.6, 0.06, dark); box(b, -1.1, 1.8, Z + 0.1, 0.7, 0.5, 0.04, col("#5fae9b"));
  } else if (kind === "apartment") {
    const sofa = col(pal(p, 2, "#5f7fb8"));
    box(b, 1.35, 0.12, -2.3, 2.1, 0.38, 0.95, sofa); box(b, 1.35, 0.5, -2.72, 2.1, 0.6, 0.24, sofa); for (const s of [-1, 1]) box(b, 1.35 + s * 1.05, 0.12, -2.3, 0.24, 0.66, 0.98, sofa);
    box(b, 0.85, 0.5, -2.5, 0.42, 0.4, 0.16, col("#f0c04a"));
    box(b, 1.35, 1.75, Z + 0.06, 1.2, 0.85, 0.06, dark); box(b, 1.35, 1.8, Z + 0.1, 1.08, 0.73, 0.04, col("#e88a5a"));
    cyl(b, -2.0, 0, -2.6, 0.24, 0.3, 0.45, col("#c96a4a")); prop(b, {}, "plant_bushLarge", -2.0, 0.4, -2.6, 0.95);
    shell.add(floorQ(1.7, -1.7, 1.3, 1, 1, 0.013), col("#c25a5a")); shell.add(floorQ(1.5, -1.5, 1.1, 1, 1, 0.02), col("#efd9b0"));
  } else if (tech) {
    for (let i = -2; i <= 2; i++) {
      box(b, i * 1.35, 0, Z + 0.35, 1.2, 1.0, 0.6, col("#55637d")); box(b, i * 1.35, 1.3, Z + 0.12, 1.15, 0.85, 0.14, col("#2f394d"));
      const s = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 0.7), glow(["#58d6c9", "#ffb347", "#6fb4ff"][(i + 6) % 3], 0.95)); s.position.set(i * 1.35, 1.725, Z + 0.2); root.add(s);
      for (let k = 0; k < 4; k++) cyl(b, i * 1.35 - 0.4 + k * 0.26, 1.0, Z + 0.4, 0.05, 0.05, 0.05, col(["#e2453c", "#f2c14e", "#58c28a", "#e2453c"][k]));
    }
  }
  shell.build(root, false); b.build(root);
};

const street = (root: THREE.Object3D, L: Light, p: string[]) => {
  const g = new Batch(), b = new Batch();
  g.add(floorQ(200, -200, 60, 100, 65), lam("grassHD", () => ({ map: grassHD() })));
  g.add(floorQ(60, -4.2, 6.5, 30, 2.7, 0.012), lam("cobbleHD", () => ({ map: cobbleHD() })));
  const cope = lam("copeHD", () => ({ map: stoneHD("copeHD", ["#e6dccd", "#ddd3c3", "#ece4d6", "#d6cbba"], "#aea293") }));
  g.add(boxGeo(V(-60, 0, -4.2), V(60, 0.12, -3.9), 2), cope); g.add(floorQ(60, -6.5, -4.2, 30, 1.2, 0.1), cope);
  let x = -34, i = 0;
  while (x < 34) { const w = [7, 9][i % 2], h = [7, 8.4, 9.8][(i * 2) % 3]; house(b, x + w / 2, -10.5, 0, w, 8, h, (i * 3 + 1) % 8, 0); x += w + (i % 3 === 2 ? 2.6 : 0.25); i++; }
  for (const [tx, h] of [[-7.4, 4.6], [3.3, 5.2], [12.5, 4.8], [-16, 5]]) { cyl(b, tx, 0.1, -5.2, 0.5, 0.5, 0.16, cope); prop(b, {}, "tree_oak", tx, 0.1, -5.2, h); }
  const iron = col("#39414f"), bulb = L.night ? glow("#ffdf96", 2.2) : col("#fff0c4");
  for (const lx of [-11, -1.7, 8]) { cyl(b, lx, 0.1, -4.5, 0.09, 0.05, 3.3, iron); cyl(b, lx, 3.4, -4.5, 0.14, 0.2, 0.36, bulb); cyl(b, lx, 3.76, -4.5, 0.26, 0.04, 0.2, iron); }
  g.build(root, false); b.build(root);
};

const plain = (root: THREE.Object3D) => {
  const g = new Batch(), b = new Batch(), gr = lam("grassHD", () => ({ map: grassHD() }));
  g.add(floorQ(400, -400, 60, 200, 115), gr);
  for (const [x, z, r, h] of [[-26, -60, 30, 9], [30, -75, 38, 12], [4, -120, 60, 16]]) g.add(new THREE.SphereGeometry(1, 40, 16, 0, 7, 0, Math.PI / 2), lam("hill", () => ({ color: "#6fae4c" })), new THREE.Matrix4().compose(V(x, -0.2, z), new THREE.Quaternion(), V(r, h, r)));
  prop(b, {}, "tree_oak", -3.4, 0, -9, 5.4); prop(b, {}, "plant_bushLarge", 2.6, 0, -6, 0.9); prop(b, {}, "plant_bushLarge", -1.9, 0, -4.4, 0.6);
  g.build(root, false); b.build(root);
};

/** a little car, front toward +x, for a street set with the prop "car" */
export const car = (paint = "#d8453a") => {
  const o = new THREE.Group(), b = new Batch(), m = col(paint), glass = col("#bfe0ee"), dk = col("#2c2f3a");
  box(b, 0, 0.35, 0, 3.7, 0.62, 1.6, m, true); box(b, -0.2, 0.97, 0, 2.0, 0.58, 1.4, m); box(b, -0.2, 1.03, 0, 1.75, 0.42, 1.44, glass);
  box(b, -0.2, 1.0, 0, 0.12, 0.55, 1.46, m); box(b, 1.87, 0.6, 0.5, 0.06, 0.2, 0.3, glow("#fff2b8", 2)); box(b, 1.87, 0.6, -0.5, 0.06, 0.2, 0.3, glow("#fff2b8", 2));
  for (const x of [-1.15, 1.15]) for (const z of [-0.75, 0.75]) b.add(new THREE.CylinderGeometry(0.36, 0.36, 0.26, 24).rotateX(Math.PI / 2), dk, new THREE.Matrix4().makeTranslation(x, 0.36, z));
  b.build(o); return o;
};

export const isIndoor = (k: string) => !["street", "town_night", "plain"].includes(k);
export const buildSet = (root: THREE.Object3D, kind: string, palette: string[], L: Light) => (isIndoor(kind) ? room(root, kind, palette, L) : kind === "plain" ? plain(root) : street(root, L, palette));
