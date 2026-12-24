// Copied from the Doomsday add-on by tools/gen/ajar.py and renamed. Edit it there.
import { V, alive, after, now, rand, sideOf, steer } from "../core/util.js";
import { prop } from "../core/fx.js";
import { LIMIT } from "../config.js";

// At most a couple of units may commit to an attack on the same victim at once, and only one heavy. Keeps fights readable on a phone.
const tokens = new Map();
export function claim(target, unit, ticks, heavy) {
  const t = now(), l = (tokens.get(target.id) ?? []).filter((x) => x.until > t && x.unit !== unit);
  const same = l.filter((x) => x.side === unit.side);
  if (same.length >= LIMIT.attackTokens || (heavy && same.filter((x) => x.heavy).length >= LIMIT.heavyTokens)) { tokens.set(target.id, l); return false; }
  l.push({ unit, until: t + ticks, heavy, side: unit.side });
  tokens.set(target.id, l);
  return true;
}
export function release(unit) { for (const [k, l] of tokens) { const n = l.filter((x) => x.unit !== unit); if (n.length) tokens.set(k, n); else tokens.delete(k); } }

export class Unit {
  constructor(e, side) {
    this.e = e; this.side = side; this.cd = {}; this.until = 0; this.token = 0; this.stun = 0; this.held = []; this.falling = false;
    this.lod = 1; this.viewer = 0; this.armor = 1; this.seed = Math.random(); this.weak = 0;
    /** @type {any} */ this.target = undefined;
    /** @type {any} */ this.fixed = undefined;
    /** @type {(() => void) | undefined} */ this.onFall = undefined;
    this.heavyUntil = 0;
  }
  get busy() { return now() < this.until || this.falling; }
  get stunned() { return now() < this.stun; }
  ready(k) { return (this.cd[k] ?? 0) <= now(); }
  rest(k, t) { this.cd[k] = now() + t * rand(0.9, 1.15); }
  /** Start an action. Steps scheduled with the returned token die if the action is interrupted. */
  begin(ticks) { this.until = now() + ticks; return ++this.token; }
  step(token, delay, fn) { after(delay, () => { if (this.token === token && !this.falling && alive(this.e)) fn(); }); }
  hold(fx) { if (fx) this.held.push(fx); return fx; }
  letGo() { for (const f of this.held.splice(0)) f.end(); if (this.e.isValid) prop(this.e, "charged", false); }
  interrupt(ticks) {
    if (this.falling) return;
    this.token++; this.until = 0; this.letGo(); release(this);
    this.stun = Math.max(this.stun, now() + ticks);
  }
  gone() { this.token++; for (const f of this.held.splice(0)) f.end(); release(this); }
  /** Damage hook. Return false to swallow the hit. Runs in a before-event: no world edits here. */
  onHurt(ev, _info, _src) { ev.damage *= this.armor * (this.weak > now() ? 1.3 : 1); return true; }
  fall(_src) { this.e.kill(); }
  valid(t, r = 64) { return alive(t) && t.dimension.id === this.e.dimension.id && V.dist(t.location, this.e.location) < r && sideOf(t) !== this.side; }
}
/** Glide toward a point with eased arrival; used by everything that ignores gravity. */
export function glide(e, to, max, gain = 0.45) {
  const d = V.sub(to, e.location), l = V.len(d), sp = Math.min(max, l * 0.22);
  steer(e, V.mul(V.norm(d), sp), gain);
  return l;
}
export const bob = (seed, amp = 0.02) => Math.sin(now() * 0.09 + seed * 9) * amp;
