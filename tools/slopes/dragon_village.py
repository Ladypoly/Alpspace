"""The Watchers: the village that lives off the legend. Steep shingled houses of dark staves with a dragon's head on every gable, a church of many roofs at the end of the run-out,
and the gate riders cross, carved out of two of the dragon's own tusks. Run by dragon_rest_dress.py."""
F_ = vc.FINISH
r_v = np.random.default_rng(9)


def gable_roof(g, o, R, y0, L, W, rise, over=.9, ends_=.9, sweep=1.28, snow=.75, tint=(1, 1, 1), seed=0, heads=.62, wall=None):
    """A steep roof that swings out at the eaves. o, R: middle and axes (ridge along local z). snow: how much of it lies under snow, from the ridge down."""
    rr = np.random.default_rng(seed + 11)
    P = lambda a, y, c: o + R @ np.array([a, y, c], float)
    t = np.array([-over / (W / 2), 0, .28, .60, 1.0])  # 0 at the wall, 1 at the ridge
    prof = [((1 - q) * W / 2, y0 + rise * (max(q, 0) ** sweep) + (q * rise * .34 if q < 0 else 0)) for q in t]
    c0, c1 = -L / 2 - ends_, L / 2 + ends_
    lift = lambda c: .16 * (2 * c / (c1 - c0)) ** 2 * rise * .22  # the ridge rises to both ends
    cs = np.linspace(c0, c1, 4)
    for s in (-1, 1):
        for (a0, h0), (a1, h1), q1 in zip(prof[:-1], prof[1:], t[1:]):
            for ca, cb in zip(cs[:-1], cs[1:]):
                la, lb = lift(ca), lift(cb)
                f = [P(s * a0, h0 + la * .4, ca), P(s * a0, h0 + lb * .4, cb), P(s * a1, h1 + lb * (q1 if q1 > 0 else .4), cb), P(s * a1, h1 + la * (q1 if q1 > 0 else .4), ca)]
                turn_to(g, f, R @ np.array([s * rise, W / 2, 0]), "roof", tint, f[1] - f[0], (ca * .11, 0))
        for (a0, h0), (a1, h1) in zip(prof[:2], prof[1:3]):  # what is seen from below
            f = [P(s * a0, h0 - .12, c0), P(s * a0, h0 - .12, c1), P(s * a1, h1 - .12, c1), P(s * a1, h1 - .12, c0)]
            turn_to(g, f, R @ np.array([-s * .2, -1.0, 0]), "siding", (.7, .65, .65), f[3] - f[0])
        a0, h0 = prof[0]
        f = [P(s * a0, h0 - .14, c0), P(s * a0, h0 - .14, c1), P(s * a0, h0 + .06, c1), P(s * a0, h0 + .06, c0)]
        turn_to(g, f, R @ np.array([s, 0, 0]), "beam", (.8, .7, .65))
        for e, c in ((-1, c0), (1, c1)):  # carved boards along the gable
            for (a0, h0), (a1, h1), q0, q1 in zip(prof[:-1], prof[1:], t[:-1], t[1:]):
                l0, l1 = lift(c) * max(q0, .4), lift(c) * max(q1, .4)
                f = [P(s * a0, h0 - .34 + l0, c + e * .04), P(s * a1, h1 - .44 + l1, c + e * .04), P(s * a1, h1 + .10 + l1, c + e * .04), P(s * a0, h0 + .10 + l0, c + e * .04)]
                turn_to(g, f, R @ np.array([0, 0, e]), "steel", (1, 1, 1), f[1] - f[0], (0, 0))
                turn_to(g, [q - R @ np.array([0, 0, e * .14]) for q in f], R @ np.array([0, 0, -e]), "beam", (.5, .42, .4), f[1] - f[0])
                turn_to(g, [f[3], f[2], f[2] - R @ np.array([0, 0, e * .3]), f[3] - R @ np.array([0, 0, e * .3])], R @ np.array([s * rise, W / 2, 0]), "snow" if q0 > .2 and snow else "beam", (1, 1, 1))
    if snow:  # one quilt over the ridge, its lower edge comes and goes
        n = max(4, int(L / 1.7))
        cz = np.linspace(c0 + .10, c1 - .10, n + 1)
        thick = .34 * min(1, W / 6)
        def on(q, s, c, up):
            a, h = np.interp(q, t, [p_[0] for p_ in prof]), np.interp(q, t, [p_[1] for p_ in prof])
            return P(s * a, h + up + lift(c) * np.interp(q, [0, 1], [.4, 1]), c)
        for s in (-1, 1):
            low_ = np.clip(1 - snow + .13 * noise(cz * 1.0, cz * 0 + s * 5 + seed, 2.6, seed) + rr.uniform(-.05, .05, n + 1), -.10, .8)
            rows = [np.array([on(l_ + (1 - l_) * k, s, c, thick * (.75 + .35 * k) * (.35 if j_ in (0, n) else 1) + .02) for j_, (c, l_) in enumerate(zip(cz, low_))]) for k in (.0, .10, .5, 1.0)]
            rows[0] = np.array([on(l_ - .035, s, c, .03) for c, l_ in zip(cz, low_)])
            for A, B2 in zip(rows[:-1], rows[1:]):
                for j in range(n):
                    turn_to(g, [A[j], A[j + 1], B2[j + 1], B2[j]], R @ np.array([s * rise, W / 2, 0]), "snow", (1, 1, 1), A[j + 1] - A[j], (seed * .13, .2))
            for j in (0, n):
                e = -1 if j == 0 else 1
                q = [r_[j] for r_ in rows]
                turn_to(g, [q[0], q[1], q[2], q[3], on(1.0, s, cz[j], 0), on(max(low_[j], 0), s, cz[j], 0)], R @ np.array([0, 0, e]), "snow", (.95, .97, 1))
    if heads:
        for e, c in ((-1, c0), (1, c1)):
            carve(g, P(0, prof[-1][1] + lift(c) + .10, c + e * .25), frame(R @ np.array([0, .10, e])), heads * 1.05)
    return prof[-1][1] + lift(c1)


