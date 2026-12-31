"""The five realm bosses and the last one."""
from core import *
from wild1 import biped_legs, quad_legs


def roar_up(m, head, chest, jaw=None, arms=(), len_=2.2):
    t = {f"{head}.rx": f"0:0 .4:20 .75:-30b 1.6:-26 {len_}:0", f"{chest}.rx": f"0:0 .4:14 .75:-14b 1.6:-11 {len_}:0", f"{head}.rz": f"0:0 .8:3 .9:-3 1:3 1.1:-3 1.2:3 1.3:-3 1.4:2 {len_}:0"}
    if jaw: t[f"{jaw}.rx"] = f"0:0 .4:0 .75:44b 1.6:40 {len_}:0"
    for a in arms: s = -1 if a.endswith("_r") else 1; t[f"{a}.rz"] = f"0:0 .4:{s*10} .75:{-s*58}b 1.6:{-s*50} {len_}:0"; t[f"{a}.rx"] = f"0:0 .4:-40 .8:-20 {len_}:0"
    m.clip("roar", len_, [.78], t)


@creature
def eldroot():
    """Eldroot, the Walking Grove: a hollow ancient tree on root legs."""
    m = M("eldroot", (3.0, 5.6), walk=.42, boss=1)
    bk = Mat("bark", "bark", lift=.02); ms = Mat("leaf", "moss"); lf = Mat("leaf", "leaf", lift=.05); gl = Mat("glow", "green", "lime"); mossy = Mat("bark", "bark", top=ms, topd=4)
    m.bone("body", "root", (0, 26, 0)); m.b("body", 0, 22, 0, 24, 14, 20, bk); m.b("body", 0, 20, 0, 27, 5, 23, mossy)
    m.bone("chest", "body", (0, 34, 0), (6, 0, 0)); m.b("chest", 0, 34, 0, 28, 22, 22, mossy); m.b("chest", 0, 38, -11.2, 11, 13, 1.4, Mat("flat", "void")); m.b("chest", 0, 41, -10.6, 6, 7, 3, gl)
    for x in (-5, 5): m.r("chest", x, 38, -11.6, 2, 14, 2, bk.but(lift=.1), (0, 0, x * -1.6))
    for i, (x, y, z, a) in enumerate(((-15, 40, -4, 70), (15, 46, 2, -70), (-14, 50, 6, 50), (10, 38, 11, 0))): m.r("chest", x, y, z, 7, 2.4, 7, Mat("hide", "mush"), (0, 30, a * .2))
    m.bone("head", "chest", (0, 56, -3), (-4, 0, 0)); m.b("head", 0, 55, -5, 18, 16, 16, bk.but(lift=.05)); m.b("head", 0, 66, -8, 20, 4, 12, bk.but(lift=.1)); m.r("head", 0, 58, -14, 4, 8, 4, bk.but(lift=.12), (-16, 0, 0))
    m.bone("jaw", "head", (0, 58, -5)); m.b("jaw", 0, 50, -7, 16, 8, 13, bk.but(lift=-.04)); 
    for i, x in enumerate((-6, -2, 2, 6)): m.r("jaw", x, 57, -13, 2, 4 + i % 2 * 2, 1.6, Mat("bone", "cream", lift=-.1), (0, 0, x)); 
    m.r("jaw", 0, 38, -13, 14, 13, 0, plane(p_fringe, "moss"), (0, 0, 0), piv=(0, 51, -13), name="beard"); m.r("jaw", 0, 40, -10, 18, 11, 0, plane(p_fringe, "leaf"), (6, 0, 0), piv=(0, 51, -10), name="beard2")
    for s, n in SIDES:
        m.b("head", s * 4.6, 62, -13.6, 4, 3, 1.4, gl); m.bone(f"br_{n}", "head", (s * 6, 69, -4), (0, 0, s * 34)); m.b(f"br_{n}", s * 6, 68, -4, 4, 20, 4, bk.but(lift=.08)); m.bone(f"br2_{n}", f"br_{n}", (s * 6, 80, -4), (-10, 0, s * 38)); m.b(f"br2_{n}", s * 6, 79, -4, 3, 16, 3, bk.but(lift=.1)); m.r(f"br_{n}", s * 6, 78, -4, 3, 13, 3, bk.but(lift=.1), (-30, 0, s * -34))
        m.b(f"br_{n}", s * 6, 86, -4, 15, 9, 15, lf); m.b(f"br2_{n}", s * 6, 91, -4, 13, 10, 13, lf.but(lift=.1)); 
        for i, (x, y, z, ry) in enumerate(((0, 78, -11.4, 0), (0, 78, 3.4, 0), (7.4, 78, -4, 90))): m.r(f"br_{n}", s * 6 + x * s, y, z, 14, 8, 0, plane(p_fringe, "leaf"), (0, ry, 0), piv=(s * 6 + x * s, 86.4, z), name=f"dr{i}_{n}")
        m.bone(f"arm_{n}", "chest", (s * 15, 52, 0), (0, 0, s * -10)); m.b(f"arm_{n}", s * 18, 32, 0, 9, 22, 10, bk.but(lift=.04)); m.b(f"arm_{n}", s * 18, 48, 0, 13, 9, 14, mossy); m.r(f"arm_{n}", s * 20, 56, 2, 5, 9, 5, bk, (-20, 0, s * -30))
        m.bone(f"fore_{n}", f"arm_{n}", (s * 18, 33, 0), (-20, 0, 0)); m.b(f"fore_{n}", s * 18, 12, 0, 12, 22, 13, mossy); m.b(f"fore_{n}", s * 18, 18, -6.8, 4, 9, .8, gl)
        for k, (x, z) in enumerate(((-4, -4), (0, -5.4), (4, -4), (0, 4))): m.bone(f"fg{k}_{n}", f"fore_{n}", (s * 18 + x, 13, z), (-10 if z < 0 else 20, 0, x * 2)); m.b(f"fg{k}_{n}", s * 18 + x, 4, z, 3, 9.6, 3, bk.but(lift=.1))
        m.bone(f"leg_{n}", "root", (s * 8, 24, 0)); m.b(f"leg_{n}", s * 8, 11, 0, 10, 14, 11, bk); m.bone(f"shin_{n}", f"leg_{n}", (s * 8, 12, 0)); m.b(f"shin_{n}", s * 8, 0, 0, 13, 12.6, 14, mossy)
        for k, a in enumerate((-50, -10, 30, 150)): m.r(f"shin_{n}", s * 8, 0, 0, 3.4, 3.4, 13, bk.but(lift=.05), (8, a * s, 0), piv=(s * 8, 2.4, 0))
    A = ["arm_r", "arm_l"]
    m.roles = dict(body="body", head="head", jaw="jaw", legs=biped_legs(26, 34, .5), arms=[["arm_r", "fore_r"], ["arm_l", "fore_l"]], armAmp=18, bob=2.4, lean=3, breathe=["chest"], springs=[["beard", 40, 4, 1], ["beard2", 34, 4, 1], ["br_r", 90, 7, .4], ["br_l", 90, 7, .4], ["br2_r", 80, 6, .5], ["br2_l", 80, 6, .5]] + [[f"dr{i}_{n}", 45, 4, 1] for i in range(3) for s, n in SIDES])
    m.clip("slam", 2.0, [1.1], {"arm_r.rx,arm_l.rx": "0:0 .7:-158 .94:-166 1.1:-22i 1.25:-34o 1.5:-26 2:0", "fore_r.rx,fore_l.rx": "0:0 .7:-24 1.1:6i 2:0", "chest.rx": "0:0 .7:-20 .94:-23 1.1:34i 1.3:27 2:0", "head.rx": "0:0 .7:-10 1.1:-22i 2:0", "root.ty": "0:0 .4:-3 .8:4 1.1:-5i 1.3:-3 2:0", "jaw.rx": "0:0 .7:26 1.1:36 1.6:0", "leg_r.rx,leg_l.rx": "0:0 .8:8 1.1:-26i 2:0", "shin_r.rx,shin_l.rx": "0:0 1.1:36i 2:0"})
    m.clip("sweep", 1.8, [.9], {"arm_r.rx": "0:0 .6:-70 .9:-74i 2:0".replace("2:0", "1.8:0"), "arm_r.ry": "0:0 .6:70 .75:74 .92:-74i 1.1:-84o 1.8:0", "arm_r.rz": "0:0 .6:40 .92:0i 1.8:0", "chest.ry": "0:0 .6:44 .75:47 .92:-46i 1.1:-52o 1.8:0", "body.ry": "0:0 .6:14 .92:-18i 1.8:0", "chest.rx": "0:0 .92:14i 1.8:0", "head.ry": "0:0 .6:-34 .92:30i 1.8:0", "arm_l.rx": "0:0 .6:26 .95:-20 1.8:0", "jaw.rx": "0:0 .6:20 .9:32 1.8:0"})
    m.clip("roots", 2.2, [1.0, 1.25, 1.5], {"arm_r.rx,arm_l.rx": "0:0 .7:-70 1:-10i 1.6:-14 2.2:0", "fore_r.rx,fore_l.rx": "0:0 .7:-60 1:4i 1.6:0 2.2:0", "body.rx": "0:0 .7:-8 1:30i 1.6:28 2.2:0", "chest.rx": "0:0 .7:-8 1:24i 1.6:22 2.2:0", "root.ty": "0:0 .7:2 1:-7i 1.6:-7 2.2:0", "head.rx": "0:0 1:-34i 1.6:-34 2.2:0", "leg_r.rx,leg_l.rx": "0:0 1:-34i 1.6:-34 2.2:0", "shin_r.rx,shin_l.rx": "0:0 1:50i 1.6:50 2.2:0"})
    m.clip("spores", 2.0, [.9, 1.15, 1.4], {"head.ry": "0:0 .5:-30 .9:30 1.15:-30 1.4:30 2:0", "head.rx": "0:0 .5:-20 1.5:-16 2:0", "chest.ry": "0:0 .5:12 .9:-14 1.15:14 1.4:-14 2:0", "arm_r.rz": "0:0 .6:50 1.5:46 2:0", "arm_l.rz": "0:0 .6:-50 1.5:-46 2:0", "jaw.rx": "0:0 .6:40 1.5:36 2:0"})
    roar_up(m, "head", "chest", "jaw", A)
    m.clip("rise", 3.0, [2.2], {"root.ty": "0:-70 .4:-66 1.7:-6 2.1:3b 2.4:0", "arm_r.rx,arm_l.rx": "0:-150 1.4:-160 2.2:-20i 3:0", "chest.rx": "0:30 1.6:20 2.2:-14b 3:0", "head.rx": "0:30 1.8:20 2.3:-26b 3:0", "jaw.rx": "0:0 1.9:0 2.3:40b 3:0", "root.rz": "0:0 .5:3 .8:-3 1.1:3 1.4:-3 1.8:0"})
    m.clip("death", 3.6, [], {"arm_r.rx,arm_l.rx": "0:0 .5:-90o 1.2:-60 2:-20i", "chest.rx": "0:0 .5:-20 1.2:-14 2:42i 2.2:36", "head.rx": "0:0 .5:-34 1.4:-30 2.1:40i", "head.rz": "0:0 .5:0 .7:6 .9:-6 1.1:6 1.4:0", "jaw.rx": "0:0 .5:46 1.4:40 2.2:10", "root.ty": "0:0 1.4:-2 2:-12i 2.2:-10 2.4:-12", "leg_r.rx,leg_l.rx": "0:0 1.4:-10 2:-64i", "shin_r.rx,shin_l.rx": "0:0 1.4:16 2:90i", "root.rz": "0:0 1.4:0 2:6i"})
    m.save()


