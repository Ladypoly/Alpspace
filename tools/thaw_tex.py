"""First Thaw: draws the pictures and models that grow there: soil (grass R, rock G, gravel B, snow lumps A), boughs of spruce and larch, whole trees built of them
(near models for the shader's slots, pictures of them for far away), grass, flowers and birds. python tools/thaw_tex.py"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent / "slopes"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from first_thaw import OUT, ROOT
from numba import njit
from scipy.ndimage import gaussian_filter, zoom
from thaw_scatter_io import blob

DST = ROOT / "Assets/Alpspace/Thaw"
DST.mkdir(exist_ok=True)
(OUT / "bin").mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(5)


def tile_noise(n, cells, seed):
    r = np.random.default_rng(seed)
    a = r.uniform(0, 6.2832, (cells, cells))
    gx, gz = np.cos(a), np.sin(a)
    t = np.arange(n) / n * cells
    i, f = t.astype(int), t - t.astype(int)
    w = f * f * f * (f * (f * 6 - 15) + 10)
    X, Z = np.meshgrid(f, f)
    U, V = np.meshgrid(w, w)
    J, I = np.meshgrid(i, i)
    d = lambda a, b: gx[(I + a) % cells, (J + b) % cells] * (X - b) + gz[(I + a) % cells, (J + b) % cells] * (Z - a)
    return 1.5 * ((d(0, 0) * (1 - U) + d(0, 1) * U) * (1 - V) + (d(1, 0) * (1 - U) + d(1, 1) * U) * V)


def fbm(n, cells, seed, o=5, g=.55, ridge=False):
    s = 0
    for k in range(o):
        q = tile_noise(n, cells * 2 ** k, seed + k)
        s = s + g ** k * ((1 - np.abs(q) * 2) if ridge else q)
    return s


even = lambda a: np.argsort(np.argsort(a.ravel())).reshape(a.shape) / a.size  # every shade equally often


def cells(n, count, seed):
    r = np.random.default_rng(seed)
    p = r.uniform(0, n, (count, 2))
    from scipy.spatial import cKDTree
    q = np.concatenate([p + [a * n, b * n] for a in (-1, 0, 1) for b in (-1, 0, 1)])
    d, i = cKDTree(q).query(np.stack(np.meshgrid(np.arange(n), np.arange(n), indexing="ij"), -1).reshape(-1, 2), k=2)
    return d[:, 0].reshape(n, n), d[:, 1].reshape(n, n), r.uniform(0, 1, count)[i[:, 0] % count].reshape(n, n)


def soil():
    n = 1024
    # grass: thousands of blades, laid over each other from dark to light, wrapped round the edges
    im = Image.new("L", (n, n), 60)
    d = ImageDraw.Draw(im)
    lean = fbm(n, 3, 40, 3)
    for k in range(26000):
        x, y = rng.uniform(0, n, 2)
        a = lean[int(y), int(x)] * 2.2 + rng.normal(0, .5) - math.pi / 2
        l = rng.uniform(9, 26)
        c = int(40 + 185 * (k / 26000) ** 1.5 * rng.uniform(.55, 1))
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                if -30 < x + ox < n + 30 and -30 < y + oy < n + 30:
                    d.line([(x + ox, y + oy), (x + ox + math.cos(a) * l, y + oy + math.sin(a) * l)], fill=c, width=2)
    grass = np.clip(np.asarray(im) / 255.0 * .8 + .1 + fbm(n, 5, 44, 3) * .22, 0, 1)
    # rock: broken faces, each tilted its own way and lit from one side, large ones broken into smaller ones
    I, J = np.meshgrid(np.arange(n), np.arange(n), indexing="ij")
    rock, wr, wq = 0, fbm(n, 5, 57, 4) * 20, fbm(n, 5, 58, 4) * 20
    for count, part, seed in ((34, .30, 60), (210, .26, 61), (1300, .20, 62), (6500, .12, 63)):
        e1, e2, tn = cells(n, count, seed)
        size = n / math.sqrt(count)
        ii, jj = ((I + wr) % n).astype(int), ((J * 1.0 + wq) % n).astype(int)
        rock = rock + part * (tn[ii, jj] * 1.5 - .75) - part * 1.1 * (1 - np.clip((e2 - e1)[ii, jj] / size / .11, 0, 1)) ** 2
    broken = np.clip(.50 + rock + fbm(n, 12, 64, 5, .62) * .20, 0, 1)
    # rock: split plates, each with its own shade, cracks between them, grain over all
    w = fbm(n, 4, 50, 4) * 26
    a1, a2, tone = cells(n, 90, 51)
    I, J = np.meshgrid(np.arange(n), np.arange(n), indexing="ij")
    p, q = ((I + w) % n).astype(int), ((J + np.roll(w, 300, 0)) % n).astype(int)
    crack = np.clip((a2 - a1)[p, q] / 9, 0, 1)
    b1, b2, tone2 = cells(n, 900, 52)
    fine = np.clip((b2 - b1)[p, q] / 4, 0, 1)
    rock = .26 + .30 * tone[p, q] + .12 * tone2[p, q] + fbm(n, 9, 53, 5, .6) * .20
    rock = np.clip(rock * (.35 + .65 * crack) * (.72 + .28 * fine), 0, 1)
    # gravel: rounded stones
    c1, c2, t3 = cells(n, 2600, 54)
    stone = np.clip((c2 - c1) / 11, 0, 1) ** .6
    gravel = np.clip(stone * (.35 + .55 * t3) + .05 + fbm(n, 24, 55, 3) * .10, 0, 1)
    lumps = even(fbm(n, 6, 56, 5, .6))
    Image.fromarray((np.dstack([grass, broken, gravel, lumps]) * 255).astype(np.uint8)).save(DST / "ThawSoil.png")


S = 4  # drawn this much larger


def bough(kind, w, h, seed):
    """One branch from above: foot at the bottom, tip at the top."""
    r = np.random.default_rng(seed)
    W, H = w * S, h * S
    im = Image.new("RGBA", (W, H), (30, 38, 18, 0) if kind == 0 else (70, 78, 28, 0))
    d = ImageDraw.Draw(im)
    needles, wood = [], []

    def twig(x, y, a, l, depth, thick):
        step = (92, 58, 30)[depth] * (1 if kind == 0 else 1.25)
        n = max(3, int(l / step))
        for i in range(n):
            f = i / n
            x2, y2 = x + math.cos(a) * l / n, y + math.sin(a) * l / n
            wood.append((x, y, x2, y2, max(2, thick * (1 - f)), depth))
            for _ in range(int(l / n / (3.2 if kind == 0 else 15)) + 1):
                t = r.uniform(0, 1)
                px, py = x + (x2 - x) * t, y + (y2 - y) * t
                if kind == 0:
                    for s in (-1, 1):
                        needles.append((px, py, a + s * r.uniform(.35, 1.05), r.uniform(20, 34) * (1 - .3 * f), f, depth))
                else:  # larch: small bunches of soft new needles
                    c = r.uniform(0, 6.28)
                    for q in range(11):
                        needles.append((px, py, c + q * .571 + r.uniform(-.2, .2), r.uniform(14, 27), f, depth))
            a += r.normal(0, .05)
            x, y = x2, y2
            if depth < 2 and (i > 0 or depth == 0):
                left = l * (1 - f)
                for s in (-1, 1):
                    if r.random() < .93:
                        long = min(left * .80 + 90, W * .50) * (.55 + .45 * min(1, f * 4 + .3)) if depth == 0 else min(left * .55, 210)
                        twig(x, y, a + s * r.uniform(.60, .86), long * r.uniform(.78, 1.05), depth + 1, thick * .55)

    twig(W / 2, H - 4, -math.pi / 2, H * .93, 0, 15)
    order = r.permutation(len(needles))
    for x1, y1, x2, y2, t, _ in wood:
        d.line([(x1, y1), (x2, y2)], fill=(74, 56, 40, 255) if kind == 0 else (112, 86, 56, 255), width=int(t))
    for i, q in enumerate(order):
        x, y, a, l, f, depth = needles[q]
        k = .45 + .55 * i / len(order)
        k *= .82 + .30 * f + r.uniform(-.10, .10)
        c = np.array([88, 112, 66]) if kind == 0 else np.array([140, 166, 70])
        if f > .72 and depth and kind == 0:
            c = np.array([104, 142, 62])  # this year's tips
        c = np.clip(c * k, 0, 255).astype(int)
        d.line([(x, y), (x + math.cos(a) * l, y + math.sin(a) * l)], fill=(*c, 255), width=4 if kind == 0 else 3)
    a = np.asarray(im, float)
    m = a[..., 3:] / 255
    small = lambda q: q.reshape(h, S, w, S, -1).mean((1, 3))
    al = small(m)
    rgb = small(a[..., :3] * m) / np.maximum(al, 1e-3)
    for _ in range(40):  # colour runs on under the clear parts, or their edges turn dark
        blur = np.dstack([gaussian_filter(rgb[..., k] * (al[..., 0] > .1), 2) for k in range(3)]) / np.maximum(gaussian_filter((al[..., 0] > .1) * 1.0, 2), 1e-3)[..., None]
        rgb = np.where(al > .1, rgb, blur)
    return np.dstack([rgb, al * 255])


# atlas 2048 x 1024, v up: upper half boughs (4 of 512 px: two spruce, two larch), lower half whole trees (8 of 256 x 512), bark in a strip of the last bough cell
AW, AH = 2048, 1024


def tree(kind, seed):
    """A tree one metre high. Vertices, uv, colour (shade, sway, 0, core), faces."""
    r = np.random.default_rng(seed)
    V, U, C, F = [], [], [], []

    def quad(p, uv, c):
        b = len(V)
        V.extend(p), U.extend(uv), C.extend(c)
        F.extend([(b, b + 1, b + 2), (b, b + 2, b + 3)])

    lean = r.normal(0, .012, 2)
    trunk = lambda y: np.array([lean[0] * y * 3 * y, y, lean[1] * y * 3 * y])
    rad = lambda y: (.0125 if kind == 0 else .0115) * (1 - y) + .0015
    for a in range(4):  # trunk
        t0, t1 = a * math.pi / 2, (a + 1) * math.pi / 2
        q = lambda y, t: trunk(y) + rad(max(y, 0)) * np.array([math.cos(t), 0, math.sin(t)])
        u0, u1 = (1998 + a * 10) / AW, (2008 + a * 10) / AW
        quad([q(-.05, t0), q(.95, t0), q(.95, t1), q(-.05, t1)], [(u0, .52), (u0, .98), (u1, .98), (u1, .52)], [(.55, 0, 0, 0), (.8, .5, 0, 0), (.8, .5, 0, 0), (.55, 0, 0, 0)])
    # whorls of five boughs each: a closed, ragged skirt, every one turned against the one below
    tiers, turn = (11 if kind == 0 else 10), r.uniform(0, 6.28)
    for i in range(tiers):
        f = i / (tiers - 1)
        y = ((.17 if kind == 0 else .24) + (.81 if kind == 0 else .74) * f ** .74) + r.uniform(-.008, .008)
        L = (.225 * (1 - f) ** .86 + .055) if kind == 0 else (.185 * (1 - f) ** .70 + .055) * (.88 + .16 * math.sin(i * 2.3 + seed))
        turn += .63 + r.uniform(-.15, .15)
        sides = 5 if i < tiers - 3 else 4 if i < tiers - 1 else 3
        for q in range(sides):
            a = turn + (q + r.uniform(-.13, .13)) * 6.2832 / sides
            l = L * r.uniform(.82, 1.16)
            droop = ((-.60 - .55 * f ** 2) if kind == 0 else (-.80 if (q + i) % 2 else -.34) - .40 * f ** 3) + r.normal(0, .08)
            out = np.array([math.cos(a), 0, math.sin(a)])
            side = np.array([-out[2], 0, out[0]])
            d = out * math.cos(droop) + np.array([0, math.sin(droop), 0])
            root = trunk(y) + np.array([0, .012, 0]) - d * l * .05
            tip = trunk(y) + d * l
            half = l * (.80 if sides == 5 else .95)
            cell = int(r.integers(0, 2)) * 512
            u0, u1 = (cell + 3) / AW, (cell + (509 if cell < 512 else 452)) / AW
            lo, hi = .34 + .22 * f, .86 + .14 * f
            quad([root - side * half * .62, tip - side * half, tip + side * half, root + side * half * .62], [(u0, .503), (u0, .997), (u1, .997), (u1, .503)],
                 [(lo, .3 * y, 0, 0), (hi, .3 + .7 * y, 0, 0), (hi, .3 + .7 * y, 0, 0), (lo, .3 * y, 0, 0)])
    return [np.array(k, float) for k in (V, U, C)] + [np.array(F)]


@njit(cache=True)
def draw(V, U, C, F, tex, W, H, half, ca, sa, low):
    """The tree seen square from the side, one light from above left."""
    img, z = np.zeros((H, W, 4)), np.full((H, W), -1e9)
    TH, TW = tex.shape[0], tex.shape[1]
    for t in range(len(F)):
        a, b, c = F[t]
        px = np.array([(V[k, 0] * ca + V[k, 2] * sa) / half * W / 2 + W / 2 for k in (a, b, c)])
        pz = np.array([-V[k, 0] * sa + V[k, 2] * ca for k in (a, b, c)])
        py = np.array([(1 - (V[k, 1] + low) / (1 + low)) * H for k in (a, b, c)])
        e = V[b] - V[a]
        g = V[c] - V[a]
        n = np.array([e[1] * g[2] - e[2] * g[1], e[2] * g[0] - e[0] * g[2], e[0] * g[1] - e[1] * g[0]])
        n /= math.sqrt((n * n).sum()) + 1e-12
        if n[1] < 0:
            n = -n
        lit = .62 + .38 * n[1]
        det = (px[1] - px[0]) * (py[2] - py[0]) - (px[2] - px[0]) * (py[1] - py[0])
        if abs(det) < 1e-9:
            continue
        for i in range(max(0, int(py.min())), min(H, int(py.max()) + 1)):
            for j in range(max(0, int(px.min())), min(W, int(px.max()) + 1)):
                x, y = j + .5, i + .5
                w1 = ((x - px[0]) * (py[2] - py[0]) - (px[2] - px[0]) * (y - py[0])) / det
                w2 = ((px[1] - px[0]) * (y - py[0]) - (x - px[0]) * (py[1] - py[0])) / det
                w0 = 1 - w1 - w2
                if w0 < 0 or w1 < 0 or w2 < 0:
                    continue
                d = w0 * pz[0] + w1 * pz[1] + w2 * pz[2]
                if d < z[i, j]:
                    continue
                u, v = w0 * U[a, 0] + w1 * U[b, 0] + w2 * U[c, 0], w0 * U[a, 1] + w1 * U[b, 1] + w2 * U[c, 1]
                q = tex[min(TH - 1, max(0, int((1 - v) * TH))), min(TW - 1, max(0, int(u * TW)))]
                if q[3] < 90:
                    continue
                s = (w0 * C[a, 0] + w1 * C[b, 0] + w2 * C[c, 0]) * lit * (.72 + .28 * min(1.0, max(0.0, d / half + .75)))
                z[i, j] = d
                img[i, j, 0], img[i, j, 1], img[i, j, 2], img[i, j, 3] = q[0] * s, q[1] * s, q[2] * s, 255
    return img


def snowed(q, seed):
    """Fresh snow on a bough: thick pads along its twigs, lit from the trunk's side (which is up, for the bough hangs), green tips and undersides left free."""
    from scipy.ndimage import distance_transform_edt as edt
    n = q.shape[0]
    al = q[..., 3] / 255
    body = gaussian_filter(al, 7) > .42
    rim = np.clip(edt(body) / 30, 0, 1)
    lump = gaussian_filter(fbm(n, 12, seed, 3, .6), 1.5)
    twig = gaussian_filter(fbm(n, 28, seed + 9, 2), 1)
    up = np.linspace(0, 1, n)[:, None]  # 1 at the foot
    d = rim * 1.05 + lump * .62 + twig * .36 - .74 - .30 * np.clip(up - .9, 0, .1) * 10
    cover = np.clip(d * 5, 0, 1) ** 1.2
    cover = cover * cover * (3 - 2 * cover) * (gaussian_filter(al, 9) > .3)
    h = gaussian_filter(np.clip(d, 0, .55) ** .6 * 15 + lump * 3, 1.6)
    gy, gx = np.gradient(h)
    nz = 1 / np.sqrt(1 + (gx * .8) ** 2 + (gy * .8) ** 2)
    light = np.clip((-gy * .8 * .62 - gx * .8 * .25) * -1 * nz + nz * .74, 0, 1.12)
    light = np.clip(.30 + .78 * light, 0, 1)[..., None]
    snow = np.array([150, 176, 222]) * (1 - light) + np.array([250, 252, 255]) * light
    fall = np.clip(gaussian_filter(np.roll(cover, -9, 0), 4) - cover, 0, 1)[..., None]  # the pad's own shadow on the needles towards the tip
    green = q[..., :3] * (1 - .62 * fall) * np.array([.86, .92, 1.0])
    dust = np.clip(twig * 1.6 + .1, 0, .34)[..., None]
    green = green * (1 - dust) + np.array([205, 218, 238]) * dust
    c = cover[..., None]
    return np.dstack([green * (1 - c) + snow * c, np.maximum(q[..., 3], np.clip(cover * 1.5, 0, 1) * 255)])


