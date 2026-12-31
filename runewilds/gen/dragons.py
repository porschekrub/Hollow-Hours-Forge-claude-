"""Four dragons, no two built alike: a three-headed marsh hydra, a dragon of bare bones, a wingless storm serpent and a feathered sky dragon."""
from core import *
from wild1 import quad_legs


def shiver(b, a=3, t0=.9, n=8, end=2.4): return {f"{b}.rz": "0:0 " + " ".join(f"{t0 + i * .1:.2f}:{a * (-1) ** i}" for i in range(n)) + f" {end}:0"}


@creature
def vythra():
    """Vythra of the Deep Marsh: three necks, three tempers."""
    m = M("vythra", (3.4, 4.0), walk=.5, boss=1, ground=1)
    sc = Mat("scale", "moss", s=5, lift=.06); dk = Mat("scale", "leaf", s=5, lift=-.04); be = Mat("chitin", "cream", band=5); fin = plane(p_fin, "purple", "violet"); gl = Mat("glow", "green", "lime"); mos = Mat("scale", "moss", s=5, lift=.04, top=Mat("leaf", "leaf"), topd=3); hn = Mat("bone", "bone", lift=-.02); tooth = Mat("bone", "bone", lift=.1)
    m.bone("body", "root", (0, 24, 10)); m.b("body", 0, 12, 12, 26, 20, 26, mos); m.b("body", 0, 10, 11, 20, 5, 24, be)
    m.bone("chest", "body", (0, 24, -2)); m.b("chest", 0, 11, -8, 30, 24, 18, mos); m.b("chest", 0, 9.6, -10, 22, 20, 15, be)
    for i, (x, y, z, w) in enumerate(((-9, 33, 2, 7), (8, 32, 9, 6), (-4, 31, 17, 6), (10, 34, -4, 5), (-12, 29, 12, 5))): m.r("chest" if z < 4 else "body", x, y, z, w, 5, w, Mat("hide", "mush"), (6 * (-1) ** i, 25 * i, 8 * (-1) ** i)); m.r("chest" if z < 4 else "body", x, y - 3, z, w * .45, 5, w * .45, Mat("flat", "cream"), (0, 0, 0))
    m.r("body", 0, 30, 12, 0, 11, 24, fin, (0, 0, 0), name="crest")
    # the necks: middle one highest, the outer two reach around
    for k, (x0, yaw, col, rx) in enumerate(((0, 0, sc, (-52, 12, 18, 14)), (-11, 26, dk, (-30, -14, 22, 18)), (11, -26, dk, (-30, -14, 22, 18)))):
        pr, y, z = "chest", 30 - (2 if k else 0), -13
        for i in range(4):
            q = f"n{k}{i}"; w = (12.4 if k == 0 else 10.4) - i * 1.4; m.bone(q, pr, (x0, y, z), (rx[i], yaw if i == 0 else yaw * -.18, 0)); m.b(q, x0, y - w / 2, z - 4.6, w, w, 11.6, col if i % 2 else col.but(lift=.1)); m.b(q, x0, y - w / 2 - .8, z - 4.6, w - 4, 2, 10.4, be); m.r(q, x0, y + w / 2 - 1, z - 4.6, 0, 6, 10, fin, (0, 0, 0)); pr, z = q, z - 10
        h, j_ = f"h{k}", f"j{k}"; s_ = 1 if k == 0 else .86
        m.bone(h, pr, (x0, y, z), (12, 0, 0)); m.b(h, x0, y - 4.6 * s_, z - 5, 12.4 * s_, 10 * s_, 11, col.but(lift=.1)); m.b(h, x0, y - 3 * s_, z - 15.6, 8.4 * s_, 6 * s_, 12, col.but(lift=.06)); m.b(h, x0, y + 1.6, z - 20, 5, 3, 3.4, dk)
        m.bone(j_, h, (x0, y - 2.6, z - 3)); m.b(j_, x0, y - 6.8 * s_, z - 12, 8 * s_, 3.4, 17, be); m.b(j_, x0, y - 3.7, z - 11, 5, .8, 12, Mat("flesh", "red"))
        for s in (-1, 1):
            m.b(h, x0 + s * 5.4 * s_, y + 1.4, z - 8.6, 2, 2.6, 3.4, gl); m.r(h, x0 + s * 4.4, y + 4.6 * s_, z - 1, 2.6, 10, 2.6, hn, (-62, 0, s * 22)); m.r(h, x0 + s * 6, y - 5, z - 1, 0, 11, 9, fin, (-20, s * 34, s * 30), piv=(x0 + s * 6, y, z - 1))
            for t in range(3): m.b(h, x0 + s * 3.6 * s_, y - 5.4, z - 20 + t * 4, 1.1, 3, 1.1, tooth); m.b(j_, x0 + s * 3.2 * s_, y - 4, z - 18.4 + t * 4, 1, 2.4, 1, tooth)
    for s, n in SIDES:
        for p, zz in (("f", -8), ("b", 19)):
            m.bone(f"{p}leg_{n}", "chest" if p == "f" else "body", (s * 14, 19, zz)); m.b(f"{p}leg_{n}", s * 16, 8, zz, 11, 14, 13, mos); m.bone(f"{p}shin_{n}", f"{p}leg_{n}", (s * 16.6, 9, zz)); m.b(f"{p}shin_{n}", s * 16.6, 2, zz, 9, 8.4, 9.6, dk); m.b(f"{p}shin_{n}", s * 16.6, 0, zz - 2, 13, 3.4, 14, sc)
            for x in (-4.4, 0, 4.4): m.b(f"{p}shin_{n}", s * 16.6 + x, 0, zz - 10, 2.2, 2.6, 3.6, hn)
            m.r(f"{p}shin_{n}", s * 21, 4, zz, 0, 8, 8, fin, (0, 0, s * -24))
    pr, z = "body", 23
    for i in range(6): q = f"t{i}"; w = 15 - i * 2.1; m.bone(q, pr, (0, 20, z), ((-16, 4, 8, 8, 6, 4)[i], 0, 0)); m.b(q, 0, 20 - w / 2, z + 5.6, w, w, 13, mos if i < 3 else dk); m.r(q, 0, 20 + w / 2 - 1, z + 5, 0, 8 - i * .5, 11, fin, (0, 0, 0)); pr, z = q, z + 11.6
    m.r(pr, 0, 12, z + 2, 0, 18, 16, fin, (0, 0, 0))
    T = [f"t{i}" for i in range(6)]; N = [[f"n{k}{i}" for i in range(4)] for k in range(3)]
    m.roles = dict(body="body", head="h0", neck="n01", jaw="j0", legs=quad_legs(.5, 24, 30), bob=2.2, lean=0, breathe=["chest"], chains=[dict(b=T, amp=9, f=1.2, lag=.7)] + [dict(b=N[k], ax=1, amp=4 + (k > 0) * 2.4, f=(1.0, 1.25, 1.1)[k], lag=.8, ph=k * 2) for k in range(3)] + [dict(b=N[k], ax=0, amp=3 + (k > 0), f=(1.4, 1.15, 1.6)[k], lag=.8, ph=k * 1.4) for k in range(3)], springs=[["crest", 70, 5, .3]] + [[t, 42, 5, .45] for t in T])
    def neck(k, a, b, c, t0, back, hit, out): # one neck draws back, strikes, settles
        return {f"n{k}0.rx": f"0:0 {back:.2f}:-26 {hit:.2f}:44i {hit+.14:.2f}:36o {out:.2f}:0", f"n{k}1.rx": f"0:0 {back:.2f}:-16 {hit:.2f}:8i {out:.2f}:0", f"n{k}2.rx": f"0:0 {back:.2f}:26 {hit:.2f}:-26i {out:.2f}:0", f"h{k}.rx": f"0:0 {back:.2f}:18 {hit:.2f}:-18i {out:.2f}:0", f"j{k}.rx": f"0:0 {back:.2f}:48 {hit-.06:.2f}:54 {hit:.2f}:-2i {hit+.2:.2f}:6 {out:.2f}:0"}
    m.clip("triple", 2.3, [.62, 1.02, 1.42], j(neck(1, 0, 0, 0, 0, .38, .62, 1.3), neck(2, 0, 0, 0, 0, .78, 1.02, 1.7), neck(0, 0, 0, 0, 0, 1.16, 1.42, 2.3), {"body.rx": "0:0 .4:-4 .62:5i .8:-4 1.02:5i 1.2:-7 1.42:9i 2.3:0", "root.tz": "0:0 .6:-3 1.0:-6 1.2:-3 1.42:-12i 2.3:0", "chest.ry": "0:0 .4:-8 .62:10i .8:8 1.02:-10i 1.42:0 2.3:0"}))
    m.clip("venom", 2.6, [1.0, 1.2, 1.4, 1.6, 1.8], j(*({f"n{k}0.rx": "0:0 .75:-34 1.9:-30 2.6:0", f"n{k}1.rx": "0:0 .75:-10 1.9:-8 2.6:0", f"n{k}2.rx": f"0:0 .75:14 {1.0+k*.1:.2f}:34i {1.2+k*.1:.2f}:12 {1.4+k*.1:.2f}:34i 2.6:0", f"j{k}.rx": f"0:0 .8:12 {1.0+k*.1:.2f}:50i 1.9:40 2.6:0", f"h{k}.rx": "0:0 .75:-14 1.9:-10 2.6:0"} for k in range(3)), {"chest.sx,chest.sy": "0:0 .8:.08 1:0 1.3:.05 1.6:0", "body.rx": "0:0 .8:-7 1.9:-5 2.6:0"}))
    m.clip("stomp", 1.9, [1.04], j({"root.rx": "0:0 .66:-20 .86:-22 1.04:4i 1.24:0", "root.ty": "0:0 .66:5 1.04:-3i 1.24:0", "bleg_r.rx,bleg_l.rx": "0:0 .66:20 1.04:-4i 1.24:0", "fleg_r.rx,fleg_l.rx": "0:0 .66:-52 .86:-56 1.04:0i", "fshin_r.rx,fshin_l.rx": "0:0 .66:60 1.04:0i"}, *({f"n{k}0.rx": "0:0 .66:14 1.04:-16i 1.3:-10 1.9:0", f"j{k}.rx": "0:0 .7:34 1.2:38 1.9:0"} for k in range(3))))
    m.clip("sweep", 2.0, [.92], j(*({f"n{k}0.ry": "0:0 .56:52 .72:56 .92:-54i 1.1:-62o 2:0", f"n{k}1.ry": "0:0 .56:14 .92:-16i 2:0", f"n{k}0.rx": "0:0 .56:16 .92:26i 2:0", f"j{k}.rx": "0:0 .6:30 .92:44 2:0"} for k in range(3)), {"chest.ry": "0:0 .56:18 .92:-22i 2:0", "root.rz": "0:0 .56:4 .92:-5i 2:0"}, {f"{t}.ry": f"0:0 .56:{-8-i} .92:{12+i}i 2:0" for i, t in enumerate(T)}))
    up = lambda e: j(*({f"n{k}0.rx": f"0:0 .45:18 .85:-24b 1.8:-20 {e}:0", f"n{k}1.rx": f"0:0 .85:-14b 1.8:-12 {e}:0", f"n{k}0.ry": f"0:0 .85:{(0, 18, -18)[k]} 1.8:{(0, 16, -16)[k]} {e}:0", f"j{k}.rx": f"0:0 .45:0 .85:52b 1.8:46 {e}:0"} for k in range(3)))
    m.clip("roar", 2.4, [.85], j(up(2.4), *(shiver(f"h{k}", 3) for k in range(3))))
    m.clip("rise", 3.2, [2.1], j({"root.ty": "0:-66 .5:-60 1.5:-10 2.1:3b 2.5:0", "root.rz": "0:0 .5:3 .8:-3 1.1:3 1.4:-3 1.8:0"}, *({f"n{k}0.rx": f"0:-50 {1.0+k*.2:.1f}:-40 2.1:-24b 3.2:0", f"j{k}.rx": f"0:0 {1.4+k*.15:.2f}:0 2.1:52b 2.8:44 3.2:0"} for k in range(3))))
    m.clip("death", 3.8, [], j({"root.ty": "0:0 1.2:0 2.1:-9i 2.3:-8", "root.rz": "0:0 .8:-3 2.1:7i 2.3:5", "fleg_r.rz,bleg_r.rz": "0:0 1.4:0 2.1:56i", "fleg_l.rz,bleg_l.rz": "0:0 1.4:0 2.1:-56i", "crest.rz": "0:0 2.1:20"},
        *({f"n{k}0.rx": f"0:0 .5:-34 {1.3+k*.3:.1f}:-28 {1.9+k*.3:.1f}:{(30, 20, 20)[k]}i {2.1+k*.3:.1f}:{(26, 16, 16)[k]}", f"n{k}1.rx": f"0:0 .5:-16 {1.9+k*.3:.1f}:16i", f"n{k}2.rx": f"0:0 {1.9+k*.3:.1f}:-10i", f"n{k}0.ry": f"0:0 {1.9+k*.3:.1f}:{(10, 24, -24)[k]}", f"h{k}.rx": f"0:0 {1.9+k*.3:.1f}:-16i", f"h{k}.rz": f"0:0 {2.0+k*.3:.1f}:{(16, 40, -40)[k]}", f"j{k}.rx": f"0:0 .5:50 {2.0+k*.3:.1f}:18"} for k in range(3))))
    m.save()


