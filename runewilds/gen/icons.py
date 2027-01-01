"""32 px item icons, drawn along the blade: u runs from the grip (0) to the tip (~31), v across it (light side is v<0)."""
import math, os, json
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); RP = f"{HERE}/../addon/RP"
def ramp(s): return [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in s.split()]
P = dict(
    wood=ramp("2b1a12 4a2d1b 6b4327 8d5f38 b0824f"), leaf=ramp("16351c 24562a 3b7f35 63ab45 a5dd6a"), steel=ramp("23293a 414c62 6d7c94 a3b3c4 e6f0f5"), dark=ramp("0f0d18 1e1a2e 332d4a 4d4668 756c93"),
    ice=ramp("16406e 2a74ad 54afdb 9be0f5 ecfeff"), gold=ramp("5a3310 95601a d1982a f5cf55 fff6b8"), sand=ramp("5a4327 8a6b3e bb9a5f e0c88d fbeebf"), teal=ramp("0c3a3e 15636a 23989a 4fd0c4 b4fff0"),
    red=ramp("4a0d14 86161e c42a26 ee5a3a ffab7a"), lava=ramp("7a1a08 c93a0a ff7a12 ffc02e fff6a8"), violet=ramp("2a1150 4f2290 8040cf b57af2 ecd0ff"), pink=ramp("5a1a66 a03aa8 dd6ad8 ffa8f0 fff0ff"),
    bone=ramp("4a4238 7d7360 b0a68c dcd5bc fbf8ea"), venom=ramp("1b4010 367a18 63b524 a2e83e e6ffa0"), rock=ramp("1c1a22 34313d 524e5d 79758a a9a6b8"), star=ramp("2b2f70 5560b8 95a6ee d2dcff ffffff"), hide=ramp("2e1610 562a1a 84442a b06a40 d69a64"))
OUT = (18, 12, 24)
class Icon:
    def __init__(s, k=1, n=32): s.k = k; s.n = n; s.px = {}
    def uv(s, x, y): X, Y = x + .5, s.n - y - .5; return ((X + Y) / 2 - 15.5) * s.k + 15.5, (X - Y) / 2 * s.k
    def part(s, pal, f, sh=None, flat=False):
        """f(u,v) or f(x,y) -> signed depth (>0 inside), sh -> 0..1 brightness"""
        r = P[pal]
        for y in range(s.n):
            for x in range(s.n):
                a, b = (x + .5 - s.n / 2, y + .5 - s.n / 2) if flat else s.uv(x, y)
                d = f(a, b)
                if d <= 0: continue
                k = sh(a, b) if sh else (.5 - b * .16 if not flat else .55 - (a + b) * .035)
                if d < .75 and k > .3 and not flat: k = k * .8 + (.25 if b < 0 else -.1)
                k = max(0, min(.999, k)); s.px[x, y] = r[int(k * len(r))]
        return s
    def dot(s, pal, k, *pts):
        for x, y in pts: s.px[x, y] = P[pal][k]
        return s
    def img(s, outline=True):
        im = Image.new("RGBA", (s.n, s.n), (0, 0, 0, 0))
        if outline:
            for (x, y) in list(s.px):
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q = (x + dx, y + dy)
                    if q not in s.px and 0 <= q[0] < s.n and 0 <= q[1] < s.n: im.putpixel(q, OUT + (255,))
        for (x, y), c in s.px.items():
            if 0 <= x < s.n and 0 <= y < s.n: im.putpixel((x, y), c + (255,))
        return im
def bar(a, b, w, taper=0): return lambda u, v: min(u - a, b - u, w - taper * (u - a) - abs(v)) if a < u < b else -1
def blade(a, b, w, tip=5, wave=0, wl=5, bend=0): return lambda u, v: min(u - a + .01, (min(w, (b - u) * w / tip) + (wave * math.sin(u * 6.28 / wl))) - abs(v - bend * ((u - a) / (b - a)) ** 2 * 10)) if a < u < b else -1
def ell(cu, cv, ru, rv): return lambda u, v: (1 - math.hypot((u - cu) / ru, (v - cv) / rv)) * min(ru, rv)
def poly(*p):
    def f(a, b):
        c = False; m = 9e9
        for i in range(len(p)):
            (x1, y1), (x2, y2) = p[i], p[i - 1]
            if (y1 > b) != (y2 > b) and a < (x2 - x1) * (b - y1) / (y2 - y1) + x1: c = not c
            t = max(0, min(1, ((a - x1) * (x2 - x1) + (b - y1) * (y2 - y1)) / ((x2 - x1) ** 2 + (y2 - y1) ** 2 + 1e-9))); m = min(m, math.hypot(a - x1 - t * (x2 - x1), b - y1 - t * (y2 - y1)))
        return m if c else -m
    return f
