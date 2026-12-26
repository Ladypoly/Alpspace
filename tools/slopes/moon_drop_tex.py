"""Paints what Moon Drop needs: python tools/slopes/moon_drop_tex.py trim|puff|planet|heaven
Trim.png, 1024 x 4096: the upper half is the Village Run's sheet as it is (the alpine things), the lower half what was built for the moon: signs, small pictures, container walls, foil, machinery, sintered ground, the inside and the skin of a ship."""
import math
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as nd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "Assets/Alpspace/Moon"
g = np.random.default_rng(7)
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))


def fbm(h, w, size, seed, octaves=5, fall=.5):
    """Soft bumps 0 to 1 that repeat across the width (and the height)."""
    r, out, a, tot = np.random.default_rng(seed), np.zeros((h, w)), 1.0, 0
    for o in range(octaves):
        s = max(1, size / 2 ** o)
        n, m = max(1, round(h / s)), max(1, round(w / s))
        out += a * nd.zoom(np.pad(r.random((n, m)), ((2, 2), (2, 2)), "wrap"), ((h) / n, (w) / m), order=3, mode="grid-wrap", grid_mode=True)[int(2 * h / n):int(2 * h / n) + h, int(2 * w / m):int(2 * w / m) + w]
        tot += a
        a *= fall
    return np.clip(out / tot, 0, 1)


class Band:
    """A strip 1024 wide: colour, height and own light. The height gives edges their light and shade."""

    def __init__(self, col, h=256, w=1024):
        self.c, self.z, self.a = np.ones((h, w, 3)) * col, np.zeros((h, w)), np.zeros((h, w))
        self.h, self.w = h, w

    def at(self, x0, y0, x1, y1):
        return np.s_[max(0, int(y0)):int(y1), max(0, int(x0)):int(x1)]

    def plate(self, x0, y0, x1, y1, col=None, z=1.0, tone=0.0, r=3):
        s = self.at(x0, y0, x1, y1)
        hh, ww = self.z[s].shape
        if not hh or not ww:
            return
        y, x = np.mgrid[:hh, :ww]
        e = np.minimum(np.minimum(x, ww - 1 - x), np.minimum(y, hh - 1 - y))
        self.z[s] += z * np.clip((e + .5) / r, 0, 1)
        if col is not None:
            self.c[s] = col
        self.c[s] *= 1 + tone

    def groove(self, x0, y0, x1, y1, deep=1.0, dark=.55):
        s = self.at(x0, y0, x1, y1)
        self.z[s] -= deep
        self.c[s] *= dark

    def rivets(self, x0, y0, x1, y1, step=12, r=1.7):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        for k in range(n + 1):
            x, y = x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n
            ys, xs = np.mgrid[int(y) - 3:int(y) + 4, int(x) - 3:int(x) + 4]
            ok = (ys >= 0) & (ys < self.h)
            xs = xs % self.w
            d = np.hypot(ys - y, (xs - x + self.w / 2) % self.w - self.w / 2)
            self.z[ys[ok], xs[ok]] += np.clip(1 - d[ok] / r, 0, 1) * 1.2

    def done(self, relief=.34, grime=.35, seed=1, wear=.5, wearcol=(.62, .64, .68)):
        z = nd.gaussian_filter(self.z, .6, mode=("nearest", "wrap"))
        dy, dx = np.gradient(z)
        dx = (np.roll(z, -1, 1) - np.roll(z, 1, 1)) / 2
        c = self.c * np.clip(1 + relief * (-dy * -1.0 + dx * .45)[..., None], .35, 1.7)
        low = nd.gaussian_filter(z, 7, mode=("nearest", "wrap")) - z
        c *= np.clip(1 - .22 * np.clip(low, 0, 3), .3, 1)[..., None]
        edge = np.clip(nd.gaussian_filter(np.abs(dx) + np.abs(dy), 1.1, mode=("nearest", "wrap")) * 1.4, 0, 1) * smooth(.52, .72, fbm(self.h, self.w, 34, seed + 5)) * wear
        c = c * (1 - edge[..., None]) + np.array(wearcol) * edge[..., None]
        big, fine = fbm(self.h, self.w, 200, seed), fbm(self.h, self.w, 14, seed + 1, 3)
        streak = nd.uniform_filter1d(fbm(self.h, self.w, 10, seed + 2, 3), 70, axis=0, mode="nearest")
        c *= (1 - grime * (.55 * smooth(.45, .75, big) + .45 * smooth(.5, .64, streak)) + .10 * (fine - .5))[..., None]
        return np.dstack([np.clip(c, 0, 1), np.clip(self.a, 0, 1)])