@creature
def ossuron():
    """Ossuron, the Buried King: a dragon with nothing left but bones and a cold fire."""
    m = M("ossuron", (3.4, 4.4), walk=.5, boss=1, ground=1)
    bn = Mat("bone", "bone", lift=.02); old = Mat("bone", "cream", lift=-.16); dk = Mat("bone", "basalt", lift=.2); fire = Mat("glow", "cyan", "cyan"); core = Mat("crystal", "cyan", "cyan", gi=.9); rag = plane(p_membrane, "violet", "violet"); iron = Mat("metal", "slate")
    m.bone("body", "root", (0, 32, 10))
    for i in range(4): m.b("body", 0, 29, 2 + i * 6, 6, 6, 5, bn if i % 2 else old); m.r("body", 0, 33, 2 + i * 6, 2, 9 - i, 3, bn, (-24, 0, 0))
    m.b("body", 0, 25, 22, 18, 7, 7, old); m.b("body", 0, 24, 20, 10, 5, 9, bn)
    m.bone("chest", "body", (0, 33, -1))
    for i in range(3): m.b("chest", 0, 30, -4 - i * 6, 7, 7, 5, bn if i % 2 else old); m.r("chest", 0, 35, -4 - i * 6, 2, 10, 3, bn, (-20, 0, 0))
    m.b("chest", 0, 13, -10, 4, 3, 18, old) # breastbone
    m.bone("fire", "chest", (0, 23, -8)); m.b("fire", 0, 19, -8, 9, 9, 9, core); m.r("fire", 0, 19.5, -8, 8, 8, 8, fire, (45, 0, 45), piv=(0, 23.5, -8))
    for s, n in SIDES:
        for i, z in enumerate((3, -3, -9, -15)): # each rib: out, down, in
            m.r("chest", s * 7, 31, z, 9, 2.6, 2.6, bn, (0, 0, s * -14)); m.r("chest", s * 13, 20 + abs(i - 1.5), z, 2.6, 13, 2.6, bn if i % 2 else old, (0, 0, s * 4)); m.r("chest", s * 7.6, 15, z, 11, 2.4, 2.4, bn, (0, 0, s * 24))
    pr, y, z = "chest", 35, -18; rx = (-46, 4, 16, 18)
    for i in range(5): q = f"n{i}"; w = 6.6 - i * .4; m.bone(q, pr, (0, y, z), ((rx + (6,))[i], 0, 0)); m.b(q, 0, y - w / 2, z - 3.6, w, w, 6.4, bn if i % 2 else old); m.r(q, 0, y + w / 2 - 1, z - 3.4, 2, 7 - i * .6, 2.6, bn, (-30, 0, 0)); [m.r(q, s * 3, y - 1, z - 3.4, 5, 1.8, 2, old, (0, 0, s * -30)) for s in (-1, 1)]; pr, z = q, z - 7.6
    m.bone("head", pr, (0, y, z), (14, 0, 0)); m.b("head", 0, y - 4, z - 5, 13, 9.6, 11, bn.but(lift=.08)); m.b("head", 0, y - 2.6, z - 16.4, 8.4, 6, 13, bn); m.b("head", 0, y + 3, z - 10, 6, 2.4, 12, old); m.b("head", 0, y - .4, z - 22.6, 4, 2.4, 1.2, Mat("flat", "void")); m.b("head", 0, y + 5, z - 5, 14, 2.4, 6, iron)
    m.bone("jaw", "head", (0, y - 3, z - 2)); m.b("jaw", 0, y - 7, z - 12, 8, 2.4, 19, old); m.b("jaw", 0, y - 5, z - 10, 4, .8, 13, fire)
    for s, n in SIDES:
        m.b("head", s * 6.2, y + .4, z - 8, 1.4, 3.6, 4, fire); m.b("jaw", s * 5.4, y - 6.6, z - 2, 2, 5, 5, old)
        for t in range(5): m.b("head", s * 3.6, y - 5, z - 21.6 + t * 3, 1.1, 3.2 - t * .3, 1.1, bn.but(lift=.14)); m.b("jaw", s * 3.4, y - 5, z - 20 + t * 3, 1, 2.6, 1, bn.but(lift=.14))
        m.r("head", s * 5, y + 5, z - 1, 3.6, 14, 3.6, dk, (-70, 0, s * 24)); m.r("head", s * 7, y - 2, z, 2.6, 10, 2.6, dk, (-86, 0, s * 44)); m.r("head", s * 3, y + 6, z - 4, 2, 8, 2, dk, (-40, 0, s * 10))
        # wings: long fingers, torn skin between them
        m.bone(f"w1_{n}", "chest", (s * 9, 37, -5), (0, s * 12, s * 10)); m.b(f"w1_{n}", s * 25, 35.4, -5, 34, 3.6, 3.6, bn); m.b(f"w1_{n}", s * 28, 37.2, 9, 26, 0, 24, rag); m.bone(f"w2_{n}", f"w1_{n}", (s * 41.6, 37, -5), (0, s * -14, 0)); m.b(f"w2_{n}", s * 58, 36, -5, 36, 2.6, 2.6, bn); m.b(f"w2_{n}", s * 57, 37.2, 9, 30, 0, 25, rag); m.b(f"w2_{n}", s * 42, 35, -5, 5, 5, 5, old)
        for a in (24, 52, 80): m.r(f"w2_{n}", s * 57, 36.4, -5, 30, 1.6, 1.6, old, (0, s * -a, 0), piv=(s * 42, 37, -5))
        for p, zz, yy in (("f", -9, 27), ("b", 21, 27)):
            m.bone(f"{p}leg_{n}", "chest" if p == "f" else "body", (s * 11, yy, zz)); m.b(f"{p}leg_{n}", s * 12, 13, zz, 4, 15, 4, bn); m.b(f"{p}leg_{n}", s * 12, 24, zz, 7, 6, 7, old); m.bone(f"{p}shin_{n}", f"{p}leg_{n}", (s * 12, 14, zz)); m.b(f"{p}shin_{n}", s * 12, 11, zz, 5.6, 5, 5.6, old); m.b(f"{p}shin_{n}", s * 10.8, 2, zz, 2, 11, 2.4, bn); m.b(f"{p}shin_{n}", s * 13.4, 2, zz, 2, 11, 2.4, bn); m.b(f"{p}shin_{n}", s * 12, 0, zz - 1, 8, 3, 7, old)
            for x in (-3.4, 0, 3.4): m.b(f"{p}shin_{n}", s * 12 + x, 0, zz - 7, 1.8, 2.2, 6, bn); m.b(f"{p}shin_{n}", s * 12 + x, 0, zz - 11, 1.4, 1.6, 3, dk)
    pr, z = "body", 26
    for i in range(9): q = f"t{i}"; w = 6.4 - i * .5; m.bone(q, pr, (0, 28, z), ((-10, 2, 6, 6, 4, 2, 0, -4, -6)[i], 0, 0)); m.b(q, 0, 28 - w / 2, z + 3.4, w, w, 6, bn if i % 2 else old); m.r(q, 0, 28 + w / 2 - 1, z + 3.4, 1.6, 6 - i * .4, 2.4, bn, (-34, 0, 0)); pr, z = q, z + 7
    m.r(pr, 0, 27, z + 2, 3, 3, 12, dk, (-10, 0, 0))
    for s in (-1, 1): m.r(pr, s * 2, 28, z + 3, 2, 9, 2, dk, (50, 0, s * -50))
    T = [f"t{i}" for i in range(9)]; N = [f"n{i}" for i in range(5)]; F = [("w1_r", "w1_l"), ("w2_r", "w2_l")]
    m.roles = dict(body="body", head="head", neck="n1", jaw="jaw", legs=quad_legs(.5, 28, 40), bob=2, lean=0, wings=[dict(b=[f"w1_{n}", f"w2_{n}"], side=s, amp=30, f=4.2, fold=62) for s, n in SIDES], chains=[dict(b=T, amp=6, f=1.4, lag=.6, grow=.12), dict(b=N, ax=1, amp=3.4, f=.9, lag=.7), dict(b=N, ax=0, amp=2.4, f=1.3, lag=.8)], breathe=["fire"], breath=4, spins=[["fire", 1, 40]], springs=[[t, 55, 5, .4] for t in T])
    wide = lambda a, b, e, up=34: {"w1_r.ry": f"0:0 {a}:-62 {b}:-62 {e}:0", "w1_l.ry": f"0:0 {a}:62 {b}:62 {e}:0", "w2_r.ry": f"0:0 {a}:94 {b}:94 {e}:0", "w2_l.ry": f"0:0 {a}:-94 {b}:-94 {e}:0", "w1_r.rz": f"0:0 {a}:{up} {b}:{up} {e}:0", "w1_l.rz": f"0:0 {a}:{-up} {b}:{-up} {e}:0"}
    m.clip("bite", 1.5, [.68], {"n0.rx": "0:0 .42:-34 .52:-36 .68:42i .82:34 1.5:0", "n1.rx": "0:0 .42:-14 .68:8i 1.5:0", "n2.rx": "0:0 .42:20 .68:-18i 1.5:0", "n3.rx": "0:0 .42:14 .68:-12i 1.5:0", "jaw.rx": "0:0 .45:54 .58:58 .69:-3i .8:9 1.5:0", "root.tz": "0:0 .42:5 .68:-10i 1.5:0", "body.rx": "0:0 .42:-6 .68:7i 1.5:0"})
    m.clip("breath", 3.0, [1.0], {"n0.rx": "0:0 .7:-30 1:28i 2.5:24 3:0", "n1.rx": "0:0 .7:-14 1:8i 2.5:6 3:0", "n2.rx": "0:0 .7:16 1:-10i 2.5:-8 3:0", "head.rx": "0:0 .7:20 1:-10i 2.5:-8 3:0", "jaw.rx": "0:0 .7:8 1:50i 2.5:46 3:0", "fire.sx,fire.sy,fire.sz": "0:0 .8:.7 1:.1i 2.5:-.2 3:0", "n0.ry": "0:0 .9:-24 1.7:24 2.5:-18 3:0", "body.rx": "0:0 .7:-6 1:5i 2.5:4 3:0"})
    m.clip("spikes", 2.2, [1.06], j(wide(.7, 1.3, 2.2, 40), {"root.rx": "0:0 .7:-24 .9:-26 1.06:5i 1.3:0", "root.ty": "0:0 .7:6 1.06:-3i 1.3:0", "bleg_r.rx,bleg_l.rx": "0:0 .7:24 1.06:-5i 1.3:0", "fleg_r.rx,fleg_l.rx": "0:0 .7:-58 .9:-62 1.06:0i", "fshin_r.rx,fshin_l.rx": "0:0 .7:70 1.06:0i", "n0.rx": "0:0 .7:16 1.06:-12i 2.2:0", "jaw.rx": "0:0 .7:30 1.2:40 2.2:0", "fire.sx,fire.sy,fire.sz": "0:0 .9:.5 1.06:.9i 2.2:0"}))
    m.clip("gust", 2.2, [.9, 1.4], j({k: v for k, v in wide(.5, 1.8, 2.2).items() if k.endswith("ry")}, {"w1_r.rz": "0:0 .7:56 .9:-30i 1.15:56 1.4:-30i 2.2:0", "w1_l.rz": "0:0 .7:-56 .9:30i 1.15:-56 1.4:30i 2.2:0", "w2_r.rz": "0:0 .76:26 .96:-28 1.2:26 1.46:-28 2.2:0", "w2_l.rz": "0:0 .76:-26 .96:28 1.2:-26 1.46:28 2.2:0", "root.ty": "0:0 .7:-2 .95:7o 1.15:3 1.45:8o 2.2:0", "body.rx": "0:0 .6:-8 1.8:-8 2.2:0", "jaw.rx": "0:0 .6:24 1.8:24 2.2:0"}))
    m.clip("roar", 2.4, [.85], j(wide(.85, 1.8, 2.4), {"n0.rx": "0:0 .45:26 .85:-26b 1.8:-22 2.4:0", "n1.rx": "0:0 .45:10 .85:-12b 1.8:-10 2.4:0", "jaw.rx": "0:0 .45:0 .85:56b 1.8:50 2.4:0", "fire.sx,fire.sy,fire.sz": "0:0 .85:.8b 1.8:.6 2.4:0"}, shiver("head", 3)))
    m.clip("rise", 3.4, [2.2], j({"root.ty": "0:-70 .6:-66 1.7:-6 2.2:4b 2.6:0", "root.rz": "0:0 .5:3 .8:-3 1.1:3 1.4:-3 1.8:0", "n0.rx": "0:40 1.7:30 2.2:-26b 3.4:0", "jaw.rx": "0:0 1.9:0 2.2:54b 2.9:46 3.4:0", "fire.sx,fire.sy,fire.sz": "0:-.95 1.8:-.95 2.2:.7b 3.4:0"}, {k: v for k, v in wide(2.2, 2.9, 3.4, 42).items()}))
    m.clip("death", 3.8, [], {"n0.rx": "0:0 .5:-38 1.4:-32 2.1:34i 2.3:30", "n1.rx": "0:0 .5:-18 2.1:10i", "n2.rx": "0:0 2.2:-14i", "head.rx": "0:0 2.2:-16i", "head.rz": "0:0 2.2:24i", "jaw.rx": "0:0 .5:56 1.4:48 2.2:26", "root.ty": "0:0 1.3:0 2:-17i 2.15:-14 2.3:-17", "root.rz": "0:0 .9:-3 2:6i", "fleg_r.rx": "0:0 2:-74i", "fleg_l.rx": "0:0 2:-64i", "fshin_r.rx,fshin_l.rx": "0:0 2:18i", "bleg_r.rx,bleg_l.rx": "0:0 2:-62i", "bshin_r.rx,bshin_l.rx": "0:0 2:100i", "w1_r.ry": "0:0 .5:-60 2.1:-50", "w1_l.ry": "0:0 .5:60 2.1:50", "w2_r.ry": "0:0 .5:90 2.1:70", "w2_l.ry": "0:0 .5:-90 2.1:-70", "w1_r.rz": "0:0 .5:50 1.4:44 2.1:-16i", "w1_l.rz": "0:0 .5:-50 1.4:-44 2.1:16i", "fire.sx,fire.sy,fire.sz": "0:0 .6:.6 2.2:-.6"})
    m.save()


