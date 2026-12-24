"""Sentinel: 9-block (144 unit) mutant-hunting robot.

Reference basis: purple + gunmetal armour, silver faceplate with a flat vented mouth, heavy headband of rectangular
lights, eyes that switch green/orange, and battle-damaged units raised by Doom. Eye state doubles as allegiance.
"""
from core import Model
import numpy as np
from paint import *

PURPLE, PLUM, GUN, STEEL, FACE = "#5b2f73", "#3d1f50", "#3c4148", "#6d757d", "#a9b0b6"


def face_plate(eyes):
    def f(w, h, rng, face):
        img = metal(FACE, wear=.1, edge=.3)(w, h, rng, face)
        for s in (0, 1):
            X = (lambda v: v) if s == 0 else (lambda v: 1 - v)
            poly(img, [(X(.08), .2), (X(.45), .3), (X(.43), .44), (X(.12), .38)], "#14171a")
            poly(img, [(X(.14), .245), (X(.41), .32), (X(.39), .41), (X(.17), .36)], eyes, a=GLOW)
            poly(img, [(X(.2), .28), (X(.35), .32), (X(.34), .37), (X(.22), .34)], "#fffbe6", a=GLOW)
            line(img, X(.1), .48, X(.24), .95, "#5b6269", k=.9)
            line(img, X(.36), .5, X(.3), .62, "#5b6269", k=.7)
        poly(img, [(.46, .3), (.54, .3), (.58, .58), (.42, .58)], "#dfe4e8", k=.5)
        put(img, .28, .67, .72, .86, "#15181b")                      # flat vented mouth
        for i in range(5):
            put(img, .31 + i * .083, .69, .34 + i * .083, .84, "#868e95")
        return img
    return f


def lights(w, h, rng, face):
    """Headband of rectangular lamps."""
    img = metal(GUN)(w, h, rng, face)
    n = max(2, w // 6)
    for i in range(n):
        put(img, (i + .16) / n, .25, (i + .84) / n, .75, "#ffe08a", a=GLOW)
        put(img, (i + .3) / n, .4, (i + .7) / n, .6, "#fffdf0", a=GLOW)
    return img


def vents(p, n=5):
    def f(w, h, rng, face):
        img = p(w, h, rng, face)
        for i in range(n):
            put(img, .12, .14 + i * .76 / n, .88, .14 + (i + .5) * .76 / n, "#0f1113")
        return img
    return f


def scorch(img_, seed=5):
    """Battle damage pass over a finished atlas: burns, gashes, exposed frame."""
    import numpy as np
    from PIL import Image
    a = np.asarray(img_).astype(np.float32) / 255
    r = np.random.default_rng(seed)
    H, W = a.shape[:2]
    lit = a[..., 3] > .5
    y, x = np.mgrid[0:H, 0:W]
    dmg = np.zeros((H, W))
    for _ in range(150):
        cx, cy, s = r.uniform(0, W), r.uniform(0, H), r.uniform(4, 17)
        dmg = np.maximum(dmg, np.exp(-(((x - cx) / s) ** 2 + ((y - cy) / (s * .7)) ** 2)))
    dmg = np.clip(dmg + r.normal(0, .12, (H, W)), 0, 1)[..., None]
    b = a.copy()
    b[..., :3] = a[..., :3] * (1 - .68 * dmg)
    for _ in range(120):      # bright gashes with a dark core
        cx, cy, L, t = r.integers(0, W), r.integers(0, H), r.integers(5, 16), r.uniform(-1, 1)
        for k in range(L):
            px, py = int(cx + k), int(cy + k * t)
            if 0 <= px < W and 1 <= py < H - 1:
                b[py, px, :3] = .05
                b[py - 1, px, :3] = b[py - 1, px, :3] * .4 + .4
    b[..., 3] = a[..., 3]
    out = np.where(lit[..., None], b, a)
    out[a.sum(-1) == 0] = 0
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), "RGBA")


