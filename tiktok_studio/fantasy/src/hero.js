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
  const skin = mat('skin', d.skin ?? '#f0bd92', { roughness: 0.62 }), top = d.beast ? mat('rock', d.top) : d.armor ? mat('metal', d.armor, { roughness: 0.56 }) : mat('cloth', d.top ?? '#4a7bd0');
  const trim = d.trimMetal ? mat('metal', d.trim) : mat('cloth', d.trim ?? '#e8dcc0'), pants = d.beast ? mat('rock', d.pants) : d.armor ? mat('metal', d.armor2 ?? d.armor, { roughness: 0.56 }) : mat('cloth', d.pants ?? '#4a3a30'), boots = d.armor ? pants : mat('leather', d.boots ?? '#4a2c1c');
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

  const arms = {}, legs = {};
  for (const [k, s] of [['r', -1], ['l', 1]]) { // the character faces +z, so its right hand is at -x
    const a = (arms[k] = joint(body, s * 1.46, 1.72, 0));
    add(a, rbox(0.9, 1.3, 0.94, 0.16), top, [0, -0.36, 0]);
    add(a, rbox(0.82, 0.72, 0.84, 0.18), d.gloves || d.armor ? (d.armor ? pants : mat('leather', d.gloves)) : skin, [0, -1.28, 0]);
    add(a, d.beast ? rbox(1.4, 1.1, 1.4, 0.3) : rbox(0.98, 0.26, 1.02, 0.08), d.beast ? top : d.armor ? trim : d.modern ? top : leather, [0, d.beast ? -1.4 : -0.94, 0]);
    if (d.pads) { add(a, new T.SphereGeometry(0.72, 14, 8, 0, 6.283, 0, 1.7), mat('metal', d.pads), [s * 0.1, 0.02, 0], [0, 0, s * -0.3], [1, 0.86, 1.02]); add(a, new T.TorusGeometry(0.66, 0.08, 6, 18), brass, [s * 0.12, 0, 0], [Math.PI / 2, s * -0.3, 0]); }
    a.userData.hand = joint(a, 0, -1.34, 0);
    const l = (legs[k] = joint(hips, s * 0.5, 0, 0));
    add(l, rbox(0.95, 1.4, 0.98, 0.12), pants, [0, -0.68, 0]);
    add(l, rbox(1.02, 0.86, 1.12, 0.16), boots, [0, -1.55, 0.06]); add(l, rbox(1.08, 0.2, 1.16, 0.07), d.armor ? trim : leather, [0, -1.12, 0.03]);
  }
  const cloth = [];
  if (d.cape) { const c = mat('cloth', d.cape, { side: T.DoubleSide }); cloth.push([strip(body, c, 2.1, d.capeLen ?? 3.3, [0, 1.94, -0.58], 14), 0.32]); add(body, rbox(2.3, 0.3, 1.24, 0.14), c, [0, 1.9, -0.04]); for (const s of [-1, 1]) add(body, new T.CylinderGeometry(0.17, 0.17, 0.1, 12), brass, [s * 0.8, 1.86, 0.58], [Math.PI / 2, 0, 0]); }
  if (d.scarf) { const c = mat('cloth', d.scarf, { side: T.DoubleSide }); add(body, new T.TorusGeometry(0.6, 0.25, 8, 18), c, [0, 2.04, 0.04], [Math.PI / 2 + 0.12, 0, 0], [1.12, 1, 0.9]); cloth.push([strip(body, c, 0.56, 2.1, [0.42, 2.02, -0.6]), 0.1], [strip(body, c, 0.5, 1.6, [0.0, 2.0, -0.62]), 0.1]); }
  root.scale.setScalar(d.size ?? 1);
  return { d, root, hips, body, head, arms, legs, cloth, face, held: null, heldKind: '' };
}

export function hold(h, kind) {
  if (h.heldKind === (kind ?? '')) return;
  if (h.held) h.held.removeFromParent();
  h.heldKind = kind ?? ''; h.held = kind ? weapon(kind) : null;
  if (h.held) h.arms.r.userData.hand.add(h.held);
}

