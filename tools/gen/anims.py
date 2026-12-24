"""All animations. Angles in degrees; negative X raises an arm forward."""
from core import RP, write_json
import os

A = {}


def anim(name, length=None, loop=False, hold=False, **bones):
    a = {}
    if loop:
        a["loop"] = True
    elif hold:
        a["loop"] = "hold_on_last_frame"
    if length:
        a["animation_length"] = length
    a["bones"] = {}
    for b, ch in bones.items():
        o = {}
        for k, v in ch.items():
            key = {"r": "rotation", "p": "position", "s": "scale"}[k]
            o[key] = {f"{t:g}" if t != int(t) else f"{t:.1f}": x for t, x in v.items()} if isinstance(v, dict) else v
        a["bones"][b] = o
    A["animation.doom." + name] = a


def smooth(d):
    """Catmull-Rom keys for follow-through; contact frames stay linear for snap."""
    return {t: {"post": v, "lerp_mode": "catmullrom"} for t, v in d.items()}


Z = [0, 0, 0]
# =================================================================== DOOM (plays on the player's own skeleton)
P = "player."
anim(P + "don", 2.6, body=dict(r={0: Z, .5: [14, 0, 0], 1.2: [-14, 0, 0], 2.1: [-6, 0, 0], 2.6: Z}), head=dict(r={0: Z, .5: [26, 0, 0], 1.2: [-26, 0, 0], 2.1: [-4, 0, 0], 2.6: Z}),
     rightArm=dict(r={0: Z, .5: [-30, 0, -10], 1.2: [-20, 0, 82], 2.1: [-8, 0, 30], 2.6: Z}), leftArm=dict(r={0: Z, .5: [-30, 0, 10], 1.2: [-20, 0, -82], 2.1: [-8, 0, -30], 2.6: Z}),
     rightLeg=dict(r={0: Z, 1.2: [6, 0, 6], 2.6: Z}), leftLeg=dict(r={0: Z, 1.2: [-6, 0, -6], 2.6: Z}))
anim(P + "ray", loop=True, rightArm=dict(r=["-88 + math.sin(q.life_time * 1300) * 1.2", "-6", "0"]), leftArm=dict(r=["18", "0", "-14"]), body=dict(r=[0, "10", 0]), head=dict(r=["4", "-10", "0"]))
anim(P + "repulse", .7, rightArm=dict(r={0: Z, .14: [-52, -34, 0], .24: [-94, 12, 0], .42: [-90, 10, 0], .7: Z}), leftArm=dict(r={0: Z, .14: [-52, 34, 0], .24: [-94, -12, 0], .42: [-90, -10, 0], .7: Z}),
     body=dict(r={0: Z, .14: [-12, 0, 0], .24: [16, 0, 0], .7: Z}), rightLeg=dict(r={0: Z, .24: [22, 0, 0], .7: Z}), leftLeg=dict(r={0: Z, .24: [-18, 0, 0], .7: Z}))
anim(P + "missiles", .9, leftArm=dict(r={0: Z, .18: [-100, -8, 0], .3: [-86, -8, 0], .42: [-100, -8, 0], .54: [-86, -8, 0], .66: [-100, -8, 0], .9: Z}), rightArm=dict(r={0: Z, .2: [-46, -40, 0], .7: [-46, -40, 0], .9: Z}),
     body=dict(r={0: Z, .2: [6, 18, 0], .7: [6, 18, 0], .9: Z}), head=dict(r={0: Z, .2: [0, -18, 0], .7: [0, -18, 0], .9: Z}))
anim(P + "halt", .85, rightArm=dict(r={0: Z, .08: [-98, -10, 0], .6: [-98, -10, 0], .85: Z}), leftArm=dict(r={0: Z, .1: [10, 0, -10], .6: [10, 0, -10], .85: Z}), head=dict(r={0: Z, .1: [6, 0, 0], .6: [6, 0, 0], .85: Z}))
anim(P + "ward", .8, rightArm=dict(r={0: Z, .16: [-70, -46, 0], .4: [-60, 30, 44], .8: Z}), leftArm=dict(r={0: Z, .16: [-70, 46, 0], .4: [-60, -30, -44], .8: Z}), body=dict(r={0: Z, .16: [10, 0, 0], .4: [-6, 0, 0], .8: Z}))
anim(P + "unmake", 1.2, rightArm=dict(r={0: Z, .4: [-168, 0, 14], .55: [-172, 0, 14], .7: [-40, 0, 66], 1.2: Z}), leftArm=dict(r={0: Z, .4: [-168, 0, -14], .55: [-172, 0, -14], .7: [-40, 0, -66], 1.2: Z}),
     head=dict(r={0: Z, .45: [-24, 0, 0], .7: [12, 0, 0], 1.2: Z}), body=dict(r={0: Z, .45: [-12, 0, 0], .7: [12, 0, 0], 1.2: Z}))
anim(P + "step", .5, body=dict(r={0: Z, .16: [22, 40, 0], .5: Z}), rightArm=dict(r={0: Z, .16: [-60, -60, 0], .5: Z}), leftArm=dict(r={0: Z, .16: [40, 0, -30], .5: Z}))
# Movie staging: hand reaches toward the ground, then the Sentinels rise as the arm sweeps up.
anim(P + "raise", 3.2, waist=dict(p={0: Z, .5: [0, -4.5, 0], 1.5: [0, -4.5, 0], 2.2: Z, 3.2: Z}), body=dict(r={0: Z, .5: [34, 0, 0], 1.5: [36, 0, 0], 2.2: [-12, 0, 0], 2.9: [-8, 0, 0], 3.2: Z}),
     head=dict(r={0: Z, .5: [-20, 0, 0], 1.5: [-34, 0, 0], 2.2: [-10, 0, 0], 3.2: Z}), rightArm=dict(r={0: Z, .5: [-52, 0, 0], 1.5: [-56, 0, 0], 2.2: [-158, 0, 12], 2.9: [-164, 0, 12], 3.2: Z}),
     leftArm=dict(r={0: Z, .5: [24, 0, -12], 1.5: [24, 0, -14], 2.2: [-30, 0, -40], 2.9: [-30, 0, -40], 3.2: Z}), rightLeg=dict(r={0: Z, .5: [40, 0, 0], 1.5: [40, 0, 0], 2.2: Z}, p={0: Z, .5: [0, 0, 1], 1.5: [0, 0, 1], 2.2: Z}),
     leftLeg=dict(r={0: Z, .5: [-62, 0, 0], 1.5: [-62, 0, 0], 2.2: Z}))
