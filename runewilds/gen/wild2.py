"""Sunscar (desert, savanna, badlands) and Deepvault (caves)."""
from core import *
from wild1 import biped_legs, quad_legs


def crawl(n_pairs, amp=20, knee=20, f=1.0): return [dict(b=[f"hip_{n}{k}"], ph=(k * .5 + (0 if s < 0 else .5)) % 1, amp=amp, knee=knee, f=f, sprawl=1, side=s) for s, n in SIDES for k in range(n_pairs)]


@creature
def dunescorpion():
    m = M("dunescorpion", (1.7, 1.5), walk=1.1)
    sh = Mat("chitin", "terra", band=6); dk = Mat("chitin", "chitin", band=5); vn = Mat("glow", "green", "lime")
    m.bone("body", "root", (0, 7, 2)); m.b("body", 0, 4.4, -3, 13, 6, 9, sh.but(lift=.06)); m.b("body", 0, 4.8, 5, 11, 5.4, 8, sh); m.b("body", 0, 9.6, 1, 8, 1.6, 14, dk)
    m.b("body", 0, 5, -8.4, 8, 4, 3, sh.but(lift=.1))
    for x in (-2.6, -.9, .9, 2.6): m.b("body", x, 8, -9.2 + abs(x) * .3, 1.2, 1.2, 1, Mat("glow", "gold", "amber"))
    pr, y, z = "body", 8, 8
    ang = (-22, -34, -40, -44, -40)
    for i in range(5):
        q = f"t{i}"; w = 6.4 - i * .8; m.bone(q, pr, (0, y, z), (-ang[i], 0, 0)); m.b(q, 0, y - w / 2, z + 3.4, w, w, 7.4, sh.but(lift=.02 * i)); m.b(q, 0, y + w / 2 - .4, z + 3.4, w * .4, 1.4, 5, dk); pr, z = q, z + 6.6
    m.bone("sting", pr, (0, y, z), (44, 0, 0)); m.b("sting", 0, y - 2.4, z + 2.4, 5, 5, 5, vn); m.r("sting", 0, y - 1, z + 4.4, 2, 2, 7, Mat("bone", "basalt"), (24, 0, 0), piv=(0, y, z + 4))
    for s, n in SIDES:
        m.r("body", s * 1.8, 3.6, -9.6, 1.6, 3, 2.4, dk, (20, 0, s * 10), piv=(s * 1.8, 6.4, -9), name=f"mand_{n}")
        m.bone(f"arm_{n}", "body", (s * 5.4, 7, -6), (0, s * -34, 0)); m.b(f"arm_{n}", s * 5.4, 5.6, -10, 2.8, 2.8, 9, sh)
        m.bone(f"claw_{n}", f"arm_{n}", (s * 5.4, 7, -14), (0, s * 48, 0)); m.b(f"claw_{n}", s * 5.6, 4.6, -17.6, 6, 5, 7, sh.but(lift=.12)); m.b(f"claw_{n}", s * 7.6, 5, -23.6, 2, 3.6, 7, dk)
        m.bone(f"pinch_{n}", f"claw_{n}", (s * 4, 7, -20), (0, s * -12, 0)); m.b(f"pinch_{n}", s * 4, 5.2, -23.4, 1.8, 3, 7.6, dk.but(lift=.1))
        for k, (zz, yaw) in enumerate(((-4, -34), (-.6, -10), (3, 14), (6.4, 38))):
            q = f"{n}{k}"; m.bone(f"hip_{q}", "body", (s * 5.6, 6.6, zz), (0, s * yaw, 0)); m.r(f"hip_{q}", s * 5.6, 5.8, zz, 2, 8.6, 2, sh, (0, 0, s * 56), name=f"th_{q}"); m.bone(f"tib_{q}", f"th_{q}", (s * 5.6, 13.6, zz), (0, 0, s * 92)); m.b(f"tib_{q}", s * 5.6, 13.4, zz, 1.4, 10.4, 1.4, dk)
    m.roles = dict(body="body", legs=crawl(4, 19, 17, 1.15), bob=.5, lean=0, breathe=["body"], chains=[dict(b=[f"t{i}" for i in range(5)], ax=1, amp=3.4, f=1.6, lag=.5), dict(b=[f"t{i}" for i in range(5)], ax=0, amp=2.4, f=2.1, lag=.6), dict(b=["pinch_r"], amp=8, f=3), dict(b=["pinch_l"], amp=-8, f=3.4)], springs=[[f"t{i}", 60, 7, .35] for i in range(5)])
    T = [f"t{i}" for i in range(5)]
    m.clip("sting", 1.1, [.52], {**{f"{b}.rx": "0:0 .32:-13 .4:-15 .52:32i .64:26o 1.1:0" for b in T[:3]}, **{f"{b}.rx": "0:0 .32:10 .4:12 .52:14i .64:8 1.1:0" for b in T[3:]}, "sting.rx": "0:0 .34:-24 .52:40i .7:26 1.1:0", "body.rx": "0:0 .32:-7 .52:10i 1.1:0", "root.tz": "0:0 .32:2 .52:-4i 1.1:0", "arm_r.ry": "0:0 .32:-16 1.1:0", "arm_l.ry": "0:0 .32:16 1.1:0"})
    m.clip("pinch", 1.05, [.42, .62], {"arm_r.ry": "0:0 .28:-46 .42:26i .56:18 1.05:0", "pinch_r.ry": "0:0 .28:44 .43:-8i 1.05:0", "arm_l.ry": "0:0 .4:46 .62:-26i .76:-18 1.05:0", "pinch_l.ry": "0:0 .45:-44 .63:8i 1.05:0", "body.ry": "0:0 .28:14 .44:-16i .64:16i 1.05:0", "root.tz": "0:0 .3:1 .62:-4i 1.05:0"})
    m.clip("venom", 1.3, [.62, .74, .86], {**{f"{b}.rx": "0:0 .45:-9 .62:17i .9:14 1.3:0" for b in T}, "sting.rx": "0:0 .45:-30 .62:4i .68:-14 .74:4 .8:-14 .86:4 1.3:0", "sting.sx,sting.sy": "0:0 .45:.3 .62:-.1i .7:.2 .74:-.1 .82:.2 .86:-.1 1.3:0", "body.rx": "0:0 .45:-6 .62:8i 1.3:0"})
    m.clip("death", 1.5, [], j({f"{b}.rx": "0:0 .3:-14 .9:-26i 1.1:-22" for b in T}, {"root.ty": "0:0 .25:1.6o .7:-3i", "body.rz": "0:0 .3:9 .8:-6", "arm_r.ry": "0:0 .8:-40", "arm_l.ry": "0:0 .8:40"}, {f"hip_{n}{k}.rz": f"0:0 .3:{s*14} .9:{s*34}i 1.4:{s*30}" for s, n in SIDES for k in range(4)}))
    m.save()


