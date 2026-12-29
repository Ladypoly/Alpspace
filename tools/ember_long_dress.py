"""What only Ember Bowl has: lava, basalt columns, the lava tube, the Forge, the Glacier and the Frost Tube, the old lift, geysers, hot springs, its signs. Run by slope_build.py inside its own names."""
exec(compile((ROOT / "tools/slope_caves.py").read_text(encoding="utf-8"), "slope_caves.py", "exec"))
SR = vc.S
K, CUT = vc.K, vc.CUT  # the finale lies K metres further down than when these numbers were written
later = lambda rows: [(q[0] + K, *q[1:]) if q[0] > CUT else q for q in rows]


# ---- lava ------------------------------------------------------------------
road = {r["id"]: r for r in SR.roads}
LAVA_AT = []  # z, x, half width: the page knows where a board gets hot
zz = np.arange(897.0, 1237, 3.0)
cx = vc.centre(zz)
for sg, name in ((-1, "west_wall"), (1, "ember_run")):  # two arms round the island
    r = road[name]
    on = r["u"](zz)
    inner = 17.5 + 1.5 * noise(zz, zz * 0, 14, 5)
    outer = np.maximum(np.abs(on) - r["w"] - 3.2 + 1.2 * noise(zz, zz * 0, 11, 6), inner + 2.2)
    k = smooth(898, 930, zz) * (1 - smooth(1190, 1234, zz))
    mid, half = (inner + outer) / 2, np.minimum((outer - inner) / 2, 9.0) * k + .05
    t = np.linspace(-1, 1, 9)
    xx = cx[:, None] + sg * (mid[:, None] + t * half[:, None])
    q = vc.terrain(xx, np.repeat(zz[:, None], 9, 1))
    level = q.min(1) + .5
    level = np.convolve(np.pad(level, 2, "edge"), np.ones(5) / 5, "valid")
    flow(np.stack([xx, level[:, None] - .22 * t ** 2, np.repeat(zz[:, None], 9, 1)], -1), zz - zz[0], t, np.abs(t) ** 3, 1.0)
    LAVA_AT.append([[float(a), float(b), float(c)] for a, b, c in zip(zz[4:-4:6], (cx + sg * mid)[4:-4:6], half[4:-4:6] * .9)])
    for j in range(3, len(zz) - 3, 5):  # broken crust along both banks
        for e, off in ((inner[j] - 1.2, 0), (outer[j] + 1.2, 1)):
            if half[j] > 1.5 and rng.random() < .62:
                x = cx[j] + sg * e
                put_rock(("boulder_a", "boulder_b")[(j + off) % 2], x, gy(x, zz[j]) - .2, float(zz[j] + rng.uniform(-3, 3)), rng.uniform(0, 360), (rng.uniform(.6, 1.2), rng.uniform(.35, .6), rng.uniform(.6, 1.0)))
POOLS = [(228, -62, 34, 14), (238, 64, 38, 15)]
for z0, u0, a, b in POOLS:  # the crater's own lakes
    th, rr0 = np.linspace(0, 2 * np.pi, 49), np.array([0, .18, .36, .54, .7, .84, .94, 1.0])
    wob = 1 + .16 * np.sin(3 * th + z0) + .08 * np.sin(5 * th)
    Z = z0 + a * rr0[:, None] * wob * np.cos(th)
    X = vc.centre(Z) + u0 + b * rr0[:, None] * wob * np.sin(th)
    Y = np.array([[snow_at(x, q) for x, q in zip(a_, b_)] for a_, b_ in zip(X, Z)]) + (.6 - .8 * rr0 ** 6)[:, None]  # the crater floor falls 6 m along a lake: the lava lies on it, its edge under the snow
    v, f = sheet(np.stack([X, Y, Z], -1))
    col = np.ones((len(v), 4)) * [0, .25, 0, 1]
    col[:, 0] = np.repeat(rr0 ** 4, 49)
    lava[chunk(z0)].append((v, toward(v, f, UP), np.stack([X.ravel() / 9, Z.ravel()], 1), col))
    LAVA_AT.append([[z0 + a * k, float(vc.centre(z0 + a * k)) + u0, b * math.sqrt(max(0, 1 - k * k)) * .95] for k in np.linspace(-.92, .92, 7)])
    for j, t in enumerate(np.linspace(0, 2 * np.pi, 21)[:-1]):
        p = (float(vc.centre(z0)) + u0 + (b + rng.uniform(0, 4)) * math.sin(t), z0 + (a + rng.uniform(0, 4)) * math.cos(t))
        put_rock(("boulder_a", "boulder_b", "cliff_c")[int(rng.integers(0, 5)) % 3 if j % 3 == 0 else j % 2], p[0], gy(*p) - .3, p[1], math.degrees(t) + 180, rng.uniform(.3, .75) * (1 if j % 3 else 1.3))
    busy.append((float(vc.centre(z0)) + u0, z0, a + 6))


def fall(z, sg, wide=3.2, length=66, tongue=False):
    """Lava down the wall of the crater, from high up into a pool, or running out in a tongue on the snow."""
    n = 34
    w = float(vc.floor_w(z))
    u = sg * np.linspace(w + length - 8, w - 8, n)
    zc = z + 4 * np.sin(np.linspace(0, 5, n) + z) + 2 * noise(np.linspace(0, 40, n), np.zeros(n), 7, z)
    half = np.interp(np.linspace(0, 1, n), [0, .15, .8, 1], [.5, wide * .5, wide, .3]) if tongue else np.interp(np.linspace(0, 1, n), [0, .15, 1], [.5, wide * .5, wide])
    if tongue and min(np.min(np.abs(u - f(zc))) for f in WAYS) < 12:
        return
    e = np.linspace(-1, 1, 5)
    Z = zc[:, None] + e * half[:, None]
    X = vc.centre(Z) + u[:, None]
    Y = np.array([[snow_at(x, q) for x, q in zip(a, b)] for a, b in zip(X, Z)]) + .30 - .2 * e ** 2
    P = np.stack([X, Y, Z], -1)
    along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[:, 2], axis=0), axis=1))])
    flow(P, along, e, np.abs(e) ** 2, 2.6)
    for j in range(4, n, 6):
        for s in (0, -1):
            if rng.random() < .7:
                put_rock(("boulder_b", "boulder_a")[j % 2], P[j, s, 0], P[j, s, 1] - .5, P[j, s, 2] + (-1.2 if s == 0 else 1.2), rng.uniform(0, 360), rng.uniform(.45, .9), hard=False)


for z, sg in ((205, -1), (262, 1), (300, -1), (344, 1), (236, 1), (254, -1)):
    fall(z, sg, 3.4 if z != 254 else 2.0, 66 if z not in (236, 254) else 44)
for z, sg, wide, length in later(((590, -1, 2.4, 52), (742, 1, 2.8, 58), (905, 1, 2.6, 56), (1085, -1, 2.6, 50), (1225, 1, 3.0, 60), (1362, -1, 2.8, 56), (1496, 1, 2.6, 54), (1608, -1, 3.2, 62), (1706, 1, 3.0, 60), (1838, -1, 2.8, 58), (1925, 1, 2.6, 52), (2098, 1, 2.4, 50))) + [(1760, -1, 2.6, 54), (2110, 1, 2.8, 58), (2360, -1, 2.6, 52), (2520, 1, 3.2, 62), (2604, -1, 3.0, 60), (2704, 1, 2.8, 56), (3806, 1, 2.8, 50), (3930, 1, 2.6, 50)]:  # the mountain bleeds all the way down
    fall(z, sg, wide, length, True)


def crack(z, u, head, length, wide, seed, depth=0):
    """A glowing split in the ground, laid on the finished snow."""
    r = np.random.default_rng(seed)
    n = max(3, int(length / 1.5))
    x, p, h = float(vc.centre(z)) + u, [], head
    for j in range(n):
        p.append((x, z))
        h += r.normal(0, .42)
        h += (head - h) * .3
        x, z = x + math.sin(h) * 1.5, z + math.cos(h) * 1.5
        if depth < 1 and 2 < j < n - 3 and r.random() < .13:
            crack(z, x - float(vc.centre(z)), h + r.choice((-1, 1)) * r.uniform(.6, 1.2), length * r.uniform(.2, .4), wide * .6, seed * 7 + j, depth + 1)
    p = np.array(p)
    if min(abs(p[:, 0] - vc.centre(p[:, 1]) - f(p[:, 1])).min() for f in WAYS) < 9:
        return
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    k = np.linspace(0, 1, n)
    w = wide * np.sin(np.pi * np.clip(k * .96 + .02, 0, 1)) ** .5 * (1 + .5 * r.uniform(-1, 1, n))
    e = np.array([-1.0, 0, 1])
    X, Z = p[:, 0, None] + d[:, 1, None] * e * w[:, None], p[:, 1, None] - d[:, 0, None] * e * w[:, None]
    Y = np.array([[snow_at(a, b) for a, b in zip(q, s)] for q, s in zip(X, Z)]) + .05 + .03 * depth + .02 * (seed % 3)  # where two cross, neither lies in the other
    flow(np.stack([X, Y, Z], -1), k * length, e, np.abs(e), .25)


r_ = np.random.default_rng(77)
for a, b, step, off in ((150, 345, 13, 5), (470, 860, 19, 6), (980, 1270, 20, 6), (1290, 1640, 16, 7), (1700, 2080, 19, 7), (2490, 2760, 17, 7), (3764, 4030, 21, 6), (1660 + K, 2160 + K, 18, 7)):
    for sg in (-1, 1):
        for z in np.arange(a, b, step):
            if r_.random() < .8:
                z = z + r_.uniform(-4, 4)
                u = sg * (float(vc.floor_w(z)) + r_.uniform(-6, 9))
                if not vc.in_cut(z, u, 10):
                    crack(z, u, r_.choice((0, np.pi)) + r_.normal(0, .5), r_.uniform(14, 40), r_.uniform(.22, .62), int(z * 10 + sg))

# ---- basalt ----------------------------------------------------------------


