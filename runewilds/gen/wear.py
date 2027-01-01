"""Armour with real shapes: plates, horns, antlers, cloth that moves. Same boxes, same low pictures as the creatures, hung on the bones of whoever wears it."""
from core import *
from arms import lit, GOLD, STEEL, IRON, LEATHER

BONES = dict(waist=(None, (0, 12, 0)), body=("waist", (0, 24, 0)), head=("body", (0, 24, 0)), rightArm=("body", (-5, 22, 0)), leftArm=("body", (5, 22, 0)), rightLeg=("body", (-1.9, 12, 0)), leftLeg=("body", (1.9, 12, 0)))
PARTS = ("helmet", "chestplate", "leggings", "boots")
WEAR, SWAY = {}, {}
def wear(**sway):
    def deco(f): WEAR[f.__name__] = f; SWAY[f.__name__] = sway; return f
    return deco
S2 = ((-1, "right"), (1, "left"))

def plain(m, part, hull, under, trim, sleeve=7.4):
    """the plates every set starts from"""
    b = m.b
    if part == "helmet":
        b("head", 0, 30.4, 0, 9.6, 2.4, 9.6, hull); b("head", 0, 24.6, 4.5, 9.4, 6.6, 1.2, hull); b("head", 0, 29.2, -4.6, 9.8, 1.8, 1.2, trim)
        for s, _ in S2: b("head", s * 4.6, 25, .6, 1.2, 6, 8, hull); b("head", s * 4.4, 23.8, -3.2, 1.4, 4, 2.2, trim)
    if part == "chestplate":
        b("body", 0, 16.6, 0, 9.2, 7.8, 5.4, hull); b("body", 0, 12, 0, 8.8, 5, 5, under); b("body", 0, 23.2, 0, 7, 1.6, 6, trim); b("body", 0, 16, 0, 9.5, 1.2, 5.7, trim)
        for s, n in S2: b(n + "Arm", s * 6, 24 - sleeve, 0, 4.9, sleeve, 4.9, under); b(n + "Arm", s * 6.3, 21.4, 0, 5.8, 3.4, 5.8, hull); b(n + "Arm", s * 6, 12.8, 0, 5.1, 3.4, 5.1, hull)
    if part == "leggings":
        b("body", 0, 11, 0, 9, 2.6, 5.1, trim)
        for s, n in S2: b(n + "Leg", s * 2, 4.6, 0, 4.5, 7.2, 4.5, under); b(n + "Leg", s * 2.4, 7.2, 0, 4.5, 4.6, 5.2, hull); b(n + "Leg", s * 2, 4.4, -2.3, 3.4, 2.6, 1.2, trim)
    if part == "boots":
        for s, n in S2: b(n + "Leg", s * 2.1, -.2, 0, 4.9, 5, 4.9, hull); b(n + "Leg", s * 2.1, -.2, -3, 4.2, 2.4, 1.8, hull); b(n + "Leg", s * 2.1, 4.4, 0, 5.3, 1.2, 5.3, trim)

@wear()
def thornweave(m, part):
    """what the Gloamwood lends to friends"""
    b, r = m.b, m.r; bark = Mat("bark", "bark", lift=.08); leaf = Mat("leaf", "leaf", lift=.14); moss = Mat("leaf", "moss", lift=.1); eye = lit("green", "lime"); horn = Mat("bone", "bone")
    plain(m, part, bark, moss, leaf)
    if part == "helmet":
        for s, _ in S2: b("head", s * 4, 32.4, 1, 1.4, 3, 1.4, horn); b("head", s * 5.4, 34.6, 1, 3.6, 1.4, 1.4, horn); b("head", s * 6.8, 35.6, 1, 1.3, 3.6, 1.3, horn); b("head", s * 5, 35.8, 1, 1.1, 2, 1.1, horn); b("head", s * 8.2, 37.6, 1, 2, 1.1, 1.1, horn)
        b("head", 0, 32.2, 0, 7, 1.4, 7, leaf); b("head", 0, 30.6, -5, 2, 2, 1, eye)
    if part == "chestplate":
        b("body", 0, 18.6, -2.9, 2.6, 2.6, 1, eye); b("body", 0, 17.6, -2.6, 5, 4.6, .8, leaf)
        for s, n in S2: b(n + "Arm", s * 7.2, 23.6, 0, 5.6, 1.6, 6.4, leaf); b(n + "Arm", s * 8.6, 21.4, 0, 1.6, 2.6, 5, leaf); b(n + "Arm", s * 7, 25, 1.4, 1.1, 2.4, 1.1, horn); b(n + "Arm", s * 7.6, 25, -1.4, 1.1, 1.6, 1.1, horn)
    if part == "leggings":
        b("body", 0, 11.2, -2.7, 2, 2, .8, eye)
        for s, n in S2: b(n + "Leg", s * 4.5, 6.4, 0, .9, 4, 3.6, leaf)
    if part == "boots":
        for s, n in S2: b(n + "Leg", s * 4.8, 2.4, .8, .9, 3, 2, leaf); b(n + "Leg", s * 2.1, 1, -4, 1.2, 1.2, 1, horn)

