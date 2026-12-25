"""The buried city's own trim sheet, painted here from nothing on top of the Village's: two house fronts of 32 x 8 m, plain concrete, a billboard, a clock. python tools/slopes/city_trim.py"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
im = Image.open(ROOT / "Assets/Alpspace/Village/Trim.png").convert("RGBA")
g = np.random.default_rng(5)


def grain(w, h, soft, s):
    return np.asarray(Image.fromarray((g.random((max(2, h // soft), max(2, w // soft))) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), float) / 255 * s - s / 2


def put(px, lit, x, y):
    im.paste(Image.fromarray(np.dstack([np.clip(px, 0, 255), np.clip(lit, 0, 255)]).astype(np.uint8), "RGBA"), (x, y))


def front(w, h, floors, bays, wall, frame, pane, gap, share):
    """A house front. pane: glass colour; gap: wall round each window; share: how many are lit."""
    a = np.ones((h, w, 3)) * wall + (grain(w, h, 24, 22) + grain(w, h, 3, 12))[..., None]
    lit = np.zeros((h, w))
    fh, bw = h / floors, w / bays
    for f in range(floors):
        dark_floor = g.random() < .3
        for b in range(bays):
            x0, x1, y0, y1 = int(b * bw + gap[0]), int((b + 1) * bw - gap[0]), int(f * fh + gap[1]), int((f + 1) * fh - gap[2])
            a[y0 - 2:y1 + 3, x0 - 2:x1 + 2] = frame
            t = np.linspace(0, 1, y1 - y0)[:, None, None]
            s = np.linspace(0, 1, x1 - x0)[None, :, None]
            glass = np.array(pane) * (1.35 - .75 * t) * (1 + .18 * np.sin((s * 1.4 + t * .8 + b * .9) * 3)) + g.uniform(-8, 8)
            on = g.random() < (share * .3 if dark_floor else share)
            if on:
                warm = np.array((255, 206, 128) if g.random() < .7 else (214, 232, 255)) * g.uniform(.62, 1)
                glass = warm * (1 - .45 * t) * (.86 + .14 * np.cos(s * 6.28 * g.integers(1, 3)))
                for _ in range(g.integers(1, 4)):  # somebody's desk, a plant, a blind
                    q, r = int(g.uniform(0, .8) * (x1 - x0)), int(g.uniform(.35, .8) * (y1 - y0))
                    glass[r:, q:q + int(g.uniform(2, 7))] *= .35
                lit[y0:y1, x0:x1] = 190
            a[y0:y1, x0:x1] = glass
            m = (x0 + x1) // 2
            if x1 - x0 > 14:
                a[y0:y1, m:m + 2], lit[y0:y1, m:m + 2] = frame, 0
            a[y1 - 3:y1 + 2, x0 - 2:x1 + 2], lit[y1 - 3:y1 + 2, x0 - 2:x1 + 2] = (236, 243, 252), 0  # snow on the sill
            k = np.maximum(0, 1 - np.arange(6) / 6)[::-1, None]
            a[y1 - 9:y1 - 3, x0:x1] = a[y1 - 9:y1 - 3, x0:x1] * (1 - k[..., None] * .7) + np.array((225, 236, 250)) * k[..., None] * .7
    return a, lit


W = 1024
strip = lambda n: 2048 - 256 * (n + 1)
put(*front(W, 256, 2, 16, (158, 150, 144), (92, 90, 92), (58, 80, 104), (12, 22, 26), .20), 0, strip(0))  # concrete with punched windows
put(*front(W, 256, 2, 24, (52, 62, 74), (30, 36, 44), (74, 112, 142), (2, 4, 16), .16), 0, strip(1))  # glass and steel
c = np.ones((256, W, 3)) * (150, 149, 150) + (grain(W, 256, 40, 34) + grain(W, 256, 6, 16) + grain(W, 256, 2, 12))[..., None]  # plain concrete, cast in boards
for x in range(0, W, 128):
    c[:, x:x + 2] *= .72
for y in (0, 128):
    c[y:y + 2] *= .75
for x in range(64, W, 128):
    for y in (28, 100, 156, 228):
        c[y:y + 4, x - 40:x - 36] *= .6
        c[y:y + 4, x + 36:x + 40] *= .6
put(c, np.zeros((256, W)), 0, strip(4))

S = 4
b = Image.new("RGB", (256 * S, 256 * S), (18, 30, 66))  # the billboard
d = ImageDraw.Draw(b)
for k in range(256 * S):
    t = k / (256 * S)
    d.line([(0, k), (256 * S, k)], fill=(int(24 + 230 * t ** 1.6), int(38 + 96 * t), int(104 - 10 * t)))
d.polygon([(0, 760), (180, 520), (300, 640), (520, 330), (700, 590), (830, 470), (1024, 700), (1024, 1024), (0, 1024)], fill=(236, 242, 252))
d.polygon([(520, 330), (560, 470), (610, 520), (560, 640), (700, 590)], fill=(150, 174, 214))
d.polygon([(180, 520), (200, 600), (250, 650), (300, 640)], fill=(150, 174, 214))
ink = (16, 16, 26)
d.line([(560, 250), (800, 190)], fill=(255, 70, 40), width=26)  # a rider in the air
for p in ([(640, 215), (610, 150), (660, 110), (640, 60)], [(740, 195), (690, 150), (660, 110)], [(640, 70), (560, 90), (520, 60)], [(645, 72), (720, 100), (770, 180)]):
    d.line(p, fill=ink, width=26, joint="curve")
d.ellipse([612, 8, 676, 72], fill=ink)
try:
    f1, f2 = ImageFont.truetype("bahnschrift.ttf", 176), ImageFont.truetype("bahnschrift.ttf", 74)
except OSError:
    f1 = f2 = ImageFont.load_default()
d.text((512, 846), "ALPSPACE", font=f1, fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=(210, 40, 30))
d.text((512, 962), "NO SCHOOL TODAY", font=f2, fill=ink, anchor="mm")
b = b.resize((256, 256), Image.LANCZOS)
put(np.asarray(b, float), np.full((256, 256), 96.0), 0, 0)
k = Image.new("RGB", (256 * S, 256 * S), (255, 226, 170))  # the clock; its corners are plain light, for lamps
d = ImageDraw.Draw(k)
d.ellipse([20, 20, 1004, 1004], fill=(34, 32, 38))
d.ellipse([64, 64, 960, 960], fill=(250, 238, 212))
for q in range(60):
    a = q * np.pi / 30
    r0 = 372 if q % 5 == 0 else 408
    d.line([(512 + np.sin(a) * r0, 512 - np.cos(a) * r0), (512 + np.sin(a) * 430, 512 - np.cos(a) * 430)], fill=ink, width=26 if q % 5 == 0 else 8)
for a, r, w in ((np.radians(238), 230, 40), (np.radians(276), 350, 24)):
    d.line([(512 - np.sin(a) * 60, 512 + np.cos(a) * 60), (512 + np.sin(a) * r, 512 - np.cos(a) * r)], fill=ink, width=w)
d.ellipse([478, 478, 546, 546], fill=(200, 40, 30))
k = k.resize((256, 256), Image.LANCZOS)
yy, xx = np.mgrid[0:256, 0:256]
r = np.hypot(xx - 127.5, yy - 127.5)
put(np.asarray(k, float), np.where(r > 124, 255.0, np.where(r < 112, 150.0, 0)), 256, 0)
(ROOT / "Assets/Alpspace/City").mkdir(exist_ok=True)
im.save(ROOT / "Assets/Alpspace/City/Trim.png")
v = im.convert("RGB").resize((512, 1024))
v.save(ROOT / "output/city_trim.jpg")
