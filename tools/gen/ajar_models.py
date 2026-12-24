"""Ajar's cast and props. All original: a flying shepherd and five of her other selves, a mason, a beekeeper, and the doors."""
import math
from pixel import *
from newheroes import BODY, HEAD, LIMB

KIN = ["bellwether", "winterfold", "blackfleece", "thistledown", "old_ram", "clockfold", "pell_quarry", "mother_tansy"]
DOORS = ["oak", "frost", "black", "thorn", "stone", "brass"]
W8 = ["wWwwWwww", "wwwWwwWw", "Wwwwwwww", "wwWwwWww"] * 3


def horn(m, p, s, path, a="h", b="H", w=3):
    """A curl of shrinking blocks; path is (y, z, size, roll) from root to tip on one side of the head."""
    for i, (x, y, z, k, r) in enumerate(path): m.box("head", (s * x - k / 2, y - k / 2, z - k / 2), (k, k, k), a if i % 2 else b, p, rot=(r, 0, 0))


CURL = [(5.5, 31, 0, 3, 0), (6.5, 32, 2.5, 3, 30), (7.2, 30.5, 4.6, 3, 60), (7.6, 28, 4.4, 2.6, 90), (7.8, 26.4, 2.4, 2.2, 120), (8, 26.6, .4, 1.8, 150), (8.2, 28, -.4, 1.4, 180)]
SWEEP = [(5, 31, -1, 3, 0), (6.2, 33, -2, 2.8, 20), (7, 35, -3.4, 2.4, 40), (7.2, 36.4, -5.4, 2, 60), (7, 37, -7.4, 1.6, 80), (6.6, 37, -9, 1.2, 80)]


def shepherd(name, pal, face, side, back, chest, sleeve, legs, horns=CURL, crook=True, wool=True, mantle="w", **k):
    p = Pal(hard="hHbg", **pal); m = biped(name, p, HEAD(face, side, back), BODY(chest[0], chest[1], chest[2]), LIMB(sleeve), LIMB(legs), head_top=["wWwwWwWw", "wwWwwwww"] * 4, bounds=(5, 5, 1.6))
    for s in (-1, 1): horn(m, p, s, horns)
    if wool:
        for i, (x, y, z, w, h, d) in enumerate(((-7, 21, -4, 14, 4, 8), (-6, 19, -4.6, 5, 3, 3), (1, 19, -4.6, 5, 3, 3), (-5, 18, 2.4, 10, 4, 3), (-4, 31.4, -3, 8, 2, 7), (-4.6, 24, 3.4, 9, 7, 2))): m.box("head" if i > 3 else "body", (x, y, z), (w, h, d), mantle, p, inflate=.1 * (i % 2))
        c = m.bone("cape_a", (0, 20, 3), "body"); m.box(c, (-5, 11, 3), (10, 9, 2), mantle, p); d = m.bone("cape_b", (0, 11, 4), c); m.box(d, (-4, 4, 3.2), (8, 7, 2), mantle.upper(), p)
    if crook:
        q = m.bone("crook", (-6, 12, 0), "rightHand"); m.box(q, (-6.5, 11.5, -16), (1, 1, 27), "b", p)
        for o, z in (((-6.5, 12.5, -17), (1, 4, 1)), ((-6.5, 16.5, -17), (1, 1, 5)), ((-6.5, 13.5, -12), (1, 3, 1))): m.box(q, o, z, "b", p)
        m.box(q, (-7.5, 9, -16.5), (3, 3, 3), "g", p); m.box(q, (-7, 8, -16), (2, 1, 2), "g", p)
    return m, p


