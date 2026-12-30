"""Runaway Express: the railway owns this mountain. Riders fly over trains that cross in their cuttings, slide over wagon roofs, and race an express side by side over a gorge, each on a bridge of their own.
Then the High Line (a gallery with a train in it, one train met three times, a timber trestle) and the Works (a rotary plough and the corridor it cut, the roundhouse, the incline), and last the old finale, MORE metres further down than it once was."""
import numpy as np
from slopelib import Slope, ready, smooth

ID, NAME = "runaway_express", "Runaway Express"
CUT, MORE = 1370.0, 3200.0  # all that lay below z 1370 moved down by this much; the new country lies between
Z1, FINISH = 1910.0 + MORE, 1790.0 + MORE
LOOK = dict(sky="golden evening, steam and signal lamps")
low = lambda rows: [(r[0] + MORE, *r[1:]) for r in rows]
CENTRE = [(20, 0), (140, 0), (206, 0), (262, 3), (340, 18), (420, 31), (490, 33), (560, 27), (640, 17), (720, 6), (800, -4), (860, -9), (940, -10), (1040, -10), (1090, -18), (1180, -50), (1280, -56), (1370, -34),
          (1450, -18), (1560, -8), (1700, -2), (1800, 8), (1900, 22), (1960, 26), (2130, 26), (2230, 20), (2330, 14), (2440, 8), (2540, -6), (2640, -14), (2760, -10), (2880, 4), (3000, 14), (3120, 14), (3250, 4), (3400, -8), (3540, -10), (3680, 0), (3800, 8), (3920, 4), (4040, -10),
          (4120, -18), (4440, -40), (4530, -38)] + low([(1370, -34), (1450, -16), (1540, -6), (1640, 6), (1720, 10), (1910, 10)])
GRADE = [(20, 0), (34, .12), (54, .52), (150, .52), (182, .36), (210, .36), (224, .52), (318, .50), (366, .26), (540, .27), (564, .33), (598, .31), (614, .56), (640, .58), (682, .62), (736, .56), (770, .38), (848, .27), (868, .26), (1060, .28), (1350, .31),
         (1420, .36), (1540, .33), (1700, .31), (1790, .36), (1850, .46), (1960, .42), (2060, .36), (2180, .34), (2290, .38), (2350, .47), (2430, .44), (2500, .34), (2580, .32), (2700, .36), (2850, .42), (2930, .42), (3026, .43), (3062, .34),
         (3080, .62), (3130, .67), (3164, .66), (3190, .48), (3224, .38), (3440, .40), (3520, .34), (3600, .25), (3760, .22), (3830, .28), (3870, .42), (3940, .42), (4020, .30), (4085, .32), (4120, .50), (4430, .49), (4490, .24), (4550, .20)] + low([(1400, .37), (1452, .37), (1468, .60), (1560, .60), (1632, .53), (1700, .26), (1745, .10), (1910, .02)])
FLOOR = [(20, 20), (60, 36), (150, 46), (300, 46), (350, 42), (540, 42), (600, 46), (760, 46), (850, 52), (1040, 52), (1100, 42), (1350, 40), (1450, 50), (1790, 50), (1880, 48), (2400, 46), (2520, 48), (2900, 46), (3080, 44), (3500, 44), (3620, 52), (3840, 52), (3960, 46), (4100, 44), (4460, 44), (4550, 42)] + low([(1440, 46), (1590, 50), (1910, 60)])
WALLS = [(20, -8, -8), (70, 12, 12), (150, 28, 28), (300, 34, 30), (560, 32, 32), (850, 40, 40), (1050, 40, 40), (1210, 34, 34), (1370, 30, 32), (1480, 18, 46), (1760, 18, 46), (1900, 30, 34), (2200, 36, 36), (2430, 32, 30), (2540, 36, 18), (2860, 30, 18), (3000, 26, 28), (3300, 22, 22), (3560, 26, 28), (3720, 30, 32), (4000, 36, 36),
         (4250, 38, 38)] + low([(1450, 28, 28), (1610, 16, 16), (1910, 8, 8)])
