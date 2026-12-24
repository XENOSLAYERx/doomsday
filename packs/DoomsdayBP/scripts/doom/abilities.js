import { EntityDamageCause, system, world } from "@minecraft/server";
import { ABILITY, COL, DOOM, HUE, KIND } from "../config.js";
import { V, after, alive, chest, clamp, every, foes, free, ground, hostile, hurt, inCone, near, now, rand, reach, report, segDist, sideOf, sight } from "../core/util.js";
import { anim, beam, bolt, burst, glow, impact, model, ring, shake, slam, sound, telegraph } from "../core/fx.js";
import { fire, incoming, kill, reflect, shots } from "../core/projectiles.js";
import { tally } from "../core/debug.js";
import { brain } from "../units/registry.js";
import { addDominion, commit, cooldown, note, refuse, spend, st } from "./state.js";
import { isDoom } from "./suit.js";

const hand = (p, side = 1) => { const f = p.getViewDirection(), flat = V.norm({ x: f.x, y: 0, z: f.z }); return V.mad(V.mad(V.up(p.getHeadLocation(), -0.38), V.right(flat), 0.36 * side), f, 0.75); };
/** Touch aiming is coarse, so the nearest visible foe within a narrow cone wins; otherwise the exact view ray. */
export function aim(p, range, cos = 0.975) {
  const o = p.getHeadLocation(), d = p.getViewDirection();
  let best, score = cos;
  for (const e of near(p.dimension, o, range, (x) => x.id !== p.id && hostile("doom", x))) {
    const c = chest(e), k = V.dot(V.norm(V.sub(c, o)), d), wide = e.typeId === "doom:sentinel" ? 0.03 : 0;
    if (k + wide > score && sight(p.dimension, o, c)) { score = k + wide; best = e; }
  }
  if (best) return { target: best, point: chest(best), dir: V.norm(V.sub(chest(best), o)) };
  const hit = p.getEntitiesFromViewDirection({ maxDistance: range })[0];
  const l = Math.min(reach(p.dimension, o, d, range), hit?.distance ?? range);
  return { target: hit && sideOf(hit.entity) !== "doom" ? hit.entity : undefined, point: V.mad(o, d, l), dir: d };
}
const act = {};

