"""Black Abyss: into a glacier that is falling apart, and down after the water that ran away under it.
Chapter 1: a crack to leap in the sun, three mouths in a wall of ice, three tunnels that swing apart, a cathedral of ice with a bottomless crack down its middle and a spine of ice across it, a leap in the
dark under a roof that is split open to the sky, two tunnels that cross over each other. Chapter 2, open to the sky: a street of leaning ice towers, icebergs stranded in a lake that ran dry, the round well it
ran away through. Chapter 3, under the ice again: the river's bed as a halfpipe, the foot of the well with the river hanging in it as a frozen fall, the mammoth, black cracks with crystals growing out of them, the throat.
And one last leap out into the light. The ice itself (roofs, walls, pillars, the depths of the cracks) is grown by abyss_ice.py from these numbers."""
import numpy as np

from slopelib import Slope, ready, smooth

ID, NAME = "black_abyss", "Black Abyss"
D = 3100.0  # so far down has the last leap moved since the mountain was short: all of its numbers are the old ones
end = lambda *rows: [(r[0] + D, *r[1:]) for r in rows]
Z1, FINISH = 1720.0 + D, 1600.0 + D
LOOK = dict(sky="blue ice, black cracks")
CENTRE = [(20, 0), (180, 0), (300, 8), (430, 30), (560, 40), (700, 16), (860, -24), (1030, -34), (1150, -10), (1270, 30),
          (1420, 38), (1600, 30), (1780, 20), (1960, 24), (2130, 32), (2300, 30), (2440, 22), (2600, 14), (2740, 14), (2880, 22), (3010, 28), (3140, 24), (3270, 16), (3420, 12), (3580, 16), (3760, 24), (3900, 26), (4060, 20), (4200, 18),
          *end((1220, 22), (1290, 34), (1400, 40), (1520, 20), (1600, 10), (1720, 10))]
GRADE = [(20, 0), (34, .12), (54, .5), (120, .5), (128, .34), (154, .34), (168, .42), (239, .40), (300, .27), (560, .27), (600, .24), (800, .26), (846, .34), (884, .35), (900, .50), (1040, .46), (1110, .29), (1250, .28),
         (1310, .36), (1380, .44), (1660, .45), (1740, .30), (1800, .24), (1900, .27), (2060, .30), (2150, .38), (2230, .34), (2320, .26), (2500, .27), (2545, .40), (2640, .44), (2690, .32), (2760, .33), (3040, .35), (3100, .28), (3170, .24), (3360, .27), (3420, .36), (3480, .28), (3700, .27),
         (3756, .36), (3800, .40), (3840, .34), (3872, .33), (3900, .43), (3950, .34), (3985, .33), (4010, .43), (4056, .34), (4090, .36), (4130, .43), (4190, .51), (4240, .48), (4290, .38), *end((1245, .32), (1296, .33), (1344, .35), (1360, .54), (1560, .52), (1604, .24), (1636, .10), (1720, .02))]
FLOOR = [(20, 20), (60, 34), (140, 44), (280, 42), (330, 34), (540, 34), (600, 50), (800, 52), (900, 46), (1010, 44), (1066, 29), (1190, 26), (1240, 32), (1320, 46), (1450, 50), (1660, 50), (1800, 52), (2200, 52), (2330, 52), (2520, 52), (2640, 44), (2700, 36), (3050, 36), (3120, 50), (3380, 50), (3440, 42), (3500, 48),
         (3720, 48), (3800, 42), (4100, 42), (4156, 30), (4310, 30), *end((1300, 46), (1440, 48), (1720, 60))]
