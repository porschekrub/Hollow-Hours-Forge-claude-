"""Weapons as real solids, drawn along +y with the grip at the origin. smooth.py paints them."""
import math, zlib
import numpy as np
from core import Mat, R, GLOW
import smooth
V = lambda *a: np.array(a, float)
CHAMFER = [(1, -.74), (1, .74), (.74, 1), (-.74, 1), (-1, .74), (-1, -.74), (-.74, -1), (.74, -1)]  # a square with its edges planed off: the shape everything here is built on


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
        if sec == "round": ring = CHAMFER
        elif sec == "blade": ring = [(1, 0), (.42, 1), (.16, .72), (-.16, .72), (-.42, 1), (-1, 0), (-.42, -1), (-.16, -.72), (.16, -.72), (.42, -1)]
        elif sec == "edge": ring = [(1, 0), (.35, .85), (-.7, 1), (-1, .6), (-1, -.6), (-.7, -1), (.35, -.85)]
        else: ring = [(1, .7), (.8, 1), (-.8, 1), (-1, .7), (-1, -.7), (-.8, -1), (.8, -1), (1, -.7)]
        ring = np.array(ring); k = len(ring); flat = True if flat is None else flat; W = np.cross(T, up); W /= np.linalg.norm(W, axis=1, keepdims=True) + 1e-9; U = np.cross(T, W); X = np.stack([path + W * (ring[j, 0] * size[:, :1]) + U * (ring[j, 1] * size[:, 1:]) for j in range(k)], 1)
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

    def sword(s, y0, prof, t, mat, core=None, edge=None, sec="blade", bone="blade"):
        """a blade from straight cuts. prof: (height, half width[, sideways]) from the guard up; t: half thickness"""
        y1 = prof[-1][0]; path = [(q[2] if len(q) > 2 else 0, q[0], 0) for q in prof]; size = [(max(.04, q[1]), max(.04, t * (1 - .35 * (q[0] - y0) / (y1 - y0)) * (1 if q[1] > .3 else .1))) for q in prof]
        m = [edge or mat, None, core or mat, None, edge or mat, edge or mat, None, core or mat, None, edge or mat] if sec == "blade" else [edge or mat, None, None, None, None, None, edge or mat]; return s.sweep(path, size, mat, sec, mats=m, bone=bone)

    def post(s, prof, mat, at=(0, 0, 0), axis=1, bone="blade", turn=0, k=1):
        """a squared post with planed edges: (height, half width) from bottom to top. k: depth against width"""
        P, N = [], []; u, w = [(1, 2), (2, 0), (0, 1)][axis]; at = V(*at); c, d = math.cos(math.radians(turn)), math.sin(math.radians(turn)); R_ = [(x * c - y * d, x * d + y * c) for x, y in CHAMFER]
        def pt(h, r, j): q = np.zeros(3); q[axis] = h; q[u] = R_[j % 8][0] * r * (1 if u != 2 else k); q[w] = R_[j % 8][1] * r * (1 if w != 2 else k); return q + at
        for (h0, r0), (h1, r1) in zip(prof, prof[1:]):
            for j in range(8):
                q = [pt(h0, r0, j), pt(h0, r0, j + 1), pt(h1, r1, j + 1), pt(h1, r1, j)]; n = np.cross(q[2] - q[0], q[3] - q[1]); l = np.linalg.norm(n)
                if l < 1e-9: continue
                n /= l; m = at.copy(); m[axis] += (h0 + h1) / 2; n = n if n @ (np.mean(q, 0) - m) >= 0 else -n; P.append(q); N.append([n] * 4)
        for (h, r), sg in ((prof[0], -1), (prof[-1], 1)):
            if r > .1:
                n = np.zeros(3); n[axis] = sg; m = at.copy(); m[axis] += h
                for j in range(0, 8, 2): P.append([m, pt(h, r, j), pt(h, r, j + 1), pt(h, r, j + 2)]); N.append([n] * 4)
        P, N = smooth.orient(np.array(P), np.array(N)); return s.add(P, N, mat, bone)

    def grip(s, y0, y1, r, mat, band=None, n=4):
        """a squared handle with straps around it"""
        s.post([(y0, r), (y1, r)], mat)
        for i in range(n): y = y0 + (y1 - y0) * (i + .5) / n; s.post([(y - .42, r * 1.05), (y - .25, r * 1.24), (y + .25, r * 1.24), (y + .42, r * 1.05)], band or mat.but(lift=.12))
    def block(s, at, h, mat, b=.3, rot=(0, 0, 0), bone="blade"): h = V(*h) if not np.isscalar(h) else V(h, h, h); M = smooth.rot(rot); P, N = smooth.bevel(h, h.min() * b); return s.add(P @ M.T + V(*at), N @ M.T, mat, bone)
    def gem(s, at, h, mat, axis=1, tip=1, sides=6, rot=(0, 0, 0), both=False, bone="blade"):
        M = smooth.rot(rot); h = V(*h); P, N = smooth.gem(h, axis, tip, sides); s.add(P @ M.T + V(*at), N @ M.T, mat, bone)
        if both: P, N = smooth.gem(h * .6, axis, -tip, sides); s.add(P @ M.T + V(*at) - M[:, axis] * tip * h[axis] * .9, N @ M.T, mat, bone)
    def spike(s, at, h, mat, axis=1, tip=1, sides=7, rot=(0, 0, 0), bone="blade"): M = smooth.rot(rot); P, N = smooth.spike(V(*h), axis, tip, sides, .05); s.add(P @ M.T + V(*at), N @ M.T, mat, bone)
    def arc(s, c, r, a0, a1, size, mat, sec="round", n=12, bone="blade", up=(0, 0, 1), **k):
        """an arc in the plane of the blade; angles in degrees from +x"""
        g = np.linspace(a0, a1, n + 1); z = [size(i / n) if callable(size) else size for i in range(n + 1)]; return s.sweep([(c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)), c[2] if len(c) > 2 else 0) for a in g], z, mat, sec, bone=bone, **k)

    def skin(s, px=7, pages=(256, 256)):
        out = [(b, [q], q.P, q.N) for b, q in s.parts]; rest = {b: (np.eye(3), np.zeros(3)) for b, _ in s.parts}; world = [(np.eye(3), q.c, q.h * .8) for _, q in s.parts if q.k != "glow" and q.h.min() > .5]
        return smooth.skin(out, rest, world, zlib.crc32(s.id.encode()) % 9973, px, pages)


