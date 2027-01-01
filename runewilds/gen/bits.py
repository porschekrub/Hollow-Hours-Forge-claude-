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
wa = Mat("glow", "cyan", "blue"); wi = Mat("glow", "teal", "white"); sh_ = Mat("crystal", "void", "violet", gi=.9); st_ = Mat("stone", "terra", lift=.05)
def tail(mat, n=4, w=5.4, l=3.4): return [(k, w * (1 - k / (n + .6)), l, mat) for k in range(n)]
bolt("bolt_water", lambda m: (m.b("body", 0, 1.8, -2, 6.4, 6.4, 6.4, wa), m.r("body", 0, 2.2, -2, 5.6, 5.6, 5.6, wa.but(lift=.15), (45, 45, 0), piv=(0, 5, -2)), [m.b("body", 0, 5 - w_ / 2, 2.4 + k * 2.6, w_, w_, l, Mat("ice", "ice", "cyan", gi=.9)) for k, w_, l, _ in tail(wa)]), (2, 420))
bolt("bolt_wind", lambda m: [m.r("body", 0, 4.3, 0, 15 - k * 3, 1.3, 2.6, wi.but(lift=k * .06), (0, 0, k * 60), piv=(0, 5, 0)) for k in range(3)] + [m.b("body", 0, 3.6, 0, 2.8, 2.8, 6, Mat("glow", "snow", "white"))], (2, 1100))
bolt("bolt_shadow", lambda m: (m.b("body", 0, 1.4, 0, 7.2, 7.2, 7.2, sh_), m.r("body", 0, 2, 0, 6, 6, 6, Mat("glow", "purple", "violet"), (45, 30, 45), piv=(0, 5, 0)), [m.r("body", 0, 8.4, 0, 1.6, 5, 1.6, Mat("bone", "basalt"), (a, 0, b_), piv=(0, 5, 0)) for a, b_ in ((0, 0), (0, 90), (0, 180), (0, 270), (90, 0), (-90, 0))]), (1, 380))
bolt("bolt_stone", lambda m: (m.b("body", 0, 1, 0, 8, 8, 8, st_), m.r("body", 0, 1.4, 0, 7.4, 7.4, 7.4, st_.but(lift=.1), (35, 40, 20), piv=(0, 5, 0)), m.r("body", 0, 1.6, 0, 7, 7, 7, Mat("magma", "terra", "amber"), (15, 70, 50), piv=(0, 5, 0))), (0, 340))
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
hazard("hz_stone", cluster(Mat("stone", "terra", top=Mat("stone", "sand", lift=.1), topd=5), 6, 38, 8, 7, 18, 5)); hazard("hz_shadow", cluster(Mat("crystal", "void", "violet", gi=.9), 8, 32, 4, 8, -26, 6))
def geyser(m):
    for k, (w_, h_) in enumerate(((20, 14), (13, 34), (8, 54), (4.5, 70))): m.r("body", 0, 0, 0, w_, h_, w_, Mat("ice", "cyan", "blue", gi=.75, lift=k * .07), (0, k * 31, 0), piv=(0, 0, 0))
    for k in range(6): m.r("body", 8 * math.sin(k * 1.047), 6, 8 * math.cos(k * 1.047), 3, 20, 3, wa, (math.cos(k * 1.047) * 26, 0, -math.sin(k * 1.047) * 26))
hazard("hz_water", geyser, 1.6, 5)
def pillar(mat, mat2): return lambda m: (m.b("body", 0, 0, 0, 12, 90, 12, mat), m.r("body", 0, 0, 0, 16, 90, 16, mat2, (0, 45, 0)))
hazard("hz_sun", pillar(Mat("glow", "gold", "gold"), Mat("ice", "gold", "gold", gi=.9)), 1.6, 5); hazard("hz_star", pillar(Mat("glow", "star", "white"), Mat("ice", "purple", "pink", gi=.9)), 1.6, 5)