WALLS = [(20, -8, -8), (70, 12, 12), (150, 26, 26), (300, 44, 44), (560, 46, 46), (840, 46, 46), (1000, 44, 44), (1240, 40, 40), (1400, 34, 34), (1700, 30, 36), (2000, 34, 28), (2400, 36, 36), (2640, 44, 44), (4240, 44, 44), *end((1240, 40, 40), (1340, 24, 24), (1480, 16, 16), (1720, 8, 8))]
# the ice between the tunnels: a rider meets it as a bank of snow and then a wall
RIDGES = [dict(z=436, h=26, half=104), dict(z=1148, h=26, half=88), dict(z=2885, h=24, half=170)]
low = lambda z, a, b, **k: dict(dict(z=z, a=a, b=b, d=.7, run=32, kick=1.6, L=13, land=52, cut=1.8, rough=.5), **k)  # a small jump: about a second in the air
STEPS = [
    dict(z=150, a=-46, b=46, d=.39, run=40, kick=3.1, L=16, land=70, cut=3.4, rough=.3, throw=True),
    dict(z=884, a=-48, b=48, d=1.2, run=44, kick=3.4, L=17, land=120, cut=4.6, rough=.3, throw=True),
    low(1432, -22, 18, skew=.12), low(1530, -20, 20, skew=-.10), low(1632, -22, 20, skew=.08),
    low(1548, -45, -31, d=.5), low(1500, 32, 49, d=.5), low(1965, 20, 46, d=.6), low(2160, -30, 30, skew=.12), low(2582, -40, 40), low(2905, -8, 22, d=.6), low(3290, 14, 46, d=.6), low(3655, -26, 28, d=.6),
    low(3872, -46, 46), low(3985, -46, 46, kick=1.0, land=60), low(4090, -46, 46, kick=.9, land=64),
    dict(z=1344 + D, a=-48, b=48, d=1.2, run=46, kick=3, L=17, land=144, cut=4.8, rough=.3, throw=True),
]
CRACKS = [
    dict(lip=150, w=11.5, a=-60, b=60, depth=60),
    dict(path=[(600, 2), (660, 6), (720, 2), (780, -2), (836, -3)], half=9.5, depth=60),
    dict(lip=884, w=15, a=-66, b=66, depth=60),
    dict(path=[(2386, 0), (2410, 1), (2435, 1), (2460, -1), (2484, -2)], half=23.5, depth=60, well=True),  # the round well
    *(dict(path=[(a, u), ((a + b) / 2, u + q), (b, u)], half=4.0, depth=60, crystals=True) for a, b, u, q in ((3838, 3902, 15, .5), (3850, 3930, -15, -.5), (3932, 4008, 14.5, -.5), (3966, 4056, -15, .5), (4038, 4066, 13.5, 0))),
    dict(lip=1344 + D, w=20, a=-70, b=70, depth=60),
]
ROADS = [
    dict(id="west", path=[(286, -14, None), (340, -34, 0), (396, -54, 0), (450, -61, 0), (504, -54, 0), (590, -34, None)], w=9.5, edge=7, berm=.6, bowl=1.2),
    dict(id="deep", path=[(286, 0, None), (340, 1, -3), (396, 4, -8), (450, 2, -10), (504, -4, -7), (584, -14, None)], w=9, edge=7, berm=.6, bowl=1.2),
    dict(id="east", path=[(286, 14, None), (340, 34, 0), (396, 54, -1), (450, 61, -1), (504, 54, -1), (590, 34, None)], w=9.5, edge=7, berm=.6, bowl=1.2),
    dict(id="over", path=[(1040, 20, None), (1074, 19, 2.0), (1112, 11, 4.5), (1148, 0, 5.0), (1184, -11, 4.5), (1224, -19, 2.0), (1266, -18, None)], w=8.5, edge=7, berm=.6, bowl=1.2),
    dict(id="under", path=[(1040, -20, None), (1074, -20, -3), (1112, -12, -8), (1148, 0, -9.5), (1184, 12, -8), (1224, 20, -4), (1266, 18, None)], w=8.5, edge=6, berm=.6, bowl=1.2),
    dict(id="slot", path=[(1356, 20, None), (1410, 34, -5), (1480, 40, -9), (1560, 38, -10), (1630, 40, -8), (1690, 32, -3), (1736, 20, None)], w=7.5, edge=5.5, berm=0, bowl=2.2),
    dict(id="ledge", path=[(1370, -22, None), (1430, -34, 4), (1520, -39, 7), (1610, -38, 6), (1680, -30, 2.5), (1730, -20, None)], w=8, edge=9, berm=.5, bowl=1.0),
    dict(id="rim_l", path=[(2330, -22, None), (2390, -37, -1), (2440, -39, -1.5), (2490, -36, -.5), (2546, -20, None)], w=8.5, edge=8, berm=.9, bowl=1.6),
    dict(id="rim_r", path=[(2322, 22, None), (2384, 37, 5.5), (2440, 40, 6.5), (2490, 37, 5), (2550, 20, None)], w=8.5, edge=8, berm=.9, bowl=1.6),
    dict(id="pipe", path=[(2694, 8, None), (2750, 10, -3), (2830, 17, -6), (2920, 5, -7), (3010, 12, -5), (3078, 6, None)], w=14, edge=6, inn=30, out=30, berm=0, bowl=5.6),
    dict(id="gallery", path=[(2694, -16, None), (2750, -31, 4), (2830, -30, 8), (2920, -39, 8.5), (3010, -32, 5), (3080, -20, None)], w=8, edge=7, berm=.7, bowl=1.2),
    dict(id="behind", path=[(3130, -24, None), (3190, -37, -1.5), (3250, -41, -2.5), (3310, -38, -2), (3370, -24, None)], w=8, edge=8, berm=0, bowl=1.4),
    dict(id="bank", path=[(3470, 20, None), (3540, 36, 5), (3620, 38, 6.5), (3690, 34, 4.5), (3754, 20, None)], w=8.5, edge=8, berm=.6, bowl=1.2),
    dict(id="stream", path=[(3458, 4, None), (3520, 13, -3), (3600, 14, -4.5), (3680, 11, -3.5), (3750, 4, None)], w=8, edge=8, berm=0, bowl=1.8),
    dict(id="rib_l", path=[(4128, -11, None), (4170, -20, 4), (4230, -21, 5), (4290, -18, 3), (4336, -10, None)], w=6.5, edge=6, berm=.6, bowl=1.0),
    dict(id="rib_r", path=[(4128, 11, None), (4170, 20, 3), (4230, 21, 4), (4290, 18, 2.5), (4336, 10, None)], w=6.5, edge=6, berm=.6, bowl=1.0),
]
GULLIES = [dict(id="gullet", path=[(4124, 0), (4170, -2), (4240, 2), (4350, 0)], w=13, depth=2.6, flat=2.0)]
BUMPS = [dict(a=1850, b=2130, ua=18, ub=46, h=.75, along=29, across=0)]  # waves between the bergs
SPINES = []
ICE = [("deep", 372, 520, .6), ("west", 500, 540, .4), ("east", 480, 520, .4), ("under", 1090, 1200, .6), ("slot", 1470, 1580, .6), ("ledge", 1470, 1640, .4), ("gallery", 2790, 2980, .45), ("pipe", 2790, 2960, .34), ("stream", 3530, 3680, .5)]
DECKS = [dict(id="ice_bridge", kind="ice", path=[(612, -21, .1), (650, -16, .5), (704, 0, 1.0), (760, 16, .5), (806, 24, .1)], w=9.4, bank=2.6, under=("west", "east")),
         dict(id="cross", kind="ice", path=[(1090, 16, .1), (1116, 10, .2), (1148, 0, 14.4), (1180, -10, .2), (1206, -16, .1)], w=11.5, bank=4.4, under=("west",), ease=30),
         dict(id="berg_back", kind="ice", path=[(1880, -33, .1), (1930, -36, 3.0), (1985, -38, 5.0), (2036, -37, 4.0)], w=9.5, bank=2.4, under=("west", "deep"), ease=14),
         dict(id="arch", kind="ice", path=[(2354, 0, .1), (2390, 2, .8), (2435, 1, 2.6), (2478, -2, .8), (2510, -2, .1)], w=9.0, bank=2.8, under=("west", "east"), ease=16)]