@creature
def skarn():
    """Skarn, the Avalanche King: a horned ice giant with a glacier maul."""
    m = M("skarn", (2.4, 5.0), walk=.5, boss=1)
    fu = Mat("fur", "fur_white"); sk = Mat("hide", "ice", lift=-.06); ic = Mat("ice", "ice", "cyan", gi=.6); ar = Mat("metal", "steel"); gd = Mat("metal", "gold", lift=-.08); dk = Mat("fur", "fur_grey", lift=-.04)
    m.bone("body", "root", (0, 24, 0)); m.b("body", 0, 21, 0, 18, 9, 13, dk); m.b("body", 0, 20, 0, 20, 4, 15, gd); m.b("body", 0, 20.4, -7.6, 6, 6, 1.6, ic)
    for x, z, w, nme in ((0, -7.8, 10, "lf"), (0, 7.8, 16, "lb")): m.r("body", x, 7, z, w, 14, 0, plane(p_fringe, "fur_grey"), (0, 0, 0), piv=(x, 21, z), name=nme)
    m.bone("chest", "body", (0, 30, 0), (10, 0, 0)); m.b("chest", 0, 29, 0, 24, 20, 17, sk); m.b("chest", 0, 41, 1, 32, 12, 21, fu); m.b("chest", 0, 34, 9, 24, 12, 4, fu); m.b("chest", 0, 33, -8.8, 12, 7, 1, sk.but(lift=.06))
    for x, z, h, rx, rz in ((-10, 6, 13, -20, 26), (10, 6, 12, -20, -26), (-4, 9, 15, -30, 8), (4, 9, 14, -30, -8), (-14, 2, 9, -6, 40), (14, 2, 9, -6, -40)): m.r("chest", x, 51, z, 5, h, 5, ic, (rx, 0, rz))
    m.bone("head", "chest", (0, 49, -9), (-10, 0, 0)); m.b("head", 0, 46, -15, 14, 13, 13, sk.but(lift=.04)); m.b("head", 0, 55, -15, 16, 6, 15, fu); m.b("head", 0, 54, -21.8, 13, 2.6, 2, sk.but(lift=.1)); m.b("head", 0, 57.4, -15, 17, 3, 16, gd); m.r("head", 0, 60, -21, 4, 8, 3, ic, (-10, 0, 0))
    m.bone("jaw", "head", (0, 48.4, -12)); m.b("jaw", 0, 43, -16, 12, 6, 11, sk); m.r("jaw", 0, 31, -20, 13, 14, 2, fu, (0, 0, 0), piv=(0, 45, -20), name="beard"); m.r("jaw", 0, 24, -19.6, 10, 9, 0, plane(p_fringe, "snow"), (0, 0, 0), piv=(0, 32, -19.6), name="b2"); m.bones["b2"]["p"] = "beard"
    for s, n in SIDES:
        m.b("jaw", s * 4.4, 47, -21.4, 2, 5, 2, Mat("bone", "bone")); m.b("head", s * 3.6, 51.4, -21.6, 3, 2, 1, Mat("glow", "cyan", "cyan"))
        m.bone(f"h1_{n}", "head", (s * 7, 55, -14), (0, 0, s * 74)); m.b(f"h1_{n}", s * 7, 54, -14, 6, 12, 6, Mat("bone", "sand")); m.bone(f"h2_{n}", f"h1_{n}", (s * 7, 65, -14), (-20, 0, s * -50)); m.b(f"h2_{n}", s * 7, 64, -14, 5, 11, 5, Mat("bone", "sand", lift=.06)); m.bone(f"h3_{n}", f"h2_{n}", (s * 7, 74, -14), (-20, 0, s * -34)); m.b(f"h3_{n}", s * 7, 73.6, -14, 3.4, 9, 3.4, ic)
        m.bone(f"arm_{n}", "chest", (s * 16, 46, 0), (0, 0, s * -8)); m.b(f"arm_{n}", s * 19, 28, 0, 10, 20, 11, sk); m.b(f"arm_{n}", s * 19.6, 42, 0, 13, 9, 15, fu.but(lift=.04)); m.r(f"arm_{n}", s * 23, 49, 0, 4, 9, 4, ic, (0, 0, s * -24)); m.bone(f"fore_{n}", f"arm_{n}", (s * 19, 29, 0), (-24, 0, 0)); m.b(f"fore_{n}", s * 19, 12, 0, 11, 18, 12, fu); m.b(f"fore_{n}", s * 19, 16, 0, 12, 5, 13, gd); m.b(f"fore_{n}", s * 19, 7, 0, 9, 6, 10, sk)
        m.bone(f"leg_{n}", "root", (s * 6, 22, 0)); m.b(f"leg_{n}", s * 6.4, 10, 0, 9, 13, 10, dk); m.bone(f"shin_{n}", f"leg_{n}", (s * 6.4, 11, 0)); m.b(f"shin_{n}", s * 6.4, 2, 0, 9, 10, 10, fu); m.b(f"shin_{n}", s * 6.4, 0, -2, 10, 3.6, 14, sk)
    m.bone("maul", "fore_r", (-19, 10, 0), (70, 0, 0)); m.b("maul", -19, -14, 0, 3, 58, 3, Mat("bark", "darkwood")); m.b("maul", -19, 40, 0, 17, 17, 28, ic); m.b("maul", -19, 43, 0, 18.4, 11, 10, ar); m.b("maul", -19, 45, 0, 19.4, 6, 5, gd)
    for z, x in ((-15, -5), (-15, 4), (15, 0)): m.r("maul", -19 + x, 48, z, 4, 9, 4, ic, (-90 if z < 0 else 90, 0, x * 3))
    A = ["arm_r", "arm_l"]
    m.roles = dict(body="body", head="head", jaw="jaw", legs=biped_legs(28, 36, .52), arms=[["arm_r", "fore_r"], ["arm_l", "fore_l"]], armAmp=16, bob=2.2, lean=4, breathe=["chest"], springs=[["beard", 50, 5, .9], ["b2", 40, 4, 1], ["lf", 40, 4, 1.2], ["lb", 40, 4, 1.2]])
    m.clip("maul", 2.0, [1.06], {"arm_r.rx": "0:0 .66:-166 .92:-174 1.06:-34i 1.2:-42o 1.5:-36 2:0", "arm_l.rx": "0:0 .66:-150 .92:-156 1.06:-40i 2:0", "arm_l.ry": "0:0 .66:30 1.06:36 2:0", "fore_r.rx": "0:0 .66:-44 1.06:0i 2:0", "maul.rx": "0:0 .66:-34 .92:-38 1.06:18i 2:0", "chest.rx": "0:0 .66:-22 .92:-25 1.06:36i 1.25:29 2:0", "root.ty": "0:0 .4:-3 .8:4 1.06:-5i 1.25:-3 2:0", "root.tz": "0:0 .7:6 1.06:-9i 2:0", "jaw.rx": "0:0 .7:30 1.06:40 1.5:0", "head.rx": "0:0 1.06:-24i 2:0", "leg_l.rx": "0:0 .7:-30 1.06:-40i 2:0", "shin_l.rx": "0:0 .7:40 1.06:30i 2:0", "leg_r.rx": "0:0 1.06:26i 2:0"})
    m.clip("whirl", 2.8, [.9, 1.3, 1.7, 2.1], {"root.ry": "0:0 .6:70 .75:74 2.2:-1440l 2.5:-1480o 2.8:-1440", "arm_r.rz": "0:0 .6:80 2.2:84 2.8:0", "arm_r.rx": "0:0 .6:-20 2.2:-10 2.8:0", "maul.rx": "0:0 .6:16 2.2:20 2.8:0", "arm_l.rz": "0:0 .6:-60 2.2:-70 2.8:0", "chest.rx": "0:0 .6:16 2.2:12 2.8:0", "root.ty": "0:0 .6:-4 .9:0 2.2:-1 2.8:0", "jaw.rx": "0:0 .8:36 2.2:30 2.8:0"})
    m.clip("boulder", 2.2, [1.2], {"arm_l.rx": "0:0 .4:30 .8:-176 1:-184 1.2:-50i 1.35:-40 2.2:0", "fore_l.rx": "0:0 .4:-10 .8:-50 1.2:10i 2.2:0", "chest.ry": "0:0 .8:-40 1:-44 1.2:42i 2.2:0", "chest.rx": "0:0 .4:26 .8:-18 1.2:26i 2.2:0", "root.tz": "0:0 .8:5 1.2:-6i 2.2:0", "body.rx": "0:0 .4:10 .8:-6 2.2:0", "leg_r.rx": "0:0 .8:-24 1.2:-34i 2.2:0", "head.ry": "0:0 .8:36 1.2:-34i 2.2:0", "jaw.rx": "0:0 1:20 1.2:40 2.2:0"})
    m.clip("leap", 2.0, [1.2], {"root.ty": "0:0 .45:-8 .55:-9 .7:0o", "root.sy": "0:0 .55:-.08 .7:.06o 1.1:0 1.22:-.1i 1.5:0", "leg_r.rx,leg_l.rx": "0:0 .5:-50 .75:30o 1.1:-30 1.22:-50i 2:0", "shin_r.rx,shin_l.rx": "0:0 .5:80 .75:20 1.1:20 1.22:80i 2:0", "arm_r.rx,arm_l.rx": "0:0 .5:40 .8:-170o 1.05:-174 1.2:-30i 1.4:-40 2:0", "chest.rx": "0:0 .5:26 .8:-24 1.05:-24 1.2:36i 2:0", "maul.rx": "0:0 .8:-20 1.2:16i 2:0", "jaw.rx": "0:0 .8:40 1.3:44 2:0"})
    roar_up(m, "head", "chest", "jaw", A)
    m.clip("rise", 3.0, [1.4], {"root.ty": "0:90 1.35:0i 1.45:-10o 2:-6 2.6:0", "leg_r.rx,leg_l.rx": "0:-20 1.3:-30 1.45:-64i 2:-50 2.6:0", "shin_r.rx,shin_l.rx": "0:20 1.45:96i 2:80 2.6:0", "chest.rx": "0:-20 1.3:-24 1.45:46i 2:34 2.5:-10 3:0", "arm_r.rx,arm_l.rx": "0:-160 1.3:-170 1.45:-20i 2.2:-14 3:0", "head.rx": "0:0 1.45:-10 2:20 2.5:-24 3:0", "jaw.rx": "0:30 1.4:44 2:0 2.5:40 3:0"})
    m.clip("death", 3.4, [], {"root.ty": "0:0 .8:-11i 1:-10 2:-11 2.7:-16i", "leg_r.rx": "0:0 .8:-80i", "shin_r.rx": "0:0 .8:96i", "leg_l.rx": "0:0 .8:20i", "shin_l.rx": "0:0 .8:70i", "chest.rx": "0:0 .3:-16 .85:26i 1.4:14 1.8:10 2.6:62i 2.8:56", "head.rx": "0:0 .4:-26 1.4:-20 2.6:30i", "arm_r.rx": "0:0 .8:-50 2.6:-30i", "arm_l.rx": "0:0 .8:-10 1.6:-60 2.6:-40i", "jaw.rx": "0:0 .4:40 1.4:20 2.6:30", "root.rz": "0:0 2.6:8i"})
    m.save()