def hull():
    """The skin of the ship: plates in rows, screwed on, an access hatch, vents, a line of red, scorched where she came down."""
    b = Band((.70, .71, .72))
    rows = [0, 58, 122, 190, 256]
    for j, (y0, y1) in enumerate(zip(rows[:-1], rows[1:])):
        x = -int(g.integers(0, 60))
        while x < 1024:
            w = int(g.choice([92, 128, 128, 164, 196]))
            if x < 1024 <= x + w or x + w > 1000:
                w = 1024 - x
            b.plate(x + 1, y0 + 1, x + w - 1, y1 - 1, z=1.0 + g.uniform(-.3, .4), tone=g.uniform(-.13, .07))
            b.groove(x + w - 1, y0, x + w + 1, y1, .6, .5)
            b.rivets(max(0, x) + 7, y0 + 6, x + w - 7, y0 + 6, 13)
            b.rivets(max(0, x) + 7, y1 - 6, x + w - 7, y1 - 6, 13)
            x += w
        b.groove(0, y1 - 1, 1024, y1 + 1, .6, .5)
    for x, y, w, h in ((150, 70, 44, 40), (610, 134, 58, 44), (850, 12, 40, 34)):
        b.plate(x, y, x + w, y + h, (.60, .61, .63), 1.6, r=4)
        b.groove(x + 5, y + 5, x + w - 5, y + 7, .5, .6), b.groove(x + 5, y + h - 7, x + w - 5, y + h - 5, .5, .6)
        b.plate(x + w * .4, y + h * .42, x + w * .6, y + h * .58, (.30, .31, .33), .8, r=2)
    for k in range(9):
        b.groove(340 + k * 9, 136, 345 + k * 9, 178, 1.4, .3)
    b.c[122:128] = (.62, .10, .07)
    b.c[131:133] = (.62, .10, .07)
    o = b.done(seed=11, grime=.34, wear=.7)
    burn = smooth(.55, .80, fbm(256, 1024, 260, 31))[..., None]
    o[..., :3] = o[..., :3] * (1 - burn * .72) + np.array([.10, .075, .06]) * burn * .72
    return o


def inner():
    """What one sees inside her: quilted insulation between frames, trays of cable, pipes, small boxes and lamps."""
    b = Band((.40, .41, .43))
    for y in (18, 64, 110):  # quilts: soft squares
        for k in range(16):
            x = k * 64
            yy, xx = np.mgrid[:44, :62]
            s = b.at(x + 1, y, x + 63, y + 44)
            q = np.sin(np.pi * xx / 62) ** .5 * np.sin(np.pi * yy / 44) ** .5
            b.z[s] += 3.0 * q
            b.c[s] = np.array([.62, .58, .50]) * (.92 + .12 * g.random())
    b.plate(0, 156, 1024, 160, (.22, .23, .25), 1.5), b.plate(0, 214, 1024, 219, (.22, .23, .25), 1.5)
    for k, (y, r, c) in enumerate(((165, 4, (.70, .28, .06)), (174, 3, (.12, .13, .15)), (181, 3, (.12, .13, .15)), (188, 4, (.10, .30, .50)), (197, 5, (.55, .56, .58)), (207, 3, (.66, .54, .10)))):  # the tray and what lies in it
        yy = np.arange(256)[:, None] - (y + (1.6 * np.sin(np.arange(1024) * 2 * np.pi / 256 * (1 + k % 3) + k)) * (k in (1, 2, 5)))
        m = np.abs(yy) < r
        b.c = np.where(m[..., None], c, b.c)
        b.z += np.where(m, np.sqrt(np.clip(1 - (yy / r) ** 2, 0, 1)) * r * .8, 0)
    for k in range(8):
        b.plate(k * 128 + 60, 158, k * 128 + 68, 216, (.30, .31, .33), 2.2)
    for y0, y1, c in ((224, 252, (.34, .35, .37)), (0, 14, (.30, .31, .33))):
        b.plate(0, y0, 1024, y1, c, 1.6), b.rivets(6, (y0 + y1) / 2, 1018, (y0 + y1) / 2, 22)
    for x, y in ((90, 70), (420, 24), (770, 116), (600, 70)):
        b.plate(x, y, x + 40, y + 34, (.26, .27, .29), 4)
        for q, c in enumerate(((.1, .9, .4), (1, .55, .1), (.9, .1, .06))):
            b.c[y + 8:y + 12, x + 7 + q * 9:x + 12 + q * 9] = c
            b.a[y + 8:y + 12, x + 7 + q * 9:x + 12 + q * 9] = 1
    return b.done(seed=21, grime=.45, wear=.4)


