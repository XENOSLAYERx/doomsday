"""Resource pack definitions: client entities, render controllers, attachables, items, particles, HUD glyphs, text."""
import math, os
import numpy as np
from PIL import Image, ImageDraw
from core import *
from paint import *
from heroes import ROSTER
import forms
from misc import PROJ, HUES
from pixel import Grid, tone
import anims, held, vehicles, worlds

AN = "animation.doom."
FX = ["telegraph", "portal", "dome", "incursion", "sigil", "beam"]
HUE_ORDER = list(HUES)
NAMES = dict(steve_rogers="Steve Rogers", thor="Thor", cyclops="Cyclops", magneto="Magneto", reed_richards="Reed Richards", sue_storm="Sue Storm", johnny_storm="Johnny Storm", ben_grimm="Ben Grimm", gambit="Gambit", shuri="Shuri, the Black Panther", quellan="Quellan", brasswick="Brasswick", saffra_wren="Saffra Wren")
FLYERS = {"thor", "magneto", "sue_storm", "johnny_storm"}
ABILITIES = ["emerald_ray", "repulse", "missiles", "halt", "ward", "unmake", "rune_step", "raise"]


def client(ident, geo, tex, anims_, animate, rc, egg=None, textures=None, geometry=None, scripts=None, material="entity_emissive_alpha", acts=None):
    an = {k: AN + v for k, v in anims_.items()}
    if acts: an["acts"] = f"controller.animation.doom.{acts}"
    d = {"identifier": "doom:" + ident, "materials": {"default": material},
         "textures": textures or {"default": tex}, "geometry": geometry or {"default": geo},
         "animations": an, "scripts": {**(scripts or {}), "animate": animate}, "render_controllers": [rc]}
    if egg: d["spawn_egg"] = {"base_color": egg[0], "overlay_color": egg[1]}
    write_json(os.path.join(RP, f"entity/{ident}.entity.json"), {"format_version": "1.10.0", "minecraft:client_entity": {"description": d}})


def smooth(air=True):
    """Every state change eases in over about a fifth of a second, so poses flow instead of popping."""
    ease = lambda v, to, k=1: f"v.{v} = v.{v} + (({to}) - v.{v}) * math.min(q.delta_time * {10 * k:g}, 1);"
    return {"initialize": ["v.act = 0; v.busy = 0; v.busy_to = 0; v.fight = 0; v.air = 0; v.glow = 0; v.run = 0;"],
            "pre_animation": [ease("busy", "v.busy_to", 1.4), ease("fight", "q.property('doom:mood') == 1"), ease("glow", "q.property('doom:charged')"), *([ease("air", "q.property('doom:airborne')")] if air else []),
                              ease("run", "math.clamp(q.modified_move_speed * 1.25, 0, 1) * (1 - v.air)", 1.2)]}


def controllers():
    warn = {"r": "1.0", "g": "0.75", "b": "0.35", "a": "q.property('doom:charged') ? 0.18 + 0.16 * math.sin(q.life_time * 900) : 0"}
    base = lambda **k: {"geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"], **k}
    rc = {
        "controller.render.doom.basic": base(),
        "controller.render.doom.unit": base(overlay_color=warn),
        "controller.render.doom.armed": base(overlay_color=warn, part_visibility=[{"*": True}, {"mjolnir": "q.property('doom:armed')"}, {"stormbreaker": "q.property('doom:armed')"}]),
        # Like every vanilla armour piece: no conditions. A first-person rule here hid everything but the arms on phones.
        "controller.render.doom.suit": base(),
        "controller.render.doom.vehicle": base(arrays={"textures": {"Array.skins": ["Texture." + k for k in vehicles.KINDS]}, "geometries": {"Array.kinds": ["Geometry." + k for k in vehicles.KINDS]}}, geometry="Array.kinds[q.property('doom:kind')]", textures=["Array.skins[q.property('doom:kind')]"]),
        "controller.render.doom.sentinel": base(arrays={"textures": {"Array.skins": ["Texture.default", "Texture.damaged", "Texture.heavy"]}}, textures=["Array.skins[q.property('doom:variant')]"], overlay_color=warn, part_visibility=[
            {"*": True}, {"wreck": "q.property('doom:variant') == 1"}, {"eyes_green": "q.property('doom:allegiance') == 0 && !q.property('doom:dormant')"}, {"eyes_off": "q.property('doom:dormant')"},
            {"leftFore": "q.property('doom:variant') != 1"}, {"leftHand": "q.property('doom:variant') != 1"}, {"leftFingers": "q.property('doom:variant') != 1"}]),
        "controller.render.doom.fx": base(arrays={"textures": {"Array.hues": ["Texture." + h for h in HUE_ORDER]}, "geometries": {"Array.kinds": ["Geometry." + k for k in FX]}},
                                          geometry="Array.kinds[q.property('doom:kind')]", textures=["Array.hues[q.property('doom:hue')]"], ignore_lighting=True),
        "controller.render.doom.world": base(arrays={"textures": {"Array.skins": ["Texture." + k for k in worlds.WORLDS]}, "geometries": {"Array.kinds": ["Geometry." + k for k in worlds.WORLDS]}}, geometry="Array.kinds[q.property('doom:kind')]", textures=["Array.skins[q.property('doom:kind')]"], ignore_lighting=True),
        "controller.render.doom.projectile": base(arrays={"geometries": {"Array.kinds": ["Geometry." + k for k in PROJ]}}, geometry="Array.kinds[q.property('doom:kind')]"),
    }
    write_json(os.path.join(RP, "render_controllers/doom.render_controllers.json"), {"format_version": "1.8.0", "render_controllers": rc})


