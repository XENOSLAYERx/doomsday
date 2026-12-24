# Ajar: Doors Between Worlds

You are **the Doorwright**. You hang doors in thin air, step through them, drop enemies through them, and knock on them to call someone from another world. A separate add-on from Doomsday: install it alone or next to it.

**Shelved.** This add-on is not part of the release. Its source is kept, and `python3 tools/build.py --ajar` builds and packages it.

*Every character, line and power here is original.*

## Start

1. A **Latchkey** appears in your inventory. Use it. (Recipe: 3 gold ingots, 1 wooden door, 1 iron ingot.)
2. You get six keys. They go only into **empty** slots; nothing you carry is moved.
3. Put the keys you like in your hotbar. Open the **Key Ring** for everything else.

## The keys

| Key | What it does | Wait |
|---|---|---|
| Doorstep | A door here, a door where you look, up to 28 blocks away. You step through at once. Both stay open for eight seconds, and you or a friend can walk back. No fall damage afterwards. | 3 s |
| Trapdoor | The floor opens under up to three enemies. They fall out of another door high above. Anything too big to fit gets the door slammed on it instead. | 7.5 s |
| Answering Door | For a second and a half, blows and shots go into a door in front of you and come out behind the attacker. | 5.5 s |
| Slam | A great door opens where you aim and slams on everything in its frame. | 4.5 s |
| Slam, while sneaking | **The Long Hall:** ten doors slam one after another, all around you. | 45 s |
| Knock | One of Bellwether's other selves comes through and fights beside you for a minute. Two guests at once, three after you beat the Watch. | 25 s |

## Who answers the knock

Each is Bellwether in a world where something went another way. Choose on the Key Ring.

| Guest | Fights with |
|---|---|
| **Winterfold** | Cold light, falling ice and a ring of frost. Slows from a distance. |
| **Blackfleece** | A horned charge and a black bell that drags everyone in. Hits hardest. |
| **Thistledown** | Small and very fast. Homing burrs, brambles, poison. |
| **The Old Ram** | A walking hillside. Slow, huge, hard to move, heals when hurt. |
| **Clockfold** | A brass shepherd. Flying cogs, overwinding, and winding back wounds: its own and yours. |

Guests follow you, open a door of their own if they fall behind, and cannot be hurt by you.

## The Common Watch

Earth's defenders, and they would like a word about the doors. **Key Ring > Call the Common Watch**, under open sky.

- **Round one:** Pell Quarry, a mason who carries her scaffold, and Mother Tansy, a beekeeper with forty thousand opinions.
- **Round two:** Bellwether herself, a flying shepherd with a boss bar and three phases. At one third health her friends get up again.
- **Together:** *The Hive Wall* and *The Bell Tower*. Both are marked on the ground first, and the Hive Wall always leaves one side open.

They arrive in short cutscenes; Sneak or Jump skips them. You may fall twice. Winning gives gold, levels and a third guest. They come back a little stronger each time, up to four wins. They only come unasked if you turn that on in Settings.

## With Doomsday

- Names, saved data, tags and commands are all separate, and an automatic check fails the build if that ever changes.
- One player can be both. The keys go into the backpack, Doom's hotbar stays put, and the Doorwright's coat never replaces his armor.
- The Watch counts as an enemy for both, so Doom, his witches and his Sentinels can fight them too.
- Doom's enemies leave the Doorwright alone, unless they hit you. Then your doors and guests answer them for half a minute.
- If one add-on is showing a cutscene, the other does not take the camera.

## Commands

No cheats needed: `/ajar:doorwright <take|leave>`, `/ajar:keyring`, `/ajar:knock <winterfold|blackfleece|thistledown|old_ram|clockfold>`, `/ajar:watch <call|stop>`, `/ajar:doorprofile <auto|performance|balanced|high|cinematic>`, `/ajar:doorstatus`.

## Removing it

**Key Ring > Settings > Hand back the keys**, then deactivate both packs. Ajar never changes blocks.

## Known limitations

- A door is a model with a flat, starry "far side". You cannot see the real place behind it: Bedrock has no way to draw one place inside another.
- Doorstep moves its Doorwright, other players and guests. Animals and items do not walk through by themselves.
- The Answering Door returns blows that have a known attacker. Fire, falling and poison still hurt.
- Powers do not aim at other players. With PvP on, players can still hit each other by hand.
- Guests need open ground beside you. In narrow tunnels the knock is refused and costs nothing.
- Used together, both add-ons can run a battle at the same time. The server test kept full speed with both, but on a phone that is a lot to draw; fight one at a time.