def columns(z, u, yaw, long, deep, high, r=1.05, seed=0, hard=True, rubble=3):
    """A stand of six-sided basalt columns, tallest at the back, broken off in steps. yaw: the way its front looks."""
    g = np.random.default_rng(seed + int(z * 3) + int(u))
    foot = at(z, u)
    R = rot_y(yaw)
    ax, out = R[:, 0], R[:, 2]
    n, m = int(long / (1.5 * r)) + 1, int(deep / (math.sqrt(3) * r)) + 1
    where, tops = {}, {}
    ph = g.uniform(0, 9)
    for i in range(n):
        for j in range(m):
            a = (i - (n - 1) / 2) * 1.5 * r
            o = (j + (i % 2) / 2 - (m - 1) / 2) * math.sqrt(3) * r
            c = foot + ax * a + out * o
            back = max(0.0, 1 - (j + (i % 2) / 2) / max(m - 1, 1))
            e = abs(a) / (long / 2 + .01)
            h = high * (.22 + .78 * back ** .8) * (1 - .75 * e ** 3) * (1 + .22 * math.sin(i * .9 + ph) + g.uniform(-.13, .13))
            if g.random() < .07:
                h *= .55
            top, low = foot[1] + h, gy(c[0], c[2])
            if top > low + .35:
                where[i, j], tops[i, j] = (c, low), top
    v, f, tone, home = [], [], [], []  # home: the middle of the column or drum a face belongs to

    def put(ps, face, t, own, drum=False):
        home.extend([(own, drum)] * len(face))
        k = len(v)
        v.extend(ps)
        f.extend([[k + q for q in s] for s in face])
        tone.extend([t] * len(ps))
    hexa = [(math.cos(math.radians(60 * k)), math.sin(math.radians(60 * k))) for k in range(6)]
    for (i, j), (c, low) in where.items():
        top, t = tops[i, j], g.uniform(0, 1)
        tilt = g.normal(0, .07, 2)
        ring = lambda q, y: [c + ax * hx * r * q + out * hy * r * q + np.array([0, y - c[1] + (tilt[0] * hx + tilt[1] * hy) * r, 0]) for hx, hy in hexa]
        hi, inn = ring(1.0, top - .16 * r), ring(.84, top)
        for k in range(6):  # which neighbour lies behind this side
            mid = math.radians(60 * k + 30)
            di = int(round(math.cos(mid) / .866)) if abs(math.cos(mid)) > .1 else 0
            if di == 0:
                nb = (i, j + (1 if math.sin(mid) > 0 else -1))
            else:
                nb = (i + di, (j + (i % 2) if math.sin(mid) > 0 else j - 1 + (i % 2)))
            under = tops[nb] - .5 * r if nb in tops else low - 1.6
            if under < top - .2 * r:
                a, b = hi[k], hi[(k + 1) % 6]
                lo = lambda p: np.array([p[0], min(under, p[1] - .05), p[2]])
                put([a, lo(a), lo(b), b], [[0, 3, 2, 1]], t, c)
            put([hi[k], hi[(k + 1) % 6], inn[(k + 1) % 6], inn[k]], [[0, 1, 2, 3]], t, c)
        put(inn, [[0, 1, 2, 3, 4, 5]], t, c)
    if not f:
        return
    for q in range(rubble):  # drums that fell off
        a = g.uniform(-.5, .5) * long
        p = foot + ax * a + out * (deep / 2 + g.uniform(1, 4.5))
        p[1] = gy(p[0], p[2]) + r * .45
        th, L = g.uniform(0, 6.28), g.uniform(.8, 2.4)
        d = np.array([math.cos(th), g.uniform(-.15, .15), math.sin(th)])
        M = frame(d)
        ends = [[p + d * s * L / 2 + (M[:, 0] * hx + M[:, 1] * hy) * r * .85 for hx, hy in hexa] for s in (-1, 1)]
        put(ends[0] + ends[1], [[k, (k + 1) % 6, 6 + (k + 1) % 6, 6 + k] for k in range(6)] + [[5, 4, 3, 2, 1, 0], [6, 7, 8, 9, 10, 11]], g.uniform(0, 1), p, True)
    v = np.array(v)
    # every face looks away from the axis of its own column: checked face by face
    fixed = []
    for s, (own, drum) in zip(f, home):
        p = v[s]
        nn = np.cross(p[1] - p[0], p[2] - p[0])
        mid = p.mean(0)
        if drum:
            ok = float(nn @ (mid - own)) > 0
        elif len(s) == 6 or abs(nn[1]) > .6 * np.linalg.norm(nn):
            ok = nn[1] > 0
        else:
            ok = (nn[0] * (mid[0] - own[0]) + nn[2] * (mid[2] - own[2])) > 0
        fixed.append(s if ok else s[::-1])
    basalt[chunk(z)].append((v, fixed, np.array(tone), 34))
    add(solid if hard else shade_only, z, v, np.array([(s[0], s[k], s[k + 1]) for s in fixed for k in range(1, len(s) - 1)]))
    busy.append((foot[0], z, long * .55))


def wall_stand(z, sg, long, high, off=14, deep=7.5, **k):
    """Columns that hold up the side of the valley."""
    u = sg * (float(vc.floor_w(z)) + off)
    if not vc.in_cut(z, u, 8):
        columns(z, u, float(vc.yaw(z)) - sg * 90 + r_.uniform(-9, 9), long, deep, high, seed=len(busy), **k)


# the one at 1815 stands high up the bank: riders thrown wide by the jump at 1715 come down below it
for z, sg, long, high in later(((168, 1, 34, 17), (186, -1, 30, 20), (280, -1, 26, 22), (318, 1, 32, 24), (140, -1, 22, 12), (590, 1, 26, 11), (640, -1, 30, 13), (690, 1, 34, 14), (735, -1, 34, 16), (790, 1, 30, 15), (800, -1, 26, 14),
                          (930, -1, 24, 12), (985, 1, 26, 12), (1050, -1, 28, 14), (1110, 1, 26, 13), (1165, -1, 24, 12), (1215, 1, 22, 11), (1345, -1, 22, 9), (1420, 1, 24, 10), (1500, -1, 22, 9), (1590, 1, 22, 9),
                          (1672, -1, 30, 17), (1676, 1, 30, 18), (1735, 1, 28, 15), (1745, -1, 28, 16), (1815, 1, 24, 12), (1840, -1, 24, 12), (1925, -1, 20, 9))) + [(1690, -1, 26, 12), (1700, 1, 24, 11), (1806, -1, 26, 12), (1880, -1, 22, 10), (1990, -1, 28, 14), (2076, 1, 26, 13), (2500, -1, 28, 14), (2512, 1, 30, 15), (2590, 1, 26, 12), (2640, -1, 26, 13), (2740, 1, 28, 14), (2752, -1, 24, 12)]:
    wall_stand(z, sg, long, high, off=16 if z < 1300 else 30 if z == 1815 + K else 12, r=1.25 if high > 15 else 1.0)
for z, u, yw, long, high in ((408, -42, 90, 24, 15), (414, -26, -90, 20, 13), (406, 26, 90, 20, 13), (416, 44, -90, 22, 14)):  # the cheeks of the three breaches
    columns(z, u, float(vc.yaw(z)) + yw, long, 6.5, high * .55, r=1.0, seed=int(z + u))
for q, (z, u, r, h) in enumerate(vc.TOWERS):  # the towers stand in collars of broken columns
    for e in range(3):
        a = e * 120 + q * 50
        z1, u1 = z + math.cos(math.radians(a)) * r * 1.15, u + math.sin(math.radians(a)) * r * 1.15
        if min(abs(u1 - float(f(z1))) for f in WAYS) > 9:
            columns(z1, u1, a, r * 1.7, r * .8, h * (.26 + .12 * e), r=.8, seed=q * 7 + e, rubble=1)

# the lava tube: a rough vault over its road, open to the sky in one place
VAULTS = []
for c in SR.CEILINGS:
    zc = np.linspace(c["z0"], c["z1"], 46)
    ax_ = vc.centre(zc) + c["u"](zc)
    a = np.linspace(-.11, 1.11, 23) * np.pi
    floor = vc.terrain(ax_, zc)
    A, Q = np.meshgrid(a, zc)
    arc = A * c["w"]
    swell = 1 + .16 * np.sin(np.pi * (zc - c["z0"]) / 60)[:, None] ** 2
    ends = np.exp(-((zc - zc[0]) / 9) ** 2) + np.exp(-((zc - zc[-1]) / 9) ** 2)
    shell = lambda k, b: np.stack([ax_[:, None] - np.cos(A) * (c["w"] * swell + k) * b, floor[:, None] + np.sin(A) * (c["h"] * swell + k) * b, Q + (k > 0) * 0], -1)
    inn = shell(0, 1 + .10 * noise(arc, Q, 8, 3) + .07 * noise(arc, Q, 3.2, 6) + .05 * ends[:, None])
    outer = shell(4.6, 1 + .12 * noise(arc, Q, 14, 12) + .06 * noise(arc, Q, 5, 13))
    hole = ((zc[:, None] - 486) / 9.0) ** 2 + ((a[None] - np.pi * .52) * c["w"] / 5.2) ** 2 < 1 + .3 * noise(arc, Q, 4, 30)
    v = np.concatenate([inn.reshape(-1, 3), outer.reshape(-1, 3)])
    n, m = inn.shape[:2]
    k = np.arange(n * m).reshape(n, m)
    axis = lambda p: np.stack([vc.centre(p[:, 2]) + c["u"](p[:, 2]), vc.terrain(vc.centre(p[:, 2]) + c["u"](p[:, 2]), p[:, 2]) + 3.0, p[:, 2]], 1)
    f, keep = [], ~(hole[:-1, :-1] | hole[1:, 1:] | hole[1:, :-1] | hole[:-1, 1:])
    quads = [(i, j) for i in range(n - 1) for j in range(m - 1) if keep[i, j]]
    ins = [[k[i, j], k[i + 1, j], k[i + 1, j + 1], k[i, j + 1]] for i, j in quads]
    outs = [[q + n * m for q in s] for s in ins]
    f += toward(v, ins, lambda p: axis(p) - p) + toward(v, outs, lambda p: p - axis(p))
    rims = [([k[0, j], k[0, j + 1]], [0, 0, -1.0]) for j in range(m - 1)] + [([k[-1, j], k[-1, j + 1]], [0, 0, 1.0]) for j in range(m - 1)]
    mouth = [[q[0], q[1], q[1] + n * m, q[0] + n * m] for q, d in rims[:m - 1]], [[q[0], q[1], q[1] + n * m, q[0] + n * m] for q, d in rims[m - 1:]]
    f += toward(v, mouth[0], lambda p: np.tile([0, 0, -1.0], (len(p), 1))) + toward(v, mouth[1], lambda p: np.tile([0, 0, 1.0], (len(p), 1)))
    VAULTS.append((inn, outer, keep, 0.0, 4.6, 3.0, 9))
    centre_hole = np.array([ax_[np.argmin(abs(zc - 486))], floor[np.argmin(abs(zc - 486))] + c["h"] + 2, 486.0])
    edge = []
    for i in range(n - 1):
        for j in range(m - 1):
            if keep[i, j]:
                continue
            for (p, q), nb in (((k[i, j], k[i + 1, j]), (i, j - 1)), ((k[i, j + 1], k[i + 1, j + 1]), (i, j + 1)), ((k[i, j], k[i, j + 1]), (i - 1, j)), ((k[i + 1, j], k[i + 1, j + 1]), (i + 1, j))):
                if keep[nb]:
                    edge.append([p, q, q + n * m, p + n * m])
    f += [s for e in edge for s in toward(v, [e], lambda p: centre_hole - p)]
    used = sorted({q for s in f for q in s})
    new = {q: i for i, q in enumerate(used)}
    v = v[used]
    f = [[new[q] for q in s] for s in f]
    cz_ = np.array([v[s, 2].mean() for s in f])
    for i in sorted({chunk(q) for q in cz_}):
        part = [s for s, q in zip(f, cz_) if chunk(q) == i]
        basalt[i].append((v, part, np.full(len(v), .5), 50))
        add(solid, ZB + i * CH + 50, v, np.array([(s[0], s[e], s[e + 1]) for s in part for e in range(1, len(s) - 1)]))
    for sg in (-1, 1):  # lava runs along the foot of both walls
        z2 = np.arange(c["z0"] + 4, c["z1"] - 3, 2.5)
        w2 = (.55 + .35 * noise(z2, z2 * 0, 9, 50 + sg)) * smooth(0, 10, z2 - z2[0]) * (1 - smooth(-10, 0, z2 - z2[-1])) + .03
        u2 = c["u"](z2) + sg * (c["w"] * (1 + .16 * np.sin(np.pi * (z2 - c["z0"]) / 60) ** 2) - 1.3 + .4 * noise(z2, z2 * 0, 7, 60 + sg))
        e = np.array([-1.0, 0, 1])
        X = vc.centre(z2)[:, None] + u2[:, None] + e * w2[:, None]
        Z = np.repeat(z2[:, None], 3, 1)
        flow(np.stack([X, vc.terrain(X, Z) + .16, Z], -1), z2 - z2[0], e, np.abs(e), 1.2)
    g = np.random.default_rng(5)
    for _ in range(11):  # and shines through the vault
        i, j, h = g.integers(3, n - 4), g.integers(5, m - 6), g.uniform(-1, 1)
        path = []
        fi, fj = float(i), float(j)
        for s in range(9):
            i0, j0 = int(np.clip(fi, 0, n - 2)), int(np.clip(fj, 0, m - 2))
            if not keep[i0, j0]:
                break
            ti, tj = fi - i0, fj - j0
            p = (inn[i0, j0] * (1 - ti) + inn[i0 + 1, j0] * ti) * (1 - tj) + (inn[i0, j0 + 1] * (1 - ti) + inn[i0 + 1, j0 + 1] * ti) * tj
            path.append(p + (axis(p[None])[0] - p) / np.linalg.norm(axis(p[None])[0] - p) * .16)
            h += g.normal(0, .6)
            fi, fj = np.clip(fi + math.cos(h) * .42, 1, n - 2), np.clip(fj + math.sin(h) * .75, 3, m - 4)
        if len(path) < 5:
            continue
        p = np.array(path)
        d = np.gradient(p, axis=0)
        inw = axis(p) - p
        s = np.cross(d, inw)
        s /= np.linalg.norm(s, axis=1, keepdims=True)
        w = .16 * np.sin(np.pi * np.linspace(.05, .95, len(p))) ** .6
        flow(p[:, None] + s[:, None] * (np.array([-1.0, 0, 1]) * w[:, None])[..., None], np.arange(len(p)) * 1.8, np.array([-1.0, 0, 1]), np.array([1.0, 0, 1]), .3, want=lambda q: axis(q) - q)