# ---- dragon eggs: one per dragon, each with something of its mother on it. k1..k3 are the cracks, hidden until it is about to hatch
def egg(id, shell, glow, extra):
    def g():
        m = M("egg_" + id, (.9, 1.1)); m.bone("body", "root", (0, 0, 0))
        for y, w_, h in ((0, 6.6, 2), (1.4, 9.8, 3.4), (4, 12, 7), (10.6, 10.4, 3.6), (13.8, 8.2, 3), (16.4, 5.2, 2)): m.b("body", 0, y, 0, w_, h, w_, shell)
        for y, w_, h in ((2, 9.4, 10), (11.4, 8, 4)): m.r("body", 0, y, 0, w_, h, w_, shell.but(lift=.05), (0, 45, 0), piv=(0, 0, 0))
        extra(m); gl = Mat("glow", *glow)
        for k, (a, y) in enumerate(((0, 5.4), (130, 7), (235, 4.8))):
            b = f"k{k + 1}"; m.bone(b, "body", (0, 7, 0), (0, a, 0))
            for x, yy, l, t in ((-2, 0, 4.4, 40), (.6, 2.2, 4.4, -44), (-1, 4.4, 3.6, 30), (2.8, 1, 2.4, 60)): m.r(b, x, y + yy, -5.9, .8, l, .6, gl, (0, 0, t), piv=(x, y + yy, -5.9))
        m.roles = {}; m.save()
    g.__name__ = "egg_" + id; ALL.append(g)


def ex_vythra(m):
    fin = plane(p_fin, "purple", "violet")
    for a in (0, 120, 240): m.r("body", 0, 5, 5, 0, 13, 6, fin, (0, a, 0), piv=(0, 0, 0))
    for x, y, z in ((2.8, 12, -4), (-4.4, 6, -4.6), (4.4, 4, 4)): m.b("body", x, y, z, 3, 3, 3, Mat("glow", "green", "lime"))
    m.b("body", 0, 0, 0, 12, 1.2, 12, Mat("leaf", "moss"))
def ex_ossuron(m):
    bn = Mat("bone", "bone", lift=.12)
    for y, w_ in ((3.6, 12.6), (7.4, 13.6), (11.4, 12)):
        for s in (-1, 1): m.r("body", s * w_ * .27, y, 0, w_ * .4, 1.5, w_, bn, (0, 0, s * 9))
    m.b("body", 0, 3, 5.4, 2.6, 13, 2.6, bn); m.b("body", 0, 7.4, -5.6, 3.4, 3.4, 2.4, Mat("crystal", "cyan", "cyan", gi=.9)); m.r("body", 0, 7.6, -5.8, 3, 3, 2, Mat("glow", "cyan", "cyan"), (0, 0, 45), piv=(0, 9.1, -5.8))
    for s in (-1, 1): m.r("body", s * 2.6, 15, 0, 1.8, 6, 1.8, Mat("bone", "basalt", lift=.2), (0, 0, -s * 24), piv=(s * 2.6, 15, 0))
def ex_tempesta(m):
    gd = Mat("metal", "gold", lift=.06)
    for y, w_, a in ((3.4, 11.6, 9), (7.6, 13, 9), (12, 11.4, 9)): m.r("body", 0, y, 0, w_, 1.1, w_, gd, (0, 0, a), piv=(0, y, 0))
    m.b("body", 0, 17.6, 0, 3.6, 3.6, 3.6, Mat("glow", "star", "white")); m.r("body", 0, 17.7, 0, 3.4, 3.4, 3.4, Mat("glow", "cyan", "cyan"), (45, 45, 0), piv=(0, 19.4, 0))
    for a in (60, 180, 300): m.r("body", 0, 4, 5.6, 0, 11, 6, plane(p_flame, "cyan", "blue"), (0, a, 0), piv=(0, 0, 0))
def ex_aurelwyn(m):
    gd = Mat("metal", "gold", lift=.08); q = plane(p_feather, "star"); q2 = plane(p_feather, "pink")
    m.b("body", 0, 7, 0, 12.8, 1.4, 12.8, gd); m.b("body", 0, 13.4, 0, 9.4, 1, 9.4, gd); m.b("body", 0, 6.3, -6.4, 3, 2.8, 1.2, Mat("glow", "gold", "gold"))
    for k in range(6): m.r("body", 5.4 * math.sin(k * 1.0472 + .52), 1, 5.4 * math.cos(k * 1.0472 + .52), 5.4, 10, 0, q if k % 2 else q2, (-34, k * 60 + 30, 0), piv=(5.4 * math.sin(k * 1.0472 + .52), 1, 5.4 * math.cos(k * 1.0472 + .52)))
