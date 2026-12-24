// Copied from the Doomsday add-on by tools/gen/ajar.py and renamed. Edit it there.
import { EasingType, InputButton, InputPermissionCategory, ButtonState } from "@minecraft/server";
import { V, after, alive, benign, every, now, reach, report } from "../core/util.js";
import { reduced } from "../core/quality.js";
import { pref, setPref } from "../core/store.js";
import { st } from "../wright/state.js";

/** @type {Map<string, {until: number, stop: (skipped: boolean) => void}>} */
const busy = new Map();
export const filming = (p) => (busy.get(p.id)?.until ?? 0) > now();
/** End a player's scene early, whoever started it. */
export const cut = (p) => busy.get(p.id)?.stop(true);
/** Off with reduced motion or when cutscenes are switched off in Settings. Not tied to the quality profile: a camera costs a phone nothing. */
export const wants = (p) => !reduced(p) && pref(p, "scenes", true) !== false && !filming(p) && alive(p) && p.inputPermissions.isPermissionCategoryEnabled(InputPermissionCategory.LateralMovement); // someone else, or another add-on, already holds the camera
const clear = (dim, look, cam) => { const d = V.sub(cam, look), l = V.len(d), k = reach(dim, look, V.norm(d), l); return k < l - 0.2 ? V.mad(look, V.norm(d), Math.max(1.2, k - 0.6)) : cam; };
const val = (x) => (typeof x === "function" ? x() : x);

/**
 * Play shots for one player. shots: { at, look, ticks, to?, track? }: cut to `at`, then ease to `to`. `at`, `to` and `look` may be functions, read
 * when the shot starts; with `track` the camera keeps following `look`. The viewer cannot be hurt, and Sneak or Jump skips. Camera positions
 * are pulled in front of walls so interiors work. `done(skipped)` always runs once.
 */
export function play(p, shots, done) {
  const total = shots.reduce((a, s) => a + s.ticks, 0);
  if (!wants(p)) { if (done) after(1, () => done(false)); return false; }
  const t0 = now(), dim = p.dimension;
  st(p).safe = Math.max(st(p).safe, t0 + total + 20);
  let live = true, shot, from = 0, ended = 0;
  const lock = (on) => { try { p.inputPermissions.setPermissionCategory(InputPermissionCategory.LateralMovement, !on); p.inputPermissions.setPermissionCategory(InputPermissionCategory.Jump, !on); } catch (e) { report("input", e); } };
  const stop = (skipped) => {
    if (!live) return;
    live = false; busy.delete(p.id);
    try { if (p.isValid) { p.camera.clear(); lock(false); setPref(p, "filming", undefined); st(p).safe = Math.min(st(p).safe, now() + 20); } } catch (e) { if (!benign(e)) report("camera", e); }
    done?.(skipped);
  };
  busy.set(p.id, { until: t0 + total + 6, stop });
  const cam = (at, look, time, ease) => p.camera.setCamera("minecraft:free", { location: clear(dim, look, at), facingLocation: look, ...(time ? { easeOptions: { easeTime: time, easeType: ease } } : {}) });
  lock(true); setPref(p, "filming", true);
  every(1, () => {
    if (!live) return false;
    if (!p.isValid) { live = false; busy.delete(p.id); done?.(true); return false; }
    const t = now() - t0;
    if (t >= total || !alive(p)) { stop(false); return false; }
    try {
      if (t > 10 && (p.isSneaking || p.inputInfo.getButtonState(InputButton.Jump) === ButtonState.Pressed)) { stop(true); return false; }
      while (!shot || t >= ended) { shot = shots[from++]; const start = ended; ended = start + shot.ticks; shot.t0 = start; shot.a = val(shot.at); shot.b = val(shot.to); shot.l = val(shot.look); cam(shot.a, shot.l); }
      const k = t - shot.t0;
      if (shot.track) { // steer by hand: the look point moves, so the move is re-aimed a few times a second and eased across the gap
        if (k && k % 3 === 0) { const f = Math.min(1, (k + 3) / shot.ticks), e = f * f * (3 - 2 * f); cam(shot.b ? V.lerp(shot.a, shot.b, e) : shot.a, val(shot.look), 0.2, EasingType.Linear); }
      } else if (k === 1 && shot.b) cam(shot.b, shot.l, Math.max(0.1, (shot.ticks - 2) / 20), EasingType.InOutSine);
    } catch (e) { if (!benign(e)) report("shot", e); stop(false); return false; }
    return true;
  });
  return true;
}
/** Low hero angle that drifts across a subject. */
export function reveal(p, at, from, o = {}) {
  const d = V.dirFlat(at, from), r = V.right(d), look = V.up(at, o.h ?? 1.3), dist = o.dist ?? 5;
  return play(p, [{ at: V.add(V.mad(V.mad(at, d, dist), r, -dist * 0.35), { x: 0, y: o.low ?? 0.6, z: 0 }), to: V.add(V.mad(V.mad(at, d, dist * 0.8), r, dist * 0.35), { x: 0, y: (o.low ?? 0.6) + 0.7, z: 0 }), look, ticks: o.ticks ?? 50 }], o.done);
}
/** A crash or quit mid-shot must never leave someone unable to walk. */
export function restoreInput(p) { try { p.inputPermissions.setPermissionCategory(InputPermissionCategory.LateralMovement, true); p.inputPermissions.setPermissionCategory(InputPermissionCategory.Jump, true); p.camera.clear(); } catch { /* left */ } }
