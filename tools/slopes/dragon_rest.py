"""Dragon's Rest: a dragon the size of a mountain lay down here an age ago and the glacier grew over it. Down the tail, under the wing it laid over itself, over or through the ribs past the heart that still beats,
down the neck from vertebra to vertebra, in at the throat and out between the teeth, into the village that lives off the legend."""
from slopelib import Slope, ready

ID, NAME = "dragon_rest", "Dragon's Rest"
Z1, FINISH = 1770.0, 1650.0
LOOK = dict(sky="aurora over a low orange sun")
CENTRE = [(20, 0), (180, 0), (300, -8), (430, -18), (560, -14), (700, -2), (840, 4), (980, 0), (1110, -14), (1240, -10), (1400, 0), (1500, 4), (1640, 0), (1770, 0)]
GRADE = [(20, 0), (28, .14), (42, .5), (120, .5), (150, .34), (176, .34), (190, .42), (250, .40), (300, .31), (600, .30), (650, .28), (930, .28), (950, .31), (984, .345), (1000, .50), (1070, .48), (1110, .32), (1230, .29), (1290, .30), (1344, .32), (1396, .36), (1412, .50), (1612, .50), (1640, .32), (1666, .08), (1770, .02)]
FLOOR = [(20, 20), (60, 34), (140, 44), (280, 46), (440, 46), (600, 50), (690, 74), (900, 74), (975, 50), (1060, 46), (1240, 46), (1390, 48), (1500, 50), (1770, 62)]
WALLS = [(20, -8, -8), (70, 12, 12), (150, 24, 20), (300, 20, 22), (600, 18, 22), (700, 22, 22), (920, 22, 22), (1060, 24, 20), (1280, 22, 20), (1390, 18, 16), (1480, 14, 14), (1770, 8, 8)]
RIDGES = []
STEPS = [
    dict(z=172, a=-46, b=46, d=.39, run=40, kick=4.2, L=16, land=70, cut=3.4, rough=.3, throw=True),
    dict(z=984, a=-48, b=48, d=1.2, run=44, kick=2.45, L=17, land=140, cut=4.4, rough=.3, throw=True),
    dict(z=1396, a=-50, b=50, d=1.2, run=46, kick=2.4, L=17, land=90, cut=6, rough=.3, throw=True),
    # the neck: off one vertebra down to the next
    dict(z=1118, a=-9, b=9, d=.5, run=20, kick=1.0, L=9, land=17, cut=1.0, rough=.15, road="neck", soft=3),
    dict(z=1153, a=-9, b=9, d=.5, run=17, kick=1.0, L=9, land=17, cut=1.0, rough=.15, road="neck", soft=3),
    dict(z=1188, a=-9, b=9, d=.5, run=17, kick=1.1, L=9, land=18, cut=1.0, rough=.15, road="neck", soft=3),
]
CRACKS = []
ROADS = [
    dict(id="ribs", path=[(646, 14, None), (690, 13, -1.0), (740, 9, -2.2), (790, 3, -2.8), (850, 0, -2.8), (890, 7, -2.0), (930, 18, -.6), (965, 17, None)], w=11, edge=9, berm=.4, bowl=1.6),
    dict(id="wing", path=[(646, -30, None), (690, -48, -1.2), (750, -54, -2.6), (830, -54, -2.4), (880, -42, -.8), (930, -20, None)], w=11, edge=9, berm=.5, bowl=1.6),
    dict(id="neck", path=[(1078, 0, None), (1104, 0, 2.2), (1140, -2, 3.8), (1190, -2, 3.0), (1240, 0, None)], w=8.5, edge=7, berm=.0, bowl=-.3),
    dict(id="mouth", path=[(1246, 0, None), (1286, 0, -1.4), (1340, 0, -1.4), (1382, 0, None)], w=11.5, edge=8, berm=.4, bowl=1.4),
]
GULLIES = []
BUMPS = [dict(a=318, b=424, ua=-8, ub=30, along=26, across=0, h=.6), dict(a=440, b=608, ua=-8.5, ub=8.5, along=28, across=0, h=.85), dict(a=1440, b=1546, ua=-44, ub=-20, along=34, across=0, h=.9), dict(a=1440, b=1546, ua=22, ub=44, along=30, across=0, h=.9)]
SPINES = []
ICE = []
ICE_BOX = [(1210, 1262, -30, 6)]
DECKS = [dict(id="back", kind="bone", path=[(640, 0, .05), (650, 0, .4), (662, 0, 1.4), (700, 0, 8.6), (760, 0, 19), (812, 0, 25.5), (850, 0, 23.5), (900, 0, 13.6), (945, 0, 3.6), (966, 0, .1)], w=9.4, bank=1.5, under=("heart", "wing"))]
CEILINGS = [dict(path=[(1262, 0), (1330, 0), (1392, 0)], w=17, h=17, kind="tunnel")]
CABLES = [
    dict(id="tendon", kind="bone", pts=[(226, -13, .6), (242, -13, 1.0), (320, -14, 1.7), (400, -14, 1.2)]),
    dict(id="finger", kind="bone", pts=[(706, -36, .6), (722, -37, 1.0), (782, -40, 1.8), (842, -38, 1.0)]),
    dict(id="throat", kind="bone", pts=[(1104, 25, .6), (1120, 25, .9), (1170, 26, 1.7), (1218, 23, .8)]),
    dict(id="claw", kind="bone", pts=[(486, 20, .6), (502, 20, .9), (540, 19, 1.5), (572, 17, .8)]),
]
LOGS, TOWERS = [], []
GATES = [90, 428, 625, 1040, 1450, 1560]
CHECKPOINTS = [30, 130, 250, 380, 500, 620, 740, 850, 960, 1070, 1180, 1300, 1450, 1560]
BELLS = [(180, 0, 9), (320, -14, 4), (530, 15, 3), (812, 0, 28), (850, 0, 3), (790, -54, 3), (996, 0, 12), (1130, 0, 8), (1200, 26, 4), (1340, 0, 3), (1412, 0, 13)]
FORKS = [dict(name="Three ways past the heart", z=622, marks=[(676, 13, 5), (690, 0, 12), (676, -48, 7)]), dict(name="The neck", z=1074, marks=[(1110, 0, 7), (1116, 25, 5), (1116, -25, 5)]), dict(name="Mouth or cheek", z=1224, marks=[(1270, 0, 7), (1270, -36, 7)])]
WAYS = dict(
    heart=[(20, 0), (120, 0), (230, 8), (290, 15), (380, 16), (430, 7), (470, 16), (520, 20), (580, 17), (625, 11), (652, 14), (690, 13), (740, 9), (790, 3), (850, 0), (890, 7), (930, 18), (965, 17), (984, 11), (1050, 8), (1070, 12), (1104, 25), (1170, 26), (1218, 18), (1246, 4), (1286, 0), (1340, 0), (1396, 0), (1480, 6), (1530, 8), (1580, 8), (1640, 4), (1770, 0)],
    back=[(20, 0), (120, 0), (230, 0), (300, 0), (420, 0), (520, 0), (600, 0), (640, 0), (700, 0), (812, 0), (900, 0), (966, 0), (984, 0), (1060, 0), (1104, 0), (1140, -2), (1190, -2), (1240, 0), (1286, 0), (1340, 0), (1396, 0), (1480, 0), (1640, 0), (1770, 0)],
    wing=[(20, 0), (120, 0), (230, -10), (290, -14), (380, -14), (430, -9), (470, -14), (520, -18), (580, -16), (625, -11), (655, -30), (690, -48), (750, -54), (830, -54), (880, -42), (918, -21), (944, -14), (984, -11), (1050, -8), (1070, -11), (1104, -19), (1170, -21), (1218, -18), (1244, -19), (1272, -29), (1300, -31), (1340, -30), (1396, -17), (1480, -6), (1640, 0), (1770, 0)],
)
SECTIONS = [("The Tail", 20, 420), ("Under the Wing", 420, 640), ("The Cathedral", 640, 984), ("The Long Neck", 984, 1246), ("Between the Teeth", 1246, 1400), ("The Watchers", 1400, 1770)]
BUILD = dict(folder="Dragon", trim="Dragon/Trim.png", chalets=False, dress="slopes/dragon_rest_dress.py", back=-80.0, pieces=19, trees=150, seed=77, inner=lambda z: False, bare=lambda z: .2 if z < 160 or z > 1480 else .55, clear=1500, sunny=(1.15, .74, .52), shady=(.30, .30, .52),
             cliffs=lambda z, u: z < 150 or 1040 < z < 1230 and u > 0 or z > 1440, high=lambda z, u: True, depth=(.10, .20, .30))
S = Slope(globals())
ready(globals(), (-3000.0, 0.0, -5500.0))