say("basalt", sum(len(q[1]) for s in basalt.values() for q in s), "lava", sum(len(q[1]) for s in lava.values() for q in s))

# ---- steam, geysers and springs --------------------------------------------


def plume(p, tall, wide, thick, seed=0):
    """One card, turned to the eye by the shader: uv across and up, second uv its width and a seed."""
    p = np.asarray(p, float)
    k = np.linspace(0, 1, 7)
    v = np.array([p + [s * .01, q * tall, 0] for q in k for s in (-1, 1)])
    f = [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(6)]
    uv = np.array([[s, q] for q in k for s in (-1, 1)])
    steam[chunk(p[2])].append((v, f, uv, np.tile([wide, seed % 7 * .37 + .1], (14, 1)), np.full(14, thick)))


SINTER = (.80, .70, .58)


def geyser(z, u, r=2.6, h=2.6, tall=36, seed=0):
    g = np.random.default_rng(seed)
    p = at(z, u, -.6)
    G = props[chunk(z)]
    foot = min(gy(p[0] + math.sin(t) * r * 1.95, z + math.cos(t) * r * 1.95) for t in np.linspace(0, 6.28, 9)) - p[1] - .5
    prof = [(r * 1.95, min(-.9, foot)), (r * 1.9, min(-.8, foot + .2) if foot < -1.2 else -.8), (r * 1.55, h * .22), (r * 1.42, h * .25), (r * 1.1, h * .55), (r * 1.0, h * .58), (r * .62, h * .97), (r * .5, h), (r * .36, h * .93), (r * .30, h * .6)]
    G.lathe(prof, p, 14, "stone", SINTER)
    th = np.linspace(0, 2 * np.pi, 13)
    P = np.stack([p + np.array([math.sin(t) * q * r * .34, h * .74, math.cos(t) * q * r * .34]) for q in (0.02, 1) for t in th]).reshape(2, 13, 3)
    v, f = sheet(P)
    lava[chunk(z)].append((v, toward(v, f, UP), P[..., [0, 2]].reshape(-1, 2), np.tile([.1, .5, 1, 1], (26, 1))))
    plume(p + [0, h * .7, 0], tall, r * 2.1, .85, seed)
    walls[chunk(z)].lathe([(r * 1.7, -.8), (r * .5, h)], p, 8, "stone")
    for q in range(4):
        a = g.uniform(0, 6.28)
        x, zq = p[0] + math.sin(a) * r * 2.3, z + math.cos(a) * r * 2.3
        put_rock("boulder_b", x, gy(x, zq) - .1, zq, a * 57, g.uniform(.3, .6))
    busy.append((p[0], z, r * 2.6))


for k, (z, u, t) in enumerate(later(((1652, 46, 34), (1650, -48, 34), (1756, 63, 42), (1768, -58, 42), (1812, 66, 30), (1722, -55, 26)))):
    geyser(z, u, 2.8 - .3 * (k % 3), 3.0, t, k + 3)
for z, u, t, w in ((250, -96, 90, 13), (300, 108, 80, 12), (238, 62, 26, 9), (226, -62, 24, 9), (1236, 0, 12, 6)):
    plume(at(z, u, 1), t, w, .55, int(z))


def shell(steps):
    """The stone a warm spring leaves behind, from the ground up to the lip: rounded shelves, each hanging over the one below, wider and wider down the hill. Reach, share of the way down to the ground, metres on top."""
    out, wide = [(1.13 + .11 * steps, 1.0, -1.3)], .62 / max(steps, 4)
    for q in range(steps, 0, -1):
        k, s = 1.07 + wide * q, q / (steps + .55)
        out += [(k + .035, s + .36 / (steps + .55), 0), (k + .055, s, -.14), (k + .02, s, .02), (k - .05, s, -.03)]
    return out + [(1.10, 0, -.42), (1.09, 0, -.12), (1.0, 0, .16), (.93, 0, .10), (.88, 0, -.5)]


def spring(z, u, r, seed):
    """A basin of warm water with a scalloped rim, and a smaller one spilling into the snow below it."""
    g = np.random.default_rng(seed)
    G = props[chunk(z)]
    for q, (dz, du, rr) in enumerate(((0, 0, r), (r * 1.05, -np.sign(u) * r * .75, r * .55))):
        c = at(z + dz, u + du)
        th = np.linspace(0, 2 * np.pi, 41)
        wob = 1 + .10 * np.sin(3 * th + seed) + .06 * np.sin(7 * th + q)
        flute = lambda k: 1 + (.055 * np.sin(8 * th + 23 * k) + .035 * np.sin(13 * th + 41 * k)) * min(1, max(0, k - 1.02) * 6)
        ring = lambda k, y: np.stack([c[0] + np.sin(th) * rr * wob * k * flute(k), np.full(41, y), c[2] + np.cos(th) * rr * wob * k * flute(k)], 1)
        edge = [gy(p[0], p[2]) for p in ring(1.05, 0)]
        lv = float(np.max(edge)) + .22  # level with the snow above it, and a terrace of its own stone below
        deep = np.array([max(.12, lv - min(gy(p[0], p[2]), gy(o[0], o[2]))) for p, o in zip(ring(1.08, 0), ring(1.42, 0))])  # how far it stands over the snow, all round
        prof = shell(int(np.clip(round(float(deep.max()) / 1.15), 2, 6)))
        for (k0, s0, o0), (k1, s1, o1) in zip(prof[:-1], prof[1:]):
            y1 = lv - s1 * float(deep.max()) + o1
            a, b = ring(k0, 0), ring(k1, 0)
            a[:, 1], b[:, 1] = lv - s0 * deep + o0, lv - s1 * deep + o1
            for j in range(40):
                G.poly([a[j], a[j + 1], b[j + 1], b[j]], "stone", tuple(np.array(SINTER) * (1.05 if y1 > lv - .2 else .86)), a[j + 1] - a[j])
        P = np.stack([ring(k, lv - .06) for k in (.01, .5, .8, .95)])
        v, f = sheet(P)
        col = np.tile([0, .3, 1, 1.0], (len(v), 1))
        col[:, 0] = np.repeat([0, .1, .4, 1], 41)
        lava[chunk(c[2])].append((v, toward(v, f, UP), P[..., [0, 2]].reshape(-1, 2) / 5, col))
        plume([c[0], lv, c[2]], 11 + 4 * g.random(), rr * 1.0, .42, seed + q)
        walls[chunk(c[2])].lathe([(rr * 1.45, float(np.min(edge)) - c[1] - 1), (rr * 1.04, lv - c[1] + .12), (.1, lv - c[1])], c, 12, "stone")
    busy.append((float(vc.centre(z)) + u, z, r * 2))


for k, (z, u, r) in enumerate(later(((1972, -64, 7), (2036, 66, 8), (2084, -66, 8.5), (2126, 60, 7), (2150, -56, 6)))):
    spring(z, u, r, k + 1)

# ---- the great caves: the Forge over the lava river, the Glacier over the dunes, the Frost Tube through the crater wall ------------------------
POURS = []  # where falling lava lights a cave


def pond(z0, u0, r, seed=0, water=0.0):
    """A small pool with a ring of stones; lava or meltwater. Returns its level."""
    g = np.random.default_rng(seed + int(z0))
    cxz = float(vc.centre(z0)) + u0
    th, q = np.linspace(0, 2 * np.pi, 25), np.array([0, .25, .5, .75, 1, 1.05])
    wob = 1 + .14 * np.sin(3 * th + seed) + .08 * np.sin(5 * th)
    X, Z = cxz + r * q[:, None] * wob * np.sin(th), z0 + r * q[:, None] * wob * np.cos(th)
    y = float(np.percentile(vc.terrain(X, Z), 60)) + .3
    Y = np.full(X.shape, y)
    Y[-1] = np.minimum(y - .1, vc.terrain(X[-1], Z[-1]) - .4)  # where the ground falls away its bank reaches down into the snow
    v, f = sheet(np.stack([X, Y, Z], -1))
    col = np.ones((len(v), 4)) * [0, .3, water, 1]
    col[:, 0] = np.repeat(q ** 4, 25)
    lava[chunk(z0)].append((v, toward(v, f, UP), np.stack([X.ravel() / 6, Z.ravel()], 1), col))
    if not water:
        LAVA_AT.append([[z0 + r * k, cxz, r * math.sqrt(1 - k * k) * .9] for k in (-.7, 0, .7)])
    for t in np.linspace(0, 2 * np.pi, 15)[:-1]:
        d = r * 1.08 + g.uniform(0, .8)
        p = (cxz + d * math.sin(t), z0 + d * math.cos(t))
        put_rock(("boulder_a", "boulder_b")[int(g.integers(0, 2))], p[0], gy(*p) - .2, p[1], g.uniform(0, 360), g.uniform(.45, .95))
    busy.append((cxz, z0, r + 4))
    return y


