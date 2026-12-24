"""Movie-associated heroes on one shared rig (so they share locomotion clips), each with bespoke costume geometry."""
from core import Model
from paint import *

RIG = dict(hip=12, neck=24)


def rig(m):
    m.bone("root", (0, 0, 0))
    m.bone("waist", (0, 12, 0), "root")
    m.bone("body", (0, 12, 0), "waist")
    m.bone("head", (0, 24, 0), "body")
    for side, s in (("right", -1), ("left", 1)):
        m.bone(side + "Arm", (s * 5.6, 22, 0), "body")
        m.bone(side + "Fore", (s * 6.2, 17.6, 0), side + "Arm")
        m.bone(side + "Hand", (s * 6.2, 12.6, 0), side + "Fore")
        m.bone(side + "Leg", (s * 2.1, 12, 0), "root")
        m.bone(side + "Shin", (s * 2.1, 6.2, 0), side + "Leg")


def person(name, torso, sleeve, fore, glove, legs, boots, facep, hair=None, skin="#e0b090", side_head=None, back_head=None,
           top_head=None, bulk=0.0, belt=None, waist=None, density=4, bounds=(4, 4, 1.3)):
    m = Model("hero_" + name, density=density, bounds=bounds)
    rig(m)
    b = bulk
    m.cube("body", (-4.3 - b, 17.4, -2.35 - b * .6), (8.6 + 2 * b, 6.8, 4.7 + 1.2 * b), torso)
    m.cube("body", (-3.8 - b * .8, 11.8, -2.05 - b * .5), (7.6 + 1.6 * b, 5.8, 4.1 + b), waist or torso)
    if belt:
        m.cube("body", (-4.0 - b * .8, 11.6, -2.3 - b * .5), (8 + 1.6 * b, 1.5, 4.6 + b), belt)
    m.cube("body", (-1.6, 23.6, -1.6), (3.2, 1.2, 3.2), flat(skin))
    h = hair or "#5a3c22"
    m.cube("head", (-4, 24.4, -4), (8, 8, 8), flat(h), faces={"north": facep, "east": side_head or _side(skin, h), "west": side_head or _side(skin, h),
           "south": back_head or flat(h, .08), "up": top_head or flat(h, .08), "down": flat(skin)})
    A = lambda bone: dict(mirror_to="left" + bone)
    m.cube("rightArm", (-8.3 - b, 16.8, -2.1 - b * .4), (4.1 + b, 7, 4.2 + b * .8), sleeve, **A("Arm"))
    m.cube("rightFore", (-8.2 - b, 11.6, -1.95 - b * .5), (3.9 + b, 6, 3.9 + b), fore, **A("Fore"))
    m.cube("rightHand", (-8.05 - b, 10.2, -1.8 - b * .4), (3.6 + b, 2.8, 3.6 + b * .8), glove, **A("Hand"))
    m.cube("rightLeg", (-4.15 - b * .3, 5.6, -2.1 - b * .3), (4.1 + b * .3, 6.8, 4.2 + b * .6), legs, **A("Leg"))
    m.cube("rightShin", (-4.05 - b * .3, 0, -2 - b * .3), (3.9 + b * .3, 6.4, 4 + b * .6), boots, **A("Shin"))
    m.cube("rightShin", (-4.1 - b * .3, 0, -3.1 - b * .3), (4 + b * .3, 1.9, 1.4), boots, **A("Shin"))
    return m


def _side(skin, hair, ear=True):
    def f(w, h, rng, face):
        img = base(w, h, skin, rng, .025, (1.05, .92))
        put(img, 0, 0, 1, .3, hair)
        back = (0, .5) if face == "east" else (.5, 1)
        put(img, back[0], 0, back[1], .62, hair)
        if ear:
            c = .56 if face == "east" else .44
            put(img, c - .06, .42, c + .06, .62, mix(rgb(skin), 0, .14))
        return img
    return f