@wear()
def rimeplate(m, part):
    """a glacier, worn"""
    b, r = m.b, m.r; ice = Mat("crystal", "ice", "cyan", gi=.3, lift=.05); plate = Mat("metal", "steel", lift=.12); fur = Mat("fur", "fur_white", lift=.1); glow = lit("ice", "cyan")
    plain(m, part, plate, Mat("metal", "slate", lift=.1), ice)
    if part == "helmet":
        for x, h in ((-4, 2.6), (-2, 4), (0, 6), (2, 4), (4, 2.6)): b("head", x, 32, -4, 1.5, h, 1.5, ice)
        for s, _ in S2: b("head", s * 5.2, 30.4, 1, 1.4, 4.4, 2, ice); b("head", s * 5.2, 30, 4, 1.2, 3, 1.6, ice)
        b("head", 0, 30, -5.4, 1.8, 1.8, .8, glow)
    if part == "chestplate":
        b("body", 0, 23.2, .4, 9.6, 2.6, 7, fur); b("body", 0, 18, -2.9, 2, 4, 1, glow); b("body", -2.2, 18.6, -2.8, 1.6, 2.4, .8, ice); b("body", 2.2, 18.6, -2.8, 1.6, 2.4, .8, ice)
        for s, n in S2: b(n + "Arm", s * 7, 24.2, 0, 2, 3.8, 2, ice); b(n + "Arm", s * 8.8, 23, .2, 1.8, 3.2, 1.8, ice); b(n + "Arm", s * 6, 24.4, 2, 1.6, 2.4, 1.6, ice); b(n + "Arm", s * 6, 16, 0, 5.4, 1.4, 5.4, fur)
    if part == "leggings":
        b("body", 0, 10.2, 0, 9.4, 1.6, 5.6, fur)
        for s, n in S2: b(n + "Leg", s * 2.2, 5.6, -2.8, 1.8, 3, .8, ice)
    if part == "boots":
        for s, n in S2: b(n + "Leg", s * 2.1, 4.8, 0, 5.8, 1.8, 5.8, fur); b(n + "Leg", s * 2.1, 2, -3.2, 1.4, 1.6, 1.4, ice)

@wear(cloth=(0, 1.2, 6))
def sunscale(m, part):
    """armour for a king who never saw a battle"""
    b, r = m.b, m.r; gold = Mat("scale", "gold", lift=.08); sand = Mat("cloth", "sand", lift=.1); red = Mat("cloth", "sunred", lift=.06); sun = lit("lava", "gold")
    plain(m, part, gold, sand, Mat("metal", "gold", lift=.1))
    if part == "helmet":
        for s, _ in S2: b("head", s * 5.6, 22, .8, 1.4, 9, 5.4, red); b("head", s * 5.8, 20.4, .8, 1.2, 2, 4.6, GOLD)
        b("head", 0, 32.4, .4, 7.4, 2, 7.4, red); b("head", 0, 32, -4.8, 4.6, 4.6, 1, GOLD); b("head", 0, 33, -5.2, 2.6, 2.6, 1, sun); b("head", -3.4, 33.6, -4.8, 1.2, 1.4, .8, GOLD); b("head", 3.4, 33.6, -4.8, 1.2, 1.4, .8, GOLD); b("head", 0, 36.4, -4.8, 1.4, 1.6, .8, GOLD)
    if part == "chestplate":
        b("body", 0, 21.4, 0, 9.8, 1.4, 6, red); b("body", 0, 18, -3, 3, 3, 1, sun); b("body", 0, 17.4, -2.7, 5, 4.2, .8, GOLD)
        for s, n in S2: b(n + "Arm", s * 7, 24.2, 0, 5, 1.4, 6.2, GOLD); b(n + "Arm", s * 9, 22, 0, 1.2, 3.4, 4.6, GOLD); b(n + "Arm", s * 7.4, 25.4, 0, 1.6, 1.4, 1.6, sun)
    if part == "leggings":
        m.bone("rw_cloth", "body", (0, 12, -2.7)); b("rw_cloth", 0, 4.6, -3, 3.4, 7.6, .7, red); b("rw_cloth", 0, 3.8, -3, 3.6, 1.2, .9, GOLD); b("body", 0, 11.4, -2.9, 2, 2, .9, sun)
    if part == "boots":
        for s, n in S2: b(n + "Leg", s * 4.9, 3.6, .6, 1, 3.4, 2.4, GOLD); b(n + "Leg", s * 2.1, 2.2, -4, 1.4, 2, 1, GOLD)

