// Copied from the Doomsday add-on by tools/gen/ajar.py and renamed. Edit it there.
import { COL, HUE } from "../config.js";
import { V, alive, chest, face, foes, ground, hurt, near, reach, segDist, steer } from "../core/util.js";
import { beam, burst, impact, prop, slam, sound, telegraph, anim } from "../core/fx.js";

// Building blocks for attacks: each one warns first, and each can be broken off at any step. Used by every fighter in both add-ons.
const D = (h) => h.e.dimension;
/** Ground strike with a mandatory warning. `column` also catches fliers above it. */
export function zone(h, k, at, r, start, windup, o) {
  h.step(k, start, () => {
    const c = typeof at === "function" ? at() : at;
    if (!c) return;
    const dim = D(h), g = ground(dim, c, 30, 2) ?? c;
    h.hold(telegraph(dim, g, r, windup + 1, o.hue ?? HUE.danger));
    h.step(k, windup, () => {
      o.fx?.(dim, g);
      for (const f of foes(dim, o.column ? V.up(g, 5) : g, o.column ? r + 9 : r + 2, h.side)) if (V.flat(f.location, g) <= r + 0.3 && f.location.y - g.y < (o.column ?? 2.6) && f.location.y - g.y > -4) { hurt(f, o.damage * h.might, h.e, { from: g, push: o.push ?? 0.8, lift: o.lift ?? 0.35, heavy: o.heavy ?? true, kind: o.kind }); o.hit?.(f); }
    });
  });
}
/** Melee string. Every blow steps in, checks reach again and can be broken between hits, so Halt always has something to answer. */
export function string(h, x, hits, o = {}) {
  const gap = o.gap ?? 13, k = h.begin(hits.length * gap + 12), dim = D(h);
  hits.forEach((s, i) => {
    h.step(k, 1 + i * gap, () => {
      anim(h.e, "hero." + s.anim); sound(dim, "ajar.fx.whoosh", h.e.location, 0.7, (o.pitch ?? 1) * (1 + i * 0.08));
      if (!alive(x)) return;
      face(h.e, x.location); if (V.flat(x.location, h.e.location) > 1.9 && h.e.isOnGround) { const d = V.dirFlat(h.e.location, x.location); steer(h.e, { x: d.x * 0.62, y: undefined, z: d.z * 0.62 }, 0.9); }
    });
    h.step(k, 12 + i * gap, () => {
      if (!alive(x) || V.dist(x.location, h.e.location) > (s.reach ?? o.reach ?? 3.5)) return;
      const last = i === hits.length - 1;
      if (hurt(x, s.damage * h.might, h.e, { push: s.push ?? (last ? 1.3 : 0.15), lift: s.lift ?? (last ? 0.35 : 0), heavy: s.heavy ?? last, kind: "melee" })) impact(dim, chest(x), o.color ?? COL.white, last ? 1 : 0.45, s.sound ?? o.sound ?? "ajar.fx.punch");
    });
  });
  return k;
}
/** Leap onto a marked spot. The mark is placed first and never moves, so it can always be dodged. */
export function leap(h, x, o) {
  const k = h.begin(o.total ?? 42), dim = D(h), from = { ...h.e.location };
  const to = ground(dim, V.add(x.location, V.mul(x.getVelocity(), 5)), 20, 2) ?? x.location, air = o.air ?? 14, wait = o.wait ?? 6;
  h.hold(telegraph(dim, to, o.r, wait + air + 1, o.hue ?? HUE.danger));
  h.step(k, wait, () => { anim(h.e, "hero." + o.anim); h.e.clearVelocity(); });
  for (let i = 0; i < air; i++) h.step(k, wait + i, () => {
    const t = (i + 1) / air, p = V.up(V.lerp(from, to, t), Math.sin(t * Math.PI) * (o.height ?? 4));
    steer(h.e, V.sub(p, h.e.location), 0.9);
  });
  h.step(k, wait + air, () => {
    h.e.clearVelocity(); slam(dim, to, o.color, o.r); o.fx?.(dim, to); sound(dim, o.sound ?? "ajar.fx.hammer", to, 1);
    for (const f of foes(dim, to, o.r + 0.4, h.side)) hurt(f, o.damage * h.might, h.e, { from: to, push: 1, lift: 0.5, heavy: true, kind: "leap" });
  });
}
/** Straight-line rush. Windup is a clear crouch plus a lane marker. */
export function rush(h, x, o) {
  const k = h.begin(o.windup + o.ticks + 12), dim = D(h), d = V.dirFlat(h.e.location, x.location), o0 = { ...h.e.location };
  anim(h.e, "hero.rush"); prop(h.e, "charged", true);
  for (let i = 1; i <= 3; i++) h.step(k, 1 + i, () => { const g = ground(dim, V.mad(o0, d, i * o.len / 3.2), 6, 3); if (g) h.hold(telegraph(dim, g, 1.5, o.windup + o.ticks * (i / 3), HUE.danger)); });
  const hitSet = new Set();
  h.step(k, o.windup, () => { prop(h.e, "charged", false); sound(dim, "ajar.fx.whoosh", h.e.location, 1.2, 0.8); });
  for (let i = 0; i < o.ticks; i++) h.step(k, o.windup + i, () => {
    steer(h.e, { x: d.x * o.speed, y: undefined, z: d.z * o.speed }, 0.8);
    if (i % 2 === 0) burst(dim, "dust", h.e.location, { count: 5, size: 1.6 });
    for (const f of foes(dim, h.e.location, o.r, h.side)) if (!hitSet.has(f.id)) { hitSet.add(f.id); if (hurt(f, o.damage * h.might, h.e, { push: 2.2, lift: 0.5, heavy: true, kind: "rush" })) impact(dim, chest(f), o.color, 1, o.sound); }
  });
}
/** A fan of straight lances from one point. Each path is drawn thin first and burns afterwards, so the gaps can be read and used. */
export function lances(h, k, x, o) {
  const dim = D(h), hues = o.hues ?? [4, 3, 2, 1, 0], set = [];
  h.step(k, o.start, () => {
    const a = o.from(), d = V.norm(V.sub(alive(x) ? chest(x) : V.mad(a, V.fromYaw(h.e.getRotation().y), 8), a)), s = V.right(V.norm({ x: d.x, y: 0, z: d.z })); h.locked = true;
    for (let i = 0; i < o.count; i++) { const v = V.norm(V.mad(d, s, (i - (o.count - 1) / 2) * o.spread)), b = V.mad(a, v, reach(dim, a, v, 32)), m = h.hold(beam(dim, HUE.danger, 0.06)); m.aim(a, b); set.push({ a, b, m, hue: hues[i % hues.length] }); }
    sound(dim, "ajar.fx.warn", a, 1.2, 1.3);
  });
  h.step(k, o.start + o.windup, () => {
    const hit = new Set(); sound(dim, o.sound ?? "ajar.fx.ice", o.from(), 1.2, 1.5);
    for (const l of set) {
      l.m.end(); const m = h.hold(beam(dim, l.hue, 0.34)); m.aim(l.a, l.b); h.step(k, o.start + o.windup + 6, () => m.end()); burst(dim, "spark", l.b, { color: COL.white, count: 8 });
      for (const f of near(dim, V.lerp(l.a, l.b, 0.5), V.dist(l.a, l.b) / 2 + 2, (y) => y.id !== h.e.id && h.isFoe(y))) if (!hit.has(f.id) && segDist(chest(f), l.a, l.b) < 1) { hit.add(f.id); hurt(f, o.damage * h.might, h.e, { push: 0.9, lift: 0.25, heavy: true, kind: "beam" }); }
    }
  });
  h.step(k, o.start + o.windup + 8, () => { h.locked = false; });
}
