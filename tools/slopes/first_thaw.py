"""First Thaw: one gigantic open mountain, from deep winter on the summit down to a lake in spring. No gates, no rails, nothing built: only snow, rock, wood and water.

A real height field, not a canyon: GROUND.h is the ridden surface every CELL metres. tools/thaw_maps.py paints and lights it, tools/thaw_scatter.py sets trees,
rocks and streams, tools/ThawBuild.cs puts it into Unity, tools/thaw_ride.py sends test riders down.
Mountain-local metres: x right, y up, z down the mountain; the start is at (0, 0, 22). u is x from the middle of the valley.
"""
import heapq
import math
import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output/first_thaw"
os.environ.setdefault("NUMBA_CACHE_DIR", str(OUT / "cache"))
sys.path.insert(0, str(ROOT / "tools"))
sys.dont_write_bytecode = True
from numba import njit, prange
from scipy.ndimage import grey_opening, gaussian_filter, map_coordinates
from village_course import pchip, smooth

ID, NAME = "first_thaw", "First Thaw"
CELL = 4.0
X0, Z0, NX, NZ = -1536.0, -768.0, 769, 1537  # the inner field
FAR, FX0, FZ0, FN = 32.0, -16384.0, -14080.0, 1024  # the world round it
START, FINISH = 28.0, 4196.0
LAKE = -1345.0
SEED = 7
SUN = np.array([-.62, .60, .50]) / np.linalg.norm([-.62, .60, .50])  # as AlpSun in Alp.hlsl for the third mood: over the riders' left shoulder it would leave the hut's front in the dark

GRADE = [(-800, .1), (20, .02), (29, .03), (35, .42), (60, .50), (300, .52), (560, .50), (690, .34), (780, .20), (1040, .19), (1110, .34), (1180, .50), (1620, .53), (1760, .47), (1960, .33), (2250, .25), (2500, .25), (2620, .31), (3000, .30), (3300, .27), (3600, .22), (3900, .19), (4100, .13), (4200, .05), (4400, 0), (5600, 0)]
CENTRE = [(-800, 0), (30, 0), (500, -30), (1000, -70), (1600, 20), (2200, 70), (2800, 10), (3400, -70), (4000, -30), (4400, 0), (5600, 0)]
WIDTH = [(-800, 640), (0, 640), (700, 600), (1130, 540), (1650, 540), (2100, 620), (2600, 600), (3300, 540), (3900, 560), (4300, 640), (5000, 700), (5600, 760)]
CREST = [(-800, -60), (0, -30), (400, -70), (800, -170), (1300, -300), (1900, -430), (2500, -600), (3100, -760), (3700, -960), (4300, -1110), (4900, -1170), (5600, -1150)]  # height of the two side ridges

# a wind lip: x from, x to, z in the middle, step, kick, landing length, bend (how much its ends hang down the hill), skew
LIPS = [
    (-330, -90, 236, 3.0, 2.8, 90, 26, -.10), (110, 330, 262, 3.5, 3.0, 95, 30, .10), (-60, 70, 384, 4.0, 3.8, 110, 14, 0), (-540, -370, 420, 4.5, 3.0, 110, 26, 0), (330, 540, 470, 5.0, 3.2, 120, 34, 0), (-240, 40, 566, 8.5, 4.4, 150, 40, .06),
    (-200, 60, 1052, 9.0, 4.6, 150, 24, 0), (-520, -330, 1010, 5.0, 3.0, 110, 20, 0),
    (-420, -160, 1812, 8.0, 4.6, 150, 36, -.05), (60, 330, 1786, 9.5, 5.0, 160, 40, .05), (-140, 60, 1960, 7.0, 4.2, 130, 24, 0), (350, 520, 1930, 4.0, 3.0, 90, 20, 0), (-540, -380, 2010, 4.0, 3.0, 90, 20, 0),
    (-80, 240, 2300, 7.5, 4.6, 130, 34, 0), (-380, -170, 2370, 6.0, 4.0, 110, 26, 0),
    (-330, -210, 2742, 4.0, 2.8, 80, 14, 0), (130, 260, 2790, 6.5, 4.0, 115, 14, 0), (-110, 20, 2900, 7.0, 4.4, 125, 16, 0), (320, 470, 3010, 4.5, 2.8, 85, 14, 0), (-470, -330, 3080, 4.0, 2.8, 80, 14, 0), (60, 200, 3170, 4.5, 2.8, 85, 16, 0),
    (-230, -70, 3330, 5.5, 3.6, 100, 16, 0), (180, 330, 3400, 3.5, 2.6, 75, 16, 0), (-60, 90, 3600, 3.0, 2.4, 70, 14, 0),
]
# cliffs in the snow: x, z, half width, height
DROPS = [(-160, 330, 34, 11), (230, 372, 40, 14), (-420, 300, 46, 16), (440, 340, 44, 15), (60, 500, 30, 9), (-330, 610, 40, 12), (300, 620, 44, 13),
         (-250, 2660, 30, 9), (60, 2700, 34, 11), (350, 2720, 36, 12), (-430, 2840, 34, 10), (200, 2960, 30, 9), (-180, 3010, 34, 11), (420, 3140, 30, 8), (-20, 3080, 28, 8)]
# couloirs through the rock band: [(z, u)], half width
COULOIRS = [([(1100, -440), (1250, -470), (1400, -440), (1660, -430)], 34), ([(1100, -330), (1220, -310), (1330, -270), (1440, -300), (1660, -290)], 16), ([(1100, -170), (1260, -160), (1420, -120), (1660, -150)], 19),
            ([(1100, -20), (1250, -10), (1400, 5), (1660, 0)], 15), ([(1100, 120), (1230, 150), (1380, 120), (1660, 150)], 24), ([(1100, 270), (1240, 290), (1340, 330), (1460, 300), (1660, 290)], 16), ([(1100, 410), (1300, 430), (1660, 450)], 38)]