def cape(m, color, deep, w=9.5, length=19, trim=None, y=23):
    m.bone("cape_a", (0, y, 2.6), "body")
    m.bone("cape_b", (0, y - length * .5, 3), "cape_a")
    c, i = cloth(color, folds=5, deep=.6, hem=trim), cloth(deep, folds=5, deep=.5)
    m.cube("cape_a", (-w / 2, y - length * .5, 2.7), (w, length * .5 + .6, .6), c, faces={"north": i})
    m.cube("cape_b", (-w / 2 - .6, y - length, 2.85), (w + 1.2, length * .5 + .2, .6), c, faces={"north": i})


def emblem4(img, face, rng):
    """Chest roundel for the Four."""
    if face == "north":
        poly(img, [(.4, .16), (.6, .16), (.67, .3), (.67, .5), (.6, .64), (.4, .64), (.33, .5), (.33, .3)], "#f2f5f7")
        line(img, .44, .28, .44, .44, "#24507c"); line(img, .44, .44, .6, .44, "#24507c"); line(img, .55, .26, .55, .56, "#24507c")


def suit(c, trim, seams=2):
    def deco(img, face, rng):
        h, w = img.shape[:2]
        if face in ("north", "south"):
            for s in (.12, .88):
                line(img, s, 0, s + (.12 if s < .5 else -.12), 1, trim, k=.85)
    return compose(cloth(c, folds=1, deep=.1), deco)


def steve():
    tee = cloth("#1b1d21", folds=2, deep=.22)
    skin = "#dcae8c"
    jeans = cloth("#2b3444", folds=2, deep=.2)
    m = person("steve_rogers", tee, tee, flat(skin, .03), flat(skin, .03), jeans, leather("#46301f"),
               face(skin, "#b08a4e", "#3f78b5", beard="#a37d45", hairline=.2), "#b08a4e", skin, bulk=.25, belt=leather("#5a3b22"))
    m.cube("head", (-4.2, 31.4, -4.3), (8.4, 1.5, 6.8), flat("#b8925a", .1))
    m.cube("head", (-3.6, 32.2, -4.5), (7.2, 1.0, 4.0), flat("#bf9a60", .1), rot=(10, 0, 0))
    m.cube("rightFore", (-8.7, 12.2, -2.4), (4.7, 1.6, 4.7), leather("#3a2617"))
    hammer(m, "rightHand", (-6.3, 11, 0))
    shield(m)
    return m


def hammer(m, bone, at):
    b = m.bone("mjolnir", at, bone)
    x, y, z = at
    m.cube(b, (x - .55, y - .5, z - 6.8), (1.1, 1.1, 10), leather("#5b4027"))
    m.cube(b, (x - 2.2, y - 3.4, z - 10.6), (4.4, 7, 4.4), metal("#9da5ad", rivets=2, bands=1, wear=.2))
    m.cube(b, (x - 2.45, y - 2.7, z - 10.85), (4.9, 1.1, 4.9), metal("#7b838c"))
    m.cube(b, (x - 2.45, y + 1.8, z - 10.85), (4.9, 1.1, 4.9), metal("#7b838c"))
    m.cube(b, (x - .7, y - .65, z + 3), (1.4, 1.4, 1), metal("#b9c1c8"))


def shield(m):
    b = m.bone("shield", (8.4, 14.4, 0), "leftFore")

    def rings(w, h, rng, face):
        y, x = np.mgrid[0:h, 0:w]
        X, Y = (x + .5) / w - .5, (y + .5) / h - .5
        d = np.sqrt(X ** 2 + Y ** 2) * 2
        img = base(w, h, "#a3222c", rng, .02, (1.1, .85))
        img[(d < .78) & (d > .6), :3] = rgb("#c9ced3")
        img[d < .42, :3] = rgb("#274c8e")
        a = np.arctan2(X, -Y)
        star = d < .36 * (.55 + .45 * np.abs(np.cos(a * 2.5)) ** 3)
        img[star, :3] = rgb("#eef1f4")
        img[..., :3] *= (1 + .15 * np.clip(-X - Y, -1, 1))[..., None]
        img[d > 1.0] = 0
        return img
    blank = lambda w, h, rng, f: np.zeros((h, w, 4), np.float32)
    m.cube(b, (9.4, 8.2, -6.2), (.5, 12.4, 12.4), blank, faces={"west": rings, "east": rings}, density=5, skip=("north", "south", "up", "down"))
    m.cube(b, (9.0, 10.4, -4), (.5, 8, 8), blank, faces={"west": rings, "east": metal("#8d949b")}, density=4, skip=("north", "south", "up", "down"))


