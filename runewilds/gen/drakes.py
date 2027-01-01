"""Four more dragons, one for each element that had none: ice, earth, water and the dark."""
from core import *
from wild1 import quad_legs, biped_legs
from dragons import shiver

TOOTH = Mat("bone", "bone")


def neck(m, pr, n, y, z, rx, w, dw, a, b, be, ridge=None, pre="n", L=9.6, x=0, ry=0):
    """a chain of blocks that leads forward; ridge(q, y_top, z, i) dresses each one. returns where the head goes"""
    for i in range(n):
        q = f"{pre}{i}"; s = w - i * dw; m.bone(q, pr, (x, y, z), (rx[i], ry if i == 0 else 0, 0)); m.b(q, x, y - s / 2, z - L * .46, s, s, L * 1.14, a if i % 2 else b); m.b(q, x, y - s / 2 - .9, z - L * .46, s * .7, 2, L * 1.04, be)
        if ridge: ridge(q, y + s / 2, z - L * .42, i)
        pr, z = q, z - L
    return pr, z


def tail(m, pr, n, y, z, rx, w, dw, a, b, ridge=None, L=11.4, pre="t"):
    for i in range(n):
        q = f"{pre}{i}"; s = w - i * dw; m.bone(q, pr, (0, y, z), (rx[i], 0, 0)); m.b(q, 0, y - s / 2, z + L * .47, s, s, L * 1.14, a if i % 2 else b)
        if ridge: ridge(q, y + s / 2, z + L * .5, i)
        pr, z = q, z + L
    return pr, z


def teeth(m, head, jaw, y, z, w, n=4, step=3.8, big=3.4):
    for s in (-1, 1):
        for k in range(n): m.b(head, s * w, y - big + .6 + (k % 2) * .8, z + k * step, 1.3, big, 1.3, TOOTH); m.b(jaw, s * (w - .3), y - 1.4, z + 1.6 + k * step, 1.1, big * .8, 1.1, TOOTH)


def both(name, k, s=1): return {f"{name}_r.{k[0]}": k[1], f"{name}_l.{k[0]}": neg(k[1])} if s else {}
def neg(keys):
    out = []
    for p in keys.split():
        t, v = p.split(":"); e = v[-1] if v[-1] in "iobles" else ""; v = float(v[:-1] if e else v); out.append(f"{t}:{-v:g}{e}")
    return " ".join(out)
def wing(k1=None, k2=None, y1=None, y2=None, a="w1", b="w2"):
    """both wings together, mirrored: k = lift, y = sweep"""
    d = {}
    for n, ax, v in ((a, "rz", k1), (b, "rz", k2), (a, "ry", y1), (b, "ry", y2)):
        if v: d.update(both(n, (ax, neg(v) if ax == "ry" else v)))
    return d


