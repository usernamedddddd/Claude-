// Shot effects. Each maker returns {o: Object3D, tick(t, k)}: t = seconds since the effect began, k = shot progress.
import * as T from 'three';
import { mat, rng, makeCanvas, textures } from './kit.js';

const glowMat = (frag, uniforms = {}, o = {}) => new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide, uniforms: { t: { value: 0 }, a: { value: 1 }, c: { value: new T.Color('#35dcff') }, ...uniforms },
  vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
  fragmentShader: `varying vec2 vUv; uniform float t,a; uniform vec3 c; float h(vec2 p){return fract(sin(dot(p,vec2(12.9,78.2)))*43758.5);} float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);} ${frag}`, ...o });
let dot;
const soft = () => { if (dot) return dot; const g = makeCanvas(64), q = g.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, '#fff'); q.addColorStop(0.35, 'rgba(255,255,255,.55)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 64, 64); return (dot = new T.CanvasTexture(g.canvas)); };
const cloud = (n, color, size, blend = T.AdditiveBlending, opacity = 1) => { const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(n * 3), 3)); const p = new T.Points(g, new T.PointsMaterial({ map: soft(), color: new T.Color(color).multiplyScalar(blend === T.AdditiveBlending ? 2.4 : 1), size, transparent: true, depthWrite: false, blending: blend, opacity })); p.frustumCulled = false; return p; };
const move = (p, f) => { const a = p.geometry.attributes.position; for (let i = 0; i < a.count; i++) a.setXYZ(i, ...f(i)); a.needsUpdate = true; };
const PI = Math.PI;
const puff = (color) => { // a ball of smoke that fades toward its rim, so that a heap of them reads as one cloud
  const m = new T.MeshStandardMaterial({ color, roughness: 1, transparent: true, depthWrite: false });
  m.onBeforeCompile = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', '#include <opaque_fragment>\n float rim = abs(dot(normalize(vNormal), normalize(vViewPosition))); gl_FragColor.a *= 0.62 * smoothstep(0.05, 0.85, rim);'); };
  return m;
};
const ringGeo = new T.RingGeometry(0.86, 1, 56);

