// node render.mjs <jobs.json>: [{..shot, out: "clip.mp4"} | {..shot, still: [frame, "file.jpg"]}]. Prints one JSON line per shot.
// STUDIO_GPU=1 uses the machine's graphics card; without it SwiftShader draws on the CPU, which works anywhere.
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { chromium } from 'playwright-core';

const here = import.meta.dirname, jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), MIME = { '.js': 'text/javascript', '.json': 'application/json', '.ttf': 'font/ttf' };
const page0 = `<!doctype html><script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js","three/addons/":"/node_modules/three/examples/jsm/"}}</script><canvas></canvas><script type="module" src="/src/stage.js"></script>`;
let sink = null;
const server = http.createServer((q, r) => {
  if (q.method === 'POST') { const c = []; q.on('data', (d) => c.push(d)).on('end', () => Promise.resolve(sink(Buffer.concat(c))).then(() => r.end(), () => { r.statusCode = 500; r.end(); })); return; }
  const file = path.join(here, path.normalize(q.url.split('?')[0]));
  if (q.url === '/') { r.setHeader('content-type', 'text/html'); return r.end(page0); }
  if (!file.startsWith(here) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) { r.statusCode = 404; return r.end(); }
  r.setHeader('content-type', MIME[path.extname(file)] ?? 'application/octet-stream'); fs.createReadStream(file).pipe(r);
}).listen(0, '127.0.0.1');
await new Promise((ok) => server.once('listening', ok));
const gpu = process.env.STUDIO_GPU === '1', exe = process.env.STUDIO_CHROME || ['/opt/pw-browsers/chromium', '/usr/bin/google-chrome', '/usr/bin/chromium'].find((p) => fs.existsSync(p) && fs.statSync(p).isFile());
const browser = await chromium.launch({ ...(exe ? { executablePath: exe } : { channel: 'chrome' }), args: gpu ? ['--enable-gpu', '--ignore-gpu-blocklist'] : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage(), errs = [];
page.setDefaultTimeout(300000);
page.on('pageerror', (e) => errs.push(String(e))); page.on('console', (m) => { if (m.type() === 'error' && !/favicon/.test(m.text() + m.location().url)) errs.push(m.text()); });
await page.goto(`http://127.0.0.1:${server.address().port}/`);
await page.waitForFunction('window.stage', null, { timeout: 60000 }).catch(() => { console.error('stage did not start: ' + errs.join('\n')); process.exit(1); });
if (jobs === 'words') { console.log(JSON.stringify(await page.evaluate('stage.words'))); await browser.close(); process.exit(0); }
let failed = 0;
for (const job of jobs) {
  const t0 = Date.now(), { out, still, check, ...shot } = job; errs.length = 0;
  try {
    if (check) { const found = await page.evaluate((j) => stage.check(j), shot); if (errs.length) throw new Error(errs.join('\n')); console.log(JSON.stringify({ ok: true, shot: check, found, frames: shot.frames })); continue; }
    await page.evaluate((j) => stage.loadShot(j), shot);
    if (still) { sink = (b) => fs.writeFileSync(still[1], b); await page.evaluate((i) => stage.shoot(i), still[0]); if (errs.length) throw new Error(errs.join('\n')); }
    else {
      const tmp = out + '.part.mp4', ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'mjpeg', '-framerate', String(shot.fps), '-i', '-', '-vf', 'scale=in_range=pc:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-r', String(shot.fps), tmp], { stdio: ['pipe', 'inherit', 'pipe'] });
      let log = ''; ff.stderr.on('data', (d) => (log += d)); ff.stdin.on('error', () => {});
      const done = new Promise((ok, no) => ff.on('close', (c) => (c ? no(new Error('ffmpeg: ' + log)) : ok())));
      sink = (b) => new Promise((ok) => (ff.stdin.write(b) ? ok() : ff.stdin.once('drain', ok)));
      for (let i = 0; i < shot.frames; i++) { await page.evaluate((n) => stage.shoot(n), i); if (errs.length) { ff.kill(); throw new Error(errs.join('\n')); } }
      ff.stdin.end(); await done; fs.renameSync(tmp, out); // atomic: a crash never leaves a half clip that looks done
    }
    console.log(JSON.stringify({ ok: true, out: out ?? still[1], frames: still ? 1 : shot.frames, seconds: (Date.now() - t0) / 1000 }));
  } catch (e) { failed++; console.log(JSON.stringify({ ok: false, out: out ?? still?.[1], error: String(e.message ?? e).slice(0, 1500) })); }
}
await browser.close(); server.close(); process.exit(failed ? 1 : 0);
