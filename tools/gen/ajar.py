"""Ajar: the second add-on. Run with PACK=Ajar. It borrows this repository's builders, then renames everything it wrote:
no identifier and no file path is shared with Doomsday, so both can be active in one world without overriding each other."""
import json, math, os, re, shutil, subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
import core
assert core.PACK == "Ajar", "run with PACK=Ajar"
from core import BP, ROOT, RP, write_json
for d in (RP, BP + "/entities", BP + "/items", BP + "/recipes", BP + "/scripts/core", BP + "/scripts/units", BP + "/scripts/ui/cinema.js"):      # generated folders only; hand-written scripts stay
    if os.path.basename(d) == "units" or d.endswith(".js"): continue
    shutil.rmtree(d, ignore_errors=True)
import ajar_models as M
import anims, behavior as B, client as C, misc, sound
from anims import A, ACTS, CALM, FIGHT, act, fly, live, loop, num
from paint import rgb

VERSION = [1, 0, 0]
UUID = dict(bp="5f0c1f8e-2b7a-4b0e-9a55-6a3f1c7de201", bpd="0b8d6f0a-7f43-4c53-8c0b-1f0a9b6e4202", bps="c4b7a2de-91c6-4f8e-b0f3-7d2e5a9c1203", rp="e27d9b44-3c58-4e7f-8d16-90b4f2a7c204", rpm="7a61c0d3-5e2f-4a9b-b7c8-2e4d8f1b6205")
KIN, DOORS, SHOT = M.KIN, M.DOORS, M.SHOT
NAMES = dict(bellwether="Bellwether", winterfold="Winterfold", blackfleece="Blackfleece", thistledown="Thistledown", old_ram="The Old Ram", clockfold="Clockfold", pell_quarry="Pell Quarry", mother_tansy="Mother Tansy")
ITEMS = dict(latchkey="Latchkey", doorstep="Doorstep", exile="Trapdoor", answer="Answering Door", slam="Slam", knock="Knock", ring="Key Ring", hat="Doorwright's Hat", coat="Doorwright's Coat")
KEYS = ["doorstep", "exile", "answer", "slam", "knock"]
FLYERS = {"bellwether", "winterfold", "blackfleece", "thistledown"}
GENERIC = ["arrive", "punch", "hook", "uppercut", "kick", "slam", "throw", "volley", "cast", "burst", "channel", "guard", "spin", "pounce", "vault", "rush", "ascend", "claw", "rally", "boost", "catch", "summon", "hurt", "stagger", "defeat", "talk", "point", "defy"]


