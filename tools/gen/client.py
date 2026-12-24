"""Resource pack definitions: client entities, render controllers, attachables, items, particles, HUD glyphs, text."""
import math, os
import numpy as np
from PIL import Image, ImageDraw
from core import *
from paint import *
from heroes import ROSTER
from misc import PROJ, HUES

AN = "animation.doom."
FX = ["telegraph", "portal", "dome", "incursion", "sigil", "beam"]
HUE_ORDER = list(HUES)
NAMES = dict(steve_rogers="Steve Rogers", thor="Thor", cyclops="Cyclops", magneto="Magneto", reed_richards="Reed Richards", sue_storm="Sue Storm", johnny_storm="Johnny Storm", ben_grimm="Ben Grimm", gambit="Gambit", shuri="Shuri, the Black Panther")
FLYERS = {"thor", "magneto", "sue_storm", "johnny_storm"}
ABILITIES = ["emerald_ray", "repulse", "missiles", "halt", "ward", "unmake", "rune_step", "raise"]


def client(ident, geo, tex, anims, animate, rc, egg=None, textures=None, geometry=None, scripts=None, locators=None):
    d = {"identifier": "doom:" + ident, "materials": {"default": "entity_emissive_alpha"},
         "textures": textures or {"default": tex}, "geometry": geometry or {"default": geo},
         "animations": {k: AN + v for k, v in anims.items()}, "scripts": {"animate": animate, **(scripts or {})}, "render_controllers": [rc]}
    if egg:
        d["spawn_egg"] = {"base_color": egg[0], "overlay_color": egg[1]}
    write_json(os.path.join(RP, f"entity/{ident}.entity.json"), {"format_version": "1.10.0", "minecraft:client_entity": {"description": d}})


def controllers():
    warn = {"r": "1.0", "g": "0.75", "b": "0.35", "a": "q.property('doom:charged') ? 0.18 + 0.16 * math.sin(q.life_time * 900) : 0"}
    base = lambda **k: {"geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"], **k}
    rc = {
        "controller.render.doom.basic": base(),
        "controller.render.doom.unit": base(overlay_color=warn),
        "controller.render.doom.armed": base(overlay_color=warn, part_visibility=[{"*": True}, {"mjolnir": "q.property('doom:armed')"}, {"stormbreaker": "q.property('doom:armed')"}]),
        "controller.render.doom.suit": base(),
        "controller.render.doom.suit_arms": base(part_visibility=[{"*": "!c.is_first_person"}, {"rightArm": True}, {"leftArm": True}]),
        "controller.render.doom.suit_hidden_fp": base(part_visibility=[{"*": "!c.is_first_person"}]),
        "controller.render.doom.sentinel": base(arrays={"textures": {"Array.skins": ["Texture.default", "Texture.damaged", "Texture.heavy"]}}, textures=["Array.skins[q.property('doom:variant')]"], overlay_color=warn, part_visibility=[
            {"*": True}, {"wreck": "q.property('doom:variant') == 1"}, {"eyes_green": "q.property('doom:allegiance') == 0 && !q.property('doom:dormant')"}, {"eyes_off": "q.property('doom:dormant')"},
            {"leftFore": "q.property('doom:variant') != 1"}, {"leftHand": "q.property('doom:variant') != 1"}, {"leftFingers": "q.property('doom:variant') != 1"}]),
        "controller.render.doom.fx": base(arrays={"textures": {"Array.hues": ["Texture." + h for h in HUE_ORDER]}, "geometries": {"Array.kinds": ["Geometry." + k for k in FX]}},
                                          geometry="Array.kinds[q.property('doom:kind')]", textures=["Array.hues[q.property('doom:hue')]"]),
        "controller.render.doom.projectile": base(arrays={"geometries": {"Array.kinds": ["Geometry." + k for k in PROJ]}}, geometry="Array.kinds[q.property('doom:kind')]"),
    }
    write_json(os.path.join(RP, "render_controllers/doom.render_controllers.json"), {"format_version": "1.8.0", "render_controllers": rc})


