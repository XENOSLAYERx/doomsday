import { GameMode, ItemStack, system, world } from "@minecraft/server";
import { spawnSimulatedPlayer } from "@minecraft/server-gametest";
export const log = (...a) => console.warn("[T] " + a.join(" "));
let pass = 0, fail = 0;
export function check(name, ok, detail = "") { ok ? pass++ : fail++; log(ok ? "PASS" : "FAIL", name, detail === "" ? "" : "| " + (typeof detail === "string" ? detail : JSON.stringify(detail))); return ok; }
export const done = () => log("DONE", `${pass} passed ${fail} failed`);
export const wait = (t) => system.waitTicks(Math.max(1, Math.round(t)));
export const dim = () => world.getDimension("overworld");
export async function until(fn, max = 200, step = 2) { for (let t = 0; t <= max; t += step) { let v; try { v = await fn(); } catch { v = undefined; } if (v) return v; await wait(step); } return undefined; }
const boxes = {};
system.afterEvents.scriptEventReceive.subscribe((ev) => {
  if (!ev.id.startsWith("doomtest:")) return;
  const m = /^(\d+)\/(\d+)\|([\s\S]*)$/.exec(ev.message), k = ev.id.slice(9);
  if (!m) return;
  const b = +m[1] === 0 ? (boxes[k] = { p: [], n: +m[2] }) : boxes[k];
  b.p[+m[1]] = m[3];
  if (b.p.filter((x) => x !== undefined).length === b.n) { b.v = JSON.parse(b.p.join("")); }
});
export async function ask(msg) { const topic = msg.split(" ")[0]; delete boxes[topic]; system.sendScriptEvent("doom:debug", msg); await until(() => boxes[topic]?.v !== undefined, 20, 1); return boxes[topic]?.v; }
export const set = (k, v) => system.sendScriptEvent("doom:debug", `set ${k} ${v}`);
export const near = (type, loc, r = 80) => dim().getEntities({ type, location: loc, maxDistance: r });
export const count = (type) => dim().getEntities({ type }).length;
export const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
export const hp = (e) => e.getComponent("minecraft:health").currentValue;
export async function player(name, x, z, mode = GameMode.Survival) {
  dim().runCommand(`tickingarea add circle ${x} 0 ${z} 4 t_${name} true`);
  const top = () => dim().getTopmostBlock({ x, z })?.y;
  await until(() => top() !== undefined, 600, 10);
  const p = spawnSimulatedPlayer({ dimension: dim(), x: x + 0.5, y: top() + 1, z: z + 0.5 }, name, mode);
  await wait(10);
  for (let i = 0; i < 20 && !(p.isOnGround && Math.abs(p.location.y - top() - 1) < 1.2); i++) { p.teleport({ x: x + 0.5, y: top() + 1.05, z: z + 0.5 }); await wait(10); }
  log("player", name, JSON.stringify(p.location), "top", top());
  return p;
}
export async function become(p) { p.giveItem(new ItemStack("doom:mantle", 1), true); await wait(2); p.useItemInSlot(p.selectedSlotIndex); await wait(50); }
export const HOT = ["emerald_ray", "repulse", "missiles", "halt", "ward", "unmake", "rune_step", "raise", "grimoire"];
export async function use(p, id) { const c = p.getComponent("minecraft:inventory").container; for (let i = 0; i < c.size; i++) if (c.getItem(i)?.typeId === "doom:" + id) { p.selectedSlotIndex = i < 9 ? i : 0; await wait(1); return p.useItemInSlot(i); } return false; }
export const cmd = (p, c) => { try { return p.runCommand(c).successCount; } catch (e) { log("cmd error", c, e.message); return 0; } };
export const dummy = (x, y, z, type = "minecraft:ravager") => { const e = dim().spawnEntity(type, { x, y, z }); e.addEffect("slowness", 99999, { amplifier: 10, showParticles: false }); e.addEffect("weakness", 99999, { amplifier: 10, showParticles: false }); return e; };
export const tough = (p) => { p.addEffect("regeneration", 99999, { amplifier: 6, showParticles: false }); };
export const clearMobs = () => { for (const e of dim().getEntities({ excludeFamilies: ["doomsday"] })) if (e.typeId !== "minecraft:player") try { e.remove(); } catch { /* */ } };
export async function report() { const e = await ask("errors"); check("no script errors in shipped pack", e && e.length === 0, e ?? "no answer"); const s = await ask("state"); log("STATE", JSON.stringify(s)); log("MOVES", JSON.stringify(await ask("moves"))); return s; }
