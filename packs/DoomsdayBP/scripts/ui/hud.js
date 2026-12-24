import { world } from "@minecraft/server";
import { now } from "../core/util.js";
import { downed, witch } from "../units/haazareth.js";
import { activeOurs } from "../units/sentinel.js";
import { get, pref } from "../core/store.js";
import { battle } from "../heroes/director.js";
import { st } from "../doom/state.js";
import { isDoom } from "../doom/suit.js";
import { filming } from "./cinema.js";

const G = (i) => String.fromCharCode(0xe200 + i);
const bar = (v, n, row) => { let s = ""; const u = (v / 100) * n; for (let i = 0; i < n; i++) s += G(row * 16 + (u >= i + 1 ? 2 : u >= i + 0.5 ? 1 : 0)); return s; };
const shown = new Map(), subs = new Map(), switched = new Map();
const TIP = 42; // how long the client keeps an item's name on screen after a slot change, with a margin

function wrap(s, w = 44) {
  const out = [""];
  for (const x of s.split(" ")) { const l = out[out.length - 1]; if (l && l.length + x.length + 1 > w) out.push(x); else out[out.length - 1] = l ? l + " " + x : x; }
  return out.join("\n§f");
}
/** Film-style subtitle: speaker on one line, words below. Works for Dooms and bystanders, inside cutscenes and out. */
export function caption(p, who, text, ticks = 56) { subs.set(p.id, { until: now() + ticks, s: `${who}§r${text ? "\n§f" + wrap(text) : ""}` }); hud(p); }
export const captioned = (p) => (subs.get(p.id)?.until ?? 0) > now();

/** One line: power, Dominion, then only what matters now. It hides while a cutscene runs, while everything is full and quiet, and while the client shows an item name in the same place. */
function status(p, t) {
  if (!isDoom(p) || pref(p, "hud", true) === false || filming(p) || t - (switched.get(p.id) ?? -99) < TIP) return "";
  const s = st(p), b = battle(), n = activeOurs().length, down = get("trio").out ? ["emerald", "amethyst", "heliodor"].filter((x) => downed(x) || !witch(x)).length : 0;
  const line = s.note && s.note.t > t ? s.note.s + "§r" : "";
  if (s.power >= 99.5 && !b && !s.flying && !s.ward && !line) return "";
  let a = bar(s.power, 6, 0) + " " + bar(s.dominion, 5, 1);
  if (s.dominion >= 100) a += G(42);
  if (s.flying) a += G(40);
  if (s.ward) a += G(41);
  if (down) a += " " + ["emerald", "amethyst", "heliodor"].map((x, i) => (downed(x) || !witch(x) ? G(36 + i) : G(33 + i))).join("");
  if (n && b) a += " " + G(39) + "§f" + n;
  if (b) a += ` §c${Math.max(0, b.lives)}`;
  return (line ? line + "\n" : "") + a;
}
/** Sent only when it changes, or just before the client would fade it. */
export function hud(p) {
  const t = now(), sub = subs.get(p.id), last = shown.get(p.id);
  if (sub && sub.until <= t) subs.delete(p.id);
  const text = sub && sub.until > t ? sub.s : status(p, t);
  if (!text && !last?.text) return;
  if (last && last.text === text && t - last.t < 30) return;
  shown.set(p.id, { text, t });
  p.onScreenDisplay.setActionBar(text || "§r");
}
export const dropHud = (id) => { shown.delete(id); subs.delete(id); switched.delete(id); };
export function startHud() { world.afterEvents.playerHotbarSelectedSlotChange.subscribe(({ player: p }) => { switched.set(p.id, now()); if (isDoom(p)) hud(p); }); }
