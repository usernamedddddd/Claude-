// The superhero pack: a sunny toy city, the vault of stolen numbers and the city below, plus cars, a bus and a jar as props.
import * as T from 'three';
import { mat, Batch, rbox, rng, uvBox } from './kit.js';
import { emblem, sign } from './hero.js';
import { EXTRA, SHEETS, buildSheet, streetDress, streetLife } from './dress.js';

const PI = Math.PI, glass = () => mat('skin', '#2b5666', { roughness: 0.08, metalness: 0.4, envMapIntensity: 1.4 }), dark = () => mat('skin', '#23242c'), lampM = () => mat('glow', '#ffd890', { emissiveIntensity: 2 });
const flat = (w, d, m, y = 0) => { const g = new T.PlaneGeometry(w, d); g.rotateX(-PI / 2); uvBox(g, m.userData.tile); const x = new T.Mesh(g, m); x.position.y = y; x.receiveShadow = true; return x; };
const panel = (g, tex, w, h, pos, ry = 0) => { const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshStandardMaterial({ map: tex, roughness: 0.6, transparent: true, emissive: '#ffffff', emissiveMap: tex, emissiveIntensity: 0.18 })); m.position.set(...pos); m.rotation.y = ry; g.add(m); };

function wheels(b, xs, zs, r) { for (const x of xs) for (const z of zs) { b.add(new T.CylinderGeometry(r, r, 0.7, 18), dark(), [x, r, z], [0, 0, PI / 2]); b.add(new T.CylinderGeometry(r * 0.5, r * 0.5, 0.74, 12), mat('metal', '#d8dce4'), [x, r, z], [0, 0, PI / 2]); } }
function car(b, color) { // faces +z
  const m = mat('skin', color, { roughness: 0.22, envMapIntensity: 1.2 });
  b.box(4.6, 1.7, 10, m, [0, 1.75, 0], undefined, 0.5); b.box(4.1, 1.7, 5.4, glass(), [0, 3.2, -0.5], undefined, 0.5); b.box(4.2, 0.35, 4.6, m, [0, 4.05, -0.6], undefined, 0.17); b.box(4.7, 0.4, 0.6, mat('metal', '#d8dce4'), [0, 1.2, 4.95], undefined, 0.15); b.box(4.7, 0.4, 0.6, mat('metal', '#d8dce4'), [0, 1.2, -4.95], undefined, 0.15);
  for (const s of [-1, 1]) { b.box(0.9, 0.55, 0.2, mat('glow', '#fff2c8', { emissiveIntensity: 1.6 }), [s * 1.6, 2, 5], undefined, 0.09); b.box(0.9, 0.45, 0.2, mat('glow', '#ff3a2a', { emissiveIntensity: 1.4 }), [s * 1.6, 2, -5], undefined, 0.09); }
  wheels(b, [-2.15, 2.15], [-3, 3.1], 1);
}
function bus(b) {
  const m = mat('skin', '#ffb81f', { roughness: 0.3 }); b.box(6.4, 7, 21, m, [0, 5, 0], undefined, 0.6); b.box(6.6, 0.4, 21.1, dark(), [0, 4.4, 0]); b.box(6.6, 0.3, 21.1, dark(), [0, 2.8, 0]);
  for (let i = 0; i < 6; i++) b.box(6.55, 2, 2.5, glass(), [0, 6.2, -8.4 + i * 3.1], undefined, 0.2); b.box(5.4, 2.7, 0.3, glass(), [0, 6, 10.5], undefined, 0.2); for (const s of [-1, 1]) b.box(1, 0.7, 0.3, mat('glow', '#fff2c8', { emissiveIntensity: 2 }), [s * 2.2, 2.6, 10.5], undefined, 0.12);
  wheels(b, [-3, 3], [-6.5, 6.5], 1.4);
}
function jar(b, color = '#ffe27a') { b.add(new T.CylinderGeometry(1, 1, 0.4, 20), mat('metal', '#6a6470'), [0, 0.2, 0]); b.add(new T.CylinderGeometry(1, 1, 0.4, 20), mat('metal', '#6a6470'), [0, 3, 0]); b.add(new T.IcosahedronGeometry(0.42, 2), mat('glow', color, { emissiveIntensity: 5 }), [0, 1.6, 0]); b.add(new T.CylinderGeometry(0.86, 0.86, 2.4, 20, 1, true), mat('skin', '#cfe8ff', { transparent: true, opacity: 0.22, roughness: 0.05, depthWrite: false }), [0, 1.6, 0]); }
const THING = { car: (b) => car(b, '#e0523a'), taxi: (b) => car(b, '#ffc42e'), bus, jar, sign: (b) => { b.box(9, 3, 0.7, mat('skin', '#1f9f8f'), [0, 1.5, 0], undefined, 0.2); b.box(8.2, 2.2, 0.8, mat('skin', '#f8f2e2'), [0, 1.5, 0], undefined, 0.1); for (const s of [-1, 1]) b.box(0.4, 6, 0.4, mat('metal', '#8a8f9a'), [s * 3, -1, -0.3]); } };
Object.assign(THING, EXTRA);
export const THINGS = [...Object.keys(THING), ...SHEETS];
export const buildThing = (k, p = {}) => { if (SHEETS.includes(k)) return buildSheet(k, p.text ?? [], p.face ?? ''); const b = new Batch(); THING[k](b); return b.build(); };

