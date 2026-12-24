"""Guards, projectiles, throne and FX decals (telegraphs, portals, wards, sigils, incursion)."""
import math, os
from PIL import Image
from core import *
from paint import *
from heroes import person, _side, cape


def guard():
    grn, gun = "#2b4a35", "#454d52"

    def visor(w, h, rng, _):
        img = metal(gun, bands=1, wear=.1)(w, h, rng, _)
        put(img, .1, .38, .9, .5, "#0b0f0d"); put(img, .16, .41, .84, .47, "#5dffa0", a=GLOW)
        for i in range(4):
            put(img, .3 + i * .11, .66, .34 + i * .11, .9, "#15191b")
        return img
    pl = metal(gun, bands=1, wear=.1)
    m = person("guard", metal(gun, bands=1, rivets=3), cloth(grn, folds=2, deep=.2), metal(gun, bands=2), leather("#23201c"), cloth(grn, folds=2, deep=.25), leather("#23201c"),
               visor, gun, gun, side_head=pl, back_head=pl, top_head=pl, belt=leather("#3a2a1c"), waist=cloth(grn, folds=2, deep=.2))
    m.name = "latverian_guard"
    m.cube("head", (-4.4, 31, -4.5), (8.8, 1.6, 9), metal("#5a646a", rivets=4))
    m.cube("head", (-.6, 32, -4.6), (1.2, 2.2, 9.4), metal("#2f6b46"))
    for s in (-1, 1):
        m.cube("body", (s * 5.6 - 2.1, 21.8, -2.8), (4.2, 2.2, 5.8), metal("#5a646a", rivets=3), rot=(0, 0, s * -8))
    m.cube("waist", (-3.2, 5.6, -2.8), (6.4, 6.4, .5), cloth(grn, folds=2, trim="#b8923f", hem="#b8923f"))
    b = m.bone("halberd", (-6.2, 11.2, 0), "rightHand")
    m.cube(b, (-6.7, 10.8, -18), (.9, .9, 32), leather("#30261d", False))
    m.cube(b, (-6.6, 9.6, -24), (.7, 3.4, 6.4), metal("#aab3b8"))
    m.cube(b, (-6.6, 6.2, -19.6), (.7, 4.6, 4), metal("#8b949a"))
    m.cube(b, (-7.0, 10.4, -18.6), (1.5, 1.7, 1.7), glow("#3dff7a", "#e6ffe9"))
    m.bake()
    m.save("models/entity/latverian_guard.geo.json", "textures/entity/latverian_guard.png", [("geometry.doom.latverian_guard", None)])
    return m


