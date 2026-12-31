"""Emberforge (nether), Starfall (end and night sky) and the Mimic."""
from core import *
from wild1 import biped_legs, quad_legs
from wild2 import crawl


@creature
def magmatoad():
    m = M("magmatoad", (1.5, 1.4), walk=1)
    sk = Mat("magma", "basalt", "lava", lift=.06); be = Mat("hide", "ember", lift=-.05); hot = Mat("glow", "lava", "lava")
    m.bone("body", "root", (0, 6, 2), (-14, 0, 0)); m.b("body", 0, 3, 2, 18, 10, 17, sk); m.b("body", 0, 2.4, 0, 15, 4, 14, be)
    for x, y, z, w in ((-5, 12, 3, 4), (4, 12.4, 5, 3.4), (0, 12.4, 0, 3), (-3, 11, 9, 3), (6, 10.6, -1, 3)): m.b("body", x, y, z, w, 2.4, w, hot)
    m.bone("head", "body", (0, 8, -5)); m.b("head", 0, 7, -10, 17, 6, 9, sk.but(lift=.1))
    m.bone("jaw", "head", (0, 7.4, -4)); m.b("jaw", 0, 3.6, -9.6, 16, 4, 10, be); m.bone("sac", "jaw", (0, 4, -9)); m.b("sac", 0, 1, -9.4, 11, 5, 8, Mat("glow", "ember", "lava"))
    m.bone("tongue", "jaw", (0, 7, -6)); m.b("tongue", 0, 6.8, -10, 4, 1.4, 8, Mat("flesh", "red", lift=.1)); m.b("tongue", 0, 6.4, -14.6, 5.4, 2.4, 3, Mat("flesh", "red", lift=.18))
    for s, n in SIDES:
        m.b("head", s * 5.6, 12, -8.6, 5, 4.6, 5, sk.but(lift=.14)); m.b("head", s * 6.2, 13, -10.6, 3.4, 2.8, 2, Mat("glow", "gold", "gold")); m.b("head", s * 6.2, 13.2, -11.8, 1, 2.6, .5, Mat("flat", "void"))
        m.bone(f"arm_{n}", "body", (s * 8, 7, -4), (14, 0, s * -10)); m.b(f"arm_{n}", s * 9, 0, -4, 4.6, 8, 5, sk); m.b(f"arm_{n}", s * 9.4, -1.4, -6, 7, 1.8, 7, be)
        m.bone(f"th_{n}", "body", (s * 8, 7, 8), (30, 0, s * -8)); m.b(f"th_{n}", s * 10, 2, 5, 6, 7, 13, sk); m.bone(f"sh_{n}", f"th_{n}", (s * 10, 3, 0), (-20, 0, 0)); m.b(f"sh_{n}", s * 10.4, -.6, 4.6, 5, 3, 11, sk.but(lift=-.08)); m.b(f"sh_{n}", s * 10.8, -1.8, -1, 8, 1.8, 8, be)
    m.roles = dict(body="body", head="head", jaw="jaw", hop=11, breathe=["sac", "sac", "body"], breath=1.6, springs=[["sac", 60, 5, .7]])
    m.clip("tongue", 1.2, [.56], {"jaw.rx": "0:0 .4:16 .5:46i .8:40 .95:0i 1.2:0", "head.rx": "0:0 .4:14 .52:-24i .9:-14 1.2:0", "tongue.tz": "0:0 .46:2 .56:-10i .7:-8 .86:0i 1.2:0", "tongue.sz": "0:0 .46:0 .56:3.6i .66:3.3 .86:0i 1.2:0", "body.rx": "0:0 .4:-8 .56:8i 1.2:0", "sac.sx,sac.sy": "0:0 .4:.24 .56:-.1i 1.2:0"})
    m.clip("stomp", 1.5, [.9], {"root.sy": "0:0 .3:-.3 .42:.2o .7:.06 .92:-.32i 1.1:.08 1.3:0", "root.sx,root.sz": "0:0 .3:.16 .42:-.1o .92:.2i 1.1:-.04 1.3:0", "th_r.rx,th_l.rx": "0:0 .3:-14 .46:80o .9:-10i 1.3:0", "arm_r.rx,arm_l.rx": "0:0 .46:-60o .9:20i 1.3:0", "body.rx": "0:0 .46:-20 .8:24 .95:0", "sac.sx,sac.sy,sac.sz": "0:0 .7:.4 1:-.1 1.5:0"})
    m.clip("lavaspit", 1.4, [.72], {"sac.sx,sac.sy,sac.sz": "0:0 .55:.6 .7:.66 .78:-.3i 1.4:0", "head.rx": "0:0 .55:-26 .72:10i 1.4:0", "jaw.rx": "0:0 .6:4 .72:52i 1:30 1.4:0", "body.rx": "0:0 .55:-12 .72:10i 1.4:0"})
    m.clip("death", 1.4, [], {"root.sy": "0:0 .3:.2 .8:-.55i .95:-.42 1.1:-.56", "root.sx,root.sz": "0:0 .3:-.1 .8:.3i 1.1:.28", "jaw.rx": "0:0 .4:40 1:16", "tongue.tz": "0:0 .8:-6", "head.rz": "0:0 .8:14"})
    m.save()


