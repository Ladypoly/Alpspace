"""First Thaw: sets rocks, trees, streams, waterfalls and ice floes on the height field and writes them for tools/ThawBuild.cs. After first_thaw.py, before thaw_maps.py.
Trees are numbers in a picture (one tree at most every TREE metres): the shader grows the near ones there, far ones are flat pictures, colliders are thin prisms."""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / "slopes"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import first_thaw as ft
from first_thaw import CELL, LAKE, OUT, ROOT, SUN, X0, Z0, noise, path_dist, sample, smooth
from numba import njit
from scipy.ndimage import gaussian_filter, maximum_filter
from thaw_scatter_io import PIECE, blob, rot, wound

TREE, TX0, TZ0, TW, TH = 10.0, -1100.0, 2300.0, 220, 310
rng = np.random.default_rng(11)
g = ft.load()
h, Hd = g["h"], g["h"].astype(np.float64)
gz, gx = np.gradient(gaussian_filter(h, .8), CELL)
slope = np.degrees(np.arctan(np.hypot(gx, gz)))
at = lambda a, x, z: sample(a, x, z)
centre = lambda z: ft.centre(np.asarray(z, float))

rocks, busy = [], []  # name, x, y, z, yaw, scale, hard


def ridden(x, z):
    """Where the good ways down run: nothing stands there."""
    u = x - centre(z)
    k = np.zeros(np.shape(x))
    for p, half, *_ in ft.GULLIES:
        d, a, b = path_dist(p, u, z)
        k = np.maximum(k, ((np.abs(d) < half + 5) & (z > a) & (z < b)) * 1.0)
    for p, h0, h1 in ft.TONGUES:
        d, a, b = path_dist(p, x, z)
        k = np.maximum(k, ((np.abs(d) < h0 * .95) & (z > a - 40)) * 1.0)
    for a0, a1, zl, s0, kick, land, bend, skew in ft.LIPS:
        k = np.maximum(k, ((x > a0 - 4) & (x < a1 + 4) & (z > zl - 60) & (z < zl + land + 40)) * 1.0)
    for cx, cz, half, high in ft.DROPS:
        k = np.maximum(k, ((np.abs(x - cx) < half + 4) & (z > cz - 45) & (z < cz + high * 6 + 20)) * 1.0)
    return k


def rock(name, x, z, yaw, s, sink=.3, hard=True, wall=False):
    s = np.broadcast_to(np.asarray(s, float), 3)
    v = PIECE[name + "_v"]
    foot = v[v[:, 1] < v[:, 1].min() + .2 * np.ptp(v[:, 1])] * s @ rot(yaw).T
    ground = at(h, foot[:, 0] + x, foot[:, 2] + z)
    deep = 2 if name in ("tower", "spire") else 22  # what stands free on a slope goes in up to its lowest side, or it shows its underside
    y = float(np.percentile(ground - foot[:, 1], deep)) - sink * s[1]
    if wall:  # these are cut out of a mountain: their flat backs must stay inside it
        d, w = np.array([math.sin(math.radians(yaw)), math.cos(math.radians(yaw))]), np.linspace(-.8, .8, 7) * np.abs(v[:, 0]).max() * s[0]
        behind = min(float(at(h, x - d[0] * q + d[1] * w, z - d[1] * q - d[0] * w).min()) for q in (5 * s[2], 8 * s[2]))
        y = min(y, behind - v[:, 1].max() * s[1] + 1.2)
        turned = v * s @ rot(yaw).T
        shows = (turned[:, 1] + y > at(h, turned[:, 0] + x, turned[:, 2] + z) + .4)
        if shows.mean() < .5:  # splinters that only just look out of a wall help nobody
            return False
        front = float(at(h, x + d[0] * 6 * s[2], z + d[1] * 6 * s[2]))
        if y + v[:, 1].max() * s[1] - front < 5:
            return False
    rocks.append((name, x, y, z, yaw, s, hard))
    busy.append((x, z, float(np.abs(v[:, [0, 2]] * s[[0, 2]]).max())))


