"""The smooth look: turns a creature described with boxes (core.py) into rounded, lit meshes.
Soft parts (fur, hide, bark, cloth, scales) of one moving bone melt into a single skin; hard parts (metal, bone, crystal, light) become bevelled, tapered or cut solids.
Colours are computed in space, so there are no seams and no visible squares, and the shade between parts is baked in.
Positions stay in the space of the boxes, so every animation works on both looks."""
import json, math, zlib
import numpy as np

SOFT = dict(fur=(.95, .42, .5), hide=(.85, .34, .3), flesh=(.9, .4, .3), leaf=(.95, .3, 1.3), bark=(.55, .1, .7), cloth=(.5, .08, .3), scale=(.75, .25, .25), chitin=(.7, .22, .12), mush=(.95, .4, .2), stone=(.38, .05, .6), magma=(.42, .08, .6), sand=(.6, .15, .5))  # how round, how much of an ellipsoid, how rough
F32 = np.float32


def n3(p, seed=0):
    """smooth 3D noise, 0..1"""
    i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f); out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                h = (i[:, 0] + a) * 374761393 + (i[:, 1] + b) * 668265263 + (i[:, 2] + c) * 1274126177 + seed * 974634557
                h = (h ^ (h >> 13)) * 1103515245 & 0xffffffff; h = ((h ^ (h >> 16)) & 0xffff) / 65535.0
                out = out + h * (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2])
    return out


def cells(p, seed=0):
    """cracked ground: distance to the nearest border between random stones, and a number for the stone"""
    i = np.floor(p).astype(np.int64); best = np.full((len(p), 2), 9.); who = np.zeros(len(p))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                q = i + [a, b, c]; h = q[:, 0] * 374761393 + q[:, 1] * 668265263 + q[:, 2] * 1274126177 + seed * 974634557; r = []
                for k in range(3): h = (h ^ (h >> 13)) * 1103515245 + 12345 & 0xffffffff; h ^= h >> 16; r.append((h & 0xffff) / 65535.)
                d = np.linalg.norm(q + np.stack(r, 1) - p, axis=1); near = d < best[:, 0]; best[:, 1] = np.where(near, best[:, 0], np.minimum(best[:, 1], d)); best[:, 0] = np.where(near, d, best[:, 0]); who = np.where(near, r[0], who)
    return best[:, 1] - best[:, 0], who


def rot(r):
    x, y, z = (math.radians(-r[0]), math.radians(r[1]), math.radians(-r[2])); cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])


class Prim:
    def __init__(s, c, M, t):
        s.h = np.array([c["w"], c["h"], c["d"]]) / 2 + c["inf"]; s.c = M @ (np.array([c["x"] + c["w"] / 2, c["y"] + c["h"] / 2, c["z"] + c["d"] / 2])) + t; s.M = M; s.mat = c["mat"]; s.k = c["mat"].kind; s.v = float(np.prod(s.h)) * 8; s.raw = c; s.tip = None
    def moved(s, M, t): o = object.__new__(Prim); o.__dict__ = dict(s.__dict__); o.c = M @ s.c + t; o.M = M @ s.M; return o
    def loc(s, p): return (p - s.c) @ s.M
    def d(s, p, grow=0):
        """distance to its rounded body"""
        q = s.loc(p); r, e, _ = SOFT.get(s.k, (.3, 0, 0)); h = s.h * (1 + .1 * r) + grow
        if s.tip is not None: ax, w, amt = s.tip; t = np.clip(q[:, ax] * w / h[ax], -1, 1); k = 1.08 - amt * (t + 1) / 2; o = [i for i in range(3) if i != ax]; q = q.copy(); q[:, o] = q[:, o] / k[:, None]
        m = float(h.min()); rr = m * r
        a = np.abs(q) - (h - rr); box = np.linalg.norm(np.maximum(a, 0), axis=1) + np.minimum(a.max(1), 0) - rr
        if e and m > 1:
            g = h * 1.16; k0 = np.linalg.norm(q / g, axis=1); k1 = np.linalg.norm(q / (g * g), axis=1) + 1e-6; box = box * (1 - e) + (k0 * (k0 - 1) / k1) * e
        return box


def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25


