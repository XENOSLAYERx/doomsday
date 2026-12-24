"""Sentinel: 9-block mutant-hunting robot, drawn at half size (one texel = 2 units) so it keeps fat Minecraft pixels.

Reference basis: purple + gunmetal armour, silver faceplate with a flat vented mouth, headband of rectangular lights,
eyes that switch green/orange, battle-damaged units raised by Doom. Eye state doubles as allegiance.
"""
from pixel import *
from PIL import Image

P = Pal(hard="uvsmgj", u="#8a46b8", U="u1", v="#5f2c86", w="v-1.2", g="#4a5262", G="g1", h="g-1.2", s="#aab6c6", S="s1", t="s-1.2", m="#c3ccd8", M="m1", n="m-1.3", j="#2c323d", k="#12151b", o="#ff9a2e*", O="#fff0c4*", l="#ffe27a*", L="#fffbe0*", e="#3dff86*", E="#e2fff0*")


def vent(w, h, a="g", b="k"):
    g = grid(w, h, a)
    for y in range(1, h - 1, 2): g.rect(1, y, w - 1, y + 1, b)
    return g


def tex(m, geo=None): return m


def build():
    m = Big("sentinel", (9, 11, 4.5))
    m.bone("root", (0, 0, 0)); m.bone("hips", (0, 31, 0), "root"); m.bone("torso", (0, 35, 0), "hips"); m.bone("chest", (0, 42, 0), "torso"); m.bone("head", (0, 59, -1), "chest")
    B = m.box
    B("hips", (-7, 28, -4), (14, 5, 8), "v", P); B("hips", (-3, 24, -5), (6, 8, 10), "u", P); B("hips", (-8, 31, -5), (16, 2, 10), "s", P)
    B("torso", (-5, 33, -3), (10, 9, 6), "j", P); B("torso", (-6, 35, -4), (12, 2, 8), "g", P); B("torso", (-7, 38, -4), (14, 3, 8), "g", P)
    # chest: bolted breastplates around the core
    front = ["wuuuuuuuuuwwuuuuuuuuuw", "uUUUUUUUUuggSuUUUUUUUu"[:22], "uUuuuuuuUuggugUuuuuuuU"[:22]]
    g = grid(22, 14, "u").rect(0, 0, 22, 1, "U").rect(10, 0, 12, 14, "g").rect(0, 13, 22, 14, "w").rect(0, 8, 10, 9, "w").rect(12, 8, 22, 9, "w")
    for x, y in ((1, 2), (8, 2), (13, 2), (20, 2), (1, 11), (20, 11)): g.r[y][x] = "S"
    side = grid(12, 14, "v").rect(0, 6, 12, 7, "w").rect(3, 2, 9, 5, "g"); back = grid(22, 14, "v").rect(0, 6, 22, 7, "w")
    m.skin("chest", (-11, 43, -6), (22, 14, 12), Grid([a + b + a + c for a, b, c in zip(side.r, g.r, back.r)]), P)
    for x in (-10, 2): B("chest", (x, 45, -8), (8, 9, 3), "u", P); B("chest", (x + 1, 52, -8.3), (6, 1, 1), "U", P)
    m.cube("chest", (-8, 40, -6), (16, 4, 11), solid("g", P), faces={"north": paint(vent(16, 4), P)})
    B("chest", (-3, 47, -9), (6, 6, 3), "s", P); m.bone("core", (0, 50, -9), "chest")
    m.cube("core", (-2, 48, -9.6), (4, 4, 1), solid("o", P), faces={"north": paint(["oOOo", "OOOO", "OOOO", "oOOo"], P)})
    B("chest", (-13, 55, -5), (26, 3, 10), "s", P); B("chest", (-6, 56, -4), (12, 4, 8), "g", P)
    m.cube("chest", (-8, 44, 5), (16, 12, 4), solid("s", P), faces={"south": paint(vent(16, 12, "s"), P)})
    for x in (-7, 3): B("chest", (x, 42, 7), (4, 7, 4), "g", P); B("chest", (x + .5, 41, 7.5), (3, 1, 3), "o", P)
    # head: silver face, lamp headband
    B("head", (-5, 60, -5), (10, 10, 9), "u", P)
    face = lambda a, b: ["nmmmmmmn", "mMMMMMMm", "kkkmmkkk", f"k{a}{b}nn{b}{a}k", "nkkmmkkn", "mnmMMmnm", "mnkkkknm", "mnsksksm"[:8], "nmkkkkmn"]
    f9 = lambda a, b: Grid(face(a, b))
    m.cube("head", (-4, 60, -6.5), (8, 9, 2), solid("m", P), faces={"north": paint(f9("o", "O"), P)})
    only = lambda a, b: Grid([[c if c in (a, b) else "." for c in r] for r in f9(a, b).r])
    m.bone("eyes_green", (0, 64, -6), "head"); m.cube("eyes_green", (-4, 60, -6.6), (8, 9, 0), solid("m", P), faces={"north": paint(only("e", "E"), P)}, skip=("south", "east", "west", "up", "down"))
    off = Grid([["k" if c in "oO" else "." for c in r] for r in f9("o", "O").r])
    m.bone("eyes_off", (0, 64, -6), "head"); m.cube("eyes_off", (-4, 60, -6.7), (8, 9, 0), solid("m", P), faces={"north": paint(off, P)}, skip=("south", "east", "west", "up", "down"))
    lamp = lambda w: Grid([list("g" * w), [("l", "L", "g")[x % 3] for x in range(w)], list("h" * w)])
    m.cube("head", (-6, 67, -7), (12, 3, 11), solid("g", P), faces={k: paint(lamp(n), P) for k, n in (("north", 12), ("south", 12), ("east", 11), ("west", 11))})
    B("head", (-4, 70, -5), (8, 2, 8), "u", P); B("head", (-1, 70, -7), (2, 3, 10), "s", P); B("head", (-3, 57, -3), (6, 3, 6), "j", P)
    for x in (-7, 5): B("head", (x, 61, -3), (2, 6, 5), "s", P)
    # limbs
    for a, s in (("right", -1), ("left", 1)):
        for n, p, q in (("Arm", (s * 13.5, 54, 0), "chest"), ("Fore", (s * 16, 42, 0), "Arm"), ("Hand", (s * 16, 29, 0), "Fore"), ("Fingers", (s * 16, 25, -1.5), "Hand"), ("Leg", (s * 5.5, 29, 0), "root"), ("Shin", (s * 6, 15.5, 0), "Leg"), ("Foot", (s * 6, 3.5, 0), "Shin")):
            m.bone(a + n, p, a + q if q[0].isupper() else q)
    c = lambda b, o, z, ch, **k: B("right" + b, o, z, ch, P, mirror="left" + b, **k)
    def cs(b, o, z, g, **k): m.skin("right" + b, o, z, g, P, mirror="left" + b, **k)
    c("Arm", (-21, 49, -6), (10, 9, 11), "u"); c("Arm", (-22, 51, -5), (1, 5, 9), "s"); c("Arm", (-20, 58, -4), (8, 1, 7), "v"); c("Arm", (-19, 41, -3), (6, 9, 6), "j")
    c("Fore", (-20, 38, -4), (8, 4, 8), "g"); g = grid(40, 11, "u").rect(0, 3, 40, 4, "w").rect(0, 9, 40, 11, "s").rect(2, 5, 8, 8, "k").rect(12, 5, 18, 6, "l"); cs("Fore", (-21, 28, -5), (10, 11, 10), g)
    c("Hand", (-19, 23, -3), (6, 5, 6), "g"); c("Hand", (-17.5, 22, -1.5), (3, 1, 3), "o")
    for i in range(3): c("Fingers", (-19 + i * 2, 18, -3), (2, 5, 2), "jgj"[i])
    c("Fingers", (-13.5, 20, 0), (2, 4, 2), "g")
    c("Leg", (-10, 17, -4), (8, 13, 8), "v", inflate=.06); c("Leg", (-11, 19, -5), (9, 8, 2), "u")
    c("Shin", (-9.5, 13, -5), (7, 5, 9), "s"); g = grid(38, 11, "u").rect(0, 2, 38, 3, "w").rect(11, 4, 17, 9, "v").rect(29, 3, 38, 10, "g").rect(30, 4, 37, 5, "k").rect(30, 6, 37, 7, "k").rect(30, 8, 37, 9, "k"); cs("Shin", (-11, 3, -5), (9, 11, 10), g)
    c("Foot", (-11, 0, -9), (10, 4, 14), "v"); c("Foot", (-10, 4, -5), (8, 1, 9), "s")
    for i in range(3): c("Foot", (-11 + i * 3.5, 0, -11), (3, 3, 2), "g")
    m.bone("wreck", (0, 50, 0), "chest")
    for o, z, r in (((-10, 48, -9), (2, 11, 2), (10, 0, 24)), ((4, 44, -8), (1, 9, 1), (-14, 0, -30)), ((7, 56, -2), (2, 8, 2), (0, 20, -22)), ((-5, 41, 9), (2, 10, 2), (24, 0, 12))): B("wreck", o, z, "j", P, rot=r)
    for o in ((-7, 50, -8.5), (5, 46, -8.5)): B("wreck", o, (2, 2, 1), "o", P)
    m.bake()
    m.save("models/entity/sentinel.geo.json", "textures/entity/sentinel.png", [("geometry.doom.sentinel", None)])
    m.save_tex("textures/entity/sentinel_damaged.png", damaged); m.save_tex("textures/entity/sentinel_heavy.png", heavy)
    return m