def free(x, z, r):
    return all((x - a) ** 2 + (z - b) ** 2 > (r + c * .62) ** 2 for a, b, c in busy)


# --- cliffs clothe the steep faces that riders pass: couloir walls, drops, the feet of the side ridges
gone, inside = g["gone"], g["inside"]
iz, ix = np.nonzero((slope > 47) & (gone < .05) & (inside > .0) & (g["Z"] > 60) & (g["Z"] < 4400) & (g["ice"] < .1) & (g["lake"] < -.5))
order = rng.permutation(len(iz))
n = 0
for q in order:
    x, z = float(g["X"][iz[q], ix[q]]), float(g["Z"][iz[q], ix[q]])
    k = float(rng.uniform(.8, 1.7)) * (1.0 if g["mass"][iz[q], ix[q]] > .2 else .85)
    if not free(x, z, 13.5 * k):
        continue
    yaw = math.degrees(math.atan2(-gx[iz[q], ix[q]], -gz[iz[q], ix[q]])) + rng.uniform(-12, 12)
    rock(("cliff_a", "cliff_b", "cliff_c", "cliff_b")[rng.integers(0, 4)], x, z, yaw, (k * rng.uniform(.95, 1.25), k * rng.uniform(.8, 1.15), k), sink=1.0, wall=True)
    n += 1
for i, (cx, cz, half, high) in enumerate(ft.DROPS):  # each drop is a real cliff
    row = np.arange(cx - half * .9, cx + half * .9, 15)
    for x in row:
        zz = np.arange(cz - 45, cz + 45, 2.0)
        z = float(zz[np.argmax(at(slope, np.full(len(zz), x), zz))])
        if at(slope, x, z) < 36:
            continue
        k = high / 15
        yaw = math.degrees(math.atan2(-float(at(gx, x, z)), -float(at(gz, x, z))))
        top = float(at(h, x - 7 * math.sin(math.radians(yaw)), z - 7 * math.cos(math.radians(yaw))))
        name = ("cliff_a", "cliff_c", "cliff_b")[int(rng.integers(0, 3))]
        v = PIECE[name + "_v"]
        s = (max(.62, k * .8), k, max(.45, k * .6))
        rocks.append((name, x, top - .5 - v[:, 1].max() * s[1], z - .5, yaw + rng.uniform(-8, 8), np.array(s), False))  # its rim lies under the snow, so nobody trips on it
        busy.append((x, z, 9 * k))
        n += 1
# towers and spires crown the rock band and the shoulders
calm = maximum_filter(slope, 7)  # they stand on tops and shoulders; on a wall they would hang there as if stuck on
iz, ix = np.nonzero((g["mass"] > .5) & (g["Z"] > 1160) & (g["Z"] < 1620) & (np.abs(g["u"]) < 700) & (calm < 44) & (slope < 30))
print("places for towers", len(iz))
for q in rng.permutation(len(iz))[:4000]:
    x, z = float(g["X"][iz[q], ix[q]]), float(g["Z"][iz[q], ix[q]])
    k = float(rng.uniform(1.0, 2.4))
    top = h[iz[q], ix[q]] >= h[max(0, iz[q] - 4):iz[q] + 5, max(0, ix[q] - 4):ix[q] + 5].mean()
    if top and all((x - a) ** 2 + (z - b) ** 2 > (8 * k + 12) ** 2 for a, b, c in busy[-60:]) and sum(1 for r in rocks if r[0] in ("tower", "spire")) < 46:
        turn, wide, deep = rng.uniform(0, 360), rng.uniform(1.0, 1.45), rng.uniform(1.0, 1.45)  # only the stout ones: thin spires look like stones piled up
        rock("tower", x, z, turn, (k * wide, k * rng.uniform(.8, 1.35), k * deep), sink=1.6)
