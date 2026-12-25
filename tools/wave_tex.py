"""Pictures of The Frozen Wave, all made here: WaveFace.png (the face of a wave: R height, G where foam lies first, BA which way it faces), WaveCloth.png (sail, net, rope, with alpha),
Trim.png (what is built: the Village's sheet with tarred oak, iron, a cabin window and the ship's name of our own). python tools/wave_tex.py [face|cloth|trim]"""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Assets/Alpspace/Wave"
what = sys.argv[1:] or ["face", "cloth", "trim"]
R = lambda s: np.random.default_rng(s)
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def noise(u, v, nu, nv, seed):
    """Gradient noise that repeats after 1 in u and v."""
    a = R(seed).uniform(0, 2 * math.pi, (nv, nu))
    x, y = u * nu, v * nv
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    f, g = x - i, y - j
    w = lambda t: t * t * t * (t * (t * 6 - 15) + 10)
    q = lambda di, dj: np.cos(a[(j + dj) % nv, (i + di) % nu]) * (f - di) + np.sin(a[(j + dj) % nv, (i + di) % nu]) * (g - dj)
    return ((q(0, 0) * (1 - w(f)) + q(1, 0) * w(f)) * (1 - w(g)) + (q(0, 1) * (1 - w(f)) + q(1, 1) * w(f)) * w(g)) * 1.5


def fbm(u, v, nu, nv, seed, n=4):
    return sum(noise(u, v, nu * 2 ** k, nv * 2 ** k, seed + k) * .5 ** k for k in range(n))


def web(u, v, nu, nv, seed):
    """Distance to the border between loose cells (0 on it), repeating."""
    p = R(seed).random((nv, nu, 2)) * .86 + .07
    x, y = u * nu, v * nv
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    d1, d2 = np.full(u.shape, 9.0), np.full(u.shape, 9.0)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            q = p[(j + dj) % nv, (i + di) % nu]
            d = np.hypot(i + di + q[..., 0] - x, j + dj + q[..., 1] - y)
            d2 = np.where(d < d1, d1, np.minimum(d2, d))
            d1 = np.minimum(d, d1)
    return d2 - d1


def slope(h, k):
    return (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k


if "face" in what:  # 16 m along the crest, 16 m up the face
    N = 2048
    v, u = np.meshgrid((np.arange(N) + .5) / N, (np.arange(N) + .5) / N, indexing="ij")
    wu, wv = u + .035 * fbm(u, v, 3, 3, 11), v + .05 * fbm(u, v, 3, 3, 21)
    ridge = lambda n: 1 - np.minimum(1, np.abs(n) * 2.2)
    big = ridge(noise(wu, wv, 9, 2, 1)) ** 1.6  # threads of water the wind pulled up the face
    mid = ridge(noise(wu + .01 * noise(u, v, 9, 4, 3), wv, 24, 4, 2)) ** 1.8
    fine = ridge(noise(wu, wv, 64, 9, 4)) ** 1.5
    lump = fbm(wu, wv, 6, 5, 31)
    pit = np.clip(web(wu, wv, 46, 30, 41) * 1.4, 0, 1)  # small scallops, as wind and thaw leave them
    H = .46 * big + .26 * mid + .09 * fine + .20 * lump + .10 * pit
    w1, w2, w3 = web(wu + .012 * fbm(u, v, 14, 8, 51), wv, 8, 4, 5), web(wu, wv + .01 * fbm(u, v, 12, 12, 55), 19, 9, 6), web(wu, wv, 50, 28, 7)
    patch = fbm(wu, wv, 4, 2, 61) * .9 + .5
    f1 = (1 - smooth(.02, .20, w1)) * (.55 + .45 * smooth(-.2, .3, lump))
    f2 = (1 - smooth(.02, .24, w2)) * smooth(.25, .75, patch)
    f3 = (1 - smooth(.02, .30, w3)) * smooth(.45, .95, patch + .25 * big)
    grain = fbm(u, v, 60, 60, 71, 3)
    F = np.clip(np.maximum.reduce([f1 * .95, f2 * .8, f3 * .62]) * (.86 + .5 * grain) + .20 * smooth(.5, 1.05, patch) + .10 * big, 0, 1)
    H = (H - H.min()) / np.ptp(H)
    H2 = H + .05 * F
    gx, gy = slope(H2, 26.0)
    n = np.stack([-gx, -gy], -1) / np.sqrt(1 + gx ** 2 + gy ** 2)[..., None]
    im = np.dstack([H, F, n[..., 0] * .5 + .5, n[..., 1] * .5 + .5])
    Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)[::-1]).save(OUT / "WaveFace.png")
    s = np.hstack([im[..., k] for k in range(3)])
    Image.fromarray((s * 255).astype(np.uint8)[::-1]).resize((1800, 600)).save(ROOT / "output/wave/tex_face.jpg")

