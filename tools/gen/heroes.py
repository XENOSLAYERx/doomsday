"""The ten heroes as hand-drawn Minecraft skins plus a few block-sized 3D pieces (hair, weapons, helmets, capes)."""
from pixel import *


def HEAD(front, side, back): return Grid([s + f + s[::-1] + b for f, s, b in zip(front, side, back)])
def BODY(front, side, back): return Grid([s + f + s[::-1] + b for f, s, b in zip(front, side, back)])
def LIMB(front, out=None, back=None, inn=None):
    out, back, inn = out or front, back or front, inn or out or front
    return Grid([o + f + i + b for o, f, i, b in zip(out, front, inn, back)])


HAIR_SIDE = ["hhhhhhhh", "hhhhhhhh", "hhhhhhhi", "hhhhhiss", "hhhhtsss", "ihhhtsss", "iihissss", "ssssssss"]
HAIR_BACK = ["hhhhhhhh", "hhHhhHhh", "hhhhhhhh", "hhhhhhhh", "hhhhhhhh", "ihhhhhhi", "iihhhhii", "sssssss" + "s"]
TOP = ["hhhhhhhh", "hhHhhhHh", "hhHhhhHh", "hhhhHhhh", "hHhhHhhh", "hHhhhhHh", "hhhHhhHh", "hhhHhhhh"]
SKIN = dict(s="#e6b48f", t="s-1", w="#ffffff", n="s-.5")


def hammer(m, bone="rightHand", at=(-6, 12, 0)):
    p = Pal(hard="ad", a="#a9b4c2", d="a-1.5", l="#7a4d2a", L="l1", y="#d8b24a")
    x, y, z = at; b = m.bone("mjolnir", (x, y, z), bone)
    m.box(b, (x - .5, y - .5, z - 5), (1, 1, 8), "l", p); m.box(b, (x - .5, y - .5, z + 3), (1, 1, 1), "y", p)
    art = ["ddddd", "aaaaa", "aaaaa", "aadaa", "adada", "aadaa", "aaaaa", "aaaaa", "ddddd"]
    m.cube(b, (x - 2.5, y - 4.5, z - 10), (5, 9, 5), solid("a", p), faces={f: paint(art, p) for f in ("north", "south", "east", "west")})


def disc(px, pal, d=12):
    """Round pixel shield drawn from ring radii."""
    g = grid(d, d, "."); c = (d - 1) / 2
    for y in range(d):
        for x in range(d):
            r = ((x - c) ** 2 + (y - c) ** 2) ** .5
            for lim, ch in px:
                if r < lim: g.r[y][x] = ch; break
    return g


SHIELD = Pal(hard="rb", r="#cf2b36", w="#e8edf3", b="#2a55b8", S="#ffffff", g="#8d97a5", l="#6b4426")
def shield_face():
    g = disc([(1.9, "b"), (2.9, "b"), (4.1, "r"), (5.2, "w"), (6.2, "r")], SHIELD)
    g.put(4, 4, " SS ", "SSSS", " SS ", "S  S"); return g


def shield(m, bone="leftFore", at=(8, 15, 0), name="shield", tag=None, flat=False):
    """Blocky round shield: three crossed slabs, one pixel thick, painted from one 12x12 disc."""
    x, y, z = at; b = m.bone(name, at, bone) if bone else name; g = shield_face(); back = disc([(6.2, "g")], SHIELD); back.rect(4, 5, 8, 7, "l")
    for (a, w, c, d) in ((0, 12, 3, 6), (1, 10, 1, 10), (3, 6, 0, 12)):
        off = {0: 0., 1: .02, 3: .04}[a]
        if flat:
            m.cube(b, (x - 6 + a, y - .5 - off, z - 6 + c), (w, 1 + 2 * off, d), solid("r", SHIELD), faces={"up": paint(g.cut(a, c, w, d), SHIELD), "down": paint(back.cut(a, c, w, d), SHIELD)}, tag=tag)
        else:
            m.cube(b, (x + .3 - off, y + 6 - c - d, z - 6 + a), (1 + 2 * off, d, w), solid("r", SHIELD), faces={"west": paint(g.cut(a, c, w, d), SHIELD), "east": paint(back.cut(a, c, w, d), SHIELD)}, tag=tag)


