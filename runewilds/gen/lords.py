"""The four lords nobody crowned: bosses without a sanctum, each called by a thing of its own."""
from core import *
from wild1 import biped_legs
from wild3 import crawl
from bosses import roar_up


@creature
def silkhara():
    """Silkhara, the Veil Matron: a masked queen growing out of a spider the size of a house."""
    m = M("silkhara", (3.2, 3.9), walk=1.0, boss=1)
    sh = Mat("chitin", "beetle", band=5, lift=.06); dk = Mat("chitin", "void", band=4, lift=.1); gl = Mat("glow", "green", "lime"); mask = Mat("bone", "cream", lift=.08); gd = Mat("metal", "gold"); silk = Mat("cloth", "snow", lift=.04); web = plane(p_web, "snow"); fr = plane(p_fringe, "snow")
    m.bone("body", "root", (0, 24, 2)); m.b("body", 0, 19, 2, 17, 10, 18, dk); m.b("body", 0, 27.4, 2, 13, 3, 14, sh); m.b("body", 0, 18, -4, 12, 4, 8, sh)
    m.bone("abd", "body", (0, 25, 10), (14, 0, 0)); m.b("abd", 0, 17, 25, 25, 21, 28, sh); m.b("abd", 0, 21, 25, 28, 13, 23, dk); m.b("abd", 0, 36.6, 24, 17, 4, 20, dk); m.b("abd", 0, 39.6, 24, 7, 2, 12, gl); m.b("abd", 0, 22, 39, 9, 9, 3, gl); m.b("abd", 0, 19, 41, 5, 5, 6, mask)
    for i, z in enumerate((16, 24, 32)):
        for s in (-1, 1): m.r("abd", s * 9, 37, z, 3, 9 - i, 3, mask, (-16, 0, s * -28))
    for s, n in SIDES: m.r("abd", s * 14.4, 20, 25, 24, 15, 0, web, (0, 90, 0), piv=(s * 14.4, 35, 25), name=f"vl_{n}")
    m.bone("chest", "body", (0, 29, -3), (6, 0, 0)); m.b("chest", 0, 28, -3, 12, 7, 9, dk); m.b("chest", 0, 34, -3, 15, 10, 10, sh); m.b("chest", 0, 36, -8.4, 7, 7, 1.2, gl); m.b("chest", 0, 43, -3, 20, 3, 11, gd); m.r("chest", 0, 45, 3, 22, 13, 1.4, silk, (-20, 0, 0), piv=(0, 45, 3)); m.r("chest", 0, 24, -8, 13, 11, 0, fr, (0, 0, 0), piv=(0, 35, -8), name="sash")
    m.bone("head", "chest", (0, 46, -4), (-6, 0, 0)); m.b("head", 0, 46, -4, 10, 12, 10, dk); m.b("head", 0, 46.4, -9.4, 9, 11, 1.6, mask); m.b("head", 0, 45, -9.6, 4, 2, 1.4, mask); m.b("head", 0, 57, -4, 11.4, 2.4, 11.4, gd)
    for x, y, w in ((-2.4, 51.4, 2.4), (2.4, 51.4, 2.4), (-3.4, 54.6, 1.3), (3.4, 54.6, 1.3), (-1.2, 55, 1.2), (1.2, 55, 1.2)): m.b("head", x, y, -10.4, w, w * .7, .6, gl)
    for k, (x, h) in enumerate(((-5, 7), (-2.6, 11), (0, 15), (2.6, 11), (5, 7))): m.r("head", x, 59, -7, 1.6, h, 1.6, gd if k % 2 else mask, (-8, 0, x * -4))
    m.r("head", 0, 32, 2, 18, 27, 0, fr, (0, 0, 0), piv=(0, 58.6, 2), name="veil"); m.r("head", 0, 30, 3.4, 13, 28, 0, web, (0, 0, 0), piv=(0, 58, 3.4), name="veil2")
    for s, n in SIDES:
        m.r("head", s * 5.8, 38, -3, 10, 20, 0, fr, (0, 90, 0), piv=(s * 5.8, 58.4, -3), name=f"vs_{n}"); m.r("head", s * 1.8, 41, -9.6, 1.4, 6, 1.4, mask, (-20, 0, s * -8), piv=(s * 1.8, 46.6, -9.6), name=f"fg_{n}")
        m.bone(f"arm_{n}", "chest", (s * 8.4, 42, -3), (-24, 0, s * -18)); m.b(f"arm_{n}", s * 9.4, 31, -3, 4.4, 12, 4.6, dk); m.b(f"arm_{n}", s * 9.6, 39, -3, 6.6, 5, 7, sh); m.bone(f"fore_{n}", f"arm_{n}", (s * 9.4, 32, -3), (-46, 0, 0)); m.b(f"fore_{n}", s * 9.4, 20, -3, 3.6, 12.6, 4, sh); m.b(f"fore_{n}", s * 9.4, 27, -3, 4.8, 3, 5, gd); m.r(f"fore_{n}", s * 9.4, 3, -4, 1.6, 18, 4, mask, (0, 0, 0), piv=(s * 9.4, 21, -4), name=f"bl_{n}"); m.b(f"bl_{n}", s * 9.4, 4, -6, .8, 16, 1, gl)
        for k, (z, yaw) in enumerate(((-4, -44), (0, -15), (4, 15), (8, 46))):
            q = f"{n}{k}"; m.bone(f"hip_{q}", "body", (s * 7.4, 23, z), (0, s * yaw, 0)); m.r(f"hip_{q}", s * 7.4, 22, z, 4.4, 27, 4.4, dk, (0, 0, s * 46), name=f"th_{q}"); m.b(f"th_{q}", s * 7.4, 40, z, 5.6, 7, 5.6, sh)
            m.bone(f"tib_{q}", f"th_{q}", (s * 7.4, 48, z), (0, 0, s * 104)); m.b(f"tib_{q}", s * 7.4, 47, z, 3.2, 26, 3.2, sh); m.b(f"tib_{q}", s * 7.4, 54, z, 3.8, 3, 3.8, gd); m.bone(f"tip_{q}", f"tib_{q}", (s * 7.4, 72.4, z), (0, 0, s * 20)); m.b(f"tip_{q}", s * 7.4, 71.6, z, 1.8, 15, 1.8, mask)
    LG = [f"{n}{k}" for s, n in SIDES for k in range(4)]; sd = lambda q: -1 if q[0] == "r" else 1
    m.roles = dict(body="body", head="head", legs=crawl(4, 16, 16, .8), bob=1.2, lean=0, breathe=["abd", "chest"], arms=[["arm_r", "fore_r"], ["arm_l", "fore_l"]], armAmp=7, springs=[["abd", 40, 5, .5], ["veil", 40, 4, 1.1], ["veil2", 36, 4, 1.1], ["sash", 44, 4, 1], ["vs_r", 44, 4, 1], ["vs_l", 44, 4, 1], ["fg_r", 90, 5, 1], ["fg_l", 90, 5, 1]])
    m.clip("stab", 1.9, [.6, .95, 1.35], {"arm_r.rx": "0:0 .4:-120 .6:-30i .95:-20 1.15:-130 1.35:-26i 1.9:0", "fore_r.rx": "0:0 .4:-40 .6:36i .95:10 1.15:-40 1.35:34i 1.9:0", "arm_l.rx": "0:0 .6:10 .78:-124 .95:-30i 1.15:-134 1.35:-26i 1.9:0", "fore_l.rx": "0:0 .78:-40 .95:36i 1.15:-40 1.35:34i 1.9:0", "chest.ry": "0:0 .4:26 .6:-24i .78:-28 .95:26i 1.15:0 1.9:0", "chest.rx": "0:0 .4:-12 .6:16 .95:16 1.15:-22 1.35:32i 1.9:0", "root.tz": "0:0 .4:4 .6:-7i .95:-10i 1.15:-4 1.35:-16i 1.9:0", "head.rx": "0:0 1.15:-16 1.35:12i 1.9:0", "abd.rx": "0:0 .4:-8 .6:10 1.15:14 1.35:-12i 1.9:0", "th_r0.rz": "0:0 1.1:-30 1.35:10i 1.9:0", "th_l0.rz": "0:0 1.1:30 1.35:-10i 1.9:0"})
    m.clip("webs", 2.1, [.95, 1.15, 1.35], {"abd.rx": "0:0 .7:-70 .95:-92i 1.05:-78 1.15:-92i 1.25:-78 1.35:-94i 1.6:-80 2.1:0", "abd.sx,abd.sy": "0:0 .8:.12 .95:-.08i 1.05:.06 1.15:-.08i 1.25:.06 1.35:-.08i 2.1:0", "body.rx": "0:0 .7:-14 1.4:-10 2.1:0", "chest.rx": "0:0 .7:24 1.4:22 2.1:0", "head.rx": "0:0 .7:14 1.4:12 2.1:0", "root.ty": "0:0 .7:-3 .95:3i 1.4:2 2.1:0", "arm_r.rz": "0:0 .7:40 1.4:36 2.1:0", "arm_l.rz": "0:0 .7:-40 1.4:-36 2.1:0"})
    m.clip("pounce", 2.0, [1.1], {"root.ty": "0:0 .5:-9 .6:-10 .75:0o", "root.rx": "0:0 .5:6 .8:-18o 1.1:12i 1.5:0", "arm_r.rx,arm_l.rx": "0:0 .5:20 .8:-150o 1.1:-30i 2:0", "abd.rx": "0:0 .5:-14 .8:24o 1.1:-16i 1.5:0", "head.rx": "0:0 .8:-20 1.1:14i 2:0", **{f"th_{q}.rz": f"0:0 .5:{sd(q)*-16} .75:{sd(q)*22}o 1.05:{sd(q)*14} 1.12:{sd(q)*-20}i 1.6:0" for q in LG}})
    m.clip("brood", 2.4, [1.0, 1.4], {"abd.rx": "0:0 .6:26 1:-18i 1.2:10 1.4:-16i 2:0 2.4:0", "abd.sx,abd.sy,abd.sz": "0:0 .8:.18 1:-.1i 1.2:.12 1.4:-.1i 2.4:0", "root.ty": "0:0 .6:4 1:-3i 1.2:2 1.4:-3i 2.4:0", "arm_r.rz": "0:0 .6:70 1.5:64 2.4:0", "arm_l.rz": "0:0 .6:-70 1.5:-64 2.4:0", "arm_r.rx,arm_l.rx": "0:0 .6:-60 1.5:-56 2.4:0", "head.rx": "0:0 .6:-28 1.5:-24 2.4:0", "chest.rx": "0:0 .6:-16 1.5:-14 2.4:0"})
    roar_up(m, "head", "chest", None, ["arm_r", "arm_l"])
    m.clip("rise", 3.0, [2.1], {"root.ty": "0:150 1.6:30 2.05:-8i 2.25:3o 2.6:0", "root.ry": "0:-200 1.9:0o", "abd.rx": "0:60 1.8:40 2.1:-20i 2.6:0", "arm_r.rx,arm_l.rx": "0:-160 1.9:-150 2.15:-20i 3:0", "chest.rx": "0:-20 2.1:24i 2.6:-8 3:0", "head.rx": "0:20 2.1:10 2.5:-24b 3:0", **{f"th_{q}.rz": f"0:{sd(q)*34} 1.8:{sd(q)*30} 2.05:{sd(q)*-18}i 2.4:0" for q in LG}})
    m.clip("death", 3.4, [], {"root.ty": "0:0 .5:5 1.4:3 2.2:-19i 2.35:-17 2.5:-19", "root.rz": "0:0 .6:-5 1:5 1.4:-4 2.2:6i", "chest.rx": "0:0 .5:-28 1.5:-22 2.4:50i 2.55:46", "head.rx": "0:0 .5:-34 1.5:-28 2.4:30i", "abd.rx": "0:0 .5:30 1.5:24 2.3:-14i", "arm_r.rx,arm_l.rx": "0:0 .5:-140 1.5:-120 2.4:-30i", "arm_r.rz": "0:0 .5:40 2.4:30", "arm_l.rz": "0:0 .5:-40 2.4:-30", **{f"th_{q}.rz": f"0:0 .5:{sd(q)*-10} 1.4:0 2.4:{sd(q)*24}i" for q in LG}, **{f"tib_{q}.rz": f"0:0 1.4:0 2.6:{sd(q)*26}" for q in LG}})
    m.save()


