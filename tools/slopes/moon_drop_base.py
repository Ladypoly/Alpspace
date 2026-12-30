"""Edelweiss, the moon base: a chalet and a garden under glass, a gondola that lands on legs, cowbells over the finish, a fallen mast to ride, and a rocket on its pad. Run by moon_drop_dress.py."""
rb = np.random.default_rng(12)
c = X3(4812, -80, 0) + [0, .8, 0]
dome(c, 27.0, 2, .0, gate=(90, 6, 7), body=.10)
Rg = rimy(c[0], c[2])
chalet("chalet", 4812, -84, 14, 12, 7.6, .42, yaw=78, seed=21)
for k, (z, u, h) in enumerate(((4798, -92, 8.5), (4826, -91, 7.0), (4829, -80, 5.0), (4794, -80, 6.0))):
    spruce(X3(z, u, -.1), h, 40 + k, 10 if k in (0, 2) else 0)
for k, (z, u, yw) in enumerate(((4806, -72, 80), (4812, -71.4, 78), (4818, -72, 76), (4800, -70, 60), (4825, -70, 100))):
    flower_box(X3(z, u, .0), yw, 3.0, seed=20 + k)
lamp(4812, -72, 7, 30, 40, 2)
c2 = X3(4842, 74, 0) + [0, .7, 0]
dome(c2, 18.0, 1, .0, body=.10, bar=.14)
for k in range(9):
    a = k * .7
    flower_box(X3(4842 + math.cos(a) * 11, 74 + math.sin(a) * 11, 0), math.degrees(a) + 90, 3.2, 60 + k)
spruce(X3(4842, 74, -.1), 11.0, 77, 16)
lamp(4842, 74, 9, 22, 30, 2)

# a finish of bells: a girder over the run, seven cowbells below it
FZ = 4790.0
hw = 24.0
yc = max(rimy(float(vc.centre(FZ)) + u, FZ) for u in (-hw, 0, hw)) + 11.0
xc = float(vc.centre(FZ))
for k in range(8):  # it bends upwards in the middle
    a, b = -hw + k * hw / 4, -hw + (k + 1) * hw / 4
    y = lambda u: yc + 2.6 * (1 - (u / hw) ** 2)
    truss(props[chunk(FZ)], (xc + a, y(a), FZ), (xc + b, y(b), FZ), 1.5, tint=PALE, r=.10, up=(0, 1, 0))
for s in (-1, 1):
    for q in (-2.2, 2.2):
        foot = np.array([xc + s * (hw + 1.4), 0, FZ + q])
        foot[1] = rimy(foot[0], foot[2]) - .8
        truss(props[chunk(FZ)], foot, (xc + s * hw, yc + .2, FZ + q * .15), 1.0, tint=(.90, .22, .12), r=.09)
        props[chunk(FZ)].box(foot + [0, .8, 0], (2.0, 1.0, 2.0), "conc", PALE, None, .08)
for k in range(7):
    u = (k - 3) * 6.0
    s = (1.5, 1.9, 2.4, 3.0, 2.4, 1.9, 1.5)[k]
    cowbell((xc + u, yc + 2.6 * (1 - (u / hw) ** 2) - .6 - s * 1.35, FZ), s, rot_y(0), .8)
    halo((xc + u, yc + 2.6 * (1 - (u / hw) ** 2) + 1.4, FZ), 1.6, WARM)
g = props[chunk(FZ)]
sg = [(xc - 6.4, yc + 4.0, FZ - .5), (xc + 6.4, yc + 4.0, FZ - .5), (xc + 6.4, yc + 10.4, FZ - .5), (xc - 6.4, yc + 10.4, FZ - .5)]
pic(g, sg, (0, 0, -1), 0, 512, 0)
plate_(g, [np.array(q) + [0, 0, .5] for q in sg], (0, 0, 1), "steel", GREY)
for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
    g.beam(np.array(sg[a]) + [0, 0, .25], np.array(sg[b]) + [0, 0, .25], .35, .7, "steel", PALE, up=(0, 0, 1), bevel=0)
for u in (-4.5, 4.5):
    g.beam((xc + u, yc + 2.2, FZ), (xc + u, yc + 4.2, FZ), .4, .4, "steel", PALE, bevel=0)