def steve():
    p = Pal(h="#d8a548", i="h-1.2", H="h1", e="#9a6a2c", b="#2f7be0", m="#b9705a", k="#30343f", K="k1", l="k-1", j="#3f64a8", J="j1", q="j-1", o="#75492a", O="o1", u="o-1", c="#5a371f", y="#f0cf6a", **SKIN)
    front = ["hhhhhhhh", "hhHHhhHh", "hhssssih", "seessees", "swbssbws", "sssttsss", "sssmmsss", "tsssssst"]
    hat = HEAD(["hHhhhHhh", "h.hHh.hh", "h......h", "........", "........", "........", "........", "........"], ["hhhhhhhh", "hhHhhhHh", "hhhhhh.h", "hhhh....", "hhh.....", ".h......", "........", "........"], ["hhhhhhhh", "hHhhhHhh", "hhhhhhhh", "hhhHhhhh", "h.hhhh.h", "..h.h...", "........", "........"])
    tee = ["kkksskkk", "kKKkkKKk", "kKKKKKKk", "kKKllKKk", "kllkklkk", "kkkllkkk", "kkkkkkkk", "kkkllkkk", "kkkkkkkk", "lkkkkkkl", "cccyyccc", "jjjjjjjj"]
    body = BODY(tee, ["kkkk"] * 9 + ["lkkl", "cccc", "jjjj"], ["kkkkkkkk", "kKKkkKKk", "kKKllKKk", "kkkllkkk"] + ["kkkllkkk"] * 5 + ["lkkkkkkl", "cccccccc", "jjjjjjjj"])
    arm = LIMB(["kkkk", "kKKk", "kkkk", "llll", "tsst", "ssss", "ssss", "cccc", "ssss", "ssss", "sssn", "tsts"], ["kkkk", "kKKk", "kkkk", "llll", "ssst", "ssss", "ssss", "cccc", "ssss", "ssss", "ssss", "ssss"])
    leg = LIMB(["jjjj", "jjJj", "jjjj", "jjJj", "jjjj", "qjjq", "jJjj", "qqqq", "oOOo", "ouuo", "oOOo", "uuuu"], ["jjqj", "jjqj", "jjqj", "jjqj", "jjqj", "jjqj", "jjqj", "qqqq", "oooo", "oooo", "ooOo", "uuuu"])
    m = biped("steve_rogers", p, HEAD(front, HAIR_SIDE, HAIR_BACK), body, arm, leg, hat=hat, head_top=TOP, hat_top=TOP)
    m.box("head", (-3, 32, -5), (6, 2, 3), "h", p, rot=(8, 0, 0)); m.box("head", (-4, 32, -2), (8, 1, 4), "h", p); m.box("head", (0, 33, -5), (3, 1, 4), "H", p, rot=(8, 0, 0))
    m.skin("rightShin", (-4, 0, -4), (4, 2, 2), ["ooooooOOoooo"[:12], "uuuuuuuuuuuu"], p, inflate=.02, mirror="leftShin")
    hammer(m); shield(m)
    return m


def thor():
    p = Pal(hard="advg", h="#eabb52", i="h-1.2", H="h1", e="#a8752c", b="#3f9be8", m="#a55f48", a="#464e60", A="a1", x="a-1.5", d="#d3deec", D="d-1.5", g="#e6b440", G="g1", c="#c7222f", C="c1", q="c-1.2", k="#2e3341", K="k1", v="#a7b4c6", V="v1", o="#76502e", u="o-1", **SKIN)
    front = ["hhhhhhhh", "hhHhhHhh", "hssssssh", "seessees", "swbssbws", "issttssi", "iihmmhii", "ihhhhhhi"]
    side = ["hhhhhhhh", "hhHhhhhh", "hhhhhhhi", "hhhhhiss", "hhhhisss", "hHhhissi", "hhhhiiih", "hhhhiihh"]
    back = ["hhhhhhhh", "hhHhhHhh", "hhhhhHhh", "hHhhhhhh", "hHhhHhhh", "hhhhHhhh", "hhHhhhhh", "ihihhihi"]
    hat = HEAD(["hhhhhhhh", "hhhhhhhh", "hh....hh", "h......h", "h......h", "i......i", "i......i", "........"], ["hhhhhhhh", "hhHhhhhh", "hhhhhhhh", "hhhhhh.h", "hhHhhh.h", "hhhhhh.i", "hhhhhi..", "hihihi.."], back)
    bf = ["aaassaaa", "addaadda", "aDDaaDDa", "axaaaaxa", "aaAxxAaa", "addaadda", "aDDaaDDa", "aaaxxaaa", "xaAaaAax", "xxaaaaxx", "gGgGGgGg", "kkkkkkkk"]
    body = BODY(bf, ["aaaa", "aAAa", "xxxx", "aaaa", "aAAa", "xxxx", "aaaa", "aAAa", "xxxx", "aaaa", "gGgg", "kkkk"], ["aaaaaaaa"] * 10 + ["gggggggg", "kkkkkkkk"])
    arm = LIMB(["vVVv", "dddd", "tsst", "snss", "ssss", "tsst", "gggg", "vVVv", "vvvv", "gggg", "ssss", "tsts"], ["vVVv", "dddd", "ssst", "ssss", "ssss", "sstt", "gggg", "vVVv", "vvvv", "gggg", "ssss", "ssss"])
    leg = LIMB(["kkkk", "kKKk", "kkkk", "kkkk", "kKKk", "gggg", "vVVv", "vvvv", "vVVv", "gggg", "oooo", "uuuu"], ["kkkk", "kkkk", "kkkk", "kkkk", "kkkk", "gggg", "oooo", "oooo", "oooo", "gggg", "oooo", "uuuu"])
    m = biped("thor", p, HEAD(front, side, back), body, arm, leg, hat=hat, head_top=TOP, hat_top=TOP)
    m.box("head", (-4, 20, 2), (8, 6, 3), "h", p); m.box("head", (-3, 18, 3), (6, 2, 2), "i", p)
    for s in (-1, 1):
        m.box("body", (s * 6.5 - 2.5, 23, -3), (5, 2, 6), "v", p, rot=(0, 0, s * 8)); m.box("body", (s * 3 - 1, 22, -3), (2, 2, 1), "d", p)
    m.skin("rightShin", (-4, 0, -4), (4, 2, 2), ["oooooooooooo", "uuuuuuuuuuuu"], p, inflate=.02, mirror="leftShin")
    cape(m, p, "c", "q", w=12, segs=(7, 7, 7), y=24)
    b = m.bone("stormbreaker", (-6, 12, 0), "rightHand"); w = Pal(hard="ab", a="#9fb0c4", b="#cfe0f2", l="#8a6236", L="l1", d="a-1.5", g="#8fdcff*")
    m.box(b, (-6.5, 11.5, -12), (1, 1, 20), "l", w); m.box(b, (-7, 9, -15), (2, 6, 4), "a", w); m.box(b, (-6.5, 5, -17), (1, 5, 7), "b", w); m.box(b, (-6.5, 3, -18), (1, 2, 9), "a", w)
    m.box(b, (-6.5, 15, -15), (1, 3, 4), "a", w); m.box(b, (-7, 11, -14), (2, 1, 2), "g", w)
    b = m.bone("odinforce", (0, 28, 0), "head"); y = Pal(g="#ffd45a*", w="#fffbe0*")
    for k, (x, z) in enumerate(((-5, -5), (0, -6), (4, -5), (5, 0), (4, 4), (0, 5), (-5, 4), (-6, 0))): m.box(b, (x, 34, z), (1, 2 + k % 2 * 2, 1), "gw"[k % 2], y)
    return m


