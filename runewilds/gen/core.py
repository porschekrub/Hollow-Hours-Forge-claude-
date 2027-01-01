"""Runewilds asset kit: cuboid creature builder, painted textures (2 px per unit) and animation clips.
Units are 1/16 block, y up, front is -z, the creature's right side is -x."""
import json, math, os, zlib
import numpy as np
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "main", "resources")
ASSETS = os.path.join(ROOT, "assets", "runewilds")
D = 2  # texture pixels per unit


def hexs(s):
    return [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in s.split()]


# dark -> light, hue shifted: shadows lean cold, lights lean warm
R = {
    "moss": hexs("16261c 22402a 35602f 528038 7ba046 a9c35c"),
    "leaf": hexs("143024 1d4a2c 2c6b33 479040 74b24d b3d86a"),
    "bark": hexs("1c1417 2e2020 473026 63452f 82603f a5845a"),
    "darkwood": hexs("15121c 221b2a 342838 4b3a48 675260 8a7480"),
    "stone": hexs("1f2128 31343d 494d56 666b72 8a8f92 b3b7b4"),
    "slate": hexs("12151f 1d2331 2d3648 435066 62728a 8c9db1"),
    "cream": hexs("4e3a35 7c5f4c a88c68 cdb58a e8d8b0 fbf3da"),
    "bone": hexs("3f3534 6d5e53 9c8b75 c6b799 e4dabf f8f3e1"),
    "red": hexs("2a0d1a 511526 85212c b93a34 e0643f f6a05e"),
    "purple": hexs("180f2e 2b1a50 472a7a 6b41a4 9767cc cc9ef0"),
    "violet": hexs("120e24 201a3d 342a5c 4f4183 7662ac a792d4"),
    "ice": hexs("1d3b63 2f629a 4f93c8 86c1e6 bfe5f7 f3fdff"),
    "snow": hexs("5d7393 8399b5 adc1d6 cfdeea e8f1f7 ffffff"),
    "fur_white": hexs("4b5a75 74869f a2b2c5 c9d4df e6ecf0 fcfdfb"),
    "fur_grey": hexs("20232f 353b4a 525b6b 768190 a0a9b2 cdd2d3"),
    "fur_brown": hexs("22161a 3b2523 593a2d 7c5739 a37d4f c9a974"),
    "sand": hexs("4b3228 775239 a67c4c cda564 e8ca88 f9e8b8"),
    "terra": hexs("331a1c 5b2b25 8a4430 b4653f d68f58 efbd84"),
    "gold": hexs("4a2a12 7d4b16 b5781c e0a92e f8d65a fff3a6"),
    "teal": hexs("0b2430 12404c 1c646b 2f8f8b 5cbfae a6ead0"),
    "cyan": hexs("0c2a4a 14507a 1f82ad 3bb5d6 7ee3ee d9fffb"),
    "green": hexs("112417 1c4524 2f7134 53a043 8ccc58 d2f28c"),
    "cactus": hexs("16301f 20502d 32743a 55984a 86bb5f c3dd8c"),
    "chitin": hexs("150f1c 2a1a2c 482740 6d3b50 9c5a5f cd8d79"),
    "beetle": hexs("0c1a2b 123048 1a5262 2b8078 58b18b abe3a4"),
    "deep": hexs("0b0e1c 131a30 1e2a49 2e3f66 475d88 6d87b0"),
    "ash": hexs("131014 211b1f 352c2f 4e4344 6f6361 978a85"),
    "basalt": hexs("0e0b10 1a151b 2a2329 3d343a 554a4e 746868"),
    "lava": hexs("5a0f12 a32413 e0501a fa8a24 ffc447 fff2a8"),
    "ember": hexs("3a0e14 751c18 b8371c e96a26 ffa73e ffe392"),
    "pink": hexs("3c1534 6b2350 a33b6d d5628c f297a9 ffd3cf"),
    "void": hexs("07060f 100c20 1c1538 2d2156 46367c 6c57a6"),
    "star": hexs("2a2a62 4a4aa0 7a7ad8 aeb0f5 dcdcff ffffff"),
    "steel": hexs("1b1f2a 2f3645 4b5567 717d8f a1acb8 dbe2e6"),
    "robe": hexs("141226 211d3d 332c58 4a4078 6a5c9c 9385c4"),
    "sunred": hexs("3b1420 68202a 9e3630 cc5a3a ec8e52 fcc98a"),
    "mush": hexs("3a1420 6d1f2b a5302f d3523d ee8560 fbc39a"),
}
GLOW = {"cyan": (120, 240, 255), "lime": (190, 255, 110), "amber": (255, 190, 70), "red": (255, 70, 50), "violet": (200, 120, 255),
        "white": (240, 250, 255), "pink": (255, 130, 200), "lava": (255, 140, 40), "green": (110, 255, 160), "blue": (110, 170, 255), "gold": (255, 220, 110)}


