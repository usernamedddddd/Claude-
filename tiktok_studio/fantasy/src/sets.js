// Reusable sets, light presets, sky and water. Each set: {group, spots, update(t)}; actors stand at a spot.
import * as T from 'three';
import { Water } from 'three/addons/objects/Water.js';
import { mat, Batch, rbox, rng, instances, place, textures } from './kit.js';
import { emblem } from './hero.js';
import { CITY_SETS } from './city.js';
import { ROOMS } from './dress.js';

const PI = Math.PI;

// ---------- light presets ----------
// sun: colour, strength, direction. sky: zenith, horizon, cloud light, cloud shade, cover
export const LIGHTS = {
  day: { sun: ['#fff0d2', 3.6, [0.55, 0.85, 0.6]], hemi: ['#bfe2ff', '#8a9a68', 0.75], sky: ['#1668dc', '#a8dcff', '#ffffff', '#a4bcdf', 0.5], fog: ['#b4dcfa', 110, 760], exp: 1.16, env: 0.55 },
  morning: { sun: ['#ffdca4', 3.5, [-0.75, 0.55, 0.55]], hemi: ['#cfe0ff', '#92986e', 0.72], sky: ['#3a86dc', '#ffe6c4', '#fff6e6', '#c0b8cc', 0.52], fog: ['#f0e2d0', 80, 560], exp: 1.14, env: 0.55 },
  golden: { sun: ['#ffd2a2', 3.6, [-0.8, 0.36, 0.25]], hemi: ['#d8c8d8', '#7a6a6c', 0.8], sky: ['#3d5fae', '#ffb676', '#ffdcae', '#a8668a', 0.56], fog: ['#efc0a4', 80, 620], exp: 1.12, env: 0.5 },
  storm: { sun: ['#d6c8ff', 2.5, [0.5, 0.7, 0.55]], hemi: ['#8894d0', '#463f58', 0.6], sky: ['#1c2350', '#8f78b4', '#a79cce', '#2b2a50', 0.72], fog: ['#7d72a4', 50, 420], exp: 1.2, env: 0.45 },
  night: { sun: ['#b9ceff', 2.6, [-0.45, 0.8, 0.5]], hemi: ['#7f98dc', '#3a4468', 0.95], sky: ['#070d2c', '#2c4684', '#5a72ac', '#141c42', 0.42, 1], fog: ['#263c70', 45, 420], exp: 1.4, env: 0.45 },
  cave: { sun: ['#e4f0ff', 2.3, [0.35, 0.8, 0.75]], hemi: ['#5a86a8', '#2a2438', 0.75], sky: ['#02040a', '#0a1a28', '#000000', '#000000', 0], fog: ['#0a1c2a', 18, 120], exp: 1.2, env: 0.35 },
  vault: { sun: ['#fff0dc', 2.2, [0.3, 0.8, 0.8]], hemi: ['#a890d8', '#3a2c48', 0.8], sky: ['#080614', '#1a1230', '#000000', '#000000', 0], fog: ['#1a1230', 30, 150], exp: 1.2, env: 0.4 },
  home: { sun: ['#fff0d4', 2.2, [0.45, 0.8, 0.8]], hemi: ['#ffe6d8', '#8a6a60', 0.62], sky: ['#a89088', '#d8c0a8', '#000000', '#000000', 0], fog: ['#f0d8b0', 80, 400], exp: 0.96, env: 0.4 },
  evening: { sun: ['#ffc890', 2.1, [-0.6, 0.6, 0.7]], hemi: ['#d8c0d0', '#8a6468', 1.0], sky: ['#3a2a4a', '#c87a5a', '#000000', '#000000', 0], fog: ['#7a4a50', 60, 300], exp: 1.12, env: 0.35 },
  under: { sun: ['#ffe2b8', 2.4, [-0.4, 0.8, 0.8]], hemi: ['#e0b890', '#6a5048', 1.0], sky: ['#0a0806', '#2a1c18', '#000000', '#000000', 0], fog: ['#2a1c18', 34, 170], exp: 1.2, env: 0.4 },
};

// ---------- sky, painted once per preset into an equirect map ----------
const SKY = `varying vec2 vUv; uniform vec3 zen, hor, lit, shade, sunCol, sunDir; uniform float cover, stars;
float h3(vec3 p){ p=fract(p*.3183099+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float n3(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.-2.*f);
 return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }
float puff(vec3 d){ vec3 p=d*vec3(3.1,6.6,3.1)+7.3; float s=0.,a=.5; for(int i=0;i<7;i++){ float n=n3(p); s+=a*(i>1?1.-abs(2.*n-1.)*.9:n*1.15); p=p*2.07+3.1; a*=.5; }
 return smoothstep(.98-cover*.72,1.16-cover*.72,s+.10*smoothstep(.55,.05,d.y))*smoothstep(-.02,.07,d.y); }
void main(){ float ph=vUv.x*6.2831853, th=(1.-vUv.y)*3.14159265; vec3 d=vec3(-cos(ph)*sin(th),cos(th),sin(ph)*sin(th));
 float y=max(d.y,0.); vec3 c=mix(hor,zen,pow(smoothstep(0.,.72,y),.62)); float s=max(dot(d,sunDir),0.);
 c+=sunCol*(pow(s,900.)*7.+pow(s,60.)*.42+pow(s,7.)*.16);
 if(stars>0.){ vec3 q=d*170.; float r=h3(floor(q)); c+=vec3(.8,.9,1.)*step(.9965,r)*smoothstep(.5,.05,length(fract(q)-.5))*3.; }
 if(cover>0.){ float k=puff(d); if(k>.002){ float o=0.; for(int i=1;i<4;i++) o+=puff(normalize(d+(sunDir+vec3(0,.5,0))*.045*float(i))); 
  vec3 cl=mix(lit*1.28,shade,smoothstep(.1,2.7,o)); cl+=sunCol*pow(s,10.)*.35; c=mix(c,mix(cl,hor,smoothstep(.2,.0,d.y)*.55),k); } }
 gl_FragColor=vec4(c,1.); }`;
