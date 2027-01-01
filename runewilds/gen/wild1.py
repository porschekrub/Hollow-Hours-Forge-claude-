"""Gloamwood (forest) and Frostmere (snow)."""
from core import *


def biped_legs(amp=34, knee=42, f=.7, lo="shin", ft=None):
    return [dict(b=[f"leg_{n}", f"{lo}_{n}"] + ([f"{ft}_{n}"] if ft else []), ph=0 if s < 0 else .5, amp=amp, knee=knee, f=f) for s, n in SIDES]


def quad_legs(f=.62, amp=32, knee=46, back=True):
    o = []
    for s, n in SIDES:
        o.append(dict(b=[f"fleg_{n}", f"fshin_{n}"], ph=.0 if s < 0 else .5, amp=amp, knee=knee, f=f))
        o.append(dict(b=[f"bleg_{n}", f"bshin_{n}"], ph=.58 if s < 0 else .08, amp=amp, knee=knee * -.8, f=f))
    return o


@creature
def mossback():
    m = M("mossback", (1.6, 2.5), walk=.8)
    st = Mat("stone", "slate", top=Mat("leaf", "moss"), topd=3); fur = Mat("fur", "fur_brown"); moss = Mat("leaf", "moss")
    m.bone("body", "root", (0, 15, 3))
    m.b("body", 0, 11, 3, 14, 9, 10, fur)
    m.bone("chest", "body", (0, 19, 1), (14, 0, 0))
    m.b("chest", 0, 17, -1, 22, 14, 14, fur.but(lift=.03))
    m.b("chest", 0, 24, 5, 20, 12, 10, st)
    m.r("chest", -6, 33, 6, 7, 7, 7, st, (8, 20, 10)); m.r("chest", 6, 34, 4, 6, 5, 6, st, (-6, -12, -14))
    for x, z, a in ((-3, 5, 25), (4, 7, -20), (0, 2, 70)): m.r("chest", x, 36, z, 7, 6, 0, plane(p_fringe, "leaf"), (180, a, 0))
    for x in (-7, 0, 7): m.r("chest", x, 25, -8.2, 6, 7, 0, plane(p_fringe, "moss"), (0, 0, 0), piv=(x, 32, -8)); 
    m.bone("head", "chest", (0, 25, -8), (-14, 0, 0))
    m.b("head", 0, 20, -12, 10, 9, 9, fur.but(lift=.08)); m.b("head", 0, 26.5, -15.5, 10.5, 3, 4, Mat("bark", "bark"))
    m.b("head", 0, 21, -17.5, 7, 5, 3, Mat("hide", "terra"))
    for s, n in SIDES:
        m.b("head", s * 2.7, 25, -16.8, 1.8, 1.8, .8, Mat("glow", "gold", "amber"))
        m.r("head", s * 5, 26, -10, 3, 9, 3, Mat("bark", "bark"), (-24, 0, s * 38)); m.r("head", s * 9, 31, -13, 2, 6, 2, Mat("bark", "bark"), (-40, 0, s * 10))
    m.bone("jaw", "head", (0, 22, -12)); m.b("jaw", 0, 19, -15.5, 8, 3, 6, Mat("hide", "terra"))
    for s in (-1, 1): m.b("jaw", s * 3, 21.5, -17.6, 1.6, 3.4, 1.6, Mat("bone", "bone"))
    for s, n in SIDES:
        m.bone(f"arm_{n}", "chest", (s * 12, 28, -2), (-14, 0, s * -6)); m.b(f"arm_{n}", s * 14, 16, -2, 8, 15, 9, fur); m.b(f"arm_{n}", s * 14.5, 27, -2, 9, 6, 10, st)
        m.bone(f"fore_{n}", f"arm_{n}", (s * 14, 17, -2), (-6, 0, 0)); m.b(f"fore_{n}", s * 14, 5, -2, 10, 13, 11, Mat("bark", "bark", top=moss, topd=2)); m.b(f"fore_{n}", s * 14, .4, -3, 11, 6, 12, fur.but(lift=-.08))
        m.bone(f"leg_{n}", "root", (s * 5.5, 13, 4)); m.b(f"leg_{n}", s * 5.5, 6, 4, 7, 8, 8, fur)
        m.bone(f"shin_{n}", f"leg_{n}", (s * 5.5, 7, 3)); m.b(f"shin_{n}", s * 5.5, 0, 3, 8, 7, 9, fur.but(lift=-.08))
    m.roles = dict(body="body", head="head", jaw="jaw", legs=biped_legs(28, 34, .55), arms=[["arm_r", "fore_r"], ["arm_l", "fore_l"]], armAmp=26, bob=1.5, breathe=["chest"],
                   springs=[[f"d{i}", 90, 7, .8] for i in range(3, 9)])
    up = "0:0 .55:-150s .7:-158 .86:-18i .95:-30o 1.15:-20 1.7:0"
    m.clip("slam", 1.7, [.86], {"arm_r.rx,arm_l.rx": up, "fore_r.rx,fore_l.rx": "0:0 .55:-30 .84:-4i 1.7:0", "body.rx": "0:0 .55:-20 .7:-23 .88:30i 1.1:24 1.7:0",
                                "head.rx": "0:0 .55:-14 .88:-16 1.2:-6 1.7:0", "root.ty": "0:0 .3:-2 .62:2.5 .86:-3i 1.0:-2 1.7:0", "jaw.rx": "0:0 .5:30 .9:36 1.4:0",
                                "leg_r.rx,leg_l.rx": "0:0 .55:10 .88:-24i 1.7:0", "shin_r.rx,shin_l.rx": "0:0 .55:6 .88:34i 1.7:0"})
    m.clip("swipe", 1.15, [.52], {"arm_r.rx": "0:0 .34:-60 .52:-84i .7:-60 1.15:0", "arm_r.ry": "0:0 .34:62 .43:64 .56:-62i .7:-70o 1.15:0", "arm_r.rz": "0:0 .34:44 .56:10i 1.15:0", "fore_r.rx": "0:0 .34:-50 .54:-8i 1.15:0",
                                  "body.ry": "0:0 .36:30 .56:-34i .72:-38o 1.15:0", "head.ry": "0:0 .36:-22 .56:24i 1.15:0", "arm_l.rx": "0:0 .4:26 .6:-14 1.15:0", "jaw.rx": "0:0 .4:26 .8:10 1.15:0", "body.rx": "0:0 .36:-6 .56:12i 1.15:0"})
    m.clip("roar", 1.6, [.6], {"arm_r.rx,arm_l.rx": "0:0 .4:-40 .55:-52 1.2:-44 1.6:0", "arm_r.rz": "0:0 .5:70b 1.2:60 1.6:0", "arm_l.rz": "0:0 .5:-70b 1.2:-60 1.6:0", "head.rx": "0:0 .3:18 .55:-34b 1.2:-30 1.6:0", "jaw.rx": "0:0 .3:0 .55:46b 1.2:42 1.6:0",
                               "body.rx": "0:0 .3:12 .55:-16b 1.2:-12 1.6:0", "head.rz": "0:0 .6:4 .7:-4 .8:4 .9:-4 1:4 1.1:-3 1.6:0"})
    death_fall(m, legs=["leg_r", "leg_l"], arms=["arm_r", "arm_l"], head="head", drop=-8, len_=1.8)
    m.save()


