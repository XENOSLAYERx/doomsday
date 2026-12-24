import { WeatherType, world } from "@minecraft/server";
import { COL, HUE, LIMIT } from "../config.js";
import { get, patch, save } from "../core/store.js";
import { V, after, alive, every, foes, free, ground, heal, hp, hurt, nearest, now, pick, players, rand, reach, report, say } from "../core/util.js";
import { anim, burst, impact, model, prop, shake, sound, telegraph } from "../core/fx.js";
import { addDominion, note, st } from "../doom/state.js";
import { dooms, isDoom } from "../doom/suit.js";
import { denied, sovereign } from "../units/command.js";
import { play, reveal } from "../ui/cinema.js";
import { caption } from "../ui/hud.js";
import { setVoice } from "../doom/abilities.js";
import { keep } from "../world/latveria.js";
import { bark, bringOn, landing, speak, stepThrough } from "./arrival.js";
import { heroes, spawnHero } from "./hero.js";
import { TALK } from "./lines.js";
import { goal, sky } from "./moves.js";

/** Never more than four heroes on the field at once, and one boss bar. */
export const ENCOUNTERS = {
  scouts: { name: "Shadows at the Wall", tier: 1, blurb: "Gambit and Shuri drop from a passing jet to sabotage your works. Hunt them before they finish.", waves: [{ team: ["gambit", "shuri"], role: "infiltrate", by: "drop", talk: "scouts", title: "§6§lSHADOWS AT THE WALL" }], music: "invasion" },
  x_men: { name: "The Dream Marches", tier: 2, blurb: "Cyclops and Gambit land to break the outposts while Magneto comes for your Sentinels.", waves: [{ team: ["cyclops", "gambit"], role: "outpost", by: "xjet", talk: "x_men", title: "§6§lTHE DREAM MARCHES" }, { team: ["magneto"], boss: "magneto", role: "assault", by: "sky", talk: "magneto", title: "§5§lMAGNETO" }], music: "invasion" },
  first_family: { name: "First Family", tier: 2, blurb: "Reed, Sue, Johnny and Ben arrive as one team. Break their rhythm or be broken.", waves: [{ team: ["reed_richards", "johnny_storm"], role: "outpost", by: "car", talk: "first_family", title: "§3§lFIRST FAMILY" }, { team: ["ben_grimm", "sue_storm"], boss: "ben_grimm", role: "assault", by: "car", talk: "ben_grimm", title: "§6§lTHE THING" }], music: "boss" },
  keepers: { name: "The Quiet Hour", tier: 3, blurb: "A lighthouse keeper and a kite courier arrive first. Behind them comes Quellan, who grows stronger with every piece you break off.", waves: [{ team: ["brasswick", "saffra_wren"], role: "assault", by: "portal", talk: "keepers", title: "§6§lTHE QUIET HOUR" }, { team: ["quellan"], boss: "quellan", role: "assault", by: "sky", talk: "quellan", title: "§b§lQUELLAN", sub: "§7Do not let him break" }], music: "boss" },
  doomsday: { name: "DOOMSDAY", tier: 3, blurb: "Three acts. Steve's vanguard, Magneto at your mask, and Thor with nothing left to lose.", acts: true, music: "boss" },
};
const S = { on: undefined };
/** @returns {any} */ export const battle = () => S.on;
const audience = (b, r = 110) => players().filter((p) => p.dimension.id === b.dim.id && V.dist(p.location, b.center) < r);
const music = (b, id) => { b.track = id; for (const p of audience(b)) try { p.playMusic("music.doom." + id, { loop: true, fade: 0.8 }); } catch { /* left */ } };
const line = (key) => pick(TALK[key] ?? [[]]);
const title = (b, t, sub, hold = 50) => { for (const p of audience(b)) p.onScreenDisplay.setTitle(t, { fadeInDuration: 6, stayDuration: hold, fadeOutDuration: 14, subtitle: sub }); };

