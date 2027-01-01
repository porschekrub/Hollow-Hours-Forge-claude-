"""Turns the rigs made by build.py (and the clips baked by Bake.java) into the Bedrock packs' models, textures, animations and entities."""
import json, math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import ASSETS
from spec import S, MOBS, BOSSES, PET, EGGS, BARS, FLIES, BIG
HERE = os.path.dirname(os.path.abspath(__file__)); RP = os.path.join(HERE, "..", "addon", "RP"); BP = os.path.join(HERE, "..", "addon", "BP")
BAKED = json.load(open("/tmp/baked.json"))


def w(path, o):
    os.makedirs(os.path.dirname(path), exist_ok=True); json.dump(o, open(path, "w", encoding="utf8"), separators=(",", ":"), ensure_ascii=False)


def f(x): x = round(float(x), 3); return str(int(x)) if x == int(x) else str(x)


def texture(id):
    im = np.array(Image.open(f"{ASSETS}/textures/entity/{id}.png")).astype(int); p = f"{ASSETS}/textures/entity/{id}_glow.png"
    if os.path.exists(p):
        g = np.array(Image.open(p)).astype(int); s = g[..., :3].max(-1) / 255.0 * (g[..., 3] > 0); m = (s > .08) & (im[..., 3] > 0)
        im[..., :3] = np.where(m[..., None], np.clip(im[..., :3] + g[..., :3] * .45, 0, 255), im[..., :3])
        im[..., 3] = np.where(m, np.clip(255 - s * 1.15 * 255, 4, 255), im[..., 3])
    os.makedirs(f"{RP}/textures/entity/rw", exist_ok=True); Image.fromarray(im.astype(np.uint8)).save(f"{RP}/textures/entity/rw/{id}.png", optimize=True)


def geometry(r):
    bones = []
    for b in r["bones"]:
        o = dict(name=b["n"], pivot=b["piv"])
        if b["p"]: o["parent"] = b["p"]
        if any(b["rot"]): o["rotation"] = b["rot"]
        cs = []
        for x, y, z, W, H, Dp, inf, u, v, tw, th, td in b["cubes"]:
            uv = {}
            def face(n, a, c, p, q):
                if p and q: uv[n] = dict(uv=[a, c], uv_size=[p, q])
            if W and Dp: face("up", u + td, v, tw, td); face("down", u + td + tw, v + td, tw, -td)
            if Dp and H: face("east", u, v + td, td, th); face("west", u + td + tw, v + td, td, th)
            if W and H: face("north", u + td, v + td, tw, th); face("south", u + 2 * td + tw, v + td, tw, th)
            c = dict(origin=[x, y, z], size=[W, H, Dp], uv=uv)
            if inf: c["inflate"] = inf
            cs.append(c)
        if cs: o["cubes"] = cs
        bones.append(o)
    vb = max(4, r["size"][0] * 3, r["size"][1] * 2)
    return dict(description=dict(identifier=f"geometry.rw.{r['id']}", texture_width=r["tex"][0], texture_height=r["tex"][1], visible_bounds_width=math.ceil(vb * BIG.get(r["id"], 1)), visible_bounds_height=math.ceil(max(3, r["size"][1] * 1.8 * BIG.get(r["id"], 1))), visible_bounds_offset=[0, round(r["size"][1] * .6, 1), 0]), bones=bones)


R2D = 57.29578
AX = "rx ry rz tx ty tz sx sy sz".split()


class Expr:
    """sums of Molang terms per bone and channel"""
    def __init__(s): s.d = {}
    def add(s, bone, ch, e): s.d.setdefault((bone, ch), []).append(e)
    def anim(s):
        bones = {}
        for (b, ch), es in s.d.items():
            k = {"r": "rotation", "t": "position", "s": "scale"}[ch[0]]; i = "xyz".index(ch[1]); arr = bones.setdefault(b, {}).setdefault(k, [1, 1, 1] if k == "scale" else [0, 0, 0])
            arr[i] = ("1 + " if k == "scale" else "") + " + ".join(es)
        return dict(loop=True, animation_length=1, bones=bones)


def sn(freq, ph=0, var="v.t"): p = f" + {f(ph*R2D)}" if ph > 0 else f" - {f(-ph*R2D)}" if ph < 0 else ""; return f"math.sin({var} * {f(freq*R2D)}{p})"
def cs(freq, ph=0, var="v.L"): return sn(freq, ph, var).replace("math.sin", "math.cos")