anim(P + "incursion", 3.6, root=dict(p={0: Z, 1: [0, 10, 0], 3: [0, 12, 0], 3.6: Z}), rightArm=dict(r={0: Z, 1: [-20, 0, 96], 2.8: [-30, 0, 110], 3: [-80, 0, 20], 3.6: Z}), leftArm=dict(r={0: Z, 1: [-20, 0, -96], 2.8: [-30, 0, -110], 3: [-80, 0, -20], 3.6: Z}),
     head=dict(r={0: Z, 1: [-34, 0, 0], 2.8: [-38, 0, 0], 3: [10, 0, 0], 3.6: Z}), rightLeg=dict(r={0: Z, 1: [10, 0, 0], 3.6: Z}), leftLeg=dict(r={0: Z, 1: [22, 0, 0], 3.6: Z}))
anim(P + "fly", loop=True, waist=dict(r=["12 + 46 * math.clamp(q.ground_speed / 14, 0, 1)", 0, 0], p=[0, "math.sin(q.life_time * 130) * .7", 0]),
     head=dict(r=["-8 - 34 * math.clamp(q.ground_speed / 14, 0, 1)", 0, 0]), rightArm=dict(r=["14 + 12 * math.sin(q.life_time * 90)", 0, 16]), leftArm=dict(r=["14 + 12 * math.cos(q.life_time * 90)", 0, -16]),
     rightLeg=dict(r=["4 + math.sin(q.life_time * 110) * 4", 0, 2]), leftLeg=dict(r=["16 + math.cos(q.life_time * 110) * 4", 0, -2]))
anim(P + "land", .7, waist=dict(p={0: [0, -5, 0], .3: [0, -5, 0], .7: Z}), body=dict(r={0: [30, 0, 0], .3: [32, 0, 0], .7: Z}), rightArm=dict(r={0: [-46, 0, 0], .3: [-46, 0, 0], .7: Z}), leftArm=dict(r={0: [40, 0, -30], .3: [40, 0, -30], .7: Z}),
     leftLeg=dict(r={0: [-60, 0, 0], .3: [-60, 0, 0], .7: Z}), rightLeg=dict(r={0: [36, 0, 0], .3: [36, 0, 0], .7: Z}))
anim(P + "stagger", .6, body=dict(r={0: Z, .1: [-22, 8, 0], .6: Z}), head=dict(r={0: Z, .1: [-28, 14, 0], .6: Z}), rightArm=dict(r={0: Z, .1: [30, 0, 40], .6: Z}), leftArm=dict(r={0: Z, .1: [20, 0, -44], .6: Z}))
anim(P + "victory", 3.5, body=dict(r={0: Z, .6: [-6, 0, 0], 3: [-6, 0, 0], 3.5: Z}), head=dict(r={0: Z, .6: [-12, 0, 0], 3: [-12, 0, 0], 3.5: Z}), rightArm=dict(r={0: Z, .6: [-120, 0, 24], 1: [-170, 0, 8], 3: [-170, 0, 8], 3.5: Z}), leftArm=dict(r={0: Z, .6: [10, 0, -30], 3: [10, 0, -30], 3.5: Z}))
anim(P + "command", .9, rightArm=dict(r={0: Z, .2: [-96, 0, 0], .6: [-92, 0, 0], .9: Z}), head=dict(r={0: Z, .2: [-4, 0, 0], .9: Z}))

# ---- suit cloth: driven by movement, falling and flight so the cloak never hangs rigid
_sp = "math.clamp(q.modified_move_speed, 0, 1.2)"
_fall = "math.clamp(-q.vertical_speed * 3.4, -14, 78)"
anim("suit.cloak", loop=True,
     cloak_a=dict(r=[f"3 + 26 * {_sp} + {_fall} * .55 + math.sin(q.life_time * 55) * 1.6 + (q.is_sneaking ? 14 : 0)", f"math.sin(q.life_time * 38) * 1.2", 0]),
     cloak_b=dict(r=[f"2 + 14 * {_sp} + {_fall} * .3 + math.sin(q.life_time * 55 - 50) * (2.4 + 5 * {_sp})", 0, 0]),
     cloak_c=dict(r=[f"2 + 12 * {_sp} + {_fall} * .25 + math.sin(q.life_time * 55 - 110) * (3.4 + 9 * {_sp})", 0, "math.sin(q.life_time * 41) * 1.5"]),
     cloak_r=dict(r=[f"8 * {_sp}", 0, "-1.5 - math.sin(q.life_time * 60) * 1.2"]), cloak_l=dict(r=[f"8 * {_sp}", 0, "1.5 + math.sin(q.life_time * 60) * 1.2"]),
     skirt_f=dict(r=[f"-math.abs(math.cos(q.modified_distance_moved * 38.17)) * 38 * {_sp} - (q.is_riding ? 78 : 0)", 0, 0]),
     skirt_b=dict(r=[f"math.abs(math.cos(q.modified_distance_moved * 38.17)) * 34 * {_sp}", 0, 0]))

# =================================================================== HAAZARETH
W = "haazareth."
bob = "math.sin(q.life_time * 70 + {p}) * 1.1 + 2.5"
cloth_ = lambda k=1: dict(
    skirt_f=dict(r=[f"math.sin(q.life_time * 62) * 2.2 + 20 * {_sp}", 0, 0]), skirt_f2=dict(r=[f"math.sin(q.life_time * 62 - 60) * 4 + 16 * {_sp}", 0, 0]),
    skirt_b=dict(r=[f"math.sin(q.life_time * 58) * 2 + 26 * {_sp}", 0, 0]), skirt_b2=dict(r=[f"math.sin(q.life_time * 58 - 60) * 4.5 + 24 * {_sp}", 0, 0]),
    skirt_r=dict(r=[f"16 * {_sp}", 0, "math.sin(q.life_time * 49) * 2"]), skirt_l=dict(r=[f"16 * {_sp}", 0, "-math.sin(q.life_time * 49) * 2"]),
    cloak_a=dict(r=[f"4 + 20 * {_sp} + math.sin(q.life_time * 52) * 1.8", 0, 0]), cloak_b=dict(r=[f"3 + 18 * {_sp} + math.sin(q.life_time * 52 - 70) * 4", 0, 0]))
