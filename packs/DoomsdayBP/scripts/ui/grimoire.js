import { anim } from "../core/fx.js";
import { FormCancelationReason, ActionFormData, MessageFormData, ModalFormData } from "@minecraft/server-ui";
import { system } from "@minecraft/server";
import { FORM, QUALITY_ORDER, SENTINEL } from "../config.js";
import { form, formOf } from "../doom/forms.js";
import { wear } from "../doom/formpowers.js";
import { get, patch, pref, setPref } from "../core/store.js";
import { hp, report, say } from "../core/util.js";
import { pages, pressed } from "../core/debug.js";
import { profileName, setQuality, status } from "../core/quality.js";
import { aim } from "../doom/abilities.js";
import { toggleFlight } from "../doom/flight.js";
import { commit, cost, note, st } from "../doom/state.js";
import { doff, don, isDoom } from "../doom/suit.js";
import { ORDER_TEXT, denied, order } from "../units/command.js";
import { downed, recallTrio, summonTrio, trio, witch } from "../units/haazareth.js";
import { activeOurs, alignAll, raise, sentinels } from "../units/sentinel.js";
import { ENCOUNTERS, battle, cancel, start } from "../heroes/director.js";
import { ROSTER } from "../heroes/hero.js";
import { abandon, found, garrison, goThrone, keep } from "../world/latveria.js";
import { LAWS, abandonSky, begin, canReshape, convergence, decree, setReshape } from "../world/convergence.js";
import { CODEX } from "./codex.js";

/** Menus are lists of big buttons: one thumb, no scrolling on the pages used in a fight. */
async function menu(p, title, body, items) {
  const list = items.filter(Boolean), f = new ActionFormData().title(title).body(body);
  for (const i of list) f.button(i[0], i[2]);
  pages.push({ title, body: body.length, buttons: list.map((i) => i[0]) }); if (pages.length > 40) pages.shift();
  for (let tries = 0; tries < 12; tries++) {
    const r = pressed() ?? await f.show(p);
    if (r.cancelationReason === FormCancelationReason.UserBusy) { await system.waitTicks(5); continue; }
    if (r.canceled || r.selection === undefined) return;
    try { const no = await list[r.selection][1](); if (typeof no === "string") { note(p, "§c" + no, 80); say(p, "§c" + no); p.playSound("doom.ui.deny"); } } catch (e) { report("menu " + title, e); }
    return;
  }
}
const icon = (n) => "textures/items/" + n;
const back = (p) => ["§8Back", () => openGrimoire(p), undefined];

