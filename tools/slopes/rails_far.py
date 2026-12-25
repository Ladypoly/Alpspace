"""Runaway Express: the mountains round it, and its evening sky. python tools/slopes/rails_far.py [land] [sky]
land: a height field of 8 km worn by water, its light and shadow painted into one picture (RailsLand.png), and a mesh with its triangles where a rider's eye needs them (output/rails/land.bin).
sky: the clouds as a picture round the horizon (RailsSky.png: colour, cover in alpha)."""
import math
import struct
import sys
from pathlib import Path

import numpy as np
from numba import njit, prange
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates, maximum_filter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import runaway_express as rx

ROOT = Path(__file__).resolve().parents[2]
OUT, TMP = ROOT / "Assets/Alpspace/Rails", ROOT / "output/rails"
SUN = np.array([-.43, .30, .85])
SUN = SUN / np.linalg.norm(SUN)
N, C = 1025, 8.0
X0, Z0 = -C * (N - 1) / 2, 950 - C * (N - 1) / 2
WARM, COOL = np.array([1.30, .74, .36]), np.array([.150, .215, .430])


def fbm(x, z, scale, octaves, seed, ridge=False, gain=.5):
    out, a, tot = 0, 1.0, 0
    w = 1.0
    for k in range(octaves):
        r = np.random.default_rng(seed + k * 17)
        ang = r.uniform(0, 6.28)
        ox, oz = r.uniform(-999, 999, 2)
        u, v = (x * math.cos(ang) - z * math.sin(ang)) / scale + ox, (x * math.sin(ang) + z * math.cos(ang)) / scale + oz
        n = _val(np.ascontiguousarray(u), np.ascontiguousarray(v), seed + k)
        if ridge:
            n = (1 - np.abs(n)) ** 2
            out = out + n * a * w
            w = np.clip(n * 1.6, 0, 1)
        else:
            out = out + n * a
        tot += a
        a *= gain
        scale /= 2.03
    return out / tot


@njit(cache=True, parallel=True)
def _val(u, v, seed):
    """Gradient noise, about -1..1."""
    out = np.empty(u.shape)
    H, W = u.shape
    def_ = 0.0
    for i in prange(H):
        for j in range(W):
            a, b = math.floor(u[i, j]), math.floor(v[i, j])
            f, h = u[i, j] - a, v[i, j] - b
            s, t = f * f * f * (f * (f * 6 - 15) + 10), h * h * h * (h * (h * 6 - 15) + 10)
            q = 0.0
            for e in range(4):
                p, r = a + (e & 1), b + (e >> 1)
                n = math.sin(p * 127.1 + r * 311.7 + seed * 74.7) * 43758.5453
                g = (n - math.floor(n)) * 6.2831853
                q += (math.cos(g) * (f - (e & 1)) + math.sin(g) * (h - (e >> 1))) * (s if e & 1 else 1 - s) * (t if e >> 1 else 1 - t)
            out[i, j] = q * 1.5
    return out


@njit(cache=True)
def erode(h, count, seed, keep):
    """Drops of water that cut gullies and lay down fans. keep: 0 where nothing may change."""
    np.random.seed(seed)
    n = h.shape[0]
    for _ in range(count):
        x, y = np.random.random() * (n - 3) + 1, np.random.random() * (n - 3) + 1
        dx = dy = 0.0
        sp, water, sed = 1.0, 1.0, 0.0
        for _ in range(70):
            i, j = int(y), int(x)
            f, g = x - j, y - i
            a, b, c, d = h[i, j], h[i, j + 1], h[i + 1, j], h[i + 1, j + 1]
            gx, gy = (b - a) * (1 - g) + (d - c) * g, (c - a) * (1 - f) + (d - b) * f
            z = a * (1 - f) * (1 - g) + b * f * (1 - g) + c * (1 - f) * g + d * f * g
            dx, dy = dx * .08 - gx * .92, dy * .08 - gy * .92
            m = math.sqrt(dx * dx + dy * dy)
            if m < 1e-6:
                break
            dx, dy = dx / m, dy / m
            x, y = x + dx, y + dy
            if x < 1 or y < 1 or x > n - 3 or y > n - 3:
                break
            i2, j2 = int(y), int(x)
            f2, g2 = x - j2, y - i2
            z2 = h[i2, j2] * (1 - f2) * (1 - g2) + h[i2, j2 + 1] * f2 * (1 - g2) + h[i2 + 1, j2] * (1 - f2) * g2 + h[i2 + 1, j2 + 1] * f2 * g2
            dz = z2 - z
            cap = max(-dz, .06) * sp * water * 1.5
            if sed > cap or dz > 0:
                q = min(dz, sed) if dz > 0 else (sed - cap) * .25
                sed -= q
            else:
                q = -min((cap - sed) * .30, -dz)
                sed -= q
            for e, w in ((0, (1 - f) * (1 - g)), (1, f * (1 - g)), (2, (1 - f) * g), (3, f * g)):
                h[i + (e >> 1), j + (e & 1)] += q * w * keep[i + (e >> 1), j + (e & 1)]
            sp = math.sqrt(max(0.0, sp * sp - dz * .5))
            water *= .985
    return h