@creature
def morvane():
    """Morvane, the Drowned Admiral: barnacles, a rotten coat, and an anchor he never let go of."""
    m = M("morvane", (2.3, 4.7), walk=.52, boss=1)
    sk = Mat("hide", "teal", lift=-.04); ct = Mat("cloth", "deep", lift=.1); gd = Mat("metal", "gold", lift=-.06); ir = Mat("metal", "slate", lift=.02); br = Mat("bone", "cream", lift=-.06); gl = Mat("glow", "cyan", "cyan"); wd = Mat("bark", "darkwood", lift=.05); red = Mat("cloth", "red", lift=-.04); weed = plane(p_fringe, "moss"); tail = plane(p_fringe, "deep")
    m.bone("body", "root", (0, 24, 0)); m.b("body", 0, 21, 0, 18, 9, 13, ct); m.b("body", 0, 20.4, 0, 20, 4, 15, wd); m.b("body", 0, 20, -7.8, 6, 5, 1.4, gd); m.r("body", 0, 15, -7.4, 8, 7, 1, red, (-4, 0, 0), piv=(0, 21, -7.4), name="sash")
    for x, z, w, ry, nme in ((-5.4, 7.6, 11, 0, "ctr"), (5.4, 7.6, 11, 0, "ctl"), (-9.6, 1, 13, 90, "csr"), (9.6, 1, 13, 90, "csl")): m.r("body", x, 4, z, w, 18, 1, ct, (0, ry, 0), piv=(x, 21.6, z), name=nme); m.b(nme, x, 3.4, z, w + .4, 2, 1.4, gd)
    m.bone("chest", "body", (0, 30, 0), (7, 0, 0)); m.b("chest", 0, 29, 0, 23, 21, 16, ct); m.b("chest", 0, 30, -8, 9, 18, 1.4, sk); m.b("chest", 0, 36, -8.8, 5, 7, 1, gl)
    for s in (-1, 1):
        m.b("chest", s * 7.4, 29, -8.2, 5, 20, 2, ct.but(lift=.18))
        for y in (31, 36, 41): m.b("chest", s * 5.4, y, -9.4, 1.6, 1.6, .8, gd)
    for x, y, z, w in ((-10, 47, 4, 6), (-6, 48, 6, 4), (-12, 43, 5, 4), (9, 32, 7.6, 5), (5, 30, 8, 3.4)): m.b("chest", x, y, z, w, w * .8, w, br); m.b("chest", x, y + w * .7, z, w * .5, 1, w * .5, Mat("flat", "void"))
    m.r("chest", 0, 30, 8.4, 20, 17, 0, weed, (0, 0, 0), piv=(0, 47, 8.4), name="weed")
    m.bone("head", "chest", (0, 50, -4), (-7, 0, 0)); m.b("head", 0, 49, -6, 12, 12, 12, sk.but(lift=.04)); m.b("head", -2.8, 54, -12.4, 3.4, 2.4, .8, gl); m.b("head", 2.9, 53, -12.4, 4.4, 4.4, .8, Mat("flat", "void")); m.b("head", 0, 57.4, -12, 13, 1.4, 1, wd); m.b("head", 0, 52, -12.8, 2.4, 3, 1.6, sk)
    m.b("head", 0, 60, -5, 22, 2.4, 19, ct); m.b("head", 0, 61.6, -5, 13, 8, 13, ct); m.b("head", 0, 61.4, -5, 13.8, 2, 13.8, gd); m.r("head", 0, 61, -13.6, 23, 9, 2, ct.but(lift=.14), (-10, 0, 0)); m.b("head", 0, 63, -15.2, 5, 5, 1, br); m.b("head", -1.2, 65, -15.8, 1.2, 1.4, .4, Mat("flat", "void")); m.b("head", 1.2, 65, -15.8, 1.2, 1.4, .4, Mat("flat", "void")); m.r("head", 6, 68, -4, 0, 10, 14, plane(p_feather, "red"), (30, 0, -14), name="plume")
    m.bone("jaw", "head", (0, 51, -6)); m.b("jaw", 0, 46.4, -7, 10, 4, 10, sk.but(lift=-.06)); CH = []
    for i, (x, z, L) in enumerate(((-4, -11.4, 3), (-1.4, -12, 4), (1.4, -12, 4), (4, -11.4, 3), (-5, -8, 2), (5, -8, 2))): # a beard with a mind of its own
        pr, ids = "jaw", []
        for k in range(L): q = f"bd{i}_{k}"; w = 2.6 - k * .5; m.bone(q, pr, (x, 47 - k * 5, z)); m.b(q, x, 41.8 - k * 5, z, w, 5.6, w, sk.but(lift=.1 - k * .03)); pr = q; ids.append(q)
        CH += [dict(b=ids, ax=0, amp=9, f=1.7, lag=.8, ph=i * .9), dict(b=ids, ax=2, amp=11, f=1.3, lag=.9, ph=i * 1.5)]
    for s, n in SIDES:
        m.bone(f"arm_{n}", "chest", (s * 14, 46, 0), (0, 0, s * -8)); m.b(f"arm_{n}", s * 17, 30, 0, 9, 19, 10, ct); m.b(f"arm_{n}", s * 17, 45, 0, 13, 5, 14, gd); m.r(f"arm_{n}", s * 22.6, 38, 0, 13, 8, 0, plane(p_fringe, "gold"), (0, 90, 0), piv=(s * 23.4, 46, 0), name=f"ep_{n}"); m.bone(f"fore_{n}", f"arm_{n}", (s * 17, 31, 0), (-18, 0, 0)); m.b(f"fore_{n}", s * 17, 18, 0, 10, 13.6, 11, ct.but(lift=.16)); m.b(f"fore_{n}", s * 17, 18, 0, 11.4, 3, 12.4, gd); m.b(f"fore_{n}", s * 17, 11, 0, 8, 7.4, 8, sk)
        m.bone(f"leg_{n}", "root", (s * 5.6, 22, 0)); m.b(f"leg_{n}", s * 6, 11, 0, 8, 12, 9, wd if s > 0 else ct)
        m.bone(f"shin_{n}", f"leg_{n}", (s * 6, 12, 0))
        if s < 0: m.b(f"shin_{n}", s * 6, 0, 0, 9, 12.4, 10, wd); m.b(f"shin_{n}", s * 6, 0, -3, 10, 4, 14, wd.but(lift=.06)); m.b(f"shin_{n}", s * 6, 10, 0, 10.4, 3, 11.4, gd)
        else: m.b(f"shin_{n}", s * 6, 0, 0, 4, 12.4, 4, wd.but(lift=.14)); m.b(f"shin_{n}", s * 6, 0, 0, 5.4, 2.4, 5.4, ir); m.b(f"shin_{n}", s * 6, 9, 0, 6, 3, 6, ir)
    m.bone("anchor", "fore_r", (-17, 13, 0), (74, 0, 0)); m.b("anchor", -17, -10, 0, 4, 58, 4, ir); m.b("anchor", -17, 40, 0, 20, 4, 4.6, wd); m.b("anchor", -17, -14, 0, 9, 9, 2.4, ir); m.b("anchor", -17, -12, 0, 4, 5, 3, Mat("flat", "void")); m.b("anchor", -17, 46, 0, 7, 8, 7, ir)
    for s in (-1, 1): m.r("anchor", -17, 47, 0, 5, 20, 6, ir, (0, 0, s * 62)); m.b("anchor", -17 + s * 18.6, 46, 0, 4, 11, 9, ir); m.r("anchor", -17 + s * 18.6, 42, 0, 3, 6, 5, ir, (0, 0, s * 20))
    m.b("anchor", -17, 47, 0, 8.4, 3, 8.4, br); m.r("anchor", -17, 30, 3, 10, 12, 0, weed, (-74, 0, 0), piv=(-17, 41, 3), name="aw")
    m.bone("lamp", "fore_l", (17, 11, -2)); m.b("lamp", 17, 6, -2, 1.2, 6, 1.2, ir); m.b("lamp", 17, 4, -2, 7, 1.6, 7, gd); m.b("lamp", 17, -4, -2, 5.4, 8, 5.4, gl); m.b("lamp", 17, -5.4, -2, 7, 1.6, 7, gd)
    A = ["arm_r", "arm_l"]
    m.roles = dict(body="body", head="head", jaw="jaw", legs=biped_legs(26, 34, .54), arms=[["arm_r", "fore_r"], ["arm_l", "fore_l"]], armAmp=14, bob=2.2, lean=4, breathe=["chest"], chains=CH, springs=[["ctr", 42, 4, 1.1], ["ctl", 42, 4, 1.1], ["csr", 46, 4, .7], ["csl", 46, 4, .7], ["sash", 50, 4, 1.1], ["weed", 40, 4, 1], ["plume", 60, 5, .9], ["lamp", 46, 3, 1.3], ["ep_r", 60, 5, .8], ["ep_l", 60, 5, .8], ["aw", 50, 4, 1]])
    m.clip("anchor", 2.0, [1.06], {"arm_r.rx": "0:0 .66:-164 .92:-172 1.06:-36i 1.2:-44o 1.5:-38 2:0", "arm_l.rx": "0:0 .66:-60 .92:-64 1.06:30i 2:0", "fore_r.rx": "0:0 .66:-44 1.06:2i 2:0", "anchor.rx": "0:0 .66:-30 .92:-36 1.06:16i 1.5:12 2:0", "chest.rx": "0:0 .66:-20 .92:-24 1.06:34i 1.3:28 2:0", "chest.ry": "0:0 .66:16 1.06:-12i 2:0", "head.rx": "0:0 .66:-8 1.06:-16i 2:0", "jaw.rx": "0:0 .8:10 1.06:34i 1.5:20 2:0", "root.tz": "0:0 .66:5 1.06:-9i 1.5:-7 2:0", "leg_r.rx": "0:0 .66:12 1.06:-36i 1.5:-30 2:0", "leg_l.rx": "0:0 .66:-8 1.06:24i 1.5:20 2:0", "shin_r.rx": "0:0 1.06:34i 1.5:28 2:0"})
    m.clip("hook", 2.0, [.8, 1.25], {"arm_r.rx": "0:0 .5:30 .8:-92i 1.1:-88 1.25:-20i 1.5:-10 2:0", "arm_r.ry": "0:0 .5:40 .8:-16i 1.1:-10 1.25:34i 2:0", "fore_r.rx": "0:0 .5:-60 .8:14i 1.1:10 1.25:-70i 2:0", "anchor.rx": "0:0 .5:20 .8:84i 1.1:80 1.25:24i 2:0", "anchor.ty": "0:0 .6:0 .8:34i 1.1:32 1.25:0i 2:0", "chest.ry": "0:0 .5:36 .8:-34i 1.1:-30 1.25:34i 2:0", "chest.rx": "0:0 .8:16i 1.25:-14i 2:0", "root.tz": "0:0 .5:4 .8:-7i 1.25:5i 2:0", "arm_l.rx": "0:0 .5:-40 .8:30 1.25:-30 2:0", "head.ry": "0:0 .5:-26 .8:24 1.25:-24 2:0"})
    m.clip("lantern", 2.3, [1.0, 1.25, 1.5], {"arm_l.rx": "0:0 .6:-120 1:-150i 1.6:-146 2.3:0", "arm_l.rz": "0:0 .6:-20 1:10 1.6:8 2.3:0", "fore_l.rx": "0:0 .6:-30 1:10 2.3:0", "lamp.sx,lamp.sy,lamp.sz": "0:0 .8:-.2 1:.4i 1.12:0 1.25:.4i 1.37:0 1.5:.4i 2.3:0", "head.rx": "0:0 .6:-24 1.6:-20 2.3:0", "jaw.rx": "0:0 .8:36 1.6:30 2.3:0", "chest.rx": "0:0 .6:-12 1:8i 1.6:4 2.3:0", "chest.ry": "0:0 .6:-20 1:16i 1.6:12 2.3:0", "root.ty": "0:0 .8:2 1:-1i 2.3:0"})
    m.clip("tide", 2.4, [1.2], {"arm_r.rx": "0:0 .7:20 1.2:-120i 1.5:-130o 2.4:0", "arm_r.ry": "0:0 .7:80 1.2:-50i 1.5:-60 2.4:0", "arm_r.rz": "0:0 .7:30 1.2:0 2.4:0", "anchor.rx": "0:0 .7:30 1.2:-20i 2.4:0", "chest.ry": "0:0 .7:50 1.0:54 1.2:-46i 1.5:-52o 2.4:0", "body.ry": "0:0 .7:24 1.2:-22i 2.4:0", "chest.rx": "0:0 .7:22 1.2:-10i 2.4:0", "head.ry": "0:0 .7:-36 1.2:32i 2.4:0", "root.ty": "0:0 .7:-4 1.2:1i 2.4:0", "leg_l.rx": "0:0 .7:-24 1.2:16i 2.4:0", "leg_r.rx": "0:0 .7:20 1.2:-18i 2.4:0", "arm_l.rz": "0:0 .7:-50 1.2:-30 2.4:0", "jaw.rx": "0:0 1.2:40i 2:20 2.4:0"})
    roar_up(m, "head", "chest", "jaw", A)
    m.clip("rise", 3.2, [2.2], {"root.ty": "0:-78 1.9:-6 2.2:3b 2.6:0", "root.rz": "0:6 .6:-5 1.2:4 1.8:-2 2.2:0", "arm_r.rx": "0:-150 1.7:-160 2.2:-30i 3.2:0", "arm_l.rx": "0:-120 1.7:-130 2.2:-10i 3.2:0", "chest.rx": "0:24 1.7:16 2.2:-16b 3.2:0", "head.rx": "0:30 1.8:20 2.3:-26b 3.2:0", "jaw.rx": "0:0 2:0 2.3:42b 2.9:36 3.2:0", "anchor.rx": "0:-40 1.7:-40 2.2:10i 3.2:0"})
    m.clip("death", 3.6, [], {"chest.rx": "0:0 .4:-18 1.2:-12 2.0:30i 2.2:26 2.8:56i 2.95:52", "head.rx": "0:0 .4:-32 1.2:-26 2:24i", "jaw.rx": "0:0 .4:44 1.4:36 2.4:14", "arm_r.rx": "0:0 .4:-70 1.3:-50 2:-16i 2.8:-50i", "arm_l.rx": "0:0 .4:-90 1.3:-60 2:-20i 2.8:-56i", "leg_r.rx": "0:0 1.3:0 1.9:-78i", "shin_r.rx": "0:0 1.3:0 1.9:96i", "leg_l.rx": "0:0 1.3:0 1.9:16i", "shin_l.rx": "0:0 1.3:0 1.9:72i", "root.ty": "0:0 1.3:0 1.9:-11i 2.05:-10 2.8:-17i", "root.rz": "0:0 .8:-4 1.3:3 2.8:-6i", "root.tz": "0:0 2.8:6"})
    m.save()


