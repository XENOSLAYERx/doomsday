"""Pixel engine. Characters are drawn the way Minecraft skins are: one texel per model pixel, laid out as skin strips
(right side | front | left side | back), with hue-shifted five-tone shading. No noise, no photo detail.
"""
import colorsys, zlib
import numpy as np
from core import GLOW, Model


def _rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def tone(h, t):
    """Pixel-art ramp: shadows drift to blue and gain saturation, lights drift to yellow."""
    H, S, V = colorsys.rgb_to_hsv(*(_rgb(h) if isinstance(h, str) else h))
    if S < .06: H = .62 if t < 0 else .12
    aim = .68 if t < 0 else .14
    d = ((aim - H + .5) % 1) - .5
    H = (H + d * .035 * abs(t)) % 1
    S = min(1, max(0, S * (1 + .09 * -t) + (.02 * -t if t < 0 else 0)))
    V = min(1, V * (1 + .15 * t) + (.03 * t if t > 0 else 0))
    return np.array(colorsys.hsv_to_rgb(H, S, max(0, V)), np.float32)


class Pal:
    """pal(r="#8c1a28", q="r-2", g="#3dff86*") - letters are colours; "r-2" is a darker r; "*" glows. '.' is clear.
    `hard` letters keep strong plate shading, `flat` letters are drawn exactly as given."""
    def __init__(s, /, hard="", flat="", **k):
        s.c, s.hard, s.flat = {}, hard, flat
        for a, v in k.items():
            glow = v.endswith("*"); v = v.rstrip("*")
            if not v.startswith("#"):
                b, t = v[0], float(v[1:] or 0); base, t0, _ = s.c[b]; s.c[a] = (base, t0 + t, glow)
            else: s.c[a] = (v, 0., glow)


def grid(w, h, ch): return Grid([[ch] * w for _ in range(h)])


class Grid:
    def __init__(s, rows): s.r = [list(x) for x in rows]
    @property
    def w(s): return len(s.r[0])
    @property
    def h(s): return len(s.r)
    def rect(s, x0, y0, x1, y1, ch):
        for y in range(y0, y1):
            for x in range(x0, x1): s.r[y][x] = ch
        return s
    def rows(s, y0, y1, ch): return s.rect(0, y0, s.w, y1, ch)
    def put(s, x, y, *lines):
        """Paste text; a space leaves the pixel alone."""
        for j, l in enumerate(lines):
            for i, c in enumerate(l):
                if c != " ": s.r[y + j][x + i] = c
        return s
    def cut(s, x, y, w, h): return Grid([row[x:x + w] for row in s.r[y:y + h]])


def paint(g, pal, soft=1.):
    """Turn a grid into a painter with automatic skin-style shading."""
    if isinstance(g, (list, tuple)): g = Grid(g)
    def f(w, h, rng, face):
        assert (w, h) == (g.w, g.h), f"art is {g.w}x{g.h}, face {face} is {w}x{h}"
        img = np.zeros((h, w, 4), np.float32)
        for y in range(h):
            for x in range(w):
                ch = g.r[y][x]
                if ch == ".": continue
                base, t, glow = pal.c[ch]
                if glow: img[y, x] = (*tone(base, t), GLOW); continue
                if ch not in pal.flat:
                    k = 1.5 if ch in pal.hard else 1.
                    n = zlib.crc32(f"{x // 2}|{y}|{face}|{w}".encode()) % 100 / 100
                    s = (.45 if n > .8 else -.45 if n < .22 else 0) * soft
                    if h > 4: s += .55 * (1 - 2 * y / (h - 1)) * .7
                    if w > 3 and x in (0, w - 1): s -= .35
                    if ch in pal.hard:                                   # plates: bright top-left lip, dark bottom-right lip per patch
                        same = lambda xx, yy: 0 <= yy < h and 0 <= xx < w and g.r[yy][xx] == ch
                        if not same(x, y - 1): s += .8
                        if not same(x, y + 1): s -= .8
                    if t < .3 and max(_rgb(base)) > .88 and min(_rgb(base)) > .75: s *= .55   # whites stay clean
                    t = t + round(s * k * 2) / 2
                img[y, x] = (*tone(base, t), 1.)
        return img
    return f


def solid(ch, pal):
    return lambda w, h, rng, face: paint(grid(w, h, ch), pal)(w, h, rng, face)


def strip(g, d, w, pal, top=None, bottom=None):
    """Cut a skin strip (right d | front w | left d | back w) into per-face painters."""
    if isinstance(g, (list, tuple)): g = Grid(g)
    assert g.w == 2 * (d + w), (g.w, d, w)
    h = g.h
    out = {"east": paint(g.cut(0, 0, d, h), pal), "north": paint(g.cut(d, 0, w, h), pal), "west": paint(g.cut(d + w, 0, d, h), pal), "south": paint(g.cut(2 * d + w, 0, w, h), pal)}
    first = lambda row: max([c for c in dict.fromkeys(row) if c != "."] or ["."], key=row.count)  # ties go to the first colour, so builds repeat exactly
    out["up"] = paint(top, pal) if top else solid(first(g.r[0]), pal) if first(g.r[0]) != "." else None
    out["down"] = paint(bottom, pal) if bottom else solid(first(g.r[-1]), pal) if first(g.r[-1]) != "." else None
    return {k: v for k, v in out.items() if v}