def base(r, spec):
    """the walk, the breathing, the wing beats: the same motion as Animator.base, written as Molang"""
    R = r["roles"]; X = Expr(); num = lambda k, d: R.get(k, d); touched = set()
    for cn, c in BAKED[r["id"]].items():
        if cn not in ("death", "sleep"):
            for t in c["tracks"]: touched.add(t.split(".")[0])
    K = lambda b, off=.85: f"(1 - v.w * {f(off if b in touched else .15)})"
    bob = num("bob", 1); lean = num("lean", 5); body = R.get("body"); L = lambda e: X
    for b in R.get("breathe", []):
        a = .022 * num("breath", 1); X.add(b, "sx", f"{sn(2.1)} * {f(a)}"); X.add(b, "sz", f"{sn(2.1)} * {f(a*1.2)}"); X.add(b, "sy", f"{sn(2.1)} * {f(a*.5)}")
    if num("float", 0):
        F = R["float"]; X.add("root", "ty", f"-({sn(1.8)} * {f(F)} + {sn(.73)} * {f(F*.4)}) * v.alive")
        X.add(body, "rx", f"v.amt * {f(lean*2.4)} + {sn(1.8,1)} * 2"); X.add(body, "rz", f"{sn(1.1)} * 2.9")
    for l in R.get("legs", []):
        fr, ph, amp, knee, side = l.get("f", .7), l.get("ph", 0) * 6.2832, l.get("amp", 34), l.get("knee", 40), l.get("side", 1); b = l["b"]; lift = f"math.max(0, {sn(fr, ph, 'v.L')})"
        if l.get("sprawl"):
            X.add(b[0], "ry", f"{cs(fr, ph)} * {f(amp*side)} * v.amt * {K(b[0])}"); X.add(b[0], "rz", f"{lift} * {f(-knee*side)} * v.amt * {K(b[0])} + {sn(1.5, ph)} * {f(1.4*side)}")
        else:
            X.add(b[0], "rx", f"{cs(fr, ph)} * {f(amp)} * v.amt * {K(b[0], .9)}")
            if len(b) > 1: X.add(b[1], "rx", f"({lift} * {f(knee)} + {f(knee*.12)}) * v.amt * {K(b[0], .9)}")
            if len(b) > 2: X.add(b[2], "rx", f"-({cs(fr, ph)} * {f(amp*.55)} + {lift} * {f(knee*.35)}) * v.amt * {K(b[0], .9)}")
    fr = R["legs"][0].get("f", .7) if R.get("legs") else .7
    if body and R.get("legs"):
        k = "v.amt * (1 - v.w * 0.5)"; X.add("root", "ty", f"(math.abs({sn(fr, 0, 'v.L')}) - 0.5) * {f(1.25*bob)} * {k}")
        X.add(body, "rz", f"{cs(fr)} * {f(3.15*bob)} * {k}"); X.add(body, "ry", f"{sn(fr, 0, 'v.L')} * {f(4*bob)} * {k}")
        X.add(body, "rx", f"({f(lean)} + {sn(fr*2, 0, 'v.L')} * {f(1.7*bob)}) * {k} + {sn(2.1)} * 0.7")
    if num("stand", 0): X.add("root", "ty", f"q.property('rw:asleep') ? 0 : {f(R['stand'])}")
    if num("hop", 0):
        h = R["hop"]; k = "v.amt * (1 - v.w * 0.9)"
        X.add("root", "ty", f"(v.hp > 0.22 && v.hp < 0.82 ? 4 * ((v.hp - 0.22) / 0.6) * (1 - (v.hp - 0.22) / 0.6) : 0) * {f(h)} * {k}")
        sq = "(v.hp < 0.22 ? -math.sin(v.hp / 0.22 * 180) * 0.26 : (v.hp < 0.82 ? math.cos((v.hp - 0.22) / 0.6 * 360) * 0.1 + 0.05 : -math.sin((v.hp - 0.82) / 0.18 * 180) * 0.2))"
        X.add("root", "sy", f"{sq} * {k} + {sn(2.6)} * 0.02"); X.add("root", "sx", f"-{sq} * 0.6 * {k} - {sn(2.6)} * 0.012"); X.add("root", "sz", f"-{sq} * 0.6 * {k} - {sn(2.6)} * 0.012")
    A = num("armAmp", 32)
    for i, a in enumerate(R.get("arms", [])):
        s = -1 if i % 2 == 0 else 1; ph = math.pi if s < 0 else 0
        X.add(a[0], "rx", f"({cs(fr, ph)} * {f(A)} * v.amt + {sn(1.4, s)} * 2.3) * {K(a[0])}"); X.add(a[0], "rz", f"{f(-s)} * (2.9 + {sn(1.7, s+1.57)} * 2) * {K(a[0])}")
        if len(a) > 1: X.add(a[1], "rx", f"-(math.max(0, -{cs(fr, ph)}) * {f(A*.55)} * v.amt + 6 + {sn(1.4, s+.8)} * 2.9) * {K(a[0])}")
    for c in R.get("chains", []):
        for i, b in enumerate(c["b"]):
            g = c.get("amp", 8) * (1 + i * c.get("grow", .25)); ax = AX[c.get("ax", 1)]; lag = c.get("lag", .7); ph = c.get("ph", 0) - i * lag; wk = c.get("walk", 1)
            sc = 1 / R2D if ax[0] != "r" else 1
            if ax[1] == "y" and ax[0] == "t": sc = -sc
            X.add(b, ax, f"({sn(c.get('f', 1.6), ph)} * (1 - v.amt * 0.6) + {sn(fr*(1.3 if wk > 1.5 else 1), ph, 'v.L')} * v.amt * {f(wk)}) * {f(g*sc)} * {K(b, .7)}" if wk else f"{sn(c.get('f', 1.6), ph)} * {f(g*sc)} * {K(b, .7)}")
    W = R.get("wings", [])
    if W:
        fold = W[0].get("fold", 0); fly = "0" if fold else "1"
        for x in W:
            for i, b in enumerate(x["b"]):
                s = x.get("side", 1); g = x.get("amp", 40) * (1 if i == 0 else .8)
                if not fold:
                    X.add(b, "rz", f"(math.sin(v.fl - {f(i*48.7)}) + 0.22 * math.sin(2 * v.fl - {f(i*97.4-34)})) * {f(-s*g)} * {K(x['b'][0], .75)}")
                    if i == 0: X.add(b, "rx", f"math.cos(v.fl) * 9 * {K(x['b'][0], .75)}")
                else:
                    X.add(b, "ry", f"{f(s*fold*(1 if i == 0 else -1.5))} * {K(x['b'][0], .75)}"); X.add(b, "rz", f"{f(s)} * ({sn(1.6, -i)} * 2.4 - {f(34 if i == 0 else -20)}) * {K(x['b'][0], .75)}")
        if not fold: X.add("root", "ty", f"-math.sin(v.fl + 28) * {f(min(2.2, 9/W[0].get('f', 9)))} * (1 - v.w * 0.5) * v.alive")
    for b, ax, sp in R.get("spins", []): X.add(b, AX[ax], f"math.mod(v.t * {f(sp)}, 360)")
    hd, nk = R.get("head"), R.get("neck")
    if hd:
        sh = .55 if nk else 1; X.add(hd, "ry", f"(math.clamp(q.target_y_rotation, -65, 65) * {f(sh)} * (1 - v.w * 0.6) + {sn(.9)} * 2.9) * v.alive")
        X.add(hd, "rx", f"(math.clamp(q.target_x_rotation, -40, 40) * {f(sh)} * (1 - v.w * 0.6) + {sn(1.3)} * 1.7 - {sn(fr*2, 0, 'v.L')} * {f(2*bob)} * v.amt) * v.alive - v.h * 17"); X.add(hd, "rz", f"{sn(.7)} * 2")
        if nk: X.add(nk, "ry", f"math.clamp(q.target_y_rotation, -65, 65) * 0.45 * (1 - v.w * 0.6) * v.alive"); X.add(nk, "rx", f"math.clamp(q.target_x_rotation, -40, 40) * 0.45 * (1 - v.w * 0.6) * v.alive + {sn(1.3, .6)} * 1.7")
    if body: X.add(body, "rx", "-v.h * 12")
    if R.get("jaw"): X.add(R["jaw"], "rx", f"(3 + 3 * math.max(0, {sn(2.1)})) * (1 - v.w * 0.6)")
    # ---- alive while it waits: looks about, shifts its weight, stretches; leans into turns; flinches with its whole body; steps into the world instead of blinking in
    fly = num("float", 0) or (W and not W[0].get("fold", 0))
    if hd: X.add(hd, "ry", f"v.g1 * {f(30 if not nk else 18)} * v.alive"); X.add(hd, "rx", "-v.g2 * 13"); X.add(hd, "rz", f"v.g1 * 7 + {sn(31, 0)} * v.h * 9")
    if nk: X.add(nk, "ry", "v.g1 * 15 * v.alive"); X.add(nk, "rx", "-v.g2 * 9 - v.h * 10")
    if body: X.add(body, "ry", f"v.g1 * 5 + {sn(27, 1)} * v.h * 8"); X.add(body, "rz", f"v.g2 * 3 - v.bank * {f(1.25 if fly else .6)}")
    if W:
        for x in W:
            sd = x.get("side", 1); X.add(x["b"][0], "rz", f"{f(-sd)} * (v.g2 * 16 + v.h * 22)")
    for i, a in enumerate(R.get("arms", [])):
        sd = -1 if i % 2 == 0 else 1; X.add(a[0], "rx", f"v.g2 * {f(-24 if i == 0 else 7)} - v.h * 26 - v.air * 30"); X.add(a[0], "rz", f"{f(-sd)} * (v.h * 20 + v.air * 24)")
        if len(a) > 1: X.add(a[1], "rx", f"-v.g2 * {f(30 if i == 0 else 8)} - v.h * 18")
    lg = R.get("legs", [])
    for i, l in enumerate(lg):
        b = l["b"]; sd = 1 if (l.get("ph", 0) * 2) % 1 < .5 else -1
        if l.get("sprawl"): X.add(b[0], "rz", f"{f(-l.get('side', 1))} * (v.h * 14 + v.air * 16)"); continue
        X.add(b[0], "rx", f"v.air * {f(22 * sd)} + v.h * {f(12 * sd)}" + (f" - v.g2 * 15" if i == 0 and len(lg) > 2 else ""))
        if len(b) > 1: X.add(b[1], "rx", "v.air * 26" + (" + v.g2 * 26" if i == 0 and len(lg) > 2 else ""))
    for c in R.get("chains", []):
        ax = AX[c.get("ax", 1)]
        if ax[0] == "r":
            for i, b in enumerate(c["b"]): X.add(b, ax, f"v.g1 * {f(min(16, c.get('amp', 8)) * (1 + i * .15))} + v.h * {f((14 + 3 * i) * min(1, 4 / len(c['b'])) * (.6 if r['meta'].get('boss') else 1))}")
    if R.get("jaw"): X.add(R["jaw"], "rx", "v.h * 24 + v.g2 * 9")
    if not r["meta"].get("boss") and not num("stand", 0): X.add("root", "sx", "v.pop"); X.add("root", "sy", "v.pop"); X.add("root", "sz", "v.pop")
    X.add("root", "sy", "-v.h * 0.1"); X.add("root", "sx", "v.h * 0.07"); X.add("root", "sz", "v.h * 0.07")
    for b, k, d, g in R.get("springs", []): X.add(b, "rx", f"v.sx * {f(g)}"); X.add(b, "rz", f"v.sz * {f(g)}")
    return X.anim(), bool(W), bool(num("hop", 0))