export function start(id, p, auto = false) {
  const def = ENCOUNTERS[id];
  if (!def) return "Unknown invasion";
  if (S.on) return "The heroes are already here";
  if (!auto) { const no = denied(p); if (no) return no; }
  if (world.getDifficulty() === "Peaceful") return "Peaceful difficulty: the heroes stay home";
  const k = keep(), dim = p.dimension, home = k && k.dim === dim.id && V.dist(k.center, p.location) < 120;
  const b = { id, def, dim, home, center: home ? { ...k.gate } : { ...p.location }, team: [], squad: undefined, act: 0, began: now(), lives: 2 + dooms().length, over: false, hazards: 0, timers: 0, track: "" };
  b.audience = (r) => audience(b, r); b.staging = false;
  b.squad = { focus: undefined, focusUntil: 0, onCombo: (n) => { for (const q of audience(b)) caption(q, `§c§l${n}`, "", 40); }, bark: (key, h, chance) => bark(b, h.id, key, h.e, chance) };
  S.on = b;
  sound(dim, "doom.ui.bell", p.location, 2);
  for (const q of audience(b)) say(q, `§6§l${def.name}§r§7 — ${def.blurb}`);
  music(b, "invasion");
  after(40, () => (def.acts ? act(b, 1) : wave(b, 0)));
  return undefined;
}
function entry(b, i, n) {
  const k = keep();
  if (b.home && k.routes.length) { // Heroes come in where Doom is not: routes beside a Doom are skipped unless there is no other.
    const gap = (r) => Math.min(...dooms().filter((p) => p.dimension.id === b.dim.id).map((p) => V.flat(p.location, r)), 999), open = k.routes.filter((r) => gap(r) > 28), l = open.length ? open : [k.routes.reduce((x, r) => (gap(r) > gap(x) ? r : x))], r = l[(b.act + (b.act > 0 ? 0 : Math.floor(i / 2))) % l.length]; const g = ground(b.dim, V.add(r, { x: rand(-2.5, 2.5), y: 2, z: rand(-2.5, 2.5) }), 24, 4); if (g) return g; }
  const p = sovereign() ?? dooms()[0], c = p?.location ?? b.center, base = p ? p.getRotation().y : 0;
  for (let t = 0; t < 14; t++) {
    const a = V.fromYaw(base + ((i - (n - 1) / 2) * 34 + (t % 2 ? 1 : -1) * t * 11)), g = ground(b.dim, V.mad(c, a, 17 - t * 0.6), 14, 9);
    if (g && free(b.dim, g, 3)) return g;
  }
  return ground(b.dim, V.add(c, { x: 5, y: 0, z: 5 }), 20, 8) ?? { ...c };
}
function might() { const w = get("realm").wins, d = world.getDifficulty(); return (d === "Easy" ? 0.7 : d === "Hard" ? 1.2 : 0.95) * (1 + Math.min(0.3, w * 0.03)); }
/** Extra Dooms make heroes tougher, never faster: patterns must stay learnable. */
const tough = () => 1 + 0.35 * Math.max(0, dooms().length - 1);
/** Wire a fresh hero into the battle. */
function recruit(b, id, at, o = {}) {
  const h = spawnHero(id, b.dim, at, { squad: b.squad, might: might(), tough: tough(), boss: id === o.boss, staged: o.staged, yaw: 0 });
  if (!h) return undefined;
  b.team.push(h);
  h.onFall = () => fell(b, h);
  h.onLow = (ph) => phase(b, h, ph);
  return h;
}
const lead = (b) => { const l = dooms().filter((p) => p.dimension.id === b.dim.id && alive(p)), s = sovereign(); return l.find((p) => p.id === s?.id) ?? l[0]; };
/** A boss always gets in; companions wait outside while four heroes are already fighting. Someone on the way out does not count. */
function roomFor(b, ids, boss) { let room = LIMIT.heroes - standing(b).filter((h) => !h.goal?.stubborn).length - (boss ? 1 : 0); return ids.filter((id) => id === boss || --room >= 0); }
/** Pick the ground, line the team up on it and play their arrival. `then(team)` runs when the fight may start. */
function bring(b, ids, o, then) {
  const list = roomFor(b, ids, o.boss), doom = lead(b), k = b.home ? keep() : undefined, from = doom?.location ?? b.center, yaw = doom?.getRotation().y ?? 0;
  if (!list.length) { then([]); return; }
  const sky_ = (p) => reach(b.dim, V.up(p, 1.2), { x: 0, y: 1, z: 0 }, 26) > 25;
  let by = o.by, c, marks;
  if (by === "drop") { marks = list.map((_, i) => entry(b, i, list.length)); if (!marks.every(sky_)) by = "portal"; c = marks[0]; }
  else {
    const near_ = by === "sky" || by === "bridge";
    c = landing(b.dim, from, yaw, near_ ? { rings: [13, 16, 11] } : {}) ?? (k ? landing(b.dim, k.gate, V.yaw(V.sub(k.gate, k.center)), { rings: [16, 22, 10] }) : undefined);
    if (!c) { by = "portal"; c = entry(b, 0, 1); }
  }
  const D = V.dirFlat(c, from), R = V.right(D);
  marks ??= list.map((_, i) => { const off = Math.ceil(i / 2) * (i % 2 ? 1 : -1) * 2.3, p = V.mad(V.mad(c, R, off), D, -Math.abs(off) * 0.35), g = ground(b.dim, p, 5, 3); return g && Math.abs(g.y - c.y) < 2 && free(b.dim, g, 2) ? g : V.add(c, { x: rand(-0.6, 0.6), y: 0, z: rand(-0.6, 0.6) }); });
  // Whoever is already on the field holds while the camera is elsewhere.
  every(8, () => { if (!b.staging || b.over) return false; for (const h of standing(b)) if (!h.staged) h.stun = Math.max(h.stun, now() + 10); return true; });
  bringOn(b, list.map((id, i) => ({ id, mark: marks[i], make: (at) => recruit(b, id, at, { boss: o.boss, staged: true }) })), {
    by, center: c, doom, viewers: () => audience(b, 100), talk: (o.talk ? line(o.talk) : []).filter(([who]) => who === "doom" || list.includes(who)), title: o.title, sub: o.sub, banner: (t, sub, hold) => title(b, t, sub, hold),
  }, (team) => { for (const h of team) if (h.boss) h.e.triggerEvent("doom:boss_on"); then(team); });
}
/** Reinforcement in the middle of a fight: a portal, a shout, no cutscene. */
function join(b, ids) {
  for (const [i, id] of roomFor(b, ids).entries()) {
    const at = entry(b, i, ids.length), d = V.dirFlat(at, lead(b)?.location ?? b.center);
    after(1 + i * 10, () => { if (b.over) return; stepThrough(b.dim, at, d, id); after(10, () => { if (b.over) return; const h = recruit(b, id, at); if (h) bark(b, id, "go", h.e, 1, 0); }); });
  }
}
function fell(b, h) {
  const r = get("realm"); r.heroes[h.id] = (r.heroes[h.id] ?? 0) + 1; save("realm");
  if (!b.over) speak(b.dim, audience(b), h.id, h.cfg.exit, h.e.location, 60);
  for (const p of audience(b)) if (isDoom(p)) addDominion(p, h.boss ? 30 : 12);
  after(64, () => { const l = standing(b), p = lead(b); if (b.over) return; if (l.length && Math.random() < 0.6) { const x = pick(l); bark(b, x.id, "ally", x.e, 1, 0); } else if (p) bark(b, "doom", "down", p, 0.8, 0); });
}
const standing = (b) => b.team.filter((h) => h.e.isValid && !h.falling);

