import { world } from "@minecraft/server";
import { ask, become, check, cmd, count, dim, dist, hp, log, player, report, set, tough, until, wait } from "./lib.js";
const HERO = ["steve_rogers", "thor", "cyclops", "magneto", "reed_richards", "sue_storm", "johnny_storm", "ben_grimm", "gambit", "shuri", "quellan", "brasswick", "saffra_wren"];
const hero = (n) => dim().getEntities({ type: "doom:" + n })[0];
const team = () => HERO.map(hero).filter(Boolean);
const state = () => ask("state");
const strong = (p) => { tough(p); p.addEffect("resistance", 99999, { amplifier: 3, showParticles: false }); };
/** Bring a hero down in steps the way a fight would, so every phase threshold is crossed. */
async function grind(n, to = 0, step = 0.12) { let peak = 0; for (let i = 0; i < 40; i++) { const e = hero(n); if (!e?.isValid) break; const h = e.getComponent("minecraft:health"); if (h.currentValue / h.effectiveMax <= to + 0.001) break; e.applyDamage(h.effectiveMax * step, { cause: "entityAttack" }); await wait(12); peak = Math.max(peak, (await state()).battle?.phase ?? 0); if (!hero(n)?.isValid) break; } return peak; }
async function begin(id) { const p = await player("Victor", 0, 0); await become(p); strong(p); cmd(p, "doom:invasion " + id); return p; }
/** The arrival scene has finished and the named hero (or anyone) is in the fight. */
const landed = (n) => until(async () => { const b = (await state())?.battle; return b && !b.staging && b.heroes.length && (!n || b.heroes.includes(n)); }, 700, 10);
/** Watch one arrival from the first tick to the last. */
async function scene(p) {
  const r = { jet: 0, near: 999, path: 0, riders: 0, seen: new Set(), hurtDoom: false, ticks: 0, team: 0 }, h0 = hp(p); let last;
  await until(async () => (await state()).battle?.staging, 200, 2);
  for (; r.ticks < 700; r.ticks += 4) {
    const b = (await state()).battle, v = dim().getEntities({ type: "doom:vehicle" })[0];
    if (v) { r.jet = Math.max(r.jet, v.getProperty("doom:kind") + 1); r.near = Math.min(r.near, dist(v.location, p.location)); if (last) r.path += dist(v.location, last); last = { ...v.location }; r.riders = Math.max(r.riders, v.getComponent("minecraft:rideable")?.getRiders().length ?? 0); }
    if (!b?.staging) break;
    for (const e of team()) { if (!r.seen.has(e.typeId)) { r.seen.add(e.typeId); const k = hp(e); e.applyDamage(40, { cause: "entityAttack" }); r.shielded = (r.shielded ?? true) && hp(e) === k; } }
    if (hp(p) < h0) r.hurtDoom = true;
    await wait(3);
  }
  r.team = team().length; return { ...r, seen: r.seen.size, near: Math.round(r.near), path: Math.round(r.path) };
}
export async function arrivals() {
  const p = await begin("doomsday"); let r = await scene(p), t = team();
  check("the Quinjet flies in and lands", r.jet === 1 && r.path > 45, r); check("three heroes walk out while no one can hurt them or Doom", r.seen === 3 && r.shielded && !r.hurtDoom, r); check("the scene runs between six and twenty seconds", r.ticks > 120 && r.ticks < 400, r.ticks);
  check("they stand together, facing Doom", t.length === 3 && t.every((e) => dist(e.location, t[0].location) < 9 && dist(e.location, p.location) < 34 && e.isOnGround), t.map((e) => [e.typeId, Math.round(dist(e.location, p.location))])); await wait(130); check("the jet leaves", !dim().getEntities({ type: "doom:vehicle" }).length);
  cmd(p, "doom:invasion stop"); await until(() => !team().length, 200); await wait(20);
  cmd(p, "doom:invasion first_family"); r = await scene(p); check("the family rides in", r.jet === 3 && r.riders >= 1 && r.team === 2, r); cmd(p, "doom:invasion stop"); await until(() => !team().length, 200); await wait(20);
  cmd(p, "doom:invasion scouts"); r = await scene(p); check("the scouts drop from a passing jet", r.jet === 1 && r.team === 2 && team().every((e) => e.isValid && hp(e) > 200), r); cmd(p, "doom:invasion stop"); await until(() => !team().length, 200); await wait(20);
  cmd(p, "doom:invasion x_men"); await until(async () => (await state()).battle?.staging, 200, 2); await wait(30); p.isSneaking = true; const t0 = await until(async () => ((await state()).battle?.staging ? 0 : 1), 60, 2); p.isSneaking = false; check("one press skips the scene and the team is there", !!t0 && team().length === 2, team().length); await wait(40); check("skipping leaves Doom free to act", p.isValid && !dim().getEntities({ type: "doom:vehicle" }).some((v) => dist(v.location, p.location) < 6)); cmd(p, "doom:invasion stop"); await until(() => !team().length, 200);
  log("ARRIVE", JSON.stringify(await ask("moves"))); await report();
}
/** Pairs on the field long enough to use each other. */
export async function combos() {
  const p = await player("Victor", 0, 0), o = { ...p.location }; await become(p); tough(p); p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false });
  const want = [["steve_rogers", "cyclops", "cyclops.ricochet"], ["steve_rogers", "shuri", "shuri.launch_pad"], ["johnny_storm", "sue_storm", "johnny_storm.pressure_cooker"], ["gambit", "magneto", "gambit.charged_scrap"], ["ben_grimm", "reed_richards", "ben_grimm.fastball"]];
  for (const [a, b, mv] of want) {
    p.teleport(o); const l = [a, b].map((n, i) => dim().spawnEntity("doom:" + n, { x: o.x + i * 3 - 1.5, y: o.y, z: o.z + 13 })); const seen = await until(async () => (await ask("moves"))?.[mv], 340, 10); check(mv + " happens in a fight", !!seen); await wait(40); for (const e of l) if (e.isValid) e.remove(); await wait(10);
  }
  await report();
}
/** The two team attacks of the original heroes. */
export async function combos_b() {
  const p = await player("Victor", 0, 0), o = { ...p.location }; await become(p); tough(p); p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false });
  for (const [a, b, mv] of [["quellan", "brasswick", "quellan.harbour_light"], ["saffra_wren", "brasswick", "saffra_wren.lantern_kite"]]) {
    p.teleport(o); const l = [a, b].map((n, i) => dim().spawnEntity("doom:" + n, { x: o.x + i * 3 - 1.5, y: o.y, z: o.z + 13 })); const seen = await until(async () => (await ask("moves"))?.[mv], 500, 10); check(mv + " happens in a fight", !!seen); await wait(40); for (const e of l) if (e.isValid) e.remove(); await wait(10);
  }
  await report();
}
export async function battle_keepers() {
  await begin("keepers"); await landed(); check("the keeper and the courier come first", !!hero("brasswick") && !!hero("saffra_wren") && !hero("quellan"), team().map((e) => e.typeId));
  await wait(120); await grind("brasswick"); await grind("saffra_wren"); await landed("quellan"); check("Quellan answers", !!hero("quellan"));
  await wait(60); const ph = await grind("quellan", 0.25, 0.1); check("Quellan opens in three phases", ph === 3, ph); const seen = await until(async () => (await ask("moves"))?.["quellan.the_breaking"], 400, 10); check("in his last phase he lets go", !!seen, await ask("moves"));
  await grind("quellan"); await until(() => !team().length, 240); await wait(90); check("victory", (await state()).wins === 1); await report();
}
export async function battle_scouts() {
  const p = await begin("scouts"); await landed(); check("two infiltrators arrive", team().length === 2, team().map((e) => e.typeId));
  cmd(p, "doom:invasion x_men"); await wait(4); check("a second invasion is refused", (await state()).battle.id === "scouts");
  await wait(140); check("they fight without a fortress to sabotage", team().every((e) => dist(e.location, p.location) < 40), team().map((e) => Math.round(dist(e.location, p.location))));
  await grind("gambit"); await grind("shuri"); check("no victory while a hero stands", (await state()).wins <= 1); const s = await until(() => !dim().getEntities({ families: ["hero"] }).length, 200); check("field clears", !!s); await wait(90); const f = await state(); check("victory is recorded once", f.wins === 1 && !f.battle, { wins: f.wins, battle: f.battle });
  cmd(p, "doom:invasion scouts"); await wait(160); const b2 = await state(); cmd(p, "doom:invasion stop"); await wait(3); const b3 = await state(); log("stop", JSON.stringify([b2.battle, b2.wins, b3.battle, b3.wins, team().length])); await wait(120); check("invasion can be called off", !(await state()).battle && team().length === 0, team().length);
  await report();
}
export async function battle_xmen() {
  await begin("x_men"); await landed(); let most = 0; const id = setIntervalLike(() => { most = Math.max(most, team().length); });
  await wait(100); await grind("cyclops"); await landed("magneto"); check("Magneto answers when the raid breaks", !!hero("magneto")); 
  await wait(60); const ph = await grind("magneto"); check("Magneto passes through three phases", ph === 3, ph); await grind("gambit"); await until(() => !team().length, 200); await wait(90); check("victory", (await state()).wins === 1); check("never more than four heroes", most <= 4, most); id.stop(); await report();
}
function setIntervalLike(fn) { let on = true; (async () => { while (on) { try { fn(); } catch { /* */ } await wait(5); } })(); return { stop: () => { on = false; } }; }
export async function battle_family() {
  await begin("first_family"); await landed(); await wait(120); await grind("reed_richards"); await landed("ben_grimm"); check("Ben and Sue join the fight", !!hero("ben_grimm") && !!hero("sue_storm")); await wait(160);
  const ph = await grind("ben_grimm"); check("Ben has three phases", ph === 3, ph); await grind("sue_storm"); await grind("johnny_storm"); await until(() => !team().length, 200); await wait(90); check("victory", (await state()).wins === 1); await report();
}
export async function battle_doomsday() {
  const p = await begin("doomsday"); await landed("steve_rogers"); await wait(20); check("act I: Steve, Cyclops and Ben", ["steve_rogers", "cyclops", "ben_grimm"].every(hero), team().map((e) => e.typeId));
  const steve = hero("steve_rogers"); const a = await grind("steve_rogers", 0.27, 0.1); check("Steve changes phase", a >= 2, a); await until(async () => (await state()).battle?.act === 2, 200); await wait(30); check("Steve breaks off alive", steve.isValid && hp(steve) > 30, steve.isValid ? hp(steve) : "gone"); let ran = 0; await until(() => { if (!steve.isValid) return true; ran = Math.max(ran, dist(steve.location, p.location)); return false; }, 300); check("Steve runs from Doom before he leaves the field", !steve.isValid && ran > 18, Math.round(ran)); await grind("ben_grimm"); await grind("cyclops");
  await landed("magneto"); await wait(20); check("act II: Magneto leads", !!hero("magneto") && (await state()).battle.act === 2, (await state()).battle); const m = await grind("magneto", 0, 0.14); check("Magneto phases", m === 3, m);
  for (const n of ["johnny_storm", "sue_storm"]) await grind(n, 0, 0.2);
  await landed("thor"); await wait(20); check("act III: Thor and a returning Steve", !!hero("thor") && !!hero("steve_rogers"), team().map((e) => e.typeId)); const th = hero("thor"); check("Thor starts with Stormbreaker", th.getProperty("doom:armed") === true);
  await grind("thor", 0.6); await wait(30); check("phase 2 disarms and lifts him", th.getProperty("doom:armed") === false && th.getProperty("doom:airborne") === true); const t = await grind("thor", 0.2); await wait(20); check("phase 3 is the Odin-Force", t === 3, t); await wait(60);
  await grind("thor"); await until(async () => !(await state()).battle, 300); await wait(40); const f = await state(); check("DOOM REIGNS", f.wins === 1 && !f.battle, f.wins); await until(() => !team().length, 200); check("everyone left has gone", team().length === 0, team().length); check("Dominion is awarded", f.players[0].dom > 40, f.players[0].dom); void p; await report();
}
export async function battle_rush() { // ignore the companions and hunt only the bosses: the field must not fill up
  await begin("doomsday"); let most = 0; const id = setIntervalLike(() => { most = Math.max(most, team().length); }); await landed("steve_rogers"); await wait(20);
  await grind("steve_rogers", 0.27, 0.15); await landed("magneto"); await wait(20); await grind("magneto", 0, 0.2); await landed("thor"); await wait(20); const crowd = team().map((e) => e.typeId.slice(5)); await grind("thor", 0, 0.15);
  await until(async () => !(await state()).battle, 300); await wait(60); const s = await state(); check("defeating the bosses alone wins the battle", s.wins === 1, s.wins); check("at most four fight at once, plus one leaving", most <= 5, { most, crowd }); await until(() => !team().length, 200); check("surviving companions leave", !team().length, team().length); id.stop(); await report();
}
export async function battle_defeat() {
  const p = await player("Victor", 0, 0); await become(p); cmd(p, "doom:invasion scouts"); await landed(); check("three lives with one Doom", (await state()).battle.lives === 3, (await state()).battle.lives);
  for (let i = 0; i < 3; i++) { p.removeEffect("resistance"); await wait(70); p.kill(); await wait(12); log("lives", (await state()).battle?.lives ?? "over"); p.respawn(); await wait(50); if (i === 0) check("Doom steps back into the fight", team().some((e) => dist(e.location, p.location) < 30)); }
  const s = await state(); check("defeat is recorded", s.losses === 1 && !s.battle, { l: s.losses, b: s.battle }); await until(() => !team().length, 260); check("victors leave the field", !team().length, team().length); await report();
}
export async function battle_natural() { // no invulnerability: how long does a passive Doom live, and is damage readable rather than instant?
  const p = await player("Victor", 0, 0); await become(p); cmd(p, "doom:haazareth summon"); await wait(60); cmd(p, "doom:raise standard"); await wait(80); let deaths = 0, t0 = 0, firstDeath = 0, low = 40; world.afterEvents.entityDie.subscribe((e) => { if (e.deadEntity.id === p.id) deaths++; });
  cmd(p, "doom:invasion first_family"); await landed(); for (let i = 0; i < 150; i++) { await wait(5); t0 += 5; if (deaths && !firstDeath) firstDeath = t0; if (p.isValid && !deaths) low = Math.min(low, hp(p)); }
  const s = await state(); log("NATURAL", s.wins, "wins", JSON.stringify({ firstDeath, low, battle: s.battle, tps: s.tps, heroes: team().map((e) => [e.typeId.slice(5), Math.round(hp(e))]) }));
  check("escorts fight for Doom", team().some((e) => hp(e) < e.getComponent("minecraft:health").effectiveMax)); check("a passive Doom is not deleted in seconds", !firstDeath || firstDeath > 200, firstDeath); await report();
}
export async function multi() {
  const a = await player("Victor", 0, 0), b = await player("Kristoff", 6, 0), c = await player("Citizen", 12, 0); await become(a); await become(b); for (const x of [a, b]) tough(x);
  cmd(a, "doom:haazareth summon"); await wait(80); cmd(b, "doom:haazareth summon"); await wait(80); check("one coven for two Dooms", count("doom:haazareth_emerald") === 1 && count("doom:haazareth_heliodor") === 1); check("the first Doom is sovereign", (await state()).sovereign === "Victor", (await state()).sovereign);
  cmd(a, "doom:sentinels guard"); await wait(10); cmd(b, "doom:sentinels attack"); await wait(4); check("lieutenant cannot override a fresh order", (await state()).sentinels === "guard", (await state()).sentinels); await wait(215); cmd(b, "doom:sentinels attack"); await wait(4); check("lieutenant may command once the lock ends", (await state()).sentinels === "attack", (await state()).sentinels);
  await wait(10); cmd(c, "doom:sentinels hold"); await wait(3); check("a normal player cannot command", (await state()).sentinels === "attack", (await state()).sentinels);
  a.applyDamage(8, { cause: "entityAttack", damagingEntity: b }); await wait(2); check("Dooms cannot hurt each other", hp(a) === 40, hp(a));
  cmd(a, "doom:raise standard"); cmd(b, "doom:raise standard"); await wait(90); check("Sentinel cap is shared", count("doom:sentinel") <= 3 && count("doom:sentinel") >= 1, count("doom:sentinel"));
  a.disconnect(); await wait(60); cmd(b, "doom:sentinels follow"); await wait(6); const s = await state(); check("command passes on when the sovereign leaves", s.sovereign === "Kristoff" && s.sentinels === "follow", s.sovereign); check("coven survives the hand-over", count("doom:haazareth_emerald") === 1, count("doom:haazareth_emerald"));
  cmd(b, "doom:invasion scouts"); await landed(); check("lives scale with Dooms", (await state()).battle.lives === 3, (await state()).battle.lives); const h0 = hp(c); await wait(200); check("bystander player is not hunted", hp(c) >= h0 - 6, [h0, hp(c)]); await report();
}
export async function perf() {
  const ps = []; for (const [n, x] of [["Victor", 0], ["Kristoff", 6], ["Third", 12], ["Fourth", 18]]) { const p = await player(n, x, 0); await become(p); strong(p); ps.push(p); }
  cmd(ps[0], "doom:haazareth summon"); await wait(50); for (let i = 0; i < 3; i++) { cmd(ps[0], "doom:raise standard"); await wait(50); ps[0].teleport({ x: -14 * (i + 1), y: ps[0].location.y, z: 0 }); await wait(8); } ps[0].teleport({ x: 3, y: ps[0].location.y, z: 0 });
  cmd(ps[0], "doom:invasion doomsday"); await landed(); await wait(20); const tps = []; let t = Date.now(), fx = 0, sh = 0; for (let i = 0; i < 14; i++) { set("power", 100); for (const p of ps) { p.lookAtEntity(team()[0] ?? p); p.useItemInSlot(i % 7); } await wait(40); const n = Date.now(); tps.push(+(40000 / (n - t)).toFixed(1)); t = n; const s = await state(); fx = Math.max(fx, s.fx); sh = Math.max(sh, s.shots); t = Date.now(); }
  log("PERF", JSON.stringify({ tps, fx, shots: sh, entities: dim().getEntities({ families: ["doomsday"] }).length })); check("server keeps 19+ ticks per second in the largest battle", tps.reduce((a, b) => a + b) / tps.length > 19, tps); await report();
}