def projectiles():
    """All thrown/fired objects share an atlas; each is its own geometry. Forward is -Z."""
    m = Model("projectiles", density=4, bounds=(3, 3, .5))
    R = lambda n: m.bone(n, (0, 4, 0), "root")
    m.bone("root", (0, 4, 0))
    T = lambda t: dict(tag=t)
    b = R("missile")
    m.cube(b, (-.8, 3.2, -3), (1.6, 1.6, 6), metal("#7c868c", bands=2), **T("missile"))
    m.cube(b, (-.5, 3.5, -4.2), (1, 1, 1.4), metal("#2f6b46"), **T("missile"))
    m.cube(b, (-2, 3.8, 1.4), (4, .4, 1.8), metal("#4a5256"), **T("missile"))
    m.cube(b, (-.2, 2, 1.4), (.4, 4, 1.8), metal("#4a5256"), **T("missile"))
    m.cube(b, (-.6, 3.4, 3), (1.2, 1.2, 1.4), glow("#3dff7a"), **T("missile"))
    b = R("mjolnir")
    m.cube(b, (-2.2, .6, -2.4), (4.4, 6.8, 4.4), metal("#9da5ad", rivets=2, bands=1), **T("mjolnir"))
    m.cube(b, (-2.5, 1.2, -2.7), (5, 1.1, 5), metal("#7b838c"), **T("mjolnir"))
    m.cube(b, (-2.5, 5.7, -2.7), (5, 1.1, 5), metal("#7b838c"), **T("mjolnir"))
    m.cube(b, (-.5, 3.5, 1.8), (1.1, 1.1, 7), leather("#5b4027"), **T("mjolnir"))
    b = R("card")
    for i in range(3):
        m.cube(b, (-1.6 + i * 1.3, 2.4, -1 + i * .8), (.2, 3.2, 2.2), glow("#ff4fa0", "#ffe3f2"), rot=(0, 0, 20 * (i - 1)), **T("card"))
    b = R("fireball")
    m.cube(b, (-2.5, 1.5, -2.5), (5, 5, 5), glow("#ff7a1f", "#fff0b8"), **T("fireball"))
    m.cube(b, (-1.8, 2.2, 1), (3.6, 3.6, 5), glow("#e2380f", "#ffb03a"), rot=(0, 0, 45), **T("fireball"))
    b = R("debris")
    m.cube(b, (-3, 1, -3), (6, 6, 6), metal("#6b727a", wear=.8, bands=1, panels=1), rot=(20, 30, 10), **T("debris"))
    m.cube(b, (-5, 3, -1), (10, 1.4, 2), metal("#4c5359", wear=.8), rot=(0, 25, 38), **T("debris"))
    m.cube(b, (-1, -1, 1), (1.6, 9, 1.6), metal("#8a5a3a", wear=.8), rot=(28, 0, 14), **T("debris"))
    b = R("plasma")
    m.cube(b, (-3, 1, -4), (6, 6, 8), glow("#ff9d3d", "#fff6de"), **T("plasma"))
    m.cube(b, (-4, 0, -2), (8, 8, 3), glow("#ff6a1f", "#ffd08a"), rot=(0, 0, 45), **T("plasma"))
    from heroes import shield as _  # shield disc geometry is rebuilt flat for flight
    b = R("shield")

    def rings(w, h, rng, face):
        y, x = np.mgrid[0:h, 0:w]
        X, Y = (x + .5) / w - .5, (y + .5) / h - .5
        d = np.sqrt(X ** 2 + Y ** 2) * 2
        img = base(w, h, "#a3222c", rng, .02, (1.1, .95))
        img[(d < .78) & (d > .6), :3] = rgb("#c9ced3")
        img[d < .42, :3] = rgb("#274c8e")
        a = np.arctan2(X, -Y)
        img[d < .36 * (.55 + .45 * np.abs(np.cos(a * 2.5)) ** 3), :3] = rgb("#eef1f4")
        img[d > 1] = 0
        return img
    blank = lambda w, h, r, f: np.zeros((h, w, 4), np.float32)
    m.cube(b, (-6.2, 4, -6.2), (12.4, .5, 12.4), blank, faces={"up": rings, "down": rings}, skip=("north", "south", "east", "west"), **T("shield"))
    m.bake()
    m.save("models/entity/projectiles.geo.json", "textures/entity/projectiles.png", [(f"geometry.doom.p_{t}", t) for t in PROJ])


PROJ = ["missile", "mjolnir", "shield", "card", "fireball", "debris", "plasma"]


