// Every tunable number lives here. Ticks unless a name says otherwise (20 ticks = 1 s).
export const SIDE = { doom: "doom_side", hero: "hero_side", rogue: "rogue_side" };
export const GOAL_TAG = "hero_goal";

export const HUE = { doom: 0, amethyst: 1, heliodor: 2, danger: 3, force: 4, incursion: 5 };
export const KIND = { telegraph: 0, portal: 1, dome: 2, incursion: 3, sigil: 4, beam: 5 };
export const PROJ = { missile: 0, mjolnir: 1, shield: 2, card: 3, fireball: 4, debris: 5, plasma: 6, ring: 7 };
const c = (r, g, b) => ({ red: r, green: g, blue: b });
export const COL = {
  doom: c(0.21, 1, 0.48), white: c(1, 1, 1), amethyst: c(0.7, 0.36, 1), heliodor: c(1, 0.66, 0.23), danger: c(1, 0.23, 0.16),
  force: c(0.44, 0.78, 1), incursion: c(1, 0.16, 0.29), tech: c(0.5, 0.91, 1), gold: c(1, 0.88, 0.54), ember: c(1, 0.6, 0.2),
  storm: c(0.62, 0.8, 1), optic: c(1, 0.12, 0.1), magnet: c(0.72, 0.35, 0.85), card: c(1, 0.31, 0.63), panther: c(0.6, 0.4, 1), steel: c(0.62, 0.66, 0.68),
  glass: c(0.66, 0.92, 0.86), coral: c(1, 0.36, 0.3), lamp: c(1, 0.92, 0.6), saffron: c(0.95, 0.66, 0.2), tide: c(0.35, 0.85, 0.88), ash: c(1, 0.44, 0.18), loom: c(0.93, 0.78, 0.4),
};

export const DOOM = {
  power: 100, regenPerSec: 14, regenDelay: 16, damageTaken: 0.6, unmaskedTaken: 1, healthBoost: 4, // armor items add 40% on top; health boost amplifier 4 = +20 HP
  dominionPerDamage: 0.07, dominionParry: 8, flightDrain: 2, flightSpeed: 0.68, punch: 12, finisher: 14,
};

// id, power cost, cooldown, evidence label. `hint` is shown in the Grimoire. `sneak` names the version used while sneaking.
export const ABILITY = {
  emerald_ray: { cost: 6, cooldown: 24, sneak: "storm", name: "Emerald Ray", label: "Movie-confirmed", hint: "Tap to channel, tap again to stop. Pierces a whole line, arcs to anyone beside it, and a full channel ends in an explosion." },
  repulse: { cost: 14, cooldown: 50, sneak: "crush", name: "Gauntlet Repulse", label: "Comic reference", hint: "Two shockwaves in a wide cone. Turns projectiles back. In flight, look down and use it to dive like a meteor." },
  missiles: { cost: 24, cooldown: 140, name: "Gauntlet Missiles", label: "Comic reference", hint: "Twelve homing micro-missiles in three salvos, shared between everyone in front of you." },
  halt: { cost: 10, cooldown: 80, sneak: "grip", name: "Sovereign Halt", label: "Movie-confirmed", hint: "Raise your hand just before a blow lands: it stops dead and the attacker is hurled back. With nothing to stop, the hand closes on whoever you are facing." },
  ward: { cost: 24, cooldown: 260, name: "Arcane Ward", label: "Movie-confirmed", hint: "A barrier that soaks damage, stops projectiles for everyone inside, strikes back at attackers and bursts with all it has stored." },
  unmake: { cost: 34, cooldown: 400, name: "Unmaking", label: "Movie-confirmed", hint: "Strips powers from every hero around you: flight, storms and armour of light all fail for several seconds." },
  rune_step: { cost: 12, cooldown: 44, name: "Rune Step", label: "Gameplay adaptation", hint: "Blink where you are looking, cutting through anyone in the way. The portal behind you detonates and you arrive with a shockwave." },
  raise: { cost: 30, cooldown: 800, name: "Raise the Sentinels", label: "Movie-confirmed", hint: "Hand to the earth: a battle-damaged Sentinel rises at your command." },
  storm: { cost: 46, cooldown: 300, alt: true, name: "Emerald Storm", label: "Gameplay adaptation", hint: "Sneak + Emerald Ray. Green lightning hunts every enemy around you for three seconds." },
  crush: { cost: 32, cooldown: 200, alt: true, name: "Tyrant's Crush", label: "Gameplay adaptation", hint: "Sneak + Gauntlet Repulse. Drags everyone near the point you are aiming at together, then brings your fist down on them." },
  grip: { cost: 20, cooldown: 160, alt: true, name: "Iron Grip", label: "Gameplay adaptation", hint: "Sneak + Sovereign Halt. Lift one enemy off the ground and slam them into it." },
  incursion: { cost: 0, cooldown: 1200, name: "Incursion", label: "Gameplay adaptation", hint: "Sneak and open the Grimoire at full Dominion. Tears the sky open over your enemies and drops it on them." },
};
/** Powers that belong to one ruler. They take the place of an ability in the hotbar, and share its slot and overlay. */
Object.assign(ABILITY, {
  undertow: { cost: 26, cooldown: 170, slot: "missiles", form: "tide", name: "Undertow", label: "Original", hint: "A whirlpool where you aim. It drags enemies round and in, then throws them into the air." },
  flood_tide: { cost: 26, cooldown: 140, alt: true, form: "tide", name: "Flood Tide", label: "Original", hint: "Sneak + Emerald Ray. A wall of water that carries everyone in front of it away." },
  eruption: { cost: 22, cooldown: 120, slot: "missiles", form: "ash", name: "Eruption", label: "Original", hint: "Fire breaks out of the ground in a long line ahead of you. Burns; harms no blocks." },
  cinderfall: { cost: 40, cooldown: 260, alt: true, form: "ash", name: "Cinderfall", label: "Original", hint: "Sneak + Emerald Ray. Sixteen burning stones fall on the enemies around you." },
  bind: { cost: 24, cooldown: 200, slot: "missiles", form: "loom", name: "Bind", label: "Original", hint: "Ties up to six enemies to one thread. Half of what one suffers, the others suffer too." },
  restitch: { cost: 18, cooldown: 280, alt: true, form: "loom", name: "Restitch", label: "Original", hint: "Sneak + Emerald Ray. Undo your last four seconds: back where you were, with the health you had." },
});
/** Armor of other worlds' rulers. All three are original characters made for this add-on. */
export const FORM = {
  sovereign: { name: "Sovereign of Latveria", title: "§a§lDOOM", hue: HUE.doom, col: COL.doom, swap: {}, gift: "The first armor. No gifts but your own.", blurb: "Your own armor." },
  tide: { name: "the Tide Regent", title: "§b§lTHE TIDE REGENT", hue: HUE.force, col: COL.tide, swap: { missiles: "undertow", storm: "flood_tide" }, gift: "You breathe water and heal in it.", blurb: "She ruled a world with one coast and no far shore. When it went under, she stayed on the throne." },
  ash: { name: "the Ash Warden", title: "§6§lTHE ASH WARDEN", hue: HUE.danger, col: COL.ash, swap: { missiles: "eruption", storm: "cinderfall" }, gift: "Fire and lava cannot hurt you, and whoever strikes you burns.", blurb: "He was set to guard a mountain that was meant to end his world. He is still guarding it. The world is not there." },
  loom: { name: "the Loom Keeper", title: "§e§lTHE LOOM KEEPER", hue: HUE.heliodor, col: COL.loom, swap: { missiles: "bind", storm: "restitch" }, gift: "Your threads remember the last four seconds.", blurb: "It kept every life in its world on one frame, and cut only the ones that tangled." },
};
export const HOTBAR = ["emerald_ray", "repulse", "missiles", "halt", "ward", "unmake", "rune_step", "raise", "grimoire"];