@creature
def sandserpent():
    m = M("sandserpent", (1.3, 2.3), walk=1)
    sc = Mat("scale", "sand", s=4); bl = Mat("chitin", "cream", band=4); rd = Mat("scale", "sunred", s=4)
    m.bone("body", "root", (0, 3, 2)); m.b("body", 0, 0, 2, 9, 6.4, 9, sc)
    pr, z = "body", 6
    for i in range(6):
        q = f"t{i}"; w = 8.4 - i * 1.1; m.bone(q, pr, (0, 3, z), (0, 0, 0)); m.b(q, 0, 0, z + 3.6, w, max(2, w * .74), 8.4, sc if i % 2 else rd); pr, z = q, z + 7.4
    m.b(pr, 0, .4, z + 2, 2.6, 2.6, 5, Mat("bone", "bone"))
    m.bone("n0", "body", (0, 4, -1), (-16, 0, 0)); m.b("n0", 0, 2, -1.4, 8.4, 9, 7.6, sc); m.b("n0", 0, 2, -5.4, 5.6, 9, .8, bl)
    m.bone("n1", "n0", (0, 10, -1.4), (-8, 0, 0)); m.b("n1", 0, 9.6, -1.4, 8, 9, 7, sc); m.b("n1", 0, 9.6, -5.1, 5.4, 9, .8, bl)
    m.bone("n2", "n1", (0, 18, -1.4), (14, 0, 0)); m.b("n2", 0, 17.6, -1.4, 7.4, 9, 6.4, sc); m.b("n2", 0, 17.6, -4.8, 5, 9, .8, bl)
    for s, n in SIDES: m.bone(f"hood_{n}", "n2", (s * 3, 22, -1), (0, s * 18, 0)); m.b(f"hood_{n}", s * 7, 13, -1, 8, 15, 1.4, rd, faces=dict(front=bl)); m.b(f"hood_{n}", s * 7, 20, -2, 3, 3, .6, Mat("glow", "gold", "amber"))
    m.bone("head", "n2", (0, 26, -1.4), (10, 0, 0)); m.b("head", 0, 25, -4, 8.4, 5.4, 9, sc.but(lift=.05)); m.b("head", 0, 25, -10.4, 6, 4, 5, sc.but(lift=.08)); m.b("head", 0, 30, -2, 4, 1.6, 8, rd)
    m.bone("jaw", "head", (0, 25.4, -3)); m.b("jaw", 0, 23.4, -7.6, 5.4, 2, 9, bl)
    m.bone("tongue", "jaw", (0, 25, -9)); m.b("tongue", 0, 25.2, -13, 1.4, 0, 8, plane(lambda nx, ny, xx, yy, w, h, r: ((ny > .35) | (abs(nx - .5) > .2), .6 + nx * 0, None), "red"))
    for s, n in SIDES: m.b("head", s * 3.8, 27.6, -6, 1.6, 1.8, 2.4, Mat("glow", "ember", "red")); m.b("jaw", s * 1.8, 24.6, -11, .9, 2.6, .9, Mat("bone", "bone")); m.b("head", s * 2, 22.4, -12, 1, 3, 1, Mat("bone", "bone"))
    T = [f"t{i}" for i in range(6)]
    m.roles = dict(body="body", head="head", jaw="jaw", bob=0, chains=[dict(b=T, ax=1, amp=13, f=1.4, lag=.95, walk=2.0, grow=.1), dict(b=["n0", "n1", "n2"], ax=2, amp=5, f=1.3, lag=.8, walk=.8), dict(b=["n0", "n1", "n2"], ax=0, amp=2.5, f=1.9, lag=.8), dict(b=["tongue"], ax=0, amp=22, f=7)], breathe=["n0", "n1"], springs=[["hood_r", 100, 6, .8], ["hood_l", 100, 6, .8]] + [[t, 50, 6, .4] for t in T])
    m.clip("strike", 1.0, [.46], {"n0.rx": "0:0 .3:-24 .36:-26 .46:52i .58:44o 1:0", "n1.rx": "0:0 .3:-20 .46:28i 1:0", "n2.rx": "0:0 .3:38 .46:-34i 1:0", "head.rx": "0:0 .3:10 .46:-30i 1:0", "jaw.rx": "0:0 .3:20 .42:66 .47:0i 1:0", "hood_r.ry": "0:0 .3:-26 1:0", "hood_l.ry": "0:0 .3:26 1:0", "root.tz": "0:0 .3:3 .46:-7i 1:0"})
    m.clip("spit", 1.3, [.66], {"n0.rx": "0:0 .45:-18 .66:14i 1.3:0", "n1.rx": "0:0 .45:-12 .66:8i 1.3:0", "n2.rx": "0:0 .45:-10 .66:12i 1.3:0", "head.rx": "0:0 .45:-22 .66:-6i 1.3:0", "jaw.rx": "0:0 .5:14 .66:58i .85:40 1.3:0", "hood_r.sx,hood_l.sx,hood_r.sy,hood_l.sy": "0:0 .4:.3b .9:.2 1.3:0"})
    m.clip("coil", 1.5, [.78], {**{f"{t}.ry": "0:0 .45:26 .6:28 .78:-30i 1:-18 1.5:0" for t in T}, "root.ry": "0:0 .45:-50 .78:330i 1.5:360", "n0.rx": "0:0 .45:-16 .8:14 1.5:0"})
    m.clip("death", 1.6, [], {"n0.rx": "0:0 .3:-30 .85:66i .95:60 1.1:64", "n1.rx": "0:0 .3:-20 .9:20i", "n2.rx": "0:0 .3:-20 .95:4", "n0.rz": "0:0 .3:14 1:-20", "head.rz": "0:0 .9:50", "jaw.rx": "0:0 .3:60 1:36", **{f"{t}.ry": f"0:0 .5:{(-1)**i*20} 1.2:{(-1)**i*-12}" for i, t in enumerate(T)}})
    m.save()


@creature
def tombjackal():
    m = M("tombjackal", (.8, 2.4), walk=1)
    fu = Mat("fur", "basalt", lift=.1); gd = Mat("metal", "gold"); wr = Mat("chitin", "cream", band=3, lift=-.08); bl = Mat("cloth", "teal", lift=.05); 
    m.bone("body", "root", (0, 15, 0)); m.b("body", 0, 13, 0, 7, 5, 4.6, wr); m.b("body", 0, 12, 0, 8.6, 2.4, 6, gd); m.bone("chest", "body", (0, 18, 0), (6, 0, 0)); m.b("chest", 0, 17.6, 0, 10, 8, 6, fu); m.b("chest", 0, 23.4, 0, 12, 2.6, 8, gd); m.b("chest", 0, 20.4, -3.4, 4, 3.4, 1, Mat("glow", "teal", "cyan"))
    for z, nme in ((-3, "lcf"), (3, "lcb")): m.r("body", 0, 3.6, z, 5, 9.6, .8, bl, (0, 0, 0), piv=(0, 13, z), name=nme)
    m.bone("neck", "chest", (0, 26, 0), (4, 0, 0)); m.b("neck", 0, 25, 0, 4.4, 4, 4.4, fu)
    m.bone("head", "neck", (0, 28.6, 0)); m.b("head", 0, 28, -.6, 6.4, 6, 6.4, fu.but(lift=.14)); m.b("head", 0, 28, -6.4, 3.2, 3.2, 6.4, fu.but(lift=.18)); m.b("head", 0, 30.6, -9.4, 1.8, 1.2, .8, Mat("flat", "void")); m.b("head", 0, 27, 2.4, 9, 8, 2, Mat("chitin", "teal", band=3)); m.b("head", 0, 33.6, -.4, 7, 1.6, 7, gd)
    m.bone("jaw", "head", (0, 28.6, -2.4)); m.b("jaw", 0, 26.8, -6, 2.6, 1.4, 6, fu)
    for s, n in SIDES:
        m.r("head", s * 2.2, 34.6, 0, 2.6, 8, 1.4, fu.but(lift=.1), (-4, 0, s * 8), name=f"ear_{n}"); m.b("head", s * 2, 31.4, -4, 1.8, 1.1, .5, Mat("glow", "teal", "cyan")); m.r("head", s * 4.4, 21, -1, 2.4, 8, 1.4, Mat("chitin", "teal", band=3), (0, 0, 0), piv=(s * 4.4, 28.6, -1), name=f"nem_{n}")
        m.bone(f"arm_{n}", "chest", (s * 6, 24, 0), (0, 0, s * -7)); m.b(f"arm_{n}", s * 7, 16.6, 0, 3.4, 8.6, 3.6, fu.but(lift=.1)); m.b(f"arm_{n}", s * 7, 22.6, 0, 5, 3, 5.4, gd); m.bone(f"fore_{n}", f"arm_{n}", (s * 7, 17, 0), (-16, 0, 0)); m.b(f"fore_{n}", s * 7, 10, 0, 3, 7.6, 3, wr); m.b(f"fore_{n}", s * 7, 8, 0, 3.4, 3, 3.4, fu)
        m.bone(f"leg_{n}", "root", (s * 2.4, 14, 0), (-8, 0, 0)); m.b(f"leg_{n}", s * 2.4, 7, 0, 3.8, 7.4, 4.2, fu); m.bone(f"shin_{n}", f"leg_{n}", (s * 2.4, 7.4, 0), (24, 0, 0)); m.b(f"shin_{n}", s * 2.4, 2.4, 0, 2.6, 5.4, 2.6, wr); m.bone(f"foot_{n}", f"shin_{n}", (s * 2.4, 2.8, 0), (-16, 0, 0)); m.b(f"foot_{n}", s * 2.4, -.6, -1, 3.2, 3.4, 5.4, fu); 
    m.bone("spear", "fore_r", (-7, 9.4, 0), (72, 0, 0)); m.b("spear", -7, -9, 0, 1.2, 34, 1.2, Mat("bark", "bark")); m.b("spear", -7, 24, 0, 2.4, 2, 2.4, gd); m.b("spear", -7, 25.4, -1.6, .8, 9, 4, Mat("metal", "gold", lift=.1)); m.b("spear", -7, 32, -3.8, .8, 4, 3, Mat("metal", "gold", lift=.15)); m.b("spear", -7, 26.4, -1.6, 1.1, 5, 1.2, Mat("glow", "teal", "cyan"))
    m.bone("tail", "body", (0, 14, 2), (44, 0, 0)); m.b("tail", 0, 6, 2.4, 1.8, 9, 1.8, fu); m.bone("tail2", "tail", (0, 6.6, 2.4), (-16, 0, 0)); m.b("tail2", 0, .4, 2.4, 2.4, 6.6, 2.4, fu)
    m.roles = dict(body="body", head="head", neck="neck", jaw="jaw", legs=biped_legs(34, 46, .72, ft="foot"), arms=[["arm_r", "fore_r"], ["arm_l", "fore_l"]], armAmp=22, bob=1, lean=6, breathe=["chest"], chains=[dict(b=["tail", "tail2"], ax=2, amp=9, f=1.8, lag=.8)], springs=[["lcf", 50, 5, 1.3], ["lcb", 50, 5, 1.3], ["ear_r", 140, 7, 1], ["ear_l", 140, 7, 1], ["nem_r", 80, 5, 1], ["nem_l", 80, 5, 1], ["tail", 50, 5, .8]])
    m.clip("thrust", 1.0, [.46], {"arm_r.rx": "0:0 .3:44 .46:-86i .58:-80 1:0", "fore_r.rx": "0:0 .3:-66 .46:10i 1:0", "spear.rx": "0:0 .3:22 .46:72i .6:70 1:0", "chest.ry": "0:0 .3:34 .46:-34i .6:-30 1:0", "body.rx": "0:0 .3:-6 .46:18i 1:0", "root.tz": "0:0 .3:3 .46:-6i 1:0", "leg_l.rx": "0:0 .3:10 .46:-34i 1:0", "leg_r.rx": "0:0 .46:26i 1:0", "arm_l.rx": "0:0 .3:-50 .46:36i 1:0"})
    m.clip("whirl", 1.7, [.55, .8, 1.05], {"root.ry": "0:0 .38:46 .5:20 1.12:-1080l 1.3:-1110o 1.7:-1080", "arm_r.rz": "0:0 .38:60 .5:84 1.1:84 1.7:0", "arm_l.rz": "0:0 .38:-60 .5:-80 1.1:-80 1.7:0", "arm_r.rx": "0:0 .4:0 1.7:0", "spear.rx": "0:0 .45:0 1.1:0 1.7:0", "body.rx": "0:0 .4:10 1.1:12 1.7:0", "root.ty": "0:0 .4:-2 .6:1 1.1:-1 1.7:0"})
    m.clip("curse", 1.4, [.75], {"arm_l.rx": "0:0 .45:-150 .75:-80i 1:-76 1.4:0", "arm_r.rx": "0:0 .45:-30 1.4:0", "head.rx": "0:0 .45:-28 .75:12i 1.4:0", "jaw.rx": "0:0 .5:36 1:30 1.4:0", "chest.rx": "0:0 .45:-14 .75:12i 1.4:0"})
    death_fall(m, legs=["leg_r", "leg_l"], arms=["arm_r", "arm_l"], head="head", len_=1.6)
    m.save()


