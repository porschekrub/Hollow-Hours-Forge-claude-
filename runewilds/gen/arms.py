"""Weapons you hold, built like everything else here: big solid boxes, stepped where they narrow, crisp low pictures on their sides.
A weapon stands along +y with the grip at y 0; content.py turns the rig into what the hand holds."""
from core import *

ARMS = {}
def arm(f):
    def g():
        m = M("arm_" + f.__name__, (1, 2)); m.bone("w", "root", (0, 0, 0)); f(m, lambda *a, **k: m.b("w", *a, **k), lambda *a, **k: m.r("w", *a, **k)); m.roles = {}; m.save()
    g.__name__ = "arm_" + f.__name__; ARMS[f.__name__] = g; return f

GOLD = Mat("metal", "gold", lift=.06); STEEL = Mat("metal", "snow", lift=.06); ICE = Mat("crystal", "ice", "cyan", gi=.35); IRON = Mat("metal", "slate", lift=.1); DARK = Mat("metal", "deep", lift=.12); LEATHER = Mat("cloth", "darkwood", lift=.04); WOOD = Mat("bark", "bark", lift=.08)
def lit(ramp, glow): return Mat("glow", ramp, glow)


@arm
def starfall(m, b, r):
    """a falling star forged into a greatsword"""
    star = lit("cyan", "cyan"); edge = Mat("metal", "ice", lift=.22)
    b(0, 3, 0, 7, 3, 1.4, edge); b(0, 6, 0, 6, 15, 1.2, edge); b(0, 21, 0, 4, 3, 1.2, edge); b(0, 24, 0, 2, 3, 1.2, edge) # the edges step in toward the point
    b(0, 3, 0, 3.4, 18, 2, STEEL); b(0, 3, 0, 1.2, 20, 2.6, star) # a thick back with a channel of light in it
    b(0, 1, 0, 11, 2, 2.6, GOLD); b(0, .4, 0, 5, 3.2, 3.2, GOLD)
    for s in (-1, 1): b(s * 6, 1.6, 0, 2, 4, 2.2, GOLD); b(s * 7, 4, 0, 2, 3, 1.8, GOLD); b(s * 4, -.6, 0, 1.6, 2, 1.8, GOLD); b(s * 6, 3, 0, 1, 1, 2.6, star)
    b(0, 1, 0, 2, 2, 3.8, star); b(0, -5, 0, 1.8, 6, 1.8, LEATHER)
    for y in (-4.4, -2.4): b(0, y, 0, 2.2, .8, 2.2, GOLD)
    b(0, -6, 0, 2.6, 1, 2.6, GOLD); b(0, -8, 0, 2, 2, 2, star)


@arm
def geode_staff(m, b, r):
    """a broken stone with the night inside"""
    rock = Mat("stone", "slate", lift=.06); cr = Mat("crystal", "purple", "violet", gi=.8); cr2 = Mat("crystal", "violet", "pink", gi=.7, lift=.15)
    b(0, -12, 0, 1.8, 25, 1.8, Mat("bark", "darkwood", lift=.12)); b(0, -13, 0, 2.6, 2, 2.6, IRON)
    for y in (-4, 4): b(0, y, 0, 2.6, 2, 2.6, GOLD)
    b(0, 12, 0, 4, 2, 4, IRON); b(0, 13, 0, 7, 2, 7, rock)
    for x in (-1, 1):
        for z in (-1, 1): b(x * 2.9, 15, z * 2.9, 2, 4 if x * z > 0 else 2.6, 2, rock)
    b(0, 14, 0, 3, 10, 3, cr); b(0, 24, 0, 1.6, 2, 1.6, cr2); r(1.6, 14.6, .6, 2, 6, 2, cr2, (0, 0, -22)); r(-1.6, 14.6, .8, 2, 5, 2, cr2, (0, 0, 22)); r(0, 14.6, -1.6, 2, 5.4, 2, cr, (22, 0, 0)); r(0, 14.6, 1.8, 1.8, 4, 1.8, cr, (-22, 0, 0))
    m.bone("motes", "w", (0, 21, 0))
    for x, y, z in ((4.6, 21, 0), (-4.4, 19.6, 1), (.6, 27.6, -1)): m.b("motes", x, y, z, 1.2, 1.2, 1.2, lit("purple", "pink"))


@arm
def grovebreaker(m, b, r):
    """a root that grew around a boulder, and was swung"""
    stone = Mat("stone", "stone", lift=.04); moss = Mat("leaf", "moss", lift=.14); vine = Mat("leaf", "leaf", lift=.08); glow = lit("green", "lime")
    b(0, -9, 0, 2, 29, 2, WOOD); b(0, -10, 0, 3, 2, 3, moss); b(0, -7, 0, 2.6, 5, 2.6, LEATHER)
    b(0, 12, 0, 12, 8, 8, stone); b(-7, 11.4, 0, 3, 9.2, 9.2, stone); b(7, 11.4, 0, 3, 9.2, 9.2, stone) # a heavy face on both ends
    b(0, 19, 0, 12.4, 1.6, 8.4, moss); b(-7, 19.6, 0, 3.4, 1.6, 9.6, moss); b(7, 19.6, 0, 3.4, 1.6, 9.6, moss); b(-7.2, 17.6, -2, 3.2, 2, 5.8, moss); b(7.2, 17, 2.2, 3.2, 2.6, 5.4, moss)
    for x in (-3.6, 3.6): b(x, 11.6, 0, 1.4, 9.6, 8.8, WOOD)
    b(0, 20, 0, 3, 2, 3, WOOD); b(0, 14.4, 0, 3, 3, 9, glow)
    for i, (x, z) in enumerate(((-5.6, 2), (6.4, -2))): n = m.bone(f"sprout{i}", "w", (x, 21, z)); m.b(n, x, 21, z, 1, 3, 2, vine); m.b(n, x + 1, 21, z, 1, 2, 2, vine)