def bar_flat(x1, x2, y1, y2): return lambda x, y: min(x - x1, x2 - x, y - y1, y2 - y)
def cut(f, g): return lambda a, b: min(f(a, b), -g(a, b))
def both(f): return lambda a, b: f(a, abs(b))
def grip(s, pal="wood", a=1.5, b=9, w=1.1): return s.part(pal, bar(a, b, w), lambda u, v: .35 + .4 * (int(u * .9) % 2) - v * .2)
ALL = {}
BIG = dict(grovebreaker=1.32, avalanche_maul=1.38, dragonmaw_cannon=1.3, scorpion_glaive=1.16, crown_reaper=1.12, cinder_cleaver=1.1, geode_staff=1.1)
def icon(f): ALL[f.__name__] = f(Icon(BIG.get(f.__name__, 1))); return f
CORE = lambda u, v: .95 if abs(v) < .7 else .55 - v * .2

@icon
def briarfang(s):
    grip(s, "wood"); s.part("leaf", both(poly((8, 0), (10, 5.2), (11.4, 2), (12, 0)))); s.part("leaf", blade(10.5, 30, 2.7, 9, .55, 4.4)); s.part("venom", blade(12, 27, .8, 6), lambda u, v: .9); s.part("red", ell(1.6, 0, 1.6, 1.6))
    for u in (14, 18, 22): s.part("wood", both(poly((u, 1.6), (u + 1.2, 4.4 - u * .06), (u + 2.2, 1.4))))
    return s
@icon
def grovebreaker(s):
    grip(s, "wood", 1, 20, 1.15); s.part("wood", poly((18, -8), (28, -8), (29, 0), (28, 8), (18, 8), (17, 0)), lambda u, v: .55 - v * .035 + .18 * math.sin(v * 1.7)); s.part("leaf", both(poly((17, 5), (29, 5), (29.5, 9), (17.5, 9)))); s.part("venom", ell(23, 0, 2.6, 2.6), lambda u, v: .95 - math.hypot(u - 23, v) * .2); s.part("leaf", ell(4, 0, 1.4, 2)); return s
@icon
def frostfang_blades(s):
    for o in (-3.6, 3.6):
        g = lambda f, o=o: (lambda u, v: f(u + abs(o) * .2, v - o))
        s.part("steel", g(bar(2, 8, 1))); s.part("ice", g(both(poly((7.4, 0), (8, 3.2), (9.6, 2.4), (9.8, 0))))); s.part("ice", g(blade(9.4, 27, 1.9, 8, bend=.0)), lambda u, v, o=o: .6 - (v - o) * .28 + (u - 10) * .012)
    return s
@icon
def avalanche_maul(s):
    grip(s, "steel", 1, 19, 1.1); s.part("ice", poly((17, -7), (20, -9.5), (28, -8.5), (30, -4), (29, 5), (27, 9), (19, 9), (17, 6)), lambda u, v: .55 - v * .05 + .2 * (((u * 1.1 + v) % 5) < 1.4)); s.part("steel", bar(16.6, 19, 5.5)); s.part("star", ell(24, 0, 2.2, 2.2), lambda u, v: .95 - math.hypot(u - 24, v) * .2); s.part("ice", both(poly((21, 8), (23, 13), (25.5, 8)))); return s
@icon
def scorpion_glaive(s):
    grip(s, "hide", 6, 25, 1); s.part("gold", bar(9, 10.6, 1.8)); s.part("gold", bar(20, 21.8, 1.9)); s.part("sand", poly((21, -1.8), (26, -5), (31, -3), (27, -1), (25, 2), (21, 1.8))); s.part("sand", poly((10, 1.8), (5, 5), (0, 3), (4, 1), (6, -2), (10, -1.8))); s.part("venom", ell(29.4, -2.8, 1.8, 1.4), lambda u, v: .9); s.part("venom", ell(1.7, 2.8, 1.8, 1.4), lambda u, v: .9); return s
@icon
def sun_disc(s):
    f = True
    for i in range(8):
        a = i * math.pi / 4 + .2; c, d = math.cos(a), math.sin(a)
        s.part("gold", poly((c * 8 - d * 2.6, d * 8 + c * 2.6), (c * 14.6 - d * -1.5, d * 14.6 + c * -1.5), (c * 8 + d * 2.6, d * 8 - c * 2.6)), flat=f)
    s.part("gold", cut(ell(0, 0, 10, 10), ell(0, 0, 5, 5)), lambda x, y: .62 - (x + y) * .035, f); s.part("teal", cut(ell(0, 0, 8.4, 8.4), ell(0, 0, 6.6, 6.6)), lambda x, y: .6 - (x + y) * .03, f); s.part("lava", ell(0, 0, 3.6, 3.6), lambda x, y: .95 - math.hypot(x + .8, y + .8) * .14, f); return s
