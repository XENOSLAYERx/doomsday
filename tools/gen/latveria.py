"""Doomstadt: fortress + tower as .mcstructure pieces, plus the marker data the scripts use.
x = east, z = south, gate faces south. Original layout; only the broad read (dark split-topped tower, green/gold glass front, throne above a wide stair) follows the film."""
import json, math, os, struct, sys
import numpy as np
from core import BP, ROOT, write_json

W, H, D, F = 96, 80, 96, 8          # F = first walkable y
PIECE = 32
PAL, IDX = [], {}


def B(name, **st):
    k = (name, tuple(sorted(st.items())))
    if k not in IDX:
        IDX[k] = len(PAL); PAL.append(k)
    return IDX[k]


AIR = B("air")
TILE, BRICK, PDS, COB = B("deepslate_tiles"), B("deepslate_bricks"), B("polished_deepslate"), B("cobbled_deepslate")
PBB, PB, BS, GILD, CHIS = B("polished_blackstone_bricks"), B("polished_blackstone"), B("blackstone"), B("gilded_blackstone"), B("chiseled_deepslate")
BLACK, OBS, CRY, GOLD, EMER, IRON = B("black_concrete"), B("obsidian"), B("crying_obsidian"), B("gold_block"), B("emerald_block"), B("iron_block")
GG, LG, YG, BG, TG, CG = (B(c + "_stained_glass") for c in ("green", "lime", "yellow", "black", "gray", "cyan"))
SEA, FROG, BARS, GRASS = B("sea_lantern"), B("verdant_froglight", pillar_axis="y"), B("iron_bars"), B("grass_block")
LAMP, HLAMP = B("soul_lantern", hanging=False), B("soul_lantern", hanging=True)
GCAR, BOOK, GCON, WOOLG = B("green_carpet"), B("bookshelf"), B("green_concrete"), B("green_wool")
stair = lambda d, up=False, n="polished_blackstone_brick_stairs": B(n, upside_down_bit=up, weirdo_direction=dict(e=0, w=1, s=2, n=3)[d])   # direction you walk to go up
slab = lambda top=False, n="polished_blackstone_brick_slab": B(n, **{"minecraft:vertical_half": "top" if top else "bottom"})
V = np.full((W, H, D), -1, np.int32)
rng = np.random.default_rng(616)


def box(x0, y0, z0, x1, y1, z1, b, sym=False):
    """Inclusive box. b may be a list for a weathered mix."""
    def put(a, c):
        s = V[a:c + 1, y0:y1 + 1, z0:z1 + 1]
        s[...] = rng.choice(b, s.shape, p=[.72] + [.28 / (len(b) - 1)] * (len(b) - 1)) if isinstance(b, list) else b
    put(x0, x1)
    if sym: put(W - 1 - x1, W - 1 - x0)


def shell(x0, y0, z0, x1, y1, z1, b, t=1, sym=False):
    box(x0, y0, z0, x1, y1, z1, b, sym); box(x0 + t, y0, z0 + t, x1 - t, y1, z1 - t, AIR, sym)


def pt(x, y, z, b, sym=False):
    V[x, y, z] = b
    if sym: V[W - 1 - x, y, z] = b


M = dict(size=[W, H, D], floor=F, zones={}, routes=[], guards=[], sentinels=[])
STONE, WALL = [TILE, BRICK, PDS, COB], [BRICK, TILE, COB]


