"""Pictures of Dragon's Rest, all made here. python tools/slopes/dragon_tex.py [bone|skin|trim]
Bone.png (7 m of old bone, u along it; alpha: 0 in cracks and pores, 1 on the skin of it), BoneN.png (which way it faces), Skin.png (frozen wing: R tone, G veins, B where it tears first), Trim.png (what is built: the Village's sheet with
tarred staves, shingles cut like scales, a carved band of two beasts, a lit window, a banner)."""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
OUT, WORK = ROOT / "Assets/Alpspace/Dragon", ROOT / "output/dragon"
what = sys.argv[1:] or ["bone", "skin", "trim"]
src = (ROOT / "tools/wave_tex.py").read_text(encoding="utf-8")
exec(compile(src[src.index("R = lambda s"):src.index('if "face" in what')], "wave_tex.py", "exec"))  # noise, fbm, web, slope, smooth: all repeat after 1
save = lambda a, p: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)[::-1]).save(p)
grid = lambda h, w: np.meshgrid((np.arange(h) + .5) / h, (np.arange(w) + .5) / w, indexing="ij")
mix = lambda a, b, t: np.asarray(a) * (1 - t[..., None]) + np.asarray(b) * t[..., None]

if "bone" in what:
    N = 2048
    v, u = grid(N, N)
    wu, wv = u + .020 * fbm(u, v, 4, 4, 11), v + .016 * fbm(u, v, 3, 5, 21)
    grain = noise(wu, wv, 5, 60, 1) * .5 + noise(wu, wv, 9, 140, 2) * .5 + .5 * noise(wu, wv, 24, 300, 3)
    lump = fbm(wu, wv, 5, 5, 31, 5)
    # splits: long ones along the grain, short ones between them
    long_ = web(wu, wv + .010 * fbm(u, v, 9, 9, 41), 2, 9, 5)
    net = web(wu + .012 * fbm(u, v, 18, 18, 42), wv + .008 * fbm(u, v, 18, 18, 43), 7, 20, 6)
    fine = web(wu, wv, 26, 60, 7)
    on = smooth(-.05, .35, fbm(u, v, 3, 3, 51))
    on2 = smooth(.0, .4, fbm(u, v, 5, 5, 52))
    some = smooth(-.10, .30, fbm(u, v, 2, 4, 55))  # a split runs a while and closes again
    thin = .010 + .020 * smooth(-.2, .5, fbm(u, v, 6, 6, 56))
    split = smooth(thin + .012, thin * .35, long_) * some
    crack = np.maximum.reduce([split, smooth(.040, .008, net) * on * .55, smooth(.055, .012, fine) * on2 * .22])
    # pores and worm-eaten places
    pores = np.zeros((N, N))
    for k, (nu, nv, r) in enumerate(((60, 110, .20), (110, 210, .22), (34, 52, .16))):
        p = R(60 + k).random((nv, nu, 3))
        x, y = wu * nu, wv * nv
        i, j = np.floor(x).astype(int) % nu, np.floor(y).astype(int) % nv
        q = p[j, i]
        d = np.hypot((x - np.floor(x) - .25 - .5 * q[..., 0]) * .55, y - np.floor(y) - .25 - .5 * q[..., 1])
        pores = np.maximum(pores, smooth(r, r * .35, d) * (q[..., 2] > .45))
    eaten = smooth(.18, .5, fbm(u, v, 4, 5, 71, 5))
    pores *= .25 + .75 * eaten
    flake = smooth(.02, .10, fbm(wu, wv, 7, 12, 81, 6))  # the outer skin has come off in sheets
    H = .30 * lump + .055 * grain + .16 * flake - .26 * crack - .12 * pores - .10 * eaten
    gx, gy = slope(H, 26)
    save(np.dstack([.5 - gx * .5 / np.sqrt(1 + gx ** 2 + gy ** 2), .5 - gy * .5 / np.sqrt(1 + gx ** 2 + gy ** 2), .5 + .5 / np.sqrt(1 + gx ** 2 + gy ** 2)]), OUT / "BoneN.png")
    t = np.clip(.5 + .55 * lump + .16 * grain, 0, 1)
    c = mix((.70, .615, .48), (.90, .85, .735), t)
    c = mix(c, (.955, .925, .85), flake * .60)
    c = mix(c, (.66, .53, .365), smooth(.15, .7, fbm(wu, wv, 6, 3, 91, 5)) * .45)
    c = mix(c, (.70, .68, .63), smooth(.1, .6, fbm(u, v, 3, 4, 95, 5)) * .35)
    c = c * (1 + .10 * grain)[..., None]
    c = mix(c, (.40, .285, .18), np.clip(crack * .85 + pores * .42, 0, 1))
    save(np.dstack([c, np.clip(1 - np.maximum(split, smooth(.040, .008, net) * on * .7), 0, 1)]), OUT / "Bone.png")
    save(c[:1024, :1024], WORK / "tex_bone.jpg")