def thor():
    skin = "#dba884"

    def chest(img, face, rng):
        if face == "north":
            for x in (.22, .5, .78):
                for y in (.2, .62):
                    poly(img, [(x - .09, y), (x, y - .12), (x + .09, y), (x, y + .12)], "#c3cad2")
                    poly(img, [(x - .04, y), (x, y - .06), (x + .04, y), (x, y + .06)], "#5b6672")
    arm = metal("#3b414b", panels=1, wear=.1)
    m = person("thor", compose(metal("#2f343d", bands=1, wear=.08), chest), flat(skin, .03), metal("#8d96a1", bands=2, rivets=2),
               flat(skin, .03), cloth("#23262d", folds=2, deep=.2), leather("#4a3626"),
               face(skin, "#c49a4f", "#4f8fd0", beard="#ad8340", hairline=.18), "#c49a4f", skin, bulk=.7, belt=metal("#b79a56", panels=3))
    m.cube("head", (-4.25, 31.2, -4.3), (8.5, 1.6, 8.4), flat("#c79e55", .1))
    for s in (-1, 1):
        m.cube("body", (s * 5.2 - 1.7, 22, -2.7), (3.4, 1.8, 5.6), metal("#aab2bb", rivets=2), rot=(0, 0, s * -8))
        m.cube("body", (s * 3.4 - .9, 21.4, -3.2), (1.8, 1.8, .7), disc("#aab2bb", "#8d96a1", "#c3cad2"), density=6)
    cape(m, "#8e1a22", "#5c1016", 11, 21)
    b = m.bone("stormbreaker", (-6.6, 11, 0), "rightHand")
    m.cube(b, (-7.1, 10.5, -13), (1.1, 1.1, 21), leather("#6b5236"))
    m.cube(b, (-7.5, 7.2, -15.6), (1.9, 6.6, 4.2), metal("#8f99a4", rivets=2, wear=.2))
    m.cube(b, (-7.2, 3.2, -17.4), (1.3, 5.2, 7.4), metal("#b7c0ca", wear=.1), rot=(8, 0, 0))
    m.cube(b, (-7.3, 13.4, -15.2), (1.5, 3.2, 3.2), metal("#7a848e"))
    b = m.bone("odinforce", (0, 26, 0), "head")            # crown of light, scaled up in the final phase
    for a in range(0, 360, 45):
        m.cube(b, (-.3, 33.4, -5.6), (.6, 3.2, .6), glow("#8fd8ff", "#ffffff"), rot=(0, a, 0), pivot=(0, 33, 0))
    return m


def cyclops():
    blue, gold, skin = "#1f3f7d", "#e0b02f", "#e0b090"

    def x_belt(img, face, rng):
        if face in ("north", "south"):
            line(img, .05, 0, .5, .95, gold, t=3); line(img, .95, 0, .5, .95, gold, t=3)

    def cowl(img, face, rng):
        pass
    vis = compose(flat(skin, .02), lambda im, f, r: (put(im, 0, 0, 1, .3, blue), put(im, 0, .28, 1, .56, gold), put(im, .1, .36, .9, .47, "#ff3324", a=GLOW),
                  put(im, 0, .28, .14, .95, blue), put(im, .86, .28, 1, .95, blue), put(im, .36, .78, .64, .82, "#9c5a48"), put(im, .46, .56, .54, .68, "#c99b7c")))
    m = person("cyclops", compose(cloth(blue, folds=1, deep=.12), x_belt), cloth(blue, folds=1, deep=.12), cloth(gold, folds=1, deep=.15),
               cloth(gold, folds=1, deep=.1), cloth(blue, folds=1, deep=.15), cloth(gold, folds=1, deep=.18, hem="#8f6c14"), vis, blue, skin,
               side_head=flat(blue, .04), back_head=flat(blue, .04), top_head=flat("#6b4a2c", .1), belt=metal(gold, panels=5))
    m.cube("head", (-4.4, 28.2, -4.8), (8.8, 1.9, 2.6), metal(gold, wear=.05), faces={"north": compose(metal(gold, wear=.05), lambda im, f, r: put(im, .08, .28, .92, .72, "#ff3324", a=GLOW))}, density=6)
    for s in (-1, 1):
        m.cube("head", (s * 4.4 - .5, 28, -2.4), (1, 2.2, 3), metal(gold))
        m.cube("rightLeg" if s < 0 else "leftLeg", (s * 4.4 - .4, 7.4, -1.4), (.8, 2.4, 2.8), leather("#c79a26"))
    m.cube("head", (-3.6, 32, -3.7), (7.2, 1.1, 7.2), flat("#6b4a2c", .12))
    m.bone("visor", (0, 29, -5), "head")
    m.cube("visor", (-3.4, 28.6, -5.4), (6.8, 1.0, .7), glow("#ff2a1c", "#fff0ea"))
    return m