def noise(rng, h, w, cell):
    gh, gw = int(h / cell) + 3, int(w / cell) + 3
    g = rng.random((gh, gw))
    y = np.arange(h)[:, None] / cell + rng.random()
    x = np.arange(w)[None, :] / cell + rng.random()
    yi, xi = np.floor(y).astype(int), np.floor(x).astype(int)
    fy, fx = y - yi, x - xi
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a = g[yi, xi] * (1 - fx) + g[yi, xi + 1] * fx
    b = g[yi + 1, xi] * (1 - fx) + g[yi + 1, xi + 1] * fx
    return a * (1 - fy) + b * fy


class Mat:
    def __init__(self, kind, ramp, glow=None, top=None, topd=2.0, lift=0.0, **o):
        self.kind, self.ramp = kind, (R[ramp] if isinstance(ramp, str) else ramp)
        self.glow = GLOW[glow] if isinstance(glow, str) else glow
        self.top, self.topd, self.lift, self.o = top, topd, lift, o

    def but(self, **k):
        m = Mat.__new__(Mat); m.__dict__ = dict(self.__dict__)
        for a, b in k.items():
            if a == "glow": b = GLOW[b] if isinstance(b, str) else b
            if a == "ramp": b = R[b]
            setattr(m, a, b)
        return m


def crack(rng, h, w, n):
    m = np.zeros((h, w), bool)
    for _ in range(n):
        x, y = rng.random() * w, rng.random() * h
        a = rng.random() * 6.28
        for _ in range(int(max(h, w) * 0.9)):
            if 0 <= int(y) < h and 0 <= int(x) < w: m[int(y), int(x)] = True
            a += rng.normal() * 0.6; x += math.cos(a); y += math.sin(a)
    return m


