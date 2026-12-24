"""The picture rows the mountain buildings need, laid over a copy of the shared trim sheet. Only the siding row and the two window cells change.

python tools/chalet_trim.py   writes output/chalets/Trim.png (the whole sheet) and output/chalets/siding.png, windows.png (the changed parts alone)
paste(sheet)                  the same for tools/village_trim.py: call it on the finished 1024 x 2048 picture just before it is saved

Siding row, px from its top:  0-63 hewn log, dark    64-127 hewn log, light    128-255 six upright boards. Grain runs along u, 4 m to a repeat.
Window cells, px:  0-255 lit window    256-383 half a dark window (mirror it)    384-447 x 0-127 shutter, white, to be tinted
                   448-511 x 0-63 sawn log    448-511 x 64-127 iron strap    384-511 x 128-255 stacked firewood
Sources: the hut's own pictures in output/hub/src (made on this PC) and WoodSiding013 (ambientCG, CC0). The light in them is only what wood and dirt do.
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SRC, TEX, OUT = ROOT / "output/hub/src", ROOT / "output/tex", ROOT / "output/chalets"
A = lambda im: np.asarray(im.convert("RGB"), float) / 255
P = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8"))


def tone(a, mean, contrast=1.0, colour=1.0):
    g = a.mean(-1, keepdims=True)
    a = g + (a - g) * colour
    return (a - a.mean((0, 1))) * contrast + np.array(mean)


def around(a, k=160):
    """Ends cross-fade, so that the strip repeats sideways."""
    t = np.linspace(0, 1, k)[None, :, None]
    b = a[:, :-k].copy()
    b[:, :k] = b[:, :k] * t + a[:, -k:] * (1 - t)
    return b


def flatten(a, r=140):
    """Takes the photo's broad light and dark out, so that no patch repeats visibly."""
    low = A(P(a).filter(ImageFilter.GaussianBlur(r)))
    return np.clip(a - low + a.mean((0, 1)), 0, 1)


def wood(name, y0, y1, w, h, mean, contrast, colour=.7):
    im = Image.open(SRC / f"{name}.png")
    a = around(flatten(A(im.crop((40, y0, im.width - 40, y1)))))
    return tone(A(P(a).resize((w, h), Image.LANCZOS)), mean, contrast, colour)


def siding():
    row = np.zeros((256, 1024, 3))
    grime = np.random.default_rng(3)
    for k, (n, a, b, mean) in enumerate((("beam_b", 105, 390, (.54, .43, .34)), ("beam_a", 120, 400, (.62, .52, .43)))):
        s = wood(n, a, b, 1024, 64, mean, 1.25)
        t = (np.arange(64) + .5) / 64
        edge = np.minimum(t, 1 - t)
        seam = np.clip(edge / .10, 0, 1) ** .7  # moss and shadow in the groove between two logs
        s = s * (.26 + .74 * seam)[:, None, None]
        s += (.05 * np.clip((.42 - t) / .42, 0, 1))[:, None, None] * np.array([1, 1, 1.06])  # the upper side is bleached
        row[k * 64:k * 64 + 64] = s
    y = 128
    for k, h in enumerate((22, 20, 22, 21, 23, 20)):
        n, a, b = (("beam_c", 40, 460), ("beam_a", 120, 400), ("plank_a", 20, 490), ("beam_a", 150, 380), ("beam_c", 60, 430), ("beam_b", 110, 380))[k]
        s = np.roll(wood(n, a, b, 1024, h, np.array((.57, .48, .40)) * (.86 + .22 * grime.random()), 1.35, .6), int(grime.integers(0, 1024)), 1)
        t = np.arange(h)
        s *= np.where(t < 1, .22, np.where(t < 2, .62, np.where(t > h - 2, .55, 1)))[:, None, None]
        row[y:y + h] = s
        y += h
    silver = flatten(A(Image.open(TEX / "WoodSiding013/WoodSiding013_1K-JPG_Color.jpg").rotate(90, expand=True).resize((1024, 1024)).crop((0, 0, 1024, 128))), 24)
    row[128:] *= 1 + (silver.mean(-1, keepdims=True) - silver.mean()) * .8  # weather streaks across the boards
    return P(row)


