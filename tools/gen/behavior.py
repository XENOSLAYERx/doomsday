"""Behaviour pack data: entities, items, recipes, manifests. Decision making lives in packs/DoomsdayBP/scripts."""
import os
from core import RP, BP, write_json
from client import ABILITIES, FX, HUE_ORDER, NAMES
import forms
from misc import PROJ
from vehicles import KINDS
from worlds import WORLDS

VERSION = [1, 2, 0]
ENGINE = [1, 26, 10]
UUID = dict(bp="6f0d1f5e-3f0a-4c1b-9a51-5a0d0f4c1962", bpd="0a7f7a36-6a0f-4f6c-8f42-98c1c8b1e2d1", bps="b7f7c1a2-31c5-4b7a-8f0b-6b0cf0f65d10", rp="c2b4a9d8-7f13-4f1c-a4f6-3f7c2b1e9a77", rpm="e5a1c7f0-2d64-4a39-bb1e-1f8e6d5c4b3a")
tag = lambda v, op=None: {"test": "has_tag", "subject": "other", "value": v, **({"operator": op} if op else {})}
fam = lambda v, op=None: {"test": "is_family", "subject": "other", "value": v, **({"operator": op} if op else {})}
IMMUNE = {"minecraft:damage_sensor": {"triggers": [{"cause": "all", "deals_damage": "no"}]}}
UNIT_SENSOR = {"minecraft:damage_sensor": {"triggers": [{"cause": c, "deals_damage": "no"} for c in ("fall", "drowning", "suffocation", "contact", "fly_into_wall")]}}


def entity(ident, comps, props=None, groups=None, events=None, egg=False, extra=None):
    d = {"identifier": "doom:" + ident, "is_spawnable": egg, "is_summonable": True, **(extra or {})}
    if props:
        d["properties"] = {"doom:" + k: {**v, "client_sync": True} for k, v in props.items()}
    e = {"description": d, "components": comps}
    if groups: e["component_groups"] = groups
    if events: e["events"] = events
    write_json(os.path.join(BP, f"entities/{ident}.json"), {"format_version": "1.21.90", "minecraft:entity": e})


def body(hp, w, h, families, kb=.8, **k):
    return {"minecraft:type_family": {"family": ["doomsday", *families]}, "minecraft:health": {"value": hp, "max": hp}, "minecraft:collision_box": {"width": w, "height": h},
            "minecraft:physics": {}, "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False}, "minecraft:knockback_resistance": {"value": kb, "max": 1}, "minecraft:persistent": {},
            "minecraft:breathable": {"total_supply": 15, "suffocate_time": 0, "breathes_water": True, "breathes_lava": True}, "minecraft:conditional_bandwidth_optimization": {}, "minecraft:movement.basic": {}, "minecraft:movement": {"value": .25}, "minecraft:jump.static": {},
            "minecraft:follow_range": {"value": 48, "max": 64}, "minecraft:nameable": {"allow_name_tag_renaming": False, "always_show": False}, **UNIT_SENSOR, **k}


WALK = {"minecraft:navigation.walk": {"can_path_over_water": True, "avoid_damage_blocks": True, "can_open_doors": True, "can_pass_doors": True, "can_open_iron_doors": True, "avoid_water": False}, "minecraft:annotation.open_door": {}, "minecraft:behavior.open_door": {"priority": 5, "close_door_after": True},
        "minecraft:behavior.float": {"priority": 0}, "minecraft:behavior.look_at_target": {"priority": 6}, "minecraft:behavior.random_look_around": {"priority": 9}}
BOOL = {"type": "bool", "default": False}
INT = lambda hi, d=0: {"type": "int", "range": [0, hi], "default": d}
# act: which one-shot animation plays (slot + 64 * repeat counter, see core/acts.js). mood: 0 at ease, 1 fighting.
POSE = dict(act=INT(255), mood=INT(2))
# The melee goal is the only vanilla goal that follows a direct path to a target. It is used for legs only: core/combat.js cancels its
# built-in hit, because every real attack is a telegraphed scripted move.
CHASE = {"priority": 4, "track_target": True, "speed_multiplier": 1.25, "horizontal_reach": 0.1, "cooldown_time": 3, "random_stop_interval": 0}
# speed is the vanilla movement value; combat numbers live in scripts/config.js so designers tune one file.
HERO = dict(steve_rogers=(420, .28, .6, 1.95), thor=(560, .275, .7, 2.0), cyclops=(280, .27, .6, 1.95), magneto=(440, .25, .6, 1.95), reed_richards=(290, .28, .6, 1.95), sue_storm=(280, .27, .6, 1.85), johnny_storm=(280, .28, .6, 1.9), ben_grimm=(520, .23, 1.0, 2.2), gambit=(280, .28, .6, 1.95), shuri=(300, .3, .6, 1.85),
            quellan=(600, .25, .8, 2.1), brasswick=(380, .24, .7, 2.3), saffra_wren=(280, .3, .6, 1.9))