@creature
def thornling():
    m = M("thornling", (.6, 1.1), walk=1.25)
    wood = Mat("bark", "bark"); leaf = Mat("leaf", "leaf")
    m.bone("body", "root", (0, 5, 0)); m.b("body", 0, 4.5, 0, 6, 6, 5, wood); m.b("body", 0, 4, 0, 7, 2, 6, leaf)
    m.bone("head", "body", (0, 10, 0)); m.b("head", 0, 9.5, -.5, 9, 7, 8, wood.but(lift=.1))
    m.b("head", 0, 15.5, -.5, 10, 2, 9, leaf); 
    for i, (x, z, a) in enumerate(((0, 0, 0), (-3, 1, 26), (3, 1, -26))): m.r("head", x, 17, z, 6, 9 - abs(x) * .6, 0, plane(p_leaf, "leaf"), (-12, i * 40, a), name=f"lf{i}")
    for s, n in SIDES:
        m.b("head", s * 2.2, 11.5, -4.8, 2, 2.6, .6, Mat("glow", "gold", "lime"))
        m.r("head", s * 4.5, 12, 0, 5, 3, 0, plane(p_leaf, "moss"), (0, s * 20, s * -70), name=f"ear_{n}")
        m.bone(f"arm_{n}", "body", (s * 3.5, 9.5, 0), (0, 0, s * -10)); m.b(f"arm_{n}", s * 4.2, 4, 0, 2, 6, 2, wood)
        m.bone(f"claw_{n}", f"arm_{n}", (s * 4.2, 4.5, 0)); m.b(f"claw_{n}", s * 4.2, .8, -.4, 2.6, 4, 2.6, Mat("bone", "cactus")) ; m.r(f"claw_{n}", s * 4.2, .5, -1.5, 1, 4, 1, Mat("bone", "red"), (30, 0, 0), piv=(s * 4.2, 3, -1))
        m.bone(f"leg_{n}", "root", (s * 1.8, 5, 0)); m.b(f"leg_{n}", s * 1.8, 0, 0, 2.4, 5, 2.4, wood.but(lift=-.1)); m.b(f"leg_{n}", s * 1.8, 0, -1, 3, 1.4, 4, leaf)
    m.b("head", 0, 10.2, -4.7, 4, .8, .5, Mat("flat", "void"))
    m.bone("t1", "body", (0, 6, 2.5), (30, 0, 0)); m.b("t1", 0, 5, 5, 2, 2, 5, wood)
    m.bone("t2", "t1", (0, 6, 7), (24, 0, 0)); m.b("t2", 0, 5.2, 9.5, 1.6, 1.6, 5, wood); m.r("t2", 0, 5, 12, 3, 3, 3, Mat("bone", "red"), (45, 45, 0))
    m.roles = dict(body="body", head="head", legs=[dict(b=[f"leg_{n}"], ph=0 if s < 0 else .5, amp=52, f=1.0) for s, n in SIDES], arms=[["arm_r"], ["arm_l"]], armAmp=46, bob=1.2, lean=12,
                   chains=[dict(b=["t1", "t2"], amp=14, f=3.2, lag=.8)], breathe=["body"], springs=[["lf0", 120, 6, 1.3], ["lf1", 100, 6, 1.4], ["lf2", 110, 6, 1.4], ["ear_r", 130, 7, 1.2], ["ear_l", 130, 7, 1.2], ["t1", 70, 6, .8], ["t2", 60, 5, .9]])
    m.clip("poke", .8, [.36], {"arm_r.rx": "0:0 .22:50 .36:-112i .5:-92o .8:0", "arm_l.rx": "0:0 .22:-40 .4:46 .8:0", "body.ry": "0:0 .22:34 .37:-34i .8:0", "body.rx": "0:0 .22:-12 .37:22i .8:0", "root.tz": "0:0 .22:2 .36:-4i .8:0", "head.rx": "0:0 .22:8 .37:-14 .8:0"})
    m.clip("leap", 1.05, [.62], {"root.ty": "0:0 .24:-1.4", "root.sy": "0:0 .26:-.22 .36:.2o .6:.05 .68:-.2 .84:.06 1.05:0", "root.ty": "0:0", "root.rx": "0:0 .26:-10 .4:18 .62:34 .8:0 1.05:0", "arm_r.rx,arm_l.rx": "0:0 .26:46 .42:-150o .62:-60i 1.05:0", "leg_r.rx": "0:0 .26:-20 .42:50 .64:-30 1.05:0", "leg_l.rx": "0:0 .26:-20 .42:36 .64:-40 1.05:0", "t1.rx": "0:0 .3:40 .6:-20 1.05:0"})
    death_fall(m, legs=["leg_r", "leg_l"], arms=["arm_r", "arm_l"], head="head", drop=-2, len_=1.2)
    m.save()


@creature
def briarstalker():
    m = M("briarstalker", (1.5, 2.3), walk=1.15)
    sh = Mat("chitin", "leaf", band=6); br = Mat("bark", "darkwood"); red = Mat("chitin", "red", band=4)
    m.bone("body", "root", (0, 15, 2)); m.b("body", 0, 12.5, 2, 6, 5, 9, sh)
    m.bone("abd", "body", (0, 15, 6), (-14, 0, 0)); m.b("abd", 0, 11.5, 12, 8, 7, 13, sh.but(lift=-.06)); m.r("abd", 0, 14, 20, 3, 3, 8, red, (-24, 0, 0), piv=(0, 15, 18))
    for s, n in SIDES: m.r("abd", s * 2.4, 18.6, 6, 6, 0, 16, plane(p_leaf, "leaf"), (6, s * 8, s * 12), piv=(s * 2, 18.6, 6), name=f"lw_{n}")
    m.bone("thorax", "body", (0, 16, -1), (24, 0, 0)); m.b("thorax", 0, 15, -2, 6, 13, 6, sh.but(lift=.05)); m.b("thorax", 0, 25, -2, 9, 4, 7, br)
    for i, (y, a) in enumerate(((17, 30), (21, 40), (25, 50))): m.r("thorax", 0, y, 1.4, 1.6, 6, 1.6, red, (-a - 30, 0, 0))
    m.bone("neck", "thorax", (0, 29, -2), (-20, 0, 0)); m.b("neck", 0, 28, -2, 3, 5, 3, sh)
    m.bone("head", "neck", (0, 32.5, -2)); m.b("head", 0, 31, -4, 7, 5, 6, sh.but(lift=.1)); m.b("head", 0, 30, -7.5, 4, 4, 3, red)
    for s, n in SIDES:
        m.r("head", s * 4, 32.5, -5, 3, 4, 4, Mat("glow", "gold", "lime"), (0, s * 14, s * 14), piv=(s * 4, 34, -5))
        m.r("head", s * 1.8, 36, -4, 1, 11, 1, br, (28, 0, s * 26), name=f"ant_{n}")
        m.bone(f"arm_{n}", "thorax", (s * 4.5, 27, -4), (-62, 0, s * -14)); m.b(f"arm_{n}", s * 5.5, 14, -4, 3, 13, 3.4, sh)
        m.bone(f"fore_{n}", f"arm_{n}", (s * 5.5, 15, -4), (-116, 0, 0)); m.b(f"fore_{n}", s * 5.5, 1.5, -4, 2.6, 14, 4, red)
        m.bone(f"blade_{n}", f"fore_{n}", (s * 5.5, 2.5, -4), (118, 0, 0)); m.b(f"blade_{n}", s * 5.5, -12, -4, 1.2, 15, 3.6, Mat("metal", "cream")); 
        for k in range(3): m.r(f"fore_{n}", s * 5.5, 4 + k * 3.6, -6, 1, 3, 1, Mat("bone", "bone"), (50, 0, 0))
        for k, (z, yaw) in enumerate(((-1, -34), (2, 2), (5, 36))):
            q = f"{n}{k}"; m.bone(f"hip_{q}", "body", (s * 3, 14.5, z), (0, s * yaw, 0))
            m.r(f"hip_{q}", s * 3, 13.6, z, 2, 13, 2, br, (0, 0, s * 62), name=f"th_{q}")
            m.bone(f"tib_{q}", f"th_{q}", (s * 3, 25.6, z), (0, 0, s * 98)); m.b(f"tib_{q}", s * 3, 6, z, 1.6, 0, 1.6, br); m.b(f"tib_{q}", s * 3, 25, z, 1.6, 20, 1.6, br.but(lift=-.08))
    leg = []
    for s, n in SIDES:
        for k in range(3): leg.append(dict(b=[f"hip_{n}{k}"], ph=(k * .5 + (0 if s < 0 else .5)) % 1, amp=20, knee=20, f=.95, sprawl=1, side=s))
    m.roles = dict(body="body", head="head", neck="neck", legs=leg, bob=.5, lean=3, breathe=["abd"], arms=[["arm_r"], ["arm_l"]], armAmp=8,
                   springs=[["ant_r", 80, 5, 1.6], ["ant_l", 80, 5, 1.6], ["abd", 60, 7, .7], ["lw_r", 90, 6, .7], ["lw_l", 90, 6, .7]])
    def cut(n, s, t0): return {f"arm_{n}.rx": f"0:0 {t0-.1:.2f}:-50 {t0+.05:.2f}:20i {t0+.2:.2f}:24o {t0+.55:.2f}:0", f"fore_{n}.rx": f"0:0 {t0-.1:.2f}:24 {t0+.05:.2f}:96i {t0+.2:.2f}:90 {t0+.55:.2f}:0", f"blade_{n}.rx": f"0:0 {t0-.08:.2f}:-20 {t0+.05:.2f}:-104i {t0+.24:.2f}:-96 {t0+.55:.2f}:0", f"arm_{n}.ry": f"0:0 {t0-.1:.2f}:{-s*26} {t0+.06:.2f}:{s*30}i {t0+.55:.2f}:0"}
    m.clip("slash", 1.35, [.45, .75], j(cut("r", -1, .42), cut("l", 1, .72), {"thorax.rx": "0:0 .3:-20 .47:18i .6:-4 .77:22i 1.35:0", "thorax.ry": "0:0 .3:18 .47:-18i .62:-16 .78:18i 1.35:0", "head.rx": "0:0 .3:20 .5:-14 1.35:0", "root.tz": "0:0 .3:3 .47:-3i .77:-6i 1.35:0", "abd.rx": "0:0 .3:14 .5:-12 .8:8 1.35:0"}))
    m.clip("lunge", 1.3, [.72], j(cut("r", -1, .7), cut("l", 1, .7), {"root.ty": "0:0 .45:-3.4 .55:-3.6 .68:1i .85:-1 1.3:0", "thorax.rx": "0:0 .5:-26 .72:26i 1.3:0", "body.rx": "0:0 .5:-8 .7:10i 1.3:0", "abd.rx": "0:0 .5:24 .75:-14 1.3:0", "lw_r.rz": "0:0 .45:0 .55:-40 .8:-44 1.3:0", "lw_l.rz": "0:0 .55:40 .8:44 1.3:0"}))
    m.clip("death", 1.6, [], j({"root.ty": "0:0 .25:1 .8:-9i .92:-8o 1.05:-9", "root.rz": "0:0 .3:-6 .8:14i 1.1:10", "thorax.rx": "0:0 .25:-30 .8:44i 1.0:36", "head.rx": "0:0 .3:-20 .85:30i", "arm_r.rx,arm_l.rx": "0:0 .3:-40 .9:50i 1.2:42"},
                           {f"hip_{n}{k}.rz": f"0:0 .3:{s*10} .85:{-s*(-26)}i 1.3:{s*46}" for s, n in SIDES for k in range(3)}))
    m.save()


