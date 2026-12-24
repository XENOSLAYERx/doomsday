"""Guards, projectiles, throne and FX decals (telegraphs, portals, wards, sigils, incursion)."""
import math, os
from PIL import Image
from core import *
from paint import rgb, mix
from pixel import *
import heroes as H

PROJ = ["missile", "mjolnir", "shield", "card", "fireball", "debris", "plasma", "ring"]


def guard():
    p = Pal(hard="mgy", g="#4b5a63", G="g1", h="g-1.3", c="#2f7d49", C="c1", x="c-1.2", y="#d9ac45", k="#1b2126", l="#30383f", e="#5dffa0*")
    front = ["GggggggG", "gGGggGGg", "hhhhhhhh", "kkkkkkkk", "keekkeek", "gkkkkkkg", "ggkhhkgg", "hgkhhkgh"]
    side = ["gggggggg", "gGGGggGg", "hhhhhhhh", "ggggggkk", "ggGgggkk", "gggggggg", "gggggggg", "hhhhhhhh"]
    bf = ["gGgccgGg", "gGGccGGg", "gggccggg", "hggccggh", "cCcyycCc", "ccxyyxcc", "cCcccccC"[:8], "ccxccxcc", "xccccccx", "llyyyyll", "cCccccCc", "cxccccxc"]
    body = H.BODY(bf, ["gggg", "gGGg", "hggh", "hhhh"] + ["cCCc", "cxxc"] * 2 + ["xccx", "llll", "cccc", "cxxc"], ["gggggggg", "gGGggGGg", "hggggggh", "hhhhhhhh"] + ["ccCccCcc"] * 5 + ["llllllll", "cccccccc", "cxccccxc"])
    arm = H.LIMB(["gGGg", "gggg", "hhhh", "cCCc", "cccc", "xccx", "gGGg", "gggg", "hhhh", "gGGg", "llll", "klkl"]); leg = H.LIMB(["cCCc", "cccc", "cCCc", "xccx", "gggg", "hhhh", "gGGg", "gggg", "gGGg", "hhhh", "llll", "kkkk"])
    m = biped("guard", p, H.HEAD(front, side, ["gggggggg"] * 8), body, arm, leg, head_top=["gggGGggg"] * 8); m.name = "latverian_guard"
    m.box("head", (-5, 30, -5), (10, 1, 10), "G", p); m.box("head", (-1, 32, -4), (2, 2, 8), "c", p)
    for s in (-1, 1): m.box("body", (s * 6 - 2.5, 23, -3), (5, 2, 6), "G", p, rot=(0, 0, s * 7))
    m.box("waist", (-3, 6, -3), (6, 6, 1), "c", p); m.box("waist", (-3, 6, -3.1), (6, 1, 1), "y", p)
    b = m.bone("halberd", (-6, 12, 0), "rightHand"); w = Pal(hard="ab", a="#aab6c4", b="#d6e0ea", l="#4a3524", g="#5dffa0*")
    m.box(b, (-6.5, 11.5, -18), (1, 1, 30), "l", w); m.box(b, (-6.5, 9, -24), (1, 5, 7), "a", w); m.box(b, (-6.5, 6, -22), (1, 3, 5), "b", w); m.box(b, (-6.5, 14, -22), (1, 2, 3), "b", w); m.box(b, (-7, 11, -18), (2, 2, 2), "g", w)
    m.bake(); m.save("models/entity/latverian_guard.geo.json", "textures/entity/latverian_guard.png", [("geometry.doom.latverian_guard", None)])
    return m


