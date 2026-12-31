// Anime-meme faces drawn on a canvas each frame: big eyes, brows, lip-sync mouth, tears, scars.
import * as T from 'three';
import { makeCanvas } from './kit.js';

// eye: open size, iris scale, look; brow: tilt and height; mouth: shape
const EXPR = {
  neutral: { o: 0.9, i: 1, brow: [0, 0], m: 'flat' }, happy: { o: 1, i: 1.08, brow: [-0.12, -8], m: 'smile', blush: 0.35 },
  proud: { o: 0.62, i: 0.95, brow: [0.16, -4], m: 'smirk' }, laugh: { shut: 1, brow: [-0.18, -20], m: 'laugh', blush: 0.7, tear: 1 },
  shocked: { o: 1.28, i: 0.5, brow: [-0.22, -34], m: 'gasp', sweat: 1 }, sad: { o: 0.85, i: 1.15, wet: 1, brow: [-0.42, -6], m: 'wobble' },
  cry: { o: 0.8, i: 1.2, wet: 1, brow: [-0.5, -8], m: 'wail', stream: 1, blush: 0.5 }, angry: { o: 0.74, i: 0.82, brow: [0.45, 14], m: 'teeth', vein: 1 },
  determined: { o: 0.8, i: 0.95, brow: [0.34, 8], m: 'firm' }, pain: { squeeze: 1, brow: [0.3, 8], m: 'teeth', sweat: 1 },
  sparkle: { o: 1.18, i: 1.22, star: 1, brow: [-0.14, -18], m: 'grin', blush: 0.6 }, evil: { o: 0.6, i: 0.7, brow: [0.42, 8], m: 'grin' },
  worried: { o: 1.02, i: 0.86, brow: [-0.3, -10], m: 'wobble', sweat: 1 }, scared: { o: 1.2, i: 0.42, brow: [-0.4, -20], m: 'teeth', sweat: 1, tremble: 1 },
  awe: { o: 1.2, i: 1.12, brow: [-0.14, -24], m: 'smallO' }, smug: { o: 0.5, i: 0.9, brow: [0.1, -8], m: 'smirk' }, soft: { o: 0.82, i: 1.1, wet: 1, brow: [-0.2, -4], m: 'smile', blush: 0.3 },
  sleepy: { o: 0.4, i: 1, brow: [-0.1, 0], m: 'flat' },
};
export const EXPRESSIONS = Object.keys(EXPR);
const K = '#1a1012';

