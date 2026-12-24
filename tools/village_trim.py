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
for k, (ground, ink) in enumerate((((232, 48, 36), (250, 246, 236)), ((250, 248, 242), (20, 20, 25)))):  # white on red, and black on white for boards tinted yellow or pink
    big = Image.new("RGB", (512, 1024), ground)  # 128 px across is one arrow, so that a board of any length can repeat it
    for a in (-1, 0, 1):
        ImageDraw.Draw(big).polygon([(4 * (a * 128 + p), 4 * q) for p, q in ((20, 0), (54, 0), (128, 128), (54, 256), (20, 256), (94, 128))], fill=ink)
    big = big.resize((128, 256), Image.LANCZOS).convert("RGBA")
    big.putalpha(0)
    sheet.paste(big, (x + k * 128, y))
from chalet_trim import paste  # the buildings' walls, windows and firewood

paste(sheet)
sheet.save(OUT / "Trim.png")

# trees: cut out of magenta, colour spill removed, three in one atlas
atlas = Image.new("RGBA", (2048, 1024), (0, 0, 0, 0))
boxes = {}
for i, n in enumerate("abcd"):
    a = np.asarray(Image.open(ART / f"fir_{n}.png").convert("RGB"), float) / 255
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    pink = np.minimum(r, b) - g
    pink = pink / np.median(pink[:60])  # 1 is the backdrop of this very picture
    alpha = 1 - np.clip((pink - .22) / .42, 0, 1)
    shadow = (b > r + .12) & (b > g + .12)
    alpha[shadow & (np.arange(a.shape[0])[:, None] > a.shape[0] * .8)] = 0
    lum = a.mean(-1)
    alpha = np.where((lum > .78) & (pink < .22), 1, alpha)
    hh, ww = alpha.shape
    body = np.where(alpha[: int(hh * .8)] > .5)
    cx = np.median(np.where(alpha[int(hh * .925):int(hh * .945), int(ww * .4):int(ww * .6)] > .5)[1]) + ww * .4
    away = np.abs(np.arange(ww)[None, :] - cx) > ww * .05
    alpha = np.where(away & (np.arange(hh)[:, None] > hh * .915), 0, alpha)
    alpha[int(hh * .95):] = 0
    white = np.clip((lum - .34) / .26, 0, 1)[..., None] * (pink < .3)[..., None]  # fresh snow, bright as the slope's
    a = a * (1 - white * .8) + np.array([.95, .97, 1.0]) * white * .8
    spill = np.clip(np.minimum(r, b) - g, 0, 1)[..., None]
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
for n in ("far_b", "far_a", "far_d"):
    im = Image.open(ART / f"{n}.png").convert("RGB")
    a = np.asarray(im, float) / 255
    grey = a @ [.3, .55, .15]  # morning light, not embers: cool snow and forest, only the sunlit faces stay warm
    a = np.clip((a * .45 + grey[..., None] * .55) * (np.array([.82, .95, 1.20]) + (np.array([1.12, 1.03, .94]) - [.82, .95, 1.20]) * np.clip((grey[..., None] - .35) / .35, 0, 1)) * 1.12, 0, 1)
    h, w = a.shape[:2]
    blur = np.asarray(im.filter(ImageFilter.GaussianBlur(1.2)), float) / 255
    # the skyline is one unbroken line from left to right: smooth sky above it, a clear step at it
    jump = np.abs(np.roll(blur, -2, 0) - np.roll(blur, 2, 0)).sum(-1)
    jump[:24] = 0
    jump[-4:] = 0
    cost = np.cumsum(np.clip(jump - .02, 0, .4), 0) * .55 - np.clip(jump, 0, .5) * 4
    best, back, R = cost[:, 0].copy(), np.zeros((h, w), np.int16), 9
    for x in range(1, w):
        opts = np.stack([np.where((np.arange(h) + q >= 0) & (np.arange(h) + q < h), np.roll(best, -q), 1e9) + abs(q) * .05 for q in range(-R, R + 1)])
        k = np.argmin(opts, 0)
        back[:, x] = k - R
        best = opts[k, np.arange(h)] + cost[:, x]
    edge = np.zeros(w)
    y = int(np.argmin(best))
    for x in range(w - 1, -1, -1):
        edge[x] = y
        y = min(max(y + back[y, x], 0), h - 1)
    med = np.array([np.median(edge[max(0, x - 1):x + 2]) for x in range(w)])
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
Image.fromarray((np.dstack([s, ic, rk, sp]) * 255).astype("uint8"), "RGBA").save(OUT / "Clouds.png")
import snow_detail  # noqa: E402,F401  makes Detail.png out of it
print("ok")