def glass(lit, w=256, h=256, k=4):
    """A casement window as seen from outside: lamp light, curtains and a sill with things on it, or the sky on dark panes."""
    W, H = w * k, h * k
    y, x = np.mgrid[0:H, 0:W]
    x, y = x / W, y / H
    if lit:
        d = np.hypot((x - .54) * 1.15, (y - .30) * .9)
        a = np.array([1.0, .80, .46]) * np.clip(1.08 - d * .75, .25, 1)[..., None] ** 1.5
        a[..., 1] *= np.clip(1.02 - d * .38, 0, 1)
        a[..., 2] *= np.clip(1.0 - d * .95, .25, 1)
        a += np.exp(-(d / .075) ** 2)[..., None] * np.array([.5, .5, .45])
    else:
        a = np.array([.10, .15, .24]) + (np.clip(.95 - y * 1.25 + .16 * np.sin(x * 5 + y * 3), 0, 1) ** 1.6)[..., None] * np.array([.30, .42, .56])
        streak = np.clip(1 - np.abs((x + y * .55) % .62 - .30) / .06, 0, 1) * .10  # the sky slides over the panes
        a += streak[..., None]
    im = P(a)
    d = ImageDraw.Draw(im)
    if lit:
        q = lambda *p: [(px * W, py * H) for px, py in p]
        shade = (96, 44, 18)
        d.polygon(q((.50, 0), (.505, 0), (.545, .19), (.50, .19)), fill=shade)
        d.polygon(q((.46, .25), (.505, .17), (.575, .17), (.62, .25)), fill=(150, 70, 26))
        d.rectangle(q((.62, .70), (.76, .92))[0] + q((.62, .70), (.76, .92))[1], fill=(120, 56, 24))
        for px, py, r in ((.69, .62, .075), (.64, .66, .055), (.745, .655, .055), (.70, .55, .05), (.66, .585, .04), (.73, .59, .04)):  # a plant on the sill
            d.ellipse(q((px - r, py - r), (px + r, py + r))[0] + q((px - r, py - r), (px + r, py + r))[1], fill=(92, 74, 24))
        d.rectangle(q((.27, .80), (.36, .92))[0] + q((.27, .80), (.36, .92))[1], fill=(140, 62, 30))
    # curtains, drawn back; the pattern is plain, folds only
    a = A(im)
    edge = .15 + .10 * np.clip((y - .1) / .5, 0, 1) - .13 * np.exp(-((y - .60) / .07) ** 2)
    s = np.minimum(x, 1 - x)
    fold = .82 + .18 * np.sin(s * 150 + y * 3) * np.clip(1 - s / .4, 0, 1)
    on = np.clip((edge - s) / .012, 0, 1)[..., None]
    cloth = (np.array([.98, .66, .34]) if lit else np.array([.42, .44, .50])) * fold[..., None] * (1 if lit else .8)
    a = a * (1 - on) + cloth * on
    # bars: one post, two rails in each wing
    bar = np.zeros((H, W))
    for c, t in ((.5, .055), (0, .05), (1, .05)):
        bar = np.maximum(bar, np.abs(x - c) < t / (1 if c == .5 else 1))
    for c, t in ((0, .05), (1, .05), (.36, .016), (.68, .016)):
        bar = np.maximum(bar, np.abs(y - c) < t)
    for c in (.265, .735):
        bar = np.maximum(bar, np.abs(x - c) < .016)
    lip = np.maximum(0, np.roll(bar, (k, k), (0, 1)) - bar)
    a *= 1 - .45 * lip[..., None]
    paint = (np.array([.80, .74, .64]) if not lit else np.array([.62, .50, .37])) * np.ones((H, W, 1))
    split = np.abs(x - .5) < .004
    paint = np.where(split[..., None], paint * .35, paint)
    a = a * (1 - bar[..., None]) + paint * bar[..., None]
    # frost and blown snow in the lower corners of every pane
    f = A(Image.open(SRC / "frostb.png").resize((W, H))).mean(-1)
    low = np.clip((f - .28) * 1.5, 0, 1) * np.clip((np.abs(x - .5) * 2 + y - 1.05) * 1.5, 0, 1) * (1 - bar)
    a = a * (1 - low[..., None] * .75) + np.array([.90, .95, 1.0]) * low[..., None] * .75
    hill = .955 - .035 * np.abs(np.sin(x * 2 * math.pi)) ** 3 - .02 * np.sin(x * 9) ** 2
    sn = (y > hill)[..., None]
    a = np.where(sn, np.array([.92, .95, 1.0]), a)
    out = P(a).resize((w, h), Image.LANCZOS)  # colour and light apart: resized together, colour without light would turn black
    glow = (1 - bar) * (1 - low * .6) * (~sn[..., 0]) * (.92 if lit else 0)
    out.putalpha(Image.fromarray((glow * 255).astype("uint8")).resize((w, h), Image.LANCZOS))
    return out


