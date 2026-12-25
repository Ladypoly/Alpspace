"""The storm over The Frozen Wave: a deck of cloud with one hole in it, the sun behind the hole, its rays in the wet air. Marched through real density, all round.
python tools/wave_sky.py [--small] -> output/wave/sky.npy, Assets/Alpspace/Wave/WaveSky.png (across: azimuth, up: square root of the height angle) and a look at it."""
import math, os, sys, time
from pathlib import Path
import numpy as np
os.environ.setdefault("NUMBA_CACHE_DIR", "output/slopes/cache")
from numba import njit, prange
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SMALL = "--small" in sys.argv
W, H = (1024, 256) if SMALL else (4096, 1024)
SUN = np.array([-.5505, .4204, .7206])
SUN /= np.linalg.norm(SUN)
BASE, TOP = 1150.0, 3300.0
T0 = time.time()


def smooth3(n, s, seed):
    """Noise that repeats: n cells a side, s points a side."""
    g = np.random.default_rng(seed).normal(size=(n, n, n, 3))
    g /= np.linalg.norm(g, axis=-1, keepdims=True)
    t = np.arange(s) * n / s
    i, f = t.astype(int), t % 1
    w = f * f * f * (f * (f * 6 - 15) + 10)
    out = np.zeros((s, s, s))
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                q = g[np.ix_((i + a) % n, (i + b) % n, (i + c) % n)]
                d = q[..., 0] * (f - a)[:, None, None] + q[..., 1] * (f - b)[None, :, None] + q[..., 2] * (f - c)[None, None, :]
                out += d * (w if a else 1 - w)[:, None, None] * (w if b else 1 - w)[None, :, None] * (w if c else 1 - w)[None, None, :]
    return out


def cells3(n, s, seed):
    """Distance to the nearest of n^3 loose points, repeating: 0 at a point."""
    p = np.random.default_rng(seed).random((n, n, n, 3))
    t = np.arange(s) * n / s
    X = np.stack(np.meshgrid(t, t, t, indexing="ij"), -1)
    c = X.astype(int)
    best = np.full(X.shape[:3], 9.0)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for d in (-1, 0, 1):
                k = c + [a, b, d]
                q = p[k[..., 0] % n, k[..., 1] % n, k[..., 2] % n] + k
                best = np.minimum(best, np.linalg.norm(q - X, axis=-1))
    return np.clip(best, 0, 1)


S = 96
per = smooth3(4, S, 1) + .5 * smooth3(8, S, 2) + .25 * smooth3(16, S, 3)
bil = 1 - (.6 * cells3(4, S, 4) + .28 * cells3(8, S, 5) + .12 * cells3(16, S, 6))
FORM = (.55 * (per / np.abs(per).max() * .5 + .5) + .62 * bil).astype(np.float32)
FORM = (FORM - FORM.min()) / np.ptp(FORM)
FINE = (1 - (.55 * cells3(6, S, 7) + .30 * cells3(12, S, 8) + .15 * cells3(24, S, 9))).astype(np.float32)
FINE = (FINE - FINE.min()) / np.ptp(FINE)
print("noise %.0f s" % (time.time() - T0), flush=True)


@njit(cache=True, fastmath=True)
def tri(A, x, y, z):
    n = A.shape[0]
    x, y, z = (x % 1.0) * n, (y % 1.0) * n, (z % 1.0) * n
    i, j, k = int(x) % n, int(y) % n, int(z) % n
    f, g, h = x - math.floor(x), y - math.floor(y), z - math.floor(z)
    a, b, c = (i + 1) % n, (j + 1) % n, (k + 1) % n
    p = (A[i, j, k] * (1 - h) + A[i, j, c] * h) * (1 - g) + (A[i, b, k] * (1 - h) + A[i, b, c] * h) * g
    q = (A[a, j, k] * (1 - h) + A[a, j, c] * h) * (1 - g) + (A[a, b, k] * (1 - h) + A[a, b, c] * h) * g
    return p * (1 - f) + q * f