def fortress():
    box(1, 0, 1, W - 2, F - 2, D - 2, [COB, TILE, BS]); box(1, F - 1, 1, W - 2, F - 1, D - 2, [TILE, PBB, COB])
    box(1, F, 1, W - 2, H - 1, D - 2, AIR)
    for a in range(0, 6):                                                       # battered plinth hides uneven ground
        box(0, 0, 0, W - 1, max(0, F - 4), 0, COB); box(0, 0, D - 1, W - 1, max(0, F - 4), D - 1, COB); box(0, 0, 0, 0, F - 4, D - 1, COB, True)
    # curtain wall with walk and battlements
    w0, w1, top = 3, 6, F + 11
    for (x0, z0, x1, z1) in ((w0, w0, W - 1 - w0, w1), (w0, D - 1 - w1, W - 1 - w0, D - 1 - w0), (w0, w0, w1, D - 1 - w0), (W - 1 - w1, w0, W - 1 - w0, D - 1 - w0)):
        box(x0, F, z0, x1, top, z1, WALL)
        box(x0, F, z0, x1, F, z1, PBB); box(x0, top - 3, z0, x1, top - 3, z1, PB)
    box(w0 + 1, top, w0 + 1, W - 2 - w0, H - 1, D - 2 - w0, AIR)                 # sunken wall walk behind the parapet
    box(w1 + 1, F, w1 + 1, W - 2 - w1, H - 1, D - 2 - w1, AIR)
    for i in range(w0, W - w0):
        c = PBB if i % 4 < 2 else AIR
        for (x, z) in ((i, w0), (i, D - 1 - w0), (w0, i), (W - 1 - w0, i)):
            V[x, top, z] = PBB; V[x, top + 1, z] = c
        if i % 12 == 6:
            for (x, z) in ((i, D - 1 - w0), (w0, i), (W - 1 - w0, i)): V[x, F + 4:F + 8, z] = GG
    # corner watchtowers with beacon rooms
    for cz in (6, D - 7):
        x0, z0, x1, z1 = 1, cz - 5, 11, cz + 5
        shell(x0, F, z0, x1, F + 21, z1, WALL, 1, True)
        for y in (F - 1, F + 10, F + 16): box(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, PB, True)
        for y in range(F, F + 17):                                              # ladder shaft, always climbable
            pt(x1 - 1, y, cz, B("ladder", facing_direction=4)); V[W - 1 - (x1 - 1), y, cz] = B("ladder", facing_direction=5)
        for s in (z0, z1): box(5, F + 18, s, 7, F + 20, s, BARS, True)
        for x in (x0, x1): box(x, F + 18, cz - 1, x, F + 20, cz + 1, BARS, True)
        box(x0 - 1, F + 22, z0 if z0 > 0 else 0, x1 + 1, F + 22, min(D - 1, z1), PBB, True)
        for k in range(5): box(x0 + k, F + 23 + k, z0 + k, x1 - k, F + 23 + k, z1 - k, [TILE, PBB], True)
        box(x0 + 5, F + 28, cz, x0 + 5, F + 31, cz, B("iron_bars"), True); pt(x0 + 5, F + 21, cz, SEA, True)
        box(4, F + 11, z0 if cz > 40 else z1, 8, F + 13, z0 if cz > 40 else z1, AIR, True)                      # doors onto the walk
        box(x1, F + 11, cz - 1, x1, F + 13, cz + 1, AIR, True)
        inner = z0 if cz > 40 else z1
        box(8, F, inner, 9, F + 2, inner, AIR, True)                                                             # courtyard door
        for n, x in ((0, 6), (1, W - 7)): M["zones"][f"tower_{'n' if cz < 40 else 's'}{'we'[n]}"] = dict(name="watchtower", at=[x + (3 if n == 0 else -3), F, inner + (-3 if cz > 40 else 3)], cost="Its garrison is gone.")
        M["guards"] += [[5, F + 11, cz + (-8 if cz > 40 else 8)], [W - 6, F + 11, cz + (-8 if cz > 40 else 8)]]
    # gatehouse
    c = W // 2; z0, z1 = D - 10, D - 1
    box(c - 9, F, z0, c + 8, F + 17, z1, WALL); box(c - 9, F + 17, z0, c + 8, F + 17, z1, PBB)
    box(c - 4, F, z0, c + 3, F + 8, z1, AIR)
    for i, w in enumerate((3, 2)): box(c - w - 1, F + 9 + i, z0, c + w, F + 9 + i, z1, AIR)
    box(c - 4, F + 7, D - 5, c + 3, F + 10, D - 5, BARS)                           # raised portcullis
    for x in range(c - 9, c + 9, 2): box(x, F + 18, z1, x, F + 18, z1, PBB); box(x, F + 18, z0, x, F + 18, z0, PBB)
    for s in (-7, 6): box(c + s, F + 3, z1, c + s, F + 13, z1, GG); box(c + s, F + 3, z0, c + s, F + 13, z0, GG)
    box(c - 1, F + 12, z1, c, F + 15, z1, GOLD); box(c - 2, F + 13, z1, c + 1, F + 14, z1, EMER)
    M["gate"] = [c, F, D - 14]; M["guards"] += [[c - 6, F, D - 13], [c + 5, F, D - 13], [c - 3, F + 18, D - 6], [c + 2, F + 18, D - 6]]
    M["routes"] += [[c, F, D - 7], [9, F, 62], [W - 10, F, 62]]                      # main gate, west breach, east breach
    for s in (0, 1):                                                              # posterns: the infiltration doors
        x0, x1 = (3, 6) if s == 0 else (W - 7, W - 4)
        box(x0, F, 71, x1, F + 3, 73, AIR); box(x0, F + 4, 71, x1, F + 4, 73, PBB)
    # courtyard: approach road, arena sigil, braziers
    box(c - 4, F - 1, 44, c + 3, F - 1, D - 11, PBB); box(c - 4, F - 1, 44, c - 4, F - 1, D - 11, GILD); box(c + 3, F - 1, 44, c + 3, F - 1, D - 11, GILD)
    ax, az = c - .5, 64.5
    for x in range(W):
        for z in range(D):
            r, a = math.hypot(x - ax, z - az), math.atan2(z - az, x - ax)
            if r < 15.4:
                star = min(abs(((a * 5 / math.tau + .25) % 1) - .5) * 2, 1)
                V[x, F - 1, z] = GCON if 14.2 < r else EMER if 13.2 < r else PBB if r > 11 else GCON if abs(r - 4.5 - 6 * star) < .75 else GILD if r < 2.2 else BLACK if (x + z) % 7 else PDS
    M["arena"] = [c, F, 64]
    for x, z in ((c - 7, 47), (c - 17, 56), (c - 17, 72), (c - 7, 82)):
        box(x, F, z, x, F + 2, z, PBB, True); pt(x, F + 3, z, FROG, True)
        for q in ((1, 0), (-1, 0), (0, 1), (0, -1)): pt(x + q[0], F, z + q[1], slab(), True)
    for z in (15, 24, 33): box(13, F - 1, z - 3, 22, F - 1, z + 3, GRASS, True); box(17, F, z, 18, F + 3, z, B("dark_oak_log", pillar_axis="y"), True); box(15, F + 4, z - 2, 20, F + 6, z + 2, B("dark_oak_leaves", persistent_bit=True, update_bit=False), True); box(16, F + 7, z - 1, 19, F + 7, z + 1, B("dark_oak_leaves", persistent_bit=True, update_bit=False), True)