@icon
def geode_staff(s):
    grip(s, "rock", 1, 22, 1.1); s.part("rock", both(poly((19, 0), (21, 4.6), (27, 5.2), (25, 3), (23, 2.4)))); s.part("violet", poly((21, 0), (24, -3.4), (31, 0), (24, 3.4)), lambda u, v: .72 - v * .16 + (u - 25) * .02); s.part("violet", poly((20, 3), (22, 6.4), (24.6, 4)), None); s.part("violet", poly((20, -3), (22, -6.4), (24.6, -4)), lambda u, v: .8); s.part("gold", bar(16.6, 18.4, 1.9)); return s
@icon
def crown_reaper(s):
    grip(s, "dark", 1, 27, 1); s.part("gold", bar(23, 25, 1.9)); s.part("violet", cut(ell(18, 4.5, 11.5, 11), ell(14.5, 6.5, 10.8, 10.5)), lambda u, v: .75 - (30 - u) * .02 - .02 * v); s.part("dark", ell(26.5, .4, 2.4, 2.4)); s.part("pink", ell(26.5, .4, 1.3, 1.3), lambda u, v: .9); s.part("gold", ell(2, 0, 1.6, 1.6)); return s
@icon
def cinder_cleaver(s):
    grip(s, "hide", 1, 9, 1.2); s.part("steel", bar(8.4, 10.4, 3.6)); s.part("rock", poly((10, -2.4), (27, -4.4), (30.5, 0), (27, 3.4), (22, 6.4), (10, 4)), lambda u, v: .5 - v * .07); s.part("lava", poly((11, 2.6), (22, 4.8), (29, .6), (30, .4), (22, 6.2), (10.5, 3.8)), lambda u, v: .8); s.part("lava", lambda u, v: .55 - abs(v + .8 - 1.1 * math.sin(u * .9)) if 11.5 < u < 26 else -1, lambda u, v: .7); return s
@icon
def dragonmaw_cannon(s):
    s.part("rock", poly((3, -3), (18, -4), (18, 4), (3, 3)), lambda u, v: .5 - v * .1); s.part("hide", poly((7, 3), (4.5, 9), (7.5, 9.5), (10.5, 3.5))); s.part("rock", both(poly((17, 1.6), (18, 6), (26, 6.6), (30, 3.4), (24, 2.6)))); s.part("lava", poly((17, -2), (26, -2.6), (26, 2.6), (17, 2)), lambda u, v: .95 - abs(v) * .22); s.part("bone", both(poly((25, 2.8), (26.6, .6), (27.6, 3.2)))); s.part("bone", both(poly((17, 5), (12, 9.4), (20.5, 6)))); s.part("gold", bar(4, 5.6, 3.5)); s.part("gold", bar(12, 13.6, 4.1)); s.part("lava", both(ell(20.5, 4.8, 1, .9)), lambda u, v: .95); return s
@icon
def rift_dagger(s):
    grip(s, "dark", 4, 11, 1.1); s.part("violet", both(poly((10, 0), (9, 5.4), (12.6, 3.4), (12.6, 0)))); s.part("pink", poly((12, -2.2), (17, -3.2), (19, -1), (27.5, 0), (19.5, 2), (17, 3.2), (12, 2.2)), lambda u, v: .66 - v * .16); s.part("star", poly((14, -.6), (24, -.4), (24, .3), (14, .6)), lambda u, v: .97); s.part("pink", ell(3.6, 0, 1.7, 1.7)); return s
@icon
def starfall(s):
    grip(s, "dark", 1, 8, 1.1); s.part("gold", both(poly((7, 0), (6, 6.8), (8.6, 5.6), (10.4, 2.4), (10.4, 0)))); s.part("star", blade(10, 31.5, 2.7, 8), lambda u, v: .75 - v * .14 + (u - 10) * .008); s.part("pink", blade(11, 27, .75, 5), lambda u, v: .8); s.part("star", ell(8.6, 0, 2, 2), lambda u, v: .97); s.part("gold", both(poly((13, 2.4), (15.6, 5), (17, 2.4)))); s.part("star", ell(1.7, 0, 1.6, 1.6)); return s