def ex_ignarok(m):
    m.r("body", 0, 3, 0, 9.6, 8, 9.6, Mat("glow", "lava", "lava"), (0, 22, 0), piv=(0, 0, 0))
    for k, (x, y, z, rx, rz) in enumerate(((5, 7, 0, 0, 58), (-5, 7, 0, 0, -58), (0, 7, 5, -58, 0), (3.4, 12.6, -1, 10, 34), (-3.4, 12.6, -1, 10, -34), (0, 16.4, 0, 0, 0))): m.r("body", x, y, z, 2.6, 5.4, 2.6, Mat("bone", "basalt", lift=.1), (rx, 0, rz), piv=(x, y, z))
def ex_hrimvald(m):
    for k, (x, y, z, rx, rz, h) in enumerate(((5, 5, 0, 0, 40, 9), (-5, 4, 1, 0, -44, 8), (1, 5, 5, -40, 0, 9), (-1, 4, -5, 42, 0, 7), (3, 13, 2, -14, 24, 8), (-3, 13, 0, 0, -20, 9))): m.r("body", x, y, z, 2.8, h, 2.8, Mat("crystal", "cyan" if k % 2 else "ice", "white", gi=.5), (rx, 20, rz), piv=(x, y, z))
def ex_terravok(m):
    for y, w_, a in ((-.2, 14, 10), (5.4, 13, -14), (11.4, 11, 20)): m.r("body", 0, y, 0, w_, 3, w_, Mat("stone", "slate" if y < 1 else "stone", top=Mat("leaf", "moss")), (0, a, 0), piv=(0, 0, 0))
    for x, z, rz in ((3.4, -3, -30), (-4, 2, 34), (1, 4, 0)): m.r("body", x, 9, z, 2.4, 7, 2.4, Mat("crystal", "gold", "amber", gi=.7), (0, 30, rz), piv=(x, 9, z))
def ex_pelagyr(m):
    for a in (0, 90, 180, 270): m.r("body", 0, 2, 5, 0, 14, 7, plane(p_fin, "cyan", "cyan"), (0, a + 20, 0), piv=(0, 0, 0))
    for k in range(4): m.b("body", 5.4 * math.cos(k * 1.57), 6 + k % 2 * 3, 5.4 * math.sin(k * 1.57), 3, 3, 3, Mat("glow", "star", "white"))
    for s in (-1, 1): m.r("body", s * 2, 15, 0, 1.6, 7, 1.6, Mat("bone", "pink", lift=.06), (0, 0, -s * 30), piv=(s * 2, 15, 0))
def ex_nyxoth(m):
    for k in range(10): m.r("body", 0, 17.4, -1, 5, 1.8, 1.4, Mat("glow", "gold", "gold") if k % 2 else Mat("metal", "ash"), (0, 0, k * 36), piv=(0, 9.4, -1))
    for s in (-1, 1): m.r("body", s * 4, 11, 0, 2, 9, 2, Mat("bone", "ash", lift=.1), (0, 0, -s * 36), piv=(s * 4, 11, 0))
    m.r("body", 0, 7, -6, 3.4, 3.4, 1.6, Mat("crystal", "violet", "violet", gi=.8), (0, 0, 45), piv=(0, 8.7, -6))


