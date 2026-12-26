"""Moon Drop: the Alps in space. An icy moon with little gravity under a ringed planet: from a hut under glass over craters and breathing crevasses, through a crashed cargo ship,
along a mass driver, past geysers and through a hill full of crystals down to a small base with cowbells and flower boxes."""
import numpy as np
from slopelib import Slope, noise, ready, smooth

ID, NAME = "moon_drop", "Moon Drop"
GRAVITY = 5.4
Z1, FINISH = 1920.0, 1790.0
LOOK = dict(sky="black, stars, a ringed planet")
CENTRE = [(20, 0), (180, 0), (330, 10), (480, 6), (640, -8), (800, -16), (960, -8), (1100, 8), (1250, 14), (1400, 6), (1540, 0), (1920, 0)]
GRADE = [(20, 0), (34, .12), (54, .55), (130, .58), (162, .44), (190, .42), (200, .66), (222, .62), (242, .26), (258, .13), (300, .13), (322, .32), (344, .52), (378, .50), (404, .34), (430, .36), (452, .43), (470, .42), (480, .66), (503, .62), (522, .26), (540, .13), (562, .13), (588, .27), (640, .36),
         (700, .42), (760, .52), (900, .50), (940, .48), (1016, .50), (1036, .38), (1090, .44), (1118, .38), (1165, .43), (1400, .43), (1440, .48), (1470, .43), (1482, .68), (1504, .64), (1524, .26), (1542, .13), (1592, .13), (1620, .40), (1725, .45), (1765, .24), (1795, .08), (1920, .02)]
FLOOR = [(20, 20), (60, 34), (140, 44), (220, 48), (420, 48), (520, 46), (640, 46), (900, 46), (1130, 48), (1200, 46), (1400, 44), (1480, 50), (1700, 54), (1920, 62)]
WALLS = [(20, -8, -8), (70, 10, 10), (150, 18, 18), (300, 20, 22), (440, 14, 16), (640, 18, 18), (900, 16, 14), (1120, 18, 18), (1400, 20, 18), (1480, 12, 12), (1650, 10, 10), (1920, 8, 8)]
STEPS = [
    dict(z=196, a=-46, b=46, d=.5, run=40, kick=2.35, L=17, land=40, cut=2.3, rough=0, throw=True),
    dict(z=476, a=-46, b=46, d=.5, run=40, kick=2.75, L=17, land=40, cut=3.0, rough=0, throw=True),
    dict(z=1476, a=-48, b=48, d=.5, run=40, kick=2.45, L=17, land=40, cut=2.7, rough=0, throw=True),
]
# z, u, radius, depth, rim. In the way they stay so shallow that their far side still falls: no hollow holds a rider
CRATERS = [(322, 2, 46, 3.0, .9), (398, -30, 24, 1.7, .5), (424, 26, 26, 2.0, .6), (585, 32, 20, .8, .4), (930, 28, 24, 1.8, .6), (1050, -34, 22, 1.8, .6), (1135, 22, 20, 1.6, .5), (1436, -26, 22, 1.7, .5), (1660, 34, 24, 1.8, .6), (1690, -34, 22, 1.7, .6),
           (120, 74, 30, 9, 2.6), (232, -92, 40, 13, 4), (330, 96, 46, 15, 4.5), (452, -88, 30, 9, 3), (560, 92, 36, 11, 3.5), (610, -84, 26, 8, 2.6), (742, 98, 42, 13, 4), (905, -90, 38, 12, 3.6), (1010, 90, 34, 11, 3.4), (1120, -96, 44, 14, 4.2), (1450, 92, 30, 9, 3), (1530, -86, 38, 12, 3.6), (1660, 100, 40, 12, 3.8), (1800, -92, 44, 13, 4)]
