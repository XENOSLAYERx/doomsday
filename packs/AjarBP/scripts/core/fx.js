// Copied from the Doomsday add-on by tools/gen/ajar.py and renamed. Edit it there.
import { MolangVariableMap, system, world } from "@minecraft/server";
import { COL, KIND, LIMIT } from "../config.js";
import { ACTS } from "./acts.js";
import { V, benign, clamp, now, players, report } from "./util.js";
import { profile, reduced } from "./quality.js";

const spent = new Map();
function allow(p, q, cost) {
  const t = now(), s = spent.get(p.id);
  if (!s || s.t !== t) { spent.set(p.id, { t, n: cost }); return true; }
  if (s.n + cost > q.perTick) return false;
  s.n += cost;
  return true;
}
/**
 * Budgeted, per-viewer particles. `critical` (warnings, hit confirmation) skips budget and distance culling and keeps its full count.
 * @param {{count?:number,size?:number,color?:import("@minecraft/server").RGB,critical?:boolean,d?:import("@minecraft/server").Vector3}} [o]
 */
export function burst(dim, name, loc, o = {}) {
  for (const p of players()) {
    if (p.dimension.id !== dim.id) continue;
    const q = profile(p), d = V.dist(p.location, loc);
    if (d > (o.critical ? 80 : q.range)) continue;
    const want = o.count ?? 8, n = o.critical || want <= 1 || name === "glow" || name === "ring" ? want : Math.max(1, Math.round(want * q.particles * (d > 24 ? 0.6 : 1)));
    if (!o.critical && !allow(p, q, name === "glow" || name === "ring" ? 1 : Math.ceil(n / 5))) continue;
    const m = new MolangVariableMap();
    m.setColorRGB("variable.color", o.color ?? COL.white);
    m.setFloat("variable.count", n);
    m.setFloat("variable.size", o.size ?? 1);
    if (o.d) { m.setFloat("variable.dx", o.d.x); m.setFloat("variable.dy", o.d.y); m.setFloat("variable.dz", o.d.z); }
    try { p.spawnParticle("ajar:" + name, loc, m); } catch (e) { if (!benign(e)) report("particle " + name, e); }
  }
}
/** glow/ring use `count` as lifetime in ticks. */
export const glow = (dim, loc, color, size, ticks = 8, critical = false) => burst(dim, "glow", loc, { color, size, count: ticks, critical });
export const ring = (dim, loc, color, size, ticks = 10, critical = false) => burst(dim, "ring", loc, { color, size, count: ticks, critical });

/** Jagged arc a→b out of a few bolt segments. */
export function bolt(dim, a, b, color, size = 0.22, kinks = 4, critical = false) {
  let p = a;
  const l = V.dist(a, b), j = Math.min(1.6, l * 0.09);
  for (let i = 1; i <= kinks; i++) {
    const t = V.lerp(a, b, i / kinks), q = i === kinks ? b : { x: t.x + (Math.random() - 0.5) * 2 * j, y: t.y + (Math.random() - 0.5) * 2 * j, z: t.z + (Math.random() - 0.5) * 2 * j };
    burst(dim, "bolt", p, { color, size, count: Math.ceil((V.dist(p, q) / size) * 1.1), d: V.sub(q, p), critical });
    p = q;
  }
}
export function sound(dim, id, loc, volume = 1, pitch = 1) {
  try { dim.playSound(id, loc, { volume, pitch }); } catch (e) { if (!benign(e)) report("sound " + id, e); }
}
/** Trauma falls off with distance; heavy events only. Respects reduced motion. */
export function shake(dim, loc, power, radius = 24, seconds = 0.35) {
  for (const p of players()) {
    if (p.dimension.id !== dim.id || reduced(p)) continue;
    const k = 1 - V.dist(p.location, loc) / radius;
    if (k <= 0) continue;
    const s = clamp(power * k * k * profile(p).shake, 0, 1.2);
    if (s > 0.03) try { p.runCommand(`camerashake add @s ${s.toFixed(2)} ${seconds.toFixed(2)} ${power > 0.5 ? "positional" : "rotational"}`); } catch { /* command blocked */ }
  }
}
export const prop = (e, k, v) => { try { if (e.isValid && e.getProperty("ajar:" + k) !== v) e.setProperty("ajar:" + k, v); } catch (x) { if (!benign(x)) report("prop " + k, x); } };
const acting = new Map();
/** Tick of each Doom's last gesture, so the idle stance knows when it may return. */
export const gestures = new Map();
/**
 * Units play one act at a time through the synced ajar:act property, so the client's animation controller can blend it with walking
 * and hovering and anyone who comes into range mid-act still sees it. Doom is a vanilla player and gets playAnimation on one named
 * controller, which makes a new gesture replace the last one instead of piling up on it.
 */