# ------------------------------------------------------------------ animation
def motion():
    H = "hero"; WB = dict(BD=(0, 1.6, 90, 0), RA=(0, 3, 90, 20), LA=(0, 3, 90, 60), WP=(1, .3, 90, 0)); WC = dict(BD=(0, 1, 70, 0), RA=((0, 2, 70, 0), (2, 1, 50, 0)), LA=((0, 2, 70, 90), (2, 1, 50, 90)), HD=(1, 7, 19, 0))
    crook = "RA -30 0 12; RF -40; LA 4 0 -10; LF -20; RL 0 0 3; LL 2 0 -3"; crook_f = "BD 8 20; HD -6 -20; RA -40 0 30; RF -50; LA -70 26; LF -40; RL 18 0 5; RS 18; LL -26 0 -4; LS 24; WP 0 -1 0"
    calm = dict(bellwether=crook, winterfold="RA -20 0 10; RF -60; LA -40 30; LF -80; RL 0 0 2; LL 0 0 -2; HD 6", blackfleece="RA 10 0 24; RF -20; LA 16 0 -30; LF -80 0 0; BD -4; HD 8; RL 0 0 6; LL 0 0 -6", thistledown="RA 20 0 30; RF -30; LA 20 0 -30; LF -30; RL 10 0 3; LL -10 0 -3; BD 6; HD -4 0 8", old_ram="RA -6 0 16; RF -24; LA -6 0 -16; LF -24; BD 12; HD -4; RL 0 0 8; LL 0 0 -8", clockfold="RA 0 0 6; RF -90; LA 0 0 -6; LF 0; RL 0; LL 0", pell_quarry="RA -14 0 14; RF -20; LA -50 40; LF -70; RL 0 0 6; LL 0 0 -6", mother_tansy="RA -30 0 10; RF -70; LA -20 0 -30; LF -60; RL 0; LL 0; HD 4")
    fight = dict(bellwether=crook_f, winterfold="BD 0 -8; HD 0 8; RA -80 0 16; RF -20; LA -20 0 -30; LF -50; RL 8 0 3; LL -10 0 -3", blackfleece="BD 22 -18; HD -16 18; RA -60 0 50; RF -30; LA -50 0 -40; LF -50; RL 26 0 6; RS 30; LL -36 0 -5; LS 40; WP 0 -2 0", thistledown="BD 20 10; HD -16 -10; RA 40 0 30; RF -50; LA 40 0 -30; LF -50; RL 30; RS 40; LL -40; LS 50; WP 0 -2 0", old_ram="BD 26 -8; HD -14 8; RA -30 0 34; RF -50; LA -30 0 -34; LF -50; RL 16 0 10; RS 20; LL -22 0 -10; LS 24; WP 0 -1 0", clockfold="BD 0 -20; HD 0 20; RA -90 0 0; RF 0; LA 20 0 -10; LF -90; RL 10; LL -10", pell_quarry="BD 12 24; HD -10 -24; RA -50 0 40; RF -40; LA -60 30; LF -50; RL 18 0 8; RS 16; LL -24 0 -7; LS 22; WP 0 -1 0", mother_tansy="BD 4 14; HD -4 -14; RA -70 0 14; RF -20; LA -90 0 -40; LF -30; RL 6; LL -8")
    for k in KIN: loop(f"{H}.calm_{k}", calm[k], **WC); loop(f"{H}.fight_{k}", fight[k], **WB)
    fly("shepherd", 60, "RA -30 0 26; LA 20 0 -30; RL 14 0 3; LL 26 0 -3; RF -30; LF -20; RS 16; LS 34"); fly("frost", 24, "RA -20 0 40; LA -20 0 -40; RL 4 0 1; LL 12 0 -1; RF -40; LF -40; RS 4; LS 16"); fly("burr", 70, "RA 60 0 20; LA 60 0 -20; RL 30 0 3; LL 40 0 -3; RF -10; LF -10; RS 40; LS 50")
    fs = "math.clamp(q.modified_move_speed * 1.2, 0, 1)"; S = lambda i, a, b: f"{a} + {b} * math.max(v.run, v.air * {fs}) + math.sin(q.life_time * 60 - {i * 50}) * (2 + 4 * v.run + 3 * v.air) + math.clamp(-q.vertical_speed * 3, -6, 40)"
    live(H + ".wool", cape_a=dict(r=[S(0, 4, 40), 0, 0]), cape_b=dict(r=[S(1, 3, 16), 0, 0]))
    live(H + ".leaves", leaf_r=dict(r=[0, "-20 - 30 * v.air + math.sin(q.life_time * 1500) * 34 * v.air", 0]), leaf_l=dict(r=[0, "20 + 30 * v.air - math.sin(q.life_time * 1500) * 34 * v.air", 0]), cape_a=dict(r=[S(0, 4, 40), 0, 0]), cape_b=dict(r=[S(1, 3, 16), 0, 0]))
    live(H + ".gear", gear=dict(r=[0, 0, "math.floor(q.life_time * 2) * 45 + math.min(math.mod(q.life_time * 2, 1) * 6, 1) * 45"]))
    live(H + ".load", load=dict(r=["math.sin(q.life_time * 80) * (6 + 10 * v.run)", 0, "math.cos(q.life_time * 66) * 5"]))
    live(H + ".bees", bees=dict(r=[0, "q.life_time * (70 + 160 * v.glow)", 0], p=[0, "math.sin(q.life_time * 90) * 2", 0]), skirt=dict(r=["math.sin(q.life_time * 70) * 2 * v.run", 0, "math.cos(q.life_time * 90) * 3 * v.run"]), **{f"bee{i}": dict(p=[f"math.sin(q.life_time * {200 + i * 31}) * 3", f"math.sin(q.life_time * {260 + i * 17}) * 3", f"math.cos(q.life_time * {180 + i * 23}) * 3"]) for i in range(7)})
    P = anims.doom; fp = anims.push      # the Doorwright's own gestures, on the player's skeleton
    P("turnkey", [(0, ""), (3, "RA -84 -10; BD 4 14; HD 0 -14"), (5, "~ RA -84 -10 70", "!"), (8, "~ RA -70 -30 60; LA -60 20; BD 14 -10; HD -4 10"), (14, "")], fp=fp(5, 3, 5, -5))
    P("drop", [(0, ""), (4, "RA -150 0 10; LA -150 0 -10; HD -10; BD -8"), (7, "RA -30 0 20; LA -30 0 -20; BD 24; HD 6; WP 0 -2 0; RL 16; LL -16", "!"), (12, "~ BD 20"), (18, "")], fp=fp(7, 2, -4, -4))
    P("hold", [(0, ""), (3, "RA -92 14; LA -92 -14; RL 18; LL -18; BD 10; HD -8", "!"), (26, "~ RA -88 14; LA -88 -14; BD 13"), (32, "")], fp=[(0, (0, 0, 0)), (3, (4, 4, -6)), (26, (4, 4, -5)), (32, (0, 0, 0))])
    P("shut", [(0, ""), (5, "RA -80 60; LA -80 -60; BD -10; HD 8"), (9, "~ RA -84 66; LA -84 -66; BD -12"), (11, "RA -86 -18; LA -86 18; BD 16; HD -10; RL 14; LL -14", "!"), (15, "~ BD 13"), (21, "")], fp=[(0, (0, 0, 0)), (9, (7, 4, 1)), (11, (-6, 4, -7)), (16, (-5, 3, -5)), (21, (0, 0, 0))])
    P("hall", [(0, ""), (6, "RA -40 0 90; LA -40 0 -90; HD -16; BD -10; WP 0 1 0"), (20, "~ RA -30 0 100; LA -30 0 -100"), (34, "~ RA -40 0 90; LA -40 0 -90"), (40, "RA -90 -14; LA -90 14; BD 18; HD -10; WP 0 -1 0", "!"), (46, "~ BD 14"), (54, "")], fp=[(0, (0, 0, 0)), (6, (6, 8, 0)), (34, (6, 9, 0)), (40, (-5, 4, -8)), (54, (0, 0, 0))])
    P("rap", [(0, ""), (3, "RA -100 0 0; HD 4; BD 4"), (5, "~ RA -86", "!"), (8, "~ RA -104"), (10, "~ RA -86", "!"), (13, "~ RA -104"), (15, "~ RA -86", "!"), (22, "")], fp=[(0, (0, 0, 0)), (3, (0, 5, 1)), (5, (0, 5, -5)), (8, (0, 5, 1)), (10, (0, 5, -5)), (13, (0, 5, 1)), (15, (0, 5, -5)), (22, (0, 0, 0))])
    live("door.stand", root=dict(s="v.size"), tilt=dict(r=["-q.property('doom:tilt')", 0, 0], p=[0, 0, "math.sin(q.property('doom:tilt')) * -17"]), leaf=dict(r=[0, "v.open * 112", 0]), far=dict(s=[1, 1, 1]))
    keep = {"animation.doom.hero." + n for n in GENERIC + ["look", "run", "hover_shepherd", "hover_frost", "hover_burr", "wool", "leaves", "gear", "load", "bees"] + [f"{a}_{k}" for a in ("calm", "fight") for k in KIN]} | {"animation.doom.door.stand"} | {"animation.doom.player." + n for n in ("turnkey", "drop", "hold", "shut", "hall", "rap")} | {f"animation.doom.fx.{n}" for n in ("scale", "telegraph", "sigil", "portal", "dome", "incursion", "beam", "aim", "spin_y")}
    write_json(f"{RP}/animations/ajar.animation.json", {"format_version": "1.8.0", "animations": {k: v for k, v in A.items() if k in keep}})
    os.makedirs(BP + "/scripts/core", exist_ok=True)
    with open(BP + "/scripts/core/acts.js", "w") as f: f.write("// Generated by tools/gen/ajar.py: act name -> [slot in ajar:act, length in ticks].\n/** @type {Record<string, [number, number]>} */\nexport const ACTS = {\n" + "".join(f'  "hero.{n}": [{ACTS["hero"][n][0]}, {ACTS["hero"][n][1]}],\n' for n in GENERIC) + "};\n")


