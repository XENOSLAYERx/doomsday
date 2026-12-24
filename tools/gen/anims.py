"""All animations. Angles in degrees; negative X raises an arm forward; time is in ticks so contact frames line up with scripts.

Two layers per unit: a weighted base (calm, battle stance, run, hover) smoothed by variables in the client entity, and one
"act" at a time picked by the synced property doom:act through an animation controller. core/acts.js is generated from ACTS.
Players cannot carry custom controllers, so Doom's own moves go through playAnimation and are masked out in first person.
"""
import os
from core import BP, RP, write_json

A, ACTS = {}, {}
CODE = dict(RT=("root", "rotation"), UP=("root", "position"), SC=("root", "scale"), WA=("waist", "rotation"), WP=("waist", "position"), BD=("body", "rotation"), HD=("head", "rotation"),
            RA=("rightArm", "rotation"), RF=("rightFore", "rotation"), RH=("rightHand", "rotation"), LA=("leftArm", "rotation"), LF=("leftFore", "rotation"), LH=("leftHand", "rotation"),
            RL=("rightLeg", "rotation"), RS=("rightShin", "rotation"), LL=("leftLeg", "rotation"), LS=("leftShin", "rotation"),
            HI=("hips", "rotation"), CH=("chest", "rotation"), RX=("rightFoot", "rotation"), LX=("leftFoot", "rotation"), RG=("rightFingers", "rotation"),
            XR=("rightSpec", "rotation"), XL=("leftSpec", "rotation"), YR=("rightSpec2", "rotation"), YL=("leftSpec2", "rotation"),
            HP=("rightHand", "position"), HS=("rightHand", "scale"), ST=("rightStretch", "scale"), VI=("visor", "scale"), AP=("rightArm", "position"))


def pose(s, prev=None):
    s = s.strip(); out = {}
    if s.startswith("~"): out, s = dict(prev), s[1:]
    for p in filter(None, (x.strip() for x in s.split(";"))):
        c, *v = p.split(); v = [float(x) for x in v]
        out[c] = [v[0]] * 3 if c in ("SC", "HS", "VI") and len(v) == 1 else (v + [0, 0, 0])[:3]
    return out


def num(x): return int(x) if float(x).is_integer() else round(float(x), 3)


def save(name, bones, length=None, loop=False, hold=False):
    a = {}
    if loop: a["loop"] = True
    elif hold: a["loop"] = "hold_on_last_frame"
    if length: a["animation_length"] = num(length / 20)
    a["bones"] = bones; A["animation.doom." + name] = a


key = lambda t: f"{t / 20:.3f}".rstrip("0") + ("0" if t % 20 == 0 else "")


def seq(name, keys, hold=False, wrap=None, extra=None):
    """keys: [(tick, "RA -90 0 10; BD 12", "!")]. A "!" key is a contact frame: reached and left in a straight line, so it snaps."""
    full, prev = [], {}
    for k in keys: prev = pose(k[1], prev); full.append((k[0], prev, len(k) > 2))
    bones = {}
    for c in dict.fromkeys(c for _, p, _ in full for c in p):
        bone, ch = CODE[c]; rest = [1, 1, 1] if ch == "scale" else [0, 0, 0]; tr = {}; last = None; used = [(t, p.get(c, rest), s) for t, p, s in full]
        for i, (t, v, s) in enumerate(used):
            if 0 < i < len(used) - 1 and v == used[i - 1][1] == used[i + 1][1]: continue
            val = [num(x) for x in v]
            if wrap and val != rest: val = [f"v.is_first_person ? 0 : {x}" if x else 0 for x in val]
            if ch == "rotation" and 360 in map(abs, v):                     # a full turn is home again: rewind out of sight instead of spinning back
                t2 = t - 1 if i == len(used) - 1 else t; tr[key(t2)] = {"pre": val, "post": [0 if abs(x) == 360 else y for x, y in zip(v, val)]}
                if t2 != t: tr[key(t)] = tr[key(t2)]["post"]
                continue
            tr[key(t)] = val if s else {"post": val, "lerp_mode": "catmullrom"}
        bones.setdefault(bone, {})[ch] = tr
    for b, chs in (extra or {}).items(): bones.setdefault(b, {}).update(chs)
    save(name, bones, keys[-1][0], hold=hold)


def act(fam, name, keys, hold=False, as_=None, **k):
    """An act of a unit family. Several animations may share one act slot (as_), e.g. every hero's own signature pose."""
    seq(f"{fam}.{name}", keys, hold, **k); slot = as_ or name; L = ACTS.setdefault(fam, {})
    L[slot] = (L[slot][0] if slot in L else len(L) + 1, keys[-1][0])


def loop(name, s, **waves):
    """A looping stance with live motion: waves={"BD": (axis, amplitude, speed, phase), ...}."""
    p, bones = pose(s), {}
    for c in {**p, **waves}:
        bone, ch = CODE[c]; v = [num(x) for x in p.get(c, [0, 0, 0])]
        for ax, amp, sp, ph in (waves.get(c) and (waves[c] if isinstance(waves[c][0], tuple) else (waves[c],)) or ()): v[ax] = f"{v[ax]} + math.sin(q.life_time * {sp} + {ph}) * {amp}"
        bones.setdefault(bone, {})[ch] = v
    save(name, bones, loop=True)


def live(name, **bones):
    save(name, {b: {dict(r="rotation", p="position", s="scale")[k]: v for k, v in ch.items()} for b, ch in bones.items()}, loop=True)


# =================================================================== DOOM (plays on the player's own skeleton)
def doom(name, keys, fp=None, **k):
    ex = None
    if fp: ex = {"rightArm": {"position": {f"{t / 20:.2f}": [f"v.is_first_person ? {x} : 0" for x in v] for t, v in fp}}}
    seq("player." + name, keys, wrap=True, extra=ex, **k)


push = lambda t, z=6, y=4, x=-3: [(0, (0, 0, 0)), (max(1, t - 2), (1, -2, -3)), (t, (x, y, z)), (t + 5, (x * .7, y * .8, z * .7)), (t + 12, (0, 0, 0))]
doom("don", [(0, ""), (9, "BD 16; HD 28; RA -34 0 -12; LA -34 0 12; WP 0 -1 0"), (24, "BD -16; HD -28; RA -20 0 84; LA -20 0 -84; RL 6 0 6; LL -6 0 -6"), (34, "~ BD -12; HD -20"), (46, "BD -4; RA -8 0 24; LA -8 0 -24"), (54, "")])
live("player.ray", rightArm=dict(r=["v.is_first_person ? 0 : -90 + math.sin(q.life_time * 1300) * 1.4", "v.is_first_person ? 0 : -8", 0], p=["v.is_first_person ? -4 + math.sin(q.life_time * 1700) * .15 : 0", "v.is_first_person ? 5 + math.sin(q.life_time * 1500) * .15 : 0", "v.is_first_person ? 5 : 0"]),
     leftArm=dict(r=["v.is_first_person ? 0 : 26", 0, "v.is_first_person ? 0 : -22"]), body=dict(r=["v.is_first_person ? 0 : 6", "v.is_first_person ? 0 : 14", 0]), head=dict(r=["v.is_first_person ? 0 : 2", "v.is_first_person ? 0 : -14", 0]),
     rightLeg=dict(r=["v.is_first_person ? 0 : 18", 0, 3]), leftLeg=dict(r=["v.is_first_person ? 0 : -16", 0, -3]))
