import { COL, HUE, KIND } from "../config.js";
import { V, after, clamp, every, ground, now, pick, rand, reach, report, steer, wrap } from "../core/util.js";
import { anim, beam, bolt, burst, model, prop, ring, shake, slam, sound } from "../core/fx.js";
import { caption } from "../ui/hud.js";
import { cut, play } from "../ui/cinema.js";
import { tally } from "../core/debug.js";
import { isDoom } from "../doom/suit.js";
import { BARK, VOICE } from "./lines.js";

/**
 * How teams reach the field, and what is said when they do. Transports, portals, the light bridge and every line of dialogue are gameplay
 * adaptations. The server runs one shared timeline; each viewer has their own camera and may skip it, and once nobody is watching the
 * rest is cut short so a repeat battle starts fast.
 */
const KINDS = { quinjet: 0, xjet: 1, fantasticar: 2 };
const smooth = (t) => t * t * (3 - 2 * t);
const bez = (p, t) => { const u = 1 - t, k = [u * u * u, 3 * u * u * t, 3 * u * t * t, t * t * t]; return p.reduce((a, q, i) => V.mad(a, q, k[i]), { x: 0, y: 0, z: 0 }); };

/** One transport. Moves by velocity rather than teleports so clients interpolate it smoothly. */
class Craft {
  constructor(dim, kind, at, yaw) {
    this.dim = dim; this.kind = kind; this.gone = false;
    this.e = dim.spawnEntity("doom:vehicle", at, { initialRotation: yaw, initialPersistence: false });
    prop(this.e, "kind", KINDS[kind]);
    this.yaw = yaw; this.hum = 0; this.leg = 0;
    every(1, () => {
      if (this.gone || !this.e.isValid) return false;
      if (this.hum-- <= 0) { this.hum = 46; sound(dim, "doom.hero.jet", this.e.location, kind === "fantasticar" ? 1 : 2.2, kind === "fantasticar" ? 1.5 : 1); }
      return true;
    });
  }
  get at() { return this.e.isValid ? this.e.location : this.last; }
  /** Follow a cubic path. `turn` is the heading to end on; without it the nose follows the path. */
  fly(pts, ticks, turn, done) {
    const leg = ++this.leg, yaw0 = this.yaw; let t = 0, prev = pts[0];
    every(1, () => {
      if (this.gone || !this.e.isValid || leg !== this.leg) return false;
      t++;
      const s = smooth(Math.min(1, t / ticks)), p = bez(pts, s), d = V.sub(p, prev), sp = Math.hypot(d.x, d.z);
      const want = turn === undefined ? (sp > 0.04 ? V.yaw(d) : this.yaw) : wrap(yaw0 + wrap(turn - yaw0) * smooth(clamp((t / ticks - 0.35) / 0.6, 0, 1)));
      const dy = clamp(wrap(want - this.yaw), -7, 7);
      this.yaw = wrap(this.yaw + dy); this.last = p;
      steer(this.e, V.sub(p, this.e.location), 1); this.e.setRotation({ x: 0, y: this.yaw });
      if (t % 2 === 0) { prop(this.e, "bank", clamp(dy * 5, -32, 32)); prop(this.e, "pitch", clamp(-d.y * 16 + (turn === undefined ? sp * 5 : -sp * 9), -24, 24)); }
      if (t % 4 === 0) burst(this.dim, "trail", V.up(p, 0.8), { color: this.kind === "xjet" ? COL.ember : COL.tech, count: 3, size: 2 });
      prev = p;
      if (t < ticks) return true;
      steer(this.e, { x: 0, y: 0, z: 0 }, 1); prop(this.e, "bank", 0); prop(this.e, "pitch", 0); done?.(); return false;
    });
  }
  settle(g) { prop(this.e, "thrust", 0.35); for (let i = 0; i < 10; i++) { const a = i * 0.628; burst(this.dim, "dust", V.add(g, { x: Math.sin(a) * 4, y: 0.2, z: Math.cos(a) * 4 }), { count: 5, size: 2.6 }); } shake(this.dim, g, 0.4, 26, 0.4); sound(this.dim, "doom.doom.land", g, 1.4, 0.8); }
  leave(away) {
    if (this.gone || this.leaving || !this.e.isValid) return;
    this.leaving = true; prop(this.e, "ramp", false); prop(this.e, "thrust", 1.6);
    try { this.e.getComponent("minecraft:rideable")?.ejectRiders(); } catch { /* no riders */ }
    const a = { ...this.e.location };
    after(8, () => this.gone || this.fly([a, V.up(a, 12), V.up(V.mad(a, away, 14), 18), V.up(V.mad(a, away, 44), 30)], 62, undefined, () => this.end()));
    after(110, () => this.end());
  }
  end() { if (this.gone) return; this.gone = true; try { if (this.e.isValid) this.e.remove(); } catch { /* unloaded */ } }
}

