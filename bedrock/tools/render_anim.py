#!/usr/bin/env python3
"""Draws the helper in a moment of an animation, to check moves by eye, and makes sheets and gifs of them.

    python3 render_anim.py helper-buddy/RP sheet out.png name[:skin] ...      five moments of each move
    python3 render_anim.py helper-buddy/RP gif out.gif name[:skin] ...        the moves side by side
    python3 render_anim.py helper-buddy/RP skins out.png                      every outfit
"""
import copy
import json
import math
import sys

import numpy as np
from PIL import Image, ImageDraw

import render_geo as R


def value(kf, t):
    """linear / catmull-rom between keyframes, as the game does"""
    if isinstance(kf, list):
        return np.array(kf, float)
    ks = sorted((float(k), v) for k, v in kf.items())
    pre = lambda v: np.array((v.get("pre") or v["post"]) if isinstance(v, dict) else v, float)
    post = lambda v: np.array(v["post"] if isinstance(v, dict) else v, float)
    if t <= ks[0][0]:
        return pre(ks[0][1])
    for i in range(len(ks) - 1):
        (a, va), (b, vb) = ks[i], ks[i + 1]
        if a <= t <= b:
            f = (t - a) / (b - a or 1)
            p1, p2 = post(va), pre(vb)
            if any(isinstance(v, dict) and v.get("lerp_mode") == "catmullrom" for v in (va, vb)):
                p0 = post(ks[i - 1][1]) if i else p1
                p3 = pre(ks[i + 2][1]) if i + 2 < len(ks) else p2
                return 0.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)
            return p1 + (p2 - p1) * f
    return post(ks[-1][1])


def posed(geo, anims, t):
    g = geo["minecraft:geometry"][0]
    pose = {}
    for a in anims:
        L = a.get("animation_length", 1)
        u = t % L if a.get("loop") is True else min(t, L)
        for bone, ch in a.get("bones", {}).items():
            p = pose.setdefault(bone, [np.zeros(3), np.zeros(3), np.ones(3)])
            if "rotation" in ch: p[0] += value(ch["rotation"], u)
            if "position" in ch: p[1] += value(ch["position"], u)
            if "scale" in ch:
                s = ch["scale"]
                p[2] = p[2] * (value(s, u) if not isinstance(s, (int, float)) else s)
    bones = {b["name"]: b for b in g["bones"]}

    def xf(b, p):
        while b:
            r, m, s = pose.get(b["name"], (np.zeros(3), np.zeros(3), np.ones(3)))
            r = r + np.array(b.get("rotation") or [0, 0, 0], float)
            piv = np.array([-b["pivot"][0], b["pivot"][1], b["pivot"][2]])
            p = (R.rot(-r[0], -r[1], r[2]) @ ((p - piv) * s).T).T + piv + np.array([-m[0], m[1], m[2]])
            b = bones.get(b.get("parent"))
        return p

    plain = copy.deepcopy(geo)
    out = []
    for b in g["bones"]:
        one = copy.deepcopy(plain)
        nb = [x for x in one["minecraft:geometry"][0]["bones"] if x["name"] == b["name"]]
        nb[0].pop("parent", None)
        nb[0].pop("rotation", None)
        one["minecraft:geometry"][0]["bones"] = nb
        out += [(xf(b, p), uv, s) for p, uv, s in R.quads(one)]
    return out


