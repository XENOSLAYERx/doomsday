// Copied from the Doomsday add-on by tools/gen/ajar.py and renamed. Edit it there.
import { system, world } from "@minecraft/server";
import { COL, LIMIT, PROJ } from "../config.js";
import { V, alive, benign, chest, foes, hostile, hurt, now, report, sideOf } from "./util.js";
import { burst, impact, sound } from "./fx.js";

/** @typedef {{e:any,owner:any,side:string,vel:any,target?:any,turn:number,damage:number,splash:number,color:any,born:number,life:number,heavy:boolean,o:any,lost?:number}} Shot */
/** @type {Map<string, Shot>} */
export const shots = new Map();

/** Native projectile physics and hit tests; this layer adds steering, ownership, reflection and splash. */
export function fire(owner, kind, from, vel, o = {}) {
  if (shots.size >= LIMIT.projectiles) { const k = shots.keys().next().value; kill(shots.get(k)); }
  try {
    const e = owner.dimension.spawnEntity("ajar:projectile", from, { initialPersistence: false });
    e.setProperty("ajar:kind", PROJ[kind]);
    const pc = e.getComponent("minecraft:projectile");
    pc.owner = owner;
    pc.shoot(vel, { uncertainty: 0 });
    const s = { e, owner, side: o.side ?? sideOf(owner), vel, target: o.target, turn: o.turn ?? 0, damage: o.damage ?? 6, splash: o.splash ?? 0, color: o.color ?? COL.white, born: now(), life: o.life ?? 80, heavy: !!o.heavy, o };
    shots.set(e.id, s);
    return s;
  } catch (x) { if (!benign(x)) report("fire", x); return undefined; }
}
export function kill(s) { if (!s) return; shots.delete(s.e.id); try { if (s.e.isValid) s.e.remove(); } catch { /* gone */ } }

/** Turn a shot back on its sender (Halt, Repulse). */
export function reflect(s, owner, side, color = COL.lamp) {
  const speed = V.len(s.vel) * 1.25, from = s.e.location, to = alive(s.owner) ? chest(s.owner) : V.sub(from, s.vel);
  s.target = alive(s.owner) ? s.owner : undefined; s.owner = owner; s.side = side; s.turn = 0.3; s.damage *= 1.6; s.born = now(); s.color = color; s.o = { ...s.o, done: undefined };
  s.vel = V.mul(V.norm(V.sub(to, from)), speed);
  try { const pc = s.e.getComponent("minecraft:projectile"); pc.owner = owner; s.e.clearVelocity(); s.e.applyImpulse(s.vel); } catch { /* gone */ }
  burst(owner.dimension, "spark", from, { color, count: 12, critical: true });
}
function land(s, loc, dim, hit) {
  if (!shots.delete(s.e.id)) return;
  const ok = hit && alive(hit) && sideOf(hit) !== s.side;
  if (ok) { hurt(hit, s.damage, s.owner, { from: V.sub(loc, s.vel), push: s.o.push ?? 0.5, lift: s.o.lift ?? 0.15, heavy: s.heavy, kind: "shot" }); s.o.onHit?.(hit); }
  if (s.splash) for (const f of foes(dim, loc, s.splash, s.side)) if (f.id !== hit?.id) hurt(f, s.damage * 0.6, s.owner, { from: loc, push: 0.8, lift: 0.25, heavy: s.heavy, kind: "shot" });
  impact(dim, loc, s.color, s.splash > 2.5 ? 1.5 : s.splash ? 0.8 : 0.45, s.o.sound === undefined ? (s.splash ? "ajar.fx.burst" : "ajar.fx.punch") : s.o.sound);
  s.o.done?.(loc);
}
export function startProjectiles() {
  world.afterEvents.projectileHitEntity.subscribe((ev) => { const s = shots.get(ev.projectile.id); if (s) land(s, ev.location, ev.dimension, ev.getEntityHit().entity); });
  world.afterEvents.projectileHitBlock.subscribe((ev) => { const s = shots.get(ev.projectile.id); if (s) land(s, ev.location, ev.dimension); });
  system.runInterval(() => {
    for (const s of [...shots.values()]) {
      try {
        // The engine removes a shot on impact before its hit event reaches scripts; keep the record until that event lands.
        if (!s.e.isValid) { s.lost = (s.lost ?? 0) + 1; if (s.lost > 4) { shots.delete(s.e.id); s.o.done?.(); } continue; }
        const p = s.e.location, age = now() - s.born;
        if (age > s.life) { land(s, p, s.e.dimension); try { s.e.remove(); } catch { /* gone */ } continue; }
        if (s.turn && s.target && alive(s.target) && age > (s.o.delay ?? 0)) {
          const near_ = V.dist(chest(s.target), p);
          // Proximity fuse: a steered shot that would skim past goes off beside its target instead of orbiting it.
          if (near_ < (s.splash ? 1.5 : 1) + V.len(s.vel) * 0.55) { const e = s.e, d = e.dimension; land(s, p, d, s.target); if (e.isValid) e.remove(); continue; }
          const speed = V.len(s.vel), want = V.norm(V.sub(chest(s.target), p));
          s.vel = V.mul(V.norm(V.lerp(V.norm(s.vel), want, Math.min(0.75, s.turn * (1 + (age * (s.o.accel ? 0.12 : 0)))))), Math.min(speed * (s.o.accel ?? 1), s.o.max ?? 1.8));
        } else if (s.o.gravity) s.vel = V.up(s.vel, -s.o.gravity);
        s.e.clearVelocity(); s.e.applyImpulse(s.vel); // constant speed: entity physics would otherwise bleed 9% per tick
        burst(s.e.dimension, "trail", p, { color: s.color, count: 2, size: s.o.trail ?? 1 });
      } catch (x) { shots.delete(s.e.id); if (!benign(x)) report("shot", x); }
    }
  }, 1);
}
export const incoming = (p, r) => [...shots.values()].filter((s) => s.e.isValid && s.e.dimension.id === p.dimension.id && hostile(s.side, p) && V.dist(s.e.location, p.location) < r);
export const whoosh = (dim, l) => sound(dim, "ajar.fx.whoosh", l);