PRE = ["v.d = math.min(q.delta_time, 0.05);", "v.t = q.life_time + v.seed;", "v.L = q.modified_distance_moved;", "v.amt = v.amt + (math.min(1, q.modified_move_speed) - v.amt) * math.min(1, v.d * 10);",
       "v.on = q.property('rw:act') > 0 ? 1 : 0;", "v.w = v.w + (v.on - v.w) * math.min(1, v.d * 11);", "v.alive = q.property('rw:act') == 1 ? math.max(0, v.alive - v.d * 4) : 1;", "v.h = v.h + (math.pow(math.min(1, q.hurt_time / 10), 2) - v.h) * math.min(1, v.d * 24);",
       "v.yaw = math.clamp(math.mod(q.body_y_rotation - v.ly + 540, 360) - 180, -20, 20);", "v.ly = q.body_y_rotation;", "v.szv = v.szv + (-62 * v.sz - 5 * v.szv) * v.d;", "v.sz = math.clamp(v.sz + v.szv * v.d - v.yaw * 0.7, -45, 45);",
       "v.sxv = v.sxv + (-62 * v.sx - 5 * v.sxv) * v.d + (v.amt - v.la) * 260 - q.vertical_speed * v.d * 30;", "v.la = v.amt;", "v.sx = math.clamp(v.sx + v.sxv * v.d, -45, 45);",
       "v.calm = v.calm + ((v.amt < 0.12 && v.on == 0 && v.h < 0.05 ? 1 : 0) - v.calm) * math.min(1, v.d * 3);", "v.q1 = math.mod(v.t, 8.3);", "v.g1 = v.q1 < 2.8 ? math.sin(v.q1 * 128.57) * math.sin(v.q1 * 64.29) * v.calm : 0;", "v.q2 = math.mod(v.t + 3, 13.7);", "v.g2 = v.q2 < 1.9 ? math.sin(v.q2 * 94.74) * v.calm : 0;",
       "v.bank = v.bank + (math.clamp(v.yaw / math.max(v.d, 0.004) * 0.07, -16, 16) * (0.3 + 0.7 * v.amt) - v.bank) * math.min(1, v.d * 6);", "v.air = v.air + ((q.is_on_ground || v.grand ? 0 : 1) - v.air) * math.min(1, v.d * 9);", "v.age = math.min(1, v.age + v.d * 2.4);", "v.pop = 2.7 * math.pow(v.age - 1, 3) + 1.7 * math.pow(v.age - 1, 2);",
       "v.szv = v.szv + (v.h > v.lh + 0.1 ? 190 : 0);", "v.lh = v.h;"]
INIT = ["v.seed = math.random(0, 60);", "v.amt = 0;", "v.w = 0;", "v.alive = 1;", "v.ly = q.body_y_rotation;", "v.sz = 0;", "v.szv = 0;", "v.sx = 0;", "v.sxv = 0;", "v.la = 0;", "v.fl = math.random(0, 360);", "v.hp = 0;", "v.h = 0;", "v.lh = 0;", "v.calm = 0;", "v.g1 = 0;", "v.g2 = 0;", "v.bank = 0;", "v.air = 0;", "v.age = 0;", "v.pop = 0;"]


def clip(c, hold=False):
    bones = {}
    for k, ks in c["tracks"].items():
        b, ch = k.split("."); bones.setdefault(b, {})[ch] = ks
    out = {}
    for b, chs in bones.items():
        o = {}
        for kind, name, d in (("r", "rotation", 0), ("t", "position", 0), ("s", "scale", 1)):
            mine = {ch: ks for ch, ks in chs.items() if ch[0] == kind}
            if not mine: continue
            ts = sorted({t for ks in mine.values() for t, _ in ks}); arr = {}
            for t in ts:
                v = []
                for a in "xyz":
                    ks = mine.get(kind + a)
                    v.append(d if not ks else round(float(np.interp(t, [q[0] for q in ks], [q[1] for q in ks])), 2 if kind != "s" else 3))
                arr[f"{t:.4g}" if t else "0.0"] = v
            o[name] = arr
        out[b] = o
    return dict(loop="hold_on_last_frame", animation_length=round(c["len"], 3), bones=out)


def clips_of(id):
    """death is always 1; the rest follow in name order (the scripts read the same list)"""
    return ["death"] + sorted(k for k in BAKED[id] if k != "death")


