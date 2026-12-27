"""The Village Run as numbers: one source for terrain, cliffs, gullies, rails, gates and checks.

Hub-local Unity metres: x right, y up, z down the mountain; u is x measured from the centre line.
Never one road: the canyon swings from side to side, splits round rock islands into a high road and a low road, and
steep cuts run straight through the inside of the bends. Mostly snow; bare ice only where ICE says so.
python tools/village_course.py [--plot] writes Assets/Alpspace/Village/course.json and checks every line.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
HUB = (0, 2560, -1250)
Z0, Z1 = 20.0, 2500.0
START, FINISH = 28.0, 2420.0
LIP = 2085.0


def pchip(xs, ys):
    """Monotone cubic through the points, as a vectorised function."""
    xs, ys = np.asarray(xs, float), np.asarray(ys, float)
    h, d = np.diff(xs), np.diff(ys) / np.diff(xs)
    m = np.zeros_like(xs)
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(xs) - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])

    def f(x):
        x = np.asarray(x, float)
        i = np.clip(np.searchsorted(xs, x, side="right") - 1, 0, len(xs) - 2)
        t = np.clip((x - xs[i]) / h[i], 0, 1)
        return ((1 + 2 * t) * (1 - t) ** 2 * ys[i] + t * (1 - t) ** 2 * h[i] * m[i]
                + t * t * (3 - 2 * t) * ys[i + 1] + t * t * (t - 1) * h[i] * m[i + 1])
    return f


def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def noise(x, z, scale, seed):
    """Smooth value noise, stable for any input."""
    x, z = np.asarray(x, float) / scale, np.asarray(z, float) / scale
    xi, zi = np.floor(x), np.floor(z)
    fx, fz = x - xi, z - zi
    fx, fz = fx * fx * (3 - 2 * fx), fz * fz * (3 - 2 * fz)

    def g(a, b):
        n = np.sin(a * 127.1 + b * 311.7 + seed * 74.7) * 43758.5453
        return (n - np.floor(n)) * 2 - 1
    return ((g(xi, zi) * (1 - fx) + g(xi + 1, zi) * fx) * (1 - fz)
            + (g(xi, zi + 1) * (1 - fx) + g(xi + 1, zi + 1) * fx) * fz)


# ---- the big shape ---------------------------------------------------------
centre = pchip([20, 110, 170, 250, 330, 400, 470, 560, 640, 700, 770, 840, 930, 1020, 1110, 1190, 1270, 1350, 1410, 1590, 1650, 1720, 1790, 1860, 1930, 1990, 2085, 2500],
               [0, 0, 20, 82, 138, 152, 124, 48, -30, -78, -98, -78, -14, 58, 112, 124, 92, 32, 6, 6, -28, -84, -106, -82, -34, -14, -14, -14])
# metres of fall per metre forward, by section; summed into the base height
grade = pchip([20, 34, 48, 90, 130, 260, 320, 520, 560, 760, 800, 990, 1040, 1300, 1350, 1410, 1570, 1610, 1760, 1800, 1930, 1975, 2040, 2064, 2075, LIP],
              [.0, .12, .52, .54, .27, .27, .31, .31, .24, .27, .25, .27, .22, .24, .18, .44, .44, .22, .31, .27, .33, .40, .40, .0, -.30, -.42])
land = pchip([LIP, 2089, 2108, 2140, 2180, 2230, 2285, 2325, 2360, 2400, 2440, 2500],
             [0, -17, -31, -49, -73, -108, -147, -171, -184, -190, -191, -191.5])
_z = np.arange(Z0, LIP + .01, .25)
_h = np.concatenate([[0], np.cumsum((grade(_z[1:]) + grade(_z[:-1])) / 2 * .25)])
LIP_Y = -.6 - _h[-1]


def base(z):
    z = np.asarray(z, float)
    return np.where(z <= LIP, -.6 - np.interp(z, _z, _h), LIP_Y + land(z))


# half width of the canyon floor before its walls curl up, wall height reached over the next metres, wall span
floor_w = pchip([20, 60, 140, 230, 290, 410, 470, 560, 620, 770, 820, 980, 1050, 1300, 1370, 1420, 1580, 1650, 1870, 1950, 2000, 2085, 2140, 2330, 2500],
                [20, 26, 30, 36, 52, 52, 40, 38, 50, 50, 29, 29, 48, 48, 31, 25, 25, 48, 48, 28, 17, 17, 34, 50, 60])
wall_h = pchip([20, 60, 140, 260, 520, 600, 760, 980, 1040, 1300, 1400, 1600, 1680, 1900, 2000, 2085, 2140, 2330, 2500],
               [-34, -20, 16, 26, 28, 40, 40, 34, 24, 22, 24, 30, 46, 50, 34, 26, 22, 14, 10])


def mask(u, a, b, soft=4.0):
    return smooth(a - soft, a, u) * (1 - smooth(b, b + soft, u))


# Steps: the ground gains height against the slope over `run`, kicks up at the lip, then is simply gone.
# z lip, u range, cliff height, approach length, kick height, kick length, skew (lip moves down the hill per metre of u)
STEPS = [
    dict(z=196, a=-34, b=2, d=5.0, run=48, kick=.9, L=9, skew=.18),
    dict(z=214, a=6, b=36, d=6.0, run=60, kick=1.1, L=10, skew=-.12),
    dict(z=312, a=-46, b=-14, d=5.0, run=40, kick=1.0, L=9, skew=.10),
    dict(z=384, a=-46, b=-14, d=6.5, run=46, kick=1.1, L=10, skew=-.08),
    dict(z=486, a=-36, b=2, d=7.0, run=46, kick=1.2, L=10, skew=.10),
    dict(z=508, a=6, b=36, d=5.0, run=40, kick=.9, L=9, skew=0),
    dict(z=572, a=-40, b=40, d=6.0, run=40, kick=1.6, L=12, skew=.08),
    dict(z=700, a=-46, b=-15, d=5.5, run=46, kick=1.2, L=10, skew=-.06),
    dict(z=996, a=-30, b=30, d=8.0, run=44, kick=2.0, L=13, skew=0),
    dict(z=1112, a=-46, b=-12, d=4.5, run=42, kick=1.0, L=9, skew=0),
    dict(z=1196, a=13, b=46, d=5.5, run=46, kick=1.1, L=10, skew=0),
    dict(z=1262, a=-46, b=-12, d=5.0, run=44, kick=1.1, L=10, skew=0),
    dict(z=1352, a=-36, b=36, d=5.0, run=40, kick=1.6, L=12, skew=0),
    dict(z=1572, a=-26, b=26, d=9.0, run=60, kick=1.8, L=12, skew=0),
    dict(z=1712, a=13, b=46, d=12.0, run=60, kick=1.6, L=12, skew=.06),
    dict(z=1756, a=-46, b=-14, d=6.0, run=46, kick=1.2, L=10, skew=0),
    dict(z=1812, a=13, b=46, d=7.0, run=50, kick=1.2, L=10, skew=.08),
    dict(z=1946, a=-24, b=24, d=5.0, run=36, kick=1.0, L=9, skew=0),
]
# Rock islands: the canyon splits round them. u of the spine, half width, height, share of the width that is flat on top;
# hi is the side with the high road (-1 left, 1 right), dy how much higher it runs before it ends in one big drop at `drop`
ISLANDS = [
    dict(id="fork", a=246, b=440, u=2, half=13, h=17, top=.25, hi=1, dy=9, drop=430),
    dict(id="glade", a=596, b=812, u=0, half=13, h=16, top=.25, hi=-1, dy=8, drop=800),
    dict(id="village", a=1034, b=1336, u=0, half=11, h=5.5, top=.62, hi=-1, dy=5, drop=1322),
    dict(id="falls", a=1618, b=1906, u=0, half=13, h=20, top=.25, hi=-1, dy=11, drop=1892),
]
# Cuts: straight, steep and narrow through the inside of a bend, over the wall and back in. (z, u), half width, lift over the base
CUTS = [
    dict(id="wolf_cut", path=[(296, -30), (330, -50), (372, -64), (430, -70), (486, -62), (528, -42), (556, -22)], w=7.5, up=7, rise=.50),
    dict(id="eagle_cut", path=[(664, 34), (700, 52), (744, 66), (790, 70), (838, 60), (880, 40), (912, 16)], w=7.5, up=7),
    dict(id="chapel_cut", path=[(1084, -32), (1120, -52), (1168, -66), (1220, -70), (1280, -62), (1330, -42), (1362, -20)], w=7.5, up=6),
    dict(id="raven_cut", path=[(1676, 34), (1712, 54), (1756, 68), (1806, 70), (1856, 58), (1900, 38), (1934, 14)], w=7.5, up=5),
]
# Rollers and moguls: humps to pump and hop. u range, height, distance between them along and across (0: whole waves)
BUMPS = [
    dict(a=300, b=408, ua=17, ub=46, h=1.3, along=27, across=0), dict(a=632, b=780, ua=16, ub=46, h=.95, along=17, across=11),
    dict(a=1410, b=1500, ua=-12, ub=12, h=.7, along=24, across=0), dict(a=1650, b=1730, ua=-44, ub=-17, h=1.2, along=26, across=0),
    dict(a=2200, b=2290, ua=-30, ub=30, h=.9, along=30, across=0),
]
# Carved lines: (z, u) path, half width, depth, floor flatness
GULLIES = [
    dict(id="blue_gully", path=[(118, 10), (160, 18), (205, 2), (246, -16), (280, -26)], w=9, depth=5.0, flat=2.4),
    dict(id="step_chute", path=[(440, -20), (480, -6), (520, 14), (556, 6), (580, 0)], w=8, depth=3.8, flat=2.2),
    dict(id="wall_run", path=[(606, -18), (650, -34), (700, -26), (752, -36), (794, -22)], w=9, depth=4.0, flat=2.4),
    dict(id="ice_pipe", path=[(812, 2), (845, 8), (888, -8), (932, 8), (975, 0), (992, 0)], w=17, depth=9.0, flat=3.0),
    dict(id="river", path=[(1040, 16), (1090, 31), (1150, 23), (1210, 34), (1270, 26), (1322, 14)], w=8, depth=3.4, flat=2.8),
    dict(id="falls", path=[(1622, 14), (1680, 29), (1740, 23), (1800, 34), (1860, 24), (1905, 8), (1940, 0)], w=9, depth=4.5, flat=2.4),
]
# The only bare ice there is: along a gully or a cut, from z to z, share of its width
ICE = [("ice_pipe", 868, 946, .62), ("river", 1100, 1190, .8), ("river", 1236, 1286, .7), ("falls", 1690, 1752, .75), ("wolf_cut", 392, 452, .7)]
ICE_BOX = [(1446, 1536, 5.5)]  # the mill chute's worn middle: z, z, half width round the centre line
SPINES = [  # snow ridges to jump off either side
    dict(path=[(452, 16), (500, 20)], w=5.5, h=3.6), dict(path=[(1040, -26), (1084, -20)], w=6, h=3.4), dict(path=[(2240, 0), (2300, 0)], w=8, h=2.6),
]
# Snow blown full between two houses: who falls off the first roof rides up onto the second, not into its front wall
DRIFTS = [dict(a=1156, b=1167, ua=-34, ub=-24, h=4.6)]
# High shelves on the canyon walls: a third storey over the high road
SHELVES = [dict(id="ice_ledge", a=1664, b=1850, off=-66, half=6.5, up=30)]
FLUME = (1392.0, 1566.0)  # the old mill's timber and steel chute


def _path(points):
    p = np.array(points, float)
    return pchip(p[:, 0], p[:, 1]), p[0, 0], p[-1, 0]


for _f in GULLIES + SPINES + CUTS:
    _f["u"], _f["z0"], _f["z1"] = _path(_f["path"])


def step_lip(s, u):
    """Where the cliff edge of a step runs at this u."""
    return s["z"] + s["skew"] * (u - (s["a"] + s["b"]) / 2) + noise(u, u * 0, 13, s["z"]) * 3 + noise(u, u * 0, 5, s["z"] + 1) * .8


def island(i, u, z):
    """How much of an island stands here, 0 to 1. It starts as a ramp and ends in a point."""
    grow = smooth(i["a"], i["a"] + 46, z) * (1 - smooth(i["b"] - 26, i["b"], z))
    wide = i["half"] * (.25 + .75 * grow) * (1 + .18 * noise(z, np.asarray(z) * 0, 21, i["a"]))
    return grow * (1 - smooth(i["top"], 1.0, np.abs(u - i["u"] - 2.5 * noise(z, np.asarray(z) * 0, 34, i["b"])) / wide))


def road(z, u):
    """How far a high road lies above the base slope here."""
    y = 0.0
    for i in ISLANDS:
        side = smooth(-3, 5, (np.asarray(u, float) - i["u"]) * i["hi"])
        y = y + i["dy"] * side * smooth(i["a"] + 26, i["a"] + 100, z) * (1 - smooth(i["drop"], i["drop"] + 1.8, z))
    return y


def level(z, u=0.0):
    return base(z) + road(z, u)


def cut_mask(c, u, z):
    return (1 - smooth(c["w"], c["w"] + 5.5, np.abs(u - c["u"](z)))) * smooth(c["z0"], c["z0"] + 24, z) * (1 - smooth(c["z1"] - 22, c["z1"], z))


def in_cut(z, u, room=4.0):
    """Is this spot in a cut's way? Nothing may stand there."""
    return any(c["z0"] - 12 < z < c["z1"] + 12 and abs(u - float(c["u"](z))) < c["w"] + room for c in CUTS)