# ------------------------------------------------------------------ resource pack
def client():
    warn = {"r": "1.0", "g": "0.75", "b": "0.35", "a": "q.property('doom:charged') ? 0.18 + 0.16 * math.sin(q.life_time * 900) : 0"}; base = lambda **k: {"geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Texture.default"], **k}
    pick = lambda names, geo=True: dict(arrays={"textures": {"Array.skins": ["Texture." + k for k in names]}}, textures=["Array.skins[q.property('doom:kind')]"])
    write_json(f"{RP}/render_controllers/ajar.render_controllers.json", {"format_version": "1.8.0", "render_controllers": {"controller.render.doom.basic": base(), "controller.render.doom.unit": base(overlay_color=warn), "controller.render.doom.door": base(**pick(DOORS), part_visibility=[{"*": True}, {"far": "v.open > .02"}]),
        "controller.render.doom.shot": base(arrays={"geometries": {"Array.kinds": ["Geometry." + k for k in SHOT]}}, geometry="Array.kinds[q.property('doom:kind')]"),
        "controller.render.doom.fx": base(arrays={"textures": {"Array.hues": ["Texture." + h for h in C.HUE_ORDER]}, "geometries": {"Array.kinds": ["Geometry." + k for k in C.FX]}}, geometry="Array.kinds[q.property('doom:kind')]", textures=["Array.hues[q.property('doom:hue')]"], ignore_lighting=True)}})
    eggs = dict(bellwether=("#f3ead6", "#b4472e"), winterfold=("#dcecf6", "#3b5f8f"), blackfleece=("#23202a", "#d8a53a"), thistledown=("#b48ad8", "#7fae4a"), old_ram=("#8d8a84", "#7c8a5a"), clockfold=("#d8b04c", "#7dffea"), pell_quarry=("#d9cbb0", "#8a5f38"), mother_tansy=("#e8bb4a", "#3a3f36"))
    live_ = dict(thistledown="leaves", clockfold="gear", pell_quarry="load", mother_tansy="bees"); hover = dict(winterfold="frost", thistledown="burr"); ctl = anims.controller("act", "hero", GENERIC)
    for k in KIN:
        an = {**{n: "hero." + n for n in GENERIC}, "calm": "hero.calm_" + k, "fight": "hero.fight_" + k, "run": "hero.run", "look": "hero.look", "hover": "hero.hover_" + hover.get(k, "shepherd"), "live": "hero." + live_.get(k, "wool")}
        C.client(k, f"geometry.doom.{k}", f"textures/entity/{k}", an, [{"look": "1 - v.busy * .5"}, {"calm": "(1 - v.busy) * (1 - v.fight) * (1 - v.air) * (1 - v.run)"}, {"fight": "(1 - v.busy) * v.fight * (1 - v.air) * (1 - v.run)"}, {"run": "v.run * (1 - v.busy * .75)"}, {"hover": "v.air * (1 - v.busy * .8)"}, "acts", "live"], "controller.render.doom.unit", eggs[k], scripts=C.smooth(), acts="act")
    write_json(f"{RP}/animation_controllers/ajar.animation_controllers.json", {"format_version": "1.10.0", "animation_controllers": ctl})
    ease = lambda v, to, k: f"v.{v} = v.{v} + (({to}) - v.{v}) * math.min(q.delta_time * {k}, 1);"
    C.client("door", "geometry.doom.door", None, dict(stand="door.stand"), ["stand"], "controller.render.doom.door", textures={k: f"textures/entity/door_{k}" for k in DOORS}, scripts={"initialize": ["v.open = 0; v.size = .05;"], "pre_animation": [ease("open", "q.property('doom:open')", 9), ease("size", "q.property('doom:size')", 12)]})
    C.client("projectile", None, "textures/entity/shots", dict(aim="fx.aim", spin="fx.spin_y"), ["aim", {"spin": "q.property('doom:kind') == 3"}], "controller.render.doom.shot", geometry={k: f"geometry.doom.p_{k}" for k in SHOT})
    C.client("fx", None, None, {k: "fx." + k for k in ("scale", "telegraph", "sigil", "portal", "dome", "incursion", "beam")}, [{"scale": "q.property('doom:kind') != 5"}] + [{k: f"q.property('doom:kind') == {i}"} for i, k in enumerate(C.FX)], "controller.render.doom.fx", textures={h: f"textures/entity/fx_{h}" for h in C.HUE_ORDER}, geometry={k: f"geometry.doom.fx_{k}" for k in C.FX}, material="slime_outer")
    misc.fx(); C.particles(); costume(); icons(); texts()


