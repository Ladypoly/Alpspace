"""Runaway Express: the railway owns this mountain. Riders fly over trains that cross in their cuttings, slide over wagon roofs, and race an express side by side over a gorge, each on a bridge of their own."""
from slopelib import Slope, ready

ID, NAME = "runaway_express", "Runaway Express"
Z1, FINISH = 1910.0, 1790.0
LOOK = dict(sky="golden evening, steam and signal lamps")
CENTRE = [(20, 0), (200, 0), (330, 10), (470, 26), (600, 18), (770, 8), (940, 0), (1060, -8), (1170, -24), (1310, -16), (1440, 4), (1590, 14), (1710, 10), (1910, 10)]
GRADE = [(20, 0), (34, .12), (54, .52), (150, .52), (182, .36), (210, .36), (224, .50), (300, .48), (346, .27), (540, .27), (560, .32), (598, .34), (612, .50), (720, .47), (800, .30), (844, .26), (1060, .27), (1350, .27), (1400, .33), (1452, .35), (1468, .54), (1580, .53), (1640, .24), (1690, .10), (1910, .02)]
FLOOR = [(20, 20), (60, 36), (150, 46), (300, 46), (350, 42), (540, 42), (600, 46), (760, 46), (850, 52), (1050, 52), (1110, 42), (1350, 40), (1440, 46), (1590, 50), (1910, 60)]
WALLS = [(20, -8, -8), (70, 12, 12), (150, 28, 28), (300, 34, 30), (560, 32, 32), (850, 40, 40), (1050, 40, 40), (1210, 34, 34), (1450, 28, 28), (1610, 14, 14), (1910, 8, 8)]
RIDGES = [dict(z=1222, h=9, half=62)]
STEPS = [
    dict(z=206, a=-46, b=46, d=1.0, run=42, kick=3.9, L=17, land=90, cut=4.2, rough=.2, throw=True),
    dict(z=596, a=-46, b=46, d=1.0, run=44, kick=3.3, L=17, land=106, cut=4.8, rough=.2, throw=True),
    dict(z=1450, a=-46, b=46, d=1.2, run=46, kick=4.0, L=17, land=126, cut=5.0, rough=.2, throw=True),
]
# the cuttings the trains run in, and the gorge both bridges stand in
CRACKS = [
    dict(lip=206, w=13, a=-60, b=60, depth=30, rag=.2),
    dict(lip=596, w=18, a=-60, b=60, depth=30, rag=.2),
    dict(path=[(854, 0), (900, 1), (950, 0), (1000, -1), (1046, 0)], half=23, depth=70),
    dict(lip=1450, w=22, a=-62, b=62, depth=30, rag=.2),
]
ROADS = [
    dict(id="tunnel", path=[(1090, 14, None), (1134, 22, -4), (1186, 24, -9), (1242, 20, -9.5), (1300, 10, -6), (1354, 4, None)], w=8.5, edge=6, berm=.5, bowl=1.5),
]
GULLIES, BUMPS, SPINES = [], [], []
ICE = []
WAGON = lambda k, z, u, L, w=6.6, up=5.2, bend=0: dict(id=k, kind="wagon", path=[(z, u, .1), (z + 9, u, .8), (z + L, u + bend, up)], w=w)
DECKS = [WAGON("wagon_a", 352, -20, 44), WAGON("wagon_b", 440, -24, 46), WAGON("wagon_c", 430, 24, 48),
         dict(id="viaduct", kind="viaduct", path=[(838, -8.4, .1), (856, -8.4, .8), (900, -8.4, 2.4), (950, -8.4, 3.0), (1000, -8.4, 2.4), (1040, -8.4, .8), (1058, -8.4, .1)], w=6.8, bank=2.4),
         WAGON("wagon_d", 1150, -20, 46), WAGON("wagon_e", 1242, -24, 50, up=6.0)]