doom("repulse", [(0, ""), (3, "BD -14 -16; RA -60 -40; LA -60 40; HD 0 16"), (5, "BD 20; RA -96 14; LA -96 -14; RL 24; LL -22; HD -14", "!"), (10, "~ BD 16; RA -90 10; LA -90 -10"), (18, "")], fp=push(5, 9, 5, -5))
doom("missiles", [(0, ""), (4, "BD 6 20; HD 0 -20; LA -104 -8; RA -50 -40; LL -14; RL 14"), (6, "~ LA -88 -8; BD 2 22", "!"), (8, "~ LA -104 -8; BD 6 20"), (10, "~ LA -88 -8", "!"), (12, "~ LA -104 -8"), (14, "~ LA -88 -8", "!"), (17, "~ LA -100 -8"), (24, "")], fp=[(0, (0, 0, 0)), (4, (-5, 6, 4)), (6, (-5, 5, 2)), (8, (-5, 6, 4)), (10, (-5, 5, 2)), (12, (-5, 6, 4)), (14, (-5, 5, 2)), (24, (0, 0, 0))])
doom("halt", [(0, ""), (2, "RA -102 -10; LA 14 0 -14; HD 6; BD -4 8; RL 12; LL -10", "!"), (11, "~ RA -98 -10"), (17, "")], fp=push(2, 5, 7, -7))
doom("ward", [(0, ""), (4, "RA -74 -48; LA -74 48; BD 14; HD 10; WP 0 -1 0"), (8, "RA -56 34 52; LA -56 -34 -52; BD -8; HD -8", "!"), (12, "~ RA -50 30 46; LA -50 -30 -46"), (18, "")], fp=push(8, 3, 6, 3))
doom("unmake", [(0, ""), (8, "RA -170 0 16; LA -170 0 -16; HD -26; BD -14"), (11, "~ RA -176 0 18; LA -176 0 -18; BD -16"), (14, "RA -44 0 70; LA -44 0 -70; HD 14; BD 18; WP 0 -1.5 0", "!"), (18, "~ BD 14"), (26, "")], fp=[(0, (0, 0, 0)), (8, (0, 9, 2)), (11, (0, 10, 2)), (14, (3, -3, 7)), (24, (0, 0, 0))])
doom("step", [(0, ""), (3, "BD 26 44; RA -64 -64; LA 46 0 -34; RL 20; LL -20", "!"), (10, "")], fp=push(3, 4, -3, -6))
# Movie staging: hand reaches toward the ground, then the Sentinels rise as the arm sweeps up.
doom("raise", [(0, ""), (10, "WP 0 -4.5 0; BD 34; HD -20; RA -52; LA 24 0 -12; RL 40; LL -62"), (28, "~ BD 38; HD -34; RA -58; LA 26 0 -16"), (44, "BD -14; HD -12; RA -162 0 14; LA -34 0 -44"), (58, "~ BD -10; RA -168 0 14"), (66, "")], fp=[(0, (0, 0, 0)), (10, (-3, -6, 4)), (28, (-3, -7, 5)), (44, (-2, 9, 3)), (58, (-2, 10, 3)), (66, (0, 0, 0))])
doom("incursion", [(0, ""), (18, "UP 0 10 0; RA -20 0 100; LA -20 0 -100; HD -36; BD -12; RL 10; LL 24"), (54, "~ UP 0 13 0; RA -34 0 116; LA -34 0 -116; HD -40"), (59, "~ RA -84 0 16; LA -84 0 -16; HD 12; BD 16", "!"), (64, "~ RA -78 0 16; LA -78 0 -16"), (74, "")], fp=[(0, (0, 0, 0)), (18, (2, 8, 2)), (54, (3, 10, 2)), (59, (-4, 0, 8)), (74, (0, 0, 0))])
live("player.fly", waist=dict(r=["12 + 46 * math.clamp(q.ground_speed / 14, 0, 1)", 0, 0], p=[0, "math.sin(q.life_time * 130) * .7", 0]),
     head=dict(r=["-8 - 34 * math.clamp(q.ground_speed / 14, 0, 1)", 0, 0]), rightArm=dict(r=["v.is_first_person ? 0 : 14 + 12 * math.sin(q.life_time * 90)", 0, "v.is_first_person ? 0 : 18"]), leftArm=dict(r=["14 + 12 * math.cos(q.life_time * 90)", 0, -18]),
     rightLeg=dict(r=["4 + math.sin(q.life_time * 110) * 4", 0, 2]), leftLeg=dict(r=["18 + math.cos(q.life_time * 110) * 4", 0, -2]))
doom("land", [(0, "WP 0 -5 0; BD 32; HD -10; RA -48; LA 44 0 -34; LL -62; RL 38", "!"), (7, "~ BD 34; HD 4"), (12, "~ HD -30"), (18, "")])
doom("stagger", [(0, ""), (2, "BD -24 10; HD -30 14; RA 34 0 44; LA 24 0 -46; RL -10; LL 14", "!"), (5, "~ BD -20 8"), (13, "")], fp=[(0, (0, 0, 0)), (2, (3, -4, -3)), (12, (0, 0, 0))])
doom("victory", [(0, ""), (12, "BD -6; HD -12; RA -120 0 24; LA 10 0 -30"), (20, "~ RA -172 0 8; BD -9; HD -16"), (60, "~ RA -170 0 10"), (72, "")])
doom("command", [(0, ""), (4, "RA -98; HD -4; BD 0 12; LA 8 0 -8", "!"), (13, "~ RA -94"), (19, "")], fp=push(4, 6, 5, -5))
doom("speak", [(0, ""), (8, "RA -48 -10 24; HD -4 0 3; BD -3 6"), (16, "~ RA -62 -16 34; HD 3 4"), (26, "~ RA -54 -4 20; HD -3 -4"), (38, "")])
# When Doom stands still he does not slouch: cloak back, chin up, one gauntlet closed.
live("player.stance", body=dict(r=["v.is_first_person ? 0 : -3 + math.sin(q.life_time * 70) * .8", 0, 0]), head=dict(r=["v.is_first_person ? 0 : -3 + math.sin(q.life_time * 70 - 40) * .8", 0, 0]),
     rightArm=dict(r=["v.is_first_person ? 0 : 6 + math.sin(q.life_time * 70) * 1.5", 0, "v.is_first_person ? 0 : 13 + math.sin(q.life_time * 45) * 1.5"]), leftArm=dict(r=["v.is_first_person ? 0 : 6 + math.sin(q.life_time * 70 + 50) * 1.5", 0, "v.is_first_person ? 0 : -13 - math.sin(q.life_time * 45) * 1.5"]),
     rightLeg=dict(r=[0, 0, "v.is_first_person ? 0 : 4"]), leftLeg=dict(r=[0, 0, "v.is_first_person ? 0 : -4"]))
doom("storm", [(0, ""), (6, "RA -176 0 20; LA -40 0 -40; HD -24; BD -12 -10"), (12, "~ RA -182 0 24; HD -30"), (15, "RA -70; LA 20 0 -30; HD 6; BD 22 14; LL -26; RL 18", "!"), (19, "~ RA -64"), (28, "")], fp=[(0, (0, 0, 0)), (6, (0, 9, 1)), (12, (0, 10, 1)), (15, (-5, 2, 8)), (26, (0, 0, 0))])
doom("grip", [(0, ""), (5, "RA -92 -6; LA -10 0 -24; BD 4 14; HD 0 -14; RL 14; LL -14"), (14, "~ RA -118 -6; BD -4 14"), (22, "~ RA -124 -8"), (26, "~ RA -40 -20; BD 24 26; HD -10 -26", "!"), (34, "")], fp=[(0, (0, 0, 0)), (5, (-6, 6, 6)), (22, (-6, 10, 5)), (26, (-6, -3, 9)), (34, (0, 0, 0))])
doom("slam", [(0, ""), (6, "RA -170 0 10; LA -170 0 -10; BD -18; HD -14; UP 0 3 0"), (10, "RA -50; LA -50; BD 42; HD -20; WP 0 -4 0; LL -60; RL 34", "!"), (17, "~ BD 38"), (26, "")], fp=[(0, (0, 0, 0)), (6, (0, 9, 0)), (10, (-4, -5, 9)), (17, (-4, -5, 8)), (26, (0, 0, 0))])
doom("throw", [(0, ""), (5, "BD -8 -40; HD 0 40; RA -120 0 50; LA -60"), (8, "BD 18 34; HD -6 -34; RA -70 -16; LA 34 0 -12; LL -24; RL 20", "!"), (18, "")], fp=push(8, 9, 3, -5))

_sp = "math.clamp(q.modified_move_speed, 0, 1.2)"
_fall = "math.clamp(-q.vertical_speed * 3.4, -14, 78)"
live("suit.cloak",
     cloak_a=dict(r=[f"4 + 26 * {_sp} + {_fall} * .5 + math.sin(q.life_time * 55) * 1.6 + (q.is_sneaking ? 14 : 0)", "math.sin(q.life_time * 38) * 1.2", 0]),
     **{f"cloak_{k}": dict(r=[f"{b} + {m} * {_sp} + {_fall} * {f} + math.sin(q.life_time * 55 - {ph}) * ({a} + {g} * {_sp})", 0, "math.sin(q.life_time * 41) * 1.5" if k == "d" else 0]) for k, b, m, f, ph, a, g in (("b", 2, 10, .22, 45, 2, 4), ("c", 1, 8, .18, 90, 2.6, 7), ("d", 1, 6, .14, 135, 3.4, 10))},
     cloak_r=dict(r=[f"8 * {_sp}", 0, "-1.5 - math.sin(q.life_time * 60) * 1.2"]), cloak_l=dict(r=[f"8 * {_sp}", 0, "1.5 + math.sin(q.life_time * 60) * 1.2"]),
     skirt_f=dict(r=[f"-math.abs(math.cos(q.modified_distance_moved * 38.17)) * 38 * {_sp} - (q.is_riding ? 78 : 0)", 0, 0]), skirt_b=dict(r=[f"math.abs(math.cos(q.modified_distance_moved * 38.17)) * 34 * {_sp}", 0, 0]))
