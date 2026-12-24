"""Contact sheets for Ajar, rendered from the packaged files. usage: PACK=Ajar python3 ajar_preview.py  ->  build/preview/ajar_*.png"""
import glob, os
import preview as pv
from ajar_models import DOORS, KIN
from core import RP
from PIL import Image

N = lambda n: "animation.ajar." + n
LIVE = dict(thistledown="leaves", clockfold="gear", pell_quarry="load", mother_tansy="bees"); HOVER = dict(winterfold="frost", thistledown="burr")
Q = {"health": 100, "max_health": 100, "glow": 0, "run": 0, "air": 0, "busy": 0, "life_time": 1.3}


def kin(n, pose, t=.6, **k):
    return pv.item(f"models/entity/ajar_{n}.geo.json", f"geometry.ajar.{n}", f"textures/entity/ajar_{n}.png", [(N("hero." + pose), t), (N("hero." + LIVE.get(n, "wool")), t)], q={**Q, **k.pop("q", {})}, **k)


def door(n, open_=1., tilt=0, size=1, **k):
    return pv.item("models/entity/ajar_door.geo.json", "geometry.ajar.door", f"textures/entity/ajar_door_{n}.png", [(N("door.stand"), 1)], q={**Q, "open": open_, "size": size, "ajar:tilt": tilt, "tilt": tilt}, **k)


def sheet(out, jobs):
    pv.render(jobs); im = [Image.open(j["out"]).convert("RGB") for j in jobs]; s = Image.new("RGB", (max(i.width for i in im), sum(i.height for i in im))); y = 0
    for i in im: s.paste(i, (0, y)); y += i.height
    s.save(f"{pv.OUT}/{out}")


if __name__ == "__main__":
    row = lambda i, items, **k: dict(out=f"_a{i}.png", w=1760, h=360, dist=150, yaw=0, pitch=5, target=[0, 19, 0], bg="#7ba4d6", items=items, **k); at = lambda i, n, s: dict(pos=[((n - 1) / 2 - i) * s, 0, 0], yaw=28)
    sheet("ajar_cast.png", [row(j, [kin(k, (f"{p}_{k}" if p != "hover" else "hover_" + HOVER.get(k, "shepherd")), q=dict(air=1 if p == "hover" else 0), **at(i, 8, 42)) for i, k in enumerate(KIN)]) for j, p in enumerate(("calm", "fight", "hover"))])
    suit = lambda p, t, **k: pv.item("models/entity/ajar_wright.geo.json", "geometry.ajar.wright", "textures/entity/ajar_wright.png", [(N("player." + p), t)], q=Q, **k)
    sheet("ajar_doors.png", [row(4, [door(d, **at(i, 6, 48)) for i, d in enumerate(DOORS)]), row(5, [door("oak", .5, pos=[130, 0, 0], yaw=0), door("oak", 1, 90, 1.3, pos=[70, 2, 0], yaw=20), door("oak", 1, 0, 1, pos=[10, 0, 0], yaw=200)] + [suit(p, t, pos=[-30 - i * 40, 0, 0], yaw=28) for i, (p, t) in enumerate((("turnkey", .25), ("hold", .5), ("shut", .55)))])])
    ic = sorted(glob.glob(RP + "/textures/items/*.png")); s = Image.new("RGB", (len(ic) * 140 + 20, 160), "#8b8b8b")
    for i, f in enumerate(ic): t = Image.open(f).resize((128, 128), 0); s.paste(t, (16 + i * 140, 16), t)
    s.save(pv.OUT + "/ajar_icons.png")
