"""Paints the grain of Ember Bowl's basalt: Assets/Alpspace/Ember/Basalt.png, 1024 px, repeats. r tone, g hollows, ba which way the grain faces."""
from pathlib import Path

import numpy as np
from PIL import Image

N = 1024
OUT = Path(__file__).resolve().parent.parent / "Assets/Alpspace/Ember/Basalt.png"
rng = np.random.default_rng(8)
y, x = np.mgrid[0:N, 0:N] / N


def value(fx, fy, seed):
    """Smooth noise that repeats: fx by fy cells."""
    g = np.random.default_rng(seed).uniform(-1, 1, (fy, fx))
    u, v = x * fx, y * fy
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    a, b = u - i, v - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    G = lambda p, q: g[q % fy, p % fx]
    return (G(i, j) * (1 - a) + G(i + 1, j) * a) * (1 - b) + (G(i, j + 1) * (1 - a) + G(i + 1, j + 1) * a) * b


def cells(n, seed, squash=1.0):
    """Distance to the nearest border between scattered points, repeating: cracks."""
    r = np.random.default_rng(seed)
    p = r.uniform(0, 1, (n, 2))
    p = np.concatenate([p + [a, b] for a in (-1, 0, 1) for b in (-1, 0, 1)])
    wx, wy = x + .012 * value(9, 9, seed + 1), y + .012 * value(9, 9, seed + 2)
    d1, d2 = np.full((N, N), 9.0), np.full((N, N), 9.0)
    for a, b in p:
        if -.3 < a < 1.3 and -.3 < b < 1.3:
            d = np.hypot(wx - a, (wy - b) * squash)
            d2 = np.where(d < d1, d1, np.minimum(d2, d))
            d1 = np.minimum(d1, d)
    return d2 - d1


rough = sum(value(4 * 2 ** k, 3 * 2 ** k, 20 + k) * .5 ** k for k in range(7))
stria = value(3, 46, 40) * .5 + value(7, 90, 41) * .35  # bands across a column, as the melt cooled in steps
crack = np.clip(cells(46, 3, .55) / .010, 0, 1)
fine = np.clip(cells(300, 6, .8) / .006, 0, 1)
pits = np.clip((value(150, 150, 50) + .5 * value(300, 300, 51) - .55) * 3, 0, 1)
h = rough * .9 + stria * .55 + crack * 1.1 + fine * .28 - pits * .5
gy, gx = np.roll(h, -1, 0) - np.roll(h, 1, 0), np.roll(h, -1, 1) - np.roll(h, 1, 1)
nx, ny = -gx * 1.5, gy * 1.5  # rows run down, heights run up
s = np.sqrt(1 + nx ** 2 + ny ** 2)
tone = np.clip(.45 + .28 * rough + .18 * stria + .12 * value(5, 5, 60), 0, 1)
hollow = np.clip(.25 + .55 * crack + .20 * fine - .25 * pits + .12 * rough, 0, 1)
rgba = np.stack([tone, hollow, nx / s * .5 + .5, ny / s * .5 + .5], -1)
Image.fromarray((rgba * 255 + .5).astype(np.uint8), "RGBA").save(OUT)
print("basalt grain", rgba.reshape(-1, 4).mean(0).round(2), rgba.reshape(-1, 4).std(0).round(2))
