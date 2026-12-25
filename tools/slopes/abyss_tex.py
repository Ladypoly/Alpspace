"""The two pictures of Black Abyss's ice, both without a seam. AbyssCups: the skin (r g which way it faces, b how high, a frost and scratches). AbyssDeep: what lies inside (r cracks seen as sheets of white, g strings of
bubbles, b layers of old snow and ash, a clouds). python tools/slopes/abyss_tex.py"""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

OUT = Path(__file__).resolve().parents[2] / "Assets/Alpspace/Abyss"
N = 1024
rng = np.random.default_rng(3)
y, x = np.mgrid[0:N, 0:N] / N
blur = lambda a, s: gaussian_filter(a, s, mode="wrap")
norm = lambda a: (a - a.min()) / (np.ptp(a) + 1e-9)


def noise(cells, octaves=4, seed=0, ax=1.0, fall=.5):
    """Tiling smooth noise by filtering white noise; ax stretches it across."""
    out, g = np.zeros((N, N)), np.random.default_rng(seed)
    for o in range(octaves):
        s = N / (cells * 2 ** o) / 3.2
        q = gaussian_filter(g.normal(size=(N, N)), (s, s * ax), mode="wrap")
        out += q / q.std() * fall ** o
    return out / out.std()


def cells(n, seed, warp=0.0, aspect=1.0, jitter=.8):
    """First and second nearest distance of scattered points on a torus, in cell widths."""
    g = np.random.default_rng(seed)
    ny = max(1, int(n * aspect))
    i, j = np.meshgrid(np.arange(n), np.arange(ny))
    p = np.stack([(i.ravel() + .5 + jitter * (g.random(n * ny) - .5)) / n, (j.ravel() + .5 + jitter * (g.random(n * ny) - .5)) / ny], 1)
    q = np.concatenate([p + [a, b] for a in (-1, 0, 1) for b in (-1, 0, 1)])
    at = np.stack([x + warp * noise(5, 3, seed + 50) / n, y + warp * noise(5, 3, seed + 51) / n], -1).reshape(-1, 2)
    d, k = cKDTree(q * [n, ny]).query(at * [n, ny], k=2)
    return d[:, 0].reshape(N, N), d[:, 1].reshape(N, N), k[:, 0].reshape(N, N) % len(p)


# ---- the skin: cups in three sizes
def cup(n, seed, warp, aspect):
    a, b, _ = cells(n, seed, warp, aspect)
    e = np.clip(b - a, 0, 1)
    return 1 - np.clip(e / .9, 0, 1) ** .75  # 1 on the sharp rims, 0 in the hollows


h = cup(7, 1, .35, 1.4) * 1.0 + cup(17, 2, .3, 1.35) * .42 + noise(40, 3, 5, 1.0) * .018 + noise(6, 3, 6) * .07
h = blur(h, 1.6)
gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * N / 2, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * N / 2
k = .055
n3 = np.stack([-gx * k, -gy * k, np.ones_like(h)], -1)
n3 /= np.linalg.norm(n3, axis=-1, keepdims=True)
scratch = norm(np.clip(noise(26, 4, 8, 3.0) - .6, 0, 3))
frost = np.clip(norm(h) ** 2 * .75 + scratch * .4 + .10 * noise(60, 2, 9), 0, 1)
Image.fromarray((np.dstack([n3[..., 0] * .5 + .5, n3[..., 1] * .5 + .5, norm(h), frost]).clip(0, 1) * 255 + .5).astype(np.uint8)[::-1]).save(OUT / "AbyssCups.png")

# ---- inside: sheets of white where the ice once split, thin and bright on one side, fading on the other
split = np.zeros((N, N))
for n, s, thin, amp in ((3, 21, .035, 1.0), (6, 22, .025, .7), (12, 23, .02, .35)):
    a, b, own = cells(n, s, .42, 1.0, .95)
    e = b - a
    side = np.random.default_rng(s).random(own.max() + 1)[own]
    split = np.maximum(split, amp * (np.exp(-e / thin) + .45 * np.exp(-e / (thin * 7)) * (side > .45)) * (.35 + .65 * (side > .3)))
split *= np.clip(.7 + .5 * noise(4, 3, 24), 0, 1.4)
bub = np.zeros((N, N))
g = np.random.default_rng(31)
for _ in range(150):  # strings of bubbles that rose while the water froze
    cx_, cy_, n = g.random() * N, g.random() * N, g.integers(5, 26)
    r, dx = g.uniform(1.2, 4.2), g.normal(0, 1.4)
    for i in range(n):
        px, py, rr = cx_ + dx * i + g.normal(0, 2.0), cy_ + i * r * 3.1 + g.normal(0, 1.5), r * g.uniform(.45, 1.1)
        w = int(rr) + 3
        X_, Y_ = np.meshgrid(np.arange(-w, w + 1), np.arange(-w, w + 1))
        d = np.hypot(X_ - (px % 1), Y_ - (py % 1))
        ring = np.clip(1.2 - np.abs(d - rr * .78) / 1.0, 0, 1) * .9 + np.clip(rr - d, 0, 1) * .35
        ii, jj = (int(py) + Y_) % N, (int(px) + X_) % N
        bub[ii, jj] = np.maximum(bub[ii, jj], ring * g.uniform(.5, 1))
bub = np.maximum(bub, np.clip(noise(110, 1, 33) - 2.4, 0, 1) * .8)
prof = gaussian_filter(np.random.default_rng(41).normal(size=N), 5, mode="wrap") * 2.4 + gaussian_filter(np.random.default_rng(42).normal(size=N), 22, mode="wrap") * 5
wob = (y + .012 * noise(3, 3, 43, 2.0)) % 1
band = np.interp(wob.ravel(), np.arange(N) / N, prof, period=1).reshape(N, N)
band = norm(np.clip(band / band.std(), -2.2, 2.6) + .16 * noise(30, 3, 44, 5.0))
cloud = norm(np.clip(noise(4, 5, 45), -2.4, 2.4))
Image.fromarray((np.dstack([split, bub, band, cloud]).clip(0, 1) * 255 + .5).astype(np.uint8)[::-1]).save(OUT / "AbyssDeep.png")
P = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((512, 512))
s = Image.new("L", (2048, 1024))
for i, a in enumerate((n3[..., 0] * .5 + .5, norm(h), frost, n3[..., 1] * .5 + .5, split, bub, band, cloud)):
    s.paste(P(a), (i % 4 * 512, i // 4 * 512))
s.save(OUT.parents[2] / "output/abyss/tex.jpg")
print("pictures made")