def shutter(k=4):
    W, H = 64 * k, 128 * k
    y, x = np.mgrid[0:H, 0:W]
    x, y = x / W, y / H
    grain = A(Image.open(SRC / "beam_a.png").crop((100, 120, 1124, 400)).rotate(90, expand=True).resize((W, H))).mean(-1)
    a = .90 + (grain - grain.mean()) * .55
    inner = (np.abs(x - .5) < .34) & (np.abs(y - .28) < .20) | (np.abs(x - .5) < .34) & (np.abs(y - .755) < .195)
    slat = ((y * 26) % 1)
    a = np.where(inner & (y > .5), a * (.55 + .45 * slat), a)
    a = np.where(inner & (y < .5), a * .90, a)
    hx, hy = (x - .5) / .19, (.265 - y) / .115
    heart = (hx ** 2 + hy ** 2 - .55) ** 3 - hx ** 2 * hy ** 3 < 0
    a = np.where(heart, .08, a)
    edge = np.minimum(np.minimum(x, 1 - x) * .5, np.minimum(y, 1 - y))
    a = a * np.clip(.35 + edge / .02, 0, 1)
    rim = np.abs(np.maximum(np.abs(x - .5) - .34, 0)) + 0
    a = np.where(~inner & (np.abs(np.abs(x - .5) - .355) < .015), a * .72, a) + rim * 0
    return P(np.repeat(a[..., None], 3, 2) * np.array([1, .99, .97])).resize((64, 128), Image.LANCZOS)


def ends():
    e = Image.open(SRC / "end_log.png").convert("RGB").crop((50, 45, 975, 975))
    one = P(tone(A(e.crop((45, 45, 880, 880)).resize((64, 64), Image.LANCZOS)), (.62, .50, .38), 1.0, .8))
    r = np.random.default_rng(8)
    k = 4
    pile = Image.new("RGB", (128 * k, 128 * k), (22, 14, 10))
    pts = [((i + .5 + .5 * (j % 2) + r.uniform(-.2, .2)) * 128 / 6, (j + .5 + r.uniform(-.15, .15)) * 128 / 7, r.uniform(9.5, 13.5)) for j in range(7) for i in range(6)]
    for q in r.permutation(len(pts)):
        x, y, rad = pts[q]
        n = int(rad * 2 * k)
        a = tone(A(e.rotate(r.uniform(0, 360)).resize((n, n), Image.LANCZOS)), np.array((.62, .47, .33)) * r.uniform(.70, 1.12), 1.1, .9)
        yy, xx = np.mgrid[0:n, 0:n] / n - .5
        an = r.uniform(0, 2 * math.pi)
        cut = .16 if r.random() < .55 else 9  # split logs are flat on one side
        inside = np.minimum(.5 - np.hypot(xx, yy), cut - (xx * math.cos(an) + yy * math.sin(an)))
        a *= np.clip(.25 + inside / .07, 0, 1)[..., None]
        m = Image.fromarray(((inside > 0) * 255).astype("uint8"))
        for dx in (-128 * k, 0, 128 * k):
            for dy in (-128 * k, 0, 128 * k):
                pile.paste(P(a), (int(x * k - n / 2) + dx, int(y * k - n / 2) + dy), m)
    return one, pile.resize((128, 128), Image.LANCZOS)


def windows():
    im = Image.new("RGBA", (512, 256), (0, 0, 0, 0))
    im.paste(glass(True), (0, 0))
    im.paste(glass(False).crop((0, 0, 128, 256)), (256, 0))

    def put(p, at):
        p = p.convert("RGBA")
        p.putalpha(0)
        im.paste(p, at)
    put(shutter(), (384, 0))
    one, pile = ends()
    put(one, (448, 0))
    put(P(tone(A(Image.open(SRC / "iron.png").resize((64, 64))), (.16, .16, .18), .8, .3)), (448, 64))
    put(pile, (384, 128))
    return im


def paste(sheet):
    """Lays the new rows over a finished trim sheet (1024 x 2048, RGBA). Every other row stays as it is."""
    s = siding().convert("RGBA")
    s.putalpha(0)
    sheet.paste(s, (0, 2048 - 256))
    sheet.paste(windows(), (0, 0))
    return sheet


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    sheet = Image.open(ROOT / "Assets/Alpspace/Village/Trim.png").convert("RGBA")
    old = np.asarray(sheet).copy()
    paste(sheet).save(OUT / "Trim.png")
    siding().save(OUT / "siding.png")
    windows().save(OUT / "windows.png")
    new = np.asarray(sheet)
    same = (old == new).all(-1)
    print("other rows untouched:", bool(same[256:1792].all() and same[:256, 512:].all()))
