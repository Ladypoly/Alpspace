"""What tells the story of the Village Run (output/long_village/plan.md): one bell at five places on its way home, the wrecked sledge and the new one, the broken belfry and the white tower.
Run by village_dress.py inside slope_build.py's own names, after village_new.py. The bell has the same size and look wherever it stands."""
SIZE = .92  # the bell in the herdsmen's gate; all others are the same one
FIR, BOW = (.13, .27, .12), (.80, .07, .06)


def footing(z, u, turn=0.0, long=5.5, wide=2.0, sink=.12):
    """Place and frame of something that lies on the slope: columns across, up, down the hill."""
    x, z0 = float(vc.centre(z)) + u, float(z)
    f = rot_y(float(vc.yaw(z)) + turn) @ np.array([0, 0, 1.0])
    s = np.cross(U3, f)
    h = lambda a, b: gy(x + s[0] * a + f[0] * b, z0 + s[2] * a + f[2] * b)
    q = [(a, b, h(a, b)) for a in (-wide, 0, wide) for b in np.linspace(-long, long, 7)]
    A = np.array([(a, b, 1) for a, b, _ in q])
    ka, kb, c = np.linalg.lstsq(A, np.array([y for *_, y in q]), rcond=None)[0]
    lift = max(0.0, float((np.array([y for *_, y in q]) - A @ [ka, kb, c]).max())) * .55
    F = f + U3 * kb
    F /= np.linalg.norm(F)
    S = s + U3 * ka
    n = np.cross(F, S)
    n /= np.linalg.norm(n)
    S = np.cross(n, F)
    return np.array([x, c + lift - sink, z0]), np.stack([S, n, F], 1)


