import { system } from "@minecraft/server";
import { ActionFormData, FormCancelationReason } from "@minecraft/server-ui";
import { POWER, QUALITY_ORDER, VARIANT } from "../config.js";
import { pref, setPref, get } from "../core/store.js";
import { profileName, reduced, setQuality } from "../core/quality.js";
import { report, say } from "../core/util.js";
import { pages, pressed } from "../rules/debug.js";
import { battle, cancel, start } from "../rules/watch.js";
import { SPEC, called, guestLimit } from "../units/kin.js";
import { dress, fetchKeys, isWright, lay, take } from "../wright/role.js";

/** One page, big buttons, at most seven of them: it is used in the middle of a fight, with a thumb. */
async function menu(p, title, body, items) {
  const list = items.filter(Boolean), f = new ActionFormData().title(title).body(body); for (const i of list) f.button(i[0], i[2]); pages.push({ title, body: body.length, buttons: list.map((i) => i[0]) }); if (pages.length > 40) pages.shift();
  for (let tries = 0; tries < 12; tries++) {
    const r = pressed() ?? await f.show(p); if (r.cancelationReason === FormCancelationReason.UserBusy) { await system.waitTicks(5); continue; } if (r.canceled || r.selection === undefined) return;
    try { const no = await list[r.selection]?.[1](); if (typeof no === "string") { say(p, "§c" + no); p.playSound("ajar.fx.deny"); } } catch (e) { report("menu " + title, e); } return;
  }
}
const icon = (n) => "textures/items/ajar_" + n, back = (p) => ["§8Back", () => openRing(p), undefined];
export function openRing(p) {
  if (!isWright(p)) return menu(p, "Key Ring", "The keys hang still. They do not know you yet.", [["Become the Doorwright", () => take(p), icon("latchkey")]]);
  const w = get("watch"), g = called(p), id = String(pref(p, "guest", VARIANT[0]));
  return menu(p, "Key Ring", `§7Answers the knock: ${SPEC[id].name}\n§r§7Guests: §f${g.length}/${guestLimit()}\n§7Won against the Watch: §f${w.won}`, [
    ["Who answers the knock", () => guests(p), icon("knock")], g.length ? ["Send my guests home", () => { for (const b of g) b.leave(4); }, icon("doorstep")] : undefined,
    [battle() ? "§cSend the Watch away" : "Call the Common Watch", () => (battle() ? cancel() : watch(p)), icon("slam")], ["Hat and coat", () => dress(p), icon("hat")], ["Fetch my keys", () => { if (!fetchKeys(p)) say(p, "§7All your keys are with you."); }, icon("latchkey")], ["What each key does", () => help(p), icon("answer")], ["Settings", () => settings(p), icon("ring")]]);
}
const guests = (p) => menu(p, "Who answers the knock", "§7Each is Bellwether, in a world where something went another way.", [...VARIANT.map((k) => [`${SPEC[k].name}${pref(p, "guest", VARIANT[0]) === k ? " §8(chosen)" : ""}`, () => about(p, k), `textures/entity/ajar_door_${SPEC[k].door}`]), back(p)]);
const about = (p, k) => menu(p, SPEC[k].name, `§7${SPEC[k].blurb}`, [["Let them answer", () => { setPref(p, "guest", k); p.playSound("ajar.fx.command"); say(p, `${SPEC[k].name} §7will answer your next knock.`); }, icon("knock")], ["§8Back", () => guests(p), undefined]]);
const watch = (p) => menu(p, "The Common Watch", "§7Bellwether, the mason Pell Quarry and the beekeeper Mother Tansy look after this world, and they would like a word about the doors.\n\n§fTwo rounds. You may fall twice. Stand under open sky.", [["Ring for them", () => start(p), icon("slam")], back(p)]);
const help = (p) => menu(p, "What each key does", Object.values(POWER).map((a) => `§6${a.name}§r §8${a.cooldown / 20}s\n§7${a.hint}`).join("\n\n"), [back(p)]);
const flip = (p, k, d) => () => { setPref(p, k, !pref(p, k, d)); return settings(p); };
const settings = (p) => menu(p, "Settings", "§7These only change what you see, not what you can do.", [
  [`Cutscenes: ${pref(p, "scenes", true) ? "§2on" : "§4off"}`, flip(p, "scenes", true), undefined], [`Camera shake: ${reduced(p) ? "§4off" : "§2on"}`, flip(p, "reducedMotion", false), undefined],
  [`Effects: §1${pref(p, "quality", "auto") === "auto" ? `automatic (${profileName(p)})` : pref(p, "quality", "auto")}`, () => { const l = ["auto", ...QUALITY_ORDER]; setQuality(p, l[(l.indexOf(String(pref(p, "quality", "auto"))) + 1) % l.length]); return settings(p); }, undefined],
  [`The Watch may come unasked: ${pref(p, "patrol", false) ? "§2yes" : "§4no"}`, flip(p, "patrol", false), undefined], ["§4Hand back the keys", () => { for (const b of called(p)) b.leave(4); lay(p); say(p, "§7You are no longer the Doorwright. The Latchkey will take you back."); }, undefined], back(p)]);