CEILINGS = [dict(path=[(1140, 22), (1200, 23), (1298, 10)], w=9, h=9, kind="tunnel")]
CABLES = [
    dict(id="siding", kind="steel", pts=[(364, 2, .6), (380, 2, .9), (430, 3, 1.6), (486, 3, 1.2)]),
    dict(id="signal", kind="steel", pts=[(520, -4, .6), (534, -4, .9), (556, -4, 1.4)]),
    dict(id="parapet_l", kind="steel", pts=[(870, -38, .6), (886, -38, .9), (950, -37, 1.7), (1010, -36, 1.2)]),
    dict(id="parapet_r", kind="steel", pts=[(862, 38, .6), (878, 38, .9), (940, 37, 1.7), (1000, 34, 1.2)]),
    dict(id="platform", kind="steel", pts=[(1610, 14, .6), (1626, 14, .9), (1680, 13, 1.6), (1726, 11, 1.2)]),
]
LOGS, TOWERS = [], []
GATES = [90, 270, 716, 1410, 1540, 1720]
CHECKPOINTS = [30, 150, 270, 400, 520, 640, 785, 940, 1070, 1190, 1310, 1430, 1530, 1650, 1750]
BELLS = [(218, 0, 9), (396, -20, 9), (486, -24, 9), (478, 24, 9), (612, 0, 10), (950, -8.4, 4), (1220, 23, 3), (1292, -24, 10), (1468, 0, 13)]
FORKS = [dict(name="Goods yard", z=326, marks=[(346, -20, 8), (356, 2, 4), (420, 24, 8)]), dict(name="Two bridges", z=768, marks=[(784, -8, 7), (850, -36, 5), (850, 36, 5)]), dict(name="Tunnel or wagons", z=1082, marks=[(1140, -20, 8), (1122, 20, 10)])]
WAYS = dict(
    bridge=[(20, 0), (120, 0), (230, -4), (300, -12), (346, -20), (396, -20), (440, -24), (486, -24), (540, -14), (596, -6), (700, -8), (838, -8.4), (950, -8.4), (1058, -8.4), (1110, -15), (1150, -20), (1196, -20), (1242, -24), (1292, -24), (1350, -14), (1450, -4), (1570, 0), (1710, 0), (1910, 0)],
    ledge=[(20, 0), (120, 0), (230, 0), (300, 0), (364, 2), (430, 3), (486, 3), (520, -4), (556, -4), (596, 0), (710, -6), (760, -28), (850, -40), (950, -37), (1020, -35), (1070, -20), (1110, -4), (1170, -2), (1230, -4), (1310, -4), (1370, 0), (1450, 0), (1570, 0), (1710, 0), (1910, 0)],
    tunnel=[(20, 0), (120, 0), (230, 4), (300, 10), (380, 22), (430, 24), (478, 24), (540, 14), (596, 6), (710, 10), (760, 28), (850, 40), (940, 37), (1010, 34), (1056, 22), (1090, 15), (1134, 22), (1186, 24), (1242, 20), (1300, 10), (1354, 4), (1450, 4), (1570, 6), (1626, 13), (1726, 11), (1910, 4)],
)
SECTIONS = [("Signal Hill", 20, 300), ("Goods Yard", 300, 610), ("The Two Bridges", 610, 1080), ("Tunnel and Wagons", 1080, 1370), ("The Last Express", 1370, 1610), ("Summit Station", 1610, 1910)]
BUILD = dict(folder="Rails", trim="Rails/Trim.png", chalets=False, dress="slopes/runaway_express_dress.py", back=-80.0, pieces=20, trees=330, seed=71, inner=lambda z: False, bare=lambda z: .4, clear=1560, sunny=(1.20, 1.0, .78), shady=(.40, .52, .84),
             cliffs=lambda z, u: True, depth=(.10, .12, .17))
S = Slope(globals())
ready(globals(), (-6000.0, 0.0, 0.0))
