// Copied from the Doomsday add-on by tools/gen/ajar.py and renamed. Edit it there.
import { world } from "@minecraft/server";
import { report } from "./util.js";

// One JSON document per concern, in world dynamic properties. Entities keep their own state in entity properties/tags.
const DEFAULTS = { watch: { won: 0, lost: 0 } };
const cache = {};
export function get(name) {
  if (!cache[name]) {
    let raw;
    try { raw = JSON.parse(/** @type {string} */ (world.getDynamicProperty("ajar:" + name)) ?? "{}"); } catch (e) { report("store " + name, e); raw = {}; }
    cache[name] = { ...structuredCopy(DEFAULTS[name] ?? {}), ...raw };
  }
  return cache[name];
}
const structuredCopy = (o) => JSON.parse(JSON.stringify(o));
export function save(name) { try { world.setDynamicProperty("ajar:" + name, JSON.stringify(cache[name])); } catch (e) { report("save " + name, e); } }
export function patch(name, o) { Object.assign(get(name), o); save(name); return cache[name]; }

export function pref(p, key, fallback) { try { return p.getDynamicProperty("ajar:" + key) ?? fallback; } catch { return fallback; } }
export function setPref(p, key, v) { p.setDynamicProperty("ajar:" + key, v); }
