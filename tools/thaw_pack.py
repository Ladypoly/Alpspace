"""First Thaw: the last step before Unity. Merges the rocks into pieces of land at three finenesses with their light in the vertex colours, gives every tree its light,
builds the colliders of rocks and trunks, picks the course line out of hundreds of test rides and writes course.json. After thaw_maps.py and thaw_ride.py."""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / "slopes"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import first_thaw as ft
from first_thaw import CELL, LAKE, OUT, SUN, X0, Z0, sample, smooth
from scipy.ndimage import gaussian_filter, map_coordinates
from thaw_maps import SKYLIGHT, SUNLIGHT, TX, TZ
from thaw_scatter_io import PIECE, blob, rot, wound

g, m = ft.load(), np.load(OUT / "maps.npz")
h = g["h"]
at = lambda a, x, z: map_coordinates(a, [(np.asarray(z) - Z0) / TZ - .5, (np.asarray(x) - X0) / TX - .5], order=1, mode="nearest")
sun, ao, snow = m["sun"], m["ao"], m["snow"]
rocks = json.load(open(OUT / "bin/rocks.json"))
import practice_clear; rocks = practice_clear.rocks(rocks)  # room for the trick ramp
for r in rocks:  # the blocks of the glacier are the tops of ice arches: only their backs look out of the snow, no gate anywhere
    if r["n"].startswith("ice"):
        r["s"] = [q * k for q, k in zip(r["s"], (.85, 1.35, 1.3))]
        r["p"][1] -= 23 * r["s"][1] * .60
FAR = 1.5  # ALP_FARLIGHT


def corners(name, tag):
    """The piece with one vertex for every place and picture point."""
    v, f, uv = PIECE[name + tag + "_v"], PIECE[name + tag + "_f"], PIECE[name + tag + "_uv"]
    q = np.concatenate([f.reshape(-1, 1).astype(float), np.round(uv.reshape(-1, 2), 4)], 1)
    u, i = np.unique(q, axis=0, return_inverse=True)
    f = i.reshape(-1, 3)
    n = np.cross(v[PIECE[name + tag + "_f"][:, 1]] - v[PIECE[name + tag + "_f"][:, 0]], v[PIECE[name + tag + "_f"][:, 2]] - v[PIECE[name + tag + "_f"][:, 0]])
    mid = v[PIECE[name + tag + "_f"]].mean(1) - (v.min(0) + v.max(0)) / 2
    if (n * mid).sum() < 0:
        f, n = f[:, ::-1], -n
    smoothed = np.zeros_like(v)
    for k in range(3):
        np.add.at(smoothed, PIECE[name + tag + "_f"][:, k], n)
    smoothed /= np.linalg.norm(smoothed, axis=1, keepdims=True) + 1e-9
    j = u[:, 0].astype(int)
    return v[j], smoothed[j], u[:, 1:], f