@creature
def cinderknight():
    m = M("cinderknight", (.9, 2.6), walk=.9)
    ar = Mat("metal", "ash", lift=.06); hot = Mat("magma", "basalt", "lava", wide=1); tr = Mat("metal", "gold", lift=-.1); cape = plane(p_fringe, "ember")
    m.bone("body", "root", (0, 15, 0)); m.b("body", 0, 13, 0, 9, 5, 6, hot); m.b("body", 0, 11.6, 0, 11, 3, 7.4, ar); m.bone("chest", "body", (0, 18, 0), (4, 0, 0)); m.b("chest", 0, 17.4, 0, 13, 10, 8, ar.but(lift=.1)); m.b("chest", 0, 19.4, -4.4, 6, 5.4, 1, Mat("glow", "lava", "lava")); m.b("chest", 0, 24.6, -4.2, 11, 2, 1, tr)
    for z, nme, w in ((-3.8, "tf", 6), (3.8, "tb", 9)): m.r("body", 0, 3.4, z, w, 9.4, 0, cape, (0, 0, 0), piv=(0, 12.6, z), name=nme)
    m.bone("cp0", "chest", (0, 26.6, 4.6), (6, 0, 0)); m.b("cp0", 0, 16.6, 4.6, 14, 10.4, .6, Mat("cloth", "red", lift=-.06)); m.bone("cp1", "cp0", (0, 17, 4.6), (4, 0, 0)); m.b("cp1", 0, 5.4, 4.7, 15, 12, 0, cape)
    m.bone("head", "chest", (0, 27.4, 0)); m.b("head", 0, 27.4, 0, 8.4, 8.4, 8.4, ar.but(lift=.1)); m.b("head", 0, 30.4, -4.4, 6.6, 1.7, .7, Mat("glow", "lava", "lava")); m.b("head", 0, 27.6, -4.4, 1.4, 3, .7, Mat("glow", "lava", "lava")); m.b("head", 0, 35, -.4, 2, 2.4, 9.4, tr)
    for k in range(3): m.r("head", 0, 35, -2 + k * 2.6, 6, 8 - k, 0, plane(p_flame, "lava", "lava"), (180 - 22 - k * 16, 90, 0), piv=(0, 36.6, -2 + k * 2.6), name=f"fl{k}")
    for s, n in SIDES:
        m.r("head", s * 4.2, 32, 0, 2.4, 7, 2.4, Mat("bone", "ash"), (-10, 0, s * 44)); 
        m.bone(f"arm_{n}", "chest", (s * 7.4, 25.4, 0), (0, 0, s * -5)); m.b(f"arm_{n}", s * 8.6, 18, 0, 4.4, 8, 4.8, hot); m.b(f"arm_{n}", s * 8.8, 23.4, 0, 7, 5, 8, ar.but(lift=.12)); m.r(f"arm_{n}", s * 10.4, 27, 0, 2, 5, 2, Mat("bone", "ash"), (0, 0, s * 26)); m.bone(f"fore_{n}", f"arm_{n}", (s * 8.6, 18.4, 0), (-18, 0, 0)); m.b(f"fore_{n}", s * 8.6, 11, 0, 5, 7.6, 5.4, ar); m.b(f"fore_{n}", s * 8.6, 9.4, 0, 4, 2.6, 4, hot)
        m.bone(f"leg_{n}", "root", (s * 3, 14, 0)); m.b(f"leg_{n}", s * 3, 7, 0, 5, 7.4, 5.4, hot); m.b(f"leg_{n}", s * 3.2, 9, -.4, 5.6, 4, 6, ar); m.bone(f"shin_{n}", f"leg_{n}", (s * 3, 7.4, 0)); m.b(f"shin_{n}", s * 3, 0, 0, 5.6, 7.6, 6, ar); m.b(f"shin_{n}", s * 3, 0, -2, 6, 2.6, 8, ar.but(lift=-.05))
    m.bone("sword", "fore_r", (-8.6, 10.6, 0), (62, 0, 0)); m.b("sword", -8.6, 5, 0, 1.8, 9, 1.8, Mat("cloth", "red")); m.b("sword", -8.6, 13.4, 0, 2.6, 2.4, 11, tr); m.b("sword", -8.6, 15.6, 0, 1.6, 25, 5.4, hot); m.b("sword", -8.6, 15.6, -3.2, .8, 24, 1.4, Mat("glow", "lava", "lava")); m.b("sword", -8.6, 40, 0, 1.4, 4, 3, hot)
    m.roles = dict(body="body", head="head", legs=biped_legs(32, 40, .68), arms=[["arm_r", "fore_r"], ["arm_l", "fore_l"]], armAmp=20, bob=1.2, lean=5, breathe=["chest"], chains=[dict(b=[f"fl{k}" for k in range(3)], ax=2, amp=12, f=7, lag=1), dict(b=["cp0", "cp1"], ax=0, amp=4, f=1.7, lag=.8, walk=1.4)], springs=[["cp0", 40, 4.5, .9], ["cp1", 36, 4, 1], ["tf", 50, 5, 1.2], ["tb", 50, 5, 1.2]] + [[f"fl{k}", 70, 4, 1.2] for k in range(3)])
    m.clip("combo", 2.2, [.5, .98, 1.56], {"arm_r.rx": "0:0 .32:-120 .5:-46i .7:-60 .84:-56 .98:-60i 1.1:-60 1.36:-172 1.42:-176 1.56:-30i 1.72:-34 2.2:0", "arm_r.ry": "0:0 .32:58 .5:-66i .7:-74 .84:-78 .98:62i 1.1:70 1.36:0 2.2:0", "fore_r.rx": "0:0 .32:-50 .5:0i .8:-40 .98:0i 1.36:-50 1.56:6i 2.2:0", "sword.rx": "0:0 .32:-20 .5:20i .84:20 .98:20 1.36:-30 1.56:22i 1.8:18 2.2:0",
                               "chest.ry": "0:0 .32:40 .5:-42i .7:-46 .84:-48 .98:42i 1.1:44 1.36:0 2.2:0", "chest.rx": "0:0 .32:-4 .5:14i .98:10 1.36:-20 1.42:-22 1.56:34i 1.72:28 2.2:0", "root.tz": "0:0 .32:2 .5:-4i .84:-3 .98:-8i 1.36:-6 1.56:-12i 1.8:-11 2.2:0", "root.ty": "0:0 1.36:2 1.56:-2.4i 2.2:0", "leg_l.rx": "0:0 .5:-26i .84:-10 .98:16 1.36:0 1.56:-36i 2.2:0", "leg_r.rx": "0:0 .5:22 .98:-28i 1.36:0 1.56:30i 2.2:0", "shin_l.rx": "0:0 1.56:30i 2.2:0", "arm_l.rx": "0:0 .32:20 .5:30 .98:-30 1.36:-150 1.56:-20i 2.2:0", "head.ry": "0:0 .32:-24 .5:28 .84:34 .98:-26 1.36:0"})
    m.clip("firewave", 1.6, [.86], {"arm_r.rx": "0:0 .5:-30 .86:-100i 1:-96 1.6:0", "arm_r.ry": "0:0 .5:80 .7:84 .86:-60i 1:-66 1.6:0", "arm_r.rz": "0:0 .5:40 .86:0i 1.6:0", "sword.rx": "0:0 .5:30 .86:30 1.6:0", "chest.ry": "0:0 .5:52 .7:56 .86:-50i 1:-52 1.6:0", "body.rx": "0:0 .5:10 .86:8 1.6:0", "root.ty": "0:0 .5:-2.4 .86:-1 1.6:0", "arm_l.rx": "0:0 .5:-60 .86:40i 1.6:0", "leg_l.rx": "0:0 .5:-24 .86:-30 1.6:0", "leg_r.rx": "0:0 .5:24 .86:26 1.6:0"})
    m.clip("death", 2.0, [], {"root.ty": "0:0 .5:-6i .9:-6 1.5:-9i", "leg_r.rx": "0:0 .5:-80i 1.4:-84", "shin_r.rx": "0:0 .5:86i", "leg_l.rx": "0:0 .5:16i", "shin_l.rx": "0:0 .5:74i", "arm_r.rx": "0:0 .4:-70 .9:-50 1.5:-20i", "chest.rx": "0:0 .2:-14 .55:18i .95:12 1.5:52i 1.6:46", "head.rx": "0:0 .55:24 1:10 1.55:34i", "arm_l.rx": "0:0 .6:-30 1.5:-44i", "sword.rx": "0:0 .5:30 1:40"})
    m.save()


