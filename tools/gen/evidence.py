#!/usr/bin/env python3
"""Writes docs/REFERENCE_LOG.md. Claims are written by hand; file lists and costs are measured from the packs."""
import glob, json, os
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); RP = R + "/packs/DoomsdayRP"
L = dict(
    special="[official Special Look, described](https://avengerscountdown.com/articles/avengers-doomsday-special-look-doom-sentinel-army)", tbreak="[tbreak on the Special Look](https://tbreak.com/avengers-doomsday-sentinels-special-look/)",
    powers="[SlashFilm: Doom's powers](https://www.slashfilm.com/2348250/doctor-doom-powers-abilities-avengers-doomsday-explained/)", powers2="[9to5Marvel: Doom's powers](https://www.9to5marvel.com/doctor-doom-powers-weakness-explained/)", powers3="[CBR: Doom's powers](https://www.cbr.com/doctor-doom-powers-explained/)",
    suit="[Hot Toys Doctor Doom, Sideshow](https://www.sideshow.com/collectibles/marvel-doctor-doom-hot-toys-915924)", suit2="[MMS907](https://comic-concepts.com/product/hot-toys-doctor-doom-sixth-scale-figure-avengers-doomsday-mms907/)", suit3="[MMS906](https://www.bigbadtoystore.com/product/avengers-doomsday-mms906-doctor-doom-1_6th-scale-collectible-figure-194084)",
    witch="[Hot Toys Haazareth Emerald, Flickering Myth](https://www.flickeringmyth.com/the-latverian-witch-haazareth-emerald-joins-hot-toys-avengers-doomsday-action-figure-collection/)", witch2="[Nerdist: the Latverian witches](https://nerdist.com/article/who-are-latverian-witches-avengers-doomsday-secret-marvel-identities/)", witch3="[SlashFilm: the witches](https://www.slashfilm.com/2351492/latverian-witches-identities-avengers-doomsday-explained/)",
    wE="[MCU wiki: Emerald](https://marvelcinematicuniverse.fandom.com/wiki/Haazareth_Emerald)", wA="[MCU wiki: Amethyst](https://marvelcinematicuniverse.fandom.com/wiki/Haazareth_Amethyst)", wH="[MCU wiki: Heliodor](https://marvelcinematicuniverse.fandom.com/wiki/Haazareth_Heliodor)",
    sent="[Comic Basics: the Sentinel up close](https://www.comicbasics.com/a-closer-look-at-the-avengers-doomsday-sentinel-shows-marvel-going-full-comic-accurate/)", sent2="[Toyark: Hot Toys Sentinel](https://www.toyark.com/2026/10/29/avengers-doomsday-hot-toys-sentinel-jumbo-sofvi-figure-601747)", sent3="[SlashFilm: set report](https://www.slashfilm.com/1860663/avengers-doomsday-set-leak-x-mansion-sentinel-marvel/)",
    keep="[Comic Basics: Doomstadt Tower](https://www.comicbasics.com/avengers-doomsday-new-artwork-shows-doomstadt-tower-looming-over-latveria/)", keep2="[Comic Basics: the throne room](https://www.comicbasics.com/behind-the-scenes-photos-take-fans-inside-doctor-dooms-throne-room-in-avengers-doomsday/)", keep3="[The Direct: Doomstadt](https://thedirect.com/article/avengers-doomsday-doctor-doom-doomstadt)",
    cast="[Marvel.com cast preview](https://www.marvel.com/articles/movies/avengers-doomsday-cast-preview)", posters="[9to5Marvel: every suit on the posters](https://www.9to5marvel.com/avengers-doomsday-costumes-every-suit-posters/)", ending="[Nerdist: ending explained](https://nerdist.com/article/avengers-doomsday-ending-explained-marvel-cinematic-universe/)")