RIDGES = [dict(z=1222, h=8, half=58)]
LAST = 1450.0 + MORE
STEPS = [
    dict(z=206, a=-46, b=46, d=1.0, run=42, kick=3.7, L=17, land=96, cut=4.2, rough=.2, throw=True),
    dict(z=596, a=-46, b=46, d=1.0, run=44, kick=2.5, L=17, land=120, cut=4.0, rough=.2, throw=True),
    dict(z=3062.15, a=-46, b=46, d=1.0, run=42, kick=3.4, L=17, land=108, cut=4.2, rough=.04, throw=True),  # its edge lies on the grid of heights, or slow riders dip over it; through the bow of powder
    dict(z=1946, a=-22, b=22, d=.5, run=30, kick=1.1, L=13, land=62, cut=1.3, rough=.2, soft=4),  # under the high viaduct
    dict(z=2166, a=10, b=42, d=.5, run=28, kick=1.0, L=13, land=60, cut=1.2, rough=.2, soft=4),
    dict(z=2206, a=-44, b=-20, d=.4, run=28, kick=.9, L=13, land=56, cut=1.2, rough=.2, soft=4),
    dict(z=4236, a=-40, b=-9, d=.5, run=30, kick=1.0, L=13, land=60, cut=1.2, rough=.2, soft=4),
    dict(z=4320, a=9, b=40, d=.5, run=30, kick=1.0, L=13, land=60, cut=1.2, rough=.2, soft=4),
    dict(z=LAST, a=-46, b=46, d=1.2, run=46, kick=2.4, L=17, land=134, cut=4.8, rough=.2, throw=True),
]
# the cuttings the trains run in, square at both ends where their tunnels begin, and the gorge both bridges stand in
CRACKS = [
    dict(lip=206, w=13, a=-53, b=53, depth=30, rag=.15, taper=1.5),
    dict(lip=596, w=12.5, a=-53, b=53, depth=30, rag=.15, taper=1.5),
    dict(path=[(864, -2), (906, -1.5), (944, -2.5), (992, -3), (1034, -2)], half=25.5, depth=70, taper=3),
    dict(lip=LAST, w=15, a=-54, b=54, depth=30, rag=.15, taper=1.5),
]
# the avalanche gallery: riders inside at GALLERY u, a row of pillars, the express, the mountain; its roof is a deck
GA0, GA1, GU, GP, GT, GW = 1482.0, 1748.0, 15.0, 23.8, 28.2, 32.6  # from, to, the riders' middle, pillars, track, back wall
ROADS = [
    dict(id="mouth", path=[(736, -9, None), (820, -9.5, None), (886, -9.5, None)], w=9.6, edge=9, inn=60, out=4, berm=.6, bowl=1.6, rough=.1),
    dict(id="funnel", path=[(800, -9.5, None), (886, -9.5, None)], w=9.6, edge=9, inn=50, out=4, berm=2.4, bowl=2.2, rough=.1),  # its banks begin where nobody crosses at speed any more
    dict(id="west", path=[(850, -40, None), (900, -41, None), (960, -40.5, None), (1034, -36, None)], w=10, edge=5, berm=2.0, bowl=1.6, rough=.1),
    dict(id="east", path=[(850, 38, None), (900, 38, None), (960, 37, None), (1034, 32, None)], w=10, edge=5, berm=2.0, bowl=1.6, rough=.1),
    dict(id="shed_up", path=[(836, 10, 0), (850, 10, 5.5), (862, 10, 8.2), (870, 10, 8.4)], w=5.2, edge=4.2, inn=14, out=.6, bowl=-.5, rough=.3),  # snowed-over rock the express comes out of
    dict(id="shed_down", path=[(1028, 10, 8.6), (1036, 10, 8.4), (1048, 10, 5.0), (1064, 10, 0)], w=5.2, edge=4.2, inn=.6, out=14, bowl=-.5, rough=.3),
    dict(id="tunnel", path=[(1090, 9, None), (1140, 22, -4), (1186, 24, -9), (1242, 20, -9.5), (1300, 10, -6), (1354, 4, None)], w=8.5, edge=6, berm=.5, bowl=1.5),
    # the galleries
    dict(id="roof", path=[(1396, 30, 0), (1436, 36, 3.2), (1482, 38, 7.8), (1530, 38, 8.6), (1700, 38, 8.6), (1750, 37, 7.8), (1800, 32, 3.0), (1842, 26, 0)], w=14, edge=6, fall=9, inn=40, out=44, bowl=.6, rough=.12),
    dict(id="inside", path=[(1410, 8, 0), (1450, 13, -.6), (1482, GU, -1.0), (1748, GU, -1.0), (1786, 12, -.4), (1820, 8, 0)], w=9.8, edge=1.6, fall=1.0, inn=40, out=40, bowl=.7, rough=.08),
    # the corkscrew's old roadbed, and the bank the trestle leaves from
    dict(id="bed", path=[(1880, -24, 0), (1930, -34, 1.6), (1960, -35.4, 2.2), (2040, -35, 4.6), (2100, -32, 5.0), (2170, -30, 3.6), (2240, -26, 1.0), (2280, -22, 0)], w=7.6, edge=7, inn=40, out=40, berm=.8, bowl=1.2, rough=.12),
    dict(id="bank", path=[(2446, -16, 0), (2490, -25, 3.6), (2530, -29, 6.8), (2556, -29, 7.4), (2600, -34, 4.0)], w=9.5, edge=8, inn=30, out=36, bowl=.8, rough=.1),
    # the corridor the plough has cut
    dict(id="corridor", path=[(3172, 0, 0), (3214, -3, -5.5), (3250, -7, -7.6), (3306, 7, -8.2), (3366, -8, -8.2), (3426, 6, -7.6), (3470, 2, -5.0), (3518, 0, 0)], w=8.2, edge=2.0, inn=34, out=34, bowl=1.3, rough=.06),
    # round the turntable, and up to the shed's roof
    dict(id="round", path=[(3596, 12, None), (3640, 30, None), (3692, 38, None), (3744, 37, None), (3796, 30, None), (3850, 20, None)], w=10, edge=8, fall=9, inn=36, out=36, berm=3.0, bowl=2.6, rough=.08),
    dict(id="shed", path=[(3650, -20, 0), (3700, -30, 3.8), (3752, -33, 7.6), (3786, -33, 8.4), (3796, -33, 8.4)], w=12, edge=5, inn=40, out=1.0, bowl=.4, rough=.1),
]
GULLIES = [
    dict(id="signal", path=[(40, 0), (100, -4), (140, 3), (172, 0)], w=15, depth=3.0, flat=2.4),
    dict(id="drift", path=[(660, 12), (700, 15), (760, 28), (818, 36)], w=11, depth=3.4, flat=2.2),
    dict(id="powder", path=[(1450, -20), (1530, -28), (1620, -16), (1710, -30), (1800, -18)], w=13, depth=2.6, flat=2.2),
    dict(id="snake", path=[(1984, 2), (2036, 14), (2092, 15), (2150, 0), (2206, -14), (2256, -10), (2304, 0)], w=18, depth=4.4, flat=2.0),
    dict(id="nave", path=[(2560, -19), (2600, -20), (2650, -15), (2716, -10.4), (2760, -9.6), (2850, -8), (2920, -4)], w=10, depth=3.4, flat=3.0),
    dict(id="side", path=[(2500, 22), (2570, 30), (2660, 22), (2750, 33), (2850, 22), (2930, 16)], w=13, depth=3.0, flat=2.2),
    dict(id="run_out", path=[(1546 + MORE, 0), (1600 + MORE, 2), (1690 + MORE, 0)], w=34, depth=3.6, flat=2.0),
]
BUMPS = [dict(a=498, b=550, ua=-14, ub=14, along=17.0, across=0, h=.35), dict(a=894, b=1010, ua=-47, ub=-30, along=26.0, across=0, h=.55), dict(a=1112, b=1172, ua=-9, ub=7, along=20.0, across=0, h=.5),
         dict(a=2700, b=2830, ua=14, ub=40, along=34.0, across=0, h=.5),
         dict(a=3210, b=3430, ua=-40, ub=-20, along=36.0, across=0, h=.55), dict(a=3230, b=3420, ua=20, ub=40, along=40.0, across=0, h=.6), dict(a=4130, b=4200, ua=12, ub=36, along=30.0, across=0, h=.4)]
