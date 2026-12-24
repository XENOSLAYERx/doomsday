import { system } from "@minecraft/server";
import { failures, now, players } from "../core/util.js";
import { get } from "../core/store.js";
import { liveFx } from "../core/fx.js";
import { status } from "../core/quality.js";
import { shots } from "../core/projectiles.js";
import { brains } from "../units/registry.js";
import { isWright } from "../wright/role.js";
import { st } from "../wright/state.js";

const counts = {}, presses = [];
/** Queued menu answers (button index, or "x" to close), so tests can walk every page on a server, where no one can tap. @returns {any} */
export const pressed = () => { const a = presses.shift(); return a === undefined ? undefined : a === "x" ? { canceled: true } : { canceled: false, selection: Number(a), formValues: [0, false, true, false] }; };
export const pages = [];
export const tally = (k) => { counts[k] = (counts[k] ?? 0) + 1; };
/** @type {() => any} */
let fight = () => undefined;
export const watchBattle = (f) => { fight = f; };
/** Operator diagnostics: `/scriptevent ajar:debug state|moves|units|pages|errors` answers with an `ajartest:<topic>` script event. */
export function startDebug() {
  system.afterEvents.scriptEventReceive.subscribe((ev) => {
    if (ev.id !== "ajar:debug") return;
    const [topic, key, value, extra] = ev.message.split(" "); let out;
    if (topic === "state") { const b = fight(); out = { t: now(), tps: status().tps, fx: liveFx(), shots: shots.size, errors: failures().length, watch: get("watch"), battle: b && { act: b.act, staging: b.staging, lives: b.lives, team: b.team.filter((h) => h.e.isValid && !h.falling).map((h) => h.id), phase: Math.max(0, ...b.team.filter((h) => h.boss).map((h) => h.phase)) }, players: players().filter(isWright).map((p) => p.name) }; }
    else if (topic === "moves") out = counts;
    else if (topic === "press") { presses.push(...ev.message.split(" ").slice(1)); return; }
    else if (topic === "pages") { out = pages.splice(0); presses.length = 0; }
    else if (topic === "units") out = [...brains.values()].filter((b) => b.e.isValid).map((b) => `${b.e.typeId.slice(5)}:${b.side}${b.falling ? "!" : ""}${b.target ? ">" + b.target.typeId.split(":")[1] : ""}`);
    else if (topic === "errors") out = failures().map(([m, n]) => `${n}x ${m.slice(0, 300)}`);
    else if (topic === "ready") { for (const p of players()) st(p).ready = {}; return; }
    else if (topic === "breath") { for (const b of brains.values()) if (b.e.typeId === "ajar:" + key) { b.cd = {}; b.breath = 0; b.only = value; if (extra) b.phase = Number(extra); } return; }
    else return;
    const text = JSON.stringify(out); for (let i = 0; i < text.length; i += 1900) system.sendScriptEvent("ajartest:" + topic, `${i / 1900}/${Math.ceil(text.length / 1900)}|${text.slice(i, i + 1900)}`);
  });
}