CEILINGS = [dict(path=[(322, -28), (396, -54), (450, -61), (504, -54), (560, -44)], w=10, h=11, kind="ice"), dict(path=[(322, 1), (396, 4), (450, 2), (504, -4), (560, -10)], w=9.5, h=11, kind="ice"),
            dict(path=[(322, 28), (396, 54), (450, 61), (504, 54), (560, 44)], w=10, h=11, kind="ice"), dict(path=[(580, 0), (700, 0), (1040, 0)], w=66, h=44, kind="ice"), dict(path=[(1050, 0), (1148, 0), (1260, 0)], w=36, h=26, kind="ice"),
            dict(path=[(1950, -4), (1990, -3), (2034, -3)], w=11, h=12, kind="ice"),
            dict(path=[(2716, 9), (2830, 17), (2920, 5), (3010, 12), (3070, 7)], w=18, h=15, kind="ice"), dict(path=[(2722, -24), (2830, -30), (2920, -39), (3010, -32), (3070, -22)], w=9, h=10, kind="ice"),
            dict(path=[(3390, 0), (3600, 0), (4126, 0)], w=60, h=34, kind="ice"), dict(path=[(4128, 0), (4240, 0), (4384, 0)], w=34, h=20, kind="ice")]
CABLES = [
    dict(id="blue_edge", kind="ice", pts=[(660, -39, .6), (676, -39, .8), (730, -38, 1.5), (790, -33, 1.2)]),
    dict(id="glass_edge", kind="ice", pts=[(630, 41, .6), (646, 41, .8), (700, 43, 1.6), (760, 40, 1.4)]),
    dict(id="tower_edge", kind="ice", pts=[(1500, -36, .6), (1516, -36, .8), (1570, -35, 1.4), (1626, -34, 1.1)]),
    dict(id="shore_edge", kind="ice", pts=[(2120, 26, .6), (2136, 26, .8), (2180, 24, 1.4), (2226, 20, 1.1)]),
    dict(id="rim_edge", kind="ice", pts=[(2400, 35, .6), (2416, 35, .8), (2450, 35, 1.3), (2492, 34, 1.0)]),
    dict(id="fall_edge", kind="ice", pts=[(3200, 30, .6), (3216, 30, .8), (3270, 31, 1.4), (3320, 28, 1.1)]),
    dict(id="bank_edge", kind="ice", pts=[(3580, 34, .6), (3596, 34, .8), (3640, 34, 1.3), (3686, 32, 1.0)]),
    dict(id="sun_edge", kind="ice", pts=end((1480, 12, .6), (1496, 12, .8), (1540, 14, 1.4), (1574, 14, 1.1))),
]
LOGS, TOWERS = [], [(236, -44, 5, 20), (244, 46, 5, 18), (1500 + D, -44, 5, 20)]
GATES = [48, 130, 250, 960, 1310, 1760, 2250, 2660, 3110, 3420, 3790, 4124, *(z + D for z in (1300, 1420, 1540))]
CHECKPOINTS = [30, 130, 250, 420, 590, 720, 850, 1000, 1140, 1280, 1400, 1580, 1740, 1880, 2060, 2220, 2350, 2530, 2670, 2800, 2940, 3090, 3230, 3400, 3540, 3680, 3800, 3920, 4030, 4130, 4240, *(z + D for z in (1280, 1330, 1420, 1540))]
BELLS = [(156, 0, 9), (450, -61, 3), (450, 2, 3), (450, 61, 3), (710, 2, 9), (896, 0, 12), (1148, 0, 18), (1148, 0, 3), (1560, 38, 3), (1990, -3, 3), (2435, 1, 6), (2920, -39, 3), (3250, -41, 3), (3600, -8, 3), (4030, 0, 4), (1358 + D, 0, 13)]
FORKS = [dict(name="Three mouths", z=290, marks=[(326, -29, 6), (326, 1, 4), (326, 29, 6)]), dict(name="The crack hall", z=606, marks=[(646, -36, 5), (650, -16, 5)]), dict(name="The twist", z=1026, marks=[(1066, 22, 5), (1066, -23, 9)]),
         dict(name="The icefall", z=1370, marks=[(1396, 31, 12), (1410, -30, 5), (1420, -2, 4)]), dict(name="The bergs", z=1870, marks=[(1910, -34, 5), (1940, -4, 6), (1920, 32, 4)]), dict(name="The well", z=2340, marks=[(2386, -36, 5), (2384, 1, 4), (2384, 36, 5)]),
         dict(name="The pipe", z=2690, marks=[(2726, 9, 5), (2730, -27, 5)]), dict(name="Behind the fall", z=3150, marks=[(3190, -36, 5), (3190, 30, 5)]), dict(name="The mammoth", z=3480, marks=[(3530, -8, 6), (3530, 34, 5)])]