function tower(b, g, r, x, z, w, d, h, color, side) { // side: which way its street front faces, -1 or 1 along x
  const wall = mat('facade', color), trim = mat('plaster', '#fff6e4'), y0 = 11;
  b.at([x, 0, z]); b.box(w, h, d, wall, [0, y0 + h / 2, 0]); b.box(w + 0.6, y0, d + 0.6, mat('plaster', '#efe2c8'), [0, y0 / 2, 0]); b.box(w + 1.6, 1.2, d + 1.6, trim, [0, y0, 0]); b.box(w + 1.6, 1.6, d + 1.6, trim, [0, y0 + h, 0]);
  b.box(w * 0.4, 5, d * 0.4, mat('plaster', '#d8ccb4'), [0, y0 + h + 3, 0]); if (r() < 0.5) { b.add(new T.CylinderGeometry(2.6, 2.6, 5, 14), mat('planks', '#b98552'), [w * 0.25, y0 + h + 6, -d * 0.2]); b.add(new T.ConeGeometry(3, 2.4, 14), mat('metal', '#7a8088'), [w * 0.25, y0 + h + 9.6, -d * 0.2]); }
  const fx = side * (w / 2 + 0.4), shop = ['#1f9f8f', '#e0523a', '#ffb81f', '#3f7fd0', '#8f5bd0'][Math.floor(r() * 5)], cl = mat('cloth', shop), cw = mat('cloth', '#fff6e4');
  b.box(0.4, 6, d * 0.8, glass(), [fx, 4, 0]); for (let i = 0; i < 9; i++) b.box(3.4, 0.22, (d * 0.86) / 9, i % 2 ? cw : cl, [fx + side * 1.6, 7.6, (-0.5 + (i + 0.5) / 9) * d * 0.86], [0, 0, side * -0.32]);
  if (z > -80) for (let f = 0; f < Math.min(h / 7, 9); f++) { // flower boxes, air conditioners and a fire escape on the street front
    const y = y0 + 3.2 + f * 7; for (let i = 0; i < 3; i++) { const q = r(), dz = (i - 1) * d * 0.27; if (q < 0.3) { b.box(0.8, 0.6, 3, mat('planks', '#b86a48'), [fx, y - 1.4, dz]); for (let k = 0; k < 4; k++) b.add(new T.IcosahedronGeometry(0.46, 1), mat('leaves', k % 2 ? '#ff8fae' : '#7fd04a'), [fx + side * 0.1, y - 0.85, dz - 1.05 + k * 0.7]); } else if (q < 0.45) { b.box(1.3, 1.3, 2, mat('metal', '#c8ccd4', { roughness: 0.6 }), [fx, y - 0.6, dz], undefined, 0.1); b.box(0.1, 0.9, 1.6, dark(), [fx + side * 0.66, y - 0.6, dz]); } }
    if (d > 27 && f < 6) { const m = mat('metal', '#3a4a50', { roughness: 0.6 }), e = d * 0.36; b.box(2, 0.16, 5, m, [fx + side * 0.8, y - 2.4, e - 3]); for (let k = 0; k < 6; k++) b.box(0.07, 1.5, 0.07, m, [fx + side * 1.75, y - 1.6, e - 5.4 + k]); b.box(0.09, 0.09, 5, m, [fx + side * 1.75, y - 0.9, e - 3]); b.box(0.5, 0.12, 8, m, [fx + side * 0.9, y + 1.1, e - 3], [0.95, 0, 0]); }
  }
  const names = ['BAKERY', 'TOYS', 'BOOKS', 'COFFEE', 'PIZZA', 'CAMERAS', 'FLOWERS', 'MUSIC']; panel(g, sign(names[Math.floor(r() * 8)], shop, '#fff6e4'), d * 0.7, 2.2, [x + side * (w / 2 + 1.0), 9.5, z], (side * PI) / 2);
}
function streetTree(b, x, z, r) { b.at([x, 0, z], r() * 6); b.box(3, 0.7, 3, mat('plaster', '#d8ccb4'), [0, 0.35, 0], undefined, 0.15); b.add(new T.CylinderGeometry(0.4, 0.55, 6, 8), mat('beam', '#7a5234'), [0, 3.4, 0]); for (const [a, y, c, q] of [[0, 8, 0, 3], [1.4, 7, 0.8, 2.1], [-1.5, 7.2, -0.4, 2.2], [0.2, 9.8, -0.4, 2.1]]) b.box(q * 1.7, q * 1.5, q * 1.7, mat('leaves', '#7fd04a'), [a, y, c], undefined, 0.7); }
function streetLamp(b, x, z) { const m = mat('metal', '#2f6a68', { roughness: 0.5 }), s = -Math.sign(x); b.at([x, 0, z]); b.add(new T.CylinderGeometry(0.22, 0.34, 14, 10), m, [0, 7, 0]); b.box(3.2, 0.3, 0.3, m, [s * 1.4, 13.8, 0]); b.box(1.5, 0.4, 0.8, lampM(), [s * 2.7, 13.5, 0], undefined, 0.15); }