# The Forge: the mountain closes over the lava river. Columns stand in the lava, more of it falls through the roof
forge = Cave(934, 1218, middle, lambda z: 80 + 8 * np.sin(np.pi * (z - 934) / 284), lambda z: 33 + 11 * np.sin(np.pi * (z - 934) / 284) ** .7, 7, 4.8, 0.0, holes=((1012, .60, 13, 11), (1100, .38, 15, 12)), seed=3, rough=.085, ribs=.10, torn=9)
PILLAR_MOVES = {1118: (-20.5, 3, .75)}  # metres beside the middle, metres on, how wide its head stays (else it reaches into the skylight); made at the first place, stands at the second: riders cut the bend at the first. Moved like the vaults, so the light layout made before still fits
MOVED, plain_stone = [], stone
for z, u, r in ((972, -25, 3.6), (1000, 27, 4.0), (1046, -30, 4.4), (1078, 32, 4.2), (1118, -27, 3.8), (1140, 27, 3.6)):
    seen = []
    stone = lambda v, *a, **k: (seen.append(np.array(v, float)), plain_stone(v, *a, **k))[1]
    forge.pillar(z, u, r, int(z) % 7)
    stone = plain_stone
    if z in PILLAR_MOVES:
        was, x0, (to, on, slim) = seen[0], float(vc.centre(z)) + u, PILLAR_MOVES[z]
        off = to - u
        share = ((was[:, 1] - was[:, 1].min()) / np.ptp(was[:, 1]))[:, None]
        lift = (gy(x0 + off, z + on) - gy(x0, z)) * (1 - share) + (forge.roof(x0 + off, z + on) - forge.roof(x0, z)) * share
        thin_ = 1 - (1 - slim) * np.clip((share - .5) / .3, 0, 1)
        MOVED.append((was, np.concatenate([x0 + off + (was[:, :1] - x0) * thin_, was[:, 1:2] + lift, z + on + (was[:, 2:] - z) * thin_], 1)))
        say("pillar", z, "moved by", off, "lift from", round(float(lift.min()), 1), "to", round(float(lift.max()), 1))
for z, u, r in ((950, -27, 2.0), (952, 28, 2.2), (1022, -31, 2.4), (1052, 33, 2.6), (1098, -17, 2.6), (1112, 30, 2.2), (1160, -22, 1.8), (1164, 23, 2.0)):
    forge.pour(z, u, r, seed=int(z) % 5)
for z, yaw, row in ((forge.zc[0] + 13, 180, ((-50, "cliff_a", .74), (-27, "cliff_b", .62), (-7, "cliff_c", .85), (15, "cliff_a", .70), (38, "cliff_b", .74))),
                    (forge.zc[-1] - 13, 0, ((-40, "cliff_c", .9), (-14, "cliff_b", .56), (10, "cliff_c", .8), (34, "cliff_a", .72)))):  # broken cliffs crown both mouths
    for u, name, k in row:
        x = float(vc.centre(z)) + u
        put_rock(name, x, max(forge.roof(x + a_, z + b_) for a_ in ((-8, -4, 0, 4, 8) if yaw else (-13, -9, -4, 0, 4, 9, 13)) for b_ in (-8, -4, 0, 4, 8)) + 2.5, z, yaw + float(vc.yaw(z)) + 14 * math.sin(u), (k * 1.35, k * 1.15, k * 1.3), hard=False, air=True)
        for store in (rocks, farrocks):  # what of its foot would come through the roof stays inside it
            v_ = store[chunk(z)][-1][0]
            for q_ in np.flatnonzero(v_[:, 1] < forge.inn[..., 1].max() + 2.5):
                v_[q_, 1] = max(v_[q_, 1], max(forge.roof(v_[q_, 0] + a_, v_[q_, 2] + b_) for a_ in (-5, 0, 5) for b_ in (-5, 0, 5)) + 2.2)
forge.veins(64, .34, steps=12)
forge.hang(46, 11, 1.15, room=17)

# The Glacier: ice over the dunes, lava that melts its way in, meltwater that glows
glacier = Cave(1336, 1602, middle, lambda z: 70 + 6 * np.sin(np.pi * (z - 1336) / 266), lambda z: 27 + 9 * np.sin(np.pi * (z - 1336) / 266) ** .7, 6, 4.4, 1.0, holes=((1424, .42, 12, 9), (1500, .63, 15, 11), (1562, .40, 9, 8)), seed=5, rough=.075, ribs=.12, torn=9)
for z, u, r in ((1370, -52, 3.4), (1404, 31, 2.8), (1450, -50, 3.6), (1494, 34, 3.0), (1520, -58, 3.6), (1552, 62, 3.0), (1580, -44, 3.0)):
    glacier.pillar(z, u, r, int(z) % 7)
for z, u, r in ((1440, 33, 6.5), (1486, -56, 7.0), (1530, 27, 4.5)):
    glacier.pour(z, u, r * .33, pond(z, u, r, 3) + .1, seed=int(z) % 5)
glacier.veins(60, .30, 1.0, steps=13)
glacier.hang(95, 15, .85, room=14)
for sg, off, a, b in ((-1, 60, 1350, 1476), (-1, 62, 1500, 1592), (1, 71, 1350, 1590)):  # meltwater along the walls
    z2 = np.arange(a, b, 3.0)
    u2 = sg * (off + 1.6 * noise(z2, z2 * 0, 17, 70 + sg))
    half = (1.5 + .8 * noise(z2, z2 * 0, 11, 72)) * smooth(0, 12, z2 - a) * (1 - smooth(-12, 0, z2 - b)) + .05
    e = np.linspace(-1, 1, 5)
    X, Z = vc.centre(z2)[:, None] + u2[:, None] + e * half[:, None], np.repeat(z2[:, None], 5, 1)
    y = vc.terrain(X, Z).max(1) + .06
    flow(np.stack([X, np.minimum(y[:, None], vc.terrain(X, Z) + .9), Z], -1), z2 - a, e, np.abs(e) ** 2, 1.0, 1.0)
for k, (z, u, s) in enumerate(((1330, -58, 9), (1334, 66, 10), (1344, -64, 7), (1384, 66, 8), (1392, -58, 7), (1428, -62, 9), (1462, 68, 9), (1476, 32, 5), (1508, -46, 6), (1540, 66, 8), (1548, -60, 9), (1590, 58, 8), (1606, -62, 10), (1610, 60, 9))):
    crystals(z, u, s, -np.sign(u) * .25, k)

# The Frost Tube: the left way out of the crater, ice where its twin on the right is fire
frost_u = line_u(((380, -62), (430, -74), (480, -66), (540, -36)))
frost = Cave(394, 520, frost_u, lambda z: 10.4 + 2.2 * np.sin(np.pi * (z - 394) / 63) ** 2, lambda z: 10.2 + 2.6 * np.sin(np.pi * (z - 394) / 63) ** 2, 4.2, 2.7, 1.0, holes=((457, .52, 9, 5.5),), seed=8, rough=.09, ribs=.05, torn=3)
frost.veins(22, .085, 1.0, steps=10, lo=.16)
frost.hang(60, 3.4, .24, room=5.8, lo=.22)
for sg in (-1, 1):
    z2 = np.arange(398, 517, 1.5)
    u2 = frost_u(z2) + sg * (6.6 + .5 * noise(z2, z2 * 0, 9, 80 + sg))
    w2 = (.22 + .15 * noise(z2, z2 * 0, 9, 82 + sg)) * smooth(0, 10, z2 - 398) * (1 - smooth(-10, 0, z2 - 517)) + .03
    e = np.array([-1.0, 0, 1])
    X, Z = vc.centre(z2)[:, None] + u2[:, None] + e * w2[:, None], np.repeat(z2[:, None], 3, 1)
    flow(np.stack([X, vc.terrain(X, Z) + .14, Z], -1), z2 - z2[0], e, np.abs(e), 1.0, 1.0)
for k, (z, du, s) in enumerate(((386, -15, 6), (387, 15, 5.5), (526, -14, 5), (524, 15, 6))):
    crystals(z, float(frost_u(z)) + du, s, 0, 40 + k)
# ---- the second mouth: a crater beside the way, two lakes of lava on two floors ------------------------------------------------------------
GLOWS = []  # more lamps for the bake


def stream(pts, wide, seed=0, banks=.5, speed=1.6, lift=.28, near=9.0):
    """Lava that runs over the ground along points (z, u)."""
    p = np.array(pts, float)
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    n = max(6, int(L[-1] / 2.2))
    s = np.linspace(0, L[-1], n)
    zc, uc = vc.pchip(L, p[:, 0])(s), vc.pchip(L, p[:, 1])(s)
    zc, uc = zc + 1.2 * noise(s, s * 0, 9, seed), uc + 1.2 * noise(s, s * 0, 9, seed + 1)
    if min(np.abs(uc - f(zc)).min() for f in WAYS) < near:
        return say("a stream left out at", pts[0])
    d = np.stack([np.gradient(zc), np.gradient(uc)], 1)
    d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    half = wide * (.75 + .35 * noise(s, s * 0, 7, seed + 2)) * np.clip(np.sin(np.pi * np.linspace(.06, .97, n)) * 1.8, 0, 1)
    e = np.linspace(-1, 1, 5)
    Z, X = zc[:, None] + d[:, 1, None] * e * half[:, None], vc.centre(zc)[:, None] + uc[:, None] - d[:, 0, None] * e * half[:, None]
    Y = np.array([[snow_at(x, q) for x, q in zip(a, b)] for a, b in zip(X, Z)]) + lift - .2 * e ** 2
    flow(np.stack([X, Y, Z], -1), s, e, np.abs(e) ** 2, speed)
    for j in range(3, n - 1, 5):
        for q in (0, -1):
            if rng.random() < banks:
                put_rock(("boulder_b", "boulder_a")[j % 2], X[j, q], Y[j, q] - .5, Z[j, q], rng.uniform(0, 360), rng.uniform(.4, .8), hard=False)


