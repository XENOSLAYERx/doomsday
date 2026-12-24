import { system, world } from "@minecraft/server";
import { COL, HUE, KIND, SIDE, TRIO, WITCH } from "../config.js";
import { get, patch, save } from "../core/store.js";
import { V, after, alive, chest, every, face, foes, free, ground, heal, hp, hurt, nearest, now, pick, rand, report, sight } from "../core/util.js";
import { anim, bolt, burst, glow, impact, model, prop, ring, shake, slam, sound, telegraph } from "../core/fx.js";
import { fire, incoming } from "../core/projectiles.js";
import { tally } from "../core/debug.js";
import { raiseWard, setEcho } from "../doom/abilities.js";
import { addDominion, note, st } from "../doom/state.js";
import { Unit, bob, glide } from "./base.js";
import { brain, brains, drop, register } from "./registry.js";
import { denied, focus, sovereign } from "./command.js";

const NAMES = ["emerald", "amethyst", "heliodor"];
// At Doom's flanks, a step ahead of a third-person camera so the coven frames him instead of blocking him.
const SLOT = { emerald: { r: -3.4, f: 0.2 }, amethyst: { r: 3.4, f: 0.2 }, heliodor: { r: 2.4, f: -4.6, y: 2.4 } };
/** Bearings each witch hunts from, as degrees around the target. They drift, so the coven is always circling. */
const HUNT = { emerald: { a: -70, r: 8.5, y: 1.2 }, amethyst: { a: 20, r: 5, y: 0.5 }, heliodor: { a: 110, r: 11, y: 3 } };
/**
 * What the coven does when nobody needs killing. One shared duty at a time, so it reads as a coven at work and not three pets.
 * attend: at his side. circle: a slow orbit. ritual: triangle and sigil, restores power and Dominion. watch: they fan out and look for enemies. weave: small magics.
 */
const DUTY = { attend: 150, circle: 200, ritual: 104, watch: 190, weave: 130 };
const coven = { duty: "attend", until: 0, from: 0, recent: ["weave"] };
/** Set by the keep while Doom sits on his throne: three standing marks on the stair. */
export const staging = { on: false, dim: "", marks: {} };
export const witch = (name) => { for (const b of brains.values()) if (b.name === name && b.e.isValid) return b; return undefined; };
export const trio = () => NAMES.map(witch).filter((b) => b && !b.falling);
export const downed = (name) => Math.max(0, Math.ceil(((get("trio").down[name] ?? 0) - Date.now()) / 1000));
const rite = { ready: 0, on: false }, rescue = { ready: 0 };