@creature
def ashwing():
    m = M("ashwing", (1.5, 1.6), fly=1, walk=.8)
    bn = Mat("bone", "ash", lift=.12); hot = Mat("magma", "basalt", "lava", wide=1); mem = plane(p_membrane, "ember", "lava")
    m.bone("body", "root", (0, 13, 0)); m.b("body", 0, 9.6, 0, 8, 8, 12, hot); 
    for k in range(4): m.b("body", 0, 9.2, -4.6 + k * 3, 8.8, 8.8, 1.2, bn); m.r("body", 0, 17.4, -4.6 + k * 3, 1.2, 4.4, 1.4, bn, (-30, 0, 0))
    m.bone("n0", "body", (0, 15, -5), (-34, 0, 0)); m.b("n0", 0, 13, -8.4, 4.4, 4.4, 7, bn); m.bone("n1", "n0", (0, 15, -11), (10, 0, 0)); m.b("n1", 0, 13.2, -14, 4, 4, 7, bn)
    m.bone("head", "n1", (0, 15, -17), (24, 0, 0)); m.b("head", 0, 13, -20, 6, 5.4, 7, bn.but(lift=.08)); m.b("head", 0, 13.4, -27, 3.6, 3, 7.4, bn); m.bone("jaw", "head", (0, 13.4, -19)); m.b("jaw", 0, 11.6, -24, 3.4, 1.8, 9, bn.but(lift=-.06)); m.b("jaw", 0, 13, -23, 2.4, .8, 6, Mat("glow", "lava", "lava"))
    for s, n in SIDES:
        m.b("head", s * 2.6, 15.2, -22.4, 1.6, 1.8, 1.8, Mat("glow", "lava", "lava")); m.r("head", s * 2.2, 17, -17.6, 1.8, 8, 1.8, bn, (-64, 0, s * 18))
        m.bone(f"w1_{n}", "body", (s * 4, 16.4, -3), (0, s * 8, 0)); m.b(f"w1_{n}", s * 10.6, 15.6, -3, 14, 1.8, 1.8, bn); m.b(f"w1_{n}", s * 10.6, 16.4, 4.4, 14, 0, 14, mem)
        m.bone(f"w2_{n}", f"w1_{n}", (s * 17.4, 16.4, -3), (0, s * -10, 0)); m.b(f"w2_{n}", s * 25, 15.8, -3, 16, 1.4, 1.4, bn); m.b(f"w2_{n}", s * 25, 16.4, 4, 16, 0, 13, mem); m.r(f"w2_{n}", s * 17.6, 16.6, -4, 1.4, 4, 1.4, bn, (-60, 0, 0))
        m.bone(f"leg_{n}", "body", (s * 3, 10, 4), (40, 0, 0)); m.b(f"leg_{n}", s * 3, 5, 4, 2.4, 6, 2.4, bn); m.b(f"leg_{n}", s * 3, 3.6, 3, 3, 2, 5, hot)
    pr, z = "body", 6
    for i in range(4): q = f"t{i}"; w = 4.4 - i * .8; m.bone(q, pr, (0, 14, z), (-4, 0, 0)); m.b(q, 0, 14 - w / 2, z + 3, w, w, 6.6, bn if i % 2 else hot); pr, z = q, z + 6
    m.b(pr, 0, 14, z + 3, 9, 0, 8, plane(p_leaf, "lava", "lava")); 
    m.roles = dict(body="body", head="head", neck="n0", jaw="jaw", wings=[dict(b=[f"w1_{n}", f"w2_{n}"], side=s, amp=36, f=6.4) for s, n in SIDES], breathe=[], chains=[dict(b=[f"t{i}" for i in range(4)], amp=9, f=2, lag=.8), dict(b=["n0", "n1"], ax=0, amp=4, f=1.8, lag=.9)], springs=[[f"t{i}", 45, 5, .5] for i in range(4)] + [["leg_r", 40, 4, .9], ["leg_l", 40, 4, .9]])
    m.clip("fireball", 1.3, [.66], {"n0.rx": "0:0 .45:-34 .66:22i 1.3:0", "n1.rx": "0:0 .45:-14 .66:14i 1.3:0", "head.rx": "0:0 .45:30 .66:-12i 1.3:0", "jaw.rx": "0:0 .5:16 .66:56i .85:44 1.3:0", "body.rx": "0:0 .45:-16 .68:12i 1.3:0", "root.tz": "0:0 .45:3 .7:5o 1.3:0"})
    m.clip("dive", 1.3, [.7], {"w1_r.rz": "0:0 .3:40 .5:-60 .8:-56 1.3:0", "w1_l.rz": "0:0 .3:-40 .5:60 .8:56 1.3:0", "w1_r.ry": "0:0 .5:-34 .8:-34 1.3:0", "w1_l.ry": "0:0 .5:34 .8:34 1.3:0", "root.rx": "0:0 .3:-26 .5:34i .75:20 1.3:0", "leg_r.rx,leg_l.rx": "0:0 .5:-90 .8:-80 1.3:0", "jaw.rx": "0:0 .6:44 1.3:0"})
    death_spin(m, drop=-12, len_=1.6)
    m.save()


