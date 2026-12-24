import { EquipmentSlot, ItemLockMode, ItemStack, system, world } from "@minecraft/server";
import { ABILITY, DOOM, HOTBAR, SIDE } from "../config.js";
import { after, alive, every, now, players, report, say } from "../core/util.js";
import { anim, burst, gestures, glow, sound } from "../core/fx.js";
import { form, piece, swapped } from "./forms.js";
import { note, saveDominion, st } from "./state.js";

const ARMOR = { helm: EquipmentSlot.Head, chest: EquipmentSlot.Chest, legs: EquipmentSlot.Legs, boots: EquipmentSlot.Feet };
const WORN = "doom_player";
export const isDoom = (p) => { try { return p.hasTag(WORN); } catch { return false; } };
export const dooms = () => players().filter(isDoom);

function made(id, p) {
  const i = new ItemStack("doom:" + id, 1);
  if (p && id in ABILITY && swapped(p, id) !== id) i.nameTag = "§r§f" + ABILITY[swapped(p, id)].name;
  i.keepOnDeath = true;
  i.lockMode = ItemLockMode.inventory; // a stray tap on a phone must never throw an ability away
  return i;
}
const inv = (p) => p.getComponent("minecraft:inventory").container;
const eq = (p) => p.getComponent("minecraft:equippable");
const ours = (i) => !!i && i.typeId.startsWith("doom:") && !["doom:mantle"].includes(i.typeId);

export function don(p) {
  if (isDoom(p)) return true;
  const c = inv(p), e = eq(p), moving = [];
  for (let i = 0; i < 9; i++) { const it = c.getItem(i); if (it && !ours(it)) moving.push(["bar", i]); }
  for (const s of Object.values(ARMOR)) { const it = e.getEquipment(s); if (it && !ours(it)) moving.push(["worn", s]); }
  const free = [];
  for (let i = 9; i < c.size; i++) if (!c.getItem(i)) free.push(i);
  if (free.length < moving.length) { say(p, `§cThe mantle refuses: clear ${moving.length - free.length} more backpack slot(s) so nothing you carry is lost.`); p.playSound("doom.ui.deny"); return false; }
  for (const [kind, k] of moving) {
    const to = free.shift();
    if (kind === "bar") c.moveItem(k, to, c); else { c.setItem(to, e.getEquipment(k)); e.setEquipment(k, undefined); }
  }
  p.addTag(WORN); p.addTag(SIDE.doom);
  const s = st(p);
  s.safe = now() + 40; s.power = DOOM.power; s.fresh = true;
  anim(p, "player.don");
  sound(p.dimension, "doom.doom.don", p.location);
  let n = 0;
  const order = ["boots", "legs", "chest", "helm"];
  every(6, () => {
    if (!p.isValid || !isDoom(p)) return false;
    const k = order[n++];
    eq(p).setEquipment(ARMOR[k], made(piece(p, k)));
    burst(p.dimension, "rune", { ...p.location, y: p.location.y + n * 0.5 }, { color: { red: 0.21, green: 1, blue: 0.48 }, count: 10, size: 0.7 });
    if (n < 4) return true;
    glow(p.dimension, p.getHeadLocation(), { red: 0.21, green: 1, blue: 0.48 }, 2, 10);
    equip(p); p.selectedSlotIndex = 0;
    p.onScreenDisplay.setTitle(form(p).title, { fadeInDuration: 4, stayDuration: 30, fadeOutDuration: 14, subtitle: "§7" + form(p).name });
    return false;
  });
  return true;
}
export function equip(p) {
  const c = inv(p), have = new Map();
  for (let i = 0; i < c.size; i++) { const it = c.getItem(i); if (ours(it)) { if (have.has(it.typeId)) c.setItem(i, undefined); else have.set(it.typeId, i); } }
  HOTBAR.forEach((id, i) => {
    if (have.has("doom:" + id)) return;
    const slot = c.getItem(i) ? firstFree(c) : i;
    if (slot >= 0) c.setItem(slot, made(id, p));
  });
  const boost = p.getEffect("health_boost");
  if (!boost || boost.duration < 2400) { p.addEffect("health_boost", 1200000, { amplifier: DOOM.healthBoost, showParticles: false }); if (st(p).fresh) after(2, () => { if (alive(p)) { const h = p.getComponent("minecraft:health"); h.setCurrentValue(h.effectiveMax); } }); st(p).fresh = false; }
}
const firstFree = (c) => { for (let i = 0; i < c.size; i++) if (!c.getItem(i)) return i; return -1; };