egg("hrimvald", Mat("scale", "snow", s=4, lift=-.06), ("cyan", "cyan"), ex_hrimvald); egg("terravok", Mat("scale", "terra", s=4, lift=-.06), ("gold", "amber"), ex_terravok)
egg("pelagyr", Mat("scale", "teal", s=4), ("cyan", "cyan"), ex_pelagyr); egg("nyxoth", Mat("scale", "void", s=4, lift=.1), ("violet", "violet"), ex_nyxoth)
egg("vythra", Mat("scale", "moss", s=4, lift=.05), ("green", "lime"), ex_vythra); egg("ossuron", Mat("bone", "basalt", lift=.25), ("cyan", "cyan"), ex_ossuron); egg("tempesta", Mat("scale", "deep", s=4, lift=.12), ("star", "white"), ex_tempesta)
egg("aurelwyn", Mat("scale", "snow", s=4, lift=.1), ("gold", "gold"), ex_aurelwyn); egg("ignarok", Mat("magma", "basalt", "lava", wide=1), ("lava", "lava"), ex_ignarok)


def gate():
    """the Rune Gate: a ring of carved stone that stands on its own, two wheels of runes turning in it, and a way through"""
    m = M("gate", (3.2, 4.6)); m.bone("body", "root", (0, 0, 0)); Y = 32
    st = Mat("stone", "slate", lift=.1); dk = Mat("stone", "basalt", lift=.08); gd = Mat("metal", "gold", lift=.06); ru = Mat("glow", "violet", "violet"); cy = Mat("crystal", "violet", "violet", gi=.8); vo = Mat("glow", "purple", "violet"); pl = plane(p_membrane, "purple", "violet")
    for k in range(3): m.b("body", 0, k * 2.6, 0, 46 - k * 8, 2.8, 22 - k * 4, (dk, st, dk)[k])
    for s in (-1, 1):
        m.b("body", s * 24, 0, 0, 9, 15, 12, st); m.b("body", s * 24, 14, 0, 11, 3, 14, dk); m.r("body", s * 24, 17, 0, 5, 14, 5, cy, (0, 20, -s * 6)); m.b("body", s * 24, 5, -6.4, 3, 6, 1, ru)
    for k in range(16):
        a = k * 22.5; m.r("body", 0, Y + 23, 0, 12, 8, 9, st if k % 2 else dk, (0, 0, a), piv=(0, Y, 0)); m.r("body", 0, Y + 22.4, 0, 8.6, 1.4, 10, gd, (0, 0, a), piv=(0, Y, 0))
        if k % 2 == 0: m.r("body", 0, Y + 25, -4.8, 3, 4, .8, ru, (0, 0, a), piv=(0, Y, 0)); m.r("body", 0, Y + 25, 4.8, 3, 4, .8, ru, (0, 0, a), piv=(0, Y, 0))
        if k % 4 == 0 and k != 8: m.r("body", 0, Y + 30, 0, 4, 9, 4, cy, (0, 0, a), piv=(0, Y, 0))
    for n, r, c, w_ in (("wheel1", 18, 10, 2.2), ("wheel2", 12.6, 7, 2)):
        m.bone(n, "body", (0, Y, 0))
        for k in range(c): a = k * 360 / c; m.r(n, 0, Y + r, 0, w_ * 2.3, w_, 1.6, gd if k % 2 else ru, (0, 0, a), piv=(0, Y, 0)); m.r(n, 0, Y + r + 1.6, 0, 1.2, 3, 1.2, ru, (0, 0, a), piv=(0, Y, 0))
    for i in range(3):
        m.bone(f"veil{i}", "body", (0, Y, 0))
        for k in range(4): m.r(f"veil{i}", 0, Y - 23 + i * 3, (i - 1) * .7, 46 - i * 6, 46 - i * 6, 0, pl, (0, 0, k * 22.5 + i * 11), piv=(0, Y, (i - 1) * .7))
    m.bone("eye", "body", (0, Y, 0)); m.b("eye", 0, Y - 3, 0, 6, 6, 3, vo); m.r("eye", 0, Y - 3, 0, 6, 6, 3.2, ru, (0, 0, 45), piv=(0, Y, 0))
    for k in range(6): a = k * 60; m.bone(f"chip{k}", "body", (0, Y, 0), (0, 0, a)); m.b(f"chip{k}", 0, Y + 36, 0, 3.4, 5, 3.4, (st, cy)[k % 2])
    m.roles = {}; m.save()
gate.__name__ = "gate"; ALL.append(gate)
