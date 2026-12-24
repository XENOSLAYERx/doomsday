import { EquipmentSlot, ItemStack, system, world } from "@minecraft/server";
import { POWER, ROLE, SIDE } from "../config.js";
import { alive, players, say } from "../core/util.js";
import { burst, sound } from "../core/fx.js";
import { COL } from "../config.js";

export const isWright = (p) => { try { return p.hasTag(ROLE); } catch { return false; } };
export const wrights = () => players().filter(isWright);
const KEYS = [...Object.keys(POWER), "ring"];
const bag = (p) => p.getComponent("minecraft:inventory").container;
const has = (p) => { const c = bag(p), out = new Set(); for (let i = 0; i < c.size; i++) { const t = c.getItem(i)?.typeId; if (t?.startsWith("ajar:")) out.add(t.slice(5)); } return out; };
/** Put missing keys into empty slots only. Nothing the player carries is ever moved, so other add-ons keep their hotbar. */
export function fetchKeys(p) {
  const c = bag(p), own = has(p); let missing = 0;
  for (const k of KEYS) {
    if (own.has(k)) continue;
    let s = -1; for (let i = 0; i < c.size; i++) if (!c.getItem(i)) { s = i; break; }
    if (s < 0) { missing++; continue; }
    const it = new ItemStack("ajar:" + k, 1); it.keepOnDeath = true; c.setItem(s, it);
  }
  if (missing) say(p, `§eNo room for ${missing} key${missing > 1 ? "s" : ""}. Clear a slot, then Key Ring > Fetch my keys.`);
  return missing;
}
export function take(p) {
  if (isWright(p)) return "You already keep the doors.";
  p.addTag(ROLE); p.addTag(SIDE.wright); fetchKeys(p);
  p.onScreenDisplay.setTitle("§6§lTHE DOORWRIGHT", { fadeInDuration: 4, stayDuration: 36, fadeOutDuration: 14, subtitle: "§7Every wall is a matter of opinion" });
  sound(p.dimension, "ajar.fx.open", p.location, 1.2, 0.8); burst(p.dimension, "ember", { ...p.location, y: p.location.y + 1 }, { color: COL.lamp, count: 24, size: 1.4 });
  return undefined;
}
export function lay(p) {
  p.removeTag(ROLE); p.removeTag(SIDE.wright);
  const c = bag(p); for (let i = 0; i < c.size; i++) { const t = c.getItem(i)?.typeId; if (t?.startsWith("ajar:") && KEYS.includes(t.slice(5))) c.setItem(i, undefined); }
  sound(p.dimension, "ajar.fx.shut", p.location, 1, 1);
}
/** The hat and coat are ordinary clothes and go on only where nothing is worn. */
export function dress(p) {
  const e = p.getComponent("minecraft:equippable"), slots = [["hat", EquipmentSlot.Head], ["coat", EquipmentSlot.Chest]], on = slots.filter(([k, s]) => e.getEquipment(s)?.typeId === "ajar:" + k);
  if (on.length) { for (const [, s] of on) e.setEquipment(s, undefined); return undefined; }
  const free = slots.filter(([, s]) => !e.getEquipment(s)); if (!free.length) return "You are already wearing something there.";
  for (const [k, s] of free) { const it = new ItemStack("ajar:" + k, 1); it.keepOnDeath = true; e.setEquipment(s, it); }
  return undefined;
}
export function startRole() {
  world.afterEvents.playerSpawn.subscribe(({ player: p, initialSpawn }) => {
    if (isWright(p)) { p.addTag(SIDE.wright); system.runTimeout(() => { if (alive(p)) fetchKeys(p); }, 10); } else p.removeTag(SIDE.wright);
    if (initialSpawn && !p.getDynamicProperty("ajar:welcomed")) { p.setDynamicProperty("ajar:welcomed", true); system.runTimeout(() => { if (!p.isValid) return; const c = bag(p); for (let i = 0; i < c.size; i++) if (!c.getItem(i)) { c.setItem(i, new ItemStack("ajar:latchkey", 1)); break; } say(p, "§6§lAjar§r§7: use the §fLatchkey§7 to become the Doorwright."); }, 90); }
  });
}