def entities():
    controllers()
    eggs = dict(emerald=("#1f6b45", "#aeb7ba"), amethyst=("#53307c", "#8f8ca0"), heliodor=("#a4561f", "#c98f45"))
    ctl = anims.controller("haazareth", "haazareth", list(anims.ACTS["haazareth"])); ctl.update(anims.controller("sentinel", "sentinel", list(anims.ACTS["sentinel"]))); ctl.update(anims.controller("guard", "guard", list(anims.ACTS["guard"])))
    W = {n: "haazareth." + n for n in anims.ACTS["haazareth"]}
    for k, e in eggs.items():
        an = {**W, "float": "haazareth.float_" + k, "calm": "haazareth.idle_" + k, "fight": "haazareth.battle", "glide": "haazareth.glide", "look": "hero.look"}
        if k != "amethyst": an["spectral"] = "haazareth.cast"
        client("haazareth_" + k, f"geometry.doom.haazareth_{k}", f"textures/entity/haazareth_{k}", an, ["float", "glide", {"look": "1 - v.busy * .6"}, {"calm": "(1 - v.busy) * (1 - v.fight)"}, {"fight": "(1 - v.busy) * v.fight"}, "acts"], "controller.render.doom.basic", e, scripts=smooth(False), acts="haazareth")
    client("sentinel", "geometry.doom.sentinel", None, {**{n: "sentinel." + n for n in anims.ACTS["sentinel"]}, "idle": "sentinel.idle", "walk": "sentinel.walk", "dormant": "sentinel.dormant"},
           [{"idle": "!q.property('doom:dormant')"}, {"walk": "!q.property('doom:dormant')"}, {"dormant": "q.property('doom:dormant')"}, "acts"], "controller.render.doom.sentinel", ("#5b2f73", "#a9b0b6"),
           textures=dict(default="textures/entity/sentinel", damaged="textures/entity/sentinel_damaged", heavy="textures/entity/sentinel_heavy"), scripts={"initialize": ["v.act = 0; v.busy_to = 0;"]}, acts="sentinel")
    hero_eggs = dict(steve_rogers=("#1b1d21", "#a3222c"), thor=("#8e1a22", "#b7c0ca"), cyclops=("#1f3f7d", "#e0b02f"), magneto=("#7c1420", "#5b2f73"), reed_richards=("#dfe5ea", "#2c5d92"), sue_storm=("#3a78b5", "#e0c27a"),
                     johnny_storm=("#e2380f", "#ffe98a"), ben_grimm=("#c56f33", "#2c5d92"), gambit=("#5b3d28", "#ff4fa0"), shuri=("#17181d", "#c8b06a"), quellan=("#a9ddd2", "#ff5a4e"), brasswick=("#27395c", "#c08a3e"), saffra_wren=("#eaa22c", "#2f8f5b"))
    extra = dict(quellan="panes", brasswick="coat", saffra_wren="kite", thor="odin", magneto="scrap", johnny_storm="flames"); hover = dict(thor="thor", magneto="magneto", sue_storm="sue", johnny_storm="johnny", saffra_wren="saffra")
    only = dict(stretch={"reed_richards"}, whip={"reed_richards"}, beam={"cyclops"}, burst={"cyclops"}, claw={"shuri"}, vault={"gambit"}, cards={"gambit", "saffra_wren"})
    for h in ROSTER:
        acts = [n for n in anims.ACTS["hero"] if h in only.get(n, {h})]; ctl.update(anims.controller("act_" + h, "hero", acts, {"sig": "sig_" + h}))
        an = {**{n: "hero." + ("sig_" + h if n == "sig" else n) for n in acts}, "calm": "hero.calm_" + h, "fight": "hero.fight_" + h, "run": "hero.run", "look": "hero.look", "hover": "hero.hover_" + hover.get(h, "sue")}
        play = [{"look": "1 - v.busy * .5"}, {"calm": "(1 - v.busy) * (1 - v.fight) * (1 - v.air) * (1 - v.run)"}, {"fight": "(1 - v.busy) * v.fight * (1 - v.air) * (1 - v.run)"}, {"run": "v.run * (1 - v.busy * .75)"}, {"hover": "v.air * (1 - v.busy * .8)"}, "acts"]
        if h in ("thor", "magneto", "reed_richards", "gambit"): an["cloth"] = "hero.cloth_" + h; play.append("cloth")
        if h in extra: an[extra[h]] = "hero." + extra[h]; play.append(extra[h])
        client(h, f"geometry.doom.{h}", f"textures/entity/hero_{h}", an, play, "controller.render.doom." + ("armed" if h in ("thor", "steve_rogers") else "unit"), hero_eggs[h], scripts=smooth(), acts="act_" + h)
    client("latverian_guard", "geometry.doom.latverian_guard", "textures/entity/latverian_guard", {**{n: "guard." + n for n in anims.ACTS["guard"]}, "look": "hero.look", "run": "hero.run", "calm": "guard.calm", "fight": "guard.fight"},
           ["look", {"calm": "(1 - v.busy) * (1 - v.fight) * (1 - v.run)"}, {"fight": "(1 - v.busy) * v.fight * (1 - v.run)"}, {"run": "v.run * (1 - v.busy * .6)"}, "acts"], "controller.render.doom.unit", ("#2b4a35", "#5a646a"), scripts=smooth(False), acts="guard")
    d = os.path.join(RP, "animation_controllers"); write_json(os.path.join(d, "doom.animation_controllers.json"), {"format_version": "1.10.0", "animation_controllers": ctl})
    client("throne", "geometry.doom.throne", "textures/entity/throne", {}, [], "controller.render.doom.basic")
    # slime_outer is vanilla's own see-through mob material; with ignore_lighting the effects read as light, not as coloured glass
    client("fx", None, None, {k: "fx." + k for k in ("scale", "telegraph", "sigil", "portal", "dome", "incursion", "beam")},
           [{"scale": "q.property('doom:kind') != 5"}] + [{k: f"q.property('doom:kind') == {i}"} for i, k in enumerate(FX)], "controller.render.doom.fx",
           textures={h: f"textures/entity/fx_{h}" for h in HUE_ORDER}, geometry={k: f"geometry.doom.fx_{k}" for k in FX}, material="slime_outer")
    client("world", None, None, dict(turn="world.turn"), ["turn"], "controller.render.doom.world", textures={k: f"textures/entity/world_{k}" for k in worlds.WORLDS}, geometry={k: f"geometry.doom.world_{k}" for k in worlds.WORLDS})
    client("anchor", "geometry.doom.anchor", "textures/entity/anchor", dict(stand="anchor.stand"), ["stand"], "controller.render.doom.basic")
    client("shardling", "geometry.doom.shardling", "textures/entity/shardling", dict(move="shardling.move"), ["move"], "controller.render.doom.unit", ("#4a4456", "#7fe0d0"))
    client("projectile", None, "textures/entity/projectiles", dict(aim="fx.aim", spin="fx.spin_y", tumble="fx.tumble"),
           [{"spin": "q.property('doom:kind') == 2"}, {"tumble": "q.property('doom:kind') == 1 || q.property('doom:kind') == 5"}, {"aim": "q.property('doom:kind') == 0 || q.property('doom:kind') == 3 || q.property('doom:kind') == 4 || q.property('doom:kind') == 6"}],
           "controller.render.doom.projectile", geometry={k: f"geometry.doom.p_{k}" for k in PROJ})
    client("vehicle", None, None, dict(hover="vehicle.hover"), ["hover"], "controller.render.doom.vehicle", textures={k: "textures/entity/" + k for k in vehicles.KINDS}, geometry={k: "geometry.doom." + k for k in vehicles.KINDS},
           scripts={"initialize": ["v.ramp = 0; v.thrust = 1; v.ramp_angle = " + " + ".join(f"(q.property('doom:kind') == {i}) * {vehicles.RAMP[k]}" for i, k in enumerate(vehicles.KINDS)) + ";"],
                    "pre_animation": [f"v.ramp_angle = " + " + ".join(f"(q.property('doom:kind') == {i}) * {vehicles.RAMP[k]}" for i, k in enumerate(vehicles.KINDS)) + ";", "v.ramp = v.ramp + (q.property('doom:ramp') - v.ramp) * math.min(q.delta_time * 3, 1);", "v.thrust = v.thrust + (q.property('doom:thrust') - v.thrust) * math.min(q.delta_time * 5, 1);"]})