@creature
def hrimvald():
    """Hrimvald, the Glacier Wyrm: a wyvern that walks on its wings and wears a glacier on its back."""
    m = M("hrimvald", (3.6, 4.4), walk=.5, boss=1, ground=1)
    sc = Mat("scale", "snow", s=5, lift=-.08); dk = Mat("scale", "ice", s=5, lift=-.1); be = Mat("chitin", "snow", band=5, lift=.1); ic = Mat("crystal", "ice", "white", gi=.35); deep_ = Mat("crystal", "cyan", "cyan", gi=.7); gl = Mat("glow", "cyan", "cyan"); mem = plane(p_membrane, "ice", "white"); cl = Mat("bone", "steel", lift=.1)
    m.bone("body", "root", (0, 31, 8)); m.b("body", 0, 21, 10, 19, 18, 26, sc); m.b("body", 0, 19.4, 9, 14, 4, 25, be); m.b("body", 0, 35, 10, 14, 5, 22, dk)
    m.bone("chest", "body", (0, 32, -3)); m.b("chest", 0, 19, -9, 25, 24, 18, sc.but(lift=0)); m.b("chest", 0, 18, -11, 18, 19, 16, be); m.b("chest", 0, 38, -9, 19, 7, 16, dk); m.b("chest", 0, 25, -19.4, 8, 10, 1.6, gl)
    for x, y, z, w, h, rx, rz, mt in ((0, 41, -8, 6, 17, -16, 0, ic), (-7, 40, -3, 5, 14, -20, 20, deep_), (7, 40, -4, 5, 15, -18, -20, ic), (0, 39, 5, 6, 15, -24, 0, deep_), (-6, 38, 9, 4, 12, -26, 18, ic), (6, 38, 10, 4, 11, -28, -18, ic), (0, 38, 17, 5, 11, -34, 0, ic), (-10, 38, -11, 4, 11, -8, 30, ic), (10, 38, -11, 4, 11, -8, -30, deep_)): m.r("chest" if z < 0 else "body", x, y, z, w, h, w, mt, (rx, 20, rz))
    spike = lambda q, y, z, i: (m.r(q, 0, y - 1, z, 3, 8 - i * .6, 3, ic if i % 2 else deep_, (-38, 0, 0)), [m.r(q, s * 3.6, y - 2, z + 2, 2, 5.4 - i * .4, 2, ic, (-40, 0, -s * 30)) for s in (-1, 1)])
    pr, z = neck(m, "chest", 4, 39, -16, (-46, 8, 16, 18), 13, 1.5, sc, dk, be, spike); y = 39
    m.bone("head", pr, (0, y, z), (16, 0, 0)); m.b("head", 0, y - 4.6, z - 5.6, 13, 11, 12, sc); m.b("head", 0, y - 3, z - 18, 9, 6.6, 15, sc.but(lift=0)); m.b("head", 0, y + 3, z - 17, 6, 2.6, 14, dk); m.b("head", 0, y + 5.4, z - 5.6, 14, 3, 9, dk)
    m.bone("jaw", "head", (0, y - 2.6, z - 3)); m.b("jaw", 0, y - 7.4, z - 14, 8.4, 4, 19, be); m.b("jaw", 0, y - 3.8, z - 13, 5.4, 1, 14, gl); teeth(m, "head", "jaw", y - 3, z - 23.6, 3.9)
    for k, (x, l) in enumerate(((-3, 6), (0, 9), (3, 6), (-3.4, 5), (3.4, 5))): m.r("jaw", x, y - 7.4 - l, z - 19 + (k > 2) * 6, 1.8, l + 1, 1.8, ic, (14, 0, 0), piv=(x, y - 7, z - 19 + (k > 2) * 6))
    for s, n in SIDES:
        m.b("head", s * 6.2, y + .8, z - 9, 1.8, 2.8, 4, gl)
        for k, (l, a, b, w) in enumerate(((19, -58, 20, 4), (14, -72, 40, 3.2), (10, -86, 62, 2.8))): m.r("head", s * 5.6, y + 4 - k * 2.4, z - 2, w, l, w, (deep_, ic, ic)[k], (a, 0, s * b), piv=(s * 5.6, y + 4 - k * 2.4, z - 2))
        # the wings are its front legs: arm down to a fist of ice, the long fingers swept back
        m.bone(f"fleg_{n}", "chest", (s * 11, 35, -8), (0, 0, s * 7)); m.b(f"fleg_{n}", s * 15, 17, -8, 9, 20, 10, sc); m.bone(f"fshin_{n}", f"fleg_{n}", (s * 15, 18, -8)); m.b(f"fshin_{n}", s * 15, 3, -9, 7, 16, 8, dk); m.b(f"fshin_{n}", s * 15, 0, -11, 11, 5, 12, ic)
        for x in (-3.6, 0, 3.6): m.b(f"fshin_{n}", s * 15 + x, 0, -18.6, 2.2, 2.8, 5, cl)
        m.bone(f"w1_{n}", "chest", (s * 15, 35, -4), (-6, s * -44, s * 16)); m.b(f"w1_{n}", s * 31, 33.6, -4, 34, 4, 4, sc); m.b(f"w1_{n}", s * 31, 35.6, 11, 34, 0, 28, mem); [m.r(f"w1_{n}", s * (22 + k * 9), 36, -5, 3, 9 - k, 3, ic, (-50, 0, 0)) for k in range(3)]
        m.bone(f"w2_{n}", f"w1_{n}", (s * 47.4, 35.6, -4), (0, s * -26, 0)); m.b(f"w2_{n}", s * 64, 34.4, -4, 34, 3, 3, dk); m.b(f"w2_{n}", s * 64, 35.6, 9, 34, 0, 25, mem); m.r(f"w2_{n}", s * 49, 36, -5, 4, 13, 4, deep_, (-64, 0, 0))
        m.bone(f"bleg_{n}", "body", (s * 9, 29, 17)); m.b(f"bleg_{n}", s * 12, 12, 17, 11, 19, 14, sc); m.bone(f"bshin_{n}", f"bleg_{n}", (s * 12, 13, 18)); m.b(f"bshin_{n}", s * 12, 2, 19, 7, 12, 8, dk); m.b(f"bshin_{n}", s * 12, 0, 15, 11, 4, 14, sc); [m.b(f"bshin_{n}", s * 12 + x, 0, 7, 2, 2.8, 4, cl) for x in (-3.6, 0, 3.6)]
    pr, z = tail(m, "body", 6, 30, 22, (-16, -4, 6, 8, 8, 6), 13, 1.8, sc, dk, spike)
    for x, l, rx, ry in ((0, 20, 96, 0), (-3, 15, 92, -24), (3, 15, 92, 24), (0, 12, 60, 0)): m.r(pr, x, 30, z, 4, l, 3, ic if l < 19 else deep_, (rx, ry, 0), piv=(x, 30, z))
    T = [f"t{i}" for i in range(6)]; N = [f"n{i}" for i in range(4)]
    m.roles = dict(body="body", head="head", neck="n1", jaw="jaw", legs=quad_legs(.5, 26, 32), bob=2.4, lean=0, breathe=["chest"], wings=[dict(b=[f"w1_{n}", f"w2_{n}"], side=s, amp=26, f=4.2, fold=20) for s, n in SIDES], chains=[dict(b=T, amp=8, f=1.2, lag=.7), dict(b=N, ax=1, amp=3.4, f=1.0, lag=.7), dict(b=N, ax=0, amp=2.4, f=1.5, lag=.8)], springs=[[t, 40, 5, .45] for t in T])
    open_ = lambda a, b, e, lift=30: wing(f"0:0 {a}:{lift}b {b}:{lift - 4} {e}:0", None, f"0:0 {a}:44b {b}:42 {e}:0", f"0:0 {a}:20b {b}:20 {e}:0")
    m.clip("bite", 1.4, [.66], {"n0.rx": "0:0 .42:-34 .5:-36 .66:42i .8:34 1.4:0", "n1.rx": "0:0 .42:-16 .66:8i 1.4:0", "n2.rx": "0:0 .42:28 .66:-26i 1.4:0", "head.rx": "0:0 .42:20 .66:-14i 1.4:0", "jaw.rx": "0:0 .45:50 .56:52 .67:-3i .8:8 1.4:0", "root.tz": "0:0 .42:5 .66:-9i 1.4:0", "body.rx": "0:0 .42:-6 .66:6i 1.4:0", "t0.ry": "0:0 .5:-14 .8:12 1.4:0", "t2.ry": "0:0 .6:-12 .9:12 1.4:0"})
    m.clip("icebreath", 3.0, [1.0], {"n0.rx": "0:0 .7:-34 1:26i 2.5:22 3:0", "n1.rx": "0:0 .7:-14 1:8i 2.5:6 3:0", "n2.rx": "0:0 .7:18 1:-10i 2.5:-8 3:0", "head.rx": "0:0 .7:24 1:-12i 2.5:-8 3:0", "jaw.rx": "0:0 .7:8 1:46i 2.5:42 3:0", "chest.sx,chest.sy": "0:0 .7:.1 1:0 3:0", "n0.ry": "0:0 .9:-24 1.7:24 2.5:-18 3:0", "body.rx": "0:0 .7:-6 1:5i 2.5:4 3:0", **open_(.9, 2.3, 3.0, 20)})
    m.clip("shatter", 2.0, [1.04], j({"root.rx": "0:0 .66:-26 .86:-29 1.04:5i 1.24:0", "root.ty": "0:0 .66:6 1.04:-3i 1.24:0", "bleg_r.rx,bleg_l.rx": "0:0 .66:26 1.04:-5i 1.24:0", "fleg_r.rx,fleg_l.rx": "0:0 .66:-64 .86:-70 1.04:0i", "fshin_r.rx,fshin_l.rx": "0:0 .66:40 1.04:0i", "n0.rx": "0:0 .66:22 1.04:-12i 2:0", "jaw.rx": "0:0 .7:34 1.2:38 2:0", "t0.rx": "0:0 .66:26 1.04:-6i 2:0"}, open_(.7, .95, 1.7, 36)))
    m.clip("gust", 2.1, [.9, 1.3], j({"root.rx": "0:0 .6:-24 1.4:-22 2.1:0", "root.ty": "0:0 .6:8 1.4:8 2.1:0", "bleg_r.rx,bleg_l.rx": "0:0 .6:24 1.4:22 2.1:0", "fleg_r.rx,fleg_l.rx": "0:0 .6:-50 1.4:-46 2.1:0", "fshin_r.rx,fshin_l.rx": "0:0 .6:60 1.4:56 2.1:0", "n0.rx": "0:0 .6:18 1.4:18 2.1:0", "jaw.rx": "0:0 .8:30 1.4:30 2.1:0"}, wing("0:0 .6:58 .9:-24i 1.1:54 1.3:-24i 2.1:0", "0:0 .64:-22 .94:16 1.14:-22 1.34:16 2.1:0", "0:0 .6:46 1.4:46 2.1:0")))
    m.clip("roar", 2.4, [.85], j({"n0.rx": "0:0 .45:26 .85:-26b 1.8:-22 2.4:0", "n1.rx": "0:0 .45:10 .85:-12b 1.8:-10 2.4:0", "head.rx": "0:0 .45:10 .85:4 2.4:0", "jaw.rx": "0:0 .45:0 .85:50b 1.8:46 2.4:0", "body.rx": "0:0 .85:-6b 1.8:-5 2.4:0"}, shiver("head", 3), open_(.85, 1.8, 2.4, 40)))
    m.clip("rise", 3.2, [2.1], j({"root.ty": "0:-70 1.6:-6 2:4b 2.5:0", "n0.rx": "0:40 1.7:30 2.1:-26b 3.2:0", "jaw.rx": "0:0 1.8:0 2.1:50b 2.8:44 3.2:0"}, shiver("root", 2, .5, 10, 1.9), wing("0:0 1.5:0 2.1:44b 2.8:40 3.2:0", None, "0:0 1.5:0 2.1:44b 2.8:42 3.2:0")))
    m.clip("death", 4.0, [], j({"n0.rx": "0:0 .5:-40 1.6:-34 2.4:24i 2.6:20", "n1.rx": "0:0 .5:-20 1.6:-16 2.4:10i", "head.rx": "0:0 2.5:-20i", "head.rz": "0:0 2.5:14i", "jaw.rx": "0:0 .5:52 1.6:46 2.5:16", "root.ty": "0:0 1.5:0 2.3:-17i 2.45:-15 2.6:-17", "fleg_r.rx": "0:0 2.3:-66i", "fleg_l.rx": "0:0 2.3:-56i", "fshin_r.rx,fshin_l.rx": "0:0 2.3:14i", "bleg_r.rx,bleg_l.rx": "0:0 2.3:-60i", "bshin_r.rx,bshin_l.rx": "0:0 2.3:100i", "root.rz": "0:0 1:-3 2.3:7i"}, wing("0:0 .5:46 1.6:40 2.4:-4i", None, "0:0 .5:40 2.4:30")))
    m.save()


