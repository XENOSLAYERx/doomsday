"""The Convergence: approaching worlds, the anchors that hold them apart, and the shardlings that fall out of them.

Everything here is an original design. A world is a stepped ball of boxes painted from one 3D pattern, so land runs on across every edge.
"""
import math, os
import numpy as np
from core import *
from paint import rgb
from pixel import *

WORLDS = ["verdant", "cinder", "glass", "hollow"]
R = 12                                                                   # model radius in pixels; the client scales it by doom:radius


def noise(p, seed, f):
    """Smooth 3D value noise, enough for coastlines."""
    q = p * f; i = np.floor(q).astype(int); t = q - i; t = t * t * (3 - 2 * t); out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                a = (i[..., 0] + dx) * 374761393 + (i[..., 1] + dy) * 668265263 + (i[..., 2] + dz) * 2147483647 + seed * 1274126177
                a = (a ^ (a >> 13)) * 1274126177 & 0xffffffff; h = ((a ^ (a >> 16)) & 0xffff) / 65535
                out = out + h * np.where(dx, t[..., 0], 1 - t[..., 0]) * np.where(dy, t[..., 1], 1 - t[..., 1]) * np.where(dz, t[..., 2], 1 - t[..., 2])
    return out


def surface(kind, n):
    """Colour and glow for unit directions n (h, w, 3)."""
    h, w, _ = n.shape; a, b, lat = noise(n + 3, 5 + kind, 2.1), noise(n + 3, 31 + kind, 4.7), np.abs(n[..., 1]); land = a * .7 + b * .3
    col, glow = np.zeros((h, w, 3), np.float32), np.zeros((h, w), bool)
    def on(m, c, t=0., g=False): col[m] = tone(c, t); glow[m] = g
    crack = np.abs(noise(n + 7, 77 + kind, 3.1) - .5)
    if kind == 0:      # a living world, teal seas and rust forests
        on(land < 9, "#1f7f8c"); on(land < .42, "#1f7f8c", -1.2); on(land > .52, "#b5653a"); on(land > .6, "#8f4a5a"); on(land > .68, "#e0b27a"); on(lat > .86, "#f2ead8")
    elif kind == 1:    # burnt through
        on(land < 9, "#2b2730"); on(land > .55, "#453b46"); on(land > .66, "#5d4f58"); on(crack < .055, "#ff7a2a", 0, True); on(crack < .022, "#ffe08a", 0, True)
    elif kind == 2:    # frozen and faceted
        on(land < 9, "#8fd0dc"); on(land < .44, "#5b7fc4"); on(land > .58, "#d9f1ee"); on(crack < .03, "#c9a4ff", 0, True); on(lat > .8, "#f4fbff")
    else:              # a dead shell with lights still on inside
        on(land < 9, "#8c7a4e"); on(land < .45, "#5e5140"); on(land > .6, "#b8a066"); on((b > .7) & (land < .6), "#fff0a8", 0, True); on(lat < .08, "#3a3230")
    return col, glow