def creature(id):
    r = json.load(open(f"{ASSETS}/rigs/{id}.json")); s = S[id]; texture(id); w(f"{RP}/models/entity/rw/{id}.geo.json", {"format_version": "1.12.0", "minecraft:geometry": [geometry(r)]})
    an, wings, hop = base(r, s); anims = {f"animation.rw.{id}.base": an}; cl = clips_of(id); names = {"base": f"animation.rw.{id}.base", "act": f"controller.animation.rw.{id}"}
    states = {"default": dict(animations=[], transitions=[{f"c{i+1}": f"q.property('rw:act') == {i+1}"} for i in range(len(cl))], blend_transition=.16)}
    for i, c in enumerate(cl):
        anims[f"animation.rw.{id}.{c}"] = clip(BAKED[id][c]); names[c] = f"animation.rw.{id}.{c}"
        states[f"c{i+1}"] = dict(animations=[c], transitions=[{"default": f"q.property('rw:act') != {i+1}"}], blend_transition=.2 if c != "sleep" else .02)
    w(f"{RP}/animations/rw/{id}.animation.json", {"format_version": "1.8.0", "animations": anims}); w(f"{RP}/animation_controllers/rw/{id}.json", {"format_version": "1.10.0", "animation_controllers": {f"controller.animation.rw.{id}": dict(initial_state="default", states=states)}})
    pre = list(PRE)
    if wings: pre.append(f"v.fl = math.mod(v.fl + v.d * {f(r['roles']['wings'][0].get('f', 9)*R2D)} * (1 + math.clamp(q.vertical_speed * 0.12, -0.5, 0.7)), 36000);")
    if hop: pre.append("v.hp = math.mod(v.L * 0.32, 1);")
    w(f"{RP}/entity/rw/{id}.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": dict(identifier=f"rw:{id}", materials=dict(default="entity_emissive_alpha"), textures=dict(default=f"textures/entity/rw/{id}"), geometry=dict(default=f"geometry.rw.{id}"), animations=names,
        scripts=dict(initialize=INIT + [f"v.grand = {1 if r['meta'].get('boss') else 0};"], pre_animation=pre, animate=["base", "act"], **({"scale": f(BIG[id])} if id in BIG else {})), render_controllers=["controller.render.rw"], spawn_egg=dict(texture=f"rw_egg_{id}"))}})
    # ---- behaviour
    big = BIG.get(id, 1); boss = bool(s.get("boss")); walk = s["body"] == "walk"
    comp = {"minecraft:type_family": dict(family=["rw", "rw_" + s["realm"], "monster", "mob"] + (["rw_boss"] if boss else [])), "minecraft:collision_box": dict(width=round(min(4, s["w"] * big), 2), height=round(s["h"] * big, 2)), "minecraft:health": dict(value=s["hp"], max=s["hp"]),
            "minecraft:movement": dict(value=s["speed"] if walk else .05), "minecraft:follow_range": dict(value=48 if boss else 28, max=48 if boss else 28), "minecraft:knockback_resistance": dict(value=s["knock"]), "minecraft:physics": {} if walk or s["body"] == "burrow" else dict(has_gravity=False, has_collision=True),
            "minecraft:pushable": dict(is_pushable=not boss, is_pushable_by_piston=True), "minecraft:nameable": {}, "minecraft:conditional_bandwidth_optimization": {}, "minecraft:breathable": dict(total_supply=15, suffocate_time=0, breathes_water=True), "minecraft:attack": dict(damage=0),
            "minecraft:damage_sensor": dict(triggers=[dict(on_damage=dict(filters=dict(test="has_damage", value="fatal"), event="rw:fatal" if boss else "rw:dying", target="self"), deals_damage=False), dict(cause="fall", deals_damage=False)] + ([dict(cause=c, deals_damage=False) for c in ("suffocation", "drowning", "projectile" if 0 else "contact")] if boss else [])),
            "minecraft:experience_reward": dict(on_death="0"), "minecraft:hurt_on_condition": dict(damage_conditions=[] if s.get("fire") else [dict(filters=dict(test="in_lava", subject="self", operator="==", value=True), cause="lava", damage_per_tick=4)])}
    if s.get("fire"): comp["minecraft:fire_immune"] = {}
    brain, chase = {}, {}   # chase is taken away while a move plays, so nothing fights the aim
    if walk:
        comp.update({"minecraft:jump.static": {}, "minecraft:movement.basic": dict(max_turn=20), "minecraft:navigation.walk": dict(can_path_over_water=True, avoid_damage_blocks=not s.get("fire"), can_open_doors=False)}); comp["minecraft:variable_max_auto_step"] = dict(base_value=2.0625 if boss else 1.0625)
        brain.update({"minecraft:behavior.float": dict(priority=0)}); chase.update({"minecraft:behavior.melee_attack": dict(priority=3, speed_multiplier=1.0, track_target=True, reach_multiplier=0.0), "minecraft:behavior.random_stroll": dict(priority=6, speed_multiplier=.7), "minecraft:behavior.look_at_player": dict(priority=7, look_distance=12, probability=.05), "minecraft:behavior.random_look_around": dict(priority=8)})
    else: comp.update({"minecraft:movement.basic": {}, "minecraft:navigation.walk": {}})
    brain.update({"minecraft:behavior.nearest_attackable_target": dict(priority=2, must_see=not boss, reselect_targets=True, within_radius=48 if boss else 24, entity_types=[dict(filters=dict(test="is_family", subject="other", value="player"), max_dist=48 if boss else 24)]), "minecraft:behavior.hurt_by_target": dict(priority=1)})
    if boss: comp["minecraft:persistent"] = {}
    bars = [f"rw:bar{k}" for k in range(1, BARS[id])] if boss else []; called = lambda k: {"minecraft:boss": dict(should_darken_sky=True, hud_range=56, name=f"rw.bar.{id}.{k}")}
    groups = {**({"rw:bar": called(BARS[id]), **{b: called(k + 1) for k, b in enumerate(bars)}} if boss else {}), "rw:brain": brain, "rw:chase": chase, "rw:move": {"minecraft:movement": comp["minecraft:movement"]}, "rw:mortal": {"minecraft:damage_sensor": comp["minecraft:damage_sensor"]}, "rw:hold": {"minecraft:movement": dict(value=0)}, "rw:dying": {"minecraft:movement": dict(value=0), "minecraft:damage_sensor": dict(triggers=[dict(cause="all", deals_damage=False)]), "minecraft:knockback_resistance": dict(value=1), "minecraft:pushable": dict(is_pushable=False, is_pushable_by_piston=False), "minecraft:body_rotation_blocked": {}},
              "rw:wild": {"minecraft:despawn": dict(despawn_from_distance={})}, "rw:shield": {"minecraft:damage_sensor": dict(triggers=[dict(cause="all", deals_damage=False)])}}
    ev = {"minecraft:entity_spawned": dict(add=dict(component_groups=["rw:brain", "rw:chase"] + (["rw:bar"] if boss or id == "mimic" else ["rw:wild"]))), "rw:hold": dict(remove=dict(component_groups=["rw:move", "rw:chase"]), add=dict(component_groups=["rw:hold"])), "rw:free": dict(remove=dict(component_groups=["rw:hold"]), add=dict(component_groups=["rw:move", "rw:chase"])), "rw:shield_on": dict(remove=dict(component_groups=["rw:mortal"]), add=dict(component_groups=["rw:shield"])), "rw:shield_off": dict(remove=dict(component_groups=["rw:shield"]), add=dict(component_groups=["rw:mortal"])),
          "rw:sleep": dict(remove=dict(component_groups=["rw:brain", "rw:chase", "rw:wild"])), "rw:wake": dict(add=dict(component_groups=["rw:brain", "rw:chase"])), "rw:stay": dict(remove=dict(component_groups=["rw:wild"])), "rw:dying": dict(remove=dict(component_groups=(["rw:bar"] + bars if boss else []) + ["rw:brain", "rw:chase", "rw:hold", "rw:wild", "rw:shield", "rw:move", "rw:mortal"]), add=dict(component_groups=["rw:dying"]))}
    if boss: # no single blow takes more than one bar: the script decides whether this was the last
        ev["rw:fatal"] = {}
        for b in bars: ev[b] = dict(remove=dict(component_groups=["rw:bar"] + [x for x in bars if x != b]), add=dict(component_groups=[b]))
    if not boss and id != "mimic": ev["rw:born"] = dict(ev["minecraft:entity_spawned"], set_property={"rw:born": True}) # the game's own spawning says so (spawn_event), see scripts/day.js
    props = {"rw:act": dict(type="int", range=[0, 20], default=0, client_sync=True), "rw:asleep": dict(type="bool", default=False, client_sync=True), "rw:born": dict(type="bool", default=False, client_sync=False)}
    w(f"{BP}/entities/{id}.json", {"format_version": "1.20.80", "minecraft:entity": dict(description=dict(identifier=f"rw:{id}", is_spawnable=True, is_summonable=True, is_experimental=False, properties=props), component_groups=groups, components=comp, events=ev)})
    return cl


def prop(id, scale=1, alpha="entity_emissive_alpha"):
    """projectiles, ground spikes, the light beam"""
    r = json.load(open(f"{ASSETS}/rigs/{id}.json")); texture(id); return r


def bolts():
    B = {"ice": (6, .03, 1.2), "thorn": (5, .03, 1.2), "needle": (4, .02, 1.3), "venom": (4, .04, 1), "fire": (6, .03, 1), "void": (6, 0, .8), "star": (7, 0, 1), "rock": (13, .05, 1.2), "disc": (9, 0, 1.4), "sonic": (6, 0, 1.1), "lance": (11, 0, 1.8), "water": (6, .01, 1.6), "wind": (5, 0, 1.8), "shadow": (8, 0, 1), "stone": (10, .04, 1.4)}
    for k, (dmg, grav, spd) in B.items():
        id = "bolt_" + k; r = prop(id); r["size"] = [1.5, 1.5]; w(f"{RP}/models/entity/rw/{id}.geo.json", {"format_version": "1.12.0", "minecraft:geometry": [geometry(r)]}); ax, sp = r["roles"]["spins"][0][1:]
        rot = ["-q.target_x_rotation", "-q.target_y_rotation", 0] if k in ("ice", "thorn", "needle", "lance", "sonic", "water", "wind") else [0, 0, 0]
        spin = [0, 0, 0]; spin[ax] = f"math.mod(q.life_time * {sp}, 360)"
        w(f"{RP}/animations/rw/{id}.animation.json", {"format_version": "1.8.0", "animations": {f"animation.rw.{id}": dict(loop=True, bones=dict(root=dict(rotation=rot, position=[0, -1, 0]), body=dict(rotation=spin, scale="math.min(1, 0.4 + q.life_time * 6)" if k != "sonic" else "math.min(2.6, 0.5 + q.life_time * 3)")))}})
        w(f"{RP}/entity/rw/{id}.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": dict(identifier=f"rw:{id}", materials=dict(default="entity_emissive_alpha"), textures=dict(default=f"textures/entity/rw/{id}"), geometry=dict(default=f"geometry.rw.{id}"), animations=dict(fly=f"animation.rw.{id}"), scripts=dict(animate=["fly"]), render_controllers=["controller.render.rw"])}})
        comp = {"minecraft:collision_box": dict(width=.3 if k != "rock" else .8, height=.3 if k != "rock" else .8), "minecraft:projectile": dict(on_hit=dict(stick_in_ground=dict(shake_time=0)) if 0 else dict(remove_on_hit={}), power=spd, gravity=grav, inertia=1, liquid_inertia=.9, uncertainty_base=0, uncertainty_multiplier=0, anchor=1, should_bounce=False, offset=[0, 0, 0], multiple_targets=False), "minecraft:physics": {} if grav else dict(has_gravity=False, has_collision=True), "minecraft:pushable": dict(is_pushable=False, is_pushable_by_piston=False), "minecraft:conditional_bandwidth_optimization": {}, "minecraft:type_family": dict(family=["rw_bolt"]), "minecraft:fire_immune": {}}
        w(f"{BP}/entities/{id}.json", {"format_version": "1.20.80", "minecraft:entity": dict(description=dict(identifier=f"rw:{id}", is_spawnable=False, is_summonable=True, is_experimental=False), components=comp)})