@creature
def slagsnail():
    m = M("slagsnail", (1.4, 1.7), walk=.6)
    ft = Mat("hide", "ember", lift=-.1); sh = Mat("metal", "ash", lift=.02); hot = Mat("magma", "basalt", "lava", wide=1); gl = Mat("glow", "lava", "lava")
    m.bone("body", "root", (0, 0, 4)); m.b("body", 0, 0, 2, 10, 5, 14, ft); m.b("body", 0, 0, 1, 13, 1.6, 18, ft.but(lift=.08)); m.bone("tl", "body", (0, 1, 9)); m.b("tl", 0, 0, 13, 7, 3, 9, ft); m.bone("tl2", "tl", (0, 1, 16)); m.b("tl2", 0, 0, 19, 4, 2, 7, ft)
    m.bone("fr", "body", (0, 2, -4), (0, 0, 0)); m.b("fr", 0, 0, -8, 9, 6, 9, ft); m.bone("head", "fr", (0, 4, -10), (-24, 0, 0)); m.b("head", 0, 2, -13, 8, 7, 7, ft.but(lift=.06)); m.b("head", 0, 3, -16.6, 5, 2, .8, gl)
    for s, n in SIDES: m.r("head", s * 2.4, 8.4, -14, 1.6, 7, 1.6, ft, (14, 0, s * 16), name=f"st_{n}"); m.b(f"st_{n}", s * 2.4, 14.6, -14, 3, 3, 3, gl); m.r("head", s * 1.6, 3, -16, 1, 4, 1, ft, (70, 0, s * 20), piv=(s * 1.6, 3, -16), name=f"fe_{n}")
    m.bone("shell", "body", (0, 5, 4), (-8, 0, 0)); m.b("shell", 0, 4, 5, 13, 13, 14, sh); m.b("shell", 0, 7, 5, 14.6, 8, 9, hot); m.b("shell", 0, 16, 6, 9, 3, 10, sh.but(lift=.06)); m.b("shell", 0, 6.6, 12.2, 8, 7, 1.6, gl)
    for k in range(3): m.b("shell", 0, 6.8 + k * 2.6, 13.2, 9, 1, 1, sh)
    m.bone("ch", "shell", (0, 18, 3), (-24, 0, 0)); m.b("ch", 0, 17, 3, 7, 9, 7, sh.but(lift=.08)); m.b("ch", 0, 25, 3, 8.4, 2, 8.4, Mat("metal", "gold", lift=-.12)); m.b("ch", 0, 26.6, 3, 5, .6, 5, gl)
    for s in (-1, 1): m.b("shell", s * 6.9, 6, 0, 1, 9, 1.6, Mat("metal", "gold", lift=-.1)); m.r("shell", s * 5, 16, 10, 2.4, 7, 2.4, sh, (-14, 0, s * 12))
    m.roles = dict(body="body", head="head", bob=0, breathe=["body"], breath=2.2, chains=[dict(b=["fr"], ax=5, amp=60, f=2.2, walk=1.4), dict(b=["fr", "tl", "tl2"], ax=1, amp=6, f=1.1, lag=.9), dict(b=["body"], ax=8, amp=2.4, f=2.2, walk=1.6)], springs=[["shell", 90, 6, .5], ["ch", 100, 6, .6], ["st_r", 50, 4, 1.5], ["st_l", 50, 4, 1.5], ["fe_r", 60, 4, 1.3], ["fe_l", 60, 4, 1.3]])
    m.clip("mortar", 1.7, [.9], {"shell.sy": "0:0 .4:-.12 .8:-.2 .9:.24i 1.05:-.08 1.25:.04 1.5:0", "shell.sx,shell.sz": "0:0 .8:.12 .9:-.08i 1.1:.03 1.5:0", "ch.ty": "0:0 .8:-3 .9:4i 1.1:-1 1.5:0", "ch.rx": "0:0 .5:20 .9:4 1.7:0", "body.sy": "0:0 .9:-.3i 1.2:0", "st_r.rx,st_l.rx": "0:0 .6:40 .9:-20 1.7:0", "head.rx": "0:0 .6:26 1:-10 1.7:0"})
    m.clip("chomp", 1.0, [.48], {"fr.tz": "0:0 .3:4 .48:-7i .6:-6 1:0", "fr.sz": "0:0 .3:-.2 .48:.4i 1:0", "head.rx": "0:0 .3:-26 .48:26i 1:0", "shell.rx": "0:0 .3:-8 .5:10 1:0"})
    m.clip("death", 1.5, [], {"body.sy": "0:0 .3:.16 .8:-.6i 1.2:-.62", "body.sx": "0:0 .8:.2i", "shell.rz": "0:0 .3:-8 .85:26i .95:22 1.05:26", "fr.sz": "0:0 .7:-.4", "head.rx": "0:0 .7:40", "ch.rz": "0:0 .85:14i 1:20", "st_r.rz": "0:0 .9:-50", "st_l.rz": "0:0 .9:50"})
    m.save()