def cyclops():
    p = Pal(hard="g", h="#6b4226", i="h-1", H="h1", m="#a8604a", u="#2b5ad6", U="u1", d="u-1.2", g="#f7c531", G="g1", x="g-1.2", r="#e0302c", q="r-1.5", V="#ff3a2a*", W="#ffd0c0*", **SKIN)
    front = ["hhhhhhhh", "hHhhhHhh", "hhisssih", "ssssssss", "ssssssss", "sssttsss", "ssmmmmss", "tsssssst"]
    hat = HEAD(["hHhhHhhh", "hh.hh..h"] + ["........"] * 6, ["hhhhhhhh", "hhHhhhhh", "hhhhhh..", "hhh.....", "hh......"] + ["........"] * 3, ["hhhhhhhh", "hHhhhHhh", "hhhhhhhh", "hhhhhhhh", "h.hh.hhh"] + ["........"] * 3)
    bf = ["gguuuugg", "uggUUggu", "uuggrguu"[:8], "uuugguuu", "uUUgGUUu", "uuuuuuuu", "uuuddauu".replace("a", "u"), "uuuuuuuu", "duuuuuud", "gggqqggg", "gGgrrgGg", "uuuuuuuu"]
    bf[2], bf[3], bf[4] = "uuggggu" + "u", "uuuggUuu", "uUUuuUUu"
    body = BODY(bf, ["uuuu", "uggu", "uuuu", "uddu", "uddu", "uddu", "uddu", "uddu", "uddu", "gggg", "gGGg", "uuuu"], ["gguuuugg", "uggUUggu", "uuggggUu", "uuugguuu"] + ["uuuuuuuu"] * 5 + ["gggggggg", "gGggggGg", "uuuuuuuu"])
    arm = LIMB(["uUUu", "uuuu", "uUUu", "uuuu", "duud", "gggg", "gGGg", "xggx", "gGGg", "xggx", "gggg", "xgxg"], ["guug", "uuuu", "uUUu", "uuuu", "duud", "gggg", "gGGg", "gggg", "gGGg", "gggg", "gggg", "gggg"])
    leg = LIMB(["uuuu", "uUUu", "gggg", "uuuu", "duud", "gggg", "xGGx", "gggg", "xGGx", "gggg", "gGGg", "xxxx"], ["uggu", "uggu", "gggg", "uuuu", "duud", "gggg", "gggg", "gggg", "gggg", "gggg", "gggg", "xxxx"])
    m = biped("cyclops", p, HEAD(front, HAIR_SIDE, HAIR_BACK), body, arm, leg, hat=hat, head_top=TOP, hat_top=TOP)
    m.skin("head", (-5, 26, -5), (10, 3, 4), ["gggg" + "g" * 10 + "gggg" + "." * 10, "xxxg" + "gVVWVVWVVg" + "gxxx" + "." * 10, "gggg" + "g" * 10 + "gggg" + "." * 10], p)
    for s in (-1, 1): m.box("head", (s * 5 - 1, 26, -2), (2, 3, 3), "x", p)
    m.box("head", (-4, 32, -5), (8, 2, 4), "h", p, rot=(6, 0, 0)); m.box("head", (-4, 32, -1), (8, 1, 5), "h", p)
    m.skin("rightShin", (-4, 0, -4), (4, 2, 2), ["gggggGGggggg"[:12], "xxxxxxxxxxxx"], p, inflate=.02, mirror="leftShin")
    m.bone("visor", (0, 27, -5), "head"); m.box("visor", (-4, 26, -6), (8, 3, 1), "V", p)
    return m


