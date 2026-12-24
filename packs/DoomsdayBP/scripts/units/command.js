import { SIDE } from "../config.js";
import { get, patch, save } from "../core/store.js";
import { alive, now, players, say, V } from "../core/util.js";
import { sound } from "../core/fx.js";
import { dooms, isDoom } from "../doom/suit.js";
import { note } from "../doom/state.js";

export const ORDERS = ["follow", "guard", "attack", "hold", "return"];
export const ORDER_TEXT = { follow: "Follow", guard: "Guard here", attack: "Attack", hold: "Hold", return: "Return" };
const last = new Map();

/** One sovereign per world owns the trio and the Sentinels. Other Dooms are lieutenants. */
export function sovereign() { const id = get("realm").sovereign; return id ? players().find((p) => p.id === id && isDoom(p)) : undefined; }
export function crown(p, force = false) {
  const r = get("realm"), cur = r.sovereign && players().find((x) => x.id === r.sovereign);
  if (r.sovereign === p.id) return true;
  if (r.sovereign && cur && isDoom(cur) && !force) return false;
  patch("realm", { sovereign: p.id, sovereignName: p.name, lockUntil: 0 });
  for (const d of dooms()) if (d.id !== p.id) say(d, `§a${p.name}§7 now rules Latveria.`);
  return true;
}
/** @returns {string|undefined} why the player may not command, or undefined */
export function denied(p) {
  if (!isDoom(p)) return "Only Doom commands here";
  crown(p);
  const r = get("realm"), t = now();
  if ((last.get(p.id) ?? -99) > t - 6) return "Too fast";
  last.set(p.id, t);
  if (r.sovereign === p.id) { sov.lock = t + 200; return undefined; }
  if (sov.lock > t) return `${r.sovereignName} has spoken`;
  return undefined;
}
const sov = { lock: 0 };

/** @param {"trio"|"sentinels"} group */
export function order(p, group, what, target) {
  const no = denied(p);
  if (no) { note(p, "§c" + no); p.playSound("doom.ui.deny"); return false; }
  const g = get(group);
  g.order = what;
  g.dim = p.dimension.id;
  g.anchor = what === "guard" || what === "hold" ? round(p.location) : undefined;
  focus[group] = what === "attack" && target && alive(target) ? target.id : undefined;
  save(group);
  p.playSound("doom.ui.command");
  sound(p.dimension, "doom.ui.command", p.location, 0.6);
  note(p, `§a${group === "trio" ? "Haazareth" : "Sentinels"}: §f${ORDER_TEXT[what]}`);
  return true;
}
export const focus = { trio: undefined, sentinels: undefined };
const round = (v) => ({ x: Math.round(v.x * 10) / 10, y: Math.round(v.y * 10) / 10, z: Math.round(v.z * 10) / 10 });
export const setSide = (e, side) => { for (const s of Object.values(SIDE)) if (s === side) e.addTag(s); else e.removeTag(s); };
export const far = (a, b) => (a.dimension.id !== b.dimension.id ? Infinity : V.dist(a.location, b.location));