@creature
def cinderimp():
    m = M("cinderimp", (.6, 1.3), walk=1.3)
    sk = Mat("hide", "red", lift=.03); dk = Mat("hide", "red", lift=-.18); hn = Mat("bone", "cream")
    m.bone("body", "root", (0, 7, 0), (8, 0, 0)); m.b("body", 0, 6, 0, 6, 7, 4.6, sk); m.b("body", 0, 5.4, 0, 7, 3, 5.6, Mat("cloth", "ash"))
    m.bone("head", "body", (0, 13, 0), (-8, 0, 0)); m.b("head", 0, 12.6, -.4, 8.4, 7, 7.4, sk.but(lift=.05)); m.b("head", 0, 13.6, -4.4, 5, 1.6, .7, Mat("glow", "lava", "lava")); m.b("head", 0, 15.4, -4.8, 1.8, 1.6, 1.4, dk)
    for s, n in SIDES:
        m.b("head", s * 2.2, 16, -4.3, 2, 1.8, .6, Mat("glow", "gold", "gold")); m.r("head", s * 2.6, 19, -1, 2, 5, 2, hn, (-10, 0, s * 26), name=f"hn_{n}"); m.r(f"hn_{n}", s * 2.6, 23.4, -1, 1.2, 3, 1.2, hn, (34, 0, s * -20)); m.r("head", s * 4, 15, 0, 5, 3, 0, plane(p_leaf, "red"), (0, s * 24, s * -74), name=f"ear_{n}")
        m.bone(f"arm_{n}", "body", (s * 3.4, 12, 0), (-10, 0, s * -12)); m.b(f"arm_{n}", s * 4.2, 5.4, 0, 2, 7, 2, sk); m.b(f"arm_{n}", s * 4.2, 4.4, -.4, 2.6, 2, 3, dk)
        m.bone(f"leg_{n}", "root", (s * 1.8, 6.6, 0)); m.b(f"leg_{n}", s * 1.8, 0, 0, 2.4, 7, 2.6, dk); m.b(f"leg_{n}", s * 1.8, 0, -1, 2.8, 1.6, 4, Mat("bone", "basalt"))
        m.bone(f"w_{n}", "body", (s * 1.4, 11.6, 2.4), (0, s * 24, s * 10)); m.b(f"w_{n}", s * 7, 7, 2.4, 11, 9, 0, plane(p_membrane, "red", "lava"))
    m.bone("t0", "body", (0, 7, 2.4), (24, 0, 0)); m.b("t0", 0, 6.2, 5, 1.4, 1.4, 5.4, dk); m.bone("t1", "t0", (0, 7, 7.4), (30, 0, 0)); m.b("t1", 0, 6.4, 10, 1.1, 1.1, 5.4, dk); m.b("t1", 0, 6.9, 14, 4, 0, 4, plane(p_leaf, "ember", "lava"))
    m.bone("fork", "arm_r", (-4.2, 5.4, -.4), (76, 0, 0)); m.b("fork", -4.2, -3, -.4, .9, 18, .9, Mat("metal", "steel")); m.b("fork", -4.2, 14.6, -.4, 4.4, 1, 1, Mat("metal", "gold")); 
    for k in (-1.8, 0, 1.8): m.b("fork", -4.2 + k, 15.4, -.4, .8, 4 + (k == 0), .8, Mat("glow", "lava", "lava"))
    m.roles = dict(body="body", head="head", legs=[dict(b=[f"leg_{n}"], ph=0 if s < 0 else .5, amp=46, f=.95) for s, n in SIDES], arms=[["arm_r"], ["arm_l"]], armAmp=30, bob=1.5, lean=8, breathe=["body"], chains=[dict(b=["t0", "t1"], amp=16, f=3, lag=.9), dict(b=["w_r"], ax=1, amp=16, f=9), dict(b=["w_l"], ax=1, amp=-16, f=9)], springs=[["ear_r", 110, 6, 1.4], ["ear_l", 110, 6, 1.4], ["t0", 50, 5, .8], ["t1", 45, 4, .9]])
    m.clip("stab", .8, [.36], {"arm_r.rx": "0:0 .22:54 .36:-80i .46:-74 .8:0", "fork.rx": "0:0 .22:10 .36:14 .8:0", "body.ry": "0:0 .22:34 .36:-34i .8:0", "root.tz": "0:0 .22:2 .36:-5i .8:0", "body.rx": "0:0 .36:12i .8:0", "leg_l.rx": "0:0 .36:-40i .8:0"})
    m.clip("throw", 1.0, [.5], {"arm_l.rx": "0:0 .32:-190 .5:-50i .6:-40 1:0", "body.rx": "0:0 .32:-20 .5:22i 1:0", "body.ry": "0:0 .32:-26 .5:26i 1:0", "head.rx": "0:0 .32:14 .5:-14 1:0", "root.ty": "0:0 .32:1 .42:3o .56:0i"})
    m.clip("blink", .9, [.4], {"root.sx,root.sz": "0:0 .2:.2 .38:-.9i .46:-.9 .6:.2o .8:0", "root.sy": "0:0 .2:-.3 .38:.6i .46:.6 .6:-.2o .8:0", "root.ry": "0:0 .4:360i .9:720o"})
    death_fall(m, legs=["leg_r", "leg_l"], arms=["arm_r", "arm_l"], head="head", len_=1.1)
    m.save()