def throne():
    m = Model("throne", density=2, bounds=(5, 6, 2.5))
    st = metal("#5a605f", bands=2, wear=.3, seam=.08, streak=.03)
    dk = metal("#3a403f", bands=1, wear=.3, seam=.08)
    gd = metal("#b8923f", rivets=3)
    m.bone("root", (0, 0, 0))
    c = lambda *a, **k: m.cube("root", *a, **k)
    c((-18, 0, -14), (36, 5, 32), dk)
    c((-14, 5, -9), (28, 9, 22), st)
    c((-11, 14, -8), (22, 2, 18), cloth("#24472f", folds=3, grid=4, trim="#b8923f", hem="#b8923f"))
    c((-14, 14, 8), (28, 42, 6), st)
    c((-10, 17, 7), (20, 34, 1.5), cloth("#24472f", folds=3, grid=4, trim="#b8923f"))
    for s in (-1, 1):
        c((s * 14 - 3, 14, -10), (6, 11, 20), st)
        c((s * 14 - 3.5, 25, -11.5), (7, 3, 22), gd)
        c((s * 14 - 2.5, 14, 8), (5, 54, 7), dk)
        c((s * 14 - 2, 68, 9), (4, 9, 5), gd)
        c((s * 14 - 1.2, 26.5, -12.4), (2.4, 2.4, 1.2), glow("#3dff7a"))
        c((s * 8 - 3, 56, 9), (6, 9, 4), st, rot=(0, 0, s * 18))
    c((-7, 54, 7.5), (14, 15, 6), st)
    c((-4.5, 57, 6.8), (9, 9, 1.4), disc("#b8923f", "#24472f", "#3dff7a"), density=3)
    c((-2, 68, 8.5), (4, 13, 4), gd)
    m.bake()
    m.save("models/entity/throne.geo.json", "textures/entity/throne.png", [("geometry.doom.throne", None)])


# ------------------------------------------------------------------ FX decals
HUES = {"doom": ("#35ff7a", "#eafff0"), "amethyst": ("#b45cff", "#f6e6ff"), "heliodor": ("#ffa83a", "#fff2d0"),
        "danger": ("#ff3a2a", "#ffe0b8"), "force": ("#6fc6ff", "#f0fbff"), "incursion": ("#ff2a4a", "#ffd0c0")}


def _ring_tex(kind, hue, N=128):
    c, k = rgb(HUES[hue][0]), rgb(HUES[hue][1])
    y, x = np.mgrid[0:N, 0:N]
    X, Y = (x + .5) / N * 2 - 1, (y + .5) / N * 2 - 1
    d, a = np.sqrt(X ** 2 + Y ** 2), np.arctan2(Y, X)
    img = np.zeros((N, N, 4), np.float32)

    def on(mask, col):
        img[mask, :3], img[mask, 3] = col, GLOW
    chk = (x + y) % 2 == 0
    if kind == "telegraph":     # readable at any quality: bold rim, spokes, sparse fill
        on((d < .9) & ((x + 2 * y) % 5 == 0), c * .75)
        on((np.abs(((a / math.pi * 8) % 1) - .5) < .05) & (d > .3) & (d < .9), c)
        on((d > .9) & (d <= 1), c)
        on((d > .93) & (d <= .97), k)
    elif kind == "sigil":
        for r0, r1 in ((.94, 1), (.7, .73), (.3, .33)):
            on((d > r0) & (d <= r1), c)
        for i in range(12):     # glyph ring
            r = np.random.default_rng(i + 40)
            am = i / 12 * 2 * math.pi - math.pi + .26
            u, v = (a - am + math.pi) % (2 * math.pi) - math.pi, (d - .835) / .08
            u = u / .17
            for _ in range(3):
                p, q = r.uniform(-.8, .8, 2), r.uniform(-.8, .8, 2)
                den = max(1e-3, ((q - p) ** 2).sum())
                t = np.clip(((u - p[0]) * (q[0] - p[0]) + (v - p[1]) * (q[1] - p[1])) / den, 0, 1)
                on((np.hypot(u - p[0] - t * (q[0] - p[0]), v - p[1] - t * (q[1] - p[1])) < .17), k)
        for i in range(7):      # heptagram
            a0, a1 = i * 2 * math.pi / 7, (i + 3) * 2 * math.pi / 7
            p, q = np.array([math.cos(a0), math.sin(a0)]) * .71, np.array([math.cos(a1), math.sin(a1)]) * .71
            t = np.clip(((X - p[0]) * (q[0] - p[0]) + (Y - p[1]) * (q[1] - p[1])) / ((q - p) ** 2).sum(), 0, 1)
            on(np.hypot(X - p[0] - t * (q[0] - p[0]), Y - p[1] - t * (q[1] - p[1])) < .014, c)
    elif kind == "vortex":      # portal interior
        s = (a / (2 * math.pi) * 3 + d * 2.6) % 1
        on((d < .92) & (s < .34), c * .55)
        on((d < .92) & (s < .2) & chk, c)
        on((d < .92) & (s < .07), k)
        on((d > .92) & (d <= 1), k)
    elif kind == "dome":        # hex lattice
        R = 13.0                # hexagon radius in pixels
        hq, hr = (math.sqrt(3) / 3 * x - y / 3) / R, (2 / 3 * y) / R
        hs = -hq - hr
        rq, rr, rs = np.round(hq), np.round(hr), np.round(hs)
        dq, dr, ds = np.abs(rq - hq), np.abs(rr - hr), np.abs(rs - hs)
        rq = np.where((dq > dr) & (dq > ds), -rr - rs, rq)
        rr = np.where((dr >= dq) & (dr > ds), -rq - rs, rr)
        lx, ly = x - R * math.sqrt(3) * (rq + rr / 2), y - R * 1.5 * rr
        e = np.max([np.abs(lx * math.cos(t) + ly * math.sin(t)) for t in (0, math.pi / 3, 2 * math.pi / 3)], 0) / (R * math.sqrt(3) / 2)
        on(e > .9, c)
        cell = (np.sin(rq * 12.9 + rr * 78.2) * 43758.5) % 1
        on((e < .55) & (cell < .16) & chk, c * .8)
        on((x < 2) | (x >= N - 2) | (y < 2) | (y >= N - 2), c)
    return img