_LZ = np.arange(-60, 2600.0)
_LEAN = np.clip(-26 * (centre(_LZ + 9) - 2 * centre(_LZ) + centre(_LZ - 9)) / 81, -.24, .24)
_K = np.exp(-.5 * (np.arange(-48, 49) / 16.0) ** 2)
_LEAN = np.convolve(np.pad(_LEAN, 48, mode="edge"), _K / _K.sum(), mode="valid")


def lean(z):
    """How far the floor tips into the bend. Eased over some 40 m: changed at once, it threw up walls across the run."""
    return np.interp(z, _LZ, _LEAN)


def terrain(x, z):
    """Snow height. Buildings, rocks, the flume rails and cables are separate meshes."""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
    u = x - centre(z)
    a, w = np.abs(u), floor_w(z)
    y = base(z).copy()
    # floor: a shallow bowl with wind-shaped bumps
    y += .0016 * np.minimum(a, w) ** 2
    calm = smooth(110, 170, z) * (1 - smooth(2000, 2040, z)) * (1 - mask(z, *FLUME, 14))
    y += calm * (noise(x, z, 24, 3) * .75 + noise(x, z, 9.5, 4) * .22)
    for s in STEPS:
        lip = step_lip(s, u)
        d = z - lip
        near = d <= 0
        rise = s["d"] * smooth(-s["run"], 0, d) + s["kick"] * np.clip(1 + d / s["L"], 0, 1) ** 2
        rise = np.where(near, rise, (s["d"] + s["kick"]) * (1 - smooth(0, 1.6, d)))
        y += rise * mask(u, s["a"], s["b"], 5)
    # bends lean inwards, so a fast line round the outside holds
    y += lean(z) * np.clip(u, -w, w) * smooth(120, 200, z) * (1 - smooth(1960, 2020, z))
    y += road(z, u)
    for q in BUMPS:
        m = mask(z, q["a"], q["b"], 12) * mask(u, q["ua"], q["ub"], 4)
        k = np.cos((z - q["a"]) * 2 * math.pi / q["along"])
        y -= m * q["h"] * (k if not q["across"] else k * np.cos(u * 2 * math.pi / q["across"]))
    for g in GULLIES:
        d = np.abs(u - g["u"](z)) / g["w"]
        k = smooth(g["z0"], g["z0"] + 22, z) * (1 - smooth(g["z1"] - 16, g["z1"], z))
        y -= k * g["depth"] * np.clip(1 - d ** g["flat"], 0, 1)
        y += k * .9 * np.exp(-((d - 1.16) / .2) ** 2)
    for q in DRIFTS:
        y += q["h"] * mask(z, q["a"], q["b"], 5) * mask(u, q["ua"], q["ub"], 4)
    for r in SPINES:
        d = (u - r["u"](z)) / r["w"]
        y += r["h"] * np.exp(-d * d) * smooth(r["z0"], r["z0"] + 26, z) * (1 - smooth(r["z1"] - 3, r["z1"], z))
    # walls: curl up like a quarter pipe, then break into rough mountain
    t = np.clip((a - w) / 30, 0, 4)
    wall = wall_h(z) * np.where(t < 1, t ** 1.9, 1 + .6 * (t - 1))
    rough = smooth(w + 8, w + 30, a)
    y += wall + rough * (noise(x, z, 38, 1) * 7 + noise(x, z, 14, 2) * 2.4) + smooth(95, 150, a) * (14 + 16 * noise(x, z, 70, 8))
    y -= 70 * np.clip((a - 168) / 26, 0, 2) ** 2
    for s in SHELVES:
        k = smooth(s["a"], s["a"] + 34, z) * (1 - smooth(s["b"] - 3, s["b"], z))
        side = math.copysign(1, s["off"])
        wave = noise(z, z * 0, 34, s["a"]) * 3
        k = k * smooth(s["off"] * side - s["half"] - 3, s["off"] * side - s["half"], u * side + wave) * (1 - smooth(s["off"] * side + s["half"], s["off"] * side + s["half"] + 9, u * side))
        shelf = level(z, u) + s["up"] + noise(x, z, 13, 6) * .25 + .02 * (u - s["off"]) ** 2
        y = y * (1 - k) + shelf * k
    for i in ISLANDS:
        k = island(i, u, z)
        y += i["h"] * k + k * (1 - i["top"]) * noise(x, z, 9, 11) * 2.2
    for c in CUTS:  # over the shoulder, down the back of the wall, and dropped into the canyon again
        k = cut_mask(c, u, z)
        t = (z - c["z0"]) / (c["z1"] - c["z0"])
        d = (u - c["u"](z)) / c["w"]
        y = y * (1 - k) + (base(z) + road(z, u) * (t < .3) + c["up"] * smooth(0, c.get("rise", .22), t) * (1 - smooth(.80, .93, t)) + 1.3 * d * d + noise(x, z, 15, 5) * .4) * k
    # the flume: a straight, flat channel
    k = mask(z, FLUME[0] + 6, FLUME[1] + 4, 8) * mask(u, -16, 16, 3)
    flat = base(z) + (9.0 * smooth(-60, 0, z - 1572) + 1.8 * np.clip(1 + (z - 1572) / 12, 0, 1) ** 2) * (z <= 1572)
    y = y * (1 - k) + flat * k
    # the start plateau meets the hub's own snow cap
    k = 1 - smooth(24, 34, z)
    return y * (1 - k * (a < 17)) + (-.6 - .02 * (z - 22)) * k * (a < 17)