// Poses: joint angles in radians. x: a negative arm swings forward and up. Arms spread with z (right arm: -, left arm: +).
const S = Math.sin, ease = (x) => { x = Math.min(Math.max(x, 0), 1); return x * x * (3 - 2 * x); };
const POSE = {
  idle: (t) => ({ ra: [0.05 + S(t * 1.8) * 0.04, 0, -0.09], la: [-0.03, 0, 0.09], body: [0.02 * S(t * 1.8), 0, 0], head: [S(t * 1.1) * 0.03, S(t * 0.7) * 0.1, 0] }),
  walk: (t) => { const s = S(t * 9); return { ra: [s * 0.75, 0, -0.08], la: [-s * 0.75, 0, 0.08], rl: [-s * 0.7, 0, 0], ll: [s * 0.7, 0, 0], body: [0.06, s * 0.08, 0], go: 7 }; },
  run: (t) => { const s = S(t * 15); return { ra: [s * 1.25, 0, -0.12], la: [-s * 1.25, 0, 0.12], rl: [-s * 1.05, 0, 0], ll: [s * 1.05, 0, 0], y: Math.abs(s) * 0.16, body: [0.24, s * 0.12, 0], head: [-0.16, 0, 0], go: 15 }; },
  talk: (t) => ({ ra: [-0.75 + S(t * 5) * 0.24, 0, -0.32 + S(t * 3.4) * 0.14], la: [-0.4 + S(t * 4.1 + 2) * 0.24, 0, 0.26], body: [0.03, S(t * 2.4) * 0.07, 0], head: [S(t * 6) * 0.06, S(t * 2.9) * 0.12, S(t * 2.2) * 0.05] }),
  point: (t) => ({ ra: [-1.52 + S(t * 14) * 0.03, 0.16, 0], la: [0.25, 0, 0.3], body: [0.1, 0.2, 0], head: [0.03 + S(t * 9) * 0.04, -0.12, 0], ll: [0.18, 0, 0], rl: [-0.18, 0, 0] }),
  laugh: (t) => { const s = S(t * 22); return { ra: [-1.12, 0, 0.6], la: [-1.02, 0, -0.62], body: [-0.2 + s * 0.05, 0, S(t * 5) * 0.05], head: [-0.26 + s * 0.06, 0, S(t * 5) * 0.09], y: Math.abs(s) * 0.07 }; },
  cheer: (t) => { const s = Math.abs(S(t * 8)); return { ra: [-2.85, 0, -0.3 + S(t * 16) * 0.1], la: [-2.85, 0, 0.3 - S(t * 16) * 0.1], y: s * 0.75, rl: [s * 0.24, 0, 0], ll: [-s * 0.18, 0, 0], head: [-0.16, 0, 0] }; },
  reach: (t) => ({ ra: [-1.02 + S(t * 26) * 0.05, 0.3, 0], la: [-1.02 + S(t * 26 + 1) * 0.05, -0.3, 0], body: [0.72, 0, S(t * 26) * 0.02], rl: [-0.5, 0, -0.14], ll: [0.35, 0, 0.14], head: [-0.4, 0, 0] }),
  pull: (t) => { const k = ease((t - 0.35) / 0.35), sh = S(t * 40) * 0.03 * (1 - k); return { ra: [-0.95 - 1.95 * k + sh, 0.2 * (1 - k), -0.05], la: [-0.95 - 0.1 * k + sh, -0.3 * (1 - k), 0.1 + 0.5 * k], body: [0.62 - 0.74 * k, 0, 0], head: [-0.2 - 0.12 * k, 0, 0], rl: [-0.4 * (1 - k) - 0.1, 0, -0.1], ll: [0.3 * (1 - k) + 0.1, 0, 0.1], y: 0.5 * S(k * Math.PI) }; },
  raise: (t) => ({ ra: [-2.92 + S(t * 2) * 0.03, 0, -0.1], la: [0.15, 0, 0.42], body: [-0.1, 0.1, 0], head: [-0.2, 0, 0], rl: [0, 0, -0.14], ll: [0, 0, 0.14] }),
  look: (t) => ({ ra: [-1.22 + S(t * 3) * 0.03, 0.42, 0.1], la: [-1.05, -0.3, -0.12], body: [0.08, 0, 0], head: [0.36, S(t * 1.6) * 0.06, 0] }),
  shock: (t) => { const k = ease(t / 0.16); return { ra: [-2.2 * k, 0, -0.4], la: [-2.2 * k, 0, 0.4], body: [-0.22 * k, 0, S(t * 38) * 0.02], head: [-0.12, 0, 0], y: 0.4 * S(Math.min(t / 0.3, 1) * Math.PI), rl: [-0.18, 0, -0.14], ll: [0.18, 0, 0.14] }; },
  slump: (t) => ({ ra: [-0.12, 0, 0.02], la: [-0.12, 0, -0.02], body: [0.2 + S(t * 1.6) * 0.03, 0, 0], head: [0.12, S(t) * 0.05, 0.08] }),
  kneel: (t) => ({ ra: [-0.55, 0, -0.1], la: [-0.75, 0, 0.1], body: [0.34 + S(t * 3) * 0.03, 0, 0], head: [-0.05, 0, 0], rl: [0.95, 0, 0], ll: [-1.35, 0, 0] }),
  fall: (t) => { const k = ease(t / 0.4); return { ra: [-2.3, 0, -0.9], la: [-2.1, 0, 0.9], rl: [-0.6, 0, -0.2], ll: [-0.2, 0, 0.2], root: [-1.45 * k, 0, 0], y: 0.9 * S(k * Math.PI) - 1.35 * k, slide: -3.2 * k, head: [0.2, 0, 0] }; },
  stance: (t) => ({ ra: [-1.12 + S(t * 2.4) * 0.04, 0.3, 0.1], la: [-0.55, -0.2, 0.34], body: [0.16, 0.42, 0], head: [-0.1, -0.4, 0], rl: [0.42, 0, -0.12], ll: [-0.46, 0, 0.12] }),
  slash: (t) => { const c = (t % 0.95) / 0.95, k = ease((c - 0.18) / 0.22), b = ease((c - 0.72) / 0.28); return { ra: [-2.75 + 2.3 * k * (1 - b), 0, -0.6 + 0.7 * k * (1 - b)], la: [-0.3 + 0.7 * k * (1 - b), 0, 0.5], body: [0.05 + 0.3 * k * (1 - b), -0.6 + 1.15 * k * (1 - b), 0], head: [-0.05, 0.2, 0], rl: [0.4, 0, -0.1], ll: [-0.62 * k * (1 - b), 0, 0.1] }; },
  power: (t) => ({ ra: [-0.45, 0, -0.85 + S(t * 30) * 0.03], la: [-0.45, 0, 0.85 + S(t * 30) * 0.03], body: [-0.16, 0, 0], head: [-0.36, 0, 0], y: 0.5 * ease(t / 0.8) + (0.08 + S(t * 3) * 0.08) * ease(t / 0.8), rl: [0.1, 0, -0.16], ll: [-0.1, 0, 0.16] }),
  punch: (t) => { const c = (t % 0.8) / 0.8, k = ease((c - 0.15) / 0.16), b = ease((c - 0.62) / 0.38), p = k * (1 - b); return { ra: [0.75 - 2.3 * p, 0.1, -0.3 + 0.3 * p], la: [-1.2 + 0.9 * p, -0.4, 0.2], body: [0.06 + 0.22 * p, -0.75 + 1.4 * p, 0], head: [0, 0.55 - 1.1 * p, 0], rl: [0.5, 0, -0.1], ll: [-0.6, 0, 0.1] }; },
  hit: (t) => { const k = ease(t / 0.12), e = Math.exp(-t * 3); return { ra: [-0.5 * k, 0, -0.9 * k], la: [-0.5 * k, 0, 0.9 * k], body: [-0.4 * e * k, 0.3 * e, 0], head: [-0.5 * e * k, 0.3 * e, 0], rl: [0.4, 0, -0.1], ll: [-0.4, 0, 0.1], slide: -2.2 * (1 - Math.exp(-t * 6)) }; },
  block: (t) => ({ ra: [-1.75, 0.62, 0.2], la: [-1.75, -0.62, -0.2], body: [0.18 + S(t * 40) * 0.012, 0, 0], head: [0.12, 0, 0], rl: [0.5, 0, -0.12], ll: [-0.45, 0, 0.12] }),
  lift: (t) => ({ ra: [-2.95 + S(t * 30) * 0.02, 0, -0.16], la: [-2.95 + S(t * 31) * 0.02, 0, 0.16], body: [0.05, 0, S(t * 27) * 0.01], head: [-0.1, 0, 0], rl: [0.2, 0, -0.2], ll: [-0.2, 0, 0.2] }),
  fly: (t) => ({ ra: [-3.0, 0, -0.1], la: [0.25, 0, 0.2], root: [1.15, 0, S(t * 2) * 0.08], head: [-0.85, 0, 0], rl: [0.12 + S(t * 7) * 0.06, 0, 0], ll: [-0.05 - S(t * 7) * 0.06, 0, 0], y: 0.4 }),
  hover: (t) => ({ ra: [0.1, 0, -0.28], la: [0.1, 0, 0.28], body: [-0.04, 0, 0], head: [0.16, 0, 0], rl: [0.2, 0, 0], ll: [-0.12, 0, 0], y: 0.3 + S(t * 2.2) * 0.2 }),
  drop: (t) => ({ ra: [-2.4 + S(t * 13) * 0.5, 0, -0.7], la: [-2.4 + S(t * 12 + 2) * 0.5, 0, 0.7], rl: [-0.6 + S(t * 11) * 0.4, 0, -0.2], ll: [-0.3 + S(t * 12 + 1) * 0.4, 0, 0.2], root: [-1.2, 0, S(t * 3) * 0.3], head: [0.2, 0, 0] }),
  shake: (t) => ({ ra: [-1.15 + S(t * 9) * 0.12, 0.1, 0], la: [0, 0, 0.1], body: [0.08, 0.1, 0], head: [0.03, 0, 0] }),
  arms: (t) => ({ ra: [-1.25, 0.75, 0.32], la: [-1.05, -0.75, -0.32], body: [-0.04, 0, 0], head: [-0.06, S(t * 1.2) * 0.08, 0.04] }),
  march: (t) => { const s = S(t * 7); return { ra: [-2.9, 0, -0.08], la: [-s * 0.4, 0, 0.1], rl: [-s * 0.6, 0, 0], ll: [s * 0.6, 0, 0], go: 2.5 }; },
};
// how far the blade folds from 'square to the arm' (0) to 'straight along it' (1.57)
const WRIST = { idle: 0.45, walk: 0.4, run: 0.3, raise: 1.5, pull: 1.45, cheer: 1.4, march: 1.45, reach: 1.3, slash: 0.8, fall: 1.2, slump: 0.9, kneel: 1.1, laugh: 1.2, shock: 1, power: 0.9, point: 1.35, stance: 0.35, look: 0.15, arms: 2.7, talk: 0.6 };
export const ACTIONS = Object.keys(POSE);