crag = len(rocks)
# single rocks in the snow, blocks below every wall, stones in the meadow
want = [(260, 80, 2450, .5, 2.6), (420, 2450, 3350, .5, 2.4), (420, 3250, 4230, .35, 1.9), (150, 4150, 4800, .3, 1.6), (190, 1560, 1900, .8, 2.8)]
for count, z0, z1, lo, hi in want:
    n = tries = 0
    while n < count and tries < count * 60:
        tries += 1
        z = float(rng.uniform(z0, z1))
        x = float(centre(z)) + float(rng.uniform(-780, 780))
        near = at(slope, x, z)
        foot = max(at(slope, x + dx, z + dz) for dx, dz in ((26, 0), (-26, 0), (0, -30)))  # they lie where they fell
        p = .04 + (foot > 46) * .9 + (z > 3200) * .10 * (noise(np.array([x]), np.array([z]), 70, 300, 2)[0] > .12) * 6
        if near > 40 or rng.random() > p or at(g["gone"], x, z) > .1 or at(g["lake"], x, z) > -.02 or at(g["brook"], x, z) > .4 or ridden(np.array([x]), np.array([z]))[0] > 0 or math.hypot(x, z - 22) < 110:
            continue
        s = lo * (hi / lo) ** (rng.random() ** 1.7)
        if not free(x, z, 2.6 * s):
            continue
        rock(("boulder_a", "boulder_b")[rng.integers(0, 2)], x, z, rng.uniform(0, 360), s * rng.uniform(.85, 1.2, 3), sink=.45, hard=s > .6)
        for _ in range(int(rng.integers(0, 4))):
            a, r = rng.uniform(0, 6.28), s * rng.uniform(2.6, 5)
            rock(("boulder_a", "boulder_b")[rng.integers(0, 2)], x + r * math.cos(a), z + r * math.sin(a), rng.uniform(0, 360), s * rng.uniform(.22, .5), sink=.4, hard=False)
        n += 1
# the hanging glacier breaks off in blocks of ice
iz, ix = np.nonzero((g["ice"] > .5) & (g["Z"] > 1010))
for q in rng.permutation(len(iz))[:400]:
    x, z = float(g["X"][iz[q], ix[q]]), float(g["Z"][iz[q], ix[q]])
    if free(x, z, 12) and sum(1 for r in rocks if r[0].startswith("ice")) < 16:
        k = rng.uniform(.38, .72)
        rock(("ice_a", "ice_b")[rng.integers(0, 2)], x, z, rng.uniform(-25, 25), (k * .9, k * 1.1, k), sink=2.0, hard=True)

# the mountain round the hut and the cliff under it, dressed on their own so that nothing further down moves
own = np.random.default_rng(31)
perch = ft.perch(g["X"], g["Z"], h)
hd, he = perch["d"], perch["e"]
# buttresses along the whole edge, each as tall as the wall is there
ex, ez = np.meshgrid(np.arange(-80, 100.01, 1.0), np.arange(-60, 80.01, 1.0))
eh = at(h, ex, ez)
eq = ft.perch(ex, ez, eh)
off = np.where(ez > 20, np.minimum(eq["e"], eq["side"]), eq["e"])
off = np.where(eq["d"] > 1, -9, off)
oz, ox = np.gradient(gaussian_filter(off, 2.5))
n_ = np.hypot(ox, oz) + 1e-6
iz, ix = np.nonzero((np.abs(off - 1.2) < .7) & (eq["drop"] > 9))
wallN = 0
for q in own.permutation(len(iz)):
    i, j = iz[q], ix[q]
    x, z, tall = float(ex[i, j]), float(ez[i, j]), float(eq["drop"][i, j])
    name = ("cliff_a", "cliff_b", "cliff_c")[own.integers(0, 3)]
    v = PIECE[name + "_v"]
    wide = float(own.uniform(14, 24)) * (.65 if own.random() < .35 else 1)
    sx = wide / float(np.ptp(v[:, 0]))
    if not free(x, z, wide * .26):
        continue
    under = -19 < x < -8 and -9 < z < 16  # the terrace's struts stand there
    top = float(at(h, x - ox[i, j] / n_[i, j] * 9, z - oz[i, j] / n_[i, j] * 9)) - (float(own.uniform(10.5, 13)) if under else float(own.uniform(-.2, 1)) if own.random() < .72 else float(own.uniform(3, tall * .4)))
    low = float(at(h, x + ox[i, j] / n_[i, j] * 12, z + oz[i, j] / n_[i, j] * 12)) - 2.5
    sy = max(4, top - low) / float(np.ptp(v[:, 1]))
    yaw = math.degrees(math.atan2(ox[i, j], oz[i, j])) + own.uniform(-16, 16)
    s = np.array([sx, sy, sx * own.uniform(1.35, 1.8)])
    y, turned = low - float(v[:, 1].min()) * sy, v * s @ rot(yaw).T
    for out_ in np.arange(0, 12, .5):  # outwards until it stands well clear of the wall
        px, pz = x + ox[i, j] / n_[i, j] * out_, z + oz[i, j] / n_[i, j] * out_
        if (turned[:, 1] + y > at(h, turned[:, 0] + px, turned[:, 2] + pz) + .5).mean() > .60:
            break
    rocks.append((name, float(px), y, float(pz), yaw, s, True))
    busy.append((x, z, wide * .32)); wallN += 1
