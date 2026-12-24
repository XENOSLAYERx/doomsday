import { system, world } from "@minecraft/server";
import { ask, become, check, clearMobs, cmd, count, dim, dist, dummy, hp, log, near, player, report, set, tough, until, use, wait } from "./lib.js";
/** Walk the Grimoire one path at a time: "press" queues button indexes, "pages" returns what was built. */
export async function menus() {
  const p = await player("Victor", 0, 0); const walk = async (keys, w = 12) => { system.sendScriptEvent("doom:debug", "press " + keys); cmd(p, "doom:grimoire"); await wait(w); return ask("pages"); };
  let g = await walk("0", 60); check("without the armor the book offers only the Mantle", g.length === 1 && g[0].buttons.length === 1, g.map((x) => x.buttons)); check("that button suits you up", p.hasTag("doom_player"));
  g = await walk("x"); const root = g[0]; check("root page fits one thumb", root.buttons.length === 7, root.buttons);
  g = await walk("0 0", 120); check("summon the coven from the menu", (await ask("state")).trio.out, g.map((x) => x.title)); for (const [i, o] of [[0, "follow"], [1, "guard"], [2, "attack"], [3, "hold"]]) { await walk("0 " + i); const s = await ask("state"); check("coven order button: " + o, s.trio.order === o, s.trio.order); }
  g = await walk("0 5 x"); check("back returns to the root page", g.length === 3 && g[2].title === root.title, g.map((x) => x.title));
  set("power", 100); g = await walk("1 0 1", 110); check("raise a Sentinel from the menu", count("doom:sentinel") === 1, g.map((x) => x.title)); g = await walk("1 x"); log("sentinel page", JSON.stringify(g[1].buttons)); check("Sentinel page has orders, raise, allegiance, sleep", g[1].buttons.length === 8, g[1].buttons);
  for (const [i, o] of [[1, "guard"], [2, "attack"], [3, "hold"], [0, "follow"]]) { await walk("1 " + i); const s = await ask("state"); check("Sentinel order button: " + o, s.sentinels === o, s.sentinels); }
  for (const [b, i, a] of [[5, 1, 1], [1, 2, 2], [1, 0, 0]]) { await walk(`1 ${b} ${i}`); check("allegiance button " + i, dim().getEntities({ type: "doom:sentinel" })[0].getProperty("doom:allegiance") === a); } await walk("1 6"); await wait(4); check("sleep button", dim().getEntities({ type: "doom:sentinel" })[0].getProperty("doom:dormant") === true);
  g = await walk("2 4 x"); check("invasion frequency cycles", g.length === 3 && g[1].buttons[4] !== g[2].buttons[4], g.map((x) => x.buttons[4])); g = await walk("2 0 0", 60); check("invasion asks first, then starts", (await ask("state")).battle?.id === "scouts", g.map((x) => x.title)); g = await walk("2 0", 60); check("the same page calls it off", !(await ask("state")).battle, g[1].buttons);
  g = await walk("3 0 1"); check("founding warns and can be declined", !(await ask("state")).keep && g[2].buttons[1] === "Not yet", g.map((x) => x.title)); await walk("4"); await wait(4); check("flight button", (await ask("state")).players[0].fly === true); await walk("4");
  g = await walk("5 x"); const n = g[1].buttons.length - 1; let ok = n > 3; for (let i = 0; i < n; i++) { const c = await walk(`5 ${i} x`, 6); ok &&= c.length === 3 && c[2].body > 60; } check("every Codex page opens", ok, n);
  g = await walk("6 0"); check("settings save", p.isValid && g[1].title === "Settings"); await walk("6 off"); await wait(5); check("settings can take the armor off", !p.hasTag("doom_player"));
  world.afterEvents.playerButtonInput.subscribe((e) => log("button event", e.button, e.newButtonState)); p.jump(); await wait(4); log("simulated jump done");
  await report();
}
const flat = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
const W = ["emerald", "amethyst", "heliodor"].map((n) => "doom:haazareth_" + n);
const coven = () => W.map((t) => dim().getEntities({ type: t })[0]).filter(Boolean);
export async function trio() {
  const p = await player("Victor", 0, 0), o = { ...p.location }; await become(p); tough(p);
  cmd(p, "doom:haazareth summon"); await until(() => coven().length === 3, 160); await wait(40);
  check("trio arrives, one of each", W.every((t) => count(t) === 1), W.map(count));
  check("trio forms up beside and behind Doom", coven().every((w) => dist(w.location, p.location) < 7), coven().map((w) => dist(w.location, p.location).toFixed(1)));
  cmd(p, "doom:haazareth summon"); await wait(60); check("second summon is refused", coven().length === 3 && W.every((t) => count(t) === 1), W.map(count));
  p.teleport({ x: o.x + 20, y: o.y, z: o.z }); await wait(90); check("trio follows", coven().every((w) => dist(w.location, p.location) < 13), coven().map((w) => dist(w.location, p.location).toFixed(1)));
  cmd(p, "doom:haazareth hold"); await wait(8); const h = { ...p.location }; p.teleport({ x: o.x, y: o.y, z: o.z }); await wait(70); check("hold keeps their ground", coven().every((w) => flat(w.location, h) < 8), coven().map((w) => flat(w.location, h).toFixed(1)));
  cmd(p, "doom:haazareth follow"); await wait(90); check("follow recalls them", coven().every((w) => dist(w.location, p.location) < 13), coven().map((w) => dist(w.location, p.location).toFixed(1)));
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
  p.teleport({ x: o.x + 36, y: o.y, z: o.z }); const d0 = S().map((e) => flat(e.location, p.location)); await wait(170); const d1 = S().map((e) => flat(e.location, p.location)); check("Sentinels march after Doom", d1.every((d) => d < 24), { before: d0.map(Math.round), after: d1.map(Math.round) });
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
/** Idle duties, every spell in all three books, and the answer to Doom's own casting. */
export async function covenant() {
  const p = await player("Victor", 0, 0), o = { ...p.location }; await become(p); cmd(p, "doom:haazareth summon"); await until(() => coven().length === 3, 160);
  const seen = {}, place = coven().map(() => []); for (let i = 0; i < 90; i++) { await wait(10); set("power", 40); coven().forEach((w, j) => { place[j]?.push({ ...w.location }); const a = w.getProperty("doom:act") % 64; if (a) seen[a] = (seen[a] ?? 0) + 1; }); if ((await ask("moves"))["duty.ritual"] && i > 60) break; }
  const span = place.map((l) => Math.round(Math.max(...l.map((q) => dist(q, l[0]))))); check("idle witches move with purpose around a still Doom", span.every((d) => d > 4), span); check("they gesture, bow and cast while idle", Object.keys(seen).length >= 3, seen); check("a ritual is held", !!(await ask("moves"))["duty.ritual"]); check("they never abandon him", coven().every((w) => dist(w.location, p.location) < 22), coven().map((w) => Math.round(dist(w.location, p.location))));
  tough(p); p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false }); const foe = () => [[-3, 13], [3, 13], [0, 17]].map(([x, z]) => { const e = dim().spawnEntity("minecraft:warden", { x: o.x + x, y: o.y, z: o.z + z }); e.addEffect("slowness", 99999, { amplifier: 10, showParticles: false }); e.addEffect("weakness", 99999, { amplifier: 10, showParticles: false }); return e; });
  let l = foe(), t = 0, dealt = 0; const books = () => ask("moves").then((m) => ["emerald", "amethyst", "heliodor"].map((n) => Object.keys(m).filter((k) => k.startsWith(n + ".")).map((k) => k.split(".")[1])));
  for (; t < 700; t += 20) { await wait(20); if (t % 200 === 100) { set("power", 100); p.lookAtEntity(l.find((e) => e.isValid) ?? p); await use(p, "emerald_ray"); } if (l.every((e) => !e.isValid || hp(e) <= 0)) { dealt += 1500; l = foe(); } }
  dealt += l.reduce((a, e) => a + (e.isValid ? 500 - hp(e) : 500), 0); const b = await books(); check("every witch uses her whole book", b.every((x, i) => x.length >= [5, 5, 4][i]), b); check("they answer Doom's ray", b.every((x) => x.includes("answer")), b.map((x) => x.includes("answer"))); check("the coven is a real force", dealt / (t / 20) > 14, { dps: +(dealt / (t / 20)).toFixed(1) });
  clearMobs(); await report();
}