def ice(x, z):
    """How much bare ice shows, 0 to 1. Its edge is torn, with snow blown over it."""
    u = np.asarray(x, float) - centre(z)
    k = np.zeros(np.broadcast(u, z).shape)
    by = {g["id"]: g for g in GULLIES + CUTS}
    torn = noise(x, z, 7, 9) * .30 + noise(x, z, 2.6, 10) * .16
    for name, a, b, share in ICE:
        d = np.abs(u - by[name]["u"](z)) / (by[name]["w"] * share)
        k = np.maximum(k, (1 - smooth(.72, 1.02, d + torn)) * mask(z + torn * 14, a + 8, b - 8, 8))
    for a, b, half in ICE_BOX:
        k = np.maximum(k, (1 - smooth(.72, 1.02, np.abs(u) / half + torn)) * mask(z + torn * 14, a + 8, b - 8, 8))
    return k * (1 - .75 * smooth(.25, .6, noise(x, z, 5, 12)))


def ice_patches():
    """Every patch as [z, x, half width] points, for the page: it tells the ride when the edges stop biting."""
    by = {g["id"]: g for g in GULLIES + CUTS}
    rows = [[[z, float(centre(z) + by[n]["u"](z)), by[n]["w"] * s * .8] for z in np.linspace(a + 6, b - 6, 8)] for n, a, b, s in ICE]
    rows += [[[z, float(centre(z)), h * .8] for z in np.linspace(a + 6, b - 6, 8)] for a, b, h in ICE_BOX]
    return np.round(np.array(rows), 1).tolist()