@wear(cape=(6, 1.1, 2.5))
def voidwalker(m, part):
    """cut from a night that did not end"""
    b, r = m.b, m.r; cloth = Mat("cloth", "void", lift=.16); robe = Mat("cloth", "robe", lift=.1); cr = Mat("crystal", "purple", "violet", gi=.6); eye = lit("violet", "violet"); trim = Mat("metal", "violet", lift=.06)
    plain(m, part, cloth, robe, trim)
    if part == "helmet":
        b("head", 0, 32.2, 1, 8, 1.8, 8, cloth); b("head", 0, 33.4, 3, 5, 1.8, 5, cloth); b("head", 0, 30.6, -5.2, 10.4, 2, 1.4, cloth)
        for s, _ in S2: b("head", s * 5, 24, -4, 1.4, 7, 2.2, cloth); b("head", s * 6.8, 31.4, .6, 1.4, 3.2, 1.4, cr); b("head", s * 6.8, 30, .6, .9, 1, .9, eye)
        b("head", 0, 34.8, -2.6, 1.6, 2.6, 1.6, cr)
    if part == "chestplate":
        b("body", 0, 18.8, -3, 2.2, 2.8, 1, eye); b("body", -3, 17, -2.8, 1.4, 6, .8, trim); b("body", 3, 17, -2.8, 1.4, 6, .8, trim); m.bone("rw_cape", "body", (0, 23.6, 3)); b("rw_cape", 0, 6, 3.4, 8.6, 17.6, .8, cloth); b("rw_cape", 0, 5, 3.4, 8.8, 1.4, 1, trim); b("rw_cape", 0, 13, 3.9, 2.4, 5, .6, eye)
        for s, n in S2: b(n + "Arm", s * 7, 24.2, 0, 1.8, 3.6, 1.8, cr); b(n + "Arm", s * 8.6, 24, 1.2, 1.4, 2.4, 1.4, cr); b(n + "Arm", s * 8.4, 24, -1.4, 1.2, 1.8, 1.2, cr)
    if part == "leggings":
        b("body", 0, 11.4, -2.8, 2, 2, .8, eye)
        for s, n in S2: b(n + "Leg", s * 2.2, 5.2, 2.6, 4, 6.4, .8, cloth)
    if part == "boots":
        for s, n in S2: b(n + "Leg", s * 4.8, 3, 0, 1, 2.6, 1.4, cr); b(n + "Leg", s * 2.1, 1.4, -4, 1.2, 1, .8, eye)