/** Swap the armor and the names on the hotbar for those of the form just chosen. */
export function refit(p) {
  const s = st(p), c = inv(p), e = eq(p);
  s.ray?.stop(); s.ward?.end(); s.maskOff = 0;
  for (let i = 0; i < c.size; i++) { const k = c.getItem(i)?.typeId.slice(5); if (k && ours(c.getItem(i)) && k in ABILITY) c.setItem(i, undefined); }
  for (const k of Object.values(ARMOR)) if (ours(e.getEquipment(k))) e.setEquipment(k, undefined);
  anim(p, "player.don"); maintain(p);
}
export function doff(p) {
  const s = st(p);
  s.ray?.stop(); s.ward?.end(); s.flying = false;
  p.removeTag(WORN); p.removeTag(SIDE.doom);
  const c = inv(p), e = eq(p);
  for (let i = 0; i < c.size; i++) if (ours(c.getItem(i)) && c.getItem(i).typeId !== "doom:grimoire") c.setItem(i, undefined);
  for (const k of Object.values(ARMOR)) if (ours(e.getEquipment(k))) e.setEquipment(k, undefined);
  p.removeEffect("health_boost"); p.removeEffect("slow_falling");
  sound(p.dimension, "doom.doom.don", p.location, 0.8, 0.8);
  saveDominion(p);
}
/** Magneto tears the mask away (a moment from the film). Doom's sorcery is jammed until it returns. */
export function unmask(p, ticks) {
  const s = st(p);
  if (!isDoom(p) || s.maskOff > now()) return;
  s.maskOff = now() + ticks; s.jam = now() + Math.min(ticks, 70);
  s.ray?.stop();
  eq(p).setEquipment(EquipmentSlot.Head, undefined);
  sound(p.dimension, "doom.doom.parry", p.location, 1, 0.7);
  burst(p.dimension, "shard", p.getHeadLocation(), { color: { red: 0.7, green: 0.74, blue: 0.76 }, count: 10, critical: true });
  p.onScreenDisplay.setTitle("§r", { fadeInDuration: 0, stayDuration: 30, fadeOutDuration: 10, subtitle: "§dYour mask is torn away" });
}
export const masked = (p) => st(p).maskOff <= now();

export function maintain(p) {
  if (!isDoom(p)) return;
  const e = eq(p), s = st(p);
  for (const [k, slot] of Object.entries(ARMOR)) {
    if (k === "helm" && s.maskOff > now()) continue;
    const it = e.getEquipment(slot);
    if (it?.typeId === "doom:" + piece(p, k)) continue;
    if (it && !ours(it)) { const f = firstFree(inv(p)); if (f < 0) { note(p, "§cMake room in your pack to restore the armor"); continue; } inv(p).setItem(f, it); }
    e.setEquipment(slot, made(piece(p, k)));
    if (k === "helm" && s.maskOff) { s.maskOff = 0; anim(p, "player.don"); sound(p.dimension, "doom.doom.don", p.location, 0.7, 1.3); note(p, "§aThe mask returns."); }
  }
  equip(p);
}
export function startSuit() {
  world.afterEvents.playerSpawn.subscribe(({ player: p, initialSpawn }) => {
    if (isDoom(p)) { p.addTag(SIDE.doom); st(p).maskOff = 0; st(p).fresh = true; after(5, () => { if (p.isValid) maintain(p); }); return; }
    p.removeTag(SIDE.doom);
    if (initialSpawn && !p.getDynamicProperty("doom:welcomed")) {
      p.setDynamicProperty("doom:welcomed", true);
      after(60, () => { if (!p.isValid) return; const f = firstFree(inv(p)); if (f >= 0) inv(p).setItem(f, new ItemStack("doom:mantle", 1)); say(p, "§a§lDoomsday§r§7 — use the §fMantle of Doom§7 to put on the armor. Everything else is in the Grimoire."); });
    }
  });
  system.runInterval(() => { for (const p of dooms()) if (alive(p)) try { maintain(p); } catch (x) { report("maintain", x); } }, 40);
  // At rest Doom stands like Doom: cloak set, hands ready. Any gesture or step replaces it.
  system.runInterval(() => {
    for (const p of dooms()) {
      const s = st(p), v = p.getVelocity(), g = gestures.get(p.id) ?? 0;
      if (g > (s.still ?? 0)) { s.still = g + 26; s.posed = false; } // let the gesture finish first
      if (s.flying || s.ray || p.isSneaking || p.isSwimming || !p.isOnGround || Math.hypot(v.x, v.z) > 0.03) { s.still = now(); s.posed = false; continue; }
      if (!s.posed && now() - (s.still ?? 0) > 34) { s.posed = true; p.playAnimation("animation.doom.player.stance", { controller: "doom_act", blendOutTime: 0.25, stopExpression: "query.modified_move_speed > 0.05 || !query.is_on_ground || query.is_sneaking" }); }
    }
  }, 6);
  // Metal boots: footfalls only while grounded and moving, spaced by real distance so sprinting speeds them up.
  const last = new Map();
  system.runInterval(() => {
    for (const p of dooms()) {
      const v = p.getVelocity(), sp = Math.hypot(v.x, v.z);
      if (!p.isOnGround || sp < 0.05) continue;
      const d = (last.get(p.id) ?? 0) + sp * 2;
      if (d > 1.9) { sound(p.dimension, "doom.doom.step", p.location, p.isSneaking ? 0.12 : 0.32, 0.95 + Math.random() * 0.1); last.set(p.id, 0); } else last.set(p.id, d);
    }
  }, 2);
}
