// Every tunable number lives here. Ticks unless a name says otherwise (20 ticks = 1 s).
export const SIDE = { wright: "ajar_wright_side", hero: "ajar_watch_side", rogue: "ajar_rogue_side" };
export const ROLE = "ajar_wright";
export const HUE = { green: 0, violet: 1, lamp: 2, danger: 3, sky: 4, red: 5 };
export const KIND = { telegraph: 0, portal: 1, dome: 2, rift: 3, sigil: 4, beam: 5 };
export const PROJ = { masonry: 0, bee: 1, burr: 2, cog: 3, wool: 4 };
export const DOOR = { oak: 0, frost: 1, black: 2, thorn: 3, stone: 4, brass: 5 };
const c = (r, g, b) => ({ red: r, green: g, blue: b });
export const COL = { white: c(1, 1, 1), lamp: c(1, 0.85, 0.54), wool: c(0.95, 0.92, 0.84), frost: c(0.56, 0.9, 1), black: c(1, 0.42, 0.33), thorn: c(0.7, 0.85, 0.45), stone: c(0.68, 0.7, 0.62), brass: c(0.5, 1, 0.93), honey: c(1, 0.76, 0.3), steel: c(0.62, 0.66, 0.68), dust: c(0.85, 0.8, 0.7) };
/** The five keys. `sneak` is what the same key does while sneaking. */
export const POWER = {
  doorstep: { cooldown: 60, name: "Doorstep", hint: "Two doors open: one here, one where you look, up to 28 blocks away. Both stay ajar for eight seconds and anyone can walk through." },
  exile: { cooldown: 150, name: "Trapdoor", hint: "The floor opens under whoever you aim at, and under anyone beside them. The other side is a long way up." },
  answer: { cooldown: 110, name: "Answering Door", hint: "For a second and a half, blows and shots that would reach you go through a door instead, and come out behind whoever sent them." },
  slam: { cooldown: 90, name: "Slam", sneak: "hall", hint: "A great door opens where you aim and slams on everything in its frame. Sneak for The Long Hall: ten doors, one after another, all around you." },
  knock: { cooldown: 500, name: "Knock", hint: "One of Bellwether's other selves answers and fights beside you for a minute. Choose who on the Key Ring." },
};
export const HALL = 900;
export const KNOCK = { max: 2, stay: 1200 };
export const VARIANT = ["winterfold", "blackfleece", "thistledown", "old_ram", "clockfold"];
export const LIMIT = { projectiles: 36, fx: 26, heavyTokens: 1, attackTokens: 2 };
export const QUALITY = {
  cinematic: { particles: 1.5, range: 72, shake: 1, ambient: 1, camera: true, perTick: 42 },
  high: { particles: 1, range: 56, shake: 1, ambient: 0.8, camera: true, perTick: 28 },
  balanced: { particles: 0.6, range: 40, shake: 0.7, ambient: 0.4, camera: true, perTick: 16 },
  performance: { particles: 0.3, range: 26, shake: 0.35, ambient: 0, camera: false, perTick: 8 },
};
export const QUALITY_ORDER = ["performance", "balanced", "high", "cinematic"];