class Pix(Model):
    def __init__(self, name, bounds=(4, 4, 1.3)): super().__init__(name, 1, bounds)

    def skin(self, bone, origin, size, g, pal, inflate=0, top=None, bottom=None, mirror=None, tag=None, rot=None, pivot=None):
        w, h, d = size; f = strip(g, d, w, pal, top, bottom)
        skip = [k for k in ("up", "down") if k not in f]
        return self.cube(bone, origin, size, None, inflate=inflate, faces=f, skip=skip, mirror_to=mirror, tag=tag, rot=rot, pivot=pivot)

    def box(self, bone, origin, size, ch, pal, **k):
        """A plain block; sizes are whole pixels so texels stay square."""
        if "mirror" in k: k["mirror_to"] = k.pop("mirror")
        return self.cube(bone, origin, size, solid(ch, pal), **k)


class Big(Pix):
    """Drawn at half size and doubled on export: giant mobs keep fat, readable pixels like vanilla's scaled mobs."""
    K = 2
    def geometry(self, identifier, tag=None):
        g = super().geometry(identifier, tag); k = self.K; up = lambda v: [round(x * k, 3) for x in v]
        for b in g["bones"]:
            b["pivot"] = up(b["pivot"])
            for c in b.get("cubes", []):
                for a in ("origin", "size", "pivot"):
                    if a in c: c[a] = up(c[a])
                if "inflate" in c: c["inflate"] = c["inflate"] * k
        return g


def plate(w, h, ch, line=None, rivet=None, every=0):
    """Armour panel: optional seam frame, rivets in the corners, horizontal seams."""
    g = grid(w, h, ch)
    if line:
        g.rect(0, h - 1, w, h, line)
        for y in range(every, h, every) if every else (): g.rect(0, y, w, y + 1, line)
    if rivet:
        for x, y in ((1, 1), (w - 2, 1)): g.r[y][x] = rivet
    return g


def rig(m, slim=False, wide=0):
    aw = 3 if slim else 4
    m.bone("root", (0, 0, 0)); m.bone("waist", (0, 12, 0), "root"); m.bone("body", (0, 12, 0), "waist"); m.bone("head", (0, 24, 0), "body")
    for side, s in (("right", -1), ("left", 1)):
        c = s * (4 + aw / 2 + wide)
        m.bone(side + "Arm", (s * (5 + wide), 22, 0), "body"); m.bone(side + "Fore", (c, 18, 0), side + "Arm"); m.bone(side + "Hand", (c, 13, 0), side + "Fore")
        m.bone(side + "Leg", (s * 2, 12, 0), "waist"); m.bone(side + "Shin", (s * 2, 6, 0), side + "Leg")
    return aw


def biped(name, pal, head, body, arm, leg, hat=None, jacket=None, sleeve=None, pants=None, slim=False, head_top=None, hat_top=None, left_arm=None, bounds=(4, 4, 1.3)):
    """The vanilla player: 8x8x8 head, 8x12x4 body, 4x12x4 limbs. Limbs are cut at elbow and knee so they can bend."""
    m = Pix("hero_" + name, bounds); aw = rig(m, slim)
    G = lambda g: g if isinstance(g, Grid) else Grid(g)
    m.skin("head", (-4, 24, -4), (8, 8, 8), G(head), pal, top=head_top)
    if hat: m.skin("head", (-4, 24, -4), (8, 8, 8), G(hat), pal, inflate=.5, top=hat_top)
    m.skin("body", (-4, 12, -2), (8, 12, 4), G(body), pal)
    if jacket: m.skin("body", (-4, 12, -2), (8, 12, 4), G(jacket), pal, inflate=.3)
    def limb(g, up, low, x, w, y, mirror, inf=0.):
        g = G(g)
        m.skin(up, (x, y + 6, -2), (w, 6, 4), g.cut(0, 0, g.w, 6), pal, inflate=inf, mirror=mirror and mirror[0])
        m.skin(low, (x, y, -2), (w, 6, 4), g.cut(0, 6, g.w, 6), pal, inflate=inf + .01, mirror=mirror and mirror[1])
    A, L = ("leftArm", "leftFore"), ("leftLeg", "leftShin")
    limb(arm, "rightArm", "rightFore", -4 - aw, aw, 12, None if left_arm else A)
    if left_arm: limb(left_arm, "leftArm", "leftFore", 4, aw, 12, None)
    if sleeve: limb(sleeve, "rightArm", "rightFore", -4 - aw, aw, 12, A, .28)
    limb(leg, "rightLeg", "rightShin", -4, 4, 0, L)
    if pants: limb(pants, "rightLeg", "rightShin", -4, 4, 0, L, .28)
    return m


def cape(m, pal, out, inn, w=10, segs=(6, 6, 6), y=24, z=2.4, edge=None, parent="body", hem=None):
    """Vanilla-style cape: one pixel thick, hinged in three so it can ripple."""
    prev, n = parent, sum(segs); g = grid(w, n, out)
    if edge: g.rect(0, 0, 1, n, edge).rect(w - 1, 0, w, n, edge).rows(n - 1, n, edge)
    for x in range(1, w - 1, 3): g.rect(x, 2, x + 1, n - 1, out.upper() if out.upper() in pal.c else out)
    if hem: hem(g)
    top = y
    for k, h in zip("abcd", segs):
        b = m.bone("cape_" + k, (0, top, z), prev); prev = b; i = y - top
        m.cube(b, (-w / 2, top - h, z), (w, h, 1), solid(inn, pal), faces={"south": paint(g.cut(0, i, w, h), pal), "north": solid(inn, pal), "east": solid(edge or out, pal), "west": solid(edge or out, pal)}); top -= h
