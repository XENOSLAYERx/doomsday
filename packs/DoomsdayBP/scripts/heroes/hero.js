import { system } from "@minecraft/server";
import { ALLY_VS_HERO, COL, HUE, KIND, SIDE } from "../config.js";
import { V, after, alive, chest, clamp, face, foes, free, ground, hostile, hp, near, nearest, now, rand, report, sight, steer } from "../core/util.js";
import { anim, bolt, burst, glow, impact, model, prop, ring, shake, sound } from "../core/fx.js";
import { incoming } from "../core/projectiles.js";
import { tally } from "../core/debug.js";
import { Unit, claim, release } from "../units/base.js";
import { adopt, brains, drop, register } from "../units/registry.js";
import { setSide } from "../units/command.js";
import { MOVES } from "./moves.js";

/**
 * style: melee | ranged | flyer. prefer: which of Doom's forces this hero goes for first.
 * Labels describe what the film (or its reported coverage) supports; see docs/REFERENCE_LOG.md.
 */
export const ROSTER = {
  steve_rogers: { name: "Steve Rogers", style: "melee", prefer: "doom", moves: ["worthy_storm", "together", "rally", "hammerfall", "shield_rush", "mjolnir_throw", "steve_combo"], armor: 0.85, enter: "storm", label: "Movie-confirmed", exit: "Regroup. We hold together." },
  thor: { name: "Thor", style: "melee", prefer: "doom", moves: ["odin_nova", "godstorm", "stormcall", "skyfall", "cleave", "chain_lightning", "thor_combo"], armor: 0.8, enter: "storm", label: "Movie-confirmed", exit: "The storm is not done with you, Doom." },
  cyclops: { name: "Cyclops", style: "ranged", ring: [9, 20], prefer: "any", moves: ["visor_burst", "ricochet", "tactics", "optic_sweep", "optic_barrage", "optic_shot"], armor: 1, enter: "walk", label: "Movie-confirmed", exit: "Fall back. Covering fire." },
  magneto: { name: "Magneto", style: "flyer", orbit: [13, 5, 0.012], prefer: "machine", moves: ["iron_grip", "crush_machine", "iron_rain", "iron_wall", "scrap_volley"], armor: 0.85, enter: "magnet", label: "Movie-confirmed", exit: "You are only a man in a metal mask." },
  reed_richards: { name: "Reed Richards", style: "ranged", ring: [5, 12], prefer: "doom", moves: ["analyse", "whip_sweep", "elastic_snare", "stretch_punch"], armor: 0.9, enter: "walk", label: "Movie-confirmed", exit: "I have what I need, Victor." },
  sue_storm: { name: "Sue Storm", style: "ranged", ring: [8, 17], prefer: "doom", moves: ["shield_ally", "suffocate", "vanish", "force_spikes"], armor: 0.95, enter: "force", label: "Movie-confirmed", exit: "This is not over." },
  johnny_storm: { name: "Johnny Storm", style: "flyer", orbit: [11, 6, 0.032], prefer: "any", moves: ["pressure_cooker", "nova", "fire_lane", "fire_dive", "fireballs"], armor: 1, enter: "fire", label: "Movie-confirmed", exit: "Flame off. For now." },
  ben_grimm: { name: "Ben Grimm", style: "melee", prefer: "machine", moves: ["fastball", "ground_slam", "charge", "boulder", "clobber_combo"], armor: 0.7, enter: "drop", label: "Movie-confirmed", exit: "Aw, nuts." },
  gambit: { name: "Gambit", style: "ranged", ring: [6, 15], prefer: "any", moves: ["charged_scrap", "ace", "staff_vault", "staff_combo", "card_fan"], armor: 1, enter: "card", label: "Movie-confirmed", exit: "Gambit knows when to fold." },
  shuri: { name: "Shuri", style: "melee", prefer: "witch", moves: ["kinetic_burst", "launch_pad", "pounce", "claws"], armor: 0.85, enter: "drop", label: "Movie-confirmed", exit: "Wakanda will be back." },
  // Original characters made for this add-on.
  quellan: { name: "Quellan", style: "melee", prefer: "doom", moves: ["harbour_light", "the_breaking", "prism", "resonance", "glassfall", "shatterstep", "still_palm"], armor: 0.75, enter: "glass", breaks: true, label: "Original character", exit: "Quiet. At last, quiet." },
  brasswick: { name: "Brasswick", style: "ranged", ring: [7, 16], prefer: "any", moves: ["bring_them_home", "lamp_sweep", "foghorn", "breakwater", "wreck_light"], armor: 0.8, enter: "lamp", label: "Original character", exit: "Lamp's low. I'll trim it and return." },
  saffra_wren: { name: "Saffra Wren", style: "flyer", orbit: [10, 6, 0.03], prefer: "any", moves: ["lantern_kite", "kite_dive", "crosswind", "updraft", "ring_toss"], armor: 1, enter: "wind", label: "Original character", exit: "Message delivered!" },
};
const PREFER = { doom: (y) => y.typeId === "minecraft:player", machine: (y) => y.typeId === "doom:sentinel", witch: (y) => y.typeId.includes("haazareth") };
export const heroes = () => [...brains.values()].filter((b) => b.kind === "hero" && b.e.isValid && !b.falling && !b.staged);
/** @type {{focus: any, focusUntil: number, onCombo?: (n: string) => void, bark?: (key: string, h: any, chance?: number) => void}} */
const free_ = { focus: undefined, focusUntil: 0 };

