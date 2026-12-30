"""The long middle of the Frozen Wave: open sea after the storm, the reef, the whirlpool, the floor of the sea between two walls of water, the waterspout and the edge the sea runs over.
Run by frozen_wave_dress.py after the ship and the harbour, in the same names. The story it tells stands in output/long_wave/plan.md: a yellow boat got away, and riders follow its lantern."""
YELLOW, REDB = (.96, .72, .10), (.74, .16, .10)
r_l = np.random.default_rng(907)
_sun = Vector(B(SUNV)).normalized()  # the ship used the name for something else
cz_ = lambda z: float(vc.centre(z))
RAIL = {r["id"]: r for r in COURSE["rails"]}
way_gap = lambda z, u: min(abs(u - float(f(z))) for f in WAYS)


def clear_(z, u, room):
    """Nobody's line, no ramp and no lip within reach."""
    return all(way_gap(z + e, u) > room for e in (-room * .7, 0, room * .7)) and not on_deck(z, u, room * .5) and not any(-8 < z - s["z"] < 40 and s["a"] - 4 < u < s["b"] + 4 for s in vc.STEPS if room < 12)


def crest(pts, h, side=1, seed=0, cell=2.0, over=.62, hard=True, foam=.0, fat=1.0):
    """A frozen crest that follows any line over the ground: a long back, a lip, a hollow face. side 1: it breaks to the right of its line. h: height, may follow the way along it (0 to 1)."""
    p = np.asarray(pts, float)
    s0 = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    n = max(6, int(s0[-1] / cell) + 1)
    s = np.linspace(0, s0[-1], n)
    q = np.stack([np.interp(s, s0, p[:, k]) for k in (0, 1)], 1)
    d = np.gradient(q, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    o = np.stack([-d[:, 1], d[:, 0]], 1) * -side
    t = s / s0[-1]
    H = np.broadcast_to(h(t) if callable(h) else h, n) * (.12 + .88 * np.clip(np.sin(np.pi * np.clip(t, .02, .98)), 0, 1) ** .55) * (1 + .30 * noise(s, s * 0, 17, seed) + .14 * noise(s, s * 0, 6, seed + 1))
    run_ = np.minimum(1, np.minimum(s, s0[-1] - s) / max(2.2, .9 * float(H.max())))
    H = H * (.02 + .98 * np.sin(run_ * np.pi / 2) ** .8)  # it rises out of the snow and sinks back into it
    prof = np.array([(-2.6, -.10), (-1.9, .16), (-1.2, .46), (-.62, .78), (-.12, .97), (.26, 1.0), (over * .92, .88), (over, .74), (over * .72, .74), (.18, .62), (-.02, .38), (.00, .14), (.20, -.12)])
    m = len(prof)
    S_, J = np.meshgrid(s, np.arange(m), indexing="ij")
    rb = ridge(S_ + 1.5 * noise(S_, J * 2.0, 8, seed + 2), J * .4, 3.4, seed + 3)
    a, b = prof[:, 0][None] * fat, prof[:, 1][None]
    a = a + (.10 + .22 * (J >= 5) * (J <= 8)) * (rb - .4)
    x, z = q[:, :1] + o[:, :1] * a * H[:, None], q[:, 1:] + o[:, 1:] * a * H[:, None]
    base = rim(q[:, 0], q[:, 1])[:, None]
    k = np.clip(np.abs(J - 7) / 6.0, 0, 1) ** 2
    y = (base * (1 - k) + rim(x, z) * k) + b * H[:, None] * (1 + .10 * rb * (J > 2) * (J < 9))
    P = np.stack([x, y - .35 * (1 - run_)[:, None] ** 2, z], -1)
    back = np.clip(1 - J / 5.0, 0, 1)
    th = np.where(J <= 5, .12 + .55 * back, np.interp(J, (5, 7, 12), (.06, .05, .80))) * np.clip((H[:, None] / 14) ** .5, .25, 1)
    fo = np.interp(J, (0, 2, 5, 7, 9, 12), (.45, .5, .8, .95, .34, .18)) + .2 * rb + foam
    mid = np.stack([q[:, 0] - o[:, 0] * H * .25, base[:, 0] + H * .35, q[:, 1] - o[:, 1] * H * .25], -1)
    V_ = np.interp(J, np.arange(m), np.concatenate([[0], np.cumsum(np.hypot(*np.diff(prof, axis=0).T))])) * H.mean() + seed
    edge_ = sharp_crest(P, 3, 7, seed + 60) if hard else None
    K_ = edge_[1] if edge_ else (lambda e: e)
    ice(edge_[0] if edge_ else P, np.stack([K_(S_), K_(V_)], -1), K_(th), K_(fo), .9, lambda e: e - mid[:, None], hard=hard)
    r_ = np.random.default_rng(seed + 40)
    for i in range(2, n - 2, max(1, int(3.2 / cell))):  # it frays
        if H[i] > 1.2 and r_.random() < .8:
            L = H[i] * r_.uniform(.18, .5)
            horn(P[i, 7] + [0, .02 * H[i], 0], (o[i, 0], r_.uniform(-.5, .1), o[i, 1]), L, .05 + .05 * H[i] ** .7, (0, -r_.uniform(.3, .9), 0), uv0=(s[i], 0), rows=3, sides=4)
    for i in range(0, n, max(1, int(6 / cell))):
        busy.append((q[i, 0], q[i, 1], 2 + H[i]))
    return P


def crown(z, u, r, h, n=26, seed=0, wide=.55):
    """Water thrown up all round something that fell or stood in its way."""
    c, r_ = X3(z, u, -.5), np.random.default_rng(seed)
    for k in range(n):
        a = k * 2 * np.pi / n + r_.uniform(-.08, .08)
        o = np.array([math.cos(a), 0, math.sin(a)])
        p = c + o * r * r_.uniform(.9, 1.12)
        p[1] = float(rim(p[0], p[2])) - .6
        L = h * r_.uniform(.45, 1.1)
        t = horn(p, o * r_.uniform(.10, wide) + [0, 1, 0], L, .10 + .095 * L, o * r_.uniform(.1, .55) - [0, r_.uniform(.05, .45), 0], uv0=(k * 1.7, z), thick=.20, foam=.55, rows=6, sides=6, hard=L > 4, big=L > 5)
        for _ in range(3 if L > 3 else 1):
            lumps(t[-1] + o * r_.uniform(0, .25 * L) + [r_.uniform(-1, 1), r_.uniform(-.1, .12) * L, r_.uniform(-1, 1)], r_.uniform(.06, .24), k)


def spar(r, thick=.36, thin=.20, tint=(.86, .70, .52), seed=0, cross=(.3, .7)):
    """A mast or yard torn off the ship: it lies under its rail, banded with iron, propped on its own crosstrees."""
    p = np.asarray(r["points"], float)
    w = np.linspace(thick, thin, len(p))
    q = p - np.array([0, 1, 0]) * (w + .02)[:, None]
    for i in sorted({chunk(e[2]) for e in q}):
        k = [j for j in range(len(q)) if chunk(q[j][2]) == i]
        lo, hi = k[0], min(k[-1] + 2, len(q))
        if hi - lo > 1:
            props[i].tube(q[lo:hi], w[lo:hi], 9, "beam", tint, cap=True, seed=seed)
    d = (p[-1] - p[0]) * [1, 0, 1]
    d /= np.linalg.norm(d)
    s_ = np.array([d[2], 0, -d[0]])
    for t in np.arange(.08, 1, .13):
        j = int(t * (len(q) - 1))
        props[chunk(q[j][2])].tube([q[j] - d * .12, q[j] + d * .12], [w[j] + .035] * 2, 9, "steel", (.34, .30, .28), cap=False)
    for t in cross:
        j = int(t * (len(q) - 1))
        for sd in (-1, 1):  # a crosstree on each side, down into the snow
            a = q[j] - [0, .05, 0]
            b = a + s_ * sd * 2.6
            b[1] = float(rim(b[0], b[2])) - .3
            props[chunk(a[2])].tube([a, b], [.15, .11], 6, "beam", tint)
    for e, sg in ((0, -1), (-1, 1)):  # broken ends
        for k in range(6):
            a = k * 1.05 + seed
            o = q[e] + s_ * w[e] * .6 * math.cos(a) + np.array([0, w[e] * .5 * math.sin(a) - .05, 0])
            props[chunk(q[e][2])].tube([o, o + d * sg * r_l.uniform(.5, 1.5) - [0, .25, 0]], [.09, .015], 4, "beam", (1, .85, .66))
    return p, s_


_ground2 = X3


def boat_at(p, yaw, pitch, roll, tint, lit=True):
    """A ship's boat anywhere in the air or on a wall."""
    global X3
    X3 = lambda z, u, up=0.0: np.asarray(p, float) + [0, up - .35, 0]
    rowboat(p[2], 0, yaw, pitch, roll, tint, oars=False)
    X3 = _ground2
    R = turned(yaw, pitch, roll)
    g = props[chunk(p[2])]
    a, b = p + R @ np.array([0, .9, 2.5]), p + R @ np.array([0, 2.3, 2.7])
    g.tube([a, b], .05, 5, "steel", (.30, .24, .14))
    if lit:
        lantern(b - R @ np.array([0, .1, .45]), .95, strength=16, reach=24)


def buoy(z, u, tint, pitch, roll, seed=0):
    """A bell buoy that froze while it danced."""
    p, R, g = X3(z, u, .2), turned(seed * 40, pitch, roll), props[chunk(z)]
    white = (.94, .93, .90)
    g.lathe([(0, -1.4), (1.3, -1.0), (1.75, -.1), (1.75, .5)], p, 14, "steel", tint, R), g.lathe([(1.82, .46), (1.82, .66), (1.5, .72), (0, .80)], p, 14, "steel", white, R)
    e = lambda k, r, y: p + R @ np.array([math.cos(k * np.pi / 2 + .785) * r, y, math.sin(k * np.pi / 2 + .785) * r])
    for k in range(4):
        g.beam(e(k, 1.3, .7), e(k, .42, 4.0), .12, .12, "steel", tint, bevel=0)
        for y, r in ((1.8, .99), (3.0, .67)):
            g.beam(e(k, r, y), e(k + 1, r, y), .08, .08, "steel", white, bevel=0)
    g.lathe([(0, 2.95), (.10, 2.9), (.20, 2.7), (.27, 2.35), (.40, 2.08), (.34, 2.10), (0, 2.2)], p, 10, "steel", (.86, .62, .22), R)
    g.lathe([(.62, 3.96), (.62, 4.08), (0, 4.12)], p, 8, "steel", tint, R)
    lantern(p + R @ np.array([0, 4.75, 0]), 1.0, strength=14, reach=26)
    icicles([e(0, 1.0, 1.8), e(1, 1.0, 1.8), e(2, 1.0, 1.8)], 8, .9, seed), icicles([e(2, .7, 3.0), e(3, .7, 3.0), e(0, .7, 3.0)], 6, .7, seed + 1)
    walls[chunk(z)].box(p + [0, 1.6, 0], (3.0, 4.6, 3.0), "stone", (1, 1, 1), R, 0)
    busy.append((p[0], z, 5))


def driftwood(rows):
    """What floated off the ship, with a lantern here and there: the trail."""
    for k, (z, u, lit) in enumerate(rows):
        if not clear_(z, u, 6.5):
            say("no room for drift at", z, u)
            continue
        for e in range(3):
            q = X3(z + r_l.uniform(-1.9, 1.9), u + r_l.uniform(-1.9, 1.9), r_l.uniform(.0, .4))
            R = turned(r_l.uniform(0, 360), r_l.uniform(-28, 28), r_l.uniform(-28, 28))
            case(q, R, r_l.uniform(1.0, 1.45), e + k) if (e + k) % 2 else barrel(q, R @ turned(0, 90 * (e % 2)), 1.1)
        if lit:
            a = X3(z, u, 0)
            props[chunk(z)].tube([a - [0, .5, 0], a + [.3, 2.5, 0]], .07, 6, "beam", OAK)
            lantern(a + [.3, 2.35, -.35], 1.0, strength=14, reach=24)
        busy.append((cz_(z) + u, z, 5))


# ==== 1330 to 1840, the long swell: after the storm the sea only rolls ====================================
for k, (a, L, u, h, side) in enumerate(((1392, 150, -62, 11, 1), (1470, 170, 66, 13, -1), (1560, 160, -64, 12, 1), (1668, 150, 64, 11, -1))):
    q = hump(a - 4, a + L + 4, .8)
    wave(a, a + L, lambda z, u=u, a=a, L=L, side=side: u + side * 5 * np.sin((np.asarray(z, float) - a) / L * np.pi), lambda z, h=h, q=q: h * (1.0 + .5 * q(z)), lambda z, h=h, q=q: h * (.10 + .90 * q(z)), lambda z, q=q: .30 + .14 * q(z), side, 3.6, seed=1500 + k * 7, claws=.0, back=3.2, lace=False, spray=0, ribs=.5, rough=.7)
buoy(1436, -37, REDB, 9, 14, 1), buoy(1624, 37, (.12, .46, .28), -8, -16, 2), buoy(1806, -37, REDB, 6, -12, 3)
spar(RAIL["drift_mast"], seed=2)
for k, (z0, u0, z1, u1, h, side) in enumerate(((1362, 42, 1428, 27, 5.0, -1), (1404, -46, 1462, -30, 5.6, 1), (1500, 46, 1572, 34, 6.2, -1), (1520, -26, 1590, -43, 5.2, 1), (1610, 44, 1650, 38, 4.6, -1), (1764, -46, 1836, -27, 6.0, 1), (1770, 45, 1826, 30, 5.4, -1))):
    t = np.linspace(0, 1, 24)
    zz = z0 + (z1 - z0) * t
    crest([(cz_(z) + u0 + (u1 - u0) * q + 3.0 * math.sin(q * 5 + k), z) for q, z in zip(t, zz)], h, side, 1560 + k * 7, 2.4, foam=.05, fat=1.25)


def dolphin(c, f, up, L, seed):
    """One of the pod: nose along f, back along up; as clear as the water it came out of."""
    f, up = np.asarray(f, float) / np.linalg.norm(f), np.asarray(up, float)
    up = up - f * (up @ f)
    up /= np.linalg.norm(up)
    r, t = np.cross(up, f), np.linspace(0, 1, 15)
    a = np.linspace(0, 2 * np.pi, 13)
    w = np.interp(t, (0, .035, .09, .13, .19, .30, .42, .58, .75, .90, 1), (.008, .026, .032, .052, .088, .108, .112, .092, .055, .024, .016)) * L
    h = np.interp(t, (0, .035, .09, .13, .19, .30, .42, .58, .75, .90, 1), (.008, .020, .026, .062, .100, .122, .128, .108, .072, .038, .028)) * L
    mid = c + f * ((.46 - t) * L)[:, None] - up * (((t - .42) ** 2) * .55 * L)[:, None]  # it bends as it leaps
    P = mid[:, None] + r * (w[:, None] * np.cos(a))[..., None] + up * (h[:, None] * np.sin(a))[..., None]
    ice(P, np.stack(np.broadcast_arrays((t * L)[:, None] + seed, a[None] * .5), -1), (.40 - .22 * np.sin(a))[None] * np.ones((15, 1)), (.10 + .55 * np.clip(np.sin(a), 0, 1) ** 2)[None] * np.ones((15, 1)), 1.0, lambda e, m=mid: e - m[:, None], hard=False, closed=True)

    def fin(root, tip, back, wide, thin):  # a thin blade, thick at its root
        s_ = np.linspace(0, 1, 5)
        ln = root + (tip - root) * s_[:, None] + back * (s_ ** 2)[:, None]
        half = wide * (1 - s_ ** 1.6) * .5 + .01
        n_ = np.cross(tip - root, f)
        n_ /= np.linalg.norm(n_)
        g = np.linspace(0, 2 * np.pi, 7)
        Q = ln[:, None] + f * (half[:, None] * np.cos(g))[..., None] + n_ * ((thin * (1 - s_ * .8))[:, None] * np.sin(g))[..., None]
        ice(Q, np.stack(np.broadcast_arrays((s_ * wide)[:, None] + seed, g[None] * .3), -1), .10, .45, 1.0, lambda e, l=ln: e - l[:, None], hard=False, closed=True)

    b = c + f * .02 * L + up * .115 * L
    fin(b, b + up * .13 * L - f * .10 * L, -f * .05 * L, .17 * L, .012 * L)
    for sd in (-1, 1):
        q = c + f * .14 * L + r * sd * .085 * L - up * .06 * L
        fin(q, q + r * sd * .12 * L - up * .10 * L - f * .06 * L, -f * .05 * L, .10 * L, .010 * L)
        q = mid[-1] + f * .01 * L
        fin(q, q + r * sd * .15 * L - f * .05 * L, -f * .07 * L, .10 * L, .010 * L)


def pod(z0, half, high, n):
    """Seven dolphins in one leap from left to right right over the way, and the water they drew along: an arch to ride under."""
    q = np.linspace(.02, .98, 60) * np.pi
    U, Y = -half * np.cos(q), high * np.sin(q) ** .8
    Zc = z0 + 9 * (q / np.pi - .5)
    g = float(rim(cz_(z0), z0))
    c = np.stack([np.array([cz_(z) for z in Zc]) + U, np.maximum(g + Y - 1.1, [float(rim(cz_(z) + u, z)) - .8 for z, u in zip(Zc, U)]), Zc], -1)
    t = np.gradient(c, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    o = np.cross(t, [0, 0, 1.0])
    o /= np.linalg.norm(o, axis=1, keepdims=True)
    b_ = np.cross(t, o)
    for k in range(3):  # three strands of water that part and meet again
        ph = q * 3.1 + k * 2.1
        d = c + b_ * (np.sin(ph) * (1.1 + .5 * k))[:, None] - o * (np.abs(np.cos(ph)) * .5)[:, None]
        w = (.16 + .55 * np.abs(np.cos(q)) ** 3 + .10 * np.sin(q * 11 + k)) * (1 - .25 * k)
        a = np.linspace(0, 2 * np.pi, 8)
        P = d[:, None] + o[:, None] * (w[:, None] * np.cos(a))[..., None] * .7 + b_[:, None] * (w[:, None] * np.sin(a))[..., None] * 1.5
        ice(P, np.stack(np.broadcast_arrays((q * half)[:, None] + k * 9, a[None] * .4), -1), .12, .55 + .3 * np.cos(a)[None], 1.0, lambda e, d=d: e - d[:, None], hard=False, closed=True)
        for i in range(4 + k, 58, 5):
            horn(d[i], (r_l.uniform(-.4, .4) - .3 * t[i, 0], -1, r_l.uniform(-.3, .3)), r_l.uniform(.5, 1.7) * (.6 + abs(math.cos(q[i]))), .07, (0, -.2, 0), rows=3, sides=4, uv0=(i, k))
    for k in range(n):
        i = int(np.interp(k, (0, n - 1), (6, 53)))
        dolphin(c[i] + [0, 1.35, 0] + b_[i] * (1.6 if k % 2 else -1.4), t[i], -o[i] if o[i, 1] < 0 else o[i], 5.2 + .5 * (k % 3), 40 + k)
    crown(Zc[0], U[0], 3.4, 6.0, 20, 61), crown(Zc[-1], U[-1], 3.0, 4.6, 18, 62)
    busy.extend([(c[0, 0], z0, 6), (c[-1, 0], z0, 6)])


pod(1668, 32.0, 10.5, 7)
driftwood(((1384, 18, 1), (1424, 26, 0), (1500, 34, 1), (1566, -24, 1), (1642, 4, 0), (1668, -28, 1), (1716, 22, 0), (1822, 30, 1)))

# ==== 1840 to 2380, the needle's eye: a reef, and the swell that burst on it ==============================
for k, (z, u, r, h, name) in enumerate(((1908, -8, 3.0, 13, "spire"), (1957, 10, 3.2, 14, "tower"), (1992, -18, 3.4, 17, "tower"), (2004, 20, 3.0, 15, "spire"), (2130, 9.5, 3.2, 14, "tower"), (2160, -17, 2.8, 12, "spire"), (2178, -9, 2.6, 11, "spire"),
                                        (1912, -58, 6, 22, "tower"), (1968, -63, 7, 30, "spire"), (2020, -60, 5, 20, "tower"), (2110, -61, 6, 26, "spire"), (2180, -56, 5, 18, "tower"), (1920, 57, 5, 20, "spire"), (1998, 61, 6, 28, "tower"), (2060, 62, 7, 32, "spire"), (2112, 58, 5, 20, "tower"), (2200, 52, 5, 17, "spire"))):
    if way_gap(z, u) < r + 6.5:
        say("reef tooth stands in a line at", z, u, round(way_gap(z, u), 1))
        continue
    x, kk = cz_(z) + u, r / 4.9
    put_rock(name, x, ground(x, z) - .8, z, k * 71, (kk, np.clip((h + .8) / (15 if name == "tower" else 20), kk * .8, kk * 2.1), kk))
    for e, (dx, dz, big) in enumerate(((.95, -.6, .26), (-.9, .7, .22))):
        put_rock(("boulder_a", "boulder_b")[(k + e) % 2], x + r * dx, ground(x + r * dx, z + r * dz) - .1, z + r * dz, k * 33 + e * 100, r * big)
    busy.append((x, z, r + 3))
    a = np.linspace(1.15 * np.pi, 1.95 * np.pi, 9)  # the swell came from up the hill and broke against its back
    if abs(u) > 30:
        crest([(x + (r + 2.2) * math.cos(q), z + (r + 2.2) * math.sin(q)) for q in a], .20 * h, 1, 1700 + k, 1.6, hard=True, foam=.1)
for k, (z, w, hh, dd) in enumerate(((2036, .84, 1.02, 1.3), (2064, .92, 1.22, 1.5), (2092, .80, .96, 1.2))):  # the eye: three rocks that lean on each other
    x = cz_(z) + float(road["needle"]["u"](z))
    y = min(ground(x + s * 15, z) for s in (-1, 1)) - .6
    put_rock("rock_arch", x, y, z, float(vc.yaw(z)) + 180 * (k % 2), (w, hh, dd))
crown(2060, -84, 9, 30, 34, 31), crown(1996, 84, 7, 22, 28, 32), crown(2146, 78, 5, 15, 22, 33)
boat_at(X3(2214, 24, .5), -12, -7, 9, YELLOW)

# ==== 2380 to 2990, the maelstrom ==========================================================================
WC = np.array([cz_(2662), 2662.0])
for arm_ in range(6):  # crests that wind down into the eye, broken wherever somebody rides
    a = np.linspace(0, 1.55 * np.pi, 120)
    rr = 118 * np.exp(-a * .30)
    th = a + arm_ * np.pi / 3
    pts = np.stack([WC[0] + rr * np.cos(th), WC[1] + rr * np.sin(th) * 1.25], 1)
    good = [2400 < q[1] < 2930 and abs(q[0] - cz_(q[1])) < 74 and clear_(q[1], q[0] - cz_(q[1]), 7.5 + .03 * w) for q, w in zip(pts, rr)]
    i = 0
    while i < len(pts):
        j = i
        while j < len(pts) and good[j]:
            j += 1
        while j - i > 5:
            e = min(j, i + 40)
            crest(pts[i:e], 1.5 + .055 * rr[(i + e) // 2], 1, 1800 + arm_ * 9 + i, 2.2, foam=.05, fat=1.15)
            i = e - 1 if e < j else j
        i = max(j, i) + 1
for k, (a, b, u, h, side) in enumerate(((2440, 2700, -80, 27, 1), (2650, 2880, -76, 22, 1), (2430, 2620, 82, 22, -1), (2596, 2860, 84, 29, -1))):  # the rim of the whirl, turned in on itself
    q = hump(a - 5, b + 5, .6)
    I, _o = wave(a, b, lambda z, u=u, a=a, b=b: u + np.sign(u) * 9 * np.cos((np.asarray(z, float) - (a + b) / 2) / (b - a) * np.pi), lambda z, h=h, q=q: h * (.35 + .35 * q(z)), lambda z, h=h, q=q: h * (.10 + .90 * q(z)), lambda z, q=q: .34 + .44 * q(z), side, 3.4, seed=1900 + k * 7, back=1.6, spray=.25, ribs=1.5)
    if k == 0:  # the yellow boat, high on its wall
        n_, m_ = I.shape[:2]
        p = I[int(n_ * .52), int(m_ * .42)]
        boat_at(p + [1.0, .2, 0], 4, -16, -58, YELLOW)


bridge(deck["whirl_arm"], seed=75, root=(.10, .30))  # its root ends early, so there is room to ride under it
bridge(deck["arm"], seed=76)
for z_ in (3888, 3908, 3928):  # the sun shines through the ice: it is green under there, never black
    d_ = deck["arm"]
    LAMPS.append([*np.round([float(vc.centre(z_)) + float(d_["u"](z_)), float(d_["y"](z_)) - 1.9, z_], 2).tolist(), 22, 24, 0])
zc_ = np.arange(2748, 2838, 1.0)
for h_ in range(2):  # out through its throat: two strands of water wound round the way
    ph = (zc_ - 2748) / 30 * 2 * np.pi + h_ * np.pi
    mx, my = np.array([cz_(z) + np.interp(z, (2756, 2790, 2826), (-4, -3, -2)) for z in zc_]), np.array([float(rim(cz_(z) - 3, z)) + 1.5 for z in zc_])
    my = np.convolve(np.pad(my, 6, "edge"), np.ones(13) / 13, "valid")
    rr_ = 13.6 + 1.3 * noise(zc_, zc_ * 0, 13, 70 + h_) + .7 * noise(zc_, zc_ * 0, 5, 72 + h_)
    c = np.stack([mx + rr_ * np.cos(ph), my + rr_ * np.sin(ph), zc_], -1)
    t = np.gradient(c, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    o = (np.stack([mx, my, zc_], -1) - c) / 13.0
    b_ = np.cross(t, o)
    a = np.linspace(0, 2 * np.pi, 13)
    w = (.75 + .7 * ridge(zc_, zc_ * 0, 7, 77 + h_)) * (1.35 - .75 * np.clip(np.sin(ph), 0, 1)) * np.clip(np.minimum(zc_ - 2747, 2838 - zc_) / 12, .15, 1)  # heavy at its foot, thin overhead
    fl_ = 1 + .16 * np.cos(a * 5)[None] + .10 * noise(np.repeat(zc_[:, None], 13, 1), np.repeat(np.sin(a)[None] * 3, len(zc_), 0), 3.2, 79 + h_)
    sn_ = np.sin(a)[None]
    tear_ = 1.9 + 2.3 * ridge(zc_ * 1.0, zc_ * 0 + 3, 5.5, 91 + h_)[:, None] * np.clip(sn_, 0, 1) + 1.1 * noise(np.repeat(zc_[:, None], 13, 1), np.repeat(sn_ * 4, len(zc_), 0), 2.6, 93 + h_) * np.abs(sn_)  # its forward edge is torn into tongues
    P = c[:, None] + (o[:, None] * (np.cos(a)[None] * fl_)[..., None] * .42 + b_[:, None] * (sn_ * tear_)[..., None] * 1.25 + o[:, None] * (np.clip(sn_, 0, 1) ** 3 * .55 * tear_ - np.clip(-sn_, 0, 1) ** 2 * .7)[..., None]) * w[:, None, None]
    up_ = P[..., 1].max(1) > rim(c[:, 0], c[:, 2]) - .6
    ice(P, np.stack(np.broadcast_arrays((zc_ * 1.8)[:, None], a[None] * 1.6), -1), .34 - .24 * np.abs(sn_), .14 + .62 * np.clip(sn_, 0, 1) ** 2, .95, lambda e, c=c: e - c[:, None], keep=np.broadcast_to((up_[:-1] | up_[1:])[:, None], (len(zc_) - 1, 12)), closed=True)
    for i in range(3, len(zc_) - 3, 2):
        if c[i, 1] - my[i] > 1:  # its edge is torn, forwards and outwards
            horn(P[i, 3], b_[i] + o[i] * r_l.uniform(-.5, .3) + [0, r_l.uniform(-.3, .3), 0], r_l.uniform(.8, 3.2) * w[i], .30 * w[i], (0, -.35, 0), .12, .8, rows=3, sides=4, uv0=(zc_[i], 0))
        if c[i, 1] - my[i] > 3 and i % 4 == 3:
            horn(P[i, 2], (r_l.uniform(-.2, .2), -1, r_l.uniform(-.1, .4)), r_l.uniform(.8, 2.6), .16, (0, 0, .1), uv0=(zc_[i], 0), rows=3, sides=4)

for k, (z0, z1, u0, u1, h) in enumerate(((2872, 2930, 58, 50, 5.0), (2914, 2976, 56, 48, 7.0), (2960, 3024, 55, 47, 9.0))):  # the water draws aside, higher with each step, before the walls stand
    for side in (-1, 1):
        zz = np.linspace(z0 + 6 * side, z1 + 6 * side, 26)
        pts = [(cz_(z) + side * (u0 + (u1 - u0) * i / 25 + 2.0 * math.sin(i * .45 + k)), z) for i, z in enumerate(zz)]
        good = [clear_(z, x - cz_(z), 7) for x, z in pts]
        for near in (3, 6, 9):  # where a line comes close it stands a little further out
            if not all(good):
                pts = [(x + side * 3, z) for x, z in pts]
                good = [clear_(z, x - cz_(z), 6) for x, z in pts]
        free = [i for i, g in enumerate(good) if g]
        if len(free) > 9 and free[-1] - free[0] == len(free) - 1:
            crest(pts[free[0]:free[-1] + 1], h * (1 if side < 0 else .88), -side, 2300 + k * 11 + side, 2.4, foam=.05, fat=1.3)
        else:
            print("no room to part the water at", z0, side, good.count(False))

# ==== 2990 to 3696, the parted sea: two walls of green water, and what lay under it =======================
WHALE = (3300.0, 17.0, 21.0)  # where it hangs in the left wall: z, metres above the floor, half its length


def whale_(Z, Y, thick, foam):
    t = (Z - WHALE[0]) / WHALE[2]
    half = 5.4 * np.clip(1 - np.abs(np.clip(t * 1.05 + .10, -1, 1)) ** 2.1, 0, 1) ** .72 * (1 - .45 * np.clip(t, 0, 1))
    mid = WHALE[1] + 2.2 * np.clip(t, 0, 2) ** 2 - 1.2 * np.clip(-t, 0, 1)
    d = np.abs(Y - mid) - half
    fluke = np.maximum(np.abs(t - 1.06) * WHALE[2] - 1.6 - .32 * np.abs(Y - mid - 1), np.abs(Y - mid - 1) - 6.2)
    fin = np.maximum(np.abs((Z - WHALE[0] + 7) + (Y - mid + 5) * .7) - 1.7, np.abs(Y - mid + 7.5) - 4.2)
    m = 1 - smooth(-.9, 1.1, np.minimum(np.minimum(d, fluke), fin))
    halo = np.exp(-np.maximum(d, 0) / 9) * smooth(1.9, 1.2, np.abs(t))
    thick = thick * (1 - .72 * halo)
    return thick * (1 - m) + .97 * m, foam * (1 - .85 * halo) * (1 - m)


walls_ = []
for side, seed in ((1, 2100), (-1, 2120)):
    H_ = lambda z, s=seed: 43 * np.minimum(1, .14 + .86 * smooth(3048, 3130, z)) * (1 - .82 * smooth(3600, 3690, z)) * (1 + .07 * np.sin(np.asarray(z, float) * .031 + s))
    U_ = lambda z, sd=side: -sd * (42 + 3.0 * np.sin(np.asarray(z, float) * .017 + sd) + 16 * smooth(3600, 3690, z) + 12 * smooth(3110, 3048, z))
    R_ = lambda z, s=seed: .44 + .17 * smooth(3060, 3140, z) * (1 - smooth(3600, 3680, z)) + .035 * np.sin(np.asarray(z, float) * .045 + s)
    for z0, z1, cell in (((3048, 3250, 3.6), (3250, 3352, 1.75), (3352, 3692, 3.6)) if side > 0 else ((3048, 3692, 3.6),)):
        I, _o = wave(z0, z1, U_, 12.0, H_, R_, side, cell, seed=seed, claws=.6, back=.9, spray=.25, ribs=1.25, mark=whale_ if cell < 2 else None)
        if cell < 2:
            walls_.append(I)
I = walls_[0]
d_ = np.abs(I[..., 2] - (WHALE[0] - WHALE[2] * .66)) + 2.0 * np.abs(I[..., 1] - rim(I[..., 0] * 0 + np.array([cz_(z) - 42 for z in I[:, 0, 2]])[:, None], I[..., 2]) - (WHALE[1] - 1.4))
i, j = np.unravel_index(d_.argmin(), d_.shape)
e_ = np.cross(I[i + 1, j] - I[i - 1, j], I[i, j + 1] - I[i, j - 1])
e_ = e_ / np.linalg.norm(e_) * (1 if e_[0] > 0 else -1)
M_ = frame(e_, (0, 1, 0))
M_ = np.stack([M_[:, 0], e_, np.cross(M_[:, 0], e_)], 1)
EYE = I[i, j] + e_ * .10
props[chunk(EYE[2])].lathe([(1.25, -.35), (1.12, .16), (.86, .24)], EYE, 16, "steel", (.06, .10, .11), M_), props[chunk(EYE[2])].lathe([(.86, .24), (.70, .36), (.44, .44)], EYE, 16, "steel", (.95, .62, .16), M_)
props[chunk(EYE[2])].lathe([(.44, .44), (.25, .50), (0, .52)], EYE, 12, "steel", (.015, .02, .025), M_)


def shell_ramp(d):
    """The upper half of a clam as big as a boat shed: ribs to ride up, a wavy rim."""
    zz = np.arange(d["z0"], d["z1"] + .1, 2.0)
    q = np.linspace(-1, 1, 33)
    G, B_l = [], []
    for z in zz:
        k = (z - d["z0"]) / (d["z1"] - d["z0"])
        w = d["w"] * (.80 + .20 * smooth(0, .35, k))
        x = cz_(z) + float(d["u"](z)) + q * w
        rb = .11 * (np.cos(q * np.pi * 8) - 1) * (.35 + .65 * k)
        G.append(np.stack([x, float(d["y"](z)) + SR.deck_bank(d, q, z) + rb, z + (1.5 * k ** 4) * (1 - 1.3 * q ** 2 + .22 * np.cos(q * np.pi * 8)) * 1.0], -1))
        g0 = float(rim(cz_(z) + float(d["u"](z)), z))
        B_l.append(np.stack([x, np.maximum(g0 - .5, G[-1][:, 1] - .45 - .75 * (1 - q ** 2) * (1 - k * .6)), G[-1][:, 2] - .15], -1))
    G, B_l = np.array(G), np.array(B_l)
    for i in range(len(zz) - 1):
        for j in range(32):
            f = [G[i, j], G[i + 1, j], G[i + 1, j + 1], G[i, j + 1]]
            band = .5 + .5 * math.sin(i * 1.15)  # it grew a ring every year
            valley = .5 - .5 * math.cos((q[j] + q[j + 1]) / 2 * np.pi * 8)
            tint = np.array((.99, .90, .86)) * (1 - .13 * band) * (1 - .16 * valley) * np.array((1, 1 - .10 * band, 1 - .07 * band))
            g = props[chunk(zz[i])]
            turn_to(g, f, (0, 1, 0), "snow", tuple(tint), np.array([0, 0, 1.0])), turn_to(walls[chunk(zz[i])], f, (0, 1, 0), "stone")
            f = [B_l[i, j], B_l[i + 1, j], B_l[i + 1, j + 1], B_l[i, j + 1]]
            turn_to(g, f, (0, -1, 0), "snow", (.62, .50, .52), np.array([0, 0, 1.0]))
    for j in range(32):  # its thick rim
        turn_to(props[chunk(zz[-1])], [B_l[-1, j], B_l[-1, j + 1], G[-1, j + 1], G[-1, j]], (0, 0, 1), "snow", (.98, .80, .76))
    for i in range(len(zz) - 1):
        for j, sd in ((0, -1), (32, 1)):
            lay = 6  # it grew thicker layer by layer: every layer a little further out than the one below
            for e in range(lay):
                lo_, hi_ = e / lay, (e + 1) / lay
                at = lambda s_, w_, push: (B_l[i + s_, j] * (1 - w_) + G[i + s_, j] * w_) + [sd * push * (.6 + .4 * math.sin((i + s_) * .9 + e * 1.7)), 0, 0]
                bulge = lambda w_: .34 * math.sin(w_ * math.pi) + .02
                tint = np.array((.96, .82, .78)) * (.74 + .26 * (e + 1) / lay) * (1 - .10 * (e % 2))
                p_, r_out = [at(0, lo_, bulge(lo_) + (.13 if e else 0)), at(1, lo_, bulge(lo_) + (.13 if e else 0))], [at(1, hi_, bulge(hi_) if hi_ < 1 else 0), at(0, hi_, bulge(hi_) if hi_ < 1 else 0)]
                turn_to(props[chunk(zz[i])], p_ + r_out, (sd, .25, 0), "snow", tuple(tint), np.array([0, 0, 1.0]))
                if e:  # the step under it
                    turn_to(props[chunk(zz[i])], [at(0, lo_, bulge(lo_)), at(1, lo_, bulge(lo_)), p_[1], p_[0]], (0, -1, 0), "snow", (.46, .36, .38), np.array([0, 0, 1.0]))
    r_b = np.random.default_rng(3415)
    for sd, j in ((-1, 0), (1, 32)):
        for c_ in range(9):  # barnacles in families
            i, w_ = int(r_b.integers(5, len(zz) - 2)), r_b.uniform(.25, .8)
            for _ in range(int(r_b.integers(4, 9))):
                o = B_l[i, j] * (1 - w_) + G[i, j] * w_ + [sd * (.30 + .1 * w_), r_b.uniform(-.35, .35), r_b.uniform(-.9, .9)]
                s_ = r_b.uniform(.10, .24)
                M_b = frame(np.array([sd, r_b.uniform(-.2, .5), r_b.uniform(-.3, .3)]), (0, 1, 0))
                M_b = np.stack([M_b[:, 0], M_b[:, 2], np.cross(M_b[:, 0], M_b[:, 2])], 1)
                props[chunk(o[2])].lathe([(s_ * 1.2, -.3), (s_ * .62, s_ * 1.1), (s_ * .40, s_ * .95), (0, s_ * .55)], o, 6, "stone", (.95, .93, .88), M_b)
        icicles([B_l[i, j] * .75 + G[i, j] * .25 + [sd * .30, -.1, 0] for i in range(9, len(zz))], 16, .9, 3416 + sd)
    busy.extend((cz_(z) + float(d["u"](z)), z, d["w"] + 3) for z in np.arange(d["z0"], d["z1"], 7))


def keel_ramp(d):
    """A hull that went down long before the storm, bottom up: planks over ribs, the after end stove in."""
    zz = np.arange(d["z0"], d["z1"] + .1, 2.8)
    q = np.linspace(-1, 1, 13)
    rows = []
    for z in zz:
        c, y = cz_(z) + float(d["u"](z)), float(d["y"](z))
        top = np.stack([c + q * d["w"], y + SR.deck_bank(d, q, z), np.full(13, z)], -1)
        side_ = []
        for sd in (-1, 1):
            e = top[0 if sd < 0 else -1]
            foot = float(rim(e[0] + sd * 2.6, z)) - .4
            side_.append([(e[0] + sd * 1.1, e[1] - .35 * max(e[1] - foot, 0) - .15, z), (e[0] + sd * 2.0, e[1] - .75 * max(e[1] - foot, 0) - .2, z), (e[0] + sd * 2.2, foot, z)])
        rows.append(np.concatenate([np.array(side_[0])[::-1], top, np.array(side_[1])]))
    rows = np.array(rows)
    r_ = np.random.default_rng(5)
    for i in range(len(zz) - 1):
        g = props[chunk(zz[i])]
        for j in range(18):
            f = [rows[i, j], rows[i + 1, j], rows[i + 1, j + 1], rows[i, j + 1]]
            on = 3 <= j < 15
            t = np.array((.66, .58, .50)) * r_.uniform(.82, 1.08)
            out_ = (0, 1, 0) if on else (np.sign(j - 9), .4, 0)
            if on:  # drifts lie on it with a wandering edge
                f_ = lambda u, v: np.array(f[0]) * (1 - u) * (1 - v) + np.array(f[1]) * u * (1 - v) + np.array(f[2]) * u * v + np.array(f[3]) * (1 - u) * v
                deep = lambda u, v: float(noise(zz[i] + u * 2.8, (j + v) * 1.55, 6.5, 41)) + .45 * float(noise(zz[i] + u * 2.8, (j + v) * 1.55, 2.6, 43)) - .16
                for uv_ in [((a / 2, b / 2), (a / 2 + .5, b / 2), (a / 2 + .5, b / 2 + .5), (a / 2, b / 2 + .5)) for a in (0, 1) for b in (0, 1)]:
                    k_ = [deep(*e) for e in uv_]
                    for lo_, hi_, strip_, rime_ in ((0, 9, "snow", 0), (-.045, 0, "planks", .80), (-.10, -.045, "planks", .50), (-.17, -.10, "planks", .24), (-9, -.17, "planks", 0)):  # it thins out into rime
                        cut_ = list(zip(uv_, k_))
                        for at_, sg in ((lo_, 1), (hi_, -1)):
                            new_ = []
                            for e in range(len(cut_)):
                                (a, p), (b, h) = cut_[e], cut_[(e + 1) % len(cut_)]
                                if (p - at_) * sg >= 0:
                                    new_.append((a, p))
                                if ((p - at_) * sg >= 0) != ((h - at_) * sg >= 0):
                                    w_ = (at_ - p) / (h - p)
                                    new_.append(((a[0] + (b[0] - a[0]) * w_, a[1] + (b[1] - a[1]) * w_), at_))
                            cut_ = new_
                        if len(cut_) > 2:
                            turn_to(g, [f_(*e) for e, _k in cut_], out_, strip_, (.98, .99, 1) if strip_ == "snow" else tuple(t * (1 - rime_) + np.array((1.25, 1.30, 1.36)) * rime_), f[1] - f[0])
            else:
                turn_to(g, f, out_, "planks", tuple(t), f[1] - f[0])
            turn_to(walls[chunk(zz[i])], f, (0, 1, 0) if on else (np.sign(j - 9), .4, 0), "stone")
    i = len(zz) - 1
    c = rows[i, 9]
    g = props[chunk(zz[i])]
    for j in range(18):  # the end: the skin's thickness, ribs, and the dark inside
        a, b = rows[i, j], rows[i, j + 1]
        turn_to(g, [a - [0, .28, 0], b - [0, .28, 0], b, a], (0, 0, 1), "planks", (.62, .50, .38))
    low_ = min(rows[i, 0, 1], rows[i, 18, 1])
    for j in range(18):
        a, b = rows[i, j] - [0, .28, 1.6], rows[i, j + 1] - [0, .28, 1.6]
        turn_to(g, [[a[0], low_, a[2]], [b[0], low_, b[2]], b, a], (0, 0, 1), "steel", (.012, .016, .018))
    for back in (0.0, 1.0):
        g.tube([rows[i, j] - [0, .50, .35 + back] for j in range(1, 18)], .17, 5, "beam", (.60, .46, .34))
    for x in np.linspace(-.8, .8, 6):
        k = 9 + x * 6
        a = np.array([np.interp(k, np.arange(19), rows[i, :, e]) for e in range(3)])
        g.beam(a - [0, .35, .9], a + [0, -.30, r_.uniform(.7, 2.0)], .32, .10, "planks", (.70, .56, .42), bevel=0)
    icicles([rows[i, j] - [0, .3, 0] for j in range(3, 16)], 30, 1.4, 12)
    busy.extend((cz_(z) + float(d["u"](z)), z, d["w"] + 3) for z in np.arange(d["z0"], d["z1"], 7))


shell_ramp(deck["shell"]), keel_ramp(deck["keel_up"])


def anchor_round(r):
    """The rail is the shank: the stock lies across its upper end, the arms and flukes in the snow at the lower."""
    p = np.asarray(r["points"], float)
    d = (p[-1] - p[-4]) * [1, 0, 1]
    d /= np.linalg.norm(d)
    s_ = np.array([d[2], 0, -d[0]])
    iron = (.22, .20, .19)
    at = lambda q, a, b, up: np.array([(q + s_ * a + d * b)[0], float(rim((q + s_ * a + d * b)[0], (q + s_ * a + d * b)[2])) + up, (q + s_ * a + d * b)[2]])
    e = p[-1] + d * 2.4
    g = props[chunk(e[2])]
    g.tube([p[-1] - [0, .35, 0], at(e, 0, 0, .25)], [.34, .46], 8, "steel", iron)
    for sd in (-1, 1):
        g.tube([at(e, 0, 0, .15), at(e, sd * 2.6, -.6, .3), at(e, sd * 5.0, -2.6, .55), at(e, sd * 6.4, -5.0, .95)], [.46, .42, .34, .20], 8, "steel", iron)
        a, b, c = at(e, sd * 6.9, -6.0, 1.05), at(e, sd * 3.9, -3.4, .55), at(e, sd * 7.0, -2.0, .60)
        for o in (0, 1):
            turn_to(g, [q + [0, .22 * o, 0] for q in (a, b, c)], (0, 1 if o else -1, 0), "steel", iron)
        for u_, v_ in ((a, b), (b, c), (c, a)):
            turn_to(g, [u_, v_, v_ + [0, .22, 0], u_ + [0, .22, 0]], np.cross(v_ - u_, [0, 1, 0]) * (1 if np.cross(v_ - u_, [0, 1, 0]) @ ((u_ + v_) / 2 - (a + b + c) / 3) > 0 else -1), "steel", iron)
    e = p[0] - d * 1.2
    props[chunk(e[2])].beam(at(e, -4.2, 0, -.10), at(e, 4.2, 0, -.10), .5, .5, "planks", (.50, .38, .28), bevel=.05)
    for a in (-2.6, 2.6):
        props[chunk(e[2])].beam(at(e, a - .15, 0, -.10), at(e, a + .15, 0, -.10), .60, .60, "steel", iron, bevel=0)


anchor_round(RAIL["shank"])
for z, u, s, k in ((3212, -9, 1.0, 1), (3150, 37, 1.3, 2), (3246, 12, 1.1, 3), (3288, 36, 1.5, 4), (3330, -11, 1.0, 5), (3376, 36, 1.2, 6), (3420, -38, 1.4, 7), (3480, 30, 1.2, 8), (3500, -24, 1.4, 9), (3560, -30, 1.6, 10), (3600, 34, 1.4, 11), (3650, -30, 1.2, 12), (3180, -39, 1.4, 13), (3238, -40, 1.0, 14)):
    if not clear_(z, u, 5.5 + s):
        say("no room for coral at", z, u)
        continue
    c, r_ = X3(z, u, -.2), np.random.default_rng(k)
    for e in range(int(9 + 5 * s)):  # coral, cased in ice
        a = r_.uniform(0, 6.28)
        o = np.array([math.cos(a), 0, math.sin(a)])
        L = s * r_.uniform(1.2, 3.4)
        q = c + o * r_.uniform(0, 1.1) * s
        t = np.linspace(0, 1, 4)[:, None]
        P = q + o * t ** 1.6 * L * r_.uniform(.2, .6) + np.array([0, 1, 0]) * t * L
        tint = ((.86, .34, .26), (.92, .56, .30), (.80, .36, .48))[(k + e % 2) % 3]
        props[chunk(z)].tube(P, [.17 * s, .13 * s, .10 * s, .05 * s], 5, "snow", tint)
        for f in range(2):
            props[chunk(z)].tube([P[1 + f], P[1 + f] + (o * r_.uniform(.2, .9) + [r_.uniform(-.6, .6), .9, r_.uniform(-.6, .6)]) * L * .28], [.10 * s, .035 * s], 4, "snow", tint)
    if k % 3 == 1:
        horn(c + [.8, 0, .5], (.2, 1, .1), 2.4 * s, .5 * s, (.1, 0, .2), .25, .35, uv0=(z, 0))
    busy.append((c[0], z, 3 * s))
for z, sd in ((3170, 1), (3270, 1), (3400, -1), (3560, 1), (3640, -1)):
    lamp(z, sd * 30, 9, 26, 40)

# ==== 3696 to 4240, the waterspout: the storm's last breath ================================================
SP = (3910.0, 0.0)


r2_ = np.random.default_rng(64)


def spout():
    """A hollow column of water, wound tight at its waist, 120 m high; four gates in its foot, the way goes through two of them."""
    c = X3(SP[0], SP[1], -1.0)
    a = np.linspace(0, 2 * np.pi, 57)
    y = np.concatenate([np.linspace(0, 16, 8), np.linspace(19, 60, 13), np.linspace(66, 122, 11)])
    rad = np.interp(y, (0, 5, 14, 28, 52, 80, 104, 122), (22.5, 19.6, 15.8, 11.2, 9.2, 12.6, 20.0, 34.0))
    rad = np.convolve(np.pad(rad, 1, "edge"), (.25, .5, .25), "valid")
    A, Y = np.meshgrid(a, y)
    tw = A - Y * .052  # the threads wind round it
    per = lambda n, k, sh=0: np.sin(tw * n + k + sh * np.sin(Y * .13 + k))
    rb = .5 * np.clip(per(7, 0, .5), 0, 1) ** 2 + .35 * np.clip(per(12, 2, .8), 0, 1) ** 2 + .18 * per(19, 1)
    lean = np.stack([2.6 * np.sin(Y * .036), Y * 0, 3.4 * np.sin(Y * .028 + 1) - 2.86], -1)
    for inner in (0, 1):
        r_ = rad[:, None] * (1 + .10 * rb * (1 if not inner else -.5)) - 2.0 * inner * np.clip(rad[:, None] / 14, .5, 1.1)
        P = c + np.stack([r_ * np.cos(A), Y, r_ * np.sin(A)], -1) + lean
        P[:2, :, 1] = np.minimum(P[:2, :, 1], rim(P[:2, :, 0], P[:2, :, 2]) - .8 + 3 * np.array([0, 1])[:, None])
        q = np.abs(np.sin(A[:-1, :-1] + np.pi / 56))  # 1 along +-z
        gate = np.where(q > .5, 13.5 + 2.5 * (q - .5), 0) * 1.0
        keep = ~((Y[:-1, :-1] < gate - .5) & (q > .74)) & (True if not inner else Y[:-1, :-1] < 56)
        th = np.clip(.62 - .004 * Y - .25 * rb, .08, 1) if not inner else np.clip(.30 + .2 * rb, 0, 1)
        fo = .22 + .45 * rb + .55 * smooth(84, 122, Y) + .4 * smooth(9, 0, Y)
        ax_ = c + lean
        ice(P, np.stack([A * 14, Y], -1), th, fo, .85 if not inner else .55, (lambda e: (e - ax_ - [0, 1, 0] * (e - ax_))) if not inner else (lambda e: -(e - ax_ - [0, 1, 0] * (e - ax_))), hard=True, big=not inner, keep=keep, closed=True)
        if not inner:
            top = P[-1]
    for k, (y0, y1, turns, far, wide) in enumerate(((10, 74, 1.7, 7.0, 7.5), (30, 106, 1.5, 9.0, 9.0), (4, 40, 1.2, 9.5, 5.0))):
        t = np.linspace(0, 1, 72)
        ang = k * 2.2 - t * turns * 2 * np.pi
        yy = y0 + (y1 - y0) * t
        env_ = np.sin(np.pi * np.clip(t, .015, .985)) ** .6
        rs = np.interp(yy, y, rad) + far * env_ + 1.0 * noise(t * 60, t * 0, 9, 85 + k) - 1.5
        v = np.linspace(-1, 1, 8)
        V_, T_ = np.meshgrid(v, t)
        torn_ = 1 + (.9 * ridge(T_ * 95 + k * 40, V_ * 0, 7, 95 + k) - .25) * np.clip(V_, 0, 1) ** 2 - .5 * ridge(T_ * 95, V_ * 0 + 9, 5, 97 + k) * np.clip(-V_, 0, 1) ** 2
        flare = rs[:, None] + 1.6 * (V_ + 1) * env_[:, None] + 1.0 * noise(T_ * 80, V_ * 3, 6, 88 + k) * env_[:, None]
        Q = c + np.stack([2.6 * np.sin(yy * .036), yy * 0, 3.4 * np.sin(yy * .028 + 1) - 2.86], -1)[:, None] + np.stack([flare * np.cos(ang)[:, None], yy[:, None] + V_ * torn_ * wide * .5 * env_[:, None] * (1 + .35 * noise(T_ * 80, V_ * 2, 5, 90 + k)), flare * np.sin(ang)[:, None]], -1)
        ice(Q, np.stack([T_ * 90, V_ * wide * .5], -1), .46 - .34 * np.abs(V_) ** 1.5, .06 + .74 * np.clip(V_, 0, 1) ** 3, .95, lambda e: (e - c) * [1, 0, 1], hard=False)
        for i in range(3, 70, 2):
            out_ = np.array([math.cos(ang[i]), 0, math.sin(ang[i])])
            horn(Q[i, 6] * .5 + Q[i, 7] * .5, out_ * .7 + [math.sin(ang[i]) * .6, .7, -math.cos(ang[i]) * .6], r2_.uniform(1.5, 5) * env_[i], .45 * env_[i], (0, -.3, 0), .1, .8, rows=3, sides=4, uv0=(i, k))
    r2 = np.random.default_rng(66)
    for k in range(44):  # it tears where it met the sky
        q = a[k % 56] + .02 * k
        o = np.array([math.cos(q), 0, math.sin(q)])
        p = c + lean[-1, 0] + o * 33.0 * r2.uniform(.90, 1.02) + [0, 121 + r2.uniform(-4, 1), 0]
        horn(p, o * r2.uniform(.6, 1.2) + [-.5 * math.sin(q), r2.uniform(.1, .8), .5 * math.cos(q)], r2.uniform(7, 20), r2.uniform(.8, 1.7), -o * .1 - [0, r2.uniform(.2, .8), 0], .1, .75, rows=5, sides=5, uv0=(k * 3, 0), big=k % 2 == 0)
    for k in range(30):  # strands that hang into the gates
        q = r2.choice([.5, 1.5]) * np.pi + r2.uniform(-.7, .7)
        o = np.array([math.cos(q), 0, math.sin(q)])
        horn(c + o * 15.6 + lean[7, 0] + [0, 15.6 + r2.uniform(-.4, 1.0), 0], (r2.uniform(-.2, .2), -1, r2.uniform(-.2, .2)), r2.uniform(.9, 3.0), r2.uniform(.12, .3), (0, 0, 0), rows=3, sides=4, uv0=(k, 0))
    for sd in (-1, 1):
        LAMPS.append([*(c + [sd * 3, 9, 0]).round(2).tolist(), 34, 40, 0])
    busy.extend((c[0], SP[0] + e, 20) for e in (-14, 0, 14))
    CAVES.append((SP[0] - 24, SP[0] + 24, lambda z: SP[1], 20))
    return c


SPOUT = spout()
for k in range(7):  # the sea was drawn in towards it from all round
    a0 = k * 2 * np.pi / 7 + .3
    a = np.linspace(0, 1.1, 40)
    rr = 24 + 62 * a / 1.1
    pts = np.stack([SPOUT[0] + rr * np.cos(a0 - a * 1.3), SPOUT[2] + rr * np.sin(a0 - a * 1.3)], 1)
    good = [abs(q[0] - cz_(q[1])) < 88 and clear_(q[1], q[0] - cz_(q[1]), 8.5) for q in pts]
    i = 0
    while i < 40:
        j = i
        while j < 40 and good[j]:
            j += 1
        if j - i > 6:
            crest(pts[i:j], 2.6, -1 if k % 2 else 1, 2300 + k * 9 + i, 2.0, foam=.1, fat=.8)
        i = j + 1
for k, (z, u) in enumerate(((3790, -8), (3822, 20), (3850, -20), (3990, 20), (4030, -12), (3880, 24), (3942, -23))):  # what it had picked up, dropped again
    if clear_(z, u, 6.0):
        if k % 2:
            a = X3(z, u, 0)
            props[chunk(z)].tube([a + [-3, .3, -1], a + [0, 1.4, 0], a + [3.4, 2.8, 1.5]], [.24, .22, .12], 7, "beam", (.80, .66, .50))
            busy.append((a[0], z, 4))
        else:
            driftwood(((z, u, 0),))

for k, (z, u, h, dx, dz) in enumerate(((4058, -40, 12, .22, .10), (4066, 41, 15, -.16, .18), (4092, 37, 10, -.30, -.08), (4104, -36, 14, .12, .22), (4126, 39, 13, -.20, .12), (4140, -39, 11, .30, -.05), (4168, 36, 16, -.12, .16), (4182, -37, 13, .18, .14), (4212, 40, 11, -.26, .06), (4222, -38, 15, .14, .10))):
    a = X3(z, u, 0)
    ax = np.array([dx, 1.0, dz]) / np.linalg.norm([dx, 1, dz])
    g = props[chunk(z)]
    g.tube([a - ax * 1.2, a + ax * h * .5, a + ax * h], [.34, .29, .20], 9, "beam", (.80, .66, .50)), walls[chunk(z)].tube([a - ax * 1.2, a + ax * min(h, 6)], .36, 5, "stone")
    g.lathe([(.44, -.12), (.46, 0), (.44, .12)], a + ax * h * .45, 9, "steel", DRK, frame(np.cross(ax, [0, 0, 1.0]), ax))
    sp_ = np.array([math.cos(k * .9), .25 * (-1) ** k, .55 * math.sin(k * 1.7)])
    sp_ /= np.linalg.norm(sp_)
    m, hw = a + ax * h * .74 + [0, 0, -.35], 2.6 + .5 * (k % 3)
    g.tube([m - sp_ * hw, m, m + sp_ * hw * .9], [.09, .15, .08], 6, "beam", (.74, .60, .45))
    sail(m - sp_ * hw * .9 - [0, .1, .05], m + sp_ * hw * .8 - [0, .1, .05], 2.2 + .7 * (k % 3), .9, (.2, 0, .8), z, .9)
    for sg in (-1, 1):
        b = a + [sg * 3.2, 0, 1.5]
        b[1] = float(rim(b[0], b[2])) - .1
        rope(a + ax * h * .92, b, .05, .05, 3, z + sg)
    busy.append((a[0], z, 4))

# ==== 4240 to 4930, the edge of the sea ====================================================================
def fall(z0, z1, side, top=92.0, foot=62.0, seed=0, cell=2.6):
    """The sea runs over: a slope of foam, a lip, then threads of ice down to the snow."""
    n, r_ = int((z1 - z0) / cell) + 1, None
    zc = np.linspace(z0, z1, n)
    fade = np.clip(np.minimum(zc - z0, z1 - zc) / 16, 0, 1) ** .6
    pro = np.array([(1.0, 1.04), (.72, .99), (.50, .92), (.34, .82), (.24, .64), (.18, .44), (.13, .24), (.08, .06), (.00, -.10)])
    x0 = np.array([cz_(z) for z in zc])
    lo_, hi_ = rim(x0 - side * foot, zc), rim(x0 - side * top, zc)
    Z, J = np.meshgrid(zc, np.arange(9), indexing="ij")
    rb = ridge(Z + noise(Z, J * 1.0, 9, seed), J * .15, 5.0, seed + 1) + .5 * ridge(Z, J * .1, 2.1, seed + 2)
    off = foot + (top - foot) * pro[:, 0][None] - (2.4 * rb + 2.4 * noise(Z, J * 0, 23, seed + 3)) * np.array([0, .3, .6, .9, 1, 1, 1, 1, 1])[None]
    y = lo_[:, None] + (hi_ - lo_ + 1.5)[:, None] * pro[:, 1][None] * (.35 + .65 * fade[:, None]) + fade[:, None] * (15 + 4 * noise(zc, zc * 0, 40, seed + 5))[:, None] * np.array([0, .55, .95, 1.0, .82, .56, .30, .08, 0])[None]
    P = np.stack([x0[:, None] - side * off, y, Z], -1)
    P[:, 0, 1] = rim(P[:, 0, 0], zc) - .8
    P[:, -1, 1] = rim(P[:, -1, 0], zc) - .8
    s_ = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=-1), 1)], 1)
    ice(P, np.stack([Z, -s_ + seed], -1), np.clip(.50 - .22 * rb, .1, 1), np.interp(J, (0, 3, 5, 8), (.9, .8, .42, .6)) + .25 * rb, .9, lambda e: np.zeros_like(e) + [side, .5, 0], hard=True)
    r_ = np.random.default_rng(seed)
    for z in np.arange(z0 + 6, z1 - 6, 3.4):
        i = int((z - z0) / (z1 - z0) * (n - 1))
        if fade[i] > .6:
            horn(P[i, 3] * .55 + P[i, 4] * .45 + [-side * 1.2, .8, r_.uniform(-1.2, 1.2)], (side * .42, -1, r_.uniform(-.12, .12)), r_.uniform(4, 13), r_.uniform(.45, 1.1), (-side * .18, 0, 0), .25, .5, rows=5, sides=6, uv0=(z, 0), big=True)  # rooted inside the lip
        o = P[i, -2]
        horn(o + [side * r_.uniform(.5, 3), 0, 0], (side * r_.uniform(.1, .7), 1, r_.uniform(-.4, .4)), r_.uniform(.8, 2.6), r_.uniform(.15, .35), (0, -.2, 0), .15, .8, rows=3, uv0=(z, 0))
    for z in np.arange(z0, z1, 8):
        busy.append((cz_(z) - side * (foot + 4), z, 8))


fall(4268, 4440, 1, seed=2400), fall(4566, 4744, 1, seed=2410), fall(4640, 4760, -1, seed=2420), fall(4262, 4346, -1, seed=2430)


def curtain(z0, z1):
    """The way behind the falling water: a roof of ice out of the hill, its edge drops to the snow in strands; between them the light comes in."""
    zc = np.linspace(z0, z1, int((z1 - z0) / 2.6) + 1)
    n = len(zc)
    uc = np.array([float(road["curtain"]["u"](z)) for z in zc])
    g0 = np.array([float(rim(cz_(z) + u, z)) for z, u in zip(zc, uc)])
    g0 = np.convolve(np.pad(g0, 4, "edge"), np.ones(9) / 9, "valid")
    ends = np.clip(np.minimum(zc - z0, z1 - zc) / 18, 0, 1) ** .5
    x0 = np.array([cz_(z) for z in zc]) + uc
    top = np.array([(62, None), (48, 19.5), (34, 18.2), (18, 17.6), (3, 17.0), (-8, 15.8), (-12.2, 14.0), (-13.4, 11.8)], object)
    und = np.array([(-13.0, 11.6), (-10.6, 12.6), (-6, 14.0), (2, 15.0), (12, 15.0), (22, 13.6), (31, 10.4), (38, 5.0), (42, -1.0)], float)
    Z, J = np.meshgrid(zc, np.arange(8), indexing="ij")
    rb = ridge(Z + noise(Z, J * 1.0, 8, 91), J * .2, 4.6, 92)
    ox = np.array([q[0] for q in top], float)
    P = np.zeros((n, 8, 3))
    for j in range(8):
        P[:, j, 0], P[:, j, 2] = x0 + ox[j] - (rb[:, j] * .9 if j > 4 else 0), zc
        P[:, j, 1] = rim(P[:, j, 0], zc) - .8 if top[j][1] is None else np.maximum(g0 + top[j][1] * (.86 + .14 * ends) + rb[:, j] * .5 + noise(zc, zc * 0 + j, 14, 93), rim(P[:, j, 0], zc) - (.8 if j < 2 else -9))
    s_ = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=-1), 1)], 1)
    ice(P, np.stack([Z, -s_], -1), np.interp(J, (0, 5, 7), (.6, .35, .12)), np.interp(J, (0, 4, 7), (.95, .75, .85)) + .2 * rb, 1.0, lambda e: np.zeros_like(e) + [-.5, 1.0, 0], hard=True)
    Z, J = np.meshgrid(zc, np.arange(9), indexing="ij")
    rb = ridge(Z + 2 * noise(Z, J * 1.0, 11, 95), J * .8, 5.5, 96)
    U = np.stack([x0[:, None] + und[:, 0][None] + .5 * rb, g0[:, None] + und[:, 1][None] * (.86 + .14 * ends[:, None]) - rb * 1.0 + .8 * noise(Z, J * 3.0, 13, 97), Z], -1)
    U[:, 0] = P[:, -1]
    U[:, -1, 1] = np.minimum(U[:, -1, 1], rim(U[:, -1, 0], zc) - .6)
    s_ = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(U, axis=1), axis=-1), 1)], 1)
    mid = np.stack([x0 + 6, g0 + 5, zc], -1)
    ice(U, np.stack([Z, s_], -1), np.interp(J, (0, 3, 8), (.12, .45, .85)) - .15 * rb, .20 + .3 * rb, .7, lambda e: mid[:, None] - e, hard=True)
    for row, sg in ((0, -1), (n - 1, 1)):  # both ends of the roof: how thick it is
        a = P[row]
        b = np.stack([np.interp(np.linspace(0, 1, 8), np.linspace(0, 1, 9), U[row, ::-1, k]) for k in range(3)], -1)
        ice(np.stack([a, a * .5 + b * .5 + [0, 0, sg * 1.2], b]), np.stack(np.broadcast_arrays(np.array([0, 2.0, 4.0])[:, None], np.linspace(0, 60, 8)[None]), -1), .4, .5, .9, lambda e, sg=sg: np.zeros_like(e) + [0, 0, sg * 1.0], hard=True)
    r_, z, k = np.random.default_rng(98), z0 + 3.0, 0
    while z < z1 - 4:  # the strands
        w = r_.uniform(1.4, 3.3)
        i = int((z - z0) / (z1 - z0) * (n - 1))
        t = np.linspace(0, 1, 8)
        head = P[i, -1] + [0, .8, 0]
        fx = cz_(z) + uc[i] - 13.0 - r_.uniform(0, 1.2)
        low_ = float(rim(fx, z)) - .8
        a = np.linspace(0, 2 * np.pi, 13)
        flute = 1 + .22 * np.cos(a * 5 + k) + .10 * np.cos(a * 3 + 2 * k)
        ww = w * (1 - .30 * np.sin(np.pi * t) + .55 * t ** 5)
        cx_ = head[0] + (fx - head[0]) * t ** .7
        cy_ = head[1] + (low_ - head[1]) * t
        S = np.stack([cx_[:, None] + ww[:, None] * .46 * np.cos(a) * flute, np.broadcast_to(cy_[:, None], (8, 13)), z + ww[:, None] * np.sin(a) * flute + .3 * np.sin(t * 5 + k)[:, None]], -1)
        cc = S.mean(1, keepdims=True)
        ice(S, np.stack(np.broadcast_arrays((a * w)[None], (t * 14)[:, None]), -1), np.clip(.30 + .2 * np.cos(a * 5 + k), .05, 1)[None], (.30 + .5 * t ** 4 + .3 * (1 - t) ** 3)[:, None], .95, lambda e, cc=cc: (e - cc) * [1, 0, 1], hard=True, closed=True)
        for _ in range(2):  # thinner ones beside it that never reached the ground
            horn(P[min(n - 1, max(0, i + r_.integers(-1, 2))), -1] + [0, .3, r_.uniform(-1, 1)], (0, -1, 0), r_.uniform(1.5, 6.5), r_.uniform(.2, .5), (0, 0, 0), .2, .4, rows=4, sides=5, uv0=(z, 0))
        z += w * 2 + r_.uniform(1.6, 5.2)
        k += 1
    for z in np.arange(z0 + 20, z1 - 10, 46):
        lamp(z, float(road["curtain"]["u"](z)) + 12, 7, 26, 34)
    CAVES.append((z0, z1, lambda z: float(road["curtain"]["u"](z)) + 14, 30))
    busy.extend((cz_(z) + float(road["curtain"]["u"](z)) + e, z, 9) for z in np.arange(z0, z1, 8) for e in (-13, 4, 18))


