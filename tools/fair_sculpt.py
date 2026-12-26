"""Sculpts the big soft forms of Midnight Fair as distance fields: the laughing yeti whose mouth is the way into the ghost train. -> output/fair/yeti.npz (points, triangles, colour, own light). Metres, face to -z, mouth floor at the origin. python tools/fair_sculpt.py"""
import math
from pathlib import Path
import numpy as np
from scipy.ndimage import zoom, gaussian_filter, map_coordinates
from skimage.measure import marching_cubes
ROOT = Path(__file__).resolve().parents[1]; H = .17
lo, hi = np.array([-22., -5., -10.]), np.array([22., 27., 13.]); n = ((hi - lo) / H).astype(int); X, Y, Z = np.meshgrid(*[lo[i] + H * np.arange(n[i], dtype=np.float32) for i in range(3)], indexing='ij')
def ell(c, r, rz=0., rx=0.):
    x, y, z = X - c[0], Y - c[1], Z - c[2]
    if rz: a = math.radians(rz); x, y = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
    if rx: a = math.radians(rx); y, z = y * math.cos(a) + z * math.sin(a), -y * math.sin(a) + z * math.cos(a)
    k = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2); return (k - 1) * min(r) * np.clip(k, .5, 1.5) ** 0
def cap(a, b, ra, rb): a, b = np.array(a, float), np.array(b, float); d = b - a; t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1] + (Z - a[2]) * d[2]) / (d @ d), 0, 1); return np.sqrt((X - a[0] - d[0] * t) ** 2 + (Y - a[1] - d[1] * t) ** 2 + (Z - a[2] - d[2] * t) ** 2) - (ra + (rb - ra) * t)
def su(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def ss(a, b, k): return -su(-a, b, k)  # a without b
def noise(s, seed, stretch=(1, 1, 1)): r = np.random.default_rng(seed); g = r.random([int((hi[i] - lo[i]) / (s * stretch[i])) + 4 for i in range(3)]).astype(np.float32); return zoom(g, [n[i] / (g.shape[i] - 3) for i in range(3)], order=2)[:n[0], :n[1], :n[2]] - .5
# --- fur: head, ruff, forearms
fur = ell((0, 9.5, 5.0), (12.6, 12.6, 7.6)); fur = su(fur, ell((0, 17.6, 4.8), (8.6, 6.2, 6.0)), 3.0); fur = su(fur, ell((0, 3.0, 6.0), (15.0, 7.0, 6.2)), 3.0)
for s in (-1, 1): fur = su(fur, ell((s * 11.8, 14.8, 4.6), (2.9, 3.6, 1.7), s * -28), 1.2); fur = su(fur, cap((s * 14.0, 2.5, 5.0), (s * 13.8, 2.6, -2.6), 3.3, 2.7), 2.0); fur = su(fur, ell((s * 4.6, 19.3, -.7), (3.3, 1.0, 1.4), s * -9), .8)
for k, (x, y, w) in enumerate(((-2.4, 23.0, 1.1), (0, 24.6, 1.4), (2.2, 23.3, 1.1), (-4.6, 21.8, 1.0), (4.6, 21.9, 1.0))): fur = su(fur, cap((x * .7, 21.0, 3.4), (x * 1.25, y, 1.8), 1.3, .30), .9)
# locks: ridges that run outwards and down, sharper at their tips
A = np.arctan2(X, Y - 8.5); R = np.hypot(X, Y - 8.5); w1, w2 = noise(3.2, 3), noise(1.6, 4); q = A * 7.0 + w1 * 2.6 + .16 * R; lock = np.abs(((q / math.pi) % 1) - .5) * 2; row = ((R * .42 + w2 * 1.5 + .4 * np.sin(q * .5)) % 1); fur = fur - (.80 * (1 - lock ** 2) * (.45 + .55 * row) + .10 * w2)
# --- face: smooth, blue grey
lip = lambda x: 7.7 + 2.3 * (x / 7.4) ** 2
skin = ell((0, 11.6, .6), (8.7, 7.4, 4.2)); skin = su(skin, ell((0, 7.0, .4), (9.2, 5.0, 4.0)), 2.2)
for s in (-1, 1): skin = su(skin, ell((s * 6.5, 12.0, -2.3), (2.7, 2.1, 2.0)), 1.4); skin = su(skin, ell((s * 3.6, 17.3, -1.4), (3.1, 1.2, 1.4), s * 12), 1.1)
skin = su(skin, ell((0, 12.7, -3.4), (2.5, 1.55, 1.7)), .9); skin = su(skin, np.maximum(np.abs(Y - lip(X) - .75) - .55, np.abs(X) - 7.0) * .8 + np.abs(Z + 2.6) * .55 - .55, .9)  # nose, upper lip
for s in (-1, 1): skin = ss(skin, ell((s * 1.1, 12.2, -4.9), (.55, .42, .8)), .25); skin = ss(skin, ell((s * 3.5, 15.1, -3.7), (2.05, 1.95, 1.5)), .3)
skin = su(skin, ell((0, .2, -1.6), (8.4, 2.0, 2.6)), 1.4)  # lower lip lies on the snow
# mouth: a wide laughing arch, right through
wide = 6.0 + 1.5 * np.clip(Y / 8.5, 0, 1) ** 1.2; mouth = np.maximum(ss(np.abs(X) - wide, -(Y - lip(X)), .01) * 0 + np.maximum(np.abs(X) - wide, Y - lip(X)), -(Y + .35)) * .9; mouth = np.where((np.abs(X) > wide - 1.2) & (Y > lip(X) - 1.2), np.hypot(np.maximum(np.abs(X) - wide + 1.2, 0), np.maximum(Y - lip(X) + 1.2, 0)) - 1.2, mouth)
fur, skin = ss(fur, mouth, .5), ss(skin, mouth, .7)
gum = np.maximum(ell((0, 9.0, -.6), (6.6, 1.0, 1.5)), -mouth - .55) if False else np.full_like(X, 9)
teeth = np.full_like(X, 9.)
for k, (x, w, l) in enumerate(((-5.3, .95, 1.5), (-3.5, 1.05, 1.7), (-1.5, 1.2, 2.0), (1.15, 1.2, 2.0), (3.2, 1.05, 1.3), (5.2, .95, 1.6))): t0 = lip(x) + .25; teeth = np.minimum(teeth, ell((x, t0 - l * .30, -1.3), (w * .80, l * .72, .72), -x * 3.0))
for x in (-5.6, 5.6): teeth = np.minimum(teeth, ell((x, .9, -2.0), (.85, 1.55, .8), x * 1.4))
eyes = np.full_like(X, 9.); pup = np.full_like(X, 9.)
for s in (-1, 1): eyes = np.minimum(eyes, ell((s * 3.5, 15.05, -2.55), (1.82, 1.75, 1.35))); pup = np.minimum(pup, ell((s * 3.1, 15.5, -3.72), (.78, .95, .44)))
lid = np.full_like(X, 9.)
for s in (-1, 1): e = ell((s * 3.5, 15.05, -2.55), (2.04, 1.98, 1.58)); lid = np.minimum(lid, np.maximum(e, np.minimum(-(Y - 16.6 + .10 * (X - s * 3.5) ** 2), Y - 14.7 + .16 * (X - s * 3.5) ** 2)))  # laughing: lids half down, cheeks push up
paw = np.full_like(X, 9.)
for s in (-1, 1):
    paw = su(paw, ell((s * 13.2, 1.4, -5.2), (3.0, 1.7, 2.6)), .8)
    for k in range(4): x = s * (10.9 + k * 1.55); paw = su(paw, cap((x, 1.4, -6.4), (x - s * .1, .1, -8.4 + abs(k - 1.5) * .3), 1.0, .78), .55)
    fur = su(fur, ell((s * 13.6, 2.9, -3.0), (3.5, 1.9, 2.6)), 1.0)
nail = np.full_like(X, 9.)
for s in (-1, 1):
    for k in range(4): x = s * (10.9 + k * 1.55) - s * .1; nail = np.minimum(nail, ell((x, .05, -9.0 + abs(k - 1.5) * .3), (.55, .55, .75), 0, 25))
horn = np.full_like(X, 9.)
for s in (-1, 1): p = [(s * 8.4, 19.0, 4.0), (s * 10.6, 20.6, 3.4), (s * 11.7, 22.7, 2.6), (s * 11.5, 24.4, 1.8)]; horn = su(horn, np.minimum(np.minimum(cap(p[0], p[1], 1.45, 1.15), cap(p[1], p[2], 1.15, .75)), cap(p[2], p[3], .75, .22)), .3)
horn = horn + .09 * np.sin(Y * 5.0)
snow = np.maximum(su(ell((0, 21.2, 5.2), (8.4, 3.0, 5.2)), ell((0, 16.8, 9.0), (12.0, 5.2, 4.8)), 2.0), -(Y - 17.6 - .5 * w1 * 6 + .25 * (3 - Z)))
for s in (-1, 1): snow = np.minimum(snow, ell((s * 13.8, 4.7, -.8), (3.2, .8, 3.0)))
parts = [(fur, (.80, .85, .93)), (skin, (.20, .36, .52)), (teeth, (.93, .88, .74)), (eyes, (1.0, .84, .50)), (pup, (.015, .02, .04)), (lid, (.15, .29, .45)), (paw, (.17, .31, .46)), (nail, (.07, .09, .14)), (horn, (.78, .66, .48)), (snow, (.90, .94, 1.0))]
F = np.minimum.reduce([p for p, _ in parts]); F = np.maximum(F, Z - 11.5); V, T, _, _ = marching_cubes(F, 0, spacing=(H,) * 3); P = V / H
D = np.stack([map_coordinates(p, P.T, order=1) for p, _ in parts], 1); k = np.exp(-np.clip(D - D.min(1, keepdims=True), 0, 2) / .05); k /= k.sum(1, keepdims=True); C = k @ np.array([c for _, c in parts])
crease = np.stack([map_coordinates(gaussian_filter(F, s), P.T, order=1) / (s * H) for s in (3., 9.)], 1); shade = np.clip(1 - np.clip(crease @ [.0, 0] - 0, 0, 1), 0, 1); hollow = map_coordinates(gaussian_filter((F < 0).astype(np.float32), 5.), P.T, order=1); C = C * np.clip(1.45 - 1.05 * hollow, .35, 1.12)[:, None]
V = V + lo; r = np.hypot((np.abs(V[:, 0]) - 6.6) / 2.0, (V[:, 1] - 12.1) / 1.6); C += (np.array([.55, .16, .20]) - C) * (np.exp(-r ** 2) * .62 * (V[:, 2] < 0))[:, None] * (k[:, 1:2] > .5)  # rosy cheeks
G = k[:, 3] * .85; np.savez(ROOT / 'output/fair/yeti.npz', v=V.astype(np.float32), f=T.astype(np.int32), c=C.astype(np.float32), g=G.astype(np.float32)); print('yeti', len(V), len(T))
