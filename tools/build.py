#!/usr/bin/env python3
"""Regenerate every asset and package dist/. usage: tools/build.py [--no-audio] [--pack-only] [--ajar]   (--ajar also builds the shelved second add-on)"""
import json, os, subprocess, sys, zipfile
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = os.path.join(ROOT, "tools/gen")


def gen(names):
    def one(n):
        r = subprocess.run([sys.executable, n + ".py"], cwd=GEN, capture_output=True, text=True)
        if r.returncode: raise SystemExit(f"{n} failed\n{r.stdout}\n{r.stderr}")
        return n
    with ThreadPoolExecutor(6) as ex: print("generated", ", ".join(ex.map(one, names)))


def pack():
    dist = os.path.join(ROOT, "dist"); os.makedirs(dist, exist_ok=True)
    def files(p):
        for d, ds, fs in os.walk(os.path.join(ROOT, "packs", p)):
            ds.sort()
            for f in sorted(fs): yield os.path.join(d, f)
    def write(out, packs, nest):
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for p in packs:
                for f in files(p):
                    rel = os.path.relpath(f, os.path.join(ROOT, "packs", *([] if nest else [p])))
                    i = zipfile.ZipInfo(rel, (2026, 1, 1, 0, 0, 0)); i.external_attr = 0o644 << 16
                    i.compress_type = zipfile.ZIP_STORED if f.endswith((".ogg", ".png")) else zipfile.ZIP_DEFLATED
                    z.writestr(i, open(f, "rb").read())
        print(os.path.relpath(out, ROOT), f"{os.path.getsize(out) / 1e6:.2f} MB")
    for n in ("Doomsday", "Ajar") if "--ajar" in sys.argv else ("Doomsday",):
        v = ".".join(map(str, json.load(open(os.path.join(ROOT, f"packs/{n}BP/manifest.json")))["header"]["version"]))
        write(os.path.join(dist, f"{n}-{v}.mcaddon"), [n + "BP", n + "RP"], True)
        for k in ("BP", "RP"): write(os.path.join(dist, f"{n}{k}-{v}.mcpack"), [n + k], False)


if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "build"), exist_ok=True)
    if "--pack-only" not in sys.argv:
        gen(["doom", "witches", "sentinel", "heroes", "vehicles", "worlds", "forms", "misc", "anims", "latveria"])
        gen(["client", "behavior"] + ([] if "--no-audio" in sys.argv else ["sound"]))
        if "--ajar" in sys.argv:
            r = subprocess.run([sys.executable, "ajar.py"], cwd=GEN, capture_output=True, text=True, env={**os.environ, "PACK": "Ajar"})
            if r.returncode: raise SystemExit("ajar failed\n" + r.stdout + r.stderr)
    pack()
