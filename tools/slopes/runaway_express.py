"""Runaway Express: the railway owns this mountain. Riders fly over trains that cross in their cuttings, slide over wagon roofs, and race an express side by side over a gorge, each on a bridge of their own."""
from slopelib import Slope, ready

ID, NAME = "runaway_express", "Runaway Express"
Z1, FINISH = 1910.0, 1790.0
LOOK = dict(sky="golden evening, steam and signal lamps")
CENTRE = [(20, 0), (140, 0), (206, 0), (262, 3), (340, 18), (420, 31), (490, 33), (560, 27), (640, 17), (720, 6), (800, -4), (860, -9), (940, -10), (1040, -10), (1090, -18), (1180, -50), (1280, -56), (1370, -34), (1450, -16), (1540, -6), (1640, 6), (1720, 10), (1910, 10)]
GRADE = [(20, 0), (34, .12), (54, .52), (150, .52), (182, .36), (210, .36), (224, .52), (318, .50), (366, .26), (540, .24), (560, .27), (598, .30), (614, .54), (670, .50), (720, .40), (770, .34), (848, .27), (868, .26), (1060, .28), (1350, .31), (1400, .39), (1452, .39), (1468, .57), (1632, .55), (1700, .26), (1745, .10), (1910, .02)]
FLOOR = [(20, 20), (60, 36), (150, 46), (300, 46), (350, 42), (540, 42), (600, 46), (760, 46), (850, 52), (1040, 52), (1100, 42), (1350, 40), (1440, 46), (1590, 50), (1910, 60)]
WALLS = [(20, -8, -8), (70, 12, 12), (150, 28, 28), (300, 34, 30), (560, 32, 32), (850, 40, 40), (1050, 40, 40), (1210, 34, 34), (1450, 28, 28), (1610, 16, 16), (1910, 8, 8)]
RIDGES = [dict(z=1222, h=8, half=58)]
STEPS = [
    dict(z=206, a=-46, b=46, d=1.0, run=42, kick=3.7, L=17, land=96, cut=4.2, rough=.2, throw=True),
    dict(z=596, a=-46, b=46, d=1.0, run=44, kick=2.5, L=17, land=112, cut=4.0, rough=.2, throw=True),
    dict(z=1450, a=-46, b=46, d=1.2, run=46, kick=3.4, L=17, land=130, cut=4.8, rough=.2, throw=True),
]
# the cuttings the trains run in, square at both ends where their tunnels begin, and the gorge both bridges stand in
CRACKS = [
    dict(lip=206, w=13, a=-53, b=53, depth=30, rag=.15, taper=1.5),
    dict(lip=596, w=12.5, a=-53, b=53, depth=30, rag=.15, taper=1.5),
    dict(path=[(864, -2), (906, -1.5), (944, -2.5), (992, -3), (1034, -2)], half=25.5, depth=70, taper=3),
    dict(lip=1450, w=15, a=-54, b=54, depth=30, rag=.15, taper=1.5),
]
ROADS = [
    dict(id="mouth", path=[(736, -9, None), (820, -9.5, None), (886, -9.5, None)], w=9.6, edge=9, inn=60, out=4, berm=.6, bowl=1.6, rough=.1),
    dict(id="funnel", path=[(800, -9.5, None), (886, -9.5, None)], w=9.6, edge=9, inn=50, out=4, berm=2.4, bowl=2.2, rough=.1),  # its banks begin where nobody crosses at speed any more
    dict(id="west", path=[(850, -40, None), (900, -41, None), (960, -40.5, None), (1034, -36, None)], w=10, edge=5, berm=2.0, bowl=1.6, rough=.1),
    dict(id="east", path=[(850, 38, None), (900, 38, None), (960, 37, None), (1034, 32, None)], w=10, edge=5, berm=2.0, bowl=1.6, rough=.1),
    dict(id="shed_up", path=[(836, 10, 0), (850, 10, 5.5), (862, 10, 8.2), (870, 10, 8.4)], w=5.2, edge=4.2, inn=14, out=.6, bowl=-.5, rough=.3),  # snowed-over rock the express comes out of
    dict(id="shed_down", path=[(1028, 10, 8.6), (1036, 10, 8.4), (1048, 10, 5.0), (1064, 10, 0)], w=5.2, edge=4.2, inn=.6, out=14, bowl=-.5, rough=.3),
    dict(id="tunnel", path=[(1090, 9, None), (1140, 22, -4), (1186, 24, -9), (1242, 20, -9.5), (1300, 10, -6), (1354, 4, None)], w=8.5, edge=6, berm=.5, bowl=1.5),
]
GULLIES = [
    dict(id="signal", path=[(40, 0), (100, -4), (140, 3), (172, 0)], w=15, depth=3.0, flat=2.4),
    dict(id="drift", path=[(660, 12), (700, 15), (760, 28), (818, 36)], w=11, depth=3.4, flat=2.2),
    dict(id="run_out", path=[(1520, 0), (1600, 2), (1690, 0)], w=34, depth=3.6, flat=2.0),
]
BUMPS = [dict(a=498, b=550, ua=-14, ub=14, along=17.0, across=0, h=.35), dict(a=894, b=1010, ua=-47, ub=-30, along=26.0, across=0, h=.55), dict(a=1112, b=1172, ua=-9, ub=7, along=20.0, across=0, h=.5)]
SPINES = [dict(path=[(730, -25), (790, -26), (836, -27)], w=7.0, h=2.6), dict(path=[(730, 14), (790, 18), (836, 21)], w=7.0, h=1.6)]
ICE = [("tunnel", 1160, 1296, .5)]
ICE_BOX = [(884, 1000, 37, 5.5)]
WAGON = lambda k, z, u, L, w=8.0, up=5.2, bend=0: dict(id=k, kind="wagon", path=[(z, u, .1), (z + 9, u, .8), (z + L, u + bend, up)], w=w, bank=2.0)
DECKS = [WAGON("wagon_a", 356, -21, 44), WAGON("wagon_b", 442, -21, 46), WAGON("wagon_c", 430, 21, 48),
         dict(id="viaduct", kind="viaduct", path=[(842, -9.5, .1), (864, -9.5, .5), (904, -9.5, 1.0), (944, -9.5, 1.3), (990, -9.5, 1.0), (1026, -9.5, .5), (1042, -9.5, .1)], w=9.6, bank=0.9),
         WAGON("wagon_d", 1150, -21, 46), WAGON("wagon_e", 1244, -21, 50, up=6.0)]