def projectiles():
    """All thrown/fired objects share an atlas; each is its own geometry. Forward is -Z."""
    m = Pix("projectiles", (3, 3, .5)); m.bone("root", (0, 4, 0)); B = m.box
    R = lambda n: m.bone(n, (0, 4, 0), "root")
    p = Pal(hard="gaid", g="#5b6a78", r="#d23b2b", c="#2f7d49", f="#5dffa0*", F="#eafff2*", a="#a9b4c2", d="a-1.5", l="#7a4d2a", y="#d8b24a", o="#ff7a1f*", O="#ffd06a*", w="#fff6d0*", k="#ff5fb0*", K="#ffeaf6*", i="#6f7c8c", j="#8a5a3a")
    b, T = R("missile"), dict(tag="missile"); B(b, (-1, 3, -3), (2, 2, 6), "g", p, **T); B(b, (-1, 3, -4), (2, 2, 1), "r", p, **T); B(b, (-3, 3.5, 1), (6, 1, 2), "c", p, **T); B(b, (-.5, 1, 1), (1, 6, 2), "c", p, **T); B(b, (-1, 3, 3), (2, 2, 2), "f", p, **T)
    b, T = R("mjolnir"), dict(tag="mjolnir"); B(b, (-2.5, 0, -2.5), (5, 8, 5), "a", p, **T); B(b, (-2.5, -1, -2.5), (5, 1, 5), "d", p, inflate=.3, **T); B(b, (-2.5, 8, -2.5), (5, 1, 5), "d", p, inflate=.3, **T); B(b, (-.5, 3.5, 2.5), (1, 1, 7), "l", p, **T); B(b, (-.5, 3.5, 9.5), (1, 1, 1), "y", p, inflate=.2, **T)
    b, T = R("card"), dict(tag="card")
    for i in range(3): B(b, (-2 + i * 1.5, 2, -1.5 + i), (1, 4, 3), "kKk"[i], p, rot=(0, 0, 20 * (i - 1)), inflate=-.2, **T)
    b, T = R("fireball"), dict(tag="fireball"); B(b, (-2, 2, -3), (4, 4, 4), "w", p, **T); B(b, (-3, 1, -2), (6, 6, 5), "O", p, **T); B(b, (-2, 2, 3), (4, 4, 4), "o", p, **T); B(b, (-1, 3, 7), (2, 2, 3), "o", p, **T)
    b, T = R("debris"), dict(tag="debris"); B(b, (-3, 1, -3), (6, 6, 6), "i", p, rot=(20, 30, 10), **T); B(b, (-5, 3, -1), (10, 2, 2), "g", p, rot=(0, 25, 38), **T); B(b, (-1, -1, 1), (2, 9, 2), "j", p, rot=(28, 0, 14), **T)
    b, T = R("plasma"), dict(tag="plasma"); B(b, (-3, 1, -4), (6, 6, 8), "w", p, **T); B(b, (-4, 0, -3), (8, 8, 6), "O", p, **T); B(b, (-3, 1, 3), (6, 6, 4), "o", p, **T)
    b, T = R("ring"), dict(tag="ring")
    for o, s, c in (((-4, 3.5, -4), (8, 1, 1), "a"), ((-4, 3.5, 3), (8, 1, 1), "a"), ((-4, 3.5, -3), (1, 1, 6), "a"), ((3, 3.5, -3), (1, 1, 6), "a"), ((-5, 3.6, -1), (1, .8, 2), "r"), ((4, 3.6, -1), (1, .8, 2), "r")): B(b, o, s, c, p, **T)
    b = R("shield"); H.shield(m, None, (0, 4, 0), "shield", tag="shield", flat=True)
    m.bake(); m.save("models/entity/projectiles.geo.json", "textures/entity/projectiles.png", [(f"geometry.doom.p_{t}", t) for t in PROJ])


def throne():
    m = Big("throne", (5, 6, 2.5)); m.bone("root", (0, 0, 0))
    p = Pal(hard="sdyg", s="#6d7a82", d="#434d55", y="#e0b04a", g="#2f7d49", G="g1", e="#46ff8c*")
    c = lambda o, z, ch, **k: m.box("root", o, z, ch, p, **k)
    c((-9, 0, -7), (18, 2, 16), "d"); c((-7, 2, -5), (14, 5, 11), "s"); c((-6, 7, -4), (12, 1, 9), "g"); c((-7, 7, 4), (14, 21, 3), "s"); c((-5, 8, 3), (10, 17, 1), "g")
    for s in (-1, 1): c((s * 7 - 1.5, 7, -5), (3, 5, 10), "s"); c((s * 7 - 2, 12, -6), (4, 1, 11), "y"); c((s * 7 - 1.5, 7, 4), (3, 27, 4), "d"); c((s * 7 - 1, 34, 5), (2, 4, 2), "y"); c((s * 7 - .5, 13, -6.4), (1, 1, 1), "e")
    c((-3, 27, 4), (6, 7, 3), "s"); c((-2, 28, 3), (4, 4, 1), "y"); c((-1, 29, 2.6), (2, 2, 1), "e"); c((-1, 34, 4), (2, 6, 2), "y")
    m.bake(); m.save("models/entity/throne.geo.json", "textures/entity/throne.png", [("geometry.doom.throne", None)])


# ------------------------------------------------------------------ FX decals (64px pixel art, real see-through alpha, drawn unlit)
HUES = {"doom": ("#35ff7a", "#eafff0"), "amethyst": ("#b45cff", "#f6e6ff"), "heliodor": ("#ffa83a", "#fff2d0"),
        "danger": ("#ff3a2a", "#ffe0b8"), "force": ("#6fc6ff", "#f0fbff"), "incursion": ("#ff2a4a", "#ffd0c0")}
N = 64