@creature
def sporecap():
    m = M("sporecap", (1.0, 1.7), walk=.95)
    stem = Mat("flesh", "cream"); cap = Mat("hide", "mush"); spot = Mat("glow", "cream", "amber")
    m.bone("body", "root", (0, 5, 0)); m.b("body", 0, 3, 0, 9, 5, 8, stem.but(lift=-.05)); m.b("body", 0, 7, 0, 7, 8, 7, stem)
    m.bone("head", "body", (0, 14, 0))
    m.b("head", 0, 13.6, 0, 11, 1.4, 11, plane(p_fringe, "cream") if 0 else Mat("cloth", "cream", lift=-.1)); m.b("head", 0, 15, 0, 22, 4, 22, cap); m.b("head", 0, 19, 0, 17, 4, 17, cap.but(lift=.06)); m.b("head", 0, 23, 0, 10, 3, 10, cap.but(lift=.12))
    for x, y, z, w in ((-6, 22, -5, 3.4), (5, 22, 3, 4), (1, 25, -2, 3), (-4, 22, 5, 2.6), (6.5, 18.5, -8, 3.4), (-9, 18.5, 1, 3)): m.b("head", x, y, z, w, 1.4, w, spot)
    for x, z in ((-7, -11.1), (0, -11.1), (6, -11.1)): m.b("head", x, 15.6, z, 2.4, 2.4, .5, spot)
    for i, (x, z, ry) in enumerate(((0, -9, 0), (0, 9, 0), (-9, 0, 90), (9, 0, 90))): m.r("head", x, 10, z, 16, 5, 0, plane(p_fringe, "cream"), (0, ry, 0), piv=(x, 15, z), name=f"gill{i}")
    for s, n in SIDES:
        m.b("body", s * 1.9, 10, -3.7, 1.6, 2.4, .6, Mat("flat", "void")); m.b("body", s * 1.7, 11.4, -3.9, .7, .7, .5, Mat("glow", "star", "white"))
        m.bone(f"arm_{n}", "body", (s * 4, 10, 0), (0, 0, s * -24)); m.b(f"arm_{n}", s * 4.8, 5, 0, 2.4, 5.6, 2.4, stem)
        m.bone(f"leg_{n}", "root", (s * 2.4, 4, 0)); m.b(f"leg_{n}", s * 2.4, 0, 0, 3.6, 4, 3.6, stem.but(lift=-.12)); m.b(f"leg_{n}", s * 2.4, 0, -1.2, 4, 1.6, 5, cap)
    m.b("body", 0, 8.4, -3.7, 2.6, .8, .5, Mat("flat", "red"))
    m.r("body", 4.5, 4, 3, 5, 2, 5, cap, (0, 30, -12)); m.r("body", 4, 1.6, 3, 2, 3, 2, stem, (0, 0, -12))
    m.roles = dict(body="body", head="head", legs=[dict(b=[f"leg_{n}"], ph=0 if s < 0 else .5, amp=44, f=.9) for s, n in SIDES], arms=[["arm_r"], ["arm_l"]], armAmp=30, bob=1.3, lean=3, breathe=["body", "head"],
                   springs=[["head", 110, 6, .55]] + [[f"gill{i}", 60, 4, 1] for i in range(4)])
    m.clip("puff", 1.5, [.62], {"head.sy": "0:0 .45:-.34 .55:-.38 .66:.34i .8:-.1 .95:.07 1.1:0", "head.sx,head.sz": "0:0 .45:.2 .55:.24 .66:-.12i .8:.08 1.1:0", "head.ty": "0:0 .55:-1 .67:2.6i .85:0", "body.sy": "0:0 .5:-.16 .66:.12i .9:0", "arm_r.rz": "0:0 .5:20 .68:96b 1.1:70 1.5:0", "arm_l.rz": "0:0 .5:-20 .68:-96b 1.1:-70 1.5:0", "root.ry": "0:0 .5:-30 .8:24 1.5:0"})
    m.clip("bonk", 1.0, [.46], {"body.rx": "0:0 .3:-26 .46:54i .6:44o 1:0", "head.rx": "0:0 .3:-12 .48:20i 1:0", "root.tz": "0:0 .3:2 .46:-4i 1:0", "arm_r.rx,arm_l.rx": "0:0 .3:-50 .5:60 1:0", "root.ty": "0:0 .3:-.6 .4:2 .5:-1 1:0"})
    m.clip("death", 1.4, [], {"head.sy": "0:0 .3:.2 .8:-.55i 1.2:-.6", "head.sx,head.sz": "0:0 .3:-.1 .8:.4i 1.2:.34", "body.sy": "0:0 .3:.1 .8:-.5i 1.4:-.55", "body.rz": "0:0 .4:-12 .8:18i 1.2:14", "head.ty": "0:0 .8:-3i", "arm_r.rz": "0:0 .3:90 .9:20", "arm_l.rz": "0:0 .3:-90 .9:-20"})
    m.save()


