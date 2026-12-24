import { system } from "@minecraft/server";
import { failures, now, players } from "./util.js";
import { get } from "./store.js";
import { liveFx } from "./fx.js";
import { status } from "./quality.js";
import { shots } from "./projectiles.js";
import { brains } from "../units/registry.js";
import { st } from "../doom/state.js";
import { isDoom } from "../doom/suit.js";
import { toggleFlight } from "../doom/flight.js";
import { battle } from "../heroes/director.js";
import { convergence } from "../world/convergence.js";
import { CONVERGE } from "../config.js";

const counts = {};
/** Queued menu answers (button index, or "x" to close). Lets tests/ walk every page on a server, where no one can tap. */
const presses = [];
/** @returns {any} */
export const pressed = () => { const a = presses.shift(); return a === undefined ? undefined : a === "x" ? { canceled: true } : { canceled: false, selection: Number(a), formValues: [0, false, true, true, a === "off"] }; };
export const pages = [];
export const tally = (k) => { counts[k] = (counts[k] ?? 0) + 1; };
const r1 = (x) => Math.round(x * 10) / 10;
/**
 * Operator diagnostics. `/scriptevent doom:debug state|moves|units|errors|pages` answers with a `doomtest:<topic>` script event,
 * which is how tests/ observes the shipped pack without modifying it. `set power|dominion <n>` and `set fly 0|1` help testers reach a state quickly.
 */
export function startDebug() {
  system.afterEvents.scriptEventReceive.subscribe((ev) => {
    if (ev.id !== "doom:debug") return;
    const [topic, key, value] = ev.message.split(" ");
    let out;
    if (topic === "state") {
      const b = battle(), k = get("keep"), r = get("realm");
      out = { t: now(), tps: status().tps, fx: liveFx(), shots: shots.size, errors: failures().length, trio: get("trio"), sentinels: get("sentinels").order, sovereign: r.sovereignName, wins: r.wins, losses: r.losses, keep: k.built ? k.origin : undefined, breached: Object.keys(k.breached), battle: b && { id: b.id, act: b.act, staging: b.staging, lives: b.lives, heroes: b.team.filter((h) => h.e.isValid && !h.falling).map((h) => h.id), phase: Math.max(0, ...b.team.filter((h) => h.boss && h.e.isValid).map((h) => h.phase)) },
        players: players().filter(isDoom).map((p) => { const s = st(p); return { n: p.name, power: r1(s.power), dom: r1(s.dominion), fly: s.flying, ward: s.ward ? r1(s.ward.hp) : 0, bubble: !!s.bubble, mask: s.maskOff > now() }; }) };
    } else if (topic === "moves") out = counts;
    else if (topic === "press") { presses.push(...ev.message.split(" ").slice(1)); return; }
    else if (topic === "pages") { out = pages.splice(0); presses.length = 0; }
    else if (topic === "units") out = [...brains.values()].filter((b) => b.e.isValid).map((b) => `${b.e.typeId.slice(5)}:${b.side[0]}${b.falling ? "!" : ""}${b.target ? ">" + b.target.typeId.split(":")[1].slice(0, 12) : ""}`);
    else if (topic === "sky") { const c = convergence(); out = { on: !!c, k: c && r1(c.k * 100), done: c?.done, anchors: c?.anchors.length, ending: c?.ending, laws: get("cosmos") }; if (key in CONVERGE) CONVERGE[key] = Number(value); }
    else if (topic === "errors") out = failures().map(([m, n]) => `${n}x ${m.slice(0, 300)}`);
    else if (topic === "set") { for (const p of players()) if (isDoom(p) && (key === "power" || key === "dominion")) st(p)[key] = Number(value); else if (isDoom(p) && key === "fly") toggleFlight(p, value === "1"); return; }
    else return;
    const text = JSON.stringify(out);
    for (let i = 0; i < text.length; i += 1900) system.sendScriptEvent("doomtest:" + topic, `${i / 1900}/${Math.ceil(text.length / 1900)}|${text.slice(i, i + 1900)}`);
  });
}