@creature
def bombscarab():
    m = M("bombscarab", (1.2, 1.1), walk=1.2)
    sh = Mat("metal", "beetle"); dk = Mat("chitin", "chitin", band=4); gl = Mat("glow", "green", "lime")
    m.bone("body", "root", (0, 7, 0)); m.b("body", 0, 4, 1, 12, 6, 13, dk); m.b("body", 0, 9, 3, 8, 3, 8, gl)
    m.b("body", 0, 5, -6.6, 13, 7, 4, sh); m.bone("head", "body", (0, 7.4, -8.4)); m.b("head", 0, 5, -10.4, 8, 5, 4.4, sh.but(lift=.05)); m.b("head", 0, 9, -12, 9, 1.6, 2, Mat("metal", "gold"))
    for k, a in enumerate((-40, -14, 14, 40)): m.r("head", 0, 8.6, -12, 1.6, 1.4, 4, Mat("metal", "gold"), (-14, a, 0), piv=(0, 9, -10))
    m.bone("gland", "body", (0, 8, 8), (-10, 0, 0)); m.b("gland", 0, 5, 10.4, 8, 6, 6, gl)
    for s, n in SIDES:
        m.b("head", s * 3.2, 8, -12.2, 1.8, 1.8, 1.8, Mat("glow", "ember", "red")); m.r("head", s * 2, 4, -13, 1.4, 1.6, 4.4, dk, (0, s * -20, 0), piv=(s * 2, 5, -12), name=f"mand_{n}")
        m.bone(f"ely_{n}", "body", (s * 1, 12.6, -4.6), (0, 0, 0)); m.b(f"ely_{n}", s * 3.6, 6.4, 3.4, 7, 7, 15, sh.but(lift=.08)); m.bone(f"w1_{n}", "body", (s * 2, 11, -3), (0, s * -8, 0)); m.b(f"w1_{n}", s * 9, 11, 3, 14, 0, 11, plane(p_membrane, "gold", "amber"))
        for k, (z, yaw) in enumerate(((-4, -36), (1, 0), (5, 34))):
            q = f"{n}{k}"; m.bone(f"hip_{q}", "body", (s * 5.4, 6, z), (0, s * yaw, 0)); m.r(f"hip_{q}", s * 5.4, 5.2, z, 2, 6, 2, dk, (0, 0, s * 66), name=f"th_{q}"); m.bone(f"tib_{q}", f"th_{q}", (s * 5.4, 10.6, z), (0, 0, s * 80)); m.b(f"tib_{q}", s * 5.4, 10.2, z, 1.4, 7.6, 1.4, dk)
    m.roles = dict(body="body", head="head", legs=crawl(3, 24, 20, 1.25), bob=.6, lean=0, breathe=["gland"], wings=[dict(b=["w1_r"], side=-1, amp=50, f=34, fold=62), dict(b=["w1_l"], side=1, amp=50, f=34, fold=62)], springs=[["gland", 80, 5, .8]], chains=[dict(b=["mand_r"], amp=12, f=4), dict(b=["mand_l"], amp=-12, f=4)])
    op = {"ely_r.rz": "0:0 .2:46 .9:44 1.2:0", "ely_l.rz": "0:0 .2:-46 .9:-44 1.2:0", "ely_r.ry": "0:0 .2:-24 .9:-24 1.2:0", "ely_l.ry": "0:0 .2:24 .9:24 1.2:0"}
    m.clip("bombard", 1.2, [.6, .7, .8], {**op, "body.rx": "0:0 .4:30 .6:36 .64:28 .7:36 .74:28 .8:36 1.2:0", "root.ry": "0:0 .4:180 .9:180 1.2:360", "gland.sx,gland.sy,gland.sz": "0:0 .5:.4 .6:-.2i .66:.3 .7:-.2 .76:.3 .8:-.2 1.2:0", "root.ty": "0:0 .4:2 1.2:0"})
    m.clip("ram", 1.0, [.5], {**{k: v.replace(".9", ".7").replace("1.2", "1.0") for k, v in op.items()}, "body.rx": "0:0 .32:-18 .5:16i 1:0", "head.rx": "0:0 .32:26 .5:-34i 1:0", "root.tz": "0:0 .32:4 .5:-7i 1:0"})
    m.clip("death", 1.4, [], j({"root.rz": "0:0 .3:12 .8:172i .95:186o 1.1:180", "root.ty": "0:0 .4:9 .85:11i 1:10", "ely_r.rz": "0:0 .4:40 1:20", "ely_l.rz": "0:0 .4:-40 1:-20"}, {f"hip_{n}{k}.rz": f"0:0 .5:{s*20} .9:{-s*10} 1.3:{-s*48}" for s, n in SIDES for k in range(3)}))
    m.save()