def magneto():
    p = Pal(hard="Hgp", h="#dfe2ea", e="#c9ccd6", b="#5b93b5", m="#a8604a", r="#b41f38", R="r1", q="r-1.2", p="#7a45b8", P="p1", x="p-1.2", H="#cf2741", K="H1", J="H-1.5", g="#eebb45", G="g1", c="#a01c38", C="c1", **SKIN)
    front = ["HHHHHHHH", "hhhhhhhh", "ssssssss", "seessees", "swbssbws", "sssttsss", "ssmmmmss", "tsssssst"]
    hat = HEAD(["HHHHHHHH", "HHpHHpHH", "HpPHHPpH", "HHpHHpHH", "HJ....JH", "HJ....JH", "HH....HH", "JH....HJ"], ["HHHHHHHH", "HKKKHHHH", "HHHHHHpH", "HHHHHHHJ", "HHHHHHJH", "HHHHHHHH", "HHHHHHHH", "JJJJJJHJ"], ["HHHHHHHH", "HHKHHKHH", "HHKHHKHH", "HHHHHHHH", "HHHHHHHH", "HHHHHHHH", "HHHHHHHH", "JJJJJJJJ"])
    bf = ["rrppPprr", "rRRppRRr", "rRRppRRr", "rqqppqqr", "rrrpPrrr", "rRrppRrr", "rrrpprrr", "rqrppRqr", "qrrpprrq", "gggGGggg", "gxgGGgxg", "rrrrrrrr"]
    body = BODY(bf, ["rrrr", "rRRr", "rrrr", "qrrq"] * 2 + ["rrrr", "gggg", "gxxg", "rrrr"], ["rrrrrrrr"] * 9 + ["gggggggg", "gggggggg", "rrrrrrrr"])
    arm = LIMB(["rRRr", "rrrr", "rRRr", "rrrr", "qrrq", "gggg", "pPPp", "xppx", "pPPp", "gggg", "pppp", "xpxp"])
    leg = LIMB(["rrrr", "rRRr", "rrrr", "rRRr", "qrrq", "gggg", "pPPp", "pppp", "pPPp", "xppx", "pPPp", "xxxx"])
    m = biped("magneto", p, HEAD(front, ["HHHHHHHH"] * 8, ["HHHHHHHH"] * 8), body, arm, leg, hat=hat, head_top=["HHHHHHHH"] * 8, hat_top=["HHHKKHHH"] * 8)
    for s in (-1, 1):
        m.box("head", (s * 2.5 - 1.5, 30, -5.5), (3, 1, 1), "P", p, rot=(0, 0, s * 18)); m.box("head", (s * 3.5 - .5, 31, -5.5), (1, 2, 1), "p", p)
        m.box("head", (s * 4.5 - .5, 24, -5), (1, 3, 2), "H", p)
    m.box("head", (-.5, 28, -5.2), (1, 4, 1), "H", p); m.box("head", (-1, 32, -4), (2, 1, 8), "K", p)
    m.box("body", (-7, 23, -3), (14, 2, 6), "p", p)
    for s in (-1, 1): m.box("body", (s * 4 - 1, 22, -4), (2, 2, 1), "g", p)
    m.skin("rightShin", (-4, 0, -4), (4, 2, 2), ["ppppppPPpppp"[:12], "xxxxxxxxxxxx"], p, inflate=.02, mirror="leftShin")
    cape(m, p, "c", "p", w=14, segs=(7, 7, 8), y=24, edge="p")
    s_ = Pal(hard="am", a="#8d97a5", m="#6b7482")
    for i in range(6):
        b = m.bone(f"scrap{i}", (0, 18, 0), "root", rot=(0, i * 60, 0)); m.box(b, (-1, 14 + (i * 5) % 9, -16), (2 + i % 2, 2 + i % 3, 2), "am"[i % 2], s_, rot=(i * 20, 0, i * 33))
    return m


FOUR = ["w  w", "w  w", "wwww", "   w"]


def reed():
    p = Pal(h="#5a3a26", i="h-1", H="h1", g="#b9b6b2", e="#4a2e1c", b="#7a4a2c", m="#a8604a", w="#ffffff", j="#eef2f8", J="j-.8", K="j-1.6", u="#2f6bd6", U="u1", d="u-1.2", y="#c8d2de", s="#e6b48f", t="s-1", n="s-.5")
    front = ["hhhhhhhh", "hhHhhHhh", "hhssssgh", "seessees", "swbssbws", "sssttsss", "ssmmmmss", "tsssssst"]
    side = ["hhhhhhhh", "hhhhhhhh", "hhhhhhgi", "hhhhggss", "hhhhtsss", "ihhhtsss", "iihissss", "ssssssss"]
    bf = ["KjuuuujK", "jJuUUuJj", "jJwuuwJj", "jJwuuwJj", "jJwwwwJj", "jJuuuwJj", "jJuUUuJj", "jJuuuuJj", "jJuuuuJj", "jJyyyyJj", "jJuuuuJj", "jJuuuuJj"]
    body = BODY(bf, ["jjjj", "jjjj", "juuj"] + ["juuj"] * 7 + ["jjjj", "jjjj"], ["jjjjjjjj", "jjjjjjjj", "juuuuuuj", "jjjjjjjj"] + ["jjjJJjjj"] * 8)
    arm = LIMB(["jjjj", "jjjj", "jjjj", "Jjjj", "jjjJ", "jjjj", "jjjj", "Jjjj", "uuuu", "dudu", "uuuu", "dudu"], ["juuj"] * 8 + ["uuuu", "uuuu", "uuuu", "uuuu"])
    leg = LIMB(["uuuu", "uUUu", "uuuu", "uUUu", "duud", "uuuu", "dddd", "jjjj", "jjjj", "Jjjj", "jjjj", "KKKK"])
    m = biped("reed_richards", p, HEAD(front, side, HAIR_BACK), body, arm, leg, hat=HEAD(["hHhhhHhh", "h.....hh"] + ["........"] * 6, ["hhhhhhhh", "hhHhhhhh", "hhhhhg..", "hhg.....", ] + ["........"] * 4, ["hhhhhhhh", "hhhhhhhh", "hhhhhhhh", "hhhhhhhh"] + ["........"] * 4), head_top=TOP, hat_top=TOP)
    m.box("head", (-4, 32, -5), (7, 2, 4), "h", p, rot=(6, 0, 0)); m.box("head", (-4, 32, -1), (8, 1, 5), "h", p)
    for s, n in ((-1, "tail_r"), (1, "tail_l")):
        b = m.bone(n, (s * 2, 12, 0), "waist"); m.box(b, (-5 if s < 0 else 1, 5, -3), (4, 7, 1), "j", p); m.box(b, (-5 if s < 0 else 4, 5, -2), (1, 7, 4), "j", p)
    b = m.bone("cape_a", (0, 12, 2), "waist"); m.box(b, (-5, 5, 2), (10, 7, 1), "j", p)
    for s in (-1, 1): m.box("body", (s * 2 - 1, 23, -3), (2, 2, 2), "j", p, rot=(0, 0, s * 12))
    m.skin("rightShin", (-4, 0, -4), (4, 2, 2), ["jjjjjjjjjjjj", "KKKKKKKKKKKK"], p, inflate=.02, mirror="leftShin")
    for s, side_ in ((-1, "right"), (1, "left")): b = m.bone(side_ + "Stretch", (s * 6, 13, 0), side_ + "Fore"); m.box(b, (s * 6 - 1.5, 12, -1.5), (3, 1, 3), "u", p)
    return m