curtain(4350, 4606)
for k, (z, u, r, h) in enumerate(((4300, -55, 4.5, 8), (4352, -56, 5.5, 11), (4410, -55, 4.0, 7), (4592, -54, 4.5, 9), (4640, -55, 6.0, 12), (4700, -54, 4.5, 8), (4668, 54, 4.5, 9), (4724, 55, 5.0, 10), (4310, 55, 4.0, 8))):
    if clear_(z, u, r + 5):
        crown(z, u, r, h, 22, 2500 + k)
for id_, sd in (("topmast", 1), ("yard", -1)):
    p, s_ = spar(RAIL[id_], .38 if id_ == "topmast" else .30, .24, seed=5 + sd)
    for t in (.35, .8):  # its ropes, frozen into the slope
        j = int(t * (len(p) - 1))
        for sg in (-1, 1):
            b = p[j] + s_ * sg * 5.4 + [0, 0, 4]
            b[1] = float(rim(b[0], b[2])) - .1
            rope(p[j] - [0, .5, 0], b, .05, .05, 3, int(p[j][2]) + sg)
for z, u in ((4476, 9), (4488, -9), (4606, 12), (4356, -8), (4700, -12), (4712, 9)):
    if clear_(z, u, 5.5):
        a = X3(z, u, .9)
        b = a + [3.6, 1.4, 1.2]
        props[chunk(z)].tube([a - [.8, .5, .3], (a + b) / 2, b], [.17, .16, .10], 6, "beam", (.80, .66, .50))
        sail(a, b, 1.9, .7, (.2, 0, .8), int(z), .8)
        busy.append((a[0], z, 4))
