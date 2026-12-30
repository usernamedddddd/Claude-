// Looks at the 3D scene itself on every frame and names what a viewer would call a mistake. Distances are in stage units; a person is about 5 tall.
import * as T from 'three';
import { OBB } from 'three/addons/math/OBB.js';

const ray = new T.Raycaster(), V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), WAYS = [0, 1, 2, 3, 4, 5, 6, 7].map((i) => V(Math.sin((i * Math.PI) / 4), 0, Math.cos((i * Math.PI) / 4)));
const AIR = new Set(['fly', 'hover', 'drop', 'power', 'cheer', 'shock', 'pull', 'run', 'fall', 'lie', 'kneel', 'land', 'pump']);
const box = (m) => { m.geometry.boundingBox ?? m.geometry.computeBoundingBox(); return new OBB().fromBox3(m.geometry.boundingBox).applyMatrix4(m.matrixWorld); };
const thin = (b, by) => { const c = b.clone(); c.halfSize.addScalar(-by).max(V(0.02, 0.02, 0.02)); return c; };
const hits = (from, way, far, things) => { ray.set(from, way); ray.near = 0; ray.far = far; return ray.intersectObjects(things, true).filter((h) => h.object.visible && !h.object.isSprite && !h.object.isPoints && h.object.material?.depthWrite !== false); };

export const parts = (h) => h.part;

