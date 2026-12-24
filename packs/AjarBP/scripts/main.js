import { CommandPermissionLevel, CustomCommandParamType, CustomCommandStatus, system, world } from "@minecraft/server";
import { POWER, VARIANT } from "./config.js";
import { after, failures, players, report, say } from "./core/util.js";
import { sweepOrphans } from "./core/fx.js";
import { startProjectiles } from "./core/projectiles.js";
import { forget, setQuality, startGovernor, status } from "./core/quality.js";
import { setPref } from "./core/store.js";
import { startCombat } from "./rules/combat.js";
import { startDebug } from "./rules/debug.js";
import { cancel, start, startWatch } from "./rules/watch.js";
import { restoreInput } from "./ui/cinema.js";
import { openRing } from "./ui/ring.js";
import { startKin } from "./units/kin.js";
import { startUnits } from "./units/registry.js";
import { cast } from "./wright/powers.js";
import { isWright, lay, startRole, take } from "./wright/role.js";
import { forgetState } from "./wright/state.js";

system.beforeEvents.startup.subscribe(({ customCommandRegistry: r }) => {
  const E = (n, v) => r.registerEnum("ajar:" + n, v); E("guest", VARIANT); E("watch", ["call", "stop"]); E("role", ["take", "leave"]); E("profile", ["auto", "performance", "balanced", "high", "cinematic"]);
  const add = (name, description, param, run) => r.registerCommand({ name: "ajar:" + name, description, permissionLevel: CommandPermissionLevel.Any, cheatsRequired: false, ...(param ? { mandatoryParameters: [{ type: CustomCommandParamType.Enum, name: "ajar:" + param }] } : {}) }, (o, a) => {
    const p = /** @type {any} */ (o.sourceEntity ?? o.initiator); if (p?.typeId !== "minecraft:player") return { status: CustomCommandStatus.Failure, message: "Run this as a player." };
    system.run(async () => { try { const no = await run(p, a); if (typeof no === "string") say(p, "§c" + no); } catch (e) { report("command " + name, e); } }); return { status: CustomCommandStatus.Success };
  });
  const need = (f) => (p, a) => (isWright(p) ? f(p, a) : "Use the Latchkey first.");
  add("doorwright", "Take up or hand back the keys", "role", (p, a) => (a === "take" ? take(p) : void lay(p)));
  add("keyring", "Open the Key Ring", undefined, (p) => { void openRing(p); });
  add("knock", "Knock for one of Bellwether's other selves", "guest", need((p, a) => { setPref(p, "guest", a); cast(p, "knock"); }));
  add("watch", "Call or dismiss the Common Watch", "watch", need((p, a) => (a === "call" ? start(p) : cancel())));
  add("doorprofile", "Choose a visual profile", "profile", (p, a) => { setQuality(p, a); });
  add("doorstatus", "Show add-on diagnostics", undefined, (p) => { const s = status(); say(p, `§7TPS ${s.tps}, load step ${s.penalty}, errors ${failures().length}`); for (const [m, n] of failures().slice(-4)) say(p, `§8${n}x ${m.split("\n")[0]}`); });
});

world.afterEvents.worldLoad.subscribe(() => {
  startGovernor(); startKin(); startUnits(); startCombat(); startProjectiles(); startRole(); startWatch(); startDebug(); after(20, sweepOrphans);
  // A camera or a movement lock held by another add-on is left alone: only undo our own after a crash.
  const mend = (p) => { if (p.getDynamicProperty("ajar:filming")) { restoreInput(p); p.setDynamicProperty("ajar:filming", undefined); } };
  for (const p of players()) mend(p);
  world.afterEvents.playerSpawn.subscribe(({ player, initialSpawn }) => { if (initialSpawn) mend(player); });
  world.afterEvents.itemUse.subscribe(({ source: p, itemStack }) => {
    const id = itemStack.typeId; if (!id.startsWith("ajar:")) return; const k = id.slice(5);
    if (k === "latchkey") { if (isWright(p)) void openRing(p); else take(p); } else if (k === "ring") void openRing(p); else if (k in POWER) cast(p, k);
  });
  world.beforeEvents.playerLeave.subscribe(({ player }) => { const id = player.id; system.run(() => { forgetState(id); forget(id); }); });
});