def attachables():
    for piece, layer in (("helm", "helmet"), ("chest", "chest"), ("legs", "leg"), ("boots", "boot")):
        d = {"identifier": f"doom:{piece}", "materials": {"default": "entity_emissive_alpha", "enchanted": "entity_emissive_alpha"}, "textures": {"default": "textures/entity/doom_suit", "enchanted": "textures/misc/enchanted_item_glint"},
             "geometry": {"default": f"geometry.doom.{piece}"}, "scripts": {"parent_setup": f"variable.{layer}_layer_visible = 0.0;"}, "render_controllers": ["controller.render.doom.suit"]}
        if piece == "chest":
            d["animations"] = {"cloak": AN + "suit.cloak"}
            d["scripts"]["animate"] = ["cloak"]
        write_json(os.path.join(RP, f"attachables/{piece}.json"), {"format_version": "1.10.0", "minecraft:attachable": {"description": d}})
    for form in forms.FORMS:
        for piece, layer in (("helm", "helmet"), ("chest", "chest"), ("legs", "leg"), ("boots", "boot")):
            d = {"identifier": f"doom:{form}_{piece}", "materials": {"default": "entity_emissive_alpha", "enchanted": "entity_emissive_alpha"}, "textures": {"default": f"textures/entity/form_{form}", "enchanted": "textures/misc/enchanted_item_glint"},
                 "geometry": {"default": f"geometry.doom.{form}_{piece}"}, "scripts": {"parent_setup": f"variable.{layer}_layer_visible = 0.0;"}, "render_controllers": ["controller.render.doom.suit"]}
            if piece != "legs" and piece != "boots": d["animations"] = {"move": AN + f"form.{form}_{piece}"}; d["scripts"]["animate"] = ["move"]
            write_json(os.path.join(RP, f"attachables/{form}_{piece}.json"), {"format_version": "1.10.0", "minecraft:attachable": {"description": d}})
    for a in held.NAMES:
        held.build(a); k = "book_" if a == "grimoire" else ""
        write_json(os.path.join(RP, f"attachables/{a}.json"), {"format_version": "1.10.0", "minecraft:attachable": {"description": {
            "identifier": f"doom:{a}", "materials": {"default": "entity_emissive_alpha", "enchanted": "entity_emissive_alpha"}, "textures": {"default": f"textures/entity/focus_{a}", "enchanted": "textures/misc/enchanted_item_glint"},
            "geometry": {"default": f"geometry.doom.focus_{a}"}, "animations": {"first": AN + f"held.{k}first", "third": AN + f"held.{k}third"},
            "scripts": {"animate": [{"first": "c.is_first_person"}, {"third": "!c.is_first_person"}]}, "render_controllers": ["controller.render.doom.basic"]}}})