def essence(pal, core):
    s = Icon(); f = lambda x, y: ell(0, 2.5, 7.5, 7.5)(x, y) if y > 0 else poly((-7, 2), (-4, -4), (1.5, -13), (3, -6), (7, 2))(x, y)
    s.part(pal, f, lambda x, y: .72 - math.hypot(x + 2, y - 1) * .05, True); s.part(core, ell(.4, 3.4, 3.6, 3.8), lambda x, y: .98 - math.hypot(x, y - 3) * .1, True); return s.dot(pal, 4, (11, 15), (11, 16), (12, 14))
def heart(pal, core):
    s = Icon(); h = lambda x, y: max(ell(-4.6, -3, 5.6, 5.6)(x, y), ell(4.6, -3, 5.6, 5.6)(x, y), poly((-9.6, -.6), (9.6, -.6), (0, 11.5))(x, y))
    s.part(pal, h, lambda x, y: .6 - (x + y) * .04, True); s.part(core, lambda x, y: h(x * 1.9, y * 1.9), lambda x, y: .95 - math.hypot(x + 1, y + 1) * .1, True); s.part(core, lambda x, y: .5 - abs(x - 2.4 * math.sin(y * .8)) if -8 < y < 9 and h(x, y) > .6 else -1, lambda x, y: .6, True); return s.dot(pal, 4, (8, 10), (9, 9), (8, 11), (10, 9))
def sigil(pal, glyph):
    s = Icon(); s.part("rock", lambda x, y: 11.8 - max(abs(x), abs(y), (abs(x) + abs(y)) * .72), lambda x, y: .55 - (x + y) * .03, True); s.part("gold", lambda x, y: min(11 - max(abs(x), abs(y), (abs(x) + abs(y)) * .72), max(abs(x), abs(y), (abs(x) + abs(y)) * .72) - 9), lambda x, y: .6 - (x + y) * .03, True)
    s.part(pal, glyph, lambda x, y: .8 - math.hypot(x, y) * .03, True); return s
GL = dict(gloam=lambda x, y: max(poly((0, -7), (4.6, -1), (0, 5), (-4.6, -1))(x, y), .9 - abs(x) if -1 < y < 7 else -1), frost=lambda x, y: max(.9 - abs(x), .9 - abs(x * .5 - y * .866), .9 - abs(x * .5 + y * .866)) if math.hypot(x, y) < 7 else -1, sun=lambda x, y: max(ell(0, 0, 3.6, 3.6)(x, y), .9 - min(abs(x), abs(y), abs(x - y) * .7, abs(x + y) * .7) if 4.6 < math.hypot(x, y) < 7.4 else -1),
          deep=lambda x, y: cut(poly((-7, 0), (0, -4.6), (7, 0), (0, 4.6)), ell(0, 0, 1.7, 3))(x, y), ember=lambda x, y: poly((0, -7.6), (3, -2), (5.4, 1), (3.6, 6.4), (-3.6, 6.4), (-5.4, 1), (-2.6, -1))(x, y), star=lambda x, y: (5.5 - (abs(x) ** .5 + abs(y) ** .5) ** 2) if abs(x) + abs(y) < 9 else -1)
RE = dict(gloam=("leaf", "venom"), frost=("ice", "star"), sun=("gold", "lava"), deep=("violet", "pink"), ember=("red", "lava"), star=("star", "pink"))
for k, (a, b) in RE.items():
    ALL[f"essence_{k}"] = essence(a, b); ALL[f"sigil_{k}"] = sigil(b, GL[k])
    if k != "star": ALL[f"heart_{k}"] = heart(a, b)
@icon
def wayfinder(s):
    s.part("gold", ell(0, 0, 12, 12), None, True); s.part("dark", ell(0, 0, 9.6, 9.6), lambda x, y: .5 - (x + y) * .04, True); s.part("pink", poly((0, -8), (2.4, 0), (-2.4, 0)), lambda x, y: .8, True); s.part("star", poly((0, 8), (2.4, 0), (-2.4, 0)), lambda x, y: .6, True); s.part("gold", ell(0, 0, 1.6, 1.6), lambda x, y: .9, True)
    for x, y in ((0, -9), (9, 0), (0, 8), (-9, 0)): s.dot("teal", 3, (16 + x, 16 + y), (15 + x, 16 + y) if x == 0 else (16 + x, 15 + y))
    return s
@icon
def journal(s):
    s.part("bone", poly((-8, -9), (10.6, -9), (10.6, 11.4), (-8, 11.4)), lambda x, y: .7 if int(y + 20) % 2 else .5, True); s.part("violet", poly((-10, -12), (9, -12), (9, 9.4), (-10, 9.4)), lambda x, y: .5 - (x + y) * .018, True); s.part("dark", poly((-10, -12), (-6.6, -12), (-6.6, 9.4), (-10, 9.4)), None, True); s.part("gold", lambda x, y: (5.4 - (abs(x - 1.4) ** .5 + abs(y + 1.4) ** .5) ** 2), lambda x, y: .85, True)
    for x, y in ((8, -12), (8, 9), (-6, -12), (-6, 9)): s.dot("gold", 3, (16 + x, 16 + y), (15 + x, 16 + y))
    return s