for k, (z0, u0, a, b, lv) in enumerate(SR.lakes()):
    th, q = np.linspace(0, 2 * np.pi, 49), np.array([0, .3, .6, .82, .95, 1.03, 1.16])
    wob = 1 + .07 * np.sin(3 * th + k) + .04 * np.sin(7 * th + 2 * k)
    Z = z0 + a * q[:, None] * wob * np.cos(th)
    X = vc.centre(z0) + u0 + b * q[:, None] * wob * np.sin(th)
    Y = lv - SR.TILT * (Z - z0)
    Y[-1] = np.minimum(Y[-1], vc.terrain(X[-1], Z[-1])) - .5
    v, f = sheet(np.stack([X, Y, Z], -1))
    f = toward(v, f, UP)
    col = np.ones((len(v), 4)) * [0, .28, 0, 1]
    col[:, 0] = np.repeat(np.array([0, 0, .02, .1, .45, .9, 1]), 49)
    ck = [chunk(v[s, 2].mean()) for s in f]
    for i in set(ck):
        lava[i].append((v, [s for s, c in zip(f, ck) if c == i], np.stack([X.ravel() / 9, Z.ravel()], 1), col))
    LAVA_AT.append([[z0 + a * t, float(vc.centre(z0)) + u0, b * math.sqrt(max(0, 1 - t * t)) * .95] for t in np.linspace(-.92, .92, 7)])
    for j, t in enumerate(np.linspace(0, 2 * np.pi, 27)[:-1]):  # a shore of broken stone
        s = 1.06 + rng.uniform(0, .10)
        p = (float(vc.centre(z0)) + u0 + b * s * math.sin(t), z0 + a * s * math.cos(t))
        put_rock(("boulder_a", "boulder_b", "cliff_c")[2 if j % 6 == 2 and math.sin(t) > 0 else j % 2], p[0], gy(*p) - .3, p[1], math.degrees(t) + 180, rng.uniform(.4, .9))
    for t in range(3):  # a few plates of crust drift on it
        c, w = np.array([float(vc.centre(z0)) + u0 + rng.uniform(-.5, .5) * b, lv, z0 + rng.uniform(-.55, .55) * a]), rng.uniform(1.6, 3.2)
        c[1] -= SR.TILT * (c[2] - z0)
        ang = np.arange(9) * 2 * np.pi / 9
        rad = w * (1 + .22 * np.sin(2 * ang + t) + .12 * np.sin(5 * ang + k))
        top, low = (np.stack([c[0] + np.cos(ang) * rad * s, np.full(9, c[1] + h), c[2] + np.sin(ang) * rad * s], 1) for s, h in ((.9, .34), (1.05, -.3)))
        pv, pf = np.concatenate([top, low]), [list(range(9))] + [[j, (j + 1) % 9, 9 + (j + 1) % 9, 9 + j] for j in range(9)]
        stone(pv, outward(pv, pf), 0.0, np.full(18, .2), hard=False)
    for t in (-.55, 0, .55):
        GLOWS.append([float(vc.centre(z0)) + u0, lv + 5, z0 + a * t, 1.7, 58, 1])
    plume([float(vc.centre(z0)) + u0 + b * .4, lv, z0], 26, 9, .5, k + 2)
    busy.append((float(vc.centre(z0)) + u0, z0, a + 4))
stream(((1818, 190), (1822, 168), (1830, 146), (1834, 122)), 3.2, 4, near=12)
stream(((1912, 186), (1918, 160), (1920, 138), (1916, 118)), 2.6, 7, near=12)
stream(((1850, 100), (1862, 101), (1876, 99), (1892, 97), (1900, 97)), 7.5, 9, near=12)  # over the step from lake to lake
for z, u, yw, long, high in ((1776, 17, 88, 18, 5.0), (1804, 25, 88, 20, 6.0), (1866, 31, 88, 22, 6.5), (1894, 32, 84, 20, 6.0), (1946, 26, 80, 20, 5.0)):  # the lip stands on columns, seen from down by the lake
    columns(z, u, float(vc.yaw(z)) + yw, long, 5.0, high, r=.95, seed=int(z), rubble=2)
for z, u, h in ((1770, 150, 13), (1862, 172, 16), (1960, 158, 14), (2020, 118, 10)):
    columns(z, u, float(vc.yaw(z)) - 90, 30, 8, h, r=1.35, seed=int(z), hard=False)

# ---- the twin tubes: glass on the left, fire on the right, a hall between their two halves -------------------------------------------------
tube_u = {k: road[k]["u"] for k in ("glass_tube", "fire_tube", "glass_low", "fire_low")}
TW, TH = (lambda z: 12.0 + 1.6 * np.sin(z / 17.0)), (lambda z: 11.4 + 1.8 * np.sin(z / 23.0 + 1))
glass_a = Cave(2124, 2246, tube_u["glass_tube"], TW, TH, 4.2, 3.0, 1.0, holes=((2188, .55, 8, 5),), seed=12, rough=.09, ribs=.05, torn=3)
fire_a = Cave(2126, 2246, tube_u["fire_tube"], TW, TH, 4.4, 3.0, 0.0, holes=((2196, .45, 8, 5),), seed=13, rough=.09, ribs=.06, torn=3)
glass_b = Cave(2374, 2464, tube_u["glass_low"], TW, TH, 4.2, 3.0, 1.0, holes=((2424, .45, 8, 5),), seed=14, rough=.09, ribs=.05, torn=3)
fire_b = Cave(2374, 2464, tube_u["fire_low"], TW, TH, 4.4, 3.0, 0.0, holes=((2416, .55, 8, 5),), seed=15, rough=.09, ribs=.06, torn=3)
hall = Cave(2292, 2354, middle, 41, lambda z: 25 + 4 * np.sin(np.pi * (z - 2292) / 62), 5.5, 4.4, 0.0, holes=((2324, .5, 13, 11),), seed=16, rough=.08, ribs=.08, torn=5)
for c in (glass_a, glass_b):
    c.veins(20, .09, 1.0, steps=10, lo=.16)
    c.hang(44, 3.2, .24, room=6.2, lo=.22)
for c in (fire_a, fire_b):
    c.veins(24, .13, 0.0, steps=10, lo=.14)
    c.hang(16, 2.2, .42, room=6.6, lo=.24)
hall.veins(22, .26, steps=11)
hall.hang(15, 7, .9, room=15)
for z, u, w in ((2310, -31, 2.3), (2338, 32, 2.5)):
    hall.pour(z, u, w, seed=int(z) % 5)
for c, name, water in ((glass_a, "glass_tube", 1.0), (fire_a, "fire_tube", 0.0), (glass_b, "glass_low", 1.0), (fire_b, "fire_low", 0.0)):  # light runs along the foot of both walls
    a, b = c.zc[0] + 5, c.zc[-1] - 4
    for sg in (-1, 1):
        z2 = np.arange(a, b, 2.0)
        u2 = tube_u[name](z2) + sg * (8.4 + .5 * noise(z2, z2 * 0, 9, 80 + sg))
        w2 = (.26 + .16 * noise(z2, z2 * 0, 9, 82 + sg)) * smooth(0, 10, z2 - a) * (1 - smooth(-10, 0, z2 - b)) + .03
        e = np.array([-1.0, 0, 1])
        X, Z = vc.centre(z2)[:, None] + u2[:, None] + e * w2[:, None], np.repeat(z2[:, None], 3, 1)
        flow(np.stack([X, vc.terrain(X, Z) + .15, Z], -1), z2 - a, e, np.abs(e), 1.0, water)
    if not water:
        for k, z in enumerate(np.arange(a + 5, b, 15.0)):
            x = float(vc.centre(z) + tube_u[name](z)) + (-1, 1)[k % 2] * 6
            GLOWS.append([x, gy(x, z) + 2.6, float(z), 1.2, 28, 1])
for k, (z, u, s) in enumerate(((2116, -56, 6), (2114, -22, 5), (2256, -52, 6), (2366, -56, 6), (2474, -62, 7), (2470, -29, 5))):
    crystals(z, u, s, 0, 60 + k, clear=7)

# ---- the cinder apron ----------------------------------------------------------------------------------------------------------------------


def hornito(z, u, r, h, tall=12, seed=0):
    """A little chimney of spat lava, with a glow in its throat."""
    p = at(z, u, -.6)
    dark = (.17, .13, .13)
    n = 13
    th = np.arange(n + 1) * 2 * np.pi / n
    g = np.random.default_rng(seed + int(z))
    lump = 1 + .16 * np.sin(3 * th + seed) + .10 * np.sin(5 * th + 2 * seed)
    prof = [(2.1, -.8), (1.65, .16), (1.45, .22), (1.05, .52), (.98, .58), (.66, .92), (.52, 1.0), (.36, .94), (.30, .6)]
    foot = min(gy(p[0] + math.sin(t) * r * 2.4, z + math.cos(t) * r * 2.4) for t in th) - p[1] - .5
    prof[0] = (2.1, min(-.8, foot))
    P = np.array([[p + [math.sin(t) * r * a * w * (1 + g.normal(0, .02)), h * y if y > 0 else y, math.cos(t) * r * a * w] for t, w in zip(th, lump)] for a, y in prof])
    P[:, -1] = P[:, 0]
    v, f = sheet(P)
    ax = np.array([p[0], p[1], p[2]])
    f = toward(v, f, lambda c: (c - ax) * [1, 0, 1] + [0, .4, 0])
    stone(v, f, 0.0, np.full(len(v), .25), angle=40)
    Q = np.stack([p + np.array([math.sin(t) * q * r * .36, h * .74, math.cos(t) * q * r * .36]) for q in (0.02, 1) for t in th]).reshape(2, n + 1, 3)
    v, f = sheet(Q)
    lava[chunk(z)].append((v, toward(v, f, UP), Q[..., [0, 2]].reshape(-1, 2), np.tile([.1, .5, 0, 1], (2 * n + 2, 1))))
    plume(p + [0, h * .8, 0], tall, r * 1.5, .5, seed)
    for q in range(3):
        a = g.uniform(0, 6.28)
        x, zq = p[0] + math.sin(a) * r * 2.4, z + math.cos(a) * r * 2.4
        put_rock("boulder_b", x, gy(x, zq) - .1, zq, a * 57, g.uniform(.3, .6))
    busy.append((p[0], z, r * 2.6))


for k, (z, u, q, h) in enumerate(((2536, -72, 2.4, 3.4), (2544, 74, 2.8, 4.2), (2618, 84, 2.6, 3.6), (2626, -86, 3.0, 4.4), (2722, -48, 2.0, 2.8), (2734, 46, 2.2, 3.2), (2688, -88, 2.4, 3.4), (2692, 90, 2.2, 3.0), (2756, -84, 2.6, 3.8))):
    hornito(z, u, q, h, 12 + 3 * (k % 3), k)

# ---- the terraces: basins of warm water step down both banks, blocks of old ice between them ------------------------------------------------