def bellwether():
    return shepherd("bellwether", dict(w="#f3ead6", W="w.7", v="w-1.2", h="#6d5a48", H="h1.4", s="#8a5638", t="s-1.2", e="#f2c14e", k="#2a1a14", r="#b4472e", R="r1", q="r-1.3", b="#6b4326", g="#d9a63c", n="#4d3a2c", N="n1"),
        ["wwWwwWww", "wWwwwwWw", "wsssssSw".replace("S", "s"), "wsssssсw".replace("с", "s"), "skWssWks", "ssstsssst"[:8], "tsskksst", "ttssssstt"[:8]], ["wWwwwWww", "wwwWwwww", "wwWwwwws", "wwwwWwss", "Wwwwwsss", "wwwwwsss", "vwwwwsss", "vvwwwwtt"], ["wWwwWwww", "wwwwwwWw"] * 4,
        (["rRrrrrRr", "rrrqqrrr", "rRrqqrRr", "rrrqqrrr", "rrRqqrrr", "rrrqqrrr", "nnnggnnn", "nNngGgnn".replace("G", "g"), "rrrrrrrr", "rRrrrrRr", "rrrqqrrr", "qqqqqqqq"], ["rRrr", "rrrq"] * 6, ["rRrrrrRr", "rrrrrrrr"] * 6),
        ["wWww", "wwWw", "rrrr", "rRrr", "rrrq", "rrrr", "gggg", "nnnn", "nNnn", "nnnn", "ssss", "tsst"], ["qrrq", "rrrr", "rRrr", "rrrr", "qqqq", "nnnn", "nNnn", "wWww", "wwww", "nnnn", "nNNn", "kkkk"])[0]


def winterfold():
    m, p = shepherd("winterfold", dict(w="#dcecf6", W="#ffffff", v="w-1.3", h="#9fb9cc", H="#e8f6ff*", s="#b7c4d6", t="s-1.2", e="#4fd0ff*", k="#1b2c44", r="#3b5f8f", R="r1", q="r-1.3", b="#8fd8f5*", g="#e8f6ff*", n="#22344f", N="n1", i="#bfeaff*"),
        ["wwWwwWww", "wWwwwwWw", "wssssssw", "wssssssw", "seessees", "sssttsss", "wwwwwwww", "vwwWwwwv"], ["wWwwwWww", "wwwWwwww", "wwWwwwws", "wwwwWwss", "Wwwwwsss", "wwwwwsss", "vwwwwwww", "vvwwwwww"], ["wWwwWwww", "wwwwwwWw"] * 4,
        (["rRrrrrRr", "rrriirrr", "rRriirRr", "rrrqqrrr"] * 2 + ["nnnnnnnn", "rRrrrrRr", "rrrqqrrr", "qqqqqqqq"], ["rRrr", "rrrq"] * 6, ["rRrrrrRr", "rrrrrrrr"] * 6), ["wWww", "wwWw", "rrrr", "rRrr", "rrrq", "rrrr", "iiii", "nnnn", "nNnn", "nnnn", "ssss", "tsst"], ["qrrq", "rrrr", "rRrr", "rrrr", "qqqq", "nnnn", "wWww", "wwww", "wWww", "nnnn", "nNNn", "kkkk"])
    for i in range(7): m.box("body", (-7 + i * 2.1, 16.5 - i % 3, -4.4), (1, 3 + i % 3, 1), "i", p)
    return m


def blackfleece():
    m, p = shepherd("blackfleece", dict(w="#23202a", W="w1.6", v="w-1", h="#d8a53a", H="h1.2", s="#d7b394", t="s-1.2", e="#ff4d3d*", k="#120e14", r="#5a1f35", R="r1.2", q="r-1.2", b="#3a2f3a", g="#d8a53a", n="#17141c", N="n2"),
        ["wwWwwWww", "wWwwwwWw", "wwwwwwww", "gwwwwwwg", "geeggeeg", "gggkkggg", "tsssssst", "ttskkstt"], ["wWwwwWww", "wwwWwwww", "wwWwwwww", "wwwwWwww", "Wwwwwwgg", "wwwwwwgg", "vwwwwsss", "vvwwwwtt"], ["wWwwWwww", "wwwwwwWw"] * 4,
        (["gRrrrrRg", "rgrrrrgr", "rRgrrgRr", "rrrggrrr", "rrRqqrrr", "rrrqqrrr", "nnnggnnn", "nNnggNnn", "rrrrrrrr", "rRrrrrRr", "rrrqqrrr", "qqqqqqqq"], ["rRrr", "rrrq"] * 6, ["rRrrrrRr", "rrrrrrrr"] * 6), ["wWww", "wwWw", "rrrr", "rRrr", "gggg", "nnnn", "nNnn", "nnnn", "gnng", "nnnn", "ssss", "tsst"], ["qrrq", "rrrr", "rRrr", "nnnn", "gggg", "nnnn", "nNnn", "nnnn", "nNnn", "nnnn", "gNNg", "kkkk"], horns=SWEEP)
    return m