ARMS = {}
def arm(f): ARMS[f.__name__] = f; return f
def make(id): a = Arm(id); ARMS[id](a); return a


# ---- shared stuff
STEEL = Mat("metal", "slate", lift=.12); SILVER = Mat("metal", "snow", lift=.02); GOLDM = Mat("metal", "gold"); DARK = Mat("metal", "deep", lift=.1); LEATHER = Mat("cloth", "darkwood"); WOOD = Mat("bark", "bark"); BONEM = Mat("bone", "bone")
def crys(ramp, glow, gi=.8, **o): return Mat("crystal", ramp, glow, gi=gi, **o)
def lit(ramp, glow): return Mat("glow", ramp, glow)


@arm
def starfall(a):
    """a falling star forged into a greatsword: a white blade with a channel of light, squared wings of gold"""
    white = Mat("metal", "snow", lift=.2); ice = Mat("metal", "ice", lift=.24); star = lit("cyan", "cyan"); gem = crys("cyan", "cyan", 1)
    a.sword(3, [(3, 2.3), (6, 2.3), (7.2, 1.85), (23, 1.85), (24.4, 2.35), (26, 2.35), (31, .04)], .78, white, core=star, edge=ice)
    for s in (-1, 1): # the wings: three straight cuts each
        a.sweep([(0, 2.2, 0), (s * 3.4, 2.2, 0), (s * 5.6, 4, 0), (s * 5.9, 7.2, 0)], [(1.05, 1.05), (.95, .95), (.8, .75), (.3, .4)], GOLDM); a.sweep([(s * 2, 1.5, 0), (s * 4, .6, 0), (s * 5.2, -.9, 0)], [(.6, .6), (.55, .5), (.2, .25)], GOLDM)
        a.block((s * 3.6, 2.5, 0), (.62, .62, 1.12), star, .35, (0, 0, 45))
        a.sweep([(s * 2.9, 4, 0), (s * 3.3, 7.4, 0), (s * 3, 10.4, 0)], [(.5, .5), (.62, .45), (.06, .06)], ice, "blade")
    a.block((0, 2.5, 0), (1.5, 1.5, 1.45), GOLDM, .3, (0, 0, 45)); a.block((0, 2.5, 0), (.95, .95, 1.75), gem, .4, (0, 0, 45))
    a.grip(-5.4, 1.2, .72, LEATHER, GOLDM.but(lift=-.05), 4); a.post([(-6.2, .8), (-5.9, 1.05), (-5.5, 1.05), (-5.2, .8)], GOLDM); a.block((0, -7.3, 0), (1.05, 1.15, 1.05), gem, .42)


