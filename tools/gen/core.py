"""Asset pipeline core: procedural Bedrock geometry + texture atlas builder.

Conventions (Bedrock geometry JSON space): model faces -Z (north); the
entity's RIGHT side is -X. The per-face key "east" is the -X side.
A painter is `f(w, h, rng, face) -> float RGBA array (h, w, 4)`.
Emissive pixels use very low alpha: `entity_emissive_alpha` treats alpha as
"how much world light applies", so alpha ~= 0 with RGB > 0 is full-bright.
"""
import json, math, os, zlib
import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PACK = os.environ.get("PACK", "Doomsday")      # the same tools build both add-ons
RP = os.path.join(ROOT, "packs", PACK + "RP")
BP = os.path.join(ROOT, "packs", PACK + "BP")
FACES = ("north", "south", "east", "west", "up", "down")
SHADE = {"north": 1.0, "south": .93, "east": .9, "west": .9, "up": 1.12, "down": .62}
GLOW = 4 / 255.0


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=1)
        f.write("\n")


def seed_of(*a):
    return zlib.crc32("|".join(map(str, a)).encode())


def _r(v):
    v = round(float(v), 4)
    return int(v) if v == int(v) else v


class Model:
    def __init__(self, name, density=4, bounds=(3, 3, 1.25)):
        self.name, self.density, self.bounds = name, density, bounds
        self.bones, self.order, self.faces, self.shared = {}, [], [], {}

    def bone(self, name, pivot, parent=None, rot=None, binding=None):
        self.bones[name] = dict(name=name, pivot=list(pivot), parent=parent, rot=rot, binding=binding, cubes=[])
        self.order.append(name)
        return name

    def cube(self, bone, origin, size, paint, inflate=0, faces=None, rot=None, pivot=None,
             density=None, tag=None, mirror_to=None, skip=()):
        """Add a cube. `mirror_to` also adds the X-mirrored twin to another bone, sharing texture space."""
        c = dict(origin=list(origin), size=list(size), inflate=inflate, rot=rot,
                 pivot=list(pivot) if pivot else None, tag=tag, uv={}, flip=False)
        d = density or self.density
        for f in FACES:
            if f in skip:
                continue
            w, h = {"north": (0, 1), "south": (0, 1), "east": (2, 1), "west": (2, 1),
                    "up": (0, 2), "down": (0, 2)}[f]
            pw, ph = max(1, round(size[w] * d)), max(1, round(size[h] * d))
            p = (faces or {}).get(f, paint)
            idx = len(self.faces)
            self.faces.append(dict(w=pw, h=ph, paint=p, face=f, seed=seed_of(self.name, bone, len(self.bones[bone]["cubes"]), f)))
            c["uv"][f] = idx
        self.bones[bone]["cubes"].append(c)
        if mirror_to:
            m = dict(c, origin=[-(origin[0] + size[0]), origin[1], origin[2]], flip=True,
                     rot=[rot[0], -rot[1], -rot[2]] if rot else None,
                     pivot=[-pivot[0], pivot[1], pivot[2]] if pivot else None)
            swap = {"east": "west", "west": "east"}
            m["uv"] = {swap.get(f, f): i for f, i in c["uv"].items()}
            self.bones[mirror_to]["cubes"].append(m)
        return c

    # ---- texture -------------------------------------------------------
    def bake(self):
        order = sorted(range(len(self.faces)), key=lambda i: (-self.faces[i]["h"], -self.faces[i]["w"]))
        for W, H in ((64, 64), (128, 64), (128, 128), (256, 128), (256, 256), (512, 256), (512, 512), (1024, 512), (1024, 1024)):
            pos = self._pack(order, W, H)
            if pos:
                break
        else:
            raise RuntimeError(f"{self.name}: atlas too large")
        img = np.zeros((H, W, 4), np.float32)
        for i, (x, y) in pos.items():
            f = self.faces[i]
            a = np.asarray(f["paint"](f["w"], f["h"], np.random.default_rng(f["seed"]), f["face"]), np.float32).copy()
            a[..., :3] *= SHADE[f["face"]]
            a = np.clip(a, 0, 1)
            a = np.pad(a, ((1, 1), (1, 1), (0, 0)), mode="edge")
            img[y - 1:y + f["h"] + 1, x - 1:x + f["w"] + 1] = a
            f["xy"] = (x, y)
        self.tex_size = (W, H)
        self.image = Image.fromarray((img * 255 + .5).astype(np.uint8), "RGBA")
        return self

    def _pack(self, order, W, H):
        pos, x, y, sh = {}, 0, 0, 0
        for i in order:
            w, h = self.faces[i]["w"] + 2, self.faces[i]["h"] + 2
            if x + w > W:
                x, y, sh = 0, y + sh, 0
            if w > W or y + h > H:
                return None
            pos[i] = (x + 1, y + 1)
            x += w
            sh = max(sh, h)
        return pos

    # ---- geometry ------------------------------------------------------
    def geometry(self, identifier, tag=None):
        W, H = self.tex_size
        out = []
        for n in self.order:
            b = self.bones[n]
            j = {"name": n}
            if b["parent"]:
                j["parent"] = b["parent"]
            j["pivot"] = [_r(v) for v in b["pivot"]]
            if b["rot"]:
                j["rotation"] = [_r(v) for v in b["rot"]]
            if b["binding"]:
                j["binding"] = b["binding"]
            cubes = []
            for c in b["cubes"]:
                if tag and c["tag"] != tag:
                    continue
                q = {"origin": [_r(v) for v in c["origin"]], "size": [_r(v) for v in c["size"]]}
                if c["inflate"]:
                    q["inflate"] = c["inflate"]
                if c["rot"]:
                    q["pivot"] = [_r(v) for v in (c["pivot"] or [c["origin"][k] + c["size"][k] / 2 for k in range(3)])]
                    q["rotation"] = [_r(v) for v in c["rot"]]
                q["uv"] = {}
                for f in FACES:
                    if f not in c["uv"]:
                        continue
                    fc = self.faces[c["uv"][f]]
                    x, y = fc["xy"]
                    q["uv"][f] = ({"uv": [x + fc["w"], y], "uv_size": [-fc["w"], fc["h"]]} if c["flip"]
                                  else {"uv": [x, y], "uv_size": [fc["w"], fc["h"]]})
                cubes.append(q)
            if cubes:
                j["cubes"] = cubes
            out.append(j)
        if tag:  # keep only bones that matter for this piece
            keep = {b["name"] for b in out if b.get("cubes")}
            grow = True
            while grow:
                add = {self.bones[k]["parent"] for k in keep if self.bones[k]["parent"]} - keep
                keep |= add
                grow = bool(add)
            out = [b for b in out if b["name"] in keep]
        w, h, oy = self.bounds
        return {"description": {"identifier": identifier, "texture_width": W, "texture_height": H,
                                "visible_bounds_width": w, "visible_bounds_height": h,
                                "visible_bounds_offset": [0, oy, 0]}, "bones": out}

    def cube_count(self):
        return sum(len(b["cubes"]) for b in self.bones.values())

    def save(self, geo_path, tex_path, geos):
        """geos: list of (identifier, tag|None)."""
        if not hasattr(self, "image"):
            self.bake()
        write_json(os.path.join(RP, geo_path), {"format_version": "1.12.0",
                   "minecraft:geometry": [self.geometry(i, t) for i, t in geos]})
        self.save_tex(tex_path)

    def save_tex(self, tex_path, fn=None):
        p = os.path.join(RP, tex_path)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        im = self.image if fn is None else fn(self.image)
        im.save(p, optimize=True)