const MAKE = {
  splash(r, f) { // glossy foam puffs, droplets and widening ripple rings
    const o = new T.Group(), foam = mat('skin', '#ffffff', { roughness: 0.16, emissive: '#bfeaff', emissiveIntensity: 0.32 }), s = f.size ?? 1;
    const puffs = [...Array(90)].map((_, i) => { const m = new T.Mesh(new T.IcosahedronGeometry(1, 3), foam); m.castShadow = true; const a = r() * 6.283, out = i < 18 ? 0.8 + r() : 1.6 + r() * 2.6; m.userData = { v: [Math.cos(a) * out, (i < 18 ? 10 : 5) + r() * 8, Math.sin(a) * out], q: (i < 18 ? 0.2 : 0.1) + r() * r() * 0.36, d: r() * 0.1 }; o.add(m); return m; });
    const drops = cloud(150, '#e8fbff', 0.3, T.NormalBlending); const dv = [...Array(150)].map(() => { const a = r() * 6.283, q = 1 + r() * 5; return [Math.cos(a) * q, 9 + r() * 12, Math.sin(a) * q]; }); o.add(drops);
    const rings = [0, 0.18, 0.42, 0.7].map((d) => { const m = new T.Mesh(ringGeo, new T.MeshBasicMaterial({ color: '#f2fdff', transparent: true, depthWrite: false })); m.rotation.x = -Math.PI / 2; m.position.y = 0.09; m.userData.d = d; o.add(m); return m; });
    return { o, tick(t) {
      for (const m of puffs) { const { v, q, d } = m.userData, u = Math.max(t - d, 0), y = v[1] * u - 13 * u * u; m.position.set(v[0] * u * s, Math.max(y, -0.1) * s, v[2] * u * s); const life = Math.max(1 - u / 1.25, 0); m.scale.setScalar(Math.max(q * s * Math.min(u * 9, 1) * Math.sqrt(life) * 1.5, 1e-4)); m.visible = u > 0 && life > 0; }
      move(drops, (i) => { const v = dv[i], y = v[1] * t - 15 * t * t; return [v[0] * t * s, y < -0.2 ? -99 : y * s, v[2] * t * s]; });
      for (const m of rings) { const u = ((Math.max(t - m.userData.d, 0)) % 2.2) / 2.2; m.scale.setScalar((0.6 + u * 9) * s); m.material.opacity = t > m.userData.d ? (1 - u) * 0.85 : 0; }
    } };
  },
  aura(r, f) { // a pillar of energy with rising motes
    const o = new T.Group(), c = { c: { value: new T.Color(f.color ?? '#28d8ff') } }, frag = (p, g) => `void main(){ float y=vUv.y, s=n(vec2(vUv.x*${p},y*3.2-t*3.4))*.65+n(vec2(vUv.x*${parseInt(p) * 2}.,y*7.-t*6.))*.35; float e=smoothstep(${g},.95,s+(1.-y)*.34)*pow(1.-y,1.15)*smoothstep(0.,.04,y); gl_FragColor=vec4(c*(1.0+e*1.3),e*a*.8); }`;
    const cyl = [[2.3, 15, 10, 0.34], [1.6, 20, 7, 0.42], [3.1, 6.5, 14, 0.44]].map(([w, h, p, g]) => { const m = new T.Mesh(new T.CylinderGeometry(w * 1.25, w, h, 40, 1, true), glowMat(frag(p + '.', g), { c: { value: c.c.value } }, { side: T.BackSide })); m.position.y = h / 2; o.add(m); return m; });
    const motes = cloud(90, f.color ?? '#7deeff', 0.36), mv = [...Array(90)].map(() => [r() * 6.283, 0.8 + r() * 2.4, r(), 3 + r() * 7]); o.add(motes);
    const l = new T.PointLight(f.color ?? '#28d8ff', 0, 30, 1.6); l.position.y = 3; o.add(l);
    return { o, tick(t) { const g = Math.min(t / 0.3, 1); o.scale.set(g, 0.4 + 0.6 * g, g); for (const m of cyl) { m.material.uniforms.t.value = t; m.material.uniforms.a.value = g; } l.intensity = 95 * g * (0.85 + 0.15 * Math.sin(t * 30)); move(motes, (i) => { const [a, q, d, v] = mv[i], y = ((t * v) / 10 + d) % 1; return [Math.cos(a + t) * q, y * 10, Math.sin(a + t) * q]; }); } };
  },
  slash(r, f) { // blazing crescent
    const g = new T.BufferGeometry(), n = 48, P = [], U = [], I = [], span = 2.7;
    for (let i = 0; i <= n; i++) { const k = i / n, a = -span / 2 + k * span, w = Math.sin(k * Math.PI) ** 0.8; for (const s of [0, 1]) { const q = 4.6 + (s ? 0.34 : -1.75) * w; P.push(Math.sin(a) * q, Math.cos(a) * q, 0); U.push(k, s); } if (i < n) I.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2); }
    g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(U, 2)); g.setIndex(I);
    const m = new T.Mesh(g, glowMat('uniform float s; void main(){ float head=s*1.3, v=smoothstep(head-1.25,head-.55,vUv.x)*step(vUv.x,head); float e=pow(vUv.y,1.7); vec3 q=mix(c*1.6,vec3(3.2),smoothstep(.55,1.,vUv.y)); gl_FragColor=vec4(q,e*v*a*(.75+.4*n(vec2(vUv.x*26.,vUv.y*4.-t*8.)))); }', { c: { value: new T.Color(f.color ?? '#1fc8ff') }, s: { value: 0 } }));
    m.rotation.set(-0.25, f.yaw ?? 0, f.roll ?? -1.1); m.position.set(0, 3.1, 1.6); const o = new T.Group(); o.add(m);
    const sp = cloud(50, '#a8f4ff', 0.34), sv = [...Array(50)].map(() => { const a = (r() - 0.5) * 2.6, q = 5 + r() * 7; return [Math.sin(a) * q, Math.cos(a) * q, r() * 3]; }); m.add(sp);
    return { o, tick(t) { const u = m.material.uniforms; u.t.value = t; u.s.value = Math.min(t / 0.13, 1); u.a.value = Math.max(1 - Math.max(t - 0.17, 0) / 0.4, 0) * 1.5; m.scale.setScalar(0.9 + Math.min(t, 0.6) * 0.75); sp.material.opacity = u.a.value; move(sp, (i) => sv[i].map((v) => v * (0.5 + Math.min(t, 0.6)))); o.visible = t < 0.62; } };
  },
  runes(r, f) { // a turning circle of glyphs on the ground
    const g = makeCanvas(1024), glyphs = 'ᚠᚢᚦᚨᚱᚲᚷᚹᚺᚾᛁᛃᛇᛈᛉᛊᛏᛒᛖᛗᛚᛜᛞᛟ'; g.translate(512, 512); g.strokeStyle = g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle';
    for (const [q, w] of [[496, 9], [470, 4], [366, 7], [180, 5]]) { g.lineWidth = w; g.beginPath(); g.arc(0, 0, q, 0, 7); g.stroke(); }
    g.lineWidth = 6; for (const s of [0, Math.PI]) { g.beginPath(); for (let i = 0; i < 4; i++) g.lineTo(Math.sin(s + (i * 2 * Math.PI) / 3) * 364, Math.cos(s + (i * 2 * Math.PI) / 3) * 364); g.stroke(); }
    for (let i = 0; i < 24; i++) { g.save(); g.rotate((i / 24) * 6.283); g.translate(0, -418); g.lineWidth = 7; g.beginPath(); // drawn, because runic letters need a font not every machine has
      g.moveTo(0, -30); g.lineTo(0, 30); for (let k = 0; k < 2 + (i % 2); k++) { const y = -28 + r() * 40, s = r() < 0.5 ? -1 : 1; g.moveTo(0, y); g.lineTo(s * 18, y + (r() - 0.3) * 26); } g.stroke(); g.restore(); }
    const m = new T.Mesh(new T.PlaneGeometry(1, 1), new T.MeshBasicMaterial({ map: new T.CanvasTexture(g.canvas), color: new T.Color(f.color ?? '#2fe0ff').multiplyScalar(2.2), transparent: true, depthWrite: false, blending: T.AdditiveBlending })); m.rotation.x = -Math.PI / 2; m.position.y = 0.09; const o = new T.Group(); o.add(m);
    return { o, tick(t) { m.rotation.z = t * 0.7; const e = Math.min(t / 0.35, 1); m.scale.setScalar((f.size ?? 11) * (1 - (1 - e) ** 3) + 0.01); m.material.opacity = 0.7 + 0.3 * Math.sin(t * 8); } };
  },
  sparks(r, f) { // a clash: hot motes and a star of light
    const p = cloud(80, f.color ?? '#ffd070', 0.3), v = [...Array(80)].map(() => { const a = r() * 6.283, b = (r() - 0.35) * 2.6, q = 4 + r() * 11; return [Math.cos(a) * Math.cos(b) * q, Math.sin(b) * q, Math.sin(a) * Math.cos(b) * q]; });
    const star = new T.Sprite(new T.SpriteMaterial({ map: soft(), color: new T.Color('#fff4d8').multiplyScalar(4), blending: T.AdditiveBlending, depthWrite: false })), o = new T.Group(); o.add(p, star);
    const l = new T.PointLight(f.color ?? '#ffd070', 0, 26, 1.6); o.add(l);
    return { o, tick(t) { move(p, (i) => { const q = 1 - Math.exp(-t * 3.4); return [v[i][0] * q * 0.4, v[i][1] * q * 0.4 - 6 * t * t, v[i][2] * q * 0.4]; }); const e = Math.max(1 - t / 0.55, 0); p.material.opacity = Math.max(1 - t / 0.9, 0); star.scale.setScalar(4 * e + 0.01); star.material.opacity = e; l.intensity = 170 * e; } };
  },
  motes(r, f) { // floating dust, embers or fireflies through the whole shot
    const n = f.n ?? 110, p = cloud(n, f.color ?? '#fff0c0', f.size ?? 0.2, T.AdditiveBlending, 0.8), v = [...Array(n)].map(() => [(r() - 0.5) * 34, r() * 15, (r() - 0.5) * 34, 0.3 + r() * 0.8, r() * 6]);
    return { o: p, tick(t) { move(p, (i) => { const [x, y, z, s, h] = v[i]; return [x + Math.sin(t * s + h) * 1.4, (y + t * s * (f.rise ?? 0.7)) % 15, z + Math.cos(t * s * 0.8 + h) * 1.4]; }); } };
  },
  confetti(r) {
    const n = 150, o = new T.InstancedMesh(new T.PlaneGeometry(0.3, 0.2), new T.MeshStandardMaterial({ side: T.DoubleSide, roughness: 0.5 }), n), v = [...Array(n)].map(() => [(r() - 0.5) * 24, r() * 17, (r() - 0.5) * 22, 1.6 + r() * 2.4, r() * 9]), c = ['#ff4d5a', '#ffd23f', '#3fa9ff', '#5fd35a', '#ff8fd8'], d = new T.Object3D();
    v.forEach((_, i) => o.setColorAt(i, new T.Color(c[i % 5]))); o.frustumCulled = false;
    return { o, tick(t) { v.forEach(([x, y, z, s, h], i) => { d.position.set(x + Math.sin(t * 2 + h), 17 - ((17 - y + t * s) % 17), z); d.rotation.set(t * 5 + h, t * 3 + h, h); d.updateMatrix(); o.setMatrixAt(i, d.matrix); }); o.instanceMatrix.needsUpdate = true; } };
  },
  dust(r) { // a ground puff for landings and falls
    const o = new T.Group(), m = mat('skin', '#e9dcc4', { roughness: 1, transparent: true, opacity: 0.92 }), a = [...Array(20)].map((_, i) => { const x = new T.Mesh(new T.IcosahedronGeometry(1, 2), m); x.userData = { a: (i / 20) * 6.283 + r() * 0.3, q: 2 + r() * 2.4, s: 0.3 + r() * 0.45 }; o.add(x); return x; });
    return { o, tick(t) { const e = 1 - Math.exp(-t * 4.5), l = Math.max(1 - t / 0.95, 0); for (const x of a) { const u = x.userData; x.position.set(Math.cos(u.a) * u.q * e * 1.3, 0.24 + t * 0.9, Math.sin(u.a) * u.q * e * 1.3); x.scale.setScalar(u.s * (0.5 + e) * l + 1e-4); } } };
  },
  shock(r, f) { // a ring of pressed air that races along the ground
    const o = new T.Group(), m = [0, 0.09].map((d) => { const x = new T.Mesh(new T.TorusGeometry(1, 0.07, 8, 60), new T.MeshBasicMaterial({ color: new T.Color(f.color ?? '#ffffff').multiplyScalar(1.8), transparent: true, depthWrite: false })); x.rotation.x = PI / 2; x.userData.d = d; o.add(x); return x; });
    return { o, tick(t) { for (const x of m) { const u = Math.max(t - x.userData.d, 0), e = 1 - Math.exp(-u * 3.5); x.scale.set(e * 17 * (f.size ?? 1), e * 17 * (f.size ?? 1), 2.5); x.position.y = 0.3; x.material.opacity = Math.max(1 - u / 0.7, 0); } } };
  },
  rubble(r, f) { // chunks of street thrown into the air
    const m = mat('rock', '#b8aea0'), s = f.size ?? 1, o = new T.Group(), c = [...Array(34)].map(() => { const x = new T.Mesh(new T.DodecahedronGeometry(0.25 + r() * r() * 1.1), m), a = r() * 6.283, q = 3 + r() * 9; x.castShadow = true; x.userData = { v: [Math.cos(a) * q, 9 + r() * 15, Math.sin(a) * q], w: r() * 9, d: r() * 0.12 }; o.add(x); return x; });
    return { o, tick(t) { for (const x of c) { const { v, w, d } = x.userData, u = Math.max(t - d, 0), y = v[1] * u - 14 * u * u, land = v[1] / 14, q = Math.min(u, land); x.position.set(v[0] * q * s, Math.max(y, 0.2) * s, v[2] * q * s); x.rotation.set(w * q, w * q * 0.7, 0); x.scale.setScalar(s * Math.min(u * 12, 1) + 1e-4); } } };
  },
  smoke(r, f) { // slow dark billows that keep rising
    const n = 26, p = [...Array(n)].map((_, i) => { const m = new T.Mesh(new T.IcosahedronGeometry(1, 2), puff(f.color ?? (i % 2 ? '#7d7680' : '#a39ca4'))); m.userData = { a: r() * 6.283, q: r() * 2.4, d: i / n, s: 1 + r() * 1.5 }; return m; }), o = new T.Group(); o.add(...p);
    return { o, tick(t) { for (const m of p) { const u = m.userData, k = (u.d + t * 0.22) % 1; m.position.set(Math.cos(u.a) * u.q + k * 3, k * 15, Math.sin(u.a) * u.q); m.scale.setScalar(1.35 * u.s * (f.size ?? 1) * Math.sin(Math.min(k * 1.25, 1) * Math.PI) + 1e-3); } } };
  },
  orbs(r, f) { // stolen numbers flying home as lights, or being pulled in when size is negative
    const n = 40, p = cloud(n, f.color ?? '#ffe27a', 1.1), v = [...Array(n)].map(() => [r() * 6.283, 6 + r() * 26, r() * 24, r() * 0.35]), inward = (f.size ?? 1) < 0;
    return { o: p, tick(t) { move(p, (i) => { const [a, q, y, d] = v[i], u = Math.min(Math.max(t - d, 0) / 1.5, 1), k = inward ? 1 - u * u : u * u; return [Math.cos(a + k * 1.6) * q * k, 3 + y * k, Math.sin(a + k * 1.6) * q * k]; }); p.material.opacity = 1; } };
  },
  beam(r, f) { // light from above, for the king's sword
    const m = new T.Mesh(new T.CylinderGeometry(1.4, 4.6, 34, 36, 1, true), glowMat('void main(){ float s=n(vec2(vUv.x*22.,t*.5))*.6+.4; gl_FragColor=vec4(c*1.5,s*smoothstep(0.,.3,vUv.y)*smoothstep(1.,.6,vUv.y)*.2*a); }', { c: { value: new T.Color(f.color ?? '#ffdf8a') } })), o = new T.Group(); m.position.y = 16; o.add(m);
    const l = new T.PointLight(f.color ?? '#ffdf8a', 40, 24, 1.6); l.position.y = 6; o.add(l);
    return { o, tick(t) { m.material.uniforms.t.value = t; m.material.uniforms.a.value = Math.min(t / 0.25, 1); m.rotation.y = t * 0.25; } };
  },
};
Object.assign(MAKE, {
  rays(r, f) { // shafts of sun between the buildings, with dust in them
    const o = new T.Group(), m = [...Array(5)].map((_, i) => { const x = new T.Mesh(new T.PlaneGeometry(2.2 + r() * 2.4, 46), glowMat('void main(){ float e=smoothstep(0.,.4,vUv.x)*smoothstep(1.,.6,vUv.x)*smoothstep(0.,.35,vUv.y)*smoothstep(1.,.75,vUv.y); gl_FragColor=vec4(c,e*a*(.75+.25*n(vec2(vUv.x*5.+t*.2,vUv.y*3.)))); }', { c: { value: new T.Color(f.color ?? '#ffdf9a') } })); x.position.set(-13 + i * 6 + r() * 2, 14, -9 - r() * 10); x.rotation.z = -0.5; x.userData.h = r() * 6; o.add(x); return x; }), p = cloud(60, f.color ?? '#ffe6b0', 0.14), v = [...Array(60)].map(() => [(r() - 0.5) * 26, r() * 12, 6 - r() * 20, r() * 6]); o.add(p);
    return { o, tick(t) { for (const x of m) { x.material.uniforms.t.value = t; x.material.uniforms.a.value = (f.a ?? 0.2) * (0.8 + 0.2 * Math.sin(t * 0.8 + x.userData.h)); } move(p, (i) => { const [x, y, z, h] = v[i]; return [x + Math.sin(t * 0.6 + h), (y + t * 0.25) % 12, z]; }); } };
  },
  lamp(r, f) { // a coloured light on the scene that breathes: a screen, a fire, a power
    const l = new T.PointLight(f.color ?? '#5ff2ff', 0, 40, 1.6), o = new T.Group(); o.add(l); return { o, tick(t) { l.intensity = (f.size ?? 1) * 42 * Math.min(t / 0.3, 1) * (0.82 + 0.18 * Math.sin(t * (f.rise ?? 5))); } };
  },
  rain(r) { const n = 420, g = new T.BufferGeometry(), P = new Float32Array(n * 6), v = [...Array(n)].map(() => [(r() - 0.5) * 44, r() * 26, (r() - 0.6) * 44, 34 + r() * 12]); g.setAttribute('position', new T.BufferAttribute(P, 3)); const o = new T.LineSegments(g, new T.LineBasicMaterial({ color: '#cfe0ff', transparent: true, opacity: 0.5 })); o.frustumCulled = false; o.raycast = () => {};
    return { o, tick(t) { v.forEach(([x, y, z, s], i) => { const q = ((y - t * s) % 26 + 26) % 26; P.set([x, q, z, x + 0.1, q + 1.1, z], i * 6); }); g.attributes.position.needsUpdate = true; } }; },
  debris(r, f) { // small stones that lift off the ground when a power wakes
    const m = mat('rock', '#c8beb0'), o = new T.Group(), c = [...Array(30)].map(() => { const x = new T.Mesh(new T.DodecahedronGeometry(0.1 + r() * 0.28), m), a = r() * 6.283, q = 2.6 + r() * 7; x.castShadow = true; x.userData = [Math.cos(a) * q, Math.sin(a) * q, 0.5 + r() * 1.6, r() * 6]; o.add(x); return x; }); return { o, tick(t) { for (const x of c) { const [a, b, s, h] = x.userData; x.position.set(a, 0.15 + s * t * (f.rise ?? 1) + Math.sin(t * 2 + h) * 0.15, b); x.rotation.set(t * s + h, t + h, 0); } } };
  },
});
export const FX = [...Object.keys(MAKE), 'flash', 'shake', 'lines', 'dim', 'flicker', 'alarm', 'lightning'];
export const makeFx = (f, seed) => (MAKE[f.k] ? MAKE[f.k](rng(seed), f) : null);