@wear()
def emberlord(m, part):
    """still warm from the forge"""
    b, r = m.b, m.r; rock = Mat("magma", "basalt", "lava", lift=.06); dark = Mat("metal", "ash", lift=.1); lava = lit("lava", "lava"); horn = Mat("bone", "ash", lift=.14); ember = Mat("metal", "ember", lift=.04)
    plain(m, part, rock, dark, ember)
    if part == "helmet":
        for s, _ in S2: b("head", s * 5.6, 30, 0, 2, 2.6, 2.6, horn); b("head", s * 7.2, 31.2, 0, 2, 2.4, 2.2, horn); b("head", s * 8.2, 33, 0, 1.6, 3, 1.8, horn); b("head", s * 7.8, 35.8, 0, 1.2, 2, 1.2, lava)
        b("head", 0, 32.4, 0, 2, 2.4, 8, ember); b("head", 0, 34.6, .6, 1.4, 1.8, 6, lava); b("head", 0, 26.4, -5, 1.6, 3.4, 1, ember)
    if part == "chestplate":
        b("body", 0, 17.4, -2.9, 1.4, 5, 1, lava); b("body", -2.4, 19.6, -2.9, 2.4, 1.2, .9, lava); b("body", 2.4, 19.6, -2.9, 2.4, 1.2, .9, lava)
        for y in (15, 18, 21): b("body", 0, y, 3.2, 1.8, 2, 1.8, horn)
        for s, n in S2: b(n + "Arm", s * 7.4, 23.8, 0, 6, 2, 6.6, rock); b(n + "Arm", s * 8.6, 25.4, 0, 1.6, 3, 1.6, horn); b(n + "Arm", s * 8.6, 28, 0, 1, 1.4, 1, lava); b(n + "Arm", s * 6, 13.6, -2.7, 2, 1.4, .6, lava)
    if part == "leggings":
        b("body", 0, 11.2, -2.8, 3, 2.2, .9, lava)
        for s, n in S2: b(n + "Leg", s * 4.6, 7.6, 0, 1, 3.6, 2, horn)
    if part == "boots":
        for s, n in S2: b(n + "Leg", s * 2.1, 2.4, -2.7, 2.4, 1, .6, lava); b(n + "Leg", s * 2.1, .2, -4.2, 1.4, 1.6, 1.2, horn); b(n + "Leg", s * 2.1, 3, 2.9, 1.4, 1.4, 1.4, horn)

@wear(cape=(6, 1.1, 2.5))
def guildmaster(m, part):
    """earned, never sold"""
    b, r = m.b, m.r; white = Mat("metal", "snow", lift=.08); blue = Mat("cloth", "deep", lift=.24); gold = Mat("metal", "gold", lift=.1); gem = lit("cyan", "cyan"); wing = Mat("fur", "fur_white", lift=.14)
    plain(m, part, white, Mat("metal", "slate", lift=.14), gold)
    if part == "helmet":
        b("head", 0, 32.4, .6, 1.8, 3, 9, blue); b("head", 0, 34.6, 2.4, 1.8, 2.6, 7.4, blue); b("head", 0, 29.4, -5.2, 2.4, 3.6, 1, gold); b("head", 0, 30.2, -5.7, 1.4, 1.6, .8, gem)
        for s, _ in S2: b("head", s * 5.6, 28, .4, 1.2, 4, 3, gold); b("head", s * 6.2, 30, 2.4, 1, 4, 2.4, wing); b("head", s * 6.2, 32, 4.4, 1, 3.6, 2, wing); b("head", s * 6.2, 34, 6, .9, 2.8, 1.6, wing)
    if part == "chestplate":
        b("body", 0, 18.4, -3, 2.4, 3, 1, gem); b("body", 0, 17.4, -2.7, 6, 1.2, .8, gold); b("body", 0, 21.6, -2.7, 6, 1.2, .8, gold); m.bone("rw_cape", "body", (0, 23.6, 3)); b("rw_cape", 0, 5, 3.4, 9, 18.6, .8, blue); b("rw_cape", 0, 4, 3.4, 9.2, 1.4, 1, gold); b("rw_cape", 0, 14, 3.9, 3.4, 3.4, .5, gold); b("rw_cape", 0, 15, 4.1, 1.4, 1.4, .6, gem)
        for s, n in S2: b(n + "Arm", s * 7.2, 24, 0, 5.8, 1.6, 6.4, gold); b(n + "Arm", s * 7.4, 25.4, 0, 4, 1.4, 4.6, white); b(n + "Arm", s * 9.2, 21.6, 0, 1, 3, 3.4, blue)
    if part == "leggings":
        b("body", 0, 11.2, -2.8, 2.4, 2.4, 1, gem)
        for s, n in S2: b(n + "Leg", s * 4.7, 5.4, 0, .8, 6, 4, blue)
    if part == "boots":
        for s, n in S2: b(n + "Leg", s * 4.9, 3.4, 1.2, .9, 3, 1.6, wing); b(n + "Leg", s * 4.9, 4.6, 2.6, .8, 2.6, 1.4, wing); b(n + "Leg", s * 2.1, 2, -3, 1.4, 1.4, 1, gem)

