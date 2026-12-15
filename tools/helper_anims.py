#!/usr/bin/env python3
"""Adds Helper Buddy's extra animations (variants of every action, idle fidgets, cheeky moves) to
helper-buddy/src/main/resources/assets/helperbuddy/animations/entity/helper.animation.json.
Run from the repository root: python3 tools/helper_anims.py. The animations already in the file are kept;
the ones made here are replaced each run. Bones: root, body, head, antenna, scarfTail, rightArm, leftArm,
rightLeg, leftLeg, backpack. Arms: z+ lifts the right arm out to the side (180 = straight up), z- the left;
x- swings an arm forward and up. root position y+ is up (16 = one block)."""
import json, math, os, sys

PATH = "helper-buddy/src/main/resources/assets/helperbuddy/animations/entity/helper.animation.json"
NEW = {}


def kf(track, smooth=True):
    out = {}
    for t, v in sorted(track.items()):
        key = ("%.3f" % t).rstrip("0").rstrip(".") if t else "0.0"
        if "." not in key: key += ".0"
        out[key] = {"post": [round(c, 2) for c in v], "lerp_mode": "catmullrom"} if smooth else [round(c, 2) for c in v]
    return out


def anim(name, length, bones, loop=False, smooth=True):
    """bones: {bone: {"rotation": {t: [x,y,z]}, "position": {...}}}"""
    a = {"animation_length": length, "bones": {}}
    if loop: a["loop"] = True
    for b, ch in bones.items():
        a["bones"][b] = {k: kf(v, smooth) for k, v in ch.items()}
    NEW["animation.helper." + name] = a


def wave_track(t0, t1, axis_z, up, amp, n):
    """An arm going up at t0, waving n times, down at t1."""
    tr = {0: [0, 0, 0], t0: [0, 0, up]}
    step = (t1 - t0 - 0.15) / (2 * n)
    t = t0
    for i in range(2 * n):
        t += step
        tr[t] = [0, 0, up + (amp if i % 2 == 0 else 0) * (1 if up > 0 else -1)]
    tr[t1] = [0, 0, 0]
    return tr


def hop(times, h=3):
    tr = {0: [0, 0, 0]}
    for t0, t1 in times:
        tr[t0] = [0, 0, 0]
        tr[(t0 + t1) / 2] = [0, h, 0]
        tr[t1] = [0, 0, 0]
    return tr


def cycle(length, n, f):
    """n+1 keyframes over a loop: f(phase 0..1) -> [x,y,z]."""
    return {length * i / n: f(i / n) for i in range(n + 1)}


S = math.sin
T = 2 * math.pi

# ------------------------------------------------------------------ loops: idles, walks, runs
anim("idle_sway", 4.0, {
    "body": {"rotation": cycle(4.0, 8, lambda p: [0, 0, 4 * S(T * p)])},
    "head": {"rotation": cycle(4.0, 8, lambda p: [0, 6 * S(T * p), -4 * S(T * p)])},
    "rightArm": {"rotation": cycle(4.0, 8, lambda p: [0, 0, 6 + 4 * S(T * p)])},
    "leftArm": {"rotation": cycle(4.0, 8, lambda p: [0, 0, -6 + 4 * S(T * p)])},
    "antenna": {"rotation": cycle(4.0, 8, lambda p: [0, 0, 10 * S(2 * T * p)])},
}, loop=True)
anim("idle_hands_back", 5.0, {
    "rightArm": {"rotation": {0: [35, 0, 10]}},
    "leftArm": {"rotation": {0: [35, 0, -10]}},
    "head": {"rotation": {0: [0, 0, 0], 1.0: [0, 35, 0], 2.0: [0, 35, 0], 2.8: [-5, -35, 0], 3.8: [-5, -35, 0], 5.0: [0, 0, 0]}},
    "body": {"position": cycle(5.0, 10, lambda p: [0, 0.3 * S(2 * T * p), 0])},
}, loop=True)
anim("idle_arms_crossed", 4.0, {
    "rightArm": {"rotation": {0: [-60, 35, 20]}},
    "leftArm": {"rotation": {0: [-60, -35, -20]}},
    "rightLeg": {"rotation": {0: [0, 0, 0], 0.4: [-14, 0, 0], 0.6: [0, 0, 0], 1.0: [-14, 0, 0], 1.2: [0, 0, 0], 4.0: [0, 0, 0]}},
    "head": {"rotation": {0: [0, 0, 0], 1.5: [0, -10, 4], 3.0: [0, 8, -4], 4.0: [0, 0, 0]}},
}, loop=True)
anim("idle_bob", 2.0, {
    "head": {"rotation": cycle(2.0, 8, lambda p: [8 * max(0, S(2 * T * p)), 0, 5 * S(T * p)])},
    "body": {"position": cycle(2.0, 8, lambda p: [0, 0.5 * abs(S(2 * T * p)), 0])},
    "antenna": {"rotation": cycle(2.0, 8, lambda p: [-15 * S(2 * T * p), 0, 0])},
    "rightArm": {"rotation": cycle(2.0, 8, lambda p: [-10 * S(T * p), 0, 8])},
    "leftArm": {"rotation": cycle(2.0, 8, lambda p: [10 * S(T * p), 0, -8])},
}, loop=True)
anim("walk_skip", 0.7, {
    "rightLeg": {"rotation": cycle(0.7, 6, lambda p: [-40 * S(T * p), 0, 0])},
    "leftLeg": {"rotation": cycle(0.7, 6, lambda p: [40 * S(T * p), 0, 0])},
    "rightArm": {"rotation": cycle(0.7, 6, lambda p: [35 * S(T * p), 0, 12])},
    "leftArm": {"rotation": cycle(0.7, 6, lambda p: [-35 * S(T * p), 0, -12])},
    "root": {"position": cycle(0.7, 6, lambda p: [0, 1.6 * abs(S(T * p)), 0])},
    "antenna": {"rotation": cycle(0.7, 6, lambda p: [-20 * abs(S(T * p)), 0, 0])},
    "scarfTail": {"rotation": cycle(0.7, 6, lambda p: [25 + 10 * S(2 * T * p), 0, 0])},
}, loop=True)
anim("walk_swagger", 1.0, {
    "rightLeg": {"rotation": cycle(1.0, 8, lambda p: [-28 * S(T * p), 0, 0])},
    "leftLeg": {"rotation": cycle(1.0, 8, lambda p: [28 * S(T * p), 0, 0])},
    "rightArm": {"rotation": cycle(1.0, 8, lambda p: [30 * S(T * p), 0, 14])},
    "leftArm": {"rotation": cycle(1.0, 8, lambda p: [-30 * S(T * p), 0, -14])},
    "body": {"rotation": cycle(1.0, 8, lambda p: [0, 10 * S(T * p), 3 * S(T * p)])},
    "head": {"rotation": cycle(1.0, 8, lambda p: [0, -8 * S(T * p), -4 * S(T * p)])},
}, loop=True)
anim("walk_tiptoe", 1.2, {
    "rightLeg": {"rotation": cycle(1.2, 8, lambda p: [-22 * S(T * p), 0, 0])},
    "leftLeg": {"rotation": cycle(1.2, 8, lambda p: [22 * S(T * p), 0, 0])},
    "rightArm": {"rotation": {0: [-50, 0, 25]}},
    "leftArm": {"rotation": {0: [-50, 0, -25]}},
    "body": {"rotation": {0: [12, 0, 0]}},
    "head": {"rotation": cycle(1.2, 8, lambda p: [-6, 18 * S(T * p), 0])},
    "root": {"position": cycle(1.2, 8, lambda p: [0, 0.6 + 0.4 * abs(S(T * p)), 0])},
}, loop=True)
anim("run_ninja", 0.5, {
    "rightLeg": {"rotation": cycle(0.5, 6, lambda p: [-55 * S(T * p), 0, 0])},
    "leftLeg": {"rotation": cycle(0.5, 6, lambda p: [55 * S(T * p), 0, 0])},
    "rightArm": {"rotation": {0: [70, 0, 12]}},
    "leftArm": {"rotation": {0: [70, 0, -12]}},
    "body": {"rotation": {0: [25, 0, 0]}},
    "head": {"rotation": {0: [-22, 0, 0]}},
    "scarfTail": {"rotation": cycle(0.5, 6, lambda p: [70 + 12 * S(2 * T * p), 0, 0])},
    "root": {"position": cycle(0.5, 6, lambda p: [0, 0.8 * abs(S(T * p)), 0])},
}, loop=True)
anim("run_happy", 0.55, {
    "rightLeg": {"rotation": cycle(0.55, 6, lambda p: [-48 * S(T * p), 0, 0])},
    "leftLeg": {"rotation": cycle(0.55, 6, lambda p: [48 * S(T * p), 0, 0])},
    "rightArm": {"rotation": cycle(0.55, 6, lambda p: [0, 0, 150 + 20 * S(T * p)])},
    "leftArm": {"rotation": cycle(0.55, 6, lambda p: [0, 0, -150 + 20 * S(T * p)])},
    "root": {"position": cycle(0.55, 6, lambda p: [0, 1.2 * abs(S(T * p)), 0])},
    "antenna": {"rotation": cycle(0.55, 6, lambda p: [-25 * abs(S(T * p)), 0, 0])},
}, loop=True)
anim("lead", 0.6, {
    "rightLeg": {"rotation": cycle(0.6, 6, lambda p: [-45 * S(T * p), 0, 0])},
    "leftLeg": {"rotation": cycle(0.6, 6, lambda p: [45 * S(T * p), 0, 0])},
    "rightArm": {"rotation": cycle(0.6, 6, lambda p: [40 * S(T * p), 0, 8])},
    "leftArm": {"rotation": cycle(0.6, 6, lambda p: [-20, 0, -100 + 25 * S(2 * T * p)])},
    "head": {"rotation": {0: [0, -35, 0]}},
    "body": {"rotation": {0: [10, -10, 0]}},
    "root": {"position": cycle(0.6, 6, lambda p: [0, abs(S(T * p)), 0])},
}, loop=True)
anim("sit_swing", 3.0, {
    "body": {"position": {0: [0, -6, 0]}},
    "rightLeg": {"rotation": cycle(3.0, 12, lambda p: [-80 + 20 * S(2 * T * p), 0, 0]), "position": {0: [0, -6, 0]}},
    "leftLeg": {"rotation": cycle(3.0, 12, lambda p: [-80 - 20 * S(2 * T * p), 0, 0]), "position": {0: [0, -6, 0]}},
    "rightArm": {"rotation": {0: [-20, 0, 15]}},
    "leftArm": {"rotation": {0: [-20, 0, -15]}},
    "head": {"rotation": cycle(3.0, 6, lambda p: [5, 20 * S(T * p), 0])},
}, loop=True)

