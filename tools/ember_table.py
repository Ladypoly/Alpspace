"""Ember Bowl as a model for the hut's map table: a volcano with a crater, its lava, and the real way down (canyon, bends, lava rivers) set into its side by run_table.Run.
tools/table_map.py joins it with the others."""
import numpy as np
from scipy import ndimage as ndi

from run_table import Run

R = 1.10  # the table's own size: x to the right, y towards the door
BOWL = .135  # the crater's half width; the ride starts on its edge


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
ARMS = [(.10, .50, .66), (1.75, .40, .20), (3.05, -.50, .70)]


def near(x, y, px, py):
    d = np.full(x.shape, 9.0)
    for ax, ay, bx, by in zip(px[:-1], py[:-1], px[1:], py[1:]):
        dx, dy = bx - ax, by - ay
        t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy + 1e-12), 0, 1)
        d = np.minimum(d, np.hypot(x - ax - t * dx, y - ay - t * dy))
    return d


class Ember(Run):
    def __init__(self):
        super().__init__("Ember", fit=.70, down=-.105)
        self.crater = self.wind.first + self.wind.up * (BOWL - .004)
        self.rivers = [np.stack(self.wind.on(np.array(q)[::3, 1], np.array(q)[::3, 0]), 1) for q in self.course["lava"] if len(q) > 9]  # rows are z, x, half width

    def lava_way(self, k):
        s = np.linspace(0, 1, 60)
        a, turn, far = ARMS[k]
        ang = a + turn * np.sin(s * 4.2 + k) * s - turn * .5 * s
        r = BOWL * .8 + s * (far - BOWL * .8)
        return self.crater[0] + r * np.cos(ang), self.crater[1] + r * np.sin(ang)

    def height(self, x, y):
        C, top = self.crater, self.high
        d, _, wx, wz, k, fall, bank = self.place(x, y)
        dx, dy = x - C[0], y - C[1]
        far, a = np.hypot(dx, dy) + 1e-9, np.arctan2(dy, dx)
        cx, cy = dx / far, dy / far
        b = C[0] * cx + C[1] * cy
        rim = np.maximum(-b + np.sqrt(np.maximum(b * b + 1.05 ** 2 - C[0] ** 2 - C[1] ** 2, 0)), BOWL + .02)  # to the table's rim, this way
        q = np.clip((far - BOWL) / (rim - BOWL), 0, 1)
        ridge = 1 - (np.sin(a * 3.5 + noise(x, y, .35, 3) * 3.0 + far * 2.2) ** 2 + .03) ** .35
        cone = top * (1 - q) ** (1.55 - .45 * step(.4, .95, -cy)) + .006
        h = cone * (1 + (ridge - .5) * .40 * step(.02, .4, q) * (1 - q * .5))
        h += (noise(x, y, .28, 5) * .070 + noise(x, y, .12, 6) * .028 + noise(x, y, .048, 7) * .009) * step(1.0, .75, q) * step(0, .2, q)
        for i in range(3):
            h -= .030 * step(.050, .014, near(x, y, *self.lava_way(i))) * step(1, .9, q)
        by = step(.26, .05, d) * step(BOWL * .8, BOWL * 1.4, far)  # towards the way the cone takes the way's own height
        h = h * (1 - by) + (fall + self.relief * bank / self.sc) * by
        real = self.drop(wz) + self.relief * (self.grid(self.dev, wx, wz) + np.where(k > 0, self.wind.b.lift(np.clip(wx, -200, 200), wz), 0)) / self.sc
        h = h * (1 - k) + real * k
        inside = top + noise(np.cos(a) * .2, np.sin(a) * .2, .09, 8) * .05 * step(.2, -.2, -cy)  # the crater's edge, then the drop to the lake
        lake = top - .10 + (inside - top + .10) * step(BOWL * .55, BOWL * .97, far)
        h = np.where(far < BOWL, np.minimum(lake, np.maximum(h, inside)), h)
        return .012 + np.maximum(h, .004) * step(1.09, 1.0, np.hypot(x, y))

    def heat(self, x, y):
        """Distance to the nearest lava, minus its half width."""
        q = [near(x, y, *self.lava_way(k)) - .011 for k in range(3)] + [np.hypot(x - self.crater[0], y - self.crater[1]) - BOWL * .60]
        q += [near(x, y, *r.T) - .0030 for r in self.rivers]
        return np.minimum.reduce(q)

    def paint(self, n=1024):
        """The picture (row 0 at the bottom) and the lava in it (0 to 1)."""
        g = (np.arange(n) + .5) / n * 2 * R - R
        x, y = np.meshgrid(g, g)
        h = self.height(x, y)
        _, _, wx, wz, own, *_ = self.place(x, y)
        dy, dx = np.gradient(ndi.gaussian_filter(h, 1.2), g[1] - g[0])
        steep = np.hypot(dx, dy)
        hollow = np.clip((ndi.gaussian_filter(h, 14) - h) * 30, -.5, 1)
        fine = noise(x, y, .026, 11) * .5 + noise(x, y, .011, 12) * .5
        rock = np.stack([.19 + fine * .13, .165 + fine * .11, .175 + fine * .12], -1) * (1 - hollow * .6)[..., None]
        snow = np.stack([.82 + fine * .05, .84 + fine * .05, .90 + fine * .04], -1) * (1 - np.clip(hollow, 0, 1) * .35)[..., None]
        lit = np.clip(1 + (dx * .30 - dy * .22), .70, 1.18)
        far = np.hypot(x - self.crater[0], y - self.crater[1])
        rib = 1 - (np.sin(np.arctan2(y - self.crater[1], x - self.crater[0]) * 9 + noise(x, y, .30, 16) * 5) ** 2 + .04) ** .3  # ash and bare lava on the ribs
        m = step(1.05, .72, steep + .75 * rib * step(.95, .45, far) * step(-.25, .25, noise(x, y, .16, 17)) + noise(x, y, .11, 13) * .35 + noise(x, y, .026, 14) * .22 - step(.35, 1.0, far) * .22)
        hot = self.heat(x, y)
        m *= step(.012, .050, hot + noise(x, y, .045, 15) * .03)
        m *= step(BOWL * .9, BOWL * 1.25, far)
        c = (rock * (1 - m[..., None]) + snow * m[..., None]) * lit[..., None]
        mine = np.clip(np.stack([self.grid(self.c[..., q], wx, wz) for q in range(3)], -1), 0, 1) * lit[..., None]  # the slope's own snow, ash and rock
        own = (own * step(.0, .012, hot))[..., None] * .85
        c = c * (1 - own) + mine * own
        c = c + (np.exp(-np.maximum(hot, 0) / .016) * step(.07, .0, hot))[..., None] * np.array([.62, .15, .02]) * .8
        return (np.clip(c, 0, 1) * 255 + .5).astype(np.uint8), step(.004, -.003, hot).astype(np.float32)