@arm
def briarfang(m, b, r):
    """a thorn as long as an arm"""
    leaf = Mat("leaf", "leaf", lift=.12); rib = Mat("bark", "bark", lift=.14); sap = lit("green", "lime"); thorn = Mat("bone", "bark", lift=.3); berry = lit("red", "red")
    b(0, 2, 0, 5.4, 9, 1.4, leaf); b(.4, 11, 0, 4.4, 6, 1.4, leaf); b(.8, 17, 0, 3, 4, 1.4, leaf); b(1.2, 21, 0, 1.6, 3, 1.4, Mat("leaf", "moss", lift=.3)) # it leans a little, as thorns do
    b(0, 2, 0, 2.2, 12, 2.2, rib); b(.5, 14, 0, 1.6, 5, 2, rib); b(0, 3, 0, 1, 14, 2.8, sap)
    for x, y, w in ((3.4, 4, 2), (3.2, 9, 2), (3, 14, 1.6), (-3.2, 6.4, 2), (-2.6, 12, 1.8)): b(x, y, 0, w, 1.6, 1.6, thorn); b(x + (.8 if x > 0 else -.8), y + 1.4, 0, 1, 1.4, 1, thorn)
    b(0, .4, 0, 8, 2, 2.4, rib)
    for s in (-1, 1): b(s * 4.4, 1.4, 0, 2, 3, 2, leaf); b(s * 5.2, 3.8, 0, 1.2, 1.8, 1.4, Mat("leaf", "moss", lift=.3))
    b(0, -5, 0, 1.8, 6, 1.8, WOOD); b(0, -3.6, 0, 2.2, .8, 2.2, leaf); b(0, -1.6, 0, 2.2, .8, 2.2, leaf); b(0, -7.4, 0, 2.6, 2.6, 2.6, berry); b(0, -5.2, 0, 3, .8, 3, leaf)


@arm
def frostfang_blades(m, b, r):
    """two fangs in one fist"""
    core = lit("ice", "cyan")
    for x, top, mat in ((3, 0, Mat("crystal", "ice", lift=.28)), (-3, -3, Mat("crystal", "cyan", lift=.1))):
        b(x, 3, 0, 3.4, 12 + top, 1.6, mat); b(x + .5, 15 + top, 0, 2.2, 4, 1.6, mat); b(x + .9, 19 + top, 0, 1.2, 3, 1.2, mat); b(x - .4, 3.4, 0, .9, 11 + top, 2.2, core)
        b(x, 1.6, 0, 4.2, 2, 2.8, STEEL); b(x + (2.6 if x > 0 else -2.6), 2.4, 0, 1.4, 3.2, 1.8, STEEL)
    b(0, .2, 0, 9, 2, 2.4, DARK); b(0, 1.8, 0, 2, 2, 3, core); b(0, -5, 0, 1.9, 5.6, 1.9, Mat("cloth", "deep", lift=.14))
    for y in (-4.2, -2): b(0, y, 0, 2.3, .8, 2.3, STEEL)
    b(0, -7, 0, 2.8, 2, 2.8, DARK); b(0, -8.4, 0, 1.4, 1.6, 1.4, core)


@arm
def avalanche_maul(m, b, r):
    """a block cut out of a glacier"""
    ice = Mat("crystal", "ice", lift=.12); deep = Mat("crystal", "cyan", lift=-.02); snow = Mat("fur", "snow", lift=.16); core = lit("cyan", "cyan")
    b(0, -10, 0, 2, 24, 2, IRON); b(0, -11, 0, 3, 2, 3, STEEL); b(0, -8, 0, 2.6, 5, 2.6, Mat("cloth", "deep", lift=.14)); b(0, 9.6, 0, 3.4, 2.4, 3.4, STEEL)
    b(0, 12, 0, 13, 9, 9, ice); b(-7.6, 11, 0, 3, 11, 10.6, deep); b(7.6, 11, 0, 3, 11, 10.6, deep)
    b(0, 20.6, 0, 13.4, 1.6, 9.6, snow); b(-7.6, 21.6, 0, 3.6, 1.6, 11, snow); b(7.6, 21.6, 0, 3.6, 1.6, 11, snow); b(3, 18.6, -4.4, 4, 2.4, 1.4, snow); b(-4, 19.4, 4.4, 3, 1.6, 1.4, snow)
    for x in (-4, 4): b(x, 11.5, 0, 1.6, 9.6, 9.8, STEEL)
    b(0, 14.4, 0, 3.4, 3.4, 10, core); b(0, 22, 0, 2.6, 4, 2.6, ice); b(-3, 22, .8, 2, 2.4, 2, ice); b(3.2, 22, -.8, 2, 3, 2, deep)
    for x in (-9.6, 9.6): b(x, 14, 0, 1.4, 5, 5, ice); b(x + (.9 if x > 0 else -.9), 15.4, 0, 1, 2.2, 2.2, core)


@arm
def scorpion_glaive(m, b, r):
    """a sting at either end"""
    shell = Mat("scale", "sand", lift=.1, s=3); plate = Mat("scale", "terra", lift=.06, s=3); venom = lit("green", "lime"); bone = Mat("bone", "cream", lift=.14)
    b(0, -13, 0, 1.8, 26, 1.8, Mat("bark", "terra", lift=.02)); b(0, -4, 0, 2.3, 8, 2.3, LEATHER)
    for y in (-5, 4): b(0, y, 0, 2.7, 1, 2.7, GOLD)
    for s in (1, -1): # the lower blade is the upper one turned round
        def at(x, y, w, h, d, mat): b(s * x, y if s > 0 else -y - h, 0, w, h, d, mat)
        at(0, 11, 4, 2.4, 3.4, plate); at(0, 13, 4.6, 3, 3, shell); at(.5, 16, 5.4, 4, 2, shell); at(1.1, 20, 4.4, 3, 2, shell); at(1.8, 23, 3, 2.4, 2, plate); at(1, 14, 1.6, 9, 2.6, plate)
        at(2.8, 25, 2, 2.4, 1.8, venom); at(3.8, 26.6, 1.2, 1.6, 1.2, venom); at(-2.6, 14, 1.6, 3.4, 1.4, bone); at(-3.4, 16.6, 1.2, 2, 1.2, bone); at(3.6, 16.4, 1.2, 4, 1.2, bone)


