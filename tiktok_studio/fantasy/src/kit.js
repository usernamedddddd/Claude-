// Seeded randomness, procedural PBR textures, cached materials and a static-geometry batcher.
import * as T from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

export const rng = (seed) => () => {
  seed = (seed + 0x6d2b79f5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
export const hash = (s) => [...s].reduce((h, c) => Math.imul(h ^ c.charCodeAt(0), 16777619), 2166136261) >>> 0;

const N = 512;
const canvas = (n = N) => Object.assign(document.createElement('canvas'), { width: n, height: n }).getContext('2d', { willReadFrequently: true });
// calls draw at every wrapped copy so tiles have no seam
const wrap = (x, y, r, draw) => { for (const dx of [-N, 0, N]) for (const dy of [-N, 0, N]) if (x + dx > -r && x + dx < N + r && y + dy > -r && y + dy < N + r) draw(x + dx, y + dy); };

function speckle(g, r, n, size, alpha) {
  for (let i = 0; i < n; i++) {
    const v = r() < 0.5 ? 0 : 255;
    g.fillStyle = `rgba(${v},${v},${v},${r() * alpha})`;
    const s = 1 + r() * size;
    g.fillRect(r() * N, r() * N, s, s);
  }
}
function blotch(g, r, n, size, alpha) {
  for (let i = 0; i < n; i++) {
    const v = r() < 0.5 ? 0 : 255, s = size * (0.4 + r());
    wrap(r() * N, r() * N, s, (x, y) => {
      const q = g.createRadialGradient(x, y, 0, x, y, s);
      q.addColorStop(0, `rgba(${v},${v},${v},${alpha})`); q.addColorStop(1, `rgba(${v},${v},${v},0)`);
      g.fillStyle = q; g.fillRect(x - s, y - s, 2 * s, 2 * s);
    });
  }
}
const pillow = (g, x, y, w, h, rad, lo, hi) => { // a raised stone: dark rim to bright top
  for (let k = 0; k < 6; k++) {
    const v = lo + ((hi - lo) * k) / 5, i = k * 1.7;
    g.fillStyle = `rgb(${v},${v},${v})`;
    g.beginPath(); g.roundRect(x + i, y + i, Math.max(w - 2 * i, 1), Math.max(h - 2 * i, 1), Math.max(rad - i, 1)); g.fill();
  }
};

// Each draws (colour, height). Colour is near-white so materials can tint it.
const PAINT = {
  planks(c, h, r) {
    const n = 5, w = N / n;
    for (let i = 0; i < n; i++) {
      const v = 175 + r() * 70;
      c.fillStyle = `rgb(${v},${v * 0.97},${v * 0.92})`; c.fillRect(i * w, 0, w, N);
      h.fillStyle = '#b0b0b0'; h.fillRect(i * w, 0, w, N);
      for (let k = 0; k < 46; k++) {
        const x = i * w + r() * w, a = 0.05 + r() * 0.2, wob = 2 + r() * 5, ph = r() * 6;
        for (const [g, col] of [[c, `rgba(50,28,12,${a})`], [h, `rgba(0,0,0,${a})`]]) {
          g.strokeStyle = col; g.lineWidth = 0.6 + r() * 1.6; g.beginPath();
          for (let y = 0; y <= N; y += 16) g.lineTo(x + Math.sin((y / N) * Math.PI * 2 + ph) * wob, y);
          g.stroke();
        }
      }
      if (r() < 0.8) { // knot
        const x = i * w + w * (0.3 + r() * 0.4), y = 60 + r() * 380;
        for (let k = 5; k > 0; k--) { c.strokeStyle = `rgba(45,24,10,${0.45 - k * 0.06})`; c.lineWidth = 2; c.beginPath(); c.ellipse(x, y, k * 3, k * 5, 0, 0, 7); c.stroke(); }
      }
      for (const [g, a] of [[c, 0.75], [h, 1]]) { g.fillStyle = `rgba(10,5,2,${a})`; g.fillRect(i * w - 2.5, 0, 5, N); }
      for (const y of [18, N - 18]) for (const x of [i * w + 18, (i + 1) * w - 18]) { c.fillStyle = '#4a4038'; c.beginPath(); c.arc(x, y, 4, 0, 7); c.fill(); }
      const y = r() * N; c.fillStyle = 'rgba(10,5,2,.6)'; c.fillRect(i * w, y, w, 4); h.fillStyle = '#000'; h.fillRect(i * w, y, w, 5);
    }
  },
  beam(c, h, r) {
    c.fillStyle = '#e8e0d8'; c.fillRect(0, 0, N, N); h.fillStyle = '#999'; h.fillRect(0, 0, N, N);
    for (let k = 0; k < 260; k++) {
      const x = r() * N, a = r() * 0.3, col = r() < 0.7 ? 0 : 255;
      for (const g of [c, h]) { g.strokeStyle = `rgba(${col},${col},${col},${a})`; g.lineWidth = 0.5 + r() * 2.5; g.beginPath(); g.moveTo(x, 0); g.lineTo(x, N); g.stroke(); }
    }
  },
  cobble(c, h, r) {
    c.fillStyle = '#6d6455'; c.fillRect(0, 0, N, N); h.fillStyle = '#000'; h.fillRect(0, 0, N, N);
    const rows = 8, s = N / rows;
    for (let j = 0; j < rows; j++) for (let i = 0; i < rows; i++) {
      const x = i * s + (j % 2) * s * 0.5 + (r() - 0.5) * 8, y = j * s + (r() - 0.5) * 6, w = s * (0.82 + r() * 0.12), q = s * (0.8 + r() * 0.12), v = 165 + r() * 80, t = r() * 14;
      wrap(x + w / 2, y + q / 2, s, (cx, cy) => {
        pillow(h, cx - w / 2, cy - q / 2, w, q, 20, 40, 235);
        c.fillStyle = `rgb(${v},${v - t * 0.4},${v - t})`; c.beginPath(); c.roundRect(cx - w / 2, cy - q / 2, w, q, 20); c.fill();
      });
    }
    speckle(c, r, 5000, 3, 0.16); speckle(h, r, 3000, 3, 0.1);
  },
  bricks(c, h, r) { // castle masonry
    c.fillStyle = '#7d7a76'; c.fillRect(0, 0, N, N); h.fillStyle = '#000'; h.fillRect(0, 0, N, N);
    const rows = 8, s = N / rows, W = N / 4;
    for (let j = 0; j < rows; j++) for (let i = 0; i < 4; i++) {
      const x = i * W + (j % 2) * W * 0.5, v = 185 + r() * 62, t = r() * 12;
      wrap(x + W / 2, j * s + s / 2, W, (cx, cy) => {
        pillow(h, cx - W / 2 + 3, cy - s / 2 + 3, W - 6, s - 6, 7, 70, 200);
        c.fillStyle = `rgb(${v},${v - t * 0.5},${v - t})`; c.beginPath(); c.roundRect(cx - W / 2 + 3, cy - s / 2 + 3, W - 6, s - 6, 6); c.fill();
      });
    }
    blotch(c, r, 26, 60, 0.07); speckle(c, r, 7000, 3, 0.13); speckle(h, r, 4000, 3, 0.14);
  },
  plaster(c, h, r) {
    c.fillStyle = '#f7f1e6'; c.fillRect(0, 0, N, N); h.fillStyle = '#888'; h.fillRect(0, 0, N, N);
    blotch(c, r, 40, 80, 0.035); blotch(h, r, 260, 22, 0.16); speckle(c, r, 3000, 2, 0.05); speckle(h, r, 4000, 2, 0.1);
  },
  tiles(c, h, r) { // scalloped roof rows; v runs down the slope
    c.fillStyle = '#555'; c.fillRect(0, 0, N, N); h.fillStyle = '#000'; h.fillRect(0, 0, N, N);
    const rows = 8, s = N / rows;
    for (let j = -1; j <= rows; j++) for (let i = -1; i <= rows; i++) {
      const x = i * s + (((j % 2) + 2) % 2) * s * 0.5, y = j * s, rr = rng(((j + rows) % rows) * 97 + ((i + rows) % rows) * 13 + 5), v = 165 + rr() * 85;
      const shape = (g) => { g.beginPath(); g.roundRect(x + 1.5, y - s * 0.4, s - 3, s * 1.35, [0, 0, s * 0.45, s * 0.45]); };
      const q = c.createLinearGradient(0, y - 8, 0, y + s); q.addColorStop(0, `rgb(${v * 0.55},${v * 0.55},${v * 0.55})`); q.addColorStop(0.45, `rgb(${v},${v},${v})`);
      c.fillStyle = q; shape(c); c.fill(); c.strokeStyle = 'rgba(0,0,0,.45)'; c.lineWidth = 2; c.stroke();
      const e = h.createLinearGradient(0, y - 8, 0, y + s); e.addColorStop(0, '#222'); e.addColorStop(1, '#fff');
      h.fillStyle = e; shape(h); h.fill();
    }
    speckle(c, r, 3000, 2, 0.12);
  },
  grass(c, h, r) {
    c.fillStyle = '#c9d8b4'; c.fillRect(0, 0, N, N); h.fillStyle = '#555'; h.fillRect(0, 0, N, N);
    blotch(c, r, 40, 70, 0.08);
    for (let i = 0; i < 9000; i++) {
      const x = r() * N, y = r() * N, v = 120 + r() * 135, a = (r() - 0.5) * 7, l = 6 + r() * 12;
      wrap(x, y, 20, (X, Y) => { for (const [g, col] of [[c, `rgba(${v * 0.85},${v},${v * 0.6},.6)`], [h, `rgba(${v},${v},${v},.5)`]]) { g.strokeStyle = col; g.lineWidth = 1.6; g.beginPath(); g.moveTo(X, Y); g.lineTo(X + a, Y - l); g.stroke(); } });
    }
  },
  rock(c, h, r) {
    c.fillStyle = '#c8c4be'; c.fillRect(0, 0, N, N); h.fillStyle = '#777'; h.fillRect(0, 0, N, N);
    blotch(c, r, 90, 60, 0.1); blotch(h, r, 220, 46, 0.3); speckle(c, r, 5000, 3, 0.16); speckle(h, r, 4000, 3, 0.16);
    for (let k = 0; k < 16; k++) { // cracks
      let x = r() * N, y = r() * N; const p = [[x, y]];
      for (let i = 0; i < 8; i++) p.push([x += (r() - 0.5) * 60, y += r() * 32]);
      for (const g of [c, h]) { g.strokeStyle = 'rgba(0,0,0,.35)'; g.lineWidth = 1 + r() * 2; g.beginPath(); p.forEach((q) => g.lineTo(...q)); g.stroke(); }
    }
  },
  leaves(c, h, r) {
    c.fillStyle = '#7d8a6a'; c.fillRect(0, 0, N, N); h.fillStyle = '#000'; h.fillRect(0, 0, N, N);
    for (let i = 0; i < 1500; i++) {
      const x = r() * N, y = r() * N, v = 110 + (i / 1500) * 145, a = r() * 7, l = 9 + r() * 11;
      wrap(x, y, 24, (X, Y) => { for (const [g, col] of [[c, `rgb(${v * 0.92},${v},${v * 0.7})`], [h, `rgb(${v},${v},${v})`]]) { g.fillStyle = col; g.beginPath(); g.ellipse(X, Y, l, l * 0.45, a, 0, 7); g.fill(); } });
    }
  },
  cloth(c, h, r) {
    c.fillStyle = '#f2f2f2'; c.fillRect(0, 0, N, N); h.fillStyle = '#808080'; h.fillRect(0, 0, N, N);
    for (let i = 0; i < 26; i++) { // soft vertical folds
      const x = r() * N, w = 14 + r() * 40, d = r() < 0.5 ? 0 : 255;
      wrap(x, N / 2, N, (X) => { for (const [g, a] of [[c, 0.07], [h, 0.26]]) { const q = g.createLinearGradient(X - w, 0, X + w, 0); q.addColorStop(0, `rgba(${d},${d},${d},0)`); q.addColorStop(0.5, `rgba(${d},${d},${d},${a})`); q.addColorStop(1, `rgba(${d},${d},${d},0)`); g.fillStyle = q; g.fillRect(X - w, 0, 2 * w, N); } });
    }
    for (let i = 0; i < N; i += 4) for (const g of [c, h]) { g.fillStyle = 'rgba(0,0,0,.07)'; g.fillRect(i, 0, 1.6, N); g.fillRect(0, i, N, 1.6); }
  },
  leather(c, h, r) { c.fillStyle = '#e6ded6'; c.fillRect(0, 0, N, N); h.fillStyle = '#888'; h.fillRect(0, 0, N, N); blotch(c, r, 60, 50, 0.1); blotch(h, r, 500, 12, 0.3); speckle(c, r, 2500, 2, 0.14); },
};

Object.assign(PAINT, {
  facade(c, h, r) { // four floors of four windows
    c.fillStyle = '#f4f0e8'; c.fillRect(0, 0, N, N); h.fillStyle = '#999'; h.fillRect(0, 0, N, N); blotch(c, r, 30, 60, 0.05); speckle(c, r, 3000, 2, 0.06);
    for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) {
      const x = i * 128 + 26, y = j * 128 + 20, q = c.createLinearGradient(x, y, x + 76, y + 84); q.addColorStop(0, '#4f8f9a'); q.addColorStop(0.5, '#2b5666'); q.addColorStop(1, '#1d3c4c');
      c.fillStyle = '#d8cdb8'; c.fillRect(x - 8, y - 8, 92, 100); c.fillStyle = q; c.fillRect(x, y, 76, 84); c.fillStyle = 'rgba(255,255,255,.3)'; c.beginPath(); c.moveTo(x + 10, y + 84); c.lineTo(x + 46, y); c.lineTo(x + 62, y); c.lineTo(x + 26, y + 84); c.fill();
      c.fillStyle = '#d8cdb8'; c.fillRect(x + 35, y, 6, 84); c.fillStyle = '#b9ab92'; c.fillRect(x - 12, y + 88, 100, 10);
      h.fillStyle = '#ddd'; h.fillRect(x - 8, y - 8, 92, 100); h.fillStyle = '#222'; h.fillRect(x, y, 76, 84); h.fillStyle = '#fff'; h.fillRect(x - 12, y + 88, 100, 10);
    }
  },
  asphalt(c, h, r) { c.fillStyle = '#dcdcdc'; c.fillRect(0, 0, N, N); h.fillStyle = '#888'; h.fillRect(0, 0, N, N); blotch(c, r, 40, 70, 0.08); speckle(c, r, 14000, 2, 0.25); speckle(h, r, 12000, 2, 0.4); },
  paving(c, h, r) { c.fillStyle = '#8f8a80'; c.fillRect(0, 0, N, N); h.fillStyle = '#000'; h.fillRect(0, 0, N, N); for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) { const v = 205 + r() * 45; c.fillStyle = `rgb(${v},${v - 4},${v - 12})`; c.fillRect(i * 128 + 3, j * 128 + 3, 122, 122); pillow(h, i * 128 + 3, j * 128 + 3, 122, 122, 5, 80, 200); } speckle(c, r, 5000, 3, 0.1); },
});
Object.assign(PAINT, { // clothes that are not all one plain cloth
  stripe(c, h, r) { PAINT.cloth(c, h, r); for (let y = 0; y < N; y += 128) { c.fillStyle = 'rgba(70,70,90,.5)'; c.fillRect(0, y, N, 52); } },
  plaid(c, h, r) { PAINT.cloth(c, h, r); for (let y = 0; y < N; y += 128) { c.fillStyle = 'rgba(30,20,50,.3)'; c.fillRect(0, y, N, 46); c.fillRect(y, 0, 46, N); c.fillStyle = 'rgba(255,255,255,.55)'; c.fillRect(0, y + 78, N, 9); c.fillRect(y + 78, 0, 9, N); } },
  denim(c, h, r) { PAINT.cloth(c, h, r); blotch(c, r, 14, 120, 0.12); for (let i = -N; i < N; i += 7) for (const g of [c, h]) { g.strokeStyle = 'rgba(0,0,0,.14)'; g.lineWidth = 2; g.beginPath(); g.moveTo(i, 0); g.lineTo(i + N, N); g.stroke(); } for (const x of [120, 376]) { c.setLineDash([12, 8]); c.strokeStyle = '#ffd890'; c.lineWidth = 4; c.beginPath(); c.moveTo(x, 0); c.lineTo(x, N); c.stroke(); c.setLineDash([]); } },
  knit(c, h, r) { c.fillStyle = '#f2f2f2'; c.fillRect(0, 0, N, N); h.fillStyle = '#444'; h.fillRect(0, 0, N, N); for (let y = 0; y < N; y += 24) for (let x = 0; x < N; x += 32) for (const s of [0, 16]) for (const [g, a, b] of [[c, '#d6d6d6', '#ffffff'], [h, '#888', '#fff']]) { g.strokeStyle = a; g.lineWidth = 11; g.lineCap = 'round'; g.beginPath(); g.moveTo(x + s + (s ? 11 : 3), y); g.lineTo(x + 14 + (s ? 3 : -1), y + 17); g.stroke(); g.strokeStyle = b; g.lineWidth = 5; g.stroke(); } },
});
const texCache = {};
export function textures(kind) {
  if (texCache[kind]) return texCache[kind];
  const c = canvas(), h = canvas();
  PAINT[kind](c, h, rng(hash(kind)));
  const src = h.getImageData(0, 0, N, N).data, out = new Uint8Array(N * N * 4), at = (x, y) => src[(((y + N) % N) * N + ((x + N) % N)) * 4] / 255;
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    let nx = (at(x - 1, y) - at(x + 1, y)) * 2.2, ny = (at(x, y + 1) - at(x, y - 1)) * 2.2; // canvas y points down
    const l = Math.hypot(nx, ny, 1), i = ((N - 1 - y) * N + x) * 4;
    out[i] = (nx / l * 0.5 + 0.5) * 255; out[i + 1] = (ny / l * 0.5 + 0.5) * 255; out[i + 2] = (0.5 / l + 0.5) * 255; out[i + 3] = 255;
  }
  const map = new T.CanvasTexture(c.canvas); map.colorSpace = T.SRGBColorSpace;
  const normalMap = new T.DataTexture(out, N, N);
  for (const t of [map, normalMap]) Object.assign(t, { wrapS: T.RepeatWrapping, wrapT: T.RepeatWrapping, anisotropy: 4, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter, needsUpdate: true });
  return (texCache[kind] = { map, normalMap });
}