@creature
def terravok():
    """Terravok, the Living Mountain: a hill that got up. No wings, and no need of them."""
    m = M("terravok", (4.0, 3.8), walk=.45, boss=1, ground=1)
    st = Mat("stone", "stone"); hide = Mat("scale", "terra", s=6, lift=-.1); be = Mat("chitin", "sand", band=6); moss = Mat("stone", "slate", lift=.06, top=Mat("leaf", "moss"), topd=2.6); am = Mat("crystal", "gold", "amber", gi=.7); gl = Mat("glow", "gold", "amber"); hn = Mat("bone", "sand", lift=-.04); leaf = Mat("leaf", "leaf"); bark = Mat("bark", "bark")
    m.bone("body", "root", (0, 25, 8)); m.b("body", 0, 12, 11, 27, 20, 28, hide); m.b("body", 0, 10, 10, 20, 4, 27, be)
    m.bone("chest", "body", (0, 25, -5)); m.b("chest", 0, 12, -10, 31, 23, 18, hide.but(lift=-.04)); m.b("chest", 0, 10.4, -12, 23, 19, 16, be)
    # the mountain: three ledges, a peak with a crystal in it, one stubborn tree
    for x, y, z, w, h, d, mt, a in ((0, 29, 10, 32, 7, 32, moss, 4), (-2, 35, 11, 24, 7, 24, st, -7), (-1, 41, 10, 17, 7, 17, moss, 9), (-3, 47, 10, 10, 8, 10, st, -12), (11, 34, -1, 10, 8, 10, moss, 20), (-12, 34, 20, 9, 7, 9, st, -16), (9, 35, 21, 9, 6, 9, moss, 30)): m.r("body", x, y, z, w, h, d, mt, (0, a, 0))
    for x, y, z, w, h, rx, rz in ((-3, 54, 10, 5, 12, 6, 6), (1, 52, 7, 3.4, 9, -14, -26), (-8, 50, 12, 3.4, 9, 12, 30), (12, 41, 0, 4, 9, -10, -22), (-13, 40, 21, 3.6, 8, 16, 18)): m.r("body", x, y, z, w, h, w, am, (rx, 20, rz))
    m.bone("tree", "body", (9, 41, 20), (0, 0, -8)); m.b("tree", 9, 40, 20, 2.4, 10, 2.4, bark); m.b("tree", 9, 48, 20, 11, 4.4, 11, leaf); m.b("tree", 9.6, 52, 20, 7, 3.6, 7, leaf.but(lift=.08))
    for s in (-1, 1):
        for k in range(3): m.r("chest" if k == 0 else "body", s * 15, 26 - k, -12 + k * 13, 4, 11, 9, moss if k % 2 else st, (0, 0, s * (12 + k * 3)), piv=(s * 15, 30, -12 + k * 13))
    plate = lambda q, y, z, i: m.r(q, 0, y - 1.6, z, 9 - i, 4, 9, moss if i % 2 else st, (0, 8 * (-1) ** i, 0))
    pr, z = neck(m, "chest", 3, 26, -17, (-30, 10, 14), 17, 1.6, hide, hide.but(lift=-.03), be, plate, L=9); y = 26
    m.bone("head", pr, (0, y, z), (10, 0, 0)); m.b("head", 0, y - 6, z - 7, 19, 14, 15, hide.but(lift=-.04)); m.b("head", 0, y - 5, z - 20, 14, 9, 14, hide); m.b("head", 0, y + 6, z - 7, 22, 5, 13, moss); m.b("head", 0, y + 3, z - 22, 12, 4, 8, st); m.r("head", 0, y + 5, z - 23, 4, 9, 4, hn, (28, 0, 0))
    m.bone("jaw", "head", (0, y - 4, z - 4)); m.b("jaw", 0, y - 10, z - 15, 14, 5.4, 21, be); m.b("jaw", 0, y - 5.2, z - 14, 9, 1, 15, gl); teeth(m, "head", "jaw", y - 4.6, z - 25.4, 6, 4, 4.2, 3)
    for s, n in SIDES:
        m.b("head", s * 9.2, y + .6, z - 10, 1.8, 3, 4, gl); m.r("jaw", s * 7.4, y - 7, z - 22, 3, 10, 3, hn, (34, 0, -s * 16), piv=(s * 7.4, y - 7, z - 22)); m.r("head", s * 10, y + 7, z - 4, 5, 13, 5, hn, (-30, 0, s * 52), piv=(s * 10, y + 8, z - 4)); m.r("head", s * 10.4, y - 2, z + 1, 3.4, 9, 7, st, (0, s * 20, s * 24))
        for p, zz in (("f", -10), ("b", 20)):
            m.bone(f"{p}leg_{n}", "chest" if p == "f" else "body", (s * 14, 21, zz)); m.b(f"{p}leg_{n}", s * 16.6, 9, zz, 13, 16, 15, hide); m.b(f"{p}leg_{n}", s * 20, 14, zz, 8, 12, 14, moss); m.bone(f"{p}shin_{n}", f"{p}leg_{n}", (s * 17, 10, zz)); m.b(f"{p}shin_{n}", s * 17, 2, zz, 11, 9, 12, st); m.b(f"{p}shin_{n}", s * 17, 0, zz - 1, 15, 4, 17, st.but(lift=-.06)); [m.b(f"{p}shin_{n}", s * 17 + x, 0, zz - 11, 3, 3.4, 4, hn) for x in (-5, 0, 5)]
    pr, z = tail(m, "body", 5, 22, 24, (-12, 2, 6, 6, 4), 17, 2.2, hide, hide.but(lift=-.04), plate)
    m.b(pr, 0, 14, z + 6, 17, 16, 16, st); m.b(pr, 0, 17, z + 6, 20, 9, 11, moss)
    for x, y_, rx, rz in ((0, 29, 0, 0), (-8, 22, 0, 70), (8, 22, 0, -70), (0, 21, 90, 0)): m.r(pr, x, y_, z + 6 + (8 if rx else 0), 5, 9, 5, am, (rx, 0, rz), piv=(x, y_, z + 6 + (8 if rx else 0)))
    T = [f"t{i}" for i in range(5)]; N = [f"n{i}" for i in range(3)]
    m.roles = dict(body="body", head="head", neck="n1", jaw="jaw", legs=quad_legs(.42, 22, 26), bob=2, lean=0, breathe=["chest"], chains=[dict(b=T, amp=7, f=1.0, lag=.7), dict(b=N, ax=1, amp=3, f=.9, lag=.7), dict(b=N, ax=0, amp=2.4, f=1.2, lag=.8)], springs=[[t, 40, 5, .45] for t in T] + [["tree", 60, 4, .7]])
    m.clip("gore", 1.5, [.72], {"n0.rx": "0:0 .46:26 .56:28 .72:-34i .9:-28 1.5:0", "head.rx": "0:0 .46:22 .72:-22i 1.5:0", "root.tz": "0:0 .46:7 .72:-12i 1.5:0", "root.rx": "0:0 .46:3 .72:-6i 1.5:0", "jaw.rx": "0:0 .6:14 .8:30 1.5:0", "fleg_r.rx": "0:0 .46:16 .72:-18i 1.5:0", "fleg_l.rx": "0:0 .46:10 .72:-26i 1.5:0", "bleg_r.rx,bleg_l.rx": "0:0 .46:-14 .72:20i 1.5:0"})
    m.clip("quake", 2.3, [1.1], {"root.rx": "0:0 .7:-24 .92:-27 1.1:5i 1.3:0", "root.ty": "0:0 .7:7 1.1:-4i 1.3:0", "bleg_r.rx,bleg_l.rx": "0:0 .7:24 1.1:-5i 1.3:0", "fleg_r.rx,fleg_l.rx": "0:0 .7:-54 .92:-58 1.1:0i", "fshin_r.rx,fshin_l.rx": "0:0 .7:56 1.1:0i", "n0.rx": "0:0 .7:18 1.1:-14i 2.3:0", "jaw.rx": "0:0 .8:30 1.3:34 2.3:0", "tree.rz": "0:0 .7:-14 1.1:26i 1.4:-14 1.7:8 2.3:0"})
    m.clip("hammer", 2.0, [.98], j({"root.ry": "0:0 .55:-56 .72:-60 1.0:196i 1.2:212o 2:360", "body.rx": "0:0 .55:4 1:-3 2:0", "body.rz": "0:0 .6:-6 1:7 2:0"}, {f"{t}.ry": f"0:0 .55:{-12-2*i} .75:{-14-2*i} 1:{26}i 1.3:14 2:0" for i, t in enumerate(T)}, {"t0.rx": "0:0 .6:20 .98:-10i 2:0"}))
    m.clip("boulders", 2.6, [1.0, 1.35, 1.7], {"body.rx": "0:0 .7:-8 1.8:-6 2.6:0", "n0.rx": "0:0 .8:-26 1:22i 1.16:-20 1.35:22i 1.5:-20 1.7:22i 2.6:0", "head.rx": "0:0 .8:16 1:-8i 1.16:14 1.35:-8i 1.5:14 1.7:-8i 2.6:0", "jaw.rx": "0:0 .8:4 1:44i 1.16:10 1.35:44i 1.5:10 1.7:44i 2.6:0", "chest.sx,chest.sy": "0:0 .8:.08 1:0 1.16:.06 1.35:0 1.5:.06 1.7:0 2.6:0", "tree.rz": "0:0 1:10i 1.2:-8 1.35:10i 1.55:-8 1.7:10i 2.6:0"})
    m.clip("roar", 2.4, [.85], j({"n0.rx": "0:0 .45:20 .85:-22b 1.8:-18 2.4:0", "n1.rx": "0:0 .85:-10b 1.8:-8 2.4:0", "jaw.rx": "0:0 .45:0 .85:46b 1.8:42 2.4:0", "body.rx": "0:0 .85:-5b 1.8:-4 2.4:0"}, shiver("head", 2.6), shiver("tree", 9), shiver("root", 1, .9, 8, 2.2)))
    m.clip("rise", 3.4, [2.2], j({"root.ty": "0:-62 .5:-58 1.1:-40 1.7:-10 2.2:3b 2.7:0", "root.rx": "0:0 1.1:-8 1.7:6 2.2:0", "n0.rx": "0:34 1.8:26 2.2:-20b 3.4:0", "jaw.rx": "0:0 1.9:0 2.2:46b 2.9:40 3.4:0"}, shiver("root", 2.4, .4, 14, 2.2), shiver("tree", 12, .5, 16, 2.6)))
    m.clip("death", 3.8, [], {"root.ty": "0:0 1.3:0 2.1:-10i 2.25:-8 2.4:-10", "root.rz": "0:0 .8:-3 2.1:5i", "fleg_r.rx": "0:0 2.1:-64i", "fleg_l.rx": "0:0 2.1:-56i", "fshin_r.rx,fshin_l.rx": "0:0 2.1:16i", "bleg_r.rx,bleg_l.rx": "0:0 2.1:-48i", "bshin_r.rx,bshin_l.rx": "0:0 2.1:80i", "n0.rx": "0:0 .5:-28 1.3:-24 2.1:22i 2.3:18", "head.rx": "0:0 2.2:-6i", "head.rz": "0:0 2.2:-10i", "jaw.rx": "0:0 .5:44 1.3:38 2.2:14", "tree.rz": "0:0 .6:-10 2.1:34i 2.4:-12 2.8:10 3.2:4"})
    m.save()