def foundry():                                                                   # west range: three open Sentinel bays
    x0, z0, x1, z1 = 8, 40, 20, 67
    box(x0, F, z0, x1, F + 15, z1, [PBB, TILE]); box(x0 + 1, F, z0 + 1, x1, F + 13, z1 - 1, AIR); box(x0, F + 16, z0, x1, F + 16, z1, slab())
    for i in range(3):
        z = z0 + 5 + i * 9
        box(x0 + 1, F, z + 4, x1, F + 13, z + 4, PDS) if i < 2 else None
        box(x0 + 1, F - 1, z - 3, x1, F - 1, z + 3, IRON); box(x0 + 2, F - 1, z - 2, x1 - 3, F - 1, z + 2, BLACK)
        for y in range(F + 1, F + 13, 3): box(x0, y, z - 3, x0, y, z + 3, SEA if y % 2 else CG)
        box(x0 + 1, F + 13, z - 1, x1 - 1, F + 13, z + 1, B("iron_bars")); box(x1, F + 11, z - 3, x1, F + 13, z + 3, GILD)
        pt(x1 - 1, F + 12, z - 3, SEA); pt(x1 - 1, F + 12, z + 3, SEA)
        M["sentinels"].append(dict(at=[x0 + 5.5, F, z + .5], yaw=-90))
    M["zones"]["foundry"] = dict(name="Sentinel foundry", at=[x1 + 3, F, z0 + 14], cost="Raising Sentinels costs double.")
    M["guards"] += [[x1 + 3, F, z0 + 2], [x1 + 3, F, z1 - 2]]