def basin(z, u, r, seed, lean, steam_=0.0):
    """One scalloped basin, level with the snow above it. Its water is frozen: the fire that warmed it went out."""
    c = at(z, u)
    n = 21
    th = np.linspace(0, 2 * np.pi, n)
    wob = 1 + .11 * np.sin(3 * th + seed) + .07 * np.sin(5 * th + 2 * seed)
    ring = lambda k, y: np.stack([c[0] + np.sin(th) * r * .66 * wob * k, np.full(n, y), c[2] + np.cos(th) * r * 1.3 * wob * k], 1)
    edge = [gy(p[0], p[2]) for p in ring(1.05, 0)]
    lv = float(np.percentile(edge, 62)) + .12
    low = float(np.min(edge))
    deep = np.array([max(.12, lv - gy(p[0], p[2])) for p in ring(1.3, 0)])
    prof = shell(int(np.clip(round(float(deep.max()) / 1.2), 1, 3)))
    G = props[chunk(z)]
    for (k0, s0, o0), (k1, s1, o1) in zip(prof[:-1], prof[1:]):
        y1 = lv - s1 * float(deep.max()) + o1
        a, b = ring(k0, 0), ring(k1, 0)
        a[:, 1], b[:, 1] = lv - s0 * deep + o0, lv - s1 * deep + o1
        for j in range(n - 1):
            G.poly([a[j], a[j + 1], b[j + 1], b[j]], "stone", tuple(np.array(SINTER) * (1.05 if y1 > lv - .2 else .86)), a[j + 1] - a[j])
    P = np.stack([ring(k, lv - .06) for k in (.01, .6, .95)])
    P[1, :, 1] += .10 + .05 * np.sin(4 * th + seed)  # the ice has heaved
    v, f = sheet(P)
    stone(v, toward(v, f, UP), 1.0, np.repeat([.9, .55, .35], n), hard=False, angle=30)
    walls[chunk(z)].lathe([(r * 1.05, low - c[1] - 1), (r * .9, lv - c[1] + .15), (.1, lv - c[1])], c, 10, "stone")
    if steam_:
        plume([c[0], lv, c[2]], steam_, r * 1.1, .42, seed)
    busy.append((c[0], z, r + 3))


for q, (z, sg, n) in enumerate(((2806, 1, 3), (2862, -1, 4), (2900, 1, 4), (2966, -1, 4), (3010, 1, 4), (3064, -1, 3), (3110, 1, 4), (3150, -1, 3))):
    g = np.random.default_rng(q)
    for k in range(n):  # from high on the bank down to the edge of the run
        r1 = 4.9 - .45 * k + g.uniform(-.4, .4)
        u1 = sg * (float(vc.floor_w(z)) + 21 - k * 6.6)
        basin(z + k * 4.6 + g.uniform(-1.5, 1.5), u1, r1, q * 5 + k, 0, (12 + 5 * g.random()) if k in (0, n - 1) else 0)


def serac(z, u, r, h, seed=0, lean=(0, 0)):
    """A tower of old ice, torn at its top."""
    if min(abs(u - float(f(z))) for f in WAYS) < 11 + r:
        return
    g = np.random.default_rng(seed * 7 + int(z))
    p = at(z, u, -1.6)
    sides, rows = 13, 8
    th = np.arange(sides) * 2 * np.pi / sides
    shape = 1 + .20 * np.sin(2 * th + seed) + .12 * np.sin(3 * th + 2 * seed) + g.normal(0, .05, sides)
    v = []
    for k, t in enumerate(np.linspace(0, 1, rows)):
        w = r * (1.12 - .30 * t + .10 * math.sin(t * 7 + seed)) * shape * (1 + g.normal(0, .035, sides))
        y = (h + 1.6) * t * (1 if k < rows - 1 else 1 + .16 * np.sin(th + seed) + .07 * np.sin(4 * th + seed))
        v.append(np.stack([p[0] + np.cos(th) * w + lean[0] * h * t, p[1] + y * np.ones(sides), p[2] + np.sin(th) * w + lean[1] * h * t], 1))
    v[0][:, 1] = np.minimum(v[0][:, 1], [gy(a[0], a[2]) - 1.0 for a in v[0]])  # on a steep bank its foot still ends under the snow
    v.append([v[-1].mean(0) - [0, .25, 0]])
    v = np.concatenate(v)
    f = [[a * sides + b, a * sides + (b + 1) % sides, (a + 1) * sides + (b + 1) % sides, (a + 1) * sides + b] for a in range(rows - 1) for b in range(sides)]
    f += [[(rows - 1) * sides + b, (rows - 1) * sides + (b + 1) % sides, rows * sides] for b in range(sides)]
    stone(v, toward(v, f, lambda c: c - v.mean(0)), 1.0, np.full(len(v), g.uniform(.3, .9)), angle=38)  # all together: its torn top is hollow
    busy.append((p[0], z, r * 1.5))


for k, (z, u, r1, h1) in enumerate(((2796, -74, 4.0, 11), (2820, -80, 5.0, 15), (2838, -76, 3.4, 9), (2908, -82, 4.6, 13), (2926, -84, 3.4, 10), (2944, -82, 5.2, 16), (3022, -84, 4.4, 13), (3040, -80, 3.6, 10), (3112, -78, 4.8, 14), (3128, -76, 3.6, 9), (2940, 84, 3.8, 11), (3076, 80, 3.6, 10), (3176, 66, 4.0, 12),
                               (3196, -64, 5.2, 16), (3204, 66, 4.8, 14))):
    serac(z, u, r1, h1, k, (.10 * math.sin(k * 2.1), .08 * math.cos(k * 1.7)))

# ---- the frozen lavafall: a river of lava that turned to glass, with its fire still under it ----------------------------------------------
pipe_u = road["lavafall"]["u"]
g = np.random.default_rng(21)
for sg in (-1, 1):  # embers under the ice, high on both walls
    for z in np.arange(3262, 3640, 9.0):
        z1, L1 = z + g.uniform(-3, 3), g.uniform(10, 24)
        u1 = sg * g.uniform(15.5, 22.5)
        z2 = np.arange(z1, z1 + L1, 1.6)
        u2 = pipe_u(z2) + u1 + 1.3 * noise(z2, z2 * 0, 6, int(z) + sg)
        w2 = g.uniform(.10, .26) * np.sin(np.pi * np.linspace(.05, .95, len(z2))) ** .6 * (1 + .5 * noise(z2, z2 * 0, 3, int(z) + 5))
        if min(np.abs(u2 - f(z2)).min() for f in WAYS) < 3.0:
            continue
        e = np.array([-1.0, 0, 1])
        X, Z = vc.centre(z2)[:, None] + u2[:, None] + e * w2[:, None], np.repeat(z2[:, None], 3, 1)
        Y = np.array([[snow_at(a, b) for a, b in zip(q, s)] for q, s in zip(X, Z)]) + .05
        flow(np.stack([X, Y, Z], -1), z2 - z1, e, np.abs(e), .2)
RIBS = [Cave(z, z + L, middle, w, h, th_, 1.8, 1.0, seed=30 + k, rough=.12, torn=2.5) for k, (z, L, w, h, th_) in enumerate(((3306, 9, 62, 38, 5.0), (3424, 11, 61, 40, 5.5), (3532, 9, 62, 38, 5.0), (3676, 10, 50, 33, 5.0)))]
for k, (z, u, s) in enumerate(((3236, -62, 9), (3262, 62, 8), (3300, -60, 7), (3352, 63, 9), (3398, -62, 9), (3450, 62, 7), (3488, -61, 8), (3530, 63, 9), (3596, -62, 8), (3620, 62, 9), (3668, -56, 8))):
    crystals(z, u, s, -np.sign(u) * .22, 80 + k)

# ---- the seam: on the left the glacier ends in a wall, on the right the fire begins -------------------------------------------------------


class Curtain(Cave):
    """A wall beside the way. It keeps to the feet of the bank and leans back over it."""

    def __init__(self, z0, z1, sg, off, high, ice, seed=1, cell=4.2, back=16.0):
        self.ice, self.g = ice, np.random.default_rng(seed)
        zc = self.zc = np.linspace(z0, z1, int((z1 - z0) / cell) + 1)
        base = vc.floor_w(zc) + off + 2.2 * noise(zc, zc * 0, 34, seed)
        ends = np.clip(np.sin(np.pi * (zc - z0) / (z1 - z0)) * 2.6, 0, 1) ** .7
        H = high * ends * (1 + .24 * noise(zc, zc * 0, 21, seed + 1) + .10 * noise(zc, zc * 0, 8, seed + 2)) + .5
        rows = [(-.16, 0.0)] + [(t, .20 * t ** 1.6) for t in np.linspace(.04, 1, 8)] + [(1.02, .55), (.90, 1.0), (.4, 1.35)]
        self.ax, self.flo, self.H = vc.centre(zc), vc.terrain(vc.centre(zc), zc), H * 0 + 9
        foot = vc.terrain(vc.centre(zc) + sg * base, zc)
        P = np.zeros((len(zc), len(rows), 3))
        for j, (t, b) in enumerate(rows):
            wob = (1.0 * noise(zc, zc * 0 + t * H * .25, 9, seed + 3) + .55 * noise(zc, zc * 0 + t * H * .5, 4.2, seed + 4)) * (1.0 if 0 < j < 10 else .3)
            P[:, j] = np.stack([vc.centre(zc) + sg * (base + b * back * np.minimum(1, H / high) + wob), foot + H * t + (.5 * wob if j > 7 else 0), zc], 1)
        self.inn = P
        self.keep = np.ones((len(zc) - 1, len(rows) - 1), bool)
        self.keep[:, 8:] = False  # no light on its back
        v, f = sheet(P)
        stone(v, toward(v, f, lambda p: self.axis(p) + [0, 14, 0] - p), ice, .5 + .5 * noise(v[:, 2], v[:, 1], 9, seed), angle=45 if ice else 26)
        self.sg = sg


glacier_wall = Curtain(3772, 4018, -1, 3.0, 19, 1.0, 41)
glacier_wall.veins(26, .16, 1.0, steps=9, lo=.1)
fire_wall = Curtain(3776, 4014, 1, 3.6, 15, 0.0, 43)
fire_wall.veins(40, .24, 0.0, steps=10, lo=.1)
for k, z in enumerate(range(3790, 4006, 27)):
    x = float(vc.centre(z)) + float(vc.floor_w(z)) - 3
    GLOWS.append([x, gy(x, z) + 6, float(z), 1.0, 34, 1])
for k, (z, u, h) in enumerate(((3798, 44, 13), (3850, 45, 15), (3902, 45, 14), (3956, 46, 12), (3996, 50, 10))):
    columns(z, u, float(vc.yaw(z)) - 90, 24, 6, h, r=1.1, seed=int(z), hard=False)
SEAM = [Cave(z, z + 9, middle, 43, h, 4.6, 1.8, ice, seed=50 + k, rough=.12, torn=2.5) for k, (z, h, ice) in enumerate(((3834, 25, 1.0), (3904, 27, 0.0), (3978, 25, 1.0)))]  # here ice, there stone reaches across
COLD = [(c.zc[0], c.zc[-1], c.u, float(c.W.max()) + 5) for c in (glacier, frost, glass_a, glass_b)] + [(3240, 3690, pipe_u, 25), (3780, 4010, lambda z: np.asarray(z, float) * 0 - 38, 26)]
# soft lamps that exist only for the bake (AlpLight.Setup): daylight that soaks through the ice, and the lava in the caves. x, y, z, strength, reach, 1 for lava
LAMPS = [[float(vc.centre(z)) + u, float(np.interp(z, c.zc, c.flo)) + up, float(z), k, far, 0]
         for c, step, us, up, k, far in ((glacier, 30, (-40, 0, 40), 15, .42, 62), (frost, 21, (None,), 6, .42, 34), (glass_a, 21, (None,), 6, .42, 34), (glass_b, 21, (None,), 6, .42, 34))
         for z in np.arange(c.zc[0] + step * .5, c.zc[-1], step) for u in (us if us[0] is not None else (float(c.u(z)),))]
