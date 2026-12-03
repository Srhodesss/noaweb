// Renders PNGs from the logo SVGs with headless Chromium. Run from the repo root:
//   node brand/logo/src/render_logo.js
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const DIR = path.resolve(__dirname, '..');
const svg = f => fs.readFileSync(path.join(DIR, f), 'utf8');
const ratio = f => { const m = svg(f).match(/viewBox="0 0 ([\d.]+) ([\d.]+)"/); return [+m[1], +m[2]]; };
(async () => {
  const b = await chromium.launch();
  async function shot(out, W, H, body, transparent) {
    const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
    await p.setContent(`<!doctype html><html><head><style>html,body{margin:0;width:${W}px;height:${H}px;${transparent ? 'background:transparent' : ''}}</style></head><body>${body}</body></html>`);
    await p.screenshot({ path: path.join(DIR, out), omitBackground: !!transparent });
    await p.close();
  }
  const img = (f, w, h, x = 0, y = 0) => `<img src="data:image/svg+xml;base64,${Buffer.from(svg(f)).toString('base64')}" style="position:absolute;left:${x}px;top:${y}px;width:${w}px;height:${h}px">`;
  // Full logo, transparent, 4000 px wide
  const [lw, lh] = ratio('noa-logo.svg'); const H4 = Math.round(4000 * lh / lw);
  await shot('png/noa-logo-4000.png', 4000, H4, img('noa-logo.svg', 4000, H4), true);
  await shot('png/noa-logo-white-4000.png', 4000, H4, img('noa-logo-white.svg', 4000, H4), true);
  await shot('png/noa-logo-black-4000.png', 4000, H4, img('noa-logo-black.svg', 4000, H4), true);
  // Logo on brand backgrounds, 2400 x 1200, clear space around it
  for (const [out, f, bg] of [['png/noa-logo-on-light-2400.png', 'noa-logo.svg', '#E9EBEA'], ['png/noa-logo-on-dark-2400.png', 'noa-logo-white.svg', '#1C1F22']]) {
    const w = 1500, h = Math.round(w * lh / lw);
    await shot(out, 2400, 1200, `<div style="position:absolute;inset:0;background:${bg}"></div>` + img(f, w, h, 450, Math.round((1200 - h) / 2)));
  }
  // Symbol, transparent, 2048 px square
  for (const [out, f] of [['png/noa-symbol-2048.png', 'noa-symbol.svg'], ['png/noa-symbol-white-2048.png', 'noa-symbol-white.svg'], ['png/noa-symbol-black-2048.png', 'noa-symbol-black.svg']])
    await shot(out, 2048, 2048, img(f, 2048, 2048), true);
  // App icons: graphite symbol on mineral grey, symbol at 62% of the tile, optically centred
  for (const [out, s] of [['icons/app-icon-1024.png', 1024], ['icons/icon-512.png', 512], ['icons/icon-192.png', 192], ['icons/apple-touch-icon.png', 180]]) {
    const k = Math.round(s * 0.62), o = Math.round((s - k) / 2);
    await shot(out, s, s, `<div style="position:absolute;inset:0;background:#E9EBEA"></div>` + img('noa-symbol.svg', k, k, o, o));
  }
  // Favicons: transparent, the padded favicon artwork
  for (const [out, s] of [['icons/favicon-32.png', 32], ['icons/favicon-16.png', 16], ['icons/favicon-48.png', 48]])
    await shot(out, s, s, img('favicon.svg', s, s), true);
  await b.close();
})();