E = [(1306 + D, -9, 9, -9), (1344 + D, -4, 4, -4), (1450 + D, 0, 0, 0), (1600 + D, 0, 0, 0), (1720 + D, 0, 0, 0)]
NEW = [  # z, deep, west, east
    (1310, -8, 8, -8), (1360, -5, 18, -18), (1410, -4, 33, -29), (1480, -2, 40, -37), (1560, 1, 38, -39), (1630, 1, 40, -36), (1690, 0, 32, -28), (1736, -1, 18, -17), (1764, -2, 9, -10), (1820, -3, 16, -20), (1880, -4, 28, -33), (1950, -4, 33, -36), (1990, -3, 32, -38), (2036, -3, 30, -37),
    (2100, -2, 26, -28), (2180, -1, 16, -17), (2250, 0, 9, -9), (2330, 0, 23, -22), (2388, 1, 37, -37), (2435, 1, 40, -39), (2490, -2, 37, -36), (2548, -1, 20, -20), (2620, 1, 10, -9), (2660, 2, 9, -8), (2700, 5, 11, -17), (2750, 7, 14, -31), (2830, 12, 22, -30), (2920, 0, 9, -39), (3010, 8, 17, -32), (3080, 2, 11, -20), (3106, 0, 9, -10),
    (3146, 0, 15, -27), (3190, 0, 27, -37), (3250, 0, 32, -41), (3310, 0, 28, -38), (3370, 0, 14, -23), (3420, 1, 8, -9), (3470, 6, 20, -9), (3540, 13, 36, -8), (3578, 14, 37, -10), (3610, 14, 38, -8), (3690, 10, 34, -9), (3754, 4, 20, -9), (3790, 1, 11, -10), (3826, 0, 29, -27), (3860, 0, 30, -30), (3960, 0, 30, -30), (4056, 0, 30, -29), (4098, 0, 28, -20), (4128, 0, 10, -10),
    (4170, -2, 20, -20), (4230, 2, 21, -21), (4290, 1, 18, -18), (4340, -5, 11, -11)]