def paint(x, z):
    """Pink paint on the last metres before every lip: in first person the lip itself hides what is behind it."""
    u = np.asarray(x, float) - centre(z)
    k = np.zeros(np.broadcast(u, z).shape)
    for s in STEPS:
        d = z - step_lip(s, u)
        stripes = np.where((d > -1.5) | ((d > -5.2) & (d < -3.4)) | ((d > -8.6) & (d < -7.2)), 1, 0)
        k = np.maximum(k, stripes * (d < .3) * mask(u, s["a"] + 1, s["b"] - 1, 1.5))
    d = z - LIP
    return np.maximum(k, (np.abs(u) < 15) * (d < .2) * np.where((d > -2) | ((d > -7) & (d < -5)) | ((d > -12) & (d < -10)) | ((d > -17) & (d < -15)), 1, 0))


# ---- things to ride --------------------------------------------------------
# cables: (z, u, height above the local base slope), long enough to link one jump with the next
CABLES = [
    dict(id="red_1", kind="cable", pts=[(150, -12, 1.6), (200, -14, 8), (240, 6, 9), (285, 24, 9), (326, 30, 13)]),
    dict(id="bridge_1", kind="cable", pts=[(338, 30, 11.5), (372, 18, 21), (400, 2, 21.5), (436, -14, 15), (484, -22, 7)]),
    dict(id="red_2", kind="cable", pts=[(498, -22, 2.2), (536, -14, 9), (572, 0, 8), (612, -16, 9.5), (652, -30, 11)]),
    dict(id="bridge_2", kind="cable", pts=[(668, -30, 10), (706, -20, 18), (744, 0, 19.5), (784, 14, 11), (830, 16, 4)]),
    dict(id="pipe_wire", kind="cable", pts=[(858, -14, 2.5), (885, -4, 3), (940, 10, 3), (990, 6, 10.5), (1040, -2, 8)]),
    dict(id="market_wire", kind="cable", pts=[(1052, -4, 7), (1104, 12, 11), (1165, 28, 7), (1228, 10, 12), (1290, -10, 12), (1346, -10, 4)]),
    dict(id="mill_wire", kind="cable", pts=[(1586, -10, 2), (1640, -22, 12), (1704, -26, 19), (1748, -16, 23), (1796, 2, 23), (1842, 20, 14), (1892, 24, 6)]),
    dict(id="finish_l", kind="steel", pts=[(2312, -14, 1.2), (2345, -14, 1.3), (2385, -10, 1.2)]),
    dict(id="finish_r", kind="steel", pts=[(2312, 14, 1.2), (2345, 14, 1.3), (2385, 10, 1.2)]),
]
LOGS = [  # fallen trunks: (z, u) to (z, u), lying on the snow
    dict(id="log_a", a=(326, -24), b=(362, -28)), dict(id="log_b", a=(518, -14), b=(552, -20)),
    dict(id="log_c", a=(690, 22), b=(732, 27)), dict(id="log_d", a=(1908, -18), b=(1938, -12)),
]
FLUME_RAILS = [-14.5, -8.7, -2.9, 2.9, 8.7, 14.5]
# houses to ride over: centre z, u, length down the hill, width, eave height; the ridge runs down the hill
ROOFS = [
    dict(id="roof_a", z=1140, u=-29, length=30, width=12, up=5.2), dict(id="roof_b", z=1180, u=-29, length=26, width=11, up=5.0),
    dict(id="roof_c", z=1224, u=-29, length=28, width=12, up=5.2), dict(id="roof_d", z=1294, u=-30, length=26, width=12, up=5.0),
]
HOUSES = [(1094, 0, 9), (1132, -1, -8), (1172, 1, 12), (1212, 0, -6), (1252, -1, 8), (1290, 0, -10), (1066, 52, -12), (1120, 54, 14), (1170, 54, -8), (1232, 53, 10), (1284, 66, -14), (1076, -53, 12)]
TOWERS = [  # rock spires, most of them on the islands: z, u, radius, height
    (298, 2, 5, 17), (332, 3, 6, 26), (364, 1, 5, 18), (398, 3, 6, 24), (548, -33, 7, 34), (644, 0, 5, 18), (676, -1, 6, 28), (712, 1, 5, 17), (756, 0, 6, 25),
    (1016, 50, 5, 20), (1376, 29, 6, 26), (1376, -29, 6, 24), (1668, 0, 6, 26), (1702, 1, 5, 18), (1752, -1, 7, 34), (1800, 1, 5, 20), (1846, 0, 4.4, 19), (1950, -36, 7, 36), (1950, 37, 7, 40)]