def costume():
    """A hat and coat for whoever wants them. Ordinary armour items: never forced on, never in the way of another add-on's suit."""
    from doom import player_bones
    from pixel import Grid, Pal, Pix, grid, paint, solid
    p = Pal(hard="cg", c="#4a2f52", C="c1", d="c-1.3", l="#e6d3a8", g="#d9a63c", G="g1", k="#1a1220", y="#ffd88a*", r="#8f3d3a"); m = Pix("wright", (4, 4, 1.5)); player_bones(m); H, B_ = dict(tag="hat"), dict(tag="coat")
    m.box("head", (-7, 31, -7), (14, 1, 14), "c", p, **H); m.box("head", (-4.5, 32, -4.5), (9, 7, 9), "c", p, **H); m.box("head", (-4.8, 32, -4.8), (9.6, 2, 9.6), "r", p, **H); m.box("head", (-1.5, 33, -5.4), (3, 4, 1), "g", p, **H); m.box("head", (-.5, 34, -5.7), (1, 2, .5), "k", p, **H); m.box("head", (-3.5, 39, -3.5), (7, 1, 7), "C", p, **H)
    f = ["cClllLCc".replace("L", "l"), "ccdlldcc", "cCcgkcCc", "ccckkccc", "cCcgkcCc", "ccckkccc", "cCcgkcCc", "ccckkccc", "rrrggrrr", "cCckkcCc", "ccckkccc", "dddkkddd"]
    m.skin("body", (-4, 12, -2), (8, 12, 4), Grid([a[:4] + a + a[4:] + a.replace("k", "c").replace("g", "c").replace("l", "c") for a in f]), p, inflate=.5, **B_); m.box("body", (-5.4, 21, -3), (10.8, 3, 6), "C", p, **B_)
    m.skin("rightArm", (-8, 12, -2), (4, 12, 4), Grid([r * 4 for r in ["cCCc", "cccc", "cCcc", "cccc", "dccd", "cccc", "cCcc", "gggg", "llll", "dlld", "....", "...."]]), p, inflate=.45, mirror="leftArm", **B_)
    for n, x in (("tail_r", -5), ("tail_l", .4)):
        m.bone(n, (0, 12, 2.6), "body"); g = grid(5, 11, "c"); g.rect(0, 0, 1, 11, "C"); g.rows(10, 11, "g"); m.cube(n, (x, 1, 2.4), (5, 11, 1), solid("d", p), faces={"south": paint(g, p), "north": solid("d", p)}, **B_)
    for i in range(3): m.box("body", (2.4 + i * 1.1, 8 - i, -3.4), (.7, 4, .7), "gGg"[i], p, **B_)
    m.bake(); m.save("models/entity/wright.geo.json", "textures/entity/wright.png", [("geometry.doom.wright", None), ("geometry.doom.hat", "hat"), ("geometry.doom.coat", "coat")])
    for piece, layer in (("hat", "helmet"), ("coat", "chest")):
        write_json(f"{RP}/attachables/{piece}.json", {"format_version": "1.10.0", "minecraft:attachable": {"description": {"identifier": f"doom:{piece}", "materials": {"default": "entity_emissive_alpha", "enchanted": "entity_emissive_alpha"}, "textures": {"default": "textures/entity/wright", "enchanted": "textures/misc/enchanted_item_glint"},
            "geometry": {"default": f"geometry.doom.{piece}"}, "scripts": {"parent_setup": f"variable.{layer}_layer_visible = 0.0;"}, "render_controllers": ["controller.render.doom.basic"]}}})