@creature
def brasshorn():
    """Brasshorn, the Clockwork Colossus: wound up once, long ago, and never told to stop."""
    m = M("brasshorn", (2.9, 4.9), walk=.46, boss=1)
    bs = Mat("metal", "gold", lift=-.02); cp = Mat("metal", "terra", lift=.06); ir = Mat("metal", "slate", lift=.04); st = Mat("metal", "steel", lift=.06); hot = Mat("glow", "lava", "gold"); dk = Mat("metal", "ash", lift=-.02); wht = Mat("metal", "cream", lift=.1)
    def gear(bone, x, y, z, r, th, mat, teeth=8, ax="z", hub=None):
        """a cog: a disc of two crossed boxes and its teeth, round its own pivot"""
        n = f"{bone}_s"; m.bone(n, bone, (x, y, z))
        b = (lambda w, h, d, mt: m.b(n, x, y - h / 2, z, w, h, d, mt)) if ax == "z" else (lambda w, h, d, mt: m.b(n, x, y - h / 2, z, d, h, w, mt))
        b(r * 1.5, r * 1.5, th, mat); b(r * 1.9, r * .9, th * .9, mat); b(r * .9, r * 1.9, th * .9, mat); b(r * .7, r * .7, th * 1.5, hub or hot)
        for k in range(teeth):
            a = k * 360 / teeth; rot = (0, 0, a) if ax == "z" else (a, 0, 0); m.r(n, x, y + r * .88, z, r * .34 if ax == "z" else th, r * .36, th if ax == "z" else r * .34, mat, rot, piv=(x, y, z))
        return n
    m.bone("body", "root", (0, 26, 0)); m.b("body", 0, 23, 0, 20, 6, 15, dk); m.b("body", 0, 26, 0, 11, 7, 10, ir); m.b("body", 0, 21, 0, 23, 4, 17, bs)
    m.bone("chest", "body", (0, 33, 0), (4, 0, 0)); m.b("chest", 0, 32, 0, 30, 22, 21, bs); m.b("chest", 0, 30, 0, 25, 4, 18, cp); m.b("chest", 0, 53, 0, 25, 3, 17, cp); m.b("chest", 0, 35, -10.4, 17, 16, 2, dk); m.b("chest", 0, 36.6, -11, 13, 12.6, 1.4, hot)
    for x in (-5, -1.7, 1.7, 5): m.b("chest", x, 36, -12, 1.4, 14, 1, ir)
    for s in (-1, 1):
        for y in (34, 50): m.b("chest", s * 12.6, y, -10.9, 2.4, 2.4, 1.4, wht)
        m.r("chest", s * 9, 52, 6, 5, 17, 5, ir, (-8, 0, s * -7)); m.r("chest", s * 9, 67, 6, 6.4, 3, 6.4, cp, (-8, 0, s * -7), piv=(s * 9, 52, 6))
    m.bone("gb", "chest", (0, 43, 12.4)); gear("gb", 0, 43, 12.6, 13, 3, cp, 10); m.bone("gk", "chest", (-9, 33, 14)); gear("gk", -11, 34, 15, 6, 2.6, st, 8)
    m.bone("key", "chest", (0, 43, 14)); m.b("key", 0, 41.5, 20, 3, 3, 13, ir); m.b("key", -5, 39, 27, 8, 8, 2.4, bs); m.b("key", 5, 39, 27, 8, 8, 2.4, bs); m.b("key", -5, 41, 27, 3.6, 4, 2.8, dk); m.b("key", 5, 41, 27, 3.6, 4, 2.8, dk)
    m.bone("head", "chest", (0, 55, -3)); m.b("head", 0, 55, -4, 8, 3, 8, ir); m.b("head", 0, 57, -5, 16, 12, 14, bs); m.b("head", 0, 68, -5, 13, 3, 11, cp); m.b("head", 0, 61, -12.4, 13, 4, 1.4, dk); m.b("head", -3.4, 61.6, -13, 4, 2.8, .8, hot); m.b("head", 3.4, 61.6, -13, 4, 2.8, .8, hot); m.b("head", 0, 65.4, -12.8, 15, 2, 2, cp)
    m.bone("jaw", "head", (0, 59, -5)); m.b("jaw", 0, 54.6, -6.4, 14.6, 4.4, 13.4, cp); 
    for x in (-5, -2.5, 0, 2.5, 5): m.b("jaw", x, 58, -12.2, 1.4, 2, 1.2, wht)
    for s, n in SIDES:
        m.bone(f"hr1_{n}", "head", (s * 8, 65, -5), (0, 0, s * 66)); m.b(f"hr1_{n}", s * 8, 64, -5, 5.4, 11, 5.4, wht); m.b(f"hr1_{n}", s * 8, 66, -5, 6.4, 2, 6.4, bs); m.bone(f"hr2_{n}", f"hr1_{n}", (s * 8, 74, -5), (-16, 0, s * -54)); m.b(f"hr2_{n}", s * 8, 73, -5, 4.2, 12, 4.2, wht); m.b(f"hr2_{n}", s * 8, 84, -5, 2.6, 6, 2.6, hot)
        m.bone(f"arm_{n}", "chest", (s * 18, 48, 0), (0, 0, s * -5)); m.b(f"arm_{n}", s * 21, 41, 0, 13, 13, 15, bs); m.b(f"arm_{n}", s * 21, 53, 0, 10, 2.4, 11, cp); m.bone(f"ag_{n}", f"arm_{n}", (s * 28, 47, 0)); gear(f"ag_{n}", s * 28.4, 47, 0, 6.4, 2.4, cp, 8, "x"); m.b(f"arm_{n}", s * 21, 29, 0, 6, 13, 6, ir); m.b(f"arm_{n}", s * 21 - 3.6, 30, -3, 1.8, 12, 1.8, cp)
        m.bone(f"fore_{n}", f"arm_{n}", (s * 21, 30, 0), (-20, 0, 0)); m.b(f"fore_{n}", s * 21, 27, 0, 8, 6, 8, st); m.b(f"fore_{n}", s * 21, 13, 0, 14, 15, 15, bs); m.b(f"fore_{n}", s * 21, 18, 0, 15, 3, 16, cp); m.b(f"fore_{n}", s * 21, 16, -7.8, 6, 7, 1, hot)
        m.bone(f"fist_{n}", f"fore_{n}", (s * 21, 13, 0)); m.b(f"fist_{n}", s * 21, 10, 0, 7, 4, 7, st); m.b(f"fist_{n}", s * 21, 0, 0, 13, 11, 13, dk); 
        for x in (-4, 0, 4): m.b(f"fist_{n}", s * 21 + x, 0, -6.6, 3.2, 5.4, 2.4, st)
        m.bone(f"leg_{n}", "root", (s * 8, 24, 0)); m.b(f"leg_{n}", s * 8.4, 12, 0, 7, 13, 7, ir); m.b(f"leg_{n}", s * 8.6, 16, -1, 11, 8, 11, bs); m.bone(f"shin_{n}", f"leg_{n}", (s * 8.4, 13, 0)); m.b(f"shin_{n}", s * 8.4, 10, 0, 9, 5, 9, st); m.b(f"shin_{n}", s * 8.4, 3, 0, 12, 9, 12, bs); m.b(f"shin_{n}", s * 8.4, 0, -1.4, 15, 4, 18, cp)
    A = ["arm_r", "arm_l"]
    m.roles = dict(body="body", head="head", jaw="jaw", legs=biped_legs(24, 32, .46), arms=[["arm_r", "fore_r"], ["arm_l", "fore_l"]], armAmp=15, bob=2.8, lean=2, breathe=["chest"], spins=[["gb_s", 2, 46], ["gk_s", 2, -100], ["key", 2, -24], ["ag_r_s", 0, 60], ["ag_l_s", 0, 60]])
    m.clip("piston", 1.9, [.72, 1.16], {"arm_r.rx": "0:0 .48:30 .62:34 .72:-92i 1:-84 1.3:-20 1.9:0", "fore_r.rx": "0:0 .48:-90 .62:-94 .72:16i 1:10 1.9:0", "fist_r.ty": "0:0 .62:5 .72:-15i 1:-12 1.3:0 1.9:0", "arm_l.rx": "0:0 .72:20 .94:32 1.06:36 1.16:-94i 1.45:-84 1.9:0", "fore_l.rx": "0:0 .72:-60 1.06:-94 1.16:16i 1.45:10 1.9:0", "fist_l.ty": "0:0 1.06:5 1.16:-15i 1.45:-12 1.7:0 1.9:0", "chest.ry": "0:0 .5:34 .62:36 .74:-32i .94:-38 1.06:-38 1.18:36i 1.9:0", "root.tz": "0:0 .6:4 .74:-6i 1.06:-5 1.18:-13i 1.9:0", "chest.rx": "0:0 .74:10i 1.18:16i 1.9:0", "head.ry": "0:0 .6:-24 .74:20 1.18:-22 1.9:0"})
    m.clip("cogs", 2.2, [.9, 1.15, 1.4], {"chest.rx": "0:0 .6:38 1.5:34 2.2:0", "body.rx": "0:0 .6:16 1.5:14 2.2:0", "head.rx": "0:0 .6:-40 1.5:-36 2.2:0", "gb.sx,gb.sy": "0:0 .7:.35 .9:-.3i 1.02:.3 1.15:-.3i 1.28:.3 1.4:-.3i 2.2:0", "gb.rz": "0:0 .8:200 1.5:900 2.2:1080", "arm_r.rx,arm_l.rx": "0:0 .6:-40 1.5:-36 2.2:0", "arm_r.rz": "0:0 .6:26 1.5:24 2.2:0", "arm_l.rz": "0:0 .6:-26 1.5:-24 2.2:0", "root.ty": "0:0 .6:-5 .9:-3 1.5:-5 2.2:0", "leg_r.rx,leg_l.rx": "0:0 .6:-28 1.5:-26 2.2:0", "shin_r.rx,shin_l.rx": "0:0 .6:44 1.5:40 2.2:0"})
    m.clip("steam", 2.6, [.9], {"chest.sx,chest.sz": "0:0 .7:.1 .9:-.05i 1.1:.02 2.2:0 2.6:0", "chest.rx": "0:0 .7:-18 .9:14i 2:12 2.6:0", "jaw.rx": "0:0 .7:8 .9:40i 2:36 2.6:0", "head.rx": "0:0 .7:-14 .9:10i 2:8 2.6:0", "arm_r.rz": "0:0 .7:50 2:46 2.6:0", "arm_l.rz": "0:0 .7:-50 2:-46 2.6:0", "chest.ry": "0:0 .9:-24 1.4:24 1.9:-16 2.6:0", "root.ty": "0:0 1:0 1.05:.8 1.1:0 1.2:.8 1.3:0 1.4:.8 1.5:0 1.6:.8 1.7:0 2.6:0", "key.rz": "0:0 .7:-90 2:700 2.6:720"})
    m.clip("stomp", 2.0, [1.1], {"leg_r.rx": "0:0 .7:-96 .94:-100 1.1:-10i 2:0", "shin_r.rx": "0:0 .7:90 .94:92 1.1:0i 2:0", "root.ty": "0:0 .7:3 .94:4 1.1:-4i 1.3:-3 2:0", "root.rz": "0:0 .7:-8 .94:-9 1.1:3i 2:0", "arm_r.rz": "0:0 .7:60 1.1:10i 2:0", "arm_l.rz": "0:0 .7:-60 1.1:-10i 2:0", "chest.rx": "0:0 .7:-14 1.1:26i 1.4:20 2:0", "head.rx": "0:0 .7:-10 1.1:-10 2:0", "jaw.rx": "0:0 1.1:30i 2:0"})
    roar_up(m, "head", "chest", "jaw", A)
    m.clip("rise", 3.4, [2.3], {"chest.rx": "0:64 1.2:62 1.3:50 1.5:50 1.6:34 1.8:34 2.3:-16b 3.4:0", "head.rx": "0:40 1.3:40 1.4:24 1.7:24 2.35:-26b 3.4:0", "head.ry": "0:0 1.3:0 1.45:40 1.6:40 1.75:-40 1.95:-40 2.1:0", "arm_r.rx,arm_l.rx": "0:-64 1.2:-62 1.3:-50 1.8:-40 2.3:-20 3.4:0", "arm_r.rz": "0:0 1.9:0 2.3:58b 2.9:50 3.4:0", "arm_l.rz": "0:0 1.9:0 2.3:-58b 2.9:-50 3.4:0", "jaw.rx": "0:10 2:10 2.3:44b 2.9:38 3.4:0", "key.rz": "0:0 2.2:1440o 3.4:1440", "gb.rz": "0:0 .4:0 2.2:720", "root.ty": "0:-7 1.8:-6 2.3:1b 2.7:0", "leg_r.rx,leg_l.rx": "0:-40 1.8:-34 2.3:0", "shin_r.rx,shin_l.rx": "0:62 1.8:54 2.3:0"})
    m.clip("death", 3.8, [], {"chest.rx": "0:0 .3:-14 .6:-14 .7:8 1:8 1.1:-6 1.5:-6 2.4:58i 2.55:54 2.7:58", "head.rx": "0:0 .3:-30 1.4:-24 2.4:44i 2.6:38", "head.ry": "0:0 .5:0 .6:34 .8:34 .9:-34 1.2:-34 1.3:16 1.6:16", "head.rz": "0:0 1.6:0 2.5:14", "jaw.rx": "0:0 .3:30 2.5:30 2.7:20", "arm_r.rx,arm_l.rx": "0:0 .4:-60 .7:-60 .8:-20 1.4:-20 2.4:-64i", "arm_r.rz": "0:0 .4:30 2.4:6", "arm_l.rz": "0:0 .4:-30 2.4:-6", "root.ty": "0:0 1.6:0 2.3:-8i", "leg_r.rx,leg_l.rx": "0:0 1.6:0 2.3:-46i", "shin_r.rx,shin_l.rx": "0:0 1.6:0 2.3:70i", "gb.rz": "0:0 .4:500l 1.2:700 2.4:740o", "key.rz": "0:0 .5:-400l 1.6:-620o", "root.rz": "0:0 .7:3 .9:-3 1.1:3 1.3:-2 2.4:3"})
    m.save()


