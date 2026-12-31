// Articulated R6-style characters: outfits, sculpted hair, weapons and poses. One saved design always builds the same body.
import * as T from 'three';
import { mat, rbox, uvBox, rng, hash, makeCanvas } from './kit.js';
import { drawFace, faceTexture } from './face.js';

const add = (parent, geo, material, pos = [0, 0, 0], rot = [0, 0, 0], s = 1) => {
  if (material.userData.tile && !geo.userData.keepUv) uvBox(geo, material.userData.tile);
  const m = new T.Mesh(geo, material);
  m.position.set(...pos); m.rotation.set(...rot); Array.isArray(s) ? m.scale.set(...s) : m.scale.setScalar(s);
  m.castShadow = m.receiveShadow = true; parent.add(m);
  return m;
};
const joint = (parent, x, y, z) => { const g = new T.Group(); g.position.set(x, y, z); parent.add(g); return g; };

function spike(len, w, bend) { // a tapered lock that curls toward +z as it grows along +y
  const g = new T.ConeGeometry(w, len, 7, 6), p = g.attributes.position;
  g.translate(0, len / 2, 0);
  for (let i = 0; i < p.count; i++) { const k = p.getY(i) / len; p.setZ(i, p.getZ(i) * 0.62 + bend * k * k); p.setX(i, p.getX(i) * (1 + 0.35 * Math.sin(k * Math.PI))); }
  g.computeVertexNormals();
  return g;
}
const UP = new T.Vector3(0, 1, 0);
function lock(head, m, pos, dir, len, w, bend = 0.2) {
  const x = add(head, spike(len, w, bend), m, pos);
  x.quaternion.setFromUnitVectors(UP, new T.Vector3(...dir).normalize());
  return x;
}
function hair(head, d, r) {
  if (!d.hair || d.hair === 'none') return;
  const m = mat('hair', d.hairColor ?? '#3a2418', { roughness: 0.42, envMapIntensity: 0.8 });
  const top = 1.42;
  const long = d.hair === 'long', tidy = d.hair === 'swept', messy = d.hair === 'messy';
  add(head, rbox(1.66, 0.74, 1.6, 0.36), m, [0, top - 0.2, -0.05]);
  add(head, rbox(1.64, long ? 1.9 : 1.15, 0.56, 0.26), m, [0, long ? 0.42 : 0.86, -0.58]);
  for (const s of [-1, 1]) lock(head, m, [s * 0.76, 1.18, 0.34], [s * 0.05, -1, 0.05], long ? 1.5 : 0.62, 0.19, 0.04); // sideburns
  // fringe over the forehead
  const n = tidy ? 6 : 7;
  for (let i = 0; i < n; i++) {
    const k = i / (n - 1) - 0.5, x = k * 1.36;
    if (tidy) lock(head, m, [x - 0.2, 1.46, 0.6], [0.55 + k * 0.9, -0.85, 0.5], 0.62 + Math.abs(k) * 0.3, 0.25, -0.06);
    else lock(head, m, [x, 1.38, 0.62], [k * 0.9 + (r() - 0.5) * 0.7, -1, 0.42], 0.5 + r() * 0.26, 0.22, -0.12);
  }
  if (d.hat) return; // a hat sits where the crown spikes would be
  if (!tidy && !long) for (let i = 0; i < 6; i++) lock(head, m, [(i / 5 - 0.5) * 1.3, 1.5, 0.5], [(i / 5 - 0.5) * 1.1, 0.75 + r() * 0.5, 0.75], 0.6 + r() * 0.3, 0.26, -0.3); // hides the cap edge
  // crown spikes, in rings that stand up more toward the middle
  const rings = messy ? [[0.68, 9, 0.62, 0.95], [0.42, 7, 1.25, 0.95], [0.1, 3, 2.4, 0.9]] : tidy ? [[0.6, 7, 0.9, 0.62], [0.25, 5, 1.6, 0.66]] : [[0.62, 8, 0.45, 0.5], [0.3, 6, 1.1, 0.42]];
  if (long) { add(head, rbox(1.72, 0.5, 1.62, 0.24), m, [0, top + 0.12, -0.05]); for (const s of [-1, 1]) for (let i = 0; i < 4; i++) lock(head, m, [s * 0.12, top + 0.3, 0.5 - i * 0.34], [s, -0.42, 0.12], 0.95, 0.3, -0.12); } // parted and smooth
  else for (const [rad, count, lift, len] of rings) for (let i = 0; i < count; i++) {
    const a = (i / count) * 6.283 + r() * 0.5, x = Math.cos(a), z = Math.sin(a);
    if (z > 0.75 && rad > 0.6) continue;
    lock(head, m, [x * rad, top + 0.02 - rad * 0.12, z * rad - 0.05], tidy ? [x * 0.5 + 0.35, lift, z * 0.5 - 0.7] : [x + (r() - 0.5) * 0.6, lift, z + (r() - 0.5) * 0.6 - 0.2], len * (0.8 + r() * 0.5), 0.27, tidy ? 0.2 : (r() - 0.3) * 0.5);
  }
  if (messy) for (let i = 0; i < 9; i++) { const a = Math.PI + (i / 8) * Math.PI; lock(head, m, [Math.cos(a) * 0.72, 0.95 - r() * 0.35, Math.sin(a) * 0.62 - 0.1], [Math.cos(a) * 0.9, -0.35 + r() * 0.5, Math.sin(a) * 0.9], 0.55 + r() * 0.2, 0.24, 0.2); }
  if (long) for (let i = 0; i < 7; i++) lock(head, m, [-0.66 + i * 0.22, 0, -0.62], [(i - 3) * 0.06, -1, -0.1], 0.9 + r() * 0.3, 0.24, 0.1);
}