// kind -> [world units per tile, roughness, metalness, bump strength]
const SURFACE = { facade: [28, 0.6, 0, 0.8], asphalt: [12, 0.9, 0, 0.5], paving: [10, 0.85, 0, 0.8], planks: [4, 0.75, 0, 1], beam: [3, 0.8, 0, 1], cobble: [7, 0.85, 0, 1.2], bricks: [8, 0.85, 0, 1], plaster: [6, 0.92, 0, 0.7], tiles: [5, 0.6, 0, 1.1], grass: [9, 0.95, 0, 0.8], rock: [9, 0.9, 0, 1.3], leaves: [4, 0.8, 0, 1.2], cloth: [2, 0.85, 0, 0.7], stripe: [2.2, 0.85, 0, 0.7], plaid: [2.4, 0.85, 0, 0.7], denim: [2.2, 0.9, 0, 0.9], knit: [1.6, 0.95, 0, 1.2], leather: [2, 0.55, 0, 0.8] };
const matCache = {};
export function mat(kind, color = '#ffffff', o = {}) {
  const key = kind + color + JSON.stringify(o);
  if (matCache[key]) return matCache[key];
  let m;
  if (SURFACE[kind]) {
    const [tile, roughness, metalness, b] = SURFACE[kind];
    m = new T.MeshStandardMaterial({ color, roughness, metalness, ...textures(kind), normalScale: new T.Vector2(b, b), ...o });
    m.userData.tile = tile;
  } else if (kind === 'metal') m = new T.MeshStandardMaterial({ color, metalness: 0.95, roughness: 0.24, envMapIntensity: 1.7, ...o });
  else if (kind === 'glow') m = new T.MeshStandardMaterial({ color: '#000', emissive: color, emissiveIntensity: 3, ...o });
  else m = new T.MeshStandardMaterial({ color, roughness: 0.55, ...o }); // smooth plastic, the toy skin
  return (matCache[key] = m);
}

