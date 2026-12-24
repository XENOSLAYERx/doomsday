import { ItemStack, system, world } from "@minecraft/server";
import { COL } from "../config.js";
import { get, patch, pref } from "../core/store.js";
import { V, after, alive, every, face, ground, heal, hp, now, pick, players, rand, report } from "../core/util.js";
import { anim, burst, ring, sound } from "../core/fx.js";
import { filming, play } from "../ui/cinema.js";
import { SPEC, depart, spawnKin } from "../units/kin.js";
import { wrights } from "../wright/role.js";
import { watchBattle } from "./debug.js";

/** The Common Watch: whoever happens to be holding the world this week. All lines are original. */
const LINES = {
  bellwether: { open: ["You have been leaving doors open.", "Things wander in."], ring: ["Count the strokes and jump."], low: "I have held this hill in worse weather.", two: "Flock! To me!", three: "Pell! Tansy! Up you get, we are not finished!", win: "Close it behind you. That is all I ever asked.", lose: "Fair. Then you mind the gate tonight.", go: ["Mind your feet!", "Heel!", "Not that way."] },
  pell_quarry: { open: ["Shoddy hinges.", "I can hear them from the quarry."], low: "That wall will want repointing.", go: ["Lift with your knees!", "Coming down!", "Stand still, it is only a brick."] },
  mother_tansy: { open: ["Hush now. You are upsetting the girls."], low: "Now they are cross.", go: ["Off you go, my loves.", "Do not flap, dear.", "Smoke, then sting."] },
};
/** @type {any} */ let B;
export const battle = () => B;
const NEARBY = 64;
const audience = () => (B ? players().filter((p) => p.dimension.id === B.dim.id && V.flat(p.location, B.at) < NEARBY) : []);
const fighters = () => audience().filter((p) => p.hasTag("ajar_wright"));
const line = (id, text) => { for (const p of audience()) { try { p.onScreenDisplay.setActionBar(`${SPEC[id].name}§r§f: ${text}`); p.playSound("ajar.fx.voice", { volume: 0.5, pitch: id === "pell_quarry" ? 0.7 : id === "mother_tansy" ? 1.2 : 0.95 }); } catch { /* left */ } } };
const title = (a, b, o = {}) => { for (const p of audience()) try { p.onScreenDisplay.setTitle(a, { subtitle: b, fadeInDuration: 4, stayDuration: 34, fadeOutDuration: 12, ...o }); } catch { /* left */ } };
const spot = (dir, r) => { const p = V.mad(B.at, dir, r); return ground(B.dim, V.up(p, 8), 28, 1) ?? p; };

export function start(p) {
  if (B) return "The Watch is already here.";
  if (p.dimension.id !== "minecraft:overworld") return "The Watch only keeps the overworld.";
  const g = ground(p.dimension, p.location, 12, 2); if (!g || !sky(p.dimension, g)) return "Stand somewhere open. She likes to come in from above.";
  const won = get("watch").won, m = 1 + Math.min(4, won) * 0.12, crowd = Math.max(1, wrights().filter((q) => V.dist(q.location, p.location) < NEARBY).length);
  B = { host: p.id, dim: p.dimension, at: g, act: 0, lives: 3, team: [], staging: true, might: m, tough: 1 + (crowd - 1) * 0.5 + Math.min(4, won) * 0.1, dead: new Set(), last: 0, over: false, squad: { onCombo: (n) => { if (!B) return; title(" ", `§6${n}`, { stayDuration: 18 }); sound(B.dim, "ajar.fx.arrive", B.at, 1); } } };
  world.setDynamicProperty("ajar:fighting", true); arrive().catch((e) => { report("arrive", e); end(); }); return undefined;
}
const sky = (dim, g) => { try { return !dim.getBlockFromRay(V.up(g, 2), { x: 0, y: 1, z: 0 }, { maxDistance: 22, includePassableBlocks: false }); } catch { return true; } };
const add = (id, at, o) => { const h = spawnKin(id, B.dim, at, { squad: B.squad, might: B.might, tough: B.tough, ...o }); if (h) { B.team.push(h); h.onFall = () => fallen(h); if (h.boss) h.onLow = (n) => phase(h, n); } return h; };

