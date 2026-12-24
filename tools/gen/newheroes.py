"""Three original heroes: Quellan (sea-glass powerhouse who comes apart), Brasswick (lighthouse keeper), Saffra Wren (kite courier)."""
from pixel import *

row = lambda f, s, b: Grid([y + x + y[::-1] + z for x, y, z in zip(f, s, b)])
HEAD = BODY = row
TOP = ["hhhhhhhh", "hhHhhhHh", "hhHhhhHh", "hhhhHhhh", "hHhhHhhh", "hHhhhhHh", "hhhHhhHh", "hhhHhhhh"]
def LIMB(front): return Grid([a * 4 for a in front])


def quellan():
    """Calm sea-glass over a coral core. The loose panes are their own bones: they spread as his calm goes."""
    p = Pal(hard="gs", g="#a9ddd2", G="g.8", d="g-1.3", s="#5f9fa6", S="s1", t="s-1.4", c="#ff5a4e*", C="#ffd0b0*", k="#24404a", w="#f3fffb*")
    f = ["gGGggGGg", "gGggggGg", "ggggdggg", "gkkggkkg", "gwwdgwwg", "gggddggg", "dggkkggd", "tdggggdt"]; s = ["ggGGgggg", "gGgggggg", "ggggdggg", "ggdggggg", "sggggggg", "sgggdggg", "ssggggdd", "ttssddtt"]
    b = ["gGGccGGg", "gGgcCcGg", "sggcCcgs", "ssgcccgs", "gssgcgss", "gGssgssg", "dggssggd", "sdggggds", "sssddsss", "kSSkkSSk", "ksskkssk", "ttssсstt".replace("с", "s")]
    arm = LIMB(["gGGg", "gGgg", "dggs", "ssgg", "gsss", "gGgs", "dggd", "sSSs", "gGGg", "ggdg", "dggd", "wggw"]); leg = LIMB(["sSSs", "ssss", "gGgs", "dggs", "ssgg", "tsst", "gGGg", "gggd", "dggs", "ssss", "gGGg", "tttt"])
    m = biped("quellan", p, HEAD(f, s, ["ggGGgGgg", "gGggggGg"] * 4), BODY(b, ["gGgs", "ssgg"] * 6, ["gGGggGGg", "sggssggs"] * 6), arm, leg, head_top=["gGggGggg"] * 8, bounds=(5, 5, 1.4))
    m.box("body", (-7, 20, -3), (14, 4, 6), "g", p, inflate=.2); m.box("body", (-2, 17, -3.4), (4, 5, 1), "c", p)
    for i, (x, y, z, w, h, dd, par, r) in enumerate(((-11, 22, -3, 4, 7, 5, "rightArm", 14), (7, 22, -3, 4, 7, 5, "leftArm", -14), (-3, 31, 1, 2, 7, 3, "head", 8), (1, 31, 2, 2, 5, 3, "head", -12), (-6, 14, 3, 4, 11, 2, "body", 10), (2, 14, 3, 4, 11, 2, "body", -10))):
        n = m.bone(f"pane{i}", (x + w / 2, y + h / 2, z), par); m.box(n, (x, y, z), (w, h, dd), "gsgsgs"[i], p, rot=(0, 0, r))
    m.box("rightFore", (-9, 12, -3), (6, 5, 6), "s", p, mirror="leftFore"); return m


