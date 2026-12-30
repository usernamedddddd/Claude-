// Our cast in the skill's drawing style: a CharacterSpec (studio/models.py) becomes an Outfit plus hair and clothes.
import { Extra, Expr, Outfit, Pen, mix, shade } from "./skill/toon";

export type Spec = { name: string; skin: string; hair: string; hair_style: string; accent: string; eye: string; body: string; accessory: string;
  shirt: string; outfit: string; pants: string; shoes: string; wear: string[]; long_sleeves: boolean };
type P2 = [number, number];

export const outfit = (c: Spec): Outfit => ({
  jacket: c.accessory === "lab_coat" ? "#eef1f4" : c.shirt || c.outfit, pants: c.pants || "#3b3f52", boots: c.shoes || "#4a3426", skin: c.skin,
  hat: c.accessory === "cap" ? "cap" : c.hair_style === "bald" ? null : "hair", cap: c.accent, hair: c.hair,
  buttons: c.accessory === "lab_coat" ? c.accent : undefined, build: c.body === "small" ? "kid" : "adult",
});

export const EXPR: Record<string, Expr> = { neutral: "plain", happy: "smile_closed", scared: "nervous", shocked: "shock", angry: "angry", sad: "sad", sleeping: "asleep", glowing: "plain" };

const ring = (n: number, a0: number, a1: number, f: (a: number, i: number) => void) => {
  for (let i = 0; i < n; i++) f(((a0 + ((a1 - a0) * i) / (n - 1)) * Math.PI) / 180, i);
};

