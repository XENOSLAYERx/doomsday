"""Doctor Doom suit: four armour pieces (attachables) sharing one texture, on the player's own skeleton."""
from core import Model
from paint import *

SILVER, DARK, GREEN, DGREEN, GOLD = "#8b949a", "#3d454a", "#24472f", "#16301f", "#b8923f"


def player_bones(m):
    m.bone("root", (0, 0, 0))
    m.bone("waist", (0, 12, 0), "root")
    m.bone("body", (0, 24, 0), "waist")
    m.bone("head", (0, 24, 0), "body")
    m.bone("rightArm", (-5, 22, 0), "body")
    m.bone("leftArm", (5, 22, 0), "body")
    m.bone("rightLeg", (-1.9, 12, 0), "root")
    m.bone("leftLeg", (1.9, 12, 0), "root")


def build():
    m = Model("doom_suit", density=4, bounds=(4, 4, 1.5))
    player_bones(m)
    plate = metal(SILVER, rivets=3, wear=.2)
    plain = metal(SILVER, wear=.2)
    steel = metal(DARK, wear=.2)
    tunic = cloth(GREEN, folds=2, grid=3, deep=.18)
    cloak = cloth(DGREEN, folds=5, deep=.6)
    lining = cloth("#0e2015", folds=5, deep=.6)
    cl = {"north": lining}

    # ---------------- helm: mask + hood
    H = dict(tag="helm")
    m.cube("head", (-4, 24, -4), (8, 8, 8), plain, .55, **H)
    m.cube("head", (-3.7, 24, -5.35), (7.4, 7.7, .9), plain, faces={"north": doom_mask}, density=7, **H)
    m.cube("head", (-3.95, 29.05, -5.75), (7.9, .7, .8), metal("#a7b0b5"), rot=(-8, 0, 0), **H)       # brow ridge
    m.cube("head", (-.6, 26.6, -5.95), (1.2, 2.7, .8), metal("#a7b0b5"), rot=(-9, 0, 0), **H)         # nose
    m.cube("head", (-2.2, 23.6, -5.65), (4.4, 1.15, .8), metal("#929ba0", rivets=3), **H)             # chin
    m.cube("head", (-4.35, 24.1, -5.0), (.9, 5.4, 2.2), metal("#7f888d", rivets=2), rot=(0, -14, 0),
           faces=None, **H)
    m.cube("head", (3.45, 24.1, -5.0), (.9, 5.4, 2.2), metal("#7f888d", rivets=2), rot=(0, 14, 0), **H)
    m.bone("hood", (0, 24, 0), "head")
    m.cube("hood", (-4.7, 32.6, -5.2), (9.4, 1.1, 10), cloak, **H)
    for s, f in ((-1, "west"), (1, "east")):   # walls lean in toward a chamfered crown
        m.cube("hood", (-5.9 if s < 0 else 4.7, 22.9, -5.7), (1.2, 8.6, 10.9), cloak, faces={f: lining}, rot=(0, 0, s * -1.5), **H)
        m.cube("hood", (-5.75 if s < 0 else 4.55, 30.6, -5.5), (1.2, 3.1, 10.5), cloak, faces={f: lining}, rot=(0, 0, s * -32), **H)
        m.cube("hood", (-6.2 if s < 0 else 4.9, 24.2, -6.5), (1.3, 7.6, 1.4), cloak, rot=(0, 0, s * -2.5), **H)   # rolled rim
        m.cube("hood", (-5.9 if s < 0 else 4.6, 30.7, -6.6), (1.3, 2.9, 1.5), cloak, rot=(0, 0, s * -32), **H)
    m.cube("hood", (-5.3, 22.9, 4.6), (10.6, 9.6, 1.2), cloak, faces=cl, **H)
    m.cube("hood", (-3.7, 33.4, -3.4), (7.4, .9, 7.6), cloak, **H)                                     # crown volume
    m.cube("hood", (-4.4, 32.35, -7.1), (8.8, 1.3, 2.6), cloak, rot=(20, 0, 0), **H)                   # overhanging peak
    m.cube("hood", (-3.6, 25, 5.4), (7.2, 7.4, 1.6), cloak, rot=(-10, 0, 0), **H)                      # cloth bulge behind

    # ---------------- chest: tunic, collar, pauldrons, gauntlets, belt, cloak
    C = dict(tag="chest")
    m.cube("body", (-4, 12, -2), (8, 12, 4), tunic, .36, **C)
    m.cube("body", (-3.1, 16.6, -2.95), (6.2, 6.4, .7), metal(SILVER, rivets=4, panels=1, bands=1), **C)  # breastplate under tunic V
    m.cube("body", (-3.6, 21.6, -3.2), (7.2, 2.3, 6.2), metal("#788186", rivets=5), **C)              # gorget
    m.cube("body", (-4.6, 11.7, -2.7), (9.2, 1.8, 5.4), leather("#3a2a1c"), **C)                      # belt
    m.cube("body", (-1.3, 11.5, -3.15), (2.6, 2.2, .7), disc(GOLD, "#6f5520", "#e2c46c"), density=6, **C)
    for x in (-3.9, 2.5):
        m.cube("body", (x, 11.6, -3.0), (1.4, 1.9, .6), metal(GOLD), **C)
    m.cube("body", (-7.4, 21.9, -3.5), (14.8, 2.5, 7.4), cloak, **C)                                   # cloak mantle
    m.cube("body", (-6.2, 23.4, -2.9), (12.4, 1.4, 6.6), cloak, **C)
    for x in (-5.6, 3.0):
        m.cube("body", (x, 20.6, -4.1), (2.6, 2.6, .7), disc(GOLD, "#1d4229", "#f0d98a"), density=7, **C)
    m.cube("body", (-3.1, 21.3, -3.95), (6.2, .9, .3), chain("#d8c07a"), density=5, **C)
    # tunic skirt (own bones so the legs can swing under it)
    m.bone("skirt_f", (0, 12.4, -2), "body")
    m.bone("skirt_b", (0, 12.4, 2), "body")
    m.cube("skirt_f", (-4.3, 5.6, -3.35), (8.6, 6.6, .6), cloth(GREEN, folds=2, grid=3, deep=.2, trim=GOLD, hem=GOLD), **C)
    m.cube("skirt_b", (-4.3, 5.6, 2.6), (8.6, 6.6, .6), cloth(GREEN, folds=2, grid=3, deep=.2, hem=GOLD), **C)
    m.cube("body", (-4.95, 6.4, -2.8), (.5, 5.7, 5.4), cloth(GREEN, folds=2, grid=3, deep=.2, hem=GOLD), **C)
    m.cube("body", (4.45, 6.4, -2.8), (.5, 5.7, 5.4), cloth(GREEN, folds=2, grid=3, deep=.2, hem=GOLD), **C)
    # arms
    A = dict(tag="chest", mirror_to="leftArm")
    m.cube("rightArm", (-8, 12, -2), (4, 12, 4), metal(SILVER, bands=4, rivets=2), .34, **A)
    m.cube("rightArm", (-9.0, 20.7, -2.9), (5.6, 3.7, 5.8), plate, rot=(0, 0, 6), **A)                 # pauldron
    m.cube("rightArm", (-9.3, 19.3, -2.6), (4.6, 1.9, 5.2), metal("#7a8388", rivets=4), rot=(0, 0, 9), **A)
    m.cube("rightArm", (-8.65, 16.7, -2.65), (5.3, 1.4, 5.3), steel, **A)                              # elbow cop
    m.cube("rightArm", (-8.75, 12.9, -2.75), (5.5, 3.2, 5.5), metal(SILVER, rivets=4, glow="#3dff7a"), **A)  # gauntlet cuff
    m.cube("rightArm", (-8.5, 11.35, -2.5), (4.8, 1.7, 5), metal("#6b7479", panels=3), **A)            # knuckles
    # cloak: three hinged spans plus side falls
    m.bone("cloak_a", (0, 23.6, 2.9), "body")
    m.bone("cloak_b", (0, 15.6, 3.6), "cloak_a")
    m.bone("cloak_c", (0, 8.4, 3.9), "cloak_b")
    m.cube("cloak_a", (-7.2, 15.4, 2.9), (14.4, 8.6, .8), cloak, faces=cl, **C)
    m.cube("cloak_b", (-7.9, 8.2, 3.2), (15.8, 7.5, .8), cloak, faces=cl, **C)
    hemmed = tatter(cloth(DGREEN, folds=6, deep=.6), .1, 7)
    m.cube("cloak_c", (-8.6, .6, 3.5), (17.2, 7.8, .8), hemmed, faces={"north": tatter(cloth("#0e2015", folds=6, deep=.6), .1, 7)}, **C)
    for s, x in (("cloak_r", -7.7), ("cloak_l", 6.9)):
        m.bone(s, (x + .4, 23.2, 2.6), "body")
        m.cube(s, (x, 9.5, -.6), (.8, 13.6, 4.2), cloak, **C)

    # ---------------- greaves and boots
    L = dict(mirror_to="leftLeg")
    m.cube("rightLeg", (-3.9, 0, -2), (4, 12, 4), metal(DARK, bands=3), .28, tag="legs", **L)
    m.cube("rightLeg", (-4.05, 8.3, -2.35), (4.3, 3.5, 4.7), metal(SILVER, rivets=3), tag="legs", **L)
    m.cube("rightLeg", (-3.6, 5.3, -2.95), (3.4, 2.3, 1.2), metal("#9ca5aa", rivets=2), tag="legs", **L)  # knee
    m.cube("rightLeg", (-4.2, 1.6, -2.45), (4.6, 4.4, 4.9), metal(SILVER, rivets=3, panels=1), tag="boots", **L)
    m.cube("rightLeg", (-4.3, 5.4, -2.65), (4.8, .9, 5.3), metal("#a7b0b5"), tag="boots", **L)
    m.cube("rightLeg", (-4.25, -.1, -3.7), (4.7, 2.1, 6.3), metal("#6b7479", bands=1, rivets=3), tag="boots", **L)
    m.cube("rightLeg", (-3.6, .3, 2.2), (3.4, 1.2, .8), glow("#3dff7a"), tag="boots", **L)               # heel thruster
    m.bake()
    m.save("models/entity/doom_suit.geo.json", "textures/entity/doom_suit.png",
           [("geometry.doom.suit", None), ("geometry.doom.helm", "helm"), ("geometry.doom.chest", "chest"),
            ("geometry.doom.legs", "legs"), ("geometry.doom.boots", "boots")])
    return m


if __name__ == "__main__":
    m = build()
    print(m.tex_size, m.cube_count())
    import preview as pv
    it = lambda **k: pv.item("models/entity/doom_suit.geo.json", "geometry.doom.suit", "textures/entity/doom_suit.png", **k)
    pv.render([dict(out="doom.png", w=1400, h=800, dist=95, yaw=0, items=[it(pos=[-32, 0, 0], yaw=-20), it(pos=[0, 0, 0], yaw=25), it(pos=[32, 0, 0], yaw=165)]),
               dict(out="doom_face.png", w=800, h=700, dist=42, yaw=14, pitch=2, target=[0, 26, 0], items=[it()])])