def fx():
    """One atlas per hue: 2x2 tiles (telegraph, sigil / vortex, dome)."""
    N = 128
    for hue in HUES:
        at = np.zeros((N * 2 + 32, N * 2, 4), np.float32)
        r = np.random.default_rng(9)            # beam strips: solid core, then a streaked outer sleeve
        c, k = rgb(HUES[hue][0]), rgb(HUES[hue][1])
        t = np.abs(np.linspace(-1, 1, 16)).reshape(16, 1, 1)
        at[2 * N:2 * N + 16, :, :3], at[2 * N:2 * N + 16, :, 3] = mix(k, c, np.clip(t * 1.1, 0, 1)), GLOW
        for y in range(16):
            x = 0
            while x < 2 * N:
                L, on_ = r.integers(6, 30), r.random() < .42
                if on_:
                    at[2 * N + 16 + y, x:x + L] = (*(c * r.uniform(.6, 1)), GLOW)
                x += L
        for i, k in enumerate(("telegraph", "sigil", "vortex", "dome")):
            at[(i // 2) * N:(i // 2 + 1) * N, (i % 2) * N:(i % 2 + 1) * N] = _ring_tex(k, hue, N)
        p = os.path.join(RP, f"textures/entity/fx_{hue}.png")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        Image.fromarray((at * 255 + .5).astype(np.uint8), "RGBA").save(p, optimize=True)
    tile = lambda i: {"uv": [(i % 2) * N + .25, (i // 2) * N + .25], "uv_size": [N - .5, N - .5]}
    flat_ = lambda y, i, s=32: {"origin": [-s / 2, y, -s / 2], "size": [s, 0, s], "uv": {"up": tile(i), "down": tile(i)}}
    up = lambda z, i, s=32, cy=16: {"origin": [-s / 2, cy - s / 2, z], "size": [s, s, 0], "uv": {"north": tile(i), "south": tile(i)}}

    def geo(n, bones, b):
        return {"description": {"identifier": f"geometry.doom.fx_{n}", "texture_width": 2 * N, "texture_height": 2 * N + 32, "visible_bounds_width": b, "visible_bounds_height": b, "visible_bounds_offset": [0, 1, 0]}, "bones": bones}
    root = {"name": "root", "pivot": [0, 0, 0]}
    dome = [root]
    for i in range(8):
        dome.append({"name": f"w{i}", "parent": "root", "pivot": [0, 0, 0], "rotation": [0, i * 45, 0], "cubes": [
            {"origin": [-6.63, 0, -16], "size": [13.26, 14, 0], "uv": {"north": tile(3), "south": tile(3)}},
            {"origin": [-6.63, 14, -16], "size": [13.26, 13, 0], "pivot": [0, 14, -16], "rotation": [-52, 0, 0], "uv": {"north": tile(3), "south": tile(3)}}]})
    dome.append({"name": "cap", "parent": "root", "pivot": [0, 22, 0], "cubes": [{"origin": [-6, 22.1, -6], "size": [12, 0, 12], "uv": {"up": tile(3), "down": tile(3)}}]})
    def side(half, v):      # crossed planes read from every angle and stay cheap
        out = []
        for a in (0, 45, 90, 135):
            u = {"uv": [0, 2 * N + v], "uv_size": [2 * N, 16]}
            out.append({"origin": [0, -half, -16], "size": [0, half * 2, 16], "pivot": [0, 0, 0], "rotation": [0, 0, a], "uv": {"east": u, "west": u}})
        return out
    beam = [root, {"name": "core", "parent": "root", "pivot": [0, 0, 0], "cubes": side(1.6, 0)}, {"name": "ring_a", "parent": "root", "pivot": [0, 0, 0], "cubes": side(3.4, 16)}]
    inc = [root, {"name": "ring_a", "parent": "root", "pivot": [0, 16, 0], "cubes": [up(0, 1, 64)]}, {"name": "ring_b", "parent": "root", "pivot": [0, 16, 0], "rotation": [90, 0, 0], "cubes": [up(0, 1, 52)]},
           {"name": "core", "parent": "root", "pivot": [0, 16, 0], "cubes": [up(0, 2, 30), {"origin": [0, 1, -15], "size": [0, 30, 30], "uv": {"east": tile(2), "west": tile(2)}}, flat_(16, 2, 30)]}]
    write_json(os.path.join(RP, "models/entity/fx.geo.json"), {"format_version": "1.12.0", "minecraft:geometry": [
        geo("telegraph", [root, {"name": "ring_a", "parent": "root", "pivot": [0, 0, 0], "cubes": [flat_(.6, 0)]}], 16),
        geo("sigil", [root, {"name": "ring_a", "parent": "root", "pivot": [0, 0, 0], "cubes": [flat_(.8, 1)]}, {"name": "ring_b", "parent": "root", "pivot": [0, 0, 0], "cubes": [flat_(1.2, 1, 20)]}], 12),
        geo("portal", [root, {"name": "ring_a", "parent": "root", "pivot": [0, 18, 0], "cubes": [up(0, 1, 40, 18)]}, {"name": "core", "parent": "root", "pivot": [0, 18, 0], "cubes": [up(.3, 2, 30, 18)]}], 6),
        geo("dome", dome, 8), geo("incursion", inc, 20), geo("beam", beam, 60)]})


if __name__ == "__main__":
    guard(); projectiles(); throne(); fx()
    import preview as pv
    E = lambda g, i, t, **k: pv.item(f"models/entity/{g}.geo.json", f"geometry.doom.{i}", f"textures/entity/{t}.png", **k)
    pv.render([dict(out="misc.png", w=1600, h=760, dist=190, yaw=0, pitch=12, target=[0, 22, 0], items=[
        E("latverian_guard", "latverian_guard", "latverian_guard", pos=[80, 0, 0], yaw=20), E("throne", "throne", "throne", pos=[40, 0, 0], yaw=16),
        E("fx", "fx_portal", "fx_doom", pos=[-2, 0, 0], yaw=14), E("fx", "fx_dome", "fx_force", pos=[-42, 0, 0]), E("fx", "fx_sigil", "fx_amethyst", pos=[-84, 0, -20]), E("fx", "fx_telegraph", "fx_danger", pos=[60, 0, -60])]),
        dict(out="proj.png", w=1500, h=420, dist=62, yaw=0, pitch=18, target=[0, 4, 0], items=[E("projectiles", f"p_{t}", "projectiles", pos=[(3 - i) * 13, 0, 0], yaw=40) for i, t in enumerate(PROJ)])])