function eye(g, s, e, d, open, t) { // s: -1 left, 1 right (as seen)
  const glow = d.glow && s === (d.scarSide ?? 1) ? d.glow : d.glow && d.glowBoth ? d.glow : '';
  g.save(); g.translate(256 + s * 98, 236);
  g.lineCap = g.lineJoin = 'round'; g.strokeStyle = K;
  if (e.shut || e.squeeze || open < 0.16) {
    g.lineWidth = 17; g.beginPath();
    if (e.squeeze) { g.moveTo(-s * -44, -34); g.lineTo(s * -34, 2); g.lineTo(s * 44, 36); }
    else if (e.shut) { g.moveTo(-50, 18); g.quadraticCurveTo(0, -62, 50, 18); } else { g.moveTo(-48, 6); g.quadraticCurveTo(0, 34, 48, 6); }
    g.stroke(); g.restore(); return;
  }
  const w = 56, h = 74 * e.o * open;
  const shape = () => { g.beginPath(); g.moveTo(-w, 4); g.bezierCurveTo(-w, -h * 1.05, w, -h * 1.05, w, 4); g.bezierCurveTo(w * 0.94, h * 1.05, -w * 0.94, h * 1.05, -w, 4); g.closePath(); };
  if (glow) { g.shadowColor = glow; g.shadowBlur = 40; }
  shape(); g.fillStyle = glow ? '#dffcff' : '#fff'; g.fill(); g.shadowBlur = 0;
  g.save(); shape(); g.clip();
  const r = 45 * e.i, dx = d.look[0] * 24 + (e.tremble ? Math.sin(t * 47) * 2.5 : 0), dy = 4 + d.look[1] * 14, q = g.createLinearGradient(0, -r, 0, r), col = new T.Color(glow || d.eyes || '#5a3a22');
  q.addColorStop(0, '#' + col.clone().multiplyScalar(glow ? 0.8 : 0.22).getHexString()); q.addColorStop(0.55, '#' + col.getHexString()); q.addColorStop(1, '#' + col.clone().lerp(new T.Color('#fff'), 0.5).getHexString());
  g.fillStyle = q; g.beginPath(); g.ellipse(dx, dy, r * 0.88, r * 1.08, 0, 0, 7); g.fill(); g.strokeStyle = K; g.lineWidth = 5; g.stroke();
  g.fillStyle = glow ? '#fff' : K; g.beginPath(); g.ellipse(dx, dy, r * (glow ? 0.16 : 0.36), r * (glow ? 0.7 : 0.46), 0, 0, 7); g.fill();
  g.fillStyle = '#fff'; g.save(); g.translate(dx, dy - 4);
  if (e.star) { for (const [x, y, z] of [[-14, -14, 21], [16, 20, 11]]) { g.beginPath(); for (let k = 0; k < 8; k++) { const a = (k * Math.PI) / 4 + t, R = k % 2 ? z * 0.32 : z; g.lineTo(x + Math.cos(a) * R, y + Math.sin(a) * R); } g.fill(); } }
  else { g.beginPath(); g.ellipse(-r * 0.34, -r * 0.42, r * 0.3, r * 0.36, 0.3, 0, 7); g.fill(); g.beginPath(); g.arc(r * 0.36, r * 0.48, r * 0.15, 0, 7); g.fill(); }
  g.restore();
  if (e.wet) { g.fillStyle = 'rgba(150,215,255,.75)'; g.beginPath(); g.ellipse(0, h * 0.8 + Math.sin(t * 9) * 2, w, 19, 0, 0, 7); g.fill(); }
  g.fillStyle = 'rgba(40,20,50,.22)'; g.fillRect(-w, -h, 2 * w, h * 0.36);
  g.restore();
  g.lineWidth = 15; g.strokeStyle = K; g.beginPath(); g.moveTo(-w - (s < 0 ? 9 : 0), 4 - (s < 0 ? 6 : 0)); g.bezierCurveTo(-w, -h * 1.1, w, -h * 1.1, w + (s > 0 ? 9 : 0), 4 - (s > 0 ? 6 : 0)); g.stroke();
  g.lineWidth = 5; g.beginPath(); g.moveTo(-w * 0.6, h * 0.74); g.quadraticCurveTo(0, h * 0.92, w * 0.6, h * 0.74); g.stroke();
  g.restore();
}