@creature
def khepra():
    """Khepra, the Sun Tyrant: a winged sphinx with a sun disc."""
    m = M("khepra", (3.2, 4.4), walk=.55, boss=1, ground=1)
    fu = Mat("fur", "sand"); gd = Mat("metal", "gold", lift=.04); tl = Mat("chitin", "teal", band=4); sun = Mat("glow", "gold", "gold"); mask = Mat("metal", "gold", lift=.12)
    m.bone("body", "root", (0, 24, 12)); m.b("body", 0, 17, 12, 17, 15, 20, fu); m.b("body", 0, 20, 8, 18, 12, 4, gd)
    m.bone("chest", "body", (0, 26, 0)); m.b("chest", 0, 15, -6, 20, 20, 17, fu.but(lift=.04)); m.b("chest", 0, 22, -14.8, 16, 13, 2, tl); m.b("chest", 0, 31, -10, 20.6, 5, 10, gd); m.b("chest", 0, 25, -16, 6, 6, 1.4, sun)
    m.bone("neck", "chest", (0, 33, -10), (8, 0, 0)); m.b("neck", 0, 30, -11, 11, 12, 10, fu.but(lift=.05))
    m.bone("head", "neck", (0, 42, -11), (-8, 0, 0)); m.b("head", 0, 40, -14, 13, 14, 12, mask); m.b("head", 0, 43, -20.6, 3, 4, 1.6, mask.but(lift=.16)); m.b("head", 0, 40.6, -20.4, 6, 1.6, .8, Mat("flat", "void")); m.b("head", 0, 52, -13, 18, 6, 14, tl); m.b("head", 0, 42, -7, 20, 14, 4, tl); m.b("head", 0, 54, -20.4, 4, 5, 2, gd); m.r("head", 0, 33, -18, 3, 8, 3, tl, (-8, 0, 0), piv=(0, 41, -18), name="goat")
    for s, n in SIDES:
        m.b("head", s * 3.2, 46.4, -20.4, 3.4, 1.8, .8, sun); m.r("head", s * 8.6, 27, -10, 5, 18, 4, tl, (0, 0, 0), piv=(s * 8.6, 45, -10), name=f"nm_{n}"); m.b(f"nm_{n}", s * 8.6, 26, -10, 5.4, 2, 4.4, gd)
        m.r("head", s * 6, 58, -10, 3, 12, 2, gd, (0, 0, s * 26)); 
        m.bone(f"w1_{n}", "chest", (s * 9, 33, -2), (0, s * 14, s * 10)); m.b(f"w1_{n}", s * 20, 31.6, -2, 24, 3.4, 3.4, gd); m.b(f"w1_{n}", s * 20, 33, 10, 24, 0, 22, plane(p_feather, "gold")); m.b(f"w1_{n}", s * 20, 33.6, 5, 24, 0, 13, plane(p_feather, "teal"))
        m.bone(f"w2_{n}", f"w1_{n}", (s * 31.6, 33, -2), (0, s * -12, 0)); m.b(f"w2_{n}", s * 45, 32, -2, 28, 2.4, 2.4, gd); m.b(f"w2_{n}", s * 45, 33, 11, 28, 0, 24, plane(p_feather, "gold")); m.b(f"w2_{n}", s * 45, 33.6, 5, 28, 0, 12, plane(p_feather, "sunred"))
        for p, z, y in (("f", -7, 20), ("b", 18, 22)):
            m.bone(f"{p}leg_{n}", "chest" if p == "f" else "body", (s * 7, y, z)); m.b(f"{p}leg_{n}", s * 7.6, 9, z, 8, 14, 9 if p == "f" else 12, fu); m.bone(f"{p}shin_{n}", f"{p}leg_{n}", (s * 7.6, 10, z)); m.b(f"{p}shin_{n}", s * 7.6, 1, z + (0 if p == "f" else 1.4), 6, 10, 6.4, fu.but(lift=-.04)); m.b(f"{p}shin_{n}", s * 7.6, 5, z + (0 if p == "f" else 1.4), 7, 3, 7.4, gd); m.b(f"{p}shin_{n}", s * 7.6, 0, z - 2, 8, 3.4, 10, fu.but(lift=.05))
            for x in (-2.4, 0, 2.4): m.b(f"{p}shin_{n}", s * 7.6 + x, 0, z - 7.6, 1.4, 1.8, 2, Mat("bone", "basalt"))
    pr, z = "body", 21
    for i in range(5): q = f"t{i}"; m.bone(q, pr, (0, 28, z), ((-30, 20, 24, 20, 10)[i], 0, 0)); m.b(q, 0, 26.6, z + 3.6, 3, 3, 8, fu if i < 4 else gd); pr, z = q, z + 7
    m.b(pr, 0, 25.4, z + 2, 5, 5, 6, sun)
    m.bone("disc", "chest", (0, 56, 6)); m.bone("ds", "disc", (0, 56, 6)); m.b("ds", 0, 46, 6, 20, 20, 2, gd); m.b("ds", 0, 49, 6, 14, 14, 3, sun)
    for k in range(8): a = k * 45; m.r("ds", 0, 66, 6, 4, 7, 1.4, sun if k % 2 else gd, (0, 0, a), piv=(0, 56, 6))
    m.roles = dict(body="body", head="head", neck="neck", legs=quad_legs(.52, 30, 40), bob=1.7, lean=0, breathe=["chest"], wings=[dict(b=[f"w1_{n}", f"w2_{n}"], side=s, amp=34, f=5, fold=58) for s, n in SIDES], chains=[dict(b=[f"t{i}" for i in range(5)], amp=9, f=1.6, lag=.7)], spins=[["ds", 2, 24]], springs=[["nm_r", 60, 5, .9], ["nm_l", 60, 5, .9], ["goat", 70, 5, .8]] + [[f"t{i}", 45, 5, .5] for i in range(5)])
    m.clip("claw", 1.7, [.7, 1.1], {"fleg_r.rx": "0:0 .45:-110 .55:-114 .7:-16i 1.1:10 1.7:0", "fleg_l.rx": "0:0 .7:20 .92:-112 .98:-114 1.1:-16i 1.7:0", "fshin_r.rx": "0:0 .45:50 .7:-6i 1.7:0", "fshin_l.rx": "0:0 .92:50 1.1:-6i 1.7:0", "root.rz": "0:0 .5:-8 .72:10i .95:9 1.1:-10i 1.7:0", "body.rx": "0:0 .45:-14 .7:6i .92:-12 1.1:6i 1.7:0", "neck.rx": "0:0 .45:-6 .7:14 1.7:0", "head.rz": "0:0 .5:10 .9:-10 1.7:0", "root.tz": "0:0 .45:3 .7:-5i 1.1:-9i 1.7:0"})
    m.clip("sunfall", 2.4, [1.1, 1.4, 1.7], {"root.rx": "0:0 .7:-24 1.8:-22 2.4:0", "root.ty": "0:0 .7:4 1.8:4 2.4:0", "bleg_r.rx,bleg_l.rx": "0:0 .7:24 1.8:22 2.4:0", "fleg_r.rx,fleg_l.rx": "0:0 .7:-50 1.8:-46 2.4:0", "fshin_r.rx,fshin_l.rx": "0:0 .7:60 1.8:56 2.4:0", "w1_r.ry": "0:0 .7:-58 1.8:-58 2.4:0", "w1_l.ry": "0:0 .7:58 1.8:58 2.4:0", "w2_r.ry": "0:0 .7:86 1.8:86 2.4:0", "w2_l.ry": "0:0 .7:-86 1.8:-86 2.4:0", "w1_r.rz": "0:0 .7:34 1.8:40 2.4:0", "w1_l.rz": "0:0 .7:-34 1.8:-40 2.4:0", "disc.sx,disc.sy,disc.sz": "0:0 .7:.4 1.1:.7b 1.25:.5 1.4:.7 1.55:.5 1.7:.7 2.4:0", "disc.ty": "0:0 .8:14 1.8:14 2.4:0", "head.rx": "0:0 .7:-10 2.4:0"})
    m.clip("pounce", 1.9, [1.1], {"root.ty": "0:0 .45:-6 .55:-7 .7:0o", "root.rx": "0:0 .5:8 .75:-22o 1.1:18i 1.4:0", "fleg_r.rx,fleg_l.rx": "0:0 .5:26 .75:-90o 1.1:-10i 1.9:0", "bleg_r.rx,bleg_l.rx": "0:0 .5:-34 .75:56o 1.1:-10 1.9:0", "w1_r.ry": "0:0 .5:0 .7:-50 1.2:-50 1.9:0", "w1_l.ry": "0:0 .5:0 .7:50 1.2:50 1.9:0", "w2_r.ry": "0:0 .7:80 1.2:80 1.9:0", "w2_l.ry": "0:0 .7:-80 1.2:-80 1.9:0", "w1_r.rz": "0:0 .6:50 .8:-30 1:20 1.9:0", "w1_l.rz": "0:0 .6:-50 .8:30 1:-20 1.9:0"})
    m.clip("gale", 2.2, [.9, 1.3, 1.7], {"w1_r.ry": "0:0 .5:-56 1.8:-56 2.2:0", "w1_l.ry": "0:0 .5:56 1.8:56 2.2:0", "w2_r.ry": "0:0 .5:86 1.8:86 2.2:0", "w2_l.ry": "0:0 .5:-86 1.8:-86 2.2:0", "w1_r.rz": "0:0 .7:50 .9:-34i 1.1:50 1.3:-34i 1.5:50 1.7:-34i 2.2:0", "w1_l.rz": "0:0 .7:-50 .9:34i 1.1:-50 1.3:34i 1.5:-50 1.7:34i 2.2:0", "w2_r.rz": "0:0 .74:24 .96:-30 1.14:24 1.36:-30 1.54:24 1.76:-30 2.2:0", "w2_l.rz": "0:0 .74:-24 .96:30 1.14:-24 1.36:30 1.54:-24 1.76:30 2.2:0", "neck.rx": "0:0 .6:14 1.8:14 2.2:0", "body.rx": "0:0 .6:-6 1.8:-6 2.2:0"})
    m.clip("roar", 2.2, [.8], {"neck.rx": "0:0 .4:18 .8:-26b 1.6:-22 2.2:0", "head.rx": "0:0 .4:14 .8:-16b 1.6:-14 2.2:0", "w1_r.ry": "0:0 .4:0 .8:-60 1.6:-60 2.2:0", "w1_l.ry": "0:0 .8:60 1.6:60 2.2:0", "w2_r.ry": "0:0 .8:86 1.6:86 2.2:0", "w2_l.ry": "0:0 .8:-86 1.6:-86 2.2:0", "w1_r.rz": "0:0 .8:30 1.6:34 2.2:0", "w1_l.rz": "0:0 .8:-30 1.6:-34 2.2:0", "disc.sx,disc.sy,disc.sz": "0:0 .8:.6b 1.6:.5 2.2:0", "head.rz": "0:0 .9:3 1:-3 1.1:3 1.2:-3 1.3:3 1.4:-3 2.2:0"})
    m.clip("rise", 3.0, [2.0], {"root.ty": "0:-60 1.5:-4 2:3b 2.4:0", "root.ry": "0:-180 1.8:0", "w1_r.ry": "0:0 1.4:0 2:-60b 2.6:-50 3:0", "w1_l.ry": "0:0 1.4:0 2:60b 2.6:50 3:0", "w2_r.ry": "0:0 2:86 2.6:80 3:0", "w2_l.ry": "0:0 2:-86 2.6:-80 3:0", "w1_r.rz": "0:0 2:40 3:0", "w1_l.rz": "0:0 2:-40 3:0", "neck.rx": "0:30 1.6:24 2:-20b 3:0", "disc.sx,disc.sy,disc.sz": "0:-.95 1.4:-.9 2:.6b 3:0"})
    m.clip("death", 3.4, [], {"neck.rx": "0:0 .4:-34 1.2:-28 1.9:40i 2.1:34", "head.rx": "0:0 .4:-14 1.9:20i", "root.ty": "0:0 1.2:0 1.9:-13i 2.05:-11 2.2:-13", "fleg_r.rx": "0:0 1.9:-76i", "fleg_l.rx": "0:0 1.9:-66i", "fshin_r.rx,fshin_l.rx": "0:0 1.9:20i", "bleg_r.rx,bleg_l.rx": "0:0 1.9:-60i", "bshin_r.rx,bshin_l.rx": "0:0 1.9:100i", "root.rz": "0:0 .8:-4 1.9:7i", "disc.ty": "0:0 1:6 2:-40i", "disc.rx": "0:0 2:80i", "disc.sx,disc.sy,disc.sz": "0:0 2:-.2 3.2:-.95", "w1_r.rz": "0:0 .5:40 1.9:-20i", "w1_l.rz": "0:0 .5:-40 1.9:20i", "w1_r.ry": "0:0 .5:-50 1.9:-30", "w1_l.ry": "0:0 .5:50 1.9:30"})
    m.save()


