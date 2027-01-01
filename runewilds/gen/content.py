"""Everything that is not a creature: items, armour, altar, recipes, spawns, particles, player moves, sounds, icons."""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from spec import S, MOBS, BOSSES, EGGS
import icons, arms
BP, RP = f"{HERE}/../addon/BP", f"{HERE}/../addon/RP"
def w(p, o):
    os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(o, open(p, "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
REALMS = ["gloam", "frost", "sun", "deep", "ember"]
W = {  # damage, durability, cooldown seconds
    "briarfang": (8, 900, 3), "frostfang_blades": (8, 900, 2.5), "scorpion_glaive": (9, 950, 3.5), "geode_staff": (6, 800, 1.3), "cinder_cleaver": (10, 1000, 3), "rift_dagger": (9, 1100, 2.75),
    "grovebreaker": (13, 1700, 6.5), "avalanche_maul": (14, 1800, 6), "sun_disc": (11, 1600, 2.25), "crown_reaper": (12, 1700, 4.5), "dragonmaw_cannon": (11, 1600, 4.5), "starfall": (17, 3000, 5),
    "moonveil": (11, 1300, 3.5), "tidebreaker": (11, 1400, 5.5), "galesabre": (9, 1200, 3.25), "sunforged": (15, 1900, 7.5), "duskfang": (14, 2400, 4.25), "oathkeeper": (14, 2600, 10), "cinder_tome": (7, 900, 4.75), "hailglass_orb": (7, 900, 6.5), "stormcaller": (7, 1000, 2.5), "wildroot_staff": (6, 900, 6), "nullstar": (10, 2400, 13)}
tex = {}
def item(id, comp, cat="items", group=None):
    tex[f"rw_{id}"] = {"textures": f"textures/items/rw/{id}"}
    c = {"minecraft:icon": f"rw_{id}", "minecraft:display_name": {"value": f"item.rw:{id}"}, "minecraft:max_stack_size": 64}; c.update(comp)
    w(f"{BP}/items/{id}.json", {"format_version": "1.21.100", "minecraft:item": {"description": {"identifier": f"rw:{id}", "menu_category": {"category": cat}}, "components": c}})
use = {"minecraft:interact_button": True}
for id, (dmg, dur, cd) in W.items():
    r = next((k for k in REALMS if id in {"gloam": "briarfang grovebreaker wildroot_staff", "frost": "frostfang_blades avalanche_maul tidebreaker hailglass_orb", "sun": "scorpion_glaive sun_disc sunforged", "deep": "geode_staff crown_reaper", "ember": "cinder_cleaver dragonmaw_cannon cinder_tome"}[k].split()), "star")
    item(id, {"minecraft:max_stack_size": 1, "minecraft:hand_equipped": True, "minecraft:damage": dmg, "minecraft:durability": {"max_durability": dur}, "minecraft:enchantable": {"slot": "sword", "value": 18}, "minecraft:cooldown": {"category": "rw_" + id, "duration": cd}, "minecraft:can_destroy_in_creative": False,
              "minecraft:repairable": {"repair_items": [{"items": [f"rw:essence_{r}"], "repair_amount": 180}]}, "minecraft:rarity": "epic" if id in ("starfall", "duskfang", "oathkeeper", "nullstar") else "rare", "minecraft:tags": {"tags": ["minecraft:is_sword"]}, **({"minecraft:fire_resistant": {}} if 0 else {}), **use}, "equipment")
    w(f"{RP}/attachables/{id}.json", arms.attachable(id))
w(f"{RP}/attachables/focus.json", arms.attachable("focus")); arms.write(); w(f"{RP}/render_controllers/rw_arm.json", arms.RENDER)
for old in ("models/entity/rw_held.geo.json", "animations/rw_held.animation.json"):
    if os.path.exists(f"{RP}/{old}"): os.remove(f"{RP}/{old}")
for r in REALMS + ["star"]:
    item(f"essence_{r}", {}); item(f"sigil_{r}", {"minecraft:max_stack_size": 16, "minecraft:glint": True, "minecraft:rarity": "rare"})
    if r != "star": item(f"heart_{r}", {"minecraft:max_stack_size": 16, "minecraft:glint": True, "minecraft:rarity": "epic"})
item("wayfinder", {"minecraft:max_stack_size": 1, **use}, "none") # no longer part of the game; kept so that one somebody still owns can turn into a compass (journal.js)
item("guild_badge", {"minecraft:max_stack_size": 1, "minecraft:rarity": "rare", "minecraft:should_despawn": False, **use}, "equipment")
for i, n in (("guild_tonic", 16), ("recall_stone", 16), ("insight_scroll", 16)): item(i, {"minecraft:max_stack_size": n, "minecraft:rarity": "rare", "minecraft:glint": i != "guild_tonic", **use})
item("journal", {"minecraft:max_stack_size": 1, **use}, "equipment")
item("rift_horn", {"minecraft:max_stack_size": 16, "minecraft:rarity": "rare", **use}); item("wild_heart", {"minecraft:max_stack_size": 16, "minecraft:glint": True, "minecraft:rarity": "epic", **use})
item("rift_key", {"minecraft:max_stack_size": 1, "minecraft:glint": True, "minecraft:rarity": "epic", **use}, "equipment")
item("soul_orb", {"minecraft:max_stack_size": 16, "minecraft:glint": True, "minecraft:rarity": "rare", **use}); item("bond_flute", {"minecraft:max_stack_size": 1, "minecraft:rarity": "rare", **use}, "equipment")
for i in ("grave_bell", "storm_pearl", "silk_idol", "drowned_bell", "brass_key", "black_candle", "frozen_horn", "mountain_seed", "tide_shell", "eclipse_disc"): item(i, {"minecraft:max_stack_size": 16, "minecraft:glint": True, "minecraft:rarity": "epic", **use})
for i in EGGS: item("dragon_egg_" + i, {"minecraft:max_stack_size": 1, "minecraft:glint": False, "minecraft:rarity": "epic", "minecraft:should_despawn": False, "minecraft:fire_resistant": {"value": True}, **use})
for i in ("stag_charm", "wyvern_whistle"): item(i, {"minecraft:max_stack_size": 1, "minecraft:rarity": "epic" if i[0] == "w" else "rare", **use}, "equipment")
# ---- magic: the Grimoire, the Focus and one picture to press for every spell
import re, runes
_sp = dict(re.findall(r"^  (\w+): \{ el: \"\w+\", lv: \d+, mana: \d+, cd: (\d+)", open(f"{BP}/scripts/magic.js", encoding="utf8").read(), re.M)); assert set(_sp) == {k for l in runes.SPELLS.values() for k in l.split()}, set(_sp)
item("grimoire", {"minecraft:max_stack_size": 1, "minecraft:rarity": "epic", "minecraft:should_despawn": False, **use}, "equipment"); item("focus", {"minecraft:max_stack_size": 1, "minecraft:rarity": "epic", "minecraft:hand_equipped": True, "minecraft:should_despawn": False, **use}, "equipment")
for k, cd in _sp.items(): item("spell_" + k, {"minecraft:max_stack_size": 1, "minecraft:rarity": "rare", "minecraft:should_despawn": False, "minecraft:cooldown": {"category": "rw_sp_" + k, "duration": int(cd) / 20}, **use}, "equipment")
for e in runes.SPELLS: tex[f"rw_el_{e}"] = {"textures": f"textures/items/rw/el_{e}"}
for part, slot, prot, dur, es in (("helmet", "head", 3, 420, "armor_head"), ("chestplate", "chest", 8, 600, "armor_torso"), ("leggings", "legs", 6, 560, "armor_legs"), ("boots", "feet", 3, 480, "armor_feet")):
    item(f"runeguard_{part}", {"minecraft:max_stack_size": 1, "minecraft:wearable": {"slot": f"slot.armor.{slot}", "protection": prot}, "minecraft:durability": {"max_durability": dur}, "minecraft:enchantable": {"slot": es, "value": 15}, "minecraft:rarity": "rare", "minecraft:repairable": {"repair_items": [{"items": ["rw:essence_deep", "rw:essence_star"], "repair_amount": 120}]}}, "equipment")
    w(f"{RP}/attachables/runeguard_{part}.json", {"format_version": "1.8.0", "minecraft:attachable": {"description": {"identifier": f"rw:runeguard_{part}", "materials": {"default": "armor", "enchanted": "armor_enchanted"}, "textures": {"default": f"textures/models/armor/rw_runeguard_{2 if part == 'leggings' else 1}", "enchanted": "textures/misc/enchanted_actor_glint"},
        "geometry": {"default": f"geometry.humanoid.armor.{part}"}, "scripts": {"parent_setup": {"helmet": "variable.helmet_layer_visible = 0.0;", "chestplate": "variable.chest_layer_visible = 0.0;", "leggings": "variable.leg_layer_visible = 0.0;", "boots": "variable.boot_layer_visible = 0.0;"}[part]}, "render_controllers": ["controller.render.armor"]}}})
# the other sets have shapes of their own (wear.py): protection by piece, how long they last, what mends them
import wear
for s, (pr, du, mend, rare) in dict(thornweave=((3, 6, 5, 2), 1, "gloam", "rare"), rimeplate=((3, 7, 6, 3), 1.15, "frost", "rare"), sunscale=((3, 7, 6, 3), 1.1, "sun", "rare"), voidwalker=((3, 7, 5, 3), 1.1, "deep", "rare"), emberlord=((3, 8, 6, 3), 1.25, "ember", "rare"), guildmaster=((4, 8, 6, 3), 1.8, "star", "epic")).items():
    for (part, slot, dur, es), prot in zip((("helmet", "head", 420, "armor_head"), ("chestplate", "chest", 600, "armor_torso"), ("leggings", "legs", 560, "armor_legs"), ("boots", "feet", 480, "armor_feet")), pr):
        item(f"{s}_{part}", {"minecraft:max_stack_size": 1, "minecraft:wearable": {"slot": f"slot.armor.{slot}", "protection": prot}, "minecraft:durability": {"max_durability": int(dur * du)}, "minecraft:enchantable": {"slot": es, "value": 15}, "minecraft:rarity": rare, "minecraft:repairable": {"repair_items": [{"items": [f"rw:essence_{mend}"], "repair_amount": 120}]}}, "equipment")
        w(f"{RP}/attachables/{s}_{part}.json", wear.attachable(s, part))
wear.write()
# armour skin: dark plate, gold trim, teal runes
P = icons.P
def armour(layer):
    im = Image.new("RGBA", (64, 32), (0, 0, 0, 0)); rng = np.random.default_rng(4)
    def box(u, v, wd, h, d, fn):
        for (x0, y0, ww, hh, side) in ((u + d, v, wd, d, "top"), (u + d + wd, v, wd, d, "bot"), (u, v + d, d, h, "r"), (u + d, v + d, wd, h, "f"), (u + d + wd, v + d, d, h, "l"), (u + 2 * d + wd, v + d, wd, h, "b")):
            for x in range(ww):
                for y in range(hh):
                    c = fn(side, x, y, ww, hh)
                    if c is not None: im.putpixel((x0 + x, y0 + y), P[c[0]][max(0, min(4, c[1]))] + (255,))
    sh = lambda x, y, ww, hh: 2 + (1 if y < 1 or x < 1 else 0) - (1 if y > hh - 2 or x > ww - 2 else 0)
    def head(s, x, y, ww, hh):
        if s == "bot": return None
        if s == "f" and ((2 <= x <= 5 and y > 4) or (y in (3, 4) and x in (1, 2, 5, 6))): return None
        if s in "fbtop" and x in (3, 4): return ("gold", 3 if x == 3 else 2)
        if y == hh - 1 or (s == "f" and y == 2): return ("gold", 2)
        if s in "rl" and (x, y) in ((3, 3), (4, 3), (3, 4), (4, 4), (3, 5)): return ("teal", 4)
        return ("dark", sh(x, y, ww, hh) + 1)
    def body(s, x, y, ww, hh):
        if s == "f":
            if abs(x - 3.5) + abs(y - 4) < 2: return ("teal", 4)
            if abs(x - 3.5) + abs(y - 4) < 3.2: return ("gold", 3)
            if y in (8,): return ("gold", 2)
        if s == "b" and x in (3, 4) and y % 3: return ("teal", 3)
        if s in "fb" and y == 0: return ("gold", 3)
        return ("dark", sh(x, y, ww, hh) + (1 if y in (5, 6) and s == "f" else 0) + 1)
    def arm(s, x, y, ww, hh):
        if s == "top": return ("gold", 3 if (x + y) % 3 else 4)
        if s == "bot" or y > 9: return None
        if y < 4: return ("gold", 3 - y // 2) if y in (0, 3) else ("dark", 3)
        if s == "r" and x in (1, 2) and y in (5, 6, 7): return ("teal", 4)
        return ("dark", sh(x, y, ww, hh) + 1)
    def leg(s, x, y, ww, hh):
        if layer == 1:
            if s == "bot": return ("dark", 0)
            if s == "top" or y < 7: return None
            return ("gold", 3) if y == 7 else (("teal", 4) if s == "f" and y == 10 and x in (1, 2) else ("dark", sh(x, y, ww, hh) + 1))
        if s in ("top", "bot"): return ("dark", 2)
        if y > 9: return None
        return ("gold", 3) if (s == "f" and 5 <= y <= 6 and x in (1, 2)) or y == 0 else ("dark", sh(x, y, ww, hh) + 1)
    if layer == 1: box(0, 0, 8, 8, 8, head); box(16, 16, 8, 12, 4, body); box(40, 16, 4, 12, 4, arm)
    else: box(16, 16, 8, 12, 4, lambda s, x, y, ww, hh: None if y < 8 or s in ("top", "bot") else (("gold", 3) if y == 8 else ("dark", 2)))
    box(0, 16, 4, 12, 4, leg)
    os.makedirs(f"{RP}/textures/models/armor", exist_ok=True); im.save(f"{RP}/textures/models/armor/rw_runeguard_{layer}.png")
armour(1); armour(2)

# ---- altar
def tile(n, base, fn):
    rng = np.random.default_rng(n); im = Image.new("RGBA", (16, 16))
    for x in range(16):
        for y in range(16):
            v = .5 + .22 * (rng.random() - .5) + (.18 if y < 2 or x < 1 else 0) - (.2 if y > 13 or x > 14 else 0); c = fn(x, y); im.putpixel((x, y), (P[c[0]][c[1]] if c else P[base][int(max(0, min(.99, v)) * 5)]) + (255,))
    os.makedirs(f"{RP}/textures/blocks/rw", exist_ok=True); im.save(f"{RP}/textures/blocks/rw/altar_{n}.png")
runes = {(4, 5), (5, 4), (6, 5), (5, 6), (5, 7), (5, 8), (10, 5), (11, 5), (10, 6), (10, 7), (11, 7), (10, 8), (7, 11), (8, 11), (7, 10), (8, 12)}
tile(1, "rock", lambda x, y: ("pink", 3) if (x, y) in runes else ("gold", 3 if y == 2 else 2) if y in (2, 13) else None)
tile(2, "rock", lambda x, y: ("pink", 3 + (abs(math.hypot(x - 7.5, y - 7.5) - 4) < .5)) if abs(math.hypot(x - 7.5, y - 7.5) - 4) < 1 else ("gold", 3) if abs(math.hypot(x - 7.5, y - 7.5) - 6.6) < .7 else ("violet", 1) if math.hypot(x - 7.5, y - 7.5) < 3 else None)
tile(3, "violet", lambda x, y: ("pink", 4) if (x + y) % 7 == 0 else ("pink", 3) if (x - y) % 6 == 0 else ("violet", 3 + (x < 8)))
def cube(o, s, t, rot=None, piv=None, uvs=16):
    f = lambda a, b: {"uv": [0, 0], "uv_size": [min(16, a), min(16, b)], "material_instance": t}
    c = {"origin": o, "size": s, "uv": {"north": f(s[0], s[1]), "south": f(s[0], s[1]), "east": f(s[2], s[1]), "west": f(s[2], s[1]), "up": {"uv": [0, 0], "uv_size": [16, 16], "material_instance": "top" if t == "side" and s[0] > 12 else t}, "down": {"uv": [0, 0], "uv_size": [16, 16], "material_instance": t}}}
    if rot: c["rotation"] = rot; c["pivot"] = piv
    return c
w(f"{RP}/models/blocks/rw_altar.geo.json", {"format_version": "1.16.0", "minecraft:geometry": [{"description": {"identifier": "geometry.rw_altar", "texture_width": 16, "texture_height": 16, "visible_bounds_width": 2, "visible_bounds_height": 2.5, "visible_bounds_offset": [0, .75, 0]}, "bones": [{"name": "altar", "pivot": [0, 0, 0], "cubes": [
    cube([-7, 0, -7], [14, 3, 14], "side"), cube([-4, 3, -4], [8, 6, 8], "side"), cube([-7.5, 9, -7.5], [15, 3, 15], "side"), *[cube([x, 12, z], [2, 3, 2], "side") for x in (-7.5, 5.5) for z in (-7.5, 5.5)], cube([-2, 12.6, -2], [4, 4, 4], "gem", [45, 45, 0], [0, 14, 0])]}]}]})
w(f"{BP}/blocks/altar.json", {"format_version": "1.21.90", "minecraft:block": {"description": {"identifier": "rw:altar", "menu_category": {"category": "items"}}, "components": {"minecraft:geometry": "geometry.rw_altar", "minecraft:material_instances": {"*": {"texture": "rw_altar_side", "render_method": "opaque"}, "side": {"texture": "rw_altar_side", "render_method": "opaque"}, "top": {"texture": "rw_altar_top", "render_method": "opaque"}, "gem": {"texture": "rw_altar_gem", "render_method": "opaque", "face_dimming": False, "ambient_occlusion": False}},
    "minecraft:collision_box": {"origin": [-7.5, 0, -7.5], "size": [15, 14, 15]}, "minecraft:selection_box": {"origin": [-7.5, 0, -7.5], "size": [15, 15, 15]}, "minecraft:light_emission": 11, "minecraft:light_dampening": 0, "minecraft:destructible_by_mining": {"seconds_to_destroy": 4}, "minecraft:destructible_by_explosion": {"explosion_resistance": 1200}, "minecraft:display_name": "tile.rw:altar.name", "minecraft:map_color": "#b57af2", "rw:altar": {}}}})
w(f"{RP}/textures/terrain_texture.json", {"resource_pack_name": "runewilds", "texture_name": "atlas.terrain", "padding": 8, "num_mip_levels": 4, "texture_data": {f"rw_altar_{n}": {"textures": f"textures/blocks/rw/altar_{i}"} for i, n in ((1, "side"), (2, "top"), (3, "gem"))}})
w(f"{RP}/blocks.json", {"format_version": "1.21.40", "rw:altar": {"sound": "amethyst_block"}})

# ---- recipes
def shaped(id, pat, key, out=None, n=1): w(f"{BP}/recipes/{id}.json", {"format_version": "1.20.10", "minecraft:recipe_shaped": {"description": {"identifier": f"rw:{id}"}, "tags": ["crafting_table"], "unlock": {"context": "AlwaysUnlocked"}, "pattern": pat, "key": {k: {"item": v if ":" in v else "minecraft:" + v} for k, v in key.items()}, "result": {"item": out or f"rw:{id}", "count": n}}})
def shapeless(id, ing): w(f"{BP}/recipes/{id}.json", {"format_version": "1.20.10", "minecraft:recipe_shapeless": {"description": {"identifier": f"rw:{id}"}, "tags": ["crafting_table"], "unlock": {"context": "AlwaysUnlocked"}, "ingredients": [{"item": i if ":" in i else "minecraft:" + i} for i in ing], "result": {"item": f"rw:{id}", "count": 1}}})
shapeless("grimoire", ["book", "amethyst_shard", "glowstone_dust"])
E = {r: f"rw:essence_{r}" for r in REALMS + ["star"]}; H = {r: f"rw:heart_{r}" for r in REALMS}
shapeless("journal", ["book", "feather"]); shapeless("guild_badge", ["paper", "gold_ingot", "string"])
if os.path.exists(f"{BP}/recipes/wayfinder.json"): os.remove(f"{BP}/recipes/wayfinder.json")
shaped("altar", ["QGQ", " D ", "OOO"], dict(Q="amethyst_shard", G="gold_ingot", D="diamond", O="obsidian"))
for r in REALMS: shaped(f"sigil_{r}", ["ESE", "SGS", "ESE"], dict(E=E[r], S="stone", G="gold_ingot"))
shaped("sigil_star", ["GEF", "EDE", "SEB"], dict(G=H["gloam"], F=H["frost"], S=H["sun"], D=H["deep"], B=H["ember"], E=E["star"]))
shaped("briarfang", [" EE", "EIE", "SE "], dict(E=E["gloam"], I="iron_sword", S="stick")); shaped("frostfang_blades", ["E E", "I I", "S S"], dict(E=E["frost"], I="iron_ingot", S="stick")); shaped("scorpion_glaive", [" EE", " SE", "S  "], dict(E=E["sun"], S="stick"))
shaped("geode_staff", [" EE", " AE", "S  "], dict(E=E["deep"], A="amethyst_shard", S="stick")); shaped("cinder_cleaver", ["EE ", "EIE", " S "], dict(E=E["ember"], I="iron_axe", S="stick")); shaped("rift_dagger", ["  E", "PE ", "SP "], dict(E=E["star"], P="ender_pearl", S="stick"))
shaped("grovebreaker", ["EHE", "EDE", " S "], dict(E=E["gloam"], H=H["gloam"], D="diamond", S="stick")); shaped("avalanche_maul", ["EHE", "EDE", " S "], dict(E=E["frost"], H=H["frost"], D="diamond", S="stick")); shaped("sun_disc", [" E ", "EHE", "DED"], dict(E=E["sun"], H=H["sun"], D="diamond"))
shaped("crown_reaper", ["EEH", " DS", "S  "], dict(E=E["deep"], H=H["deep"], D="diamond", S="stick")); shaped("dragonmaw_cannon", ["EEE", "DHI", " I "], dict(E=E["ember"], H=H["ember"], D="diamond", I="iron_ingot"))
shaped("stag_charm", ["ELE", "LDL", "ELE"], dict(E=E["gloam"], L="leather", D="gold_ingot")); shaped("wyvern_whistle", ["EDE", "BHB", "EDE"], dict(E=E["ember"], H=H["ember"], D="diamond", B="bone"))
shaped("rift_key", [" F ", "GPU", " D "], dict(F=E["frost"], G=E["gloam"], U=E["sun"], D=E["deep"], P="ender_pearl"))
shaped("soul_orb", [" A ", "GPG", " A "], dict(A="amethyst_shard", G="gold_ingot", P="ender_pearl"), n=2); shapeless("bond_flute", ["stick", "stick", "gold_ingot", "amethyst_shard"])
shaped("grave_bell", ["BEB", "EGE", "BEB"], dict(B="bone", E=E["deep"], G="gold_ingot")); shaped("storm_pearl", ["CEC", "EPE", "CEC"], dict(C="copper_ingot", E=E["frost"], P="ender_pearl"))
shaped("silk_idol", ["SES", "EGE", "SES"], dict(S="string", E=E["gloam"], G="gold_ingot")); shaped("drowned_bell", ["IEI", "EGE", "LEL"], dict(I="iron_ingot", E=E["frost"], G="gold_ingot", L="lapis_lazuli")); shaped("brass_key", ["CEC", "EGE", "CEC"], dict(C="copper_ingot", E=E["sun"], G="gold_ingot")); shaped("black_candle", ["CEC", "ESE", "CEC"], dict(C="coal", E=E["deep"], S="string"))
shaped("frozen_horn", ["SES", "EDE", "SES"], dict(S="packed_ice", E=E["frost"], D="diamond")); shaped("mountain_seed", ["CEC", "EDE", "CEC"], dict(C="stone", E=E["sun"], D="diamond")); shaped("tide_shell", ["PEP", "EDE", "PEP"], dict(P="prismarine_shard", E=E["frost"], D="diamond")); shaped("eclipse_disc", ["OEO", "EDE", "OEO"], dict(O="obsidian", E=E["deep"], D="diamond"))
shapeless("rift_horn", [E[r] for r in REALMS] + ["bone", "gold_ingot"])
A = dict(I="iron_ingot", E=E["deep"], G=E["star"])
shaped("runeguard_helmet", ["IEI", "I I"], A if 0 else dict(I="iron_ingot", E=E["deep"])); shaped("runeguard_chestplate", ["I I", "EEE", "IEI"], dict(I="iron_ingot", E=E["frost"])); shaped("runeguard_leggings", ["IEI", "I I", "E E"], dict(I="iron_ingot", E=E["ember"])); shaped("runeguard_boots", ["E E", "I I"], dict(I="iron_ingot", E=E["gloam"]))

shaped("moonveil", ["  E", " E ", "IE "], dict(E=E["star"], I="iron_sword")); shaped("tidebreaker", [" PE", "EIE", "P  "], dict(E=E["frost"], P="lapis_lazuli", I="iron_sword")); shaped("galesabre", ["  E", "FE ", "IF "], dict(E=E["star"], F="feather", I="iron_sword")); shaped("sunforged", ["EHE", "GDG", " I "], dict(E=E["sun"], H=H["sun"], G="gold_ingot", D="diamond", I="iron_sword"))
shaped("cinder_tome", ["EEE", "EBE", " E "], dict(E=E["ember"], B="book")); shaped("hailglass_orb", ["EGE", "GEG", " I "], dict(E=E["frost"], G="glass", I="iron_ingot")); shaped("stormcaller", ["CEC", " C ", " S "], dict(E=E["star"], C="copper_ingot", S="stick")); shaped("wildroot_staff", ["EME", " S ", " S "], dict(E=E["gloam"], M="emerald", S="stick"))
for s, r, m in (("thornweave", "gloam", "leather"), ("rimeplate", "frost", "iron_ingot"), ("sunscale", "sun", "gold_ingot"), ("voidwalker", "deep", "amethyst_shard"), ("emberlord", "ember", "iron_ingot")):
    k = dict(E=E[r], I=m); shaped(f"{s}_helmet", ["EIE", "I I"], k); shaped(f"{s}_chestplate", ["I I", "EIE", "IEI"], k); shaped(f"{s}_leggings", ["IEI", "E E", "I I"], k); shaped(f"{s}_boots", ["E E", "I I"], k)

# ---- where they live. (weight, group, biome tags any, surface | cave, max light)
BI = dict(gloam=["forest", "taiga", "jungle", "swamp", "birch", "roofed", "plains", "cherry_grove", "mangrove_swamp", "pale_garden"], frost=["frozen", "cold", "ice", "ice_plains", "snowy_slopes", "grove", "mountain", "mountains", "extreme_hills", "jagged_peaks", "taiga"], sun=["desert", "savanna", "mesa", "beach"])
COMMON = dict(mossback=8, thornling=(14, 2, 4), briarstalker=11, sporecap=12, gloamwing=9, hollowstag=8, frostfang=(12, 2, 3), iciclewraith=9, glaciercrab=9, snowlurker=8, rimeharpy=9, hoarram=10, dunescorpion=11, sandserpent=11, tombjackal=9, bombscarab=(12, 1, 2), dustdjinn=8, needleback=11,
              geodetortoise=9, lanternangler=8, screech=11, ribcrawler=(11, 2, 3), gazer=8, vaultsentinel=5, magmatoad=11, cinderknight=8, ashwing=8, slagsnail=9, cinderimp=(12, 2, 3), bonfiretotem=8, riftweaver=5, starjelly=5)
for id, v in COMMON.items():
    wt, lo, hi = v if isinstance(v, tuple) else (v, 1, 1); r = S[id]["realm"]; conds = []
    base = {"minecraft:herd": {"min_size": lo, "max_size": hi, "event": "rw:born", "event_skip_count": 0}, "minecraft:difficulty_filter": {"min": "easy", "max": "hard"}}
    def cond(weight, biome, light, extra): conds.append({**base, "minecraft:spawn_event": {"event": "rw:born"}, "minecraft:weight": {"default": weight}, "minecraft:brightness_filter": {"min": 0, "max": light, "adjust_for_weather": True}, "minecraft:biome_filter": biome, **extra})
    tag = lambda t: {"test": "has_biome_tag", "operator": "==", "value": t}
    if r in BI: cond(wt * 3, {"any_of": [tag(t) for t in BI[r]]}, 7, {"minecraft:spawns_on_surface": {}, "minecraft:density_limit": {"surface": 3}})
    if r == "deep": cond(wt * 3, tag("overworld"), 6, {"minecraft:spawns_underground": {}, "minecraft:height_filter": {"min": -63, "max": 30}, "minecraft:density_limit": {"underground": 4}})
    if r == "ember": cond(wt * 3, tag("nether"), 15, {"minecraft:spawns_underground": {}, "minecraft:spawns_on_surface": {}, "minecraft:density_limit": {"surface": 5, "underground": 5}}); cond(wt, tag("overworld"), 8, {"minecraft:spawns_underground": {}, "minecraft:height_filter": {"min": -63, "max": 0}, "minecraft:density_limit": {"underground": 2}})
    if r == "star": cond(wt * 3, tag("the_end"), 15, {"minecraft:spawns_on_surface": {}, "minecraft:density_limit": {"surface": 3}}); cond(wt, tag("overworld"), 5, {"minecraft:spawns_on_surface": {}, "minecraft:density_limit": {"surface": 1}})
    # the new biomes belong to their realms, by day too in the two bare ones
    for t, rs in (("rw_gloamwood", "gloam"), ("rw_fungal_glade", "gloam"), ("rw_frostmere", "frost"), ("rw_sunscar", "sun"), ("rw_amethyst_barrens", "deep"), ("rw_emberwaste", "ember")):
        if rs == r or (r == "star" and t == "rw_amethyst_barrens"): cond(wt * (4 if r != "star" else 2), tag(t), 15 if r in ("deep", "ember") else 9, {"minecraft:spawns_on_surface": {}, "minecraft:density_limit": {"surface": 5}})
    w(f"{BP}/spawn_rules/{id}.json", {"format_version": "1.8.0", "minecraft:spawn_rules": {"description": {"identifier": f"rw:{id}", "population_control": "monster"}, "conditions": conds}})

# ---- particles: one atlas of soft, glowing shapes
N = 64; at = np.zeros((N * 2, N * 4, 4), np.float32); yy, xx = np.mgrid[0:N, 0:N]; X = (xx + .5) / N * 2 - 1; Y = (yy + .5) / N * 2 - 1; Rr = np.hypot(X, Y); Th = np.arctan2(Y, X)
def cell(cx, cy, a, white=0): at[cy * N:(cy + 1) * N, cx * N:(cx + 1) * N, :3] = 1; at[cy * N:(cy + 1) * N, cx * N:(cx + 1) * N, 3] = np.clip(a, 0, 1)
cell(0, 0, np.clip(1 - Rr, 0, 1) ** 1.6)                                                       # soft dot
cell(1, 0, np.where(np.maximum(abs(X), abs(Y)) < .62, 1, 0) * .95)                             # square spark
cell(2, 0, np.exp(-((Rr - .82) / .07) ** 2) + .35 * np.exp(-((Rr - .7) / .14) ** 2) * (Rr < .95))    # ring
cell(3, 0, np.clip(.055 / (abs(X * Y) + .03) * np.clip(1 - Rr, 0, 1) ** 1.2, 0, 1))             # star glint
sw = (Th + math.pi) / (2 * math.pi); cell(0, 1, np.clip(1 - abs(Rr - .74) / (.04 + .22 * sw), 0, 1) ** .8 * np.clip(sw * 1.25, 0, 1) * (sw > .1))   # sweep: a tapering 330 degree cut
rng = np.random.default_rng(5); lump = sum(np.clip(1 - np.hypot(X - a, Y - b) / r, 0, 1) for a, b, r in [(rng.uniform(-.4, .4), rng.uniform(-.4, .4), rng.uniform(.35, .6)) for _ in range(9)]); cell(1, 1, np.floor(np.clip(lump * .6, 0, 1) * 5) / 5 * .8)   # puff
tick = (np.abs((Th / math.pi * 12) % 1 - .5) < .3); cell(2, 1, np.where((Rr > .8) & (Rr < .96), .95, 0) + np.where((Rr > .55) & (Rr < .72) & tick, .7, 0) + (Rr < .96) * .16)    # warning circle
sp = (Th / (2 * math.pi) * 3 + Rr * 1.6) % 1; cell(3, 1, np.clip(1 - abs(sp - .5) * 4, 0, 1) * np.clip(1 - Rr, 0, 1) ** .5 * np.clip(Rr * 3, 0, 1))     # swirl
os.makedirs(f"{RP}/textures/particle", exist_ok=True); Image.fromarray((at * 255).astype(np.uint8), "RGBA").save(f"{RP}/textures/particle/rw.png")
def particle(id, cell, n, life, size, shape, speed=0, acc=(0, 0, 0), drag=0, mode="rotate_xyz", fade="1 - v.particle_age / v.particle_lifetime", mat="particles_add", spin=None, light=1, emit=None, bright=1):
    c = {"minecraft:emitter_rate_instant": {"num_particles": n}, "minecraft:emitter_lifetime_once": {"active_time": .05}, **shape, "minecraft:particle_lifetime_expression": {"max_lifetime": life}, "minecraft:particle_initial_speed": speed,
         "minecraft:particle_motion_dynamic": {"linear_acceleration": list(acc), "linear_drag_coefficient": drag}, "minecraft:particle_appearance_billboard": {"size": [size, size], "facing_camera_mode": mode, "uv": {"texture_width": 256, "texture_height": 128, "uv": [cell[0] * 64, cell[1] * 64], "uv_size": [64, 64]}},
         "minecraft:particle_appearance_tinting": {"color": [f"math.min(1, variable.c.r * {bright})", f"math.min(1, variable.c.g * {bright})", f"math.min(1, variable.c.b * {bright})", fade]}}
    if spin: c["minecraft:particle_initial_spin"] = spin
    w(f"{RP}/particles/rw_{id}.particle.json", {"format_version": "1.10.0", "particle_effect": {"description": {"identifier": f"rw:{id}", "basic_render_parameters": {"material": mat, "texture": "textures/particle/rw"}}, "components": c}})
pt = {"minecraft:emitter_shape_point": {}}; flat = "emitter_transform_xz"; T = "v.particle_age / v.particle_lifetime"
sph = lambda r, d="outwards": {"minecraft:emitter_shape_sphere": {"radius": r, "direction": d}}
disc = lambda r, d, edge=False: {"minecraft:emitter_shape_disc": {"radius": r, "plane_normal": "y", "surface_only": edge, "direction": d}}
particle("burst", (1, 0), "6 + variable.k * 6", "math.random(0.35, 0.8)", f"(0.05 + v.particle_random_1 * 0.07) * (0.7 + variable.k * 0.3) * (1 - {T})", sph("0.15 * variable.k"), "math.random(1.5, 5) * (0.6 + variable.k * 0.4)", (0, -7, 0), 2.2, spin={"rotation": "math.random(0, 360)", "rotation_rate": "math.random(-300, 300)"})
particle("glint", (3, 0), 1, .32, f"variable.k * 0.75 * math.sin(({T}) * 180)", pt, bright=1.3, spin={"rotation": 15, "rotation_rate": 160})
particle("ring", (2, 0), 1, .45, f"variable.k * (0.25 + 0.95 * (1 - math.pow(1 - {T}, 3)))", pt, mode=flat)
particle("dust", (1, 1), "8 + variable.k * 4", "math.random(0.5, 1.0)", f"0.25 + v.particle_random_1 * 0.3 + ({T}) * 0.35", disc("variable.k * 0.45", "outwards"), "variable.k * math.random(0.9, 1.9)", (0, .5, 0), 3, mat="particles_blend", fade=f"0.55 * (1 - {T})", spin={"rotation": "math.random(0, 360)", "rotation_rate": "math.random(-40, 40)"})
particle("warn", (2, 1), 1, "variable.t", f"variable.k * (1.05 - 0.05 * math.cos(({T}) * 720))", pt, mode=flat, fade=f"0.45 + 0.55 * ({T})", spin={"rotation": 0, "rotation_rate": 50})
particle("slash", (0, 1), 1, .24, f"variable.k * (0.7 + 0.45 * ({T}))", pt, mode=flat, fade=f"1 - math.pow({T}, 2)", spin={"rotation": "variable.a", "rotation_rate": -620}, bright=1.25)
particle("cloud", (1, 1), "10 + variable.k * 5", "math.random(1.2, 2.6)", f"(0.4 + v.particle_random_1 * 0.45) * (0.6 + ({T}) * 0.7)", sph("variable.k * 0.7"), "math.random(0.2, 1)", (0, .35, 0), 1.2, mat="particles_blend", fade=f"0.6 * math.sin(({T}) * 180)", spin={"rotation": "math.random(0, 360)", "rotation_rate": "math.random(-30, 30)"})
particle("vortex", (0, 0), "14 + variable.k * 5", .7, f"0.16 * (1 - {T}) + 0.05", disc("variable.k", "inwards", True), "variable.k * 1.5", (0, 1.6, 0), .3)
particle("trail", (0, 0), 2, "math.random(0.25, 0.5)", f"(0.1 + variable.k * 0.13) * (1 - {T})", sph(.06), .3)
particle("wisp", (0, 0), 3, "math.random(0.6, 1.3)", f"(0.07 + v.particle_random_1 * 0.08) * (1 - {T})", sph("0.3 * variable.k"), .3, (0, 1.6, 0), 1)
particle("flame", (0, 0), 14, "math.random(0.45, 0.75)", f"0.16 + ({T}) * 0.95 * (0.7 + v.particle_random_1 * 0.5)", {"minecraft:emitter_shape_point": {"direction": ["variable.dx + math.random(-0.24, 0.24)", "variable.dy + math.random(-0.13, 0.13)", "variable.dz + math.random(-0.24, 0.24)"]}}, "math.random(11, 18)", (0, 1.5, 0), .9, fade=f"0.8 * (1 - {T})")

# ---- swings, skills and spells on the player (moves.py)
import moves
w(f"{RP}/animations/rw_player.animation.json", {"format_version": "1.10.0", "animations": moves.animations()})

# ---- portraits (spawn eggs + the journal) and icons
if "--icons" in sys.argv: arms.icons(f"{RP}/textures/items/rw"); wear.icons(f"{RP}/textures/items/rw")
if "--icons" in sys.argv: subprocess.run(["/home/claude/bp.sh", "/tmp/eggs", "64", "icons", *MOBS, *BOSSES])
if os.path.isdir("/tmp/eggs"):
    for id in MOBS + BOSSES:
        im = Image.open(f"/tmp/eggs/{id}.png").convert("RGBA"); bb = im.getbbox(); im = im.crop(bb); m = max(im.size); sq = Image.new("RGBA", (m, m)); sq.paste(im, ((m - im.width) // 2, (m - im.height) // 2)); sq.resize((64, 64), Image.LANCZOS).save(f"{RP}/textures/items/rw/egg_{id}.png")
if "--icons" in sys.argv:  # dragon eggs, photographed like the portraits
    subprocess.run(["/home/claude/bp.sh", "/tmp/deggs", "64", "icons", *["egg_" + i for i in EGGS]])
    for id in EGGS:
        im = Image.open(f"/tmp/deggs/egg_{id}.png").convert("RGBA"); im = im.crop(im.getbbox()); m = max(im.size); sq = Image.new("RGBA", (m, m)); sq.paste(im, ((m - im.width) // 2, (m - im.height) // 2)); sq.resize((64, 64), Image.LANCZOS).save(f"{RP}/textures/items/rw/dragon_egg_{id}.png")
for id in MOBS + BOSSES: tex[f"rw_egg_{id}"] = {"textures": f"textures/items/rw/egg_{id}"}
q = Image.new("RGBA", (32, 32))
for x in range(32):
    for y in range(32):
        d = 12 - math.hypot(x - 15.5, y - 15.5)
        if d > 0: q.putpixel((x, y), P["dark"][2 if d > 2 else 1] + (255,))
for x, y in [(13, 11), (14, 10), (15, 10), (16, 10), (17, 11), (18, 12), (18, 13), (17, 14), (16, 15), (15, 16), (15, 17), (15, 20), (15, 21)]:
    for a in (0, 1): q.putpixel((x + a - 1, y), P["star"][3] + (255,))
q.save(f"{RP}/textures/items/rw/unknown.png")
w(f"{RP}/textures/item_texture.json", {"resource_pack_name": "runewilds", "texture_name": "atlas.items", "texture_data": tex})
print("items", len(tex))
