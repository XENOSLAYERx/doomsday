// Copied from the Doomsday add-on by tools/gen/ajar.py and renamed. Edit it there.
import { system, world, GameMode, EntityDamageCause } from "@minecraft/server";
import { SIDE } from "../config.js";

export const V = {
  add: (a, b) => ({ x: a.x + b.x, y: a.y + b.y, z: a.z + b.z }),
  sub: (a, b) => ({ x: a.x - b.x, y: a.y - b.y, z: a.z - b.z }),
  mul: (a, s) => ({ x: a.x * s, y: a.y * s, z: a.z * s }),
  mad: (a, b, s) => ({ x: a.x + b.x * s, y: a.y + b.y * s, z: a.z + b.z * s }),
  up: (a, h) => ({ x: a.x, y: a.y + h, z: a.z }),
  dot: (a, b) => a.x * b.x + a.y * b.y + a.z * b.z,
  len: (a) => Math.hypot(a.x, a.y, a.z),
  dist: (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z),
  flat: (a, b) => Math.hypot(a.x - b.x, a.z - b.z),
  norm: (a) => { const l = Math.hypot(a.x, a.y, a.z) || 1; return { x: a.x / l, y: a.y / l, z: a.z / l }; },
  dirFlat: (a, b) => { const x = b.x - a.x, z = b.z - a.z, l = Math.hypot(x, z) || 1; return { x: x / l, y: 0, z: z / l }; },
  lerp: (a, b, t) => ({ x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t, z: a.z + (b.z - a.z) * t }),
  yaw: (d) => (Math.atan2(-d.x, d.z) * 180) / Math.PI,
  pitch: (d) => (-Math.atan2(d.y, Math.hypot(d.x, d.z)) * 180) / Math.PI,
  fromYaw: (yaw) => { const r = (yaw * Math.PI) / 180; return { x: -Math.sin(r), y: 0, z: Math.cos(r) }; },
  right: (f) => ({ x: -f.z, y: 0, z: f.x }),
};
export const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
export const rand = (a, b) => a + Math.random() * (b - a);
export const pick = (a) => a[Math.floor(Math.random() * a.length)];
export const now = () => system.currentTick;
export const wrap = (a) => ((((a + 180) % 360) + 360) % 360) - 180;

const seen = new Map();
/** Log a failure once per message so a bad state cannot flood the content log. */
export function report(where, e) {
  const m = `[ajar] ${where}: ${e?.message ?? e}`;
  const n = (seen.get(m) ?? 0) + 1;
  seen.set(m, n);
  if (n === 1) console.error(m + (e?.stack ? "\n" + e.stack : ""));
}
export const failures = () => [...seen.entries()];

/** Entities unload, die and leave between ticks; anything delayed must tolerate that. */
export function after(ticks, fn) {
  return system.runTimeout(() => { try { fn(); } catch (e) { if (!benign(e)) report("after", e); } }, Math.max(1, Math.round(ticks)));
}
export function every(ticks, fn) {
  const id = system.runInterval(() => { try { if (fn() === false) system.clearRun(id); } catch (e) { system.clearRun(id); if (!benign(e)) report("every", e); } }, Math.max(1, ticks));
  return id;
}
export const benign = (e) => /Invalid(Actor|Entity)|LocationInUnloadedChunk|LocationOutOfWorld|UnloadedChunk/i.test(`${e?.name} ${e?.constructor?.name}`) || /entity is invalid|is not valid|unloaded chunk|outside of the world|Failed to get property/i.test(`${e?.message}`);

export const alive = (e) => { try { return !!e && e.isValid && (e.getComponent("minecraft:health")?.currentValue ?? 1) > 0; } catch { return false; } };
export const hp = (e) => { const h = e.getComponent("minecraft:health"); return h ? { v: h.currentValue, max: h.effectiveMax, f: h.currentValue / h.effectiveMax, c: h } : { v: 1, max: 1, f: 1, c: undefined }; };
export function heal(e, n) { const h = hp(e); if (h.c && h.v > 0) h.c.setCurrentValue(Math.min(h.max, h.v + n)); }
export const chest = (e) => { const p = e.location, h = e.getHeadLocation(); return { x: p.x, y: p.y + (h.y - p.y) * 0.72, z: p.z }; };

export const playable = (p) => { const g = p.getGameMode(); return g !== GameMode.Creative && g !== GameMode.Spectator; };

