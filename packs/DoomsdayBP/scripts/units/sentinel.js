import { world } from "@minecraft/server";
import { COL, HUE, KIND, SENTINEL, SIDE } from "../config.js";
import { get } from "../core/store.js";
import { V, after, alive, chest, clamp, every, foes, free, ground, hostile, hp, hurt, near, nearest, now, rand, reach, segDist, sight, steer, wrap } from "../core/util.js";
import { anim, beam, burst, glow, impact, model, prop, ring, shake, slam, sound, telegraph } from "../core/fx.js";
import { fire } from "../core/projectiles.js";
import { tally } from "../core/debug.js";
import { setRaiser } from "../doom/abilities.js";
import { note } from "../doom/state.js";
import { dooms } from "../doom/suit.js";
import { Unit, claim } from "./base.js";
import { brains, drop, register } from "./registry.js";
import { denied, focus, setSide, sovereign } from "./command.js";

const A = SENTINEL.attack;
export const sentinels = () => [...brains.values()].filter((b) => b.kind === "sentinel" && b.e.isValid && !b.falling);
export const activeOurs = () => sentinels().filter((b) => b.allegiance === 0 && !b.dormant);
const EYE = 7.9, PALM = 5.2;

class Sentinel extends Unit {
  constructor(e) {
    super(e, "neutral");
    this.kind = "sentinel"; this.armor = SENTINEL.damageTaken; this.stride = 0; this.stuck = 0; this.index = 0;
    this.read();
  }
  read() { const e = this.e; this.variant = Number(e.getProperty("doom:variant") ?? 0); this.set(Number(e.getProperty("doom:allegiance") ?? 0), e.getProperty("doom:dormant") === true); }
  /** Property writes land at the end of the tick, so the brain keeps the truth and never reads back what it just wrote. */
  set(allegiance = this.allegiance, dormant = this.dormant) {
    const e = this.e;
    this.allegiance = allegiance; this.dormant = dormant; prop(e, "allegiance", allegiance); prop(e, "dormant", dormant);
    const side = this.dormant || this.allegiance === 2 ? undefined : this.allegiance === 1 ? SIDE.rogue : SIDE.doom;
    setSide(e, side); this.side = side === SIDE.doom ? "doom" : side ? "rogue" : "neutral";
  }
  get power() { return SENTINEL.power[this.variant]; }
  eye() { const f = V.fromYaw(this.e.getRotation().y); return V.mad(V.up(this.e.location, EYE), f, 0.95); }
  palm() { const f = V.fromYaw(this.e.getRotation().y); return V.mad(V.mad(V.up(this.e.location, PALM), V.right(f), 1.5), f, 2.6); }

