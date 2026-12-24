import { EntityDamageCause, system, world } from "@minecraft/server";
import { ABILITY, COL, DOOM, HUE, KIND } from "../config.js";
import { V, after, alive, chest, clamp, every, foes, free, ground, hostile, hurt, inCone, near, now, rand, reach, report, segDist, sideOf, sight, steer } from "../core/util.js";
import { anim, beam, bolt, burst, glow, impact, model, ring, shake, slam, sound, telegraph } from "../core/fx.js";
import { fire, incoming, kill, reflect, shots } from "../core/projectiles.js";
import { tally } from "../core/debug.js";
import { brain } from "../units/registry.js";
import { addDominion, commit, cooldown, note, refuse, spend, st } from "./state.js";
import { toggleFlight } from "./flight.js";
import { filming, play } from "../ui/cinema.js";
import { isDoom } from "./suit.js";
import { form, swapped } from "./forms.js";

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
/** Other files add powers here (the armor forms do). */
export const teach = (id, f) => { act[id] = f; };
let immune = (_p, _cause) => false;
export const setImmune = (f) => { immune = f; };
/** Set by the coven and the battle director; Doom's casting must not depend on either being present. */
let echo = (_p, _at) => {}, voice = (_p, _key) => {};
export const setEcho = (f) => { echo = f; };
export const setVoice = (f) => { voice = f; };
const big = (e) => e.typeId === "doom:sentinel";

