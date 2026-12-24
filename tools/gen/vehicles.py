"""Team transports (gameplay adaptation, original designs): a grey tilt-engine jet, a black delta jet and an open hover car.

Drawn at half size. Model faces -Z. `ramp`, `fan_*`, `flame_*` and `crew` bones are animated.
"""
from pixel import *

P = Pal(hard="agkbw", a="#8f9cae", A="a1", d="a-1.4", g="#4a5262", k="#23272f", K="k1", w="#eef2f8", b="#2f74e0", c="b-1.2", r="#cf2b36", y="#f7c531", G="#7fd8ff*", W="#e8fbff*", o="#ff9a2e*", O="#fff2c0*", v="#4fb4e8", V="v1", u="#0d0f14")
KINDS = ["quinjet", "xjet", "fantasticar"]
RAMP = dict(quinjet=-30, xjet=-30, fantasticar=0)   # degrees the boarding ramp swings to reach the ground


def common(m):
    m.bone("root", (0, 0, 0)); m.bone("hull", (0, 8, 0), "root")


def jet():
    m = Big("quinjet", (14, 7, 2.5)); common(m); B = lambda o, z, c, b="hull", **k: m.box(b, o, z, c, P, **k)
    B((-6, 5, -14), (12, 9, 26), "a"); B((-5, 4, -12), (10, 1, 22), "g"); B((-5, 14, -10), (10, 2, 18), "a"); B((-1, 16, -4), (2, 1, 12), "d")
    B((-5, 5, -20), (10, 6, 6), "a"); B((-4, 5, -25), (8, 4, 5), "a"); B((-3, 5, -28), (6, 3, 3), "d")
    glass = ["VVvkkvVV"[:8], "VvvkkvvV", "vvvkkvvv"]; m.cube("hull", (-4, 10, -18), (8, 3, 5), solid("v", P), faces={"north": paint(glass, P)}); B((-4, 13, -15), (8, 1, 5), "v")
    for s in (-1, 1):
        w = "rl"[s > 0]
        B((6 if s > 0 else -18, 9, -6), (12, 2, 12), "a"); B((6 if s > 0 else -18, 9, -7), (12, 1, 1), "A"); f = m.bone("fan_" + w, (s * 22, 10, 0), "hull")
        B((s * 22 - 5, 8, -5), (10, 4, 2), "g", f); B((s * 22 - 5, 8, 3), (10, 4, 2), "g", f); B((s * 22 - 5, 8, -3), (2, 4, 6), "g", f); B((s * 22 + 3, 8, -3), (2, 4, 6), "g", f)
        r = m.bone("rotor_" + w, (s * 22, 10, 0), f); B((s * 22 - 3, 9.5, -.5), (6, 1, 1), "A", r); B((s * 22 - .5, 9.5, -3), (1, 1, 6), "A", r)
        fl = m.bone("flame_" + w, (s * 22, 8, 0), f); B((s * 22 - 2, 4, -2), (4, 4, 4), "G", fl); B((s * 22 - 1, 1, -1), (2, 3, 2), "W", fl)
        B((s * 5 - 1, 14, 6), (2, 8, 6), "a", rot=(0, 0, -s * 16)); B((s * 6 - .5, 7, -13.9), (1, 2, 8), "r"); B((s * 4 - 2, 5, 12), (4, 5, 3), "g"); B((s * 4 - 1.5, 5.5, 15), (3, 4, 1), "o", m.bone("jet_" + w, (s * 4, 8, 15), "hull"))
        for z in (-9, 8): B((s * 5 - 1, 0, z), (2, 5, 2), "g"); B((s * 5 - 2, 0, z - 1), (4, 1, 4), "k")
    B((-3, 5.4, 11.7), (6, 7, .5), "u"); m.bone("ramp", (0, 5, 12), "hull"); B((-4, 4.5, 12), (8, 1, 10), "d", "ramp"); return m