/** Nobody appears from nothing: the mason drops from a height, the beekeeper walks out of her swarm, and a bell is heard long before Bellwether is seen. */
async function arrive() {
  const b = B, host = players().find((p) => p.id === b.host), f = V.fromYaw(host.getRotation().y), s = V.right(f), wait = (t) => system.waitTicks(t), on = () => B === b && !b.over;
  const film = fighters().filter((p) => !filming(p)), a = spot(V.norm(V.mad(f, s, 0.45)), 11), c = spot(V.norm(V.mad(f, s, -0.45)), 11), mid = spot(f, 10), eye = V.up(host.location, 1.9);
  const shots = [{ at: V.up(V.mad(eye, f, -3), 1), to: V.up(V.mad(eye, f, -2), 3.4), look: V.up(mid, 9), ticks: 46 }, { at: V.add(V.mad(a, f, -5), { x: 0, y: 1, z: 0 }), to: V.add(V.mad(a, f, -4), { x: 0, y: 1.6, z: 0 }), look: V.up(a, 1.4), ticks: 50 }, { at: V.add(V.mad(c, f, -5), { x: 0, y: 2, z: 0 }), to: V.add(V.mad(c, f, -3.6), { x: 0, y: 1.3, z: 0 }), look: V.up(c, 1.4), ticks: 54 }, { at: V.up(V.mad(mid, f, -9), 2.6), to: V.up(V.mad(mid, f, -7), 2), look: V.up(mid, 1.4), ticks: 50 }];
  for (const p of film) play(p, shots);
  title("§6§lTHE COMMON WATCH", "§7Someone has noticed the doors", { stayDuration: 40 }); for (let i = 0; i < 3; i++) after(2 + i * 15, () => on() && sound(b.dim, "ajar.fx.bell", V.up(mid, 6), 2, 0.6 + i * 0.1));
  await wait(48); if (!on()) return;
  const pq = add("pell_quarry", V.up(a, 9), { staged: true, yaw: V.yaw(V.dirFlat(a, host.location)) }); if (pq) pq.gaze = () => host.location;
  after(14, () => { if (!on() || !pq?.e.isValid) return; depart("pell_quarry", b.dim, a); anim(pq.e, "hero.slam"); }); await wait(20); if (!on()) return; line("pell_quarry", LINES.pell_quarry.open[0]); await wait(28); if (!on()) return;
  depart("mother_tansy", b.dim, c); await wait(8); if (!on()) return; const mt = add("mother_tansy", c, { staged: true, yaw: V.yaw(V.dirFlat(c, host.location)) }); if (mt) { mt.gaze = () => host.location; mt.mark = V.mad(c, f, -1.4); anim(mt.e, "hero.summon"); }
  await wait(12); if (!on()) return; line("mother_tansy", LINES.mother_tansy.open[0]); await wait(36); if (!on()) return; line("pell_quarry", LINES.pell_quarry.open[1]); if (pq?.e.isValid) anim(pq.e, "hero.point");
  await until(() => !film.some((p) => p.isValid && filming(p)), 90); if (!on()) return;
  b.staging = false; b.act = 1; for (const h of b.team) h.unstage(); title(" ", "§7Pell Quarry and Mother Tansy", { stayDuration: 26 });
}
const until = async (fn, max) => { for (let i = 0; i < max; i += 2) { if (fn()) return true; await system.waitTicks(2); } return false; };