@creature
def dustdjinn():
    m = M("dustdjinn", (1.1, 2.5), walk=.7)
    sk = Mat("hide", "sunred", lift=.05); gd = Mat("metal", "gold"); cl = Mat("cloth", "violet", lift=.06); du = Mat("sand", "sand")
    m.bone("body", "root", (0, 18, 0)); m.bone("chest", "body", (0, 20, 0)); m.b("chest", 0, 18, 0, 8, 5, 5, sk); m.b("chest", 0, 22, 0, 13, 8, 7, sk); m.b("chest", 0, 28, 0, 14, 2, 8, gd); m.b("chest", 0, 24, -3.8, 3, 3, 1, Mat("glow", "gold", "amber"))
    pr = "body"
    for i, (y, w) in enumerate(((18, 10), (14, 12.6), (10, 10), (6, 7), (2.6, 4))):
        q = f"wd{i}"; m.bone(q, pr, (0, y, 0)); m.bone(f"ws{i}", q, (0, y, 0)); m.b(f"ws{i}", 0, y - 3.6, 0, w, 3.6, w, du.but(lift=.05 * (i % 2))); m.r(f"ws{i}", 0, y - 3, 0, w + 6, 0, w + 6, plane(lambda nx, ny, xx, yy, W, H, r: ((abs(np.hypot(nx - .5, ny - .5) - .42) < .07) & (np.sin(np.arctan2(ny - .5, nx - .5) * 2) > -.4), .7 + nx * .2, None), "sand"), (6, 45 * i, 4)); pr = q
    m.b("body", 0, 17, 0, 10, 2.6, 7, cl)
    m.bone("head", "chest", (0, 30, 0)); m.b("head", 0, 30, 0, 7, 7.4, 7, sk.but(lift=.05)); m.b("head", 0, 35.6, 0, 8.4, 4, 8.4, cl); m.b("head", 0, 39, .6, 6, 3, 6, cl.but(lift=.08)); m.b("head", 0, 36.4, -4.4, 2.4, 2.6, 1, Mat("glow", "teal", "cyan")); m.r("head", 0, 38, -4.4, 3, 7, 0, plane(p_feather, "teal"), (-10, 0, 0), name="plume"); m.r("head", 0, 24, -3, 4, 7, 2, Mat("fur", "basalt"), (-6, 0, 0), piv=(0, 31, -3), name="beard")
    for s, n in SIDES:
        m.b("head", s * 1.8, 33, -3.7, 1.8, 1.2, .5, Mat("glow", "gold", "amber")); m.b("head", s * 3.9, 31.4, 0, 1, 2.4, 1.6, gd)
        m.bone(f"arm_{n}", "chest", (s * 7.6, 28, 0), (0, 0, s * -14)); m.b(f"arm_{n}", s * 8.8, 20, 0, 4.4, 9, 4.6, sk); m.b(f"arm_{n}", s * 8.8, 26.4, 0, 6, 3, 6, gd); m.bone(f"fore_{n}", f"arm_{n}", (s * 8.8, 20.6, 0), (-50, 0, 0)); m.b(f"fore_{n}", s * 8.8, 13, 0, 5, 8, 5, sk.but(lift=.06)); m.b(f"fore_{n}", s * 8.8, 15, 0, 5.8, 3, 5.8, gd); m.b(f"fore_{n}", s * 8.8, 10.4, 0, 4.4, 3.6, 4.4, sk)
        m.r("chest", s * 4, 12, 3.6, 3, 16, 0, plane(p_fringe, "violet"), (24, 0, s * 8), piv=(s * 4, 28, 3.6), name=f"sash_{n}")
    m.roles = dict(body="body", head="head", float=1.6, lean=5, arms=[["arm_r", "fore_r"], ["arm_l", "fore_l"]], armAmp=8, breathe=["chest"], chains=[dict(b=[f"wd{i}" for i in range(5)], ax=2, amp=6, f=2.6, lag=1.1, walk=1), dict(b=[f"wd{i}" for i in range(5)], ax=0, amp=5, f=2.1, lag=1.0)], spins=[[f"ws{i}", 1, 260 + 70 * i] for i in range(5)],
                   springs=[["plume", 70, 4, 1.4], ["beard", 90, 6, 1], ["sash_r", 40, 4, 1.4], ["sash_l", 40, 4, 1.4]] + [[f"wd{i}", 45, 5, .5] for i in range(5)])
    m.clip("vortex", 2.2, [.6], {"arm_r.rz": "0:0 .5:110b 1.8:104 2.2:0", "arm_l.rz": "0:0 .5:-110b 1.8:-104 2.2:0", "arm_r.rx,arm_l.rx": "0:0 .5:-30 1.8:-26 2.2:0", "head.rx": "0:0 .5:-26 1.8:-22 2.2:0", "chest.rx": "0:0 .5:-12 1.8:-10 2.2:0", **{f"wd{i}.sx,wd{i}.sz": "0:0 .5:.22 1.1:.12 1.5:.24 2.2:0" for i in range(3)}, "chest.ry": "0:0 .6:14 .9:-14 1.2:14 1.5:-14 2.2:0"})
    m.clip("fist", 1.1, [.5], {"arm_r.rx": "0:0 .32:60 .5:-104i .64:-92 1.1:0", "fore_r.rx": "0:0 .32:-60 .5:46i 1.1:0", "chest.ry": "0:0 .32:40 .5:-44i .64:-38 1.1:0", "body.rx": "0:0 .32:-10 .5:24i 1.1:0", "root.tz": "0:0 .32:4 .5:-9i 1.1:0", "fore_r.sx,fore_r.sy,fore_r.sz": "0:0 .32:.1 .5:.55i .7:.4 1.1:0", "head.ry": "0:0 .32:-24 .5:24 1.1:0"})
    death_spin(m, drop=-14, len_=1.6)
    m.save()


@creature
def needleback():
    m = M("needleback", (1.2, 2.3), walk=.75)
    ca = Mat("bark", "cactus", lift=.05); fl = Mat("leaf", "pink"); nd = Mat("bone", "cream")
    def spikes(b, cx, y0, y1, r, k, ln=3):
        rng = np.random.default_rng(k)
        for i in range(k):
            a = i * 2.4; y = y0 + (y1 - y0) * ((i * .618) % 1); m.r(b, cx + r * math.sin(a), y, r * math.cos(a), .7, .7, ln, nd, (int(rng.integers(-24, 24)), math.degrees(a), 0), piv=(cx + r * .9 * math.sin(a), y + .3, r * .9 * math.cos(a)))
    m.bone("body", "root", (0, 11, 0)); m.b("body", 0, 10, 0, 13, 14, 12, ca); m.b("body", 0, 23, 0, 10, 6, 9, ca.but(lift=.06)); m.b("body", 0, 28.4, 0, 7, 2, 7, fl); m.b("body", 0, 30, 0, 3, 1.6, 3, Mat("glow", "gold", "amber")); spikes("body", 0, 11, 27, 6.4, 14)
    for i in range(6): a = i * 60; m.r("body", 0, 28.8, 0, 4, 6, 0, plane(p_leaf, "pink"), (-52, a, 0), piv=(2.6 * math.sin(math.radians(a)) * -1, 29, -2.6 * math.cos(math.radians(a))), name=f"pl{i}")
    m.b("body", 0, 15, -6.2, 6, 2, .8, Mat("flat", "void"))
    for x in (-2, 0, 2): m.b("body", x, 15, -6.6, .8, 1.4, .6, nd)
    for s, n in SIDES:
        m.b("body", s * 2.8, 19, -6.2, 3, 3, .6, Mat("flat", "void")); m.b("body", s * 2.6, 20, -6.5, 1.4, 1.4, .5, Mat("glow", "gold", "amber"))
        m.bone(f"arm_{n}", "body", (s * 6.4, 20, 0), (0, 0, s * 40)); m.b(f"arm_{n}", s * 7.6, 12, 0, 5, 9, 5, ca); m.bone(f"fore_{n}", f"arm_{n}", (s * 7.6, 13, 0), (-24, 0, s * -52)); m.b(f"fore_{n}", s * 7.6, 1.6, 0, 6, 12, 6, ca.but(lift=.06)); m.b(f"fore_{n}", s * 7.6, .4, 0, 4, 1.6, 4, fl)
        for i in range(6): a = i * 1.05; m.r(f"fore_{n}", s * 7.6 + 2.8 * math.sin(a), 3 + i * 1.6, 2.8 * math.cos(a), .7, .7, 3, nd, (10, math.degrees(a), 0), piv=(s * 7.6 + 2.6 * math.sin(a), 3.3 + i * 1.6, 2.6 * math.cos(a)))
        m.bone(f"leg_{n}", "root", (s * 3.6, 10, 0)); m.b(f"leg_{n}", s * 3.6, 0, 0, 5.4, 11, 5.6, ca.but(lift=-.08)); m.b(f"leg_{n}", s * 3.6, 0, -.6, 6.2, 2.4, 7.4, Mat("sand", "sand"))
    m.roles = dict(body="body", legs=[dict(b=[f"leg_{n}"], ph=0 if s < 0 else .5, amp=34, f=.75) for s, n in SIDES], arms=[["arm_r", "fore_r"], ["arm_l", "fore_l"]], armAmp=26, bob=1.5, lean=2, breathe=["body"], springs=[[f"pl{i}", 90, 5, 1] for i in range(6)])
    m.clip("burst", 1.5, [.7], {"body.sy": "0:0 .5:-.2 .6:-.22 .7:.18i .85:-.04 1:0", "body.sx,body.sz": "0:0 .5:.12 .6:.14 .7:-.06i .85:.03 1:0", "arm_r.rz": "0:0 .5:-60 .7:56i 1:40 1.5:0", "arm_l.rz": "0:0 .5:60 .7:-56i 1:-40 1.5:0", "root.ty": "0:0 .5:-1 .75:3o .95:-.6i 1.1:0", **{f"pl{i}.rx": "0:0 .5:40 .72:-30b 1.5:0" for i in range(6)}})
    m.clip("hug", 1.2, [.56], {"arm_r.ry": "0:0 .36:50 .56:-70i .7:-64 1.2:0", "arm_l.ry": "0:0 .36:-50 .56:70i .7:64 1.2:0", "arm_r.rx,arm_l.rx": "0:0 .36:-60 .56:-80i 1.2:0", "body.rx": "0:0 .36:-16 .56:20i 1.2:0", "root.tz": "0:0 .36:3 .56:-5i 1.2:0"})
    death_fall(m, legs=["leg_r", "leg_l"], arms=["arm_r", "arm_l"], len_=1.6, side=-1)
    m.save()