def entities():
    controllers()
    eggs = dict(emerald=("#1f6b45", "#aeb7ba"), amethyst=("#53307c", "#8f8ca0"), heliodor=("#a4561f", "#c98f45"))
    for k, e in eggs.items():
        client("haazareth_" + k, f"geometry.doom.haazareth_{k}", f"textures/entity/haazareth_{k}", dict(idle="haazareth.idle_" + k, look="hero.look"), ["idle", "look"], "controller.render.doom.basic", e)
    client("sentinel", "geometry.doom.sentinel", None, dict(idle="sentinel.idle", walk="sentinel.walk", dormant="sentinel.dormant"),
           [{"idle": "!q.property('doom:dormant')"}, {"walk": "!q.property('doom:dormant')"}, {"dormant": "q.property('doom:dormant')"}], "controller.render.doom.sentinel", ("#5b2f73", "#a9b0b6"),
           textures=dict(default="textures/entity/sentinel", damaged="textures/entity/sentinel_damaged", heavy="textures/entity/sentinel_heavy"))
    hero_eggs = dict(steve_rogers=("#1b1d21", "#a3222c"), thor=("#8e1a22", "#b7c0ca"), cyclops=("#1f3f7d", "#e0b02f"), magneto=("#7c1420", "#5b2f73"), reed_richards=("#dfe5ea", "#2c5d92"), sue_storm=("#3a78b5", "#e0c27a"),
                     johnny_storm=("#e2380f", "#ffe98a"), ben_grimm=("#c56f33", "#2c5d92"), gambit=("#5b3d28", "#ff4fa0"), shuri=("#17181d", "#c8b06a"))
    extra = dict(thor=("odin",), magneto=("scrap",), johnny_storm=("flames",), cyclops=("visor",))
    for h in ROSTER:
        an = dict(idle="hero.idle", look="hero.look", move="hero.move", air="hero.air", cape="hero.cape", hover="hero.hover", **{e: "hero." + e for e in extra.get(h, ())})
        air = "hover" if h in FLYERS else "air"
        cape = ["cape"] if h in ("thor", "magneto", "gambit") else []
        if not cape: an.pop("cape")
        an.pop("air" if air == "hover" else "hover")
        client(h, f"geometry.doom.{h}", f"textures/entity/hero_{h}", an, [{"idle": "!q.property('doom:airborne')"}, "look", *cape, {"move": "!q.property('doom:airborne')"}, {air: "q.property('doom:airborne')"}, *extra.get(h, ())], "controller.render.doom." + ("armed" if h in ("thor", "steve_rogers") else "unit"), hero_eggs[h])
    client("latverian_guard", "geometry.doom.latverian_guard", "textures/entity/latverian_guard", dict(idle="hero.idle", look="hero.look", move="hero.move", stance="guard.stance"), ["idle", "look", "move", "stance"], "controller.render.doom.unit", ("#2b4a35", "#5a646a"))
    client("throne", "geometry.doom.throne", "textures/entity/throne", {}, [], "controller.render.doom.basic")
    client("fx", None, None, {k: "fx." + k for k in ("scale", "telegraph", "sigil", "portal", "dome", "incursion", "beam")},
           [{"scale": "q.property('doom:kind') != 5"}] + [{k: f"q.property('doom:kind') == {i}"} for i, k in enumerate(FX)], "controller.render.doom.fx",
           textures={h: f"textures/entity/fx_{h}" for h in HUE_ORDER}, geometry={k: f"geometry.doom.fx_{k}" for k in FX})
    client("projectile", None, "textures/entity/projectiles", dict(aim="fx.aim", spin="fx.spin_y", tumble="fx.tumble"),
           [{"spin": "q.property('doom:kind') == 2"}, {"tumble": "q.property('doom:kind') == 1 || q.property('doom:kind') == 5"}, {"aim": "q.property('doom:kind') == 0 || q.property('doom:kind') == 3 || q.property('doom:kind') == 4 || q.property('doom:kind') == 6"}],
           "controller.render.doom.projectile", geometry={k: f"geometry.doom.p_{k}" for k in PROJ})