@icon
def rift_horn(s):
    s.part("bone", cut(ell(0, -4, 13, 14), ell(-2.6, -9, 11, 12.6)), lambda x, y: .6 - (x + y) * .03, True); s.part("gold", poly((7, -9), (13, -11), (14, -6), (9, -4)), None, True); s.part("violet", poly((-8, 3), (-5, 7), (-3, 5), (-6, 1.4)), lambda x, y: .75, True); s.part("violet", poly((2, 9), (5, 8), (4, 4.4), (1.6, 5)), lambda x, y: .75, True); return s
@icon
def wild_heart(s): ALL["_"] = None; return heart("red", "gold")
ALL["stag_charm"] = sigil("teal", lambda x, y: max(.95 - abs(abs(x) - 1.2 - max(0, -y) * .55) if -7.5 < y < 2 else -1, .9 - abs(y + 3.2 + (abs(x) - 5) * .5) if 3 < abs(x) < 7 else -1, ell(0, 3.4, 2.3, 3.4)(x, y)))
def whistle():
    s = Icon(); s.part("rock", poly((-12, 3), (5, -8), (11, -9), (12, -4), (7, -1), (-9, 9), (-13, 7)), lambda x, y: .6 - (x + y * 1.5) * .03, True); s.part("lava", poly((-6, 1.6), (3, -4.4), (4.4, -2), (-4.6, 4)), lambda x, y: .85 - abs(y) * .04, True); s.part("gold", poly((6, -9), (9, -9.6), (10.6, -3.6), (8, -2)), None, True); s.part("bone", poly((-13, 3), (-10, 1), (-7, 7), (-11, 9.6)), None, True); s.part("lava", ell(-1.5, 9, 2.6, 2.6), lambda x, y: .9, True); s.part("gold", lambda x, y: .8 - abs(math.hypot(x - 11, y - 3) - 4), lambda x, y: .7, True); return s
ALL["wyvern_whistle"] = whistle()
def key():
    s = Icon(); s.part("gold", lambda u, v: 1.1 - abs(math.hypot(u - 24, v) - 4.6)); s.part("pink", ell(24, 0, 2.8, 2.8), lambda u, v: .95 - math.hypot(u - 24, v) * .14); s.part("star", bar(3, 19.6, 1.1), lambda u, v: .75 - v * .2); s.part("star", poly((4, 0), (4, 5), (6.4, 5), (6.4, 3), (8, 3), (8, 6), (10.4, 6), (10.4, 0)), lambda u, v: .6); s.part("gold", bar(17.6, 19.4, 2)); return s
ALL["rift_key"] = key()
@icon
def soul_orb(s): # a cut crystal held in a gold cage
    hx = lambda r: lambda x, y: r - max(abs(x), abs(x) * .5 + abs(y) * .866)
    s.part("gold", hx(12.4), lambda x, y: .6 - (x + y) * .03, True); s.part("dark", hx(10.6), lambda x, y: .4, True); s.part("violet", hx(9.6), lambda x, y: .62 - (x + y) * .035, True); s.part("teal", poly((0, -9), (6.4, -3), (0, 1.6), (-6.4, -3)), lambda x, y: .8 - (x + y) * .03, True); s.part("pink", poly((0, 2.4), (5.4, -1), (0, 9.6), (-5.4, -1)), lambda x, y: .74 - x * .04, True)
    s.part("gold", lambda x, y: .9 - abs(abs(x) * .866 - abs(y + .4) * .5) if hx(11.8)(x, y) > 0 and math.hypot(x, y) > 4.4 else -1, lambda x, y: .72 - (x + y) * .02, True); s.part("star", lambda x, y: (3.4 - (abs(x) ** .5 + abs(y) ** .5) ** 2), lambda x, y: .97, True); return s
@icon
def bond_flute(s):
    s.part("wood", bar(3, 28, 2.1), lambda u, v: .62 - v * .16); s.part("gold", bar(3, 6, 2.6)); s.part("gold", bar(25, 28.6, 2.6)); s.part("gold", bar(14.6, 16, 2.4))
    for u in (9, 12, 19, 22): s.part("dark", ell(u, -.2, 1, 1), lambda a, b: .2)
    s.part("teal", ell(29.4, 0, 2.2, 1.9), lambda u, v: .9); s.part("pink", poly((5, 2), (2, 7), (5.6, 6.4), (7.4, 2)), lambda u, v: .75); return s