print("buttresses at the hut", wallN, [(r[0][-1], round(r[1]), round(r[3]), round(r[2]), [round(float(q), 1) for q in r[5]]) for r in rocks[-wallN:]][:30])
high = perch["face"] > .12
for mask, lo, hi, room, tall, low in ((high & (hd < 6), 1.0, 1.6, 6.5, (1.0, 1.45), .6), (high & (hd < 6), .6, .95, 5.5, (.9, 1.3), .6), ((hd > 16) & (hd < 95) & (g["Z"] < 95) & (slope > 43), .7, 1.35, 14, (.8, 1.15), 1.0)):
    iz, ix = np.nonzero(mask)
    for q in own.permutation(len(iz)):
        x, z = float(g["X"][iz[q], ix[q]]) + float(own.uniform(-1.5, 1.5)), float(g["Z"][iz[q], ix[q]]) + float(own.uniform(-1.5, 1.5))
        k = float(own.uniform(lo, hi))
        if free(x, z, room * k):
            yaw = math.degrees(math.atan2(-gx[iz[q], ix[q]], -gz[iz[q], ix[q]])) + own.uniform(-12, 12)
            rock(("cliff_a", "cliff_b", "cliff_c")[own.integers(0, 3)], x, z, yaw, (k * own.uniform(.95, 1.25), k * own.uniform(*tall), k), sink=low, wall=True)
for _ in range(700):
    x, z = float(own.uniform(-85, 75)), float(own.uniform(-70, 80))
    i, j = int(round((z - Z0) / CELL)), int(round((x - X0) / CELL))
    d, e, side = float(hd[i, j]), float(he[i, j]), float(perch["side"][i, j])
    if (5 < d < 40 or 9 < e < 26 and d < 4 and side > 14) and own.random() < .30 and at(slope, x, z) < 44:
        s = .35 * 5 ** (own.random() ** 1.6)
        if free(x, z, 2.6 * s):
            rock(("boulder_a", "boulder_b")[own.integers(0, 2)], x, z, own.uniform(0, 360), s * own.uniform(.85, 1.2, 3), sink=.45, hard=s > .6)

