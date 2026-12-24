"""The Haazareth Three: Emerald, Amethyst, Heliodor. One design language, three identities.

Reference basis (see docs/REFERENCE_LOG.md): masked and hooded, robe colour = codename; Emerald has a wire-shaped
hooded cloak, silver clasps, neck armour, waist belt and three metal chains. Mask relief is an original interpretation.
"""
import sys
from core import Model
from paint import *

W = {
    "emerald": dict(robe="#1f6b45", deep="#0f3a26", trim="#b9c3c6", metal="#aeb7ba", glow="#5dffa8", core="#eafff2", gem="#2bff8e", chains=3),
    "amethyst": dict(robe="#53307c", deep="#2b1745", trim="#a9a4bb", metal="#8f8ca0", glow="#c07bff", core="#f6e9ff", gem="#b04dff", chains=2),
    "heliodor": dict(robe="#a4561f", deep="#5a2a0f", trim="#e0b45a", metal="#c98f45", glow="#ffb24d", core="#fff3d6", gem="#ffc83d", chains=2),
}


def witch_mask(kind, c):
    def f(w, h, rng, face):
        img = metal(c["metal"], wear=.1, edge=.25)(w, h, rng, face)
        put(img, 0, 0, 1, 1, "#000000", k=0)
        for s in (0, 1):
            X = (lambda v: v) if s == 0 else (lambda v: 1 - v)
            if kind == "emerald":      # tall serene mask: tear-line seams under narrow, level eyes
                poly(img, [(X(.12), .36), (X(.42), .4), (X(.4), .47), (X(.14), .45)], "#07100b")
                poly(img, [(X(.21), .385), (X(.35), .405), (X(.34), .45), (X(.23), .44)], c["glow"], a=GLOW)
                line(img, X(.26), .47, X(.3), .97, "#4d585b", k=.9)
                line(img, X(.1), .3, X(.44), .34, "#e6edef", k=.8)
            elif kind == "amethyst":   # split mask: hooked, downturned eyes and crescent cheek cuts
                poly(img, [(X(.1), .33), (X(.4), .43), (X(.36), .51), (X(.16), .45)], "#0a0610")
                poly(img, [(X(.19), .38), (X(.34), .43), (X(.32), .48), (X(.22), .445)], c["glow"], a=GLOW)
                for k in range(3):
                    line(img, X(.1 + .06 * k), .6 + .05 * k, X(.34), .7 + .07 * k, "#3d394d", k=.85)
            else:                      # solar mask: round eyes with rays
                poly(img, [(X(.16), .35), (X(.38), .35), (X(.42), .43), (X(.36), .51), (X(.18), .51), (X(.13), .43)], "#160b04")
                poly(img, [(X(.22), .39), (X(.33), .39), (X(.35), .43), (X(.32), .475), (X(.22), .475)], c["glow"], a=GLOW)
                for a, b in ((.05, .28), (.02, .45), (.06, .62)):
                    line(img, X(.14), .43 + (b - .45) * .4, X(a), b, "#6d4515", k=.9)
                    line(img, X(.14), .45 + (b - .45) * .4, X(a), b + .02, "#ffe2a1", k=.5)
        line(img, .5, .02, .5, .32, "#4a4f55", k=.6)
        poly(img, [(.47, .44), (.53, .44), (.57, .66), (.43, .66)], "#ffffff", k=.16)
        if kind == "amethyst":
            line(img, .5, .32, .5, 1, "#2a2438", k=.95)
        else:
            put(img, .42, .77, .58, .8, "#3b3f42", k=.9)
        return img
    return f