RING = {"root": (150, 230, 80), "ice": (120, 220, 255), "crystal": (200, 120, 255), "sand": (255, 200, 90), "flame": (255, 120, 40), "sun": (255, 220, 90), "star": (220, 200, 255), "stone": (230, 170, 90), "shadow": (150, 70, 255), "water": (70, 160, 255)}


def hazards():
    for k, col in RING.items():
        id = "hz_" + k; r = prop(id); big = k in ("sun", "star", "water"); rad = 27 if big else 18
        # the warning mark: a flat rune ring under the spikes, on its own texture page
        tw, th = r["tex"]; P = f"{RP}/textures/entity/rw/{id}.png"; im = Image.open(P); n = 96; page = Image.new("RGBA", (max(im.width, n * 2), im.height + n * 2)); page.paste(im, (0, 0)); yy, xx = np.mgrid[0:n * 2, 0:n * 2]; q = np.hypot(xx - n + .5, yy - n + .5) / n; a = np.arctan2(yy - n + .5, xx - n + .5)
        ring = (abs(q - .93) < .045) | (abs(q - .72) < .02) | ((abs(q - .83) < .06) & (np.sin(a * 14) > .35) & (np.sin(a * 28 + q * 40) > -.3)) | ((q < .7) & (abs(np.sin(a * 3)) < .05 + .02 / np.maximum(q, .05) * .3) & (q > .2)); fill = (q < .9) & ((xx + yy) % 4 == 0)
        t = np.zeros((n * 2, n * 2, 4), np.uint8); t[ring] = (*col, 6); t[fill & ~ring] = (*[int(c * .8) for c in col], 60); page.paste(Image.fromarray(t), (0, im.height)); page.save(P, optimize=True)
        r["tex"] = [page.width / 2, page.height / 2]; r["size"] = [3.6, 6 if big else 4]; g = geometry(r)
        g["bones"].append(dict(name="mark", pivot=[0, 0, 0], cubes=[dict(origin=[-rad, .6, -rad], size=[rad * 2, 0, rad * 2], uv=dict(up=dict(uv=[0, im.height / 2], uv_size=[n, n]), down=dict(uv=[0, im.height / 2], uv_size=[n, n])))]))
        w(f"{RP}/models/entity/rw/{id}.geo.json", {"format_version": "1.12.0", "minecraft:geometry": [g]})
        ty = "v.s < 0 ? -110 : (v.s < 0.12 ? -46 + 50 * v.s / 0.12 : (v.s < 0.22 ? 4 - 4 * (v.s - 0.12) / 0.1 : (v.s < 0.8 ? 0 : -46 * math.pow((v.s - 0.8) / 0.35, 2))))"; sc = "v.s < 0 ? 0 : (v.s < 0.12 ? 0.5 + 0.62 * v.s / 0.12 : (v.s < 0.25 ? 1.12 - 0.12 * (v.s - 0.12) / 0.13 : 1))"
        if big or k == "flame": ty = "0"; sc = "v.s < 0 ? 0 : (v.s < 0.1 ? 1.25 * v.s / 0.1 : math.max(0, 1.25 - 1.4 * (v.s - 0.1)))"
        b = dict(body=dict(position=[0, ty, 0], scale=[sc, "1" if not (big or k == "flame") else "v.s < 0 ? 0 : math.min(1.1, v.s * 9)", sc], rotation=[0, "v.s * 60" if big or k == "flame" else 0, 0]), mark=dict(rotation=[0, "q.life_time * 70", 0], scale="v.s > 0.15 ? 0 : math.min(1, 0.25 + 0.75 * (v.s + v.tel) / math.max(0.05, v.tel))", position=[0, "q.life_time * 0.2", 0]))
        w(f"{RP}/animations/rw/{id}.animation.json", {"format_version": "1.8.0", "animations": {f"animation.rw.{id}": dict(loop=True, bones=b)}})
        w(f"{RP}/entity/rw/{id}.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": dict(identifier=f"rw:{id}", materials=dict(default="entity_emissive_alpha"), textures=dict(default=f"textures/entity/rw/{id}"), geometry=dict(default=f"geometry.rw.{id}"), animations=dict(go=f"animation.rw.{id}"), scripts=dict(initialize=["v.tel = 1;", "v.s = -1;"], pre_animation=["v.tel = q.property('rw:tel') / 20;", "v.s = q.life_time - v.tel;"], animate=["go"]), render_controllers=["controller.render.rw"])}})
        w(f"{BP}/entities/{id}.json", {"format_version": "1.20.80", "minecraft:entity": dict(description=dict(identifier=f"rw:{id}", is_spawnable=False, is_summonable=True, is_experimental=False, properties={"rw:tel": dict(type="int", range=[0, 60], default=20, client_sync=True)}), components={"minecraft:collision_box": dict(width=.1, height=.1), "minecraft:physics": dict(has_gravity=False, has_collision=False), "minecraft:pushable": dict(is_pushable=False, is_pushable_by_piston=False), "minecraft:damage_sensor": dict(triggers=[dict(cause="all", deals_damage=False)]), "minecraft:type_family": dict(family=["rw_hazard"]), "minecraft:conditional_bandwidth_optimization": {}, "minecraft:timer": dict(looping=False, time=5, time_down_event=dict(event="rw:end")), "minecraft:health": dict(value=20)}, component_groups={"rw:gone": {"minecraft:instant_despawn": {}}}, events={"rw:end": dict(add=dict(component_groups=["rw:gone"]))})})


def pets():
    """the two creatures that carry you: same bodies, no temper"""
    for id, hp, spd, seat, fly in (("hollowstag", 60, .36, [0, 1.36, .05], False), ("ashwing", 80, .05, [0, 1.26, -.05], True)):
        c = json.load(open(f"{RP}/entity/rw/{id}.entity.json")); d = c["minecraft:client_entity"]["description"]; d["identifier"] = f"rw:pet_{id}"; d.pop("spawn_egg")
        if fly: d["scripts"]["scale"] = "1.38"
        w(f"{RP}/entity/rw/pet_{id}.entity.json", c); s = S[id]
        comp = {"minecraft:type_family": dict(family=["rw_pet"]), "minecraft:collision_box": dict(width=s["w"], height=s["h"]), "minecraft:health": dict(value=hp, max=hp), "minecraft:movement": dict(value=spd), "minecraft:physics": dict(has_gravity=False, has_collision=True) if fly else {}, "minecraft:pushable": dict(is_pushable=True, is_pushable_by_piston=True),
                "minecraft:nameable": {}, "minecraft:is_tamed": {}, "minecraft:is_saddled": {}, "minecraft:persistent": {}, "minecraft:movement.basic": {}, "minecraft:navigation.walk": dict(can_path_over_water=True), "minecraft:jump.static": {}, "minecraft:breathable": dict(total_supply=15, suffocate_time=0, breathes_water=True), "minecraft:knockback_resistance": dict(value=.8),
                "minecraft:damage_sensor": dict(triggers=[dict(on_damage=dict(filters=dict(test="is_family", subject="other", value="player")), deals_damage=False), dict(cause="fall", deals_damage=False)]), "minecraft:conditional_bandwidth_optimization": {},
                "minecraft:rideable": dict(seat_count=1, family_types=["player"], interact_text="action.interact.ride.horse", seats=[dict(position=seat)]), "minecraft:behavior.player_ride_tamed": dict(priority=0)}
        if fly: comp["minecraft:fire_immune"] = {}
        else: comp.update({"minecraft:input_ground_controlled": {}, "minecraft:can_power_jump": {}, "minecraft:horse.jump_strength": dict(value=1.0), "minecraft:variable_max_auto_step": dict(base_value=1.0625, controlled_value=1.5625), "minecraft:behavior.float": dict(priority=0), "minecraft:behavior.random_look_around": dict(priority=8)})
        w(f"{BP}/entities/pet_{id}.json", {"format_version": "1.20.80", "minecraft:entity": dict(description=dict(identifier=f"rw:pet_{id}", is_spawnable=False, is_summonable=True, is_experimental=False, properties={"rw:act": dict(type="int", range=[0, 20], default=0, client_sync=True), "rw:asleep": dict(type="bool", default=False, client_sync=True)}), components=comp)})