@creature
def bonfiretotem():
    m = M("bonfiretotem", (1.1, 2.9), walk=.9)
    wd = Mat("bark", "bark", lift=.04); cols = ["terra", "teal", "red"]; gl = Mat("glow", "lava", "lava"); gd = Mat("metal", "gold")
    m.bone("body", "root", (0, 0, 0)); m.b("body", 0, 0, 0, 13, 2, 13, Mat("stone", "basalt")); pr, y = "body", 2
    for i in range(3):
        q = f"h{i}"; w = 13 - i; m.bone(q, pr, (0, y, 0)); m.b(q, 0, y, 0, w, 11, w - 1, wd); m.b(q, 0, y + 8.6, 0, w + 1.2, 1.6, w + .2, Mat("chitin", cols[i], band=3, lift=.05)); f = -(w - 1) / 2 - .3
        for s in (-1, 1): m.b(q, s * 3, y + 5, f, 3.4, 2.6 if i != 1 else 3.6, .8, gl); m.b(q, s * 3, y + 7.6, f - .3, 4.4, 1.2, 1.4, Mat("bark", cols[i]))
        m.b(q, 0, y + 1, f, 8, 3, .8, Mat("flat", "void")); 
        for x in (-3, -1, 1, 3): m.b(q, x, y + (1 if (x + i) % 4 else 2.4), f - .3, 1.2, 1.6, .7, Mat("bone", "bone"))
        m.b(q, 0, y + 3.8, f - 1, 2.4, 3, 2.4, wd.but(lift=.1))
        for s, n in SIDES:
            if i == 0: m.r(q, s * (w / 2), y + 4, 0, 2, 7, 5, wd, (0, 0, s * 60))
            if i == 1: m.bone(f"w_{n}", q, (s * w / 2, y + 7, 0), (0, 0, s * 10)); m.b(f"w_{n}", s * (w / 2 + 6), y + 1, 0, 12, 9, 0, plane(p_feather, "teal"))
            if i == 2: m.r(q, s * 5, y + 10, 0, 2.6, 8, 2.6, Mat("bone", "bone"), (0, 0, s * 34)); 
        pr, y = q, y + 11
    m.b("h2", 0, y - .4, 0, 9, 2, 9, gd)
    for k in range(4): m.r("h2", 0, y + 1, 0, 9, 10, 0, plane(p_flame, "lava", "lava"), (180, 45 * k, 0), piv=(0, y + 1, 0), name=f"fl{k}")
    m.roles = dict(body="body", hop=8, breathe=[], chains=[dict(b=["h0", "h1", "h2"], ax=2, amp=3, f=1.8, lag=.8, walk=1), dict(b=["h1"], ax=1, amp=16, f=.8), dict(b=["h2"], ax=1, amp=-18, f=.7), dict(b=["w_r"], ax=2, amp=16, f=3), dict(b=["w_l"], ax=2, amp=-16, f=3)] + [dict(b=[f"fl{k}"], ax=0, amp=8, f=8 + k) for k in range(4)], springs=[["h1", 90, 6, .5], ["h2", 80, 5, .6]] + [[f"fl{k}", 70, 4, .8] for k in range(4)])
    m.clip("volley", 2.0, [.6, 1.0, 1.4], {"h0.ry": "0:0 .3:-60 .6:0b", "h0.rx": "0:0 .45:-6 .6:8i .8:0", "h1.ry": "0:0 .3:90 .7:70 1:0b", "h1.rx": "0:0 .85:-8 1:10i 1.2:0", "h2.ry": "0:0 .5:-120 1.1:-90 1.4:0b", "h2.rx": "0:0 1.25:-10 1.4:12i 1.6:0", "h0.sy": "0:0 .5:-.12 .62:.1 .8:0", "h1.sy": "0:0 .9:-.12 1.02:.1 1.2:0", "h2.sy": "0:0 1.3:-.12 1.42:.1 1.6:0", "root.ty": "0:0 2:0"})
    m.clip("topple", 1.5, [.7], {"root.rx": "0:0 .4:-16 .5:-18 .7:62i .82:54 .95:60 1.5:0", "h0.rx": "0:0 .5:-6 .72:6 1.5:0", "h1.rx": "0:0 .5:-6 .74:8 1.5:0", "h2.rx": "0:0 .5:-8 .76:14 .9:0 1.5:0", "root.ty": "0:0 .5:1 .7:3 1.5:0"})
    m.clip("death", 1.7, [], {"h2.ty": "0:0 .2:3 .9:-24i 1:-22 1.1:-24", "h2.tx": "0:0 .9:-13", "h2.rz": "0:0 .9:-70i 1.1:-86", "h1.tx": "0:0 .3:0 1:10", "h1.ty": "0:0 .35:2 1:-11i 1.1:-10 1.2:-11", "h1.rz": "0:0 1:80i", "h0.rz": "0:0 .5:-6 1:4", "fl0.sy,fl1.sy,fl2.sy,fl3.sy": "0:0 1:-.9"})
    m.save()


# ==== Starfall ====================================================================================================
@creature
def riftweaver():
    m = M("riftweaver", (1.7, 2.0), walk=1.2)
    vd = Mat("chitin", "void", band=5, lift=.12); gl = Mat("glow", "purple", "violet"); st = Mat("crystal", "star", "white", gi=.6)
    m.bone("body", "root", (0, 18, 0)); m.b("body", 0, 15.6, -1, 8, 5, 8, vd); m.bone("abd", "body", (0, 18, 3), (18, 0, 0)); m.b("abd", 0, 14, 10, 12, 10, 13, vd); m.b("abd", 0, 15, 10, 13, 7, 9, gl); 
    for k in range(4): m.b("abd", 0, 13.6, 5 + k * 3.4, 13.6, 10.8, 1, vd.but(lift=.16))
    m.bone("orb", "abd", (0, 28, 9)); m.b("orb", 0, 26, 9, 4, 4, 4, st)
    m.bone("head", "body", (0, 18, -5)); m.b("head", 0, 15.4, -8, 6.4, 5.4, 6, vd.but(lift=.06))
    for x, y, w in ((-1.8, 18, 1.8), (1.8, 18, 1.8), (-.9, 16.4, 1), (.9, 16.4, 1), (-2.8, 16.6, 1), (2.8, 16.6, 1)): m.b("head", x, y, -11.2, w, w, .6, gl)
    LG = []
    for s, n in SIDES:
        m.r("head", s * 1.6, 11, -10.4, 1.4, 5, 1.4, st, (-14, 0, s * -6), piv=(s * 1.6, 15.6, -10.4), name=f"fg_{n}")
        for k, (z, yaw) in enumerate(((-4, -46), (-1.4, -16), (1, 14), (3, 44))):
            q = f"{n}{k}"; m.bone(f"hip_{q}", "body", (s * 3.4, 18, z), (0, s * yaw, 0)); m.r(f"hip_{q}", s * 3.4, 17.4, z, 1.6, 17, 1.6, vd, (0, 0, s * 40), name=f"th_{q}"); m.bone(f"tib_{q}", f"th_{q}", (s * 3.4, 33.8, z), (0, 0, s * 116)); m.b(f"tib_{q}", s * 3.4, 33.4, z, 1.2, 17, 1.2, vd.but(lift=.18)); m.bone(f"tip_{q}", f"tib_{q}", (s * 3.4, 50, z), (0, 0, s * 16)); m.b(f"tip_{q}", s * 3.4, 49.6, z, .8, 13.6, .8, gl)
    m.roles = dict(body="body", head="head", legs=crawl(4, 18, 18, .95), bob=.7, lean=0, breathe=["abd"], chains=[dict(b=["orb"], ax=4, amp=70, f=2)], spins=[["orb", 1, 90]], springs=[["abd", 50, 5, .7], ["fg_r", 90, 5, 1], ["fg_l", 90, 5, 1]])
    m.clip("fangs", .9, [.42], {"root.tz": "0:0 .28:4 .42:-7i .9:0", "body.rx": "0:0 .28:-16 .42:18i .9:0", "head.rx": "0:0 .28:-20 .42:20i .9:0", "fg_r.rx,fg_l.rx": "0:0 .28:-46 .43:20i .9:0", "abd.rx": "0:0 .28:16 .42:-14 .9:0"})
    m.clip("web", 1.3, [.7], {"abd.rx": "0:0 .5:-84 .7:-104i .8:-96 1.3:0", "body.rx": "0:0 .5:-14 .7:6 1.3:0", "root.ty": "0:0 .5:6 .7:5 1.3:0", "head.rx": "0:0 .5:20 1.3:0", "abd.sx,abd.sy": "0:0 .5:.16 .7:-.1i 1.3:0"})
    m.clip("rift", 1.2, [.5], {"root.sx,root.sz": "0:0 .3:.2 .48:-.94i .56:-.94 .75:.16o 1:0", "root.sy": "0:0 .3:-.3 .48:.4i .56:.4 .75:-.1o 1:0", "root.ry": "0:0 .5:-180i 1.2:-360o"})
    m.clip("death", 1.5, [], j({"root.ty": "0:0 .3:3 .85:-13i .95:-11 1.05:-13", "abd.rx": "0:0 .3:20 1:-10", "root.rz": "0:0 .3:-6 .9:10"}, {f"th_{n}{k}.rz": f"0:0 .4:{s*-6} 1.4:{-s*34}" for s, n in SIDES for k in range(4)}, {f"tib_{n}{k}.rz": f"0:0 .5:0 1.4:{s*36}" for s, n in SIDES for k in range(4)}))
    m.save()