def attachables():
    for piece, layer, rc in (("helm", "helmet", "suit_hidden_fp"), ("chest", "chest", "suit_arms"), ("legs", "leg", "suit_hidden_fp"), ("boots", "boot", "suit_hidden_fp")):
        d = {"identifier": f"doom:{piece}", "materials": {"default": "entity_emissive_alpha", "enchanted": "entity_emissive_alpha"}, "textures": {"default": "textures/entity/doom_suit", "enchanted": "textures/misc/enchanted_item_glint"},
             "geometry": {"default": f"geometry.doom.{piece}"}, "scripts": {"parent_setup": f"variable.{layer}_layer_visible = 0.0;"}, "render_controllers": ["controller.render.doom." + rc]}
        if piece == "chest":
            d["animations"] = {"cloak": AN + "suit.cloak"}
            d["scripts"]["animate"] = ["cloak"]
        write_json(os.path.join(RP, f"attachables/{piece}.json"), {"format_version": "1.10.0", "minecraft:attachable": {"description": d}})
    # one focus model, recoloured per ability; a hovering core with a counter-rotating halo above the gauntlet
    hues = dict(emerald_ray=("#35ff7a", "#eafff0"), repulse=("#7fe9ff", "#ffffff"), missiles=("#ff9d3d", "#fff6de"), halt=("#ffe08a", "#fffdf0"), ward=("#2fd8a0", "#e6fff6"), unmake=("#2b3a30", "#6dffa6"), rune_step=("#8affc0", "#ffffff"), **{"raise": ("#b45cff", "#f6e6ff")}, grimoire=("#35ff7a", "#eafff0"))
    for a, (c, k) in hues.items():
        m = Model("focus_" + a, density=4, bounds=(2, 3, .8))
        m.bone("focus", (-6, 11, -2), binding="q.item_slot_to_bone_name(c.item_slot)")
        if a == "grimoire":
            m.bone("orb", (-6, 13, -3), "focus")
            cover, page = leather("#1d3b29"), flat("#e6dcc0", .06)
            for s in (-1, 1):
                m.cube("focus", (-6 + (0 if s > 0 else -5), 9.6, -6), (5, .7, 7), cover, rot=(0, 0, s * -14), pivot=(-6, 9.6, -3))
                m.cube("focus", (-6 + (.1 if s > 0 else -4.7), 10.3, -5.7), (4.6, .6, 6.4), page, faces={"up": runes(page, "#1c7a44", 3, 5, a=1)}, rot=(0, 0, s * -14), pivot=(-6, 9.6, -3))
            m.cube("orb", (-6.7, 13, -3.7), (1.4, 1.4, 1.4), glow(c, k))
        else:
            m.bone("orb", (-6, 8.4, -3), "focus")
            m.bone("halo", (-6, 8.4, -3), "focus")
            m.cube("orb", (-7.1, 7.3, -4.1), (2.2, 2.2, 2.2), glow(c, k))
            m.cube("orb", (-6.7, 7.7, -3.7), (1.4, 1.4, 1.4), glow(k, c), .5, rot=(45, 45, 0))
            for r in range(4):
                m.cube("halo", (-6.6, 8.2, -6.1), (1.2, .4, .5), glow(c, k), rot=(0, r * 90, 0), pivot=(-6, 8.4, -3))
        m.bake()
        m.save(f"models/entity/focus_{a}.geo.json", f"textures/entity/focus_{a}.png", [(f"geometry.doom.focus_{a}", None)])
        write_json(os.path.join(RP, f"attachables/{a}.json"), {"format_version": "1.10.0", "minecraft:attachable": {"description": {
            "identifier": f"doom:{a}", "materials": {"default": "entity_emissive_alpha", "enchanted": "entity_emissive_alpha"}, "textures": {"default": f"textures/entity/focus_{a}", "enchanted": "textures/misc/enchanted_item_glint"},
            "geometry": {"default": f"geometry.doom.focus_{a}"}, "animations": {"first": AN + "held.first", "third": AN + "held.third"},
            "scripts": {"animate": [{"first": "c.is_first_person"}, {"third": "!c.is_first_person"}]}, "render_controllers": ["controller.render.doom.basic"]}}})


