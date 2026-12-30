// One shot of a film script (the job dict from studio/film/pipeline.py) in the skill's look: flat inked people in a painted 3D world.
// Composer order is the skill's: ink -> lens blur -> bloom -> neutral tone map -> grade.
import React, { useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, Composition, registerRoot, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { EffectComposer } from "@react-three/postprocessing";
import { BlendFunction, BloomEffect, ToneMappingEffect, ToneMappingMode } from "postprocessing";
import { InkPass, NOINK, noInkFallback } from "./skill/ink";
import { LensBlur } from "./skill/lensblur";
import { GradeEffect, GRADES, GRADE_STRENGTH, gradeFor } from "./skill/grade";
import { Actor, Fx, Pool } from "./skill/cast";
import { CHAR, TONE, untone } from "./skill/shade";
import { V, boxGeo, lam } from "./skill/build";
import { cloudHD, ctex } from "./skill/paint";
import { Expr, Pen, bodyFront, bodySide, fxBurst, fxContact, fxPuff, fxShadow, fxStars } from "./skill/toon";
import { EXPR, Spec, extras, outfit } from "./cast";
import { MJob, MusicStage } from "./music";
import { BED, LIGHT, buildSet, car, isIndoor } from "./sets";

type InShot = { name: string; action: string; expression: string; look_at: string; look: string; behind: boolean };
export type Job = {
  shot: { set: string; characters: InShot[]; camera: { type: string; move: string; subject: string }; lighting: string; effects: string[]; card?: string };
  cast: Spec[]; sets: { id: string; kind: string; palette: string[]; props: string[] }[]; frames: number; sub?: number; seed: number; width: number; height: number; bpm?: number; cut_in?: string; cut_out?: string;
};
const FPS = 30, FOV = 36, HEAD = 1.44, clamp = THREE.MathUtils.clamp, lerp = THREE.MathUtils.lerp;
const ease = (x: number) => { const u = clamp(x, 0, 1); return u * u * u * (u * (6 * u - 15) + 10); };
const rnd = (a: number, b = 0) => { const v = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return v - Math.floor(v); };
const total = (j: Job) => j.frames * (j.sub ?? 1);
const nameSeed = (n: string) => [...n].reduce((a, c) => (a * 31 + c.charCodeAt(0)) % 997, 7);

const LID = [0.5, 1, 1, 0.5];
const lid = (f: number, seed: number) => {
  let s = Math.round(8 + 40 * rnd(seed, 9));
  for (let n = 0; s <= f; n++) { if (f - s < 4) return LID[f - s]; s += Math.round(24 + 60 * rnd(seed * 31 + n, 13)); }
  return 0;
};

type Pose = { x: number; y: number; z: number; roll: number; side: boolean; mirror: boolean; draw: (p: Pen, light: number) => void; ground: boolean };

class Stage {
  root = new THREE.Group();
  private pool = new Pool();
  private actors: Actor[]; private blobs: Fx[][]; private fx: { m: THREE.Mesh; kind: string }[] = [];
  private sun = new THREE.DirectionalLight(); private sky: THREE.Mesh; private skyM: THREE.ShaderMaterial; private fog: THREE.Fog;
  private clouds: THREE.Mesh[] = []; private stars: THREE.Points | null = null; private car: THREE.Object3D | null = null;
  private L; private kind: string; private indoor: boolean; private marks: { x: number; z: number }[]; private v: number[];
  readonly sleeping: boolean; private sunDir: THREE.Vector3;

  constructor(private j: Job) {
    const R = this.root, { shot } = j, set = j.sets[0], C = shot.characters;
    this.kind = set.kind; this.indoor = isIndoor(set.kind); this.L = LIGHT[shot.lighting];
    buildSet(R, set.kind, set.palette, this.L);
    const { p, k, night } = this.L;
    // marks: front row spread on z = 0, "behind" people further back in the gaps
    const gap = this.kind === "corridor" ? 0.72 : j.width > j.height ? 1.12 : 0.86, front = C.filter((c) => !c.behind), back = C.filter((c) => c.behind);
    this.marks = C.map((c) => {
      const row = c.behind ? back : front, i = row.indexOf(c);
      return { x: (i - (row.length - 1) / 2) * gap * (c.behind ? 1.25 : 1) + (c.behind ? 0.42 : 0), z: c.behind ? -1.5 : i % 2 ? -0.12 : 0 };
    });
    this.v = C.map((c) => (c.action === "walk" ? (this.indoor ? 0.9 : 1.45) : c.action === "run" ? (this.indoor ? 2.0 : 3.6) : 0));
    this.sleeping = C.some((c) => c.action === "sleep");
    this.actors = C.map(() => new Actor(R)); this.blobs = C.map(() => [new Fx(R), new Fx(R)]);
    if (set.kind === "bedroom") {
      const w = this.sleeping ? 1.66 : 1.7, bl = lam("blanket" + (set.palette[1] ?? ""), () => ({ color: set.palette[1] ?? "#d9705f" }));
      const m = new THREE.Mesh(boxGeo(V(BED.x + 1.17 - w, 0.45, BED.z - 0.55), V(BED.x + 1.17, BED.top + (this.sleeping ? 0.56 : 0.08), BED.z + 0.62)), bl);
      const fold = new THREE.Mesh(boxGeo(V(BED.x + 1.17 - w - 0.02, 0.5, BED.z - 0.56), V(BED.x + 1.17 - w + 0.22, BED.top + (this.sleeping ? 0.58 : 0.1), BED.z + 0.64)), lam("fold", () => ({ color: "#f7eede" })));
      for (const q of [m, fold]) { q.castShadow = q.receiveShadow = true; R.add(q); }
    }
    if (set.props.includes("car")) { this.car = car(); R.add(this.car); }
    // light and sky
    const az = THREE.MathUtils.degToRad(this.indoor ? 142 : p.az), el = THREE.MathUtils.degToRad(this.indoor ? 40 : p.el);
    this.sunDir = V(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el));
    this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048); this.sun.color.set(p.sunCol); this.sun.intensity = p.sunI;
    const Rr = this.indoor ? 6 : 15, sc = this.sun.shadow.camera;
    sc.left = sc.bottom = -Rr; sc.right = sc.top = Rr; sc.near = 20; sc.far = 220; this.sun.shadow.bias = p.bias; this.sun.shadow.normalBias = p.normalBias * (Rr / 12);
    R.add(this.sun, this.sun.target);
    this.fog = new THREE.Fog(untone(p.fog), this.indoor ? 200 : p.fogNear, this.indoor ? 400 : p.fogFar);
    if (shot.effects.includes("fog")) { this.fog.near = this.indoor ? 5 : 4; this.fog.far = this.indoor ? 22 : 34; }
    const e = k.sky.e.map(THREE.MathUtils.degToRad);
    this.skyM = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false,
      uniforms: { c: { value: k.sky.c.map((h) => untone(h)) }, e: { value: new THREE.Vector4(e[1], e[2], e[3], e[4]) } },
      vertexShader: "varying vec3 vP; void main(){ vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader: `uniform vec3 c[5]; uniform vec4 e; varying vec3 vP; void main(){ float el = asin(clamp(normalize(vP).y, -1.0, 1.0));
        vec3 o = mix(c[0], c[1], smoothstep(0.0, e.x, el)); o = mix(o, c[2], smoothstep(e.x, e.y, el)); o = mix(o, c[3], smoothstep(e.y, e.z, el)); o = mix(o, c[4], smoothstep(e.z, e.w, el));
        gl_FragColor = vec4(o, 1.0); }` });
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(1100, 48, 24), this.skyM); this.sky.renderOrder = -1; this.sky.frustumCulled = false; R.add(this.sky);
    if (!this.indoor && !night) for (let i = 0; i < 5; i++) {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: cloudHD(i % 4, k.cloud), transparent: true, depthWrite: false, fog: false }));
      const w = 150 + (i % 3) * 40; m.position.set((i - 2) * 125 + 30, 150 + (i % 3) * 55, -640); m.scale.set(w, w / 2, 1); this.clouds.push(m); R.add(m);
    }
    if (!this.indoor && night) {
      const pts: number[] = [];
      for (let i = 0; i < 260; i++) { const a = -Math.PI * rnd(i, 1), h = 0.12 + 0.8 * rnd(i, 2); pts.push(900 * Math.cos(a) * Math.cos(h), 900 * Math.sin(h), 900 * Math.sin(a) * Math.cos(h)); }
      this.stars = new THREE.Points(new THREE.BufferGeometry().setAttribute("position", new THREE.Float32BufferAttribute(pts, 3)), new THREE.PointsMaterial({ color: "#dfe8ff", size: 3.5, sizeAttenuation: false, fog: false, depthWrite: false }));
      const moon = new THREE.Mesh(new THREE.CircleGeometry(34, 48), new THREE.MeshBasicMaterial({ color: new THREE.Color("#fff3d0").multiplyScalar(1.15), fog: false, depthWrite: false }));
      moon.position.set(125, 330, -800); R.add(this.stars, moon);
    }
    for (const kind of shot.effects) this.addFx(kind);
    noInkFallback(R);
  }

  private addFx(kind: string) {
    const soft = (key: string, stops: [number, string][]) => ctex(key, 256, 256, (g) => {
      const r = g.createRadialGradient(128, 128, 0, 128, 128, 128); g.clearRect(0, 0, 256, 256);
      for (const [o, c] of stops) r.addColorStop(o, c); g.fillStyle = r; g.fillRect(0, 0, 256, 256);
    });
    const add = (map: THREE.Texture, w: number, h: number, additive = true, n = 1) => {
      for (let i = 0; i < n; i++) {
        const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false, fog: false, side: THREE.DoubleSide, blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending }));
        m.userData.i = i; this.fx.push({ m, kind }); this.root.add(m);
      }
    };
    const draw = (key: string, fn: (p: Pen) => void) => ctex(key, 512, 512, (g) => { g.clearRect(0, 0, 512, 512); fn(new Pen(g)); });
    if (kind === "portal") add(ctex("portal", 512, 512, (g) => {
      g.clearRect(0, 0, 512, 512); g.lineCap = "round";
      for (let a = 0; a < 5; a++) { g.beginPath(); for (let i = 0; i < 90; i++) { const r = 30 + i * 2.2, t = a * 1.257 + i * 0.045; g.lineTo(256 + r * Math.cos(t), 256 + r * Math.sin(t)); } g.strokeStyle = ["#b48cff", "#7fe3ff", "#ff9be0", "#8f6bff", "#c9f4ff"][a]; g.lineWidth = 26; g.stroke(); }
      g.beginPath(); g.arc(256, 256, 236, 0, 7); g.lineWidth = 16; g.strokeStyle = "#241726"; g.stroke(); g.beginPath(); g.arc(256, 256, 226, 0, 7); g.lineWidth = 12; g.strokeStyle = "#e9dcff"; g.stroke();
    }), 2.7, 2.7, false);
    else if (kind === "aura") add(soft("aura", [[0, "rgba(255,226,130,.85)"], [0.45, "rgba(255,190,80,.35)"], [1, "rgba(255,170,60,0)"]]), 3.2, 3.2);
    else if (kind === "light_pillars") add(ctex("pillar", 64, 256, (g) => { const r = g.createLinearGradient(0, 0, 64, 0); r.addColorStop(0, "rgba(255,235,180,0)"); r.addColorStop(0.5, "rgba(255,235,180,.5)"); r.addColorStop(1, "rgba(255,235,180,0)"); g.clearRect(0, 0, 64, 256); g.fillStyle = r; g.fillRect(0, 0, 64, 256); }), 0.8, 14, true, 4);
    else if (kind === "smoke") add(draw("puff", (p) => fxPuff(p, 0.45)), 1.4, 1.4, false, 4);
    else if (kind === "sparks") add(draw("spark", (p) => fxStars(p, 0.4)), 1.3, 1.3, false, 2);
    else if (kind === "explosion") add(draw("burst", (p) => fxBurst(p, 0.4)), 3, 3, false);
    else if (kind === "energy_beam") add(soft("beam", [[0, "rgba(190,245,255,1)"], [0.5, "rgba(90,200,255,.7)"], [1, "rgba(60,140,255,0)"]]), 9, 0.5);
    // fog (scene fog), shake (camera) and glowing_eyes (drawn on the faces) need no card
  }

  /** where each person is and how they are drawn at frame f */
  private pose(i: number, f: number): Pose {
    const { shot, cast, seed } = this.j, c = shot.characters[i], sp = cast[i], N = total(this.j), t = f / FPS, m = this.marks[i], ns = nameSeed(sp.name);
    const v = this.v[i], glow = c.expression === "glowing" || c.action === "power" || shot.effects.includes("glowing_eyes"), o = outfit(sp), ex = extras(sp, glow);
    let expr: Expr = EXPR[c.expression], blink = c.expression === "sleeping" || c.expression === "happy" ? 0 : lid(f, ns + seed);
    const at = shot.characters.findIndex((q) => q.name === c.look_at), toward = at >= 0 ? Math.sign(this.marks[at].x - m.x) : 0;
    const other = shot.characters.length > 1 ? Math.sign(-m.x) : 0;
    let look = toward * 1.6, facing = toward as -1 | 0 | 1;
    const P: Pose = { x: m.x, y: 0, z: m.z, roll: 0, side: false, mirror: false, ground: true, draw: () => {} };
    if (c.action === "sleep") {
      P.x = BED.x + 0.62; P.y = BED.top + 0.24; P.z = BED.z + 0.34; P.roll = Math.PI / 2; P.ground = false; blink = 0; expr = "asleep";
      P.y += 0.008 * Math.sin(t * 2.2);
      P.draw = (p, light) => bodyFront(p, o, { mode: "stand", expr, light, seed: ns, extra: ex }); return P;
    }
    if (v > 0) {
      const all = this.v.every((q) => q > 0), T = N / FPS;
      // everybody moving: the camera travels with them; otherwise the walker arrives at the mark
      const d = all ? v * (t - T / 2) : Math.min(0, v * (t - 0.6 * T));
      P.x = m.x + d; P.side = true;
      const arrived = !all && t >= 0.6 * T, run = c.action === "run", stride = run ? 1.45 : 1, ph = ((d / (1.6 * stride)) % 1 + 1) % 1;
      if (!arrived) { P.draw = (p, light) => bodySide(p, o, { mode: "march", phase: ph, stride, stomp: run ? 1.7 : 1, expr, blink, light, seed: ns, extra: ex }); return P; }
      P.side = false; facing = (toward || other) as -1 | 0 | 1;
    }
    let tilt = 0, headTilt = 1.2 * Math.sin(t * 1.3 + ns), wave: number | undefined, mode: "stand" | "fall" = "stand";
    const said = Math.floor(f / 4);
    if (c.action === "talk") {
      const open = rnd(said, ns) > 0.42;
      expr = open ? (c.expression === "happy" ? "laugh" : c.expression === "neutral" ? "relief_open" : expr) : expr === "smile_closed" ? "smile_closed" : expr;
      wave = 0.35 + 0.3 * Math.sin(t * 4.2 + ns); headTilt = 3 * Math.sin(t * 3.1 + ns);
    } else if (c.action === "point") wave = 0.9 * ease(t / 0.35);
    else if (c.action === "look_around") { const s = Math.sin(t * 2.1); look = 2.4 * s; facing = (s > 0.35 ? 1 : s < -0.35 ? -1 : 0) as -1 | 0 | 1; }
    else if (c.action === "recoil") { const k = Math.exp(-3.2 * t); tilt = (m.x >= 0 ? 1 : -1) * 9 * ease(t / 0.18) * (0.45 + 0.55 * k); P.y = 0.16 * Math.max(0, Math.sin(Math.min(1, t / 0.32) * Math.PI)); wave = t < 0.9 ? 0.9 : undefined; }
    else if (c.action === "fall") { mode = "fall"; P.y = Math.max(0, 1.5 - 0.9 * t * t) + 0.15; P.roll = 0.35 * Math.sin(t * 2.4); P.ground = false; }
    else if (c.action === "fly" || c.action === "carried") { mode = "fall"; P.y = 0.75 + 0.1 * Math.sin(t * 2); P.roll = 0.1 * Math.sin(t * 1.6); }
    else if (c.action === "power") { P.y = 0.1 + 0.05 * Math.sin(t * 2.4); wave = 0.5 + 0.2 * Math.sin(t * 3); }
    if (c.expression === "happy" && c.action === "idle" && rnd(Math.floor(t / 1.4), ns) > 0.5) expr = "grin";
    P.draw = (p, light) => bodyFront(p, o, { mode, expr, look, facing, blink, tilt, headTilt, wave, light, seed: ns, extra: ex });
    return P;
  }

  update(f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const { shot, seed } = this.j, N = total(this.j), u = N > 1 ? f / (N - 1) : 0, t = f / FPS, C = shot.characters, cs = shot.camera;
    const poses = C.map((_, i) => this.pose(i, f)), si = C.findIndex((c) => c.name === cs.subject);
    // ---- framing: H = metres of world the frame shows top to bottom at the subject ----
    const tight = cs.type === "close" || cs.type === "extreme_close" || cs.type === "insert";
    let H = { wide: 4.3, medium: 2.7, close: 1.5, extreme_close: 1.0, over_shoulder: 2.5, low_angle: 3.0, aerial: 7.5, pov: 2.4, insert: 1.6 }[cs.type] ?? 2.7;
    if (cs.type === "wide" && this.j.width > this.j.height) H = 3.3;  // the panel is small on a phone
    const xs = poses.map((p) => p.x), mid = xs.length ? (Math.min(...xs) + Math.max(...xs)) / 2 : 0, follow = this.v.length > 0 && this.v.every((q) => q > 0);
    const marksX = this.marks.map((m) => m.x), sub = si >= 0 ? poses[si] : null;
    let cx = tight && sub ? sub.x : follow ? mid : marksX.length ? (Math.min(...marksX) + Math.max(...marksX)) / 2 : 0;
    if (!tight && marksX.length > 1) H = Math.max(H, ((Math.max(...marksX) - Math.min(...marksX) + 0.95) * this.j.height) / this.j.width);
    const kid = si >= 0 && this.j.cast[si].body === "small";
    let head = (kid ? 1.12 : HEAD) + (sub ? sub.y : 0), cz = sub ? sub.z : 0;
    if (this.sleeping && (!sub || C[si].action === "sleep")) { cx = BED.x - (tight ? 0.72 : 0.45); cz = BED.z; head = BED.top + 0.35; H = tight ? 1.7 : cs.type === "wide" ? 4.0 : 3.0; }
    const E = ease(u), lin = u;
    let k = 1, orb = 0, dx = 0, dy = 0, roll = 0;
    if (cs.move === "push_in") k = lerp(1.07, 0.93, 0.6 * E + 0.4 * lin); else if (cs.move === "pull_out") k = lerp(0.84, 1.1, 0.6 * E + 0.4 * lin);
    else if (cs.move === "crash_zoom") k = lerp(1.55, 0.92, ease(u / 0.32)) * lerp(1, 0.96, lin); else if (cs.move === "orbit") orb = lerp(-0.2, 0.2, lin);
    else if (cs.move === "dolly") dx = lerp(-0.3, 0.3, E); else if (cs.move === "tilt_reveal") dy = lerp(-0.9, 0, ease(u / 0.7)); else k = lerp(1.02, 0.97, lin);
    if (cs.move === "shake" || shot.effects.includes("shake")) { const a = 0.035 * H / 2.7 * Math.exp(-1.6 * t); dx += a * (rnd(f, 1) - 0.5) * 2; dy += a * (rnd(f, 2) - 0.5) * 2; roll = 0.02 * (rnd(f, 3) - 0.5) * Math.exp(-1.6 * t); }
    if (rnd(seed, 5) > 0.72 && !tight) roll += rnd(seed, 6) > 0.5 ? 0.03 : -0.03;
    H *= k;
    const dist = H / 2 / Math.tan(THREE.MathUtils.degToRad(FOV / 2)), top = this.sleeping ? 0.45 : 0.37, ly = head - (0.5 - top) * H + dy;
    const lift = { aerial: 0.85, low_angle: -0.22 }[cs.type] ?? (this.sleeping ? 0.2 : 0.05);
    const look = V(cx + dx, ly, cz), yaw = orb + (rnd(seed, 8) - 0.5) * (this.indoor ? 0.1 : 0.22) * (follow ? 0.3 : 1);
    cam.position.set(look.x + Math.sin(yaw) * dist * Math.cos(lift), Math.max(0.18, ly + Math.sin(lift) * dist), cz + Math.cos(yaw) * dist * Math.cos(lift));
    cam.up.set(0, 1, 0); cam.lookAt(look); cam.rotateZ(roll); cam.fov = FOV; cam.near = 0.15; cam.far = 1500; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); cam.layers.enable(NOINK);
    // ---- light uniforms ----
    const { p, k: K } = this.L, st = (q: { value: THREE.Vector3 }, a: number[]) => q.value.set(a[0], a[1], a[2]);
    st(TONE.uLitCol, p.lit); st(TONE.uShadeCol, p.shade); st(TONE.uShadeLift, p.lift); st(TONE.uBounce, K.bounce); TONE.uLambert.value = p.lambert; TONE.uSideK.value = p.sideK; TONE.uTerm.value = p.term; TONE.uSat.value = K.sat;
    st(CHAR.uCharTint, p.charTint); CHAR.uCharShade.value = p.charShade; CHAR.uGrad.value = p.charGrad; CHAR.uBodyGrad.value = p.bodyGrad; st(CHAR.uSideTint, p.sideTint);
    this.sun.target.position.set(look.x, 0, -2); this.sun.position.copy(this.sun.target.position).addScaledVector(this.sunDir, 100);
    this.sky.position.copy(cam.position); this.stars?.position.copy(cam.position); scene.fog = this.fog; scene.background = null;
    this.clouds.forEach((c) => c.lookAt(cam.position.x, c.position.y, cam.position.z));
    if (this.car) this.car.position.set(lerp(-15, 17, u), 0, -2.6);
    // ---- people ----
    const d0 = (dist < 3 ? 3 : dist < 6 ? 1.8 : 1.2) * (this.j.width > this.j.height ? 0.6 : 1),  // a wide panel shows people smaller
      lightA = Math.round(Math.atan2(-this.sunDir.y, this.sunDir.x) / (Math.PI / 4)) * (Math.PI / 4);
    poses.forEach((q, i) => {
      const a = this.actors[i], b = 1 + (q.side || q.roll ? 0 : 0.006 * Math.sin(t * 2.6 + i));
      a.r = this.pool.req(`${i}|${f}`, Math.round(600 * d0), Math.round(1000 * d0), d0, (pen) => q.draw(pen, lightA));
      a.mesh.visible = true; a.mesh.position.set(q.x, q.y, q.z);
      a.mesh.rotation.set(0, q.roll > 1 ? 0 : Math.atan2(cam.position.x - q.x, cam.position.z - q.z) * (q.side ? 0.4 : 1), q.roll); a.mesh.scale.set(1, b, 1); a.mesh.castShadow = p.actorShadow;
      const [s, c] = this.blobs[i];
      s.mesh.visible = c.mesh.visible = q.ground;
      if (q.ground) {
        const hl = Math.hypot(this.sunDir.x, this.sunDir.z), ox = -this.sunDir.x / hl, oz = -this.sunDir.z / hl, rot = Math.atan2(-ox, -oz), up = 1 / (1 + 1.5 * q.y);
        s.r = this.pool.req("|blob|shadow", 128, 256, 1, (pen) => fxShadow(pen, "#b0b2cc")); c.r = this.pool.req("|blob|contact", 128, 128, 1, (pen) => fxContact(pen, "#7f82a4"));
        s.mesh.position.set(q.x + ox * 0.42, 0.026, q.z + oz * 0.42); s.mesh.rotation.set(-Math.PI / 2, 0, rot); s.mesh.scale.set(0.72 * up, 1.4 * up, 1);
        c.mesh.position.set(q.x, 0.03, q.z); c.mesh.rotation.set(-Math.PI / 2, 0, rot); c.mesh.scale.set(0.56 * up, 0.42 * up, 1);
      }
    });
    this.pool.flush(); this.actors.forEach((a) => a.bind()); this.blobs.flat().forEach((b) => b.mesh.visible && b.bind());
    // ---- effect cards ----
    const fxX = sub ? sub.x : cx;
    for (const { m, kind } of this.fx) {
      const i = m.userData.i as number; m.quaternion.copy(cam.quaternion); const mat = m.material as THREE.MeshBasicMaterial;
      if (kind === "portal") { m.position.set(fxX, 1.45, cz - 0.75); m.rotateZ(t * 1.5); m.scale.setScalar((0.9 + 0.1 * ease(t / 0.4)) * (1 + 0.02 * Math.sin(t * 5))); }
      else if (kind === "aura") { m.position.set(fxX, 1.05, cz - 0.2); m.scale.setScalar(1 + 0.06 * Math.sin(t * 4)); }
      else if (kind === "light_pillars") { m.position.set(-4 + i * 2.6, 6, -4.2 - i); m.rotation.set(0, 0, 0); mat.opacity = 0.65 + 0.35 * Math.sin(t * 1.4 + i * 2); }
      else if (kind === "smoke") { const w = (t * 0.45 + i * 0.25) % 1; m.position.set(fxX + (i - 1.5) * 0.5, 0.3 + w * 2, cz - 0.4); m.scale.setScalar(0.5 + w); mat.opacity = 1 - w; }
      else if (kind === "sparks") { m.position.set(fxX + (i ? 0.62 : -0.6), 1.75 + 0.1 * Math.sin(t * 7 + i), cz + 0.05); m.rotateZ(t * 2 + i); }
      else if (kind === "explosion") { m.position.set(fxX, 1.2, cz - 0.5); m.scale.setScalar(0.3 + 1.2 * ease(t / 0.3)); mat.opacity = clamp(1.6 - t, 0, 1); }
      else if (kind === "energy_beam") { m.position.set(fxX + 3, 1.15, cz + 0.05); m.scale.y = 1 + 0.25 * Math.sin(t * 22); }
    }
    return { focus: sub && tight ? cam.position.distanceTo(V(sub.x, head, cz)) : dist, blur: tight ? 14 : cs.type === "medium" || cs.type === "over_shoulder" ? 9 : 0 };
  }
}

const makeBloom = () => new BloomEffect({ blendFunction: BlendFunction.ADD, intensity: 0.5, luminanceThreshold: 1.0, luminanceSmoothing: 0.2, mipmapBlur: true, levels: 6, radius: 0.6 });

const Inner: React.FC<{ job: Job }> = ({ job }) => {
  const f = useCurrentFrame(), { camera, scene } = useThree(), stage = useMemo(() => (job.bpm ? new MusicStage(job as unknown as MJob) : new Stage(job)), [job]);
  const fx = useMemo(() => ({ ink: new InkPass(scene, camera as THREE.PerspectiveCamera), lens: new LensBlur({ maxCoC: 24, nearScale: 1.2 }), bloom: makeBloom(),
    tone: new ToneMappingEffect({ mode: ToneMappingMode.NEUTRAL }), grade: new GradeEffect(GRADES.day, GRADE_STRENGTH.day) }), [camera, scene]);
  const post = useMemo(() => (
    <EffectComposer multisampling={4}>
      <primitive object={fx.ink} dispose={null} /><primitive object={fx.lens.pre} dispose={null} /><primitive object={fx.lens.main} dispose={null} />
      <primitive object={fx.bloom} dispose={null} /><primitive object={fx.tone} dispose={null} /><primitive object={fx.grade} dispose={null} />
    </EffectComposer>), [fx]);
  const d = stage.update(f, camera as THREE.PerspectiveCamera, scene);
  fx.lens.focus = d.focus; fx.lens.cInf = d.blur; gradeFor(fx.grade, LIGHT[job.shot.lighting].grade);
  return <><primitive object={stage.root} dispose={null} />{post}</>;
};

/** a paper, phone or screen filling the frame: "paper: heading / line / !STAMP" */
const Card: React.FC<{ job: Job }> = ({ job }) => {
  const f = useCurrentFrame(), N = total(job), [, kind, text] = job.shot.card!.match(/^(\w+): (.*)$/)!, [head, ...rows] = text.split(" / ");
  const paper = kind === "paper", ink = paper ? "#2a2130" : "#eaf6ff", stampAt = Math.min(12, N / 3), k = ease((f - stampAt) / 5);
  return (
    <AbsoluteFill style={{ background: paper ? "radial-gradient(#a8683e, #5d3623)" : "radial-gradient(#3b4a86, #141a36)", fontFamily: "Inter", alignItems: "center", justifyContent: "center" }}>
      <div style={{ position: "relative", width: kind === "phone" ? 620 : 800, minHeight: 330, boxSizing: "border-box", padding: "34px 48px 84px", color: ink, border: "7px solid #241726",
        borderRadius: paper ? 6 : kind === "phone" ? 44 : 18, background: paper ? "#fbf3df" : kind === "phone" ? "#26315f" : "#123a4d", boxShadow: "0 18px 0 rgba(20,10,30,.35)",
        transform: `scale(${lerp(0.94, 1.06, f / Math.max(1, N - 1))}) rotate(${paper ? -2.5 : 0}deg)` }}>
        <div style={{ fontSize: 50, fontWeight: 900, borderBottom: `5px solid ${paper ? "#d7263d" : "#58d6c9"}`, paddingBottom: 12, marginBottom: 16 }}>{head}</div>
        {rows.filter((r) => r[0] !== "!").map((r) => <div key={r} style={{ fontSize: 40, fontWeight: 700, lineHeight: 1.35 }}>{r}</div>)}
        {rows.filter((r) => r[0] === "!" && f >= stampAt).map((r) => <div key={r} style={{ position: "absolute", right: 30, top: 130, fontSize: 64, fontWeight: 900, color: "#d7263d", border: "8px solid #d7263d",
          padding: "2px 22px", borderRadius: 12, background: "rgba(251,243,223,.85)", transform: `rotate(-12deg) scale(${lerp(1.8, 1, k)})` }}>{r.slice(1)}</div>)}
      </div>
    </AbsoluteFill>);
};

/** the first and last frames of a shot: "whip" smears sideways, "flash" burns out to white, "zoom" punches in */
const Cut: React.FC<{ job: Job; children: React.ReactNode }> = ({ job, children }) => {
  const f = useCurrentFrame(), N = total(job), n = 5, a = job.cut_in && f < n ? 1 - f / n : 0, b = job.cut_out && f >= N - n ? (f - (N - n - 1)) / n : 0;
  const kind = a ? job.cut_in : b ? job.cut_out : "", k = (a || b) ** 1.6, dir = a ? 1 : -1;
  return <AbsoluteFill style={{ background: "#0d0a18" }}><svg width="0" height="0" style={{ position: "absolute" }}><filter id="whip" x="-20%" width="140%"><feGaussianBlur stdDeviation={`${70 * k} 0`} /></filter></svg>
    <AbsoluteFill style={kind === "whip" ? { filter: "url(#whip)", transform: `translateX(${dir * 26 * k}%) scale(${1 + 0.6 * k})` } : kind === "zoom" ? { transform: `scale(${1 + 0.7 * k})`, filter: `blur(${10 * k}px)` } : {}}>{children}</AbsoluteFill>
    {kind === "flash" && <AbsoluteFill style={{ background: "#fff", opacity: k }} />}</AbsoluteFill>;
};

const Shot: React.FC<{ job: Job }> = ({ job }) => job.shot.card ? <Card job={job} /> : (
  <Cut job={job}>
    <ThreeCanvas width={job.width} height={job.height} shadows gl={{ antialias: false, stencil: false, toneMappingExposure: 1.0 }} camera={{ fov: FOV, near: 0.15, far: 1500 }}><Inner job={job} /></ThreeCanvas>
  </Cut>
);
registerRoot(() => <Composition id="Shot" component={Shot} width={1080} height={1920} fps={FPS} durationInFrames={1} defaultProps={{ job: null as unknown as Job }}
  calculateMetadata={({ props }) => ({ durationInFrames: props.job ? total(props.job) : 1, width: props.job?.width ?? 1080, height: props.job?.height ?? 1920 })} />);