@njit(cache=True, parallel=True)
def shadow(h, c, sx, sy, sz, soft):
    """How much of the sun reaches each place."""
    H, W = h.shape
    out = np.empty((H, W), np.float32)
    m = math.hypot(sx, sz)
    ux, uz, up = sx / m, sz / m, sy / m
    top = h.max()
    for i in prange(H):
        for j in range(W):
            best, t, y = 1.0, 1.5, h[i, j]
            while True:
                x, z = j + ux * t, i + uz * t
                ray = y + up * t * c
                if ray > top or x < 0 or z < 0 or x > W - 2 or z > H - 2:
                    break
                a, b = int(z), int(x)
                f, g = x - b, z - a
                q = (h[a, b] * (1 - f) + h[a, b + 1] * f) * (1 - g) + (h[a + 1, b] * (1 - f) + h[a + 1, b + 1] * f) * g
                best = min(best, .5 + (ray - q) / (soft * t * c))
                if best <= 0:
                    break
                t += .8 + t * .01
            out[i, j] = max(0.0, min(1.0, best))
    return out


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def land():
    x, z = X0 + C * np.arange(N), Z0 + C * np.arange(N)
    X, Z = np.meshgrid(x, z)
    zc = np.clip(Z, 20, 1910)
    cx = rx.centre(zc)
    u = X - cx
    a = np.abs(u)
    # the valley: it follows the way down, starts under a great wall behind the summit and opens into the evening beyond the station
    fall = rx.base(zc) - np.maximum(Z - 1910, 0) * .16 + np.maximum(20 - Z, 0) * .10
    wob = fbm(X, Z, 900, 3, 5) * 150
    side = np.clip((a - 150 + wob * .3) / 1, 0, None)
    crest = 560 + 170 * fbm(X * 0 + np.sign(u) * 700, Z, 620, 3, 9)
    t = side / crest
    open_ = smooth(1750, 2900, Z)
    wall = (330 + 130 * fbm(X, Z, 1400, 2, 3)) * (1 - .45 * open_)
    flank = wall * np.where(t < 1, 1.25 * t - .25 * t ** 3, np.maximum(.35, 1 - .42 * (t - 1)))
    r1 = fbm(X + 160 * fbm(X, Z, 700, 2, 6), Z + 160 * fbm(X, Z, 700, 2, 7), 1650, 7, 40, ridge=True, gain=.46)
    r2 = fbm(X + 60 * fbm(X, Z, 300, 2, 8), Z, 460, 5, 60, ridge=True, gain=.45)
    rough = smooth(120, 420, a)
    h = fall + flank + rough * ((r1 - .42) * 620 + (r2 - .4) * 90)
    head = smooth(-60, -900, Z)  # the summit wall behind the start
    h += head * (330 + 260 * (r1 - .4))
    # a wide valley past the finish, and two ranges that close the view
    out = np.hypot(X * .9, Z - 950)
    far = smooth(2300, 3400, out)
    h += far * (260 * r1 + 180 * fbm(X, Z, 1900, 3, 77)) * (1 - .35 * smooth(.5, 1, np.cos(np.arctan2(X, Z - 950) - math.atan2(SUN[0], SUN[2])))) + open_ * -60 * np.exp(-(u / 700) ** 2)
    keep = smooth(230, 420, a) + (Z < -260) * 1.0 + (Z > 2060) * 1.0
    keep = np.clip(gaussian_filter(np.clip(keep, 0, 1), 4), 0, 1) * smooth(0, 1, np.maximum(np.maximum(a - 215, -Z - 120), Z - 1950) / 60)
    # steep faces: ribs and gullies that run down them, and shelves of harder rock right across
    st = smooth(.55, 1.1, np.hypot(*np.gradient(gaussian_filter(h, 2), C))) * keep
    h += st * (fbm(X, Z, 210, 4, 130, ridge=True, gain=.5) - .45) * 150
    lay = (h + .16 * X - .11 * Z) / 92 + 1.7 * fbm(X, Z, 520, 4, 140)  # the layers dip, bend and break off
    h += st * (smooth(.25, .95, lay - np.floor(lay)) - (lay - np.floor(lay))) * 92 * .55 * smooth(-.25, .35, fbm(X, Z, 380, 3, 151))
    h = erode(h.copy(), 200000, 4, keep)
    h = gaussian_filter(h, .7)
    # it meets the built mountain where that ends
    inside = (Z > -90) & (Z < 1915)
    rim = rx.rim(X, np.clip(Z, -60, 1909))
    k = np.where(inside, 1 - smooth(196, 330, a), (1 - smooth(196, 330, np.hypot(np.maximum(a - 40, 0), np.maximum(np.maximum(-80 - Z, Z - 1910), 0) + 160))))
    low = np.where(inside & (a < 196), 14.0, 0) + np.where(~inside & (a < 170), 5.0, 0)  # under the built snow it lies out of sight
    h = h * (1 - k) + (rim - low) * k
    np.save(TMP / "land.npy", h.astype(np.float32))
    print("heights", round(h.min()), round(h.max()))

    # the picture: 4096, light and shade painted in
    M = 4096
    q = (np.arange(M) + .5) / M * (N - 1)
    H = map_coordinates(h, np.meshgrid(q, q, indexing="ij"), order=3, mode="nearest")
    c = C * (N - 1) / M
    gx, gz = np.meshgrid(X0 + q * C, Z0 + q * C)
    d1, d2 = fbm(gx, gz, 60, 5, 90), fbm(gx, gz, 34, 4, 95, ridge=True)
    steep0 = np.hypot(*np.gradient(H, c))
    on = smooth(.55, 1.05, gaussian_filter(steep0, 2))
    la = (H + .16 * gx - .11 * gz) / 31 + 2.2 * fbm(gx, gz, 190, 4, 97) + .35 * d1
    some = smooth(-.20, .35, fbm(gx, gz, 150, 3, 98))
    fl = la - np.floor(la)
    H2 = H + on * (d1 * 9 + (d2 - .4) * 24 + (smooth(.45, 1, fl) - fl) * 31 * .7 * some)
    nz, nx = np.gradient(H2, c)
    ln = np.sqrt(nx ** 2 + nz ** 2 + 1)
    ndl = np.clip((-nx * SUN[0] + SUN[1] - nz * SUN[2]) / ln, 0, 1)
    sh = shadow(H.astype(np.float64), c, *SUN, .035)
    sh = gaussian_filter(sh, 1.2)
    ao = np.clip(1 + (H2 - gaussian_filter(H2, 14)) / 20, .45, 1.15) * np.clip(1 + (H - gaussian_filter(H, 70)) / 160, .6, 1.12)
    steep = np.hypot(nx, nz)
    rock = smooth(1.0, 1.34, gaussian_filter(steep, .8) + d1 * .22 + (d2 - .4) * .30)
    strata = .5 + .5 * np.sin(la * 6.28 + d1 * 5)
    stone = np.array([.132, .130, .142])[None, None] * (.72 + .55 * strata[..., None] + .8 * d1[..., None])
    snow = np.array([.88, .90, .94])
    line = rx.base(np.clip(gz, 20, 1910)) + 210 + 60 * fbm(gx, gz, 420, 3, 22)
    wood = smooth(-.05, .30, fbm(gx, gz, 260, 4, 31) + .25 * fbm(gx, gz, 40, 2, 33)) * smooth(30, -40, H - line) * (1 - smooth(.85, 1.25, steep))
    speck = np.clip(.5 + 1.4 * fbm(gx, gz, 13, 2, 35), 0, 1)
    alb = snow * (1 - rock[..., None]) + stone * rock[..., None]
    alb = alb * (1 - wood[..., None] * (.55 + .45 * speck[..., None])) + np.array([.055, .070, .066]) * (wood * (.55 + .45 * speck))[..., None]
    up = 1 / ln
    lit = WARM * (ndl * sh)[..., None] + (COOL * (.55 + .55 * up[..., None]) + np.array([.10, .055, .045]) * (1 - up[..., None])) * ao[..., None]
    col = np.clip(alb * lit * 1.06, 0, 1)
    srgb = np.where(col <= .0031308, col * 12.92, 1.055 * col ** (1 / 2.4) - .055)
    im = Image.fromarray((np.dstack([srgb, rock]) * 255 + .5).astype("uint8"), "RGBA").transpose(Image.FLIP_TOP_BOTTOM)  # v up is z up
    im.save(OUT / "RailsLand.png")
    im.convert("RGB").resize((1024, 1024), Image.LANCZOS).save(TMP / "land.jpg", quality=90)

    net()


