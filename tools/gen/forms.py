"""Three alternate armours for the ruler of the Convergence: Tide, Ash and Loom. Original designs with their own silhouettes and colours."""
from pixel import *
from doom import player_bones

FORMS = ["tide", "ash", "loom"]
PIECES = [f"{f}_{p}" for f in FORMS for p in ("helm", "chest", "legs", "boots")]
NAMES = dict(tide_helm="Shell Helm of the Tide Regent", tide_chest="Reefplate of the Tide Regent", tide_legs="Tide Regent's Greaves", tide_boots="Tide Regent's Treads",
             ash_helm="Cracked Helm of the Ash Warden", ash_chest="Basalt Plate of the Ash Warden", ash_legs="Ash Warden's Greaves", ash_boots="Ash Warden's Treads",
             loom_helm="Blank Face of the Loom Keeper", loom_chest="Threaded Robe of the Loom Keeper", loom_legs="Loom Keeper's Skirts", loom_boots="Loom Keeper's Slippers")
rep = lambda rows: Grid([r * 4 for r in rows])


def shell(name): m = Pix("form_" + name, (4, 4, 1.5)); player_bones(m); return m, *(dict(tag=t) for t in ("helm", "chest", "legs", "boots"))


def limbs(m, p, arm, leg, trim, C, L, B, wide=.44):
    m.skin("rightArm", (-8, 12, -2), (4, 12, 4), rep(arm), p, inflate=wide, mirror="leftArm", **C); G = rep(leg)
    m.skin("rightLeg", (-3.9, 5, -2), (4, 7, 4), G.cut(0, 0, 16, 7), p, inflate=.35, mirror="leftLeg", **L); m.skin("rightLeg", (-3.9, 0, -2), (4, 5, 4), G.cut(0, 7, 16, 5), p, inflate=.5, mirror="leftLeg", **B)
    m.box("rightLeg", (-3.9, 0, -4), (4, 2, 2), trim, p, inflate=.25, mirror="leftLeg", **B)


def tide():
    """Pearl and reef: a smooth shell helm with one lit slit, a coiled shell behind it, coral shoulders, ribbon tails."""
    p = Pal(hard="wt", w="#efe6d2", W="w1", v="w-1.3", t="#1f8a93", T="t1", u="t-1.3", c="#ff7a66", C="c1", d="c-1.3", g="#8ffcff*", n="#123f4a")
    m, H, C, L, B = shell("tide")
    face = ["wWWWWWWw", "wwWWWWww", "wwwwwwww", "vggggggv", "vnggggnv", "wwvwwvww", "vwwvvwwv", "tvwwwwvt"]; side = ["wwwwwwww", "wWWWwwww", "wwvvvwww", "wvTTTvwg", "wvTutvwn", "wwvvvwww", "vwwwwwwv", "tttttttt"]
    m.skin("head", (-4, 24, -4), (8, 8, 8), Grid([s + f + s[::-1] + s for s, f in zip(side, face)]), p, inflate=.6, top=["wwWWWWww"] * 8, **H)
    for k, (y, z, w) in enumerate(((27, 4, 6), (30, 6, 5), (33, 5, 4), (34, 2, 3))): m.box("head", (-w / 2, y, z), (w, w, w), "wtwt"[k], p, rot=(k * 24, 0, 0), **H)
    for s in (-1, 1):
        for k in range(3): m.box("head", (s * 5 - .5 + s * k, 26 + k * 2, 0 + k), (1, 4 - k, 4 - k), "cCc"[k], p, rot=(-18, 0, s * -14), **H)
    bf = ["tTttttTt", "wwttttww", "vWwttwWv", "tvWwwWvt", "ttvggvtt", "wwtggtww", "vWwttwWv", "tvWwwWvt", "uttvvttu", "cCccccCc", "ddcggcdd", "uttttttu"]
    m.skin("body", (-4, 12, -2), (8, 12, 4), Grid([a[:4] + a + a[4:] + a for a in bf]), p, inflate=.5, **C)
    limbs(m, p, ["tTTt", "tttt", "wWWw", "vwwv", "tttt", "wWWw", "vwwv", "cccc", "tTTt", "wWWw", "vggv", "vwwv"], ["tTTt", "tttt", "wWWw", "vwwv", "tttt", "utTu", "cccc", "wWWw", "vwwv", "wWWw", "vwwv", "uuuu"], "w", C, L, B)
    for i, (x, y, h) in enumerate(((-9, 23, 4), (-7.4, 24, 6), (-10, 21, 3), (-6, 24, 3))): m.box("rightArm", (x, y, -1.5 + (i % 3)), (1, h, 1), "cCdc"[i], p, rot=(0, 0, 20 - i * 9), mirror="leftArm", **C)
    m.box("rightArm", (-9, 21, -3), (5, 3, 6), "w", p, rot=(0, 0, 8), mirror="leftArm", **C)
    for n, x, w in (("cloak_r", -5.5, 3), ("cloak_a", -2, 4), ("cloak_l", 2.5, 3)):
        m.bone(n, (0, 23, 3), "body"); g = grid(w, 18, "t"); g.rect(0, 0, 1, 18, "T")
        for y in range(2, 18, 3): g.rect(1, y, w, y + 1, "u")
        g.rows(16, 18, "c"); m.cube(n, (x, 5, 3), (w, 18, 1), solid("t", p), faces={"south": paint(g, p), "north": solid("u", p)}, **C)
    return m


