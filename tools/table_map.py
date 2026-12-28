"""The mountains on the hut's map table as one mesh that turns from one into another: every corner knows its height on all of them.
python tools/table_map.py [pictures' folder] [mesh's folder]      writes output/hub/map/TableMap.bin (HutBuild.Table makes the mesh of it, and the picture of its heights),
and in Assets/Alpspace/Hub/Textures TableMap.png (a square each, five in a row from the upper left, squeezed to 4096 x 2048: only powers of two are compressed; what
glows, lava, water or windows, in alpha) and TableName.png (their names, one under the other). Another folder for one or both: a trial.
A mountain whose course has changed: bash tools/hub_run.sh table_scan.py <Name> first (that needs its Terrain, Solid and Mass models and course.json in Assets), then this."""
import re
import struct
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
from scipy.spatial import Delaunay

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import run_table as RT  # noqa: E402
from ember_table import Ember  # noqa: E402
import thaw_table as TT  # noqa: E402
import village_course as VC  # noqa: E402

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "Assets/Alpspace/Hub/Textures"
WORK = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "output/hub/map"
WORK.mkdir(parents=True, exist_ok=True)
MR, N, S = 1.10, 560, 1024
NAMES = ["VILLAGE RUN", "EMBER BOWL", "FIRST THAW", "WHITEOUT CITY", "RUNAWAY EXPRESS", "FROZEN WAVE", "BLACK ABYSS", "MIDNIGHT FAIR", "DRAGON'S REST", "MOON DROP"]  # in the order of the page's mountains
MOUNT = {0: RT.Run("Village"), 1: Ember(), **{k: RT.Run(n) for k, n in enumerate(("City", "Rails", "Wave", "Abyss", "Fair", "Dragon", "Moon"), 3)}}  # all but First Thaw, which is open country and has no track
MAPS, ROW = len(NAMES), 5
assert MAPS == 1 + len(MOUNT) and re.search(r"#define MAPS (\d+)", (ROOT / "Assets/Alpspace/Shaders/AlpTableMap.shader").read_text(encoding="utf-8"))[1] == str(MAPS)
g = (np.arange(N) + .5) / N * 2 * MR - MR
X, Y = np.meshgrid(g, g)  # x to the right, y towards the door
RAD = np.hypot(X, Y)

# heights, all level at the rim
edge = np.clip((1.095 - RAD) / .05, 0, 1)
edge = edge * edge * (3 - 2 * edge)
H, close = [], []
for k in range(MAPS):
    h = np.asarray(TT.height(X, Y) if k == 2 else MOUNT[k].height(X, Y), float)
    H.append(h * edge + .006 * (1 - edge))
    close.append(1 + 1.6 * np.exp(-(np.zeros_like(X) + 9 if k == 2 else MOUNT[k].place(X, Y)[0]) ** 2 / .035 ** 2))  # where one looks closest: along the way
    if k != 2:
        MOUNT[k].known.clear()


def at(h, x, y):
    x, y = (np.atleast_1d(np.asarray(q, float)) for q in (x, y))
    q = ndi.map_coordinates(h, [(y + MR) / (2 * MR) * N - .5, (x + MR) / (2 * MR) * N - .5], order=1, mode="nearest")
    return q if len(q) > 1 else float(q[0])


# corners where any mountain needs them most
ring = np.linspace(0, 2 * np.pi, 72, endpoint=False)
P = np.concatenate([np.stack([np.cos(ring), np.sin(ring)], 1) * MR, [[0, 0]], np.stack([np.cos(ring[::4] + .1), np.sin(ring[::4] + .1)], 1) * .6])
inside = RAD < MR - .02
Q = np.stack([X[inside], Y[inside]], 1)
truth, care = [h[inside] for h in H], [c[inside] for c in close]
for turn in range(60):
    tri = Delaunay(P)
    s = tri.find_simplex(Q)
    T = tri.transform[s]
    b = np.einsum("nij,nj->ni", T[:, :2], Q - T[:, 2])
    b = np.concatenate([b, 1 - b.sum(1, keepdims=True)], 1)
    miss = [np.abs((at(h, *P.T)[tri.simplices[s]] * b).sum(1) - t) for h, t in zip(H, truth)]
    err = np.max([m * c for m, c in zip(miss, care)], 0)
    e = np.zeros((N, N), np.float32)
    e[inside] = err
    peaks = (e == ndi.maximum_filter(e, 9)) & (e > 0)
    j, i = np.nonzero(peaks)
    o = np.argsort(-e[j, i])[: min(110, 6400 - len(P))]
    if not len(o):
        break
    P = np.concatenate([P, np.stack([g[i[o]], g[j[o]]], 1)])
