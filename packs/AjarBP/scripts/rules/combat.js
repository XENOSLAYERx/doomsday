import { EntityDamageCause, system, world } from "@minecraft/server";
import { benign, blow, grudges, hp, now, report, sideOf } from "../core/util.js";
import { brain } from "../units/registry.js";
import { answered } from "../wright/powers.js";
import { isWright } from "../wright/role.js";
import { st } from "../wright/state.js";

const ENV = [EntityDamageCause.void, EntityDamageCause.selfDestruct, EntityDamageCause.override];
const SIDES = ["wright", "hero", "rogue"];
/** Friendly fire, the Answering Door and lethal hits. Only touches things this add-on owns: its players and its characters. */
export function startCombat() {
  world.beforeEvents.entityHurt.subscribe((ev) => {
    try {
      const t = ev.hurtEntity, info = blow, src = info?.source ?? ev.damageSource.damagingEntity, cause = ev.damageSource.cause, b = brain(t), player = t.typeId === "minecraft:player";
      if (!b && !player && !(src && brain(src))) return;
      if (ENV.includes(cause) && !info) return;
      if (!info && cause === EntityDamageCause.entityAttack && ev.damageSource.damagingEntity && brain(ev.damageSource.damagingEntity)) { ev.cancel = true; return; } // engine melee goal: movement only
      const wright = player && isWright(t);
      if (src?.isValid && src.id !== t.id) {
        const x = sideOf(src); if (x === sideOf(t) && SIDES.includes(x)) { ev.cancel = true; return; }
        if (player && src.typeId === "minecraft:player" && !world.gameRules.pvp) { ev.cancel = true; return; }
        // Whoever strikes a Doorwright or their guests becomes fair game for a while, whichever add-on they belong to.
        if (src.typeId !== "minecraft:player" && !brain(src) && (wright || b?.side === "wright")) grudges.set(src.id, now() + 600);
      }
      if (player) {
        const s = st(t);
        if (s.safe > now() || ((s.soft ?? 0) > now() && cause === EntityDamageCause.fall)) { ev.cancel = true; return; }
        if (wright && s.answer > now() && src?.isValid && src.id !== t.id) { ev.cancel = true; if (info) info.stopped = true; if ((s.last ?? 0) !== now()) { s.last = now(); const d = ev.damage; system.run(() => { if (t.isValid && src.isValid) answered(t, src, d); }); } }
        return;
      }
      if (!b) return;
      if (b.falling || b.onHurt(ev, info, src) === false) { ev.cancel = true; if (info) info.stopped = true; return; }
      if (ev.damage >= hp(t).v) { ev.cancel = true; b.falling = true; system.run(() => { try { b.fall(src); } catch (x) { if (!benign(x)) report("fall " + b.e.typeId, x); } }); }
    } catch (x) { if (!benign(x)) report("combat", x); }
  });
}