hide = lambda *b: {k: dict(s="q.property('doom:charged') ? 1 + math.sin(q.life_time * 500) * .12 : 0") for k in b}
idle = {
    "emerald": dict(root=dict(p=[0, bob.format(p=0), 0]), head=dict(r=["2 + math.sin(q.life_time * 21) * 1.5", "math.sin(q.life_time * 17) * 5", 0]),        # still, hands folded
                    rightArm=dict(r=[-24, 22, 0]), leftArm=dict(r=[-24, -22, 0]), rightFore=dict(r=[-52, 30, 0]), leftFore=dict(r=[-52, -30, 0])),
    "amethyst": dict(root=dict(p=[0, bob.format(p=120), 0]), head=dict(r=["4", "math.sin(q.life_time * 23) * 9", "math.sin(q.life_time * 31) * 9"]),           # restless, crooked
                     rightArm=dict(r=["-14 + math.sin(q.life_time * 66) * 4", 0, 22]), leftArm=dict(r=["-14 + math.cos(q.life_time * 66) * 4", 0, -22]),
                     rightFore=dict(r=["-58 + math.sin(q.life_time * 91) * 9", 0, 0]), leftFore=dict(r=["-58 + math.cos(q.life_time * 91) * 9", 0, 0])),
    "heliodor": dict(root=dict(p=[0, bob.format(p=240), 0]), head=dict(r=["-4", "math.sin(q.life_time * 15) * 6", 0]),                                          # ceremonial, one palm raised
                     rightArm=dict(r=["-38 + math.sin(q.life_time * 44) * 3", 0, 14]), rightFore=dict(r=[-96, 0, 0]), leftArm=dict(r=[-6, 0, -10]), leftFore=dict(r=[-22, 0, 0])),
}
for k, b in idle.items():
    h = ["rightFocus", "leftFocus"] + (["rightSpec", "leftSpec"] if k == "amethyst" else [])
    anim(W + "idle_" + k, loop=True, **b, body=dict(r=[f"24 * {_sp}", 0, "math.sin(q.life_time * 33) * 1.2"]), **cloth_(), **hide(*h))
anim(W + "cast", 1.1, rightArm=dict(r={0: Z, .35: [-10, 0, 50], .55: [-44, -10, 16], .85: [-42, -10, 16], 1.1: Z}), rightFore=dict(r={0: Z, .35: [-10, 0, 0], .55: [58, 0, 0], .85: [58, 0, 0], 1.1: Z}),
     body=dict(r={0: Z, .35: [-10, -12, 0], .55: [12, 10, 0], 1.1: Z}))
anim(W + "channel", 2.4, rightArm=dict(r={0: Z, .4: [-30, -40, 96], 2: [-34, -40, 104], 2.4: Z}), leftArm=dict(r={0: Z, .4: [-30, 40, -96], 2: [-34, 40, -104], 2.4: Z}), rightFore=dict(r={0: Z, .4: [30, 0, 0], 2: [30, 0, 0], 2.4: Z}), leftFore=dict(r={0: Z, .4: [30, 0, 0], 2: [30, 0, 0], 2.4: Z}),
     head=dict(r={0: Z, .4: [-8, 0, 0], 2: [-9, 0, 0], 2.4: Z}), body=dict(r={0: Z, .4: [-5, 0, 0], 2: [-5, 0, 0], 2.4: Z}), root=dict(p={0: Z, .4: [0, 4, 0], 2: [0, 5, 0], 2.4: Z}))
anim(W + "spectral", 1.6, rightSpec=dict(r={0: [0, 0, 70], .35: [0, -30, 20], .6: [0, -100, -6], 1.2: [0, -90, 0], 1.6: [0, 0, 70]}), leftSpec=dict(r={0: [0, 0, -70], .35: [0, 30, -20], .6: [0, 100, 6], 1.2: [0, 90, 0], 1.6: [0, 0, -70]}),
     rightSpec2=dict(r={0: Z, .35: [0, 60, 0], .6: [0, -8, 0], 1.2: Z}), leftSpec2=dict(r={0: Z, .35: [0, -60, 0], .6: [0, 8, 0], 1.2: Z}), body=dict(r={0: Z, .35: [-14, 0, 0], .6: [18, 0, 0], 1.6: Z}))
anim(W + "hit", .4, body=dict(r={0: Z, .08: [-20, 10, 0], .4: Z}), head=dict(r={0: Z, .08: [-24, -10, 0], .4: Z}), rightArm=dict(r={0: Z, .08: [20, 0, 26], .4: Z}), leftArm=dict(r={0: Z, .08: [20, 0, -26], .4: Z}))
anim(W + "defeat", 1.8, hold=True, body=dict(r={0: Z, .4: [-26, 0, 0], 1.2: [40, 0, 0], 1.8: [60, 0, 0]}), head=dict(r={0: Z, .4: [-30, 0, 0], 1.2: [36, 0, 0]}), root=dict(p={0: Z, .4: [0, 5, 0], 1.8: [0, -16, 0]}, s={0: [1, 1, 1], 1.1: [1, 1, 1], 1.8: [.05, 1.5, .05]}),
     rightArm=dict(r={0: Z, .4: [-60, 0, 60], 1.8: [20, 0, 10]}), leftArm=dict(r={0: Z, .4: [-60, 0, -60], 1.8: [20, 0, -10]}))