def field(ps, p, rough=True):
    d = None
    for q in ps:
        k = min(4.5, max(.5, float(q.h.min()) * (.75 if q.k in ("fur", "hide", "flesh", "leaf", "mush") else .35))); e = q.d(p); d = e if d is None else smin(d, e, k)
    if rough and ps:
        a = max(SOFT.get(q.k, (0, 0, 0))[2] for q in ps); big = max(float(q.h.min()) for q in ps); a = min(a, big * .22)
        if a > .1: d = d + (n3(p / (3.4 if a > 1 else 2.6), 3) - .5) * 2 * a * .8
    return d


def nets(f, lo, hi, vx):
    """naive surface nets: one vertex per crossed cell, one quad per crossed edge. Returns vertices and quads, clockwise seen from outside"""
    n = np.maximum(3, np.ceil((hi - lo) / vx).astype(int) + 1); ax = [lo[i] + np.arange(n[i]) * vx for i in range(3)]; X = np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3); D = np.concatenate([f(X[i:i + 200000]) for i in range(0, len(X), 200000)]).reshape(n); S = D < 0
    m = n - 1; corner = np.zeros(tuple(m) + (8,)); off = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]
    for i, (a, b, c) in enumerate(off): corner[..., i] = D[a:n[0] - 1 + a, b:n[1] - 1 + b, c:n[2] - 1 + c]
    neg = corner < 0; act = neg.any(-1) & ~neg.all(-1); idx = -np.ones(m, int); idx[act] = np.arange(act.sum()); C = corner[act]; pos = np.zeros((len(C), 3)); cnt = np.zeros(len(C)); O = np.array(off, float)
    for i in range(8):
        for j in range(i + 1, 8):
            if np.abs(O[i] - O[j]).sum() != 1: continue
            a, b = C[:, i], C[:, j]; x = (a < 0) != (b < 0); t = np.where(x, a / np.where(x, a - b, 1), 0); pos += x[:, None] * (O[i] + t[:, None] * (O[j] - O[i])); cnt += x
    V = (np.argwhere(act) + pos / cnt[:, None]) * vx + lo; Q = []
    for axis in range(3):
        u, w = [(1, 2), (2, 0), (0, 1)][axis]; s = [slice(None)] * 3; s[axis] = slice(0, n[axis] - 1); e = [slice(None)] * 3; e[axis] = slice(1, n[axis]); A, B = S[tuple(s)], S[tuple(e)]; ch = np.argwhere(A != B)
        ch = ch[(ch[:, u] > 0) & (ch[:, w] > 0) & (ch[:, u] < m[u]) & (ch[:, w] < m[w])]
        if not len(ch): continue
        fl = A[tuple(ch.T)]; cells = []
        for du, dw in ((-1, -1), (0, -1), (0, 0), (-1, 0)): q = ch.copy(); q[:, u] += du; q[:, w] += dw; cells.append(idx[tuple(q.T)])
        q = np.stack(cells, 1); q[fl] = q[fl][:, ::-1]; Q.append(q) # solid on the low side: it faces the high side
    return V, np.concatenate(Q) if Q else np.zeros((0, 4), int)


def grad(f, p, e=.25):
    g = np.stack([f(p + np.array(d) * e) - f(p - np.array(d) * e) for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], 1); return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9)


# ---- solids for the hard parts. Each returns corner arrays per quad: P (n,4,3), N (n,4,3), in the box's own space
def orient(P, N):
    fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); deg = np.linalg.norm(fn, axis=1) < 1e-9; fn[deg] = np.cross(P[deg, 2] - P[deg, 0], P[deg, 3] - P[deg, 0]); flip = (fn * N.mean(1)).sum(1) > 0
    P[flip] = P[flip][:, ::-1]; N[flip] = N[flip][:, ::-1]; return P, N


