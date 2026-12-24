"""The Haazareth Three as pixel-art casters: one silhouette, three identities (orbiting shards, spectral arms, sun disc).

Reference basis (docs/REFERENCE_LOG.md): masked and hooded, robe colour = codename; Emerald has a wire-shaped hood,
silver clasps, neck armour, belt and three chains. Relics that orbit them are gameplay adaptations.
"""
from pixel import *

W = {
    "emerald": dict(r="#1f9a58", l="#0e4a2c", m="#c6d2dc", t="#dfe8ee", g="#4dff9c*", G="#e6fff0*"),
    "amethyst": dict(r="#7b45c4", l="#371c66", m="#a9a6c4", t="#d9d2f0", g="#c884ff*", G="#f8ecff*"),
    "heliodor": dict(r="#e07f22", l="#7c380c", m="#f0c04c", t="#ffe08a", g="#ffc23a*", G="#fff6d0*"),
}
MASKS = {
    "emerald": ["mmMMMMmm", "mMMMMMMm", "mmmmmmmm", "nkkmmkkn", "kGgmmgGk", "MkmMMmkM", "mnmMMmnm", "mnmkkmnm"],
    "amethyst": ["tmmnnmmt", "mtmnnmtm", "kkmnnmkk", "kGgkkgGk", "mkkmmkkm", "mnmnnmnm", "nmmnnmmn", "mnkkkknm"],
    "heliodor": ["mtmttmtm", "tmmttmmt", "mttmmttm", "kgGttGgk", "kGgttgGk", "mkkmmkkm", "tmmttmmt", "mtnkkntm"],
}


def robe(w, h, trim=None, hem=False, seed=0):
    g = grid(w, h, "r")
    for x in range(w):
        if x % 4 == 1: g.rect(x, 0, x + 1, h, "R")
        if x % 4 == 3: g.rect(x, 0, x + 1, h, "s")
    if trim: g.rows(h - 1, h, trim)
    if hem:
        for x in range(w):
            k = [0, 1, 0, 2, 1][(x + seed) % 5]
            for y in range(h - k, h): g.r[y][x] = "."
    return g