function city() { // the street runs along z; the camera usually looks toward -z, at the hero tower
  const g = new T.Group(), b = new Batch(), r = rng(77), W = ['#f8e2b8', '#f0c890', '#bfe4d8', '#f4b89c', '#d4e2f0', '#fff0d8'];
  g.add(flat(800, 800, mat('paving', '#d8ccb8'), -0.05), flat(19, 420, mat('asphalt', '#6f747e')));
  const cross = flat(420, 19, mat('asphalt', '#6f747e'), 0.01); cross.position.z = -40; g.add(cross);
  for (const s of [-1, 1]) for (const [z, l] of [[75, 210], [-140, 178]]) { b.at([0, 0, 0]); b.box(6, 0.5, l, mat('paving', '#efe6d4'), [s * 12.6, 0.2, z]); b.box(0.7, 0.6, l, mat('plaster', '#c8bca4'), [s * 9.4, 0.22, z]); }
  const white = mat('plaster', '#ffffff'); for (let z = 170; z > -230; z -= 11) if (Math.abs(z + 40) > 16) b.box(0.6, 0.06, 5, white, [0, 0.04, z]); for (const z of [-26, -54]) for (let i = 0; i < 9; i++) b.box(1.2, 0.06, 5, white, [-8 + i * 2, 0.05, z]);
  for (const s of [-1, 1]) { let z = 46; while (z > -220) { const d = 22 + r() * 10; if (z > -26 && z - d < -26) { z = -54; continue; } const w = 24 + r() * 12, h = 28 * (1 + Math.floor(r() * 4)) + 14; tower(b, g, r, s * (16.4 + w / 2), z - d / 2, w, d - 1.4, h, W[Math.floor(r() * 6)], -s); z -= d; } }
  for (let i = 0; i < 60; i++) { const a = r() * 6.283, q = 150 + r() * 170, x = Math.cos(a) * q, z = Math.sin(a) * q - 40; if (Math.abs(x) > 62) { const h = 50 + r() * 130; b.at([x, 0, z]); b.box(26, h, 26, mat('facade', W[i % 6]), [0, h / 2, 0]); b.box(27, 1.5, 27, white, [0, h, 0]); } }
  // the hero tower: white, gold and far taller than the rest
  b.at([0, 0, -262]); const gold = mat('metal', '#f0b83a'); for (const [w, h, y] of [[46, 90, 0], [34, 80, 90], [22, 60, 170]]) { b.box(w, h, w, mat('facade', '#ffffff'), [0, y + h / 2, 0]); b.box(w + 3, 3, w + 3, gold, [0, y + h, 0]); } b.add(new T.ConeGeometry(4, 46, 8), gold, [0, 253, 0]); panel(g, emblem('peak', '#f0a51f'), 24, 24, [0, 136, -244.6]);
  // elevated railway across the street
  const steel = mat('metal', '#3f7f78', { roughness: 0.55, metalness: 0.5 }); b.at([0, 0, -84]); for (let x = -90; x <= 90; x += 30) if (x) b.box(2, 19, 5, steel, [x === 0 ? 0 : x + (Math.abs(x) === 30 ? -Math.sign(x) * 16.5 : 0), 9.5, 0]); b.box(240, 2, 9, steel, [0, 20, 0]); for (const z of [-4.4, 4.4]) b.box(240, 1.6, 0.4, steel, [0, 22, z]);
  const train = new T.Group(), c = new Batch(); c.at([0, 0, -84]);
  for (let i = 0; i < 3; i++) { const x = -26 + i * 25; c.box(24, 8, 7, mat('skin', '#fff0d0', { roughness: 0.3 }), [x, 26, 0], undefined, 0.8); c.box(24.1, 1.6, 7.1, mat('skin', '#1f9f8f'), [x, 23.6, 0]); for (let k = 0; k < 6; k++) c.box(2.6, 2.8, 7.2, glass(), [x - 9 + k * 3.6, 27, 0], undefined, 0.2); } train.add(c.build()); g.add(train);
  for (const [x, z, c, a] of [[-6.8, 62, '#3f9fd8', PI], [6.8, 52, '#e0523a', 0], [6.8, -16, '#f8f2e2', 0], [-6.4, -72, '#ffc42e', PI], [6.4, -104, '#8f5bd0', 0], [-6.8, 40, '#1f9f8f', PI]]) { b.at([x, 0, z], a); car(b, c); }
  for (const s of [-1, 1]) for (let i = 0; i < 9; i++) { const z = 36 - i * 26 - (s > 0 ? 9 : 0); if (Math.abs(z + 40) > 15) { streetTree(b, s * 11.3, z, r); streetLamp(b, s * 10.6, z - 12); } }
  b.at([14, 0, 4]); b.add(new T.CylinderGeometry(0.7, 0.8, 2.4, 12), mat('skin', '#e0382f'), [-3, 1.4, 0]); b.add(new T.SphereGeometry(0.7, 12, 8), mat('skin', '#e0382f'), [-3, 2.6, 0]);
  // the roof, at the near end of the street
  const Y = 58, z0 = 108; b.at([0, 0, z0]); b.box(46, Y, 40, mat('facade', '#f8e2b8'), [0, Y / 2 - 0.6, 0]); b.box(46, 0.6, 40, mat('paving', '#d8ccb8'), [0, Y - 0.3, 0]); for (const [w, d, x, z] of [[47, 1, 0, -20], [47, 1, 0, 20], [1, 40, -23, 0], [1, 40, 23, 0]]) b.box(w, z === -20 ? 0.9 : 2, d, white, [x, Y + 0.5, z]);
  b.box(6, 4, 5, mat('metal', '#b8bec8', { roughness: 0.6 }), [-15, Y + 2, -8], undefined, 0.3); b.add(new T.CylinderGeometry(1.7, 1.7, 0.5, 16), dark(), [-15, Y + 4.2, -8]); b.box(9, 9, 8, mat('plaster', '#efe2c8'), [16, Y + 4.5, 8]); b.box(0.3, 14, 0.3, steel, [14, Y + 7, -14]); b.add(new T.SphereGeometry(0.5, 10, 8), mat('glow', '#ff3a2a', { emissiveIntensity: 5 }), [14, Y + 14, -14]);
  streetDress(b, g); g.add(b.build()); const life = streetLife(g, buildThing);
  return { group: g, traffic: life.cars, spots: { street: [0, 0.02, 0], crossing: [0, 0.02, -40], roof: [0, Y, z0], edge: [0, Y, z0 - 17], corner: [-8, 0.02, -24] }, update(t) { life.tick(t); train.position.x = ((t * 21 + 60) % 300) - 150; } };
}