# ------------------------------------------------------------------ icons: 16x16 item sprites, vanilla palette logic, automatic outline
INK = dict(m="#b4bfcc", n="#8894a2", d="#5b6673", M="#e2eaf2", k="#1a201e", g="#35c96a", G="#b6ffd0", h="#1d7f45", H="#0f4a2a", c="#7fe9ff", C="#ffffff", b="#2d8fb0", o="#ff9d3d", O="#ffd98a", r="#d23b2b", R="#8c1f18", y="#f0c04a", Y="#ffe9a0", z="#b47a22", t="#2fd8a0", T="#0f7a5c", w="#e6f4ea", p="#7c4aa6", P="#b45cff", q="#4a2a68", v="#6dffa6", u="#0b110e", e="#efe3c6", E="#cbb98e", l="#6d4524")
ICONS = dict(
    emerald_ray=["................", "...........GGG..", "..........GgggG.", ".........Gggggh.", "........Ggwgghh.", ".......GgwGghhH.", "......GgwGghhH..", ".....GgGgghhH...", "...GgGggghhH....", "..GggggghhH.....", ".Ggggghhh.......", ".GgghhhH........", ".hghhH..........", "..HHH...........", "................", "................"],
    repulse=["................", ".........cc.....", "......c....c....", ".......c....c...", "mMm.....c...c...", "nmmMm...c....c..", "nmnmMm..c....c..", "dmmCCM...c...c..", "dmmCCM...c...c..", "nmnmmn..c....c..", "nmmmn...c....c..", "ddd.....c...c...", ".......c....c...", "......c....c....", ".........cc.....", "................"],
    missiles=["................", ".............rr.", "............rrR.", "...........mrR..", "......rr..mMn...", ".....rrR.mMn....", "....mrR.dmn.....", "...mMnrrdd......", "..mMnrrRoO......", ".dmnmrR.OO......", ".ddmMn..........", ".oOMn...........", ".OOdd...........", "...dO...........", "..oO............", "................"],
    halt=["................", ".....m.m........", "....mMnMm.......", "....mMnMnm......", "....mMnMnMm.....", "....mMnMnMn.....", ".mm.mMnMnMn.....", ".mMmmMMMMMn.....", "..mMMMYYMMn.....", "..nmMYCCYMn.....", "...nmYCCYmn.....", "...nmmYYmmn.....", "....nmmmmd......", "....dnnnnd......", "....yzyzyz......", "................"],
    ward=["................", "......tttt......", "...tttwwtttt....", "..ttttwwttttT...", "..ttttwwttttT...", "..tTwwwwwwtTT...", "..tTwwwwwwtTT...", "..tTTTwwTTtTT...", "..tTTTwwTTtTT...", "..tTTTwwTTtTT...", "...tTTwwTttT....", "...tTTwwTttT....", "....tTTTttT.....", ".....tTTtT......", "......TTT.......", "................"],
    unmake=["................", "..v.........v...", "...v.uuuu..v....", "....uuuuuuv.....", "...uuukkuuuu....", "...uuvkkvkuu....", "..uukkvvkkkuu...", "..uukvCCvkkuu...", "..uukvCCvkkuu...", "..uukkvvkkkuu...", "...uuvkkvkuu....", "...uuukkuuuu....", "....vuuuuuu.....", "...v.uuuu..v....", "..v.........v...", "................"],
    rune_step=["................", ".....gggggg.....", "...ggGGGGGGgg...", "..gGGhhhhhhGGg..", "..gGhuuvuuuhGg..", ".gGhuuvvvuuuhGg.", ".gGhuvuvuvuuhGg.", ".gGhuuuvuuuuhGg.", ".gGhuuvvvuuuhGg.", ".gGhuvuvuvuuhGg.", "..gGhuuvuuuhGg..", "..gGGhhhhhhGGg..", "...ggGGGGGGgg...", ".....gggggg.....", "................", "................"],
    grimoire=["................", "..HhhhhhhhhhE...", "..HyhhhhhhyheE..", "..HhhnmmmnhheE..", "..HhnMMMMMnheE..", "..HhnkkMkknheE..", "..HhnGkMkGnheE..", "..HhnmnMnmnheE..", "..HhnmkkkmnheE..", "..HhhnmmmnhheE..", "..HhhhhhhhhheE..", "..HyhhhhhhyheE..", "..HhhhhhhhhheE..", "..HEEEEEEEEEEE..", "...eeeeeeeeeE...", "................"],
    helm=["................", "....hhhhhhhh....", "...hgggggggHh...", "..hgHHHHHHHHgh..", "..hgMMMMMMMMgh..", "..hgmMMmmMMmgh..", "..hgkkkMmkkkgh..", "..hgGGkMmkGGgh..", "..hgmkkMnkkmgh..", "..hgmmmnnmmmgh..", "..hgmkkkkkkmgh..", "..HgnmmmmmmnhH..", "..HhnnmmmmnnhH..", "...Hh.nnnn.hH...", "....H......H....", "................"],
    chest=["................", "..mm.hhhhhh.mm..", ".mMMmhHHHHhmMMm.", ".nmyyyhggHyyymn.", ".nmyGyzzzzyGymn.", "..dyyyghhgyyyd..", "..mnhgghhgghnm..", "..mnhghgghghnm..", "..d.hhgggghh.d..", "....hghggghh....", "....zyyGGyyz....", "....hyyzzyyh....", "....hghhhhgh....", "....yhgggghy....", "................", "................"],
    legs=["................", "....yyyGGyyy....", "....zyyyyyyz....", "....mMmhhmMm....", "....nmmhhnmm....", "....mMmggmMm....", "....nmmhhnmm....", "....ddd..ddd....", "....MMM..MMM....", "....mMn..mMn....", "....nmn..nmn....", "....mMn..mMn....", "....nmd..nmd....", "....ddd..ddd....", "................", "................"],
    boots=["................", "................", "................", "...MMMM..MMMM...", "...mmmn..mmmn...", "...mMmn..mMmn...", "...nmmd..nmmd...", "...mMmn..mMmn...", "...nmmd..nmmd...", "..mmmmn..mmmmn..", ".mMMmmG..mmMMmm.", ".nmmmnG.GnmmmmnG", ".dddddd.Gdddddd.", "................", "................", "................"],
    mantle=["................", "......hhhh......", ".....hggggh.....", "....hgHHHHgh....", "...yyHHHHHHyy...", "..yYGyzzzzyGYy..", "..zyyyhgghyyyz..", "...hghhgghhgh...", "..hghhgghhgghh..", "..hghhgghhgghh..", ".hgghhgghhhghhh.", ".hghhhgghhhghhh.", ".hghhgghhhhgghh.", ".HhhHhhHhhHhhHh.", ".H..H..H..H..H..", "................"])