@arm
def sun_disc(m, b, r):
    """a small noon, held by its rim"""
    ray = Mat("metal", "gold", lift=.16); teal = Mat("metal", "teal", lift=.14); hot = lit("lava", "lava"); C = 8; m.bone("ring", "w", (0, C, 0))
    for i in range(8): # eight sides, eight rays
        a = i * 45; rad = math.radians(a); x, y = 6.2 * math.sin(rad), C + 6.2 * math.cos(rad)
        m.r("ring", x, y - .9, 0, 5.4, 2.4, 2.2, GOLD, (0, 0, a), piv=(x, y, 0))
        x, y = 8.3 * math.sin(rad), C + 8.3 * math.cos(rad); n = m.r("ring", x, y - 1, 0, 2.6, 2.6, 1.6, ray, (0, 0, a), piv=(x, y, 0))
        m.b(n, x, y + 1.6, 0, 1.3, 2 if i % 2 else 3, 1.2, ray)
    b(0, C - 4.6, 0, 9.2, 9.2, 1.2, teal); b(0, C - 3, 0, 6, 6, 2.2, GOLD); b(0, C - 2, 0, 4, 4, 3.4, hot)
    for x, y in ((-4, 0), (4, 0), (0, 4), (0, -4)): b(x, C + y - .6, 0, 1.2, 1.2, 2, hot)
    b(0, -.9, 0, 5.8, 1.8, 2.8, LEATHER)


@arm
def crown_reaper(m, b, r):
    """a king's scythe, and the crown it took"""
    blade = Mat("crystal", "purple", "violet", lift=.14, gi=.3); edge = Mat("crystal", "violet", lift=.34); gem = lit("pink", "pink")
    b(0, -12, 0, 1.9, 34, 1.9, Mat("bark", "deep", lift=.1)); b(0, -14, 0, 3, 2.4, 3, GOLD); b(0, -3.4, 0, 2.4, 6.6, 2.4, LEATHER); b(0, 9, 0, 2.5, 1, 2.5, GOLD)
    b(0, 18, 0, 4.4, 5, 3.6, DARK); b(0, 19, 0, 2.6, 2.6, 4.6, gem)
    for x, y, w, h in ((3.6, 19, 4, 4.4), (7, 18.4, 4, 4), (10.2, 17, 3.4, 3.6), (12.8, 14.8, 2.8, 3.4), (14.4, 12.2, 2, 3.2), (15.2, 10, 1.2, 2.6)): b(x, y, 0, w, h, 1.6, blade)
    for x, y, w in ((3.8, 18, 3.6), (7, 17.2, 3.4), (10, 15.8, 2.8), (12.4, 13.8, 2)): b(x, y, 0, w, 1.4, .9, edge)
    b(-3.6, 19.4, 0, 3, 3, 1.6, blade); b(-5.6, 20.4, 0, 1.6, 3, 1.4, blade)
    m.bone("crown", "w", (0, 25, 0)); m.b("crown", 0, 24.4, 0, 4.8, 1.4, 4.8, GOLD)
    for x, z in ((-1.9, -1.9), (1.9, -1.9), (-1.9, 1.9), (1.9, 1.9)): m.b("crown", x, 25.6, z, 1, 1.8, 1, GOLD)


@arm
def cinder_cleaver(m, b, r):
    """a slab of cooling stone with one hot edge"""
    slab = Mat("stone", "basalt", lift=.16); hot = lit("lava", "lava"); rim = Mat("metal", "slate", lift=.08)
    b(.6, 4, 0, 7, 15, 2.4, slab); b(1.2, 19, 0, 5.8, 2.4, 2.4, slab); b(-3.4, 4, 0, 1.6, 14, 3, rim); b(.2, 2.4, 0, 6.4, 1.8, 3, rim)
    b(4.6, 4.6, 0, 1.2, 14, 1.4, hot); b(4.6, 18.4, 0, 1, 2, 1.2, hot); b(5.3, 6, 0, .8, 11, .8, lit("gold", "gold"))
    for x, y, w, h in ((-1.6, 6, 1, 3.4), (-.6, 8.6, 2.6, 1), (.6, 9, 1, 4), (1.4, 12, 2, 1), (1.8, 12.4, 1, 3.6), (0, 15, 1, 2.4)): b(x, y, 0, w, h, 2.8, hot) # cracks that still glow
    for y in (6.4, 14.4): b(-3.4, y, 0, 2, 1.4, 3.6, GOLD)
    b(0, 0, 0, 5, 2.4, 3.2, STEEL); b(0, -7, 0, 2, 7.4, 2, WOOD); b(0, -4.6, 0, 2.4, 3.4, 2.4, LEATHER); b(0, -8.6, 0, 2.8, 2, 2.8, STEEL); b(0, -9.4, 0, 1.4, 1, 1.4, hot)


@arm
def dragonmaw_cannon(m, b, r):
    """carried by the bar on its back; +x is the ground, +y is trouble"""
    iron = Mat("metal", "slate", lift=.14); black = Mat("scale", "basalt", lift=.14, s=3); hot = lit("lava", "lava"); bone = Mat("bone", "cream", lift=.16)
    b(0, -3.4, 0, 1.8, 6.8, 1.8, LEATHER); b(1.6, -4.4, 0, 5, 1.6, 2, GOLD); b(1.6, 3, 0, 5, 1.6, 2, GOLD)
    b(6, -8, 0, 7, 17, 7, iron); b(6, -10, 0, 5, 2.4, 5, GOLD); b(6, -11, 0, 2.4, 1.4, 2.4, hot)
    for y in (-7, -1, 5): b(6, y, 0, 8, 2, 8, GOLD)
    b(6, 1.4, 0, 3, 3, 8.4, hot); b(6, -4.6, 0, 3, 3, 8.4, hot)
    b(6, 9, 0, 8.6, 3, 8.6, black); b(6, 11.6, 0, 5, 4, 5.4, hot) # the throat
    m.bone("top", "w", (2.6, 11.6, 0)); m.bone("low", "w", (9.2, 11.6, 0))
    m.b("top", 2.6, 11.6, 0, 3, 9, 7.6, black); m.b("top", 1.6, 17, 0, 2.6, 2.6, 6, black); m.b("low", 9.2, 11.6, 0, 2.4, 7.4, 6.8, black) # jaws
    for s in (-1, 1):
        for y in (13, 15.6, 18.2): m.b("top", 4.6, y, s * 2.9, 1.6, 1.2, 1.2, bone)
        for y in (14, 16.6): m.b("low", 7.6, y, s * 2.6, 1.4, 1.2, 1.2, bone)
        m.b("top", 1.4, 13, s * 3.6, 1.6, 1.8, 1.4, hot); b(.6, 8, s * 3.6, 2, 4, 2, bone); b(-.6, 5, s * 4.2, 1.6, 3.6, 1.6, bone)
    for y in (-6, 0, 7): b(10.4, y, 0, 1.6, 2.6, 2, black)