def xjet():
    m = Big("xjet", (16, 7, 2.5)); common(m); B = lambda o, z, c, b="hull", **k: m.box(b, o, z, c, P, **k)
    B((-5, 5, -16), (10, 7, 30), "k"); B((-4, 5, -24), (8, 5, 8), "k"); B((-3, 5, -31), (6, 3, 7), "K"); B((-1, 5, -36), (2, 2, 5), "K"); B((-3, 12, -14), (6, 2, 20), "k")
    m.cube("hull", (-3, 10, -21), (6, 2, 6), solid("v", P), faces={"north": paint(["VvvvvV", "vvkkvv"], P)})
    for s in (-1, 1):
        w = "rl"[s > 0]
        for i, (x, l, z) in enumerate(((5, 24, -10), (9, 20, -6), (13, 16, -2), (17, 12, 2), (21, 8, 6))): B((x if s > 0 else -x - 4, 6, z), (4, 2, l), "kKkKk"[i])
        B((25 if s > 0 else -26, 6, 6), (1, 2, 8), "y"); B((s * 4 - 1, 12, 6), (2, 9, 8), "k", rot=(-12, 0, -s * 14)); B((s * 4.6 - .5, 19, 9), (1, 2, 5), "y", rot=(-12, 0, -s * 14))
        B((s * 5 - 3, 5, 14), (6, 5, 3), "g"); j = m.bone("flame_" + w, (s * 5, 7, 17), "hull"); B((s * 5 - 2, 6, 17), (4, 3, 5), "o", j); B((s * 5 - 1, 6.5, 22), (2, 2, 3), "O", j)
        for z in (-10, 8): B((s * 4 - 1, 0, z), (2, 5, 2), "g"); B((s * 4 - 2, 0, z - 1), (4, 1, 4), "g")
    m.cube("hull", (-2, 14.2, -4), (4, 0, 4), solid("y", P), faces={"up": paint(["yyyy", "yrry", "yrry", "yyyy"], P)}, skip=("north", "south", "east", "west", "down"))
    B((-2, 5.4, 13.7), (4, 6, .5), "u"); m.bone("ramp", (0, 5, 14), "hull"); B((-2, 4.5, 14), (4, 1, 10), "g", "ramp"); return m


def car():
    m = Big("fantasticar", (10, 5, 1.5)); common(m); B = lambda o, z, c, b="hull", **k: m.box(b, o, z, c, P, **k)
    B((-7, 4, -14), (14, 3, 28), "w"); B((-6, 3, -12), (12, 1, 24), "g"); B((-5, 5, -19), (10, 2, 5), "w"); B((-3, 5, -22), (6, 1, 3), "b"); B((-7, 7, -14), (14, 1, 4), "b"); B((-7, 7, 10), (14, 3, 4), "b")
    for s in (-1, 1):
        w = "rl"[s > 0]; B((s * 6.5 - .5, 7, -10), (1, 2, 20), "b"); B((7 if s > 0 else -13, 4, 2), (6, 2, 10), "w"); B((12 if s > 0 else -13, 4, 4), (1, 3, 8), "b")
        f = m.bone("flame_" + w, (s * 9, 4, 6), "hull"); B((s * 9 - 2, 2, 4), (4, 2, 4), "G", f); f = m.bone("jet_" + w, (s * 4, 7, 14), "hull"); B((s * 4 - 1.5, 5, 14), (3, 2, 2), "G", f)
        for z in (-7, 3): B((s * 3 - 2, 7, z), (4, 1, 4), "k"); B((s * 3 - 2, 8, z + 3), (4, 5, 1), "k")
    m.cube("hull", (-5, 8, -11), (10, 4, 1), solid("G", P), faces={k: paint(["VVVVVVVVVV"] + ["v........v"] * 2 + ["vvvvvvvvvv"], P) for k in ("north", "south")}, skip=("up", "down"), rot=(-18, 0, 0))
    m.cube("hull", (-2, 7.6, -13.6), (4, 0, 4), solid("w", P), faces={"up": paint(["w..w", "w..w", "wwww", "...w"], P)}, skip=("north", "south", "east", "west", "down")); return m


def build():
    for n, f in zip(KINDS, (jet, xjet, car)):
        m = f(); m.bake(); m.save(f"models/entity/{n}.geo.json", f"textures/entity/{n}.png", [(f"geometry.doom.{n}", None)]); print(n, m.tex_size, m.cube_count())


if __name__ == "__main__":
    build()
    import preview as pv
    it = lambda n, **k: pv.item(f"models/entity/{n}.geo.json", f"geometry.doom.{n}", f"textures/entity/{n}.png", **k)
    pv.render([dict(out="vehicles.png", w=1700, h=620, dist=250, yaw=0, pitch=22, target=[0, 14, 0], bg="#7ba4d6", items=[it("quinjet", pos=[95, 0, 0], yaw=30), it("xjet", pos=[0, 0, 10], yaw=-26), it("fantasticar", pos=[-85, 0, 0], yaw=26)])])
