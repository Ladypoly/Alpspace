"""Ember Bowl, the long one: night on a snowy volcano. Chapter 1 is the first crater and the Forge, chapter 2 the second mouth and the twin tubes, chapter 3 the ice that burns; then the geysers and the hot springs, 2,400 m further down than they used to be."""
import numpy as np
from slopelib import Slope, mask, noise, smooth

ID, NAME = "ember_bowl", "Ember Bowl"
K, CUT = 2400.0, 1640.0  # so much new country lies after this place
Z1, FINISH = 2320.0 + K, 2200.0 + K
LOOK = dict(sky="night, lava glow")


def later(rows, at=0):
    """The old numbers of the finale, moved down."""
    return [(q[0] + K, *q[1:]) for q in rows if q[0] > CUT + at]


def moved(d, *keys):
    return {**d, **{k: d[k] + K for k in keys if k in d}}


C0 = [(20, 0), (420, 0), (520, 10), (640, 54), (760, 84), (880, 66), (1000, 10), (1120, -52), (1240, -84), (1360, -64), (1480, -8), (1600, 40)]
C1 = [(1720, 58), (1840, 40), (1960, 4), (2080, -44), (2200, -66), (2320, -60)]
CENTRE = C0 + [(1720, 48), (1840, 12), (1960, -34), (2080, -62), (2200, -44), (2320, 4), (2440, 56), (2560, 76), (2680, 46), (2800, -10), (2920, -60), (3040, -78), (3160, -46), (3280, 10), (3400, 56), (3510, 76), (3620, 66),
               (3740, 28), (3860, -20), (3960, -14), (4040, 24)] + later(C1)
G0 = [(20, 0), (34, 0.1), (48, 0.5), (62, 0.74), (116, 0.66), (150, 0.24), (190, 0.13), (330, 0.11), (400, 0.2), (470, 0.34), (540, 0.26), (656, 0.255), (670, 0.5), (704, 0.5), (726, 0.44), (740, .497), (790, .494), (832, 0.4), (892, 0.22),
      (1240, 0.23), (1290, 0.25), (1330, 0.2), (1580, 0.22), (1624, 0.237)]
G1 = [(1638, 0.58), (1690, 0.58), (1712, 0.33), (1726, 0.33), (1760, 0.4), (1827, 0.4), (1887, 0.633), (1950, 0.3), (2000, 0.19), (2120, 0.16), (2220, 0.06), (2320, 0.02)]
GRADE = G0 + [(1670, .25), (1710, .20), (1790, .20), (1860, .24), (1940, .34), (2040, .36), (2080, .34), (2120, .28), (2210, .26), (2250, .30), (2330, .24), (2390, .28), (2470, .28), (2508, .49), (2566, .447), (2588, .41), (2660, .438), (2710, .36), (2760, .24),
              (2820, .22), (3000, .23), (3150, .22), (3190, .30), (3230, .46), (3330, .44), (3420, .32), (3500, .44), (3600, .40), (3680, .34), (3750, .27), (3860, .30), (3960, .27), (4018, .237)] + [(z + K, g) for z, g in G1]
F0 = [(20, 20), (60, 40), (110, 74), (180, 88), (340, 86), (420, 60), (500, 46), (560, 50), (800, 50), (870, 34), (1240, 34), (1320, 52), (1600, 52)]
FLOOR = F0 + [(1680, 48), (1740, 56), (1860, 60), (2000, 58), (2090, 50), (2200, 66), (2300, 48), (2400, 66), (2510, 54), (2570, 72), (2700, 74), (2900, 72), (3060, 72), (3180, 54), (3260, 52), (3660, 52), (3760, 36), (3820, 30), (3950, 30), (4012, 50)] \
    + [(1700 + K, 38), (1800 + K, 40), (1900 + K, 50), (2320 + K, 60)]
WALLS = [(20, -10, -10), (60, 8, 8), (110, 34, 34), (330, 40, 40), (470, 26, 26), (640, 18, 16), (900, 20, 22), (1240, 22, 20), (1350, 14, 14), (1640, 16, 16), (1740, 10, 15), (1900, 9, 17), (2060, 14, 16), (2200, 20, 20), (2460, 20, 20), (2580, 11, 12), (2760, 12, 12),
         (3100, 14, 13), (3240, 18, 16), (3660, 18, 18), (3780, 30, 30), (3960, 28, 28), (4036, 16, 16), (1760 + K, 20, 20), (1900 + K, 14, 14), (2320 + K, 8, 8)]