@arm
def rift_dagger(m, b, r):
    """a splinter of somewhere else"""
    gl = Mat("crystal", "pink", "pink", lift=.16, gi=.5); pale = Mat("crystal", "star", lift=.14); void = Mat("metal", "void", lift=.2); eye = lit("violet", "violet")
    b(-.9, 2, 0, 2.6, 7, 1.6, pale); b(1.2, 2, 0, 2.2, 9, 1.4, gl); b(-.4, 9, 0, 1.8, 3, 1.6, pale); b(.9, 11, 0, 1.6, 3.4, 1.4, gl); m.bone("tip", "w", (.6, 15.4, 0)); m.b("tip", .6, 15.4, 0, 1.2, 1.6, 1.2, lit("pink", "pink")) # the tip has already left
    m.bone("chip", "w", (-1, 13, 0)); m.b("chip", -1, 13, .2, 1, 1, 1, lit("star", "white")); b(0, 2.4, 0, .9, 6, 2.2, eye)
    b(0, .2, 0, 7, 2, 2.4, void); b(-3.6, 1.4, 0, 1.6, 3, 1.8, void); b(3.6, -1, 0, 1.6, 2.6, 1.8, void); b(-4, 4, 0, 1, 1.6, 1.2, pale); b(4, -2.6, 0, 1, 1.8, 1.2, gl)
    b(0, .5, 0, 1.6, 1.6, 3.4, eye); b(0, -4.6, 0, 1.7, 5, 1.7, Mat("cloth", "void", lift=.3)); b(0, -3.2, 0, 2.1, .8, 2.1, void); b(0, -7, 0, 2.6, 2.6, 2.6, lit("pink", "pink"))


@arm
def focus(m, b, r):
    """the first thing an element gives you: a wand with a caught spark"""
    pale = Mat("crystal", "star", lift=.16); spark = lit("star", "white")
    b(0, -7, 0, 1.6, 20, 1.6, Mat("bark", "darkwood", lift=.16)); b(0, -8, 0, 2.2, 2, 2.2, GOLD); b(0, -3, 0, 2.1, 5, 2.1, LEATHER); b(0, 10, 0, 2.6, 1.6, 2.6, GOLD); b(0, 11.4, 0, 4.2, 1.4, 2.2, GOLD)
    for s in (-1, 1): b(s * 2.9, 12, 0, 1.4, 4.6, 1.8, GOLD); b(s * 2.3, 16.4, 0, 1.4, 1.8, 1.6, GOLD)
    m.bone("spark", "w", (0, 15, 0)); m.b("spark", 0, 13.4, 0, 2.4, 3.2, 2.4, spark); m.bone("halo", "w", (0, 15, 0))
    for x, z in ((3.6, 0), (-3.6, 0), (0, 3.6), (0, -3.6)): m.b("halo", x, 14.6, z, 1, 1, 1, pale)


# ======== the second armoury
@arm
def moonveil(m, b, r):
    """a long curved edge, drawn the way the moon is"""
    steel = Mat("metal", "star", lift=.06); edge = lit("star", "white"); night = Mat("metal", "void", lift=.2); silk = Mat("cloth", "violet", lift=.1)
    for i, (x, y, h) in enumerate(((0, 1.4, 8), (.3, 9, 6), (.9, 14.6, 5), (1.7, 19, 4), (2.7, 22.4, 3))): b(x, y, 0, 2.4 if i < 4 else 1.6, h, 1, steel); b(x + 1.4, y + .3, 0, .6, h - .3, .6, edge); b(x - 1, y, 0, .8, h, 1.3, night) # bends a little more with every piece
    b(0, .6, 0, 5, 1.2, 4, GOLD); b(0, .4, 0, 3.4, 1.6, 5, night); b(0, -7.4, 0, 1.6, 8, 1.8, silk)
    for y in (-6.4, -4.2, -2): b(0, y, 0, 2, 1, 1.4, Mat("cloth", "star", lift=.05))
    b(0, -8.4, 0, 2.2, 1.2, 2.2, GOLD); m.bone("moon", "w", (-3, 4, 0)); m.b("moon", -3, 3, 0, 1.4, 2, 1, edge); m.b("moon", -2.4, 2.4, 0, 1, 1, 1, edge); m.b("moon", -2.4, 4.6, 0, 1, 1, 1, edge)


@arm
def tidebreaker(m, b, r):
    """a wave that was talked into standing still"""
    sea = Mat("crystal", "cyan", lift=.06); foam = Mat("fur", "snow", lift=.2); shell = Mat("metal", "teal", lift=.12); pearl = lit("ice", "cyan")
    b(0, 3, 0, 4, 9, 1.6, sea); b(.8, 12, 0, 4.4, 5, 1.6, sea); b(2, 17, 0, 4, 3, 1.6, sea); b(3.4, 20, 0, 3, 2.4, 1.6, sea); b(5, 20.6, 0, 1.6, 1.6, 1.4, foam)
    for x, y, h in ((-2.4, 4, 5), (-1.9, 10, 5), (-.8, 15.4, 3.4), (.6, 19, 2.6)): b(x, y, 0, 1, h, 2, foam)
    b(.2, 4, 0, 1, 12, 2.2, pearl); b(0, .8, 0, 6.4, 2.2, 3, shell)
    for s in (-1, 1): b(s * 3.8, 1.6, 0, 1.8, 3, 2.2, shell); b(s * 4.6, 4.2, 0, 1.2, 1.4, 1.6, GOLD)
    b(0, 1.2, 0, 2, 2, 4, pearl); b(0, -5.4, 0, 1.8, 6.4, 1.8, Mat("cloth", "deep", lift=.16)); b(0, -7, 0, 2.6, 2, 2.6, shell)


@arm
def galesabre(m, b, r):
    """more air than iron"""
    pale = Mat("metal", "ice", lift=.24); jade = Mat("metal", "beetle", lift=.14); wind = lit("green", "green"); plume = Mat("fur", "fur_white", lift=.1)
    b(0, 2, 0, 2.6, 8, 1, pale); b(.8, 11, 0, 2.6, 6, 1, pale); b(2, 18, 0, 2.2, 5, 1, pale); b(3, 23.6, 0, 1.4, 2.4, .9, pale) # the gaps are on purpose
    for x, y in ((.3, 10), (1.3, 17), (2.5, 23)): b(x, y, 0, 1.2, 1, .8, wind)
    b(-1.6, 3, 0, .8, 6, 1.3, jade); b(-.8, 12, 0, .8, 4, 1.3, jade); b(0, .6, 0, 3.4, 1.8, 2.6, jade); b(2.8, -1, 0, 1.4, 3.6, 1.8, jade); b(2.4, -4.4, 0, 1.2, 3.6, 1.6, jade); b(1, -6.4, 0, 2.6, 1.2, 2, jade)
    b(0, -5.4, 0, 1.6, 6.4, 1.6, LEATHER); m.bone("plume", "w", (0, -6.6, 0)); m.b("plume", 0, -10, 0, 1.4, 3.6, .8, plume); m.b("plume", .8, -12, 0, 1, 3, .6, plume)