CRACKS = [dict(lip=l, w=round(w * k, 1), a=a, b=b, taper=t, depth=600) for l, k in ((476, 1),) for a, b, w, t in ((-62, -34, 15, 14), (-26, -9, 9, 7), (9, 26, 9, 7), (34, 62, 15, 14))]
ROADS = [
    dict(id="hull", path=[(652, -14, None), (690, -20, -2), (740, -22, -3.5), (820, -21, -3.5), (862, -17, -2), (900, -12, None)], w=9, edge=6, berm=.5, bowl=1.4),
    dict(id="hall", path=[(1158, 8, None), (1196, 13, -3), (1250, 16, -5), (1320, 13, -5), (1368, 8, -3), (1410, 4, None)], w=12, edge=9, berm=.7, bowl=2.6),
]
GULLIES, BUMPS, SPINES = [], [], []
ICE = [("hall", 1220, 1350, .3)]
DECKS = [
    dict(id="wing", kind="hull", path=[(692, 24, .1), (706, 24, .8), (750, 25, 4.0), (806, 24, 7.0)], w=9.4, bank=.25),
    dict(id="shoulder", kind="rock", path=[(1180, -20, .1), (1194, -21, .8), (1240, -25, 3.4), (1282, -26, 5.8)], w=10.0, bank=1.4),
]
CEILINGS = [dict(path=[(690, -20), (740, -22), (820, -21), (866, -17)], w=10, h=12, kind="ship"), dict(path=[(1190, 12), (1250, 16), (1320, 13), (1372, 8)], w=23, h=24, kind="crystal")]
CABLES = [
    dict(id="driver", kind="driver", pts=[(962, -14, .6), (977, -14, 1.0), (1000, -13, 3.0), (1040, -11, 5.0), (1062, -10, 5.8)]),
    dict(id="hose", kind="steel", pts=[(716, 9, .6), (732, 9, .9), (776, 9, 1.6), (820, 8, 1.0)]),
    dict(id="mast", kind="steel", pts=[(1612, 11, .6), (1628, 11, .8), (1664, 11, 1.3), (1702, 9, .6)]),
]
LOGS, TOWERS = [], []
GATES = [90, 215, 562, 906, 1430, 1600, 1740]
CHECKPOINTS = [30, 150, 280, 410, 540, 640, 780, 905, 1030, 1150, 1290, 1430, 1580, 1720]
BELLS = [(206, 0, 8), (300, -26, 3), (488, 0, 9), (760, -22, 3), (816, 24, 12), (1000, 14, 4), (1118, -8, 6), (1270, 16, 3), (1292, -26, 10), (1488, 0, 10), (1700, 12, 5)]
FORKS = [dict(name="The wreck", z=640, marks=[(720, -20, 22), (728, 2, 16), (720, 24, 16)]), dict(name="Mass driver", z=912, marks=[(944, -14, 6), (960, 12, 6)]), dict(name="Crystal hill", z=1140, marks=[(1190, 13, 14), (1184, -20, 9)])]
WAYS = dict(
    ship=[(20, 0), (120, 0), (200, -3), (300, -20), (380, -20), (470, -16), (530, -13), (570, -6), (652, -14), (690, -20), (740, -22), (820, -21), (862, -17), (906, -9), (960, 4), (1040, 10), (1100, 0), (1150, -14), (1190, -20), (1240, -25), (1282, -26), (1320, -28), (1350, -27), (1385, -19), (1430, -6), (1476, -3), (1580, 7), (1612, 11), (1664, 11), (1702, 9), (1735, 3), (1790, 0), (1920, 0)],
    ridge=[(20, 0), (120, 0), (200, 4), (300, 22), (380, 23), (470, 16), (530, 14), (570, 9), (610, 19), (650, 24), (690, 24), (750, 25), (806, 24), (870, 15), (906, 8), (970, 11), (1040, 13), (1110, 11), (1158, 8), (1196, 13), (1250, 16), (1320, 13), (1368, 8), (1410, 4), (1476, 0), (1580, 2), (1640, 6), (1740, 4), (1920, 0)],
    rings=[(20, 0), (120, 0), (200, 0), (300, 1), (380, 1), (470, 0), (560, 0), (650, 1), (716, 1), (776, 1), (850, 0), (906, -7), (962, -14), (1000, -13), (1066, -10), (1120, 2), (1158, 8), (1196, 13), (1250, 16), (1320, 13), (1368, 8), (1410, 4), (1476, 3), (1580, -6), (1640, -15), (1690, -11), (1735, -1), (1790, 0), (1920, 0)],
)
SECTIONS = [("Glass Hut", 20, 190), ("Three Craters", 190, 440), ("Breathing Crevasses", 440, 650), ("The Wreck", 650, 900), ("Mass Driver", 900, 1150), ("Crystal Hill", 1150, 1420), ("Edelweiss Base", 1420, 1920)]
BUILD = dict(folder="Moon", trim="Moon/Trim.png", chalets=False, dress="slopes/moon_drop_dress.py", back=-80.0, pieces=20, trees=0, seed=77, inner=lambda z: False, bare=lambda z: .35, clear=1500, sunny=(1.20, 1.0, .78), shady=(.40, .52, .84),
             cliffs=lambda z, u: False, high=lambda z, u: False, depth=(.02, .05, .10))