def bevel(h, b):
    """a box with cut edges; the faces keep their own normals and the cuts blend between them"""
    h = np.asarray(h, float); b = min(b, float(h.min()) * .8); V, F = {}, []
    def v(sx, sy, sz, ax): s = np.array([sx, sy, sz], float); p = s * (h - b); p[ax] = s[ax] * h[ax]; n = np.zeros(3); n[ax] = s[ax]; return p, n
    def quad(l): P = [x[0] for x in l]; N = [x[1] for x in l]; F.append((P + [P[0]] * (4 - len(P)), N + [N[0]] * (4 - len(N))))
    for ax in range(3):
        u, w = [i for i in range(3) if i != ax]
        for s in (-1, 1):
            l = []
            for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1)): q = [0, 0, 0]; q[ax] = s; q[u] = a; q[w] = c; l.append(v(*q, ax))
            quad(l)
        for a in (-1, 1):
            for c in (-1, 1):
                def g(t, which): q = [0, 0, 0]; q[ax] = t; q[u] = a; q[w] = c; return v(*q, which)
                quad([g(-1, u), g(1, u), g(1, w), g(-1, w)])
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1): quad([v(sx, sy, sz, 0), v(sx, sy, sz, 1), v(sx, sy, sz, 2)])
    return orient(np.array([f[0] for f in F]), np.array([f[1] for f in F]))


def sup(h, e, nu, nv):
    """a superellipsoid: 2 is an egg, 5 a pebble-edged box"""
    sg = lambda x, k: np.sign(x) * np.abs(x) ** k; U = np.linspace(0, 2 * math.pi, nu + 1); W = np.linspace(-math.pi / 2, math.pi / 2, nv + 1); k = 2 / e
    def at(u, w): p = np.array([sg(math.cos(w), k) * sg(math.cos(u), k), sg(math.sin(w), k), sg(math.cos(w), k) * sg(math.sin(u), k)]); n = np.sign(p) * np.abs(p) ** (e - 1) / h; return p * h, n / (np.linalg.norm(n) + 1e-9)
    P, N = [], []
    for i in range(nu):
        for j in range(nv): c = [at(U[i], W[j]), at(U[i + 1], W[j]), at(U[i + 1], W[j + 1]), at(U[i], W[j + 1])]; P.append([x[0] for x in c]); N.append([x[1] for x in c])
    return orient(np.array(P), np.array(N))


def spike(h, ax, tip, sides=7, end=.1, rings=(0, .35, .7, 1), flat=False, bulge=.0):
    """a horn, tooth or shard along one axis, pointing to +1 or -1"""
    u, w = [i for i in range(3) if i != ax]; P, N = [], []
    def at(a, t): s = (1 - t) * 1.06 + t * end + math.sin(t * math.pi) * bulge; p = np.zeros(3); p[ax] = tip * h[ax] * (2 * t - 1); p[u] = math.cos(a) * h[u] * 1.1 * s; p[w] = math.sin(a) * h[w] * 1.1 * s; n = np.zeros(3); n[u] = math.cos(a) / h[u]; n[w] = math.sin(a) / h[w]; n /= np.linalg.norm(n); n[ax] = tip * .35; return p, n / np.linalg.norm(n)
    for i in range(sides):
        a, b = 2 * math.pi * i / sides, 2 * math.pi * (i + 1) / sides
        for t0, t1 in zip(rings, rings[1:]):
            c = [at(a, t0), at(b, t0), at(b, t1), at(a, t1)]; P.append([x[0] for x in c]); n = [x[1] for x in c]; N.append([np.mean(n, 0) / np.linalg.norm(np.mean(n, 0))] * 4 if flat else n)
        for t, sgn in ((0, -tip), (1, tip)):
            if t and end < .2: continue
            n = np.zeros(3); n[ax] = sgn; c0 = np.zeros(3); c0[ax] = tip * h[ax] * (2 * t - 1); P.append([c0, at(a, t)[0], at(b, t)[0], c0]); N.append([n] * 4)
    return orient(np.array(P), np.array(N))


def gem(h, ax, tip, sides=6):
    """a crystal: straight sides, a cut point, flat faces"""
    return spike(h, ax, tip, sides, .04, (0, .62, 1), True, .28)