@creature
def nocthar():
    """Nocthar, the Headless Reaper: an empty cloak, a scythe, and three lanterns made from those who asked his name."""
    m = M("nocthar", (1.9, 4.8), walk=.7, boss=1)
    ck = Mat("cloth", "void", lift=.14); rb = Mat("cloth", "robe", lift=.02); ar = Mat("metal", "ash", lift=.08); gd = Mat("metal", "violet", lift=.04); bn = Mat("bone", "bone", lift=.02); gl = Mat("glow", "violet", "violet"); fl = Mat("glow", "star", "white"); fr = plane(p_fringe, "void"); fr2 = plane(p_fringe, "violet"); vo = Mat("flat", "void"); flame = plane(p_flame, "violet", "violet")
    m.bone("body", "root", (0, 36, 0)); m.b("body", 0, 33, 0, 13, 6, 10, ar); m.b("body", 0, 32, 0, 15, 2.4, 12, gd); m.b("body", 0, 32, -6.4, 4, 4, 1.4, gl)
    pr = "body"
    for i, (y, w) in enumerate(((34, 16), (27, 18), (20, 17), (13, 13))):
        q = f"sk{i}"; m.bone(q, pr, (0, y, 0)); m.b(q, 0, y - 7.4, 0, w, 7.8, w * .72, ck.but(lift=.14 - .04 * i))
        for s in (-1, 1): m.r(q, 0, y - 11, s * w * .37, w + 2, 12, 0, fr if i % 2 else fr2, (s * -5, 0, 0), piv=(0, y, s * w * .37)); m.r(q, s * (w / 2 + .1), y - 11, 0, w * .74, 12, 0, fr, (0, 90, s * 5), piv=(s * (w / 2 + .1), y, 0))
        pr = q
    m.r("sk3", 0, -3, 0, 15, 10, 0, fr, (0, 45, 0), piv=(0, 6, 0)); m.r("sk3", 0, -3, 0, 15, 10, 0, fr2, (0, -45, 0), piv=(0, 6, 0))
    m.bone("chest", "body", (0, 39, 0), (8, 0, 0)); m.b("chest", 0, 38.6, 0, 18, 16, 12, ar); m.b("chest", 0, 40, -6.2, 12, 12, 1, bn)
    for y in (41, 44, 47, 50): m.b("chest", 0, y, -6.9, 13, 1.3, 1, bn.but(lift=.08))
    m.b("chest", 0, 44, -6.6, 4, 5, 1.6, gl); m.b("chest", 0, 53.6, 0, 22, 3.4, 14, gd); m.b("chest", 0, 56, 0, 12, 4, 10, ck); m.b("chest", 0, 58, 0, 8, 2.4, 7, vo)
    for i, (x, rz) in enumerate(((-7, 20), (7, -20))): m.r("chest", x, 55, 3, 4, 14, 11, ck, (-6, 0, rz)) # a collar for a head that is not there
    m.r("chest", 0, 55, 7, 17, 15, 2, ck, (-10, 0, 0))
    for k, (x, z, ry) in enumerate(((0, 0, 0), (0, 0, 90), (0, 0, 45))): m.r("chest", x, 59, z, 11 - k * 2, 15 - k * 2, 0, flame, (0, ry, 0), name=f"wf{k}")
    m.bone("cp0", "chest", (0, 53, 7), (8, 0, 0)); m.b("cp0", 0, 37, 7, 22, 16.4, 1, ck); m.bone("cp1", "cp0", (0, 37.6, 7), (6, 0, 0)); m.b("cp1", 0, 22, 7, 24, 16, 1, ck.but(lift=.08)); m.r("cp1", 0, 10, 7, 25, 14, 0, fr, (4, 0, 0), piv=(0, 23, 7), name="cp2")
    m.bone("head", "root", (0, 62, 0)); m.bone("hd", "head", (0, 62, 0)) # his lanterns go round where a head should be
    for k in range(3):
        a = k * 2 * math.pi / 3; x, z = 17 * math.sin(a), 17 * math.cos(a); q = f"sku{k}"; m.bone(q, "hd", (x, 58, z), (0, math.degrees(a) + 180, 0)); m.b(q, x, 55, z, 7, 6.4, 7.4, bn); m.b(q, x, 53, z - .6, 5, 2.4, 5.6, bn.but(lift=-.06)); m.b(q, x - 1.8, 57, z - 3.6, 2, 2.2, .6, gl); m.b(q, x + 1.8, 57, z - 3.6, 2, 2.2, .6, gl); m.b(q, x, 55.4, z - 3.6, 1, 1.2, .5, vo); m.r(q, x, 61, z, 8, 10, 0, flame, (0, 0, 0), name=f"sf{k}"); m.r(q, x, 61, z, 8, 10, 0, flame, (0, 90, 0), name=f"sg{k}")
    for s, n in SIDES:
        m.r("chest", s * 12, 55, 0, 4, 12, 4, bn, (0, 0, s * -36)); m.r("chest", s * 9.4, 56, 2, 3, 8, 3, bn, (-20, 0, s * -20))
        m.bone(f"arm_{n}", "chest", (s * 11, 52, 0), (-16, 0, s * -14)); m.b(f"arm_{n}", s * 12.4, 39, 0, 6, 14, 7, ck); m.b(f"arm_{n}", s * 12.6, 49, 0, 10, 6, 11, ar); m.b(f"arm_{n}", s * 12.6, 48, 0, 10.6, 1.4, 11.6, gd); m.r(f"arm_{n}", s * 12.4, 30, 2.6, 8, 14, 0, fr2, (0, 0, 0), piv=(s * 12.4, 44, 2.6), name=f"slv_{n}")
        m.bone(f"fore_{n}", f"arm_{n}", (s * 12.4, 40, 0), (-34, 0, 0)); m.b(f"fore_{n}", s * 12.4, 28, 0, 6.4, 12.6, 7, ar); m.b(f"fore_{n}", s * 12.4, 34, 0, 7.4, 2, 8, gd); m.b(f"fore_{n}", s * 12.4, 23.4, 0, 5, 5, 5, bn)
    m.bone("scythe", "fore_r", (-12.4, 25.6, 0), (64, 0, 0)); m.b("scythe", -12.4, -6, 0, 2.4, 70, 2.4, Mat("bark", "darkwood", lift=.06)); m.b("scythe", -12.4, -9, 0, 4, 5, 4, gd); m.b("scythe", -12.4, 58, 0, 5, 8, 5, gd); m.b("scythe", -12.4, 60, -2.6, 3, 4, 1.4, gl)
    pr, y = "scythe", 62
    for i, (rx, L) in enumerate(((-72, 15), (-15, 14), (-19, 13), (-23, 11), (-26, 8))): q = f"edge{i}"; m.bone(q, pr, (-12.4, y, -2 if not i else -1), (rx, 0, 0)); m.b(q, -12.4, y - 1, -1, 2 - i * .25, L + 1, 8 - i * 1.3, ar.but(lift=.16)); m.b(q, -12.4, y - 1, 3.4 - i * .6, .9, L + 1, 2, gl); pr, y = q, y + L
    m.r("scythe", -12.4, 63, 3, 3, 9, 4, bn, (60, 0, 0))
    A = ["arm_r", "arm_l"]
    m.roles = dict(body="body", head="head", float=3.2, lean=7, breathe=["chest"], arms=[["arm_r", "fore_r"], ["arm_l", "fore_l"]], armAmp=9, chains=[dict(b=["sk0", "sk1", "sk2", "sk3"], ax=0, amp=5, f=1.6, lag=.8), dict(b=["sk0", "sk1", "sk2", "sk3"], ax=2, amp=4, f=1.2, lag=.8)], spins=[["hd", 1, 50]], springs=[[f"sk{i}", 36 - i * 2, 4.4, .6] for i in range(4)] + [["cp0", 42, 5, .8], ["cp1", 38, 4, .9], ["cp2", 36, 4, 1], ["slv_r", 45, 4, 1.1], ["slv_l", 45, 4, 1.1]])
    m.clip("reap", 2.5, [.7, 1.15, 1.8], {"arm_r.rx": "0:0 .48:-90 .7:-70i .95:-74 1.15:-80i 1.35:-90 1.62:-176 1.68:-180 1.8:-36i 2:-42 2.5:0", "arm_r.ry": "0:0 .48:80 .58:84 .72:-70i .95:-84o 1.15:70i 1.35:80o 1.62:0 2.5:0", "arm_l.rx": "0:0 .48:-70 .72:-60 1.15:-70 1.62:-150 1.8:-40i 2.5:0", "arm_l.ry": "0:0 .48:60 .72:-20 1.15:50 1.62:20 2.5:0", "fore_r.rx": "0:0 .48:-30 .7:10i 1.15:10i 1.62:-40 1.8:10i 2.5:0", "scythe.rz": "0:0 .48:80 1.35:80 1.62:0 2.5:0", "chest.ry": "0:0 .48:52 .58:54 .72:-50i .95:-56o 1.15:50i 1.35:54 1.62:0 2.5:0", "body.ry": "0:0 .48:26 .72:-24i 1.15:24i 1.62:0", "body.rx": "0:0 .48:-6 .72:12 1.15:12 1.62:-22 1.8:34i 2.05:28 2.5:0", "root.tz": "0:0 .48:4 .72:-7i 1.15:-12i 1.62:-5 1.8:-18i 2.5:0", "root.ty": "0:0 1.62:8 1.8:-3i 2.5:0", "hd.ty": "0:0 1.62:6 1.8:-10i 2.5:0"})
    m.clip("lanterns", 2.2, [.9, 1.15, 1.4], {"arm_l.rx": "0:0 .6:-130 .9:-84i 1.5:-80 2.2:0", "arm_l.rz": "0:0 .6:-30 .9:6 2.2:0", "fore_l.rx": "0:0 .6:-40 .9:20i 2.2:0", "chest.ry": "0:0 .6:-28 .9:24i 1.5:20 2.2:0", "hd.ry": "0:0 .8:200 1.5:920 2.2:1080", "hd.sx,hd.sz": "0:0 .8:-.3 .9:.5i 1.02:-.1 1.15:.5i 1.27:-.1 1.4:.5i 2.2:0", "hd.ty": "0:0 .8:5 1.5:4 2.2:0", "root.ty": "0:0 .8:4 1.5:3 2.2:0", "body.rx": "0:0 .6:-10 .9:8i 2.2:0", "wf0.sy,wf1.sy,wf2.sy": "0:0 .8:.5 1.5:.4 2.2:0"})
    m.clip("harvest", 2.8, [.9, 1.25, 1.6, 1.95], {"root.ry": "0:0 .6:80 .75:84 2.1:-1440l 2.4:-1470o 2.8:-1440", "arm_r.rz": "0:0 .6:76 2.1:80 2.8:0", "arm_r.rx": "0:0 .6:-10 2.1:-4 2.8:0", "scythe.rx": "0:0 .6:20 2.1:24 2.8:0", "scythe.rz": "0:0 .6:86 2.1:86 2.8:0", "arm_l.rz": "0:0 .6:-76 2.1:-80 2.8:0", "chest.rx": "0:0 .6:10 2.1:14 2.8:0", "root.ty": "0:0 .6:-4 1.2:5 2.1:6 2.8:0", "hd.sx,hd.sz": "0:0 .6:-.2 1.2:.9 2.1:.9 2.8:0"})
    m.clip("grave", 1.2, [.55], {"root.sx,root.sz": "0:0 .3:.1 .52:-.95i .62:-.95 .8:.1o 1.1:0", "root.sy": "0:0 .3:.1 .52:-.9i .62:-.9 .8:.08o 1.1:0", "root.ty": "0:0 .52:-20i .62:-20 .8:3o 1.1:0"})
    m.clip("roar", 2.3, [.8], {"chest.rx": "0:0 .4:20 .8:-24b 1.7:-20 2.3:0", "arm_r.rz": "0:0 .4:-10 .8:60b 1.7:54 2.3:0", "arm_l.rz": "0:0 .4:10 .8:-76b 1.7:-68 2.3:0", "arm_r.rx,arm_l.rx": "0:0 .4:-50 .8:-26 2.3:0", "wf0.sx,wf0.sy,wf1.sx,wf1.sy,wf2.sx,wf2.sy": "0:0 .6:-.4 .8:1.1b 1.7:.9 2.3:0", "hd.sx,hd.sz": "0:0 .6:-.5 .8:.8b 1.7:.7 2.3:0", "hd.ty": "0:0 .6:-8 .8:8b 1.7:7 2.3:0", "root.ty": "0:0 .8:5 1.7:4 2.3:0", "root.rz": "0:0 .8:3 .9:-3 1:3 1.1:-3 1.2:3 1.3:-3 1.4:0"})
    m.clip("rise", 3.2, [2.1], {"root.ty": "0:-66 1.8:4 2.4:0", "root.sx,root.sz": "0:-.9 1.4:-.2 2.1:.1b 2.5:0", "chest.rx": "0:50 1.6:44 2.15:-20b 3.2:0", "arm_r.rx": "0:-160 1.6:-170 2.15:-10i 3.2:0", "arm_l.rx": "0:-60 1.6:-60 2.15:-10b 3.2:0", "arm_l.rz": "0:0 1.7:0 2.15:-74b 2.8:-66 3.2:0", "hd.sx,hd.sy,hd.sz": "0:-.96 1.8:-.96 2.2:.4b 2.7:0", "wf0.sy,wf1.sy,wf2.sy": "0:-.95 1.9:-.95 2.2:1b 3.2:0", "scythe.rx": "0:-30 1.6:-30 2.15:10i 3.2:0"})
    m.clip("death", 3.6, [], {"wf0.sy,wf1.sy,wf2.sy": "0:0 .4:1.2 1.6:.2 2.4:-.95i", "wf0.sx,wf1.sx,wf2.sx": "0:0 .4:.4 2.4:-.9i", "chest.rx": "0:0 .5:-30 1.6:-24 2.5:20i", "root.ty": "0:0 .8:8 1.8:9 2.6:-27i 2.75:-24 2.9:-27", "root.rx": "0:0 1.8:-6 2.6:-76i 2.75:-72 2.9:-76", "root.tz": "0:0 1.8:0 2.6:14i", "arm_r.rz": "0:0 .5:70b 1.8:60 2.5:30i", "arm_l.rz": "0:0 .5:-80b 1.8:-70 2.5:-30i", "hd.ty": "0:0 .5:6 1.6:4 2.5:-30i", "hd.sx,hd.sz": "0:0 .5:.6 1.6:.3 2.5:-.3", "root.rz": "0:0 .8:5 1.2:-5 1.6:4 2.2:0", "scythe.rz": "0:0 1.8:0 2.6:60i"})
    m.save()