const lin = (c) => new T.Color(c);
export function makeSky(renderer, name) {
  const L = LIGHTS[name], rt = new T.WebGLRenderTarget(2048, 1024, { type: T.HalfFloatType, generateMipmaps: false });
  const u = { zen: { value: lin(L.sky[0]) }, hor: { value: lin(L.sky[1]) }, lit: { value: lin(L.sky[2]) }, shade: { value: lin(L.sky[3]) }, cover: { value: L.sky[4] }, stars: { value: L.sky[5] ?? 0 }, sunCol: { value: lin(L.sun[0]) }, sunDir: { value: new T.Vector3(...L.sun[2]).normalize() } };
  const q = new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ uniforms: u, depthTest: false, vertexShader: 'varying vec2 vUv; void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: SKY }));
  const sc = new T.Scene(); sc.add(q);
  renderer.setRenderTarget(rt); renderer.render(sc, new T.Camera()); renderer.setRenderTarget(null);
  const pm = new T.PMREMGenerator(renderer);
  rt.texture.mapping = T.EquirectangularReflectionMapping;
  const env = pm.fromEquirectangular(rt.texture).texture;
  rt.texture.mapping = T.UVMapping;
  const dome = new T.Mesh(new T.SphereGeometry(800, 48, 24), new T.MeshBasicMaterial({ map: rt.texture, side: T.BackSide, fog: false, depthWrite: false }));
  dome.renderOrder = -10;
  return { dome, env, L };
}

// ---------- shared pieces ----------
const wood = () => mat('planks', '#b98552'), timber = () => mat('beam', '#5a3820'), stone = () => mat('bricks', '#b9b6b2');
const lamp = () => mat('glow', '#ffc062', { emissiveIntensity: 2.2 });

