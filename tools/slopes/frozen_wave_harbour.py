"""The harbour at the foot of the storm: riders cross the line between two mole heads with a red and a green light, and run out on the ice among fishing boats, under the lighthouse.
Stone quays on both sides, fishermen's houses with lit windows, lamps, nets, a crane. Run by frozen_wave_dress.py after the ship."""
F_ = vc.FINISH
RUST, NAVY, OCHRE, MOSS, WHITEW = (.74, .26, .18), (.20, .38, .52), (.90, .62, .24), (.32, .50, .38), (.95, .94, .90)
STONE_ = (.92, .95, 1.0)
r_h = np.random.default_rng(71)


def poly_wall(line, high, thick, batter=.25, cope=.35, solid_=True):
    """A wall of dressed stone along points on the ground: courses that lean in a little, a coping, snow on it."""
    p = np.asarray(line, float)
    d = np.gradient(p, axis=0) * [1, 0, 1]
    nrm = np.stack([d[:, 2], d[:, 0] * 0, -d[:, 0]], 1) / np.linalg.norm(d, axis=1, keepdims=True)
    for i in range(len(p) - 1):
        g, w = props[chunk(p[i, 2])], walls[chunk(p[i, 2])]
        for sd in (-1, 1):
            A = lambda k, y, off: p[k] + nrm[k] * sd * (thick / 2 + off) + [0, y, 0]
            for y0, y1 in ((-2.4, high * .5), (high * .5, high - .3)):
                o0, o1 = batter * (1 - max(y0, 0) / high), batter * (1 - y1 / high)
                q = [A(i, y0, o0), A(i + 1, y0, o0), A(i + 1, y1, o1), A(i, y1, o1)]
                turn_to(g, q, nrm[i] * sd, "stone", STONE_, q[1] - q[0], (i * .37, 0)), turn_to(w, q, nrm[i] * sd, "stone") if solid_ else None
            q = [A(i, high - .3, .16), A(i + 1, high - .3, .16), A(i + 1, high, .16), A(i, high, .16)]
            turn_to(g, q, nrm[i] * sd, "stone", (1.1, 1.12, 1.15), q[1] - q[0]), turn_to(g, [A(i, high - .3, 0), A(i + 1, high - .3, 0), q[1], q[0]], (0, -1, 0), "stone", (.6, .6, .6))
        T_ = lambda k, s, y: p[k] + nrm[k] * s * (thick / 2 + .16) + [0, y, 0]
        u = np.linspace(-1, 1, 5)
        for a, b in zip(u[:-1], u[1:]):  # snow, higher in the middle
            h_ = lambda s, k: high + .30 * (1 - abs(s) ** 3) * (1 + .4 * math.sin(k * 1.9 + s * 3)) * (abs(s) < .99)
            q = [T_(i, a, h_(a, i)), T_(i + 1, a, h_(a, i + 1)), T_(i + 1, b, h_(b, i + 1)), T_(i, b, h_(b, i))]
            turn_to(g, q, (0, 1, 0), "snow"), turn_to(w, q, (0, 1, 0), "stone") if solid_ else None


def tower(c, prof, sides, bands, strip="stone"):
    g = props[chunk(c[2])]
    for k, ((r0, y0), (r1, y1)) in enumerate(zip(prof[:-1], prof[1:])):
        g.lathe([(r0, y0), (r1, y1)], c, sides, strip, bands[k % len(bands)])


def gallery(c, r, high=1.05, n=12, tint=(.20, .21, .24)):
    g = props[chunk(c[2])]
    e = lambda a, q, y: c + np.array([math.cos(a) * q, y, math.sin(a) * q])
    for k in range(n):
        a, b = k * 2 * np.pi / n, (k + 1) * 2 * np.pi / n
        g.beam(e(a, r, 0), e(a, r, high), .07, .07, "steel", tint, bevel=0)
        for y in (high, high * .5):
            g.beam(e(a, r, y), e(b, r, y), .05, .05, "steel", tint, bevel=0)
        g.beam(e(a, r - .1, -.05), e(a, r * .62, -.95), .1, .16, "steel", tint, bevel=0)


