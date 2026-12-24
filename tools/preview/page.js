import * as T from 'three';
const D = Math.PI / 180;
const M = { sin: a => Math.sin(a * D), cos: a => Math.cos(a * D), abs: Math.abs, clamp: (a, l, h) => Math.min(h, Math.max(l, a)), min: Math.min, max: Math.max, sqrt: Math.sqrt, pow: Math.pow, exp: Math.exp, mod: (a, b) => a % b, lerp: (a, b, t) => a + (b - a) * t, floor: Math.floor, random: (a = 0, b = 1) => (a + b) / 2, pi: Math.PI };
const cache = {};
function ev(e, q) {
  if (typeof e === 'number') return e;
  const js = cache[e] ||= new Function('M', 'Q', 'return (' + String(e).toLowerCase().replace(/\bmath\./g, 'M.').replace(/\b(?:q|query)\.property\('([^']+)'\)/g, (_, a) => `(Q["${a}"]??0)`).replace(/\b(?:q|query|v|variable|c|context)\.([a-z_]+)(\((?:[^()]*)\))?/g, (_, a) => `(Q.${a}??0)`) + ')');
  return +js(M, q);
}
const vec = (v, q) => Array.isArray(v) ? v.map(x => ev(x, q)) : [ev(v, q), ev(v, q), ev(v, q)];
function channel(ch, t, q) {
  if (ch === undefined) return null;
  if (typeof ch !== 'object' || Array.isArray(ch)) return vec(ch, q);
  const ks = Object.keys(ch).map(Number).sort((a, b) => a - b), get = (k, s) => { const o = ch[Object.keys(ch).find(x => +x === k)]; return vec(o && o[s] !== undefined ? o[s] : (o.post ?? o.pre ?? o), q); };
  if (t <= ks[0]) return get(ks[0], 'pre'); if (t >= ks.at(-1)) return get(ks.at(-1), 'post');
  let i = 0; while (ks[i + 1] < t) i++;
  const f = (t - ks[i]) / (ks[i + 1] - ks[i]), a = get(ks[i], 'post'), b = get(ks[i + 1], 'pre');
  const smooth = k => { const o = ch[Object.keys(ch).find(x => +x === k)]; return o && o.lerp_mode === 'catmullrom'; };
  if (smooth(ks[i]) || smooth(ks[i + 1])) { const p = i > 0 ? get(ks[i - 1], 'post') : a, n = i + 2 < ks.length ? get(ks[i + 2], 'pre') : b; return a.map((x, k) => .5 * (2 * x + (b[k] - p[k]) * f + (2 * p[k] - 5 * x + 4 * b[k] - n[k]) * f * f + (3 * x - p[k] - 3 * b[k] + n[k]) * f * f * f)); }
  return a.map((x, k) => x + (b[k] - x) * f);
}
const tl = new T.TextureLoader();
async function build(it) {
  const tex = await tl.loadAsync(it.tex); tex.magFilter = tex.minFilter = T.NearestFilter; tex.colorSpace = T.SRGBColorSpace; tex.generateMipmaps = false; tex.flipY = false;
  const W = it.geo.description.texture_width, H = it.geo.description.texture_height;
  const mat = new T.ShaderMaterial({
    uniforms: { map: { value: tex }, sun: { value: new T.Vector3(.45, .8, -.75).normalize() }, op: { value: it.opacity ?? 1 }, tint: { value: new T.Vector3(...(it.tint || [1, 1, 1])) } }, side: it.blend ? T.FrontSide : T.DoubleSide, transparent: !!it.blend, depthWrite: !it.blend,
    vertexShader: 'varying vec2 u;varying vec3 n;void main(){u=uv;n=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `uniform sampler2D map;uniform vec3 sun,tint;uniform float op;varying vec2 u;varying vec3 n;void main(){vec4 c=texture2D(map,u);c.rgb*=tint;${it.blend ? 'if(c.a<.01)discard;gl_FragColor=vec4(pow(c.rgb,vec3(1./2.2)),c.a*op);' : 'if(c.r+c.g+c.b+c.a<.01)discard;float l=mix(1.,.5+.55*max(0.,dot(n,sun)),c.a);gl_FragColor=vec4(pow(c.rgb*l,vec3(1./2.2)),1.);'}}`
  });
  const root = new T.Group(), g = {}, q = { ...(it.q || {}) }, pose = {};
  for (const [a, t, wt] of it.anims || []) {
    q.anim_time = t; if (q.life_time === undefined) q.life_time = t;
    for (const [b, ch] of Object.entries(a.bones || {})) { const P = pose[b.toLowerCase()] ||= { r: [0, 0, 0], p: [0, 0, 0], s: [1, 1, 1] }; const w = wt ?? 1; const R = channel(ch.rotation, t, q), O = channel(ch.position, t, q), S = channel(ch.scale, t, q); if (R) P.r = P.r.map((x, i) => x + R[i] * w); if (O) P.p = P.p.map((x, i) => x + O[i] * w); if (S) P.s = P.s.map((x, i) => x * S[i]); }
  }
  for (const b of it.geo.bones) {
    const o = new T.Group(), P = pose[b.name.toLowerCase()] || { r: [0, 0, 0], p: [0, 0, 0], s: [1, 1, 1] }, pv = b.pivot || [0, 0, 0], par = b.parent && g[b.parent.toLowerCase()];
    const pp = par ? par.pv : [0, 0, 0], r = (b.rotation || [0, 0, 0]).map((x, i) => x + P.r[i]);
    o.position.set(-(pv[0] - pp[0] + P.p[0]), pv[1] - pp[1] + P.p[1], pv[2] - pp[2] + P.p[2]);
    o.rotation.set(-r[0] * D, -r[1] * D, r[2] * D, 'ZYX'); o.scale.set(...P.s.map(s => s || 1e-4));
    (par ? par.o : root).add(o); g[b.name.toLowerCase()] = { o, pv };
    if ((it.hide || []).includes(b.name)) continue;
    for (const c of b.cubes || []) {
      const f = c.inflate || 0, x0 = -(c.origin[0] + c.size[0]) - f, x1 = -c.origin[0] + f, y0 = c.origin[1] - f, y1 = c.origin[1] + c.size[1] + f, z0 = c.origin[2] - f, z1 = c.origin[2] + c.size[2] + f;
      // corners ordered: top-left, top-right, bottom-right, bottom-left in texture space
      const F = { north: [[x1, y1, z0], [x0, y1, z0], [x0, y0, z0], [x1, y0, z0], [0, 0, -1]], south: [[x0, y1, z1], [x1, y1, z1], [x1, y0, z1], [x0, y0, z1], [0, 0, 1]], east: [[x1, y1, z1], [x1, y1, z0], [x1, y0, z0], [x1, y0, z1], [1, 0, 0]], west: [[x0, y1, z0], [x0, y1, z1], [x0, y0, z1], [x0, y0, z0], [-1, 0, 0]], up: [[x1, y1, z1], [x0, y1, z1], [x0, y1, z0], [x1, y1, z0], [0, 1, 0]], down: [[x1, y0, z1], [x0, y0, z1], [x0, y0, z0], [x1, y0, z0], [0, -1, 0]] };
      const pos = [], nor = [], uv = [], idx = [];
      for (const [k, u] of Object.entries(c.uv)) { const [a, b2, c2, d, n] = F[k], i = pos.length / 3; pos.push(...a, ...b2, ...c2, ...d); nor.push(...n, ...n, ...n, ...n); const [U, V] = u.uv, [w, h] = u.uv_size, e = .02, su = Math.sign(w) * e, sv = Math.sign(h) * e; uv.push((U + su) / W, (V + sv) / H, (U + w - su) / W, (V + sv) / H, (U + w - su) / W, (V + h - sv) / H, (U + su) / W, (V + h - sv) / H); idx.push(...(k === 'up' ? [i, i + 2, i + 1, i, i + 3, i + 2] : [i, i + 1, i + 2, i, i + 2, i + 3])); }
      const G = new T.BufferGeometry(); G.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); G.setAttribute('normal', new T.Float32BufferAttribute(nor, 3)); G.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); G.setIndex(idx);
      const m = new T.Mesh(G, mat); let holder = o;
      if (c.rotation) { const cp = c.pivot || [0, 0, 0], h = new T.Group(); h.position.set(-(cp[0] - pv[0]), cp[1] - pv[1], cp[2] - pv[2]); h.rotation.set(-c.rotation[0] * D, -c.rotation[1] * D, c.rotation[2] * D, 'ZYX'); o.add(h); m.position.set(cp[0], -cp[1], -cp[2]); holder = h; } else m.position.set(pv[0], -pv[1], -pv[2]);
      holder.add(m);
    }
  }
  root.position.set(...(it.pos || [0, 0, 0])); root.rotation.y = (it.yaw || 0) * D; root.scale.setScalar(it.scale || 1);
  return root;
}
const cv = document.getElementById('c'); const R = new T.WebGLRenderer({ canvas: cv, antialias: true, preserveDrawingBuffer: true });
window.renderJob = async j => {
  R.setSize(j.w || 900, j.h || 700); const s = new T.Scene(); s.background = new T.Color(j.bg || '#39424d');
  const cam = new T.PerspectiveCamera(j.fov || 28, (j.w || 900) / (j.h || 700), 1, 5000);
  const yaw = (j.yaw ?? 25) * D, pit = (j.pitch ?? 8) * D, d = j.dist || 90, tg = j.target || [0, 17, 0];
  cam.position.set(tg[0] + Math.sin(yaw) * Math.cos(pit) * d, tg[1] + Math.sin(pit) * d, tg[2] - Math.cos(yaw) * Math.cos(pit) * d); cam.lookAt(...tg);
  if (j.floor !== false) { const g = new T.GridHelper(640, 40, '#59646f', '#4a545f'); s.add(g); }
  for (const it of j.items) s.add(await build(it));
  R.render(s, cam); return cv.toDataURL('image/png');
};
window.ready = true;