@arm
def sunforged(m, b, r):
    """noon, hammered flat"""
    gold = Mat("metal", "gold", lift=.1); sun = lit("lava", "gold"); brass = Mat("metal", "sand", lift=.1); red = Mat("cloth", "sunred", lift=.1)
    b(0, 3.6, 0, 7, 13, 1.6, brass); b(0, 16.6, 0, 8.6, 5, 1.6, brass); b(0, 21.6, 0, 5.6, 3, 1.6, brass); b(0, 24.6, 0, 2.6, 2.4, 1.6, brass); b(0, 3.6, 0, 3.6, 19, 2.4, gold); b(0, 5, 0, 1.4, 12, 3, sun); b(0, 18, 0, 3, 3, 3.2, sun)
    for x, y in ((-5, 17.4), (5, 17.4), (-4.4, 21.4), (4.4, 21.4)): b(x, y, 0, 1.6, 2, 1.2, gold)
    b(0, .8, 0, 12, 2.6, 3, gold)
    for s in (-1, 1): b(s * 6.6, 2, 0, 2, 4, 2.4, gold); b(s * 7.8, 5, 0, 1.2, 2, 1.4, sun); b(s * 3.6, 3, 0, 1.6, 1.4, 2, sun)
    b(0, -7.4, 0, 2, 8.4, 2, red); b(0, -5, 0, 2.5, 1, 2.5, gold); b(0, -2, 0, 2.5, 1, 2.5, gold); b(0, -9.6, 0, 3, 2.4, 3, gold); b(0, -9, 0, 1.4, 1.4, 3.6, sun)


@arm
def duskfang(m, b, r):
    """only the Guild knows who made it"""
    ink = Mat("metal", "void", lift=.14); blood = lit("red", "red"); bone = Mat("bone", "bone", lift=.04); cloth = Mat("cloth", "red", lift=.02)
    b(0, 2, 0, 3.6, 7, 1.6, ink); b(.9, 9, 0, 3.4, 6, 1.6, ink); b(0, 15, 0, 3, 5, 1.6, ink); b(.9, 20, 0, 2, 4, 1.4, ink); b(1.5, 23.8, 0, 1, 2, 1, blood) # a blade that changes its mind
    for x, y, h in ((.2, 3, 6), (1.1, 9.4, 5), (.2, 15, 4.4)): b(x, y, 0, .9, h, 2.2, blood)
    for x, y in ((2.6, 7), (-1.8, 13), (2.2, 18.6)): b(x, y, 0, 1.4, 1.8, 1, bone)
    b(0, .2, 0, 4, 2, 3, bone); b(-3, 1, 0, 2.4, 1.4, 2, bone); b(-4.4, 2, 0, 1.2, 3.6, 1.4, bone); b(3, -.6, 0, 2.4, 1.4, 2, bone); b(4.4, -3, 0, 1.2, 3.4, 1.4, bone); b(0, .6, 0, 1.4, 1.4, 3.8, blood)
    b(0, -5.6, 0, 1.7, 6, 1.7, cloth); b(0, -7.4, 0, 2.2, 2, 2.2, bone)


@arm
def oathkeeper(m, b, r):
    """a promise with a handle"""
    white = Mat("metal", "snow", lift=.1); blue = Mat("metal", "deep", lift=.22); holy = lit("gold", "gold"); wing = Mat("fur", "fur_white", lift=.14)
    b(0, 4, 0, 4.6, 15, 1.4, white); b(0, 19, 0, 3.2, 3, 1.4, white); b(0, 22, 0, 1.6, 2.4, 1.2, white); b(0, 4, 0, 1.6, 13, 2.2, blue); b(0, 6, 0, .8, 9, 2.8, holy)
    b(0, 1, 0, 4, 3, 3.2, GOLD); b(0, 1.6, 0, 1.8, 1.8, 4, holy)
    for s in (-1, 1): b(s * 3.4, 2, 0, 3, 2, 2, wing); b(s * 5.4, 2.8, 0, 2.2, 3, 1.6, wing); b(s * 7, 4.2, 0, 1.6, 3.2, 1.2, wing); b(s * 8.2, 6, 0, 1, 2.6, 1, wing)
    b(0, -6, 0, 1.8, 7.2, 1.8, blue); b(0, -4, 0, 2.2, .8, 2.2, GOLD); b(0, -1.8, 0, 2.2, .8, 2.2, GOLD); b(0, -8, 0, 2.6, 2.2, 2.6, GOLD); m.bone("halo", "w", (0, 12, 0))
    for i in range(4): a = i * 90; m.b("halo", 4.4 * math.cos(math.radians(a)), 11.4, 4.4 * math.sin(math.radians(a)), 1.2, 1.2, 1.2, holy)


@arm
def cinder_tome(m, b, r):
    """it reads itself, loudly"""
    cover = Mat("hide", "ember", lift=-.1); page = Mat("cloth", "cream", lift=.1); fire = lit("lava", "lava")
    b(0, -3, 0, 2, 6, 2, LEATHER); b(0, 2.6, 0, 3, 11, 2, cover); m.bone("left", "w", (-1, 8, 0)); m.bone("right", "w", (1, 8, 0))
    for s, n in ((-1, "left"), (1, "right")): m.b(n, s * 4.6, 2.6, .8, 7, 11, 1, cover); m.b(n, s * 4.4, 3.4, -.4, 6, 9.4, 1.8, page); m.b(n, s * 4.4, 6, -1.4, 3.4, .8, .4, fire); m.b(n, s * 4.4, 8, -1.4, 2.4, .8, .4, fire); m.b(n, s * 4.4, 10, -1.4, 3.4, .8, .4, fire); m.b(n, s * 7.8, 3, .8, 1.2, 1.6, 1.6, GOLD); m.b(n, s * 7.8, 11.6, .8, 1.2, 1.6, 1.6, GOLD)
    m.bone("flame", "w", (0, 9, -2)); m.b("flame", 0, 8, -2.6, 2.2, 3.4, 2.2, fire); m.b("flame", .4, 11.4, -2.6, 1.2, 1.8, 1.2, lit("gold", "gold"))