def walls_(g, w, o, R, y0, y1, L, W, strip="siding", tint=(1, 1, 1), posts=.17, gable=0.0, sweep=1.28, solid_=True):
    """Four walls of staves between round corner posts, and the gables above them."""
    P = lambda a, y, c: o + R @ np.array([a, y, c], float)
    for (a0, c0), (a1, c1), n in (((-W / 2, -L / 2), (W / 2, -L / 2), (0, 0, -1)), ((W / 2, -L / 2), (W / 2, L / 2), (1, 0, 0)), ((W / 2, L / 2), (-W / 2, L / 2), (0, 0, 1)), ((-W / 2, L / 2), (-W / 2, -L / 2), (-1, 0, 0))):
        f = [P(a0, y0, c0), P(a1, y0, c1), P(a1, y1, c1), P(a0, y1, c0)]
        turn_to(g, f, R @ np.array(n, float), strip, tint, np.array([0, 1.0, 0]) if strip == "siding" else f[1] - f[0])
        if solid_:
            turn_to(w, f, R @ np.array(n, float), "stone")
        if posts:
            g.tube([P(a0, y0 - .2, c0), P(a0, y1 + .1, c0)], posts, 6, "beam", (.95, .8, .7), cap=False)
            for y in (y0 + .1, y1 - .12):
                g.beam(P(a0, y, c0) + R @ np.array(n, float) * .05, P(a1, y, c1) + R @ np.array(n, float) * .05, .16, .22, "beam", (.9, .75, .65), bevel=0)
    if gable:
        for e in (-1, 1):
            k = np.linspace(0, 1, 5)
            pts = [P(-(1 - q) * W / 2, y1 + gable * q ** sweep, e * L / 2) for q in k] + [P((1 - q) * W / 2, y1 + gable * q ** sweep, e * L / 2) for q in k[-2::-1]]
            turn_to(g, pts, R @ np.array([0, 0, e]), strip, tint, np.array([0, 1.0, 0]) if strip == "siding" else None)


def window(g, o, R, a, y, c, n, w=1.05, h=1.4, lit=True):
    """A pointed window with its frame, on the wall that looks along n."""
    P = o + R @ np.array([a, y, c], float)
    n = R @ np.array(n, float)
    s = np.cross((0, 1.0, 0), n)
    q = [P + s * (x * w / 2) + np.array([0, v * h, 0]) + n * .05 for x, v in ((-1, 0), (1, 0), (1, 1), (-1, 1))]
    show(g, q, n, 0 if lit else 1)
    for x in (-1, 1):
        g.beam(P + s * x * w * .54 + n * .06 - [0, .08, 0], P + s * x * w * .54 + n * .06 + [0, h + .05, 0], .13, .16, "beam", (1, .85, .72), up=n, bevel=0)
    g.beam(P - s * w * .66 + n * .10 + [0, h + .08, 0], P + s * w * .66 + n * .10 + [0, h + .08, 0], .22, .15, "beam", (1, .85, .72), bevel=0)
    g.beam(P - s * w * .62 + n * .12 - [0, .07, 0], P + s * w * .62 + n * .12 - [0, .07, 0], .26, .10, "snow", (1, 1, 1), bevel=0)


