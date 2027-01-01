"""The look of the weapons: rounded, lit solids instead of flat pictures. arms.py builds them from the shapes here.
Colours are worked out in space, so there are no seams and no visible squares, and the shade between parts is painted in."""
import json, math, zlib
import numpy as np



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
    elif k == "glow":
        big = h.max() > 2.6 and h.max() / max(.1, np.sort(h)[1]) < 2; o_ = np.argsort(h)[1:]; r = np.linalg.norm((q / h)[:, o_], axis=1) if big else np.linalg.norm(q / h, axis=1)
        if big: v = 1.12 - r ** 1.3 * .72 + (b - .5) * .1 + np.exp(-((r - .62) / .07) ** 2) * .16; g = np.clip(1.3 - r * .75, .25, 1)
        else: v += .46 - r * .16; g = np.clip(1.25 - r * .4, .5, 1)
    elif k == "flat": v += (b - .5) * .08
    if k != "glow": v += (.5 - ny) * .2
    return v, g


def ramp(mat, v):
    R = np.array(mat.ramp, float); x = np.clip(v, 0, .999) * 5.6 - .1; x = np.clip(x, 0, 4.999); i = np.floor(x).astype(int); f = x - i; f = np.clip((f - .5) * 1.25 + .5, 0, 1); return R[i] * (1 - f)[:, None] + R[i + 1] * f[:, None] # a painter's steps, softened


def skin(out, rest, world, seed, px, pages):
    """the texture: every quad gets its own little page, big enough for its size, painted from its place in space"""
    cells = []
    for gi, (g, pr, P, N) in enumerate(out):
        a = np.maximum(np.linalg.norm(P[:, 1] - P[:, 0], axis=1), np.linalg.norm(P[:, 2] - P[:, 3], axis=1)); b = np.maximum(np.linalg.norm(P[:, 3] - P[:, 0], axis=1), np.linalg.norm(P[:, 2] - P[:, 1], axis=1))
        for i in range(len(P)): cells.append([gi, i, max(2, math.ceil(a[i] * px)), max(2, math.ceil(b[i] * px))])
    def pack(s):
        items = sorted([(min(64, max(2, math.ceil(c[3] * s))), min(64, max(2, math.ceil(c[2] * s))), 0, i) for i, c in enumerate(cells)], key=lambda x: (-x[0], -x[1])); tot = sum(a * b for a, b, *_ in items); TW = 64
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
        D = np.stack([q.d(p) for q in pr], 1) if len(pr) > 1 else np.zeros((len(p), 1)); D = D + (n3((p @ rest[g][0].T + rest[g][1]) / 1.6, seed + 8)[:, None] - .5) * .5; near = D.argmin(1); col = np.zeros((len(p), 3)); glow = np.zeros((len(p), 3)); gs = np.zeros(len(p)); wt = np.exp(-np.clip(D - D.min(1, keepdims=True), 0, 9) / .28); wt /= wt.sum(1, keepdims=True); Rg, tg = rest[g]; pw = p @ Rg.T + tg; nw = n @ Rg.T
        for j, q in enumerate(pr):
            use = wt[:, j] > .03
            if not use.any(): continue
            a, b, c_ = p[use], n[use], q.loc(p[use]); mt = q.mat; v, gl = shade(mt, pw[use], c_, q.h, nw[use], seed + 11); cc = ramp(mt, v); ga = np.zeros(len(a)) if gl is None or mt.glow is None else gl; gc = np.zeros((len(a), 3)) if mt.glow is None else np.array(mt.glow, float)[None] * ga[:, None]
            if mt.kind == "magma" and mt.glow is not None: cc = cc * (1 - ga)[:, None] + np.array(mt.glow, float)[None] * ga[:, None]
            if mt.top is not None:
                top = np.clip((nw[use][:, 1] - .12) * 2.4 + (c_[:, 1] - q.h[1] + mt.topd * (.9 + n3(pw[use] / 1.5, seed + 9) * 1.3)) * .9 + (n3(pw[use] / 1.1, seed + 10) - .5) * .8, 0, 1); v2, g2 = shade(mt.top, pw[use], c_, q.h, nw[use], seed + 12); c2 = ramp(mt.top, v2); cc = cc * (1 - top)[:, None] * (1 - (np.exp(-((top - .2) / .16) ** 2) * .22))[:, None] + c2 * top[:, None]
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
    res = {}
    for g, l in bones.items(): res[g] = tuple(np.concatenate([a[i] for a in l]) for i in range(3))
    return res, img


def mesh_json(P, N, uv, tw, th):
    """the game's poly_mesh, with shared corners"""
    def share(a, nd):
        a = np.round(a.reshape(-1, a.shape[-1]), nd) + 0.0; u, inv = np.unique(a, axis=0, return_inverse=True); return u, inv.reshape(-1, 4)
    p, pi = share(P, 2); n, ni = share(N, 2); u, ui = share(np.stack([uv[..., 0] / tw, 1 - uv[..., 1] / th], -1), 5); num = lambda a: [[int(x) if x == int(x) else float(x) for x in r] for r in a.tolist()]
    return dict(normalized_uvs=True, positions=num(p), normals=num(n), uvs=num(u), polys=[[[int(pi[i, j]), int(ni[i, j]), int(ui[i, j])] for j in range(4)] for i in range(len(pi))])