# ==== Deepvault ==================================================================================================
@creature
def geodetortoise():
    m = M("geodetortoise", (1.9, 1.7), walk=.8)
    st = Mat("stone", "slate"); cr = Mat("crystal", "purple", "violet", gi=.6); sk = Mat("scale", "deep", s=4, lift=.08)
    m.bone("body", "root", (0, 8, 0)); m.b("body", 0, 5, 0, 18, 4, 22, sk.but(lift=-.05))
    m.bone("shell", "body", (0, 9, 0)); m.b("shell", 0, 8, 0, 22, 6, 26, st); m.b("shell", 0, 14, 0, 17, 4, 20, st.but(lift=.06)); m.b("shell", 0, 17.6, 0, 11, 2.4, 13, cr)
    for x, z, w, h, rx, rz in ((0, 0, 5, 12, 0, 4), (-5, 4, 4, 9, -14, 22), (5, 3, 4, 10, -12, -22), (-4, -6, 4, 8, 20, 16), (4, -6, 3.4, 7, 22, -18), (0, 8, 4, 8, -30, 0), (-9, -1, 3, 6, 0, 46), (9, 0, 3, 6, 0, -46)): m.r("shell", x, 16 - abs(x) * .3, z, w, h, w, cr, (rx, 12 * x, rz))
    m.bone("neck", "body", (0, 8.4, -10), (-6, 0, 0)); m.b("neck", 0, 5.6, -13, 6, 6, 8, sk)
    m.bone("head", "neck", (0, 9, -16)); m.b("head", 0, 6, -19.4, 8, 7, 8, sk.but(lift=.06)); m.b("head", 0, 6.4, -24, 5, 3.4, 3, Mat("stone", "slate", lift=.1)); m.r("head", 0, 12.4, -19, 3, 5, 3, cr, (-14, 45, 0))
    m.bone("jaw", "head", (0, 7, -18)); m.b("jaw", 0, 4.4, -20.4, 6, 2.4, 8, sk)
    for s, n in SIDES:
        m.b("head", s * 3.9, 9.4, -21.4, 1, 2, 2, Mat("glow", "purple", "violet"))
        for p, z in (("f", -8), ("b", 8)): m.bone(f"{p}leg_{n}", "body", (s * 9, 7, z), (0, 0, s * -10)); m.b(f"{p}leg_{n}", s * 10, -.4, z, 6.6, 9, 7, sk); m.b(f"{p}leg_{n}", s * 10, -.4, z - .6, 7.4, 2.6, 8, st)
    m.bone("tail", "body", (0, 7, 11), (20, 0, 0)); m.b("tail", 0, 5, 14, 4, 3.4, 7, sk); m.r("tail", 0, 5, 18, 3, 4, 3, cr, (60, 45, 0))
    m.roles = dict(body="body", head="head", neck="neck", jaw="jaw", legs=[dict(b=[f"{p}leg_{n}"], ph=ph, amp=26, f=.8) for p, n, ph in (("f", "r", 0), ("f", "l", .5), ("b", "l", .08), ("b", "r", .58))], bob=.9, lean=0, breathe=["neck"], chains=[dict(b=["tail"], amp=14, f=1.5)], springs=[["tail", 50, 5, 1]])
    hide = {"neck.tz": "0:0 .3:9 1.9:9 2.4:0", "neck.sx,neck.sy": "0:0 .3:-.5 1.9:-.5 2.4:0", "tail.sx,tail.sy,tail.sz": "0:0 .3:-.7 1.9:-.7 2.4:0", **{f"{p}leg_{n}.sy": "0:0 .3:-.75 1.9:-.75 2.4:0" for p in "fb" for n in "rl"}, "body.ty": "0:0 .3:-4.6 1.9:-4.6 2.4:0"}
    m.clip("spin", 2.4, [.55, .9, 1.25, 1.6], {**hide, "root.ry": "0:0 .35:-40 .5:0i 1.7:1440l 2.1:1470o 2.4:1440", "root.rz": "0:0 .5:0 .8:5 1.1:-5 1.4:5 1.7:0"})
    m.clip("bite", .95, [.44], {"neck.rx": "0:0 .28:18 .44:-10i .95:0", "neck.tz": "0:0 .28:4 .44:-6i .6:-4 .95:0", "head.rx": "0:0 .28:-16 .44:10i .95:0", "jaw.rx": "0:0 .3:46 .45:0i .95:0", "body.rx": "0:0 .28:-4 .44:5i .95:0"})
    m.clip("crystals", 1.6, [.8], {"body.rx": "0:0 .5:-16 .65:-18 .8:6i 1:0", "fleg_r.rx,fleg_l.rx": "0:0 .5:-34 .8:4i 1:0", "root.ty": "0:0 .5:2.4 .8:-1i 1:0", "shell.sx,shell.sy,shell.sz": "0:0 .6:.05 .82:.12i 1:-.03 1.2:0", "head.rx": "0:0 .5:-20 .8:24i 1.6:0"})
    death_sink(m, legs=["fleg_r", "fleg_l", "bleg_r", "bleg_l"], h=5, out=62, head="neck")
    m.save()


