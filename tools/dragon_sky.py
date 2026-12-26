"""The evening over Dragon's Rest: deep violet, a low orange sun, streaks of cloud lit from below, and real mountains (a height field, worn by water, marched ray by ray) that stand out of a sea of mist.
python tools/dragon_sky.py [--small] -> Assets/Alpspace/Dragon/DragonSky.png (across: azimuth, up: square root of the height angle) and output/dragon/sky.jpg"""
import math, os, sys, time
from pathlib import Path
import numpy as np
os.environ.setdefault("NUMBA_CACHE_DIR", "output/slopes/cache")
from numba import njit, prange
from PIL import Image
from scipy import ndimage as nd

ROOT = Path(__file__).resolve().parents[1]
SMALL = "--small" in sys.argv
W, H, SS = (2048, 512, 1) if SMALL else (4096, 1024, 2)
SUN = np.array([-.669, .208, .7135])
SUN /= np.linalg.norm(SUN)
EYE = 330.0
T0 = time.time()
lerp = lambda a, b, t: np.asarray(a) * (1 - t) + np.asarray(b) * t
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def air(d):
    """The sky without clouds and mountains. DragonSkyColour in DragonKit.hlsl says the same."""
    up = np.clip(d[..., 1], 0, 1)[..., None]
    to = np.clip(d @ SUN, 0, 1)[..., None]
    az = d[..., [0, 2]] / (np.linalg.norm(d[..., [0, 2]], axis=-1, keepdims=True) + 1e-4)
    t = np.clip((az @ (SUN[[0, 2]] / np.linalg.norm(SUN[[0, 2]]))) * .5 + .5, 0, 1)[..., None] ** 3
    low = lerp((.165, .110, .235), (.92, .345, .130), t)
    mid = lerp((.080, .048, .155), (.34, .125, .175), t)
    c = lerp(low, mid, smooth(0, .17, up))
    c = lerp(c, np.array((.013, .009, .050)), smooth(.09, .62, up))
    return c + np.array((1.0, .52, .20)) * (.42 * to ** 24 + .9 * to ** 220)


def grid_noise(n, cells, seed):
    """Gradient noise on a square, with its slopes."""
    g = np.random.default_rng(seed)
    a = g.uniform(0, 2 * np.pi, (cells + 1, cells + 1))
    a[-1], a[:, -1] = a[0], a[:, 0]
    a[-1, -1] = a[0, 0]
    gx, gy = np.cos(a), np.sin(a)
    t = np.linspace(0, cells, n, endpoint=False)
    i = t.astype(int)
    f = t - i
    X, Y = np.meshgrid(f, f, indexing="ij")
    I, J = np.meshgrid(i, i, indexing="ij")
    u, v = X ** 3 * (X * (X * 6 - 15) + 10), Y ** 3 * (Y * (Y * 6 - 15) + 10)
    k = lambda a_, b_: gx[I + a_, J + b_] * (X - a_) + gy[I + a_, J + b_] * (Y - b_)
    return ((k(0, 0) * (1 - u) + k(1, 0) * u) * (1 - v) + (k(0, 1) * (1 - u) + k(1, 1) * u) * v) * 1.5


N, HALF = (1536 if SMALL else 3072), 22000.0
xs = (np.arange(N) / N * 2 - 1) * HALF
Xg, Zg = np.meshgrid(xs, xs, indexing="ij")
rad, azi = np.hypot(Xg, Zg), np.arctan2(Xg, Zg)
hgt, amp, cells = np.zeros((N, N)), 1.0, 7
sx, sz = np.zeros((N, N)), np.zeros((N, N))
for o in range(8 if SMALL else 9):  # ridges on ridges; the steeper it is already, the less is laid on top: that leaves valleys as water cuts them
    n = grid_noise(N, cells, 40 + o)
    n = (1 - np.sqrt(n * n + .004) * 1.9) if o < 5 else n * .8
    a, b = np.gradient(n * amp, 2 * HALF / N * 3e-4)
    sx, sz = sx + a, sz + b
    k = nd.gaussian_filter(sx ** 2 + sz ** 2, N / cells * .10, mode='wrap')
    hgt += amp * n / (1 + .35 * k)
    amp, cells = amp * (.52 if o < 1 else .44), cells * 2