def net():
    """The mesh: triangles only where an outline or a fold is seen; light and shade lie in the picture."""
    h = np.load(TMP / "land.npy").astype(np.float64)
    X, Z = np.meshgrid(X0 + C * np.arange(N), Z0 + C * np.arange(N))
    a = np.abs(X - rx.centre(np.clip(Z, 20, 1910)))
    inside = (Z > -90) & (Z < 1915)
    eyes = []
    for ez in np.arange(20, 1900, 150.0):
        for ex in (-45, 0, 45):
            eyes.append(((float(rx.centre(ez)) + ex - X0) / C, float(rx.rim(float(rx.centre(ez)) + ex, ez)) + 14, (ez - Z0) / C))
    low_ = h.copy()
    hid = seen(low_, np.array(eyes), C)
    hid = -maximum_filter(-hid, 5)
    edge = (hid <= 1) & (maximum_filter(hid, 5) > 10)
    edge = maximum_filter(edge.astype(np.uint8), 3) > 0
    d = np.hypot(np.maximum(a - 60, 0), np.maximum(np.maximum(20 - Z, Z - 1900), 0))
    tol = np.maximum(d, 160) * .0195 * np.where(edge, 1.5, 6.0 + np.clip(hid / 4, 0, 90))
    tol = np.where((Z > 1900) & (np.abs(X - rx.centre(1910.)) < 1300) & (hid < 30), tol * .75, tol)  # what stands at the end of the valley is looked at all the way down
    buried = inside & (a < 178)
    tol = np.where(buried, 400, tol)
    cap = np.where(d < 250, 16, np.where(d < 700, 32, 256)).astype(np.int64)
    cap = np.where(buried, 4, cap)
    err = errors(h, tol, cap)
    t = mesh(err)
    j, i = t[:, [0, 2, 4]], t[:, [1, 3, 5]]
    px, pz = X0 + C * j, Z0 + C * i
    ua = np.abs(px - rx.centre(np.clip(pz, 20, 1910)))
    hide = ((ua < 186) & (pz > -78) & (pz < 1905)).all(1)
    t = t[~hide]
    low = np.min([hid[t[:, 1], t[:, 0]], hid[t[:, 3], t[:, 2]], hid[t[:, 5], t[:, 4]], hid[t[:, [1, 3, 5]].mean(1).astype(int), t[:, [0, 2, 4]].mean(1).astype(int)]], 0)
    t = t[low < 30]
    mx, mz = X0 + C * t[:, [0, 2, 4]].mean(1), Z0 + C * t[:, [1, 3, 5]].mean(1)
    key = np.where(mz < -80, 0, np.where(mz > 1900, 1, 2 + (mx > 0) + 2 * (mz > 900))).astype(int)
    b = [struct.pack("<i", len(np.unique(key)))]
    for k in np.unique(key):
        q = t[key == k].reshape(-1, 2)
        w, f = np.unique(q, axis=0, return_inverse=True)
        f = f.reshape(-1, 3)
        v = np.stack([X0 + C * w[:, 0], h[w[:, 1], w[:, 0]], Z0 + C * w[:, 1]], 1)
        n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
        f[n[:, 1] < 0] = f[n[:, 1] < 0][:, ::-1]
        uv = np.stack([w[:, 0] / (N - 1), w[:, 1] / (N - 1)], 1)
        b += [struct.pack("<ii", len(v), len(f)), np.float32(v).tobytes(), np.float32(uv).tobytes(), np.int32(f).tobytes()]
    (TMP / "land.bin").write_bytes(b"".join(b))
    print("land triangles", len(t), "tiles", len(np.unique(key)), [int((key == k).sum()) for k in np.unique(key)])


