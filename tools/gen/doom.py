"""Doctor Doom suit: four armour pieces (attachables) sharing one texture, on the player's own skeleton.

Per the evidence log: riveted silver mask, dark green hooded cloak with clasps joined by a chain, gridded green tunic,
silver plate limbs. Drawn as pixel art at one texel per model pixel, like vanilla armour.
"""
from pixel import *

P = Pal(hard="mpyb", m="#b4bfcc", M="m1", n="m-1", d="m-2.2", k="#1a201e", e="#46ff8c*", E="#d8ffe6*", p="#98a4b4", q="p-1.4", g="#2f7d49", G="g1", h="g-1", c="#22603a", C="c1", x="c-1.2", l="#123a22", y="#e8b843", Y="y1", z="y-1.4", b="#6d4524")


def player_bones(m):
    for n, p, q in (("root", (0, 0, 0), None), ("waist", (0, 12, 0), "root"), ("body", (0, 24, 0), "waist"), ("head", (0, 24, 0), "body"), ("rightArm", (-5, 22, 0), "body"), ("leftArm", (5, 22, 0), "body"), ("rightLeg", (-1.9, 12, 0), "root"), ("leftLeg", (1.9, 12, 0), "root")):
        m.bone(n, p, q)


def build():
    m = Pix("doom_suit", (4, 4, 1.5)); player_bones(m)
    H, C, L, B = dict(tag="helm"), dict(tag="chest"), dict(tag="legs"), dict(tag="boots")
    # ---- helm: the mask, then a deep hood standing off it
    face = ["nMMMMMMn", "MmmMMmmM", "nmmmmmmn", "kkkddkkk", "keEnnEek", "MmnmmnmM", "mnkkkknm", "nmmmmmmn"]
    side = ["mmmmmmmm", "mMMMMmmm", "mmmmmddm", "mmmmmmdd", "mMmmmmdk", "mmmmmmmm", "nmmmMmmn", "nnnnnnnn"]
    m.skin("head", (-4, 24, -4), (8, 8, 8), Grid([s + f + s[::-1] + "mmmmmmmm" for s, f in zip(side, face)]), P, inflate=.55, **H)
    m.box("head", (-4, 29, -6), (8, 1, 1), "M", P, **H); m.box("head", (-1, 26, -5.8), (2, 3, 1), "m", P, **H); m.box("head", (-3, 23, -5.4), (6, 1, 1), "n", P, **H)
    m.bone("hood", (0, 24, 0), "head")
    hf = ["ccCCCCCCcc", "cCxxxxxxCc", "Cx......xC"] + ["Cx......xC"] * 6 + ["cx......xc", "xc......cx"]
    hs = ["cccCcccCcC", "cCccCccccC", "ccccCccCcC", "cCcccccCcC", "cccCcccccC", "cCccccCccC", "ccccCccccC", "cCcccccCcC", "cccCccccCC", "xccccxcccC", "xxcxxxcxxc"]
    hb = ["ccCccccCcc", "cCccCcccCc", "ccccCcCccc", "cCcccccccC", "ccCcCccCcc", "cccccccccc", "cCccCcccCc", "cccccCcccc", "cCcccccCcc", "xccCccccxc", "xxcxxccxxx"]
    m.skin("hood", (-5, 23, -5), (10, 11, 10), Grid([s + f + s[::-1] + b for s, f, b in zip(hs, hf, hb)]), P, inflate=.2, top=grid(10, 10, "c"), bottom=grid(10, 10, "."), **H)
    m.box("hood", (-4, 33, -7), (8, 1, 2), "C", P, **H); m.box("hood", (-5, 34, -3), (10, 1, 7), "c", P, **H); m.box("hood", (-3, 31, 5), (6, 3, 2), "c", P, **H)
    for s in (-1, 1): m.box("hood", (s * 5.5 - .5, 24, -6), (1, 9, 2), "C", P, **H)
    # ---- chest: gridded tunic, plate collar, clasps, chain, belt
    tb = ["hgghhggh", "ghgGGghg", "gGhggGhg"[:8], "hgghhggh", "ghgggghg", "gGhggGhg", "hgghhggh", "ghgggghg", "gghgghgg", "zYyYYyYz", "zyYzzYyz", "ghhgghhg"]
    ts = ["hggh", "ghhg", "gggg", "hggh", "ghhg", "gggg", "hggh", "ghhg", "gggg", "yYYy", "yzzy", "hggh"]
    m.skin("body", (-4, 12, -2), (8, 12, 4), Grid([s + f + s[::-1] + f for f, s in zip(tb, ts)]), P, inflate=.5, **C)
    m.box("body", (-3, 23, -3), (6, 2, 6), "m", P, **C)
    m.box("body", (-7, 22, -3), (14, 2, 6), "c", P, inflate=.25, **C)
    m.skin("body", (-2, 12, -4), (4, 3, 1), ["yYyyYyyyyy", "yyEEyyyyyy", "zzyyzzzzzz"], P, **C)
    for s in (-1, 1):
        m.skin("body", (s * 4 - 1.5, 20, -4), (3, 3, 1), ["yYYyyYYy", "yYeyyyyy", "zyyzzyyz"], P, **C)
    for k, (x, y) in enumerate(((-3, 20), (-2, 19), (-1, 19), (0, 19), (1, 19), (2, 20))): m.box("body", (x, y, -3.6), (1, 1, 1), "yz"[k % 2], P, **C)
    for n, z in (("skirt_f", -3), ("skirt_b", 2)):
        m.bone(n, (0, 12, z + .5), "body"); g = grid(8, 6, "g")
        for y in range(6):
            for x in range(8): g.r[y][x] = "h" if (x + y) % 4 == 0 or (x - y) % 4 == 0 else "g"
        g.rows(5, 6, "y").rect(0, 0, 1, 6, "y").rect(7, 0, 8, 6, "y")
        m.cube(n, (-4, 6, z), (8, 6, 1), solid("g", P), faces={"north": paint(g, P), "south": paint(g, P)}, **C)
    # arms: pauldron, plates, glowing gauntlet
    A = dict(mirror="leftArm", tag="chest")
    arm = ["pmmp", "mMMm", "pppp", "qqqq", "mMmm", "pmmp", "qqqq", "mMMm", "mEEm", "pmmp", "mMMm", "qdqd"]
    m.skin("rightArm", (-8, 12, -2), (4, 12, 4), Grid([a * 4 for a in arm]), P, inflate=.44, **A)
    m.box("rightArm", (-9, 21, -3), (5, 3, 6), "m", P, rot=(0, 0, 6), inflate=.2, **A); m.box("rightArm", (-9, 19, -3), (4, 2, 6), "p", P, rot=(0, 0, 10), **A)
    m.box("rightArm", (-9, 16, -3), (6, 1, 6), "M", P, **A); m.box("rightArm", (-10, 13, -1), (1, 4, 2), "n", P, **A)
    # cloak: four hinged spans plus side falls
    prev, w, y = "body", (12, 13, 14, 15), 23
    for k, h in enumerate((6, 6, 5, 5)):
        b = m.bone("cloak_" + "abcd"[k], (0, y, 3), prev); prev = b; g = grid(w[k], h, "c")
        for x in range(1, w[k], 3): g.rect(x, 0, x + 1, h, "C")
        for x in range(3, w[k], 6): g.rect(x, 0, x + 1, h, "x")
        inn = grid(w[k], h, "l")
        if k == 3:
            for i, x in enumerate(range(w[k])):
                if i % 3 == 1: g.r[h - 1][x] = inn.r[h - 1][x] = "."
        m.cube(b, (-w[k] / 2, y - h, 3), (w[k], h, 1), solid("c", P), faces={"south": paint(g, P), "north": paint(inn, P)}, skip=("down",) if k == 3 else (), **C); y -= h
    for s, n in ((-1, "cloak_r"), (1, "cloak_l")):
        m.bone(n, (s * 6.5, 23, 2), "body"); m.box(n, (s * 6.5 - .5, 9, 1), (1, 13, 2), "c", P, **C)
    # ---- legs and boots
    leg = ["mMMm", "pmmp", "qqqq", "pmmp", "mMMm", "pppp", "qqqq", "mMMm", "pmmp", "pmmp", "qqqq", "pppp"]
    G = Grid([a * 4 for a in leg])
    m.skin("rightLeg", (-3.9, 5, -2), (4, 7, 4), G.cut(0, 0, 16, 7), P, inflate=.35, mirror="leftLeg", **L)
    m.box("rightLeg", (-2.9, 5, -3), (2, 2, 1), "M", P, inflate=.2, mirror="leftLeg", **L)
    m.skin("rightLeg", (-3.9, 0, -2), (4, 5, 4), G.cut(0, 7, 16, 5), P, inflate=.5, mirror="leftLeg", **B)
    m.box("rightLeg", (-3.9, 0, -4), (4, 2, 2), "p", P, inflate=.25, mirror="leftLeg", **B); m.box("rightLeg", (-4.4, 5, -2.5), (5, 1, 5), "M", P, inflate=.1, mirror="leftLeg", **B)
    m.box("rightLeg", (-2.9, 1, 2.2), (2, 2, 1), "e", P, mirror="leftLeg", **B)
    m.bake()
    m.save("models/entity/doom_suit.geo.json", "textures/entity/doom_suit.png", [("geometry.doom.suit", None), ("geometry.doom.helm", "helm"), ("geometry.doom.chest", "chest"), ("geometry.doom.legs", "legs"), ("geometry.doom.boots", "boots")])
    return m


if __name__ == "__main__":
    m = build(); print(m.tex_size, m.cube_count())
    import preview as pv
    it = lambda **k: pv.item("models/entity/doom_suit.geo.json", "geometry.doom.suit", "textures/entity/doom_suit.png", **k)
    pv.render([dict(out="doom.png", w=1700, h=760, dist=84, yaw=0, target=[0, 16.5, 0], bg="#7ba4d6", items=[it(pos=[-27, 0, 0], yaw=160), it(pos=[0, 0, 0], yaw=-24), it(pos=[27, 0, 0], yaw=18)])])