ARCHES = [(846, 1), (890, 1), (934, 1), (974, 1)]  # ice ribs over the pipe. No arch between 1960 and 2060: the jump at 1946 flies through there up to 20 m high and lands on its feet
ARCH_WIDE = 1.5  # the rock pair: everyone lands in front of it
GATES = [120, 226, 462, 528, 584, 826, 906, 975, 1020, 1350, 1480, 1605, 1928, 2030, 2300]  # only where every road has met again
CHECKPOINTS = [30, 140, 240, 330, 450, 520, 590, 720, 820, 1010, 1120, 1215, 1380, 1590, 1640, 1770, 1925, 2140]
BELLS = [(196, -14, 7), (430, 30, 8), (400, 2, 23.5), (430, -70, 3), (706, 26, 3), (744, 0, 21.5), (890, 14, 5), (996, 0, 14), (1224, -29, 9.5),
         (1220, -70, 3), (1540, 0, 6), (1758, -66, 3), (2170, -14, 46)]
# three ways down for the checks and the pace riders: (z, u)
WAYS = dict(
    low=[(20, 0), (118, 8), (165, 14), (208, 2), (248, -16), (290, -29), (420, -28), (470, -12), (545, 4), (590, 10), (634, 30), (765, 30), (815, 6), (845, 7), (888, -7), (932, 7), (975, 0), (1012, 4),
         (1050, 19), (1090, 30), (1150, 24), (1210, 33), (1270, 27), (1335, 10), (1385, 0), (1595, 0), (1640, 20), (1680, 29), (1740, 24), (1800, 32), (1865, 24), (1910, 6), (1955, 0), (2500, 0)],
    high=[(20, 0), (118, 0), (205, 14), (250, 20), (290, 31), (435, 31), (490, 16), (560, -2), (594, -12), (640, -31), (802, -30), (850, 0), (1012, -4), (1050, -18), (1090, -19), (1310, -18), (1345, -8), (1385, -4),
          (1595, -4), (1645, -24), (1690, -31), (1895, -30), (1945, -6), (2500, -4)],
    cuts=[(20, 0), (205, 0), (262, -24), (296, -31), (330, -50), (372, -64), (430, -70), (486, -62), (528, -42), (556, -22), (590, 6), (640, 28), (664, 35), (700, 52), (744, 66), (790, 70), (838, 60), (880, 40), (912, 16), (950, 2), (1010, -6),
          (1050, -20), (1084, -33), (1120, -52), (1168, -66), (1220, -70), (1280, -62), (1330, -42), (1362, -20), (1395, -4), (1595, 2), (1640, 22), (1676, 35), (1712, 54), (1756, 68), (1806, 70), (1856, 58), (1900, 38), (1934, 14), (1965, 0), (2500, 0)],
)
SECTIONS = [("The Drop", 20, 118), ("Blue Gully", 118, 246), ("Red Fork", 246, 440), ("Broken Steps", 440, 596), ("Treetops", 596, 812), ("The Pipe", 812, 1010),
            ("Rooftops", 1010, 1370), ("Mill Chute", 1370, 1590), ("Frozen Falls", 1590, 1950), ("The Launch", 1950, 2500)]


