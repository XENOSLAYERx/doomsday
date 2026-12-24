import { BlockVolume, system, world } from "@minecraft/server";
import { COL, HUE, KIND, LIMIT, SIDE } from "../config.js";
import { get, patch, save } from "../core/store.js";
import { V, after, alive, benign, every, face, foes, heal, hurt, nearest, now, players, report, say, steer } from "../core/util.js";
import { anim, burst, glow, model, prop, ring, shake, sound } from "../core/fx.js";
import { note } from "../doom/state.js";
import { isDoom } from "../doom/suit.js";
import { Unit, claim } from "../units/base.js";
import { adopt, brains, register } from "../units/registry.js";
import { crown, denied, sovereign } from "../units/command.js";
import { sentinels, spawnSentinel } from "../units/sentinel.js";
import { staging } from "../units/haazareth.js";
import { KEEP } from "./keepdata.js";

const F = KEEP.floor, at = (o, a) => ({ x: o.x + a[0] + (Number.isInteger(a[0]) ? 0.5 : 0), y: o.y + a[1], z: o.z + a[2] + (Number.isInteger(a[2]) ? 0.5 : 0) });
let cache;
/** World-space markers of the finished fortress, or undefined. */
export function keep() {
  const k = get("keep");
  if (!k.built || !k.origin) return undefined;
  if (cache?.key === `${k.origin.x},${k.origin.y},${k.origin.z}`) return cache;
  const o = k.origin, zones = {};
  for (const [n, z] of Object.entries(KEEP.zones)) zones[n] = { name: z.name, cost: z.cost, p: at(o, z.at) };
  cache = { key: `${o.x},${o.y},${o.z}`, dim: k.dim, center: V.add(o, { x: 48, y: F, z: 48 }), gate: at(o, KEEP.gate), arena: at(o, KEEP.arena), balcony: at(o, KEEP.balcony), throne: at(o, KEEP.throne.at), zones, routes: KEEP.routes.map((r) => at(o, r)), guards: KEEP.guards.map((g) => at(o, g)), bays: KEEP.sentinels.map((s) => ({ p: at(o, s.at), yaw: s.yaw })), stage: Object.fromEntries(Object.entries(KEEP.stage).map(([n, p]) => [n, at(o, p)])) };
  return cache;
}
export const crippled = (zone) => get("keep").breached[zone] === true;

/** Raise Doomstadt north of the player. Nothing is placed until the site has been loaded and measured. */
export async function found(p) {
  const no = denied(p);
  if (no) return no;
  const k = get("keep"), dim = p.dimension;
  if (k.built) return "Doomstadt already stands";
  if (building) return "The towers are already rising";
  if (dim.id !== "minecraft:overworld") return "Latveria must stand under an open sky (Overworld)";
  building = true;
  const o = { x: Math.floor(p.location.x) - 48, y: 0, z: Math.floor(p.location.z) - 100 }, area = "doom_keep";
  const M = world.tickingAreaManager;
  try {
    if (M.hasTickingArea(area)) M.removeTickingArea(area);
    const box = { dimension: dim, from: { x: o.x, y: 0, z: o.z }, to: { x: o.x + 95, y: 0, z: o.z + 95 } };
    if (!M.hasCapacity(box)) { building = false; return "This world has no room for another ticking area. Remove one and try again."; }
    note(p, "§7Surveying the site…", 200);
    await M.createTickingArea(area, box);
    const hs = [];
    for (let x = 4; x < 96; x += 12) for (let z = 4; z < 96; z += 12) { const b = dim.getTopmostBlock({ x: o.x + x, z: o.z + z }); if (b) hs.push(b.y); }
    if (hs.length < 32) throw new Error("site did not load");
    hs.sort((a, b) => a - b);
    o.y = Math.min(Math.max(hs[Math.floor(hs.length * 0.55)] + 1, dim.heightRange.min + 2), dim.heightRange.max - KEEP.size[1] - 2 + F) - F;
    for (const q of players()) if (q.dimension.id === dim.id && q.location.x > o.x - 1 && q.location.x < o.x + 97 && q.location.z > o.z - 1 && q.location.z < o.z + 97) { M.removeTickingArea(area); building = false; return `${q.name} is standing on the site. Clear the ground to the north first.`; }
    const front = V.add(o, { x: 48, y: F + 6, z: 96 });
    sound(dim, "doom.doom.raise", p.location, 2);
    for (const piece of KEEP.pieces) {
      const c = { x: o.x + piece.x, y: o.y + piece.y, z: o.z + piece.z }, base = piece.y === 0;
      if (base && c.y < dim.heightRange.min) continue; // superflat: bedrock is right below, so the ground itself is the foundation
      // Footing under the plinth, only where there is air or water, so slopes and shorelines do not leave it floating.
      if (base) for (let y = 0; y < 24; y += 12) { const hi = o.y - 1 - y, lo = Math.max(dim.heightRange.min, hi - 11); if (hi > lo) dim.fillBlocks(new BlockVolume({ x: c.x, y: lo, z: c.z }, { x: c.x + 31, y: hi, z: c.z + 31 }), "minecraft:cobbled_deepslate", { blockFilter: { includeTypes: ["minecraft:air", "minecraft:water", "minecraft:flowing_water"] }, ignoreChunkBoundErrors: true }); }
      world.structureManager.place(piece.id, dim, c, { includeEntities: false });
      if (base) { await system.waitTicks(1); continue; }
      shake(dim, front, 0.5, 90, 0.6); sound(dim, "doom.sentinel.stomp", front, 1.4, 0.7);
      burst(dim, "dust", V.add(c, { x: 16, y: F, z: 32 }), { count: 20, size: 8 });
      await system.waitTicks(7);
    }
    patch("keep", { built: true, origin: o, dim: dim.id, breached: {} });
    for (const e of dim.getEntities({ location: V.add(o, { x: 48, y: F + 20, z: 48 }), maxDistance: 80, families: ["monster"], excludeFamilies: ["doomsday"] })) e.remove();
    garrison(true);
    await system.waitTicks(20);
    for (const q of players()) if (q.dimension.id === dim.id && V.dist(q.location, front) < 120) { q.onScreenDisplay.setTitle("§a§lLATVERIA", { fadeInDuration: 10, stayDuration: 70, fadeOutDuration: 20, subtitle: "§7Doomstadt rises" }); q.playMusic("music.doom.throne", { fade: 1 }); }
    return undefined;
  } catch (e) { report("found", e); return "The ground refused the towers. Try flatter, explored land."; } finally { building = false; try { if (M.hasTickingArea(area)) M.removeTickingArea(area); } catch { /* already gone */ } }
}
let building = false;

