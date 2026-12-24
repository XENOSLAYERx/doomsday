import { ABILITY } from "../config.js";
// Written from published coverage; docs/REFERENCE_LOG.md lists the source behind each line.
const M = "§a[Movie-confirmed]§r", R = "§e[Reported movie detail]§r", C = "§b[Comic reference]§r", G = "§d[Gameplay adaptation]§r";
const TAG = { "Movie-confirmed": M, "Reported movie detail": R, "Comic reference": C, "Gameplay adaptation": G };
export const CODEX = [
  { title: "Abilities", text: Object.values(ABILITY).map((/** @type {any} */ a) => `§l${a.name}§r ${TAG[a.label]}\n${a.hint}`).join("\n\n") + `\n\n§lFlight§r ${C}\nDouble-tap Jump. Look where you want to go. Sneak to descend.` },
  { title: "The Haazareth", text: `Three masked witches in green, purple and copper who stand beside Doom. ${M}\n\nEmerald's portals and paralysis, Amethyst's conjured limbs. ${R}\n\nEmerald and Heliodor breaking Sue's hold on Doom by portal. ${R}\n\nHeliodor's halo and falling suns, crystal spikes, the mire, the Binding Rite, their rituals at your side and their recovery timers. ${G}\n\nThey never speak and never unmask.` },
  { title: "Sentinels", text: `Giant purple and silver machines that rise from the ground at Doom's gesture, already scarred. ${M}\n\nPalm blast, eye beam. ${C}\n\nStomp, smash, backhand, roar, boot-thruster leaps, the orders menu, the Heavy model and allegiance settings. ${G}` },
  { title: "Doomstadt", text: `A dark tower split at the crown, a green and gold glass front, and a throne above a wide stair. ${M}\n\nThe curtain wall, foundry, laboratory, ritual chamber, cells and routes. ${G}` },
  { title: "The heroes", text: `All ten heroes here are in the film's cast. ${M}\n\nSteve wielding Mjolnir; Thor losing Stormbreaker, fighting bare-handed, then praying for the Odin-Force; Magneto tearing off the mask; Sue trying to suffocate Doom. ${R}\n\nSteve's shield. ${C}\n\nTheir move lists, team combos, jets, portals, every spoken line and the three-act structure. ${G}` },
  { title: "About", text: "An unofficial, non-commercial fan add-on. Not affiliated with or endorsed by Marvel, Disney, Mojang or Microsoft. All models, textures, sounds, music and code were made for this add-on; no film material is included." },
];