# --- the wood round the hut: a picture of its own (ThawTree.shader, _Wood), one tree at most every HT metres
ROPES = 13.4  # as DOCK in tools/hub_layout.py
HX0, HZ0, HW, HH, HT = -301.0, -329.0, 86, 77, 7.0
hrng = np.random.default_rng(77)
cx, cz = np.meshgrid(HX0 + HT * (np.arange(HW) + .5), HZ0 + HT * (np.arange(HH) + .5))
ox, oz = hrng.uniform(-2.9, 2.9, cx.shape), hrng.uniform(-2.9, 2.9, cx.shape)
x, z = cx + ox, cz + oz
q = ft.perch(x, z, at(h, x, z))
y, sl, d, e = at(h, x, z), at(slope, x, z), q["d"], np.where(z > 20, np.minimum(q["e"], q["side"]), q["e"])
wood = noise(x, z, 95, 320, 2)
want = np.where(d > 0, smooth(5, 9, d) * np.clip(.97 - smooth(95, 185, y + 34 * wood) * 1.0, 0, 1), 0)  # up the mountain to the tree line
want = np.where((e > 24) & (d < 0) & (x < -50) & (z < 95), .85, want)  # in the hollow under the terrace
want *= (sl < 51) * (np.hypot(x, z + 2) > 29) * (z < 185) * (np.abs(x) < 285)
want *= ~((x > 8) & (x < 128) & (np.abs(z - ROPES) < 10.5))  # the lane of the cable car
want *= ~((z > 8) & (np.abs(x - .02 * z) < 44 + .42 * (z - 8)) & (x > -50))  # the way down stays free
want *= 1 - smooth(70, 185, z) * .85
stand = hrng.random(cx.shape) < want
for a, b, c in busy:
    j, i = int((a - HX0) / HT), int((b - HZ0) / HT)
    r = int(c / HT) + 1
    s = np.s_[max(0, i - r):i + r + 1, max(0, j - r):j + r + 1]
    if i > -3 and j > -3 and stand[s].size:
        stand[s] &= (x[s] - a) ** 2 + (z[s] - b) ** 2 > (c * .55 + 1.2) ** 2
high = np.clip(hrng.normal(15.0, 3.2, cx.shape) * (1 - .45 * smooth(60, 170, y)), 5.5, 23)
hut = np.zeros((HH, HW, 4), np.uint8)
hut[..., 0], hut[..., 1], hut[..., 2] = np.round((ox / HT + .5) * 255), np.round((oz / HT + .5) * 255), np.round((high - 4) / 24 * 255)
hut[..., 3] = np.where(stand, 100 + hrng.integers(0, 40, cx.shape), 0)
ox, oz, high = (hut[..., 0] / 255 - .5) * HT, (hut[..., 1] / 255 - .5) * HT, hut[..., 2] / 255 * 24 + 4
x, z = cx + ox, cz + oz
near = sorted(np.hypot(x, z)[stand])[:6]
Thut = np.stack([x[stand], at(h, x, z)[stand] - .25, z[stand], high[stand], 0 * high[stand], (np.round((x[stand] - ox[stand] - HT / 2) / HT).astype(int) * 3 % 4 + np.round((z[stand] - oz[stand] - HT / 2) / HT).astype(int) * 7) % 4], 1)
blob(OUT / "bin/huttrees.bin", hut.reshape(HH, -1))
blob(OUT / "bin/hutlist.bin", np.float32(Thut))
print("wood round the hut:", len(Thut), "trees, nearest", [round(float(v)) for v in near])

# --- trees
cx, cz = np.meshgrid(TX0 + TREE * (np.arange(TW) + .5), TZ0 + TREE * (np.arange(TH) + .5))
ox, oz = rng.uniform(-3.6, 3.6, cx.shape), rng.uniform(-3.6, 3.6, cx.shape)
x, z = cx + ox, cz + oz
y, sl, u = at(h, x, z), at(slope, x, z), x - centre(z)
clump = noise(x, z, 150, 310, 3) + .55 * noise(x, z, 55, 311, 2)
line = smooth(2380, 2850, z + 160 * noise(x, z, 260, 312, 2)) * (1 - .62 * smooth(3350, 3800, z) * (np.abs(u) < 420))
side = smooth(300, 640, np.abs(u))
want = np.clip(.10 + clump * 1.5 + side * .55, 0, .95) * line
want = np.where(z > 4100, np.clip(clump * 1.6 + .16 + .5 * smooth(120, 300, at(g["hill"], x, z)), 0, .9), want)
want *= (sl < 41) * (at(g["gone"], x, z) < .5) * (at(g["lake"], x, z) < -.35) * (at(g["brook"], x, z) < .25) * (at(g["bare"], x, z) < .8)
want *= 1 - ridden(x, z)
want *= smooth(-230, -330, -(y - LAKE) - 0) * 0 + (y < LAKE + 640)
stand = rng.random(cx.shape) < want
for a, b, c in busy:  # none grows out of a rock
    j, i = int((a - TX0) / TREE), int((b - TZ0) / TREE)
    r = int(c / TREE) + 1
    s = np.s_[max(0, i - r):i + r + 1, max(0, j - r):j + r + 1]
    if stand[s].size:
        stand[s] &= (x[s] - a) ** 2 + (z[s] - b) ** 2 > (c * .75 + 1.6) ** 2
