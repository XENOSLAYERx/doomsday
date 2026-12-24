import { EntityDamageCause, system, world } from "@minecraft/server";
import { ABILITY, COL, FORM, HUE, KIND } from "../config.js";
import { V, after, alive, chest, every, foes, ground, heal, hostile, hp, hurt, inCone, now, rand, reach, report, say, sight, steer } from "../core/util.js";
import { anim, bolt, burst, glow, impact, model, ring, shake, slam, sound } from "../core/fx.js";
import { fire } from "../core/projectiles.js";
import { setPref } from "../core/store.js";
import { battle } from "../heroes/director.js";
import { brain } from "../units/registry.js";
import { convergence } from "../world/convergence.js";
import { aim, teach } from "./abilities.js";
import { formOf } from "./forms.js";
import { note } from "./state.js";
import { dooms, isDoom, refit } from "./suit.js";

const giant = (e) => e.typeId === "doom:sentinel";
const flat = (p) => { const d = p.getViewDirection(); return V.norm({ x: d.x, y: 0, z: d.z }); };

// ================================================================== The Tide Regent
/** Undertow: the floor turns to deep water. It drags everyone round and in, then throws them out. */
teach("undertow", (p) => {
  const dim = p.dimension, a = aim(p, 28, 0.94), c = ground(dim, a.point, 20, 2) ?? a.point, r = 8; let t = 0;
  anim(p, "player.grip"); sound(dim, "doom.hero.force", c, 1.4, 0.5);
  model(dim, V.up(c, 0.08), KIND.sigil, { hue: HUE.force, radius: r, ticks: 62, critical: true });
  every(1, () => {
    if (!alive(p) || p.dimension.id !== dim.id) return false;
    if (t++ < 60) {
      const l = foes(dim, c, r, "doom");
      for (const e of l) if (!giant(e)) { const d = V.dirFlat(e.location, c), s = V.right(d), k = V.flat(e.location, c) > 1.6 ? 0.34 : 0.05; steer(e, { x: d.x * k + s.x * 0.3, y: undefined, z: d.z * k + s.z * 0.3 }, 0.4); }
      if (t % 10 === 0) for (const e of l) { hurt(e, 5, p, { kind: "tide" }); brain(e)?.interrupt?.(8); }
      if (t % 5 === 0) { const w = t * 0.35; for (const k of [0, 2.09, 4.19]) burst(dim, "spark", V.add(c, { x: Math.sin(w + k) * r * 0.7, y: 0.4, z: Math.cos(w + k) * r * 0.7 }), { color: COL.tide, count: 5, size: 1.6 }); burst(dim, "implode", V.up(c, 0.6), { color: COL.tide, count: 8, size: r }); }
      return true;
    }
    for (let i = 0; i < 6; i++) ring(dim, V.up(c, i * 1.3), i % 2 ? COL.white : COL.tide, 5 - i * 0.6, 11, true);
    slam(dim, c, COL.tide, r); impact(dim, V.up(c, 1), COL.tide, 2.4, "doom.doom.crash"); shake(dim, c, 0.7, 32, 0.4);
    for (const e of foes(dim, c, r, "doom")) hurt(e, 26, p, { from: c, push: 0.7, lift: 1.1, heavy: true, kind: "tide" });
    return false;
  });
});
/** Flood Tide: a wall of water leaves your hand, grows as it runs and carries everyone in front of it. */
teach("flood_tide", (p) => {
  const dim = p.dimension, o = { ...p.location }, d = flat(p), s = V.right(d), struck = new Set(), l = Math.max(4, Math.min(30, reach(dim, p.getHeadLocation(), d, 30))); let t = 0;
  anim(p, "player.repulse"); sound(dim, "doom.sentinel.roar", o, 1.2, 0.7);
  every(1, () => {
    t++; const k = t * 1.15; if (k > l || !alive(p)) return false;
    const w = 2.5 + k * 0.14, c = ground(dim, V.up(V.mad(o, d, k), 2), 8, 1) ?? V.mad(o, d, k);
    if (t % 2 === 0) for (const q of [-0.8, 0, 0.8]) { burst(dim, "spark", V.up(V.mad(c, s, q * w), 0.8), { color: q ? COL.tide : COL.white, count: 7, size: 2.2, critical: !q }); if (!q) ring(dim, V.up(c, 0.2), COL.tide, w, 9, true); }
    for (const e of foes(dim, V.up(c, 1), w + 1, "doom")) {
      if (!struck.has(e.id)) { struck.add(e.id); if (hurt(e, 24, p, { from: V.mad(c, d, -3), push: 0.6, lift: 0.4, heavy: true, kind: "tide" })) brain(e)?.interrupt?.(26); }
      else if (!giant(e)) steer(e, { x: d.x * 1.05, y: undefined, z: d.z * 1.05 }, 0.5);
    }
    return true;
  });
});
// ================================================================== The Ash Warden
/** Eruption: the ground opens in a line that walks away from you. No blocks are changed. */
teach("eruption", (p) => {
  const dim = p.dimension, o = { ...p.location }, d = flat(p);
  anim(p, "player.slam"); sound(dim, "doom.doom.raise", o, 1.2, 0.8);
  for (let i = 1; i <= 9; i++) after(6 + i * 3, () => {
    if (!alive(p)) return;
    const g = ground(dim, V.up(V.mad(o, d, i * 2.6), 3), 9, 1); if (!g) return;
    const r = 2 + i * 0.16; ring(dim, V.up(g, 0.15), COL.ash, r, 9, true); burst(dim, "ember", V.up(g, 0.6), { color: COL.ash, count: 16, size: 1.8, critical: true }); impact(dim, V.up(g, 0.5), COL.ash, 1.3, i % 2 ? "doom.hero.fire" : null);
    for (const e of foes(dim, V.up(g, 1), r + 0.8, "doom")) if (hurt(e, 18, p, { from: g, push: 0.5, lift: 0.75, heavy: true, kind: "ash" })) { e.setOnFire(5, true); brain(e)?.interrupt?.(14); }
  });
});
/** Cinderfall: a burning sky, sixteen stones, every enemy near you takes turns. */
teach("cinderfall", (p) => {
  const dim = p.dimension; let n = 0; anim(p, "player.storm"); sound(dim, "doom.doom.storm", p.location, 1.3, 0.7);
  model(dim, V.up(p.location, 0.08), KIND.sigil, { hue: HUE.danger, radius: 5, ticks: 80, critical: true });
  after(12, () => every(4, () => {
    if (!alive(p) || p.dimension.id !== dim.id || n++ >= 16) return false;
    const l = foes(dim, p.location, 26, "doom"), x = l[n % Math.max(1, l.length)], a = rand(0, 6.28), k = rand(5, 14), at = x ? { ...x.location } : V.add(p.location, { x: Math.sin(a) * k, y: 0, z: Math.cos(a) * k });
    const from = V.add(at, { x: rand(-4, 4), y: Math.max(5, reach(dim, V.up(at, 1), { x: 0, y: 1, z: 0 }, 16)), z: rand(-4, 4) });
    ring(dim, V.up(at, 0.1), COL.ash, 2.6, 11, true);
    fire(p, "fireball", from, V.mul(V.norm(V.sub(V.up(at, 0.4), from)), 1.25), { side: "doom", damage: 16, splash: 2.8, color: COL.ash, life: 40, push: 0.7, heavy: true, sound: "doom.hero.fire" });
    return true;
  }));
});
// ================================================================== The Loom Keeper
/** @type {Map<string, {ids: Set<string>, owner: any, until: number}>} */
const tied = new Map();
const owed = new Map(); // hurts this file causes itself, so a shared wound is never shared again
function echo(e, n, p) { owed.set(e.id, (owed.get(e.id) ?? 0) + 1); if (!hurt(e, n, p, { kind: "thread", pierce: true })) owed.set(e.id, owed.get(e.id) - 1); }
/** Bind: up to six enemies share one thread. Hurt one and all of them feel it, until you pull it tight. */
teach("bind", (p) => {
  const dim = p.dimension, o = p.getHeadLocation(), d = p.getViewDirection(), l = foes(dim, p.location, 28, "doom").filter((e) => inCone(o, d, chest(e), 0.3) && sight(dim, o, chest(e))).slice(0, 6);
  if (!l.length) { note(p, "§7No one here to tie"); return false; }
  const k = { ids: new Set(l.map((e) => e.id)), owner: p, until: now() + 130 }; let t = 0;
  anim(p, "player.grip"); sound(dim, "doom.haaz.heliodor", p.location, 1.1, 1.4); for (const e of l) { tied.set(e.id, k); hurt(e, 6, p, { kind: "bind" }); }
  every(5, () => {
    const live = l.filter((e) => alive(e) && e.dimension.id === dim.id); t += 5;
    if (t < 130 && live.length && alive(p)) { live.forEach((e, i) => { const q = live[(i + 1) % live.length]; if (q !== e) bolt(dim, chest(e), chest(q), COL.loom, 0.12, 2, i === 0); e.addEffect("slowness", 10, { amplifier: 1, showParticles: false }); }); return true; }
    for (const e of l) tied.delete(e.id);
    if (!live.length || !alive(p)) return false;
    const c = V.mul(live.reduce((s, e) => V.add(s, e.location), { x: 0, y: 0, z: 0 }), 1 / live.length); sound(dim, "doom.doom.parry", c, 1.2, 1.3);
    for (const e of live) { bolt(dim, chest(e), V.up(c, 1), COL.loom, 0.26, 2, true); echo(e, 22, p); brain(e)?.interrupt?.(22); if (!giant(e)) { const v = V.mul(V.sub(c, e.location), 0.16); try { e.applyImpulse({ x: v.x, y: 0.35, z: v.z }); } catch { /* gone */ } } }
    return false;
  });
  return undefined;
});
/** Restitch: undo your own last four seconds. Where you were, as whole as you were; what you left behind comes apart. */
const past = new Map();
teach("restitch", (p, s) => {
  const h = past.get(p.id)?.[0], dim = p.dimension, from = { ...p.location };
  if (!h || h.dim !== dim.id) { note(p, "§7There is nothing yet to undo"); return false; }
  if (!p.tryTeleport(h.at, { checkForBlocks: true, keepVelocity: false })) { note(p, "§7Something stands where you stood"); return false; }
  s.safe = Math.max(s.safe, now() + 12); past.delete(p.id); const lack = h.hp - hp(p).v; if (lack > 0) heal(p, lack); s.power = Math.min(100, s.power + 10);
  anim(p, "player.step"); sound(dim, "doom.doom.blink", h.at, 1.1, 0.7); bolt(dim, V.up(from, 1), V.up(h.at, 1), COL.loom, 0.2, 5, true); glow(dim, V.up(h.at, 1), COL.loom, 2.4, 10, true); burst(dim, "rune", V.up(h.at, 1), { color: COL.loom, count: 18, size: 1.6 });
  after(8, () => { if (!p.isValid) return; slam(dim, from, COL.loom, 5); impact(dim, V.up(from, 1), COL.loom, 2); for (const e of foes(dim, from, 5, "doom")) if (hurt(e, 30, p, { from, push: 1.4, lift: 0.6, heavy: true, kind: "thread" })) brain(e)?.interrupt?.(24); });
  return undefined;
});