/** Throne, guards and dormant Sentinels. Only fills gaps, only in loaded chunks, never doubles anything. */
export function garrison(all = false) {
  const k = keep();
  if (!k) return;
  const dim = world.getDimension(k.dim), ok = (p) => { try { return dim.isChunkLoaded(p); } catch { return false; } };
  if (ok(k.throne)) { const t = dim.getEntities({ type: "doom:throne", location: k.throne, maxDistance: 8 }); if (!t.length) dim.spawnEntity("doom:throne", k.throne, { initialRotation: 0, initialPersistence: true }); t.slice(1).forEach((e) => e.remove()); }
  const posts = [...k.guards].reverse().slice(0, LIMIT.guards), have = [...brains.values()].filter((b) => b.kind === "guard" && b.e.isValid && b.post);
  for (const p of posts) if (ok(p) && !have.some((b) => V.dist(b.post, p) < 1.5)) { const e = dim.spawnEntity("doom:latverian_guard", p, { initialPersistence: true }); e.setDynamicProperty("doom:post", p); const b = adopt(e, true); if (b) b.post = p; if (!all) break; }
  k.bays.forEach((b, i) => { if (!ok(b.p)) return; if (!sentinels().some((s) => s.e.getDynamicProperty("doom:bay") === i) && (all || now() > (restock[i] ?? 0))) { restock[i] = now() + 6000; const e = spawnSentinel(dim, b.p, { dormant: true, variant: i === 1 ? 2 : 0, yaw: b.yaw }); e.addTag("doom_keep"); e.setDynamicProperty("doom:bay", i); } });
}
const restock = [6000, 6000, 6000];

