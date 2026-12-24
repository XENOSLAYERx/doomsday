import { world } from "@minecraft/server";
import { ask, become, check, cmd, count, dim, dist, hp, log, player, report, tough, until, wait } from "./lib.js";
const G = () => dim().getEntities({ type: "doom:latverian_guard" }), S = () => dim().getEntities({ type: "doom:sentinel" });
async function founded(x = 0, z = 0) { const p = await player("Victor", x, z); await become(p); tough(p); cmd(p, "doom:latveria"); const k = await until(async () => (await ask("state"))?.keep, 700, 10); return { p, k: k ? (await ask("state")).keep : undefined }; }
async function until2(fn, max) { for (let t = 0; t < max; t += 10) { const v = await fn(); if (v) return v; await wait(10); } return undefined; }
async function setup(x, z) { const p = await player("Victor", x, z); await become(p); tough(p); cmd(p, "doom:latveria"); const k = await until2(async () => (await ask("state"))?.keep, 900); return { p, k }; }
export async function keep_found() {
  const { p, k } = await setup(0, 0); check("Doomstadt is founded", !!k, k); if (!k) return report(); await wait(40);
  check("floor meets the ground outside", Math.abs(k.y + 8 - p.location.y) < 1.5, [k.y + 8, p.location.y]);
  cmd(p, "doom:latveria"); await wait(5); check("a second founding only travels", JSON.stringify((await ask("state")).keep) === JSON.stringify(k)); await wait(80);
  log("at", JSON.stringify(p.location)); const t = dim().getEntities({ type: "doom:throne" }); check("one throne", t.length === 1, t.length); check("guards at every post", G().length === 12, G().length); check("three dormant Sentinels in the bays", S().length === 3 && S().every((e) => e.getProperty("doom:dormant")), S().map((e) => e.getProperty("doom:dormant")));
  await wait(60); check("guards stand on the walls, not below them", G().every((g) => g.isOnGround), G().filter((g) => !g.isOnGround).length); check("nothing suffocates", G().every((g) => hp(g) === 48) && S().every((s) => hp(s) >= 420));
  p.teleport({ x: t[0].location.x, y: t[0].location.y + 0.2, z: t[0].location.z + 2.5 }); await wait(10); t[0].getComponent("minecraft:rideable").addRider(p); cmd(p, "doom:haazareth summon"); await wait(170); const w = dim().getEntities({ families: ["haazareth"] }); check("the coven takes the throne stair", w.length === 3 && w.every((e) => e.location.z > t[0].location.z && dist(e.location, t[0].location) < 22), w.map((e) => dist(e.location, t[0].location).toFixed(1))); check("throne heals and keeps its rider", t[0].getComponent("minecraft:rideable").getRiders().length === 1);
  t[0].getComponent("minecraft:rideable").ejectRiders(); await wait(20); await report();
}
export async function keep_siege() {
  const { p, k } = await setup(0, 0); if (!check("Doomstadt is founded", !!k, k)) return report(); await wait(60);
  cmd(p, "doom:invasion scouts"); const h = () => dim().getEntities({ families: ["hero"] }); await until(() => h().length === 2, 200); const s0 = h().map((e) => ({ ...e.location })); for (const g of G()) g.remove(); await wait(60);
  check("infiltrators enter from the routes, away from Doom", s0.every((l) => dist(l, p.location) > 24), s0.map((l) => Math.round(dist(l, p.location)))); let br; const tr = []; for (let i = 0; i < 44 && !br; i++) { await wait(20); const s = await ask("state"); if (s.breached.length) br = s.breached; if (i % 6 === 0) tr.push(h().map((e) => [e.location.x - k.x, e.location.y - k.y, e.location.z - k.z].map(Math.round).join("/")).join(" ")); if (!s.battle) break; }
  check("undisturbed infiltrators reach and sabotage an objective", !!br, br ?? tr); for (const e of h()) { e.applyDamage(9999, { cause: "entityAttack" }); } await until(() => !h().length, 300); await wait(100); const s = await ask("state"); check("winning restores the works", s.breached.length === 0 && s.wins === 1, [s.breached, s.wins]); await report();
}
export async function wild_keep() { const { p, k } = await setup(0, 0); check("Doomstadt is founded on natural terrain", !!k, k ?? p.location); if (k) { await wait(80); check("garrison stands", G().length === 12 && S().length === 3, [G().length, S().length]); check("Sentinels stay in their bays", S().every((e) => Math.abs(e.location.y - (k.y + 8)) < 1.5), S().map((e) => e.location.y - k.y - 8)); } await report(); }
export async function persist() {
  const boot = (world.getDynamicProperty("t:boot") ?? 0) + 1; world.setDynamicProperty("t:boot", boot); log("boot", boot);
  const p = await player("Victor", 0, 0);
  if (boot === 1) {
    await become(p); cmd(p, "doom:haazareth summon"); await wait(80); cmd(p, "doom:raise standard"); await wait(90); cmd(p, "doom:sentinels guard"); await wait(10); cmd(p, "doom:haazareth hold"); await wait(10); dim().getEntities({ type: "doom:haazareth_heliodor" })[0].applyDamage(999, { cause: "entityAttack" }); await wait(60);
    dim().getEntities({ type: "doom:sentinel" })[0].applyDamage(60, { cause: "entityAttack" }); await wait(5); world.setDynamicProperty("t:hp", hp(dim().getEntities({ type: "doom:sentinel" })[0])); const s = await ask("state"); world.setDynamicProperty("t:down", s.trio.down.heliodor); check("state set before shutdown", s.sentinels === "guard" && s.trio.order === "hold", s.trio); await wait(40); return;
  }
  await wait(60); const s = await ask("state"), z = dim().getEntities({ type: "doom:sentinel" }); check("orders survive a restart", s.sentinels === "guard" && s.trio.order === "hold", [s.sentinels, s.trio.order]); check("no duplicated units after a restart", z.length === 1 && count("doom:haazareth_emerald") <= 1, [z.length, count("doom:haazareth_emerald")]);
  check("Sentinel damage and side survive", z[0] && Math.abs(hp(z[0]) - world.getDynamicProperty("t:hp")) < 1 && z[0].hasTag("doom_side"), [z[0] && hp(z[0]), world.getDynamicProperty("t:hp")]); check("witch recovery timer survives", s.trio.down.heliodor === world.getDynamicProperty("t:down"), s.trio.down);
  await become(p); await wait(30); check("Doom returns to command", (await ask("state")).sovereign === "Victor"); check("no stray effects left behind", count("doom:fx") === 0 && count("doom:projectile") === 0, [count("doom:fx"), count("doom:projectile")]); await report();
}
void founded;
