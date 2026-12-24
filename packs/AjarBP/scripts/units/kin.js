import { system } from "@minecraft/server";
import { COL, KNOCK, SIDE } from "../config.js";
import { V, after, alive, chest, clamp, face, foes, free, ground, hostile, hp, nearest, now, rand, report, sight, steer } from "../core/util.js";
import { anim, burst, glow, impact, prop, ring, shake, sound } from "../core/fx.js";
import { get } from "../core/store.js";
import { tally } from "../rules/debug.js";
import { door } from "../wright/doors.js";
import { isWright } from "../wright/role.js";
import { MOVES } from "./moves.js";
import { Unit, claim, release } from "./base.js";
import { adopt, brains, drop, register } from "./registry.js";

/** Everyone is an original character. `side` hero = the Common Watch, wright = one of the selves you call. */
export const SPEC = {
  bellwether: { name: "§6Bellwether", side: "hero", fly: true, orbit: [9, 3.4, 0.022], ring: [0, 3], armor: 0.8, moves: ["bell_tower", "the_fold", "the_flock", "bell_toll", "shepherds_dive", "crook_hook", "crook_combo"], blurb: "She keeps a hillside, a flock and, lately, the world." },
  pell_quarry: { name: "§7Pell Quarry", side: "hero", ring: [0, 3], armor: 0.75, moves: ["hive_wall", "dry_wall", "maul_drop", "mortar", "masonry", "maul_combo"], blurb: "Builds walls. Knows exactly how they come down." },
  mother_tansy: { name: "§eMother Tansy", side: "hero", ring: [8, 16], armor: 1, moves: ["royal_jelly", "smoke_them", "honey_pot", "swarm"], blurb: "Forty thousand bees, one opinion: hers." },
  winterfold: { name: "§bWinterfold", side: "wright", door: "frost", fly: true, orbit: [9, 4, 0.016], ring: [5, 12], armor: 0.9, moves: ["cold_light", "rime_ring", "icicles"], hail: "It is quiet here. Show me who is spoiling it.", bye: "Back to the long night, then.", blurb: "Her world's sun went out. She kept the flock warm with her own hands, until they learned to like the cold. Slows and freezes from range." },
  blackfleece: { name: "§cBlackfleece", side: "wright", door: "black", fly: true, orbit: [7, 2.6, 0.03], ring: [0, 3], armor: 0.8, moves: ["black_bell", "gore_rush", "black_combo"], hail: "You opened the door. Whatever happens next is on you.", bye: "Call me when you mean it.", blurb: "The one who stopped guarding the flock and started ruling it. Hits hardest, listens least." },
  thistledown: { name: "§aThistledown", side: "wright", door: "thorn", fly: true, orbit: [7, 3, 0.045], ring: [3, 10], armor: 1, moves: ["bramble", "prick_dash", "burrs"], hail: "Ooh, new field! Who do I sting?", bye: "Bye! Mind the prickles!", blurb: "Grew up no taller than a gatepost and twice as sharp. Fast, poisonous, impossible to swat." },
  old_ram: { name: "§8The Old Ram", side: "wright", door: "stone", ring: [0, 3.4], armor: 0.55, moves: ["stand_firm", "hill_falls", "headbutt", "old_combo"], hail: "Hm. Smaller hills here.", bye: "I will be where I always am.", blurb: "She sat down to rest and the hill grew over her. Slow, huge, very hard to move. Draws enemies to herself." },
  clockfold: { name: "§3Clockfold", side: "wright", door: "brass", ring: [4, 11], armor: 0.7, moves: ["half_past", "overwound", "cogs", "clock_combo"], hail: "You are eleven seconds late. We can fix that.", bye: "Winding down. Do oil the hinges.", blurb: "Someone built a new shepherd when the old one was gone. Winds time back on wounds, hers and yours." },
};
export const kin = () => [...brains.values()].filter((b) => b.kind === "kin" && b.e.isValid && !b.falling && !b.staged);
export const called = (p) => [...brains.values()].filter((b) => b.kind === "kin" && b.owner?.id === p.id && b.e.isValid && !b.falling);
const free_ = { onCombo: undefined, bark: undefined };