function cottage(b, pos, ry, r, roofColor, w = 13, d = 11) {
  b.at(pos, ry);
  const h = 8, wall = mat('plaster', '#f8efdf'), roof = mat('tiles', roofColor), t = timber();
  b.box(w + 0.8, 1.6, d + 0.8, stone(), [0, 0.8, 0]); b.box(w, h, d, wall, [0, h / 2 + 1, 0]);
  const up = 5.4 + r() * 1.4, y0 = h + 1, gs = new T.Shape([[-w / 2, 0], [w / 2, 0], [0, up]].map((p) => new T.Vector2(...p)));
  b.add(new T.ExtrudeGeometry(gs, { depth: d, bevelEnabled: false }), wall, [0, y0, -d / 2]);
  const sl = Math.hypot(w / 2 + 1.5, up * (1 + 3 / w)), a = Math.atan2(up, w / 2);
  for (const s of [-1, 1]) { b.box(0.55, sl, d + 2.6, roof, [s * (w / 4 + 0.62), y0 + up / 2 - 0.32, 0], [0, 0, s * (PI / 2 - a)], 0.12); }
  b.box(1, 0.8, d + 2.9, t, [0, y0 + up + 0.26, 0], [0, 0, PI / 4], 0.1);
  for (const z of [d / 2 + 0.14, -d / 2 - 0.14]) { // half timbering
    for (const x of [-w / 2, -w / 6, w / 6, w / 2]) b.box(0.62, h, 0.42, t, [x, h / 2 + 1, z]);
    for (const y of [1.4, 5, h + 1]) b.box(w + 0.6, 0.6, 0.46, t, [0, y, z]);
    for (const s of [-1, 1]) { b.box(0.5, Math.hypot(w / 2, up), 0.44, t, [s * w / 4, y0 + up / 2, z], [0, 0, s * (PI / 2 - a)]); b.box(0.46, 4.4, 0.4, t, [s * w / 3, 7, z], [0, 0, s * 0.72]); }
    b.box(0.5, up, 0.42, t, [0, y0 + up / 2, z]);
  }
  for (const x of [-w / 2 - 0.14, w / 2 + 0.14]) { for (const z of [-d / 2, 0, d / 2]) b.box(0.42, h, 0.62, t, [x, h / 2 + 1, z]); for (const y of [1.4, 5, h + 1]) b.box(0.46, 0.6, d + 0.6, t, [x, y, 0]); }
  const front = d / 2 + 0.2; // door and windows
  b.box(2.7, 4.5, 0.4, mat('planks', '#8a5a34'), [0, 3.1, front], undefined, 0.15); b.box(3.4, 0.5, 0.7, t, [0, 5.5, front]); b.add(new T.SphereGeometry(0.17, 8, 6), mat('metal', '#e8b23c'), [0.9, 3, front + 0.3]);
  for (const x of [-w / 3, w / 3]) { b.box(2.2, 2.3, 0.3, lamp(), [x, 6.9 - 3.1, front - 0.02]); b.box(2.6, 0.34, 0.6, t, [x, 5, front]); b.box(2.8, 0.36, 0.9, t, [x, 2.6, front + 0.1]); b.box(0.2, 2.3, 0.44, t, [x, 3.8, front]); b.box(2.2, 0.2, 0.44, t, [x, 3.8, front]); for (let i = 0; i < 6; i++) b.add(new T.IcosahedronGeometry(0.34 + r() * 0.16, 1), mat('leaves', ['#ff6d7c', '#ffd14d', '#6fbf4e', '#ff9ad0'][i % 4]), [x - 1.1 + i * 0.44, 3, front + 0.4]); }
  b.box(2, 2.1, 0.3, lamp(), [0, h + 3, front - 0.02]); b.box(2.4, 0.3, 0.6, t, [0, h + 4.1, front]); b.box(0.2, 2.1, 0.44, t, [0, h + 3, front]);
  b.box(1.9, 5, 1.9, stone(), [w / 4, y0 + up - 0.2, -d / 4]); b.box(2.3, 0.5, 2.3, stone(), [w / 4, y0 + up + 2.4, -d / 4]);
}
function clockTower(b, pos, s = 1) {
  b.at(pos, 0.35, s);
  const roof = mat('tiles', '#2f62c4'), st = stone();
  b.box(13, 4, 13, st, [0, 2, 0]); b.box(10, 40, 10, st, [0, 20, 0]); b.box(11.6, 1.2, 11.6, mat('bricks', '#8f8c88'), [0, 27, 0]); b.box(12, 1.6, 12, mat('bricks', '#8f8c88'), [0, 40, 0]);
  for (const [x, z] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { b.box(1.8, 40, 1.8, mat('bricks', '#a09c96'), [x * 4.8, 20, z * 4.8]); b.add(new T.ConeGeometry(1.5, 6, 8), roof, [x * 5, 43.5, z * 5]); }
  b.add(new T.CylinderGeometry(0.3, 8.2, 19, 4, 6), roof, [0, 50, 0], [0, PI / 4, 0]); b.add(new T.SphereGeometry(0.8, 10, 8), mat('metal', '#f2b632'), [0, 60, 0]);
  for (let k = 0; k < 4; k++) {
    const a = (k * PI) / 2, f = (x, y, z) => [Math.cos(a) * x + Math.sin(a) * z, y, -Math.sin(a) * x + Math.cos(a) * z];
    b.add(new T.CylinderGeometry(3.7, 3.7, 0.5, 32), mat('metal', '#d8a236', { roughness: 0.4 }), f(0, 33.5, 5.1), k % 2 ? [0, 0, PI / 2] : [PI / 2, 0, 0]);
    b.box(k % 2 ? 0.3 : 5.8, 5.8, k % 2 ? 5.8 : 0.3, mat('plaster', '#fff8e4'), f(0, 33.5, 5.28), undefined, 0.1);
    b.box(k % 2 ? 0.2 : 0.42, 2.6, k % 2 ? 0.42 : 0.2, mat('skin', '#20242e'), f(0, 34.6, 5.5)); b.box(k % 2 ? 0.2 : 1.9, 0.42, k % 2 ? 1.9 : 0.2, mat('skin', '#20242e'), f(0.8, 33.5, 5.5));
    b.box(k % 2 ? 0.3 : 1.8, 4, k % 2 ? 1.8 : 0.3, lamp(), f(0, 18, 5));
  }
}
function tree(b, pos, r, s = 1) {
  b.at(pos, r() * 6, s * (0.85 + r() * 0.4));
  b.add(new T.CylinderGeometry(0.7, 1.15, 8, 8), mat('beam', '#7a5230'), [0, 4, 0]);
  for (const [a, l] of [[0.7, 3.4], [-0.8, 3]]) b.add(new T.CylinderGeometry(0.3, 0.5, l, 6), mat('beam', '#7a5230'), [Math.sign(a) * 1.1, 6.4, 0], [0, 0, -a]);
  const tint = ['#5fae3c', '#74c04a', '#4b9a38'][Math.floor(r() * 3)];
  for (const [x, y, z, w] of [[0, 11, 0, 6.6], [-3, 9, 0.6, 4.6], [3, 9.4, -0.5, 4.9], [0.5, 9, 3, 4.5], [-0.6, 9.3, -3, 4.5], [0.3, 14, 0.2, 4.4]]) b.add(rbox(w, w * 0.82, w, w * 0.24), mat('leaves', tint), [x, y, z], [r() * 0.3, r() * 1.5, r() * 0.3]);
}
function boulder(b, pos, s, r, color = '#a8a7a4') {
  const g = new T.IcosahedronGeometry(1, 3), p = g.attributes.position, k = r() * 9;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), f = 0.86 + 0.16 * Math.sin(x * 2.6 + k) * Math.cos(z * 3.1 + k) + 0.09 * Math.sin(y * 6 + k); p.setXYZ(i, x * f, Math.max(y * f * 0.82, -0.3), z * f); }
  g.computeVertexNormals(); b.at([0, 0, 0]).add(g, mat('rock', color), pos, [0, r() * 6, 0], s);
}
function fence(b, x0, z0, x1, z1) {
  b.at([0, 0, 0]); const n = Math.max(1, Math.round(Math.hypot(x1 - x0, z1 - z0) / 4)), a = Math.atan2(-(z1 - z0), x1 - x0), len = Math.hypot(x1 - x0, z1 - z0);
  for (let i = 0; i <= n; i++) b.box(0.5, 3.4, 0.5, timber(), [x0 + ((x1 - x0) * i) / n, 1.7, z0 + ((z1 - z0) * i) / n], undefined, 0.1);
  for (const y of [1.3, 2.6]) b.box(len, 0.4, 0.26, mat('planks', '#a87848'), [(x0 + x1) / 2, y, (z0 + z1) / 2], [0, a, 0]);
}
function bunting(b, p, q, sag = 3) { // festival flags on a rope
  b.at([0, 0, 0]); const n = Math.round(Math.hypot(q[0] - p[0], q[2] - p[2]) / 1.5), cols = ['#e8413c', '#ffc53a', '#3a8fe8', '#4fb84a', '#f07ad0'], ry = Math.atan2(-(q[2] - p[2]), q[0] - p[0]);
  const at = (k) => [p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k - sag * 4 * k * (1 - k), p[2] + (q[2] - p[2]) * k];
  for (let i = 0; i < n; i++) {
    const a = at(i / n), c = at((i + 1) / n), m = a.map((v, j) => (v + c[j]) / 2);
    b.box(Math.hypot(...a.map((v, j) => v - c[j])), 0.09, 0.09, timber(), m, [0, ry, Math.asin((c[1] - a[1]) / Math.hypot(...a.map((v, j) => v - c[j])))]);
    const g = new T.ExtrudeGeometry(new T.Shape([[-0.55, 0], [0.55, 0], [0, -1.4]].map((v) => new T.Vector2(...v))), { depth: 0.05, bevelEnabled: false });
    b.add(g, mat('cloth', cols[i % 5]), m, [Math.sin(i * 2.1) * 0.25, ry, 0]);
  }
}
function lantern(b, x, z, h = 6.5) { b.at([0, 0, 0]); b.box(0.4, h, 0.4, timber(), [x, h / 2, z]); b.box(1.5, 0.28, 0.28, timber(), [x + 0.6, h - 0.2, z]); b.box(0.62, 0.86, 0.62, lamp(), [x + 1.1, h - 1, z]); b.add(new T.ConeGeometry(0.62, 0.5, 4), mat('metal', '#3a3a44'), [x + 1.1, h - 0.36, z], [0, PI / 4, 0]); }

