# Doomsday: Sovereign of Latveria

A Minecraft Bedrock add-on, built for phones first, in which you play Doctor Doom as he appears in *Avengers: Doomsday*. You wear the armor, command the Haazareth trio and giant Sentinels, found Doomstadt, and hold it against the film's heroes.

**Download:** [`dist/Doomsday-1.1.0.mcaddon`](dist/Doomsday-1.1.0.mcaddon) (Minecraft Bedrock 1.26.10 or newer). No experiments and no cheats are needed. See [docs/INSTALL.md](docs/INSTALL.md).

> The game logic was tested on a real Bedrock server with simulated players. Version 1.0.0 was seen on one phone and its problems were fixed from those screenshots. Version 1.1.0 has **not** been seen on a phone yet. Read [docs/TEST_REPORT.md](docs/TEST_REPORT.md) and [docs/KNOWN_LIMITATIONS.md](docs/KNOWN_LIMITATIONS.md) before you rely on it.

![Offline renders of the models: Doom, the Haazareth, Sentinels, Doomstadt and the heroes](docs/preview.jpg)

*Offline renders of the add-on's model files, not game screenshots.*

## New in 1.1.0

- **Every model is new**, drawn as Minecraft pixel skins. Doom's full armor now shows in third person; before, only the arms did.
- **New animations.** Every attack, spell, arrival and defeat has its own, and each hero has a fighting stance and a signature pose.
- **The coven has work to do.** The witches circle, hold rituals that restore your power, scout and cast 16 spells between them, and they answer your own attacks.
- **Doom fights like a boss.** Every power is stronger, three have a second version while sneaking, and Repulse in flight becomes a dive.
- **Teams arrive.** A Quinjet lands, the X-Jet lowers its ramp, the Fantastic Four's car flies in, Magneto comes out of the sky, Thor by a bridge of light. Short cutscenes with subtitles; Sneak or Jump skips them.
- **Team attacks.** Seven combinations between named heroes, melee strings, and heroes who talk during the fight.

## First five minutes

1. Join a world. A **Mantle of Doom** appears in your inventory. Use it to put on the armor. Your own items move into the backpack.
2. Your hotbar now holds nine powers. Tap one to select it, then use it with the on-screen button.
3. Open the **Grimoire** (slot 9) for the coven, Sentinels, battles, Latveria and settings.
4. Stand just south of a large open area and choose **Latveria > Found Doomstadt**. It replaces everything in a 96 x 96 area to the north, so pick empty land.
5. Choose **War Council** to call a battle. Start with *Shadows at the Wall*, finish with *DOOMSDAY*.

## Powers

| Slot | Power | What it does | Basis |
|---|---|---|---|
| 1 | Emerald Ray | Tap to channel, tap again to stop. Pierces, arcs to nearby foes and ends in a blast. | Movie-confirmed |
| 2 | Gauntlet Repulse | Two shockwaves in a wide cone. Turns projectiles back. In flight, look down and use it to dive. | Comic reference |
| 3 | Gauntlet Missiles | Twelve homing missiles in three salvos, split across targets. | Comic reference |
| 4 | Sovereign Halt | Use it just before a blow lands to stop it and hurl the attacker back. With nothing to stop, it seizes whoever you face. | Movie-confirmed |
| 5 | Arcane Ward | A barrier that soaks damage, stops projectiles, strikes back and bursts with what it stored. | Movie-confirmed |
| 6 | Unmaking | Strips nearby heroes of their powers for a few seconds. | Movie-confirmed |
| 7 | Rune Step | Blink forward, cutting through anyone in the way. The rune you leave behind explodes. | Gameplay adaptation |
| 8 | Raise the Sentinels | Lower your hand and a battle-scarred Sentinel climbs out of the ground. | Movie-confirmed |
| 9 | Grimoire | Command menu. **Sneak and use it** at full Dominion for *Incursion*. | Gameplay adaptation |

**While sneaking** (gameplay adaptations):

| Hold Sneak and use | Power | What it does |
|---|---|---|
| Emerald Ray | Emerald Storm | Lightning hunts every enemy around you for three seconds. |
| Gauntlet Repulse | Tyrant's Crush | Drags a crowd together, then strikes them all at once. |
| Sovereign Halt | Iron Grip | Lifts one enemy and slams them into the ground. |

**Bare gauntlets:** every third punch in a row breaks the ground.
**Flight:** double-tap Jump, or Grimoire > Take flight. Look where you want to go; sneak to descend.
**Dominion**, the red bar, fills as you fight and pays for Incursion.

## Forces

- **The Haazareth.** Emerald, Amethyst and Heliodor follow, guard, attack or hold. At peace they circle you, scout and hold rituals. They break Sue's suffocation bubble and stand on the throne stair when you sit. A fallen witch returns after a minute.
- **Sentinels.** Nine blocks tall, at most three awake. They serve you by default and can be set hostile or neutral. Touch a sleeping one to activate it.
- **Heroes.** Steve Rogers, Thor, Cyclops, Magneto, Reed Richards, Sue Storm, Johnny Storm, Ben Grimm, Gambit and Shuri. Never more than four fighting at once. They arrive by jet, car, sky, bridge or portal, and talk while they fight.

## What is from the film

Every asset and power is labeled as Movie-confirmed, Reported movie detail, Comic reference or Gameplay adaptation, with sources, in [docs/REFERENCE_LOG.md](docs/REFERENCE_LOG.md) and in the in-game Codex. The research used published text about the film, not the film itself.

## More

[Technical notes](docs/TECHNICAL.md) | [Test report](docs/TEST_REPORT.md) | [Known limitations](docs/KNOWN_LIMITATIONS.md)

This is an unofficial, non-commercial fan project. It is not affiliated with or endorsed by Marvel, Disney, Mojang or Microsoft. All models, textures, sounds, music and code were made for it.
