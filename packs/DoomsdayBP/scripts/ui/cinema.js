import { EasingType, InputPermissionCategory, system } from "@minecraft/server";
import { V, after, alive, benign, every, now, players, reach, report } from "../core/util.js";
import { profile, reduced } from "../core/quality.js";
import { st } from "../doom/state.js";

const busy = new Map();
export const filming = (p) => (busy.get(p.id) ?? 0) > now();
/** Off in the Performance profile, with reduced motion, or while the player is already fighting for their life. */
export const wants = (p) => profile(p).camera && !reduced(p) && !filming(p) && alive(p);
const clear = (dim, look, cam) => { const d = V.sub(cam, look), l = V.len(d), k = reach(dim, look, V.norm(d), l); return k < l - 0.2 ? V.mad(look, V.norm(d), Math.max(1.2, k - 0.6)) : cam; };

/**
 * Play shots for one player. shots: { at, look, ticks, to? }: cut to `at`, then ease to `to`. Never longer than ~6 s; the subject cannot be hurt;
 * sneaking skips. Camera positions are pulled in front of walls so interiors work.
 */
export function play(p, shots, done) {
  const total = shots.reduce((a, s) => a + s.ticks, 0);
  if (!wants(p)) { if (done) after(1, done); return false; }
  busy.set(p.id, now() + total + 6);
  st(p).safe = Math.max(st(p).safe, now() + total + 20);
  let live = true;
  const lock = (on) => { try { p.inputPermissions.setPermissionCategory(InputPermissionCategory.LateralMovement, !on); p.inputPermissions.setPermissionCategory(InputPermissionCategory.Jump, !on); } catch (e) { report("input", e); } };
  const stop = () => { if (!live) return; live = false; busy.delete(p.id); try { if (p.isValid) { p.camera.clear(); lock(false); } } catch (e) { if (!benign(e)) report("camera", e); } done?.(); };
  lock(true);
  let t = 0;
  for (const s of shots) {
    const start = t;
    system.runTimeout(() => {
      if (!live || !p.isValid) return;
      try {
        const look = typeof s.look === "function" ? s.look() : s.look, a = clear(p.dimension, look, s.at);
        p.camera.setCamera("minecraft:free", { location: a, facingLocation: look });
        if (s.to) system.runTimeout(() => { if (live && p.isValid) try { p.camera.setCamera("minecraft:free", { location: clear(p.dimension, look, s.to), facingLocation: look, easeOptions: { easeTime: Math.max(0.1, (s.ticks - 2) / 20), easeType: EasingType.InOutSine } }); } catch { /* left */ } }, 1);
      } catch (e) { if (!benign(e)) report("shot", e); stop(); }
    }, Math.max(1, start));
    t += s.ticks;
  }
  every(2, () => { if (!live) return false; if (!p.isValid) { live = false; busy.delete(p.id); return false; } if (p.isSneaking && t > 0 && now() > (busy.get(p.id) ?? 0) - total + 8) { stop(); return false; } return true; });
  after(total, stop);
  return true;
}
/** Low hero angle that drifts across a subject. */
export function reveal(p, at, from, o = {}) {
  const d = V.dirFlat(at, from), r = V.right(d), look = V.up(at, o.h ?? 1.3), dist = o.dist ?? 5;
  return play(p, [{ at: V.add(V.mad(V.mad(at, d, dist), r, -dist * 0.35), { x: 0, y: o.low ?? 0.6, z: 0 }), to: V.add(V.mad(V.mad(at, d, dist * 0.8), r, dist * 0.35), { x: 0, y: (o.low ?? 0.6) + 0.7, z: 0 }), look, ticks: o.ticks ?? 50 }], o.done);
}
/** Doom's own entrance: boots to mask, then out to a wide. */
export function doomEntrance(p, done) {
  const f = V.fromYaw(p.getRotation().y), r = V.right(f), o = { ...p.location };
  return play(p, [
    { at: V.add(V.mad(V.mad(o, f, 2.6), r, 0.9), { x: 0, y: 0.35, z: 0 }), to: V.add(V.mad(V.mad(o, f, 2.1), r, -0.5), { x: 0, y: 1.75, z: 0 }), look: V.up(o, 1.45), ticks: 46 },
    { at: V.add(V.mad(V.mad(o, f, 6), r, -2.4), { x: 0, y: 1, z: 0 }), to: V.add(V.mad(V.mad(o, f, 8), r, 1.5), { x: 0, y: 2.6, z: 0 }), look: V.up(o, 1.4), ticks: 44 },
  ], done);
}
export function release() { for (const p of players()) if (busy.has(p.id)) { try { p.camera.clear(); } catch { /* left */ } busy.delete(p.id); } }
/** A crash or quit mid-shot must never leave someone unable to walk. */
export function restoreInput(p) { try { p.inputPermissions.setPermissionCategory(InputPermissionCategory.LateralMovement, true); p.inputPermissions.setPermissionCategory(InputPermissionCategory.Jump, true); p.camera.clear(); } catch { /* left */ } }