def draw(qs, tex, w=200, h=260, yaw=205, pitch=18, sc=6.6, feet=0.88):
    V = R.rot(pitch, 0, 0) @ R.rot(0, yaw, 0)
    ss = 2
    W, H = w * ss, h * ss
    img = np.zeros((H, W, 3), np.uint8)
    img[:] = (52, 58, 70)
    fl = int(H * feet)
    img[fl - 14 * ss:] = (70, 92, 66)
    zb = np.full((H, W), -1e9)
    for p, uv, uvs in qs:
        q = (V @ p.T).T
        sx, sy = q[:, 0] * sc * ss + W / 2, fl - q[:, 1] * sc * ss
        n = np.cross(q[1] - q[0], q[3] - q[0])
        shade = 0.58 + 0.42 * abs(n[2]) / (np.linalg.norm(n) + 1e-9)
        x0, x1 = int(max(0, math.floor(sx.min()))), int(min(W - 1, math.ceil(sx.max())))
        y0, y1 = int(max(0, math.floor(sy.min()))), int(min(H - 1, math.ceil(sy.max())))
        if x1 < x0 or y1 < y0: continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        ax, ay, bx, by, dx, dy = sx[0], sy[0], sx[1] - sx[0], sy[1] - sy[0], sx[3] - sx[0], sy[3] - sy[0]
        det = bx * dy - by * dx
        if abs(det) < 1e-9: continue
        s = ((gx - ax) * dy - (gy - ay) * dx) / det
        t = ((gy - ay) * bx - (gx - ax) * by) / det
        ok = (s >= 0) & (s < 1) & (t >= 0) & (t < 1)
        z = q[0, 2] + s * (q[1, 2] - q[0, 2]) + t * (q[3, 2] - q[0, 2])
        tu = np.clip((uv[0] + s * uvs[0]).astype(int), 0, tex.shape[1] - 1)
        tv = np.clip((uv[1] + t * uvs[1]).astype(int), 0, tex.shape[0] - 1)
        col = tex[tv, tu]
        sub = zb[y0:y1 + 1, x0:x1 + 1]
        ok &= (col[..., 3] > 0) & (z > sub)
        sub[ok] = z[ok]
        glow = (col[..., 3] < 128)[ok, None]
        dst = img[y0:y1 + 1, x0:x1 + 1]
        dst[ok] = np.where(glow, col[ok, :3], col[ok, :3] * shade).astype(np.uint8)
    return Image.fromarray(img).resize((w, h), Image.LANCZOS)


class Rig:
    def __init__(s, rp):
        s.rp = rp
        s.geo = json.load(open(rp + "/models/entity/helper.geo.json"))
        s.an = json.load(open(rp + "/animations/helper.animation.json"))["animations"]

    def tex(s, k):
        return np.array(Image.open(f"{s.rp}/textures/entity/helper/helper_{k}.png").convert("RGBA"))

    def anims(s, name):
        """a move, or a body loop with its parts (idle, walk, run, sit ...) - moves are drawn over the idle legs"""
        a = "animation.helper."
        if a + name in s.an: return [s.an[a + name]]
        return [v for k, v in s.an.items() if k.startswith(a + "l_" + name + "_") and k[len(a + "l_" + name + "_"):] in ("ra", "la", "hd", "bd", "rt")]

    def length(s, name):
        return max(x.get("animation_length", 1) for x in s.anims(name))


def main(rp, mode, out, *names):
    r = Rig(rp)
    items = [(n.split(":")[0], int(n.split(":")[1]) if ":" in n else 0) for n in names]
    if mode == "skins":
        w, h = 150, 220
        im = Image.new("RGB", (w * 6, h * 3))
        for k in range(18):
            im.paste(draw(posed(r.geo, r.anims("idle"), 0), r.tex(k), w, h, sc=5.6), (k % 6 * w, k // 6 * h))
        im.save(out)
    elif mode == "sheet":
        w, h = 170, 230
        im = Image.new("RGB", (w * 5 + 110, h * len(items)), (30, 33, 40))
        d = ImageDraw.Draw(im)
        for i, (n, k) in enumerate(items):
            d.text((6, i * h + 8), n, fill=(240, 240, 240))
            for j in range(5):
                im.paste(draw(posed(r.geo, r.anims(n), r.length(n) * (j + 0.5) / 5), r.tex(k), w, h, sc=5.6), (110 + j * w, i * h))
        im.save(out)
    else:
        w, h, fps = 200, 270, 20
        T = max(r.length(n) for n, _ in items)
        frames = []
        for f in range(int(max(T, 2.4) * fps)):
            im = Image.new("RGB", (w * min(4, len(items)), h * ((len(items) + 3) // 4)))
            for i, (n, k) in enumerate(items):
                L = r.length(n)
                im.paste(draw(posed(r.geo, r.anims(n), (f / fps) % (L + 0.001)), r.tex(k), w, h), (i % 4 * w, i // 4 * h))
            frames.append(im)
        frames[0].save(out, save_all=True, append_images=frames[1:], duration=1000 // fps, loop=0)


main(*sys.argv[1:])