# natural half pipes: [(z, u)], half width, depth
GULLIES = [([(130, -210), (260, -260), (400, -210), (540, -270), (660, -230)], 24, 8), ([(120, 190), (260, 170), (420, 230), (560, 190), (680, 230)], 22, 8),
           ([(1960, -300), (2120, -250), (2280, -310), (2440, -250), (2600, -320), (2780, -370), (2960, -310), (3140, -370), (3300, -330)], 26, 11),
           ([(2060, 10), (2240, -40), (2420, 30), (2600, -20), (2780, 60), (2960, 100), (3140, 20), (3320, 60), (3500, 10), (3700, 20)], 27, 12),
           ([(1980, 330), (2160, 290), (2340, 360), (2520, 280), (2700, 230), (2880, 310), (3060, 250), (3260, 320), (3440, 270)], 24, 10)]
CREVASSES = [([(800, -330), (850, -250), (905, -200), (960, -190)], 6.5, 11), ([(770, 60), (830, 130), (880, 230), (940, 270)], 6.5, 12), ([(860, -40), (910, 30), (960, 60), (1010, 64)], 6, 10), ([(820, 330), (880, 390), (950, 410)], 6, 11)]
PILLOWS = [(-90, 2560, 80, 130), (170, 2590, 70, 140), (-380, 2680, 80, 150), (440, 2860, 80, 140), (-60, 2830, 60, 110), (120, 3040, 70, 120), (-260, 3190, 80, 120), (300, 3240, 70, 110), (-300, 520, 70, 110), (380, 560, 70, 100)]  # x, z, half sizes: boulders under deep snow
# tongues of snow that last down to the lake: [(z, x)], half width at the top and at the shore
TONGUES = [([(3300, 40), (3480, -30), (3660, 40), (3820, -40), (3980, 30), (4110, -10), (4260, 0)], 58, 24), ([(3260, -330), (3440, -270), (3600, -350), (3780, -250), (3900, -280), (4020, -200), (4110, -110), (4180, -40), (4260, -20)], 44, 20), ([(3280, 330), (3460, 260), (3600, 330), (3780, 200), (3940, 250), (4080, 190), (4260, 215)], 44, 17), ([(3560, 20), (3680, 120), (3800, 200), (3900, 235), (4000, 230)], 34, 22), ([(3240, -520), (3420, -480), (3600, -500), (3760, -400), (3860, -300), (3940, -260)], 40, 26), ([(3260, 520), (3440, 470), (3620, 500), (3780, 380), (3900, 290), (3980, 250)], 40, 24)]
STREAMS = [([(3180, -200), (3320, -170), (3460, -200), (3600, -160), (3740, -190), (3880, -140), (4020, -160), (4140, -110), (4240, -120)], 3.4), ([(3300, 170), (3440, 150), (3580, 180), (3720, 130), (3860, 150), (4000, 120), (4120, 140), (4240, 110)], 3.0), ([(3420, -470), (3600, -440), (3780, -470), (3940, -410), (4100, -400), (4250, -360)], 2.6)]


# ---- noise -----------------------------------------------------------------
@njit(cache=True)
def _g(ix, iz, seed):
    h = (ix * 374761393 + iz * 668265263 + seed * 1274126177) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    a = ((h ^ (h >> 16)) & 0xffff) / 65536 * 6.283185307
    return math.cos(a), math.sin(a)


@njit(cache=True)
def _gn(x, z, seed):
    ix, iz = math.floor(x), math.floor(z)
    fx, fz = x - ix, z - iz
    ix, iz = int(ix), int(iz)
    u, v = fx * fx * fx * (fx * (fx * 6 - 15) + 10), fz * fz * fz * (fz * (fz * 6 - 15) + 10)
    a, b, c, d = _g(ix, iz, seed), _g(ix + 1, iz, seed), _g(ix, iz + 1, seed), _g(ix + 1, iz + 1, seed)
    p, q = a[0] * fx + a[1] * fz, b[0] * (fx - 1) + b[1] * fz
    r, s = c[0] * fx + c[1] * (fz - 1), d[0] * (fx - 1) + d[1] * (fz - 1)
    return 1.5 * ((p * (1 - u) + q * u) * (1 - v) + (r * (1 - u) + s * u) * v)


@njit(cache=True, parallel=True)
def _fbm(x, z, seed, octaves, kind, gain):
    out = np.empty(len(x))
    for i in prange(len(x)):
        a, f, s, w, t = 1.0, 1.0, 0.0, 1.0, 0.0
        for o in range(octaves):
            n = _gn(x[i] * f + o * 17.3, z[i] * f - o * 9.1, seed + o * 31)
            if kind == 1:  # ridged: sharp crests, detail only where the crest already stands
                n = (1 - abs(n) * 1.35)
                n = max(n, 0.0) ** 2 * w
                w = min(1.0, max(0.0, n * 1.7))
            s += a * n
            t += a
            a *= gain
            f *= 2.03
        out[i] = s / t
    return out


def noise(x, z, size, seed=0, octaves=1, ridged=False, gain=.5):
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
    return _fbm(x.ravel() / size, z.ravel() / size, SEED * 1000 + seed, octaves, int(ridged), gain).reshape(x.shape)