function mouth(g, kind, talk, t) {
  g.save(); g.translate(256, 384); g.lineCap = g.lineJoin = 'round'; g.strokeStyle = K; g.lineWidth = 11;
  const open = (w, h, teeth = 1, skew = 0) => { // an open mouth with teeth and tongue
    g.beginPath(); g.moveTo(-w, -h * 0.35 + skew); g.quadraticCurveTo(0, -h * 0.62, w, -h * 0.35 - skew); g.bezierCurveTo(w * 0.95, h * 0.85, -w * 0.95, h * 0.85, -w, -h * 0.35 + skew); g.closePath();
    g.fillStyle = '#6d1420'; g.fill(); g.save(); g.clip();
    g.fillStyle = '#ff7383'; g.beginPath(); g.ellipse(0, h * 0.62, w * 0.62, h * 0.42, 0, 0, 7); g.fill();
    if (teeth) { g.fillStyle = '#fff'; g.fillRect(-w, -h, 2 * w, h * 0.78); }
    g.restore(); g.stroke();
  };
  if (talk && (talk[0] > 0.08)) { const [a, b] = talk; open(30 + 34 * b + a * 10, 20 + a * 74, a > 0.3); g.restore(); return; }
  const line = (...p) => { g.beginPath(); g.moveTo(p[0], p[1]); g.quadraticCurveTo(p[2], p[3], p[4], p[5]); g.stroke(); };
  if (kind === 'laugh') open(98, 118 + Math.sin(t * 24) * 16);
  else if (kind === 'grin') open(74, 66);
  else if (kind === 'gasp') { g.fillStyle = '#6d1420'; g.beginPath(); g.ellipse(0, 12, 31, 47, 0, 0, 7); g.fill(); g.stroke(); g.fillStyle = '#ff7383'; g.beginPath(); g.ellipse(0, 40, 18, 12, 0, 0, 7); g.fill(); }
  else if (kind === 'smallO') { g.fillStyle = '#6d1420'; g.beginPath(); g.ellipse(0, 6, 20, 27, 0, 0, 7); g.fill(); g.stroke(); }
  else if (kind === 'wail') open(66, 78 + Math.sin(t * 17) * 10, 0);
  else if (kind === 'teeth') { g.fillStyle = '#fff'; g.beginPath(); g.roundRect(-62, -24, 124, 48, 18); g.fill(); g.stroke(); g.lineWidth = 5; g.beginPath(); g.moveTo(-58, 0); g.lineTo(58, 0); for (const x of [-34, -10, 14, 38]) { g.moveTo(x, -20); g.lineTo(x, 20); } g.stroke(); }
  else if (kind === 'wobble') { g.beginPath(); for (let x = -40; x <= 40; x += 4) g.lineTo(x, Math.sin(x * 0.17 + t * 9) * 5 + Math.abs(x) * 0.18 - 4); g.stroke(); }
  else if (kind === 'smile') line(-50, -12, 0, 40, 50, -12);
  else if (kind === 'smirk') line(-34, 6, 18, 22, 52, -18);
  else if (kind === 'firm') line(-38, 0, 6, 8, 40, -7);
  else line(-28, 0, 0, 4, 28, 0);
  g.restore();
}