driftwood(((4270, 24, 1), (4470, -8, 0), (4634, 14, 1), (4720, 4, 0), (4806, 22, 1), (4850, -20, 0)))
boat_at(X3(4798, -30, .4), 28, -10, -14, REDB, False)  # the red one, empty, gone over the edge with everything else

# ==== the harbour: the yellow boat has come home ============================================================
boat_at(X3(F_ + 51, -33.5, .35), 4, 0, 3, YELLOW)
(OUT / "spout.json").write_text(json.dumps(dict(at=np.round(SPOUT, 2).tolist(), eye=np.round(EYE, 2).tolist())))
say("long: crests and all, waves", len(CURLS), "ice faces", sum(len(p[1]) for s in ICE.values() for p in s) * 2)


# ==== what the ship lost on her way down ===================================================================
def room_at(z0, z1, us, room):
    """The first free place among some: nobody's line, no ramp, no rail, nothing standing there."""
    rail_ = np.concatenate([np.asarray(r["points"], float)[:, [0, 2]] for r in RAIL.values()])
    for u in us:
        for z in np.arange(z0, z1, 4.0):
            x = cz_(z) + u
            if clear_(z, u, room) and np.hypot(rail_[:, 0] - x, rail_[:, 1] - z).min() > room + 1 and all(math.hypot(x - b[0], z - b[1]) > room * .6 + b[2] for b in busy):
                return z, u
    say("no room between", z0, z1)