if "cloth" in what:  # left half: a sail 1:2; right half, upper: shrouds with ratlines; lower: net, and a strip of rope
    N = 1024
    v, u = np.meshgrid((np.arange(N) + .5) / N, (np.arange(N) + .5) / N, indexing="ij")
    col, al = np.zeros((N, N, 3)), np.zeros((N, N))
    s = u < .5
    a, b = u * 2, v
    weave = fbm(u, v, 8, 6, 5) * .5 + fbm(u, v, 128, 128, 6, 2) * .22
    seam = np.exp(-((((a * 9) % 1) - .5) / .035) ** 2) * .30
    hem = np.exp(-(np.minimum(np.minimum(a, 1 - a), np.minimum(b, 1 - b)) / .018) ** 2) * .3
    stain = smooth(.05, .6, fbm(u, v * .6, 10, 3, 9))
    base = np.array([.60, .55, .46]) * (.92 + .30 * weave - seam - hem)[..., None] * (1 - .28 * stain[..., None] * np.array([.5, .75, 1.0]))
    frost = smooth(.15, .55, fbm(u, v, 7, 7, 14) + .55 * (1 - b) - .10)[..., None]
    base = base * (1 - frost * .75) + np.array([.82, .90, .94]) * frost * .75
    tear = fbm(a * .5, b, 6, 5, 77, 5) + 1.0 * smooth(.50, .0, b) * .8 - .38 - .55 * smooth(.7, 1.0, b)
    hole = fbm(a * .5, b, 9, 7, 91, 4)
    ok = (tear < .22) & (hole < .47)
    col[s], al[s] = base[s], ok[s]
    r = ~s & (v > .5)  # shrouds: seven ropes that run together at the top, thin steps across
    x, y = (u - .5) * 2, (v - .5) * 2
    k = np.zeros((N, N))
    for i in range(7):
        k = np.maximum(k, np.exp(-((x - (.06 + .88 * i / 6)) / .0085) ** 4))
    for j in range(18):
        yy = (j + .5) / 18 + .006 * np.sin(x * 19 + j) + (.02 * np.sin(x * 7) if j % 5 == 2 else 0)
        gone = R(400 + j).random() < .12
        k = np.maximum(k, np.exp(-((y - yy) / .0055) ** 4) * (0 if gone else 1) * (x > .05) * (x < .95))
    rope = np.array([.21, .17, .13]) * (1 + .4 * np.sin((x + y) * 700))[..., None]
    ice = smooth(.0, .5, fbm(u, v, 9, 9, 33))[..., None]
    rope = rope * (1 - ice * .7) + np.array([.72, .84, .90]) * ice * .7
    col[r], al[r] = rope[r], (k > .45)[r]
    r = ~s & (v <= .5)  # a fishing net
    y = v * 2
    p, q = (x * 14 + .4 * np.sin(y * 6)) + y * 14, (x * 14 + .4 * np.sin(y * 6)) - y * 14
    k = np.maximum(np.exp(-(((p + .5) % 1 - .5) / .085) ** 4), np.exp(-(((q + .5) % 1 - .5) / .085) ** 4))
    col[r], al[r] = (rope * np.array([.8, 1.1, 1.0]))[r], (k > .4)[r]
    # colour runs on past the edge of the cloth, or mipmaps show a dark rim
    im = np.dstack([np.clip(col, 0, 1), al])
    Image.fromarray((im * 255 + .5).astype(np.uint8)[::-1]).save(OUT / "WaveCloth.png")
    Image.fromarray((np.clip(im[..., :3] * im[..., 3:] + (1 - im[..., 3:]) * [.1, .2, .5], 0, 1) * 255).astype(np.uint8)[::-1]).save(ROOT / "output/wave/tex_cloth.jpg")