anim(W + "arrive", 1.4, root=dict(s={0: [.05, 1.6, .05], .5: [1.1, 1.05, 1.1], .7: [1, 1, 1]}, p={0: [0, -10, 0], .7: [0, 3, 0], 1.4: Z}), head=dict(r={0: [40, 0, 0], .9: [30, 0, 0], 1.4: Z}), rightArm=dict(r={0: [0, 0, 60], .8: [0, 0, 40], 1.4: Z}), leftArm=dict(r={0: [0, 0, -60], .8: [0, 0, -40], 1.4: Z}))
anim(W + "bow", 2.0, body=dict(r={0: Z, .5: [34, 0, 0], 1.4: [34, 0, 0], 2: Z}), head=dict(r={0: Z, .5: [20, 0, 0], 1.4: [20, 0, 0], 2: Z}), rightArm=dict(r={0: Z, .5: [-20, 40, 0], 1.4: [-20, 40, 0], 2: Z}))

# =================================================================== SENTINEL (weighty: slow anticipation, hard stops)
S = "sentinel."
ph = "q.modified_distance_moved * 15"
anim(S + "idle", loop=True, chest=dict(r=["math.sin(q.life_time * 40) * .8", 0, 0]), head=dict(r=[0, "math.sin(q.life_time * 14) * 10 * (1 - math.clamp(q.modified_move_speed * 3, 0, 1))", 0]), rightArm=dict(r=["math.sin(q.life_time * 40) * 1", 0, 3]), leftArm=dict(r=["-math.sin(q.life_time * 40) * 1", 0, -3]),
     rightFore=dict(r=[-8, 0, 0]), leftFore=dict(r=[-8, 0, 0]), core=dict(s="1 + math.sin(q.life_time * 180) * .08"))
sw = "math.clamp(q.modified_move_speed * 2.4, 0, 1)"
anim(S + "walk", loop=True, root=dict(p=[0, f"-math.abs(math.sin({ph})) * 3 * {sw} + 1.5 * {sw}", 0], r=[0, 0, f"math.sin({ph}) * 2 * {sw}"]),
     rightLeg=dict(r=[f"math.sin({ph}) * 27 * {sw}", 0, 0]), leftLeg=dict(r=[f"-math.sin({ph}) * 27 * {sw}", 0, 0]), rightShin=dict(r=[f"math.clamp(math.cos({ph}) * -34, 0, 34) * {sw}", 0, 0]), leftShin=dict(r=[f"math.clamp(math.cos({ph}) * 34, 0, 34) * {sw}", 0, 0]),
     rightFoot=dict(r=[f"-math.sin({ph}) * 13 * {sw}", 0, 0]), leftFoot=dict(r=[f"math.sin({ph}) * 13 * {sw}", 0, 0]), rightArm=dict(r=[f"-math.sin({ph}) * 17 * {sw}", 0, 0]), leftArm=dict(r=[f"math.sin({ph}) * 17 * {sw}", 0, 0]),
     chest=dict(r=[f"3 * {sw}", f"math.sin({ph}) * 5 * {sw}", 0]))
anim(S + "dormant", loop=True, head=dict(r=[24, 0, 0]), chest=dict(r=[10, 0, 0]), rightArm=dict(r=[-6, 0, 2]), leftArm=dict(r=[-6, 0, -2]), core=dict(s=.6))
anim(S + "rise", 3.4, root=dict(p={0: [0, -150, 0], .4: [0, -146, 0], 2.3: [0, -16, 0], 2.8: Z}), chest=dict(r={0: [46, 0, 0], 2.2: [40, 0, 0], 3: [-10, 0, 0], 3.4: Z}), head=dict(r={0: [40, 0, 0], 2.6: [36, 0, 0], 3: [-14, 0, 0], 3.4: Z}),
     rightArm=dict(r={0: [-150, 0, 10], 1.4: [-120, 0, 14], 2.3: [-30, 0, 20], 3.4: Z}), leftArm=dict(r={0: [-120, 0, -10], 1.4: [-90, 0, -14], 2.3: [-30, 0, -20], 3.4: Z}), rightLeg=dict(r={0: Z, 2.1: [-50, 0, 0], 2.8: Z}), rightShin=dict(r={0: Z, 2.1: [50, 0, 0], 2.8: Z}))
anim(S + "blast", 2.0, rightArm=dict(r={0: Z, .7: [-86, 0, 0], 1.0: [-90, 0, 0], 1.06: [-74, 0, 0], 1.5: [-84, 0, 0], 2: Z}), rightFore=dict(r={0: Z, .7: [8, 0, 0], 2: Z}), rightHand=dict(r={0: Z, .7: [-62, 0, 0], 1.5: [-62, 0, 0], 2: Z}), chest=dict(r={0: Z, .7: [0, 10, 0], 1.06: [-4, 14, 0], 2: Z}))
anim(S + "eyebeam", 2.6, chest=dict(r={0: Z, .7: [-10, 0, 0], 1: [14, 0, 0], 2.2: [14, 0, 0], 2.6: Z}), head=dict(r={0: Z, .7: [-16, 0, 0], 1: ["6 + q.target_x_rotation * .4", -14, 0], 2.2: ["6 + q.target_x_rotation * .4", 14, 0], 2.6: Z}), rightArm=dict(r={0: Z, .7: [16, 0, 20], 2.2: [16, 0, 20], 2.6: Z}), leftArm=dict(r={0: Z, .7: [16, 0, -20], 2.2: [16, 0, -20], 2.6: Z}))
anim(S + "stomp", 2.0, rightLeg=dict(r={0: Z, .8: [-66, 0, 0], .95: [-70, 0, 0], 1.1: [4, 0, 0], 2: Z}), rightShin=dict(r={0: Z, .8: [62, 0, 0], .95: [64, 0, 0], 1.1: Z}), root=dict(p={0: Z, .8: [0, 2, 0], 1.1: [0, -5, 0], 1.4: Z}, r={0: Z, .8: [0, 0, -6], 1.1: [0, 0, 2], 1.6: Z}), chest=dict(r={0: Z, .8: [-8, 0, 0], 1.1: [18, 0, 0], 2: Z}), rightArm=dict(r={0: Z, .8: [-30, 0, 34], 1.1: [10, 0, 14], 2: Z}), leftArm=dict(r={0: Z, .8: [-30, 0, -34], 1.1: [10, 0, -14], 2: Z}))
anim(S + "smash", 2.0, chest=dict(r={0: Z, .8: [-18, -24, 0], .95: [-20, -26, 0], 1.1: [42, 12, 0], 1.5: [40, 10, 0], 2: Z}), rightArm=dict(r={0: Z, .8: [-160, 0, 12], .95: [-168, 0, 12], 1.1: [-62, 0, 0], 1.5: [-58, 0, 0], 2: Z}), rightFore=dict(r={0: Z, .8: [-40, 0, 0], 1.1: Z}), leftArm=dict(r={0: Z, 1.1: [30, 0, -16], 2: Z}),
     hips=dict(r={0: Z, 1.1: [14, 0, 0], 2: Z}))