def ash():
    """Basalt with fire under it: a blunt, cracked helm under a floating ring of cinders, one huge shoulder, no cloak."""
    p = Pal(hard="ab", a="#34323a", A="a1.2", x="a-1.3", b="#cbbfae", B="b1", y="b-1.4", f="#ff6a2a*", F="#ffd27a*", k="#141216")
    m, H, C, L, B = shell("ash")
    face = ["aAAfAAAa", "aaafaaaa", "xaaffaax", "kkkafkkk", "kFFkkFFk", "xaaakfax", "axaaafxa", "xxaaafxx"]; side = ["aaAAaaaa", "aafaaaaa", "aaffaaax", "xaafaakk", "aaaffakk", "axaafaaa", "aaaaaaxa", "xxxxxxxx"]
    m.skin("head", (-4, 24, -4), (8, 8, 8), Grid([s + f + s[::-1] + s for s, f in zip(side, face)]), p, inflate=.6, top=["aaAfaAaa", "aaffaaaa"] * 4, **H); m.box("head", (-3, 23, -5.6), (6, 3, 2), "a", p, **H); m.box("head", (-5, 29, -5.6), (10, 1, 2), "A", p, **H)
    m.bone("hood", (0, 36, 0), "head")
    for i in range(8): a = i * .785; m.box("hood", (round(math_cos(a) * 6) - 1, 35 + i % 2, round(math_sin(a) * 6) - 1), (2, 2 + (i % 3 == 0) * 2, 2), "afaF"[i % 4], p, **H)
    bf = ["aAAaaAAa", "aAaaaaAa", "xaafaaax", "aaaffaaa", "aAafFfAa", "xaaaffax", "aaaafaaa", "aAaffaAa", "xaafaaax", "bBbbbbBb", "ybyFFyby", "xaaaaaax"]
    m.skin("body", (-4, 12, -2), (8, 12, 4), Grid([a[:4] + a + a[4:] + a for a in bf]), p, inflate=.55, **C)
    limbs(m, p, ["aAAa", "aaaa", "xafx", "aaff", "bBBb", "ybby", "aAAa", "affa", "xfax", "bBBb", "aFFa", "xaax"], ["aAAa", "aafa", "xffx", "aAAa", "aaaa", "bBBb", "xaax", "aAfa", "affa", "xaax", "aAAa", "kkkk"], "a", C, L, B, .5)
    for k, (o, s, c) in enumerate((((-13, 21, -4), (8, 5, 8), "a"), ((-14, 25, -3), (5, 3, 6), "A"), ((-12, 19, -5), (4, 4, 2), "x"), ((-15, 26, -1), (2, 5, 2), "b"), ((-12, 27, 0), (2, 4, 2), "b"))): m.box("rightArm", o, s, c, p, rot=(0, 0, 8), **C)
    m.box("rightArm", (-13.2, 22, -4.4), (5, 1, 1), "f", p, rot=(0, 0, 8), **C); m.box("leftArm", (3.5, 21, -3), (5, 2, 6), "b", p, **C)
    for i, x in enumerate((-4, -1.5, 1.5)): m.box("body", (x, 6 + i % 2, -3), (2, 7, 1), "bab"[i], p, **C); m.box("body", (x + .3, 5 + (i + 1) % 2, 2.4), (2, 8, 1), "aba"[i], p, **C)
    return m