def entities():
    for k in ("emerald", "amethyst", "heliodor"):
        entity("haazareth_" + k, body(220, .7, 2.0, ["haazareth", "doom_side"], 1, **{"minecraft:physics": {"has_gravity": False}, "minecraft:fire_immune": {}, "minecraft:can_fly": {}, "minecraft:flying_speed": {"value": .1}}), dict(charged=BOOL, **POSE))
    hp = dict(standard=(420, 420), damaged=(240, 420), heavy=(640, 640))
    entity("sentinel", body(420, 3.0, 9.0, ["sentinel", "mechanical"], 1, **{"minecraft:fire_immune": {}, "minecraft:variable_max_auto_step": {"base_value": 2.1, "controlled_value": 2.1, "jump_prevented_value": 2.1},
           "minecraft:interact": {"interactions": [{"interact_text": "Activate Sentinel", "swing": True, "cooldown": 0.5, "on_interact": {"event": "doom:touched", "target": "self", "filters": {"all_of": [{"test": "bool_property", "subject": "self", "domain": "doom:dormant", "value": True}, {"test": "has_tag", "subject": "other", "value": "doom_player"}]}}}]}}),
           dict(variant={"type": "int", "range": [0, 2], "default": 0}, allegiance={"type": "int", "range": [0, 2], "default": 0}, dormant={"type": "bool", "default": True}, charged=BOOL, **POSE),
           {"doom:" + k: {"minecraft:health": {"value": v[0], "max": v[0]}} for k, v in hp.items()},
           {"doom:touched": {}, **{"doom:become_" + k: {"remove": {"component_groups": ["doom:" + o for o in hp if o != k]}, "add": {"component_groups": ["doom:" + k]}, "set_property": {"doom:variant": i}} for i, k in enumerate(("standard", "damaged", "heavy"))}}, egg=True)
    hunt = {"minecraft:behavior.nearest_attackable_target": {"priority": 2, "must_see": False, "reselect_targets": True, "within_radius": 48, "scan_interval": 10, "entity_types": [
        {"priority": 0, "filters": tag("doom_side"), "max_dist": 48}, {"priority": 1, "filters": tag("hero_goal"), "max_dist": 64}]}, "minecraft:behavior.hurt_by_target": {"priority": 3, "entity_types": [{"filters": tag("hero_side", "!=")}]}}
    prefer = dict(steve_rogers=tag("doom_player"), thor=tag("doom_player"), reed_richards=tag("doom_player"), sue_storm=tag("doom_player"), magneto=fam("sentinel"), ben_grimm=fam("sentinel"), shuri=fam("haazareth"))
    for h, (hp_, sp, w, ht) in HERO.items():
        hunt["minecraft:behavior.nearest_attackable_target"]["entity_types"] = ([{"priority": 0, "filters": {"all_of": [tag("doom_side"), prefer[h]]}, "max_dist": 26}] if h in prefer else []) + [
            {"priority": 1, "filters": tag("doom_side"), "max_dist": 48}, {"priority": 2, "filters": tag("hero_goal"), "max_dist": 64}]
        entity(h, body(hp_, w, ht, ["hero", "hero_side"], 1 if h in ("ben_grimm", "thor", "quellan") else .75, **{"minecraft:movement": {"value": sp}, "minecraft:attack": {"damage": 1}, "minecraft:fire_immune": {}, **WALK, **hunt}), dict(charged=BOOL, airborne=BOOL, armed={"type": "bool", "default": True}, **POSE),
               {"doom:quiet": {"minecraft:behavior.nearest_attackable_target": {"priority": 2, "must_see": False, "reselect_targets": True, "within_radius": 64, "scan_interval": 10, "entity_types": [{"filters": tag("hero_goal"), "max_dist": 64}]}},
                "doom:chase": {"minecraft:behavior.melee_box_attack": CHASE}, "doom:ground": {"minecraft:physics": {}}, "doom:air": {"minecraft:physics": {"has_gravity": False}},
                "doom:boss": {"minecraft:boss": {"hud_range": 72, "name": NAMES[h], "should_darken_sky": False}}},
               {"doom:quiet_on": {"add": {"component_groups": ["doom:quiet"]}}, "doom:quiet_off": {"remove": {"component_groups": ["doom:quiet"]}}, "doom:chase_on": {"add": {"component_groups": ["doom:chase"]}}, "doom:chase_off": {"remove": {"component_groups": ["doom:chase"]}},
                "doom:take_off": {"remove": {"component_groups": ["doom:ground", "doom:chase"]}, "add": {"component_groups": ["doom:air"]}, "set_property": {"doom:airborne": True}},
                "doom:touch_down": {"remove": {"component_groups": ["doom:air"]}, "add": {"component_groups": ["doom:ground"]}, "set_property": {"doom:airborne": False}},
                "doom:boss_on": {"add": {"component_groups": ["doom:boss"]}}, "doom:boss_off": {"remove": {"component_groups": ["doom:boss"]}}}, egg=True)
    entity("latverian_guard", body(48, .6, 1.95, ["guard", "doom_side"], .3, **{"minecraft:movement": {"value": .27}, **WALK, "minecraft:home": {}, "minecraft:behavior.go_home": {"priority": 7, "interval": 80, "speed_multiplier": 1.0, "goal_radius": 2.0},
        "minecraft:behavior.nearest_attackable_target": {"priority": 2, "must_see": True, "reselect_targets": True, "within_radius": 24, "entity_types": [{"filters": {"any_of": [tag("hero_side"), tag("rogue_side"), {"all_of": [fam("monster"), tag("doom_side", "!=")]}]}, "max_dist": 24}]},
        "minecraft:behavior.melee_box_attack": CHASE, "minecraft:attack": {"damage": 1}}), dict(charged=BOOL, airborne=BOOL, **POSE), egg=True)
    still = {"minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": False}, "minecraft:knockback_resistance": {"value": 1, "max": 1}, "minecraft:conditional_bandwidth_optimization": {}, **IMMUNE}
    fl = lambda lo, hi, d=0.: {"type": "float", "range": [float(lo), float(hi)], "default": float(d)}
    entity("fx", {"minecraft:type_family": {"family": ["doomsday", "inanimate"]}, "minecraft:collision_box": {"width": .02, "height": .02}, "minecraft:health": {"value": 1, "max": 1}, "minecraft:physics": {"has_gravity": False, "has_collision": False}, **still},
           dict(kind={"type": "int", "range": [0, len(FX) - 1], "default": 0}, hue={"type": "int", "range": [0, len(HUE_ORDER) - 1], "default": 0}, radius=fl(0, 40), length=fl(0, 80, 1), yaw=fl(-180, 180), pitch=fl(-90, 90)))
    entity("world", {"minecraft:type_family": {"family": ["doomsday", "inanimate"]}, "minecraft:collision_box": {"width": .1, "height": .1}, "minecraft:health": {"value": 1, "max": 1}, "minecraft:physics": {"has_gravity": False, "has_collision": False}, "minecraft:fire_immune": {}, **still},
           dict(kind=INT(len(WORLDS) - 1), radius=fl(0, 40, 1)))
    entity("anchor", {**body(260, 2.4, 3.6, ["anchor"], 1, **{"minecraft:fire_immune": {}})}, dict(charge=fl(0, 1), charged=BOOL, mood=INT(2)))
    entity("shardling", body(26, .9, .9, ["shardling", "rogue_side"], .2, **{"minecraft:movement": {"value": .3}, **WALK, "minecraft:attack": {"damage": 1}, "minecraft:behavior.melee_box_attack": CHASE,
        "minecraft:behavior.nearest_attackable_target": {"priority": 2, "must_see": False, "reselect_targets": True, "within_radius": 40, "scan_interval": 10, "entity_types": [{"filters": {"any_of": [tag("doom_side"), fam("player")]}, "max_dist": 40}]}}), dict(charged=BOOL, mood=INT(2)), egg=True)
    # Heroes ride the open car in on real seats; jets carry theirs out of sight. Scaled up so a two-block hero can use the ramp.
    seats = [{"position": [x, 1.1, z], "min_rider_count": 0, "max_rider_count": 4, "lock_rider_rotation": 0} for x, z in ((-.7, 1.4), (.7, 1.4), (-.7, -.9), (.7, -.9))]
    entity("vehicle", {"minecraft:type_family": {"family": ["doomsday", "inanimate"]}, "minecraft:scale": {"value": 1.8}, "minecraft:rideable": {"seat_count": 4, "family_types": ["hero"], "pull_in_entities": False, "seats": seats}, "minecraft:collision_box": {"width": .1, "height": .1}, "minecraft:health": {"value": 1, "max": 1}, "minecraft:physics": {"has_gravity": False, "has_collision": False}, "minecraft:fire_immune": {}, **still},
           dict(kind=INT(len(KINDS) - 1), ramp=BOOL, thrust=fl(0, 2, 1), pitch=fl(-60, 60), bank=fl(-60, 60)))
    entity("projectile", {"minecraft:type_family": {"family": ["doomsday", "inanimate"]}, "minecraft:collision_box": {"width": .5, "height": .5}, "minecraft:physics": {"has_gravity": False}, "minecraft:pushable": still["minecraft:pushable"], "minecraft:conditional_bandwidth_optimization": {},
           "minecraft:projectile": {"gravity": 0., "inertia": 1., "liquid_inertia": 1., "power": 1., "uncertainty_base": 0., "uncertainty_multiplier": 0., "offset": [0, 0, 0], "on_hit": {"remove_on_hit": {}}}}, dict(kind={"type": "int", "range": [0, len(PROJ) - 1], "default": 0}))
    entity("throne", {"minecraft:type_family": {"family": ["doomsday", "inanimate"]}, "minecraft:collision_box": {"width": 1.5, "height": 1.1}, "minecraft:health": {"value": 1, "max": 1}, "minecraft:physics": {}, "minecraft:persistent": {}, "minecraft:body_rotation_blocked": {}, **still,
           "minecraft:rideable": {"seat_count": 1, "family_types": ["player"], "interact_text": "Take the throne", "pull_in_entities": False, "seats": {"position": [0, .55, .1], "lock_rider_rotation": 100}}})