def gondola(p, yaw, s=1.0):
    """A cable car's cabin that learned to land: big windows, a ski rack, four legs, a ring of nozzles where its hanger was."""
    p = np.asarray(p, float)
    g, R = props[chunk(p[2])], rot_y(yaw)
    Q = lambda *q: p + R @ (np.array(q, float) * s)
    n = 16
    def loop(w, l, y):  # a rounded rectangle
        out = []
        for k in range(n):
            a = (k + .5) / n * 2 * np.pi
            q = (abs(math.cos(a)) ** 4 + abs(math.sin(a)) ** 4) ** -.25
            out.append(Q(math.cos(a) * q * w, y, math.sin(a) * q * l))
        return out
    rows = [(1.5, 2.6, 2.3), (1.95, 3.1, 2.7), (2.05, 3.2, 3.7), (2.0, 3.15, 5.4), (1.75, 2.9, 5.95), (1.0, 2.0, 6.25)]
    L_ = [loop(*q) for q in rows]
    for i in range(len(rows) - 1):
        for k in range(n):
            f = [L_[i][k], L_[i][(k + 1) % n], L_[i + 1][(k + 1) % n], L_[i + 1][k]]
            m = np.mean(f, 0)
            o = (m - Q(0, 3.8, 0)) * ([1, .2, 1] if i in (1, 2) else [1, 1, 1])
            if i == 2 and k % 4 not in (1, 2) or i == 2 and k % 4 in (1, 2):
                pic(g, [m + (v - m) * .90 + norm(o) * .04 for v in f], o, 850, 942, 0, (1, .88, .68) if k % 5 else (.55, .70, .90))
            plate_(g, f, o, "steel", (.86, .12, .10) if i < 2 else (.90, .90, .93), f[1] - f[0], .7)
    plate_(g, L_[0][:4] , (0, -1, 0), "steel", DARK)
    g.lathe([(.0, 6.95), (.9, 6.9), (1.0, 6.5), (.8, 6.2)], p, 12, "machine", PALE, R * s)
    for k in range(4):
        a = np.pi / 4 + k * np.pi / 2
        d_ = np.array([math.cos(a), 0, math.sin(a)])
        ft = Q(*(d_ * [3.6, 0, 4.4]))
        ft[1] = rimy(ft[0], ft[2]) + .1
        g.tube([Q(*(d_ * [2.4, 0, 3.6] + [0, 3.0, 0])), ft], .16 * s, 6, "steel", PALE)
        g.tube([Q(*(d_ * [1.8, 0, 2.8] + [0, 2.4, 0])), ft + [0, .5, 0]], .09 * s, 5, "steel", (.9, .66, .2))
        g.lathe([(.75 * s, -.05), (.75 * s, .10), (.2 * s, .30)], ft, 10, "foil", (1, 1, 1))
        for q in (-1, 1):
            c = Q(*(d_ * [2.5, 0, 2.2] + [0, 6.2, 0]))
            g.lathe([(.12 * s, .3 * s), (.16 * s, 0), (.34 * s, -.55 * s)], c, 8, "machine", GREY, R)
    for k in range(5):  # skis in the rack beside the door
        g.beam(Q(2.35, 2.6, -1.0 + k * .28), Q(2.25, 5.2, -1.0 + k * .28), .10 * s, .05 * s, "steel", ((.9, .2, .1), (.2, .5, .8), (.95, .8, .2), (.3, .7, .4), (.9, .9, .9))[k], bevel=0)
    g.beam(Q(2.35, 3.0, -1.3), Q(2.35, 3.0, .5), .1, .14, "steel", DARK, bevel=0)
    bulb(Q(0, 7.2, 0), .16, REDL, 2.4, .5)
    bulb(Q(0, 2.1, 3.1), .16, WHITE_, 2.2)
    walls[chunk(p[2])].box(Q(0, 3, 0), np.array([5, 8, 7.5]) * s, "stone", (1, 1, 1), R, 0)
    busy.append((p[0], p[2], 7))


pad = X3(4856, 30, 0)
for k in range(16):  # its landing place: a low ring of concrete, lights round it
    a, b = k * np.pi / 8, (k + 1) * np.pi / 8
    e = lambda t, r, y: np.array([pad[0] + math.cos(t) * r, pad[1] + y, pad[2] + math.sin(t) * r])
    g = props[chunk(pad[2])]
    plate_(g, [e(a, 8.4, .25), e(b, 8.4, .25), e(b, 0, .25), e(a, 0.01, .25)], (0, 1, 0), "conc", PALE)
    plate_(g, [e(a, 9.0, -1.0), e(b, 9.0, -1.0), e(b, 8.4, .25), e(a, 8.4, .25)], e(a + .2, 1, .5) - pad, "conc", GREY)
    if k % 2:
        halo(e(a, 8.5, .55), 1.0, AMBER, .75, k / 16)
gondola(pad + [0, .25, 0], 24, 1.15)

# the fallen mast: a lattice under the rail
ms = rail["mast"]
for a, b in zip(ms[:-1:2], ms[2::2]):
    truss(props[chunk(a[2])], a - [0, .95, 0], b - [0, .95, 0], 1.3, tint=(.90, .24, .13) if int(a[2] / 6) % 2 else PALE, r=.08)