@njit(cache=True, parallel=True)
def seen(h, eyes, c):
    H, W = h.shape
    out = np.full((H, W), 1e9)
    for i in prange(H):
        for j in range(W):
            for e in range(len(eyes)):
                ex, ey, ez = eyes[e]
                dx, dz = j - ex, i - ez
                n = max(1, int(max(abs(dx), abs(dz)) / 1.5))
                y, worst = h[i, j], 0.0
                for k in range(1, n):
                    t = k / n
                    q = h[int(ez + dz * t + .5), int(ex + dx * t + .5)] - (ey + (y - ey) * t)
                    worst = max(worst, q / t)
                    if worst > out[i, j]:
                        break
                out[i, j] = min(out[i, j], worst)
                if out[i, j] <= 0:
                    break
    return out


@njit(cache=True)
def errors(h, tol, cap):
    """Right triangles from the smallest to the largest: each keeps the worst error of all it holds."""
    n = h.shape[0]
    s = n - 1
    err = np.zeros((n, n), np.float32)
    small = s * s * 2 - 2 + s * s * 2
    parents = small - s * s
    for i in range(small - 1, -1, -1):
        k = i + 2
        ax = ay = bx = by = cx = cy = 0
        if k & 1:
            bx = by = cx = s
        else:
            ax = ay = cy = s
        k >>= 1
        while k > 1:
            mx, my = (ax + bx) >> 1, (ay + by) >> 1
            if k & 1:
                bx, by, ax, ay = ax, ay, cx, cy
            else:
                ax, ay, bx, by = bx, by, cx, cy
            cx, cy = mx, my
            k >>= 1
        mx, my = (ax + bx) >> 1, (ay + by) >> 1
        e = abs(h[my, mx] - (h[ay, ax] + h[by, bx]) / 2) / tol[my, mx]
        if max(abs(ax - bx), abs(ay - by)) > cap[my, mx]:
            e = 9.0
        if i < parents:
            e = max(e, err[(ay + cy) >> 1, (ax + cx) >> 1], err[(by + cy) >> 1, (bx + cx) >> 1])
        err[my, mx] = max(err[my, mx], e)
    return err


