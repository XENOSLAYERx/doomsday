"""Frame strips: one row per act, sampled along its length. usage: strips.py out.png model:act[,act...] ..."""
import sys
import preview as pv
import anims
from heroes import HIDE

N = lambda n: "animation.doom." + n
CLOTH = {"thor", "magneto", "reed_richards", "gambit"}
LIVE = dict(quellan="panes", brasswick="coat", saffra_wren="kite")


def cell(model, name, t, **k):
    q = {"health": 40, "max_health": 100, "glow": 0, "run": 0, "air": 0, "busy": 1, "life_time": 1 + t, **k.pop("q", {})}
    if model == "doom": return pv.item("models/entity/doom_suit.geo.json", "geometry.doom.suit", "textures/entity/doom_suit.png", [(N("suit.cloak"), t), (N("player." + name), t)], q=q, **k)
    if model in ("emerald", "amethyst", "heliodor"):
        if name in ("cast", "cast2", "channel", "invoke", "spectral", "conjure", "rite"): q["glow"] = 1
        base = [(N(f"haazareth.{b}"), t) for b in ([f"float_{model}", name] if "haazareth." + name in anims.ACTS or name in anims.ACTS["haazareth"] or name == "battle" else [f"float_{model}", f"idle_{model}"])]
        return pv.item(f"models/entity/haazareth_{model}.geo.json", f"geometry.doom.haazareth_{model}", f"textures/entity/haazareth_{model}.png", base, q=q, **k)
    if model == "sentinel": return pv.item("models/entity/sentinel.geo.json", "geometry.doom.sentinel", "textures/entity/sentinel.png", [(N("sentinel." + name), t)], hide=["wreck"], q=q, **k)
    if model == "guard": return pv.item("models/entity/latverian_guard.geo.json", "geometry.doom.latverian_guard", "textures/entity/latverian_guard.png", [(N("guard." + name), t)], q=q, **k)
    a = [(N("hero." + (f"sig_{model}" if name == "sig" else f"{name}_{model}" if name in ("calm", "fight") else name)), t)] + ([(N("hero.cloth_" + model), t)] if model in CLOTH else []) + ([(N("hero." + LIVE[model]), t)] if model in LIVE else [])
    return pv.item(f"models/entity/hero_{model}.geo.json", f"geometry.doom.{model}", f"textures/entity/hero_{model}.png", a, hide=HIDE, q=q, **k)


def strip(out, rows, n=8, w=1760, step=30, yaw=35):
    jobs = []
    for r, spec in enumerate(rows):
        model, acts = spec.split(":"); big = 4 if model == "sentinel" else 1
        for a in acts.split(","):
            full = f"{anims.ACTS.get({'sentinel': 'sentinel', 'guard': 'guard'}.get(model, 'haazareth' if model in ('emerald', 'amethyst', 'heliodor') else 'hero'), {}).get(a, (0, 40))[1]}"
            L = int(full) / 20
            if model == "doom": L = anims.A[N("player." + a)].get("animation_length", 1.0)
            items = []
            for i in range(n):
                t = L * i / (n - 1) if n > 1 else 0; ex = {}
                if a == "run": t = i * .1; ex = dict(q=dict(run=1, modified_move_speed=1, modified_distance_moved=i * 360 / 38 / n))
                items.append(cell(model, a, t, pos=[((n - 1) / 2 - i) * step * big, 0, 0], yaw=yaw, **ex))
            jobs.append(dict(out=f"_s{len(jobs)}.png", w=w, h=250, dist=62 * n * step * big / 240 * 8 / n * (n / 8) * 1.95, yaw=0, pitch=6, fov=24, target=[0, 17 * big, 0], bg="#7ba4d6", items=items))
    pv.render(jobs)
    from PIL import Image, ImageDraw
    ims = [Image.open(j["out"]) for j in jobs]; sh = Image.new("RGB", (w, 250 * len(ims)))
    for i, im in enumerate(ims): sh.paste(im, (0, i * 250))
    d = ImageDraw.Draw(sh); i = 0
    for spec in rows:
        for a in spec.split(":")[1].split(","): d.text((6, i * 250 + 4), spec.split(":")[0] + " " + a, fill="black"); i += 1
    sh.save(pv.OUT + "/" + out)


if __name__ == "__main__": strip(sys.argv[1], sys.argv[2:])