@creature
def gloamwing():
    m = M("gloamwing", (1.3, 1.3), fly=1, walk=.8)
    fz = Mat("fur", "fur_grey"); sc = Mat("fur", "purple")
    m.bone("body", "root", (0, 12, 0), (-16, 0, 0)); m.b("body", 0, 9, 0, 7, 7, 8, fz.but(lift=.1)); m.b("body", 0, 8.4, -1, 8.4, 4, 9, fz.but(lift=.2))
    m.bone("a1", "body", (0, 12, 4), (-14, 0, 0)); m.b("a1", 0, 9.4, 7, 5.4, 5.4, 7, sc); m.bone("a2", "a1", (0, 12, 10), (-16, 0, 0)); m.b("a2", 0, 10, 13, 4, 4, 7, sc.but(lift=-.05)); m.bone("a3", "a2", (0, 12, 16), (-14, 0, 0)); m.b("a3", 0, 10.8, 18, 2.4, 2.4, 4, sc)
    m.bone("head", "body", (0, 13, -4), (16, 0, 0)); m.b("head", 0, 10.4, -6.4, 6, 5.6, 5, fz)
    for s, n in SIDES:
        m.b("head", s * 2.7, 11.6, -7.6, 2.6, 3.2, 3.2, Mat("glow", "ember", "red"))
        m.r("head", s * 1.4, 15.4, -7, 4, 9, 0, plane(p_feather, "cream"), (150, s * 16, s * 32), name=f"ant_{n}", piv=(s * 1.4, 15.4, -7)); 
        for k, z in enumerate((-2, 0, 2)): m.r("body", s * 2.4, 5.4, z, .8, 4, .8, sc, (0, 0, s * -24), piv=(s * 2.4, 9, z), name=f"lg_{n}{k}")
        m.bone(f"w1_{n}", "body", (s * 3, 14.5, -1), (0, s * 10, 0)); m.b(f"w1_{n}", s * 12, 14.5, 1.5, 18, 0, 18, plane(p_moth, "purple", "violet") if s < 0 else plane(lambda nx, ny, xx, yy, w, h, r: tuple(None if q is None else q for q in p_moth(1 - nx, ny, xx, yy, w, h, r)), "purple", "violet"))
        m.bone(f"w2_{n}", "body", (s * 3, 14, 3), (0, s * -14, 0)); m.b(f"w2_{n}", s * 9.5, 14, 9, 13, 0, 14, plane(p_moth, "violet", "pink") if s < 0 else plane(lambda nx, ny, xx, yy, w, h, r: p_moth(1 - nx, ny, xx, yy, w, h, r), "violet", "pink"))
    m.roles = dict(body="body", head="head", wings=[dict(b=[f"w1_{n}"], side=s, amp=52, f=11) for s, n in SIDES] + [dict(b=[f"w2_{n}"], side=s, amp=46, f=11) for s, n in SIDES], chains=[dict(b=["a1", "a2", "a3"], ax=0, amp=6, f=2.4, lag=.9)], breathe=["body"],
                   springs=[["ant_r", 90, 5, 1.6], ["ant_l", 90, 5, 1.6], ["a1", 50, 5, .8], ["a2", 45, 5, .8]] + [[f"lg_{n}{k}", 60, 4, 1.4] for s, n in SIDES for k in range(3)])
    m.clip("swoop", 1.1, [.6], {"body.rx": "0:0 .3:34 .45:30 .6:-40i .75:-24 1.1:0", "w1_r.rz": "0:0 .35:52 .6:-10 .8:0", "w1_l.rz": "0:0 .35:-52 .6:10 .8:0", "root.rx": "0:0 .3:-20 .55:26i 1.1:0", "a1.rx,a2.rx": "0:0 .3:-20 .62:34 1.1:0", "head.rx": "0:0 .3:-20 .62:10 1.1:0"})
    m.clip("dust", 1.5, [.55, .8, 1.05], {"root.ry": "0:0 .3:-40s 1.1:380s 1.5:360", "body.rx": "0:0 .3:20 1:16 1.5:0", "w1_r.rz,w2_r.rz": "0:0 .3:24 .5:-20 .75:24 1:-20 1.5:0", "w1_l.rz,w2_l.rz": "0:0 .3:-24 .5:20 .75:-24 1:20 1.5:0"})
    death_spin(m, drop=-11)
    m.save()


@creature
def hollowstag():
    m = M("hollowstag", (1.4, 2.6), walk=.9)
    bk = Mat("bark", "darkwood"); bn = Mat("bone", "bone"); ms = Mat("leaf", "teal", lift=.05); fur = Mat("fur", "fur_grey", lift=-.08)
    m.bone("body", "root", (0, 19, 5)); m.b("body", 0, 15, 5, 9, 9, 12, fur); m.b("body", 0, 23, 4, 7, 2, 14, ms)
    m.bone("chest", "body", (0, 20, -1)); m.b("chest", 0, 14, -5, 11, 12, 10, bk); m.b("chest", 0, 25, -5, 8, 2, 9, ms); m.b("chest", 0, 16.5, -5, 7, 7, 10.4, Mat("glow", "teal", "green", lift=-.2)); 
    for k in range(3): m.b("chest", 0, 14.4, -9 + k * 3.6, 11.8, 11, 1.4, bn)
    m.bone("neck", "chest", (0, 24, -8), (32, 0, 0)); m.b("neck", 0, 22, -8, 6, 15, 7, fur.but(lift=0)); m.r("neck", 0, 20, -12, 8, 12, 0, plane(p_fringe, "cream"), (0, 0, 0), piv=(0, 32, -11.6), name="mane"); m.b("neck", 0, 23, -4, 4, 13, 3, ms)
    m.bone("head", "neck", (0, 36, -8), (-20, 0, 0)); m.b("head", 0, 33, -10, 7, 7, 8, bn); m.b("head", 0, 32.6, -16, 4.6, 5, 7, bn.but(lift=-.04)); m.b("head", 0, 33.4, -19.6, 3.6, 3, 1.4, Mat("flat", "void"))
    m.bone("jaw", "head", (0, 33, -10)); m.b("jaw", 0, 31, -14.5, 4, 2, 9, bn.but(lift=-.12))
    for s, n in SIDES:
        m.b("head", s * 3.2, 35.6, -12.4, 1.4, 2.2, 2.4, Mat("glow", "teal", "green"))
        m.r("head", s * 3.5, 37, -7, 5, 3, 0, plane(p_leaf, "cream"), (0, s * 20, s * -70), name=f"ear_{n}")
        m.bone(f"ant_{n}", "head", (s * 2.4, 39.5, -8), (18, 0, s * 26)); m.b(f"ant_{n}", s * 2.4, 39, -8, 2, 11, 2, bk.but(lift=.12))
        m.r(f"ant_{n}", s * 2.4, 43, -8, 1.6, 8, 1.6, bk.but(lift=.15), (-52, 0, 0)); m.bone(f"an2_{n}", f"ant_{n}", (s * 2.4, 49, -8), (-20, 0, s * 26)); m.b(f"an2_{n}", s * 2.4, 48.6, -8, 1.6, 10, 1.6, bk.but(lift=.18)); m.r(f"an2_{n}", s * 2.4, 52, -8, 1.4, 7, 1.4, bk.but(lift=.2), (0, 0, s * 50)); m.r(f"an2_{n}", s * 2.4, 54, -8, 1.2, 6, 1.2, bk.but(lift=.2), (-60, 0, 0))
        for y in (44, 50): m.b(f"ant_{n}", s * 2.4, y, -8, 2.8, 1.6, 2.8, Mat("glow", "teal", "green"))
        for p, z, up in (("f", -6, 19), ("b", 10, 20)):
            m.bone(f"{p}leg_{n}", "chest" if p == "f" else "body", (s * 4, up, z)); m.b(f"{p}leg_{n}", s * 4.2, up - 10, z, 4 if p == "f" else 5, 11, 4.4 if p == "f" else 6, bk)
            m.bone(f"{p}shin_{n}", f"{p}leg_{n}", (s * 4.2, up - 9.5, z)); m.b(f"{p}shin_{n}", s * 4.2, 1.6, z, 2.6, up - 11, 2.6, bn.but(lift=-.1)); m.b(f"{p}shin_{n}", s * 4.2, 0, z - .4, 3.4, 2.4, 3.8, Mat("stone", "basalt"))
    m.bone("tail", "body", (0, 23, 11), (-40, 0, 0)); m.b("tail", 0, 15, 11, 5, 8, 0, plane(p_fringe, "teal"))
    m.roles = dict(body="body", head="head", neck="neck", jaw="jaw", legs=quad_legs(.6, 32, 50), bob=1.1, lean=0, breathe=["chest", "body"], springs=[["ear_r", 120, 7, 1.2], ["ear_l", 120, 7, 1.2], ["mane", 60, 4, 1.2], ["tail", 60, 5, 1.2], ["neck", 140, 14, .3]])
    m.clip("stomp", 1.6, [.84], {"root.rx": "0:0 .5:-34 .66:-36 .84:6i 1:0", "root.ty": "0:0 .5:4 .66:4.4 .84:-1i 1:0", "fleg_r.rx": "0:0 .5:-52 .7:-60 .84:0i", "fleg_l.rx": "0:0 .5:-40 .7:-50 .84:0i", "fshin_r.rx,fshin_l.rx": "0:0 .5:80 .7:70 .83:0i", "bleg_r.rx,bleg_l.rx": "0:0 .5:34 .66:34 .84:-6i 1.1:0", "neck.rx": "0:0 .5:16 .7:20 .86:-26i 1.1:-8 1.6:0", "head.rx": "0:0 .5:-20 .86:20i 1.6:0", "jaw.rx": "0:0 .5:30 .9:10 1.6:0"})
    m.clip("gore", 1.1, [.5], {"neck.rx": "0:0 .3:52 .5:10i .62:-30o 1.1:0", "head.rx": "0:0 .3:40 .5:10i .62:-34o 1.1:0", "body.rx": "0:0 .3:8 .5:-6i 1.1:0", "root.tz": "0:0 .3:4 .5:-6i 1.1:0", "head.rz": "0:0 .3:14 .55:-14 1.1:0"})
    death_fall(m, legs=["fleg_r", "bleg_l", "fleg_l", "bleg_r"], head="neck", drop=-12, len_=1.6)
    m.save()


