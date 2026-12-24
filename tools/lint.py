#!/usr/bin/env python3
"""Cross-reference check: every id that one file mentions must be defined by another. usage: tools/lint.py [Doomsday|Ajar]. Exit code 1 on any problem."""
import glob, json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NAME = sys.argv[1] if len(sys.argv) > 1 else "Doomsday"; NS = {"Doomsday": "doom", "Ajar": "ajar"}[NAME]; BP, RP = f"{R}/packs/{NAME}BP", f"{R}/packs/{NAME}RP"
bad = []; used = {}
J = lambda p: json.load(open(p, encoding="utf-8"))
def files(d): return [f for f in glob.glob(d + "/**/*.json", recursive=True)]
def need(kind, ident, where, have):
    used.setdefault(kind, set()).add(ident)
    if ident not in have: bad.append(f"{kind} '{ident}' missing, used by {os.path.relpath(where, R)}")
for f in files(BP) + files(RP): J(f)
geo = {g["description"]["identifier"]: {b["name"] for b in g.get("bones", [])} for f in files(RP + "/models") for g in J(f)["minecraft:geometry"]}
size = {g["description"]["identifier"]: (g["description"]["texture_width"], g["description"]["texture_height"]) for f in files(RP + "/models") for g in J(f)["minecraft:geometry"]}
anim = {k: v for f in files(RP + "/animations") for k, v in J(f)["animations"].items()}
ctrl = {k: v for f in files(RP + "/animation_controllers") for k, v in J(f)["animation_controllers"].items()}
rc = {k: v for f in files(RP + "/render_controllers") for k, v in J(f)["render_controllers"].items()}
part = {J(f)["particle_effect"]["description"]["identifier"] for f in files(RP + "/particles")}
snd = J(RP + "/sounds/sound_definitions.json"); snd = snd.get("sound_definitions", snd)
tex = {os.path.relpath(f, RP).rsplit(".", 1)[0] for f in glob.glob(RP + "/textures/**/*.png", recursive=True)}
icons = J(RP + "/textures/item_texture.json")["texture_data"]
bents = {J(f)["minecraft:entity"]["description"]["identifier"]: J(f)["minecraft:entity"] for f in files(BP + "/entities")}
items = {J(f)["minecraft:item"]["description"]["identifier"]: J(f)["minecraft:item"] for f in files(BP + "/items")}
VANILLA_TEX = {"textures/misc/enchanted_item_glint", "textures/entity/steve"}
cents = {}
def client(d, f):
    for t in d.get("textures", {}).values():
        if t not in VANILLA_TEX: need("texture", t, f, tex)
    bones = set()
    for g in d.get("geometry", {}).values():
        need("geometry", g, f, geo); bones |= geo.get(g, set())
        if g in size:
            from PIL import Image
            for t in d["textures"].values():
                p = f"{RP}/{t}.png"
                if os.path.exists(p) and len(d["geometry"]) == 1:
                    w, h = Image.open(p).size
                    if w / size[g][0] != h / size[g][1]: bad.append(f"{t} aspect {w}x{h} does not fit {g} {size[g]}")
    for c in d.get("render_controllers", []): need("render controller", c if isinstance(c, str) else next(iter(c)), f, rc)
    a = d.get("animations", {}); s = d.get("scripts", {})
    for n, i in a.items():
        if i.startswith("animation." + NS) or i.startswith("controller.animation." + NS): need("animation", i, f, {**anim, **ctrl})
        ab = set(anim.get(i, {}).get("bones", {}))  # shared animations may name optional bones, but one that moves nothing is a mistake
        if bones and ab and not ab & bones: bad.append(f"{i} moves nothing on {os.path.basename(f)}")
        for st in ctrl.get(i, {}).get("states", {}).values():
            for x in st.get("animations", []):
                x = x if isinstance(x, str) else next(iter(x))
                if x not in a: bad.append(f"{i} plays '{x}' but {os.path.basename(f)} does not map it")
    for x in s.get("animate", []):
        x = x if isinstance(x, str) else next(iter(x))
        if x not in a: bad.append(f"{os.path.basename(f)} animates unmapped '{x}'")
