"""Painters: small procedural materials with intentional shading."""
import math
import numpy as np
from core import GLOW


def rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def mix(a, b, t):
    return a + (b - a) * t


def base(w, h, color, rng, noise=.05, grad=(1.06, .9), a=1.0):
    img = np.ones((h, w, 4), np.float32)
    n = rng.normal(0, noise, (h, w, 1)).clip(-2 * noise, 2 * noise)
    g = np.linspace(grad[0], grad[1], h).reshape(h, 1, 1)
    img[..., :3] = (rgb(color) if isinstance(color, str) else color) * g * (1 + n)
    img[..., 3] = a
    return img


def edges(img, hi=.22, lo=.3, t=1):
    h, w = img.shape[:2]
    if h > 3 * t and w > 3 * t:
        img[:t, :, :3] = mix(img[:t, :, :3], 1.0, hi)
        img[-t:, :, :3] *= 1 - lo
        img[:, :t, :3] = mix(img[:, :t, :3], 1.0, hi * .5)
        img[:, -t:, :3] *= 1 - lo * .7
    return img


def put(img, x0, y0, x1, y1, color, a=1.0, k=1.0):
    """Fill a rect given in 0..1 coordinates."""
    h, w = img.shape[:2]
    X0, X1 = int(round(x0 * w)), max(int(round(x0 * w)) + 1, int(round(x1 * w)))
    Y0, Y1 = int(round(y0 * h)), max(int(round(y0 * h)) + 1, int(round(y1 * h)))
    c = rgb(color) if isinstance(color, str) else np.asarray(color, np.float32)
    s = img[Y0:Y1, X0:X1]
    s[..., :3] = mix(s[..., :3], c, k)
    s[..., 3] = a
    return img


