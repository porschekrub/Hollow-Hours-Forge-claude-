#!/usr/bin/env python3
"""The animator's pass over Helper Buddy's animations: it takes the poses that tools/helper_model.py (the basic set)
and tools/helper_anims.py (the variants) block out, and writes the finished
helper-buddy/src/main/resources/assets/helperbuddy/animations/entity/helper.animation.json.
Run from the repository root: python3 tools/helper_anim_polish.py (both tools run it themselves after writing).

What it does to every animation, the way a character animator would:
- slow in and slow out: every pose is reached and left with eased curves (a monotone cubic through the poses, so a
  move never overshoots by accident and flows straight through when it keeps going the same way);
- anticipation: a quick, big move starts with a small wind-up the other way;
- follow-through: a quick move that ends on a held pose overshoots a little and settles;
- moving holds: a pose held for a while drifts a degree or so, so it never freezes like a statue;
- overlapping action: the antenna, the scarf tail, the backpack and (a little) the head are springs that lag behind
  the body, swing when it hops, turns or stops, and settle by themselves;
- breathing in the idles; walks and runs with weight (lowest just after a foot lands), a twist of the shoulders
  against the hips and arms that trail the legs a little.
The result is baked at 30 frames a second and thinned where a straight line between frames is just as good."""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = "helper-buddy/src/main/resources/assets/helperbuddy/animations/entity/helper.animation.json"
FPS = 30
SIM = 240  # spring simulation steps a second


# ------------------------------------------------------------------ the blocked-out poses
def blocking():
    sys.path.insert(0, HERE)
    import helper_model, helper_anims
    anims = dict(helper_model.animations()["animations"])
    anims.update(helper_anims.NEW)
    return anims


def keys_of(chan):
    """[(t, [x, y, z])] from a GeckoLib channel (a constant, or keyframes with or without post/lerp_mode)."""
    if isinstance(chan, list):
        return [(0.0, [float(c) for c in chan])]
    out = []
    for k, v in chan.items():
        if isinstance(v, dict):
            v = v.get("post", v.get("pre", v.get("vector")))
        if isinstance(v, (int, float)):
            v = [v, v, v]
        out.append((float(k), [float(c) for c in v]))
    out.sort(key=lambda kv: kv[0])
    merged = []
    for t, v in out:
        if merged and abs(merged[-1][0] - t) < 1e-6:
            merged[-1] = (t, v)
        else:
            merged.append((t, v))
    return merged