def thistledown():
    m, p = shepherd("thistledown", dict(w="#b48ad8", W="w1.2", v="w-1.2", h="#7fae4a", H="h1.2", s="#e8c7a2", t="s-1", e="#4f8f2f", k="#33240f", r="#5f8f3c", R="r1.2", q="r-1.2", b="#6f8a3a", g="#f0e27a", n="#3f5a28", N="n1.2"),
        ["wwWwwWww", "wWwwwwWw", "wswwwsww", "wssssssw", "sWessesW"[:8], "ssstnsss".replace("n", "t"), "tsskksst", "ttsssstt"], ["wWwwwWww", "wwwWwwww", "wwWwwwww", "wwwwWwss", "Wwwwwsss", "wwwwwsss", "vwwwwsss", "vvwwwwtt"], ["wWwwWwww", "wwwwwwWw"] * 4,
        (["RrrrrrrR", "rRrrrrRr", "rrRrrRrr", "rrrRRrrr", "rrrrrrrr", "rRrrrrRr", "nnnggnnn", "rrRrrRrr", "rRrRRrRr", "RrrrrrrR", "qrrqqrrq", "qqqqqqqq"], ["rRrr", "rrrq"] * 6, ["rRrrrrRr", "rrrrrrrr"] * 6), ["wWww", "rrrr", "Rrrr", "rRrr", "rrrq", "qrrq", "ssss", "ssss", "ssss", "nnnn", "ssss", "tsst"], ["qrrq", "rrrr", "RrRr", "qrqr", "ssss", "ssss", "ssss", "nnnn", "nNnn", "nnnn", "nNNn", "kkkk"], horns=CURL[:3], crook=False)
    for s, side in ((-1, "r"), (1, "l")):
        k = m.bone("leaf_" + side, (s, 20, 4), "body"); g = grid(10, 9, ".")
        for y in range(9):
            for x in range(10):
                if abs(y - 4) <= 4 - abs(x - 4) * .75 or (x < 4 and abs(y - 4) < 3): g.r[y][x] = "H" if y == 4 else "h" if (x + y) % 3 else "r"
        a = g if s > 0 else Grid([r[::-1] for r in g.r]); m.cube(k, (1 if s > 0 else -11, 14, 5), (10, 9, 0), None, faces={"north": paint(a, p), "south": paint(Grid([r[::-1] for r in a.r]), p)}, skip=("up", "down", "east", "west"))
    return m


def old_ram():
    m, p = shepherd("old_ram", dict(w="#7c8a5a", W="w1.3", v="w-1.3", h="#8d8a84", H="h1.2", s="#96918a", t="s-1.4", e="#ffe27a*", k="#33312e", r="#6d6962", R="r1.2", q="r-1.4", b="#5d5a54", g="#8d8a84", n="#4c4a46", N="n1.2"),
        ["wwWwwWww", "wWssssWw", "ssssssss", "kkssssks", "seesseek"[:8], "ssttttss", "sttttttS".replace("S", "s"), "wtkkkktw"], ["wWwwwWww", "wwwWwsss", "wwWwssss", "wwwsssss", "Wwssssss", "wwsssstt", "vwwssttt", "vvwwwwtt"], ["wWwwWwww", "ssswwsWs".replace("W", "w")] * 4,
        (["rRrrrrRr", "rrrqqrrr", "RrrrqrRr", "rrRqrrrr", "qrrrrrrq", "rrrwwrrr", "rWwwWwrr", "rrrrrwwr", "qrRrrrrq", "rrrrrrRr", "rwwqqrrr", "qqqqqqqq"], ["rRrr", "rrrq"] * 6, ["rRwwwrRr", "rrrwwrrr"] * 6), ["wWww", "rwWr", "rrrr", "rRrr", "qrrq", "rrrr", "rRRr", "rrwr", "rwwr", "qrrq", "rRRr", "qqqq"], ["qrrq", "rrrr", "rRrr", "rwrr", "qqqq", "rrrr", "rRrr", "rrwr", "rwwr", "rrrr", "rRRr", "kkkk"],
        horns=[(x * 1.18, y + .6, z * 1.35, k * 1.5, r) for x, y, z, k, r in CURL], crook=False)
    for i, (x, y, z, w) in enumerate(((-9, 22, -4, 6), (3, 22, -4, 6), (-3, 24, 3, 6))): m.box("body", (x, y, z), (w, 5 - i % 2, 7 - i), "rRw"[i], p, rot=(0, 0, (10, -10, 0)[i]))
    m.box("rightFore", (-9.4, 11.5, -3), (6, 6, 6), "r", p, mirror="leftFore"); return m


