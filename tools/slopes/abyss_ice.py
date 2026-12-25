"""Grows the glacier of Black Abyss: one body of ice as a field of distances, with everything the water and the cracks have taken out of it: tunnels, halls, chapels, wells to the sky, crevasses in
its back that let the light through, cracks without a floor, pillars and frozen falls left standing. The surface is meshed, thinned where nobody comes near, and every corner learns how much
daylight soaks through the ice behind it. Run by plain Python after black_abyss.py: python tools/slopes/abyss_ice.py [--quick]; writes output/abyss/ice.npz for black_abyss_dress.py and AbyssBuild.cs."""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
from numba import njit, prange

sys.path.insert(0, str(Path(__file__).resolve().parent))
import black_abyss as ab
from slopelib import LEVELS, Rider, noise as noise2, pchip, smooth

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output/abyss"
QUICK = "--quick" in sys.argv
STEP = 1.2 if QUICK else .8
Z0, Z1, U1, H0, H1 = 44.0, 1556.0, 116.0, -74.0, 96.0
SUN = np.array([.5505, -.4204, -.7206])  # the way the light travels
FRONT, BACK = 322.0, 1292.0  # where the wall of ice stands, and where it ends
DEEP = 62.0  # nobody sees further down a crack than this
T0 = time.time()
S = ab.S


def say(*a):
    print("[ice %4.0fs]" % (time.time() - T0), *a, flush=True)


# ---- noise -------------------------------------------------------------------
@njit(inline="always")
def _h(i, j, k, s):
    n = (i * 374761393 + j * 668265263 + k * 1274126177 + s * 974634777) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1103515245) & 0xFFFFFFFF
    n = ((n ^ (n >> 15)) * 2246822519) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFFFF) / 16777216.0


@njit(inline="always")
def vnoise(x, y, z, s):
    """Smooth noise, -1 to 1."""
    i, j, k = math.floor(x), math.floor(y), math.floor(z)
    f, g, h = x - i, y - j, z - k
    f, g, h = f * f * f * (f * (f * 6 - 15) + 10), g * g * g * (g * (g * 6 - 15) + 10), h * h * h * (h * (h * 6 - 15) + 10)
    i, j, k = int(i), int(j), int(k)
    a = _h(i, j, k, s) * (1 - f) + _h(i + 1, j, k, s) * f
    b = _h(i, j + 1, k, s) * (1 - f) + _h(i + 1, j + 1, k, s) * f
    c = _h(i, j, k + 1, s) * (1 - f) + _h(i + 1, j, k + 1, s) * f
    d = _h(i, j + 1, k + 1, s) * (1 - f) + _h(i + 1, j + 1, k + 1, s) * f
    return ((a * (1 - g) + b * g) * (1 - h) + (c * (1 - g) + d * g) * h) * 2 - 1


@njit(inline="always")
def cups(x, y, z, s):
    """Distance to the nearest of scattered points, 0 to about 1: cups with sharp rims between them, the way running air and water leave ice."""
    i, j, k = int(math.floor(x)), int(math.floor(y)), int(math.floor(z))
    best = 9.0
    for a in range(i - 1, i + 2):
        for b in range(j - 1, j + 2):
            for c in range(k - 1, k + 2):
                dx, dy, dz = a + .15 + .7 * _h(a, b, c, s) - x, b + .15 + .7 * _h(a, b, c, s + 7) - y, c + .15 + .7 * _h(a, b, c, s + 13) - z
                d = dx * dx + dy * dy + dz * dz
                if d < best:
                    best = d
    return math.sqrt(best)


@njit(inline="always")
def smin(a, b, k):
    h = max(k - abs(a - b), 0.0) / k
    return min(a, b) - h * h * k * .25


