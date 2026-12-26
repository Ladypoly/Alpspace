"""The moon's bare rock as one square that repeats: broken faces in three sizes, cracks between them. -> Assets/Alpspace/Moon/Stone.png (which way it looks in r and g, tone in b, how open it lies in a; 7 m wide in the world)
python tools/slopes/moon_drop_stone.py"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[2]
N, g = 1024, np.random.default_rng(12)
yy, xx = np.meshgrid((np.arange(N) + .5) / N, (np.arange(N) + .5) / N, indexing="ij")


def fbm(cells, octaves, gain=.5):
    out, amp, tot = np.zeros((N, N)), 1.0, 0.0
    for o in range(octaves):
        k = cells * 2 ** o
        if k > N // 2:
            break
        a = g.random((k, k))
        out += nd.zoom(np.pad(a, 3, "wrap"), N / k, order=3, grid_mode=True, mode="grid-wrap")[3 * N // k:3 * N // k + N, 3 * N // k:3 * N // k + N] * amp
        tot += amp
        amp *= gain
    return out / tot - .5


def broken(count, tilt, bend, flat=1.35):
    """Flat faces that lean each their own way; where two meet there is an edge, never a gap. Also a tone for each and how near its edge is."""
    p = g.random((count, 2))
    q = np.concatenate([p + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)])
    lean, up, own = g.normal(0, tilt, (count, 2)), g.normal(0, tilt * .30 / np.sqrt(count), count), g.random(count)
    s = np.array([1.0, flat])
    at = np.stack([(xx + bend * WX).ravel(), (yy + bend * WY).ravel()], 1)
    _, k = cKDTree(q * s).query(at * s, k=10, workers=4)
    d = at[:, None] - q[k]
    h = (lean[k % count] * d).sum(-1) + up[k % count] - np.sqrt(count) * .55 * (d * d * s).sum(-1)
    o = np.sort(h, 1)
    i = h.argmax(1)
    return o[:, -1].reshape(N, N), ((o[:, -1] - o[:, -2]) * np.sqrt(count)).reshape(N, N), own[k[np.arange(len(k)), i] % count].reshape(N, N)


WX, WY = fbm(4, 6), fbm(4, 6)
h1, e1, t1 = broken(11, .60, .16)
h2, e2, t2 = broken(60, .62, .10)
h3, e3, t3 = broken(330, .52, .06)
f, some = fbm(8, 7, .58), fbm(3, 3)
crack = 1 - np.clip(1 - e1 / .035, 0, 1) * np.clip(some * 5 + .45, 0, 1)  # only here and there a real gap
patch = np.clip(fbm(5, 3) * 4 + .55, .15, 1)  # the small breaks come in patches, the rest is worn
H = nd.gaussian_filter(h1, 2.5, mode="wrap") + .85 * nd.gaussian_filter(h2, 1.6, mode="wrap") + .42 * nd.gaussian_filter(h3, 1.0, mode="wrap") * patch + .050 * f + .016 * (crack - 1)
gy, gx = [(np.roll(H, -1, a) - np.roll(H, 1, a)) * N / 2 for a in (0, 1)]
n = np.stack([-gx, -gy, np.ones_like(H) * 1.25], -1)
n /= np.linalg.norm(n, axis=-1, keepdims=True)
tone = np.clip(.5 + .22 * (t1 - .5) + .26 * (t2 - .5) + .22 * (t3 - .5) + .75 * f, 0, 1)
deep = H - nd.gaussian_filter(H, 18, mode="wrap")
open_ = np.clip(.80 + deep * 9, .30, 1) * (.30 + .70 * crack)
out = np.stack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, tone, open_], -1)[::-1]
Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8), "RGBA").save(ROOT / "Assets/Alpspace/Moon/Stone.png")
sun = np.array([-.5, .55, .67])
pic = np.clip(n @ sun, 0, 1) * (.35 + .6 * tone) * open_
Image.fromarray((np.clip(np.tile(pic, (2, 2)), 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).resize((1024, 1024)).save(ROOT / "output/moon/stone.jpg", quality=88)
print("lean", np.degrees(np.arccos(n[..., 2])).mean().round(1), "seam", np.abs(H[0] - H[-1]).max().round(4), np.abs(H[:, 0] - H[:, -1]).max().round(4))