export function uvBox(geo, tile) { // box projection, so a texture keeps its real size on any part
  const p = geo.attributes.position, n = geo.attributes.normal, uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i), a = Math.abs(n.getX(i)), b = Math.abs(n.getY(i)), c = Math.abs(n.getZ(i));
    const [u, v] = a > b && a > c ? [z, y] : b > c ? [x, z] : [x, y];
    uv[2 * i] = u / tile; uv[2 * i + 1] = v / tile;
  }
  geo.setAttribute('uv', new T.BufferAttribute(uv, 2));
  return geo;
}
export const rbox = (w, h, d, r = 0.08) => new RoundedBoxGeometry(w, h, d, 2, Math.min(r, w / 2.01, h / 2.01, d / 2.01));

const M = new T.Matrix4(), Q = new T.Quaternion(), E = new T.Euler(), S = new T.Vector3(1, 1, 1);
export const place = ([x, y, z] = [0, 0, 0], [a, b, c] = [0, 0, 0], s = 1) =>
  new T.Matrix4().compose(new T.Vector3(x, y, z), Q.setFromEuler(E.set(a, b, c)), Array.isArray(s) ? S.set(...s) : S.setScalar(s));

export class Batch { // thousands of static parts become one mesh per material
  constructor() { this.by = new Map(); this.base = new T.Matrix4(); }
  at(pos, rotY = 0, s = 1) { this.base = place(pos, [0, rotY, 0], s); return this; }
  add(geo, material, pos, rot, s) {
    let g = geo.index ? geo.toNonIndexed() : geo.clone();
    if (material.userData.tile && !geo.userData.keepUv) uvBox(g, material.userData.tile);
    for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv'].includes(k)) g.deleteAttribute(k);
    g.applyMatrix4(M.multiplyMatrices(this.base, place(pos, rot, s)));
    if (!this.by.has(material)) this.by.set(material, []);
    this.by.get(material).push(g);
    return this;
  }
  box(w, h, d, material, pos, rot, r = 0) { return this.add(r ? rbox(w, h, d, r) : new T.BoxGeometry(w, h, d), material, pos, rot); }
  build() {
    const out = new T.Group();
    for (const [m, list] of this.by) { const x = new T.Mesh(mergeGeometries(list), m); x.receiveShadow = !m.userData.noShadow; x.castShadow = x.receiveShadow && !m.userData.noCast; out.add(x); }
    return out;
  }
}

export function instances(group, matrices) { // draws a whole army from one posed character
  group.updateMatrixWorld(true);
  const b = new Batch(), out = new T.Group();
  group.traverse((o) => { if (o.isMesh && o.visible && o.material.opacity === 1) { const g = o.geometry.clone().applyMatrix4(o.matrixWorld); g.userData.keepUv = true; b.add(g, o.material); } });
  for (const m of b.build().children) {
    const x = new T.InstancedMesh(m.geometry, m.material, matrices.length);
    matrices.forEach((q, i) => x.setMatrixAt(i, q));
    x.castShadow = x.receiveShadow = true; x.frustumCulled = false; out.add(x);
  }
  return out;
}
export const makeCanvas = canvas;
