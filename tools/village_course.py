"""The Village Run as numbers: one source for terrain, cliffs, gullies, rails, gates and checks.

Hub-local Unity metres: x right, y up, z down the mountain; u is x measured from the centre line.
A canyon, not a road: the ground itself drops away (steps), ice gullies wind through it, walls are rideable.
python tools/village_course.py [--plot] writes Assets/Alpspace/Village/course.json and checks every line.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
HUB = (0, 560, -1250)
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
centre = pchip([20, 110, 230, 360, 480, 600, 740, 880, 1010, 1150, 1290, 1420, 1580, 1720, 1860, 1960, 2085, 2500],
               [0, 0, 34, 52, 10, -48, -66, -14, 40, 58, 14, -6, -6, 38, 24, -8, -14, -14])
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
floor_w = pchip([20, 60, 140, 260, 360, 520, 600, 760, 820, 980, 1040, 1300, 1370, 1420, 1580, 1660, 1800, 1930, 2000, 2085, 2140, 2330, 2500],
                [20, 26, 30, 32, 38, 40, 28, 26, 27, 27, 38, 40, 30, 25, 25, 36, 36, 26, 17, 17, 34, 50, 60])
wall_h = pchip([20, 60, 140, 260, 520, 600, 760, 980, 1040, 1300, 1400, 1600, 1680, 1900, 2000, 2085, 2140, 2330, 2500],
               [-34, -20, 16, 26, 28, 40, 40, 34, 24, 22, 24, 30, 46, 50, 34, 26, 22, 14, 10])


def mask(u, a, b, soft=4.0):
    return smooth(a - soft, a, u) * (1 - smooth(b, b + soft, u))


# Steps: the ground gains height against the slope over `run`, kicks up at the lip, then is simply gone.
# z lip, u range, cliff height, approach length, kick height, kick length, skew (lip moves down the hill per metre of u)
STEPS = [
    dict(z=196, a=-34, b=2, d=5.0, run=48, kick=.9, L=9, skew=.18),
    dict(z=214, a=6, b=34, d=6.0, run=60, kick=1.1, L=10, skew=-.12),
    dict(z=352, a=-40, b=-8, d=6.0, run=46, kick=1.0, L=9, skew=.12),
    dict(z=372, a=-6, b=42, d=7.0, run=56, kick=1.2, L=10, skew=-.10),
    dict(z=446, a=-42, b=10, d=8.0, run=52, kick=1.2, L=10, skew=.10),
    dict(z=462, a=14, b=42, d=5.0, run=40, kick=.9, L=9, skew=0),
    dict(z=556, a=-42, b=42, d=6.0, run=40, kick=1.6, L=12, skew=.08),
    dict(z=664, a=-4, b=30, d=6.0, run=54, kick=1.2, L=10, skew=.10),
    dict(z=742, a=-30, b=4, d=6.0, run=50, kick=1.2, L=10, skew=-.06),
    dict(z=996, a=-30, b=30, d=8.0, run=44, kick=2.0, L=13, skew=0),
    dict(z=1098, a=-40, b=-6, d=4.5, run=42, kick=1.0, L=9, skew=0),
    dict(z=1180, a=2, b=42, d=5.0, run=48, kick=1.1, L=10, skew=0),
    dict(z=1262, a=-42, b=8, d=5.0, run=46, kick=1.1, L=10, skew=0),
    dict(z=1352, a=-34, b=34, d=5.0, run=44, kick=1.6, L=12, skew=0),
    dict(z=1572, a=-26, b=26, d=9.0, run=60, kick=1.8, L=12, skew=0),
    dict(z=1706, a=-40, b=40, d=12.0, run=66, kick=1.6, L=12, skew=.06),
    dict(z=1800, a=-6, b=40, d=7.0, run=50, kick=1.2, L=10, skew=.08),
    dict(z=1872, a=-40, b=2, d=6.0, run=46, kick=1.2, L=10, skew=-.08),
]
# Carved lines: (z, u) path, half width, depth, floor flatness, ice
GULLIES = [
    dict(id="blue_gully", path=[(118, 10), (160, 16), (205, 2), (250, -14), (300, -18), (345, -2)], w=9, depth=5.5, flat=2.4),
    dict(id="step_chute", path=[(380, 20), (420, 26), (470, 14), (520, 2), (545, 0)], w=8, depth=4.5, flat=2.2),
    dict(id="wall_run", path=[(572, 0), (610, -12), (660, -17), (705, -10), (735, 4), (770, 8), (800, 0)], w=10, depth=6, flat=2.4),
    dict(id="ice_pipe", path=[(796, 0), (840, 7), (885, -7), (930, 7), (975, 0), (992, 0)], w=17, depth=9.5, flat=3.0),
    dict(id="market_run", path=[(1012, 0), (1060, 9), (1110, 16), (1165, 14), (1220, 0), (1290, 12), (1340, 4)], w=8, depth=3.4, flat=2.6),
    dict(id="falls", path=[(1610, 0), (1650, 12), (1698, 14), (1745, -8), (1800, -20), (1850, -8), (1900, 2), (1950, 0)], w=10, depth=6, flat=2.4),
]
SPINES = [  # snow ridges to jump off either side
    dict(path=[(270, 14), (330, 20)], w=5.5, h=4.0), dict(path=[(476, -16), (536, -10)], w=6, h=4.5),
    dict(path=[(600, 14), (650, 12)], w=5.5, h=4.0), dict(path=[(1030, -20), (1085, -16)], w=6, h=3.8),
    dict(path=[(1640, -16), (1690, -14)], w=6, h=4.6), dict(path=[(1810, 8), (1860, 14)], w=6, h=4.6),
    dict(path=[(2240, 0), (2300, 0)], w=8, h=2.6),
]
# High shelves on the canyon walls: the second storey. z range, u centre, half width, height over the base
SHELVES = [
    dict(id="high_line", a=236, b=440, off=48, half=7, up=15), dict(id="treetop", a=590, b=790, off=38, half=6.5, up=17),
    dict(id="church_way", a=1050, b=1330, off=-49, half=7, up=14), dict(id="ice_ledge", a=1640, b=1880, off=47, half=7, up=20),
]
FLUME = (1392.0, 1566.0)  # the old mill's timber and steel ice chute


def _path(points):
    p = np.array(points, float)
    return pchip(p[:, 0], p[:, 1]), p[0, 0], p[-1, 0]


for _f in GULLIES + SPINES:
    _f["u"], _f["z0"], _f["z1"] = _path(_f["path"])


def step_lip(s, u):
    """Where the cliff edge of a step runs at this u."""
    return s["z"] + s["skew"] * (u - (s["a"] + s["b"]) / 2) + noise(u, u * 0, 13, s["z"]) * 3 + noise(u, u * 0, 5, s["z"] + 1) * .8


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
    for g in GULLIES:
        d = np.abs(u - g["u"](z)) / g["w"]
        k = smooth(g["z0"], g["z0"] + 22, z) * (1 - smooth(g["z1"] - 16, g["z1"], z))
        y -= k * g["depth"] * np.clip(1 - d ** g["flat"], 0, 1)
        y += k * .9 * np.exp(-((d - 1.16) / .2) ** 2)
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
        shelf = base(z) + s["up"] + noise(x, z, 13, 6) * .25 + .02 * (u - s["off"]) ** 2
        y = y * (1 - k) + shelf * k
    # the flume: a straight, flat ice channel
    k = mask(z, FLUME[0] + 6, FLUME[1] + 4, 8) * mask(u, -16, 16, 3)
    flat = base(z) + (9.0 * smooth(-60, 0, z - 1572) + 1.8 * np.clip(1 + (z - 1572) / 12, 0, 1) ** 2) * (z <= 1572)
    y = y * (1 - k) + flat * k
    # the start plateau meets the hub's own snow cap
    k = 1 - smooth(24, 34, z)
    return y * (1 - k * (a < 17)) + (-.6 - .02 * (z - 22)) * k * (a < 17)


def ice(x, z):
    """How much bare ice shows, 0 to 1."""
    u = np.asarray(x, float) - centre(z)
    k = np.zeros(np.broadcast(u, z).shape)
    for g in GULLIES:
        d = np.abs(u - g["u"](z)) / g["w"]
        end = smooth(g["z0"], g["z0"] + 24, z) * (1 - smooth(g["z1"] - 20, g["z1"], z))
        k = np.maximum(k, end * (1 - smooth(.78, 1.02, d + noise(x, z, 3.5, 9) * .1)))
    k = np.maximum(k, mask(z, *FLUME, 6) * mask(u, -15, 15, 1))
    return np.maximum(k, mask(z, 1960, 2080, 10) * mask(u, -8, 8, 3) * .85)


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
    dict(id="red_1", kind="cable", pts=[(150, -12, 1.6), (200, -14, 8), (250, 2, 7.5), (300, 14, 7), (338, 24, 9), (372, 30, 9.4)]),
    dict(id="red_2", kind="cable", pts=[(388, -22, 2.2), (440, -16, 10), (490, 4, 6.5), (545, 16, 9.5), (585, 20, 4.5)]),
    dict(id="high_wire", kind="cable", pts=[(400, 48, 16.4), (440, 47, 17), (500, 36, 17), (560, 30, 15), (612, 34, 18.2)]),
    dict(id="red_3", kind="cable", pts=[(628, 6, 1.8), (668, 10, 8.4), (720, 0, 5.5), (765, -8, 6), (800, -14, 5)]),
    dict(id="pipe_wire", kind="cable", pts=[(826, -20, 2.5), (880, -4, 3), (940, 10, 3), (990, 6, 10.5), (1040, -2, 5)]),
    dict(id="market_wire", kind="cable", pts=[(1112, -24, 3), (1165, -10, 7.5), (1225, 8, 7), (1262, 14, 7), (1330, 18, 5)]),
    dict(id="mill_wire", kind="cable", pts=[(1586, -10, 2), (1640, -20, 6.5), (1704, -10, 14.5), (1760, 6, 9), (1802, 22, 9.5), (1850, 26, 4)]),
    dict(id="ledge_wire", kind="cable", pts=[(1846, 47, 21.4), (1895, 42, 19), (1955, 26, 11), (2005, 10, 3)]),
    dict(id="finish_l", kind="steel", pts=[(2312, -14, 1.2), (2345, -14, 1.3), (2385, -10, 1.2)]),
    dict(id="finish_r", kind="steel", pts=[(2312, 14, 1.2), (2345, 14, 1.3), (2385, 10, 1.2)]),
]
LOGS = [  # fallen trunks: (z, u) to (z, u), lying on the snow
    dict(id="log_a", a=(268, -26), b=(312, -30)), dict(id="log_b", a=(500, 22), b=(540, 27)),
    dict(id="log_c", a=(676, 14), b=(716, 20)), dict(id="log_d", a=(1880, -26), b=(1925, -18)),
]
FLUME_RAILS = [-14.5, -8.7, -2.9, 2.9, 8.7, 14.5]
# houses to ride over: centre z, u, length down the hill, width, eave height; the ridge runs down the hill
ROOFS = [
    dict(id="roof_a", z=1128, u=-22, length=30, width=12, up=5.2), dict(id="roof_b", z=1166, u=-23, length=26, width=11, up=5.0),
    dict(id="roof_c", z=1214, u=26, length=30, width=12, up=5.4), dict(id="roof_d", z=1290, u=-22, length=28, width=12, up=5.2),
    dict(id="roof_e", z=1326, u=-22, length=24, width=11, up=4.6),
]
HOUSES = [(1062, 30, 9), (1096, 33, 14), (1140, 36, -6), (1070, -33, -12), (1218, -34, 10), (1250, 36, -8), (1282, 33, 6), (1316, 34, 12)]
TOWERS = [  # rock spires that split the line: z, u, radius, height
    (112, -5, 6, 30), (258, 27, 5, 22), (330, -30, 6, 26), (404, 2, 5, 18), (520, -30, 7, 34), (590, 26, 5, 24), (700, 26, 7, 38), (760, -24, 6, 30),
    (1022, 24, 5, 20), (1376, 26, 6, 26), (1376, -26, 6, 24), (1618, 24, 7, 34), (1660, -32, 7, 40), (1766, 26, 6, 26), (1850, -30, 8, 44), (1932, -22, 7, 36), (1944, 25, 7, 40)]
ARCHES = [(832, 1), (880, 1), (926, 1), (970, 1), (1960, 0), (2000, 0)]  # ice ribs over the pipe, a rock arch pair before The Launch
GATES = [120, 240, 330, 430, 540, 640, 725, 850, 960, 1075, 1200, 1335, 1480, 1625, 1760, 1905, 2030, 2300]
CHECKPOINTS = [30, 140, 280, 400, 500, 575, 690, 810, 1010, 1120, 1215, 1380, 1590, 1730, 1830, 1940, 2140]
BELLS = [(196, -14, 7), (330, 48, 3), (404, 10, 14), (470, 8, 9), (690, 38, 3), (880, 14, 5), (996, 0, 14), (1166, -23, 9.5),
         (1200, -49, 3), (1540, 0, 6), (1760, 47, 3), (2170, -14, 46)]
SECTIONS = [("The Drop", 20, 118), ("Blue Gully", 118, 380), ("Broken Steps", 380, 572), ("Treetops", 572, 796), ("Ice Pipe", 796, 1010),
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
        fall = (base(r["z"] - 12) - base(r["z"] + 12)) / 24 * .8
        y = float(base(r["z"])) + r["up"] + r["width"] * .22 - (zz - r["z"]) * fall
        out.append(dict(id=r["id"], kind="ridge", points=np.round(np.stack([x, y, zz], 1), 3).tolist()))
    return out


def place(z, u, up):
    x = float(centre(z)) + u
    return [round(x, 3), round(float(terrain(x, z)) + up, 3), float(z)]


def yaw(z):
    return round(math.degrees(math.atan2(float(centre(z + 6) - centre(z - 6)), 12)), 2)


def best_u(z):
    """Middle of the ice line where there is one, else the canyon middle."""
    for g in GULLIES:
        if g["z0"] + 10 < z < g["z1"] - 10:
            return float(g["u"](z))
    return 0.0


def course():
    zz = np.arange(Z0, Z1 + .1, 5.0)
    xs = centre(zz)
    return dict(
        hub=list(HUB), start=START, finish=FINISH, lip=LIP,
        line=np.round(np.stack([xs, terrain(xs, zz), zz], 1), 3).tolist(),
        halfWidth=np.round(floor_w(zz), 2).tolist(),
        gates=[dict(position=place(z, best_u(z) * .5, 0), half=11.0, yaw=yaw(z)) for z in GATES],
        checkpoints=[dict(position=place(z, best_u(z), .6), yaw=yaw(z)) for z in CHECKPOINTS],
        bells=[place(*b) for b in BELLS], roofs=ROOFS, houses=HOUSES, towers=TOWERS, arches=ARCHES, rails=rails(),
        lips=[dict(position=place(float(step_lip(s, u)) - .4, u, 0), side=side) for s in STEPS for u, side in ((s["a"] + 2.0, -1), (s["b"] - 2.0, 1))]
        + [dict(position=place(LIP - .4, u, 0), side=1 if u > 0 else -1) for u in (-15.0, 15.0)],
        sections=[dict(name=n, start=a, end=b) for n, a, b in SECTIONS])


# ---- check ride ------------------------------------------------------------
class Ride:
    """A point rider on one line, with the same forces as the Unity graph."""

    def __init__(self, line):
        self.z = np.arange(Z0, Z1, .25)
        u = line(self.z)
        x = centre(self.z) + u
        self.y = terrain(x, self.z)
        self.x = x

    def floor(self, z):
        return float(np.interp(z, self.z, self.y))

    def run(self, tuck=1.0, boost=0.0, dt=.02, log=None):
        z, v = START, np.array([6.0, 0.0])
        y, t, air, top, flights, take = self.floor(z), 0.0, 0.0, 0.0, [], 0.0
        while z < FINISH and t < 240:
            f = self.floor(z)
            sl = (self.floor(z + .5) - self.floor(z - .5))
            tan = np.array([1, sl]) / math.hypot(1, sl)
            nor = np.array([-tan[1], tan[0]])
            if y - f < .15 and v @ nor < 1.2 and abs(sl) < 2.5:
                if air > .5:
                    flights.append((round(take), round(z), round(air, 1), round(float(-(v @ nor)), 1)))
                air = 0
                s = float(v @ tan)
                s = max(4.0, s + (-9.81 * tan[1] - .35 - (.0058 - .0014 * tuck) * s * s + boost) * dt)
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
                log.append((t, z, y, float(np.hypot(*v)), air))
        return dict(time=round(t, 1), top=round(top * 3.6), air=round(sum(f[2] for f in flights), 1), flights=flights)


LINES = {"middle": lambda z: z * 0, "left": lambda z: z * 0 - 16, "right": lambda z: z * 0 + 16,
         "ice": lambda z: np.array([best_u(q) for q in z]), "high right": lambda z: 48 * smooth(200, 236, z) * (1 - smooth(440, 470, z))}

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
    if "--plot" in sys.argv:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        zz = np.arange(Z0, Z1, 1.0)
        uu = np.arange(-95, 95.1, 1.0)
        U, Zg = np.meshgrid(uu, zz)
        Y = terrain(centre(Zg) + U, Zg)
        gy, gx = np.gradient(Y)
        n = np.stack([-gx, np.ones_like(gx), -gy], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        shade = np.clip(n @ np.array([.52, .5, .69]), 0, 1)
        im = np.stack([shade * .75 + .2, shade * .7 + .25, shade * .55 + .4], -1)
        k = ice(centre(Zg) + U, Zg)[..., None]
        im = im * (1 - k) + im * np.array([.35, .95, .95]) * k
        fig, ax = plt.subplots(5, 1, figsize=(20, 22))
        for i in range(4):
            a, b = i * 620, (i + 1) * 620
            ax[i].imshow(np.clip(im[a:b].transpose(1, 0, 2), 0, 1), origin="lower", extent=[Z0 + a, Z0 + min(b, len(zz)), -95, 95], aspect="equal")
            for r in data["rails"]:
                p = np.array(r["points"])
                ax[i].plot(p[:, 2], p[:, 0] - centre(p[:, 2]), "r" if r["kind"] == "cable" else "orange", lw=2)
            for t in TOWERS:
                ax[i].add_patch(plt.Circle((t[0], t[1]), t[2], color="#443"))
            ax[i].set_xlim(Z0 + a, Z0 + b)
            ax[i].set_ylim(-95, 95)
        for name, log in logs.items():
            ax[4].plot(log[:, 1], log[:, 2], lw=.8, label=name)
        ax[4].plot(zz, terrain(centre(zz), zz), "k", lw=.6)
        ax[4].legend()
        plt.tight_layout()
        plt.savefig(ROOT / "output/course.png", dpi=62)