export class Hero extends Unit {
  constructor(e, id) {
    super(e, "hero");
    this.kind = "hero"; this.id = id; this.cfg = ROSTER[id]; this.armor = this.cfg.armor; this.phase = 1; this.boss = false; this.might = 1;
    this.squad = free_; this.stored = 0; /** @type {number|undefined} */ this.base = undefined; this.mode = "assault"; this.flyer = this.cfg.style === "flyer"; this.angle = rand(0, 6.28); this.strafe = Math.random() < 0.5 ? -1 : 1;
    this.airborne = e.getProperty("doom:airborne") === true; this.armed = e.getProperty("doom:armed") !== false; this.chase = false; this.grounded = 0; this.away = 0; this.shielded = false; this.back = false; this.lifted = false; this.managed = false; this.breath = now() + 40;
    /** @type {any} */ this.goal = undefined; this.staged = false; this.warned = false;
    /** @type {any} */ this.mark = undefined; /** @type {any} */ this.flight = undefined; /** @type {any} */ this.follow = undefined; /** @type {any} */ this.gaze = undefined;
    /** @type {((phase: number) => void) | undefined} */ this.onLow = undefined;
    setSide(e, SIDE.hero);
    if (this.flyer && !this.airborne) this.fly(true);
    prop(e, "charged", false); if (id === "steve_rogers") this.arm(true);
  }
  isFoe(y) { return hostile("hero", y); }
  // ---- staging: during an arrival a hero belongs to no side, cannot be hurt, and only walks, flies or leaps where the scene says
  stage() { this.staged = true; this.target = undefined; setSide(this.e, undefined); return this; }
  unstage() { if (!this.staged) return; this.staged = false; this.mark = this.follow = this.gaze = this.flight = undefined; setSide(this.e, SIDE.hero); this.breath = now() + 20; }
  leapTo(to, ticks, height, act = "hero.pounce") { this.flight = { from: { ...this.e.location }, to, ticks, h: height, n: 0 }; anim(this.e, act); }
  perform() {
    const e = this.e, f = this.flight, zero = { x: 0, y: this.airborne ? 0 : undefined, z: 0 };
    if (f) { const s = ++f.n / f.ticks; steer(e, V.sub(V.up(V.lerp(f.from, f.to, s), Math.sin(s * Math.PI) * f.h), e.location), 0.95); face(e, f.to, 40); if (s >= 1) { this.flight = undefined; e.clearVelocity(); } return; }
    if (this.follow) { const d = V.sub(this.follow(), e.location), l = V.len(d); steer(e, V.mul(V.norm(d), Math.min(1.6, l * 0.5)), 0.7); if (this.gaze) face(e, this.gaze(), 14); if (this.id === "johnny_storm") burst(e.dimension, "trail", V.up(e.location, 0.8), { color: COL.ember, count: 3, size: 1.8 }); return; }
    const m = this.mark, d = m ? V.flat(m, e.location) : 0;
    if (m && this.airborne) { this.hover(V.up(m, 2.6), now()); if (this.gaze) face(e, this.gaze(), 14); return; }
    if (m && d > 0.4) { const v = V.dirFlat(e.location, m), sp = Math.min(0.19, d * 0.3); face(e, m, 30); steer(e, { x: v.x * sp, y: undefined, z: v.z * sp }, 0.7); return; }
    if (e.isOnGround || this.airborne) steer(e, zero, 0.6);
    if (this.gaze) face(e, this.gaze(), 14);
  }
  team() { return heroes().filter((b) => b.e.dimension.id === this.e.dimension.id && V.dist(b.e.location, this.e.location) < 48); }
  friend(id, r) { return heroes().find((b) => b.id === id && b !== this && !b.stunned && b.e.dimension.id === this.e.dimension.id && V.dist(b.e.location, this.e.location) < r); }
  machine(r) { return nearest(near(this.e.dimension, this.e.location, r, (y) => y.typeId === "doom:sentinel" && this.isFoe(y)), this.e.location); }
  arm(on) { this.armed = on; prop(this.e, "armed", on); }
  fly(on) { if (on === this.airborne) return; this.airborne = on; this.chase = false; this.e.triggerEvent(on ? "doom:take_off" : "doom:touch_down"); }
  pursue(on) { if (on === this.chase || this.airborne) return; this.chase = on; this.e.triggerEvent(on ? "doom:chase_on" : "doom:chase_off"); }
  quiet(on) { if (on === !!this.hush) return; this.hush = on; this.e.triggerEvent(on ? "doom:quiet_on" : "doom:quiet_off"); }