RIDGES = [dict(z=432, h=20, half=54)]
STEPS = [
    dict(z=730, a=-49, b=49, d=2.55, run=44, kick=4.44, L=16, land=114, cut=4.38, rough=0.0, throw=True),
    dict(z=1716 + K, a=-37, b=37, d=1.06, run=44, kick=4.87, L=17, land=94, cut=4.91, rough=0.0, throw=True),
    dict(z=2010 + K, a=-48, b=48, d=1.4, run=36, kick=.5, L=10, land=102),
    dict(z=250, a=-22, b=22, d=1.4, run=30, kick=1.0, L=11, land=85),
    dict(z=404, a=-10, b=10, d=2.0, run=30, kick=1.0, L=11, land=153, road="tooth", soft=3),
    dict(z=596, a=-48, b=-14, d=3.4, run=44, kick=.7, L=10, land=102),
    dict(z=606, a=-8, b=27, d=3.6, run=44, kick=.5, L=10, land=86, skew=.2),
    dict(z=1030, a=-8, b=8, d=3.6, run=44, kick=.7, L=10, land=119, road="west_wall", soft=3),
    dict(z=1112, a=-8, b=8, d=2.4, run=40, kick=.7, L=10, land=112, road="ember_run", soft=3),
    dict(z=1130, a=-12, b=12, d=2.6, run=40, kick=.6, L=10, land=110),
    dict(z=1452, a=-8, b=8, d=2.4, run=40, kick=.7, L=10, land=95, road="fumarole", soft=3),
    dict(z=1476, a=-9, b=9, d=2.0, run=36, kick=.6, L=10, land=90, road="ash_half", soft=3),
    dict(z=1556, a=4, b=34, d=2.0, run=36, kick=.6, L=10, land=90),
    # the second mouth
    dict(z=1824, a=-60, b=-24, d=2.2, run=40, kick=.8, L=10, land=95),
    dict(z=1900, a=-7, b=7, d=1.8, run=36, kick=.7, L=10, land=90, road="lip", soft=3),
    dict(z=1968, a=-8, b=8, d=2.0, run=36, kick=.7, L=10, land=90, road="cauldron", soft=3),
    dict(z=2230, a=-9, b=9, d=1.2, run=34, kick=.8, L=11, land=80, road="roof", soft=3),
    dict(z=2408, a=-8, b=8, d=1.6, run=36, kick=.6, L=10, land=80, road="crevice", soft=3),
    dict(z=2580, a=-52, b=52, d=1.07, run=44, kick=5.21, L=16, land=82, cut=4.62, rough=0.0, throw=True),
    # the terraces: low steps, one after another
    *(dict(z=z, a=a, b=b, d=1.8, run=30, kick=.5, L=9, land=52) for z, a, b in ((2850, -22, 24), (2922, -26, 20), (2994, -20, 26), (3066, -25, 22))),
    dict(z=2960, a=-9, b=9, d=2.0, run=36, kick=.6, L=10, land=84, road="blue_lane", soft=3),
    dict(z=3030, a=-8, b=8, d=1.8, run=36, kick=.6, L=10, land=84, road="warm_gully", soft=3),
    dict(z=3352, a=-52, b=-30, d=2.2, run=38, kick=.7, L=10, land=95, soft=4),
    dict(z=3570, a=30, b=52, d=2.2, run=38, kick=.7, L=10, land=95, soft=4),
    dict(z=3340, a=-9, b=9, d=1.5, run=34, kick=.5, L=10, land=80, road="lavafall", soft=3),
    dict(z=3586, a=-9, b=9, d=1.5, run=34, kick=.5, L=10, land=80, road="lavafall", soft=3),
    dict(z=3906, a=-7, b=7, d=1.6, run=36, kick=.6, L=10, land=80, road="fire_ditch", soft=3),
    dict(z=3872, a=-7, b=7, d=1.8, run=36, kick=.6, L=10, land=84, road="ice_bank", soft=3),
]
ISLANDS = [dict(id="lava", a=900, b=1236, u=0, half=17, h=5.2, ramp=110, top=.6), dict(id="cinder_a", a=2632, b=2716, u=-44, half=10, h=2.6, ramp=44, top=.3), dict(id="cinder_b", a=2662, b=2746, u=42, half=11, h=2.8, ramp=44, top=.3)]
ROADS = [
    dict(id="vent_slot", path=[(330, -40, None), (380, -62, -1.5), (430, -74, -4), (480, -66, -4), (540, -36, None)], w=9, edge=8, fall=17, berm=1.0, bowl=1.6),
    dict(id="tooth", path=[(300, 0, None), (350, 0, 2.6), (404, 0, 6.4), (412, 0, 6.0), (460, 2, 4.0), (520, 4, None)], w=13, edge=14, bowl=.8),
    dict(id="lava_tube", path=[(320, 40, None), (372, 62, -4.0), (430, 82, -9.0), (520, 84, -11.0), (560, 74, -8.0), (584, 63, -4.8), (608, 51, -1.8), (640, 34, None)], w=8.5, edge=16, fall=26, berm=.6, bowl=1.8),
    dict(id="west_wall", path=[(862, -14, None), (904, -38, 1), (970, -56, 3), (1030, -61, 4.5), (1100, -52, 3), (1170, -36, 1.5), (1256, -10, None)], w=11, fall=16, berm=.4, bowl=1.0),
    dict(id="ember_run", path=[(862, 14, None), (904, 38, -1.5), (970, 56, -4), (1060, 66, -5.5), (1140, 55, -5), (1200, 34, -2.5), (1256, 12, None)], w=9.5, fall=16, berm=1.2, bowl=2.0),
    dict(id="fumarole", path=[(1304, 18, None), (1360, 42, -3), (1430, 54, -4), (1500, 54, -3.5), (1560, 41, -2), (1630, 18, None)], w=10, fall=18, berm=.8, bowl=1.2),
    # the second crater: along its lip, or down into it and out by the breach
    dict(id="lip", path=[(1700, 0, None), (1760, 0, 2.5), (1830, -2, 5.0), (1900, 0, 5.5), (1980, 2, 3.5), (2066, 0, None)], w=8, edge=13, bowl=.7, inn=40, out=40),
    dict(id="cauldron", path=[(1716, 16, None), (1764, 33, -9), (1820, 50, -19), (1880, 56, -23), (1950, 50, -18), (2010, 33, -9), (2070, 14, None)], w=11, edge=11, fall=11, berm=.5, bowl=1.4, inn=40, out=40),
    # the twin tubes and the hall between them
    dict(id="glass_tube", path=[(2100, -14, None), (2142, -40, -5), (2190, -54, -8), (2232, -42, -8), (2266, -20, -8), (2300, -12, -7.5)], w=9.5, edge=10, fall=24, bowl=1.8, inn=34, out=20),
    dict(id="fire_tube", path=[(2100, 14, None), (2142, 40, -5), (2190, 55, -9), (2232, 43, -9), (2266, 20, -8.5), (2300, 12, -7.5)], w=9.5, edge=10, fall=24, bowl=1.8, inn=34, out=20),
    dict(id="roof", path=[(2096, 0, None), (2140, 0, 1.5), (2206, 0, 2.0), (2230, 0, 2.0), (2248, 0, -1.0), (2276, 0, -6.0), (2300, 0, -7.0)], w=10, edge=8, bowl=.7, inn=30, out=16),
    dict(id="hall", path=[(2262, 0, -7.6), (2300, 0, -7.6), (2414, 0, -7.6)], w=25, edge=10, bowl=1.2, inn=22, out=70),
    dict(id="fire_low", path=[(2330, -14, -7.6), (2364, -34, -8.5), (2412, -52, -8.5), (2456, -46, -5.5), (2516, -14, None)], w=9.5, edge=13, fall=24, bowl=1.8, inn=16, out=30),
    dict(id="glass_low", path=[(2330, 14, -7.6), (2364, 34, -8.5), (2412, 49, -8.5), (2456, 43, -5.5), (2516, 14, None)], w=9.5, edge=13, fall=24, bowl=1.8, inn=16, out=30),
    dict(id="crevice", path=[(2330, 0, -7.6), (2370, 0, -6.4), (2430, 3, -4), (2516, 0, None)], w=8.5, edge=9, bowl=1.4, inn=16, out=30),
    # the ice field
    dict(id="blue_lane", path=[(2786, -18, None), (2840, -44, -2.5), (2910, -56, -4), (2990, -52, -4), (3070, -56, -3), (3176, -22, None)], w=10, edge=9, fall=18, berm=.8, bowl=1.8),
    dict(id="warm_gully", path=[(2786, 18, None), (2840, 38, -2.5), (2910, 45, -3.5), (2990, 50, -4), (3070, 45, -3), (3176, 20, None)], w=10, edge=9, fall=18, berm=.8, bowl=1.6),
    # a fall of lava, turned to glass: one big natural pipe
    dict(id="lavafall", path=[(3188, 0, None), (3236, 2, -5.5), (3290, 10, -9), (3370, -10, -9.5), (3450, 10, -9.5), (3540, -10, -9.5), (3630, 8, -9), (3690, 0, -5.5), (3750, 0, None)], w=13, edge=15, berm=.9, bowl=2.6, inn=44, out=50, rough=.25),
    dict(id="ice_bank", path=[(3764, -8, None), (3810, -18, 2.5), (3872, -21, 4.0), (3930, -18, 2.5), (4004, -10, None)], w=7.5, edge=8, bowl=.9),
    dict(id="fire_ditch", path=[(3764, 8, None), (3810, 18, -2.5), (3872, 21, -3.5), (3930, 18, -2.5), (4004, 10, None)], w=8, edge=8, bowl=1.6),
]
GULLIES = [dict(id="ash_half", path=[(1330, -20), (1390, -34), (1460, -22), (1530, -36), (1610, -14)], w=13, depth=5.0, flat=2.6)]
BUMPS = [dict(a=1350, b=1590, ua=0, ub=34, h=1.1, along=42, across=0), dict(a=2100 + K, b=2160 + K, ua=-34, ub=0, h=.7, along=32, across=0), dict(a=2684, b=2752, ua=-22, ub=22, h=.8, along=37, across=0)]
ICE = [("ash_half", 1346, 1602, .6), ("glass_tube", 2130, 2262, .5), ("blue_lane", 2850, 3080, .6), ("lavafall", 3290, 3660, .55)]
SPINES = [dict(path=[(172, -46), (214, -40)], w=9, h=3.2), dict(path=[(2040 + K, -14), (2084 + K, -10)], w=8, h=2.4), dict(path=[(1720, -44), (1762, -40)], w=9, h=2.2)]
DECKS = []
CEILINGS = [dict(path=[(392, 70), (430, 82), (520, 84), (572, 68)], w=9.5, h=9.5, kind="rock")]
CABLES = [
    dict(id="lift_wreck", kind="cable", pts=[(556, 10, .6), (572, 11, .7), (606, 14, 4.0), (626, 13, 3.8), (642, 11, 2.2)]),
    dict(id="crust_rail", kind="steel", pts=[(884, 4, .6), (900, 4, .8), (960, 3, 1.8), (1000, -.3, 1.4)]),
    dict(id="steam_pipe", kind="steel", pts=[(1336, 14, .6), (1352, 14, .8), (1400, 8, 2.4), (1470, 4, 2.4), (1530, 10, 1.4)]),
    dict(id="spa_rail", kind="steel", pts=[(2076 + K, 18, .6), (2090 + K, 18, .8), (2120 + K, 14, 1.4), (2156 + K, 12, 1.2)]),
    dict(id="lip_rail", kind="steel", pts=[(1776, 4, .6), (1790, 4, .8), (1826, 3, 1.3), (1862, 4, 1.1)]),
    dict(id="hall_rail", kind="steel", pts=[(2288, 3, .5), (2300, 3, .7), (2330, 1, 1.3), (2370, 0, .9)]),
    dict(id="sinter_rail", kind="steel", pts=[(2864, 10, .6), (2878, 9, .8), (2920, 5, 2.0), (2960, 8, 1.4)]),
    dict(id="rib_rail", kind="steel", pts=[(3790, 4, .6), (3804, 4, .8), (3846, 2, 1.8), (3900, -1, 1.2)]),
    dict(id="glass_rail", kind="steel", pts=[(3486, -41, .5), (3500, -41, .7), (3536, -41, 1.7), (3580, -42, 1.6), (3612, -42, .9)]),
    dict(id="shelf_rail", kind="cable", pts=[(3282, 40, .5), (3296, 40, .7), (3336, 40, 1.8), (3380, 41, 1.8), (3416, 41, 1.0)]),
]
LOGS = []
# nothing solid between 60 m left and the middle at the geysers: the snow leads riders there by itself. The one that stood at 1960, 40 m left, held slow riders up; it stands on the bank now
TOWERS = [(214, -58, 5, 16), (300, 66, 6, 20), (820, 47, 5, 22), (822, -46, 5, 24), (1290, -40, 5, 20), (1650 + K, 34, 5, 24), (1648 + K, -74, 5, 22), (1960 + K, -66, 6, 26),
          (2084, -44, 5, 20), (2086, 45, 5, 22), (2776, -46, 4, 15), (3172, 48, 5, 20)]
