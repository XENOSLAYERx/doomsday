import { now } from "../core/util.js";
import { downed, witch } from "../units/haazareth.js";
import { activeOurs } from "../units/sentinel.js";
import { get, pref } from "../core/store.js";
import { battle } from "../heroes/director.js";
import { st } from "../doom/state.js";
import { filming } from "./cinema.js";

const G = (i) => String.fromCharCode(0xe200 + i);
const bar = (v, n, row) => { let s = ""; const u = (v / 100) * n; for (let i = 0; i < n; i++) s += G(row * 16 + (u >= i + 1 ? 2 : u >= i + 0.5 ? 1 : 0)); return s; };
const shown = new Map();
/** Action-bar status. Sent only when it changes, or just before the client would fade it. */
export function hud(p) {
  if (pref(p, "hud", true) === false || filming(p)) return;
  const s = st(p), t = now(), b = battle();
  let a = bar(s.power, 8, 0);
  if (s.flying) a += " " + G(40);
  if (s.ward) a += " " + G(41);
  let c = bar(s.dominion, 8, 1);
  if (s.dominion >= 100) c += G(42);
  if (get("trio").out) c += " " + ["emerald", "amethyst", "heliodor"].map((n, i) => (witch(n) && !downed(n) ? G(33 + i) : G(36 + i))).join("");
  const n = activeOurs().length;
  if (n) c += " " + G(39) + "§f" + n;
  if (b) c += ` §c${Math.max(0, b.lives)}`;
  const line = s.note && s.note.t > t ? s.note.s + "§r\n" : "", text = line + a + "\n" + c, last = shown.get(p.id);
  if (last && last.text === text && t - last.t < 30) return;
  shown.set(p.id, { text, t });
  p.onScreenDisplay.setActionBar(text);
}
export const dropHud = (id) => shown.delete(id);