# ------------------------------------------------------------------ greetings
anim("hello_jump", 1.4, {
    "rightArm": {"rotation": wave_track(0.15, 1.3, 1, 160, -35, 3)},
    "leftArm": {"rotation": wave_track(0.15, 1.3, 1, -160, -35, 3)},
    "root": {"position": hop([(0.1, 0.45), (0.6, 0.95)], 4)},
    "antenna": {"rotation": {0: [0, 0, 0], 0.3: [-30, 0, 0], 0.5: [20, 0, 0], 0.8: [-30, 0, 0], 1.0: [20, 0, 0], 1.4: [0, 0, 0]}},
})
anim("hello_bow", 1.8, {
    "body": {"rotation": {0: [0, 0, 0], 0.3: [40, 0, 0], 0.8: [40, 0, 0], 1.1: [0, 0, 0]}},
    "rightArm": {"rotation": {0: [0, 0, 0], 0.3: [-80, 30, 0], 0.8: [-80, 30, 0], 1.1: [0, 0, 0]}},
    "leftArm": {"rotation": dict(wave_track(1.0, 1.8, 1, -150, -30, 2))},
    "head": {"rotation": {0: [0, 0, 0], 1.1: [0, 0, 0], 1.3: [0, 0, -10], 1.8: [0, 0, 0]}},
})
anim("hello_salute", 1.3, {
    "rightArm": {"rotation": {0: [0, 0, 0], 0.2: [-150, -20, 45], 0.9: [-150, -20, 45], 1.1: [-40, 0, 10], 1.3: [0, 0, 0]}},
    "root": {"position": hop([(0.0, 0.3)], 3)},
    "body": {"rotation": {0: [0, 0, 0], 0.3: [-6, 0, 0], 0.9: [-6, 0, 0], 1.3: [0, 0, 0]}},
    "head": {"rotation": {0: [0, 0, 0], 0.3: [-8, 0, 0], 0.9: [-8, 0, 0], 1.3: [0, 0, 0]}},
})
anim("hello_spin", 1.6, {
    "root": {"rotation": {0: [0, 0, 0], 0.5: [0, 360, 0]}, "position": hop([(0.0, 0.5)], 4)},
    "leftArm": {"rotation": wave_track(0.6, 1.6, 1, -165, -35, 2)},
    "rightArm": {"rotation": {0: [0, 0, 0], 0.25: [0, 0, 90], 0.5: [0, 0, 0], 0.7: [-30, 0, 15], 1.6: [0, 0, 0]}},
    "antenna": {"rotation": {0: [0, 0, 0], 0.25: [0, 0, 40], 0.5: [0, 0, -20], 0.8: [0, 0, 0]}},
})
anim("wave_both", 1.3, {
    "rightArm": {"rotation": wave_track(0.15, 1.2, 1, 150, -30, 3)},
    "leftArm": {"rotation": wave_track(0.15, 1.2, 1, -150, -30, 3)},
    "head": {"rotation": {0: [0, 0, 0], 0.3: [-8, 0, 6], 0.9: [-8, 0, -6], 1.3: [0, 0, 0]}},
})
anim("wave_tiny", 1.0, {
    "rightArm": {"rotation": {0: [0, 0, 0], 0.15: [-60, 0, 30], 0.3: [-60, 0, 50], 0.45: [-60, 0, 30], 0.6: [-60, 0, 50], 0.75: [-60, 0, 30], 1.0: [0, 0, 0]}},
    "head": {"rotation": {0: [0, 0, 0], 0.2: [6, 0, 10], 0.8: [6, 0, 10], 1.0: [0, 0, 0]}},
})