def magneto():
    red, deep, skin = "#7c1420", "#4a0c14", "#d9b49c"
    m = person("magneto", compose(metal(red, bands=2, wear=.05), lambda im, f, r: put(im, .44, 0, .56, 1, "#5b2f73") if f == "north" else None),
               cloth(red, folds=2, deep=.2), metal("#5b2f73", bands=1, wear=.05), cloth("#4b2660", folds=1), cloth(deep, folds=2, deep=.2),
               metal("#5b2f73", wear=.05), face(skin, "#c9c6c0", "#6e8aa0", brow="#b9b5ae"), "#c9c6c0", skin, belt=metal("#b08a3e", panels=3))
    hm = metal("#8f1a28", wear=.08, edge=.35)
    m.cube("head", (-4.6, 30.2, -4.7), (9.2, 3.2, 9.4), hm)
    m.cube("head", (-4.7, 24, 2.2), (9.4, 6.6, 2.6), hm)
    for s in (-1, 1):
        m.cube("head", (s * 4.45 - .45, 24.2, -4.9), (.9, 6.6, 7.8), hm)
        m.cube("head", (s * 3.6 - .9, 24.0, -5.0), (1.8, 4.2, 1.0), hm, rot=(0, 0, s * -6))
        m.cube("head", (s * 2.0 - 1.5, 29.6, -5.1), (3.0, 1.7, .9), metal("#5b2f73"), rot=(0, 0, s * 16))
    m.cube("head", (-.6, 27.6, -5.15), (1.2, 4, .8), hm)
    m.cube("body", (-5.8, 22.2, -3.1), (11.6, 2.3, 6.4), cloth("#5b2f73", folds=4))
    cape(m, "#8e1a2a", "#4b2660", 12.5, 22)
    for i in range(6):                         # orbiting scrap, revealed when he channels
        b = m.bone(f"scrap{i}", (0, 18, 0), "root", rot=(0, i * 60, 0))
        m.cube(b, (-1, 15 + (i * 5) % 9, -15), (2 + i % 2, 1.2 + i % 3, 1), metal("#737b84", wear=.5), rot=(i * 20, 0, i * 33))
    return m


