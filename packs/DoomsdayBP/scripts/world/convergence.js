import { WeatherType, system, world } from "@minecraft/server";
import { COL, CONVERGE, HUE, KIND, SIDE } from "../config.js";
import { get, patch } from "../core/store.js";
import { V, after, alive, clamp, every, foes, ground, hurt, near, now, pick, players, rand, reach, report, say, steer } from "../core/util.js";
import { anim, bolt, burst, glow, impact, model, prop, ring, shake, sound, telegraph } from "../core/fx.js";
import { addDominion, note, st } from "../doom/state.js";
import { dooms, isDoom } from "../doom/suit.js";
import { battle } from "../heroes/director.js";
import { speak } from "../heroes/arrival.js";
import { Unit } from "../units/base.js";
import { denied, setSide } from "../units/command.js";
import { adopt, brain, register } from "../units/registry.js";
import { swarm } from "../units/shardling.js";
import { play } from "../ui/cinema.js";

/**
 * The Convergence: other worlds drift into the sky and fall toward this one. Three anchors keep them apart. Doom either charges the anchors
 * and turns the worlds away, or breaks them and lets the worlds meet. When worlds meet, Doom writes new laws. No terrain is ever changed.
 */
/** @type {any} */ let on;
export const convergence = () => on;
/** Called with the Doom who earned the right to rewrite the world. */
let reshape = (_p) => {}; export const setReshape = (f) => { reshape = f; };
const audience = (r = 130) => players().filter((p) => on && p.dimension.id === on.dim.id && V.dist(p.location, on.center) < r);
const lead = () => { const l = dooms().filter((p) => alive(p) && p.dimension.id === on.dim.id); return l.find((p) => p.id === on.by) ?? l[0]; };
const fog = (p, id, key) => { try { p.runCommand(`fog @s remove doom_${key}`); if (id) p.runCommand(`fog @s push doom:${id} doom_${key}`); } catch (e) { report("fog", e); } };
const title = (t, sub, hold = 60) => { for (const p of audience()) p.onScreenDisplay.setTitle(t, { fadeInDuration: 8, stayDuration: hold, fadeOutDuration: 16, subtitle: sub }); };

class Anchor extends Unit {
  constructor(e) { super(e, on?.hold === false ? "hero" : "doom"); setSide(e, on?.hold === false ? SIDE.hero : SIDE.doom); this.charge = 0; }
  tick(t) {
    if (!on) { this.e.remove(); return; }
    if (!on.anchors.includes(this)) return;
    if (t % 5 || on.ending) return;
    if (on.hold) this.fill(t); else this.guard();
  }
  /** Holding: a Doom beside the anchor pours power in. Two Dooms are faster; shardlings touching it slow the work. */
  fill(t) {
    if (this.charge >= 1) return;
    const e = this.e, hands = dooms().filter((p) => alive(p) && V.flat(p.location, e.location) < 5 && Math.abs(p.location.y - e.location.y) < 6), foul = near(e.dimension, e.location, 4.5, (x) => x.typeId === "doom:shardling").length;
    if (!hands.length) return;
    this.charge = clamp(this.charge + (5 * (1 + 0.5 * (hands.length - 1)) * (foul ? 0.4 : 1)) / CONVERGE.channel, 0, 1); prop(e, "charge", this.charge);
    if (t % 10 === 0) for (const p of hands) { bolt(e.dimension, V.up(p.location, 1.2), V.up(e.location, 2), foul ? COL.danger : COL.doom, 0.2, 3); note(p, foul ? "§cShardlings are fouling the anchor" : `§aAnchor ${Math.floor(this.charge * 100)}%`, 14); }
    if (this.charge >= 1) { sound(e.dimension, "doom.ui.ready", e.location, 2); glow(e.dimension, V.up(e.location, 2), COL.doom, 4, 14, true); on.done++; count(); }
  }
  /** Letting them meet: the anchor defends itself with slow, marked pulses. */
  guard() {
    if (!this.ready("pulse")) return;
    const e = this.e, p = dooms().filter((x) => alive(x) && V.dist(x.location, e.location) < 22)[0];
    if (!p) return;
    this.rest("pulse", 95); const c = ground(e.dimension, p.location, 24, 3); if (!c) return;
    telegraph(e.dimension, c, 3, 27, HUE.force); prop(e, "charged", true);
    this.step(this.token, 26, () => { prop(e, "charged", false); bolt(e.dimension, V.up(e.location, 3), c, COL.force, 0.4, 5, true); impact(e.dimension, V.up(c, 0.3), COL.force, 1.6); for (const f of foes(e.dimension, c, 3.2, "hero")) hurt(f, 9, e, { from: c, push: 0.7, lift: 0.35, heavy: true }); });
  }
  onHurt(ev, info, src) { if (on?.hold !== false) return false; super.onHurt(ev, info, src); after(1, () => { if (this.e.isValid) { const h = this.e.getComponent("minecraft:health"); prop(this.e, "charge", clamp(1 - h.currentValue / h.effectiveMax, 0, 1)); } }); return true; }
  fall() { const e = this.e; impact(e.dimension, V.up(e.location, 2), COL.force, 3.2, "doom.doom.crash"); ring(e.dimension, V.up(e.location, 0.3), COL.force, 12, 14, true); if (on) { on.done++; count(); } e.remove(); }
}
function count() {
  if (!on || on.ending) return;
  const left = on.anchors.length - on.done;
  for (const p of audience()) note(p, left ? `§f${left}§7 anchor${left > 1 ? "s" : ""} left` : on.hold ? "§aThe sky holds" : "§5Nothing holds them now", 60);
  if (left <= 0) after(20, () => (on?.hold ? repel() : collide()));
}