@njit(cache=True, parallel=True)
def _crag(x, z, seed, tilt):
    out = np.empty(len(x))
    for i in prange(len(x)):
        a, b, best, val = math.floor(x[i]), math.floor(z[i]), 1e9, 0.0
        for p in range(int(a) - 1, int(a) + 2):
            for q in range(int(b) - 1, int(b) + 2):
                r = [0.0] * 5
                for k in range(5):
                    n = (p * 374761393 + q * 668265263 + (seed + k) * 1274126177) & 0xFFFFFFFF
                    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
                    r[k] = ((n ^ (n >> 16)) & 0xFFFF) / 65535.0
                dx, dz = x[i] - p - r[0], z[i] - q - r[1]
                d = dx * dx + dz * dz
                if d < best:
                    best, val = d, r[2] * 2 - 1 + tilt * ((r[3] * 2 - 1) * dx + (r[4] * 2 - 1) * dz)
        out[i] = val
    return out


def crag(x, z, size, seed, tilt=1.5):
    """Broken rock: blocks that stand higher or lower than their neighbours, each with a flat top that leans its own way."""
    return _crag(x.ravel() / size, z.ravel() / size, SEED * 1000 + seed, tilt).reshape(x.shape)


def path_dist(path, x, z):
    """Sideways distance from a line that runs down the mountain, its slant taken out."""
    p = np.array(path, float)
    f = pchip(p[:, 0], p[:, 1])
    zz = np.clip(z, p[0, 0], p[-1, 0])
    s = (f(np.minimum(zz + 3, p[-1, 0])) - f(np.maximum(zz - 3, p[0, 0]))) / 6
    return (x - f(zz)) / np.sqrt(1 + s * s), p[0, 0], p[-1, 0]


span = lambda a, b, soft, v: smooth(a, a + soft, v) * (1 - smooth(b - soft, b, v))
_z = np.arange(-800.0, 5800, 1.0)
_h = -np.concatenate([[0], np.cumsum(pchip(*np.array(GRADE, float).T)(np.clip(_z, -800, 5600)))[:-1]])
_h -= np.interp(22, _z, _h) + .6
_h *= np.where(_z > 22, (LAKE + .5) / _h[_z == 4320][0], 1)
_h[_z < 22] = -.6
base = lambda z: np.interp(z, _z, _h)
centre, width, crest = (pchip(*np.array(k, float).T) for k in (CENTRE, WIDTH, CREST))


# ---- the world round it ------------------------------------------------------
def world(x, z):
    """Far mountains: valleys green, tops white."""
    wx, wz = noise(x, z, 5200, 1, 3) * 1300, noise(x, z, 5200, 2, 3) * 1300
    m = noise(x + wx, z + wz, 5200, 3, 7, ridged=True, gain=.52)
    d = np.hypot(x, z - 2300)
    y = -1500 + 1900 * m ** 1.25 + 260 * noise(x, z, 9000, 4, 2)
    hollow = np.exp(-((x + .12 * (z - 4700)) / 1250) ** 4 - ((z - 5500) / 1500) ** 4)  # the lake's valley opens towards the low sun and the big peaks
    y = y * (1 - hollow) + (-1352 + 95 * m + 26 * noise(x, z, 420, 29, 4)) * hollow
    lane = np.exp(-((x + 900 + .25 * (z - 5000)) / 900) ** 2) * smooth(5200, 6600, z) * (1 - smooth(9000, 12500, z))
    y = y * (1 - lane * .75) + -1330 * lane * .75
    return y + 160 * smooth(6000, 13000, d)


def step(d, s, kick, land, L=22.0, run=46.0, cut=None):
    """A wind lip: the snow rises, kicks up, breaks off and falls away under a long steep landing. d: metres past the lip."""
    top = s + kick
    cut = .42 * top if cut is None else cut
    rise = s * smooth(-run, 0, d) + kick * np.clip(1 + d / L, 0, 1) ** 2
    fall = cut * (1 - smooth(0, 7, d)) + (top - cut) * (1 - smooth(0, land, d))
    return np.where(d <= 0, rise, fall)


a_ = np.abs
POOL = 4630  # z of the lake's middle


def pool(X, Z):
    """How far from the middle of the lake, and how far its shore is there."""
    ang = np.arctan2(X, (Z - POOL) * 1.27)
    return np.hypot(X * .92, (Z - POOL) * 1.27), 545 + 44 * np.sin(ang * 3 + 1) + 26 * np.sin(ang * 5) + 34 * noise(X, Z, 170, 25, 2) + 150 * noise(X, Z, 380, 47, 3) * smooth(330, 720, np.hypot(X, Z - 4190))  # bays and tongues of land, but not where the snow runs in