def f4body(p_chest="4"):
    f = ["wwwwwwww", "uwwwwwwu", "uwuuwwuu"[:8], "uuwuuwuu", "uuwuuwuu", "uuwwwwuu", "uuuuuwuu", "uuuuuuuu", "duuuuuud", "wwwwwwww", "uuuuuuuu", "uuuuuuuu"]
    f[2] = "uuwuuwuu"; f[1] = "uuwwwwuu" if False else "uuuuuuuu"
    return BODY(f, ["wwww", "uuuu", "uwwu", "uwwu", "uwwu", "uwwu", "uwwu", "uwwu", "uwwu", "wwww", "uuuu", "uuuu"], ["wwwwwwww", "uwwwwwwu"] + ["uuuuuuuu"] * 6 + ["duuuuuud", "wwwwwwww", "uuuuuuuu", "uuuuuuuu"])


def sue():
    p = Pal(h="#f2cd6a", i="h-1.2", H="h.8", e="#7a4a24", l="#3a2418", b="#2f8be0", m="#e0707a", c="#f0a08a", u="#2f74e0", U="u1", d="u-1.2", w="#f6f8fc", v="w-1", s="#f2c4a4", t="s-.8", n="s-.4", W="#ffffff")
    front = ["hhhhhhhh", "hHhhhhHh", "hhhsshhh", "hllssllh", "hWbssbWh", "hcssssch", "hssmmssh", "hssssssh"]
    side = ["hhhhhhhh", "hhHhhhhh", "hhhhhhhh", "hhhhhhhh", "hhHhhhhs", "hhhhhhhs", "hhhhhhhs", "ihhhhhhs"]
    back = ["hhhhhhhh", "hHhhhHhh", "hHhhhHhh", "hhhHhhhh", "hhhHhhHh", "hHhhhhHh", "hHhhHhhh", "hhhhHhhh"]
    hat = HEAD(["hhHhhhhh", "hhhhhhhh", "hhh..hhh", "hh....hh", "h......h", "h......h", "h......h", "h......h"], ["hhhhhhhh", "hhHhhhhh", "hhHhhhHh", "hhhhhhHh", "hhhhhhhh", "hHhhhhhh", "hHhhhhhi", "hhhihhhi"], back)
    arm = Grid(["wwww" + "www" + "wwww" + "www"] + [("uwwu" + "uuu" + "uuuu" + "uuu")] * 5 + ["dddd" + "ddd" + "dddd" + "ddd"] + ["wwww" + "www" + "wwww" + "www"] * 4 + ["vwvw" + "vwv" + "wvwv" + "vwv"])
    leg = LIMB(["uuuu", "uUUu", "uuuu", "uUUu", "duud", "uuuu", "dddd", "wwww", "wwww", "vwwv", "wwww", "vvvv"], ["uwwu"] * 6 + ["dddd", "wwww", "wwww", "wwww", "wwww", "vvvv"])
    m = biped("sue_storm", p, HEAD(front, side, back), f4body(), arm, leg, hat=hat, slim=True, head_top=TOP, hat_top=TOP)
    m.box("head", (-4, 19, 3), (8, 6, 2), "h", p); m.box("head", (-3, 17, 3), (6, 2, 2), "i", p)
    for s in (-1, 1): m.box("head", (s * 4 - 1, 20, -4), (2, 5, 2), "h", p)
    return m


FIRE = Pal(a="#e8420f*", b="#ff8a1e*", c="#ffc53a*", d="#fff2a0*")
def flame(w, h, seed=0, tip=0):
    """Blocky fire: bright at the base, red tongues with clear gaps at the top."""
    r = np.random.default_rng(seed); g = grid(w, h, "b"); top = r.integers(0, tip + 1, w) if tip else np.zeros(w, int)
    for x in range(w):
        for y in range(h):
            t = (y - top[x]) / max(1, h - 1) + r.uniform(-.18, .18); g.r[y][x] = "." if y < top[x] else "a" if t < .22 else "b" if t < .5 else "c" if t < .82 else "d"
    return g