// ---- standard invasions
function wave(b, i) {
  if (b.over) return;
  const w = b.def.waves[i], next = b.def.waves[i + 1];
  if (i) for (const x of standing(b)) x.interrupt(1);
  bring(b, w.team, w, (team) => {
    for (const h of team) assign(b, h, w.role);
    let calm = 0; const began = now();
    every(20, () => {
      if (b.over || S.on !== b) return false;
      const left = standing(b);
      if (next && (left.length <= 1 || now() - began > 1500)) { wave(b, i + 1); return false; }
      if (!left.length) { if (++calm > 2) { victory(b); return false; } } else calm = 0;
      if (!next && now() - b.began > 9600) { withdraw(b, "The heroes break off the attack."); return false; }
      return true;
    });
  });
}
/** Infiltrators and raiders work through real objectives; everyone else goes for Doom. */
function assign(b, h, role) {
  if (role === "assault") return;
  const k = b.home ? keep() : undefined, zones = k ? Object.entries(k.zones).filter(([n]) => (role === "outpost" ? n.startsWith("tower") : ["foundry", "lab", "ritual"].includes(n)) && !get("keep").breached[n]) : [];
  if (!zones.length) return;
  const [n, z] = zones[(b.taken = (b.taken ?? -1) + 1) % zones.length], m = goal(b.dim, z.p);
  h.setGoal({ mark: m, at: z.p, r: 3.2, limit: 900, keep: true, stubborn: false,
    arrive: () => sabotage(b, h, n, z),
    broken: () => { for (const p of audience(b)) note(p, `§a${h.cfg.name} is exposed`, 50); } });
  if (role === "infiltrate") h.e.addEffect("speed", 400, { amplifier: 0, showParticles: false });
}
function sabotage(b, h, n, z) {
  h.channel = true; let t = 0;
  for (const p of audience(b)) { note(p, `§c${h.cfg.name} is sabotaging the ${z.name}!`, 90); p.playSound("doom.ui.warn"); }
  every(10, () => {
    if (b.over || !h.e.isValid || h.falling || !h.goal) return false; // hitting them breaks the goal
    t += 10;
    if (t % 50 === 10) anim(h.e, "hero.channel");
    burst(b.dim, "spark", V.up(z.p, 1), { color: COL.danger, count: 8 });
    if (t < 220) return true;
    impact(b.dim, V.up(z.p, 1), COL.danger, 2.2); h.channel = false; h.dropGoal();
    get("keep").breached[n] = true; save("keep");
    for (const p of audience(b)) say(p, `§cThe ${z.name} is crippled.§7 ${z.cost ?? ""} Win the battle to restore it.`);
    retreat(b, h);
    return false;
  });
}
function retreat(b, h) {
  // Run from the nearest Doom, trying wider angles when the way is blocked, and only then extract.
  const from = nearest(dooms().filter((p) => p.dimension.id === b.dim.id), h.e.location)?.location ?? b.center, o = h.e.location, yaw = V.yaw(V.sub(o, from));
  let at;
  for (const [a, d] of [[0, 20], [35, 20], [-35, 20], [70, 18], [-70, 18], [0, 12], [120, 16], [-120, 16]]) { const g = ground(b.dim, V.mad(o, V.fromYaw(yaw + a), d), 14, 9); if (g && free(b.dim, g, 3)) { at = g; break; } }
  at ??= entry(b, 0, 1);
  h.setGoal({ mark: goal(b.dim, at), at, r: 3, limit: 240, stubborn: true, arrive: () => { say_(b, `§7${h.cfg.name} slips away.`); h.leave(1); } });
}
const say_ = (b, t) => { for (const p of audience(b)) say(p, t); };