# ------------------------------------------------------------------ cheering and joy
anim("cheer_pump", 1.2, {
    "rightArm": {"rotation": {0: [0, 0, 0], 0.15: [-170, 0, 0], 0.3: [-130, 0, 0], 0.45: [-170, 0, 0], 0.6: [-130, 0, 0], 0.75: [-170, 0, 0], 1.2: [0, 0, 0]}},
    "leftArm": {"rotation": {0: [0, 0, 0], 0.2: [-40, 0, -20], 1.0: [-40, 0, -20], 1.2: [0, 0, 0]}},
    "root": {"rotation": {0: [0, 0, 0], 0.8: [0, 0, 0], 1.1: [0, 360, 0]}, "position": hop([(0.8, 1.1)], 4)},
})
anim("cheer_clap", 1.2, {
    "rightArm": {"rotation": {0: [0, 0, 0], 0.1: [-75, 30, 0], 0.2: [-75, -10, 0], 0.35: [-75, 30, 0], 0.5: [-75, -10, 0], 0.65: [-75, 30, 0], 0.8: [-75, -10, 0], 1.2: [0, 0, 0]}},
    "leftArm": {"rotation": {0: [0, 0, 0], 0.1: [-75, -30, 0], 0.2: [-75, 10, 0], 0.35: [-75, -30, 0], 0.5: [-75, 10, 0], 0.65: [-75, -30, 0], 0.8: [-75, 10, 0], 1.2: [0, 0, 0]}},
    "root": {"position": hop([(0.0, 0.25), (0.3, 0.55), (0.6, 0.85)], 2)},
})
anim("cheer_flip", 1.0, {
    "root": {"rotation": {0: [0, 0, 0], 0.15: [0, 0, 0], 0.7: [-360, 0, 0]}, "position": {0: [0, 0, 0], 0.15: [0, -1, 0], 0.4: [0, 10, 0], 0.7: [0, 0, 0], 0.8: [0, -1, 0], 1.0: [0, 0, 0]}},
    "rightArm": {"rotation": {0: [0, 0, 0], 0.15: [0, 0, 160], 0.4: [-120, 0, 30], 0.7: [0, 0, 150], 1.0: [0, 0, 0]}},
    "leftArm": {"rotation": {0: [0, 0, 0], 0.15: [0, 0, -160], 0.4: [-120, 0, -30], 0.7: [0, 0, -150], 1.0: [0, 0, 0]}},
    "rightLeg": {"rotation": {0: [0, 0, 0], 0.25: [-90, 0, 0], 0.55: [-90, 0, 0], 0.7: [0, 0, 0]}},
    "leftLeg": {"rotation": {0: [0, 0, 0], 0.25: [-90, 0, 0], 0.55: [-90, 0, 0], 0.7: [0, 0, 0]}},
})
anim("cheer_dance", 2.0, {
    "body": {"rotation": cycle(2.0, 8, lambda p: [0, 0, 12 * S(2 * T * p)])},
    "rightArm": {"rotation": cycle(2.0, 8, lambda p: [-90 + 30 * S(2 * T * p), 0, 40 + 30 * S(2 * T * p)])},
    "leftArm": {"rotation": cycle(2.0, 8, lambda p: [-90 - 30 * S(2 * T * p), 0, -40 + 30 * S(2 * T * p)])},
    "rightLeg": {"rotation": cycle(2.0, 8, lambda p: [-25 * max(0, S(2 * T * p)), 0, 0])},
    "leftLeg": {"rotation": cycle(2.0, 8, lambda p: [-25 * max(0, -S(2 * T * p)), 0, 0])},
    "head": {"rotation": cycle(2.0, 8, lambda p: [0, 0, -10 * S(2 * T * p)])},
    "antenna": {"rotation": cycle(2.0, 8, lambda p: [0, 0, 25 * S(4 * T * p)])},
})
anim("gift_hug", 1.6, {
    "rightArm": {"rotation": {0: [0, 0, 0], 0.2: [-70, 40, 0], 1.2: [-70, 40, 0], 1.6: [0, 0, 0]}},
    "leftArm": {"rotation": {0: [0, 0, 0], 0.2: [-70, -40, 0], 1.2: [-70, -40, 0], 1.6: [0, 0, 0]}},
    "body": {"rotation": cycle(1.6, 8, lambda p: [5, 0, 10 * S(2 * T * p)])},
    "root": {"position": hop([(0.2, 0.5), (0.6, 0.9), (1.0, 1.3)], 2)},
    "head": {"rotation": {0: [0, 0, 0], 0.3: [10, 0, 10], 1.2: [10, 0, -10], 1.6: [0, 0, 0]}},
})
anim("gift_spin", 1.4, {
    "root": {"rotation": {0: [0, 0, 0], 0.9: [0, 720, 0]}, "position": {0: [0, 0, 0], 0.45: [0, 2, 0], 0.9: [0, 0, 0]}},
    "rightArm": {"rotation": {0: [0, 0, 0], 0.2: [0, 0, 100], 0.9: [0, 0, 100], 1.4: [0, 0, 0]}},
    "leftArm": {"rotation": {0: [0, 0, 0], 0.2: [0, 0, -100], 0.9: [0, 0, -100], 1.4: [0, 0, 0]}},
    "antenna": {"rotation": {0: [0, 0, 0], 0.3: [0, 0, 45], 0.9: [0, 0, 45], 1.4: [0, 0, 0]}},
})
anim("laugh_belly", 1.6, {
    "rightArm": {"rotation": {0: [0, 0, 0], 0.2: [-40, 40, 10], 1.3: [-40, 40, 10], 1.6: [0, 0, 0]}},
    "leftArm": {"rotation": {0: [0, 0, 0], 0.2: [-40, -40, -10], 1.3: [-40, -40, -10], 1.6: [0, 0, 0]}},
    "body": {"rotation": {0: [0, 0, 0], 0.2: [-15, 0, 0], 0.3: [-10, 0, 0], 0.4: [-15, 0, 0], 0.5: [-10, 0, 0], 0.6: [-15, 0, 0], 0.8: [25, 0, 0], 0.9: [20, 0, 0], 1.0: [25, 0, 0], 1.1: [20, 0, 0], 1.6: [0, 0, 0]}},
    "head": {"rotation": {0: [0, 0, 0], 0.2: [-25, 0, 0], 0.7: [-25, 0, 0], 0.8: [10, 0, 0], 1.6: [0, 0, 0]}},
})
anim("laugh_point", 1.6, {
    "rightArm": {"rotation": {0: [0, 0, 0], 0.2: [-90, 0, 0], 0.9: [-90, 0, 0], 1.1: [-40, 40, 10], 1.6: [0, 0, 0]}},
    "leftArm": {"rotation": {0: [0, 0, 0], 0.3: [-40, -40, -10], 1.4: [-40, -40, -10], 1.6: [0, 0, 0]}},
    "body": {"rotation": cycle(1.6, 16, lambda p: [10 * abs(S(4 * T * p)) * (1 if p > 0.1 else 0), 0, 0])},
    "head": {"rotation": cycle(1.6, 16, lambda p: [-15 + 10 * abs(S(4 * T * p)), 0, 0])},
})