@creature
def starjelly():
    m = M("starjelly", (1.2, 2.0), walk=.7)
    jl = Mat("crystal", "star", "violet", gi=.5); rim = Mat("glow", "purple", "pink"); 
    m.bone("body", "root", (0, 22, 0)); m.b("body", 0, 20, 0, 16, 5, 16, jl); m.b("body", 0, 24.6, 0, 13, 4, 13, jl.but(lift=.08)); m.b("body", 0, 28.2, 0, 7, 2, 7, jl.but(lift=.14)); m.b("body", 0, 19.4, 0, 17, 1.4, 17, rim); m.b("body", 0, 16.4, 0, 7, 4, 7, Mat("glow", "star", "white"))
    for i, (x, z, ry) in enumerate(((0, -8, 0), (0, 8, 0), (-8, 0, 90), (8, 0, 90))): m.r("body", x, 13.4, z, 16, 6, 0, plane(p_fringe, "star"), (0, ry, 0), piv=(x, 19.6, z), name=f"sk{i}")
    ch = []
    for i in range(8):
        a = i * math.pi / 4; x, z = 5.6 * math.sin(a), 5.6 * math.cos(a); pr = "body"; ids = []
        for k in range(4): q = f"tn{i}_{k}"; w = 1.8 - k * .34; m.bone(q, pr, (x, 19.4 - k * 5, z)); m.b(q, x, 19.4 - (k + 1) * 5 - .2, z, w, 5.4, w, rim if k == 3 or (i + k) % 3 == 0 else jl); pr = q; ids.append(q)
        ch += [dict(b=ids, ax=0, amp=9, f=1.9, lag=.9, ph=i * .8), dict(b=ids, ax=2, amp=9, f=1.5, lag=.9, ph=i * 1.4)]
    m.bone("ring", "root", (0, 24, 0), (14, 0, 0))
    for k in range(6): a = k * math.pi / 3; m.r("ring", 15 * math.sin(a), 23, 15 * math.cos(a), 1.8, 1.8, 1.8, Mat("glow", "star", "white"), (45, 45, 0), piv=(15 * math.sin(a), 24, 15 * math.cos(a)))
    m.roles = dict(body="body", float=3, lean=5, breathe=["body", "body", "body"], breath=1.6, chains=ch, spins=[["ring", 1, 40]], springs=[[f"tn{i}_{k}", 40, 4, .7] for i in range(8) for k in range(4)] + [[f"sk{i}", 60, 4, .8] for i in range(4)])
    m.clip("zap", 1.5, [.78], {"body.sy": "0:0 .5:-.3 .68:-.34 .78:.3i .95:-.06 1.2:0", "body.sx,body.sz": "0:0 .5:.2 .68:.22 .78:-.16i .95:.04 1.2:0", "root.ty": "0:0 .6:-3 .8:5o 1.5:0", **{f"tn{i}_{k}.rx": f"0:0 .6:{-16*math.cos(i*.785):.1f} .8:{26*math.cos(i*.785):.1f}i 1.5:0" for i in range(8) for k in range(2)}, **{f"tn{i}_{k}.rz": f"0:0 .6:{16*math.sin(i*.785):.1f} .8:{-26*math.sin(i*.785):.1f}i 1.5:0" for i in range(8) for k in range(2)}, "ring.sx,ring.sz": "0:0 .6:-.4 .8:.7i 1.5:0"})
    m.clip("lift", 1.8, [.8], {"root.ry": "0:0 .8:90 1.8:360", "ring.rx": "0:0 .6:60 1.2:60 1.8:0", "body.sy": "0:0 .4:-.16 .8:.16 1.2:-.12 1.8:0", "root.ty": "0:0 .8:4 1.8:0"})
    death_spin(m, drop=-14, len_=1.6)
    m.save()