def damaged(im):
    """Scorched clusters and missing plates, still whole pixels."""
    a = np.asarray(im).astype(np.float32) / 255; r = np.random.default_rng(5); H, W = a.shape[:2]; b = a.copy(); solid_ = a[..., 3] > .5
    for _ in range(int(W * H / 60)):
        x, y = r.integers(0, W - 3), r.integers(0, H - 3); w, h = r.integers(1, 4, 2); b[y:y + h, x:x + w, :3] *= r.choice([.3, .5, .7])
    b[..., :3] = b[..., :3] * [.86, .84, .8]
    out = np.where(solid_[..., None], b, a); return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), "RGBA")


def heavy(im):
    """Gameplay variant: blackened plates with crimson trim."""
    a = np.asarray(im).astype(np.float32) / 255; r, g, b = a[..., 0], a[..., 1], a[..., 2]; s = a[..., 3] > .5; v = (r + g + b) / 3
    pur = s & (b > g * 1.25) & (r > g * 1.1); a[pur, :3] = np.stack([v * .62, v * .5, v * .56], -1)[pur]
    sil = s & ~pur & (v > .55); a[sil, :3] = np.stack([v * .95, v * .34, v * .32], -1)[sil]
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), "RGBA")


if __name__ == "__main__":
    m = build(); print(m.tex_size, m.cube_count())
    import preview as pv
    it = lambda t="", **k: pv.item("models/entity/sentinel.geo.json", "geometry.doom.sentinel", f"textures/entity/sentinel{t}.png", **k)
    d = lambda **k: pv.item("models/entity/doom_suit.geo.json", "geometry.doom.suit", "textures/entity/doom_suit.png", **k)
    pv.render([dict(out="sentinel.png", w=1500, h=900, dist=360, yaw=0, pitch=4, target=[0, 70, 0], bg="#7ba4d6", items=[it(pos=[100, 0, 0], yaw=22, hide=["wreck", "eyes_green", "eyes_off"]), it("_heavy", pos=[0, 0, 30], yaw=0, hide=["wreck", "eyes_off"]),
        it("_damaged", pos=[-100, 0, 0], yaw=-24, hide=["leftFore", "leftHand", "leftFingers", "eyes_off"]), d(pos=[48, 0, -30], yaw=10)])])
