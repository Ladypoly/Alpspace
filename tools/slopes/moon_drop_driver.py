"""The mass driver: coils round a rail that shoots riders on, power houses beside it, two loose rings along the flight, and the geysers of ice. Run by moon_drop_dress.py."""
dr = rail["driver"]
Ld = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(dr, axis=0), axis=1))])
on = lambda s: np.array([np.interp(s, Ld, dr[:, k]) for k in range(3)])
def way_of(s):
    return frame(on(min(s + 1.5, Ld[-1])) - on(max(s - 1.5, 0)))
COILS = list(np.arange(6.0, Ld[-1] - 1, 17.0))  # 5 m apart they went by five times a second: a strobe over the whole view
for a, b in zip(np.arange(0, Ld[-1] - 1, 4.0), np.append(np.arange(4.0, Ld[-1] - 1, 4.0), Ld[-1])):  # the girder under the rail
    p, q = on(a), on(b)
    R = way_of((a + b) / 2)
    g = props[chunk(p[2])]
    g.beam(p - R[:, 1] * .62, q - R[:, 1] * .62, .55, .22, "machine", PALE, bevel=0)
    for s in (-1, 1):
        g.beam(p - R[:, 1] * .28 + R[:, 0] * s * .20, q - R[:, 1] * .28 + R[:, 0] * s * .20, .09, .5, "steel", (.92, .40, .12), bevel=0)
        g.tube([p - R[:, 1] * 1.0 + R[:, 0] * s * .5, q - R[:, 1] * 1.0 + R[:, 0] * s * .5], .08, 5, "steel", ((.15, .16, .18), (.80, .55, .15))[s > 0], cap=False)
for k, s in enumerate(COILS):
    p, R = on(s), way_of(s)
    c = p + R[:, 1] * 1.3
    g = props[chunk(c[2])]
    r = 4.4
    ring_beam(g, c, R, r, .75, .95, 14, strip="machine", tint=(.95, .95, 1), scale=.8)
    for t in np.arange(6) * np.pi / 3 + np.pi / 6:  # copper windings, clamped
        d_ = R @ np.array([math.cos(t), math.sin(t), 0])
        tang = R @ np.array([-math.sin(t), math.cos(t), 0])
        g.box(c + d_ * r, (1.25, 1.1, 1.35), "machine", (.95, .55, .30), np.stack([tang, d_, np.cross(tang, d_)], 1), 0, k)
    for t in np.arange(10) * np.pi / 5:
        d_ = R @ np.array([math.cos(t), math.sin(t), 0])
        halo(c + d_ * 3.95 - R[:, 2] * .5, 1.0, CYAN, .75, (k / len(COILS)) % 1)
    f0 = rimy(c[0], c[2])
    for sd in (-1, 1):  # legs
        foot = np.array([c[0] + sd * 4.6, 0, c[2]])
        foot[1] = rimy(foot[0], foot[2]) - .6
        a = c + R @ np.array([math.cos(-.5 if sd > 0 else math.pi + .5) * r, math.sin(-.5) * r, 0])
        if a[1] - foot[1] > .8:
            g.beam(foot, a, .38, .5, "steel", GREY, bevel=0)
            g.box(foot + [0, .55, 0], (1.3, .5, 1.5), "conc", PALE, None, .05)
    if k % 2 == 0:
        LAMPS.append([*(c).round(2).tolist(), 16, 18, 0])
for z, x, rr in ((1076, -3.2, 8.0), (1091, -.9, 8.0)):  # loose rings: whoever comes off the rail flies through (5 to 8 m up), whoever stays on the snow passes below
    g0 = rimy(x, z)
    c = np.array([x, g0 + 11.0, z])
    R = frame(norm([.05, -.12, 1]))
    g = props[chunk(z)]
    ring_beam(g, c, R, rr, .8, 1.0, 20, strip="machine", tint=(.95, .95, 1), scale=.8)
    for t in np.arange(14) * np.pi / 7:
        halo(c + R @ np.array([math.cos(t) * (rr - .45), math.sin(t) * (rr - .45), -.5]), 1.3, CYAN, .75, .9)
    for sd in (-1, 1):
        ft = np.array([c[0] + sd * (rr + 3.0), 0, z])
        ft[1] = rimy(ft[0], z) - .8
        truss(g, ft, c + R[:, 0] * sd * rr, .9, tint=PALE)