# its dish came to rest further down
Rd = frame(norm([-.35, .9, .35]))
props[chunk(4716)].lathe([(0, .0), (1.6, .3), (3.0, 1.1), (3.9, 2.1), (4.0, 2.05), (3.0, .9), (1.6, .1), (0, -.2)], X3(4722, 38, .6), 18, "hull", PALE, np.stack([Rd[:, 0], Rd[:, 2], -Rd[:, 1]], 1))

# ---- the rocket and its pad ---------------------------------------------------------------------------
RK = X3(4600, 88, 0)
RKY = max(rimy(RK[0] + a, RK[2] + b) for a in (-7, 0, 7) for b in (-7, 0, 7)) + 1.6
RK[1] = RKY


def first_stage(g, p, R=np.eye(3)):
    """22 m of tank, red petals folded at its foot (they are its feet when it comes home), four bells."""
    Q = lambda *q: np.asarray(p, float) + R @ np.array(q, float)
    n = 20
    prof = [(2.5, 3.0), (2.7, 4.0), (2.7, 9.5), (2.7, 10.1), (2.7, 15.0), (2.7, 21.0), (2.55, 22.0)]
    tones = [(.86, .16, .11), (.95, .95, .97), (.20, .21, .24), (.95, .95, .97), (.95, .95, .97), (.20, .21, .24)]
    for (r0, y0), (r1, y1), c in zip(prof[:-1], prof[1:], tones):
        for k in range(n):
            a, b = k / n * 2 * np.pi, (k + 1) / n * 2 * np.pi
            f = [Q(math.cos(t) * r, y, math.sin(t) * r) for t, r, y in ((a, r0, y0), (b, r0, y0), (b, r1, y1), (a, r1, y1))]
            tint = c if not (10.1 <= y0 < 21 and k % 5 == 0) else (.86, .16, .11)
            plate_(g, f, np.mean(f, 0) - Q(0, (y0 + y1) / 2, 0), "hull", tint, f[1] - f[0], .5, (k * .13, 0))
    for k in range(4):
        a = k * np.pi / 2 + np.pi / 4
        c, s = math.cos(a), math.sin(a)
        E = lambda r, y, w: Q(c * r - s * w, y, s * r + c * w)
        o = [(2.75, 11.5, .25), (3.5, 6.0, 1.15), (4.7, 1.2, 1.0), (5.5, .1, .45)]
        for (r0, y0, w0), (r1, y1, w1) in zip(o[:-1], o[1:]):
            plate_(g, [E(r0, y0, -w0), E(r0, y0, w0), E(r1, y1, w1), E(r1, y1, -w1)], R @ np.array([c, .4, s]), "hull", (.86, .14, .10), scale=.5)
            plate_(g, [E(r0 - .3, y0, -w0), E(r0 - .3, y0, w0), E(r1 - .35, y1, w1), E(r1 - .35, y1, -w1)], -R @ np.array([c, .4, s]), "steel", (.55, .12, .10))
            for sd in (-1, 1):
                plate_(g, [E(r0, y0, sd * w0), E(r1, y1, sd * w1), E(r1 - .35, y1, sd * w1), E(r0 - .3, y0, sd * w0)], R @ np.array([-s * sd, 0, c * sd]), "steel", (.70, .13, .10))
        g.tube([Q(c * 1.25, 3.2, s * 1.25), Q(c * 1.25, 2.4, s * 1.25)], .4, 8, "steel", DARK)
        g.lathe([(1.05, .55), (.95, 1.0), (.62, 1.9), (.36, 2.6)], Q(c * 1.25, 0, s * 1.25), 12, "machine", (.62, .45, .36), R)
    ring_beam(g, Q(0, 22.0, 0), R @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.0]]), 2.62, .22, .5, 18, strip="steel", tint=GREY)