def door(g, o, R, a, y, c, n, w=1.5, h=2.5):
    P = o + R @ np.array([a, y, c], float)
    n = R @ np.array(n, float)
    s = np.cross((0, 1.0, 0), n)
    f = [P - s * w / 2 + n * .05, P + s * w / 2 + n * .05, P + s * w / 2 + n * .05 + [0, h, 0], P - s * w / 2 + n * .05 + [0, h, 0]]
    turn_to(g, f, n, "siding", (1.5, 1.0, .85), np.array([0, 1.0, 0]))
    for x in (-1, 1):  # tall carved jambs
        q = P + s * x * (w / 2 + .24) + n * .10
        f = [q - s * .25, q + s * .25, q + s * .25 + [0, h + .5, 0], q - s * .25 + [0, h + .5, 0]]
        turn_to(g, f, n, "steel", (1, 1, 1), np.array([0, 1.0, 0]))
    f = [P - s * (w / 2 + .5) + n * .11 + [0, h, 0], P + s * (w / 2 + .5) + n * .11 + [0, h, 0], P + s * (w / 2 + .5) + n * .11 + [0, h + .55, 0], P - s * (w / 2 + .5) + n * .11 + [0, h + .55, 0]]
    turn_to(g, f, n, "steel", (1, 1, 1), s)
    g.box(P + n * .55 - [0, .12, 0], (w + 1.0, .24, 1.1), "stone", (.95, .95, 1), frame(n), .05)


