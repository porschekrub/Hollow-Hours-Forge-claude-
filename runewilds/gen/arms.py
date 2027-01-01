"""Weapons as real solids, drawn along +y with the grip at the origin. smooth.py paints them."""
import math, zlib
import numpy as np
from core import Mat, R, GLOW
import smooth
V = lambda *a: np.array(a, float)


class Piece:
    def __init__(s, P, N, mat): lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0); s.P, s.N, s.mat, s.k = P, N, mat, mat.kind; s.c = (lo + hi) / 2; s.h = np.maximum((hi - lo) / 2, .15); s.M = np.eye(3)
    def loc(s, p): return p - s.c
    def d(s, p, grow=0): return np.zeros(len(p))


class Arm:
    def __init__(s, id): s.id, s.parts, s.sheets = id, [], []
    def add(s, P, N, mat, bone="blade"): s.parts.append((bone, Piece(np.array(P, float), np.array(N, float), mat))); return s.parts[-1][1]

    def sweep(s, path, size, mat, sec="round", n=10, up=(0, 0, 1), flat=None, mats=None, bone="blade", caps=True):
        """a body along a path. size: (half width, half thickness) at every point; sec: round | blade (two edges) | edge (one edge, on +width) | slab"""
        path = np.array(path, float); size = np.array([(a, a) if np.isscalar(a) else a for a in size], float); up = V(*up); T = np.gradient(path, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
        if sec == "round": ring = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
        elif sec == "blade": ring = [(1, 0), (.42, 1), (.16, .72), (-.16, .72), (-.42, 1), (-1, 0), (-.42, -1), (-.16, -.72), (.16, -.72), (.42, -1)]
        elif sec == "edge": ring = [(1, 0), (.35, .85), (-.7, 1), (-1, .6), (-1, -.6), (-.7, -1), (.35, -.85)]
        else: ring = [(1, .7), (.8, 1), (-.8, 1), (-1, .7), (-1, -.7), (-.8, -1), (.8, -1), (1, -.7)]
        ring = np.array(ring); k = len(ring); flat = sec != "round" if flat is None else flat; W = np.cross(T, up); W /= np.linalg.norm(W, axis=1, keepdims=True) + 1e-9; U = np.cross(T, W); X = np.stack([path + W * (ring[j, 0] * size[:, :1]) + U * (ring[j, 1] * size[:, 1:]) for j in range(k)], 1)
        by = {}
        for i in range(len(path) - 1):
            mid = (path[i] + path[i + 1]) / 2
            for j in range(k):
                j2 = (j + 1) % k; c = np.array([X[i, j], X[i, j2], X[i + 1, j2], X[i + 1, j]]); fn = np.cross(c[2] - c[0], c[3] - c[1]); ln = np.linalg.norm(fn)
                if ln < 1e-6: continue
                fn /= ln; fn = fn if fn @ (c.mean(0) - mid) > 0 or (sec == "blade" and ring[j, 1] + ring[j2, 1] != 0 and fn @ U[i] * (ring[j, 1] + ring[j2, 1]) > 0) else -fn
                if sec == "blade" and j in (2, 7): fn = U[i] * (1 if j == 2 else -1)
                nn = [fn] * 4 if flat else [W[a] * ring[b, 0] / max(.05, size[a, 0]) + U[a] * ring[b, 1] / max(.05, size[a, 1]) for a, b in ((i, j), (i, j2), (i + 1, j2), (i + 1, j))]; nn = [v / (np.linalg.norm(v) + 1e-9) for v in nn]; mt = (mats[j] if mats and mats[j] is not None else mat); by.setdefault(id(mt), (mt, [], []))[1].append(c); by[id(mt)][2].append(nn)
        if caps:
            for e, sg in ((0, -1), (len(path) - 1, 1)):
                if size[e].max() > .12:
                    for j in range(k): by.setdefault(id(mat), (mat, [], []))[1].append(np.array([path[e], X[e, j], X[e, (j + 1) % k], path[e]])); by[id(mat)][2].append([T[e] * sg] * 4)
        for mt, P, N in by.values(): P, N = smooth.orient(np.array(P), np.array(N)); s.add(P, N, mt, bone)
        return s

    def sword(s, y0, y1, w, t, mat, core=None, edge=None, tip=.22, wave=0, waves=3, curve=0, belly=0, n=12, sec="blade", bone="blade", x=0):
        """a blade. belly widens it, wave makes it a flame, curve bends it"""
        q = np.linspace(0, 1, n + 1); path, size = [], []
        for a in q: k = 1 if a < 1 - tip else math.sqrt(max(0, 1 - ((a - 1 + tip) / tip) ** 1.6)); path.append((x + curve * a * a + wave * math.sin(a * waves * 2 * math.pi) * (1 - a * .4), y0 + (y1 - y0) * a, 0)); size.append((max(.03, w * (1 - .18 * a + belly * math.sin(a * math.pi) ** 2) * k), max(.03, t * (1 - .5 * a) * k)))
        m = [edge or mat, None, core or mat, None, edge or mat, edge or mat, None, core or mat, None, edge or mat] if sec == "blade" else [edge or mat, None, None, None, None, None, edge or mat]
        return s.sweep(path, size, mat, sec, mats=m, bone=bone)

    def lathe(s, prof, mat, n=10, at=(0, 0, 0), axis=1, bone="blade", flat=False):
        """turned on a lathe: (height, radius) from bottom to top"""
        P, N = [], []; u, w = [(1, 2), (2, 0), (0, 1)][axis]; at = V(*at)
        for (h0, r0), (h1, r1) in zip(prof, prof[1:]):
            sl = (r0 - r1) / max(1e-6, math.hypot(h1 - h0, r1 - r0)); up = (h1 - h0) / max(1e-6, math.hypot(h1 - h0, r1 - r0))
            for i in range(n):
                a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; c, m = [], []
                for h, r, g in ((h0, r0, a), (h0, r0, b), (h1, r1, b), (h1, r1, a)): p = np.zeros(3); p[axis] = h; p[u] = math.cos(g) * r; p[w] = math.sin(g) * r; g2 = (a + b) / 2 if flat else g; q = np.zeros(3); q[axis] = sl; q[u] = math.cos(g2) * up; q[w] = math.sin(g2) * up; c.append(p + at); m.append(q)
                P.append(c); N.append(m)
        P, N = smooth.orient(np.array(P), np.array(N)); return s.add(P, N, mat, bone)

    def grip(s, y0, y1, r, mat, ring=None, turns=7):
        prof = []
        for i in range(turns * 2 + 1): a = i / (turns * 2); prof.append((y0 + (y1 - y0) * a, r * (1.12 if i % 2 else .94) * (1 + .12 * math.sin(a * math.pi))))
        return s.lathe(prof, mat, 10)
    def orb(s, at, h, mat, e=2, nu=10, nv=6, bone="blade"): h = V(*h) if not np.isscalar(h) else V(h, h, h); P, N = smooth.sup(h, e, nu, nv); return s.add(P + V(*at), N, mat, bone)
    def gem(s, at, h, mat, axis=1, tip=1, sides=6, rot=(0, 0, 0), both=False, bone="blade"):
        M = smooth.rot(rot); h = V(*h); P, N = smooth.gem(h, axis, tip, sides); s.add(P @ M.T + V(*at), N @ M.T, mat, bone)
        if both: P, N = smooth.gem(h * .6, axis, -tip, sides); s.add(P @ M.T + V(*at) - M[:, axis] * tip * h[axis] * .9, N @ M.T, mat, bone)
    def spike(s, at, h, mat, axis=1, tip=1, sides=7, rot=(0, 0, 0), bone="blade"): M = smooth.rot(rot); P, N = smooth.spike(V(*h), axis, tip, sides, .05); s.add(P @ M.T + V(*at), N @ M.T, mat, bone)
    def box(s, at, h, mat, b=.3, rot=(0, 0, 0), bone="blade"): M = smooth.rot(rot); P, N = smooth.bevel(V(*h), b); s.add(P @ M.T + V(*at), N @ M.T, mat, bone)
    def arc(s, c, r, a0, a1, size, mat, sec="round", n=12, bone="blade", up=(0, 0, 1), **k):
        """an arc in the plane of the blade; angles in degrees from +x"""
        g = np.linspace(a0, a1, n + 1); z = [size(i / n) if callable(size) else size for i in range(n + 1)]; return s.sweep([(c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)), c[2] if len(c) > 2 else 0) for a in g], z, mat, sec, bone=bone, **k)

    def skin(s, px=7, pages=(256, 256)):
        out = [(b, [q], q.P, q.N) for b, q in s.parts]; rest = {b: (np.eye(3), np.zeros(3)) for b, _ in s.parts}; world = [(np.eye(3), q.c, q.h * .8) for _, q in s.parts if q.k != "glow" and q.h.min() > .5]
        return smooth.skin(out, [], rest, world, zlib.crc32(s.id.encode()) % 9973, px, pages)