export function emblem(kind, color) {
  const g = makeCanvas(256); g.fillStyle = g.strokeStyle = color; g.lineWidth = 20; g.lineCap = g.lineJoin = 'round'; g.textAlign = 'center'; g.textBaseline = 'middle';
  if (kind === 'trident') { g.beginPath(); g.moveTo(128, 236); g.lineTo(128, 30); g.moveTo(58, 56); g.quadraticCurveTo(56, 142, 128, 142); g.quadraticCurveTo(200, 142, 198, 56); g.stroke(); for (const x of [58, 128, 198]) { const y = x === 128 ? 10 : 34; g.beginPath(); g.moveTo(x, y); g.lineTo(x - 20, y + 34); g.lineTo(x + 20, y + 34); g.fill(); } }
  else if (kind === 'crown') { g.beginPath(); for (const p of [[40, 200], [30, 80], [82, 134], [128, 50], [174, 134], [226, 80], [216, 200]]) g.lineTo(...p); g.fill(); }
  else if (kind === 'peak') { for (const [y, q] of [[0, 1], [84, 0.62]]) { g.beginPath(); g.moveTo(128, 26 + y); g.lineTo(128 + 100 * q, 26 + y + 118 * q); g.lineTo(128 + 58 * q, 26 + y + 118 * q); g.lineTo(128, 26 + y + 52 * q); g.lineTo(128 - 58 * q, 26 + y + 118 * q); g.lineTo(128 - 100 * q, 26 + y + 118 * q); g.fill(); } }
  else if (kind === 'zero') { g.lineWidth = 34; g.beginPath(); g.ellipse(128, 128, 62, 88, 0, 0, 7); g.stroke(); }
  else { g.font = '900 210px Inter, sans-serif'; g.lineWidth = 16; g.strokeStyle = 'rgba(0,0,0,.45)'; g.strokeText(kind, 128, 138); g.fillText(kind, 128, 138); }
  const t = new T.CanvasTexture(g.canvas); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4;
  return t;
}
export function sign(text, bg, fg, w = 512, h = 128) { // a painted shop sign or poster
  const g = makeCanvas(w, h); g.canvas.width = w; g.canvas.height = h; g.fillStyle = bg; g.fillRect(0, 0, w, h); g.fillStyle = fg; g.font = `900 ${h * 0.66}px Inter, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, w / 2, h * 0.54, w * 0.92);
  const t = new T.CanvasTexture(g.canvas); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t;
}

export function weapon(kind) { // the handle sits at the origin, the blade grows along +z
  const w = new T.Group(), wake = kind === 'awakened' || kind === 'half';
  const gold = mat('metal', '#f2b632'), dark = mat('leather', '#3a2230'), old = mat('metal', '#8b8f98', { roughness: 0.5 });
  const guard = kind === 'kings' ? gold : kind === 'awakened' ? mat('metal', '#2b3350') : old;
  add(w, new T.CylinderGeometry(0.12, 0.12, 0.95, 8), dark, [0, 0, -0.05], [Math.PI / 2, 0, 0]);
  for (let i = 0; i < 4; i++) add(w, new T.TorusGeometry(0.125, 0.028, 5, 10), guard, [0, 0, -0.38 + i * 0.22]);
  add(w, new T.IcosahedronGeometry(0.2, 1), guard, [0, 0, -0.6]);
  add(w, rbox(1.3, 0.24, 0.24, 0.1), guard, [0, 0, 0.5]);
  for (const s of [-1, 1]) add(w, new T.ConeGeometry(0.15, 0.5, 6), guard, [s * 0.74, 0, 0.62], [Math.PI / 2, 0, s * -0.5]);
  const gem = kind === 'steel' ? null : mat('glow', kind === 'kings' ? '#ff3b4d' : '#2fe6ff', { emissiveIntensity: kind === 'broken' ? 0.7 : 4 });
  if (gem) add(w, new T.OctahedronGeometry(0.17), gem, [0, 0.12, 0.5]);
  const len = { broken: 0.42, half: 1.7, awakened: 4.6, kings: 4, steel: 3.5 }[kind];
  const blade = mat('metal', { kings: '#ffe7a8', awakened: '#cdf6ff', half: '#c5dce8', broken: '#7f858c' }[kind] ?? '#dfe5ee', kind === 'broken' ? { roughness: 0.6 } : wake ? { emissive: '#16b8e6', emissiveIntensity: kind === 'half' ? 0.25 : 0.55 } : { roughness: 0.14 });
  const wide = kind === 'awakened' ? 0.46 : kind === 'kings' ? 0.38 : 0.3;
  add(w, new T.CylinderGeometry(wide * 0.86, wide, len, 4), blade, [0, 0, 0.6 + len / 2], [Math.PI / 2, 0, 0], [1, 1, 0.26]);
  if (kind === 'broken' || kind === 'half') for (const [x, h, t] of [[-0.14, 0.34, 0.3], [0.03, 0.55, -0.12], [0.17, 0.24, -0.4]]) add(w, new T.ConeGeometry(wide * 0.42, h, 4), blade, [x, 0, 0.58 + len + h / 2 - 0.04], [Math.PI / 2, 0, t], [1, 1, 0.3]);
  else add(w, new T.ConeGeometry(wide * 0.86, 0.9, 4), blade, [0, 0, 0.6 + len + 0.45], [Math.PI / 2, 0, 0], [1, 1, 0.26]);
  if (wake) { // rune inlay
    add(w, rbox(0.1, 0.24, len * 0.92, 0.02), mat('glow', '#37e8ff', { emissiveIntensity: kind === 'half' ? 3 : 6 }), [0, 0, 0.6 + len * 0.46]);
    if (kind === 'awakened') for (let i = 0; i < 5; i++) for (const s of [-1, 1]) add(w, new T.ConeGeometry(0.13, 0.5, 4), blade, [s * 0.46, 0, 1.2 + i * 0.8], [Math.PI / 2, 0, s * -0.7], [1, 1, 0.4]);
  }
  if (kind === 'kings') add(w, rbox(0.13, 0.26, len * 0.86, 0.02), gold, [0, 0, 0.6 + len * 0.45]);
  w.userData.tip = 0.6 + len;
  return w;
}

function strip(parent, m, w, h, pos, seg = 10) { // cloth that hangs from its top edge and moves in the wind
  const g = new T.PlaneGeometry(w, h, 12, seg); g.translate(0, -h / 2, 0);
  const x = new T.Mesh(g, m); x.position.set(...pos); x.castShadow = x.receiveShadow = true; parent.add(x);
  x.userData.rest = g.attributes.position.array.slice(); x.userData.h = h;
  return x;
}
function flutter(x, t, wind, flare) {
  const p = x.geometry.attributes.position, r = x.userData.rest;
  for (let i = 0; i < p.count; i++) {
    const a = r[3 * i], b = r[3 * i + 1], k = -b / x.userData.h;
    const fold = Math.sin(a * 6.5 + Math.sin(k * 3 + t * 2) * 0.7) * 0.13 * (0.25 + k);
    const lift = k * k * (0.35 + wind * (0.9 + 0.35 * Math.sin(t * 5 - k * 5 + a)));
    p.setXYZ(i, a * (1 + flare * k) + Math.sin(t * 3 - k * 4) * 0.05 * k, b * (1 - 0.16 * wind * k), -(fold + lift));
  }
  p.needsUpdate = true; x.geometry.computeVertexNormals();
}

export function buildHero(d) {
  const r = rng(hash(d.id ?? 'x')), root = new T.Group(), hips = joint(root, 0, 2, 0), body = joint(hips, 0, 0, 0);
  const skin = mat('skin', d.skin ?? '#f0bd92', { roughness: 0.62 }), top = d.beast ? mat('rock', d.top) : d.armor ? mat('metal', d.armor, { roughness: 0.56 }) : mat(d.weave ?? 'cloth', d.top ?? '#4a7bd0');
  const trim = d.trimMetal ? mat('metal', d.trim) : mat('cloth', d.trim ?? '#e8dcc0'), pants = d.beast ? mat('rock', d.pants) : d.armor ? mat('metal', d.armor2 ?? d.armor, { roughness: 0.56 }) : mat(d.jeans ? 'denim' : 'cloth', d.pants ?? '#4a3a30'), boots = d.armor ? pants : mat('leather', d.boots ?? '#4a2c1c');
  const leather = mat('leather', d.belt ?? '#5a3520'), brass = mat('metal', d.ghost ? '#a9c2d6' : '#e8b23c');
  add(body, rbox(2, 2, 1.04, 0.16), top, [0, 1, 0]);
  if (d.armor) { add(body, rbox(1.72, 1.1, 0.4, 0.2), top, [0, 1.34, 0.42]); add(body, rbox(1.5, 0.3, 0.3, 0.1), trim, [0, 0.66, 0.46]); }
  else { add(body, rbox(1.02, 0.5, 0.2, 0.08), trim, [0, 1.8, 0.47]); }
  const skirt = d.armor ? pants : top;
  if (!d.modern) for (const [x, z, w, dp] of [[-0.52, 0.5, 0.96, 0.14], [0.52, 0.5, 0.96, 0.14], [0, -0.5, 2, 0.14]]) add(body, rbox(w, 0.72, dp, 0.06), skirt, [x, -0.28, z + Math.sign(z) * 0.06], [-Math.sign(z) * 0.16, 0, 0]);
  add(body, rbox(2.12, d.modern ? 0.2 : 0.34, 1.16, 0.1), leather, [0, 0.16, 0]);
  if (!d.modern) add(body, rbox(0.52, 0.44, 0.12, 0.08), brass, [0, 0.16, 0.6]); if (!d.modern) add(body, rbox(0.26, 0.2, 0.14, 0.03), leather, [0, 0.16, 0.62]);
  if (d.pack) { add(body, rbox(1.7, 1.9, 0.9, 0.3), mat('cloth', d.pack), [0, 1.1, -0.95]); for (const s of [-1, 1]) add(body, rbox(0.26, 1.9, 0.1, 0.04), mat('cloth', d.pack), [s * 0.66, 1.1, 0.54]); }
  if (d.strap) { add(body, rbox(0.3, 2.5, 0.08, 0.03), leather, [0, 1.06, 0.54], [0, 0, 0.72]); add(body, rbox(0.42, 0.3, 0.12, 0.05), brass, [0.28, 1.32, 0.57], [0, 0, 0.72]); add(body, rbox(0.62, 0.62, 0.36, 0.12), leather, [-1.02, 0, 0.32]); }
  if (d.emblem) { const m = new T.MeshStandardMaterial({ map: emblem(d.emblem, d.emblemColor ?? '#ffd34d'), transparent: true, roughness: 0.4, polygonOffset: true, polygonOffsetFactor: -2 }); const e = add(body, new T.PlaneGeometry(1, 1), m, [0, 1.16, d.armor ? 0.635 : 0.535]); e.castShadow = false; }

  const head = joint(body, 0, 2, 0);
  add(head, new T.CylinderGeometry(0.34, 0.38, 0.3, 12), skin, [0, 0.05, 0]);
  add(head, rbox(1.52, 1.42, 1.4, 0.46), d.beast ? top : d.ghost ? mat('skin', '#05070c') : skin, [0, 0.84, 0]);
  if (d.beast) { // stone horns, burning eyes and a jaw full of teeth
    const fire = mat('glow', d.glowColor ?? '#ff7a1a', { emissiveIntensity: 6 }), horn = mat('rock', '#e8dcc4');
    for (const s of [-1, 1]) { add(head, rbox(0.42, 0.2, 0.12, 0.05), fire, [s * 0.36, 0.98, 0.7], [0, 0, s * 0.35]); lock(head, horn, [s * 0.6, 1.4, 0], [s * 0.9, 0.7, 0.35], 1.5, 0.3, 0.7); add(head, rbox(0.7, 0.3, 0.4, 0.1), top, [s * 0.36, 1.2, 0.62], [0, 0, s * 0.35]); for (let i = 0; i < 3; i++) lock(body, top, [s * (0.5 + i * 0.35), 2 - i * 0.12, -0.2], [s * 0.5, 1, -0.4], 1 - i * 0.18, 0.36, 0.1); }
    add(head, rbox(1.5, 0.55, 1.2, 0.16), top, [0, 0.2, 0.32]); add(head, rbox(1.1, 0.14, 0.1, 0.03), fire, [0, 0.52, 0.72]);
    for (let i = 0; i < 7; i++) lock(head, horn, [-0.54 + i * 0.18, 0.44, 0.86], [0, 1, 0], 0.32 + (i % 3) * 0.08, 0.09, 0);
    for (const [x, y, w, a] of [[0, 1.3, 0.9, 0.5], [-0.3, 0.9, 0.7, -0.7], [0.4, 0.7, 0.6, 0.9]]) add(body, rbox(w, 0.1, 0.1, 0.03), fire, [x, y, 0.53], [0, 0, a]);
  }
  let face = null;
  if (!d.ghost && !d.visor && !d.beast) {
    const f = faceTexture(), g = new T.PlaneGeometry(1.44, 1.44, 14, 14), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) { const k = Math.max(Math.abs(p.getX(i)) - 0.3, 0) / 0.46; p.setZ(i, 0.712 - 0.46 * (1 - Math.sqrt(Math.max(1 - k * k, 0))) ); } // wraps the rounded head front
    g.computeVertexNormals();
    const m = new T.Mesh(g, new T.MeshStandardMaterial({ map: f.tex, transparent: true, roughness: 0.6, emissive: '#ffffff', emissiveMap: f.tex, emissiveIntensity: 0.16, depthWrite: false }));
    m.position.y = 0.84; m.receiveShadow = true; head.add(m); face = f;
  }
  if (!d.helmet && !d.beast) { hair(head, d, r); for (const s of [-1, 1]) add(head, rbox(0.2, 0.36, 0.3, 0.09), skin, [s * 0.8, 0.78, 0.02]); }
  if (d.helmet) {
    const h = mat('metal', d.armor ?? '#c4cad6', { roughness: 0.3 });
    add(head, rbox(1.74, 0.78, 1.66, 0.38), h, [0, 1.36, -0.02]); add(head, rbox(1.72, 1.3, 0.5, 0.2), h, [0, 0.84, -0.6]);
    for (const s of [-1, 1]) add(head, rbox(0.24, 1.2, 1.32, 0.1), h, [s * 0.8, 0.76, 0]);
    add(head, rbox(0.16, 0.86, 0.2, 0.06), trim, [0, 1.1, 0.76]); add(head, rbox(1.76, 0.16, 1.7, 0.08), trim, [0, 1.12, 0]);
    if (d.visor || d.ghost) { add(head, rbox(1.44, 0.5, 0.24, 0.1), h, [0, 0.34, 0.68]); add(head, rbox(1.36, 0.42, 0.1, 0.03), mat('skin', '#07080d'), [0, 0.84, 0.7]); }
    if (d.ghost || d.visorGlow) for (const s of [-1, 1]) add(head, rbox(0.34, 0.13, 0.08, 0.04), mat('glow', d.visorGlow ?? '#35f0ff', { emissiveIntensity: 7 }), [s * 0.34, 0.86, 0.76], [0, 0, s * 0.24]);
    if (d.plume) { const pm = mat('hair', d.plume, { roughness: 0.7 }); for (let i = 0; i < 7; i++) lock(head, pm, [0, 1.62 - i * 0.05, 0.4 - i * 0.2], [0, 1, -0.35 - i * 0.14], 0.95 - i * 0.03, 0.2, -0.45); }
  }
  if (d.crown) { add(head, new T.CylinderGeometry(0.8, 0.74, 0.32, 16, 1, true), Object.assign(brass.clone(), { side: T.DoubleSide }), [0, 1.62, -0.02]); for (let i = 0; i < 8; i++) { const a = (i / 8) * 6.283; add(head, new T.ConeGeometry(0.17, 0.46, 4), brass, [Math.cos(a) * 0.78, 1.96, Math.sin(a) * 0.78 - 0.02]); add(head, new T.IcosahedronGeometry(0.075, 1), mat('glow', i % 2 ? '#ff3b4d' : '#39c6ff', { emissiveIntensity: 1.2 }), [Math.cos(a) * 0.8, 1.62, Math.sin(a) * 0.8 - 0.02]); } }
  if (d.beard) { const m = mat('hair', d.beard, { roughness: 0.6 }); for (let i = 0; i < 9; i++) { const k = i / 8 - 0.5; lock(head, m, [k * 1.3, 0.34 + Math.abs(k) * 0.5, 0.56 - Math.abs(k) * 0.34], [k * 0.3, -1, 0.22], 0.85 - Math.abs(k) * 0.5, 0.21, 0); } }

  const arms = {}, legs = {}, fore = {}, shin = {}, feet = {}, part = {};
  for (const [k, s] of [['r', -1], ['l', 1]]) { // the character faces +z, so its right hand is at -x
    const a = (arms[k] = joint(body, s * 1.46, 1.72, 0)), glove = d.gloves || d.armor ? (d.armor ? pants : mat('leather', d.gloves)) : skin;
    part['arm_' + k] = add(a, rbox(0.9, 1.14, 0.94, 0.2), top, [0, -0.28, 0]);
    if (d.pads) { add(a, new T.SphereGeometry(0.72, 14, 8, 0, 6.283, 0, 1.7), mat('metal', d.pads), [s * 0.1, 0.02, 0], [0, 0, s * -0.3], [1, 0.86, 1.02]); add(a, new T.TorusGeometry(0.66, 0.08, 6, 18), brass, [s * 0.12, 0, 0], [Math.PI / 2, s * -0.3, 0]); }
    const e = (fore[k] = joint(a, 0, -0.68, 0));
    add(e, rbox(0.86, 0.72, 0.9, 0.22), top, [0, -0.06, 0]);
    part['hand_' + k] = add(e, rbox(0.82, 0.72, 0.84, 0.2), glove, [0, -0.6, 0]);
    if (!d.beast) add(e, rbox(0.3, 0.4, 0.3, 0.12), glove, [s * -0.3, -0.62, 0.4], [-0.35, 0, 0]); // thumb
    add(e, d.beast ? rbox(1.4, 1.1, 1.4, 0.3) : rbox(0.98, 0.26, 1.02, 0.08), d.beast ? top : d.armor ? trim : d.modern ? top : leather, [0, d.beast ? -0.72 : -0.26, 0]);
    e.userData.hand = joint(e, 0, -0.66, 0); a.userData.hand = e.userData.hand;
    const l = (legs[k] = joint(hips, s * 0.5, 0, 0));
    part['leg_' + k] = add(l, rbox(0.95, 1.16, 0.98, 0.18), pants, [0, -0.54, 0]);
    const n = (shin[k] = joint(l, 0, -1, 0)); add(n, rbox(0.92, 0.72, 0.95, 0.2), pants, [0, -0.08, 0]);
    const f = (feet[k] = joint(n, 0, -0.42, 0));
    part['boot_' + k] = add(f, rbox(1.02, 0.86, 1.12, 0.16), boots, [0, -0.13, 0.06]); add(f, rbox(1.08, 0.2, 1.16, 0.07), d.armor ? trim : leather, [0, 0.3, 0.03]);
    if (d.modern && !d.beast) { add(f, rbox(1.08, 0.16, 1.24, 0.06), mat('skin', d.sole ?? '#f4f4f0'), [0, -0.48, 0.08]); for (let q = 0; q < 2; q++) add(f, rbox(0.5, 0.07, 0.08, 0.03), mat('skin', d.sole ?? '#f4f4f0'), [0, 0.02 + q * 0.16, 0.62]); } // sole and laces
  }
  if (d.modern && !d.beast && !d.emblem && !d.apron) { for (const q of [0.55, 0.95, 1.35]) add(body, new T.CylinderGeometry(0.07, 0.07, 0.05, 10), trim, [0, q, 0.53], [Math.PI / 2, 0, 0]); add(body, rbox(0.52, 0.5, 0.06, 0.05), top, [0.52, 1.28, 0.53]); } // buttons and a pocket
  if (d.apron) { const w = mat('cloth', d.apron); add(body, rbox(1.5, 1.9, 0.1, 0.05), w, [0, 0.72, 0.56]); add(body, rbox(1.72, 0.9, 0.1, 0.05), w, [0, -0.3, 0.6], [-0.1, 0, 0]); add(body, rbox(0.8, 0.44, 0.08, 0.05), trim, [0, 0.42, 0.63]); }
  if (d.hat) { const w = mat('cloth', d.hat); if (d.hat2) { add(head, rbox(1.76, 0.5, 1.7, 0.2), w, [0, 1.72, -0.04]); add(head, rbox(0.36, 0.12, 0.06, 0.02), mat('skin', d.hat2), [0, 1.74, 0.84]); add(head, rbox(0.12, 0.36, 0.06, 0.02), mat('skin', d.hat2), [0, 1.74, 0.84]); } else { add(head, new T.CylinderGeometry(0.86, 0.8, 0.5, 18), w, [0, 1.74, -0.04]); for (let q = 0; q < 6; q++) add(head, new T.SphereGeometry(0.46, 12, 8), w, [Math.cos(q * 1.047) * 0.52, 2.2, Math.sin(q * 1.047) * 0.52 - 0.04]); add(head, new T.SphereGeometry(0.6, 12, 8), w, [0, 2.36, -0.04]); } }
  if (d.glasses) for (const q of [-1, 1]) add(head, new T.TorusGeometry(0.3, 0.045, 8, 22), mat('metal', '#2a2c38', { roughness: 0.4 }), [q * 0.36, 0.86, 0.76]);
  const cloth = [];
  if (d.cape) { const c = mat('cloth', d.cape, { side: T.DoubleSide }); cloth.push([strip(body, c, 2.1, d.capeLen ?? 3.3, [0, 1.94, -0.58], 14), 0.32]); add(body, rbox(2.3, 0.3, 1.24, 0.14), c, [0, 1.9, -0.04]); for (const s of [-1, 1]) add(body, new T.CylinderGeometry(0.17, 0.17, 0.1, 12), brass, [s * 0.8, 1.86, 0.58], [Math.PI / 2, 0, 0]); }
  if (d.scarf) { const c = mat('cloth', d.scarf, { side: T.DoubleSide }); add(body, new T.TorusGeometry(0.6, 0.25, 8, 18), c, [0, 2.04, 0.04], [Math.PI / 2 + 0.12, 0, 0], [1.12, 1, 0.9]); cloth.push([strip(body, c, 0.56, 2.1, [0.42, 2.02, -0.6]), 0.1], [strip(body, c, 0.5, 1.6, [0.0, 2.0, -0.62]), 0.1]); }
  root.scale.setScalar(d.size ?? 1);
  return { d, root, hips, body, head, arms, legs, fore, shin, feet, part: { torso: body.children.find((c) => c.isMesh), head: head.children.filter((c) => c.isMesh)[1], ...part }, cloth, face, held: null, heldKind: '', items: [] };
}

export function hold(h, kind) {
  if (h.heldKind === (kind ?? '')) return;
  if (h.held) h.held.removeFromParent();
  h.heldKind = kind ?? ''; h.held = kind ? weapon(kind) : null;
  if (h.held) h.arms.r.userData.hand.add(h.held);
}

// things in the hands; two hands for bags. Each stands upright by itself.
export function carry(h, make) {
  for (const m of h.items) m.removeFromParent();
  h.items = []; if (!make) return;
  for (const k of make.both ? ['r', 'l'] : [make.left ? 'l' : 'r']) { const m = make.build(k === 'r' ? -1 : 1); h.fore[k].userData.hand.add(m); h.items.push(m); }
}

// Poses: joint angles in radians. An elbow (re, le) bends forward with a negative angle, a knee (kr, kl) bends back with a positive one. x: a negative arm swings forward and up. Arms spread with z (right arm: -, left arm: +).
const S = Math.sin, ease = (x) => { x = Math.min(Math.max(x, 0), 1); return x * x * (3 - 2 * x); };
const POSE = {
  idle: (t) => ({ ra: [0.06 + S(t * 1.8) * 0.04, 0, -0.1], la: [0.02 + S(t * 1.8 + 1) * 0.03, 0, 0.1], re: [-0.26], le: [-0.22], kr: [0.06], kl: [0.06], body: [0.02 * S(t * 1.8), S(t * 0.6) * 0.05, S(t * 0.8) * 0.018], head: [S(t * 1.1) * 0.03, S(t * 0.7) * 0.1, 0] }),
  walk: (t) => { const p = t * 6.2, s = S(p), c = Math.cos(p); return { ra: [s * 0.62, 0, -0.1], la: [-s * 0.62, 0, 0.1], re: [-0.42 + s * 0.24], le: [-0.42 - s * 0.24], rl: [-s * 0.56 - 0.05, 0, 0], ll: [s * 0.56 - 0.05, 0, 0], kr: [0.1 + Math.max(c, 0) * 0.92], kl: [0.1 + Math.max(-c, 0) * 0.92], body: [0.05, s * 0.13, c * 0.035], head: [S(p * 2) * 0.02, -s * 0.08, -c * 0.03], go: 7 }; },
  run: (t) => { const p = t * 10.5, s = S(p), c = Math.cos(p); return { ra: [s * 0.95 + 0.1, 0, -0.14], la: [-s * 0.95 + 0.1, 0, 0.14], re: [-1.55 + s * 0.3], le: [-1.55 - s * 0.3], rl: [-s * 0.95 - 0.2, 0, 0], ll: [s * 0.95 - 0.2, 0, 0], kr: [0.25 + Math.max(c, 0) * 1.5], kl: [0.25 + Math.max(-c, 0) * 1.5], y: Math.abs(S(p + 0.5)) * 0.26, body: [0.3, s * 0.17, c * 0.05], head: [-0.24, -s * 0.12, 0], go: 15 }; },
  talk: (t) => ({ ra: [-0.42 + S(t * 3.1) * 0.2, 0, -0.26 + S(t * 2.3) * 0.12], la: [-0.2 + S(t * 2.7 + 2) * 0.18, 0, 0.24], re: [-1.15 + S(t * 4.3) * 0.38], le: [-0.85 + S(t * 3.7 + 1) * 0.36], kr: [0.08], kl: [0.05], body: [0.03, S(t * 1.7) * 0.1, S(t * 1.2) * 0.025], head: [S(t * 4.2) * 0.06, S(t * 2.1) * 0.12, S(t * 1.6) * 0.06] }),
  point: (t) => ({ ra: [-1.52 + S(t * 14) * 0.03, 0.16, 0], la: [0.25, 0, 0.3], body: [0.1, 0.2, 0], head: [0.03 + S(t * 9) * 0.04, -0.12, 0], ll: [0.18, 0, 0], rl: [-0.18, 0, 0] }),
  laugh: (t) => { const s = S(t * 17), k = ease(t / 0.3); return { ra: [-0.72, 0.1, 0.28], la: [-0.62, -0.1, -0.24], re: [-1.0], le: [-1.05], kr: [0.18], kl: [0.12], body: [-0.16 * k + s * 0.05 + S(t * 2.2) * 0.12, 0, S(t * 3) * 0.06], head: [-0.24 + s * 0.07, 0, S(t * 3.4) * 0.1], y: Math.abs(s) * 0.05 }; },
  cheer: (t) => { const c = (t * 1.7) % 1, up = Math.max(S(c * Math.PI * 1.35), 0), dip = Math.max(-S(c * Math.PI * 1.35), 0) * 0.6; return { ra: [-2.75, 0, -0.32 + S(t * 11) * 0.12], la: [-2.75, 0, 0.32 - S(t * 11 + 1) * 0.12], re: [-0.35 + up * 0.25], le: [-0.4 + up * 0.3], y: up * 0.72, rl: [-0.1 - dip * 0.7, 0, -0.06], ll: [-dip * 0.7, 0, 0.06], kr: [0.2 + up * 0.5 + dip * 1.2], kl: [0.12 + up * 0.3 + dip * 1.2], body: [0.04 - up * 0.1, 0, 0], head: [-0.2, 0, S(t * 5) * 0.05] }; },
  reach: (t) => ({ ra: [-1.02 + S(t * 26) * 0.05, 0.3, 0], la: [-1.02 + S(t * 26 + 1) * 0.05, -0.3, 0], body: [0.72, 0, S(t * 26) * 0.02], rl: [-0.5, 0, -0.14], ll: [0.35, 0, 0.14], head: [-0.4, 0, 0] }),
  pull: (t) => { const k = ease((t - 0.35) / 0.35), sh = S(t * 40) * 0.03 * (1 - k); return { ra: [-0.95 - 1.95 * k + sh, 0.2 * (1 - k), -0.05], la: [-0.95 - 0.1 * k + sh, -0.3 * (1 - k), 0.1 + 0.5 * k], body: [0.62 - 0.74 * k, 0, 0], head: [-0.2 - 0.12 * k, 0, 0], rl: [-0.4 * (1 - k) - 0.1, 0, -0.1], ll: [0.3 * (1 - k) + 0.1, 0, 0.1], y: 0.5 * S(k * Math.PI) }; },
  raise: (t) => ({ ra: [-2.92 + S(t * 2) * 0.03, 0, -0.1], la: [0.15, 0, 0.42], body: [-0.1, 0.1, 0], head: [-0.2, 0, 0], rl: [0, 0, -0.14], ll: [0, 0, 0.14] }),
  look: (t) => ({ ra: [-0.62 + S(t * 2) * 0.03, 0.3, 0.02], la: [-0.55, -0.24, -0.02], re: [-1.15], le: [-1.1], kr: [0.08], kl: [0.08], body: [0.08, 0, 0], head: [0.36, S(t * 1.6) * 0.06, 0] }),
  shock: (t) => { const k = ease(t / 0.16), s = ease((t - 0.25) / 0.6); return { ra: [-1.15 * k + 0.3 * s, 0, -0.62 * k + 0.2 * s], la: [-1.15 * k + 0.3 * s, 0, 0.62 * k - 0.2 * s], re: [-1.5 * k + S(t * 31) * 0.03], le: [-1.5 * k + S(t * 29) * 0.03], body: [-0.24 * k + 0.1 * s, 0, S(t * 34) * 0.012], head: [-0.14, 0, 0], y: 0.34 * S(Math.min(t / 0.3, 1) * Math.PI), rl: [-0.2, 0, -0.14], ll: [0.2, 0, 0.14], kr: [0.28], kl: [0.2] }; },
  slump: (t) => ({ ra: [-0.2 + S(t * 1.1) * 0.03, 0, 0.0], la: [-0.18 + S(t * 1.1 + 1) * 0.03, 0, 0.0], re: [-0.12], le: [-0.1], rl: [-0.1, 0, 0], ll: [-0.02, 0, 0], kr: [0.24], kl: [0.12], body: [0.22 + S(t * 1.6) * 0.03, 0, S(t * 0.7) * 0.03], head: [0.14, S(t * 0.9) * 0.06, 0.08] }),
  kneel: (t) => ({ ra: [-0.3, 0, -0.14], la: [-0.62, 0, 0.12], re: [-0.5], le: [-0.75], body: [0.26 + S(t * 2) * 0.03, 0, 0], head: [-0.04, 0, 0], rl: [0.3, 0, 0], ll: [-1.3, 0, 0.05], kr: [1.9], kl: [1.3], fr: [0.75] }),
  fall: (t) => { const k = ease(t / 0.4); return { ra: [-2.3, 0, -0.9], la: [-2.1, 0, 0.9], rl: [-0.6, 0, -0.2], ll: [-0.2, 0, 0.2], root: [-1.45 * k, 0, 0], y: 0.9 * S(k * Math.PI) - 1.35 * k, slide: -3.2 * k, head: [0.2, 0, 0] }; },
  stance: (t) => ({ ra: [-0.5 + S(t * 2.4) * 0.05, 0.1, -0.16], la: [-0.78 + S(t * 2.4 + 1) * 0.05, -0.1, 0.18], re: [-1.55 + S(t * 2.4) * 0.05], le: [-1.35], body: [0.18, 0.36, 0], head: [-0.12, -0.34, 0], rl: [0.3, 0, -0.14], ll: [-0.62, 0, 0.14], kr: [0.42 + S(t * 2.4) * 0.04], kl: [0.66 + S(t * 2.4) * 0.04] }),
  slash: (t) => { const c = (t % 0.95) / 0.95, k = ease((c - 0.18) / 0.22), b = ease((c - 0.72) / 0.28); return { ra: [-2.75 + 2.3 * k * (1 - b), 0, -0.6 + 0.7 * k * (1 - b)], la: [-0.3 + 0.7 * k * (1 - b), 0, 0.5], body: [0.05 + 0.3 * k * (1 - b), -0.6 + 1.15 * k * (1 - b), 0], head: [-0.05, 0.2, 0], rl: [0.4, 0, -0.1], ll: [-0.62 * k * (1 - b), 0, 0.1] }; },
  power: (t) => ({ ra: [-0.3, 0, -0.62 + S(t * 27) * 0.02], la: [-0.3, 0, 0.62 + S(t * 27) * 0.02], re: [-0.85], le: [-0.85], body: [-0.18, 0, 0], head: [-0.34, 0, 0], y: 0.5 * ease(t / 0.8) + (0.08 + S(t * 3) * 0.08) * ease(t / 0.8), rl: [-0.1, 0, -0.2], ll: [-0.3, 0, 0.2], kr: [0.4], kl: [0.7] }),
  punch: (t) => { const c = (t % 0.95) / 0.95, w = ease(c / 0.2), k = ease((c - 0.22) / 0.12), b = ease((c - 0.6) / 0.4), p = k * (1 - b), q = w * (1 - k); return { ra: [-0.35 + 0.75 * q - 1.25 * p, 0.1, -0.3 + 0.24 * p], la: [-0.7 + 0.5 * p, -0.2, 0.22], re: [-1.75 + 1.7 * p], le: [-1.5], body: [0.08 + 0.26 * p - 0.08 * q, -0.35 - 0.4 * q + 1.05 * p, 0], head: [0, 0.3 + 0.35 * q - 0.8 * p, 0], rl: [0.46 + 0.1 * p, 0, -0.1], ll: [-0.6 - 0.16 * p, 0, 0.12], kr: [0.36 - 0.2 * p], kl: [0.62 + 0.2 * p] }; },
  hit: (t) => { const k = ease(t / 0.1), e = Math.exp(-t * 2.4); return { ra: [-0.9 * k * e - 0.2, 0, -0.8 * e * k - 0.15], la: [-0.8 * k * e - 0.2, 0, 0.8 * e * k + 0.15], re: [-0.5 - 0.5 * e], le: [-0.7], body: [-0.42 * e * k + 0.14 * (1 - e), 0.3 * e, 0], head: [-0.5 * e * k, 0.3 * e, 0], rl: [0.3, 0, -0.1], ll: [-0.42, 0, 0.1], kr: [0.4], kl: [0.44], slide: -2.2 * (1 - Math.exp(-t * 5)) }; },
  block: (t) => ({ ra: [-1.0, 0.3, 0.06], la: [-1.0, -0.3, -0.06], re: [-1.35 + S(t * 33) * 0.012], le: [-1.3 + S(t * 35) * 0.012], body: [0.22, 0, 0], head: [0.12, 0, 0], rl: [0.36, 0, -0.14], ll: [-0.66, 0, 0.14], kr: [0.42], kl: [0.7] }),
  lift: (t) => ({ ra: [-2.95 + S(t * 30) * 0.02, 0, -0.16], la: [-2.95 + S(t * 31) * 0.02, 0, 0.16], body: [0.05, 0, S(t * 27) * 0.01], head: [-0.1, 0, 0], rl: [0.2, 0, -0.2], ll: [-0.2, 0, 0.2] }),
  fly: (t) => ({ ra: [-3.0, 0, -0.1], la: [0.25, 0, 0.2], root: [1.15, 0, S(t * 2) * 0.08], head: [-0.85, 0, 0], rl: [0.12 + S(t * 7) * 0.06, 0, 0], ll: [-0.05 - S(t * 7) * 0.06, 0, 0], y: 0.4 }),
  hover: (t) => ({ ra: [0.1, 0, -0.28], la: [0.1, 0, 0.28], body: [-0.04, 0, 0], head: [0.16, 0, 0], rl: [0.2, 0, 0], ll: [-0.12, 0, 0], y: 0.3 + S(t * 2.2) * 0.2 }),
  drop: (t) => ({ ra: [-2.4 + S(t * 13) * 0.5, 0, -0.7], la: [-2.4 + S(t * 12 + 2) * 0.5, 0, 0.7], rl: [-0.6 + S(t * 11) * 0.4, 0, -0.2], ll: [-0.3 + S(t * 12 + 1) * 0.4, 0, 0.2], root: [-1.2, 0, S(t * 3) * 0.3], head: [0.2, 0, 0] }),
  shake: (t) => ({ ra: [-1.15 + S(t * 9) * 0.12, 0.1, 0], la: [0, 0, 0.1], body: [0.08, 0.1, 0], head: [0.03, 0, 0] }),
  arms: (t) => ({ ra: [-0.62, 0.36, 0.06], la: [-0.5, -0.4, -0.04], re: [-1.0], le: [-1.0], kr: [0.05], kl: [0.12], body: [-0.05, S(t * 0.7) * 0.05, 0], head: [-0.06, S(t * 1.2) * 0.08, 0.05] }),
  nod: (t) => ({ ...POSE.idle(t), head: [0.1 + 0.2 * S(t * 7) * Math.min(t * 3, 1), 0, 0] }),
  no: (t) => ({ ...POSE.idle(t), head: [0.05, 0.42 * S(t * 6.5) * Math.min(t * 3, 1), 0] }),
  wave: (t) => ({ ...POSE.idle(t), ra: [-2.45, 0, -0.42 + S(t * 9) * 0.2], re: [-0.42], body: [-0.03, 0, 0.05], head: [-0.05, 0, 0.1] }),
  clap: (t) => { const s = Math.abs(S(t * 8)); return { ...POSE.idle(t), ra: [-0.72, 0.1 + 0.2 * s, -0.02], la: [-0.72, -0.1 - 0.2 * s, 0.02], re: [-1.0], le: [-1.0], y: s * 0.05 }; },
  gasp: (t) => { const k = ease(t / 0.25); return { ra: [-0.75 * k, 0.26 * k, -0.02], la: [-0.75 * k, -0.26 * k, 0.02], re: [-1.55 * k], le: [-1.55 * k], kr: [0.1], kl: [0.16], body: [-0.12 * k + S(t * 3) * 0.03, 0, 0], head: [0.02, S(t * 1.3) * 0.05, 0] }; },
  cower: (t) => { const k = ease(t / 0.35), q = S(t * 27) * 0.02; return { ra: [-2.25 * k, 0, -0.2 + q], la: [-2.25 * k, 0, 0.2 + q], re: [-1.0 * k], le: [-1.0 * k], rl: [-0.95 * k, 0, -0.08], ll: [-0.75 * k, 0, 0.08], kr: [1.6 * k], kl: [1.4 * k], body: [0.44 * k, 0, q], head: [0.18 * k, 0, 0] }; },
  crouch: (t) => { const k = ease(t / 0.35); return { ra: [-0.55 * k, 0, -0.2], la: [-0.6 * k, 0, 0.2], re: [-0.7], le: [-0.7], rl: [-1.05 * k, 0, -0.14], ll: [-1.2 * k, 0, 0.14], kr: [1.75 * k], kl: [1.8 * k], body: [0.36 * k + S(t * 2) * 0.02, 0, 0], head: [-0.24 * k, S(t * 1.4) * 0.12, 0] }; },
  carry: (t) => ({ ...POSE.slump(t), ra: [-0.02, 0, -0.26], la: [-0.02, 0, 0.26], re: [-0.05], le: [-0.05], body: [0.16, 0, S(t * 1.3) * 0.03] }),
  trudge: (t) => ({ ...POSE.walk(t * 0.82), ra: [0.02, 0, -0.27], la: [0.02, 0, 0.27], re: [-0.05], le: [-0.05], body: [0.2, S(t * 5) * 0.05, Math.cos(t * 5) * 0.06], head: [0.14, 0, 0], go: 5.7 }),
  hold: (t) => ({ ...POSE.idle(t), ra: [-0.5 + S(t * 1.8) * 0.02, 0.1, -0.02], la: [-0.5 + S(t * 1.8) * 0.02, -0.1, 0.02], re: [-0.95], le: [-0.95], head: [0.22, S(t * 0.9) * 0.06, 0] }),
  phone: (t) => ({ ...POSE.idle(t), ra: [-0.46, 0.18, -0.02], re: [-1.35], head: [0.3, -0.08, 0] }),
  push: (t) => { const s = S(t * 5), q = S(t * 31) * 0.012; return { ra: [-1.3 + q, 0, -0.04], la: [-1.3 - q, 0, 0.04], re: [-0.3], le: [-0.3], body: [0.5, 0, 0], head: [-0.36, 0, 0], rl: [0.42 - s * 0.24, 0, -0.08], ll: [-0.3 + s * 0.24, 0, 0.08], kr: [0.3 + Math.max(s, 0) * 0.4], kl: [0.62 - Math.max(s, 0) * 0.3] }; },
  sit: (t) => ({ ra: [-0.5, 0, -0.06], la: [-0.5, 0, 0.06], re: [-0.55], le: [-0.55], rl: [-1.5, 0, -0.04], ll: [-1.5, 0, 0.04], kr: [1.5], kl: [1.5], body: [0.06 + S(t * 1.8) * 0.02, S(t * 0.6) * 0.05, 0], head: [0.04, S(t * 0.8) * 0.12, 0] }),
  land: (t) => { const k = ease(t / 0.18), u = ease((t - 1.1) / 0.9); return { ra: [-0.7 * k * (1 - u), 0, -0.2], la: [0.7 * k * (1 - u), 0, 0.6 * (1 - u) + 0.1], re: [-0.15], le: [-0.3], rl: [0.15 * (1 - u), 0, -0.12], ll: [-1.42 * k * (1 - u), 0, 0.12], kr: [1.42 * k * (1 - u) + 0.06], kl: [1.42 * k * (1 - u) + 0.06], body: [0.62 * k * (1 - u), 0, 0], head: [-0.1 + 0.3 * (1 - u) * k, 0, 0] }; },
  pump: (t) => { const c = Math.max(S(t * 7), 0); return { ...POSE.idle(t), ra: [-2.3 - 0.3 * c, 0, -0.16], re: [-1.35 + 1.1 * c], la: [-0.1, 0, 0.2], le: [-0.9], body: [-0.08, -0.12, 0], head: [-0.16, 0, 0], y: c * 0.1 }; },
  shrug: (t) => { const k = ease(t / 0.3); return { ...POSE.idle(t), ra: [-0.2 * k, 0, -0.5 * k], la: [-0.2 * k, 0, 0.5 * k], re: [-1.3 * k], le: [-1.3 * k], head: [0.04, 0, 0.16 * k] }; },
  facepalm: (t) => { const k = ease(t / 0.4); return { ...POSE.idle(t), ra: [-0.95 * k, 0.24 * k, 0], re: [-1.65 * k], body: [0.12, 0, 0], head: [0.24 * k, S(t * 3) * 0.08, 0] }; },
  sneak: (t) => { const p = t * 4.6, s = S(p), c = Math.cos(p); return { ra: [-0.5 + s * 0.12, 0, -0.14], la: [-0.5 - s * 0.12, 0, 0.14], re: [-1.35], le: [-1.35], rl: [-s * 0.42 - 0.42, 0, 0], ll: [s * 0.42 - 0.42, 0, 0], kr: [0.72 + Math.max(c, 0) * 0.6], kl: [0.72 + Math.max(-c, 0) * 0.6], body: [0.34, s * 0.08, 0], head: [-0.22, S(t * 1.9) * 0.4, 0], go: 3.6 }; },
  getup: (t) => { const k = ease(t / 1.5), a = POSE.kneel(t), b = POSE.stance(t), o = {}; for (const n in a) o[n] = a[n].map((v, i) => v + ((b[n]?.[i] ?? 0) - v) * k); o.fr = [0.75 - 1.31 * k]; o.body = [0.5 * (1 - k) + 0.18 * k, 0.36 * k, S(t * 24) * 0.012 * (1 - k)]; return o; },
  lie: (t) => ({ ra: [0.1, 0, -0.5], la: [0.1, 0, 0.5], re: [-0.2], le: [-0.2], rl: [0, 0, -0.08], ll: [-0.1, 0, 0.08], kl: [0.2], root: [-1.5, 0, 0], y: -1.42, head: [0.05 + S(t * 1.6) * 0.02, 0.2, 0] }),
  hug: (t) => ({ ...POSE.idle(t), ra: [-1.12, 0.3, -0.06], la: [-1.12, -0.3, 0.06], re: [-0.62], le: [-0.62], body: [0.14, 0, S(t * 1.6) * 0.05], head: [0.12, 0.1, 0.12] }),
  lookup: (t) => ({ ...POSE.idle(t), body: [-0.08, 0, 0], head: [-0.44, S(t * 0.9) * 0.08, 0] }),
  glance: (t) => { const k = ease((t - 0.3) / 0.35) - ease((t - 1.5) / 0.4); return { ...POSE.idle(t), body: [0.02, 0.3 * k, 0], head: [0, 0.62 * k, 0] }; },
  scream: (t) => ({ ra: [0.3, 0, -0.34], la: [0.3, 0, 0.34], re: [-0.75], le: [-0.75], kr: [0.24], kl: [0.3], rl: [-0.1, 0, -0.1], ll: [-0.16, 0, 0.1], body: [0.24 + S(t * 30) * 0.012, 0, 0], head: [-0.4, 0, S(t * 26) * 0.02] }),
  picket: (t) => { const c = Math.abs(S(t * 4.4)); return { ...POSE.idle(t), ra: [-1.7 - 0.24 * c, 0, -0.16], re: [-0.95 + 0.2 * c], la: [-0.3, 0, 0.24], le: [-1.4 + 0.3 * c], y: 0.04 * c, body: [0.04, 0, 0] }; },
  sweep: (t) => { const s = S(t * 3.4); return { ...POSE.idle(t), ra: [-0.72, 0.1, -0.1 + s * 0.14], la: [-0.62, -0.1, 0.1 + s * 0.14], re: [-0.72], le: [-0.75], body: [0.2, s * 0.2, 0], head: [0.26, -s * 0.1, 0] }; },
  reel: (t) => { const s = S(t * 3.3); return { ...POSE.walk(t * 0.6), ra: [-0.5 + s * 0.3, 0, -0.5], la: [-0.4 - s * 0.3, 0, 0.5], body: [0.2 + 0.1 * s, 0.1 * s, 0.16 * s], head: [0.16, 0, -0.14 * s], go: 4.2 }; },
  march: (t) => { const s = S(t * 7); return { ra: [-2.9, 0, -0.08], la: [-s * 0.4, 0, 0.1], rl: [-s * 0.6, 0, 0], ll: [s * 0.6, 0, 0], go: 2.5 }; },
};
// how far the blade folds from 'square to the arm' (0) to 'straight along it' (1.57)
const WRIST = { idle: 0.45, walk: 0.4, run: 0.3, raise: 1.5, pull: 1.45, cheer: 1.4, march: 1.45, reach: 1.3, slash: 0.8, fall: 1.2, slump: 0.9, kneel: 1.1, laugh: 1.2, shock: 1, power: 0.9, point: 1.35, stance: 0.35, look: 0.15, arms: 2.7, talk: 0.6 };
export const ACTIONS = Object.keys(POSE);

// arms and legs of the older poses bend a little too: nobody has straight sticks for limbs
const BEND = { point: [-0.04, -0.4], reach: [-0.2, -0.2], pull: [-0.25, -0.3], raise: [-0.08, -0.5], fall: [-0.5, -0.6], slash: [-0.25, -0.7], lift: [-0.12, -0.12], fly: [0, -0.5], hover: [-0.3, -0.3], drop: [-0.7, -0.6], shake: [-0.3, -0.25], march: [0, -0.4] };
const KNEE = { point: [0.12, 0.2], reach: [0.5, 0.3], pull: [0.3, 0.3], raise: [0.06, 0.1], fall: [0.5, 0.7], slash: [0.3, 0.5], lift: [0.14, 0.24], fly: [0.12, 0.3], hover: [0.4, 0.6], drop: [0.8, 0.6], shake: [0.05, 0.08], march: [0.2, 0.2] };
// Standing poses put the lowest edge of a boot (or a knee) exactly on the ground, so nobody floats or sinks; y is then a jump on top of that.
const FREE = new Set(['fly', 'hover', 'drop', 'fall', 'lie']), foot = new T.Vector3(), E1 = new T.Euler(), LEG = [['rl', 'kr', 'fr'], ['ll', 'kl', 'fl']];
function solve(act, t) {
  const p = (POSE[act] ?? POSE.idle)(t), [er, el] = BEND[act] ?? [-0.2, -0.2], [kr, kl] = KNEE[act] ?? [0.06, 0.06], q = { ra: [0, 0, 0], la: [0, 0, 0], rl: [0, 0, 0], ll: [0, 0, 0], re: [er], le: [el], kr: [kr], kl: [kl], body: [0, 0, 0], head: [0, 0, 0], root: [0, 0, 0], ...p, wrist: [WRIST[act] ?? 0.4], slide: [p.slide ?? 0], hip: [2 + (p.y ?? 0)] };
  const air = S(t * 2.1) * 0.02; q.body = [q.body[0] + air, ...q.body.slice(1)]; q.ra = [q.ra[0] - air, q.ra[1], q.ra[2] - air * 0.8]; q.la = [q.la[0] - air, q.la[1], q.la[2] + air * 0.8]; // everyone breathes
  for (const [l, n, f] of LEG) q[f] = p[f] ?? [FREE.has(act) ? 0.35 : Math.min(Math.max(-(q[l][0] + q[n][0]), -0.62), 0.62) * 0.9]; // soles stay level as far as an ankle allows
  if (!FREE.has(act)) {
    let low = 9; for (const [l, n, f] of LEG) { E1.set(...q[l]); for (const x of [-0.54, 0.54]) for (const z of [-0.54, 0.7]) for (const y of p[f] ? [-0.56, 0.4] : [-0.56]) { foot.set(x, y, z); turn(foot, q[f][0]); foot.y -= 0.42; turn(foot, q[n][0]); foot.y -= 1; low = Math.min(low, foot.applyEuler(E1).y); } foot.set(0, -1.12, 0); if (q[n][0] > 1) low = Math.min(low, foot.applyEuler(E1).y - 0.02); }
    q.hip[0] = -low + (p.y ?? 0);
  }
  return q;
}
const turn = (v, a) => { const y = v.y * Math.cos(a) - v.z * S(a); v.z = v.y * S(a) + v.z * Math.cos(a); v.y = y; };
export const GO = { walk: 7, run: 15, march: 2.5, trudge: 5.7, sneak: 3.6, reel: 4.2 }; // ground covered in a second at a normal stride
const LAG = 0.075, spring = (x) => { x = Math.min(Math.max(x, 0), 1) - 1; return 1 + 1.7 * x * x * x + 0.7 * x * x; }, up = new T.Quaternion();
export function poseHero(h, act, t, o = {}) {
  const T0 = (o.stride ?? t) + (o.phase ?? 0), p = solve(act, T0), late = solve(act, T0 - LAG);
  for (const [e, a] of [['re', 'ra'], ['le', 'la']]) p[e] = [Math.min(p[e][0] + (late[a][0] - p[a][0]) * 0.55, 0.05)]; // forearms and head follow a moment later
  p.head = p.head.map((v, i) => v + (late.head[i] - v) * 0.6 + (late.body[i] - p.body[i]) * 0.5);
  if (o.from && o.from.w < 1) { const q = solve(o.from.act, (o.from.stride ?? o.from.t) + (o.phase ?? 0)), w = spring(o.from.w); for (const k in p) if (Array.isArray(p[k])) p[k] = p[k].map((v, i) => (q[k][i] ?? 0) + (v - (q[k][i] ?? 0)) * w); } // a change of pose is a movement, never a jump
  if (o.gaze) { p.head[1] += o.gaze[0]; p.head[0] += o.gaze[1]; }
  const set = (j, v) => j.rotation.set(...(v ?? [0, 0, 0])), bend = (j, v) => (j.rotation.x = v[0]);
  set(h.arms.r, p.ra); set(h.arms.l, p.la); set(h.legs.r, p.rl); set(h.legs.l, p.ll); set(h.body, p.body); set(h.head, p.head);
  bend(h.fore.r, p.re); bend(h.fore.l, p.le); bend(h.shin.r, p.kr); bend(h.shin.l, p.kl); bend(h.feet.r, p.fr); bend(h.feet.l, p.fl);
  h.arms.r.userData.hand.rotation.x = p.wrist[0];
  h.hips.position.y = p.hip[0]; h.hips.rotation.set(...p.root); h.hips.position.z = p.slide[0];
  const go = (o.move ?? 1) * (p.go ?? 0) * t;
  h.root.position.set(o.x + Math.sin(o.ry) * go, o.y ?? 0, o.z + Math.cos(o.ry) * go); h.root.rotation.y = o.ry;
  for (const [x, flare] of h.cloth) flutter(x, t + (o.phase ?? 0), (o.wind ?? 0.35) + (p.go ? 0.7 : 0), flare);
  if (h.items.length) { h.root.updateMatrixWorld(true); for (const m of h.items) { m.parent.getWorldQuaternion(up).invert(); m.quaternion.copy(up.multiply(h.root.quaternion)); m.rotateZ(S(t * 3.1) * 0.05); } } // things in a hand hang or stand upright
  if (h.face) { drawFace(h.face.g, o.expr ?? 'neutral', { ...h.d, ...(o.mark ?? {}), phase: o.phase ?? 0, was: o.was, look: o.look }, t, o.talk); h.face.tex.needsUpdate = true; }
}