mesh = Delaunay(P)
tri = mesh.simplices.copy()
a, b, c = P[tri[:, 0]], P[tri[:, 1]], P[tri[:, 2]]
cross = (b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0]
tri = tri[np.abs(cross) > 1e-7]
cross = cross[np.abs(cross) > 1e-7]
tri[cross > 0] = tri[cross > 0][:, ::-1]  # seen from above, clockwise as Unity wants it
print("corners", len(P), "triangles", len(tri), "worst miss mm", round(float(np.max(miss)) * 1000, 1), "mean miss mm", [round(float(m.mean()) * 1000, 1) for m in miss])


def normals(h):
    dy, dx = np.gradient(ndi.gaussian_filter(h, 1.5), g[1] - g[0])
    n = np.stack([-at(dx, *P.T), np.ones(len(P)), -at(dy, *P.T)], 1)
    return n / np.linalg.norm(n, axis=1, keepdims=True)


high, lean = [at(h, *P.T) for h in H], [normals(h) for h in H]


def ground(k, x, y):
    """How high the mesh itself stands there on mountain k."""
    p = np.array([[x, y]])
    s = int(mesh.find_simplex(p)[0])
    t = mesh.transform[s]
    b = t[:2] @ (p[0] - t[2])
    return float(np.append(b, 1 - b.sum()) @ high[k][mesh.simplices[s]])


def corner(p, n, uv, others):
    """One corner: place, normal, picture on the first mountain, then height and slope (x, z) on each of the others."""
    return np.concatenate([p, n, uv, *others])


uv = np.stack([P[:, 0] / (2 * MR) + .5, P[:, 1] / (2 * MR) + .5], 1)
V = [corner([p[0], high[0][i], p[1]], lean[0][i], uv[i], [(high[k][i], lean[k][i][0], lean[k][i][2]) for k in range(1, MAPS)]) for i, p in enumerate(P)]
F = [list(t) for t in tri]
# the houses and the hut on the village's mountain; they sink into the others. Their colours stand in the picture's unused corners.
SWATCH = {"wall": (.02, .02), "roof": (.05, .02), "flag": (.02, .05), "pole": (.05, .05), "iron": (.08, .02), "red": (.08, .05), "hull": (.02, .08), "lit": (.05, .08), "glass": (.08, .08)}
COL = {"wall": (112, 74, 46), "roof": (236, 240, 248), "flag": (232, 40, 44), "pole": (190, 160, 96), "iron": (38, 48, 66), "red": (150, 34, 34), "hull": (84, 54, 36), "lit": (255, 196, 104), "glass": (150, 206, 226)}


def solid(corners, faces, colour, *low):
    for f in faces:
        q = np.array([corners[k] for k in f], float)
        n = np.cross(q[1] - q[0], q[2] - q[0])
        n /= np.linalg.norm(n) + 1e-9
        k = len(V)
        for p in q:
            V.append(corner([p[0], p[1] + low[0], p[2]], n, SWATCH[colour] if isinstance(colour, str) else colour[len(V) - k], [(p[1] + q, n[0], n[2]) for q in low[1:]]))
        F.extend([[k, k + m, k + m + 1] for m in range(1, len(q) - 1)])


def under(k, c, top):
    """A height for something's corners from which all of it lies under the ground of mountain k."""
    return min(min(ground(k, q[0], q[2]) for q in c) - top - .004, -.01)