def reed():
    skin = "#dcae8c"
    navy = "#2c5d92"
    m = person("reed_richards", compose(cloth("#dfe5ea", folds=2, deep=.12), lambda im, f, r: (put(im, .32, 0, .68, 1, navy), poly(im, [(.4, .2), (.6, .2), (.6, .5), (.4, .5)], "#f2f5f7")) if f == "north" else None),
               cloth("#dfe5ea", folds=2, deep=.12), cloth("#dfe5ea", folds=1, deep=.1), cloth(navy, folds=1), cloth(navy, folds=1, deep=.15), cloth("#e6ebef", folds=1, deep=.1),
               face(skin, "#4a3524", "#5a3f28", beard="#4a3524"), "#4a3524", skin, belt=metal("#c8d0d6", panels=3), waist=compose(cloth("#dfe5ea", folds=2, deep=.12), lambda im, f, r: put(im, .32, 0, .68, 1, navy) if f == "north" else None), side_head=compose(_side(skin, "#4a3524"), lambda im, f, r: put(im, .3, .3, .7, .45, "#b9b5ae", k=.6)))
    m.cube("head", (-4.2, 31.4, -4.3), (8.4, 1.4, 8.4), flat("#4a3524", .12))
    for s, side in ((-1, "right"), (1, "left")):     # telescoping segments driven by the stretch clips
        b = m.bone(side + "Stretch", (s * 6.2, 13, 0), side + "Fore")
        m.cube(b, (s * 6.2 - 1.5, 11.6, -1.5), (3, 1.6, 3), cloth(navy, folds=1, deep=.1))
    return m


def sue():
    skin = "#ecc3a6"
    blue = "#3a78b5"
    st = compose(suit(blue, "#eef2f5"), emblem4)
    m = person("sue_storm", st, suit(blue, "#eef2f5"), cloth("#eef2f5", folds=1, deep=.08), cloth("#eef2f5", folds=1, deep=.08), cloth(blue, folds=1, deep=.12),
               cloth("#eef2f5", folds=1, deep=.1), face(skin, "#e0c27a", "#3f78b5", brow="#b08d4e", mouth="#b5574f", hairline=.22, sideburn=.16), "#e0c27a", skin, belt=metal("#dfe5ea", panels=3), waist=suit(blue, "#eef2f5"))
    h = flat("#dfc078", .1)
    m.cube("head", (-4.4, 24.2, 1.2), (8.8, 8.4, 3.4), h)
    for s in (-1, 1):
        m.cube("head", (s * 4.25 - .5, 24, -3.2), (1, 8.4, 6), h)
    m.cube("head", (-4.3, 31.9, -4.4), (8.6, 1, 8.6), h)
    m.cube("head", (-3.6, 21.6, 2.4), (7.2, 3.4, 1.8), h)
    return m


def johnny():
    skin = "#e8b995"
    fire = _flames()
    m = person("johnny_storm", compose(suit("#3a78b5", "#eef2f5"), emblem4), fire, fire, glow("#ffb03a", "#fff6d0"), suit("#3a78b5", "#eef2f5"), fire,
               face(skin, "#c98a3a", "#ff9d2e", glow_eyes="#ffd98a"), "#c98a3a", skin, belt=metal("#dfe5ea", panels=3), waist=suit("#3a78b5", "#eef2f5"))
    for i, (x, z, a) in enumerate(((-3, -2.6, 8), (0, -3.2, 14), (3, -2.4, 6), (-2, 1, -8), (2, 1.4, -14), (0, 3, -22))):
        b = m.bone(f"flame{i}", (x, 31, z), "head")
        m.cube(b, (x - 1.3, 31, z - 1.1), (2.6, 5.6 - abs(x) * .5, 2.2), tatter(_flames(), .6, 3), rot=(a, 0, x * 5))
    for s, side in ((-1, "right"), (1, "left")):
        m.cube(side + "Arm", (s * 6.3 - 2.4, 22.6, -2.4), (4.8, 4.4, 4.8), tatter(_flames(), .75, 3), skip=("down", "up"))
    return m


def _flames():
    def f(w, h, rng, face):
        y, x = np.mgrid[0:h, 0:w]
        n = np.sin(x * .9 + rng.random() * 6) * .18 + np.sin(x * .37 + y * .5) * .16 + rng.normal(0, .05, (h, w))
        t = np.clip(y / max(1, h - 1) + n, 0, 1)
        img = np.ones((h, w, 4), np.float32)
        a, b, c = rgb("#e2380f"), rgb("#ff9626"), rgb("#ffe98a")
        img[..., :3] = np.where((t < .5)[..., None], mix(a, b, (t * 2)[..., None]), mix(b, c, ((t - .5) * 2)[..., None]))
        img[..., 3] = GLOW
        return img
    return f


