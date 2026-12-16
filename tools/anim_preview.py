#!/usr/bin/env python3
"""Moving previews of Helper Buddy's animations: python3 tools/anim_preview.py OUT.gif NAME [NAME ...]
[--before OLD.json] [--fps 30] [--size 220] [--yaw 30] [--skin 0]. With --before, each animation shows the old one
on the left and the current one on the right. Interpolates like GeckoLib does (linear, or Catmull-Rom where a key
asks for it)."""
import argparse, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import georender
from PIL import Image, ImageDraw

RES = os.path.join(HERE, "..", "helper-buddy", "src", "main", "resources", "assets", "helperbuddy")


def _val(v):
    if isinstance(v, dict):
        v = v.get("post", v.get("pre"))
    return [float(c) for c in v]


def channel(chan, t):
    if isinstance(chan, list):
        return _val(chan)
    ks = sorted(((float(k), v) for k, v in chan.items()), key=lambda kv: kv[0])
    if t <= ks[0][0]:
        return _val(ks[0][1])
    if t >= ks[-1][0]:
        return _val(ks[-1][1])
    for i in range(len(ks) - 1):
        (t0, a), (t1, b) = ks[i], ks[i + 1]
        if t0 <= t <= t1:
            u = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            A, B = _val(a), _val(b)
            cat = isinstance(b, dict) and b.get("lerp_mode") == "catmullrom" or isinstance(a, dict) and a.get("lerp_mode") == "catmullrom"
            if cat:
                P = _val(ks[i - 1][1]) if i > 0 else A
                Q = _val(ks[i + 2][1]) if i + 2 < len(ks) else B
                return [0.5 * ((2 * A[k]) + (-P[k] + B[k]) * u + (2 * P[k] - 5 * A[k] + 4 * B[k] - Q[k]) * u * u
                               + (-P[k] + 3 * A[k] - 3 * B[k] + Q[k]) * u ** 3) for k in range(3)]
            return [A[k] + (B[k] - A[k]) * u for k in range(3)]
    return _val(ks[-1][1])


def pose(anim, t):
    L = anim.get("animation_length", 1.0)
    t = t % L if anim.get("loop") else min(t, L)
    out = {}
    for b, ch in anim.get("bones", {}).items():
        r = channel(ch["rotation"], t) if "rotation" in ch else [0, 0, 0]
        p = channel(ch["position"], t) if "position" in ch else [0, 0, 0]
        out[b] = [tuple(r), tuple(p), (1, 1, 1)]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("names", nargs="+")
    ap.add_argument("--before")
    ap.add_argument("--after", default=os.path.join(RES, "animations", "entity", "helper.animation.json"))
    ap.add_argument("--fps", type=int, default=25)
    ap.add_argument("--size", type=int, default=200)
    ap.add_argument("--yaw", type=float, default=30)
    ap.add_argument("--skin", type=int, default=0)
    ap.add_argument("--repeat", type=float, default=1.0, help="how many times a loop plays")
    a = ap.parse_args()
    model = georender.Model(os.path.join(RES, "geo", "entity", "helper.geo.json"))
    tex = Image.open(os.path.join(RES, "textures", "entity", "helper", "helper_%d.png" % a.skin)).convert("RGBA")
    after = json.load(open(a.after))["animations"]
    before = json.load(open(a.before))["animations"] if a.before else None
    cols = 2 if before else 1
    frames = []
    S = a.size
    for name in a.names:
        full = name if name.startswith("animation.") else "animation.helper." + name
        an = after[full]
        L = an["animation_length"] * (a.repeat if an.get("loop") else 1) + 0.3
        n = int(L * a.fps)
        for i in range(n):
            t = i / a.fps
            img = Image.new("RGBA", (S * cols, S + 22), (46, 50, 62, 255))
            sets = ([("before", before[full])] if before else []) + [("after" if before else "", an)]
            for c, (label, anim) in enumerate(sets):
                r = georender.render(model, tex, pose(anim, t), size=S, yaw=a.yaw, pitch=8, bg=(46, 50, 62, 255), center=(0, 14), scale=S * 0.9 / 38)
                img.alpha_composite(r.convert("RGBA"), (c * S, 22))
                d = ImageDraw.Draw(img)
                d.text((c * S + 6, 5), (full.split(".")[-1] + ("  " + label if label else "")), fill=(235, 235, 240, 255))
            frames.append(img.convert("RGB").quantize(colors=96, method=Image.Quantize.MEDIANCUT))
    frames[0].save(a.out, save_all=True, append_images=frames[1:], duration=int(1000 / a.fps), loop=0, optimize=True)
    print(a.out, len(frames), "frames")


if __name__ == "__main__":
    main()