anim(S + "hit", .5, chest=dict(r={0: Z, .08: [-9, 7, 3], .3: [3, 0, 0], .5: Z}), head=dict(r={0: Z, .08: [-12, 10, 0], .5: Z}))
anim(S + "destroy", 4.0, hold=True, root=dict(p={0: Z, 1.2: [0, -26, 0], 2.6: [0, -30, 0], 3.3: [0, -52, 0]}, r={0: Z, 1.2: [0, 0, 5], 2.6: [8, 0, 6], 3.3: [84, 0, 10], 3.45: [80, 0, 10], 3.6: [84, 0, 10]}), rightLeg=dict(r={0: Z, 1.2: [-46, 0, 0], 3.3: [-10, 0, 0]}), leftLeg=dict(r={0: Z, 1.2: [-40, 0, 0], 3.3: [-14, 0, 0]}), rightShin=dict(r={0: Z, 1.2: [92, 0, 0], 3.3: [30, 0, 0]}), leftShin=dict(r={0: Z, 1.2: [88, 0, 0], 3.3: [26, 0, 0]}),
     chest=dict(r={0: Z, .3: [-14, 12, 0], 1.2: [20, 0, 0], 2.6: [28, 0, 0], 3.3: Z}), head=dict(r={0: Z, .3: [-30, 20, 0], 1.2: [30, 0, 0], 3.3: [-10, 24, 0]}), rightArm=dict(r={0: Z, 1.2: [20, 0, 24], 3.3: [-90, 0, 30]}), leftArm=dict(r={0: Z, 1.2: [10, 0, -30], 3.3: [-70, 0, -36]}))

# =================================================================== HEROES (shared rig)
H = "hero."
hp = "q.modified_distance_moved * 38"
hs = "math.clamp(q.modified_move_speed * 1.15, 0, 1.1)"
anim(H + "idle", loop=True, body=dict(r=["math.sin(q.life_time * 80) * 1", 0, 0]), rightArm=dict(r=["-4 + math.sin(q.life_time * 80) * 2", 0, "4 + math.sin(q.life_time * 60) * 1"]), leftArm=dict(r=["-4 - math.sin(q.life_time * 80) * 2", 0, "-4 - math.sin(q.life_time * 60) * 1"]),
     rightFore=dict(r=[-14, 0, 0]), leftFore=dict(r=[-14, 0, 0]), rightLeg=dict(r=[-3, 0, 3]), leftLeg=dict(r=[3, 0, -3]), rightShin=dict(r=[4, 0, 0]), leftShin=dict(r=[4, 0, 0]))
anim(H + "move", loop=True, root=dict(p=[0, f"math.abs(math.cos({hp})) * 1.2 * {hs}", 0]), body=dict(r=[f"12 * {hs}", f"math.sin({hp}) * 7 * {hs}", 0]), rightLeg=dict(r=[f"math.cos({hp}) * 46 * {hs}", 0, 0]), leftLeg=dict(r=[f"-math.cos({hp}) * 46 * {hs}", 0, 0]),
     rightShin=dict(r=[f"math.clamp(-math.sin({hp}) * 58, 0, 58) * {hs}", 0, 0]), leftShin=dict(r=[f"math.clamp(math.sin({hp}) * 58, 0, 58) * {hs}", 0, 0]), rightArm=dict(r=[f"-math.cos({hp}) * 42 * {hs}", 0, 0]), leftArm=dict(r=[f"math.cos({hp}) * 42 * {hs}", 0, 0]),
     rightFore=dict(r=[f"-40 * {hs}", 0, 0]), leftFore=dict(r=[f"-40 * {hs}", 0, 0]))