CEILINGS = [dict(path=[(1146, 22), (1200, 23), (1298, 10)], w=9, h=9, kind="tunnel")]
CABLES = [
    dict(id="siding", kind="steel", pts=[(372, 2, .6), (388, 2, .9), (430, 3, 1.6), (486, 3, 1.2)]),
    dict(id="signal", kind="steel", pts=[(512, -4, .6), (526, -4, .9), (550, -4, 1.1)]),
    dict(id="parapet_l", kind="steel", pts=[(868, -40.5, .6), (884, -41, .9), (944, -40.5, 1.7), (1000, -38, 1.2)]),
    dict(id="parapet_r", kind="steel", pts=[(860, 38, .6), (876, 38, .9), (936, 37, 1.7), (996, 34, 1.2)]),
    dict(id="platform", kind="steel", pts=[(1650, 14, .6), (1666, 14, .9), (1706, 13, 1.5), (1744, 11, 1.2)]),
]
LOGS, TOWERS = [], []
GATES = [90, 276, 676, 1080, 1410, 1560, 1730]
CHECKPOINTS = [30, 150, 276, 400, 520, 640, 785, 940, 1080, 1190, 1310, 1430, 1540, 1660, 1750]
BELLS = [(218, 0, 9), (400, -21, 9), (488, -21, 9), (478, 21, 9), (612, 0, 10), (944, -9.5, 4), (1220, 23, 3), (1294, -21, 10), (1468, 0, 13)]
FORKS = [dict(name="Goods yard", z=326, marks=[(350, -21, 8), (364, 2, 4), (420, 21, 8)]), dict(name="Two bridges", z=730, marks=[(770, -9, 9), (752, -30, 7), (752, 26, 7)]), dict(name="Tunnel or wagons", z=1092, marks=[(1144, -21, 8), (1128, 20, 10)])]
WAYS = dict(
    bridge=[(20, 0), (120, 0), (230, -4), (300, -14), (346, -21), (400, -21), (440, -21), (488, -21), (540, -12), (590, -8), (690, -8), (836, -9.5), (944, -9.5), (1042, -9.5), (1078, -7), (1096, -10), (1142, -23), (1196, -21.5), (1242, -21), (1294, -21), (1350, -14), (1450, -4), (1570, 0), (1730, 0), (1910, 0)],
    ledge=[(20, 0), (120, 0), (230, 0), (300, 0), (372, 2), (430, 3), (486, 3), (520, -4), (556, -4), (596, -5), (690, -9), (760, -33), (850, -40.5), (944, -40.5), (1010, -37), (1044, -20), (1078, -6), (1140, -2), (1230, -4), (1310, -4), (1370, 0), (1450, 0), (1570, 0), (1730, 0), (1910, 0)],
    tunnel=[(20, 0), (120, 0), (230, 4), (300, 11), (380, 21), (430, 21), (478, 21), (540, 14), (590, 7), (690, 9), (760, 28), (850, 39), (936, 37), (1000, 34), (1042, 24), (1080, 8), (1096, 10), (1140, 22), (1186, 24), (1242, 20), (1300, 10), (1354, 4), (1450, 4), (1570, 6), (1666, 14), (1744, 11), (1910, 4)],
)
SECTIONS = [("Signal Hill", 20, 300), ("Goods Yard", 300, 610), ("The Two Bridges", 610, 1080), ("Tunnel and Wagons", 1080, 1370), ("The Last Express", 1370, 1610), ("Summit Station", 1610, 1910)]
BUILD = dict(folder="Rails", trim="Rails/Trim.png", chalets=False, dress="slopes/runaway_express_dress.py", back=-80.0, pieces=20, trees=520, seed=71, inner=lambda z: False, bare=lambda z: .4, clear=1560, sunny=(1.20, 1.0, .78), shady=(.40, .52, .84),
             cliffs=lambda z, u: True, depth=(.10, .12, .17))


class Rails(Slope):
    def cracks(self):
        """Whoever has dropped 5 m into a cutting is put down past it at once, not after seconds of sliding along its floor. The gorge keeps its seven metres."""
        return [[[z, x, h, round(e + 2.0, 1)] for z, x, h, e in c] if len(c) == 4 else c for c in super().cracks()]

    def deck_bank(self, d, q, z):
        """The drifts along both edges run out before a deck ends."""
        import numpy as np
        h = super().deck_bank(d, q, z) * np.clip((d["z1"] - z) / 7, 0, 1) ** .7
        return np.where(np.asarray(q) > 0, h * .25, h) if d["id"] == "viaduct" else h  # low towards the express: riders look down into the gorge and at its roofs


S = Rails(globals())
ready(globals(), (-6000.0, 0.0, 0.0))