def _ring_tex(kind, hue):
    c, k = rgb(HUES[hue][0]), rgb(HUES[hue][1]); y, x = np.mgrid[0:N, 0:N]
    X, Y = (x + .5) / N * 2 - 1, (y + .5) / N * 2 - 1; d, a = np.hypot(X, Y), np.arctan2(Y, X); img = np.zeros((N, N, 4), np.float32)
    def on(mask, col, al=1.): img[mask, :3] = col; img[mask, 3] = al
    turn = (a / (2 * math.pi) + 1) % 1
    if kind == "telegraph":     # solid rim, chevrons pointing inward, a light wash that never hides the floor
        on(d < .9, c, .16); on((d < .9) & (d > .84), c, .38)
        f = np.abs(((turn * 8) % 1) - .5); on((np.abs(d - .5 - f * .5) < .06) & (f < .3), c, .75)
        on((d > .9) & (d <= 1), c, .95); on((d > .93) & (d <= .97), k)
    elif kind == "sigil":
        on(d < .96, c, .1)
        for r0, r1 in ((.92, 1), (.68, .74), (.26, .32)): on((d > r0) & (d <= r1), c, .95)
        for i in range(12):
            r = np.random.default_rng(i + 40); am = i / 12 * 2 * math.pi - math.pi + .26; u, v = ((a - am + math.pi) % (2 * math.pi) - math.pi) / .2, (d - .83) / .08
            g = r.random((3, 3)) < .62; ii, jj = np.floor((u + 1) * 1.5).astype(int), np.floor((v + 1) * 1.5).astype(int); ok = (ii >= 0) & (ii < 3) & (jj >= 0) & (jj < 3)
            on(ok & g[np.clip(jj, 0, 2), np.clip(ii, 0, 2)], k)
        for i in range(7):
            a0, a1 = i * 2 * math.pi / 7, (i + 3) * 2 * math.pi / 7; p, q = np.array([math.cos(a0), math.sin(a0)]) * .7, np.array([math.cos(a1), math.sin(a1)]) * .7
            t = np.clip(((X - p[0]) * (q[0] - p[0]) + (Y - p[1]) * (q[1] - p[1])) / ((q - p) ** 2).sum(), 0, 1); on(np.hypot(X - p[0] - t * (q[0] - p[0]), Y - p[1] - t * (q[1] - p[1])) < .025, c, .9)
    elif kind == "vortex":
        s = (turn * 3 + d * 2.2) % 1; on(d < .9, c * .28, .82); on((d < .9) & (s < .5), c * .6, .9); on((d < .9) & (s < .25), c, .95); on((d < .9) & (s < .1), k); on(d < .16, k)
        on((d > .88) & (d <= 1), c); on((d > .91) & (d <= .96), k)
    elif kind == "dome":        # big pixels: faint glass, brighter seams and a few glints
        bx, by = x // 2, y // 2; on(np.ones_like(d, bool), c, .1); on(((bx + by) % 16 == 0) | ((bx - by) % 16 == 0), c, .22)
        g = np.random.default_rng(3).random((N, N)); on(g[by, bx] > .985, k, .5); on((x < 2) | (x >= N - 2) | (y < 2) | (y >= N - 2), c, .45)
    return img


