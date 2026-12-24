"""Broken snow: lumps of every size lying on each other, one tile is 1.4 m. Writes Crumbs.png: R how high, G lit by the evening sun (.5 is flat)."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

OUT = Path(__file__).resolve().parent.parent / "Assets/Alpspace/Village"
N, M = 512, 1.4
rng = np.random.default_rng(5)
x, y = np.meshgrid((np.arange(N) + .5) / N * M, (np.arange(N) + .5) / N * M)
h = np.zeros((N, N))
for count, big, small in ((26, .15, .09), (120, .08, .04), (700, .036, .014), (2600, .013, .006)):
    for _ in range(count):
        r, cx, cy = rng.uniform(small, big), *rng.uniform(0, M, 2)
        dx, dy = (x - cx + M / 2) % M - M / 2, (y - cy + M / 2) % M - M / 2
        a = np.arctan2(dy, dx) + rng.uniform(0, 7)
        d = np.hypot(dx, dy * rng.uniform(1, 1.5)) / (r * (1 + .16 * np.sin(3 * a) + .10 * np.sin(5 * a + 1)))
        i = int(min(max(cy / M * N, 0), N - 1)), int(min(max(cx / M * N, 0), N - 1))
        top = h[i] * .8 + r * .62
        h = np.maximum(h, np.where(d < 1, top - r * .75 * d ** 2.6, 0))
h = gaussian_filter(h, 1.1, mode="wrap")
gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * M / N)
gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * M / N)
n = np.stack([-gx, np.ones_like(h), -gy], -1)
n /= np.linalg.norm(n, axis=-1, keepdims=True)
lit = np.clip(n @ np.array([-.5505, .4204, .7206]), 0, 1)
shade = np.clip((gaussian_filter(h, 9, mode="wrap") - h) * 16, 0, 1)
lit = lit * (1 - .6 * shade)
hh = (h - np.percentile(h, 1)) / (np.percentile(h, 99.5) - np.percentile(h, 1))
g = .5 * lit / .42
Image.fromarray((np.clip(np.stack([hh, g, 1 - shade], -1), 0, 1) * 255).astype(np.uint8)[::-1]).save(OUT / "Crumbs.png")
print("lit mean", g.mean(), "height mean", hh.clip(0, 1).mean())