class Guard extends Unit {
  constructor(e) { super(e, "doom"); this.kind = "guard"; e.addTag(SIDE.doom); /** @type {any} */ this.post = e.getDynamicProperty("doom:post"); this.idle = 0; }
  tick(t) {
    const e = this.e;
    if (this.stunned || this.busy) return;
    if (t % 8 === Math.floor(this.seed * 8)) this.target = nearest(foes(e.dimension, e.location, 22, "doom"), e.location);
    const x = this.target;
    if (!x) {
      if (!this.post || V.dist(this.post, e.location) < 2.5) { this.idle = 0; return; }
      if (this.idle++ > 400) { this.idle = 0; if (!players().some((p) => p.dimension.id === e.dimension.id && V.dist(p.location, e.location) < 20)) e.teleport(this.post); }
      else if (e.isOnGround && this.idle > 40) { face(e, this.post, 20); const d = V.dirFlat(e.location, this.post); steer(e, { x: d.x * 0.12, y: undefined, z: d.z * 0.12 }, 0.5); }
      return;
    }
    this.idle = 0;
    if (!alive(x) || V.dist(x.location, e.location) > 3.4 || !this.ready("sweep") || !claim(x, this, 24, false)) return;
    this.rest("sweep", 44); face(e, x.location);
    const k = this.begin(26); anim(e, "guard.thrust"); prop(e, "charged", true);
    this.step(k, 10, () => { prop(e, "charged", false); sound(e.dimension, "doom.hero.whoosh", e.location, 0.8, 0.9); for (const f of foes(e.dimension, V.mad(e.location, V.fromYaw(e.getRotation().y), 1.6), 2.4, "doom")) hurt(f, 7, e, { push: 0.7, lift: 0.2, kind: "melee" }); });
  }
  fall() { burst(this.e.dimension, "smoke", V.up(this.e.location, 1), { count: 8 }); this.gone(); after(1, () => { if (this.e.isValid) { restGuards = now() + 1200; this.e.kill(); } }); }
}
let restGuards = 0;

export function startLatveria() {
  register("doom:latverian_guard", (e) => new Guard(e));
  every(80, () => {
    const k = keep();
    if (!k || building) return true;
    const p = players().find((q) => isDoom(q) && q.dimension.id === k.dim && V.dist(q.location, k.center) < 100);
    if (p && now() > restGuards) garrison();
    return true;
  });
  // The throne: seat the sovereign, stage the coven on the stair, mend slowly.
  let seated;
  every(10, () => {
    const k = keep();
    if (!k) { staging.on = false; return true; }
    let rider;
    try { for (const t of world.getDimension(k.dim).getEntities({ type: "doom:throne", location: k.throne, maxDistance: 6 })) { rider = /** @type {any} */ (t.getComponent("minecraft:rideable")?.getRiders()?.[0]); if (rider && !isDoom(rider)) { t.getComponent("minecraft:rideable").ejectRider(rider); note(rider, "§cThis seat belongs to Doom"); rider = undefined; } } } catch (e) { if (!benign(e)) report("throne", e); }
    if (rider && rider.id !== seated) {
      crown(rider); sound(rider.dimension, "doom.ui.bell", rider.location, 1); ring(rider.dimension, V.up(rider.location, 0.1), COL.doom, 6, 16);
      rider.onScreenDisplay.setTitle("§r", { fadeInDuration: 6, stayDuration: 50, fadeOutDuration: 16, subtitle: `§7${sovereign()?.id === rider.id ? "§aLatveria kneels" : "§7You sit in the sovereign's absence"}` });
      staging.dim = k.dim; staging.marks = Object.fromEntries(Object.entries(k.stage).map(([n, p]) => [n, { p, look: V.add(p, { x: 0, y: 0, z: 10 }) }])); rider.playMusic("music.doom.throne", { fade: 1, loop: true });
    }
    if (!rider && seated) { const q = players().find((x) => x.id === seated); q?.stopMusic(); }
    seated = rider?.id; staging.on = !!rider && sovereign()?.id === rider.id;
    if (rider) { heal(rider, 1); if (now() % 40 < 10) burst(rider.dimension, "ember", V.up(rider.location, 1), { color: COL.doom, count: 4, size: 1.6 }); }
    return true;
  });
}
export function goThrone(p) {
  const k = keep();
  if (!k) return "Doomstadt has not been founded";
  model(p.dimension, V.up(p.location, 1.1), KIND.portal, { hue: HUE.doom, radius: 1.2, ticks: 20, yaw: p.getRotation().y });
  sound(p.dimension, "doom.doom.blink", p.location, 1);
  const to = V.add(k.zones.throne.p, { x: 0, y: 0, z: 0 });
  p.teleport(to, { dimension: world.getDimension(k.dim), facingLocation: k.throne });
  after(6, () => p.isValid && glow(p.dimension, V.up(p.location, 1), COL.doom, 2, 10));
  return undefined;
}
/** Forget the fortress so another can be founded. Blocks are left standing: this never deletes a player's builds. */
export function abandon(p) {
  const no = denied(p);
  if (no) return no;
  const k = keep();
  if (!k) return "Nothing to abandon";
  for (const b of [...brains.values()]) if ((b.kind === "guard" && b.post) || (b.kind === "sentinel" && b.dormant && b.e.isValid && b.e.hasTag("doom_keep"))) { try { b.e.remove(); } catch { /* unloaded */ } }
  patch("keep", { built: false, origin: undefined, breached: {} }); cache = undefined; staging.on = false;
  say(p, "§7Doomstadt is yours to rebuild elsewhere. The old walls remain."); save("keep");
  return undefined;
}