for arm in LAVA_AT[:2]:  # the river in the Forge
    for q in arm:
        if 945 < q[0] < 1212:
            LAMPS.append([q[1], gy(q[1], q[0]) + 4.5, q[0], 1.4, 44, 1])
LAMPS += POURS + GLOWS
for c in SR.CEILINGS:  # the lava tube
    way = line_u(c["path"])
    for k, z in enumerate(np.arange(c["path"][0][0] + 10, c["path"][-1][0] - 6, 13.0)):
        x = float(vc.centre(z) + way(z)) + (-1, 1)[k % 2] * c["w"] * .45
        LAMPS.append([x, gy(x, z) + 2.6, float(z), 1.25, 27, 1])
say("caves: stone", sum(len(q[1]) for s in basalt.values() for q in s), "lava", sum(len(q[1]) for s in lava.values() for q in s))

# ---- the old lift ----------------------------------------------------------
RUST, PAINT_ = (.62, .20, .12), (.80, .22, .10)


def lift_pylon(z, u, h, lean=(0, 0), wheels=True):
    """A tapering steel mast with a cross-arm, sheaves, a ladder and a cap of snow. Returns both cable points."""
    G = props[chunk(z)]
    p = at(z, u, -1.2)
    d = np.array([lean[0], 1, lean[1]])
    d /= np.linalg.norm(d)
    top = p + d * (h + 1.2)
    M = frame([0, 0, 1], d)
    G.lathe([(.9, 0), (.9, 1.5), (.55, 1.7)], p, 12, "stone", (.8, .8, .85))
    G.tube([p + d * 1.4, p + d * (h * .5), top], [.42, .34, .24], 12, "steel", PAINT_)
    for k in (.25, .55, .85):
        G.tube([p + d * h * k - d * .1, p + d * h * k + d * .1], [.5 - k * .2, .5 - k * .2], 12, "steel", DRK)
    a, b = top - M[:, 0] * 2.5 - d * .3, top + M[:, 0] * 2.5 - d * .3
    G.beam(a, b, .34, .42, "steel", PAINT_, d, .04)
    for s in (-1, 1):
        G.beam(top - d * 1.7, top + M[:, 0] * s * 1.7 - d * .5, .12, .12, "steel", DRK)
    G.soft_slab(top + d * .02, (5.0, .2, .5), M, (6, 1), .09)
    tips = []
    for e in (a, b):
        c = e - d * .5
        G.beam(c - M[:, 2] * 1.1, c + M[:, 2] * 1.1, .14, .22, "steel", DRK, d)
        for s in (-.8, 0, .8):
            q = c + M[:, 2] * s - d * .1
            W = np.stack([M[:, 2], M[:, 0], -d], 1)
            G.lathe([(.05, -.12), (.30, -.12), (.24, 0), (.30, .12), (.05, .12)], q, 12, "steel", (.35, .35, .38), W)
        tips.append(c + d * .22)
    for k in np.arange(2.0, h - .4, .55):  # rungs
        q = p + d * k + M[:, 2] * -.62
        G.tube([q - M[:, 0] * .2, q + M[:, 0] * .2], .025, 4, "steel", DRK, cap=False)
    for s in (-.2, .2):
        G.tube([p + d * 1.8 + M[:, 2] * -.62 + M[:, 0] * s, p + d * (h - .3) + M[:, 2] * -.62 + M[:, 0] * s], .03, 4, "steel", DRK, cap=False)
    busy.append((p[0], z, 4))
    walls[chunk(z)].tube([p, p + d * 7], .55, 6, "steel", cap=False)
    return tips


def chair(p, yaw, tilt=0.0, rod=True):
    """A two-seat chair on its hanger. p: where the hanger grips the cable."""
    G = props[chunk(p[2])]
    c, s = math.cos(tilt), math.sin(tilt)
    M = rot_y(yaw) @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    T = lambda x, y, z: np.asarray(p) + M @ np.array([x, y, z], float)
    if rod:
        G.tube([T(0, .12, 0), T(0, -.4, .02), T(0, -1.3, -.28), T(0, -1.9, -.3)], .045, 6, "steel", DRK)
        G.box(T(0, .05, 0), (.12, .22, .34), "steel", DRK, M)
    for x in (-.62, .62):
        G.tube([T(x, -1.9, -.3), T(x, -2.45, -.32), T(x, -2.62, -.12), T(x, -2.62, .42), T(x, -2.5, .5)], .035, 6, "steel", RUST)
    G.tube([T(-.62, -1.9, -.3), T(.62, -1.9, -.3)], .04, 6, "steel", RUST)
    for k in range(4):
        G.box(T(0, -2.58, -.06 + k * .14), (1.2, .035, .11), "planks", (.95, .55, .25), M, .008)
    for k in range(3):
        G.box(T(0, -2.02 - k * .15, -.30), (1.2, .11, .035), "planks", (.95, .55, .25), M, .008)
    G.soft_slab(T(0, -2.55, .12), (1.15, .16, .5), M, (3, 2), .07, seed=int(p[2]))


def sag(a, b, deep, n=15):
    t = np.linspace(0, 1, n)[:, None]
    return a + (b - a) * t - np.array([0, 4 * deep, 0]) * t * (1 - t)


masts = [lift_pylon(z, -(float(vc.floor_w(z)) + 9), h, lean) for z, h, lean in ((560, 12, (.02, 0)), (632, 13, (-.03, .02)), (706, 14, (.02, -.02)), (782, 13, (.16, .10)))]
for k in range(3):
    for e in (0, 1):
        line = sag(masts[k][e], masts[k + 1][e], 2.6 + e * .5)
        for i in sorted({chunk(q[2]) for q in line}):
            w = [j for j in range(len(line)) if chunk(line[j][2]) == i]
            props[i].tube(line[w[0]:min(w[-1] + 2, len(line))], .045, 5, "steel", (.10, .10, .12), cap=False)
        for j in (3, 7, 11):
            if (k + e + j) % 4:
                chair(line[j], 0 if e else 180, .06 * ((j + e) % 3 - 1))
end = masts[3][1]  # past the last mast the cable lies in the snow
props[chunk(end[2])].tube([end, end + [1.5, -4, 4], at(794, -(float(vc.floor_w(794)) + 3), .1), at(812, -(float(vc.floor_w(812)) - 1), .06)], .045, 5, "steel", (.10, .10, .12))
for z, u, yw, tl in ((800, -46, 40, 1.35), (668, 33, 200, .9), (548, 27, 80, 1.5)):
    if min(abs(u - float(f(z))) for f in WAYS) > 8:
        chair(at(z, u, 1.7), yw, tl, False)

# ---- what comes back: the lift, the baths, the gong -------------------------------------------------------------------------------------------
def free(z, u, room):
    return min(abs(u - float(f(z))) for f in WAYS) > room


# one chair the glacier took: it looks out of a lump of old ice on the bank of the dunes
for z, u, yw in ((1392, -57, 60), (1536, -8, 200)):
    if free(z, u, 12):
        chair(at(z, u, 4.3), yw, .42, True)  # its back, hanger and one armrest still look out
        serac(z + .5, u + .7, 1.5, 1.7, 5, (.12, 0))
        serac(z - .7, u - 1.5, .8, .9, 9, (-.2, .1))
    else:
        say("chair left out", z, u)
# a mast that burns: it leans over the second lake of lava, its cable hangs into it
z0, u0, a0, b0, lv0 = SR.lakes()[1]
mast = lift_pylon(z0 + a0 * 1.34, u0 - b0 * .55, 12, (.10, -.26))
c0 = np.array([float(vc.centre(z0)) + u0 + 1, lv0 - .4, z0 + 2])
for k, e in enumerate(mast):
    line = sag(e, c0 + [k * 5 - 2.5, 0, k * -4], 1.0, 9)
    props[chunk(z0)].tube(line, .045, 5, "steel", (.10, .10, .12), cap=False)
chair(sag(mast[0], c0 + [-2.5, 0, 0], 1.0, 9)[2], 15, .25)
# in the valley its chairs stand by the warm baths
for k, (z, u, r) in enumerate(later(((1972, -64, 7), (2036, 66, 8), (2084, -66, 8.5), (2126, 60, 7), (2150, -56, 6)))):
    sg = 1 if u > 0 else -1
    for j, dz in enumerate((-.35, .45) if k % 2 == 0 else (.1,)):
        q = (z + r * dz, u + sg * (r * 1.62 + .4 * j))
        lie = max(gy(float(vc.centre(q[0])) + q[1] + s, q[0] + w) for s in (-.6, .6) for w in (-.4, .4))
        chair([float(vc.centre(q[0])) + q[1], lie + 2.72, q[0]], -90 * sg + float(vc.yaw(z)) + 14 * (j - .5), 0, False)
# and the gong of the summit hangs beside the bell of ice, in one frame, where the run ends
zf, uf = vc.FINISH + 40, 18.0
p, G = at(zf, uf), props[chunk(zf)]
M = rot_y(float(vc.yaw(zf)) + 200)
T = lambda x, y, z: p + M @ np.array([x, y, z], float)
for x in (-3.4, 0, 3.4):
    G.beam(T(x, -1.2, 0), T(x, 4.9, 0), .42, .42, "beam", (.9, .8, .7), M[:, 2], .06)
    G.soft_slab(T(x, -.05, 0), (1.5, .4, 1.4), M, (3, 3), .16, seed=int(x * 3) + 9)
    walls[chunk(zf)].tube([T(x, -1, 0), T(x, 4.8, 0)], .3, 6, "beam", cap=False)
G.beam(T(-4.3, 5.0, 0), T(4.3, 5.0, 0), .5, .44, "beam", (1.0, .5, .35), (0, 1, 0), .07)
G.soft_slab(T(0, 5.24, 0), (8.7, .3, .62), M, (8, 2), .13, seed=4)
W_ = np.stack([M[:, 0], M[:, 2], -M[:, 1]], 1)  # its face looks at who comes in
G.lathe([(.01, -.16), (.42, -.17), (.52, -.08), (1.10, -.05), (1.28, .02), (1.30, .22), (1.22, .24), (1.20, .10), (.01, .06)], T(-1.7, 2.9, 0), 28, "steel", (1.0, .62, .18), W_)
for x in (-.8, .8):
    G.tube([T(-1.7 + x, 4.8, 0), T(-1.7 + x, 3.9, .02)], .035, 5, "steel", DRK)