S = lambda *k: ", ".join(L[x] for x in k)
geo = {g["description"]["identifier"]: sum(len(b.get("cubes", [])) for b in g.get("bones", [])) for f in glob.glob(RP + "/models/**/*.json", recursive=True) for g in json.load(open(f))["minecraft:geometry"]}
where = {g["description"]["identifier"]: os.path.basename(f) for f in glob.glob(RP + "/models/**/*.json", recursive=True) for g in json.load(open(f))["minecraft:geometry"]}
def cost(g, *t): return f"{sum(geo[x] for x in g)} cubes; " + ", ".join("{}x{}".format(*Image.open(f"{RP}/textures/entity/{x}.png").size) for x in t)
def files(g, *t): return "`models/entity/{}`; {}".format(where[g[0]], ", ".join(f"`textures/entity/{x}.png`" for x in t))
ASSETS = [
 ("Doom's armor", "doom:helm, chest, legs, boots", ["geometry.doom.helm", "geometry.doom.chest", "geometry.doom.legs", "geometry.doom.boots"], ["doom_suit"], S("suit", "suit2", "suit3"),
  "Silver armor over a dark green tunic and undersuit with a square grid weave; green hooded cloak; clasps joined by a chain; a riveted metal mask.", "Exact plate layout, belt, cloak length and tatter; the eyes glow because promotional art shows them glowing.", "The suit gives health, fall immunity and damage reduction.", "player.* cast, idle, hover, block, hurt and victory animations; scripted steps with armor sounds"),
 ("Haazareth Emerald", "doom:haazareth_emerald", ["geometry.doom.haazareth_emerald"], ["haazareth_emerald"], S("witch", "witch2", "witch3", "wE"),
  "One of three masked witches who stand with Doom; robe color matches the codename; never unmasks, never speaks.", "Robe cut, trim and mask relief. Reported: portals, teleportation, paralysis.", "Arcs, portal volley, gate drop, rooting mire and their timings; idle duties and ritual; orders, recovery timer, Binding Rite.", "own idle, cast, channel, arrive, hit, defeat; portal and sigil effects; `doom.haaz.emerald`"),
 ("Haazareth Amethyst", "doom:haazareth_amethyst", ["geometry.doom.haazareth_amethyst"], ["haazareth_amethyst"], S("witch2", "witch3", "wA"),
  "Purple-robed masked witch of the same trio.", "Reported: conjures limbs. Shown here as large spectral arms.", "Two-hit slam, grasp, crystal spikes, hurled shards and shove; their damage and timings.", "spectral-arm bones and animation; `doom.haaz.amethyst`"),
 ("Haazareth Heliodor", "doom:haazareth_heliodor", ["geometry.doom.haazareth_heliodor"], ["haazareth_heliodor"], S("witch2", "witch3", "wH"),
  "Third masked witch. Sources describe her color as yellow, gold, copper or red-orange.", "Copper and gold was chosen from those descriptions.", "Falling suns, flare, mending and halo: no source describes a distinct power for her.", "halo bones and animation; `doom.haaz.heliodor`"),
 ("Sentinel (three models)", "doom:sentinel", ["geometry.doom.sentinel"], ["sentinel", "sentinel_damaged", "sentinel_heavy"], S("special", "tbreak", "sent", "sent2", "sent3"),
  "Giant; rises from the ground when Doom lowers his hand; already battle-scarred; purple and gray with a silver face, vented mouth, lit headband, green or orange eyes.", "Height: a set report says about 20 feet. It is 9 blocks here, taller, so it reads as giant at Minecraft's scale.", "Heavy model; follow, guard, attack, hold and return orders; allegiance settings; stomp, smash, backhand sweep, roar and leap. Palm blast and eye beam come from the comics.", "idle, walk, dormant, rise, blast, eye beam, stomp, smash, leap, hurt, destroy; 9 sounds"),
 ("Arrival craft (jet, X-Jet, flying car)", "doom:vehicle", ["geometry.doom.quinjet", "geometry.doom.xjet", "geometry.doom.fantasticar"], ["quinjet", "xjet", "fantasticar"], S("cast"),
  "None claimed. The teams they carry are in the film's cast.", "None.", "Original simplified shapes. Every arrival scene, portal, light bridge and landing is invented for this add-on.", "bank, pitch, ramp and thruster motion driven by synced values; `doom.hero.jet`"),
 ("Dialogue and voices", "scripts/heroes/lines.js", [], [], S("cast"),
  "None. Nothing is quoted from the film.", "None.", "All lines were written for this add-on and are shown as subtitles over wordless synthesized murmurs.", "`doom.hero.voice`, `doom.doom.voice`"),
 ("Doomstadt", "structures/doom/base_*, keep_*", [], [], S("keep", "keep2", "keep3"),
  "Dark tower split at the top, green and yellow front, throne above a wide stair, green and gold stained glass, witches standing on the stair.", "Interior proportions, floor inlay, block palette.", "Curtain wall, four watchtowers, Sentinel foundry, laboratory, cells, ritual chamber, courtyard arena, three invasion routes.", "18 structure pieces, about 144,000 blocks of vanilla materials; 12 guards"),
]
O = "Original to this add-on. Not from the film, the comics or any other work."
ORIG = [
 ("The Convergence", "`doom:world`, `doom:anchor`, `doom:shardling`; `scripts/world/convergence.js`", "Two or three worlds approach. Charge three anchors to hold the sky, or break them and choose the laws of the merged world. The idea of worlds meeting is shared with the film's premise; the event, rules, creatures and text are not from it.", "2 to 3 world models, 3 anchors, at most a handful of shardlings"),
 ("The Tide Regent, the Ash Warden, the Loom Keeper", "`form_tide`, `form_ash`, `form_loom` armor; `scripts/doom/formpowers.js`", "Rulers of other worlds, each with a story, a full suit, two powers and a gift.", "One armor set worn at a time"),
 ("Quellan", "`doom:quellan`", "A glassy giant who holds himself together by staying calm. The less of him is left, the harder he hits.", cost(["geometry.doom.quellan"], "hero_quellan")),
 ("Brasswick", "`doom:brasswick`", "Lamplighter of a drowned lighthouse. Lamp sweep, foghorn, breakwater.", cost(["geometry.doom.brasswick"], "hero_brasswick")),
 ("Saffra Wren", "`doom:saffra_wren`", "A messenger who flies a kite between worlds. Rings, wind and dives.", cost(["geometry.doom.saffra_wren"], "hero_saffra_wren")),
 ("Ajar: the Doorwright, Bellwether and her other selves, Pell Quarry, Mother Tansy", "`ajar:*`, a separate add-on", "Everything in it. See [AJAR.md](AJAR.md).", "Eight characters of 26 to 45 cubes, one door model"),
]
HERO = [
 ("Steve Rogers", "steve_rogers", "Black T-shirt with Mjolnir on his poster.", "Shield (comics); rally, hammerfall, shield rush, Stand Together, punch strings", "Movie-confirmed / Comic reference", "posters"),
 ("Thor", "thor", "Sleeveless armor and red cape on his poster. Reported: loses Stormbreaker, fights bare-handed, prays and receives the Odin-Force.", "Three phases built on that report; stormcall, skyfall, cleave", "Movie-confirmed / Reported movie detail", "posters"),
 ("Cyclops", "cyclops", "Blue and gold suit and visor.", "Optic sweep, barrage, marked-target tactics, Ricochet with Steve", "Movie-confirmed / Comic reference", "posters"),
 ("Magneto", "magneto", "Deep red suit, cape and helmet. Reported: pulls off Doom's mask.", "Iron Grip unmasks Doom; scrap volley, iron rain, iron wall, crushing Sentinels", "Movie-confirmed / Reported movie detail", "powers"),
 ("Reed Richards", "reed_richards", "White jacket.", "Analyse, elastic snare, whip sweep", "Movie-confirmed / Comic reference", "posters"),
 ("Sue Storm", "sue_storm", "Reported: tries to suffocate Doom until two witches break it with a portal.", "Suffocate is a bubble the coven can break; shield ally, vanish, force spikes", "Reported movie detail", "wE"),
 ("Johnny Storm", "johnny_storm", "In the cast as part of the First Steps team.", "Fire lane, fireballs, dive, nova, Pressure Cooker with Sue", "Movie-confirmed / Comic reference", "cast"),
 ("Ben Grimm", "ben_grimm", "The same sweater-style suit as First Steps.", "Charge, slam, boulder, punch strings, slingshot with Reed", "Movie-confirmed / Comic reference", "posters"),
 ("Gambit", "gambit", "In the announced cast.", "Card fan, ace, staff vault and strings, Charged Iron with Magneto", "Movie-confirmed / Comic reference", "cast"),
 ("Shuri", "shuri", "In the announced cast as Black Panther.", "Claws, pounce, stored kinetic burst, Launch Pad with Steve", "Movie-confirmed / Comic reference", "cast"),
]
ABIL = [
 ("Emerald Ray", "Movie-confirmed", "Reviews describe green magical rays from Doom.", "powers", "Beam from the gauntlet, 2.5 s channel, forks to nearby foes, closing blast", "1 beam entity, a few sparks per tick"),
 ("Sovereign Halt", "Movie-confirmed", "The trailer shows Doom stopping Stormbreaker with a raised hand.", "powers3", "Hand-forward block, 0.7 s window, green shock ring; seizes a foe when nothing is stopped", "1 ring, 1 burst"),
 ("Arcane Ward", "Movie-confirmed", "Doom raises magical shields.", "powers", "Rune-latticed dome that cracks as it fails, strikes back, then bursts", "1 dome model"),
 ("Unmaking", "Movie-confirmed", "Doom undoes heroes' powers.", "powers", "Green implosion, ground sigil and a pillar over each target", "1 sigil, 1 burst per target"),
 ("Raise the Sentinels", "Movie-confirmed", "Doom gestures at the ground and Sentinels rise.", "special", "Hand to the earth, spreading green rings, the machine climbs out", "1 sigil, dust"),
 ("Gauntlet Repulse", "Comic reference", "Concussive gauntlet blast.", "powers2", "Two cyan waves in a cone; turns projectiles back; a dive when used in flight", "1 ring, 1 burst"),
 ("Gauntlet Missiles", "Comic reference", "Wrist missiles.", "powers2", "Twelve homing shots in three salvos", "12 projectiles, at most 40 in the world"),
 ("Flight", "Comic reference", "Boot thrusters.", "powers3", "Two thruster trails, hover pose", "2 particles every other tick"),
 ("Rune Step", "Gameplay adaptation", "Short blink. The film's portals belong to the witches.", "wE", "Cuts along the path; portal left behind detonates", "1 portal model"),
 ("Emerald Storm, Tyrant's Crush, Iron Grip", "Gameplay adaptation", "Stronger versions while sneaking, built from the green magic and telekinetic hold above.", "powers", "Lightning strikes; gathering vortex and slam; lift and slam", "1 sigil, 1 bolt every 5 ticks"),
 ("Incursion", "Gameplay adaptation", "Named after the film's collapsing universes. Doom does not cast it on screen as far as sources say.", "ending", "Red sky tear, ground warning, pulses, then the rift falls", "1 large model, capped flash"),
]
SIM = "Server logic passed on Bedrock Dedicated Server; look and sound not verified in a client"
o = ["# Reference and evidence log", "", "Generated by `tools/gen/evidence.py`.", "",
 "**How to read the labels.** `Movie-confirmed`: official marketing or published coverage of the finished film describes it. `Reported movie detail`: a single outlet, a leak or a fan wiki says so. `Comic reference`: from the comics, not claimed for the film. `Gameplay adaptation`: invented for this add-on to make the film's material playable. `Original`: new characters, events and powers that belong to this add-on alone.", "",
 "**Limit of this research.** The film, its trailers and its stills could not be opened from the build environment. Everything here rests on text extracts of the linked pages, not on frame-by-frame viewing. No asset is marked `Verified`, because nothing has been seen in a running Minecraft client.", "", "No film material, logo, music or dialogue is included. All assets are procedural originals from `tools/gen/`.", "", "## Assets", ""]