larch = (noise(x, z, 170, 313, 2) + .25 * rng.uniform(-1, 1, cx.shape)) > .06
high = np.clip(rng.normal(15.5, 3.6, cx.shape) * (1 - .38 * (1 - smooth(2450, 3000, z))) * np.where(larch, 1.04, 1), 6, 25)
pic = np.zeros((TH, TW, 4), np.uint8)
pic[..., 0], pic[..., 1] = np.round((ox / TREE + .5) * 255), np.round((oz / TREE + .5) * 255)
pic[..., 2] = np.round((high - 4) / 24 * 255)
pic[..., 3] = np.where(stand, np.where(larch, 200, 100) + rng.integers(0, 40, cx.shape), 0)
ox, oz, high = (pic[..., 0] / 255 - .5) * TREE, (pic[..., 1] / 255 - .5) * TREE, pic[..., 2] / 255 * 24 + 4
x, z = cx + ox, cz + oz
y = at(h, x, z)
T = np.stack([x[stand], y[stand] - .25, z[stand], high[stand], larch[stand], (np.nonzero(stand)[0] * 7 + np.nonzero(stand)[1] * 3) % 4], 1)
near = np.abs(T[:, 0] - centre(T[:, 2])) < 660
np.save(OUT / "trunks.npy", np.concatenate([np.stack([.16 + .012 * T[near][:, 3], T[near][:, 0], T[near][:, 2], T[near][:, 1]], 1), np.stack([.16 + .012 * Thut[:, 3], Thut[:, 0], Thut[:, 2], Thut[:, 1]], 1),
                                            np.array([[1.9 * s[0], a, c, b] for nm, a, b, c, yw, s, hd in rocks if nm.startswith("boulder") and hd])]))


# --- water: every stream follows the ground to the lake
@njit(cache=True)
def flow(h, x, z, n):
    out = np.zeros((n, 2))
    dx, dz = 0.0, 1.0
    for i in range(n):
        out[i] = x, z
        u, v = (x + 1536) / 4, (z + 768) / 4
        a, b = int(v), int(u)
        if a < 3 or b < 3 or a > h.shape[0] - 4 or b > h.shape[1] - 4:
            return out[:i]
        best, bx, bz = 1e9, dx, dz
        for k in range(32):
            c, s = math.cos(k * math.pi / 16), math.sin(k * math.pi / 16)
            if c * dx + s * dz < .1:
                continue
            for r in (3.0, 7.0):
                p, q = (x + c * r + 1536) / 4, (z + s * r + 768) / 4
                e, f = int(q), int(p)
                fz, fx = q - e, p - f
                y = (h[e, f] * (1 - fx) + h[e, f + 1] * fx) * (1 - fz) + (h[e + 1, f] * (1 - fx) + h[e + 1, f + 1] * fx) * fz
                w = (y - h[a, b]) / r
                if w < best:
                    best, bx, bz = w, c, s
        dx, dz = dx * .6 + bx * .4, dz * .6 + bz * .4
        l = math.sqrt(dx * dx + dz * dz)
        dx, dz = dx / l, dz / l
        x, z = x + dx * 3, z + dz * 3
        if y < -1345.3:
            return out[:i + 1]
    return out


ways = []
for i, (p, half) in enumerate(ft.STREAMS):
    q = np.array(p, float)
    zz = np.arange(q[0, 0] + 20, 4236, 4.0)
    xx = ft.pchip(q[:, 0], q[:, 1])(np.minimum(zz, q[-1, 0])) - 5 * noise(zz, zz * 0, 40, 140 + i)
    ways.append((np.stack([xx, zz], 1), half * .95))
