import { COL, DOOR } from "../config.js";
import { after, benign, clamp, report } from "../core/util.js";
import { burst, prop, sound } from "../core/fx.js";

const LIGHT = [COL.lamp, COL.frost, COL.black, COL.thorn, COL.stone, COL.brass];
/**
 * A door standing in thin air. It swings open at once and shuts by itself. `tilt` 90 lays it on its back (a trapdoor), -90 face down.
 * @param {{kind?: keyof typeof DOOR, yaw?: number, tilt?: number, size?: number, ticks?: number, wait?: number, quiet?: boolean}} o
 */
export function door(dim, at, o = {}) {
  const kind = DOOR[o.kind ?? "oak"], col = LIGHT[kind];
  let e;
  try { e = dim.spawnEntity("ajar:door", at, { initialPersistence: false, initialRotation: o.yaw ?? 0 }); } catch (x) { if (!benign(x)) report("door", x); return undefined; }
  e.addTag("ajar_door"); prop(e, "kind", kind); prop(e, "tilt", clamp(o.tilt ?? 0, -90, 90)); prop(e, "size", o.size ?? 1);
  let live = true;
  const open = () => { if (!live) return; prop(e, "open", true); if (!o.quiet) sound(dim, "ajar.fx.open", at, 1, 1 / Math.sqrt(o.size ?? 1)); burst(dim, "ember", { x: at.x, y: at.y + (o.tilt ? 0.2 : 1.2), z: at.z }, { color: col, count: 10, size: 0.9 }); };
  const end = (slam = false) => {
    if (!live) return; live = false; prop(e, "open", false);
    sound(dim, "ajar.fx.shut", at, slam ? 1.6 : 0.7, slam ? 0.8 : 1.15);
    after(slam ? 9 : 6, () => prop(e, "size", 0)); after(slam ? 16 : 13, () => { if (e.isValid) e.remove(); });
  };
  if (o.wait) after(o.wait, open); else after(1, open);
  if (o.ticks) after(o.ticks, () => end());
  return { e, end, at, col };
}
/** Doors are never saved with the world, but a crash can leave one standing. */
export function sweepDoors(dims) { for (const d of dims) try { for (const e of d.getEntities({ type: "ajar:door" })) e.remove(); } catch { /* not loaded */ } }