hgt = (hgt - np.percentile(hgt, 8)) / (np.percentile(hgt, 99.6) - np.percentile(hgt, 8))
toward = np.cos(azi - math.atan2(SUN[0], SUN[2])) * .5 + .5
high = smooth(3300, 7500, rad) * (1150 + 1750 * smooth(5500, 15000, rad)) * (1 - .36 * smooth(.90, 1.0, toward))
hgt = np.clip(hgt, -.15, 1.25) ** 1 * high * 1.62 - 520
hgt = np.where(hgt > 0, hgt, hgt * .3).astype(np.float32)
print("land %.0f s, highest %.0f m" % (time.time() - T0, hgt.max()), flush=True)


@njit(cache=True, fastmath=True)
def at(M, x, z, half):
    n = M.shape[0]
    u, v = (x / half * .5 + .5) * n, (z / half * .5 + .5) * n
    if u < 0 or v < 0 or u >= n - 1 or v >= n - 1:
        return -100.0
    i, j = int(u), int(v)
    f, g = u - i, v - j
    return (M[i, j] * (1 - f) + M[i + 1, j] * f) * (1 - g) + (M[i, j + 1] * (1 - f) + M[i + 1, j + 1] * f) * g


@njit(parallel=True, cache=True, fastmath=True)
def march(M, el, az, half, eye):
    out = np.zeros((len(el), len(az), 3), np.float32)  # distance, x, z
    for r in prange(len(el)):
        se, ce = math.sin(el[r]), math.cos(el[r])
        for c in range(len(az)):
            dx, dz = math.sin(az[c]) * ce, math.cos(az[c]) * ce
            t, last = 2200.0, 2200.0
            hit = 0.0
            while t < half * .985:
                y = eye + se * t
                h = at(M, dx * t, dz * t, half)
                if h > y:
                    a, b = last, t
                    for _ in range(10):
                        m = (a + b) / 2
                        if at(M, dx * m, dz * m, half) > eye + se * m:
                            b = m
                        else:
                            a = m
                    hit = b
                    break
                last = t
                t += max(5.0, min(90.0, (y - h) * .32)) + t * .0004
            out[r, c, 0], out[r, c, 1], out[r, c, 2] = hit, dx * hit, dz * hit
    return out


@njit(parallel=True, cache=True, fastmath=True)
def shade(M, S, half):
    n = M.shape[0]
    out = np.ones((n, n), np.float32)
    cell = 2 * half / n
    for i in prange(n):
        for j in range(n):
            x, z, y, t, v = (i / n * 2 - 1) * half, (j / n * 2 - 1) * half, M[i, j], cell * 1.5, 1.0
            while t < 7000:
                d = (y + S[1] * t) - at(M, x + S[0] * t, z + S[2] * t, half)
                v = min(v, .5 + d / (.03 * t + 6))
                if v <= 0:
                    v = 0.0
                    break
                t += max(cell, .035 * t)
            out[i, j] = min(max(v, 0.0), 1.0)
    return out


gx, gz = np.gradient(hgt, 2 * HALF / N)
nr = np.stack([-gx, np.ones_like(gx), -gz], -1)
nr /= np.linalg.norm(nr, axis=-1, keepdims=True)
shadow = shade(hgt, SUN, HALF)
ao = 1 - np.clip((nd.gaussian_filter(hgt, 9) - hgt) / 190, 0, .65)
fine = nd.gaussian_filter(np.random.default_rng(3).normal(size=(N, N)), 1.1) * 3
lee = np.clip((nd.gaussian_filter(hgt, 5) - hgt) / 30, -1, 1) * .16 + np.clip((nd.gaussian_filter(hgt, 1.6) - hgt) / 8, -1, 1) * .10  # snow lies in the hollows, the ribs stand bare
snow = smooth(.52, .70, nr[..., 1] + lee + .025 * fine)
alb = lerp(np.array((.060, .050, .066)), np.array((.86, .86, .92)), snow[..., None])
ndl = np.clip(nr @ SUN, 0, 1) * shadow
col = alb * (np.array((1.75, .74, .34)) * ndl[..., None] + (np.array((.105, .080, .205)) * (.50 + .50 * nr[..., 1:2]) + np.array((.0, .035, .028)) * np.clip(nr[..., 1:2], 0, 1)) * ao[..., None] * 1.35)
print("shaded %.0f s" % (time.time() - T0), flush=True)

