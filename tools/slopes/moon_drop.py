"""Moon Drop: the Alps in space. An icy moon with little gravity under a ringed planet: from a hut under glass over craters and breathing crevasses, through a crashed cargo ship,
along a mass driver, past geysers and through a hill full of crystals down to a small base with cowbells and flower boxes.
Since version 2.2 the way goes on for 3,000 m between the hill and the base: a string of craters, a giant digger, a lift to the planet, floating rocks, a black shadow, sunflowers of sun panels, a bob run, and the cheese the moon is made of.
The numbers of the finale are the old ones, K further down."""
import numpy as np
from slopelib import Slope, noise, ready, smooth

ID, NAME = "moon_drop", "Moon Drop"
GRAVITY = 5.4
K, CUT = 3000.0, 1420.0  # so much new country lies after this place
Z1, FINISH = 1920.0 + K, 1790.0 + K
LOOK = dict(sky="black, stars, a ringed planet")


def later(rows):
    """The old numbers of the finale, moved down."""
    return [(q[0] + K, *q[1:]) for q in rows]


CENTRE = [(20, 0), (180, 0), (330, 10), (480, 6), (640, -8), (800, -16), (960, -8), (1100, 8), (1250, 14), (1400, 6),
          (1540, -12), (1680, 10), (1820, 18), (1980, -4), (2140, -20), (2290, -8), (2430, 14), (2580, 10), (2760, -14), (2920, -8), (3060, 0), (3300, 0), (3440, 14), (3600, 8), (3740, -10), (3880, 12), (4020, -8), (4180, -16), (4320, 8),
          *later([(1400, 6), (1540, 0), (1920, 0)])]
GRADE = [(20, 0), (34, .12), (54, .55), (130, .58), (162, .44), (190, .42), (200, .66), (222, .62), (242, .26), (258, .13), (300, .13), (322, .32), (344, .52), (378, .50), (404, .34), (430, .36), (452, .43), (470, .42), (480, .66), (503, .62), (522, .26), (540, .13), (562, .13), (588, .27), (640, .36),
         (700, .42), (760, .52), (900, .50), (940, .48), (1016, .50), (1036, .38), (1090, .44), (1118, .38), (1165, .43), (1400, .43),
         (1450, .47), (1740, .48), (1780, .38), (1840, .37), (2000, .39), (2040, .46), (2150, .44), (2190, .35), (2300, .34), (2400, .37), (2466, .39), (2478, .62), (2502, .58), (2524, .34), (2560, .36), (2700, .43), (2900, .45), (2960, .35), (3010, .30), (3100, .29), (3240, .32), (3318, .34), (3330, .60), (3356, .56), (3380, .36), (3440, .33), (3620, .35), (3680, .40), (3740, .50), (3980, .49), (4040, .37), (4110, .36), (4300, .40), (4360, .43),
         *later([(1420, .43), (1440, .48), (1470, .43), (1482, .68), (1504, .64), (1524, .26), (1542, .13), (1592, .13), (1620, .40), (1725, .45), (1765, .24), (1795, .08), (1920, .02)])]