def trees(snow=False):
    atlas = np.zeros((AH, AW, 4))
    for k in range(4):
        q = bough(k // 2, 512, 512, 20 + k)
        atlas[:512, k * 512:(k + 1) * 512] = snowed(q, 300 + k * 17) if snow else q
    x = np.linspace(0, 1, 56)
    bark = np.clip(.5 + zoom(tile_noise(512, 32, 70)[:, :56], 1) * .5 + .22 * np.sin(x * 40 + tile_noise(512, 8, 71)[:, :56] * 9), 0, 1)
    atlas[:512, 1992:] = np.dstack([92 * (.5 + bark * .8), 74 * (.5 + bark * .8), 60 * (.5 + bark * .8), np.full_like(bark, 255)])
    pack = []
    for kind in (0, 1):
        for v in range(4):
            m = tree(0, v)
            if snow:
                m[2][:, 0] **= .42  # snow throws the light about: softer in the shade of the boughs above
            if kind:  # a larch: the same tree, slimmer, its boughs held higher and airy with new needles
                V, U = m[0], m[1]
                bough_ = U[:, 0] < .97
                far = np.hypot(V[:, 0], V[:, 2])
                V[:, 1] += np.where(bough_, .30 * far, 0)
                V[:, [0, 2]] *= .84
                U[:, 0] += np.where(bough_, .5, 0)
            a, b = math.cos(.4 + v), math.sin(.4 + v)
            big = draw(*m, atlas, 256 * 3, 512 * 3, .27, a, b, .05)
            al = big[..., 3:] / 255
            f = lambda q: q.reshape(512, 3, 256, 3, -1).mean((1, 3))
            s = f(al)
            rgb = f(big[..., :3] * al) / np.maximum(s, 1e-3)
            if snow:
                rgb = np.clip((rgb / 255 * 1.42) ** 1.25 * 255, 0, 255)  # the pads as bright as in the near models, the needles between them darker
            for _ in range(24):
                blur = np.dstack([gaussian_filter(rgb[..., q] * (s[..., 0] > .1), 2) for q in range(3)]) / np.maximum(gaussian_filter((s[..., 0] > .1) * 1.0, 2), 1e-3)[..., None]
                rgb = np.where(s > .1, rgb, blur)
            atlas[512:, (kind * 4 + v) * 256:(kind * 4 + v + 1) * 256] = np.dstack([rgb, s * 255])
            # a dark heart of the tree's own picture, so no light falls through it
            V, U, C, F = m
            for t in (0.0, math.pi / 2):
                o = np.array([math.cos(t), 0, math.sin(t)]) * .62
                n = len(V)
                u0, u1 = ((kind * 4 + v) * 256 + 2) / AW, ((kind * 4 + v + 1) * 256 - 2) / AW
                V = np.concatenate([V, [o * -.20 + [0, 0, 0], o * -.20 + [0, .74, 0], o * .20 + [0, .74, 0], o * .20 + [0, 0, 0]]])
                U = np.concatenate([U, [(u0, .025), (u0, .492), (u1, .492), (u1, .025)]])
                C = np.concatenate([C, [(.55, 0, 0, 1), (.72, .8, 0, 1), (.72, .8, 0, 1), (.55, 0, 0, 1)]])
                F = np.concatenate([F, [(n, n + 1, n + 2), (n, n + 2, n + 3)]])
            if kind:
                continue  # the shader makes the larch out of the spruce
            pack += [V.astype(np.float32), U.astype(np.float32), C.astype(np.float32), F.astype(np.int32)]
            print("tree", kind, v, "triangles", len(F))
    Image.fromarray(np.clip(atlas, 0, 255).astype(np.uint8)).save(DST / ("ThawTreesSnow.png" if snow else "ThawTrees.png"))
    if snow:
        return
    blob(OUT / "bin/treemodels.bin", *pack)


if __name__ == "__main__" and "snow" in sys.argv:  # only the snowed trees round the hut
    trees(True)
    sys.exit()
if __name__ == "__main__":
    soil()
    trees()
    trees(True)
    a = Image.open(DST / "ThawTrees.png")
    bg = Image.new("RGBA", a.size, (150, 180, 210, 255))
    bg.alpha_composite(a)
    s = Image.open(DST / "ThawSoil.png")
    sheet = Image.new("RGB", (2048, 1536))
    sheet.paste(bg.convert("RGB"), (0, 0))
    for i, c in enumerate(s.split()):
        sheet.paste(c.resize((512, 512)).convert("RGB"), (i * 512, 1024))
    sheet.save(OUT / "tex.jpg", quality=88)