@arm
def hailglass_orb(m, b, r):
    """a whole winter, seen from outside"""
    claw = Mat("metal", "slate", lift=.16); glass = Mat("crystal", "ice", "cyan", gi=.6, lift=.06); core = lit("ice", "white")
    b(0, -3, 0, 2, 6, 2, claw); b(0, 2.6, 0, 4.4, 1.6, 4.4, STEEL)
    for x, z in ((-1, -1), (1, -1), (-1, 1), (1, 1)): b(x * 2.7, 3.6, z * 2.7, 1.3, 4, 1.3, claw); b(x * 2.3, 7.4, z * 2.3, 1.1, 1.6, 1.1, STEEL)
    m.bone("orb", "w", (0, 8.4, 0)); m.b("orb", 0, 5.4, 0, 5, 6, 5, glass); m.b("orb", 0, 6.4, 0, 6, 4, 4, glass); m.b("orb", 0, 6.4, 0, 4, 4, 6, glass); m.b("orb", 0, 7.2, 0, 2.4, 2.4, 6.6, core); m.bone("flakes", "w", (0, 8.4, 0))
    for i in range(6): a = math.radians(i * 60); m.b("flakes", 5.6 * math.cos(a), 7.6 + (i % 2) * 2, 5.6 * math.sin(a), 1, 1, 1, core)


@arm
def stormcaller(m, b, r):
    """point it at someone else"""
    brass = Mat("metal", "gold", lift=.04); dark = Mat("metal", "deep", lift=.16); bolt = lit("star", "blue")
    b(0, -12, 0, 1.8, 26, 1.8, dark); b(0, -13.4, 0, 2.6, 2, 2.6, brass); b(0, -4, 0, 2.3, 7, 2.3, LEATHER)
    for y in (6, 9, 12): b(0, y, 0, 3.6, 1.2, 3.6, brass); b(0, y + 1.2, 0, 2.4, 1.4, 2.4, bolt)
    for s in (-1, 1): b(s * 2.6, 14, 0, 2, 2, 2, brass); b(s * 3.6, 15.6, 0, 1.6, 5, 1.6, brass); b(s * 3.2, 20.4, 0, 1.2, 1.6, 1.2, bolt)
    m.bone("arc", "w", (0, 18, 0)); m.b("arc", -.9, 15.4, 0, 1, 2.4, 1, bolt); m.b("arc", .5, 17.4, 0, 1.8, 1, 1, bolt); m.b("arc", .7, 18.2, 0, 1, 2.6, 1, bolt); m.b("arc", -.3, 20.4, 0, 1.8, 1, 1, bolt); m.b("arc", -.6, 21.2, 0, 1, 2, 1, bolt)


@arm
def wildroot_staff(m, b, r):
    """still growing, mind your fingers"""
    wood = Mat("bark", "bark", lift=.1); leaf = Mat("leaf", "leaf", lift=.18); moss = Mat("leaf", "moss", lift=.12); seed = lit("green", "lime")
    b(0, -12, 0, 2, 14, 2, wood); b(.5, 1, 0, 2, 8, 2, wood); b(0, 8, 0, 2, 6, 2, wood); b(.9, 4, 0, 1.2, 2.4, 2.6, moss); b(-.8, -9, 0, 1.2, 3, 2.6, moss); b(0, -4, 0, 2.5, 5, 2.5, LEATHER)
    for s in (-1, 1): b(s * 2, 13, 0, 3, 1.8, 2, wood); b(s * 3.8, 14, 0, 1.8, 5, 1.8, wood); b(s * 3, 18.6, 0, 1.8, 2.6, 1.6, wood); b(s * 1.6, 21, 0, 2, 1.4, 1.6, wood); b(s * 5, 16, 0, 1.6, 2.4, 2.4, leaf); b(s * 4.4, 20, 0, 2, 1.8, 2.2, leaf)
    b(0, 22, 0, 2.6, 2, 2.4, leaf); m.bone("seed", "w", (0, 17, 0)); m.b("seed", 0, 15.4, 0, 2.8, 3.2, 2.8, seed)


@arm
def nullstar(m, b, r):
    """the Guild's oldest secret: what is left when a star stops"""
    black = Mat("metal", "void", lift=.1); rim = lit("violet", "violet"); gold = GOLD; hole = Mat("metal", "void", lift=-.2)
    b(0, -12, 0, 1.8, 25, 1.8, black); b(0, -13.6, 0, 2.8, 2.2, 2.8, gold); b(0, -4, 0, 2.3, 7, 2.3, Mat("cloth", "purple", lift=.06)); b(0, 7, 0, 2.8, 1.4, 2.8, gold); b(0, 12, 0, 4, 1.8, 3, gold)
    for s in (-1, 1): b(s * 2.8, 13, 0, 1.8, 2, 2, gold); b(s * 4.2, 14.4, 0, 1.6, 7, 1.8, gold); b(s * 3, 21, 0, 1.8, 1.6, 1.8, gold); b(s * 5.2, 16.6, 0, 1, 2.4, 1.2, rim)
    m.bone("star", "w", (0, 18, 0)); m.b("star", 0, 16.2, 0, 3.6, 3.6, 3.6, hole); m.bone("ring", "w", (0, 18, 0))
    for i in range(8): a = math.radians(i * 45); m.b("ring", 3.1 * math.cos(a), 17.6, 3.1 * math.sin(a), 1.3, .8, 1.3, rim)