// ---- 1 Emerald Ray: sustained beam that pierces, forks and ends in a blast
act.emerald_ray = (p, s) => {
  const dim = p.dimension, b = beam(dim, form(p).hue, 0.58);
  let t = 0, live = true;
  sound(dim, "doom.doom.ray_start", p.location, 1.2);
  const stop = () => { if (!live) return; live = false; b.end(); s.ray = undefined; try { p.playAnimation("animation.doom.player.halt", { blendOutTime: 0.1, stopExpression: "1", controller: "doom_act" }); } catch { /* left */ } cooldown(p, "emerald_ray", ABILITY.emerald_ray.cooldown); };
  s.ray = { stop };
  every(1, () => {
    if (!live) return false;
    if (!alive(p) || !isDoom(p) || p.dimension.id !== dim.id) { stop(); return false; }
    const a = aim(p, 38), from = hand(p);
    b.aim(from, a.point);
    if (t % 24 === 0) { anim(p, "player.ray"); sound(dim, "doom.doom.ray_loop", p.location, 0.8, 1 + t * 0.003); }
    if (t === 6) echo(p, a.target);
    if (t % 2 === 0) { burst(dim, "spark", a.point, { color: form(p).col, count: 6, size: 1 }); burst(dim, "crackle", from, { color: form(p).col, count: 3, size: 0.6 }); }
    const last = t >= 50;
    if (t % 8 === 3 || last) {
      if (!last && t > 4 && !spend(p, 2)) { stop(); return false; }
      const hit = near(dim, V.lerp(from, a.point, 0.5), V.dist(from, a.point) / 2 + 3, (x) => x.id !== p.id && (x.id === a.target?.id || hostile("doom", x)) && segDist(chest(x), from, a.point) < (big(x) ? 2.2 : 1.25));
      for (const e of hit) hurt(e, last ? 24 : 11, p, { push: last ? 1.8 : 0.1, lift: last ? 0.45 : 0, heavy: last, kind: "ray" });
      if (hit.length && !last) { const c = chest(hit[hit.length - 1]), seen = new Set(hit.map((e) => e.id)); for (const e of foes(dim, c, 7, "doom").filter((x) => !seen.has(x.id)).slice(0, 2)) { bolt(dim, c, chest(e), form(p).col, 0.18, 3); hurt(e, 6, p, { kind: "ray" }); } }
      glow(dim, a.point, form(p).col, 1.6, 5);
    }
    if (last) {
      slam(dim, a.point, form(p).col, 4.5); impact(dim, a.point, form(p).col, 2.2); burst(dim, "crackle", a.point, { color: form(p).col, count: 18, size: 3 });
      for (const e of foes(dim, a.point, 4.6, "doom")) hurt(e, 18, p, { from: a.point, push: 1.4, lift: 0.5, heavy: true, kind: "ray" });
      stop(); return false;
    }
    t++;
    return true;
  });
};
// ---- 1s Emerald Storm: lightning that chooses its own targets
act.storm = (p) => {
  const dim = p.dimension; anim(p, "player.storm"); sound(dim, "doom.doom.storm", p.location, 1.4); voice(p, "storm");
  model(dim, V.up(p.location, 0.08), KIND.sigil, { hue: form(p).hue, radius: 5, ticks: 80, critical: true });
  for (let i = 0; i < 4; i++) after(1 + i * 4, () => p.isValid && bolt(dim, V.up(p.location, 13), V.up(p.location, 2.4), form(p).col, 0.35, 5, true));
  after(8, () => echo(p, foes(dim, p.location, 24, "doom")[0]));
  let n = 0;
  after(15, () => every(5, () => {
    if (!alive(p) || p.dimension.id !== dim.id || n++ >= 13) return false;
    const l = foes(dim, p.location, 24, "doom"), x = l.length ? l[n % l.length] : undefined, a = rand(0, 6.28), d = rand(5, 14);
    const g = x ? { ...x.location } : ground(dim, V.add(p.location, { x: Math.sin(a) * d, y: 0, z: Math.cos(a) * d }), 16, 6);
    if (!g) return true;
    bolt(dim, V.up(g, 18), g, form(p).col, 0.5, 6, true); impact(dim, V.up(g, 0.4), form(p).col, 1.5, "doom.hero.thunder"); ring(dim, V.up(g, 0.15), form(p).col, 2.8, 8, true);
    for (const e of foes(dim, g, 2.8, "doom")) { hurt(e, 17, p, { from: g, push: 0.7, lift: 0.4, heavy: true, kind: "storm" }); brain(e)?.interrupt?.(10); }
    return true;
  }));
};
// ---- 2 Gauntlet Repulse: space maker, projectile answer
act.repulse = (p, s) => {
  if (s.flying && p.getViewDirection().y < -0.35) return meteor(p, s);
  anim(p, "player.repulse");
  const wave = (o, d, scale) => {
    const dim = p.dimension, fr = hand(p);
    sound(dim, "doom.doom.repulse", o, 1.3 * scale, 2 - scale);
    for (let i = 1; i < 7; i++) after(i, () => glow(dim, V.mad(fr, d, i * 2.1), COL.tech, (0.8 + i * 0.8) * scale, 5));
    burst(dim, "spark", V.mad(fr, d, 1), { color: COL.tech, count: 24, size: 2 }); shake(dim, o, 0.5 * scale, 16, 0.25);
    for (const x of incoming(p, 13)) if (inCone(o, d, x.e.location, 0.3)) reflect(x, p, "doom", COL.tech);
    for (const e of near(dim, o, 14, (x) => x.id !== p.id && hostile("doom", x) && (V.dist(x.location, p.location) < 3.2 || inCone(o, d, chest(x), 0.5)))) {
      const k = 1 - V.dist(e.location, o) / 22;
      if (hurt(e, (22 * k + 4) * scale, p, { from: p.location, push: 4 * k * scale, lift: 0.65, heavy: true, kind: "repulse" })) brain(e)?.interrupt?.(24);
    }
  };
  after(5, () => { if (!alive(p)) return; const o = p.getHeadLocation(), d = p.getViewDirection(); wave(o, d, 1); after(9, () => alive(p) && wave(o, d, 0.5)); });
};
/** Repulse in flight while looking down: straight into the ground. */
function meteor(p, s) {
  const dim = p.dimension, d = p.getViewDirection(); let n = 0;
  tally("doom.meteor"); toggleFlight(p, false); s.dive = 0; s.safe = Math.max(s.safe, now() + 30); anim(p, "player.slam"); sound(dim, "doom.doom.missile", p.location, 1.4, 0.6);
  every(1, () => {
    if (!alive(p)) return false;
    if (!p.isOnGround && n++ < 40) { const v = p.getVelocity(); p.applyImpulse({ x: (d.x * 1.1 - v.x) * 0.4, y: (Math.min(-1.3, d.y * 1.9) - v.y) * 0.5, z: (d.z * 1.1 - v.z) * 0.4 }); burst(dim, "trail", V.up(p.location, 0.8), { color: form(p).col, count: 5, size: 2.6 }); return true; }
    const at = { ...p.location };
    anim(p, "player.land"); slam(dim, at, form(p).col, 7.5); impact(dim, V.up(at, 0.4), form(p).col, 2.4, "doom.doom.crash"); model(dim, V.up(at, 0.08), KIND.sigil, { hue: form(p).hue, radius: 5, ticks: 24, critical: true });
    for (const e of foes(dim, at, 7.5, "doom")) { hurt(e, 34 * (1.2 - V.dist(e.location, at) / 12), p, { from: at, push: 2.2, lift: 0.8, heavy: true, kind: "meteor" }); brain(e)?.interrupt?.(28); }
    return false;
  });
}
// ---- 2s Tyrant's Crush: gather them, then strike once
act.crush = (p) => {
  const dim = p.dimension, a = aim(p, 26, 0.94), c = ground(dim, a.point, 20, 2) ?? a.point, r = 7;
  anim(p, "player.grip"); sound(dim, "doom.doom.grip", c, 1.4); voice(p, "grip");
  const sig = model(dim, V.up(c, 0.08), KIND.sigil, { hue: form(p).hue, radius: r, ticks: 30, critical: true });
  for (let i = 3; i < 25; i += 2) after(i, () => { if (!alive(p)) return; if (i % 6 === 3) { burst(dim, "implode", V.up(c, 1), { color: form(p).col, count: 14, size: r }); sig?.set("radius", r * (1 - i / 60)); } for (const e of foes(dim, c, r + 1, "doom")) { if (big(e)) continue; const d = V.sub(c, e.location), l = V.len(d); if (l > 0.8) steer(e, V.add(V.mul(V.norm(d), Math.min(0.55, l * 0.2)), { x: 0, y: 0.1, z: 0 }), 0.7); if (i === 3) brain(e)?.interrupt?.(30); } });
  after(26, () => {
    if (!alive(p)) return;
    slam(dim, c, form(p).col, r); impact(dim, V.up(c, 0.5), form(p).col, 2.6, "doom.doom.crash"); bolt(dim, V.up(c, 14), c, form(p).col, 0.7, 3, true); shake(dim, c, 0.9, 36, 0.5);
    for (const e of foes(dim, c, r, "doom")) hurt(e, 32, p, { from: c, push: 1.6, lift: 0.9, heavy: true, kind: "crush" });
  });
};
// ---- 3 Missiles: three salvos, every target covered
act.missiles = (p) => {
  anim(p, "player.missiles");
  const o = p.getHeadLocation(), d = p.getViewDirection();
  const t = foes(p.dimension, o, 46, "doom").filter((e) => inCone(o, d, chest(e), 0.45) && sight(p.dimension, o, chest(e))).sort((a, b) => V.dist(a.location, o) - V.dist(b.location, o)).slice(0, 8);
  for (const e of t) ring(p.dimension, V.up(e.location, 0.1), COL.ember, 1.5, 18, true);
  for (let i = 0; i < 12; i++) after(5 + i + Math.floor(i / 4) * 6, () => {
    if (!alive(p)) return;
    const f = p.getViewDirection(), flat = V.norm({ x: f.x, y: 0, z: f.z }), r = V.right(flat), side = i % 2 ? 1 : -1;
    const from = V.mad(V.mad(V.up(p.getHeadLocation(), 0.1), r, 0.6 * side), flat, 0.5), live = t.filter(alive);
    fire(p, "missile", from, V.mul(V.norm({ x: f.x + r.x * side * rand(0.2, 0.7), y: f.y + rand(0.25, 0.75), z: f.z + r.z * side * rand(0.2, 0.7) }), 0.8), { side: "doom", target: live[i % Math.max(1, live.length)] ?? aim(p, 46).target, turn: 0.22, delay: 4, accel: 1.05, max: 1.5, damage: 9, splash: 2.4, color: COL.ember, life: 70, push: 0.4 });
    sound(p.dimension, "doom.doom.missile", from, 0.7, rand(0.95, 1.2));
  });
};
// ---- 4 Sovereign Halt: the parry
act.halt = (p, s) => {
  anim(p, "player.halt");
  s.halt = now() + 14; s.halted = false;
  // Nothing came: the raised hand takes hold of whoever Doom is facing instead.
  after(16, () => { if (!alive(p) || s.halted || s.bubble) return; const x = aim(p, 11, 0.93).target; if (x && alive(x) && hostile("doom", x)) seize(p, x, 0.65); });
  sound(p.dimension, "doom.doom.halt", p.location, 0.8);
  glow(p.dimension, hand(p), COL.gold, 1.2, 12, true);
  ring(p.dimension, V.up(p.location, 0.1), COL.gold, 1.8, 12);
  every(1, () => {
    if (!p.isValid || s.halt < now()) return false;
    for (const x of incoming(p, 5.5)) { reflect(x, p, "doom", COL.gold); parried(p, x.owner, x.heavy); }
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
  voice(p, "parry");
  if (attacker && alive(attacker)) { bolt(dim, hand(p), chest(attacker), COL.gold, 0.26, 3, true); hurt(attacker, heavy ? 30 : 16, p, { from: p.location, push: 3, lift: 0.55, pierce: true, kind: "parry" }); brain(attacker)?.interrupt?.(heavy ? 64 : 40, true); }
  for (const e of foes(dim, p.location, 6, "doom")) if (e.id !== attacker?.id) { hurt(e, 8, p, { from: p.location, push: 1.4, lift: 0.3, kind: "parry" }); brain(e)?.interrupt?.(20); }
}
// ---- 4s Iron Grip: lift one enemy and drive them into the floor
act.grip = (p) => {
  const x = aim(p, 18, 0.93).target;
  if (!x || !alive(x) || !hostile("doom", x)) { note(p, "§7No one within your grasp"); return false; }
  seize(p, x, 1); return undefined;
};
function seize(p, x, scale) {
  const dim = p.dimension, home = { ...x.location }, heavy = big(x); tally("doom.seize");
  anim(p, "player.grip"); sound(dim, "doom.doom.grip", x.location, 1.2); voice(p, "grip"); brain(x)?.interrupt?.(34, true);
  for (let i = 2; i < 25; i++) after(i, () => {
    if (!alive(p) || !alive(x) || x.dimension.id !== dim.id) return;
    if (!heavy) steer(x, V.mul(V.sub(V.up(home, Math.min(3.2, i * 0.24)), x.location), 0.4), 0.8);
    if (i % 4 === 2) { bolt(dim, hand(p), chest(x), form(p).col, 0.16, 3); burst(dim, "crackle", chest(x), { color: form(p).col, count: 6, size: 1.1 }); }
    if (i % 8 === 6) hurt(x, 4 * scale, p, { pierce: true, kind: "grip" });
  });
  after(26, () => {
    if (!alive(p) || !alive(x) || x.dimension.id !== dim.id) return;
    const g = ground(dim, x.location, 12, 1) ?? x.location;
    if (!heavy) try { x.clearVelocity(); x.applyImpulse({ x: 0, y: -1.6, z: 0 }); } catch { /* gone */ }
    after(heavy ? 1 : 3, () => { slam(dim, g, form(p).col, 4); impact(dim, V.up(g, 0.4), form(p).col, 1.8, "doom.doom.crash"); for (const e of foes(dim, g, 4, "doom")) hurt(e, (e.id === x.id ? 26 : 12) * scale, p, { from: g, push: e.id === x.id ? 0.4 : 1.4, lift: 0.4, heavy: true, pierce: e.id === x.id, kind: "grip" }); });
  });
}
// ---- 5 Arcane Ward: bubble that stores what it stops
act.ward = (p) => { anim(p, "player.ward"); raiseWard(p, { hue: form(p).hue, color: form(p).col, hp: 160, ticks: 200, boom: true }); };
/** Also used by Heliodor, whose halo shields Doom without the closing blast. */
export function raiseWard(p, o) {
  const s = st(p), dim = p.dimension;
  if (s.ward && !o.boom) return false;
  s.ward?.end();
  const m = model(dim, p.location, KIND.dome, { hue: o.hue, radius: 3.4, critical: true }), born = now();
  sound(dim, "doom.doom.ward", p.location, 1);
  const w = { hp: o.hp, stored: 0, lash: 0, color: o.color, boom: !!o.boom, end: (boom = false) => {
    if (s.ward !== w) return;
    s.ward = undefined; m?.end();
    if (!boom || !p.isValid) return;
    sound(p.dimension, "doom.doom.ward_break", p.location, 1.1);
    if (!o.boom) return;
    const at = p.location; slam(p.dimension, at, o.color, 7.5); impact(p.dimension, V.up(at, 1), o.color, 2); for (let i = 0; i < 6; i++) bolt(p.dimension, V.up(at, 1.2), V.add(at, { x: Math.sin(i * 1.047) * 7, y: 0.2, z: Math.cos(i * 1.047) * 7 }), o.color, 0.2, 4, true);
    for (const e of foes(p.dimension, at, 7.5, "doom")) hurt(e, 16 + Math.min(55, w.stored * 0.6), p, { push: 2.2, lift: 0.6, heavy: true, kind: "ward" });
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
  const dim = p.dimension, r = 18;
  voice(p, "unmake"); after(4, () => echo(p, foes(dim, p.location, r, "doom")[0]));
  sound(dim, "doom.doom.unmake", p.location, 1.2);
  model(dim, V.up(p.location, 0.08), KIND.sigil, { hue: form(p).hue, radius: 6, ticks: 34, critical: true });
  for (let i = 0; i < 4; i++) after(1 + i * 3, () => p.isValid && burst(dim, "implode", V.up(p.location, 1.2), { color: i % 2 ? form(p).col : COL.steel, count: 14, size: 5 - i }));
  after(14, () => {
    if (!alive(p)) return;
    ring(dim, V.up(p.location, 0.3), form(p).col, r, 12, true);
    burst(dim, "crackle", V.up(p.location, 1.2), { color: form(p).col, count: 30, size: 4, critical: true });
    shake(dim, p.location, 0.8, 26, 0.5);
    let n = 0;
    for (const e of foes(dim, p.location, r, "doom")) { hurt(e, 26, p, { push: 1, lift: 0.4, pierce: true, kind: "unmake" }); const c = { ...e.location }; if (n < 8) { bolt(dim, V.up(c, 0.1), V.up(c, 9), form(p).col, 0.45, 2, true); ring(dim, V.up(c, 0.15), form(p).col, 2.4, 14, true); } if (brain(e)?.nullify?.(130)) { n++; bolt(dim, V.up(p.location, 1.3), chest(e), form(p).col, 0.2, 3, true); } }
    for (const x of [...shots.values()]) if (x.side !== "doom" && x.e.isValid && V.dist(x.e.location, p.location) < r) kill(x);
    if (n) { addDominion(p, 5 * n); note(p, `§a${n} power${n > 1 ? "s" : ""} unmade`); }
    if (s.bubble) s.bubble.pop();
  });
};
// ---- 7 Rune Step: reposition, leaves a mine
act.rune_step = (p, s) => {
  const dim = p.dimension, o = p.getHeadLocation(), d = p.getViewDirection(), from = { ...p.location };
  let l = Math.min(20, reach(dim, o, d, 20) - 0.7), to;
  for (; l > 1; l -= 0.75) {
    const c = V.up(V.mad(o, d, l), -1.5), g = ground(dim, c, 2.2, 1.2), q = g && g.y <= c.y + 1.1 ? g : c;
    if (free(dim, q, 2)) { to = q; break; }
  }
  if (!to) { note(p, "§cNo room to step"); return false; }
  model(dim, V.up(from, 1.1), KIND.portal, { hue: form(p).hue, radius: 0.9, ticks: 14, yaw: p.getRotation().y });
  sound(dim, "doom.doom.blink", from, 1);
  burst(dim, "implode", V.up(from, 1), { color: form(p).col, count: 12, size: 1.6 });
  s.safe = Math.max(s.safe, now() + 9);
  p.teleport(to, { keepVelocity: false });
  anim(p, "player.step");
  glow(dim, V.up(to, 1), form(p).col, 2, 8);
  burst(dim, "ember", V.up(to, 1), { color: form(p).col, count: 10, size: 0.8 });
  sound(dim, "doom.doom.blink", to, 0.7, 1.3);
  const cut = new Set();
  for (const e of foes(dim, V.lerp(from, to, 0.5), V.dist(from, to) / 2 + 2, "doom")) if (segDist(chest(e), V.up(from, 1), V.up(to, 1)) < 1.7) { cut.add(e.id); hurt(e, 14, p, { push: 0.4, lift: 0.3, kind: "rune" }); burst(dim, "spark", chest(e), { color: form(p).col, count: 12, size: 1.2 }); brain(e)?.interrupt?.(12); }
  after(2, () => { if (!alive(p)) return; ring(dim, V.up(to, 0.15), form(p).col, 3.6, 8, true); shake(dim, to, 0.25, 12, 0.2); for (const e of foes(dim, to, 3.6, "doom")) if (!cut.has(e.id)) hurt(e, 14, p, { from: to, push: 1.4, lift: 0.4, heavy: true, kind: "rune" }); });
  after(13, () => { slam(dim, from, form(p).col, 4.4); impact(dim, V.up(from, 1), form(p).col, 1.7); if (p.isValid) for (const e of foes(dim, from, 4.4, "doom")) hurt(e, 22, p, { from, push: 1.4, lift: 0.6, heavy: true, kind: "rune" }); });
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
  tally("doom.incursion"); s.dominion = 0; s.safe = Math.max(s.safe, now() + 60);
  const dim = p.dimension, a = aim(p, 44, 0.9), at = ground(dim, a.point, 40, 1) ?? p.location, r = 16;
  anim(p, "player.incursion"); voice(p, "incursion");
  sound(dim, "doom.doom.incursion", at, 2);
  const h = Math.min(18, reach(dim, V.up(at, 1), { x: 0, y: 1, z: 0 }, 20) - 1.5), f = V.dirFlat(at, p.location), side = V.right(f);
  const sky = model(dim, V.up(at, h), KIND.incursion, { hue: HUE.incursion, radius: 0.5, ticks: 134, critical: true });
  telegraph(dim, at, r, 130, HUE.incursion);
  if (h > 9) play(p, [{ at: V.add(V.mad(V.mad(p.location, f, -2.6), side, 1.5), { x: 0, y: 0.7, z: 0 }), to: V.add(V.mad(V.mad(p.location, f, -3.6), side, 2.1), { x: 0, y: 0.5, z: 0 }), look: V.lerp(V.up(p.location, 2.2), V.up(at, h), 0.35), ticks: 34 }]);
  let t = 0;
  every(2, () => {
    t += 2;
    sky?.set("radius", clamp(t / 30, 0.05, 1) * (t > 118 ? 8 : 6));
    if (t < 30) { if (t % 4 === 0) burst(dim, "implode", V.up(at, h), { color: COL.incursion, count: 18, size: 9 }); return true; }
    if (t < 118 && p.isValid) for (const e of foes(dim, at, r, "doom")) if (!big(e)) { const d = V.dirFlat(e.location, at); if (V.flat(e.location, at) > 3) steer(e, V.add(e.getVelocity(), { x: d.x * 0.09, y: 0, z: d.z * 0.09 }), 1); }
    if (t % 14 === 2 && t < 118) {
      for (let i = 0; i < 2; i++) { const q = V.add(at, { x: rand(-8, 8), y: 0, z: rand(-8, 8) }); bolt(dim, V.up(at, h), q, COL.incursion, 0.55, 6, true); impact(dim, q, COL.incursion, 2.2); }
      ring(dim, V.up(at, 0.2), COL.incursion, r, 10, true); shake(dim, at, 0.8, 44, 0.5);
      if (p.isValid) for (const e of foes(dim, at, r, "doom")) { hurt(e, 24, p, { from: V.sub(e.location, V.dirFlat(e.location, at)), push: 0.7, lift: 0.35, pierce: true, kind: "incursion" }); brain(e)?.interrupt?.(20, true); }
    }
    if (t < 126) return true;
    // The rift falls.
    sky?.end(); for (let i = 0; i < 5; i++) bolt(dim, V.up(at, h), V.add(at, { x: Math.sin(i * 1.257) * 5, y: 0, z: Math.cos(i * 1.257) * 5 }), COL.incursion, 0.8, 4, true);
    slam(dim, at, COL.incursion, r); impact(dim, V.up(at, 1), COL.white, 4, "doom.doom.crash"); ring(dim, V.up(at, 1.2), COL.white, r + 4, 14, true); shake(dim, at, 1.2, 70, 0.9);
    if (p.isValid) for (const e of foes(dim, at, r, "doom")) hurt(e, 60, p, { from: at, push: 2.4, lift: 1, pierce: true, kind: "incursion" });
    return false;
  });
  return true;
}
export function cast(p, id) {
  const s = st(p);
  if (id === "emerald_ray" && s.ray) return s.ray.stop();
  if (filming(p)) return;
  if (p.isSneaking && !s.flying && ABILITY[id].sneak) id = ABILITY[id].sneak;
  id = swapped(p, id);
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
  if (immune(p, cause)) { ev.cancel = true; if (info) info.stopped = true; return; }
  if (cause === EntityDamageCause.fall || cause === EntityDamageCause.flyIntoWall) { ev.cancel = true; return; }
  if (s.safe > now()) { ev.cancel = true; if (info) info.stopped = true; return; }
  if (s.halt >= now() && src && !info?.pierce) { ev.cancel = true; if (info) info.stopped = true; system.run(() => parried(p, src, !!info?.heavy || ev.damage > 10)); return; }
  let d = ev.damage * (s.maskOff > now() ? DOOM.unmaskedTaken : DOOM.damageTaken);
  if (s.ward && !info?.pierce) {
    s.ward.hp -= d; s.ward.stored += ev.damage; ev.cancel = true; if (info) info.stopped = true;
    const w = s.ward, lash = w.boom && src && w.lash <= now(); if (lash) w.lash = now() + 10;
    system.run(() => { sound(p.dimension, "doom.doom.ward_hit", p.location, 0.7); burst(p.dimension, "spark", chest(p), { color: w.color, count: 8, critical: true }); if (lash && alive(src) && hostile("doom", src) && V.dist(src.location, p.location) < 16) { bolt(p.dimension, chest(p), chest(src), w.color, 0.2, 3, true); hurt(src, 9, p, { push: 0.8, lift: 0.2, kind: "ward" }); } });
    return;
  }
  ev.damage = d;
}
/** Bare gauntlets: every third blow in a row breaks the ground. */
function punch(p, e) {
  const s = st(p), t = now(), dim = p.dimension, c = chest(e);
  s.blows = t - (s.blowAt ?? -99) < 34 ? (s.blows ?? 0) + 1 : 1; s.blowAt = t;
  impact(dim, c, form(p).col, s.blows >= 3 ? 1.7 : 0.55, "doom.hero.punch");
  if (s.blows < 3) return;
  s.blows = 0; tally("doom.finisher"); anim(p, "player.throw"); slam(dim, e.location, form(p).col, 4); sound(dim, "doom.doom.crash", c, 0.8, 1.3);
  for (const f of foes(dim, e.location, 4, "doom")) { hurt(f, DOOM.finisher, p, { from: p.location, push: 2.4, lift: 0.6, heavy: true, kind: "finisher" }); brain(f)?.interrupt?.(22); }
}
export function startAbilities() {
  world.afterEvents.entityHitEntity.subscribe(({ damagingEntity: p, hitEntity: e }) => { if (p.typeId === "minecraft:player" && isDoom(p) && alive(e) && hostile("doom", e)) punch(p, e); });
  world.afterEvents.entityHurt.subscribe(({ hurtEntity, damage, damageSource }) => {
    const a = damageSource.damagingEntity;
    if (a?.isValid && a.typeId === "minecraft:player" && isDoom(a) && hostile("doom", hurtEntity)) addDominion(a, Math.min(damage, 25) * DOOM.dominionPerDamage);
    if (hurtEntity.isValid && hurtEntity.typeId === "minecraft:player" && isDoom(hurtEntity)) { addDominion(hurtEntity, Math.min(damage, 10) * 0.25); if (damage >= 6) anim(hurtEntity, "player.stagger"); sound(hurtEntity.dimension, "doom.doom.hurt", hurtEntity.location, 0.6); }
  });
}