@icon
def guild_badge(s):
    s.part("gold", poly((-10, -9), (0, -12), (10, -9), (9, 3), (0, 12), (-9, 3)), lambda x, y: .74 - (x + y) * .03, True); s.part("teal", poly((-7, -6.6), (0, -8.8), (7, -6.6), (6.2, 2), (0, 8.4), (-6.2, 2)), lambda x, y: .5 - (x + y) * .03, True)
    s.part("star", lambda x, y: 5.6 - (abs(x) ** .5 + abs(y + 1) ** .5) ** 2 * .8 if abs(x) < 6 and abs(y + 1) < 6 else -1, lambda x, y: .95 - math.hypot(x, y + 1) * .06, True); return s
@icon
def guild_tonic(s):
    s.part("ice", ell(0, 4, 8.6, 8), lambda x, y: .8 - math.hypot(x + 3, y) * .05, True); s.part("gold", lambda x, y: min(ell(0, 4, 7, 6.4)(x, y), y - 1.4), lambda x, y: .85 - (x + y) * .03, True); s.part("ice", bar_flat(-2.6, 2.6, -9, -2), lambda x, y: .75 - x * .06, True); s.part("wood", bar_flat(-2.8, 2.8, -13, -8.6), lambda x, y: .6, True); s.part("gold", bar_flat(-3.6, 3.6, -7.4, -5.8), None, True); return s.dot("star", 4, (12, 17), (12, 18), (13, 16))
@icon
def recall_stone(s):
    s.part("rock", lambda x, y: ell(0, 0, 11.4, 9.8)(x, y) + math.sin(math.atan2(y, x) * 5) * .6, lambda x, y: .72 - (x + y) * .03, True); s.part("teal", lambda x, y: .95 - abs(math.hypot(x, y) - 2.2 - (math.atan2(y, x) + math.pi) * .75) if math.hypot(x, y) < 7.6 else -1, lambda x, y: .9, True); return s
@icon
def insight_scroll(s):
    s.part("bone", poly((-8, -9), (8, -9), (8, 9), (-8, 9)), lambda x, y: .74 - (x + y) * .02, True); s.part("gold", bar_flat(-11, 11, -12, -8.4), lambda x, y: .7 - y * .0 - abs(x) * .02, True); s.part("gold", bar_flat(-11, 11, 8.4, 12), lambda x, y: .6 - abs(x) * .02, True); s.part("violet", lambda x, y: min(ell(0, 0, 6.4, 3.8)(x, y), 99), lambda x, y: .6, True); s.part("star", ell(0, 0, 2.2, 2.4), lambda x, y: .9, True); return s
@icon
def grave_bell(s):
    s.part("bone", lambda x, y: 1.2 - abs(math.hypot(x, y + 9.4) - 3.4), None, True); s.part("rock", poly((-3, -8), (3, -8), (6, -4), (7, 4), (10.4, 8.4), (-10.4, 8.4), (-7, 4), (-6, -4)), lambda x, y: .72 - (x + y * .4) * .05, True); s.part("violet", poly((-10, 6), (10, 6), (10.4, 8.6), (-10.4, 8.6)), lambda x, y: .7, True); s.part("bone", ell(0, -1, 3.4, 3.2), lambda x, y: .9 - (x + y) * .05, True); s.part("bone", bar_flat(-1.8, 1.8, 0, 4), lambda x, y: .8, True)
    s.dot("dark", 1, (14, 14), (14, 15), (17, 14), (17, 15), (15, 19), (16, 19)); s.part("gold", ell(0, 11, 2.2, 2.2), None, True); return s
@icon
def storm_pearl(s):
    s.part("ice", ell(0, 0, 11.6, 11.6), lambda x, y: .78 - math.hypot(x + 4, y + 4) * .05, True); s.part("star", lambda x, y: 1.1 - abs(math.hypot(x * 1.0, y * 2.4) - 9 + math.sin(math.atan2(y, x) * 3) * .8) if math.hypot(x, y) < 11 else -1, lambda x, y: .6, True); s.part("gold", poly((2, -9), (-4.4, 1.2), (-.6, 1.2), (-2.4, 9), (5, -2), (1, -2)), lambda x, y: .85, True); return s
