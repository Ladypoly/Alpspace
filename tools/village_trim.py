"""Builds the shared trim sheet, the tree atlas, the mountain backdrops and the snow detail from the art and CC0 sources."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
ROOT = Path(__file__).resolve().parent.parent
TEX, ART, OUT = ROOT / "output/tex", ROOT / "output/art", ROOT / "Assets/Alpspace/Village"
OUT.mkdir(parents=True, exist_ok=True)
W, H, S = 1024, 2048, 256


def src(name):
    d = Image.open(TEX / name / f"{name}_1K-JPG_Color.jpg").convert("RGB")
    ao = TEX / name / f"{name}_1K-JPG_AmbientOcclusion.jpg"
    if ao.exists():
        a = np.asarray(Image.open(ao).convert("L").resize(d.size), float)[..., None] / 255
        d = Image.fromarray((np.asarray(d, float) * (.35 + .65 * a)).clip(0, 255).astype("uint8"))
    return d


def tone(im, mean, contrast=1.0):
    a = np.asarray(im, float) / 255
    m = a.mean((0, 1))
    a = (a - m) * contrast + np.array(mean)
    return Image.fromarray((a.clip(0, 1) * 255).astype("uint8"))


def strip(im, rows=.5, rot=False):
    """A band that repeats sideways; its top and bottom keep the source's own rows."""
    if rot:
        im = im.rotate(90, expand=True)
    w, h = im.size
    return im.crop((0, 0, w, int(h * rows))).resize((W, S), Image.LANCZOS)


sheet = Image.new("RGBA", (W, H), (0, 0, 0, 0))
bands = [
    strip(tone(src("WoodSiding013"), (.34, .20, .12), 1.25)),                 # 0 dark siding
    strip(tone(src("Planks037A"), (.60, .38, .21), 1.15)),                    # 1 honey planks
    strip(tone(src("Bricks113A"), (.45, .44, .47), 1.2)),                     # 2 stone
    strip(tone(src("Planks040"), (.36, .23, .15), 1.3), .3),                  # 3 beams
    strip(tone(src("RoofingTiles013A"), (.33, .27, .29), 1.2)),               # 4 roof
    strip(tone(src("PaintedMetal004"), (.80, .80, .80), .55)),                # 5 painted steel, tinted per part
    strip(tone(Image.open(ART / "snow_detail.png").convert("RGB"), (.93, .95, .98), .7)),  # 6 snow
]
for i, b in enumerate(bands):
    b = b.convert("RGBA")
    b.putalpha(0)
    sheet.paste(b, (0, H - (i + 1) * S))
# band 7: eight 128 px-wide pairs of pictures; alpha marks light that shines on its own
y0 = 0
d = ImageDraw.Draw(sheet)


def cell(i):
    return i * 128, y0


for i, lit in ((0, 1), (1, 0)):  # windows
    x, y = cell(i * 2)
    base = Image.new("RGBA", (256, 256), (62, 36, 20, 0))
    q = ImageDraw.Draw(base)
    for r in range(110, 0, -1):
        t = r / 110
        col = (int(255 - 40 * t), int(212 - 90 * t), int(120 - 90 * t), 235) if lit else (int(40 + 30 * t), int(62 + 40 * t), int(98 + 50 * t), 0)
        q.ellipse((128 - r * 1.5, 140 - r * 1.5, 128 + r * 1.5, 140 + r * 1.5), fill=col)
    for a in (0, 118, 236):
        q.rectangle((a, 0, a + 20, 256), fill=(84, 50, 28, 0))
        q.rectangle((0, a, 256, a + 20), fill=(96, 58, 33, 0))
    q.polygon([(0, 256), (0, 226), (60, 218), (140, 230), (200, 220), (256, 228), (256, 256)], fill=(236, 242, 252, 0))
    sheet.paste(base, (x, y))
x, y = cell(4)  # chequer
for a in range(8):
    for b in range(8):
        d.rectangle((x + a * 32, y + b * 32, x + a * 32 + 31, y + b * 32 + 31), fill=(240, 240, 240, 0) if (a + b) % 2 else (22, 22, 26, 0))
x, y = cell(6)  # chevrons on red
d.rectangle((x, y, x + 255, y + 255), fill=(232, 48, 36, 0))
for a in range(-1, 3):
    for k in range(26):
        d.line((x + a * 100 + 40 + k, y, x + a * 100 + 110 + k, y + 128), fill=(250, 246, 236, 0), width=2)
        d.line((x + a * 100 + 110 + k, y + 128, x + a * 100 + 40 + k, y + 255), fill=(250, 246, 236, 0), width=2)
sheet.save(OUT / "Trim.png")