spin = dict(orb=dict(r=["math.sin(q.life_time * 60) * 14", "q.life_time * 90", 0], p=[0, "math.sin(q.life_time * 130) * .35", 0]), halo=dict(r=[0, "q.life_time * -140", 0]))
book = dict(halo=dict(r=[0, "q.life_time * 200", 0], p=[0, "math.sin(q.life_time * 130) * .5", 0]))
for n, o in (("", spin), ("book_", {**book, "orb": dict(r=[-64, 24, 14], p=[0, -1, 1])})): live(f"held.{n}first", focus=dict(p=[0, 0, 1]), **o)
for n, o in (("", spin), ("book_", {**book, "orb": dict(r=[0, 0, 0], p=[0, 1, -2])})): live(f"held.{n}third", gauntlet=dict(s=0), focus=dict(p=[0, 1.5, 0], s=.8), **o)

# =================================================================== HAAZARETH: silent, never still, never hurried
W = "haazareth"
bob = lambda p: f"math.sin(q.life_time * 70 + {p}) * 1.2 + 2.5"
_c = "v.glow"
cloth = dict(skirt_f=dict(r=[f"math.sin(q.life_time * 62) * 2.2 + 20 * {_sp}", 0, 0]), skirt_f2=dict(r=[f"math.sin(q.life_time * 62 - 60) * 4 + 16 * {_sp}", 0, 0]), skirt_b=dict(r=[f"math.sin(q.life_time * 58) * 2 + 26 * {_sp}", 0, 0]), skirt_b2=dict(r=[f"math.sin(q.life_time * 58 - 60) * 4.5 + 24 * {_sp}", 0, 0]),
             skirt_r=dict(r=[f"16 * {_sp}", 0, "2 + math.sin(q.life_time * 49) * 2"]), skirt_l=dict(r=[f"16 * {_sp}", 0, "-2 - math.sin(q.life_time * 49) * 2"]), cloak_a=dict(r=[f"4 + 20 * {_sp} + math.sin(q.life_time * 52) * 1.8 + 10 * {_c}", 0, 0]), cloak_b=dict(r=[f"3 + 18 * {_sp} + math.sin(q.life_time * 52 - 70) * 4 + 12 * {_c}", 0, 0]))
relics = {"orbit": dict(r=[0, "q.life_time * 55", 0], p=[0, f"math.sin(q.life_time * 80) * 1 + 3 * {_c}", 0], s=f"1 + .3 * {_c}"), **{f"relic{i}": dict(r=[0, "q.life_time * -130", "math.sin(q.life_time * 90 + %d) * 12" % (i * 90)], p=[0, f"math.sin(q.life_time * 100 + {i * 90}) * 1.6", 0]) for i in range(4)}}
foci = {k: dict(s=f"{_c} * (1 + math.sin(q.life_time * 500) * .14)", r=["q.life_time * 200", "q.life_time * 260", 0]) for k in ("rightFocus", "leftFocus")}
live(W + ".float_emerald", root=dict(p=[0, bob(0), 0]), **cloth, **relics, **foci)
live(W + ".float_amethyst", root=dict(p=[0, bob(120), 0]), **cloth, **relics, **foci, rightSpec=dict(s=_c), leftSpec=dict(s=_c))
live(W + ".float_heliodor", root=dict(p=[0, bob(240), 0]), **cloth, **foci, orbit=relics["orbit"], sun=dict(r=[0, 0, "q.life_time * 40"], s=f"1 + .06 * math.sin(q.life_time * 160) + .35 * {_c}"))
loop(W + ".idle_emerald", "RA -24 22 0; LA -24 -22 0; RF -52 30 0; LF -52 -30 0; HD 3", HD=(1, 5, 17, 0), BD=(2, 1.2, 33, 0))
loop(W + ".idle_amethyst", "RA -14 0 22; LA -14 0 -22; RF -58; LF -58; HD 4", HD=((1, 9, 23, 0), (2, 9, 31, 0)), RA=(0, 5, 66, 0), LA=(0, 5, 66, 90), RF=(0, 9, 91, 0), LF=(0, 9, 91, 90))
loop(W + ".idle_heliodor", "RA -38 0 14; RF -96; LA -6 0 -10; LF -22; HD -4", HD=(1, 6, 15, 0), RA=(0, 3, 44, 0), BD=(2, 1.2, 33, 0))
loop(W + ".battle", "BD 8 -8; HD -4 8; RA -46 10 26; RF -48; LA -58 -10 -18; LF -52", BD=((0, 1.5, 90, 0), (1, 5, 40, 0)), RA=((0, 6, 80, 0), (2, 4, 60, 0)), LA=((0, 6, 80, 100), (2, 4, 60, 90)), RF=(0, 8, 110, 0), LF=(0, 8, 110, 120))
live(W + ".glide", body=dict(r=[f"24 * {_sp}", 0, 0]), head=dict(r=[f"-16 * {_sp}", 0, 0]), rightArm=dict(r=[f"24 * {_sp}", 0, f"10 * {_sp}"]), leftArm=dict(r=[f"24 * {_sp}", 0, f"-10 * {_sp}"]))
w = lambda n, *a, **k: act(W, n, *a, **k)
w("arrive", [(0, "SC .05 1.7 .05; UP 0 -10 0; HD 40; RA 0 0 60; LA 0 0 -60"), (10, "SC 1.12 1.05 1.12; HD 40; RA -10 0 60; LA -10 0 -60; UP 0 4 0"), (16, "HD 32; RA -6 0 44; LA -6 0 -44; UP 0 3 0"), (22, "HD -10; RA -20 0 20; LA -20 0 -20"), (30, "")])
w("bow", [(0, ""), (11, "BD 38; HD 22; RA -24 46; RF -60; LA 20 0 -24"), (28, "~ BD 36"), (40, "")])
w("cast", [(0, ""), (6, "BD -10 -22; HD 0 22; RA 20 0 40; RF -96; LA -70 0 -10"), (11, "BD 14 24; HD -6 -24; RA -96 -10; RF 6; LA 24 0 -34", "!"), (16, "~ RA -88 -8; BD 10 18"), (24, "")])
w("cast2", [(0, ""), (6, "BD -10 22; HD 0 -22; LA 20 0 -40; LF -96; RA -70 0 10"), (11, "BD 14 -24; HD -6 24; LA -96 10; LF 6; RA 24 0 34", "!"), (16, "~ LA -88 8; BD 10 -18"), (24, "")])
w("conjure", [(0, ""), (5, "RA -90 -30; RF -30; LA -90 30; LF -30; BD 6"), (9, "RA -110 0 30; RF -20; LA -70 0 -30; LF -20; BD 2 10; HD -6"), (13, "RA -70 0 40; LA -110 0 -40; BD 2 -10; HD -6"), (17, "RA -96 6; LA -96 -6; BD 18; HD -12", "!"), (24, "~ BD 14"), (34, "")])
w("invoke", [(0, ""), (8, "BD 20; HD 22; RA -40 -30; RF -80; LA -40 30; LF -80; UP 0 -1 0"), (18, "BD -16; HD -20; RA -34 0 112; LA -34 0 -112; UP 0 6 0"), (21, "~ BD -18; RA -40 0 122; LA -40 0 -122", "!"), (32, "~ UP 0 5 0"), (44, "")])
w("channel", [(0, ""), (8, "RA -30 -40 96; RF 30; LA -30 40 -96; LF 30; HD -10; BD -6; UP 0 4 0"), (22, "~ RA -40 -40 108; LA -26 40 -92; HD -14; UP 0 6 0"), (36, "~ RA -26 -40 92; LA -40 40 -108; HD -8; UP 0 5 0"), (50, "~ RA -40 -40 108; LA -26 40 -92; HD -14; UP 0 6 0"), (58, "~ RA -100 -10 10; LA -100 10 -10; BD 16; HD -8", "!"), (68, "")])
w("spectral", [(0, "XR 0 0 70; XL 0 0 -70"), (8, "BD -14; XR 0 -30 20; XL 0 30 -20; YR 0 60; YL 0 -60; RA -20 0 60; LA -20 0 -60"), (17, "BD -18; XR -30 -20 30; XL -30 20 -30; YR 0 40; YL 0 -40; RA -30 0 90; LA -30 0 -90"), (20, "BD 24; HD -10; XR 0 -104 -6; XL 0 104 6; YR 0 -8; YL 0 8; RA -80 0 10; LA -80 0 -10", "!"), (26, "~ BD 18"), (34, "XR 0 0 70; XL 0 0 -70")])
w("beckon", [(0, ""), (6, "RA -88; RF -8; BD 0 10; HD 0 -8"), (12, "~ RF -70"), (18, "~ RF -10"), (26, "")])
w("shield", [(0, ""), (5, "RA -70 -44; RF -60; LA -70 44; LF -60; BD 12; HD 8"), (9, "RA -80 0 40; RF -10; LA -80 0 -40; LF -10; BD -8; HD -6", "!"), (18, "~ RA -74 0 34; LA -74 0 -34"), (26, "")])
# idle rites, one each: Emerald folds space between her palms, Amethyst counts on too many hands, Heliodor lifts the sun
w("rite", [(0, ""), (12, "RA -60 -24; RF -40; LA -60 24; LF -40; HD 12"), (24, "RA -60 6 14; RF -40; LA -60 -6 -14; LF -40; HD 6 6"), (36, "RA -84 -10; RF -30; LA -40 10; LF -60; HD 4 -8; BD 0 -8"), (48, "RA -40 -10; RF -60; LA -84 10; LF -30; HD 4 8; BD 0 8"), (60, "RA -120 0 20; LA -120 0 -20; HD -18; BD -8"), (74, "~ RA -126 0 26; LA -126 0 -26"), (90, "")])
w("hit", [(0, ""), (2, "BD -22 12; HD -26 -12; RA 24 0 30; LA 24 0 -30", "!"), (9, "")])
w("defeat", [(0, ""), (8, "BD -28; HD -32; RA -60 0 64; LA -60 0 -64; UP 0 6 0"), (22, "BD 42; HD 38; RA 10 0 30; LA 10 0 -30; UP 0 -4 0"), (36, "BD 60; HD 38; RA 20 0 10; LA 20 0 -10; UP 0 -16 0; SC .05 1.5 .05")], hold=True)