@njit(cache=True, fastmath=True)
def hole(x, z, sx, sz):
    """1 in the middle of the break: it lies where the sun's line crosses the deck, drawn out across the view."""
    cx, cz = sx * 3900, sz * 3900  # sx, sz: the sun's level direction
    dx, dz = x - cx, z - cz
    a, b = dx * sx + dz * sz, dx * sz - dz * sx
    d = math.sqrt((a / 1650) ** 2 + (b / 900) ** 2)
    return min(1.0, max(0.0, 1.45 - d))


@njit(cache=True, fastmath=True)
def density(F, D, x, y, z, sx, sz, fine):
    h = (y - 1150.0) / 2150.0
    big = tri(F, x / 21000 + .13, .31, z / 21000 + .57)
    h += (big - .5) * .55
    if h <= 0 or h >= 1:
        return 0.0
    f = tri(F, x / 6400, y / 5200, z / 6400)
    f2 = tri(F, x / 2300 + .4, y / 1900, z / 2300 + .2)
    cov = .74 + (big - .5) * .8 - (1.5 * f2 + .42) * hole(x + 1500 * (f - .5), z + 1500 * (f2 - .5), sx, sz)
    prof = min(1.0, h / .10) * min(1.0, (1 - h) / .45)
    v = (.62 * f + .38 * f2) * (.55 + .45 * prof) - (1 - cov) * .80
    if v <= 0:
        return 0.0
    if fine:
        v -= (1 - tri(D, x / 900, y / 760, z / 900)) * .22 * (1.25 - min(1.0, v * 3))
    return max(0.0, v) * prof * 2.6


@njit(cache=True, fastmath=True)
def shade_map(F, D, S, sx, sz, n, half):
    """How much sun comes through the deck, seen from a level plane at its foot."""
    M = np.empty((n, n), np.float32)
    for i in range(n):
        for j in range(n):
            x, z = (i / (n - 1) - .5) * 2 * half, (j / (n - 1) - .5) * 2 * half
            t, od = 0.0, 0.0
            for k in range(26):
                y = 750 + k * 105.0
                od += density(F, D, x + S[0] / S[1] * (y - 750), y, z + S[2] / S[1] * (y - 750), sx, sz, False) * 105 / S[1]
            M[i, j] = math.exp(-od * .0042)
    return M


@njit(cache=True, fastmath=True)
def bil2(M, x, z, half):
    n = M.shape[0]
    u, v = (x / half * .5 + .5) * (n - 1), (z / half * .5 + .5) * (n - 1)
    if u < 0 or v < 0 or u >= n - 1 or v >= n - 1:
        return .02
    i, j = int(u), int(v)
    f, g = u - i, v - j
    return (M[i, j] * (1 - f) + M[i + 1, j] * f) * (1 - g) + (M[i, j + 1] * (1 - f) + M[i + 1, j + 1] * f) * g


