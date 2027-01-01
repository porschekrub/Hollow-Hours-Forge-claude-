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
    for x, y, z in ((4.6, 21, 0), (-4.4, 19.6, 1), (.6, 27.6, -1)): b(x, y, z, 1.2, 1.2, 1.2, lit("purple", "pink"))


@arm
def grovebreaker(m, b, r):
    """a root that grew around a boulder, and was swung"""
    stone = Mat("stone", "stone", lift=.04); moss = Mat("leaf", "moss", lift=.14); vine = Mat("leaf", "leaf", lift=.08); glow = lit("green", "lime")
    b(0, -9, 0, 2, 29, 2, WOOD); b(0, -10, 0, 3, 2, 3, moss); b(0, -7, 0, 2.6, 5, 2.6, LEATHER)
    b(0, 12, 0, 12, 8, 8, stone); b(-7, 11.4, 0, 3, 9.2, 9.2, stone); b(7, 11.4, 0, 3, 9.2, 9.2, stone) # a heavy face on both ends
    b(0, 19, 0, 12.4, 1.6, 8.4, moss); b(-7, 19.6, 0, 3.4, 1.6, 9.6, moss); b(7, 19.6, 0, 3.4, 1.6, 9.6, moss); b(-7.2, 17.6, -2, 3.2, 2, 5.8, moss); b(7.2, 17, 2.2, 3.2, 2.6, 5.4, moss)
    for x in (-3.6, 3.6): b(x, 11.6, 0, 1.4, 9.6, 8.8, WOOD)
    b(0, 20, 0, 3, 2, 3, WOOD); b(0, 14.4, 0, 3, 3, 9, glow)
    for x, z in ((-5.6, 2), (6.4, -2)): r(x, 21, z, 1, 3, 2, vine, (0, 30, 18)); r(x + 1, 21, z, 1, 2, 2, vine, (0, -20, -24))


if __name__ == "__main__":
    for g in ARMS.values(): g()
    print("arms", len(ARMS))