function vault() { // shelves of stolen numbers glowing in glass
  const g = new T.Group(), b = new Batch(), r = rng(91), st = mat('metal', '#5a5270', { roughness: 0.5, metalness: 0.6 }), C = ['#ffe27a', '#ffb84a', '#7ff2ff', '#ff9ad0', '#b8a0ff'];
  g.add(flat(90, 200, mat('paving', '#6a6288')));
  for (const s of [-1, 1]) { b.at([0, 0, 0]); b.box(2, 44, 200, mat('bricks', '#4a4266'), [s * 27, 22, 0]);
    for (let z = 22; z > -62; z -= 9) { b.at([s * 13, 0, z]); for (const y of [0.6, 6.4, 12.2, 18]) { b.box(5, 0.5, 8, st, [0, y, 0]); for (const dz of [-2.4, 0.1, 2.6]) { const k = b.base.clone(); b.at([s * 13, y + 0.2, z + dz], 0, 1.25); jar(b, C[Math.floor(r() * 5)]); b.base = k; } } for (const dz of [-4, 4]) b.box(0.5, 23, 0.5, st, [-s * 2.3, 11.5, dz]); } }
  b.at([0, 0, -34]); b.add(new T.CylinderGeometry(3.6, 4.4, 1, 8), mat('bricks', '#7a7098'), [0, 0.5, 0]); b.add(new T.CylinderGeometry(1.4, 1.8, 3, 8), mat('bricks', '#8a80a8'), [0, 2.4, 0]); // the oldest one stands alone
  b.at([0, 0, -70]); b.box(60, 44, 2, mat('bricks', '#4a4266'), [0, 22, 0]); panel(g, emblem('peak', '#f0a51f'), 18, 18, [0, 24, -68.6]);
  b.at([0, 0, 0]); for (let z = 20; z > -66; z -= 20) { b.box(54, 1.6, 1.6, st, [0, 34, z]); b.box(12, 0.5, 1.2, lampM(), [0, 33, z]); }
  const big = new T.Group(), q = new Batch(); q.at([0, 3.9, -34], 0, 1.7); jar(q, '#7ff2ff'); big.add(q.build()); g.add(big);
  for (const [c, i, p] of [['#ffce7a', 200, [-7, 9, 6]], ['#c8a0ff', 200, [7, 9, -14]], ['#5ff2ff', 260, [0, 8, -31]]]) { const l = new T.PointLight(c, i, 60, 1.7); l.position.set(...p); g.add(l); }
  const built = b.build(); built.traverse((o) => { if (o.material?.transparent) o.castShadow = false; }); g.add(built);
  return { group: g, spots: { hall: [0, 0, 6], jar: [0, 0, -28] }, update(t) { big.position.y = Math.sin(t * 2) * 0.12; } };
}

