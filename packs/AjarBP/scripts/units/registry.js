// Copied from the Doomsday add-on by tools/gen/ajar.py and renamed. Edit it there.
import { system, world } from "@minecraft/server";
import { prop } from "../core/fx.js";
import { benign, now, report } from "../core/util.js";

/** Every scripted unit has exactly one brain, keyed by entity id. Brains are rebuilt from entity state after a reload. */
export const brains = new Map();
const factories = new Map();
export const register = (typeId, make) => factories.set(typeId, make);
export const brain = (e) => (e ? brains.get(e.id) : undefined);
export function adopt(e, fresh = false) {
  if (brains.has(e.id)) return brains.get(e.id);
  const make = factories.get(e.typeId);
  if (!make) return undefined;
  try { const b = make(e, fresh); if (b) brains.set(e.id, b); return b; } catch (x) { report("adopt " + e.typeId, x); return undefined; }
}
export function drop(id) { const b = brains.get(id); brains.delete(id); b?.gone?.(); }

export function startUnits() {
  world.afterEvents.entitySpawn.subscribe((ev) => { if (ev.entity.isValid && factories.has(ev.entity.typeId)) adopt(ev.entity, ev.cause === "Spawned"); });
  world.afterEvents.entityLoad.subscribe((ev) => { if (ev.entity.isValid && factories.has(ev.entity.typeId)) adopt(ev.entity); });
  world.afterEvents.entityRemove.subscribe((ev) => drop(ev.removedEntityId));
  world.afterEvents.entityDie.subscribe((ev) => { const id = ev.deadEntity?.id; if (id && brains.has(id)) drop(id); });
  for (const d of ["overworld", "nether", "the_end"]) try { for (const e of world.getDimension(d).getEntities({ families: ["ajar_kin"] })) adopt(e); } catch { /* not loaded */ }
  system.runInterval(() => {
    const t = now();
    let i = 0;
    for (const [id, b] of brains) {
      i++;
      if (!b.e.isValid) { drop(id); continue; }
      // Far or idle units think less often; anything mid-attack always gets full rate so timings never drift.
      if (!b.busy && !b.staged && b.lod > 1 && (t + i) % b.lod) continue;
      const mood = !b.falling && !b.staged && (b.target || b.busy) ? 1 : 0; // the client leans, raises fists and loosens cloth from this
      if (b.kind !== "sentinel" && mood !== b.mood) { b.mood = mood; prop(b.e, "mood", mood); }
      try { b.tick(t); } catch (x) { if (!benign(x)) report("tick " + b.e.typeId, x); }
    }
  }, 1);
  system.runInterval(() => {
    const ps = world.getAllPlayers();
    for (const b of brains.values()) {
      try {
        let d = Infinity;
        for (const p of ps) if (p.dimension.id === b.e.dimension.id) d = Math.min(d, Math.hypot(p.location.x - b.e.location.x, p.location.z - b.e.location.z));
        b.viewer = d; b.lod = d < 40 ? 1 : d < 72 ? 3 : 8;
      } catch { /* unloading */ }
    }
  }, 20);
}
