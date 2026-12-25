"""Whiteout City: an avalanche came down on a city of towers. The snow lies ten floors deep; riders drop from roof to roof, go through an office, along a toppled tower, under the ground through the metro or over the broken highway."""
from slopelib import Slope, ready

ID, NAME = "whiteout_city", "Whiteout City"
Z1, FINISH = 1780.0, 1660.0
LOOK = dict(sky="cold morning, lit windows")
CENTRE = [(20, 0), (200, 0), (320, 6), (480, 22), (640, 26), (840, 6), (1000, -22), (1160, -28), (1320, -8), (1480, 14), (1620, 12), (1780, 8)]
GRADE = [(20, 0), (34, .12), (54, .52), (150, .52), (184, .36), (212, .36), (226, .50), (300, .50), (350, .29), (620, .27), (640, .31), (676, .34), (692, .46), (810, .46), (860, .27), (1160, .26), (1236, .30), (1284, .34), (1300, .52), (1412, .52), (1480, .26), (1600, .12), (1780, .02)]
FLOOR = [(20, 20), (60, 36), (180, 48), (330, 46), (560, 48), (700, 46), (880, 44), (1140, 44), (1280, 48), (1460, 54), (1780, 60)]
WALLS = [(20, -8, -8), (70, 12, 12), (190, 26, 26), (330, 20, 20), (620, 18, 18), (940, 20, 20), (1280, 20, 20), (1480, 14, 14), (1780, 8, 8)]
RIDGES = [dict(z=1030, h=9, half=60)]
STEPS = [
    dict(z=208, a=-48, b=48, d=1.0, run=42, kick=3.9, L=17, land=96, cut=4.2, rough=.2, throw=True),
    dict(z=674, a=-46, b=46, d=1.0, run=44, kick=3.5, L=17, land=116, cut=4.7, rough=.2, throw=True),
    dict(z=1282, a=-48, b=48, d=1.2, run=46, kick=3.8, L=17, land=136, cut=5.0, rough=.2, throw=True),
]
CRACKS = [
    dict(lip=674, w=15, a=-58, b=58, depth=44),
    dict(lip=1282, w=20, a=-64, b=64, depth=50),
]
ROADS = [
    dict(id="metro", path=[(890, 16, None), (940, 22, -3), (990, 24, -8), (1050, 20, -9.5), (1110, 18, -7), (1170, 14, None)], w=8.5, edge=6, berm=.5, bowl=1.4),
]
GULLIES, BUMPS, SPINES = [], [], []
ICE = []
ROOF = lambda k, z, u, L, w=8.0, up=5.8: dict(id=k, kind="roof", path=[(z, u, .1), (z + 8, u, .5), (z + L, u, up)], w=w)
DECKS = [ROOF("roof_a", 352, -30, 38, 8.5), ROOF("roof_b", 436, -34, 36, 8.5), ROOF("roof_c", 520, -30, 40, 9.0, 6.4),
         ROOF("roof_d", 478, 33, 36, 8.5),
         dict(id="tower", kind="facade", path=[(836, -18, .1), (850, -18, .7), (902, -17, 6.4)], w=9.5, bank=1.5),
         dict(id="highway", kind="road", path=[(948, -18, .1), (972, -20, 1.6), (1020, -23, 6.5), (1090, -22, 7.6), (1156, -17, 7.0)], w=9.0, bank=1.7),
         ROOF("roof_e", 1200, 22, 34, 8.5, 6.0)]
CEILINGS = [dict(path=[(384, 33), (400, 33), (432, 33)], w=9, h=9, kind="office"), dict(path=[(954, 23), (1050, 20), (1140, 17)], w=9, h=9, kind="metro")]
CABLES = [
    dict(id="tram_wire", kind="cable", pts=[(372, 0, .6), (388, 0, 1.0), (430, 1, 1.9), (480, 1, 1.5)]),
    dict(id="power_line", kind="cable", pts=[(536, 10, .6), (552, 10, 1.0), (600, 12, 2.0), (634, 11, 1.7)]),
    dict(id="barrier", kind="steel", pts=[(846, 14, .6), (860, 14, .8), (902, 13, 1.3), (930, 9, 1.1)]),
    dict(id="sign_beam", kind="steel", pts=[(1458, -14, .6), (1474, -14, .9), (1530, -13, 1.7), (1580, -10, 1.2)]),
]
LOGS, TOWERS = [], []
GATES = [90, 270, 752, 1264, 1420, 1600]
CHECKPOINTS = [30, 150, 280, 420, 560, 660, 800, 930, 1040, 1170, 1270, 1400, 1520, 1620]
BELLS = [(222, 0, 9), (396, -30, 9), (478, -34, 9), (410, 33, 3), (688, 0, 9), (902, -17, 11), (1050, 20, 3), (1162, -17, 10), (1298, 0, 12)]
FORKS = [dict(name="Main Street", z=326, marks=[(352, -30, 10), (372, 0, 5), (386, 33, 8)]), dict(name="Tower or street", z=792, marks=[(830, -20, 9), (846, 14, 5)]), dict(name="Highway or metro", z=918, marks=[(962, -20, 14), (956, 23, 18)])]
WAYS = dict(
    roofs=[(20, 0), (120, 0), (220, -4), (290, -14), (340, -29), (390, -30), (436, -34), (475, -34), (520, -30), (565, -29), (620, -18), (674, -8), (760, -13), (816, -18), (896, -17), (940, -18), (1020, -23), (1090, -22), (1156, -17), (1210, -8), (1282, -4), (1380, 0), (1540, 0), (1780, 0)],
    street=[(20, 0), (120, 0), (220, 0), (290, 0), (372, 0), (430, 1), (536, 9), (600, 12), (640, 9), (674, 3), (770, 2), (846, 13), (890, 15), (940, 22), (990, 24), (1050, 20), (1110, 18), (1170, 14), (1230, 8), (1282, 4), (1380, 0), (1540, 0), (1780, 0)],
    office=[(20, 0), (120, 0), (220, 4), (290, 14), (350, 31), (384, 33), (432, 33), (478, 33), (520, 33), (570, 29), (620, 20), (674, 10), (770, 10), (830, 16), (890, 17), (940, 22), (990, 24), (1050, 20), (1110, 18), (1170, 18), (1200, 21), (1236, 20), (1282, 10), (1380, 4), (1540, 0), (1780, 0)],
)
SECTIONS = [("Avalanche Path", 20, 300), ("Main Street", 300, 660), ("Broken Avenue", 660, 820), ("The Toppled Tower", 820, 940), ("Highway and Metro", 940, 1190), ("Clock Plaza", 1190, 1460), ("Rescue Camp", 1460, 1780)]
BUILD = dict(folder="City", trim="City/Trim.png", chalets=False, dress="slopes/whiteout_city_dress.py", back=-80.0, pieces=19, trees=130, seed=61, inner=lambda z: False, bare=lambda z: .1, clear=1500, sunny=(1.20, 1.0, .78), shady=(.40, .52, .84),
             cliffs=lambda z, u: z < 250, high=lambda z, u: z < 330 or z > 1500, depth=(.12, .15, .20))
S = Slope(globals())
ready(globals(), (6000.0, 0.0, 0.0))
