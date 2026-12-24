import { system, world } from "@minecraft/server";
import { COL, HUE, KIND, SIDE, TRIO, WITCH } from "../config.js";
import { get, patch, save } from "../core/store.js";
import { V, after, alive, chest, every, face, foes, free, ground, heal, hp, hurt, nearest, now, report, sight } from "../core/util.js";
import { anim, bolt, burst, glow, impact, model, prop, ring, shake, slam, sound, telegraph } from "../core/fx.js";
import { incoming } from "../core/projectiles.js";
import { tally } from "../core/debug.js";
import { raiseWard } from "../doom/abilities.js";
import { note, st } from "../doom/state.js";
import { Unit, bob, glide } from "./base.js";
import { brain, brains, drop, register } from "./registry.js";
import { denied, focus, sovereign } from "./command.js";

const NAMES = ["emerald", "amethyst", "heliodor"];
const SLOT = { emerald: { r: -2.1, f: -1.5 }, amethyst: { r: 2.1, f: -1.5 }, heliodor: { r: 0, f: -2.7 } };   // beside and behind Doom, never in his sightline
const FIGHT = { emerald: { r: -5, f: -1 }, amethyst: { r: 1.6, f: 2.4 }, heliodor: { r: 4.6, f: -2.5 } };
/** Set by the keep while Doom sits on his throne: three standing marks on the stair. */
export const staging = { on: false, dim: "", marks: {} };
export const witch = (name) => { for (const b of brains.values()) if (b.name === name && b.e.isValid) return b; return undefined; };
export const trio = () => NAMES.map(witch).filter((b) => b && !b.falling);
export const downed = (name) => Math.max(0, Math.ceil(((get("trio").down[name] ?? 0) - Date.now()) / 1000));
const rite = { ready: 0, on: false }, rescue = { ready: 0 };