v = (np.arange(H * SS) + .5) / (H * SS)
el, az = v * v * math.pi / 2, ((np.arange(W * SS) + .5) / (W * SS) - .5) * 2 * math.pi
rows = int(np.searchsorted(el, math.radians(17)))
hit = march(hgt, el[:rows], az, HALF, EYE)
print("marched %.0f s" % (time.time() - T0), flush=True)
E_, A_ = np.meshgrid(el, az, indexing="ij")
out = np.zeros((H, W, 3))
g = np.random.default_rng(8)
FB = [grid_noise(1024, c, 70 + k) for k, c in enumerate((4, 8, 16, 32, 64, 128))]


def tile(k, x, y):
    return nd.map_coordinates(FB[k], [np.mod(x, 1) * 1023, np.mod(y, 1) * 1023], order=1, mode="wrap")


band = 128 * SS
for r0 in range(0, H * SS, band):
    e, a = E_[r0:r0 + band], A_[r0:r0 + band]
    d = np.stack([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)], -1)
    c = air(d)
    # clouds: a high deck in long streaks across the way to the sun, lit from below by the last light
    k = 1 / (d[..., 1] + .055)
    px, pz = d[..., 0] * k, d[..., 2] * k
    sa = math.atan2(SUN[0], SUN[2])
    u, w = px * math.cos(sa) - pz * math.sin(sa), px * math.sin(sa) + pz * math.cos(sa)
    wx, wy = tile(0, u * .021, w * .035 + .3), tile(1, u * .021 + .5, w * .035)
    f = sum(tile(k_, u * .017 + .05 * wx + .1 * k_, w * .052 + .06 * wy + .2 * k_) * .56 ** k_ for k_ in range(6))
    f2 = sum(tile(k_, u * .017 + .05 * wx + .1 * k_ + .004, w * .052 + .06 * wy + .2 * k_ + .016) * .56 ** k_ for k_ in range(4))
    big = tile(0, u * .006 + .3, w * .010 + .1)
    dens = smooth(-.02, .62, f + .55 * big - .04) * smooth(.015, .10, d[..., 1]) * (1 - .72 * smooth(.35, .85, d[..., 1]))
    to = np.clip(d @ SUN, 0, 1)
    t = np.clip((np.cos(a - sa)) * .5 + .5, 0, 1)
    rim = np.clip(.5 + (f - f2) * 1.9, 0, 1)
    warm = lerp((.21, .105, .21), (1.35, .50, .17), (t ** 4)[..., None]) * (1 - .55 * smooth(.12, .6, d[..., 1]))[..., None]
    cool = lerp((.055, .036, .105), (.20, .075, .115), (t ** 3)[..., None])
    cl = lerp(cool, warm, (rim * (.35 + .65 * (1 - dens * .5)))[..., None]) + np.array((1.2, .62, .26)) * (to ** 40 * .6 * (1 - dens * .6))[..., None]
    c = lerp(c, cl, (dens * .86)[..., None])
    c += np.array((3.2, 1.75, .70)) * smooth(.99925, .99965, d @ SUN)[..., None] * (1 - dens * .75)[..., None]  # the sun itself
    if r0 < rows:
        q = hit[r0:min(r0 + band, rows)]
        m = q[..., 0] > 0
        ij = [(q[..., 1] / HALF * .5 + .5) * N, (q[..., 2] / HALF * .5 + .5) * N]
        land = np.stack([nd.map_coordinates(col[..., i], ij, order=1, mode="nearest") for i in range(3)], -1)
        y = nd.map_coordinates(hgt, ij, order=1, mode="nearest")
        dd = d[:len(q)].copy()
        dd[..., 1] = np.abs(dd[..., 1]) * .3 + .012
        dd /= np.linalg.norm(dd, axis=-1, keepdims=True)
        hz = air(dd) * np.array((.92, .94, 1.0))
        far = 1 - np.exp(-(q[..., 0] / 23000) ** 1.25)
        low_ = np.exp(-np.clip(y, 0, None) / 210) * .92
        fog = 1 - (1 - far) * (1 - low_)
        land = lerp(land, hz, fog[..., None])
        c[:len(q)] = np.where(m[..., None], land, c[:len(q)])
        below = ~m & (e[:len(q)] < math.radians(.6))
        c[:len(q)] = np.where(below[..., None], lerp(hz, c[:len(q)], smooth(.0, math.radians(.6), e[:len(q)])[..., None]), c[:len(q)])
    out[r0 // SS:(r0 + band) // SS] = c.reshape(-1, SS, W, SS, 3).mean((1, 3))
# a few first stars, away from the sun
im = out[::-1]
for _ in range(900):
    y_, x_ = g.uniform(.0, .52), g.uniform(0, 1)
    r_, c_ = int(y_ * H), int(x_ * W)
    a = (x_ - .5) * 2 * math.pi
    dim = 1 - (math.cos(a - math.atan2(SUN[0], SUN[2])) * .5 + .5) * .85
    s = g.exponential(.16) * dim * (1 - y_ / .6)
    im[r_, c_] += s
    if s > .25:
        im[r_, (c_ + 1) % W] += s * .4
im = np.clip(im, 0, None)
im = np.where(im > .62, .62 + .38 * (1 - np.exp(-(im - .62) / .52)), im)  # bright light bends over softly
s = np.where(im <= .0031308, im * 12.92, 1.055 * im ** (1 / 2.4) - .055)
s = np.clip(s * 255 + g.uniform(-.5, .5, s.shape) + .5, 0, 255).astype(np.uint8)
Image.fromarray(s).save(ROOT / "Assets/Alpspace/Dragon/DragonSky.png")
p = Image.fromarray(s)
w2 = 1800
p.resize((w2, int(H * w2 / W)), Image.LANCZOS).save(ROOT / "output/dragon/sky.jpg", quality=90)
# as an eye would see it, ahead and behind
V = []
for yaw in (-35, 60, 170):
    fw, fh, fov = 900, 560, 80
    X_, Y_ = np.meshgrid((np.arange(fw) + .5) / fw * 2 - 1, 1 - (np.arange(fh) + .5) / fh * 2)
    k = math.tan(math.radians(fov / 2))
    d = np.stack([X_ * k * fw / fh, Y_ * k, np.ones_like(X_)], -1)
    pt = math.radians(-14)
    d = np.stack([d[..., 0], d[..., 1] * math.cos(pt) - d[..., 2] * math.sin(pt), d[..., 1] * math.sin(pt) + d[..., 2] * math.cos(pt)], -1)
    y_ = math.radians(yaw)
    d = np.stack([d[..., 0] * math.cos(y_) + d[..., 2] * math.sin(y_), d[..., 1], d[..., 2] * math.cos(y_) - d[..., 0] * math.sin(y_)], -1)
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    cc = (np.arctan2(d[..., 0], d[..., 2]) / 2 / math.pi + .5) * W
    rr = H - 1 - np.sqrt(np.clip(np.arcsin(d[..., 1]) / (math.pi / 2), 0, 1)) * H
    V.append(np.stack([nd.map_coordinates(s[..., i].astype(float), [np.clip(rr, 0, H - 1), cc], order=1, mode="nearest") for i in range(3)], -1))
Image.fromarray(np.concatenate(V, 1).astype(np.uint8)).save(ROOT / "output/dragon/sky_eye.jpg", quality=90)
print("done %.0f s" % (time.time() - T0))
