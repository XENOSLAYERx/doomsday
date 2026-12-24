// Copied from the Doomsday add-on by tools/gen/ajar.py and renamed. Edit it there.
import { system, MemoryTier } from "@minecraft/server";
import { QUALITY, QUALITY_ORDER } from "../config.js";
import { pref, setPref } from "./store.js";
import { players, clamp } from "./util.js";

// What Bedrock really exposes: memory tier, max render distance, platform and graphics mode per client, plus server tick time.
// It does NOT expose client FPS or temperature, so this never claims to measure them.
const state = { tps: 20, last: Date.now(), n: 0, penalty: 0 };

export function detect(p) {
  try {
    const i = p.clientSystemInfo, t = i.memoryTier ?? MemoryTier.Mid;
    let s = t <= MemoryTier.SuperLow ? 0 : t <= MemoryTier.Low ? 1 : t <= MemoryTier.Mid ? 1 : 2;
    if (i.maxRenderDistance <= 10) s = Math.min(s, 0); else if (i.maxRenderDistance <= 16) s = Math.min(s, 1);
    if (p.graphicsMode === "Simple") s = Math.min(s, 1);
    if (i.platformType !== "Mobile" && t >= MemoryTier.High) s = 3;
    return QUALITY_ORDER[clamp(s, 0, 3)];
  } catch { return "balanced"; }
}
const cache = new Map();
export function profileName(p) {
  const set = pref(p, "quality", "auto");
  if (set !== "auto") return /** @type {string} */ (set);
  let c = cache.get(p.id);
  if (!c || system.currentTick - c.at > 600) cache.set(p.id, (c = { at: system.currentTick, name: detect(p) }));
  return QUALITY_ORDER[clamp(QUALITY_ORDER.indexOf(c.name) - state.penalty, 0, 3)];
}
export const profile = (p) => QUALITY[profileName(p)] ?? QUALITY.balanced;
export const setQuality = (p, name) => { setPref(p, "quality", name); cache.delete(p.id); };
export const forget = (id) => cache.delete(id);
export const tps = () => state.tps;
/** Cinematic cameras and shake can be switched off independently of the profile (motion sensitivity). */
export const reduced = (p) => pref(p, "reducedMotion", false) === true;

export function startGovernor() {
  system.runInterval(() => {
    const t = Date.now(), v = clamp(40000 / Math.max(1, t - state.last), 0, 20);
    state.last = t;
    state.tps = state.tps * 0.6 + v * 0.4;
    // Two-sided hysteresis so the look does not flicker between tiers.
    if (state.tps < 16) state.n = Math.min(0, state.n) - 1; else if (state.tps > 19) state.n = Math.max(0, state.n) + 1; else state.n = 0;
    if (state.n <= -2) { state.penalty = Math.min(3, state.penalty + 1); state.n = 0; }
    if (state.n >= 8) { state.penalty = Math.max(0, state.penalty - 1); state.n = 0; }
  }, 40);
}
export const status = () => ({ tps: Math.round(state.tps * 10) / 10, penalty: state.penalty, players: players().length });
