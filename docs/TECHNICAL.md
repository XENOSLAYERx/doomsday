# Technical notes

## Layout

| Path | Purpose |
|---|---|
| `packs/DoomsdayBP` | Behavior pack: entities, items, recipe, structures, scripts |
| `packs/DoomsdayRP` | Resource pack: models, textures, animations, particles, sounds, text |
| `packs/DoomsdayBP/scripts/config.js` | Every tunable number |
| `scripts/core` | Combat rules, effects, projectiles, quality profiles, saved data |
| `scripts/doom` | Suit, abilities, flight |
| `scripts/units` | Shared unit brain, coven, Sentinels, orders |
| `scripts/heroes` | Roster, move library, battle director, arrivals (`arrival.js`), dialogue (`lines.js`) |
| `scripts/world` | Doomstadt placement, garrison, throne |
| `scripts/ui` | Grimoire, status bar, cinematics, Codex |
| `tools/gen` | Python generators for every model, texture, animation, sound and structure |
| `tests` | Dev-only harness for Bedrock Dedicated Server. Never shipped |

Target: `@minecraft/server` 2.6.0 and `@minecraft/server-ui` 2.0.0, both stable. No experimental features.

## How it works

- **One damage gate.** `core/combat.js` handles the before-hurt event for everything: friendly fire, PvP, parry, ward, armor, and turning a lethal hit into a defeat animation. Units never decide this themselves.
- **One brain per unit.** `units/registry.js` keys brains by entity id. Code that spawns a unit must call `adopt()` in the same tick, because the engine's spawn event arrives at the end of the tick.
- **Fair fights.** Attack tokens limit each target to two attackers, only one of them heavy. Heavy area attacks mark the ground first. Heavy throws have a glowing wind-up and a visible projectile. An interrupted attack cancels its remaining steps.
- **Animation.** Each unit has one synced number, `doom:act`. Scripts set it, the client plays the matching animation, and a second synced value blends in the fighting stance. `core/acts.js` is generated together with the animations, so names and lengths cannot drift apart.
- **Arrivals.** `arrival.js` runs one shared timeline per wave. Heroes on their way in belong to no side and cannot be hurt. Each viewer has their own camera and may skip; once nobody is watching, the rest is cut short. With cutscenes off, the arrival still happens in the world, with one line instead of the full exchange. Without open sky or flat ground, teams use portals.
- **Team attacks** outrank solo attacks: the partner drops what they are doing and everyone else makes room.
- **Movement.** Ground heroes and guards use the engine's melee goal for path-finding only; its built-in hit is cancelled. Flyers, witches and Sentinels are steered by script.
- **Saved data.** World dynamic properties `doom:realm`, `doom:trio`, `doom:sentinels` and `doom:keep`. Player preferences are stored on the player. Recovery timers use real time so they survive a restart.
- **Projectiles** are real entities steered at constant speed, with a proximity fuse. The cap is 40.
- **Fortress.** 18 structure files: nine foundation pieces, skipped where the world floor is too close, and nine main pieces.

## Quality profiles

`Performance`, `Balanced`, `High` and `Cinematic` change particle counts, effect distance, shake and ambient effects. They never change damage, hit detection, warnings, AI, controls or cutscenes, which have their own switch. Auto picks from memory tier, platform and graphics mode, and steps down if the server slows.

## Build and check

```sh
npm install                              # typings and preview renderer
python3 tools/build.py                   # regenerate every asset, write dist/
npx tsc -p .                             # type-check scripts against the 2.6.0 API
python3 tools/lint.py                    # cross-reference check
python3 tools/gen/evidence.py            # rewrite docs/REFERENCE_LOG.md
python3 tests/run.py --bds <server> all  # real-server suites, in parallel
```

`tests/run.py` needs a Bedrock Dedicated Server folder with a world named `base`. It works on hard-linked copies and does not change that folder. The harness uses the beta API and GameTest, which is why it lives in its own pack.

Operators can run `/scriptevent doom:debug <state|moves|units|errors>` to have the add-on report its internal state as a script event.