# ------------------------------------------------------------------ work: swings, tools, placing, crafting
anim("swing_side", 0.35, {"rightArm": {"rotation": {0: [-70, 60, 40], 0.18: [-70, -40, 0], 0.35: [0, 0, 0]}},
                          "body": {"rotation": {0: [0, 15, 0], 0.18: [0, -15, 0], 0.35: [0, 0, 0]}}})
anim("swing_big", 0.45, {"rightArm": {"rotation": {0: [0, 0, 0], 0.15: [-170, 0, 0], 0.3: [-30, 0, 0], 0.45: [0, 0, 0]}},
                         "leftArm": {"rotation": {0: [0, 0, 0], 0.15: [-160, 0, 0], 0.3: [-30, 0, 0], 0.45: [0, 0, 0]}},
                         "body": {"rotation": {0: [0, 0, 0], 0.15: [-10, 0, 0], 0.3: [15, 0, 0], 0.45: [0, 0, 0]}}})
anim("mine_a", 0.4, {"rightArm": {"rotation": {0: [-150, 0, 10], 0.2: [-40, 0, 0], 0.4: [-150, 0, 10]}},
                     "body": {"rotation": {0: [-5, 0, 0], 0.2: [12, 0, 0], 0.4: [-5, 0, 0]}}})
anim("mine_b", 0.45, {"rightArm": {"rotation": {0: [-160, 10, 0], 0.22: [-50, 0, 0], 0.45: [-160, 10, 0]}},
                      "leftArm": {"rotation": {0: [-150, -10, 0], 0.22: [-50, 0, 0], 0.45: [-150, -10, 0]}},
                      "body": {"rotation": {0: [-8, 0, 0], 0.22: [18, 0, 0], 0.45: [-8, 0, 0]}}})
anim("chop_a", 0.4, {"rightArm": {"rotation": {0: [-80, 70, 30], 0.2: [-80, -30, 0], 0.4: [-80, 70, 30]}},
                     "leftArm": {"rotation": {0: [-75, 50, -10], 0.2: [-75, -40, -10], 0.4: [-75, 50, -10]}},
                     "body": {"rotation": {0: [0, 25, 0], 0.2: [0, -20, 0], 0.4: [0, 25, 0]}}})
anim("chop_b", 0.45, {"rightArm": {"rotation": {0: [-140, 30, 30], 0.22: [-60, -20, 0], 0.45: [-140, 30, 30]}},
                      "body": {"rotation": {0: [-5, 15, 0], 0.22: [10, -10, 0], 0.45: [-5, 15, 0]}}})
anim("dig_a", 0.5, {"rightArm": {"rotation": {0: [-30, 0, 0], 0.2: [-70, 0, 0], 0.35: [-120, 0, 0], 0.5: [-30, 0, 0]}},
                    "leftArm": {"rotation": {0: [-40, 0, 0], 0.2: [-80, 0, 0], 0.35: [-110, 0, 0], 0.5: [-40, 0, 0]}},
                    "body": {"rotation": {0: [20, 0, 0], 0.2: [25, 0, 0], 0.35: [-5, 0, 0], 0.5: [20, 0, 0]}}})
anim("dig_b", 0.45, {"rightArm": {"rotation": {0: [-100, 0, 0], 0.2: [-30, 0, 0], 0.45: [-100, 0, 0]}},
                     "rightLeg": {"rotation": {0: [0, 0, 0], 0.15: [-25, 0, 0], 0.3: [0, 0, 0]}},
                     "body": {"rotation": {0: [5, 0, 0], 0.2: [20, 0, 0], 0.45: [5, 0, 0]}}})
anim("place_left", 0.35, {"leftArm": {"rotation": {0: [-110, 0, 0], 0.18: [-60, 0, 0], 0.35: [0, 0, 0]}}})
anim("place_crouch", 0.5, {"body": {"rotation": {0: [0, 0, 0], 0.2: [30, 0, 0], 0.5: [0, 0, 0]}},
                           "root": {"position": {0: [0, 0, 0], 0.2: [0, -2, 0], 0.5: [0, 0, 0]}},
                           "rightArm": {"rotation": {0: [0, 0, 0], 0.2: [-50, 0, 0], 0.3: [-35, 0, 0], 0.5: [0, 0, 0]}}})
anim("plant", 1.0, {"body": {"rotation": {0: [0, 0, 0], 0.2: [45, 0, 0], 0.8: [45, 0, 0], 1.0: [0, 0, 0]}},
                    "root": {"position": {0: [0, 0, 0], 0.2: [0, -3, 0], 0.8: [0, -3, 0], 1.0: [0, 0, 0]}},
                    "rightArm": {"rotation": {0: [0, 0, 0], 0.25: [-40, 0, 0], 0.4: [-25, 0, 0], 0.55: [-40, 0, 0], 0.7: [-25, 0, 0], 1.0: [0, 0, 0]}},
                    "leftArm": {"rotation": {0: [0, 0, 0], 0.3: [-30, 0, 0], 0.45: [-45, 0, 0], 0.6: [-30, 0, 0], 1.0: [0, 0, 0]}}})
anim("craft", 1.0, {"rightArm": {"rotation": {0: [-60, 0, 0], 0.12: [-110, 0, 0], 0.25: [-55, 0, 0], 0.37: [-110, 0, 0], 0.5: [-55, 0, 0], 0.62: [-110, 0, 0], 0.75: [-55, 0, 0], 1.0: [0, 0, 0]}},
                    "leftArm": {"rotation": {0: [-50, -20, 0], 0.9: [-50, -20, 0], 1.0: [0, 0, 0]}},
                    "head": {"rotation": {0: [20, 0, 0], 0.9: [20, 0, 0], 1.0: [0, 0, 0]}}})
anim("fish_cast", 1.2, {"rightArm": {"rotation": {0: [0, 0, 0], 0.3: [-170, 0, 0], 0.5: [-60, 0, 0], 1.2: [-50, 0, 0]}},
                        "body": {"rotation": {0: [0, 0, 0], 0.3: [-12, 0, 0], 0.5: [10, 0, 0], 1.2: [0, 0, 0]}}})
anim("eat_nom", 1.2, {"rightArm": {"rotation": {0: [0, 0, 0], 0.15: [-100, 25, 0], 1.0: [-100, 25, 0], 1.2: [0, 0, 0]}},
                      "leftArm": {"rotation": {0: [0, 0, 0], 0.15: [-100, -25, 0], 1.0: [-100, -25, 0], 1.2: [0, 0, 0]}},
                      "head": {"rotation": {0: [0, 0, 0], 0.2: [10, 0, 0], 0.3: [0, 0, 0], 0.4: [10, 0, 0], 0.5: [0, 0, 0], 0.6: [10, 0, 0], 0.7: [0, 0, 0], 0.8: [10, 0, 0], 1.2: [0, 0, 0]}},
                      "root": {"position": hop([(0.9, 1.2)], 2)}})