def loom():
    """Porcelain and thread: a blank face with three gold eyes, a forked weaving frame for a crown, a long bell of robes."""
    p = Pal(hard="w", w="#f1edf5", W="w.6", v="w-1.2", r="#5b3f8f", R="r1", q="r-1.2", g="#e8c25a", G="g1", h="g-1.3", e="#ffe89a*", k="#2a1c47")
    m, H, C, L, B = shell("loom")
    face = ["wWWwwWWw", "wwweewww", "wwwwwwww", "wwwwwwww", "wewwwwew", "wwwwwwww", "wwwvvwww", "vwwwwwwv"]; side = ["rrrwwwww", "rRrrwwww", "rrrrrwww", "rRrrrwww", "rrrrrwww", "rRrrwwww", "rrrrwwww", "qqqqvvvv"]
    m.skin("head", (-4, 24, -4), (8, 8, 8), Grid([s + f + s[::-1] + "rRrrrrRr" for s, f in zip(side, face)]), p, inflate=.55, top=["wwwwwwww"] * 4 + ["rrrrrrrr"] * 4, **H)
    for s in (-1, 1):
        for o, z, c in (((s * 4 - .5, 32, -1), (1, 8, 1), "g"), ((s * 6 - .5, 36, -1), (1, 7, 1), "g"), ((min(s * 4, s * 6) - .5, 36, -1), (3, 1, 1), "h")): m.box("head", o, z, c, p, **H)
    m.box("head", (-4, 39, -.8), (8, 1, .5), "G", p, **H); m.box("head", (-3.5, 34, -.6), (7, .5, .5), "e", p, **H)
    for x in (-2, 0, 2): m.box("head", (x - .25, 34, -.6), (.5, 5, .5), "w", p, **H)
    bf = ["rgrrrrgr", "rrgrrgrr", "RrrggrrR", "rrrggrrr", "rrgrrgrr", "rgrrrrgr", "RrgrrgrR", "rrrggrrr", "qrrggrrq", "gGggggGg", "hghGGhgh", "qrrrrrrq"]
    m.skin("body", (-4, 12, -2), (8, 12, 4), Grid([a[:4] + a + a[4:] + a for a in bf]), p, inflate=.5, **C); m.box("body", (-6, 22, -3), (12, 2, 6), "w", p, inflate=.2, **C)
    limbs(m, p, ["rRRr", "rrrr", "rrgr", "rgrr", "rrgr", "qrrq", "gGGg", "wwww", "wWWw", "vwwv", "gggg", "wvwv"], ["rrrr"] * 5 + ["qrrq", "gggg", "wWWw", "wwww", "vwwv", "wwww", "vvvv"], "w", C, L, B)
    m.box("rightArm", (-9, 13, -3.4), (6, 5, 7), "r", p, mirror="leftArm", **C); m.box("rightArm", (-9.2, 12, -3.6), (6, 1, 7), "g", p, mirror="leftArm", **C)
    for n, z in (("skirt_f", -4), ("skirt_b", 3)):
        m.bone(n, (0, 12, z + .5), "body"); g = grid(12, 11, "r")
        for y in range(11):
            for x in range(12): g.r[y][x] = "g" if (x + y * 2) % 11 == 0 else "q" if x % 4 == 0 else "r"
        g.rows(10, 11, "g"); m.cube(n, (-6, 1, z), (12, 11, 1), solid("r", p), faces={"north": paint(g, p), "south": paint(g, p)}, **C)
    for i, x in enumerate((-6, -3, 2, 5)): n = f"cloak_{'rabl'[i]}"; m.bone(n, (0, 23, 3), "body"); m.box(n, (x, 3 + i % 2 * 3, 4), (1, 19 - i % 2 * 3, 1), "gewg"[i], p, **C)
    return m


