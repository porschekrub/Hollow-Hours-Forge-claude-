"""Projectiles, ground hazards and the altar's floating heart."""
from core import *


def bolt(name, f, spin=None):
    def g():
        m = M(name, (.6, .6)); m.bone("body", "root", (0, 5, 0)); f(m); m.roles = dict(spins=[["body", *spin]] if spin else []); m.save()
    g.__name__ = name; ALL.append(g)


ic = Mat("ice", "ice", "cyan", gi=.7)
def shard(mat, w=2.4, l=11): return lambda m: (m.b("body", 0, 5 - w / 2, 0, w, w, l, mat), m.b("body", 0, 5 - w * .8, 1, w * 1.6, w * 1.6, l * .4, mat), m.b("body", 0, 5 - w * .3, -l * .5, w * .6, w * .6, l * .4, mat))
def orb(mat, w=7, mat2=None): return lambda m: (m.b("body", 0, 5 - w / 2, 0, w, w, w, mat), m.r("body", 0, 5 - w * .42, 0, w * .84, w * .84, w * .84, mat2 or mat, (45, 45, 0), piv=(0, 5, 0)), m.r("body", 0, 5 - w * .42, 0, w * .84, w * .84, w * .84, mat2 or mat, (0, 45, 45), piv=(0, 5, 0)))
bolt("bolt_ice", shard(ic), (2, 500)); bolt("bolt_thorn", shard(Mat("bone", "cactus"), 1.6, 9), (2, 400)); bolt("bolt_needle", shard(Mat("bone", "cream"), 1, 8), (2, 400))
bolt("bolt_venom", orb(Mat("glow", "green", "lime"), 5), (0, 300)); bolt("bolt_fire", orb(Mat("magma", "basalt", "lava", wide=1), 7, Mat("glow", "lava", "lava")), (0, 420)); bolt("bolt_void", orb(Mat("glow", "purple", "violet"), 7, Mat("crystal", "void", "violet", gi=.8)), (1, 300)); bolt("bolt_star", orb(Mat("glow", "star", "white"), 6, Mat("glow", "purple", "pink")), (1, 500))
bolt("bolt_rock", lambda m: (m.b("body", 0, -3, 0, 14, 14, 14, Mat("stone", "slate", top=Mat("fur", "snow"), topd=4)), m.r("body", 0, -2, 0, 12, 12, 12, ic, (30, 40, 20), piv=(0, 5, 0))), (0, 300))
bolt("bolt_disc", lambda m: (m.b("body", 0, 4, 0, 11, 1.4, 11, Mat("metal", "gold")), m.r("body", 0, 4, 0, 11, 1.2, 11, Mat("metal", "gold", lift=.1), (0, 45, 0)), m.b("body", 0, 3.6, 0, 4, 2.4, 4, Mat("glow", "gold", "gold"))), (1, 1400))
bolt("bolt_sonic", lambda m: [m.r("body", 9 * math.sin(k * .785) , 5 + 9 * math.cos(k * .785) - 1, 0, 8, 2, 2, Mat("glow", "teal", "cyan"), (0, 0, -k * 45), piv=(9 * math.sin(k * .785), 5 + 9 * math.cos(k * .785), 0)) for k in range(8)], (2, 60))
bolt("bolt_lance", lambda m: (m.b("body", 0, 4, 0, 2, 2, 34, Mat("glow", "star", "white")), m.b("body", 0, 3, -12, 4, 4, 9, Mat("glow", "purple", "pink")), m.b("body", 0, 4.4, 12, 8, 1, 6, Mat("metal", "gold"))), (2, 500))
def orb_rune(m): # a cut crystal in a gold cage, runes on every side
    m.b("body", 0, 1.5, 0, 7, 7, 7, Mat("crystal", "teal", "cyan", gi=.9)); m.r("body", 0, 1.8, 0, 6.4, 6.4, 6.4, Mat("crystal", "violet", "violet", gi=.7), (45, 0, 45), piv=(0, 5, 0))
    for a in ((0, 0, 0), (90, 0, 0), (0, 0, 90)): m.r("body", 0, 4.2, 0, 9, 1.6, 2, Mat("metal", "gold", lift=.1), a, piv=(0, 5, 0)); m.r("body", 0, 4.2, 0, 2, 1.6, 9, Mat("metal", "gold", lift=.1), a, piv=(0, 5, 0))
bolt("bolt_orb", orb_rune)
bolt("heart", lambda m: (m.b("body", 0, 1, 0, 8, 8, 5, Mat("crystal", "red", "red", gi=.8)), m.r("body", 0, 1, 0, 7, 7, 5.6, Mat("glow", "red", "red"), (0, 0, 45), piv=(0, 5, 0))), (1, 90))


def hazard(name, f, wide=1.6, tall=2.6):
    def g():
        m = M(name, (wide, tall)); m.bone("body", "root", (0, 0, 0)); f(m)
        m.clip("pop", 1.4, [.0], {"body.ty": "0:-46 .12:3o .22:0 1:0 1.4:-46i", "body.sx,body.sz": "0:-.4 .12:.12o .25:0 1.4:0"}); m.save()
    g.__name__ = name; ALL.append(g)


def cluster(mat, n, h, w, r, lean, seed):
    def f(m):
        rng = np.random.default_rng(seed)
        m.r("body", 0, -4, 0, w * 1.3, h + 4, w * 1.3, mat, (float(rng.normal() * 4), 20, float(rng.normal() * 4)))
        for i in range(n):
            a = i * 2 * math.pi / n + float(rng.random()) * .6; hh = h * float(.45 + rng.random() * .35); m.r("body", r * math.sin(a), -4, r * math.cos(a), w, hh + 4, w, mat, (math.cos(a) * lean, float(rng.random() * 50), -math.sin(a) * lean))
    return f


hazard("hz_root", cluster(Mat("bark", "bark", top=Mat("leaf", "moss"), topd=4), 6, 34, 5, 7, 24, 1)); hazard("hz_ice", cluster(ic, 7, 36, 5, 7, 22, 2)); hazard("hz_crystal", cluster(Mat("crystal", "purple", "violet", gi=.7), 7, 34, 5, 7, 24, 3)); hazard("hz_sand", cluster(Mat("stone", "sand", top=Mat("metal", "gold"), topd=3), 5, 32, 6, 7, 16, 4))
hazard("hz_flame", lambda m: [m.r("body", 0, 0, 0, 26, 44, 0, plane(p_flame, "lava", "lava"), (180, k * 45, 0), piv=(0, 0, 0), name=f"f{k}") for k in range(4)])
def pillar(mat, mat2): return lambda m: (m.b("body", 0, 0, 0, 12, 90, 12, mat), m.r("body", 0, 0, 0, 16, 90, 16, mat2, (0, 45, 0)))
hazard("hz_sun", pillar(Mat("glow", "gold", "gold"), Mat("ice", "gold", "gold", gi=.9)), 1.6, 5); hazard("hz_star", pillar(Mat("glow", "star", "white"), Mat("ice", "purple", "pink", gi=.9)), 1.6, 5)
