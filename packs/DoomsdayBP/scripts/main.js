import { CommandPermissionLevel, CustomCommandParamType, CustomCommandStatus, system, world } from "@minecraft/server";
import { ABILITY, DOOM, FORM } from "./config.js";
import { after, alive, failures, now, players, report, say } from "./core/util.js";
import { startDebug } from "./core/debug.js";
import { pref, setPref } from "./core/store.js";
import { sweepOrphans } from "./core/fx.js";
import { startProjectiles } from "./core/projectiles.js";
import { forget, setQuality, startGovernor, status } from "./core/quality.js";
import { startCombat } from "./core/combat.js";
import { setImmune, cast, incursion, known, startAbilities } from "./doom/abilities.js";
import { startFlight } from "./doom/flight.js";
import { forgetState, note, saveDominion, st } from "./doom/state.js";
import { doff, don, dooms, isDoom, startSuit } from "./doom/suit.js";
import { ORDERS, crown, order } from "./units/command.js";
import { recallTrio, startTrio, summonTrio } from "./units/haazareth.js";
import { startUnits } from "./units/registry.js";
import { alignAll, raise, startSentinels } from "./units/sentinel.js";
import { ENCOUNTERS, cancel, start, startDirector } from "./heroes/director.js";
import { startHeroes } from "./heroes/hero.js";
import { crippled, found, startLatveria } from "./world/latveria.js";
import { abandonSky, begin, startConvergence } from "./world/convergence.js";
import { startShardlings } from "./units/shardling.js";
import { startForms, shrug, wear } from "./doom/formpowers.js";
import { openGrimoire } from "./ui/grimoire.js";
import { dropHud, hud, startHud } from "./ui/hud.js";
import { restoreInput } from "./ui/cinema.js";

system.beforeEvents.startup.subscribe(({ customCommandRegistry: r }) => {
  const E = (n, v) => r.registerEnum("doom:" + n, v);
  E("order", [...ORDERS, "summon"]); E("allegiance", ["doom", "hostile", "neutral"]); E("invasion", [...Object.keys(ENCOUNTERS), "stop"]); E("variant", ["standard", "damaged", "heavy"]); E("sky", ["hold", "merge", "stop"]); E("form", Object.keys(FORM)); E("profile", ["auto", "performance", "balanced", "high", "cinematic"]);
  const add = (name, description, param, run) => r.registerCommand({ name: "doom:" + name, description, permissionLevel: CommandPermissionLevel.Any, cheatsRequired: false, ...(param ? { mandatoryParameters: [{ type: CustomCommandParamType.Enum, name: "doom:" + param }] } : {}) }, (o, a) => {
    const p = /** @type {any} */ (o.sourceEntity ?? o.initiator);
    if (p?.typeId !== "minecraft:player") return { status: CustomCommandStatus.Failure, message: "Run this as a player." };
    system.run(async () => { try { const no = await run(p, a); if (typeof no === "string") say(p, "§c" + no); } catch (e) { report("command " + name, e); } });
    return { status: CustomCommandStatus.Success };
  });
  const need = (f) => (p, a) => (isDoom(p) ? f(p, a) : "Put on the Mantle of Doom first.");
  add("become", "Put on the armor of Doctor Doom", undefined, (p) => { if (don(p)) crown(p); });
  add("remove", "Take off the armor", undefined, (p) => { doff(p); });
  add("grimoire", "Open the command menu", undefined, (p) => { void openGrimoire(p); });
  add("haazareth", "Summon or command the Haazareth", "order", need((p, a) => { if (a === "summon") summonTrio(p); else if (a === "return") recallTrio(p); else order(p, "trio", a); }));
  add("sentinels", "Summon or command Sentinels", "order", need((p, a) => (a === "summon" ? raise(p, 1) : void order(p, "sentinels", a))));
  add("raise", "Raise a Sentinel of the chosen model", "variant", need((p, a) => raise(p, ["standard", "damaged", "heavy"].indexOf(a))));
  add("allegiance", "Set Sentinel allegiance", "allegiance", need((p, a) => void alignAll(p, ["doom", "hostile", "neutral"].indexOf(a))));
  add("invasion", "Start or stop a hero invasion", "invasion", need((p, a) => (a === "stop" ? cancel(p) : start(a, p))));
  add("convergence", "Call other worlds into the sky", "sky", need((p, a) => (a === "stop" ? abandonSky(p) : begin(p, a))));
  add("form", "Change to another ruler's armor", "form", need((p, a) => wear(p, a)));
  add("latveria", "Found Doomstadt to the north", undefined, need((p) => found(p)));
  add("profile", "Choose a visual profile", "profile", (p, a) => { setQuality(p, a); });
  add("status", "Show add-on diagnostics", undefined, (p) => { const s = status(); say(p, `§7TPS ${s.tps}, load step ${s.penalty}, errors ${failures().length}`); for (const [m, n] of failures().slice(-4)) say(p, `§8${n}x ${m.split("\n")[0]}`); });
});

world.afterEvents.worldLoad.subscribe(() => {
  startGovernor(); startTrio(); startSentinels(); startHeroes(); startLatveria(); startShardlings(); startConvergence(); startUnits();
  startCombat(); startProjectiles(); startAbilities(); startSuit(); startFlight(); startDirector();
  startForms(); setImmune(shrug); startDebug(); startHud(); after(20, sweepOrphans);
  for (const p of players()) if (pref(p, "filming", false)) { restoreInput(p); setPref(p, "filming", undefined); } // only undo a lock this add-on left behind

  world.afterEvents.itemUse.subscribe(({ source: p, itemStack }) => {
    const id = itemStack.typeId;
    if (!id.startsWith("doom:")) return;
    const k = id.slice(5);
    if (k === "mantle") { if (!isDoom(p)) { if (don(p)) crown(p); } else note(p, "§7You already wear it. Take it off in Grimoire > Settings."); return; }
    if (k === "grimoire") { if (p.isSneaking && isDoom(p)) incursion(p); else void openGrimoire(p); return; }
    if (known(k) && k in ABILITY) { if (isDoom(p)) cast(p, k); else note(p, "§cOnly Doom may wield this"); }
  });
  world.afterEvents.playerSpawn.subscribe(({ player, initialSpawn }) => { if (initialSpawn && pref(player, "filming", false)) { restoreInput(player); setPref(player, "filming", undefined); } });
  world.beforeEvents.playerLeave.subscribe(({ player }) => { const id = player.id; try { if (isDoom(player)) saveDominion(player); } catch { /* leaving */ } system.run(() => { forgetState(id); forget(id); dropHud(id); }); });

  system.runInterval(() => {
    const t = now();
    for (const p of dooms()) {
      try {
        if (!alive(p)) continue;
        const s = st(p);
        if (t - s.spent > DOOM.regenDelay) s.power = Math.min(DOOM.power, s.power + (DOOM.regenPerSec / 5) * (crippled("lab") ? 0.7 : 1));
      } catch (e) { report("power", e); }
    }
    for (const p of players()) try { hud(p); } catch (e) { report("hud", e); }
  }, 4);
  system.runInterval(() => { for (const p of dooms()) saveDominion(p); }, 1200);
});