function mountains(seed, rad = 420, high = 150, arc = [0, PI * 2]) { // ridged range, snow above a wandering line
  const nx = 420, ny = 26, g = new T.PlaneGeometry(1, 1, nx, ny), p = g.attributes.position, col = new Float32Array(p.count * 3), r = rng(seed), ph = [...Array(12)].map(() => r() * 40);
  const ridge = (a) => { let s = 0, w = 1, f = 5; for (let i = 0; i < 6; i++) { s += w * (1 - Math.abs(Math.sin(a * f + ph[i] + Math.sin(a * f * 0.7 + ph[i + 6]) * 0.7))); w *= 0.5; f *= 2.1; } return s / 1.95; };
  const snow = new T.Color('#f4f9ff'), rock = new T.Color('#6f82a4'), low = new T.Color('#64906c'), c = new T.Color();
  for (let i = 0; i < p.count; i++) {
    const a = arc[0] + (p.getX(i) + 0.5) * (arc[1] - arc[0]), v = p.getY(i) + 0.5, peak = (0.34 + 0.66 * Math.pow(ridge(a), 1.5)) * high;
    const crag = Math.sin(a * 190 + v * 21) * 0.5 + Math.sin(a * 83 - v * 33) * 0.5, y = peak * v - 4, R = rad + v * 95 + crag * 6 * v * (1.4 - v);
    p.setXYZ(i, Math.sin(a) * R, y, -Math.cos(a) * R);
    const line = 0.42 + 0.1 * Math.sin(a * 60) + crag * 0.07; c.copy(low).lerp(rock, T.MathUtils.smoothstep(y / high, 0.05, 0.22)).lerp(snow, T.MathUtils.smoothstep(y / high, line - 0.08, line)); c.toArray(col, i * 3);
  }
  g.setAttribute('color', new T.BufferAttribute(col, 3)); g.computeVertexNormals();
  return new T.Mesh(g, new T.MeshStandardMaterial({ vertexColors: true, roughness: 0.95, side: T.DoubleSide, flatShading: true, envMapIntensity: 0.5 }));
}
const wind = { value: 0 };
function meadowGrass(n, r, ok, color = '#6fc046') { // instanced blades that sway
  const g = new T.ConeGeometry(0.13, 1, 3, 2); g.translate(0, 0.5, 0);
  const m = new T.MeshStandardMaterial({ color: '#fff', roughness: 0.9, side: T.DoubleSide });
  m.onBeforeCompile = (s) => { s.uniforms.wind = wind; s.vertexShader = 'uniform float wind;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n float w0=instanceMatrix[3][0]*.35+instanceMatrix[3][2]*.22; transformed.x+=position.y*position.y*(.22*sin(wind*2.4+w0)+.12);'); };
  const x = new T.InstancedMesh(g, m, n), c = new T.Color(), base = new T.Color(color);
  for (let i = 0; i < n; i++) { let q; do q = [(r() - 0.5) * 150, 0, (r() - 0.5) * 150]; while (!ok(q[0], q[2])); x.setMatrixAt(i, place(q, [(r() - 0.5) * 0.5, r() * 6, (r() - 0.5) * 0.5], [1 + r(), 0.6 + r() * 1, 1 + r()])); x.setColorAt(i, c.copy(base).offsetHSL((r() - 0.5) * 0.05, 0, (r() - 0.5) * 0.12)); }
  x.receiveShadow = true; x.frustumCulled = false;
  return x;
}
function flowers(b, n, r, ok) { b.at([0, 0, 0]); for (let i = 0; i < n; i++) { let x, z; do { x = (r() - 0.5) * 90; z = (r() - 0.5) * 90; } while (!ok(x, z)); b.box(0.09, 1, 0.09, mat('skin', '#4f9a38'), [x, 0.5, z]); b.add(new T.IcosahedronGeometry(0.27, 0), mat('skin', ['#ffffff', '#ffd84a', '#ff7f9c', '#b18cff'][i % 4]), [x, 1.05, z]); } }
const flat = (w, d, material, y = 0) => { const g = new T.PlaneGeometry(w, d, 1, 1); g.rotateX(-PI / 2); g.setAttribute('uv', new T.Float32BufferAttribute([0, d, w, d, 0, 0, w, 0].map((v) => v / material.userData.tile), 2)); const m = new T.Mesh(g, material); m.position.y = y; m.receiveShadow = true; return m; };

function banner(b, pos, ry, w, h, color, icon, group) {
  b.at(pos, ry); b.box(w + 0.8, 0.4, 0.4, mat('metal', '#e8b23c'), [0, 0, 0]);
  const g = new T.PlaneGeometry(w, h, 10, 14), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) { p.setZ(i, Math.sin(p.getX(i) * 2.4) * 0.16); if (p.getY(i) < -h / 2 + 0.01) p.setY(i, p.getY(i) + Math.abs(p.getX(i)) * -0.5 + w * 0.25); }
  g.translate(0, -h / 2, 0.1); g.computeVertexNormals();
  b.add(g, mat('cloth', color, { side: T.DoubleSide }));
  const e = new T.Mesh(new T.PlaneGeometry(w * 0.72, w * 0.72), new T.MeshStandardMaterial({ map: emblem(icon, '#f7c548'), transparent: true, roughness: 0.4, metalness: 0.3 }));
  e.applyMatrix4(b.base.clone().multiply(place([0, -h * 0.42, 0.42]))); group.add(e);
}

