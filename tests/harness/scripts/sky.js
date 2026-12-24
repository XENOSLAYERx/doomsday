import { world } from "@minecraft/server";
import { ask, become, check, cmd, dim, dist, hp, log, player, report, tough, until, wait } from "./lib.js";
const worlds = () => dim().getEntities({ type: "doom:world" }), anchors = () => dim().getEntities({ type: "doom:anchor" }), shards = () => dim().getEntities({ type: "doom:shardling" });
const sky = () => ask("sky");
async function open(p, how) { cmd(p, "doom:convergence " + how); await until(() => worlds().length >= 2, 60); }
const quiet = () => until(async () => !(await sky()).on, 400, 10);
/** Charge all three anchors: worlds approach, shardlings come, the sky holds. */
export async function sky_hold() {
  const p = await player("Victor", 0, 0); await become(p); tough(p); p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false });
  await open(p, "hold"); const w = worlds(); check("two or more worlds appear overhead", w.length >= 2 && w.every((e) => e.location.y > p.location.y + 25), w.map((e) => Math.round(e.location.y - p.location.y)));
  check("they are different worlds", new Set(w.map((e) => e.getProperty("doom:kind"))).size === w.length);
  await until(() => anchors().length === 3, 200); check("three anchors rise", anchors().length === 3); await wait(40);
  const r0 = w[0].getProperty("doom:radius"), d0 = dist(w[0].location, p.location); await wait(260);
  check("the worlds grow and come closer", w[0].getProperty("doom:radius") > r0 && dist(w[0].location, p.location) < d0, [r0, w[0].getProperty("doom:radius"), Math.round(d0), Math.round(dist(w[0].location, p.location))]);
  check("shardlings crawl out", !!(await until(() => shards().length, 200, 5)), shards().length); const h = p.getComponent("minecraft:health"); const a0 = anchors()[0]; a0.applyDamage(500, { cause: "entityAttack" }); await wait(4); check("anchors Doom is holding cannot be broken", a0.isValid);
  let n = 0;
  for (const a of anchors()) { p.teleport({ x: a.location.x + 2, y: a.location.y + 0.2, z: a.location.z }); const c0 = a.getProperty("doom:charge"); await wait(30); check("standing beside an anchor charges it", a.isValid && a.getProperty("doom:charge") > c0, a.isValid && a.getProperty("doom:charge")); await until(() => { for (const s of shards()) s.kill(); return !a.isValid || a.getProperty("doom:charge") >= 1; }, 700, 10); if (!n++) await ask("sky channel 90"); }
  check("three charged anchors end it", !!(await quiet())); const s = await sky(); check("the world remembers", s.laws.held === 1 && s.laws.merged === 0, s.laws); check("nothing is left behind", !worlds().length && !anchors().length && !shards().length, [worlds().length, anchors().length, shards().length]); log("HP", h.currentValue);
  await report();
}
/** Break the anchors: the worlds meet, and Doom writes laws. */
export async function sky_merge() {
  const p = await player("Victor", 0, 0); await become(p); tough(p); p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false }); await wait(5);
  const probe = []; for (let i = 0; i < 24; i++) { const x = (i % 6) * 5 - 12, z = Math.floor(i / 6) * 5 - 8, b = dim().getTopmostBlock({ x, z }); if (b) probe.push([b.location, b.typeId]); }
  await open(p, "merge"); await until(() => anchors().length === 3, 200); await wait(30);
  const a = anchors()[0]; p.teleport({ x: a.location.x + 6, y: a.location.y + 0.2, z: a.location.z }); await wait(10); const v = hp(p); void v;
  check("an anchor fights back with a marked pulse", !!(await until(() => dim().getEntities({ type: "doom:fx" }).some((e) => e.getProperty("doom:kind") === 0), 160, 2)));
  for (let i = 0; i < 40 && anchors().length; i++) { for (const x of anchors()) x.applyDamage(70, { cause: "entityAttack", damagingEntity: p }); await wait(6); } check("anchors can be broken", !anchors().length);
  const peak = { r: 0, gap: 999 }; await until(async () => { const w = worlds(); if (w.length > 1) { peak.r = Math.max(peak.r, w[0].getProperty("doom:radius")); peak.gap = Math.min(peak.gap, dist(w[0].location, w[1].location)); } return !(await sky()).on; }, 400, 4);
  check("the worlds swell and touch", peak.r > 14 && peak.gap < peak.r * 2, peak); check("Doom is alive and nothing remains", hp(p) > 0 && !worlds().length);
  check("no block was changed", probe.every(([l, t]) => dim().getBlock(l)?.typeId === t), probe.length); await wait(140); const s = await sky(); check("the merge is remembered", s.laws.merged === 1, s.laws); await report();
}
/** The timer running out while holding also makes the worlds meet; walking away or calling it off does not. Laws work and can be undone. */
export async function sky_laws() {
  const p = await player("Victor", 0, 0); await become(p); tough(p); p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false }); await open(p, "hold"); await until(() => anchors().length === 3, 200);
  cmd(p, "doom:convergence merge"); await wait(5); check("only one at a time", worlds().length < 5); cmd(p, "doom:convergence stop"); check("it can be called off", !!(await quiet()) && (await sky()).laws.held === 0);
  await ask("sky ticks 200"); await open(p, "hold"); await until(async () => (await sky()).ending, 700, 10); check("too slow: the worlds meet anyway", !!(await quiet()) && (await sky()).laws.merged === 1); await wait(170);
  const press = async (...b) => { cmd(p, "scriptevent doom:debug press " + b.join(" ")); };
  check("the laws are offered", (await ask("pages")).some((x) => x.title === "Laws of the World"));
  await press("2", "6", "2", "0", "3", "x"); cmd(p, "doom:grimoire"); await wait(30); const g = (await sky()).laws; check("a law can be chosen in the menu", g.hour === "night" && Math.abs(world.getTimeOfDay() - 18000) < 60, [g, world.getTimeOfDay(), await ask("pages")]);
  await report();
}