class Witch extends Unit {
  constructor(e, name) {
    super(e, "doom"); this.spent = {};
    this.name = name; this.cfg = TRIO[name]; this.armor = WITCH.damageTaken; this.breath = 0; this.flit = 0; /** @type {any} */ this.debt = undefined; this.turn = Math.random() < 0.5 ? 1 : -1;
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
    if (this.debt && !this.busy) { const d = this.debt; this.debt = undefined; if (t < d.until && alive(d.x) && alive(d.p)) this.answer(d.p, d.x); }
    if (this.target && !this.busy && !rite.on && t >= this.breath) this.fight(p, t);
    this.move(g, p, home, t);
  }
  anchor(g, p) { return (g.order === "guard" || g.order === "hold") && g.anchor ? g.anchor : p?.location ?? g.anchor ?? this.e.location; }
  choose(g, p, home) {
    if (this.target && !this.valid(this.target, 46)) this.target = undefined;
    const f = focus.trio && world.getEntity(focus.trio);
    if (f && this.valid(f, 60)) return f;
    focus.trio = f ? focus.trio : undefined;
    const r = g.order === "attack" ? 40 : g.order === "hold" ? 16 : 30;
    const l = foes(this.e.dimension, home, r, "doom");
    if (!l.length) return undefined;
    // Amethyst answers whoever is closest to Doom; the others share the biggest threat so their magic lands together.
    return this.name === "amethyst" ? nearest(l, home) : l.sort((a, b) => hp(b).max - hp(a).max || V.dist(a.location, home) - V.dist(b.location, home))[0];
  }
  move(g, p, home, t) {
    const e = this.e, x = this.target;
    let to, look = x?.location, speed = WITCH.speed;
    if (staging.on && !x && staging.dim === e.dimension.id && staging.marks[this.name]) { to = V.up(staging.marks[this.name].p, 0.25); look ??= staging.marks[this.name].look; }
    else if (this.lunge && x) to = V.up(V.mad(x.location, V.dirFlat(x.location, e.location), 3), 0.5);
    else if (x) {
      // Circle the target. Never further than a short flight from the one they protect.
      const h = HUNT[this.name], a = (h.a + t * 0.55 * this.turn) * 0.01745, big = x.typeId === "doom:sentinel" ? 3 : 0;
      to = V.add(x.location, { x: Math.sin(a) * (h.r + big), y: h.y, z: Math.cos(a) * (h.r + big) });
      const leash = g.order === "hold" ? 9 : 22; if (V.dist(to, home) > leash) to = V.up(V.mad(home, V.dirFlat(home, x.location), leash * 0.6), h.y);
      if (t > this.flit && !this.busy) { this.flit = t + rand(110, 200); if (Math.random() < 0.5) { this.turn *= -1; this.blinkTo(undefined, to); } }
    } else {
      const f = p && g.order !== "guard" && g.order !== "hold" ? V.fromYaw(p.getRotation().y) : { x: 0, y: 0, z: 1 }, still = !p || V.len(p.getVelocity()) < 0.12, duty = g.order === "follow" && p && still && !st(p).flying ? coven.duty : "attend";
      const i = NAMES.indexOf(this.name), k = t - coven.from, s = SLOT[this.name];
      if (duty === "circle") { const a = i * 2.094 + k * 0.022; to = V.add(home, { x: Math.sin(a) * 4.4, y: 0.7 + Math.sin(k * 0.05 + i) * 0.5, z: Math.cos(a) * 4.4 }); look = V.up(home, 1); speed = 0.3; }
      else if (duty === "ritual") { const a = i * 2.094 + 0.5; to = V.add(home, { x: Math.sin(a) * 3.8, y: 0.5, z: Math.cos(a) * 3.8 }); look = home; }
      else if (duty === "watch") { const a = i * 2.094 + V.yaw(f) * -0.01745; to = V.add(home, { x: Math.sin(a) * 11, y: 1.6, z: Math.cos(a) * 11 }); look = V.add(to, { x: Math.sin(a + Math.sin(k * 0.03) * 1.1) * 9, y: 0, z: Math.cos(a + Math.sin(k * 0.03) * 1.1) * 9 }); speed = 0.34; }
      else { to = V.mad(V.mad(V.up(home, 0.35 + (s.y ?? 0)), V.right(f), s.r), f, s.f); look = V.mad(to, f, 8); }
      if (p && st(p).flying && g.order === "follow") { to = V.mad(V.mad(V.up(home, 0.2), V.right(f), s.r * 0.8), f, s.f - 1.4); look = V.mad(to, f, 8); speed = 1.1; }
      if (duty === coven.duty && k > 0) this.work(duty, k, i, p);
    }
    to.y += bob(this.seed, 0.09);
    // A place inside a wall would pin her; fold in toward Doom instead.
    if (t % 10 === 0) this.fold = !free(e.dimension, to, 2);
    if (this.fold) to = V.lerp(to, V.up(home, 0.6), 0.7);
    const l = glide(e, to, speed);
    face(e, look, 14);
    if (l > 3 && !this.busy) this.stuck = (this.stuck ?? 0) + (V.len(e.getVelocity()) < 0.06 ? 1 : -1); else this.stuck = 0;
    if (this.stuck > 25) { this.stuck = 0; this.blinkTo(undefined, to); }
    if (t % 14 === 0) burst(e.dimension, "ember", V.up(e.location, 0.3), { color: this.cfg.col, count: 1, size: 0.5 });
  }
  /** Visible business for each idle duty. */
  work(duty, k, i, p) {
    const e = this.e, dim = e.dimension;
    if (duty === "ritual") {
      if (k === 14) { anim(e, "haazareth.rite"); prop(e, "charged", true); if (!i) { tally("duty.ritual"); model(dim, V.up(p.location, 0.08), KIND.sigil, { hue: HUE.doom, radius: 3.8, ticks: 84 }); sound(dim, "doom.haaz.arrive", p.location, 0.6, 1.1); } }
      if (k > 14 && k < 92 && k % 13 === i * 4) { bolt(dim, chest(e), chest(p), this.cfg.col, 0.12, 2); burst(dim, "rune", V.up(p.location, 0.6), { color: this.cfg.col, count: 3, size: 1.6 }); }
      if (k === 92) { prop(e, "charged", false); glow(dim, chest(p), this.cfg.col, 1.8, 10); if (!i) { heal(p, 6); st(p).power = 100; addDominion(p, 3); ring(dim, V.up(p.location, 0.15), COL.doom, 4, 14); } }
    } else if (duty === "weave") {
      if (k === 6 + i * 34) { anim(e, i === 1 ? "haazareth.spectral" : "haazareth.beckon"); if (i === 1) prop(e, "charged", true); this.shout(dim, 0.4); const at = V.mad(V.up(e.location, 1.2), V.fromYaw(e.getRotation().y), 1.3); if (!i) model(dim, at, KIND.portal, { hue: this.cfg.hue, radius: 0.55, ticks: 26, yaw: e.getRotation().y }); else for (let j = 0; j < 4; j++) after(4 + j * 4, () => e.isValid && burst(dim, i === 1 ? "shard" : "ember", at, { color: this.cfg.col, count: 6, size: 0.7 })); }
      if (i === 1 && k === 36 + i * 34) prop(e, "charged", false);
    } else if (duty === "watch") { if (k === 60 + i * 22) { anim(e, "haazareth.beckon"); ring(dim, V.up(e.location, 0.1), this.cfg.col, 3, 16); } }
    else if (duty === "attend" && k === 60 + i * 26 && Math.random() < 0.5) anim(e, i === 2 ? "haazareth.beckon" : "haazareth.bow");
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
    if (!sight(dim, chest(this.e), chest(x))) { if (t % 40 === 0) this.blinkTo(undefined, V.up(V.mad(x.location, V.dirFlat(x.location, this.e.location), 6), 1)); return; }
    const grouped = foes(dim, x.location, 5, "doom").length > 1;
    // Of the spells that are ready, she casts the one she has left alone longest, so the whole book gets used. Ties follow the order here.
    const book = {
      emerald: [["mire", () => grouped || hp(x).max >= 200], ["gate", () => d < 26 && x.typeId !== "minecraft:player"], ["volley", () => d < 30], ["arcs", () => true]],
      amethyst: [["grasp", () => d < 18 && hp(x).max >= 60], ["spikes", () => d < 24 && x.isOnGround], ["arms", () => d < 20], ["hurl", () => d < 30]],
      heliodor: [["sunfall", () => grouped || hp(x).max >= 200], ["suns", () => true], ["flare", () => d < 30]],
    }[this.name];
    const spent = this.spent; book.sort((a, b) => (spent[a[0]] ?? 0) - (spent[b[0]] ?? 0));
    for (const [n, ok] of book) if (this.ready(n) && ok()) { spent[n] = t; tally(`${this.name}.${n}`); this[n](x); this.breath = this.until + rand(4, 14); return; }
  }
  protect(p, t) {
    const s = st(p);
    if (this.name === "emerald" && this.ready("still")) {
      // Emerald reads an enemy wind-up aimed at Doom and paralyses it mid-swing.
      for (const f of foes(p.dimension, p.location, 18, "doom")) { const b = brain(f); if (b?.heavyUntil > t + 6) { this.still(f, b); return true; } }
    }
    if (this.name === "amethyst" && this.ready("shove")) {
      // Whoever is on top of Doom is thrown off him.
      const f = foes(p.dimension, p.location, 3.6, "doom")[0]; if (f && hp(p).f < 0.8) { this.shove(p, f); return true; }
    }
    if (this.name === "heliodor") {
      if (this.ready("halo") && !s.ward && (hp(p).f < 0.7 || incoming(p, 12).length > 1)) {
        const k = this.begin(16); this.rest("halo", 340); tally("heliodor.halo"); anim(this.e, "haazareth.shield"); this.shout(p.dimension);
        this.step(k, 8, () => { if (alive(p) && raiseWard(p, { hue: HUE.heliodor, color: COL.heliodor, hp: 70, ticks: 140 })) bolt(p.dimension, chest(this.e), chest(p), COL.heliodor, 0.2, 3); });
        return true;
      }
      if (this.ready("mend") && hp(p).f < 0.6) {
        const k = this.begin(30); this.rest("mend", 300); tally("heliodor.mend"); anim(this.e, "haazareth.invoke"); this.shout(p.dimension);
        for (let i = 0; i < 4; i++) this.step(k, 8 + i * 6, () => { if (!alive(p)) return; heal(p, 3); bolt(p.dimension, chest(this.e), chest(p), COL.heliodor, 0.16, 3); burst(p.dimension, "ember", V.up(p.location, 0.4), { color: COL.heliodor, count: 10, size: 1.4 }); });
        return true;
      }
    }
    return false;
  }
  still(f, b) {
    tally(this.name + ".still");
    const k = this.begin(18); this.rest("still", 200); anim(this.e, "haazareth.cast"); this.shout(this.e.dimension);
    this.step(k, 4, () => { if (!alive(f)) return; b.interrupt(36, true); bolt(f.dimension, chest(this.e), chest(f), COL.doom, 0.24, 4, true); model(f.dimension, V.up(f.location, 0.1), KIND.sigil, { hue: HUE.doom, radius: 2, ticks: 34 }); ring(f.dimension, V.up(f.location, 0.2), COL.doom, 2.4, 10, true); });
  }
  // ---- Emerald: portals and paralysis
  arcs(x) {
    const k = this.begin(22); this.rest("arcs", 34); this.alt = !this.alt; anim(this.e, this.alt ? "haazareth.cast" : "haazareth.cast2"); this.shout(this.e.dimension, 0.6);
    this.step(k, 11, () => { let a = V.up(chest(this.e), 0.3), y = x; const hit = new Set(); for (let i = 0; i < 3 && y && alive(y); i++) { bolt(x.dimension, a, chest(y), COL.doom, 0.24, 4); burst(x.dimension, "spark", chest(y), { color: COL.doom, count: 10 }); hurt(y, 11 - i * 2, this.e, { push: 0.3, kind: "magic" }); hit.add(y.id); a = chest(y); y = foes(x.dimension, a, 8, "doom").find((f) => !hit.has(f.id)); } });
  }
  gate(x) {
    const k = this.begin(34); this.rest("gate", 150); anim(this.e, "haazareth.conjure"); this.shout(this.e.dimension);
    const dim = x.dimension;
    this.step(k, 14, () => {
      if (!alive(x)) return;
      const p = { ...x.location }, big = x.typeId === "doom:sentinel";
      model(dim, V.up(p, 0.12), KIND.sigil, { hue: HUE.doom, radius: 2.2, ticks: 18 });
      sound(dim, "doom.hero.portal", p, 1, 0.8);
      const top = V.up(p, 10);
      if (!big && free(dim, top, 2)) { x.teleport(top); model(dim, V.up(top, 2.4), KIND.portal, { hue: HUE.doom, radius: 1.3, ticks: 16, yaw: this.e.getRotation().y }); brain(x)?.interrupt(30); this.step(k, 15, () => { if (!alive(x)) return; slam(dim, x.location, COL.doom, 3.2); impact(dim, V.up(x.location, 0.5), COL.doom, 1.3); hurt(x, 20, this.e, { heavy: true, kind: "magic" }); }); }
      else { hurt(x, 20, this.e, { kind: "magic" }); burst(dim, "crackle", chest(x), { color: COL.doom, count: 14, size: 1.6 }); }
    });
  }
  /** Three gates open around the target and fire inward. */
  volley(x) {
    const k = this.begin(40), dim = x.dimension, y0 = rand(0, 6.28); this.rest("volley", 110); anim(this.e, "haazareth.conjure"); this.shout(this.e.dimension);
    const at = [0, 1, 2].map((i) => V.add(x.location, { x: Math.sin(y0 + i * 2.094) * 4.6, y: 2.2 + (i % 2) * 0.8, z: Math.cos(y0 + i * 2.094) * 4.6 }));
    at.forEach((g, i) => { this.step(k, 6 + i * 3, () => { model(dim, g, KIND.portal, { hue: HUE.doom, radius: 0.8, ticks: 34, yaw: V.yaw(V.dirFlat(g, x.location)) }); sound(dim, "doom.doom.blink", g, 0.6, 1.3); }); for (const s of [18, 28]) this.step(k, s + i * 3, () => { if (!alive(x) || V.dist(x.location, g) > 16) return; bolt(dim, g, chest(x), COL.doom, 0.22, 3); burst(dim, "spark", chest(x), { color: COL.doom, count: 6 }); hurt(x, 6, this.e, { from: g, push: 0.2, kind: "magic" }); }); });
  }
  /** The ground takes hold of everyone standing on it. */
  mire(x) {
    const k = this.begin(46), dim = x.dimension, c = ground(dim, x.location, 12, 2) ?? { ...x.location }; this.rest("mire", 240); anim(this.e, "haazareth.invoke"); this.shout(this.e.dimension);
    model(dim, V.up(c, 0.1), KIND.sigil, { hue: HUE.doom, radius: 5, ticks: 62, critical: true });
    this.step(k, 21, () => { sound(dim, "doom.doom.halt", c, 1, 0.7); ring(dim, V.up(c, 0.2), COL.doom, 5, 12, true); for (const f of foes(dim, c, 5.2, "doom")) { hurt(f, 14, this.e, { pierce: true, kind: "magic" }); brain(f)?.interrupt?.(38); try { f.addEffect("slowness", 60, { amplifier: 4, showParticles: false }); } catch { /* gone */ } for (let i = 0; i < 3; i++) bolt(dim, V.add(f.location, { x: rand(-1.6, 1.6), y: 0, z: rand(-1.6, 1.6) }), chest(f), COL.doom, 0.16, 3, true); } });
  }
  // ---- Amethyst: "limb generation" is a reported power. Spectral arms, and the earth answering like one.
  arms(x) {
    const k = this.begin(56), dim = this.e.dimension; this.rest("arms", 74); this.lunge = true; this.shout(dim);
    const blow = (dmg, r, lift) => { const at = alive(x) && V.dist(x.location, this.e.location) < 7 ? x.location : V.mad(this.e.location, V.fromYaw(this.e.getRotation().y), 3); slam(dim, at, COL.amethyst, r); sound(dim, "doom.hero.hammer", at, 0.9, 0.7); for (const f of foes(dim, at, r, "doom")) hurt(f, dmg, this.e, { from: this.e.location, push: lift * 3, lift, heavy: true, kind: "arms" }); };
    this.step(k, 6, () => { prop(this.e, "charged", true); anim(this.e, "haazareth.spectral"); });
    this.step(k, 26, () => { blow(13, 3.8, 0.2); anim(this.e, "haazareth.spectral"); });
    this.step(k, 46, () => { this.lunge = false; blow(19, 4.6, 0.6); });
    this.step(k, 54, () => prop(this.e, "charged", false));
  }
  grasp(x) {
    const k = this.begin(64), dim = x.dimension; this.rest("grasp", 230); prop(this.e, "charged", true); anim(this.e, "haazareth.channel"); this.shout(this.e.dimension);
    this.step(k, 10, () => brain(x)?.interrupt(30));
    for (let i = 10; i < 56; i += 6) this.step(k, i, () => { if (!alive(x) || V.dist(x.location, this.e.location) > 24) return; try { x.addEffect("slowness", 12, { amplifier: 5, showParticles: false }); } catch { /* gone */ } bolt(dim, V.up(chest(this.e), 0.3), chest(x), COL.amethyst, 0.2, 3); if (i % 12 === 10) hurt(x, 6, this.e, { pierce: true, kind: "magic" }); });
    this.step(k, 58, () => { prop(this.e, "charged", false); if (!alive(x) || V.dist(x.location, this.e.location) > 24) return; impact(dim, chest(x), COL.amethyst, 1.6, "doom.doom.ward_break"); hurt(x, 14, this.e, { push: 1.8, lift: 0.5, heavy: true, kind: "magic" }); });
  }
  spikes(x) {
    const k = this.begin(44), dim = x.dimension, a = { ...this.e.location }, d = V.dirFlat(a, x.location), l = V.flat(a, x.location); this.rest("spikes", 120); anim(this.e, "haazareth.conjure"); this.shout(this.e.dimension);
    for (let i = 0; i < 6; i++) { const g = ground(dim, V.mad({ ...a, y: x.location.y }, d, Math.max(1.6, l - 6) + i * 2.2), 10, 3); if (!g) continue; this.step(k, 6 + i * 2, () => telegraph(dim, g, 1.7, 12, HUE.amethyst)); this.step(k, 17 + i * 2, () => { for (let j = 0; j < 4; j++) burst(dim, "shard", V.up(g, 0.3 + j * 0.7), { color: COL.amethyst, count: 7, size: 1 }); sound(dim, "doom.doom.ward_break", g, 0.6, 1.3); ring(dim, V.up(g, 0.1), COL.amethyst, 1.8, 7); for (const f of foes(dim, g, 2, "doom")) hurt(f, 13, this.e, { from: g, push: 0.4, lift: 0.9, heavy: true, kind: "magic" }); }); }
  }
  hurl(x) {
    const k = this.begin(28), dim = x.dimension; this.rest("hurl", 60); anim(this.e, "haazareth.cast2"); this.shout(dim, 0.6);
    for (let i = 0; i < 3; i++) this.step(k, 10 + i * 3, () => { if (!alive(x)) return; const a = V.add(this.e.location, { x: rand(-1.2, 1.2), y: 2.2 + i * 0.3, z: rand(-1.2, 1.2) }), to = V.add(chest(x), V.mul(x.getVelocity(), 5)); fire(this.e, "debris", a, V.mul(V.norm(V.sub(to, a)), 1.3), { side: "doom", damage: 9, splash: 1.8, color: COL.amethyst, life: 45, push: 0.6, sound: "doom.doom.ward_break" }); });
  }
  shove(p, f) {
    const k = this.begin(24), dim = p.dimension; this.rest("shove", 150); tally("amethyst.shove"); anim(this.e, "haazareth.cast"); this.shout(dim);
    this.step(k, 6, () => { ring(dim, V.up(p.location, 0.3), COL.amethyst, 5, 9, true); sound(dim, "doom.doom.repulse", p.location, 0.8, 1.2); for (const y of foes(dim, p.location, 5, "doom")) { hurt(y, 8, this.e, { from: p.location, push: 2.8, lift: 0.5, heavy: true, kind: "magic" }); brain(y)?.interrupt?.(20); } if (alive(f)) bolt(dim, chest(this.e), chest(f), COL.amethyst, 0.2, 3); });
  }
  // ---- Heliodor: halo and falling light (Gameplay adaptation)
  flare(x) {
    const k = this.begin(22); this.rest("flare", 40); anim(this.e, "haazareth.cast"); this.shout(this.e.dimension, 0.6);
    this.step(k, 11, () => { if (!alive(x)) return; bolt(x.dimension, V.up(chest(this.e), 0.3), chest(x), COL.heliodor, 0.3, 2); impact(x.dimension, chest(x), COL.heliodor, 0.7, "doom.hero.fire"); hurt(x, 10, this.e, { push: 0.4, kind: "magic" }); try { x.setOnFire(2, true); } catch { /* immune */ } });
  }
  suns(x) {
    const k = this.begin(38), dim = x.dimension; this.rest("suns", 96); anim(this.e, "haazareth.conjure"); this.shout(this.e.dimension);
    for (let i = 0; i < 5; i++) this.step(k, 4 + i * 6, () => {
      if (!alive(x)) return;
      const g = ground(dim, V.add(V.add(x.location, V.mul(x.getVelocity(), 7)), i % 2 ? { x: rand(-2, 2), y: 0, z: rand(-2, 2) } : { x: 0, y: 0, z: 0 }), 12, 2) ?? x.location;
      telegraph(dim, g, 2.5, 13, HUE.heliodor);
      after(13, () => { if (!this.e.isValid) return; bolt(dim, V.up(g, 13), g, COL.heliodor, 0.6, 2); impact(dim, V.up(g, 0.5), COL.heliodor, 1.2, "doom.hero.fire"); for (const f of foes(dim, g, 2.7, "doom")) hurt(f, 11, this.e, { from: g, push: 0.5, lift: 0.3, kind: "magic" }); });
    });
  }
  /** One small sun, let go. */
  sunfall(x) {
    const k = this.begin(52), dim = x.dimension, g = ground(dim, x.location, 14, 2) ?? { ...x.location }, h = 15; this.rest("sunfall", 320); anim(this.e, "haazareth.invoke"); prop(this.e, "charged", true); this.shout(this.e.dimension, 1.4);
    telegraph(dim, g, 5.5, 40, HUE.heliodor);
    const sun = this.hold(model(dim, V.up(g, h), KIND.dome, { hue: HUE.heliodor, radius: 0.3, critical: true }));
    for (let i = 1; i < 40; i++) this.step(k, i, () => { sun?.set("radius", Math.min(2.4, i * 0.1)); if (i > 24) sun?.move(V.up(g, h * (1 - ((i - 24) / 16) ** 2))); if (i % 4 === 0) { glow(dim, V.up(g, i > 24 ? h * (1 - ((i - 24) / 16) ** 2) + 1 : h + 1), COL.heliodor, 3.4, 6, true); burst(dim, "ember", V.up(g, h), { color: COL.heliodor, count: 8, size: 2 }); } });
    this.step(k, 40, () => { this.letGo(); slam(dim, g, COL.heliodor, 5.8); impact(dim, V.up(g, 1), COL.heliodor, 3, "doom.doom.crash"); for (const f of foes(dim, g, 5.8, "doom")) { hurt(f, 30, this.e, { from: g, push: 1.8, lift: 0.7, heavy: true, kind: "magic" }); try { f.setOnFire(4, true); } catch { /* immune */ } brain(f)?.interrupt?.(24); } });
  }
  /** Doom casts; the coven answers on the same target. */
  answer(p, x) {
    if (this.falling || this.stunned || !this.ready("answer") || rite.on) return;
    if (this.busy) { this.debt = { p, x, until: now() + 60 }; return; }
    const k = this.begin(20), dim = p.dimension; this.rest("answer", 90); tally(this.name + ".answer"); this.target = x; anim(this.e, "haazareth.cast2"); this.shout(dim, 0.7);
    this.step(k, 11, () => { if (!alive(x)) return; bolt(dim, chest(this.e), chest(x), this.cfg.col, 0.3, 4, true); impact(dim, chest(x), this.cfg.col, 0.8, "doom.doom.ward_hit"); hurt(x, 12, this.e, { push: 0.4, lift: 0.1, kind: "magic" }); });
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
    for (let i = 0; i < 3; i++) bolt(dim, V.up(c, 16), chest(x), t[i].cfg.col, 0.5, 4, true);
    impact(dim, chest(x), COL.white, 3, "doom.doom.unmake"); ring(dim, V.up(c, 0.2), COL.doom, 7, 12, true); shake(dim, c, 0.7, 24, 0.4);
    hurt(x, 64, t[0].e, { pierce: true, kind: "rite" }); for (const f of foes(dim, c, 7, "doom")) if (f.id !== x.id) hurt(f, 24, t[1].e, { from: c, push: 1.6, lift: 0.5, heavy: true, kind: "rite" });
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
  for (const b of [e, h]) { b.interrupt(0); b.begin(20); anim(b.e, "haazareth.beckon"); b.shout(p.dimension); bolt(p.dimension, chest(b.e), chest(p), b.cfg.col, 0.24, 4, true); }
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
    raiseWard(p, { hue: HUE.heliodor, color: COL.heliodor, hp: 80, ticks: 120 }); heal(p, 12); s.safe = now() + 20;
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
  Object.assign(coven, { duty: "attend", from: now(), until: now() + 130, recent: ["weave"] }); // they gather around Doom before anyone wanders off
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
  setEcho((p, x) => { if (!x || !alive(x) || sovereign()?.id !== p.id) return; trio().forEach((b, i) => { if (b.e.dimension.id === p.dimension.id && V.dist(b.e.location, x.location) < 34) after(1 + i * 4, () => b.e.isValid && b.answer(p, x)); }); });
  every(4, () => { // the coven's shared idle duty
    const t = now(), p = sovereign();
    if (!p || t < coven.until) return true;
    const calm = trio().every((b) => !b.target), tired = st(p).power < 60 || hp(p).f < 0.8, next = !calm || coven.duty !== "attend" ? "attend" : tired && coven.recent.at(-1) !== "ritual" ? "ritual" : pick(["circle", "ritual", "watch", "weave"].filter((d) => !coven.recent.includes(d))); // a spent Doom is tended first
    if (next !== "attend") coven.recent = [coven.recent.at(-1), next]; // neither of the last two again, so no coven stands in one spot for long
    coven.duty = next; coven.from = t; coven.until = t + DUTY[next];
    for (const b of trio()) if (!b.busy && !b.target) prop(b.e, "charged", false);
    return true;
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