@creature
def lanternangler():
    m = M("lanternangler", (1.4, 1.5), walk=.8)
    sk = Mat("hide", "deep", lift=.08); fn = plane(p_fin, "teal", "cyan"); th = Mat("bone", "bone")
    m.bone("body", "root", (0, 12, 2)); m.b("body", 0, 6, 1, 14, 13, 13, sk); m.b("body", 0, 8, 9, 10, 10, 6, sk.but(lift=-.04)); m.b("body", 0, 18.4, 1, 6, 2, 11, Mat("chitin", "teal", band=3))
    m.bone("t0", "body", (0, 13, 11)); m.b("t0", 0, 10.4, 14, 6, 6, 7, sk); m.bone("t1", "t0", (0, 13, 17)); m.b("t1", 0, 11.6, 19, 3, 3.6, 5, sk); m.b("t1", 0, 6.4, 24, 0, 14, 9, plane(lambda nx, ny, xx, yy, w, h, r: ((abs(ny - .5) < .18 + nx * .34) & (abs(ny - .5) > nx * .16 - .06), .5 + nx * .2 - (np.floor(yy) % 3 == 0) * .15, nx * .6), "teal", "cyan"))
    m.bone("head", "body", (0, 13, -3)); m.b("head", 0, 11, -7, 15, 8, 9, sk.but(lift=.04)); 
    m.bone("jaw", "head", (0, 11.4, -2)); m.b("jaw", 0, 5, -8, 16, 6, 12, sk.but(lift=.1)); m.b("jaw", 0, 10, -7.4, 12, 1.4, 9, Mat("flesh", "red"))
    for i, x in enumerate((-6.4, -3.8, -1.2, 1.4, 4, 6.6)): m.r("jaw", x, 10.4, -13.4, 1.2, 4 + (i % 2) * 2.6, 1.2, th, (-8, 0, (i % 3 - 1) * 6)); m.b("head", x * .9 + .8, 11 - 2.6 - (i % 2), -11, 1, 3.4 + (i % 2), 1, th)
    for s, n in SIDES: m.b("head", s * 6.4, 14, -9.6, 3, 3.4, 3.4, Mat("glow", "teal", "cyan")); m.bone(f"fin_{n}", "body", (s * 7, 11, 2), (0, s * 30, s * -20)); m.b(f"fin_{n}", s * 11.6, 11, 4, 9, 0, 9, fn)
    m.r("body", 0, 19.6, 3, 0, 8, 11, plane(p_fin, "teal", "cyan"), (-10, 0, 0), name="dorsal")
    m.bone("l0", "head", (0, 18.6, -6), (34, 0, 0)); m.b("l0", 0, 18, -6, 1, 8, 1, sk.but(lift=.2)); m.bone("l1", "l0", (0, 25.6, -6), (44, 0, 0)); m.b("l1", 0, 25.2, -6, .9, 7, .9, sk.but(lift=.2)); m.bone("l2", "l1", (0, 31.6, -6), (50, 0, 0)); m.b("l2", 0, 31.4, -6, .8, 4, .8, sk.but(lift=.2)); m.b("l2", 0, 34.6, -6, 4, 4.4, 4, Mat("glow", "gold", "amber"))
    m.roles = dict(body="body", head="head", jaw="jaw", float=2, lean=3, breathe=["body"], chains=[dict(b=["t0", "t1"], amp=15, f=3.4, lag=.8, walk=1.4), dict(b=["fin_r"], ax=2, amp=16, f=3), dict(b=["fin_l"], ax=2, amp=-16, f=3), dict(b=["l0", "l1", "l2"], ax=0, amp=5, f=1.6, lag=.8), dict(b=["l0", "l1", "l2"], ax=2, amp=6, f=1.1, lag=.6)], springs=[["l0", 50, 4, .7], ["l1", 45, 4, .8], ["l2", 40, 3.6, .9], ["dorsal", 90, 6, .7], ["t0", 60, 6, .5]])
    m.clip("chomp", 1.15, [.56], {"jaw.rx": "0:0 .4:64 .5:66 .57:-6i .68:4 1.15:0", "head.rx": "0:0 .4:-34 .57:12i 1.15:0", "body.rx": "0:0 .4:-14 .57:12i 1.15:0", "root.tz": "0:0 .4:7 .57:-9i .7:-7 1.15:0", "t0.ry": "0:0 .4:34 .57:-34i 1.15:0"})
    m.clip("lure", 1.8, [.7], {"l0.rx": "0:0 .4:-24 .7:14i .9:-8 1.2:10 1.8:0", "l2.sx,l2.sy,l2.sz": "0:0 .4:-.4 .7:.9b 1.3:.7 1.8:0", "jaw.rx": "0:0 .5:20 1.3:26 1.8:0", "body.rz": "0:0 .5:10 1:-10 1.8:0"})
    death_spin(m, drop=-8, len_=1.6)
    m.save()


@creature
def screech():
    m = M("screech", (1.2, 1.9), walk=1)
    fu = Mat("fur", "fur_brown", lift=-.06); sk = Mat("flesh", "chitin", lift=.1); 
    m.bone("body", "root", (0, 12, 2), (22, 0, 0)); m.b("body", 0, 9, 3, 7, 6, 7, fu); m.bone("chest", "body", (0, 15, 1)); m.b("chest", 0, 13.6, 0, 11, 9, 8, fu.but(lift=.03)); m.b("chest", 0, 20, -.4, 12, 4, 9, Mat("fur", "cream", lift=-.08))
    m.bone("head", "chest", (0, 23, -2), (-22, 0, 0)); m.b("head", 0, 21, -4.6, 8, 7.4, 7, fu.but(lift=.06)); m.b("head", 0, 22.4, -8.6, 4.4, 3.4, 2, sk); m.b("head", 0, 25, -9, 2.4, 3, 1, sk.but(lift=.1))
    m.bone("jaw", "head", (0, 22.6, -5)); m.b("jaw", 0, 20, -7, 5, 2.4, 5, fu)
    for s, n in SIDES:
        m.b("head", s * 2.6, 25.4, -8.2, 1.3, 1.3, .5, Mat("glow", "ember", "red")); m.b("head", s * 1.4, 21.4, -9, .8, 1.8, .8, Mat("bone", "bone")); m.b("jaw", s * 1.4, 21.8, -9, .8, 1.6, .8, Mat("bone", "bone"))
        m.r("head", s * 3.6, 27, -3.4, 7, 13, 1, fu, (4, s * -14, s * 26), name=f"ear_{n}"); m.b(f"ear_{n}", s * 3.6, 28, -4.1, 5, 10.6, .5, sk)
        m.bone(f"arm_{n}", "chest", (s * 5, 20, 0), (-6, 0, s * -34)); m.b(f"arm_{n}", s * 5.6, 10, 0, 2.6, 11, 2.6, fu); m.b(f"arm_{n}", s * 5.6, 9, 5.4, 0, 12, 9, plane(p_membrane, "chitin"))
        m.bone(f"fore_{n}", f"arm_{n}", (s * 5.6, 10.4, 0), (10, 0, s * 38)); m.b(f"fore_{n}", s * 5.6, -4, 0, 2, 15, 2, fu); m.b(f"fore_{n}", s * 5.6, -4.4, -1.2, 3, 2, 4, sk); m.r(f"fore_{n}", s * 5.6, 9, 3, 0, 4, 14, plane(p_membrane, "chitin"), (52, 0, 0), piv=(s * 5.6, 10, 1), name=f"fold_{n}")
        m.bone(f"leg_{n}", "root", (s * 3, 10, 4), (-20, 0, 0)); m.b(f"leg_{n}", s * 3, 4, 4, 3.4, 7, 4, fu); m.bone(f"shin_{n}", f"leg_{n}", (s * 3, 4.6, 4), (30, 0, 0)); m.b(f"shin_{n}", s * 3, -.4, 4, 2, 5.6, 2, sk); m.b(f"shin_{n}", s * 3, -.6, 2.6, 3, 1.4, 5, sk)
    m.roles = dict(body="body", head="head", jaw="jaw", legs=biped_legs(30, 34, .8), arms=[["arm_r", "fore_r"], ["arm_l", "fore_l"]], armAmp=30, bob=1.4, lean=4, breathe=["chest"], springs=[["ear_r", 90, 5, 1.3], ["ear_l", 90, 5, 1.3], ["fold_r", 70, 5, 1], ["fold_l", 70, 5, 1]])
    m.clip("scream", 1.7, [.7, .9, 1.1], {"head.rx": "0:0 .45:26 .66:-20i 1.2:-16 1.7:0", "jaw.rx": "0:0 .45:0 .66:56i 1.2:50 1.7:0", "chest.rx": "0:0 .45:-18 .66:14i 1.2:10 1.7:0", "chest.sx,chest.sz": "0:0 .45:.16 .7:-.05i 1.7:0", "ear_r.rz": "0:0 .45:-30 .66:24i 1.7:0", "ear_l.rz": "0:0 .45:30 .66:-24i 1.7:0", "arm_r.rz": "0:0 .45:10 .66:46i 1.2:40 1.7:0", "arm_l.rz": "0:0 .45:-10 .66:-46i 1.2:-40 1.7:0", "head.rz": "0:0 .7:3 .78:-3 .86:3 .94:-3 1.02:3 1.1:-3 1.7:0"})
    m.clip("claw", .95, [.42], {"arm_r.rx": "0:0 .28:-120 .42:-20i .95:0", "arm_l.rx": "0:0 .32:-120 .47:-20i .95:0", "body.rx": "0:0 .28:-22 .44:20i .95:0", "root.tz": "0:0 .28:2 .42:-5i .95:0", "root.ty": "0:0 .28:2 .42:0i", "jaw.rx": "0:0 .3:30 .95:0"})
    m.clip("leap", 1.2, [.7], {"root.ty": "0:0 .3:-3 .45:0", "body.rx": "0:0 .3:14 .5:-30 .7:28i 1.2:0", "arm_r.rz": "0:0 .3:-10 .5:80o .7:20i 1.2:0", "arm_l.rz": "0:0 .3:10 .5:-80o .7:-20i 1.2:0", "leg_r.rx,leg_l.rx": "0:0 .3:-30 .5:50 .7:-30 1.2:0", "head.rx": "0:0 .5:20 .7:-10 1.2:0"})
    death_fall(m, legs=["leg_r", "leg_l"], arms=["arm_r", "arm_l"], head="head", len_=1.4)
    m.save()


