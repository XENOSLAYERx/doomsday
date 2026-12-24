import { ABILITY, DOOM } from "../config.js";
import { clamp, now } from "../core/util.js";
import { get, pref, setPref } from "../core/store.js";

/** @typedef {{power:number,dominion:number,spent:number,halt:number,safe:number,flying:boolean,ray?:any,ward?:any,maskOff:number,bubble?:any,ready:Record<string,number>,note?:{t:number,s:string},jam:number,fresh?:boolean,halted?:boolean,lift?:number,pose?:number,dive?:number,diveAt?:number,ultimate?:number,blows?:number,blowAt?:number,still?:number,posed?:boolean}} DoomState */
/** @type {Map<string, DoomState>} */
const states = new Map();
export function st(p) {
  let s = states.get(p.id);
  if (!s) states.set(p.id, (s = { power: DOOM.power, dominion: Number(pref(p, "dominion", 0)), spent: 0, halt: 0, safe: 0, flying: false, maskOff: 0, ready: {}, jam: 0 }));
  return s;
}
export const forgetState = (id) => { const s = states.get(id); s?.ray?.stop?.(); s?.ward?.end?.(); states.delete(id); };
export function addDominion(p, n) {
  const s = st(p), was = s.dominion;
  s.dominion = clamp(s.dominion + n, 0, 100);
  if (was < 100 && s.dominion >= 100) { p.playSound("doom.ui.ready"); note(p, "§6Dominion is absolute. §eSneak + Grimoire§6 to invoke Incursion."); }
}
export const saveDominion = (p) => setPref(p, "dominion", Math.round(st(p).dominion));
export const note = (p, s, ticks = 50) => { st(p).note = { t: now() + ticks, s }; };
export function spend(p, n) { const s = st(p); if (s.power < n) return false; s.power -= n; s.spent = now(); return true; }

/** A sabotaged foundry makes Sentinels cost double until the next victory. */
export const cost = (id) => ABILITY[id].cost * (id === "raise" && get("keep").breached.foundry ? 2 : 1);

/** Server-authoritative gate shared by every ability. Returns a refusal string or undefined. */
export function refuse(p, id) {
  const a = ABILITY[id], s = st(p);
  if (s.jam > now()) return "Your sorcery is suppressed";
  const left = (s.ready[id] ?? 0) - now();
  if (left > 0) return `${a.name}: ${(left / 20).toFixed(1)}s`;
  if (s.power < cost(id)) return `Not enough power (${cost(id)})`;
  return undefined;
}
export function commit(p, id, cd = ABILITY[id].cooldown) {
  const s = st(p);
  s.power -= cost(id); s.spent = now();
  cooldown(p, id, cd);
}
export function cooldown(p, id, cd) { st(p).ready[id] = now() + cd; try { p.startItemCooldown("doom_" + (ABILITY[id].slot ?? id), Math.round(cd)); } catch { /* cosmetic overlay */ } }