# ------------------------------------------------------------------ fighting
anim("attack_upper", 0.4, {"rightArm": {"rotation": {0: [20, 0, 10], 0.15: [-160, 0, 10], 0.4: [0, 0, 0]}},
                           "body": {"rotation": {0: [10, 0, 0], 0.15: [-12, 0, 0], 0.4: [0, 0, 0]}},
                           "root": {"position": hop([(0.05, 0.35)], 2)}})
anim("attack_spin", 0.5, {"root": {"rotation": {0: [0, 0, 0], 0.4: [0, -360, 0]}},
                          "rightArm": {"rotation": {0: [0, 0, 0], 0.1: [-90, 0, 80], 0.4: [-90, 0, 80], 0.5: [0, 0, 0]}}})
anim("hurt_a", 0.4, {"body": {"rotation": {0: [0, 0, 0], 0.08: [-20, 0, 5], 0.4: [0, 0, 0]}},
                     "head": {"rotation": {0: [0, 0, 0], 0.08: [-25, 10, 0], 0.4: [0, 0, 0]}},
                     "rightArm": {"rotation": {0: [0, 0, 0], 0.08: [-40, 0, 40], 0.4: [0, 0, 0]}},
                     "leftArm": {"rotation": {0: [0, 0, 0], 0.08: [-40, 0, -40], 0.4: [0, 0, 0]}}})
anim("hurt_b", 0.5, {"root": {"position": {0: [0, 0, 0], 0.1: [0, 0, 2], 0.5: [0, 0, 0]}},
                     "body": {"rotation": {0: [0, 0, 0], 0.1: [15, 0, -10], 0.5: [0, 0, 0]}},
                     "antenna": {"rotation": {0: [0, 0, 0], 0.1: [40, 0, 0], 0.25: [-30, 0, 0], 0.5: [0, 0, 0]}}})

# ------------------------------------------------------------------ jumps
anim("jump_tuck", 0.6, {"rightLeg": {"rotation": {0: [0, 0, 0], 0.15: [-60, 0, 0], 0.45: [-60, 0, 0], 0.6: [0, 0, 0]}},
                        "leftLeg": {"rotation": {0: [0, 0, 0], 0.15: [-60, 0, 0], 0.45: [-60, 0, 0], 0.6: [0, 0, 0]}},
                        "rightArm": {"rotation": {0: [0, 0, 0], 0.15: [0, 0, 60], 0.6: [0, 0, 0]}},
                        "leftArm": {"rotation": {0: [0, 0, 0], 0.15: [0, 0, -60], 0.6: [0, 0, 0]}}})
anim("jump_star", 0.6, {"rightArm": {"rotation": {0: [0, 0, 0], 0.15: [0, 0, 140], 0.6: [0, 0, 0]}},
                        "leftArm": {"rotation": {0: [0, 0, 0], 0.15: [0, 0, -140], 0.6: [0, 0, 0]}},
                        "rightLeg": {"rotation": {0: [0, 0, 0], 0.15: [0, 0, 25], 0.5: [0, 0, 0]}},
                        "leftLeg": {"rotation": {0: [0, 0, 0], 0.15: [0, 0, -25], 0.5: [0, 0, 0]}}})

# ------------------------------------------------------------------ moods: refusing, sulking, thinking, yes and no
anim("refuse_cross", 1.6, {"rightArm": {"rotation": {0: [0, 0, 0], 0.2: [-60, 35, 20], 1.4: [-60, 35, 20], 1.6: [0, 0, 0]}},
                           "leftArm": {"rotation": {0: [0, 0, 0], 0.2: [-60, -35, -20], 1.4: [-60, -35, -20], 1.6: [0, 0, 0]}},
                           "head": {"rotation": {0: [0, 0, 0], 0.3: [-8, 25, 0], 0.5: [-8, -25, 0], 0.7: [-8, 25, 0], 0.9: [-8, -25, 0], 1.1: [-12, 0, 0], 1.6: [0, 0, 0]}}})
anim("refuse_hand", 1.2, {"rightArm": {"rotation": {0: [0, 0, 0], 0.2: [-90, 0, 0], 1.0: [-90, 0, 0], 1.2: [0, 0, 0]}},
                          "body": {"rotation": {0: [0, 0, 0], 0.2: [0, 30, 0], 1.0: [0, 30, 0], 1.2: [0, 0, 0]}},
                          "head": {"rotation": {0: [0, 0, 0], 0.2: [-15, -40, 0], 1.0: [-15, -40, 0], 1.2: [0, 0, 0]}}})
anim("grumble", 1.6, {"rightArm": {"rotation": {0: [0, 0, 0], 0.2: [-20, 0, -30], 1.4: [-20, 0, -30], 1.6: [0, 0, 0]}},
                      "leftArm": {"rotation": {0: [0, 0, 0], 0.2: [-20, 0, 30], 1.4: [-20, 0, 30], 1.6: [0, 0, 0]}},
                      "rightLeg": {"rotation": {0: [0, 0, 0], 0.3: [-30, 0, 0], 0.45: [0, 0, 0], 0.75: [-30, 0, 0], 0.9: [0, 0, 0]}},
                      "head": {"rotation": {0: [0, 0, 0], 0.3: [15, 0, 8], 1.3: [15, 0, -8], 1.6: [0, 0, 0]}},
                      "antenna": {"rotation": {0: [0, 0, 0], 0.3: [50, 0, 0], 1.3: [50, 0, 0], 1.6: [0, 0, 0]}}})
anim("sulk_turn", 2.0, {"root": {"rotation": {0: [0, 0, 0], 0.4: [0, 150, 0], 1.6: [0, 150, 0], 2.0: [0, 0, 0]}},
                        "head": {"rotation": {0: [0, 0, 0], 0.4: [25, 0, 0], 1.0: [25, -30, 0], 1.3: [25, 0, 0], 2.0: [0, 0, 0]}},
                        "rightArm": {"rotation": {0: [0, 0, 0], 0.4: [-60, 35, 20], 1.6: [-60, 35, 20], 2.0: [0, 0, 0]}},
                        "leftArm": {"rotation": {0: [0, 0, 0], 0.4: [-60, -35, -20], 1.6: [-60, -35, -20], 2.0: [0, 0, 0]}}})
anim("sulk_pout", 1.8, {"body": {"rotation": {0: [0, 0, 0], 0.3: [15, 0, 0], 1.5: [15, 0, 0], 1.8: [0, 0, 0]}},
                        "head": {"rotation": {0: [0, 0, 0], 0.3: [30, 20, 0], 1.5: [30, 20, 0], 1.8: [0, 0, 0]}},
                        "rightLeg": {"rotation": {0: [0, 0, 0], 0.5: [-20, 0, 0], 0.8: [0, 0, 0], 1.1: [-20, 0, 0], 1.4: [0, 0, 0]}},
                        "antenna": {"rotation": {0: [0, 0, 0], 0.3: [70, 0, 0], 1.5: [70, 0, 0], 1.8: [0, 0, 0]}}})