def mesh(err):
    s = N - 1
    out, stack = [], [(0, 0, s, s, s, 0), (s, s, 0, 0, 0, s)]
    while stack:
        ax, ay, bx, by, cx, cy = stack.pop()
        mx, my = (ax + bx) >> 1, (ay + by) >> 1
        if abs(ax - cx) + abs(ay - cy) > 1 and err[my, mx] > 1:
            stack.append((cx, cy, ax, ay, mx, my))
            stack.append((bx, by, cx, cy, mx, my))
        else:
            out.append((ax, ay, bx, by, cx, cy))
    return np.array(out)


def sky():
    """Two layers of cloud seen from below, lit by a low sun: gold along the edges it reaches, violet inside."""
    W, H = 2048, 512
    az = (np.arange(W) + .5) / W * 2 * math.pi - math.pi
    v = 1 - (np.arange(H) + .5) / H  # the top row is the zenith
    el = (v ** 1.6) * math.pi / 2
    A, E = np.meshgrid(az, el)
    D = np.stack([np.sin(A) * np.cos(E), np.sin(E), np.cos(A) * np.cos(E)], -1)
    col, cover = np.zeros((H, W, 3)), np.zeros((H, W))
    s2 = SUN[[0, 2]] / np.linalg.norm(SUN[[0, 2]])
    for top, scale, lo, hi, thick, seed, stretch in ((1.0, .55, .06, .44, .6, 300, 3.2), (.42, .30, .05, .40, 1.3, 343, 2.0)):
        P = D[..., [0, 2]] / (D[..., 1:2] + .085) * top
        f = lambda px, pz: fbm(px * .9 + pz * .35, (pz - px * .35) / stretch * 1.0, scale, 6, seed, gain=.56) + .35 * fbm(px, pz, scale * 3.2, 2, seed + 9)
        px, pz = P[..., 0], P[..., 1]
        dens = smooth(lo, hi, f(px, pz) + .02)
        ray = np.zeros_like(dens)
        for k in range(1, 7):
            st = scale * .05 * k ** 1.4
            ray += smooth(lo, hi, f(px + s2[0] * st, pz + s2[1] * st) + .02) * (1 if k < 4 else .6)
        light = np.exp(-ray * .55 * thick)
        toward = np.clip(D @ SUN, 0, 1)
        edge = np.exp(-dens * 2.2)
        warm = np.array([1.0, .56, .26]) * (.80 + .9 * toward[..., None] ** 3) + np.array([.9, .7, .45]) * (toward[..., None] ** 14) * edge[..., None]
        cool = np.array([.42, .26, .36]) * (.75 + .6 * toward[..., None] ** 2)
        c = cool * (1 - light[..., None]) + warm * light[..., None]
        a = dens * (.62 if thick < 1 else .88) * smooth(.012, .09, D[..., 1]) * (1 - .45 * smooth(.45, 1.0, D[..., 1]))
        col = col * (1 - a[..., None]) + c * a[..., None]
        cover = cover + a * (1 - cover)
    rgb = np.clip(col / np.maximum(cover, 1e-3)[..., None] / 1.35, 0, 1)
    bl = np.stack([gaussian_filter(col[..., i], (6, 6), mode=("nearest", "wrap")) for i in range(3)], -1) / np.maximum(gaussian_filter(cover, (6, 6), mode=("nearest", "wrap")), 1e-3)[..., None] / 1.35
    k = smooth(.0, .15, cover)[..., None]
    rgb = rgb * k + np.clip(bl, 0, 1) * (1 - k)
    srgb = np.where(rgb <= .0031308, rgb * 12.92, 1.055 * rgb ** (1 / 2.4) - .055)
    im = Image.fromarray((np.dstack([srgb, cover]) * 255 + .5).astype("uint8"), "RGBA")
    im.save(OUT / "RailsSky.png")
    b = Image.new("RGBA", im.size, (60, 90, 150, 255))
    b.alpha_composite(im)
    b.convert("RGB").save(TMP / "sky.jpg", quality=90)