def conc():
    """Ground baked to stone by the sun: big slabs, printed in layers."""
    b = Band((.58, .57, .555))
    b.z += np.sin(np.arange(256) * 2 * np.pi / 8)[:, None] * .22 + fbm(256, 1024, 40, 41) * 1.2
    for x in range(0, 1024, 256):
        b.groove(x, 0, x + 3, 256, 1.6, .55)
        for y in (30, 226):
            b.plate(x + 24, y - 5, x + 34, y + 5, (.35, .35, .36), 1.2, r=4)
    b.groove(0, 126, 1024, 129, 1.4, .55)
    return b.done(seed=43, grime=.30, wear=.3, wearcol=(.75, .74, .72))


def machine():
    """Machinery: housings, louvres, pipes with flanges, coils."""
    b = Band((.30, .31, .33))
    x = 0
    k = 0
    while x < 1024:
        w = min(int(g.choice([64, 96, 128])), 1024 - x)
        kind = k % 4
        if kind == 0:
            b.plate(x + 2, 8, x + w - 2, 248, (.52, .53, .55), 3)
            for y in range(28, 230, 13):
                b.groove(x + 12, y, x + w - 12, y + 6, 2.0, .35)
        elif kind == 1:
            for r, y in ((26, 50), (18, 112), (34, 190)):
                yy = np.arange(256)[:, None] - y
                m = np.abs(yy) < r
                s = np.s_[:, x:x + w]
                b.c[s] = np.where(m[..., None], (.60, .59, .56), b.c[s])
                b.z[s] += np.where(m, np.sqrt(np.clip(1 - (yy / r) ** 2, 0, 1)) * r * .3, 0)
                b.plate(x + w * .4, y - r - 4, x + w * .4 + 12, y + r + 4, (.42, .42, .43), 2)
        elif kind == 2:
            b.plate(x + 2, 6, x + w - 2, 118, (.50, .24, .10), 3), b.plate(x + 2, 126, x + w - 2, 250, (.44, .45, .47), 3)
            b.rivets(x + 10, 14, x + w - 10, 14, 12), b.rivets(x + 10, 110, x + w - 10, 110, 12)
            b.plate(x + w * .25, 150, x + w * .75, 215, (.16, .17, .19), 2)
            b.c[160:166, x + int(w * .3):x + int(w * .5)] = (.2, 1, .6)
            b.a[160:166, x + int(w * .3):x + int(w * .5)] = 1
        else:
            for q in range(0, w, 8):
                b.z[:, x + q:x + q + 8] += np.sin(np.linspace(0, np.pi, min(8, 1024 - x - q)))[None] * 2.5
            b.c[:, x:x + w] = (.62, .36, .16)
            b.plate(x, 0, x + w, 16, (.3, .3, .32), 2), b.plate(x, 240, x + w, 256, (.3, .3, .32), 2)
        x += w
        k += 1
    return b.done(seed=52, grime=.45, wear=.6)


def foil():
    """Gold foil, crumpled."""
    r = np.random.default_rng(61)
    p = np.stack([r.uniform(0, 256, 700), r.uniform(0, 1024, 700)], 1)
    q = np.concatenate([p + [0, d] for d in (-1024, 0, 1024)])
    from scipy.spatial import cKDTree
    yy, xx = np.mgrid[:256, :1024]
    d, i = cKDTree(q).query(np.stack([yy + 9 * fbm(256, 1024, 40, 62), xx], -1).reshape(-1, 2), k=2)
    i = (i % 700).reshape(256, 1024, 2)
    d = d.reshape(256, 1024, 2)
    face = r.uniform(.25, 1.25, 700)[i[..., 0]] + .25 * (fbm(256, 1024, 12, 63) - .5)
    edge = np.clip(1 - (d[..., 1] - d[..., 0]) / 1.6, 0, 1)
    c = np.array([.80, .50, .15]) * face[..., None] ** 1.3 + np.array([.9, .75, .45]) * (edge * r.uniform(.0, .6, 700)[i[..., 0]])[..., None]
    c[126:130] *= .5
    return np.dstack([np.clip(c, 0, 1), np.zeros((256, 1024))])