def fx():
    """One atlas per hue: 2x2 tiles (telegraph, sigil / vortex, dome) plus beam strips."""
    for hue in HUES:
        at = np.zeros((N * 2 + 16, N * 2, 4), np.float32); r = np.random.default_rng(9); c, k = rgb(HUES[hue][0]), rgb(HUES[hue][1])
        for y in range(8):
            e = abs(y - 3.5) / 3.5; at[2 * N + y, :, :3] = k if e < .45 else mix(k, c, .6) if e < .8 else c; at[2 * N + y, :, 3] = 1 if e < .8 else .85
            x = 0
            while x < 2 * N:
                L, o = int(r.integers(4, 16)), r.random() < .45
                if o: at[2 * N + 8 + y, x:x + L] = (*(c * r.uniform(.7, 1)), .55)
                x += L
        for i, q in enumerate(("telegraph", "sigil", "vortex", "dome")): at[(i // 2) * N:(i // 2 + 1) * N, (i % 2) * N:(i % 2 + 1) * N] = _ring_tex(q, hue)
        p = os.path.join(RP, f"textures/entity/fx_{hue}.png"); os.makedirs(os.path.dirname(p), exist_ok=True); Image.fromarray((at * 255 + .5).astype(np.uint8), "RGBA").save(p, optimize=True)
    tile = lambda i: {"uv": [(i % 2) * N + .1, (i // 2) * N + .1], "uv_size": [N - .2, N - .2]}
    flat_ = lambda y, i, s=32: {"origin": [-s / 2, y, -s / 2], "size": [s, 0, s], "uv": {"up": tile(i), "down": tile(i)}}
    up = lambda z, i, s=32, cy=16: {"origin": [-s / 2, cy - s / 2, z], "size": [s, s, 0], "uv": {"north": tile(i), "south": tile(i)}}
    def geo(n, bones, b): return {"description": {"identifier": f"geometry.doom.fx_{n}", "texture_width": 2 * N, "texture_height": 2 * N + 16, "visible_bounds_width": b, "visible_bounds_height": b, "visible_bounds_offset": [0, 1, 0]}, "bones": bones}
    root = {"name": "root", "pivot": [0, 0, 0]}; dome = [root]
    for i in range(8):          # outward faces only: someone standing inside looks straight out
        dome.append({"name": f"w{i}", "parent": "root", "pivot": [0, 0, 0], "rotation": [0, i * 45, 0], "cubes": [{"origin": [-6.63, 0, -16], "size": [13.26, 14, 0], "uv": {"north": tile(3)}}, {"origin": [-6.63, 14, -16], "size": [13.26, 13, 0], "pivot": [0, 14, -16], "rotation": [-52, 0, 0], "uv": {"north": tile(3)}}]})
    dome.append({"name": "cap", "parent": "root", "pivot": [0, 22, 0], "cubes": [{"origin": [-6, 22.1, -6], "size": [12, 0, 12], "uv": {"up": tile(3)}}]})
    def side(half, v):          # crossed planes read from every angle and stay cheap
        u = {"uv": [0, 2 * N + v], "uv_size": [2 * N, 8]}; return [{"origin": [0, -half, -16], "size": [0, half * 2, 16], "pivot": [0, 0, 0], "rotation": [0, 0, a], "uv": {"east": u, "west": u}} for a in (0, 45, 90, 135)]
    beam = [root, {"name": "core", "parent": "root", "pivot": [0, 0, 0], "cubes": side(1.6, 0)}, {"name": "ring_a", "parent": "root", "pivot": [0, 0, 0], "cubes": side(3.4, 8)}]
    inc = [root, {"name": "ring_a", "parent": "root", "pivot": [0, 16, 0], "cubes": [up(0, 1, 64)]}, {"name": "ring_b", "parent": "root", "pivot": [0, 16, 0], "rotation": [90, 0, 0], "cubes": [up(0, 1, 52)]},
           {"name": "core", "parent": "root", "pivot": [0, 16, 0], "cubes": [up(0, 2, 30), {"origin": [0, 1, -15], "size": [0, 30, 30], "uv": {"east": tile(2), "west": tile(2)}}, flat_(16, 2, 30)]}]
    write_json(os.path.join(RP, "models/entity/fx.geo.json"), {"format_version": "1.12.0", "minecraft:geometry": [
        geo("telegraph", [root, {"name": "ring_a", "parent": "root", "pivot": [0, 0, 0], "cubes": [flat_(.6, 0)]}], 16), geo("sigil", [root, {"name": "ring_a", "parent": "root", "pivot": [0, 0, 0], "cubes": [flat_(.8, 1)]}, {"name": "ring_b", "parent": "root", "pivot": [0, 0, 0], "cubes": [flat_(1.2, 1, 20)]}], 12),
        geo("portal", [root, {"name": "ring_a", "parent": "root", "pivot": [0, 18, 0], "cubes": [up(0, 1, 44, 18)]}, {"name": "core", "parent": "root", "pivot": [0, 18, 0], "cubes": [up(.3, 2, 34, 18)]}], 6), geo("dome", dome, 8), geo("incursion", inc, 20), geo("beam", beam, 60)]})


if __name__ == "__main__":
    guard(); projectiles(); throne(); fx()
    import preview as pv
    E = lambda g, i, t, **k: pv.item(f"models/entity/{g}.geo.json", f"geometry.doom.{i}", f"textures/entity/{t}.png", **k)
    pv.render([dict(out="misc.png", w=1600, h=760, bg="#7ba4d6", dist=190, yaw=0, pitch=12, target=[0, 22, 0], items=[
        E("latverian_guard", "latverian_guard", "latverian_guard", pos=[80, 0, 0], yaw=20), E("throne", "throne", "throne", pos=[40, 0, 0], yaw=16),
        E("fx", "fx_portal", "fx_doom", pos=[-2, 0, 0], yaw=14), E("fx", "fx_dome", "fx_force", pos=[-42, 0, 0]), E("fx", "fx_sigil", "fx_amethyst", pos=[-84, 0, -20]), E("fx", "fx_telegraph", "fx_danger", pos=[60, 0, -60])]),
        dict(out="proj.png", w=1500, h=420, bg="#7ba4d6", dist=62, yaw=0, pitch=18, target=[0, 4, 0], items=[E("projectiles", f"p_{t}", "projectiles", pos=[(3 - i) * 13, 0, 0], yaw=40) for i, t in enumerate(PROJ)])])