def rig(id, f, parts, body=False):
    m = M(id, (1, 2)); m.bones["root"]["piv"] = [0, 0, 0]
    for n, (p, v) in BONES.items(): m.bone(n, p or "root", v)
    if body:
        skin, shirt, jean, hair = (Mat("cloth", x, lift=l) for x, l in (("terra", .2), ("teal", .1), ("deep", .1), ("darkwood", .05)))
        m.b("head", 0, 24, 0, 8, 8, 8, skin); m.b("head", 0, 29.6, 0, 8.2, 2.5, 8.2, hair); m.b("body", 0, 12, 0, 8, 12, 4, shirt)
        for s, n in S2: m.b("head", s * 2, 27, -4, 1.6, 1, .2, lit("snow", "white")); m.b(n + "Arm", s * 6, 12, 0, 4, 12, 4, skin); m.b(n + "Leg", s * 1.95, 0, 0, 3.9, 12, 4, jean)
    for p in parts: f(m, p)
    m.roles = {}; m.save()

def bake(id, model, pic, name):
    import json, os, bedrock as B
    from PIL import Image
    r = json.load(open(f"{B.ASSETS}/rigs/{id}.json")); B.texture(id); g = B.geometry(r); g["description"].update(identifier=name, visible_bounds_width=4, visible_bounds_height=5, visible_bounds_offset=[0, 1.5, 0])
    json.dump({"format_version": "1.16.0", "minecraft:geometry": [g]}, open(model, "w"), separators=(",", ":")); os.replace(f"{B.RP}/textures/entity/rw/{id}.png", pic)
    im = Image.open(pic).convert("RGBA"); im.putalpha(im.getchannel("A").point(lambda a: 255 if a else 0)); return im

def write():
    """every piece: model, pictures, the cloth's own movement"""
    import json, os, bedrock as B
    for d in ("models/entity/rw_wear", "textures/entity/rw_wear"): os.makedirs(f"{B.RP}/{d}", exist_ok=True)
    anims = {}
    for s, f in WEAR.items():
        for p in PARTS: rig(f"wear_{s}_{p}", f, [p]); bake(f"wear_{s}_{p}", f"{B.RP}/models/entity/rw_wear/{s}_{p}.geo.json", f"{B.RP}/textures/entity/rw_wear/{s}_{p}.png", f"geometry.rw.wear_{s}_{p}").save(f"{B.RP}/textures/entity/rw_wear/{s}_{p}_plain.png", optimize=True)
        for n, (rest, speed, far) in SWAY[s].items():
            k = -1 if n == "cloth" else 1 # cloth in front swings forward, a cape swings back
            anims[f"animation.rw.wear.{s}.{n}"] = {"loop": True, "bones": {f"rw_{n}": {"rotation": [f"{k} * ({rest} + math.sin(q.life_time * {speed * 57.3:.0f}) * {far} + math.min(1, q.modified_move_speed) * (34 + math.sin(q.life_time * 640) * 7))", 0, f"math.sin(q.life_time * {speed * 40:.0f}) * 1.6"]}}}
    json.dump({"format_version": "1.10.0", "animations": anims}, open(f"{B.RP}/animations/rw_wear.animation.json", "w"), separators=(",", ":"))

def attachable(s, p):
    o = {"identifier": f"rw:{s}_{p}", "materials": {"default": "entity_emissive_alpha", "enchanted": "entity_alphatest_glint"}, "textures": {"default": f"textures/entity/rw_wear/{s}_{p}", "plain": f"textures/entity/rw_wear/{s}_{p}_plain", "enchanted": "textures/misc/enchanted_item_glint"}, "geometry": {"default": f"geometry.rw.wear_{s}_{p}"},
         "scripts": {"parent_setup": {"helmet": "variable.helmet_layer_visible = 0.0;", "chestplate": "variable.chest_layer_visible = 0.0;", "leggings": "variable.leg_layer_visible = 0.0;", "boots": "variable.boot_layer_visible = 0.0;"}[p]}, "render_controllers": ["controller.render.rw_arm"]}
    own = [n for n in SWAY[s] if (n, p) in (("cape", "chestplate"), ("cloth", "leggings"))]
    if own: o["animations"] = {n: f"animation.rw.wear.{s}.{n}" for n in own}; o["scripts"]["animate"] = own
    return {"format_version": "1.10.0", "minecraft:attachable": {"description": o}}

def icons(out):
    import arms
    arms.icons(out, {f"{s}_{p}": (24, 45) for s in WEAR for p in PARTS}, "rw_wear")
