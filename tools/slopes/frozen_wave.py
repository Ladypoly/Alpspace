"""The Frozen Wave: a storm sea that froze in one second and tipped down the mountain. Ride inside the curl of a giant wave, through a ship it broke in two, over black water, inside a second wave and off the last crest into the harbour."""
from slopelib import Slope, ready

ID, NAME = "frozen_wave", "The Frozen Wave"
Z1, FINISH = 1720.0, 1600.0
BUMPS = [dict(a=196, b=292, ua=-44, ub=-19, along=26, across=0, h=.8), dict(a=196, b=292, ua=20, ub=44, along=31, across=0, h=.9), dict(a=664, b=742, ua=-48, ub=-20, along=22, across=30, h=.7), dict(a=1290, b=1352, ua=14, ub=42, along=24, across=0, h=.7), dict(a=1430, b=1540, ua=-46, ub=-22, along=34, across=0, h=.9), dict(a=1430, b=1540, ua=24, ub=46, along=30, across=0, h=.9)]
SPINES = [dict(path=[(186, 17), (240, 15), (296, 19)], w=3.4, h=2.3), dict(path=[(560, 27), (640, 25), (720, 34)], w=4.5, h=2.6), dict(path=[(1104, -34), (1130, -35), (1168, -38)], w=4.2, h=2.4), dict(path=[(1398, 21), (1460, 20), (1540, 24)], w=4.0, h=2.2)]
LOOK = dict(sky="storm light, green ice")
CENTRE = [(20, 0), (180, 0), (300, -8), (440, -34), (580, -40), (700, -20), (840, 14), (980, 30), (1110, 22), (1240, -8), (1360, -22), (1500, -14), (1600, -8), (1720, -8)]
GRADE = [(20, 0), (34, .12), (54, .5), (120, .5), (150, .34), (176, .34), (190, .42), (250, .40), (300, .30), (600, .29), (660, .27), (960, .27), (985, .32), (1024, .34), (1040, .50), (1110, .48), (1150, .30), (1290, .29), (1330, .33), (1376, .35), (1392, .57), (1562, .57), (1592, .32), (1618, .08), (1720, .02)]
FLOOR = [(20, 20), (60, 34), (140, 44), (280, 46), (330, 44), (600, 44), (700, 50), (960, 50), (1040, 44), (1120, 42), (1290, 42), (1370, 46), (1480, 48), (1720, 60)]
WALLS = [(20, -8, -8), (70, 12, 12), (150, 24, 20), (300, 18, 22), (600, 16, 20), (700, 22, 22), (960, 26, 26), (1090, 24, 18), (1280, 22, 16), (1370, 18, 16), (1480, 14, 14), (1720, 8, 8)]
RIDGES = []
STEPS = [
    dict(z=172, a=-46, b=46, d=.39, run=40, kick=4.2, L=16, land=70, cut=3.4, rough=.3, throw=True),
    dict(z=1024, a=-46, b=46, d=1.2, run=44, kick=2.85, L=17, land=118, cut=4.4, rough=.3, throw=True),
    dict(z=1376, a=-48, b=48, d=1.2, run=46, kick=2.58, L=17, land=165, cut=4.4, rough=.3, throw=True),
]
# every crack is a row of torn holes: two wide ones at the sides, two small ones, and snow between them for whoever comes slowly. A fast rider flies over all of it.
# The depth is only a number: the snow has a hole there, and the test riders must feel nothing under them
CRACKS = [dict(lip=l, w=round(w * k, 1), a=a, b=b, taper=t, depth=600) for l, k in ((172, 1), (1024, .8), (1376, .85)) for a, b, w, t in ((-62, -35, 14, 14), (-24, -9, 9.5, 8), (9, 24, 9.5, 8), (35, 62, 14, 14))]
ROADS = [
    dict(id="barrel", path=[(296, -6, None), (340, -10, -3), (400, -14, -5), (470, -18, -6), (540, -14, -5), (600, -8, -3), (650, -4, None)], w=13, edge=9, berm=.8, bowl=3.4),
    dict(id="hull", path=[(730, -16, None), (770, -25, -2), (820, -27, -4), (880, -26, -4), (930, -20, -2), (970, -12, None)], w=8.5, edge=6, berm=.5, bowl=1.4),
    dict(id="green", path=[(1130, 6, None), (1164, 12, -2), (1200, 16, -4), (1240, 13, -4), (1280, 8, -2), (1316, 4, None)], w=11, edge=8, berm=.7, bowl=2.8),
]
GULLIES, BUMPS, SPINES = [], [], []
ICE = [("barrel", 400, 545, .34), ("green", 1182, 1262, .32)]
DECKS = [
    dict(id="fallen_lip", kind="ice", path=[(372, 27, .1), (384, 27, .8), (440, 28, 3.4), (500, 27, 6.0)], w=9.8, bank=3.0),
    dict(id="ship_deck", kind="ship", path=[(762, 24, .1), (774, 24, .9), (830, 25, 4.6), (892, 24, 8.0)], w=9.4, bank=2.8),
    dict(id="boxes", kind="box", path=[(800, 0, .1), (810, 0, .9), (846, 0, 4.6)], w=7.4, bank=1.6),
    dict(id="swell", kind="ice", path=[(1186, -20, .1), (1198, -20, .8), (1256, -21, 5.0)], w=10.0, bank=3.2),
]
CEILINGS = [dict(path=[(340, -10), (400, -14), (470, -18), (540, -14), (600, -8)], w=26, h=26, kind="ice"), dict(path=[(778, -25), (820, -27), (880, -26), (926, -20)], w=9, h=9, kind="tunnel"), dict(path=[(1166, 12), (1200, 16), (1240, 13), (1280, 8)], w=20, h=19, kind="ice")]
CABLES = [
    dict(id="foam", kind="ice", pts=[(400, 8, .6), (416, 8, .8), (470, 8, 1.6), (530, 8, 1.3)]),
    dict(id="anchor", kind="steel", pts=[(690, 10, .6), (706, 10, .9), (740, 8, 1.4), (770, 6, 1.1)]),
    dict(id="keel", kind="steel", pts=[(872, 2, .6), (888, 2, .9), (916, 0, 1.2), (944, 0, .5)]),
    dict(id="mooring", kind="steel", pts=[(1512, 12, .6), (1528, 12, .7), (1556, 13, .9), (1584, 13, .5)]),
]
LOGS, TOWERS = [], [(150, -62, 6, 24), (268, 58, 7, 28), (700, -60, 7, 30), (716, 62, 5, 20), (1000, 66, 7, 30), (1352, 60, 7, 30), (1420, -64, 6, 26), (1560, 70, 6, 24)]
GATES = [90, 250, 655, 1090, 1450, 1560]
CHECKPOINTS = [30, 130, 250, 380, 500, 620, 740, 860, 980, 1110, 1220, 1330, 1450, 1560]
BELLS = [(178, 0, 9), (470, -18, 3), (470, 29, 9), (850, -27, 3), (838, 0, 9), (880, 23, 12), (1036, 0, 12), (1220, 15, 3), (1250, -21, 9), (1390, 0, 13)]
FORKS = [dict(name="In the curl", z=290, marks=[(330, -10, 6), (368, 27, 7)]), dict(name="The wreck", z=712, marks=[(766, -24, 7), (796, 0, 8), (758, 24, 7)]), dict(name="Second wave", z=1140, marks=[(1166, 12, 17), (1186, -20, 17)])]
WAYS = dict(
    barrel=[(20, 0), (120, 0), (230, -2), (296, -6), (340, -10), (400, -14), (470, -18), (540, -14), (600, -8), (650, -4), (700, -10), (730, -16), (770, -25), (820, -27), (880, -26), (930, -20), (970, -12), (1024, -4), (1090, 2), (1130, 6), (1164, 12), (1200, 16), (1240, 13), (1280, 8), (1316, 4), (1376, 0), (1480, 0), (1600, 0), (1720, 0)],
    wreck=[(20, 0), (120, 0), (230, 6), (300, 18), (372, 27), (440, 29), (500, 27), (570, 18), (630, 10), (662, 9), (700, 21), (762, 24), (830, 25), (892, 24), (960, 12), (1024, 2), (1090, -10), (1140, -18), (1190, -20), (1256, -21), (1316, -10), (1376, -3), (1480, 0), (1600, 0), (1720, 0)],
    spray=[(20, 0), (120, 0), (230, 2), (300, 4), (400, 8), (470, 8), (530, 8), (620, 4), (660, 4), (690, 10), (740, 8), (780, 2), (810, 0), (846, 0), (900, 2), (960, 0), (1024, 0), (1090, 0), (1140, -2), (1200, -3), (1260, -3), (1316, 0), (1376, 3), (1480, 8), (1530, 12), (1580, 13), (1720, 4)],
)
SECTIONS = [("Storm Coast", 20, 300), ("Inside the Wave", 300, 660), ("The Wreck", 660, 1000), ("Black Water", 1000, 1130), ("The Green Room", 1130, 1330), ("Last Crest", 1330, 1720)]
BUILD = dict(folder="Wave", trim="Wave/Trim.png", chalets=False, dress="slopes/frozen_wave_dress.py", back=-80.0, pieces=18, trees=0, seed=91, inner=lambda z: False, bare=lambda z: .35, clear=1500, sunny=(1.20, 1.0, .78), shady=(.40, .52, .84),
             cliffs=lambda z, u: False, high=lambda z, u: False, depth=(.02, .16, .17))
S = Slope(globals())
HIPS = [("hip_a", "fallen_lip", 426, -5.6, 1.7), ("hip_b", "fallen_lip", 448, 5.4, 1.6), ("hip_c", "swell", 1212, 5.6, 1.4)]
for id_, on, z0, side, high in HIPS:  # small waves on the ramps, one left, one right: a jump across from wall to wall. Their heights follow the ramp they stand on
    d, p = next(q for q in DECKS if q["id"] == on), []
    for dz, up in ((0, .04), (3, .04 + .10 * high), (6, .30 * high), (9, .62 * high), (12, high)):
        z = z0 + dz
        u = float(d["u"](z)) + side * (1 - .16 * dz / 12)
        p.append((z, round(u, 2), round(float(d["y"](z)) + up - float(S.rim(float(S.centre(z)) + u, z)), 3)))
    DECKS.append(dict(id=id_, kind="ice", path=p, w=2.5, bank=0, on=on))
S = Slope(globals())
ready(globals(), (9000.0, 0.0, 0.0))