function under() { // an old tunnel that forty stolen lives turned into a town
  const g = new T.Group(), b = new Batch(), r = rng(57), t0 = new T.CylinderGeometry(27, 27, 220, 40, 30, true, PI / 2, PI); t0.rotateX(PI / 2); t0.rotateZ(PI / 2 * 0);
  const wall = new T.Mesh(t0, mat('bricks', '#9a7460', { side: T.DoubleSide })); wall.geometry.attributes.uv.array.forEach((v, i, A) => (A[i] = v * (i % 2 ? 26 : 10))); wall.receiveShadow = true; g.add(wall, flat(90, 220, mat('paving', '#a08a78')));
  const pipe = mat('metal', '#c8784a', { roughness: 0.45 }), wood = mat('planks', '#c89058');
  for (const [x, y, q] of [[-22, 15, 1.1], [-20.5, 18, 0.7], [22, 14, 1.3], [20, 18.4, 0.6]]) { b.at([0, 0, 0]); b.add(new T.CylinderGeometry(q, q, 210, 14), pipe, [x, y, 0], [PI / 2, 0, 0]); for (let z = 60; z > -90; z -= 17) b.add(new T.TorusGeometry(q * 1.1, 0.2, 6, 16), mat('metal', '#8a5434'), [x, y, z]); }
  for (let i = 0; i < 8; i++) for (const s of [-1, 1]) { const z = 24 - i * 14 + r() * 3; b.at([s * 18.5, 0, z], s * -0.08); const c = ['#1f9f8f', '#e0523a', '#ffb81f', '#8f5bd0', '#3f7fd0'][Math.floor(r() * 5)]; b.box(8, 9, 11, wood, [0, 4.5, 0], undefined, 0.2); b.box(10, 0.5, 12.6, mat('cloth', c), [-s * 0.8, 9.6, 0], [0, 0, s * 0.12]); b.box(0.3, 5.6, 3, mat('beam', '#5a3820'), [-s * 4.1, 2.8, 2.4]); b.box(0.3, 2.4, 2.6, lampM(), [-s * 4.1, 5.2, -2.2]); }
  for (let z = 26; z > -90; z -= 12) { for (let i = 0; i < 13; i++) { const k = i / 12 - 0.5, y = 14 + 16 * k * k; b.at([0, 0, 0]); b.add(new T.SphereGeometry(0.42, 10, 8), mat('glow', ['#ffd890', '#ffb060', '#ff9a7a'][i % 3], { emissiveIntensity: 3 }), [k * 34, y - 0.6, z]); if (i < 12) { const n = (i + 1) / 12 - 0.5, y2 = 14 + 16 * n * n; b.box(Math.hypot(34 / 12, y2 - y), 0.09, 0.09, dark(), [(k + n) * 17, (y + y2) / 2, z], [0, 0, Math.atan2(y2 - y, 34 / 12)]); } } }
  for (const [x, z, s] of [[-10, -9, 1.2], [11, -14, 1], [12.4, -11.6, 0.8]]) { b.at([x, 0, z], r()); b.box(3.4 * s, 3.4 * s, 3.4 * s, wood, [0, 1.7 * s, 0], undefined, 0.15); }
  g.add(b.build()); for (const [z, i] of [[8, 240], [-18, 240], [-48, 260]]) { const l = new T.PointLight('#ffb870', i, 60, 1.7); l.position.set(0, 13, z); g.add(l); }
  return { group: g, spots: { hall: [0, 0, 2], deep: [0, 0, -30] }, update() {} };
}
export const CITY_SETS = { city, vault, under };
