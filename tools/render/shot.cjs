// Render scene JSON files to PNG.
// usage: node shot.cjs <port> <out dir> <scene.json relative to this folder>...
// Serve this folder first: python3 -m http.server <port>
const path = require('path');
const { chromium } = require('playwright');
(async () => {
  const [port, out, ...scenes] = process.argv.slice(2);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const p = await b.newPage({ viewport: { width: 1600, height: 1000 } });
  p.on('pageerror', e => console.log('err:', e.message));
  for (const s of scenes) {
    await p.goto(`http://127.0.0.1:${port}/scene.html?scene=${s}`);
    await p.waitForFunction(() => window.__done === true, null, { timeout: 180000 });
    const name = path.basename(s, '.json') + '.png';
    await p.screenshot({ path: path.join(out, name) });
    console.log('ok', name);
  }
  await b.close();
})();