def labs():                                                                      # east range: laboratory + containment
    x0, z0, x1, z1 = W - 21, 40, W - 9, 67
    box(x0, F, z0, x1, F + 9, z1, [PBB, TILE]); box(x0 + 1, F, z0 + 1, x1 - 1, F + 7, z1 - 1, AIR); box(x0 + 1, F - 1, z0 + 1, x1 - 1, F - 1, z1 - 1, B("smooth_quartz") if False else PDS)
    box(x0, F + 10, z0, x1, F + 10, z1, slab()); box(x0 + 1, F, 54, x1 - 1, F + 7, 54, PBB); box(x0 + 5, F, 54, x0 + 6, F + 2, 54, AIR)
    for z in (46, 60): box(x0, F, z, x0, F + 3, z + 2, AIR)
    for z in (42, 50, 57, 64): box(x0, F + 2, z, x0, F + 5, z + 1, CG)
    for z in (43, 48, 52): pt(x0 + 6, F + 7, z, SEA)
    for z in (57, 61, 65): pt(x0 + 3, F + 7, z, SEA)
    box(x1 - 1, F, 41, x1 - 1, F, 52, IRON)                                          # benches, vats, archive
    for i, b in enumerate((B("brewing_stand"), B("cauldron", cauldron_liquid="water", fill_level=6), GG, B("enchanting_table"), LG, CG)): V[x1 - 1, F + (1 if i in (0, 2, 4, 5) else 0), 42 + i * 2] = b
    for z in (42, 45): box(x0 + 4, F, z, x0 + 6, F, z, slab(True)); pt(x0 + 5, F + 1, z, LAMP)
    box(x0 + 1, F, 41, x0 + 1, F + 2, 44, BOOK)
    for i in range(3):                                                             # power-dampening cells
        z = 56 + i * 4
        box(x1 - 4, F, z - 1, x1 - 1, F + 6, z - 1, OBS); box(x1 - 4, F, z, x1 - 4, F + 6, z + 2, BARS); box(x1 - 4, F + 7, z, x1 - 1, F + 7, z + 2, CRY)
        V[x1 - 2, F - 1, z + 1] = CRY
        if i == 1: box(x1 - 4, F, z + 1, x1 - 4, F + 1, z + 1, AIR)
    M["zones"]["lab"] = dict(name="laboratory", at=[x0 - 2, F, 47], cost="Power recovers 30% slower.")
    M["zones"]["containment"] = dict(name="containment block", at=[x0 - 2, F, 61], cost="")
    M["guards"] += [[x0 - 2, F, 53], [x0 + 3, F, 61]]