function lakeWater(w, d, sunDir) {
  const n = textures('rock').normalMap.clone(); n.needsUpdate = true;
  const wt = new Water(new T.PlaneGeometry(w, d), { textureWidth: 512, textureHeight: 512, waterNormals: ripples(), sunDirection: sunDir, sunColor: '#fff2d8', waterColor: '#0b8f9e', distortionScale: 1.9, fog: true });
  wt.material.uniforms.size.value = 3.2;
  // turquoise body colour under the mirror image, instead of the stock near-black ocean
  wt.material.fragmentShader = wt.material.fragmentShader.replace('vec3 albedo = mix(', 'reflectance = clamp( reflectance * 0.75 + 0.05, 0.0, 0.72 ); scatter = waterColor * ( 0.75 + 0.45 * surfaceNormal.x + 0.55 * surfaceNormal.z ) * mix( 0.62, 1.0, getShadowMask() );\n vec3 albedo = mix(');
  wt.rotation.x = -PI / 2; wt.userData.water = true;
  return wt;
}
let ripTex;
function ripples() { // a tileable water normal map from summed waves
  if (ripTex) return ripTex;
  const n = 256, d = new Uint8Array(n * n * 4), r = rng(5), w = [...Array(34)].map(() => { const k = 1 + Math.floor(r() * 11), l = Math.floor((r() - 0.5) * 22); return [k, l, r() * 6.28, 1 / (2 + Math.hypot(k, l))]; });
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { let a = 0, b = 0; for (const [k, l, p, s] of w) { const c = Math.cos(((x * k + y * l) / n) * 6.2832 + p) * s; a += c * k; b += c * l; } const i = (y * n + x) * 4, q = Math.hypot(a * 0.2, b * 0.2, 1); d[i] = (a * 0.2 / q) * 127 + 128; d[i + 1] = (b * 0.2 / q) * 127 + 128; d[i + 2] = 127 / q + 128; d[i + 3] = 255; }
  ripTex = new T.DataTexture(d, n, n); Object.assign(ripTex, { wrapS: T.RepeatWrapping, wrapT: T.RepeatWrapping, minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter, generateMipmaps: true, needsUpdate: true });
  return ripTex;
}

// ---------- the sets ----------
function village(sunDir) { // y = 0 is the dock and the bank; the lake lies 1.6 below
  const g = new T.Group(), b = new Batch(), r = rng(11), pl = wood();
  for (let i = 0; i < 26; i++) b.box(1.02, 0.42, 9.6, mat('beam', ['#c08d5a', '#a97646', '#cb9b66', '#93663c'][i % 4]), [(r() - 0.5) * 0.4, -0.21, 8.4 - i * 1.08], [0, PI / 2 + (r() - 0.5) * 0.02, 0], 0.09);
  for (const x of [-4.6, 4.6]) { b.box(0.7, 0.6, 28, timber(), [x, -0.5, -5]); for (let z = 6; z > -20; z -= 6.2) { b.add(new T.CylinderGeometry(0.5, 0.56, 7.6, 10), timber(), [x, -1.4, z]); b.add(new T.TorusGeometry(0.56, 0.12, 6, 14), mat('cloth', '#e6d3a4'), [x, 1.6, z], [PI / 2, 0, 0]); b.add(new T.CylinderGeometry(0.62, 0.62, 0.3, 10), timber(), [x, 2.5, z]); } }
  // banks: the near shore behind the camera, the village bank on the left, woods on the right
  const bank = (x, z, w, d) => { const gm = flat(w, d, mat('grass', '#86cc52'), -0.02); gm.position.x = x; gm.position.z = z; g.add(gm); };
  bank(0, 58, 260, 100); bank(-74, -45, 100, 106); bank(80, -45, 90, 106);
  for (let i = 0; i < 74; i++) { const k = i / 74; const [x, z] = k < 0.3 ? [-24 - r() * 2, 8 - k * 340] : k < 0.6 ? [35 + r() * 2, 8 - (k - 0.3) * 340] : [-25 + (k - 0.6) * 152, 8 + r()]; if (Math.abs(x) > 6 || z < 5) boulder(b, [x, -1.1, z], 1.5 + r() * 1.5, r, '#b0a99c'); }
  b.at([0, 0, 0]); const path = flat(30, 70, mat('cobble', '#cdbfa6'), 0.03); path.position.z = 43; g.add(path);
  const roofs = ['#c8583a', '#5a6c86', '#2f66b8', '#c8583a', '#7a4a9a', '#3f7f8a'];
  [[-35, -4], [-38, -21], [-35, -56], [-52, -36], [-54, -10]].forEach(([x, z], i) => cottage(b, [x, 0, z], PI / 2 + (r() - 0.5) * 0.3, r, roofs[i]));
  [[-25, 26, PI / 2], [-26, 44, PI / 2], [25, 26, -PI / 2], [26, 45, -PI / 2], [-12, 72, PI], [12, 74, PI], [30, 66, -2.4], [-30, 64, 2.4]].forEach(([x, z, a], i) => cottage(b, [x, 0, z], a, r, roofs[(i + 1) % 6]));
  clockTower(b, [-32, 0, -76], 1); clockTower(b, [0, 0, 98], 0.8);
  for (let i = 0; i < 26; i++) tree(b, [40 + r() * 60, 0, 2 - r() * 92], r, 1 + r() * 0.4);
  for (let i = 0; i < 18; i++) tree(b, [-62 - r() * 40, 0, 2 - r() * 92], r, 1);
  for (let i = 0; i < 16; i++) tree(b, [(r() < 0.5 ? -1 : 1) * (42 + r() * 50), 0, 16 + r() * 80], r, 1.1);
  // festival
  b.at([0, 0, 0]); for (const [x, z] of [[-5.4, 7], [5.4, 7]]) b.box(0.42, 11, 0.42, timber(), [x, 5, z]);
  bunting(b, [-5.4, 10, 7], [-20, 13, 14], 2); bunting(b, [5.4, 10, 7], [20, 13, 14], 2);
  for (const z of [22, 36, 52]) bunting(b, [-18, 13, z], [18, 13, z + 3], 3.4);
  for (const [x, z] of [[-9, 13], [9, 13], [-13, 30], [13, 30]]) lantern(b, x, z);
  // fountain on the square
  b.add(new T.CylinderGeometry(5.2, 5.6, 1.7, 20), stone(), [0, 0.85, 50]); b.add(new T.CylinderGeometry(4.6, 4.6, 0.2, 20), mat('skin', '#38b9d0', { roughness: 0.08 }), [0, 1.72, 50]); b.add(new T.CylinderGeometry(0.8, 1.2, 5, 10), stone(), [0, 3, 50]); b.add(new T.CylinderGeometry(2.4, 0.7, 1, 14), stone(), [0, 5.6, 50]);
  for (const [x, z, s] of [[-9, 18, 1], [-10.4, 19.6, 0.9], [10, 20, 1.1], [11, 33, 1]]) { b.add(new T.CylinderGeometry(1 * s, 0.85 * s, 2.2 * s, 12), pl, [x, 1.1 * s, z]); for (const y of [0.5, 1.7]) b.add(new T.TorusGeometry(0.98 * s, 0.08, 5, 16), mat('metal', '#6a6f7a'), [x, y * s, z], [PI / 2, 0, 0]); }
  const far = mat('leaves', '#5f9f58'); for (let i = 0; i < 70; i++) b.add(new T.IcosahedronGeometry(9 + r() * 8, 1), far, [-200 + i * 5.8, 0, -150 - r() * 30]);
  g.add(b.build(), mountains(3, 330, 175));
  const grass = meadowGrass(5200, r, (x, z) => z > 9 && Math.abs(x) > 15.5); g.add(grass);
  const water = lakeWater(560, 300, sunDir); water.position.set(0, -1.6, -142); g.add(water);
  return { group: g, water: -1.6, spots: { dock: [0, 0, -6], square: [0, 0, 30] }, update(t) { water.material.uniforms.time.value = t * 0.55; } };
}

