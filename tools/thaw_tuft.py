"""First Thaw: grass tufts and the first flowers, painted for upright cards. 8 pictures of 256 px in 1024 x 512: four tufts in grey (the shader gives them their green or straw),
lilac crocus, white crocus, gentian, coltsfoot. python tools/thaw_tuft.py"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt

sys.path.insert(0, str(Path(__file__).resolve().parent / "slopes"))
from first_thaw import OUT, ROOT

rng = np.random.default_rng(5)
S = 1024  # painted four times as large
sheet = Image.new("RGBA", (4 * 256, 2 * 256))


def blade(d, x, high, lean, wide, dark, light, y0=S):
    n = 14
    L, R, col = [], [], []
    for i in range(n + 1):
        t = i / n
        cx, cy = x + lean * t ** 1.8, y0 - high * (t - .12 * abs(lean) / S * t * t)
        w = wide * (1 - t) ** .55 * (.75 + .5 * t * (1 - t) * 2) + .8
        L.append((cx - w, cy))
        R.append((cx + w, cy))
    for i in range(n):
        t = (i + .5) / n
        c = tuple(int(a + (b - a) * t ** .8) for a, b in zip(dark, light))
        d.polygon([L[i], L[i + 1], R[i + 1], R[i]], fill=c + (255,))
    for i in range(1, n):  # the fold of the blade catches light on one side
        t = i / n
        c = tuple(int(min(255, (a + (b - a) * t) * 1.22)) for a, b in zip(dark, light))
        d.line([((L[i][0] * .7 + R[i][0] * .3), L[i][1]), ((L[i - 1][0] * .7 + R[i - 1][0] * .3), L[i - 1][1])], fill=c + (255,), width=max(1, int(wide * .25)))


def petal(d, base, tip, wide, inner, outer):
    base, tip = np.array(base, float), np.array(tip, float)
    a = tip - base
    q = np.array([-a[1], a[0]]) / (np.linalg.norm(a) + 1e-6)
    for k, s in ((0, 1.0), (1, .72), (2, .42)):
        pts = []
        for t in np.linspace(0, 1, 13):
            pts.append(tuple(base + a * t + q * wide * s * math.sin(math.pi * min(1, t ** .75)) ** .8))
        for t in np.linspace(1, 0, 13):
            pts.append(tuple(base + a * t - q * wide * s * math.sin(math.pi * min(1, t ** .75)) ** .8))
        c = tuple(int(o + (i - o) * k / 2) for i, o in zip(inner, outer))
        d.polygon(pts, fill=c + (255,))
    d.line([tuple(base), tuple(base + a * .8)], fill=tuple(int(c * .82) for c in outer) + (255,), width=3)


for tile in range(8):
    im = Image.new("RGBA", (S, S))
    d = ImageDraw.Draw(im)
    if tile < 4:
        for _ in range(64):
            x = S / 2 + rng.normal(0, S * .20)
            t = 1 - min(1, abs(x - S / 2) / (S * .5))
            v = rng.uniform(.62, 1.0)
            blade(d, x, S * rng.uniform(.35, .97) * (.45 + .55 * t), rng.normal((x - S / 2) * .45, S * .12), rng.uniform(6, 12), (int(175 * v),) * 3, (int(245 * v),) * 3, S * (1.02 - rng.random() ** 1.5 * .22))
    else:
        many = (8, 7, 9, 6)[tile - 4]
        for _ in range(26):  # leaves
            x = S / 2 + rng.normal(0, S * .24)
            blade(d, x, S * rng.uniform(.16, .42), rng.normal(0, S * .12), rng.uniform(7, 12), (22, 44, 14), (92, 140, 52))
        for x in np.linspace(.19, .81, many) * S + rng.normal(0, S * .02, many):
            y = S * (1 - rng.uniform(.38, .72))
            foot = x + rng.normal(0, S * .03)
            d.line([(foot, S), ((foot + x) / 2, (S + y) / 2), (x, y)], fill=(150, 160, 120, 255) if tile < 6 else (70, 100, 40, 255), width=13)
            v = rng.uniform(.88, 1.08)
            C = lambda *c: tuple(int(min(255, a * v)) for a in c)
            if tile in (4, 5):  # crocus: a cup of six petals, orange heart
                r = S * rng.uniform(.17, .23)
                o = (C(126, 78, 190), C(196, 160, 236)) if tile == 4 else (C(206, 204, 226), C(250, 249, 250))
                for a in (-.62, .62, -.30, .30):
                    petal(d, (x, y), (x + math.sin(a) * r * 1.05, y - math.cos(a) * r), r * .27, o[0], o[1])
                petal(d, (x, y - r * .1), (x + 3, y - r * .95), r * .10, (255, 170, 20), (250, 130, 10))
                petal(d, (x, y + 4), (x - r * .24, y - r * .74), r * .22, o[1], o[0])
                petal(d, (x, y + 4), (x + r * .26, y - r * .70), r * .22, o[1], o[0])
            elif tile == 6:  # gentian: a deep blue star on a short trumpet
                r = S * rng.uniform(.10, .14)
                for a in np.arange(5) * 1.2566 + rng.uniform(0, 1):
                    petal(d, (x, y), (x + math.cos(a) * r, y + math.sin(a) * r * .72), r * .34, C(70, 110, 240), C(24, 40, 190))
                d.ellipse([x - r * .16, y - r * .13, x + r * .16, y + r * .13], fill=(235, 240, 255, 255))
            else:  # coltsfoot: a small yellow sun
                r = S * rng.uniform(.09, .13)
                for a in np.linspace(0, 6.283, 30)[:-1]:
                    petal(d, (x, y), (x + math.cos(a) * r, y + math.sin(a) * r * .6), r * .10, C(255, 214, 40), C(250, 180, 10))
                d.ellipse([x - r * .34, y - r * .24, x + r * .34, y + r * .24], fill=(214, 130, 8, 255))
    a = np.asarray(im.resize((256, 256), Image.LANCZOS)).copy()
    hard = np.asarray(im.resize((256, 256), Image.BOX))[..., 3] > 60
    k = distance_transform_edt(~hard, return_distances=False, return_indices=True)
    a[..., :3] = np.where(hard[..., None], a[..., :3], a[..., :3][k[0], k[1]])  # colour runs on under the clear parts
    a[:, :3, 3] = a[:, -3:, 3] = 0
    a[:3, :, 3] = 0
    sheet.paste(Image.fromarray(a), ((tile % 4) * 256, (tile // 4) * 256))
sheet.save(ROOT / "Assets/Alpspace/Thaw/ThawTuft.png")
b = Image.new("RGB", sheet.size, (96, 84, 60))
b.paste(sheet, mask=sheet.split()[3])
b.save(OUT / "tuft.png")
