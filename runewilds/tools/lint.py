#!/usr/bin/env python3
"""Checks that everything the resource pack points at exists, and that Molang is balanced."""
import glob, json, os, re, sys
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "addon"); RP, BP = A + "/RP", A + "/BP"; bad = []
J = lambda p: json.load(open(p, encoding="utf8"))
geo, anims, ctrls, rc, parts = {}, {}, set(), set(), set()
for f in glob.glob(RP + "/models/**/*.json", recursive=True):
    for g in J(f)["minecraft:geometry"]: geo[g["description"]["identifier"]] = {b["name"] for b in g["bones"]}
for f in glob.glob(RP + "/animations/**/*.json", recursive=True): anims.update(J(f)["animations"])
for f in glob.glob(RP + "/animation_controllers/**/*.json", recursive=True): ctrls |= set(J(f)["animation_controllers"])
for f in glob.glob(RP + "/render_controllers/*.json"): rc |= set(J(f)["render_controllers"])
for f in glob.glob(RP + "/particles/*.json"): parts.add(J(f)["particle_effect"]["description"]["identifier"])
def molang(s, where):
    if not isinstance(s, str): return
    if s.count("(") != s.count(")") or re.search(r"[^\w\s.()+\-*/%<>=!&|?:,;'\[\]{}]", s) or re.search(r"[+*/]\s*[*/)]|\(\s*\)", s): bad.append(f"molang {where}: {s[:90]}")
def walk(o, where):
    if isinstance(o, dict): [walk(v, where) for v in o.values()]
    elif isinstance(o, list): [walk(v, where) for v in o]
    else: molang(o, where)
tex = lambda t: os.path.exists(f"{RP}/{t}.png") or t.startswith("textures/misc/")
ents = {J(f)["minecraft:entity"]["description"]["identifier"] for f in glob.glob(BP + "/entities/*.json")}; cli = set()
items = J(RP + "/textures/item_texture.json")["texture_data"]
for f in glob.glob(RP + "/entity/**/*.json", recursive=True) + glob.glob(RP + "/attachables/*.json"):
    d = next(v for k, v in J(f).items() if k != "format_version")["description"]; id = d["identifier"]; cli.add(id)
    for t in d["textures"].values():
        if not tex(t): bad.append(f"{id} texture {t}")
    for g in d["geometry"].values():
        if g not in geo and not g.startswith("geometry.humanoid"): bad.append(f"{id} geometry {g}")
    bones = set().union(*[geo.get(g, set()) for g in d["geometry"].values()])
    for a in d.get("animations", {}).values():
        if a.startswith("controller."):
            if a not in ctrls: bad.append(f"{id} controller {a}")
        elif a not in anims: bad.append(f"{id} animation {a}")
        else:
            for b in anims[a].get("bones", {}):
                if b not in bones: bad.append(f"{id} {a} bone {b}")
    for r in d["render_controllers"]:
        if r not in rc and not r.startswith(("controller.render.item_default", "controller.render.armor")): bad.append(f"{id} rc {r}")
    e = d.get("spawn_egg", {}).get("texture")
    if e and e not in items: bad.append(f"{id} egg {e}")
    walk(d.get("scripts", {}).get("pre_animation", []), id)
if ents - cli: bad.append(f"no client file {ents - cli}")
for n, a in anims.items(): walk(a.get("bones", {}), n)
for k, v in items.items():
    if not tex(v["textures"]): bad.append(f"item {k}")
src = "".join(open(f, encoding="utf8").read() for f in glob.glob(BP + "/scripts/*.js"))
for n in set(re.findall(r'"(burst|glint|ring|dust|warn|slash|cloud|vortex|trail|wisp|flame)"', src)):
    if "rw:" + n not in parts: bad.append("particle " + n)
lang = {l.split("=")[0] for l in open(RP + "/texts/en_US.lang", encoding="utf8")}; th = {l.split("=")[0] for l in open(RP + "/texts/th_TH.lang", encoding="utf8")}
if lang ^ th: bad.append(f"lang {lang ^ th}")
for k in set(re.findall(r'"(rw\.[a-z_.0-9]+)"', src)):
    if k not in lang and not k.endswith("."): bad.append("word " + k)
for f in glob.glob(BP + "/items/*.json"):
    n = J(f)["minecraft:item"]["components"]["minecraft:display_name"]["value"]
    if n not in lang: bad.append("word " + n)
for d, _, fs in os.walk(os.path.dirname(BP.rstrip("/")) if BP.rstrip("/").endswith("BP") else BP):  # English only: nothing in the packs may hold another script
    for n in fs:
        if n.endswith((".json", ".lang", ".js", ".txt", ".material")) and re.search("[\u0e00-\u0e7f]", open(os.path.join(d, n), encoding="utf8").read()): bad.append("Thai in " + n)
print("\n".join(bad) or f"lint ok: {len(ents)} entities, {len(anims)} animations, {len(items)} item pictures, {len(lang)} words"); sys.exit(bool(bad))