# =================================================================== SENTINEL (weighty: slow anticipation, hard stops)
S = "sentinel"
ph, sw = "q.modified_distance_moved * 15", "math.clamp(q.modified_move_speed * 2.4, 0, 1)"
live(S + ".idle", chest=dict(r=["math.sin(q.life_time * 40) * 1.2", 0, 0]), head=dict(r=[0, f"math.sin(q.life_time * 14) * 12 * (1 - {sw})", 0]), rightArm=dict(r=["-4 + math.sin(q.life_time * 40) * 2", 0, 5]), leftArm=dict(r=["-4 - math.sin(q.life_time * 40) * 2", 0, -5]), rightFore=dict(r=[-14, 0, 0]), leftFore=dict(r=[-14, 0, 0]), core=dict(s="1 + math.sin(q.life_time * 180) * .1"))
live(S + ".walk", root=dict(p=[0, f"-math.abs(math.sin({ph})) * 3.4 * {sw} + 1.5 * {sw}", 0], r=[0, 0, f"math.sin({ph}) * 2.4 * {sw}"]),
     rightLeg=dict(r=[f"math.sin({ph}) * 30 * {sw}", 0, 0]), leftLeg=dict(r=[f"-math.sin({ph}) * 30 * {sw}", 0, 0]), rightShin=dict(r=[f"math.clamp(math.cos({ph}) * -40, 0, 40) * {sw}", 0, 0]), leftShin=dict(r=[f"math.clamp(math.cos({ph}) * 40, 0, 40) * {sw}", 0, 0]),
     rightFoot=dict(r=[f"-math.sin({ph}) * 14 * {sw}", 0, 0]), leftFoot=dict(r=[f"math.sin({ph}) * 14 * {sw}", 0, 0]), rightArm=dict(r=[f"-math.sin({ph}) * 22 * {sw}", 0, 0]), leftArm=dict(r=[f"math.sin({ph}) * 22 * {sw}", 0, 0]), chest=dict(r=[f"5 * {sw}", f"math.sin({ph}) * 7 * {sw}", 0]))
live(S + ".dormant", head=dict(r=[24, 0, 0]), chest=dict(r=[10, 0, 0]), rightArm=dict(r=[-6, 0, 2]), leftArm=dict(r=[-6, 0, -2]), core=dict(s=.6))
g = lambda n, *a, **k: act(S, n, *a, **k)
g("rise", [(0, "UP 0 -150 0; CH 46; HD 40; RA -150 0 10; LA -120 0 -10", "!"), (8, "~ UP 0 -146 0"), (28, "UP 0 -86 0; CH 44; HD 40; RA -120 0 14; LA -90 0 -14; RL -20; RS 20"), (46, "UP 0 -16 0; CH 40; HD 38; RA -30 0 20; LA -30 0 -20; RL -50; RS 50"), (56, "UP 0 0 0; CH 10; HD 20"), (62, "CH -12; HD -16; RA -10 0 26; LA -10 0 -26; RF -40; LF -40"), (72, "")])
g("roar", [(0, ""), (12, "CH 16; HD 24; RA -20 0 10; LA -20 0 -10; RF -60; LF -60"), (18, "CH -14; HD -30; RA 6 0 44; LA 6 0 -44; RF -50; LF -50; UP 0 -2 0", "!"), (32, "~ CH -12; HD -26 8"), (46, "")])
g("blast", [(0, ""), (14, "RA -88; RF 8; RH -62; CH 0 12"), (20, "~ RA -92; CH 2 12"), (21, "~ RA -72; CH -7 18", "!"), (30, "~ RA -86; CH 0 12"), (42, "")])
g("eyebeam", [(0, ""), (14, "CH -12; HD -18; RA 18 0 24; LA 18 0 -24"), (20, "CH 16; HD 6 -16; RA 22 0 28; LA 22 0 -28"), (44, "~ HD 6 16"), (54, "")])
g("stomp", [(0, ""), (16, "RL -70; RS 66; UP 0 2 0; RT 0 0 -6; CH -10; RA -34 0 38; LA -34 0 -38"), (19, "~ RL -76; RS 70"), (22, "RL 4; UP 0 -5 0; RT 0 0 2; CH 20; RA 12 0 16; LA 12 0 -16", "!"), (28, "~ CH 14; UP 0 -3 0"), (42, "")])
g("smash", [(0, ""), (16, "CH -20 -26; RA -166 0 12; RF -44; LA -10 0 -16"), (19, "~ CH -22 -28; RA -172 0 12"), (22, "CH 46 14; RA -62; LA 32 0 -18; HI 14; HD -20; UP 0 -4 0", "!"), (30, "~ CH 42 12"), (42, "")])
g("sweep", [(0, ""), (15, "CH 6 -52; HD 0 36; RA -60 0 70; RF -10; LA -20 0 -20; HI 0 -10"), (19, "~ CH 6 -58"), (23, "CH 14 54; HD 0 -30; RA -72 0 10; RF -4; HI 0 14; LA 10 0 -40", "!"), (30, "~ CH 10 48"), (44, "")])
g("hit", [(0, ""), (2, "CH -10 8 3; HD -14 12", "!"), (6, "CH 4; HD 4"), (11, "")])
g("destroy", [(0, ""), (6, "CH -16 14; HD -34 22; RA -20 0 30; LA 10 0 -40"), (24, "UP 0 -26 0; RT 0 0 5; RL -46; LL -40; RS 92; LS 88; CH 22; HD 32; RA 20 0 24; LA 10 0 -30", "!"), (52, "~ UP 0 -30 0; RT 8 0 6; CH 30"), (66, "UP 0 -52 0; RT 84 0 10; RL -10; LL -14; RS 30; LS 26; HD -10 24; RA -90 0 30; LA -70 0 -36", "!"), (69, "~ RT 80 0 10", "!"), (72, "~ RT 84 0 10", "!")], hold=True)

# =================================================================== HEROES (shared rig)
H = "hero"
hp = "q.modified_distance_moved * 38"
live(H + ".look", head=dict(r=["math.clamp(q.target_x_rotation, -40, 40)", "q.target_y_rotation", 0]))
# Weight comes from the client entity (v.run), so these are written at full sprint.
live(H + ".run", root=dict(p=[0, f"math.abs(math.cos({hp})) * 1.8 - .6", 0]), body=dict(r=[16, f"math.cos({hp}) * -12", f"math.sin({hp}) * 2"]), head=dict(r=[-12, f"math.cos({hp}) * 8", 0]), rightLeg=dict(r=[f"math.cos({hp}) * 54 - 8", 0, 0]), leftLeg=dict(r=[f"-math.cos({hp}) * 54 - 8", 0, 0]),
     rightShin=dict(r=[f"14 + math.clamp(-math.sin({hp}) * 74, 0, 74)", 0, 0]), leftShin=dict(r=[f"14 + math.clamp(math.sin({hp}) * 74, 0, 74)", 0, 0]), rightArm=dict(r=[f"-math.cos({hp}) * 56 + 6", 0, 8]), leftArm=dict(r=[f"math.cos({hp}) * 56 + 6", 0, -8]), rightFore=dict(r=[-78, 0, 0]), leftFore=dict(r=[-78, 0, 0]))