anim("think", 2.0, {"rightArm": {"rotation": {0: [0, 0, 0], 0.3: [-120, 30, 0], 1.7: [-120, 30, 0], 2.0: [0, 0, 0]}},
                    "leftArm": {"rotation": {0: [0, 0, 0], 0.3: [-50, -40, 0], 1.7: [-50, -40, 0], 2.0: [0, 0, 0]}},
                    "head": {"rotation": {0: [0, 0, 0], 0.3: [-15, 15, 10], 1.0: [-15, -15, -5], 1.7: [-15, 10, 10], 2.0: [0, 0, 0]}},
                    "antenna": {"rotation": cycle(2.0, 8, lambda p: [0, 0, 25 * S(2 * T * p)])}})
anim("yes_nod", 1.0, {"head": {"rotation": {0: [0, 0, 0], 0.15: [20, 0, 0], 0.3: [-5, 0, 0], 0.45: [20, 0, 0], 0.6: [-5, 0, 0], 1.0: [0, 0, 0]}},
                      "rightArm": {"rotation": {0: [0, 0, 0], 0.2: [-80, 0, 20], 0.8: [-80, 0, 20], 1.0: [0, 0, 0]}}})
anim("yes_thumbs", 1.0, {"rightArm": {"rotation": {0: [0, 0, 0], 0.2: [-90, -20, 0], 0.8: [-90, -20, 0], 1.0: [0, 0, 0]}},
                         "leftArm": {"rotation": {0: [0, 0, 0], 0.2: [-90, 20, 0], 0.8: [-90, 20, 0], 1.0: [0, 0, 0]}},
                         "root": {"position": hop([(0.0, 0.3)], 2)}, "head": {"rotation": {0: [0, 0, 0], 0.3: [0, 0, 10], 0.8: [0, 0, 10], 1.0: [0, 0, 0]}}})
anim("no_shake", 1.0, {"head": {"rotation": {0: [0, 0, 0], 0.15: [0, 30, 0], 0.3: [0, -30, 0], 0.45: [0, 30, 0], 0.6: [0, -30, 0], 1.0: [0, 0, 0]}},
                       "rightArm": {"rotation": {0: [0, 0, 0], 0.2: [-80, 0, 0], 0.35: [-80, 30, 0], 0.5: [-80, -10, 0], 0.65: [-80, 30, 0], 1.0: [0, 0, 0]}}})
anim("point", 1.2, {"rightArm": {"rotation": {0: [0, 0, 0], 0.2: [-95, 0, 0], 1.0: [-95, 0, 0], 1.2: [0, 0, 0]}},
                    "head": {"rotation": {0: [0, 0, 0], 0.2: [-5, 0, 0], 0.6: [-5, 40, 0], 0.9: [-5, 0, 0], 1.2: [0, 0, 0]}}})
anim("beckon", 1.4, {"leftArm": {"rotation": {0: [0, 0, 0], 0.2: [-90, 0, 0], 0.4: [-130, 0, 0], 0.6: [-90, 0, 0], 0.8: [-130, 0, 0], 1.0: [-90, 0, 0], 1.4: [0, 0, 0]}},
                     "head": {"rotation": {0: [0, 0, 0], 0.2: [0, 0, 10], 1.2: [0, 0, 10], 1.4: [0, 0, 0]}}})
anim("bow", 1.2, {"body": {"rotation": {0: [0, 0, 0], 0.3: [50, 0, 0], 0.8: [50, 0, 0], 1.2: [0, 0, 0]}},
                  "rightArm": {"rotation": {0: [0, 0, 0], 0.3: [-60, 40, 0], 0.8: [-60, 40, 0], 1.2: [0, 0, 0]}},
                  "leftArm": {"rotation": {0: [0, 0, 0], 0.3: [40, 0, -10], 0.8: [40, 0, -10], 1.2: [0, 0, 0]}}})
anim("scared", 1.6, {"root": {"position": {0: [0, 0, 0], 0.15: [0, 3, 1], 0.35: [0, -1, 2], 1.6: [0, 0, 0]}},
                     "rightArm": {"rotation": {0: [0, 0, 0], 0.2: [-140, 30, 20], 1.3: [-140, 30, 20], 1.6: [0, 0, 0]}},
                     "leftArm": {"rotation": {0: [0, 0, 0], 0.2: [-140, -30, -20], 1.3: [-140, -30, -20], 1.6: [0, 0, 0]}},
                     "body": {"rotation": cycle(1.6, 16, lambda p: [10, 0, 4 * S(8 * T * p) if 0.1 < p < 0.85 else 0])},
                     "antenna": {"rotation": {0: [0, 0, 0], 0.15: [-60, 0, 0], 1.3: [-50, 0, 0], 1.6: [0, 0, 0]}}})

# ------------------------------------------------------------------ cheeky: pranks, teasing
anim("boo", 1.0, {"root": {"position": {0: [0, 0, 0], 0.15: [0, 4, -4], 0.35: [0, 0, -5], 1.0: [0, 0, 0]}},
                  "rightArm": {"rotation": {0: [0, 0, 0], 0.15: [-150, 0, 40], 0.7: [-150, 0, 40], 1.0: [0, 0, 0]}},
                  "leftArm": {"rotation": {0: [0, 0, 0], 0.15: [-150, 0, -40], 0.7: [-150, 0, -40], 1.0: [0, 0, 0]}},
                  "head": {"rotation": {0: [0, 0, 0], 0.15: [-20, 0, 0], 0.7: [-20, 0, 0], 1.0: [0, 0, 0]}},
                  "antenna": {"rotation": {0: [0, 0, 0], 0.15: [-70, 0, 0], 0.7: [-70, 0, 0], 1.0: [0, 0, 0]}}})
anim("giggle", 1.4, {"rightArm": {"rotation": {0: [0, 0, 0], 0.2: [-140, 30, 0], 1.2: [-140, 30, 0], 1.4: [0, 0, 0]}},
                     "leftArm": {"rotation": {0: [0, 0, 0], 0.2: [-140, -30, 0], 1.2: [-140, -30, 0], 1.4: [0, 0, 0]}},
                     "body": {"rotation": cycle(1.4, 14, lambda p: [8, 0, 5 * S(6 * T * p) if 0.1 < p < 0.85 else 0])},
                     "head": {"rotation": {0: [0, 0, 0], 0.2: [15, 0, 0], 1.2: [15, 0, 0], 1.4: [0, 0, 0]}}})
anim("beg", 1.6, {"rightArm": {"rotation": {0: [0, 0, 0], 0.2: [-110, 25, 0], 1.4: [-110, 25, 0], 1.6: [0, 0, 0]}},
                  "leftArm": {"rotation": {0: [0, 0, 0], 0.2: [-110, -25, 0], 1.4: [-110, -25, 0], 1.6: [0, 0, 0]}},
                  "root": {"position": hop([(0.2, 0.45), (0.55, 0.8), (0.9, 1.15)], 2)},
                  "head": {"rotation": {0: [0, 0, 0], 0.2: [-15, 0, 15], 1.4: [-15, 0, 15], 1.6: [0, 0, 0]}},
                  "antenna": {"rotation": cycle(1.6, 8, lambda p: [0, 0, 20 * S(2 * T * p)])}})
