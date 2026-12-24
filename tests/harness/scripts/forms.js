import { EquipmentSlot } from "@minecraft/server";
import { ask, become, check, clearMobs, cmd, dim, dist, dummy, hp, player, report, set, tough, until, use, wait } from "./lib.js";
const SLOTS = [["helm", EquipmentSlot.Head], ["chest", EquipmentSlot.Chest], ["legs", EquipmentSlot.Legs], ["boots", EquipmentSlot.Feet]];
const worn = (p) => { const e = p.getComponent("minecraft:equippable"); return SLOTS.map(([, s]) => e.getEquipment(s)?.typeId); };
const items = (p) => { const c = p.getComponent("minecraft:inventory").container; return Array.from({ length: c.size }, (_, i) => c.getItem(i)).filter((i) => i && i.typeId !== "doom:mantle"); };
const full = (f) => SLOTS.map(([k]) => `doom:${f}_${k}`);
const lost = (l) => l.map((e) => (e.isValid ? Math.round(100 - hp(e)) : 100));
const block = (o) => { const out = []; for (let x = -4; x <= 4; x++) for (let z = 0; z <= 24; z += 2) for (const y of [-1, 0, 1]) out.push(dim().getBlock({ x: o.x + x, y: o.y + y, z: o.z + z })?.typeId); return out; };
const same = (a, b) => a.map((x, i) => (x === b[i] ? "" : `${x} -> ${b[i]}`)).filter(Boolean);
const intact = (o, b0) => { const d = same(b0, block(o)); return check("no blocks changed", !d.length, d.slice(0, 6)); };
const face = async (p, o) => { p.teleport(o); await wait(6); p.lookAtLocation({ x: o.x, y: o.y + 1, z: o.z + 12 }); await wait(6); set("power", 100); };
const sneak = async (p, id) => { p.isSneaking = true; await wait(4); await use(p, id); await wait(2); p.isSneaking = false; };
const row = (o, z = 11) => [-3, 0, 3].map((x) => dummy(o.x + x, o.y, o.z + z));
async function wearing(f) {
  const p = await player("Victor", 0, 0); await become(p); tough(p); const o = { ...p.location }, n = items(p).length; cmd(p, "doom:form " + f); await wait(50);
  check(`the ${f} armor is worn, all four pieces`, JSON.stringify(worn(p)) === JSON.stringify(full(f)), worn(p));
  const i = items(p); check("nine powers, none doubled, the changed one renamed", i.length === n && new Set(i.map((x) => x.typeId)).size === n && !!i.find((x) => x.typeId === "doom:missiles")?.nameTag, i.map((x) => x.nameTag ?? x.typeId));
  p.getComponent("minecraft:equippable").setEquipment(EquipmentSlot.Head, undefined); await wait(45); check("a lost piece comes back in the same form", worn(p)[0] === `doom:${f}_helm`, worn(p)[0]);
  return { p, o };
}
export async function form_tide() {
  const { p, o } = await wearing("tide"); await face(p, o); const b0 = block(o); let l = row(o); const spread = dist(l[0].location, l[2].location);
  p.lookAtEntity(l[1]); await wait(4); await use(p, "missiles"); await wait(48); const near = dist(l[0].location, l[2].location); await wait(30); check("Undertow drags them together, then throws them", near < spread && lost(l).every((x) => x > 30), { spread, near, lost: lost(l) });
  clearMobs(); await face(p, o); l = row(o, 7); const z0 = l[1].location.z; await sneak(p, "emerald_ray"); await wait(40); check("Flood Tide hits a whole row and carries it away", lost(l).every((x) => x > 15) && l[1].location.z > z0 + 3, { lost: lost(l), moved: Math.round(l[1].location.z - z0) });
  intact(o, b0); clearMobs(); await report();
}
export async function form_ash() {
  const { p, o } = await wearing("ash"); await face(p, o); const b0 = block(o); let l = row(o, 9).slice(0, 2); l[0].teleport({ x: o.x, y: o.y, z: o.z + 5 }); l[1].teleport({ x: o.x, y: o.y, z: o.z + 14 }); await wait(4);
  await use(p, "missiles"); await wait(60); check("Eruption walks down the line and burns", lost(l).every((x) => x > 14), lost(l)); clearMobs();
  await face(p, o); l = row(o, 9); await sneak(p, "emerald_ray"); await wait(110); check("Cinderfall reaches everyone near", lost(l).every((x) => x > 10), lost(l)); clearMobs();
  const h = hp(p); p.setOnFire(4, true); await wait(30); p.applyDamage(8, { cause: "lava" }); await wait(3); check("fire and lava do nothing to the Warden", hp(p) >= h - 0.1, [h, hp(p)]);
  const m = dummy(o.x + 2, o.y, o.z); p.applyDamage(4, { cause: "entityAttack", damagingEntity: m }); await wait(3); check("whoever strikes him burns", !!m.getComponent("minecraft:onfire")); m.remove();
  intact(o, b0); await report();
}
export async function form_loom() {
  const { p, o } = await wearing("loom"); await face(p, o); let l = row(o, 8); await use(p, "missiles"); await wait(12); const a = lost(l); l[0].applyDamage(30, { cause: "entityAttack", damagingEntity: p }); await wait(6); const b = lost(l);
  check("Bind: a wound to one is felt by all, once", b[1] - a[1] >= 8 && b[1] - a[1] <= 22 && b[2] - a[2] >= 8 && b[2] - a[2] <= 22, { before: a, after: b }); await wait(130); const c = lost(l); check("the thread pulls tight at the end", c.every((x, i) => x > b[i]), c); clearMobs();
  await face(p, o); await wait(90); const h = hp(p); p.removeEffect("regeneration"); const m = dummy(o.x + 1, o.y, o.z + 9); p.teleport({ x: o.x, y: o.y, z: o.z + 9 }); p.applyDamage(14, { cause: "entityExplosion" }); await wait(20); const low = hp(p); await sneak(p, "emerald_ray"); await wait(4);
  check("Restitch returns him to the place and health of four seconds ago", dist(p.location, o) < 2.5 && low < h && hp(p) >= h - 0.5, { away: dist(p.location, o).toFixed(1), h, low, now: hp(p) }); await wait(16); check("what he left behind comes apart", lost([m])[0] > 15, lost([m])); clearMobs();
  cmd(p, "doom:invasion scouts"); await wait(10); cmd(p, "doom:form tide"); await wait(20); check("no changing in the middle of a battle", worn(p)[0] === "doom:loom_helm", worn(p)[0]); cmd(p, "doom:invasion stop"); await until(async () => !(await ask("state")).battle, 200, 5); await wait(60);
  cmd(p, "doom:form sovereign"); await wait(50); check("and back to the first armor", JSON.stringify(worn(p)) === JSON.stringify(SLOTS.map(([k]) => "doom:" + k)) && !items(p).some((x) => x.nameTag), worn(p));
  cmd(p, "doom:form ash"); await wait(50); cmd(p, "doom:remove"); await wait(10); check("taking the mantle off leaves nothing behind", worn(p).every((x) => !x) && !items(p).some((x) => /_(helm|chest|legs|boots)$/.test(x.typeId)), items(p).map((x) => x.typeId)); await report();
}
