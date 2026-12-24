// Every tunable number lives here. Ticks unless a name says otherwise (20 ticks = 1 s).
export const SIDE = { doom: "doom_side", hero: "hero_side", rogue: "rogue_side" };
export const GOAL_TAG = "hero_goal";

export const HUE = { doom: 0, amethyst: 1, heliodor: 2, danger: 3, force: 4, incursion: 5 };
export const KIND = { telegraph: 0, portal: 1, dome: 2, incursion: 3, sigil: 4, beam: 5 };
export const PROJ = { missile: 0, mjolnir: 1, shield: 2, card: 3, fireball: 4, debris: 5, plasma: 6 };
const c = (r, g, b) => ({ red: r, green: g, blue: b });
export const COL = {
  doom: c(0.21, 1, 0.48), white: c(1, 1, 1), amethyst: c(0.7, 0.36, 1), heliodor: c(1, 0.66, 0.23), danger: c(1, 0.23, 0.16),
  force: c(0.44, 0.78, 1), incursion: c(1, 0.16, 0.29), tech: c(0.5, 0.91, 1), gold: c(1, 0.88, 0.54), ember: c(1, 0.6, 0.2),
  storm: c(0.62, 0.8, 1), optic: c(1, 0.12, 0.1), magnet: c(0.72, 0.35, 0.85), card: c(1, 0.31, 0.63), panther: c(0.6, 0.4, 1), steel: c(0.62, 0.66, 0.68),
};

export const DOOM = {
  power: 100, regenPerSec: 9, regenDelay: 20, damageTaken: 0.8, unmaskedTaken: 1.15, healthBoost: 4, // armor items add 40% on top; health boost amplifier 4 = +20 HP
  dominionPerDamage: 0.11, dominionParry: 8, flightDrain: 2.2, flightSpeed: 0.62,
};

// id, power cost, cooldown, evidence label. `hint` is shown in the Grimoire.
export const ABILITY = {
  emerald_ray: { cost: 6, cooldown: 26, name: "Emerald Ray", label: "Movie-confirmed", hint: "Tap to channel a green ray, tap again to stop. The last pulse of a full channel hits hardest." },
  repulse: { cost: 14, cooldown: 60, name: "Gauntlet Repulse", label: "Comic reference", hint: "Short cone. Launches foes and turns projectiles back." },
  missiles: { cost: 22, cooldown: 150, name: "Gauntlet Missiles", label: "Comic reference", hint: "Six homing micro-missiles split across everyone in front of you." },
  halt: { cost: 10, cooldown: 90, name: "Sovereign Halt", label: "Movie-confirmed", hint: "Raise your hand just before a blow lands to stop it dead and stagger the attacker." },
  ward: { cost: 24, cooldown: 280, name: "Arcane Ward", label: "Movie-confirmed", hint: "A magical barrier that soaks damage for you and allies beside you, then bursts." },
  unmake: { cost: 34, cooldown: 420, name: "Unmaking", label: "Movie-confirmed", hint: "Strips powers from nearby heroes: flight, storms and armour of light all fail for a few seconds." },
  rune_step: { cost: 15, cooldown: 70, name: "Rune Step", label: "Gameplay adaptation", hint: "Blink where you are looking. The portal you leave behind detonates." },
  raise: { cost: 30, cooldown: 900, name: "Raise the Sentinels", label: "Movie-confirmed", hint: "Hand to the earth: a battle-damaged Sentinel rises at your command." },
  incursion: { cost: 0, cooldown: 1200, name: "Incursion", label: "Gameplay adaptation", hint: "Sneak and open the Grimoire at full Dominion. Collapses the sky onto your enemies." },
};
export const HOTBAR = ["emerald_ray", "repulse", "missiles", "halt", "ward", "unmake", "rune_step", "raise", "grimoire"];

export const TRIO = {
  emerald: { type: "doom:haazareth_emerald", hue: HUE.doom, col: COL.doom, name: "Emerald", sound: "doom.haaz.emerald" },
  amethyst: { type: "doom:haazareth_amethyst", hue: HUE.amethyst, col: COL.amethyst, name: "Amethyst", sound: "doom.haaz.amethyst" },
  heliodor: { type: "doom:haazareth_heliodor", hue: HUE.heliodor, col: COL.heliodor, name: "Heliodor", sound: "doom.haaz.heliodor" },
};
export const WITCH = { damageTaken: 0.7, restoreTicks: 1200, riteCooldown: 600, rescueCooldown: 1800, speed: 0.42 };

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
  },
};

/** Escorts hold the line against heroes; Doom's own blows decide the battle. */
export const ALLY_VS_HERO = 0.45;
export const LIMIT = { heroes: 5, projectiles: 28, fx: 26, heavyTokens: 1, attackTokens: 2, guards: 12 };

// §9: only cosmetics scale. `minTelegraph`-style values deliberately do not exist here.
export const QUALITY = {
  cinematic: { particles: 1.5, range: 72, shake: 1, ambient: 1, camera: true, perTick: 42 },
  high: { particles: 1, range: 56, shake: 1, ambient: 0.8, camera: true, perTick: 28 },
  balanced: { particles: 0.6, range: 40, shake: 0.7, ambient: 0.4, camera: true, perTick: 16 },
  performance: { particles: 0.3, range: 26, shake: 0.35, ambient: 0, camera: false, perTick: 8 },
};
export const QUALITY_ORDER = ["performance", "balanced", "high", "cinematic"];