def crate_wall():
    """The wall of a container: deep folds between two rails, light grey, to be tinted."""
    b = Band((.84, .84, .84))
    x = np.arange(1024) % 64
    f = np.clip(np.minimum(x, 64 - x) / 6 - 1.4, -1, 1)
    b.z += (f * 3.2)[None] * smooth(0, 1, np.minimum(np.arange(256) - 22, 233 - np.arange(256)) / 3)[:, None]
    b.c *= (1 + .06 * f)[None, :, None]
    for y0, y1 in ((0, 22), (234, 256)):
        b.plate(0, y0, 1024, y1, (.78, .78, .78), 3)
    return b.done(seed=71, grime=.42, wear=.9, relief=.22, wearcol=(.42, .27, .20))


def text(im, xy, s, size, col, bold=True, anchor="mm"):
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype("C:/Windows/Fonts/" + ("bahnschrift.ttf" if bold else "segoeui.ttf"), size)
    if bold:
        try:
            f.set_variation_by_axes([700, 100])
        except Exception:
            pass
    d.text(xy, s, font=f, fill=col, anchor=anchor)


def edelweiss(d, cx, cy, r, white=(250, 248, 240), heart=(236, 178, 40)):
    for k in range(9):
        a = k * 2 * math.pi / 9
        w = .30
        p = [(cx + math.cos(a) * r * .15, cy + math.sin(a) * r * .15), (cx + math.cos(a - w) * r * .62, cy + math.sin(a - w) * r * .62), (cx + math.cos(a) * r * (1 if k % 2 else .86), cy + math.sin(a) * r * (1 if k % 2 else .86)), (cx + math.cos(a + w) * r * .62, cy + math.sin(a + w) * r * .62)]
        d.polygon(p, white, (190, 190, 180))
    for k in range(7):
        a = k * 2 * math.pi / 6
        q = 0 if k == 6 else r * .20
        d.ellipse([cx + math.cos(a) * q - r * .11, cy + math.sin(a) * q - r * .11, cx + math.cos(a) * q + r * .11, cy + math.sin(a) * q + r * .11], heart, (150, 100, 20))