def build():
    x, z = X0 + CELL * np.arange(NX), Z0 + CELL * np.arange(NZ)
    X, Z = np.meshgrid(x, z)
    calm = smooth(60, 260, np.hypot(X, Z - 22))
    u0 = X - centre(Z)
    u = u0 + calm * (52 * noise(X, Z, 430, 40, 2) + 15 * noise(X, Z, 105, 41, 2))  # nothing on a mountain runs straight
    hand = np.sign(u0)
    w = width(Z) * (1 + .20 * noise(Z, hand * 900, 520, 42, 2) * smooth(150, 500, Z) * (1 - smooth(3700, 4100, Z)))
    spur = noise(Z + a_(u0) * .55, hand * 700, 330, 43, 2)  # shoulders reach into the valley, side bowls lie between them
    w = w - np.clip(spur, 0, 1) * 170 * smooth(300, 700, Z) * (1 - smooth(3500, 3900, Z))
    B = base(Z)
    a = np.abs(u)
    inside = 1 - smooth(w - 70, w + 60, a)
    # --- rock underneath everything
    y = B.copy()
    top = 1 - smooth(420, 760, Z)
    y -= np.abs(X) * .085 * (1 - smooth(0, 90, Z) * .0) * top * smooth(20, 120, np.abs(X))  # the summit is the highest point, the ridge sinks to both sides
    y += 24 * (noise(X + 40 * noise(X, Z, 260, 10), Z * .30, 210, 11, 4, ridged=True) - .42) * span(90, 760, 130, Z) * smooth(20, 90, np.hypot(X, Z - 22))
    y += (noise(X, Z, 230, 12, 3) * 11 + noise(X, Z, 80, 13, 2) * 2.8 + np.abs(noise(X, Z, 150, 26, 2)) * 13 * smooth(3300, 3600, Z)) * smooth(90, 240, Z) * (1 - smooth(3950, 4170, Z))
    bowl = smooth(1640, 1900, Z) * (1 - smooth(2450, 2900, Z))
    y += bowl * .00034 * np.minimum(a, 640) ** 2 * (1 + .25 * noise(X, Z, 300, 14, 2))
    y += span(700, 1130, 90, Z) * .00016 * a ** 2
    # the rock band: a wall of towers, cut by couloirs
    head, tail = noise(X, Z * .3, 130, 15, 2) * 95, noise(X, Z * .3, 110, 16, 2) * 120
    mass = smooth(1110, 1215, Z + head) * (1 - smooth(1500, 1610, Z + tail))
    tall = (26 + 50 * noise(X, Z, 150, 17, 3, ridged=True) + 26 * noise(X, Z, 62, 18, 2)) * (.75 + .5 * smooth(1180, 1500, Z))
    cut = np.ones_like(X)
    for p, half in COULOIRS:
        d, z0, z1 = path_dist(p, u, Z)
        h = half * (1 + 1.5 * (1 - smooth(1100, 1230, Z)) + 1.3 * smooth(1480, 1650, Z)) * (1 + .16 * noise(Z, Z * 0, 60, int(half) + 40))
        cut = np.minimum(cut, smooth(h, h + 13 + 14 * np.clip(noise(X, Z, 80, 44) + .3, 0, 1), np.abs(d) + 5 * noise(X, Z, 26, 19, 3)))
    y += mass * tall * cut * smooth(-.42, .12, noise(X, Z, 210, 46, 2) + .55 * noise(X, Z, 90, 47, 2))  # here and there the wall sinks into the snow
    # side ridges, with ribs and gullies running down them
    reach = 380 + 90 * noise(Z, hand * 300, 600, 27, 2) * smooth(200, 500, Z)
    t = np.clip((a - w) / reach, 0, 3)
    C = crest(Z) + 210 * (noise(X * .5, Z, 560, 20, 5, ridged=True, gain=.55) - .42) + 50 * noise(Z, hand * 50, 300, 21, 2)
    rise = np.maximum(C - y, 30)
    side = np.where(t < 1, t ** 1.5, 1.0)
    rib = noise(X * .6 + 60 * noise(X, Z, 200, 45), Z + a * .45, 210, 22, 6, ridged=True, gain=.55) - .4
    y = y + rise * side + rib * 78 * np.minimum(t * 1.8, 1) * smooth(-60, 120, Z)
    out = np.where(t > 1, (t - 1) * reach, 0)
    y -= out * .85 - 70 * rib * np.minimum(out / 200, 1)
    # behind the summit it falls away
    back = np.clip(-4 - Z + 9 * noise(X, X * 0, 70, 23, 2) * smooth(20, 80, np.abs(X)), 0, None)
    y -= back * 1.05 + 90 * noise(X, Z, 230, 24, 6, ridged=True, gain=.55) * np.minimum(back / 160, 1)
    # the lake's bowl, and green shoulders round it
    r, R = pool(X, Z)
    shore = smooth(R - 95, R + 10, r)
    hill = np.clip(r - R, 0, None)
    W = world(X, Z)
    lakey = np.where(r < R, LAKE - .22 - 16 * (1 - shore) ** 1.5 - .5 * (1 - smooth(R - 60, R, r)), LAKE - .2 + .055 * hill + .00026 * np.minimum(hill, 900) ** 2)
    k = (1 - smooth(0, 150 + 130 * smooth(300, 700, np.abs(X)), r - R)) * (Z > 3800)
    foot = np.minimum(np.maximum(y, lakey - 2 + 10 * noise(X, Z, 140, 28, 3) * smooth(20, 200, r - R)), lakey + 700)
    y = np.where(Z > 4100, foot + 0 * k, y)
    y = y * (1 - k) + lakey * k
    y = np.where((Z > 4600), y * (1 - smooth(4600, 5000, Z)) + np.clip(W, lakey, lakey + .10 * hill) * smooth(4600, 5000, Z), y)
    y = np.where(r < R, lakey, y)
    edge = np.minimum.reduce([X - X0, -X0 - X, Z - Z0, Z0 + CELL * (NZ - 1) - Z])
    gone = 1 - smooth(0, 420, edge)
    y = y * (1 - gone) + W * gone
    # weather: water has cut the slopes nobody rides
    rough = np.clip(1 - inside * .97, 0, 1) * smooth(40, 200, np.hypot(X, Z - 22)) * np.where(r < R + 30, 0, 1)
    y = erode(y, rough, 260000, 5)
    for p, half in COULOIRS[:0]:
        pass
    # --- snow over it: fills the hollows, rounds the edges, leaves the steepest rock bare
    fine = y + (noise(X, Z, 34, 30, 4, ridged=True) - .4) * 9 * np.clip(mass * cut + np.minimum(t * 2, 1) * .8, 0, 1)
    # bare walls weather in steps: a ledge, a riser, a ledge
    face = np.clip(mass * cut + np.minimum(t * 2, 1) * .8, 0, 1)
    s = fine / 21 + noise(X, Z, 90, 36, 3) * 1.3 + X * .004
    f = s - np.floor(s)
    fine += face * 21 * .40 * (smooth(.40, 1, f) - f)
    wx, wz = X + 7 * noise(X, Z, 24, 37, 2), Z * .8 + 7 * noise(X, Z, 24, 38, 2)
    fine += face * (crag(wx, wz, 38, 1) * 8.5 + crag(wx, wz, 15, 7) * 3.2)
    blunt = grey_opening(fine, size=(4, 4))  # a needle one square wide is no rock
    fine = np.where(face > 0, np.minimum(fine, blunt + 2.5), fine)
    snow = gaussian_filter(y, 2.0) + .5
    s = inside[..., None][..., 0]
    snow += s * (noise(X, Z, 26, 31, 2) * .55 + noise(X, Z, 13, 32) * .18) * smooth(60, 160, Z) * (1 - smooth(4040, 4160, Z))
    for i, (a0, a1, zl, s0, kick, land, bend, skew) in enumerate(LIPS):
        m, half = (a0 + a1) / 2, (a1 - a0) / 2
        q = (X - m) / half
        line = zl + bend * q * q + skew * (X - m) + 5 * noise(X, X * 0, 60, 50 + i)
        snow += step(Z - line, s0, kick, land) * (1 - smooth(.62, 1, np.abs(q)))
    cliff = np.zeros_like(X)
    for i, (cx, cz, half, high) in enumerate(DROPS):
        q = (X - cx) / (half * 1.35)
        line = cz + 26 * q * np.abs(q) * (1 if i % 2 else -1) + 13 * noise(X, X * 0, 34, 80 + i, 3)
        k = 1 - smooth(.45, 1, np.abs(q + .25 * noise(Z, X * 0, 40, 60 + i)) + .22 * noise(X, Z, 22, 81 + i, 2))
        d = Z - line
        snow += step(d, high * .62, high * .16, high * 8, L=16, run=34, cut=high * .62) * k
        cliff = np.maximum(cliff, k * span(-1, 13, 4, d))
    for p, half, deep in GULLIES:
        d, z0, z1 = path_dist(p, u, Z)
        half = half * (1 + .34 * noise(X, Z, 130, int(deep) + 60, 2))
        deep = deep * (.8 + .5 * noise(X * .3, Z, 150, int(deep) + 70))
        q, k = np.abs(d) / half, span(z0, z1, 60, Z)
        snow -= k * deep * np.clip(1 - q ** 2.4, 0, 1)
        snow += k * 1.6 * np.exp(-((q - 1.16) / .2) ** 2)
    ice = np.zeros_like(X)
    for p, half, deep in CREVASSES:
        d, z0, z1 = path_dist([(q[0], q[1]) for q in p], u, Z)
        k = smooth(z0, z0 + 30, Z) * (1 - smooth(z1 - 50, z1, Z))
        q = np.abs(d) / half
        snow -= k * deep * np.clip(1.25 - q ** 3, 0, 1)
        snow += k * .8 * np.exp(-((q - 1.6) / .4) ** 2)
        ice = np.maximum(ice, k * (1 - smooth(.8, 1.25, q)))
    for i, (px, pz, ax, az) in enumerate(PILLOWS):
        m = np.clip(1 - np.maximum(((X - px) / ax) ** 4 + ((Z - pz) / az) ** 4, 0), 0, 1) ** .7
        n = noise(X, Z * .8, 15, 100 + i)
        snow += m * (np.clip(n, -.1, 1) * 5.2 + .4 * noise(X, Z, 9, 101 + i))
    # serac steps where the glacier breaks off, on the right
    ser = span(120, 460, 60, X) * span(1010, 1120, 34, Z + 14 * noise(X, X * 0, 50, 120))
    f = np.modf((Z + 16 * noise(X, X * 0, 44, 121, 2)) / 34)[0]
    snow += ser * (np.abs(f) * 9 - 4)
    ice = np.maximum(ice, ser * smooth(.80, .93, np.abs(f)))
    # tongues and streams at the melt
    tongue = np.zeros_like(X)
    for p, h0, h1 in TONGUES:
        d, z0, z1 = path_dist([(q[0], q[1]) for q in p], X, Z)
        d = d + 26 * noise(X * .4, Z, 120, int(h0) + 170, 2) * (1 - smooth(4050, 4200, Z))
        h = np.interp(Z, [z0, z1], [h0, h1]) * (1 + .62 * noise(X, Z, 150, int(h0) + 130, 3))
        k = smooth(z0 - 160, z0 + 200, Z) * (1 - smooth(4236, 4262, Z))
        q = np.abs(d) / h + .34 * noise(X, Z, 38, int(h0) + 210, 3) + .5 * smooth(4150, 4250, Z + 26 * noise(X, Z, 30, 211, 2)) * (1 if abs(p[-1][1]) > 30 else .3)
        tongue = np.maximum(tongue, k * (1 - smooth(.78, 1.05, q)))
        snow += k * (1.2 * (1 - smooth(.4, 1.5, q)) - .8) * (1 - smooth(4120, 4200, Z))
    brook = np.zeros_like(X)
    for i, (p, half) in enumerate(STREAMS):
        d, z0, z1 = path_dist(p, X, Z)
        d = d + 5 * noise(Z, Z * 0, 40, 140 + i)
        k = smooth(z0, z0 + 40, Z) * (1 - smooth(4170, 4215, Z))
        snow -= k * 1.5 * np.exp(-(d / (half * 1.5)) ** 2)
        brook = np.maximum(brook, k * np.exp(-(d / half) ** 2))
    bare = fine - snow
    wall = np.clip(mass * cut + np.minimum(t * 2.4, 1) * (Z > -900) + np.minimum(back / 30, 1), 0, 1)
    h = np.where(wall > 0, np.maximum(snow, fine * wall + snow * (1 - wall)), snow)
    # the start: a level place for the boards
    k = (1 - smooth(20, 34, np.abs(X))) * smooth(-6, 2, Z) * (1 - smooth(29, 34, Z))
    h = h * (1 - k) + (-.6 - .02 * (Z - 22)) * k
    q = perch(X, Z, h)
    near = (1 - smooth(120, 200, q["d"])) * (1 - smooth(70, 130, Z)) * (1 - smooth(130, 200, -X))
    h = q["low"]
    h = np.where((q["d"] > -1) & (near > 0), np.maximum(h, h * (1 - near) + q["up"] * near), h)
    wall = np.maximum(wall, smooth(12, 40, q["d"]) * near * smooth(4, 20, q["up"] - q["low"]))
    cliff = np.maximum(cliff, q["face"])
    far = np.maximum(smooth(150, 420, out), smooth(60, 250, back)) * .9  # nobody rides the far sides: calm them
    h = h * (1 - far) + gaussian_filter(h, 2.2) * far
    wet = r < R + 4
    h = np.where(wet & (Z > 4100), lakey, h)
    h = h * (1 - gone) + W * gone
    for px, pz, pr in ((286, 1322, 34), (584, 730, 40), (-78, 1580, 26)):  # saddles in the rock that held riders fast
        k = np.exp(-(((X - px) ** 2 + (Z - pz) ** 2) / pr ** 2) ** 2)
        h = h * (1 - k) + gaussian_filter(h, 7) * k
    ridden = (inside > .02) & (Z > 30) & (Z < 4300)
    h = drain(h, ridden)
    return dict(X=X, Z=Z, u=u, h=h, bare=np.maximum(bare, 0), wall=wall, cliff=cliff, ice=ice, tongue=tongue, brook=brook, inside=inside, gone=gone, lake=np.clip((R - r) / 40, -1, 1), hill=hill, mass=mass * cut)


