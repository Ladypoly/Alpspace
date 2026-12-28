"""First Thaw as a model for the hut's map table: its height and its picture, for tools/table_map.py.
What is ridden comes from the mountain itself, at 1 : SC: the summit towards the door, the lake towards the seats. The ridges round it, where nobody gets to,
are made up for the table. There is no line to draw, as there is no track."""
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parent.parent
R = 1.10
SC, TALL, TOP = 2950.0, 1.28, .66  # metres to one unit; a little stronger than life; where the summit stands
COURSE = json.loads((ROOT / "Assets/Alpspace/Thaw/course.json").read_text(encoding="utf-8"))
G = np.load(ROOT / "output/first_thaw/ground.npz")
LAKE = float(COURSE["lake"])
SPOT = lambda wx, wz: (-np.asarray(wx, float) / SC, TOP - np.asarray(wz, float) / SC)  # noqa: E731 - as on the other mountains
WORLD = lambda x, y: (-np.asarray(x, float) * SC, (TOP - np.asarray(y, float)) * SC)  # noqa: E731


def ease(a, b, x):
    q = np.clip((x - a) / (b - a), 0, 1)
    return q * q * (3 - 2 * q)


def noise(x, y, size, seed):
    t = ndi.gaussian_filter(np.random.default_rng(seed).standard_normal((96, 96)), 1, mode="wrap") * 3
    return ndi.map_coordinates(t, [np.asarray(y, float) / size + 40, np.asarray(x, float) / size + 40], order=3, mode="grid-wrap")


def ridged(x, y, size, seed):
    return sum((1 - np.abs(noise(x, y, size / 2 ** k, seed + k)) * 1.3) * .5 ** k for k in range(5)) / 1.94


def mine(x, y):
    """1 where the real mountain shows, 0 where the made-up ridges stand."""
    wx, wz = WORLD(x, y)
    return (1 - ease(560, 960, np.abs(wx) + 150 * noise(x, y, .17, 9) + 70 * noise(x, y, .05, 10))) * ease(-60, 90, wz) * (1 - ease(4900, 5200, wz))


def real(x, y):
    wx, wz = WORLD(x, y)
    h = ndi.map_coordinates(ndi.gaussian_filter(G["h"], 2.0), [(wz + 768) / 4, (wx + 1536) / 4], order=1, mode="nearest")
    return (np.maximum(h, LAKE) - LAKE) / SC * TALL


LONG = np.linspace(-2, 2, 801)
DOWN = ndi.gaussian_filter(real(np.zeros(801), LONG), 6)  # the fall down the middle


def height(x, y):
    d = np.abs(x + .05 * noise(x, y, .5, 21))
    fall = np.interp(y, LONG, DOWN) * (1 - ease(TOP - .02, 1.06, y))
    side = (d - .36) / np.where(d < .36, .11, .20)
    crag = ridged(x + .03 * noise(x, y, .1, 81), y + .03 * noise(x, y, .1, 82), .21, 31)
    ridge = np.exp(-side * side) * (.05 + .10 * crag) * (1 - ease(.62, .80, y)) * ease(-1.0, -.55, y)
    out = fall * (1 - .92 * ease(.36, 1.0, d)) + ridge + (crag - .5) * .10 * ease(.30, .5, np.hypot(d, np.maximum(y - .5, 0))) * ease(.03, .2, fall)
    # the back, which who comes in at the door sees first: spurs and gullies running down it
    behind = ease(TOP, TOP + .12, y) * (1 - ease(.92, 1.06, y))
    out = out + behind * (.13 * (ridged(x * 1.0 + .04 * noise(x, y, .12, 83), y * .35, .16, 41) - .5) + .05 * (crag - .5))
    peak = .055 * np.exp(-((x + .02) ** 2 + ((y - TOP - .03) * 1.4) ** 2) / .012)  # the summit
    k = mine(x, y)
    h = np.maximum(out, .004) * (1 - k) + real(x, y) * k + peak * (1 - k)
    return .035 + .98 * np.maximum(h, 0) * (1 - ease(.80, 1.09, np.hypot(x, y)))