falls = []
for x0, z0 in ((-690, 3560), (-720, 3900), (700, 3660), (735, 4020), (640, 3300)):  # melt water comes off the side walls
    best = None
    for dx in range(-60, 61, 12):  # the wettest groove near here
        for dz in range(-60, 61, 12):
            f = flow(Hd, float(x0 + dx), float(z0 + dz), 420)
            if len(f) > 60:
                yy = at(h, f[:, 0], f[:, 1])
                drop = np.max(yy[:-8] - yy[8:]) if len(yy) > 8 else 0
                if best is None or drop > best[0]:
                    best = drop, f
    if best:
        falls.append(best[1])
        ways.append((best[1], 3.2))
        print("fall", x0, z0, f"steepest 24 m stretch drops {best[0]:.0f} m, length {len(best[1]) * 3} m, ends at {best[1][-1].round()}")
V, UV, C, F = [], [], [], []
for p, half in ways:
    p = gaussian_filter(p, (2, 0)) if len(p) > 12 else p
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    y = at(h, p[:, 0], p[:, 1])
    run = np.concatenate([[0], np.cumsum(np.hypot(np.linalg.norm(np.diff(p, axis=0), axis=1), np.diff(y)))])
    steep = np.clip(-np.gradient(y) / (np.linalg.norm(np.gradient(p, axis=0), axis=1) + 1e-6), 0, 4)
    steep = gaussian_filter(steep, 1.2)
    grow = np.clip(np.arange(len(p)) / 14, .15, 1)
    b = len(V)
    for i in range(len(p)):
        w = half * grow[i] * (1 + .25 * math.sin(i * .7) + .35 * min(steep[i], 1))
        for s in (-1, -.35, .35, 1):
            q = p[i] + s * w * np.array([d[i, 1], -d[i, 0]])
            yy = max(float(at(h, *q)), y[i] - .5) + (.16 if abs(s) < 1 else -.12) + min(steep[i], 2) * .5
            V.append((q[0], max(yy, LAKE + .02), q[1]))
            UV.append((s, run[i] / 6))
            C.append((min(steep[i] / 1.6, 1), 1 - abs(s) ** 3 if abs(s) < 1 else 0, min(1, i / 8), 1))
    for i in range(len(p) - 1):
        for k in range(3):
            a = b + i * 4 + k
            F += [(a, a + 4, a + 1), (a + 1, a + 4, a + 5)]
water = tuple(np.array(k) for k in (V, UV, C, F))

# --- the lake: a lid over its bowl, finer at the shore; depth in the colour
ring = []
A = np.linspace(-math.pi, math.pi, 129)[:-1]
rad = [0, .35, .62, .80, .90, .95, .985, 1.02, 1.07]
LV, LC, LF = [], [], []
for q in rad:
    for a in A:
        r = 545.0
        for _ in range(30):  # outwards until the shore is met
            r = .5 * r + .5 * float(ft.pool(np.array([math.sin(a) * r / .92]), np.array([ft.POOL + math.cos(a) * r / 1.27]))[1][0])
        lx, lz = math.sin(a) * r * q / .92, ft.POOL + math.cos(a) * r * q / 1.27
        LV.append((lx, LAKE, lz))
        LC.append((min(1, max(0, (LAKE - float(at(h, lx, lz))) / 16)), 0, 0, 1))
for i in range(len(rad) - 1):
    for j in range(128):
        a, b, c, d = i * 128 + j, i * 128 + (j + 1) % 128, (i + 1) * 128 + j, (i + 1) * 128 + (j + 1) % 128
        LF += [(a, c, d), (a, d, b)]
