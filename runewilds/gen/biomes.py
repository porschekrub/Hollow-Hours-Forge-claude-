"""Six new biomes for the overworld and the sky of the new dimension. They grow in new land only: chunks that already exist keep what they were."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); BP, RP = f"{HERE}/../addon/BP", f"{HERE}/../addon/RP"
def w(p, o): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(o, open(p, "w"), separators=(",", ":"))
m = lambda s: s if ":" in s else "minecraft:" + s
B = dict(  # top, middle, stone, sea floor | replaces | share | vanilla decoration tags | sky, fog, water, grass, leaves | temperature, rain
    gloamwood=("moss_block", "dirt", "stone", "mud", ["forest", "birch_forest", "roofed_forest", "flower_forest"], .42, ["animal", "forest", "roofed", "no_legacy_worldgen"], "#5a6fae", "#4a5f6e", "#1f6b5c", "#3f7a4a", "#2f8a6a", .7, .8, .012, .11),
    frostmere=("snow", "packed_ice", "stone", "gravel", ["ice_plains", "cold_taiga", "taiga", "ice_mountains", "cold_beach"], .5, ["animal", "frozen", "ice_plains", "mutated"], "#9fd0ff", "#cfe8ff", "#3d7fd6", "#a8d8d0", "#9ad0d8", 0.0, .5, .01, .09),
    sunscar=("red_sand", "orange_terracotta", "red_sandstone", "red_sand", ["desert", "savanna", "mesa", "savanna_plateau"], .45, ["desert", "mesa"], "#ffb765", "#ffcf8a", "#d08a3a", "#c9a24a", "#b8923a", 2.0, 0.0, .008, .08),
    amethyst_barrens=("calcite", "tuff", "tuff", "gravel", ["plains", "sunflower_plains", "extreme_hills", "meadow"], .3, [], "#7a5cc8", "#a58be0", "#6a45d0", "#8a7ac0", "#a070d0", .5, .3, .012, .11),
    emberwaste=("blackstone", "basalt", "blackstone", "magma", ["savanna", "jungle", "plains", "swampland", "desert"], .24, [], "#5a2a26", "#8a3a22", "#a8421c", "#7a3a22", "#b0502a", 2.0, 0.0, .02, .16),
    fungal_glade=("mycelium", "dirt", "stone", "mud", ["swampland", "forest", "jungle", "taiga"], .24, ["mooshroom_island"], "#b48ad8", "#c8a8d8", "#4a8a9a", "#8a9a5a", "#7aa04a", .9, 1.0, .01, .1),
)
def client(id, sky, fog, water, grass, leaf, a, b):
    w(f"{RP}/biomes/{id}.client_biome.json", {"format_version": "1.21.120", "minecraft:client_biome": {"description": {"identifier": f"rw:{id}"}, "components": {"minecraft:sky_color": {"sky_color": sky}, "minecraft:fog_appearance": {"fog_identifier": f"rw:fog_{id}"}, "minecraft:water_appearance": {"surface_color": water, "surface_opacity": .7}, "minecraft:grass_appearance": {"color": grass}, "minecraft:foliage_appearance": {"color": leaf}}}})
    w(f"{RP}/fogs/{id}.json", {"format_version": "1.16.100", "minecraft:fog_settings": {"description": {"identifier": f"rw:fog_{id}"}, "distance": {"air": {"fog_start": .55, "fog_end": 1.0, "fog_color": fog, "render_distance_type": "render"}, "weather": {"fog_start": .3, "fog_end": .9, "fog_color": fog, "render_distance_type": "render"}, "water": {"fog_start": 0, "fog_end": 40, "fog_color": water, "render_distance_type": "fixed"}}}})
def surface(top, mid, rock, sea): return {"minecraft:surface_builder": {"builder": {"type": "minecraft:overworld", "sea_floor_depth": 7, "sea_floor_material": m(sea), "foundation_material": m(rock) if rock in ("stone",) else "minecraft:stone", "mid_material": m(mid), "top_material": m(top), "sea_material": "minecraft:water"}}}
def main():
    for id, (top, mid, rock, sea, targets, amount, tags, sky, fog, water, grass, leaf, temp, rain, a, b) in B.items():
        w(f"{BP}/biomes/{id}.biome.json", {"format_version": "1.21.120", "minecraft:biome": {"description": {"identifier": f"rw:{id}"}, "components": {"minecraft:climate": {"downfall": rain, "temperature": temp}, **surface(top, mid, rock, sea),
            "minecraft:replace_biomes": {"replacements": [{"dimension": "minecraft:overworld", "targets": [m(t) for t in targets], "amount": amount, "noise_frequency_scale": 12}]}, "minecraft:tags": {"tags": ["overworld", "monster", "rw_" + id] + tags}}}})
        client(id, sky, fog, water, grass, leaf, a, b)
    w(f"{BP}/biomes/skylands.biome.json", {"format_version": "1.21.120", "minecraft:biome": {"description": {"identifier": "rw:skylands"}, "components": {"minecraft:climate": {"downfall": 0.0, "temperature": .8}, **surface("grass_block", "dirt", "stone", "gravel"), "minecraft:tags": {"tags": ["rw_skylands"]}}}})
    client("skylands", "#6a4ad0", "#c79af0", "#7a6af0", "#6ac07a", "#c070d0", 0, 0)
    w(f"{BP}/dimensions/skylands.json", {"format_version": "1.26.50", "minecraft:dimension": {"description": {"identifier": "rw:skylands"}, "components": {"minecraft:dimension_height": {"min_y": 0, "height_range": 256}, "minecraft:generation": {"generator_type": "void"}, "minecraft:default_biome": {"biome": "rw:skylands"}, "minecraft:clouds": {"height": 52}}}})
    # the Spire: where the dungeons stand
    w(f"{BP}/biomes/spire.biome.json", {"format_version": "1.21.120", "minecraft:biome": {"description": {"identifier": "rw:spire"}, "components": {"minecraft:climate": {"downfall": 0.0, "temperature": .8}, **surface("stone", "stone", "stone", "gravel"), "minecraft:tags": {"tags": ["rw_spire"]}}}})
    client("spire", "#120a2a", "#1d1238", "#4a3aa0", "#6a8a7a", "#7a60a0", 0, 0)
    w(f"{BP}/dimensions/spire.json", {"format_version": "1.26.50", "minecraft:dimension": {"description": {"identifier": "rw:spire"}, "components": {"minecraft:dimension_height": {"min_y": 0, "height_range": 256}, "minecraft:generation": {"generator_type": "void"}, "minecraft:default_biome": {"biome": "rw:spire"}, "minecraft:clouds": {"height": 20}}}})
    # columns of stone that stand in the two bare biomes, and small things on the ground
    def block(id, b, on, att=None): w(f"{BP}/features/{id}_block.json", {"format_version": "1.21.40", "minecraft:single_block_feature": {"description": {"identifier": f"rw:{id}_block"}, "places_block": b if isinstance(b, dict) else m(b), "enforce_placement_rules": False, "enforce_survivability_rules": False, "may_replace": ["minecraft:air", "minecraft:short_grass", "minecraft:snow_layer"]}})
    def column(id, b, h):
        block(id, b, None); w(f"{BP}/features/{id}_column.json", {"format_version": "1.21.40", "minecraft:scatter_feature": {"description": {"identifier": f"rw:{id}_column"}, "places_feature": f"rw:{id}_block", "distribution": {"iterations": h, "x": 0, "z": 0, "y": {"distribution": "fixed_grid", "extent": [0, h - 1], "step_size": 1}}}})
        w(f"{BP}/features/{id}_cluster.json", {"format_version": "1.21.40", "minecraft:scatter_feature": {"description": {"identifier": f"rw:{id}_cluster"}, "places_feature": f"rw:{id}_column", "distribution": {"iterations": 5, "x": {"distribution": "gaussian", "extent": [-1, 1]}, "z": {"distribution": "gaussian", "extent": [-1, 1]}, "y": "math.random_integer(-2, 0)"}}})
    def rule(id, feat, tag, n, chance): w(f"{BP}/feature_rules/{id}_rule.json", {"format_version": "1.21.40", "minecraft:feature_rules": {"description": {"identifier": f"rw:{id}_rule", "places_feature": f"rw:{feat}"}, "conditions": {"placement_pass": "surface_pass", "minecraft:biome_filter": [{"test": "has_biome_tag", "operator": "==", "value": tag}]}, "distribution": {"iterations": n, "x": {"distribution": "uniform", "extent": [0, 16]}, "z": {"distribution": "uniform", "extent": [0, 16]}, "y": "query.heightmap(variable.worldx, variable.worldz)", "scatter_chance": chance}}})
    column("amethyst", "amethyst_block", 5); column("basalt", "basalt", 6); block("magma", "magma", None); block("shroom", "shroomlight", None); block("crystal", "amethyst_cluster", None); block("calcite", "calcite", None)
    column("spire", "calcite", 9); column("ember", "gilded_blackstone", 3)
    rule("amethyst", "amethyst_cluster", "rw_amethyst_barrens", 1, 38); rule("spire", "spire_cluster", "rw_amethyst_barrens", 1, 14); rule("crystal", "crystal_block", "rw_amethyst_barrens", 3, 60)
    rule("basalt", "basalt_cluster", "rw_emberwaste", 1, 34); rule("ember", "ember_cluster", "rw_emberwaste", 1, 10); rule("magma", "magma_block", "rw_emberwaste", 3, 50); rule("shroom", "shroom_block", "rw_gloamwood", 1, 30)
    print("biomes", len(B) + 1)
main()