def clockfold():
    m, p = shepherd("clockfold", dict(w="#c9b98f", W="w1", v="w-1.4", h="#b06c34", H="h1.3", s="#d8b04c", t="s-1.4", e="#7dffea*", k="#23201c", r="#4a5a5e", R="r1.4", q="r-1.4", b="#8a5a30", g="#e4c46a", n="#2f3a3e", N="n1.4"),
        ["ggggggсg".replace("с", "g"), "gssssssg", "gsskkssg", "gskeeksg", "gskeeksg", "gsskkssg", "gtktktkg", "gggggggg"], ["ggggggsg", "gsssssss", "gssgsssg", "gsgkgssg", "gssgsssg", "gsssssss", "tstststs", "gggggggg"], ["gggggggg", "gssssssg"] * 4,
        (["gRrrrrRg", "rrggggrr", "rgkkkkgr", "gkkekkkg", "gkkeekkg", "gkkkkkkg", "rgkkkkgr", "rrggggrr", "nnnnnnnn", "rRrrrrRr", "rgrggrgr", "qqqqqqqq"], ["rRrr", "rgrq"] * 6, ["rRrrrrRr", "rrrggrrr"] * 6), ["gssg", "ssss", "gttg", "rRrr", "rrrr", "gggg", "sSSs".replace("S", "g"), "ssss", "gttg", "ssss", "kgkg", "kkkk"], ["gssg", "rrrr", "rRrr", "rrrr", "gggg", "gttg", "ssss", "sggs", "ssss", "gttg", "gggg", "kkkk"], wool=False)
    n = m.bone("gear", (0, 19, 4), "body"); m.box(n, (-5, 14, 3), (10, 10, 1), "g", p); m.box(n, (-2, 17, 2.4), (4, 4, 3), "h", p)
    for i in range(8): m.box(n, (-1, 24, 3), (2, 2, 1), "h", p, rot=(0, 0, i * 45), pivot=(0, 19, 4))
    m.box("body", (-7, 21, -3.4), (14, 3, 7), "g", p); m.box("head", (-1, 32, -1), (2, 4, 2), "g", p); m.box("head", (-2, 35, -2), (4, 1, 4), "h", p); return m


