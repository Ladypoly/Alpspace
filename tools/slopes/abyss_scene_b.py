"""Block b, open to the sky: the street of leaning ice towers, the icebergs of the lake that ran dry, the round well. Run by abyss_ice.py inside its own names."""
HOLES.append((1938.0, 2046.0, np.interp(zz, [1950, 1990, 2034], [-4, -3, -3]), np.full(NZ, 8.6), np.full(NZ, 11.5) + 2 * noise2(zz, zz * 0, 15, 5), floor_of(np.full(NZ, -3.0)), 2.2, 9))
# ---- PART ----
# the icefall: towers in a street, higher and closer the further one gets, all leaning down the mountain
for z, u, b in ((1392, -50, 12), (1386, 54, 12), (1432, -54, 15), (1440, 60, 15), (1486, -56, 17), (1492, 60, 16), (1540, -57, 18), (1548, 62, 18), (1592, -56, 18), (1600, 61, 17), (1640, -54, 16), (1652, 59, 17), (1690, -50, 15), (1700, 56, 15), (1744, -48, 12), (1750, 52, 12)):
    seracs(z, u, b, n=6)
for z, u, w, h, d, yaw, lean in ((1412, 17, 5.5, 22, 5.0, 30, -.14), (1448, -17.5, 5.6, 27, 5.5, 20, .15), (1486, 20.5, 6.5, 33, 6.0, 70, -.14), (1518, -19.5, 6.5, 36, 6.0, 45, .13), (1556, 19.5, 6.5, 34, 6.5, 100, -.15), (1590, -19.5, 7.0, 38, 6.0, 35, .14), (1626, 21.0, 6.5, 32, 6.0, 110, -.14), (1664, -18.5, 6.0, 27, 5.5, 60, .13), (1700, 17, 5.0, 20, 5.0, 15, -.12)):  # the tall ones between the lanes
    if free(z, u) > w + 5.5:
        block(z, u, w, h, d, yaw, lean)
    else:
        say("no room for a tower at", z, u, round(free(z, u), 1))
for z in np.arange(1420, 1690, 17.0):  # the trench has walls of blue ice
    for sg in (-1, 1):
        u_ = float(np.interp(z, [1410, 1480, 1560, 1630, 1690], [34, 40, 38, 40, 32])) + sg * rng.uniform(12.5, 14.5)
        block(z + rng.uniform(-4, 4), u_, rng.uniform(3.6, 5.2), rng.uniform(4.0, 8.0) if sg > 0 else rng.uniform(1.5, 4.0), rng.uniform(5.5, 8.0), rng.uniform(-14, 14), sg * rng.uniform(.04, .12), 12.0)
# the bergs: each has the groove the lake gnawed, at one height
block(1992, -3, 19, 25, 45, 8, .03, 4.0)  # the hollow one
block(1966, -41, 11, 3.2, 40, -4, .0, 4.0), block(2004, -42, 10, 4.4, 34, 9, .0, 4.0)  # what the tilted deck lies on
for z, u, w, h, d, yaw, lean in ((1818, 38, 10, 15, 13, 25, .10), (1856, -52, 13, 19, 10, 40, -.08), (1878, 52, 14, 22, 17, 70, .09), (1908, 13, 6.0, 10, 7, 15, -.12), (1936, 54, 12, 16, 18, 10, -.10), (1950, -62, 15, 24, 19, 30, .07), (2022, 56, 13, 21, 15, 55, .10), (2060, -60, 14, 20, 16, 80, -.09), (2070, 13, 7.0, 13, 8, 45, .13), (2104, 50, 13, 18, 13, 20, -.08), (2126, -52, 12, 15, 15, 65, .10), (2170, 47, 10, 13, 10, 35, .12), (2196, -46, 11, 16, 11, 10, -.10), (1786, -44, 9, 12, 9, 50, .08)):
    if free(z, u) > min(w, d) * .9 + 4.5:
        block(z, u, w, h, d, yaw, lean, 4.0)
    else:
        say("no room for a berg at", z, u, round(free(z, u), 1))
# round the well stands a crown: tall blades of ice that all lean in towards the hole the lake went down
for k, a in enumerate(np.linspace(0, 2 * math.pi, 23)[:-1]):
    z, u = 2436 + 74 * math.cos(a), 1 + 51 * math.sin(a)
    if free(z, u) > 10.5:
        block(z, u, rng.uniform(3.0, 4.2), rng.uniform(17, 30), rng.uniform(4.0, 5.5), math.degrees(a) + 90, -.24 * math.sin(a), 6.0)
for sg in (-1, 1):  # and the bed of the stream that fed it narrows between two broken jaws
    for z, u, w, h in ((2608, 34, 7, 17), (2628, 38, 8, 22), (2650, 35, 7, 19)):
        block(z, sg * u, w, h, w * 1.2, rng.uniform(0, 180), -sg * .10, 4.0)
for z, u, b in ((2300, -52, 9), (2310, 54, 10), (2372, -57, 9), (2380, 60, 10), (2440, -60, 11), (2452, 62, 11), (2512, -56, 9), (2520, 58, 10), (2580, 54, 10), (2590, -52, 10), (2630, -46, 9), (2636, 48, 9)):
    seracs(z, u, b, n=4)
FALLS = ()
# ---- PART ----
top_u = np.full(NZ, 70.0)
# ---- PART ----
ARCS, UPC, WL, BEAST, BAT = [], -1, (1768, 2215, 4.0 + 5.2), np.zeros((1, 1, 1), np.float32), [0] * 10