def rail_points(r, step=3.0):
    p = np.array(r["pts"], float)
    zz = np.linspace(p[0, 0], p[-1, 0], int((p[-1, 0] - p[0, 0]) / step) + 1)
    u, up = pchip(p[:, 0], p[:, 1])(zz), pchip(p[:, 0], p[:, 2])(zz)
    x = centre(zz) + u
    y = base(zz) + up
    y = np.maximum(y, terrain(x, zz) + .6)
    for _ in range(12):
        y[1:-1] = np.maximum((y[:-2] + 2 * y[1:-1] + y[2:]) / 4, terrain(x[1:-1], zz[1:-1]) + .55)
    return np.stack([x, y, zz], 1)


def rails():
    out = [dict(id=c["id"], kind=c["kind"], points=np.round(rail_points(c), 3).tolist()) for c in CABLES]
    for g in LOGS:
        zz = np.linspace(g["a"][0], g["b"][0], 9)
        u = np.linspace(g["a"][1], g["b"][1], 9)
        x = centre(zz) + u
        y = np.polyval(np.polyfit(zz, terrain(x, zz), 1), zz)
        y += max(0, float((terrain(x, zz) - y).max())) * .6 + .55
        out.append(dict(id=g["id"], kind="log", points=np.round(np.stack([x, y, zz], 1), 3).tolist()))
    for i, u in enumerate(FLUME_RAILS):
        zz = np.linspace(FLUME[0] + 8, 1571, 40)
        x = centre(zz) + u
        out.append(dict(id=f"flume_{i}", kind="steel", points=np.round(np.stack([x, terrain(x, zz) + .75, zz], 1), 3).tolist()))
    for r in ROOFS:
        zz = np.linspace(r["z"] - r["length"] / 2, r["z"] + r["length"] / 2, 9)
        x = np.full(9, float(centre(r["z"])) + r["u"])
        fall = float(level(r["z"] - 12, r["u"]) - level(r["z"] + 12, r["u"])) / 24 * .8
        y = float(level(r["z"], r["u"])) + r["up"] + r["width"] * .22 - (zz - r["z"]) * fall
        out.append(dict(id=r["id"], kind="ridge", points=np.round(np.stack([x, y, zz], 1), 3).tolist()))
    return out