// ---- 1 Emerald Ray: sustained precision beam
act.emerald_ray = (p, s) => {
  const dim = p.dimension, b = beam(dim, HUE.doom, 0.42);
  let t = 0, live = true;
  sound(dim, "doom.doom.ray_start", p.location, 1);
  const stop = () => { if (!live) return; live = false; b.end(); s.ray = undefined; try { p.playAnimation("animation.doom.player.halt", { blendOutTime: 0.1, stopExpression: "1" }); } catch { /* left */ } cooldown(p, "emerald_ray", ABILITY.emerald_ray.cooldown); };
  s.ray = { stop };
  every(1, () => {
    if (!live) return false;
    if (!alive(p) || !isDoom(p) || p.dimension.id !== dim.id) { stop(); return false; }
    const a = aim(p, 34), from = hand(p);
    b.aim(from, a.point);
    if (t % 24 === 0) { anim(p, "player.ray"); sound(dim, "doom.doom.ray_loop", p.location, 0.7, 1 + t * 0.002); }
    if (t % 3 === 0) { burst(dim, "spark", a.point, { color: COL.doom, count: 5, size: 0.8 }); burst(dim, "crackle", from, { color: COL.doom, count: 2, size: 0.5 }); }
    const last = t >= 50;
    if (t % 10 === 4 || last) {
      if (!last && t > 4 && !spend(p, 2.5)) { stop(); return false; }
      for (const e of near(dim, V.lerp(from, a.point, 0.5), V.dist(from, a.point) / 2 + 3, (x) => x.id !== p.id && (x.id === a.target?.id || hostile("doom", x)) && segDist(chest(x), from, a.point) < (x.typeId === "doom:sentinel" ? 2 : 0.95))) hurt(e, last ? 18 : 7, p, { push: last ? 1.4 : 0.1, lift: last ? 0.35 : 0, heavy: last, kind: "ray" });
      glow(dim, a.point, COL.doom, 1.1, 5);
    }
    if (last) { impact(dim, a.point, COL.doom, 1.3); stop(); return false; }
    t++;
    return true;
  });
};
// ---- 2 Gauntlet Repulse: space maker, projectile answer
act.repulse = (p) => {
  anim(p, "player.repulse");
  after(5, () => {
    if (!alive(p)) return;
    const o = p.getHeadLocation(), d = p.getViewDirection(), dim = p.dimension, fr = hand(p);
    sound(dim, "doom.doom.repulse", o, 1.2);
    for (let i = 1; i < 5; i++) after(i, () => glow(dim, V.mad(fr, d, i * 2), COL.tech, 0.7 + i * 0.7, 5));
    burst(dim, "spark", V.mad(fr, d, 1), { color: COL.tech, count: 16, size: 1.6 });
    shake(dim, o, 0.35, 12, 0.2);
    for (const s of incoming(p, 11)) if (inCone(o, d, s.e.location, 0.4)) reflect(s, p, "doom", COL.tech);
    for (const e of near(dim, o, 10, (x) => x.id !== p.id && hostile("doom", x) && (V.dist(x.location, p.location) < 2.6 || inCone(o, d, chest(x), 0.6)))) {
      const k = 1 - V.dist(e.location, o) / 14;
      if (hurt(e, 11 * k + 2, p, { from: p.location, push: 3.4 * k, lift: 0.55, heavy: true, kind: "repulse" })) brain(e)?.interrupt?.(18);
    }
  });
};
// ---- 3 Missiles: multi-target tech burst
act.missiles = (p) => {
  anim(p, "player.missiles");
  const o = p.getHeadLocation(), d = p.getViewDirection();
  const t = foes(p.dimension, o, 42, "doom").filter((e) => inCone(o, d, chest(e), 0.55) && sight(p.dimension, o, chest(e))).sort((a, b) => V.dist(a.location, o) - V.dist(b.location, o)).slice(0, 6);
  for (const e of t) ring(p.dimension, V.up(e.location, 0.1), COL.ember, 1.3, 14, true);
  for (let i = 0; i < 6; i++) after(5 + i * 2, () => {
    if (!alive(p)) return;
    const f = p.getViewDirection(), flat = V.norm({ x: f.x, y: 0, z: f.z }), r = V.right(flat), side = i % 2 ? 1 : -1;
    const from = V.mad(V.mad(V.up(p.getHeadLocation(), 0.1), r, 0.6 * side), flat, 0.5);
    fire(p, "missile", from, V.mul(V.norm({ x: f.x + r.x * side * rand(0.2, 0.55), y: f.y + rand(0.25, 0.6), z: f.z + r.z * side * rand(0.2, 0.55) }), 0.75), { side: "doom", target: t[i % Math.max(1, t.length)] ?? aim(p, 42).target, turn: 0.2, delay: 4, accel: 1.04, max: 1.35, damage: 8, splash: 2.2, color: COL.ember, life: 70 });
    sound(p.dimension, "doom.doom.missile", from, 0.7, rand(0.95, 1.2));
  });
};
// ---- 4 Sovereign Halt: the parry
act.halt = (p, s) => {
  anim(p, "player.halt");
  s.halt = now() + 13; s.halted = false;
  sound(p.dimension, "doom.doom.halt", p.location, 0.8);
  glow(p.dimension, hand(p), COL.gold, 1.2, 12, true);
  ring(p.dimension, V.up(p.location, 0.1), COL.gold, 1.8, 12);
  every(1, () => {
    if (!p.isValid || s.halt < now()) return false;
    for (const x of incoming(p, 4.5)) { reflect(x, p, "doom", COL.gold); parried(p, x.owner, x.heavy); }
    return true;
  });
};
export function parried(p, attacker, heavy) {
  const s = st(p), dim = p.dimension;
  if (s.halted) return;
  s.halted = true; tally("doom.parry");
  s.safe = Math.max(s.safe, now() + 10);
  s.power = Math.min(100, s.power + 18); addDominion(p, heavy ? 12 : 8);
  cooldown(p, "halt", 24);
  const at = attacker && alive(attacker) ? V.lerp(hand(p), chest(attacker), 0.35) : hand(p);
  impact(dim, at, COL.gold, heavy ? 1.6 : 1, "doom.doom.parry");
  ring(dim, V.up(p.location, 0.1), COL.gold, heavy ? 6 : 4, 8, true);
  shake(dim, p.location, heavy ? 0.7 : 0.4, 14, 0.25);
  note(p, heavy ? "§6§lHALTED" : "§eHalted", 24);
  if (attacker && alive(attacker)) { hurt(attacker, heavy ? 16 : 8, p, { push: 2, lift: 0.4, pierce: true, kind: "parry" }); brain(attacker)?.interrupt?.(heavy ? 60 : 36, true); }
}
// ---- 5 Arcane Ward: bubble that stores what it stops
act.ward = (p) => { anim(p, "player.ward"); raiseWard(p, { hue: HUE.doom, color: COL.doom, hp: 90, ticks: 160, boom: true }); };
/** Also used by Heliodor, whose halo shields Doom without the closing blast. */
export function raiseWard(p, o) {
  const s = st(p), dim = p.dimension;
  if (s.ward && !o.boom) return false;
  s.ward?.end();
  const m = model(dim, p.location, KIND.dome, { hue: o.hue, radius: 3.4, critical: true }), born = now();
  sound(dim, "doom.doom.ward", p.location, 1);
  const w = { hp: o.hp, stored: 0, end: (boom = false) => {
    if (s.ward !== w) return;
    s.ward = undefined; m?.end();
    if (!boom || !p.isValid) return;
    sound(p.dimension, "doom.doom.ward_break", p.location, 1.1);
    if (!o.boom) return;
    slam(p.dimension, p.location, o.color, 5.5);
    for (const e of foes(p.dimension, p.location, 5.5, "doom")) hurt(e, 6 + w.stored * 0.35, p, { push: 1.6, lift: 0.4, heavy: true, kind: "ward" });
  } };
  s.ward = w;
  every(1, () => {
    if (s.ward !== w) return false;
    if (!alive(p) || p.dimension.id !== dim.id) { w.end(); return false; }
    m?.move(p.location);
    for (const x of incoming(p, 3.6)) { w.hp -= x.damage; w.stored += x.damage; burst(dim, "spark", x.e.location, { color: o.color, count: 12, critical: true }); sound(dim, "doom.doom.ward_hit", x.e.location, 0.8); kill(x); }
    if (now() % 9 === 0) burst(dim, "rune", V.up(p.location, 1), { color: o.color, count: 3, size: 3 });
    if (w.hp <= 0 || now() - born > o.ticks) { w.end(true); return false; }
    return true;
  });
  return true;
}
// ---- 6 Unmaking: power denial
act.unmake = (p, s) => {
  anim(p, "player.unmake");
  const dim = p.dimension, r = 14;
  sound(dim, "doom.doom.unmake", p.location, 1.2);
  model(dim, V.up(p.location, 0.08), KIND.sigil, { hue: HUE.doom, radius: 4, ticks: 30, critical: true });
  for (let i = 0; i < 4; i++) after(1 + i * 3, () => p.isValid && burst(dim, "implode", V.up(p.location, 1.2), { color: i % 2 ? COL.doom : COL.steel, count: 14, size: 5 - i }));
  after(14, () => {
    if (!alive(p)) return;
    ring(dim, V.up(p.location, 0.3), COL.doom, r, 12, true);
    burst(dim, "crackle", V.up(p.location, 1.2), { color: COL.doom, count: 30, size: 4, critical: true });
    shake(dim, p.location, 0.8, 26, 0.5);
    let n = 0;
    for (const e of foes(dim, p.location, r, "doom")) { hurt(e, 12, p, { push: 0.6, lift: 0.2, pierce: true, kind: "unmake" }); if (brain(e)?.nullify?.(110)) { n++; bolt(dim, V.up(p.location, 1.3), chest(e), COL.doom, 0.16, 3, true); } }
    for (const x of [...shots.values()]) if (x.side !== "doom" && x.e.isValid && V.dist(x.e.location, p.location) < r) kill(x);
    if (n) { addDominion(p, 5 * n); note(p, `§a${n} power${n > 1 ? "s" : ""} unmade`); }
    if (s.bubble) s.bubble.pop();
  });
};
// ---- 7 Rune Step: reposition, leaves a mine
act.rune_step = (p, s) => {
  const dim = p.dimension, o = p.getHeadLocation(), d = p.getViewDirection(), from = { ...p.location };
  let l = Math.min(16, reach(dim, o, d, 16) - 0.7), to;
  for (; l > 1; l -= 0.75) {
    const c = V.up(V.mad(o, d, l), -1.5), g = ground(dim, c, 2.2, 1.2), q = g && g.y <= c.y + 1.1 ? g : c;
    if (free(dim, q, 2)) { to = q; break; }
  }
  if (!to) { note(p, "§cNo room to step"); return false; }
  model(dim, V.up(from, 1.1), KIND.portal, { hue: HUE.doom, radius: 0.9, ticks: 14, yaw: p.getRotation().y });
  sound(dim, "doom.doom.blink", from, 1);
  burst(dim, "implode", V.up(from, 1), { color: COL.doom, count: 12, size: 1.6 });
  s.safe = Math.max(s.safe, now() + 9);
  p.teleport(to, { keepVelocity: false });
  anim(p, "player.step");
  glow(dim, V.up(to, 1), COL.doom, 2, 8);
  burst(dim, "ember", V.up(to, 1), { color: COL.doom, count: 10, size: 0.8 });
  sound(dim, "doom.doom.blink", to, 0.7, 1.3);
  after(13, () => { impact(dim, V.up(from, 1), COL.doom, 1.2); if (p.isValid) for (const e of foes(dim, from, 3.8, "doom")) hurt(e, 11, p, { from, push: 1.2, lift: 0.5, heavy: true, kind: "rune" }); });
};
// ---- 8 Raise the Sentinels (units/sentinel.js supplies the unit)
let raiser = (_p) => "The Sentinels do not answer";
export const setRaiser = (f) => { raiser = f; };
act.raise = (p) => { const no = raiser(p); if (no) { note(p, "§c" + no); return false; } anim(p, "player.raise"); return undefined; };