/** @param {"hold"|"merge"} intent */
export function begin(p, intent) {
  if (on) return "The worlds are already in the sky";
  if (battle()) return "Finish the battle first";
  if (p.dimension.id !== "minecraft:overworld") return "Only the overworld has a sky to fall";
  if (reach(p.dimension, p.getHeadLocation(), { x: 0, y: 1, z: 0 }, 40) < 39) return "Stand under open sky";
  const no = denied(p); if (no) return no;
  const dim = p.dimension, center = { ...p.location }, c = get("cosmos"), n = Math.min(4, 2 + Math.floor((c.held + c.merged) / 2)), yaw = p.getRotation().y;
  on = { by: p.id, hold: intent === "hold", dim, center, yaw, began: now(), anchors: [], worlds: [], done: 0, ending: false, k: 0, alone: 0 };
  for (const q of audience()) { fog(q, "omen", "omen"); q.playMusic("music.doom.boss", { loop: true, fade: 1 }); }
  sound(dim, "doom.ui.bell", center, 2, 0.7); shake(dim, center, 0.5, 60, 1.2);
  const kinds = [0, 1, 2, 3].sort(() => Math.random() - 0.5);
  for (let i = 0; i < n; i++) {
    const dir = V.fromYaw(yaw + (i - (n - 1) / 2) * 58), e = dim.spawnEntity("doom:world", spot(center, dir, CONVERGE.far, i), { initialPersistence: false });
    prop(e, "kind", kinds[i]); prop(e, "radius", 0.5); on.worlds.push({ e, dir, i });
  }
  scene(p); after(30, () => on && speak(dim, audience(), "doom", on.hold ? "They will break on me, or not at all." : "Come, then. I have need of new ground.", center, 64));
  after(56, () => title("§5§lTHE CONVERGENCE", on?.hold ? "§7Charge the anchors before the worlds arrive" : "§7Break the anchors and let the worlds meet", 70));
  after(120, () => on && raise());
  every(5, tick);
  return undefined;
}
const spot = (c, dir, d, i) => { const a = (0.72 + (i % 2) * 0.12); return { x: c.x + dir.x * d * Math.cos(a), y: Math.min(300, c.y + d * Math.sin(a)), z: c.z + dir.z * d * Math.cos(a) }; };
function scene(p) {
  for (const q of audience(60)) {
    const o = q.location, f = V.fromYaw(on.yaw), r = V.right(f), w = on.worlds[0].e, look = () => (w.isValid ? w.location : V.up(o, 30));
    if (q.id === p.id) anim(q, "player.raise");
    play(q, [{ at: V.add(V.mad(V.mad(o, f, -4.2), r, 1.6), { x: 0, y: 0.7, z: 0 }), to: V.add(V.mad(V.mad(o, f, -6), r, 2.4), { x: 0, y: 1, z: 0 }), look, ticks: 60 }, { at: V.add(V.mad(o, f, 12), { x: 0, y: 16, z: 0 }), to: V.add(V.mad(o, f, 17), { x: 0, y: 20, z: 0 }), look: () => V.lerp(on.worlds[0].e.location, on.worlds[1].e.location, 0.5), ticks: 56 }]);
  }
}
function raise() {
  for (let i = 0, t = 0; on.anchors.length < CONVERGE.anchors && t < 40; t++) {
    const g = ground(on.dim, V.mad(on.center, V.fromYaw(on.yaw + i * 120 + (t % 8) * 9), CONVERGE.ring - (t % 5)), 24, 12); i = on.anchors.length;
    if (!g || on.anchors.some((a) => V.dist(a.e.location, g) < 8)) continue;
    const e = on.dim.spawnEntity("doom:anchor", g, { initialPersistence: false });
    const a = /** @type {any} */ (brain(e) ?? adopt(e)); on.anchors.push(a); impact(on.dim, V.up(g, 1), COL.force, 1.6); bolt(on.dim, V.up(g, 26), g, COL.force, 0.5, 6, true);
  }
  on.live = now();
}
function tick() {
  if (!on) return false;
  const t = now(), c = CONVERGE;
  if (on.ending) return true;
  on.k = on.live ? clamp((t - on.live) / c.ticks, 0, 1) : 0;
  const grow = clamp((t - on.began) / 90, 0, 1);
  for (const w of on.worlds) if (w.e.isValid) { steer(w.e, V.mul(V.sub(spot(on.center, w.dir, c.far + (c.close - c.far) * on.k, w.i), w.e.location), 0.1), 1); prop(w.e, "radius", (c.small + (c.big - c.small) * on.k) * grow + 0.1); }
  if (!on.live) return true;
  if ((t - on.live) % c.broodGap < 5 && swarm(on.dim).length < c.brood) brood();
  if (t % 200 < 5) { shake(on.dim, on.center, 0.15 + on.k * 0.5, 70, 0.6); sound(on.dim, "doom.sentinel.hurt", on.center, 1 + on.k, 0.5); }
  for (const p of audience()) if (isDoom(p) && (st(p).note?.t ?? 0) < t) note(p, `§5Worlds ${Math.round(on.k * 100)}%§7  Anchors §f${on.done}/${on.anchors.length}`, 12);
  if (on.k >= 1) { if (on.hold) collide(); else drift("The anchors held. The worlds slide past."); return true; }
  on.alone = dooms().some((p) => p.dimension.id === on.dim.id && V.dist(p.location, on.center) < 120) ? 0 : on.alone + 1;
  if (on.alone > 180) drift("With Doom gone, the worlds slide past.");
  return true;
}
function brood() {
  const a = pick(on.anchors.filter((x) => x.e.isValid)); if (!a) return;
  const at = ground(on.dim, V.add(a.e.location, { x: rand(-6, 6), y: 0, z: rand(-6, 6) }), 12, 6); if (!at) return;
  model(on.dim, V.up(at, 0.1), KIND.portal, { hue: HUE.amethyst, radius: 1.1, ticks: 30 }); sound(on.dim, "doom.doom.blink", at, 0.9, 0.7);
  after(14, () => { if (on && !on.ending) for (let i = 0; i < 2; i++) on.dim.spawnEntity("doom:shardling", V.up(at, 0.4), { initialPersistence: false }); });
}
function clear() { for (const e of swarm(on.dim)) e.kill(); for (const a of on.anchors) if (a.e.isValid) a.e.remove(); }
function finish(wait) { const o = on; after(wait, () => { for (const w of o.worlds) if (w.e.isValid) w.e.remove(); for (const p of players()) { fog(p, undefined, "omen"); if (!battle()) p.stopMusic(); } if (on === o) on = undefined; }); }
/** Send every world one way for a while. */
function send(ticks, to, size) { const o = on, t0 = now(); every(1, () => { const k = (now() - t0) / ticks; for (const w of o.worlds) if (w.e.isValid) { if (k <= 0.02) { w.from = { ...w.e.location }; w.r = w.e.getProperty("doom:radius"); } if (w.from) { steer(w.e, V.sub(V.lerp(w.from, to(w), clamp(k * k, 0, 1)), w.e.location), 1); prop(w.e, "radius", clamp(w.r + (size - w.r) * clamp(k * k, 0, 1), 0.05, 40)); } } return k < 1; }); }
function drift(why) { on.ending = true; clear(); send(120, (w) => V.add(w.from, { x: w.dir.z * 70, y: 24, z: -w.dir.x * 70 }), 0.2); for (const p of audience()) say(p, "§7" + why); finish(130); }
function repel() {
  if (!on || on.ending) return;
  on.ending = true; const p = lead(), top = V.up(on.center, 24);
  for (const a of on.anchors) if (a.e.isValid) bolt(on.dim, V.up(a.e.location, 4), top, COL.doom, 0.7, 6, true);
  for (const q of audience(80)) play(q, [{ at: V.add(V.mad(q.location, V.fromYaw(on.yaw), -7), { x: 0, y: 1, z: 0 }), look: () => (on?.worlds[0].e.isValid ? on.worlds[0].e.location : top), track: true, ticks: 80 }]);
  sound(on.dim, "doom.doom.incursion", on.center, 2, 1.2); after(14, () => { ring(on.dim, top, COL.doom, 30, 20, true); shake(on.dim, on.center, 1, 80, 1); });
  send(100, (w) => V.add(w.from, { x: w.dir.x * 60, y: 40, z: w.dir.z * 60 }), 0.2); patch("cosmos", { held: get("cosmos").held + 1 });
  after(40, () => { title("§a§lTHE SKY HOLDS", "§7The worlds pass by"); if (p?.isValid) speak(on?.dim ?? p.dimension, players(), "doom", "This world is mine to end. No one else's.", p.location, 64); });
  for (const q of dooms()) { addDominion(q, 50); q.addExperience(300); }
  after(30, () => on && clear()); finish(130);
}
function collide() {
  if (!on || on.ending) return;
  on.ending = true; const p = lead(), dim = on.dim, hit = V.up(on.center, 46), c = on.center; clear();
  for (const q of audience(100)) {
    const o = q.location, f = V.fromYaw(on.yaw); st(q).safe = now() + 260;
    play(q, [{ at: V.add(V.mad(o, f, -5), { x: 0, y: 0.8, z: 0 }), to: V.add(V.mad(o, f, -7), { x: 0, y: 1.2, z: 0 }), look: V.lerp(o, hit, 0.6), ticks: 58 }, { at: V.add(V.mad(o, f, -30), { x: 0, y: 24, z: 0 }), to: V.add(V.mad(o, f, -36), { x: 0, y: 28, z: 0 }), look: hit, ticks: 52 }]);
    after(92, () => q.isValid && q.camera.fade({ fadeColor: COL.white, fadeTime: { fadeInTime: 0.7, holdTime: 1.6, fadeOutTime: 1.8 } }));
  }
  send(100, (w) => V.add(hit, { x: w.dir.x * 9, y: 0, z: w.dir.z * 9 }), 17); sound(dim, "doom.doom.incursion", c, 2, 0.6);
  for (let i = 0; i < 8; i++) after(20 + i * 10, () => { shake(dim, c, 0.3 + i * 0.12, 100, 0.7); burst(dim, "implode", V.up(c, 8), { color: COL.amethyst, count: 20, size: 12 }); });
  after(96, () => { sound(dim, "doom.doom.crash", c, 2, 0.6); shake(dim, c, 1.2, 140, 1.6); for (const x of near(dim, c, 40, (e) => e.typeId !== "minecraft:player" && foes(dim, e.location, 0.1, "doom").length > 0)) hurt(x, 60, p, { pierce: true, kind: "convergence" }); });
  patch("cosmos", { merged: get("cosmos").merged + 1 }); finish(118);
  after(150, () => { for (const q of players()) q.onScreenDisplay.setTitle("§f§lONE WORLD", { fadeInDuration: 10, stayDuration: 60, fadeOutDuration: 20, subtitle: "§7Someone must say what it is" }); });
  for (const q of dooms()) { addDominion(q, 100); q.addExperience(500); }
  after(230, () => { const q = p?.isValid ? p : dooms()[0]; if (q) { speak(dim, players(), "doom", "Then I will say it.", q.location, 50); reshape(q); } });
}
export function abandonSky(p) { const no = denied(p); if (no) return no; if (!on || on.ending) return "The sky is quiet"; drift("You turn from the sky. The worlds slide past."); return undefined; }