ARMS = {}
def arm(f): ARMS[f.__name__] = f; return f
def make(id): a = Arm(id); ARMS[id](a); return a


# ---- shared stuff
STEEL = Mat("metal", "slate", lift=.12); SILVER = Mat("metal", "snow", lift=.02); GOLDM = Mat("metal", "gold"); DARK = Mat("metal", "deep", lift=.1); LEATHER = Mat("cloth", "darkwood"); WOOD = Mat("bark", "bark"); BONEM = Mat("bone", "bone")
def crys(ramp, glow, gi=.8, **o): return Mat("crystal", ramp, glow, gi=gi, **o)
def lit(ramp, glow): return Mat("glow", ramp, glow)


@arm
def starfall(a):
    """a falling star forged into a greatsword: a white blade with a river of light down its middle, wings of gold"""
    white = Mat("metal", "snow", lift=.08); star = lit("cyan", "cyan")
    a.sword(2.6, 30, 2.1, .62, white, core=star, edge=Mat("metal", "ice", lift=.18), tip=.2, belly=.12, n=16)
    for s in (-1, 1): # two smaller blades that ride beside it
        a.sweep([(s * 1.6, 2.4, 0), (s * 2.9, 5, 0), (s * 3.3, 8.5, 0), (s * 2.7, 12.5, 0)], [(.5, .34), (.85, .36), (.7, .3), (.05, .05)], Mat("metal", "ice", lift=.1), "blade")
        a.sweep([(0, 1.8, 0), (s * 2.2, 2.2, 0), (s * 4.4, 3.5, 0), (s * 6.1, 6.1, 0), (s * 6.5, 8.8, 0)], [(1, .8), (.95, .7), (.8, .55), (.5, .4), (.05, .05)], GOLDM, "round", 8)
        a.sweep([(s * 1.8, 1.4, 0), (s * 3.6, .9, 0), (s * 5, 1.5, 0), (s * 5.9, 2.9, 0)], [(.5, .5), (.5, .4), (.35, .3), (.05, .05)], GOLDM, "round", 7)
        a.orb((s * 4.3, 3.5, 0), (.45, .45, .75), star, 2, 8, 4)
    a.gem((0, 3, 0), (1.35, 1.7, 1.15), crys("cyan", "cyan", 1), both=True); a.lathe([(1, 1.15), (1.5, 1.5), (2, 1.15)], GOLDM, 12)
    a.grip(-5.2, 1.1, .68, LEATHER); a.lathe([(-5.7, .7), (-5.4, 1.05), (-5, .7)], GOLDM, 12); a.orb((0, -6.7, 0), 1.05, crys("cyan", "cyan", 1), 2, 8, 5); a.lathe([(-7.9, .05), (-7.5, .5), (-7.2, .75)], GOLDM, 8)
    for t in range(3): y = 8 + t * 5.5; a.gem((0, y, 0), (.5, .9, .72), star, both=True, sides=4)