fs = "math.clamp(q.modified_move_speed * 1.2, 0, 1)"
fly = lambda n, lean, s, **k: live(H + ".hover_" + n, root=dict(p=[0, "math.sin(q.life_time * 95) * 1.6", 0]), waist=dict(r=[f"{lean} * {fs}", 0, "math.sin(q.life_time * 50) * 3"]), head=dict(r=[f"{-lean * .8} * {fs}", 0, 0]), **{CODE[c][0]: dict(r=[(f"{num(v[0])} + math.sin(q.life_time * 95 + {i * 70}) * 4" if i < 6 else num(v[0])), num(v[1]), num(v[2])]) for i, (c, v) in enumerate(pose(s).items())})
fly("magneto", 26, "RA 8 0 34; LA 8 0 -34; RL 6 0 3; LL 22 0 -3; RF -26; LF -26; RS 6; LS 34")
fly("johnny", 64, "RA 26 0 18; LA 26 0 -18; RL 10 0 3; LL 18 0 -3; RF -10; LF -10; RS 10; LS 22")
fly("thor", 48, "RA -20 0 20; LA 14 0 -18; RL 8 0 2; LL 22 0 -2; RF -30; LF -20; RS 8; LS 30")
fly("sue", 30, "RA 6 0 24; LA 6 0 -24; RL 6 0 2; LL 16 0 -2; RF -30; LF -30; RS 8; LS 22")
fly("saffra", 52, "RA 4 0 62; LA 4 0 -62; RL 12 0 3; LL 24 0 -3; RF -16; LF -16; RS 14; LS 36")
B = dict(BD=(0, 1.6, 90, 0), RA=(0, 3, 90, 20), LA=(0, 3, 90, 60), WP=(1, .3, 90, 0)); C = dict(BD=(0, 1, 70, 0), RA=((0, 2, 70, 0), (2, 1, 50, 0)), LA=((0, 2, 70, 90), (2, 1, 50, 90)), HD=(1, 7, 19, 0))
CALM = dict(steve_rogers="RA -4 0 5; RF -14; LA -8 0 -10; LF -40; RL 0 0 4; LL 0 0 -4", thor="RA 6 0 8; RF -10; LA -30 24 -6; LF -84; RL -4 0 5; LL 6 0 -5", cyclops="RA -44 -34; RF -72 -10; LA -40 34; LF -78 10; RL 0 0 4; LL 0 0 -4", magneto="RA -10 0 10; RF -34; LA 10 0 -10; LF -20; RL 0 0 2; LL 4 0 -2",
            reed_richards="RA -62 -30; RF -84; LA -38 34; LF -70; RL -2 0 3; LL 4 0 -3; HD 6", sue_storm="RA 16 0 34; RF -72 -40; LA 16 0 -34; LF -72 40; RL -4 0 4; LL 4 0 -3", johnny_storm="RA -6 0 10; RF -20; LA -6 0 -10; LF -20; RL 0 0 4; LL 0 0 -4", ben_grimm="RA -46 -30; RF -66; LA -42 30; LF -70; RL 0 0 6; LL 0 0 -6",
            gambit="RA -34 0 16; RF -24; LA -30; LF -74; RL 6 0 6; LL -8 0 -3; BD -2 0 4", shuri="RA 22 0 14; RF -20; LA 22 0 -14; LF -20; RL 0 0 3; LL 0 0 -3",
            quellan="RA 0 0 9; RF -8; LA 0 0 -9; LF -8; RL 0 0 3; LL 0 0 -3; HD 4", brasswick="RA -38 0 10; RF -30; LA -14 0 -12; LF -40; RL 0 0 4; LL 0 0 -4", saffra_wren="RA 10 0 26; RF -70; LA 10 0 -26; LF -70; RL -6 0 6; LL 8 0 -3")
FIGHT = dict(steve_rogers="BD 10 20; HD -6 -20; LA -72 30; LF -34; RA 16 0 28; RF -58; RL 18 0 5; RS 18; LL -28 0 -4; LS 24; WP 0 -1 0", thor="BD 8 -14; HD -6 14; RA 10 0 30; RF -30; LA -56 10; LF -66; RL 18 0 6; RS 20; LL -26 0 -4; LS 22; WP 0 -1 0", cyclops="BD 4 -12; HD 0 12; RA -14 0 14; RF -44; LA 6 0 -14; LF -36; RL 14 0 4; RS 12; LL -16 0 -4; LS 14",
             magneto="BD 0 -10; HD 0 10; RA -70 0 14; RF -20; LA -10 0 -24; LF -50; RL 10 0 3; LL -10 0 -3", reed_richards="BD 6 -10; HD -4 10; RA -46 0 16; RF -40; LA -66 0 -8; LF -30; RL 14 0 5; RS 14; LL -20 0 -4; LS 18", sue_storm="BD 4 -8; HD -2 8; RA -60 10 20; RF -50; LA -70 -10 -14; LF -40; RL 12 0 4; RS 10; LL -14 0 -3; LS 12",
             johnny_storm="BD 6 -10; HD -4 10; RA -40 0 24; RF -70; LA -56 0 -14; LF -60; RL 14 0 4; LL -18 0 -4; LS 18", ben_grimm="BD 14 -10; HD -10 10; RA -44 0 26; RF -74; LA -56 0 -22; LF -70; RL 14 0 8; RS 14; LL -20 0 -8; LS 18; WP 0 -.6 0", gambit="BD 6 16; HD -4 -16; RA -56 0 40; RF -20; LA -40 0 -10; LF -84; RL 18 0 6; RS 18; LL -24 0 -3; LS 22; WP 0 -.8 0",
             shuri="BD 32 -12; HD -28 12; RA -34 0 44; RF -84; LA -40 0 -40; LF -84; RL 34 0 8; RS 44; LL -54 0 -6; LS 58; WP 0 -3 0",
             quellan="BD 8 0; HD -8; RA -20 0 34; RF -40; LA -20 0 -34; LF -40; RL 14 0 8; RS 16; LL -18 0 -8; LS 18; WP 0 -.6 0", brasswick="BD 6 22; HD -4 -22; LA -78 24; LF -30; RA -30 0 26; RF -40; RL 16 0 5; RS 16; LL -22 0 -4; LS 20; WP 0 -.8 0", saffra_wren="BD 14 -14; HD -10 14; RA -50 0 50; RF -50; LA -60 0 -36; LF -60; RL 20 0 5; RS 24; LL -30 0 -4; LS 34; WP 0 -1.2 0")
for k in CALM: loop(f"{H}.calm_{k}", CALM[k], **C); loop(f"{H}.fight_{k}", FIGHT[k], **B)