# ------------------------------------------------------------------ curves
class Curve:
    """One number over time: a monotone cubic through its keys (cyclic: it wraps), plus extra layers."""

    def __init__(self, keys, length, cyclic):
        self.L = length
        self.cyclic = cyclic
        ks = [(min(max(t, 0.0), length), v) for t, v in keys]
        if not ks:
            ks = [(0.0, 0.0)]
        if cyclic:
            ks = [kv for kv in ks if kv[0] < length - 1e-6] or [ks[0]]
            if ks[0][0] > 1e-6:
                ks.insert(0, (0.0, ks[-1][1] if len(ks) == 1 else self._wrap_value(ks, 0.0)))
        self.t = [k[0] for k in ks]
        self.y = [k[1] for k in ks]
        self.end_slope = {}  # key index -> slope forced on the arriving side
        self.layers = []
        self._tangents()

    @staticmethod
    def _wrap_value(ks, t):
        # value at t of the straight line from the last key round to the first (only for the missing 0 key)
        return ks[0][1]

    def _neighbors(self, i):
        n = len(self.t)
        if self.cyclic:
            tp = self.t[i - 1] - (self.L if i == 0 else 0)
            tn = self.t[(i + 1) % n] + (self.L if i == n - 1 else 0)
            return (tp, self.y[i - 1]), (tn, self.y[(i + 1) % n])
        p = (self.t[i - 1], self.y[i - 1]) if i > 0 else None
        q = (self.t[i + 1], self.y[i + 1]) if i < n - 1 else None
        return p, q

    def _tangents(self):
        n = len(self.t)
        self.m = [0.0] * n
        if n < 2:
            return
        for i in range(n):
            p, q = self._neighbors(i)
            if p is None or q is None:
                self.m[i] = 0.0  # starts and ends from rest: slow in, slow out
                continue
            h0, h1 = self.t[i] - p[0], q[0] - self.t[i]
            if h0 <= 0 or h1 <= 0:
                continue
            d0, d1 = (self.y[i] - p[1]) / h0, (q[1] - self.y[i]) / h1
            if d0 * d1 <= 0:
                self.m[i] = 0.0  # a turn or a hold: ease into and out of it
            else:
                self.m[i] = 3 * (h0 + h1) / ((2 * h1 + h0) / d0 + (h1 + 2 * h0) / d1)

    def segment(self, t):
        n = len(self.t)
        if n == 1:
            return None
        if self.cyclic:
            t = t % self.L
            for i in range(n):
                t0 = self.t[i]
                t1 = self.t[i + 1] if i < n - 1 else self.L + self.t[0]
                if t0 <= t < t1 or (i == n - 1):
                    if t < t0:
                        t += self.L
                    return i, (i + 1) % n, t0, t1, t
        if t <= self.t[0]:
            return 0, 0, self.t[0], self.t[0], t
        for i in range(n - 1):
            if self.t[i] <= t <= self.t[i + 1]:
                return i, i + 1, self.t[i], self.t[i + 1], t
        return n - 1, n - 1, self.t[-1], self.t[-1], t

    def base(self, t):
        s = self.segment(t)
        if s is None:
            return self.y[0]
        i, j, t0, t1, tt = s
        if t1 <= t0:
            return self.y[i]
        h = t1 - t0
        u = (tt - t0) / h
        m0 = self.m[i]
        m1 = self.end_slope.get(j, self.m[j])
        h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
        return h00 * self.y[i] + h10 * h * m0 + h01 * self.y[j] + h11 * h * m1

    def __call__(self, t):
        v = self.base(t)
        for f in self.layers:
            v += f(t)
        return v