for f in files(RP + "/entity"): d = J(f)["minecraft:client_entity"]["description"]; cents[d["identifier"]] = d; client(d, f)
for f in files(RP + "/attachables"): d = J(f)["minecraft:attachable"]["description"]; client(d, f); need("item", d["identifier"], f, items)
for i in bents: need("client entity", i, "entities", cents)
for i in cents: need("server entity", i, "entity", bents)
for i, v in items.items():
    ic = v["components"].get("minecraft:icon"); ic = ic if isinstance(ic, str) else (ic or {}).get("textures", {}).get("default") if ic else None
    if ic: need("icon", ic, i, icons)
for k, v in icons.items(): t = v["textures"]; [need("texture", x, "item_texture", tex) for x in (t if isinstance(t, list) else [t])]
for k, v in snd.items():
    for x in v["sounds"]:
        n = x if isinstance(x, str) else x["name"]
        if not glob.glob(f"{RP}/{n}.*"): bad.append(f"sound file {n} missing for {k}")
for f in files(RP + "/particles"): need("texture", J(f)["particle_effect"]["description"]["basic_render_parameters"]["texture"], f, tex | {"textures/particle/particles"})
for f in glob.glob(BP + "/scripts/**/*.js", recursive=True):
    s = open(f, encoding="utf-8").read()
    for x in re.findall(r'"((?:doom\.(?:doom|haaz|hero|sentinel|ui|world|guard)|music\.doom|ajar\.fx)\.[a-z_0-9]+)"', s): need("sound", x, f, snd)
    for x in re.findall(r'(?:burst|glow)\([^,()]+(?:\([^)]*\))?, "([a-z]+)"', s): need("particle", NS + ":" + x, f, part)
    for x in re.findall(r'\banim\([^,]+, "([a-z_.]+[a-z])"', s):
        if x.endswith(".sig") and any(a.startswith(f"animation.{NS}.{x}_") for a in anim): continue  # one act slot, one signature pose per hero
        need("animation", f"animation.{NS}.{x}", f, anim)
    for x in re.findall(r'"(animation\.(?:doom|ajar)\.[a-z_.]+)"', s): need("animation", x, f, anim)
    for x in re.findall(r'"textures/[a-z_/]+"', s): need("texture", x.strip('"') , f, tex | {"textures/items/", "textures/items/ajar_"})
    for x in re.findall(r'triggerEvent\("((?:doom|ajar):[a-z_]+)"\)', s): need("entity event", x, f, {e for b in bents.values() for e in b.get("events", {})})
    for x in re.findall(r'(?:prop\([^,]+, |[gs]etProperty\("(?:doom|ajar):)"?([a-z_]+)"', s): need("entity property", NS + ":" + x, f, {p for b in bents.values() for p in b["description"].get("properties", {})})
    for x in re.findall(r'(?:from|import) "(\.[^"]+)"', s):
        if not os.path.exists(os.path.join(os.path.dirname(f), x)): bad.append(f"{f} imports missing {x}")
lang = open(RP + "/texts/en_US.lang", encoding="utf-8").read()
for i, v in bents.items():
    if f"entity.{i}.name=" not in lang: bad.append(f"no name for {i}")
    if v["description"].get("is_spawnable") and f"item.spawn_egg.entity.{i}.name=" not in lang: bad.append(f"no egg name for {i}")
other = "ajar" if NS == "doom" else "doom"
for f in glob.glob(BP + "/**/*", recursive=True) + glob.glob(RP + "/**/*", recursive=True):
    if f.endswith((".json", ".js", ".lang")) and re.search(rf'"(?:{other}:|{other}\.|(?:animation|geometry|controller\.\w+)\.{other}\.)|triggerEvent\("{other}', open(f, encoding="utf-8").read()): bad.append(f"{os.path.relpath(f, R)} mentions {other}")
if NS == "ajar":
    mine = {os.path.relpath(f, RP) for f in glob.glob(RP + "/**/*.*", recursive=True)}; theirs = {os.path.relpath(f, R + "/packs/DoomsdayRP") for f in glob.glob(R + "/packs/DoomsdayRP/**/*.*", recursive=True)}
    for f in sorted(mine & theirs):
        if os.path.basename(f) not in ("manifest.json", "pack_icon.png", "sounds.json", "sound_definitions.json", "item_texture.json", "en_US.lang", "languages.json"): bad.append(f"both add-ons ship {f}; one would hide the other")
print({k: len(v) for k, v in sorted(used.items())}); print("unused sounds:", sorted(set(snd) - used.get("sound", set()))); print("unused animations:", sorted(set(anim) - used["animation"]))
print("\n".join(sorted(set(bad))) or "no broken references"); sys.exit(bool(bad))