export class Kin extends Unit {
  constructor(e, id) {
    super(e, SPEC[id].side);
    this.kind = "kin"; this.id = id; this.cfg = SPEC[id]; this.armor = this.cfg.armor; this.phase = 1; this.boss = false; this.might = 1; /** @type {any} */ this.squad = free_; this.staged = false; this.locked = false;
    this.airborne = e.getProperty("ajar:airborne") === true; this.chase = false; this.angle = rand(0, 6.28); this.strafe = Math.random() < 0.5 ? -1 : 1; this.breath = now() + 30; this.grounded = 0; this.jam = 0; this.saw = true; this.blocked = false; this.wound = false;
    /** @type {any} */ this.owner = undefined; this.leaveAt = 0; /** @type {any} */ this.mark = undefined; /** @type {any} */ this.gaze = undefined; /** @type {string|undefined} */ this.only = undefined; this.wince = 0;
    /** @type {((phase: number) => void) | undefined} */ this.onLow = undefined; /** @type {{at:number, fn:() => void}[]} */ this.timers = [];
    this.join(this.side); if (this.cfg.fly && !this.airborne) this.fly(true); prop(e, "charged", false);
  }
  join(side) { for (const t of Object.values(SIDE)) this.e.removeTag(t); if (side) this.e.addTag(SIDE[side]); }
  isFoe(y) { return hostile(this.side, y); }
  team() { return kin().filter((b) => b.side === this.side && b.e.dimension.id === this.e.dimension.id && V.dist(b.e.location, this.e.location) < 48); }
  friend(id, r) { return this.team().find((b) => b.id === id && b !== this && !b.stunned && V.dist(b.e.location, this.e.location) < r); }
  /** Something that must be undone later even if the action that started it is broken off. */
  later(ticks, fn) { this.timers.push({ at: now() + ticks, fn }); }
  fly(on) { if (on === this.airborne) return; this.airborne = on; this.chase = false; this.e.triggerEvent(on ? "ajar:take_off" : "ajar:touch_down"); }
  pursue(on) { if (on === this.chase || this.airborne) return; this.chase = on; this.e.triggerEvent(on ? "ajar:chase_on" : "ajar:chase_off"); }
  stage() { this.staged = true; this.join(undefined); return this; }
  unstage() { if (!this.staged) return; this.staged = false; this.mark = this.gaze = undefined; this.join(this.side); this.breath = now() + 20; }
  tick(t) {
    const e = this.e; if (this.falling) return;
    if (this.timers.length) { const due = this.timers.filter((x) => x.at <= t); if (due.length) { this.timers = this.timers.filter((x) => x.at > t); for (const x of due) x.fn(); } }
    if (this.staged) { const m = this.mark; if (this.gaze) face(e, this.gaze(), 14); if (m && this.airborne) this.hover(m, t, 0.7); else if (m && V.flat(m, e.location) > 0.4) this.walk(m, 0.17); else if (this.airborne) steer(e, { x: 0, y: 0, z: 0 }, 0.4); return; }
    if (this.owner && !this.keep(t)) return;
    if (this.airborne && t < this.grounded) this.fly(false); else if (this.cfg.fly && !this.airborne && t >= this.grounded && !this.stunned) this.fly(true);
    if (this.stunned) { this.pursue(false); if (this.airborne) steer(e, { x: 0, y: 0, z: 0 }, 0.4); return; }
    if (t % 5 === Math.floor(this.seed * 5)) this.target = this.choose();
    const x = this.target; if (!x) { this.pursue(false); this.idle(t); return; }
    if (!this.busy && t > this.breath && t % 2 === 0) this.decide(x, t);
    if (this.busy) { this.pursue(false); if (this.airborne) steer(e, { x: 0, y: 0, z: 0 }, 0.15); if (alive(x) && !this.locked) face(e, x.location, 12); return; }
    this.move(x, t);
  }
  choose() {
    const e = this.e, c = this.owner ? this.owner.location : e.location; if (this.target && this.valid(this.target, 46) && this.isFoe(this.target) && Math.random() < 0.7 && (!this.owner || V.dist(this.target.location, c) < 36)) return this.target;
    const l = foes(e.dimension, c, this.owner ? 30 : 46, this.side), like = this.side === "hero" ? l.filter((y) => y.typeId === "minecraft:player") : l.filter((y) => brains.has(y.id)); return nearest(like.length ? like : l, e.location);
  }
  decide(x, t) {
    const d = V.dist(x.location, this.e.location); let see;
    for (const n of this.cfg.moves) {
      const m = MOVES[n]; if ((this.only && this.only !== n) || !this.ready(n) || d < m.range[0] || d > m.range[1] || (m.when && !m.when(this, x))) continue;
      if (m.sight && !(see ??= sight(this.e.dimension, V.up(this.e.location, 1.6), chest(x)))) continue;
      if (!m.heavy && !this.only && Math.random() < 0.25) continue;
      if (!claim(x, this, m.combo ? 70 : 50, !!m.heavy && !m.combo)) { if (m.heavy) continue; return; }
      face(this.e, x.location); this.rest(n, m.cd); tally(`${this.id}.${n}`); this.only = undefined;
      try { m.go(this, x); } catch (err) { report("move " + n, err); this.interrupt(5); }
      if (m.combo) { this.squad.onCombo?.(m.combo); for (const b of this.team()) if (b !== this && !b.busy) b.breath = Math.max(b.breath, t + 34); }
      this.breath = this.until + rand(7, 18) / (this.phase > 1 ? 1.4 : 1); return;
    }
  }
  walk(to, speed) {
    const e = this.e, d = V.dirFlat(e.location, to), v = e.getVelocity(); face(e, to, 24); if (!e.isOnGround) return; steer(e, { x: d.x * speed, y: undefined, z: d.z * speed }, 0.6);
    this.jam = Math.hypot(v.x, v.z) < 0.03 ? this.jam + 1 : 0; if (this.jam > 6) { this.jam = 0; e.applyImpulse({ x: d.x * 0.3, y: 0.52, z: d.z * 0.3 }); }
  }
  hover(p, t, k = 0.42) { const e = this.e, d = V.sub(p, e.location), v = V.mul(V.norm(d), Math.min(k, V.len(d) * 0.14)); v.y += Math.sin(t * 0.1 + this.seed * 9) * 0.02; steer(e, v, 0.3); }
  /** At ease: guests keep to their host's shoulder, the Watch simply stands. */
  idle(t) {
    const o = this.owner; if (!o) { if (this.airborne) this.hover(this.e.location, t); return; }
    const a = this.seed * 6.28, p = V.add(o.location, { x: Math.sin(a) * 3.4, y: this.airborne ? 1.6 : 0, z: Math.cos(a) * 3.4 }), d = V.dist(p, this.e.location); if (this.airborne) { this.hover(p, t); if (d < 3) face(this.e, V.mad(o.location, o.getViewDirection(), 9), 8); } else if (d > 2.6) this.walk(p, d > 8 ? 0.3 : 0.2);
  }
  /** Guests stay a minute, never lose their host, and leave the way they came. */
  keep(t) {
    const o = this.owner, e = this.e; if (!alive(o) || t > this.leaveAt || !isWright(o)) { this.leave(); return false; }
    if (!this.busy && t % 20 === 0 && (o.dimension.id !== e.dimension.id || V.dist(o.location, e.location) > 26)) {
      const g = ground(o.dimension, V.mad(o.location, V.fromYaw(o.getRotation().y), -2), 6, 2) ?? o.location, k = this.cfg.door; if (o.dimension.id === e.dimension.id) door(e.dimension, e.location, { kind: k, ticks: 16, quiet: true });
      door(o.dimension, g, { kind: k, ticks: 26, yaw: o.getRotation().y }); e.teleport(g, { dimension: o.dimension }); this.target = undefined;
    }
    return true;
  }
  move(x, t) {
    const e = this.e, d = V.dist(x.location, e.location); if (t % 8 === 0) this.saw = sight(e.dimension, V.up(e.location, 1.5), chest(x)); face(e, x.location, 16);
    if (this.airborne) {
      const [r, h, w] = this.cfg.orbit; this.angle += w * this.strafe; if (t % 90 === 0 && Math.random() < 0.4) this.strafe *= -1;
      const p = { x: x.location.x + Math.sin(this.angle) * r, y: x.location.y + h, z: x.location.z + Math.cos(this.angle) * r }; if (t % 10 === 0) this.blocked = !free(e.dimension, p, 2);
      // Fliers who fight with their hands come down for it.
      const near_ = this.cfg.ring[0] === 0 && t % 200 < 110; this.hover(near_ ? V.up(V.mad(x.location, V.dirFlat(x.location, e.location), 2), 0.3) : this.blocked ? V.up(V.lerp(p, x.location, 0.6), -h * 0.45) : p, t); return;
    }
    const [lo, hi] = this.cfg.ring; if (d > hi || !this.saw) { this.pursue(true); this.unstick(x); return; } this.pursue(false); this.jam = 0; if (!e.isOnGround) return;
    if (t % 50 === 0 && Math.random() < 0.5) this.strafe *= -1;
    const f = V.dirFlat(e.location, x.location), s = V.right(f), back = d < lo ? -0.16 : 0, v = { x: s.x * 0.1 * this.strafe + f.x * back, y: undefined, z: s.z * 0.1 * this.strafe + f.z * back };
    if (t % 6 === 0) { const q = V.mad(e.location, V.norm({ x: v.x, y: 0, z: v.z }), 1.3); this.blocked = !free(e.dimension, q, 2) || !ground(e.dimension, q, 4, 1); if (this.blocked) this.strafe *= -1; } if (!this.blocked) steer(e, v, 0.5);
  }
  unstick(x) {
    const e = this.e, v = e.getVelocity(); this.jam = Math.hypot(v.x, v.z) < 0.03 && V.flat(x.location, e.location) > 3.5 ? this.jam + 1 : Math.max(0, this.jam - 1); if (this.jam < 30) return; this.jam = 0;
    const d = V.dirFlat(e.location, x.location), up = clamp((x.location.y - e.location.y) * 0.09, 0, 0.5); e.applyImpulse({ x: d.x * 0.55, y: 0.72 + up, z: d.z * 0.55 }); anim(e, "hero.pounce"); burst(e.dimension, "dust", e.location, { count: 6, size: 1.6 });
  }
  interrupt(ticks) { if (this.boss) ticks = Math.round(ticks * 0.5); super.interrupt(ticks); this.locked = false; this.breath = this.stun + 12; if (ticks > 8) anim(this.e, ticks > 30 ? "hero.stagger" : "hero.hurt"); }
  onHurt(ev, info, src) {
    if (this.staged) return false;
    super.onHurt(ev, info, src); if (this.side === "hero" && src?.isValid && src.typeId !== "minecraft:player") ev.damage *= 0.6;
    if (ev.damage > 9 && !this.busy && now() > this.wince) { this.wince = now() + 24; system.run(() => this.e.isValid && !this.falling && !this.busy && anim(this.e, "hero.hurt")); }
    if (this.boss && this.onLow) { const f = (hp(this.e).v - ev.damage) / hp(this.e).max; for (const [i, g] of [[2, 0.66], [3, 0.33]]) if (f < g && this.phase < i && f > 0) { this.phase = i; system.run(() => this.e.isValid && this.onLow?.(i)); } }
    return true;
  }
  fall() { this.gone(); release(this); const e = this.e; if (this.airborne) { this.airborne = false; e.triggerEvent("ajar:touch_down"); } prop(e, "charged", false); anim(e, "hero.defeat", 0); if (this.boss) e.triggerEvent("ajar:boss_off"); shake(e.dimension, e.location, 0.3, 24, 0.4); this.onFall?.(); this.leave(this.boss ? 70 : 44, true); }
  /** No one here dies. Guests go home through their door; the Watch is carried off. */
  leave(wait = 1, beaten = false) {
    const e = this.e, own = this.owner; this.falling = true; if (!beaten) { this.gone(); if (own && alive(own)) tellGuest(own, this.cfg, this.cfg.bye); }
    after(wait, () => { if (!e.isValid) return; const at = { ...e.location }, dim = e.dimension; if (this.cfg.door) { door(dim, V.mad(at, V.fromYaw(e.getRotation().y), -0.7), { kind: this.cfg.door, ticks: 22, yaw: e.getRotation().y }); after(12, () => { if (e.isValid) { glow(dim, V.up(at, 1), COL.white, 2, 8); drop(e.id); e.remove(); } }); } else { depart(this.id, dim, at); after(5, () => { if (e.isValid) { drop(e.id); e.remove(); } }); } });
  }
}
const tellGuest = (p, cfg, line) => { try { p.sendMessage(`${cfg.name}§r§7: ${line}`); } catch { /* left */ } };
/** How the Watch comes and goes: she falls in ringing, the mason drops from a scaffold, the beekeeper steps out of a swarm. */
export function depart(id, dim, at) {
  if (id === "bellwether") { sound(dim, "ajar.fx.bell", at, 2, 0.8); for (let i = 0; i < 6; i++) after(1 + i, () => ring(dim, V.up(at, i * 1.4), COL.lamp, 3 - i * 0.3, 8)); impact(dim, V.up(at, 0.4), COL.lamp, 1.4, null); }
  else if (id === "pell_quarry") { impact(dim, V.up(at, 0.3), COL.dust, 1.6, "ajar.fx.stone"); burst(dim, "dust", at, { count: 20, size: 4 }); }
  else { sound(dim, "ajar.fx.bees", at, 1.6, 1); for (let i = 0; i < 8; i++) after(1 + i, () => burst(dim, "ember", V.up(at, 0.3 + i * 0.25), { color: COL.honey, count: 10, size: 2.2 })); }
}
export function spawnKin(id, dim, at, o = {}) {
  const e = dim.spawnEntity("ajar:" + id, at, { initialRotation: o.yaw ?? 0, initialPersistence: false }); e.addTag("ajar_managed"); const b = adopt(e, true); if (!b) return undefined;
  b.might = o.might ?? 1; b.armor = SPEC[id].armor / (o.tough ?? 1); b.squad = o.squad ?? free_; b.boss = !!o.boss; b.breath = now() + 40; if (o.staged) return b.stage(); if (b.boss) e.triggerEvent("ajar:boss_on"); anim(e, "hero.arrive", 0); b.begin(26); return b;
}
export const guestLimit = () => KNOCK.max + (get("watch").won > 0 ? 1 : 0);
/** Knock: the door opens first, then she steps out of it. */
export function call(p, id, at, yaw) {
  const dim = p.dimension, c = SPEC[id]; door(dim, at, { kind: c.door, yaw: yaw, size: id === "old_ram" ? 1.45 : 1.1, ticks: 46 }); sound(dim, "ajar.fx.punch", at, 0.8, 0.6);
  after(12, () => { if (!alive(p)) return; const b = spawnKin(id, dim, V.mad(at, V.fromYaw(yaw), 0.7), { yaw }); if (!b) return; b.owner = p; b.leaveAt = now() + KNOCK.stay; tellGuest(p, c, c.hail); });
}
export function startKin() {
  for (const id of Object.keys(SPEC)) register("ajar:" + id, (e, fresh) => { if (!fresh && e.hasTag("ajar_managed")) { after(1, () => e.isValid && e.remove()); return undefined; } const b = new Kin(e, id); if (fresh && !e.hasTag("ajar_managed")) anim(e, "hero.arrive", 0); return b; });
}