  tick(t) {
    const e = this.e;
    if (this.falling || this.dormant) return;
    if (this.stunned) { if (t % 10 === 0) burst(e.dimension, "crackle", V.up(e.location, 6), { color: COL.tech, count: 4, size: 2 }); return; }
    const g = this.allegiance === 0 ? get("sentinels") : { order: "attack" }, p = this.allegiance === 0 ? sovereign() : undefined;
    if (t % 6 === 0) this.target = this.side === "neutral" ? undefined : this.choose(g, p);
    if (this.busy) { if (this.target && !this.locked) this.turn(this.target.location, 2.6); return; }
    if (this.target) { if (this.attack()) return; }
    this.travel(g, p, t);
  }
  choose(g, p) {
    const id = focus.sentinels, f = this.allegiance === 0 && id ? world.getEntity(id) : undefined;
    if (f && this.valid(f, 80)) return f;
    const home = g.anchor ?? (g.order === "follow" ? p?.location : undefined) ?? this.e.location;
    if (this.target && this.valid(this.target, 46) && hostile(this.side, this.target) && V.dist(this.target.location, home) < 44) return this.target;
    const l = foes(this.e.dimension, home, g.order === "hold" ? 22 : g.order === "attack" ? 44 : 30, this.side);
    // Spread fire: prefer a foe no other Sentinel is already on.
    const taken = new Set(sentinels().filter((s) => s !== this && s.target).map((s) => s.target.id));
    return l.map((x) => ({ x, s: V.dist(x.location, this.e.location) + (taken.has(x.id) ? 14 : 0) - (hp(x).max > 150 ? 6 : 0) })).sort((a, b) => a.s - b.s)[0]?.x;
  }
  turn(to, max) {
    const cur = this.e.getRotation().y, d = wrap(V.yaw(V.sub(to, this.e.location)) - cur);
    this.e.setRotation({ x: 0, y: wrap(cur + clamp(d, -max, max)) });
    return Math.abs(d);
  }
  travel(g, p, t) {
    const e = this.e;
    let to, stop = 2;
    if (g.order === "return" && this.allegiance === 0) { this.sleep(); return; }
    if (this.target && g.order !== "hold") { to = this.target.location; stop = this.variant === 1 ? 12 : 7; }
    else if (g.anchor && g.order !== "follow") { const a = this.index * 2.1; to = V.add(g.anchor, { x: Math.sin(a) * 6 * Math.min(1, this.index), y: 0, z: Math.cos(a) * 6 * Math.min(1, this.index) }); }
    else if (p) {
      if (p.dimension.id !== e.dimension.id || V.dist(p.location, e.location) > 60) { this.arrive(p); return; }
      const f = V.fromYaw(p.getRotation().y), s = [[-12, 1], [12, 1], [9, -15]][this.index % 3]; // well clear of a third-person camera
      if (!this.spot || V.flat(this.spot, p.location) > 19 || V.flat(this.spot, p.location) < 7) this.spot = V.mad(V.mad(p.location, V.right(f), s[0]), f, s[1]);
      to = this.spot; stop = 3;
    }
    if (this.allegiance !== 0 && this.target) { to = this.target.location; stop = 6; }
    const d = to ? V.flat(to, e.location) : 0;
    if (!to || d < stop) { if (this.target) this.turn(this.target.location, 3); this.stuck = 0; if (e.isOnGround) steer(e, { x: 0, y: undefined, z: 0 }, 0.4); return; }
    const off = this.turn(to, 4.2), sp = SENTINEL.speed[this.variant] * (off > 50 ? 0.25 : 1) * (d > 22 ? 1.8 : 1), f = V.fromYaw(e.getRotation().y);
    if (!e.isOnGround) return;
    steer(e, { x: f.x * sp, y: undefined, z: f.z * sp }, 1);
    const v = e.getVelocity(), real = Math.hypot(v.x, v.z) / 0.546; // velocity is read after ground friction
    this.stuck = real < sp * 0.25 && off < 40 ? this.stuck + 1 : Math.max(0, this.stuck - 2);
    if (this.stuck > 24) this.leap(f);
    this.stride += real * (this.lod || 1);
    if (this.stride > 2.9) {
      this.stride = 0;
      const foot = V.mad(e.location, V.right(f), (this.left = !this.left) ? -1 : 1);
      sound(e.dimension, "doom.sentinel.step", foot, 1.5, rand(0.92, 1.05)); shake(e.dimension, foot, 0.32, 20, 0.2); burst(e.dimension, "dust", foot, { count: 8, size: 2.2 });
      if (t % 3 === 0) sound(e.dimension, "doom.sentinel.servo", e.location, 0.4, rand(0.8, 1.1));
    }
  }
  /** Boot thrusters clear walls a nine-block machine cannot path around. */
  leap(f) {
    tally("sentinel.leap");
    this.stuck = 0;
    const k = this.begin(30);
    sound(this.e.dimension, "doom.doom.repulse", this.e.location, 1.2, 0.6);
    burst(this.e.dimension, "smoke", this.e.location, { count: 14, size: 2.4 });
    this.e.applyImpulse({ x: f.x * 0.35, y: 1.15, z: f.z * 0.35 });
    for (let i = 3; i < 20; i += 2) this.step(k, i, () => { this.e.applyImpulse({ x: f.x * 0.12, y: 0.02, z: f.z * 0.12 }); burst(this.e.dimension, "trail", this.e.location, { color: COL.ember, count: 3, size: 2.5 }); });
    this.step(k, 26, () => { slam(this.e.dimension, this.e.location, COL.steel, 4); sound(this.e.dimension, "doom.sentinel.stomp", this.e.location, 1); });
  }
  arrive(p) {
    const f = V.fromYaw(p.getRotation().y);
    for (const a of [150, 210, 180, 90, 270, 0]) {
      const g = ground(p.dimension, V.mad(p.location, V.fromYaw(p.getRotation().y + a), 9), 20, 6);
      if (g && free(p.dimension, g, 9)) { this.e.teleport(g, { dimension: p.dimension, facingLocation: V.mad(g, f, 4) }); this.spot = undefined; slam(p.dimension, g, COL.steel, 5); sound(p.dimension, "doom.sentinel.stomp", g, 1.4); return; }
    }
  }
  attack() {
    const x = this.target, d = V.flat(x.location, this.e.location), dy = x.location.y - this.e.location.y, see = sight(this.e.dimension, this.eye(), chest(x));
    const can = (n) => this.ready(n) && d >= A[n].min && d <= A[n].max;
    if (can("roar") && x.typeId.startsWith("doom:") && claim(x, this, 30, false)) return this.roar();
    if (dy < 7 && can("sweep") && foes(this.e.dimension, this.e.location, 9, this.side).length > (this.ready("stomp") ? 1 : 0) && claim(x, this, 40, true)) return this.sweep();
    if (dy < 7 && can("stomp") && x.isOnGround !== false && Math.random() < 0.5 && claim(x, this, 40, true)) return this.stomp();
    if (dy < 9 && can("smash") && this.variant !== 1 && claim(x, this, 40, true)) return this.smash(x);
    if (see && can("eyebeam") && claim(x, this, 50, true)) return this.eyebeam(x);
    if (see && can("blast") && claim(x, this, 36, false)) return this.blast(x);
    return false;
  }
  windup(name, ticks, heavy) { tally("sentinel." + name); this.rest(name, A[name].cooldown); const k = this.begin(ticks); prop(this.e, "charged", true); this.heavyUntil = heavy ? now() + A[name].windup : 0; this.step(k, A[name].windup, () => prop(this.e, "charged", false)); return k; }
  blast(x) {
    const k = this.windup("blast", 40, false), dim = this.e.dimension, a = A.blast;
    anim(this.e, "sentinel.blast"); sound(dim, "doom.sentinel.charge", this.e.location, 1.2);
    for (let i = 4; i < 20; i += 4) this.step(k, i, () => { glow(dim, this.palm(), COL.ember, 0.6 + i * 0.07, 5, true); burst(dim, "implode", this.palm(), { color: COL.ember, count: 5, size: 1.4 }); });
    let g;
    this.step(k, 6, () => { if (alive(x)) { g = ground(dim, V.add(x.location, V.mul(x.getVelocity(), 8)), 20, 2) ?? x.location; telegraph(dim, g, a.radius, 24, this.side === "doom" ? HUE.doom : HUE.danger); } });
    this.step(k, a.windup, () => {
      const from = this.palm(), to = g && (x.isOnGround ?? true) ? V.up(g, 0.6) : alive(x) ? chest(x) : V.mad(from, V.fromYaw(this.e.getRotation().y), 20);
      sound(dim, "doom.sentinel.blast", from, 1.4); glow(dim, from, COL.ember, 3, 6); shake(dim, from, 0.4, 24, 0.25);
      for (let i = 0; i < (this.variant === 2 ? 2 : 1); i++) after(1 + i * 6, () => this.e.isValid && fire(this.e, "plasma", from, V.mul(V.norm(V.sub(to, from)), 1.7), { side: this.side, damage: a.damage * this.power, splash: a.radius, heavy: true, color: COL.ember, life: 50, trail: 2.4, push: 1.2, lift: 0.4 }));
      this.e.applyImpulse(V.mul(V.fromYaw(this.e.getRotation().y), -0.12));
    });
    return true;
  }
  eyebeam(x) {
    const k = this.windup("eyebeam", 56, true), dim = this.e.dimension, a = A.eyebeam;
    anim(this.e, "sentinel.eyebeam"); sound(dim, "doom.sentinel.charge", this.e.location, 1, 1.3);
    const warn = this.hold(beam(dim, this.side === "doom" ? HUE.doom : HUE.danger, 0.1));
    const start = { ...x.location }, side = V.mul(V.right(V.dirFlat(this.e.location, start)), Math.random() < 0.5 ? 1 : -1);
    const at = (s) => { const q = V.mad(start, side, s), e0 = this.eye(), dir = V.norm(V.sub(V.up(q, 0.6), e0)); return { e0, end: V.mad(e0, dir, reach(dim, e0, dir, a.max + 6)) }; };
    for (let i = 1; i < a.windup; i++) this.step(k, i, () => { const r = at(-5); warn.aim(r.e0, r.end); this.locked = true; });
    let hot;
    this.step(k, a.windup, () => { warn.end(); hot = this.hold(beam(dim, this.side === "doom" ? HUE.doom : HUE.danger, 0.75)); sound(dim, "doom.hero.optic", this.e.location, 1.4, 0.7); });
    for (let i = 1; i <= 24; i++) this.step(k, a.windup + i, () => {
      const r = at(-5 + i * 0.42); hot?.aim(r.e0, r.end); this.turn(r.end, 4);
      if (i % 2) { burst(dim, "spark", r.end, { color: COL.danger, count: 6 }); burst(dim, "smoke", r.end, { count: 2 }); }
      if (i % 5 === 0) for (const f of near(dim, r.end, a.width + 26, (y) => hostile(this.side, y) && segDist(chest(y), r.e0, r.end) < a.width + 0.5)) hurt(f, a.damage * this.power * 1.4, this.e, { push: 0.6, lift: 0.2, heavy: true, kind: "beam" });
    });
    this.step(k, a.windup + 26, () => { this.locked = false; this.letGo(); });
    return true;
  }
  stomp() {
    const k = this.windup("stomp", 48, true), dim = this.e.dimension, a = A.stomp, c = { ...this.e.location };
    anim(this.e, "sentinel.stomp"); this.locked = true; sound(dim, "doom.sentinel.servo", c, 1.2, 0.6);
    this.hold(telegraph(dim, c, a.radius, a.windup + 1, this.side === "doom" ? HUE.doom : HUE.danger));
    this.step(k, a.windup, () => {
      slam(dim, c, COL.steel, a.radius); sound(dim, "doom.sentinel.stomp", c, 1.8);
      for (const f of foes(dim, c, a.radius + 0.5, this.side)) if (f.location.y - c.y < 2.4) hurt(f, a.damage * this.power * clamp(1.2 - V.flat(f.location, c) / (a.radius * 1.6), 0.5, 1), this.e, { from: c, push: 1.8, lift: 0.7, heavy: true, kind: "stomp" });
    });
    this.step(k, 40, () => { this.locked = false; });
    return true;
  }
  /** A backhand through everything in front of it. */
  sweep() {
    const k = this.windup("sweep", 46, true), dim = this.e.dimension, a = A.sweep, c = { ...this.e.location }, f = V.fromYaw(this.e.getRotation().y), r = V.right(f), col = this.side === "doom" ? HUE.doom : HUE.danger;
    anim(this.e, "sentinel.sweep"); this.locked = true; sound(dim, "doom.sentinel.servo", c, 1.3, 0.7);
    for (const q of [-4.6, 0, 4.6]) this.hold(telegraph(dim, V.mad(V.mad(c, f, 5 - Math.abs(q) * 0.35), r, q), 2.6, a.windup + 1, col));
    this.step(k, a.windup, () => {
      sound(dim, "doom.hero.whoosh", c, 2, 0.45); sound(dim, "doom.sentinel.stomp", c, 1, 1.4); shake(dim, c, 0.5, 26, 0.3);
      for (let i = 0; i < 7; i++) { const g = -1.1 + i * 0.37; burst(dim, "dust", V.add(V.mad(V.mad(c, f, Math.cos(g) * 7), r, Math.sin(g) * 7), { x: 0, y: 0.4, z: 0 }), { count: 5, size: 2.2 }); }
      for (const y of foes(dim, c, a.radius, this.side)) { const d = V.dirFlat(c, y.location); if (V.dot(d, f) > 0.1 && y.location.y - c.y < 4.5) hurt(y, a.damage * this.power, this.e, { from: V.mad(c, r, -5), push: 2.8, lift: 0.6, heavy: true, kind: "sweep" }); }
    });
    this.step(k, 42, () => { this.locked = false; });
    return true;
  }
  /** First contact: a machine the size of a house announces itself. */
  roar() {
    const k = this.windup("roar", 48, false), dim = this.e.dimension, a = A.roar;
    anim(this.e, "sentinel.roar");
    this.step(k, a.windup, () => {
      const c = this.e.location; sound(dim, "doom.sentinel.roar", c, 2.4, rand(0.92, 1.04)); shake(dim, c, 0.7, 44, 0.9);
      for (let i = 0; i < 3; i++) this.step(k, 1 + i * 5, () => ring(dim, V.up(c, 0.3), this.allegiance === 1 ? COL.ember : COL.doom, a.radius, 12, true));
      for (const y of foes(dim, c, a.radius, this.side)) { hurt(y, a.damage, this.e, { from: c, push: 1.5, lift: 0.3, kind: "roar" }); brains.get(y.id)?.interrupt?.(16); }
    });
    return true;
  }
  smash(x) {
    const k = this.windup("smash", 46, true), dim = this.e.dimension, a = A.smash;
    anim(this.e, "sentinel.smash"); sound(dim, "doom.sentinel.servo", this.e.location, 1, 0.8);
    let c;
    this.step(k, 4, () => { const f = V.dirFlat(this.e.location, x.location); c = V.mad(this.e.location, f, clamp(V.flat(x.location, this.e.location), 3.5, 7)); c = ground(dim, c, 8, 3) ?? c; this.locked = true; this.turn(c, 180); this.hold(telegraph(dim, c, a.radius, a.windup - 3, this.side === "doom" ? HUE.doom : HUE.danger)); });
    this.step(k, a.windup, () => { slam(dim, c, COL.steel, a.radius + 0.5); sound(dim, "doom.sentinel.stomp", c, 1.3, 1.25); for (const f of foes(dim, c, a.radius + 0.4, this.side)) hurt(f, a.damage * this.power, this.e, { from: this.e.location, push: 1.4, lift: 0.5, heavy: true, kind: "smash" }); });
    this.step(k, 40, () => { this.locked = false; });
    return true;
  }
  interrupt(ticks, strong) { if (!strong && ticks < 30) return; super.interrupt(ticks); this.locked = false; anim(this.e, "sentinel.hit"); }
  nullify(t) { this.interrupt(t, true); prop(this.e, "dormant", true); after(t, () => { if (this.e.isValid && !this.falling && !this.dormant) prop(this.e, "dormant", false); }); return true; }
  onHurt(ev, info, src) {
    if (this.dormant) return false;
    super.onHurt(ev, info, src);
    const t = now();
    if (ev.damage > 14 && t > (this.flinch ?? 0) && !this.busy) { this.flinch = t + 60; after(1, () => this.e.isValid && !this.falling && !this.busy && anim(this.e, "sentinel.hit")); }
    return true;
  }
  wake(rise = false) {
    const e = this.e, dim = e.dimension;
    this.set(this.allegiance, false);
    const k = this.begin(rise ? 70 : 34);
    sound(dim, "doom.sentinel.wake", e.location, 1.6);
    if (rise) { anim(e, "sentinel.rise", 0); for (let i = 0; i < 9; i++) this.step(k, 2 + i * 6, () => { burst(dim, "dust", e.location, { count: 12, size: 5 }); burst(dim, "shard", V.up(e.location, 0.4), { color: COL.steel, count: 8, size: 5 }); shake(dim, e.location, 0.35, 26, 0.3); }); }
    this.step(k, rise ? 56 : 14, () => { const c = this.allegiance === 1 ? COL.ember : COL.doom; glow(dim, this.eye(), c, 3, 14, true); sound(dim, "doom.sentinel.servo", e.location, 1, 0.7); });
  }
  sleep() { this.interrupt(1, true); this.stun = 0; this.set(this.allegiance, true); sound(this.e.dimension, "doom.sentinel.servo", this.e.location, 1, 0.5); }
  align(a) { this.target = undefined; this.spot = undefined; this.set(a); if (!this.dormant) glow(this.e.dimension, this.eye(), a === 1 ? COL.ember : a === 0 ? COL.doom : COL.steel, 2.6, 12, true); }
  fall() {
    this.gone();
    const e = this.e, dim = e.dimension;
    prop(e, "charged", false); anim(e, "sentinel.destroy", 0); sound(dim, "doom.sentinel.destroy", e.location, 1.8);
    for (const [t, h] of [[4, 6], [16, 4.5], [30, 7], [46, 3]]) after(t, () => e.isValid && impact(dim, V.add(e.location, { x: rand(-1, 1), y: h, z: rand(-1, 1) }), COL.ember, 1.2));
    after(72, () => { if (!e.isValid) return; slam(dim, e.location, COL.ember, 6); impact(dim, V.up(e.location, 1), COL.ember, 2.4); burst(dim, "smoke", e.location, { count: 20, size: 3 }); prop(e, "dormant", true); });
    after(104, () => { if (e.isValid) { burst(dim, "smoke", e.location, { count: 16, size: 2.6 }); drop(e.id); e.remove(); } });
    this.onFall?.();
  }
}
function renumber() { activeOurs().forEach((b, i) => { b.index = i; }); }
export function spawnSentinel(dim, at, o = {}) {
  const e = dim.spawnEntity("doom:sentinel", at, { initialRotation: o.yaw ?? 0, initialPersistence: true });
  if (o.dormant) e.addTag("doom_keep");
  e.triggerEvent("doom:become_" + SENTINEL.variant[o.variant ?? 0]);
  e.setProperty("doom:variant", o.variant ?? 0); e.setProperty("doom:allegiance", o.allegiance ?? 0); e.setProperty("doom:dormant", !!o.dormant);
  after(1, () => { if (e.isValid) { const b = brains.get(e.id); b?.read(); if (!o.dormant) b?.wake(!!o.rise); } });
  after(3, renumber);
  return e;
}
let rising = 0; // called but not yet out of the ground
/** @returns {string|undefined} refusal */
export function raise(p, variant = 1) {
  const no = denied(p);
  if (no) return no;
  const room = SENTINEL.max - activeOurs().length - rising;
  if (room <= 0) return `${SENTINEL.max} Sentinels already serve`;
  const dim = p.dimension, asleep = sentinels().filter((b) => b.dormant && b.allegiance !== 1 && b.e.dimension.id === dim.id && V.dist(b.e.location, p.location) < 44).sort((a, b) => V.dist(a.e.location, p.location) - V.dist(b.e.location, p.location)).slice(0, room);
  if (asleep.length) {
    // The field wakes: every dormant machine in reach answers at once.
    asleep.forEach((b, i) => after(30 + i * 9, () => { if (!b.e.isValid) return; b.set(0); b.wake(false); renumber(); }));
  } else {
    let at;
    for (const [d, a] of [[8, 0], [9, 35], [9, -35], [10, 70], [10, -70], [9, 180]]) { const g = ground(dim, V.mad(p.location, V.fromYaw(p.getRotation().y + a), d), 6, 3); if (g && free(dim, g, 9) && free(dim, V.add(g, { x: 1.4, y: 0, z: 1.4 }), 9) && free(dim, V.add(g, { x: -1.4, y: 0, z: -1.4 }), 9)) { at = g; break; } }
    if (!at) return "The earth has no room: find open sky";
    model(dim, V.up(at, 0.1), KIND.sigil, { hue: HUE.doom, radius: 4.5, ticks: 90, critical: true });
    rising++;
    after(24, () => { rising--; spawnSentinel(dim, at, { variant, allegiance: 0, yaw: p.isValid ? p.getRotation().y : 0, rise: true }); });
  }
  const s = get("sentinels"); if (s.order === "return") s.order = "follow";
  sound(dim, "doom.doom.raise", p.location, 1.4);
  for (let i = 0; i < 6; i++) after(6 + i * 7, () => p.isValid && ring(dim, V.up(p.location, 0.1), COL.doom, 3 + i * 1.4, 12));
  return undefined;
}
export function alignAll(p, a) {
  const no = denied(p);
  if (no) { note(p, "§c" + no); return false; }
  for (const b of sentinels()) if (b.dormant || b.allegiance !== a) b.align(a);
  renumber();
  note(p, `§7Sentinel allegiance: ${["§aDoom", "§6Hostile", "§fNeutral"][a]}`);
  return true;
}
export function startSentinels() {
  register("doom:sentinel", (e, fresh) => { const b = new Sentinel(e); after(3, renumber); if (fresh) after(4, () => { if (e.isValid && b.dormant && !e.hasTag("doom_keep")) b.set(2); }); return b; });
  setRaiser((p) => raise(p, 1));
  every(200, () => { renumber(); return true; });
  // The interact component fires this event for touch, controller and mouse alike; the Doom standing closest is the one who touched it.
  world.afterEvents.dataDrivenEntityTrigger.subscribe(({ entity: e }) => {
    const b = brains.get(e.id), p = /** @type {any} */ (nearest(dooms().filter((d) => d.dimension.id === e.dimension.id && V.dist(d.location, e.location) < 12), e.location));
    if (b?.kind === "sentinel" && p && (b.dormant || b.allegiance === 2)) activate(p, b);
  }, { entityTypes: ["doom:sentinel"], eventTypes: ["doom:touched"] });
}
/** The on-screen "Activate Sentinel" button (entities/sentinel.json) lands here. */
function activate(p, b) {
  const no = denied(p) ?? (activeOurs().length >= SENTINEL.max ? "Too many Sentinels are awake" : undefined);
  if (no) { if (no !== "Too fast") note(p, "§c" + no); return; }
  b.set(0); b.wake(false); renumber(); note(p, "§aSentinel online. It is yours.");
}
export { renumber };