# ------------------------------------------------------------------ icons (32x32, dark outline, readable at hotbar size)
def icons():
    d = os.path.join(RP, "textures/items")
    os.makedirs(d, exist_ok=True)
    S = 32

    def canvas():
        im = Image.new("RGBA", (S, S))
        return im, ImageDraw.Draw(im)

    def finish(im, name, ol=(8, 12, 10, 255)):
        a = np.asarray(im).copy()
        solid = a[..., 3] > 40
        o = np.zeros_like(solid)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            o |= np.roll(np.roll(solid, dx, 1), dy, 0)
        a[o & ~solid] = ol
        Image.fromarray(a).save(os.path.join(d, name + ".png"), optimize=True)
    G, L, K = "#35ff7a", "#d9ffe6", "#0f3a22"

    def medal(dr, rim, bg):
        dr.ellipse((1, 1, 30, 30), fill=rim); dr.ellipse((3, 3, 28, 28), fill=bg); dr.arc((3, 3, 28, 28), 200, 320, fill="#ffffff40")
    im, dr = canvas(); medal(dr, "#1c7a44", K); dr.polygon([(5, 27), (9, 20), (24, 5), (27, 8), (12, 23)], fill=G); dr.line([(8, 24), (25, 7)], fill=L, width=1); dr.polygon([(21, 4), (28, 4), (28, 11)], fill=L); finish(im, "emerald_ray")
    im, dr = canvas(); medal(dr, "#3f94a8", "#10313a")
    for r, c in ((11, "#2f7f94"), (8, "#7fe9ff"), (4, "#ffffff")): dr.arc((16 - r - 2, 16 - r, 16 + r - 2, 16 + r), -62, 62, fill=c, width=3)
    dr.rectangle((6, 13, 11, 19), fill="#aab4ba"); finish(im, "repulse")
    im, dr = canvas(); medal(dr, "#a8622a", "#33200f")
    for x, y in ((8, 14), (14, 9), (17, 17)): dr.polygon([(x, y + 8), (x + 6, y + 2), (x + 9, y - 1), (x + 8, y + 3), (x + 2, y + 9)], fill="#b9c2c8"); dr.rectangle((x - 1, y + 8, x + 1, y + 10), fill="#ff9d3d")
    finish(im, "missiles")
    im, dr = canvas(); medal(dr, "#b8923f", "#3a2f12"); dr.rounded_rectangle((11, 14, 21, 25), 2, fill="#b3babd")
    for i, h in enumerate((9, 7, 7, 9)): dr.rectangle((11 + i * 3, h, 12 + i * 3, 15), fill="#d4dadd")
    dr.line([(9, 19), (11, 21)], fill="#d4dadd", width=2); dr.ellipse((14, 17, 18, 21), fill="#ffe08a"); finish(im, "halt")
    im, dr = canvas(); medal(dr, "#1c8a68", "#0d3329"); dr.polygon([(16, 5), (25, 9), (24, 19), (16, 27), (8, 19), (7, 9)], fill="#2fd8a0"); dr.polygon([(16, 8), (22, 11), (21, 18), (16, 23), (11, 18), (10, 11)], fill="#0f4a3a"); dr.line([(16, 10), (16, 21)], fill="#e6fff6", width=2); dr.line([(12, 14), (20, 14)], fill="#e6fff6", width=2); finish(im, "ward")
    im, dr = canvas(); medal(dr, "#46554b", "#0b100d"); dr.ellipse((8, 8, 23, 23), outline=G, width=2); dr.line([(7, 7), (25, 25)], fill="#0b100d", width=5); dr.line([(8, 8), (24, 24)], fill=L, width=1)
    for p in ((13, 6), (22, 14), (9, 20), (18, 24)): dr.rectangle((*p, p[0] + 2, p[1] + 2), fill="#6dffa6")
    finish(im, "unmake")
    im, dr = canvas(); medal(dr, "#2c9d63", "#0f3324"); dr.ellipse((9, 5, 22, 26), fill="#8affc0"); dr.ellipse((11, 7, 20, 24), fill="#0a2418"); dr.polygon([(3, 15), (12, 12), (12, 14), (18, 14), (18, 17), (12, 17), (12, 19)], fill="#ffffff"); finish(im, "rune_step")
    im, dr = canvas(); medal(dr, "#6d3b9c", "#231233"); dr.rectangle((11, 7, 20, 16), fill="#a9b0b6"); dr.rectangle((10, 6, 21, 8), fill="#ffe08a"); dr.rectangle((12, 10, 14, 11), fill=G); dr.rectangle((17, 10, 19, 11), fill=G); dr.rectangle((13, 13, 18, 14), fill="#15181b"); dr.rectangle((7, 17, 24, 23), fill="#5b2f73"); dr.rectangle((14, 18, 17, 21), fill="#ff9d3d"); dr.line([(4, 25), (27, 25)], fill=G, width=2); finish(im, "raise")
    im, dr = canvas(); dr.rounded_rectangle((5, 3, 27, 29), 2, fill="#1d3b29"); dr.rectangle((7, 4, 8, 28), fill="#0f2417"); dr.rectangle((24, 26, 26, 28), fill="#b8923f"); dr.rectangle((24, 4, 26, 6), fill="#b8923f"); dr.rectangle((10, 8, 23, 23), fill="#98a1a6"); dr.rectangle((11, 9, 22, 22), fill="#7f888d")
    dr.polygon([(11, 12), (16, 14), (15, 16), (11, 15)], fill="#06120a"); dr.polygon([(22, 12), (17, 14), (18, 16), (22, 15)], fill="#06120a"); dr.rectangle((12, 13, 14, 14), fill=G); dr.rectangle((19, 13, 21, 14), fill=G); dr.rectangle((13, 19, 20, 20), fill="#0a0d0c"); finish(im, "grimoire")
    im, dr = canvas(); dr.polygon([(4, 28), (4, 9), (10, 3), (21, 3), (27, 9), (27, 28)], fill="#16301f"); dr.rectangle((8, 8, 23, 27), fill="#98a1a6"); dr.rectangle((8, 8, 23, 11), fill="#b3babd"); dr.polygon([(9, 13), (15, 15), (14, 18), (9, 16)], fill="#0a0d0c"); dr.polygon([(22, 13), (16, 15), (17, 18), (22, 16)], fill="#0a0d0c"); dr.rectangle((10, 14, 13, 15), fill=G); dr.rectangle((18, 14, 21, 15), fill=G); dr.rectangle((11, 22, 20, 24), fill="#0a0d0c"); dr.line([(15, 16), (15, 20)], fill="#d4dadd", width=2); finish(im, "helm")
    im, dr = canvas(); dr.polygon([(3, 7), (11, 4), (20, 4), (28, 7), (28, 29), (3, 29)], fill="#16301f"); dr.rectangle((9, 7, 22, 26), fill="#24472f"); dr.rectangle((10, 8, 21, 16), fill="#8b949a"); dr.rectangle((9, 19, 22, 21), fill="#3a2a1c"); dr.ellipse((13, 17, 18, 22), fill="#e2c46c"); dr.ellipse((6, 5, 11, 10), fill="#b8923f"); dr.ellipse((20, 5, 25, 10), fill="#b8923f"); dr.line([(10, 8), (21, 8)], fill="#e2c46c"); finish(im, "chest")
    im, dr = canvas(); dr.rectangle((7, 4, 24, 9), fill="#24472f"); dr.rectangle((7, 9, 14, 28), fill="#5b656b"); dr.rectangle((17, 9, 24, 28), fill="#5b656b"); dr.rectangle((7, 11, 14, 17), fill="#8b949a"); dr.rectangle((17, 11, 24, 17), fill="#8b949a"); dr.rectangle((8, 20, 13, 23), fill="#a7b0b5"); dr.rectangle((18, 20, 23, 23), fill="#a7b0b5"); finish(im, "legs")
    im, dr = canvas()
    for x in (4, 18): dr.rectangle((x + 2, 7, x + 9, 22), fill="#8b949a"); dr.rectangle((x + 1, 6, x + 10, 8), fill="#c2c9cb"); dr.rectangle((x - 1, 21, x + 9, 27), fill="#6b7479"); dr.rectangle((x + 8, 24, x + 10, 26), fill=G)
    finish(im, "boots")
    im, dr = canvas(); dr.polygon([(16, 2), (22, 6), (27, 28), (16, 30), (5, 28), (10, 6)], fill="#16301f"); dr.polygon([(16, 8), (20, 10), (22, 27), (16, 28), (10, 27), (12, 10)], fill="#24472f"); dr.ellipse((8, 7, 14, 13), fill="#b8923f"); dr.ellipse((18, 7, 24, 13), fill="#b8923f"); dr.line([(13, 10), (19, 10)], fill="#e2c46c", width=1); dr.ellipse((14, 16, 18, 20), fill=G); finish(im, "mantle")
    names = ABILITIES + ["grimoire", "helm", "chest", "legs", "boots", "mantle"]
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
        y, x = np.mgrid[0:s, 0:s]
        X, Y = (x + .5) / s * 2 - 1, (y + .5) / s * 2 - 1
        v = np.clip(fn(X, Y, x, y), 0, 1)
        a[ty:ty + s, tx:tx + s, :3], a[ty:ty + s, tx:tx + s, 3] = 1, np.round(v * 6) / 6
    r = np.random.default_rng(4)
    tile(0, 0, 32, lambda X, Y, x, y: np.clip(1 - np.hypot(X, Y), 0, 1) ** 1.6)                                              # glow
    tile(32, 0, 16, lambda X, Y, x, y: np.maximum(1 - np.abs(X) * 6 - np.abs(Y), 1 - np.abs(Y) * 6 - np.abs(X)))  # spark
    tile(48, 0, 16, lambda X, Y, x, y: (np.abs(X) + np.abs(Y) < .8) * 1.)                                         # shard
    tile(64, 0, 32, lambda X, Y, x, y: (np.abs(np.hypot(X, Y) - .82) < .14) * (1 - np.abs(np.hypot(X, Y) - .82) * 5))  # ring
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
    ability = dict(emerald_ray="Emerald Ray", repulse="Gauntlet Repulse", missiles="Gauntlet Missiles", halt="Sovereign Halt", ward="Arcane Ward", unmake="Unmaking", rune_step="Rune Step", grimoire="Grimoire of Doom", helm="Mask of Doom", chest="Armor and Cloak of Doom", legs="Greaves of Doom", boots="Boots of Doom", mantle="Mantle of Doom", **{"raise": "Raise the Sentinels"})
    for k, v in ability.items():
        L[f"item.doom:{k}"] = v
        L[f"item.doom:{k}.name"] = v
    ents = {**NAMES, "haazareth_emerald": "Haazareth Emerald", "haazareth_amethyst": "Haazareth Amethyst", "haazareth_heliodor": "Haazareth Heliodor", "sentinel": "Sentinel", "latverian_guard": "Latverian Guard", "throne": "Throne of Doom", "fx": "Arcane Effect", "projectile": "Projectile"}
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
    entities(); attachables(); icons(); particles(); texts(); pack_icon()


if __name__ == "__main__":
    build()
    d = os.path.join(RP, "textures/items")
    ns = ABILITIES + ["grimoire", "helm", "chest", "legs", "boots", "mantle"]
    sh = Image.new("RGBA", (len(ns) * 72, 72 + 130 + 260), "#555b60")
    for i, n in enumerate(ns):
        sh.alpha_composite(Image.open(os.path.join(d, n + ".png")).resize((64, 64), 0), (i * 72 + 4, 4))
    sh.alpha_composite(Image.open(os.path.join(RP, "font/glyph_E2.png")).crop((0, 0, 256, 48)).resize((768, 144), 0), (0, 70))
    sh.alpha_composite(Image.open(os.path.join(RP, "textures/particle/doom_fx.png")).resize((256, 256), 0), (0, 210))
    sh.alpha_composite(Image.open(os.path.join(RP, "pack_icon.png")).resize((240, 240), 0), (300, 215))
    sh.save(os.path.join(ROOT, "build/preview/icons.png"))