def pell_quarry():
    """A mason who carries her scaffold: timber frame and pulley over the shoulders, a maul as long as she is tall."""
    p = Pal(hard="bkg", s="#c58e62", t="s-1.1", h="#6a6560", H="h1.4", e="#3a6ea5", W="#ffffff", k="#2a2420", a="#8a5f38", A="a1", x="a-1.4", o="#d9cbb0", O="o1", c="o-1.2", b="#a9763f", g="#9aa1a6", G="g1.2", n="#48505a", N="n1.2", y="#e2b93b")
    f = ["hHhhhhHh", "hhhhhhhh", "yyyyyyyy", "ssssssss", "sWessesW"[:8], "ssststss", "sssttsss", "tssssstt"[:8]]; sd = ["hHhhhhhh", "hhhhHhhh", "yyyyyyyy", "hhhhssss", "hhhsssss", "hhssssss", "hsssssss", "ttttsstt"]
    m = biped("pell_quarry", p, HEAD(f, sd, ["hHhhhhHh", "hhhhhhhh", "yyyyyyyy", "hhHhhHhh"] + ["hhhhhhhh"] * 2 + ["shhhhhhs", "tssssstt"[:8]]), BODY(["oxooooxo", "oxaaaaxo", "oxaAAaxo", "caaaaaac", "caaAaaac", "caaaaaac", "xgxxxxgx", "aaaAAaaa", "aaaaaaaa", "aAaaaaAa", "aaaaaaaa", "xaaxxaax"], ["oOoo", "occo"] * 3 + ["xxxx"] + ["nNnn"] * 5, ["oxOoOoxo", "ooxooxoo", "oooxxooo"] * 2 + ["xxxxxxxx"] + ["nNnnnnNn"] * 5),
              LIMB(["oOOo", "oooo", "oOoo", "cccc", "ssss", "sSss".replace("S", "s"), "ssts", "xxxx", "aAAa", "aaaa", "aAAa", "xaax"]), LIMB(["nNNn", "nnnn", "nNnn", "nnnn", "gggg", "nnnn", "nNnn", "xxxx", "aAAa", "aaaa", "aAAa", "xxxx"]), head_top=["hhHhhHhh"] * 8, bounds=(5, 6, 1.7))
    m.box("head", (-2, 31, 3), (4, 4, 4), "h", p)
    for s in (-1, 1): m.box("rightArm" if s < 0 else "leftArm", (s * 6.5 - 2.5, 20, -3), (5, 5, 6), "o", p); m.box("body", (s * 6 - .5, 12, 4), (1, 26, 1), "b", p); m.box("body", (s * 6 - .5, 12, 9), (1, 26, 1), "b", p); m.box("body", (s * 6 - .5, 36, 4), (1, 1, 6), "b", p)
    for y in (16, 26, 37): m.box("body", (-7, y, 4), (14, 1, 1), "b", p); m.box("body", (-7, y, 9), (14, 1, 1), "b", p)
    m.box("body", (-5, 17, 5), (10, 1, 4), "a", p); m.box("body", (-4, 18, 5), (5, 4, 3), "g", p); m.box("body", (1, 18, 5), (3, 3, 4), "G", p)
    q = m.bone("load", (0, 37, 7), "body"); m.box(q, (-.3, 30, 6.7), (.6, 7, .6), "k", p); m.box(q, (-2, 26, 5), (4, 4, 4), "o", p)
    w = m.bone("maul", (-6, 12, 0), "rightHand"); m.box(w, (-6.5, 11.5, -15), (1, 1, 24), "b", p); m.box(w, (-9, 9, -21), (6, 6, 8), "g", p); m.box(w, (-9.4, 8.6, -19), (6.8, 6.8, 1), "k", p); return m


def mother_tansy():
    """A beekeeper: a veil box under a wide straw brim, skirts wound like a skep, a brass smoker, and her bees."""
    p = Pal(hard="kg", y="#e8bb4a", Y="y1", z="y-1.3", s="#5b3a2a", v="#3a3f36", V="v1.2", w="#f4ecd4", W="w.7", c="w-1.2", k="#1f1a14", g="#b98a3c", G="g1.2", l="#ffcf5a*", o="#7a5a34", m="#7d8f5a", M="m1")
    f = ["vVvvvvVv", "vvvvvvvv", "vVvvvvVv", "vvvvvvvv", "vllvvllv", "vvvvvvvv", "vVvvvvVv", "vvvvvvvv"]
    m = biped("mother_tansy", p, HEAD(f, ["vVvvvVvv", "vvvvvvvv"] * 4, ["vVvvvvVv", "vvvvvvvv"] * 4), BODY(["wWwwwwWw", "wwmmmmww", "wmmMMmmw", "wmmmmmmw", "wwmMMmww", "wwmmmmww", "oooggooo", "yYyyyyYy", "zzzzzzzz", "yYyyyyYy", "yyyyyyyy", "zzzzzzzz"], ["wWww", "wwwc"] * 3 + ["oooo"] + ["yYyy", "zzzz"] * 2 + ["yyyy"], ["wWwwwwWw", "wwwwwwww"] * 3 + ["oooooooo"] + ["yYyyyyYy", "zzzzzzzz"] * 2 + ["yyyyyyyy"]),
              LIMB(["wWWw", "wwww", "wWww", "cwwc", "wwww", "cccc", "oooo", "oOOo".replace("O", "o"), "wwww", "wWWw", "wwww", "cwwc"]), LIMB(["zzzz"] * 6 + ["oooo"] * 4 + ["kkkk"] * 2), head_top=["yYyyyyYy"] * 8, bounds=(5, 5, 1.5))
    m.box("head", (-7, 31, -7), (14, 1, 14), "y", p); m.box("head", (-4, 32, -4), (8, 3, 8), "Y", p); m.box("head", (-4.4, 32, -4.4), (8.8, 1, 8.8), "o", p); m.box("head", (-4.8, 23, -4.8), (9.6, 8, 9.6), "v", p) if False else None
    s = m.bone("skirt", (0, 13, 0), "waist")
    for i, (r, y) in enumerate(((5, 11), (6, 8.6), (6.6, 6), (7, 3.4), (6.6, 1.4))): m.box(s, (-r, y, -r * .8), (r * 2, 2.6 if i < 4 else 2, r * 1.6), "yzyzy"[i], p)
    q = m.bone("smoker", (-6, 12, 0), "rightHand"); m.box(q, (-8, 8, -7), (4, 6, 4), "g", p); m.box(q, (-7.4, 14, -9), (2.8, 2, 4), "G", p); m.box(q, (-7.6, 8.4, -3), (3, 5, 2), "o", p)
    b = m.bone("bees", (0, 26, 0), "root") if "root" in m.bones else m.bone("bees", (0, 26, 0))
    for i in range(7):
        a = i * .9; n = m.bone(f"bee{i}", (math.cos(a) * 11, 22 + i % 4 * 4, math.sin(a) * 11), b); x, y, z = math.cos(a) * 11, 22 + i % 4 * 4, math.sin(a) * 11
        m.box(n, (x - .8, y - .8, z - 1.2), (1.6, 1.6, 2.4), "l" if i % 2 else "y", p); m.box(n, (x - .85, y - .85, z - .3), (1.7, 1.7, .8), "k", p); m.box(n, (x - 1.8, y + .8, z - .6), (3.6, .2, 1.2), "W", p)
    return m


