#!/usr/bin/env python3
"""Helper Buddy's Bedrock look, made from the Java edition's model: the GeckoLib geometry and its 95 animations, the 18
outfits with their glow, the animation controllers that play them, and the list the scripts use to name a move.

    python3 tools/make_helper_rp.py <java assets/helperbuddy folder> helper-buddy

How the moves are put together: idle / walk / run / sit / swim are loops cut into five parts (right arm, left arm, head,
body, legs), each with its own weight. A move ("wave", "mine_a" ...) comes as one number in the property helper:act:
its place in the list * 32 + which of the five parts it uses. Those parts of the loop fade out while it plays, so the
helper can walk and wave at once and nothing jumps.
"""
import json
import os
import re
import sys

import numpy as np
from PIL import Image

SRC, OUT = sys.argv[1], sys.argv[2]
RP, BP = OUT + "/RP", OUT + "/BP"
PARTS = {"ra": ["rightArm", "rightItem"], "la": ["leftArm"], "hd": ["head", "antenna"], "bd": ["body", "belt", "backpack", "scarf", "scarfTail"], "rt": ["root", "rightLeg", "leftLeg"]}
BIT = {"ra": 1, "la": 2, "hd": 4, "bd": 8, "rt": 16}
PART_OF = {b: p for p, bs in PARTS.items() for b in bs}
P = "animation.helper."

IDLES = ["idle", "idle_sway", "idle_hands_back", "idle_arms_crossed", "idle_bob"]
WALKS = ["walk", "walk_skip", "walk_swagger", "walk_tiptoe"]
RUNS = ["run", "run_ninja", "run_happy"]
SITS = ["sit", "sit_swing"]
LOOPS = ["ko"] + SITS + ["swim"] + RUNS + WALKS + IDLES + ["lead"]
WORK = ["mine_a", "mine_b", "chop_a", "chop_b", "dig_a", "dig_b", "plant", "craft", "eat", "eat_nom", "work", "place", "place_left", "place_crouch"]


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))


anims = json.load(open(SRC + "/animations/entity/helper.animation.json", encoding="utf8"))["animations"]
anims = {k[len(P):]: v for k, v in anims.items()}
out, names = {}, {}


def at(ch, t):
    ks = sorted((float(k), v) for k, v in ch.items())
    return [np.interp(t, [k for k, _ in ks], [v[i] for _, v in ks]) for i in range(3)]


for n, a in anims.items():
    r = a["bones"].get("root", {})
    # somersaults turn around the middle of the body, not around the feet (the head went through the ground)
    if isinstance(r.get("rotation"), dict) and max(abs(v[0]) for v in r["rotation"].values()) > 300:
        pos = r.get("position", {"0.0": [0, 0, 0]})
        r["position"] = {}
        for k in sorted({*r["rotation"], *pos}, key=float):
            m, x = at(pos, float(k)), np.radians(at(r["rotation"], float(k))[0])
            r["position"][k] = [round(m[0], 2), round(float(m[1] + 12 * (1 - np.cos(x))), 2), round(float(m[2] + 12 * np.sin(x)), 2)]
        print("somersault:", n)
# "boo": the arms go up and apart, like claws, not across the face
for b in ("rightArm", "leftArm"):
    for v in anims["boo"]["bones"][b]["rotation"].values():
        v[2] = round(v[2] * float(np.cos(np.radians(v[0]))) * 0.8, 2)


def mask(a):
    m = 0
    for b in a["bones"]:
        m |= BIT[PART_OF[b]]
    return m


# ---- loops, cut into parts
for n in LOOPS:
    a = anims[n]
    for p, bs in PARTS.items():
        bones = {b: v for b, v in a["bones"].items() if b in bs}
        if not bones:
            continue
        o = {"loop": True, "animation_length": a["animation_length"], "bones": bones}
        if n in WALKS or n in RUNS or n == "lead":
            o["anim_time_update"] = "q.anim_time + q.delta_time * v.rate"
        out[f"{P}l_{n}_{p}"] = o
        names[f"l_{n}_{p}"] = f"{P}l_{n}_{p}"
# ---- moves: played once; the ones of a job also over and over
moves = [n for n in anims if n not in LOOPS and n != "work"]
acts = [(n, False) for n in moves] + [(n, True) for n in WORK]
table = {}
for i, (n, loop) in enumerate(acts, 1):
    a = anims[n]
    key = n + ("_loop" if loop else "")
    out[P + key] = {**({"loop": True} if loop else {}), "animation_length": a["animation_length"], "bones": a["bones"]}
    names["a_" + key] = P + key
    table[key] = [i * 32 + mask(a), round(a["animation_length"] * 20)]
out[P + "look"] = {"loop": True, "bones": {"head": {"rotation": ["q.target_x_rotation * v.look", "math.clamp(q.target_y_rotation, -75, 75) * v.look", 0.0]}}}
names["look"] = P + "look"
write(RP + "/animations/helper.animation.json", {"format_version": "1.8.0", "animations": out})

# ---- controllers
base = {n: i for i, n in enumerate(LOOPS)}
states = {}
for n, i in base.items():
    fast = n in WALKS or n in RUNS
    states[n] = {
        "animations": [{f"l_{n}_{p}": f"v.w{p}"} for p in PARTS if f"l_{n}_{p}" in names],
        "transitions": [{m: f"v.base == {k}"} for m, k in base.items() if m != n],
        "blend_transition": 0.2 if fast else 0.3,
    }
body = {"initial_state": "idle", "states": states}
st = {"default": {"transitions": [{k: f"v.act == {v[0] // 32}"} for k, v in table.items()], "blend_transition": 0.12}}
for k, v in table.items():
    st[k] = {"animations": ["a_" + k], "transitions": [{"default": f"v.act != {v[0] // 32}"}], "blend_transition": 0.18}
