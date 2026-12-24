import { FORM } from "../config.js";
import { pref } from "../core/store.js";

/** Which ruler's armor this player wears. "sovereign" is the add-on's first armor; the others come from worlds seen in the Convergence. */
export const formOf = (p) => { const f = String(pref(p, "form", "sovereign")); return f in FORM ? f : "sovereign"; };
export const form = (p) => FORM[formOf(p)];
/** The item id of one armor piece in the form being worn. */
export const piece = (p, k) => { const f = formOf(p); return f === "sovereign" ? k : `${f}_${k}`; };
/** Some hotbar powers become something else in another ruler's hands. */
export const swapped = (p, id) => form(p).swap[id] ?? id;
