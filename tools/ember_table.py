"""Ember Bowl as a model for the hut's map table: its height and its picture. tools/table_map.py joins it with the village's mountain.
The way down is the real one: the canyon, its bends and its lava come from the course itself, set into a volcano at 1 : SC."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools/slopes"))
import ember_course as ec  # noqa: E402

R = 1.10  # the table's own size: x to the right, y towards the door
N = 720  # the height map covers the square round the model
SC = 1760.0
TALL = 1.35  # the canyon's own relief, a little stronger than life so that it reads on the table
C = (0.0, .60)  # the crater, and its half width
BOWL = .165
TOP = C[1] - BOWL + .005 + ec.START / SC
COURSE = json.loads((ROOT / "Assets/Alpspace/Ember/course.json").read_text(encoding="utf-8"))
SPOT = lambda wx, wz: (-np.asarray(wx, float) / SC, TOP - np.asarray(wz, float) / SC)  # noqa: E731 - as on the village's mountain
LINE = np.array(COURSE["line"])[:, [0, 2]]
LINE = LINE[(LINE[:, 1] >= ec.START) & (LINE[:, 1] <= ec.FINISH)]
RIVERS = [SPOT(*np.array(q)[:, [1, 0]].T) for q in COURSE["lava"] if len(q) > 9]  # rows are z, x, half width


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


# the lava that runs down the volcano's other sides: bearing at the crater, how it winds, how far it runs
ARMS = [(.10, .50, .62), (1.75, .40, .26), (3.05, -.50, .66)]


def lava_way(k, s):
    a, turn, far = ARMS[k]
    ang = a + turn * np.sin(s * 4.2 + k) * s - turn * .5 * s
    r = BOWL * .8 + s * (far - BOWL * .8)
    return C[0] + r * np.cos(ang), C[1] + r * np.sin(ang)


def near(x, y, px, py):
    d = np.full(x.shape, 9.0)
    for ax, ay, bx, by in zip(px[:-1], py[:-1], px[1:], py[1:]):
        dx, dy = bx - ax, by - ay
        t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy + 1e-12), 0, 1)
        d = np.minimum(d, np.hypot(x - ax - t * dx, y - ay - t * dy))
    return d


def canyon(x, y):
    """How much of the real slope stands here, 0 to 1, and its height."""
    wx, wz = -x * SC, (TOP - y) * SC
    z = np.clip(wz, 24.0, 2300.0)
    u = wx - ec.centre(z)
    k = (1 - step(120, 185, np.abs(u))) * step(6, 60, wz) * (1 - step(2230, 2330, wz))
    base = ec.base(z)
    h = np.zeros(x.shape)
    on = k > 0
    h[on] = .425 + (base[on] + TALL * (ec.terrain(wx[on], z[on]) - base[on])) / SC
    return k, h


def height(x, y):
    dx, dy = x - C[0], y - C[1]
    d, a = np.hypot(dx, dy) + 1e-9, np.arctan2(dy, dx)
    cx, cy = dx / d, dy / d
    b = C[0] * cx + C[1] * cy
    far = -b + np.sqrt(b * b + 1.05 ** 2 - C[0] ** 2 - C[1] ** 2)  # to the table's rim, this way
    q = np.clip((d - BOWL) / (far - BOWL), 0, 1)
    ridge = 1 - np.abs(np.sin(a * 3.5 + noise(x, y, .35, 3) * 3.0 + d * 2.2)) ** .7
    cone = .43 * (1 - q) ** (1.55 - .45 * step(.4, .95, -cy)) + .006
    h = cone * (1 + (ridge - .5) * .40 * step(.02, .4, q) * (1 - q * .5))
    h += (noise(x, y, .28, 5) * .070 + noise(x, y, .12, 6) * .028 + noise(x, y, .048, 7) * .009) * step(1.0, .75, q) * step(0, .2, q)
    for k in range(3):
        h -= .030 * step(.055, .014, near(x, y, *lava_way(k, np.linspace(0, 1, 60)))) * step(1, .9, q)
    k, real = canyon(x, y)
    h = h * (1 - k) + real * k
    inside = .425 + noise(np.cos(a) * .2, np.sin(a) * .2, .09, 8) * .05 * step(.2, -.2, -cy)  # the crater's edge, then the drop to the lake
    lake = .33 + (inside - .33) * step(BOWL * .55, BOWL * .97, d)
    h = np.where(d < BOWL, np.minimum(lake, np.maximum(h, inside)), h)
    return np.maximum(h, .004) * step(1.09, 1.02, np.hypot(x, y)) + .003


def heat(x, y):
    """Distance to the nearest lava, minus its half width."""
    q = [near(x, y, *lava_way(k, np.linspace(0, 1, 60))) - .012 for k in range(3)] + [np.hypot(x - C[0], y - C[1]) - BOWL * .60]
    q += [near(x, y, *r) - .0035 for r in RIVERS]
    return np.minimum.reduce(q)


def paint():
    """The picture from above, 2048 wide, and the lava in it (0..1). Row 0 is the side away from the door."""
    from PIL import Image
    n = 1024
    g = (np.arange(n) + .5) / n * 2 * R - R
    x, y = np.meshgrid(g, g)
    h = height(x, y)
    from scipy import ndimage as ndi
    dy, dx = np.gradient(ndi.gaussian_filter(h, 1.2), g[1] - g[0])
    steep = np.hypot(dx, dy)
    hollow = np.clip((ndi.gaussian_filter(h, 14) - h) * 30, -.5, 1)
    fine = noise(x, y, .026, 11) * .5 + noise(x, y, .011, 12) * .5
    rock = np.stack([.19 + fine * .13, .165 + fine * .11, .175 + fine * .12], -1) * (1 - hollow * .6)[..., None]
    snow = np.stack([.82 + fine * .05, .84 + fine * .05, .90 + fine * .04], -1) * (1 - np.clip(hollow, 0, 1) * .35)[..., None]
    lit = np.clip(1 + (dx * .30 - dy * .22), .70, 1.18)
    far = np.hypot(x - C[0], y - C[1])
    m = step(1.05, .72, steep + noise(x, y, .11, 13) * .35 + noise(x, y, .026, 14) * .22 - step(.35, 1.0, far) * .22)
    hot = heat(x, y)
    m *= step(.012, .050, hot + noise(x, y, .045, 15) * .03)
    m *= step(BOWL * .9, BOWL * 1.25, far)
    c = (rock * (1 - m[..., None]) + snow * m[..., None]) * lit[..., None]
    c = c + (np.exp(-np.maximum(hot, 0) / .022) * step(.09, .0, hot))[..., None] * np.array([.62, .15, .02])
    big = lambda q: np.asarray(Image.fromarray(q).resize((2048, 2048), Image.LANCZOS))  # noqa: E731
    return big((np.clip(c, 0, 1) * 255).astype(np.uint8)), np.clip(big(step(.006, -.004, hot).astype(np.float32)), 0, 1)