@njit(inline="always")
def sst(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# ---- the grid: z down the mountain, u across, h over the base slope ------------
zz, uu, hh = np.arange(Z0, Z1 + .01, STEP), np.arange(-U1, U1 + .01, STEP), np.arange(H0, H1 + .01, STEP)
NZ, NU, NH = len(zz), len(uu), len(hh)
cx, by = S.centre(zz), S.base(zz)
U, Z = np.meshgrid(uu, zz)
X = cx[:, None] + U
say("grid", NZ, NU, NH, "=", round(NZ * NU * NH / 1e6), "M")
rim = ab.rim(X, Z) - by[:, None]  # over the base slope from here on


def eased(g, most):
    """The ground with its banks across the way no steeper than this: what stood up higher is the ice's business."""
    g, d = g.copy(), most * STEP
    for j in range(1, g.shape[1]):
        g[:, j] = np.minimum(g[:, j], g[:, j - 1] + d)
    for j in range(g.shape[1] - 2, -1, -1):
        g[:, j] = np.minimum(g[:, j], g[:, j + 1] + d)
    return g


inside = smooth(FRONT - 8, FRONT + 14, zz) * (1 - smooth(BACK - 14, BACK + 6, zz))
soft = eased(rim, .62)
over = ab.S._channel("over")
keep = ((np.abs(U - over["u"](Z)) < over["w"] + .5) & (Z > 1030) & (Z < 1262) & ((Z < 1098) | (Z > 1198))) * 1.0
gnd = np.where(keep > 0, rim, rim * (1 - inside[:, None]) + soft * inside[:, None])


def crack_fields():
    """For every crack how far a place lies outside its edge (below zero: over the hole), the same numbers as Slope.pit."""
    out = []
    for c in S.CRACKS:
        if "path" in c:
            wide = c["half"] * np.sqrt(np.clip(np.minimum(zz - c["z0"], c["z1"] - zz) / 26, 0, 1)) * (1 + .22 * noise2(zz, zz * 0, 9, c["z0"]))
            q = np.abs(U - c["u"](zz)[:, None]) - wide[:, None]
            q[(zz < c["z0"]) | (zz > c["z1"]) | (wide <= .8)] = 30
            q[zz < c["z0"]] += (c["z0"] - zz[zz < c["z0"]])[:, None] * .5
        else:
            near = S.lip(c["step"], U) + .9
            far = c["w"] + noise2(U, U * 0, 11, c["z"] + 1) * 1.6 + noise2(U, U * 0, 4, c["z"] + 2) * .5
            half = far / 2 * np.clip(np.minimum(U - c["a"], c["b"] - U) / c.get("taper", 14), 0, 1) ** .6
            q = np.where(half > .6, np.abs(Z - near - half) - half, np.hypot(np.abs(Z - near) , 0) + np.maximum(np.maximum(c["a"] - U, U - c["b"]), 0) + .6)
        out.append(q)
    return np.array(out, np.float32)


CR = crack_fields()

# ---- what the water took: tunnels and halls ------------------------------------
road = {r["id"]: r for r in S.roads}
floor_of = lambda u: np.array([np.interp(q, uu, g) for q, g in zip(u, gnd)])
wave = lambda z, a, b, s: a + b * noise2(z, z * 0, 31, s)
TUBES = []  # z0, z1, axis, half width, height, floor, how square (2 is round), seed


def tube(z0, z1, u, w, h, floor=None, p=2.0, seed=1):
    u = np.asarray(u(zz), float)
    fl = floor_of(u) if floor is None else floor
    fl = np.convolve(np.pad(fl, 9, "edge"), np.ones(19) / 19, "valid")
    TUBES.append((z0, z1, u, np.broadcast_to(w, NZ).astype(float), np.broadcast_to(h, NZ).astype(float), fl, p, seed))


mouth = 1 - .30 * np.exp(-((zz - 322) / 13) ** 2)  # three tall gates with a pillar of ice between them: from the start on a rider counts three
# narrow and high turns to wide and low and back again
ph = lambda z, a, b, n, s: np.sin((z - s) * 2 * np.pi / n) * b + a
tube(FRONT - 14, 612, road["west"]["u"], mouth * ph(zz, 13.6, 2.6, 92, 330), ph(zz, 16.5, -5.0, 92, 330) + 10 * np.exp(-((zz - 326) / 17) ** 2), p=2.2, seed=1)
tube(FRONT - 14, 612, road["deep"]["u"], mouth * ph(zz, 13.0, 2.0, 74, 344), ph(zz, 14.0, -3.0, 74, 344) + 9 * np.exp(-((zz - 326) / 17) ** 2), p=2.0, seed=2)
tube(FRONT - 14, 612, road["east"]["u"], mouth * ph(zz, 14.0, 3.0, 104, 300), ph(zz, 17.0, -5.0, 104, 300) + 10 * np.exp(-((zz - 326) / 17) ** 2), p=2.4, seed=3)
swell = lambda a, b: np.clip(np.sin(np.pi * np.clip((zz - a) / (b - a), 0, 1)), 0, 1)
mid0 = lambda z: np.asarray(z, float) * 0
tube(578, 872, mid0, 47 + 15 * swell(560, 880) ** .6, 27 + 22 * swell(560, 890) ** .7, floor=np.interp(zz, zz, np.median(gnd[:, np.abs(uu) < 40], 1)), p=2.3, seed=4)
tube(852, 1052, mid0, 43 + 13 * swell(836, 1066) ** .6, 30 + 22 * swell(830, 1080) ** .7, floor=np.median(gnd[:, np.abs(uu) < 36], 1), p=2.2, seed=5)
deck = {d["id"]: d for d in S.DECKS}
cross = deck["cross"]
fl_over = np.where((zz > cross["z0"]) & (zz < cross["z1"]), cross["y"](np.clip(zz, cross["z0"], cross["z1"])) - by, floor_of(road["over"]["u"](zz)))
fl_over = np.convolve(np.pad(fl_over, 5, "edge"), np.ones(11) / 11, "valid")
tube(1036, BACK + 18, road["over"]["u"], ph(zz, 13.0, 1.6, 80, 1040), ph(zz, 16.0, 3.0, 80, 1060), floor=fl_over, p=2.1, seed=6)
tube(1036, BACK + 18, road["under"]["u"], ph(zz, 12.2, 1.4, 66, 1040) - 1.2 * np.exp(-((zz - 1148) / 22) ** 2), 13.5 - 3.6 * np.exp(-((zz - 1148) / 24) ** 2), p=2.1, seed=7)
tube(1262, BACK + 18, mid0, 33 + 8 * smooth(1262, 1296, zz), 20 + 8 * smooth(1262, 1296, zz), floor=np.median(gnd[:, np.abs(uu) < 28], 1), p=2.2, seed=8)
T_num = np.array([[t[0], t[1], t[6], t[7]] for t in TUBES])
T_arr = np.array([np.stack([t[2], t[3], t[4], t[5]], 1) for t in TUBES])  # tube, row, (u, w, h, floor)

# ---- round holes in the ice: chapels beside the way, the chamber where two tunnels cross, wells to the sky ----
BALLS, WELLS, SLITS, POSTS, BLOCKS = [], [], [], [], []  # (x, y, z, rx, ry, rz) / (x, y, z, dx, dy, dz, r, from, to) / polylines / pillars / broken blocks
rng = np.random.default_rng(8)
W3 = lambda z, u, up: (float(S.centre(z)) + u, float(np.interp(u, uu, gnd[int(round((z - Z0) / STEP))])) + float(S.base(z)) + up, float(z))


def ball(z, u, up, rx, ry, rz):
    BALLS.append((*W3(z, u, up), rx, ry, rz))


for k, name in enumerate(("west", "deep", "east", "over", "under")):  # chapels: left and right in turn, never the same size
    a, b = (344, 566) if k < 3 else (1078, 1262)
    z, side = a + rng.uniform(0, 14), rng.choice((-1, 1))
    while z < b:
        t = TUBES[k if k < 3 else k + 2]
        i = int(round((z - Z0) / STEP))
        r = rng.uniform(5.5, 9.5)
        if not (k > 2 and abs(z - 1148) < 30):
            ball(z, t[2][i] + side * (t[3][i] + r * .15), rng.uniform(2, 6), r, r * rng.uniform(.9, 1.5), r * rng.uniform(1.0, 1.7))
        side, z = -side, z + rng.uniform(17, 34)
for z, sg, r in ((622, -1, 15), (655, 1, 17), (716, -1, 19), (745, 1, 16), (800, -1, 17), (826, 1, 15), (925, -1, 17), (950, 1, 18), (1000, -1, 14), (1012, 1, 14)):  # side chapels of the halls
    t = TUBES[3 if z < 860 else 4]
    ball(z, sg * (t[3][int((z - Z0) / STEP)] - 2), 9, r, r * 1.15, r * 1.1)
bz = float(np.interp(1148, zz, T_arr[5][:, 3])) + float(S.base(1148))
BALLS.append((float(S.centre(1148)), bz + 4.0, 1148.0, 24, 19, 27))  # the crossing: from the bridge a rider sees the other tunnel below


def well(z, u, r, sun=True, lo=20, tilt=None):
    """A shaft up through the roof. sun: laid along the light, so that a patch of sun lies on the snow at z, u."""
    p = np.array(W3(z, u, 0))
    d = -SUN if sun else np.array([.12, 1.0, .10]) / np.linalg.norm([.12, 1, .10])
    WELLS.append((*p, *d, r, lo, 200.0))


for q in ((384, -50, 5.5), (470, -60, 6.5), (430, 60, 6.5), (520, 50, 6.0), (560, -6, 4.5), (668, 24, 10), (742, -30, 11), (832, 36, 8), (636, -30, 7), (948, 20, 10), (1000, -14, 9), (1104, 12, 6), (1214, -16, 6), (1236, 19, 6.5)):
    well(*q, lo=17)
for q in ((452, 1, 3.2), (700, 6, 7), (1148, 2, 5.5), (780, 44, 5), (690, -52, 5)):
    well(*q, sun=False, lo=9)


def slit(points, half, gap):
    """A crevasse in the back of the glacier, open to the sky, that ends `gap` metres over whatever roof is below it. In there the ice glows."""
    p = np.array([[float(S.centre(z)) + u, z] for z, u in points], float)
    for a, b in zip(p[:-1], p[1:]):
        SLITS.append((*a, *b, half, gap))


for z0 in np.arange(338, 1270, 21.0):  # across the glacier, bent like bows
    n, bend, h_ = rng.integers(2, 4), rng.uniform(-9, 9), rng.uniform(1.6, 3.4)
    for _ in range(n):
        u0, long = rng.uniform(-84, 50), rng.uniform(26, 62)
        q = np.linspace(0, 1, 5)
        slit([(z0 + rng.uniform(-8, 8) + bend * math.sin(math.pi * t) + rng.uniform(-2.5, 2.5), u0 + long * t) for t in q], h_, rng.uniform(1.0, 3.2))
for z0, u0 in ((640, -8), (700, 6), (760, -4), (900, 5), (960, -8), (1010, 4), (1110, 6), (1190, -10)):  # and along it
    slit([(z0 + 11 * k + rng.uniform(-2, 2), u0 + rng.uniform(-6, 6)) for k in range(5)], rng.uniform(1.8, 3.2), rng.uniform(1.6, 3.2))
SP = [ab.way(k) for k in ab.WAYS]
free = lambda z, u: min(abs(u - float(w(z))) for w in SP)


def post(z, u, r, twist=0.0):
    """What still holds the roof up."""
    x, y, z = W3(z, u, 0)
    POSTS.append((x, y - 3, z, r, rng.uniform(0, 9), rng.uniform(-.10, .10), rng.uniform(-.10, .10)))


for z, u, r in ((634, 13, 3.0), (668, -53, 3.6), (690, 27, 2.6), (724, 56, 4.0), (752, -22, 2.8), (786, -47, 3.6), (812, 47, 3.4), (838, -36, 3.0), (614, -56, 3.2), (612, 54, 3.2), (930, -40, 3.6), (962, 36, 3.8), (992, -34, 3.0), (1016, 34, 3.0), (1030, 1, 4.2), (1272, 0, 4.2)):
    if free(z, u) > r * 1.6 + 5:
        post(z, u, r)
    else:
        say("no room for a pillar at", z, u, round(free(z, u), 1))


def block(z, u, w, h, d, yaw, lean=0.0, sink=3.0):
    """One broken block of ice: flat faces, no two of them square to each other."""
    x, y, z = W3(min(max(z, Z0 + 2), Z1 - 2), u, 0)
    BLOCKS.append((x, y - sink, z, w, h + sink, d, math.radians(yaw), lean, float(rng.integers(1, 1 << 20))))


def seracs(z, u, big, n=5, spread=1.0):
    for k in range(n):
        a, r = rng.uniform(0, 6.28), big * spread * (0 if k == 0 else rng.uniform(.5, 1.1))
        s = big * (1 if k == 0 else rng.uniform(.35, .8))
        zq, uq = z + math.sin(a) * r, u + math.cos(a) * r
        if free(zq, uq) < s * .6 + 5.0:
            continue
        block(zq, uq, s * rng.uniform(.38, .62), s * rng.uniform(.9, 1.7), s * rng.uniform(.38, .62), rng.uniform(0, 180), rng.uniform(-.16, .16))


for q in ((98, 0, 9.0, 4, .5), (74, 1, 5.0, 3, .5), (124, 0, 6.0, 3, .5)):  # the first choice: left or right of a broken fin
    seracs(*q[:3], n=q[3], spread=q[4])
for z, u, b in ((60, -38, 9), (66, 42, 10), (120, -46, 12), (132, 48, 11), (166, -58, 13), (163, 59, 13), (196, -56, 12), (200, 58, 13), (232, -50, 13), (262, 52, 12), (276, -52, 14), (290, 58, 13), (288, -30, 6), (292, 24, 6)):
    seracs(z, u, b)
for z, u, b in ((1300, -48, 13), (1306, 50, 13), (1334, -56, 14), (1330, 58, 13), (1376, -56, 13), (1380, 58, 14), (1398, -46, 8), (1400, 47, 8)):
    seracs(z, u, b)

# ---- a rider's room is never narrower than this: everything the test riders fly through, and a lane along every way ----
R = Rider(S)
LANE = []
for w in S.WAYS:
    for lv in LEVELS:
        for side in (0.0, -3.5, 3.5):
            log = R.go(w, lv, side)[0]
            q = log[(log[:, 3] > FRONT - 30) & (log[:, 3] < Z1 - 6) & (log[:, 6] < 40)]
            hall = ((q[:, 3] > 560) & (q[:, 3] < 1090))
            q = q[hall | (q[:, 2] - ab.rim(q[:, 1], q[:, 3]) < 7)]
            LANE.append(np.stack([q[:, 1], q[:, 2] + 1.6, q[:, 3], np.where(q[:, 5] == 1, 6.0, 5.0)], 1)[::2])
LANE = np.concatenate(LANE)
stand = []
for x, y, z, r, *rest in POSTS:  # a pillar stands from floor to roof or not at all: never where somebody flies
    for du in (0, 5, -5, 9, -9, 14, -14, 19, -19):
        near = np.abs(LANE[:, 2] - z) < r * 1.5 + 6.5
        u = x + du - float(S.centre(z))
        if abs(u) < 66 and np.all(np.hypot(LANE[near, 0] - x - du, LANE[near, 2] - z) > LANE[near, 3] + r * 1.5) and all(abs(z - d["z0"]) > 400 or not (d["z0"] - 3 < z < d["z1"] + 3 and abs(u - float(d["u"](z))) < d["w"] + r + 2) for d in S.DECKS) and CR[:, int((z - Z0) / STEP), int((u + U1) / STEP)].min() > r + 1.5:
            stand.append((x + du, W3(z, u, 0)[1] - 3, z, r, *rest))
            break
    else:
        say("no room for a pillar at", round(z), round(x - float(S.centre(z))))
falls = 0
for z0, sg, k, n in ((640, -1, 3, 11), (694, 1, 3, 13), (772, -1, 3, 12), (794, 1, 3, 10), (930, -1, 4, 12), (974, 1, 4, 13), (1004, -1, 4, 9), (424, -1, 0, 8), (486, 1, 1, 7), (452, 1, 2, 9), (1118, 1, 5, 7), (1232, -1, 5, 8)):
    t_ = TUBES[k]  # water that ran down a wall and froze: ribs side by side, none like the next, grown together
    for q in range(n):
        z = z0 + (q - n / 2) * 1.75 + rng.uniform(-.35, .35)
        i = int((z - Z0) / STEP)
        u, r = t_[2][i] + sg * (t_[3][i] - rng.uniform(1.2, 3.4) - (1.6 if k > 2 else 0) + 2.2 * abs(q / n - .5)), rng.uniform(.8, 1.45)
        near = np.abs(LANE[:, 2] - z) < 9
        x = float(S.centre(z)) + u
        if np.all(np.hypot(LANE[near, 0] - x, LANE[near, 2] - z) > LANE[near, 3] + r) and CR[:, i, int((u + U1) / STEP)].min() > 3:
            stand.append((x, W3(z, u, 0)[1] - 2, z, r, rng.uniform(0, 9), rng.uniform(-.03, .03), rng.uniform(-.03, .03)))
            falls += 1
say("ribs of frozen waterfalls", falls)
POSTS = stand
say("lane", len(LANE), "balls", len(BALLS), "wells", len(WELLS), "slits", len(SLITS), "posts", len(POSTS), "blocks", len(BLOCKS))
top_u = 64 * smooth(545, 640, zz) + 31 * (1 - smooth(545, 640, zz))
top_u = top_u - 24 * smooth(1052, 1110, zz) + 0
G = top_u[:, None] + noise2(X, Z, 46, 61) * 5 + noise2(X, Z, 17, 62) * 2.2
G += 8 * np.exp(-((Z - FRONT) / 26) ** 2) * noise2(X, Z, 11, 63) + 9 * np.exp(-((Z - BACK) / 24) ** 2) * noise2(X, Z, 12, 64)


# ---- the field: above zero is ice ------------------------------------------------
@njit(fastmath=True, cache=True, error_model="numpy")
def one(i, F, K, zz, uu, hh, cx, by, gnd, G, CR, Tn, Ta, balls, wells, slits, posts, blocks, arcs, lane, decks, FRONT, BACK, DEEP):
        NU, NH = len(uu), len(hh)
        z = zz[i]
        st = zz[1] - zz[0]
        lb = [b for b in range(len(balls)) if abs(balls[b, 2] - z) < balls[b, 5] * 1.5 + 6]
        ls = [b for b in range(len(slits)) if min(slits[b, 1], slits[b, 3]) - 9 < z < max(slits[b, 1], slits[b, 3]) + 9]
        lp = [b for b in range(len(posts)) if abs(posts[b, 2] - z) < 24]
        lk = [b for b in range(len(blocks)) if abs(blocks[b, 2] - z) < max(blocks[b, 3], blocks[b, 5]) * 2 + 8]
        ll = [b for b in range(len(lane)) if abs(lane[b, 2] - z) < 8]
        lt = [t for t in range(len(Tn)) if Tn[t, 0] - 6 < z < Tn[t, 1] + 6]
        for j in range(NU):
            u = uu[j]
            x = cx[i] + u
            g0, top = gnd[i, j], G[i, j]
            q = 99.0
            qk = -1
            for c in range(CR.shape[0]):
                if CR[c, i, j] < q:
                    q, qk = CR[c, i, j], c
            for k in range(NH):
                h = hh[k]
                y = h + by[i]
                e = g0 - h  # depth under the snow
                # warp the place a little: nothing the water made is straight
                wx = vnoise(x / 13, y / 11, z / 15, 1) * 2.6 + vnoise(x / 5.2, y / 5.2, z / 5.2, 2) * .9
                wy = vnoise(x / 12, y / 12, z / 17, 3) * 2.4
                body = -60.0
                if FRONT - 30 < z < BACK + 30:
                    c_ = 60.0
                    for t in lt:
                        w, H, fl = Ta[t, i, 1], Ta[t, i, 2], Ta[t, i, 3]
                        big = min(2.2, w / 13)
                        a = abs(u - Ta[t, i, 0] + wx * big) / w
                        dy = h - fl + wy * big
                        b = dy / H if dy > 0 else -dy / 4.0
                        p = Tn[t, 2]
                        # the foot is cut wider than the shoulders where the stream ran
                        a = a * (1 - .10 * math.exp(-(dy / 3.0) ** 2))
                        r = (a ** p + b ** p) ** (1 / p)
                        d = (r - 1) * min(w, H) * (.95 if dy > 0 else .6)
                        d = max(d, max(Tn[t, 0] - z, z - Tn[t, 1]))
                        c_ = smin(c_, d, 6.0)
                    for b in lb:
                        dx, dy, dz = (x - balls[b, 0] + wx) / balls[b, 3], (y - balls[b, 1] + wy) / balls[b, 4], (z - balls[b, 2]) / balls[b, 5]
                        r = math.sqrt(dx * dx + dy * dy + dz * dz)
                        c_ = smin(c_, (r - 1) * min(balls[b, 3], balls[b, 5]), 4.0)
                    inner = c_
                    for b in range(len(wells)):
                        px, py, pz = x - wells[b, 0], y - wells[b, 1], z - wells[b, 2]
                        s = px * wells[b, 3] + py * wells[b, 4] + pz * wells[b, 5]
                        if s < wells[b, 7]:
                            continue
                        dx, dy, dz = px - s * wells[b, 3], py - s * wells[b, 4], pz - s * wells[b, 5]
                        r = math.sqrt(dx * dx + dy * dy + dz * dz)
                        if r > wells[b, 6] * 2.2 + 6:
                            continue
                        ang = math.atan2(dy, dx + dz)
                        rr = wells[b, 6] * (1 + .26 * vnoise(math.cos(ang) * 1.4 + b, math.sin(ang) * 1.4, s / 16, 5) + .008 * max(0.0, h - 20))
                        c_ = smin(c_, max(r - rr, wells[b, 7] - s), 3.0)
                    # crevasses in the glacier's back
                    for b in ls:
                        ax, az, bx, bz = slits[b, 0], slits[b, 1], slits[b, 2], slits[b, 3]
                        ex, ez = bx - ax, bz - az
                        s = min(1.0, max(0.0, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez)))
                        d = math.hypot(x - ax - s * ex + wx * .35, z - az - s * ez + wy * .25)
                        if d < 9:
                            wide = slits[b, 4] * min(1.0, max(0.0, (h - 4) / 17)) + .15
                            c_ = min(c_, max(d - wide, slits[b, 5] - inner))
                    # the great crack goes on up through the roof
                    if qk == 2 and h > g0 + 4:
                        c_ = smin(c_, q + 3.2 + vnoise(x / 7, y / 9, z / 7, 9) * 1.6, 3.0)
                    rough = 0.0
                    if abs(c_) < 5:
                        ribs = vnoise(x / 3.1, y / 17, z / 3.1, 12)
                        fall = sst(.12, .5, vnoise(x / 26, y / 40, z / 26, 14))  # where water ran down the wall and froze: folds like a curtain
                        rough = (cups(x / 8.5, y / 6.0, z / 8.5, 20) - .55) * 2.6 * (1 - fall) + (cups(x / 4.4, y / 3.4, z / 4.4, 21) - .55) * 1.0 * (1 - fall) + abs(ribs) * 2.2 * fall + (cups(x / 2.2, y / 1.9, z / 2.2, 33) - .55) * .45 * (1 - fall)
                    c_ = c_ - rough * (1 if c_ > -5 else 0)
                    # its outside: the back, the wall in front, the end
                    f1, f2 = vnoise(x / 9, y / 13, 0.0, 41), vnoise(x / 3.6, y / 10, 0.0, 42)
                    f3 = _h(int(math.floor(x / 7 + f1 * .4)), int(math.floor(y / 13)), 0, 43)
                    front = z - FRONT - 5 * f1 - 1.6 * f2 - 5 * f3 + (h - 8) * .07 + .00055 * u * u
                    back = BACK - z - 5 * f1 - 1.6 * f2 - 5 * f3 - (h - 8) * .07
                    outer = min(top - h, min(front, back))
                    body = min(c_, outer)
                # the cracks go down through snow and glacier alike
                w = 99.0
                if q < 14 and e > -3:
                    down = max(0.0, e)
                    r1 = vnoise(x / 6.5, y / 3.2, z / 6.5, 71) * 1.5 + vnoise(x / 2.4, y / 9.0, z / 2.4, 72) * .9 + (cups(x / 4.6, y / 3.4, z / 4.6, 73) - .55) * 1.6
                    step = (y / 5.5 + vnoise(x / 9, 0.0, z / 9, 75)) % 1.0  # layers that broke off in steps
                    w = q + .35 - min(1.0, down / 3) * (r1 * .62 + (step - .5) * .7) + down * .055
                    w = max(w, e - DEEP)
                    if e > -.8 and w < body:
                        body = w
                # what stands in it
                solid = body
                for b in lp:
                    dx, dz = x - posts[b, 0] - posts[b, 5] * (y - posts[b, 1]) + wx * .5, z - posts[b, 2] - posts[b, 6] * (y - posts[b, 1]) + wy * .5
                    r = math.hypot(dx, dz)
                    if r < 22:
                        up = max(0.0, y - posts[b, 1])
                        ang = math.atan2(dz, dx)
                        fl = 1 + .13 * math.sin(5 * ang + posts[b, 4] + up * .03) + .10 * math.sin(9 * ang + posts[b, 4] * 2)
                        thinner = posts[b, 3] < 1.6
                        foot = 1 + (.9 * math.exp(-up / 2.2) + .22 * math.sin(up * .55 + posts[b, 4] * 3) if thinner else 1.5 * math.exp(-up / 4.5))
                        ln = posts[b, 3] * fl * foot - r + .35 * vnoise(x / 2, y / 7, z / 2, 15)
                        ln = min(ln, top - 1 - h)
                        solid = -smin(-solid, -ln, 1.5 if thinner else 9.0) if ln > -9 else solid
                for b in range(len(decks)):
                    if decks[b, 0, 0] - 8 < z < decks[b, 0, 1] + 8:
                        du = abs(u - decks[b, i, 2]) / (decks[b, i, 3] + .9)
                        belly = decks[b, i, 5] * math.sqrt(max(0.0, 1 - min(1.0, du) ** 2))
                        t = decks[b, i, 4] - .35 - h  # below the deck
                        ln = min(t, belly - t + vnoise(x / 4, y / 4, z / 4, 17) * 1.1)
                        ln = smin(ln, (1.03 - du) * decks[b, i, 3], 1.6)
                        solid = max(solid, ln)
                for b in lk:
                    dx, dy, dz = x - blocks[b, 0], y - blocks[b, 1], z - blocks[b, 2]
                    sd = int(blocks[b, 8])
                    c0, s0 = math.cos(blocks[b, 6]), math.sin(blocks[b, 6])
                    dx += blocks[b, 7] * dy * 1.6
                    lay = math.floor(dy / 2.7 + .12 * dx + .1 * dz)  # it breaks along its old layers, and they have slid
                    dx, dz = dx + (_h(int(lay), 1, 9, sd) - .5) * 1.3, dz + (_h(int(lay), 2, 9, sd) - .5) * 1.3
                    ax, az = dx * c0 + dz * s0, -dx * s0 + dz * c0
                    ln = 9.0
                    for f in range(9):
                        an = f * 6.2832 / 7 + (_h(f, 1, 2, sd) - .5) * .7
                        if f < 7:
                            tilt = (_h(f, 3, 2, sd) - .30) * .55
                            pn = (math.cos(an) * ax / blocks[b, 3] + math.sin(an) * az / blocks[b, 5]) * min(blocks[b, 3], blocks[b, 5])
                            ln = min(ln, min(blocks[b, 3], blocks[b, 5]) * (.85 + .3 * _h(f, 5, 1, sd)) - pn - tilt * dy)
                        else:
                            ln = min(ln, blocks[b, 4] * (.86 + .14 * _h(f, 5, 1, sd)) - dy - (ax * (_h(f, 7, 1, sd) - .5) + az * (_h(f, 8, 1, sd) - .5)) * 1.9)
                    if ln > -4:
                        ln += (cups(x / 2.6, y / 2.2, z / 2.6, 51) - .55) * -.5
                    solid = max(solid, ln)
                # what is left of the glacier's tongue further down: arches, thick at the feet, worn thin overhead
                for b in range(len(arcs)):
                    if abs(z - arcs[b, 2]) < 30:
                        c0, s0 = math.cos(arcs[b, 6]), math.sin(arcs[b, 6])
                        dx, dy, dz = x - arcs[b, 0] + wx * .8, y - arcs[b, 1], z - arcs[b, 2] + wy * .8
                        ax, az = dx * c0 + dz * s0, -dx * s0 + dz * c0
                        az -= .12 * ax + .16 * max(dy, 0.0) * math.sin(arcs[b, 7])
                        hi = max(dy, -6.0) / arcs[b, 4]
                        r = math.sqrt((ax / arcs[b, 3]) ** 2 + hi * hi)
                        up = min(1.0, max(0.0, hi))
                        fat = arcs[b, 5] * (1.25 - .62 * up + .35 * (1 - up) ** 4)
                        d = math.hypot((r - 1) * min(arcs[b, 3], arcs[b, 4]) * (1 + .1 * up), az * (.62 + .25 * up))
                        ln = fat - d
                        if ln > -4:
                            ln += -(cups(x / 6.5, y / 5.0, z / 6.5, 61) - .55) * 1.7 - (cups(x / 2.8, y / 2.2, z / 2.8, 62) - .55) * .6
                        solid = -smin(-solid, -ln, 2.5) if ln > -6 else solid
                # room to ride
                for b in ll:
                    dx, dy, dz = x - lane[b, 0], y - lane[b, 1], z - lane[b, 2]
                    if abs(dx) < 9 and -4 < dy < 9:
                        d = math.sqrt(dx * dx + dy * dy * (.8 if dy > 0 else 2.0) + dz * dz) - lane[b, 3]
                        if h > g0 - 1:
                            solid = smin(solid, d, 2.6)  # worn round, no cut edge
                kind = 0
                if solid != body:
                    kind = 4
                elif FRONT - 30 < z < BACK + 30 and body == outer:
                    kind = 2
                # the ground, and the cracks in it
                s = e - .2 - .7 * sst(1.0, 4.5, q)  # close under the snow at a lip, or a gap would show there
                gk = 1
                if q < 14 and e > -3:
                    if w < s:
                        s, gk = w, 3
                if kind == 0 and body == w:
                    kind = 3
                if s > solid:
                    solid, kind = s, gk
                F[i, j, k] = min(12.0, max(-12.0, solid))
                K[i, j, k] = kind