anim("raspberry", 1.4, {"rightArm": {"rotation": {0: [0, 0, 0], 0.2: [-160, 0, 60], 1.2: [-160, 0, 60], 1.4: [0, 0, 0]}},
                        "leftArm": {"rotation": {0: [0, 0, 0], 0.2: [-160, 0, -60], 1.2: [-160, 0, -60], 1.4: [0, 0, 0]}},
                        "head": {"rotation": {0: [0, 0, 0], 0.3: [0, 20, 10], 0.5: [0, -20, -10], 0.7: [0, 20, 10], 0.9: [0, -20, -10], 1.4: [0, 0, 0]}},
                        "body": {"rotation": {0: [0, 0, 0], 0.3: [0, 0, 6], 0.5: [0, 0, -6], 0.7: [0, 0, 6], 0.9: [0, 0, -6], 1.4: [0, 0, 0]}}})
anim("come_at_me", 1.4, {"rightArm": {"rotation": {0: [0, 0, 0], 0.2: [-80, 0, 20], 0.4: [-120, 0, 20], 0.6: [-80, 0, 20], 0.8: [-120, 0, 20], 1.4: [0, 0, 0]}},
                         "leftArm": {"rotation": {0: [0, 0, 0], 0.2: [-80, 0, -20], 0.4: [-120, 0, -20], 0.6: [-80, 0, -20], 0.8: [-120, 0, -20], 1.4: [0, 0, 0]}},
                         "rightLeg": {"rotation": {0: [0, 0, 0], 0.2: [-15, 0, 10], 1.2: [-15, 0, 10], 1.4: [0, 0, 0]}},
                         "body": {"rotation": {0: [0, 0, 0], 0.2: [-10, 0, 0], 1.2: [-10, 0, 0], 1.4: [0, 0, 0]}}})
anim("moonwalk", 2.4, {"root": {"position": {0: [0, 0, 0], 1.2: [0, 0, -6], 2.4: [0, 0, 0]}, "rotation": {0: [0, 0, 0], 1.2: [0, 0, 0], 1.6: [0, 360, 0], 2.4: [0, 360, 0]}},
                       "rightLeg": {"rotation": cycle(1.2, 6, lambda p: [15 * S(T * p), 0, 0])},
                       "leftLeg": {"rotation": cycle(1.2, 6, lambda p: [-15 * S(T * p), 0, 0])},
                       "rightArm": {"rotation": cycle(1.2, 6, lambda p: [-20 * S(T * p), 0, 10])},
                       "body": {"rotation": {0: [0, 0, 0], 0.2: [-8, 0, 0], 1.2: [-8, 0, 0], 1.6: [0, 0, 0]}},
                       "head": {"rotation": {0: [0, 0, 0], 0.3: [10, 0, 0], 1.2: [10, 0, 0], 1.6: [0, 0, 0]}}})

# ------------------------------------------------------------------ fidgets (when it stands around)
anim("stretch", 2.0, {"rightArm": {"rotation": {0: [0, 0, 0], 0.4: [0, 0, 175], 1.4: [0, 0, 170], 2.0: [0, 0, 0]}},
                      "leftArm": {"rotation": {0: [0, 0, 0], 0.4: [0, 0, -175], 1.4: [0, 0, -170], 2.0: [0, 0, 0]}},
                      "body": {"rotation": {0: [0, 0, 0], 0.5: [-10, 0, 0], 0.9: [-10, 0, 12], 1.3: [-10, 0, -12], 2.0: [0, 0, 0]}},
                      "root": {"position": {0: [0, 0, 0], 0.5: [0, 1, 0], 1.4: [0, 1, 0], 2.0: [0, 0, 0]}}})
anim("yawn", 2.0, {"rightArm": {"rotation": {0: [0, 0, 0], 0.4: [-130, 25, 0], 1.4: [-130, 25, 0], 2.0: [0, 0, 0]}},
                   "head": {"rotation": {0: [0, 0, 0], 0.4: [-25, 0, 0], 1.4: [-25, 0, 0], 1.7: [10, 0, 0], 2.0: [0, 0, 0]}},
                   "leftArm": {"rotation": {0: [0, 0, 0], 0.5: [0, 0, -40], 1.3: [0, 0, -40], 2.0: [0, 0, 0]}},
                   "antenna": {"rotation": {0: [0, 0, 0], 1.5: [40, 0, 0], 2.0: [0, 0, 0]}}})
anim("scratch_head", 1.6, {"rightArm": {"rotation": {0: [0, 0, 0], 0.25: [-160, 0, 30], 0.4: [-160, 15, 35], 0.55: [-160, -5, 30], 0.7: [-160, 15, 35], 0.85: [-160, -5, 30], 1.0: [-160, 15, 35], 1.6: [0, 0, 0]}},
                           "head": {"rotation": {0: [0, 0, 0], 0.3: [5, 0, -12], 1.2: [5, 0, -12], 1.6: [0, 0, 0]}}})
anim("look_around", 2.4, {"head": {"rotation": {0: [0, 0, 0], 0.4: [0, 60, 0], 0.9: [0, 60, 0], 1.3: [-10, -60, 0], 1.8: [-10, -60, 0], 2.4: [0, 0, 0]}},
                          "body": {"rotation": {0: [0, 0, 0], 0.4: [0, 15, 0], 0.9: [0, 15, 0], 1.3: [0, -15, 0], 1.8: [0, -15, 0], 2.4: [0, 0, 0]}},
                          "rightArm": {"rotation": {0: [0, 0, 0], 0.4: [-150, 30, 0], 2.0: [-150, 30, 0], 2.4: [0, 0, 0]}}})
anim("check_backpack", 2.0, {"body": {"rotation": {0: [0, 0, 0], 0.3: [0, 40, 0], 1.6: [0, 40, 0], 2.0: [0, 0, 0]}},
                             "head": {"rotation": {0: [0, 0, 0], 0.3: [15, 60, 0], 1.6: [15, 60, 0], 2.0: [0, 0, 0]}},
                             "leftArm": {"rotation": {0: [0, 0, 0], 0.3: [40, 0, -20], 0.6: [60, 0, -10], 0.9: [40, 0, -20], 1.2: [60, 0, -10], 2.0: [0, 0, 0]}},
                             "backpack": {"rotation": {0: [0, 0, 0], 0.6: [-8, 0, 0], 0.9: [0, 0, 0], 1.2: [-8, 0, 0], 1.5: [0, 0, 0]}}})
anim("shrug", 1.2, {"rightArm": {"rotation": {0: [0, 0, 0], 0.25: [-40, 0, 50], 0.8: [-40, 0, 50], 1.2: [0, 0, 0]}},
                    "leftArm": {"rotation": {0: [0, 0, 0], 0.25: [-40, 0, -50], 0.8: [-40, 0, -50], 1.2: [0, 0, 0]}},
                    "head": {"rotation": {0: [0, 0, 0], 0.25: [0, 0, 15], 0.8: [0, 0, 15], 1.2: [0, 0, 0]}},
                    "body": {"position": {0: [0, 0, 0], 0.25: [0, 0.6, 0], 0.8: [0, 0.6, 0], 1.2: [0, 0, 0]}}})