FOOD = [m + c for m in ("beef", "porkchop", "chicken", "mutton", "rabbit", "cod", "salmon") for c in ("", "_c")]


RIDE = 1.7  # how much larger a bound boss stands while it carries someone
RIDE_D = 1.25  # dragons are big to begin with
swell = lambda id: RIDE_D if id in EGGS else RIDE
BACK = dict(hrimvald=(44, 4), terravok=(40, -9), pelagyr=(39, 4), nyxoth=(43, 3), silkhara=(41, 24), morvane=(52, 6), brasshorn=(56, 2), nocthar=(56, 7), eldroot=(57, 9), skarn=(53, 1), khepra=(35, -1), umbrath=(54, 7), astraeon=(55, 7), vythra=(32, 5), ossuron=(35, 3), tempesta=(37, 0), aurelwyn=(36, 3), ignarok=(40, 2))  # where the rider sits, on the model: height, and how far behind the shoulders
SEAT = lambda id, k: [0, round(BACK[id][0] / 16 * k * swell(id) - .24, 2), round(-BACK[id][1] / 16 * k * swell(id), 2)]


def riding(id):
    """laid over the base motion while someone rides: folded wings open and beat, legs tuck away, a floater bobs less"""
    R = json.load(open(f"{ASSETS}/rigs/{id}.json"))["roles"]; X = Expr()
    for l in R.get("legs", []):
        b = l["b"]; front = b[0][0] == "f"; X.add(b[0], "rx", f"v.air * ({46 if front else 48} + {sn(1.7, l.get('ph', 0) * 6.2832)} * 5)"); X.add(b[1], "rx", f"v.air * {38 if front else 34}")
    for x in R.get("wings", []):
        fold = x.get("fold", 0); s = x.get("side", 1)
        if not fold: continue
        for i, b in enumerate(x["b"]):
            K = "(1 - v.w * 0.5) * v.r"; X.add(b, "ry", f"{f(-s * fold * (1 if i == 0 else -1.5))} * (1 - v.w * 0.75) * v.r"); X.add(b, "rz", f"({f(s * (34 if i == 0 else -20))} * (1 - v.w * 0.75) + (math.sin(v.rf - {f(i * 48.7)}) + 0.22 * math.sin(2 * v.rf - {f(i * 97.4 - 34)})) * {f(-s * x.get('amp', 30) * (1 if i == 0 else .8))}) * {K}")
            if i == 0: X.add(b, "rx", f"math.cos(v.rf) * 9 * {K}")
        if s > 0: X.add("root", "ty", "-math.sin(v.rf + 28) * 2.2 * v.air")
    if R.get("float"): X.add("root", "ty", f"({sn(1.8)} * {f(R['float'])} + {sn(.73)} * {f(R['float'] * .4)}) * v.alive * v.r * 0.8")
    return X.anim()


TOUCH = dict(on_interact=dict(filters=dict(all_of=[dict(test="is_family", subject="other", value="player"), dict(test="is_owner", subject="other", value=True), dict(test="is_sneak_held", subject="other", operator="!=", value=True), dict(test="has_equipment", domain="hand", subject="other", operator="!=", value="rw:bond_flute")]), event="rw:up", target="self"), swing=False, interact_text="action.interact.ride.horse", cooldown=.5)
SADDLE = lambda id, k: {"minecraft:rideable": dict(seat_count=1, family_types=["player"], interact_text="action.interact.ride.horse", seats=[dict(position=SEAT(id, k), **(dict(third_person_camera_radius=11) if id in EGGS else {}))]), "minecraft:is_saddled": {}, "minecraft:behavior.player_ride_tamed": dict(priority=0), "minecraft:interact": dict(interactions=[TOUCH])}


def bound(id, k, d, C, G, walk):
    """a boss bound with a rune orb carries its owner too: the winged and floating ones fly, the two giants run and leap"""
    fly = id in FLIES; sc = d["scripts"]; sc["scale"] = "v.g"; sc["initialize"] = sc["initialize"] + [f"v.g = {f(k)};", "v.r = 0;", "v.air = 0;", "v.rf = 0;"]
    pre = ["v.r = v.r + (q.has_rider - v.r) * math.min(1, q.delta_time * 3);", f"v.air = v.air + (q.has_rider * (1 - q.is_on_ground) - v.air) * math.min(1, q.delta_time * 4);" if fly else "v.air = 0;", "v.rf = math.mod(v.rf + math.min(q.delta_time, 0.05) * 270 * (1 + math.clamp(q.vertical_speed * 0.12, -0.6, 0.7)), 36000);"] + sc["pre_animation"] + [f"v.g = {f(k)} * (1 + {f(RIDE - 1)} * v.r);"]
    i = next(i for i, x in enumerate(pre) if x.startswith("v.amt = ")); pre.insert(i + 1, "v.amt = v.amt * (1 - v.air);"); sc["pre_animation"] = pre
    if fly:
        w(f"{RP}/animations/rw/young_{id}.animation.json", {"format_version": "1.8.0", "animations": {f"animation.rw.{id}.ride": riding(id)}}); d["animations"]["ride"] = f"animation.rw.{id}.ride"; sc["animate"] = sc["animate"] + ["ride"]
        if walk: G["rw:ground"] = {"minecraft:physics": dict(has_gravity=True, has_collision=True)}
        G["rw:aloft"] = {"minecraft:physics": dict(has_gravity=False, has_collision=True)} if walk else {}
    else:
        C["minecraft:variable_max_auto_step"] = dict(base_value=1.5, controlled_value=2.5625)
        G["rw:trot"] = {"minecraft:movement": dict(value=.42), "minecraft:input_ground_controlled": {}, "minecraft:can_power_jump": {}, "minecraft:horse.jump_strength": dict(value=1.15 if id == "skarn" else .95)}
    G["rw:saddle"] = SADDLE(id, k)


def young(id, k, d, C, G, walk):
    """raised from an egg: small, big-headed and harmless until it is grown. rw:grow runs from 0 to 10 and the body follows it smoothly"""
    sc = d["scripts"]; sc["scale"] = "v.g"; sc["initialize"] = sc["initialize"] + ["v.g = 0;"]; sc["pre_animation"] = sc["pre_animation"] + [f"v.gt = {f(k)} * (0.22 + 0.078 * q.property('rw:grow'));", "v.g = v.g < 0.01 ? v.gt : v.g + (v.gt - v.g) * math.min(1, v.d * 2);"]
    heads = [b["name"] for b in json.load(open(f"{RP}/models/entity/rw/{id}.geo.json"))["minecraft:geometry"][0]["bones"] if b["name"] in ("head", "h0", "h1", "h2")]
    w(f"{RP}/animations/rw/young_{id}.animation.json", {"format_version": "1.8.0", "animations": {f"animation.rw.{id}.young": dict(loop=True, bones={b: dict(scale="1.42 - 0.042 * q.property('rw:grow')") for b in heads})}})
    d["animations"]["young"] = f"animation.rw.{id}.young"; sc["animate"] = sc["animate"] + ["young"]
    sc["initialize"] += ["v.r = 0;", "v.air = 0;", "v.rf = 0;"]; sc["pre_animation"] = ["v.r = v.r + (q.has_rider - v.r) * math.min(1, q.delta_time * 3);", "v.air = v.air + (q.has_rider * (1 - q.is_on_ground) - v.air) * math.min(1, q.delta_time * 4);", "v.rf = math.mod(v.rf + math.min(q.delta_time, 0.05) * 270 * (1 + math.clamp(q.vertical_speed * 0.12, -0.6, 0.7)), 36000);"] + [x.replace("0.078 * q.property('rw:grow'))", f"0.078 * q.property('rw:grow')) * (1 + {f(RIDE_D - 1)} * v.r)") for x in sc["pre_animation"]]; i = next(i for i, x in enumerate(sc["pre_animation"]) if x.startswith("v.amt = ")); sc["pre_animation"].insert(i + 1, "v.amt = v.amt * (1 - v.air);")
    P = f"{RP}/animations/rw/young_{id}.animation.json"; a = json.load(open(P)); a["animations"][f"animation.rw.{id}.ride"] = riding(id); w(P, a); d["animations"]["ride"] = f"animation.rw.{id}.ride"; sc["animate"] = sc["animate"] + ["ride"]
    if walk: G["rw:ground"] = {"minecraft:physics": dict(has_gravity=True, has_collision=True)}
    G["rw:saddle"] = SADDLE(id, k)
    G["rw:aloft"] = {"minecraft:physics": dict(has_gravity=False, has_collision=True)} if walk else {}
    box = lambda q: dict(width=round(S[id]["w"] * k * q, 2), height=round(S[id]["h"] * k * q, 2)); G["rw:big"] = {"minecraft:collision_box": box(1)}
    held = dict(any_of=[dict(test="has_equipment", domain="hand", subject="other", value=("cooked_" + m[:-2]) if m.endswith("_c") else m) for m in FOOD])
    G["rw:baby"] = {"minecraft:collision_box": box(.32), "minecraft:damage_sensor": dict(triggers=[dict(cause="all", deals_damage=False)]), **({"minecraft:behavior.float": dict(priority=0), "minecraft:behavior.random_stroll": dict(priority=6, speed_multiplier=.7, interval=80), "minecraft:behavior.look_at_player": dict(priority=7, look_distance=8, probability=.1)} if walk else {}),
                    "minecraft:interact": dict(interactions=[dict(on_interact=dict(filters=dict(all_of=[dict(test="is_family", subject="other", value="player"), held]), event="rw:fed", target="self"), use_item=True, swing=True, play_sounds="eat", interact_text="action.interact.feed", cooldown=.5)])}