class Witch extends Unit {
  constructor(e, name) {
    super(e, "doom");
    this.name = name; this.cfg = TRIO[name]; this.armor = WITCH.damageTaken;
    e.addTag(SIDE.doom);
  }
  get boss() { return sovereign(); }
  tick(t) {
    const e = this.e, g = get("trio"), dim = e.dimension;
    if (this.falling) { glide(e, V.up(e.location, 0.02), 0.02); return; }
    if (this.fixed) { glide(e, this.fixed, 0.8); if (this.target?.isValid) face(e, this.target.location, 20); return; }
    const p = this.boss, home = this.anchor(g, p);
    if (p && g.order !== "guard" && g.order !== "hold" && (p.dimension.id !== dim.id || V.dist(p.location, e.location) > 34)) { this.blinkTo(p); return; }
    if (t % 5 === Math.floor(this.seed * 5)) this.target = this.choose(g, p, home);
    if (this.stunned) { glide(e, e.location, 0.05); return; }
    if (this.target && !this.busy && !rite.on) this.fight(p, t);
    this.move(g, p, home, t);
  }
  anchor(g, p) { return (g.order === "guard" || g.order === "hold") && g.anchor ? g.anchor : p?.location ?? g.anchor ?? this.e.location; }
  choose(g, p, home) {
    if (this.target && !this.valid(this.target, 46)) this.target = undefined;
    const f = focus.trio && world.getEntity(focus.trio);
    if (f && this.valid(f, 60)) return f;
    focus.trio = f ? focus.trio : undefined;
    const r = g.order === "attack" ? 36 : g.order === "hold" ? 14 : 22;
    const l = foes(this.e.dimension, home, r, "doom");
    if (!l.length) return undefined;
    // Amethyst answers whoever is closest to Doom; the others share the biggest threat so their magic lands together.
    return this.name === "amethyst" ? nearest(l, home) : l.sort((a, b) => hp(b).max - hp(a).max || V.dist(a.location, home) - V.dist(b.location, home))[0];
  }
  move(g, p, home, t) {
    const e = this.e;
    let to, look = this.target?.location;
    if (staging.on && !this.target && staging.dim === e.dimension.id && staging.marks[this.name]) { to = V.up(staging.marks[this.name].p, 0.25); look ??= staging.marks[this.name].look; }
    else if (this.lunge && this.target) to = V.up(V.mad(this.target.location, V.dirFlat(this.target.location, e.location), 3), 0.5);
    else {
      const s = this.target ? FIGHT[this.name] : SLOT[this.name];
      const f = p && g.order !== "guard" && g.order !== "hold" ? (this.target ? V.dirFlat(home, this.target.location) : V.fromYaw(p.getRotation().y)) : this.target ? V.dirFlat(home, this.target.location) : { x: 0, y: 0, z: 1 };
      to = V.mad(V.mad(V.up(home, 0.35), V.right(f), s.r), f, s.f);
      if (p && st(p).flying && g.order === "follow") to.y = p.location.y;
      look ??= V.mad(e.location, f, 8);
    }
    to.y += bob(this.seed, 0.09);
    // A formation slot inside a wall would pin her; fold in toward Doom instead.
    if (t % 10 === 0) this.fold = !free(e.dimension, to, 2);
    if (this.fold) to = V.lerp(to, V.up(home, 0.6), 0.7);
    const l = glide(e, to, WITCH.speed);
    face(e, look, 14);
    if (l > 3 && !this.busy) this.stuck = (this.stuck ?? 0) + (V.len(e.getVelocity()) < 0.06 ? 1 : -1); else this.stuck = 0;
    if (this.stuck > 25) { this.stuck = 0; this.blinkTo(undefined, to); }
    if (t % 14 === 0) burst(e.dimension, "ember", V.up(e.location, 0.3), { color: this.cfg.col, count: 1, size: 0.5 });
  }
  /** Reported in the film: Emerald carries the coven through portals. */
  blinkTo(p, at) {
    const dim = p?.dimension ?? this.e.dimension, s = SLOT[this.name];
    let to = at;
    if (p) { const f = V.fromYaw(p.getRotation().y); to = V.mad(V.mad(V.up(p.location, 0.4), V.right(f), s.r), f, s.f); if (!free(dim, to, 2)) to = V.up(p.location, 0.5); }
    if (!to || !free(dim, to, 2)) return;
    glow(this.e.dimension, chest(this.e), this.cfg.col, 1.6, 6);
    this.e.teleport(to, { dimension: dim });
    model(dim, V.up(to, 1), KIND.portal, { hue: this.cfg.hue, radius: 0.85, ticks: 12, yaw: p?.getRotation().y ?? 0 });
  }
  shout(dim, scale = 1) { sound(dim, this.cfg.sound, this.e.location, 0.9 * scale); }
  fight(p, t) {
    const x = this.target, dim = this.e.dimension, d = V.dist(x.location, this.e.location);
    if (p && this.protect(p, t)) return;
    if (t > rite.ready && tryRite(x)) return;
    if (!sight(dim, chest(this.e), chest(x))) return;
    if (this.name === "emerald") {
      if (this.ready("gate") && d < 26 && x.typeId !== "minecraft:player") return this.gate(x);
      if (this.ready("bolt")) return this.arcs(x);
    } else if (this.name === "amethyst") {
      if (this.ready("grasp") && d < 18 && hp(x).max >= 60) return this.grasp(x);
      if (this.ready("arms") && d < 20) return this.arms(x);
    } else if (this.ready("sun")) return this.suns(x);
  }
  protect(p, t) {
    const s = st(p);
    if (this.name === "emerald" && this.ready("still")) {
      // Emerald reads an enemy wind-up aimed at Doom and paralyses it mid-swing.
      for (const f of foes(p.dimension, p.location, 16, "doom")) { const b = brain(f); if (b?.heavyUntil > t + 6) { this.still(f, b); return true; } }
    }
    if (this.name === "heliodor" && this.ready("halo") && !s.ward && (hp(p).f < 0.6 || incoming(p, 12).length > 1)) {
      const k = this.begin(16); this.rest("halo", 420); tally("heliodor.halo"); anim(this.e, "haazareth.cast"); this.shout(p.dimension);
      this.step(k, 8, () => { if (alive(p) && raiseWard(p, { hue: HUE.heliodor, color: COL.heliodor, hp: 45, ticks: 120 })) bolt(p.dimension, chest(this.e), chest(p), COL.heliodor, 0.2, 3); });
      return true;
    }
    return false;
  }
  still(f, b) {
    tally(this.name + ".still");
    const k = this.begin(18); this.rest("still", 260); anim(this.e, "haazareth.cast"); this.shout(this.e.dimension);
    this.step(k, 4, () => { if (!alive(f)) return; b.interrupt(30); bolt(f.dimension, chest(this.e), chest(f), COL.doom, 0.2, 4, true); model(f.dimension, V.up(f.location, 0.1), KIND.sigil, { hue: HUE.doom, radius: 1.6, ticks: 28 }); ring(f.dimension, V.up(f.location, 0.2), COL.doom, 2, 10, true); });
  }
  arcs(x) {
    tally(this.name + ".arcs");
    const k = this.begin(24); this.rest("bolt", 46); anim(this.e, "haazareth.cast"); this.shout(this.e.dimension, 0.6);
    this.step(k, 11, () => { if (!alive(x)) return; const a = V.up(chest(this.e), 0.3); bolt(x.dimension, a, chest(x), COL.doom, 0.2, 4); burst(x.dimension, "spark", chest(x), { color: COL.doom, count: 10 }); hurt(x, 8, this.e, { push: 0.3, kind: "magic" }); });
  }
  gate(x) {
    tally(this.name + ".gate");
    const k = this.begin(30); this.rest("gate", 170); anim(this.e, "haazareth.cast"); this.shout(this.e.dimension);
    const dim = x.dimension;
    this.step(k, 11, () => {
      if (!alive(x)) return;
      const p = { ...x.location }, big = hp(x).max >= 300 || x.typeId === "doom:sentinel";
      model(dim, V.up(p, 0.12), KIND.sigil, { hue: HUE.doom, radius: 1.8, ticks: 16 });
      sound(dim, "doom.doom.blink", p, 0.8, 0.8);
      const top = V.up(p, 7);
      if (!big && free(dim, top, 2)) { x.teleport(top); model(dim, V.up(top, 2.4), KIND.portal, { hue: HUE.doom, radius: 1, ticks: 14, yaw: this.e.getRotation().y }); brain(x)?.interrupt(26); this.step(k, 14, () => { if (alive(x)) { slam(dim, x.location, COL.doom, 2.2); hurt(x, 12, this.e, { kind: "magic" }); } }); }
      else { hurt(x, 12, this.e, { kind: "magic" }); burst(dim, "crackle", chest(x), { color: COL.doom, count: 10, size: 1.4 }); }
    });
  }
  /** "Limb generation" is a reported Amethyst power: spectral arms slam whoever threatens Doom. */
  arms(x) {
    tally(this.name + ".arms");
    const k = this.begin(34); this.rest("arms", 70); this.lunge = true; this.shout(this.e.dimension);
    this.step(k, 8, () => { prop(this.e, "charged", true); anim(this.e, "haazareth.spectral"); });
    this.step(k, 20, () => {
      this.lunge = false;
      const at = alive(x) && V.dist(x.location, this.e.location) < 7 ? x.location : V.mad(this.e.location, V.fromYaw(this.e.getRotation().y), 3);
      slam(this.e.dimension, at, COL.amethyst, 3.6); sound(this.e.dimension, "doom.hero.hammer", at, 0.8, 0.7);
      for (const f of foes(this.e.dimension, at, 3.8, "doom")) hurt(f, 14, this.e, { from: this.e.location, push: 1.6, lift: 0.45, heavy: true, kind: "arms" });
    });
    this.step(k, 32, () => prop(this.e, "charged", false));
  }
  grasp(x) {
    tally(this.name + ".grasp");
    const k = this.begin(58); this.rest("grasp", 260); prop(this.e, "charged", true); anim(this.e, "haazareth.channel"); this.shout(this.e.dimension);
    this.step(k, 10, () => brain(x)?.interrupt(20));
    for (let i = 10; i < 52; i += 6) this.step(k, i, () => { if (!alive(x) || V.dist(x.location, this.e.location) > 24) return; try { x.addEffect("slowness", 12, { amplifier: 5, showParticles: false }); } catch { /* gone */ } bolt(x.dimension, V.up(chest(this.e), 0.3), chest(x), COL.amethyst, 0.17, 3); if (i % 12 === 10) hurt(x, 5, this.e, { pierce: true, kind: "magic" }); });
    this.step(k, 55, () => prop(this.e, "charged", false));
  }
  suns(x) {
    tally(this.name + ".suns");
    const k = this.begin(28); this.rest("sun", 84); anim(this.e, "haazareth.cast"); this.shout(this.e.dimension);
    const dim = x.dimension;
    for (let i = 0; i < 3; i++) this.step(k, 4 + i * 6, () => {
      if (!alive(x)) return;
      const g = ground(dim, V.add(x.location, V.mul(x.getVelocity(), 7)), 12, 2) ?? x.location;
      telegraph(dim, g, 2.3, 13, HUE.heliodor);
      after(13, () => { if (!this.e.isValid) return; bolt(dim, V.up(g, 11), g, COL.heliodor, 0.5, 2); impact(dim, V.up(g, 0.5), COL.heliodor, 1, "doom.hero.fire"); for (const f of foes(dim, g, 2.5, "doom")) hurt(f, 9, this.e, { from: g, push: 0.5, lift: 0.3, kind: "magic" }); });
    });
  }
  onHurt(ev, info, src) { super.onHurt(ev, info, src); if (ev.damage > 5 && !this.busy && now() > (this.wince ?? 0)) { this.wince = now() + 24; system.run(() => this.e.isValid && !this.falling && !this.busy && anim(this.e, "haazareth.hit")); } return true; }
  fall() {
    this.gone();
    const e = this.e, dim = e.dimension, col = this.cfg.col;
    anim(e, "haazareth.defeat", 0); sound(dim, "doom.haaz.defeat", e.location, 1);
    const wait = (WITCH.restoreTicks / 20) * (get("keep").breached.ritual ? 1.5 : 1);
    get("trio").down[this.name] = Date.now() + wait * 1000; save("trio");
    const p = this.boss; if (p) note(p, `§c${this.cfg.name} has fallen§7 — she will return in ${wait}s`, 80);
    after(26, () => { if (!e.isValid) return; burst(dim, "implode", chest(e), { color: col, count: 18, size: 2 }); glow(dim, chest(e), col, 2.6, 10); burst(dim, "ember", chest(e), { color: col, count: 16, size: 1 }); drop(e.id); e.remove(); });
  }
}
/** Coordinated finisher: triangle, sigil, tethers, then a bind that opens the target up. Gameplay adaptation. */
function tryRite(x) {
  const t = trio();
  if (rite.on || t.length < 3 || t.some((b) => b.busy || b.stunned) || hp(x).max < 150 || V.dist(x.location, t[0].e.location) > 26) return false;
  const c = ground(x.dimension, x.location, 6, 1) ?? x.location, dim = x.dimension, spots = [0, 1, 2].map((i) => ({ x: c.x + Math.sin(i * 2.094) * 5.5, y: c.y + 0.8, z: c.z + Math.cos(i * 2.094) * 5.5 }));
  if (!spots.every((s) => free(dim, s, 2))) { rite.ready = now() + 60; return false; }
  tally("rite"); rite.on = true; rite.ready = now() + WITCH.riteCooldown;
  const ks = t.map((b, i) => { const k = b.begin(66); b.target = x; b.blinkTo(undefined, spots[i]); b.fixed = spots[i]; anim(b.e, "haazareth.channel"); prop(b.e, "charged", true); b.shout(dim); return k; });
  const sig = model(dim, V.up(c, 0.1), KIND.sigil, { hue: HUE.doom, radius: 5.5, critical: true });
  let n = 0, ok = true;
  const finish = () => { rite.on = false; sig?.end(); for (const b of t) { b.fixed = undefined; b.until = Math.min(b.until, now() + 6); if (b.e.isValid) prop(b.e, "charged", false); } };
  every(4, () => {
    n += 4;
    if (!alive(x) || t.some((b, i) => !b.e.isValid || b.falling || b.token !== ks[i])) ok = false;
    if (!ok) { finish(); return false; }
    t.forEach((b, i) => { bolt(dim, chest(b.e), chest(x), b.cfg.col, 0.16, 3); if (n % 12 === 0) bolt(dim, chest(b.e), chest(t[(i + 1) % 3].e), b.cfg.col, 0.14, 3); });
    if (n % 12 === 0) sig?.set("hue", (n / 12) % 3);
    if (n === 8) brain(x)?.interrupt(30);
    if (n < 44) return true;
    impact(dim, chest(x), COL.white, 2.2, "doom.doom.unmake"); ring(dim, V.up(c, 0.2), COL.doom, 7, 12, true); shake(dim, c, 0.7, 24, 0.4);
    hurt(x, 34, t[0].e, { pierce: true, kind: "rite" });
    const b = brain(x); if (b) { b.interrupt(70, true); b.weak = now() + 160; b.nullify?.(80); }
    const p = sovereign(); if (p) note(p, "§aBound by the Haazareth — §fstrike now", 60);
    finish(); return false;
  });
  return true;
}
/** Film-grounded: when Sue tries to suffocate Doom, Emerald and Heliodor break it by portal. */
export function rescueDoom(p, why) {
  const e = witch("emerald"), h = witch("heliodor");
  if (!e || !h || e.falling || h.falling || rescue.ready > now() || e.e.dimension.id !== p.dimension.id) return false;
  tally("rescue." + why); rescue.ready = now() + (why === "bubble" ? 500 : WITCH.rescueCooldown);
  for (const b of [e, h]) { b.interrupt(0); b.begin(20); anim(b.e, "haazareth.cast"); b.shout(p.dimension); bolt(p.dimension, chest(b.e), chest(p), b.cfg.col, 0.24, 4, true); }
  const dim = p.dimension, s = st(p);
  after(9, () => {
    if (!alive(p)) return;
    s.bubble?.pop();
    const l = foes(dim, p.location, 14, "doom"), away = l.length ? V.dirFlat(nearest(l, p.location).location, p.location) : V.fromYaw(p.getRotation().y + 180);
    let to;
    for (let d = 11; d > 2 && !to; d -= 1.5) { const g = ground(dim, V.mad(p.location, away, d), 5, 3); if (g && free(dim, g, 2)) to = g; }
    model(dim, V.up(p.location, 1.1), KIND.portal, { hue: HUE.doom, radius: 1.1, ticks: 16, yaw: p.getRotation().y, critical: true });
    if (to && why !== "bubble") { p.teleport(to, { keepVelocity: false }); model(dim, V.up(to, 1.1), KIND.portal, { hue: HUE.heliodor, radius: 1.1, ticks: 16, yaw: p.getRotation().y, critical: true }); }
    sound(dim, "doom.doom.blink", p.location, 1);
    raiseWard(p, { hue: HUE.heliodor, color: COL.heliodor, hp: 50, ticks: 100 }); heal(p, 8); s.safe = now() + 20;
    note(p, "§aEmerald §7and §6Heliodor §7pull you clear", 60);
  });
  return true;
}
export function summonTrio(p, quiet = false) {
  const no = denied(p);
  if (no) { note(p, "§c" + no); return false; }
  const g = get("trio");
  if (g.out && trio().length) { note(p, "§7The Haazareth already attend you"); return false; }
  Object.assign(g, { out: true, order: "follow", anchor: undefined }); save("trio");
  arrive(p, quiet);
  return true;
}
/** Procession: sigil under Doom, three portals in turn, then a shared bow. */
function arrive(p, quiet) {
  const dim = p.dimension, f = V.fromYaw(p.getRotation().y);
  if (!quiet) { model(dim, V.up(p.location, 0.08), KIND.sigil, { hue: HUE.doom, radius: 3.6, ticks: 80 }); sound(dim, "doom.haaz.arrive", p.location, 1.3); anim(p, "player.command"); }
  NAMES.forEach((name, i) => after(quiet ? 1 + i * 2 : 16 + i * 14, () => {
    if (!p.isValid || !get("trio").out || witch(name) || downed(name)) return;
    const s = SLOT[name], b = spawnWitch(name, dim, V.mad(V.mad(V.up(p.location, 0.4), V.right(f), s.r), f, s.f), p);
    if (b && !quiet) after(50 - i * 14, () => b.e.isValid && !b.target && anim(b.e, "haazareth.bow"));
  }));
}
function spawnWitch(name, dim, at, p) {
  if (!free(dim, at, 2)) at = V.up(p.location, 0.5);
  const c = TRIO[name], yaw = p.getRotation().y;
  model(dim, V.up(at, 1), KIND.portal, { hue: c.hue, radius: 1.1, ticks: 34, yaw });
  try {
    const e = dim.spawnEntity(c.type, at, { initialRotation: yaw, initialPersistence: true });
    anim(e, "haazareth.arrive", 0); sound(dim, c.sound, at, 1); burst(dim, "rune", V.up(at, 1), { color: c.col, count: 14, size: 1.1 });
    return witch(name);
  } catch (x) { report("spawnWitch", x); return undefined; }
}
export function recallTrio(p) {
  const no = denied(p);
  if (no) { note(p, "§c" + no); return false; }
  patch("trio", { out: false, order: "follow", anchor: undefined });
  trio().forEach((b, i) => after(1 + i * 6, () => vanish(b)));
  p.playSound("doom.ui.command");
  return true;
}
function vanish(b) {
  if (!b.e.isValid) return;
  const e = b.e, dim = e.dimension;
  b.interrupt(60); anim(e, "haazareth.bow"); model(dim, V.up(e.location, 1), KIND.portal, { hue: b.cfg.hue, radius: 1.1, ticks: 26, yaw: e.getRotation().y });
  after(20, () => { if (e.isValid) { glow(dim, chest(e), b.cfg.col, 2, 8); drop(e.id); e.remove(); } });
}
export function startTrio() {
  for (const name of NAMES) register(TRIO[name].type, (e) => {
    // Exactly one of each witch per world; anything else (copies loaded from an old chunk) dissolves.
    if (witch(name) || !get("trio").out) { after(1, () => e.isValid && e.remove()); return undefined; }
    return new Witch(e, name);
  });
  every(20, () => {
    const g = get("trio"), p = sovereign();
    if (!g.out || !p || !alive(p)) return true;
    if (g.order === "return") { recallTrio(p); return true; }
    if (hp(p).f < 0.28 && foes(p.dimension, p.location, 14, "doom").length) rescueDoom(p, "low");
    // Rejoin: restored witches, or ones left behind in unloaded chunks.
    for (const n of NAMES) if (!witch(n) && !downed(n) && now() > (missing[n] ?? 0)) { missing[n] = now() + 80; if (g.order === "follow" || g.order === "attack" || !g.anchor) { const f = V.fromYaw(p.getRotation().y), s = SLOT[n]; spawnWitch(n, p.dimension, V.mad(V.mad(V.up(p.location, 0.4), V.right(f), s.r), f, s.f), p); } }
    return true;
  });
}
const missing = {};