def paint(n=1024):
    """The picture (row 0 at the bottom, 0 to 1 as a screen shows it) and where the water is."""
    g = (np.arange(n) + .5) / n * 2 * R - R
    X, Y = np.meshgrid(g, g)
    wx, wz = WORLD(X, Y)
    pic = np.asarray(Image.open(ROOT / "Assets/Alpspace/Thaw/ThawFar.png").convert("RGB"))[::-1].astype(np.float32) / 255
    at = [(wz + 14080) / (32 * 1023) * 4096 - .5, (wx + 16384) / (32 * 1023) * 4096 - .5]
    own = np.stack([ndi.map_coordinates(pic[..., k], at, order=1) for k in range(3)], -1)
    k = mine(X, Y)[..., None]
    # the ridges: snow lies on what is not steep, grass and woods begin where they do on the real slope
    h = height(X, Y)
    dy, dx = np.gradient(ndi.gaussian_filter(h, 1.0) + .010 * ridged(X, Y, .055, 91) * ease(.0, .12, h - .035), g[1] - g[0])  # finer folds than the mesh can hold
    steep, rough = np.hypot(dx, dy), noise(X, Y, .05, 51) + .5 * noise(X, Y, .02, 52)
    b = ease(TOP - .03, TOP + .05, Y)  # behind the summit all is steep: there the spurs keep their rock and the gullies their snow
    steep = steep * (1 - b) + b * (1.12 + .28 * (steep - 2.0) + 1.5 * (ridged(X + .04 * noise(X, Y, .12, 83), Y * .35, .16, 41) - .62) + .35 * noise(X, Y * .5, .035, 53))
    snow = ease(-.42, -.24, Y + .07 * rough + .35 * (h - .12))[..., None] * (1 - ease(.95, 1.45, steep + .16 * rough))[..., None]
    rock = ease(.85, 1.3, steep + .16 * rough)[..., None]
    grass = np.array([.17, .24, .13]) + np.array([.14, .13, .03]) * ease(-.6, .9, noise(X, Y, .11, 61))[..., None]
    c = grass * (1 - rock) + np.array([.42, .39, .37]) * (.85 + .15 * rough[..., None]) * rock
    c = c * (1 - snow) + np.array([.84, .88, .96]) * snow
    lit = np.clip(1 + .30 * dx - .22 * dy, .55, 1.12)[..., None]
    c = np.clip(c * lit, 0, 1) * (1 - k) + own * k
    # the woods, a dark dot a tree: the mountain's own, and more of them over the ridges' feet
    dots, t = np.zeros((n, n), np.float32), np.load(ROOT / "output/first_thaw/trunks.npy")
    rng = np.random.default_rng(5)
    hut = np.hypot(t[:, 1], t[:, 2] - 28)  # the forest round the hut on the summit is so thick that it would be one dark square: fewer of it, and fewer still towards its edges
    first = np.zeros(len(t), bool)
    first[np.unique(np.floor(t[:, 1:3] / 27).astype(int), axis=0, return_index=True)[1]] = True
    t = t[(hut > 330) | (first & (rng.random(len(t)) > ease(60, 260, hut)))]
    px, py = SPOT(t[:, 1], t[:, 2])
    qx, qy = rng.uniform(-1.05, 1.05, 15000), rng.uniform(-1.05, .05, 15000)
    ij = np.clip(((np.stack([qy, qx]) + R) / (2 * R) * n).astype(int), 0, n - 1)
    ok = (k[..., 0][ij[0], ij[1]] < .4) & (snow[..., 0][ij[0], ij[1]] < .6) & (rock[..., 0][ij[0], ij[1]] < .4) & (noise(qx, qy, .16, 71) > -.05)
    for a, b in np.concatenate([np.stack([px, py], 1), np.stack([qx, qy], 1)[ok]]):
        cv2.circle(dots, (int((a + R) / (2 * R) * n * 16), int((b + R) / (2 * R) * n * 16)), 21, 1.0, -1, cv2.LINE_AA, 4)
    c = c * (1 + .45 * np.clip((c[..., 1:2] - c[..., 2:3]) * 9, 0, 1))  # the valley is green, and the room is dim
    deep = ndi.map_coordinates(G["h"], [(wz + 768) / 4, (wx + 1536) / 4], order=1, mode="constant", cval=9e3)
    water = ndi.gaussian_filter((deep < LAKE + .05).astype(np.float32) * (np.abs(X) < .3), 1.0)[..., None]
    dots = dots[..., None] * (1 - water) * .8
    c = c * (1 - dots) + np.array([.09, .19, .11]) * dots
    c = c * (1 - water) + (np.array([.07, .35, .50]) + .08 * np.clip((wz[..., None] - 4500) / -350, -1, 1)) * water
    return (np.clip(c, 0, 1) * 255 + .5).astype(np.uint8), water[..., 0]


if __name__ == "__main__":
    pic, water = paint()
    g = np.linspace(-R, R, 1024)
    X, Y = np.meshgrid(g, g)
    h = height(X, Y)
    print("highest", h.max(), "at the start", height(*map(np.atleast_1d, SPOT(6, 28))), "lake", height(*map(np.atleast_1d, SPOT(10, 4250))))
    # seen as from a chair at the table
    n, W, H = 1024, 1400, 800
    view = np.zeros((H, W, 3), np.uint8)
    eye = np.array([0, 1.15, -2.0])
    f = np.array([0, .1, 0]) - eye
    f /= np.linalg.norm(f)
    r = np.array([1.0, 0, 0])
    u = np.cross(f, r)
    X4, Y4 = (cv2.resize(q.astype(np.float32), (3072, 3072)) for q in (X, Y))
    H4, P4 = cv2.resize(h.astype(np.float32), (3072, 3072)), cv2.resize(pic, (3072, 3072))
    q = np.stack([X4, H4, Y4], -1).reshape(-1, 3) - eye
    dep = q @ f
    sx, sy = ((q @ r) / dep * 1150 + W / 2).astype(int), (H / 2 - (q @ u) / dep * 1150).astype(int)
    ok = (np.hypot(X4, Y4).ravel() < 1.09) & (sx >= 0) & (sx < W) & (sy >= 0) & (sy < H)
    o = np.argsort(-dep[ok])
    view[sy[ok][o], sx[ok][o]] = P4.reshape(-1, 3)[ok][o]
    Image.fromarray(view).save(ROOT / "output/first_thaw/table_view.jpg", quality=88)
    d = np.gradient(h, g[1] - g[0])
    shade = np.clip(1 - .25 * d[0] + .35 * d[1], .5, 1.3)
    Image.fromarray(np.concatenate([pic[::-1], np.clip(pic[::-1] * shade[::-1, :, None], 0, 255).astype(np.uint8), np.repeat((h[::-1, :, None] / h.max() * 255).astype(np.uint8), 3, 2)], 1)).save(ROOT / "output/first_thaw/table.jpg", quality=88)
