"""What Doom holds. Every ability has its own little block model floating over a plated gauntlet.

The rig sits in the player's own hand space (binding pivot = the vanilla rightItem pivot), so in first person the gauntlet
fills exactly the place of the vanilla arm. Third person hides it: the worn armour already has one.
"""
from pixel import *
import doom as D

NAMES = ["emerald_ray", "repulse", "missiles", "halt", "ward", "unmake", "rune_step", "raise", "grimoire"]
P = Pal(hard="mnyw", m="#b4bfcc", n="#6d7886", k="#1a201e", g="#35ff7a*", G="#d9ffe6*", c="#7fe9ff*", C="#ffffff*", o="#ff9d3d*", r="#d23b2b", y="#e8b843", w="#e6f4ea", s="#ffe08a*", S="#fffdf0*", t="#2fd8a0*", T="#0f7a5c*", u="#0b110e", v="#6dffa6*", p="#6b3f94", P="#b45cff*", a="#a9b0b6", b="#1d5a35", B="b-1.3", e="#e9dcc0", E="e-1", i="#1c7a44")
X, Y, Z = -6, 6, 0          # centre of the floating model, just past the fist


def build(n):
    m = Pix("focus_" + n, (2, 3, .8)); m.bone("focus", (-6, 15, 1), binding="q.item_slot_to_bone_name(c.item_slot)")
    m.bone("gauntlet", (-6, 15, 1), "focus")
    arm = ["pmmp", "mMMm", "pppp", "qqqq", "mMmm", "pmmp", "qqqq", "mMMm", "mEEm", "pmmp", "mMMm", "qdqd"]
    m.skin("gauntlet", (-8, 12, -2), (4, 12, 4), Grid([a * 4 for a in arm]), D.P, inflate=.3, bottom=["pmmp", "mdEm", "mEdm", "pmmp"])
    m.box("gauntlet", (-9, 16, -3), (6, 1, 6), "M", D.P)
    m.bone("orb", (X, Y, Z), "focus"); m.bone("halo", (X, Y, Z), "focus")
    b = lambda bone, dx, dy, dz, sx, sy, sz, ch, **k: m.box(bone, (X + dx, Y + dy, Z + dz), (sx, sy, sz), ch, P, **k)
    c = (X, Y, Z)
    if n == "emerald_ray":
        b("orb", -1, -2, -1, 2, 4, 2, "g"); b("orb", -2, -1, -1, 4, 2, 2, "g"); b("orb", -1, -1, -2, 2, 2, 4, "G")
        for s in (-1, 1): b("halo", s * 3 - .5, -1, -.5, 1, 2, 1, "m"); b("halo", -.5, -1, s * 3 - .5, 1, 2, 1, "m")
    elif n == "repulse":
        b("orb", -1, -1, -1, 2, 2, 2, "C")
        for q in range(4): m.box("halo", (X - 2, Y - .5, Z - 3), (4, 1, 1), "c", P, rot=(0, q * 90, 0), pivot=c)
        for q in range(4): m.box("halo", (X - .5, Y - 1.5, Z - 3.6), (1, 3, 1), "m", P, rot=(0, 45 + q * 90, 0), pivot=c)
    elif n == "missiles":
        for i, (dx, dz) in enumerate(((-2, -1), (0, 1), (2, -1))):
            b("orb", dx - .5, -2, dz, 1, 4, 1, "m"); b("orb", dx - .5, -3, dz, 1, 1, 1, "r"); b("orb", dx - .5, 2, dz, 1, 1, 1, "o")
        b("halo", -3, 1, -2, 6, 1, 4, "n")
    elif n == "halt":
        b("orb", -2, -2, -.5, 4, 3, 1, "m"); b("orb", -1, -1, -.8, 2, 1, 1, "S")
        for i in range(4): b("orb", -2 + i, -5 + (i in (0, 3)), -.5, 1, 3 - (i in (0, 3)), 1, "nm"[i % 2])
        b("orb", 2, -2, -.5, 1, 2, 1, "n")
        for q in range(4): m.box("halo", (X - .5, Y - .5, Z - 4), (1, 1, 1), "s", P, rot=(0, q * 90, 0), pivot=c)
    elif n == "ward":
        b("orb", -2, -3, -.5, 4, 4, 1, "t"); b("orb", -1, 1, -.5, 2, 1, 1, "t"); b("orb", -.5, -2, -.8, 1, 3, 1, "C"); b("orb", -1, -2, -.8, 2, 1, 1, "C")
        for q in range(4): m.box("halo", (X - 1, Y - 1, Z - 3.6), (2, 1, 1), "T", P, rot=(0, q * 90, 0), pivot=c)
    elif n == "unmake":
        b("orb", -1.5, -1.5, -1.5, 3, 3, 3, "u"); b("orb", -.5, -2, -.5, 1, 4, 1, "v"); b("orb", -2, -.5, -.5, 4, 1, 1, "v"); b("orb", -.5, -.5, -2, 1, 1, 4, "v")
        for q in range(4): m.box("halo", (X - .5, Y - 1 + q % 2, Z - 3.5), (1, 1, 1), "u" if q % 2 else "v", P, rot=(0, q * 90, 0), pivot=c)
    elif n == "rune_step":
        for dx, dy, sx, sy in ((-2, -3, 4, 1), (-2, 2, 4, 1), (-3, -2, 1, 4), (2, -2, 1, 4)): b("orb", dx, dy, -.5, sx, sy, 1, "g")
        b("orb", -2, -2, 0, 4, 4, 0, "B"); b("halo", -.5, -.5, -.5, 1, 1, 1, "G")
    elif n == "raise":
        b("orb", -2, -3, -2, 4, 4, 4, "a"); b("orb", -2, -3, -2.2, 4, 1, 1, "s"); b("orb", -2, -1, -2.2, 1, 1, 1, "g"); b("orb", 1, -1, -2.2, 1, 1, 1, "g"); b("orb", -1, 0, -2.2, 2, 1, 1, "k"); b("orb", -3, -2, -1, 6, 2, 2, "p"); b("halo", -3, 2, -2, 6, 1, 4, "p"); b("halo", -1, 1, -1, 2, 1, 2, "o")
    else:                   # an open book lying over the palm
        for s in (-1, 1):
            r = dict(rot=(0, 0, s * 14), pivot=(X, Y, 0)); x = X if s > 0 else X - 4
            m.box("orb", (x, Y, -3), (4, 1, 6), "b", P, **r)
            page = grid(4, 6, "e")
            for y in range(1, 5): page.rect(1, y, 3, y + 1, "i" if y % 2 else "e")
            m.cube("orb", (x, Y - 1, -2.5), (4, 1, 5), solid("e", P), faces={"down": paint(page.cut(0, 0, 4, 5), P)}, **r)
        m.box("halo", (X - .5, Y - 3, -.5), (1, 1, 1), "g", P)
    m.bake(); m.save(f"models/entity/focus_{n}.geo.json", f"textures/entity/focus_{n}.png", [(f"geometry.doom.focus_{n}", None)])
    return m


if __name__ == "__main__":
    for n in NAMES: build(n)