// Standing poses put the lowest edge of a boot exactly on the ground, so nobody floats or sinks; y is then a jump on top of that.
const FREE = new Set(['fly', 'hover', 'drop', 'fall']), foot = new T.Vector3(), bend = new T.Euler();
function solve(act, t) {
  const p = (POSE[act] ?? POSE.idle)(t), q = { ra: [0, 0, 0], la: [0, 0, 0], rl: [0, 0, 0], ll: [0, 0, 0], body: [0, 0, 0], head: [0, 0, 0], root: [0, 0, 0], ...p, wrist: [WRIST[act] ?? 0.4], slide: [p.slide ?? 0], hip: [2 + (p.y ?? 0)] };
  const air = S(t * 2.1) * 0.02; q.body = [q.body[0] + air, ...q.body.slice(1)]; q.ra = [q.ra[0] - air, q.ra[1], q.ra[2] - air * 0.8]; q.la = [q.la[0] - air, q.la[1], q.la[2] + air * 0.8]; // everyone breathes
  if (!FREE.has(act)) { let low = 9; for (const v of [q.rl, q.ll]) for (const x of [-0.54, 0.54]) for (const z of [-0.5, 0.62]) low = Math.min(low, foot.set(x, -1.98, z).applyEuler(bend.set(...v)).y); q.hip[0] = -low + (p.y ?? 0); }
  return q;
}
export const GO = { walk: 7, run: 15, march: 2.5 }; // ground covered in a second at a normal stride
export function poseHero(h, act, t, o = {}) {
  const p = solve(act, (o.stride ?? t) + (o.phase ?? 0));
  if (o.from && o.from.w < 1) { const q = solve(o.from.act, (o.from.stride ?? o.from.t) + (o.phase ?? 0)), w = ease(o.from.w); for (const k in p) if (Array.isArray(p[k])) p[k] = p[k].map((v, i) => q[k][i] + (v - q[k][i]) * w); } // a change of pose is a movement, never a jump
  const set = (j, v) => j.rotation.set(...(v ?? [0, 0, 0]));
  set(h.arms.r, p.ra); set(h.arms.l, p.la); set(h.legs.r, p.rl); set(h.legs.l, p.ll); set(h.body, p.body); set(h.head, p.head);
  h.arms.r.userData.hand.rotation.x = p.wrist[0];
  h.hips.position.y = p.hip[0]; h.hips.rotation.set(...p.root); h.hips.position.z = p.slide[0];
  const go = (o.move ?? 1) * (p.go ?? 0) * t;
  h.root.position.set(o.x + Math.sin(o.ry) * go, o.y ?? 0, o.z + Math.cos(o.ry) * go); h.root.rotation.y = o.ry;
  for (const [x, flare] of h.cloth) flutter(x, t + (o.phase ?? 0), (o.wind ?? 0.35) + (p.go ? 0.7 : 0), flare);
  if (h.face) { drawFace(h.face.g, o.expr ?? 'neutral', { ...h.d, ...(o.mark ?? {}), phase: o.phase ?? 0 }, t, o.talk); h.face.tex.needsUpdate = true; }
}