def metal(color="#9aa3a8", rivets=0, panels=0, bands=0, wear=.12, edge=.3, streak=.06, glow=None, seam=.2, jitter=0):
    """Brushed plate: vertical sheen, panel seams, rivets, chipped wear."""
    def f(w, h, rng, face):
        img = base(w, h, color, rng, .035, (1.12, .82))
        x = np.linspace(0, 1, w)
        img[..., :3] *= (1 + .16 * np.exp(-((x - .3) / .14) ** 2) - .08 * np.exp(-((x - .75) / .2) ** 2)).reshape(1, w, 1)
        img[..., :3] *= 1 + rng.normal(0, streak, (h, 1, 1)).clip(-.1, .1)
        for i in range(1, panels + 1):
            c = int(w * i / (panels + 1) + jitter * rng.integers(-w // 9 - 1, w // 9 + 2))
            img[:, c:c + 1, :3] *= .55
            if c + 1 < w:
                img[:, c + 1:c + 2, :3] = mix(img[:, c + 1:c + 2, :3], 1, seam)
        for i in range(1, bands + 1):
            r = int(h * i / (bands + 1) + jitter * rng.integers(-h // 9 - 1, h // 9 + 2))
            img[r:r + 1, :, :3] *= .5
            if r + 1 < h:
                img[r + 1:r + 2, :, :3] = mix(img[r + 1:r + 2, :, :3], 1, seam)
        m = rng.random((h, w)) < wear * .05
        img[m, :3] = mix(img[m, :3], 1, .22)
        for _ in range(int(w * h * wear / 90)):  # short horizontal scuffs read better than speckle
            sx, sy, sl = rng.integers(0, w), rng.integers(0, h), rng.integers(2, 5)
            img[sy, sx:sx + sl, :3] *= .84
        edges(img, edge, .38)
        if rivets and w > 6 and h > 6:
            for i in range(rivets):
                for yy in (2, h - 3):
                    xx = int(2 + (w - 5) * (i / max(1, rivets - 1)))
                    img[yy, xx, :3] = mix(img[yy, xx, :3], 1, .5)
                    if yy + 1 < h:
                        img[yy + 1, xx, :3] *= .55
        if glow:
            r = h // 2
            img[r:r + max(1, h // 14), w // 5:w - w // 5, :3] = rgb(glow)
            img[r:r + max(1, h // 14), w // 5:w - w // 5, 3] = GLOW
        return img
    return f


def cloth(color="#1f3d2a", folds=5, hem=None, grid=0, deep=.35, trim=None, inner=None):
    """Heavy fabric: soft fold shading, optional woven grid, hem and trims."""
    def f(w, h, rng, face):
        c = inner if inner and face == "north" else color
        img = base(w, h, c, rng, .045, (1.08, .8))
        x = np.arange(w) / max(1, w)
        ph = rng.random() * 6
        s = np.zeros(w)
        for k in range(2):
            s += np.sin(x * math.pi * 2 * folds * (1 + .37 * k) + ph + k)
        y = np.linspace(.35, 1, h).reshape(h, 1)
        img[..., :3] *= (1 + deep * .5 * (s / 2).reshape(1, w) * y)[..., None]
        if grid:
            img[::grid, :, :3] *= .74
            img[:, ::grid, :3] *= .74
            if grid > 2:
                img[1::grid, 1::grid, :3] = mix(img[1::grid, 1::grid, :3], 1, .08)
        if trim:
            t = max(1, w // 14)
            img[:, :t, :3] = rgb(trim)
            img[:, -t:, :3] = rgb(trim) * .8
        if hem:
            t = max(1, h // 12)
            img[-t:, :, :3] = rgb(hem) * (.9 + .15 * rng.random((t, w, 1)))
        return edges(img, .06, .2)
    return f


def tatter(p, depth=.35, teeth=5):
    """Cut a ragged transparent hem into another painter."""
    def f(w, h, rng, face):
        img = p(w, h, rng, face)
        if face == "down":
            return img * 0
        if face == "up":
            return img
        r2 = np.random.default_rng(teeth * 977 + w)
        cut = np.interp(np.arange(w), np.linspace(0, w - 1, teeth * 2 + 1),
                        [r2.uniform(.55, 1) if i % 2 else r2.uniform(0, .4) for i in range(teeth * 2 + 1)])
        for i in range(w):
            k = int(h * (1 - depth * cut[i]))
            img[k:, i] = 0
        return img
    return f


def leather(color="#4a3220", stitch=True):
    def f(w, h, rng, face):
        img = base(w, h, color, rng, .07, (1.1, .85))
        if stitch and h > 4:
            img[1, ::3, :3] = mix(img[1, ::3, :3], 1, .3)
            img[-2, ::3, :3] = mix(img[-2, ::3, :3], 1, .25)
        return edges(img, .12, .3)
    return f


def glow(color="#4dff88", core="#e8ffe8", a=GLOW):
    def f(w, h, rng, face):
        y, x = np.mgrid[0:h, 0:w]
        d = np.sqrt(((x + .5) / w - .5) ** 2 + ((y + .5) / h - .5) ** 2) * 1.8
        img = np.ones((h, w, 4), np.float32)
        img[..., :3] = mix(rgb(core), rgb(color), np.clip(d, 0, 1)[..., None])
        img[..., 3] = a
        return img
    return f


def flat(color, noise=.05, grad=(1.05, .92), edge=.08):
    return lambda w, h, rng, face: edges(base(w, h, color, rng, noise, grad), edge, edge * 1.6)


def rock(color="#b5652d", crack="#5e2e12", scale=5):
    """Voronoi-cell stone plates (for a rocky hide)."""
    def f(w, h, rng, face):
        n = max(2, w * h // (scale * scale))
        px, py = rng.random(n) * w, rng.random(n) * h
        y, x = np.mgrid[0:h, 0:w]
        d = np.sqrt((x[..., None] - px) ** 2 + (y[..., None] - py) ** 2)
        o = np.sort(d, -1)
        who = np.argmin(d, -1)
        img = base(w, h, color, rng, .05, (1.1, .85))
        img[..., :3] *= (rng.uniform(.82, 1.18, n)[who])[..., None]
        k = np.clip((o[..., 1] - o[..., 0]) / 1.1, 0, 1)[..., None] if n > 1 else 1
        img[..., :3] = mix(rgb(crack), img[..., :3], k)
        return img
    return f


def compose(p, *fns):
    """Run a painter then drawing callbacks `fn(img, face, rng)`."""
    def f(w, h, rng, face):
        img = p(w, h, rng, face)
        for fn in fns:
            fn(img, face, rng)
        return img
    return f


def face(skin="#e0b090", hair="#6b4a2c", eyes="#3a6ea5", brow=None, beard=None, stubble=False, mask=None,
         mouth="#9c5a48", eye_white="#f0efe8", glow_eyes=None, hairline=.2, sideburn=.12):
    """Front-of-head painter in 0..1 space; stylised, not a likeness of any person."""
    brow = brow or hair

    def f(w, h, rng, _):
        img = base(w, h, skin, rng, .025, (1.05, .93))
        put(img, 0, 0, 1, hairline, hair)
        put(img, 0, 0, sideburn, .55, hair)
        put(img, 1 - sideburn, 0, 1, .55, hair)
        img[..., :3] *= 1 + rng.normal(0, .03, img.shape[:2])[..., None]
        if beard:
            put(img, .1, .66, .9, 1, beard, k=.92)
            put(img, .24, .62, .76, .7, beard, k=.85)
        if stubble:
            put(img, .12, .7, .88, 1, hair, k=.22)
        if mask:
            put(img, 0, 0, 1, .62, mask)
        for x0, x1, inner in ((.16, .4, 1), (.6, .84, -1)):
            if glow_eyes:
                put(img, x0, .42, x1, .54, glow_eyes, a=GLOW)
            else:
                put(img, x0, .44, x1, .55, eye_white)
                cx = x0 + .1 if inner == 1 else x0 + .04
                put(img, cx, .44, cx + .1, .55, eyes)
            put(img, x0 - .02, .37, x1 + .02, .42, brow, k=.9)
        put(img, .46, .55, .54, .66, mix(rgb(skin), 0, .16), k=.8)
        put(img, .34, .77, .66, .81, mouth)
        return img
    return f


def poly(img, pts, color, a=1.0, k=1.0):
    """Fill a polygon given in 0..1 coordinates (crisp pixels)."""
    from PIL import Image, ImageDraw
    h, w = img.shape[:2]
    m = Image.new("L", (w, h))
    ImageDraw.Draw(m).polygon([(x * w - .5, y * h - .5) for x, y in pts], fill=255)
    s = np.asarray(m) > 0
    c = rgb(color) if isinstance(color, str) else color
    img[s, :3] = mix(img[s, :3], c, k)
    img[s, 3] = a
    return img


def line(img, x0, y0, x1, y1, color, a=1.0, k=1.0, t=1):
    from PIL import Image, ImageDraw
    h, w = img.shape[:2]
    m = Image.new("L", (w, h))
    ImageDraw.Draw(m).line([(x0 * w, y0 * h), (x1 * w, y1 * h)], fill=255, width=t)
    s = np.asarray(m) > 0
    img[s, :3] = mix(img[s, :3], rgb(color), k)
    img[s, 3] = a
    return img


def doom_mask(w, h, rng, _face):
    img = metal("#98a1a6", wear=.15, edge=.35)(w, h, rng, _face)
    for x in (0, 1):  # both halves are symmetric; X flips a coordinate
        X = (lambda v: v) if x == 0 else (lambda v: 1 - v)
        poly(img, [(X(.06), .27), (X(.46), .37), (X(.46), .5), (X(.36), .53), (X(.08), .45)], "#23292b")       # socket
        poly(img, [(X(.13), .335), (X(.41), .405), (X(.4), .475), (X(.15), .425)], "#060a08")                     # slot
        poly(img, [(X(.19), .365), (X(.37), .415), (X(.36), .46), (X(.21), .42)], "#3dff7a", a=GLOW)              # lit eye
        poly(img, [(X(.26), .39), (X(.33), .41), (X(.32), .44), (X(.27), .425)], "#e6ffe9", a=GLOW)
        line(img, X(.04), .25, X(.47), .35, "#dfe6e8", k=.7)                                                      # brow highlight
        line(img, X(.36), .56, X(.24), .72, "#4b5355", k=.8)                                                      # cheek crease
        line(img, X(.24), .72, X(.27), .92, "#4b5355", k=.7)
        line(img, X(.1), .5, X(.13), .95, "#6a7376", k=.6)
        for y in (.06, .17, .58, .68, .78, .88):                                                                   # rivets
            px, py = min(w - 1, max(0, int(X(.05) * w))), int(y * h)
            img[py, px, :3] = .95
            if py + 1 < h:
                img[py + 1, px, :3] *= .5
    poly(img, [(.46, .3), (.54, .3), (.6, .66), (.4, .66)], "#c9d0d2", k=.75)                                    # nose
    line(img, .4, .66, .6, .66, "#3a4143")
    line(img, .5, 0, .5, .3, "#5c6568", k=.8)
    line(img, .03, .2, .97, .2, "#5c6568", k=.55)
    put(img, .3, .745, .7, .835, "#0a0d0c")                                                                      # mouth grille
    for i in range(5):
        put(img, .33 + i * .085, .745, .355 + i * .085, .835, "#7d8689")
    line(img, .3, .74, .7, .74, "#e2e8ea", k=.7)
    return img


def disc(ring="#c9a34a", core="#2f5d3d", hub=None):
    def f(w, h, rng, face):
        y, x = np.mgrid[0:h, 0:w]
        d = np.sqrt(((x + .5) / w - .5) ** 2 + ((y + .5) / h - .5) ** 2) * 2
        img = base(w, h, ring, rng, .05, (1.15, .8))
        img[d < .62, :3] = rgb(core)
        if hub:
            img[d < .3, :3] = rgb(hub)
        img[d > 1.12] = 0 if face in ("north", "south") else img[d > 1.12]
        return img
    return f


def chain(color="#aab2b6"):
    def f(w, h, rng, face):
        img = np.zeros((h, w, 4), np.float32)
        for i in range(max(w, h)):
            k = 1.1 if i % 4 < 2 else .65
            if w >= h:
                if i < w:
                    img[(0 if i % 4 < 2 else h // 3):, i] = (*(rgb(color) * k), 1)
            elif i < h:
                img[i, (0 if i % 4 < 2 else w // 3):] = (*(rgb(color) * k), 1)
        return img
    return f


def runes(p, color="#5dffa0", n=5, seed=3, a=GLOW, y=.5, s=.16):
    """Overlay a band of glowing glyph strokes on another painter."""
    def f(w, h, rng, face):
        img = p(w, h, rng, face)
        r = np.random.default_rng(seed)
        for i in range(n):
            cx = (i + .5) / n
            for _ in range(3):
                a0, a1 = r.uniform(-1, 1, 2), r.uniform(-1, 1, 2)
                line(img, cx + a0[0] * .3 / n, y + a0[1] * s, cx + a1[0] * .3 / n, y + a1[1] * s, color, a=a)
        return img
    return f