def mast_top(z, u, yaw, lean, h=13.0, seed=0):
    """The top of a mast looks out of the snow: crow's nest, yard, a torn sail, shrouds."""
    p, R, g = X3(z, u, -1.5), turned(yaw, lean, lean * .35), props[chunk(z)]
    e = lambda x, y, d: p + R @ np.array([x, y, d], float)
    ys = np.linspace(0, h + 1.5, 8)
    g.tube([e(0, y, 0) for y in ys], np.linspace(.40, .17, 8), 9, "beam", (.86, .70, .52), cap=True, seed=seed)
    for y in (3.2, 6.0, 8.6, 11.2):
        g.tube([e(0, y - .13, 0), e(0, y + .13, 0)], [.42 - .015 * y] * 2, 9, "steel", (.34, .30, .28))
    n0 = h * .66  # the nest: a floor, staves, two hoops
    g.lathe([(.25, n0 - .55), (1.05, n0 - .06), (1.12, n0), (0, n0 + .04)], p, 12, "planks", (.70, .54, .40), R)
    for k in range(12):
        a = k * np.pi / 6
        g.beam(e(math.cos(a) * 1.04, n0, math.sin(a) * 1.04), e(math.cos(a) * 1.20, n0 + 1.15, math.sin(a) * 1.20), .34, .06, "planks", tuple(np.array((.74, .56, .42)) * (.85 + .3 * ((k * 5) % 7) / 7)), up=R @ np.array([math.cos(a), 0, math.sin(a)]), bevel=0)
    for y, r in ((.35, 1.15), (.95, 1.24)):
        g.tube([e(math.cos(k * np.pi / 6) * r, n0 + y, math.sin(k * np.pi / 6) * r) for k in range(13)], .045, 4, "steel", (.40, .34, .30), cap=False)
    a, b = e(-4.6, h * .46, .45), e(4.2, h * .50, .45)
    g.tube([a, (a + b) / 2, b], [.13, .20, .12], 7, "beam", (.80, .64, .48), cap=True)
    sail(a, b, 4.4, 1.3, tuple(R @ np.array([.1, 0, 1.0])), seed, 1.0)
    for sx in (-1, 1):  # shrouds, frozen in
        foot = []
        for dz in (-1.6, 0, 1.6):
            f = e(sx * 3.4, 0, dz)
            f[1] = float(rim(f[0], f[2])) - .2
            foot.append(f)
            rope(f, e(0, n0 - .5, 0), 0, .05, 2, seed + int(dz * 5))
        for w in (.16, .30, .44, .58, .72):
            t_ = e(0, n0 - .5, 0)
            g.tube([f * (1 - w) + t_ * w for f in foot], .03, 4, "beam", (.55, .48, .40), cap=False)
    lantern(e(1.45, n0 + .5, 0), 1.1, strength=16, reach=26)
    icicles([e(-3.8, h * .46, .45), e(3.6, h * .49, .45)], 14, 1.1, seed)
    walls[chunk(z)].box(e(0, h * .3, 0), (1.0, h * .7, 1.0), "stone", (1, 1, 1), R, 0)
    crown(z, u, 2.6, 2.4, 12, seed)
    busy.append((p[0], z, 6))