FLOOR = [(20, 20), (60, 34), (140, 44), (220, 48), (420, 48), (520, 46), (640, 46), (900, 46), (1130, 48), (1200, 46), (1400, 44), (1480, 52), (1740, 52), (1840, 48), (2150, 50), (2280, 44), (2440, 46), (2620, 50), (2900, 50), (3020, 56), (3320, 56), (3420, 62), (3640, 62), (3720, 46), (4020, 44), (4120, 44), (4380, 44), *later([(1400, 44), (1480, 50), (1700, 54), (1920, 62)])]
WALLS = [(20, -8, -8), (70, 10, 10), (150, 18, 18), (300, 20, 22), (440, 14, 16), (640, 18, 18), (900, 16, 14), (1120, 18, 18), (1400, 20, 18), (1500, 24, 24), (1720, 22, 24), (1840, 14, 18), (2160, 16, 16), (2280, 22, 10), (2480, 20, 12), (2640, 16, 18), (2900, 18, 16), (3040, 10, 12), (3300, 10, 12), (3420, 16, 16), (3660, 18, 18), (3760, 24, 22), (4020, 22, 22), (4140, 16, 24), (4360, 18, 20), *later([(1400, 20, 18), (1480, 12, 12), (1650, 10, 10), (1920, 8, 8)])]
STEPS = [
    dict(z=196, a=-46, b=46, d=.5, run=40, kick=2.35, L=17, land=40, cut=2.3, rough=0, throw=True),
    dict(z=476, a=-46, b=46, d=.5, run=40, kick=2.75, L=17, land=40, cut=3.0, rough=0, throw=True),
    dict(z=2020, a=-46, b=8, d=.6, run=40, kick=.5, L=11, land=70, rough=.2),  # over the digger's last heap
    dict(z=2472, a=-44, b=44, d=.5, run=40, kick=2.0, L=17, land=44, cut=2.2, rough=0, throw=True),  # past the lift's last mast
    dict(z=3324, a=-50, b=50, d=.5, run=40, kick=1.5, L=17, land=44, cut=2.3, rough=0, throw=True),  # off the end of the landing strip, out of the shadow into the sun
    dict(z=3560, a=-22, b=22, d=.6, run=36, kick=.45, L=11, land=70, rough=.2),
    dict(z=3900, a=6, b=40, d=.8, run=36, kick=.6, L=11, land=70, rough=.2),
    dict(z=1476 + K, a=-48, b=48, d=.5, run=40, kick=2.45, L=17, land=40, cut=2.7, rough=0, throw=True),
]
# z, u, radius, depth, rim. In the way they stay so shallow that their far side still falls: no hollow holds a rider
CRATERS = [(322, 2, 46, 3.0, .9), (398, -30, 24, 1.7, .5), (424, 26, 26, 2.0, .6), (585, 32, 20, .8, .4), (930, 28, 24, 1.8, .6), (1050, -34, 22, 1.8, .6), (1135, 22, 20, 1.6, .5), *later([(1436, -26, 22, 1.7, .5), (1660, 34, 24, 1.8, .6), (1690, -34, 22, 1.7, .6)]),
           (120, 74, 30, 9, 2.6), (232, -92, 40, 13, 4), (330, 96, 46, 15, 4.5), (452, -88, 30, 9, 3), (560, 92, 36, 11, 3.5), (610, -84, 26, 8, 2.6), (742, 98, 42, 13, 4), (905, -90, 38, 12, 3.6), (1010, 90, 34, 11, 3.4), (1120, -96, 44, 14, 4.2), *later([(1450, 92, 30, 9, 3), (1530, -104, 38, 12, 3.6), (1660, 100, 40, 12, 3.8), (1800, -92, 44, 13, 4)]),
           # the string: bowl after bowl, left, right, left; the way swings up their outer walls
           (1488, -22, 34, 4.0, .8), (1546, 23, 35, 4.2, .8), (1606, -23, 35, 4.2, .8), (1666, 23, 34, 4.0, .8), (1724, -21, 32, 3.6, .7),
           (1560, -98, 40, 13, 4), (1640, 102, 38, 12, 3.6), (1830, -94, 40, 12, 3.6), (2070, 98, 36, 11, 3.4), (2240, -96, 42, 13, 4), (2540, -92, 36, 11, 3.4), (2700, 100, 44, 14, 4), (2880, -100, 40, 12, 3.8), (3420, 104, 44, 13, 4), (3560, -115, 46, 15, 4.4), (3800, 96, 36, 11, 3.4), (3960, -94, 34, 10, 3.2), (4240, 98, 40, 12, 3.6)]