SPINES = [dict(path=[(730, -25), (790, -26), (836, -27)], w=7.0, h=2.6), dict(path=[(730, 14), (790, 18), (836, 21)], w=7.0, h=1.6),
          dict(path=[(1500, -4), (1600, 2), (1690, -4), (1760, -2)], w=6.0, h=1.6), dict(path=[(2560, 10), (2700, 8), (2820, 8)], w=6.0, h=1.8)]
ICE = [("tunnel", 1160, 1296, .5), ("corridor", 3260, 3440, .6)]
ICE_BOX = [(884, 1000, 37, 5.5)]
WAGON = lambda k, z, u, L, w=8.0, up=5.2, bend=0: dict(id=k, kind="wagon", path=[(z, u, .1), (z + 9, u, .8), (z + L, u + bend, up)], w=w, bank=2.0)


DECKS = [WAGON("wagon_a", 356, -21, 44), WAGON("wagon_b", 442, -21, 46), WAGON("wagon_c", 430, 21, 48),
         dict(id="viaduct", kind="viaduct", path=[(842, -9.5, .1), (864, -9.5, .5), (904, -9.5, 1.0), (944, -9.5, 1.3), (990, -9.5, 1.0), (1026, -9.5, .5), (1042, -9.5, .1)], w=9.6, bank=0.9),
         WAGON("wagon_d", 1150, -21, 46), WAGON("wagon_e", 1244, -21, 46, up=5.6),
         dict(id="gallery", kind="gallery", path=[(GA0, 20.4, 8.8), (1530, 20.4, 9.35), (1700, 20.4, 9.35), (GA1, 20.4, 8.9)], w=12.6, bank=0.5, under=["ledge"]),
         dict(id="trestle_a", kind="trestle", path=[(2534, -29, .1), (2550, -28.6, .5), (2575, -26, 7.4), (2600, -23.4, 12.6), (2625, -20.0, 13.4), (2650, -16.8, 11.8), (2675, -14.2, 13.0), (2700, -12.8, 14.2), (2716, -12.0, 14.9)], w=8.4, bank=1.5, under=["ledge"]),
         dict(id="trestle_b", kind="trestle", path=[(2730, -11.4, 6.3), (2756, -10.6, 7.6), (2780, -9.8, 9.6), (2804, -9.2, 8.4), (2830, -9, 8.0), (2852, -9, 8.2)], w=8.8, bank=1.5, under=["ledge"]),
         dict(id="shed_roof", kind="shed", path=[(3789, -29, .12), (3798, -28.5, 8.7), (3812, -28, 9.0), (3828, -27.5, 9.4)], w=16.0, bank=0.0, under=["ledge"])]