if "skin" in what:
    N = 1024
    v, u = grid(N, N)
    wu, wv = u + .03 * fbm(u, v, 3, 3, 11), v + .03 * fbm(u, v, 3, 3, 21)
    vein = np.maximum.reduce([smooth(.075, .0, web(wu, wv, 3, 4, 1)), smooth(.09, .0, web(wu, wv, 8, 10, 2)) * .65, smooth(.12, .0, web(wu, wv, 22, 28, 3)) * .35])
    fold = noise(wu, wv, 14, 3, 5) * .5 + noise(wu, wv, 30, 5, 6) * .3
    tone = np.clip(.52 + .30 * fbm(u, v, 5, 5, 31, 5) + .22 * fold, 0, 1)
    tear = np.clip(.5 + .75 * fbm(wu, wv, 5, 4, 41, 6) + .16 * noise(wu, wv, 60, 14, 45), 0, 1)
    save(np.dstack([tone, vein, tear]), OUT / "Skin.png")

if "trim" in what:  # rows from the bottom: siding planks stone beam roof steel snow pictures; 4 m by 2 m a row
    im = Image.open(ROOT / "Assets/Alpspace/Village/Trim.png").convert("RGBA")
    W, Hh = im.size
    k, h = W // 1024, Hh // 8
    row = lambda i: (0, Hh - (i + 1) * h, W, Hh - i * h)
    v, u = grid(h, W)
    def put(i, rgb, alpha=0):
        a = Image.fromarray((np.clip(rgb, 0, 1) * 255 + .5).astype(np.uint8)[::-1]).convert("RGBA")
        a.putalpha(alpha if not isinstance(alpha, np.ndarray) else Image.fromarray((np.clip(alpha, 0, 1) * 255).astype(np.uint8)[::-1]))
        im.paste(a, row(i)[:2])

    def boards(n, seed, dark, light, gap, up=False, round_=0.0):
        """Boards side by side: lying ones, or standing staves."""
        a, b = (v, u) if up else (u, v)
        m = n * 2 if up else n
        y = b * m
        j = np.floor(y).astype(int) % m
        f = y - np.floor(y)
        tone = R(seed).uniform(.7, 1.25, m)[j]
        q = (lambda s, x1, x2, s_: noise(v, u, x1, x2, s_)) if up else (lambda s, x1, x2, s_: noise(u, v, x1, x2, s_))
        g = q(0, 4, 60, seed + 1) * .5 + q(0, 9, 150, seed + 2) * .5 + q(0, 30, 200, seed + 3) * .35
        c = mix(dark, light, np.clip(tone * (.5 + .30 * g), 0, 1))
        e = np.minimum(f, 1 - f) / gap
        c = c * (.18 + .82 * smooth(.2, 1.3, e))[..., None] * (1 + round_ * (1 - (2 * f - 1) ** 2) - round_ * .5)[..., None]
        return c * (1 + .16 * smooth(1.2, 2.2, e) * smooth(4.5, 2.2, e))[..., None]
    put(0, boards(5, 3, (.062, .040, .028), (.30, .175, .095), .05, True, .25))
    put(1, boards(6, 5, (.13, .095, .07), (.47, .36, .26), .04))
    put(3, boards(3, 9, (.055, .034, .024), (.32, .185, .10), .03, False, .35))
    # shingles: rows of round-ended scales, each a little its own way
    r, cnt = 6, 14
    best = np.zeros((h, W, 3)); depth = np.full((h, W), -9.0)
    for lay in (0, 1, 2):
        y = v * r + lay
        jr = np.floor(y).astype(int)
        fy = y - jr
        x = u * cnt + .5 * (jr % 2)
        jx = np.floor(x).astype(int) % cnt
        fx = x - np.floor(x)
        t = R(77).uniform(0, 1, (r + 3, cnt, 3))[jr % r, jx]
        yy = fy + lay * 0
    y = v * r
    jr = np.floor(y).astype(int)
    c = np.zeros((h, W, 3))
    done = np.zeros((h, W), bool)
    for back in (0, 1):  # the row whose rounded foot hangs over this place, then the one under it
        j = jr + 1 - back
        fy = y - j + 1  # 0 at the foot of the shingle
        x = u * cnt + .5 * (j % 2)
        jx = np.floor(x).astype(int) % cnt
        fx = x - np.floor(x) - .5
        t = R(77).uniform(0, 1, (r + 2, cnt, 3))[j % r, jx]
        foot = .50 * (np.abs(fx) * 2) ** 2.2 + .10 * (t[..., 1] - .5)
        inside = (fy > foot) & (np.abs(fx) < .475)
        shade = .62 + .55 * smooth(.0, .22, fy - foot) - .30 * smooth(.45, 1.35, fy)
        w = mix((.075, .058, .052), (.36, .265, .19), np.clip(.35 + .5 * t[..., 0] + .30 * noise(u, v, 150, 6, 88) + .18 * noise(u, v, 300, 14, 89), 0, 1)) * shade[..., None]
        w = mix(w, (.62, .66, .74), smooth(.10, .0, fy - foot) * .30 * t[..., 2])
        m = inside & ~done
        c[m] = w[m]
        done |= inside
    c[~done] = (.02, .017, .016)
    put(4, c)
    # the carved band: two long beasts wound round each other, gold worn off the high places
    x, yv = u * 4, (v - .5) * 2
    h1 = np.zeros((h, W)) - 1
    tone = np.zeros((h, W))
    for s, ph in ((1, 0), (-1, 0)):
        mid = s * .46 * np.sin(2 * np.pi * x)
        d = np.abs(yv - mid) / np.sqrt(1 + (s * .46 * 2 * np.pi * np.cos(2 * np.pi * x) * .5) ** 2)
        over = np.cos(2 * np.pi * x * 1.0 + (0 if s > 0 else np.pi)) * .5  # who lies on top changes at each crossing
        body = np.sqrt(np.clip(1 - (d / .155) ** 2, 0, 1))
        hh = np.where(body > 0, .45 + body * .5 + over * .25, -1)
        scale = .10 * np.cos(2 * np.pi * x * 14 + 5 * d) * body
        tone = np.where(hh > h1, body * .8 + .2 + scale, tone)
        h1 = np.maximum(h1, hh)
    for s in (-1, 1):  # leaves in the open loops
        for q in range(8):
            cx, cy = (q + .5) / 2 + .0, s * .0
            d = np.hypot((((x - cx + 2) % 4) - 2) * 2.4, yv - cy)
            lens = smooth(.30, .22, d) * (d > .10)
            tone = np.where(h1 < 0, np.maximum(tone, lens * .55), tone)
            h1 = np.where((h1 < 0) & (lens > .5), .3, h1)
    edge = smooth(.80, .84, np.abs(yv)) * smooth(.98, .94, np.abs(yv))
    tone, h1 = np.maximum(tone, edge * .85), np.maximum(h1, np.where(edge > .5, .6, -1))
    hs = __import__("scipy.ndimage").ndimage.gaussian_filter(np.clip(h1, 0, 1.3), 1.2 * k)
    lx, ly = slope(hs, 2.2)
    gild = smooth(-.1, .35, fbm(u, v, 9, 5, 121, 5)) * (h1 > 0)
    c = mix((.050, .022, .018), (.30, .155, .08), np.clip(tone, 0, 1) * (h1 > 0))
    c = mix(c, (.86, .60, .24), gild * np.clip(tone, 0, 1) * .85)
    c = c * np.clip(1 + ly * 1.1 - lx * .5, .25, 1.9)[..., None]
    put(5, c)
    p = 256 * k
    y, x = grid(p, p)
    # 0: a lit window, pointed arch, panes in lead
    ax = np.abs(x - .5)
    arch = np.maximum(ax / .38, np.where(y > .52, np.hypot(ax + .16, (y - .52)) / .54, 0))
    ins = (arch < 1) & (y > .07)
    lead = np.minimum(np.abs(((x + y) * 7) % 1 - .5), np.abs(((x - y) * 7) % 1 - .5))
    own = R(5).uniform(.6, 1.1, (20, 20))[np.floor((x + y) * 7).astype(int) % 20, np.floor((x - y) * 7).astype(int) % 20]
    glow = np.exp(-(((x - .5) / .42) ** 2 + ((y - .36) / .42) ** 2))
    c = np.array([1.0, .60, .20]) * (glow * own * 1.15 + .10)[..., None] + np.array([.4, .33, .18]) * (glow ** 5)[..., None]
    c[lead > .455] *= .12
    wood = mix((.07, .042, .03), (.36, .21, .115), np.clip(.5 + .5 * noise(x, y, 4, 40, 3), 0, 1)) * (1 + .7 * smooth(1.16, 1.06, arch) * smooth(1.0, 1.05, arch))[..., None]
    c = np.where(ins[..., None], c, wood)
    im.paste(Image.fromarray((np.clip(np.dstack([c, np.where(ins & (lead <= .455), .92, 0)]), 0, 1) * 255).astype(np.uint8)[::-1]), (0, 0))
    # 3: the banner, a gold beast curled up asleep on dark red
    b = Image.new("L", (p * 4, p * 4), 0)
    d = ImageDraw.Draw(b)
    C = lambda a, r_: (p * 2 + r_ * p * 4 * math.cos(a), p * 2 + r_ * p * 4 * math.sin(a))
    for i in range(240):  # the body winds inwards and grows
        t = i / 239
        a, r_ = -2.2 + 7.4 * t, .37 - .22 * t
        w = p * 4 * (.004 + .040 * math.sin(math.pi * min(1, t * 1.05)) ** .8 + .012 * t)
        q = C(a, r_)
        d.ellipse((q[0] - w, q[1] - w, q[0] + w, q[1] + w), fill=255)
        if i % 12 == 6 and .1 < t < .9:
            q1, q2, q3 = C(a - .055, r_ + w / p / 4 * .8), C(a + .055, r_ + w / p / 4 * .8), C(a - .10, r_ + w / p / 4 + .035)
            d.polygon([q1, q2, q3], fill=255)
    a, r_ = 5.2, .15
    q = C(a, r_)
    s = p * 4
    for dx, dy, w in ((0, 0, .055), (-.045, .012, .045), (-.085, .020, .032), (-.115, .022, .022)):
        d.ellipse((q[0] + (dx - w) * s, q[1] + (dy - w * .8) * s, q[0] + (dx + w) * s, q[1] + (dy + w * .8) * s), fill=255)
    d.polygon([(q[0] + .02 * s, q[1] - .03 * s), (q[0] + .14 * s, q[1] - .11 * s), (q[0] + .05 * s, q[1] + .01 * s)], fill=255)
    d.polygon([(q[0] + .03 * s, q[1] + .00 * s), (q[0] + .15 * s, q[1] - .03 * s), (q[0] + .04 * s, q[1] + .035 * s)], fill=255)
    d.line([(q[0] - .055 * s, q[1] - .008 * s), (q[0] - .015 * s, q[1] + .006 * s)], fill=0, width=int(.010 * s))
    g = np.asarray(b.resize((p, p), Image.LANCZOS), float)[::-1] / 255
    cloth = mix((.20, .018, .022), (.44, .045, .040), np.clip(.55 + .4 * noise(x, y, 3, 5, 7) + .2 * noise(x, y, 90, 90, 8), 0, 1))
    rim = smooth(.075, .06, np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y))) * smooth(.03, .04, np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)))
    c = mix(cloth, (.90, .64, .24), np.clip(g + rim, 0, 1) * (.8 + .2 * noise(x, y, 60, 60, 9)))
    im.paste(Image.fromarray((np.clip(np.dstack([c, c[..., 0] * 0]), 0, 1) * 255).astype(np.uint8)[::-1]), (3 * p, 0))
    ImageDraw.Draw(im).rectangle((3 * p, 0, 3 * p + 9 * k, 9 * k), fill=(255, 214, 150, 255))  # a spot of plain lamp light
    ImageDraw.Draw(im).rectangle((4 * p - 9 * k, 0, 4 * p, 9 * k), fill=(110, 255, 190, 255))  # and one of the dragon's own green
    im.save(OUT / "Trim.png")
    im.convert("RGB").resize((768, 1536)).save(WORK / "trim.jpg", quality=88)