anim(H + "look", loop=True, head=dict(r=["q.target_x_rotation", "q.target_y_rotation", 0]))
anim(H + "hover", loop=True, root=dict(p=[0, "math.sin(q.life_time * 95) * 1.4", 0], r=[f"30 * {hs}", 0, 0]), head=dict(r=[f"-24 * {hs}", 0, 0]), rightArm=dict(r=[12, 0, 14]), leftArm=dict(r=[12, 0, -14]), rightLeg=dict(r=["8 + math.sin(q.life_time * 95) * 3", 0, 2]), leftLeg=dict(r=["20 + math.sin(q.life_time * 80) * 3", 0, -2]), leftShin=dict(r=[24, 0, 0]), rightShin=dict(r=[8, 0, 0]))
anim(H + "air", loop=True, rightArm=dict(r=[-30, 0, 34]), leftArm=dict(r=[10, 0, -40]), rightLeg=dict(r=[-40, 0, 0]), rightShin=dict(r=[60, 0, 0]), leftLeg=dict(r=[14, 0, 0]), leftShin=dict(r=[26, 0, 0]))
anim(H + "cape", loop=True, cape_a=dict(r=[f"4 + 42 * {hs} + math.clamp(-q.vertical_speed * 3, -8, 50) + math.sin(q.life_time * 60) * 2", 0, 0]), cape_b=dict(r=[f"3 + 16 * {hs} + math.sin(q.life_time * 60 - 60) * 4", 0, 0]), tail_r=dict(r=[f"26 * {hs} * math.sin({hp})", 0, "math.sin(q.life_time * 50) * 2"]), tail_l=dict(r=[f"-26 * {hs} * math.sin({hp})", 0, "-math.sin(q.life_time * 50) * 2"]))
anim(H + "punch", .9, body=dict(r={0: Z, .5: [-6, -34, 0], .6: [10, 30, 0], .9: Z}), rightArm=dict(r={0: Z, .5: [40, 0, 20], .6: [-92, -12, 0], .9: Z}), rightFore=dict(r={0: Z, .5: [-80, 0, 0], .6: [8, 0, 0], .9: Z}), leftArm=dict(r={0: Z, .5: [-50, 0, 0], .6: [20, 0, 0], .9: Z}), leftLeg=dict(r={0: Z, .5: [-22, 0, 0], .9: Z}), rightLeg=dict(r={0: Z, .6: [22, 0, 0], .9: Z}))
anim(H + "slam", 1.3, root=dict(p={0: Z, .6: [0, 6, 0], .8: Z}), body=dict(r={0: Z, .6: [-26, 0, 0], .8: [44, 0, 0], 1: [42, 0, 0], 1.3: Z}), rightArm=dict(r={0: Z, .6: [-186, 0, 12], .8: [-60, 0, 0], 1: [-58, 0, 0], 1.3: Z}), leftArm=dict(r={0: Z, .6: [-186, 0, -12], .8: [-60, 0, 0], 1: [-58, 0, 0], 1.3: Z}), rightFore=dict(r={0: Z, .6: [-40, 0, 0], .8: Z}), leftFore=dict(r={0: Z, .6: [-40, 0, 0], .8: Z}), rightLeg=dict(r={0: Z, .8: [20, 0, 0], 1.3: Z}), leftLeg=dict(r={0: Z, .8: [-44, 0, 0], 1.3: Z}), leftShin=dict(r={0: Z, .8: [40, 0, 0], 1.3: Z}))
anim(H + "throw", 1.0, body=dict(r={0: Z, .5: [-10, -44, 0], .62: [18, 36, 0], 1: Z}), rightArm=dict(r={0: Z, .5: [-110, 0, 60], .62: [-80, -20, 0], 1: Z}), rightFore=dict(r={0: Z, .5: [-60, 0, 0], .62: Z}), leftArm=dict(r={0: Z, .5: [-70, 0, 0], .62: [30, 0, -10], 1: Z}), leftLeg=dict(r={0: Z, .5: [-26, 0, 0], 1: Z}))
anim(H + "cast", 1.1, rightArm=dict(r={0: Z, .5: [-96, 0, 0], .9: [-92, 0, 0], 1.1: Z}), leftArm=dict(r={0: Z, .5: [-96, 0, 0], .9: [-92, 0, 0], 1.1: Z}), rightFore=dict(r={0: Z, .3: [-50, 0, 0], .5: Z}), leftFore=dict(r={0: Z, .3: [-50, 0, 0], .5: Z}), body=dict(r={0: Z, .3: [-10, 0, 0], .5: [10, 0, 0], 1.1: Z}))
anim(H + "beam", 1.9, rightArm=dict(r={0: Z, .3: [-128, -44, 0], 1.6: [-128, -44, 0], 1.9: Z}), rightFore=dict(r={0: Z, .3: [-62, 0, 0], 1.6: [-62, 0, 0], 1.9: Z}), body=dict(r={0: Z, .5: [-8, 0, 0], .7: [8, 0, 0], 1.6: [8, 0, 0], 1.9: Z}), leftArm=dict(r={0: Z, .5: [16, 0, -20], 1.6: [16, 0, -20], 1.9: Z}), visor=dict(s={0: 1, .5: 2.2, 1.6: 2.2, 1.9: 1}))
anim(H + "channel", 2.4, rightArm=dict(r={0: Z, .5: [-150, 0, 30], 2: [-156, 0, 26], 2.4: Z}), leftArm=dict(r={0: Z, .5: [-150, 0, -30], 2: [-156, 0, -26], 2.4: Z}), body=dict(r={0: Z, .5: [-14, 0, 0], 2: [-14, 0, 0], 2.4: Z}), head=dict(r={0: Z, .5: [-16, 0, 0], 2: [-16, 0, 0], 2.4: Z}))
anim(H + "grip", 1.8, rightArm=dict(r={0: Z, .3: [-90, 0, 8], 1.4: [-94, 0, 8], 1.8: Z}), leftArm=dict(r={0: Z, .3: [-20, 0, -30], 1.4: [-20, 0, -34], 1.8: Z}), body=dict(r={0: Z, .3: [0, 14, 0], 1.4: [0, 14, 0], 1.8: Z}))
anim(H + "stretch", 1.4, rightArm=dict(r={0: Z, .5: [30, 0, 10], .65: ["-90 + q.target_x_rotation", 0, 0], .95: ["-90 + q.target_x_rotation", 0, 0], 1.4: Z}), rightFore=dict(r={0: Z, .5: [-60, 0, 0], .65: Z}), rightHand=dict(p={0: Z, .5: Z, .65: [0, -92, 0], .95: [0, -92, 0], 1.2: Z}, s={0: [1, 1, 1], .5: [1, 1, 1], .65: [2.1, 1.7, 2.1], .95: [2.1, 1.7, 2.1], 1.2: [1, 1, 1]}),
     rightStretch=dict(s={0: [1, 1, 1], .5: [1, 1, 1], .65: [1, 66, 1], .95: [1, 66, 1], 1.2: [1, 1, 1]}), body=dict(r={0: Z, .5: [-8, -30, 0], .65: [8, 20, 0], 1.4: Z}))
