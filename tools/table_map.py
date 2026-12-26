"""The mountains on the hut's map table as one mesh that turns from one into another: every corner knows its height on all of them.
python tools/table_map.py      writes output/hub/map/TableMap.bin (HutBuild.Table makes the mesh of it, and the picture of its heights), and in Assets/Alpspace/Hub/Textures
TableMap.png (a square each, five in a row from the upper left, squeezed to 4096 x 2048: only powers of two are compressed; what glows, lava, water or windows, in alpha) and TableName.png (their names, one under the other)"""
import json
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
import ember_table as ET  # noqa: E402
import hub_tex as HT  # noqa: E402
import run_table as RT  # noqa: E402
from table_wind import Wind  # noqa: E402
import thaw_table as TT  # noqa: E402
import village_course as VC  # noqa: E402

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "Assets/Alpspace/Hub/Textures"
WORK = ROOT / "output/hub/map"
WORK.mkdir(parents=True, exist_ok=True)
MR, N, S = 1.10, 560, 1024
NAMES = ["VILLAGE RUN", "EMBER BOWL", "FIRST THAW", "WHITEOUT CITY", "RUNAWAY EXPRESS", "FROZEN WAVE", "BLACK ABYSS", "MIDNIGHT FAIR", "DRAGON'S REST", "MOON DROP"]  # in the order of the page's mountains
RUNS = [RT.Run(n) for n in ("City", "Rails", "Wave", "Abyss", "Fair", "Dragon", "Moon")]  # those after First Thaw
MAPS, ROW = len(NAMES), 5
assert MAPS == 3 + len(RUNS) and re.search(r"#define MAPS (\d+)", (ROOT / "Assets/Alpspace/Shaders/AlpTableMap.shader").read_text(encoding="utf-8"))[1] == str(MAPS)
g = (np.arange(N) + .5) / N * 2 * MR - MR
X, Y = np.meshgrid(g, g)  # x to the right, y towards the door
RAD = np.hypot(X, Y)

# heights, both level at the rim
kept = {}
HT.put = lambda name, c, a: kept.update({name: c})
HT.R["mount"] = dict(HT.R["mount"], w=S, h=S)
HT.mount()
z = np.load(ROOT / "output/hub/corner/table_model.npz")
village = ndi.gaussian_filter(z["h"], .7)
ember = ET.height(X / MR * ET.R, Y / MR * ET.R) * MR / ET.R
thaw = TT.height(X, Y)
course = json.loads((ROOT / "Assets/Alpspace/Village/course.json").read_text(encoding="utf-8"))
WIND = [Wind("Village", float(z["scale"]), float(z["top"]), (course["start"], course["finish"])), Wind("Ember", ET.SC, ET.TOP, (ET.COURSE["start"], ET.COURSE["finish"])), Wind("Thaw", 1, 0, (0, 1)),
        *(Wind(m.name, m.sc, m.top, (m.course["start"], m.course["finish"])) for m in RUNS)]
edge = np.clip((1.095 - RAD) / .05, 0, 1)
edge = edge * edge * (3 - 2 * edge)
H = [h * edge + .006 * (1 - edge) for h in (w.picture(np.float32(h)).astype(float) for w, h in zip(WIND, (village, ember, thaw, *(m.height(X, Y) for m in RUNS))))]


def at(h, x, y):
    x, y = (np.atleast_1d(np.asarray(q, float)) for q in (x, y))
    q = ndi.map_coordinates(h, [(y + MR) / (2 * MR) * N - .5, (x + MR) / (2 * MR) * N - .5], order=1, mode="nearest")
    return q if len(q) > 1 else float(q[0])


# corners where any mountain needs them most
ring = np.linspace(0, 2 * np.pi, 72, endpoint=False)
P = np.concatenate([np.stack([np.cos(ring), np.sin(ring)], 1) * MR, [[0, 0]], np.stack([np.cos(ring[::4] + .1), np.sin(ring[::4] + .1)], 1) * .6])
inside = RAD < MR - .02
Q = np.stack([X[inside], Y[inside]], 1)
truth = [h[inside] for h in H]
for turn in range(60):
    tri = Delaunay(P)
    s = tri.find_simplex(Q)
    T = tri.transform[s]
    b = np.einsum("nij,nj->ni", T[:, :2], Q - T[:, 2])
    b = np.concatenate([b, 1 - b.sum(1, keepdims=True)], 1)
    err = np.max([np.abs((at(h, *P.T)[tri.simplices[s]] * b).sum(1) - t) for h, t in zip(H, truth)], 0)
    e = np.zeros((N, N), np.float32)
    e[inside] = err
    peaks = (e == ndi.maximum_filter(e, 9)) & (e > 0)
    j, i = np.nonzero(peaks)
    o = np.argsort(-e[j, i])[: min(110, 6400 - len(P))]
    if not len(o):
        break
    P = np.concatenate([P, np.stack([g[i[o]], g[j[o]]], 1)])