def build():
    m = Model("sentinel", density=1, bounds=(9, 11, 4.5))
    pu, pl = metal(PURPLE, panels=1, bands=1, rivets=4, wear=.35, seam=.07, jitter=1, edge=.2), metal(PLUM, bands=2, wear=.3, seam=.07, jitter=1, edge=.18)
    gun, st = metal(GUN, bands=2, wear=.25, seam=.08, edge=.18), metal(STEEL, bands=1, rivets=4, wear=.3, seam=.1)
    joint = metal("#24282d", bands=5, wear=.1, seam=.12, edge=.15)
    m.bone("root", (0, 0, 0))
    m.bone("hips", (0, 62, 0), "root")
    m.bone("torso", (0, 70, 0), "hips")
    m.bone("chest", (0, 84, 0), "torso")
    m.bone("head", (0, 118, -2), "chest")
    # pelvis + waist
    m.cube("hips", (-15, 54, -9), (30, 11, 18), pu)
    m.cube("hips", (-6, 46, -10.5), (12, 16, 21), gun)
    m.cube("hips", (-17, 60, -10), (34, 5, 20), st)
    m.cube("torso", (-10, 64, -7), (20, 22, 14), joint)
    m.cube("torso", (-13, 68, -8.5), (26, 5, 17), gun)
    m.cube("torso", (-14, 76, -9), (28, 6, 18), gun)
    # chest
    m.cube("chest", (-22, 86, -12), (44, 28, 24), pu)
    m.cube("chest", (-19, 90, -15), (17, 19, 5), metal("#653680", rivets=3, wear=.3, seam=.07), rot=(0, 0, 0))
    m.cube("chest", (2, 90, -15), (17, 19, 5), metal("#653680", rivets=3, wear=.3, seam=.07))
    m.cube("chest", (-16, 80, -11.5), (32, 8, 21), vents(gun, 3))
    m.cube("chest", (-6, 96, -16.6), (12, 12, 4), metal(STEEL, rivets=3))
    m.cube("chest", (-4, 98, -17.4), (8, 8, 1.4), disc("#8a929a", "#ff9d3d", "#fff3cf"), density=2)
    m.bone("core", (0, 102, -17), "chest")
    m.cube("core", (-3, 99, -18.0), (6, 6, 1), glow("#ff9d3d", "#fff6de"), density=2)
    m.cube("chest", (-26, 110, -10), (52, 7, 20), st)
    m.cube("chest", (-12, 112, -8), (24, 7, 15), gun)                     # collar
    m.cube("chest", (-17, 88, 11), (34, 26, 8), vents(st, 5))             # back reactor
    for x in (-15, 7):
        m.cube("chest", (x, 84, 14), (8, 14, 8), gun)
        m.cube("chest", (x + 1, 82, 15), (6, 3, 6), glow("#ff8a2d", "#fff0c4"))
    # head
    m.cube("head", (-9, 119, -10), (18, 21, 17), metal(PURPLE, panels=1, wear=.2))
    m.cube("head", (-8, 118.5, -12.4), (16, 17, 4), metal(FACE, wear=.1), faces={"north": face_plate("#ff9d2e")}, density=2)
    m.bone("eyes_green", (0, 128, -12), "head")
    m.cube("eyes_green", (-8, 118.5, -12.6), (16, 17, .3), lambda w, h, r, f: base(w, h, "#000000", r) * 0,
           faces={"north": _eyes_only("#35ff7a")}, density=2, skip=("south", "east", "west", "up", "down"))
    m.bone("eyes_off", (0, 128, -12), "head")
    m.cube("eyes_off", (-8, 118.5, -12.65), (16, 17, .3), lambda w, h, r, f: base(w, h, "#000000", r) * 0,
           faces={"north": _eyes_dark}, density=2, skip=("south", "east", "west", "up", "down"))
    m.cube("head", (-10.5, 134, -13.5), (21, 5, 22), metal(GUN), faces={k: lights for k in ("north", "east", "west", "south")}, density=2)
    m.cube("head", (-8, 139, -9), (16, 4, 15), metal(PURPLE, panels=2))
    m.cube("head", (-2, 139, -12), (4, 5, 18), metal(PLUM))               # crest
    for x in (-12, 9):
        m.cube("head", (x, 122, -6), (3, 11, 9), st)
        m.cube("head", (x + (-1 if x < 0 else 2), 125, -3.5), (2, 5, 5), gun)
    m.cube("head", (-6, 114, -6), (12, 6, 11), joint)
    m.cube("head", (-5, 116.6, -13.0), (10, 3, 4), metal("#8d959b", rivets=2), density=2)
    # limbs
    for side, s in (("right", -1), ("left", 1)):
        m.bone(side + "Arm", (s * 27, 108, 0), "chest")
        m.bone(side + "Fore", (s * 32, 84, 0), side + "Arm")
        m.bone(side + "Hand", (s * 32, 58, 0), side + "Fore")
        m.bone(side + "Fingers", (s * 32, 50, -3), side + "Hand")
        m.bone(side + "Leg", (s * 11, 58, 0), "root")
        m.bone(side + "Shin", (s * 12, 31, 0), side + "Leg")
        m.bone(side + "Foot", (s * 12, 7, 0), side + "Shin")
    c = lambda b, *a, **k: m.cube("right" + b, *a, mirror_to="left" + b, **k)
    c("Arm", (-42, 98, -11), (19, 19, 22), pu)                                   # shoulder block
    c("Arm", (-44, 104, -9), (4, 11, 18), st)
    c("Arm", (-40, 115, -8), (15, 4, 16), metal(PLUM, rivets=4))
    c("Arm", (-38, 82, -6), (12, 18, 12), joint)
    c("Fore", (-40, 77, -8), (16, 9, 16), gun)                                   # elbow
    c("Fore", (-42, 58, -9.5), (20, 21, 19), pu)                                 # forearm bracer
    c("Fore", (-43, 61, -7), (3, 15, 14), vents(st, 4))
    c("Fore", (-40, 55, -8), (16, 4, 16), st)
    c("Hand", (-38.5, 45, -6), (13, 11, 12), gun)
    c("Hand", (-35, 43.9, -3), (6, 1.4, 6), glow("#ff9d3d", "#fff6de"))          # palm emitter
    for i in range(3):
        c("Fingers", (-38 + i * 4.4, 37, -7), (3.6, 10, 4.4), joint)
    c("Fingers", (-27, 40, 0), (4, 9, 4.4), joint, rot=(0, 0, 12))
    c("Leg", (-20, 33, -8), (17, 27, 16), pl)
    c("Leg", (-21.5, 38, -9.5), (18, 16, 4), metal(PURPLE, rivets=4, bands=1))
    c("Shin", (-19, 26, -9.5), (15, 9, 17), st)                                  # knee
    c("Shin", (-21.5, 6, -9), (19, 22, 19), pu)
    c("Shin", (-17.5, 9, -11), (11, 17, 3), metal(PLUM, bands=3))
    c("Shin", (-20, 12, 9.5), (16, 13, 4), vents(gun, 4))
    c("Foot", (-22.5, 0, -17), (21, 8, 29), metal(PURPLE, panels=1, rivets=4, wear=.4, seam=.07))
    c("Foot", (-21, 7, -10), (18, 4, 19), st)
    for i in range(3):
        c("Foot", (-21.5 + i * 6.8, 0, -20.5), (5.6, 5.5, 5), gun)
    # Raised-from-rubble dressing; only shown on the damaged variant
    m.bone("wreck", (0, 100, 0), "chest")
    for o, z, r in (((-20, 96, -17), (3, 22, 3), (10, 0, 24)), ((8, 88, -16), (2, 17, 2), (-14, 0, -30)), ((14, 112, -4), (3, 16, 3), (0, 20, -22)), ((-9, 82, 18), (3, 20, 3), (24, 0, 12))):
        m.cube("wreck", o, z, metal("#1d2023", bands=3), rot=r)
    for o in ((-14, 100, -16.2), (10, 92, -16.2), (-24, 104, -11.4)):
        m.cube("wreck", o, (3, 3, 1), glow("#ff6a1f", "#ffe9b0"))
    m.bake()
    m.save("models/entity/sentinel.geo.json", "textures/entity/sentinel.png", [("geometry.doom.sentinel", None)])
    m.save_tex("textures/entity/sentinel_damaged.png", scorch)
    m.save_tex("textures/entity/sentinel_heavy.png", heavy)
    return m