def johnny():
    p = Pal(h="#c9853a", i="h-1", H="h1", e="#8a5524", b="#ff9a22*", m="#a8604a", u="#2f74e0", U="u1", d="u-1.2", w="#f6f8fc", W="#fff6c8*", F="#ff8a1e*", E="#ffc53a*", R="#e8420f*", **{k: v for k, v in SKIN.items() if k != "w"})
    front = ["ERFERFFE", "FEFFEFRF", "FssssssF", "seessees", "sWbssbWs", "sssttsss", "sssmmmss", "tsssssst"]
    side = ["FERFEFRF", "EFFEFFEF", "FFEFFRFF", "RFFEFFss", "FFRFssss", "RFssssss", "ssssssss", "ssssssss"]
    leg = LIMB(["uuuu", "uUUu", "uuuu", "uUUu", "duud", "uuFu", "FuEF", "EFFE", "FEEF", "EEWE", "FEEF", "RFFR"])
    m = biped("johnny_storm", p, HEAD(front, side, ["FERFEFRF", "EFFEFFEF", "FFEFFRFF", "RFFEFFFE", "FEFRFFEF", "RFFEFRFF", "ssFssFss", "ssssssss"]), f4body(), LIMB(["RFFR", "FEEF", "EFFE", "FEEF", "EEEE", "FEWE", "EWEF", "FEWE", "EWWE", "WEWW", "WWEW", "EWWE"]), leg, head_top=["FERFEFRF"] * 8)
    for i, (x, z, w, h) in enumerate(((-4, -4, 4, 5), (0, -4, 4, 6), (-4, 0, 4, 4), (0, 0, 4, 5), (-2, -2, 4, 8), (-3, 1, 3, 6))):
        b = m.bone(f"flame{i}", (x + w / 2, 32, z + w / 2), "head"); f = strip(flame(4 * w, h, i, h - 2), w, w, FIRE); m.cube(b, (x, 32, z), (w, h, w), None, faces=f, skip=("up", "down"))
    for s, a in ((-1, "right"), (1, "left")):
        b = a + "Arm"; m.cube(b, (s * 6 - 2, 24, -2), (4, 4, 4), None, faces=strip(flame(16, 4, 9 + s, 3), 4, 4, FIRE), skip=("up", "down"))
        m.cube(a + "Fore", (s * 6 - 2, 12, -2), (4, 7, 4), None, inflate=.5, faces=strip(flame(16, 7, 19 + s, 6), 4, 4, FIRE), skip=("up", "down"))
        m.cube(a + "Shin", (s * 2 - 2, 0, -2), (4, 7, 4), None, inflate=.4, faces=strip(flame(16, 7, 29 + s, 6), 4, 4, FIRE), skip=("up", "down"))
    return m


ROCK = dict(o="#e07a34", O="o1.2", q="o-1", x="#6e3010", z="o-1.8")
def stones(w, h, seed=1):
    """Chunky rock plates: 3-4 pixel stones with dark mortar and a lit top-left corner."""
    r = np.random.default_rng(seed); g = grid(w, h, "x"); y = 0; k = 0
    while y < h:
        hh = int(r.integers(2, 4)); x = -int(r.integers(0, 3))
        while x < w:
            ww = int(r.integers(2, 5)); c = "oqo"[int(r.integers(0, 3))]
            for yy in range(y, min(h, y + hh)):
                for xx in range(max(0, x), min(w, x + ww)): g.r[yy][xx] = c
            if 0 <= x < w: g.r[y][x] = "O"
            if 0 <= x + 1 < w and ww > 2: g.r[y][x + 1] = "O"
            x += ww + 1; k += 1
        y += hh + 1
    return g


def ben():
    p = Pal(u="#2f74e0", U="u1", d="u-1.2", w="#f6f8fc", v="w-1", k="#23262e", y="#c8d2de", b="#4fb6ff", W="#ffffff", n="#2a1206", **ROCK)
    m = Pix("hero_ben_grimm", (5, 4, 1.4))
    m.bone("root", (0, 0, 0)); m.bone("waist", (0, 10, 0), "root"); m.bone("body", (0, 10, 0), "waist"); m.bone("head", (0, 23, -1), "body")
    for a, s in (("right", -1), ("left", 1)):
        m.bone(a + "Arm", (s * 8, 21, 0), "body"); m.bone(a + "Fore", (s * 10, 15, 0), a + "Arm"); m.bone(a + "Hand", (s * 10, 9, 0), a + "Fore"); m.bone(a + "Leg", (s * 3.5, 10, 0), "waist"); m.bone(a + "Shin", (s * 3.5, 5, 0), a + "Leg")
    # head: brow ridge, square jaw
    g = stones(32, 8, 4)
    g.put(8, 0, "xOOxOOxo", "OooxoooO", "zzzzzzzz", "nWbnnbWn", "xnnoonnx", "oxOOOoxo", "xnnnnnnx", "oxooxoox"); m.skin("head", (-4, 23, -5), (8, 8, 8), g, p, top=stones(8, 8, 5))
    m.box("head", (-5, 28, -6), (10, 2, 2), "q", p); m.box("head", (-3, 22, -6), (6, 3, 2), "o", p); m.box("head", (-1, 25, -6), (2, 2, 1), "O", p)
    b = grid(42, 13, "u"); fx = 7
    b.rows(0, 1, "w"); b.rows(11, 13, "k"); b.put(fx + 5, 3, *[l.replace(" ", "u") for l in FOUR]); b.put(fx + 5, 11, "yyyy", "yyyy"); b.put(fx + 1, 2, "UUU"); b.put(fx + 10, 2, "UUU"); b.rows(9, 10, "d")
    m.skin("body", (-7, 10, -4), (14, 13, 7), b, p)
    m.box("body", (-4, 22, -4), (8, 2, 7), "w", p)
    arm = stones(24, 14, 8); arm.rows(0, 4, "u").rows(4, 5, "w")
    m.skin("rightArm", (-13, 15, -3), (6, 8, 6), arm.cut(0, 0, 24, 8), p, mirror="leftArm")
    m.skin("rightFore", (-14, 7, -4), (7, 8, 7), stones(28, 8, 12), p, mirror="leftFore")
    for k in range(3): m.box("rightHand", (-14 + k * 2, 5, -4), (2, 3, 3), "oqO"[k], p, mirror="leftHand")
    leg = grid(24, 5, "u"); leg.rows(4, 5, "d"); m.skin("rightLeg", (-6.5, 5, -3), (6, 5, 6), leg, p, mirror="leftLeg")
    m.skin("rightShin", (-6.5, 0, -3), (6, 5, 6), stones(24, 5, 15), p, inflate=.02, mirror="leftShin"); m.box("rightShin", (-6.5, 0, -5), (6, 3, 2), "q", p, mirror="leftShin")
    return m