# ==== Frostmere ==================================================================================================
@creature
def frostfang():
    m = M("frostfang", (1.2, 1.4), walk=1.05)
    fur = Mat("fur", "fur_white"); dk = Mat("fur", "ice", lift=-.12); ic = Mat("ice", "ice", "cyan", gi=.5)
    m.bone("body", "root", (0, 12, 6)); m.b("body", 0, 9, 6, 7, 7, 10, fur)
    m.bone("chest", "body", (0, 13, 1)); m.b("chest", 0, 8, -2.5, 10, 10, 10, fur.but(lift=.04)); m.b("chest", 0, 7.2, -4, 8, 4, 8, fur.but(lift=.12))
    for i, (y, z, h, a) in enumerate(((17, -5, 6, 40), (17.4, -1.5, 8, 50), (17, 2, 6, 58))): m.r("chest", 0, y, z, 2, h, 2, ic, (-a, 0, 0)); m.r("chest", 2.6 * (-1) ** i, y - .6, z + 1, 1.6, h - 2, 1.6, ic, (-a, 0, 24 * (1 if i % 2 else -1) * -1))
    m.r("body", 0, 15.4, 4, 1.8, 5, 1.8, ic, (-60, 0, 0)); m.r("body", 0, 15.4, 8, 1.6, 4, 1.6, ic, (-60, 0, 0))
    m.bone("neck", "chest", (0, 15, -6), (0, 0, 0)); m.b("neck", 0, 10.6, -8, 8, 8, 6, fur.but(lift=.08))
    m.bone("head", "neck", (0, 15.5, -10)); m.b("head", 0, 12, -13, 8, 7, 7, fur); m.b("head", 0, 12.4, -18.4, 4.4, 4, 6, dk.but(lift=.1)); m.b("head", 0, 15.2, -21, 2, 1.4, 1, Mat("flat", "void"))
    m.bone("jaw", "head", (0, 12.6, -14)); m.b("jaw", 0, 10.6, -17.6, 3.8, 1.8, 6.4, dk)
    for s, n in SIDES:
        m.b("head", s * 1.8, 8.4, -20.4, 1, 4.4, 1.2, Mat("bone", "bone")); m.b("head", s * 2.6, 15.6, -16.7, 1.8, 1.4, .6, Mat("glow", "cyan", "cyan"))
        m.r("head", s * 2.8, 18.4, -11, 3, 5, 1.6, dk, (10, 0, s * 12), name=f"ear_{n}"); m.r("head", s * 4.4, 11.6, -11, 3, 5, 0, plane(p_fringe, "snow"), (0, s * 50, 0), piv=(s * 4.2, 16.5, -11))
        for p, z, y in (("f", -4, 11), ("b", 9, 11)):
            m.bone(f"{p}leg_{n}", "chest" if p == "f" else "body", (s * 3.6, y, z)); m.b(f"{p}leg_{n}", s * 4, 4.6, z, 3.6, 8, 4.6, fur); m.bone(f"{p}shin_{n}", f"{p}leg_{n}", (s * 4, 5.2, z)); m.b(f"{p}shin_{n}", s * 4, 0, z + (.2 if p == "f" else .8), 2.8, 5.6, 2.8, dk.but(lift=.05)); m.b(f"{p}shin_{n}", s * 4, 0, z - 1, 3.4, 1.8, 4.6, fur)
    m.bone("t1", "body", (0, 14, 11), (-24, 0, 0)); m.b("t1", 0, 12, 14, 4, 4, 7, fur); m.bone("t2", "t1", (0, 14, 17), (18, 0, 0)); m.b("t2", 0, 11.4, 20, 5, 5, 7, fur.but(lift=.05)); m.bone("t3", "t2", (0, 14, 23), (14, 0, 0)); m.b("t3", 0, 12.6, 25, 3, 3, 5, dk)
    m.roles = dict(body="body", head="head", neck="neck", jaw="jaw", legs=quad_legs(.72, 38, 54), bob=1.1, lean=2, breathe=["chest"], chains=[dict(b=["t1", "t2", "t3"], amp=9, f=2, lag=.7)], springs=[["t1", 50, 5, .9], ["t2", 45, 4.5, .9], ["t3", 40, 4, 1], ["ear_r", 140, 7, 1.2], ["ear_l", 140, 7, 1.2]])
    m.clip("bite", .75, [.36], {"neck.rx": "0:0 .22:-26 .36:22i .75:0", "head.rx": "0:0 .22:-12 .37:8i .75:0", "jaw.rx": "0:0 .24:52 .37:0i .5:14 .75:0", "root.tz": "0:0 .22:2.5 .36:-5i .75:0", "head.rz": "0:0 .38:0 .46:16 .56:-12 .75:0", "chest.rx": "0:0 .22:-8 .37:8i .75:0"})
    m.clip("pounce", 1.15, [.62], {"root.ty": "0:0 .3:-2.6 .4:-2.8 .5:1o .62:0", "root.rx": "0:0 .36:8 .5:-26o .64:22i .85:0", "fleg_r.rx,fleg_l.rx": "0:0 .36:20 .5:-86o .64:-20i .8:0", "bleg_r.rx,bleg_l.rx": "0:0 .36:-24 .5:64o .66:-10 .85:0", "bshin_r.rx,bshin_l.rx": "0:0 .36:-30 .5:20 .8:0", "neck.rx": "0:0 .36:-14 .5:-20 .64:26i 1.15:0", "jaw.rx": "0:0 .36:20 .5:54 .64:0i 1.15:0", "t1.rx": "0:0 .36:20 .55:-34 1.15:0"})
    m.clip("howl", 1.8, [.6], {"neck.rx": "0:0 .3:14 .6:-46 1.3:-50 1.8:0", "head.rx": "0:0 .3:10 .6:-34 1.3:-38 1.8:0", "jaw.rx": "0:0 .3:0 .65:34 1.3:30 1.8:0", "chest.rx": "0:0 .6:-10 1.3:-10 1.8:0", "t1.rx": "0:0 .6:26 1.3:22 1.8:0", "chest.sx,chest.sz": "0:0 .35:.08 .7:.02 1.8:0"})
    death_fall(m, legs=["fleg_r", "bleg_l", "fleg_l", "bleg_r"], head="neck", drop=-8, len_=1.4)
    m.save()


