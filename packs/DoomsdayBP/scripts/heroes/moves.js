import { COL, GOAL_TAG, HUE, KIND } from "../config.js";
import { V, alive, chest, every, face, foes, ground, heal, hp, hurt, near, now, push, rand, reach, segDist, sight, steer } from "../core/util.js";
import { anim, beam, bolt, burst, glow, impact, model, prop, ring, shake, slam, sound, telegraph } from "../core/fx.js";
import { fire } from "../core/projectiles.js";
import { rescueDoom } from "../units/haazareth.js";
import { note, st } from "../doom/state.js";
import { isDoom, masked, unmask } from "../doom/suit.js";
import { brain } from "../units/registry.js";

/**
 * A move is { range:[min,max], cd, heavy?, when?(h,x), go(h,x) }. `go` must call h.begin() and schedule through h.step()
 * so Halt, Emerald and Unmaking can break it cleanly at any point before impact.
 */
const isPlayer = (x) => x.typeId === "minecraft:player";
const D = (h) => h.e.dimension;
/** Ground strike with a mandatory warning. `column` also catches fliers above it. */
function zone(h, k, at, r, start, windup, o) {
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
/** An ally's call readies everyone's ordinary attacks. Never the caller's own, and never the long ones. */
function refresh(h, b) { if (b !== h) for (const n of b.cfg.moves) if (MOVES[n].cd < 200) delete b.cd[n]; }
/** The second half of a team attack drops what they are doing. */
function enlist(b, ticks) { if (b.busy) b.interrupt(0); return b.begin(ticks); }
/** Melee string. Every blow steps in, checks reach again and can be broken between hits, so Halt always has something to answer. */
function string(h, x, hits, o = {}) {
  const gap = o.gap ?? 13, k = h.begin(hits.length * gap + 12), dim = D(h);
  hits.forEach((s, i) => {
    h.step(k, 1 + i * gap, () => {
      anim(h.e, "hero." + s.anim); sound(dim, "doom.hero.whoosh", h.e.location, 0.7, (o.pitch ?? 1) * (1 + i * 0.08));
      if (!alive(x)) return;
      face(h.e, x.location); if (V.flat(x.location, h.e.location) > 1.9 && h.e.isOnGround) { const d = V.dirFlat(h.e.location, x.location); steer(h.e, { x: d.x * 0.62, y: undefined, z: d.z * 0.62 }, 0.9); }
    });
    h.step(k, 12 + i * gap, () => {
      if (!alive(x) || V.dist(x.location, h.e.location) > (s.reach ?? o.reach ?? 3.5)) return;
      const last = i === hits.length - 1;
      if (hurt(x, s.damage * h.might, h.e, { push: s.push ?? (last ? 1.3 : 0.15), lift: s.lift ?? (last ? 0.35 : 0), heavy: s.heavy ?? last, kind: "melee" })) impact(dim, chest(x), o.color ?? COL.white, last ? 1 : 0.45, s.sound ?? o.sound ?? "doom.hero.punch");
    });
  });
  return k;
}
/** Leap onto a marked spot. The mark is placed first and never moves, so it can always be dodged. */
function leap(h, x, o) {
  const k = h.begin(o.total ?? 42), dim = D(h), from = { ...h.e.location };
  const to = ground(dim, V.add(x.location, V.mul(x.getVelocity(), 5)), 20, 2) ?? x.location, air = o.air ?? 14, wait = o.wait ?? 6;
  h.hold(telegraph(dim, to, o.r, wait + air + 1, o.hue ?? HUE.danger));
  h.step(k, wait, () => { anim(h.e, "hero." + o.anim); h.e.clearVelocity(); });
  for (let i = 0; i < air; i++) h.step(k, wait + i, () => {
    const t = (i + 1) / air, p = V.up(V.lerp(from, to, t), Math.sin(t * Math.PI) * (o.height ?? 4));
    steer(h.e, V.sub(p, h.e.location), 0.9);
  });
  h.step(k, wait + air, () => {
    h.e.clearVelocity(); slam(dim, to, o.color, o.r); o.fx?.(dim, to); sound(dim, o.sound ?? "doom.hero.hammer", to, 1);
    for (const f of foes(dim, to, o.r + 0.4, h.side)) hurt(f, o.damage * h.might, h.e, { from: to, push: 1, lift: 0.5, heavy: true, kind: "leap" });
  });
}
/** Straight-line rush. Windup is a clear crouch plus a lane marker. */
function rush(h, x, o) {
  const k = h.begin(o.windup + o.ticks + 12), dim = D(h), d = V.dirFlat(h.e.location, x.location), o0 = { ...h.e.location };
  anim(h.e, "hero.rush"); prop(h.e, "charged", true);
  for (let i = 1; i <= 3; i++) h.step(k, 1 + i, () => { const g = ground(dim, V.mad(o0, d, i * o.len / 3.2), 6, 3); if (g) h.hold(telegraph(dim, g, 1.5, o.windup + o.ticks * (i / 3), HUE.danger)); });
  const hitSet = new Set();
  h.step(k, o.windup, () => { prop(h.e, "charged", false); sound(dim, "doom.hero.whoosh", h.e.location, 1.2, 0.8); });
  for (let i = 0; i < o.ticks; i++) h.step(k, o.windup + i, () => {
    steer(h.e, { x: d.x * o.speed, y: undefined, z: d.z * o.speed }, 0.8);
    if (i % 2 === 0) burst(dim, "dust", h.e.location, { count: 5, size: 1.6 });
    for (const f of foes(dim, h.e.location, o.r, h.side)) if (!hitSet.has(f.id)) { hitSet.add(f.id); if (hurt(f, o.damage * h.might, h.e, { push: 2.2, lift: 0.5, heavy: true, kind: "rush" })) impact(dim, chest(f), o.color, 1, o.sound); }
  });
}
/** A fan of straight lances from one point. Each path is drawn thin first and burns afterwards, so the gaps can be read and used. */
function lances(h, k, x, o) {
  const dim = D(h), hues = [HUE.force, HUE.danger, HUE.heliodor, HUE.amethyst, HUE.doom], set = [];
  h.step(k, o.start, () => {
    const a = o.from(), d = V.norm(V.sub(alive(x) ? chest(x) : V.mad(a, V.fromYaw(h.e.getRotation().y), 8), a)), s = V.right(V.norm({ x: d.x, y: 0, z: d.z })); h.locked = true;
    for (let i = 0; i < o.count; i++) { const v = V.norm(V.mad(d, s, (i - (o.count - 1) / 2) * o.spread)), b = V.mad(a, v, reach(dim, a, v, 32)), m = h.hold(beam(dim, HUE.danger, 0.06)); m.aim(a, b); set.push({ a, b, m, hue: hues[i % hues.length] }); }
    sound(dim, "doom.ui.warn", a, 1.2, 1.3);
  });
  h.step(k, o.start + o.windup, () => {
    const hit = new Set(); sound(dim, "doom.hero.optic", o.from(), 1.2, 1.5);
    for (const l of set) {
      l.m.end(); const m = h.hold(beam(dim, l.hue, 0.34)); m.aim(l.a, l.b); h.step(k, o.start + o.windup + 6, () => m.end()); burst(dim, "spark", l.b, { color: COL.white, count: 8 });
      for (const f of near(dim, V.lerp(l.a, l.b, 0.5), V.dist(l.a, l.b) / 2 + 2, (y) => y.id !== h.e.id && h.isFoe(y))) if (!hit.has(f.id) && segDist(chest(f), l.a, l.b) < 1) { hit.add(f.id); hurt(f, o.damage * h.might, h.e, { push: 0.9, lift: 0.25, heavy: true, kind: "beam" }); }
    }
  });
  h.step(k, o.start + o.windup + 8, () => { h.locked = false; });
}
function lockBeam(h, x, o) {
  const dim = D(h), k = h.begin(o.windup + o.ticks + 8), warn = h.hold(beam(dim, HUE.danger, 0.06));
  anim(h.e, "hero.beam"); let q = chest(x);
  const eye = () => V.mad(V.up(h.e.location, 1.68), V.dirFlat(h.e.location, q), 0.3);
  const trace = (to) => { const a = eye(), d = V.norm(V.sub(to, a)); return { a, b: V.mad(a, d, reach(dim, a, d, 38)) }; };
  for (let i = 1; i < o.windup; i++) h.step(k, i, () => { if (alive(x) && i < o.windup - 5) q = chest(x); const r = trace(q); warn.aim(r.a, r.b); });
  let hot, side;
  h.step(k, o.windup, () => { warn.end(); hot = h.hold(beam(dim, o.hue ?? HUE.danger, o.width)); sound(dim, o.sound ?? "doom.hero.optic", h.e.location, 1); side = V.right(V.dirFlat(h.e.location, q)); });
  const hits = new Map();
  for (let i = 0; i < o.ticks; i++) h.step(k, o.windup + i, () => {
    const p = o.sweep ? V.mad(q, side, -o.sweep + (2 * o.sweep * i) / o.ticks) : q, r = trace(p);
    hot?.aim(r.a, r.b);
    if (i % 2 === 0) burst(dim, "spark", r.b, { color: o.color ?? COL.optic, count: 6 });
    for (const f of near(dim, V.lerp(r.a, r.b, 0.5), V.dist(r.a, r.b) / 2 + 2, (y) => y.id !== h.e.id && h.isFoe(y))) if (segDist(chest(f), r.a, r.b) < o.width + 0.75 && now() - (hits.get(f.id) ?? -99) > 11) { hits.set(f.id, now()); if (hurt(f, o.damage * h.might, h.e, { push: o.push ?? 0.9, lift: 0.2, heavy: true, kind: "beam" })) o.hit?.(f); }
  });
  h.step(k, o.windup + o.ticks, () => hot?.end());
}
const sky = (dim, g, color = COL.storm, size = 0.42) => { bolt(dim, V.up(g, 16), g, color, size, 5, true); impact(dim, V.up(g, 0.3), color, 1.1, "doom.hero.thunder"); burst(dim, "crackle", V.up(g, 0.5), { color, count: 8, size: 1.5 }); };
const ally = (h, r, test) => h.team().filter((b) => b !== h && V.dist(b.e.location, h.e.location) < r && test(b)).sort((a, b) => hp(a.e).f - hp(b.e).f)[0];

export const MOVES = {
  // ------------------------------------------------------------ Steve Rogers (worthy: Mjolnir is his film weapon)
  steve_combo: { range: [0, 3.2], cd: 44, go: (h, x) => string(h, x, h.phase > 1 ? [{ anim: "punch", damage: 6 }, { anim: "hook", damage: 6 }, { anim: "kick", damage: 7 }, { anim: "uppercut", damage: 11, sound: "doom.hero.hammer" }] : [{ anim: "punch", damage: 6 }, { anim: "hook", damage: 7 }, { anim: "kick", damage: 10, sound: "doom.hero.hammer" }], { color: COL.storm }) },
  // The whole team strikes one mark in turn. Each blow has its own warning, so it can be walked out of.
  together: { range: [0, 30], cd: 700, heavy: true, combo: "Stand Together", when: (h) => h.phase > 1 && h.team().length > 2, go: (h, x) => {
    const k = h.begin(78), dim = D(h), t = h.team().filter((b) => b !== h && !b.busy && !b.stunned).slice(0, 3), TINT = { cyclops: COL.optic, johnny_storm: COL.ember, ben_grimm: COL.ember, thor: COL.storm, sue_storm: COL.force, reed_richards: COL.force, gambit: COL.card, shuri: COL.panther, magneto: COL.magnet };
    anim(h.e, "hero.rally"); sound(dim, "doom.hero.arrive", h.e.location, 1.2); ring(dim, V.up(h.e.location, 0.2), COL.gold, 12, 14, true);
    t.forEach((b, i) => { const kb = b.begin(44 + i * 12); b.step(kb, 4 + i * 12, () => { if (alive(x)) face(b.e, x.location); anim(b.e, "hero." + (b.airborne ? "volley" : "cast")); }); });
    t.forEach((b, i) => zone(h, k, () => (alive(x) ? V.add(x.location, V.mul(x.getVelocity(), 4)) : undefined), 3.2, 10 + i * 12, 16, { damage: 12, hue: HUE.danger, column: 8, fx: (d, g) => { if (b.e.isValid) bolt(d, chest(b.e), V.up(g, 0.6), TINT[b.id] ?? COL.white, 0.4, 4, true); impact(d, V.up(g, 0.5), TINT[b.id] ?? COL.white, 1.5); } }));
    h.step(k, 48, () => anim(h.e, "hero.slam"));
    zone(h, k, () => (alive(x) ? x.location : undefined), 5, 46, 18, { damage: 20, hue: HUE.force, push: 1.8, lift: 0.6, column: 10, fx: (d, g) => { sky(d, g, COL.white, 0.6); slam(d, g, COL.storm, 5); } });
  } },
  shield_rush: { range: [4, 13], cd: 130, heavy: true, go: (h, x) => rush(h, x, { windup: 13, ticks: 10, speed: 0.95, len: 10, r: 1.9, damage: 12, color: COL.white, sound: "doom.hero.shield" }) },
  mjolnir_throw: { range: [7, 28], cd: 120, heavy: true, when: (h) => h.armed, go: (h, x) => {
    const k = h.begin(28), dim = D(h); anim(h.e, "hero.throw"); prop(h.e, "charged", true);
    h.step(k, 13, () => {
      prop(h.e, "charged", false); h.arm(false);
      const a = V.up(h.e.location, 1.6), to = alive(x) ? V.add(chest(x), V.mul(x.getVelocity(), 4)) : V.mad(a, V.fromYaw(h.e.getRotation().y), 12);
      sound(dim, "doom.hero.whoosh", a, 1, 0.7);
      const back = (loc) => { if (h.back) return; h.back = true; let p = loc ?? to, n = 0; every(1, () => { if (!h.e.isValid) return false; p = V.lerp(p, chest(h.e), 0.22); burst(dim, "trail", p, { color: COL.storm, count: 3, size: 1.6 }); if (V.dist(p, chest(h.e)) < 1.3 || n++ > 40) { h.arm(true); h.back = false; if (!h.busy && !h.falling) anim(h.e, "hero.catch"); sound(dim, "doom.hero.hammer", h.e.location, 0.5, 1.3); return false; } return true; }); };
      fire(h.e, "mjolnir", a, V.mul(V.norm(V.sub(to, a)), 1.45), { side: h.side, damage: 14 * h.might, splash: 2, heavy: true, color: COL.storm, life: 40, trail: 1.8, push: 1.4, lift: 0.4, sound: "doom.hero.hammer", done: back });
    });
  } },
  hammerfall: { range: [0, 5.5], cd: 115, heavy: true, when: (h) => h.armed, go: (h) => { const k = h.begin(34); anim(h.e, "hero.slam"); prop(h.e, "charged", true); zone(h, k, () => V.mad(h.e.location, V.fromYaw(h.e.getRotation().y), 2), 4.6, 1, 16, { damage: 16, hue: HUE.force, push: 1.4, lift: 0.5, column: 5, fx: (dim, g) => { prop(h.e, "charged", false); sky(dim, g); slam(dim, g, COL.storm, 4.6); } }); } },
  rally: { range: [0, 40], cd: 460, when: (h) => h.team().some((b) => hp(b.e).f < 0.6), go: (h) => { const k = h.begin(30); anim(h.e, "hero.rally"); h.step(k, 12, () => { ring(D(h), V.up(h.e.location, 0.2), COL.gold, 14, 14); sound(D(h), "doom.hero.shield", h.e.location, 1, 0.8); for (const b of h.team()) if (V.dist(b.e.location, h.e.location) < 16) { heal(b.e, hp(b.e).max * 0.07); refresh(h, b); glow(D(h), chest(b.e), COL.gold, 1.4, 10); } }); } },
  worthy_storm: { range: [0, 24], cd: 620, heavy: true, combo: "Worthy Storm", when: (h) => h.armed && !!h.friend("thor", 22), go: (h, x) => {
    const t = h.friend("thor", 22), k = h.begin(60), dim = D(h); anim(h.e, "hero.slam"); prop(h.e, "charged", true);
    enlist(t, 40); anim(t.e, "hero.cast");
    for (let i = 4; i < 30; i += 5) h.step(k, i, () => t.e.isValid && bolt(dim, chest(t.e), V.up(h.e.location, 2.6), COL.storm, 0.22, 4, true));
    zone(h, k, () => (alive(x) ? x.location : h.e.location), 7.5, 4, 30, { damage: 24, hue: HUE.force, push: 2, lift: 0.7, column: 14, fx: (d, g) => { prop(h.e, "charged", false); for (let i = 0; i < 6; i++) sky(d, V.add(g, { x: Math.sin(i * 1.05) * 5, y: 0, z: Math.cos(i * 1.05) * 5 }), COL.storm, 0.3); sky(d, g, COL.white, 0.7); shake(d, g, 1, 40, 0.5); } });
  } },
  // ------------------------------------------------------------ Thor: axe, then bare hands, then the Odin-Force
  cleave: { range: [0, 4.6], cd: 60, heavy: true, when: (h) => h.armed, go: (h) => { const k = h.begin(30); anim(h.e, "hero.spin"); zone(h, k, () => h.e.location, 4.2, 1, 11, { damage: 15, push: 1.5, lift: 0.3, fx: (d, g) => { sound(d, "doom.hero.hammer", g, 0.9, 0.8); ring(d, V.up(g, 1), COL.storm, 4.2, 7, true); } }); } },
  skyfall: { range: [6, 24], cd: 140, heavy: true, when: (h) => !h.airborne, go: (h, x) => leap(h, x, { anim: "pounce", r: 4, damage: 17, height: 6, air: 16, wait: 7, color: COL.storm, fx: (d, g) => sky(d, g) }) },
  thor_combo: { range: [0, 3.6], cd: 40, when: (h) => !h.armed, go: (h, x) => string(h, x, h.phase > 2 ? [{ anim: "punch", damage: 8 }, { anim: "hook", damage: 8 }, { anim: "uppercut", damage: 9, lift: 0.5 }, { anim: "slam", damage: 14 }] : [{ anim: "punch", damage: 8 }, { anim: "hook", damage: 9 }, { anim: "uppercut", damage: 13 }], { color: COL.storm, reach: 4 }) },
  stormcall: { range: [0, 34], cd: 150, go: (h, x) => { const k = h.begin(44); anim(h.e, "hero.cast"); for (let i = 0; i < 3 + (h.phase > 2 ? 2 : 0); i++) zone(h, k, () => (alive(x) ? V.add(x.location, V.mul(x.getVelocity(), i * 4)) : undefined), 2.4, 5 + i * 8, 15, { damage: 12, hue: HUE.force, column: 16, push: 0.6, fx: (d, g) => sky(d, g) }); } },
  chain_lightning: { range: [4, 30], cd: 70, when: (h) => !h.armed, go: (h, x) => {
    const k = h.begin(30), dim = D(h); anim(h.e, "hero.beam"); prop(h.e, "charged", h.phase > 2);
    for (let i = 2; i < 14; i += 3) h.step(k, i, () => burst(dim, "crackle", chest(h.e), { color: COL.storm, count: 6, size: 1.2, critical: true }));
    h.step(k, 2, () => alive(x) && ring(dim, V.up(x.location, 0.1), COL.storm, 1.6, 14, true));
    h.step(k, 15, () => { let a = chest(h.e), hit = new Set(), t = x; for (let i = 0; i < 3 && alive(t); i++) { if (!sight(dim, a, chest(t))) break; bolt(dim, a, chest(t), COL.storm, 0.3, 5, true); hurt(t, (13 - i * 3) * h.might, h.e, { push: 0.7, lift: 0.2, heavy: true, kind: "lightning" }); hit.add(t.id); a = chest(t); t = foes(dim, a, 9, h.side).find((f) => !hit.has(f.id)); } sound(dim, "doom.hero.thunder", h.e.location, 1, 1.15); });
  } },
  godstorm: { range: [0, 40], cd: 230, heavy: true, when: (h) => h.phase > 2, go: (h, x) => { const k = h.begin(70), c = { ...x.location }; anim(h.e, "hero.ascend"); for (let w = 0; w < 2; w++) for (let i = 0; i < 8; i++) zone(h, k, { x: c.x + Math.sin(i * 0.785 + w * 0.39) * (w ? 4 : 8.5), y: c.y, z: c.z + Math.cos(i * 0.785 + w * 0.39) * (w ? 4 : 8.5) }, 2.2, 3 + w * 20 + (i % 2) * 4, 18, { damage: 13, hue: HUE.force, column: 16, fx: (d, g) => (i % 2 ? sky(d, g) : bolt(d, V.up(g, 16), g, COL.gold, 0.35, 4, true)) }); } },
  odin_nova: { range: [0, 22], cd: 360, heavy: true, when: (h) => h.phase > 2, go: (h) => {
    const k = h.begin(72), dim = D(h); anim(h.e, "hero.ascend"); prop(h.e, "charged", true); sound(dim, "doom.hero.arrive", h.e.location, 1.4, 1.2);
    for (let i = 4; i < 38; i += 5) h.step(k, i, () => { burst(dim, "implode", chest(h.e), { color: COL.gold, count: 12, size: 5, critical: true }); bolt(dim, V.up(h.e.location, 14), V.up(h.e.location, 2), COL.gold, 0.3, 4); });
    zone(h, k, () => h.e.location, 12, 2, 42, { damage: 27, hue: HUE.heliodor, push: 2.6, lift: 0.8, column: 14, fx: (d, g) => { prop(h.e, "charged", false); ring(d, V.up(g, 0.5), COL.gold, 12, 12, true); for (let i = 0; i < 8; i++) sky(d, V.add(g, { x: Math.sin(i * 0.785) * 9, y: 0, z: Math.cos(i * 0.785) * 9 }), COL.gold, 0.35); shake(d, g, 1.1, 46, 0.7); } });
  } },
  // ------------------------------------------------------------ Cyclops
  optic_shot: { range: [4, 36], cd: 64, sight: true, go: (h, x) => lockBeam(h, x, { windup: 15, ticks: 7, width: 0.3, damage: 13 }) },
  optic_sweep: { range: [5, 26], cd: 190, heavy: true, sight: true, go: (h, x) => lockBeam(h, x, { windup: 20, ticks: 22, width: 0.36, damage: 11, sweep: 6 }) },
  optic_barrage: { range: [5, 32], cd: 170, sight: true, go: (h, x) => {
    const k = h.begin(44), dim = D(h); anim(h.e, "hero.beam");
    for (let i = 0; i < 4; i++) { let q; const s = 6 + i * 8; h.step(k, s, () => { if (alive(x)) { q = V.add(chest(x), V.mul(x.getVelocity(), 5)); ring(dim, V.up(ground(dim, q, 8, 1) ?? q, 0.1), COL.optic, 1.4, 9, true); } }); h.step(k, s + 9, () => { if (!q) return; const a = V.up(h.e.location, 1.68), d = V.norm(V.sub(q, a)), b = V.mad(a, d, reach(dim, a, d, 34)), m = beam(dim, HUE.danger, 0.22); m.aim(a, b); h.hold(m); h.step(k, s + 12, () => m.end()); sound(dim, "doom.hero.optic", a, 0.8, 1.4); impact(dim, b, COL.optic, 0.6, null); for (const f of near(dim, V.lerp(a, b, 0.5), V.dist(a, b) / 2 + 2, (y) => y.id !== h.e.id && h.isFoe(y))) if (segDist(chest(f), a, b) < 0.95) hurt(f, 7 * h.might, h.e, { push: 0.4, lift: 0.1, kind: "beam" }); }); }
  } },
  // Steve raises his shield into the beam and splits it across everyone in front of him.
  ricochet: { range: [4, 26], cd: 420, heavy: true, sight: true, combo: "Ricochet", when: (h) => !!h.friend("steve_rogers", 18), go: (h, x) => {
    const s = h.friend("steve_rogers", 18), k = h.begin(50), dim = D(h); enlist(s, 46); s.block = now() + 46; anim(s.e, "hero.guard"); anim(h.e, "hero.beam"); face(h.e, s.e.location);
    const l = [x, ...foes(dim, s.e.location, 20, h.side).filter((f) => f.id !== x.id)].slice(0, 3), spots = l.map((f) => ({ ...f.location }));
    for (const p of spots) h.step(k, 2, () => h.hold(telegraph(dim, ground(dim, p, 8, 2) ?? p, 2.4, 24, HUE.danger)));
    const a = h.hold(beam(dim, HUE.danger, 0.3)), out = l.map(() => h.hold(beam(dim, HUE.danger, 0.3)));
    for (let i = 24; i < 38; i++) h.step(k, i, () => { if (!s.e.isValid) return; const m = V.mad(chest(s.e), V.dirFlat(s.e.location, spots[0]), 0.7); a.aim(V.up(h.e.location, 1.68), m); out.forEach((b, j) => b.aim(m, V.up(spots[j], 0.7))); if (i === 24) { sound(dim, "doom.hero.optic", h.e.location, 1.2); sound(dim, "doom.hero.shield", m, 1.2, 1.2); spots.forEach((p) => { impact(dim, V.up(p, 0.6), COL.optic, 1.3); for (const f of foes(dim, p, 2.7, h.side)) hurt(f, 17 * h.might, h.e, { from: m, push: 1.4, lift: 0.4, heavy: true, kind: "beam" }); }); } });
    h.step(k, 39, () => h.letGo());
  } },
  visor_burst: { range: [0, 5], cd: 130, heavy: true, go: (h) => { const k = h.begin(30); anim(h.e, "hero.burst"); prop(h.e, "charged", true); zone(h, k, () => V.mad(h.e.location, V.fromYaw(h.e.getRotation().y), 2.4), 3.8, 1, 12, { damage: 9, push: 3.2, lift: 0.6, fx: (d, g) => { prop(h.e, "charged", false); sound(d, "doom.hero.optic", g, 1, 1.3); impact(d, V.up(g, 1), COL.optic, 1.4, null); } }); } },
  tactics: { range: [0, 40], cd: 420, when: (h) => h.team().length > 1, go: (h, x) => { const k = h.begin(30); anim(h.e, "hero.point"); h.step(k, 8, () => { h.squad.focus = x.id; h.squad.focusUntil = now() + 200; ring(D(h), V.up(x.location, 0.1), COL.optic, 1.8, 24, true); for (const b of h.team()) refresh(h, b); if (isPlayer(x)) note(x, "§cCyclops calls you out — they converge", 50); }); } },
  // ------------------------------------------------------------ Magneto
  scrap_volley: { range: [5, 36], cd: 90, sight: true, go: (h, x) => {
    const k = h.begin(44), dim = D(h), hot = !!h.friend("johnny_storm", 26); anim(h.e, "hero.volley"); prop(h.e, "charged", true); sound(dim, "doom.hero.magnet", h.e.location, 1.1);
    for (let i = 0; i < 5; i++) h.step(k, 14 + i * 4, () => { if (!alive(x)) return; const s = V.right(V.dirFlat(h.e.location, x.location)), a = V.add(V.mad(V.up(h.e.location, 2 + (i % 3) * 0.7), s, (i - 2) * 1.2), { x: 0, y: 0, z: 0 }), to = V.add(chest(x), V.mul(x.getVelocity(), 5)); fire(h.e, "debris", a, V.mul(V.norm(V.sub(to, a)), 1.35), { side: h.side, damage: (hot ? 9 : 7) * h.might, splash: hot ? 1.8 : 0, color: hot ? COL.ember : COL.magnet, life: 45, push: 0.8, onHit: hot ? (f) => f.setOnFire(2, true) : undefined }); });
    h.step(k, 36, () => prop(h.e, "charged", false));
  } },
  iron_grip: { range: [3, 24], cd: 280, heavy: true, sight: true, when: (_h, x) => isPlayer(x), go: (h, x) => {
    const k = h.begin(70), dim = D(h); anim(h.e, "hero.grip"); prop(h.e, "charged", true); sound(dim, "doom.hero.magnet", h.e.location, 1.3, 0.8);
    const at = { ...x.location }, r = 2.6; h.hold(telegraph(dim, ground(dim, at, 20, 2) ?? at, r, 24, HUE.amethyst));
    for (let i = 3; i < 22; i += 4) h.step(k, i, () => bolt(dim, chest(h.e), V.up(at, 1), COL.magnet, 0.14, 3, true));
    h.step(k, 23, () => {
      prop(h.e, "charged", false);
      if (!alive(x) || V.flat(x.location, at) > r + 0.4) return;
      if (!hurt(x, 5 * h.might, h.e, { heavy: true, kind: "grip" })) return; // Halt or a ward breaks the hold
      if (isDoom(x) && (h.boss || h.phase > 1) && masked(x)) unmask(x, 170);
      for (let i = 0; i < 26; i++) h.step(k, 24 + i, () => { if (!alive(x)) return; steer(x, { x: 0, y: i < 14 ? 0.16 : 0, z: 0 }, 0.7); if (i % 4 === 0) bolt(dim, chest(h.e), chest(x), COL.magnet, 0.16, 3, true); });
      h.step(k, 51, () => { if (alive(x)) { push(x, h.e.location, 2.2, -0.2); hurt(x, 7 * h.might, h.e, { heavy: true, kind: "grip" }); } });
    });
  } },
  crush_machine: { range: [0, 60], cd: 330, when: (h) => !!h.machine(28), go: (h) => {
    const s = h.machine(28), k = h.begin(56), dim = D(h); anim(h.e, "hero.crush"); prop(h.e, "charged", true); sound(dim, "doom.hero.magnet", h.e.location, 1.4, 0.65);
    for (let i = 4; i < 34; i += 4) h.step(k, i, () => s.isValid && bolt(dim, chest(h.e), V.up(s.location, 6), COL.magnet, 0.26, 4, true));
    h.step(k, 36, () => { prop(h.e, "charged", false); if (!alive(s)) return; hurt(s, 60 * h.might, h.e, { pierce: true, kind: "crush" }); brain(s)?.interrupt?.(90, true); impact(dim, V.up(s.location, 6), COL.magnet, 2, "doom.sentinel.hurt"); });
  } },
  // Torn plates close in from both sides: step forward or back, never sideways.
  iron_wall: { range: [4, 24], cd: 220, heavy: true, go: (h, x) => {
    const k = h.begin(44), dim = D(h), c = { ...x.location }, d = V.dirFlat(h.e.location, c), s = V.right(d); anim(h.e, "hero.summon"); sound(dim, "doom.hero.magnet", h.e.location, 1.3, 0.8);
    for (let i = -2; i <= 2; i++) zone(h, k, V.mad(c, s, i * 2.8), 1.7, 2 + Math.abs(2 - Math.abs(i)) * 3, 20, { damage: 13, hue: HUE.amethyst, push: 0.3, lift: 0.9, fx: (dm, g) => { for (let j = 0; j < 4; j++) burst(dm, "shard", V.up(g, 0.5 + j * 0.8), { color: COL.steel, count: 6, size: 1.2 }); slam(dm, g, COL.magnet, 1.8); sound(dm, "doom.sentinel.hurt", g, 0.7, 0.8); } });
  } },
  iron_rain: { range: [0, 40], cd: 240, heavy: true, when: (h) => h.phase > 1, go: (h, x) => { const k = h.begin(56), c = { ...x.location }; anim(h.e, "hero.ascend"); sound(D(h), "doom.hero.magnet", h.e.location, 1.4, 0.7); for (let i = 0; i < 7; i++) zone(h, k, i ? { x: c.x + rand(-8, 8), y: c.y, z: c.z + rand(-8, 8) } : () => (alive(x) ? x.location : c), 2.6, 3 + i * 4, 20, { damage: 13, hue: HUE.amethyst, column: 7, fx: (d, g) => { slam(d, g, COL.magnet, 2.6); sound(d, "doom.sentinel.hurt", g, 0.8, 0.7); } }); } },
  // ------------------------------------------------------------ Reed Richards
  stretch_punch: { range: [2, 14], cd: 52, sight: true, go: (h, x) => {
    const k = h.begin(30), dim = D(h); anim(h.e, "hero.stretch"); ring(dim, V.up(x.location, 0.1), COL.force, 1.3, 12, true);
    const spot = { ...x.location };
    h.step(k, 13, () => { sound(dim, "doom.hero.whoosh", h.e.location, 1, 0.7); for (const f of foes(dim, V.up(spot, 0.8), 1.9, h.side)) if (hurt(f, 11 * h.might, h.e, { push: 1.8, lift: 0.3, heavy: true, kind: "stretch" })) impact(dim, chest(f), COL.force, 0.8, "doom.hero.punch"); });
  } },
  elastic_snare: { range: [6, 20], cd: 200, go: (h, x) => { const k = h.begin(36); anim(h.e, "hero.stretch"); zone(h, k, () => x.location, 2.3, 1, 17, { damage: 5, hue: HUE.force, push: 0, lift: 0, hit: (f) => { const d = V.dirFlat(f.location, h.e.location), l = V.dist(f.location, h.e.location); try { f.applyKnockback({ x: d.x * Math.min(3.2, l * 0.3), z: d.z * Math.min(3.2, l * 0.3) }, 0.4); f.addEffect("slowness", 40, { amplifier: 2, showParticles: false }); } catch { /* gone */ } h.squad.focus = f.id; h.squad.focusUntil = now() + 80; } }); } },
  whip_sweep: { range: [0, 6], cd: 130, heavy: true, go: (h) => { const k = h.begin(32); anim(h.e, "hero.whip"); zone(h, k, () => h.e.location, 6, 1, 12, { damage: 12, hue: HUE.force, push: 1.8, lift: 0.4, fx: (d, g) => { ring(d, V.up(g, 1), COL.force, 6, 8, true); sound(d, "doom.hero.whoosh", g, 1.2, 0.6); } }); } },
  analyse: { range: [0, 30], cd: 360, sight: true, when: (_h, x) => isPlayer(x) && !!st(x).ward, go: (h, x) => { const k = h.begin(40), dim = D(h); anim(h.e, "hero.channel"); for (let i = 4; i < 26; i += 5) h.step(k, i, () => alive(x) && bolt(dim, chest(h.e), chest(x), COL.force, 0.12, 2, true)); h.step(k, 28, () => { if (alive(x) && st(x).ward) { st(x).ward.end(true); note(x, "§bReed has solved your ward", 50); } }); } },
  // ------------------------------------------------------------ Sue Storm
  force_spikes: { range: [3, 24], cd: 86, go: (h, x) => { const k = h.begin(44), a = { ...h.e.location }, d = V.dirFlat(a, x.location), l = V.flat(a, x.location); anim(h.e, "hero.cast"); for (let i = 0; i < 4; i++) zone(h, k, V.mad({ ...a, y: x.location.y }, d, l * (0.45 + i * 0.22)), 1.9, 2 + i * 4, 14, { damage: 10, hue: HUE.force, push: 0.4, lift: 0.7, fx: (dm, g) => { burst(dm, "shard", V.up(g, 0.5), { color: COL.force, count: 12, size: 1.6 }); glow(dm, V.up(g, 1), COL.force, 2, 7); sound(dm, "doom.hero.force", g, 0.7, 1.3); } }); } },
  suffocate: { range: [3, 20], cd: 460, heavy: true, sight: true, when: (_h, x) => isPlayer(x) && isDoom(x) && !st(x).bubble, go: (h, x) => {
    const k = h.begin(40), dim = D(h), at = { ...x.location }, r = 2.8; anim(h.e, "hero.grip"); sound(dim, "doom.hero.force", h.e.location, 1.2, 0.7);
    h.hold(telegraph(dim, ground(dim, at, 20, 2) ?? at, r, 25, HUE.force));
    h.step(k, 25, () => { if (alive(x) && V.dist(x.location, at) < r + 1.5 && hurt(x, 3, h.e, { heavy: true, kind: "bubble" })) bubble(h, x); });
  } },
  shield_ally: { range: [0, 60], cd: 280, when: (h) => !!ally(h, 24, (b) => hp(b.e).f < 0.65 && !b.shielded), go: (h) => { const b = ally(h, 24, (q) => hp(q.e).f < 0.65 && !q.shielded), k = h.begin(22), dim = D(h); anim(h.e, "hero.cast"); h.step(k, 10, () => { if (!alive(b.e)) return; const m = model(dim, b.e.location, KIND.dome, { hue: HUE.force, radius: 1.7, critical: true }); b.shielded = true; b.armor *= 0.35; sound(dim, "doom.hero.force", b.e.location, 1); let n = 0; every(1, () => { if (!b.e.isValid || b.falling || n++ > 90) { m?.end(); b.shielded = false; b.armor /= 0.35; return false; } m?.move(b.e.location); return true; }); }); } },
  vanish: { range: [0, 40], cd: 420, when: (h) => hp(h.e).f < 0.55, go: (h) => { const k = h.begin(14); anim(h.e, "hero.guard"); h.step(k, 6, () => { burst(D(h), "spark", chest(h.e), { color: COL.force, count: 14 }); h.e.addEffect("invisibility", 70, { showParticles: false }); h.e.addEffect("speed", 70, { amplifier: 1, showParticles: false }); h.away = now() + 70; }); } },
  // ------------------------------------------------------------ Johnny Storm
  // Sue walls the target in, Johnny fills the box. The dome is the warning.
  pressure_cooker: { range: [5, 26], cd: 480, heavy: true, combo: "Pressure Cooker", when: (h) => !!h.friend("sue_storm", 24), go: (h, x) => {
    const s = h.friend("sue_storm", 24), k = h.begin(62), dim = D(h), g = ground(dim, x.location, 16, 2) ?? x.location; enlist(s, 50); anim(s.e, "hero.channel"); anim(h.e, "hero.beam");
    const m = h.hold(model(dim, g, KIND.dome, { hue: HUE.force, radius: 4.4, critical: true })); sound(dim, "doom.hero.force", g, 1.3, 0.7);
    for (let i = 6; i < 34; i += 3) h.step(k, i, () => { const a = i * 0.7; burst(dim, "ember", V.add(g, { x: Math.sin(a) * 3.4, y: 0.6 + i * 0.05, z: Math.cos(a) * 3.4 }), { color: COL.ember, count: 7, size: 1.2, critical: true }); if (s.e.isValid) bolt(dim, chest(s.e), V.up(g, 4), COL.force, 0.12, 2); });
    zone(h, k, g, 4.4, 2, 34, { damage: 24, push: 1.4, lift: 0.8, column: 6, hit: (f) => f.setOnFire(4, true), fx: (dm, p) => { m?.end(); impact(dm, V.up(p, 1.6), COL.ember, 2.6, "doom.hero.fire"); ring(dm, V.up(p, 0.3), COL.ember, 5, 10, true); } });
  } },
  fire_dive: { range: [6, 24], cd: 200, heavy: true, go: (h, x) => {
    const k = h.begin(50), dim = D(h), g = ground(dim, V.add(x.location, V.mul(x.getVelocity(), 6)), 20, 2) ?? x.location, a = { ...h.e.location }, top = V.up(g, 11); h.hold(telegraph(dim, g, 4, 29)); anim(h.e, "hero.pounce");
    for (let i = 0; i < 29; i++) h.step(k, 1 + i, () => { const p = i < 14 ? V.lerp(a, top, (i + 1) / 14) : V.lerp(top, V.up(g, 0.6), (i - 13) / 15); steer(h.e, V.sub(p, h.e.location), 0.95); burst(dim, "trail", h.e.location, { color: COL.ember, count: 4, size: 2.4 }); });
    h.step(k, 30, () => { h.e.clearVelocity(); impact(dim, V.up(g, 0.5), COL.ember, 2.2, "doom.hero.fire"); ring(dim, V.up(g, 0.2), COL.ember, 4, 9, true); for (const f of foes(dim, g, 4.4, h.side)) { hurt(f, 16 * h.might, h.e, { from: g, push: 1.4, lift: 0.5, heavy: true, kind: "leap" }); f.setOnFire(3, true); } });
  } },
  fireballs: { range: [4, 36], cd: 74, sight: true, go: (h, x) => { const k = h.begin(34), dim = D(h); anim(h.e, "hero.volley"); for (let i = 0; i < 3; i++) h.step(k, 12 + i * 5, () => { if (!alive(x)) return; const a = V.up(h.e.location, 1.5); sound(dim, "doom.hero.fire", a, 0.7, 1.2); fire(h.e, "fireball", a, V.mul(V.norm(V.sub(V.add(chest(x), V.mul(x.getVelocity(), 5)), a)), 1.05), { side: h.side, target: x, turn: 0.035, damage: 8 * h.might, splash: 2, color: COL.ember, life: 55, trail: 1.8, sound: "doom.hero.fire", onHit: (f) => f.setOnFire(3, true) }); }); } },
  fire_lane: { range: [6, 30], cd: 190, heavy: true, go: (h, x) => {
    const k = h.begin(48), a = { ...h.e.location }, c = { ...x.location }, d = V.dirFlat(a, c), start = V.mad(c, d, -9);
    for (let i = 0; i < 6; i++) zone(h, k, V.mad(start, d, i * 3.4), 2.2, 2 + i * 2, 18 + i, { damage: 10, push: 0.3, lift: 0.5, column: 4, hit: (f) => f.setOnFire(3, true), fx: (dm, g) => { impact(dm, V.up(g, 0.6), COL.ember, 1.1, "doom.hero.fire"); burst(dm, "ember", V.up(g, 1), { color: COL.ember, count: 12, size: 1.4 }); } });
    for (let i = 0; i < 20; i++) h.step(k, 8 + i, () => { const p = V.up(V.mad(start, d, i * 1.05), 4); steer(h.e, V.mul(V.sub(p, h.e.location), 0.5), 0.8); });
  } },
  nova: { range: [0, 16], cd: 380, heavy: true, when: (h) => hp(h.e).f < 0.6 || h.phase > 1, go: (h, x) => { const k = h.begin(66), dim = D(h), c = ground(dim, x.location, 20, 2) ?? x.location; anim(h.e, "hero.ascend"); prop(h.e, "charged", true); for (let i = 0; i < 38; i++) h.step(k, i + 1, () => { steer(h.e, V.mul(V.sub(V.up(c, 2.6), h.e.location), 0.2), 0.7); if (i % 5 === 0) burst(dim, "implode", chest(h.e), { color: COL.ember, count: 12, size: 5, critical: true }); }); zone(h, k, c, 7.5, 2, 40, { damage: 22, push: 2, lift: 0.7, column: 9, hit: (f) => f.setOnFire(4, true), fx: (dm, g) => { prop(h.e, "charged", false); impact(dm, V.up(g, 1.5), COL.ember, 3); ring(dm, V.up(g, 0.3), COL.ember, 7.5, 10, true); burst(dm, "ember", V.up(g, 1), { color: COL.ember, count: 30, size: 4 }); } }); } },
  // ------------------------------------------------------------ Ben Grimm
  clobber_combo: { range: [0, 3.8], cd: 62, go: (h, x) => string(h, x, [{ anim: "punch", damage: 9 }, { anim: "hook", damage: 10 }, { anim: "uppercut", damage: 15, push: 2.6, lift: 0.7, sound: "doom.sentinel.stomp" }], { reach: 4.4, pitch: 0.7, color: COL.ember, gap: 15 }) },
  ground_slam: { range: [0, 8], cd: 140, heavy: true, go: (h) => { const k = h.begin(38); anim(h.e, "hero.slam"); prop(h.e, "charged", true); zone(h, k, () => h.e.location, 6.8, 1, 16, { damage: 17, push: 1.3, lift: 0.8, fx: (d, g) => { prop(h.e, "charged", false); slam(d, g, COL.ember, 6.8); sound(d, "doom.sentinel.stomp", g, 1, 1.3); } }); } },
  boulder: { range: [8, 30], cd: 140, heavy: true, sight: true, go: (h, x) => { const k = h.begin(34), dim = D(h); anim(h.e, "hero.throw"); burst(dim, "shard", h.e.location, { color: COL.steel, count: 10, size: 2 }); h.step(k, 3, () => alive(x) && ring(dim, V.up(x.location, 0.1), COL.danger, 2.6, 12, true)); h.step(k, 13, () => { if (!alive(x)) return; const a = V.up(h.e.location, 2.6), to = V.add(chest(x), V.mul(x.getVelocity(), 7)); fire(h.e, "debris", a, V.mul(V.norm(V.sub(to, a)), 1.25), { side: h.side, damage: 15 * h.might, splash: 2.6, heavy: true, color: COL.steel, life: 45, trail: 2, push: 1.6, lift: 0.4, sound: "doom.sentinel.stomp" }); }); } },
  charge: { range: [6, 18], cd: 210, heavy: true, go: (h, x) => rush(h, x, { windup: 16, ticks: 14, speed: 0.9, len: 13, r: 2.3, damage: 15, color: COL.ember, sound: "doom.sentinel.stomp" }) },
  fastball: { range: [9, 28], cd: 420, heavy: true, combo: "Elastic Slingshot", when: (h) => !!h.friend("reed_richards", 12), go: (h, x) => { const r = h.friend("reed_richards", 12); enlist(r, 20); anim(r.e, "hero.stretch"); leap(h, x, { anim: "pounce", r: 5.2, damage: 22, height: 7, wait: 13, air: 15, total: 50, color: COL.ember, sound: "doom.sentinel.stomp" }); } },
  // ------------------------------------------------------------ Gambit
  card_fan: { range: [3, 28], cd: 54, sight: true, go: (h, x) => { const k = h.begin(26), dim = D(h); anim(h.e, "hero.cards"); h.step(k, 12, () => { if (!alive(x)) return; const a = V.up(h.e.location, 1.5), d = V.norm(V.sub(V.add(chest(x), V.mul(x.getVelocity(), 4)), a)), s = V.right(V.norm({ x: d.x, y: 0, z: d.z })); for (const q of [-0.16, 0, 0.16]) fire(h.e, "card", a, V.mul(V.norm(V.mad(d, s, q)), 1.4), { side: h.side, damage: 7 * h.might, splash: 1.6, color: COL.card, life: 40, sound: "doom.hero.card" }); sound(dim, "doom.hero.card", a, 0.8, 1.3); }); } },
  staff_vault: { range: [4, 15], cd: 130, heavy: true, go: (h, x) => leap(h, x, { anim: "vault", r: 3, damage: 13, height: 4, air: 12, wait: 5, color: COL.card, sound: "doom.hero.card" }) },
  staff_combo: { range: [0, 3.4], cd: 60, go: (h, x) => string(h, x, [{ anim: "hook", damage: 6 }, { anim: "spin", damage: 7 }, { anim: "slam", damage: 11 }], { color: COL.card, reach: 3.8 }) },
  // Magneto holds the iron, Gambit lights it.
  charged_scrap: { range: [6, 32], cd: 460, heavy: true, sight: true, combo: "Charged Iron", when: (h) => !!h.friend("magneto", 28), go: (h, x) => {
    const m = h.friend("magneto", 28), k = h.begin(58), dim = D(h); enlist(m, 54); anim(m.e, "hero.summon"); anim(h.e, "hero.cards"); prop(m.e, "charged", true);
    for (let i = 4; i < 20; i += 4) h.step(k, i, () => m.e.isValid && bolt(dim, chest(h.e), V.up(m.e.location, 3), COL.card, 0.18, 3, true));
    for (let i = 0; i < 7; i++) h.step(k, 22 + i * 4, () => { if (!alive(x) || !m.e.isValid) return; const a = V.add(m.e.location, { x: rand(-2.5, 2.5), y: rand(2, 4), z: rand(-2.5, 2.5) }), to = V.add(chest(x), V.mul(x.getVelocity(), 6)); fire(h.e, "debris", a, V.mul(V.norm(V.sub(to, a)), 1.3), { side: h.side, damage: 9 * h.might, splash: 2.4, color: COL.card, life: 45, push: 0.8, sound: "doom.hero.card" }); sound(dim, "doom.hero.card", a, 0.7, 1.2); });
    h.step(k, 54, () => m.e.isValid && prop(m.e, "charged", false));
  } },
  ace: { range: [0, 24], cd: 220, heavy: true, go: (h, x) => { const k = h.begin(50), c = { ...x.location }; anim(h.e, "hero.cards"); for (let i = 0; i < 5; i++) zone(h, k, i === 4 ? c : { x: c.x + Math.sin(i * 1.571) * 4.4, y: c.y, z: c.z + Math.cos(i * 1.571) * 4.4 }, 2.3, 6 + i, 14 + i * 4, { damage: 11, hue: HUE.amethyst, lift: 0.4, fx: (d, g) => { impact(d, V.up(g, 0.5), COL.card, 1.1, "doom.hero.card"); } }); } },
  // ------------------------------------------------------------ Shuri, the Black Panther
  claws: { range: [0, 3], cd: 40, go: (h, x) => { const k = h.begin(28), dim = D(h); anim(h.e, "hero.claw"); for (let i = 0; i < 3; i++) h.step(k, 11 + i * 5, () => { if (alive(x) && V.dist(x.location, h.e.location) < 3.6) { hurt(x, (5 + i * 2) * h.might, h.e, { push: i === 2 ? 0.9 : 0.1, lift: i === 2 ? 0.3 : 0, kind: "melee" }); burst(dim, "spark", chest(x), { color: COL.panther, count: 6 }); sound(dim, "doom.hero.claw", x.location, 0.8, 1 + i * 0.1); } }); } },
  pounce: { range: [4, 14], cd: 96, go: (h, x) => leap(h, x, { anim: "pounce", r: 2.4, damage: 12, height: 3, air: 11, wait: 5, total: 28, color: COL.panther, sound: "doom.hero.claw" }) },
  // Steve braces, she runs up the shield and comes down on Doom.
  launch_pad: { range: [6, 24], cd: 400, heavy: true, combo: "Launch Pad", when: (h) => !!h.friend("steve_rogers", 12), go: (h, x) => { const s = h.friend("steve_rogers", 12); enlist(s, 30); anim(s.e, "hero.boost"); sound(D(h), "doom.hero.shield", s.e.location, 1, 1.2); leap(h, x, { anim: "pounce", r: 4, damage: 20, height: 9, wait: 14, air: 17, total: 52, color: COL.panther, sound: "doom.hero.claw" }); } },
  kinetic_burst: { range: [0, 6.5], cd: 60, heavy: true, when: (h) => h.stored > 45, go: (h) => { const k = h.begin(34); anim(h.e, "hero.slam"); prop(h.e, "charged", true); const s = Math.min(h.stored, 110); h.stored = 0; zone(h, k, () => h.e.location, 5.8, 1, 16, { damage: 9 + s * 0.13, hue: HUE.amethyst, push: 2.2, lift: 0.5, fx: (d, g) => { prop(h.e, "charged", false); ring(d, V.up(g, 0.5), COL.panther, 5.8, 9, true); impact(d, V.up(g, 1), COL.panther, 1.8, "doom.doom.repulse"); } }); } },
  // ------------------------------------------------------------ Quellan: sea-glass over a coral core. Every wound opens him wider.
  still_palm: { range: [0, 3.6], cd: 36, go: (h, x) => string(h, x, h.phase > 1 ? [{ anim: "punch", damage: 8 }, { anim: "hook", damage: 9 }, { anim: "uppercut", damage: 10 }, { anim: "slam", damage: 13 }] : [{ anim: "punch", damage: 8 }, { anim: "slam", damage: 12 }], { color: COL.glass, reach: 4, gap: h.phase > 2 ? 11 : 14, pitch: 0.7 }) },
  // Three tones, each wider than the last. The gaps between them are the way out.
  resonance: { range: [0, 9], cd: 130, heavy: true, go: (h) => { const k = h.begin(62); anim(h.e, "hero.burst"); [3.2, 5.6, 8.2].forEach((r, i) => zone(h, k, () => h.e.location, r, 2 + i * 13, 18, { damage: 10 + i * 2, push: 1.2, lift: 0.35, fx: (d, g) => { ring(d, V.up(g, 0.4), i % 2 ? COL.coral : COL.glass, r, 9, true); sound(d, "doom.ui.bell", g, 1.3, 0.6 + i * 0.22); } })); } },
  // His own panes, thrown up and called down.
  glassfall: { range: [4, 34], cd: 165, go: (h, x) => { const k = h.begin(58); anim(h.e, "hero.summon"); prop(h.e, "charged", true); for (let i = 0; i < 4 + h.phase; i++) zone(h, k, () => (alive(x) ? V.add(x.location, i % 2 ? { x: rand(-4, 4), y: 0, z: rand(-4, 4) } : V.mul(x.getVelocity(), 6)) : undefined), 2.3, 6 + i * 6, 17, { damage: 11, column: 12, push: 0.6, fx: (d, g) => { burst(d, "shard", V.up(g, 0.5), { color: COL.glass, count: 16, size: 2, critical: true }); sound(d, "doom.hero.shield", g, 0.8, 1.7); } }); h.step(k, 54, () => prop(h.e, "charged", false)); } },
  // He goes to pieces and is whole again somewhere closer.
  shatterstep: { range: [6, 26], cd: 140, heavy: true, go: (h, x) => {
    const k = h.begin(36), dim = D(h), side = V.mad(x.location, V.right(V.dirFlat(h.e.location, x.location)), Math.random() < 0.5 ? 2.2 : -2.2), to = ground(dim, side, 12, 2) ?? { ...x.location };
    anim(h.e, "hero.guard"); burst(dim, "shard", chest(h.e), { color: COL.glass, count: 24, size: 2.4, critical: true }); sound(dim, "doom.hero.shield", h.e.location, 1, 1.5);
    h.step(k, 5, () => h.e.addEffect("invisibility", 16, { showParticles: false }));
    zone(h, k, to, 3.6, 3, 18, { damage: 15, push: 1.2, lift: 0.5, fx: (d, g) => { h.e.removeEffect("invisibility"); h.e.tryTeleport(g, { checkForBlocks: true }); anim(h.e, "hero.slam"); burst(d, "implode", V.up(g, 1.2), { color: COL.glass, count: 20, size: 3, critical: true }); slam(d, g, COL.coral, 3.6); } });
  } },
  // White light in, colours out: a fan of lances with safe ground between them.
  prism: { range: [5, 30], cd: 150, sight: true, go: (h, x) => { const n = 1 + h.phase * 2, k = h.begin(46); anim(h.e, "hero.beam"); lances(h, k, x, { count: n, spread: 0.24, start: 3, windup: 21, damage: 12, from: () => chest(h.e) }); } },
  // Last phase: he lets go. Four marked rings, inside out, then he has to put himself back together.
  the_breaking: { range: [0, 28], cd: 340, heavy: true, when: (h) => h.phase > 2, go: (h) => {
    const k = h.begin(118), dim = D(h), c = { ...h.e.location }; anim(h.e, "hero.ascend"); prop(h.e, "charged", true); sound(dim, "doom.hero.arrive", c, 1.5, 0.6);
    for (let i = 2; i < 26; i += 4) h.step(k, i, () => { burst(dim, "implode", V.up(c, 1.4), { color: i % 8 ? COL.coral : COL.glass, count: 16, size: 6, critical: true }); shake(dim, c, 0.2, 26, 0.2); });
    zone(h, k, c, 6, 2, 30, { damage: 22, push: 2, lift: 0.7, column: 6, fx: (d, g) => { slam(d, g, COL.coral, 6); impact(d, V.up(g, 1), COL.coral, 2.4, "doom.doom.crash"); } });
    for (let w = 1; w < 4; w++) for (let i = 0; i < 6; i++) { const a = i * 1.047 + w * 0.52, r = 3 + w * 4.4; zone(h, k, { x: c.x + Math.sin(a) * r, y: c.y, z: c.z + Math.cos(a) * r }, 2.5, 14 + w * 12, 20, { damage: 14, push: 0.9, column: 8, fx: (d, g) => { bolt(d, V.up(c, 1.6), g, COL.coral, 0.3, 4, true); burst(d, "shard", V.up(g, 0.4), { color: COL.glass, count: 14, size: 2.4, critical: true }); } }); }
    h.step(k, 84, () => { prop(h.e, "charged", false); anim(h.e, "hero.stagger"); }); // spent: the opening
  } },
  // Brasswick puts his lamp through Quellan and the room fills with colour.
  harbour_light: { range: [5, 28], cd: 430, heavy: true, sight: true, combo: "Harbour Light", when: (h) => !!h.friend("brasswick", 26), go: (h, x) => {
    const b = h.friend("brasswick", 26), k = h.begin(66), dim = D(h), m = h.hold(beam(dim, HUE.heliodor, 0.2)); enlist(b, 62); anim(b.e, "hero.beam"); anim(h.e, "hero.channel"); prop(h.e, "charged", true); sound(dim, "doom.ui.bell", b.e.location, 1.4, 0.6);
    for (let i = 1; i < 46; i++) h.step(k, i, () => { if (b.e.isValid) { face(b.e, h.e.location); m.aim(V.up(b.e.location, 1.7), chest(h.e)); } });
    lances(h, k, x, { count: 7, spread: 0.3, start: 8, windup: 32, damage: 17, from: () => chest(h.e) }); h.step(k, 47, () => { m.end(); prop(h.e, "charged", false); });
  } },
  // ------------------------------------------------------------ Brasswick: keeper of a light that walks
  lamp_sweep: { range: [4, 26], cd: 175, heavy: true, sight: true, go: (h, x) => lockBeam(h, x, { windup: 24, ticks: 28, width: 0.55, damage: 11, sweep: 7, hue: HUE.heliodor, color: COL.lamp, sound: "doom.ui.bell", hit: (f) => f.addEffect("slowness", 40, { amplifier: 1, showParticles: false }) }) },
  foghorn: { range: [0, 7], cd: 120, heavy: true, go: (h) => { const k = h.begin(34); anim(h.e, "hero.cast"); zone(h, k, () => V.mad(h.e.location, V.fromYaw(h.e.getRotation().y), 3), 5, 1, 18, { damage: 11, push: 2.8, lift: 0.4, fx: (d, g) => { sound(d, "doom.sentinel.roar", g, 1.4, 1.5); for (let i = 1; i < 4; i++) ring(d, V.up(g, i * 0.5), COL.lamp, i * 1.7, 8, true); } }); } },
  // The door comes down between him and trouble. Go around it, or break his footing.
  breakwater: { range: [0, 30], cd: 260, when: (h) => hp(h.e).f < 0.85 && (h.block ?? 0) < now(), go: (h) => { const k = h.begin(20), dim = D(h); anim(h.e, "hero.guard"); h.step(k, 5, () => { h.block = now() + 70; const m = model(dim, h.e.location, KIND.dome, { hue: HUE.heliodor, radius: 1.8, critical: true }); sound(dim, "doom.hero.shield", h.e.location, 1.2, 0.6); every(1, () => { if (!h.e.isValid || h.falling || h.stunned || now() > h.block) { m?.end(); h.block = Math.min(h.block, now()); return false; } m?.move(h.e.location); return true; }); }); } },
  // Three false harbour lights. Whoever follows them is hauled onto the rocks.
  wreck_light: { range: [6, 32], cd: 190, go: (h, x) => { const k = h.begin(56), c = { ...x.location }, a0 = rand(0, 6.28); anim(h.e, "hero.summon"); for (let i = 0; i < 3; i++) zone(h, k, () => ({ x: c.x + Math.sin(a0 + i * 2.09) * 3.2, y: c.y, z: c.z + Math.cos(a0 + i * 2.09) * 3.2 }), 3, 4 + i * 7, 22, { damage: 12, push: -0.7, lift: 0.55, column: 4, hue: HUE.heliodor, fx: (d, g) => { glow(d, V.up(g, 1), COL.lamp, 3, 10, true); burst(d, "implode", V.up(g, 0.8), { color: COL.tide, count: 18, size: 3, critical: true }); sound(d, "doom.hero.force", g, 1, 0.7); } }); } },
  bring_them_home: { range: [0, 60], cd: 440, when: (h) => !!ally(h, 26, (b) => hp(b.e).f < 0.6) || hp(h.e).f < 0.4, go: (h) => { const k = h.begin(40), dim = D(h); anim(h.e, "hero.rally"); const m = h.hold(model(dim, V.up(h.e.location, 0.08), KIND.sigil, { hue: HUE.heliodor, radius: 9, critical: true })); for (let i = 1; i < 4; i++) h.step(k, i * 11, () => { ring(dim, V.up(h.e.location, 0.3), COL.lamp, 9, 10); sound(dim, "doom.ui.bell", h.e.location, 1.1, 1); for (const b of h.team()) if (V.dist(b.e.location, h.e.location) < 11) { heal(b.e, hp(b.e).max * 0.045); glow(dim, chest(b.e), COL.lamp, 1.4, 9); } }); h.step(k, 38, () => m?.end()); } },
  // ------------------------------------------------------------ Saffra Wren: a kite, two ring blades and bad weather
  ring_toss: { range: [3, 30], cd: 62, sight: true, go: (h, x) => { const k = h.begin(28), dim = D(h); anim(h.e, "hero.cards"); [12, 18].forEach((s, i) => h.step(k, s, () => { if (!alive(x)) return; const a = V.up(h.e.location, 1.4), d = V.norm(V.sub(V.add(chest(x), V.mul(x.getVelocity(), 5)), a)); fire(h.e, "ring", a, V.mul(V.norm(V.mad(d, V.right(d), i ? -0.22 : 0.22)), 1.15), { side: h.side, damage: 8 * h.might, color: COL.saffron, life: 50, target: x, turn: 0.07, sound: "doom.hero.shield" }); sound(dim, "doom.hero.whoosh", a, 0.9, 1.6); })); } },
  kite_dive: { range: [5, 30], cd: 125, heavy: true, go: (h, x) => leap(h, x, { anim: "pounce", r: 3.2, damage: 14, height: 3, air: 15, wait: 9, color: COL.saffron, sound: "doom.hero.whoosh", fx: (d, g) => ring(d, V.up(g, 0.6), COL.saffron, 4.4, 9, true) }) },
  // A wall of wind walks across the field from her side to theirs.
  crosswind: { range: [4, 30], cd: 170, go: (h, x) => { const k = h.begin(50), o = { ...h.e.location }, d = V.dirFlat(o, x.location), l = V.flat(o, x.location), g0 = { ...x.location }; anim(h.e, "hero.cast"); for (let i = 0; i < 4; i++) zone(h, k, V.mad(g0, d, (i - 2) * Math.min(4, l / 2.2)), 2.9, 3 + i * 5, 16, { damage: 8, push: 2.4, lift: 0.5, column: 7, hue: HUE.force, fx: (dm, g) => { for (let j = 0; j < 3; j++) ring(dm, V.up(g, 0.4 + j * 1.3), COL.white, 1.6 + j * 0.6, 9); burst(dm, "dust", g, { count: 14, size: 3 }); sound(dm, "doom.hero.whoosh", g, 1.3, 0.7); } }); } },
  updraft: { range: [3, 28], cd: 200, heavy: true, go: (h, x) => { const k = h.begin(44), dim = D(h); anim(h.e, "hero.summon"); zone(h, k, () => (alive(x) ? x.location : undefined), 3.2, 2, 20, { damage: 9, push: 0.1, lift: 1.1, column: 6, hue: HUE.force, fx: (d, g) => { for (let j = 0; j < 5; j++) ring(d, V.up(g, j * 1.2), COL.saffron, 3 - j * 0.35, 10, true); sound(d, "doom.hero.arrive", g, 1, 1.7); } }); h.step(k, 34, () => { if (!alive(x)) return; const a = V.up(h.e.location, 1.4); for (const s of [-0.3, 0, 0.3]) fire(h.e, "ring", a, V.mul(V.norm(V.mad(V.norm(V.sub(chest(x), a)), V.right(V.dirFlat(a, x.location)), s)), 1.3), { side: h.side, damage: 7 * h.might, color: COL.saffron, life: 45, sound: "doom.hero.shield" }); sound(dim, "doom.hero.whoosh", a, 1, 1.5); }); } },
  // She flies his lantern over the battlefield on a string.
  lantern_kite: { range: [5, 30], cd: 450, heavy: true, combo: "Lantern Kite", when: (h) => !!h.friend("brasswick", 30), go: (h, x) => {
    const b = h.friend("brasswick", 30), k = h.begin(84), dim = D(h), c = { ...x.location }; enlist(b, 40); anim(b.e, "hero.boost"); anim(h.e, "hero.ascend"); sound(dim, "doom.ui.bell", b.e.location, 1.3, 1.2);
    const at = (i) => ({ x: c.x + Math.sin(i * 0.8) * (1 + i * 0.75), y: c.y, z: c.z + Math.cos(i * 0.8) * (1 + i * 0.75) }), m = h.hold(beam(dim, HUE.heliodor, 0.34));
    for (let i = 0; i < 9; i++) zone(h, k, at(i), 2.6, 8 + i * 5, 20, { damage: 13, column: 12, hue: HUE.heliodor, push: 0.7, fx: (d, g) => { m.aim(V.up(g, 11), g); glow(d, V.up(g, 11), COL.lamp, 3, 8, true); impact(d, V.up(g, 0.4), COL.lamp, 1.3, "doom.hero.fire"); } });
    h.step(k, 78, () => m.end());
  } },
};

/** Sue's air-tight bubble. Unmaking, enough damage to Sue, or Emerald and Heliodor can break it. */
function bubble(h, p) {
  const s = st(p), dim = p.dimension, m = model(dim, p.location, KIND.dome, { hue: HUE.force, radius: 1.35, critical: true }), hp0 = hp(h.e).v;
  let n = 0, open = true;
  const b = { pop: () => { if (!open) return; open = false; s.bubble = undefined; m?.end(); if (p.isValid) { sound(dim, "doom.doom.ward_break", p.location, 1.1, 1.2); burst(dim, "shard", chest(p), { color: COL.force, count: 16, size: 1.6, critical: true }); p.removeEffect("slowness"); } } };
  s.bubble = b; s.ray?.stop();
  sound(dim, "doom.hero.force", p.location, 1.3, 0.6);
  note(p, "§bSue seals the air around you — §fUnmake it, or trust the witches", 90);
  every(1, () => {
    if (!open) return false;
    if (!alive(p) || !h.e.isValid || h.falling || n++ > 120 || hp0 - hp(h.e).v > 30) { b.pop(); return false; }
    m?.move(p.location);
    if (n % 20 === 1) p.addEffect("slowness", 26, { amplifier: 2, showParticles: false });
    if (n % 16 === 0) hurt(p, 5, h.e, { pierce: true, kind: "bubble" });
    if (n === 34) rescueDoom(p, "bubble");
    return true;
  });
}
export const goal = (dim, at) => { const m = model(dim, at, KIND.sigil, { radius: 0, critical: true }); m?.e.addTag(GOAL_TAG); return m; };
export { sky };