# from, to, u from, u to, height, half width: cones of what the digger threw behind it
HEAPS = [(1868, 1868, -8, -8, 5.0, 12), (1902, 1902, -34, -34, 5.6, 13), (1932, 1932, -9, -9, 5.4, 12), (1966, 1966, -35, -35, 6.0, 13)]
CRACKS = [dict(lip=l, w=round(w * k, 1), a=a, b=b, taper=t, depth=600) for l, k in ((476, 1),) for a, b, w, t in ((-62, -34, 15, 14), (-26, -9, 9, 7), (9, 26, 9, 7), (34, 62, 15, 14))]
ROADS = [
    dict(id="hull", path=[(652, -14, None), (690, -20, -2), (740, -22, -3.5), (820, -21, -3.5), (862, -17, -2), (900, -12, None)], w=9, edge=6, berm=.5, bowl=1.4),
    dict(id="hall", path=[(1158, 8, None), (1196, 13, -3), (1250, 16, -5), (1320, 13, -5), (1368, 8, -3), (1410, 4, None)], w=12, edge=9, berm=.7, bowl=2.6),
    dict(id="station", path=[(2204, 9, None), (2240, 18, -1), (2290, 21, -1.5), (2340, 19, -1.5), (2390, 12, None)], w=9.5, edge=7, berm=.3, bowl=.8, inn=30, out=34),
    dict(id="bank", path=[(2204, -9, None), (2244, -25, .8), (2300, -31, 1.5), (2360, -27, 1.2), (2420, -14, None)], w=9.5, edge=9, berm=.8, bowl=1.6, inn=34, out=40),
    dict(id="taxi", path=[(3020, -9, None), (3070, -26, -.8), (3140, -34, -.8), (3220, -30, -.4), (3290, -13, None)], w=9.5, edge=8, berm=.5, bowl=1.4, inn=34, out=40),
    dict(id="bob", path=[(3700, -5, None), (3738, -15, -1.5), (3784, -27, -3), (3834, -13, -3), (3882, -30, -3), (3932, -15, -3), (3976, -23, -2), (4030, -8, None)], w=7.5, edge=4.5, berm=1.6, bowl=3.4, inn=30, out=36, rough=.05),
    dict(id="rooms", path=[(4080, 0, None), (4118, -6, -1.5), (4164, 5, -3), (4214, -8, -3), (4264, 6, -3), (4312, -4, -2), (4356, 0, None)], w=10, edge=8, berm=.4, bowl=2.2, inn=30, out=36),
    dict(id="cut", path=[(4080, -10, None), (4124, -30, -1), (4190, -36, -1.5), (4270, -35, -1.5), (4340, -22, -1), (4396, -10, None)], w=9.5, edge=8, berm=.4, bowl=1.2, inn=34, out=40),
]
GULLIES, BUMPS = [], [dict(a=3400, b=3500, ua=-52, ub=-26, along=30, across=0, h=.7), dict(a=2110, b=2180, ua=-44, ub=-16, along=30, across=0, h=.7)]
SPINES = [dict(path=[(3440, -3), (3510, 0), (3580, 4)], w=5.0, h=1.8)]
ICE = [("hall", 1220, 1350, .3), ("bob", 3730, 4000, .62)]
DECKS = [
    dict(id="wing", kind="hull", path=[(692, 24, .1), (706, 24, .8), (750, 25, 4.0), (806, 24, 7.0)], w=9.4, bank=.25),
    dict(id="shoulder", kind="rock", path=[(1180, -20, .1), (1194, -21, .8), (1240, -25, 3.4), (1282, -26, 5.8)], w=10.0, bank=1.4),
    dict(id="belt", kind="belt", path=[(1846, 21, -.5), (1864, 22, .5), (1910, 24, 3.3), (1960, 24, 5.0), (2010, 22, 5.8)], w=9.2, bank=1.4),
    dict(id="rock_a", kind="rock", path=[(2602, 20, -.6), (2624, 20, .5), (2652, 21, 3.5), (2682, 21, 6.0)], w=11.0, bank=1.5),
    dict(id="rock_b", kind="rock", path=[(2690, 21, 2.8), (2720, 19, 4.6), (2754, 14, 6.4)], w=12.0, bank=1.5),
    dict(id="rock_c", kind="rock", path=[(2762, 12, 3.2), (2800, 3, 5.0), (2842, -9, 5.2)], w=12.5, bank=1.5, under=("ship", "rings")),
    dict(id="hangar", kind="roof", path=[(3106, 24, -.5), (3124, 24, .6), (3160, 25, 3.8), (3214, 25, 6.0)], w=9.4, bank=.9),
    dict(id="stands", kind="roof", path=[(3748, 20, -.5), (3766, 20, .6), (3800, 22, 3.6), (3846, 22, 5.4)], w=9.4, bank=.9),
    dict(id="rind", kind="cheese", path=[(4114, 24, -.5), (4134, 24, .6), (4180, 27, 4.0), (4240, 26, 6.4)], w=10.0, bank=1.3),
]
CEILINGS = [dict(path=[(690, -20), (740, -22), (820, -21), (866, -17)], w=10, h=12, kind="ship"), dict(path=[(1190, 12), (1250, 16), (1320, 13), (1372, 8)], w=23, h=24, kind="crystal"),
            dict(path=[(2250, 19), (2290, 21), (2336, 19)], w=11, h=12, kind="station"), dict(path=[(4120, -6), (4164, 5), (4214, -8), (4264, 6), (4308, -4)], w=17, h=17, kind="cheese")]