def ben():
    r = rock("#c56f33", "#5c2c12", 6)

    def f(w, h, rng, _):
        img = r(w, h, rng, _)
        for a, b in ((.14, .4), (.6, .86)):
            put(img, a, .4, b, .53, "#2a1308"); put(img, a + .06, .425, b - .06, .51, "#6fc3ff")
        put(img, .08, .3, .92, .39, "#8a4519"); put(img, .24, .74, .76, .8, "#3a1a0a")
        return img
    navy = cloth("#2c5d92", folds=2, deep=.2, grid=2)
    m = person("ben_grimm", compose(navy, emblem4), navy, r, r, cloth("#24507c", folds=2, deep=.2), r, f, "#c56f33", "#c56f33", side_head=r, back_head=r, top_head=r,
               bulk=2.6, belt=leather("#1c1f24"), waist=navy)
    m.cube("head", (-4.5, 29.6, -4.8), (9, 1.8, 2), rock("#b5622b", "#5c2c12", 5))
    m.cube("head", (-3.4, 23.6, -4.9), (6.8, 2.6, 2), rock("#cf7a3c", "#5c2c12", 5))
    for s, side in ((-1, "right"), (1, "left")):
        for k in range(3):
            m.cube(side + "Hand", (s * 7.6 - 2.6 + k * 1.8, 9.3, -3.4), (1.6, 2.6, 1.8), rock("#cf7a3c", "#5c2c12", 4))
        m.cube(side + "Arm", (s * 8 - 2.4, 22.6, -2.6), (4.8, 1.8, 5.4), rock("#c56f33", "#5c2c12", 5))
        m.cube(side + "Shin", (s * 2.3 - 2.4, 0, -4.4), (4.8, 2.2, 2), rock("#b5622b", "#5c2c12", 4))
    return m


def gambit():
    skin = "#dcae8c"
    coat, pink = "#5b3d28", "#b32c6b"

    def chest(img, face, rng):
        if face == "north":
            for x in (.3, .7):
                put(img, x - .12, .1, x + .12, .9, "#d2467f")
                line(img, x, .1, x, .9, "#5a1233")
    hd = compose(face(skin, "#5a3420", "#c22b4a", stubble=True), lambda im, f, r: (put(im, 0, .24, 1, .34, "#1b1520"), put(im, 0, .24, .1, 1, "#1b1520"), put(im, .9, .24, 1, 1, "#1b1520"),
                 put(im, .23, .44, .33, .55, "#1a0a10"), put(im, .67, .44, .77, .55, "#1a0a10"), put(im, .26, .47, .3, .53, "#ff3d6e", a=GLOW), put(im, .7, .47, .74, .53, "#ff3d6e", a=GLOW)))
    m = person("gambit", compose(cloth("#231c2c", folds=1, deep=.1), chest), leather(coat, False), leather(coat, False), flat("#2a2230"), cloth("#1f1a28", folds=1),
               metal("#8c94a0", bands=3), hd, "#5a3420", skin, side_head=compose(_side(skin, "#5a3420"), lambda im, f, r: put(im, 0, .24, 1, .34, "#1b1520")))
    lc = leather(coat, False)
    m.cube("head", (-4.3, 31.5, -4.4), (8.6, 1.7, 8.7), flat("#5a3420", .14))
    m.cube("body", (-5.2, 21.8, -3.1), (10.4, 2.4, 6.3), lc)
    for s in (-1, 1):
        m.cube("body", (s * 4.4 - .5, 11.4, -2.9), (1, 11, 5.8), lc)
        n = m.bone("tail_r" if s < 0 else "tail_l", (s * 3.4, 12, 0), "body")
        m.cube(n, (s * 3.6 - 1.2, 2.2, -2.8), (2.4, 9.6, 5.8), lc)
    m.bone("cape_a", (0, 12, 2.6), "body")
    m.cube("cape_a", (-4.6, 2.2, 2.5), (9.2, 20, .7), lc)
    b = m.bone("staff", (-6.2, 11.2, 0), "rightHand")
    m.cube(b, (-6.7, 10.7, -13), (1, 1, 26), metal("#6b7480", bands=0, wear=.05))
    m.cube(b, (-6.95, 10.45, -14), (1.5, 1.5, 2), metal("#b9c1c8"))
    m.cube(b, (-6.95, 10.45, 12), (1.5, 1.5, 2), metal("#b9c1c8"))
    c = m.bone("cards", (6.2, 10.4, 0), "leftHand")
    for k in range(3):
        m.cube(c, (5.0 + k * .9, 7.4, -1.6), (.2, 3, 2.2), glow("#ff4fa0", "#ffd9ec"), rot=(0, 0, -16 + k * 16))
    return m