def items():
    def item(n, comps, cat="equipment", hidden=False):
        d = {"identifier": f"doom:{n}", "menu_category": {"category": "none" if hidden else cat}}
        write_json(os.path.join(BP, f"items/{n}.json"), {"format_version": "1.21.90", "minecraft:item": {"description": d, "components": {"minecraft:icon": f"doom:{n}", "minecraft:max_stack_size": 1, "minecraft:display_name": {"value": f"item.doom:{n}"}, "minecraft:can_destroy_in_creative": False, **comps}}})
    cast = dict(emerald_ray="Emerald Ray", repulse="Repulse", missiles="Missiles", halt="Halt", ward="Ward", unmake="Unmake", rune_step="Rune Step", grimoire="Open Grimoire", mantle="Become Doom", **{"raise": "Raise Sentinels"})
    # The component only registers the category. Scripts start the real cooldown after a cast succeeds, so a refused cast costs nothing.
    for a in ABILITIES + ["grimoire"]:
        item(a, {"minecraft:cooldown": {"category": f"doom_{a}", "duration": .05}, "minecraft:interact_button": cast[a], "minecraft:allow_off_hand": False}, hidden=a != "grimoire")
    item("mantle", {"minecraft:interact_button": cast["mantle"], "minecraft:rarity": "epic"})
    for n, slot, p in (("helm", "head", 1), ("chest", "chest", 5), ("legs", "legs", 3), ("boots", "feet", 1)):
        item(n, {"minecraft:wearable": {"slot": f"slot.armor.{slot}", "protection": p}, "minecraft:rarity": "epic"}, hidden=True)
    for f in forms.FORMS:
        for n, slot, p in (("helm", "head", 1), ("chest", "chest", 5), ("legs", "legs", 3), ("boots", "feet", 1)):
            item(f"{f}_{n}", {"minecraft:wearable": {"slot": f"slot.armor.{slot}", "protection": p}, "minecraft:rarity": "epic"}, hidden=True)
    write_json(os.path.join(BP, "recipes/mantle.json"), {"format_version": "1.20.10", "minecraft:recipe_shaped": {"description": {"identifier": "doom:mantle"}, "tags": ["crafting_table"], "pattern": ["GEG", "IBI", "GIG"],
               "key": {"G": {"item": "minecraft:green_wool"}, "E": {"item": "minecraft:emerald"}, "I": {"item": "minecraft:iron_ingot"}, "B": {"item": "minecraft:book"}}, "unlock": [{"item": "minecraft:emerald"}], "result": {"item": "doom:mantle"}}})