// ---- speech
const lastSaid = { t: -999, who: "" };
/** Subtitle plus a wordless murmur in the speaker's register, one syllable at a time. */
export function speak(dim, to, who, text, at, ticks = 56) {
  const v = VOICE[who];
  for (const p of to) if (p.isValid) caption(p, v.name, text, ticks);
  lastSaid.t = now(); lastSaid.who = who;
  const n = Math.min(12, Math.round(text.split(" ").length * 1.35));
  for (let i = 0; i < n; i++) after(1 + i * 3, () => at && sound(dim, v.snd ?? "doom.hero.voice", at, 1.1, v.pitch * rand(0.93, 1.08)));
}
/** One short call in the middle of a fight. Never more than one every few seconds, so it stays flavour. */
export function bark(b, who, key, e, chance = 1, gap = 130) {
  if (!b || b.over || b.staging || Math.random() > chance || now() - (b.barked ?? -999) < gap) return;
  const l = BARK[who]?.[key];
  if (!l || !e?.isValid) return;
  b.barked = now(); tally("bark." + key);
  speak(b.dim, b.audience(), who, pick(l), e.location, 44);
}

// ---- places
const openSky = (dim, g, h = 30) => reach(dim, V.up(g, 1.2), { x: 0, y: 1, z: 0 }, h) > h - 1;
/** Flat, open ground big enough for a jet, as close to `near` as the ring allows. */
export function landing(dim, near, yaw, o = {}) {
  for (const d of o.rings ?? [21, 25, 18]) for (const a of [0, 25, -25, 50, -50, 80, -80, 120, -120, 180]) {
    const g = ground(dim, V.mad(near, V.fromYaw(yaw + a), d), 14, 10);
    if (!g || !openSky(dim, g)) continue;
    let ok = true;
    for (let i = 0; i < 6 && ok; i++) { const q = ground(dim, V.mad(g, V.fromYaw(i * 60), 5.5), 4, 5); ok = !!q && Math.abs(q.y - g.y) < 1.6 && openSky(dim, q, 14); }
    if (ok) return g;
  }
  return undefined;
}

// ---- scenes
/**
 * Bring a team on. `cast` = [{ id, mark, make() }], in walking order, leader first. make() creates the hero (staged: untouchable, on no side).
 * o: { by, from?, talk?, title?, sub?, doom, viewers }. `done(team)` runs once everyone is on their mark, whether the scene played out or was skipped.
 */