def gambit():
    p = Pal(hard="pv", h="#8a4f28", i="h-1", H="h1", e="#4a2a16", m="#a8604a", k="#231d33", K="k1", c="#8a5c36", C="c1", x="c-1.2", p="#e8408c", P="p1", q="p-1.5", v="#a8b2c2", V="v1", z="v-1.5", R="#ff3355*", B="#1a0a12", y="#d8dee8", **SKIN)
    front = ["hhhhhhhh", "hhHhhHhh", "kkhhhhkk", "kessseek"[:8], "kBRssRBk", "kssttssk", "kssmmmsk", "ktssssk" + "k"]
    front[3] = "kEEssEEk".replace("E", "e")
    side = ["hhhhhhhh", "hhHhhhhh", "hhhhhhkk", "hhhhhhkk", "hhhhhkkk", "hhhhkkkk", "ihhikkkk", "iiiikkkk"]
    hat = HEAD(["hhHhhhHh", "h.hh.hhh", "..h...hh", ".......h"] + ["........"] * 4, ["hhhhhhhh", "hhHhhhhh", "hhhhhh.h", "hhhhh...", "hhhhh...", "hhhh....", "hhih....", "h.i....."], ["hhhhhhhh", "hHhhhHhh", "hhhhhhhh", "hhHhhhhh", "hhhhhhHh", "hhhhhhhh", "ihhihhhi", "i.hi.h.i"])
    bf = ["xckkkkcx", "cxpPPpxc", "cxpqqpxc", "cxkkkkxc", "cxpPPpxc", "cxpqqpxc", "cxkkkkxc", "cxpPPpxc", "cxqkkqxc", "cxkkkkxc", "cxkyykxc", "cxkkkkxc"]
    body = BODY(bf, ["cccc", "cCCc", "cccc"] + ["cccc"] * 7 + ["xccx", "cccc"], ["cccccccc", "cCCccCCc", "cccxxccc"] + ["cccxxccc"] * 9)
    arm = LIMB(["cccc", "cCCc", "cccc", "cccc", "xccx", "cccc", "cCCc", "cccc", "xxxx", "kkkk", "sssn", "tsts"], ["cCCc", "cccc", "cccc", "cccc", "xccx", "cccc", "cccc", "cccc", "xxxx", "kkkk", "ssss", "ssss"])
    leg = LIMB(["kkkk", "kKKk", "kkkk", "kKKk", "kkkk", "vVVv", "zzzz", "vVVv", "zzzz", "vVVv", "vvvv", "zzzz"])
    m = biped("gambit", p, HEAD(front, side, HAIR_BACK), body, arm, leg, hat=hat, head_top=TOP, hat_top=TOP)
    m.box("head", (-1, 31, -6), (4, 2, 3), "h", p, rot=(14, 0, 0)); m.box("head", (-4, 32, -3), (8, 1, 6), "h", p); m.box("head", (-3, 22, 4), (6, 3, 1), "i", p)
    for s in (-1, 1): m.box("body", (s * 4 - 1, 22, -3), (2, 3, 6), "c", p, rot=(0, 0, s * 10))
    for s, n in ((-1, "tail_r"), (1, "tail_l")):
        b = m.bone(n, (s * 2, 12, 0), "waist"); b2 = m.bone(n.replace("tail", "tail2"), (s * 2, 7, 0), b); x0, x1 = (-5, -5) if s < 0 else (2, 4)
        for bb, y, h in ((b, 7, 5), (b2, 2, 5)): m.box(bb, (x0, y, -3), (3, h, 1), "c", p); m.box(bb, (x1, y, -2), (1, h, 4), "c", p)
    b = m.bone("cape_a", (0, 12, 2), "waist"); m.box(b, (-5, 7, 2), (10, 5, 1), "c", p); b = m.bone("cape_b", (0, 7, 2), b); m.box(b, (-5, 2, 2), (10, 5, 1), "c", p)
    m.skin("rightShin", (-4, 0, -4), (4, 2, 2), ["vvvvvvVVvvvv"[:12], "zzzzzzzzzzzz"], p, inflate=.02, mirror="leftShin")
    b = m.bone("staff", (-6, 12, 0), "rightHand"); w = Pal(hard="ab", a="#5d6a80", b="#cfd8e6", g="#ff5fb0*")
    m.box(b, (-6.5, 11.5, -13), (1, 1, 26), "a", w)
    for z in (-14, 11): m.box(b, (-7, 11, z), (2, 2, 3), "b", w)
    m.box(b, (-6.5, 11.5, -15), (1, 1, 1), "g", w); m.box(b, (-6.5, 11.5, 14), (1, 1, 1), "g", w)
    c = m.bone("cards", (6, 12, 0), "leftHand"); q = Pal(g="#ff5fb0*", w="#fff0f8*")
    for k in range(3): m.box(c, (5.5 + k, 8, -2 + k), (0, 3, 2), "gwg"[k], q, rot=(0, 0, -16 + k * 16))
    return m