@creature
def ribcrawler():
    m = M("ribcrawler", (1.3, 1.0), walk=1.25)
    bn = Mat("bone", "bone"); dk = Mat("chitin", "chitin", band=5); gl = Mat("glow", "purple", "violet")
    m.bone("body", "root", (0, 6, -8)); m.b("body", 0, 3.4, -8, 9, 5, 8, dk); m.b("body", 0, 8, -8, 10.4, 1.4, 7, bn)
    m.bone("head", "body", (0, 6, -12)); m.b("head", 0, 3.4, -15.4, 8, 6, 7, bn); m.b("head", 0, 3, -19, 5, 3, 2, bn.but(lift=-.06))
    for s, n in SIDES:
        m.b("head", s * 2.2, 6, -18.8, 2.2, 2, .8, gl); m.r("head", s * 2.6, 3, -18.6, 1.4, 1.6, 6, dk, (0, s * -24, 0), piv=(s * 3, 4, -18), name=f"mand_{n}"); m.r("head", s * 2, 9, -15, 1, 10, 1, dk, (58, 0, s * 30), name=f"ant_{n}")
    def legs(b, z, k):
        for s, n in SIDES: q = f"{n}{k}"; m.bone(f"hip_{q}", b, (s * 4, 6, z), (0, 0, 0)); m.r(f"hip_{q}", s * 4, 5.4, z, 1.6, 6, 1.6, bn, (0, 0, s * 66), name=f"th_{q}"); m.bone(f"tib_{q}", f"th_{q}", (s * 4, 10.8, z), (0, 0, s * 78)); m.b(f"tib_{q}", s * 4, 10.4, z, 1.1, 8, 1.1, bn.but(lift=-.12))
    legs("body", -8, 0); pr, z = "body", -4
    for i in range(6):
        q = f"b{i}"; w = 8.6 - i * .6; m.bone(q, pr, (0, 6, z)); m.b(q, 0, 3.8, z + 3, w, 4.4, 6.4, dk); m.b(q, 0, 8, z + 3, w + 1.4, 1.4, 5.4, bn); m.r(q, 0, 9, z + 3, 1.4, 3.4, 1.4, gl if i % 2 == 0 else bn, (-34, 0, 0)); legs(q, z + 3, i + 1); pr, z = q, z + 6.2
    for s, n in SIDES: m.r(pr, s * 1.6, 5, z + 2, 1, 1, 8, dk, (14, s * 24, 0), piv=(s * 1.6, 5.4, z), name=f"cer_{n}")
    B = [f"b{i}" for i in range(6)]
    m.roles = dict(body="body", head="head", legs=[dict(b=[f"hip_{n}{k}"], ph=(-k * .17 + (0 if s < 0 else .5)) % 1, amp=24, knee=17, f=1.5, sprawl=1, side=s) for s, n in SIDES for k in range(7)], bob=.3, lean=0, chains=[dict(b=B, amp=8, f=1.5, lag=.8, walk=1.5, grow=.05), dict(b=["mand_r"], amp=14, f=6), dict(b=["mand_l"], amp=-14, f=6)], breathe=[], springs=[["ant_r", 60, 4, 1.4], ["ant_l", 60, 4, 1.4], ["cer_r", 60, 4, 1.2], ["cer_l", 60, 4, 1.2]] + [[b, 50, 6, .35] for b in B])
    m.clip("bite", .8, [.36], {"head.rx": "0:0 .22:-30 .36:16i .8:0", "body.rx": "0:0 .22:-22 .36:10i .8:0", "b0.rx": "0:0 .22:18 .36:-8 .8:0", "mand_r.ry": "0:0 .22:44 .37:-20i .8:0", "mand_l.ry": "0:0 .22:-44 .37:20i .8:0", "root.tz": "0:0 .22:3 .36:-5i .8:0"})
    m.clip("rear", 1.4, [.72, .9], {"body.rx": "0:0 .45:-62 .6:-66 .73:14i .85:6 1.4:0", "b0.rx": "0:0 .45:56 .6:60 .73:-12i .85:-6 1.4:0", "b1.rx": "0:0 .45:6 .73:-2 1.4:0", "root.ty": "0:0 .45:2 .73:0i", "root.tz": "0:0 .45:7 .73:-6i 1.4:0", "head.rx": "0:0 .45:30 .73:0 1.4:0", "mand_r.ry": "0:0 .45:40 .74:-16i .82:30 .9:-16i 1.4:0", "mand_l.ry": "0:0 .45:-40 .74:16i .82:-30 .9:16i 1.4:0"})
    m.clip("death", 1.5, [], j({f"{b}.rx": "0:0 .3:-10 1:16" for b in B[:4]}, {"root.rz": "0:0 .3:-14 .8:172i .95:184o 1.1:178", "root.ty": "0:0 .4:7 .85:8i 1:7", "body.rx": "0:0 .3:-30 1:10"}, {f"{b}.ry": f"0:0 .6:{22*(-1)**i} 1.3:14" for i, b in enumerate(B)}, {f"hip_{n}{k}.rz": f"0:0 .9:0 1.4:{-s*50}" for s, n in SIDES for k in range(7)}))
    m.save()


