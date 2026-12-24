import { EquipmentSlot, ItemStack } from "@minecraft/server";
import { ask, become, check, clearMobs, count, dim, dist, dummy, hp, HOT, log, player, report, set, tough, until, use, wait } from "./lib.js";
export async function doom() {
  const p = await player("Victor", 0, 0), o = { ...p.location };
  check("welcome mantle given", !!(await until(() => { const c = p.getComponent("minecraft:inventory").container; for (let i = 0; i < c.size; i++) if (c.getItem(i)?.typeId === "doom:mantle") return true; }, 120)));
  const c = p.getComponent("minecraft:inventory").container; c.clearAll(); c.setItem(0, new ItemStack("minecraft:diamond", 3)); p.getComponent("minecraft:equippable").setEquipment(EquipmentSlot.Head, new ItemStack("minecraft:iron_helmet", 1));
  p.setItem(new ItemStack("doom:mantle", 1), 1, true); await wait(2); p.useItemInSlot(1); await wait(50);
  const eq = p.getComponent("minecraft:equippable");
  check("armor equipped", ["Head", "Chest", "Legs", "Feet"].every((s) => eq.getEquipment(EquipmentSlot[s])?.typeId.startsWith("doom:")), ["Head", "Chest", "Legs", "Feet"].map((s) => eq.getEquipment(EquipmentSlot[s])?.typeId));
  check("hotbar holds nine abilities", HOT.every((h, i) => c.getItem(i)?.typeId === "doom:" + h), Array.from({ length: 9 }, (_, i) => c.getItem(i)?.typeId));
  const all = Array.from({ length: c.size }, (_, i) => c.getItem(i)?.typeId);
  check("displaced items kept", all.includes("minecraft:diamond") && all.includes("minecraft:iron_helmet"), all.filter((x) => x && !x.startsWith("doom:")));
  check("health boosted", p.getComponent("minecraft:health").effectiveMax === 40, p.getComponent("minecraft:health").effectiveMax);
  const st = async () => (await ask("state")).players[0];
  // ray
  let m = dummy(o.x, o.y, o.z + 9); p.lookAtEntity(m); await wait(5); let h0 = hp(m);
  check("item use accepted", await use(p, "emerald_ray")); await wait(20);
  check("ray beam entity exists while channelling", count("doom:fx") === 1, count("doom:fx")); await wait(45);
  check("emerald ray damages over its channel", h0 - hp(m) >= 30, h0 - hp(m)); check("beam cleaned up", count("doom:fx") === 0, count("doom:fx"));
  check("ability costs power", (await st()).power < 100, (await st()).power);
  set("power", 100); await wait(30); h0 = hp(m); await use(p, "emerald_ray"); await wait(12); await use(p, "emerald_ray"); await wait(6); check("second tap stops the ray", count("doom:fx") === 0);
  clearMobs(); await wait(2);
  // repulse
  set("power", 100); m = dummy(o.x, o.y, o.z + 4, "minecraft:cow"); const v = dummy(o.x + 1, o.y, o.z + 4, "minecraft:piglin_brute"); p.lookAtEntity(v); await wait(4); let z0 = v.location.z; h0 = hp(v); await use(p, "repulse"); await wait(14);
  check("repulse launches foes", v.location.z - z0 > 1.5 && hp(v) < h0, { dz: v.location.z - z0, dmg: h0 - hp(v) }); check("repulse spares bystanders", hp(m) === 10, hp(m)); clearMobs();
  // missiles
  set("power", 100); const ms = [-5, 0, 5].map((x) => dummy(o.x + x, o.y, o.z + 14)); p.lookAtEntity(ms[1]); await wait(5); await use(p, "missiles"); await wait(9); log("missiles in flight", count("doom:projectile")); await wait(60);
  check("missiles split across targets", ms.filter((e) => hp(e) < 100).length === 3, ms.map((e) => 100 - hp(e))); check("projectiles cleaned up", count("doom:projectile") === 0, count("doom:projectile")); clearMobs();
  // halt
  set("power", 60); const a = dim().spawnEntity("minecraft:husk", { x: o.x, y: o.y, z: o.z + 2 }); p.lookAtEntity(a); await wait(8); h0 = hp(p); await use(p, "halt"); await wait(2); p.applyDamage(15, { cause: "entityAttack", damagingEntity: a }); await wait(4);
  check("halt negates a timed hit", hp(p) === h0, [h0, hp(p)]); check("halt staggers and hurts attacker", !a.isValid || hp(a) < 20, a.isValid ? hp(a) : "dead"); check("halt rewards power and Dominion", (await st()).dom > 0, await st()); clearMobs();
  await wait(20); h0 = hp(p); const b = dim().spawnEntity("minecraft:husk", { x: o.x, y: o.y, z: o.z + 2 }); p.applyDamage(10, { cause: "entityAttack", damagingEntity: b }); await wait(2); check("suit reduces damage outside the window", h0 - hp(p) > 1 && h0 - hp(p) < 8, h0 - hp(p)); clearMobs();
  // ward
  set("power", 100); await use(p, "ward"); await wait(6); h0 = hp(p); m = dummy(o.x, o.y, o.z + 3); p.applyDamage(20, { cause: "entityAttack", damagingEntity: m }); await wait(2); check("ward absorbs damage", hp(p) === h0 && (await st()).ward > 0 && (await st()).ward < 160, await st());
  await wait(215); check("ward ends with a burst", (await st()).ward === 0 && hp(m) < 100, hp(m)); clearMobs();
  // unmake
  set("power", 100); m = dummy(o.x, o.y, o.z + 6); await use(p, "unmake"); await wait(24); check("unmaking hits in radius", hp(m) < 100, hp(m)); clearMobs();
  // rune step
  set("power", 100); p.lookAtLocation({ x: o.x + 40, y: o.y + 1.6, z: o.z }); await wait(6); const s0 = { ...p.location }; m = dummy(s0.x - 2, s0.y, s0.z); await use(p, "rune_step"); await wait(3); const moved = dist(p.location, s0); await wait(18);
  check("rune step moves Doom forward", moved > 6 && moved < 22, moved); check("departure rune detonates", hp(m) < 100, hp(m)); clearMobs();
  // cooldown + refusal
  set("power", 100); const pw = (await st()).power; await use(p, "rune_step"); await wait(2); check("cooldown refuses a second cast", Math.abs((await st()).power - pw) < 6, [(await st()).power, pw]);
  set("power", 2); await wait(100); set("power", 2); const bef = await ask("moves"); await use(p, "repulse"); await wait(3); check("no power, no cast", (await ask("moves"))["doom.repulse"] === bef["doom.repulse"]);
  await wait(60); check("power regenerates", (await st()).power > 10, (await st()).power);
  // incursion
  set("dominion", 100); const pack = [0, 3, -3].map((x) => dummy(p.location.x + 12, o.y, o.z + x)); p.lookAtEntity(pack[0]); await wait(5); p.isSneaking = true; await wait(2); await use(p, "grimoire"); await wait(3); p.isSneaking = false; await wait(150);
  check("incursion hits the pack hard", pack.every((e) => !e.isValid || hp(e) < 70), pack.map((e) => (e.isValid ? hp(e) : 0))); check("incursion spends Dominion", (await st()).dom < 60, (await st()).dom); clearMobs();
  // fall immunity, mask upkeep
  h0 = hp(p); p.applyDamage(30, { cause: "fall" }); await wait(2); check("no fall damage in armor", hp(p) === h0);
  eq.setEquipment(EquipmentSlot.Head, undefined); await wait(45); check("missing armor restores itself", eq.getEquipment(EquipmentSlot.Head)?.typeId === "doom:helm");
  // flight via real jump input
  p.jump(); await wait(3); p.jump(); await wait(12); let f = await st(); log("flight after simulated double jump", JSON.stringify(f));
  // death keeps kit
  tough(p); p.kill(); await wait(10); p.respawn(); await wait(40); check("kit survives death", eq.getEquipment(EquipmentSlot.Chest)?.typeId === "doom:chest" && HOT.every((x) => Array.from({ length: c.size }, (_, i) => c.getItem(i)?.typeId).includes("doom:" + x)), eq.getEquipment(EquipmentSlot.Chest)?.typeId ?? "none");
  check("health boost returns after death", !!(await until(() => p.getComponent("minecraft:health").effectiveMax === 40, 60)));
  p.runCommand("doom:remove"); await wait(5); check("armor comes off cleanly", !eq.getEquipment(EquipmentSlot.Chest) && p.getComponent("minecraft:health").effectiveMax === 20, p.getComponent("minecraft:health").effectiveMax);
  await report();
}
/** The stronger half of the kit: sneak versions, the dive, the hand that closes, the third punch. */
export async function powers() {
  const p = await player("Victor", 0, 0), o = { ...p.location }; await become(p); const big = (x, z) => { const e = dim().spawnEntity("minecraft:warden", { x: o.x + x, y: o.y, z: o.z + z }); e.addEffect("slowness", 99999, { amplifier: 10, showParticles: false }); e.addEffect("weakness", 99999, { amplifier: 10, showParticles: false }); return e; }, moves = () => ask("moves");
  tough(p); p.addEffect("resistance", 99999, { amplifier: 4, showParticles: false }); const sneak = async (id) => { p.isSneaking = true; await wait(2); await use(p, id); await wait(2); p.isSneaking = false; }, full = () => set("power", 100), lost = (e) => (e.isValid ? Math.round(500 - hp(e)) : 500);
  full(); set("fly", 1); await wait(4); p.teleport({ x: o.x, y: o.y + 13, z: o.z }); await wait(12); const y1 = p.location.y - o.y; let l = [big(p.location.x - o.x, p.location.z - o.z + 3)]; await wait(3); p.lookAtLocation({ x: p.location.x, y: o.y, z: p.location.z + 2 }); await wait(3); await use(p, "repulse"); await wait(40); check("Repulse in flight becomes a dive", (await moves())["doom.meteor"] === 1 && y1 > 3 && p.isOnGround && lost(l[0]) > 20 && hp(p) === 40, { y1, dealt: lost(l[0]), hp: hp(p) }); clearMobs(); p.teleport(o); await wait(50);
  l = [big(-7, 9), big(7, 9), big(0, -10)]; await wait(4); full(); await sneak("emerald_ray"); await wait(95); check("Emerald Storm strikes on every side", l.every((e) => lost(e) >= 17), l.map(lost)); clearMobs(); await wait(5);
  l = [-5, 0, 5].map((x) => dummy(o.x + x, o.y, o.z + 11, "minecraft:piglin_brute")); p.lookAtEntity(l[1]); await wait(4); const gap = dist(l[0].location, l[2].location); full(); await sneak("repulse"); await wait(22); const g1 = l[0].isValid && l[2].isValid ? dist(l[0].location, l[2].location) : 0; await wait(20); check("Tyrant's Crush gathers and breaks a crowd", g1 < gap - 4 && l.every((e) => !e.isValid || hp(e) < 30), { gap, g1, hp: l.map((e) => (e.isValid ? hp(e) : 0)) }); clearMobs(); await wait(5);
  l = [dummy(o.x, o.y, o.z + 10, "minecraft:piglin_brute")]; p.lookAtEntity(l[0]); await wait(4); full(); await sneak("halt"); let up = 0; for (let i = 0; i < 24; i++) { await wait(1); if (l[0].isValid) up = Math.max(up, l[0].location.y - o.y); } await wait(14); check("Iron Grip lifts and slams", up > 1.5 && (!l[0].isValid || hp(l[0]) < 25), { up, hp: l[0].isValid ? hp(l[0]) : 0 }); clearMobs(); await wait(170);
  l = [big(0, 6)]; p.lookAtEntity(l[0]); await wait(4); full(); const s0 = (await moves())["doom.seize"] ?? 0; await use(p, "halt"); await wait(50); check("an unanswered Halt takes hold instead", ((await moves())["doom.seize"] ?? 0) === s0 + 1 && lost(l[0]) > 8, lost(l[0])); clearMobs(); await wait(5);
  l = [dummy(o.x, o.y, o.z + 2.2)]; p.lookAtEntity(l[0]); await wait(4); p.selectedSlotIndex = 8; for (let i = 0; i < 3; i++) { p.attackEntity(l[0]); await wait(13); } const m = await moves(); check("the third blow breaks the ground", m["doom.finisher"] === 1 && 100 - hp(l[0]) > 30, { n: m["doom.finisher"], dealt: 100 - hp(l[0]) }); clearMobs(); await wait(5);
  p.teleport(o); full(); await use(p, "ward"); await wait(6); l = [big(0, 5)]; await wait(3); for (let i = 0; i < 4; i++) { p.applyDamage(20, { cause: "entityAttack", damagingEntity: l[0] }); await wait(12); } check("the Ward strikes back", lost(l[0]) >= 27, lost(l[0])); clearMobs();
  await report();
}