# ---- colour in space
LIFT = lambda n: np.where(n[:, 1] > 0, n[:, 1] * .15, n[:, 1] * .22) - n[:, 2] * .035
def shade(mat, p, q, h, n, seed):
    """-> ramp position 0..1, glow 0..1 or None. p in the model, q in the part, h its half size"""
    k, o = mat.kind, mat.o; v = .5 + LIFT(n) + mat.lift; g = None; a, b = n3(p / 2.6, seed), n3(p / 1.05, seed + 1); ny = np.clip(.5 - q[:, 1] / (2 * h[1]), 0, 1)
    if k == "fur": s = n3(p * np.array([1.9, .42, 1.9]), seed + 2); v += (s - .5) * .42 + (a - .5) * .25 + (b - .5) * .1
    elif k in ("hide", "flesh", "mush"): v += (a - .5) * .38 + (b - .5) * .13; sp = n3(p / 1.7, seed + 3); v -= np.clip((sp - .72) * 5, 0, 1) * .13
    elif k == "scale":
        s = o.get("s", 4) / 2 * 1.15; r = np.floor(p[:, 1] / (s * .8)); t = np.arctan2(p[:, 0], p[:, 2]) * 0 + p[:, 0] * .72 + p[:, 2] * .72 * np.sign(p[:, 0] + 1e-6); fx = ((t / s + r % 2 * .5) % 1) - .5; fy = (p[:, 1] / (s * .8)) % 1; e = np.hypot(fx * 1.5, fy - .95); v += (a - .5) * .22 + np.clip(.62 - e, -.3, .4) * .42 - np.exp(-((e - .84) / .09) ** 2) * .2
    elif k == "bark": g1 = np.sin((p[:, 0] + p[:, 2] * .8 + n3(p * np.array([.3, .12, .3]), seed + 4) * 7) * 2.1); v += np.where(g1 < 0, g1 * .2, g1 * .1) + (a - .5) * .25 + (b - .5) * .12
    elif k == "leaf": v += (a - .5) * .5 + (b - .5) * .36
    elif k in ("stone", "magma", "sand"):
        c, w_ = cells(p / o.get("cell", 3.6) + (b[:, None] - .5) * .35, seed + 5); v += (a - .5) * .26 + (b - .5) * .14 + (w_ - .5) * .16
        if k == "magma": g = np.clip(1.25 - c / .11, 0, 1) * np.clip(a * 1.9 - .1, 0, 1); v += np.clip(.3 - c, 0, .3) * .5
        else: v -= np.clip(1 - c / .07, 0, 1) * (.2 if k == "stone" else 0)
    elif k in ("crystal", "ice"):
        v += n[:, 0] * .2 + n[:, 2] * .12 + (a - .5) * .12 + (.5 - ny) * .22
        if mat.glow is not None: g = np.clip(.2 + (v - .5) * .9, 0, .85) * o.get("gi", .8)
    elif k == "metal": v += np.exp(-((ny - .24) / .14) ** 2) * .26 - np.clip(ny - .72, 0, 1) * .5 + (a - .5) * .1 + np.maximum(0, n[:, 1] * .5 - n[:, 2] * .5) ** 3 * .25 + np.exp(-((((p[:, 0] * .8 + p[:, 1] * .55 + n[:, 0] * 2.2) / 6.5) % 1 - .5) / .09) ** 2) * .2 * np.abs(n[:, 2]) ** .5
    elif k == "bone": v += .13 + (a - .5) * .22 - np.clip((b - .78) * 4, 0, 1) * .16
    elif k == "cloth": v += np.sin((p[:, 0] + p[:, 2]) * 1.15 + a * 5) * .12 + (b - .5) * .08
    elif k == "chitin": t = (p[:, 1] / (o.get("band", 5) / 2)) % 1; v += np.exp(-((t - .8) / .14) ** 2) * .2 - np.exp(-((t - .02) / .07) ** 2) * .22 + (a - .5) * .15
    elif k == "glow": r = np.linalg.norm(q / h, axis=1); v += .46 - r * .16; g = np.clip(1.25 - r * .4, .5, 1)
    elif k == "flat": v += (b - .5) * .08
    if k != "glow": v += (.5 - ny) * .2
    return v, g


def ramp(mat, v):
    R = np.array(mat.ramp, float); x = np.clip(v, 0, .999) * 5.6 - .1; x = np.clip(x, 0, 4.999); i = np.floor(x).astype(int); f = x - i; f = np.clip((f - .5) * 1.25 + .5, 0, 1); return R[i] * (1 - f)[:, None] + R[i + 1] * f[:, None] # a painter's steps, softened