def brasswick():
    """A walking lighthouse: a lamp room for a head, navy oilskin, a storm lantern on a chain-long pole and a door for a shield."""
    p = Pal(hard="bn", b="#c08a3e", B="b1", x="b-1.4", n="#27395c", N="n1", m="n-1.2", r="#d0483a", w="#f4ead4", v="w-1", l="#fff3a8*", L="#ffffff*", k="#1a1f2c", o="#6a4a30")
    f = ["bBBBBBBb", "xllllllx", "xlLLLLlx", "xlLkkLlx", "xlLkkLlx", "xlLLLLlx", "xllllllx", "bBBBBBBb"]; b = ["nNnbbnNn", "nnnbbnnn", "nNnbbnNn", "nnnBbnnn", "nNnbbnNn", "nnnBbnnn", "mnnbbnnm", "ooobbooo", "oobBBboo", "nnnbbnnn", "nNnbbnNn", "mmmbbmmm"]
    arm = LIMB(["nNNn", "nnnn", "nNNn", "nnnn", "mnnm", "rrrr", "wwww", "rrrr", "wwww", "bBBb", "oooo", "oxox"]); leg = LIMB(["nNNn", "nnnn", "nNNn", "mnnm", "nnnn", "mmmm", "kkkk", "kNkk", "kkkk", "kkkk", "kNkk", "kkkk"])
    m = biped("brasswick", p, HEAD(f, f, f), BODY(b, ["nNNn", "nnnn"] * 6, ["nNnnnnNn", "nnnnnnnn"] * 6), arm, leg, head_top=["bbbbbbbb"] * 8)
    m.box("head", (-5, 32, -5), (10, 1, 10), "b", p); m.box("head", (-4, 33, -4), (8, 2, 8), "r", p); m.box("head", (-2, 35, -2), (4, 2, 4), "r", p); m.box("head", (-1, 37, -1), (2, 2, 2), "b", p); m.box("head", (-5, 23, -5), (10, 1, 10), "b", p)
    m.box("body", (-6, 21, -4), (12, 3, 8), "n", p, inflate=.2)
    n = m.bone("cape_a", (0, 12, 2), "waist"); m.box(n, (-5, 4, -3), (10, 8, 6), "n", p, inflate=.1); m.box(n, (-5, 4, -3.2), (10, 1, 6.4), "b", p, inflate=.12)
    q = m.bone("lantern", (-6, 12, 0), "rightHand"); m.box(q, (-6.5, 11.5, -14), (1, 1, 24), "o", p); m.box(q, (-8, 5, -16), (4, 6, 4), "l", p); m.box(q, (-8.5, 11, -16.5), (5, 1, 5), "b", p); m.box(q, (-8.5, 4, -16.5), (5, 1, 5), "b", p)
    d = m.bone("door", (8, 15, 0), "leftFore"); art = ["xooooooooox"[:10], "oBooooooBo", "oooxxxxooo", "ooxllllxoo", "ooxlLLlxoo", "ooxllllxoo", "oooxxxxooo"] + ["oooooooooo", "ooooooooBo", "oooooooooo"] + ["oBooooooBo", "oooooooooo", "xoooooooox"]
    m.cube(d, (8.3, 8, -5), (1, 13, 10), solid("o", p), faces={"west": paint(art, p), "east": solid("o", p)}); return m