@creature
def iciclewraith():
    m = M("iciclewraith", (.9, 2.3), walk=.7)
    rb = Mat("cloth", "deep", lift=.05); ic = Mat("ice", "ice", "cyan", gi=.6); 
    m.bone("body", "root", (0, 20, 0)); m.b("body", 0, 17, 0, 9, 12, 6, rb); m.b("body", 0, 25.4, 0, 14, 4, 8, rb.but(lift=.12))
    for s, n in SIDES: m.r("body", s * 6, 28, 0, 3, 8, 3, ic, (0, 0, s * -24)); m.r("body", s * 4, 28.6, 2, 2, 6, 2, ic, (-20, 0, s * -10))
    pr = "body"
    for i, (y, w) in enumerate(((17, 10), (12.6, 8.4), (8.4, 6.4), (4.6, 4))):
        q = f"sk{i}"; m.bone(q, pr, (0, y, 0), (4 * i, 0, 0)); m.b(q, 0, y - 4.6, 0, w, 5, w * .7, rb.but(lift=-.03 * i)); pr = q
        for z, ry in ((-w * .36, 0), (w * .36, 0)): m.r(q, 0, y - 6, z, w + 1, 6, 0, plane(p_fringe, "ice"), (0, ry, 0), piv=(0, y, z))
    m.r("sk3", 0, 0, 0, 2, 4, 2, ic, (0, 45, 0), piv=(0, 1, 0))
    m.bone("head", "body", (0, 29, 0)); m.b("head", 0, 29, 0, 8, 9, 8, rb.but(lift=.02)); m.b("head", 0, 30, -4.1, 5.6, 6.6, .6, Mat("flat", "void")); m.b("head", 0, 30.4, -3.6, 5, 5, 1.6, Mat("ice", "ice", lift=-.05))
    for s, n in SIDES: m.b("head", s * 1.4, 33, -4.7, 1.4, 1.8, .5, Mat("glow", "cyan", "cyan")); m.r("head", s * 3.4, 37, 0, 2, 7, 2, ic, (6, 0, s * 18))
    m.r("head", 0, 37.4, 0, 2.6, 10, 2.6, ic, (4, 45, 0)); m.r("head", 0, 37, 4, 7, 8, 3, rb, (-24, 0, 0), piv=(0, 38, 3))
    for s, n in SIDES:
        m.bone(f"arm_{n}", "body", (s * 7, 27, 0), (-30, 0, s * 12)); m.b(f"arm_{n}", s * 8, 18, 0, 4, 10, 4, rb.but(lift=.05)); m.r(f"arm_{n}", s * 8, 14, 1.6, 5, 9, 0, plane(p_fringe, "deep"), (0, 0, 0), piv=(s * 8, 22, 1.6), name=f"slv_{n}")
        m.bone(f"fore_{n}", f"arm_{n}", (s * 8, 18.6, 0), (-40, 0, 0)); m.b(f"fore_{n}", s * 8, 12, 0, 2.6, 7, 2.6, ic); 
        for k in (-1, 0, 1): m.r(f"fore_{n}", s * 8 + k * 1.2, 6, -.4, 1, 6.4, 1, ic, (k * 4, 0, k * 14), piv=(s * 8 + k * 1.1, 12.4, 0))
    m.bone("orbit", "root", (0, 22, 0))
    for k in range(3):
        a = k * 2.094; m.r("orbit", 13 * math.sin(a), 20, 13 * math.cos(a), 2, 6, 2, ic, (12, 0, 12), name=f"sh{k}")
    m.roles = dict(body="body", head="head", float=1.8, lean=9, arms=[["arm_r", "fore_r"], ["arm_l", "fore_l"]], armAmp=8, chains=[dict(b=["sk0", "sk1", "sk2", "sk3"], ax=0, amp=5, f=1.9, lag=.8, walk=.8), dict(b=["sk1", "sk2", "sk3"], ax=2, amp=4, f=1.3, lag=.7)], spins=[["orbit", 1, 70]], breathe=["body"],
                   springs=[["sk0", 40, 5, .5], ["sk1", 36, 4.5, .6], ["sk2", 32, 4, .7], ["sk3", 30, 4, .8], ["slv_r", 50, 4, 1.2], ["slv_l", 50, 4, 1.2]])
    m.clip("shards", 1.35, [.6, .72, .84], {"arm_r.rx": "0:0 .45:-150 .6:-70i .9:-64 1.35:0", "arm_l.rx": "0:0 .45:-140 .7:-70i .9:-64 1.35:0", "fore_r.rx,fore_l.rx": "0:0 .45:-40 .65:34i .9:28 1.35:0", "body.rx": "0:0 .45:-18 .62:16i 1.35:0", "head.rx": "0:0 .45:-10 .62:6 1.35:0", "orbit.ty": "0:0 .45:12 .8:4 1.35:0", "orbit.ry": "0:0 .45:90 .8:300 1.35:360", "root.tz": "0:0 .45:3 .62:-2i 1.35:0"})
    m.clip("nova", 1.7, [.95], {"arm_r.rz": "0:0 .7:-34 .95:86i 1.2:70 1.7:0", "arm_l.rz": "0:0 .7:34 .95:-86i 1.2:-70 1.7:0", "arm_r.rx,arm_l.rx": "0:0 .7:-80 .95:-20i 1.7:0", "body.rx": "0:0 .7:26 .95:-20i 1.7:0", "head.rx": "0:0 .7:24 .97:-30i 1.7:0", "root.ty": "0:0 .7:-3 .95:4i 1.7:0", "orbit.sx,orbit.sz": "0:0 .7:-.7 .95:.7i 1.7:0", "orbit.ry": "0:0 .7:300 1.7:720"})
    death_spin(m, drop=-10, len_=1.6)
    m.save()


@creature
def glaciercrab():
    m = M("glaciercrab", (1.9, 1.5), walk=1.1)
    sh = Mat("chitin", "deep", band=7, lift=.1); ic = Mat("ice", "ice", "cyan", gi=.45); be = Mat("hide", "snow", lift=-.05)
    m.bone("body", "root", (0, 9, 0)); m.b("body", 0, 6, 0, 20, 6, 15, sh); m.b("body", 0, 5, 0, 16, 2, 12, be)
    m.bone("shell", "body", (0, 11, 1)); m.b("shell", 0, 11, 1, 17, 5, 14, Mat("stone", "slate", top=Mat("fur", "snow"), topd=2))
    for x, z, w, h, rx, rz in ((0, 1, 6, 15, 4, 0), (-5, 3, 5, 11, -8, 20), (5, 2, 5, 12, 6, -20), (-2.5, -4, 4, 8, 20, 10), (4, 6, 4, 8, -26, -10), (-7, -2, 3, 6, 10, 36), (7.6, -2, 3, 6, 12, -38)): m.r("shell", x, 14, z, w, h, w, ic, (rx, 20 * x, rz))
    for s, n in SIDES:
        m.bone(f"eye_{n}", "body", (s * 3, 10.5, -7), (12, 0, s * 8)); m.b(f"eye_{n}", s * 3, 10, -7.4, 1.4, 5, 1.4, sh); m.b(f"eye_{n}", s * 3, 14.4, -7.4, 2.8, 2.8, 2.8, Mat("glow", "cyan", "cyan"))
        m.r("body", s * 2, 5, -7.6, 2, 4, 1.4, be, (18, 0, s * 12), piv=(s * 2, 8.6, -7.4), name=f"mand_{n}")
        m.bone(f"arm_{n}", "body", (s * 9, 9, -6), (0, s * 34, 0)); m.r(f"arm_{n}", s * 9, 7.6, -8, 4, 4, 9, sh, (0, s * -10, 0), piv=(s * 9, 9, -4)); 
        big = 1.35 if s < 0 else 1
        m.bone(f"claw_{n}", f"arm_{n}", (s * 10, 9, -12), (0, s * -44, 0)); m.b(f"claw_{n}", s * 10, 9 - 3.6 * big, -12 - 4 * big, 6 * big, 7.2 * big, 8 * big, sh.but(lift=.16)); m.b(f"claw_{n}", s * 10, 9 - 3.6 * big, -12 - 11 * big, 4.6 * big, 3 * big, 7 * big, ic)
        m.bone(f"pinch_{n}", f"claw_{n}", (s * 10, 9 + 1 * big, -12 - 7 * big), (-16, 0, 0)); m.b(f"pinch_{n}", s * 10, 9 + .4 * big, -12 - 11 * big, 4.6 * big, 3 * big, 8 * big, ic.but(lift=.06))
        for k, (z, yaw) in enumerate(((-2, -26), (2, 0), (6, 28))):
            q = f"{n}{k}"; m.bone(f"hip_{q}", "body", (s * 9, 8, z), (0, s * yaw, 0)); m.r(f"hip_{q}", s * 9, 7, z, 3, 9, 3, sh, (0, 0, s * 64), name=f"th_{q}"); m.bone(f"tib_{q}", f"th_{q}", (s * 9, 15, z), (0, 0, s * 84)); m.b(f"tib_{q}", s * 9, 14.6, z, 2, 11.5, 2, ic.but(glow=None, lift=-.1))
    leg = [dict(b=[f"hip_{n}{k}"], ph=(k * .5 + (0 if s < 0 else .5)) % 1, amp=20, knee=20, f=1.0, sprawl=1, side=s) for s, n in SIDES for k in range(3)]
    m.roles = dict(body="body", legs=leg, bob=.7, lean=0, breathe=["body"], chains=[dict(b=["mand_r"], ax=2, amp=12, f=5, lag=0), dict(b=["mand_l"], ax=2, amp=-12, f=5, lag=0), dict(b=["pinch_r"], ax=0, amp=6, f=2, lag=0), dict(b=["pinch_l"], ax=0, amp=6, f=2.3, lag=0)], springs=[["eye_r", 100, 6, 1.5], ["eye_l", 100, 6, 1.5], ["shell", 160, 10, .25]])
    m.clip("snap", 1.1, [.5], {"arm_r.ry": "0:0 .32:-44 .5:36i .64:30 1.1:0", "claw_r.ry": "0:0 .32:-20 .5:26i 1.1:0", "pinch_r.rx": "0:0 .32:-42 .5:14i .62:2 1.1:0", "body.ry": "0:0 .32:20 .5:-22i 1.1:0", "arm_l.ry": "0:0 .32:20 .6:-10 1.1:0", "root.tz": "0:0 .32:2 .5:-4i 1.1:0", "claw_r.rx": "0:0 .32:-20 .5:6i 1.1:0"})
    m.clip("pound", 1.5, [.8], {"arm_r.rx,arm_l.rx": "0:0 .5:-66 .65:-72 .8:16i .95:6 1.5:0", "body.rx": "0:0 .5:-24 .65:-27 .8:8i 1:0", "root.ty": "0:0 .5:2 .8:-2.4i 1:0", "pinch_r.rx,pinch_l.rx": "0:0 .5:-40 .8:10i 1.5:0", "eye_r.rx,eye_l.rx": "0:0 .8:0 .9:26 1.1:0"})
    m.clip("guard", 2.4, [.4], {"root.ty": "0:0 .35:-5 2:-5 2.4:0", "arm_r.ry": "0:0 .35:50 2:46 2.4:0", "arm_l.ry": "0:0 .35:-50 2:-46 2.4:0", "eye_r.sy,eye_l.sy": "0:0 .3:-.8 2:-.8 2.4:0", "shell.sx,shell.sy,shell.sz": "0:0 .4:.14b 1:.08 1.6:.13 2.4:0", **{f"hip_{n}{k}.rz": f"0:0 .35:{s*30} 2:{s*30} 2.4:0" for s, n in SIDES for k in range(3)}})
    m.clip("death", 1.5, [], j({"root.rz": "0:0 .3:-10 .8:170i .95:184o 1.1:178", "root.ty": "0:0 .4:9 .85:13i 1:12", "arm_r.ry": "0:0 1:30", "arm_l.ry": "0:0 1:-30"}, {f"hip_{n}{k}.rz": f"0:0 .5:{s*20} .9:{-s*20} 1.4:{-s*(44+k*5)}" for s, n in SIDES for k in range(3)}))
    m.save()