def sculpt(m, polys=900, px=3.6, pages=(256, 512)):
    """m: core.M. Returns (per bone: list of quads), texture"""
    used = json.dumps([m.roles, m.clips]); seed = zlib.crc32(m.id.encode()) % 9973; home, tf = {}, {}
    for n in m.order: # the nameless bones that only tilt a box go into the bone that carries them
        b = m.bones[n]; stat = b["p"] and n[0] == "d" and n[1:].isdigit() and f'"{n}"' not in used and f'"{n}.' not in used
        if stat: M = rot(b["rot"]); pv = np.array(b["piv"], float); pm, pt = tf[b["p"]]; home[n] = home[b["p"]]; tf[n] = (pm @ M, pm @ (pv - M @ pv) + pt)
        else: home[n] = n; tf[n] = (np.eye(3), np.zeros(3))
    groups, planes = {}, []
    for c in m.cubes:
        M, t = tf[c["bone"]]
        if c["mat"].kind == "plane": planes.append((home[c["bone"]], c, M, t)); continue
        groups.setdefault(home[c["bone"]], []).append(Prim(c, M, t))
    # where every part stands at rest, for the shade that falls between them
    rest = {}
    for n in m.order:
        b = m.bones[n]; M = rot(b["rot"]); pv = np.array(b["piv"], float); pm, pt = rest[b["p"]] if b["p"] else (np.eye(3), np.zeros(3)); rest[n] = (pm @ M, pm @ (pv - M @ pv) + pt)
    world = [(rest[g][0] @ q.M, rest[g][0] @ q.c + rest[g][1], q.h) for g, l in groups.items() for q in l if q.k != "glow"]
    area = sum(2 * (q.h[0] * q.h[1] + q.h[1] * q.h[2] + q.h[0] * q.h[2]) * 4 * .62 for l in groups.values() for q in l if q.k in SOFT); hard = sum(len([q for q in l if q.k not in SOFT]) for l in groups.values()); vx = max(.9, math.sqrt(area / max(250, polys - hard * 20))); out = []
    for g, l in groups.items():
        last = not any(home[k] == k and k != g and m.bones[k]["p"] and home[m.bones[k]["p"]] == g for k in m.order); up = m.bones[g]["p"]
        if last and up and len([q for q in l if q.k in SOFT]) == 1: # an ear, the end of a tail
            q = [q for q in l if q.k in SOFT][0]; ax = int(np.argmax(q.h)); o = sorted(q.h); pv = np.array(m.bones[g]["piv"], float)
            if o[2] > o[1] * 1.45 and ("ear" in g or "tail" in g or "horn" in g or "tend" in g or o[1] < 1.3): q.tip = (ax, 1 if (q.c - pv) @ q.M[:, ax] >= 0 else -1, .8 if "ear" in g or "horn" in g else .6)
        soft = [q for q in l if q.k in SOFT and q.h.min() * 2 > vx * 1.05]; rest_ = [q for q in l if q not in soft]
        if soft:
            kin = [] # the parts next door, seen from here: the skin runs on to them, so a joint shows no step
            for n in m.order:
                if home[n] != n or n == g or n not in groups: continue
                up = m.bones[n]["p"]; up = home[up] if up else None; mine = m.bones[g]["p"]; mine = home[mine] if mine else None
                if up != g and mine != n: continue
                Mr = rest[g][0].T @ rest[n][0]; tr = rest[g][0].T @ (rest[n][1] - rest[g][1]); kin += [q.moved(Mr, tr) for q in groups[n] if q.k in SOFT and q.h.min() * 2 > vx * 1.05]
            small = min(float(q.h.min()) for q in soft); reach = min(2.2, max(.4, small * .5)); kin = [q for q in kin if min(np.linalg.norm(np.maximum(np.abs(q.loc(o.c[None])[0]) - q.h - o.h.max(), 0)) for o in soft) < 1]
            def f(p):
                own = field(soft, p)
                if not kin: return own
                d = smin(own, field(kin, p) + .25, min(4., small * 1.1)); return -smin(-(d + .1 * np.clip(own, 0, 9)), -(own - reach), .8)
            ext = [np.abs(q.M) @ (q.h * 1.3) + 1.6 for q in soft]; lo = np.min([q.c - e for q, e in zip(soft, ext)], 0) - vx; hi = np.max([q.c + e for q, e in zip(soft, ext)], 0) + vx; V, Q = nets(f, lo, hi, vx)
            for _ in range(2): d = f(V); V = V - grad(f, V) * np.clip(d, -vx, vx)[:, None] * .8
            N = grad(f, V, .7); out.append((g, soft, V[Q], N[Q]))
        cen = np.average([q.c for q in l], 0, [q.v for q in l]); leafy = not any(m.bones[k]["p"] == g and home[k] == k for k in m.order)
        for q in rest_:
            h = q.h; o = np.argsort(h); ax = int(o[2]); long_ = h[o[2]] / max(.1, h[o[1]]); w = q.M[:, ax]; tip = 1 if (q.c + w * h[ax] - cen) @ (q.c + w * h[ax] - cen) >= (q.c - w * h[ax] - cen) @ (q.c - w * h[ax] - cen) else -1; small = h.max() < 2.6
            if soft and h.max() < 3.6 and (q.k in ("glow", "flat", "flesh") or (small and long_ < 1.5)): # eyes, noses and buttons sit in the skin instead of in front of it
                d = float(f(q.c[None])[0])
                if d > -h.min(): q.c = q.c - grad(f, q.c[None], .5)[0] * np.clip(d + h.min() * .3, 0, 2.5)
            if "ear" in g and q.k not in ("glow", "flat") and long_ > 1.2: P, N = spike(h, ax, tip, 8, .12, (0, .3, .65, 1), bulge=.12)
            elif q.k == "bone" and long_ > 1.45 and h[o[0]] > .25: P, N = spike(h, ax, tip, 5 if small else 7, .1 if leafy or h[ax] < 6 else .72, (0, .5, 1) if small else (0, .35, .7, 1))
            elif q.k in ("crystal", "ice") and long_ > 1.25: P, N = gem(h, ax, tip)
            elif q.k in ("crystal", "ice"): P, N = bevel(h, h.min() * .5)
            elif q.k == "glow" and h[o[0]] > .45 and long_ < 3: P, N = sup(h * 1.06, 3, 10, 5) if not small else sup(h * 1.05, 2.3, 8, 4)
            elif (q.k in SOFT or (q.k == "flat" and small)) and h[o[0]] > .3: P, N = sup(h * 1.05, 2.6, 8, 4)
            else: P, N = bevel(h, min(1.1, h.min() * .5))
            out.append((g, [q], P @ q.M.T + q.c, N @ q.M.T))
    res, img = skin(out, planes, rest, world, seed, px, pages); return res, home, img