def floats(z0, u0, turn, seed=0):
    """A long net that the whirl drew in: a rope in a spiral, glass floats on it, the net in rags between them."""
    r_ = np.random.default_rng(seed)
    a = np.linspace(0, turn, 60)
    pts = []
    for e in a:
        r = 15.5 * math.exp(-e * .22)
        z, u = z0 + r * 1.2 * math.sin(e), u0 + r * math.cos(e)
        pts.append((z, u, clear_(z, u, 4.0)))
    run = []
    for z, u, ok in pts + [(0, 0, False)]:
        if ok:
            run.append(X3(z, u, .28))
            continue
        if len(run) > 5:
            q = np.array(run)
            for i in sorted({chunk(e[2]) for e in q}):
                k = [j for j in range(len(q)) if chunk(q[j][2]) == i]
                if len(k) > 1 or k[0] + 1 < len(q):
                    props[i].tube(q[k[0]:min(k[-1] + 2, len(q))], .075, 5, "beam", (.72, .62, .48), cap=True)
            for j in range(1, len(q) - 1, 3):
                s = r_.uniform(.42, .72)
                g, t_ = props[chunk(q[j][2])], ((.16, .62, .56), (.86, .52, .16), (.20, .42, .70), (.74, .16, .18))[int(r_.integers(4))]
                M_ = turned(r_.uniform(0, 360), r_.uniform(-25, 25), r_.uniform(-25, 25))
                c = q[j] + [0, s * .72, 0]
                g.lathe([(0, -s), (s * .55, -s * .83), (s * .92, -s * .38), (s, 0), (s * .92, s * .38), (s * .55, s * .83), (0, s)], c, 12, "steel", t_, M_)
                for w in (0, np.pi / 2):  # the cords it hangs in
                    g.tube([c + M_ @ np.array([math.sin(v) * math.cos(w), math.cos(v), math.sin(v) * math.sin(w)]) * s * 1.03 for v in np.linspace(0, 2 * np.pi, 13)], .028, 4, "beam", (.80, .72, .58), cap=False)
                if s > .55:
                    walls[chunk(c[2])].box(c, (s * 1.3,) * 3, "stone", (1, 1, 1), M_, 0)
            for j in range(0, len(q) - 5, 5):  # rags of net from the rope into the snow
                o = q[j + 2] - q[j]
                s_ = np.array([o[2], 0, -o[0]]) / max(np.linalg.norm(o), .1)
                feet = [q[j + e] + s_ * r_.uniform(1.2, 2.4) for e in range(5)]
                for f in feet:
                    f[1] = float(rim(f[0], f[2])) + .03
                g = props[chunk(q[j][2])]
                for e in range(5):
                    g.tube([q[j + e], feet[e]], .022, 3, "beam", (.66, .58, .46), cap=False)
                for w in (.35, .7, 1.0):
                    g.tube([q[j + e] * (1 - w) + feet[e] * w for e in range(5)], .022, 3, "beam", (.66, .58, .46), cap=False)
            busy.extend((e[0], e[2], 2) for e in q[::4])
        run = []


