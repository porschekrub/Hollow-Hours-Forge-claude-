"""Pictures for the spells, the elements, the Grimoire and the Focus: a lit glyph on a dark disc in the colour of its element."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = f"{HERE}/../addon/RP/textures/items/rw"; N = 256
C = dict(fire=((60, 12, 10), (214, 62, 22), (255, 170, 60), (255, 244, 190)), water=((8, 24, 62), (28, 96, 196), (90, 190, 255), (225, 248, 255)), wind=((10, 48, 44), (40, 150, 128), (150, 240, 200), (240, 255, 246)), earth=((44, 26, 14), (150, 92, 42), (226, 172, 92), (255, 240, 196)), dark=((18, 8, 36), (92, 34, 160), (186, 96, 255), (246, 220, 255)))
pol = lambda a, r, c=(128, 128): (c[0] + r * math.sin(math.radians(a)), c[1] - r * math.cos(math.radians(a)))


class G:
    def __init__(s): s.m = Image.new("L", (N, N), 0); s.d = ImageDraw.Draw(s.m)
    def poly(s, *p, v=255): s.d.polygon([tuple(q) for q in p], fill=v); return s
    def dot(s, x, y, r, v=255, ry=None): ry = ry or r; s.d.ellipse((x - r, y - ry, x + r, y + ry), fill=v); return s
    def line(s, p, w=12, v=255, taper=False):
        for i, (a, b) in enumerate(zip(p, p[1:])):
            k = w * (1 - .8 * i / len(p)) if taper else w; s.d.line([tuple(a), tuple(b)], fill=v, width=max(2, int(k))); s.d.ellipse((b[0] - k / 2, b[1] - k / 2, b[0] + k / 2, b[1] + k / 2), fill=v)
        return s
    def spiral(s, c, r0, r1, a0, turns, w, v=255, taper=True): n = 40; return s.line([pol(a0 + turns * 360 * i / n, r0 + (r1 - r0) * i / n, c) for i in range(n + 1)], w, v, taper)
    def flame(s, x, y, k=1, v=255):
        pts = [(0, -78), (20, -46), (40, -22), (46, 14), (34, 44), (0, 58), (-34, 44), (-46, 12), (-34, -14), (-26, 6), (-16, -30)]; s.poly(*[(x + a * k, y + b * k) for a, b in pts], v=v); s.d.ellipse((x - 42 * k, y - 20 * k, x + 42 * k, y + 58 * k), fill=v); return s
    def drop(s, x, y, k=1, v=255): s.poly((x, y - 70 * k), (x + 32 * k, y - 6 * k), (x - 32 * k, y - 6 * k), v=v); return s.dot(x, y + 14 * k, 38 * k, v)
    def shard(s, a, r0, r1, w, c=(128, 128), v=255): return s.poly(pol(a, r1, c), pol(a + 90, w, pol(a, (r0 + r1) * .45, c)), pol(a, r0, c), pol(a - 90, w, pol(a, (r0 + r1) * .45, c)), v=v)


def glyph(id):
    g = G(); hole = lambda x, y, r, ry=None: g.dot(x, y, r, 0, ry)
    if id == "firebolt": g.flame(146, 112, .72); [g.line([(112 - i * 12, 150 + i * 14), (70 - i * 4, 192 + i * 6)], 12 - i * 2, 220) for i in (0, 1)]; hole(146, 132, 14)
    elif id == "flame_wave": [g.flame(x, y, k) for x, y, k in ((72, 158, .62), (128, 128, .95), (184, 158, .62))]
    elif id == "blazing_step": g.poly((150, 52), (196, 100), (160, 104), (172, 150), (128, 112), (98, 120)); [g.flame(76 + i * 34, 178 - i * 6, .42 + i * .06) for i in range(3)]
    elif id == "ember_ward": g.d.ellipse((60, 60, 196, 196), outline=255, width=12); [g.flame(*pol(a, 68), .36) for a in (0, 90, 180, 270)]; g.dot(128, 128, 22)
    elif id == "meteor": g.dot(108, 156, 42); [g.line([(128 + i * 10, 124 + i * 16), (196 + i * 4, 50 + i * 26)], 16 - i * 3, taper=False) for i in (-1, 0, 1)]; hole(96, 148, 10); hole(118, 168, 7)
    elif id == "inferno": [g.flame(*pol(a, 40), .7) for a in (-70, 70, 0)]; g.flame(128, 128, 1.1); g.flame(128, 150, .5, 0)
    elif id == "water_lance": g.line([(64, 192), (150, 106)], 16); g.poly((204, 52), (176, 128), (128, 80)); g.drop(90, 92, .36); g.drop(172, 174, .36)
    elif id == "tidal_push": [g.line([(44 + 168 * t, 92 + i * 42 + 16 * math.sin(t * 9 + i)) for t in np.linspace(0, 1, 24)], 16) for i in range(3)]; g.spiral((168, 86), 6, 34, 0, 1.1, 12)
    elif id == "healing_spring": g.drop(128, 128, 1.15); g.d.rectangle((118, 112, 138, 176), fill=0); g.d.rectangle((96, 134, 160, 154), fill=0)
    elif id == "bubble_prison": g.d.ellipse((52, 52, 204, 204), outline=255, width=12); g.line([(84, 110), (98, 86), (120, 74)], 10); g.dot(128, 118, 20); g.poly((100, 180), (156, 180), (146, 140), (110, 140))
    elif id == "whirlpool": [g.spiral((128, 128), 10, 84, a, .8, 18) for a in (0, 120, 240)]
    elif id == "leviathan": g.line([(60 + i * 3.4, 176 - 40 * math.sin(i * .17) - i * 1.2) for i in range(34)], 30); g.poly((150, 96), (214, 66), (204, 112), (226, 126), (160, 142)); g.dot(186, 92, 7, 0); g.poly((96, 130), (88, 92), (116, 118))
    elif id == "gale_blades": [g.poly(*[pol(a + t * 1.0, 84 - abs(t) * .1, (70 + i * 34, 128)) for t in range(-50, 51, 10)], *[pol(a + t * 1.0, 66 - abs(t) * -.25, (70 + i * 34, 128)) for t in range(50, -51, -10)]) for i, a in ((-1, 90), (0, 90), (1, 90))]
    elif id == "updraft": [g.poly((128, 48 + i * 48), (188, 108 + i * 48), (164, 108 + i * 48), (128, 76 + i * 48), (92, 108 + i * 48), (68, 108 + i * 48)) for i in range(3)]
    elif id == "wind_step": g.poly((212, 128), (140, 72), (140, 106), (96, 106), (96, 150), (140, 150), (140, 184)); [g.line([(44 + i * 6, 100 + i * 28), (80, 100 + i * 28)], 11) for i in range(3)]
    elif id == "cyclone": [g.d.arc((128 - r, y - 16, 128 + r, y + 16), 20, 340, fill=255, width=12) for y, r in ((66, 74), (98, 58), (130, 42), (160, 28), (188, 14))]
    elif id == "feather_veil": g.poly((196, 48), (206, 96), (168, 156), (96, 188), (92, 150), (128, 92)); g.line([(58, 206), (188, 66)], 9, 0); g.line([(58, 206), (100, 162)], 10); [g.line([(120 + i * 20, 138 - i * 22), (158 + i * 12, 150 - i * 26)], 6, 0) for i in range(3)]
    elif id == "storm_eye": g.spiral((128, 128), 46, 88, 0, .45, 16); g.spiral((128, 128), 46, 88, 180, .45, 16); g.poly((140, 74), (100, 138), (126, 138), (112, 186), (160, 116), (132, 116))
    elif id == "rock_shot": g.poly((120, 78), (176, 70), (206, 112), (188, 164), (132, 172), (100, 128)); g.line([(132, 172), (148, 120), (206, 112)], 7, 0); g.line([(148, 120), (120, 78)], 7, 0); [g.line([(46, 112 + i * 28), (80, 110 + i * 28)], 11) for i in range(3)]
    elif id == "stone_spikes": [g.poly((x - w, 196), (x + w, 196), (x + o, 196 - h)) for x, w, h, o in ((66, 24, 70, -8), (104, 26, 112, -2), (148, 30, 146, 4), (194, 22, 84, 10))]
    elif id == "stoneskin": g.poly((128, 46), (196, 72), (190, 146), (128, 210), (66, 146), (60, 72)); g.line([(128, 60), (116, 104), (140, 140), (126, 190)], 8, 0); g.line([(116, 104), (78, 112)], 7, 0); g.line([(140, 140), (178, 128)], 7, 0)
    elif id == "earthquake": g.d.rectangle((48, 138, 208, 196), fill=255); g.line([(132, 138), (114, 158), (140, 172), (122, 198)], 13, 0); g.poly((128, 120), (94, 74), (114, 74), (114, 46), (142, 46), (142, 74), (162, 74))
    elif id == "bulwark": [g.d.rounded_rectangle((x, y, x + 44, y + 32), 5, fill=255) for y, xs in ((66, (54, 106, 158)), (106, (80, 132)), (146, (54, 106, 158))) for x in xs]; g.d.rectangle((54, 106, 72, 138), fill=255); g.d.rectangle((184, 106, 202, 138), fill=255)
    elif id == "titan_fall": g.poly((92, 46), (164, 46), (176, 104), (152, 142), (104, 142), (80, 104)); [g.line([(104 + i * 16, 52), (104 + i * 16, 88)], 5, 0) for i in range(4)]; [g.shard(a, 30, 92, 9, (128, 168)) for a in (-78, -48, 48, 78)]; g.d.ellipse((62, 176, 194, 204), outline=255, width=9)
    elif id == "shadow_orb": g.dot(132, 120, 50); hole(148, 108, 34); g.dot(152, 104, 16); g.line([(100, 160), (66, 196)], 14); g.line([(84, 140), (52, 158)], 10)
    elif id == "grasp": [g.line([(128 + (i - 2) * 16, 166), (128 + (i - 2) * 30, 112), (128 + (i - 2) * 24, 62 + abs(i - 2) * 10)], 17, taper=True) for i in range(5)]; g.dot(128, 170, 42, ry=32)
    elif id == "shade_step": g.dot(162, 74, 20); g.poly((140, 96), (186, 96), (194, 156), (172, 206), (158, 206), (156, 160), (136, 206), (118, 200), (140, 150)); [g.dot(104 - i * 30, 84 + i * 2, 14 - i * 4, 150 - i * 40) for i in range(2)]; g.poly((86, 104), (116, 104), (110, 190), (90, 190), v=110)
    elif id == "soul_drain": g.poly((128, 210), (62, 138), (62, 92), (94, 70), (128, 94), (162, 70), (194, 92), (194, 138)); g.spiral((128, 128), 4, 40, 0, 1.3, 11, 0)
    elif id == "night_veil": g.dot(128, 128, 78); hole(160, 104, 64); [g.shard(a, 2, 20, 5, c) for c in ((172, 92), (150, 138), (196, 140)) for a in (0, 90, 180, 270)]
    elif id == "black_sun": [g.shard(a, 50, 96 if a % 60 else 84, 9) for a in range(0, 360, 30)]; g.dot(128, 128, 50); hole(128, 128, 38)
    elif id == "el_fire": g.flame(128, 134, 1.2); g.flame(130, 160, .52, 0)
    elif id == "el_water": g.drop(128, 124, 1.25); g.spiral((128, 142), 30, 30, 120, .3, 9, 0)
    elif id == "el_wind": g.line([(52, 104), (150, 104)], 15); g.d.arc((122, 48, 180, 106), 180, 90, fill=255, width=15); g.line([(44, 138), (186, 138)], 15); g.d.arc((156, 82, 212, 139), 200, 90, fill=255, width=15); g.line([(70, 170), (140, 170)], 15); g.d.arc((112, 169, 166, 222), 270, 150, fill=255, width=15)
    elif id == "el_earth": g.poly((40, 198), (102, 76), (132, 128), (160, 92), (216, 198)); g.poly((102, 76), (84, 112), (102, 122), (118, 104), v=0)
    elif id == "el_dark": g.dot(128, 128, 82); hole(158, 112, 66); g.shard(0, 2, 30, 8, (168, 116)); g.shard(90, 2, 30, 8, (168, 116)); g.shard(180, 2, 30, 8, (168, 116)); g.shard(270, 2, 30, 8, (168, 116))
    else: raise SystemExit("no glyph " + id)
    return g.m


def disc(id, el, bare=False):
    a, b, c, d = [np.array(x, float) for x in C[el]]; m = np.array(glyph(id).filter(ImageFilter.GaussianBlur(1.4)), float) / 255; yy, xx = np.mgrid[0:N, 0:N] - 127.5; r = np.hypot(xx, yy) / 122; out = np.zeros((N, N, 4))
    bg = a[None, None] * (1.5 - .9 * r[..., None]) + b[None, None] * np.clip(.5 - np.hypot(xx + 30, yy + 44) / 200, 0, 1)[..., None]; rim = np.clip(1 - np.abs(r - .93) / .055, 0, 1)[..., None]; bg = bg * (1 - rim) + (c * (.72 - yy[..., None] / 420)) * rim
    halo = np.array(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(13)), float)[..., None] / 255; bg = bg + b * halo * .9; ink = d[None, None] * np.clip(1 - (yy[..., None] + 90) / 230, 0, 1) + c[None, None] * np.clip((yy[..., None] + 90) / 230, 0, 1)
    edge = np.array(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)), float)[..., None] / 255; ink = ink * (.74 + .32 * np.clip(edge * 1.5 - .5, 0, 1)); out[..., :3] = bg * (1 - m[..., None]) + ink * m[..., None]; out[..., 3] = np.clip((1 - r) * 122, 0, 1) * 255; return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).resize((64, 64), Image.LANCZOS)


def grimoire():
    im = Image.new("RGBA", (N, N)); d = ImageDraw.Draw(im); d.rounded_rectangle((56, 30, 214, 232), 14, fill=(28, 16, 44, 255)); d.rounded_rectangle((70, 210, 206, 228), 5, fill=(236, 220, 184, 255)); d.rounded_rectangle((44, 24, 202, 218), 14, fill=(66, 34, 104, 255)); d.rounded_rectangle((44, 24, 72, 218), 12, fill=(44, 22, 74, 255)); d.rounded_rectangle((82, 40, 190, 202), 8, outline=(232, 184, 84, 255), width=6)
    for i, e in enumerate(C): x, y = pol(i * 72, 38, (136, 120)); d.ellipse((x - 15, y - 15, x + 15, y + 15), fill=C[e][2] + (255,)); d.ellipse((x - 8, y - 9, x + 2, y + 1), fill=C[e][3] + (255,))
    d.ellipse((124, 108, 148, 132), fill=(255, 246, 214, 255))
    for x, y in ((44, 24), (182, 24), (44, 198), (182, 198)): d.rounded_rectangle((x, y, x + 20, y + 20), 5, fill=(232, 184, 84, 255))
    return im.resize((64, 64), Image.LANCZOS)


def focus():
    im = Image.new("RGBA", (N, N)); d = ImageDraw.Draw(im); d.line([(36, 222), (150, 106)], fill=(52, 34, 30, 255), width=24); d.line([(34, 218), (146, 104)], fill=(128, 88, 58, 255), width=12)
    for a, b in (((40, 206), (54, 222)), ((98, 150), (110, 164))): d.line([a, b], fill=(236, 190, 90, 255), width=18)
    d.arc((108, 24, 236, 152), 120, 330, fill=(214, 160, 66, 255), width=16); gl = Image.new("RGBA", (N, N)); e = ImageDraw.Draw(gl); cs = [C[k] for k in C]
    for i, c in enumerate(cs): e.pieslice((132, 48, 212, 128), i * 72, (i + 1) * 72, fill=c[2] + (255,))
    gl = gl.filter(ImageFilter.GaussianBlur(7)); im.alpha_composite(gl); d = ImageDraw.Draw(im); d.ellipse((140, 56, 204, 120), fill=(255, 255, 255, 0)); im.alpha_composite(gl); d.ellipse((152, 64, 174, 84), fill=(255, 255, 255, 235)); return im.resize((64, 64), Image.LANCZOS)


SPELLS = dict(fire="firebolt flame_wave blazing_step ember_ward meteor inferno", water="water_lance tidal_push healing_spring bubble_prison whirlpool leviathan", wind="gale_blades updraft wind_step cyclone feather_veil storm_eye", earth="rock_shot stone_spikes stoneskin earthquake bulwark titan_fall", dark="shadow_orb grasp shade_step soul_drain night_veil black_sun")
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); ims = []
    for el, l in SPELLS.items():
        for i in ["el_" + el] + l.split(): im = disc(i, el); im.save(f"{OUT}/{i if i[:3] == 'el_' else 'spell_' + i}.png"); ims.append(im)
    for n, f in (("grimoire", grimoire), ("focus", focus)): im = f(); im.save(f"{OUT}/{n}.png"); ims.append(im)
    if len(sys.argv) > 1:
        sh = Image.new("RGBA", (7 * 140, 6 * 140), (70, 74, 86, 255))
        for i, im in enumerate(ims): q = im.resize((128, 128), 1); sh.alpha_composite(q, (i % 7 * 140 + 6, i // 7 * 140 + 6))
        sh.save(sys.argv[1])
    print("runes", len(ims))