# what moves by itself: v.e is the skill's afterglow (1 when it goes off, then down to 0), v.a a turn that runs faster with it
SW = lambda hz, amp, ph=0: f"math.sin(q.life_time * {hz * 360:g} + {ph}) * {amp}"
PARTS = dict(moonveil=dict(moon=dict(position=[SW(.25, .5), SW(.4, .6), 0], rotation=[0, 0, SW(.3, 14)])), galesabre=dict(plume=dict(rotation=[SW(.9, 14), 0, SW(.6, 18, 50) + " - v.e * 40"])), oathkeeper=dict(halo=dict(rotation=[0, "v.a", 0], position=[0, SW(.35, 1), 0])),
             cinder_tome=dict(left=dict(rotation=[0, SW(.3, 5) + " - 16 + v.e * 14", 0]), right=dict(rotation=[0, SW(.3, -5) + " + 16 - v.e * 14", 0]), flame=dict(position=[0, SW(.7, .5), 0], scale=["1 + " + SW(1.3, .12) + " + v.e * 0.8"] * 3)),
             hailglass_orb=dict(orb=dict(rotation=[0, "v.a", 0], position=[0, SW(.35, .4) + " + v.e * 3", 0]), flakes=dict(rotation=[SW(.2, 12), "-v.a", 0], scale=["1 + v.e * 0.5"] * 3)), stormcaller=dict(arc=dict(rotation=[0, "math.floor(q.life_time * 9) * 77", 0], scale=["1 + v.e * 0.5"] * 3)),
             wildroot_staff=dict(seed=dict(rotation=[0, "v.a", 0], position=[0, SW(.4, .5), 0], scale=["1 + " + SW(.5, .08) + " + v.e * 0.5"] * 3)), nullstar=dict(star=dict(rotation=["v.a", "v.a * 0.7", 0], scale=["1 - v.e * 0.4"] * 3), ring=dict(rotation=[SW(.2, 24), "v.a", SW(.27, 20)], scale=["1 + v.e * 0.9"] * 3)),
             focus=dict(spark=dict(position=[0, SW(.5, .5), 0], rotation=[0, "v.a", 0]), halo=dict(rotation=[0, "-v.a * 0.7", SW(.3, 12)])), geode_staff=dict(motes=dict(rotation=[0, "v.a", 0], position=[0, SW(.4, .7), 0], scale=["1 + v.e * 0.6"] * 3)), grovebreaker=dict(sprout0=dict(rotation=[SW(.5, 8), 0, SW(.37, 10, 40) + " + v.e * 30"]), sprout1=dict(rotation=[SW(.45, 8, 90), 0, SW(.41, 10) + " - v.e * 30"])),
             sun_disc=dict(ring=dict(rotation=[0, 0, "v.a"])), crown_reaper=dict(crown=dict(rotation=[0, "v.a", 0], position=[0, SW(.35, .6) + " + v.e * 2.5", 0])),
             dragonmaw_cannon=dict(top=dict(rotation=[0, 0, "-(" + SW(.3, 2) + " + 2) - v.e * 26"]), low=dict(rotation=[0, 0, "(" + SW(.3, 2) + " + 2) + v.e * 18"])),
             rift_dagger=dict(tip=dict(position=[SW(.7, .4), SW(.45, .6, 60) + " + v.e * 6", SW(.6, .4, 130)], rotation=[0, "v.a", 0]), chip=dict(position=[SW(.5, .5, 200) + " - v.e * 3", SW(.6, .7), 0], rotation=["v.a", "v.a * 0.6", 0])))

# how each one sits in the hand: (offset, rotation, size) for other people's eyes and for your own; the grip is the hinge.
# For your own eyes the numbers are worked out from where it should stand on the screen: right is +x, up is +y, ahead is +z
import numpy as np
import moves
def seen(grip, up, edge, size):
    u = np.array(up, float); u /= np.linalg.norm(u); e = np.array(edge, float); e -= u * (e @ u); e /= np.linalg.norm(e)
    hand = np.array([8.5, 12, 12.]) + moves.ARM @ np.array([-1, -7, 1.])
    return [round(float(x), 2) for x in moves.ARM.T @ (np.array(grip, float) - hand)], [round(x, 1) for x in moves.euler(moves.ARM.T @ np.stack([e, u, np.cross(e, u)], 1))], size
BLADE = seen((14, 13, 19), (-.3, .84, .46), (-.35, -.4, .85), .8); HEAVY = seen((14, 9, 20), (-.24, .86, .46), (-.8, -.1, .55), .7); POLE = seen((13, 12, 20), (-.3, .84, .46), (-.5, -.3, .8), .72)
HOLD = dict(stormcaller=(([0, -1.5, -1], [64, 0, 90], .95), POLE), wildroot_staff=(([0, -1.5, -1], [64, 0, 90], .95), POLE), nullstar=(([0, -1.5, -1], [64, 0, 90], .95), POLE),
            cinder_tome=(([0, -2, -1], [50, 90, 0], .7), seen((11.5, 14, 19), (-.12, .96, .2), (.97, .1, -.1), .8)), hailglass_orb=(([0, -2, -1], [56, 0, 90], .85), seen((12.5, 14, 19), (-.15, .95, .25), (-.9, -.1, .3), .9)),
            focus=(([0, -1.5, -1], [66, 0, 90], .9), seen((13.5, 13.5, 19), (-.28, .86, .44), (-.6, -.2, .75), .85)), grovebreaker=(([0, -1.5, -1], [66, 0, 90], .9), HEAVY), avalanche_maul=(([0, -1.5, -1], [66, 0, 90], .9), HEAVY), cinder_cleaver=(([0, -1.5, -1], [70, 0, 90], .95), seen((14, 12, 19), (-.26, .86, .46), (-.3, -.4, .86), .78)),
            scorpion_glaive=(([0, -1.5, -1], [80, 0, 90], 1), POLE), crown_reaper=(([0, -1.5, -1], [62, 0, 90], .95), seen((13, 10, 21), (-.1, .9, .42), (-.55, -.2, .8), .68)), geode_staff=(([0, -1.5, -1], [64, 0, 90], .95), POLE),
            sun_disc=(([0, -1.5, -1], [74, 0, 90], .9), seen((14, 14, 20), (-.3, .9, .3), (-.75, 0, .6), .8)), dragonmaw_cannon=(([0, 0, -1], [100, 0, 90], .8), seen((15, 17, 22), (-.12, .1, 1), (0, -1, 0), .8)),
            rift_dagger=(([0, -1.5, -1], [72, 0, 90], .9), seen((13.5, 14, 18), (-.3, .8, .5), (-.35, -.4, .85), .9)), frostfang_blades=(([0, -1.5, -1], [72, 0, 90], .95), seen((14, 13, 19), (-.3, .84, .46), (-.75, -.3, .6), .8)))
def hold(k): return HOLD.get(k, (([0, -1.5, -1], [70, 0, 90], .95), BLADE))