def icons():
    """Every power is a key; its bow shows what it does, so the hotbar can be read by shape as well as colour."""
    d = RP + "/textures/items"; os.makedirs(d, exist_ok=True); bow = dict(
        doorstep=(["..aaaaaa", ".aabbbba", ".abwwwba", ".abwkwba", ".abwwwba", ".abwwwba", ".aabbbba", "..aaaaaa"], "#d9a63c", "#8a5a34"), exile=(["..aaaaaa", ".aabbbba", ".abkkkba", ".abkwkba", ".abkwkba", ".abkkkba", ".aabbbba", "..aaaaaa"], "#5f93c8", "#22344f"),
        answer=(["..aaaaaa", ".aawaawa", ".abwbbwa", ".abbwwba", ".abbwwba", ".abwbbwa", ".aawaawa", "..aaaaaa"], "#e8bb4a", "#7a4a1e"), slam=(["..aaaaaa", ".aabkbba", ".abbkbba", ".abbkbba", ".abbkbba", ".abbkbba", ".aabkbba", "..aaaaaa"], "#d0483a", "#5a1f1a"),
        knock=(["..aaaaaa", ".aawwwwa", ".aw.aa.w".replace(".", "b"), ".awbkkbw", ".awbkkbw", ".aawwwwa", ".aabbbba", "..aaaaaa"], "#b48ad8", "#4a2f52"), latchkey=(["..aaaaaa", ".aabbbba", ".abbbbba", ".abbkbba", ".abbkbba", ".abbbbba", ".aabbbba", "..aaaaaa"], "#ffd88a", "#a8763a"))
    for n, (art, a, b) in bow.items():
        im = np.zeros((16, 16, 4), np.float32); ink = dict(a=a, b=b, w="#fff6dc", k="#17101c")
        for y, r in enumerate(art):
            for x, c in enumerate(r[:8]):
                if c != ".": im[y, x + 7] = (*rgb(ink[c]), 1)
        for i in range(7): im[8 + i, 8 - i] = (*rgb(a), 1); im[8 + i, 9 - i] = (*rgb(b), 1)
        for x, y in ((3, 11), (4, 12), (1, 13), (2, 14), (5, 12)): im[min(y, 15), x] = (*rgb(a), 1)
        solid = im[..., 3] > 0; q = np.pad(solid, 1); im[(q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]) & ~solid] = (.07, .05, .08, 1); Image.fromarray((im * 255 + .5).astype(np.uint8), "RGBA").save(f"{d}/{n}.png", optimize=True)
    flat = dict(ring=(["................", "....gggggg......", "...g......g.....", "..g........g....", "..g........g....", "..g........g....", "..g........g....", "...g......g.....", "...gggggggg.....", "..bb..aa..rr....", "..bb..aa..rr....", "...b...a...r....", "...b..aa...r....", "..bb...a..rr....", "...b..aa...r....", "................"], dict(g="#d9a63c", b="#5f93c8", a="#f3ead6", r="#d0483a")),
                hat=(["................", "....cccccccc....", "....cCCCCCCc....", "....cCggggCc....", "....ccgkkgcc....", "....ccgkkgcc....", "....ccggggcc....", "....rrrrrrrr....", "....rrrrrrrr....", "..cccccccccccc..", ".cCCCCCCCCCCCCc.", ".cccccccccccccc."] + ["................"] * 4, dict(c="#4a2f52", C="#6b4776", g="#d9a63c", k="#17101c", r="#8f3d3a")),
                coat=(["................", "..ccc..ll..ccc..", ".cCCclllllcCCc..", ".cCcccllccccCc..", ".cccccggccccc...", ".lll.cccccc.lll.", ".....ccggcc.....", ".....cccccc.....", ".....ccggcc.....", ".....rrrrrr.....", "....cccccccc....", "....cCcccCcc....", "....cccddccc....", "....ccd..dcc....", "....ggd..dgg....", "................"], dict(c="#4a2f52", C="#6b4776", l="#e6d3a8", g="#d9a63c", d="#2f1e35", r="#8f3d3a")))
    for n, (art, ink) in flat.items():
        im = np.zeros((16, 16, 4), np.float32)
        for y, r in enumerate(art):
            for x, c in enumerate(r[:16]):
                if c != ".": im[y, x] = (*rgb(ink[c]), 1)
        Image.fromarray((im * 255 + .5).astype(np.uint8), "RGBA").save(f"{d}/{n}.png", optimize=True)
    write_json(f"{RP}/textures/item_texture.json", {"resource_pack_name": "ajar", "texture_name": "atlas.items", "texture_data": {f"doom:{n}": {"textures": f"textures/items/{n}"} for n in ITEMS}})
    key = Image.open(f"{d}/latchkey.png").resize((208, 208), 0); bg = np.zeros((256, 256, 4), np.float32); y, x = np.mgrid[0:256, 0:256]; bg[..., :3] = rgb("#5a3a66") * (1 - np.hypot(x - 128, y - 128) / 210)[..., None]; bg[..., 3] = 1; im = Image.fromarray((np.clip(bg, 0, 1) * 255).astype(np.uint8), "RGBA"); im.alpha_composite(key, (24, 24))
    for p in (RP, BP): os.makedirs(p, exist_ok=True); im.save(p + "/pack_icon.png", optimize=True)