CEILINGS = [dict(path=[(1146, 22), (1200, 23), (1298, 10)], w=9, h=9, kind="tunnel"), dict(path=[(GA0, GU), (1600, GU), (GA1, GU)], w=8.6, h=8.6, kind="gallery"), dict(path=[(3792, 0), (3828, 0)], w=9, h=8, kind="shed"), *[dict(path=[(2325, u), (2335, u)], w=7.4, h=8.4, kind="arch") for u in (-18, 0, 18)]]  # the low arches
CABLES = [
    dict(id="siding", kind="steel", pts=[(372, 2, .6), (388, 2, .9), (430, 3, 1.6), (486, 3, 1.2)]),
    dict(id="signal", kind="steel", pts=[(506, -4, .6), (518, -4, .9), (540, -4, .9)]),
    dict(id="parapet_l", kind="steel", pts=[(868, -40.5, .6), (884, -41, .9), (944, -40.5, 1.7), (1000, -38, 1.2)]),
    dict(id="parapet_r", kind="steel", pts=[(860, 38, .6), (876, 38, .9), (936, 37, 1.7), (996, 34, 1.2)]),
    dict(id="drift_rail", kind="steel", pts=[(1556, -6, .6), (1572, -6, .9), (1630, -5, 1.5), (1690, -7, 1.1)]),
    dict(id="loop", kind="steel", pts=[(2030, 36, .6), (2046, 36.5, .9), (2100, 35, 1.5), (2150, 30, 1.1)]),
    dict(id="sleepers", kind="steel", pts=[(2596, 25, .6), (2612, 24, .9), (2660, 23, 1.4), (2706, 27, 1.1)]),
    dict(id="rope_a", kind="steel", pts=[(4136, 9, .6), (4152, 9, .9), (4200, 9, 1.4), (4270, 9, 1.1)]),
    dict(id="rope_b", kind="steel", pts=[(4300, -9, .6), (4316, -9, .9), (4360, -9, 1.4), (4420, -9, 1.1)]),
    dict(id="platform", kind="steel", pts=low([(1650, 14, .6), (1666, 14, .9), (1706, 13, 1.5), (1744, 11, 1.2)])),
]
LOGS, TOWERS = [], []
GATES = [90, 276, 676, 1080, 1392, 1856, 2446, 3006, 3560, 4076, 4550, 1410 + MORE, 1560 + MORE, 1730 + MORE]
CHECKPOINTS = [30, 150, 276, 400, 520, 640, 785, 940, 1080, 1190, 1310, 1430, 1560, 1690, 1820, 1940, 2060, 2190, 2310, 2440, 2560, 2690, 2830, 2960, 3080, 3210, 3340, 3470, 3600, 3730, 3860, 3990, 4110, 4240, 4370, 4500, 1430 + MORE, 1540 + MORE, 1660 + MORE, 1750 + MORE]
BELLS = [(218, 0, 9), (400, -21, 9), (488, -21, 9), (478, 21, 9), (612, 0, 10), (944, -9.5, 4), (1220, 23, 3), (1294, -21, 10),
         (1600, GU, 3), (1764, 38, 13), (2120, 9, 0), (2330, 18, 3), (2723, -10.3, 13), (2690, -11, 1), (3076, 0, 12), (3336, 0, -4), (3700, 38, 4), (3838, -26, 13), (4250, -24, 7), (LAST + 18, 0, 13)]