WOOD = dict(oak=("#8a5a34", "#d9a63c", "#ffd88a"), frost=("#8fb6d4", "#eef8ff", "#8fe4ff"), black=("#2b2530", "#d8a53a", "#ff6a55"), thorn=("#5f8a3c", "#b48ad8", "#d8ff9a"), stone=("#7f7b74", "#9ba36f", "#fff0a8"), brass=("#a8763a", "#e4c46a", "#8dffee"))


def doors():
    """One door in six materials. The far side is a separate plane, so it only shows while the leaf is open."""
    for n in DOORS:
        a, g, l = WOOD[n]; p = Pal(hard="dg", d=a, D="d1", x="d-1.5", g=g, l=l + "*", k="#07060c*", n="#17122a*", s="#ffffff*"); m = Pix("door", (6, 6, 1.6)); m.bone("root", (0, 0, 0)); m.bone("tilt", (0, 0, 0), "root")
        for o, z in (((-10, 0, -2), (2, 34, 4)), ((8, 0, -2), (2, 34, 4)), ((-10, 34, -2), (20, 2, 4)), ((-11, 36, -2.5), (22, 1, 5))): m.box("tilt", o, z, "d", p)
        m.box("tilt", (-2, 37, -1), (4, 4, 2), "g", p); m.box("tilt", (-1, 38, -1.4), (2, 2, 1), "l", p)
        far = grid(16, 34, "k"); r = np.random.default_rng(DOORS.index(n) + 5)
        for y in range(34):
            for x in range(16): e = min(x, 15 - x, y, 33 - y); far.r[y][x] = "l" if e == 0 else "n" if e < 3 or r.random() < .25 else "s" if r.random() < .06 else "k"
        m.bone("far", (0, 17, 0), "tilt"); m.cube("far", (-8, 0, 0), (16, 34, 0), None, faces={"north": paint(far, p), "south": paint(far, p)}, skip=("up", "down", "east", "west"))
        leaf = grid(16, 34, "d")
        for y0, y1 in ((3, 15), (19, 31)):
            for x0 in (2, 9): leaf.rect(x0, y0, x0 + 5, y1, "x"); leaf.rect(x0 + 1, y0 + 1, x0 + 4, y1 - 1, "D")
        for y in range(34): leaf.r[y][0] = "x"
        leaf.rect(12, 16, 15, 19, "g"); leaf.r[18][13] = "k"; back = Grid([q[::-1] for q in leaf.r])
        m.bone("leaf", (8, 0, -1), "tilt"); m.cube("leaf", (-8, 0, -2), (16, 34, 1), solid("x", p), faces={"north": paint(leaf, p), "south": paint(back, p)}); m.box("leaf", (-7, 16, -3.4), (2, 2, 2), "g", p)
        m.bake(); m.save("models/entity/door.geo.json", f"textures/entity/door_{n}.png", [("geometry.doom.door", None)])