/** hair, scarf, hood, glasses ... for one character; `glow` lights the eyes */
export const extras = (c: Spec, glow: boolean): Extra => (p: Pen, part, g) => {
  const { cx, cy, a, b, u, chin, bot, ta, facing: f, side } = g, W = new Set(c.wear), hs = c.hair_style, dark = shade(c.hair, 0.72);
  const back = side ? -1 : 0;
  if (part === "body") {
    p.clip(g.clip, () => {
      if (W.has("stripes")) for (let y = chin + 10 * u; y < bot; y += 17 * u) p.stroke([[cx - 1.2 * ta, y], [cx + 1.2 * ta, y]], 5 * u, c.accent);
      if (c.accessory === "lab_coat") { p.stroke([[cx + f * 2 * u, chin], [cx + f * 2 * u, bot]], 2 * u, "#8c98a6"); p.poly([[cx - 12 * u, chin - 12 * u], [cx + 12 * u, chin - 12 * u], [cx, chin + 24 * u]], c.accent, 2 * u); }
      if (W.has("backpack")) for (const s of side ? [-0.3] : [-0.62, 0.62]) p.band([[cx + s * ta, chin - 20 * u], [cx + s * ta, chin + 50 * u]], c.accent, 8 * u, 1.6 * u);
    });
    if (W.has("backpack") && side) p.ell(cx - 1.15 * ta, (chin + bot) / 2 - 6 * u, 15 * u, 30 * u, c.accent, 4 * u);
    if (W.has("hood")) p.poly([[cx - 0.95 * ta, chin + 16 * u], [cx - 0.8 * ta, chin - 4 * u], [cx + 0.8 * ta, chin - 4 * u], [cx + 0.95 * ta, chin + 16 * u], [cx, chin + 26 * u]], shade(c.shirt || c.outfit, 0.86), 3.4 * u);
    if (W.has("scarf")) {
      const x = cx + (side ? -0.45 : 0.42) * ta;
      p.poly([[x - 9 * u, chin + 8 * u], [x + 9 * u, chin + 8 * u], [x + 13 * u, chin + 62 * u], [x - 7 * u, chin + 64 * u]], shade(c.accent, 0.86), 3.4 * u);
      p.poly(ell(cx, chin + 7 * u, 0.98 * ta, 13 * u), c.accent, 3.8 * u);
      p.stroke([[cx - 0.6 * ta, chin + 9 * u], [cx + 0.55 * ta, chin + 12 * u]], 1.8 * u, shade(c.accent, 0.7));
    }
  } else if (part === "head_back") {
    if (W.has("hood")) p.poly(ell(cx + back * 14 * u, chin - 4 * u, 42 * u, 22 * u), shade(c.shirt || c.outfit, 0.72), 3.6 * u);
    if (hs === "long") {
      const w = side ? 0.82 : 1.13, x = cx + back * 22 * u;
      p.poly([[x - w * a, cy - 10 * u], [x - w * a - 4 * u, chin + 44 * u], [x - 0.4 * a, chin + 54 * u], [x + 0.4 * a, chin + 54 * u], [x + (side ? 0.5 : w) * a + 4 * u, chin + (side ? 20 : 44) * u], [x + w * a, cy - 10 * u]], c.hair, 5 * u);
    }
    if (hs === "bun") p.ell(cx + back * 34 * u, cy - 1.18 * b, 24 * u, 21 * u, c.hair, 4.6 * u);
    if (hs === "curly") ring(9, 168, 372, (t) => p.ell(cx + back * 6 * u + 1.0 * a * Math.cos(t), cy - 8 * u + 1.0 * b * Math.sin(t), 19 * u, 18 * u, dark, 4.4 * u));
  } else {
    if (hs === "curly" && c.accessory !== "cap") {
      ring(7, 198, 342, (t, i) => p.ell(cx + back * 8 * u + 0.8 * a * Math.cos(t), cy - 6 * u + 0.86 * b * Math.sin(t), (17 + (i % 2) * 3) * u, 16 * u, c.hair, 3.4 * u));
      ring(5, 215, 325, (t) => p.ell(cx + back * 8 * u + 0.6 * a * Math.cos(t), cy - 8 * u + 0.72 * b * Math.sin(t), 17 * u, 14 * u, c.hair, 0));
    }
    if (hs === "spiky" && c.accessory !== "cap") {
      const pts: P2[] = [];
      for (let i = 0; i <= 12; i++) { const t = ((196 + (148 * i) / 12) * Math.PI) / 180, r = i % 2 ? 1.28 : 0.98; pts.push([cx + r * a * Math.cos(t), cy + r * b * Math.sin(t)]); }
      pts.push([cx + 0.5 * a, cy - 0.42 * b], [cx, cy - 0.5 * b], [cx - 0.5 * a, cy - 0.42 * b]);
      p.poly(pts, c.hair, 4 * u);
    }
    const eyes: P2[] = side ? [[cx + 27 * u, cy]] : [-1, 1].map((s) => [cx + 7 * u * f + s * 13 * u, cy] as P2);
    if (W.has("tired")) for (const [x, y] of eyes) p.arc(x, y + 6 * u, 8 * u, 4 * u, 25, 155, 2.6 * u, mix(c.skin, "#4b2f55", 0.55));
    if (glow) for (const [x, y] of eyes) { p.ell(x, y, 11 * u, 11 * u, c.eye === "#1D1D2B" ? "#9fe8ff" : c.eye, 2.4 * u); p.dot(x, y, 6 * u, "#ffffff"); }
    if (W.has("glasses") || c.accessory === "glasses") {
      for (const [x, y] of eyes) p.ell(x, y, 12.5 * u, 11.5 * u, null, 2.6 * u);
      if (!side) p.stroke([[eyes[0][0] + 12 * u, cy], [eyes[1][0] - 12 * u, cy]], 2.6 * u);
    }
    if (W.has("headphones") || c.accessory === "headphones") {
      p.arc(cx, cy, 1.1 * a, 1.12 * b, 190, 350, 7 * u, "#241726"); p.arc(cx, cy, 1.1 * a, 1.12 * b, 192, 348, 3.4 * u, c.accent);
      for (const s of side ? [0] : [-1, 1]) p.ell(cx + s * 1.06 * a, cy + 2 * u, 10 * u, 16 * u, c.accent, 4 * u);
    }
  }
};
const ell = (cx: number, cy: number, rx: number, ry: number): P2[] => Array.from({ length: 40 }, (_, i) => [cx + rx * Math.cos((i * Math.PI) / 20), cy + ry * Math.sin((i * Math.PI) / 20)] as P2);
