"""Render contact sheets of models through tools/preview/render.mjs (Three.js in headless Chromium)."""
import json, os, subprocess, tempfile
from core import RP, ROOT

OUT = os.path.join(ROOT, "build", "preview")


def load_geo(path, ident):
    for g in json.load(open(os.path.join(RP, path)))["minecraft:geometry"]:
        if g["description"]["identifier"] == ident:
            return g
    raise KeyError(ident)


def load_anim(name):
    d = os.path.join(RP, "animations")
    for f in os.listdir(d):
        a = json.load(open(os.path.join(d, f)))["animations"]
        if name in a:
            return a[name]
    raise KeyError(name)


def item(geo, ident, tex, anims=(), **k):
    return dict(geo=load_geo(geo, ident), texture=os.path.join(RP, tex),
                anims=[[load_anim(a[0]), a[1], a[2] if len(a) > 2 else 1] for a in anims], **k)


def render(jobs):
    for j in jobs:
        j["out"] = os.path.join(OUT, j["out"])
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(jobs, f)
    subprocess.run(["node", os.path.join(ROOT, "tools/preview/render.mjs"), f.name], check=True)
    os.unlink(f.name)