CORNERS = {(n, t): corners(n, t) for n in {r["n"] for r in rocks} for t in ("", "_far", "_dist")}
levels = {"near": (64, ""), "mid": (128, "_far"), "dist": (256, "_dist")}
total = {}
for level, (size, tag) in levels.items():
    cells = {}
    for r in rocks:
        small = r["n"].startswith("boulder")
        if level == "dist" and small or level == "mid" and small and max(r["s"]) < .5:
            continue
        x, y, z = r["p"]
        t = "_far" if level == "near" and small and max(r["s"]) < .8 else tag
        v, n, uv, f = CORNERS[r["n"], t]
        R, s = rot(r["yaw"]), np.array(r["s"])
        w = v * s @ R.T + [x, y, z]
        n = n / s @ R.T
        n /= np.linalg.norm(n, axis=1, keepdims=True)
        ground = sample(h, w[:, 0], w[:, 2])
        off = 6 + np.ptp(w[:, 1]) * .3
        lit = float(at(sun, [x + SUN[0] * off], [z + SUN[2] * off])[0])
        around = np.minimum(at(ao, w[:, 0] + n[:, 0] * 2.5, w[:, 2] + n[:, 2] * 2.5) + .1, 1)
        up = np.clip((w[:, 1] - ground) / 2.2, 0, 1)
        white = at(snow, w[:, 0] + n[:, 0] * 2, w[:, 2] + n[:, 2] * 2)
        white = white * smooth(-1300, -1250, np.array([y]))  # no snow on the stones of the meadow
        light = (np.clip(n @ SUN, 0, 1) * lit)[:, None] * SUNLIGHT + ((.62 + .38 * n[:, 1]) * around * (.55 + .45 * up))[:, None] * SKYLIGHT * 1.25
        light = light + (lit * .20 * white * (.5 - .5 * n[:, 1]) + lit * .05)[:, None] * SUNLIGHT  # sunny snow throws light back up
        drift = np.clip(np.maximum(1 - (w[:, 1] - ground) / (2.6 if r["n"] in ("tower", "spire") else .55), smooth(.70, .97, n[:, 1]) * .8 * (float(smooth(-1130, -1030, np.array([y]))[0]))), 0, 1) * smooth(.3, .7, white) if not r["n"].startswith("ice") else np.zeros(len(w))
        if r["n"].startswith("cliff") and math.hypot(x, z) < 150:  # the wall under the hut: bare rock, snow only on its ledges
            drift = smooth(.84, .985, n[:, 1]) * .8
        c, sn = math.cos(math.radians(r["yaw"])), math.sin(math.radians(r["yaw"]))
        cells.setdefault((int(x // size), int(z // size)), []).append((w, n, uv, np.concatenate([np.clip(light / FAR, 0, 1), drift[:, None]], 1), np.tile([c, sn, 1.0 if small else 0.0, 0], (len(w), 1)), np.tile([x, z], (len(w), 1)), f))
    head, arrays = [], []
    for (a, b), ps in sorted(cells.items()):
        k = np.cumsum([0] + [len(p[0]) for p in ps])
        mid = np.array([(a + .5) * size, 0, (b + .5) * size])
        V = np.concatenate([p[0] for p in ps])
        mid[1] = round(float(V[:, 1].mean()))
        head.append([*mid, size, a, b])
        arrays += [np.float32(V - mid), np.float32(np.concatenate([p[1] for p in ps])), np.float32(np.concatenate([p[2] for p in ps])), np.float32(np.concatenate([p[3] for p in ps])),
                   np.float32(np.concatenate([p[4] for p in ps])), np.float32(np.concatenate([p[5] for p in ps]) - mid[[0, 2]]), np.int32(np.concatenate([p[6] + o for p, o in zip(ps, k)]))]
    blob(OUT / f"bin/rocks_{level}.bin", np.float32(head), *arrays)
    total[level] = (len(head), sum(len(a) for a in arrays[6::7]), sum(len(a) for a in arrays[0::7]), max(len(a) for a in arrays[6::7]))
print("rocks: chunks, triangles, vertices, most in one chunk", total)

# --- trees: their light goes into the number that says what stands there
T = np.fromfile(OUT / "bin/treelist.bin", np.float32, offset=8).reshape(-1, 6)
pic = np.fromfile(OUT / "bin/trees.bin", np.uint8, offset=8).reshape(310, 220, 4).copy()
row, col = np.nonzero(pic[..., 3])
light = np.clip(at(sun, T[:, 0] + SUN[0] * 7, T[:, 2] + SUN[2] * 7), 0, 1)
pic[row, col, 3] = 1 + (T[:, 4] > 0) * 120 + np.round(light * 118).astype(int)
blob(OUT / "bin/treepic.bin", pic.reshape(310, -1))
blob(OUT / "bin/treeput.bin", np.float32(np.concatenate([T, light[:, None], ((row * 7 + col * 3) % 4)[:, None]], 1)))

Th = np.fromfile(OUT / "bin/hutlist.bin", np.float32, offset=8).reshape(-1, 6)
hut = np.fromfile(OUT / "bin/huttrees.bin", np.uint8, offset=8).reshape(77, 86, 4).copy()
Th, hut, _ = practice_clear.trees(Th, hut)  # none in the run or its flight
light = np.clip(at(sun, Th[:, 0] + SUN[0] * 7, Th[:, 2] + SUN[2] * 7), 0, 1)
hut[(*np.nonzero(hut[..., 3]), 3)] = 1 + np.round(light * 118).astype(int)
blob(OUT / "bin/huttreepic.bin", hut.reshape(77, -1))
blob(OUT / "bin/huttreeput.bin", np.float32(np.concatenate([Th[:, :5], 0 * Th[:, :1], light[:, None], Th[:, 5:]], 1)))

# --- colliders of what stands on the snow: sculpted hulls for rocks, thin prisms for trunks, pillars nobody could sit on
solid = {}


def add(x, z, v, f):
    q = solid.setdefault((int(x // 256), int(z // 256)), [[], [], 0])
    q[0].append(v)
    q[1].append(f + q[2])
    q[2] += len(v)


for r in rocks:
    if not r["hard"]:
        continue
    v, f = PIECE[r["n"] + "_touch_v"], PIECE[r["n"] + "_touch_f"]
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    if (n * (v[f].mean(1) - (v.min(0) + v.max(0)) / 2)).sum() < 0:
        f = f[:, ::-1]
    add(r["p"][0], r["p"][2], v * np.array(r["s"]) @ rot(r["yaw"]).T + r["p"], f)
for x, y, z, high, *_ in np.concatenate([T, Th[Th[:, 2] > -20]]):  # nobody rides behind the hut
    if abs(x - ft.centre(np.array([z]))[0]) > 760 or z > 4900:
        continue
    a = np.arange(5) * 2 * math.pi / 5
    rad = .16 + .012 * high
    v = np.array([(x + math.sin(q) * rad * s, yy, z + math.cos(q) * rad * s) for yy, s in ((y - .6, 1.15), (y + high * .85, .35)) for q in a] + [(x, y + high * .85 + 1.5, z)])
    f = np.array([t for i in range(5) for t in ((i, i + 5, (i + 1) % 5), ((i + 1) % 5, i + 5, (i + 1) % 5 + 5), (i + 5, 10, (i + 1) % 5 + 5))])
    n = np.cross(v[f[0, 1]] - v[f[0, 0]], v[f[0, 2]] - v[f[0, 0]])
    if n @ (v[f[0]].mean(0) - [x, y, z]) < 0:
        f = f[:, ::-1]
    add(x, z, v, f)
arrays, head = [], []
for (a, b), (v, f, _) in sorted(solid.items()):
    head.append([(a + .5) * 256, 0, (b + .5) * 256, 256, a, b])
    arrays += [np.float32(np.concatenate(v) - head[-1][:3]), np.int32(np.concatenate(f))]
blob(OUT / "bin/solid.bin", np.float32(head), *arrays)
print("solid: chunks", len(head), "triangles", sum(len(a) for a in arrays[1::2]))

# --- which tiles of ground need a collider: 2 fine, 1 coarse (nobody rides there on purpose), 0 none
n = int(256 // CELL)
inside = (g["inside"] > .03) & (g["Z"] > -60) & (g["Z"] < 5060)
tile = np.zeros((1536 * 4 // 256, 768 * 4 // 256), np.int32)
for i in range(tile.shape[0]):
    for j in range(tile.shape[1]):
        tile[i, j] = 2 if inside[i * n:(i + 1) * n + 1, j * n:(j + 1) * n + 1].any() else 0
full = tile == 2
grown = full.copy()
grown[1:] |= full[:-1]; grown[:-1] |= full[1:]; grown[:, 1:] |= full[:, :-1]; grown[:, :-1] |= full[:, 1:]
tile[grown & ~full] = 1
blob(OUT / "bin/tiles.bin", tile)
print("ground tiles", int(full.sum()), "fine", int((tile == 1).sum()), "coarse")

# --- one good way down, and four more, out of the test rides
R = np.load(OUT / "riders.npz")
o, logs, kinds = R["o"], R["logs"], R["kinds"]


def track(i):
    l = logs[i]
    l = l[~np.isnan(l[:, 0])]
    l = l[l[:, 3] > 27]
    _, k = np.unique(l[:, 3], return_index=True)
    l = l[k]
    z = np.arange(22, ft.FINISH + 60.1, 5.0)
    x = gaussian_filter(np.interp(z, np.concatenate([[22], l[:, 3], [ft.FINISH + 80]]), np.concatenate([[l[0, 1] * 0], l[:, 1], [l[-1, 1]]])), 4)
    return np.stack([x, sample(h, x, z), z], 1)


ok = [i for i in range(len(o)) if o[i, 1] == 1 and kinds[i] == 1 and o[i, 5] == 0]
score = {i: o[i, 3] * 1.0 - o[i, 6] * .8 - max(0, o[i, 4] - 13) * .2 - abs(o[i, 7]) * .01 for i in ok}
order = sorted(ok, key=lambda i: -score[i])[:120]
ways, taken = {}, []
for name in ("middle", "sunny", "shady", "towers", "woods"):
    best = max((i for i in order if i not in taken), key=lambda i: (min(np.abs(track(i)[60:760, 0] - track(j)[60:760, 0]).mean() for j in taken) * .06 if taken else 0) + score[i])
    taken.append(best)
    ways[name] = np.round(track(best), 3).tolist()
    print(name, "time %.0f s, longest flight %.1f s, hardest landing %.0f m/s, trees %d" % (o[best, 0], o[best, 3], o[best, 4], o[best, 6]))
line = np.array(ways["middle"])
place = lambda i, up: dict(x=round(float(line[i, 0]), 3), y=round(float(line[i, 1]) + up, 3), z=round(float(line[i, 2]), 3))
yaw = lambda i: round(math.degrees(math.atan2(line[min(i + 6, len(line) - 1), 0] - line[i, 0], line[min(i + 6, len(line) - 1), 2] - line[i, 2])), 2)
marks = [i for i in range(26, len(line) - 14, 30)]
lips = [dict(position=[float((a + b) / 2), round(sample(h, (a + b) / 2, z), 2), float(z)], side=1) for a, b, z, *_ in ft.LIPS]
lips += [dict(position=[float(x), round(sample(h, x, z), 2), float(z)], side=1) for x, z, *_ in ft.DROPS]
sides = [[float(z), round(float(ft.centre(np.array([z]))[0]), 1), 760.0] for z in range(-120, 5100, 60)]
course = dict(id="first_thaw", name="First Thaw", hub=[0, 2560, -1250], at=[0, 0, 0], start=ft.START, finish=ft.FINISH, line=ways["middle"], ways=ways, ice=[], halfWidth=[round(float(q), 1) for q in ft.width(np.array(line)[:, 2])], cracks=[],
              gates=[], checkpoints=[dict(position=place(i, .6), yaw=yaw(i)) for i in marks], bells=[], towers=[], houses=[], arches=[], rails=[], decks=[], lips=sorted(lips, key=lambda q: q["position"][2]),
              sections=[dict(name=n, start=a, end=b) for n, a, b in (("Summit", 22, 700), ("Hanging Glacier", 700, 1130), ("The Towers", 1130, 1640), ("Sun Bowl", 1640, 2500), ("Larch Woods", 2500, 3300), ("Snowmelt", 3300, 4080), ("Lake", 4080, 4256))],
              open=dict(wide=780, low=170, sides=sides), lake=LAKE)
course = json.loads(json.dumps(course), object_hook=lambda d: [d['x'], d['y'], d['z']] if set(d) == {'x', 'y', 'z'} else d)  # places are lists, as in the other courses
json.dump(course, open(ft.ROOT / "Assets/Alpspace/Thaw/course.json", "w"), separators=(",", ":"))
mid = np.array(ways["middle"])
allx = np.concatenate([l[(l[:, 3] > 100)][::20, 1:4] for l in logs])
allx = allx[~np.isnan(allx[:, 0])]
print("furthest any test rider was from the line: %.0f m sideways, %.0f m below" % (np.abs(allx[:, 0] - np.interp(allx[:, 2], mid[:, 2], mid[:, 0])).max(), (np.interp(allx[:, 2], mid[:, 2], mid[:, 1]) - allx[:, 1]).max()))