@creature
def umbrath():
    """Umbrath, the Hollow Crown: a four-armed king of the deep, floating over a torn robe."""
    m = M("umbrath", (1.8, 4.8), walk=.7, boss=1)
    rb = Mat("cloth", "robe"); tr = Mat("metal", "gold"); bn = Mat("bone", "bone", lift=-.04); cr = Mat("crystal", "purple", "violet", gi=.7); gl = Mat("glow", "purple", "violet")
    m.bone("body", "root", (0, 36, 0)); m.b("body", 0, 33, 0, 14, 5, 10, rb); m.b("body", 0, 36.6, 0, 15, 2, 11, tr); m.bone("chest", "body", (0, 38, 0)); m.b("chest", 0, 38, 0, 16, 16, 11, rb.but(lift=.05)); m.b("chest", 0, 40, -5, 11, 12, 1.6, bn); 
    for y in (41, 44, 47): m.b("chest", 0, y, -5.7, 12, 1.4, 1, bn.but(lift=.08))
    m.b("chest", 0, 43, -5.6, 5, 6, 1.4, gl); m.b("chest", 0, 52, 0, 24, 4, 14, tr); m.r("chest", 0, 54, 6, 22, 14, 2, rb.but(lift=.1), (-14, 0, 0), piv=(0, 54, 6))
    pr = "body"
    for i, (y, w) in enumerate(((34, 17), (27, 19), (20, 20), (13, 18))):
        q = f"sk{i}"; m.bone(q, pr, (0, y, 0)); m.b(q, 0, y - 7.4, 0, w, 7.8, w * .74, rb.but(lift=-.03 * i)); 
        for s in (-1, 1): m.r(q, 0, y - 10, s * w * .38, w + 1, 11, 0, plane(p_fringe, "robe"), (0, 0, 0), piv=(0, y, s * w * .38)); m.r(q, s * (w / 2 + .1), y - 10, 0, w * .74, 11, 0, plane(p_fringe, "violet"), (0, 90, 0), piv=(s * (w / 2 + .1), y, 0))
        if i < 3: m.b(q, 0, y - 7, -w * .37 - .4, 5, 7, .6, tr)
        pr = q
    m.r("sk3", 0, -1, 0, 19, 8, 0, plane(p_fringe, "robe"), (0, 45, 0), piv=(0, 6, 0)); m.r("sk3", 0, -1, 0, 19, 8, 0, plane(p_fringe, "robe"), (0, -45, 0), piv=(0, 6, 0))
    m.bone("head", "chest", (0, 56, -1)); m.b("head", 0, 56, -1, 10, 11, 10, bn); m.b("head", 0, 59, -6.2, 7, 4, .6, Mat("flat", "void")); m.bone("jaw", "head", (0, 57, -2)); m.b("jaw", 0, 53.4, -3, 8, 3.4, 8, bn.but(lift=-.08)); m.b("head", 0, 65.4, -1, 12, 3, 12, tr)
    for k, (x, z) in enumerate(((-5, -6), (0, -6.6), (5, -6), (-6, 0), (6, 0), (0, 5))): m.r("head", x, 67.6, z, 2.4, 9 if k == 1 else 6, 2.4, cr if k % 2 else tr, (z * -1.6, 0, x * -2))
    for s, n in SIDES:
        m.b("head", s * 2, 60, -6.6, 2, 2, .6, gl); m.r("chest", s * 12, 54, 0, 5, 11, 5, cr, (0, 0, s * -30))
        for j_, (y, z, r1, r2, sx) in enumerate(((52, 0, -20, -34, 11), (43, 2, -46, -50, 8.6))):
            a = f"arm{j_}_{n}"; f = f"fore{j_}_{n}"; m.bone(a, "chest", (s * sx, y, z), (r1, 0, s * (-20 if j_ == 0 else -34))); m.b(a, s * (sx + 1), y - 14, z, 5, 15, 5, rb.but(lift=.06)); m.r(a, s * (sx + 1), y - 20, z + 2, 6, 12, 0, plane(p_fringe, "violet"), (0, 0, 0), piv=(s * (sx + 1), y - 8, z + 2), name=f"slv{j_}_{n}")
            m.bone(f, a, (s * (sx + 1), y - 13, z), (r2, 0, 0)); m.b(f, s * (sx + 1), y - 26, z, 3, 13, 3, bn); m.b(f, s * (sx + 1), y - 16, z, 4, 3, 4, tr); 
            for k in (-1.6, 0, 1.6): m.r(f, s * (sx + 1) + k, y - 31, z - .6, 1, 6, 1, bn.but(lift=.06), (8, 0, k * 6), piv=(s * (sx + 1) + k, y - 25.6, z - .6))
    m.bone("halo", "chest", (0, 58, 8)); m.bone("hs", "halo", (0, 58, 8))
    for k in range(8): m.r("hs", 0, 74, 8, 3, 9 if k % 2 else 6, 2, cr, (0, 0, k * 45), piv=(0, 58, 8))
    m.bone("orbs", "root", (0, 40, 0))
    for k in range(4): a = k * math.pi / 2; m.b("orbs", 22 * math.sin(a), 38, 22 * math.cos(a), 5, 5, 5, gl)
    AR = [f"arm{j_}_{n}" for j_ in (0, 1) for n in "rl"]
    m.roles = dict(body="body", head="head", jaw="jaw", float=3, lean=5, breathe=["chest"], arms=[["arm0_r", "fore0_r"], ["arm0_l", "fore0_l"], ["arm1_r", "fore1_r"], ["arm1_l", "fore1_l"]], armAmp=8, chains=[dict(b=["sk0", "sk1", "sk2", "sk3"], ax=0, amp=4, f=1.6, lag=.8), dict(b=["sk0", "sk1", "sk2", "sk3"], ax=2, amp=3.4, f=1.2, lag=.8)], spins=[["hs", 2, 30], ["orbs", 1, 80]], springs=[[f"sk{i}", 36 - i * 2, 4.4, .6] for i in range(4)] + [[f"slv{j_}_{n}", 45, 4, 1.1] for j_ in (0, 1) for n in "rl"])
    m.clip("slash", 1.9, [.62, .9, 1.24], {"arm0_r.rx": "0:0 .42:-110 .62:-20i .9:-10 1.06:-130 1.24:-10i 1.9:0", "arm0_r.ry": "0:0 .42:50 .64:-50i 1.06:20 1.9:0", "arm0_l.rx": "0:0 .7:-120 .9:-20i 1.06:-130 1.24:-10i 1.9:0", "arm0_l.ry": "0:0 .7:-50 .92:50i 1.06:-20 1.9:0", "arm1_r.rz,arm1_l.rx": "0:0 .5:30 .9:-20 1.24:30 1.9:0", "chest.ry": "0:0 .42:34 .64:-34i .74:-36 .92:34i 1.06:0 1.9:0", "body.rx": "0:0 .42:-8 .64:14 .9:12 1.06:-18 1.24:28i 1.9:0", "root.tz": "0:0 .42:4 .64:-6i .92:-10i 1.06:-6 1.24:-16i 1.9:0", "head.ry": "0:0 .42:-26 .64:26 .92:-26 1.1:0"})
    m.clip("volley", 2.2, [.9, 1.05, 1.2, 1.35, 1.5], {"arm0_r.rx,arm0_l.rx": "0:0 .6:-120 .9:-70i 1.6:-64 2.2:0", "arm1_r.rx,arm1_l.rx": "0:0 .6:-50 .9:-30 1.6:-26 2.2:0", "arm0_r.rz": "0:0 .6:40 .9:10 1.6:10 2.2:0", "arm0_l.rz": "0:0 .6:-40 .9:-10 1.6:-10 2.2:0", "orbs.sx,orbs.sz": "0:0 .7:-.5 .9:.4i 1.6:.3 2.2:0", "orbs.ry": "0:0 .8:300 1.6:720 2.2:720", "head.rx": "0:0 .6:-20 .9:6 2.2:0", "jaw.rx": "0:0 .7:34 1.6:28 2.2:0", "chest.rx": "0:0 .6:-14 .9:10i 1.6:8 2.2:0"})
    m.clip("gravity", 2.8, [1.0, 2.2], {**{f"{a}.rz": f"0:0 .8:{(1 if a.endswith('r') else -1)*70}b 1.9:{(1 if a.endswith('r') else -1)*76} 2.2:{(-1 if a.endswith('r') else 1)*10}i 2.8:0" for a in AR}, "arm0_r.rx,arm0_l.rx": "0:0 .8:-40 1.9:-44 2.2:-80i 2.8:0", "root.ty": "0:0 .9:12 1.9:13 2.2:-3i 2.5:0 2.8:0", "head.rx": "0:0 .8:-30 1.9:-30 2.2:20i 2.8:0", "chest.rx": "0:0 .8:-14 1.9:-16 2.2:24i 2.8:0", "hs.sx,hs.sy": "0:0 1:.5 1.9:.6 2.2:-.2i 2.8:0", "jaw.rx": "0:0 1:40 2:44 2.8:0"})
    m.clip("blink", 1.2, [.55], {"root.sx,root.sz": "0:0 .3:.12 .52:-.95i .62:-.95 .8:.1o 1.1:0", "root.sy": "0:0 .3:-.16 .52:.3i .62:.3 .8:-.06o 1.1:0", "root.ry": "0:0 .55:180i 1.2:360o"})
    roar_up(m, "head", "chest", "jaw", ["arm0_r", "arm0_l", "arm1_r", "arm1_l"])
    m.clip("rise", 3.0, [2.0], {"root.ty": "0:-50 1.8:4 2.4:0", "root.sx,root.sz": "0:-.9 1.4:-.2 2:.1b 2.4:0", "head.rx": "0:40 1.6:36 2.1:-20b 3:0", "arm0_r.rx,arm0_l.rx": "0:-60 1.6:-60 2.1:-10b 3:0", "arm0_r.rz": "0:0 1.6:0 2.1:70b 3:0", "arm0_l.rz": "0:0 1.6:0 2.1:-70b 3:0", "arm1_r.rz": "0:0 1.7:0 2.2:60b 3:0", "arm1_l.rz": "0:0 1.7:0 2.2:-60b 3:0", "hs.sx,hs.sy": "0:-.95 1.8:-.9 2.2:.3b 3:0"})
    m.clip("death", 3.4, [], {"head.rx": "0:0 .4:-40 1.6:-36 2.4:30i", "head.rz": "0:0 .6:8 .8:-8 1:8 1.2:-8 1.6:0", "jaw.rx": "0:0 .4:46 2:40", **{f"{a}.rz": f"0:0 .5:{(1 if a.endswith('r') else -1)*80}b 1.8:{(1 if a.endswith('r') else -1)*70} 2.4:{(1 if a.endswith('r') else -1)*10}i" for a in AR}, "root.ty": "0:0 .8:8 1.8:9 2.6:-27i 2.75:-24 2.9:-27", "root.rx": "0:0 1.8:-6 2.6:-74i 2.75:-70 2.9:-74", "root.tz": "0:0 1.8:0 2.6:14i", "root.ry": "0:0 1.2:10 1.8:-10 2.6:0", "hs.sx,hs.sy": "0:0 1.4:1 2:-.9i", "orbs.sx,orbs.sy,orbs.sz": "0:0 1.4:.4 2.4:-.95i"})
    m.save()