def second_stage(g, p, R=np.eye(3)):
    """What flies on: a slim tank, a cabin with round windows and an edelweiss, a needle on top."""
    Q = lambda *q: np.asarray(p, float) + R @ np.array(q, float)
    n = 20
    prof = [(1.5, 22.2), (2.55, 23.2), (2.6, 28.0), (2.6, 28.7), (2.5, 32.0), (2.1, 34.6), (1.35, 37.0), (.55, 38.8), (.10, 39.8)]
    tones = [GREY, (.95, .95, .97), (.20, .21, .24), (.95, .95, .97), (.95, .95, .97), (.86, .16, .11), (.86, .16, .11), (.86, .16, .11)]
    for (r0, y0), (r1, y1), c in zip(prof[:-1], prof[1:], tones):
        for k in range(n):
            a, b = k / n * 2 * np.pi, (k + 1) / n * 2 * np.pi
            f = [Q(math.cos(t) * r, y, math.sin(t) * r) for t, r, y in ((a, r0, y0), (b, r0, y0), (b, r1, y1), (a, r1, y1))]
            plate_(g, f, np.mean(f, 0) - Q(0, (y0 + y1) / 2 - 1, 0), "hull", c, f[1] - f[0], .5, (k * .17, 0))
    for k in range(6):
        a = k * np.pi / 3 + .2
        o, t = np.array([math.cos(a), .16, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)])
        m = np.array([math.cos(a) * 2.50, 31.0, math.sin(a) * 2.50])
        f = [Q(*(m + t * x * .72 + np.array([0, y * .72, 0]) + o * .06)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        pic(g, f, R @ o, 768, 1024, 0)
    g.tube([Q(0, 39.6, 0), Q(0, 42.0, 0)], .06, 5, "steel", PALE)


gk = props[chunk(RK[2])]  # the rocket itself is the act's (tools/act_moon.py): it has to be able to leave
(OUT / "rocket.json" if __import__("os").environ.get("MOON_OUT") else ROOT / "output/moon/rocket.json").write_text(json.dumps(dict(pad=RK.round(3).tolist(), land=(X3(4752, -52, 0)).round(3).tolist(), ring=(X3(4444, 7, 0)).round(3).tolist(), desk=(X3(4447, 14.2, 0)).round(3).tolist())))
for k in range(20):  # the pad: a ring with a pit for the fire, a duct towards the valley
    a, b = k * np.pi / 10, (k + 1) * np.pi / 10
    e = lambda t, r, y: np.array([RK[0] + math.cos(t) * r, RKY + y, RK[2] + math.sin(t) * r])
    o = e((a + b) / 2, 1, 0) - e(a, 0, 0)
    plate_(gk, [e(a, 10, 0), e(b, 10, 0), e(b, 4.0, 0), e(a, 4.0, 0)], (0, 1, 0), "conc", PALE)
    plate_(gk, [e(a, 10, 0), e(b, 10, 0), e(b, 11.5, -9), e(a, 11.5, -9)], o, "conc", GREY)
    plate_(gk, [e(a, 4.0, 0), e(b, 4.0, 0), e(b, 4.0, -1.5), e(a, 4.0, -1.5)], -o, "conc", (.25, .24, .24))
    plate_(gk, [e(a, 4.0, -1.5), e(b, 4.0, -1.5), e(b, 0, -1.5), e(a, 0.01, -1.5)], (0, 1, 0), "conc", (.12, .11, .11))
    if k % 2:
        halo(e(a, 10.1, .4), 1.3, AMBER, .75, k / 20)
for k in range(12):  # the tower beside it, red and white, arms towards the ship
    y0, y1 = RKY + k * 3.0, RKY + (k + 1) * 3.0
    o = RK + [8.6, 0, 0]
    truss(gk, (o[0], y0, o[2]), (o[0], y1, o[2]), 2.6, tint=(.86, .18, .12) if k % 2 else PALE, r=.12, up=(0, 0, 1), n=2)
for y in (9.0, 20.0, 30.5):
    truss(gk, (RK[0] + 7.4, RKY + y, RK[2]), (RK[0] + 3.0, RKY + y, RK[2]), .9, tint=(.90, .62, .14), r=.07)
bulb((RK[0] + 8.6, RKY + 37.2, RK[2]), .3, REDL, 5.0, .5)
for k, (dz, du, s) in enumerate(((-15, 6, 3.2), (15, 8, 3.2), (17, -2, 2.2))):  # round tanks on legs, frosty
    p = np.array([RK[0] + du, 0, RK[2] + dz])
    p[1] = rimy(p[0], p[2]) + s * 1.25
    gk = props[chunk(p[2])]
    gk.lathe([(math.sin(t) * s, -math.cos(t) * s) for t in np.linspace(.03, np.pi - .03, 11)], p, 16, "hull", PALE)
    for j in range(6):
        a = j * np.pi / 3
        q = p + [math.cos(a) * s * .98, 0, math.sin(a) * s * .98]
        gk.tube([[q[0], rimy(q[0], q[2]) - .5, q[2]], q], .13, 5, "steel", (.86, .2, .12))
    vapour(p + [0, s, 0], 1.6, 6, (.8, .88, 1.0))
    busy.append((p[0], p[2], s + 2))
busy.append((RK[0], RK[2], 14))
for q in (-7, 0, 7):  # floodlights from below
    halo((RK[0] - 9, RKY + 1, RK[2] + q), 2.8, (1, .93, .8))
LAMPS.append([RK[0] - 9, RKY + 4, RK[2], 44, 34, 2])

# the desk with the red button stands before the last big jump; the show itself is made by tools/act_moon.py