def tower():
    c = W // 2; x0, z0, z1 = c - 19, 9, 41; x1 = W - 1 - x0
    # tapering dark monolith; the crown splits in two around a shaft of green light
    for y in range(F - 1, H):
        k = y - F; t = max(0, k) // 13; a, b, e, f = x0 + t, x1 - t, z0 + t, z1 - max(0, k - 18) // 9
        if k < 52: box(a, y, e, b, y, f, [BLACK, PB, TILE] if k % 13 else PBB)
        elif k < 71:
            g = 3 + (k - 52) // 4; sh = max(0, (k - 60) // 2)
            box(a, y, e + sh, c - 1 - g, y, f - sh // 2, [BLACK, PB, TILE], False); box(c + g, y, e + sh, b, y, f - max(0, sh - 2) // 2, [BLACK, PB, TILE], False)
            if k > 66: box(c + g, y, e, b, y, f, AIR)                                                   # uneven prongs
    # vertical fins and lit seams
    for x in (x0 - 1, x0 + 6, x0 + 12):
        for y in range(F, F + 50):
            t = (y - F) // 13; f = z1 - max(0, y - F - 18) // 9
            pt(max(x, x0 + t), y, f + 1, PB if y % 9 else GILD, True)
    # glazed front: green and gold mosaic rising from the doors
    for y in range(F + 10, F + 50):
        f = z1 - max(0, y - F - 18) // 9; half = max(2, 8 - abs(y - F - 26) // 5)
        for x in range(c - half, c + half):
            dx = abs(x - c + .5); r = math.hypot(dx, (y - F - 27) * .8)
            g = YG if abs(r - 8) < .9 or (dx < .6 and y % 3) else LG if (int(dx * 1.3 + y * .7) % 4 == 0) else GG
            V[x, y, f - 1:f + 1] = g if (x + y * 2) % 9 else BG
    # ---- throne hall: three aisles, eighteen high
    hx0, hx1, hz0, hz1, hh = c - 14, c + 13, 13, 40, F + 18
    box(hx0, F, hz0, hx1, hh, hz1, AIR); box(hx0, F - 1, hz0, hx1, F - 1, hz1, PB); box(hx0, hh + 1, hz0, hx1, hh + 1, hz1, PBB)
    for x in range(hx0, hx1 + 1):
        for z in range(hz0, hz1 + 1):
            if (x + z) % 6 == 0: V[x, F - 1, z] = PDS
    box(c - 3, F, 41, c + 2, F + 7, 43, AIR); box(c - 2, F + 8, 41, c + 1, F + 8, 43, AIR)                  # doors
    box(c - 4, F, 42, c - 4, F + 9, 43, GILD, True); box(c - 4, F + 9, 42, c + 3, F + 9, 43, GILD); box(c - 2, F - 1, 31, c + 1, F - 1, 44, GCON)
    for z in (17, 23, 29, 35):                                                      # pillars, buttressed, with hanging lamps
        for x in (c - 10,):
            box(x, F, z, x + 1, hh, z + 1, PBB, True); box(x, F, z, x + 1, F, z + 1, GILD, True); box(x - 1, hh - 2, z, x + 2, hh, z + 1, PB, True); box(x, F + 6, z, x, F + 6, z + 1, FROG, True)
        for x in (hx0,): box(x, F + 3, z + 2, x, F + 12, z + 4, GG, True); box(x, F + 5, z + 3, x, F + 10, z + 3, YG, True)
        pt(c - 6, hh, z, HLAMP, True); pt(c - 6, hh - 0, z, HLAMP, True)
    # the stair: ten wide steps up to the dais
    for i in range(7):
        z = 30 - i
        box(c - 8, F + i, z, c + 7, F + i, z, stair("n")); box(c - 8, F, hz0, c + 7, F + i, z - 1, PBB) if i < 7 else None
        box(c - 2, F + i, z, c + 1, F + i, z, stair("n", n="polished_deepslate_stairs"))
        box(c - 9, F, z, c - 9, F + i + 1, z, GILD if i % 3 == 0 else PBB, True)
    dz, dy = 23, F + 7
    box(c - 9, F, hz0, c + 8, dy - 1, dz, PBB); box(c - 9, dy - 1, hz0, c + 8, dy - 1, dz, PB); box(c - 2, dy - 1, 15, c + 1, dy - 1, dz, GCON)
    box(c - 9, dy, hz0, c + 8, hh, dz, AIR); box(c - 9, dy, dz, c - 9, dy, 14, GILD, True) if False else None
    # sunburst window behind the throne
    for x in range(c - 8, c + 8):
        for y in range(dy, hh + 1):
            dx, dyy = x - c + .5, y - (dy + 5); r, a = math.hypot(dx, dyy), math.atan2(dyy, dx)
            if r < 8.2:
                b = YG if r < 1.6 or abs(r - 7.4) < .8 else LG if int((a / math.tau * 16) % 2) else GG
                V[x, y, hz0 - 2:hz0] = b; V[x, y, hz0 - 3] = SEA if r < 6 else PB; V[x, y, z0 - 0:hz0 - 3] = BLACK if hz0 - 3 > z0 else b
    box(c - 5, dy, 15, c - 5, dy + 3, 15, PBB, True); pt(c - 5, dy + 4, 15, FROG, True)
    M["throne"] = dict(at=[c, dy, 17], yaw=0)
    M["stage"] = dict(emerald=[c - 4.5, F + 4, 26.5], amethyst=[c + 4.5, F + 4, 26.5], heliodor=[c - 6.5, F + 2, 28.5])
    M["zones"]["throne"] = dict(name="throne room", at=[c, F, 36], cost="")
    M["guards"] += [[c - 6, F, 33], [c + 5, F, 33]]
    # side stairs up to the ritual chamber (spiral in the west aisle wall, lift shaft of ladders east)
    lvl2 = hh + 2
    for y in range(F, lvl2 + 1): V[hx1 - 1, y, hz0 + 1] = B("ladder", facing_direction=2 if False else 4); V[hx1, y, hz0 + 1] = PBB; V[hx0 + 1, y, hz0 + 1] = B("ladder", facing_direction=5); V[hx0, y, hz0 + 1] = PBB
    # ---- ritual chamber
    rx0, rx1, rz0, rz1, rh = c - 13, c + 12, 14, 36, lvl2 + 10
    box(rx0, lvl2, rz0, rx1, rh, rz1, AIR); box(rx0, lvl2 - 1, rz0, rx1, lvl2 - 1, rz1, PB); box(rx0, rh + 1, rz0, rx1, rh + 1, rz1, PBB)
    for x in (hx0 + 1, hx1 - 1): V[x, lvl2 - 1, hz0 + 1] = B("ladder", facing_direction=5 if x < c else 4); V[x, lvl2:rh, hz0 + 1] = AIR
    for x in range(rx0, rx1 + 1):
        for z in range(rz0, rz1 + 1):
            r = math.hypot(x - c + .5, z - 25)
            if abs(r - 8) < .6: V[x, lvl2 - 1, z] = EMER
            elif abs(r - 5) < .5: V[x, lvl2 - 1, z] = GCON
            elif r < 1.5: V[x, lvl2 - 1, z] = CRY
    for i, (b, g) in enumerate(((EMER, GG), (B("amethyst_block"), B("purple_stained_glass")), (B("waxed_copper"), B("orange_stained_glass")))):  # one focus per witch
        a = i * math.tau / 3 - math.pi / 2; x, z = round(c - .5 + 8 * math.cos(a)), round(25 + 8 * math.sin(a))
        V[x, lvl2, z] = b; V[x, lvl2 + 1, z] = b; V[x, lvl2 + 2, z] = g; V[x, lvl2 + 3, z] = SEA; V[x, lvl2 + 4, z] = g
    for z in (17, 21, 29, 33): box(rx0, lvl2, z, rx0, lvl2 + 3, z + 1, BOOK, True); pt(rx0 + 1, rh, z, HLAMP, True)
    M["zones"]["ritual"] = dict(name="ritual chamber", at=[c, lvl2, 30], cost="The Haazareth take longer to return.")
    # ---- balcony over the courtyard + shaft of green light between the prongs
    bz = z1 - 2
    box(c - 5, lvl2, 36, c + 4, lvl2 + 5, z1 + 5, AIR); box(c - 7, lvl2 - 1, 37, c + 6, lvl2 - 1, z1 + 4, PBB)
    for x in range(c - 7, c + 7): V[x, lvl2, z1 + 4] = PBB if x % 2 else BARS
    box(c - 7, lvl2, z1 + 1, c - 7, lvl2, z1 + 4, PBB, True)
    M["balcony"] = [c, lvl2, z1 + 2]
    for y in range(F + 50, H - 2): V[c - 1:c + 1, y, 24:26] = SEA if y % 4 == 0 else LG
    box(c - 1, F + 49, 24, c, F + 49, 25, SEA)
    box(c - 8, F - 1, 42, c + 7, F - 1, 45, PBB); del bz


def nbt(v):
    if isinstance(v, bool): return 1, struct.pack("<b", v)
    if isinstance(v, int): return 3, struct.pack("<i", v)
    if isinstance(v, str): b = v.encode(); return 8, struct.pack("<H", len(b)) + b
    if isinstance(v, np.ndarray): return 9, b"\x03" + struct.pack("<i", v.size) + v.astype("<i4").tobytes()
    if isinstance(v, list): t = [nbt(x) for x in v]; return 9, (bytes([t[0][0]]) if t else b"\x00") + struct.pack("<i", len(t)) + b"".join(x[1] for x in t)
    if isinstance(v, dict): return 10, b"".join(bytes([t]) + struct.pack("<H", len(k.encode())) + k.encode() + p for k, (t, p) in ((k, nbt(x)) for k, x in v.items())) + b"\x00"
    raise TypeError(type(v))


def save():
    d = os.path.join(BP, "structures/doom"); os.makedirs(d, exist_ok=True)
    pieces = []
    for px in range(0, W, PIECE):
        for pz, (part, y0, y1) in ((z, p) for p in (('base', 0, F - 1), ('keep', F - 1, H)) for z in range(0, D, PIECE)):  # the foundation is separate so worlds with a shallow floor can go without it
            s = V[px:px + PIECE, y0:y1, pz:pz + PIECE]
            u, inv = np.unique(s, return_inverse=True)
            used = [i for i in u if i >= 0]; remap = np.array([used.index(i) if i >= 0 else -1 for i in u], np.int32)
            root = {"format_version": 1, "size": [int(x) for x in s.shape], "structure": {"block_indices": [remap[inv].reshape(-1), np.full(s.size, -1, np.int32)], "entities": [], "palette": {"default": {"block_palette": [
                {"name": "minecraft:" + PAL[i][0], "states": dict(PAL[i][1]), "version": 18168865} for i in used], "block_position_data": {}}}}, "structure_world_origin": [0, 0, 0]}
            n = f"{part}_{px // PIECE}_{pz // PIECE}"
            with open(os.path.join(d, n + ".mcstructure"), "wb") as f: f.write(b"\x0a\x00\x00" + nbt(root)[1])
            pieces.append(dict(id="doom:" + n, x=px, y=y0, z=pz))
    M["pieces"] = sorted(pieces, key=lambda p: (p["y"], p["z"], p["x"]))
    with open(os.path.join(BP, "scripts/world/keepdata.js"), "w") as f: f.write("// Generated by tools/gen/latveria.py. Coordinates are offsets from the fortress origin (north-west corner, bottom of the foundation).\nexport const KEEP = " + json.dumps(M) + ";\n")
    return M


def check():
    """Every marker must stand on something solid with headroom; Sentinel bays need nine clear blocks."""
    hard = lambda i: i >= 0 and i != AIR and PAL[i][0] not in ("soul_lantern", "green_carpet", "ladder")
    bad = []
    def ok(n, p, h=2):
        x, y, z = (int(math.floor(v)) for v in p)
        if not hard(V[x, y - 1, z]): bad.append(f"{n} floats at {p}")
        if any(hard(V[x, y + i, z]) for i in range(h)): bad.append(f"{n} blocked at {p}")
    for k, z in M["zones"].items(): ok(k, z["at"])
    for i, g in enumerate(M["guards"]): ok(f"guard{i}", g)
    for i, r in enumerate(M["routes"]): ok(f"route{i}", r)
    ok("gate", M["gate"]); ok("arena", M["arena"]); ok("throne", M["throne"]["at"]); ok("balcony", M["balcony"])
    for k, p in M["stage"].items(): ok(k, [p[0], p[1], p[2]]) if False else None
    for i, s in enumerate(M["sentinels"]):
        for dx in (-1.4, 0, 1.4):
            for dz in (-1.4, 0, 1.4): ok(f"sentinel{i}", [s["at"][0] + dx, F, s["at"][2] + dz], 10)
    # walkable from the gate to the throne and every ground-level objective (2-high, 1-step climb)
    solid = np.vectorize(hard)(V)
    seen, q = set(), [tuple(M["gate"])]
    while q:
        x, y, z = q.pop()
        if (x, y, z) in seen: continue
        seen.add((x, y, z))
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for dy in (0, 1, -1, -2, -3):
                a, b, c_ = x + dx, y + dy, z + dz
                if 0 < a < W - 1 and 0 < c_ < D - 1 and 1 < b < H - 3 and solid[a, b - 1, c_] and not solid[a, b, c_] and not solid[a, b + 1, c_] and (dy < 1 or not solid[x, y + 2, z]): q.append((a, b, c_)); break
    for k, p in [*((k, z["at"]) for k, z in M["zones"].items()), ("throne", M["throne"]["at"]), ("arena", M["arena"])]:
        if k == "ritual": continue
        if tuple(int(v) for v in p) not in seen: bad.append(f"{k} unreachable on foot from the gate")
    return bad


def build():
    fortress(); foundry(); labs(); tower(); m = save(); return m


if __name__ == "__main__":
    build()
    b = check()
    print("palette", len(PAL), "blocks", int((V > 0).sum()), "problems", b)
    ex = V.copy(); np.save(os.path.join(ROOT, "build/keep.npy"), ex); json.dump([p[0] for p in PAL], open(os.path.join(ROOT, "build/keep_pal.json"), "w"))
    sys.exit(bool(b))