@njit(parallel=True, cache=True, error_model="numpy")
def grow(zz, uu, hh, cx, by, gnd, G, CR, Tn, Ta, balls, wells, slits, posts, blocks, arcs, lane, decks, FRONT, BACK, DEEP):
    F = np.empty((len(zz), len(uu), len(hh)), np.float32)
    K = np.zeros((len(zz), len(uu), len(hh)), np.uint8)  # what made the surface: 1 snow ground, 2 the glacier's outside, 3 crack, 4 standing ice
    for i in prange(len(zz)):
        one(i, F, K, zz, uu, hh, cx, by, gnd, G, CR, Tn, Ta, balls, wells, slits, posts, blocks, arcs, lane, decks, FRONT, BACK, DEEP)
    return F, K


ARCS = [(*W3(1498, 2, 0), 29, 20, 4.6, .10, 1.0), (*W3(1524, -31, 0), 14, 12, 3.1, -.35, 4.0)]  # ridden under after the last leap: x, y, z, half, height, thick, turn, seed
dk = np.zeros((len(S.DECKS), NZ, 6))
for n, d in enumerate(S.DECKS):
    q = np.clip(zz, d["z0"], d["z1"])
    t = np.abs(2 * (q - d["z0"]) / (d["z1"] - d["z0"]) - 1)
    dk[n, :, 2], dk[n, :, 3], dk[n, :, 4], dk[n, :, 5] = d["u"](q), d["w"], d["y"](q) - by, (3.0 if d["id"] == "ice_bridge" else 2.6) + 8 * t ** 2.4
    dk[n, 0, 0], dk[n, 0, 1] = d["z0"], d["z1"]
A = lambda a, n: np.array(a, float).reshape(-1, n)
F, K = grow(zz, uu, hh, cx, by, gnd, G, CR, T_num, T_arr, A(BALLS, 6), A(WELLS, 9), A(SLITS, 6), A(POSTS, 7), A(BLOCKS, 9), A(ARCS, 8), LANE, dk, FRONT, BACK, DEEP)
say("grown", F.shape, "ice share", round(float((F > 0).mean()), 2))
np.savez(OUT / "field.npz", F=F.astype(np.float16), K=K, zz=zz, uu=uu, hh=hh, cx=cx, by=by, gnd=gnd, G=G, CR=CR, wells=A(WELLS, 9), sun_wells=np.array([abs(w[4] - .4204) < .01 for w in WELLS]))
say("field kept")