def texts():
    L = {"pack.name": "Ajar: Doors Between Worlds", "pack.description": "Hang doors in thin air, call Bellwether's other selves through them, and face the Common Watch."}
    for k, v in ITEMS.items(): L[f"item.doom:{k}"] = L[f"item.doom:{k}.name"] = v
    for k, v in {**NAMES, "door": "Door", "fx": "Door Light", "projectile": "Projectile"}.items(): L[f"entity.doom:{k}.name"] = v; L[f"item.spawn_egg.entity.doom:{k}.name"] = "Spawn " + v
    for pack, keys in ((RP, L), (BP, ("pack.name", "pack.description"))):
        os.makedirs(pack + "/texts", exist_ok=True); open(pack + "/texts/en_US.lang", "w").writelines(f"{k}={L[k]}\n" for k in keys); write_json(pack + "/texts/languages.json", ["en_US"])


# ------------------------------------------------------------------ sound
def sounds():
    S = sound.sfx(); T, env, filt, noise, osc, clang, boom, verb, TAU = (getattr(sound, n) for n in ("T", "env", "filt", "noise", "osc", "clang", "boom", "verb", "TAU")); out = {}
    take = {"hero/punch": "punch", "hero/hammer": "hammer", "hero/whoosh": "whoosh", "hero/shield": "clank", "hero/hurt": "hurt", "hero/arrive": "arrive", "doom/explode": "burst", "ui/warn": "warn", "ui/deny": "deny", "ui/command": "command", "ui/bell": "bell", "hero/voice": "voice"}
    for k, x in S.items():
        b = k.rstrip("0123456789")
        if b in take: out[take[b] + k[len(b):]] = x
    norm = lambda x, p=.9: np.asarray(x) / (np.abs(x).max() + 1e-9) * p
    for i in (1, 2):
        t = T(.75); cr = osc(210 + 40 * i + 90 * np.sin(t * (5 + i)) + 60 * t, t, sound.saw) * (np.sin(t * TAU * (17 + 6 * np.sin(t * 4))) > .1); out[f"open{i}"] = norm(verb(filt(cr, 250, 2600) * env(t, .05, .7, 2) + clang(t, 900, d=.12) * .3, .8, .3), .75)
        t = T(.6); out[f"shut{i}"] = norm(verb(boom(t, 150 - 20 * i, 55, .3) + filt(noise(len(t)), 300, 2400) * env(t, .001, .06, 5) + clang(t, 520, d=.1) * .4, .9, .35), .95)
    t = T(.9); out["bleat"] = norm(filt(osc(330 + 14 * np.sin(t * TAU * 9), t, sound.saw) * (.6 + .4 * np.sin(t * TAU * 9)), 400, 2600) * env(t, .06, .8, 2.2), .6)
    t = T(1.4); out["bees"] = norm(sum(filt(osc(180 + 17 * i + 12 * np.sin(t * (6 + i * 1.7) + i), t, sound.saw), 150, 1800) for i in range(6)) * np.minimum(t / .15, 1) * np.minimum((1.4 - t) / .4, 1), .5)
    t = T(.9); out["stone"] = norm(boom(t, 80, 38, .6) + filt(noise(len(t)) * (noise(len(t)) > .7), 200, 1800) * env(t, .01, .6, 3) * 1.4, .9)
    t = T(.8); out["ice"] = norm(verb(sum(np.sin(TAU * f * t) * np.exp(-t * (6 + i * 3)) for i, f in enumerate((2100, 2790, 3510, 4400))) + filt(noise(len(t)), 3000, 9000) * env(t, .001, .1, 5), .8, .3), .6)
    t = T(.5); out["tick"] = norm(sum(clang(np.clip(t - o, 0, None), 1300 + 200 * i, d=.08) * (t > o) for i, o in enumerate((0, .2))), .6)
    os.makedirs(RP + "/sounds/ajar", exist_ok=True)
    def write(kv):
        pcm = (np.clip(kv[1], -1, 1) * 32767).astype("<i2").tobytes(); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(sound.SR), "-ac", "1", "-i", "-", "-c:a", "libvorbis", "-q:a", "3", "-map_metadata", "-1", f"{RP}/sounds/ajar/{kv[0]}.ogg"], input=pcm, check=True)
    with ThreadPoolExecutor(6) as ex: list(ex.map(write, out.items()))
    g = {}
    for k in out: g.setdefault(k.rstrip("0123456789"), []).append(k)
    write_json(RP + "/sounds/sound_definitions.json", {"format_version": "1.20.20", "sound_definitions": {"ajar.fx." + k: {"category": "ui" if k in ("deny", "command", "voice") else "neutral", "min_distance": 4.0, "max_distance": 56.0 if k in ("bell", "arrive", "shut", "stone") else 32.0, "sounds": [{"name": "sounds/ajar/" + f, "load_on_low_memory": True} for f in v]} for k, v in g.items()}})
    pitch = dict(old_ram=[.55, .65], pell_quarry=[.8, .9], thistledown=[1.4, 1.6]); write_json(RP + "/sounds.json", {"entity_sounds": {"entities": {f"doom:{k}": {"volume": 1.0, "pitch": pitch.get(k, [.95, 1.1]), "events": {"hurt": "ajar.fx.hurt", "death": "ajar.fx.hurt"}} for k in KIN}}})


