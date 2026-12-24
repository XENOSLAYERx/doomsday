# Installation

**Needs:** Minecraft Bedrock 1.26.10 or newer. Experiments and cheats can stay off.

## Phone or tablet

1. Download `Doomsday-1.2.0.mcaddon`, `Ajar-1.0.0.mcaddon`, or both, from the `dist` folder. On GitHub, open the file and tap the download icon.
2. **Android:** open the file from Downloads or the Files app and choose Minecraft. **iPhone and iPad:** open it in Files, tap Share, then Minecraft.
3. Wait for both "Import Successful" messages: one for the behavior pack, one for the resource pack.
4. Create a world, or edit one **after making a copy of it**. Under **Behavior Packs > Available**, activate *Doomsday*, *Ajar*, or both. The resource pack is added with it; check that it appears under **Resource Packs**.
5. Enter the world. The Mantle of Doom (Doomsday) or the Latchkey (Ajar) arrives after a few seconds.

**Updating from 1.0.0 or 1.1.0:** delete both old Doomsday packs first (Settings > Storage), then import the new file and activate it in the world again. Your progress is stored in the world and stays. Otherwise the game may keep showing the old models.

If the file opens as a zip, rename it so that it ends in `.mcaddon`. If a pack fails to import, use the two `.mcpack` files instead.

## Windows

Double-click the `.mcaddon` file and continue from step 3.

## Dedicated server or Realm

- **Realm:** activate the packs on a local world, then upload that world to the Realm.
- **Dedicated server:** unzip the `.mcaddon`. Copy `DoomsdayBP` into the world's `behavior_packs` folder and `DoomsdayRP` into `resource_packs`. List both in `world_behavior_packs.json` and `world_resource_packs.json`, using the ids in each `manifest.json`. Set `texturepack-required=true`.

## Recommended settings

- Difficulty **Normal**. Peaceful turns the invasions off.
- **Survival.** Enemies ignore Creative players.
- On an older phone: render distance of 8 to 10 chunks and **Grimoire > Settings > Performance**.
- Turn on **Reduced motion** there to remove camera shake and cinematic cameras, or switch off **Cutscenes** alone. Any cutscene can be skipped with Sneak or Jump.

## Commands

All of these work without cheats: `/doom:become`, `/doom:remove`, `/doom:grimoire`, `/doom:haazareth <summon|follow|guard|attack|hold|return>`, `/doom:sentinels <same>`, `/doom:raise <standard|damaged|heavy>`, `/doom:allegiance <doom|hostile|neutral>`, `/doom:invasion <scouts|x_men|first_family|doomsday|keepers|stop>`, `/doom:latveria`, `/doom:convergence <hold|merge|stop>`, `/doom:form <sovereign|tide|ash|loom>`, `/doom:profile <auto|performance|balanced|high|cinematic>`, `/doom:status`.

The Mantle can also be crafted: green wool, iron, one emerald and one book. Ajar's commands and recipe are in [AJAR.md](AJAR.md).

## Removing it

Take off the armor first (Grimoire > Settings), then deactivate both packs. Doomstadt is built from vanilla blocks and stays. The add-on's items and creatures disappear.

## Both add-ons together

They share no names or saved data, so the order of activation does not matter. Details are in [AJAR.md](AJAR.md#with-doomsday).

## If something goes wrong

- **Black and purple models:** the resource pack is not active.
- **Nothing happens when a power is used:** run `/doom:status`. If the command does not exist, the behavior pack did not load; check the game version.
- **Doomstadt will not build:** visit the area to the north first so its terrain exists, and stand outside the 96 x 96 site.