@creature
def pelagyr():
    """Pelagyr, the Tide Drake: it swims through the air the way others swim through the sea."""
    m = M("pelagyr", (3.0, 3.0), walk=.6, boss=1)
    sk = Mat("scale", "teal", s=5); dk = Mat("scale", "deep", s=5, lift=.06); be = Mat("chitin", "cream", band=4, lift=.06); fin = plane(p_fin, "cyan", "cyan"); fin2 = plane(p_fin, "teal", "cyan"); cor = Mat("bone", "pink", lift=.06); gl = Mat("glow", "cyan", "cyan"); pe = Mat("glow", "star", "white"); gd = Mat("metal", "gold", lift=.04)
    Y = 30
    m.bone("body", "root", (0, Y, 6)); m.b("body", 0, Y - 8, 8, 19, 15, 22, sk); m.b("body", 0, Y - 9.4, 7, 13, 4, 21, be); m.b("body", 0, Y + 6, 8, 12, 3, 20, dk)
    m.bone("chest", "body", (0, Y, -2), (-4, 0, 0)); m.b("chest", 0, Y - 10, -9, 23, 20, 17, sk.but(lift=.03)); m.b("chest", 0, Y - 11.4, -11, 16, 16, 14, be); m.b("chest", 0, Y + 9, -9, 15, 3, 15, dk); m.b("chest", 0, Y - 4, -18.4, 6, 6, 1.4, pe); m.b("chest", 0, Y - 6, -18, 10, 10, .9, gd)
    m.r("chest", 0, Y + 10, -4, 0, 16, 20, fin, (-14, 0, 0), name="sail0"); m.r("body", 0, Y + 7, 12, 0, 13, 18, fin2, (-10, 0, 0), name="sail1")
    for s in (-1, 1):
        for k in range(5): m.b("body" if k > 1 else "chest", s * (11.6 if k < 2 else 9.6), Y - 1, -12 + k * 6.4, .8, 2, 2.4, gl)
    frill = lambda q, y, z, i: m.r(q, 0, y - .6, z, 0, 8 - i * .6, 11, fin if i % 2 else fin2, (0, 0, 0))
    pr, z = neck(m, "chest", 5, Y + 2, -15, (-40, -4, 12, 16, 12), 13, 1.2, sk, dk, be, frill, L=8.8); y = Y + 2
    m.bone("head", pr, (0, y, z), (12, 0, 0)); m.b("head", 0, y - 4.6, z - 5, 13, 10, 11, sk.but(lift=.04)); m.b("head", 0, y - 3.4, z - 17, 10, 6, 15, sk); m.b("head", 0, y + 1.6, z - 21, 7, 2.4, 7, dk); m.b("head", 0, y + 4.8, z - 5, 9, 2, 9, dk)
    m.bone("jaw", "head", (0, y - 2.8, z - 3)); m.b("jaw", 0, y - 6.6, z - 13, 9.4, 3.4, 18, be); m.b("jaw", 0, y - 3.4, z - 12, 6, .8, 13, Mat("flesh", "red")); teeth(m, "head", "jaw", y - 3, z - 23, 4.2, 4, 3.6, 2.8)
    m.bone("lure0", "head", (0, y + 4, z - 20), (-30, 0, 0)); m.b("lure0", 0, y + 4, z - 20, 1.2, 12, 1.2, dk); m.bone("lure1", "lure0", (0, y + 15.6, z - 20), (74, 0, 0)); m.b("lure1", 0, y + 15, z - 20, 1, 9, 1, dk); m.b("lure1", 0, y + 23, z - 20, 4, 4, 4, pe)
    for s, n in SIDES:
        m.b("head", s * 6, y + .8, z - 8, 1.8, 3, 4, gl)
        m.r("head", s * 5, y + 4, z - 2, 2.6, 16, 2.6, cor, (-46, 0, -s * 24), piv=(s * 5, y + 4, z - 2)); m.r("head", s * 8.6, y + 11, z + 4.4, 2, 8, 2, cor, (-10, 0, -s * 50), piv=(s * 8.4, y + 11, z + 5)); m.r("head", s * 9.6, y + 14, z + 8, 2, 7, 2, cor, (-80, 0, -s * 10), piv=(s * 9.6, y + 14, z + 8))
        for k, a in enumerate((16, 44)): m.r("head", s * 6.4, y - 4 + k * 2, z + 1, 0, 9, 14 - k * 2, fin, (0, s * (48 - k * 12), s * a), piv=(s * 6.4, y, z - 2), name=f"ear{k}_{n}")
        m.bone(f"wh_{n}", "head", (s * 4.6, y - 2, z - 23), (0, s * 32, 0)); m.b(f"wh_{n}", s * 4.6, y - 2.4, z - 14, .9, .9, 20, cor); m.bone(f"wh2_{n}", f"wh_{n}", (s * 4.6, y - 2, z - 4.6), (0, s * -18, 0)); m.b(f"wh2_{n}", s * 4.6, y - 2.2, z + 4, .6, .6, 18, cor)
        # manta wings in front, a smaller pair behind
        m.bone(f"w1_{n}", "chest", (s * 11, Y + 2, -6), (0, s * 6, s * 6)); m.b(f"w1_{n}", s * 25, Y - .4, -6, 28, 4, 6, sk); m.b(f"w1_{n}", s * 25, Y + 1.6, 10, 28, 0, 32, fin); m.b(f"w1_{n}", s * 20, Y + .6, 2, 18, 2, 12, dk)
        m.bone(f"w2_{n}", f"w1_{n}", (s * 38.4, Y + 1.6, -6), (0, s * -16, 0)); m.b(f"w2_{n}", s * 52, Y + .4, -6, 28, 2.6, 4, dk); m.b(f"w2_{n}", s * 52, Y + 1.6, 8, 28, 0, 28, fin); [m.b(f"w2_{n}", s * (42 + k * 8), Y + 1.2, 2 + k, 2.4, 1, 2.4, gl) for k in range(3)]
        m.bone(f"b1_{n}", "body", (s * 9, Y - 3, 16), (0, s * 30, s * -14)); m.b(f"b1_{n}", s * 18, Y - 4, 16, 19, 3, 5, sk); m.b(f"b1_{n}", s * 20, Y - 2.4, 27, 22, 0, 20, fin2)
    pr, z = tail(m, "body", 7, Y - 1, 18, (-8, 4, 4, 4, 2, 0, 0), 13, 1.4, sk, dk, frill, L=10)
    for k, (rx, l) in enumerate(((-26, 30), (22, 30), (0, 20))): m.bone(f"fl{k}", pr, (0, Y - 1, z), (rx, 0, 0)); m.b(f"fl{k}", 0, Y - 9, z + l / 2, 0, 16, l, (fin, fin, fin2)[k])
    T = [f"t{i}" for i in range(7)]; N = [f"n{i}" for i in range(5)]
    m.roles = dict(body="body", head="head", neck="n1", jaw="jaw", float=2.8, lean=2, breathe=["chest"], wings=[dict(b=[f"w1_{n}", f"w2_{n}"], side=s, amp=24, f=2.6) for s, n in SIDES] + [dict(b=[f"b1_{n}"], side=s, amp=18, f=2.6) for s, n in SIDES], chains=[dict(b=T, ax=1, amp=9, f=1.5, lag=.6, grow=.1), dict(b=T, ax=0, amp=5, f=1.1, lag=.6, grow=.1), dict(b=N, ax=1, amp=4, f=1.2, lag=.7), dict(b=["fl0", "fl1", "fl2"], ax=1, amp=12, f=1.9, lag=.4, grow=0), dict(b=["lure0", "lure1"], ax=0, amp=7, f=1.8, lag=.6)] + [dict(b=[f"wh_{n}", f"wh2_{n}"], ax=0, amp=10, f=1.5, lag=.8, ph=k * 1.6) for k, (s, n) in enumerate(SIDES)], springs=[[t, 40, 5, .4] for t in T] + [["lure0", 40, 3, .8], ["lure1", 30, 3, 1]])
    m.clip("lash", 1.7, [.86], j({"root.ry": "0:0 .5:-46 .62:-50 .88:190i 1.1:206o 1.7:360", "root.rz": "0:0 .5:-14 .9:16i 1.7:0", "n0.ry": "0:0 .5:24 .9:-20 1.7:0", "jaw.rx": "0:0 .5:20 1:30 1.7:0"}, {f"{t}.ry": f"0:0 .5:{-8-2*i} .66:{-10-2*i} .9:{20}i 1.2:12 1.7:0" for i, t in enumerate(T)}))
    m.clip("jet", 3.0, [1.0], {"n0.rx": "0:0 .7:-30 1:20i 2.5:18 3:0", "n1.rx": "0:0 .7:-12 1:8i 2.5:6 3:0", "n3.rx": "0:0 .7:16 1:-10i 2.5:-8 3:0", "head.rx": "0:0 .7:20 1:-8i 2.5:-6 3:0", "jaw.rx": "0:0 .7:6 1:46i 2.5:42 3:0", "chest.sx,chest.sy": "0:0 .7:.12 1:0 3:0", "n0.ry": "0:0 .9:-22 1.7:22 2.5:-16 3:0", "root.ty": "0:0 .7:4 1:-2i 2.5:0 3:0", **wing("0:0 .8:40 1.1:16 2.4:20 3:0", "0:0 .84:-16 1.14:8 3:0")})
    m.clip("dive", 1.9, [.7], j({"root.rx": "0:0 .45:-30 .6:-32 .76:22i 1.2:14 1.9:0", "root.ty": "0:0 .45:16 .76:-5i 1.9:0", "root.rz": "0:0 .7:0 1.3:360o 1.9:360", "jaw.rx": "0:0 .5:44 .9:46 1.9:0", "n0.rx": "0:0 .45:-20 .7:26i 1.9:0"}, wing("0:0 .45:46 .72:-54i 1.3:-46 1.9:0", "0:0 .5:-20 .74:-30i 1.3:-26 1.9:0")))
    m.clip("bubbles", 2.4, [.8, 1.1, 1.4, 1.7], {"jaw.rx": "0:0 .6:16 .8:40i .95:18 1.1:40i 1.25:18 1.4:40i 1.55:18 1.7:40i 2.4:0", "n0.ry": "0:0 .6:-26 1.7:26 2.4:0", "n0.rx": "0:0 .6:-10 .8:12i .95:-4 1.1:12i 1.25:-4 1.4:12i 1.55:-4 1.7:12i 2.4:0", "lure0.rx": "0:0 .8:30i .95:-10 1.1:30i 1.25:-10 1.4:30i 1.55:-10 1.7:30i 2.4:0", **wing("0:0 .7:26 1.8:30 2.4:0")})
    m.clip("roar", 2.4, [.85], j({"n0.rx": "0:0 .45:24 .85:-24b 1.8:-20 2.4:0", "n1.rx": "0:0 .85:-12b 1.8:-10 2.4:0", "jaw.rx": "0:0 .45:0 .85:50b 1.8:46 2.4:0", "ear0_r.ry,ear1_r.ry": "0:0 .85:-34b 1.8:-30 2.4:0", "ear0_l.ry,ear1_l.ry": "0:0 .85:34b 1.8:30 2.4:0"}, shiver("head", 3), wing("0:0 .85:44b 1.8:40 2.4:0", "0:0 .9:12b 1.8:10 2.4:0")))
    m.clip("rise", 3.4, [2.3], j({"root.ty": "0:-90 1.3:-30 1.9:26 2.3:-4i 2.8:0", "root.rx": "0:-70 1.3:-60 1.9:-20 2.3:10 3.4:0", "root.ry": "0:-360 2.2:0o", "jaw.rx": "0:0 1.6:30 2.3:50b 3:44 3.4:0", "n0.rx": "0:0 2.3:-20b 3.4:0"}, wing("0:-60 1.6:-50 2.1:50 2.35:-20i 3.4:0")))
    m.clip("death", 3.8, [], j({"root.ty": "0:0 .6:6 1.2:4 2:-20i 2.2:-17 2.4:-20", "root.rx": "0:0 .6:-14 2:3i", "root.rz": "0:0 .8:-8 2:6i", "n0.rx": "0:0 .5:-30 1.3:-26 2.1:38i 2.3:34", "n1.rx": "0:0 2.1:14i", "n3.rx": "0:0 2.2:-16i", "head.rx": "0:0 2.2:-22i", "head.rz": "0:0 2.2:16i", "jaw.rx": "0:0 .5:48 2.1:16"}, wing("0:0 .5:50 1.3:42 2.1:-10i", "0:0 .6:-16 2.1:4")))
    m.save()