// ---- Ultimate
export function incursion(p) {
  const s = st(p);
  if (s.dominion < 100) { note(p, `§6Dominion ${Math.floor(s.dominion)}%§7 — Incursion needs 100%`); p.playSound("doom.ui.deny"); return false; }
  if (s.jam > now() || s.bubble) { note(p, "§cYour sorcery is suppressed"); return false; }
  tally("doom.incursion"); s.dominion = 0; s.safe = Math.max(s.safe, now() + 30);
  const dim = p.dimension, a = aim(p, 40, 0.9), at = ground(dim, a.point, 40, 1) ?? p.location, r = 12;
  anim(p, "player.incursion");
  sound(dim, "doom.doom.incursion", at, 2);
  const h = Math.min(15, reach(dim, V.up(at, 1), { x: 0, y: 1, z: 0 }, 17) - 1.5);
  const sky = model(dim, V.up(at, h), KIND.incursion, { hue: HUE.incursion, radius: 0.5, ticks: 128, critical: true });
  telegraph(dim, at, r, 128, HUE.incursion);
  let t = 0;
  every(2, () => {
    t += 2;
    sky?.set("radius", clamp(t / 30, 0.05, 1) * 4.5);
    if (t < 30) { if (t % 6 === 0) burst(dim, "implode", V.up(at, h), { color: COL.incursion, count: 14, size: 7 }); return true; }
    if (t % 18 === 12) {
      const q = V.add(at, { x: rand(-6, 6), y: 0, z: rand(-6, 6) });
      bolt(dim, V.up(at, h), q, COL.incursion, 0.45, 5, true);
      impact(dim, q, COL.incursion, 2);
      ring(dim, V.up(at, 0.2), COL.incursion, r, 10, true);
      shake(dim, at, 0.8, 40, 0.5);
      if (p.isValid) for (const e of foes(dim, at, r, "doom")) { hurt(e, 17, p, { from: V.sub(e.location, V.dirFlat(e.location, at)), push: 0.9, lift: 0.35, pierce: true, kind: "incursion" }); brain(e)?.interrupt?.(20); }
    }
    return t < 122;
  });
  return true;
}
export function cast(p, id) {
  const s = st(p);
  if (id === "emerald_ray" && s.ray) return s.ray.stop();
  if (s.bubble && id !== "unmake" && id !== "emerald_ray") { note(p, "§bYou cannot breathe to speak the words"); return; }
  const no = refuse(p, id);
  if (no) { note(p, "§7" + no, 24); p.playSound("doom.ui.deny", { volume: 0.5 }); return; }
  try { if (act[id](p, s) !== false) { commit(p, id); tally("doom." + id); } } catch (x) { report("cast " + id, x); }
}
export const known = (id) => id in act;