@icon
def silk_idol(s):
    s.part("gold", bar_flat(-7, 7, 9, 12), None, True); s.part("leaf", ell(0, 3.4, 6.4, 7), lambda x, y: .6 - (x + y) * .03, True)
    for q in (-1, 1):
        for k, (x, y) in enumerate(((11, -6), (12.4, -.6), (12, 5), (10, 10))): s.part("teal", poly((q * 4, 1 + k), (q * x * .8, y - 3), (q * x, y + 3), (q * x * .74, y - .6), (q * 4, 3.4 + k)), lambda a, b: .6, True)
    s.part("bone", ell(0, -5.4, 4.6, 5.6), lambda x, y: .84 - (x + y) * .03, True); s.part("gold", poly((-5, -9), (-4, -13), (-1.6, -10), (0, -14.4), (1.6, -10), (4, -13), (5, -9)), None, True); return s.dot("venom", 4, (14, 9), (17, 9), (13, 11), (18, 11), (15, 20), (16, 20), (15, 21), (16, 21))
@icon
def drowned_bell(s):
    s.part("gold", lambda x, y: 1.3 - abs(math.hypot(x, y + 10) - 3), None, True); s.part("teal", poly((-3, -8), (3, -8), (6.4, -4), (7.4, 4), (11, 8.6), (-11, 8.6), (-7.4, 4), (-6.4, -4)), lambda x, y: .74 - (x + y * .4) * .05, True); s.part("gold", poly((-10.4, 6), (10.4, 6), (11, 8.8), (-11, 8.8)), lambda x, y: .7, True); s.part("ice", ell(0, 11, 2.4, 2.4), None, True)
    for x, y, r in ((-4.6, 1, 2.2), (4, -3, 1.8), (5.4, 3.4, 1.6)): s.part("bone", ell(x, y, r, r), lambda a, b: .8, True)
    return s.dot("ice", 4, (15, 12), (15, 13), (15, 14), (16, 15), (16, 16))
@icon
def brass_key(s):
    s.part("gold", lambda x, y: 2.3 - abs(math.hypot(x + 6, y + 6) - 5), lambda x, y: .74 - (x + y) * .02, True); s.part("gold", lambda x, y: 1.6 - abs(x - y) * .7 if -3 < x < 12 else -1, lambda x, y: .66, True); s.part("gold", poly((8, 11), (11, 8), (14, 11), (11, 14)), None, True); s.part("gold", poly((4, 7.4), (6.4, 5), (9, 7.6), (6.6, 10)), None, True)
    for k in range(8): a = k * math.pi / 4; s.part("hide", ell(-6 + 7.6 * math.cos(a), -6 + 7.6 * math.sin(a), 1.5, 1.5), lambda x, y: .7, True)
    s.part("lava", ell(-6, -6, 2, 2), lambda x, y: .9, True); return s
@icon
def black_candle(s):
    s.part("gold", poly((-9, 9), (9, 9), (6, 13), (-6, 13)), None, True); s.part("dark", poly((-4.6, -3), (-1, -5), (4.6, -3.4), (4.8, 9.4), (-4.8, 9.4)), lambda x, y: .66 - x * .07, True); s.part("dark", bar_flat(-6.4, -3.6, 1, 7), lambda x, y: .8, True); s.part("violet", poly((0, -15), (3.6, -8.4), (2, -4.6), (-2, -4.6), (-3.4, -8)), lambda x, y: .6 + y * .0, True); s.part("pink", poly((0, -11), (1.8, -7.4), (0, -5), (-1.6, -7.4)), lambda x, y: .9, True); return s
@icon
def frozen_horn(s):
    s.part("ice", poly((-13, -9), (-7, -12), (-2, -4), (6, 1), (13, 3), (13, 11), (2, 9), (-8, 2)), lambda x, y: .7 - (x * .3 + y) * .05, True); s.part("bone", poly((10, 1.6), (14, 2.4), (14, 12), (10, 11)), None, True); s.part("gold", poly((-5, -8.4), (-2, -5), (-6, 2.6), (-9, 0)), None, True)
    for x, y, h in ((-1, 9, 4), (4, 11, 5), (8, 11, 3)): s.part("ice", poly((x - 1.4, y - 1), (x + 1.4, y - 1), (x, y + h)), lambda a, b: .9, True)
    return s
@icon
def mountain_seed(s):
    s.part("rock", poly((-9, 13), (-12, 5), (-6, -2), (0, -6), (6, -2), (12, 5), (9, 13)), lambda x, y: .62 - (x + y) * .03, True); s.part("leaf", poly((-12, 5), (-6, -2), (0, -6), (6, -2), (12, 5), (7, 3), (3, 6), (-2, 2), (-7, 6)), lambda x, y: .7 - y * .03, True); s.part("gold", poly((-3, -4), (0, -14), (3.4, -4), (0, 2)), lambda x, y: .9 - x * .06, True); s.part("gold", poly((5, -2), (9, -8), (9, 1)), lambda x, y: .8, True); return s