@njit(cache=True, parallel=True)
def _view(h, img, eye, right, up, fwd, W, H, tan, sun, skyc):
    out = np.zeros((H, W, 3), np.float32)
    n, m = h.shape[0], img.shape[0]
    for i in prange(H):
        for j in range(W):
            a, b = (2 * (j + .5) / W - 1) * tan, (1 - 2 * (i + .5) / H) * tan * H / W
            d = fwd + right * a + up * b
            d = d / np.sqrt((d ** 2).sum())
            t, c = 2.0, np.array([.55, .50, .55]) * (1 - max(d[1], 0)) + np.array([.10, .16, .34]) * max(d[1], 0)
            q = max(0.0, (d * sun).sum())
            c = c + np.array([.9, .5, .2]) * q ** 24 * .5
            while t < 6000:
                x, y, z = eye[0] + d[0] * t, eye[1] + d[1] * t, eye[2] + d[2] * t
                u, v = (x - X0) / C, (z - Z0) / C
                if u < 1 or v < 1 or u > n - 3 or v > n - 3:
                    break
                e, f = int(u), int(v)
                g = (h[f, e] * (1 - u + e) + h[f, e + 1] * (u - e)) * (1 - v + f) + (h[f + 1, e] * (1 - u + e) + h[f + 1, e + 1] * (u - e)) * (v - f)
                if y < g:
                    k = img[m - 1 - int(v / (n - 1) * m), int(u / (n - 1) * m)]
                    fog = 1 - math.exp(-(t / 3200) ** 1.4)
                    c = k * (1 - fog) + c * fog
                    break
                t += max(.8, (y - g) * .35, t * .001)
            out[i, j] = c
    return out


def view():
    """Quick pictures of the land alone from a rider's eye, to judge it without Unity."""
    h = np.load(TMP / "land.npy").astype(np.float64)
    img = (np.asarray(Image.open(OUT / "RailsLand.png").convert("RGB")) / 255.0) ** 2.2
    ims = []
    for z, yaw, pitch, lift in ((110, 0, -4, 2), (870, 0, -4, 2), (30, 0, -12, 14), (300, 0, -14, 14), (300, -70, 4, 14), (900, 10, -6, 20), (900, 90, 4, 20), (1300, -35, 0, 16), (1750, 0, -2, 14), (1750, 180, 12, 14)):
        x = float(rx.centre(z))
        eye = np.array([x, float(rx.rim(x, z)) + lift, z])
        ya, pi = math.radians(yaw), math.radians(pitch)
        f = np.array([math.sin(ya) * math.cos(pi), math.sin(pi), math.cos(ya) * math.cos(pi)])
        r = np.array([math.cos(ya), 0, -math.sin(ya)])
        u = np.cross(f, r)
        ims.append(np.clip(_view(h, img, eye, r, u, f, 640, 400, 1.0, SUN, SUN), 0, 1) ** (1 / 2.2))
    Image.fromarray((np.vstack([np.hstack(ims[k:k + 2]) for k in range(0, 10, 2)]) * 255).astype("uint8")).save(TMP / "land_view.jpg", quality=88)


if __name__ == "__main__":
    w = sys.argv[1:] or ["land", "sky"]
    if "land" in w:
        land()
    if "net" in w:
        net()
    if "view" in w or "land" in w:
        view()
    if "sky" in w:
        sky()
