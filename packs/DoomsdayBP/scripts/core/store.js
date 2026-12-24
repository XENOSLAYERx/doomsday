import { world } from "@minecraft/server";
import { report } from "./util.js";

// One JSON document per concern, in world dynamic properties. Entities keep their own state in entity properties/tags.
const DEFAULTS = {
  realm: { sovereign: undefined, sovereignName: "", lockUntil: 0, allegiance: 0, invasions: "occasional", wins: 0, losses: 0, heroes: {} },
  trio: { out: false, order: "follow", anchor: undefined, dim: undefined, down: {} },
  sentinels: { order: "follow", anchor: undefined, dim: undefined },
  cosmos: { hour: "natural", haze: "none", gravity: "natural", beasts: "natural", held: 0, merged: 0 },
  keep: { built: false, building: undefined, origin: undefined, dim: "minecraft:overworld", breached: {}, version: 1 },
};
const cache = {};
export function get(name) {
  if (!cache[name]) {
    let raw;
    try { raw = JSON.parse(/** @type {string} */ (world.getDynamicProperty("doom:" + name)) ?? "{}"); } catch (e) { report("store " + name, e); raw = {}; }
    cache[name] = { ...structuredCopy(DEFAULTS[name] ?? {}), ...raw };
  }
  return cache[name];
}
const structuredCopy = (o) => JSON.parse(JSON.stringify(o));
export function save(name) { try { world.setDynamicProperty("doom:" + name, JSON.stringify(cache[name])); } catch (e) { report("save " + name, e); } }
export function patch(name, o) { Object.assign(get(name), o); save(name); return cache[name]; }

export function pref(p, key, fallback) { try { return p.getDynamicProperty("doom:" + key) ?? fallback; } catch { return fallback; } }
export function setPref(p, key, v) { p.setDynamicProperty("doom:" + key, v); }