@creature
def tempesta():
    """Tempesta, the Storm Serpent: no wings, just a very long body that swims through the clouds."""
    m = M("tempesta", (2.4, 3.0), walk=.6, boss=1)
    sc = Mat("scale", "cyan", s=4, lift=-.06); dk = Mat("scale", "deep", s=4, lift=.08); be = Mat("chitin", "cream", band=4); mane = plane(p_flame, "cyan", "blue"); hr = plane(p_fringe, "star"); gd = Mat("metal", "gold", lift=.05); hn = Mat("bone", "gold"); gl = Mat("glow", "gold", "gold"); el = Mat("glow", "cyan", "cyan")
    Y = 30
    m.bone("body", "root", (0, Y, 0)); m.b("body", 0, Y - 7, 0, 14, 14, 14, sc); m.b("body", 0, Y - 8, 0, 9, 2.4, 13, be); m.r("body", 0, Y + 5, 0, 0, 10, 14, mane, (0, 0, 0)); m.bone("chest", "body", (0, Y, -5), (-6, 0, 0)); m.b("chest", 0, Y - 7.6, -11, 15, 15, 13, sc.but(lift=.02)); m.b("chest", 0, Y - 8.6, -11, 10, 2.4, 12, be); m.b("chest", 0, Y - 3, -11, 16, 5, 6, gd); m.r("chest", 0, Y + 6, -11, 0, 11, 13, mane, (0, 0, 0))
    pr, z = "chest", -16; rx = (-34, 4, 18)
    for i in range(3): q = f"n{i}"; w = 12.6 - i * 1.2; m.bone(q, pr, (0, Y, z), (rx[i], 0, 0)); m.b(q, 0, Y - w / 2, z - 5, w, w, 12, sc if i % 2 else dk); m.b(q, 0, Y - w / 2 - .9, z - 5, w - 4, 2, 11, be); m.r(q, 0, Y + w / 2 - 1.4, z - 5, 0, 10, 13, mane, (0, 0, 0)); pr, z = q, z - 10.6
    m.bone("head", pr, (0, Y, z), (14, 0, 0)); m.b("head", 0, Y - 5, z - 5.6, 13, 11, 12, sc.but(lift=.05)); m.b("head", 0, Y - 3.6, z - 17, 9, 7, 13, sc.but(lift=.02)); m.b("head", 0, Y + 1.4, z - 21.6, 8, 4, 5, gd); m.b("head", 0, Y + 5, z - 8, 9, 2, 8, dk)
    m.bone("jaw", "head", (0, Y - 3.4, z - 3)); m.b("jaw", 0, Y - 8, z - 13, 8, 3.6, 18, be); m.r("jaw", 0, Y - 19, z - 18, 8, 12, 0, hr, (0, 0, 0), piv=(0, Y - 7, z - 18), name="beard"); m.r("jaw", 0, Y - 19, z - 12, 7, 12, 0, hr, (14, 0, 0), piv=(0, Y - 7, z - 12), name="beard2")
    for s, n in SIDES:
        m.b("head", s * 5.6, Y + 1.6, z - 10, 2.2, 2.6, 3.6, gl); m.r("head", s * 4.6, Y + 5.4, z - 2, 2.6, 14, 2.6, hn, (-46, 0, s * 24), name=f"an_{n}"); m.bone(f"an2_{n}", f"an_{n}", (s * 4.6, Y + 14, z - 2), (34, 0, s * 26)); m.b(f"an2_{n}", s * 4.6, Y + 14, z - 2, 2, 9, 2, hn); m.bone(f"an3_{n}", f"an_{n}", (s * 4.6, Y + 18, z - 2), (-30, 0, s * -20)); m.b(f"an3_{n}", s * 4.6, Y + 18, z - 2, 1.8, 8, 1.8, hn)
        m.r("head", s * 6.4, Y - 6, z - 1, 0, 14, 11, mane, (-30, s * 30, s * 14), piv=(s * 6.4, Y, z - 1), name=f"mn_{n}")
        m.bone(f"wh1_{n}", "head", (s * 4.6, Y - .6, z - 21), (0, s * 50, 0)); m.b(f"wh1_{n}", s * 4.6, Y - 1.2, z - 28, 1.2, 1.2, 15, gd); m.bone(f"wh2_{n}", f"wh1_{n}", (s * 4.6, Y - .6, z - 35), (10, s * 60, 0)); m.b(f"wh2_{n}", s * 4.6, Y - 1, z - 43, .9, .9, 17, el)
        for k in range(4): m.b("head", s * 3.8, Y - 6, z - 22 + k * 4, 1.1, 3, 1.1, Mat("bone", "bone")); m.b("jaw", s * 3.4, Y - 4.8, z - 20.6 + k * 4, 1, 2.6, 1, Mat("bone", "bone"))
        for p, b, zz in (("f", "chest", -10), ("b", "t2", 0)):
            if p == "f": m.bone("arm_" + n, b, (s * 7, Y - 5, zz), (20, 0, s * -26)); m.b("arm_" + n, s * 8.4, Y - 16, zz, 5, 13, 6, sc); m.bone("fore_" + n, "arm_" + n, (s * 8.4, Y - 15, zz), (-60, 0, 0)); m.b("fore_" + n, s * 8.4, Y - 25, zz, 4, 11, 4.4, dk); [m.r("fore_" + n, s * 8.4 + x, Y - 30, zz - 1, 1.4, 6, 1.6, hn, (10, 0, x * 5), piv=(s * 8.4 + x, Y - 24, zz - 1)) for x in (-2, 0, 2)]
    pr, z = "body", 6
    for i in range(11):
        q = f"t{i}"; w = 13.6 - i * .95; m.bone(q, pr, (0, Y, z), (0, 0, 0)); m.b(q, 0, Y - w / 2, z + 5, w, w, 12, sc if i % 2 else dk); m.b(q, 0, Y - w / 2 - .8, z + 5, w - 4, 1.8, 11, be); m.r(q, 0, Y + w / 2 - 1.4, z + 5, 0, 9 - i * .4, 12.4, mane, (0, 0, 0))
        if i in (3, 8): 
            for s in (-1, 1): m.r(q, s * w * .5, Y - 13, z + 5, 3, 10, 3.6, sc, (-24, 0, s * -30), piv=(s * w * .5, Y - 3, z + 5))
        if i in (1, 5, 9): m.b(q, 0, Y - w / 2 - .6, z + 1, w + 1.4, w + 1.4, 3, gd)
        pr, z = q, z + 10.4
    for a in (-34, 0, 34): m.r(pr, 0, Y - 8, z + 9, 0, 16, 22, mane, (0, a, 0), piv=(0, Y, z))
    m.bone("pearl", "root", (0, Y - 17.5, -34)); m.b("pearl", 0, Y - 20, -34, 5, 5, 5, Mat("glow", "star", "white")); m.r("pearl", 0, Y - 20, -34, 5, 5, 5, Mat("glow", "cyan", "cyan"), (45, 45, 0), piv=(0, Y - 17.5, -34)); m.r("pearl", 0, Y - 18, -34, 10, 1, 10, gd, (24, 0, 14), piv=(0, Y - 17.5, -34))
    T = [f"t{i}" for i in range(11)]; N = ["n0", "n1", "n2"]
    m.roles = dict(body="body", head="head", neck="n0", jaw="jaw", float=4, lean=2, arms=[["arm_r", "fore_r"], ["arm_l", "fore_l"]], armAmp=8, chains=[dict(b=T, ax=1, amp=13, f=1.5, lag=.62, grow=.03, walk=1.5), dict(b=T, ax=0, amp=8, f=1.1, lag=.7, grow=.04, walk=1.2), dict(b=N, ax=1, amp=5, f=1.3, lag=.7), dict(b=["wh1_r", "wh2_r"], ax=1, amp=12, f=1.7, lag=.9), dict(b=["wh1_l", "wh2_l"], ax=1, amp=12, f=1.7, lag=.9, ph=1)], spins=[["pearl", 1, 60]], springs=[["beard", 40, 4, 1], ["beard2", 38, 4, 1], ["mn_r", 50, 4, .8], ["mn_l", 50, 4, .8]] + [[t, 40, 5, .35] for t in T])
    whip = lambda a, t: {f"{q}.ry": f"0:0 {t:.2f}:{a} {t+.4:.2f}:{-a}i {t+.9:.2f}:0" for q in T[3:]}
    m.clip("coil", 2.2, [.95, 1.25], j({"root.ry": "0:0 .6:-60 .75:-64 1.5:680i 2.2:720", "root.rz": "0:0 .6:-10 1:14 2.2:0", "body.rx": "0:0 .6:-10 1:8 2.2:0", "jaw.rx": "0:0 .6:30 1.5:30 2.2:0"}, {f"{q}.ry": f"0:0 .6:18 .95:26 1.5:26 2.2:0" for q in T}))
    m.clip("bolts", 2.3, [.9, 1.15, 1.4, 1.65], {"n0.rx": "0:0 .6:-30 1.7:-24 2.3:0", "n1.rx": "0:0 .6:-12 .9:12i 1.05:-8 1.15:12i 1.3:-8 1.4:12i 1.55:-8 1.65:12i 2.3:0", "head.rx": "0:0 .6:10 1.7:8 2.3:0", "jaw.rx": "0:0 .7:14 .9:52i 1.7:40 2.3:0", "arm_r.rx,arm_l.rx": "0:0 .6:-70 1.7:-64 2.3:0", "pearl.sx,pearl.sy,pearl.sz": "0:0 .7:1.2 1.7:1 2.3:0"})
    m.clip("thunder", 2.8, [1.1, 1.5, 1.9], j({"root.ty": "0:0 .8:16 2.1:18 2.8:0", "root.rx": "0:0 .8:-26 2.1:-24 2.8:0", "n0.rx": "0:0 .8:-26 2.1:-24 2.8:0", "head.rx": "0:0 .8:-14 2.1:-12 2.8:0", "jaw.rx": "0:0 .9:54b 2.1:48 2.8:0", "arm_r.rz": "0:0 .8:50 2.1:50 2.8:0", "arm_l.rz": "0:0 .8:-50 2.1:-50 2.8:0", "pearl.ty": "0:0 .9:26 2.1:28 2.8:0", "pearl.sx,pearl.sy,pearl.sz": "0:0 1.1:2b 1.3:1 1.5:2b 1.7:1 1.9:2b 2.8:0"}))
    m.clip("dive", 1.8, [.9], j({"root.rx": "0:0 .55:-22 .7:-24 .9:20i 1.2:10 1.8:0", "root.ty": "0:0 .55:12 .9:-6i 1.8:0", "n0.rx": "0:0 .55:-20 .9:24i 1.8:0", "jaw.rx": "0:0 .5:50 .84:56 .92:0i 1.8:0", "arm_r.rx,arm_l.rx": "0:0 .55:-80 .9:20i 1.8:0"}, whip(14, .7)))
    m.clip("roar", 2.4, [.85], j({"n0.rx": "0:0 .45:22 .85:-28b 1.8:-24 2.4:0", "n1.rx": "0:0 .85:-12b 1.8:-10 2.4:0", "jaw.rx": "0:0 .45:0 .85:56b 1.8:50 2.4:0", "arm_r.rz": "0:0 .85:46b 1.8:40 2.4:0", "arm_l.rz": "0:0 .85:-46b 1.8:-40 2.4:0", "mn_r.rz": "0:0 .85:30b 2.4:0", "mn_l.rz": "0:0 .85:-30b 2.4:0"}, shiver("head", 3)))
    m.clip("rise", 3.4, [2.3], j({"root.ty": "0:190 1.6:40 2.3:-6o 2.8:0", "root.ry": "0:-540 2.3:0o", "root.rx": "0:60 1.6:40 2.3:-20b 3.4:0", "jaw.rx": "0:0 2:0 2.3:56b 3:46 3.4:0", "n0.rx": "0:0 2:10 2.3:-26b 3.4:0"}, {f"{q}.ry": "0:16 1.8:20 2.6:0" for q in T}))
    m.clip("death", 3.8, [], j({"root.ty": "0:0 .6:6 1.2:4 2:-22i 2.2:-19 2.4:-22", "root.rz": "0:0 .6:-10 2:20i 2.3:16", "n0.rx": "0:0 .5:-34 1.2:-28 2.1:12i", "n1.rx": "0:0 2.1:8i", "head.rx": "0:0 2.1:-14i", "head.rz": "0:0 2.1:30i", "jaw.rx": "0:0 .5:54 2.1:24", "arm_r.rx": "0:0 2:-40i", "arm_l.rx": "0:0 2:-20i", "pearl.sx,pearl.sy,pearl.sz": "0:0 .6:1 2:-.99i"}, {f"{q}.ry": f"0:0 .7:{(-1)**i*10} 2.1:{17 if i < 6 else -9}" for i, q in enumerate(T)}))
    m.save()