h = lambda n, *a, **k: act(H, n, *a, **k)
LAND = "UP 0 -5 0; BD 44; HD 18; RA -50; LA 44 0 -54; LL -82; LS 86; RL 12; RS 84"
h("arrive", [(0, LAND, "!"), (10, "~ BD 42; HD 20"), (16, "~ HD -36; BD 36"), (22, "UP 0 -2 0; BD 14; HD -12; LL -36; LS 40; RL 6; RS 30; RA -20; LA 10 0 -20"), (30, "")])
h("punch", [(0, ""), (6, "BD -8 -42; HD 0 40; RA 46 0 24; RF -96; LA -60; LF -30; LL -26; LS 20; RL 10"), (10, "~ BD -10 -46; RA 52 0 26"), (12, "BD 14 38; HD -8 -34; RA -94 -12; RF 6; LA 28 0 -20; LF -50; LL -34; LS 26; RL 28; RS 6; WP 0 -1 -2", "!"), (15, "~ BD 12 32"), (22, "")])
h("hook", [(0, ""), (6, "BD -4 40; HD 0 -38; LA 20 0 -70; LF -84; RA -56 20; RF -60; RL -20; RS 18"), (10, "~ BD -6 46"), (12, "BD 12 -44; HD -6 40; LA -84 30; LF -60; RA 16 0 24; RF -60; RL -28; RS 24; LL 24", "!"), (15, "~ BD 10 -38"), (22, "")])
h("uppercut", [(0, ""), (6, "BD 34 -24; HD -14 20; RA 30 0 14; RF -90; WP 0 -3 0; LL -50; LS 56; RL 20; RS 40"), (9, "~ BD 38 -28"), (12, "BD -20 24; HD -10 -20; RA -160 -6; RF -30; LA 30 0 -20; UP 0 4 0; LL -10; RL 16", "!"), (15, "~ UP 0 5 0"), (24, "")])
h("kick", [(0, ""), (6, "BD 10 -30; RA -20 0 40; LA -40 0 -30; RL 30; RS 70; LL -8; LS 14"), (10, "~ BD -4 -10; RL -40; RS 90"), (12, "BD -26 30; HD 14 -20; RL -104; RS 4; RA 30 0 50; LA -30 0 -60; LL 8; LS 10", "!"), (15, "~ RL -98"), (24, "")])
h("slam", [(0, ""), (9, "UP 0 4 0; BD -28; HD -16; RA -180 0 14; RF -44; LA -180 0 -14; LF -44; RL 14; RS 30"), (14, "~ UP 0 6 0; BD -32; RA -188 0 14; LA -188 0 -14"), (17, "BD 52; HD -24; RA -62; LA -62; LL -56; LS 52; RL 28; RS 16; WP 0 -3 0", "!"), (23, "~ BD 48"), (32, "")])
h("throw", [(0, ""), (7, "BD -12 -48; HD 0 44; RA -114 0 66; RF -70; LA -76; LL -30; LS 14; RL 14"), (10, "~ BD -14 -54"), (12, "BD 22 40; HD -8 -34; RA -78 -22; LA 34 0 -14; RL 30; LL -30; LS 30", "!"), (16, "~ BD 18 34; RA -50 -34"), (24, "")])
h("volley", [(0, ""), (8, "BD 0 -40; HD 0 36; RA -110 0 60; RF -60; LA -60"), (12, "BD 12 36; HD 0 -32; RA -84 -16; LA -100 0 -60; LF -60", "!"), (17, "BD 12 -36; HD 0 32; LA -84 16; RA -110 0 60; RF -60", "!"), (22, "BD 14 38; HD 0 -34; RA -84 -16; LA 20 0 -30", "!"), (32, "")])
h("cards", [(0, ""), (6, "BD 0 34; HD 0 -30; LA -60 40; LF -90; RA -10 0 30"), (10, "~ BD 0 40"), (12, "BD 8 -36; HD 0 32; LA -84 0 -40; LF -4; RA 10 0 40", "!"), (16, "~ LA -80 0 -56"), (26, "")])
h("cast", [(0, ""), (6, "BD -12; HD 6; RA -50 0 20; RF -96; LA -50 0 -20; LF -96; RL 10; LL -10"), (10, "BD 16; HD -10; RA -96; RF 4; LA -96; LF 4; RL 22; LL -24; LS 18", "!"), (18, "~ BD 12; RA -92; LA -92"), (26, "")])
h("beam", [(0, ""), (6, "BD -8 -10; HD 4 6; RA -130 -46; RF -64; LA 16 0 -24; LF -20; RL 14; LL -10"), (14, "~ BD -12 -10; VI 1.6"), (16, "~ BD 8 -8; HD 0 4; VI 2.4; RL 24; LL -20; LS 16", "!"), (38, "~ BD 10 -8"), (46, "VI 1")])
h("burst", [(0, "VI 1"), (8, "BD 16; HD 26; RA -30 0 30; RF -90; LA -30 0 -30; LF -90; VI 1.4"), (13, "BD -18; HD -14; RA 30 0 56; LA 30 0 -56; RL 20; LL -14; VI 2.6", "!"), (20, "~ BD -12"), (30, "VI 1")])
h("channel", [(0, ""), (10, "RA -152 0 34; LA -152 0 -34; BD -14; HD -18"), (24, "~ RA -160 0 26; LA -146 0 -40; HD -22"), (40, "~ RA -150 0 36; LA -158 0 -28"), (50, "")])
h("grip", [(0, ""), (6, "BD 4 16; HD 0 -14; RA -92 0 6; RF -4; LA -16 0 -34; LF -30; LL -14; RL 12"), (22, "~ RA -96 0 4; BD 8 20"), (38, "~ RA -126 0 4; BD -6 18; HD -14 -14"), (48, "~ RA -132 0 4; BD -8 18"), (52, "BD 26 28; HD -6 -24; RA -38 -20; LA 30 0 -40; LL -30; RL 24", "!"), (58, "~ BD 22 24"), (70, "")])
h("crush", [(0, ""), (8, "BD -4; HD -22; RA -100 0 60; LA -100 0 -60; RF -20; LF -20"), (30, "~ RA -104 0 40; LA -104 0 -40; BD -8; HD -26"), (36, "BD 10; HD -16; RA -96 -20; LA -96 20; RF -40; LF -40", "!"), (46, "~ BD 8"), (56, "")])
h("stretch", [(0, "HS 1; ST 1 1 1"), (8, "BD -8 -36; HD 0 30; RA 34 0 14; RF -70; LA -50; HS 1; ST 1 1 1"), (11, "~ BD -10 -40"), (13, "BD 10 26; HD -4 -22; RA -90; HP 0 -92 0; HS 2.1 1.7 2.1; ST 1 66 1; LA 24 0 -20; LL -22; RL 20", "!"), (18, "~ BD 8 22", "!"), (23, "RA -90; HS 1; ST 1 1 1", "!"), (30, "HS 1; ST 1 1 1")])
h("whip", [(0, "HS 1; ST 1 1 1"), (7, "RT 0 -50; RA -10 0 86; BD 8; LA -20 0 -40; HS 1; ST 1 1 1"), (10, "~ RT 0 -30; HP 0 -60 0; HS 2 1.6 2; ST 1 44 1", "!"), (12, "~ RT 0 150", "!"), (15, "~ RT 0 330", "!"), (19, "RT 0 360; RA -10 0 50; HS 1; ST 1 1 1", "!"), (26, "RT 0 360; HS 1; ST 1 1 1")])
h("guard", [(0, ""), (3, "BD 14 22; HD -6 -20; LA -88 36; LF -30; RA 20 0 30; RF -50; LL -28; LS 30; RL 22; WP 0 -1.5 0", "!"), (26, "~ BD 12 22"), (32, "")])
h("spin", [(0, ""), (8, "RT 0 -48; BD 12; RA -46 0 76; LA -30 0 -50; WP 0 -1 0; LL -20; RL 20"), (10, "~ RT 0 -54", "!"), (12, "~ RT 0 160; RA -24 0 88; LA -24 0 -76", "!"), (16, "~ RT 0 380", "!"), (19, "~ RT 0 366"), (26, "RT 0 360")])
h("pounce", [(0, "BD 20; RA 30 0 20; LA 30 0 -20; RL 20; RS 30", "!"), (4, "WA 20; BD -14; RA -150 0 36; LA -150 0 -36; RL 44; RS 20; LL -20; LS 70"), (10, "WA 34; BD -8; RA -170 0 24; RF -40; LA -120 0 -40; RL 50; RS 34; LL -40; LS 90"), (15, "UP 0 -4 0; BD 42; HD -20; RA -50; LA 36 0 -46; LL -76; LS 80; RL 16; RS 74", "!"), (20, "~ BD 38"), (28, "")])
h("vault", [(0, "BD 20; RA -80; LA -80; RL 20", "!"), (5, "WA 60; UP 0 9 0; BD -10; RA -160; LA -160; RL 60; RS 30; LL 40; LS 60"), (9, "WA 200; UP 0 12 0; BD 10; RA -170 0 20; LA -170 0 -20; RL -30; LL -40; LS 40", "!"), (13, "WA 360; BD 46; RA -60; LA -60; LL -70; LS 70; RL 20; RS 60; UP 0 -4 0", "!"), (18, "~ BD 40"), (26, "WA 360")])
h("rush", [(0, ""), (5, "UP 0 -2 0; BD 34 20; HD -24 -18; LA -86 40; LF -50; RA 34 0 20; RF -80; LL -50; LS 60; RL 34; RS 30"), (12, "~ BD 38 24"), (15, "BD 44 28; HD -34 -24; LA -92 44; LF -40; RA 50 0 16; RF -80", "!"), (28, "~ BD 40 26"), (38, "")])
h("ascend", [(0, ""), (12, "UP 0 10 0; RA -20 0 84; LA -20 0 -84; HD -36; BD -14; RL 10; LL 24; LS 30"), (40, "~ UP 0 14 0; RA -30 0 104; LA -30 0 -104; HD -42"), (44, "~ RA -60 0 40; LA -60 0 -40; HD 6; BD 20", "!"), (60, "")])
h("claw", [(0, ""), (7, "BD 10 -36; HD -6 34; RA -60 0 70; RF -70; LA -50 0 -30; LF -80; LL -36; LS 40; WP 0 -2 0"), (11, "~ BD 20 36; HD -10 -32; RA -70 -40; RF -10; LA -40 0 -60", "!"), (16, "~ BD 20 -36; HD -10 32; LA -70 40; LF -10; RA -60 0 70; RF -70", "!"), (21, "~ BD 30 0; HD -20; RA -60 -30; LA -60 30; RF -10; LF -10; UP 0 0 -2", "!"), (30, "")])
h("rally", [(0, ""), (8, "BD 10; HD 10; RA -30 0 20; RF -80"), (12, "BD -10; HD -20; RA -178 0 10; LA 10 0 -34; RL 8 0 6; LL -8 0 -6; UP 0 1 0", "!"), (26, "~ RA -172 0 12"), (34, "")])
h("boost", [(0, ""), (8, "UP 0 -4 0; BD 34; HD -10; RA -50 -20; LA -50 20; LL -70; LS 80; RL -30; RS 70"), (12, "BD -22; HD -26; RA -168 0 10; LA -168 0 -10; UP 0 2 0; RL 8", "!"), (18, "~ BD -16"), (28, "")])
h("catch", [(0, ""), (3, "RA -150 0 20; BD -6 10; HD -16", "!"), (6, "RA -120 0 40; BD -10 -16", "!"), (16, "")])
h("summon", [(0, ""), (8, "RA -170 0 24; LA 20 0 -30; HD -30; BD -12"), (14, "~ RA -178 0 20", "!"), (28, "~ BD -14"), (38, "")])
h("hurt", [(0, ""), (2, "BD -20 14; HD -24 -10; RA 10 0 24; LA 10 0 -24; RL -8", "!"), (9, "")])
h("stagger", [(0, ""), (6, "UP 0 -4.6 0; BD 38; HD 26; RL 4; RS 84; LL -76; LS 78; RA -50; LA 20 0 -30", "!"), (14, "~ BD 34; HD 20 8"), (24, "~ BD 36; HD 16 -6"), (36, "")])
h("defeat", [(0, "BD -24; HD -30; RA 20 0 50; LA 20 0 -50", "!"), (10, "UP 0 -4.6 0; BD 32; HD 28; RL 4; RS 84; LL -10; LS 96; RA -10 0 10; LA -10 0 -10"), (26, "~ BD 40; HD 34"), (36, "UP 0 -9 0; RT 84; HD -8 30; RL 4; RS 10; LL -6; LS 18; RA -150 0 20; LA -20 0 -40", "!"), (38, "~ RT 80", "!"), (41, "~ RT 84", "!")], hold=True)
h("talk", [(0, ""), (8, "RA -46 0 24; RF -50; HD -4 0 3; BD -2 6"), (16, "~ RA -58 0 34; RF -34; HD 4 6"), (24, "~ RA -40 0 14; RF -66; HD -4 -4"), (32, "~ RA -54 0 28; RF -40; HD 3 2"), (42, "")])
h("point", [(0, ""), (6, "BD 0 -20; HD 0 18; RA -40 0 20; RF -80"), (9, "BD 4 16; HD -2 -14; RA -92; RF 0; LA 6 0 -12; LL -10; RL 8", "!"), (28, "~ RA -89"), (38, "")])
h("defy", [(0, ""), (8, "RA -80 -10 10; RF -92; HD 8; BD 6 -8"), (14, "~ RA -86 -14 10; RF -100; HD -6", "!"), (22, "~ RA -82 -12 10; HD 4"), (30, "~ RA -88 -14 10; HD -4", "!"), (42, "")])
SIG = dict(steve_rogers=[(0, ""), (8, "BD 10 24; LA -80 40; LF -40; RA 30 0 30"), (14, "BD -4 -10; HD -8 8; RA -140 0 30; LA -40 0 -40; LF -60; RL 8 0 8; LL -8 0 -8", "!"), (34, "~ RA -134 0 32"), (46, "")],
           thor=[(0, ""), (8, "RA -40 0 30; RF -60; BD 10"), (14, "RA -178 0 14; HD -26; BD -14; LA 20 0 -44; RL 4 0 8; LL -4 0 -8", "!"), (36, "~ HD -30"), (48, "")],
           cyclops=[(0, ""), (8, "RA -132 -46; RF -66; HD 12; BD 4"), (22, "~ HD -4; BD -4 -8; LA 10 0 -20"), (40, "~ HD -6"), (48, "")],
           magneto=[(0, ""), (12, "UP 0 4 0; RA -30 0 70; LA -30 0 -70; RF -30; LF -30; HD 8"), (32, "~ UP 0 6 0; RA -50 0 88; LA -50 0 -88; HD -10"), (50, "")],
           reed_richards=[(0, "HS 1; ST 1 1 1"), (10, "RA -92; HD 0 -10; BD 0 14; HS 1; ST 1 1 1"), (16, "~ HP 0 -30 0; HS 1.6; ST 1 22 1", "!"), (26, "~ RA -120 0 20; HP 0 -36 0; ST 1 26 1"), (36, "RA -60; HS 1; ST 1 1 1", "!"), (46, "HS 1; ST 1 1 1")],
           sue_storm=[(0, ""), (10, "RA -60 -30; RF -40; LA -60 30; LF -40; HD 6"), (18, "RA -70 0 60; LA -70 0 -60; RF -10; LF -10; BD -8; HD -10", "!"), (34, "~ RA -76 0 66; LA -76 0 -66"), (46, "")],
           johnny_storm=[(0, ""), (8, "BD 18; RA -30 0 -10; LA -30 0 10; RF -80; LF -80; HD 16"), (13, "BD -18; HD -26; RA 10 0 80; LA 10 0 -80; UP 0 5 0; RL 10; LL 20; LS 30", "!"), (34, "~ UP 0 7 0"), (46, "")],
           ben_grimm=[(0, ""), (8, "RA -60 -50; RF -70; LA -76 34; LF -50; BD 10"), (11, "~ RA -66 -10 20; RF -84"), (14, "~ RA -62 -52; RF -66", "!"), (20, "~ RA -66 -10 20; RF -84"), (23, "~ RA -62 -52; RF -66", "!"), (34, "~ HD -8; BD 6"), (46, "")],
           gambit=[(0, ""), (8, "RA -90 0 40; RF -20; LA -60; LF -90; HD 6"), (12, "~ RH 0 0 180", "!"), (16, "~ RH 0 0 360", "!"), (22, "RA -30 0 24; LA -84 0 -10; LF -30; HD -4 -8; BD -4 -8; RL 6 0 6"), (36, "~ LA -88 0 -14"), (48, "")],
           shuri=[(0, ""), (8, "RA -60 0 40; RF -60; LA -60 0 -40; LF -60; BD 8"), (13, "RA -74 -44; RF -50; LA -74 44; LF -50; HD -6; BD -4", "!"), (36, "~ HD -8"), (46, "")],
           quellan=[(0, ""), (12, "HD 24; BD 10; RA -30 -30; RF -90; LA -30 30; LF -90"), (22, "HD -10; BD -8; RA -10 0 50; LA -10 0 -50; UP 0 3 0", "!"), (38, "~ UP 0 4 0"), (48, "")],
           brasswick=[(0, ""), (9, "RA -150 0 16; RF -10; HD -14; LA 10 0 -24"), (20, "~ RT 0 40"), (32, "~ RT 0 -40"), (48, "")],
           saffra_wren=[(0, ""), (8, "BD 24; RA 20 0 40; LA 20 0 -40; UP 0 -2 0; LL -40; LS 50; RL 10; RS 40"), (13, "RT 0 180; UP 0 9 0; RA -20 0 88; LA -20 0 -88", "!"), (20, "RT 0 360; UP 0 0 0; RA -84 0 12; LA 20 0 -30", "!"), (34, "RT 0 360; RA -88 0 14; LA 20 0 -30"), (48, "RT 0 360")])