export function drawFace(g, expr, d, t, talk) {
  let e = EXPR[expr] ?? EXPR.neutral;
  if (d.was && d.was.w < 1) { // one feeling melts into the next, with a blink in the middle
    const a = EXPR[d.was.expr] ?? EXPR.neutral, w = d.was.w * d.was.w * (3 - 2 * d.was.w), b = e, m = (x, y) => x + (y - x) * w;
    e = { ...(w < 0.5 ? a : b), o: m(a.o ?? 0.9, b.o ?? 0.9) * (0.25 + 0.75 * Math.abs(2 * w - 1)), i: m(a.i ?? 1, b.i ?? 1), brow: [m(a.brow[0], b.brow[0]), m(a.brow[1], b.brow[1])], blush: m(a.blush ?? 0, b.blush ?? 0) };
  }
  { const n = Math.floor((t + (d.phase ?? 0)) / 1.15), q = Math.min(((t + (d.phase ?? 0)) / 1.15 - n) * 12, 1), at = (k) => [((Math.sin(k * 91.7) * 43758.5) % 1) * 0.22, ((Math.sin(k * 57.3) * 24634.6) % 1) * 0.16], a = at(n - 1), b = at(n), g0 = d.look ?? [0, 0]; d = { ...d, look: [g0[0] + a[0] + (b[0] - a[0]) * q, g0[1] + a[1] + (b[1] - a[1]) * q] }; } // eyes dart, they never glide
  g.clearRect(0, 0, 512, 512);
  const beat = (t + (d.phase ?? 0)) % 2.7, open = beat < 0.16 && !e.star && expr !== 'shocked' ? Math.abs(beat - 0.08) / 0.08 : 1;
  if (e.blush) for (const s of [-1, 1]) { const q = g.createRadialGradient(256 + s * 158, 318, 0, 256 + s * 158, 318, 56); q.addColorStop(0, `rgba(255,70,80,${e.blush})`); q.addColorStop(1, 'rgba(255,70,80,0)'); g.fillStyle = q; g.fillRect(256 + s * 158 - 56, 262, 112, 112); }
  if (d.nose) { const q = g.createRadialGradient(256, 306, 0, 256, 306, 30); q.addColorStop(0, 'rgba(255,60,60,.8)'); q.addColorStop(1, 'rgba(255,60,60,0)'); g.fillStyle = q; g.fillRect(226, 276, 60, 60); }
  if (d.bruise) { g.fillStyle = 'rgba(96,40,120,.42)'; g.beginPath(); g.ellipse(146, 318, 42, 26, 0.3, 0, 7); g.fill(); g.strokeStyle = 'rgba(150,20,30,.85)'; g.lineWidth = 5; for (const k of [0, 1, 2]) { g.beginPath(); g.moveTo(346 + k * 15, 306); g.lineTo(336 + k * 15, 334); g.stroke(); } }
  for (const s of [-1, 1]) {
    eye(g, s, e, d, open, t);
    const [tilt, lift] = e.brow, up = lift - (talk ? talk[0] * 13 : 0); g.save(); g.translate(256 + s * 98, 128 + up); g.rotate(s * -tilt); g.fillStyle = d.brow ?? K; // tilt > 0 pulls the inner ends down
    g.beginPath(); g.moveTo(-s * 58, 9); g.quadraticCurveTo(0, -20, s * 60, -3); g.quadraticCurveTo(0, 6, -s * 56, 27); g.closePath(); g.fill(); g.restore();
    if (e.stream) { const q = g.createLinearGradient(0, 280, 0, 470); q.addColorStop(0, 'rgba(120,205,255,.95)'); q.addColorStop(1, 'rgba(190,235,255,.5)'); g.fillStyle = q; g.beginPath(); g.roundRect(256 + s * 104 - 17 + Math.sin(t * 12) * 2, 288, 34, 190, 14); g.fill(); }
    if (e.tear) { g.fillStyle = '#9fdcff'; g.beginPath(); g.ellipse(256 + s * 172, 246 + ((t * 60) % 26), 12, 17, s * 0.5, 0, 7); g.fill(); }
  }
  if (d.scar) { // a slash through one eye
    const x = 256 + (d.scarSide ?? 1) * 98, cutAt = (y0, y1, w, c) => { g.fillStyle = c; g.beginPath(); g.moveTo(x + 30, y0); g.quadraticCurveTo(x + 8 + w, (y0 + y1) / 2, x - 24, y1); g.quadraticCurveTo(x + 8 - w, (y0 + y1) / 2, x + 30, y0); g.fill(); };
    for (const [y0, y1] of [[106, 186], [292, 372]]) { cutAt(y0, y1, 17, '#7a1826'); cutAt(y0 + 8, y1 - 8, 8, '#d8576a'); } // above and below the eye, so the eye stays readable
  }
  mouth(g, e.m, talk, t);
  if (e.sweat) { const y = 118 + ((t * 40) % 40); g.fillStyle = '#a8e2ff'; g.strokeStyle = '#3f8fc4'; g.lineWidth = 4; g.beginPath(); g.moveTo(424, y - 34); g.quadraticCurveTo(452, y + 6, 424, y + 14); g.quadraticCurveTo(396, y + 6, 424, y - 34); g.fill(); g.stroke(); }
  if (e.vein) { g.strokeStyle = '#d8232f'; g.lineWidth = 9; g.lineCap = 'round'; for (const [a, b] of [[1, 1], [-1, 1], [1, -1], [-1, -1]]) { g.beginPath(); g.moveTo(420 + a * 7, 92 + b * 24); g.quadraticCurveTo(420 + a * 8, 92 + b * 8, 420 + a * 25, 92 + b * 7); g.stroke(); } }
}

export function faceTexture() {
  const g = makeCanvas(512), tex = new T.CanvasTexture(g.canvas);
  tex.colorSpace = T.SRGBColorSpace; tex.anisotropy = 4;
  return { g, tex };
}
