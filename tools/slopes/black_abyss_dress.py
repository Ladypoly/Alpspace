"""Black Abyss: ice vaults over every tunnel, a hall as big as a cathedral over the long crack, bridges of ice, black depths. Run by slope_build.py inside its own names."""
exec(compile((ROOT / "tools/slope_caves.py").read_text(encoding="utf-8"), "slope_caves.py", "exec"))
exec(compile((ROOT / "tools/slopes/wild_kit.py").read_text(encoding="utf-8"), "wild_kit.py", "exec"))
SR = vc.S
road = {r["id"]: r for r in SR.roads}

# ---- three mouths, three tunnels ---------------------------------------------
west = Cave(318, 572, road["west"]["u"], lambda z: 11.5 + 2.5 * np.sin((z - 318) / 40), lambda z: 11.5 + 2 * np.sin((z - 318) / 33), 5.0, 3.2, 1.0, holes=((398, .55, 9, 6), (486, .44, 11, 7)), seed=11, rough=.10, ribs=.06, torn=4)
deep_ = Cave(312, 566, road["deep"]["u"], lambda z: 11.0 + 2.0 * np.sin((z - 312) / 36), lambda z: 11.5 + 2.4 * np.sin((z - 312) / 45), 5.0, 3.2, 1.0, holes=(), seed=12, rough=.11, ribs=.08, torn=4)
east = Cave(318, 572, road["east"]["u"], lambda z: 11.5 + 2.4 * np.sin((z - 300) / 38), lambda z: 11.5 + 2.2 * np.sin((z - 330) / 35), 5.0, 3.2, 1.0, holes=((432, .40, 12, 7), (520, .58, 9, 6)), seed=13, rough=.10, ribs=.06, torn=4)
for c, n in ((west, 9), (deep_, 26), (east, 9)):
    c.veins(n, .20, 1.0, lo=.2)
    c.hang(16, 3.2, .34, room=6.5, lo=.28)
for z in np.arange(330, 566, 34):
    lamp(z, float(road["deep"]["u"](z)) + 5 * (-1) ** int(z / 34), 5.5, 15, 34)
for z in np.arange(336, 560, 52):
    lamp(z, float(road["west"]["u"](z)), 7, 11, 34)
    lamp(z, float(road["east"]["u"](z)), 7, 11, 34)

# ---- the hall of the crack ---------------------------------------------------
hall = Cave(592, 852, middle, lambda z: 62 + 7 * np.sin(np.pi * (z - 592) / 260), lambda z: 34 + 15 * np.sin(np.pi * (z - 592) / 260) ** .7, 7, 5.0, 1.0, holes=((662, .56, 15, 11), (760, .42, 19, 14)), seed=21, rough=.08, ribs=.14, torn=9)
hall.veins(34, .34, 1.0, steps=12)
hall.hang(54, 12, .75, room=15, lo=.16)
for z, u, r in ((628, 14, 2.4), (690, -46, 3.0), (742, 50, 3.0), (800, -44, 2.6), (672, 52, 2.4)):
    if min(abs(u - float(f(z))) for f in WAYS) > r * 2 + 6:
        hall.pillar(z, u, r, 3)
for z in (620, 690, 760, 826):
    for u in (-30, 30):
        lamp(z, u, 14, 36, 70)

# ---- two tunnels that cross ---------------------------------------------------
twist = Cave(1016, 1226, middle, lambda z: 38 + 3 * np.sin(np.pi * (z - 1016) / 210), lambda z: 25 + 6 * np.sin(np.pi * (z - 1016) / 210), 6, 4.2, 1.0, holes=((1070, .60, 11, 9), (1170, .40, 11, 9)), seed=31, rough=.09, ribs=.12, torn=6)
twist.veins(26, .28, 1.0, steps=11)
twist.hang(30, 7, .55, room=20, lo=.2)
for z in (1046, 1118, 1190):
    lamp(z, 0, 12, 26, 60)

# ---- the black ------------------------------------------------------------------
for k, c in enumerate(vc.CRACKS):
    abyss(c, 1.0, 36, seed=40 + 7 * k)
    depth_light(c, 34 if "path" in c else 22, seed=k)
    z, u = (c["path"][1] if "path" in c else (c["z"] + c["w"] / 2, 0))
    for e in (-24, 0, 24) if "path" not in c else (0,):
        lamp(z, u + e, -9, 16, 30)
for k, d in enumerate(SR.DECKS):
    span(d, 6.5 if d["id"] == "cross" else 5.0, 1.0, 1.5, seed=60 + k)
for k, r in enumerate(COURSE["rails"]):
    if r["kind"] == "ice":
        ice_edge(r, seed=k)

# ---- crystals along every way ------------------------------------------------------
g_ = np.random.default_rng(9)
for a, b, step, big in ((60, 300, 26, 5.5), (590, 850, 17, 7.5), (930, 1010, 22, 5), (1020, 1220, 20, 5.5), (1240, 1600, 27, 6.0)):
    for z in np.arange(a, b, step):
        for sg in (-1, 1):
            z1, u = z + g_.uniform(-6, 6), sg * (float(vc.floor_w(z)) + g_.uniform(-5, 7))
            if float(vc.pit(float(vc.centre(z1)) + u, z1)) < .1:
                crystals(z1, u, big * g_.uniform(.55, 1.25), -sg * .25, seed=int(z), n=int(g_.integers(5, 10)), clear=7.5)
for z, u in ((300, -26), (302, 25), (300, -7), (301, 8), (1006, 2), (1000, 38), (1000, -40)):
    crystals(z, u, 5.5, 0, seed=int(z + u), n=9, clear=5.5)


def ground_colour(x, z, u, col, ice):
    """Blue light under every roof: the snow in there is glacier snow."""
    k = np.max([smooth(c[0] - 12, c[0] + 14, z) * (1 - smooth(c[1] - 14, c[1] + 12, z)) * smooth(c[3] + 8, c[3] - 8, np.abs(u - c[2](z))) for c in CAVES], 0)
    cold = col * np.array([.66, .88, 1.06])
    return col * (1 - k[..., None]) + cold * k[..., None]


done()