function meadow() {
  const g = new T.Group(), b = new Batch(), r = rng(21);
  g.add(flat(700, 700, mat('grass', '#83cb4c')));
  const clear = (x, z) => Math.hypot(x, z) > 8 + 1.5 * Math.sin(Math.atan2(z, x) * 7);
  g.add(meadowGrass(9000, r, clear)); flowers(b, 170, r, (x, z) => Math.hypot(x, z) > 7);
  const dirt = new T.Mesh(new T.CircleGeometry(8, 40), Object.assign(mat('rock', '#c79a63', { transparent: true }), {})); dirt.rotation.x = -PI / 2; dirt.position.y = 0.02; dirt.receiveShadow = true; g.add(dirt);
  // training dummy, target and weapon rack
  b.at([4.6, 0, -4.4], -0.5); b.add(new T.CylinderGeometry(0.34, 0.42, 6, 10), timber(), [0, 3, 0]); b.box(5, 0.55, 0.55, timber(), [0, 4.3, 0], undefined, 0.15); b.add(new T.CylinderGeometry(1.05, 0.9, 2.7, 14), mat('cloth', '#d8b878'), [0, 3.4, 0]); for (const y of [2.5, 3.4, 4.3]) b.add(new T.TorusGeometry(1.03, 0.11, 6, 18), mat('leather', '#6a4024'), [0, y, 0], [PI / 2, 0, 0]);
  b.add(new T.SphereGeometry(0.92, 14, 12), mat('cloth', '#e2c68c'), [0, 5.9, 0]); for (const s of [-1, 1]) for (const a of [0.78, -0.78]) b.box(0.42, 0.1, 0.08, mat('skin', '#2a1a12'), [s * 0.34, 6, 0.86], [0, 0, a]);
  b.add(new T.CylinderGeometry(1.9, 1.9, 0.6, 12), stone(), [0, 0.3, 0]);
  b.at([-9, 0, -9], 0.5); b.add(new T.CylinderGeometry(2.3, 2.3, 0.7, 24), mat('cloth', '#e8d8b0'), [0, 3.4, 0], [PI / 2 - 0.12, 0, 0]); for (const [q, c] of [[1.8, '#d8403a'], [1.2, '#fff4e0'], [0.6, '#d8403a']]) b.add(new T.CylinderGeometry(q, q, 0.1, 24), mat('cloth', c), [0, 3.4 + (1.8 - q) * 0.01, 0.38 + (1.8 - q) * 0.05], [PI / 2 - 0.12, 0, 0]); for (const s of [-1, 1]) b.box(0.4, 6, 0.4, timber(), [s * 1.5, 2.8, -0.5], [0.2, 0, s * 0.18]);
  fence(b, -34, -22, 34, -24); fence(b, -34, -22, -36, 30); fence(b, 34, -24, 36, 30); fence(b, -36, 34, 36, 34);
  for (const [x, z, s] of [[-13, -15, 2.6], [-16, -13, 1.7], [15, -17, 3], [18.6, -14.5, 1.8], [-19, 12, 2.2], [20, 14, 2.4], [10, 18, 1.5]]) boulder(b, [x, 0.2, z], s, r);
  for (let i = 0; i < 60; i++) { const a = r() * 6.283, d = 40 + r() * 110; tree(b, [Math.cos(a) * d, 0, Math.sin(a) * d], r, 1 + r() * 0.5); }
  tree(b, [-22, 0, -17], r, 1.2); tree(b, [24, 0, -19], r, 1.25);
  g.add(b.build(), mountains(8, 380, 165));
  return { group: g, spots: { field: [0, 0, 0] }, update() {} };
}