# trees: cut out of magenta, colour spill removed, three in one atlas
atlas = Image.new("RGBA", (1536, 1024), (0, 0, 0, 0))
boxes = {}
for i, n in enumerate("abc"):
    a = np.asarray(Image.open(ART / f"tree_{n}.png").convert("RGB"), float) / 255
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    pink = np.minimum(r, b) - g
    alpha = 1 - np.clip((pink - .06) / .16, 0, 1)
    shadow = (b > r + .12) & (b > g + .12)
    alpha[shadow & (np.arange(a.shape[0])[:, None] > a.shape[0] * .8)] = 0
    lum = a.mean(-1)
    alpha = np.where((lum > .72) & (pink < .2), 1, alpha)
    hh, ww = alpha.shape
    body = np.where(alpha[: int(hh * .8)] > .5)
    cx = np.median(np.where(alpha[int(hh * .84):int(hh * .88), int(ww * .4):int(ww * .6)] > .5)[1]) + ww * .4
    away = np.abs(np.arange(ww)[None, :] - cx) > ww * .062
    low = np.arange(hh)[:, None] > hh * {"a": .865, "b": .835, "c": .84}[n]
    alpha = np.where(away & low, 0, alpha)
    alpha[int(hh * .895):] = 0
    spill = np.clip(pink, 0, 1)[..., None]
    a = a - spill * np.array([.95, 0, .95])
    im = Image.fromarray((np.dstack([a.clip(0, 1), alpha]) * 255).astype("uint8"), "RGBA")
    m = Image.fromarray(((alpha > .5) * 255).astype("uint8")).filter(ImageFilter.MedianFilter(5))
    bb = m.getbbox()
    im = im.crop(bb).resize((488, 1000), Image.LANCZOS)
    c = np.asarray(im).copy()
    # colour bleeds outwards so mip levels never pick up the background
    solid = Image.fromarray(c)
    fill = Image.new("RGBA", solid.size, (54, 62, 52, 255))
    for rad in (40, 16, 6, 2):
        bl = np.asarray(solid.filter(ImageFilter.GaussianBlur(rad)), float)
        w = np.clip(bl[..., 3:] / 255, 1e-3, 1)
        col = np.clip(bl[..., :3], 0, 255)
        prem = np.asarray(fill, float)[..., :3]
        k = np.clip(w * 3, 0, 1)
        fill = Image.fromarray(np.dstack([(prem * (1 - k) + col * k), np.full(k.shape[:2], 255)]).astype("uint8"), "RGBA")
    f = np.asarray(fill, float)
    al = c[..., 3:].astype(float) / 255
    c[..., :3] = (c[..., :3] * al + f[..., :3] * (1 - al)).astype("uint8")
    atlas.paste(Image.fromarray(c), (12 + i * 512, 12))
atlas.save(OUT / "Trees.png")

# far mountains: sky keyed away column by column from the top
bands = []
for n in ("range_b", "range_a", "range_d"):
    im = Image.open(ART / f"{n}.png").convert("RGB")
    a = np.asarray(im, float) / 255
    h, w = a.shape[:2]
    blur = np.asarray(im.filter(ImageFilter.GaussianBlur(1.2)), float) / 255
    edge = np.zeros(w, int)
    for x in range(w):
        col = blur[:, x]
        ref = np.array([np.median(blur[max(0, y - 40):y + 1, x], 0) for y in range(0, h, 4)])
        for y in range(24, h - 1):
            if np.abs(col[y] - ref[max(0, y // 4 - 2)]).sum() > .16:
                edge[x] = y
                break
    med = np.array([np.median(edge[max(0, x - 3):x + 4]) for x in range(w)])
    yy = np.arange(h)[:, None]
    alpha = np.clip((yy - med[None, :] - 1) / 2, 0, 1)
    fade = np.clip((h - yy) / 90, 0, 1)
    bands.append(np.dstack([a, alpha * fade]))
for i, b in enumerate(bands):  # ends cross-fade so the ring closes
    k = 160
    t = np.linspace(0, 1, k)[None, :, None]
    b = b.copy()
    b[:, :k, 3:] *= t
    b[:, -k:, 3:] *= t[:, ::-1]
    bands[i] = b
ring = np.concatenate(bands, 0)
Image.fromarray((ring * 255).clip(0, 255).astype("uint8"), "RGBA").resize((2048, 2048), Image.LANCZOS).save(OUT / "Ranges.png")

s = np.asarray(Image.open(ART / "snow_detail.png").convert("L").resize((512, 512), Image.LANCZOS), float)
s = s - np.asarray(Image.fromarray(s.astype("uint8")).filter(ImageFilter.GaussianBlur(60)), float)
k = np.minimum(np.linspace(0, 1, 512), np.linspace(1, 0, 512)) * 2
k = np.clip(k * 4, 0, 1)
m = k[None, :] * k[:, None]
s = s * m + np.roll(np.roll(s, 256, 0), 256, 1) * (1 - m)
s = np.clip(.5 + s / 255 * 1.6, 0, 1)
ic = np.asarray(tone(src("Ice003"), (.5, .5, .5), 1.4).convert("L").resize((512, 512)), float) / 255
rk = np.asarray(tone(src("Rock058"), (.5, .5, .5), 1.5).convert("L").resize((512, 512)), float) / 255
rng = np.random.default_rng(4)
sp = rng.random((512, 512)) ** 60
Image.fromarray((np.dstack([s, ic, rk, sp]) * 255).astype("uint8"), "RGBA").save(OUT / "Detail.png")
print("ok")