for k, v in SIG.items(): h("sig_" + k, v, as_="sig")
ACTS[H]["sig"] = (ACTS[H]["sig"][0], 48)

for k, segs in dict(thor="abc", magneto="abc", reed_richards="a", gambit="ab").items():
    tail = {}
    if k in ("reed_richards", "gambit"):
        for s, sg in (("r", 1), ("l", -1)):
            tail["tail_" + s] = dict(r=[f"math.clamp({sg} * math.cos({hp}), -.4, 1) * 34 * v.run + 8 * v.air", 0, f"{2 * sg} + math.sin(q.life_time * 50) * 1.5"])
            if k == "gambit": tail["tail2_" + s] = dict(r=[f"14 * v.run + math.sin(q.life_time * 60 - 40) * 3", 0, 0])
    live(f"{H}.cloth_{k}", **{f"cape_{c}": dict(r=[f"{(5, 3, 2)[i]} + {(34, 14, 10)[i]} * math.max(v.run, v.air * {fs}) + math.clamp(-q.vertical_speed * 3, -8, 50) * {(.6, .25, .15)[i]} + math.sin(q.life_time * 60 - {i * 55}) * ({2 + i} + {5 + 2 * i} * v.run)", 0, 0]) for i, c in enumerate(segs)}, **tail)