anim(H + "guard", 1.6, leftArm=dict(r={0: Z, .15: [-86, 34, 0], 1.4: [-86, 34, 0], 1.6: Z}), leftFore=dict(r={0: Z, .15: [-30, 0, 0], 1.4: [-30, 0, 0], 1.6: Z}), body=dict(r={0: Z, .15: [12, 0, 0], 1.4: [12, 0, 0], 1.6: Z}), rightLeg=dict(r={0: Z, .15: [20, 0, 0], 1.4: [20, 0, 0], 1.6: Z}), leftLeg=dict(r={0: Z, .15: [-26, 0, 0], 1.4: [-26, 0, 0], 1.6: Z}), leftShin=dict(r={0: Z, .15: [28, 0, 0], 1.4: [28, 0, 0], 1.6: Z}))
anim(H + "spin", 1.1, root=dict(r={0: Z, .5: [0, -40, 0], .62: [0, 180, 0], .78: [0, 360, 0], 1.1: [0, 360, 0]}), rightArm=dict(r={0: Z, .5: [-40, 0, 80], .78: [-20, 0, 86], 1.1: Z}), leftArm=dict(r={0: Z, .5: [-20, 0, -60], .78: [-20, 0, -70], 1.1: Z}))
anim(H + "pounce", 1.0, root=dict(r={0: Z, .5: [24, 0, 0], .65: [30, 0, 0], 1: Z}), rightArm=dict(r={0: Z, .5: [-140, 0, 40], .65: [-40, 0, -30], 1: Z}), leftArm=dict(r={0: Z, .5: [-140, 0, -40], .65: [-40, 0, 30], 1: Z}), rightLeg=dict(r={0: Z, .5: [-60, 0, 0], .65: [30, 0, 0], 1: Z}), rightShin=dict(r={0: Z, .5: [80, 0, 0], .65: [10, 0, 0], 1: Z}), leftLeg=dict(r={0: Z, .5: [40, 0, 0], 1: Z}))
anim(H + "hurt", .35, body=dict(r={0: Z, .07: [-16, 10, 0], .35: Z}), head=dict(r={0: Z, .07: [-20, -8, 0], .35: Z}))
anim(H + "stagger", 1.6, root=dict(p={0: Z, .3: [0, -4.6, 0], 1.1: [0, -4.6, 0], 1.6: Z}), body=dict(r={0: Z, .3: [36, 0, 0], 1.1: [34, 0, 0], 1.6: Z}), head=dict(r={0: Z, .3: [24, 0, 0], 1.1: [20, 0, 0], 1.6: Z}), rightLeg=dict(r={0: Z, .3: [4, 0, 0], 1.6: Z}), rightShin=dict(r={0: Z, .3: [84, 0, 0], 1.1: [84, 0, 0], 1.6: Z}), leftLeg=dict(r={0: Z, .3: [-74, 0, 0], 1.1: [-74, 0, 0], 1.6: Z}), leftShin=dict(r={0: Z, .3: [76, 0, 0], 1.1: [76, 0, 0], 1.6: Z}), rightArm=dict(r={0: Z, .3: [-46, 0, 0], 1.1: [-46, 0, 0], 1.6: Z}))
anim(H + "defeat", 2.6, hold=True, root=dict(p={0: Z, .5: [0, -4.6, 0], 1.3: [0, -4.6, 0], 1.8: [0, -9, 0]}, r={0: Z, 1.3: Z, 1.8: [84, 0, 0]}), body=dict(r={0: [-20, 0, 0], .5: [30, 0, 0], 1.8: Z}), head=dict(r={0: [-26, 0, 0], .5: [26, 0, 0], 1.8: [-8, 30, 0]}), rightLeg=dict(r={0: Z, .5: [4, 0, 0], 1.8: [4, 0, 0]}), rightShin=dict(r={0: Z, .5: [84, 0, 0], 1.3: [84, 0, 0], 1.8: [10, 0, 0]}), leftLeg=dict(r={0: Z, .5: [-10, 0, 0], 1.8: [-6, 0, 0]}), leftShin=dict(r={0: Z, .5: [96, 0, 0], 1.3: [96, 0, 0], 1.8: [18, 0, 0]}), rightArm=dict(r={0: Z, 1.8: [-150, 0, 20]}), leftArm=dict(r={0: Z, 1.8: [-20, 0, -40]}))
anim(H + "arrive", 1.5, root=dict(p={0: [0, -5, 0], .8: [0, -5, 0], 1.5: Z}), body=dict(r={0: [44, 0, 0], .8: [40, 0, 0], 1.5: Z}), head=dict(r={0: [20, 0, 0], .5: [20, 0, 0], .8: [-34, 0, 0], 1.5: Z}), rightArm=dict(r={0: [-46, 0, 0], .8: [-46, 0, 0], 1.5: Z}), leftArm=dict(r={0: [40, 0, -50], .8: [40, 0, -46], 1.5: Z}), leftLeg=dict(r={0: [-80, 0, 0], .8: [-80, 0, 0], 1.5: Z}), leftShin=dict(r={0: [84, 0, 0], .8: [84, 0, 0], 1.5: Z}), rightLeg=dict(r={0: [10, 0, 0], .8: [10, 0, 0], 1.5: Z}), rightShin=dict(r={0: [84, 0, 0], .8: [84, 0, 0], 1.5: Z}))
anim(H + "ascend", 2.6, root=dict(p={0: Z, .8: [0, 12, 0], 2: [0, 14, 0], 2.6: Z}), rightArm=dict(r={0: Z, .8: [-20, 0, 80], 2: [-20, 0, 96], 2.6: Z}), leftArm=dict(r={0: Z, .8: [-20, 0, -80], 2: [-20, 0, -96], 2.6: Z}), head=dict(r={0: Z, .8: [-36, 0, 0], 2: [-36, 0, 0], 2.6: Z}), body=dict(r={0: Z, .8: [-14, 0, 0], 2.6: Z}))
anim(H + "scrap", loop=True, **{f"scrap{i}": dict(r=[0, f"q.life_time * {90 + i * 11}", 0], s="q.property('doom:charged') ? 1 : 0") for i in range(6)})
anim(H + "odin", loop=True, odinforce=dict(r=[0, "q.life_time * 140", 0], s="q.property('doom:charged') ? 1 + math.sin(q.life_time * 400) * .1 : 0"))
anim(H + "flames", loop=True, **{f"flame{i}": dict(r=[f"math.sin(q.life_time * {500 + i * 60}) * 9", 0, f"math.cos(q.life_time * {430 + i * 70}) * 8"], s=[1, f"1 + math.sin(q.life_time * {620 + i * 90}) * .22", 1]) for i in range(6)})
anim(H + "visor", loop=True, visor=dict(s="q.property('doom:charged') ? 1.4 : 1"))
anim("guard.stance", loop=True, rightArm=dict(r=[-30, 0, 4]), rightFore=dict(r=[-34, 0, 0]), rightHand=dict(r=[64, 0, 0]))