FORKS = [dict(name="Goods yard", z=328, marks=[(350, -21, 8), (364, 2, 4), (420, 21, 8)]), dict(name="Two bridges", z=743, marks=[(770, -9, 9), (752, -30, 7), (752, 26, 7)]), dict(name="Tunnel or wagons", z=1092, marks=[(1144, -21, 8), (1128, 20, 10)]),
         dict(name="The gallery", z=1412, marks=[(1482, GU, 9), (1462, 38, 9), (1470, -22, 7)]), dict(name="The corkscrew", z=1884, marks=[(1930, -34, 7), (1990, 2, 9), (2030, 35, 8)]), dict(name="The trestle", z=2456, marks=[(2520, -29, 9), (2600, -20, 9), (2530, 26, 7)]),
         dict(name="The furrow", z=3203, marks=[(3206, 0, 15), (3214, -30, 13), (3214, 30, 13)]), dict(name="The roundhouse", z=3600, marks=[(3700, -30, 10), (3792, 0, 9), (3660, 34, 8)]), dict(name="The incline", z=4080, marks=[(4130, -20, 8), (4130, 20, 8)])]
WAYS = dict(
    bridge=[(20, 0), (120, 0), (230, -4), (276, -10.4), (318, -17.6), (340, -19.4), (360, -20), (400, -20.6), (440, -20.8), (488, -20.4), (540, -12), (590, -8), (690, -8), (836, -9.5), (944, -9.5), (1042, -9.5), (1078, -7), (1096, -10), (1142, -23), (1196, -21.5), (1242, -21), (1300, -21), (1350, -14), (1400, -12), (1450, -20), (1530, -28), (1620, -16), (1710, -30), (1800, -18), (1856, -14),
            (1900, -26), (1940, -34.6), (1970, -35.4), (2040, -35), (2100, -32), (2170, -30), (2240, -25), (2300, -18), (2350, -18), (2446, -13), (2490, -24), (2534, -29), (2550, -28.6), (2575, -26), (2600, -22.4), (2625, -18.4), (2650, -15), (2675, -12.6), (2700, -11), (2716, -10.4), (2756, -9.6), (2852, -9), (3006, -9), (3062, -10), (3140, -14), (3210, -29), (3300, -31), (3430, -29), (3508, -16), (3560, -11),
            (3610, -13), (3670, -25), (3740, -32), (3786, -31), (3828, -27), (3880, -22), (3990, -14), (4076, -10), (4130, -20), (4300, -25), (4440, -18), (4550, -10)] + low([(1450, -4), (1570, 0), (1730, 0), (1910, 0)]),
    ledge=[(20, 0), (120, 0), (230, 0), (300, 0), (372, 2), (430, 3), (486, 3), (520, -4), (556, -4), (596, -5), (690, -9), (760, -33), (850, -40.5), (944, -40.5), (1010, -37), (1044, -20), (1078, -6), (1140, -2), (1230, -4), (1310, -4), (1370, 0), (1410, 6), (1450, 13), (1486, GU), (1748, GU), (1790, 11), (1856, 2), (1984, 2), (2036, 14), (2092, 15), (2150, 0), (2206, -14), (2256, -10), (2300, -1), (2350, 0), (2446, 0), (2530, -8), (2600, -20), (2650, -15), (2716, -10.4), (2760, -9.6), (2850, -8), (2920, -4), (3006, 0),
           (3172, 0), (3214, -3), (3250, -7), (3306, 7), (3366, -8), (3426, 6), (3470, 2), (3518, 0), (3560, 0), (3650, -5), (3720, -6), (3790, 0), (3830, 0), (3950, 2), (4076, 6), (4136, 9), (4270, 9), (4310, -8), (4420, -9), (4500, -4), (4550, 0)] + low([(1370, 0), (1450, 0), (1570, 0), (1730, 0), (1910, 0)]),
    tunnel=[(20, 0), (120, 0), (190, 3), (230, 6), (276, 10.5), (300, 14), (380, 21), (430, 21), (478, 21), (540, 14), (590, 7), (690, 9), (760, 28), (850, 39), (936, 37), (1000, 34), (1042, 24), (1080, 8), (1096, 10), (1140, 22), (1186, 24), (1242, 20), (1300, 10), (1354, 4), (1392, 9), (1436, 30), (1482, 36), (1530, 37), (1700, 37), (1750, 36), (1800, 25), (1856, 8), (1950, 24), (2000, 35), (2046, 36.5), (2100, 35), (2150, 30), (2230, 22), (2300, 18), (2350, 18), (2446, 8), (2500, 22), (2570, 28), (2596, 25),
            (2706, 27), (2750, 33), (2850, 22), (2930, 15), (3006, 11), (3062, 11), (3140, 14), (3210, 28), (3300, 31), (3430, 29), (3508, 16), (3560, 11), (3600, 13), (3640, 30), (3692, 38), (3744, 37), (3796, 30), (3850, 20), (3950, 14), (4076, 12), (4130, 21), (4300, 25), (4440, 18), (4550, 9)] + low([(1450, 4), (1570, 6), (1666, 14), (1744, 11), (1910, 4)]),
)
SECTIONS = [("Signal Hill", 20, 300), ("Goods Yard", 300, 610), ("The Two Bridges", 610, 1080), ("Tunnel and Wagons", 1080, 1370), ("The Snow Gallery", 1370, 1840), ("The Corkscrew", 1840, 2440), ("The Great Trestle", 2440, 3000), ("The Furrow", 3000, 3550), ("The Roundhouse", 3550, 4070), ("The Incline", 4070, 4570), ("The Last Express", 1370 + MORE, 1610 + MORE), ("Summit Station", 1610 + MORE, 1910 + MORE)]
BUILD = dict(folder="Rails", trim="Rails/Trim.png", chalets=False, dress="slopes/runaway_express_dress.py", back=-80.0, work="output/long_rails/build", pieces=51, trees=1150, seed=71, inner=lambda z: False, bare=lambda z: .4, clear=1560 + MORE, sunny=(1.20, 1.0, .78), shady=(.40, .52, .84),
             cliffs=lambda z, u: True, depth=(.10, .12, .17))