def edge_of(X, Z):
    """How far out over the hut's cliff a place is: below 0 on its rock shelf, above 0 past the edge. The snow spur in front of it (second number: metres to its side) runs down through the cliff."""
    left = -X - 14 + 1.4 * noise(X, Z, 15, 411, 2)
    front = Z - 23 + .30 * np.clip(np.abs(X) - 13, 0, None) + 2.4 * noise(X, Z, 17, 412, 2)
    e = np.maximum(left, front) + np.clip(np.minimum(left, front) + 7, 0, 7) ** 2 / 28  # a rounded corner
    return e, np.abs(X + .02 * (Z - 22)) - 11.5 - .27 * np.clip(Z - 20, 0, None) - 1.6 * noise(X, Z, 24, 413, 2) * smooth(26, 40, Z)


def perch(X, Z, h):
    """The hut's place: a shelf of rock in the mountain's side. Behind it and to the right the mountain goes on up, to the left and in front it breaks off, and a spur of snow leads down
    from it into the run. h: the ground as it was. Returns low (shelf, cliff, spur and the bowl under them), up (the mountain, as a height), d (how far into the mountain), face (bare cliff), e."""
    bx = 23 + 4 * smooth(-2, 22, Z) + .85 * np.clip(Z - 24, 0, None)
    right = np.where(Z < -2, np.hypot(X, Z + 2) - 23, X - bx) - 9 * smooth(16, 30, Z)
    d = np.where(X > 0, right, np.minimum(np.hypot(X, Z + 2) - 23, -Z - 25 - .12 * np.clip(-X - 20, 0, None) + .0062 * np.clip(-X - 34, 0, None) ** 2)) + 2.2 * noise(X, Z, 26, 400, 2) * smooth(0, 12, np.maximum(np.abs(X) - 20, -Z - 22))
    e, side = edge_of(X, Z)
    out = smooth(0, 5.5, e)
    foot = -24 - .20 * (Z - 10) + 1.1 * noise(X, Z, 30, 414, 2) + .0016 * np.clip(np.abs(X + 20) - 45, 0, None) ** 2
    m = (1 - smooth(80, 160, np.abs(X + 15))) * (1 - smooth(92, 150, Z))
    behind = 1 - smooth(-5, 40, Z)  # the old ground falls away there: the bowl goes on level until the mountain stands on it
    bowl = np.minimum(h, h * (1 - m) + foot * m) * (1 - behind) + (np.maximum(h, foot + 6 * smooth(60, 150, -X)) * (1 - m) + foot * m) * behind
    scree = 7 * (1 - smooth(4, 20, e)) * smooth(2, 5, e) * (.7 + .6 * noise(X, Z, 13, 415, 2))  # what has fallen lies at its foot
    shelf = -.6 - .02 * (np.clip(Z, -2, 40) - 22) - .7 * (1 - smooth(8, 16, Z)) - 1.3 * (1 - smooth(-15.5, -11, X)) * (1 - smooth(11, 15, Z))  # under the hut's own snow, lower still under its terrace
    spur = smooth(0, 5 + .30 * np.clip(Z - 24, 0, None), side)  # 0 on it, its sides grow gentler on the way down
    k = out * np.where(Z > 14, np.maximum(spur, 1 - smooth(14, 20, Z)), 1)
    ground = np.where(Z < 21, shelf, np.where(e < 0, shelf, h)) * (1 - smooth(20, 26, Z)) + h * smooth(20, 26, Z)
    low = ground * (1 - k) + np.minimum(bowl + scree, ground) * k
    inside_ = (np.maximum(np.abs(X), np.abs(Z)) < 260)
    fade = (1 - smooth(130, 215, np.abs(X))) * (1 - smooth(110, 170, -Z))
    low = low * fade + h * (1 - fade)
    low = np.where(inside_, np.where((d > 0) & (e < 0) & (Z < 24), shelf, low), h)
    # the mountain
    turn = np.arctan2(np.abs(X), -(Z + 2))  # 0 behind the hut
    top = 34 + 62 * (1 - smooth(.15, 1.75, turn)) + 34 * (noise(X, Z, 92, 401, 4, ridged=True) - .42) + 12 * np.sign(X) * smooth(.3, 1.2, turn)
    top = top * (1 - smooth(26, 118, Z + 9 * noise(X, Z, 50, 402, 2))) * (1 - .55 * smooth(70, 170, -X))
    rib = (noise(X, Z, 46, 403, 3, ridged=True) - .42) * 6 + noise(X, Z, 17, 404, 2) * .8
    q = np.clip(d, 0, None)
    # snow up to where it can lie, and through it bands of rock that come and go
    band = lambda at, s: smooth(0, 5.5, d - at - 9 * noise(X, Z, 70, s, 2)) * smooth(-.12, .22, noise(X, Z, 58, s + 1, 2))
    rise = q * q / (q + 15) * .74 + rib * smooth(9, 34, d) + 11 * band(30, 405) + 15 * band(56, 407)
    crest = top - .55 * np.clip(d - 84, 0, None) - 45 * smooth(120, 260, d)
    b = np.clip(.5 + .5 * (crest - rise) / 16, 0, 1)
    up = np.maximum(crest * (1 - b) + rise * b - 16 * b * (1 - b), -80 * smooth(60, 200, d)) + 1.0 * smooth(0, 9, d) * (d > 0)
    up = up + np.where(X > 0, -.6 + (foot + .6) * smooth(17, 42, Z), -.6 + (np.maximum(foot, -24) + .6) * (1 - smooth(-62, -20, X)))
    drop = ground - np.minimum(bowl + scree, ground)
    return dict(low=low, up=up, d=d, e=e, side=side, face=np.clip(4 * k * (1 - k), 0, 1) * smooth(5, 12, drop) * (Z < 70), drop=drop)