def build(kind):
    p = Pal(hard="mt", k="#120d18", **W[kind]); p.c["M"] = (W[kind]["m"], 1., False); p.c["n"] = (W[kind]["m"], -1.6, False); p.c["R"] = (W[kind]["r"], .8, False); p.c["s"] = (W[kind]["r"], -1., False)
    m = Pix("haazareth_" + kind, (5, 5, 1.5))
    m.bone("root", (0, 0, 0)); m.bone("waist", (0, 14, 0), "root"); m.bone("body", (0, 14, 0), "waist"); m.bone("head", (0, 26, 0), "body"); m.bone("hood", (0, 26, 0), "head")
    m.skin("head", (-4, 26, -4), (8, 8, 8), Grid([("k" * 8) + f + ("k" * 16) for f in MASKS[kind]]), p)
    # hood
    hf = ["rrRRRRRRrr", "rRttttttRr", "Rt......tR"] + ["Rt......tR"] * 7 + ["rt......tr"]; hs = robe(10, 11).r; hb = robe(10, 11).r
    m.skin("hood", (-5, 25, -5), (10, 11, 10), Grid(["".join(a) + f + "".join(a) + "".join(b) for a, f, b in zip(hs, hf, hb)]), p, inflate=.2, top=robe(10, 10), bottom=grid(10, 10, "."))
    if kind == "emerald":       # wired peak rising forward, three brow gems
        m.box("hood", (-4, 35, -7), (8, 1, 3), "R", p); m.box("hood", (-3, 36, -4), (6, 2, 8), "r", p); m.box("hood", (-2, 38, 0), (4, 2, 5), "r", p); m.box("hood", (-1, 39, 4), (2, 2, 3), "s", p)
        m.box("head", (-1, 33, -6), (2, 1, 1), "g", p)
    elif kind == "amethyst":    # crown of crystal spikes
        for x, h in ((-4, 3), (-2, 4), (0, 6), (2, 4)): m.box("hood", (x + .0, 36, -4), (2, h, 2), "g" if x == 0 else "t", p, rot=(-8, 0, -(x + 1) * 5))
        m.box("hood", (-4, 36, -2), (8, 1, 7), "r", p)
    else:                       # sun disc behind the hood
        m.bone("sun", (0, 32, 7), "head"); g = grid(18, 18, ".")
        for y in range(18):
            for x in range(18):
                X, Y = x - 8.5, y - 8.5; d = (X * X + Y * Y) ** .5; ray = min(abs(X), abs(Y)) < 1.2 or abs(abs(X) - abs(Y)) < 1.2
                g.r[y][x] = "t" if 5 < d < 6.6 else "g" if 6.6 <= d < 9.2 and ray else "."
        m.cube("sun", (-9, 23, 7), (18, 18, 1), lambda w, h, r, f: np.zeros((h, w, 4), np.float32), faces={"north": paint(g, p), "south": paint(g, p)}, skip=("up", "down", "east", "west"))
        m.box("hood", (-4, 36, -3), (8, 1, 7), "r", p)
    # torso: robe, neck armour, clasps, chains, belt with a gem
    b = robe(28, 12); b.rows(9, 11, "t"); b.put(4 + 3, 0, "mmmm", "nMMn"); b.put(4 + 4, 9, "gg", "GG")
    if kind == "emerald":
        for i, y in enumerate((3, 5, 7)): b.put(4 + 1 + i % 2, y, "tntntn"[: 6 - i % 2])
    m.skin("body", (-4, 14, -3), (8, 12, 6), b, p) if b.w == 28 else None
    m.box("body", (-6, 24, -4), (12, 2, 8), "r", p)
    for s in (-1, 1): m.box("body", (s * 4 - 1, 23, -5), (2, 2, 1), "t", p)
    m.box("body", (-1, 4, -4), (2, 10, 1), "l", p); m.box("body", (-1, 4, -4.1), (2, 1, 1), "t", p)
    # wide sleeves, gloved hands with a casting focus that only shows while charged
    for a, s in (("right", -1), ("left", 1)):
        m.bone(a + "Arm", (s * 5, 24, 0), "body"); m.bone(a + "Fore", (s * 6, 19, 0), a + "Arm"); m.bone(a + "Hand", (s * 6, 13, 0), a + "Fore"); f = m.bone(a + "Focus", (s * 6, 9, 0), a + "Hand")
        m.box(f, (s * 6 - 2, 7, -2), (4, 4, 4), "g", p); m.box(f, (s * 6 - 1.5, 7.5, -1.5), (3, 3, 3), "G", p, inflate=1., rot=(45, 0, 45))
    m.skin("rightArm", (-8, 19, -2), (4, 6, 4), robe(16, 6), p, mirror="leftArm")
    m.skin("rightFore", (-9, 13, -3), (6, 6, 6), robe(24, 6, "t"), p, inflate=.12, mirror="leftFore", bottom=grid(6, 6, "l"))
    m.box("rightHand", (-7.5, 10, -1.5), (3, 4, 3), "m", p, mirror="leftHand")
    # skirts: two hinged tiers with a ragged hem (they float, so no feet)
    for n, z, s in (("skirt_f", -3, -1), ("skirt_b", 2, 1)):
        m.bone(n, (0, 14, z + .5), "waist"); m.bone(n + "2", (0, 7, z + .5), n)
        a, h2 = robe(10, 7), robe(12, 8, hem=True, seed=s + 2)
        m.cube(n, (-5, 7, z), (10, 7, 1), solid("r", p), faces={"north": paint(a, p), "south": paint(a, p)}, rot=(s * 7, 0, 0), pivot=(0, 14, z))
        m.cube(n + "2", (-6, -1, z + s), (12, 8, 1), solid("r", p), faces={"north": paint(h2, p), "south": paint(h2, p)}, skip=("down", "east", "west"), rot=(s * 7, 0, 0), pivot=(0, 7, z))
    for n, s in (("skirt_r", -1), ("skirt_l", 1)):
        m.bone(n, (s * 4.5, 14, 0), "waist"); g = robe(6, 14, hem=True)
        m.cube(n, (s * 4.5 - .5, 0, -3), (1, 14, 6), solid("r", p), faces={"east": paint(g, p), "west": paint(g, p)}, skip=("down", "north", "south"), rot=(0, 0, s * -7), pivot=(s * 4.5, 14, 0))
    m.box("waist", (-4, 5, -2), (8, 9, 4), "l", p)
    m.bone("cloak_a", (0, 24, 4), "body"); m.bone("cloak_b", (0, 12, 4), "cloak_a"); c1, c2 = robe(12, 12), robe(14, 12, hem=True, seed=1)
    m.cube("cloak_a", (-6, 12, 4), (12, 12, 1), solid("s", p), faces={"south": paint(c1, p), "north": paint(grid(12, 12, "l"), p)})
    m.cube("cloak_b", (-7, 0, 4), (14, 12, 1), solid("s", p), faces={"south": paint(c2, p), "north": paint(c2, p)}, skip=("down", "east", "west"))
    # orbiting relics
    m.bone("orbit", (0, 18, 0), "root")
    for i in range(4 if kind != "heliodor" else 0):
        o = m.bone(f"relic{i}", (0, 18, 0), "orbit", rot=(0, i * 90, 0))
        if kind == "emerald": m.box(o, (-1, 16, -15), (2, 5, 1), "g", p); m.box(o, (-.5, 17, -15.2), (1, 3, 1), "G", p, inflate=.2)
        else: m.box(o, (-1, 16, -14), (2, 3, 2), "g", p, rot=(0, 45, 14)); m.box(o, (-.5, 15, -13.5), (1, 5, 1), "G", p, rot=(0, 45, 14))
    if kind == "amethyst":      # spectral limbs, scaled in by their attack
        for a, s in (("right", -1), ("left", 1)):
            m.bone(a + "Spec", (s * 4, 22, 3), "body"); m.bone(a + "Spec2", (s * 13, 22, 3), a + "Spec")
            m.box(a + "Spec", (-13 if s < 0 else 4, 20, 1), (9, 4, 4), "g", p); m.box(a + "Spec2", (-23 if s < 0 else 13, 20, 1), (10, 4, 4), "g", p, inflate=-.3)
            for k in range(3): m.box(a + "Spec2", (-28 if s < 0 else 23, 18 + k * 3, 1 + (k == 1) * 2), (5, 2, 2), "G", p)
    m.bake()
    m.save(f"models/entity/haazareth_{kind}.geo.json", f"textures/entity/haazareth_{kind}.png", [(f"geometry.doom.haazareth_{kind}", None)])
    return m


if __name__ == "__main__":
    import preview as pv
    for k in W: m = build(k); print(k, m.tex_size, m.cube_count())
    it = lambda k, **a: pv.item(f"models/entity/haazareth_{k}.geo.json", f"geometry.doom.haazareth_{k}", f"textures/entity/haazareth_{k}.png", **a)
    foc = ["leftFocus", "rightFocus", "rightSpec", "leftSpec", "rightSpec2", "leftSpec2"]
    pv.render([dict(out="witches.png", w=1700, h=820, dist=108, yaw=0, target=[0, 19, 0], bg="#7ba4d6", items=[it(k, pos=[(1 - i) * 38, 2, 0], yaw=20 - 20 * i, hide=foc) for i, k in enumerate(W)])])