def house(z, u, yaw, L=9.0, W=6.6, up=3.0, rise=5.2, seed=0, porch=True, banner=True):
    """A family's house: a foot of stone set into the slope, staves, a steep roof, light behind horn panes."""
    x = float(vc.centre(z)) + u
    R, g, w = rot_y(yaw), props[chunk(z)], walls[chunk(z)]
    rr = np.random.default_rng(seed + 400)
    C = [np.array([x, 0, z]) + R @ np.array([a * W / 2, 0, c * L / 2]) for a in (-1, 0, 1) for c in (-1, 0, 1)]
    h = [gy(q[0], q[2]) for q in C]
    y = float(np.max(h) * .55 + np.mean(h) * .45 + .5)
    o = np.array([x, y, z])
    foot_ = min(h) - y - .8
    walls_(g, w, o, R, foot_, .0, L + .5, W + .5, "stone", (.95, .95, 1.02), 0)
    k = [o + R @ np.array([a * (W / 2 + .25), 0, c * (L / 2 + .25)]) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    turn_to(g, k, (0, 1, 0), "stone", (.95, .95, 1.02))
    walls_(g, w, o, R, 0, up, L, W, gable=rise)
    top_ = gable_roof(g, o, R, up, L, W, rise, seed=seed, snow=rr.uniform(.62, .95), heads=.62)
    walls[chunk(z)].poly([o + R @ np.array([a, q, c]) for a, q, c in ((-W / 2 - .8, up, -L / 2), (-W / 2 - .8, up, L / 2), (0, up + rise, L / 2), (0, up + rise, -L / 2))], "stone")
    walls[chunk(z)].poly([o + R @ np.array([a, q, c]) for a, q, c in ((0, up + rise, -L / 2), (0, up + rise, L / 2), (W / 2 + .8, up, L / 2), (W / 2 + .8, up, -L / 2))], "stone")
    e = -1  # the front: the gable that looks down local -z
    door(g, o, R, -W * .22, 0, -L / 2, (0, 0, -1), 1.3, 2.2)
    window(g, o, R, W * .22, .8, -L / 2, (0, 0, -1))
    window(g, o, R, 0, up + .55, -L / 2, (0, 0, -1), .95, 1.3)
    for s in (-1, 1):
        for c in (-.24, .24):
            window(g, o, R, s * W / 2, .85, c * L, (s, 0, 0), 1.0, 1.25, rr.random() < .8)
    if porch:  # a gallery across the gable
        ya = up + .1
        for a in (-1, 1):
            g.beam(o + R @ np.array([a * W * .44, ya - 1.0, -L / 2]), o + R @ np.array([a * W * .44, ya - .05, -L / 2 - .85]), .14, .16, "beam", STAIN[0], bevel=0)
        turn_to(g, [o + R @ np.array(q) for q in ((-W * .5, ya, -L / 2 - .95), (W * .5, ya, -L / 2 - .95), (W * .5, ya, -L / 2), (-W * .5, ya, -L / 2))], (0, 1, 0), "snow")
        turn_to(g, [o + R @ np.array(q) for q in ((-W * .5, ya - .12, -L / 2 - .95), (W * .5, ya - .12, -L / 2 - .95), (W * .5, ya - .12, -L / 2), (-W * .5, ya - .12, -L / 2))], (0, -1, 0), "siding", (.7, .65, .65))
        for off, n in ((-.97, -1), (-.90, 1)):
            turn_to(g, [o + R @ np.array(q) for q in ((-W * .5, ya - .12, -L / 2 + off), (W * .5, ya - .12, -L / 2 + off), (W * .5, ya + .42, -L / 2 + off), (-W * .5, ya + .42, -L / 2 + off))], R @ np.array([0, 0, n]), "steel", (1, 1, 1))
        g.beam(o + R @ np.array([-W * .52, ya + .82, -L / 2 - .93]), o + R @ np.array([W * .52, ya + .82, -L / 2 - .93]), .11, .11, "beam", STAIN[0], bevel=0)
        for a in np.linspace(-.5, .5, 7):
            g.beam(o + R @ np.array([a * W, ya + .4, -L / 2 - .93]), o + R @ np.array([a * W, ya + .82, -L / 2 - .93]), .07, .07, "beam", STAIN[0], bevel=0)
        for a in np.linspace(-.42, .42, 5):
            icicles([o + R @ np.array([a * W, ya - .1, -L / 2 - .9]), o + R @ np.array([a * W + .8, ya - .1, -L / 2 - .9])], 1, .5, seed + int(a * 9))
    c = o + R @ np.array([W * .20, up + rise * .55, L * .22])  # chimney
    g.box(c + [0, rise * .30, 0], (.95, rise * .85, .95), "stone", (.9, .9, .95), R, .06)
    g.box(c + [0, rise * .74, 0], (1.2, .16, 1.2), "stone", (.8, .8, .85), R, .04), g.soft_slab(c + [0, rise * .74 + .08, 0], (1.1, .22, 1.1), R, (2, 2), .1, seed=seed)
    SMOKE.append((c + [0, rise * .80, 0]).round(2).tolist())
    lantern(o + R @ np.array([-W * .22 + 1.35, 2.5, -L / 2 - .45]), .9, seed % 2 == 0, 9, 15, yaw)
    if banner:
        a, b_ = o + R @ np.array([W * .44, up - .15, -L / 2 - 1.02]), o + R @ np.array([W * .12, up - .15, -L / 2 - 1.02])
        hung(g, a + [0, .1, 0], b_ + [0, .1, 0], 2.7, float(np.linalg.norm(a - b_)), wind=(0, 0, 0))
    for s in (-1, 1):  # snow against the walls
        c0_, c1_ = o + R @ np.array([s * (W / 2 + .28), 0, -L / 2 - .2]), o + R @ np.array([s * (W / 2 + .28), 0, L / 2 + .2])
        bank(g, c0_, c1_, R @ np.array([s, 0, 0.0]), .85, 1.9, seed + s + 5)
    LAMPS.append([*(o + R @ np.array([W * .1, 1.8, -L / 2 - 2.4])).round(2).tolist(), 15, 20, 2])
    busy.append((x, z, max(L, W) * .75))
    return o


SMOKE = []
for k, (z, u, yaw, L, W, up, rise) in enumerate(((q_[0] + vc.K, *q_[1:]) for q_ in ((1470, -57, 72, 9, 6.6, 3.0, 5.4), (1498, 57, -80, 9.5, 6.8, 3.2, 5.8), (1532, -62, 84, 11, 7.4, 3.4, 6.4), (1530, 66, -66, 8.4, 6.2, 2.9, 5.0), (1566, 59, -88, 10, 7.0, 3.2, 6.0), (1580, -57, 100, 8.6, 6.4, 3.0, 5.2),
                                                  (1612, -63, 78, 11, 7.4, 3.6, 6.6), (1608, 63, -98, 9.4, 6.8, 3.2, 5.6), (1674, -44, 66, 9.6, 6.8, 3.2, 5.8), (1672, 46, -72, 10, 7.0, 3.3, 6.0), (1706, -48, 44, 9.0, 6.6, 3.0, 5.4), (1712, 49, -48, 9.4, 6.6, 3.1, 5.6)))):
    house(z, u, yaw, L, W, up, rise, seed=k, porch=k % 3 != 2, banner=k % 2 == 0)


def church(z, u, yaw):
    """The church of many roofs: a covered walk round the foot of it, a high nave with two arms, a ridge turret, a needle on top, and a dragon looking out from every gable."""
    x = float(vc.centre(z)) + u
    R, g, w = rot_y(yaw), props[chunk(z)], walls[chunk(z)]
    y = max(gy(x + a, z + b_) for a in (-9, 0, 9) for b_ in (-10, 0, 10)) + .9
    o = np.array([x, y, z])
    P = lambda a, q, c: o + R @ np.array([a, q, c], float)
    walls_(g, w, o, R, -5.0, 0, 21, 15.5, "stone", (.95, .95, 1.02), 0)
    turn_to(g, [P(a, 0, c) for a, c in ((-7.75, -10.5), (7.75, -10.5), (7.75, 10.5), (-7.75, 10.5))], (0, 1, 0), "stone")
    # the walk: low wall, posts with little arches, a skirt of roof all round
    La, Wa, Li, Wi = 20.0, 14.5, 15.0, 9.2
    walls_(g, w, o, R, 0, 1.25, La, Wa, "siding", (1, 1, 1), 0)
    walls_(g, w, o, R, 0, 9.2, Li, Wi, "siding", (1.1, 1.05, 1.0), .24, gable=7.2)
    for (a0, c0), (a1, c1), n, m in (((-Wa / 2, -La / 2), (Wa / 2, -La / 2), (0, 0, -1), 8), ((Wa / 2, -La / 2), (Wa / 2, La / 2), (1, 0, 0), 10), ((Wa / 2, La / 2), (-Wa / 2, La / 2), (0, 0, 1), 8), ((-Wa / 2, La / 2), (-Wa / 2, -La / 2), (-1, 0, 0), 10)):
        for k in range(m + 1):
            a, c = a0 + (a1 - a0) * k / m, c0 + (c1 - c0) * k / m
            g.tube([P(a, 1.2, c), P(a, 3.1, c)], .12, 6, "beam", (1, .85, .72), cap=False)
            if k < m:
                a2, c2 = a0 + (a1 - a0) * (k + 1) / m, c0 + (c1 - c0) * (k + 1) / m
                for q0, q1, y0_, y1_ in ((0, .5, 2.45, 2.95), (1, .5, 2.45, 2.95)):
                    g.beam(P(a + (a2 - a) * q0, y0_, c + (c2 - c) * q0), P(a + (a2 - a) * q1, y1_, c + (c2 - c) * q1), .10, .16, "beam", (.95, .8, .7), bevel=0)
        g.beam(P(a0, 3.15, c0), P(a1, 3.15, c1), .24, .26, "beam", (.95, .8, .7), bevel=0), g.beam(P(a0, 1.3, c0), P(a1, 1.3, c1), .30, .14, "steel", (1, 1, 1), bevel=0)
        ov, nn = .9, np.array(n, float)
        for (k0, h0), (k1, h1) in zip(((-.33, 2.85), (0, 3.25), (.45, 4.25)), ((0, 3.25), (.45, 4.25), (1, 6.0))):  # skirt, swinging out
            f_ = lambda k: (Wi / 2 + (Wa / 2 - Wi / 2) * (1 - k), Li / 2 + (La / 2 - Li / 2) * (1 - k))
            (A0, C0), (A1, C1) = f_(k0), f_(k1)
            sg = lambda a, c, A, C: P(np.sign(a) * A, 0, np.sign(c) * C) - o
            q = [o + sg(a0, c0, A0, C0) + [0, h0, 0], o + sg(a1, c1, A0, C0) + [0, h0, 0], o + sg(a1, c1, A1, C1) + [0, h1, 0], o + sg(a0, c0, A1, C1) + [0, h1, 0]]
            turn_to(g, q, R @ nn + [0, 1.0, 0], "roof", (1, 1, 1), q[1] - q[0]), turn_to(g, [v - [0, .14, 0] for v in q], -(R @ nn) - [0, 1.0, 0], "siding", (.6, .55, .55), q[3] - q[0])
            if k0 >= 0:
                s0 = [q[0] + [0, .26 if k0 else .10, 0], q[1] + [0, .26 if k0 else .10, 0], q[2] + [0, .26, 0], q[3] + [0, .26, 0]]
                turn_to(g, s0, R @ nn + [0, 1.0, 0], "snow", (1, 1, 1), s0[1] - s0[0])
        for k in range(1, m, 2):  # light in the high wall
            a, c = (a0 + (a1 - a0) * k / m) * Wi / Wa, (c0 + (c1 - c0) * k / m) * Li / La
            window(g, o, R, a, 6.6, c, n, .85, 1.5)
    gable_roof(g, o, R, 9.2, Li, Wi, 7.6, over=1.0, ends_=1.1, seed=70, snow=.80, heads=1.15)
    # two arms
    for s in (-1, 1):
        R2 = R @ rot_y(90 * s)
        o2 = P(s * 5.4, 0, 0)
        walls_(g, w, o2, R2, 3.6, 8.6, 5.4, 5.4, "siding", (1.1, 1.05, 1.0), .18, gable=4.6)
        gable_roof(g, o2, R2, 8.6, 5.4, 5.4, 4.9, over=.8, ends_=.8, seed=71 + s, snow=.8, heads=.85)
        window(g, o2, R2, 0, 6.4, 2.7, (0, 0, 1), 1.3, 2.0)
    # the turret on the ridge, stage on stage
    y1 = 15.2
    for k, (wd, hi, rs) in enumerate(((5.0, 3.4, 3.6), (3.5, 2.9, 2.9), (2.3, 2.4, 0))):
        walls_(g, w, o, R, y1, y1 + hi, wd, wd, "siding", (1.1, 1.05, 1.0), .16, solid_=False)
        for n in ((0, 0, -1), (1, 0, 0), (0, 0, 1), (-1, 0, 0)):
            window(g, o, R, n[0] * wd / 2, y1 + hi - 1.75, n[2] * wd / 2, n, .8, 1.3)
        if rs:
            for t0, t1, h0, h1 in ((1.45, 1.0, -.45, .10), (1.0, .55, .10, rs * .55), (.55, .30, rs * .55, rs)):
                for n in ((0, 0, -1), (1, 0, 0), (0, 0, 1), (-1, 0, 0)):
                    sd = np.array([n[2], 0, -n[0]])
                    n_ = np.array(n, float)
                    q = [n_ * wd / 2 * t0 - sd * wd / 2 * t0, n_ * wd / 2 * t0 + sd * wd / 2 * t0, n_ * wd / 2 * t1 + sd * wd / 2 * t1, n_ * wd / 2 * t1 - sd * wd / 2 * t1]
                    q = [P(*(v + [0, y1 + hi + h, 0])) for v, h in zip(q, (h0, h0, h1, h1))]
                    turn_to(g, q, R @ n_ + [0, .5, 0], "roof", (1, 1, 1), q[1] - q[0])
                    if t0 <= 1:
                        turn_to(g, [v + R @ n_ * .10 + [0, .16, 0] for v in q], R @ n_ + [0, .5, 0], "snow", (1, 1, 1), q[1] - q[0])
            for n in ((0, 0, -1), (1, 0, 0), (0, 0, 1), (-1, 0, 0)):
                carve(g, P(n[0] * wd * .58, y1 + hi + .55, n[2] * wd * .58), frame(R @ np.array([n[0], .05, n[2]])), .52)
        y1 += hi + rs * .72
    s_ = np.array([1.55, 1.05, .62, .30, .05])
    hs = np.array([-.35, .9, 3.6, 7.2, 11.4])
    for k in range(4):
        for j in range(8):
            a0, a1 = (j + .5) * np.pi / 4, (j + 1.5) * np.pi / 4
            q = [P(math.cos(a) * s_[i] * 1.15, y1 + hs[i], math.sin(a) * s_[i] * 1.15) for a, i in ((a0, k), (a1, k), (a1, k + 1), (a0, k + 1))]
            turn_to(g, q, R @ np.array([math.cos((a0 + a1) / 2), .25, math.sin((a0 + a1) / 2)]), "roof", (.95, .95, 1), q[1] - q[0])
    g.lathe([(.05, y1 + 11.2), (.30, y1 + 11.6), (.05, y1 + 12.0), (.04, y1 + 13.0)], o, 7, "steel", (1.2, 1.1, .9))
    carve(g, P(0, y1 + 12.6, 0), frame(R @ np.array([.8, 0, -.6])), .85, (1.3, 1.0, .5), strip="steel")
    # the door, with a porch of its own that looks up the run
    F0 = -La / 2 - 3.6  # its own stone foot, and broad worn steps down into the snow
    walls_(g, w, P(0, 0, F0 + 1.8), R, -5.0, -.02, 3.6, 6.4, "stone", (.95, .95, 1.02), 0)
    turn_to(g, [P(-3.2, -.02, F0), P(3.2, -.02, F0), P(3.2, -.02, F0 + 3.6), P(-3.2, -.02, F0 + 3.6)], (0, 1, 0), "stone")
    for k in range(9):
        y0_, c_, hw = -.02 - .30 * k, F0 - .55 * k, 3.0 + .10 * k + .07 * math.sin(k * 2.3)
        turn_to(g, [P(-hw, y0_ - .30, c_ - .55), P(hw, y0_ - .30, c_ - .55), P(hw, y0_ - .27, c_ + .02), P(-hw, y0_ - .27, c_ + .02)], (0, 1, 0), "stone", (1.05, 1.05, 1.1))
        turn_to(g, [P(-hw, y0_ - .30, c_), P(hw, y0_ - .30, c_), P(hw, y0_, c_), P(-hw, y0_, c_)], R @ np.array([0, 0, -1.0]), "stone", (.8, .8, .9))
        for q_ in (-1, 1):
            turn_to(g, [P(q_ * hw, y0_ - .9, c_), P(q_ * hw, y0_ - .9, c_ - .55), P(q_ * hw, y0_ - .30, c_ - .55), P(q_ * hw, y0_ - .28, c_)], R @ np.array([q_, 0, 0.0]), "stone", (.85, .85, .95))
    turn_to(w, [P(-3.2, 0, F0), P(3.2, 0, F0), P(3.2, -2.72, F0 - 4.95), P(-3.2, -2.72, F0 - 4.95)], (0, 1, 0), "stone")
    walls_(g, w, P(0, 0, -La / 2 - 1.0), R, 0, 3.6, 3.0, 4.4, "siding", (1.1, 1.05, 1.0), .2, gable=3.6)
    gable_roof(g, P(0, 0, -La / 2 - 1.0), R, 3.6, 3.0, 4.4, 4.0, over=.8, ends_=.9, seed=77, snow=.78, heads=.95)
    door(g, o, R, 0, 0, -La / 2 - 2.5, (0, 0, -1), 2.0, 3.0)
    window(g, o, R, 0, 4.1, -La / 2 - 2.5, (0, 0, -1), 1.1, 1.6)
    for s in (-1, 1):
        lantern(P(s * 2.0, 3.1, -La / 2 - 3.2), 1.3, True, 13, 20, yaw)
        a = P(s * 5.6, 8.4, -Li / 2 - .15)
        hung(g, P(s * 2.78, 9.0, -Li / 2 - .16), P(s * 1.82, 9.0, -Li / 2 - .16), 2.7, .96, wind=(0, 0, 0))
        LAMPS.append([*P(s * 10.5, 4.0, -2).round(2).tolist(), 15, 24, 2])
    LAMPS.append([*P(0, 4.0, -La / 2 - 6).round(2).tolist(), 22, 28, 2])
    for (a0, c0), (a1, c1), n_ in (((-7.85, -10.4), (-7.85, 10.4), (-1, 0, 0)), ((7.85, -10.4), (7.85, 10.4), (1, 0, 0)), ((-7.7, -10.6), (-3.6, -10.6), (0, 0, -1)), ((3.6, -10.6), (7.7, -10.6), (0, 0, -1)), ((-7.7, 10.6), (7.7, 10.6), (0, 0, 1))):
        bank(g, P(a0, 0, c0), P(a1, 0, c1), R @ np.array(n_, float), .9, 2.2, int(abs(a0 * 3) + c1 + 20))
    busy.append((x, z, 17))
    return o


CHURCH = church(1737.0 + vc.K, 12.0, 8.0)

# ---- the gate ------------------------------------------------------------------------------------------
gz = props[chunk(F_)]
G_ = lambda u, up, dz=0.0: DB.X(F_ + dz, u, up)
beam_ = [G_(u, 12.1 + .9 * (1 - (u / 14.5) ** 2), .3) for u in np.linspace(-14.5, 14.5, 11)]
for a, b_ in zip(beam_[:-1], beam_[1:]):  # a carved yard between the two necks, and what hangs from it
    d_ = (b_ - a) / np.linalg.norm(b_ - a)
    for n in (-1, 1):
        f = [a + [0, -.55, n * .22], b_ + [0, -.55, n * .22], b_ + [0, .45, n * .22], a + [0, .45, n * .22]]
        turn_to(gz, f, (0, 0, n), "steel", (1, 1, 1), d_)
    turn_to(gz, [a + [0, -.55, -.22], b_ + [0, -.55, -.22], b_ + [0, -.55, .22], a + [0, -.55, .22]], (0, -1, 0), "beam", (.6, .5, .45))
    s0, s1 = a + [0, .45, 0], b_ + [0, .45, 0]
    for q0, q1, h0, h1 in ((-.26, -.12, 0, .26), (-.12, .12, .26, .26), (.12, .26, .26, 0)):
        turn_to(gz, [s0 + [0, h0, q0], s1 + [0, h0, q0], s1 + [0, h1, q1], s0 + [0, h1, q1]], (0, 1, 0), "snow")
icicles([q + [0, -.55, -.1] for q in beam_], 26, .8, 3)
for k in range(12):  # the finish: a chequered cloth
    u0, u1 = -8.4 + k * 1.4, -8.4 + (k + 1) * 1.4
    y_ = lambda u: 11.5 + .9 * (1 - (u / 14.5) ** 2)
    q = [G_(u0, y_(u0) - 1.5, .3), G_(u1, y_(u1) - 1.5, .3), G_(u1, y_(u1), .3), G_(u0, y_(u0), .3)]
    show(gz, q, (0, 0, -1), 2), show(gz, [p + [0, 0, .06] for p in q], (0, 0, 1), 2)
for s in (-1, 1):
    hung(gz, G_(s * 9.0, 11.9, .3), G_(s * 11.6, 11.7, .3), 5.6, 2.6, wind=(0, 0, .3))
    lantern(G_(s * 13.2, 11.0, .3), 1.9, True, 22, 26)
    p = X3(F_ + .8, s * 20.2, -.3)  # its foot: a ring of stones
    for k in range(9):
        a = k * .7
        gz.box(p + [math.cos(a) * 2.3, .25 + .2 * math.sin(k * 2.1), math.sin(a) * 2.3], (1.3, 1.1, 1.0), "stone", (.95, .95, 1), turned(-math.degrees(a) + 90, r_v.uniform(-12, 12), r_v.uniform(-12, 12)), .12)
    busy.append((p[0], F_, 5))
    walls[chunk(F_)].box(G_(s * 20.3, 4, .5), (3.2, 12, 3.2), "stone", (1, 1, 1), None, 0)

# ---- lamps on lines across the run-out, posts beside it --------------------------------------------------
for k, z in enumerate(vc.K + q for q in (1546, 1574, 1602, 1630, 1668, 1696)):
    for s in (-1, 1):
        u = s * (39 if z < F_ else 32)
        if not near_way(z, u, 12):
            pole(z, u, 7.2, True, True)
for (za, ua), (zb, ub), n in (((1664, -34), (1664, 34), 13), ((1690, -36), (1690, 36), 13), ((1664, -34), (1712, -14), 9), ((1664, 34), (1712, 30), 9)):
    za, zb = za + vc.K, zb + vc.K
    A, B2 = X3(za, ua, 8.6), X3(zb, ub, 8.2)
    for q in (A, B2):
        props[chunk(q[2])].tube([[q[0], gy(q[0], q[2]) - .8, q[2]], q + [0, .5, 0]], [.20, .12], 6, "beam", STAIN[1])
        busy.append((q[0], q[2], 2))
        mound(props[chunk(q[2])], q[0], q[2], 1.0, .30, int(abs(q[0] * 7) + q[2]))
    pts = [A + (B2 - A) * t - np.array([0, 9.0 * t * (1 - t), 0]) for t in np.linspace(0, 1, n + 1)]
    g = props[chunk(za)]
    g.tube(pts, .035, 3, "beam", (.2, .2, .2), cap=False)
    for k, q in enumerate(pts[1:-1]):
        lantern(q - [0, .30, 0], .72, k % 3 == 1, 0)
        if k % 3 == 1:
            LAMPS.append([*(q - [0, .8, 0]).round(2).tolist(), 10, 18, 3 if k % 2 else 2])
(OUT / "smoke.json").write_text(json.dumps(SMOKE))
say("village", sum(len(g.f) for g in props.values()))