GATES = [90, 210, 830, 1280, 1660, 2080, 2310, 2524, 2770, 3184, 3754, 1690 + K, 1870 + K, 1980 + K, 2180 + K]
CHECKPOINTS = [30, 130, 260, 350, 460, 560, 660, 830, 950, 1080, 1280, 1400, 1540, 1660, 1790, 1920, 2060, 2180, 2310, 2430, 2530, 2660, 2790, 2920, 3050, 3184, 3310, 3440, 3560, 3660, 3754, 3880, 4000, 1690 + K, 1870 + K, 1990 + K, 2110 + K]
BELLS = [(404, 0, 9), (470, 84, 2), (452, -74, 2), (560, 72, 5), (1030, -61, 6), (1140, 0, 6), (1060, 66, 2), (1470, 54, 3), (1880, 56, 2), (2310, 0, 7), (3000, 0, 6), (3372, -42, 6), (1756 + K, 0, 12)]
FORKS = [
    dict(name="Three breaches", z=322, marks=[(384, -63, 16), (396, 0), (384, 67, 16)]),
    dict(name="Lava river", z=858, marks=[(898, -37), (900, 0), (898, 37, 6)]),
    dict(name="Ash dunes", z=1300, marks=[(1360, -28), (1360, 16), (1360, 48)]),
    dict(name="The second mouth", z=1706, marks=[(1752, -34), (1752, 0, 5), (1752, 31, 10)]),
    dict(name="Twin tubes", z=2098, marks=[(2136, -37, 9), (2136, 0, 5), (2136, 37, 9)]),
    dict(name="The hall", z=2322, marks=[(2360, -32, 8), (2360, 0, 8), (2360, 32, 8)]),
    dict(name="Ice field", z=2782, marks=[(2826, -38, 10), (2826, 0, 6), (2826, 36, 10)]),
    dict(name="The Seam", z=3760, marks=[(3806, -17, 10), (3806, 0, 8), (3806, 17, 10)]),
    dict(name="Lavafall", z=3190, marks=[(3232, -33, 14), (3232, 2, 16), (3232, 33, 14)]),
]
P = lambda w: [(z + K, u) for z, u in w]
WAYS = dict(
    vent=[(20, 0), (110, 0), (212, -9), (300, -28), (330, -40), (380, -62), (430, -74), (480, -66), (540, -36), (600, -30), (716, -22), (800, -10), (846, -8), (868, -18), (904, -38), (970, -56), (1030, -61), (1100, -52), (1170, -36), (1250, -10), (1290, -2), (1310, 4), (1360, 16), (1590, 18), (1650, 0),
          (1700, -14), (1750, -34), (1830, -42), (1920, -40), (2000, -30), (2060, -9), (2084, -9), (2104, -14), (2142, -40), (2190, -54), (2232, -42), (2266, -20), (2298, -10), (2320, -10), (2336, -15), (2364, -34), (2412, -52), (2456, -46), (2512, -11), (2534, -11), (2590, -24), (2650, -24), (2756, -9), (2776, -9), (2796, -18), (2840, -44), (2910, -56), (2990, -52), (3070, -56), (3164, -14), (3178, -10), (3190, -10), (3204, -18), (3244, -37), (3290, -41), (3400, -42), (3630, -41), (3690, -34), (3750, -8),
          (3764, -8), (3810, -18), (3872, -21), (3930, -18), (4004, -8)] + P([(1660, 6), (1716, 0), (1830, 0), (1970, -8), (2060, -8), (2140, 0), (2320, 0)]),
    ember=[(20, 0), (110, 0), (212, 9), (270, 24), (320, 40), (372, 62), (430, 82), (520, 84), (590, 60), (640, 34), (740, 28), (800, 12), (846, 8), (868, 18), (904, 38), (970, 56), (1060, 66), (1140, 55), (1200, 32), (1256, 8), (1290, 9), (1312, 20), (1360, 40), (1430, 49), (1500, 49), (1560, 38), (1630, 18),
           (1700, 12), (1764, 32), (1820, 49), (1880, 55), (1950, 49), (2010, 32), (2060, 13), (2084, 9), (2104, 14), (2142, 40), (2190, 55), (2232, 43), (2266, 20), (2298, 10), (2320, 10), (2336, 15), (2364, 34), (2412, 48), (2456, 42), (2512, 11), (2534, 11), (2590, 24), (2650, 22), (2756, 9), (2776, 9), (2796, 18), (2840, 37), (2910, 44), (2990, 49), (3070, 44), (3164, 14), (3178, 10), (3190, 10), (3204, 18), (3244, 36), (3290, 40), (3400, 41), (3630, 40), (3690, 34), (3750, 8),
           (3764, 8), (3810, 18), (3872, 21), (3930, 18), (4004, 12)] + P([(1650, 14), (1716, 4), (1830, 4), (1970, 10), (2010, 20), (2070, 12), (2140, 4), (2320, 0)]),
    tooth=[(20, 0), (300, 0), (350, 0), (412, 0), (460, 2), (520, 4), (606, 16), (716, -12), (800, 0), (846, -4), (880, 0), (960, 8), (1040, -7), (1120, 8), (1200, -4), (1256, 0), (1290, -4), (1330, -18), (1390, -34), (1460, -22), (1530, -36), (1610, -14), (1660, -4),
           (1700, 0), (1760, 0), (1830, -2), (1900, 0), (1980, 2), (2066, 0), (2140, 0), (2300, 0), (2370, 0), (2430, 3), (2516, 0), (2620, 0), (2664, -19), (2716, 19), (2768, 0), (2850, -13), (2922, 8), (2994, -14), (3066, 10), (3188, 0), (3236, 2), (3290, 13), (3370, -13), (3450, 13), (3540, -13), (3630, 10), (3690, 0), (3750, 0), (3880, 0), (4004, -4)]
    + P([(1650, -8), (1716, -4), (1830, -4), (1930, 0), (2060, 0), (2320, 0)]),
)
SECTIONS = [("The Rim", 20, 150), ("The Bowl", 150, 340), ("Three Breaches", 340, 560), ("Black Steps", 560, 840), ("Lava River", 840, 1284), ("Ash Dunes", 1284, 1690), ("The Cauldron", 1690, 2090), ("Twin Tubes", 2090, 2500), ("Cinder Apron", 2500, 2770), ("The Cold Baths", 2770, 3184), ("The Frozen Lavafall", 3184, 3750),
            ("The Seam", 3750, 1640 + K), ("Geyser Gap", 1640 + K, 1930 + K), ("Hot Springs", 1930 + K, 2320 + K)]