/** Things that struck a Doorwright, by id, until a tick. They count as enemies meanwhile. */
export const grudges = new Map();
export function sideOf(e) {
  try {
    if (e.hasTag(SIDE.wright)) return "wright";
    if (e.hasTag(SIDE.hero)) return "hero";
    if (e.hasTag(SIDE.rogue)) return "rogue";
    if (e.typeId === "minecraft:player") return "civilian";
    if (e.typeId.startsWith("ajar:")) return "neutral";
    return (grudges.get(e.id) ?? 0) > now() || e.matches({ families: ["monster"] }) ? "monster" : "wild";
  } catch { return "neutral"; }
}
/** Automatic targeting only ever picks real enemies; villagers, pets and bystanders are left alone. */
export function hostile(side, e) {
  const o = sideOf(e);
  if (o === "civilian") return side === "rogue" && playable(e);
  if (o === "neutral" || o === "wild" || o === side) return false;
  if (side === "monster") return true;
  return e.typeId !== "minecraft:player" || playable(e);
}
const NOT = ["minecraft:item", "minecraft:xp_orb", "minecraft:arrow", "minecraft:painting", "minecraft:armor_stand", "ajar:fx", "ajar:projectile", "ajar:door"];
export function near(dim, loc, r, test) {
  const out = [];
  for (const e of dim.getEntities({ location: loc, maxDistance: r, excludeTypes: NOT })) if (alive(e) && (!test || test(e))) out.push(e);
  return out;
}
export const foes = (dim, loc, r, side) => near(dim, loc, r, (e) => hostile(side, e));
export function nearest(list, loc) { let b, d = Infinity; for (const e of list) { const x = V.dist(e.location, loc); if (x < d) { d = x; b = e; } } return b; }

export function sight(dim, a, b) {
  const d = V.sub(b, a), l = V.len(d);
  if (l < 0.5) return true;
  try { return !dim.getBlockFromRay(a, V.norm(d), { maxDistance: l, includePassableBlocks: false, includeLiquidBlocks: false }); } catch { return false; }
}
/** World position of a block raycast hit. The engine reports 0 instead of 1 on the up, east and south faces of full blocks. */
export function hitPoint(h) {
  const f = { ...h.faceLocation };
  if (h.face === "Up" && f.y < 0.001) f.y = 1; else if (h.face === "East" && f.x < 0.001) f.x = 1; else if (h.face === "South" && f.z < 0.001) f.z = 1;
  return V.add(h.block.location, f);
}
/** Distance to the first solid block along a ray, or `max`. */
export function reach(dim, a, dir, max) {
  try {
    const h = dim.getBlockFromRay(a, dir, { maxDistance: max, includePassableBlocks: false, includeLiquidBlocks: false });
    if (!h) return max;
    return V.dist(a, hitPoint(h)) || 0.1;
  } catch { return max; }
}
export function ground(dim, p, down = 24, up = 2) {
  try {
    const h = dim.getBlockFromRay({ x: p.x, y: p.y + up, z: p.z }, { x: 0, y: -1, z: 0 }, { maxDistance: down + up, includePassableBlocks: false, includeLiquidBlocks: true });
    return h ? { x: p.x, y: h.face === "Up" ? hitPoint(h).y : h.block.y + 1, z: p.z } : undefined;
  } catch { return undefined; }
}
export function free(dim, p, h = 2) {
  try { for (let i = 0; i < h; i++) { const b = dim.getBlock({ x: p.x, y: p.y + 0.05 + i, z: p.z }); if (!b || !(b.isAir || !b.isSolid)) return false; } return true; } catch { return false; }
}

/** Script damage carries a note so the central hurt handler can tell a heavy, parryable blow from chip damage. */
export let blow;
export function hurt(target, amount, source, o = {}) {
  if (!alive(target)) return false;
  blow = { amount, source, heavy: !!o.heavy, pierce: !!o.pierce, kind: o.kind ?? "hit" };
  let ok = false;
  try {
    const cause = o.cause ?? (o.heavy || o.pierce ? EntityDamageCause.entityExplosion : EntityDamageCause.entityAttack);
    ok = target.applyDamage(amount, source && source.isValid ? { cause, damagingEntity: source } : { cause });
  } catch (e) { if (!benign(e)) report("hurt", e); }
  const stopped = blow?.stopped;
  blow = undefined;
  if (stopped) return false;
  if (ok && (o.push || o.lift)) push(target, o.from ?? source?.location ?? target.location, o.push ?? 0, o.lift ?? 0);
  return ok;
}
export function push(target, from, h, v) {
  try { const d = V.dirFlat(from, target.location); target.applyKnockback({ x: d.x * h, z: d.z * h }, v); } catch (e) { if (!benign(e)) report("push", e); }
}
/** Set velocity by impulse; works for mobs and players without fighting the physics step. */
export function steer(e, v, gain = 1) {
  const c = e.getVelocity();
  e.applyImpulse({ x: (v.x - c.x) * gain, y: v.y === undefined ? 0 : (v.y - c.y) * gain, z: (v.z - c.z) * gain });
}
export function face(e, to, max = 180) {
  const want = V.yaw(V.sub(to, e.location)), cur = e.getRotation();
  e.setRotation({ x: cur.x, y: wrap(cur.y + clamp(wrap(want - cur.y), -max, max)) });
}
export const inCone = (from, dir, p, cos) => { const d = V.norm(V.sub(p, from)); return V.dot(d, dir) >= cos; };
export const say = (p, text) => { try { p.sendMessage(text); } catch { /* left */ } };
export const players = () => world.getAllPlayers().filter((p) => p.isValid);
/** Distance from point to segment a..b, used for beams. */
export function segDist(p, a, b) { const d = V.sub(b, a), t = clamp(V.dot(V.sub(p, a), d) / (V.dot(d, d) || 1), 0, 1); return V.dist(p, V.mad(a, d, t)); }