CABLES = [
    dict(id="driver", kind="driver", pts=[(962, -14, .6), (977, -14, 1.0), (1000, -13, 3.0), (1040, -11, 5.0), (1062, -10, 5.8)]),
    dict(id="hose", kind="steel", pts=[(716, 9, .6), (732, 9, .9), (776, 9, 1.6), (820, 8, 1.0)]),
    dict(id="pipe", kind="steel", pts=[(1896, 7, .6), (1908, 7, .8), (1936, 8, 1.4), (1968, 7, .8)]),
    dict(id="spare_rope", kind="steel", pts=[(2300, -8, .6), (2312, -8, .8), (2340, -7, 1.4), (2370, -6, .8)]),
    dict(id="tether", kind="steel", pts=[(2650, 2, .6), (2664, 2, .8), (2706, 0, 1.5), (2752, -3, .9)]),
    dict(id="light_bar", kind="steel", pts=[(3110, 2, .6), (3124, 2, .8), (3170, 3, 1.4), (3216, 2, .7)]),
    dict(id="stalk", kind="wood", pts=[(3448, 15, .6), (3460, 15, .8), (3490, 17, 1.4), (3520, 17, .8)]),
    dict(id="kerb", kind="steel", pts=[(3764, 2, .6), (3778, 2, .8), (3820, 3, 1.4), (3862, 4, .7)]),
    dict(id="mast", kind="steel", pts=later([(1612, 11, .6), (1628, 11, .8), (1664, 11, 1.3), (1702, 9, .6)])),
]
LOGS, TOWERS = [], []
GATES = [90, 215, 562, 906, 1430, 1800, 2196, 2566, 3010, 3390, 3690, 4066, 1430 + K, 1600 + K, 1740 + K]
CHECKPOINTS = [30, 150, 280, 410, 540, 640, 780, 905, 1030, 1150, 1290, 1430, 1560, 1690, 1800, 1930, 2060, 2196, 2320, 2440, 2566, 2700, 2850, 3010, 3140, 3270, 3390, 3520, 3690, 3820, 3950, 4066, 4200, 4320, 1430 + K, 1580 + K, 1720 + K]
BELLS = [(206, 0, 8), (300, -26, 3), (488, 0, 9), (760, -22, 3), (816, 24, 12), (1000, 14, 4), (1118, -8, 6), (1270, 16, 3), (1292, -26, 10), (1546, 34, 4), (1666, 34, 4), (1968, 24, 8), (2300, 21, 3), (2484, 0, 10), (2722, 19, 8), (2800, 3, 8), (3150, -33, 3), (3336, 0, 10), (3500, 18, 5), (3882, -30, 3), (4214, -8, 3), (4246, 26, 11), *later([(1488, 0, 10), (1700, 12, 5)])]
FORKS = [dict(name="The wreck", z=640, marks=[(720, -20, 22), (728, 2, 16), (720, 24, 16)]), dict(name="Mass driver", z=912, marks=[(944, -14, 6), (960, 12, 6)]), dict(name="Crystal hill", z=1140, marks=[(1190, 13, 14), (1184, -20, 9)]),
         dict(name="The digger", z=1810, marks=[(1856, 21, 9), (1856, -20, 9)]), dict(name="The lift", z=2200, marks=[(2246, 18, 10), (2246, -26, 10)]), dict(name="Floating rocks", z=2570, marks=[(2612, 20, 9), (2612, -18, 9)]), dict(name="The strip", z=3014, marks=[(3070, -26, 9), (3070, 0, 9), (3112, 24, 9)]),
         dict(name="The bob run", z=3694, marks=[(3734, -14, 9), (3754, 20, 9)]), dict(name="The cheese", z=4070, marks=[(4116, -28, 9), (4116, -5, 9), (4122, 24, 9)])]