@creature
def ignarok():
    """Ignarok, the Forge Dragon."""
    m = M("ignarok", (3.8, 4.6), walk=.5, boss=1, ground=1)
    sc = Mat("scale", "ash", s=5, lift=.05); hot = Mat("magma", "basalt", "lava", wide=1); be = Mat("chitin", "ember", band=5); hn = Mat("bone", "basalt", lift=.16); gl = Mat("glow", "lava", "lava"); mem = plane(p_membrane, "ember", "lava"); ir = Mat("metal", "ash", lift=.05)
    m.bone("body", "root", (0, 30, 10)); m.b("body", 0, 19, 10, 22, 21, 26, sc); m.b("body", 0, 17.4, 9, 17, 4, 25, be); m.b("body", 0, 24, 10, 23, 8, 18, hot)
    m.bone("chest", "body", (0, 31, -3)); m.b("chest", 0, 17, -9, 25, 25, 17, sc.but(lift=.04)); m.b("chest", 0, 16, -11, 18, 20, 15, be); m.b("chest", 0, 24, -18.4, 9, 9, 1.4, gl); m.b("chest", 0, 21, -18, 14, 14, .8, ir)
    for i, z in enumerate((-12, -4, 4, 12, 20)): m.r("chest" if z < 0 else "body", 0, 41 - max(0, z - 10) * .1, z, 3, 11 - i, 5, hn, (-38, 0, 0))
    pr, y, z = "chest", 38, -16; rx = (-44, 6, 14, 16)
    for i in range(4): q = f"n{i}"; w = 13 - i * 1.4; m.bone(q, pr, (0, y, z), (rx[i], 0, 0)); m.b(q, 0, y - w / 2, z - 4.4, w, w, 11, sc if i % 2 else sc.but(lift=.08)); m.b(q, 0, y - w / 2 - 1, z - 4.4, w - 4, 2, 10, be); m.r(q, 0, y + w / 2 - 1, z - 4, 2.4, 6, 3.4, hn, (-34, 0, 0)); pr, z = q, z - 9.6
    m.bone("head", pr, (0, y, z), (18, 0, 0)); m.b("head", 0, y - 5, z - 6, 14, 11, 13, sc.but(lift=.08)); m.b("head", 0, y - 3.4, z - 19, 9.4, 7, 15, sc.but(lift=.05)); m.b("head", 0, y + 2.4, z - 24, 7, 3, 5, ir); m.b("head", 0, y + 5, z - 7, 15, 3, 9, ir)
    m.bone("jaw", "head", (0, y - 3, z - 4)); m.b("jaw", 0, y - 8, z - 15, 9, 4, 20, be); m.b("jaw", 0, y - 4.4, z - 13, 6, 1, 15, gl)
    for s, n in SIDES:
        for k in range(4): m.b("head", s * 4, y - 6.4 + (k % 2), z - 24.6 + k * 4, 1.3, 3.6, 1.3, Mat("bone", "bone")); m.b("jaw", s * 3.8, y - 4.6, z - 23 + k * 4, 1.2, 3, 1.2, Mat("bone", "bone"))
        m.b("head", s * 6.6, y + 1, z - 10, 2, 3, 4, gl); m.bone(f"hn_{n}", "head", (s * 5.4, y + 6, z - 3), (-66, 0, s * 18)); m.b(f"hn_{n}", s * 5.4, y + 5.4, z - 3, 4.4, 14, 4.4, hn); m.bone(f"hn2_{n}", f"hn_{n}", (s * 5.4, y + 18.6, z - 3), (24, 0, s * -10)); m.b(f"hn2_{n}", s * 5.4, y + 18, z - 3, 3, 11, 3, hn.but(lift=.24)); m.r("head", s * 7, y - 4, z - 1, 2.4, 9, 2.4, hn, (-80, 0, s * 40))
        m.bone(f"w1_{n}", "chest", (s * 11, 39, -4), (0, s * 12, s * 8)); m.b(f"w1_{n}", s * 27, 37, -4, 34, 5, 5, sc); m.b(f"w1_{n}", s * 27, 39.4, 14, 34, 0, 34, mem); m.bone(f"w2_{n}", f"w1_{n}", (s * 43.4, 39.4, -4), (0, s * -14, 0)); m.b(f"w2_{n}", s * 60, 38, -4, 36, 3.4, 3.4, sc.but(lift=.05)); m.b(f"w2_{n}", s * 60, 39.4, 12, 36, 0, 31, mem); m.r(f"w2_{n}", s * 44, 40, -6, 3, 10, 3, hn, (-70, 0, 0))
        for p, zz, yy in (("f", -9, 25), ("b", 17, 28)):
            m.bone(f"{p}leg_{n}", "chest" if p == "f" else "body", (s * 11, yy, zz)); m.b(f"{p}leg_{n}", s * 13, 11, zz, 9 if p == "f" else 11, yy - 9, 11 if p == "f" else 15, sc); m.bone(f"{p}shin_{n}", f"{p}leg_{n}", (s * 13, 12, zz)); m.b(f"{p}shin_{n}", s * 13, 2, zz + (0 if p == "f" else 2), 7, 11, 8, hot); m.b(f"{p}shin_{n}", s * 13, 0, zz - 2, 11, 4, 13, sc)
            for x in (-3.6, 0, 3.6): m.b(f"{p}shin_{n}", s * 13 + x, 0, zz - 10, 2, 3, 4, hn)
    pr, z = "body", 22
    for i in range(6): q = f"t{i}"; w = 14 - i * 2; m.bone(q, pr, (0, 30, z), ((-14, -6, 6, 8, 8, 6)[i], 0, 0)); m.b(q, 0, 30 - w / 2, z + 5.4, w, w, 13, sc if i % 2 else sc.but(lift=.06)); m.r(q, 0, 30 + w / 2 - 1, z + 6, 2.4, 7 - i * .6, 3.4, hn, (-40, 0, 0)); pr, z = q, z + 11.4
    m.b(pr, 0, 25, z + 4, 10, 10, 9, hot); 
    for s in (-1, 1): m.r(pr, s * 5, 30, z + 4, 3, 8, 3, hn, (0, 0, s * -80))
    m.r(pr, 0, 34, z + 4, 3, 8, 3, hn, (-10, 0, 0))
    T = [f"t{i}" for i in range(6)]; N_ = [f"n{i}" for i in range(4)]
    m.roles = dict(body="body", head="head", neck="n1", jaw="jaw", legs=quad_legs(.5, 27, 36), bob=2, lean=0, breathe=["chest"], wings=[dict(b=[f"w1_{n}", f"w2_{n}"], side=s, amp=32, f=4.2, fold=60) for s, n in SIDES], chains=[dict(b=T, amp=7, f=1.3, lag=.7), dict(b=N_, ax=1, amp=3, f=1.0, lag=.7), dict(b=N_, ax=0, amp=2.4, f=1.5, lag=.8)], springs=[[t, 40, 5, .45] for t in T])
    m.clip("breath", 3.0, [1.0], {"n0.rx": "0:0 .7:-30 1:26i 2.5:22 3:0", "n1.rx": "0:0 .7:-14 1:8i 2.5:6 3:0", "n2.rx": "0:0 .7:16 1:-10i 2.5:-8 3:0", "head.rx": "0:0 .7:24 1:-12i 2.5:-8 3:0", "jaw.rx": "0:0 .7:8 1:44i 2.5:40 3:0", "chest.sx,chest.sy": "0:0 .7:.12 1:0 3:0", "n0.ry": "0:0 .9:-26 1.7:26 2.5:-20 3:0", "body.rx": "0:0 .7:-6 1:5i 2.5:4 3:0"})
    m.clip("bite", 1.4, [.66], {"n0.rx": "0:0 .42:-34 .5:-36 .66:40i .8:32 1.4:0", "n1.rx": "0:0 .42:-14 .66:6i 1.4:0", "n2.rx": "0:0 .42:26 .66:-24i 1.4:0", "head.rx": "0:0 .42:20 .66:-14i 1.4:0", "jaw.rx": "0:0 .45:52 .56:54 .67:-3i .8:8 1.4:0", "root.tz": "0:0 .42:5 .66:-9i 1.4:0", "body.rx": "0:0 .42:-6 .66:6i 1.4:0"})
    m.clip("tail", 1.9, [.95], {"root.ry": "0:0 .55:-50 .7:-54 1.0:200i 1.2:214o 1.9:360", **{f"{t}.ry": f"0:0 .55:{-10-2*i} .75:{-12-2*i} 1:{24}i 1.3:14 1.9:0" for i, t in enumerate(T)}, "body.rx": "0:0 .55:4 1:-3 1.9:0"})
    m.clip("stomp", 1.8, [1.0], {"root.rx": "0:0 .65:-28 .84:-30 1:4i 1.2:0", "root.ty": "0:0 .65:6 1:-3i 1.2:0", "bleg_r.rx,bleg_l.rx": "0:0 .65:28 1:-4i 1.2:0", "fleg_r.rx,fleg_l.rx": "0:0 .65:-60 .84:-64 1:0i", "fshin_r.rx,fshin_l.rx": "0:0 .65:70 1:0i", "w1_r.ry": "0:0 .65:-60 1:-60 1.8:0", "w1_l.ry": "0:0 .65:60 1:60 1.8:0", "w2_r.ry": "0:0 .65:90 1:90 1.8:0", "w2_l.ry": "0:0 .65:-90 1:-90 1.8:0", "w1_r.rz": "0:0 .7:46 1:-24i 1.8:0", "w1_l.rz": "0:0 .7:-46 1:24i 1.8:0", "n0.rx": "0:0 .65:20 1:-14i 1.8:0", "jaw.rx": "0:0 .7:30 1.1:36 1.8:0"})
    m.clip("roar", 2.4, [.85], {"n0.rx": "0:0 .45:26 .85:-26b 1.8:-22 2.4:0", "n1.rx": "0:0 .45:10 .85:-12b 1.8:-10 2.4:0", "head.rx": "0:0 .45:10 .85:4 2.4:0", "jaw.rx": "0:0 .45:0 .85:50b 1.8:46 2.4:0", "head.rz": "0:0 .9:3 1:-3 1.1:3 1.2:-3 1.3:3 1.4:-3 1.5:3 1.6:-3 2.4:0", "w1_r.ry": "0:0 .85:-62 1.8:-62 2.4:0", "w1_l.ry": "0:0 .85:62 1.8:62 2.4:0", "w2_r.ry": "0:0 .85:92 1.8:92 2.4:0", "w2_l.ry": "0:0 .85:-92 1.8:-92 2.4:0", "w1_r.rz": "0:0 .85:34 1.8:38 2.4:0", "w1_l.rz": "0:0 .85:-34 1.8:-38 2.4:0"})
    m.clip("meteor", 2.4, [1.0, 1.3, 1.6, 1.9], {"n0.rx": "0:0 .7:-40 1.9:-38 2.4:0", "n1.rx": "0:0 .7:-24 1.9:-22 2.4:0", "head.rx": "0:0 .7:-10 1.9:-10 2.4:0", "jaw.rx": "0:0 .8:20 1:50i 1.15:20 1.3:50i 1.45:20 1.6:50i 1.75:20 1.9:50i 2.4:0", "body.rx": "0:0 .7:-8 1.9:-8 2.4:0", "chest.sx,chest.sy": "0:0 .8:.1 1:0 1.15:.08 1.3:0 1.45:.08 1.6:0 1.75:.08 1.9:0"})
    m.clip("rise", 3.2, [2.1], {"root.ty": "0:-70 1.6:-4 2:4b 2.5:0", "n0.rx": "0:40 1.7:30 2.1:-26b 3.2:0", "jaw.rx": "0:0 1.8:0 2.1:50b 2.8:44 3.2:0", "w1_r.ry": "0:0 1.6:0 2.1:-62b 2.8:-60 3.2:0", "w1_l.ry": "0:0 1.6:0 2.1:62b 2.8:60 3.2:0", "w2_r.ry": "0:0 2.1:92 2.8:90 3.2:0", "w2_l.ry": "0:0 2.1:-92 2.8:-90 3.2:0", "w1_r.rz": "0:0 2.1:44 2.8:40 3.2:0", "w1_l.rz": "0:0 2.1:-44 2.8:-40 3.2:0", "root.rz": "0:0 .5:2 .8:-2 1.1:2 1.4:-2 1.7:0"})
    m.clip("death", 4.0, [], {"n0.rx": "0:0 .5:-40 1.6:-34 2.4:54i 2.6:48", "n1.rx": "0:0 .5:-20 1.6:-16 2.4:20i", "head.rx": "0:0 2.5:-20i", "jaw.rx": "0:0 .5:54 1.6:46 2.5:16", "root.ty": "0:0 1.5:0 2.3:-16i 2.45:-14 2.6:-16", "fleg_r.rx": "0:0 2.3:-70i", "fleg_l.rx": "0:0 2.3:-60i", "fshin_r.rx,fshin_l.rx": "0:0 2.3:16i", "bleg_r.rx,bleg_l.rx": "0:0 2.3:-60i", "bshin_r.rx,bshin_l.rx": "0:0 2.3:100i", "root.rz": "0:0 1:-3 2.3:8i", "w1_r.ry": "0:0 .5:-60 2.4:-50", "w1_l.ry": "0:0 .5:60 2.4:50", "w1_r.rz": "0:0 .5:50 1.6:44 2.4:-16i", "w1_l.rz": "0:0 .5:-50 1.6:-44 2.4:16i", "w2_r.ry": "0:0 .5:90 2.4:60", "w2_l.ry": "0:0 .5:-90 2.4:-60"})
    m.save()