export function openGrimoire(p, target = aim(p, 48, 0.94).target) {
  if (!isDoom(p)) return menu(p, "Grimoire of Doom", "The pages are blank to anyone but Doom.", [["Put on the Mantle", () => void don(p), icon("mantle")]]);
  const b = battle(), g = get("realm");
  const w = get("trio").out ? `${trio().length}/3 attend, ${ORDER_TEXT[get("trio").order].toLowerCase()}` : "dismissed";
  const body = `§7Sovereign: §f${g.sovereignName || "none"}\n§7Haazareth: §f${w}\n§7Sentinels: §f${activeOurs().length}/${SENTINEL.max}\n${b ? `§c${b.def.name} under way` : `§7Victories: §f${g.wins}`}`;
  return menu(p, "Grimoire of Doom", body, [
    ["The Haazareth", () => trioMenu(p, target), icon("ward")],
    ["Sentinels", () => sentinelMenu(p, target), icon("raise")],
    [b ? "§cWar Council" : convergence() ? "§5War Council" : "War Council", () => warMenu(p), icon("emerald_ray")],
    ["Latveria", () => keepMenu(p), icon("mantle")],
    [st(p).flying ? "Land" : "Take flight", () => toggleFlight(p), icon("rune_step")],
    ["Codex", () => codex(p), icon("grimoire")],
    ["Settings", () => settings(p), icon("repulse")],
  ]);
}
const orders = (p, group, target) => ["follow", "guard", "attack", "hold"].map((o) => [o === "attack" && target ? `Attack §c${label(target)}` : ORDER_TEXT[o], () => void order(p, group, o, target)]);
const label = (e) => ROSTER[e.typeId.replace("doom:", "")]?.name ?? e.typeId.split(":")[1].replace(/_/g, " ");
export function trioMenu(p, target) {
  const g = get("trio");
  const line = ["emerald", "amethyst", "heliodor"].map((n) => { const d = downed(n), w = witch(n); return `${{ emerald: "§a", amethyst: "§5", heliodor: "§6" }[n]}${n[0].toUpperCase()}${n.slice(1)}§7: ${d ? `recovering ${d}s` : w ? `${Math.ceil(hp(w.e).f * 100)}%` : "away"}`; }).join("\n");
  return menu(p, "The Haazareth", line, g.out ? [...orders(p, "trio", target), ["Dismiss", () => void recallTrio(p)], back(p)] : [["Summon the Haazareth", () => void summonTrio(p), icon("ward")], back(p)]);
}
export function sentinelMenu(p, target) {
  const mine = activeOurs(), asleep = sentinels().filter((s) => s.dormant).length;
  const body = `§7Active: §f${mine.length}/${SENTINEL.max}   §7Dormant nearby: §f${asleep}\n` + mine.map((s) => `§7${SENTINEL.variant[s.variant]}: §f${Math.ceil(hp(s.e).f * 100)}%`).join("  ");
  return menu(p, "Sentinels", body, [
    ...(mine.length ? orders(p, "sentinels", target) : []),
    mine.length < SENTINEL.max && ["Raise or wake…", () => menu(p, "Raise a Sentinel", "§7Sleeping Sentinels within 44 blocks wake first.\n§8The battle-damaged model is the one seen rising in the film. Heavy is a gameplay adaptation.", [["Battle-damaged", () => call(p, 1)], ["Standard", () => call(p, 0)], ["Heavy", () => call(p, 2)], back(p)]), icon("raise")],
    ["Allegiance…", () => menu(p, "Sentinel allegiance", "§7Applies to every Sentinel that is loaded.\n§aGreen eyes§7: yours. §6Orange eyes§7: hostile to everyone. Dark: neutral until activated.", [["§aServe Doom", () => void alignAll(p, 0)], ["§6Hostile to all", () => void alignAll(p, 1)], ["Neutral until activated", () => void alignAll(p, 2)], back(p)])],
    mine.length > 0 && ["Return to sleep", () => void order(p, "sentinels", "return")],
    back(p),
  ]);
}
function call(p, variant) {
  const s = st(p), left = (s.ready.raise ?? 0) - system.currentTick;
  if (left > 0) return `Raise the Sentinels: ${Math.ceil(left / 20)}s`;
  if (s.power < cost("raise")) return `Not enough power (${cost("raise")})`;
  const no = raise(p, variant);
  if (no) return no;
  anim(p, "player.raise");
  commit(p, "raise");
  return undefined;
}
function warMenu(p) {
  const b = battle(), mode = get("realm").invasions;
  if (b) return menu(p, "War Council", `§c${b.def.name}\n§7Returns left: §f${b.lives}\n§7Heroes standing: §f${b.team.filter((h) => h.e.isValid && !h.falling).map((h) => h.cfg.name).join(", ") || "none"}`, [["Call off the battle", () => cancel(p)], back(p)]);
  if (convergence()) return skyMenu(p);
  const fallen = Object.entries(get("realm").heroes).map(([k, n]) => `${ROSTER[k]?.name}: ${n}`).join(", ");
  return menu(p, "War Council", `§7Open the gates to a battle now, or let the heroes choose their moment.\n§8Driven off so far: ${fallen || "none"}`, [
    ...Object.entries(ENCOUNTERS).map(([id, e]) => [`${id === "doomsday" ? "§4§l" : ""}${e.name}`, () => confirm(p, e.name, e.blurb, "Let them come", () => start(id, p))]),
    [`Invasions: §f${mode}`, () => { const n = { off: "occasional", occasional: "frequent", frequent: "off" }[mode]; const no = denied(p); if (no) return no; patch("realm", { invasions: n }); return warMenu(p); }],
    ["§5The Sky", () => skyMenu(p), icon("unmake")],
    ["§3Armory", () => armory(p), icon("tide_helm")],
    back(p),
  ]);
}
async function confirm(p, title, body, yes, fn) { const f = new MessageFormData().title(title).body(body).button1(yes).button2("Not yet"); pages.push({ title, body: body.length, buttons: [yes, "Not yet"] }); const r = pressed() ?? await f.show(p); return r.selection === 0 ? fn() : undefined; }
function keepMenu(p) {
  const k = keep(), br = Object.keys(get("keep").breached);
  if (!k) return menu(p, "Latveria", "§7Doomstadt has not been founded.\n\nIt covers §f96 x 96 blocks§7 directly §fnorth§7 of where you stand and rises 72 blocks. Stand just south of open, explored land.", [
    ["Found Doomstadt", () => confirm(p, "Found Doomstadt", "§cEverything in a 96 x 96 area to the north will be replaced and cannot be restored.§r\n\nThe gate will open in front of you.", "Raise the towers", () => found(p)), icon("mantle")], back(p)]);
  return menu(p, "Latveria", br.length ? `§cDamaged: ${br.join(", ")}` : "§7The walls hold.", [
    ["To the throne", () => goThrone(p), icon("rune_step")],
    ["Muster the garrison", () => { const no = denied(p); if (no) return no; garrison(true); note(p, "§aThe garrison stands to"); return undefined; }],
    ["§8Abandon this site", () => confirm(p, "Abandon this site", "The scripts forget this fortress so you can found another. The blocks stay where they are.", "Abandon", () => abandon(p))],
    back(p),
  ]);
}
function armory(p) {
  return menu(p, "Armory", `§7Worn: §f${form(p).name}\n\n§7Armor of rulers from other worlds. Each changes your colors and two of your powers.`, [
    ...Object.entries(FORM).filter(([k]) => k !== formOf(p)).map(([k, f]) => [f.name[0].toUpperCase() + f.name.slice(1), () => confirm(p, f.name[0].toUpperCase() + f.name.slice(1), `${f.blurb}\n\n§7${f.gift}`, "Put it on", () => wear(p, k)), icon(k === "sovereign" ? "helm" : k + "_helm")]), back(p)]);
}
function skyMenu(p) {
  const c = get("cosmos"), on = convergence();
  if (on) return menu(p, "The Sky", `§7Worlds: §f${Math.round(on.k * 100)}%§7 of the way here\n§7Anchors: §f${on.done}/${on.anchors.length}`, [["Turn the worlds aside", () => abandonSky(p)], back(p)]);
  return menu(p, "The Sky", `§7Other worlds can be called close enough to touch. Nothing you have built is harmed.\n§7Turned away: §f${c.held}§7   Joined: §f${c.merged}`, [
    ["Hold the sky", () => confirm(p, "Hold the sky", "Worlds will fall toward this one. Charge three anchors before they arrive.", "Begin", () => begin(p, "hold"))],
    ["Let the worlds meet", () => confirm(p, "Let the worlds meet", "Break the three anchors that keep the worlds apart. When they meet, you decide what the world becomes.", "Begin", () => begin(p, "merge"))],
    canReshape() && ["Rewrite the laws", () => lawMenu(p)], back(p)]);
}
function lawMenu(p) {
  const c = get("cosmos"), own = (f) => () => { const no = denied(p); return no ?? f(); };
  return menu(p, "Laws of the World", Object.entries(LAWS).map(([k, l]) => `§7${l.name}: §f${l.pick[c[k]]}`).join("\n"), [
    ...Object.entries(LAWS).map(([k, l]) => [l.name, () => menu(p, l.name, `§7Now: §f${l.pick[c[k]]}`, [...Object.entries(l.pick).map(([v, t]) => [t, own(() => { const no = decree(k, v); if (no) return no; system.runTimeout(() => void lawMenu(p), 12); return undefined; })]), ["§8Back", () => lawMenu(p)]])]),
    ["Put everything back", own(() => { for (const k of Object.keys(LAWS)) if (get("cosmos")[k] !== Object.keys(LAWS[k].pick)[0]) decree(k, Object.keys(LAWS[k].pick)[0]); return undefined; })], back(p)]);
}
setReshape((p) => void lawMenu(p));
function codex(p) { return menu(p, "Codex", "§7What is from the film, what is from the comics, and what this add-on made up.", [...CODEX.map((c) => [c.title, () => menu(p, c.title, c.text, [["§8Back", () => codex(p)]])]), back(p)]); }
async function settings(p) {
  const q = ["auto", ...QUALITY_ORDER], cur = String(pref(p, "quality", "auto")), s = status();
  const f = new ModalFormData().title("Settings")
    .dropdown(`Visual profile (now: ${profileName(p)}, server ${s.tps} TPS)\n§8Changes effects only. Warnings, hits and AI never change.`, q.map((x) => x[0].toUpperCase() + x.slice(1)), { defaultValueIndex: Math.max(0, q.indexOf(cur)) })
    .toggle("Reduced motion (no shake or cinematic camera)", { defaultValue: pref(p, "reducedMotion", false) === true })
    .toggle("Cutscenes (Sneak or Jump skips any scene)", { defaultValue: pref(p, "scenes", true) !== false })
    .toggle("Status display above the hotbar", { defaultValue: pref(p, "hud", true) !== false })
    .toggle("§cTake off the armor", { defaultValue: false }).submitButton("Done");
  pages.push({ title: "Settings", body: 0, buttons: [] });
  const r = pressed() ?? await f.show(p);
  if (r.canceled || !r.formValues) return;
  setQuality(p, q[Number(r.formValues[0])]); setPref(p, "reducedMotion", r.formValues[1]); setPref(p, "scenes", r.formValues[2]); setPref(p, "hud", r.formValues[3]);
  if (r.formValues[4]) doff(p);
}