def saffra():
    """A kite courier: a wide paper kite folded on her back, saffron coat, green scarf, ring blades at the wrist."""
    p = Pal(hard="k", s="#a8693f", t="s-1", n="s-.5", h="#2b1a2e", H="h1.4", i="h-1", e="#3fbf7a", W="#ffffff", m="#7a3a2c", y="#eaa22c", Y="y1", z="y-1.4", g="#2f8f5b", G="g1", q="g-1.2", c="#f7efdc", d="c-1.2", o="#4c3a5e", O="o1", u="o-1.2", k="#c8d4d8", r="#e2543c")
    f = ["hhhhhhhh", "hHhhhhhh", "hhhhsssh", "hssssssh", "sWessesW"[:8], "ssstnsss", "tssmmsst", "gGgggGgg"]; s = ["hhhhhhhh", "hHhhhhhh", "hhhhhhhh", "hhHhhhss", "ihhhhsss", "iihhhsss", "iihsssss", "gggGgggg"]
    hat = HEAD(["hhHhhhHh", "h.hhhhhh", "...h..hh"] + ["........"] * 5, ["hhhhhhhh", "hhHhhhhh", "hhhhhh.h", "hhhh....", "hhh.....", "hh......", "........", "........"], ["hhhhhhhh", "hHhhhhHh", "hhhhhhhh", "hhHhhHhh", "ihhhhhhi", ".ihhhhi.", "..ihhi..", "........"])
    b = ["yYggggYy", "yyyGgyyy", "yYyyzyYy", "yyyyzyyy", "zyyyzyyz", "ooooOooo", "yyyyzyyy", "yYyyzyYy", "zyyyzyyz", "yyyyzyyy", "yYyyzyYy", "zzzzzzzz"]
    R = lambda *r: Grid([a + a[:3] + a + a[:3] for a in r]); arm = R("yYYy", "yyyy", "yYyy", "zyyz", "cccc", "dccd", "cccc", "kkkk", "rrrr", "kkkk", "ssss", "tsts"); leg = LIMB(["oOOo", "oooo", "oOoo", "uoou", "oooo", "gggg", "cccc", "dccd", "cccc", "gggg", "gGGg", "qqqq"])
    m = biped("saffra_wren", p, HEAD(f, s, ["hhhhhhhh", "hHhhHhhh"] * 3 + ["ihhhhhhi", "gGgggggG"]), BODY(b, ["yYyy", "zyyz"] * 6, ["yYyyyyYy", "zyyyyyyz"] * 6), arm, leg, hat=hat, slim=True, head_top=TOP, hat_top=TOP)
    m.box("body", (-5, 22, -3), (10, 2, 6), "g", p, inflate=.2); n = m.bone("cape_a", (0, 24, 3), "body"); m.box(n, (1, 12, 3), (2, 12, 1), "g", p); n2 = m.bone("cape_b", (0, 12, 3), n); m.box(n2, (1, 5, 3), (2, 7, 1), "G", p)
    for sd, side in ((-1, "r"), (1, "l")):
        k = m.bone("kite_" + side, (sd * 1, 21, 4), "body"); g = grid(9, 13, ".")
        for y in range(13):
            w = 9 - abs(y - 4) if y < 5 else 9 - (y - 4)
            for x in range(max(0, w)): g.r[y][x] = "r" if x == w - 1 or y in (0, 12) else "u" if x == 0 else "z" if (x + y) % 5 == 0 else "c"
        art = g if sd > 0 else Grid([row[::-1] for row in g.r]); back = Grid([row[::-1] for row in art.r]); m.cube(k, (1 if sd > 0 else -10, 11, 4.5), (9, 13, 0), None, faces={"north": paint(art, p), "south": paint(back, p)}, skip=("up", "down", "east", "west"))
    for sd, a in ((-1, "right"), (1, "left")):
        r = m.bone("ring_" + a, (sd * 5.5, 13, 0), a + "Hand")
        for o, z in (((-.5, 9, -4), (1, 1, 8)), ((-.5, 16, -4), (1, 1, 8)), ((-.5, 10, -4), (1, 6, 1)), ((-.5, 10, 3), (1, 6, 1))): m.box(r, (sd * 7.8 + o[0], o[1], o[2]), z, "k", p)
    return m


NEW = dict(quellan=quellan, brasswick=brasswick, saffra_wren=saffra)
if __name__ == "__main__":
    import preview as pv
    for n, f in NEW.items():
        m = f(); m.bake(); m.save(f"models/entity/hero_{n}.geo.json", f"textures/entity/hero_{n}.png", [(f"geometry.doom.{n}", None)]); print(n, m.tex_size, m.cube_count())
    it = lambda k, **a: pv.item(f"models/entity/hero_{k}.geo.json", f"geometry.doom.{k}", f"textures/entity/hero_{k}.png", **a)
    pv.render([dict(out="newheroes.png", w=1700, h=720, dist=118, yaw=0, pitch=4, target=[0, 19, 0], bg="#7ba4d6", items=[it(n, pos=[(1 - i) * 42 + dx, 0, 0], yaw=y) for i, n in enumerate(NEW) for dx, y in ((10, 22), (-10, 158))])])
