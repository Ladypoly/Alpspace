"""Runaway Express: four puffs of steam as a picture, 2 x 2 (Assets/Alpspace/Rails/Puff.png): r lit from the right, g lit from above, b lit from behind, a how thick."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom

ROOT = Path(__file__).resolve().parents[2]
N = 160
out = np.zeros((512, 512, 4))
for k in range(4):
    g = np.random.default_rng(40 + k)
    ax = (np.arange(N) + .5) / N * 2 - 1
    Y, X, Z = np.meshgrid(-ax, ax, ax, indexing="ij")  # rows run downwards, y is up
    d = np.zeros((N, N, N))
    balls = [(0, 0, 0, .50)]
    for _ in range(46):
        v = g.normal(size=3)
        v /= np.linalg.norm(v)
        r = g.uniform(.10, .25)
        p = v * (.80 - r) * g.uniform(.62, 1.0)
        balls.append((*p, r))
    for x, y, z, r in balls:
        d = np.maximum(d, 1 - np.sqrt((X - x) ** 2 + (Y - y) ** 2 + (Z - z) ** 2) / r)
    n = sum(zoom(g.normal(size=(q, q, q)), N / q, order=3, mode="wrap")[:N, :N, :N] * a for q, a in ((8, .10), (16, .085), (32, .06)))
    d = np.clip((d + n) * 2.6, 0, 1) * np.clip((1 - np.sqrt(X * X + Y * Y + Z * Z)) * 6, 0, 1)
    d = gaussian_filter(d, .8)
    step = 2 / N * 6.5
    through = lambda axis, flip: np.exp(-(np.flip(np.cumsum(np.flip(d, axis), axis), axis) if flip else np.cumsum(d, axis)) * step * .8)
    lights = [through(1, True), through(0, False), through(2, True)]  # from +x, from above (row 0), from behind (+z; the eye looks along +z)
    T = np.exp(-np.cumsum(d, 2) * step)
    w = d * np.concatenate([np.ones((N, N, 1)), T[:, :, :-1]], 2) * step
    a = 1 - T[:, :, -1]
    s = [np.clip((w * q).sum(2) / np.maximum(w.sum(2), 1e-4), 0, 1) for q in lights]
    s = [np.where(a > .02, q, .6) for q in s]
    s[2] = np.clip(s[2] * .30 + np.exp(-d.sum(2) * step * .30) ** 1.2, 0, 1)
    im = np.stack([zoom(q, 256 / N, order=1) for q in (*s, a)], -1)
    out[(k // 2) * 256:(k // 2) * 256 + 256, (k % 2) * 256:(k % 2) * 256 + 256] = im
Image.fromarray((np.clip(out, 0, 1) * 255).astype("uint8"), "RGBA").save(ROOT / "Assets/Alpspace/Rails/Puff.png")
a = out[..., 3:]
Image.fromarray((np.clip(np.hstack([(out[..., i:i + 1] * a + .2 * (1 - a)).repeat(3, 2) for i in range(3)]), 0, 1) * 255).astype("uint8")).save(ROOT / "output/rails/puff.jpg")