def write(only=None):
    """bake every weapon into the pack: model, picture, hold, inventory icon"""
    import json, os, subprocess, bedrock as B
    from PIL import Image
    os.makedirs(f"{B.RP}/models/entity/rw_arm", exist_ok=True); os.makedirs(f"{B.RP}/textures/entity/rw_arm", exist_ok=True); anims = {}
    for k, g in ARMS.items():
        if only and k not in only: continue
        g(); id = "arm_" + k; r = json.load(open(f"{B.ASSETS}/rigs/{id}.json")); B.texture(id); geo = B.geometry(r); geo["description"]["identifier"] = f"geometry.rw.{id}"; geo["description"].update(visible_bounds_width=6, visible_bounds_height=6)
        for b in geo["bones"]:
            b["pivot"][1] += 24
            for c in b.get("cubes", []): c["origin"][1] += 24
            b["name"] = "rw_" + b["name"]; 
            if "parent" in b: b["parent"] = "rw_" + b["parent"]
        root = geo["bones"][0]; assert "parent" not in root; root["pivot"] = [0, 24, 0]; root["binding"] = "q.item_slot_to_bone_name(c.item_slot)" # the game hangs it in the hand, 24 up
        json.dump({"format_version": "1.16.0", "minecraft:geometry": [geo]}, open(f"{B.RP}/models/entity/rw_arm/{k}.geo.json", "w"), separators=(",", ":"))
        os.replace(f"{B.RP}/textures/entity/rw/{id}.png", f"{B.RP}/textures/entity/rw_arm/{k}.png"); im = Image.open(f"{B.RP}/textures/entity/rw_arm/{k}.png").convert("RGBA"); full = im.copy(); full.putalpha(im.getchannel("A").point(lambda a: 255 if a else 0)); full.save(f"{B.RP}/textures/entity/rw_arm/{k}_plain.png", optimize=True) # the enchanted look cuts holes where light is stored
        far, own = hold(k); pick = lambda i: [f"c.is_first_person ? {a} : {b}" for a, b in zip(own[i], far[i])]; bones = {root["name"]: {"position": pick(0), "rotation": pick(1), "scale": f"c.is_first_person ? {own[2]} : {far[2]}"}}
        for n, t in PARTS.get(k, {}).items(): bones["rw_" + n] = t
        anims[f"animation.rw.arm.{k}"] = {"loop": True, "bones": bones}
    if not only: json.dump({"format_version": "1.10.0", "animations": anims}, open(f"{B.RP}/animations/rw_arms.animation.json", "w"), separators=(",", ":"))
def attachable(k): return {"format_version": "1.10.0", "minecraft:attachable": {"description": {"identifier": f"rw:{k}", "materials": {"default": "entity_emissive_alpha", "enchanted": "entity_alphatest_glint"}, "textures": {"default": f"textures/entity/rw_arm/{k}", "plain": f"textures/entity/rw_arm/{k}_plain", "enchanted": "textures/misc/enchanted_item_glint"},
    "geometry": {"default": f"geometry.rw.arm_{k}"}, "animations": {"hold": f"animation.rw.arm.{k}"}, "scripts": {"pre_animation": ["v.e = q.cooldown_time('slot.weapon.mainhand') > 0 ? math.pow(math.clamp(q.cooldown_time_remaining('slot.weapon.mainhand') / q.cooldown_time('slot.weapon.mainhand'), 0, 1), 2) : 0;", "v.a = math.mod((v.a ?? 0) + q.delta_time * (40 + 900 * v.e), 360);"], "animate": ["hold"]}, "render_controllers": ["controller.render.rw_arm"]}}}
RENDER = {"format_version": "1.8.0", "render_controllers": {"controller.render.rw_arm": {"geometry": "Geometry.default", "materials": [{"*": "variable.is_enchanted ? Material.enchanted : Material.default"}], "textures": ["variable.is_enchanted ? Texture.plain : Texture.default", "Texture.enchanted"]}}}
def icons(out, which=None, folder="rw_arm"):
    """pictures for the inventory, taken from the models"""
    import json, math, os, subprocess, bedrock as B
    from PIL import Image
    os.makedirs("/tmp/armic", exist_ok=True)
    def shot(k, mid, size, turn):
        subprocess.run(["bash", "/tmp/bp2.sh", "/tmp/armic", "64", f"armicon:{24 - mid:.2f}:{size:.3f}:{turn}", k], env={**os.environ, "RPX": "/tmp/armrp"}, stdout=subprocess.DEVNULL); return Image.open(f"/tmp/armic/{k}.png")
    os.makedirs("/tmp/armrp/models/entity", exist_ok=True); os.makedirs("/tmp/armrp/textures/entity", exist_ok=True)
    for a, b in (("models/entity/rw", f"models/entity/{folder}"), ("textures/entity/rw", f"textures/entity/{folder}")):
        if os.path.islink(f"/tmp/armrp/{a}"): os.unlink(f"/tmp/armrp/{a}")
        os.symlink(f"{os.path.abspath(B.RP)}/{b}", f"/tmp/armrp/{a}")
    for k in which or ARMS:
        turn = 14 if which is None else which[k][0]; ys = [y for b in json.load(open(f"{B.RP}/models/entity/{folder}/{k}.geo.json"))["minecraft:geometry"][0]["bones"] for c in b.get("cubes", []) for y in (c["origin"][1], c["origin"][1] + c["size"][1])]; mid = (min(ys) + max(ys)) / 2; size = (max(ys) - min(ys)) / 9
        if which: # armour stands upright, a weapon lies across its square
            g = json.load(open(f"{B.RP}/models/entity/{folder}/{k}.geo.json")); g["minecraft:geometry"][0]["bones"][0].update(pivot=[0, mid, 0], rotation=[0, 0, which[k][1]]); os.makedirs("/tmp/armrp/models/entity/up", exist_ok=True); json.dump(g, open(f"/tmp/armrp/models/entity/up/{k}.geo.json", "w"))
            if os.path.islink("/tmp/armrp/models/entity/rw"): os.unlink("/tmp/armrp/models/entity/rw")
            os.symlink("/tmp/armrp/models/entity/up", "/tmp/armrp/models/entity/rw")
        for _ in range(5 if which else 3): bb = shot(k, mid, size, turn).getbbox(); size *= max(bb[2] - bb[0], bb[3] - bb[1]) / 58
        im = shot(k, mid, size, turn); bb = im.getbbox(); c = im.crop(bb); z = 58 / max(c.size); c = c.resize((round(c.width * z), round(c.height * z)), Image.LANCZOS) if which and z > 1.1 else c; o = Image.new("RGBA", (64, 64)); o.paste(c, ((64 - c.width) // 2, (64 - c.height) // 2)); o.save(f"{out}/{k}.png", optimize=True)

if __name__ == "__main__":
    write()
    print("arms", len(ARMS))