G.tube([T(1.7, 4.85, 0), T(1.7, 4.0, 0)], .05, 6, "steel", DRK)
n_, prof_ = 17, ((.05, 4.02), (.26, 3.92), (.52, 3.66), (.66, 3.2), (.76, 2.6), (1.0, 2.05), (1.06, 1.9), (.92, 1.95), (.6, 2.9), (.05, 3.5))
v = np.array([T(1.7 + r_ * math.cos(a), h, r_ * math.sin(a)) for r_, h in prof_ for a in np.arange(n_) * 2 * np.pi / n_])
f = [[a * n_ + b, a * n_ + (b + 1) % n_, (a + 1) * n_ + (b + 1) % n_, (a + 1) * n_ + b] for a in range(len(prof_) - 1) for b in range(n_)]
out_ = T(1.7, 0, 0) * [1, 0, 1]
for part_, way_ in ((f[:6 * n_], 1), (f[6 * n_:], -1)):  # its outside and its inside each for themselves: they share no light and look away from each other
    stone(v, toward(v, part_, lambda c: (c * [1, 0, 1] - out_) * way_), 1.0, np.full(len(v), .85), hard=False, angle=60)
LAMPS.append([*T(-1.7, 2.6, 2.4), .8, 16, 1])
LAMPS.append([*T(1.7, 2.6, 2.4), .8, 16, 0])
busy.append((p[0], zf, 6))

# ---- where the cable car ends ----------------------------------------------
G = props[chunk(0)]
W0 = walls[chunk(0)]
y0 = gy(0, -14)
for s in (-1, 1):  # two leaning portals carry a wheel under a roof
    for z in (-19, -9):
        foot = np.array([s * 6.4, gy(s * 6.4, z) - 1.2, z])
        G.box(foot + [0, .9, 0], (1.7, 1.8, 1.7), "stone", (.75, .75, .8), bevel=.15)
        G.beam(foot + [0, 1.6, 0], [s * 4.4, y0 + 7.6, z], .62, .7, "beam", (.9, .8, .7), (0, 0, 1), .08, seed=z + s)
        G.beam([s * 5.6, y0 + 3.9, z], [s * 2.2, y0 + 7.4, z], .3, .36, "beam", (.9, .8, .7), (0, 0, 1), .05)
    G.beam([s * 4.6, y0 + 7.7, -21.2], [s * 4.6, y0 + 7.7, -6.8], .5, .6, "beam", (.9, .8, .7), bevel=.07)
    W0.poly([[s * 6.4, y0 - 1, -20], [s * 6.4, y0 - 1, -8], [s * 4.6, y0 + 7.6, -8], [s * 4.6, y0 + 7.6, -20]][::int(s)], "beam")
for z in (-19, -9):
    G.beam([-5.2, y0 + 7.9, z], [5.2, y0 + 7.9, z], .5, .6, "beam", (.9, .8, .7), (0, 0, 1), .07)
for s in (-1, 1):  # the roof, open towards the slope
    e = [[0, y0 + 11.0, -22.4], [0, y0 + 11.0, -5.6], [s * 7.0, y0 + 7.6, -5.6], [s * 7.0, y0 + 7.6, -22.4]]
    d = np.array(e[3]) - e[0]
    F_ = np.stack([d / np.linalg.norm(d) * s, np.zeros(3), [0, 0, 1.0]], 1)
    F_[:, 1] = np.cross(F_[:, 2], F_[:, 0])
    mid = np.mean(e, 0)
    G.box(mid, (np.linalg.norm(d), .22, 16.8), "planks", (.6, .5, .45), F_, .03)
    G.soft_slab(mid + F_[:, 1] * .1, (np.linalg.norm(d) + .2, .55, 17.1), F_, (4, 8), .3, seed=3 + s)
    for z in np.linspace(-21.5, -6.5, 7):
        G.beam([0, y0 + 10.7, z], [s * 6.8, y0 + 7.4, z], .18, .26, "beam", (.8, .7, .6), (0, 0, 1), .03)
    for z in (-22.5, -5.5):
        G.beam([0, y0 + 11.05, z], [s * 7.1, y0 + 7.62, z], .16, .5, "beam", (1.0, .5, .35), (0, 0, 1), .03)
G.lathe([(.35, -.35), (.5, -.3), (.5, .3), (.35, .35)], [0, y0 + 6.6, -14], 14, "steel", DRK)
G.lathe([(3.1, -.18), (3.35, -.22), (3.35, -.08), (3.18, 0), (3.35, .08), (3.35, .22), (3.1, .18)], [0, y0 + 6.6, -14], 32, "steel", RED)
for a in range(0, 360, 45):
    d = np.array([math.sin(math.radians(a)), 0, math.cos(math.radians(a))])
    G.beam([0, y0 + 6.6, -14] + d * .45, [0, y0 + 6.6, -14] + d * 3.15, .16, .12, "steel", RED)
G.beam([0, y0 + 6.7, -14], [0, y0 + 8.0, -14], .3, .3, "steel", DRK)
for s in (-1, 1):
    G.tube(sag(np.array([s * 3.3, y0 + 6.6, -14.0]), np.array([s * 3.3, y0 + 17.0, -78.0]), 1.5, 9), .05, 5, "steel", (.10, .10, .12), cap=False)
busy.append((0, -14, 14))
for s in (-1, 1):  # the crest behind it
    for k, (x, z, q) in enumerate(((17, -26, 1.0), (31, -14, .9), (46, 4, 1.2), (24, -42, 1.3))):
        put_rock(("cliff_a", "cliff_c", "cliff_b", "spire")[(k + (s > 0)) % 4], s * x, gy(s * x, z) - .6, z, -s * (60 + k * 20), q, hard=k < 3)
    columns(12, s * 27, -s * 90, 16, 5, 5.5, r=.85, seed=5 + s)

# ---- signs -----------------------------------------------------------------
banner_arch(vc.START + 6, 11, 6.2, 3, RED, title="EMBER BOWL", back="ALPSPACE")
banner_arch(vc.FINISH, 24, 8.5, 2, YEL, title="FINISH", ink=(1, .72, .10), plate=(.035, .035, .05))
NAMES = {"Three breaches": (("FROST TUBE", BLU), ("THE TOOTH", RED), ("LAVA TUBE", YEL)), "Lava river": (("WEST WALL", BLU), ("THE CRUST", RED), ("EMBER RUN", YEL)), "Ash dunes": (("ASH PIPE", RED), ("DUNES", BLU), ("FUMAROLE", YEL)),
         "The second mouth": (("SNOW FLANK", BLU), ("THE LIP", RED), ("CAULDRON", YEL)), "Twin tubes": (("GLASS TUBE", BLU), ("THE ROOF", RED), ("FIRE TUBE", YEL)), "The hall": (("FIRE TUBE", YEL), ("CREVICE", RED), ("GLASS TUBE", BLU)),
         "Ice field": (("BLUE LANE", BLU), ("COLD BATHS", RED), ("STONE GULLY", YEL)), "Lavafall": (("SHELF", BLU), ("LAVAFALL", RED), ("SHELF", YEL)), "The Seam": (("ICE BANK", BLU), ("THE SEAM", RED), ("FIRE DITCH", YEL))}
for q in vc.FORKS:
    for (z, u, *h), (title, tint) in zip(q["marks"], NAMES[q["name"]]):
        near = min(WAYS, key=lambda f: abs(float(f(z)) - u))
        u = float(near(z)) if abs(float(near(z)) - u) < 12 else u
        banner_arch(z, 7.8, max(5.6, (h[0] if h else 4) * .55), 4, tint, title=title, u=u)


# ---- colours and the extra meshes ------------------------------------------
def ground_colour(x, z, u, col, ice):
    """Steep ground is bare basalt, ash lies near the crater."""
    e = .7
    y = vc.terrain(x, z)
    ny = 1 / np.sqrt(1 + ((vc.terrain(x + e, z) - y) / e) ** 2 + ((vc.terrain(x, z + e) - y) / e) ** 2)
    grain = noise(x, z, 7, 3) * .5 + noise(x, z, 2.3, 5) * .35 + noise(x, z, 23, 6) * .3
    k = smooth(0, 1, np.clip((.70 + .10 * grain - ny) / .09, 0, 1))
    w = np.abs(u) - vc.floor_w(z)
    free = np.min([np.abs(u - f(z)) for f in WAYS], 0)
    ash = smooth(9, 26, free) * smooth(-14, 14, w) * (smooth(120, 170, z) * (1 - smooth(1250, 1400, z)) + smooth(1700, 1780, z) * (1 - smooth(2700, 2820, z))) * np.clip(.45 + .6 * grain, 0, .8)
    ash = np.maximum(ash, smooth(2, 15, SR.crater(z, u)) * np.clip(.5 + .8 * grain, 0, .75) * smooth(4, 14, free))  # the second crater is black with it
    stone = np.array([.075, .066, .070]) * (1 + .5 * noise(x, y, 3.1, 8) + .3 * noise(z, y, 1.4, 9))[..., None]
    col = col * (1 - ash[..., None] * .62) + np.array([.30, .26, .27]) * (ash[..., None] * .62)
    # ash on the wind: long soft streaks down the whole run, thin where people ride most
    # under the ice the snow is blue, in the Forge soot lies on it
    cold = np.max([smooth(c[0] - 14, c[0] + 12, z) * (1 - smooth(c[1] - 12, c[1] + 14, z)) * smooth(c[3] + 8, c[3] - 8, np.abs(u - c[2](z))) for c in COLD], 0)
    soot = smooth(930, 965, z) * (1 - smooth(1190, 1225, z)) * np.clip(.35 + .9 * noise(x, z, 13, 51) + .4 * noise(x, z, 4, 52), 0, .8)
    col = col * (1 - soot[..., None] * .5) + np.array([.17, .135, .135]) * soot[..., None] * .5
    a = noise(x * 1.0 + z * .22, z * .16, 9, 21) * .55 + noise(x + z * .15, z * .22, 3.4, 22) * .25 + noise(x, z, 60, 23) * .55
    veil = smooth(.02, .34, a) * (.46 - .16 * smooth(12, 0, free)) * smooth(40, 130, z) * (1 - ice)
    col = col * (1 - veil[..., None]) + np.array([.34, .29, .31]) * veil[..., None]
    col = col * (1 - cold[..., None] * (1 - ice[..., None]) * np.array([.46, .20, .03]))
    k = (k * (1 - ice))[..., None]
    return col * (1 - k) + stone * k * (1 + cold[..., None] * np.array([1.0, 4.0, 6.0]))



# ---- the skylights: a thin, melted lip with snow on it --------------------------------------------------------------------------------------
exec(compile((ROOT / "tools/ember_rims.py").read_text(encoding="utf-8"), "ember_rims.py", "exec"))
SHIFTS += MOVED
for q_ in VAULTS + [(c.inn, c.out, c.keep, c.ice, c.thick, c.cell, c.seed) for c in (frost, forge, glacier, glass_a, fire_a, hall, glass_b, fire_b)]:
    thin(*q_)
shift_solid()
ridge_solid()
COURSE["lava"] = [[[round(q, 1) for q in p] for p in s] for s in LAVA_AT]
(OUT / "lamps.json").write_text(json.dumps(LAMPS), encoding="utf-8")
(OUT / "course.json").write_text(json.dumps(COURSE), encoding="utf-8")