def eggs():
    """an egg on the ground: it cannot burn, break or vanish. rw:warm 0 lies free, 1 to 3 is being hatched"""
    for id in EGGS:
        n = "egg_" + id; r = prop(n); w(f"{RP}/models/entity/rw/{n}.geo.json", {"format_version": "1.12.0", "minecraft:geometry": [geometry(r)]})
        wob = "math.max(0, math.sin(v.t * (90 + 50 * v.s))) * v.s"; b = dict(root=dict(position=[0, "v.s < 0.5 ? 5 + math.sin(q.life_time * 110) * 1.6 : 0", 0], rotation=[0, "v.s < 0.5 ? q.life_time * 40 : 0", 0]), body=dict(rotation=[f"{wob} * 2.2 * math.sin(v.t * 900)", 0, f"{wob} * 4.4 * math.cos(v.t * 760)"], scale=["v.p * (1 + math.sin(v.t * 140) * 0.012)", "v.p * (1 - math.sin(v.t * 140) * 0.012)", "v.p * (1 + math.sin(v.t * 140) * 0.012)"]))
        for i in (1, 2, 3): b[f"k{i}"] = dict(scale=f"v.s > {i - .5 if i > 1 else 1.5 if 0 else .9} ? 1 : 0" if i == 1 else f"v.s > {i - .1:.1f} ? 1 : 0")
        w(f"{RP}/animations/rw/{n}.animation.json", {"format_version": "1.8.0", "animations": {f"animation.rw.{n}": dict(loop=True, bones=b)}})
        w(f"{RP}/entity/rw/{n}.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": dict(identifier=f"rw:{n}", materials=dict(default="entity_emissive_alpha"), textures=dict(default=f"textures/entity/rw/{n}"), geometry=dict(default=f"geometry.rw.{n}"), animations=dict(go=f"animation.rw.{n}"), scripts=dict(initialize=["v.t = 0;", "v.s = 0;", "v.p = 0.3;"], pre_animation=["v.t = q.life_time;", "v.s = q.property('rw:warm');", "v.p = math.min(1, 0.3 + q.life_time * 2.5);"], animate=["go"]), render_controllers=["controller.render.rw"])}})
        w(f"{BP}/entities/{n}.json", {"format_version": "1.20.80", "minecraft:entity": dict(description=dict(identifier=f"rw:{n}", is_spawnable=False, is_summonable=True, is_experimental=False, properties={"rw:warm": dict(type="int", range=[0, 3], default=0, client_sync=True)}), components={"minecraft:collision_box": dict(width=.8, height=1), "minecraft:physics": {}, "minecraft:persistent": {}, "minecraft:fire_immune": {}, "minecraft:pushable": dict(is_pushable=False, is_pushable_by_piston=False), "minecraft:knockback_resistance": dict(value=1), "minecraft:damage_sensor": dict(triggers=[dict(cause="all", deals_damage=False)]), "minecraft:type_family": dict(family=["rw_egg", "inanimate"]), "minecraft:breathable": dict(breathes_water=True, breathes_lava=True, suffocate_time=0, total_supply=15), "minecraft:health": dict(value=20, max=20)})})


def gate():
    """the Rune Gate: it grows out of the ground, turns while it stands, and sinks back when its time is up (rw:going)"""
    n = "gate"; r = prop(n); r["size"] = [5, 6]; w(f"{RP}/models/entity/rw/{n}.geo.json", {"format_version": "1.12.0", "minecraft:geometry": [geometry(r)]}); o = "v.o"
    b = dict(root=dict(position=["(1 - v.o) * math.sin(v.t * 2200) * 0.8", "(v.o - 1) * 70", 0]), wheel1=dict(rotation=[0, 0, "math.mod(v.t * 26, 360)"]), wheel2=dict(rotation=[0, 0, "math.mod(v.t * -48, 360)"]), eye=dict(rotation=[0, 0, "math.mod(v.t * 90, 360)"], scale="v.o * (1 + math.sin(v.t * 200) * 0.25)"))
    for i in range(3): b[f"veil{i}"] = dict(rotation=[0, 0, f"math.mod(v.t * {(34, -22, 46)[i]}, 360)"], scale=f"math.max(0.01, v.o) * (0.94 + math.sin(v.t * {90 + i * 30} + {i * 120}) * 0.06)")
    for k in range(6): b[f"chip{k}"] = dict(rotation=[0, 0, f"math.mod(v.t * 9, 360)"], position=[0, f"math.sin(v.t * 110 + {k * 60}) * 2 - (1 - v.o) * 30", 0])
    w(f"{RP}/animations/rw/{n}.animation.json", {"format_version": "1.8.0", "animations": {f"animation.rw.{n}": dict(loop=True, bones=b)}})
    w(f"{RP}/entity/rw/{n}.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": dict(identifier=f"rw:{n}", materials=dict(default="entity_emissive_alpha"), textures=dict(default=f"textures/entity/rw/{n}"), geometry=dict(default=f"geometry.rw.{n}"), animations=dict(go=f"animation.rw.{n}"), scripts=dict(initialize=["v.t = 0;", "v.o = 0;"], pre_animation=["v.t = q.life_time;", "v.o = v.o + ((q.property('rw:going') ? 0 : 1) - v.o) * math.min(1, q.delta_time * 1.6);"], animate=["go"], scale="1.15"), render_controllers=["controller.render.rw"])}})
    w(f"{BP}/entities/{n}.json", {"format_version": "1.20.80", "minecraft:entity": dict(description=dict(identifier=f"rw:{n}", is_spawnable=False, is_summonable=True, is_experimental=False, properties={"rw:going": dict(type="bool", default=False, client_sync=True)}), components={"minecraft:collision_box": dict(width=.2, height=.2), "minecraft:physics": {}, "minecraft:persistent": {}, "minecraft:fire_immune": {}, "minecraft:pushable": dict(is_pushable=False, is_pushable_by_piston=False), "minecraft:knockback_resistance": dict(value=1), "minecraft:damage_sensor": dict(triggers=[dict(cause="all", deals_damage=False)]), "minecraft:type_family": dict(family=["rw_gate", "inanimate"]), "minecraft:health": dict(value=20, max=20)})})