def skin(out, planes, rest, world, seed, px, pages):
    """the texture: every quad gets its own little page, big enough for its size, painted from its place in space"""
    cells = []
    for gi, (g, pr, P, N) in enumerate(out):
        a = np.maximum(np.linalg.norm(P[:, 1] - P[:, 0], axis=1), np.linalg.norm(P[:, 2] - P[:, 3], axis=1)); b = np.maximum(np.linalg.norm(P[:, 3] - P[:, 0], axis=1), np.linalg.norm(P[:, 2] - P[:, 1], axis=1))
        for i in range(len(P)): cells.append([gi, i, max(2, math.ceil(a[i] * px)), max(2, math.ceil(b[i] * px))])
    sheets = []
    for g, c, M, t in planes: W, H, Dp = c["w"], c["h"], c["d"]; u, v = (W, Dp) if H == 0 else (W, H) if Dp == 0 else (Dp, H); sheets.append([max(4, math.ceil(u * 4)), max(4, math.ceil(v * 4))])
    def pack(s):
        items = sorted([(min(64, max(2, math.ceil(c[3] * s))), min(64, max(2, math.ceil(c[2] * s))), 0, i) for i, c in enumerate(cells)] + [(max(4, math.ceil(c[1] * s)), max(4, math.ceil(c[0] * s)), 1, i) for i, c in enumerate(sheets)], key=lambda x: (-x[0], -x[1])); tot = sum(a * b for a, b, *_ in items); TW = 64
        while TW * TW < tot * 1.04 or TW < max(i[1] for i in items): TW *= 2
        x = y = sh = 0; at = {}
        for hh, ww, kind, i in items:
            if x + ww > TW: x, y, sh = 0, y + sh, 0
            at[kind, i] = (x, y, ww, hh); x += ww; sh = max(sh, hh)
        TH = 32
        while TH < y + sh: TH *= 2
        return TW, TH, at
    s = 1.0
    while True:
        TW, TH, at = pack(s)
        if TW * TH <= pages[0] * pages[1] or s < .35: break
        s *= .92
    img = np.zeros((TH, TW, 4), np.uint8); bones = {}
    for gi, (g, pr, P, N) in enumerate(out):
        mine = [(k, c) for k, c in enumerate(cells) if c[0] == gi]; TP, TN, X, Y, uv = [], [], [], [], []
        for k, c in mine:
            x, y, w, h = at[0, k]; i = c[1]; a = (np.arange(w) + .5) / w; b = (np.arange(h) + .5) / h; A, B = np.meshgrid(a, b); A, B = A.reshape(-1, 1), B.reshape(-1, 1); bl = lambda q: q[0] * (1 - A) * (1 - B) + q[1] * A * (1 - B) + q[2] * A * B + q[3] * (1 - A) * B
            TP.append(bl(P[i])); TN.append(bl(N[i])); xx, yy = np.meshgrid(np.arange(x, x + w), np.arange(y, y + h)); X.append(xx.ravel()); Y.append(yy.ravel()); e = .06; uv.append([[x + e, y + e], [x + w - e, y + e], [x + w - e, y + h - e], [x + e, y + h - e]])
        p = np.concatenate(TP); n = np.concatenate(TN); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; X = np.concatenate(X); Y = np.concatenate(Y)
        D = np.stack([q.d(p) for q in pr], 1) if len(pr) > 1 else np.zeros((len(p), 1)); D = D + (n3(p / 1.6, seed + 8)[:, None] - .5) * .5; near = D.argmin(1); col = np.zeros((len(p), 3)); glow = np.zeros((len(p), 3)); gs = np.zeros(len(p)); wt = np.exp(-np.clip(D - D.min(1, keepdims=True), 0, 9) / .28); wt /= wt.sum(1, keepdims=True); Rg, tg = rest[g]; pw = p @ Rg.T + tg; nw = n @ Rg.T
        for j, q in enumerate(pr):
            use = wt[:, j] > .03
            if not use.any(): continue
            a, b, c_ = p[use], n[use], q.loc(p[use]); mt = q.mat; v, gl = shade(mt, a, c_, q.h, nw[use], seed + 11); cc = ramp(mt, v); ga = np.zeros(len(a)) if gl is None or mt.glow is None else gl; gc = np.zeros((len(a), 3)) if mt.glow is None else np.array(mt.glow, float)[None] * ga[:, None]
            if mt.kind == "magma" and mt.glow is not None: cc = cc * (1 - ga)[:, None] + np.array(mt.glow, float)[None] * ga[:, None]
            if mt.top is not None:
                top = np.clip((nw[use][:, 1] - .12) * 2.4 + (c_[:, 1] - q.h[1] + mt.topd * (.9 + n3(a / 1.5, seed + 9) * 1.3)) * .9 + (n3(a / 1.1, seed + 10) - .5) * .8, 0, 1); v2, g2 = shade(mt.top, a, c_, q.h, nw[use], seed + 12); c2 = ramp(mt.top, v2); cc = cc * (1 - top)[:, None] * (1 - (np.exp(-((top - .2) / .16) ** 2) * .22))[:, None] + c2 * top[:, None]
                if g2 is not None and mt.top.glow is not None: gc = gc * (1 - top)[:, None] + np.array(mt.top.glow, float)[None] * (g2 * top)[:, None]
                else: gc = gc * (1 - top)[:, None]
            w_ = wt[use, j][:, None]; col[use] += cc * w_; glow[use] += gc * w_
        ao = np.ones(len(p))
        for dist, k in ((1.6, .34), (4.2, .3)): # how close the other parts are in front of this point
            s_ = pw + nw * dist; d = np.full(len(p), 9.)
            for M, c, h in world: a = np.abs((s_ - c) @ M) - h * .94; d = np.minimum(d, np.linalg.norm(np.maximum(a, 0), axis=1) + np.minimum(a.max(1), 0))
            ao -= k * np.clip(1 - d / dist, 0, 1.25)
        ao = np.clip(ao, .34, 1); lum = glow.max(1) / 255; ao = ao + (1 - ao) * np.clip(lum * 1.4, 0, 1); col = col * ao[:, None] * np.array([1 - (1 - ao) * .12, 1 - (1 - ao) * .08, np.ones(len(ao))]).T; on = lum > .05; col[on] += glow[on] * .4
        img[Y, X, :3] = np.clip(col, 0, 255); img[Y, X, 3] = np.where(on, np.clip(255 - lum * 1.15 * 255, 4, 255), 255).astype(np.uint8); bones.setdefault(g, []).append((P, N, np.array(uv, float)))
    from core import paint
    for i, (g, c, M, t) in enumerate(planes): # wings, leaves, fringes: thin sheets with a little belly
        x, y, w, h = at[1, i]; im, gl = paint(c["mat"], "front", w, h, np.random.default_rng(seed + i)); gs = gl[..., :3].max(-1) / 255. * (gl[..., 3] > 0); on = (gs > .08) & (im[..., 3] > 0); im = im.astype(int); im[..., :3] = np.where(on[..., None], np.clip(im[..., :3] + gl[..., :3] * .45, 0, 255), im[..., :3]); im[..., 3] = np.where(on, np.clip(255 - gs * 1.15 * 255, 4, 255), im[..., 3]); img[y:y + h, x:x + w] = im
        W, H, Dp = c["w"], c["h"], c["d"]; o = np.array([c["x"], c["y"], c["z"]], float)
        if H == 0: O, U, Vv, nn = o + [0, 0, 0], np.array([W, 0, 0]), np.array([0, 0, Dp]), np.array([0, 1., 0])
        elif Dp == 0: O, U, Vv, nn = o + [0, H, 0], np.array([W, 0, 0]), np.array([0, -H, 0]), np.array([0, 0, -1.])
        else: O, U, Vv, nn = o + [0, H, 0], np.array([0, 0, Dp]), np.array([0, -H, 0]), np.array([-1., 0, 0])
        big = max(np.linalg.norm(U), np.linalg.norm(Vv)); k = 4 if big > 20 else 3 if big > 9 else 2; G = np.linspace(0, 1, k + 1); sag = big * .07; surf = lambda a, b: O + U * a + Vv * b + nn * sag * 4 * a * (1 - a) * (b if H else 4 * b * (1 - b)); P, uv, N = [], [], []
        def nor(a, b): e = .02; q = np.cross(surf(a + e, b) - surf(a - e, b), surf(a, b + e) - surf(a, b - e)); q = q / (np.linalg.norm(q) + 1e-9); return q * (1 if q @ nn > 0 else -1)
        for a0, a1 in zip(G, G[1:]):
            for b0, b1 in zip(G, G[1:]): cs = ((a0, b0), (a1, b0), (a1, b1), (a0, b1)); P.append([surf(*q) for q in cs]); N.append([nor(*q) for q in cs]); uv.append([[x + .06 + q[0] * (w - .12), y + .06 + q[1] * (h - .12)] for q in cs])
        P, N, uv = np.array(P) @ M.T + t, np.array(N) @ M.T, np.array(uv); bones.setdefault(g, []).append((P, N, uv))
    res = {}
    for g, l in bones.items(): res[g] = tuple(np.concatenate([a[i] for a in l]) for i in range(3))
    return res, img


def mesh_json(P, N, uv, tw, th):
    """the game's poly_mesh, with shared corners"""
    def share(a, nd):
        a = np.round(a.reshape(-1, a.shape[-1]), nd) + 0.0; u, inv = np.unique(a, axis=0, return_inverse=True); return u, inv.reshape(-1, 4)
    p, pi = share(P, 2); n, ni = share(N, 2); u, ui = share(np.stack([uv[..., 0] / tw, 1 - uv[..., 1] / th], -1), 5); num = lambda a: [[int(x) if x == int(x) else float(x) for x in r] for r in a.tolist()]
    return dict(normalized_uvs=True, positions=num(p), normals=num(n), uvs=num(u), polys=[[[int(pi[i, j]), int(ni[i, j]), int(ui[i, j])] for j in range(4)] for i in range(len(pi))])