def lamp_room(c, r, high, tint, glow=(1, .92, .78), roof_=RUST, n=8):
    """Glass all round, bars, a domed roof with its ball."""
    g = props[chunk(c[2])]
    e = lambda a, q, y: c + np.array([math.cos(a) * q, y, math.sin(a) * q])
    for k in range(n):
        a, b = k * 2 * np.pi / n, (k + 1) * 2 * np.pi / n
        g.beam(e(a, r, 0), e(a, r, high), .10, .10, "steel", tint, bevel=0)
        for y in (0, high * .5, high):
            g.beam(e(a, r, y), e(b, r, y), .08, .08, "steel", tint, bevel=0)
        shine(g, [e(a, r * .52, .25), e(b, r * .52, .25), e(b, r * .52, high - .2), e(a, r * .52, high - .2)], e((a + b) / 2, 1, 0) - c, glow)
    g.lathe([(r * 1.22, high), (r * 1.22, high + .12), (r * .98, high + .5 * r), (r * .55, high + .92 * r), (.16, high + 1.12 * r), (.12, high + 1.4 * r)], c, 14, "steel", roof_)
    g.lathe([(0, high + 1.38 * r), (.2 * r ** .5, high + 1.5 * r), (0, high + 1.66 * r)], c, 8, "steel", (.9, .7, .3))
    g.lathe([(r * .9, high + .62 * r), (r * .55, high + 1.0 * r), (.1, high + 1.16 * r)], c, 10, "snow")


# ---- two mole heads and the line between them --------------------------------------------------------
HALF = 25.0
for sd in (-1, 1):
    line = [X3(z, sd * u, -.2) for z, u in ((F_ - 1, HALF + 5), (F_ - 8, HALF + 9), (F_ - 16, HALF + 15), (F_ - 24, HALF + 23), (F_ - 31, HALF + 33))]
    top_y = max(q[1] for q in line[:3]) + 2.6
    poly_wall(line, 2.7, 3.4)
    c = X3(F_, sd * HALF, -.4)
    g = props[chunk(c[2])]
    g.lathe([(4.6, -2.5), (4.2, 2.6), (4.45, 2.7), (4.45, 3.1)], c, 16, "stone", STONE_), g.lathe([(4.45, 3.1), (3.6, 3.42), (0, 3.5)], c, 16, "snow")
    walls[chunk(c[2])].lathe([(4.6, -2.5), (4.4, 3.2), (0, 3.4)], c, 10, "stone")
    col, light = ((1.0, .16, .10), (1.0, .30, .20)) if sd < 0 else ((.10, .62, .30), (.35, 1.0, .55))
    b = c + [0, 3.3, 0]
    tower(b, [(1.7, 0), (1.55, .5), (1.25, .55), (1.08, 3.0), (.92, 5.6), (1.0, 5.7), (1.65, 6.1), (1.65, 6.25), (0, 6.3)], 12, [WHITEW, WHITEW, col, WHITEW, col, (.25, .26, .28)], "planks" if False else "stone")
    gallery(b + [0, 6.3, 0], 1.55, .9, 8)
    lamp_room(b + [0, 6.3, 0], .78, 1.5, (.2, .21, .24), light, col, 6)
    LAMPS.append([*(b + [-sd * 2, 7.4, 0]).round(2).tolist(), 16, 26, 2])
    g.box(b + [0, 1.15, -1.45], (.9, 1.9, .2), "planks", col, None, .03)
    icicles([b + [1.6 * math.cos(a), 6.05, 1.6 * math.sin(a)] for a in np.linspace(0, 6.28, 9)], 14, .8, sd + 5)
    busy.append((c[0], c[2], 7))
    for k in range(5):  # blocks tipped against the mole
        q = X3(F_ - 4 - k * 6, sd * (HALF + 3 + k * 4.6 - 2), -.1)
        g.box(q, r_h.uniform(1.0, 1.9, 3), "stone", STONE_, turned(r_h.uniform(0, 90), r_h.uniform(-20, 20), r_h.uniform(-20, 20)), .08)