@arm
def cinder_cleaver(a):
    """black iron that never cooled"""
    iron = Mat("metal", "basalt", lift=.14); hot = lit("lava", "lava"); vein = Mat("magma", "basalt", "lava")
    a.sweep([(-.3, 3, 0), (.2, 7, 0), (.6, 12, 0), (1, 17, 0), (1.5, 21.5, 0), (2.4, 25.4, 0)], [(1.7, .8), (2.7, .95), (3.3, .95), (3.7, .85), (3.3, .7), (.3, .15)], vein, "edge", mats=[hot, None, None, None, None, None, hot])
    a.sweep([(-1.9, 3.4, 0), (-2.5, 8, 0), (-2.8, 13, 0), (-2.7, 18, 0), (-1.8, 22.4, 0)], [(.75, 1.1), (.85, 1.15), (.85, 1.1), (.75, .95), (.2, .3)], iron, "slab")
    for i, y in enumerate((8.5, 12.5, 16.5, 20)): a.spike((-3.9 + i * .1, y + .6, 0), (.9, 1.7, .55), iron, rot=(0, 0, -52))
    for y in (7, 11, 15, 19): a.orb((-2.5, y, 0), (.42, .42, 1.3), hot, 2, 8, 4)
    a.sweep([(-3.9, 1.7, 0), (-1.5, 2.3, 0), (1.5, 2.3, 0), (4.3, 1.2, 0), (5.3, -.4, 0)], [(.1, .1), (.95, 1.25), (1.05, 1.35), (.7, .8), (.05, .05)], iron, "round", 8); a.orb((0, 2.4, 0), (1.05, 1.05, 1.6), hot, 2, 10, 5)
    a.grip(-5.6, 1.5, .78, Mat("cloth", "ash")); a.lathe([(-6.1, .8), (-5.7, 1.2), (-5.2, .8)], iron, 10); a.spike((0, -7.3, 0), (.95, 1.5, .95), iron, tip=-1)