@creature
def astraeon():
    """Astraeon, the Fallen Star: rings, six wings and a blade of light."""
    m = M("astraeon", (2.0, 5.2), walk=.7, boss=1)
    wh = Mat("metal", "star", lift=.02); gd = Mat("metal", "gold", lift=.06); st = Mat("glow", "star", "white"); cl = Mat("cloth", "violet", lift=.1); vo = Mat("magma", "void", "violet", wide=1); pk = Mat("glow", "purple", "pink")
    m.bone("body", "root", (0, 38, 0)); m.b("body", 0, 35, 0, 11, 5, 8, vo); m.b("body", 0, 38.6, 0, 13, 3, 10, gd); m.bone("chest", "body", (0, 41, 0)); m.b("chest", 0, 40, 0, 16, 14, 10, wh); m.b("chest", 0, 44, -5.4, 7, 7, 1.4, st); m.b("chest", 0, 42, -5.2, 11, 11, .8, gd); m.b("chest", 0, 53, 0, 20, 3, 12, gd)
    pr = "body"
    for i, (y, w) in enumerate(((36, 14), (29, 14), (22, 12), (15, 9))):
        q = f"sk{i}"; m.bone(q, pr, (0, y, 0)); m.b(q, 0, y - 7.4, 0, w - 3, 7.8, w * .6, vo.but(lift=.05)); 
        for s in (-1, 1): m.r(q, 0, y - 11, s * w * .36, w, 12, 0, plane(p_fringe, "star"), (s * -6, 0, 0), piv=(0, y, s * w * .36)); m.r(q, s * (w / 2 - .6), y - 11, 0, w * .7, 12, 0, plane(p_fringe, "gold" if i % 2 else "star"), (0, 90, s * 6), piv=(s * (w / 2 - .6), y, 0))
        pr = q
    m.r("sk3", 0, 1, 0, 4, 8, 4, st, (0, 45, 0))
    m.bone("head", "chest", (0, 57, 0)); m.b("head", 0, 57, 0, 9, 11, 9, wh.but(lift=.06)); m.b("head", 0, 60, -4.8, 6, 6, .8, Mat("flat", "void")); m.b("head", 0, 62, -5.2, 1.8, 5, .6, pk); m.b("head", 0, 63.6, -5.2, 5, 1.6, .6, pk); m.b("head", 0, 66.6, 0, 10.4, 2.4, 10.4, gd)
    for k in range(5): m.r("head", (k - 2) * 2.3, 68, -4, 1.8, (6, 9, 13, 9, 6)[k], 1.8, st if k == 2 else gd, (-6, 0, (k - 2) * -9))
    m.bone("halo", "head", (0, 66, 6)); m.bone("hl", "halo", (0, 66, 6))
    for k in range(12): m.r("hl", 0, 79, 6, 3, 2 if k % 3 else 7, 1.6, gd if k % 3 else st, (0, 0, k * 30), piv=(0, 66, 6)); 
    for s, n in SIDES:
        m.bone(f"arm_{n}", "chest", (s * 10, 52, 0), (0, 0, s * -10)); m.b(f"arm_{n}", s * 11.4, 40, 0, 5, 13, 5.4, vo); m.b(f"arm_{n}", s * 12, 49, 0, 9, 7, 10, gd); m.r(f"arm_{n}", s * 15, 54, 0, 3, 9, 3, wh, (0, 0, s * -34)); m.bone(f"fore_{n}", f"arm_{n}", (s * 11.4, 41, 0), (-24, 0, 0)); m.b(f"fore_{n}", s * 11.4, 29, 0, 6, 12.4, 6.4, wh); m.b(f"fore_{n}", s * 11.4, 26, 0, 4, 4, 4, vo)
        for j_, (y, rz, l1, l2, cd) in enumerate(((52, 34, 22, 26, 20), (47, 4, 20, 24, 18), (42, -26, 16, 20, 15))):
            m.bone(f"wa{j_}_{n}", "chest", (s * 4, y, 5), (0, s * 22, s * -rz)); m.b(f"wa{j_}_{n}", s * (4 + l1 / 2), y - 1, 5, l1, 2.4, 2.4, gd); m.b(f"wa{j_}_{n}", s * (4 + l1 / 2), y, 5 + cd / 2, l1, 0, cd, plane(p_feather, "star")); m.bone(f"wb{j_}_{n}", f"wa{j_}_{n}", (s * (3 + l1), y, 5), (0, s * -16, 0)); m.b(f"wb{j_}_{n}", s * (3 + l1 + l2 / 2), y - .6, 5, l2, 1.6, 1.6, gd); m.b(f"wb{j_}_{n}", s * (3 + l1 + l2 / 2), y, 5 + cd / 2, l2, 0, cd + 2, plane(p_feather, "star" if j_ != 1 else "purple"))
    m.bone("sword", "fore_r", (-11.4, 28, 0), (70, 0, 0)); m.b("sword", -11.4, 20, 0, 2, 12, 2, gd); m.b("sword", -11.4, 31, 0, 3, 3, 14, gd); m.b("sword", -11.4, 33, 0, 1.6, 36, 5, st); m.b("sword", -11.4, 34, 0, 2.4, 30, 2, pk); m.b("sword", -11.4, 69, 0, 1.4, 6, 3, st)
    m.bone("r1", "root", (0, 40, 0), (20, 0, 14)); m.bone("r1s", "r1", (0, 40, 0)); m.bone("r2", "root", (0, 40, 0), (-24, 0, -30)); m.bone("r2s", "r2", (0, 40, 0))
    for k in range(12): a = k * math.pi / 6; m.r("r1s", 27 * math.sin(a), 39, 27 * math.cos(a), 13 if k % 2 else 9, 2, 2, gd if k % 2 else pk, (0, math.degrees(a), 0), piv=(27 * math.sin(a), 40, 27 * math.cos(a)))
    for k in range(8): a = k * math.pi / 4; m.r("r2s", 33 * math.sin(a), 38, 33 * math.cos(a), 4, 4, 4, st, (45, math.degrees(a), 45), piv=(33 * math.sin(a), 40, 33 * math.cos(a)))
    m.roles = dict(body="body", head="head", float=3.4, lean=6, breathe=["chest"], arms=[["arm_r", "fore_r"], ["arm_l", "fore_l"]], armAmp=8, wings=[dict(b=[f"wa{j_}_{n}", f"wb{j_}_{n}"], side=s, amp=17 - j_ * 3, f=3.4) for s, n in SIDES for j_ in range(3)], chains=[dict(b=[f"sk{i}" for i in range(4)], ax=0, amp=4, f=1.5, lag=.8), dict(b=[f"sk{i}" for i in range(4)], ax=2, amp=3.4, f=1.1, lag=.8)], spins=[["hl", 2, 26], ["r1s", 1, 46], ["r2s", 1, -34]], springs=[[f"sk{i}", 36 - i * 2, 4.4, .6] for i in range(4)])
    m.clip("combo", 2.6, [.7, 1.2, 1.86], {"arm_r.rx": "0:0 .48:-130 .7:-40i .95:-60 1.2:-60i 1.36:-70 1.66:-176 1.72:-180 1.86:-34i 2.05:-40 2.6:0", "arm_r.ry": "0:0 .48:60 .7:-70i 1:-80 1.2:66i 1.4:60 1.66:0 2.6:0", "fore_r.rx": "0:0 .48:-50 .7:0i 1:-40 1.2:0i 1.66:-40 1.86:6i 2.6:0", "chest.ry": "0:0 .48:42 .7:-44i 1:-50 1.2:44i 1.4:40 1.66:0 2.6:0", "body.rx": "0:0 .48:-8 .7:14i 1.2:12 1.66:-20 1.86:34i 2.1:26 2.6:0", "root.tz": "0:0 .48:4 .7:-6i 1.2:-12i 1.66:-6 1.86:-18i 2.6:0", "root.ty": "0:0 1.66:7 1.86:-3i 2.6:0", "arm_l.rx": "0:0 .48:20 .7:30 1.2:-30 1.66:-150 1.86:-20i 2.6:0", "head.ry": "0:0 .48:-28 .7:28 1.2:-28 1.66:0"})
    m.clip("starfall", 2.8, [1.2, 1.5, 1.8, 2.1], {"arm_r.rx": "0:0 .8:-176 2:-172 2.8:0", "sword.rx": "0:0 .8:-60 2:-60 2.8:0", "arm_l.rz": "0:0 .8:-70 2:-66 2.8:0", "head.rx": "0:0 .8:-30 2:-28 2.8:0", "root.ty": "0:0 1:12 2:12 2.8:0", "r1s.sx,r1s.sz,r2s.sx,r2s.sz": "0:0 1:.35 2:.4 2.8:0", "r1.rx": "0:0 1:-20 2:-20 2.8:0", "r2.rx": "0:0 1:24 2:24 2.8:0", "hl.sx,hl.sy": "0:0 1:.5b 2:.5 2.8:0"})
    m.clip("lances", 2.0, [.9, 1.1, 1.3], {"arm_l.rx": "0:0 .6:-60 .9:-96i 1.4:-90 2:0", "arm_l.ry": "0:0 .6:-50 .9:20i 1.4:10 2:0", "fore_l.rx": "0:0 .6:-50 .9:20i 2:0", "chest.ry": "0:0 .6:-30 .9:26i 1.4:22 2:0", "head.ry": "0:0 .6:24 .9:-20 2:0", "r2s.sx,r2s.sz": "0:0 .6:-.4 .9:.5i 2:0", "root.tz": "0:0 .6:4 .9:-2i 2:0"})
    m.clip("nova", 2.6, [1.7], {"root.ty": "0:0 1.3:12 1.6:13 1.72:-4i 2:0", "arm_r.rz": "0:0 1.3:-20 1.7:80i 2.6:0", "arm_l.rz": "0:0 1.3:20 1.7:-80i 2.6:0", "arm_r.rx,arm_l.rx": "0:0 1.3:-70 1.7:-10i 2.6:0", "body.rx": "0:0 1.3:24 1.7:-18i 2.6:0", "head.rx": "0:0 1.3:24 1.72:-30i 2.6:0", "r1s.sx,r1s.sz": "0:0 1.4:-.7 1.72:.8i 2.6:0", "r2s.sx,r2s.sz": "0:0 1.4:-.75 1.72:1i 2.6:0", **{f"wa{j_}_r.ry": "0:0 1.3:-60 1.7:20i 2.6:0" for j_ in range(3)}, **{f"wa{j_}_l.ry": "0:0 1.3:60 1.7:-20i 2.6:0" for j_ in range(3)}})
    m.clip("blink", 1.0, [.45], {"root.sx,root.sz": "0:0 .24:.12 .42:-.96i .52:-.96 .7:.1o .95:0", "root.sy": "0:0 .24:-.12 .42:.5i .52:.5 .7:-.06o .95:0"})
    roar_up(m, "head", "chest", None, ["arm_r", "arm_l"])
    m.clip("rise", 3.6, [2.4], {"root.ty": "0:120 2.3:0i 2.5:-6o 3.2:0", "root.ry": "0:1080 2.3:0o", "body.rx": "0:-20 2.3:-10 2.5:26 3.2:0", "arm_r.rx,arm_l.rx": "0:-60 2.3:-60 2.5:-10 3.6:0", "r1s.sx,r1s.sz,r2s.sx,r2s.sz": "0:-.9 2.3:-.8 2.6:.5b 3.6:0", **{f"wa{j_}_r.ry": "0:-70 2.3:-70 2.7:10b 3.6:0" for j_ in range(3)}, **{f"wa{j_}_l.ry": "0:70 2.3:70 2.7:-10b 3.6:0" for j_ in range(3)}})
    m.clip("death", 4.0, [], {"root.ty": "0:0 1:10 2.2:13 3:-30i 3.15:-27 3.3:-30", "root.rx": "0:0 2.2:-8 3:-78i 3.15:-73 3.3:-78", "root.tz": "0:0 2.2:0 3:14i", "arm_r.rz": "0:0 .6:80b 2.8:86", "arm_l.rz": "0:0 .6:-80b 2.8:-86", "head.rx": "0:0 .6:-40 3:-44", "body.rx": "0:0 .6:-16 3:-20", "r1s.sx,r1s.sz": "0:0 1.4:.6 2.8:-.96i", "r2s.sx,r2s.sz": "0:0 1.4:.8 2.8:-.96i", "body.rz": "0:0 .8:4 1:-4 1.2:4 1.4:-4 1.6:5 1.8:-5 2:5 2.2:-5 2.6:0"})
    m.save()