CALM = [(726, 800), (2566, 2652), (4066, 4190)]
FILL = [(404, -27, 60, 26, 5.0), (404, 27, 60, 26, 3.8), (520, -50, 26, 16, 1.6), (1592, -24, 26, 20, 2.4), (3996, 46, 26, 24, 2.4), (386, -44, 34, 20, -3.4), (386, 44, 34, 20, -3.0), (612, 48, 24, 14, 1.3),
        (4052, 45, 9, 7, 2.4), (2864, -90, 11, 10, 2.3), (2364, -58, 9, 7, 1.4), (2732, 45, 9, 7, 1.3), (2870, -81, 9, 7, 1.2)]  # z, u, half length, half width, metres of drifted snow: no hollow where a slow rider rocks
LAKES = [(1834, 99, 27, 26), (1914, 96, 25, 24)]  # z, u, half length, half width: lava lies below the road in the second crater, on two floors


class Volcano(Slope):
    """The canyon with a second crater beside it."""

    def crater(self, z, u):
        """How deep the ground lies in the second crater, metres."""
        return 26 * smooth(1722, 1822, z) * (1 - smooth(1916, 2078, z)) * smooth(12, 50, u) * (1 - smooth(128, 172, u))

    TILT = .07  # so much the lakes run down the hill: nobody comes to a stop in them

    LEDGE, LIFT = 1.2, 3.0

    def lakes(self):
        """z, u, half length, half width, height at the middle. The lower shore lies just under the road beside it."""
        out, road = [], next(r for r in self.roads if r["id"] == "cauldron")
        for z, u, a, b in LAKES:
            q = z + a
            y = float(Slope.rim(self, float(self.centre(q)) + float(road["u"](q)), q))
            out.append((z, u, a, b, y + self.LIFT + self.TILT * a))
        return out

    def rim(self, x, z):
        x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
        y = super().rim(x, z)
        for zc, uc, a, b, h in FILL:
            if z.size and z.min() < zc + a and z.max() > zc - a:
                y = y + h * np.clip(1 - ((z - zc) / a) ** 2 - ((x - self.centre(z) - uc) / b) ** 2, 0, 1) ** 1.5
        if not z.size or z.max() < 1700 or z.min() > 2090 or getattr(self, "roads", None) is None:
            return y
        u = x - self.centre(z)
        road = next((r for r in self.roads if r["id"] == "cauldron"), None)
        if road is None:
            return y
        q = u - road["u"](z)
        q = np.where(q > 0, q * (1 + self.LEDGE * smooth(1770, 1800, z) * (1 - smooth(1930, 1965, z))), -q)  # beside the lakes the road is a ledge: nothing between the rider and the glow
        on = (1 - smooth(road["w"], road["w"] + road["edge"], q)) * smooth(road["z0"], road["z0"] + road["inn"], z) * (1 - smooth(road["z1"] - road["out"], road["z1"], z))
        y = y - self.crater(z, u) * (1 - on)
        if self._lakes is None:
            self._lakes = self.lakes()
            zs = np.arange(road["z0"], road["z1"] + 1, 2.0)
            self._road = zs, Slope.rim(self, self.centre(zs) + road["u"](zs), zs)
        side = u - road["u"](z)  # from the ledge a soft bank goes down to the lava, never a ditch
        bank = np.interp(z, *self._road) - .28 * np.maximum(side - road["w"], 0)
        k = smooth(1740, 1790, z) * (1 - smooth(1950, 2010, z)) * (side > 0)
        y = y + np.maximum(bank - y, 0) * k
        for zc, uc, a, b, lv in self._lakes:  # level ground under the lava
            d = np.hypot((z - zc) / a, (u - uc) / b) + .10 * noise(x, z, 16, 61)
            k = 1 - smooth(1.0, 1.42, d)
            k = k * (1 - on)
            y = y * (1 - k) + (lv - .5 - self.TILT * (z - zc)) * k
        (za, ua, aa, ba, la), (zb, ub, ab, bb, lb) = self._lakes  # the step between the two floors: open, so the road looks down over both
        cap = np.interp(z, [za, za + aa * .9, zb - ab * .9, zb], [la - self.TILT * 0, la - self.TILT * aa * .9, lb + self.TILT * ab * .9, lb]) + .6
        um, w = np.interp(z, [za, zb], [ua, ub]), .5 * (ba + bb) * .9
        k = (1 - smooth(w, w + 11, np.abs(u - um))) * smooth(za, za + 12, z) * (1 - smooth(zb - 12, zb, z)) * (1 - on)
        y = y - np.maximum(y - cap, 0) * k
        dip = smooth(1938, 1952, z) * (1 - smooth(1964, 1976, z)) * np.exp(-((u - 66) / 5.0) ** 2)  # the corner where the bank meets the end of the lake
        return y + 1.9 * dip

    _lakes = None


S = Volcano(globals())