A, B_ = (X3(F_, sd * HALF, 9.6) for sd in (-1, 1))
wire = lambda t, s=1.5: A + (B_ - A) * t - np.array([0, 4 * s, 0]) * t * (1 - t)
g = props[chunk(F_)]
g.tube([wire(t) for t in np.linspace(0, 1, 13)], .045, 4, "steel", (.12, .12, .14), cap=False)
g.tube([wire(t, 1.1) + [0, 1.35, 0] for t in np.linspace(0, 1, 13)], .035, 4, "steel", (.12, .12, .14), cap=False)
SIGNAL = [(.90, .12, .08), (.94, .94, .90), (.96, .74, .10), (.06, .22, .62)]


def flutter(g, q, tint):
    n_ = np.cross(np.asarray(q[1]) - q[0], np.asarray(q[2]) - q[0])  # one sheet: WaveProp draws both sides of it. It faces who comes down
    g.poly(q if n_[2] < 0 else q[::-1], "snow", tint, (0, 1, 0))


for k in range(24):  # every flag of two colours, tied on by its top
    t0, t1 = .07 + k * .0362, .07 + k * .0362 + .026
    a, b = wire(t0, 1.1) + [0, 1.3, 0], wire(t1, 1.1) + [0, 1.3, 0]
    c1, c2 = SIGNAL[k % 4], SIGNAL[(k * 3 + 1 + k // 4) % 4]
    m0, m1 = (a * 2 + b) / 3, (a + b * 2) / 3
    dn = np.array([0, -1.05, 0])
    for u, v, c in ((a, m0, c1), (m0, m1, c2), (m1, b, c1)):
        flutter(g, [u, v, v + dn, u + dn], c)
for k in range(12):  # the finish: a chequered cloth, hung from the lower wire
    t0, t1 = .20 + k * .05, .20 + (k + 1) * .05
    a, b = wire(t0) - [0, .05, 0], wire(t1) - [0, .05, 0]
    q = [a - [0, 1.5, 0], b - [0, 1.5, 0], b, a]
    show(g, q, (0, 0, -1), 2)  # one sheet, seen from both sides
    g.tube([a, a + [0, .1, 0]], .03, 3, "steel", DRK)

# ---- quays -------------------------------------------------------------------------------------------
QU = 41.0
quay = {}
for sd in (-1, 1):
    zz = np.arange(F_ + 6, F_ + 104, 7.0)
    line = [X3(z, sd * (QU + 2.2 * smooth(F_ + 70, F_ + 104, z) * -4), -.1) for z in zz]
    y0 = np.mean([q[1] for q in line[:10]])
    for q in line:
        q[1] = q[1] * .3 + y0 * .7
    poly_wall(line, 1.9, 1.3)
    quay[sd] = line
    for a, b in zip(line[:-1], line[1:]):  # paving behind it, under snow
        g, w = props[chunk(a[2])], walls[chunk(a[2])]
        q = [a + [sd * .7, 1.92, 0], b + [sd * .7, 1.92, 0], b + [sd * 17, 1.86, 0], a + [sd * 17, 1.86, 0]]  # the houses' own snow lies 8 cm and more above it
        turn_to(g, q, (0, 1, 0), "snow", (.98, .99, 1), q[1] - q[0]), turn_to(w, q, (0, 1, 0), "stone")
    for k, z in enumerate(np.arange(F_ + 12, F_ + 98, 14)):
        q = np.array([np.interp(z, zz, [p[j] for p in line]) for j in range(3)]) + [sd * .4, 1.95, 0]
        g = props[chunk(z)]
        g.lathe([(.20, 0), (.15, .35), (.24, .55), (.22, .68), (0, .72)], q, 8, "steel", (.24, .24, .27))
        if k % 2 == 0:  # lamp posts
            p = q + [sd * 1.6, 0, 3]
            g.lathe([(.22, 0), (.12, .5), (.07, .7), (.06, 3.6)], p, 7, "steel", (.16, .18, .20))
            g.tube([p + [0, 3.5, 0], p + [-sd * .2, 4.0, 0], p + [-sd * .75, 4.1, 0]], .05, 5, "steel", (.16, .18, .20))
            lantern(p + [-sd * .8, 3.35, 0], .85, strength=13, reach=22)
        elif k % 4 == 1:
            for e in range(4):
                case(q + [sd * (1.6 + 1.3 * (e % 2)), .62 + 1.2 * (e // 3), 1.4 * (e % 3) - 1], rot_y(r_h.uniform(-14, 14)), 1.15, e + k) if e != 2 else barrel(q + [sd * 1.6, .6, 1.9], None, 1.0)
        else:  # nets hung up to dry, frozen stiff
            a, b = q + [sd * 1.5, 0, -2.6], q + [sd * 1.5, 0, 2.6]
            for p in (a, b):
                g.tube([p, p + [0, 2.5, 0]], .07, 5, "beam", OAK)
            g.beam(a + [0, 2.4, 0], b + [0, 2.4, 0], .1, .1, "beam", OAK, bevel=0)
            t, u = np.meshgrid(np.linspace(0, 1, 5), np.linspace(0, 1, 7), indexing="ij")
            P = (a + [0, 2.4, 0]) + (b - a) * u[..., None] + np.array([0, -1, 0]) * (t * (1.5 + .6 * np.sin(u * 7)))[..., None] + np.array([.35 * sd, 0, 0]) * (t * np.sin(u * 5 + t * 3))[..., None]
            cloth(P, (.51, 0), (1, .49), .8, .2)

# ---- houses: gable to the water ----------------------------------------------------------------------
for k, (z, sd, kind, L, W, up, pt, yaw) in enumerate(((22, -1, "farmhouse", 13, 9.5, 6.6, .46, 84), (43, -1, "hut", 11, 8.4, 4.4, .52, 92), (64, -1, "chalet", 12.5, 9.4, 5.8, .44, 78), (84, -1, "stadel", 11, 8.6, 5.2, .50, 60),
                                                    (24, 1, "chalet", 12.5, 9.2, 6.2, .46, -88), (45, 1, "farmhouse", 12, 9.0, 6.4, .48, -80), (66, 1, "stadel", 11, 8.4, 5.0, .52, -94))):
    z += F_
    q = np.array([np.interp(z, zz, [p[j] for p in quay[sd]]) for j in range(3)])
    o = [q[0] + sd * 11.5, q[1] + 2.0, z]
    building(props[chunk(z)], walls[chunk(z)], kind, o, yaw, L, W, up, pt, 0, lambda x, zz_, y=o[1]: y, 80 + k, icicle=ICICLE)
    busy.append((o[0], z, 9))
    LAMPS.append([round(o[0] - sd * 8, 2), round(o[1] + 3.2, 2), z, 12, 20, 2])

# ---- the lighthouse on its rock ------------------------------------------------------------------------
LZ, LU, LH = F_ + 100, 24.0, 36.0
c = X3(LZ, LU, 0)
for k, (dx, dz, r) in enumerate(((0, 0, 1.6), (6, -5, .9), (-6.5, -4, .8), (4, 6, 1.0), (-5, 5, .9), (0, -8, .6))):
    put_rock(("boulder_a", "boulder_b")[k % 2], c[0] + dx, c[1] - .6, c[2] + dz, k * 71, np.array((1.25, .72, 1.25)) * r * 3.2)
b = c + [0, 2.6, 0]
g = props[chunk(LZ)]
rad = lambda t: 4.3 - 2.0 * t ** .7
t = np.linspace(0, 1, 9)
tower(b, [(6.4, -4.5), (6.1, .2), (4.9, .4)], 18, [STONE_])
tower(b, [(rad(q), .4 + LH * q) for q in t], 18, [WHITEW, WHITEW, (.86, .17, .12), (.86, .17, .12)])
top_ = b + [0, .4 + LH, 0]
tower(top_, [(rad(1), 0), (rad(1) + 1.3, .9), (rad(1) + 1.35, 1.15), (1.6, 1.2)], 18, [(.26, .27, .30)])
gallery(top_ + [0, 1.2, 0], rad(1) + 1.25, 1.15, 16)
tower(top_ + [0, 1.2, 0], [(1.75, 0), (1.75, .9)], 12, [WHITEW])
lamp_room(top_ + [0, 2.1, 0], 1.72, 3.0, (.22, .23, .26), (1.0, .95, .80), (.80, .16, .11), 10)
BEAM = (top_ + [0, 3.6, 0]).tolist()
LAMPS.append([*(top_ + [0, 3.6, 0]).round(2).tolist(), 60, 80, 2])
for q, a in ((.12, -1.9), (.34, -1.2), (.56, -1.9), (.78, -1.4)):  # small lit windows wind up it, with their hoods
    y, e = .4 + LH * q, np.array([math.cos(a), 0, math.sin(a)])
    s_, o = np.array([-e[2], 0, e[0]]), b + e * (rad(q) + .05)
    show(g, [o + s_ * u + [0, y + v, 0] for u, v in ((-.42, -.7), (.42, -.7), (.42, .7), (-.42, .7))], e, 0)
    for u in (-.5, .5):
        g.beam(o + s_ * u + [0, y - .8, 0], o + s_ * u + [0, y + .8, 0], .14, .22, "planks", WHITEW, up=e, bevel=0)
    g.beam(o - s_ * .7 + [0, y + .85, 0], o + s_ * .7 + [0, y + .85, 0], .35, .16, "stone", STONE_, bevel=0), g.beam(o - s_ * .6 + [0, y - .82, 0], o + s_ * .6 + [0, y - .82, 0], .3, .12, "snow", bevel=0)
e = np.array([-.35, 0, -.94])
o = b + e * 4.75 + [0, .4, 0]
g.box(o + [0, 1.25, 0], (1.4, 2.5, .3), "planks", RUST, frame(e), .04), g.box(o + [0, 2.7, 0], (2.0, .25, .9), "stone", STONE_, frame(e), .04)
icicles([top_ + [math.cos(a) * 3.5, .95, math.sin(a) * 3.5] for a in np.linspace(0, 6.28, 13)], 40, 2.2, 31)
walls[chunk(LZ)].lathe([(6.4, -4), (5, 0), (3.6, 14), (0, 14.1)], b, 10, "stone")
busy.append((c[0], c[2], 12))
# the keeper's house leans against it
o = X3(LZ - 1, LU + 13, .4)
building(props[chunk(o[2])], walls[chunk(o[2])], "hut", o.tolist(), 64, 10, 7.6, 4.0, .5, 0, lambda x, zz_, y=o[1]: y, 97, icicle=ICICLE)
LAMPS.append([*(o + [-6, 3, -3]).round(2).tolist(), 10, 18, 2])


# ---- fishing boats, caught by the ice where they lay -----------------------------------------------------
def smack(z, u, yaw, pitch, roll, tint, L=11.0, mast_=True, lit=True, sail_=None):
    """A decked fishing boat: a hull of real lines, bulwark, wheelhouse, mast and gear."""
    p, R, g = X3(z, u, .15), turned(yaw, pitch, roll), props[chunk(z)]
    P = lambda *q: p + R @ np.array(q, float)
    t = np.linspace(-1, 1, 10)
    half = 1.85 * np.sqrt(np.clip(1 - np.where(t > 0, np.abs(t) ** 2.6, (np.abs(t) * .72) ** 4), 0, 1)) + .05
    sheer = 1.75 + .95 * np.maximum(0, t) ** 2 + .30 * np.minimum(0, t) ** 2
    prof = [(.06, -.6), (.55, -.35), (.86, .10), (.97, .55), (1.0, 1.0)]
    tints = [(.40, .14, .10), (.40, .14, .10), tint, tint]
    F = {}
    for sd in (-1, 1):
        F[sd] = np.array([[P(sd * half[i] * a * (1 - .5 * max(0, t[i]) ** 3 * (1 - max(b, 0))), sheer[i] * b, t[i] * L / 2 + .7 * max(b, 0) * max(0, t[i]) ** 4) for a, b in prof] for i in range(10)])
        for i in range(9):
            for j in range(4):
                q = [F[sd][i, j], F[sd][i + 1, j], F[sd][i + 1, j + 1], F[sd][i, j + 1]]
                turn_to(g, q, R @ np.array([sd * 1.0, -.2, 0]), "planks", tints[j], q[1] - q[0])
            g.beam(F[sd][i, 4], F[sd][i + 1, 4], .20, .14, "planks", WHITEW, up=R[:, 1], bevel=0)
            a = [F[sd][i, 4], F[sd][i + 1, 4], F[sd][i + 1, 4] - R[:, 1] * .7, F[sd][i, 4] - R[:, 1] * .7]
            turn_to(g, [e - R[:, 0] * sd * .1 for e in a], -R[:, 0] * sd, "planks", (.80, .78, .70), a[1] - a[0])
            if i % 2:
                g.beam(F[sd][i, 3] + R[:, 0] * sd * .06, F[sd][i + 1, 3] + R[:, 0] * sd * .06, .10, .16, "planks", WHITEW, up=R[:, 1], bevel=0)
    for i in range(9):
        k = R[:, 1] * .62
        q = [F[-1][i, 4] - k, F[-1][i + 1, 4] - k, F[1][i + 1, 4] - k, F[1][i, 4] - k]
        turn_to(g, q, R[:, 1], "planks", (.9, .85, .76), q[1] - q[0])
    turn_to(g, [F[-1][0, 1], F[1][0, 1], F[1][0, 4], F[-1][0, 4]], -R[:, 2], "planks", tint)
    h = np.array([0, 1.1, -L * .20])  # wheelhouse: leaning front, windows all round, a roof with an overhang
    w_, d_, y1 = .98, 1.15, 2.15
    C = {(sx, sz, y): P(*(h + [sx * w_ * (1 - .05 * y), y * y1, sz * d_ + (.25 * y if sz > 0 else 0)])) for sx in (-1, 1) for sz in (-1, 1) for y in (0, 1)}
    for (a, b), o in ((((-1, -1), (1, -1)), -R[:, 2]), (((-1, 1), (1, 1)), R[:, 2]), (((-1, -1), (-1, 1)), -R[:, 0]), (((1, -1), (1, 1)), R[:, 0])):
        q = [C[(*a, 0)], C[(*b, 0)], C[(*b, 1)], C[(*a, 1)]]
        turn_to(g, q, o, "planks", WHITEW, np.array([0, 1.0, 0]))
        for e0, e1 in ((.08, .47), (.53, .92)):
            f = lambda x, y: (q[0] * (1 - x) + q[1] * x) * (1 - y) + (q[3] * (1 - x) + q[2] * x) * y + o * .04
            show(g, [f(e0, .50), f(e1, .50), f(e1, .88), f(e0, .88)], o, 0 if lit else 1)
    g.box(P(*(h + [0, y1 + .08, .1])), (2.5, .16, 3.0), "planks", tint, R, .03)
    g.soft_slab(P(*(h + [0, y1 + .16, .1])), (2.4, .32, 2.9), R, (3, 4), .15, seed=int(z))
    g.tube([P(*(h + [.55, y1, -.6])), P(*(h + [.55, y1 + 1.1, -.65]))], .13, 7, "steel", (.22, .22, .24))
    if mast_:
        m0, m1 = P(0, 1.0, L * .17), P(0, 8.2, L * .13)
        g.tube([m0, m1], [.14, .07], 7, "beam", (.86, .70, .52))
        b0, b1 = P(0, 2.6, L * .16), P(.7, 4.4, -L * .10 + 1.6)
        g.tube([b0, b1], [.09, .06], 6, "beam", (.86, .70, .52))
        for e in (P(0, sheer[-1], L / 2 + .5), P(-1.6, 1.8, -1), P(1.6, 1.8, -1), b1, P(0, 2.4, -L * .46)):
            g.tube([m1 - (m1 - m0) * .04, e], .022, 3, "steel", (.2, .2, .2), cap=False)
        icicles([m0 + (m1 - m0) * .9, P(0, sheer[-1], L / 2 + .5)], 7, .7, int(z)), icicles([b0, b1], 5, .7, int(z) + 1)
        if sail_:
            a = np.linspace(0, 1, 4)
            cloth([[b0 + (b1 - b0) * x + (m1 - b0) * (.10 + .72 * (1 - y)) * (1 - x * .75) + R[:, 0] * .25 * math.sin(x * 3) for x in a] for y in np.linspace(0, 1, 5)], (0, .3), (.5, 1), .9)
    g.tube([P(sx * 1.5, 1.35, zz_) for sx, zz_ in ((-1, -L * .44), (0, -L * .49), (1, -L * .44))], .10, 5, "beam", OAK)
    for zz_ in (.9, 2.0):
        case(P(-.75 if zz_ > 1 else .7, 1.45, zz_), R @ rot_y(20 * zz_), .72, int(z + zz_ * 3), False)
    icicles([P(-1.8, sheer[4], 0), P(-1.7, sheer[6], 2.4)], 6, .8, int(z) + 2), icicles([P(1.8, sheer[4], 0), P(1.7, sheer[6], 2.4)], 6, .8, int(z) + 3)
    if lit:
        LAMPS.append([*P(*(h + [0, 1.6, 3.0])).round(2).tolist(), 6, 12, 2])
    walls[chunk(z)].box(P(0, 1.0, 0), (3.2, 2.2, L * .84), "stone", (1, 1, 1), R, 0)
    busy.append((p[0], z, 7))


for z, u, yaw, pt_, rl, tint, L, s_ in ((F_ + 26, -35.5, 6, -3, 5, NAVY, 11, None), (F_ + 41, -34.5, -8, 2, -7, OCHRE, 10, 1), (F_ + 62, -34, 14, -2, 9, RUST, 11.5, None), (F_ + 30, 35, -10, 4, -6, RUST, 11, 1), (F_ + 50, 35.5, 5, -3, 8, MOSS, 10, None),
                                        (F_ + 82, -35, 24, 5, 13, NAVY, 11, 1), (1466 + K_, -38, 38, -10, 20, MOSS, 10, None), (1534 + K_, 37, -30, 9, -19, OCHRE, 10, None)):
    smack(z, u, yaw, pt_, rl, tint, L, True, z > F_, s_)
rowboat(F_ + 20, -29, 30, 0, 4, OCHRE), rowboat(F_ + 60, 28.5, -40, 0, -5, NAVY)
# a crane on the right quay
q = np.array([np.interp(F_ + 36, zz, [p[j] for p in quay[1]]) for j in range(3)]) + [2.6, 2.0, 0]
g = props[chunk(q[2])]
g.lathe([(1.2, 0), (1.1, .5), (.5, .6), (.34, 1.2), (.30, 4.6), (0, 4.7)], q, 10, "steel", (.30, .33, .36))
tip = q + [-6.2, 6.4, -1.2]
for e in (-.35, .35):
    g.beam(q + [-.2, 1.2, e], tip + [0, 0, e * .3], .16, .24, "steel", OCHRE, bevel=0)
for k in range(5):
    a, b = (q + [-.2, 1.2, 0]) * (1 - k / 5) + tip * k / 5, (q + [-.2, 1.2, 0]) * (1 - (k + 1) / 5) + tip * (k + 1) / 5
    e = np.array([0, 0, .33 * (-1) ** k])
    g.beam(a + e, b - e * .8, .08, .08, "steel", OCHRE, bevel=0)
g.tube([q + [0, 4.6, 0], tip], .035, 3, "steel", DRK, cap=False), g.tube([tip, tip - [0, 2.6, 0]], .03, 3, "steel", DRK, cap=False)
case(tip - [0, 3.3, 0], turned(24, 4, 6), 1.2, 3, False)

# ---- out on the mountain: beacons that show the way over the lips ------------------------------------------
def beacon(z, u, high, tint, light, strength=18):
    """A sea mark on four splayed legs, a cage and a lamp."""
    p, g = X3(z, u, -.6), props[chunk(z)]
    e = lambda k, y, r: p + np.array([math.cos(k * np.pi / 2 + .785) * r, y, math.sin(k * np.pi / 2 + .785) * r])
    rr = lambda y: 2.1 - 1.5 * y / high
    lv = np.linspace(0, high, 4)
    for k in range(4):
        g.beam(e(k, 0, rr(0)), e(k, high, rr(high)), .22, .22, "steel", tint, bevel=0)
        for a, b in zip(lv[:-1], lv[1:]):
            g.beam(e(k, a, rr(a)), e(k + 1, b, rr(b)), .10, .10, "steel", tint, bevel=0), g.beam(e(k, b, rr(b)), e(k + 1, b, rr(b)), .12, .12, "steel", tint, bevel=0)
    c = p + [0, high, 0]
    g.lathe([(.7, -.15), (1.25, 0), (1.25, .14), (0, .16)], c, 8, "steel", tint)
    lamp_room(c + [0, .16, 0], .62, 1.25, (.2, .21, .23), light, tint, 6)
    for k in range(4):
        icicles([e(k, lv[2], rr(lv[2])), e(k + 1, lv[2], rr(lv[2]))], 3, .9, int(z) + k)
    LAMPS.append([*(c + [0, 1.2, 0]).round(2).tolist(), strength, 34, 2])
    walls[chunk(z)].box(p + [0, high / 2, 0], (2.4, high, 2.4), "stone", (1, 1, 1), None, 0)
    busy.append((p[0], z, 5))


for z, u, h, k in ((166, -40, 11, 0), (166, 40, 11, 1), (754, 40, 13, 1), (1008, -40, 14, 0), (1008, 40, 14, 1), (1176, -34, 15, 0), (1362, -42, 14, 0), (1362, 42, 14, 1), (1362 + K_, -42, 14, 0), (1362 + K_, 42, 14, 1)):
    if min(abs(u - float(f(z))) for f in WAYS) > 7:
        beacon(z, u, h, ((.82, .16, .11), (.12, .50, .28))[k], ((1.0, .34, .22), (.40, 1.0, .60))[k])

# ---- the start: a gate of two broken masts with signal flags ---------------------------------------------
zs, hw = 40.0, 15.0
tops = []
for sd in (-1, 1):
    p = X3(zs, sd * hw, -1.5)
    q = p + [-sd * .9, 11.5, 1.5]
    g = props[chunk(zs)]
    t = np.linspace(0, 1, 5)[:, None]
    g.tube(p + (q - p) * t, .46 - .22 * t[:, 0], 9, "beam", (.86, .72, .56), wobble=.04, seed=3)
    for y in (.2, .42, .66):
        g.tube([p + (q - p) * y, p + (q - p) * (y + .03)], .49 - .22 * y, 9, "steel", (.32, .30, .29), cap=False)
    for e in range(6):
        a = e * 1.05
        g.tube([q + [.14 * math.cos(a), -.2, .14 * math.sin(a)], q + [.2 * math.cos(a), r_h.uniform(.4, 1.6), .2 * math.sin(a)]], [.10, .02], 4, "beam", (1, .85, .66))
    y = p + (q - p) * .72
    g.tube([y + [-sd * .4, .3, 0], y + [sd * 5.4, -1.6, -.9]], [.2, .10], 7, "beam", (.78, .64, .50))
    sail(y + [sd * .4, -.1, -.1], y + [sd * 5.0, -1.6, -.9], 4.6, 1.1, (-.1, 0, .9), 5 + sd, .9, .3)
    shrouds(q - [0, 1.2, 0], X3(zs - 3, sd * (hw + 6), -.2), X3(zs + 4, sd * (hw + 6), -.2))
    lantern(y + [-sd * .9, -.8, -.4], 1.0, strength=14, reach=22)
    walls[chunk(zs)].tube([p, q], .5, 6, "stone")
    icicles([y, y + [sd * 5, -1.6, -.9]], 7, 1.0, 9 + sd)
    tops.append(q - [0, .9, 0])
    busy.append((p[0], zs, 6))
wire2 = lambda t: tops[0] + (tops[1] - tops[0]) * t - np.array([0, 5.2, 0]) * t * (1 - t)
props[chunk(zs)].tube([wire2(t) for t in np.linspace(0, 1, 11)], .04, 4, "steel", (.12, .12, .14), cap=False)
for k in range(15):
    a, b = wire2(.06 + k * .06), wire2(.06 + k * .06 + .042)
    m_, c1, c2 = (a + b) / 2, SIGNAL[k % 4], SIGNAL[(k * 3 + 1 + k // 4) % 4]
    dn = np.array([0, -1.15, 0])
    flutter(props[chunk(zs)], [a, m_, m_ + dn, a + dn], c1), flutter(props[chunk(zs)], [m_, b, b + dn, m_ + dn], c2)
(OUT / "shafts.json").write_text(json.dumps([[round(float(v), 2) for v in q] for q in SHAFTS]))
(OUT / "beam.json").write_text(json.dumps([round(float(q), 2) for q in BEAM]))