def massif(X, Z, h, d):
    """The great mountain that stands over the hut: three summits behind it, their ribs and walls, as a height that h is raised to. d: how far into the mountain (perch)."""
    turn = lambda x, z, k: np.arctan2(X - x, Z - z)
    up = np.full(X.shape, -9999.0)
    for x, z, high, wide, seed in ((-45, -462, 580, 505, 420), (300, -455, 385, 395, 430), (-345, -500, 405, 400, 440)):
        r = np.hypot((X - x) * .82, Z - z)
        a = np.arctan2(X - x, Z - z)
        rib = noise(np.cos(a) * 260 + x, np.sin(a) * 260 + r * .22, 150, seed, 3, ridged=True) - .42  # ridges that run down from the top
        t = np.clip(r / (wide * (1 + .42 * rib * smooth(20, 160, r))), 0, 1)
        y = high * (1 - t) ** 1.45
        up = np.maximum(up, y) + 9 * np.exp(-((up - y) / 28) ** 2)
    rough = smooth(30, 190, up)
    up = up + rough * ((noise(X + .3 * Z, Z, 128, 450, 4, ridged=True) - .42) * 52 + (noise(X, Z, 44, 451, 3, ridged=True) - .42) * 10)
    layer = up / 62 + .9 * noise(X, Z, 240, 452, 2) + .12 * X / 62  # beds of rock that lean: snow lies on each, a wall stands under it
    up = up + rough * 8.6 * np.sin(layer * 2 * np.pi) * (.55 + .9 * np.clip(noise(X, Z, 150, 453, 2) + .4, 0, 1))
    up = up - 1.7 * np.clip(-Z - 560, 0, None) - 1.5 * np.clip(np.abs(X) - 470, 0, None)  # its far sides fall away
    up = up - 1.0 * np.clip(-X - 70, 0, None) * smooth(-300, -70, Z) - .5 * np.clip(X - 200, 0, None) * smooth(-300, -70, Z)
    k = smooth(9, 62, d) * (1 - smooth(-60, -14, Z))
    return h + (np.maximum(up, h) - h) * k