W0 = dict(
    deep=[(20, 0), (56, 6), (100, 13), (150, 4), (172, 1), (230, 0), (286, 0), (340, 1), (396, 4), (450, 2), (504, -4), (584, -17), (612, -21), (650, -16), (704, 0), (760, 16), (806, 24), (846, 14), (884, 6), (980, 6), (1040, 18), (1074, 19), (1112, 11), (1148, 0), (1184, -11), (1224, -19), (1266, -17)],
    west=[(20, 0), (56, -6), (100, -13), (150, -5), (172, -2), (230, -6), (286, -14), (340, -34), (396, -54), (450, -61), (504, -54), (590, -40), (640, -38), (720, -36), (800, -30), (846, -14), (884, -6), (980, -8), (1040, -20), (1074, -20), (1112, -12), (1148, 0), (1184, 12), (1224, 20), (1266, 17)],
    east=[(20, 0), (56, 6), (100, 13), (150, 5), (172, 2), (230, 6), (286, 14), (340, 34), (396, 54), (450, 61), (504, 54), (590, 38), (640, 39), (740, 40), (800, 36), (846, 20), (884, 8), (980, 8), (1040, 19), (1074, 19), (1112, 11), (1148, 0), (1184, -11), (1224, -19), (1266, -17)],
)
WAYS = {k: v + [(q[0], q[i + 1]) for q in NEW + E] for i, (k, v) in enumerate(W0.items())}
SECTIONS = [("Glacier Edge", 20, 290), ("Three Mouths", 290, 584), ("Cathedral of the Crack", 584, 860), ("The Split Roof", 860, 1040), ("The Twist", 1040, 1290), ("The Icefall", 1290, 1760), ("Stranded Bergs", 1760, 2240), ("The Moulin", 2240, 2690), ("The River Pipe", 2690, 3090),
            ("The Foot of the Well", 3090, 3430), ("The Mammoth", 3430, 3790), ("The Crystal Steps", 3790, 4120), ("The Throat", 4120, 1270 + D), ("Into the Light", 1270 + D, 1720 + D)]
BUILD = dict(folder="Abyss", work="output/long_abyss/work", dress="slopes/black_abyss_dress.py", back=-80.0, pieces=49, trees=170, seed=51, inner=lambda z: False, bare=lambda z: .45, clear=1500 + D, sunny=(1.20, 1.0, .78), shady=(.40, .52, .84),
             cliffs=lambda z, u: z < 262 or z > 1300 + D, high=lambda z, u: z < 270 or z > 1290 + D, depth=(.08, .32, .50))
SPLASH = dict(z=3250, u=0.0, h=3.2, r=26.0)  # where the frozen fall came down: a low dome of ice under the snow


class Abyss(Slope):
    """What only this mountain has: the dome under the frozen fall, and bridges whose banks grow and end slowly."""

    def rim(self, x, z):
        y = super().rim(x, z)
        r = np.hypot(np.asarray(x, float) - self.centre(z) - SPLASH["u"], np.asarray(z, float) - SPLASH["z"]) / SPLASH["r"]
        return y + SPLASH["h"] * np.where(r < 1, np.cos(np.clip(r, 0, 1) * np.pi) * .5 + .5, 0)

    def deck_bank(self, d, q, z):
        if "ease" not in d:
            return super().deck_bank(d, q, z)
        t = np.clip((np.abs(q) * d["w"] - d["w"] + 2.2) / 2.2, 0, 1)
        return d.get("bank", 0) * t * t * smooth(0, d["ease"], np.minimum(np.asarray(z, float) - d["z0"], d["z1"] - np.asarray(z, float)))


S = Abyss(globals())
ready(globals(), (-9000.0, 0.0, 0.0))