export function anim(e, name, blend = 0.15) {
  const a = ACTS[name];
  if (!a) { gestures.set(e.id, now()); try { e.playAnimation("animation.ajar." + name, { blendOutTime: blend, controller: "ajar_act" }); } catch (x) { if (!benign(x)) report("anim " + name, x); } return; }
  const s = acting.get(e.id) ?? { k: 0, n: 0 };
  s.k = (s.k + 1) % 4; const n = ++s.n;
  acting.set(e.id, s);
  prop(e, "act", a[0] + 64 * s.k);
  system.runTimeout(() => { if (s.n !== n) return; acting.delete(e.id); if (e.isValid) prop(e, "act", 0); }, a[1]);
}

// ---- model effects (telegraphs, domes, portals, beams)
const live = new Set();
export const liveFx = () => live.size;
/** @param {{hue?:number,radius?:number,ticks?:number,critical?:boolean,yaw?:number}} o */
export function model(dim, loc, kind, o = {}) {
  if (!o.critical && live.size >= LIMIT.fx) return undefined;
  try {
    const e = dim.spawnEntity("ajar:fx", loc, { initialPersistence: false, initialRotation: o.yaw ?? 0 });
    e.setProperty("ajar:kind", kind);
    e.setProperty("ajar:hue", o.hue ?? 0);
    e.setProperty("ajar:radius", clamp(o.radius ?? 1, 0, 40));
    live.add(e.id);
    const end = () => { live.delete(e.id); try { if (e.isValid) e.remove(); } catch { /* gone */ } };
    if (o.ticks) system.runTimeout(end, Math.round(o.ticks));
    return { e, end, move: (l) => { try { e.teleport(l); } catch { /* unloaded */ } }, set: (k, v) => prop(e, k, v) };
  } catch (x) { if (!benign(x)) report("model", x); return undefined; }
}
/** Ground warning. Always spawned, at every quality level: this is gameplay information, not decoration. */
export function telegraph(dim, loc, radius, ticks, hue = 3) {
  sound(dim, "ajar.fx.warn", loc, 1.2, radius > 5 ? 0.8 : 1.05);
  return model(dim, V.up(loc, 0.06), KIND.telegraph, { hue, radius, ticks, critical: true });
}
export function beam(dim, hue, radius) {
  let m;
  return {
    aim(a, b) {
      m ??= model(dim, a, KIND.beam, { hue, radius, critical: true });
      if (!m?.e.isValid) return;
      const d = V.sub(b, a);
      m.move(a);
      m.set("yaw", clamp(V.yaw(d), -180, 180)); m.set("pitch", clamp(V.pitch(d), -90, 90)); m.set("length", clamp(V.len(d), 0, 80));
    },
    end() { m?.end(); m = undefined; },
  };
}
export function sweepOrphans() {
  for (const id of ["overworld", "nether", "the_end"]) {
    try { for (const e of world.getDimension(id).getEntities({ families: ["ajar_kin", "inanimate"] })) if (e.typeId !== "ajar:throne" && !live.has(e.id)) e.remove(); } catch { /* dimension not loaded */ }
  }
}
export const cast = (dim, loc, color) => { glow(dim, loc, color, 1.1, 6); burst(dim, "spark", loc, { color, count: 8, size: 0.7 }); };
/** Standard impact so every hit has weight: flash, debris, shake, sound. */
export function impact(dim, loc, color, scale = 1, snd = "ajar.fx.burst") {
  glow(dim, loc, color, 1.6 * scale, 6, true);
  burst(dim, "spark", loc, { color, count: 14 * scale, size: Math.sqrt(scale) });
  burst(dim, "smoke", loc, { color: COL.steel, count: 5 * scale, size: 1.1 * scale });
  if (scale >= 1) shake(dim, loc, 0.25 * scale, 14 + 6 * scale, 0.25);
  if (snd) sound(dim, snd, loc, Math.min(2, 0.7 + scale * 0.4), 1.15 - scale * 0.1);
}
export function slam(dim, loc, color, r) {
  ring(dim, loc, color, r, 9, true);
  burst(dim, "dust", loc, { count: 18, size: r * 0.8 });
  burst(dim, "shard", V.up(loc, 0.3), { color: COL.steel, count: 14, size: r * 0.4 });
  shake(dim, loc, 0.12 * r, r * 4 + 6, 0.35);
}