def rudder(z, u, yaw, seed=0):
    """The ship's great rudder, upright in the ice where it fell, and her wheel leaning on it."""
    p, R, g = X3(z, u, -1.2), turned(yaw, 9, -13), props[chunk(z)]
    r_ = np.random.default_rng(seed)
    e = lambda x, y, d: p + R @ np.array([x, y, d], float)
    top_ = lambda x: float(np.interp(x, (-.2, .45, .85, 1.25, 1.8, 2.5, 3.1, 3.5), (10.4, 10.3, 9.1, 7.9, 7.1, 6.5, 5.5, 4.2)))  # its shoulder is sawn round
    cut_ = (-.2, .40, .95, 1.5, 2.05, 2.6, 3.1, 3.5)
    for k in range(7):  # blade: seven planks, thinner towards its after edge
        a, b, w, w2 = cut_[k] + .015, cut_[k + 1] - .015, .24 - .022 * k, .24 - .022 * (k + 1)
        tint = tuple(np.array((.66, .48, .36)) * r_.uniform(.85, 1.1))
        for s0_ in (-1, 1):
            turn_to(g, [e(a, 0, s0_ * w), e(b, 0, s0_ * w2), e(b, top_(b), s0_ * w2), e(a, top_(a), s0_ * w)], R @ np.array([0, 0, s0_]), "planks", tint, R[:, 1])
        turn_to(g, [e(a, top_(a), -w), e(b, top_(b), -w2), e(b, top_(b), w2), e(a, top_(a), w)], R @ np.array([.3, 1, 0]), "snow", (.95, .97, 1), R[:, 0])
        for x_, s0_, hw in ((a, -1, w), (b, 1, w2)):
            if (k == 0 and s0_ < 0) or (k == 6 and s0_ > 0):
                turn_to(g, [e(x_, 0, -hw), e(x_, 0, hw), e(x_, top_(x_), hw), e(x_, top_(x_), -hw)], R @ np.array([s0_, 0, 0]), "planks", tint, R[:, 1])
    for y in (2.2, 4.4, 6.3):  # iron straps with their hooks
        w = 3.6 if y < 5 else 2.9
        g.box(e(w / 2 - .35, y, 0), (w, .30, .56), "steel", (.36, .32, .30), R, .03)
        g.tube([e(-.62, y - .35, 0), e(-.62, y + .35, 0)], .17, 8, "steel", (.42, .37, .34))
        for x in np.arange(.2, w - .5, .7):
            g.lathe([(.09, .26), (.07, .33), (0, .35)], e(x, y, 0), 6, "steel", (.50, .44, .40), R @ np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float))
    g.beam(e(.14, 9.35, -.62), e(.22, 9.75, 3.3), .34, .30, "beam", (.72, .54, .40))  # the tiller goes right through her head, held by an iron yoke
    g.box(e(.16, 9.42, 0), (.86, .62, .62), "steel", (.36, .32, .30), R, .04)
    c = X3(z - 1.5, u, 0) + R @ np.array([-2.6, 0, .9]) * [1, 0, 1]
    c[1] = float(rim(c[0], c[2])) + 1.15
    W = turned(yaw + 25, -16, 8)
    d = lambda a, r, f=0.0: c + W @ np.array([math.cos(a) * r, math.sin(a) * r, f])
    ring = np.linspace(0, 2 * np.pi, 21)
    g.tube([d(a, 1.25) for a in ring], .11, 7, "beam", (.78, .54, .36), cap=False)
    g.tube([d(a, 1.25, .11) for a in ring], .035, 4, "steel", (.86, .64, .26), cap=False), g.tube([d(a, .62) for a in ring], .05, 5, "beam", (.70, .48, .32), cap=False)
    for k in range(8):
        a = k * np.pi / 4 + .2
        g.tube([d(a, .2), d(a, .7), d(a, 1.2), d(a, 1.42), d(a, 1.60), d(a, 1.74)], [.06, .085, .06, .05, .085, .04], 6, "beam", (.82, .60, .42))
    g.tube([d(0, 0, -.16), d(0, 0, .16)], .24, 10, "steel", (.86, .64, .26))
    icicles([e(.2, 6.0, .3), e(2.6, 6.0, .3)], 7, .9, seed), icicles([e(.2, 4.1, .3), e(3.1, 4.1, .3)], 8, .8, seed + 1)
    walls[chunk(z)].box(e(1.6, 3.4, 0), (3.6, 7.0, .8), "stone", (1, 1, 1), R, 0), walls[chunk(c[2])].box(c, (2.6, 2.6, .5), "stone", (1, 1, 1), W, 0)
    crown(z, u, 4.2, 3.0, 16, seed)
    busy.append((p[0], z, 6))


s_ = room_at(1716, 1764, (-20, 22, -23, 25, -26, 28), 7)
if s_:
    mast_top(*s_, 24, 17, seed=1700)
    say("mast top", s_)
s_ = room_at(2572, 2612, (22, 25, -14, -18, 19, 28), 8)
if s_:
    floats(*s_, 9.5, 2580)
    say("floats", s_)
s_ = room_at(4694, 4738, (14, 11, 17, 42, 46, 8), 7)
if s_:
    rudder(*s_, 32, 4700)
    say("rudder", s_)
