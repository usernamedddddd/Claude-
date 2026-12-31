// Runs inside the page: loadShot(job) builds a shot, draw(i) paints frame i. The same job always gives the same picture.
import * as T from 'three';
import { rng, hash, mat, makeCanvas, instances } from './kit.js';
import { buildHero, poseHero, hold, carry, weapon, ACTIONS, GO } from './hero.js';
import { EXPRESSIONS } from './face.js';
import { buildSet, makeSky, LIGHTS, SETS, setWind } from './sets.js';
import { makeFx, FX } from './fx.js';
import { buildThing, THINGS } from './city.js';
import { held, HOLDS, setCast } from './dress.js';
import { Post } from './post.js';
import { checker } from './check.js';

const cast = await (await fetch('/cast.json')).json();
export const design = (who, look) => { const { looks, ...base } = cast[who]; return { id: who, ...base, ...(look ? looks[look] : {}) }; };
setCast(design);
let R, post, scene = new T.Scene(), cam = new T.PerspectiveCamera(44, 9 / 16, 0.4, 1200), shot = null;
const CITY = { city: 1, vault: 1, under: 1, home: 1, hall: 1, bakery: 1, news: 1, penthouse: 1 }, INDOORS = { home: 'home', hall: 'home', bakery: 'home', penthouse: 'home', news: 'vault', cavern: 'cave', vault: 'vault', under: 'under' };
const sets = {}, skies = {}, heroes = {};
const sun = new T.DirectionalLight(), hemi = new T.HemisphereLight(), rim = new T.DirectionalLight('#ffffff', 1);
sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.05; sun.shadow.radius = 3;
scene.add(sun, sun.target, hemi, rim, rim.target);