ICONS["raise"] = ["................", "....mmmmmmmm....", "...mMMMMMMMMm...", "...YYYYYYYYYY...", "...yyyyyyyyyy...", "...mMMMMMMMmn...", "...mkGkmmkGkn...", "...mkGkmmkGkn...", "...nmmmmmmmmn...", "...nmkdkdkdmn...", "...nmkdkdkdmn...", "....nnnnnnnn....", "..ppppqqqqpppp..", ".pPPppooOoppPPq.", ".pppqqqooqqqppq.", "................"]
ICONS["boots"][10], ICONS["boots"][11] = ".mMMmmG..GmmMMm.", ".nmmmnG..Gnmmmn."


def icons():
    d = os.path.join(RP, "textures/items"); os.makedirs(d, exist_ok=True)
    for n, art in ICONS.items():
        a = np.zeros((16, 16, 4), np.float32); G_ = Grid(art); assert G_.h == 16 and all(len(r) == 16 for r in art), (n, [len(r) for r in art], len(art))
        for y in range(16):
            for x in range(16):
                if art[y][x] != ".": a[y, x] = (*rgb(INK[art[y][x]]), 1)
        solid = a[..., 3] > 0; p = np.pad(solid, 1); ring = (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]) & ~solid
        a[ring] = (.035, .06, .05, 1); Image.fromarray((a * 255 + .5).astype(np.uint8), "RGBA").save(os.path.join(d, n + ".png"), optimize=True)
    forms.icons(d); names = ABILITIES + ["grimoire", "helm", "chest", "legs", "boots", "mantle"] + forms.PIECES
    write_json(os.path.join(RP, "textures/item_texture.json"), {"resource_pack_name": "doomsday", "texture_name": "atlas.items", "texture_data": {f"doom:{n}": {"textures": f"textures/items/{n}"} for n in names}})
    # HUD glyph page E2: 16x16 cells of 16px. Row 0 power, row 1 dominion, row 2 status icons.
    im = Image.new("RGBA", (256, 256))
    dr = ImageDraw.Draw(im)

    def seg(col, row, fill, lit):
        x, y = col * 16, row * 16
        dr.rectangle((x, y + 3, x + 15, y + 12), fill="#0b120e"); dr.rectangle((x, y + 4, x + 15, y + 11), fill="#24302a")
        if lit: dr.rectangle((x, y + 4, x + lit - 1, y + 11), fill=fill); dr.rectangle((x, y + 4, x + lit - 1, y + 5), fill="#ffffff90")
        dr.rectangle((x + 15, y + 4, x + 15, y + 11), fill="#0b120e")
    for row, f in ((0, "#35ff7a"), (1, "#ffb52e")):
        for i, lit in enumerate((0, 8, 15)): seg(i, row, f, lit)

    def cell(c, fn): fn(c % 16 * 16, c // 16 * 16)
    mask = lambda f, e, t=None: (lambda x, y: (dr.polygon([(x + 2, y + 15), (x + 2, y + 5), (x + 5, y + 1), (x + 10, y + 1), (x + 13, y + 5), (x + 13, y + 15)], fill=f), dr.rectangle((x + 4, y + 5, x + 11, y + 13), fill="#b3babd" if t is None else t), dr.rectangle((x + 5, y + 7, x + 6, y + 8), fill=e), dr.rectangle((x + 9, y + 7, x + 10, y + 8), fill=e)))
    cell(32, mask("#16301f", "#0a7a35"))
    for i, (c, e) in enumerate((("#1f8b55", "#0a7a35"), ("#7a45b8", "#6a1fb0"), ("#d0702a", "#b05a00"))):
        cell(33 + i, mask(c, e)); cell(36 + i, mask("#3a3f3d", "#1a1d1c", "#5a605d"))
    cell(39, lambda x, y: (dr.rectangle((x + 3, y + 2, x + 12, y + 14), fill="#a9b0b6"), dr.rectangle((x + 2, y + 1, x + 13, y + 4), fill="#ffe08a"), dr.rectangle((x + 4, y + 6, x + 6, y + 7), fill="#0fae45"), dr.rectangle((x + 9, y + 6, x + 11, y + 7), fill="#0fae45"), dr.rectangle((x + 5, y + 10, x + 10, y + 12), fill="#15181b")))
    cell(40, lambda x, y: (dr.polygon([(x + 8, y + 1), (x + 14, y + 8), (x + 10, y + 8), (x + 10, y + 14), (x + 5, y + 14), (x + 5, y + 8), (x + 1, y + 8)], fill="#8affc0")))
    cell(41, lambda x, y: (dr.polygon([(x + 8, y + 1), (x + 14, y + 4), (x + 13, y + 10), (x + 8, y + 15), (x + 2, y + 10), (x + 1, y + 4)], fill="#2fd8a0"), dr.rectangle((x + 7, y + 4, x + 8, y + 11), fill="#e6fff6")))
    cell(42, lambda x, y: (dr.polygon([(x + 1, y + 4), (x + 5, y + 8), (x + 8, y + 2), (x + 11, y + 8), (x + 14, y + 4), (x + 13, y + 13), (x + 2, y + 13)], fill="#ffb52e")))
    cell(43, lambda x, y: (dr.line([(x + 2, y + 2), (x + 13, y + 13)], fill="#ff5a4a", width=2), dr.line([(x + 13, y + 2), (x + 2, y + 13)], fill="#ff5a4a", width=2)))
    os.makedirs(os.path.join(RP, "font"), exist_ok=True)
    im.save(os.path.join(RP, "font/glyph_E2.png"), optimize=True)


# ------------------------------------------------------------------ particles
def particle_atlas():
    N = 128
    a = np.zeros((N, N, 4), np.float32)

    def tile(tx, ty, s, fn):
        k = 2 if s == 16 or tx == 64 else 4                                      # 8x8 sprites like vanilla's, scaled up (the ring keeps 16)
        y, x = np.mgrid[0:s // k, 0:s // k]
        X, Y = (x + .5) * k / s * 2 - 1, (y + .5) * k / s * 2 - 1
        v = np.round(np.clip(fn(X, Y, x * k, y * k), 0, 1) * 5) / 5
        a[ty:ty + s, tx:tx + s, :3], a[ty:ty + s, tx:tx + s, 3] = 1, v.repeat(k, 0).repeat(k, 1)
    r = np.random.default_rng(4)
    tile(0, 0, 32, lambda X, Y, x, y: np.clip(1 - np.hypot(X, Y), 0, 1) ** 1.6)                                              # glow
    tile(32, 0, 16, lambda X, Y, x, y: np.maximum((np.abs(X) < .3) * (1.1 - np.abs(Y)), (np.abs(Y) < .3) * (1.1 - np.abs(X))))  # spark
    tile(48, 0, 16, lambda X, Y, x, y: (np.abs(X) + np.abs(Y) < .8) * 1.)                                         # shard
    tile(64, 0, 32, lambda X, Y, x, y: (np.abs(np.hypot(X, Y) - .84) < .16) * .8)  # ring
    tile(96, 0, 32, lambda X, Y, x, y: (1 - np.hypot(X, Y)) * 1.3 * (.6 + .4 * np.sin(x * .8 + np.sin(y * .7) * 2) * np.cos(y * .6)))  # smoke
    for i in range(8):                                                                                              # glyphs
        im = Image.new("L", (16, 16)); dr = ImageDraw.Draw(im)
        p = [(int(r.integers(2, 14)), int(r.integers(2, 14))) for _ in range(5)]
        dr.line(p, fill=255, width=1); dr.line([(8, 1), (8, 14)], fill=255) if i % 2 else dr.ellipse((3, 3, 12, 12), outline=255)
        a[32:48, i * 16:i * 16 + 16, :3] = 1; a[32:48, i * 16:i * 16 + 16, 3] = np.asarray(im) / 255
    for i in range(4):                                                                                              # crackle (jagged black-magic arcs)
        im = Image.new("L", (32, 32)); dr = ImageDraw.Draw(im); x, y = 16, 16
        for _ in range(3):
            q = [(16, 16)]
            ang = r.uniform(0, 6.28)
            for k in range(4):
                q.append((q[-1][0] + math.cos(ang) * 4 + r.uniform(-3, 3), q[-1][1] + math.sin(ang) * 4 + r.uniform(-3, 3)))
            dr.line(q, fill=255, width=1)
        a[48:80, i * 32:i * 32 + 32, :3] = 1; a[48:80, i * 32:i * 32 + 32, 3] = np.asarray(im) / 255
    os.makedirs(os.path.join(RP, "textures/particle"), exist_ok=True)
    Image.fromarray((a * 255).astype(np.uint8)).save(os.path.join(RP, "textures/particle/doom_fx.png"), optimize=True)


def particles():
    particle_atlas()
    AGE = "v.particle_age / v.particle_lifetime"

    def P(name, n, shape, life, speed, size, uv, uvs, motion=None, mat="particles_add", tint=None, alpha=f"1 - {AGE}", facing="lookat_xyz", spin=None, lit=False, collide=None, creation=None, wh=128):
        c = {"minecraft:emitter_rate_instant": {"num_particles": n}, "minecraft:emitter_lifetime_once": {"active_time": .1}, **shape, "minecraft:particle_lifetime_expression": {"max_lifetime": life}, "minecraft:particle_initial_speed": speed,
             "minecraft:particle_motion_dynamic": motion or {}, "minecraft:particle_appearance_billboard": {"size": size, "facing_camera_mode": facing, "uv": {"texture_width": wh, "texture_height": wh, "uv": uv, "uv_size": uvs}},
             "minecraft:particle_appearance_tinting": {"color": (tint or ["v.color.r", "v.color.g", "v.color.b"]) + [alpha]}}
        if creation:
            c["minecraft:emitter_initialization"] = {"creation_expression": creation}
        if spin:
            c["minecraft:particle_initial_spin"] = spin
        if lit:
            c["minecraft:particle_appearance_lighting"] = {}
        if collide:
            c["minecraft:particle_motion_collision"] = collide
        write_json(os.path.join(RP, f"particles/{name}.json"), {"format_version": "1.10.0", "particle_effect": {"description": {"identifier": "doom:" + name, "basic_render_parameters": {"material": mat, "texture": "textures/particle/doom_fx"}}, "components": c}})
    sph = lambda r, out="outwards", surf=False: {"minecraft:emitter_shape_sphere": {"radius": r, "direction": out, "surface_only": surf}}
    disc_ = lambda r, d="outwards", edge=False: {"minecraft:emitter_shape_disc": {"radius": r, "plane_normal": "y", "direction": d, "surface_only": edge}}
    grow = f"({AGE})"
    # v.color, v.count and v.size are always supplied by scripts/fx.js, which also enforces the budget.
    P("spark", "v.count", sph(.15), "math.random(.25, .55)", "math.random(3, 8) * v.size", ["(.1 + .06 * v.particle_random_1) * v.size * (1 - " + grow + " * .7)"] * 2, [32, 0], [16, 16], {"linear_acceleration": [0, -7, 0], "linear_drag_coefficient": 2.4})
    P("ember", "v.count", sph("v.size"), "math.random(.6, 1.3)", .3, ["(.05 + .05 * v.particle_random_2)"] * 2, [48, 0], [16, 16], {"linear_acceleration": ["math.random(-.6, .6)", 1.7, "math.random(-.6, .6)"], "linear_drag_coefficient": .6})
    P("glow", 1, {"minecraft:emitter_shape_point": {}}, "v.count * .05", 0, [f"v.size * (.5 + .5 * math.sqrt({AGE}))"] * 2, [0, 0], [32, 32], alpha=f"(1 - {AGE}) * .85")
    P("trail", "v.count", sph(.12), "math.random(.18, .36)", .2, ["(.2 - .14 * " + grow + ") * v.size"] * 2, [0, 0], [32, 32], {"linear_drag_coefficient": 1})
    P("rune", "v.count", {"minecraft:emitter_shape_sphere": {"radius": "v.size", "surface_only": True, "direction": ["0", "1", "0"]}}, "math.random(.6, 1.1)", "math.random(.3, 1)", ["(.13 + .06 * v.particle_random_3) * math.clamp(4 - 4 * " + grow + ", 0, 1)"] * 2, ["math.floor(v.particle_random_4 * 8) * 16", 32], [16, 16], mat="particles_blend", alpha=f"math.clamp(3 - 3 * {AGE}, 0, 1)")
    P("crackle", "v.count", sph("v.size * .7"), "math.random(.1, .22)", 0, ["(.3 + .3 * v.particle_random_1) * v.size"] * 2, ["math.floor(v.particle_random_2 * 4) * 32", 48], [32, 32], mat="particles_blend", tint=["v.particle_random_3 > .45 ? .02 : v.color.r", "v.particle_random_3 > .45 ? .04 : v.color.g", "v.particle_random_3 > .45 ? .03 : v.color.b"], alpha="1", spin={"rotation": "math.random(0, 360)"})
    P("ring", 1, {"minecraft:emitter_shape_point": {"offset": [0, .12, 0]}}, "v.count * .05", 0, [f"v.size * math.sqrt({AGE} + .02)"] * 2, [64, 0], [32, 32], facing="emitter_transform_xz")
    P("smoke", "v.count", sph("v.size * .3"), "math.random(.7, 1.5)", "math.random(.4, 1.4) * v.size", [f"(.25 + .5 * {AGE}) * v.size"] * 2, [96, 0], [32, 32], {"linear_acceleration": [0, .8, 0], "linear_drag_coefficient": 1.8}, mat="particles_blend", alpha=f".55 * (1 - {AGE})", lit=True, spin={"rotation": "math.random(0, 360)", "rotation_rate": "math.random(-40, 40)"})
    P("dust", "v.count", disc_("v.size * .3"), "math.random(.4, .8)", "v.size * math.random(2.2, 3.4)", [f"(.2 + .4 * {AGE}) * math.min(v.size * .5, 2)"] * 2, [96, 0], [32, 32], {"linear_acceleration": [0, 1.2, 0], "linear_drag_coefficient": 3.4}, mat="particles_blend", tint=[.62, .58, .52], alpha=f".5 * (1 - {AGE})", lit=True)
    P("shard", "v.count", sph("v.size * .3"), "math.random(.8, 1.6)", "math.random(3, 7) * math.sqrt(v.size)", ["(.06 + .1 * v.particle_random_1) * math.sqrt(v.size)"] * 2, [48, 0], [16, 16], {"linear_acceleration": [0, -14, 0], "linear_drag_coefficient": .4}, mat="particles_alpha", alpha="1", lit=True, spin={"rotation": "math.random(0, 360)", "rotation_rate": "math.random(-500, 500)"}, collide={"collision_radius": .05, "coefficient_of_restitution": .3, "collision_drag": 6})
    P("implode", "v.count", {"minecraft:emitter_shape_sphere": {"radius": "v.size", "surface_only": True, "direction": "inwards"}}, .45, "v.size * 2", ["(.16 - .1 * " + grow + ")"] * 2, [0, 0], [32, 32], alpha=f"math.clamp({AGE} * 3, 0, 1)")
    # One emitter lays v.count points along the segment (v.dx, v.dy, v.dz): lightning and tethers.
    P("bolt", "v.count", {"minecraft:emitter_shape_point": {"offset": ["v.dx * v.particle_random_1 + math.random(-.09, .09)", "v.dy * v.particle_random_1 + math.random(-.09, .09)", "v.dz * v.particle_random_1 + math.random(-.09, .09)"]}}, "math.random(.08, .2)", 0, ["v.size * (.6 + .6 * v.particle_random_2)"] * 2, [0, 0], [32, 32], alpha="1")


def texts():
    L = {"pack.name": "Doomsday: Sovereign of Latveria", "pack.description": "Play as Doctor Doom. Unofficial fan-made add-on."}
    ability = dict(emerald_ray="Emerald Ray", repulse="Gauntlet Repulse", missiles="Gauntlet Missiles", halt="Sovereign Halt", ward="Arcane Ward", unmake="Unmaking", rune_step="Rune Step", grimoire="Grimoire of Doom", helm="Mask of Doom", chest="Armor and Cloak of Doom", legs="Greaves of Doom", boots="Boots of Doom", mantle="Mantle of Doom", **forms.NAMES, **{"raise": "Raise the Sentinels"})
    for k, v in ability.items():
        L[f"item.doom:{k}"] = v
        L[f"item.doom:{k}.name"] = v
    ents = {**NAMES, "haazareth_emerald": "Haazareth Emerald", "haazareth_amethyst": "Haazareth Amethyst", "haazareth_heliodor": "Haazareth Heliodor", "sentinel": "Sentinel", "latverian_guard": "Latverian Guard", "throne": "Throne of Doom", "fx": "Arcane Effect", "world": "Approaching World", "anchor": "World Anchor", "shardling": "Shardling", "vehicle": "Hero Transport", "projectile": "Projectile"}
    for k, v in ents.items():
        L[f"entity.doom:{k}.name"] = v
        L[f"item.spawn_egg.entity.doom:{k}.name"] = f"Spawn {v}"
    L["action.hint.exit.doom:throne"] = "Tap jump to rise from the throne"
    os.makedirs(os.path.join(RP, "texts"), exist_ok=True)
    for pack in (RP, BP):
        os.makedirs(os.path.join(pack, "texts"), exist_ok=True)
        with open(os.path.join(pack, "texts/en_US.lang"), "w") as f:
            f.writelines(f"{k}={v}\n" for k, v in (L.items() if pack == RP else [(k, L[k]) for k in ("pack.name", "pack.description")]))
        write_json(os.path.join(pack, "texts/languages.json"), ["en_US"])


def pack_icon():
    im = Image.open(os.path.join(RP, "textures/items/helm.png")).resize((224, 224), Image.NEAREST)
    bg = np.zeros((256, 256, 4), np.float32)
    y, x = np.mgrid[0:256, 0:256]
    d = np.hypot(x - 128, y - 128) / 181
    bg[..., :3] = rgb("#1d5c3a") * (1 - d)[..., None] + rgb("#050a07") * d[..., None]
    bg[..., 3] = 1
    b = Image.fromarray((bg * 255).astype(np.uint8))
    b.alpha_composite(im, (16, 18))
    for p in (RP, BP):
        os.makedirs(p, exist_ok=True)
        b.save(os.path.join(p, "pack_icon.png"), optimize=True)


def build():
    worlds.motion(); forms.motion()          # anims.py clears its folder first, so this has to come after it
    entities(); attachables(); icons(); particles(); texts(); pack_icon()


if __name__ == "__main__":
    build()
    d = os.path.join(RP, "textures/items")
    ns = ABILITIES + ["grimoire", "helm", "chest", "legs", "boots", "mantle"] + forms.PIECES
    sh = Image.new("RGBA", (len(ns) * 72, 72 + 130 + 260), "#555b60")
    for i, n in enumerate(ns):
        sh.alpha_composite(Image.open(os.path.join(d, n + ".png")).resize((64, 64), 0), (i * 72 + 4, 4))
    sh.alpha_composite(Image.open(os.path.join(RP, "font/glyph_E2.png")).crop((0, 0, 256, 48)).resize((768, 144), 0), (0, 70))
    sh.alpha_composite(Image.open(os.path.join(RP, "textures/particle/doom_fx.png")).resize((256, 256), 0), (0, 210))
    sh.alpha_composite(Image.open(os.path.join(RP, "pack_icon.png")).resize((240, 240), 0), (300, 215))
    sh.save(os.path.join(ROOT, "build/preview/icons.png"))