// ---- DOOMSDAY: three acts. Each act changes team, movement, arena and pattern set.
function act(b, n) {
  if (b.over) return;
  b.act = n;
  if (n === 1) {
    music(b, "boss");
    bring(b, ["steve_rogers", "cyclops", "ben_grimm"], { by: "quinjet", boss: "steve_rogers", talk: "doomsday", title: "§4§lDOOMSDAY", sub: "§7Act I — The Breach" }, (t) => {
      const cap = t.find((h) => h.id === "steve_rogers");
      watch(b, () => !cap || cap.falling || !cap.e.isValid || hp(cap.e).f < 0.3, () => { regroup(b, cap); after(50, () => act(b, 2)); });
    });
  } else if (n === 2) {
    bring(b, standing(b).length > 1 ? ["magneto", "johnny_storm"] : ["magneto", "johnny_storm", "sue_storm"], { by: "sky", boss: "magneto", talk: "act_two", title: "§5§lACT II", sub: "§7The Broken Crown" }, (t) => {
      const m = t.find((h) => h.id === "magneto");
      hazard(b, 2, 90, (c) => ({ r: 2.6, wind: 26, dmg: 9, hue: HUE.amethyst, fx: (g) => { impact(b.dim, V.up(g, 0.3), COL.magnet, 1.3, "doom.sentinel.hurt"); burst(b.dim, "shard", V.up(g, 1), { color: COL.steel, count: 14, size: 2 }); }, at: c }));
      watch(b, () => !m || m.falling || !m.e.isValid, () => after(60, () => act(b, 3)));
    });
  } else {
    b.dim.setWeather(WeatherType.Thunder, 6000); music(b, "final");
    bring(b, (b.regrouped ?? 0) > 0 && standing(b).length < 3 ? ["thor", "steve_rogers"] : ["thor"], { by: "bridge", boss: "thor", talk: "act_three", title: "§e§lACT III", sub: "§7God of Thunder" }, (t) => {
      const th = t.find((h) => h.id === "thor"), cap = t.find((h) => h.id === "steve_rogers");
      if (cap) cap.e.getComponent("minecraft:health").setCurrentValue(hp(cap.e).max * 0.55);
      if (th) th.armor *= 0.8;
      hazard(b, 3, 70, (c) => ({ r: 2.3, wind: 24, dmg: 10, hue: HUE.force, column: true, fx: (g) => sky(b.dim, g), at: c }));
      watch(b, () => !th || th.falling || !th.e.isValid, () => { for (const h of standing(b)) h.leave(20); after(40, () => victory(b)); });
    });
  }
}
/** Boss phases rewrite behaviour: weapon, movement, team, arena. */
function phase(b, h, n) {
  if (b.over) return;
  h.interrupt(46, true); sound(b.dim, "doom.hero.arrive", h.e.location, 1.4, 0.85);
  for (const x of heroes()) if (x !== h) x.breath = now() + 50;
  if (h.id === "thor" && n === 2) {
    h.arm(false); h.lifted = true;
    title(b, "§b§lSTORMBREAKER FALLS", "§7He fights on with bare hands", 40);
    bolt3(b, h); speak(b.dim, audience(b), "thor", "I need no axe for you.", h.e.location, 56); if (standing(b).length < 3) after(70, () => !b.over && join(b, ["shuri"]));
  } else if (h.id === "thor") {
    title(b, "§6§lODIN-FORCE", "§eHe has prayed. Something answered.", 46);
    h.might *= 1.12; h.cd = { odin_nova: now() + 60 }; prop(h.e, "charged", true); shake(b.dim, h.e.location, 1, 60, 1); bolt3(b, h, COL.gold);
    for (const p of audience(b, 60)) reveal(p, h.e.location, p.location, { ticks: 40, dist: 6 });
    speak(b.dim, audience(b), "thor", "Father. Lend me your strength.", h.e.location, 60); anim(h.e, "hero.ascend"); if (standing(b).length < 3) after(80, () => !b.over && join(b, ["reed_richards"]));
  } else if (h.id === "magneto") { title(b, n === 2 ? "§5§lIRON SKY" : "§5§lMASTER OF MAGNETISM", "", 34); h.cfg = { ...h.cfg, orbit: n === 2 ? [9, 7, 0.02] : [15, 8, 0.03] }; h.cd = { iron_grip: now() + 100 }; }
  else if (h.id === "steve_rogers") { title(b, n === 2 ? "§f§lON YOUR LEFT" : "§f§lSTAND TOGETHER", "", 34); h.cd = { worthy_storm: h.cd.worthy_storm ?? 0 }; for (const x of standing(b)) heal(x.e, 14); }
  else if (h.id === "quellan") { title(b, n === 2 ? "§b§lTHE FIRST CRACK" : "§c§lTHE BREAKING", n === 2 ? "§7He is coming apart" : "§7Nothing is holding him together", 40); h.cd = n === 2 ? {} : { the_breaking: now() + 30 }; burst(b.dim, "shard", V.up(h.e.location, 1.4), { color: COL.glass, count: 30, size: 3, critical: true }); shake(b.dim, h.e.location, 0.7, 40, 0.6); speak(b.dim, audience(b), "quellan", n === 2 ? "Run. While I still know you." : "I cannot hold it!", h.e.location, 56); }
  else if (h.id === "ben_grimm") { title(b, "§6§lCLOBBERIN' TIME", "", 34); h.might *= 1.1; h.cd = {}; }
}
function bolt3(b, h, c = COL.storm) { for (let i = 0; i < 5; i++) after(4 + i * 6, () => h.e.isValid && sky(b.dim, V.add(h.e.location, { x: Math.sin(i * 1.26) * 5, y: -h.e.location.y + (ground(b.dim, h.e.location, 20, 1)?.y ?? h.e.location.y), z: Math.cos(i * 1.26) * 5 }), c)); }
function regroup(b, h) {
  if (!h || !h.e.isValid || h.falling) return;
  b.regrouped = 1; h.interrupt(1, true); h.stun = 0; if (h.boss) { h.e.triggerEvent("doom:boss_off"); h.boss = false; }
  speak(b.dim, audience(b), h.id, h.cfg.exit, h.e.location, 60); retreat(b, h);
}
/** Arena hazard: the battlefield itself turns on Doom. Same warning rules as any attack. */
function hazard(b, inAct, gap, make) {
  every(gap, () => {
    if (b.over || S.on !== b || b.act !== inAct) return false;
    const ps = dooms().filter((p) => alive(p) && p.dimension.id === b.dim.id && V.dist(p.location, b.center) < 130);
    for (const p of ps) {
      const c = ground(b.dim, V.add(p.location, { x: rand(-7, 7), y: 0, z: rand(-7, 7) }), 24, 3);
      if (!c) continue;
      const z = make(c); telegraph(b.dim, c, z.r, z.wind + 1, z.hue);
      after(z.wind, () => { if (b.over) return; z.fx(c); for (const f of foes(b.dim, c, z.r + (z.column ? 9 : 1), "hero")) if (V.flat(f.location, c) < z.r + 0.3) hurt(f, z.dmg * might(), undefined, { from: c, push: 0.6, lift: 0.3, heavy: true, kind: "hazard" }); });
    }
    return true;
  });
}
function watch(b, test, then) { every(10, () => { if (b.over || S.on !== b) return false; if (!test()) return true; then(); return false; }); }

