import { EntityDamageCause, system, world } from "@minecraft/server";
import { DOOM } from "../config.js";
import { benign, blow, hp, report, sideOf } from "./util.js";
import { brain } from "../units/registry.js";
import { defend } from "../doom/abilities.js";
import { isDoom } from "../doom/suit.js";

const ENV = [EntityDamageCause.void, EntityDamageCause.selfDestruct, EntityDamageCause.override];
const SIDES = ["doom", "hero", "rogue"];
/** One place decides friendly fire, armor, parries and lethal hits, so no unit can disagree with another about the rules. */
export function startCombat() {
  world.beforeEvents.entityHurt.subscribe((ev) => {
    try {
      const t = ev.hurtEntity, info = blow, src = info?.source ?? ev.damageSource.damagingEntity, cause = ev.damageSource.cause;
      if (ENV.includes(cause) && !info) return;
      if (!info && cause === EntityDamageCause.entityAttack && ev.damageSource.damagingEntity && brain(ev.damageSource.damagingEntity)) { ev.cancel = true; return; } // engine melee goal: movement only
      if (src?.isValid && src.id !== t.id) {
        const a = sideOf(src), b = sideOf(t);
        if (a === b && SIDES.includes(a)) { ev.cancel = true; return; }
        if (t.typeId === "minecraft:player" && src.typeId === "minecraft:player" && !world.gameRules.pvp) { ev.cancel = true; return; }
        if (!info && src.typeId === "minecraft:player" && isDoom(src) && cause === EntityDamageCause.entityAttack) ev.damage += DOOM.punch; // gauntlet
      }
      if (t.typeId === "minecraft:player") { if (isDoom(t)) defend(t, ev, info); return; }
      const b = brain(t);
      if (!b) return;
      if (b.falling || b.onHurt(ev, info, src) === false) { ev.cancel = true; if (info) info.stopped = true; return; }
      if (ev.damage >= hp(t).v) { ev.cancel = true; b.falling = true; system.run(() => { try { b.fall(src); } catch (x) { if (!benign(x)) report("fall " + b.e.typeId, x); } }); }
    } catch (x) { if (!benign(x)) report("combat", x); }
  });
}