@creature
def snowlurker():
    m = M("snowlurker", (1.2, 2.2), walk=.8)
    sk = Mat("scale", "fur_white", s=4, lift=-.04); bl = Mat("hide", "ice", lift=-.1); pk = Mat("flesh", "red"); tooth = Mat("bone", "bone")
    m.bone("body", "root", (0, 0, 2)); m.b("body", 0, -6, 2, 14, 12, 14, sk); m.b("body", 0, -1, 2, 20, 3, 20, Mat("fur", "snow", lift=.05))
    pr, y = "body", 5
    for i, w in enumerate((12.6, 11.6, 11, 11.6)):
        q = f"s{i+1}"; m.bone(q, pr, (0, y, 2), ((-10, 10, 14, 12)[i], 0, 0)); m.b(q, 0, y, 2, w, 7.6, w, sk.but(lift=.02 * i)); m.b(q, 0, y + .4, 2 - w / 2 - .3, w - 4, 6.6, 1, bl)
        for s, n in SIDES: m.r(q, s * w / 2, y + 3, 4, 5, 6, 0, plane(p_fin, "ice", "cyan"), (0, s * -30, s * -70), name=f"fn{i}_{n}")
        m.r(q, 0, y + 3, 2 + w / 2, 0, 6, 6, plane(p_fin, "ice", "cyan"), (-30, 0, 0), name=f"bf{i}")
        pr, y = q, y + 7
    m.bone("head", "s4", (0, 33, 2), (40, 0, 0)); m.b("head", 0, 32, 2, 13, 5, 13, sk.but(lift=.08)); m.b("head", 0, 36.4, 2, 9, 1, 9, pk)
    for k in range(6):
        a = k * math.pi / 3; m.bone(f"pt{k}", "head", (5 * math.sin(a), 36.5, 2 + 5 * math.cos(a)), (0, 0, 0)); g = m.bone(f"pe{k}", f"pt{k}", (5 * math.sin(a), 36.5, 2 + 5 * math.cos(a)), (0, math.degrees(a), 0)); 
        cx, cz = 5 * math.sin(a), 2 + 5 * math.cos(a); m.bone(f"pp{k}", f"pe{k}", (cx, 36.5, cz), (-14, 0, 0)); m.b(f"pp{k}", cx, 36, cz + .6, 5.4, 9, 1.6, sk.but(lift=.1), faces=dict(front=pk, back=sk)); 
        m.b(f"pp{k}", cx - 1.4, 40, cz - .8, .9, .9, 1.8, tooth); m.b(f"pp{k}", cx + 1.4, 42.5, cz - .8, .9, .9, 1.8, tooth); m.b(f"pp{k}", cx, 38, cz - .8, .9, .9, 1.8, tooth)
        m.b(f"pp{k}", cx, 41, cz + 1.4, 1.6, 1.6, .6, Mat("glow", "cyan", "cyan"))
    pet = lambda txt: {f"pp{k}.rx": txt for k in range(6)}
    m.roles = dict(body="body", head="head", bob=0, chains=[dict(b=["s1", "s2", "s3", "s4"], ax=2, amp=5, f=1.5, lag=.8, walk=1.2), dict(b=["s1", "s2", "s3", "s4"], ax=0, amp=3, f=1.1, lag=.7)] + [dict(b=[f"pp{k}"], ax=0, amp=5, f=2.2, lag=0, ph=k * .6) for k in range(6)], breathe=["s1", "s2", "s3"], springs=[["s2", 60, 7, .5], ["s3", 55, 6, .6], ["s4", 50, 6, .7], ["head", 60, 6, .7]] + [[f"bf{i}", 70, 5, 1.2] for i in range(4)])
    m.clip("chomp", 1.05, [.5], j(pet("0:0 .32:46 .5:-20i .62:-8 1.05:0"), {"s1.rx": "0:0 .32:-24 .5:26i .7:18 1.05:0", "s2.rx": "0:0 .32:-22 .52:18i 1.05:0", "s3.rx": "0:0 .32:-14 .52:18i 1.05:0", "head.rx": "0:0 .32:-20 .5:24i 1.05:0"}))
    m.clip("erupt", 1.5, [.55], j(pet("0:0 .2:0 .55:56o .8:50 1.1:-16 1.5:0"), {"root.ty": "0:0 .22:-40 .4:-40 .56:6i .7:-2 .85:0", "root.sx,root.sz": "0:0 .4:-.1 .56:.1i .8:0", "s1.rx,s2.rx": "0:0 .56:-8 .8:8 1.5:0", "root.ry": "0:0 .4:0 .7:160o 1.5:360"}))
    m.clip("spit", 1.2, [.6], j(pet("0:0 .4:-10 .6:44i .8:30 1.2:0"), {"s2.rx,s3.rx": "0:0 .42:-20 .6:14i 1.2:0", "s1.sx,s1.sz": "0:0 .2:.2 .4:0", "s2.sx,s2.sz": "0:0 .2:0 .34:.24 .5:0", "s3.sx,s3.sz": "0:0 .34:0 .46:.24 .6:0", "head.rx": "0:0 .42:-14 .6:10i 1.2:0"}))
    m.clip("death", 1.7, [], j(pet("0:0 .3:50 1.2:20"), {"s1.rx": "0:0 .3:-16 .9:30i 1.2:26", "s2.rx": "0:0 .3:-14 .95:34i", "s3.rx,s4.rx": "0:0 .35:-10 1:30i", "s2.rz": "0:0 .4:14 1:-16", "root.ty": "0:0 1:0 1.7:-20i"}))
    m.save()