write(RP + "/animation_controllers/helper.animation_controllers.json", {"format_version": "1.10.0", "animation_controllers": {
    "controller.animation.helper.body": body, "controller.animation.helper.act": {"initial_state": "default", "states": st}}})

# ---- the entity
skins = 18
tex = {f"s{i}": f"textures/entity/helper/helper_{i}" for i in range(skins)}
tex["s18"] = "textures/entity/helper/helper_scary"
STY = "q.property('helper:style')"
pre = [
    "v.sp = v.sp + (q.ground_speed - v.sp) * math.min(1.0, q.delta_time * 9.0);",
    "v.gait = v.sp > 4.7 ? 2.0 : (v.sp > 0.45 ? ((v.gait == 2.0 && v.sp > 4.0) ? 2.0 : 1.0) : 0.0);",
    "v.rate = v.gait == 2.0 ? math.clamp(v.sp / 5.4, 0.75, 1.6) : math.clamp(v.sp / 3.4, 0.6, 1.5);",
    f"v.base = q.property('helper:ko') ? {base['ko']} : (q.property('helper:sit') ? {base['sit']} + math.floor({STY} / 60) : (q.is_in_water && !q.is_on_ground ? {base['swim']} : "
    f"(v.gait == 2.0 ? {base['run']} + math.mod(math.floor({STY} / 20), 3) : (v.gait == 1.0 ? {base['walk']} + math.mod(math.floor({STY} / 5), 4) : {base['idle']} + math.mod({STY}, 5)))));",
    "v.act = q.property('helper:ko') ? 0.0 : math.floor(q.property('helper:act') / 32);",
    "v.m = v.act == 0.0 ? 0.0 : math.mod(q.property('helper:act'), 32);",
    "v.k = math.min(1.0, q.delta_time * 11.0);",
]
for p, bit in BIT.items():
    pre.append(f"v.w{p} = v.w{p} + (1.0 - math.mod(math.floor(v.m / {bit}), 2) - v.w{p}) * v.k;")
pre.append("v.look = v.look + ((q.property('helper:ko') ? 0.0 : 1.0) - v.look) * v.k;")
write(RP + "/entity/helper.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": {
    "identifier": "helper:helper",
    "materials": {"default": "entity_emissive_alpha"},
    "textures": tex,
    "geometry": {"default": "geometry.helper"},
    "render_controllers": ["controller.render.helper"],
    "spawn_egg": {"base_color": "#f2b632", "overlay_color": "#2f5aa8"},
    "enable_attachables": True,
    "scripts": {
        "initialize": ["v.sp = 0.0;", "v.gait = 0.0;", "v.look = 1.0;"] + [f"v.w{p} = 1.0;" for p in PARTS],
        "pre_animation": pre,
        "animate": ["look", "body", "act"],
    },
    "animations": {**names, "body": "controller.animation.helper.body", "act": "controller.animation.helper.act"},
}}})
write(RP + "/render_controllers/helper.render_controllers.json", {"format_version": "1.8.0", "render_controllers": {"controller.render.helper": {
    "arrays": {"textures": {"Array.skins": [f"Texture.s{i}" for i in range(skins + 1)]}},
    "geometry": "Geometry.default", "materials": [{"*": "Material.default"}], "textures": ["Array.skins[q.property('helper:skin')]"]}}})

# ---- the model: as it is, with the item held where Bedrock hands hold it
geo = json.load(open(SRC + "/geo/entity/helper.geo.json", encoding="utf8"))
bones = {b["name"]: b for b in geo["minecraft:geometry"][0]["bones"]}
arm = bones["rightArm"]["cubes"][0]
bones["rightItem"]["pivot"] = [arm["origin"][0] + arm["size"][0] / 2, arm["origin"][1] + 2.5, arm["origin"][2] + arm["size"][2] / 2 + 1]
geo["minecraft:geometry"][0]["description"].update(visible_bounds_width=3, visible_bounds_height=4)
write(RP + "/models/entity/helper.geo.json", geo)

# ---- outfits: glowing pixels are the ones with little alpha (what this material reads as "lit by itself")
os.makedirs(RP + "/textures/entity/helper", exist_ok=True)
for n in [str(i) for i in range(skins)] + ["scary"]:
    a = np.array(Image.open(f"{SRC}/textures/entity/helper/helper_{n}.png").convert("RGBA")).astype(float)
    g = np.array(Image.open(f"{SRC}/textures/entity/helper/helper_{n}_glow.png").convert("RGBA")).astype(float)
    solid, ga = a[..., 3] >= 128, g[..., 3] / 255
    rgb = np.maximum(a[..., :3], g[..., :3] * ga[..., None])
    al = np.where(ga > 0, np.clip(255 * (1 - ga), 4, 250), 255)
    o = np.dstack([rgb, al])
    o[~solid & (ga <= 0)] = 0
    Image.fromarray(o.astype("uint8"), "RGBA").save(f"{RP}/textures/entity/helper/helper_{n}.png")

# ---- what the scripts need: every move's number and length (ticks)
js = "// Made by tools/make_helper_rp.py: each move of the model as [number for helper:act, length in ticks].\nexport const MOVES = {\n"
js += "".join(f"    {k}: [{v[0]}, {v[1]}],\n" for k, v in table.items()) + "};\n"
open(BP + "/scripts/anim_data.js", "w", encoding="utf8").write(js)
print(len(moves), "moves,", len(WORK), "work loops,", len(LOOPS), "body loops,", len(out), "animations; highest", max(v[0] for v in table.values()))