def build(kind):
    c = W[kind]
    m = Model("haazareth_" + kind, density=4, bounds=(5, 5, 1.5))
    robe = cloth(c["robe"], folds=4, deep=.55)
    dark = cloth(c["deep"], folds=4, deep=.5)
    met = metal(c["metal"], rivets=2, wear=.1)
    trim = metal(c["trim"], wear=.1)
    m.bone("root", (0, 0, 0))
    m.bone("waist", (0, 14, 0), "root")
    m.bone("body", (0, 16, 0), "waist")
    m.bone("head", (0, 27, 0), "body")
    # torso, neck armour, belt
    m.cube("body", (-4, 15, -2.2), (8, 11.5, 4.4), robe)
    m.cube("body", (-2.6, 25.4, -2.6), (5.2, 2.2, 5), met)
    m.cube("body", (-3.4, 23.6, -2.9), (6.8, 2.2, 5.6), met)
    m.cube("body", (-4.3, 15.4, -2.6), (8.6, 1.8, 5.2), metal(c["trim"], panels=5), )
    m.cube("body", (-1.1, 14.9, -3.1), (2.2, 2.8, .7), disc(c["trim"], c["gem"], c["core"]), density=6)
    m.cube("body", (-1.3, 4, -2.95), (2.6, 11.2, .4), runes(cloth(c["deep"], folds=1, trim=c["trim"], hem=c["trim"]), c["glow"], 1, 11, y=.3, s=.18))
    m.cube("body", (-6, 23.6, -3.3), (12, 2.4, 6.8), robe)                       # shoulder yoke
    for x in (-5.2, 3.4):
        m.cube("body", (x, 22.9, -3.8), (1.8, 1.8, .6), disc(c["trim"], c["deep"], c["gem"]), density=6)
    for i in range(c["chains"]):                                                   # hanging chains
        y = 21.6 - i * 2.1
        m.cube("body", (-4.0 + i * .5, y, -3.0 - i * .15), (8 - i, .8, .3), chain(c["trim"]), density=5)
    # head: mask + hood
    m.cube("head", (-3.4, 27.2, -3.2), (6.8, 8, 6.4), flat("#0b0b10"))
    m.cube("head", (-3.1, 26.6, -4.1), (6.2, 8.4, 1), trim, faces={"north": witch_mask(kind, c)}, density=7)
    m.cube("head", (-.45, 29.4, -4.6), (.9, 2.6, .7), trim, rot=(-8, 0, 0))
    m.cube("head", (-1.0, 26.0, -4.25), (2, 1.2, 1), trim)
    if kind == "emerald":
        m.cube("head", (-.7, 33.2, -4.6), (1.4, 1.8, .7), glow(c["gem"], c["core"]))
    elif kind == "amethyst":
        m.cube("head", (-.35, 32.2, -5), (.7, 4.4, 1.2), trim, rot=(10, 0, 0))
        for s in (-1, 1):
            m.cube("head", (s * 1.9 - .4, 32.4, -4.7), (.8, 3.2, .8), trim, rot=(10, 0, s * -20))
    else:
        for a in (-56, -28, 0, 28, 56):
            m.cube("head", (-.4, 33.2, -4.7), (.8, 3.6 - abs(a) / 40, .6), metal("#f0c56a"), rot=(0, 0, a), pivot=(0, 31.4, -4.4))
    m.bone("hood", (0, 27, 0), "head")
    ln = cloth(c["deep"], folds=3, deep=.4)
    m.cube("hood", (-3.9, 36, -4.4), (7.8, 1, 8.2), robe)
    for s, f in ((-1, "west"), (1, "east")):
        m.cube("hood", (-5.1 if s < 0 else 4.1, 25.4, -4.9), (1, 8.8, 9.2), robe, faces={f: ln}, rot=(0, 0, s * -2))
        m.cube("hood", (-4.9 if s < 0 else 3.9, 33.6, -4.8), (1, 3.4, 9), robe, faces={f: ln}, rot=(0, 0, s * -30))
        m.cube("hood", (-5.35 if s < 0 else 4.35, 26.4, -5.7), (1, 7.6, 1.2), cloth(c["robe"], folds=1, trim=c["trim"]), rot=(0, 0, s * -3))
        m.cube("hood", (-5.0 if s < 0 else 4.0, 33.5, -5.7), (1, 3.4, 1.3), cloth(c["robe"], folds=1, trim=c["trim"]), rot=(0, 0, s * -30))
    m.cube("hood", (-4.6, 25.4, 3.6), (9.2, 11, 1), robe, faces={"north": ln})
    m.cube("hood", (-3, 36.1, -6.2), (6, 1.2, 3), robe, rot=(24, 0, 0))            # wired peak
    m.cube("hood", (-1.7, 36.3, 1.4), (3.4, 1.6, 4.4), robe, rot=(-32, 0, 0))      # trailing point
    m.cube("hood", (-1, 34.6, 4.6), (2, 2, 4), dark, rot=(-44, 0, 0))
    # sleeves (two spans + flared cuff) and metal-tipped hands
    for side, s, tw in (("right", -1, None), ("left", 1, None)):
        m.bone(side + "Arm", (s * 4.8, 24.4, 0), "body")
        m.bone(side + "Fore", (s * 5.8, 18.4, 0), side + "Arm")
        m.bone(side + "Hand", (s * 5.8, 12.6, 0), side + "Fore")
    A = dict(mirror_to="leftArm")
    m.cube("rightArm", (-7.6, 18, -2), (3.6, 7.6, 4), robe, .15, **A)
    m.cube("rightFore", (-8.0, 12.4, -2.4), (4.4, 6.4, 5), robe, **dict(mirror_to="leftFore"))
    m.cube("rightFore", (-8.4, 9.6, -2.8), (5.2, 3.4, 7.2), cloth(c["robe"], folds=3, hem=c["trim"]), mirror_to="leftFore")
    m.cube("rightHand", (-7.0, 9.4, -1.6), (2.4, 3.4, 3.0), met, mirror_to="leftHand")
    for i in range(3):
        m.cube("rightHand", (-6.9 + i * .8, 7.3, -1.5 + (i % 2) * .4), (.6, 2.4, .7), trim, mirror_to="leftHand")
    for side, s in (("right", -1), ("left", 1)):                                    # casting focus, scaled up by animations
        b = m.bone(side + "Focus", (s * 5.8, 6.4, -.6), side + "Hand")
        m.cube(b, (s * 5.8 - 1.1, 5.3, -1.7), (2.2, 2.2, 2.2), glow(c["glow"], c["core"]))
        m.cube(b, (s * 5.8 - 1.5, 5.9, -2.1), (3, 1, 3), glow(c["core"], c["glow"]), rot=(0, 45, 0))
    # robe skirts: two hinged tiers with ragged hem (witches float, no feet)
    for i, (n, z, sgn) in enumerate((("skirt_f", -2.4, -1), ("skirt_b", 2.4, 1))):
        m.bone(n, (0, 15.4, z), "waist")
        m.bone(n + "2", (0, 8, z + sgn * .8), n)
        z0 = z - .4 if sgn < 0 else z - .4
        m.cube(n, (-4.6, 7.6, z0), (9.2, 8, .8), robe, rot=(sgn * 6, 0, 0), pivot=(0, 15.4, z))
        m.cube(n + "2", (-6.2, -1.2, z0 + sgn * .7), (12.4, 9.2, .8), tatter(cloth(c["robe"], folds=5, deep=.6), .4, 6), rot=(sgn * 7, 0, 0), pivot=(0, 8, z))
    for n, s in (("skirt_r", -1), ("skirt_l", 1)):
        m.bone(n, (s * 4.2, 15.4, 0), "waist")
        x = -4.9 if s < 0 else 4.1
        m.cube(n, (x, -.6, -3), (.8, 16, 6), tatter(robe, .28, 4), rot=(0, 0, s * -7), pivot=(s * 4.2, 15.4, 0))
    m.cube("waist", (-3.6, 3.4, -2.2), (7.2, 11.8, 4.4), tatter(dark, .3, 5))       # dark under-robe
    # cloak
    m.bone("cloak_a", (0, 25, 3.2), "body")
    m.bone("cloak_b", (0, 13, 3.8), "cloak_a")
    m.cube("cloak_a", (-6.2, 12.6, 3.3), (12.4, 12.8, .8), robe, faces={"north": ln})
    m.cube("cloak_b", (-7.2, -1.6, 3.6), (14.4, 14.6, .8), tatter(cloth(c["robe"], folds=6, deep=.6), .36, 8), faces={"north": tatter(cloth(c["deep"], folds=6), .36, 8)})
    if kind == "amethyst":   # reported "limb generation": spectral arms, hidden (scale 0) until a cast
        for side, s in (("right", -1), ("left", 1)):
            m.bone(side + "Spec", (s * 3.4, 22, 2.6), "body", rot=(0, 0, 0))
            m.bone(side + "Spec2", (s * 11.4, 22, 2.6), side + "Spec")
            sp = runes(flat("#7a35c9", noise=.1), c["glow"], 3, 21)
            hx = -11.4 if s < 0 else 3.4
            m.cube(side + "Spec", (hx, 21, 1.6), (8, 2, 2), sp)
            m.cube(side + "Spec2", (-20.4 if s < 0 else 11.4, 21.2, 1.8), (9, 1.6, 1.6), sp)
            for k in range(3):
                m.cube(side + "Spec2", (-23.4 if s < 0 else 20.4, 20.8 + k * .9, 1.5 + k * .5), (3, .6, .6), glow(c["glow"], c["core"]))
    m.bake()
    m.save(f"models/entity/haazareth_{kind}.geo.json", f"textures/entity/haazareth_{kind}.png", [(f"geometry.doom.haazareth_{kind}", None)])
    return m


if __name__ == "__main__":
    import preview as pv
    ks = list(W)
    for k in ks:
        m = build(k)
        print(k, m.tex_size, m.cube_count())
    it = lambda k, **a: pv.item(f"models/entity/haazareth_{k}.geo.json", f"geometry.doom.haazareth_{k}", f"textures/entity/haazareth_{k}.png", **a)
    foc = ["leftFocus", "rightFocus", "rightSpec", "leftSpec", "rightSpec2", "leftSpec2"]
    pv.render([dict(out="witches.png", w=1500, h=900, dist=112, yaw=0, target=[0, 18, 0], items=[it(k, pos=[(1 - i) * 30, 2, 0], yaw=18 - 18 * i, hide=foc) for i, k in enumerate(ks)]),
               dict(out="witch_faces.png", w=1500, h=560, dist=70, yaw=0, pitch=2, target=[0, 31, 0], items=[it(k, pos=[(1 - i) * 19, 0, 0], yaw=10 - 10 * i, hide=foc) for i, k in enumerate(ks)])])