# ------------------------------------------------------------------ behaviour pack
def behaviour():
    tag = lambda t: {"test": "has_tag", "subject": "other", "value": t}; still = {"minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False}, "minecraft:knockback_resistance": {"value": 1, "max": 1}, "minecraft:conditional_bandwidth_optimization": {}, **B.IMMUNE}; fl = lambda lo, hi, d=0.: {"type": "float", "range": [float(lo), float(hi)], "default": float(d)}
    #            health, speed, width, height, scale
    stat = dict(bellwether=(520, .28, .6, 1.95, 1), winterfold=(180, .27, .6, 1.9, 1), blackfleece=(200, .3, .6, 1.95, 1), thistledown=(120, .32, .5, 1.9, .72), old_ram=(420, .23, .7, 2.0, 1.35), clockfold=(240, .25, .7, 2.0, 1.05), pell_quarry=(460, .24, .7, 2.0, 1.2), mother_tansy=(300, .25, .7, 1.95, 1))
    for k, (hp, sp, w, h, sc) in stat.items():
        watch = k in ("bellwether", "pell_quarry", "mother_tansy"); side, prey = ("ajar_watch_side", "ajar_wright_side") if watch else ("ajar_wright_side", "ajar_watch_side")
        # The Watch are "monster" to other add-ons, so anyone's powers can answer theirs; the ones you call are not.
        hunt = {"minecraft:behavior.nearest_attackable_target": {"priority": 2, "must_see": False, "reselect_targets": True, "within_radius": 44, "scan_interval": 10, "entity_types": [{"filters": {"any_of": [tag(prey)] if watch else [tag(prey), {"all_of": [B.fam("monster"), {**tag(side), "operator": "!="}]}]}, "max_dist": 44}]}, "minecraft:behavior.hurt_by_target": {"priority": 3, "entity_types": [{"filters": {**tag(side), "operator": "!="}}]}}
        B.entity(k, B.body(hp, w, h, ["ajar_unit", *(["monster"] if watch else [])], 1 if k in ("old_ram", "pell_quarry") else .8, **{"minecraft:scale": {"value": sc}, "minecraft:movement": {"value": sp}, "minecraft:attack": {"damage": 1}, "minecraft:fire_immune": {}, **B.WALK, **hunt}), dict(charged=B.BOOL, airborne=B.BOOL, **B.POSE),
                 {"doom:chase": {"minecraft:behavior.melee_box_attack": B.CHASE}, "doom:ground": {"minecraft:physics": {}}, "doom:air": {"minecraft:physics": {"has_gravity": False}}, "doom:boss": {"minecraft:boss": {"hud_range": 72, "name": NAMES[k], "should_darken_sky": False}}},
                 {"doom:chase_on": {"add": {"component_groups": ["doom:chase"]}}, "doom:chase_off": {"remove": {"component_groups": ["doom:chase"]}}, "doom:take_off": {"remove": {"component_groups": ["doom:ground", "doom:chase"]}, "add": {"component_groups": ["doom:air"]}, "set_property": {"doom:airborne": True}}, "doom:touch_down": {"remove": {"component_groups": ["doom:air"]}, "add": {"component_groups": ["doom:ground"]}, "set_property": {"doom:airborne": False}},
                  "doom:boss_on": {"add": {"component_groups": ["doom:boss"]}}, "doom:boss_off": {"remove": {"component_groups": ["doom:boss"]}}}, egg=True)
    thing = {"minecraft:type_family": {"family": ["doomsday", "inanimate"]}, "minecraft:collision_box": {"width": .02, "height": .02}, "minecraft:health": {"value": 1, "max": 1}, "minecraft:physics": {"has_gravity": False, "has_collision": False}, "minecraft:fire_immune": {}, **still}
    B.entity("door", thing, dict(kind=B.INT(len(DOORS) - 1), open=B.BOOL, size=fl(0, 6, 1), tilt=fl(-90, 90))); B.entity("fx", thing, dict(kind=B.INT(len(C.FX) - 1), hue=B.INT(len(C.HUE_ORDER) - 1), radius=fl(0, 40), length=fl(0, 80, 1), yaw=fl(-180, 180), pitch=fl(-90, 90)))
    B.entity("projectile", {"minecraft:type_family": {"family": ["doomsday", "inanimate"]}, "minecraft:collision_box": {"width": .5, "height": .5}, "minecraft:physics": {"has_gravity": False}, "minecraft:pushable": still["minecraft:pushable"], "minecraft:conditional_bandwidth_optimization": {}, "minecraft:projectile": {"gravity": 0., "inertia": 1., "liquid_inertia": 1., "power": 1., "uncertainty_base": 0., "uncertainty_multiplier": 0., "offset": [0, 0, 0], "on_hit": {"remove_on_hit": {}}}}, dict(kind=B.INT(len(SHOT) - 1)))
    use = dict(doorstep="Step through", exile="Open the floor", answer="Answer", slam="Slam", knock="Knock", ring="Key Ring", latchkey="Become the Doorwright")
    for k in KEYS + ["ring"]: B.item(k, {"minecraft:cooldown": {"category": f"doom_{k}", "duration": .05}, "minecraft:interact_button": use[k], "minecraft:allow_off_hand": False}, hidden=k != "ring")
    B.item("latchkey", {"minecraft:interact_button": use["latchkey"], "minecraft:rarity": "epic"})
    for k, slot, pr in (("hat", "head", 2), ("coat", "chest", 6)): B.item(k, {"minecraft:wearable": {"slot": f"slot.armor.{slot}", "protection": pr}, "minecraft:rarity": "rare"})
    write_json(BP + "/recipes/latchkey.json", {"format_version": "1.20.10", "minecraft:recipe_shaped": {"description": {"identifier": "doom:latchkey"}, "tags": ["crafting_table"], "pattern": [" G ", "GDG", " I "], "key": {"G": {"item": "minecraft:gold_ingot"}, "D": {"item": "minecraft:wooden_door"}, "I": {"item": "minecraft:iron_ingot"}}, "unlock": [{"item": "minecraft:gold_ingot"}], "result": {"item": "doom:latchkey"}}})
    meta = {"authors": ["Doomsday add-on contributors"], "license": "Original characters, code and assets.", "product_type": "addon"}; head = lambda u: {"name": "pack.name", "description": "pack.description", "uuid": UUID[u], "version": VERSION, "min_engine_version": B.ENGINE}
    write_json(BP + "/manifest.json", {"format_version": 2, "header": head("bp"), "modules": [{"type": "data", "uuid": UUID["bpd"], "version": VERSION}, {"type": "script", "language": "javascript", "uuid": UUID["bps"], "version": VERSION, "entry": "scripts/main.js"}], "dependencies": [{"uuid": UUID["rp"], "version": VERSION}, {"module_name": "@minecraft/server", "version": "2.6.0"}, {"module_name": "@minecraft/server-ui", "version": "2.0.0"}], "metadata": meta})
    write_json(RP + "/manifest.json", {"format_version": 2, "header": head("rp"), "modules": [{"type": "resources", "uuid": UUID["rpm"], "version": VERSION}], "dependencies": [{"uuid": UUID["bp"], "version": VERSION}], "metadata": meta})


# ------------------------------------------------------------------ shared script code, then the rename
def scripts():
    src = ROOT + "/packs/DoomsdayBP/scripts/"
    for f, to in (("core/util.js", 0), ("core/fx.js", 0), ("core/quality.js", 0), ("core/projectiles.js", 0), ("units/base.js", 0), ("units/registry.js", 0), ("ui/cinema.js", 0), ("core/store.js", 0), ("heroes/strikes.js", "units/strikes.js")):
        s = open(src + f).read(); s = re.sub(r"const DEFAULTS = \{.*?\n\};", "const DEFAULTS = { watch: { won: 0, lost: 0 } };", s, flags=re.S); s = re.sub(r'"doom\.(doom|hero|ui)\.', '"ajar.fx.', s); s = s.replace("ajar.fx.explode", "ajar.fx.burst").replace("ajar.fx.optic", "ajar.fx.ice").replace('"../doom/state.js"', '"../wright/state.js"').replace("[doom]", "[ajar]").replace("doom_act", "ajar_act").replace("SIDE.doom", "SIDE.wright").replace('"doom"', '"wright"').replace("COL.doom", "COL.lamp").replace("doom:act", "ajar:act").replace('return e.matches({ families: ["monster"] })', 'return (grudges.get(e.id) ?? 0) > now() || e.matches({ families: ["monster"] })').replace("export function sideOf", "/** Things that struck a Doorwright, by id, until a tick. They count as enemies meanwhile. */\nexport const grudges = new Map();\nexport function sideOf")
        s = s.replace('"doom:throne", "doom:vehicle", "doom:world"', '"doom:door"'); f = to or f; os.makedirs(os.path.dirname(f"{BP}/scripts/{f}"), exist_ok=True)
        open(f"{BP}/scripts/{f}", "w").write("// Copied from the Doomsday add-on by tools/gen/ajar.py and renamed. Edit it there.\n" + s)


KEEP = {"manifest.json", "pack_icon.png", "sounds.json", "sound_definitions.json", "item_texture.json", "en_US.lang", "languages.json"}
def rename():
    names = {}
    for top in (RP, BP):
        for d, _, fs in os.walk(top):
            if "/scripts" in d or "/sounds/" in d + "/" and d.endswith("/ajar"): continue
            for f in fs:
                if f in KEEP or "ajar" in f: continue
                n = "ajar_" + f.replace("doom_", ""); os.replace(f"{d}/{f}", f"{d}/{n}"); rel = os.path.relpath(f"{d}/{f}", top)
                if f.endswith(".png"): names[rel[:-4]] = os.path.relpath(f"{d}/{n}", top)[:-4]
    pat = re.compile("|".join(re.escape('"' + k + '"') for k in sorted(names, key=len, reverse=True)))
    for top in (RP, BP):
        for d, _, fs in os.walk(top):
            for f in fs:
                if not f.endswith((".json", ".js", ".lang")): continue
                p = f"{d}/{f}"; s = open(p, encoding="utf-8").read(); o = s; s = pat.sub(lambda m: '"' + names[m.group(0)[1:-1]] + '"', s)
                s = s.replace("animation.doom.", "animation.ajar.").replace("geometry.doom.", "geometry.ajar.").replace("controller.render.doom.", "controller.render.ajar.").replace("doom:", "ajar:").replace('"doom_', '"ajar_').replace('"doomsday"', '"ajar_kin"')
                if s != o: open(p, "w", encoding="utf-8").write(s)


def build(audio=True):
    M.build(); motion(); client(); behaviour(); scripts(); sounds(); rename()


if __name__ == "__main__":
    build()