/** Incoming damage on a Doom player. Runs inside the before-event, so world changes are deferred. */
export function defend(p, ev, info) {
  const s = st(p), src = info?.source ?? ev.damageSource.damagingEntity, cause = ev.damageSource.cause;
  const world_ = [EntityDamageCause.void, EntityDamageCause.selfDestruct, EntityDamageCause.override].includes(cause);
  if (world_) return;
  if (cause === EntityDamageCause.fall || cause === EntityDamageCause.flyIntoWall) { ev.cancel = true; return; }
  if (s.safe > now()) { ev.cancel = true; if (info) info.stopped = true; return; }
  if (s.halt >= now() && src && !info?.pierce) { ev.cancel = true; if (info) info.stopped = true; system.run(() => parried(p, src, !!info?.heavy || ev.damage > 10)); return; }
  let d = ev.damage * (s.maskOff > now() ? DOOM.unmaskedTaken : DOOM.damageTaken);
  if (s.ward && !info?.pierce) {
    s.ward.hp -= d; s.ward.stored += ev.damage; ev.cancel = true; if (info) info.stopped = true;
    system.run(() => { sound(p.dimension, "doom.doom.ward_hit", p.location, 0.7); burst(p.dimension, "spark", chest(p), { color: COL.doom, count: 8, critical: true }); });
    return;
  }
  ev.damage = d;
}
export function startAbilities() {
  world.afterEvents.entityHurt.subscribe(({ hurtEntity, damage, damageSource }) => {
    const a = damageSource.damagingEntity;
    if (a?.isValid && a.typeId === "minecraft:player" && isDoom(a) && hostile("doom", hurtEntity)) addDominion(a, Math.min(damage, 25) * DOOM.dominionPerDamage);
    if (hurtEntity.isValid && hurtEntity.typeId === "minecraft:player" && isDoom(hurtEntity)) { addDominion(hurtEntity, Math.min(damage, 10) * 0.25); if (damage >= 6) anim(hurtEntity, "player.stagger"); sound(hurtEntity.dimension, "doom.doom.hurt", hurtEntity.location, 0.6); }
  });
}