for z, u, yw in ((984, -31, 10), (1012, -30, 4), (1040, -29, 8)):  # power houses, thick cables to the coils
    p = X3(z, u, 0)
    g, R = props[chunk(z)], rot_y(yw)
    g.box(p + [0, .2, 0], (7.4, 1.6, 9.4), "conc", PALE, R, .1)
    g.box(p + [0, 2.6, 0], (5.6, 3.6, 7.6), "machine", GREY, R, .15, int(z))
    g.soft_slab(p + [0, 4.4, 0], (5.8, .55, 7.8), R, (3, 5), .3, seed=int(z))
    for q in (-2.2, 0, 2.2):  # insulators
        c = p + R @ np.array([1.6, 4.7, q])
        g.lathe([(.12, 0)] + [(.38 if e % 2 else .16, .22 * e) for e in range(1, 9)] + [(.05, 2.0)], c, 7, "steel", (.62, .30, .20))
        halo(c + [0, 2.1, 0], 1.3, (.5, .8, 1), .25)
        e = on(np.interp(z + q, dr[:, 2], Ld)) + [-3.6, 2.8, 0]
        t = np.linspace(0, 1, 9)[:, None]
        g.tube(c + [0, 1.9, 0] + (e - c - [0, 1.9, 0]) * t - np.array([0, 2.4, 0]) * (4 * t * (1 - t)), .07, 4, "steel", DARK, cap=False)
    face = [p + R @ np.array([2.86, y, x]) for x, y in ((-1.2, 1.4), (1.2, 1.4), (1.2, 3.4), (-1.2, 3.4))]
    pic(g, face, R[:, 0], 768, 1024, 1)
    walls[chunk(z)].box(p + [0, 2, 0], (6.6, 6, 8.6), "stone", (1, 1, 1), R, 0)
    busy.append((p[0], p[2], 8))

# ---- geysers: vents of blue ice; they throw one higher -------------------------------------------
GEYSERS = [(996, 19), (1022, 7), (1048, 20), (1074, 6), (1100, 21), (1030, 38), (1086, 40), (1118, 34)]
for k, (z, u) in enumerate(GEYSERS):
    p = X3(z, u, 0)
    r = 2.6 if abs(u) < 30 else 3.6
    n = 18
    P = np.zeros((6, n + 1, 3))
    for i, (q, h) in enumerate(((r * 1.9, -.15), (r * 1.45, .10), (r * 1.1, .30), (r * .85, .32), (r * .62, .05), (r * .40, -1.6))):
        for j in range(n + 1):
            a = (j % n) / n * 2 * np.pi
            w = q * (1 + .10 * math.sin(3 * a + k) + .06 * math.sin(7 * a + 2 * k))
            x, zz_ = p[0] + math.cos(a) * w, p[2] + math.sin(a) * w
            P[i, j] = [x, rimy(x, zz_) + h, zz_]
    v, f = sheet(P)
    stone(v, toward(v, f, UP), 1.0, np.repeat([.95, .9, .8, .6, .35, .1], n + 1), hard=False, angle=60)
    halo(p + [0, .8, 0], r * 2.6, (.25, .85, 1.0))
    s0 = k * .37 % 1
    many = 16 if abs(u) < 30 else 12
    for e in range(many):
        geyser(p + [r_.uniform(-.5, .5), 0, r_.uniform(-.5, .5)], r_.uniform(1.6, 3.0) * r / 2.6, r_.uniform(13, 19), (.80, .93, 1.0), seed=(e + .5) / many * .98)
    vapour(p, 4.5, 14, (.55, .85, 1.0), seed=s0)
    LAMPS.append([*(p + [0, 1.5, 0]).round(2).tolist(), 14, 16, 0])