def pictures(row):
    """Two rows of small pictures, four of 256 pixels each; alpha: they glow."""
    S = 4
    im, lo = Image.new("RGB", (1024 * S, 256 * S), (40, 42, 46)), Image.new("L", (1024 * S, 256 * S), 0)
    d, l = ImageDraw.Draw(im), ImageDraw.Draw(lo)
    R = lambda x, y, x1, y1, c, r=0, w=0: d.rounded_rectangle([x * S, y * S, x1 * S - 1, y1 * S - 1], r * S, c)
    L = lambda x, y, x1, y1, v, r=0: l.rounded_rectangle([x * S, y * S, x1 * S - 1, y1 * S - 1], r * S, v)
    if row == 0:  # the base's sign, 512 wide; the button; a porthole with someone's room behind it
        R(0, 0, 512, 256, (18, 44, 58)), R(10, 10, 502, 246, (232, 226, 208), 14), R(16, 16, 496, 240, (22, 60, 76), 10)
        edelweiss(d, 84 * S, 128 * S, 58 * S)
        text(im, (320 * S, 94 * S), "EDELWEISS", 62 * S, (250, 244, 228))
        text(im, (316 * S, 166 * S), "MOON BASE", 52 * S, (244, 178, 60))
        L(16, 16, 496, 240, 150, 10)
        cx, cy = 640, 128
        for r, c, a in ((126, (52, 54, 58), 0), (112, (238, 188, 30), 0), (100, (30, 31, 34), 0), (88, (150, 12, 8), 160), (80, (226, 26, 14), 255), (66, (244, 52, 30), 255)):
            d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], c)
            if a:
                l.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], a)
        text(im, (cx * S, cy * S), "GO", 74 * S, (255, 236, 220))
        cx = 896
        for r, c in ((126, (96, 98, 102)), (110, (60, 62, 66)), (98, (255, 196, 112))):
            d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], c)
        l.ellipse([(cx - 98) * S, (cy - 98) * S, (cx + 98) * S, (cy + 98) * S], 235)
        R(826, 150, 966, 214, (176, 86, 40), 6), R(850, 118, 880, 152, (120, 50, 30), 3), R(900, 126, 944, 152, (90, 120, 70), 4), d.line([(896 * S, 34 * S), (896 * S, 80 * S)], (90, 40, 20), 3 * S), d.polygon([(872 * S, 100 * S), (920 * S, 100 * S), (906 * S, 76 * S), (886 * S, 76 * S)], (255, 240, 190))
        for k in range(12):
            a = k * math.pi / 6
            d.ellipse([(cx + 118 * math.cos(a) - 4) * S, (cy + 118 * math.sin(a) - 4) * S, (cx + 118 * math.cos(a) + 4) * S, (cy + 118 * math.sin(a) + 4) * S], (150, 152, 156))
    else:  # container doors, hazard stripes, solar cells, a control panel
        R(0, 0, 256, 256, (205, 205, 205))
        for x in (6, 131):
            R(x, 8, x + 119, 248, (222, 222, 222), 3)
            for q in (30, 88):
                R(x + q, 0, x + q + 7, 256, (120, 122, 126)), R(x + q - 5, 110, x + q + 12, 122, (90, 92, 96), 2), R(x + q - 5, 200, x + q + 12, 208, (90, 92, 96), 2)
        text(im, (66 * S, 60 * S), "ALP 07", 26 * S, (40, 42, 48)), text(im, (190 * S, 60 * S), "KAESE", 28 * S, (40, 42, 48)), text(im, (190 * S, 160 * S), "12 t", 26 * S, (40, 42, 48))
        hz = Image.new("RGB", (256 * S, 256 * S), (30, 31, 34))
        for k in range(-5, 7):
            ImageDraw.Draw(hz).polygon([(k * 64 * S, 256 * S), ((32 + k * 64) * S, 256 * S), ((160 + k * 64) * S, 0), ((128 + k * 64) * S, 0)], (240, 180, 20))
        im.paste(hz, (256 * S, 0))
        R(512, 0, 768, 256, (170, 174, 182))
        for i in range(6):
            for j in range(6):
                R(514 + i * 42.4, 2 + j * 42.4, 514 + i * 42.4 + 40, 2 + j * 42.4 + 40, (16 + 5 * ((i * 3 + j) % 3), 26 + 4 * ((i + j * 5) % 3), 74 + 8 * ((i + j) % 3)), 5)
                for q in (13, 27):
                    d.line([((514 + i * 42.4) * S, (2 + j * 42.4 + q) * S), ((554 + i * 42.4) * S, (2 + j * 42.4 + q) * S)], (120, 130, 160), S)
        R(768, 0, 1024, 256, (46, 48, 54)), R(780, 14, 900, 104, (8, 26, 30), 6), L(780, 14, 900, 104, 200, 6)
        y0 = None
        pts = [((784 + k) * S, (60 + 26 * math.sin(k * .11) * math.sin(k * .031 + .6)) * S) for k in range(112)]
        d.line(pts, (70, 255, 190), 3 * S)
        for i in range(5):
            for j in range(4):
                c = ((70, 230, 140), (250, 170, 40), (230, 50, 30), (90, 180, 250))[(i * 7 + j * 3) % 4]
                R(916 + i * 20, 18 + j * 22, 930 + i * 20, 32 + j * 22, c, 3)
                L(916 + i * 20, 18 + j * 22, 930 + i * 20, 32 + j * 22, 220 if (i + j) % 3 else 60, 3)
        for k in range(7):
            R(788 + k * 32, 126, 798 + k * 32, 236, (20, 21, 24), 4), R(782 + k * 32, 140 + (k * 37) % 70, 804 + k * 32, 158 + (k * 37) % 70, (190, 192, 196), 3)
    im, lo = im.resize((1024, 256), Image.LANCZOS), lo.resize((1024, 256), Image.LANCZOS)
    a = np.asarray(im, float) / 255
    if row == 1:
        a[:, 0:256] *= (1 - .3 * smooth(.45, .8, fbm(256, 256, 90, 81)))[..., None]
        s = a[:, 256:512]
        s *= (.75 + .4 * fbm(256, 256, 30, 82))[..., None]
    return np.dstack([a, np.asarray(lo, float) / 255])


