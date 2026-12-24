import { COL, HALL, HUE, KIND, POWER, VARIANT } from "../config.js";
import { V, after, alive, chest, every, foes, free, ground, hostile, hurt, near, now, reach, report, say, sight, sideOf } from "../core/util.js";
import { anim, bolt, glow, impact, model, ring, shake, slam, sound } from "../core/fx.js";
import { incoming, reflect } from "../core/projectiles.js";
import { pref } from "../core/store.js";
import { filming } from "../ui/cinema.js";
import { brain } from "../units/registry.js";
import { SPEC, call, called, guestLimit } from "../units/kin.js";
import { tally } from "../rules/debug.js";
import { door } from "./doors.js";
import { isWright } from "./role.js";
import { st } from "./state.js";

const yaw = (p) => p.getRotation().y;
export const tell = (p, s) => { try { p.onScreenDisplay.setActionBar(s); } catch { /* left */ } };
/** Touch aiming is coarse, so the nearest visible foe in a narrow cone wins; otherwise the exact view ray. */
export function aim(p, range, cos = 0.965) {
  const o = p.getHeadLocation(), d = p.getViewDirection(); let best, score = cos;
  for (const e of near(p.dimension, o, range, (x) => x.id !== p.id && hostile("wright", x))) { const c = chest(e), k = V.dot(V.norm(V.sub(c, o)), d); if (k > score && sight(p.dimension, o, c)) { score = k; best = e; } }
  const l = reach(p.dimension, o, d, range); return { target: best, point: best ? { ...best.location } : V.mad(o, d, Math.max(1, l - 0.4)) };
}
const act = {};
// ---- Doorstep: a pair of doors that really are one doorway
act.doorstep = (p, s) => {
  const dim = p.dimension, o = p.getHeadLocation(), d = p.getViewDirection(), from = { ...p.location }; let to;
  for (let l = Math.min(28, reach(dim, o, d, 28) - 0.7); l > 1.5; l -= 0.75) { const c = V.up(V.mad(o, d, l), -1.5), g = ground(dim, c, 3, 1.2), q = g && g.y <= c.y + 1.1 ? g : c; if (free(dim, q, 2)) { to = q; break; } }
  if (!to) { tell(p, "§7No room for a door there"); return false; }
  s.pair?.end(); const f = V.norm({ x: d.x, y: 0, z: d.z }), here = V.mad(from, f, 1.1), a = door(dim, here, { yaw: yaw(p) + 180 }), b = door(dim, to, { yaw: yaw(p) }); let t = 0;
  const out = new Map([[p.id, now() + 14]]), step = (e, x) => { out.set(e.id, now() + 14); e.teleport(x, { rotation: e.getRotation(), ...(e.typeId === "minecraft:player" ? {} : { keepVelocity: true }) }); glow(dim, V.up(x, 1), COL.lamp, 1.8, 8); sound(dim, "ajar.fx.whoosh", x, 0.7, 1.3); };
  const pair = { end: () => { if (s.pair !== pair) return; s.pair = undefined; a?.end(); b?.end(); } }; s.pair = pair; s.safe = Math.max(s.safe, now() + 8); s.soft = now() + 200; // no one breaks a leg on their own doorstep
  anim(p, "player.turnkey"); after(3, () => { if (alive(p)) step(p, V.mad(to, f, 0.9)); });
  every(2, () => {
    if (s.pair !== pair) return false; if ((t += 2) > 160 || !p.isValid) { pair.end(); return false; }
    for (const [x, y, k] of [[here, to, 0.9], [to, here, -0.9]]) for (const e of near(dim, x, 1.3, (q) => q.typeId === "minecraft:player" || sideOf(q) === "wright")) if ((out.get(e.id) ?? 0) < now() && V.flat(e.location, x) < 0.75) step(e, V.mad(y, f, k));
    return true;
  });
  return undefined;
};
// ---- Trapdoor
const tall = (e) => e.getHeadLocation().y - e.location.y > 5;
act.exile = (p) => {
  const dim = p.dimension, a = aim(p, 30, 0.93); if (!a.target) { tell(p, "§7No one is standing there"); return false; }
  const l = foes(dim, a.target.location, 3, "wright").sort((x, y) => V.dist(x.location, a.point) - V.dist(y.location, a.point)).slice(0, 3); anim(p, "player.drop");
  for (const e of l) {
    const g = ground(dim, e.location, 12, 1) ?? e.location, up = Math.min(17, reach(dim, V.up(e.location, 2), { x: 0, y: 1, z: 0 }, 20)); brain(e)?.interrupt?.(50);
    if (tall(e) || up < 5) { door(dim, V.up(g, 0.05), { tilt: 90, size: 1.6, ticks: 24 }); after(10, () => { if (alive(e)) { hurt(e, 24, p, { push: 0.4, lift: 0.4, heavy: true, kind: "door" }); slam(dim, g, COL.lamp, 3); } }); continue; }
    door(dim, V.up(g, 0.05), { tilt: 90, size: 1.3, ticks: 22 }); const sky = V.up(g, up - 0.5); door(dim, sky, { tilt: -90, size: 1.3, ticks: 40, wait: 4 });
    after(9, () => {
      if (!alive(e) || e.dimension.id !== dim.id) return; e.teleport(V.up(sky, -2.2), { keepVelocity: false }); sound(dim, "ajar.fx.whoosh", sky, 1, 0.7); let n = 0;
      every(1, () => {
        if (!alive(e)) return false; const v = e.getVelocity(); if (n++ > 3 && n < 50 && !e.isOnGround && e.location.y > g.y + 0.6) { e.applyImpulse({ x: -v.x * 0.5, y: Math.max(-0.2, -1.5 - v.y), z: -v.z * 0.5 }); return true; } if (n <= 4) return true;
        slam(dim, e.location, COL.lamp, 3.4); impact(dim, V.up(e.location, 0.4), COL.lamp, 1.6, "ajar.fx.hammer"); for (const x of foes(dim, e.location, 3.4, "wright")) hurt(x, x.id === e.id ? 28 : 12, p, { push: x.id === e.id ? 0 : 1, lift: 0.35, heavy: true, kind: "door" }); brain(e)?.interrupt?.(24); return false;
      });
    });
  }
  return undefined;
};
// ---- Answering Door
act.answer = (p, s) => {
  const dim = p.dimension, f = V.fromYaw(yaw(p)); s.answer = now() + 30; anim(p, "player.hold"); const d = door(dim, V.mad(p.location, f, 1.2), { yaw: yaw(p) + 180, ticks: 32 }); let t = 0;
  every(1, () => { if (!alive(p) || s.answer < now() || t++ > 32) return false; const g = V.mad(p.location, V.fromYaw(yaw(p)), 1.2); if (d?.e.isValid) try { d.e.teleport(g, { rotation: { x: 0, y: yaw(p) + 180 } }); } catch { /* unloaded */ } for (const x of incoming(p, 4.5)) { answered(p, x.owner, x.damage); reflect(x, p, "wright", COL.lamp); } return true; });
};
/** What went in at the front comes out behind them. */
export function answered(p, src, damage) {
  const dim = p.dimension, back = V.mad(src.location, V.fromYaw(src.getRotation().y), -1.3); tally("answered"); door(dim, back, { yaw: V.yaw(V.dirFlat(back, src.location)) + 180, ticks: 16, quiet: true });
  ring(dim, V.up(p.location, 0.2), COL.lamp, 2.6, 8, true); sound(dim, "ajar.fx.clank", p.location, 1, 0.8); after(4, () => { if (alive(src)) { hurt(src, Math.min(40, 10 + damage * 1.4), alive(p) ? p : undefined, { from: back, push: 1.4, lift: 0.35, heavy: true, kind: "door" }); impact(dim, chest(src), COL.lamp, 1, "ajar.fx.punch"); brain(src)?.interrupt?.(20); } });
}
// ---- Slam, and The Long Hall
function shut(p, at, turn, size, damage, r) {
  const dim = p.dimension, d = door(dim, at, { yaw: turn, size }); for (const e of foes(dim, at, r, "wright")) if (!tall(e)) brain(e)?.interrupt?.(12);
  after(10, () => { d?.end(true); after(3, () => { if (!p.isValid) return; const s = V.right(V.fromYaw(turn)); shake(dim, at, 0.3 * size, 20, 0.25); bolt(dim, V.add(V.mad(at, s, r), { x: 0, y: 1, z: 0 }), V.add(V.mad(at, s, -r), { x: 0, y: 1, z: 0 }), COL.white, 0.26, 2, true); impact(dim, V.up(at, 1), COL.lamp, size, null); for (const e of foes(dim, at, r, "wright")) if (hurt(e, damage, p, { from: at, push: 0.8, lift: 0.4, heavy: true, kind: "door" })) brain(e)?.interrupt?.(22); }); });
}
act.slam = (p) => { const a = aim(p, 24), g = ground(p.dimension, V.up(a.point, 0.5), 14, 1) ?? a.point; anim(p, "player.shut"); shut(p, g, yaw(p), 2, 34, 3.8); };
act.hall = (p, s) => {
  if ((s.ready.hall ?? 0) > now()) { tell(p, `§7The Long Hall: ${Math.ceil((s.ready.hall - now()) / 20)}s`); return false; }
  const dim = p.dimension, c = { ...p.location }; s.ready.hall = now() + HALL; s.safe = Math.max(s.safe, now() + 30); anim(p, "player.hall"); sound(dim, "ajar.fx.bell", c, 1.5, 0.5); model(dim, V.up(c, 0.08), KIND.sigil, { hue: HUE.lamp, radius: 10, ticks: 70, critical: true });
  for (let i = 0; i < 10; i++) after(6 + i * 4, () => { if (!alive(p)) return; const k = i * 0.628 * 3, at = { x: c.x + Math.sin(k) * 7.5, y: c.y, z: c.z + Math.cos(k) * 7.5 }; shut(p, ground(dim, V.up(at, 3), 9, 1) ?? at, V.yaw(V.dirFlat(at, c)), 2.2, 26, 5.4); });
  return undefined;
};
// ---- Knock
act.knock = (p) => {
  const id = String(pref(p, "guest", VARIANT[0])); if (called(p).length >= guestLimit()) { tell(p, "§7The house is full"); return false; }
  const f = V.fromYaw(yaw(p)), r = V.right(f), at = [V.mad(V.mad(p.location, f, 2.5), r, 1.8), V.mad(V.mad(p.location, f, 2.5), r, -1.8), V.mad(p.location, f, 2.5)].map((x) => ground(p.dimension, x, 5, 2)).find((g) => g && free(p.dimension, g, 2));
  if (!at) { tell(p, "§7No room for a door there"); return false; }
  anim(p, "player.rap"); call(p, id, at, yaw(p)); tell(p, `${SPEC[id].name} §7answers`); return undefined;
};
export function cast(p, id) {
  if (!isWright(p)) { say(p, "§7The lock does not know you. Use the Latchkey first."); return; }
  if (filming(p)) return;
  const s = st(p), left = (s.ready[id] ?? 0) - now(); if (p.isSneaking && POWER[id].sneak) { try { if (act[POWER[id].sneak](p, s) !== false) tally(POWER[id].sneak); } catch (x) { report("cast " + id, x); } return; }
  if (left > 0) { tell(p, `§7${POWER[id].name}: ${(left / 20).toFixed(1)}s`); return; }
  try { if (act[id](p, s) !== false) { s.ready[id] = now() + POWER[id].cooldown; p.startItemCooldown("ajar_" + id, POWER[id].cooldown); tally(id); } else p.playSound("ajar.fx.deny", { volume: 0.5 }); } catch (x) { report("cast " + id, x); }
}