def house(x, y, turn, s):
    r = np.radians(turn)
    spin = lambda p: (x + (p[0] * np.cos(r) + p[2] * np.sin(r)) * s, p[1] * s, y + (-p[0] * np.sin(r) + p[2] * np.cos(r)) * s)  # noqa: E731
    box = [spin((i * .5, h, k * .7)) for h in (-.3, .55) for i, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    top = [spin(p) for p in ((-.65, .45, -.85), (0, 1.05, -.85), (.65, .45, -.85), (-.65, .45, .85), (0, 1.05, .85), (.65, .45, .85))]
    low = [ground(k, x, y) if k == 0 else under(k, box + top, 1.05 * s) for k in range(MAPS)]
    solid(box, [[0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], "wall", *low)
    solid(top, [[0, 3, 4, 1], [1, 4, 5, 2], [0, 1, 2], [5, 4, 3]], "roof", *low)


def flag(x, y, there):
    w = .0013
    low = [ground(k, x, y) if k == there else under(k, [(x, 0, y), (x + .019, 0, y)], .036) for k in range(MAPS)]
    solid([(x - w, 0, y), (x - w, .036, y), (x + w, .036, y), (x + w, 0, y)], [[0, 1, 2, 3], [3, 2, 1, 0]], "pole", *low)
    solid([(x, .022, y), (x, .036, y), (x + .019, .029, y)], [[0, 1, 2], [2, 1, 0]], "flag", *low)


# the city's houses: a box with a white roof, its walls from four little pictures in the picture's lower right corner
TILE = 72 / S


def block(there, px, py, w, l, turn, up, kind):
    x, y = cv2.boxPoints(((px, py), (w, l), turn)).T.astype(float)
    stands = [ground(there, *q) for q in zip(x, y)]
    if np.hypot(x, y).max() > MR * .93 or max(stands) - min(stands) > .016:  # not over the rim, nor on a cliff
        return 0
    c = [(x[i], b, y[i]) for b in (-.02, up) for i in range(4)]
    low = [ground(k, px, py) if k == there else under(k, c, up) for k in range(MAPS)]
    u0, v0 = 1 - TILE * (1 + kind % 2) + .003, TILE * (kind // 2) + .003
    t = TILE - .006
    vs = min(1, up / .05)
    for i in range(4):
        j = (i + 1) % 4
        f = [i, j, j + 4, i + 4]
        q3 = np.array([c[k] for k in f])
        out = np.cross(q3[1] - q3[0], q3[2] - q3[0])
        mid = q3.mean(0) - [x.mean(), 0, y.mean()]
        us = [(u0, v0), (u0 + t * .5, v0), (u0 + t * .5, v0 + t * vs), (u0, v0 + t * vs)]
        if out[0] * mid[0] + out[2] * mid[2] < 0:
            f, us = f[::-1], us[::-1]
        solid(c, [f], us, *low)
    top = [4, 5, 6, 7]
    q3 = np.array([c[k] for k in top])
    solid(c, [top if np.cross(q3[1] - q3[0], q3[2] - q3[0])[1] > 0 else top[::-1]], "roof", *low)
    return 1


def below(there, m, px, py, w, l, turn, up):
    """The house's height, cut so that who stands at the seats sees the red line over its roof; 0 where nothing worth a house is left."""
    a = np.radians(turn)
    frame = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
    here, half = ground(there, px, py), np.array([w, l]) / 2 + .001
    for ex in (-.3, 0, .3):  # the head moves a little
        eye = np.array([ex, .80, -1.45])
        o, d = frame @ (eye[[0, 2]] - [px, py]), (m.shown[:, [0, 2]] - eye[[0, 2]]) @ frame.T
        d = np.where(np.abs(d) < 1e-9, 1e-9, d)
        t = np.sort(np.stack([(-half - o) / d, (half - o) / d]), 0)
        t0, t1 = t[0].max(1), t[1].min(1)
        hit = (t0 < t1) & (t0 > 0) & (t0 < 1)
        if hit.any():
            up = min(up, float((eye[1] + (m.shown[hit, 1] - eye[1]) * np.minimum(t1[hit], 1)).min()) - here - .001)
    return up if up > .007 else 0


LIFE = 2750  # things are as big on the table as they would be at this scale, times how much they are to be larger than life; a shorter mountain does not get bigger ones


def thing(m, there, wx, wz, yaw, corners, faces, colour, grow=1.5, lie=None):
    """Something that lies on one mountain and sinks into the others: corners in metres, along its way (x), up and across, larger than life.
    lie: from where to where along its way it rests on the ground and leans as that does."""
    a, k = np.radians(yaw), grow / LIFE
    ax, az = m.wind.turn(wx, wz)
    way, off = np.cos(a) * ax - np.sin(a) * az, np.sin(a) * ax + np.cos(a) * az
    x, y = (float(v[0]) for v in m.wind.on(wx, wz))
    c = [(x + (way[0] * p[0] + off[0] * p[2]) * k, p[1] * k, y + (way[1] * p[0] + off[1] * p[2]) * k) for p in corners]
    out = np.hypot([q[0] for q in c], [q[2] for q in c]).max()
    assert out < MR, (m.name, "reaches over the rim", out)
    foot = ground(there, x, y)
    if lie:
        g0, g1 = (ground(there, x + way[0] * s * k, y + way[1] * s * k) for s in lie)
        tilt = (g1 - g0) / (lie[1] - lie[0])
        c, foot = [(q[0], q[1] + tilt * p[0], q[2]) for q, p in zip(c, corners)], g0 - tilt * lie[0]
    top = max(q[1] for q in c)
    low = [foot if q == there else under(q, c, top) for q in range(MAPS)]
    mid = np.mean(c, 0)
    for f in faces:
        q = np.array([c[i] for i in f])
        out = np.cross(q[1] - q[0], q[2] - q[0]) @ (q.mean(0) - mid) > 0
        solid(c, [f if out else f[::-1]], colour, *low)


def crate(x0, x1, y0, y1, wide, tip=1.0):
    """A box, or with tip under 1 one that narrows towards its front."""
    q = [(x0, -wide), (x1, -wide * tip), (x1, wide * tip), (x0, wide)]
    return [(x, y, z) for y in (y0, y1) for x, z in q], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]]


for there, m in MOUNT.items():
    for x, z0, yaw, long, fast in m.trains():  # the engine ahead, its wagons with snow on their roofs behind
        long, a = long * 1.4, np.radians(yaw)

        def car(e0, e1, *parts):
            """One car of it, where the track lies under its middle."""
            mid, half = (e0 + e1) / 2, (e1 - e0) / 2
            for (s0, s1, y0, y1, wide), col in parts:
                far = mid * 1.5 * m.sc / LIFE
                thing(m, there, x + np.cos(a) * far, z0 - np.sin(a) * far, yaw, *crate(s0 - mid, s1 - mid, y0, y1, wide), col, lie=(-half, half))
        car(long * .3, long * .5, ((long * .3, long * .5, 0, 13, 6), "iron"), ((long * .43, long * .46, 13, 19, 2), "iron"))
        for k in range(3):
            e = long * (.27 - .26 * k)
            car(e - long * .24, e, ((e - long * .24, e, 0, 11, 5.5), "red" if fast else "wall"), ((e - long * .24, e, 11, 13, 6), "roof"))
    ship = [np.array(q["points"]) for q in m.course.get("decks", []) if q["id"] == "ship_deck"]
    if ship:  # the ship the race goes through, bow down the slope
        x, _, z0 = (ship[0][0] + ship[0][-1]) / 2
        yaw = -np.degrees(np.arctan2(ship[0][-1][2] - ship[0][0][2], ship[0][-1][0] - ship[0][0][0]))
        for box, col in ((crate(-70, 40, -8, 20, 17), "hull"), (crate(40, 78, -8, 22, 17, .12), "hull"), (crate(-70, -44, 20, 36, 16), "hull"), (crate(-71.5, -70, 22, 33, 12), "lit"), (crate(-68, -46, 36, 38, 16), "roof"), (crate(-42, 40, 20, 21.5, 14), "roof"), (crate(-20, -17, 20, 84, 1.8), "pole"), (crate(20, 23, 20, 76, 1.8), "pole"), (crate(-19.5, -17.5, 58, 61, 20), "pole"), (crate(20.5, 22.5, 52, 55, 18), "pole")):
            thing(m, there, float(x), float(z0), yaw, *box, col, grow=1.7, lie=(-60, 65))


def cone(x, z0, y0, y1, r0, r1, n=8, squash=1.0):
    """A round thing on end, or a dome's belt: two rings of corners and a lid."""
    a = np.arange(n) / n * 2 * np.pi
    q = [(x + np.cos(t) * r, y, z0 + np.sin(t) * r * squash) for y, r in ((y0, r0), (y1, r1)) for t in a]
    return q, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [list(range(n, 2 * n))]


for there, m in MOUNT.items():
    x0, x1 = (float(m.line[k][0]) for k in (0, -1))
    if m.name == "Fair":  # the giant wheel, lit, and the big top at the end
        w = RT.read("Fair", "movers.json", {})["Wheel"]["at"]
        n, r = 14, 52
        for i in range(n):
            a, b = (np.pi * 2 * (i + k) / n for k in (0, 1))
            q = [(np.cos(t) * s, 6 + r + np.sin(t) * s, side) for side in (-2.5, 2.5) for t, s in ((a, r - 5), (a, r), (b, r), (b, r - 5))]
            thing(m, there, w[0], w[2], 0, q, [[0, 1, 2, 3], [4, 5, 6, 7], [1, 2, 6, 5], [0, 3, 7, 4]], "lit" if i % 2 else "red", grow=2.2)
        for a in np.arange(4) * np.pi / 4:
            c, s = np.cos(a) * r, np.sin(a) * r
            thing(m, there, w[0], w[2], 0, [(-c - s * .02, 6 + r - s + c * .02, 0), (c - s * .02, 6 + r + s + c * .02, 0), (c + s * .02, 6 + r + s - c * .02, 0), (-c + s * .02, 6 + r - s - c * .02, 0)], [[0, 1, 2, 3], [3, 2, 1, 0]], "pole", grow=2.2)
        for q, col in ((cone(0, 0, -4, 16, 44, 42, 10), "red"), (cone(0, 0, 16, 46, 48, 5, 10), "roof"), (cone(0, 0, 46, 60, 2, 1, 4), "lit")):
            thing(m, there, x1, m.finish + 90 * m.sc / LIFE, 0, *q, col, grow=1.6)
    if m.name == "Moon":  # the glass hut at the start and the rocket at the end
        for y0, y1, r0, r1 in ((-4, 14, 34, 31), (14, 26, 31, 20), (26, 32, 20, 5)):
            thing(m, there, x0, m.start - 72 * m.sc / LIFE, 0, *cone(0, 0, y0, y1, r0, r1, 10), "glass", grow=1.6)
        for q, yaw, col in ((cone(0, 0, -2, 42, 8, 8), 0, "roof"), (cone(0, 0, 42, 60, 8, 1), 0, "red"), *((crate(6, 17, -2, 14, 1.2, .5), a * 120, "red") for a in range(3))):
            thing(m, there, x1 + 95 * m.sc / LIFE, m.finish - 185 * m.sc / LIFE, yaw, *q, col, grow=2.0)
for there, m in MOUNT.items():
    if m.houses:
        z = np.arange(m.start, m.finish, 10.0)
        x, y = m.wind.on(np.interp(z, m.line[:, 2], m.line[:, 0]) if np.ndim(m.line) == 2 else z, z)
        m.shown = np.stack([x, [ground(there, *q) + .003 for q in zip(x, y)], y], 1)
        m.houses = [(*q[:5], below(there, m, *q)) for q in m.houses]
        m.houses = [q for k, q in enumerate(m.houses) if q[5] and block(there, *q, k % 4)]
        print(m.name, "houses on the table", len(m.houses))
m = MOUNT[0]
one = lambda wx, wz: tuple(float(v[0]) for v in m.wind.on(wx, wz))  # noqa: E731
house(*one(m.line[0][0], m.start - 55), 0, .022)  # behind the start's yellow dot
homes = [(z0, u if abs(u) > 20 else (-1) ** k * 36, a) for k, (z0, u, a) in enumerate(m.course["houses"][:12])]  # beside the red line, those too that one rides over
for name, *where in (("The Water Mill", (.5, 40)), ("The High Alm", (.3, 44), (.5, -46), (.7, 40)), ("Lantern Road", (.2, 40), (.5, -40), (.8, 42))):
    q = m.part(name)
    homes += [(q[0] + (q[1] - q[0]) * f, u, 9 * (-1) ** k) for k, (f, u) in enumerate(where)] if q else []
homes += [(m.finish + a, u, 0) for a, u in ((-90, 46), (-50, -46), (-5, 48), (30, -40), (62, 14))]  # the village itself
for z0, u, a in homes:
    x0 = float(VC.centre(z0)) + u
    across, _ = m.wind.turn(x0, z0)
    house(*one(x0, z0), a + np.degrees(np.arctan2(-across[1], across[0])) + 180, .0095)
for there, m in MOUNT.items():
    for q in m.course["gates"][::2 if len(m.course["gates"]) > 22 else 1]:
        flag(*(float(v[0]) for v in m.wind.on(q["position"][0], q["position"][2])), there)
V, F = np.array(V, np.float32), np.array(F, np.int32)
(WORK / "TableMap.bin").write_bytes(struct.pack("<3i", len(V), len(F), MAPS) + V.tobytes() + F.tobytes())
print("whole mesh", V.shape, F.shape, "highest", [round(float(V[:, k].max()), 3) for k in [1] + [8 + 3 * q for q in range(MAPS - 1)]])

# the picture: row 0 of an image is the top, which is the side towards the door
third, water = TT.paint(S)
third = np.ascontiguousarray(third[::-1])
water = (water[::-1] * 255).astype(np.uint8)


def draw_run(img, xs, ys, line=True):
    """The way down, straight from the course: a red line edged in white, a yellow start and a white finish. Without a track only the two ends."""
    big = cv2.resize(img, (S * 2, S * 2), interpolation=cv2.INTER_CUBIC)
    p = np.int32(np.round(np.stack([(xs + MR) / (2 * MR), (MR - ys) / (2 * MR)], 1) * S * 2 * 16))
    for col, wide in (((255, 255, 255), 11), ((222, 24, 30), 7)) if line else ():
        cv2.polylines(big, [p.reshape(-1, 1, 2)], False, col, wide, cv2.LINE_AA, 4)
    for q, col in ((p[0], (255, 200, 30)), (p[-1], (255, 255, 255))):
        cv2.circle(big, tuple(int(v) for v in q), 13 * 16, (60, 14, 16), -1, cv2.LINE_AA, 4)
        cv2.circle(big, tuple(int(v) for v in q), 9 * 16, col, -1, cv2.LINE_AA, 4)
    return cv2.resize(big, (S, S), interpolation=cv2.INTER_AREA)


ends = np.array(TT.COURSE["line"])[[1, -1]]
cells = []
for k in range(MAPS):
    if k == 2:
        cells.append([draw_run(third, *TT.SPOT(ends[:, 0], ends[:, 2]), line=False), water])
        continue
    m = MOUNT[k]
    img, lit = m.paint(S)
    m.known.clear()
    cells.append([draw_run(np.ascontiguousarray(img[::-1]), *m.wind.on(m.line[:, 0], m.line[:, 2])), (lit[::-1] * 255).astype(np.uint8)])
# four walls with their windows, some of them lit
rng = np.random.default_rng(3)
n = round(TILE * S)
for k, (wall, pane, wide, tall) in enumerate((((128, 62, 46), (38, 44, 58), 6, 8), ((176, 160, 136), (44, 52, 66), 6, 8), ((86, 112, 132), (40, 62, 82), 4, 6), ((146, 144, 142), (46, 52, 62), 8, 7))):
    tile, on = np.full((n, n, 3), wall, np.uint8), np.zeros((n, n), np.uint8)
    for a in range(2, n - tall + 2, tall):
        for b in range(1, n - wide + 2, wide):
            hot = rng.random() < .24
            tile[a:a + tall - 3, b:b + wide - 2] = (255, 190, 96) if hot else pane
            on[a:a + tall - 3, b:b + wide - 2] = 255 if hot else 0
    for img, lit in cells:
        img[S - n * (k // 2 + 1):S - n * (k // 2), S - n * (k % 2 + 1):S - n * (k % 2)] = tile
        lit[S - n * (k // 2 + 1):S - n * (k // 2), S - n * (k % 2 + 1):S - n * (k % 2)] = on
for k, (u, v) in SWATCH.items():
    x0, x1, y0, y1 = (int(q * S) for q in (u - .014, u + .014, 1 - v - .014, 1 - v + .014))
    for img, lit in cells:
        img[max(y0, 0):y1, max(x0, 0):x1] = COL[k]
        lit[max(y0, 0):y1, max(x0, 0):x1] = 0
cells = [np.dstack(q) for q in cells]
cells += [cells[0] * 0] * (-len(cells) % ROW)
sheet = np.concatenate([np.concatenate(cells[k:k + ROW], 1) for k in range(0, len(cells), ROW)], 0)
sheet = cv2.resize(sheet, (4096, 2048), interpolation=cv2.INTER_AREA)
Image.fromarray(sheet, "RGBA").save(OUT / "TableMap.png")

# the names, painted on the plate; they roll like a drum
w, h = 768, 192
name = Image.new("RGB", (w, h * len(NAMES)), (17, 22, 36))
d = ImageDraw.Draw(name)
font = lambda s: ImageFont.truetype(str(ROOT / "Assets/ThirdParty/Anton/Anton.ttf"), s)  # noqa: E731
for i, n in enumerate(NAMES):
    d.text((w / 2, h * i + 73), n, font=font(102), fill=(255, 236, 190), anchor="mm")
    d.text((w / 2, h * i + 159), f"MOUNTAIN  {i + 1} / {len(NAMES)}", font=font(33), fill=(255, 176, 64), anchor="mm")
name.resize((1024, 2048), Image.LANCZOS).save(OUT / "TableName.png")  # only powers of two are compressed