@njit(cache=True)
def _drops(h, m, n, seed):
    np.random.seed(seed)
    H, W = h.shape
    for _ in range(n):
        x, z = np.random.random() * (W - 3) + 1, np.random.random() * (H - 3) + 1
        dx = dz = 0.0
        v, water, sed = 1.0, 1.0, 0.0
        for _s in range(60):
            i, j = int(z), int(x)
            if i < 1 or j < 1 or i > H - 3 or j > W - 3:
                break
            fz, fx = z - i, x - j
            a, b, c, d = h[i, j], h[i, j + 1], h[i + 1, j], h[i + 1, j + 1]
            gx, gz = (b - a) * (1 - fz) + (d - c) * fz, (c - a) * (1 - fx) + (d - b) * fx
            y = (a * (1 - fx) + b * fx) * (1 - fz) + (c * (1 - fx) + d * fx) * fz
            dx, dz = dx * .1 - gx * .9, dz * .1 - gz * .9
            l = math.sqrt(dx * dx + dz * dz)
            if l < 1e-6:
                break
            dx, dz = dx / l, dz / l
            x2, z2 = x + dx, z + dz
            i2, j2 = int(z2), int(x2)
            if i2 < 1 or j2 < 1 or i2 > H - 3 or j2 > W - 3:
                break
            fz2, fx2 = z2 - i2, x2 - j2
            y2 = (h[i2, j2] * (1 - fx2) + h[i2, j2 + 1] * fx2) * (1 - fz2) + (h[i2 + 1, j2] * (1 - fx2) + h[i2 + 1, j2 + 1] * fx2) * fz2
            fall = y2 - y
            cap = max(-fall, .02) * v * water * 2.2
            k = m[i, j]
            if sed > cap or fall > 0:
                q = min(fall, sed) if fall > 0 else (sed - cap) * .3
                sed -= q
                q *= 1 if k > 0 else 0
                h[i, j] += q * (1 - fx) * (1 - fz)
                h[i, j + 1] += q * fx * (1 - fz)
                h[i + 1, j] += q * (1 - fx) * fz
                h[i + 1, j + 1] += q * fx * fz
            else:
                q = min((cap - sed) * .3, -fall) * k
                sed += q
                for e in range(-1, 3):
                    for f in range(-1, 3):
                        w = max(0.0, 1.8 - math.sqrt((e - fz) ** 2 + (f - fx) ** 2)) / 6.1
                        h[i + e, j + f] -= q * w
            v = math.sqrt(max(.01, v * v * .9 - fall * .35))
            v = min(v, 4.0)
            water *= .97
            x, z = x2, z2


