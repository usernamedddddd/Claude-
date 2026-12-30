// node render.mjs <job.json>...: draws each job's frames as f_0000.png beside its job.json ("only": one frame).
import fs from "node:fs";
import path from "node:path";
import { bundle } from "@remotion/bundler";
import { openBrowser, renderFrames, selectComposition } from "@remotion/renderer";

const here = import.meta.dirname, jobs = process.argv.slice(2);
const browserExecutable = process.env.STUDIO_CHROME;
const base = { browserExecutable, chromeMode: "chrome-for-testing", chromiumOptions: { gl: "swangle" }, timeoutInMilliseconds: 240000 };
const serveUrl = await bundle({ entryPoint: path.join(here, "src/index.tsx") });
const browser = await openBrowser("chrome", { browserExecutable, chromeMode: base.chromeMode, chromiumOptions: base.chromiumOptions });
let failed = 0;
for (const file of jobs) {
  const job = JSON.parse(fs.readFileSync(file, "utf8")), dir = path.dirname(file), tmp = path.join(dir, "raw"), errs = [];
  const o = { ...base, serveUrl, puppeteerInstance: browser, inputProps: { job } };
  try {
    const composition = await selectComposition({ ...o, id: "Shot" });
    const only = job.only === undefined ? null : job.only * (job.sub ?? 1);
    const want = only === null ? composition.durationInFrames : 1;
    await renderFrames({ ...o, composition, frameRange: only === null ? null : [only, only], concurrency: only === null ? 2 : 1, imageFormat: "png", outputDir: tmp,
      onStart: () => {}, onFrameUpdate: () => {}, onBrowserLog: (l) => l.type === "error" && errs.push(l.text) })
      .catch((e) => { if (!/No target with given id/.test(String(e)) || fs.readdirSync(tmp).length !== want) throw e; });  // Chrome closing a tab twice after the last frame is harmless
    const names = fs.readdirSync(tmp);
    // Remotion pads numbers to the clip length; the pipeline wants f_%04d
    for (const n of names) fs.renameSync(path.join(tmp, n), path.join(dir, `f_${String(only === null ? +n.match(/\d+/)[0] : job.only).padStart(4, "0")}.png`));
    if (errs.length) throw new Error(errs.join("\n"));
  } catch (e) { failed++; console.error(`${file}: ${(e.stack ?? e).toString().slice(0, 1500)}`); }
  fs.rmSync(tmp, { recursive: true, force: true });
}
await browser.close({ silent: true });
fs.rmSync(serveUrl, { recursive: true, force: true });
process.exit(failed ? 1 : 0);