@creature
def nyxoth():
    """Nyxoth, the Eclipse: a dragon cut out of the night, with a dead sun behind its head."""
    m = M("nyxoth", (3.6, 4.6), walk=.5, boss=1, ground=1)
    sc = Mat("scale", "void", s=5, lift=.03); dk = Mat("scale", "basalt", s=5); be = Mat("chitin", "violet", band=5, lift=-.04); gl = Mat("glow", "violet", "violet"); cr = Mat("crystal", "violet", "violet", gi=.8); mem = plane(p_membrane, "void", "violet"); rag = plane(p_fringe, "violet"); hn = Mat("bone", "ash", lift=.1); sun = Mat("glow", "gold", "gold"); ring = Mat("metal", "ash", lift=.02)
    m.bone("body", "root", (0, 31, 9)); m.b("body", 0, 22, 10, 17, 17, 27, sc); m.b("body", 0, 20.6, 9, 12, 4, 26, be); m.b("body", 0, 24, 20, 20, 12, 12, dk)
    m.bone("chest", "body", (0, 32, -3)); m.b("chest", 0, 20, -9, 22, 23, 17, sc.but(lift=.06)); m.b("chest", 0, 19, -11, 15, 18, 15, be); m.r("chest", 0, 25, -18.6, 8, 8, 1.8, cr, (0, 0, 45), piv=(0, 29, -18.6)); m.b("chest", 0, 41, -8, 13, 4, 14, dk)
    for i, z in enumerate((-13, -6, 1, 8, 15, 21)): m.r("chest" if z < 0 else "body", 0, 41 - max(0, z) * .12, z, 2.4, 13 - i, 4, cr if i % 2 else hn, (-46, 0, 0))
    spike = lambda q, y, z, i: m.r(q, 0, y - 1, z, 2, 9 - i * .7, 3, hn if i % 2 else cr, (-46, 0, 0))
    pr, z = neck(m, "chest", 5, 39, -15, (-50, -2, 14, 20, 14), 11.4, 1.1, sc, dk, be, spike, L=8.6); y = 39
    m.bone("head", pr, (0, y, z), (14, 0, 0)); m.b("head", 0, y - 4.4, z - 5, 11, 9.6, 11, sc.but(lift=.08)); m.b("head", 0, y - 3, z - 17, 7, 5.4, 15, sc.but(lift=.05)); m.b("head", 0, y + 2, z - 17, 4, 2.6, 15, hn); m.b("head", 0, y + 4.4, z - 6, 12, 2.6, 8, dk); m.b("head", 0, y + 2, z - 10.8, 2.6, 2.6, 1, gl)
    # the lower jaw opens in two halves, sideways as well as down
    for s, n in SIDES: m.bone(f"jaw_{n}", "head", (s * 2, y - 2.8, z - 3)); m.b(f"jaw_{n}", s * 2.2, y - 6.2, z - 13, 4, 3.2, 18, be); m.b(f"jaw_{n}", s * 1.8, y - 3.2, z - 12, 2.6, .8, 13, gl); [m.b(f"jaw_{n}", s * 3.4, y - 3.6, z - 21 + k * 3.8, 1.1, 2.6, 1.1, TOOTH) for k in range(4)]; [m.b("head", s * 3, y - 5.2, z - 22.6 + k * 3.8, 1.2, 3, 1.2, TOOTH) for k in range(4)]
    # the eclipse: eight plates around a hole, with a burning rim
    m.bone("halo", "head", (0, y + 5, z + 7))
    for k in range(12): a = k * 30; m.r("halo", 0, y + 5 + 14, z + 7, 8, 3, 1.6, ring, (0, 0, a), piv=(0, y + 5, z + 7)); m.r("halo", 0, y + 5 + 12.6, z + 6.4, 7, 1.4, .8, sun, (0, 0, a), piv=(0, y + 5, z + 7))
    for k in range(6): m.r("halo", 0, y + 5 + 17, z + 7, 2.2, 8 if k % 2 else 5, 1.4, cr, (0, 0, k * 60 + 15), piv=(0, y + 5, z + 7))
    for s, n in SIDES:
        m.b("head", s * 5.2, y + .6, z - 8, 1.6, 2.4, 4.4, gl); m.b("head", s * 5.2, y + 3.4, z - 6, 1.4, 1.4, 2.6, gl)
        m.r("head", s * 4.8, y + 4, z - 2, 3, 15, 3, hn, (-76, 0, s * 30), piv=(s * 4.8, y + 4, z - 2)); m.r("head", s * 5.6, y, z, 2.2, 11, 2.2, hn, (-94, 0, s * 42), piv=(s * 5.6, y, z))
        m.bone(f"w1_{n}", "chest", (s * 9, 40, -5), (0, s * 10, s * 12)); m.b(f"w1_{n}", s * 27, 38, -5, 38, 4, 4, dk); m.b(f"w1_{n}", s * 27, 40.2, 14, 38, 0, 36, mem); m.b(f"w1_{n}", s * 27, 40, 34, 36, 0, 8, rag); m.r(f"w1_{n}", s * 45, 40, -6, 3, 12, 3, cr, (-50, 0, 0))
        m.bone(f"w2_{n}", f"w1_{n}", (s * 45.4, 40.2, -5), (0, s * -18, 0)); m.b(f"w2_{n}", s * 64, 39, -5, 40, 3, 3, sc); m.b(f"w2_{n}", s * 64, 40.2, 11, 40, 0, 32, mem); m.r(f"w2_{n}", s * 84, 40, -5, 2.4, 10, 2.4, hn, (0, 0, s * -84))
        m.bone(f"w3_{n}", "body", (s * 7, 37, 8), (0, s * 34, s * 20)); m.b(f"w3_{n}", s * 19, 36, 8, 25, 2.6, 3, dk); m.b(f"w3_{n}", s * 20, 37.2, 19, 26, 0, 21, mem)
        for p, zz, yy in (("f", -9, 27), ("b", 19, 29)):
            m.bone(f"{p}leg_{n}", "chest" if p == "f" else "body", (s * 9, yy, zz)); m.b(f"{p}leg_{n}", s * 11, 13, zz, 7 if p == "f" else 9, yy - 11, 9 if p == "f" else 13, sc); m.bone(f"{p}shin_{n}", f"{p}leg_{n}", (s * 11, 14, zz)); m.b(f"{p}shin_{n}", s * 11, 3, zz + (0 if p == "f" else 3), 5, 12, 6, dk); m.b(f"{p}shin_{n}", s * 11, 0, zz - 2, 9, 3.4, 12, sc); m.r(f"{p}shin_{n}", s * 11, 10, zz + 4, 2.4, 7, 2.4, cr, (-60, 0, 0))
            for x in (-3, 0, 3): m.b(f"{p}shin_{n}", s * 11 + x, 0, zz - 10, 1.8, 2.8, 5, hn)
    # one tail that splits in two
    pr, z = tail(m, "body", 4, 31, 23, (-14, -4, 6, 8), 12, 1.8, sc, dk, spike)
    for s, n in SIDES:
        q, zz = pr, z
        for i in range(3): b = f"u{i}_{n}"; w = 5.4 - i; m.bone(b, q, (s * 1.6, 31, zz), (4, s * (20, -6, -8)[i], 0)); m.b(b, s * 1.6, 31 - w / 2, zz + 4.8, w, w, 11, sc if i % 2 else dk); q, zz = b, zz + 9.6
        m.r(q, s * 1.6, 31, zz, 5, 13, 1.6, cr, (92, 0, 0), piv=(s * 1.6, 31, zz)); m.r(q, s * 1.6, 31, zz, 1.6, 10, 5, hn, (80, 0, 0), piv=(s * 1.6, 31, zz))
    T = [f"t{i}" for i in range(4)]; N = [f"n{i}" for i in range(5)]
    m.roles = dict(body="body", head="head", neck="n1", jaw="jaw_r", legs=quad_legs(.55, 28, 38), bob=2, lean=0, breathe=["chest"], wings=[dict(b=[f"w1_{n}", f"w2_{n}"], side=s, amp=32, f=4.2, fold=60) for s, n in SIDES] + [dict(b=[f"w3_{n}"], side=s, amp=24, f=4.2, fold=40) for s, n in SIDES], spins=[["halo", 2, 26]], chains=[dict(b=T, amp=7, f=1.3, lag=.7), dict(b=N, ax=1, amp=3.4, f=1.0, lag=.7), dict(b=N, ax=0, amp=2.4, f=1.5, lag=.8)] + [dict(b=[f"u{i}_{n}" for i in range(3)], ax=1, amp=10, f=1.6, lag=.7, ph=k * 1.5) for k, (s, n) in enumerate(SIDES)], springs=[[t, 40, 5, .45] for t in T] + [[f"u{i}_{n}", 30, 4, .7] for i in range(3) for s, n in SIDES])
    jaw = lambda d, y_=None: {"jaw_r.rx,jaw_l.rx": d, **(both("jaw", ("ry", y_)) if y_ else {})}
    spread = lambda a, b, e, lift=34: wing(f"0:0 {a}:{lift} {b}:{lift + 4} {e}:0", None, f"0:0 {a}:62 {b}:62 {e}:0", f"0:0 {a}:-92 {b}:-92 {e}:0")
    m.clip("rend", 1.6, [.5, .9], j({"n0.rx": "0:0 .32:-28 .5:36i .66:-24 .9:40i 1.6:0", "n0.ry": "0:0 .32:22 .5:-16i .72:-26 .9:18i 1.6:0", "n2.rx": "0:0 .32:22 .5:-20i .66:20 .9:-22i 1.6:0", "head.rx": "0:0 .32:16 .5:-12i .66:14 .9:-14i 1.6:0", "root.tz": "0:0 .32:4 .5:-6i .7:-3 .9:-11i 1.6:0"}, jaw("0:0 .36:46 .51:-2i .7:50 .91:-2i 1.6:0", "0:0 .36:-16 .51:0i .7:-18 .91:0i 1.6:0")))
    m.clip("voidbreath", 3.0, [1.0], j({"n0.rx": "0:0 .7:-30 1:26i 2.5:22 3:0", "n1.rx": "0:0 .7:-14 1:8i 2.5:6 3:0", "n3.rx": "0:0 .7:18 1:-12i 2.5:-9 3:0", "head.rx": "0:0 .7:24 1:-12i 2.5:-8 3:0", "chest.sx,chest.sy": "0:0 .7:.12 1:0 3:0", "n0.ry": "0:0 .9:-26 1.7:26 2.5:-20 3:0", "body.rx": "0:0 .7:-6 1:5i 2.5:4 3:0", "halo.sx,halo.sy": "0:0 .8:.3 2.5:.24 3:0"}, jaw("0:0 .7:8 1:46i 2.5:42 3:0", "0:0 .7:0 1:-20i 2.5:-18 3:0")))
    m.clip("eclipse", 2.6, [1.3], j({"n0.rx": "0:0 .7:-38 1.2:-40 1.3:-34 2.6:0", "head.rx": "0:0 .7:-14 1.3:-14 2.6:0", "halo.sx,halo.sy": "0:0 1.2:.7 1.3:-.2i 1.6:.2 2.6:0", "halo.rz": "0:0 1.3:220i 2.6:360o", "root.ty": "0:0 .7:3 1.3:-2i 2.6:0"}, jaw("0:0 .9:44 1.7:44 2.6:0", "0:0 .9:-18 1.7:-18 2.6:0"), (spread(.9, 1.7, 2.6, 44))))
    m.clip("shadowstep", 1.3, [.6], j({"root.ty": "0:0 .3:5 .58:-52i .62:-52 1:4o 1.3:0", "root.rx": "0:0 .3:-12 .58:20i .64:-10 1.3:0", "n0.rx": "0:0 .3:-20 .58:20i 1.3:0"}))
    m.clip("roar", 2.4, [.85], j({"n0.rx": "0:0 .45:26 .85:-26b 1.8:-22 2.4:0", "n1.rx": "0:0 .45:10 .85:-12b 1.8:-10 2.4:0", "halo.sx,halo.sy": "0:0 .85:.35b 1.8:.3 2.4:0"}, jaw("0:0 .45:0 .85:50b 1.8:46 2.4:0", "0:0 .85:-22b 1.8:-20 2.4:0"), shiver("head", 3), (spread(.85, 1.8, 2.4))))
    m.clip("rise", 3.2, [2.1], j({"root.ty": "0:-76 1.5:-8 2.1:4b 2.5:0", "n0.rx": "0:40 1.7:30 2.1:-26b 3.2:0", "halo.sx,halo.sy": "0:-.9 1.6:-.9 2.1:.4b 2.6:0", "root.ry": "0:-90 1.9:0o"}, jaw("0:0 1.8:0 2.1:50b 2.8:44 3.2:0", "0:0 1.8:0 2.1:-20b 3.2:0"), (wing("0:0 1.5:0 2.1:42 2.8:38 3.2:0", None, "0:0 1.5:0 2.1:62 2.8:60 3.2:0", "0:0 1.5:0 2.1:-92 2.8:-90 3.2:0"))))
    m.clip("death", 4.0, [], j({"n0.rx": "0:0 .5:-40 1.6:-34 2.4:22i 2.6:18", "n1.rx": "0:0 .5:-20 1.6:-16 2.4:8i", "head.rx": "0:0 2.5:-22i", "head.rz": "0:0 2.5:-14i", "halo.sx,halo.sy": "0:0 .6:.3 2.3:-.5i", "root.ty": "0:0 1.5:0 2.3:-17i 2.45:-15 2.6:-17", "fleg_r.rx": "0:0 2.3:-70i", "fleg_l.rx": "0:0 2.3:-60i", "fshin_r.rx,fshin_l.rx": "0:0 2.3:16i", "bleg_r.rx,bleg_l.rx": "0:0 2.3:-60i", "bshin_r.rx,bshin_l.rx": "0:0 2.3:100i", "root.rz": "0:0 1:3 2.3:-7i"}, jaw("0:0 .5:50 1.6:44 2.5:14", "0:0 .5:-20 2.5:-6"), (wing("0:0 .5:46 1.6:40 2.4:2i", None, "0:0 .5:58 2.4:50", "0:0 .5:-88 2.4:-56"))))
    m.save()