def manifests():
    meta = {"authors": ["Doomsday add-on contributors"], "license": "Unofficial, non-commercial fan work. Original code and assets.", "product_type": "addon"}
    write_json(os.path.join(BP, "manifest.json"), {"format_version": 2, "header": {"name": "pack.name", "description": "pack.description", "uuid": UUID["bp"], "version": VERSION, "min_engine_version": ENGINE},
        "modules": [{"type": "data", "uuid": UUID["bpd"], "version": VERSION}, {"type": "script", "language": "javascript", "uuid": UUID["bps"], "version": VERSION, "entry": "scripts/main.js"}],
        "dependencies": [{"uuid": UUID["rp"], "version": VERSION}, {"module_name": "@minecraft/server", "version": "2.6.0"}, {"module_name": "@minecraft/server-ui", "version": "2.0.0"}], "metadata": meta})
    write_json(os.path.join(RP, "manifest.json"), {"format_version": 2, "header": {"name": "pack.name", "description": "pack.description", "uuid": UUID["rp"], "version": VERSION, "min_engine_version": ENGINE},
        "modules": [{"type": "resources", "uuid": UUID["rpm"], "version": VERSION}], "dependencies": [{"uuid": UUID["bp"], "version": VERSION}], "metadata": meta})


def build():
    entities(); items(); manifests()


if __name__ == "__main__":
    build()
    print("behaviour data ok; fx kinds", FX, "hues", HUE_ORDER, "proj", PROJ)