# =================================================================== FX + props
F = "fx."
anim(F + "scale", loop=True, root=dict(s="q.property('doom:radius')"))
anim(F + "telegraph", loop=True, ring_a=dict(r=[0, "q.life_time * 25", 0], s="1 - .06 * math.abs(math.sin(q.life_time * 540))"))
anim(F + "sigil", loop=True, ring_a=dict(r=[0, "q.life_time * 40", 0], s="math.clamp(q.life_time * 3, 0, 1)"), ring_b=dict(r=[0, "q.life_time * -75", 0], s="math.clamp(q.life_time * 3 - .4, 0, 1)"))
anim(F + "portal", loop=True, ring_a=dict(r=[0, 0, "q.life_time * 45"], s="math.clamp(q.life_time * 3.4, 0, 1)"), core=dict(r=[0, 0, "q.life_time * -260"], s="math.clamp(q.life_time * 2.6 - .3, 0, 1)"))
anim(F + "dome", loop=True, root=dict(r=[0, "q.life_time * 12", 0]), cap=dict(p=[0, "math.sin(q.life_time * 90) * .3", 0]))
anim(F + "incursion", loop=True, ring_a=dict(r=["q.life_time * 70", "q.life_time * 40", 0]), ring_b=dict(r=["q.life_time * -55", 0, "q.life_time * 85"]), core=dict(r=[0, "q.life_time * 200", "q.life_time * 120"], s="1 + math.sin(q.life_time * 300) * .12"))
anim(F + "beam", loop=True, root=dict(r=["q.property('doom:pitch')", "q.property('doom:yaw') - q.body_y_rotation", 0], s=["q.property('doom:radius')", "q.property('doom:radius')", "q.property('doom:length')"]), ring_a=dict(r=[0, 0, "q.life_time * 900"]), core=dict(r=[0, 0, "q.life_time * -500"], s=["1 + math.sin(q.life_time * 2400) * .2", "1 + math.sin(q.life_time * 2400) * .2", 1]))
anim(F + "spin_y", loop=True, root=dict(r=[0, "q.life_time * 1080", 0]))
anim(F + "tumble", loop=True, root=dict(r=["q.life_time * -900", 0, 0]))
anim(F + "aim", loop=True, root=dict(r=["-q.target_x_rotation", 0, 0]))
# held focus (first/third person offsets for the ability items)
anim("held.first", loop=True, focus=dict(p=[0, -4, 3], r=[20, -30, 0], s=.8), orb=dict(r=["q.life_time * 90", "q.life_time * 130", 0], s="1 + math.sin(q.life_time * 220) * .06"), halo=dict(r=[0, "q.life_time * -160", 0]))
anim("held.third", loop=True, focus=dict(p=[0, 0, 0], s=.7), orb=dict(r=["q.life_time * 90", "q.life_time * 130", 0], s="1 + math.sin(q.life_time * 220) * .06"), halo=dict(r=[0, "q.life_time * -160", 0]))


def build():
    groups = {}
    for k, v in A.items():
        groups.setdefault(k.split(".")[2], {})[k] = v
    for g, d in groups.items():
        write_json(os.path.join(RP, f"animations/{g}.animation.json"), {"format_version": "1.8.0", "animations": d})


if __name__ == "__main__":
    build()
    import sys
    sys.path.insert(0, ".")
    import preview as pv
    from heroes import HIDE
    N = lambda n: "animation.doom." + n
    dm = lambda n, t, **k: pv.item("models/entity/doom_suit.geo.json", "geometry.doom.suit", "textures/entity/doom_suit.png", [(N("suit.cloak"), t), (N("player." + n), t)], **k)
    wt = lambda k, n, t, **a: pv.item(f"models/entity/haazareth_{k}.geo.json", f"geometry.doom.haazareth_{k}", f"textures/entity/haazareth_{k}.png", [(N("haazareth.idle_" + k), t)] + ([(N("haazareth." + n), t)] if n else []), **a)
    hr = lambda k, n, t, **a: pv.item(f"models/entity/hero_{k}.geo.json", f"geometry.doom.{k}", f"textures/entity/hero_{k}.png", [(N("hero.idle"), t), (N("hero." + n), t)], hide=HIDE, **a)
    st = lambda n, t, **a: pv.item("models/entity/sentinel.geo.json", "geometry.doom.sentinel", "textures/entity/sentinel.png", [(N("sentinel.idle"), t), (N("sentinel." + n), t)], hide=["wreck"], **a)
    row = lambda L, dx, **k: [f(pos=[(len(L) / 2 - .5 - i) * dx, 0, 0], yaw=28, **k) for i, f in enumerate(L)]
    from functools import partial as p
    pv.render([
        dict(out="a_doom.png", w=1800, h=620, dist=118, yaw=0, target=[0, 17, 0], items=row([p(dm, "ray", .3, q=dict(life_time=1)), p(dm, "repulse", .26), p(dm, "halt", .3), p(dm, "raise", 1.2), p(dm, "raise", 2.6), p(dm, "unmake", .5), p(dm, "fly", .3, q=dict(life_time=.3, ground_speed=12, modified_move_speed=1))], 27)),
        dict(out="a_witch.png", w=1800, h=640, dist=132, yaw=0, target=[0, 19, 0], items=row([p(wt, "emerald", None, 1), p(wt, "amethyst", None, 1), p(wt, "heliodor", None, 1), p(wt, "emerald", "channel", 1.2, q={"life_time": 1, "doom:charged": 1}), p(wt, "amethyst", "spectral", .4, q={"life_time": 1, "doom:charged": 1}), p(wt, "heliodor", "cast", .6, q={"life_time": 1, "doom:charged": 1})], 34)),
        dict(out="a_hero.png", w=1800, h=620, dist=122, yaw=0, target=[0, 17, 0], items=row([p(hr, "steve_rogers", "throw", .48), p(hr, "thor", "slam", .55), p(hr, "cyclops", "beam", 1), p(hr, "magneto", "grip", 1), p(hr, "ben_grimm", "punch", .6), p(hr, "shuri", "pounce", .5), p(hr, "gambit", "arrive", .3)], 28)),
        dict(out="a_sent.png", w=1800, h=700, dist=560, yaw=0, target=[0, 66, 0], items=row([p(st, "walk", .3, q=dict(modified_distance_moved=6, modified_move_speed=1)), p(st, "blast", 1), p(st, "smash", .9), p(st, "stomp", .9), p(st, "destroy", 1.4), p(st, "rise", 1.6)], 112))])