function cavern() {
  const g = new T.Group(), b = new Batch(), r = rng(31), rock = mat('rock', '#5b5a70'), dark = mat('rock', '#46455c');
  const floor = flat(140, 140, mat('cobble', '#6d6a80')); g.add(floor);
  const w = new T.CylinderGeometry(34, 38, 46, 96, 24, true), p = w.attributes.position; // broken cave wall, closing in overhead
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i) + 23, z = p.getZ(i), a = Math.atan2(z, x), k = 1 - 0.55 * Math.pow(y / 46, 2.2) + 0.075 * Math.sin(a * 9 + y * 0.3) + 0.06 * Math.sin(a * 23 - y * 0.5) + 0.045 * Math.sin(y * 1.3 + a * 5); p.setXYZ(i, x * k, y, z * k); }
  w.computeVertexNormals(); const wall = new T.Mesh(w, mat('rock', '#57566c', { side: T.BackSide })); w.attributes.uv.array.forEach((v, i, A) => (A[i] = v * (i % 2 ? 5 : 22))); wall.receiveShadow = true; g.add(wall);
  for (let i = 0; i < 46; i++) { const a = r() * 6.283, d = 12 + r() * 20; b.at([0, 0, 0]).add(new T.ConeGeometry(0.8 + r() * 1.4, 6 + r() * 9, 7, 3), dark, [Math.cos(a) * d, 28 + r() * 5, Math.sin(a) * d], [PI, 0, 0]); }
  for (let i = 0; i < 40; i++) { const a = r() * 6.283; boulder(b, [Math.cos(a) * (25 + r() * 6), 0, Math.sin(a) * (25 + r() * 6)], 2 + r() * 3, r, '#605f76'); }
  for (const [x, z] of [[-11, -13], [11, -13], [-14, 4], [14, 4], [-10, 18], [10, 18]]) { b.at([x, 0, z], r() * 3); b.box(4.4, 1.6, 4.4, mat('bricks', '#77758a'), [0, 0.8, 0], undefined, 0.2); b.add(new T.CylinderGeometry(1.45, 1.6, 26, 10), mat('bricks', '#6d6b82'), [0, 13, 0]); b.box(3.9, 1, 3.9, mat('bricks', '#77758a'), [0, 9, 0], undefined, 0.2); }
  const cry = mat('glow', '#16c6e8', { emissiveIntensity: 1.5, roughness: 0.1, metalness: 0.1, color: '#0b6f8c' }), core = mat('glow', '#8ff6ff', { emissiveIntensity: 4.5 });
  const cluster = (x, z, s) => { b.at([x, 0, z], r() * 6, s); for (let i = 0; i < 9; i++) { const a = r() * 6.283, q = r() * 1.7, h = 2 + r() * 5.4 * (1.15 - q / 2), t = [Math.sin(a) * q * 0.32, 0, -Math.cos(a) * q * 0.32]; b.add(new T.CylinderGeometry(0.42, 0.55, h, 6), i % 4 ? cry : core, [Math.cos(a) * q, h / 2 - 0.2, Math.sin(a) * q], t); b.add(new T.ConeGeometry(0.42, 1.1, 6), i % 4 ? cry : core, [Math.cos(a) * q - Math.sin(t[2]) * (h / 2 + 0.55), h - 0.2 + 0.5, Math.sin(a) * q + Math.sin(t[0]) * (h / 2 + 0.55)], t); } };
  for (const [x, z, s] of [[-7, -20, 1.5], [8, -21, 1.8], [-18, -9, 1.3], [18, -8, 1.4], [0, -26, 2.3], [-19, 12, 1.2], [19, 13, 1.3], [-6, 24, 1.3], [9, 25, 1.5]]) cluster(x, z, s);
  b.at([0, 0, -11]); b.add(new T.CylinderGeometry(5, 5.8, 1.2, 8), mat('bricks', '#7d7b92'), [0, 0.6, 0]); // altar
  const fl = []; for (const [x, z] of [[-11, -13], [11, -13], [-14, 4], [14, 4]]) { const s = -Math.sign(x), q = [x + s * 2.1, 6.4, z + 0.6]; b.at([0, 0, 0]); b.add(new T.CylinderGeometry(0.2, 0.13, 2.1, 8), timber(), q, [0, 0, s * -0.4]); b.add(new T.TorusGeometry(0.28, 0.08, 6, 12), mat('metal', '#4a4a56'), [q[0] + s * 0.36, 7.3, q[2]], [PI / 2, 0, 0]); const f = new T.Group(); for (const [h, c, i] of [[1.7, '#ff7a1a', 3], [1.15, '#ffc648', 6]]) { const m = new T.Mesh(new T.ConeGeometry(h * 0.27, h, 8), mat('glow', c, { emissiveIntensity: i })); m.position.y = h / 2; f.add(m); } f.position.set(q[0] + s * 0.42, 7.3, q[2]); g.add(f); fl.push(f); }
  const lights = [['#ff9440', 260, [-8, 8, -11]], ['#ff9440', 260, [8, 8, -11]], ['#22d4ff', 420, [0, 6, -19]], ['#2ad0ff', 170, [0, 5, 20]]].map(([c, i, q]) => { const l = new T.PointLight(c, i, 55, 1.7); l.position.set(...q); l.userData.i = i; g.add(l); return l; });
  g.add(b.build());
  return { group: g, spots: { hall: [0, 0, 2], altar: [0, 1.2, -11] }, update(t) { fl.forEach((f, i) => { const k = 1 + 0.16 * Math.sin(t * 17 + i * 2) + 0.1 * Math.sin(t * 29 + i); f.scale.set(1, k, 1); f.rotation.z = Math.sin(t * 9 + i) * 0.1; }); lights.forEach((l, i) => (l.intensity = l.userData.i * (i < 2 ? 0.88 + 0.14 * Math.sin(t * 19 + i * 3) + 0.07 * Math.sin(t * 31) : 0.95 + 0.08 * Math.sin(t * 2.2)))); } };
}

