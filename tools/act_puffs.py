"""Clouds with real light in them: three puffs, each lit from the right (r), from above (g) and from the left (b), a how thick; the fourth is a soft round light. The shader mixes the three by where the sun stands. -> Assets/Alpspace/Shaders/ActPuffs.png"""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
S, OUT = 160, 512
def fbm(seed, n=S):
    r = np.random.default_rng(seed); o = np.zeros((n,) * 3)
    for k, a in ((5, 1.), (10, .6), (20, .38), (40, .24), (80, .13)): o += a * zoom(r.standard_normal((k + 3,) * 3), (n + 3 * n // k) / (k + 3), order=2)[:n, :n, :n]
    return o / o.std()
g = np.linspace(-1, 1, S); Z, Y, X = np.meshgrid(g, g, g, indexing='ij'); big = np.zeros((OUT, OUT, 4)); h = OUT // 2
for c in range(3):
    r = np.random.default_rng(40 + c); body = np.full((S,) * 3, -9.)
    for k in range(13): # a heap of billows
        q = r.normal(0, .27, 3) * (1 if k else 0); rad = r.uniform(.24, .42) if k else .48; body = np.maximum(body, 1 - np.sqrt((X - q[0]) ** 2 + (Y - q[1]) ** 2 + (Z - q[2]) ** 2) / rad)
    d = np.clip(body * 1.5 + fbm(c) * .24, 0, 1) * np.clip((1 - np.sqrt(X * X + Y * Y + Z * Z)) * 5, 0, 1); step = 2 / S; k = 7.5
    def T(a, ax, back): a = np.flip(a, ax) if back else a; a = np.exp(-k * .72 * step * np.cumsum(a, ax)); return np.flip(a, ax) if back else a
    right, top, left = T(d, 2, True), T(d, 1, True), T(d, 2, False); w = np.exp(-k * step * np.cumsum(d, 0)) * (1 - np.exp(-k * step * d)); A = w.sum(0) + 1e-5; ch = [(w * (.10 + .90 * l)).sum(0) / A for l in (right, top, left)]
    im = np.dstack(ch + [np.clip(A * 1.03, 0, 1)])[::-1]; im = np.dstack([zoom(im[..., q], h / S, order=3) for q in range(4)]); cx, cy = c % 2, c // 2; big[OUT - (cy + 1) * h:OUT - cy * h, cx * h:(cx + 1) * h] = np.clip(im, 0, 1)
y, x = np.mgrid[0:h, 0:h] / (h / 2) - 1 + 1 / h; q = np.clip(1 - np.sqrt(x * x + y * y) / .97, 0, 1); big[OUT - 2 * h:OUT - h, h:2 * h] = np.dstack([np.ones((h, h))] * 3 + [np.clip(.55 * q ** 2.2 + .6 * q ** 7, 0, 1)])
a = big[..., 3:]; soft = np.dstack([gaussian_filter(big[..., q] * a[..., 0], 6) / (gaussian_filter(a[..., 0], 6) + 1e-3) for q in range(3)]); big[..., :3] = np.where(a > .03, big[..., :3], soft)
Image.fromarray((np.clip(big, 0, 1) * 255).astype('uint8')).save('Assets/Alpspace/Shaders/ActPuffs.png')
v = (big[..., 1:2] * .7 + big[..., 2:3] * .4) * np.array([1, .95, .9]) * a + (1 - a) * np.array([.25, .4, .7]); Image.fromarray((np.clip(v, 0, 1) * 255).astype('uint8')).save('output/acts/puffs.jpg')