/** Change armor. Returns a refusal, or undefined when done. */
export function wear(p, id) {
  const f = FORM[id];
  if (!f) return "There is no such armor.";
  if (!isDoom(p)) return "Put on the Mantle of Doom first.";
  if (formOf(p) === id) return `You already wear ${f.name}.`;
  if (battle() || convergence()) return "There is no time to change armor now.";
  setPref(p, "form", id); past.delete(p.id); refit(p);
  p.onScreenDisplay.setTitle(f.title, { fadeInDuration: 4, stayDuration: 34, fadeOutDuration: 14, subtitle: "§7" + f.name });
  sound(p.dimension, "doom.doom.don", p.location, 1.1, 0.85); glow(p.dimension, chest(p), f.col, 2.6, 12, true); burst(p.dimension, "rune", chest(p), { color: f.col, count: 24, size: 1.6 });
  say(p, `§7${f.gift}`);
  for (const [k, v] of Object.entries(f.swap)) say(p, `§f${ABILITY[k].name}§7 is now §f${ABILITY[v].name}§7: ${ABILITY[v].hint}`);
  return undefined;
}
/** What a form shrugs off by nature. Called from the before-event, so it only decides. */
export function shrug(p, cause) {
  const f = formOf(p);
  return (f === "ash" && [EntityDamageCause.fire, EntityDamageCause.fireTick, EntityDamageCause.lava, EntityDamageCause.magma].includes(cause)) || (f === "tide" && cause === EntityDamageCause.drowning);
}
export function startForms() {
  world.afterEvents.entityHurt.subscribe(({ hurtEntity: e, damage, damageSource }) => {
    const src = damageSource.damagingEntity;
    if ((owed.get(e.id) ?? 0) > 0) { owed.set(e.id, owed.get(e.id) - 1); return; }
    const k = tied.get(e.id);
    if (k && now() < k.until && damage > 1 && alive(k.owner)) { let n = 0; for (const x of foes(k.owner.dimension, e.location, 40, "doom")) if (x.id !== e.id && k.ids.has(x.id) && n++ < 5) { echo(x, Math.min(20, damage * 0.5), k.owner); bolt(x.dimension, chest(e), chest(x), COL.loom, 0.2, 2); } }
    // Basalt that has never cooled: whoever strikes the Warden by hand is burned by it.
    if (e.typeId === "minecraft:player" && isDoom(e) && formOf(e) === "ash" && src?.isValid && hostile("doom", src) && V.dist(src.location, e.location) < 4.5) { src.setOnFire(3, true); burst(e.dimension, "ember", chest(src), { color: COL.ash, count: 6, size: 0.8 }); }
  });
  world.afterEvents.entityRemove.subscribe(({ removedEntityId: id }) => { tied.delete(id); owed.delete(id); });
  world.beforeEvents.playerLeave.subscribe(({ player }) => { past.delete(player.id); });
  system.runInterval(() => {
    for (const p of dooms()) try {
      if (!alive(p)) { past.delete(p.id); continue; }
      const f = formOf(p);
      if (f === "loom") { const l = past.get(p.id) ?? []; l.push({ at: { ...p.location }, hp: hp(p).v, dim: p.dimension.id }); if (l.length > 16) l.shift(); past.set(p.id, l); }
      if (f === "ash" && now() % 20 < 5) p.extinguishFire(false);
      if (f === "tide" && now() % 20 < 5 && p.isInWater) { heal(p, 1.5); p.addEffect("water_breathing", 60, { showParticles: false }); p.addEffect("conduit_power", 60, { showParticles: false }); }
    } catch (x) { report("form", x); }
  }, 5);
}
