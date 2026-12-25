"""Packs the eight earned designs into two sheets laid out like Gear.png, so the same board and ski models wear them. python tools/skins_art.py"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parents[1]
ART, OUT = ROOT / "output/art/skins", ROOT / "Assets/Alpspace/Ride"
# name: (try, how the white margin goes, box to cut in pictures of 512 x 1536). Each column keeps the binding colour of its model: orange, yellow, magenta, red
SHEETS = {"Gear2": [("marmot_6", "cut", (36, 40, 476, 1496)), ("cow_55", "fill", None), ("whale_61", "cut", (44, 42, 474, 1484)), ("wolf_57", "cut", (46, 46, 468, 1484))],
          "Gear3": [("koi_58", "cut", (104, 500, 408, 1412)), ("ibex_60", "mirror", None), ("fox_59", "fill", None), ("stag_12", "cut", (30, 26, 482, 1500))]}


def margin(im):
    """The white that hangs together with the picture's edge."""
    q = im.copy()
    for x in range(0, 512, 8):
        for y in (0, 1535):
            if min(q.getpixel((x, y))) > 235:
                ImageDraw.floodfill(q, (x, y), (255, 0, 255), thresh=40)
    for y in range(0, 1536, 8):
        for x in (0, 511):
            if min(q.getpixel((x, y))) > 235:
                ImageDraw.floodfill(q, (x, y), (255, 0, 255), thresh=40)
    m = (np.asarray(q) == (255, 0, 255)).all(2)
    for _ in range(3):  # and the pale seam beside it
        m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    return m


def panel(name, how, box):
    im = Image.open(ART / f"{name}.png").convert("RGB")
    if how == "cut":
        return im.crop(box).resize((512, 1536), Image.LANCZOS)
    a, m = np.asarray(im).copy(), margin(im)
    if how == "fill":  # the plain colour behind the animal, taken where it meets the margin
        ring = m.copy()
        for _ in range(8):
            ring = ring | np.roll(ring, 1, 1) | np.roll(ring, -1, 1)
        px = a[ring & ~m]
        key, n = np.unique(px // 16, axis=0, return_counts=True)
        a[m] = np.median(px[(px // 16 == key[n.argmax()]).all(1)], 0)
        return Image.fromarray(a)
    inside = ~m
    rows = np.flatnonzero(inside.sum(1) > 200)
    lo, hi = rows[0], rows[-1]
    out = np.zeros_like(a)
    for y in range(1536):  # what lies inside is mirrored outwards
        s = lo + (hi - lo) * y // 1535
        w = np.flatnonzero(inside[s])
        L, R = w[0] + 3, w[-1] - 3
        x = np.arange(512)
        x = np.where(x < L, 2 * L - x, np.where(x > R, 2 * R - x, x)).clip(L, R)
        out[y] = a[s, x]
    return Image.fromarray(out)


base = Image.open(OUT / "Gear.png").convert("RGB")
for sheet, four in SHEETS.items():
    S = base.copy()
    for k, p in enumerate(four):
        S.paste(panel(*p), (k * 512, 0))
    S.paste("white", (0, 1536, 2048, 1792))  # no flags here
    S.save(OUT / f"{sheet}.png")
A = Image.new("RGB", (1800, 680))
for i in range(12):
    f = ("Gear", "Gear2", "Gear3")[i // 4]
    A.paste(Image.open(OUT / f"{f}.png").crop(((i % 4) * 512, 0, (i % 4) * 512 + 512, 1536)).resize((146, 438 + 230)), (i * 150, 6))
(ROOT / "output/gear").mkdir(exist_ok=True)
A.save(ROOT / "output/gear/skins.jpg")