def tame():
    """beaten bosses and dragons that follow you: the same body, smaller, on your side"""
    for id, k in PET.items():
        c = json.load(open(f"{RP}/entity/rw/{id}.entity.json")); d = c["minecraft:client_entity"]["description"]; d["identifier"] = f"rw:pet_{id}"; d.pop("spawn_egg"); d["scripts"]["scale"] = f(k)
        b = json.load(open(f"{BP}/entities/{id}.json")); e = b["minecraft:entity"]; e["description"].update(identifier=f"rw:pet_{id}", is_spawnable=False); s = S[id]; C = e["components"]; G = e["component_groups"]; walk = s["body"] == "walk"; hp = round(s["hp"] * .4)
        safe = [dict(on_damage=dict(filters=dict(test="is_family", subject="other", value="player")), deals_damage=False), dict(cause="fall", deals_damage=False), dict(cause="suffocation", deals_damage=False), dict(cause="drowning", deals_damage=False), dict(cause="contact", deals_damage=False)]
        fatal = dict(on_damage=dict(filters=dict(test="has_damage", value="fatal"), event="rw:dying", target="self"), deals_damage=False)
        C.update({"minecraft:type_family": dict(family=["rw_pet", "mob"]), "minecraft:collision_box": dict(width=round(s["w"] * k, 2), height=round(s["h"] * k, 2)), "minecraft:health": dict(value=hp, max=hp), "minecraft:movement": dict(value=.3 if walk else .05), "minecraft:pushable": dict(is_pushable=True, is_pushable_by_piston=True), "minecraft:damage_sensor": dict(triggers=safe + [fatal]),
                  "minecraft:knockback_resistance": dict(value=.7), "minecraft:follow_range": dict(value=20, max=20), "minecraft:fire_immune": {}, "minecraft:tameable": dict(probability=0.0, tame_items="rw:bond_flute", tame_event=dict(event="rw:tamed", target="self"))})
        foes = [dict(filters=dict(all_of=[dict(test="is_family", subject="other", value="monster"), dict(test="is_family", subject="other", operator="!=", value="rw_pet")]), max_dist=16)]
        young(id, k, d, C, G, walk) if id in EGGS else bound(id, k, d, C, G, walk)
        w(f"{RP}/entity/rw/pet_{id}.entity.json", c)
        [G.pop(b) for b in list(G) if b.startswith("rw:bar")]; [e["events"].pop(b) for b in list(e["events"]) if b.startswith("rw:bar") or b == "rw:fatal"]; G["rw:move"] = {"minecraft:movement": C["minecraft:movement"]}; G["rw:mortal"] = {"minecraft:damage_sensor": C["minecraft:damage_sensor"]}
        G["rw:brain"] = {**({"minecraft:behavior.float": dict(priority=0)} if walk else {}), "minecraft:behavior.nearest_attackable_target": dict(priority=2, must_see=True, reselect_targets=True, within_radius=16, entity_types=foes)}
        G["rw:mine"] = {"minecraft:is_tamed": {}, **({"minecraft:behavior.follow_owner": dict(priority=4, speed_multiplier=1.25, start_distance=11 if id in EGGS else 7, stop_distance=6 if id in EGGS else 3)} if walk else {})}
        if walk: G["rw:chase"]["minecraft:behavior.random_stroll"] = dict(priority=6, speed_multiplier=.6, interval=160)
        E = e["events"]; E["minecraft:entity_spawned"] = dict(add=dict(component_groups=["rw:brain", "rw:chase"])); E["rw:tamed"] = dict(add=dict(component_groups=["rw:mine"])); E["rw:dying"] = dict(remove=dict(component_groups=["rw:mortal"]), add=dict(component_groups=["rw:shield"]))
        if id in EGGS:
            e["description"]["properties"]["rw:grow"] = dict(type="int", range=[0, 10], default=0, client_sync=True)
            E["rw:young"] = dict(remove=dict(component_groups=["rw:brain", "rw:chase", "rw:mortal"]), add=dict(component_groups=["rw:baby"])); E["rw:grown"] = dict(remove=dict(component_groups=["rw:baby"]), add=dict(component_groups=["rw:big", "rw:mortal", "rw:brain", "rw:chase"])); E["rw:fed"] = {}
        if id in FLIES:
            fly = ["rw:ground"] if walk else []; E["rw:saddle"] = dict(add=dict(component_groups=["rw:saddle"])) # grown ones only, the scripts see to that
            E["rw:mounted"] = dict(remove=dict(component_groups=["rw:brain", "rw:chase"] + fly), add=dict(component_groups=["rw:aloft"])); E["rw:alone"] = dict(remove=dict(component_groups=["rw:aloft"]), add=dict(component_groups=["rw:brain", "rw:chase"])); E["rw:feet"] = dict(add=dict(component_groups=fly)); E["rw:up"] = {} # its feet come back a moment later: taking and giving physics in one event leaves it with none
        else: E["rw:saddle"] = dict(add=dict(component_groups=["rw:saddle"])); E["rw:mounted"] = dict(remove=dict(component_groups=["rw:brain", "rw:chase", "rw:move", "rw:hold"])); E["rw:trot"] = dict(add=dict(component_groups=["rw:trot"])); E["rw:alone"] = dict(remove=dict(component_groups=["rw:trot"])); E["rw:feet"] = dict(add=dict(component_groups=["rw:move", "rw:brain", "rw:chase"])); E["rw:up"] = {}
        w(f"{BP}/entities/pet_{id}.json", b)
    # the rune orb in flight
    id = "bolt_orb"; r = prop(id); r["size"] = [1.5, 1.5]; w(f"{RP}/models/entity/rw/{id}.geo.json", {"format_version": "1.12.0", "minecraft:geometry": [geometry(r)]})
    w(f"{RP}/animations/rw/{id}.animation.json", {"format_version": "1.8.0", "animations": {f"animation.rw.{id}": dict(loop=True, bones=dict(body=dict(rotation=["math.mod(q.life_time * 420, 360)", "math.mod(q.life_time * 200, 360)", 0])))}})
    w(f"{RP}/entity/rw/{id}.entity.json", {"format_version": "1.10.0", "minecraft:client_entity": {"description": dict(identifier=f"rw:{id}", materials=dict(default="entity_emissive_alpha"), textures=dict(default=f"textures/entity/rw/{id}"), geometry=dict(default=f"geometry.rw.{id}"), animations=dict(fly=f"animation.rw.{id}"), scripts=dict(animate=["fly"]), render_controllers=["controller.render.rw"])}})
    b = json.load(open(f"{BP}/entities/bolt_star.json")); b["minecraft:entity"]["description"]["identifier"] = "rw:bolt_orb"; b["minecraft:entity"]["components"]["minecraft:projectile"].update(gravity=.04, power=1.3); b["minecraft:entity"]["components"]["minecraft:physics"] = {}; w(f"{BP}/entities/{id}.json", b)


if __name__ == "__main__":
    LIST = {i: creature(i) for i in S}; bolts(); hazards(); pets(); tame(); eggs(); gate()
    w(f"{RP}/render_controllers/rw.json", {"format_version": "1.8.0", "render_controllers": {"controller.render.rw": dict(geometry="Geometry.default", materials=[{"*": "Material.default"}], textures=["Texture.default"])}})
    # what the scripts need to know: clip order, lengths and hit frames, and the creatures' numbers
    data = {i: dict(clips={c: [n + 1, round(BAKED[i][c]["clen"] * 20), [max(1, round(h * 20)) for h in BAKED[i][c]["hits"]]] for n, c in enumerate(LIST[i])}, **{k: round(S[i][k] * BIG.get(i, 1), 2) if k in "wh" else S[i][k] for k in ("realm", "w", "h", "hp", "dmg", "speed", "xp", "voice", "pitch", "body")}, **({"big": BIG[i]} if i in BIG else {}), keep=S[i].get("keep", 0) + (2 if i in BIG and S[i].get("keep") else 0), hover=S[i].get("hover", 0), boss=bool(S[i].get("boss")), **({"lie": round(S[i]["lie"] * BIG.get(i, 1), 2)} if "lie" in S[i] else {}), **({"bars": BARS[i]} if i in BARS else {}), **({"pet": round(PET[i] / BIG[i], 4), "ride": "fly" if i in FLIES else "run"} if i in PET else {}), **({"dragon": True} if S[i].get("dragon") else {}), **({"egg": True} if i in EGGS else {})) for i in S}
    os.makedirs(f"{BP}/scripts", exist_ok=True); open(f"{BP}/scripts/data.js", "w").write("// made by gen/bedrock.py\nexport const DATA = " + json.dumps(data, separators=(",", ":")) + ";\n")
    print("creatures", len(LIST))
