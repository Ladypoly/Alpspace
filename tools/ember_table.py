"""Ember Bowl as a model for the hut's map table: its height and its picture. tools/table_map.py joins it with the village's mountain."""
import math

import numpy as np

R = .50  # drawn half a metre wide, grown to the table by the caller
N = 512  # the height map covers the square round the model


def noise(x, y, size, seed):
    rng = np.random.default_rng(seed)
    t = rng.random((64, 64))
    u, v = x / size + 31.7, y / size + 17.3
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    a, b = u - i, v - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    g = lambda p, q: t[p % 64, q % 64]
    return (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b - .5


def step(a, b, x):
    q = np.clip((x - a) / (b - a), 0, 1)
    return q * q * (3 - 2 * q)


# the lava's ways down the cone: bearing at the crater, how it winds, how far it runs
ARMS = [(-.95, .55, .47), (.75, .45, .44), (2.35, .50, .40)]
# the run: down the near side, winding between two arms
RUN = lambda s: (-2.05 + .55 * np.sin(s * 6.0) * s + .28 * s, .125 + s * .335)


def lava_way(k, s):
    a, turn, far = ARMS[k]
    ang = a + turn * np.sin(s * 4.2 + k) * s + turn * .5 * s
    r = .085 + s * (far - .085)
    return r * np.cos(ang), r * np.sin(ang)


def near(x, y, px, py):
    d = np.full(x.shape, 9.0)
    for a, b in zip(px, py):
        d = np.minimum(d, np.hypot(x - a, y - b))
    return d


def height(x, y):
    r, a = np.hypot(x, y), np.arctan2(y, x)
    q = np.clip(r / R, 0, 1)
    cone = .41 * (1 - q) ** 1.75 + .035 * (1 - q)
    ridge = 1 - np.abs(np.sin(a * 3.5 + noise(x, y, .16, 3) * 3.2 + r * 5)) ** .7
    h = cone * (1 + (ridge - .5) * .42 * step(.10, .5, q) * (1 - q * .6))
    h += (noise(x, y, .13, 5) * .045 + noise(x, y, .055, 6) * .016 + noise(x, y, .022, 7) * .004) * step(1.0, .7, q) * step(.05, .3, q)
    rim = .255 + noise(np.cos(a) * .2, np.sin(a) * .2, .09, 8) * .05
    h = np.minimum(h, rim + .03 * step(.03, .10, r))  # the top is blown off
    h = np.where(r < .105, np.minimum(h, .205 + .075 * step(.055, .10, r)), h)
    for k in range(3):
        d = near(x, y, *lava_way(k, np.linspace(0, 1, 90)))
        h -= .020 * step(.030, .008, d) * step(1, .9, q)
    a_, r_ = RUN(np.linspace(0, 1, 120))
    d = near(x, y, r_ * np.cos(a_), r_ * np.sin(a_))
    h -= .010 * step(.034, .014, d) * step(1, .92, q)
    return np.maximum(h, .004) * step(1.0, .97, q) + .003


def paint():
    """The picture from above, 2048 wide, and the lava in it (0..1)."""
    from PIL import Image, ImageDraw, ImageFilter
    g = (np.arange(N * 4) + .5) / (N * 4) * 2 * R - R
    x, y = np.meshgrid(g, g)
    h = height(x, y)
    dy, dx = np.gradient(h, g[1] - g[0])
    steep = np.hypot(dx, dy)
    w = np.exp(-np.arange(-72, 73) ** 2 / 2 / 28 ** 2)
    w /= w.sum()
    pad = np.pad(h, 72, mode="edge")
    blur = np.apply_along_axis(lambda q: np.convolve(q, w, "valid"), 0, np.apply_along_axis(lambda q: np.convolve(q, w, "valid"), 1, pad))
    hollow = np.clip((blur - h) * 60, -.5, 1)
    fine = noise(x, y, .012, 11) * .5 + noise(x, y, .005, 12) * .5
    rock = np.stack([.19 + fine * .13, .165 + fine * .11, .175 + fine * .12], -1) * (1 - hollow * .75)[..., None]
    snow = np.stack([.80 + fine * .05, .82 + fine * .05, .88 + fine * .04], -1) * (1 - np.clip(hollow, 0, 1) * .45)[..., None]
    lit = np.clip(1 + (dx * .35 - dy * .25), .72, 1.18)
    m = step(1.12, .80, steep + noise(x, y, .05, 13) * .35 + noise(x, y, .012, 14) * .22 - step(.55, .95, np.hypot(x, y) / R) * .35)
    hot = np.minimum.reduce([near(x, y, *lava_way(k, np.linspace(0, 1, 90))) for k in range(3)] + [np.maximum(np.hypot(x, y) - .06, 0)])
    m *= step(.018, .042, hot + noise(x, y, .02, 15) * .02)
    c = (rock * (1 - m[..., None]) + snow * m[..., None]) * lit[..., None]
    glow = np.exp(-hot / .022)[..., None]
    c = c + glow * np.array([.62, .15, .02])
    r = np.hypot(x, y)
    top = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).resize((2048, 2048), Image.LANCZOS)
    # the run and its gates, drawn as on the big table
    d = ImageDraw.Draw(top)
    a_, r_ = RUN(np.linspace(0, 1, 160))
    P = [((r_[i] * math.cos(a_[i]) / R * .5 + .5) * 2048, (r_[i] * math.sin(a_[i]) / R * .5 + .5) * 2048) for i in range(160)]
    for i in range(0, 158, 6):
        d.line(P[i:i + 4], fill=(255, 52, 128), width=13, joint="curve")
    for i, col in ((0, (255, 214, 64)), (159, (255, 255, 255))):
        d.ellipse([P[i][0] - 20, P[i][1] - 20, P[i][0] + 20, P[i][1] + 20], fill=col, outline=(40, 26, 30), width=6)
    return np.asarray(top), np.clip(np.exp(-(hot / .0105) ** 2), 0, 1)