tri = Delaunay(P).simplices
a, b, c = P[tri[:, 0]], P[tri[:, 1]], P[tri[:, 2]]
cross = (b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0]
tri = tri[np.abs(cross) > 1e-7]
cross = cross[np.abs(cross) > 1e-7]
tri[cross > 0] = tri[cross > 0][:, ::-1]  # seen from above, clockwise as Unity wants it
print("corners", len(P), "triangles", len(tri), "worst miss mm", round(float(err.max()) * 1000, 1))


def normals(h):
    dy, dx = np.gradient(ndi.gaussian_filter(h, 1.5), g[1] - g[0])
    n = np.stack([-at(dx, *P.T), np.ones(len(P)), -at(dy, *P.T)], 1)
    return n / np.linalg.norm(n, axis=1, keepdims=True)


high, lean = [at(h, *P.T) for h in H], [normals(h) for h in H]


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


def house(x, y, turn, s):
    r = np.radians(turn)
    spin = lambda p: (x + (p[0] * np.cos(r) + p[2] * np.sin(r)) * s, p[1] * s, y + (-p[0] * np.sin(r) + p[2] * np.cos(r)) * s)  # noqa: E731
    low = [float(at(h, x, y)) - (0 if k == 0 else .06 if k == 1 else .30) for k, h in enumerate(H)]
    box = [spin((i * .5, h, k * .7)) for h in (-.3, .55) for i, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    solid(box, [[0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], "wall", *low)
    top = [spin(p) for p in ((-.65, .45, -.85), (0, 1.05, -.85), (.65, .45, -.85), (-.65, .45, .85), (0, 1.05, .85), (.65, .45, .85))]
    solid(top, [[0, 3, 4, 1], [1, 4, 5, 2], [0, 1, 2], [5, 4, 3]], "roof", *low)


def flag(x, y, there):
    low = [float(at(h, x, y)) - (0 if k == there else .07) for k, h in enumerate(H)]
    w = .0013
    solid([(x - w, 0, y), (x - w, .042, y), (x + w, .042, y), (x + w, 0, y)], [[0, 1, 2, 3], [3, 2, 1, 0]], "pole", *low)
    solid([(x, .026, y), (x, .042, y), (x + .022, .034, y)], [[0, 1, 2], [2, 1, 0]], "flag", *low)


# the city's houses: a box with a white roof, its walls from four little pictures in the picture's lower right corner
TILE = 72 / S


def block(m, there, wx, wz, w, l, turn, tall, kind):
    q = cv2.boxPoints(((wx, wz), (w, l), turn))
    x, y = WIND[there].on(*m.spot(q[:, 0], q[:, 1]))
    if np.hypot(x, y).max() > MR * .93:
        return 0
    foot = [float(at(h, x.mean(), y.mean())) for h in H]
    low = [f if k == there else min(f - .16, -.01) for k, f in enumerate(foot)]
    up = tall / m.sc * 1.25
    c = [(x[i], b, y[i]) for b in (-.02, up) for i in range(4)]
    u0, v0 = 1 - TILE * (1 + kind % 2) + .003, TILE * (kind // 2) + .003
    t = TILE - .006
    vs = min(1, tall / 60)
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


def thing(m, there, wx, wz, yaw, corners, faces, colour, drop=.10):
    """Something that lies on one mountain and sinks into the others: corners in metres, along its way (x), up and across, larger than life."""
    sx, sy = (float(v) for v in m.spot(wx, wz))
    a, k = np.radians(yaw), 1 / m.sc
    way, off = np.array([np.cos(a), -np.sin(a)]), np.array([np.sin(a), np.cos(a)])
    o = np.array([float(v) for v in m.spot(0, 0)])
    turn = lambda p: np.array([float(v) for v in m.spot(*(way * p[0] + off * p[2]))]) - o  # noqa: E731
    c = [(float(u[0]), p[1] * k, float(w[0])) for p in corners for u, w in [WIND[there].on(sx + turn(p)[0], sy + turn(p)[1])]]
    x, y = (float(v[0]) for v in WIND[there].on(sx, sy))
    foot = [float(at(h, x, y)) for h in H]
    low = [f if q == there else min(f - drop, -.02) for q, f in enumerate(foot)]
    mid = np.mean(c, 0)
    for f in faces:
        q = np.array([c[i] for i in f])
        out = np.cross(q[1] - q[0], q[2] - q[0]) @ (q.mean(0) - mid) > 0
        solid(c, [f if out else f[::-1]], colour, *low)


def crate(x0, x1, y0, y1, wide, tip=1.0):
    """A box, or with tip under 1 one that narrows towards its front."""
    q = [(x0, -wide), (x1, -wide * tip), (x1, wide * tip), (x0, wide)]
    return [(x, y, z) for y in (y0, y1) for x, z in q], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]]


for there, m in enumerate(RUNS, 3):
    for x, z0, a, long, fast, _ in ((*t[:3], t[3] * 1.4, *t[4:]) for t in m.trains()):  # the engine ahead, its wagons with snow on their roofs behind
        yaw, n = np.degrees(a), 4
        thing(m, there, x, z0, yaw, *crate(long * .3, long * .5, 1, 13, 6), "iron")
        thing(m, there, x, z0, yaw, *crate(long * .43, long * .46, 13, 19, 2), "iron")
        for k in range(n):
            e = long * (.27 - .2 * k)
            thing(m, there, x, z0, yaw, *crate(e - long * .18, e, 2, 11, 5.5), "red" if fast else "wall")
            thing(m, there, x, z0, yaw, *crate(e - long * .18, e, 11, 13, 6), "roof")
    if m.name == "Wave":  # the ship the race goes through, bow down the slope
        x, _ = np.array(next(d for d in m.course["decks"] if d["id"] == "ship_deck")["points"])[:, [0, 2]].mean(0)
        for box, col in ((crate(-70, 40, -8, 20, 17), "hull"), (crate(40, 78, -8, 22, 17, .12), "hull"), (crate(-70, -44, 20, 36, 16), "hull"), (crate(-71.5, -70, 22, 33, 12), "lit"), (crate(-68, -46, 36, 38, 16), "roof"), (crate(-42, 40, 20, 21.5, 14), "roof"), (crate(-20, -17, 20, 84, 1.8), "pole"), (crate(20, 23, 20, 76, 1.8), "pole"), (crate(-19.5, -17.5, 58, 61, 20), "pole"), (crate(20.5, 22.5, 52, 55, 18), "pole")):
            thing(m, there, float(x), 826.0, -90, *box, col, drop=.16)
def cone(x, z0, y0, y1, r0, r1, n=8, squash=1.0):
    """A round thing on end, or a dome's belt: two rings of corners and a lid."""
    a = np.arange(n) / n * 2 * np.pi
    q = [(x + np.cos(t) * r, y, z0 + np.sin(t) * r * squash) for y, r in ((y0, r0), (y1, r1)) for t in a]
    return q, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [list(range(n, 2 * n))]


for there, m in enumerate(RUNS, 3):
    if m.name == "Fair":  # the giant wheel, lit, and the big top at the end
        w = json.loads((ROOT / "Assets/Alpspace/Fair/movers.json").read_text(encoding="utf-8"))["Wheel"]["at"]
        n, r = 14, 52
        for i in range(n):
            a, b = (np.pi * 2 * (i + k) / n for k in (0, 1))
            q = [(np.cos(t) * s, 6 + r + np.sin(t) * s, side) for side in (-2.5, 2.5) for t, s in ((a, r - 5), (a, r), (b, r), (b, r - 5))]
            thing(m, there, w[0], w[2], 0, q, [[0, 1, 2, 3], [4, 5, 6, 7], [1, 2, 6, 5], [0, 3, 7, 4]], "lit" if i % 2 else "red", drop=.2)
        for a in np.arange(4) * np.pi / 4:
            c, s = np.cos(a) * r, np.sin(a) * r
            thing(m, there, w[0], w[2], 0, [(-c - s * .02, 6 + r - s + c * .02, 0), (c - s * .02, 6 + r + s + c * .02, 0), (c + s * .02, 6 + r + s - c * .02, 0), (-c + s * .02, 6 + r - s - c * .02, 0)], [[0, 1, 2, 3], [3, 2, 1, 0]], "pole", drop=.2)
        x, z1 = (float(v) for v in m.line[-1][[0, 2]])
        thing(m, there, x, z1 - 60, 0, *cone(0, 0, -4, 16, 44, 42, 10), "red", drop=.2)
        thing(m, there, x, z1 - 60, 0, *cone(0, 0, 16, 46, 48, 5, 10), "roof", drop=.2)
        thing(m, there, x, z1 - 60, 0, *cone(0, 0, 46, 60, 2, 1, 4), "lit", drop=.2)
    if m.name == "Moon":  # the glass hut at the start and the rocket at the end
        x, z1 = (float(v) for v in m.line[0][[0, 2]])
        for y0, y1, r0, r1 in ((-4, 14, 34, 31), (14, 26, 31, 20), (26, 32, 20, 5)):
            thing(m, there, x, z1 - 46, 0, *cone(0, 0, y0, y1, r0, r1, 10), "glass", drop=.2)
        thing(m, there, 88, 1600, 0, *cone(0, 0, -2, 42, 8, 8), "roof", drop=.2)
        thing(m, there, 88, 1600, 0, *cone(0, 0, 42, 60, 8, 1), "red", drop=.2)
        for a in range(3):
            thing(m, there, 88, 1600, a * 120, *crate(6, 17, -2, 14, 1.2, .5), "red", drop=.2)
for there, m in enumerate(RUNS, 3):
    print(m.name, "houses on the table", sum(block(m, there, *q, k % 4) for k, q in enumerate(m.houses)))
sc, top = float(z["scale"]), float(z["top"])
spot = lambda wx, wz: (-wx / sc, top - wz / sc)  # noqa: E731
one = lambda k, p: tuple(float(v[0]) for v in WIND[k].on(*p))  # noqa: E731
house(*one(0, spot(0, -38)), 0, .026)  # behind the start's yellow dot
for q in course["houses"][:12]:
    house(*one(0, spot(float(VC.centre(q[0])) + q[1], q[0])), q[2], .0125)  # beside the red line, as on the mountain
for q in course["gates"][::2]:
    flag(*one(0, spot(q["position"][0], q["position"][2])), 0)
for q in ET.COURSE["gates"][::2]:
    flag(*one(1, ET.SPOT(q["position"][0], q["position"][2])), 1)
for there, m in enumerate(RUNS, 3):
    for q in m.course["gates"]:
        flag(*one(there, m.spot(q["position"][0], q["position"][2])), there)
V, F = np.array(V, np.float32), np.array(F, np.int32)
(WORK / "TableMap.bin").write_bytes(struct.pack("<3i", len(V), len(F), MAPS) + V.tobytes() + F.tobytes())
print("whole mesh", V.shape, F.shape, "highest", [round(float(V[:, k].max()), 3) for k in [1] + [8 + 3 * q for q in range(MAPS - 1)]])

# the picture: row 0 of an image is the top, which is the side towards the door
light = lambda h: cv2.resize(np.clip(1 + sum(k * d for k, d in zip((-.25, .35), np.gradient(h, g[1] - g[0]))), .66, 1.16).astype(np.float32), (S, S), interpolation=cv2.INTER_CUBIC)  # noqa: E731
left = WIND[0].picture(np.float32(np.clip(kept["mount"], 0, 1))[::-1].copy())[::-1]  # linear, already with its top row up
left = (np.clip(HT.enc(np.clip(left * light(H[0])[::-1, :, None] ** 1.6, 0, 1)), 0, 1) * 255 + .5).astype(np.uint8)
pic, lava = (WIND[1].picture(q) for q in ET.paint())
right = cv2.resize(pic[::-1], (S, S), interpolation=cv2.INTER_AREA)
glow = (cv2.resize(lava[::-1].astype(np.float32), (S, S), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8)


third, water = TT.paint(S)
third = np.ascontiguousarray(third[::-1])
water = (water[::-1] * 255).astype(np.uint8)


def draw_run(img, xs, ys, line=True):
    """The way down, straight from the course: a red line edged in white, a yellow start and a white finish. Without a track only the two ends."""
    big = cv2.resize(img, (S * 2, S * 2), interpolation=cv2.INTER_CUBIC)
    p = np.int32(np.round(np.stack([(xs + MR) / (2 * MR), (MR - ys) / (2 * MR)], 1) * S * 2 * 16))
    for col, wide in (((255, 255, 255), 15), ((222, 24, 30), 9)) if line else ():
        cv2.polylines(big, [p.reshape(-1, 1, 2)], False, col, wide, cv2.LINE_AA, 4)
    for q, col in ((p[0], (255, 200, 30)), (p[-1], (255, 255, 255))):
        cv2.circle(big, tuple(int(v) for v in q), 15 * 16, (60, 14, 16), -1, cv2.LINE_AA, 4)
        cv2.circle(big, tuple(int(v) for v in q), 11 * 16, col, -1, cv2.LINE_AA, 4)
    return cv2.resize(big, (S, S), interpolation=cv2.INTER_AREA)


run = np.array(course["line"])
run = run[(run[:, 2] >= course["start"]) & (run[:, 2] <= course["finish"])]
left = draw_run(np.ascontiguousarray(left), *WIND[0].on(*spot(run[:, 0], run[:, 2])))
right = draw_run(np.ascontiguousarray(right), *WIND[1].on(*ET.SPOT(*ET.LINE.T)))
ends = np.array(TT.COURSE["line"])[[1, -1]]
third = draw_run(third, *TT.SPOT(ends[:, 0], ends[:, 2]), line=False)
rest = []
for w, m in zip(WIND[3:], RUNS):
    img, lit = (w.picture(q) for q in m.paint(S))
    rest.append([draw_run(np.ascontiguousarray(img[::-1]), *w.on(*m.spot(m.line[:, 0], m.line[:, 2]))), (lit[::-1] * 255).astype(np.uint8)])
cells = [[left, np.zeros((S, S), np.uint8)], [right, glow], [third, water], *rest]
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
