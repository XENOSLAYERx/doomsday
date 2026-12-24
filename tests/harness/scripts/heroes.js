import { ask, become, check, cmd, dim, hp, log, player, report, tough, until, wait } from "./lib.js";
/** Each hero alone against a Doom who cannot die but still registers hits, then a forced fall. */
async function duel(ids) {
  const p = await player("Victor", 0, 0), o = { ...p.location }; await become(p); p.addEffect("regeneration", 99999, { amplifier: 9, showParticles: false });
  let took = 0; const { world } = await import("@minecraft/server"); world.afterEvents.entityHurt.subscribe((e) => { if (e.hurtEntity.id === p.id) took += e.damage; });
  for (const id of ids) {
    took = 0; p.teleport(o); const e = dim().spawnEntity("doom:" + id, { x: o.x, y: o.y, z: o.z + 13 }), z0 = { ...e.location }; let far = 0, air = 0;
    for (let i = 0; i < 22; i++) { await wait(10); if (e.isValid) { far = Math.max(far, Math.hypot(e.location.x - z0.x, e.location.z - z0.z)); air = Math.max(air, e.location.y - o.y); } if (hp(p) <= 0) { p.respawn(); await wait(5); } }
    const mv = Object.entries((await ask("moves")) ?? {}).filter(([k]) => k.startsWith(id + "."));
    check(`${id} moves, attacks in several ways and connects`, far > 2 && mv.length >= 2 && took > 2, { moves: mv.map(([k, n]) => k.split(".")[1] + "x" + n).join(" "), damage: Math.round(took), travel: Math.round(far), height: Math.round(air) });
    if (e.isValid) { e.applyDamage(9999, { cause: "entityAttack" }); await wait(6); const alive = e.isValid; await wait(66); check(`${id} is driven off, not killed`, alive && !e.isValid); }
  }
  void log; void cmd; void tough; void until;
  await report();
}
export const heroes_a = () => duel(["steve_rogers", "thor", "cyclops", "magneto"]);
export const heroes_b = () => duel(["reed_richards", "sue_storm", "johnny_storm"]);
export const heroes_c = () => duel(["ben_grimm", "gambit", "shuri"]);

export async function probe_chase() {
  const p = await player("Victor", 0, 0), o = { ...p.location }; await become(p); p.addEffect("regeneration", 99999, { amplifier: 9, showParticles: false });
  for (const id of ["shuri", "ben_grimm", "steve_rogers"]) {
    p.teleport(o); const e = dim().spawnEntity("doom:" + id, { x: o.x, y: o.y, z: o.z + 13 }), r = [];
    for (let i = 0; i < 40; i++) { await wait(5); const v = e.getVelocity(); r.push(`${Math.hypot(e.location.x - p.location.x, e.location.z - p.location.z).toFixed(1)}/${Math.hypot(v.x, v.z).toFixed(2)}${e.hasComponent("minecraft:behavior.move_towards_target") ? "c" : ""}`); }
    log(id, r.join(" ")); e.remove(); await wait(5);
  }
}