WAYS = dict(
    ship=[(20, 0), (120, 0), (200, -3), (300, -20), (380, -20), (470, -16), (530, -13), (570, -6), (652, -14), (690, -20), (740, -22), (820, -21), (862, -17), (906, -9), (960, 4), (1040, 10), (1100, 0), (1150, -14), (1190, -20), (1240, -25), (1282, -26), (1320, -28), (1350, -27), (1385, -19), (1430, -10),
          (1488, -30), (1546, -2), (1606, -31), (1666, -2), (1724, -28), (1790, -8), (1850, -22), (1902, -20), (1950, -21), (2020, -19), (2090, -22), (2196, -9), (2244, -25), (2300, -31), (2360, -27), (2420, -14), (2472, -12), (2566, -8), (2640, -22), (2720, -26), (2800, -30), (2880, -26), (2950, -10), (3020, -9), (3070, -26), (3140, -34), (3220, -30), (3290, -13), (3324, -12), (3390, -9), (3440, -22), (3520, -24), (3600, -20), (3700, -5), (3738, -15), (3784, -27), (3834, -13), (3882, -30), (3932, -15), (3976, -23), (4030, -8), (4080, -10), (4124, -30), (4190, -36), (4270, -35), (4340, -22), (4396, -10),
          *later([(1430, -6), (1476, -3), (1580, 7), (1612, 11), (1664, 11), (1702, 9), (1735, 3), (1790, 0), (1920, 0)])],
    ridge=[(20, 0), (120, 0), (200, 4), (300, 22), (380, 23), (470, 16), (530, 14), (570, 9), (610, 19), (650, 24), (690, 24), (750, 25), (806, 24), (870, 15), (906, 8), (970, 11), (1040, 13), (1110, 11), (1158, 8), (1196, 13), (1250, 16), (1320, 13), (1368, 8), (1410, 4),
           (1488, 4), (1546, 32), (1606, 4), (1666, 32), (1724, 7), (1800, 12), (1850, 21), (1910, 24), (1960, 24), (2010, 22), (2090, 17), (2196, 9), (2240, 18), (2290, 21), (2340, 19), (2390, 12), (2472, 10), (2566, 13), (2602, 19), (2624, 20), (2650, 21), (2690, 21), (2720, 19), (2754, 14), (2762, 12), (2800, 3), (2842, -9), (2900, -10), (3010, 6), (3060, 14), (3110, 24), (3160, 25), (3214, 25), (3290, 14), (3324, 12), (3390, 11), (3440, 26), (3520, 30), (3600, 24), (3690, 10), (3752, 20), (3800, 22), (3846, 22), (3900, 22), (3960, 24), (4040, 9), (4080, 12), (4118, 24), (4180, 27), (4240, 26), (4310, 20), (4380, 8),
           *later([(1410, 4), (1476, 0), (1580, 2), (1640, 6), (1740, 4), (1920, 0)])],
    rings=[(20, 0), (120, 0), (200, 0), (300, 1), (380, 1), (470, 0), (560, 0), (650, 1), (716, 1), (776, 1), (850, 0), (906, -7), (962, -14), (1000, -13), (1066, -10), (1120, 2), (1158, 8), (1196, 13), (1250, 16), (1320, 13), (1368, 8), (1410, 4),
           (1488, -13), (1546, 14), (1606, -14), (1666, 14), (1724, -10), (1800, 0), (1840, 1), (1880, 7), (1940, 8), (1986, 7), (2040, -8), (2100, 12), (2150, -8), (2196, 0), (2240, 5), (2290, -8), (2344, -7), (2386, -5), (2432, 14), (2476, 0), (2524, -10), (2566, 2), (2650, 2), (2706, 0), (2752, -3), (2820, 2), (2900, 6), (3010, 0), (3110, 2), (3170, 3), (3216, 2), (3324, 0), (3390, 0), (3448, 15), (3500, 18), (3540, 17), (3592, -12), (3646, 18), (3690, 3), (3764, 2), (3820, 3), (3862, 4), (3940, 6), (4030, 4), (4080, 0), (4118, -6), (4164, 5), (4214, -8), (4264, 6), (4312, -4), (4356, 0),
           *later([(1410, 4), (1476, 3), (1580, -6), (1640, -15), (1690, -11), (1735, -1), (1790, 0), (1920, 0)])],
)
SECTIONS = [("Glass Hut", 20, 190), ("Three Craters", 190, 440), ("Breathing Crevasses", 440, 650), ("The Wreck", 650, 900), ("Mass Driver", 900, 1150), ("Crystal Hill", 1150, 1420), ("String of Craters", 1420, 1790), ("The Digger", 1790, 2190), ("Lift to the Planet", 2190, 2560), ("Floating Rocks", 2560, 3000),
            ("The Shadow", 3000, 3340), ("The Sunflowers", 3340, 3680), ("The Bob Run", 3680, 4060), ("The Cheese", 4060, 1420 + K), ("Edelweiss Base", 1420 + K, 1920 + K)]