if "trim" in what:  # rows from the bottom: siding planks stone beam roof steel snow pictures; 1024 x 2048, 4 m by 2 m a row
    im = Image.open(ROOT / "Assets/Alpspace/Village/Trim.png").convert("RGBA")
    W, Hh = im.size
    k = W // 1024
    h = Hh // 8
    row = lambda i: (0, Hh - (i + 1) * h, W, Hh - i * h)  # box of row i
    v, u = np.meshgrid((np.arange(h) + .5) / h, (np.arange(W) + .5) / W, indexing="ij")
    old = {i: np.asarray(im.crop(row(i)).convert("RGB"), float) / 255 for i in range(8)}
    keep = {i: im.crop(row(i)).getchannel("A") for i in range(8)}

    def put(i, rgb, alpha=0):
        a = Image.fromarray((np.clip(rgb, 0, 1) * 255 + .5).astype(np.uint8)[::-1]).convert("RGBA")
        a.putalpha(alpha)
        im.paste(a, row(i)[:2])

    def boards(n, seed, dark, light, gap, butt, pegs=True):
        """Planks along u, n to a row, butted here and there, pegged, weathered."""
        y = v * n
        j = np.floor(y).astype(int) % n
        f = y - np.floor(y)
        g = R(seed)
        off, tone = g.random(n), g.uniform(.72, 1.22, (n, butt))
        x = (u + off[j]) * butt
        i = np.floor(x).astype(int) % butt
        e = x - np.floor(x)
        grain = noise(u, v + j * .137, 5, 60, seed + 1) * .5 + noise(u, v + j * .137, 11, 130, seed + 2) * .5 + .4 * noise(u, v, 40, 160, seed + 3)
        knot = np.exp(-(web(u, v + .1 * j, 9, 8, seed + 4) / .05) ** 2) * 0
        t = tone[j, i] * (1 + .42 * grain)
        c = np.asarray(dark)[None, None] + (np.asarray(light) - np.asarray(dark))[None, None] * np.clip(t * .5 + .1 * fbm(u, v, 4, 3, seed + 6), 0, 1)[..., None]
        edge = np.minimum(np.minimum(f, 1 - f) / gap, np.minimum(e, 1 - e) / (gap * butt * h / n / W))
        c = c * (.22 + .78 * smooth(.3, 1.4, edge))[..., None] * (1 + .10 * smooth(1.2, 2.2, edge) * smooth(4, 2.2, edge))[..., None]
        if pegs:
            for a in (.02, .98, .35, .68):
                d = np.hypot((e - a) * W / butt, (np.minimum(np.abs(f - .28), np.abs(f - .72))) * h / n)
                c = c * (1 - .55 * np.exp(-(d / (2.6 * k)) ** 4))[..., None]
        return c
    put(1, boards(7, 5, (.20, .165, .135), (.62, .54, .45), .035, 3))  # deck: scrubbed, grey, salt in the seams
    tar = boards(4, 9, (.050, .040, .036), (.30, .225, .165), .03, 2)  # hull: broad oak, tarred, worn at the edges
    salt = smooth(.25, .7, fbm(u, v, 6, 3, 44))[..., None]
    put(3, tar * (1 - .35 * salt) + np.array([.42, .44, .43]) * .35 * salt)
    base = .60 + .10 * fbm(u, v, 5, 2, 70) + .05 * noise(u, v, 70, 40, 71)
    rust = smooth(.12, .5, fbm(u, v, 7, 4, 80, 5))[..., None]
    drip = smooth(.1, .5, noise(u, v, 40, 2, 85))[..., None] * smooth(.0, .4, fbm(u, v, 7, 4, 80, 5))[..., None]
    iron = np.repeat(base[..., None], 3, -1) * [1.0, 1.0, 1.02]
    iron = iron * (1 - .75 * rust) + np.array([.42, .24, .14]) * .75 * rust * (1.0 + .5 * noise(u, v, 60, 30, 72))[..., None]
    put(5, iron * (1 - .25 * drip))
    st = old[2][::-1]
    gr = st.mean(-1, keepdims=True)
    put(2, np.clip((gr * .55 + st * .45) * [.80, .86, .90], 0, 1))  # quay stone, wet and grey
    rf = old[4][::-1]
    put(4, rf.mean(-1, keepdims=True) * [.82, .92, 1.05])
    # pictures: 0 the great cabin's window, 1 and 2 as they were, 3 the ship's name
    p = 256 * k
    y, x = np.meshgrid((np.arange(p) + .5) / p, (np.arange(p) + .5) / p, indexing="ij")
    glow = np.exp(-(((x - .5) / .55) ** 2 + ((y - .42) / .5) ** 2))
    pane = np.minimum(np.abs((x * 4 + .5) % 1 - .5) / 4, np.abs((y * 5 + .5) % 1 - .5) / 5)
    lead = 1 - smooth(.006, .012, pane)
    own = R(8).uniform(.62, 1.05, (5, 4))[np.minimum((y * 5).astype(int), 4), np.minimum((x * 4).astype(int), 3)]
    warm = np.array([1.0, .62, .24]) * (glow * own * 1.15 + .12)[..., None] + np.array([.35, .30, .16]) * (glow ** 4)[..., None]
    cold = smooth(.32, .02, y + .10 * fbm(x, y, 5, 5, 3))[..., None]
    warm = warm * (1 - lead[..., None] * .9)
    fr = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)) < .045
    c = np.where(fr[..., None], np.array([.50, .33, .10]) * (.8 + .4 * noise(x, y, 20, 20, 5))[..., None], warm * (1 - .7 * cold) + np.array([.80, .88, .92]) * .7 * cold)
    a = np.where(fr | (lead > .5), 0, 235) * (1 - .8 * cold[..., 0])
    w = Image.fromarray((np.clip(np.dstack([c, a / 255]), 0, 1) * 255).astype(np.uint8)[::-1])
    im.paste(w, (0, 0))
    b = np.zeros((p, p, 3)) + np.array([.10, .055, .035]) * (.8 + .7 * np.clip(noise(x, y, 3, 40, 12), -.4, .6))[..., None]
    b = Image.fromarray((np.clip(b, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(b)
    F = lambda s: ImageFont.truetype("C:/Windows/Fonts/georgiab.ttf", s * k)
    gold = (226, 176, 82, 255)
    d.rounded_rectangle((8 * k, 74 * k, 248 * k, 182 * k), 14 * k, outline=gold, width=4 * k)
    d.text((128 * k, 112 * k), "GALE", font=F(44), fill=gold, anchor="mm")
    d.text((128 * k, 152 * k), "MAIDEN", font=F(33), fill=gold, anchor="mm")
    n_ = np.asarray(b, float) / 255
    n_[..., :3] *= (1 - .35 * smooth(.1, .5, fbm(x, y, 9, 9, 15)))[..., None]
    b = Image.fromarray((n_ * 255).astype(np.uint8))
    b.putalpha(0)
    im.paste(b, (3 * p, 0))
    ImageDraw.Draw(im).rectangle((3 * p, 238 * k, 3 * p + 20 * k, 256 * k), fill=(255, 214, 150, 255))  # a spot of plain lamp light
    im.save(OUT / "Trim.png")
    bg = Image.new("RGB", im.size)
    bg.paste(im.convert("RGB"))
    bg.save(ROOT / "output/wave/trim.jpg", quality=88)
