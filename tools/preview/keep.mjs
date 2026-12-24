// Offline look at the generated fortress (not an in-game capture): node tools/preview/keep.mjs
import fs from 'node:fs'; import path from 'node:path'; import http from 'node:http'; import { createRequire } from 'node:module';
const root = path.join(import.meta.dirname, '../..'), pw = createRequire(import.meta.url)('playwright');
const three = path.join(root, 'node_modules/three/build');
const raw = fs.readFileSync(path.join(root, 'build/keep.npy')), hl = raw.readUInt16LE(8), data = raw.subarray(10 + hl), pal = JSON.parse(fs.readFileSync(path.join(root, 'build/keep_pal.json')));
const COL = { deepslate_tiles: '#34343a', deepslate_bricks: '#45454b', polished_deepslate: '#4a4a50', cobbled_deepslate: '#4d4d54', polished_blackstone_bricks: '#302b33', polished_blackstone: '#363039', blackstone: '#2a2428', gilded_blackstone: '#6b5130', chiseled_deepslate: '#37373b', black_concrete: '#15171c', obsidian: '#140f1f', crying_obsidian: '#3a1670', gold_block: '#f2c53d', emerald_block: '#2fc25c', iron_block: '#c9c9c9', green_stained_glass: '#2f8f3f', lime_stained_glass: '#7fe03a', yellow_stained_glass: '#f0dc4a', black_stained_glass: '#16161a', cyan_stained_glass: '#2f9aa0', purple_stained_glass: '#8a3fc0', orange_stained_glass: '#e08a30', sea_lantern: '#d8f2ea', verdant_froglight: '#cdf0c0', iron_bars: '#77777c', grass_block: '#567a3a', soul_lantern: '#6fe0e8', bookshelf: '#8a6a3c', green_concrete: '#3f6a28', polished_blackstone_brick_stairs: '#3a343d', polished_deepslate_stairs: '#56565d', polished_blackstone_brick_slab: '#3a343d', dark_oak_log: '#3c2c18', dark_oak_leaves: '#2f5a22', amethyst_block: '#8b62c0', waxed_copper: '#c1694f' };
const srv = http.createServer((q, r) => { const u = q.url.split('?')[0]; if (u === '/') { r.setHeader('content-type', 'text/html'); r.end('<script type="importmap">{"imports":{"three":"/three.module.js"}}</script><body style="margin:0">'); } else if (u === '/keep.bin') r.end(data); else { r.setHeader('content-type', 'text/javascript'); r.end(fs.readFileSync(path.join(three, path.basename(u)))); } }).listen(0);
const b = await pw.chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage({ viewport: { width: 1500, height: 1000 } });
p.on('console', (m) => m.type() === 'error' && console.log(m.text())); p.on('pageerror', (e) => console.log(e.message));
await p.goto(`http://localhost:${srv.address().port}/`);
await p.evaluate(async ({ pal, COL }) => {
  const T = await import('three'), W = 96, H = 80, D = 96, v = new Int32Array(await (await fetch('/keep.bin')).arrayBuffer()), at = (x, y, z) => (x < 0 || y < 0 || z < 0 || x >= W || y >= H || z >= D ? -1 : v[x * H * D + y * D + z]);
  const op = (i) => i > 0 && !/glass|bars|lantern|slab|stairs|ladder/.test(pal[i]);
  window.shot = (cam, look, cut, fov = 45) => {
    const s = new T.Scene(); s.background = new T.Color('#8fa3ad'); s.add(new T.HemisphereLight('#dfeaf2', '#4a4640', 2.2)); const sun = new T.DirectionalLight('#fff2dd', 2.4); sun.position.set(60, 120, 90); s.add(sun);
    const pos = [], col = [], c = new T.Color(), nrm = [], F = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]];
    const inb = (x, y, z) => !cut || !cut(x, y, z);
    for (let x = 0; x < W; x++) for (let y = 0; y < H; y++) for (let z = 0; z < D; z++) {
      const i = at(x, y, z); if (i <= 0 || !inb(x, y, z) || pal[i] === 'air') continue; const n = pal[i]; if (n === 'ladder') continue;
      const h = /slab/.test(n) ? .5 : 1;
      for (const [dx, dy, dz] of F) { if (op(at(x + dx, y + dy, z + dz)) && inb(x + dx, y + dy, z + dz)) continue; c.set(COL[n] ?? '#ff00ff'); const j = (0.93 + ((x * 7 + y * 13 + z * 5) % 5) * .035) * (dy > 0 ? 2.1 : dy < 0 ? .7 : dz ? 1.65 : 1.2); if (/lantern|froglight|glass/.test(n)) c.multiplyScalar(1.25); else c.multiplyScalar(j);
        const u = [dy || dz ? 1 : 0, dx ? 1 : 0, 0], w = [0, dz ? 1 : 0, dx || dy ? 1 : 0]; if (dz) { u[1] = 0; } if (dx) { u[0] = 0; } const o = [x + (dx > 0 ? 1 : 0), y + (dy > 0 ? h : 0), z + (dz > 0 ? 1 : 0)]; const q = (a, b2) => [o[0] + u[0] * a + w[0] * b2, o[1] + (u[1] * a + w[1] * b2) * h, o[2] + u[2] * a + w[2] * b2];
        for (const [a, b2] of [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]) { pos.push(...q(a, b2)); col.push(c.r, c.g, c.b); nrm.push(dx, dy, dz); } }
    }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new T.Float32BufferAttribute(col, 3)); g.setAttribute('normal', new T.Float32BufferAttribute(nrm, 3)); s.add(new T.Mesh(g, new T.MeshBasicMaterial({ vertexColors: true, side: T.DoubleSide })));
    const r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(1500, 1000); document.body.replaceChildren(r.domElement); const k = new T.PerspectiveCamera(fov, 1.5, .1, 500); k.position.set(...cam); k.lookAt(...look); r.render(s, k); const n = pos.length / 18; r.dispose(); return n;
  };
}, { pal, COL });
fs.mkdirSync(path.join(root, 'build/preview'), { recursive: true });
const shots = { keep_out: ['[-48,70,165]', '[48,26,44]', 'null'], keep_front: ['[48,24,128]', '[48,34,20]', 'null', 55], keep_hall: ['[48,12.5,39.5]', '[48,15,13]', 'null', 75], keep_cut: ['[150,60,60]', '[48,24,34]', '(x)=>x>47'] , keep_yard: ['[70,40,92]', '[16,10,46]', 'null', 60]};
for (const [n, [c, l, cut, f]] of Object.entries(shots)) { const q = await p.evaluate(`shot(${c},${l},${cut},${f ?? 45})`); await p.screenshot({ path: path.join(root, `build/preview/${n}.png`) }); console.log(n, q, 'faces'); }
await b.close(); srv.close();