function fallen(h) {
  if (!B || B.over) return; const b = B; b.team = b.team.filter((x) => x !== h);
  if (h.boss) { b.over = true; victory(h).catch((e) => { report("victory", e); end(); }); return; }
  line(h.id, LINES[h.id].low);
  if (b.act === 1 && !b.team.length) { b.act = 2; b.staging = true; bell().catch((e) => { report("bell", e); end(); }); }
}
/** Act two. She has been ringing the whole time. */
async function bell() {
  const b = B, on = () => B === b && !b.over; await system.waitTicks(50); if (!on()) return;
  const host = fighters()[0] ?? players()[0]; if (!host) return end(); b.at = ground(b.dim, host.location, 20, 2) ?? b.at;
  const f = V.fromYaw(host.getRotation().y), mid = spot(f, 9), film = fighters(); sound(b.dim, "ajar.fx.bell", V.up(mid, 10), 2, 0.5);
  const h = add("bellwether", V.up(mid, 20), { staged: true, boss: true, yaw: V.yaw(V.dirFlat(mid, host.location)) }); if (!h) return end(); h.gaze = () => host.location; h.mark = V.up(mid, 1.2);
  for (const p of film) play(p, [{ at: V.up(V.mad(mid, f, -7), 1), look: () => (h.e.isValid ? V.up(h.e.location, 1) : V.up(mid, 6)), ticks: 44, track: true }, { at: V.add(V.mad(mid, f, -3.6), { x: 0, y: 1.6, z: 0 }), to: V.add(V.mad(mid, f, -2.9), { x: 0, y: 2.6, z: 0 }), look: V.up(mid, 2.6), ticks: 62 }]);
  every(4, () => { if (!on() || !h.staged || !h.e.isValid) return false; burst(b.dim, "ember", h.e.location, { color: COL.lamp, count: 6, size: 1.4 }); return true; });
  await system.waitTicks(40); if (!on()) return; ring(b.dim, V.up(mid, 0.2), COL.lamp, 7, 14, true); sound(b.dim, "ajar.fx.bell", mid, 2, 0.8); if (h.e.isValid) anim(h.e, "hero.arrive"); await system.waitTicks(10); if (!on()) return; line("bellwether", LINES.bellwether.open[0]); await system.waitTicks(30); if (!on()) return; line("bellwether", LINES.bellwether.open[1]);
  await until(() => !film.some((p) => p.isValid && filming(p)), 90); if (!on()) return; title("§6§lBELLWETHER", "§7Shepherd of the Common"); h.unstage(); h.e.triggerEvent("ajar:boss_on"); b.staging = false; after(60, () => on() && line("bellwether", LINES.bellwether.ring[0]));
}
function phase(h, n) {
  if (!B || B.over) return; const b = B; h.interrupt(10); h.cd = {}; ring(b.dim, V.up(h.e.location, 0.4), COL.lamp, 10, 16, true); sound(b.dim, "ajar.fx.bell", h.e.location, 2, 0.6); anim(h.e, "hero.rally"); h.e.addEffect("resistance", 30, { amplifier: 4, showParticles: false }); h.might = b.might * (1 + 0.12 * (n - 1));
  if (n === 2) { title(" ", "§6THE FLOCK IS CALLED"); line("bellwether", LINES.bellwether.two); return; }
  title(" ", "§6THE WATCH STANDS TOGETHER"); line("bellwether", LINES.bellwether.three);
  for (const [i, id] of ["pell_quarry", "mother_tansy"].entries()) after(24 + i * 16, () => { if (B !== b || b.over || !h.e.isValid) return; const at = ground(b.dim, V.up(V.add(h.e.location, { x: i ? 5 : -5, y: 0, z: 3 }), 5), 16, 1) ?? h.e.location; depart(id, b.dim, at); const k = add(id, at, {}); if (k) hp(k.e).c.setCurrentValue(hp(k.e).max * 0.45); });
}
async function victory(h) {
  const b = B; for (const x of b.team) { x.interrupt(60); x.leave(50, true); } for (const p of audience()) { p.onScreenDisplay.setTitle(" ", { subtitle: "§6The Watch stands down", fadeInDuration: 6, stayDuration: 40, fadeOutDuration: 14 }); }
  line("bellwether", LINES.bellwether.lose); void h; await system.waitTicks(70); const first = get("watch").won === 0; patch("watch", { won: get("watch").won + 1 }); sound(b.dim, "ajar.fx.bell", b.at, 2, 1);
  for (const p of fighters()) { heal(p, 20); p.addLevels(8); const c = p.getComponent("minecraft:inventory").container, over = c.addItem(new ItemStack("minecraft:gold_ingot", 12)) ?? undefined; if (over) b.dim.spawnItem(over, p.location); p.sendMessage(first ? "§6You keep the gate now.§r §7A third guest may answer when you knock." : "§6The Watch stands down.§r §7They will be a little stronger next time."); }
  end();
}
export function cancel() { if (!B) return "No one is here."; for (const h of [...B.team]) h.leave(6); B.over = true; end(); return undefined; }
function defeat() { const b = B; b.over = true; line("bellwether", LINES.bellwether.win); title("§7§lTHE DOORS ARE SHUT", "§8Try again when you are ready"); for (const h of [...b.team]) h.leave(30); patch("watch", { lost: get("watch").lost + 1 }); end(); }
function end() { if (B) for (const h of B.team) if (h.e.isValid && !h.falling) h.leave(20); B = undefined; world.setDynamicProperty("ajar:fighting", undefined); }

export function startWatch() {
  watchBattle(battle); world.setDynamicProperty("ajar:fighting", undefined);
  world.afterEvents.entityDie.subscribe(({ deadEntity: e }) => { if (!B || B.over || e.typeId !== "minecraft:player" || !e.hasTag("ajar_wright") || e.dimension.id !== B.dim.id || V.flat(e.location, B.at) > NEARBY) return; if (--B.lives <= 0) defeat(); else line("bellwether", B.lives === 1 ? "Once more, and then home." : "Get up. I will wait."); });
  system.runInterval(() => {
    const b = B; if (!b || b.over) return; const l = fighters().filter(alive);
    if (l.length) { b.empty = 0; if (!b.staging) b.at = V.lerp(b.at, l[0].location, 0.15); } else if ((b.empty = (b.empty ?? 0) + 1) > 30) { cancel(); return; } // everyone walked away for half a minute
    if (!b.staging && b.act && !b.team.some((h) => h.e.isValid && !h.falling) && now() - b.last > 200) { b.last = now(); if (b.act === 1) { b.act = 2; b.staging = true; bell().catch((e) => { report("bell", e); end(); }); } else end(); }
    if (!b.staging && b.team.length && Math.random() < 0.09) { const h = pick(b.team.filter((x) => x.e.isValid && !x.falling)); if (h) line(h.id, pick(LINES[h.id].go)); }
    for (const h of b.team) if (h.e.isValid && !h.falling && !h.staged && l.length && V.flat(h.e.location, l[0].location) > 44) { const g = ground(b.dim, V.up(V.add(l[0].location, { x: rand(-8, 8), y: 0, z: rand(-8, 8) }), 6), 20, 1); if (g) { h.e.teleport(g); depart(h.id, b.dim, g); face(h.e, l[0].location); } }
  }, 20);
  // Off unless a player asks for it on the Key Ring, so two add-ons never start a battle over each other by themselves.
  system.runInterval(() => { if (B) return; const p = pick(wrights().filter((q) => alive(q) && pref(q, "patrol", false) === true && !filming(q))); if (p && Math.random() < 0.35) start(p); }, 20 * 60 * 12);
}