const smooth = (x) => { x = Math.min(Math.max(x, 0), 1); return x * x * (3 - 2 * x); };
const SHIRT = ['#b8553f', '#4f7fae', '#8f6bb0', '#c79a3a', '#5d9a63', '#d8cfc0', '#a0465a', '#3f6f7a'], HAIR = ['#2e1c12', '#6a4022', '#c8873a', '#1c1a20', '#8c3a20', '#d8b45a'], SKIN = ['#f6cfae', '#e8b48a', '#c98d62', '#9a6442', '#f2c096'];
function villager(i, modern) {
  if (modern) { const { strap, ...v } = villager(i); return { ...v, modern: true, scarf: '', pants: ['#4a6a9a', '#7a6248', '#2f3440', '#8a7a5a', '#3a4a6a'][i % 5], jeans: i % 5 !== 3, weave: ['cloth', 'stripe', 'plaid', 'knit', 'cloth', 'plaid', 'stripe'][i % 7], glasses: i % 6 === 2, hat: i % 9 === 4 ? '#3f7fd0' : '', hat2: '#fff6e4', apron: i % 11 === 5 ? '#f2efe6' : '', boots: ['#f2efe6', '#4a2c1c', '#c0303a'][i % 3] }; }
  const r = rng(900 + i), pick = (a) => a[Math.floor(r() * a.length)];
  return { id: 'v' + i, size: 0.92 + r() * 0.16, skin: pick(SKIN), hair: pick(['messy', 'short', 'long', 'swept', 'short']), hairColor: pick(HAIR), eyes: pick(['#4a3020', '#3f7fae', '#4f8a4a']), top: pick(SHIRT), trim: pick(['#e8dcc0', '#f2efe6', '#caa060']), pants: pick(['#4a3a30', '#3a4460', '#5c4a34']), scarf: r() < 0.25 ? pick(SHIRT) : '', strap: r() < 0.3, beard: r() < 0.2 ? pick(HAIR) : '' };
}
// the number over a head: grey-red for nothing, white for most people, gold for the strongest
function numberTag() {
  const g = makeCanvas(256), tex = new T.CanvasTexture(g.canvas); tex.colorSpace = T.SRGBColorSpace;
  const o = new T.Sprite(new T.SpriteMaterial({ map: tex, transparent: true, alphaTest: 0.35, fog: false })); let was = null;
  return { o, set(text) { if (text === was) return; was = text; o.visible = text !== ''; const n = parseFloat(text), c = !Number.isFinite(n) ? '#ff3b4d' : n <= 0 ? '#ff6a5a' : n >= 200 ? '#5ff2ff' : n >= 80 ? '#ffd23f' : '#ffffff'; g.clearRect(0, 0, 256, 256); g.font = `900 ${text.length > 3 ? 100 : 150}px Inter, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.lineWidth = 30; g.strokeStyle = '#14101c'; g.strokeText(text, 128, 132, 236); g.fillStyle = c; g.fillText(text, 128, 132, 236); tex.needsUpdate = true; } };
}
const hero = (key, make) => (heroes[key] ??= buildHero(make()));

const size = { extreme: 4.1, close: 6.3, medium: 10, full: 15.5, wide: 27, epic: 50 };
const aim = { extreme: 4.95, close: 4.7, medium: 3.9, full: 3, wide: 3.6, epic: 9 };

function clear(o) { o.traverse((x) => { if (x.geometry) x.geometry.dispose(); if (x.material && !x.material.userData.shared) x.material.dispose?.(); }); }

async function loadShot(job) {
  const { width: w, height: h } = job;
  if (!R) { R = new T.WebGLRenderer({ canvas: document.querySelector('canvas'), preserveDrawingBuffer: true, powerPreference: 'high-performance' }); R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap; R.toneMapping = T.NoToneMapping; R.outputColorSpace = T.LinearSRGBColorSpace; await document.fonts.load('900 40px Inter'); }
  if (!post || post.w !== w || post.h !== h) { R.setSize(w, h, false); post = new Post(R, w, h); cam.aspect = w / h; }
  if (shot) for (const o of shot.temp) { scene.remove(o); }
  const lightName = job.light ?? INDOORS[job.set] ?? 'day', L = LIGHTS[lightName], dir = new T.Vector3(...(job.set === 'city' && job.spot !== 'roof' && job.spot !== 'edge' ? [Math.sign(L.sun[2][0]) * 0.09, 0.8, 0.9] : L.sun[2])).normalize(); // down the street, or tall buildings keep everyone in shade
  skies[lightName] ??= makeSky(R, lightName);
  const key = job.set + (job.army === false ? '-' : '') + (job.set === 'village' ? lightName : '');
  if (!sets[key]) { let army = null; if (job.set === 'castle' && job.army !== false) { const k = buildHero(design('knight')); hold(k, 'steel'); poseHero(k, 'march', 0, { x: 0, z: 0, ry: 0 }); army = k.root; } sets[key] = buildSet(job.set, dir, army); }
  const set = sets[key];
  scene.background = new T.Color(L.sky[1]); scene.environment = skies[lightName].env; scene.environmentIntensity = L.env; scene.fog = new T.Fog(L.fog[0], L.fog[1], L.fog[2]);
  sun.color.set(L.sun[0]); sun.intensity = L.sun[1]; hemi.color.set(L.hemi[0]); hemi.groundColor.set(L.hemi[1]); hemi.intensity = L.hemi[2]; rim.color.set(L.sun[0]);
  const spot = new T.Vector3(...set.spots[job.spot ?? Object.keys(set.spots)[0]]), actors = [], temp = [set.group, skies[lightName].dome];
  const used = {};
  const place = (key, make, a) => { const n = (used[key] = (used[key] ?? 0) + 1), H = hero(key + '#' + n, make); actors.push({ h: H, a: { x: spot.x + (a.at?.[0] ?? 0), y: spot.y + (a.at?.[1] ?? 0), z: spot.z + (a.at?.[2] ?? 0), ry: ((a.turn ?? 0) * Math.PI) / 180, act: a.act ?? 'idle', expr: a.expr ?? 'neutral', gaze: a.gaze, hold: a.hold, phase: a.phase ?? (hash(key + n) % 100) / 37, move: a.move ?? 1, to: a.to, num: a.num, count: a.count, lifted: (a.at?.[1] ?? 0) !== 0, wind: a.wind, talk: a.talk, swap: [a.swap ?? []].flat(), extra: a.extra }, name: a.who }); if (a.num || a.count) { const g = numberTag(); actors.at(-1).tag = g; temp.push(g.o); } temp.push(H.root); carry(H, held(a.hold, a.says, a.face)); return H; };
  for (const a of job.actors ?? []) hold(place(a.who + ':' + (a.look ?? ''), () => design(a.who, a.look), a), a.weapon);
  if (job.crowd) { // an arc of townspeople around a point, all turned toward it
    const c = job.crowd, r = rng(hash(JSON.stringify(c))), n = c.n ?? 8, step = (((c.to ?? 70) - (c.from ?? -70)) * Math.PI) / 180 / Math.max(n - 1, 1), rows = n >= 9 ? 3 : 2, wide = Math.max(c.radius ?? 9, 5.1 / (rows * step)); // room for swinging arms between neighbours of a row
    for (let i = 0; i < n; i++) { const row = i % rows, k = n > 1 ? i / (n - 1) : 0.5, a = (((c.from ?? -70) + k * ((c.to ?? 70) - (c.from ?? -70)) + (r() - 0.5) * 2) * Math.PI) / 180, q = wide + row * 3.4 + r() * 0.3, x = (c.at?.[0] ?? 0) + Math.sin(a) * q, z = (c.at?.[1] ?? 0) - Math.cos(a) * q; const id = c.guards ? 'knight:' : (job.set in CITY ? 'm' : 'v') + ((c.first ?? 0) + i); hold(place(id + (c.kids ? 'k' : ''), () => (c.guards ? design('knight') : { ...villager((c.first ?? 0) + i, job.set in CITY), ...(c.kids ? { size: 0.6 + (i % 4) * 0.035, apron: '', glasses: false } : {}) }), { num: c.nums ? [c.nums[i % c.nums.length]] : null, at: [x, 0, z], turn: (Math.atan2((c.at?.[0] ?? 0) - x, (c.at?.[1] ?? 0) - z) * 180) / Math.PI, act: c.acts ? c.acts[i % c.acts.length] : c.act, expr: c.exprs ? c.exprs[i % c.exprs.length] : c.expr, phase: r() * 3, extra: true, hold: c.holds ? c.holds[i % c.holds.length] : c.hold, says: c.says ? [c.says[i % c.says.length]].flat() : [] }), c.guards ? 'steel' : null); }
  }
  // people with somewhere to be: they walk along both pavements behind the scene
  const strollers = job.set === 'city' && ['street', 'crossing', undefined].includes(job.spot) ? job.life ?? ({ night: 3, storm: 0 }[lightName] ?? 6) : 0, w0 = rng(job.seed + 5);
  for (let i = 0; i < strollers; i++) { const id = 20 + Math.floor(w0() * 24), s = i % 2 ? 1 : -1, away = i % 4 < 2; place('m' + id, () => villager(id, true), { num: [String(8 + Math.floor(w0() * 50))], at: [s * 14.3 - spot.x, 0.45, (away ? 6 - i * 3 : -27 + i * 3) - w0() * 2 - spot.z], turn: away ? 180 : 0, act: 'walk', expr: ['happy', 'neutral', 'proud', 'sleepy'][i % 4], phase: w0() * 3, move: 0.62 + s * 0.06, extra: true, hold: [null, 'phone', 'basket', null, 'bag', 'balloon', 'mug'][Math.floor(w0() * 7)] }); actors.at(-1).a.lifted = false; }
  if (job.crowd?.deep) { // rows upon rows behind the front of the crowd, drawn as copies that sway
    const c = job.crowd, r = rng(job.seed + 9), from = (c.radius ?? 9) + 11, act = c.acts?.[0] ?? c.act ?? 'idle';
    for (let k = 0; k < 6; k++) { const v = villager(k * 5 + 3, true), h = heroes['deep' + k] ??= buildHero(v), m = []; hold(h, null); carry(h, held(c.holds ? c.holds[k % c.holds.length] : null, c.says ? [c.says[k % c.says.length]].flat() : [])); poseHero(h, act, 0.4 + k * 0.37, { x: 0, y: 0, z: 0, ry: 0, expr: c.expr ?? 'neutral' });
      for (let i = 0; i < c.deep; i++) { const n = i * 6 + k, x = ((n * 0.618) % 1 - 0.5) * (job.set === 'city' ? 17 : 34), z = (c.at?.[1] ?? 0) - from - Math.floor(n / 5) * 3.6 - r(); m.push(new T.Matrix4().compose(new T.Vector3(x, 0, z), new T.Quaternion().setFromAxisAngle(new T.Vector3(0, 1, 0), Math.atan2(-x, -z) * 0.7), new T.Vector3(1, 1, 1).multiplyScalar(0.92 + r() * 0.16))); }
      const g = instances(h.root, m); g.position.copy(spot); g.userData.sway = k; temp.push(g); g.traverse((o) => { o.raycast = () => {}; }); } }
  const fx = (job.fx ?? []).map((f, i) => { const m = makeFx(f, job.seed + i * 31); if (m) { const who = actors.find((q) => q.name === f.on), p = who ? new T.Vector3(who.a.x, who.a.y, who.a.z) : spot.clone(); if (f.at) p.add(new T.Vector3(...f.at)); m.o.position.copy(p); if (who) m.o.rotation.y = who.a.ry; if (f.water && set.water !== undefined) m.o.position.y = set.water + 0.1; m.o.visible = false; temp.push(m.o); } return { ...f, m }; });
  const props = (job.props ?? []).map((p) => { const o = p.kind ? buildThing(p.kind, p) : weapon(p.weapon); if (!p.kind) o.rotation.x = -Math.PI / 2 * (p.down ? -1 : 1); const g = new T.Group(); g.add(o); g.scale.setScalar(p.scale ?? 1); temp.push(g); return { ...p, g }; });
  for (const o of temp) scene.add(o);
  // camera target
  const C = { size: 'medium', move: 'push', yaw: 0, pitch: 6, ...job.cam }, main = C.on ? actors.find((q) => q.name === C.on) : null;
  const pts = main ? [main] : actors.filter((q) => q.name), t = new T.Vector3(); (pts.length ? pts : [{ a: spot }]).forEach((q) => t.add(new T.Vector3(q.a.x, q.a.y ?? 0, q.a.z))); t.divideScalar(Math.max(pts.length, 1));
  t.y += (C.high ?? aim[C.size]) * (main ? main.h.d.size ?? 1 : 1); if (C.shift) t.add(new T.Vector3(...C.shift));
  const reach = Math.min(Math.max((size[C.size] ?? 10) * 1.6, 20), 62); // tight shadow box for tight shots
  Object.assign(sun.shadow.camera, { left: -reach, right: reach, top: reach, bottom: -reach, near: 1, far: 320 }); sun.shadow.camera.updateProjectionMatrix();
  if (pts[0]?.tag && (C.size === 'close' || C.size === 'medium') && C.high === undefined) t.y += (C.size === 'close' ? 1.05 : 1) * (pts[0].h.d.size ?? 1) ** 2; // room for the number
  const centre = t.clone(); if (reach > 40) centre.z -= 22; sun.target.position.copy(centre); sun.position.copy(centre).addScaledVector(dir, 150);
  const view = new T.Vector3(Math.sin((C.yaw * Math.PI) / 180), 0, Math.cos((C.yaw * Math.PI) / 180)); // rim light from behind the subject, on the side away from the sun
  rim.target.position.copy(t); rim.position.copy(t).addScaledVector(view, -30).add(new T.Vector3(dir.x > 0 ? -16 : 16, 18, 0)); rim.intensity = L.sun[1] * 0.42;
  if (C.then) { // where a long take ends
    const N = { size: C.size, yaw: C.yaw, pitch: C.pitch, on: C.on, ...C.then }, who = N.on ? actors.find((q) => q.name === N.on) : null, all = who ? [who] : actors.filter((q) => q.name), p = new T.Vector3(); all.forEach((q) => { const go = (GO[q.a.act] ?? 0) * q.a.move * job.frames / job.fps; p.add(new T.Vector3(q.a.x + (q.a.to?.[0] ?? 0) + Math.sin(q.a.ry) * go, q.a.y + (q.a.to?.[1] ?? 0), q.a.z + (q.a.to?.[2] ?? 0) + Math.cos(q.a.ry) * go)); }); // meets a walker where the walk ends
    if (all.length) p.divideScalar(all.length); else p.copy(spot);
    p.y += (N.high ?? aim[N.size]) * (who ? who.h.d.size ?? 1 : 1); if (who?.tag && ['close', 'medium'].includes(N.size) && N.high === undefined) p.y += (who.h.d.size ?? 1) ** 2; if (N.shift) p.add(new T.Vector3(...N.shift)); N.t = p; N.D = size[N.size] * (N.scale ?? 1) * (N.size === 'close' && who?.tag ? 1.12 : 1); C.then = N;
  }
  scene.updateMatrixWorld(true); // people of a crowd who would stand in a tree, a car or a wall stay away
  for (const o of [...actors]) if (o.a.extra) {
    const { x, y, z } = o.a, s = o.h.d.size ?? 1, near = (u, v, up) => { down.set(new T.Vector3(x, y + up, z), new T.Vector3(u, 0, v).normalize()); down.far = 1.7 * s; down.camera = cam; return down.intersectObject(set.group, true).some((q) => !q.object.isSprite && !q.object.isPoints); };
    const flat = [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]].every(([u, v]) => { down.set(new T.Vector3(x + u, y + 9, z + v), DOWN); down.far = 60; const q = down.intersectObject(set.group, true).find((k) => !k.object.isSprite && !k.object.isPoints); return q && Math.abs(q.point.y - y) < 0.5; });
    const secs = job.frames / job.fps, along = (q, w) => { const d = q.a.act === 'walk' || q.a.act === 'run' ? GO[q.a.act] * q.a.move * w : 0, m = q.a.to ? w / secs : 0; return [q.a.x + Math.sin(q.a.ry) * d + (q.a.to?.[0] ?? 0) * m, q.a.z + Math.cos(q.a.ry) * d + (q.a.to?.[2] ?? 0) * m]; };
    const ends = o.a.act === 'walk' ? [...Array(Math.ceil(secs / 0.2) + 1)].map((_, q) => along(o, q * 0.2)) : [], people = ends.some(([u, w], n) => actors.some((q) => { if (q === o) return false; const [a, b] = along(q, n * 0.2); return Math.hypot(a - u, b - w) < 3.2; }));
    const blocked = ends.some(([u, w]) => { if (Math.abs(w + 40) < 13) return true; /* cars cross here */ down.set(new T.Vector3(u, y + 5, w), DOWN); down.far = 5.6; if ((down.intersectObject(set.group, true).find((q) => !q.object.isSprite && !q.object.isPoints)?.point.y ?? y) > y + 0.4) return true; return [1.1, 2.6].some((up) => [1, -1].some((s2) => { down.set(new T.Vector3(u, y + up, w), new T.Vector3(s2, 0, 0)); down.far = 1.1; return down.intersectObject(set.group, true).length; })); }) || (ends.length && people);
    if (!flat || blocked || [1, 3.2].some((up) => [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, 1], [1, -1], [-1, -1]].some(([u, v]) => near(u, v, up)))) { scene.remove(o.h.root); if (o.tag) scene.remove(o.tag.o); actors.splice(actors.indexOf(o), 1); }
  }
  for (const o of actors) o.floor = undefined;
  const quietStreet = job.set === 'city' && ((job.spot ?? 'street') !== 'street' || [...(job.actors ?? []).map((a) => [a.at?.[2] ?? 0, (a.at?.[2] ?? 0) + (a.to?.[2] ?? 0)]).flat(), job.crowd ? (job.crowd.at?.[1] ?? 0) - (job.crowd.radius ?? 9) - (job.crowd.deep ? 60 : 8) : 0].some((z) => z < -24)); // no cars where people stand
  for (const o of set.traffic ?? []) o.traverse((m) => { m.visible = !quietStreet && lightName !== 'storm'; });
  shot = { eye: t.clone().addScaledVector(view, (size[C.size] ?? 10) * (C.scale ?? 1)), job, then: C.then, L, set, actors, fx, props, spot, temp, main, C, t, dome: skies[lightName].dome, noise: rng(job.seed)() * 90 };
  return true;
}

// the ground under someone who stands or walks: a kerb or a step lifts them instead of cutting their feet off
const down = new T.Raycaster(), DOWN = new T.Vector3(0, -1, 0);
function floorAt(x, y, z) { down.set(new T.Vector3(x, y + 1.6, z), DOWN); down.far = 2.6; down.camera = cam; const h = down.intersectObject(shot.set.group, true).find((q) => q.object.visible && !q.object.isSprite && !q.object.isPoints); return h ? h.point.y : y; }

function gazeOf(one, a, who) { // how far the head turns to look at someone, at the viewer, or up and down
  if (!who) return [0, 0]; if (who === 'up') return [0, -0.45]; if (who === 'down') return [0, 0.4]; if (who === 'left') return [-0.6, 0]; if (who === 'right') return [0.6, 0];
  const s = one.h.d.size ?? 1, o = who === 'cam' ? shot.eye : (() => { const q = shot.actors.find((x) => x.name === who); return new T.Vector3().setFromMatrixPosition(q.h.root.matrixWorld).add(new T.Vector3(0, 4.7 * (q.h.d.size ?? 1), 0)); })(), dx = o.x - a.x, dz = o.z - a.z, dy = o.y - (a.y + 4.7 * s);
  const turn = Math.atan2(Math.sin(Math.atan2(dx, dz) - a.ry), Math.cos(Math.atan2(dx, dz) - a.ry)); return [Math.min(Math.max(turn, -1.05), 1.05), Math.min(Math.max(-Math.atan2(dy, Math.hypot(dx, dz)), -0.55), 0.5)];
}
const ENDS = 6; // frames that a transition takes on each side of a cut
const wave = (t, a, b, c) => Math.sin(t * a) * 0.5 + Math.sin(t * b + 1.7) * 0.32 + Math.sin(t * c + 4.1) * 0.18; // a hand that holds the camera, not a motor

function draw(i, paint = true) {
  const { job, L, set, actors, fx, C, t: T0 } = shot, dur = job.frames / job.fps, t = i / job.fps, k = job.frames > 1 ? i / (job.frames - 1) : 0;
  setWind(t + shot.noise); set.update(t + shot.noise); shot.dome.rotation.y = 0.004 * t;
  for (const one of actors) {
    const { h, a: base } = one;
    let a = base; if (base.to) { const q = base.to[3] ? k : smooth(k); a = Object.assign(Object.create(base), { x: base.x + base.to[0] * q, y: base.y + base.to[1] * q, z: base.z + base.to[2] * q }); for (const n in base) if (!(n in a)) a[n] = base[n]; a = { ...base, x: a.x, y: a.y, z: a.z }; }
    if (!base.lifted && !base.to?.[1]) { const go = (GO[a.act] ?? 0) * a.move * t, want = floorAt(a.x + Math.sin(a.ry) * go, a.y, a.z + Math.cos(a.ry) * go); one.floor = one.floor === undefined ? want : one.floor + (want - one.floor) * 0.35; a = { ...a, y: one.floor }; }
    const f = a.talk ? a.talk[Math.min(i, a.talk.length - 1)] : null, past = a.swap.filter((s) => k >= s.t), acts = past.filter((s) => s.act), faces = past.filter((s) => s.expr), sw = acts.at(-1), before = acts.at(-2)?.act ?? a.act, fc = faces.at(-1); // swap: a change of act or face part-way through
    const act = one.now = sw?.act ?? a.act, far = base.to ? Math.hypot(base.to[0], base.to[2]) * (base.to[3] ? k : smooth(k)) * (h.d.size ? 1 / h.d.size : 1) : 0;
    const stride = (w) => (GO[w] && (far || base.move !== 1) ? Math.min(far / GO[w], t * 1.8) + t * base.move : undefined); // legs turn over with the ground covered, so feet do not slide
    const t1 = (acts.at(-2)?.t ?? 0) * dur, from = sw ? { act: before, t: t - t1, stride: stride(before), w: (t - sw.t * dur) / 0.36 } : null, since = sw ? t - sw.t * dur : t;
    const mark = past.filter((s) => s.gaze).at(-1), gz = mark?.gaze ?? a.gaze, g0 = gazeOf(one, a, a.gaze), g1 = gazeOf(one, a, gz), gw = mark ? smooth((t - mark.t * dur) / 0.4) : 1, gaze = [0, 1].map((n) => g0[n] + (g1[n] - g0[n]) * gw);
    const face = h.face; if (!paint || (a.extra && i % 3 && shot.seen)) h.face = null;
    poseHero(h, act, since, { ...a, expr: fc?.expr ?? a.expr, was: fc ? { expr: faces.at(-2)?.expr ?? a.expr, w: (t - fc.t * dur) / 0.32 } : null, gaze: [gaze[0] * 0.75, gaze[1] * 0.8], look: [gaze[0] * 0.6, gaze[1] * 0.5], talk: f, stride: stride(act), from }); h.face = face;
  }
  shot.seen = true;
  scene.updateMatrixWorld();
  for (const { h, a, tag } of actors) if (tag) { const s = h.d.size ?? 1, q = 1.9 * Math.pow(s, 0.8) * ({ extreme: 0.55, close: 0.72 }[C.size] ?? 1); tag.o.position.setFromMatrixPosition(h.head.matrixWorld); tag.o.position.y += (2.75 + (a.hold === 'umbrella' ? 2.6 : h.d.hat && !h.d.hat2 ? 1.5 : 0)) * s + q * 0.18; tag.o.scale.set(q, q, 1); const n = a.count ? String(Math.round(a.count[0] + (a.count[1] - a.count[0]) * smooth((k - 0.15) / 0.7))) : a.num[Math.min(Math.floor(k * a.num.length), a.num.length - 1)]; tag.set(n); }
  for (const p of shot.props) { const r = smooth((k - (p.t ?? 0)) / (p.over ?? 0.5)); p.g.position.copy(shot.spot).add(new T.Vector3(p.at[0], p.at[1] + (p.rise ?? 0) * r + 0.15 * Math.sin(t * 2.2), p.at[2])); if (p.kind) { p.g.position.y = shot.spot.y + p.at[1]; if (p.to) p.g.position.add(new T.Vector3(...p.to.slice(0, 3)).multiplyScalar(k)); p.g.rotation.set((p.tilt ?? 0) * Math.PI / 180, ((p.turn ?? 0) * Math.PI) / 180, 0); } else p.g.rotation.y = (p.spin ?? 0.8) * t; }
  let flash = 0, lines = 0, shake = C.move === 'shake' ? 0.5 : 0.03; const flashCol = new T.Color('#ffffff'); let bright = 1, tint = null;
  if (['day', 'morning', 'golden'].includes(job.light ?? 'day') && !INDOORS[job.set]) bright = 1 + 0.09 * Math.sin(t * 0.9 + shot.noise); // clouds pass
  for (const f of fx) {
    const u = t - (f.t ?? 0) * dur; if (u < 0 && ['dim', 'flicker', 'alarm', 'lightning'].includes(f.k)) continue;
    if (f.k === 'dim') bright *= 1 - (f.a ?? 0.6) * smooth(u / (f.len ?? 0.8)); // the light goes down and stays down
    else if (f.k === 'flicker') bright *= 1 - 0.5 * smooth(Math.sin(u * 9) * Math.sin(u * 5.3 + 1) * 1.8); // under 3 dips a second: faster strobing can harm light-sensitive viewers
    else if (f.k === 'alarm') { const q = 0.5 + 0.5 * Math.sin(u * 7); tint = [new T.Color(f.color ?? '#ff3040'), q * (f.a ?? 0.7)]; }
    else if (f.k === 'lightning') { const q = Math.max(Math.exp(-u * 9), u > 0.2 ? Math.exp(-(u - 0.2) * 7) * 0.8 : 0); bright *= 1 + 2.4 * q; }
    if (f.m) { f.m.o.visible = u >= 0; if (u >= 0) f.m.tick(u, k); }
    else if (f.k === 'flash' && u >= 0) { flash = Math.max(flash, Math.max(1 - u / (f.len ?? 0.22), 0) * (f.a ?? 1)); if (f.color) flashCol.set(f.color); }
    else if (f.k === 'lines' && u >= 0 && u < (f.len ?? 9)) lines = f.a ?? 0.55;
    else if (f.k === 'shake' && u >= 0) shake = Math.max(shake, (f.a ?? 0.7) * Math.exp(-u * 4.5));
  }
  sun.intensity = L.sun[1] * bright; hemi.intensity = L.hemi[2] * (0.45 + 0.55 * bright); scene.environmentIntensity = L.env * (0.4 + 0.6 * bright); sun.color.set(L.sun[0]); hemi.color.set(L.hemi[0]); if (tint) { sun.color.lerp(tint[0], tint[1]); hemi.color.lerp(tint[0], tint[1]); }
  for (const o of shot.temp) if (o.userData.sway !== undefined) o.position.y = shot.spot.y + Math.abs(Math.sin(t * 4.2 + o.userData.sway * 1.1)) * (['cheer', 'picket', 'pump'].includes(job.crowd.acts?.[0] ?? job.crowd.act) ? 0.4 : 0.05);
  // camera path: every move keeps going for the whole shot, and already moves in its first frame
  let D = (size[C.size] ?? 10) * (C.scale ?? 1) * (C.size === 'close' && shot.main?.tag ? 1.12 : 1), yaw = C.yaw, pitch = C.pitch, side = 0, rise = 0; const e = smooth(k), g = C.amount ?? 1;
  if (C.move === 'push') D *= 1.1 - 0.24 * k * g; else if (C.move === 'pull') D *= 0.86 + 0.3 * k * g; else if (C.move === 'orbit') { yaw += (k - 0.5) * 38 * g; D *= 1.03 - 0.06 * k; }
  else if (C.move === 'crane') { pitch += (1 - e) * 24 * g - 4; D *= 1.12 - 0.16 * e; } else if (C.move === 'rise') { pitch += e * 20 * g - 6; D *= 0.95 + 0.2 * e; } else if (C.move === 'dolly') side = (k - 0.5) * D * 0.34 * g;
  else if (C.move === 'crash') D *= 1.55 - 0.72 * smooth(t / 0.26) - 0.05 * k; else D *= 1.06 - 0.12 * k;
  D *= 1 + 0.035 * Math.exp(-t * 3.2);
  const n = (q) => Math.sin(t * 23.1 + q) * 0.5 + Math.sin(t * 37.7 + q * 2.3) * 0.5, slow = (q) => wave(t + q * 3.1 + shot.noise, 1.1, 2.3, 4.7);
  const target = T0.clone(); if (shot.then) { // one long take: the camera travels from this framing to the next one
    const N = shot.then, w = 0.82 * smooth((k - (N.at ?? 0.15)) / (1 - (N.at ?? 0.15) - 0.08)) + 0.18 * k; target.lerp(N.t, w); D += (N.D - D) * w; yaw += (N.yaw - yaw) * w; pitch += (N.pitch - pitch) * w; side *= 1 - w; }
  const lv = job.leave && i >= job.frames - ENDS ? (i - job.frames + ENDS + 1) / ENDS : 0, en = job.enter && i < ENDS ? 1 - i / ENDS : 0, T1 = lv ? job.leave : en ? job.enter : '', pass = lv || en, way = lv ? 1 : -1; shot.passing = pass > 0.3;
  if (T1 === 'whip') yaw -= way * pass * pass * 34; const lens = T1 === 'zoom' ? (lv ? 1 - 0.42 * pass * pass : 1 + 0.4 * pass * pass) : 1; // the lens moves, not the camera, which might stand against a wall
  if (C.follow && shot.main?.a.to) { const q = shot.main.a.to, u = q[3] ? k : smooth(k); target.add(new T.Vector3(q[0] * u, q[1] * u, q[2] * u)); } const a = (yaw * Math.PI) / 180, b = (pitch * Math.PI) / 180, hand = 0.016 * Math.min(D, 26); target.y += rise; target.x += Math.cos(a) * side; target.z -= Math.sin(a) * side;
  cam.position.set(target.x + Math.sin(a) * Math.cos(b) * D, Math.max(target.y + Math.sin(b) * D, (set.water ?? 0) + 0.7), target.z + Math.cos(a) * Math.cos(b) * D);
  const jolt = shake > 0.03 ? shake : 0; cam.position.add(new T.Vector3((n(1) * jolt + slow(1) * hand) * Math.cos(a), n(5) * jolt + slow(4) * hand, -(n(1) * jolt + slow(1) * hand) * Math.sin(a))); target.x += slow(7) * hand * 0.4; target.y += slow(9) * hand * 0.4;
  cam.fov = (C.fov ?? 44) * lens; cam.updateProjectionMatrix(); cam.lookAt(target); cam.rotateZ(((C.roll ?? 0) * Math.PI) / 180 + n(9) * jolt * 0.014 + slow(11) * 0.008);
  // lift the picture so faces sit above the captions
  cam.setViewOffset(post.w, post.h, 0, post.h * (C.lift ?? 0.05), post.w, post.h);
  cam.updateMatrixWorld();
  for (const { tag, h } of actors) if (tag?.o.visible) { // a number never leaves the picture while its owner is in it
    const p = tag.o.position, r = tag.o.scale.x * 0.36, face = new T.Vector3().setFromMatrixPosition(h.head.matrixWorld), n = face.clone().project(cam); if (n.z > 1 || Math.abs(n.x) > 1 || Math.abs(n.y) > 1) continue;
    const far = -p.clone().applyMatrix4(cam.matrixWorldInverse).z, tall = Math.tan((cam.fov * Math.PI) / 360) * far, q = p.clone().project(cam), up = Math.min(0.93 - r / tall - q.y, 0), room = 0.95 - r / (tall * cam.aspect), over = Math.min(Math.max(q.x, -room), room) - q.x;
    p.addScaledVector(new T.Vector3(0, 1, 0).applyQuaternion(cam.quaternion), up * tall).addScaledVector(new T.Vector3(1, 0, 0).applyQuaternion(cam.quaternion), over * tall * cam.aspect);
    if (up || over) { const near = Math.max(far - 1.6 * (h.d.size ?? 1), far * 0.5) / far; p.sub(cam.position).multiplyScalar(near).add(cam.position); tag.o.scale.multiplyScalar(near); } // pushed down onto the hair: stand in front of it
  }
  scene.updateMatrixWorld(); if (!paint) return; R.setRenderTarget(null);
  post.render(scene, cam, { focus: D, blur: C.blur ?? (C.size === 'epic' || C.size === 'wide' ? 0.0035 : 0.0085), exposure: L.exp * (job.exposure ?? 1), flash: Math.min(flash, 1), flashCol, lines, time: t, whip: T1 === 'whip' ? pass * 0.16 : 0, zoomy: T1 === 'zoom' ? pass * 0.3 : 0, wipe: T1 === 'wipe' ? pass * way : 0, fade: T1 === 'dark' ? pass : 0, glow: T1 === 'glow' ? pass : 0 });
}
async function shoot(i, q = 0.95) { draw(i); const c = R.domElement, b = await new Promise((ok) => c.toBlob(ok, 'image/jpeg', q)); await fetch('/frame', { method: 'POST', body: b }); }
// every frame of the shot, without drawing it: what is wrong and from which frame to which
async function check(job) { await loadShot(job); const c = checker(shot, cam); for (let i = 0; i < job.frames; i++) { draw(i, false); c.look(i); } return c.result(); }
window.stage = { loadShot, shoot, check, words: { sets: SETS, lights: Object.keys(LIGHTS), acts: ACTIONS, exprs: EXPRESSIONS, fx: FX, things: THINGS, holds: HOLDS, trans: ['whip', 'zoom', 'wipe', 'glow', 'dark'], sizes: Object.keys(size), cast } };