export function checker(shot, cam) {
  const found = new Map(), past = new Map(), { actors, props, set, job } = shot, moved = new Map();
  const say = (kind, who, i, size = 0) => { const k = kind + ' ' + who, f = found.get(k) ?? { kind, who, first: i, last: i, frames: 0, worst: 0 }; f.last = i; f.frames++; f.worst = Math.max(f.worst, +size.toFixed(2)); found.set(k, f); };
  const label = (q) => q.name ?? 'extra ' + actors.indexOf(q), walls = [set.group];
  const jolt = (key, p, limit, who, i) => { const a = past.get(key) ?? []; if (a.length === 2) { const j = p.clone().addScaledVector(a[1], -2).add(a[0]).length(); if (j > limit) say('jumps', who, i, j); } moved.set(who, (moved.get(who) ?? 0) + (a.length ? p.distanceTo(a.at(-1)) : 0)); past.set(key, [...a, p.clone()].slice(-2)); };
  return {
    look(i) {
      cam.updateMatrixWorld(); ray.camera = cam;
      const all = actors.map((q) => { const p = parts(q.h), b = {}; for (const k in p) b[k] = box(p[k]); return { q, b, s: q.h.d.size ?? 1, at: V().setFromMatrixPosition(q.h.root.matrixWorld) }; });
      for (const { q, b, s, at } of all) {
        const who = label(q), act = q.now ?? q.a.act;
        for (const k of ['head', 'hand_r', 'hand_l', 'boot_r', 'boot_l']) jolt(who + k, b[k].center, 1.5 * s, who, i);
        // hands and arms inside the character's own body
        for (const k of ['r', 'l']) { const hand = thin(b['hand_' + k], 0.2 * s); for (const o of ['torso', 'head', 'leg_r', 'leg_l']) if (hand.intersectsOBB(thin(b[o], 0.14 * s))) say('hand in own ' + o.split('_')[0], who, i); }
        if (thin(b.hand_r, 0.18 * s).intersectsOBB(thin(b.hand_l, 0.18 * s))) say('hands through each other', who, i);
        // cloth coming out through the body
        for (const [x] of q.h.cloth) { let bad = 0; const p = x.geometry.attributes.position, v = V(); for (let n = 0; n < p.count; n += 3) { v.fromBufferAttribute(p, n).applyMatrix4(x.matrixWorld); if (['torso', 'leg_r', 'leg_l'].some((o) => thin(b[o], 0.18 * s).containsPoint(v))) bad++; } if (bad > 3) say('cloth through body', who, i, bad); }
        // the ground, and walls or street furniture
        const stood = past.get(who + ' at'), still = stood && stood.distanceTo(at) < 0.02; if (!still) past.set(who + ' at', at.clone()); // someone who stands still is tested where they stand, once
        if (!still && (q.name || i % 4 === 0)) {
          const low = Math.min(...['boot_r', 'boot_l'].map((k) => { const g = b[k], e = g.rotation.elements; return g.center.y - Math.abs(e[1]) * g.halfSize.x - Math.abs(e[4]) * g.halfSize.y - Math.abs(e[7]) * g.halfSize.z; }));
          const floor = hits(b.torso.center, V(0, -1, 0), 60, walls)[0]?.point.y;
          if (floor !== undefined && low < floor - (q.a.extra ? 0.36 : 0.14) * s) say('feet in the ground', who, i, floor - low);
          if (floor !== undefined && low > floor + (q.a.extra ? 0.55 : 0.2) * s && !AIR.has(act) && !(q.a.to?.[1]) && !job.flying) say('floats', who, i, low - floor);
          for (const o of ['torso', 'leg_r']) for (const w of WAYS) { const hit = hits(b[o].center, w, 0.8 * s, walls)[0]; if (hit) { say('in the scenery', who, i, 0.8 * s - hit.distance); break; } }
        }
      }
      for (let x = 0; x < all.length; x++) for (let y = x + 1; y < all.length; y++) {
        const A = all[x], B = all[y]; if (A.at.distanceTo(B.at) > 4.2 * (A.s + B.s)) continue;
        for (const m in A.b) for (const n in B.b) { const arms = /hand|arm/.test(m + n); if (thin(A.b[m], (arms ? 0.24 : 0.1) * A.s).intersectsOBB(thin(B.b[n], (arms ? 0.24 : 0.1) * B.s))) say(`${m.split('_')[0]} in ${n.split('_')[0]} of`, label(A.q) + ' + ' + label(B.q), i); }
      }
      props.forEach((p, n) => { if (!p.kind) return; p.g.traverse((m) => { if (!m.isMesh) return; const c = thin(box(m), 0.12); for (const A of all) if ((A.q.now ?? A.q.a.act) !== 'sit') for (const k of ['torso', 'head', 'leg_r', 'leg_l']) if (c.intersectsOBB(thin(A.b[k], 0.1 * A.s))) { say(p.kind + ' through', label(A.q), i); return; } }); });
      if (shot.passing) return; // the smear of a transition hides everything for a few frames
      // what the camera sees
      const eye = cam.position, fwd = V(0, 0, -1).applyQuaternion(cam.quaternion);
      if (i % 3 === 0) for (const w of [fwd, ...WAYS]) if (hits(eye, w, w === fwd ? 1.6 : 0.5, [set.group, ...actors.map((q) => q.h.root), ...props.map((p) => p.g)]).length) { const a = actors.find((q) => q.h.root.position.distanceTo(eye) < 6 * (q.h.d.size ?? 1)); say('camera touches something', a ? label(a) : 'at ' + eye.toArray().map((v) => Math.round(v)), i); break; }
      const heroes = shot.C.then ? new Set([i / job.frames < (shot.C.then.at ?? 0.3) ? shot.C.on : i / job.frames > 0.8 ? shot.C.then.on : null].filter(Boolean)) : null; // a camera that travels leaves people behind on purpose; whoever it is on must stay in
      for (const { q, b, s } of all) if (q.name) {
        const c = b.head.center, far = c.distanceTo(eye), dir = c.clone().sub(eye).normalize(), n = c.clone().project(cam), top = c.clone().add(V(0, 0.75 * s, 0)).project(cam);
        const inFrame = Math.abs(n.x) < 1 && Math.abs(n.y) < 1 && n.z < 1;
        if (heroes && !heroes.has(q.name) && (!inFrame || top.y > 1.04 || Math.abs(n.x) > 0.8)) continue;
        if (!inFrame) say('head out of frame', q.name, i); else {
          if (top.y > 1.04) say('head cut off', q.name, i, top.y);
          const other = actors.filter((o) => o !== q).map((o) => o.h.root);
          if (hits(eye, dir, far - s, [set.group, ...other, ...props.map((p) => p.g)]).length || hits(c.clone().addScaledVector(dir, -1.2 * s), dir.clone().negate(), far - 1.4 * s, walls).length) say('face hidden', q.name, i);
          if (q.tag?.o.visible) { const w = q.tag.o.scale.x * 0.3, up = V().setFromMatrixPosition(q.tag.o.matrixWorld), side = V(1, 0, 0).applyQuaternion(cam.quaternion).multiplyScalar(w), a = up.clone().add(V(0, w * 0.8, 0)).project(cam), l = up.clone().sub(side).project(cam), r = up.clone().add(side).project(cam); if (a.y > 1 || l.x < -1 || r.x > 1) say('number cut off', q.name, i, Math.max(a.y, -l.x, r.x)); }
        }
      }
      if (!['shake', 'crash'].includes(shot.C.move) && !shot.fx.some((f) => f.k === 'shake')) jolt('camera', eye, 0.6, 'camera', i);
    },
    result() { for (const q of actors) if (q.name && (moved.get(q.name) ?? 0) < 0.05 && job.frames > 20) say('never moves', q.name, 0); return [...found.values()]; },
  };
}