@creature
def gazer():
    m = M("gazer", (1.2, 1.7), walk=.7)
    fl = Mat("flesh", "violet", lift=.06); st = Mat("stone", "slate"); 
    m.bone("body", "root", (0, 17, 0)); m.b("body", 0, 10.4, 0, 13, 13, 13, fl); m.b("body", 0, 11.4, 0, 15, 11, 11, fl.but(lift=.05)); m.b("body", 0, 23, 1, 10, 2.6, 9, st)
    m.bone("eye", "body", (0, 17, -5)); m.b("eye", 0, 12.4, -7, 9, 9, 3, Mat("flat", "snow", lift=.1)); m.bone("iris", "eye", (0, 17, -8)); m.b("iris", 0, 14.2, -8.8, 5.4, 5.4, 1, Mat("glow", "purple", "violet")); m.b("iris", 0, 14.6, -9.2, 1.6, 4.6, .8, Mat("flat", "void"))
    m.bone("lidt", "body", (0, 19, -5)); m.b("lidt", 0, 20.6, -7.2, 11, 4, 5, fl.but(lift=-.06)); m.bone("lidb", "body", (0, 14, -5)); m.b("lidb", 0, 9.6, -7.2, 11, 3.6, 5, fl.but(lift=-.12))
    for i, (x, z, rx, rz) in enumerate(((0, 0, -6, 0), (-4, -2, 12, 28), (4, -2, 12, -28), (-3, 4, -34, 18), (3, 4, -34, -18))): m.r("body", x, 24, z, 2.4, 8 - (i > 0) * 2, 2.4, Mat("crystal", "purple", "violet", gi=.6), (rx, 0, rz))
    for i in range(7):
        a = i * 2 * math.pi / 7; x, z = 4.2 * math.sin(a), 4.2 * math.cos(a) + .6; pr = "body"
        for k in range(3): q = f"tn{i}_{k}"; w = 2.6 - k * .7; m.bone(q, pr, (x, 11 - k * 4.4, z), ((10 if k == 0 else 0) * math.cos(a), 0, (-10 if k == 0 else 0) * math.sin(a))); m.b(q, x, 11 - (k + 1) * 4.4 - .3, z, w, 5, w, fl.but(lift=-.05 + .05 * k)); pr = q
    lids = lambda a, b: {"lidt.rx": a, "lidb.rx": b}
    m.roles = dict(body="body", head="eye", float=2.4, lean=4, breathe=["body"], chains=[c for i in range(7) for c in (dict(b=[f"tn{i}_{k}" for k in range(3)], ax=0, amp=9, f=1.7, lag=.8, ph=i * .9), dict(b=[f"tn{i}_{k}" for k in range(3)], ax=2, amp=8, f=1.4, lag=.8, ph=i * 1.7))], springs=[[f"tn{i}_{k}", 45, 4, .6] for i in range(7) for k in range(3)])
    m.clip("beam", 2.6, [1.0], {"lidt.rx": "0:0 .5:26 .8:30 1:-24i 2.2:-20 2.6:0", "lidb.rx": "0:0 .5:-26 .8:-30 1:24i 2.2:20 2.6:0", "iris.sx,iris.sy": "0:0 .5:-.4 .8:-.5 1:.35i 2.2:.3 2.6:0", "root.tz": "0:0 .8:3 1.05:5o 2.2:3 2.6:0", "body.rx": "0:0 .8:-8 1:4i 2.6:0", **{f"tn{i}_0.rx": f"0:0 .8:{-24*math.cos(i*.9):.1f} 1.1:{34*math.cos(i*.9):.1f} 2.6:0" for i in range(7)}})
    m.clip("lash", 1.1, [.5], {"root.ry": "0:0 .3:-50 .5:220i 1.1:360", **{f"tn{i}_{k}.rx": f"0:0 .3:{-10*math.cos(i*.9):.1f} .5:{-46*math.cos(i*.9):.1f}i 1.1:0" for i in range(7) for k in range(2)}, **{f"tn{i}_{k}.rz": f"0:0 .3:{10*math.sin(i*.9):.1f} .5:{46*math.sin(i*.9):.1f}i 1.1:0" for i in range(7) for k in range(2)}})
    m.clip("death", 1.4, [], {"lidt.rx": "0:0 .2:-20 .7:30", "lidb.rx": "0:0 .2:20 .7:-30", "root.ty": "0:0 .3:4o 1:-11i 1.12:-9 1.25:-11", "body.rz": "0:0 .4:-14 1:26i", "body.sy": "0:0 .95:0 1.05:-.25 1.2:-.15", **{f"tn{i}_0.rz": f"0:0 1:{60*math.sin(i*.9):.0f}" for i in range(7)}})
    m.save()


@creature
def vaultsentinel():
    m = M("vaultsentinel", (1.6, 2.8), walk=.75)
    st = Mat("stone", "slate", lift=.05); rn = Mat("magma", "slate", "cyan", lift=.05); gd = Mat("metal", "gold", lift=-.08); co = Mat("glow", "cyan", "cyan")
    m.bone("body", "root", (0, 16, 0)); m.b("body", 0, 13, 0, 9, 5, 7, st.but(lift=-.05)); m.b("body", 0, 17.4, 0, 5, 3, 5, co)
    m.bone("chest", "body", (0, 20, 0)); m.b("chest", 0, 20, 0, 20, 13, 12, rn); m.b("chest", 0, 32.4, 0, 14, 3, 10, gd); m.b("chest", 0, 24, -6.4, 6, 6, 1.6, co); m.b("chest", 0, 23, -6.2, 8, 8, .8, gd)
    m.bone("head", "chest", (0, 35.4, -1)); m.b("head", 0, 36, -1, 8, 8, 8, st.but(lift=.08)); m.b("head", 0, 39, -5.2, 6, 1.6, .8, co); m.b("head", 0, 43.4, -1, 3, 4, 9, gd)
    for s, n in SIDES:
        m.bone(f"arm_{n}", "chest", (s * 12.6, 30, 0)); m.b(f"arm_{n}", s * 14, 25, 0, 8, 9, 10, rn); m.b(f"arm_{n}", s * 14, 33, 0, 9, 2.4, 11, gd); m.bone(f"fore_{n}", f"arm_{n}", (s * 14, 23.6, 0), (-12, 0, 0)); m.b(f"fore_{n}", s * 14, 11, 0, 7, 12, 8, st)
        m.b(f"fore_{n}", s * 14, 23, 0, 3, 2, 3, co)
        m.bone(f"leg_{n}", "root", (s * 5, 13, 0)); m.b(f"leg_{n}", s * 5, 7, 0, 6, 6, 7, st); m.bone(f"shin_{n}", f"leg_{n}", (s * 5, 6.6, 0)); m.b(f"shin_{n}", s * 5, 0, -.4, 8, 6.4, 9, rn)
        m.bone(f"orb_{n}", "chest", (s * 8, 38, 6)); m.b(f"orb_{n}", s * 8, 37, 6, 3, 3, 3, co)
    m.bone("shield", "fore_l", (18, 16, 0), (0, 0, 0)); m.b("shield", 19, 6, -2, 2.6, 22, 15, st.but(lift=.1)); m.b("shield", 20.4, 9, -2, .8, 16, 9, gd); m.b("shield", 20.9, 14, -2, .6, 6, 4, co)
    m.bone("hammer", "fore_r", (-14, 12.6, 0), (76, 0, 0)); m.b("hammer", -14, 4, 0, 2.6, 28, 2.6, gd); m.b("hammer", -14, 29, 0, 10, 10, 16, rn); m.b("hammer", -14, 31, 0, 11, 6, 6, gd)
    m.roles = dict(body="body", head="head", legs=biped_legs(28, 34, .56), arms=[["arm_r", "fore_r"], ["arm_l", "fore_l"]], armAmp=16, bob=1.6, lean=2, breathe=[], chains=[dict(b=["orb_r"], ax=4, amp=70, f=1.9), dict(b=["orb_l"], ax=4, amp=70, f=2.3)], springs=[["head", 160, 10, .3]])
    m.clip("hammer", 1.7, [.86], {"arm_r.rx": "0:0 .5:-170 .7:-178 .86:-34i 1:-40 1.7:0", "fore_r.rx": "0:0 .5:-40 .86:0i 1.7:0", "hammer.rx": "0:0 .5:-30 .86:14i 1.7:0", "chest.rx": "0:0 .5:-16 .7:-19 .86:30i 1.05:24 1.7:0", "chest.ry": "0:0 .5:18 .86:-14i 1.7:0", "root.ty": "0:0 .5:2 .86:-3i 1.05:-2 1.7:0", "leg_l.rx": "0:0 .86:-30i 1.7:0", "shin_l.rx": "0:0 .86:26i 1.7:0", "root.tz": "0:0 .5:3 .86:-5i 1.7:0"})
    m.clip("bash", 1.15, [.5], {"arm_l.rx": "0:0 .32:20 .5:-86i .66:-78 1.15:0", "arm_l.ry": "0:0 .32:-40 .5:56i .66:50 1.15:0", "chest.ry": "0:0 .32:-34 .5:34i 1.15:0", "root.tz": "0:0 .32:4 .5:-8i 1.15:0", "body.rx": "0:0 .5:12i 1.15:0"})
    m.clip("guard", 2.2, [.3], {"arm_l.rx": "0:0 .3:-70 1.8:-66 2.2:0", "arm_l.ry": "0:0 .3:60 1.8:58 2.2:0", "body.rx": "0:0 .3:10 1.8:8 2.2:0", "root.ty": "0:0 .3:-2 1.8:-2 2.2:0", "head.rx": "0:0 .3:12 1.8:10 2.2:0"})
    m.clip("death", 1.7, [], {"chest.ty": "0:0 .3:2 .9:-10i 1:-8 1.1:-10", "chest.rx": "0:0 .9:14", "head.ty": "0:0 .4:3 1:-6i", "head.tz": "0:0 .4:0 1.05:-12i", "head.rx": "0:0 1.05:80", "arm_r.ty,arm_l.ty": "0:0 .35:2 .8:-6i", "arm_r.tx": "0:0 .8:-6i", "arm_l.tx": "0:0 .8:6i", "arm_r.rz": "0:0 .9:30i", "arm_l.rz": "0:0 .9:-30i", "body.ty": "0:0 .8:-7i", "leg_r.rz": "0:0 .8:24i", "leg_l.rz": "0:0 .8:-24i"})
    m.save()