class Rails(Slope):
    def cracks(self):
        """Whoever has dropped 5 m into a cutting is put down past it at once, not after seconds of sliding along its floor. The gorge keeps its seven metres."""
        return [[[z, x, h, round(e + 2.0, 1)] for z, x, h, e in c] if len(c) == 4 else c for c in super().cracks()]

    def rim(self, x, z):
        """The banked walls of the way round the turntable begin as a long low drift: with full height at once their end stood in the snow like a cone."""
        y = super().rim(x, z)
        x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
        r = next((q for q in getattr(self, "roads", []) if q["id"] == "round"), None)
        if not r or not z.size or z.max() < 3590 or z.min() > 3716:
            return y
        d = np.abs(x - self.centre(z) - r["u"](z))
        k = (1 - smooth(r["w"], r["w"] + r["edge"], d)) * smooth(r["z0"], r["z0"] + r["inn"], z) * (z < 3716)
        full, q = smooth(3604, 3712, z), d / r["w"]
        return y - k * (r["bowl"] * np.maximum(np.minimum(q, 1.3) ** 2 - .35, 0) * (1 - full) + r["berm"] * np.exp(-((q - 1.12) / .16) ** 2) * (1 - full ** 1.5))

    def deck_bank(self, d, q, z):
        """The drifts along both edges run out before a deck ends."""
        h = super().deck_bank(d, q, z) * np.clip((d["z1"] - z) / 7, 0, 1) ** .7
        return np.where(np.asarray(q) > 0, h * .25, h) if d["id"] == "viaduct" else h  # low towards the express: riders look down into the gorge and at its roofs


S = Rails(globals())
ready(globals(), (-6000.0, 0.0, 0.0))