@icon
def tide_shell(s):
    s.part("teal", poly((0, 13), (-12, 2), (-12, -5), (-7, -11), (0, -13), (7, -11), (12, -5), (12, 2)), lambda x, y: .62 + .24 * math.cos(math.atan2(x, 14 - y) * 13), True); s.part("pink", poly((-5, 14), (-3, 9), (3, 9), (5, 14)), None, True); s.part("star", ell(0, 1, 3.6, 3.6), lambda x, y: .9 - (x + y) * .05, True); return s
@icon
def eclipse_disc(s):
    s.part("gold", lambda x, y: 13.4 - math.hypot(x, y) if math.cos(8 * math.atan2(y, x)) > .2 else 10.6 - math.hypot(x, y), lambda x, y: .86, True); s.part("dark", ell(0, 0, 8.6, 8.6), lambda x, y: .5 - (x + y) * .03, True); s.part("violet", poly((0, -4.6), (3.4, 0), (0, 4.6), (-3.4, 0)), lambda x, y: .8 - x * .06, True); return s
def armour(kind):
    s = Icon(); r, g, c = "dark", "gold", "teal"
    sh = lambda x, y: .6 - (x + y) * .035
    if kind == "helmet": s.part(r, poly((-10, 8), (-10, -3), (-5, -9), (5, -9), (10, -3), (10, 8), (5, 8), (5, 0), (-5, 0), (-5, 8)), sh, True); s.part(g, poly((-1.6, -12), (1.6, -12), (1.8, 2), (-1.8, 2)), None, True); s.part(g, poly((-10, -3), (-14, -9), (-9, -6)), None, True); s.part(g, poly((10, -3), (14, -9), (9, -6)), None, True); s.part(c, ell(0, -5, 1.7, 2.2), lambda x, y: .9, True)
    if kind == "chestplate": s.part(r, poly((-13, -9), (-5, -11), (0, -7), (5, -11), (13, -9), (12, 0), (8, 0), (8, 11), (-8, 11), (-8, 0), (-12, 0)), sh, True); s.part(g, poly((-13, -9), (-6, -11), (-7, -6), (-13, -4)), None, True); s.part(g, poly((13, -9), (6, -11), (7, -6), (13, -4)), None, True); s.part(g, bar_flat(-8, 8, 6, 8), None, True); s.part(c, ell(0, 0, 2.7, 3.3), lambda x, y: .92 - math.hypot(x, y) * .1, True)
    if kind == "leggings": s.part(r, poly((-8, -11), (8, -11), (9, 11), (2.6, 11), (0, -3), (-2.6, 11), (-9, 11)), sh, True); s.part(g, bar_flat(-8, 8, -11, -8), None, True); s.part(c, ell(0, -9.5, 1.7, 1.7), lambda x, y: .9, True); s.part(g, ell(-5.4, 3, 2, 2.4), None, True); s.part(g, ell(5.4, 3, 2, 2.4), None, True)
    if kind == "boots": s.part(r, poly((-9, -8), (-2.4, -8), (-2.4, 9), (-13, 9), (-13, 5), (-9, 3)), sh, True); s.part(r, poly((9, -8), (2.4, -8), (2.4, 9), (13, 9), (13, 5), (9, 3)), sh, True); s.part(g, bar_flat(-9, -2.4, -8, -5.6), None, True); s.part(g, bar_flat(2.4, 9, -8, -5.6), None, True); s.part(c, bar_flat(-12, -9, 5.4, 7), lambda x, y: .8, True); s.part(c, bar_flat(9, 12, 5.4, 7), lambda x, y: .8, True)
    return s
for k in ("helmet", "chestplate", "leggings", "boots"): ALL["runeguard_" + k] = armour(k)
ALL.pop("_", None)
WEAPONS = "briarfang grovebreaker frostfang_blades avalanche_maul scorpion_glaive sun_disc geode_staff crown_reaper cinder_cleaver dragonmaw_cannon rift_dagger starfall".split()
if __name__ == "__main__":
    os.makedirs(f"{RP}/textures/items/rw", exist_ok=True)
    for k, s in ALL.items(): s.img().save(f"{RP}/textures/items/rw/{k}.png")
    n = len(ALL); W = 9; sh = Image.new("RGBA", (W * 130, (n + W - 1) // W * 130), (110, 116, 130, 255))
    for i, k in enumerate(ALL): im = Image.open(f"{RP}/textures/items/rw/{k}.png").resize((128, 128), 0); sh.paste(im, (i % W * 130, i // W * 130), im)
    sh.save("/tmp/icons.png"); print(n, "icons")