export function bringOn(b, cast, o, done) {
  const dim = b.dim, team = new Map(), doom = o.doom, c = o.center, D = V.dirFlat(c, doom?.location ?? b.center), R = V.right(D), crafts = [];
  const gaze = () => (doom?.isValid ? doom.location : V.mad(c, D, 10));
  let over = false, t = 0;
  const watching = new Set(); let had = false;
  const q = [], at = (k, f) => q.push([k, f]);
  b.staging = true; tally("arrive." + o.by);
  const make = (m, p, act = "hero.arrive") => { if (team.has(m.id) || b.over) return team.get(m.id); const h = m.make(p); if (h) { team.set(m.id, h); h.gaze = gaze; h.mark = m.mark; if (act) anim(h.e, act, 0); } return h; };
  const finish = () => {
    if (over) return;
    over = true; b.staging = false;
    for (const p of o.viewers()) if (watching.has(p.id)) cut(p);
    for (const x of crafts) x.leave(V.mul(D, -1));
    if (b.over) { for (const h of team.values()) h.e.isValid && h.leave(1); return; }
    for (const m of cast) { const h = make(m, m.mark, undefined); if (h?.e.isValid) { if (V.flat(h.e.location, m.mark) > 3) h.e.teleport(V.up(m.mark, h.flyer ? 3 : 0.1)); h.unstage(); } }
    done(cast.map((m) => team.get(m.id)).filter(Boolean));
  };
  if (doom?.isValid && isDoom(doom)) try { doom.teleport(doom.location, { facingLocation: V.up(c, 1.5) }); } catch { /* riding */ }

  // Camera subjects.
  const of = (id) => () => { const h = team.get(id); return h?.e.isValid ? V.up(h.e.location, h.id === "ben_grimm" ? 1.9 : 1.6) : V.up(cast.find((m) => m.id === id)?.mark ?? c, 1.6); };
  const dHead = () => (doom?.isValid ? V.up(doom.location, 1.62) : V.up(V.mad(c, D, 12), 1.6));
  const shots = [];
  const close = (id, side, ticks) => { const w = id === "doom" ? dHead : of(id), f = id === "doom" ? V.mul(D, -1) : D, r = V.right(f); shots.push({ at: () => V.add(V.mad(V.mad(w(), f, 3.1), r, 1.1 * side), { x: 0, y: -0.25, z: 0 }), to: () => V.add(V.mad(V.mad(w(), f, 2.5), r, 0.5 * side), { x: 0, y: -0.05, z: 0 }), look: w, ticks, track: true }); };

  // ---- the arrival itself; every branch sets `open`, the tick the talking may begin
  let open;
  const L = cast[0], dust = (p) => burst(dim, "dust", p, { count: 6, size: 1.4 });
  if (o.by === "quinjet" || o.by === "xjet") {
    // In over Doom's own head, round, and down with the ramp toward him.
    const pad = V.mad(c, D, -7.4), y = V.yaw(V.mul(D, -1)), from = V.add(V.mad(doom?.location ?? V.mad(c, D, 20), D, 20), { x: R.x * 6, y: 19, z: R.z * 6 }), over_ = V.add(V.mad(pad, D, 12), { x: R.x * -4, y: 15, z: R.z * -4 });
    const jet = new Craft(dim, o.by, from, y); crafts.push(jet);
    const view = () => V.up(jet.at ?? over_, 1.6);
    shots.push({ at: () => V.add(V.mad(V.mad(dHead(), D, -3.4), R, 1.3), { x: 0, y: -1.05, z: 0 }), to: () => V.add(V.mad(V.mad(dHead(), D, -2.7), R, 0.7), { x: 0, y: -0.85, z: 0 }), look: () => V.up(dHead(), 0.5), ticks: 30 });
    shots.push({ at: () => V.add(V.mad(V.mad(dHead(), D, 3.2), R, 1.9), { x: 0, y: 0.9, z: 0 }), to: () => V.add(V.mad(V.mad(dHead(), D, 2.2), R, 2.3), { x: 0, y: 0.7, z: 0 }), look: view, ticks: 48, track: true });
    jet.fly([from, V.mad(from, D, -14), over_, V.up(pad, 9)], 52, y, () => jet.fly([V.up(pad, 9), V.up(pad, 5), V.up(pad, 1.5), pad], 24, y, () => { jet.settle(pad); after(4, () => prop(jet.e, "ramp", true)); }));
    const foot = V.mad(pad, D, 3.4);
    cast.forEach((m, i) => at(90 + i * 13, () => make(m, V.up(foot, 0.1), undefined)));
    shots.push({ at: V.add(V.mad(V.mad(c, D, 3.6), R, 3.4), { x: 0, y: 0.7, z: 0 }), to: V.add(V.mad(V.mad(c, D, 4.6), R, 1.6), { x: 0, y: 1.1, z: 0 }), look: V.up(V.mad(c, D, -2.5), 1.3), ticks: 36 + cast.length * 13 });
    open = 114 + cast.length * 13;
  } else if (o.by === "car") {
    // The open car banks round with the family aboard; Johnny flies wing, Ben never waits for the landing.
    const pad = V.mad(c, D, -5.5), y = V.yaw(V.mul(R, 1)), from = V.add(V.mad(pad, D, -34), { x: R.x * 16, y: 20, z: R.z * 16 }), car = new Craft(dim, "fantasticar", from, V.yaw(D)); crafts.push(car);
    const riders = cast.filter((m) => m.id !== "johnny_storm");
    after(2, () => { for (const m of cast) { const j = m.id === "johnny_storm", h = make(m, V.up(car.at ?? from, j ? 3 : 1.5), undefined); if (!h) continue; h.mark = undefined; if (j) h.follow = () => V.add(V.mad(car.at, R, 4.5), { x: 0, y: 2.2, z: 0 }); else try { car.e.getComponent("minecraft:rideable").addRider(h.e); } catch (x) { report("seat", x); } } });
    car.fly([from, V.add(V.mad(pad, D, -10), { x: R.x * 14, y: 13, z: R.z * 14 }), V.add(V.mad(pad, D, 4), { x: R.x * 7, y: 7, z: R.z * 7 }), V.up(pad, 1.1)], 66, y, () => { prop(car.e, "thrust", 0.6); sound(dim, "doom.doom.land", pad, 0.8, 1.4); });
    const hop = (m, k) => at(k, () => { const h = team.get(m.id); if (!h?.e.isValid || h.mark) return; try { car.e.getComponent("minecraft:rideable").ejectRider(h.e); } catch { /* already down */ } h.follow = undefined; h.mark = m.mark; if (m.id === "ben_grimm") { h.leapTo(m.mark, 15, 7); after(16, () => { slam(dim, m.mark, COL.ember, 4); sound(dim, "doom.sentinel.stomp", m.mark, 1, 1.2); }); } else if (!h.flyer) { h.leapTo(m.mark, 11, 1.6); after(12, () => dust(m.mark)); } });
    riders.forEach((m, i) => hop(m, m.id === "ben_grimm" ? 50 : 72 + i * 9));
    for (const m of cast) if (m.id === "johnny_storm") hop(m, 70);
    shots.push({ at: () => V.add(V.mad(V.mad(dHead(), D, 2.6), R, 1.4), { x: 0, y: 0.6, z: 0 }), look: () => V.up(car.at ?? pad, 1), ticks: 52, track: true });
    shots.push({ at: V.add(V.mad(V.mad(c, D, 5), R, -3.4), { x: 0, y: 0.8, z: 0 }), to: V.add(V.mad(V.mad(c, D, 5.6), R, -1), { x: 0, y: 1.3, z: 0 }), look: V.up(V.mad(c, D, -1.5), 1.3), ticks: 44 });
    open = 96;
  } else if (o.by === "sky") {
    // Magneto needs no aircraft. He comes down out of the clouds with the ground's iron rising to meet him.
    const h0 = V.add(V.mad(L.mark, D, -9), { x: 0, y: 22, z: 0 });
    at(1, () => { const h = make(L, h0, undefined); if (h) { h.mark = undefined; h.follow = () => V.up(V.lerp(h0, L.mark, smooth(Math.min(1, t / 54))), 3.2 * smooth(Math.min(1, t / 54))); } sound(dim, "doom.hero.magnet", L.mark, 1.6, 0.6); });
    for (let i = 4; i < 60; i += 5) at(i, () => { burst(dim, "shard", V.up(L.mark, 0.4 + i * 0.05), { color: COL.steel, count: 10, size: 3 }); ring(dim, V.up(L.mark, 0.15), COL.magnet, 2 + i * 0.07, 12); });
    at(58, () => { const h = team.get(L.id); if (h?.e.isValid) { anim(h.e, "hero.summon"); shake(dim, L.mark, 0.5, 30, 0.5); } });
    for (const m of cast.slice(1)) solo(m, 30 + cast.indexOf(m) * 14);
    shots.push({ at: () => V.add(V.mad(V.mad(L.mark, D, 7), R, 2.4), { x: 0, y: 0.7, z: 0 }), to: () => V.add(V.mad(V.mad(L.mark, D, 6), R, 0.8), { x: 0, y: 1.2, z: 0 }), look: of(L.id), ticks: 64 + (cast.length - 1) * 14, track: true });
    open = 66 + (cast.length - 1) * 14;
  } else if (o.by === "bridge") {
    // A pillar of light, then thunder.
    const col = beam(dim, HUE.force, 0.4), hot = beam(dim, HUE.heliodor, 0.16), g = L.mark;
    for (let i = 0; i < 40; i++) at(6 + i, () => { const w = Math.min(1, i / 8); col.aim(V.up(g, 38), g); hot.aim(V.up(g, 38), g); if (i % 4 === 0) { ring(dim, V.up(g, 0.2), [COL.storm, COL.gold, COL.amethyst][(i / 4) % 3], 2 + w * 4, 10, true); burst(dim, "crackle", V.up(g, 1), { color: COL.storm, count: 10, size: 2.6 }); } });
    at(8, () => { sound(dim, "doom.hero.thunder", g, 2, 0.7); shake(dim, g, 0.8, 50, 1.6); });
    at(34, () => { make(L, V.up(g, 0.1)); slam(dim, g, COL.storm, 6); });
    at(48, () => { col.end(); hot.end(); for (let i = 0; i < 4; i++) after(1 + i * 3, () => bolt(dim, V.up(g, 20), V.add(g, { x: rand(-4, 4), y: 0, z: rand(-4, 4) }), COL.storm, 0.4, 5, true)); });
    crafts.push({ leave: () => { col.end(); hot.end(); } });
    for (const m of cast.slice(1)) solo(m, 40 + cast.indexOf(m) * 12);
    shots.push({ at: V.add(V.mad(V.mad(g, D, 13), R, 4), { x: 0, y: 1.1, z: 0 }), to: V.add(V.mad(V.mad(g, D, 10), R, 2), { x: 0, y: 0.8, z: 0 }), look: V.up(g, 5), ticks: 34 });
    shots.push({ at: V.add(V.mad(V.mad(g, D, 4.4), R, -1.4), { x: 0, y: 0.5, z: 0 }), to: V.add(V.mad(V.mad(g, D, 3.4), R, 0.6), { x: 0, y: 1, z: 0 }), look: V.up(g, 1.4), ticks: 34 + (cast.length - 1) * 12 });
    open = 68 + (cast.length - 1) * 12;
  } else if (o.by === "drop") {
    // A jet crosses without stopping and the infiltrators leave it on the way over.
    const m0 = cast.reduce((a, m) => V.mad(a, m.mark, 1 / cast.length), { x: 0, y: 0, z: 0 }), a = V.add(V.mad(m0, R, 36), { x: 0, y: 17, z: 0 }), z = V.add(V.mad(m0, R, -40), { x: 0, y: 22, z: 0 }), jet = new Craft(dim, "quinjet", a, V.yaw(V.mul(R, -1))); crafts.push(jet);
    jet.fly([a, V.lerp(a, z, 0.3), V.lerp(a, z, 0.65), z], 76, undefined, () => jet.end()); after(6, () => prop(jet.e, "ramp", true));
    cast.forEach((m, i) => at(30 + i * 8, () => { const h = make(m, V.up(jet.at ?? m0, -0.8), undefined); if (!h) return; h.mark = undefined; h.leapTo(m.mark, 24, 2, i ? "hero.pounce" : "hero.vault"); after(25, () => { if (over && !h.e.isValid) return; h.mark = m.mark; slam(dim, m.mark, i ? COL.panther : COL.card, 2.6); sound(dim, "doom.doom.land", m.mark, 1, 1.2); }); }));
    shots.push({ at: () => V.add(V.mad(V.mad(m0, D, 9), R, 2), { x: 0, y: 1.2, z: 0 }), look: () => V.up(jet.at ?? m0, 0), ticks: 34, track: true });
    shots.push({ at: V.add(V.mad(V.mad(L.mark, D, 5), R, 1.8), { x: 0, y: 0.7, z: 0 }), to: V.add(V.mad(V.mad(L.mark, D, 4), R, 0.6), { x: 0, y: 1.1, z: 0 }), look: V.up(L.mark, 1.4), ticks: 38 });
    open = 72;
  } else {
    // No sky, no landing ground: a ring of light opens for each of them.
    cast.forEach((m, i) => solo(m, 4 + i * 14));
    shots.push({ at: V.add(V.mad(V.mad(c, D, 6), R, 3), { x: 0, y: 0.9, z: 0 }), to: V.add(V.mad(V.mad(c, D, 5), R, 0.8), { x: 0, y: 1.2, z: 0 }), look: V.up(c, 1.3), ticks: 40 + cast.length * 14 });
    open = 42 + cast.length * 14;
  }
  function solo(m, k) { at(k, () => stepThrough(dim, m.mark, V.mul(D, 1), m.id)); at(k + 9, () => { const h = make(m, V.mad(m.mark, D, -0.6), ["thor", "johnny_storm", "steve_rogers", "ben_grimm"].includes(m.id) ? "hero.arrive" : undefined); if (h) h.mark = m.mark; }); }

  // ---- the exchange, then the line-up
  const brief = [...q];
  let k = open;
  for (const [i, [who, text, act]] of (o.talk ?? []).entries()) {
    const len = clamp(34 + text.length * 0.62, 44, 66), e = () => (who === "doom" ? doom : team.get(who)?.e);
    at(k, () => { const x = e(); if (who === "doom" ? !doom?.isValid : !x?.isValid) return; if (who === "doom") anim(doom, "player.speak"); else anim(x, "hero." + act); speak(dim, o.viewers(), who, text, x.location, len); });
    close(who, i % 2 ? -1 : 1, Math.round(len)); k += Math.round(len);
  }
  if (o.title) {
    at(k, () => { for (const [i, h] of [...team.values()].entries()) after(1 + i * 3, () => h.e.isValid && anim(h.e, "hero.sig")); sound(dim, "doom.hero.arrive", c, 1.7); o.banner(o.title, o.sub ?? "", 30); });
    const w = 4.4 + cast.length * 1.15; shots.push({ at: V.add(V.mad(V.mad(c, D, w), R, -1.6), { x: 0, y: 0.45, z: 0 }), to: V.add(V.mad(V.mad(c, D, w - 1), R, 1.2), { x: 0, y: 0.8, z: 0 }), look: V.up(c, 1.5), ticks: 44 });
    k += 44;
  }
  at(k + 2, finish);
  { const [who, text, act] = o.talk?.[0] ?? []; if (who) brief.push([open, () => { const e = team.get(who)?.e; if (e?.isValid) { anim(e, "hero." + act); speak(dim, o.viewers(), who, text, e.location, 50); } if (o.title) o.banner(o.title, o.sub ?? "", 26); }]); brief.push([open + 34, finish]); }

  // ---- run it
  for (const p of o.viewers()) { if (play(p, shots.map((s) => ({ ...s })), (skipped) => { watching.delete(p.id); if (skipped && had && !watching.size) finish(); })) { watching.add(p.id); caption(p, "§8Sneak or Jump to skip", "", 26); } }
  had = watching.size > 0;
  if (!had && o.talk?.length) { q.length = 0; for (const x of brief) q.push(x); } // no camera anywhere: arrive, one line, fight
  q.sort((x, y) => x[0] - y[0]);
  every(1, () => {
    if (over) return false;
    if (b.over) { finish(); return false; }
    t++;
    while (!over && q.length && q[0][0] <= t) { const f = q.shift()[1]; try { f(); } catch (x) { report("scene", x); } }
    return !over;
  });
}
/** Portal for one arrival, facing the way they will walk. Colour follows the hero's own power. */
const GATE = { thor: HUE.force, johnny_storm: HUE.heliodor, sue_storm: HUE.force, reed_richards: HUE.force, magneto: HUE.amethyst, shuri: HUE.amethyst, gambit: HUE.amethyst, cyclops: HUE.danger };
export function stepThrough(dim, at, d, id) {
  const m = V.mad(at, d, -1.1);
  model(dim, V.up(m, 1.15), KIND.portal, { hue: GATE[id] ?? HUE.heliodor, radius: 1.35, ticks: 40, yaw: V.yaw(d), critical: true });
  sound(dim, "doom.hero.portal", m, 1.1, rand(0.95, 1.1)); burst(dim, "spark", V.up(m, 1.1), { color: COL.gold, count: 16, size: 1.4 });
}