def shuri():
    p = Pal(hard="vy", k="#22242e", K="k1.2", l="k-1", v="#ccd6e4", y="#e3b94c", g="#a56bff*", G="#e0c8ff*", W="#ffffff*", n="#101118")
    front = ["kkkyykkk", "kvkkkkvk", "kkvkkvkk", "WWkkkkWW", "kWWkkWWk", "kkknnkkk", "kvkkkkvk", "kkvkkvkk"]
    side = ["kkkkkkkk", "kkkvkkkk", "kvvkkkkk", "kkkkkkkv", "kkkkkkvk", "vvvkkvkk", "kkkvvkkk", "kkkkkkkk"]
    bf = ["vkvkkvkv", "kvkvvkvk", "kkvkkvkk", "gKkvvkKg", "kgKkkKgk", "kkgkkgkk", "kKkggkKk", "kkkkkkkk", "kgkkkkgk", "yyyyyyyy", "kkyyyykk", "kkkyykkk"]
    body = BODY(bf, ["kkkk", "kKKk", "gkkk", "kgkk", "kkgk", "kkkg", "kkkk", "kKKk", "kkkk", "yyyy", "kkkk", "kkkk"], ["kkkkkkkk", "kKkggkKk", "kkgkkgkk", "kgkkkkgk", "gkkkkkkg", "kkkkkkkk", "kkkggkkk", "kkgkkgkk", "kkkkkkkk", "yyyyyyyy", "kkkkkkkk", "kkkkkkkk"])
    A = lambda a, b, c, d: a + b + c + d
    arm = Grid([A("vvvv", "vvv", "kkkk", "kkk"), A("kKKk", "kKk", "kkkk", "kKk"), A("kkkk", "kkk", "kkkk", "kkk"), A("gkkg", "gkg", "kkkk", "kkk"), A("kggk", "kgk", "kkkk", "kkk"), A("kkkk", "kkk", "kkkk", "kkk"), A("yyyy", "yyy", "yyyy", "yyy"), A("kKKk", "kKk", "kkkk", "kkk"), A("gggg", "ggg", "gggg", "ggg"), A("kKKk", "kKk", "kkkk", "kkk"), A("kkkk", "kkk", "kkkk", "kkk"), A("vkvk", "vkv", "kvkv", "vkv")])
    leg = LIMB(["kkkk", "kKKk", "kkkk", "gkkk", "kgkk", "kkgk", "yyyy", "kKKk", "kkkk", "kKKk", "kkkk", "llll"], ["kkkk", "kkgk", "kgkk", "gkkk", "kkkk", "kkkk", "yyyy", "kkkk", "gggg", "kkkk", "kkkk", "llll"])
    m = biped("shuri", p, HEAD(front, side, ["kkkkkkkk", "kkkvvkkk", "kkvkkvkk"] + ["kkkkkkkk"] * 5), body, arm, leg, slim=True, head_top=["kkkkkkkk"] * 7 + ["kkkyykkk"])
    for s in (-1, 1): m.box("head", (s * 3 - 1, 32, -2), (2, 2, 1), "k", p); m.box("head", (s * 3 - (.5 if s > 0 else .5), 34, -2), (1, 1, 1), "k", p)
    for s, a in ((-1, "right"), (1, "left")):
        for k in range(3): m.box(a + "Hand", (s * 5.5 - 1.5 + k, 10, -2), (1, 2, 0), "v", p) if False else m.box(a + "Hand", (s * 5.5 - .5, 9, -2 + k * 1.5), (1, 3, 1), "v", p)
    return m


ROSTER = dict(steve_rogers=steve, thor=thor, cyclops=cyclops, magneto=magneto, reed_richards=reed, sue_storm=sue, johnny_storm=johnny, ben_grimm=ben, gambit=gambit, shuri=shuri)
import newheroes
ROSTER.update(newheroes.NEW)          # originals, drawn in their own file
HIDE = ["odinforce", "visor"] + [f"scrap{i}" for i in range(6)]


def build(name):
    m = ROSTER[name](); m.bake()
    m.save(f"models/entity/hero_{name}.geo.json", f"textures/entity/hero_{name}.png", [(f"geometry.doom.{name}", None)])
    return m


if __name__ == "__main__":
    import preview as pv
    for k in ROSTER: m = build(k); print(k, m.tex_size, m.cube_count())
    ks = list(ROSTER)
    it = lambda k, **a: pv.item(f"models/entity/hero_{k}.geo.json", f"geometry.doom.{k}", f"textures/entity/hero_{k}.png", hide=HIDE, **a)
    pv.render([dict(out=f"heroes{r}.png", w=1700, h=760, dist=108, yaw=0, pitch=5, target=[0, 16.5, 0], bg="#7ba4d6", items=[it(k, pos=[(2 - i) * 25, 0, 0], yaw=22) for i, k in enumerate(ks[r * 5:r * 5 + 5])]) for r in range(2)])