QUIET = [(1430, 1770), (1840, 2010), (2230, 2400), (2430, 2660), (3000, 3480), (3690, 4040), (4080, 4420)]  # no small craters in the way here
BUILD = dict(folder="Moon", trim="Moon/Trim.png", chalets=False, dress="slopes/moon_drop_dress.py", back=-80.0, work="output/long_moon/build", pieces=50, trees=0, seed=77, inner=lambda z: False, bare=lambda z: .35, clear=1500, sunny=(1.20, 1.0, .78), shady=(.40, .52, .84),
             cliffs=lambda z, u: False, high=lambda z, u: False, depth=(.02, .05, .10))


def small_craters():
    """The old ones stay where they were (behind CUT: K further down), the new country gets its own."""
    out = []
    for seed, tries, z0, z1, calm, old in ((12, 900, 60, 1900, [(150, 290), (440, 640), (1420, 1610), (1750, 1950), (20, 90)], True), (13, 1500, CUT, CUT + K, QUIET, False)):
        g, part = np.random.default_rng(seed), []
        ways = [c for c in P.roads + P.DECKS if (c["z0"] < CUT) == old]
        for _ in range(tries):
            z, u = g.uniform(z0, z1), g.uniform(-150, 150)
            r = 3.2 * g.uniform(.12, 1) ** -.75
            w = 46 if old else 60 + r  # the snow one can ride on reaches further out here: no deep hole in it
            if r > 16 or (abs(u) < w and (r > 9 or any(a < z < b for a, b in calm) or any(c["z0"] - 16 < z < c["z1"] + 10 and abs(u - float(c["u"](z))) < c["w"] + r + 5 for c in ways))):
                continue
            big = [(q[0] - K, *q[1:]) if q[0] > CUT + K else q for q in CRATERS if q[0] < CUT or q[0] > CUT + K] if old else CRATERS
            if any((z - q[0]) ** 2 + (u - q[1]) ** 2 < (r + q[2] * .7) ** 2 for q in big + part):
                continue
            k = .10 if abs(u) < w else .24
            part.append((z, u, r, r * k, r * k * .32))
        out += [(z + K if old and z > CUT else z, *q) for z, *q in part]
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
        for z0, z1, a0, a1, high, wide in HEAPS:  # what the digger threw up: steep cones in a row, one beside the other
            if z1 < lo or z0 > hi:
                continue
            y += high * np.clip(1.12 - np.hypot(z - (z0 + z1) / 2, (u - (a0 + a1) / 2)) / wide, 0, 1) ** 1.25 * (1 + .10 * noise(x, z, 5, 31))
        for d in self.DECKS:  # snow drifted up against the way onto a deck: whoever drifts in from the side rides up instead of into its flank
            if d["id"] not in DRIFTS:
                continue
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