// ---- the laws Doom writes. All of them can be changed or put back at any time.
export const LAWS = {
  hour: { name: "The hour", pick: { natural: "Days pass as before", dawn: "Always first light", noon: "Always noon", night: "Always night" } },
  haze: { name: "The sky", pick: { none: "Clear, as before", law_emerald: "Emerald haze", law_ember: "Ember haze", law_violet: "Violet haze" } },
  gravity: { name: "Weight", pick: { natural: "As before", light: "Everyone leaps higher and lands softly" } },
  beasts: { name: "Monsters", pick: { natural: "As before", kneel: "They weaken and slow near Doom" } },
};
const HOUR = { dawn: 23200, noon: 6000, night: 18000 };
export const canReshape = () => get("cosmos").merged > 0;
export function decree(key, value) {
  if (!LAWS[key]?.pick[value]) return "No such law";
  const was = get("cosmos")[key]; patch("cosmos", { [key]: value });
  if (key === "hour" && was !== value) { world.gameRules.doDayLightCycle = value === "natural"; if (HOUR[value]) world.setTimeOfDay(HOUR[value]); if (value !== "natural") try { world.getDimension("overworld").setWeather(WeatherType.Clear); } catch { /* not loaded */ } }
  if (key === "haze") for (const p of players()) fog(p, value === "none" ? undefined : value, "law");
  for (const p of players()) { p.playSound("doom.ui.command"); say(p, `§5The world changes. §f${LAWS[key].name}§7: ${LAWS[key].pick[value]}`); }
  return undefined;
}
export function startConvergence() {
  register("doom:anchor", (e) => new Anchor(e));
  world.afterEvents.playerSpawn.subscribe(({ player: p, initialSpawn }) => { if (!initialSpawn) return; fog(p, on ? "omen" : undefined, "omen"); const h = get("cosmos").haze; fog(p, h === "none" ? undefined : h, "law"); });
  for (const e of world.getDimension("overworld").getEntities({ type: "doom:world" })) e.remove();
  system.runInterval(() => {
    const c = get("cosmos");
    for (const p of players()) try {
      if (c.gravity === "light" && alive(p)) { p.addEffect("jump_boost", 100, { amplifier: 2, showParticles: false }); if (!isDoom(p)) p.addEffect("slow_falling", 100, { amplifier: 0, showParticles: false }); }
      if (c.beasts === "kneel" && isDoom(p) && alive(p)) for (const m of near(p.dimension, p.location, 24, (x) => x.matches({ families: ["monster"] }))) { m.addEffect("weakness", 80, { amplifier: 1, showParticles: false }); m.addEffect("slowness", 80, { amplifier: 1, showParticles: false }); }
    } catch (e) { report("laws", e); }
  }, 60);
}