  tick(t) {
    const e = this.e;
    if (this.falling) return;
    if (this.staged) return this.perform();
    if (this.airborne && t < this.grounded) this.fly(false);
    if ((this.flyer || this.lifted) && !this.airborne && t >= this.grounded && !this.stunned) this.fly(true);
    if (this.stunned) { this.pursue(false); if (this.airborne) steer(e, { x: 0, y: 0, z: 0 }, 0.4); return; }
    if (this.goal) return this.pursueGoal(t);
    if (t % 5 === Math.floor(this.seed * 5)) this.target = this.choose();
    const x = this.target;
    if (!x) { this.pursue(false); if (this.airborne) this.hover(e.location, t); return; }
    if (!this.busy) { if (t > this.breath && t % 2 === 0) this.decide(x, t); this.dodge(t); }
    if (this.busy) { this.pursue(false); if (this.airborne) steer(e, { x: 0, y: 0, z: 0 }, 0.15); if (alive(x) && !this.locked) face(e, x.location, 12); return; }
    this.move(x, t);
  }
  choose() {
    const e = this.e, sq = this.squad;
    const f = sq.focus && now() < sq.focusUntil ? foes(e.dimension, e.location, 44, "hero").find((y) => y.id === sq.focus) : undefined;
    if (f) return f;
    if (this.target && this.valid(this.target, 50) && this.isFoe(this.target) && Math.random() < (this.airborne ? 0.9 : 0.6)) return this.target;
    const l = foes(e.dimension, e.location, 48, "hero"), like = l.filter((y) => V.dist(y.location, e.location) < 26 && PREFER[this.cfg.prefer]?.(y));
    // The stable API cannot read or set the engine's AI target, so ground heroes and entities/<hero>.json apply this same rule:
    // nearest preferred foe within 26 blocks, else nearest foe.
    return nearest(like.length ? like : l, e.location);
  }
  decide(x, t) {
    const d = V.dist(x.location, this.e.location) - (x.typeId === "doom:sentinel" ? 1.4 : 0);
    let see;
    for (const n of this.cfg.moves) {
      const m = MOVES[n];
      if (!this.ready(n) || d < m.range[0] || d > m.range[1] || (m.when && !m.when(this, x))) continue;
      if (m.sight && !(see ??= sight(this.e.dimension, V.up(this.e.location, 1.6), chest(x)))) continue;
      if (!m.heavy && Math.random() < 0.25) continue;
      if (!claim(x, this, m.combo ? 70 : 50, !!m.heavy && !m.combo)) { if (m.heavy) continue; return; }
      face(this.e, x.location);
      this.heavyUntil = m.heavy ? t + 26 : 0;
      this.rest(n, m.cd);
      tally(`${this.id}.${n}`);
      try { m.go(this, x); } catch (err) { report("move " + n, err); this.interrupt(5); }
      if (m.combo) { this.squad.onCombo?.(m.combo); for (const b of this.team()) if (b !== this && !b.busy) b.breath = Math.max(b.breath, t + 34); } // the others make room
      if (m.heavy) this.squad.bark?.("go", this, 0.35);
      this.breath = this.until + rand(7, 18) / (this.phase > 1 ? 1.4 : 1); // every attack is followed by an opening
      return;
    }
  }
  move(x, t) {
    const e = this.e, d = V.dist(x.location, e.location), see = t % 8 ? this.saw : (this.saw = sight(e.dimension, V.up(e.location, 1.5), chest(x)));
    face(e, x.location, 16);
    if (this.airborne) {
      const [r, h, w] = this.cfg.orbit ?? [7, 4, 0.016];
      this.angle += w * this.strafe;
      if (t % 90 === 0 && Math.random() < 0.4) this.strafe *= -1;
      const p = { x: x.location.x + Math.sin(this.angle) * r, y: x.location.y + h, z: x.location.z + Math.cos(this.angle) * r };
      if (t % 10 === 0) this.blocked = !free(e.dimension, p, 2);
      this.hover(this.blocked ? V.up(V.lerp(p, x.location, 0.6), -h * 0.45) : p, t);
      return;
    }
    if (this.away > t) { this.pursue(false); const b = V.dirFlat(x.location, e.location); if (e.isOnGround) steer(e, { x: b.x * 0.3, y: undefined, z: b.z * 0.3 }, 0.5); return; }
    const [lo, hi] = this.cfg.ring ?? [0, 2.4];
    if (d > hi || !see) { this.pursue(true); this.unstick(x); return; }
    this.pursue(false); this.jam = 0;
    if (!e.isOnGround) return;
    if (t % 50 === 0 && Math.random() < (this.cfg.ring ? 0.2 : 0.5)) this.strafe *= -1;
    const f = V.dirFlat(e.location, x.location), s = V.right(f), back = d < lo ? -0.16 : 0, sp = this.cfg.ring ? 0.18 : 0.11; // those who fight from range circle; they do not stand and trade
    const v = { x: s.x * sp * this.strafe + f.x * back, y: undefined, z: s.z * sp * this.strafe + f.z * back };
    if (t % 6 === 0) { const q = V.mad(e.location, V.norm({ x: v.x, y: 0, z: v.z }), 1.3); this.edge = !free(e.dimension, q, 2) || !ground(e.dimension, q, 4, 1); if (this.edge) this.strafe *= -1; }
    if (!this.edge) steer(e, v, 0.5);
  }
  /** The engine's pathing sometimes stalls below a ledge or wall; heroes jump for it. */
  unstick(x) {
    const e = this.e, v = e.getVelocity();
    this.jam = Math.hypot(v.x, v.z) < 0.03 && V.flat(x.location, e.location) > 3.5 ? (this.jam ?? 0) + 1 : Math.max(0, (this.jam ?? 0) - 1);
    if (this.jam < 40) return;
    this.jam = 0;
    const d = V.dirFlat(e.location, x.location), up = clamp((x.location.y - e.location.y) * 0.09, 0, 0.5);
    e.applyImpulse({ x: d.x * 0.55, y: 0.72 + up, z: d.z * 0.55 }); anim(e, "hero.pounce"); burst(e.dimension, "dust", e.location, { count: 6, size: 1.6 });
  }
  hover(p, t) { const e = this.e, d = V.sub(p, e.location), l = V.len(d), sp = Math.min(this.id === "johnny_storm" ? 0.62 : 0.4, l * 0.14); const v = V.mul(V.norm(d), sp); v.y += Math.sin(t * 0.1 + this.seed * 9) * 0.02; steer(e, v, 0.3); if (this.id === "johnny_storm" && t % 2 === 0) burst(e.dimension, "trail", V.up(e.location, 0.8), { color: COL.ember, count: 2, size: 1.6 }); }
  dodge(t) {
    if (!this.ready("dodge") || this.id === "ben_grimm" || this.airborne || !this.e.isOnGround || t % 3) return;
    const s = incoming(this.e, 6)[0];
    if (!s) return;
    if (this.id === "steve_rogers") { this.rest("dodge", 60); anim(this.e, "hero.guard"); this.block = t + 14; return; }
    this.rest("dodge", this.id === "gambit" || this.id === "shuri" ? 70 : 150);
    const r = V.mul(V.right(V.norm({ x: s.vel.x, y: 0, z: s.vel.z })), Math.random() < 0.5 ? 1 : -1);
    this.e.applyImpulse({ x: r.x * 0.6, y: 0.24, z: r.z * 0.6 });
  }
  // ---- objectives: infiltrate, regroup, retreat. `goal` = { mark, at, r, arrive(), limit, speed? }
  setGoal(g) { this.dropGoal(); this.goal = g; this.goalAt = now(); this.quiet(true); this.target = undefined; }
  dropGoal() { if (!this.goal) return; this.goal.mark?.end(); this.goal = undefined; this.quiet(false); this.pursue(false); }
  pursueGoal(t) {
    const g = this.goal, e = this.e, d = V.dist(g.at, e.location);
    if (this.channel) return;
    if (d < (g.r ?? 2.8) || (t - this.goalAt > (g.limit ?? 700))) { this.pursue(false); const reached = d < (g.r ?? 2.8) + 2; const f = g.arrive; if (g.keep && reached) f(this); else { this.dropGoal(); f(this, !reached); } return; }
    if (this.airborne) { face(e, g.at, 16); this.hover(V.up(g.at, 1), t); return; }
    this.pursue(true); this.unstick({ location: g.at });
  }
  interrupt(ticks, strong) {
    if (this.boss && !strong) ticks = Math.round(ticks * 0.5);
    super.interrupt(ticks); this.locked = false; this.channel = false; this.breath = this.stun + 12;
    if (ticks > 8) anim(this.e, ticks > 30 ? "hero.stagger" : "hero.hurt");
  }
  /** Unmaking: undoes the hero's power for a moment. Repeated use wears off so it stays a decision, not a lock. */
  nullify(t) {
    const k = clamp(1 - Math.max(0, (this.numb ?? 0) - now()) / 900, 0.35, 1);
    this.numb = now() + 600; const d = Math.round(t * k);
    this.interrupt(Math.min(50, d * 0.5), true); this.grounded = now() + d; this.stored = 0; this.weak = now() + d;
    for (const n of this.cfg.moves) this.cd[n] = Math.max(this.cd[n] ?? 0, now() + d * 0.7);
    burst(this.e.dimension, "crackle", chest(this.e), { color: COL.doom, count: 10, size: 1.2 });
    return true;
  }
  onHurt(ev, info, src) {
    if (this.staged) return false;
    if (now() < (this.block ?? 0) && !info?.pierce) { ev.damage *= 0.3; system.run(() => this.e.isValid && sound(this.e.dimension, "doom.hero.shield", this.e.location, 0.8)); }
    super.onHurt(ev, info, src);
    if (src?.isValid && src.typeId !== "minecraft:player") ev.damage *= ALLY_VS_HERO;
    if (this.id === "shuri") this.stored += ev.damage;
    if (this.cfg.breaks) { this.base ??= this.might; this.might = this.base * (1 + 0.55 * (1 - Math.max(0, hp(this.e).v - ev.damage) / hp(this.e).max)); } // the less of him is left, the harder he hits
    if (this.goal && src?.isValid && !this.goal.stubborn && ev.damage > 3) system.run(() => { if (this.e.isValid && this.goal && !this.goal.stubborn) { this.channel = false; const g = this.goal; this.dropGoal(); g.broken?.(this); } });
    if (ev.damage > 9 && !this.busy && now() > (this.wince ?? 0)) { this.wince = now() + 24; system.run(() => this.e.isValid && !this.falling && !this.busy && anim(this.e, "hero.hurt")); }
    const f = (hp(this.e).v - ev.damage) / hp(this.e).max;
    if (f < 0.35 && f > 0 && !this.warned) { this.warned = true; system.run(() => this.e.isValid && this.squad.bark?.("low", this, 0.8)); }
    if (this.boss && this.onLow) for (const [i, g] of [[2, 0.66], [3, 0.33]]) if (f < g && this.phase < i && ev.damage < hp(this.e).v) { this.phase = i; system.run(() => this.e.isValid && this.onLow(i)); }
    return true;
  }
  fall() {
    this.gone(); this.dropGoal(); release(this);
    const e = this.e, dim = e.dimension, at = { ...e.location };
    if (this.airborne) { this.airborne = false; e.triggerEvent("doom:touch_down"); }
    prop(e, "charged", false); anim(e, "hero.defeat", 0); if (this.boss) e.triggerEvent("doom:boss_off");
    shake(dim, at, this.boss ? 0.6 : 0.3, 24, 0.4);
    this.onFall?.();
    this.leave(this.boss ? 70 : 46);
  }
  /** Heroes are driven off, not killed: every fall ends in an extraction that suits them. */
  leave(wait = 1) {
    const e = this.e; this.falling = true;
    after(wait, () => { if (!e.isValid) return; entrance(this.cfg.enter, e.dimension, e.location, true); after(6, () => { if (e.isValid) { drop(e.id); e.remove(); } }); });
  }
  gone() { super.gone(); this.goal?.mark?.end(); }
}
/** Arrival / extraction effects, one per source of power. */
export function entrance(kind, dim, at, out = false) {
  const up = V.up(at, 1);
  if (kind === "storm") { bolt(dim, V.up(at, 24), at, COL.storm, 0.7, 6, true); impact(dim, V.up(at, 0.5), COL.storm, 1.8, "doom.hero.thunder"); }
  else if (kind === "fire") { for (let i = 0; i < 8; i++) after(1 + i, () => burst(dim, "ember", V.up(at, out ? i * 2 : 16 - i * 2), { color: COL.ember, count: 10, size: 1 })); after(8, () => impact(dim, up, COL.ember, 1.6, "doom.hero.fire")); }
  else if (kind === "magnet") { burst(dim, "implode", up, { color: COL.magnet, count: 20, size: 4 }); ring(dim, V.up(at, 0.2), COL.magnet, 5, 14); sound(dim, "doom.hero.magnet", at, 1.4, 0.7); }
  else if (kind === "force") { model(dim, at, KIND.dome, { hue: HUE.force, radius: 1.6, ticks: 20 }); burst(dim, "spark", up, { color: COL.force, count: 16 }); sound(dim, "doom.hero.force", at, 1); }
  else if (kind === "card") { for (let i = 0; i < 4; i++) after(1 + i * 2, () => burst(dim, "spark", V.up(at, 0.4 + i * 0.5), { color: COL.card, count: 10 })); sound(dim, "doom.hero.card", at, 1); }
  else if (kind === "glass") { burst(dim, "implode", up, { color: COL.glass, count: 26, size: 4 }); for (let i = 0; i < 5; i++) after(1 + i * 2, () => burst(dim, "shard", V.up(at, 0.4 + i * 0.5), { color: COL.glass, count: 8, size: 2 })); ring(dim, V.up(at, 0.2), COL.coral, 4, 12); sound(dim, "doom.hero.force", at, 1.3, 0.6); }
  else if (kind === "lamp") { glow(dim, V.up(at, 2), COL.lamp, 5, 14); ring(dim, V.up(at, 0.2), COL.lamp, 5, 14); sound(dim, "doom.ui.bell", at, 1.2, 0.8); }
  else if (kind === "wind") { for (let i = 0; i < 6; i++) after(1 + i * 2, () => ring(dim, V.up(at, i * 0.6), COL.saffron, 1 + i * 0.4, 8)); sound(dim, "doom.hero.whoosh", at, 1.4, 0.8); }
  else { impact(dim, V.up(at, 0.3), COL.steel, 1.4, "doom.hero.hammer"); burst(dim, "dust", at, { count: 14, size: 3 }); }
  glow(dim, up, COL.white, 1.6, 6);
}
export function spawnHero(id, dim, at, o = {}) {
  if (!o.staged) entrance(ROSTER[id].enter, dim, at);
  const e = dim.spawnEntity("doom:" + id, at, { initialRotation: o.yaw ?? 0, initialPersistence: false });
  const b = adopt(e, true); // entitySpawn arrives at the end of the tick; the battle needs the brain now
  if (!b) return undefined;
  b.might = o.might ?? 1; b.squad = o.squad ?? free_; b.armor = ROSTER[id].armor / (o.tough ?? 1); b.boss = !!o.boss; b.breath = now() + 50; b.managed = true;
  e.addTag("doom_managed");
  if (o.boss && !o.staged) e.triggerEvent("doom:boss_on");
  if (o.staged) return b.stage();
  anim(e, "hero.arrive", 0); b.begin(30);
  return b;
}
export function startHeroes() {
  // Heroes belonging to a battle that ended with the session are cleared; spawn-egg heroes persist as free agents.
  for (const id of Object.keys(ROSTER)) register("doom:" + id, (e, fresh) => { if (!fresh && e.hasTag("doom_managed")) { after(1, () => e.isValid && e.remove()); return undefined; } const b = new Hero(e, id); if (fresh && !e.hasTag("doom_managed")) anim(e, "hero.arrive", 0); return b; });
}