@creature
def rimeharpy():
    m = M("rimeharpy", (1.1, 2.0), fly=1, walk=.8)
    fe = Mat("fur", "ice"); wh = Mat("fur", "snow"); sk = Mat("hide", "snow", lift=.05); gd = Mat("metal", "gold")
    m.bone("body", "root", (0, 16, 0), (10, 0, 0)); m.b("body", 0, 11, 0, 7, 5, 5, fe); m.b("body", 0, 15.6, 0, 8, 7, 5.4, wh); m.b("body", 0, 20, -.2, 8.6, 2.4, 6, gd)
    m.bone("head", "body", (0, 23, 0), (-10, 0, 0)); m.b("head", 0, 23, 0, 7, 7, 7, sk); m.b("head", 0, 25.4, -4.6, 2.2, 2.2, 3, gd); m.b("head", 0, 24.6, -4, 1.8, 1, 2, gd.but(lift=-.1)); m.b("head", 0, 29, .4, 7.6, 2, 7.6, fe)
    for i, (x, rz) in enumerate(((0, 0), (-2, 22), (2, -22))): m.r("head", x, 30, 2, 4, 9 - abs(x), 0, plane(p_leaf, "ice"), (-34, 0, rz), name=f"cr{i}")
    m.r("head", 0, 18, 3.8, 7, 11, 0, plane(p_fringe, "ice"), (8, 0, 0), piv=(0, 29, 3.8), name="hair")
    for s, n in SIDES:
        m.b("head", s * 1.8, 26.6, -3.7, 1.8, 1.4, .5, Mat("glow", "cyan", "cyan"))
        gp = lambda ramp: plane(p_feather, ramp)
        m.bone(f"w1_{n}", "body", (s * 3.6, 21, 1.4), (0, s * 12, 0)); m.b(f"w1_{n}", s * 8.6, 20.4, 1.4, 10, 1.8, 1.8, fe); m.b(f"w1_{n}", s * 8.6, 21, 7, 10, 0, 11, gp("ice"))
        m.bone(f"w2_{n}", f"w1_{n}", (s * 13.4, 21, 1.4), (0, s * -14, 0)); m.b(f"w2_{n}", s * 19, 20.6, 1.4, 11.5, 1.4, 1.4, fe); m.b(f"w2_{n}", s * 19, 21, 8, 12, 0, 13, gp("snow")); 
        m.bone(f"w3_{n}", f"w2_{n}", (s * 24.6, 21, 1.4), (0, s * -20, 0)); m.b(f"w3_{n}", s * 28.6, 21, 7, 9, 0, 12, gp("ice"))
        m.bone(f"leg_{n}", "body", (s * 2, 11.6, .4), (20, 0, 0)); m.b(f"leg_{n}", s * 2, 6.4, .4, 3.4, 6, 3.6, fe); m.bone(f"shin_{n}", f"leg_{n}", (s * 2, 7, .4), (30, 0, 0)); m.b(f"shin_{n}", s * 2, 1.6, .4, 1.4, 5.6, 1.4, gd)
        for k, a in enumerate((-24, 0, 24)): m.r(f"shin_{n}", s * 2, .8, -1.6, 1, 1.2, 4, gd, (20, a, 0), piv=(s * 2, 1.8, .2))
    for i, a in enumerate((-22, 0, 22)): m.r("body", 0, 11.6, 2, 4.6, 0, 12, plane(p_feather, "ice"), (-34, a, 0), piv=(0, 12, 2), name=f"tl{i}")
    m.roles = dict(body="body", head="head", wings=[dict(b=[f"w1_{n}", f"w2_{n}", f"w3_{n}"], side=s, amp=38, f=8.4) for s, n in SIDES], breathe=["body"], springs=[["hair", 60, 4.5, 1.2], ["cr0", 90, 5, 1.2], ["cr1", 90, 5, 1.2], ["cr2", 90, 5, 1.2], ["leg_r", 40, 5, .8], ["leg_l", 40, 5, .8], ["shin_r", 45, 5, .8], ["shin_l", 45, 5, .8], ["tl0", 60, 5, .8], ["tl1", 60, 5, .8], ["tl2", 60, 5, .8]])
    m.clip("talon", 1.15, [.58], {"body.rx": "0:0 .32:36 .44:40 .58:-46i .75:-34 1.15:0", "leg_r.rx,leg_l.rx": "0:0 .32:30 .58:-70i .75:-50 1.15:0", "shin_r.rx,shin_l.rx": "0:0 .32:30 .58:-24i 1.15:0", "w1_r.rz": "0:0 .4:58 .6:20 1.15:0", "w1_l.rz": "0:0 .4:-58 .6:-20 1.15:0", "w2_r.rz": "0:0 .4:24 1.15:0", "w2_l.rz": "0:0 .4:-24 1.15:0", "head.rx": "0:0 .32:-24 .6:30 1.15:0"})
    m.clip("gust", 1.4, [.66], {"w1_r.rz": "0:0 .45:64 .66:-46i .9:-30 1.4:0", "w1_l.rz": "0:0 .45:-64 .66:46i .9:30 1.4:0", "w1_r.ry": "0:0 .45:34 .66:-50i 1.4:0", "w1_l.ry": "0:0 .45:-34 .66:50i 1.4:0", "w2_r.rz": "0:0 .5:20 .7:-34i 1.4:0", "w2_l.rz": "0:0 .5:-20 .7:34i 1.4:0", "body.rx": "0:0 .45:-30 .66:20i 1.4:0", "root.tz": "0:0 .45:-2 .68:5 1.4:0", "root.ty": "0:0 .45:4 .68:-1 1.4:0"})
    death_spin(m, drop=-12, len_=1.5)
    m.save()


@creature
def hoarram():
    m = M("hoarram", (1.5, 1.8), walk=.85)
    wl = Mat("fur", "snow", lift=-.03); dk = Mat("hide", "fur_grey", lift=-.06); hn = Mat("bone", "sand"); ic = Mat("ice", "ice", "cyan", gi=.5)
    m.bone("body", "root", (0, 14, 5)); m.b("body", 0, 9, 5.5, 14, 13, 12, wl); 
    m.bone("chest", "body", (0, 15, 0)); m.b("chest", 0, 8.6, -4, 16, 15, 11, wl.but(lift=.05))
    for z, y in ((-4, 8.6), (6, 9)):
        for s in (-1, 1): m.r("chest" if z < 0 else "body", s * 7.6, y - 5, z, 11, 6, 0, plane(p_fringe, "snow"), (0, 90, 0), piv=(s * 7.8, y + .6, z), name=f"fr{z}{s}")
    for x, z, h in ((-3, -5, 6), (3, -3, 7), (0, 1, 5), (-4, 1, 4)): m.r("chest", x, 23, z, 2.4, h, 2.4, ic, (-20, 30 * x, x * -5))
    m.bone("neck", "chest", (0, 18, -8), (10, 0, 0)); m.b("neck", 0, 12, -10, 9, 10, 6, wl)
    m.bone("head", "neck", (0, 18, -12)); m.b("head", 0, 13, -15.5, 8, 9, 7, dk); m.b("head", 0, 11, -19, 5.6, 6, 5, dk.but(lift=.08)); m.b("head", 0, 20, -17, 9, 4, 6, hn.but(lift=.03))
    m.bone("jaw", "head", (0, 12, -15)); m.b("jaw", 0, 9.4, -18, 4.6, 2, 6, dk); m.r("jaw", 0, 4, -17, 4, 6, 0, plane(p_fringe, "snow"), (0, 0, 0), piv=(0, 9.6, -17), name="beard")
    for s, n in SIDES:
        m.b("head", s * 3.4, 16.6, -18.8, 1.8, 1.6, .8, Mat("glow", "cyan", "cyan"))
        m.bone(f"h1_{n}", "head", (s * 4, 21.5, -15), (-50, 0, s * 24)); m.b(f"h1_{n}", s * 5, 20, -15, 6, 8, 6, hn)
        m.bone(f"h2_{n}", f"h1_{n}", (s * 5, 27, -15), (-74, 0, s * 8)); m.b(f"h2_{n}", s * 5, 26.4, -15, 5.2, 8, 5.2, hn.but(lift=.04)); m.bone(f"h3_{n}", f"h2_{n}", (s * 5, 33.6, -15), (-74, 0, s * 4)); m.b(f"h3_{n}", s * 5, 33, -15, 4.2, 7, 4.2, hn.but(lift=.08)); m.bone(f"h4_{n}", f"h3_{n}", (s * 5, 39.4, -15), (-60, 0, s * 10)); m.b(f"h4_{n}", s * 5, 39, -15, 3, 6, 3, ic)
        for p, z in (("f", -5), ("b", 9)):
            m.bone(f"{p}leg_{n}", "chest" if p == "f" else "body", (s * 4.6, 10.5, z)); m.b(f"{p}leg_{n}", s * 4.8, 4.6, z, 5, 7, 5.4, wl.but(lift=-.08)); m.bone(f"{p}shin_{n}", f"{p}leg_{n}", (s * 4.8, 5.4, z)); m.b(f"{p}shin_{n}", s * 4.8, 0, z, 3.4, 6, 3.4, dk); m.b(f"{p}shin_{n}", s * 4.8, 0, z - .3, 4.2, 2, 4.4, Mat("stone", "basalt"))
    m.r("body", 0, 15, 12.6, 4, 4, 4, wl, (30, 0, 0))
    m.roles = dict(body="body", head="head", neck="neck", jaw="jaw", legs=quad_legs(.66, 32, 44), bob=1.1, lean=0, breathe=["chest", "body"], springs=[[f"fr{z}{s}", 50, 4, 1.4] for z in (-4, 6) for s in (-1, 1)] + [["beard", 50, 4, 1.6]])
    m.clip("headbutt", 1.1, [.52], {"neck.rx": "0:0 .32:-34 .52:36i .64:20 1.1:0", "head.rx": "0:0 .32:20 .52:26i 1.1:0", "root.tz": "0:0 .34:5 .52:-7i .66:-4 1.1:0", "root.rx": "0:0 .32:-14 .52:6i 1.1:0", "fleg_r.rx,fleg_l.rx": "0:0 .32:-30 .5:16i 1.1:0", "fshin_r.rx,fshin_l.rx": "0:0 .3:50 .5:0i"})
    m.clip("charge", 2.2, [.8], {"neck.rx": "0:0 .5:44 1.9:40 2.2:0", "head.rx": "0:0 .5:26 1.9:24 2.2:0", "fleg_r.rx": "0:0 .16:-50 .3:24 .42:-50 .56:24 .7:0", "fshin_r.rx": "0:0 .16:60 .3:0 .42:60 .56:0", "body.rx": "0:0 .5:6 1.9:4 2.2:0", "root.ty": "0:0 .4:-1.4 .8:0"})
    death_fall(m, legs=["fleg_r", "bleg_l", "fleg_l", "bleg_r"], head="neck", drop=-8, side=-1, len_=1.5)
    m.save()
