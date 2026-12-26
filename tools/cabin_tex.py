"""The cable car's picture sheet, painted: Cabin.png (colour) and CabinSurface.png (red roughness, green normal up, blue metal, alpha normal across).
One pixel is a millimetre, so heights below are millimetres too. Sources, all CC0: Poly Haven pictures in output/hub/dl/tex; the rest is made here. Letters: Anton (OFL).
python tools/cabin_tex.py"""
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from gondola_sheet import DECAL, ROWS, SIZE as W, STRIP
ROOT = Path(__file__).resolve().parent.parent
TEX, OUT = ROOT / "output/hub/dl/tex", ROOT / "Assets/Alpspace/Cabin"
rng = np.random.default_rng(4)


def pic(name, kind="diff"):
    return Image.open(TEX / f"{name}_{kind}.jpg").convert("RGB" if kind == "diff" else "L")


def cut(im, y, h, w=W):
    a = np.asarray(im.crop((0, y, im.width, y + h)).resize((w, h), Image.LANCZOS), float) / 255
    return np.tile(a, (1, W // w) + (1,) * (a.ndim - 2))


def tone(a, mean, contrast):
    return ((a - a.mean((0, 1))) * contrast + np.array(mean)).clip(0, 1)


def noise(h, cells, seed, tall=None):
    """Smooth noise that repeats sideways, 0 to 1."""
    g = np.random.default_rng(seed).random((max(2, int(round((tall or cells * h / W)))) + 1, cells))
    g = np.concatenate([g, g[:, :1]], 1)
    y, x = np.linspace(0, g.shape[0] - 1.001, h), np.arange(W) / W * cells
    yi, xi = y.astype(int), x.astype(int)
    fy, fx = (y - yi)[:, None], (x - xi)[None]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a, b, c, d = g[yi][:, xi], g[yi][:, xi + 1], g[yi + 1][:, xi], g[yi + 1][:, xi + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def blur(a, r):
    p = 4 * int(r + 1)
    b = np.pad(a, ((p, p), (0, 0)), "edge")
    b = np.concatenate([b[:, -p:], b, b[:, :p]], 1)
    k = np.exp(-.5 * (np.arange(-p, p + 1) / r) ** 2)
    k /= k.sum()
    b = np.apply_along_axis(lambda q: np.convolve(q, k, "same"), 1, b)
    return np.apply_along_axis(lambda q: np.convolve(q, k, "same"), 0, b)[p:-p, p:-p]


def fblur(a, r):
    """The same, fast, for big radii."""
    f = np.fft.rfft2(np.concatenate([a, a[::-1]], 0))
    fy, fx = np.fft.fftfreq(a.shape[0] * 2)[:, None], np.fft.rfftfreq(a.shape[1])[None]
    return np.fft.irfft2(f * np.exp(-2 * (math.pi * r) ** 2 * (fy ** 2 + fx ** 2)), (a.shape[0] * 2, a.shape[1]))[:a.shape[0]]


def scratches(h, n, lo, hi, tilt=.2, seed=1):
    r, a = np.random.default_rng(seed), np.zeros((h, W))
    for _ in range(n):
        y, x, l, s = r.uniform(3, h - 3), r.integers(0, W), r.integers(lo, hi), r.uniform(-tilt, tilt)
        k = np.arange(l)
        a[np.clip((y + k * s + 2 * np.sin(k / 40 * r.uniform(.2, 1))).astype(int), 0, h - 1), (x + k) % W] = r.uniform(.3, 1) * np.sin(math.pi * (k + 1) / (l + 1)) ** .5
    return a


C, HGT, RGH, MET = np.zeros((W, W, 3)), np.zeros((W, W)), np.full((W, W), .5), np.zeros((W, W))


def put(name, col, height=0.0, rough=.5, metal=0.0):
    y, h = STRIP[name]
    s = slice(W - y - h, W - y)
    C[s], HGT[s], RGH[s], MET[s] = col, height, rough, metal


H = {n: h for n, h in ROWS}
Y = lambda h: np.linspace(1, 0, h)[:, None]  # 1 at the strip's top
# ---- woods: varnish over open grain ---------------------------------------------------------------------------------
h = H["oak"]
a, d = cut(pic("wood_table_worn"), 520, h), cut(pic("wood_table_worn", "disp"), 520, h)
g = a.mean(2)
fine = g - fblur(g, 9)
col = tone(a, (.665, .425, .215), 1.0) * (1 + .5 * fine[..., None]) * (.94 + .12 * noise(h, 7, 5))[..., None]
put("oak", col.clip(0, 1), np.minimum(fine, 0) * 2.2 + d * .25, .30 - 1.1 * np.minimum(fine, 0) + .10 * noise(h, 24, 6) + .25 * scratches(h, 50, 20, 120, .1, 7))
h = H["pine"]
im = pic("hinoki_planks")
rows = [np.concatenate([cut(im, y, 104)], 0) for y in (166, 320)]
a = np.concatenate(rows, 0)
g = a.mean(2)
fine = g - fblur(g, 7)
sc = scratches(h, 190, 15, 160, .5, 9)
col = tone(a, (.60, .425, .265), .95) * (1 + .8 * fine[..., None]) * (1 - .10 * sc[..., None])
put("pine", col.clip(0, 1), np.minimum(fine, .02) * 4 - sc * .25, .44 - .8 * np.minimum(fine, 0) + .12 * noise(h, 30, 8) + .1 * sc)


# ---- lacquers: deep colour, a breath of orange peel, chips at the edges down to primer and steel -----------------------
def lacquer(name, colour, chip_colour, seed, wear, rough):
    h = H[name]
    peel = noise(h, 260, seed) * .7 + noise(h, 520, seed + 1) * .3
    n = noise(h, 90, seed + 2) * .55 + noise(h, 300, seed + 3) * .45
    e = np.abs(2 * Y(h) - 1) ** 14
    chip = ((n + e * .30 * wear) > .90).astype(float) * (wear > 0)
    prime = np.clip(fblur(chip, 1.6) * 3, 0, 1) * (1 - chip)
    sc = scratches(h, int(60 * max(wear, .15)), 15, 120, .4, seed + 4)
    dust = noise(h, 12, seed + 5) * .5 + noise(h, 50, seed + 6) * .5
    col = np.array(colour) * (.93 + .14 * dust[..., None])
    col = col * (1 - .35 * prime[..., None]) + np.array([.42, .38, .36]) * .35 * prime[..., None]
    col = col * (1 - .18 * sc[..., None]) + .06 * sc[..., None]
    col = col * (1 - chip[..., None]) + np.array(chip_colour) * chip[..., None]
    put(name, col.clip(0, 1), peel * .10 - fblur(chip, .7) * .35 - sc * .1, rough + .10 * dust + .25 * chip + .2 * prime + .22 * sc, chip * .9)


lacquer("red", (.60, .062, .048), (.50, .50, .52), 11, .8, .17)
lacquer("cream", (.87, .825, .73), (.50, .50, .52), 23, 0, .22)
lacquer("dark", (.155, .175, .215), (.45, .46, .48), 37, .6, .30)


# ---- metals -------------------------------------------------------------------------------------------------------------
def brushed(h, seed):
    r = np.random.default_rng(seed)
    a = np.repeat(r.random((h, 1)), W, 1) * .4 + noise(h, 40, seed + 1, h / 1.2) * .6
    return a - fblur(a, 6)


for name, colour, seed, rough in (("steel", (.60, .615, .64), 31, .36), ("brass", (.90, .665, .315), 47, .20)):
    h = H[name]
    b, d, s = brushed(h, seed), noise(h, 22, seed + 5) * .6 + noise(h, 110, seed + 6) * .4, scratches(h, 40, 20, 200, .3, seed + 7)
    put(name, (np.array(colour) * (.93 + .20 * b + .10 * d)[..., None] * (1 + .12 * s[..., None])).clip(0, 1), b * .12 - s * .12, rough + .22 * d + .12 * b, 1)
h = H["rivet"]  # a riveted steel seam, a rivet every 62.5 mm
yy, xx = np.mgrid[0:h, 0:W].astype(float)
dx, dy = (xx + .5) % 64 - 32, yy + .5 - h / 2
r = np.hypot(dx, dy)
dome = np.sqrt(np.clip(1 - (r / 10.5) ** 2, 0, 1)) * 4.2
edge = np.clip((np.minimum(yy, h - 1 - yy) - 1) / 3, 0, 1) * 1.6
ao = 1 - .55 * np.exp(-np.clip(r - 10, 0, 99) / 4) * (r > 10)
d = noise(h, 90, 71)
put("rivet", (np.array([.56, .575, .60]) * (.85 + .2 * d)[..., None] * ao[..., None]).clip(0, 1), dome + edge, .34 + .2 * d + .15 * (1 - ao), 1)
h = H["gold"]
d = noise(h, 200, 81)
put("gold", np.array([.95, .70, .30]) * (.92 + .1 * d)[..., None], 0, .26 + .1 * d, 1)
# ---- soft things ---------------------------------------------------------------------------------------------------------
h = H["wool"]  # the plaid, re-dyed: navy, cream, a red and a gold line
im = pic("wool_boucle").resize((256, 317), Image.LANCZOS)
a = np.asarray(im.crop((0, 40, 256, 40 + h)), float) / 255
a = np.tile(a, (1, 8, 1))
lum, warm = a.mean(2), a[..., 0] - a[..., 2]
t = np.clip((lum - .18) / .55, 0, 1)[..., None]
col = np.array([.075, .115, .235]) * (1 - t) + np.array([.80, .755, .66]) * t
gold = np.clip((warm - .28) / .25, 0, 1)[..., None]
col = col * (1 - gold) + np.array([.80, .50, .10]) * gold
pink = (np.clip((a[..., 0] - a[..., 1] - .10) / .10, 0, 1) * (warm < .30))[..., None]
col = col * (1 - pink) + np.array([.70, .10, .08]) * pink
put("wool", col.clip(0, 1), (lum - fblur(lum, 8)) * 3.0, .93)
h = H["leather"]
a = np.asarray(pic("brown_leather").resize((1024, 1024), Image.LANCZOS).crop((0, 100, 1024, 100 + h)), float) / 255
d = np.asarray(pic("brown_leather", "disp").resize((1024, 1024), Image.LANCZOS).crop((0, 100, 1024, 100 + h)), float) / 255
a, d = np.tile(a, (1, 2, 1)), np.tile(d, (1, 2))
g = a.mean(2)
patina = noise(h, 9, 91) * .6 + noise(h, 34, 92) * .4
put("leather", ((np.array([.155, .235, .365]) * (1 + 2.6 * (g - g.mean())[..., None])) * (.82 + .36 * patina)[..., None]).clip(0, 1), (d - fblur(d, 12)) * 2.6 - (g - fblur(g, 6)) * 3, .34 + .22 * patina)
h = H["piping"]  # a round cord sewn into leather, stitches either side
yy, xx = np.mgrid[0:h, 0:W].astype(float)
dy = yy + .5 - h / 2
cord = np.sqrt(np.clip(1 - (dy / 7.5) ** 2, 0, 1)) * 6
sx = (xx % 16) / 16
stitch = (np.abs(np.abs(dy) - 11.5) < 1.6) * np.sqrt(np.clip(1 - ((sx - .5) / .36) ** 2, 0, 1))
gap = np.exp(-((np.abs(dy) - 8.2) / 1.2) ** 2)
base = np.array([.125, .185, .30]) * (.9 + .2 * noise(h, 200, 95))[..., None] * (1 - .55 * gap[..., None])
put("piping", (base * (1 - stitch[..., None]) + np.array([.86, .76, .58]) * stitch[..., None]).clip(0, 1), cord + stitch * 1.3 - gap, .40 + .3 * stitch)
h = H["snow"]
n1, n2, n3 = noise(h, 40, 61), noise(h, 180, 62), rng.random((h, W))
grain = n3 - fblur(n3, 1.5)
put("snow", (np.array([.905, .93, .975]) * (.955 + .05 * n1 + .02 * n2 + .05 * grain)[..., None]).clip(0, 1), n1 * 5 + n2 * 1.4 + fblur(n3, 1.0) * 1.6, .62 - .25 * (n3 > .985))
h = H["rubber"]
yy = np.arange(h)[:, None] + .5 - h / 2
put("rubber", np.array([.045, .046, .05]) * (.9 + .25 * noise(h, 160, 65))[..., None], np.sqrt(np.clip(1 - (yy / 11) ** 2, 0, 1)) * 5 * np.ones((1, W)), .52 + .1 * noise(h, 90, 66))
h = H["grate"]  # steel grating, wet snow in its holes
yy, xx = np.mgrid[0:h, 0:W].astype(float)
bx, by = np.abs((xx + .5) % 32 - 16), np.abs((yy + .5) % 32 - 16)
bar = np.clip(np.maximum(bx - 11.5, by - 12.5) / 1.5, 0, 1)
teeth = np.clip(np.sin(xx / 8 * math.pi), 0, 1) * (by > 13)
fill = np.clip((noise(h, 26, 67) * .6 + noise(h, 90, 68) * .4 - .47) * 6, 0, 1) * (1 - bar)
hole = np.array([.025, .03, .035]) * (1 - fill[..., None]) + np.array([.78, .83, .90]) * fill[..., None]
put("grate", (hole * (1 - bar[..., None]) + np.array([.52, .54, .565]) * (.85 + .2 * noise(h, 100, 69))[..., None] * bar[..., None]).clip(0, 1), bar * 5 + teeth * .8 + fill * 3.4, .34 + .3 * fill * (1 - bar), bar)
put("glow", np.array([1.0, .82, .54]), 0, .3)
# ---- enamel plates and pictures, drawn four times as large ------------------------------------------------------------------
Q = 4
F = lambda px: ImageFont.truetype(str(ROOT / "Assets/ThirdParty/Anton/Anton.ttf"), int(px * Q))
hexa = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
NAVY, CREAM, GOLD, RED, PINK, SKY = map(hexa, ("14213d", "f4ead2", "e8b04a", "b51a16", "e0347f", "3f7fc0"))
strip = Image.new("RGB", (W, 256), hexa("d8ccb4"))
relief = Image.new("L", (W, 256), 128)
gloss = Image.new("L", (W, 256), 45)  # roughness
shiny = Image.new("L", (W, 256), 0)


def plate(name, paint, gold_mask=True):
    x, y, w, h = DECAL[name]
    im = Image.new("RGB", (w * Q, h * Q), CREAM)
    hi = Image.new("L", im.size, 128)
    paint(ImageDraw.Draw(im), ImageDraw.Draw(hi), w * Q, h * Q, im)
    im, hi = im.resize((w, h), Image.LANCZOS), hi.resize((w, h), Image.LANCZOS)
    at = (x, 256 - y - h)
    strip.paste(im, at)
    relief.paste(hi, at)
    if gold_mask:
        p = np.asarray(im, float)
        m = (np.abs(p - np.array(GOLD)).sum(2) < 60)
        shiny.paste(Image.fromarray((m * 255).astype("uint8")), at)


def text(d, hi, xy, s, size, fill, shade=None, up=190, track=0):
    f = F(size)
    if track:
        w = sum(d.textlength(c, f) + track * Q for c in s) - track * Q
        x = xy[0] - w / 2
        for c in s:
            for o, col in (((3 * Q, 3 * Q), shade), ((0, 0), fill)):
                if col:
                    d.text((x + o[0] * size / 100, xy[1] + o[1] * size / 100), c, col, f, "lm")
            hi.text((x, xy[1]), c, up, f, "lm")
            x += d.textlength(c, f) + track * Q
        return
    if shade:
        d.text((xy[0] + 3 * Q * size / 100, xy[1] + 3 * Q * size / 100), s, shade, f, "mm")
    d.text(xy, s, fill, f, "mm")
    hi.text(xy, s, up, f, "mm")


def peaks(d, hi, x0, y0, w, h, rock=(236, 242, 250), shade=(150, 178, 214)):
    """The Alpspace mountains: a tall peak with a snow edge, a small one beside it."""
    P = lambda *q: [(x0 + a * w, y0 + b * h) for a, b in q]
    d.polygon(P((.50, 1), (.76, .34), (1.04, 1)), shade)
    d.polygon(P((.76, .34), (.70, .50), (.755, .56), (.80, .50), (.85, .57)), rock)
    d.polygon(P((-.04, 1), (.40, .02), (.84, 1)), rock)
    d.polygon(P((.40, .02), (.84, 1), (.46, 1), (.52, .66), (.42, .50), (.47, .30)), shade)
    hi.polygon(P((-.04, 1), (.40, .02), (.84, 1)), 165)


def crest(d, hi, w, h, im):
    d.rectangle((0, 0, w, h), RED)
    c, r = w / 2, w / 2 - 4 * Q
    ring = lambda q, col, z=None: (d.ellipse((c - q, c - q, c + q, c + q), col), hi.ellipse((c - q, c - q, c + q, c + q), z) if z else None)
    ring(r, GOLD, 200)
    ring(r - 6 * Q, NAVY, 150)
    ring(r - 34 * Q, GOLD, 200)
    ring(r - 37 * Q, PINK, 140)
    m = Image.new("L", im.size, 0)
    q = r - 37 * Q
    ImageDraw.Draw(m).ellipse((c - q, c - q, c + q, c + q), 255)
    inner = im.copy()
    di = ImageDraw.Draw(inner)
    for k in range(12):
        t = k / 12
        di.rectangle((0, c - q + 2 * q * t, w, c - q + 2 * q * (t + .1)), tuple(int(a * (1 - t) + b * t) for a, b in zip(PINK, hexa("f7a24a"))))
    di.ellipse((c + 18 * Q, c - 62 * Q, c + 52 * Q, c - 28 * Q), CREAM)
    peaks(di, hi, c - q * .98, c - q * .52, q * 1.96, q * 1.10)
    di.polygon([(0, c + q * .58), (c - q * .2, c + q * .42), (c + q * .4, c + q * .66), (w, c + q * .50), (w, h), (0, h)], NAVY)
    im.paste(inner, (0, 0), m)
    f = F(22)
    for s, mid, flip in (("ALPSPACE", -90, 1), ("SKI & RIDE", 90, -1)):  # letters round the ring
        step = 13.2 if flip > 0 else 10.8
        for k, ch in enumerate(s):
            ang = math.radians(mid + flip * (k - (len(s) - 1) / 2) * step)
            t = Image.new("L", (60 * Q, 60 * Q), 0)
            ImageDraw.Draw(t).text((30 * Q, 30 * Q), ch, 255, f, "mm")
            t = t.rotate(-math.degrees(ang) - 90 if flip > 0 else -math.degrees(ang) + 90, Image.BICUBIC)
            rr = r - 20 * Q
            at = (int(c + math.cos(ang) * rr - 30 * Q), int(c + math.sin(ang) * rr - 30 * Q))
            im.paste(Image.new("RGB", t.size, CREAM), at, t)


def word(d, hi, w, h, im):
    d.rectangle((0, 0, w, h), NAVY)
    d.rectangle((5 * Q, 5 * Q, w - 5 * Q, h - 5 * Q), None, GOLD, int(2.5 * Q))
    d.rectangle((10 * Q, 10 * Q, w - 10 * Q, h - 10 * Q), None, GOLD, Q)
    text(d, hi, (w / 2, h / 2 - 2 * Q), "ALPSPACE", 78, CREAM, RED, track=30)
    for s in (-1, 1):
        x = w / 2 + s * 405 * Q
        peaks(d, hi, x - 52 * Q, h / 2 - 32 * Q, 104 * Q, 60 * Q)
        d.line((x - 60 * Q, h / 2 + 29 * Q, x + 60 * Q, h / 2 + 29 * Q), GOLD, 3 * Q)


def seven(d, hi, w, h, im):
    d.rectangle((0, 0, w, h), RED)
    d.ellipse((3 * Q, 3 * Q, w - 3 * Q, h - 3 * Q), GOLD)
    hi.ellipse((3 * Q, 3 * Q, w - 3 * Q, h - 3 * Q), 200)
    d.ellipse((8 * Q, 8 * Q, w - 8 * Q, h - 8 * Q), CREAM)
    d.ellipse((13 * Q, 13 * Q, w - 13 * Q, h - 13 * Q), None, NAVY, 2 * Q)
    text(d, hi, (w / 2, h / 2 - 3 * Q), "7", 78, NAVY, up=175)


def load(d, hi, w, h, im):
    d.rectangle((0, 0, w, h), NAVY)
    d.rectangle((5 * Q, 5 * Q, w - 5 * Q, h - 5 * Q), None, GOLD, 2 * Q)
    text(d, hi, (w / 2, h * .33), "6 RIDERS", 50, CREAM)
    text(d, hi, (w / 2, h * .74), "MAX 510 KG  ·  CAR No 7", 21, GOLD)


def mats(d, hi, w, h, im):
    d.rectangle((0, 0, w, h), CREAM)
    d.rectangle((5 * Q, 5 * Q, w - 5 * Q, h - 5 * Q), None, RED, 3 * Q)
    text(d, hi, (w / 2, h * .33), "KEEP YOUR TIPS UP", 40, RED)
    text(d, hi, (w / 2, h * .73), "SKIS, BOARDS AND SLEDS IN THE RACK", 19, NAVY)


def window(d, hi, w, h, im):
    for y in range(h):
        t = y / h
        d.line((0, y, w, y), tuple(int(a * (1 - t) + b * t) for a, b in zip((120, 150, 185), (38, 46, 62))))


def lit(d, hi, w, h, im):
    for y in range(h):
        t = y / h
        d.line((0, y, w, y), tuple(int(a * (1 - t) + b * t) for a, b in zip((196, 150, 96), (70, 46, 34))))


def poster(d, hi, w, h, im):
    for y in range(h):
        t = y / h
        d.line((0, y, w, y), tuple(int(a * (1 - t) + b * t) for a, b in zip((38, 92, 160), (248, 196, 128))))
    d.ellipse((w * .60, h * .16, w * .84, h * .16 + w * .24), CREAM)
    peaks(d, hi, -w * .10, h * .24, w * 1.25, h * .42)
    d.polygon([(0, h * .66), (w * .45, h * .56), (w, h * .70), (w, h), (0, h)], CREAM)
    d.polygon([(0, h * .74), (w * .6, h * .62), (w, h * .72), (w, h), (0, h)], (222, 230, 244))
    d.line((0, h * .10, w, h * .34), NAVY, 2 * Q)
    x, y = w * .30, h * .172
    d.line((x, y, x, y + 14 * Q), NAVY, 2 * Q)
    d.rounded_rectangle((x - 17 * Q, y + 14 * Q, x + 17 * Q, y + 38 * Q), 5 * Q, RED)
    d.rectangle((x - 13 * Q, y + 18 * Q, x + 13 * Q, y + 27 * Q), CREAM)
    text(d, hi, (w / 2, h * .81), "ALPSPACE", 34, RED, up=128)
    text(d, hi, (w / 2, h * .925), "TEN MOUNTAINS, ONE HUT", 13, NAVY, up=128)


def karte(d, hi, w, h, im):
    """A painted piste map in a frame: hut in the middle, runs down from the peaks."""
    for y in range(h):
        t = y / h
        d.line((0, y, w, y), tuple(int(a * (1 - t) + b * t) for a, b in zip((112, 168, 214), (226, 236, 246))))
    r = np.random.default_rng(5)
    for k, (x, s, y) in enumerate(((.02, .5, .20), (.55, .52, .16), (.28, .56, .10), (-.12, .42, .44), (.66, .46, .42))):
        peaks(d, hi, x * w, y * h, s * w, .74 * h, (246, 249, 253), (176, 198, 226))
    d.polygon([(0, h * .80), (w * .4, h * .70), (w, h * .82), (w, h), (0, h)], (240, 245, 251))
    for k, (x0, y0, x1, col) in enumerate(((.24, .36, .40, SKY), (.52, .24, .50, RED), (.52, .24, .60, NAVY), (.76, .38, .58, SKY), (.10, .60, .42, (40, 140, 80)))):
        t = np.linspace(0, 1, 40)
        p = [((x0 + (x1 - x0) * q + .022 * math.sin(q * 15 + k)) * w, (y0 + (.80 - y0) * q) * h) for q in t]
        d.line(p, col, 3 * Q, "curve")
        d.ellipse((p[0][0] - 5 * Q, p[0][1] - 5 * Q, p[0][0] + 5 * Q, p[0][1] + 5 * Q), col)
    d.line((w * .50, h * .80, w * .52, h * .24), (30, 30, 36), Q)
    d.polygon([(w * .46, h * .82), (w * .50, h * .75), (w * .54, h * .82)], RED)
    d.rectangle((w * .47, h * .82, w * .53, h * .87), (120, 72, 40))
    for _ in range(70):
        x, y = r.uniform(0, w), r.uniform(h * .74, h * .98)
        if abs(x - w * .5) > w * .08:
            d.polygon([(x, y - 9 * Q), (x - 3.4 * Q, y), (x + 3.4 * Q, y)], (38, 78, 66))
    d.rectangle((0, 0, w, 21 * Q), NAVY)
    text(d, hi, (w / 2, 10 * Q), "PISTE MAP", 15, CREAM, up=128)


def badge(d, hi, w, h, im):  # the clean emblem: for the front and the lantern of the sign
    d.rectangle((0, 0, w, h), NAVY)
    peaks(d, hi, w * .10, h * .18, w * .80, h * .60)
    d.line((w * .10, h * .80, w * .90, h * .80), GOLD, 4 * Q)


def arrow(d, hi, w, h, im):
    d.rectangle((0, 0, w, h), RED)
    d.polygon([(w * .16, h * .36), (w * .58, h * .36), (w * .58, h * .14), (w * .88, h * .5), (w * .58, h * .86), (w * .58, h * .64), (w * .16, h * .64)], CREAM)


for n, f in (("crest", crest), ("word", word), ("seven", seven), ("load", load), ("mats", mats), ("window", window), ("lit", lit), ("poster", poster), ("map", karte), ("badge", badge), ("arrow", arrow)):
    plate(n, f, n not in ("window", "lit", "poster", "map", "badge"))
d = noise(256, 60, 101) * .6 + noise(256, 240, 102) * .4
m = np.asarray(shiny, float) / 255
put("decal", ((np.asarray(strip, float) / 255) * (.95 + .08 * d)[..., None]).clip(0, 1), fblur(np.asarray(relief, float) / 255, .8) * 5 + d * .05, .13 + .10 * d + .10 * m, m)

# ---- light caught in hollows, slopes from heights, and out ------------------------------------------------------------------
for name, _ in ROWS:
    y, h = STRIP[name]
    s = slice(W - y - h, W - y)
    q = HGT[s]
    cav = q - fblur(q, 3)
    C[s] *= np.clip(1 + cav * (.05 if name not in ("rivet", "grate", "snow") else .02), .72, 1.10)[..., None]
    gx = (np.roll(q, -1, 1) - np.roll(q, 1, 1)) / 2
    gy = np.zeros_like(q)
    gy[1:-1] = (q[2:] - q[:-2]) / 2
    k = {"snow": 1.0, "leather": 1.0, "wool": .8, "rivet": .8, "grate": .8, "piping": .8, "decal": 1.2}.get(name, 1.3)
    l = np.sqrt(gx * gx * k * k + gy * gy * k * k + 1)
    if name == ROWS[0][0]:
        NX, NY = np.zeros((W, W)), np.zeros((W, W))
    NX[s], NY[s] = -gx * k / l, gy * k / l  # v runs up, rows run down
OUT.mkdir(parents=True, exist_ok=True)
b = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype("uint8")
Image.fromarray(b(C), "RGB").save(OUT / "Cabin.png", optimize=True)
Image.fromarray(b(np.stack([np.clip(RGH, .06, 1), NY * .5 + .5, MET, NX * .5 + .5], 2)), "RGBA").save(OUT / "CabinSurface.png", optimize=True)
look = np.concatenate([b(C), b(np.stack([NX * .5 + .5, NY * .5 + .5, np.sqrt(np.clip(1 - NX ** 2 - NY ** 2, 0, 1))], 2)), b(np.stack([RGH, RGH, MET], 2))], 1)
Image.fromarray(look).resize((W * 3 // 2, W // 2), Image.LANCZOS).save(ROOT / "output/gondola/sheet.jpg", quality=90)
Image.fromarray(b(C)[W - sum(STRIP["decal"]):W - STRIP["decal"][0]]).save(ROOT / "output/gondola/decals.jpg", quality=92)
print("sheet", [(f, (OUT / f).stat().st_size // 1024) for f in ("Cabin.png", "CabinSurface.png")])