function castle(_sun, army) { // the army stands between the hero (at z = 14) and the gate
  const g = new T.Group(), b = new Batch(), r = rng(41), st = mat('bricks', '#cfcac2'), dk = mat('bricks', '#a29d96'), roof = mat('tiles', '#2c5cc0'), gold = mat('metal', '#f2b632');
  g.add(flat(800, 800, mat('grass', '#7cc049')));
  const road = flat(13, 150, mat('cobble', '#d0c3aa'), 0.04); road.position.z = -10; g.add(road);
  g.add(meadowGrass(6500, r, (x, z) => Math.abs(x) > 7 && z > -16)); flowers(b, 60, r, (x, z) => Math.abs(x) > 9 && z > -10);
  const Z = -92, wallH = 24, tower = (x, z, rad, h, cone) => {
    b.at([x, 0, z]); b.add(new T.CylinderGeometry(rad, rad * 1.1, h, 20), st, [0, h / 2, 0]); b.add(new T.CylinderGeometry(rad * 1.22, rad * 1.02, 2.6, 20), dk, [0, h - 0.5, 0]);
    for (let i = 0; i < 12; i++) { const a = (i / 12) * 6.283; b.box(rad * 0.34, 2.4, 1.2, dk, [Math.sin(a) * rad * 1.12, h + 2, Math.cos(a) * rad * 1.12], [0, a, 0]); }
    b.add(new T.CylinderGeometry(0.12, rad * 1.28, cone, 20, 5), roof, [0, h + 1.6 + cone / 2, 0]); b.add(new T.CylinderGeometry(0.16, 0.16, 6, 6), gold, [0, h + cone + 3.6, 0]);
    b.box(4.4, 2.2, 0.1, mat('cloth', '#c8262f'), [2.3, h + cone + 5.4, 0]); for (const y of [0.35, 0.62, 0.82]) for (const a of [-0.6, 0.35]) b.box(1.2, 3.2, 0.5, lamp(), [Math.sin(a) * rad * 1.04, h * y, Math.cos(a) * rad * 1.04], [0, a, 0]);
  };
  b.at([0, 0, Z]);
  for (const s of [-1, 1]) { b.box(44, wallH, 6, st, [s * 33, wallH / 2, 0]); for (let i = 0; i < 11; i++) b.box(2.5, 2.8, 6.6, dk, [s * (13 + i * 4), wallH + 1.4, 0], undefined, 0.15); b.box(44, 1.1, 7, dk, [s * 33, wallH - 1.6, 0]); }
  b.box(24, 32, 11, st, [0, 16, 0]); b.box(25.6, 1.4, 12.4, dk, [0, 29, 0]); for (let i = 0; i < 7; i++) b.box(2.4, 2.8, 12, dk, [-10.6 + i * 3.54, 33.4, 0], undefined, 0.15);
  b.box(11, 12, 1, mat('planks', '#6d4526'), [0, 6, 5.4]); b.add(new T.CylinderGeometry(5.5, 5.5, 1, 24, 1, false, -PI / 2, PI), mat('planks', '#6d4526'), [0, 12, 5.4], [PI / 2, 0, 0]); for (const y of [3, 8, 13]) b.box(10.4, 0.7, 0.3, mat('metal', '#5a5f6c'), [0, y, 6]);
  for (let i = 0; i < 11; i++) { const a = -PI / 2 + (i / 10) * PI; b.box(2, 2.4, 1.6, dk, [Math.sin(a) * 6.6, 12 + Math.cos(a) * 6.6, 5.6], [0, 0, -a], 0.15); }
  tower(-15, Z + 2, 5.6, 42, 20); tower(15, Z + 2, 5.6, 42, 20); tower(-56, Z, 7, 36, 18); tower(56, Z, 7, 36, 18); tower(-26, Z - 28, 7, 58, 26); tower(26, Z - 30, 6.4, 52, 24); tower(0, Z - 38, 10, 74, 34);
  b.at([0, 0, Z - 34]); b.box(66, 40, 26, st, [0, 20, 0]); for (let i = 0; i < 16; i++) b.box(2.4, 2.8, 26.6, dk, [-31 + i * 4.1, 41.4, 0], undefined, 0.15);
  for (const s of [-1, 1]) { banner(b, [s * 15, 34, Z + 8.4], 0, 6, 17, '#1f49b0', 'trident', g); banner(b, [s * 33, 21, Z + 3.3], 0, 5.4, 14, '#b3202c', 'crown', g); }
  banner(b, [0, 28, Z + 5.9], 0, 5.6, 9, '#b3202c', 'crown', g);
  for (const s of [-1, 1]) for (let i = 1; i < 5; i++) { const z = 8 - i * 15; b.at([0, 0, 0]); b.box(0.44, 15, 0.44, timber(), [s * 8.6, 7.5, z]); b.add(new T.ConeGeometry(0.4, 1.3, 6), gold, [s * 8.6, 15.6, z]); if (z > -14) banner(b, [s * 8.6, 14, z + 0.3], 0, 3, 7, i % 2 ? '#1f49b0' : '#b3202c', i % 2 ? 'trident' : 'crown', g); }
  for (let i = 0; i < 44; i++) tree(b, [(r() < 0.5 ? -1 : 1) * (52 + r() * 90), 0, 30 - r() * 150], r, 1.1 + r() * 0.4);
  g.add(b.build(), mountains(13, 420, 190));
  if (army) { const m = []; for (let j = 0; j < 17; j++) for (let i = -13; i <= 13; i++) m.push(place([i * 3.7 + (j % 2) * 1.8 + (r() - 0.5) * 0.3, 0, -20 - j * 3.9 + (r() - 0.5) * 0.4], [0, (r() - 0.5) * 0.12, 0], 0.97 + r() * 0.08)); const a = instances(army, m); a.name = 'army'; g.add(a); }
  return { group: g, spots: { field: [0, 0, 6], ranks: [0, 0, -14], gate: [0, 0, -78] }, update() {} };
}

const BUILD = { village, meadow, cavern, castle, ...CITY_SETS, ...ROOMS };
export const SETS = Object.keys(BUILD);
export const buildSet = (name, sunDir, army) => BUILD[name](sunDir, army);
export const setWind = (t) => (wind.value = t);
