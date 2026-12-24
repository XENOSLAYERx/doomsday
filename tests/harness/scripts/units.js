import { world } from "@minecraft/server";
import { ask, become, check, clearMobs, cmd, count, dim, dist, dummy, hp, log, near, player, report, set, tough, until, use, wait } from "./lib.js";
export async function probe() {
  const p = await player("Victor", 0, 0), o = { ...p.location }; await become(p);
  world.beforeEvents.playerInteractWithEntity.subscribe((v) => log("before interact", v.target.typeId)); world.afterEvents.playerInteractWithEntity.subscribe((v) => log("after interact", v.target.typeId));
  const e = dim().spawnEntity("doom:sentinel", { x: o.x + 4, y: o.y, z: o.z }); await wait(12); log("state", e.getProperty("doom:allegiance"), dorm(e), JSON.stringify(e.location), p.getTags());
  for (let i = 0; i < 3; i++) { p.lookAtEntity(e); await wait(4); log("returned", p.interactWithEntity(e)); await wait(8); log("then", e.getProperty("doom:allegiance"), dorm(e)); p.teleport({ x: o.x + 1 + i * 0.5, y: o.y, z: o.z }); }
  p.selectedSlotIndex = 8; p.setItem(undefined, 8, true); await wait(3); log("empty hand", p.interactWithEntity(e), p.interact()); await wait(8); log("then", e.getProperty("doom:allegiance"), dorm(e));
}
const flat = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
const W = ["emerald", "amethyst", "heliodor"].map((n) => "doom:haazareth_" + n);
const coven = () => W.map((t) => dim().getEntities({ type: t })[0]).filter(Boolean);
export async function trio() {
  const p = await player("Victor", 0, 0), o = { ...p.location }; await become(p); tough(p);
  cmd(p, "doom:haazareth summon"); await until(() => coven().length === 3, 160); await wait(40);
  check("trio arrives, one of each", W.every((t) => count(t) === 1), W.map(count));
  check("trio forms up beside and behind Doom", coven().every((w) => dist(w.location, p.location) < 5), coven().map((w) => dist(w.location, p.location).toFixed(1)));
  cmd(p, "doom:haazareth summon"); await wait(60); check("second summon is refused", coven().length === 3 && W.every((t) => count(t) === 1), W.map(count));
  p.teleport({ x: o.x + 20, y: o.y, z: o.z }); await wait(90); check("trio follows", coven().every((w) => dist(w.location, p.location) < 6), coven().map((w) => dist(w.location, p.location).toFixed(1)));
  cmd(p, "doom:haazareth hold"); await wait(8); const h = { ...p.location }; p.teleport({ x: o.x, y: o.y, z: o.z }); await wait(70); check("hold keeps their ground", coven().every((w) => flat(w.location, h) < 8), coven().map((w) => flat(w.location, h).toFixed(1)));
  cmd(p, "doom:haazareth follow"); await wait(90); check("follow recalls them", coven().every((w) => dist(w.location, p.location) < 6), coven().map((w) => dist(w.location, p.location).toFixed(1)));
  const m = dummy(o.x, o.y, o.z + 12); await wait(200); check("coven attacks a threat", !m.isValid || hp(m) < 60, m.isValid ? hp(m) : "dead"); clearMobs(); await wait(20);
  const cow = dim().spawnEntity("minecraft:cow", { x: o.x + 3, y: o.y, z: o.z + 5 }); await wait(80); check("bystanders are ignored", cow.isValid && hp(cow) === 10); clearMobs();
  const w0 = coven()[0]; p.removeEffect("regeneration"); p.applyDamage(6, { cause: "entityAttack", damagingEntity: w0 }); await wait(2); check("witches cannot hurt Doom", hp(p) === 40, hp(p));
  w0.applyDamage(900, { cause: "entityAttack" }); await wait(50); const s = await ask("state"); check("a fallen witch leaves and starts recovering", count(W[0]) === 0 && s.trio.down.emerald > Date.now(), s.trio);
  dim().spawnEntity(W[1], { x: o.x, y: o.y, z: o.z + 6 }); await wait(6); check("duplicate witch dissolves", count(W[1]) === 1, count(W[1]));
  p.addTag("x"); cmd(p, "doom:haazareth return"); await wait(60); check("dismiss clears the field", coven().length === 0, coven().length);
  await report();
}
const S = () => dim().getEntities({ type: "doom:sentinel" }), dorm = (e) => e.getProperty("doom:dormant");
export async function sentinel_raise() {
  const p = await player("Victor", 0, 0), o = { ...p.location }; await become(p);
  p.lookAtLocation({ x: o.x, y: o.y + 1.6, z: o.z + 30 }); await wait(4); await use(p, "raise"); await wait(110);
  check("ability raises one battle-damaged Sentinel", S().length === 1 && S()[0].getProperty("doom:variant") === 1, S().map((e) => e.getProperty("doom:variant")));
  check("it serves Doom and is awake", S()[0].hasTag("doom_side") && !dorm(S()[0])); check("it is the size of a building", S()[0].getAABB().extent.y * 2 > 8.5);
  cmd(p, "doom:raise standard"); await wait(40); p.teleport({ x: o.x, y: o.y, z: o.z - 12 }); await wait(10); cmd(p, "doom:raise heavy"); await wait(90); check("variants have distinct health", new Set(S().map(hp)).size === 3, S().map((e) => [e.getProperty("doom:variant"), hp(e)]));
  cmd(p, "doom:raise standard"); await wait(40); check("cap of three holds", S().length === 3, S().length);
  p.teleport({ x: o.x + 36, y: o.y, z: o.z }); const d0 = S().map((e) => flat(e.location, p.location)); await wait(170); const d1 = S().map((e) => flat(e.location, p.location)); check("Sentinels march after Doom", d1.every((d) => d < 16), { before: d0.map(Math.round), after: d1.map(Math.round) });
  const w = dummy(p.location.x, o.y, p.location.z + 20); await wait(200); check("Sentinels engage a threat", !w.isValid || hp(w) < 60, w.isValid ? hp(w) : "dead"); clearMobs();
  cmd(p, "doom:sentinels guard"); await wait(5); const g = { ...p.location }; p.teleport(o); await wait(80); check("guard holds the post", S().every((e) => flat(e.location, g) < 18), S().map((e) => Math.round(flat(e.location, g))));
  await report();
}
export async function sentinel_side() {
  const p = await player("Victor", 0, 0), o = { ...p.location }; await become(p);
  p.lookAtLocation({ x: o.x, y: o.y + 1.6, z: o.z + 30 }); cmd(p, "doom:raise standard"); await wait(40); p.teleport({ x: o.x, y: o.y, z: o.z - 13 }); await wait(10); cmd(p, "doom:raise standard"); await wait(90);
  cmd(p, "doom:allegiance neutral"); await wait(5); check("neutral units take no side", S().length === 2 && S().every((e) => !e.hasTag("doom_side") && !e.hasTag("rogue_side")));
  p.teleport({ x: S()[0].location.x, y: o.y, z: S()[0].location.z + 14 }); let h0 = hp(p); await wait(80); check("neutral Sentinels stay passive", hp(p) >= h0, [h0, hp(p)]);
  cmd(p, "doom:allegiance hostile"); await wait(5); check("hostile Sentinels change side and eye colour", S().every((e) => e.hasTag("rogue_side") && e.getProperty("doom:allegiance") === 1)); const hs = []; for (let i = 0; i < 24; i++) { await wait(10); hs.push(Math.round(hp(p))); }
  check("hostile Sentinels hurt a Doom who stands still", Math.min(...hs) < h0 - 4, hs.join(",")); if (hp(p) <= 0) p.respawn(); tough(p); p.addEffect("resistance", 9999, { amplifier: 4 });
  cmd(p, "doom:allegiance doom"); await wait(8); check("allegiance returns", S().every((e) => e.hasTag("doom_side")));
  const v = S()[0]; v.applyDamage(5000, { cause: "entityAttack" }); await wait(30); check("destruction plays out before removal", v.isValid); await wait(80); check("wreck is removed", !v.isValid && S().length === 1, S().length);
  cmd(p, "doom:sentinels return"); await wait(12); check("return puts them to sleep", S().every(dorm)); h0 = hp(S()[0]); S()[0].applyDamage(50, { cause: "entityAttack" }); await wait(2); check("dormant machines ignore damage", hp(S()[0]) === h0);
  p.teleport({ x: S()[0].location.x, y: o.y, z: S()[0].location.z - 12 }); await wait(5); cmd(p, "doom:raise damaged"); await wait(70); check("raise wakes sleeping Sentinels first", S().length === 1 && !dorm(S()[0]), S().map(dorm));
  world.beforeEvents.playerInteractWithEntity.subscribe((v) => log("before interact", v.target.typeId)); world.afterEvents.playerInteractWithEntity.subscribe((v) => log("after interact", v.target.typeId));
  const e = dim().spawnEntity("doom:sentinel", { x: p.location.x + 20, y: o.y, z: p.location.z }); await wait(8); check("spawn-egg Sentinel is neutral and dormant", e.getProperty("doom:allegiance") === 2 && dorm(e)); p.teleport({ x: e.location.x - 3, y: o.y, z: e.location.z }); await wait(4); p.lookAtEntity(e); await wait(4); log("interact returned", p.interactWithEntity(e)); await wait(40); check("touching it activates it for Doom", e.getProperty("doom:allegiance") === 0 && !dorm(e), [e.getProperty("doom:allegiance"), dorm(e)]);
  await report();
}
export async function flight() {
  const p = await player("Victor", 0, 0), o = { ...p.location }; await become(p);
  set("fly", 1); await wait(6); p.lookAtLocation({ x: o.x, y: o.y + 30, z: o.z + 30 }); p.move(0, 1); await wait(40); let s = (await ask("state")).players[0];
  check("flight lifts Doom", p.location.y > o.y + 2 && s.fly, { y: p.location.y - o.y, ...s }); check("flight drains power", s.power < 98, s.power); p.stopMoving();
  const y0 = p.location.y; await wait(30); check("hover holds height", Math.abs(p.location.y - y0) < 2.5, p.location.y - y0);
  set("fly", 0); await wait(70); check("landing is safe", p.isOnGround && hp(p) === 40, [p.isOnGround, hp(p)]);
  set("fly", 1); await wait(10); set("power", 1); await wait(20); s = (await ask("state")).players[0]; check("empty thrusters end flight", !s.fly, s);
  await report();
}
