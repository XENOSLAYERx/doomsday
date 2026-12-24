// Headless preview renderer for Bedrock geometry + textures + animations.
// usage: node render.mjs jobs.json   (see tools/gen/preview.py)
import { createRequire } from 'module';
import fs from 'fs'; import path from 'path'; import http from 'http';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const jobs = JSON.parse(fs.readFileSync(process.argv[2]));
const threeDir = path.join(import.meta.dirname, '../../node_modules/three');
const srv = http.createServer((q, s) => {
  const u = new URL(q.url, 'http://x').pathname;
  if (u === '/') { s.setHeader('content-type', 'text/html'); return s.end('<canvas id=c></canvas><script type="importmap">{"imports":{"three":"/three/build/three.module.js"}}</script><script type=module src=/page.js></script>'); }
  const f = u === '/page.js' ? path.join(import.meta.dirname, 'page.js') : path.join(threeDir, u.replace('/three/', ''));
  s.setHeader('content-type', 'text/javascript'); fs.createReadStream(f).on('error', () => { s.statusCode = 404; s.end(); }).pipe(s);
}).listen(0);
const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'] });
const p = await b.newPage(); p.on('pageerror', e => console.error('PAGE', e.message)); p.on('console', m => m.type() === 'error' && console.error(m.text()));
await p.goto(`http://127.0.0.1:${srv.address().port}/`); await p.waitForFunction('window.ready');
for (const j of jobs) {
  for (const it of j.items) { it.tex = 'data:image/png;base64,' + fs.readFileSync(it.texture).toString('base64'); }
  const url = await p.evaluate(j => window.renderJob(j), j);
  fs.mkdirSync(path.dirname(j.out), { recursive: true });
  fs.writeFileSync(j.out, Buffer.from(url.split(',')[1], 'base64'));
}
await b.close(); srv.close();
