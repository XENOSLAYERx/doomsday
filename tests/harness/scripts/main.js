import { system, world } from "@minecraft/server";
import { check, done, log } from "./lib.js";
import { SUITE } from "./suite.js";
import * as doom from "./doom.js";
import * as units from "./units.js";
import * as heroes from "./heroes.js";
import * as battles from "./battles.js";
import * as keep from "./keep.js";
import * as sky from "./sky.js";
import * as forms from "./forms.js";
import * as ajar from "./ajar.js";
const S = { ...doom, ...units, ...heroes, ...battles, ...keep, ...sky, ...forms, ...ajar };
world.afterEvents.worldLoad.subscribe(async () => {
  await system.waitTicks(40);
  try { world.gameRules.doMobSpawning = false; world.gameRules.showDeathMessages = false; world.gameRules.sendCommandFeedback = false; world.gameRules.doDayLightCycle = false; world.gameRules.commandBlockOutput = false; } catch (e) { log("rules", e.message); }
  try { await S[SUITE](); } catch (e) { check("suite completed", false, `${e.message} ${e.stack}`); }
  done();
});
