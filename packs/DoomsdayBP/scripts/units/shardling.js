import { COL, SIDE } from "../config.js";
import { V, face, foes, hurt, nearest, now, sideOf } from "../core/util.js";
import { burst, prop, sound } from "../core/fx.js";
import { Unit } from "./base.js";
import { setSide } from "./command.js";
import { register } from "./registry.js";

/** Broken ground with legs. It crouches for half a second, then throws itself at whoever is in front of it. */
class Shardling extends Unit {
  constructor(e) { super(e, "rogue"); setSide(e, SIDE.rogue); this.born = now(); }
  tick(t) {
    const e = this.e;
    if (t - this.born > 2400) { this.fall(); return; }
    if (this.busy || this.stunned) return;
    if (t % 10 === 0 || !this.valid(this.target, 40)) this.target = nearest(foes(e.dimension, e.location, 24, "rogue"), e.location);
    const g = this.target;
    if (!g || !this.ready("leap") || !e.isOnGround || V.dist(g.location, e.location) > 5.5) return;
    const k = this.begin(34); face(e, g.location); prop(e, "charged", true); sound(e.dimension, "doom.ui.warn", e.location, 0.5, 1.8);
    this.step(k, 11, () => {
      prop(e, "charged", false); const d = V.dirFlat(e.location, g.isValid ? g.location : e.location); e.applyKnockback({ x: d.x * 1.5, z: d.z * 1.5 }, 0.42); let hit = false;
      for (let i = 1; i < 9; i++) this.step(k, i * 2, () => { if (hit) return; for (const f of foes(e.dimension, e.location, 1.9, "rogue")) { hit = true; hurt(f, 6, e, { push: 0.5, lift: 0.2 }); } });
    });
    this.rest("leap", 60);
  }
  fall() { const e = this.e; burst(e.dimension, "shard", V.up(e.location, 0.4), { color: COL.tech, count: 14, critical: true }); burst(e.dimension, "smoke", e.location, { color: COL.steel, count: 5 }); sound(e.dimension, "doom.doom.explode", e.location, 0.4, 1.7); e.remove(); }
}
export const swarm = (dim) => dim.getEntities({ type: "doom:shardling" }).filter((e) => sideOf(e) === "rogue");
export function startShardlings() { register("doom:shardling", (e) => new Shardling(e)); }