live(H + ".panes", **{f"pane{i}": dict(p=[f"{(-1, 1)[i % 2]} * (1 - q.health / q.max_health) * {5 + i} + math.sin(q.life_time * {60 + i * 9}) * (.3 + (1 - q.health / q.max_health))", f"(1 - q.health / q.max_health) * {4 + i % 3 * 2} + math.cos(q.life_time * {50 + i * 7}) * .5", f"(1 - q.health / q.max_health) * {(2, 2, 3, 3, 5, 5)[i]}"], r=[f"math.sin(q.life_time * {70 + i * 11}) * (3 + 16 * (1 - q.health / q.max_health))", 0, f"v.glow * {(20, -20)[i % 2]}"]) for i in range(6)})
live(H + ".kite", kite_r=dict(r=[0, f"-12 - 34 * (1 - v.air) + math.sin(q.life_time * 300) * 6 * v.air", "-14 * v.air"], s="1 + v.air * .5"), kite_l=dict(r=[0, f"12 + 34 * (1 - v.air) - math.sin(q.life_time * 300) * 6 * v.air", "14 * v.air"], s="1 + v.air * .5"), cape_a=dict(r=[f"8 + 60 * math.max(v.run, v.air * {fs}) + math.sin(q.life_time * 200) * 6", 0, 0]), cape_b=dict(r=["6 + math.sin(q.life_time * 200 - 60) * 12", 0, 0]))
live(H + ".coat", cape_a=dict(r=[f"6 * v.run + math.sin(q.life_time * 50) * 1.2", 0, 0]), lantern=dict(r=["math.sin(q.life_time * 80) * 2", 0, 0]))
live(H + ".scrap", **{f"scrap{i}": dict(r=[0, f"q.life_time * {90 + i * 11}", 0], p=[0, f"math.sin(q.life_time * {100 + i * 13}) * 2", 0], s="v.glow") for i in range(6)})
live(H + ".odin", odinforce=dict(r=[0, "q.life_time * 140", 0], s="v.glow * (1 + math.sin(q.life_time * 400) * .1)"))
live(H + ".flames", **{f"flame{i}": dict(r=[f"math.sin(q.life_time * {500 + i * 60}) * 9", 0, f"math.cos(q.life_time * {430 + i * 70}) * 8"], s=[1, f"1 + math.sin(q.life_time * {620 + i * 90}) * .25 + .8 * v.glow", 1]) for i in range(6)})

G = "guard"
loop(G + ".calm", "RA -36 0 6; RF -30; RH 62; LA 4 0 -4; LF -8; RL 0 0 3; LL 0 0 -3", BD=(0, 1, 70, 0), HD=(1, 10, 17, 0))
loop(G + ".fight", "BD 8 -24; HD -4 24; RA -50 -10 14; RF -50; RH 96; LA -70 20; LF -40; RL 18 0 4; RS 16; LL -24 0 -3; LS 22; WP 0 -1 0", BD=(0, 1.6, 90, 0), RA=(0, 3, 90, 0), LA=(0, 3, 90, 60))
act(G, "thrust", [(0, ""), (6, "BD 4 -44; HD 0 40; RA 20 0 20; RF -80; RH 60; LA -70 20"), (10, "BD 20 34; HD -8 -30; RA -86 -10; RF -6; RH 92; LA 20 0 -20; LL -34; LS 28; RL 26", "!"), (14, "~ BD 16 28"), (22, "")])
act(G, "salute", [(0, ""), (6, "LA -70 50; LF -92; HD 6; BD 4"), (30, "~ HD 4"), (40, "")])
act(G, "hurt", [(0, ""), (2, "BD -20 12; HD -20 -10; LA 14 0 -24", "!"), (9, "")])

# =================================================================== vehicles, FX, projectiles
live("vehicle.hover", hull=dict(r=["q.property('doom:pitch')", 0, "q.property('doom:bank') + math.sin(q.life_time * 40) * 1.2"], p=[0, "math.sin(q.life_time * 80) * .8", 0]), ramp=dict(r=["v.ramp * v.ramp_angle", 0, 0]), rotor_r=dict(r=[0, "q.life_time * 1900", 0]), rotor_l=dict(r=[0, "q.life_time * -1900", 0]), fan_r=dict(r=["q.property('doom:pitch') * -.8", 0, 0]), fan_l=dict(r=["q.property('doom:pitch') * -.8", 0, 0]),
     **{k: dict(s=[f"v.thrust * (1 + math.sin(q.life_time * {1300 + i * 170}) * .12)", f"v.thrust * (1 + math.sin(q.life_time * {1700 + i * 190}) * .25)", f"v.thrust * (1 + math.sin(q.life_time * {1500 + i * 130}) * .2)"]) for i, k in enumerate(("flame_r", "flame_l", "jet_r", "jet_l"))})
F = "fx."
live(F + "scale", root=dict(s="q.property('doom:radius')"))
live(F + "telegraph", ring_a=dict(r=[0, "q.life_time * 25", 0], s="1 - .06 * math.abs(math.sin(q.life_time * 540))"))
live(F + "sigil", ring_a=dict(r=[0, "q.life_time * 40", 0], s="math.clamp(q.life_time * 3, 0, 1)"), ring_b=dict(r=[0, "q.life_time * -75", 0], s="math.clamp(q.life_time * 3 - .4, 0, 1)"))
live(F + "portal", ring_a=dict(r=[0, 0, "q.life_time * 45"], s="math.clamp(q.life_time * 3.4, 0, 1)"), core=dict(r=[0, 0, "q.life_time * -260"], s="math.clamp(q.life_time * 2.6 - .3, 0, 1)"))
live(F + "dome", root=dict(r=[0, "q.life_time * 12", 0]), cap=dict(p=[0, "math.sin(q.life_time * 90) * .3", 0]))
live(F + "incursion", ring_a=dict(r=["q.life_time * 70", "q.life_time * 40", 0]), ring_b=dict(r=["q.life_time * -55", 0, "q.life_time * 85"]), core=dict(r=[0, "q.life_time * 200", "q.life_time * 120"], s="1 + math.sin(q.life_time * 300) * .12"))
live(F + "beam", root=dict(r=["q.property('doom:pitch')", "q.property('doom:yaw') - q.body_y_rotation", 0], s=["q.property('doom:radius')", "q.property('doom:radius')", "q.property('doom:length')"]), ring_a=dict(r=[0, 0, "q.life_time * 900"]), core=dict(r=[0, 0, "q.life_time * -500"], s=["1 + math.sin(q.life_time * 2400) * .2", "1 + math.sin(q.life_time * 2400) * .2", 1]))
live(F + "spin_y", root=dict(r=[0, "q.life_time * 1080", 0]))
live(F + "tumble", root=dict(r=["q.life_time * -900", 0, 0]))
live(F + "aim", root=dict(r=["-q.target_x_rotation", 0, 0]))


def controller(ident, fam, names, special=None):
    """One act at a time: `none` -> act (plays once per new value of doom:act) -> `none`, blended both ways."""
    st = {"none": {"transitions": [{n: f"math.mod(q.property('doom:act'), 64) == {ACTS[fam][n][0]} && q.property('doom:act') != v.act"} for n in names], "blend_transition": .1}}
    for n in names:
        held = A[f"animation.doom.{fam}.{(special or {}).get(n, n)}"].get("loop") == "hold_on_last_frame"
        st[n] = {"animations": [n], "on_entry": ["v.act = q.property('doom:act'); v.busy_to = 1;"], "on_exit": ["v.busy_to = 0;"], "blend_transition": .18,
                 "transitions": [{"none": "q.property('doom:act') != v.act && q.property('doom:act') != 0" + ("" if held else " || q.any_animation_finished")}]}
    return {f"controller.animation.doom.{ident}": {"initial_state": "none", "states": st}}


def build():
    groups = {}
    for k, v in A.items(): groups.setdefault(k.split(".")[2], {})[k] = v
    d = os.path.join(RP, "animations"); os.makedirs(d, exist_ok=True)
    for f in os.listdir(d): os.unlink(os.path.join(d, f))
    for g, x in groups.items(): write_json(os.path.join(d, f"{g}.animation.json"), {"format_version": "1.8.0", "animations": x})
    with open(os.path.join(BP, "scripts/core/acts.js"), "w") as f:
        f.write("// Generated by tools/gen/anims.py: act name -> [slot in doom:act, length in ticks].\n/** @type {Record<string, [number, number]>} */\nexport const ACTS = {\n" + "".join(f'  "{fam}.{n}": [{i}, {t}],\n' for fam, L in ACTS.items() for n, (i, t) in L.items()) + "};\n")


if __name__ == "__main__":
    build()