anim("kick_pebble", 1.4, {"rightLeg": {"rotation": {0: [0, 0, 0], 0.3: [25, 0, 0], 0.45: [-60, 0, 0], 0.7: [0, 0, 0]}},
                          "head": {"rotation": {0: [0, 0, 0], 0.2: [30, 0, 0], 0.5: [-10, 0, 0], 1.0: [-15, 0, 0], 1.4: [0, 0, 0]}},
                          "rightArm": {"rotation": {0: [0, 0, 0], 0.45: [20, 0, 15], 0.9: [0, 0, 0]}},
                          "leftArm": {"rotation": {0: [0, 0, 0], 0.45: [-20, 0, -15], 0.9: [0, 0, 0]}}})
anim("sneeze", 1.4, {"head": {"rotation": {0: [0, 0, 0], 0.3: [-20, 0, 0], 0.6: [-30, 0, 0], 0.7: [35, 0, 0], 0.9: [5, 0, 0], 1.4: [0, 0, 0]}},
                     "body": {"rotation": {0: [0, 0, 0], 0.6: [-12, 0, 0], 0.7: [20, 0, 0], 1.0: [0, 0, 0]}},
                     "antenna": {"rotation": {0: [0, 0, 0], 0.7: [-60, 0, 0], 0.85: [40, 0, 0], 1.0: [-20, 0, 0], 1.2: [0, 0, 0]}},
                     "rightArm": {"rotation": {0: [0, 0, 0], 0.5: [-110, 30, 0], 0.9: [-110, 30, 0], 1.4: [0, 0, 0]}}})
anim("antenna_wiggle", 1.2, {"antenna": {"rotation": cycle(1.2, 12, lambda p: [10 * S(2 * T * p), 0, 35 * S(6 * T * p) * (1 - p)])},
                             "head": {"rotation": {0: [0, 0, 0], 0.2: [-15, 0, 0], 1.0: [-15, 0, 0], 1.2: [0, 0, 0]}}})
anim("spin", 0.8, {"root": {"rotation": {0: [0, 0, 0], 0.6: [0, 360, 0]}, "position": hop([(0.0, 0.6)], 2)},
                   "rightArm": {"rotation": {0: [0, 0, 0], 0.3: [0, 0, 80], 0.8: [0, 0, 0]}},
                   "leftArm": {"rotation": {0: [0, 0, 0], 0.3: [0, 0, -80], 0.8: [0, 0, 0]}}})
anim("flex", 1.6, {"rightArm": {"rotation": {0: [0, 0, 0], 0.25: [-20, 0, 90], 0.4: [-20, 60, 90], 1.3: [-20, 60, 90], 1.6: [0, 0, 0]}},
                   "leftArm": {"rotation": {0: [0, 0, 0], 0.25: [-20, 0, -90], 0.4: [-20, -60, -90], 1.3: [-20, -60, -90], 1.6: [0, 0, 0]}},
                   "body": {"rotation": {0: [0, 0, 0], 0.4: [-8, 0, 0], 0.8: [-8, 15, 0], 1.1: [-8, -15, 0], 1.6: [0, 0, 0]}},
                   "head": {"rotation": {0: [0, 0, 0], 0.4: [-10, 0, 0], 1.3: [-10, 0, 0], 1.6: [0, 0, 0]}}})
anim("air_guitar", 2.0, {"leftArm": {"rotation": {0: [0, 0, 0], 0.2: [-70, -40, -20], 1.8: [-70, -40, -20], 2.0: [0, 0, 0]}},
                         "rightArm": {"rotation": {**{0: [0, 0, 0], 0.2: [-40, 30, 0]}, **{0.2 + 0.15 * i: [-40 + (25 if i % 2 else 0), 30, 0] for i in range(1, 11)}, 2.0: [0, 0, 0]}},
                         "head": {"rotation": cycle(2.0, 10, lambda p: [15 * abs(S(5 * T * p)), 0, 0])},
                         "rightLeg": {"rotation": {0: [0, 0, 0], 0.3: [-15, 0, 15], 1.7: [-15, 0, 15], 2.0: [0, 0, 0]}}})
anim("juggle", 2.0, {"rightArm": {"rotation": cycle(2.0, 10, lambda p: [-70 - 25 * max(0, S(4 * T * p)) if 0.05 < p < 0.95 else 0, 0, 10])},
                     "leftArm": {"rotation": cycle(2.0, 10, lambda p: [-70 - 25 * max(0, -S(4 * T * p)) if 0.05 < p < 0.95 else 0, 0, -10])},
                     "head": {"rotation": cycle(2.0, 10, lambda p: [-25 if 0.05 < p < 0.95 else 0, 0, 0])}})
anim("peekaboo", 1.8, {"rightArm": {"rotation": {0: [0, 0, 0], 0.2: [-150, 35, 0], 1.0: [-150, 35, 0], 1.15: [-150, 0, 60], 1.5: [-150, 0, 60], 1.8: [0, 0, 0]}},
                       "leftArm": {"rotation": {0: [0, 0, 0], 0.2: [-150, -35, 0], 1.0: [-150, -35, 0], 1.15: [-150, 0, -60], 1.5: [-150, 0, -60], 1.8: [0, 0, 0]}},
                       "root": {"position": hop([(1.0, 1.3)], 3)}})
anim("yoga", 2.6, {"rightLeg": {"rotation": {0: [0, 0, 0], 0.4: [0, 0, 70], 2.2: [0, 0, 70], 2.6: [0, 0, 0]}},
                   "rightArm": {"rotation": {0: [0, 0, 0], 0.5: [0, 0, 175], 2.2: [0, 0, 175], 2.6: [0, 0, 0]}},
                   "leftArm": {"rotation": {0: [0, 0, 0], 0.5: [0, 0, -175], 2.2: [0, 0, -175], 2.6: [0, 0, 0]}},
                   "body": {"rotation": cycle(2.6, 8, lambda p: [0, 0, 3 * S(2 * T * p)])}})
anim("salute_quick", 0.9, {"rightArm": {"rotation": {0: [0, 0, 0], 0.15: [-150, -20, 45], 0.6: [-150, -20, 45], 0.9: [0, 0, 0]}}})
anim("tap_foot", 1.6, {"rightLeg": {"rotation": {0: [0, 0, 0], 0.2: [-15, 0, 0], 0.35: [0, 0, 0], 0.55: [-15, 0, 0], 0.7: [0, 0, 0], 0.9: [-15, 0, 0], 1.05: [0, 0, 0], 1.25: [-15, 0, 0], 1.4: [0, 0, 0]}},
                       "rightArm": {"rotation": {0: [0, 0, 0], 0.2: [-20, 0, -30], 1.4: [-20, 0, -30], 1.6: [0, 0, 0]}},
                       "leftArm": {"rotation": {0: [0, 0, 0], 0.2: [-20, 0, 30], 1.4: [-20, 0, 30], 1.6: [0, 0, 0]}},
                       "head": {"rotation": {0: [0, 0, 0], 0.3: [-5, 20, 0], 1.3: [-5, 20, 0], 1.6: [0, 0, 0]}}})


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "."
    p = os.path.join(root, PATH)
    d = json.load(open(p, encoding="utf-8"))
    d["animations"].update(NEW)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(len(NEW), "animations written,", len(d["animations"]), "in the file")


if __name__ == "__main__":
    main()