@njit(parallel=True, cache=True, fastmath=True)
def march(F, D, M, S, sx, sz, W, H, half):
    out = np.zeros((H, W, 4), np.float32)
    for r in prange(H):
        for c in range(W):
            v = (r + .5) / H
            el, az = v * v * math.pi / 2, ((c + .5) / W - .5) * 2 * math.pi
            d0, d1, d2 = math.sin(az) * math.cos(el), math.sin(el), math.cos(az) * math.cos(el)
            mu = d0 * S[0] + d1 * S[1] + d2 * S[2]
            bend = lambda t: d1 * t + t * t / 2 / 1.9e6  # the deck comes down behind the horizon
            # where the ray is inside the deck
            a = 600 / max(d1, 1e-4)
            a = min(a, (math.sqrt(d1 * d1 + 2 * 600 / 1.9e6) - d1) * 1.9e6)
            b = (math.sqrt(d1 * d1 + 2 * 3900 / 1.9e6) - d1) * 1.9e6
            b = min(b, a + 26000)
            n = 150
            jit = ((r * 7919 + c * 104729) % 1000) / 1000.0
            T, R0, R1, R2 = 1.0, 0.0, 0.0, 0.0
            hg = .5 * (1 - .60 ** 2) / (1 + .60 ** 2 - 2 * .60 * mu) ** 1.5 + .10
            for k in range(n):
                q0, q1 = (k + jit) / n, 1.0 / n
                t = a + (b - a) * q0 ** 1.5
                dt = (b - a) * 1.5 * math.sqrt(max(q0, .002)) * q1
                y = bend(t)
                x, z = d0 * t, d2 * t
                rho = density(F, D, x, y, z, sx, sz, dt < 420)
                if rho <= .002:
                    continue
                od, st = 0.0, 60.0
                q = 0.0
                for l in range(6):
                    q += st
                    od += density(F, D, x + S[0] * q, y + S[1] * q, z + S[2] * q, sx, sz, l < 2) * st
                    st *= 1.7
                lit = math.exp(-od * .0062) * hg + .10 * math.exp(-od * .0011)
                up = max(0.0, min(1.0, (y - 900) / 2200))
                far = 1 - math.exp(-t / 24000)
                # sunlight gone through cloud, the grey light that seeps down from its top, and the green sea's light from below
                s0, s1, s2 = 2.0 * lit, 1.66 * lit, 1.16 * lit
                g = (.20 + 1.25 * up) * (.35 + .65 * min(1.0, 1.5 * math.exp(-rho * 900 * .0022)))
                e0, e1, e2 = .120 * g + .006 * (1 - up), .170 * g + .020 * (1 - up), .205 * g + .022 * (1 - up)
                c0, c1, c2 = s0 + e0, s1 + e1, s2 + e2
                to = max(0.0, mu) ** 3
                h0, h1, h2 = .105 + .62 * to, .150 + .44 * to, .180 + .22 * to
                c0, c1, c2 = c0 * (1 - far) + h0 * far, c1 * (1 - far) + h1 * far, c2 * (1 - far) + h2 * far
                al = 1 - math.exp(-rho * dt * .0125)
                R0, R1, R2 = R0 + T * al * c0, R1 + T * al * c1, R2 + T * al * c2
                T *= 1 - al
                if T < .01:
                    break
            # what lies behind the deck: high, pale, washed sky
            to = max(0.0, mu)
            b0, b1, b2 = .26 + .62 * to ** 6, .42 + .42 * to ** 6, .52 + .16 * to ** 6
            b0, b1, b2 = b0 + 9 * to ** 900 + .5 * to ** 90, b1 + 7.6 * to ** 900 + .36 * to ** 90, b2 + 5.6 * to ** 900 + .16 * to ** 90
            R0, R1, R2 = R0 + T * b0, R1 + T * b1, R2 + T * b2
            # rays: wet air under the deck that the sun reaches
            L = min(750 / max(d1, .012), 26000.0)
            g0, A = 0.0, 1.0
            m = 70
            for k in range(m):
                t = L * (k + jit) / m
                x, y, z = d0 * t, d1 * t, d2 * t
                s = (750 - y) / S[1]
                g0 += bil2(M, x + S[0] * s, z + S[2] * s, half) * math.exp(-t / 11000) * L / m
            ph = .5 * (1 - .45 ** 2) / (1 + .45 ** 2 - 2 * .45 * mu) ** 1.5
            g0 *= ph * 1.4e-4
            veil = 1 - math.exp(-L / 30000)
            R0, R1, R2 = R0 * (1 - veil) + .075 * veil + g0 * 1.0, R1 * (1 - veil) + .115 * veil + g0 * .80, R2 * (1 - veil) + .135 * veil + g0 * .50
            out[r, c, 0], out[r, c, 1], out[r, c, 2], out[r, c, 3] = R0, R1, R2, T
    return out


lv = np.hypot(SUN[0], SUN[2])
sx, sz = SUN[0] / lv, SUN[2] / lv
half = 14000.0
M = shade_map(FORM, FINE, SUN, sx, sz, 260 if SMALL else 700, half)
print("shade %.0f s, light through: mean %.3f" % (time.time() - T0, M.mean()), flush=True)
sky = march(FORM, FINE, M, SUN, sx, sz, W, H, half)
print("marched %.0f s" % (time.time() - T0), "range", np.percentile(sky, (1, 50, 99)).round(3), flush=True)
np.save(ROOT / "output/wave/sky.npy", sky)
np.save(ROOT / "output/wave/shade.npy", M)
exec((ROOT / "tools/wave_sky_grade.py").read_text(encoding="utf-8"))