@arm
def geode_staff(a):
    """a broken stone with the night inside"""
    rock = Mat("stone", "slate", lift=.06, cell=2.6); cr = crys("purple", "violet", 1); iron = Mat("metal", "deep", lift=.14)
    a.sweep([(0, -13, 0), (.25, -6, 0), (-.2, 2, 0), (.15, 9, 0), (0, 14, 0)], [.72, .78, .74, .8, .95], Mat("bark", "darkwood", lift=.12)); a.post([(-14.4, .35), (-13.6, .95), (-12, .95), (-11.6, .75)], iron)
    for y in (-3.4, 3.2): a.post([(y, .95), (y + .3, 1.15), (y + 1.5, 1.15), (y + 1.8, .95)], GOLDM)
    a.post([(12.4, 1), (13, 1.5), (14.2, 1.5), (14.8, 1.1)], iron)
    for i, (x, z) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))): # four fingers of stone hold it
        a.sweep([(x * 1, 14, z * 1), (x * 3.2, 15.4, z * 3.2), (x * 3.7, 18.4, z * 3.7), (x * 2.6, 21.4 + i % 2, z * 2.6)], [(.85, .85), (.95, .95), (.8, .8), (.25, .25)], rock, up=(0, 0, 1) if x else (1, 0, 0))
    a.gem((0, 19.4, 0), (1.9, 5, 1.9), cr, both=True, rot=(0, 22, 0))
    for k, (x, z, t, h) in enumerate(((1.5, .6, -24, 2.9), (-1.4, .8, 26, 2.5), (.3, -1.6, 0, 2.7))): a.gem((x, 18 + h * .3, z), (.95, h, .95), cr.but(lift=.1), rot=(0 if k < 2 else -24, 0, t))
    for x, y, z, r in ((4.9, 21.6, 0, 20), (-4.7, 19.2, 1.2, 50), (.8, 25.4, -1.6, 35)): a.block((x, y, z), .62, lit("purple", "pink"), .35, (r, r, 0))


@arm
def grovebreaker(a):
    """a root that grew around a boulder, and was swung"""
    wood = Mat("bark", "bark", lift=.08); stone = Mat("stone", "stone", lift=.02, top=Mat("leaf", "moss", lift=.1), topd=1.2, cell=3.4); vine = Mat("leaf", "leaf", lift=.06); glow = lit("green", "lime")
    a.sweep([(0, -9, 0), (.35, -3, 0), (-.25, 5, 0), (0, 13, 0), (0, 21.6, 0)], [.85, .8, .88, 1, 1], wood); a.grip(-7.4, -1.4, .98, LEATHER, n=3); a.block((0, -9.6, 0), (1.25, 1.1, 1.25), stone, .35)
    a.post([(-7.2, 3.1), (-6.4, 3.7), (-2.6, 3.7), (-2, 3.2), (2, 3.2), (2.6, 3.7), (6.4, 3.7), (7.2, 3.1)], stone, (0, 16.4, 0), axis=0)
    for x in (-3.9, 3.9): a.post([(x - .55, 3.95), (x + .55, 3.95)], wood, (0, 16.4, 0), axis=0)
    a.post([(19.6, 1.3), (20.4, 1.7), (21.6, 1.7), (22.2, 1.2)], wood)
    for z in (-1, 1): a.block((0, 16.4, z * 3.2), (1.25, 1.25, .5), glow, .4, (0, 0, 45)); a.sweep([(-1.9, 13.4, z * 3.35), (-.9, 14.6, z * 3.6), (1.1, 18.2, z * 3.6), (2, 19.6, z * 3.35)], [(.3, .3)] * 4, vine)
    for s in (-1, 1): a.block((s * 7.2, 16.4, 0), (.5, 2.1, 2.1), Mat("metal", "moss", lift=.1), .5)
    for x, y, z, r in ((-5.2, 20.6, .8, 20), (4.6, 20.7, -1, -24), (5.8, 20.3, 1.6, 40)): a.sweep([(x, y - .8, z), (x + .3, y + 1, z), (x + 1, y + 2, z)], [(.25, .2), (.65, .16), (.06, .05)], vine, "slab")