# floes drift off the snow
fv, fn, fc, ff = [], [], [], []
k = 0
while k < 34:
    fx, fz = rng.uniform(-150, 270), rng.uniform(4215, 4330)
    r = rng.uniform(.8, 4.2) * (1 - .4 * (fz - 4215) / 115)
    if at(h, fx, fz) > LAKE - .25 or any((fx - a) ** 2 + (fz - b) ** 2 < (r + c + .6) ** 2 for a, b, c in ring):
        continue
    ring.append((fx, fz, r))
    m = int(rng.integers(6, 10))
    an = np.sort(rng.uniform(0, 1, m) * .7 / m + np.arange(m) / m) * 2 * math.pi
    rr = r * rng.uniform(.75, 1.15, m)
    P = [np.stack([fx + np.sin(an) * rr * s, np.full(m, LAKE + yy), fz + np.cos(an) * rr * s], 1) for s, yy in ((.86, .34), (1.0, .20), (.97, -.1))]
    for ring_a, ring_b, col in ((P[0], P[1], (.93, .96, 1.0)), (P[1], P[2], (.45, .78, .86))):
        for i in range(m):
            q = [ring_a[i], ring_b[i], ring_b[(i + 1) % m], ring_a[(i + 1) % m]]
            nn = np.cross(q[1] - q[0], q[2] - q[0])
            nn = nn / np.linalg.norm(nn)
            nn = nn if nn @ (q[0] - [fx, LAKE, fz]) > 0 else -nn
            b = len(fv)
            fv += q
            fn += [nn] * 4
            fc += [(*col, rng.random() * 0 + k / 34)] * 4
            ff += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    b = len(fv)
    fv += [np.array([fx, LAKE + .40, fz])] + list(P[0])
    fn += [np.array([0, 1.0, 0])] * (m + 1)
    fc += [(.95, .97, 1.0, k / 34)] * (m + 1)
    ff += [(b, b + 1 + i, b + 1 + (i + 1) % m) for i in range(m)]
    k += 1


# --- files
F32 = lambda a: np.asarray(a, np.float32)
np.save(OUT / "things.npy", np.concatenate([np.stack([T[:, 0], T[:, 1], T[:, 2], T[:, 3], T[:, 3] * np.where(T[:, 4] > 0, .19, .17), T[:, 4] * 0], 1),
                                            np.stack([Thut[:, 0], Thut[:, 1], Thut[:, 2], Thut[:, 3], Thut[:, 3] * .17, Thut[:, 4] * 0], 1),
                                            np.array([(a, b, c, np.ptp(PIECE[nm + "_v"][:, 1]) * s[1] * .8, 2.3 * s[0], 1) for nm, a, b, c, yw, s, hd in rocks if nm.startswith("boulder")]),
                                            np.array([(a, b, c, np.ptp(PIECE[nm + "_v"][:, 1]) * s[1] * .8, 4.5 * s[0], 1) for nm, a, b, c, yw, s, hd in rocks if nm in ("tower", "spire")])]))
(OUT / "bin").mkdir(exist_ok=True)
blob(OUT / "bin/height.bin", F32(h))
blob(OUT / "bin/far.bin", F32(g["far"]))
blob(OUT / "bin/trees.bin", pic.reshape(TH, -1))
blob(OUT / "bin/treelist.bin", F32(T))
blob(OUT / "bin/streams.bin", F32(water[0]), F32(water[1]), F32(water[2]), wound(water[0], water[3]))
blob(OUT / "bin/lake.bin", F32(LV), F32(LC), wound(LV, LF))
blob(OUT / "bin/floes.bin", F32(fv), F32(fn), F32(fc), wound(fv, ff, fn))
json.dump([dict(n=nm, p=[round(float(a), 3) for a in (x_, y_, z_)], yaw=round(float(yw), 2), s=[round(float(a), 3) for a in s], hard=bool(hd)) for nm, x_, y_, z_, yw, s, hd in rocks], open(OUT / "bin/rocks.json", "w"))
print(f"rocks {len(rocks)} ({crag} cliffs and towers), triangles near {sum(len(PIECE[r[0] + '_f']) for r in rocks)}, dist {sum(len(PIECE[r[0] + '_dist_f']) for r in rocks)}; trees {len(T)}, larches {int(T[:, 4].sum())}, stream vertices {len(V)}")