def small_craters():
    g, out = np.random.default_rng(12), []
    calm = [(150, 290), (440, 640), (1420, 1610), (1750, 1950), (20, 90)]
    for _ in range(900):
        z, u = g.uniform(60, 1900), g.uniform(-150, 150)
        r = 3.2 * g.uniform(.12, 1) ** -.75
        w = 46
        if r > 16 or (abs(u) < w and (r > 9 or any(a < z < b for a, b in calm) or any(c["z0"] - 16 < z < c["z1"] + 10 and abs(u - float(c["u"](z))) < c["w"] + r + 5 for c in P.roads + P.DECKS))):
            continue
        if any((z - q[0]) ** 2 + (u - q[1]) ** 2 < (r + q[2] * .7) ** 2 for q in out):
            continue
        k = .10 if abs(u) < w else .24
        out.append((z, u, r, r * k, r * k * .32))
    return out


DRIFTS = dict(wing=(680, 726, 764, 13), shoulder=(1172, 1206, 1236, 13))  # from, full until, gone at, how wide


class Moon(Slope):
    """The mountain with its craters: a bowl, a sharp rim, a skirt of what was thrown out."""
    holes = ()

    def rim(self, x, z):
        y = super().rim(x, z)
        if not self.holes or not np.size(y):
            return y
        x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
        lo, hi, u, y = z.min(), z.max(), x - self.centre(z), np.array(y, float)
        for cz, cu, r, deep, high in self.holes:
            if cz + 2.4 * r < lo or cz - 2.4 * r > hi:
                continue
            m = (np.abs(z - cz) < 2.4 * r) & (np.abs(u - cu) < 2.4 * r)
            if not m.any():
                continue
            du, dz = u[m] - cu, z[m] - cz
            q = np.hypot(du, dz) / r
            q = q * (1 + .07 * noise(du / r * 3 + cz, dz / r * 3, 1.0, 5) + .03 * noise(du / r * 8 + cz, dz / r * 8, 1.0, 6))
            h = np.where(q < 1, -deep * (1 - np.clip(q, 0, 1) ** 2.4) + high * smooth(.70, 1, q), high * np.exp(-(np.maximum(q, 1) - 1) / .32)) * (1 - smooth(1.7, 2.35, q))
            y[m] += h * smooth(24, 60, z[m])
        for d in self.DECKS:  # snow drifted up against the way onto a deck: whoever drifts in from the side rides up instead of into its flank
            a, b, c, wide = DRIFTS[d["id"]]
            m = (z > a) & (z < c) & (np.abs(u - d["u"](z)) < d["w"] + 16)
            if not m.any():
                continue
            zz, off = z[m], u[m] - d["u"](z[m])
            out = np.maximum(np.abs(off) - d["w"], 0)
            top = d["y"](np.clip(zz, d["z0"], d["z1"])) - .22
            h = np.maximum(top - y[m], 0) * (1 - smooth(0, 1, out / wide)) * smooth(a, a + 8, zz) * (1 - smooth(b, c, zz))
            y[m] += h * (off > -1e9 if d["id"] == "wing" else 1 - smooth(1186, 1194, zz) * (off > 0))
        return y


P = Slope(globals())
CRATERS = CRATERS + small_craters()
Moon.holes = CRATERS
S = Moon(globals())
ready(globals(), (0.0, 0.0, -5500.0))
