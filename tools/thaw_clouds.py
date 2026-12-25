"""First Thaw: paints the clouds. Heaped fair-weather clouds are marched through with light from the spring sun and laid out as a ring round the eye:
across the compass, up the square root of the height above the horizon. python tools/thaw_clouds.py"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent / "slopes"))
from first_thaw import OUT, ROOT, SUN
from numba import njit, prange

W, H = 2048, 512


@njit(cache=True)
def h3(i, j, k):
    n = (i * 374761393 + j * 668265263 + k * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


@njit(cache=True)
def vn(x, y, z):
    i, j, k = math.floor(x), math.floor(y), math.floor(z)
    a, b, c = x - i, y - j, z - k
    a, b, c = a * a * (3 - 2 * a), b * b * (3 - 2 * b), c * c * (3 - 2 * c)
    i, j, k = int(i), int(j), int(k)
    r = 0.0
    for p in range(2):
        for q in range(2):
            for s in range(2):
                r += h3(i + p, j + q, k + s) * (a if p else 1 - a) * (b if q else 1 - b) * (c if s else 1 - c)
    return r


@njit(cache=True)
def dens(x, y, z):
    """x, z along the ground, y up; metres"""
    lo, hi = 1500.0, 2900.0
    if y < lo or y > hi:
        return 0.0
    t = (y - lo) / (hi - lo)
    big = vn(x / 3100 + 9.2, .5, z / 3100 + 3.7) * .62 + vn(x / 1300, 7.5, z / 1300) * .38
    base = (big - .55) * 4.6  # where a cloud stands, and how tall it may grow
    if base <= 0:
        return 0.0
    base = min(base, 1.0)
    shape = base - t * 1.15 - max(0.0, .06 - t) * 9
    f, g, r = 1 / 520.0, .5, 0.0
    for _ in range(7):
        r += g * abs(vn(x * f, y * f * 1.15, z * f) * 2 - 1)
        f *= 2.13
        g *= .57
    d = shape + .16 - r * (.62 + .45 * t)
    return max(0.0, d) * 3.0


@njit(cache=True, parallel=True)
def paint(sun):
    out = np.zeros((H, W, 4))
    for i in prange(H):
        el = ((i + .5) / H) ** 2 * math.pi / 2
        sy, cy = math.sin(el), math.cos(el)
        for j in range(W):
            az = ((j + .5) / W - .5) * 2 * math.pi
            dx, dz = math.sin(az) * cy, math.cos(az) * cy
            t0, t1 = 1500 / max(sy, .03), min(2900 / max(sy, .03), 52000.0)
            if t0 > 50000:
                continue
            n = 150
            step = (t1 - t0) / n
            T, L, R = 1.0, 0.0, 0.0
            off = h3(i, j, 5)
            for k in range(n):
                t = t0 + (k + off) * step
                x, y, z = dx * t, sy * t, dz * t
                d = dens(x, y, z)
                if d <= 0:
                    continue
                far = 0.0
                for q in range(1, 7):
                    s = 45.0 * q * q * .55
                    far += dens(x + sun[0] * s, y + sun[1] * s, z + sun[2] * s) * 45 * (q * 1.1 - .5)
                a = 1 - math.exp(-d * min(step, 160.0) * .016)
                shine = math.exp(-far * .0075) * .75 + math.exp(-far * .0016) * .25
                light = .30 * (.45 + .55 * min(1.0, (y - 1500) / 900)) + .80 * shine * (1 - .35 * math.exp(-d * 6))
                L += T * a * light
                R += T * a * math.exp(-far * .02) * math.exp(-(1 - T) * 3)
                T *= 1 - a
                if T < .01:
                    break
            hazy = math.exp(-t0 / 26000)
            a = 1 - T
            if a > 1e-4:
                out[i, j, 0], out[i, j, 1], out[i, j, 2] = L / a, a * hazy, R / a
    return out


if __name__ == "__main__":
    a = paint(np.array(SUN, float))
    from scipy.ndimage import gaussian_filter
    m = a[..., 1] > .02
    for k in (0, 2):  # colour runs on under the clear parts
        q = gaussian_filter(np.where(m, a[..., k], 0), 6, mode=("nearest", "wrap")) / np.maximum(gaussian_filter(m * 1.0, 6, mode=("nearest", "wrap")), 1e-3)
        a[..., k] = np.where(m, a[..., k], q)
    b = (np.clip(a[..., :3], 0, 1) * 255).astype(np.uint8)
    Image.fromarray(b[::-1]).save(ROOT / "Assets/Alpspace/Thaw/ThawClouds.png")
    e = np.linspace(1, 0, H)[:, None, None] ** 2
    sky = np.array([.62, .78, .94]) * (1 - e) + np.array([.22, .47, .84]) * e
    c = np.array([.42, .53, .70]) + (np.array([1, .985, .955]) - np.array([.42, .53, .70])) * np.clip(a[::-1, :, :1], 0, 1)
    al = np.clip(a[::-1, :, 1:2], 0, 1)
    Image.fromarray((np.clip(sky * (1 - al) + c * al, 0, 1) * 255).astype(np.uint8)).save(OUT / "clouds.jpg", quality=90)
    print("cover", al.mean())