for n, i, g, t, src, mc, inf, ad, impl in ASSETS:
    o += [f"### {n}", "", f"- **Identifier:** `{i}`", f"- **Files:** {files(g, *t) if g else "`packs/DoomsdayBP/" + ("structures/doom/" if "structures" in i else i) + "`"}", f"- **References:** {src}", f"- **Movie-confirmed:** {mc}", f"- **Inferred or reported:** {inf}", f"- **Gameplay adaptation:** {ad}", f"- **Implementation:** {impl}", f"- **Mobile cost:** {cost(g, *t) if g else ("vanilla blocks only" if "structures" in i else "text and short sounds")}", f"- **Test status:** {SIM}", ""]
o += ["## Heroes", "", f"The roster comes from {L['cast']}. Exact move lists, damage, team combos and the three-act structure are gameplay adaptations.", "", "| Hero | Identifier | From the film or its coverage | Moves added here | Label | Source | Mobile cost |", "|---|---|---|---|---|---|---|"]
for n, h, a, b, l, s in HERO: o.append(f"| {n} | `doom:{h}` | {a} | {b} | {l} | {L[s]} | {cost(['geometry.doom.' + h], 'hero_' + h)} |")
o += ["", f"Test status for every hero: {SIM.lower()}.", "", "## Abilities and effects", "", "| Ability | Label | Basis | Source | Effect | Mobile cost |", "|---|---|---|---|---|---|"]
for n, l, b, s, e, c in ABIL: o.append(f"| {n} | {l} | {b} | {L[s]} | {e} | {c} |")
o += ["", "## Original material", "", O, "", "| What | Where | What it is | Mobile cost |", "|---|---|---|---|"] + [f"| {n} | {w} | {t} | {c} |" for n, w, t, c in ORIG]
o += ["", "All warning shapes are shown at every quality profile.", ""]
os.makedirs(R + "/docs", exist_ok=True); open(R + "/docs/REFERENCE_LOG.md", "w").write("\n".join(o)); print(len(ASSETS), "assets,", len(HERO), "heroes,", len(ABIL), "abilities")