@creature
def aurelwyn():
    """Aurelwyn, the Dawn Plume: four feathered wings, a crown of quills and a tail like a banner."""
    m = M("aurelwyn", (2.6, 3.4), walk=.6, boss=1)
    wh = Mat("scale", "snow", s=4, lift=.16); gd = Mat("metal", "gold", lift=.06); pk = Mat("scale", "pink", s=4, lift=.06); be = Mat("chitin", "cream", band=4, lift=.06); gl = Mat("glow", "gold", "gold"); q1 = plane(p_feather, "star"); q2 = plane(p_feather, "pink"); q3 = plane(p_feather, "gold"); tl = plane(p_feather, "cyan")
    Y = 30
    m.bone("body", "root", (0, Y, 6)); m.b("body", 0, Y - 7, 8, 14, 13, 20, wh); m.b("body", 0, Y - 8, 7, 9, 3, 18, be); m.bone("chest", "body", (0, Y, -2), (-6, 0, 0)); m.b("chest", 0, Y - 8, -7, 17, 17, 14, wh.but(lift=.1)); m.b("chest", 0, Y - 9, -9, 12, 12, 11, be); m.b("chest", 0, Y - 3, -14.4, 7, 7, 1.4, gl); m.b("chest", 0, Y - 5, -13.8, 11, 11, .8, gd)
    for a in (-24, 0, 24): m.r("chest", 0, Y - 14, -12, 12, 13, 0, plane(p_fringe, "fur_white"), (12, a, 0), piv=(0, Y - 3, -12), name=f"ruff{a}")
    pr, z = "chest", -13; rx = (-50, 8, 16, 18)
    for i in range(4): q = f"n{i}"; w = 10 - i * 1.1; m.bone(q, pr, (0, Y + 3, z), (rx[i], 0, 0)); m.b(q, 0, Y + 3 - w / 2, z - 4.6, w, w, 10.6, wh if i % 2 else pk); m.b(q, 0, Y + 2.4 - w / 2, z - 4.6, w - 3, 2, 10, be); m.r(q, 0, Y + 2 + w / 2, z - 4, 0, 9, 10, plane(p_flame, "gold", "gold"), (0, 0, 0)); pr, z = q, z - 9.4
    y = Y + 3
    m.bone("head", pr, (0, y, z), (16, 0, 0)); m.b("head", 0, y - 4.4, z - 4.6, 11, 9.6, 10, wh.but(lift=.12)); m.b("head", 0, y - 3.4, z - 14.6, 7, 6, 12, wh.but(lift=.1)); m.b("head", 0, y + .4, z - 17, 5, 3.4, 8, gd); m.b("head", 0, y + 4.4, z - 5, 8, 2, 8, gd); m.bone("jaw", "head", (0, y - 2.6, z - 3)); m.b("jaw", 0, y - 6, z - 11, 6, 2.6, 15, be)
    for k, (x, a, h) in enumerate(((0, 0, 20), (-3, 18, 17), (3, -18, 17), (-5, 38, 13), (5, -38, 13))): m.r("head", x, y + 5, z - 1, 5, h, 0, (q2, q1, q1, q3, q3)[k], (-50 - k * 2, 0, a + 180 if 0 else a), name=f"cr{k}")
    for s, n in SIDES:
        m.b("head", s * 5, y + .8, z - 7.4, 1.6, 2.6, 3.4, gl); m.r("head", s * 4.8, y + 3, z - 1, 2.2, 12, 2.2, gd, (-74, 0, s * 26))
        for k in range(3): m.b("head", s * 2.8, y - 5, z - 19 + k * 4, 1, 2.6, 1, Mat("bone", "bone"))
        for w_, zz, yy, L, W, a, b_ in (("a", -8, Y + 6, 30, 26, q1, q2), ("b", 10, Y + 4, 22, 20, q2, q3)):
            m.bone(f"{w_}1_{n}", "chest" if w_ == "a" else "body", (s * 7, yy, zz), (0, s * (-6 if w_ == "a" else 18), s * 6)); m.b(f"{w_}1_{n}", s * (7 + L / 2), yy - 1.6, zz, L, 3.4, 4, wh.but(lift=.1)); m.b(f"{w_}1_{n}", s * (7 + L / 2), yy + .4, zz + W / 2, L, 0, W, a); m.b(f"{w_}1_{n}", s * (7 + L / 2), yy + 1, zz + W * .28, L, 0, W * .56, b_); m.b(f"{w_}1_{n}", s * 8.6, yy - 2.6, zz, 5, 5.4, 6, gd)
            m.bone(f"{w_}2_{n}", f"{w_}1_{n}", (s * (7 + L), yy, zz), (0, s * 14, 0)); m.b(f"{w_}2_{n}", s * (7 + L * 1.55), yy - 1, zz, L * 1.1, 2.2, 3, wh); m.b(f"{w_}2_{n}", s * (7 + L * 1.55), yy + .2, zz + W * .54, L * 1.1, 0, W * 1.08, a); m.b(f"{w_}2_{n}", s * (7 + L * 1.55), yy + .8, zz + W * .27, L * 1.1, 0, W * .5, b_)
        m.bone(f"leg_{n}", "body", (s * 5, Y - 5, 13), (40, 0, 0)); m.b(f"leg_{n}", s * 5.6, Y - 14, 13, 6, 11, 8, wh); m.bone(f"shin_{n}", f"leg_{n}", (s * 5.6, Y - 13, 13), (-30, 0, 0)); m.b(f"shin_{n}", s * 5.6, Y - 21, 13, 3, 9, 3.4, gd); [m.r(f"shin_{n}", s * 5.6 + x, Y - 26, 12, 1.4, 6, 1.6, Mat("bone", "basalt"), (12, 0, x * 6), piv=(s * 5.6 + x, Y - 20, 12)) for x in (-2, 0, 2)]
    pr, z = "body", 17
    for i in range(6): q = f"t{i}"; w = 9 - i * 1.1; m.bone(q, pr, (0, Y, z), ((-6, 4, 4, 2, 0, 0)[i], 0, 0)); m.b(q, 0, Y - w / 2, z + 4.6, w, w, 11, wh if i % 2 else pk); m.r(q, 0, Y + w / 2 - .4, z + 5, w + 10, 0, 12, (q3, tl)[i % 2], (0, 0, 0)); pr, z = q, z + 9.6
    for k, a in enumerate((-30, -10, 10, 30)): m.bone(f"rb{k}", pr, (0, Y, z), (0, a, 0)); m.b(f"rb{k}", 0, Y + .2 * k, z + 17, 9, 0, 34, (q2, tl, tl, q2)[k]); m.b(f"rb{k}", 0, Y + .2 * k + .1, z + 31, 5, 1, 5, gl)
    T = [f"t{i}" for i in range(6)]; N = [f"n{i}" for i in range(4)]
    m.roles = dict(body="body", head="head", neck="n1", jaw="jaw", float=2.4, lean=2, breathe=["chest"], wings=[dict(b=[f"a1_{n}", f"a2_{n}"], side=s, amp=30, f=5) for s, n in SIDES] + [dict(b=[f"b1_{n}", f"b2_{n}"], side=s, amp=24, f=5) for s, n in SIDES], chains=[dict(b=T, ax=0, amp=6, f=1.6, lag=.6, grow=.1), dict(b=T, ax=1, amp=7, f=1.1, lag=.6, grow=.1), dict(b=N, ax=1, amp=3, f=1.1, lag=.7), dict(b=["rb0", "rb1", "rb2", "rb3"], ax=0, amp=10, f=1.9, lag=.5, grow=0)], springs=[[f"cr{k}", 60, 4, .8] for k in range(5)] + [[t, 40, 5, .4] for t in T] + [[f"rb{k}", 30, 3.5, .9] for k in range(4)])
    m.clip("talons", 1.8, [.9], {"root.rx": "0:0 .5:-26 .68:-30 .9:14i 1.1:4 1.8:0", "root.ty": "0:0 .5:14 .9:-6i 1.8:0", "leg_r.rx,leg_l.rx": "0:0 .5:20 .9:-110i 1.1:-96 1.8:0", "shin_r.rx,shin_l.rx": "0:0 .5:-20 .9:30i 1.8:0", "a1_r.rz": "0:0 .5:44 .9:60 1.8:0", "a1_l.rz": "0:0 .5:-44 .9:-60 1.8:0", "n0.rx": "0:0 .9:16i 1.8:0", "jaw.rx": "0:0 .6:40 1:46 1.8:0"})
    m.clip("feathers", 2.2, [.86, 1.16, 1.46], {"a1_r.rz": "0:0 .6:54 .86:-34i 1.02:50 1.16:-34i 1.32:50 1.46:-34i 2.2:0", "a1_l.rz": "0:0 .6:-54 .86:34i 1.02:-50 1.16:34i 1.32:-50 1.46:34i 2.2:0", "b1_r.rz": "0:0 .66:40 .92:-26i 1.08:40 1.22:-26i 1.38:40 1.52:-26i 2.2:0", "b1_l.rz": "0:0 .66:-40 .92:26i 1.08:-40 1.22:26i 1.38:-40 1.52:26i 2.2:0", "root.rx": "0:0 .6:-18 1.5:-16 2.2:0", "n0.rx": "0:0 .6:10 1.5:10 2.2:0"})
    m.clip("gale", 2.4, [1.0, 1.5], {"root.rx": "0:0 .7:-40 1.7:-38 2.4:0", "a1_r.rz": "0:0 .75:70 1.0:-50i 1.25:70 1.5:-50i 2.4:0", "a1_l.rz": "0:0 .75:-70 1.0:50i 1.25:-70 1.5:50i 2.4:0", "b1_r.rz": "0:0 .8:50 1.06:-40i 1.3:50 1.56:-40i 2.4:0", "b1_l.rz": "0:0 .8:-50 1.06:40i 1.3:-50 1.56:40i 2.4:0", "root.ty": "0:0 .8:-3 1.05:8o 1.3:3 1.55:9o 2.4:0", "jaw.rx": "0:0 .8:30 1.7:30 2.4:0", "n0.rx": "0:0 .8:26 1.7:26 2.4:0"})
    m.clip("lightrain", 2.6, [1.1, 1.5, 1.9], {"n0.rx": "0:0 .7:-36 2.0:-32 2.6:0", "head.rx": "0:0 .7:-20 2.0:-18 2.6:0", "jaw.rx": "0:0 .8:50b 2.0:44 2.6:0", "root.ty": "0:0 .8:10 2.0:12 2.6:0", "a1_r.rz": "0:0 .8:50 2.0:54 2.6:0", "a1_l.rz": "0:0 .8:-50 2.0:-54 2.6:0", "b1_r.rz": "0:0 .8:-30 2.0:-34 2.6:0", "b1_l.rz": "0:0 .8:30 2.0:34 2.6:0", **{f"cr{k}.rx": "0:0 .9:40b 2:36 2.6:0" for k in range(5)}})
    m.clip("roar", 2.4, [.85], j({"n0.rx": "0:0 .45:24 .85:-24b 1.8:-20 2.4:0", "n1.rx": "0:0 .85:-12b 1.8:-10 2.4:0", "jaw.rx": "0:0 .45:0 .85:52b 1.8:46 2.4:0", "a1_r.rz": "0:0 .85:50b 1.8:46 2.4:0", "a1_l.rz": "0:0 .85:-50b 1.8:-46 2.4:0", "b1_r.rz": "0:0 .85:30b 1.8:26 2.4:0", "b1_l.rz": "0:0 .85:-30b 1.8:-26 2.4:0", **{f"cr{k}.rx": "0:0 .85:44b 1.8:40 2.4:0" for k in range(5)}}, shiver("head", 3)))
    m.clip("rise", 3.4, [2.3], {"root.ty": "0:200 1.7:36 2.3:-5o 2.8:0", "root.rx": "0:40 1.7:20 2.3:-24b 3.4:0", "root.ry": "0:-360 2.2:0o", "jaw.rx": "0:0 2:0 2.3:52b 3:44 3.4:0", "leg_r.rx,leg_l.rx": "0:0 2:-50 2.6:-40 3.4:0", "n0.rx": "0:0 2.3:-20b 3.4:0", **{f"cr{k}.rx": "0:0 2.3:44b 3.4:0" for k in range(5)}})
    m.clip("death", 3.8, [], {"root.ty": "0:0 .6:6 1.2:4 2:-22i 2.2:-19 2.4:-22", "root.rx": "0:0 .6:-14 2:4i", "root.rz": "0:0 .8:-6 2:9i", "n0.rx": "0:0 .5:-30 1.3:-26 2.1:34i 2.3:30", "n1.rx": "0:0 2.1:10i", "n2.rx": "0:0 2.2:-14i", "head.rx": "0:0 2.2:-18i", "head.rz": "0:0 2.2:24i", "jaw.rx": "0:0 .5:50 2.1:16", "a1_r.rz": "0:0 .5:60 1.3:50 2.1:-10i", "a1_l.rz": "0:0 .5:-60 1.3:-50 2.1:16i", "a2_r.rz": "0:0 .6:-20 2.1:6", "a2_l.rz": "0:0 .6:20 2.1:-10", "b1_r.rz": "0:0 .5:40 2.1:-8i", "b1_l.rz": "0:0 .5:-40 2.1:14i", "leg_r.rx,leg_l.rx": "0:0 2:40i", **{f"cr{k}.rx": "0:0 2.2:-20" for k in range(5)}})
    m.save()