def garland(g, a, b, sag=1.0, bows=3, r=.25):
    """A rope of fir sprigs between two points, with red bows."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    m = max(4, int(np.linalg.norm(b - a) / 1.6))
    t = np.linspace(0, 1, m + 1)
    p = a + (b - a) * t[:, None] - U3 * (sag * 4 * t * (1 - t))[:, None]
    g.tube(p, r * (1 + .28 * np.sin(np.arange(m + 1) * 2.4)), 6, "planks", FIR, wobble=.35, seed=int(abs(a[2]) * 3) % 999)
    f = (b - a) / np.linalg.norm(b - a)
    out = np.cross(f, U3)
    for k in range(bows):
        i = int(round((k + .5) / bows * m))
        for e in (-1, 1):
            g.poly([p[i], p[i] + f * e * .62 + U3 * .26 + out * .14, p[i] + f * e * .62 - U3 * .26 + out * .14], "steel", BOW)
            g.poly([p[i], p[i] + f * e * .62 - U3 * .26 + out * .14, p[i] + f * e * .62 + U3 * .26 + out * .14], "steel", BOW)
            g.poly([p[i] + out * .06, p[i] + f * e * .1 - U3 * .9 + out * .1, p[i] + f * e * .34 - U3 * .85 + out * .1], "steel", BOW)
            g.poly([p[i] + out * .06, p[i] + f * e * .34 - U3 * .85 + out * .1, p[i] + f * e * .1 - U3 * .9 + out * .1], "steel", BOW)


def runner(g, L, x, tint, seed=0, a=-5.8, torn=False):
    """One runner, its nose curled up, an iron shoe under it. L: place of a point of the sledge."""
    line = [(a, .30), (-2.5, .26), (1.5, .26), (4.2, .36), (5.7, .95), (6.5, 2.0), (6.5, 3.0), (5.9, 3.55), (5.25, 3.35)]
    g.tube([L(x, y, z) for z, y in line], [.27, .27, .27, .27, .25, .23, .20, .17, .13], 9, "beam", tint, seed=seed)
    for (z0, y0), (z1, y1) in zip(line[:4], line[1:5]):
        g.beam(L(x, y0 - .26, z0), L(x, y1 - .26, z1), .34, .09, "steel", (.45, .42, .42), bevel=0, seed=seed)
    for z in (-4.4, -1.6, 1.4) if not torn else (-4.4, 1.4):
        g.beam(L(x, .4, z), L(x * .97, 1.75, z), .34, .34, "beam", tint, bevel=.04, seed=seed + int(z))
        g.beam(L(x, .5, z + .9), L(x * .97, 1.6, z + .1), .2, .2, "beam", tint, bevel=0, seed=seed + int(z) + 5)


def sledge(z, u, turn, tint, frame_=True, deck=True, torn=False, place=None, seed=0):
    """The great sledge, 12 m long. Returns the place of its points and where a bell hangs in it."""
    o, R = place or footing(z, u, turn)
    g = props[chunk(o[2])]
    L = lambda x, y, zz_: o + R @ np.array([x, y, zz_])
    for s in (-1, 1):
        if not (torn and s > 0):
            runner(g, L, s * 2.25, tint, seed + 3 * s)
        g.beam(L(s * 2.2, 1.9, -5.0), L(s * 2.2, 1.9, 3.6), .36, .36, "beam", tint, bevel=.05, seed=seed + s)
    for k, zz_ in enumerate((-4.6, -1.7, 1.3, 3.2)):
        g.beam(L(-2.9, 2.2, zz_), L(2.9, 2.2, zz_), .38, .34, "beam", tint, bevel=.05, seed=seed + k)
    if deck:
        for k in range(7):
            if torn and k in (1, 4, 5):
                continue
            x = -2.5 + k * .83
            g.beam(L(x, 2.45, -5.1 + .2 * (k % 3)), L(x, 2.45, 3.7 - .25 * (k % 2)), .74, .12, "planks", tint, tuple(R[:, 1]), 0, seed=seed + k)
        g.soft_slab(L(0, 2.5, -4.2), (4.6, .22, 1.4), R, (4, 2), .1, seed=seed)
    hang = None
    if frame_:
        for s in (-1, 1):
            for e in (-1, 1):
                g.beam(L(s * 2.75, 2.3, e * 2.9 - .4), L(s * 2.75, 10.5, e * .25 - .4), .36, .36, "beam", tint, tuple(R[:, 0]), .05, seed + s + e)
            g.beam(L(s * 2.75, 5.2, -2.3), L(s * 2.75, 5.2, 1.5), .24, .28, "beam", tint, bevel=.03, seed=seed + 8)
        g.beam(L(-3.6, 10.6, -.4), L(3.6, 10.6, -.4), .55, .6, "beam", tint, bevel=.07, seed=seed + 9)
        g.soft_slab(L(0, 10.95, -.4), (7.4, .3, .85), R, (7, 2), .14, seed=seed + 1)
        hang = L(0, 10.0, -.4)
    if place is None:
        walls[chunk(o[2])].box(L(0, 3.0 if not frame_ else 5.4, -.3), (5.4, 5.6 if not frame_ else 10.6, 11.0), "stone", R=R, bevel=0)
        g.soft_slab(L(0, -.25, -5.9), (6.2, .75, 2.2), R, (6, 3), .4, seed=seed + 4, rough=.12)  # drifted in behind
        busy.append((o[0], o[2], 9.0))
    return g, L, R, hang


def dressed(g, L, R, hang):
    bell_shape(g, hang, SIZE, R=R)
    for k in range(2):
        g.box(hang + R @ np.array([0, .1 - .95 * k, 0]), (1.5 - .5 * k, 1.0, .5), "planks", (.45, .22, .12), R, .05)
    for s in (-1, 1):
        garland(g, L(s * 3.0, 10.5, -.4), L(s * 3.0, 2.8, 3.3), .5, 3)
        garland(g, L(s * 3.0, 10.5, -.4), L(s * 3.0, 2.8, -4.7), .5, 3)
    garland(g, L(-3.3, 10.4, .1), L(3.3, 10.4, .1), .8, 3)


# --- the top: ready to go, a rope to the winch holds it ----------------------------------------------------------------------------------------
g, L, R, hang = sledge(43.0, -15.5, 0, (.86, .60, .42), seed=11)
dressed(g, L, R, hang)
w0 = at(29.5, -15.5)
for s in (-1, 1):
    post(g, w0 + [s * 1.3, -1.2, 0], w0 + [s * 1.05, 2.9, 0], .46, OLD, seed=s + 2)
    g.lathe([(0, -.12), (.95, -.12), (.95, .12), (0, .12)], w0 + [s * .85, 1.7, 0], 14, "planks", OLD, np.array([[0, 1, 0], [1, 0, 0], [0, 0, 1.0]]))
g.lathe([(.42, -.8), (.50, 0), (.42, .8)], w0 + [0, 1.7, 0], 12, "planks", (.80, .66, .42), np.array([[0, 1, 0], [1, 0, 0], [0, 0, 1.0]]))
g.soft_slab(w0 + [0, 2.95, 0], (3.0, .3, .7), None, (4, 2), .12, seed=5)
rope = np.array([w0 + [0, 2.1, .3], (w0 + [0, 2.1, 0] + L(0, 1.9, -5.0)) / 2 - U3 * .35, L(0, 1.9, -5.0)])
g.tube(rope, .11, 6, "planks", (.85, .70, .45), cap=False)
solid_box(w0 - [0, 1, 0], np.eye(3), (2.8, 4.2, 1.2))
busy.append((w0[0], w0[2], 4.0))

# --- the blue gully: the rope did not hold ------------------------------------------------------------------------------------------------------
zc, uc = 139.0, float(vc.floor_w(139)) + .5
c = at(zc, uc)
g = props[chunk(zc)]
post(g, c - [0, 1.5, 0], c + [.7, 3.2, .6], .62, OLD, seed=41)
for k in range(6):  # torn wood where it broke
    a = k * 1.05
    g.beam(c + [.62 + .2 * math.cos(a), 3.1, .5 + .2 * math.sin(a)], c + [.75 + .3 * math.cos(a), 3.7 + .35 * (k % 3), .7 + .3 * math.sin(a)], .12, .09, "beam", PALE, bevel=0, seed=k)
g.tube([c + [.3, 1.5, .5], c + [-.8, .7, 1.6], at(zc + 4, uc - 1.6, .12), at(zc + 8, uc - .6, .10), at(zc + 11, uc - 2.0, .12)], .11, 6, "planks", (.85, .70, .45), seed=6)
for k in range(5):
    q = at(zc + 11, uc - 2.0, .12)
    g.tube([q, q + [-.25 + .12 * k, .10 + .05 * (k % 2), .6 + .1 * (k % 3)]], .035, 4, "planks", (.90, .76, .50), cap=False)
garland(g, c + [.6, 2.4, .5], at(zc - 4, uc + 1.5, .5), .4, 2)
solid_box(c - [0, 1, 0], np.eye(3), (1.0, 4.0, 1.0))
busy.append((c[0], zc, 4.0))


# --- the village: the old belfry with its broken beam, dressed for a bell that has not come -----------------------------------------------------
def old_belfry(z, u):
    c = at(z, u)
    g = props[chunk(z)]
    R = rot_y(float(vc.yaw(z)) + (24 if u < 0 else -24))
    P = lambda x, y, zz_: c + R @ np.array([x, y, zz_])
    m = Masonry(g, P(0, -2.5, 0), R[:, 0], R[:, 2])
    m.block(-4.2, 4.2, 0, 4.6, -3.2, 3.2, tint=(1, .97, .93))
    g.soft_slab(P(0, 2.05, 0), (8.6, .45, 6.6), R, (6, 5), .28, seed=61, rough=.1)
    for s in (-1, 1):
        for e in (-1, 1):
            post(g, P(s * 3.3, 1.8, e * 2.2), P(s * 2.9, 12.4 - .7 * (s > 0), e * .9), .44, OLD, seed=s + e)
        g.beam(P(s * 3.2, 5.2, -1.9), P(s * 3.2, 5.2, 1.9), .3, .3, "beam", OLD, bevel=.04, seed=7 + s)
        for e in (-1, 1):
            post(g, P(s * 3.2, 2.4, e * 2.0), P(s * 3.1, 8.0, -e * 1.4), .22, OLD, seed=9 + s)
    # the head beam has cracked: two halves hang into the gap, the ends torn
    for s in (-1, 1):
        a, b = P(s * 3.9, 12.5 - .7 * (s > 0), 0), P(s * .55, 9.6 + .7 * (s < 0), .2 * s)
        g.beam(a, b, .6, .66, "beam", OLD, bevel=.07, seed=12 + s)
        f = (b - a) / np.linalg.norm(b - a)
        for k in range(6):
            q = b + np.array([0, .24 * math.sin(k * 1.05), .22 * math.cos(k * 1.05)])
            g.beam(q - f * .1, q + f * (.35 + .22 * (k % 3)), .14, .10, "beam", PALE, bevel=0, seed=k)
        dy = -1.15 - .7 * (s > 0)
        roof = [P(s * 4.6, 12.3 + dy, -2.7), P(s * 4.6, 12.3 + dy, 2.7), P(s * .9, 14.5 + dy, 2.7), P(s * .9, 14.5 + dy, -2.7)]
        for e in (-1, 1):  # rafters from the post's head up to where the ridge was
            g.beam(P(s * 4.7, 12.0 + dy, e * 1.5), P(s * .7, 14.38 + dy, e * 1.5), .26, .3, "beam", OLD, bevel=.04, seed=31 + s + e)
            g.beam(P(s * 2.9, 11.7 + .35 * (s < 0), e * .95), P(s * 1.5, 13.8 + dy, e * 1.5), .2, .2, "beam", OLD, bevel=0, seed=33 + s + e)
        facing(g, roof, U3, "roof", (.85, .8, .78), R[:, 2])
        facing(g, [q - U3 * .1 for q in roof], -U3, "planks", OLD, R[:, 2])
        d = (roof[3] - roof[0]) / np.linalg.norm(roof[3] - roof[0])
        nn = np.cross(R[:, 2], d) * (1 if np.cross(R[:, 2], d)[1] > 0 else -1)
        g.soft_slab((roof[0] + roof[2]) / 2 + nn * .02, (np.linalg.norm(roof[3] - roof[0]) + .2, .42, 5.4), np.stack([d, nn, np.cross(d, nn)], 1), (4, 5), .2, seed=66 + s)
    for e in (-1, 1):
        garland(g, P(-3.3, 11.0, e * 1.6), P(3.3, 10.4, e * 1.6), 1.6, 3)
        lantern(P(-2.6, 7.4, e * 2.3), 1.5, 14)
        lantern(P(2.6, 7.2, e * 2.3), 1.5, 14)
        for s in (-1, 1):
            g.beam(P(s * 3.1, 8.6, e * 1.2), P(s * 2.3, 8.6 - .1 * s, e * 2.4), .14, .14, "beam", OLD, bevel=0)
    solid_box(P(0, -2.5, 0), R, (8.4, 14.0, 6.4))
    busy.append((c[0], z, 8.0))


old_belfry(1338.0, 47.5)

# --- the frozen falls: a runner stands in the snow ----------------------------------------------------------------------------------------------
o, R = footing(1876.0, -47.0, 28, 3, 1.5)
T = R @ rot_y(0) @ np.array([[1, 0, 0], [0, math.cos(-.95), -math.sin(-.95)], [0, math.sin(-.95), math.cos(-.95)]])  # nose up, tail deep in the drift
g = props[chunk(1876)]
Lr = lambda x, y, zz_: o + R @ np.array([0, 2.0, 0]) + T @ np.array([x, y, zz_])
runner(g, Lr, 0.0, (.80, .56, .40), 71, torn=True)
g.beam(Lr(0, 1.75, -1.6), Lr(1.9, 1.9, -1.2), .34, .32, "beam", (.80, .56, .40), bevel=.04, seed=72)
garland(g, Lr(0, 2.6, 6.2), Lr(.8, 1.4, -.5), .7, 3)
g.soft_slab(o + [0, -.2, 0], (5.2, 1.3, 5.0), R, (6, 6), .5, seed=73, rough=.16)
walls[chunk(1876)].box(Lr(0, 1.2, 1.6), (1.0, 3.0, 9.5), "stone", R=T, bevel=0)
busy.append((o[0], o[2], 7.0))

# --- the mill: here it ended --------------------------------------------------------------------------------------------------------------------
o, R = footing(2690.0, -28.5, 52, 4, 2)
lean = math.radians(9)
R2 = R @ np.array([[math.cos(lean), -math.sin(lean), 0], [math.sin(lean), math.cos(lean), 0], [0, 0, 1.0]])
g, L, _, _ = sledge(0, 0, 0, (.78, .54, .38), frame_=False, torn=True, place=(o - R[:, 1] * .55, R2), seed=81)
for s, h in ((-1, 6.4), (1, 4.3)):  # what is left of the frame
    g.beam(L(s * 2.75, 2.3, 2.5), L(s * 2.75, h, .9), .36, .36, "beam", (.78, .54, .38), bevel=.05, seed=84 + s)
garland(g, L(-2.75, 6.2, 1.0), L(2.4, 2.6, -3.6), .8, 3)
garland(g, L(2.6, 2.7, 3.0), L(4.6, .9, 5.5), .3, 1)
g.soft_slab(o + R @ np.array([2.2, -.3, -1]), (5.4, 1.2, 8.5), R, (5, 7), .5, seed=86, rough=.14)
walls[chunk(o[2])].box(L(0, 1.7, -.3), (6.0, 4.0, 11.0), "stone", R=R2, bevel=0)
busy.append((o[0], o[2], 9.0))


# --- the alm: drying racks full of hay on both sides of the ricks -------------------------------------------------------------------------------
def rack(z0, z1, u):
    """Poles between posts, hay hung over them, snow on the top one."""
    n = max(1, round((z1 - z0) / 5.5))
    zz_ = np.linspace(z0, z1, n + 1)
    pts = [at(z, u) for z in zz_]
    for k, p in enumerate(pts):
        g = props[chunk(p[2])]
        post(g, p - [0, 1, 0], p + [0, 3.9, 0], .24, OLD, seed=k)
        for s in (-1, 1):
            g.beam(p + [s * 1.3, -.4, 0], p + [0, 2.9, 0], .14, .14, "beam", OLD, bevel=0, seed=k + s)
    for k, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        g = props[chunk(a[2])]
        f = (b - a) / np.linalg.norm(b - a)
        s = np.cross(U3, f)
        for h in (1.15, 2.25, 3.35):
            q = [a + (b - a) * t + U3 * (h + r_.uniform(-.05, .05)) for t in (-.02, .25, .5, .75, 1.02)]
            g.tube(q, [.34, .46, .40, .47, .34], 7, "snow", (1.0, .76, .32), wobble=.3, seed=k * 7 + int(h))
            for e in (-1, 1):
                for j in range(4):  # it hangs down in locks, each a different length
                    lo = [.80 + .34 * r_.random() for _ in range(2)]
                    marble(g, [q[j] + s * e * .37, q[j + 1] + s * e * .37, q[j + 1] + s * e * .22 - U3 * lo[0], q[j] + s * e * .22 - U3 * lo[1]], s * e, tuple(np.array([.98, .70, .27]) * r_.uniform(.82, 1.08)), U3, (r_.random(), r_.random()))
        g.soft_slab((a + b) / 2 + U3 * 3.62, (.95, .34, np.linalg.norm(b - a) * 1.02), np.stack([s, np.cross(f, s), f], 1), (2, 6), .16, seed=k + int(z0), rough=.12)
        walls[chunk(a[2])].beam(a + U3 * 1.8, b + U3 * 1.8, .9, 4.4, "stone", bevel=0)
        busy.append((*((a + b) / 2)[[0, 2]], 4.0))


for z0, z1, u in ((2952, 2974, 43.0), (3000, 3028, 43.5), (3052, 3080, 43.5), (2976, 2994, 20.5), (3030, 3048, 20.5)):
    rack(z0, z1, u)


# --- the golden larches: they build a new sledge ------------------------------------------------------------------------------------------------
def log_pile(z, u, turn, n=4, length=9.0, seed=0):
    o, R = footing(z, u, turn, length / 2, n * .55, .05)
    g = props[chunk(z)]
    q = np.random.default_rng(seed)
    for row in range(n):
        for k in range(n - row):
            x, y = (k - (n - row - 1) / 2) * 1.08, .5 + row * .92
            a, b = q.uniform(-.4, .4, 2)
            g.tube([o + R @ np.array([x, y, -length / 2 + a]), o + R @ np.array([x, y, length / 2 + b])], q.uniform(.47, .53), 9, "beam", (.98, .70, .46), wobble=.05, seed=seed + row * 5 + k)
    g.soft_slab(o + R @ np.array([0, .5 + n * .92 - .55, 0]), (1.5, .4, length * .92), R, (3, 7), .25, seed=seed, rough=.12)
    solid_box(o, R, (n * 1.08, n * .95, length))
    busy.append((o[0], o[2], length * .62))


zc, uc = 3524.0, -(float(vc.floor_w(3524)) - 2.0)
g, L, R, _ = sledge(zc, uc, 6, PALE, frame_=False, deck=False, seed=91)
for s, k in ((-1, 0), (1, 1)):  # shavings and a saw horse
    g.beam(L(s * 1.6, 2.45, -2.2), L(s * 1.6, 2.45, 2.6), .7, .12, "planks", PALE, tuple(R[:, 1]), 0, seed=k)
log_pile(3500.0, -(float(vc.floor_w(3500)) + 1.0), 4, 4, 10.0, 5)
log_pile(3544.0, -(float(vc.floor_w(3544)) + 1.0), 10, 3, 9.0, 15)
log_pile(3212.0, -(float(vc.floor_w(3212)) + 2.0), 0, 4, 10.0, 25)
log_pile(3432.0, float(vc.floor_w(3432)) + 2.0, -6, 4, 10.0, 35)
for k, (z, u) in enumerate(((3300, -34), (3330, -20), (3388, -34), (3350, 34), (3376, 17), (3506, -20), (3534, 24), (3515, 30))):  # stumps
    if min(abs(u - float(f(z))) for f in WAYS) < 6:
        continue
    p = at(z, u)
    g = props[chunk(z)]
    g.tube([p - U3, p + U3 * .55], [.72, .56], 11, "beam", (.80, .52, .34), seed=k, wobble=.08)
    g.lathe([(.55, .56), (0, .57)][::-1], p, 11, "planks", PALE)
    g.soft_slab(p + U3 * .56, (.95, .22, .95), None, (3, 3), .14, seed=k)
    solid_box(p - U3, np.eye(3), (1.1, 1.6, 1.1))
    busy.append((p[0], z, 2.0))


# --- the marble hall: a bell of stone, half out of its block ------------------------------------------------------------------------------------
def stone_bell(z, u):
    c = at(z, u)
    g = props[chunk(z)]
    R = rot_y(float(vc.yaw(z)))
    y0 = min(gy(c[0] + a, z + b) for a in (-3, 3) for b in (-3, 3)) - .5
    c[1] = y0
    cut_block(g, c, R, (6.2, 3.0, 6.2), 611, course=1.5, snow=0, marks=True)
    pale = np.array([.86, .80, .72])
    prof = [(0, 0), (1.95, 0), (2.28, .05), (2.34, .35), (2.16, .65), (2.06, 1.4), (1.90, 3.0), (1.74, 4.3), (1.50, 5.2), (1.0, 5.75), (0, 5.9)]
    ang = np.linspace(0, 2 * math.pi, 27)
    ring = lambda r, y: [c + [0, 3.0, 0] + R @ np.array([math.cos(q) * r, y, math.sin(q) * r]) for q in ang]
    for (r0, h0), (r1, h1) in zip(prof[1:-1], prof[2:]):
        A_, B_ = ring(r0, h0), ring(max(r1, .02), h1)
        for k in range(26):
            out = R @ np.array([math.cos(ang[k] + .12), .25, math.sin(ang[k] + .12)])
            marble(g, [A_[k], A_[k + 1], B_[k + 1], B_[k]], out, tuple(pale), A_[k + 1] - A_[k], (k * .042, .3))
    for y, r in ((1.05, 2.13), (3.9, 1.83)):
        g.lathe([(r, y - .12), (r + .11, y), (r, y + .12)], c + [0, 3.0, 0], 26, "snow", tuple(pale * 1.05), R)
    cut_block(g, c + R @ np.array([0, 3.0, 1.55]), R, (4.9, 4.6, 2.2), 613, course=1.55, snow=0, marks=True)  # the half nobody has cut yet
    for s in (-1, 1):
        for e in (-1, 1):
            q = c + R @ np.array([s * 3.7, 0, e * 3.4])
            post(g, [q[0], gy(q[0], q[2]) - .5, q[2]], q + [0, 9.3, 0], .2, PALE, seed=s + e)
        for h in (4.6, 8.4):
            g.beam(c + R @ np.array([s * 3.7, h, -3.8]), c + R @ np.array([s * 3.7, h, 3.8]), .18, .18, "beam", PALE, bevel=0, seed=int(h))
    for h in (4.6, 8.4):
        g.beam(c + R @ np.array([-4.1, h, -3.4]), c + R @ np.array([4.1, h, -3.4]), .18, .18, "beam", PALE, bevel=0, seed=int(h) + 1)
    for k in range(3):
        g.beam(c + R @ np.array([-3.4 - .42 * k + .42, 4.76, -3.7]), c + R @ np.array([-3.4 - .42 * k + .42, 4.76, 3.7]), .4, .08, "planks", PALE, bevel=0, seed=k)
    lantern(c + R @ np.array([3.2, 7.4, -3.4]), 2.0, 16)
    solid_box(c, R, (7.6, 9.0, 7.4))
    busy.append((c[0], z, 6.0))


stone_bell(4048.0, -17.4)

# --- the lantern road: the bell sets off again, everybody lights its way ------------------------------------------------------------------------
g, L, R, hang = sledge(4121.0, -(float(vc.floor_w(4121)) + 2.0), 4, PALE, seed=101)
dressed(g, L, R, hang)
rows = {s: [] for s in (-1, 1)}
for k, z in enumerate(np.arange(4166.0, 4336.0, 21.0)):
    for s in (-1, 1):
        u = s * (float(vc.floor_w(z)) + .6)
        if vc.in_cut(z, u, 2.5):
            rows[s].append(None)
            continue
        beacon(z, u, 6.2)
        rows[s].append(at(z, u, 6.3))
for s, q in rows.items():
    for a, b in zip(q[:-1], q[1:]):
        if a is not None and b is not None:
            garland(props[chunk(a[2])], a, b, 1.7, 3, .24)
            for t in (.22, .5, .78):  # lanterns in the garland; the bake gets the light of those on the poles only
                lantern(a + (b - a) * t - U3 * (1.7 * 4 * t * (1 - t) + 1.25))
                LAMPS.pop()


# --- the finish: home ---------------------------------------------------------------------------------------------------------------------------
def white_tower(z, u):
    c = at(z, u)
    g = props[chunk(z)]
    R = np.eye(3)
    c[1] = min(gy(c[0] + a, z + b) for a in (-5, 5) for b in (-5, 5)) - .8
    cut_block(g, c, R, (10.4, 3.0, 10.4), 701, course=1.5, snow=.35, marks=False)
    cut_block(g, c + [0, 2.9, 0], R, (8.2, 13.2, 8.2), 702, course=2.2, snow=0, marks=False)
    y = c[1] + 16.0
    for a in range(4):  # four piers of cut stone, the bell between them
        x, zz_ = (-1, 1)[a % 2] * 3.3, (-1, 1)[a // 2] * 3.3
        cut_block(g, [c[0] + x, y, z + zz_], R, (1.7, 9.6, 1.7), 710 + a, course=2.4, snow=0, marks=False)
    g.box([c[0], y + .1, z], (9.0, .5, 9.0), "snow", tuple(MARBLE * 1.25), None, .06)
    top = y + 9.6
    g.box([c[0], top + .35, z], (9.6, .9, 9.6), "snow", tuple(MARBLE * 1.25), None, .08)
    for k in range(4):
        q = [np.array([math.cos(b), 0, math.sin(b)]) * 7.3 for b in (k * math.pi / 2 + math.pi / 4, (k + 1) * math.pi / 2 + math.pi / 4)]
        out = (q[0] + q[1]) / 2
        for h0, h1, r0, r1 in ((0, 2.2, 1.0, .62), (2.2, 8.4, .62, .02)):  # a roof that sweeps out at its foot, snow on it
            facing(g, [np.array([c[0], top + .8 + h0, z]) + q[0] * r0, np.array([c[0], top + .8 + h0, z]) + q[1] * r0, np.array([c[0], top + .8 + h1, z]) + q[1] * r1, np.array([c[0], top + .8 + h1, z]) + q[0] * r1], out + U3 * 3, "roof" if h0 else "snow", (.80, .62, .55) if h0 else (1, 1, 1), q[1] - q[0])
        g.soft_slab(np.array([c[0], top + .72, z]) + out * .98, (1.5 if k % 2 else 10.2, .4, 10.2 if k % 2 else 1.5), None, (2 if k % 2 else 8, 8 if k % 2 else 2), .25, seed=720 + k)
    g.lathe([(.30, 0), (.16, .5), (.34, .85), (.34, 1.15), (0, 1.5)], [c[0], top + 9.1, z], 10, "steel", (.95, .70, .26))
    g.beam([c[0] - 4.0, top - .5, z], [c[0] + 4.0, top - .5, z], .7, .7, "beam", OAK, bevel=.07, seed=3)
    bell_shape(g, [c[0], top - 1.1, z], SIZE)
    for e in (-1, 1):
        garland(g, [c[0] - 4.9, y + 9.2, z + e * 4.9], [c[0] + 4.9, y + 9.2, z + e * 4.9], 1.5, 3)
        garland(g, [c[0] + e * 4.9, y + 9.2, z - 4.9], [c[0] + e * 4.9, y + 9.2, z + 4.9], 1.5, 3)
        for s in (-1, 1):
            lantern([c[0] + s * 2.2, y + 7.4, z + e * 4.35], 2.4, 20)
            g.beam([c[0] + s * 2.4, y + 8.5, z + e * 3.3], [c[0] + s * 2.2, y + 8.5, z + e * 4.5], .16, .16, "beam", OLD, bevel=0)
    # a door, steps, a wreath over it
    g.box([c[0], c[1] + 5.0, z - 4.15], (2.6, 4.2, .3), "planks", OAK, None, .05)
    for s in (-1, 1):
        g.box([c[0] + s * 1.55, c[1] + 5.0, z - 4.2], (.5, 4.4, .5), "stone", (1.1, 1.05, 1), None, .05)
    g.box([c[0], c[1] + 7.4, z - 4.2], (3.8, .6, .6), "stone", (1.1, 1.05, 1), None, .06)
    q = np.linspace(0, 2 * math.pi, 9)
    g.lathe([(1.35 + .3 * math.cos(w), .3 * math.sin(w)) for w in q], [c[0], c[1] + 10.2, z - 4.35], 18, "planks", FIR, np.array([[1.0, 0, 0], [0, 0, 1], [0, -1, 0]]))
    solid_box(c, R, (9.0, 26.0, 9.0))
    say("white tower", round(top + 10 - c[1], 1), "m high")


white_tower(vc.FINISH + 74.0, 0.0)
say("the story stands")