def place(z, u, up):
    x = float(centre(z)) + u
    return [round(x, 3), round(float(terrain(x, z)) + up, 3), float(z)]


def yaw(z):
    return round(math.degrees(math.atan2(float(centre(z + 6) - centre(z - 6)), 12)), 2)


def way(name):
    p = np.array(WAYS[name], float)
    return pchip(p[:, 0], p[:, 1])


def best_u(z):
    """The race line."""
    return float(way("low")(z))


def course():
    zz = np.arange(Z0, Z1 + .1, 5.0)
    ways = {k: np.round(np.stack([centre(zz) + way(k)(zz), terrain(centre(zz) + way(k)(zz), zz), zz], 1), 3).tolist() for k in WAYS}
    return dict(
        hub=list(HUB), at=[-3000, 0, 0], start=START, finish=FINISH, lip=LIP,
        line=ways["low"], ways=ways,
        ice=ice_patches(),
        halfWidth=np.round(floor_w(zz), 2).tolist(),
        gates=[dict(position=place(z, best_u(z) * .5, 0), half=13.0, yaw=yaw(z)) for z in GATES],
        checkpoints=[dict(position=place(z, best_u(z), .6), yaw=yaw(z)) for z in CHECKPOINTS],
        bells=[place(*b) for b in BELLS], roofs=ROOFS, houses=HOUSES, towers=TOWERS, arches=ARCHES, rails=rails(),
        lips=[dict(position=place(float(step_lip(s, u)) - .4, u, 0), side=side) for s in STEPS for u, side in ((s["a"] + 2.0, -1), (s["b"] - 2.0, 1))]
        + [dict(position=place(LIP - .4, u, 0), side=1 if u > 0 else -1) for u in (-15.0, 15.0)],
        sections=[dict(name=n, start=a, end=b) for n, a, b in SECTIONS])