def icons(folder):
    """Item icons are cut from the armour's own colours, so the pack in your hands matches the set on your back."""
    import os
    import numpy as np
    from PIL import Image
    from paint import rgb
    ART = dict(helm=["................", "................", "....aaaaaaaa....", "...aAAAAAAAAa...", "...aAbbbbbbAa...", "...aAbbbbbbAa...", "...aggbbbbgga...", "...abggbbggba...", "...abbbccbbba...", "...acbbccbbca...", "...accbbbbcca...", "....accccccа....".replace("а", "a"), ".....aaaaaa.....", "................", "................", "................"],
               chest=["................", "..aaa......aaa..", ".aAAba....abAAa.", ".aAbbbaaaabbbAa.", ".abbbAbggbAbbba.", ".accbbbggbbbcca.", "..aabbAbbAbbaa..", "...abbbggbbba...", "...acbbggbbca...", "...abAbbbbAba...", "...abbbbbbbba...", "...acbbggbbca...", "...accccccccca..", "....aaaaaaaa....", "................", "................"],
               legs=["................", "...aaaaaaaaaa...", "...agcbggbcga...", "...abbbbbbbba...", "...aAbbaabbAa...", "...aAba..abAa...", "...abba..abba...", "...abga..agba...", "...abba..abba...", "...aAba..abAa...", "...abba..abba...", "...acca..acca...", "...aaaa..aaaa...", "................", "................", "................"],
               boots=["................", "................", "................", "...aaaa..aaaa...", "...aAba..abAa...", "...abba..abba...", "...agga..agga...", "...abba..abba...", "..aabba..abbaa..", ".aAbbba..abbbAa.", ".abbbba..abbbba.", ".acccca..acccca.", ".aaaaaa..aaaaaa.", "................", "................", "................"])
    INK = dict(tide=dict(a="#123f4a", A="#ffffff", b="#efe6d2", c="#1f8a93", g="#ff7a66"), ash=dict(a="#141216", A="#5b5864", b="#34323a", c="#cbbfae", g="#ff6a2a"), loom=dict(a="#2a1c47", A="#ffffff", b="#7a5ab4", c="#e8c25a", g="#f1edf5"))
    INK["loom"] = dict(INK["loom"], b="#7a5ab4")
    for f in FORMS:
        for piece, art in ART.items():
            ink = dict(INK[f], **(dict(b="#f1edf5", g="#e8c25a", c="#c9bfd6") if (f, piece) == ("loom", "helm") else {})); a = np.zeros((16, 16, 4), np.float32)
            for y in range(16):
                for x in range(16):
                    if art[y][x:x + 1] not in (".", ""): a[y, x] = (*rgb(ink[art[y][x]]), 1)
            Image.fromarray((a * 255 + .5).astype(np.uint8), "RGBA").save(os.path.join(folder, f"{f}_{piece}.png"), optimize=True)


def motion():
    """Cloth, cinders and threads. Written in phase two because anims.py starts from an empty folder."""
    import os
    from core import RP, write_json
    sp = "math.clamp(q.modified_move_speed * 1.2, 0, 1)"; A = {}
    cloth = lambda i, base: {"rotation": [f"{base} + 34 * {sp} + math.sin(q.life_time * {60 + i * 13} + {i * 50}) * (2.5 + 4 * {sp}) + math.clamp(-q.vertical_speed * 3, -6, 40)", 0, f"math.sin(q.life_time * {40 + i * 9}) * 1.5"]}
    A["tide_chest"] = {f"cloak_{k}": cloth(i, 5) for i, k in enumerate("ral")}; A["loom_chest"] = {**{f"cloak_{k}": cloth(i, 3) for i, k in enumerate("rabl")}, "skirt_f": {"rotation": [f"-3 - 30 * {sp} * math.abs(math.cos(q.modified_distance_moved * 38))", 0, 0]}, "skirt_b": {"rotation": [f"3 + 30 * {sp}", 0, 0]}}
    A["ash_chest"] = {"body": {"rotation": [0, 0, 0]}}; A["tide_helm"] = {"head": {"scale": 1}}; A["loom_helm"] = {"head": {"scale": 1}}; A["ash_helm"] = {"hood": {"rotation": [0, "q.life_time * 50", 0], "position": [0, "math.sin(q.life_time * 90) * .6", 0]}}
    write_json(os.path.join(RP, "animations/forms.animation.json"), {"format_version": "1.8.0", "animations": {f"animation.doom.form.{k}": {"loop": True, "bones": v} for k, v in A.items()}})


import math
math_cos, math_sin = math.cos, math.sin


def build():
    for n, f in (("tide", tide), ("ash", ash), ("loom", loom)):
        m = f(); m.bake(); m.save(f"models/entity/form_{n}.geo.json", f"textures/entity/form_{n}.png", [(f"geometry.doom.{n}_suit", None)] + [(f"geometry.doom.{n}_{t}", t) for t in ("helm", "chest", "legs", "boots")]); print(n, m.tex_size, m.cube_count())


if __name__ == "__main__":
    build()
    import preview as pv
    it = lambda n, **k: pv.item(f"models/entity/form_{n}.geo.json", f"geometry.doom.{n}_suit", f"textures/entity/form_{n}.png", **k)
    pv.render([dict(out="forms.png", w=1700, h=720, dist=118, yaw=0, pitch=4, target=[0, 19, 0], bg="#7ba4d6", items=[it(n, pos=[(1 - i) * 42 + dx, 0, 0], yaw=y) for i, n in enumerate(FORMS) for dx, y in ((10, 22), (-10, 158))])])