// ---- endings
function close(b) { b.over = true; S.on = undefined; if (b.def.acts) try { b.dim.setWeather(WeatherType.Clear); } catch { /* unloaded */ } }
function victory(b) {
  if (b.over) return;
  close(b);
  const r = get("realm"); r.wins++; save("realm"); patch("keep", { breached: {} });
  { const last = standing(b); last.forEach((h, i) => { anim(h.e, "hero.stagger"); h.leave(14 + i * 6); }); }
  for (const p of audience(b)) {
    p.playMusic("music.doom.victory", { fade: 0.4 });
    const f = V.fromYaw(p.getRotation().y), o = p.location;
    if (isDoom(p)) { anim(p, "player.victory"); play(p, [{ at: V.add(V.mad(o, f, 2.4), { x: 0, y: 0.5, z: 0 }), to: V.add(V.mad(o, f, 7.5), { x: 0, y: 4.4, z: 0 }), look: V.up(o, 1.4), ticks: b.def.acts ? 96 : 60 }]); heal(p, 100); st(p).power = 100; addDominion(p, 25); }
    p.addExperience(b.def.tier * 120);
  }
  after(34, () => { const p = lead(b); if (p) speak(b.dim, audience(b), "doom", pick(["Tell the others what you saw here.", "Latveria stands. Doom stands.", "Is that all this world can send?"]), p.location, 70); });
  title(b, b.def.acts ? "§a§lDOOM REIGNS" : "§a§lLATVERIA STANDS", `§7${b.def.name} — victory ${r.wins}`, 80);
  after(320, () => { if (!S.on) for (const p of players()) try { p.stopMusic(); } catch { /* left */ } });
}
function defeat(b) {
  if (b.over) return;
  close(b); patch("realm", { losses: get("realm").losses + 1 });
  for (const p of audience(b, 200)) { p.playMusic("music.doom.defeat", { fade: 0.4 }); p.onScreenDisplay.setTitle("§4§lDOOM FALLS", { fadeInDuration: 10, stayDuration: 90, fadeOutDuration: 20, subtitle: "§7The heroes hold the field" }); }
  b.team.filter((h) => h.e.isValid && !h.falling).forEach((h, i) => { h.interrupt(1, true); h.stun = now() + 200; after(10 + i * 8, () => h.e.isValid && anim(h.e, "hero.sig")); h.leave(110 + i * 10); });
  after(340, () => { if (!S.on) for (const p of players()) try { p.stopMusic(); } catch { /* left */ } });
}
function withdraw(b, why) { if (b.over) return; say_(b, "§7" + why); close(b); for (const h of b.team) if (h.e.isValid && !h.falling) h.leave(rand(4, 30)); for (const p of players()) try { p.stopMusic(); } catch { /* left */ } }
export function cancel(p) { const no = denied(p); if (no) return no; if (!S.on) return "No battle to end"; withdraw(S.on, "You dismiss them. The field empties."); return undefined; }