def smooth01(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


# ------------------------------------------------------------------ the animator's touches on one number
def touch(curve, kind, bone):
    """Anticipation (new keys), overshoot and settle (a layer), moving holds (a layer). kind: 'rot' or 'pos'."""
    big, fast = (30.0, 280.0) if kind == "rot" else (2.5, 22.0)
    cap = 12.0 if kind == "rot" else 1.0
    if bone in ("root",) and kind == "rot":
        return  # whole-body spins and flips stay as they are
    t, y = curve.t, curve.y
    n = len(t)
    if n < 2:
        return

    def is_strike(i):
        if i >= n - 1 and not curve.cyclic:
            return False
        if i == 0 and getattr(curve, "lead", False):
            return False  # the lead-in raise from rest is a slow, eased wind-up of its own
        j = (i + 1) % n
        t1 = t[j] if j > i else t[j] + curve.L
        h = t1 - t[i]
        d = y[j] - y[i]
        return h > 0 and abs(d) >= big and abs(d) / h >= fast

    # anticipation: a small wind-up before a quick big move that starts from rest (non-cyclic only: work loops already
    # swing back and forth, which is their own wind-up)
    if not curve.cyclic:
        add = []
        for i in range(n - 1):
            if not is_strike(i):
                continue
            d = y[i + 1] - y[i]
            if abs(d) < big * 1.5:
                continue
            wind = -math.copysign(min(0.14 * abs(d), cap), d)
            held_before = i == 0 or abs(y[i] - y[i - 1]) < 1e-6
            if not held_before:
                continue
            room = t[i] - (t[i - 1] if i > 0 else 0.0)
            if i == 0:
                # starting straight into it: take the first bit of the move for the wind-up
                ta = min(0.09, 0.3 * (t[1] - t[0]))
                if ta < 0.05:
                    continue
                add.append((t[0] + ta, y[0] + wind, "replace0"))
            elif room >= 0.08:
                add.append((t[i] - min(0.14, room / 2), y[i], None))
                add.append((t[i], y[i] + wind, "at"))
        if add:
            pts = list(zip(t, y))
            for ta, va, how in add:
                if how == "at":
                    pts = [(a, b) for a, b in pts if abs(a - ta) > 1e-6]
                pts.append((ta, va))
            pts.sort()
            curve.t, curve.y = [p[0] for p in pts], [p[1] for p in pts]
            curve.end_slope = {}
            curve._tangents()
            t, y, n = curve.t, curve.y, len(curve.t)

    # overshoot and settle after a quick big move that stops (on a hold or a turn)
    for i in range(n if curve.cyclic else n - 1):
        if not is_strike(i):
            continue
        j = (i + 1) % n
        if curve.m[j] != 0.0:
            continue  # it keeps going: no stop, no overshoot
        wrapped = j < i
        tj = t[j] + (curve.L if wrapped else 0.0)
        if j + 1 < n:
            nxt = t[j + 1] + (curve.L if wrapped else 0.0)
        else:
            nxt = (t[0] + curve.L * (2 if wrapped else 1)) if curve.cyclic else curve.L
        room = nxt - tj
        if room < 0.12:
            continue
        d = y[j] - y[i]
        a = math.copysign(min(0.1 * abs(d), cap), d)
        w = 2 * math.pi / min(0.3, room * 0.9)
        tau = min(0.09, room / 3)
        curve.end_slope[j] = a * w  # arrive still moving: the overshoot carries the speed on

        def settle(tt, tj=tj, a=a, w=w, tau=tau, room=room, L=curve.L, cyc=curve.cyclic):
            s = tt - tj
            if cyc and s < 0:
                s += L
            if s <= 0 or s >= room:
                return 0.0
            return a * math.sin(w * s) * math.exp(-s / tau) * (1 - smooth01((s / room - 0.6) / 0.4))
        curve.layers.append(settle)

    # moving holds: a held pose breathes a little (never in cyclic work loops, which never hold long)
    if kind == "rot" and not curve.cyclic and bone in ("rightArm", "leftArm", "head", "body", "rightLeg", "leftLeg"):
        for i in range(n - 1):
            h = t[i + 1] - t[i]
            if h < 0.45 or abs(y[i + 1] - y[i]) > 1e-6 or abs(y[i]) < 5:
                continue  # only a held pose, not a part that just stays at rest
            prev = y[i] - y[i - 1] if i > 0 else 0.0
            amp = math.copysign(1.4, prev) if prev else 1.0

            def drift(tt, t0=t[i], h=h, amp=amp):
                s = (tt - t0) / h
                return amp * math.sin(math.pi * s) ** 2 if 0 < s < 1 else 0.0
            curve.layers.append(drift)


# ------------------------------------------------------------------ springs: what trails behind the body
SPRINGS = {
    # bone: (natural frequency Hz, damping ratio, follow angle gain, follow hop gain, cap, driven by)
    # (hop gain: degrees of bend for each pixel/s^2 of up-down acceleration, against the spring's stiffness)
    "antenna": (3.0, 0.2, 0.75, 11.0, 32.0, ("root", "body", "head")),
    "scarfTail": (1.8, 0.28, 0.9, 5.0, 35.0, ("root", "body")),
    "backpack": (4.5, 0.45, 0.18, 1.5, 7.0, ("root", "body")),
    "head": (3.6, 0.55, 0.22, 0.0, 7.0, ("body",)),
}


def springs(curves, length, cyclic, loop):
    """Adds the trailing layers. curves: bone -> channel -> [Curve x3]."""
    zero = lambda t: 0.0
    dt = 1.0 / SIM

    def comp(bone, ch, axis):
        c = curves.get(bone, {}).get(ch)
        return c[axis] if c else zero

    for bone, (hz, zeta, g_ang, g_hop, cap, drivers) in SPRINGS.items():
        w = 2 * math.pi * hz
        own = bool(curves.get(bone, {}).get("rotation"))
        scale = 0.6 if own and bone in ("antenna", "scarfTail") else 1.0
        axes = (0, 2) if bone != "head" else (1, 2)
        runs = 4 if (cyclic or loop) else 1
        total = length * runs + (0 if (cyclic or loop) else 0.0)
        steps = max(2, int(round(total * SIM)))
        out = {}
        for ax in axes:
            par = [comp(b, "rotation", ax) for b in drivers]
            hop = [comp(b, "position", 1) for b in ("root", "body")] if ax == 0 else []

            def P(t):
                tt = t % length if (cyclic or loop) else min(t, length)
                return sum(f(tt) for f in par)

            def Y(t):
                tt = t % length if (cyclic or loop) else min(t, length)
                return sum(f(tt) for f in hop)
            o = v = 0.0
            samples = []
            pm, p0 = P(-dt), P(0.0)
            ym, y0 = Y(-dt), Y(0.0)
            for k in range(steps + 1):
                tk = k * dt
                p1, y1 = P(tk + dt), Y(tk + dt)
                acc_p = (p1 - 2 * p0 + pm) / (dt * dt)
                acc_y = (y1 - 2 * y0 + ym) / (dt * dt)
                acc_p = max(-6000.0, min(6000.0, acc_p))
                acc_y = max(-3000.0, min(3000.0, acc_y))
                force = -g_ang * acc_p - (g_hop * acc_y if ax == 0 else 0.0)
                a = -w * w * o - 2 * zeta * w * v + force
                v += a * dt
                o += v * dt
                o = max(-cap * 1.4, min(cap * 1.4, o))
                samples.append(o)
                pm, p0, ym, y0 = p0, p1, y0, y1
            if cyclic or loop:
                last = samples[-int(round(length * SIM)) - 1:]
                # make it close exactly: spread the tiny gap between the ends over the cycle
                gap = last[-1] - last[0]
                nl = len(last) - 1
                last = [s - gap * i / nl for i, s in enumerate(last)]
                samples = last
            else:
                fade = 0.22
                samples = [s * (1 - smooth01((i * dt - (length - fade)) / fade)) for i, s in enumerate(samples)]
            peak = max(abs(s) for s in samples) or 1.0
            soft = min(1.0, cap / peak)
            samples = [s * soft * scale for s in samples]
            out[ax] = samples
        if all(max(abs(s) for s in out[ax]) < 0.3 for ax in axes):
            continue
        chans = curves.setdefault(bone, {})
        if "rotation" not in chans:
            chans["rotation"] = [Curve([(0.0, 0.0)], length, cyclic) for _ in range(3)]
        for ax, samples in out.items():
            def layer(t, s=samples, L=length, rep=(cyclic or loop)):
                x = (t % L if rep else min(max(t, 0.0), L)) * SIM
                i = int(x)
                if i >= len(s) - 1:
                    return s[-1]
                f = x - i
                return s[i] * (1 - f) + s[i + 1] * f
            chans["rotation"][ax].layers.append(layer)


# ------------------------------------------------------------------ walks, runs, idles: weight and life
def leg_phase(curves, length):
    """The phase of the right leg's swing: rightLeg x ~ A sin(2 pi t / L + phi). None when it has no swing."""
    c = curves.get("rightLeg", {}).get("rotation")
    if not c:
        return None
    n = 60
    xs = [c[0].base(length * i / n) for i in range(n)]
    a = sum(x * math.sin(2 * math.pi * i / n) for i, x in enumerate(xs)) * 2 / n
    b = sum(x * math.cos(2 * math.pi * i / n) for i, x in enumerate(xs)) * 2 / n
    amp = math.hypot(a, b)
    if amp < 8:
        return None
    return math.atan2(b, a), amp


def locomotion(name, curves, length):
    """Weight shift and twist for a walk or run cycle that lacks them."""
    lp = leg_phase(curves, length)
    if lp is None:
        return
    phi, amp = lp
    run = amp > 40
    stylised = any(k in name for k in ("skip", "tiptoe", "ninja", "happy"))
    tw = 0.0 if stylised else (7.0 if run else 5.0)
    sway = 0.0 if stylised else (1.5 if run else 2.2)

    def s(t):
        return math.sin(2 * math.pi * t / length + phi)

    def add(bone, ch, ax, f):
        chans = curves.setdefault(bone, {})
        if ch not in chans:
            chans[ch] = [Curve([(0.0, 0.0)], length, True) for _ in range(3)]
        chans[ch][ax].layers.append(f)

    if tw:
        # shoulders turn against the hips (right leg forward: right shoulder back), the head stays looking ahead
        add("body", "rotation", 1, lambda t: -tw * s(t))
        add("head", "rotation", 1, lambda t: tw * 0.75 * s(t))
    if sway:
        # weight over the standing leg
        add("body", "rotation", 2, lambda t: sway * math.cos(2 * math.pi * t / length + phi))
    # arms trail the legs a little (overlap): delay the arm swing by a few hundredths of a cycle
    for arm in ("rightArm", "leftArm"):
        c = curves.get(arm, {}).get("rotation")
        if c and not stylised:
            lag = 0.06 * length
            x = c[0]
            orig = x.base
            x.base = (lambda f, lag: (lambda t: f((t - lag) % length)))(orig, lag)


def breathing(curves, length):
    n = max(1, int(round(length / 3.0)))
    f = lambda t: 0.22 * math.sin(2 * math.pi * n * t / length)
    chans = curves.setdefault("body", {})
    if "position" not in chans:
        chans["position"] = [Curve([(0.0, 0.0)], length, True) for _ in range(3)]
    chans["position"][1].layers.append(f)
    for arm, sgn in (("rightArm", 1), ("leftArm", -1)):
        ch = curves.setdefault(arm, {})
        if "rotation" not in ch:
            ch["rotation"] = [Curve([(0.0, 0.0)], length, True) for _ in range(3)]
        ch["rotation"][2].layers.append(lambda t, sgn=sgn: sgn * 1.2 * math.sin(2 * math.pi * n * t / length + 0.5))


# ------------------------------------------------------------------ baking
def thin(times, vals, tol):
    """Keeps the frames that a straight line between kept frames can't stand in for (within tol)."""
    keep = [0, len(times) - 1]

    def rdp(a, b):
        best, bi = 0.0, -1
        for i in range(a + 1, b):
            u = (times[i] - times[a]) / (times[b] - times[a])
            err = max(abs(vals[i][k] - (vals[a][k] + (vals[b][k] - vals[a][k]) * u)) for k in range(3))
            if err > best:
                best, bi = err, i
        if best > tol:
            keep.append(bi)
            rdp(a, bi)
            rdp(bi, b)
    rdp(0, len(times) - 1)
    return sorted(set(keep))


def key(t):
    s = ("%.4f" % t).rstrip("0").rstrip(".")
    return s if "." in s else s + ".0"


def bake(curves, length, cyclic, loop):
    bones = {}
    frames = max(2, int(math.ceil(length * FPS)))
    times = [length * i / frames for i in range(frames + 1)]
    for bone, chans in curves.items():
        out = {}
        for ch, comps in chans.items():
            vals = [[comps[k](tt) for k in range(3)] for tt in times]
            if cyclic or loop:
                vals[-1] = list(vals[0])
            tol = 0.12 if ch == "rotation" else 0.02
            if all(max(abs(v[k] - vals[0][k]) for v in vals) <= tol for k in range(3)):
                if all(abs(c) < 0.05 for c in vals[0]):
                    continue
                out[ch] = {"0.0": [round(c, 2) for c in vals[0]]}
                continue
            idx = thin(times, vals, tol)
            out[ch] = {key(times[i]): [round(c, 2) for c in vals[i]] for i in idx}
        if out:
            bones[bone] = out
    return bones


LEAD_BONES = ("rightArm", "leftArm", "body", "head", "rightLeg", "leftLeg")


def lead_in(a):
    """A one-shot that opens on a posed limb (a swing that starts with the arm already raised) gets a short eased
    raise from rest first, so it reads as wind-up then strike instead of a snap. The wind-up goes a touch past the
    pose (anticipation), then the original keys play as before. Returns (anim, seconds added)."""
    worst, speed = 0.0, 0.0
    for bone, chans in a.get("bones", {}).items():
        if bone in LEAD_BONES and "rotation" in chans:
            ks = keys_of(chans["rotation"])
            if ks and ks[0][0] < 1e-6:
                w = max(abs(c) for c in ks[0][1])
                if w > worst:
                    worst = w
                    speed = max(abs(p - q) for p, q in zip(ks[0][1], ks[1][1])) / max(ks[1][0] - ks[0][0], 1e-3) if len(ks) > 1 else 0.0
    if worst < 35:
        return a, 0.0
    if speed >= 280:  # a strike follows: a quick wind-up
        d = round(min(max(0.05 + worst / 1500.0, 0.09), 0.15), 3)
    else:  # a held pose follows (eating, aiming, crafting): bring the arm up calmly
        d = round(min(max(0.08 + worst / 700.0, 0.15), 0.26), 3)
    bones = {}
    for bone, chans in a["bones"].items():
        out = {}
        for ch, c in chans.items():
            ks = keys_of(c)
            first = list(ks[0][1])
            shifted = [(t + d, list(v)) for t, v in ks]
            if ch == "rotation" and bone in LEAD_BONES and len(ks) > 1:
                nxt = ks[1][1]
                for k in range(3):
                    v = first[k]
                    if abs(v) >= 20 and (nxt[k] - v) * v < 0:  # it moves back toward rest next: a wind-up
                        shifted[0][1][k] = v + math.copysign(min(0.07 * abs(v), 8.0), v)
            rest = [1.0, 1.0, 1.0] if ch == "scale" else [0.0, 0.0, 0.0]
            if ch == "rotation" and bone in LEAD_BONES:
                pts = [(0.0, rest)] + shifted
            else:
                pts = [(0.0, first)] + shifted  # everything else just waits for the wind-up
            out[ch] = {"%g" % t: v for t, v in pts}
        bones[bone] = out
    b = dict(a)
    b["bones"] = bones
    b["animation_length"] = round(float(a.get("animation_length", 1.0)) + d, 3)
    return b, d


def polish(name, a):
    loop = a.get("loop") is True
    short0 = name.split(".")[-1]
    lead = 0.0
    if not loop and not any(short0.startswith(p) for p in ("mine_", "chop_", "dig_", "work")):
        a, lead = lead_in(a)
    length = float(a.get("animation_length", 1.0))
    # work swings that end where they start are played back to back: they are cycles too
    ends_same = True
    for ch in a.get("bones", {}).values():
        for c in ch.values():
            ks = keys_of(c)
            if len(ks) > 1 and (any(abs(p - q) > 0.01 for p, q in zip(ks[0][1], ks[-1][1])) or abs(ks[-1][0] - length) > 1e-3):
                ends_same = False
    short = name.split(".")[-1]
    cyclic = loop or (ends_same and any(short.startswith(p) for p in ("mine_", "chop_", "dig_", "work")))
    curves = {}
    for bone, chans in a.get("bones", {}).items():
        for ch, c in chans.items():
            ks = keys_of(c)
            comps = []
            for k in range(3):
                cv = Curve([(t, v[k]) for t, v in ks], length, cyclic)
                cv.lead = lead > 0 and ch == "rotation" and bone in LEAD_BONES
                touch(cv, "rot" if ch == "rotation" else "pos", bone)
                comps.append(cv)
            curves.setdefault(bone, {})[ch] = comps
    if loop and any(short.startswith(p) for p in ("walk", "run", "lead")):
        locomotion(short, curves, length)
    if loop and short.startswith("idle"):
        breathing(curves, length)
    springs(curves, length, cyclic, loop)
    out = {"animation_length": length}
    if loop:
        out["loop"] = True
    out["bones"] = bake(curves, length, cyclic, loop)
    return out


def main(root=None):
    root = root or (sys.argv[1] if len(sys.argv) > 1 and __name__ == "__main__" else os.path.dirname(HERE))
    src = blocking()
    done = {n: polish(n, a) for n, a in src.items()}
    p = os.path.join(root, PATH)
    with open(p, "w", encoding="utf-8") as f:
        json.dump({"format_version": "1.8.0", "animations": done}, f, separators=(",", ":"), ensure_ascii=False)
        f.write("\n")
    print("%d animations polished into %s (%d KB)" % (len(done), PATH, os.path.getsize(p) // 1024))


if __name__ == "__main__":
    main()
