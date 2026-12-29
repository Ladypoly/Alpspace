"""The first glacier, block a: run by abyss_ice.py inside its own names."""
mouth = 1 - .30 * np.exp(-((zz - 322) / 13) ** 2)  # three tall gates with a pillar of ice between them: from the start on a rider counts three
# narrow and high turns to wide and low and back again
tube(FRONT - 14, 612, road["west"]["u"], mouth * ph(zz, 13.6, 2.6, 92, 330), ph(zz, 16.5, -5.0, 92, 330) + 10 * np.exp(-((zz - 326) / 17) ** 2), p=2.2, seed=1)
tube(FRONT - 14, 612, road["deep"]["u"], mouth * ph(zz, 13.0, 2.0, 74, 344), ph(zz, 14.0, -3.0, 74, 344) + 9 * np.exp(-((zz - 326) / 17) ** 2), p=2.0, seed=2)
tube(FRONT - 14, 612, road["east"]["u"], mouth * ph(zz, 14.0, 3.0, 104, 300), ph(zz, 17.0, -5.0, 104, 300) + 10 * np.exp(-((zz - 326) / 17) ** 2), p=2.4, seed=3)
tube(578, 872, mid0, 47 + 15 * swell(560, 880) ** .6, 27 + 22 * swell(560, 890) ** .7, floor=np.interp(zz, zz, np.median(gnd[:, np.abs(uu) < 40], 1)), p=2.3, seed=4)
tube(852, 1052, mid0, 43 + 13 * swell(836, 1066) ** .6, 30 + 22 * swell(830, 1080) ** .7, floor=np.median(gnd[:, np.abs(uu) < 36], 1), p=2.2, seed=5)
cross = deck["cross"]
fl_over = np.where((zz > cross["z0"]) & (zz < cross["z1"]), cross["y"](np.clip(zz, cross["z0"], cross["z1"])) - by, floor_of(road["over"]["u"](zz)))
fl_over = np.convolve(np.pad(fl_over, 5, "edge"), np.ones(11) / 11, "valid")
tube(1036, BACK + 18, road["over"]["u"], ph(zz, 13.0, 1.6, 80, 1040), ph(zz, 16.0, 3.0, 80, 1060), floor=fl_over, p=2.1, seed=6)
tube(1036, BACK + 18, road["under"]["u"], ph(zz, 12.2, 1.4, 66, 1040) - 1.2 * np.exp(-((zz - 1148) / 22) ** 2), 13.5 - 3.6 * np.exp(-((zz - 1148) / 24) ** 2), p=2.1, seed=7)
tube(1262, BACK + 18, mid0, 33 + 8 * smooth(1262, 1296, zz), 20 + 8 * smooth(1262, 1296, zz), floor=np.median(gnd[:, np.abs(uu) < 28], 1), p=2.2, seed=8)
# ---- PART ----
for k, name in enumerate(("west", "deep", "east", "over", "under")):  # chapels: left and right in turn, never the same size
    a, b = (344, 566) if k < 3 else (1078, 1262)
    z, side = a + rng.uniform(0, 14), rng.choice((-1, 1))
    while z < b:
        t = TUBES[k if k < 3 else k + 2]
        i = int(round((z - Z0) / STEP))
        r = rng.uniform(5.5, 9.5)
        if not (k > 2 and abs(z - 1148) < 30):
            ball(z, t[2][i] + side * (t[3][i] + r * .15), rng.uniform(2, 6), r, r * rng.uniform(.9, 1.5), r * rng.uniform(1.0, 1.7))
        side, z = -side, z + rng.uniform(17, 34)
for z, sg, r in ((622, -1, 15), (655, 1, 17), (716, -1, 19), (745, 1, 16), (800, -1, 17), (826, 1, 15), (925, -1, 17), (950, 1, 18), (1000, -1, 14), (1012, 1, 14)):  # side chapels of the halls
    t = TUBES[3 if z < 860 else 4]
    ball(z, sg * (t[3][int((z - Z0) / STEP)] - 2), 9, r, r * 1.15, r * 1.1)