SHOT = ["masonry", "bee", "burr", "cog", "wool"]


def shots():
    m = Pix("shots", (3, 3, .5)); m.bone("root", (0, 4, 0)); p = Pal(hard="oyghk", o="#d9cbb0", x="o-1.2", y="#f0bf3c*", k="#1f1a14", w="#ffffff", t="#7fae4a", h="#b48ad8", g="#e4c46a", b="#b06c34", f="#f3ead6", F="f-1")
    def R(n): return m.bone(n, (0, 4, 0), "root"), dict(tag=n)
    b, T = R("masonry"); m.box(b, (-4, 1, -5), (8, 6, 10), "o", p, rot=(14, 20, 8), **T); m.box(b, (-3, 6, -3), (5, 2, 5), "x", p, rot=(14, 20, 8), **T)
    b, T = R("bee"); m.box(b, (-1.5, 2.5, -2.5), (3, 3, 5), "y", p, **T); m.box(b, (-1.6, 2.4, -.5), (3.2, 3.2, 1), "k", p, **T); m.box(b, (-1.6, 2.4, 1.4), (3.2, 3.2, .8), "k", p, **T); m.box(b, (-4, 5.6, -1), (8, .3, 2), "w", p, **T)
    b, T = R("burr"); m.box(b, (-2, 2, -2), (4, 4, 4), "h", p, **T); [m.box(b, (-.5, 0, -.5), (1, 8, 1), "t", p, rot=r, **T) for r in ((0, 0, 0), (90, 0, 0), (0, 0, 90), (45, 0, 45), (45, 0, -45))]
    b, T = R("cog"); m.box(b, (-3, 3.4, -3), (6, 1.2, 6), "g", p, **T); [m.box(b, (-1, 3.4, 3), (2, 1.2, 1.6), "b", p, rot=(0, i * 60, 0), pivot=(0, 4, 0), **T) for i in range(6)]
    b, T = R("wool"); m.box(b, (-3, 1, -3), (6, 6, 6), "f", p, rot=(10, 20, 0), **T); m.box(b, (-2, 2, -4), (4, 4, 8), "F", p, **T)
    m.bake(); m.save("models/entity/shots.geo.json", "textures/entity/shots.png", [(f"geometry.doom.p_{t}", t) for t in SHOT])


def build():
    for n in KIN: m = globals()[n](); m.bake(); m.save(f"models/entity/{n}.geo.json", f"textures/entity/{n}.png", [(f"geometry.doom.{n}", None)]); print(n, m.tex_size, m.cube_count())
    doors(); shots()


if __name__ == "__main__":
    build()
    import preview as pv
    it = lambda n, **k: pv.item(f"models/entity/{n}.geo.json", f"geometry.doom.{n}", f"textures/entity/{n}.png", **k)
    two = lambda l: [it(n, pos=[((len(l) - 1) / 2 - i) * 46 + dx, 0, 0], yaw=y) for i, n in enumerate(l) for dx, y in ((11, 24), (-11, 156))]
    door = lambda n, **k: pv.item("models/entity/door.geo.json", "geometry.doom.door", f"textures/entity/door_{n}.png", **k)
    pv.render([dict(out="ajar1.png", w=1800, h=640, dist=165, yaw=0, pitch=4, target=[0, 20, 0], bg="#7ba4d6", items=two(KIN[:4])), dict(out="ajar2.png", w=1800, h=640, dist=165, yaw=0, pitch=4, target=[0, 20, 0], bg="#7ba4d6", items=two(KIN[4:])),
               dict(out="ajar3.png", w=1800, h=520, dist=170, yaw=0, pitch=6, target=[0, 20, 0], bg="#7ba4d6", items=[door(n, pos=[(2.5 - i) * 32, 0, 0], yaw=18) for i, n in enumerate(DOORS)])])