def paint(mat, face, w, h, rng):
    """-> rgba uint8 (h,w,4), glow rgba"""
    k, o = mat.kind, mat.o
    img = np.zeros((h, w, 4), np.uint8); gl = np.zeros((h, w, 4), np.uint8)
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    ny, nx = (yy + .5) / h, (xx + .5) / w
    if k == "plane":  # cut-out shapes with their own alpha
        a, v, g = o["fn"](nx, ny, xx, yy, w, h, rng)
        idx = np.clip((v * 6).astype(int), 0, 5)
        img[..., :3] = np.array(mat.ramp)[idx]; img[..., 3] = np.where(a, 255, 0)
        if g is not None and mat.glow:
            c = np.array(mat.glow)
            gl[..., :3] = (c * np.clip(g, 0, 1)[..., None]).astype(np.uint8); gl[..., 3] = np.where((g > .05) & a, 255, 0)
        return img, gl
    v = np.full((h, w), .5)
    base = {"top": .13, "bottom": -.2, "front": .04, "back": -.02, "left": 0, "right": 0}[face] + mat.lift
    n1, n2 = noise(rng, h, w, 5), noise(rng, h, w, 2)
    g = None
    if k == "fur":
        s = noise(rng, max(2, h // 4 + 2), w, 1.0); s = np.repeat(s, 5, 0)[:h] if h > 4 else s[:h]
        s = s[:h] if s.shape[0] >= h else np.resize(s, (h, w))
        v += (s - .5) * .5 + (n1 - .5) * .25
    elif k == "hide":
        v += (n1 - .5) * .45 + (n2 - .5) * .14
        sp = noise(rng, h, w, 3); v = np.where(sp > .8, v - .16, v)
    elif k == "scale":
        s = o.get("s", 4); row = (yy // s); off = (row % 2) * (s // 2)
        lx = (xx + off) % s; ly = yy % s
        v += (n1 - .5) * .3 + np.where(ly == 0, -.18, 0) + np.where((lx == 0), -.14, 0) + np.where((ly == s - 1) & (lx > 0), .12, 0)
    elif k == "bark":
        ph = noise(rng, h, w, 6) * 5; gr = np.sin((xx + ph) * 1.7)
        v += np.where(gr < -.55, -.24, np.where(gr > .6, .12, 0)) + (n1 - .5) * .28 + (n2 - .5) * .12
        kn = noise(rng, h, w, 4); v = np.where(kn > .87, v - .2, v)
    elif k == "leaf":
        v += (n2 - .5) * .75 + (n1 - .5) * .3
    elif k in ("stone", "magma"):
        v += (n1 - .5) * .42 + (n2 - .5) * .16
        c = crack(rng, h, w, max(1, int(w * h / (110 if k == "magma" else 190))))
        if k == "magma":
            wide = c.copy(); wide[1:] |= c[:-1] if o.get("wide") else False
            img_g = wide; g = np.where(img_g, .75 + n2 * .25, 0)
            near = np.zeros_like(c); near[1:] |= c[:-1]; near[:-1] |= c[1:]; near[:, 1:] |= c[:, :-1]; near[:, :-1] |= c[:, 1:]
            v = np.where(near, v + .1, v)
        else:
            v = np.where(c, v - .3, v); lo = np.zeros_like(c); lo[1:] = c[:-1]; v = np.where(lo & ~c, v + .12, v)
    elif k in ("crystal", "ice"):
        a = (xx * .9 + yy * .5 + rng.random() * 9); fac = np.floor(a / 5) % 3
        b = np.floor((xx * .4 - yy * .8 + rng.random() * 9) / 6) % 2
        v += (fac - 1) * .16 + (b - .5) * .14 + np.where((a % 5) < 1, .22, 0) + (n2 - .5) * .08
        if mat.glow: g = np.clip(.16 + (v - .55) * .9, 0, .85) * o.get("gi", .8)
    elif k == "metal":
        v += np.exp(-((ny - .25) / .13) ** 2) * .28 - (ny > .8) * .12 + (n2 - .5) * .1 + (n1 - .5) * .12
        e = (xx == 0) | (yy == 0) | (xx == w - 1) | (yy == h - 1); v = np.where(e, v - .16, v)
        if w >= 8 and h >= 8:
            for cx, cy in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3)): v[cy, cx] += .35; v[min(h - 1, cy + 1), cx] -= .2
    elif k == "bone":
        v += .14 + (n1 - .5) * .24; kn = noise(rng, h, w, 2.5); v = np.where(kn > .84, v - .3, v)
    elif k == "cloth":
        v += np.sin(xx * .8 + n1 * 5) * .13 + (n2 - .5) * .1 + (((xx + yy) % 2) - .5) * .05
    elif k == "flesh":
        v += (n1 - .5) * .3; c = crack(rng, h, w, max(1, int(w * h / 160))); v = np.where(c, v - .12, v)
    elif k == "chitin":
        band = o.get("band", 5); lb = yy % band
        v += np.where(lb == 0, -.24, np.where(lb == 1, .2, 0)) + np.exp(-((nx - .35) / .16) ** 2) * .18 + (n1 - .5) * .18
    elif k == "sand":
        v += (n1 - .5) * .3 + (n2 - .5) * .22 + np.sin(yy * 1.1 + n1 * 6) * .08
    elif k == "glow":
        r = np.hypot((nx - .5) * 1.5, (ny - .5) * 1.5); v += .45 - r * .5; g = np.clip(1.15 - r * .55, .35, 1)
    elif k == "flat":
        v += (n2 - .5) * .1
    v = v + base
    if k not in ("glow",):
        if face not in ("top", "bottom"): v += (.5 - ny) * .26
        if w > 3 and h > 3:
            v = np.where(yy == 0, v + .09, v); v = np.where(yy == h - 1, v - .1, v)
            v = np.where((xx == 0) | (xx == w - 1), v - .05, v)
    idx = np.clip((np.clip(v, 0, .999) * 6).astype(int), 0, 5)
    img[..., :3] = np.array(mat.ramp)[idx]; img[..., 3] = 255
    if g is not None and mat.glow:
        c = np.array(mat.glow); gg = np.clip(g, 0, 1)[..., None]
        if k == "magma": img[..., :3] = np.where(g[..., None] > 0, c, img[..., :3])
        gl[..., :3] = (c * gg).astype(np.uint8); gl[..., 3] = np.where(g > .05, 255, 0)
    if mat.top is not None and face != "bottom":
        t, tg = paint(mat.top, face, w, h, rng)
        if face == "top": img, gl = t, tg
        else:
            d = mat.topd * D * (.55 + noise(rng, 1, w, 2.2)[0] * .95 + (rng.random(w) - .5) * .5)
            m = yy < d[None, :]
            edge = (yy >= d[None, :]) & (yy < d[None, :] + 1)
            img[m] = t[m]; gl[m] = tg[m]
            img[edge, :3] = (img[edge, :3] * .62).astype(np.uint8)
    return img, gl


# ---- cut-out planes ---------------------------------------------------------------------------------------------
def p_leaf(nx, ny, xx, yy, w, h, rng):
    c = abs(nx - .5) * 2; prof = np.sin(np.clip(ny, 0, 1) ** .75 * math.pi) * .95 + .06
    return c < prof, .62 - c * .25 + np.where(abs(xx - w / 2 + .5) < 1, .2, 0) - (np.floor(yy + c * 3) % 4 == 0) * .15 - ny * .1, None


def p_feather(nx, ny, xx, yy, w, h, rng):
    n = 5; k = (nx * n) % 1; i = np.floor(nx * n); L = .72 + .28 * np.sin((i + .7) / n * 3.0)
    tip = np.sqrt(np.clip(1 - (k * 2 - 1) ** 2, 0, 1)) * .14
    return ny < L - .14 + tip, .72 - ny * .42 - (k < .16) * .25 + (abs(k - .5) < .12) * .14, None


def p_membrane(nx, ny, xx, yy, w, h, rng):
    n = 3; k = (nx * n) % 1; scal = 1 - np.sin(k * math.pi) * .26
    vein = np.minimum(k, 1 - k) < .07
    return ny < scal, .5 - ny * .2 + vein * .28 + (noise(rng, h, w, 4) - .5) * .3 - (ny > scal - .06) * .15, vein * (1 - ny) * .5


def p_moth(nx, ny, xx, yy, w, h, rng):
    prof = np.clip(1 - ((nx - .45) / .56) ** 2, 0, 1) ** .5
    a = (ny < .06 + prof * .92) & (nx < .97)
    r = np.hypot((nx - .62) * 1.0, (ny - .42) * 1.1)
    v = .55 + np.sin(ny * 18) * .08 - (ny > prof * .84) * .22 + (r < .2) * -.35 + (r < .11) * .6
    return a, v, (r < .1) * 1.0 + ((r > .16) & (r < .2)) * .5


def p_fringe(nx, ny, xx, yy, w, h, rng):
    d = .45 + noise(rng, 1, w, 1.6)[0] * .6
    return ny < d[None, :], .66 - ny * .5 + (noise(rng, h, w, 1.5) - .5) * .25, None


def p_flame(nx, ny, xx, yy, w, h, rng):
    d = .3 + .7 * abs(np.sin(nx * 7.5 + 1)) * (1 - abs(nx - .5) * .8)
    return (1 - ny) < d, .35 + ny * .62, np.clip(.3 + ny, 0, 1)


def p_fin(nx, ny, xx, yy, w, h, rng):
    k = (nx * 4) % 1; d = 1 - np.abs(k - .5) * .5 - np.abs(nx - .5) * .5
    return (1 - ny) < d, .4 + ny * .3 + (k < .2) * .25, (k < .2) * .7 * (1 - ny)


def p_web(nx, ny, xx, yy, w, h, rng):
    return ((np.abs(nx - ny) < .05) | (np.abs(nx + ny - 1) < .05) | (np.abs(nx - .5) < .05)), .8 + nx * 0, None


def p_horn(nx, ny, xx, yy, w, h, rng):
    a = np.zeros((h, w), bool)
    def seg(x0, y0, x1, y1, t0, t1):
        for s in np.linspace(0, 1, 60):
            x, y, t = x0 + (x1 - x0) * s, y0 + (y1 - y0) * s, t0 + (t1 - t0) * s
            a[np.hypot(xx - x * w, yy - y * h) < t] = True
    seg(.0, 1, .35, .5, 1.6, 1.3); seg(.35, .5, .95, .1, 1.3, .7); seg(.35, .5, .3, .02, 1.2, .7); seg(.62, .3, .66, .0, 1.0, .6); seg(.18, .75, .5, .72, 1.0, .6); seg(.75, .22, .99, .42, .9, .6)
    return a, .45 + (1 - ny) * .45, (1 - ny) * .9


def plane(fn, ramp, glow=None): return Mat("plane", ramp, glow, fn=fn)


# ---- model ---------------------------------------------------------------------------------------------------------
class M:
    def __init__(s, id, size, **meta):
        s.id, s.size, s.meta = id, size, meta
        s.bones, s.order, s.cubes, s.roles, s.clips = {}, [], [], {}, {}
        s.n = 0
        s.bone("root", None, (0, 0, 0))

    def bone(s, n, parent, piv, rot=(0, 0, 0)):
        assert n not in s.bones, (s.id, n)
        s.bones[n] = dict(n=n, p=parent, piv=list(piv), rot=list(rot), cubes=[]); s.order.append(n); return n

    def b(s, bone, cx, y, cz, w, h, d, mat, inf=0.0, faces=None):
        """box from its centre x, bottom y, centre z"""
        s.cubes.append(dict(bone=bone, x=cx - w / 2, y=y, z=cz - d / 2, w=w, h=h, d=d, inf=inf, mat=mat, faces=faces or {}))

    def r(s, parent, cx, y, cz, w, h, d, mat, rot, piv=None, inf=0.0, name=None):
        """rotated box (own bone, hinged at its bottom centre unless told otherwise)"""
        s.n += 1; n = name or f"d{s.n}"
        s.bone(n, parent, piv or (cx, y, cz), rot); s.b(n, cx, y, cz, w, h, d, mat, inf); return n

    def clip(s, name, length, hits, tracks):
        out = {}
        for key, txt in tracks.items():
            for one in key.split(","):
                ks = []
                for tok in txt.split():
                    t, v = tok.split(":"); e = "s"
                    if v[-1].isalpha(): v, e = v[:-1], v[-1]
                    ks.append([float(t), float(v), "lsiobe".index(e)])
                bn = one.split(".")[0]
                assert bn in s.bones, (s.id, name, one)
                assert ks[-1][0] <= length + 1e-6, (s.id, name, one)
                if ks[0][0] > 0: ks.insert(0, [0.0, 0.0, 1])
                out[one] = ks
        s.clips[name] = dict(len=length, hits=hits, tracks=out)

    def reel(s):
        """knocked off balance: every boss sinks, sways and hangs its head, open to whoever is near"""
        R = s.roles; L = 3.6; t = {"root.ty": "0:0 .18:3o .5:-5i .7:-4 2.9:-4.4 3.6:0", "root.rz": "0:0 .2:-7o .5:5 .9:-4 1.4:4 1.9:-3 2.4:3 2.9:0 3.6:0"}
        if R.get("float"): t["root.ty"] = "0:0 .18:3o .7:-9i .9:-8 2.9:-8.6 3.6:0"
        t[R["body"] + ".rx"] = "0:0 .15:-12o .55:15i .8:12 2.9:13 3.6:0"; t[R["head"] + ".rx"] = "0:0 .15:-34o .55:30i .8:24 1.3:28 1.8:23 2.3:28 2.9:24 3.2:-14 3.6:0"; t[R["head"] + ".rz"] = "0:0 .6:10 1.1:-10 1.6:9 2.1:-9 2.6:7 3:0 3.6:0"
        if R.get("neck"): t[R["neck"] + ".rx"] = "0:0 .15:-16o .6:20i 2.9:18 3.6:0"
        if R.get("jaw"): t[R["jaw"] + ".rx"] = "0:0 .15:30 .6:16 1.2:22 1.8:14 2.4:22 2.9:10 3.6:0"
        for i, a in enumerate(R.get("arms", [])): k = -1 if i % 2 else 1; t[a[0] + ".rx"] = "0:0 .2:-50o .6:16i 2.9:14 3.6:0"; t[a[0] + ".rz"] = f"0:0 .2:{k*36}o .6:{k*8}i 1.4:{k*14} 2.2:{k*8} 2.9:{k*12} 3.6:0"
        for l in R.get("legs", []):
            if len(l["b"]) > 1: t[l["b"][0] + ".rx"] = "0:0 .5:-20i 2.9:-18 3.6:0"; t[l["b"][1] + ".rx"] = "0:0 .5:34i 2.9:31 3.6:0"
        s.clip("stun", L, [], {k: v for k, v in t.items() if k.split(".")[0] in s.bones})

    def follow(s):
        """a blow goes through the whole body: what a move leaves still braces, leans, balances or trails behind it"""
        R = s.roles; s.added = 0
        for n, c in s.clips.items():
            if n in ("death", "stun", "sleep", "rise", "wake"): continue
            L = c["len"]; h = (c["hits"] or [L * .45])[0]; h = min(h, L * .8); k = 1 if c["hits"] else .5; used = {t.split(".")[0] for t in c["tracks"]}; T = c["tracks"]
            def put(b, ch, *ks):
                if b is None or b not in s.bones or b in used: return
                out, last = [[0, 0, 1]], 0
                for t, v in ks:
                    t = min(L - .05, max(last + .04, t))
                    if t <= last: continue
                    out.append([round(t, 3), round(v * k, 2), 1]); last = t
                T[f"{b}.{ch}"] = out + [[L, 0, 1]]; s.added += 1
            big = .6 if s.meta.get("boss") else 1; body = R.get("body"); back = min(L, h + .3)
            put(body, "rx", (h * .55, -9 * big), (h, 14 * big), (back, 6 * big)); put(body, "ry", (h * .55, 9 * big), (h, -8 * big), (back, -3 * big))
            put(R.get("neck"), "rx", (h * .55, -12), (h, 12), (back, 4)); put(R.get("head"), "rx", (h * .55, -14), (h, 12), (back, 3)); put(R.get("jaw"), "rx", (h * .5, 6), (h, 24), (back, 9))
            if R.get("legs") and "root" not in used and not R.get("float"): put("root", "ty", (h * .5, -1.1), (h * .85, .5), (h + .05, -1.2), (back, -.5))
            for i, l in enumerate(R.get("legs", [])):
                f = 1 if (l.get("ph", 0) * 2) % 1 < .5 else -1; b = l["b"]
                if l.get("sprawl"): put(b[0], "ry", (h * .55, 9 * f), (h, -11 * f), (back, -4 * f))
                else: put(b[0], "rx", (h * .55, 9 * f), (h, -15 * f), (back, -7 * f)); put(b[1] if len(b) > 1 else None, "rx", (h * .55, 8), (h, 14), (back, 6))
            for i, a in enumerate(R.get("arms", [])):
                f = -1 if i % 2 == 0 else 1; put(a[0], "rx", (h * .55, 26), (h, -30), (back, -10)); put(a[0], "rz", (h * .55, 10 * f), (h, 20 * f), (back, 8 * f)) if a[0] not in used else None
                if f"{a[0]}.rx" in T and a[0] not in used: T[f"{a[0]}.rz"] = [[0, 0, 1], [round(h * .55, 3), 10 * f * k, 1], [round(h, 3), 20 * f * k, 1], [L, 0, 1]]
            for ch in R.get("chains", []):
                ax = "rx ry rz tx ty tz sx sy sz".split()[ch.get("ax", 1)]
                if ax[0] != "r": continue
                for i, b in enumerate(ch["b"]): d = i * .06; g = min(26, ch.get("amp", 8) * 1.7) * (1 + i * .12); put(b, ax, (h * .55 + d, g), (h + d, -g * 1.2), (h + .2 + d, g * .6))
            for w in R.get("wings", []):
                for i, b in enumerate(w["b"]): put(b, "rx", (h * .55, -12), (h, 16), (back, 5))

    def save(s):
        if s.meta.get("boss") and "stun" not in s.clips: s.reel()
        s.follow()
        rects = []
        for i, c in enumerate(s.cubes):
            W, H, Dp = math.ceil(c["w"] - 1e-6), math.ceil(c["h"] - 1e-6), math.ceil(c["d"] - 1e-6)
            c["t"] = (W, H, Dp); rects.append((H + Dp, 2 * (W + Dp), i))
        rects.sort(reverse=True)
        area = sum(a * b for a, b, _ in rects); TW = 64
        while TW * TW < area * 1.15 or TW < max(b for _, b, _ in rects): TW *= 2
        x = y = sh = 0
        for a, b, i in rects:
            if x + b > TW: x, y, sh = 0, y + sh, 0
            s.cubes[i]["uv"] = (x, y); x += b; sh = max(sh, a)
        TH = 32
        while TH < y + sh: TH *= 2
        img = np.zeros((TH * D, TW * D, 4), np.uint8); gl = np.zeros_like(img)
        rng = np.random.default_rng(zlib.crc32(s.id.encode()))
        for c in s.cubes:
            W, H, Dp = c["t"]; u, v = c["uv"]
            fs = {"top": (u + Dp, v, W, Dp), "bottom": (u + Dp + W, v, W, Dp), "right": (u, v + Dp, Dp, H), "front": (u + Dp, v + Dp, W, H),
                  "left": (u + Dp + W, v + Dp, Dp, H), "back": (u + 2 * Dp + W, v + Dp, W, H)}
            pl = c["mat"].kind == "plane"; cache = {}
            for f, (a, b, w, h) in fs.items():
                if w == 0 or h == 0: continue
                m = c["faces"].get(f, c["mat"])
                if pl and f in ("bottom", "left", "back"):
                    src = {"bottom": "top", "left": "right", "back": "front"}[f]
                    if src in cache:
                        im, g = cache[src]
                        if f != "bottom": im, g = im[:, ::-1], g[:, ::-1]
                    else: im, g = paint(m, f, w * D, h * D, rng)
                else: im, g = paint(m, f, w * D, h * D, rng)
                cache[f] = (im, g)
                img[b * D:(b + h) * D, a * D:(a + w) * D] = im; gl[b * D:(b + h) * D, a * D:(a + w) * D] = g
            s.bones[c["bone"]]["cubes"].append([round(c[k], 3) for k in ("x", "y", "z", "w", "h", "d", "inf")] + [u, v, W, H, Dp])
        os.makedirs(ASSETS + "/rigs", exist_ok=True); os.makedirs(ASSETS + "/textures/entity", exist_ok=True)
        Image.fromarray(img).save(f"{ASSETS}/textures/entity/{s.id}.png", optimize=True)
        has = bool(gl[..., 3].any())
        if has: Image.fromarray(gl).save(f"{ASSETS}/textures/entity/{s.id}_glow.png", optimize=True)
        roles = s.roles
        def names(o):
            if isinstance(o, str) and o in s.bones: return
        json.dump(dict(id=s.id, tex=[TW, TH], glow=has, size=s.size, meta=s.meta, bones=[s.bones[n] for n in s.order], roles=roles, clips=s.clips),
                  open(f"{ASSETS}/rigs/{s.id}.json", "w"), separators=(",", ":"))


SIDES = ((-1, "r"), (1, "l"))
ALL = []


def creature(f):
    ALL.append(f); return f


# ---- shared clips: anticipation -> fast hit -> overshoot -> long settle ------------------------------------------------
def j(*ds):
    o = {}
    for d in ds: o.update(d)
    return o


def death_fall(m, body="body", side=1, len_=1.5, drop=-6, legs=(), arms=(), head=None):
    lie = m.size[0] * 16 * .33
    t = {f"root.rz": f"0:0 .18:{-8*side} .75:{82*side}i .88:{76*side}o 1.0:{84*side}s", "root.ty": f"0:0 .15:1.5 .75:{lie}i .9:{lie+1.6}o 1.02:{lie}",
         f"{body}.rx": "0:0 .2:-14o .6:10 1.0:4"}
    for i, l in enumerate(legs): t[f"{l}.rx"] = f"0:0 {.25+.04*i:.2f}:{(-1)**i*28} .8:{(-1)**i*-22} 1.1:{(-1)**i*14}"
    for i, l in enumerate(arms): t[f"{l}.rx"] = f"0:0 .25:-50o .8:{-30+(i%2)*50} 1.05:{-14+(i%2)*28}"
    if head: t[f"{head}.rx"] = "0:0 .2:-26o .8:18 .95:26 1.1:14"
    m.clip("death", len_, [], t)


def death_sink(m, body="body", len_=1.5, h=8, legs=(), out=40, head=None):
    """legs give way, the body drops and settles"""
    t = {"root.ty": f"0:0 .2:1.5o .6:{-h}i .72:{-h+1.4}o .86:{-h}", f"{body}.rx": "0:0 .22:-12o .6:9i .8:4", "root.rz": "0:0 .3:4 .7:-7 1:-5"}
    for i, l in enumerate(legs):
        s = -1 if l.endswith("_r") else 1
        t[f"{l}.rz"] = f"0:0 .25:{-s*6} .62:{-s*out}i .8:{-s*(out-6)}"
        t[f"{l}.rx"] = f"0:0 .62:{(-1 if i < 2 else 1)*20}i 1:{(-1 if i < 2 else 1)*16}"
    if head: t[f"{head}.rx"] = "0:0 .22:-30o .66:24i .8:14 1:20"
    m.clip("death", len_, [], t)


def death_spin(m, len_=1.4, drop=-14):
    m.clip("death", len_, [], {"root.ry": "0:0 .3:-30 1.4:520i", "root.ty": f"0:0 .35:4o 1.2:{drop}i", "root.rx": "0:0 .4:-16 1.2:24",
                               "root.sx,root.sy,root.sz": "0:0 .3:.14o .8:0 1.4:-.9i"})