def trim():
    lower = np.concatenate([pictures(0), pictures(1), crate_wall(), foil(), machine(), conc(), inner(), hull()])
    top = np.asarray(Image.open(ROOT / "Assets/Alpspace/Village/Trim.png").convert("RGBA"), float) / 255
    a = np.concatenate([top, lower])
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), "RGBA").save(OUT / "Trim.png")
    v = (np.clip(lower, 0, 1) * 255).astype(np.uint8)
    Image.fromarray(v[..., :3]).save(ROOT / "output/moon/trim.jpg", quality=90)


def puff():
    """Four puffs of vapour (red), and in green the same thinned out; blue: a soft round glow with a hot heart; alpha: a six-armed glitter."""
    n = 512
    y, x = (np.mgrid[:n, :n] + .5) / (n / 2) - 1
    big = np.zeros((n, n, 3))
    h = n // 2
    yy, xx = (np.mgrid[:h, :h] + .5) / (h / 2) - 1
    r = np.hypot(xx, yy)
    for k in range(4):
        f = fbm(h, h, 90, 90 + k, 6, .55)
        w = fbm(h, h, 120, 95 + k, 3)
        d = smooth(1.0, .15, r + (f - .5) * 1.1 + (w - .5) * .5) * (.35 + .9 * f)
        d *= smooth(1, .8, r)
        s = np.s_[(k // 2) * h:(k // 2 + 1) * h, (k % 2) * h:(k % 2 + 1) * h]
        big[s + (0,)] = np.clip(d, 0, 1)
        big[s + (1,)] = np.clip(smooth(.25, .9, d) * smooth(.35, .7, fbm(h, h, 40, 99 + k)), 0, 1)
        big[s + (2,)] = np.clip(np.exp(-(r / .28) ** 2) * .55 + np.exp(-(r / .07) ** 2) + .30 * (1 - np.clip(r, 0, 1)) ** 2, 0, 1) * smooth(1, .7, r)
    Image.fromarray((big * 255).astype(np.uint8)).save(OUT / "Puff.png")


def planet():
    """The ringed planet, 4096 x 2048 for 100 x 50 degrees of sky; colour already times alpha, alpha hides the stars. Bands of cream, coral and violet, lit from the left, rings in front and behind."""
    H, W = 2048, 4096
    y, x = np.mgrid[:H, :W].astype(np.float32)
    x, y = (x - W / 2) / 40.96 * math.pi / 180, (H / 2 - y) / 40.96 * math.pi / 180
    R = math.radians(19.5)
    tilt, lean = math.radians(17), math.radians(-21)  # how far the rings open, how the whole thing leans
    u, v = (x * math.cos(lean) + y * math.sin(lean)) / R, (-x * math.sin(lean) + y * math.cos(lean)) / R
    sun = np.array([-.80, .30, .24])
    sun = sun / np.linalg.norm(sun)
    s = np.array([sun[0] * math.cos(lean) + sun[1] * math.sin(lean), -sun[0] * math.sin(lean) + sun[1] * math.cos(lean), sun[2]])
    axis, ex = np.array([0, math.cos(tilt), math.sin(tilt)]), np.array([1.0, 0, 0])
    ez = np.cross(ex, axis)
    r2 = u * u + v * v
    w = np.sqrt(np.clip(1 - r2, 0, 1))
    P = np.stack([u, v, w], -1)
    lat = np.arcsin(np.clip(P @ axis, -1, 1))
    lon = np.arctan2(P @ ex, P @ ez)
    n, m = 1024, 2048  # weather: every band drives its own way, eddies between them
    f1, f2, f3 = (nd.zoom(fbm(n // 2, m // 2, q, 100 + k, 7, .58), 2, order=1) for k, q in enumerate((260, 120, 60)))
    look = lambda f, a, b: nd.map_coordinates(f, [(b * n) % n, (a * m) % m], order=1, mode="grid-wrap").astype(np.float32)
    a0, b0 = lon / (2 * math.pi) + .5, lat / math.pi + .5
    drift = .35 * np.sin(lat * 23) + .2 * np.sin(lat * 51 + 1)
    e1 = look(f1, a0 + drift * .06, b0 * 3) - .5
    e2 = look(f2, a0 * 1.5 + e1 * .10 + drift * .1, b0 * 5 + e1 * .10) - .5
    e3 = look(f3, a0 * 2 + e2 * .12, b0 * 9 + e1 * .2 + e2 * .12) - .5
    la = lat + .050 * e1 + .030 * e2 + .012 * e3
    edge = np.radians([-90, -62, -47, -36, -27, -20, -12, -5, 3, 9, 17, 25, 33, 44, 58, 90])
    pal = np.array([(.23, .17, .36), (.34, .24, .47), (.53, .37, .55), (.40, .25, .44), (.78, .55, .55), (.90, .74, .62), (.62, .33, .38), (.95, .83, .70), (.86, .60, .50), (.97, .87, .75), (.60, .36, .46), (.84, .62, .58), (.48, .32, .52), (.62, .46, .62), (.33, .25, .47)])
    col = np.zeros((H, W, 3), np.float32) + pal[0]
    for k in range(1, len(pal)):
        t = smooth(edge[k] - .016, edge[k] + .016, la)[..., None]
        col = col * (1 - t) + pal[k] * t
    fine = look(f2, a0 * .7 + e2 * .05, b0 * 17 + e2 * .3) - .5
    col *= (1 + .55 * fine + .38 * e3 + .18 * e2)[..., None]
    for lo, la0, rr, c in ((-.55, -.30, .135, (.98, .90, .80)), (.35, .36, .075, (.40, .20, .34)), (-1.05, .19, .05, (1.0, .93, .84)), (.15, -.56, .055, (.90, .78, .82))):  # storms
        d = np.hypot((lon - lo) * np.cos(lat) / 1.9, lat - la0) / rr
        sw = np.sin(d * 9 - np.arctan2(lat - la0, (lon - lo) / 1.9) * 2) * .5 + .5
        t = (smooth(1.05, .55, d + e2 * .4) * (.55 + .35 * sw))[..., None]
        col = col * (1 - t) + np.array(c) * t
    nl = P @ s
    rad = np.hypot(u, v / math.sin(tilt))  # rings: how far from the axis, along a line of sight
    rr = np.random.default_rng(8)
    k = np.linspace(1.18, 2.42, 1600)
    dens = np.zeros(1600)
    for lo, hi, d in ((1.24, 1.50, .28), (1.52, 1.93, .92), (1.995, 2.26, .62), (2.32, 2.345, .35)):
        dens += d * smooth(lo, lo + .02, k) * smooth(hi, hi - .012, k)
    det = sum(np.interp(k, np.linspace(1.18, 2.42, z), rr.random(z)) * a for z, a in ((24, .28), (70, .28), (240, .26), (800, .18)))
    dens = np.clip(dens * (.45 + det), 0, .97)
    D = np.interp(rad, k, dens, 0, 0)
    T = np.interp(rad, np.linspace(1.18, 2.42, 40), rr.random(40))[..., None]
    ring = (np.array([.92, .80, .70]) * (1 - T) + np.array([.66, .52, .66]) * T) * (.55 + .6 * np.interp(rad, k, det))[..., None]
    X = np.stack([u, v, -v * math.cos(tilt) / math.sin(tilt)], -1)  # that point of the ring plane; the ball may stand between it and the sun
    b = X @ s
    disc = b * b - ((X * X).sum(-1) - 1)
    hid = ((disc > 0) & (-b + np.sqrt(np.clip(disc, 0, None)) > 0)) * smooth(0, .03, disc)
    ring = ring * ((1 - .955 * hid) * .92)[..., None]
    front = X[..., 2] > 0
    t = -(P @ axis) / (s @ axis)  # and the rings between the sun and the ball
    Y = P + t[..., None] * s
    shade = nd.gaussian_filter(np.interp(np.sqrt((Y * Y).sum(-1)), k, dens, 0, 0) * (t > 0), 1.2)
    day = np.clip(nl * 1.15 + .02, 0, 1) ** .85 * (1 - .82 * shade)
    ball = col * (day * (.35 + .65 * np.clip(w, 0, 1) ** .45))[..., None] * 1.28
    ball += np.array([.95, .45, .42]) * (smooth(-.16, .05, nl) * smooth(.34, .02, nl) * .10)[..., None]
    ball += np.array([.55, .50, .95]) * ((1 - w) ** 3 * np.clip(nl + .15, 0, 1) * .55)[..., None]
    ball += np.array([.030, .020, .050]) * (1 - w * .3)[..., None]  # ring light on the night side
    da = np.clip((1 - np.sqrt(r2)) * R * 40.96 * 180 / math.pi + .5, 0, 1)
    halo = np.exp(-np.clip(np.sqrt(r2) - 1, 0, 9) / .022) * (r2 > 1) * np.clip((u * s[0] + v * s[1]) / np.sqrt(np.maximum(r2, 1e-6)) + .35, 0, 1) * .5
    back, fr = D * ~front, D * front
    rgb = (ring * back[..., None]) * (1 - da[..., None]) + ball * da[..., None] + np.array([.55, .48, .95]) * (halo * (1 - da))[..., None]
    alpha = back * (1 - da) + da
    rgb = rgb * (1 - fr[..., None]) + ring * fr[..., None]
    alpha = alpha * (1 - fr) + fr
    o = np.dstack([np.clip(rgb, 0, 1), np.clip(alpha, 0, 1)])
    e = lambda n_: np.minimum(np.minimum(np.arange(n_), n_ - 1 - np.arange(n_)) / 40, 1)
    o = o * e(W)[None, :, None] * e(H)[:, None, None]
    Image.fromarray((o * 255 + .5).astype(np.uint8), "RGBA").save(OUT / "Planet.png")
    Image.fromarray((o[..., :3] * 255).astype(np.uint8)).resize((1600, 800), Image.LANCZOS).save(ROOT / "output/moon/planet.jpg", quality=92)


def heaven():
    """The band of the far stars, very dim, 2048 x 1024, all round; the bright stars are little squares of their own."""
    H, W = 1024, 2048
    y, x = np.mgrid[:H, :W]
    lon, lat = (x + .5) / W * 2 * math.pi - math.pi, math.pi / 2 - (y + .5) / H * math.pi
    d = np.stack([np.sin(lon) * np.cos(lat), np.sin(lat), np.cos(lon) * np.cos(lat)], -1)
    pole = np.array([.62, .55, -.56]) / np.linalg.norm([.62, .55, -.56])
    a = np.cross(pole, [0, 1, 0])
    a /= np.linalg.norm(a)
    off, along = d @ pole, np.arctan2(d @ a, d @ np.cross(pole, a))
    f, f2, f3 = fbm(H, W, 300, 201, 7, .6), fbm(H, W, 90, 202, 6, .62), fbm(H, W, 500, 203, 5)
    core = np.exp(-((off + (f - .5) * .16) / (.13 + .05 * np.cos(along))) ** 2) * (.6 + .5 * np.cos(along - .4))
    dust = smooth(.44, .62, f2 * .6 + f * .4 + .10 * np.exp(-(off / .05) ** 2))
    glow = np.clip(core * (.35 + .9 * f2) * (1 - .82 * dust), 0, 1)
    col = glow[..., None] * (np.array([.40, .36, .62]) * (1 - f3[..., None]) + np.array([.62, .44, .42]) * f3[..., None])
    col += (smooth(.56, .85, f3) * smooth(.45, .8, f) * .16)[..., None] * np.array([.20, .35, .55]) + np.array([.006, .007, .014])
    r = np.random.default_rng(5)
    n = 26000
    la, lo = np.arcsin(r.uniform(-1, 1, n)), r.uniform(-math.pi, math.pi, n)
    px, py = ((lo + math.pi) / (2 * math.pi) * W).astype(int) % W, np.clip(((math.pi / 2 - la) / math.pi * H).astype(int), 0, H - 1)
    st = np.zeros((H, W))
    st[py, px] = r.random(n) ** 5 * (.25 + 1.4 * core[py, px])
    col += st[..., None] * np.array([.8, .85, 1]) * .7
    im = Image.fromarray((np.clip(col, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
    im.save(OUT / "Heaven.png")
    im.resize((1200, 600)).save(ROOT / "output/moon/heaven.jpg")


if __name__ == "__main__":
    {"trim": trim, "puff": puff, "planet": planet, "heaven": heaven}[sys.argv[1]]()