# ---- check ride ------------------------------------------------------------
class Ride:
    """A point rider on one line, with the same forces as the Unity graph. Its z is the way travelled, not the map's."""

    def __init__(self, line):
        z = np.arange(Z0, Z1, .2)
        x = centre(z) + line(z)
        way = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(z)))]) + Z0
        self.z = np.arange(Z0, way[-1], .25)
        self.map = np.interp(self.z, way, z)
        self.y = np.interp(self.z, way, terrain(x, z))
        self.end = float(np.interp(FINISH, z, way))

    def at(self, s):
        return float(np.interp(s, self.z, self.map))

    def floor(self, z):
        return float(np.interp(z, self.z, self.y))

    def run(self, tuck=1.0, boost=0.0, dt=.02, log=None):
        z, v = START, np.array([6.0, 0.0])
        y, t, air, top, flights, take = self.floor(z), 0.0, 0.0, 0.0, [], 0.0
        while z < self.end and t < 240:
            f = self.floor(z)
            sl = (self.floor(z + .5) - self.floor(z - .5))
            tan = np.array([1, sl]) / math.hypot(1, sl)
            nor = np.array([-tan[1], tan[0]])
            if y - f < .15 and v @ nor < 1.2 and abs(sl) < 2.5:
                if air > .5:
                    flights.append((round(self.at(take)), round(self.at(z)), round(air, 1), round(float(-(v @ nor)), 1)))
                air = 0
                s = float(v @ tan)
                s = max(4.0, s + (-9.81 * tan[1] - .35 - (.0050 - .0014 * tuck) * s * s + boost) * dt)
                v = tan * s + nor * min(0, float(v @ nor)) * .2
                v[1] -= 9.81 * dt * .2
                y = max(y, f)
            else:
                if air == 0:
                    take = z
                air += dt
                v[1] -= 9.0 * dt
            z += v[0] * dt
            y = max(y + v[1] * dt, self.floor(z))
            t += dt
            top = max(top, float(np.hypot(*v)))
            if log is not None:
                log.append((t, self.at(z), y, float(np.hypot(*v)), air))
        return dict(time=round(t, 1), top=round(top * 3.6), air=round(sum(f[2] for f in flights), 1), flights=flights)


LINES = {k: way(k) for k in WAYS}

if __name__ == "__main__":
    out = ROOT / "Assets/Alpspace/Village"
    out.mkdir(parents=True, exist_ok=True)
    data = course()
    (out / "course.json").write_text(json.dumps(data), encoding="utf-8")
    print("drop %.0f m, lip at y %.1f, finish y %.1f" % (-float(base(FINISH)), LIP_Y, float(base(FINISH)) + HUB[1]))
    logs = {}
    for name, line in LINES.items():
        log = []
        r = Ride(line).run(log=log)
        logs[name] = np.array(log)
        print(f"{name:10} {r['time']}s top {r['top']} km/h, air {r['air']}s in {len(r['flights'])} jumps:", r["flights"])
    for r in data["rails"]:
        p = np.array(r["points"])
        d = np.diff(p, axis=0)
        a = np.degrees(np.arctan2(d[:, 1], np.hypot(d[:, 0], d[:, 2])))
        if a.max() > 14 or a.min() < -36:
            print("rail too steep", r["id"], a.min().round(), a.max().round())
    print("ice covers %.1f%% of the ridden snow" % (100 * float(np.mean([ice(centre(z) + way("low")(z) + d, z) > .4 for d in (-8, -4, 0, 4, 8) for z in np.arange(100, 2400, 2.0)]))))
    if "--plot" in sys.argv:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        zz, xx = np.arange(Z0, Z1, 1.0), np.arange(-260, 280, 1.0)
        X, Zg = np.meshgrid(xx, zz)
        Y = terrain(X, Zg)
        gy, gx = np.gradient(Y)
        n = np.stack([-gx, np.ones_like(gx), -gy], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        shade = np.clip(n @ np.array([.62, .55, .56]), 0, 1)
        im = np.stack([shade * .75 + .2, shade * .7 + .25, shade * .55 + .4], -1)
        k = ice(X, Zg)[..., None]
        im = im * (1 - k) + im * np.array([.2, .85, .95]) * k
        im[np.abs(X - centre(Zg)) > 120] *= .6
        fig, ax = plt.subplots(3, 1, figsize=(22, 27))
        for i in range(2):
            a, b = i * 1240, (i + 1) * 1240
            ax[i].imshow(np.clip(im[a:b].transpose(1, 0, 2), 0, 1), origin="lower", extent=[Z0 + a, Z0 + min(b, len(zz)), -260, 280], aspect="equal")
            for r in data["rails"]:
                p = np.array(r["points"])
                ax[i].plot(p[:, 2], p[:, 0], "r" if r["kind"] == "cable" else "orange", lw=2)
            for name, c in (("low", "#06f"), ("high", "#f0a"), ("cuts", "#0a0")):
                ax[i].plot(zz, centre(zz) + way(name)(zz), color=c, lw=.9, ls="--")
            for t in TOWERS:
                ax[i].add_patch(plt.Circle((t[0], float(centre(t[0])) + t[1]), t[2], color="#443"))
            for g in data["gates"]:
                ax[i].plot(g["position"][2], g["position"][0], "k|", ms=14)
            ax[i].set_xlim(Z0 + a, Z0 + b)
            ax[i].set_ylim(-230, 250)
        for name, log in logs.items():
            ax[2].plot(log[:, 1], log[:, 2], lw=.8, label=name)
        ax[2].legend()
        plt.tight_layout()
        plt.savefig(ROOT / "output/course.png", dpi=62)