def _eyes_dark(w, h, rng, face):
    img = face_plate("#ffffff")(w, h, rng, face)
    lit = img[..., 3] < .5
    out = np.zeros_like(img)
    out[lit] = (.09, .1, .11, 1)
    return out


def heavy(img_):
    """Original gameplay variant: blackened armour with hot trim."""
    from PIL import Image
    a = np.asarray(img_).astype(np.float32) / 255
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    purple = (b > g * 1.25) & (r > g * 1.1) & (a[..., 3] > .5)
    v = (r + g + b) / 3
    a[purple, :3] = np.stack([v * .82, v * .74, v * .8], -1)[purple]
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), "RGBA")


def _eyes_only(color):
    full = face_plate(color)

    def f(w, h, rng, face):
        img = full(w, h, rng, face)
        img[img[..., 3] > .5] = 0
        return img
    return f


if __name__ == "__main__":
    m = build()
    print(m.tex_size, m.cube_count())
    import preview as pv
    it = lambda t="", **k: pv.item("models/entity/sentinel.geo.json", "geometry.doom.sentinel", f"textures/entity/sentinel{t}.png", **k)
    d = lambda **k: pv.item("models/entity/doom_suit.geo.json", "geometry.doom.suit", "textures/entity/doom_suit.png", **k)
    pv.render([dict(out="sentinel.png", w=1500, h=950, dist=380, yaw=0, pitch=4, target=[0, 70, 0], items=[
        it(pos=[100, 0, 0], yaw=22, hide=["wreck", "eyes_green", "eyes_off"]), it(pos=[0, 0, 30], yaw=0, hide=["wreck", "eyes_off"]),
        it("_damaged", pos=[-100, 0, 0], yaw=-24, hide=["leftFore", "leftHand", "leftFingers", "eyes_off"]), d(pos=[48, 0, -30], yaw=10)]),
        dict(out="sentinel_head.png", w=700, h=600, dist=110, yaw=18, pitch=-6, target=[0, 126, 0], items=[it(hide=["wreck", "eyes_green", "eyes_off"])])])