export function startDirector() {
  setVoice((p, key) => bark(S.on, "doom", key, p, 0.7, 90));
  world.afterEvents.entityHurt.subscribe(({ hurtEntity: p, damage, damageSource }) => {
    const b = S.on, a = damageSource.damagingEntity;
    if (!b || damage < 5 || p.typeId !== "minecraft:player" || !a?.isValid || !a.typeId.startsWith("doom:")) return;
    const h = b.team.find((x) => x.e.id === a.id); if (h && !h.falling) bark(b, h.id, "hit", a, 0.3);
  });
  world.afterEvents.entityDie.subscribe(({ deadEntity: p }) => {
    const b = S.on;
    if (!b || !p?.isValid || p.typeId !== "minecraft:player" || !isDoom(/** @type {any} */ (p))) return;
    b.lives--;
    if (b.lives <= 0) defeat(b); else say_(b, `§cDoom falls — §f${b.lives}§c return${b.lives > 1 ? "s" : ""} left.`);
  });
  world.afterEvents.playerSpawn.subscribe(({ player: p, initialSpawn }) => {
    const b = S.on;
    if (!b || initialSpawn || !isDoom(p)) return;
    after(20, () => {
      if (b.over || !p.isValid) return;
      const c = standing(b)[0]?.e.location ?? b.center;
      let to; for (let i = 0; i < 12 && !to; i++) { const g = ground(b.dim, V.mad(c, V.fromYaw(i * 30), 15), 12, 8); if (g && free(b.dim, g, 2)) to = g; }
      if (!to) return;
      p.teleport(to, { dimension: b.dim, facingLocation: c }); st(p).safe = now() + 60; st(p).power = 100;
      model(b.dim, V.up(to, 1.1), 1, { hue: HUE.doom, radius: 1.2, ticks: 24 }); sound(b.dim, "doom.doom.blink", to, 1); note(p, "§aYou step back through the rune", 50);
      if (b.track) p.playMusic("music.doom." + b.track, { loop: true, fade: 0.5 });
    });
  });
  // Everyone walked away: do not leave a battle running in unloaded chunks.
  every(100, () => { const b = S.on; if (b) { b.timers = audience(b, 180).some(isDoom) ? 0 : b.timers + 1; if (b.timers > 9) withdraw(b, "With no one to fight, the heroes return home."); } return true; });
  let nextAt = 0;
  every(200, () => {
    const mode = get("realm").invasions, p = sovereign(), k = keep();
    if (mode === "off" || S.on || !p || !k || p.dimension.id !== k.dim || V.dist(p.location, k.center) > 90 || world.getDifficulty() === "Peaceful") return true;
    if (!nextAt) { nextAt = now() + rand(...(mode === "frequent" ? [4800, 7200] : [14400, 21600])); return true; }
    if (now() < nextAt) return true;
    nextAt = 0;
    const w = get("realm").wins, id = w < 1 ? "scouts" : pick(["scouts", "x_men", "first_family"]);
    sound(p.dimension, "doom.ui.bell", p.location, 2); note(p, "§6The watchtower bells ring. Heroes in Latveria.", 100);
    after(200, () => { if (p.isValid && !S.on) { const no = start(id, p, true); if (no) report("auto invasion", no); } });
    return true;
  });
}