bz = float(np.interp(1148, zz, T_arr[5][:, 3])) + float(S.base(1148))
BALLS.append((float(S.centre(1148)), bz + 4.0, 1148.0, 24, 19, 27))  # the crossing: from the bridge a rider sees the other tunnel below
for q in ((384, -50, 5.5), (470, -60, 6.5), (430, 60, 6.5), (520, 50, 6.0), (560, -6, 4.5), (668, 24, 10), (742, -30, 11), (832, 36, 8), (784, -10, 8), (636, -30, 7), (948, 20, 10), (1000, -14, 9), (1104, 12, 6), (1214, -16, 6), (1236, 19, 6.5)):
    well(*q, lo=17)
for q in ((452, 1, 3.2), (700, 6, 7), (1148, 2, 5.5), (780, 44, 5), (806, -2, 6), (1052, 0, 5.5), (690, -52, 5)):
    well(*q, sun=False, lo=9)
for z0 in np.arange(338, 1270, 21.0):  # across the glacier, bent like bows
    n, bend, h_ = rng.integers(2, 4), rng.uniform(-9, 9), rng.uniform(1.6, 3.4)
    for _ in range(n):
        u0, long = rng.uniform(-84, 50), rng.uniform(26, 62)
        q = np.linspace(0, 1, 5)
        slit([(z0 + rng.uniform(-8, 8) + bend * math.sin(math.pi * t) + rng.uniform(-2.5, 2.5), u0 + long * t) for t in q], h_, rng.uniform(1.0, 3.2))
for z0, u0 in ((640, -8), (700, 6), (760, -4), (900, 5), (960, -8), (1010, 4), (1110, 6), (1190, -10)):  # and along it
    slit([(z0 + 11 * k + rng.uniform(-2, 2), u0 + rng.uniform(-6, 6)) for k in range(5)], rng.uniform(1.8, 3.2), rng.uniform(1.6, 3.2))
pillars(((634, 13, 3.0), (668, -53, 3.6), (690, 27, 2.6), (724, 56, 4.0), (752, -22, 2.8), (786, -47, 3.6), (812, 47, 3.4), (838, -36, 3.0), (614, -56, 3.2), (612, 54, 3.2), (930, -40, 3.6), (962, 36, 3.8), (992, -34, 3.0), (1016, 34, 3.0), (1030, 1, 4.2), (1272, 0, 4.2)))
for q in ((98, 0, 9.0, 4, .5), (74, 1, 5.0, 3, .5), (124, 0, 6.0, 3, .5)):  # the first choice: left or right of a broken fin
    seracs(*q[:3], n=q[3], spread=q[4])
for z, u, b in ((60, -38, 9), (66, 42, 10), (120, -46, 12), (132, 48, 11), (166, -58, 13), (163, 59, 13), (196, -56, 12), (200, 58, 13), (232, -50, 13), (262, 52, 12), (276, -52, 14), (290, 58, 13), (288, -30, 6), (292, 24, 6)):
    seracs(z, u, b)
for z, u, b in ((1300, -48, 13), (1306, 50, 13), (1334, -56, 14), (1330, 58, 13), (1376, -56, 13), (1380, 58, 14), (1398, -46, 8), (1400, 47, 8)):
    seracs(z, u, b)

FALLS = ((640, -1, 3, 11), (694, 1, 3, 13), (772, -1, 3, 12), (794, 1, 3, 10), (930, -1, 4, 12), (974, 1, 4, 13), (1004, -1, 4, 9), (424, -1, 0, 8), (486, 1, 1, 7), (452, 1, 2, 9), (1118, 1, 5, 7), (1232, -1, 5, 8))
# ---- PART ----
top_u = 64 * smooth(545, 640, zz) + 31 * (1 - smooth(545, 640, zz))
top_u = top_u - 24 * smooth(1052, 1110, zz) + 0
# ---- PART ----
ARCS, UPC, WL, BEAST, BAT = [], 2, (0, 0, 0), np.zeros((1, 1, 1), np.float32), [0] * 10