export const TRIO = {
  emerald: { type: "doom:haazareth_emerald", hue: HUE.doom, col: COL.doom, name: "Emerald", sound: "doom.haaz.emerald" },
  amethyst: { type: "doom:haazareth_amethyst", hue: HUE.amethyst, col: COL.amethyst, name: "Amethyst", sound: "doom.haaz.amethyst" },
  heliodor: { type: "doom:haazareth_heliodor", hue: HUE.heliodor, col: COL.heliodor, name: "Heliodor", sound: "doom.haaz.heliodor" },
};
export const WITCH = { damageTaken: 0.6, restoreTicks: 900, riteCooldown: 420, rescueCooldown: 1500, speed: 0.52 };

export const SENTINEL = {
  max: 3, maxHostile: 2,
  variant: ["standard", "damaged", "heavy"],
  power: [1, 0.75, 1.35], speed: [0.2, 0.17, 0.16],
  damageTaken: 0.75,
  attack: {
    blast: { min: 9, max: 40, cooldown: 90, windup: 21, damage: 15, radius: 3.2 },
    eyebeam: { min: 6, max: 30, cooldown: 170, windup: 20, damage: 6, width: 1.2 },
    stomp: { min: 0, max: 7, cooldown: 110, windup: 22, damage: 17, radius: 7 },
    smash: { min: 0, max: 8.5, cooldown: 60, windup: 22, damage: 21, radius: 4 },
    sweep: { min: 0, max: 9, cooldown: 100, windup: 23, damage: 17, radius: 8.5 },
    roar: { min: 0, max: 34, cooldown: 700, windup: 18, damage: 4, radius: 13 },
  },
};

export const CONVERGE = { ticks: 3600, anchors: 3, channel: 360, ring: 17, brood: 7, broodGap: 150, far: 60, close: 40, small: 5, big: 15 };
/** Escorts hold the line against heroes; Doom's own blows decide the battle. */
export const ALLY_VS_HERO = 0.5;
export const LIMIT = { heroes: 4, projectiles: 40, fx: 30, heavyTokens: 1, attackTokens: 2, guards: 12 };

// §9: only cosmetics scale. `minTelegraph`-style values deliberately do not exist here.
export const QUALITY = {
  cinematic: { particles: 1.5, range: 72, shake: 1, ambient: 1, camera: true, perTick: 42 },
  high: { particles: 1, range: 56, shake: 1, ambient: 0.8, camera: true, perTick: 28 },
  balanced: { particles: 0.6, range: 40, shake: 0.7, ambient: 0.4, camera: true, perTick: 16 },
  performance: { particles: 0.3, range: 26, shake: 0.35, ambient: 0, camera: false, perTick: 8 },
};
export const QUALITY_ORDER = ["performance", "balanced", "high", "cinematic"];