def world(kind):
    m = Model("world_" + WORLDS[kind], 1, (64, 64, 0)); m.bone("root", (0, 0, 0)); m.bone("ball", (0, 0, 0), "root")
    def painter(o, s):
        def f(w, h, rng, face):
            u, v = np.meshgrid((np.arange(w) + .5) / w, (np.arange(h) + .5) / h); x0, y0, z0 = o; X, Y, Z = s; one = np.ones_like(u)
            p = {"north": (x0 + u * X, y0 + Y - v * Y, z0 * one), "south": (x0 + X - u * X, y0 + Y - v * Y, (z0 + Z) * one), "east": (x0 * one, y0 + Y - v * Y, z0 + Z - u * Z), "west": ((x0 + X) * one, y0 + Y - v * Y, z0 + u * Z),
                 "up": (x0 + u * X, (y0 + Y) * one, z0 + Z - v * Z), "down": (x0 + u * X, y0 * one, z0 + Z - v * Z)}[face]
            n = np.stack(p, -1); n = n / np.linalg.norm(n, axis=-1, keepdims=True); c, g = surface(kind, n)
            return np.dstack([c, np.where(g, GLOW, 1.)])
        return f
    for k in range(12):                                                  # twelve layers, three crossed boxes each: round, still blocks
        y = -R + k * 2; mid = abs(y + 1); r = math.sqrt((R + .4) ** 2 - mid ** 2); seen = set()
        for a in (.38, .71, .93):
            x, z = max(1, round(r * a)), max(1, round(r * math.sqrt(1 - a * a)))
            if (x, z) in seen: continue
            seen.add((x, z)); o, s = (-x, y, -z), (2 * x, 2, 2 * z); m.cube("ball", o, s, painter(o, s))
    m.bake(); m.save(f"models/entity/world_{WORLDS[kind]}.geo.json", f"textures/entity/world_{WORLDS[kind]}.png", [(f"geometry.doom.world_{WORLDS[kind]}", None)]); return m


def anchor():
    """A split obelisk with a caged light: the halves drift apart as it fails."""
    p = Pal(hard="sdb", s="#5a5f78", S="s1", d="s-1.4", b="#b98a4a", B="b1", g="#8ff0ff*", w="#ffffff*")
    m = Pix("anchor", (5, 7, 3)); m.bone("root", (0, 0, 0)); B = m.box
    B("root", (-12, 0, -12), (24, 3, 24), "d", p); B("root", (-10, 3, -10), (20, 3, 20), "s", p); B("root", (-8, 6, -8), (16, 2, 16), "b", p)
    for s, n in ((-1, "half_r"), (1, "half_l")):
        m.bone(n, (s * 5, 8, 0), "root")
        for y, w, h, c in ((8, 5, 14, "s"), (22, 4, 12, "d"), (34, 3, 14, "s"), (48, 2, 8, "b")): B(n, (3 if s > 0 else -3 - w, y, -w), (w, h, 2 * w), c, p)
        B(n, (3 if s > 0 else -4, 12, -6), (1, 30, 1), "g", p)
    m.bone("core", (0, 26, 0), "root"); B("core", (-2, 20, -2), (4, 12, 4), "g", p); B("core", (-1, 18, -1), (2, 16, 2), "w", p)
    m.bake(); m.save("models/entity/anchor.geo.json", "textures/entity/anchor.png", [("geometry.doom.anchor", None)]); return m


def shardling():
    """A crab of broken ground carrying a splinter of its own sky on its back."""
    p = Pal(hard="rq", r="#4a4456", R="r1", q="r-1.3", c="#7fe0d0*", C="#e8fffa*", m="#6d8f4e", M="m1", k="#17141f")
    m = Pix("shardling", (3, 2.5, .8)); m.bone("root", (0, 0, 0)); m.bone("body", (0, 7, 0), "root")
    face = ["RrrMMrrR", "rCrrrrCr", "rrkkkkrr", "qrkCCkrq"]; side = ["rRrr", "rrqr", "qrrr", "rqrq"]
    m.skin("body", (-4, 5, -4), (8, 4, 8), Grid([(s * 2) + f + (s * 2)[::-1] + (s * 2) for f, s in zip(face, side)]), p)
    m.box("body", (-3, 9, -3), (6, 1, 6), "m", p); m.box("body", (-1, 9, -1), (2, 7, 2), "c", p, rot=(14, 20, 10)); m.box("body", (-3, 9, 1), (2, 4, 2), "c", p, rot=(-12, 0, -18)); m.box("body", (2, 9, 0), (1, 5, 2), "C", p, rot=(6, 0, 20))
    for i, z in enumerate((-3, 0, 3)):
        for s, n in ((-1, "r"), (1, "l")): b = m.bone(f"leg_{n}{i}", (s * 4, 6, z), "body"); m.box(b, (4 if s > 0 else -8, 5, z - .5), (4, 1, 1), "q", p); m.box(b, (7 if s > 0 else -8, 0, z - .5), (1, 5, 1), "r", p)
    m.bake(); m.save("models/entity/shardling.geo.json", "textures/entity/shardling.png", [("geometry.doom.shardling", None)]); return m