@njit(cache=True)
def drain(h, ridden):
    """No hole a rider could sit in: from the lake upwards every ridden cell gets a way down (a priority flood; hollows fill until they run out)."""
    H, W = h.shape
    h, done = h.copy(), np.zeros((H, W), np.bool_)
    heap = [(0.0, 0, 0)]
    heap.pop()
    for i in range(H):
        for j in range(W):
            if not ridden[i, j]:
                done[i, j] = True
                continue
            if i < H - 1 and i > 0 and 0 < j < W - 1 and not ridden[i + 1, j]:
                heapq.heappush(heap, (h[i, j], i, j))
                done[i, j] = True
    while heap:
        y, i, j = heapq.heappop(heap)
        for a in range(-1, 2):
            for b in range(-1, 2):
                p, q = i + a, j + b
                if p < 0 or q < 0 or p >= H or q >= W or done[p, q]:
                    continue
                done[p, q] = True
                h[p, q] = max(h[p, q], y + .16 * math.sqrt(a * a + b * b))
                heapq.heappush(heap, (h[p, q], p, q))
    return h


def erode(h, m, n, seed):
    h = h.copy()
    _drops(h, m, n, seed)
    return h


def world_field():
    x, z = FX0 + FAR * np.arange(FN), FZ0 + FAR * np.arange(FN)
    X, Z = np.meshgrid(x, z)
    y = erode(world(X, Z), np.ones_like(X), 160000, 9)
    high = smooth(-1250, -500, y)  # what water rounded off, frost has split again
    y = y + high * ((noise(X, Z, 1500, 33, 5, ridged=True, gain=.58) - .38) * 330 + (noise(X + .4 * Z, Z, 330, 34, 3, ridged=True, gain=.6) - .4) * 95)
    return X, Z, y


def sample(h, x, z):
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
    y = map_coordinates(h, [np.atleast_1d(z - Z0) / CELL, np.atleast_1d(x - X0) / CELL], order=1, mode="nearest")
    return y if x.ndim else float(y[0])


def load(fresh=False):
    f = OUT / "ground.npz"
    if fresh or not f.exists():
        g = build()
        _, _, F = world_field()
        # both fields agree where they meet: the inner one eases into the outer one's straight lines
        X, Z = g["X"], g["Z"]
        W = map_coordinates(F, [(Z - FZ0) / FAR, (X - FX0) / FAR], order=1, mode="nearest")
        edge = np.minimum.reduce([X - X0, -X0 - X, Z - Z0, Z0 + CELL * (NZ - 1) - Z])
        k = 1 - smooth(0, 380, edge)
        g["h"] = g["h"] * (1 - k) + W * k
        i, j = np.meshgrid(np.arange(FN), np.arange(FN), indexing="ij")
        fx, fz = FX0 + FAR * j, FZ0 + FAR * i
        near = (np.abs(fx) < 1400) & (np.abs(fz + 400) < 1000)  # the mountain over the hut stands in both fields
        F[near] = massif(fx[near], fz[near], F[near], np.hypot(fx[near], fz[near] + 2) - 23)
        old = g["h"].copy()
        g["h"] = massif(X, Z, g["h"], perch(X, Z, g["h"])["d"])
        g["high"] = g["h"] - old
        into = (fx > X0) & (fx < -X0) & (fz > Z0) & (fz < Z0 + CELL * (NZ - 1))
        F[into] = sample(g["h"], fx[into], fz[into])
        g["far"] = F
        OUT.mkdir(parents=True, exist_ok=True)
        np.savez(f, **{k: v.astype(np.float32) for k, v in g.items() if k not in ("X", "Z")})
    d = dict(np.load(f))
    x, z = X0 + CELL * np.arange(NX), Z0 + CELL * np.arange(NZ)
    d["X"], d["Z"] = np.meshgrid(x, z)
    return d


if __name__ == "__main__":
    import time
    t = time.time()
    ex, ez = np.meshgrid(np.arange(-45, 45.01, .25), np.arange(-45, 80.01, .25))
    e, side = edge_of(ex, ez)
    np.savez(OUT / "edge.npz", off=np.where(ez > 20, np.minimum(e, side), e).astype(np.float32))  # the hut's cliff for tools/hub_bowl.py: metres past the edge
    g = load(True)
    h, m = g["h"], (np.abs(g["u"]) < width(g["Z"]) - 40) & (g["Z"] > 40) & (g["Z"] < 4150)
    gz, gx = np.gradient(h, CELL)
    s = np.degrees(np.arctan(np.hypot(gx, gz)))
    print(f"{time.time() - t:.1f}s  heights {h.min():.0f} to {h.max():.0f}; far {g['far'].min():.0f} to {g['far'].max():.0f}; ridden slope median {np.median(s[m]):.0f}, p90 {np.percentile(s[m], 90):.0f}, max {s[m].max():.0f} degrees")