def shuri():
    def lines(img, face, rng):
        if face in ("north", "south"):
            for s in (0, 1):
                X = (lambda v: v) if s == 0 else (lambda v: 1 - v)
                line(img, X(.1), .05, X(.45), .45, "#c8b06a"); line(img, X(.2), .6, X(.46), .9, "#8b5bd0", a=GLOW); line(img, X(.05), .4, X(.4), .75, "#aeb4bb", k=.8)
    blk = compose(cloth("#17181d", folds=1, deep=.08, grid=4), lines)

    def mask(w, h, rng, _):
        img = flat("#17181d", .04)(w, h, rng, _)
        for s in (0, 1):
            X = (lambda v: v) if s == 0 else (lambda v: 1 - v)
            poly(img, [(X(.12), .4), (X(.42), .5), (X(.38), .58), (X(.16), .52)], "#eef2ff", a=GLOW)
            line(img, X(.06), .3, X(.46), .4, "#c8b06a"); line(img, X(.3), .62, X(.42), .85, "#aeb4bb", k=.8); line(img, X(.14), .1, X(.4), .3, "#aeb4bb", k=.6)
        poly(img, [(.44, .56), (.56, .56), (.5, .66)], "#c8b06a")
        return img
    pl = flat("#17181d", .04)
    m = person("shuri", blk, blk, metal("#23252c", bands=2, wear=.05), flat("#1b1c22"), blk, metal("#23252c", bands=2, wear=.05), mask, "#17181d", "#17181d",
               side_head=pl, back_head=pl, top_head=pl, belt=metal("#c8b06a", panels=5, wear=.05), bulk=-.25)
    for s in (-1, 1):
        m.cube("head", (s * 2.9 - .9, 32, -1.8), (1.8, 1.9, 1.2), pl, rot=(0, 0, s * -10))
        side = "right" if s < 0 else "left"
        for k in range(3):
            m.cube(side + "Hand", (s * 6.2 - 1.4 + k * 1.2, 8.4, -1.9), (.5, 2.2, .8), metal("#d5dbe2", wear=0))
        for k in range(5):
            m.cube("body", (s * (.8 + k * .8) - .25, 22.3 - k * .3, -2.75), (.5, 1.4, .5), metal("#d5dbe2", wear=0))
    return m


ROSTER = dict(steve_rogers=steve, thor=thor, cyclops=cyclops, magneto=magneto, reed_richards=reed, sue_storm=sue, johnny_storm=johnny, ben_grimm=ben, gambit=gambit, shuri=shuri)
HIDE = ["odinforce", "visor"] + [f"scrap{i}" for i in range(6)]


def build(name):
    m = ROSTER[name]()
    m.bake()
    m.save(f"models/entity/hero_{name}.geo.json", f"textures/entity/hero_{name}.png", [(f"geometry.doom.{name}", None)])
    return m


if __name__ == "__main__":
    import preview as pv
    for k in ROSTER:
        m = build(k)
        print(k, m.tex_size, m.cube_count())
    ks = list(ROSTER)
    it = lambda k, **a: pv.item(f"models/entity/hero_{k}.geo.json", f"geometry.doom.{k}", f"textures/entity/hero_{k}.png", hide=HIDE, **a)
    pv.render([dict(out=f"heroes{r}.png", w=1600, h=720, dist=108, yaw=0, pitch=5, target=[0, 17, 0], items=[it(k, pos=[(2 - i) * 23, 0, 0], yaw=22) for i, k in enumerate(ks[r * 5:r * 5 + 5])]) for r in range(2)])