@creature
def mimic():
    m = M("mimic", (1.0, 1.2), walk=1)
    wd = Mat("bark", "bark", lift=.08); ir = Mat("metal", "steel"); gd = Mat("metal", "gold"); fl = Mat("flesh", "purple"); th = Mat("bone", "bone")
    m.bone("body", "root", (0, 0, 0)); m.b("body", 0, 0, 0, 14, 9, 14, wd); m.b("body", 0, 8, 0, 12, 1.4, 12, fl)
    for x in (-6.4, 6.4): 
        for z in (-6.4, 6.4): m.b("body", x, 0, z, 2, 9.2, 2, ir)
    m.b("body", 0, 0, 0, 14.4, 1.6, 14.4, ir)
    for i, x in enumerate((-5.4, -2.8, 0, 2.8, 5.4)): m.b("body", x, 8.8, -6.2, 1.4, 2 + (i % 2) * 1.4, 1.2, th)
    for z in (-3, 0.5, 4):
        for s in (-1, 1): m.b("body", s * 6.2, 8.8, z, 1.2, 2.2, 1.2, th)
    m.bone("lid", "body", (0, 9, 7)); m.b("lid", 0, 9.4, 0, 14, 5, 14, wd.but(lift=.05)); m.b("lid", 0, 13.4, 0, 14.4, 1.2, 14.4, ir); m.b("lid", 0, 8.8, 0, 12, .8, 12, fl); m.b("lid", 0, 7.6, -7.6, 3, 4.4, 1.4, gd)
    for i, x in enumerate((-4.2, -1.4, 1.4, 4.2)): m.b("lid", x, 6.6 - (i % 2), -6, 1.3, 3 + (i % 2), 1.2, th)
    m.bone("eye", "lid", (0, 10, -3)); m.b("eye", 0, 7.2, -4, 5.4, 3, 3, Mat("glow", "gold", "gold")); m.b("eye", 0, 7.2, -5.6, 1.2, 2.8, .6, Mat("flat", "void"))
    pr, z = "body", -2
    for k in range(3): q = f"tg{k}"; m.bone(q, pr, (0, 9.4, z), (-8 if k == 0 else 14, 0, 0)); m.b(q, 0, 8.8, z - 3, 5 - k, 1.4, 6.6, Mat("flesh", "pink")); pr, z = q, z - 6
    for s, n in SIDES:
        for p, zz in (("f", -5), ("b", 5)): m.bone(f"{p}l_{n}", "body", (s * 5.4, 2, zz)); m.b(f"{p}l_{n}", s * 5.8, -5, zz, 3, 6.6, 3, fl); m.b(f"{p}l_{n}", s * 6, -6, zz - 1, 4, 1.8, 5, fl.but(lift=.1))
    m.roles = dict(body="body", legs=[dict(b=[f"{p}l_{n}"], ph=ph, amp=44, f=1.1) for p, n, ph in (("f", "r", 0), ("f", "l", .5), ("b", "l", .1), ("b", "r", .6))], bob=1.6, lean=0, breathe=[], jaw=None, chains=[dict(b=["lid"], ax=0, amp=7, f=3), dict(b=["tg0", "tg1", "tg2"], ax=1, amp=9, f=2.4, lag=.8), dict(b=["tg0", "tg1", "tg2"], ax=0, amp=6, f=3, lag=.8)], springs=[["lid", 90, 6, .8], ["tg0", 60, 5, .7], ["tg1", 50, 4, .8], ["tg2", 45, 4, .9]])
    del m.roles["jaw"]
    legs_in = {f"{p}l_{n}.sy": "0:-1 {t}" for p in "fb" for n in "rl"}
    m.clip("sleep", 4.0, [], {**{f"{p}l_{n}.sx,{p}l_{n}.sy,{p}l_{n}.sz": "0:-.98 4:-.98" for p in "fb" for n in "rl"}, "lid.rx": "0:0 4:0", "tg0.sx,tg0.sy,tg0.sz": "0:-.98 4:-.98", "eye.sx,eye.sy,eye.sz": "0:-.98 4:-.98"})
    m.clip("wake", 1.0, [.45], {**{f"{p}l_{n}.sx,{p}l_{n}.sy,{p}l_{n}.sz": "0:-.98 .3:-.9 .5:.2b 1:0" for p in "fb" for n in "rl"}, "root.ty": "0:0 .3:-1 .5:12o .72:6i .8:7 1:6", "lid.rx": "0:0 .2:0 .45:-86b .6:-60 .75:-10 1:-20", "tg0.sx,tg0.sy,tg0.sz": "0:-.98 .4:-.4 .6:0", "eye.sx,eye.sy,eye.sz": "0:-.98 .4:-.4 .55:.2b 1:0", "root.rz": "0:0 .1:6 .2:-6 .3:6 .4:0"})
    m.clip("chomp", .95, [.5], {"lid.rx": "0:0 .32:-84 .4:-86 .5:6i .6:-10 .95:0", "body.rx": "0:0 .32:-22 .5:18i .95:0", "root.tz": "0:0 .32:3 .5:-7i .95:0", "tg0.rx": "0:0 .32:-20 .5:0 .95:0"})
    m.clip("lick", 1.2, [.54], {"lid.rx": "0:0 .36:-60 .8:-54 1.2:0", "tg0.sz,tg1.sz,tg2.sz": "0:0 .36:-.3 .54:.9i .7:.8 .9:0i 1.2:0", "tg0.rx": "0:0 .36:-26 .54:6i 1.2:0", "tg1.rx,tg2.rx": "0:0 .36:-20 .54:-10i 1.2:0", "body.rx": "0:0 .36:-10 .54:8i 1.2:0"})
    m.clip("death", 1.4, [], {"lid.rx": "0:0 .3:-90 .7:-130i 1:-120", "root.ty": "0:0 .3:3 .7:-1i", "root.rz": "0:0 .3:-10 .75:4", **{f"{p}l_{n}.rz": f"0:0 .7:{(-1 if n=='l' else 1)*60}i" for p in "fb" for n in "rl"}, "tg0.rz": "0:0 .8:40", "tg0.rx": "0:0 .6:-30 1:10", "eye.sy": "0:0 1:-.8"})
    # it walks on legs that hang below the box: lift the whole body while awake
    m.roles["stand"] = 6
    m.save()