def motion():
    A = lambda bones: {"loop": True, "bones": bones}; leg = {}
    for i in range(3):
        for s, n in ((-1, "r"), (1, "l")): leg[f"leg_{n}{i}"] = {"rotation": [0, f"math.sin(q.life_time * 900 + {(i * 2 + (s > 0)) * 180 + i * 40}) * 26 * math.min(q.modified_move_speed * 2, 1)", f"{s} * math.max(0, math.cos(q.life_time * 900 + {(i * 2 + (s > 0)) * 180 + i * 40})) * 16 * math.min(q.modified_move_speed * 2, 1)"]}
    write_json(os.path.join(RP, "animations/worlds.animation.json"), {"format_version": "1.8.0", "animations": {
        "animation.doom.world.turn": A({"root": {"scale": "math.max(q.property('doom:radius') / 0.77, 0.01)", "rotation": [f"8 + q.property('doom:kind') * 5", 0, "12 - q.property('doom:kind') * 7"]}, "ball": {"rotation": [0, "q.life_time * (3 + q.property('doom:kind'))", 0]}}),
        "animation.doom.anchor.stand": A({"half_r": {"position": ["-q.property('doom:charge') * 3", "q.property('doom:charge') * 5 + math.sin(q.life_time * 70)", 0]}, "half_l": {"position": ["q.property('doom:charge') * 3", "q.property('doom:charge') * 5 + math.sin(q.life_time * 70 + 90)", 0]},
            "core": {"rotation": [0, "q.life_time * (40 + 300 * q.property('doom:charge'))", 0], "scale": "0.7 + q.property('doom:charge') * 0.9 + math.sin(q.life_time * 200) * 0.06"}}),
        "animation.doom.shardling.move": A({"body": {"position": [0, "math.sin(q.life_time * 240) * 0.4 - q.property('doom:charged') * 2.5", 0], "rotation": ["-q.property('doom:charged') * 22", 0, 0]}, **leg})}})
    fog = lambda c, a, b: {"format_version": "1.16.100", "minecraft:fog_settings": {"description": {"identifier": "doom:" + c[0]}, "distance": {"air": {"fog_start": a, "fog_end": b, "fog_color": c[1], "render_distance_type": "render"}, "weather": {"fog_start": a * .8, "fog_end": b, "fog_color": c[1], "render_distance_type": "render"}}}}
    for c, a, b in ((("omen", "#5a2f5e"), .55, 1.), (("law_emerald", "#3fa36a"), .6, 1.), (("law_ember", "#c9683a"), .6, 1.), (("law_violet", "#7a58b8"), .6, 1.)): write_json(os.path.join(RP, f"fogs/{c[0]}.json"), fog(c, a, b))


def build(): return [world(i) for i in range(4)] + [anchor(), shardling()]


if __name__ == "__main__":
    for m in build(): print(m.name, m.tex_size, m.cube_count())
    import preview as pv
    E = lambda n, **k: pv.item(f"models/entity/{n}.geo.json", f"geometry.doom.{n}", f"textures/entity/{n}.png", **k)
    pv.render([dict(out="worlds.png", w=1500, h=420, bg="#1a2238", dist=95, yaw=0, pitch=10, target=[0, 0, 0], floor=False, items=[E("world_" + w, pos=[(1.5 - i) * 28, 0, 0], yaw=20) for i, w in enumerate(WORLDS)]),
        dict(out="anchors.png", w=1100, h=620, bg="#7ba4d6", dist=150, yaw=0, pitch=10, target=[0, 26, 0], items=[E("anchor", pos=[22, 0, 0], yaw=20), E("shardling", pos=[-26, 0, 0], yaw=28, scale=1.6)])])
