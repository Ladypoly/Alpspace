"""Dragon's Rest, from the bowed wood down to the village: what the people there did when a young dragon came out of the trees. Run by dragon_long.py inside its names.
It ate their fish; the children built one of snow; everybody flew kites to show it how; they stretched a quilt to catch it, and it never needed that."""
r_f = np.random.default_rng(91)
FISH = [(.62, .60, .68), (.52, .47, .52), (.70, .58, .46)]
STRAW = [(.86, .62, .27), (.74, .50, .20), (.93, .72, .36)]


def free(z, u, room=9.0, high=False):
    """May something solid stand here: not on a line, and not where a jump comes down."""
    if near_way(z, u, room) or 4100 < z < 4160 and abs(u) < 43:
        return False
    return high or not near_lip(z) or abs(u) > 60


# ---- the fish racks: full, bitten, bare, knocked over --------------------------------------------------------
def fish(g, p, L, yaw, how, seed):
    """A dried cod on its string, head down. how: 1 whole, .5 only the half with the tail is left, 0 only bones."""
    c, s = math.cos(yaw), math.sin(yaw)
    e, n = np.array([c, 0, s]), np.array([-s, 0, c])
    tint = FISH[seed % 3]
    g.tube([p + [0, .16, 0], p], .012, 3, "beam", TAR, cap=False)
    prof = [(0, .03, .03), (.10, .05, .035), (.34, .125, .06), (.62, .16, .075), (.84, .11, .06), (1.0, .02, .02)]
    if how == 0:
        g.tube([p, p - [0, L * .8, 0]], .022, 3, "snow", (.95, .90, .78), cap=False)
        for k in range(4):
            q = p - [0, L * (.22 + .15 * k), 0]
            g.tube([q - e * .11 - [0, .05, 0], q + e * .11 - [0, .05, 0]], .012, 3, "snow", (.95, .90, .78), cap=False)
        g.box(p - [0, L * .86, 0], (.15, .20, .09), "snow", tint, rot_y(-math.degrees(yaw)), .03)
    else:
        prof = [q for q in prof if q[0] <= (.4 if how < 1 else 1)]
        for (t0, a0, b0), (t1, a1, b1) in zip(prof[:-1], prof[1:]):
            R0 = [p - [0, L * t0, 0] + e * a0 * x * L + n * b0 * y * L for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))]
            R1 = [p - [0, L * t1, 0] + e * a1 * x * L + n * b1 * y * L for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))]
            for k in range(4):
                j = (k + 1) % 4
                m = (R0[k] + R0[j] + R1[k] + R1[j]) / 4 - (p - [0, L * (t0 + t1) / 2, 0])
                turn_to(g, [R0[k], R0[j], R1[j], R1[k]], m, "snow", tint, (0, 1.0, 0), (.13 * seed % 1, .1 * k))
    for sg in (-1, 1):  # the tail it hangs by
        turn_to(g, [p + n * .008 * sg, p + e * .13 * L + [0, .10, 0] + n * .008 * sg, p - e * .13 * L + [0, .10, 0] + n * .008 * sg], n * sg, "snow", tint, e)


def rack(z, u, yaw, how, fall, seed):
    """Two trestles and their poles, nine metres long. how(k): what hangs at place k, None for nothing. fall: degrees it was pushed over."""
    q, g = np.random.default_rng(seed), props[chunk(z)]
    base, R = X3(z, u, 0), turned(yaw, 0, fall)
    hang, H, LEN = fall == 0, 4.3, 9.0
    F = rot_y(yaw)
    lift = 0 if hang else .35
    P = lambda a, y, c: base + R @ np.array([a, y + lift, c], float)
    def leg(a, c):  # a standing leg goes into the snow where the snow is
        t = P(a * .08, H - .15, c)
        b_ = base + F @ np.array([a * 1.55, 0, c * 1.02])
        if hang:
            b_[1] = gy(b_[0], b_[2]) - .5
            return b_, t + (t - b_) * .09
        return P(a * 1.55, 0, c), P(a * -.22, H + .3, c)
    for c in (-LEN / 2 + .5, 0, LEN / 2 - .5):
        for a in (-1, 1):
            b_, t = leg(a, c)
            g.tube([b_, b_ * .5 + t * .5 + q.uniform(-.04, .04, 3), t], [.115, .10, .075], 6, "beam", STAIN[int(c) % 3], wobble=.1, seed=seed)
    rows = ((0, H - .05), (-.62, H * .66), (.62, H * .66))
    for a, y in rows:
        A, B2 = P(a, y, -LEN / 2 - .2), P(a, y, LEN / 2 + .2)
        g.tube([A, A * .5 + B2 * .5 - [0, .07, 0], B2], [.075, .07, .06], 6, "beam", STAIN[1], wobble=.1, seed=seed + 1)
        if hang:
            g.tube([A + (B2 - A) * .04 + [0, .07, 0], A * .5 + B2 * .5 + [0, .02, 0], B2 - (B2 - A) * .04 + [0, .07, 0]], .075, 5, "snow")
    if hang:
        k = 0
        for a, y in rows:
            for c in np.arange(-LEN / 2 + .7, LEN / 2 - .5, .62):
                h = how(k, q)
                k += 1
                if h is not None:
                    fish(g, P(a, y - .22, c + q.uniform(-.08, .08)), q.uniform(1.0, 1.35), math.radians(yaw) + q.uniform(-.5, .5), h, k)
        walls[chunk(z)].box(P(0, H * .5, 0), (2.0, H, LEN), "stone", (1, 1, 1), F, 0)
    else:
        for k in range(7):  # what it dropped
            a, c = q.uniform(-3, 3), q.uniform(-4.5, 4.5)
            m = base + F @ np.array([a, 0, c])
            m[1] = gy(m[0], m[2]) + .05
            d = np.array([math.cos(k * 2.1), 0, math.sin(k * 2.1)])
            g.tube([m - d * .55, m + d * .4], .03, 3, "snow", (.95, .90, .78), cap=False)
            for t in (-.3, -.1, .1):
                w = np.array([-d[2], 0, d[0]]) * .16
                g.tube([m + d * t - w, m + d * t + w], .016, 3, "snow", (.95, .90, .78), cap=False)
        mound(g, base[0], base[2], 2.6, .55, seed, long=(1, 1.7), turn=yaw)
        walls[chunk(z)].box(base + [0, .5, 0], (3.4, 1.6, LEN), "stone", (1, 1, 1), F, 0)
    busy.append((base[0], base[2], 5))


whole = lambda k, q: 1
bitten = lambda k, q: None if q.random() < .38 else (.5 if q.random() < .75 else 1)
bare = lambda k, q: 0 if q.random() < .22 else None
done_f = {}
for z, u, yaw, how, fall in ((4036, 44, 4, whole, 0), (4048, 45, -3, whole, 0), (4058, -40, 6, whole, 0), (4071, -42, 2, whole, 0), (4076, 41, 5, bitten, 0), (4089, 43, -4, bitten, 0), (4094, -41, -7, bitten, 0),
                             (4112, 49, 9, bare, 0), (4116, -49, -5, bare, 0), (4130, 51, 32, None, 76), (4134, -50, -24, None, -80)):
    if free(z, u, 10):
        rack(z, u, yaw, how, fall, int(z))
        done_f["racks"] = done_f.get("racks", 0) + 1


# ---- the snow dragon the children built -------------------------------------------------------------------------
def snowy_(g, P, r, sides=14, seed=0, lump=.10, flat=.86, tint=(1, 1, 1)):
    """Packed snow along a line: round, patted by hand, no two sides alike."""
    P, q = np.asarray(P, float), np.random.default_rng(seed)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    a, ring = unit3(np.cross(T[0], (0, 1.0, 0.01))), []
    f, ph = q.uniform(1.5, 3.5, 3), q.uniform(0, 6, 3)
    for i in range(len(P)):
        a = unit3(a - T[i] * (a @ T[i]))
        e = np.cross(a, T[i])
        k = np.arange(sides) * 2 * math.pi / sides
        w = 1 + lump * (np.sin(2 * k + f[0] * i * .7 + ph[0]) * .5 + np.sin(3 * k - f[1] * i * .6 + ph[1]) * .5 + q.uniform(-.35, .35, sides))
        ring.append(P[i] + (np.outer(np.cos(k), a) + np.outer(np.sin(k) * flat, e)) * (r[i] * w)[:, None])
    for i in range(len(P) - 1):
        for k in range(sides):
            j = (k + 1) % sides
            quad = [ring[i][k], ring[i][j], ring[i + 1][j], ring[i + 1][k]]
            turn_to(g, quad, np.mean(quad, 0) - (P[i] + P[i + 1]) / 2, "snow", tint, T[i], (.21 * i, .13 * k))
    for i, s in ((0, -1), (-1, 1)):
        for k in range(1, sides - 1):
            turn_to(g, [ring[i][0], ring[i][k], ring[i][k + 1]], T[i] * s, "snow", tint)
    return ring


def spread(keys, n):
    keys = np.asarray(keys, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(keys[:, :3], axis=0), axis=1))])
    t = np.linspace(0, s[-1], n)
    return np.stack([vc.pchip(s, keys[:, k])(t) for k in range(keys.shape[1])], 1)


def snow_dragon(z, u, yaw, k, seed, big=True):
    """Lying on its belly, neck up, laughing. Boards for its comb, fir poles for wings, two buckets for a nose."""
    base, F, g = X3(z, u, 0), rot_y(yaw), props[chunk(z)]
    def W(a, y, c):  # a sideways, c forward, y above the snow that is there
        p = base + F @ np.array([a, 0, c]) * k
        return np.array([p[0], gy(p[0], p[2]) + y * k, p[2]])
    keys = [(3.4, .2, -8.6, .25), (4.2, .4, -6.8, .55), (2.6, .7, -4.8, .95), (.3, 1.0, -3.0, 1.45), (-.5, 1.25, -.8, 1.95), (0, 1.4, 1.2, 1.85), (.3, 2.5, 2.9, 1.25), (.2, 4.1, 3.5, .98), (0, 5.6, 3.3, .88), (-.1, 6.6, 3.9, .95)]
    c = spread([[*W(*q[:3]), q[3] * k] for q in keys], 30 if big else 14)
    snowy_(g, c[:, :3], c[:, 3], 14 if big else 9, seed)
    top = c[-1, :3]
    H = lambda a, y, d: top + F @ np.array([a, y, d]) * k
    h = spread([[*H(0, .15, -.9), .75 * k], [*H(0, .35, .1), 1.22 * k], [*H(0, .15, 1.2), .98 * k], [*H(0, -.05, 2.4), .80 * k], [*H(0, -.05, 3.2), .58 * k]], 9 if big else 6)
    snowy_(g, h[:, :3], h[:, 3], 12 if big else 8, seed + 1, .06, .72)
    j_ = spread([[*H(0, -.75, .3), .62 * k], [*H(0, -1.15, 1.4), .66 * k], [*H(0, -1.25, 2.6), .42 * k]], 6 if big else 4)
    snowy_(g, j_[:, :3], j_[:, 3], 10 if big else 7, seed + 2, .06, .55)
    for s in (-1, 1):
        g.lathe([(0, 0), (.17 * k, 0), (.17 * k, .03), (.13 * k, .04)], H(s * .62, .62, 1.05), 8, "steel", (.10, .09, .10), F @ np.array([[0, s * 1.0, 0], [0, 0, 1.0], [s * 1.0, 0, 0]]).T)  # coals
        g.tube([H(s * .5, .9, -.3), H(s * .95, 1.8, -1.0), H(s * 1.25, 2.1, -2.0)], [.10 * k, .08 * k, .04 * k], 6, "beam", STAIN[0], wobble=.2, seed=seed + s)  # horns: roots
        g.tube([H(s * .95, 1.75, -.95), H(s * 1.5, 2.3, -.9)], [.05 * k, .02 * k], 5, "beam", STAIN[0])
        for t in range(3 if big else 2):  # teeth
            g.tube([H(s * (.52 - .08 * t), -.50, 1.35 + .62 * t), H(s * (.52 - .08 * t), -.98, 1.42 + .62 * t)], [.085 * k, .012 * k], 5, "snow", (.80, .95, 1.0), cap=False)
        for x in (.4, .9) if not big else ():  # small ones: two sticks each side
            g.tube([W(s * 1.2, 1.6, -.4 - x), W(s * 2.8, 2.9 - x, -1.4 - x)], [.06, .02], 5, "beam", TAR)
        if big:
            R_ = F @ np.array([[1, 0, 0], [0, math.cos(1.25), math.sin(1.25)], [0, -math.sin(1.25), math.cos(1.25)]])
            g.lathe([(.16, 0), (.24, .42), (.27, .44), (.24, .46), (.13, .10)], H(s * .30, .20, 3.22), 10, "planks", (.9, .62, .46), R_)  # buckets
            root, wrist = W(s * 1.5, 2.6, .1), W(s * 3.6, 5.6, -.7)
            tips = [W(s * 7.6, 5.9, -2.0), W(s * 7.2, 3.9, -3.6), W(s * 5.8, 2.2, -4.7), W(s * 3.4, 1.3, -4.6)]
            g.tube([root, wrist], [.17, .13], 7, "beam", STAIN[1], wobble=.1)
            for t in tips:
                g.tube([wrist, t + (t - wrist) * .04], [.10, .04], 6, "beam", STAIN[1], wobble=.1)
            for i, (a, b_) in enumerate(zip(tips[:-1], tips[1:])):  # blankets for the skin of the wings, hung a little loose
                m = (a + b_) / 2 * .86 + wrist * .14 - [0, .35, 0]
                out = np.cross(a - wrist, b_ - wrist)
                for sg in (-1, 1):
                    o = unit3(out) * .03 * sg
                    for tri in ([wrist + o, a + o, m + o], [wrist + o, m + o, b_ + o]):
                        turn_to(g, tri, o, "snow", ((.80, .22, .16), (.26, .48, .58), (.86, .62, .26))[i], a - b_)
    for i in np.linspace(.16, .88, 13 if big else 6):  # its comb: boards, and somebody's shovel
        q = c[int(i * (len(c) - 1))]
        d = c[min(int(i * (len(c) - 1)) + 1, len(c) - 1), :3] - q[:3]
        up = unit3(np.array([0, 1.0, 0]) - unit3(d) * unit3(d)[1])
        up = up if i < .72 else unit3(up - F @ np.array([0, 0, .6]))
        a = q[:3] + up * q[3] * .70
        g.beam(a, a + up * (q[3] * .55 + .55 * k) + unit3(d) * -.12 * k, .34 * k, .07 * k, "planks", STAIN[int(i * 97) % 3], up=d)
    neck = c[int(.80 * (len(c) - 1))]
    if big:  # a scarf, twice round
        for y in (0, .28):
            a = np.linspace(0, 2 * np.pi, 13)
            g.tube([neck[:3] + [math.cos(t) * neck[3] * 1.10, y + .10 * math.sin(2 * t), math.sin(t) * neck[3] * 1.10] for t in a], .20, 6, "snow", (.74, .13, .10), cap=False)
        p = neck[:3] + F @ np.array([.95, -.1, .7])
        for sg in (-1, 1):
            o = F @ np.array([sg * .03, 0, 0])
            for t in range(4):
                e = lambda v, w: p + F @ np.array([.25 * v * .5 + .1 * math.sin(v * 2), -.62 * v, .10 * v + w]) + o
                turn_to(g, [e(t + 1, -.26), e(t + 1, .26), e(t, .26), e(t, -.26)], o, "snow", (.74, .13, .10) if t % 2 else (.93, .80, .56))
        for i in range(2, len(c) - 5, 4):
            walls[chunk(c[i][2])].tube([c[i][:3] - [0, c[i][3], 0], c[i][:3] + [0, c[i][3], 0]], float(c[i][3]), 7, "stone")
    busy.append((base[0], base[2], 10 * k))


def sled(z, u, yaw, lean, tint):
    """A child's sledge, stuck in the snow on its tail."""
    p, g = X3(z, u, -.25), props[chunk(z)]
    R = rot_y(yaw) @ np.array([[1, 0, 0], [0, math.cos(lean), -math.sin(lean)], [0, math.sin(lean), math.cos(lean)]])
    P = lambda a, y, c: p + R @ np.array([a, c, y], float)
    for s in (-1, 1):
        g.tube([P(s * .30, 0, 0), P(s * .30, 0, 1.25), P(s * .30, .10, 1.55), P(s * .29, .30, 1.68)], .035, 5, "beam", tint)
        for c in (.35, 1.1):
            g.beam(P(s * .30, 0, c), P(s * .26, .26, c), .05, .05, "beam", tint, bevel=0)
    for a in (-.22, 0, .22):
        g.beam(P(a, .29, .15), P(a, .29, 1.40), .15, .03, "planks", tint, up=R[:, 2], bevel=0)
    g.tube([P(-.29, .30, 1.68), P(0, .5, 1.45), P(.29, .30, 1.68)], .018, 4, "beam", (.7, .12, .10))
    mound(g, p[0], p[2], .7, .22, int(z * 7 + u))


if free(4222, 45, 14):
    snow_dragon(4222, 46, 214, 1.15, 5)
    done_f["snow dragon"] = 1
for z, u, yaw, k in ((4206, 38, 240, .30), (4243, 41, 185, .38), (4249, 47, 160, .24)):
    if free(z, u, 7):
        snow_dragon(z, u, yaw, k, int(z), False)
for k, (z, u) in enumerate(((4186, 40), (4188.5, 41.2), (4190, 43.4), (4194, 40.6), (4199, 47), (4252, 38.5), (4255, 40))):
    if free(z, u, 7):
        sled(z, u, 20 + 47 * k % 90, .25 + .07 * (k % 3), ((.95, .30, .22), (.40, .62, .80), (1.0, .78, .40))[k % 3])
for k in range(16):  # the balls they rolled and did not need
    z, u = 4222 + r_f.uniform(-19, 22), 45 + r_f.uniform(-9, 9)
    p = X3(z, u, .12)
    if free(z, u, 7) and all((p[0] - a) ** 2 + (z - b_) ** 2 > 9 for a, b_, _ in busy[-4:]):
        r = r_f.uniform(.25, .7)
        snowy_(props[chunk(z)], [p + [0, y * r, 0] for y in (-.8, -.45, 0, .45, .78, .95)], [r * q for q in (.45, .85, 1, .86, .5, .1)], 8, k, .05, 1)


# ---- the kites: this is how it goes ---------------------------------------------------------------------------------
PAINT = [BLOOD, SAFFRON, JADE, MILK]


def kite(z, u, up, n, r0, seed, tones):
    """A dragon of bright cloth, full of wind: a banded body, two pairs of wings on canes, a comb, ribbons, a carved head. It hangs on two lines from a reel."""
    a0, s = X3(z, u, 0), -np.sign(u)
    t = np.linspace(0, 1, n)
    L = n * 1.75
    mid = np.stack([a0[0] + s * (17 + 5.5 * np.sin(t * 6.5 + seed)), a0[1] + up + 6 * t + 2.6 * np.sin(t * 8 + seed * 2), z + 14 + L * t], 1)
    r = r0 * np.interp(t, [0, .10, .30, .62, 1], [.62, .95, 1.0, .58, .12])
    D = np.gradient(mid, axis=0)
    D /= np.linalg.norm(D, axis=1, keepdims=True)
    E = np.array([unit3(np.cross((0, 1.0, 0), d)) for d in D])
    O = np.cross(D, E)
    k = np.arange(10) * 2 * math.pi / 10
    ring = [mid[i] + (np.outer(np.cos(k), E[i]) + np.outer(np.sin(k) * .82, O[i])) * r[i] for i in range(n)]
    both = lambda g, f, o, tone: [turn_to(g, [np.asarray(v) + unit3(o) * .02 * sg for v in f], np.asarray(o) * sg, "snow", tone) for sg in (-1, 1)]
    for i in range(n - 1):
        g = props[chunk(mid[i][2])]
        for a in range(10):
            b_ = (a + 1) % 10
            f = [ring[i][a], ring[i][b_], ring[i + 1][b_], ring[i + 1][a]]
            under = 6 <= a <= 8
            turn_to(g, f, np.mean(f, 0) - (mid[i] + mid[i + 1]) / 2, "snow", MILK if under else tones[0] if i % 3 else tones[1], D[i])
        if i % 2 == 0 and i:  # comb
            c = mid[i] + O[i] * r[i] * .80
            both(g, [c - D[i] * .1, c + D[i] * 1.7, c + D[i] * 1.5 + O[i] * r[i] * .95], E[i], tones[1])
    for at, w in ((.20, 3.6), (.46, 2.5)):  # wings
        i = int(at * n)
        g = props[chunk(mid[i][2])]
        for sd in (-1, 1):
            root = mid[i] + E[i] * sd * r[i] * .9
            tips = [root + (E[i] * sd * x * w + O[i] * y * w * .5 + D[i] * v * w) * r0 * .55 for x, y, v in ((1.9, .9, .1), (1.95, .45, 1.0), (1.45, .1, 1.7), (.75, 0, 1.9), (.02, 0, 1.7))]
            for q_, (a, b_) in enumerate(zip(tips[:-1], tips[1:])):
                m = (a + b_) / 2 * .84 + root * .16
                both(g, [root, a, m], O[i], tones[(q_ + 1) % 3])
                both(g, [root, m, b_], O[i], tones[(q_ + 1) % 3])
            for a in tips[:4]:
                g.tube([root, a + (a - root) * .03], [.05, .025], 4, "beam", TAR, cap=False)
    for x in (-.7, 0, .7):  # ribbons
        p = mid[-1] + E[-1] * x * .4
        for q_ in range(7):
            a, b_ = (p + D[-1] * 1.4 * v + E[-1] * (.5 * math.sin(v * 1.1 + x * 5) + x * .25 * v) + [0, .45 * math.sin(v * .9 + x * 3), 0] for v in (q_, q_ + 1))
            both(props[chunk(a[2])], [a - O[-1] * .24, b_ - O[-1] * .24, b_ + O[-1] * .24, a + O[-1] * .24], E[-1], tones[1 + (x == 0)])
    d0 = -D[0]
    e = unit3(np.cross((0, 1.0, 0), d0))
    carve(props[chunk(mid[0][2])], mid[0] + d0 * .5 - [0, r0 * .5, 0], np.stack([e, np.cross(d0, e), d0], 1), r0 * 1.35)
    g = props[chunk(z)]  # the reel it is tied to, and both lines
    for sd in (-1, 1):
        g.tube([a0 + [sd * .8, -.6, 0], a0 + [sd * .55, 1.7, 0]], [.15, .11], 6, "beam", STAIN[1])
        end = mid[0] + e * sd * r0 * .9
        P = [a0 + [sd * .3, 1.35, 0] + (end - a0 - [sd * .3, 1.35, 0]) * v - [0, 1.8 * 4 * v * (1 - v) * .5, 0] for v in np.linspace(0, 1, 7)]
        for a, b_ in zip(P[:-1], P[1:]):
            props[chunk((a[2] + b_[2]) / 2)].tube([a, b_], .022, 3, "beam", TAR, cap=False)
    g.tube([a0 + [-.95, 1.35, 0], a0 + [.95, 1.35, 0]], .08, 6, "beam", STAIN[0])
    g.tube([a0 + [-.4, 1.35, 0], a0 + [.4, 1.35, 0]], .30, 9, "snow", STRAW[1])
    g.tube([a0 + [.95, 1.35, 0], a0 + [.98, .95, .1]], .04, 5, "steel", (.7, .66, .64))
    walls[chunk(z)].tube([a0 - [0, .5, 0], a0 + [0, 2.0, 0]], .8, 6, "stone")
    mound(g, a0[0], a0[2], 1.7, .35, seed)
    busy.append((a0[0], a0[2], 3))
    low = min(p[1] - gy(p[0], p[2]) for p in mid)
    done_f.setdefault("kites, lowest disc over the snow", []).append(round(float(low), 1))


for k, (z, u, up, n, r0, tones) in enumerate(((4338, 65, 12, 22, 2.3, (BLOOD, SAFFRON, MILK)), (4362, -66, 14, 25, 2.8, (JADE, MILK, SAFFRON)), (4420, 64, 12, 19, 2.1, (SAFFRON, BLOOD, JADE)), (4452, -64, 14.5, 24, 2.6, (MILK, BLOOD, SAFFRON)), (4486, 65, 12, 20, 2.2, (JADE, SAFFRON, BLOOD)))):
    if free(z, u):
        kite(z, u, up, n, r0, 40 + k, tones)


# ---- the quilt they stretched to catch it: nobody ever fell into it --------------------------------------------------
def quilt(z, u, yaw, wide=13.0, deep=10.0):
    base, F, g = X3(z, u, 0), rot_y(yaw), props[chunk(z)]
    q = np.random.default_rng(12)
    top = max(gy(*(base + F @ np.array([a * wide / 2, 0, c * deep / 2]))[[0, 2]]) for a in (-1, 0, 1) for c in (-1, 0, 1)) + 2.1
    nx, nz = 13, 10
    def Q(i, j):
        a, c = i / nx * 2 - 1, j / nz * 2 - 1
        p = base + F @ np.array([a * wide / 2, 0, c * deep / 2])
        sag = 1.15 * (1 - a * a) * (1 - c * c) + .10 * math.sin(i * 2.1) * math.sin(j * 1.7) + .22 * (abs(a) > .99) * math.sin(j * math.pi / 2.5) ** 2 + .22 * (abs(c) > .99) * math.sin(i * math.pi / 3.25) ** 2
        return np.array([p[0], top - sag, p[2]])
    cloth = [(.72, .16, .12), (.93, .62, .22), (.25, .50, .46), (.90, .86, .80), (.32, .36, .62), (.60, .30, .40), (.82, .44, .24)]
    for i in range(nx):
        for j in range(nz):
            f, c = [Q(i, j), Q(i + 1, j), Q(i + 1, j + 1), Q(i, j + 1)], cloth[int(q.integers(0, 7))]
            turn_to(g, f, (0, 1, 0), "snow", c, F[:, 0], (.37 * i, .29 * j))
            turn_to(g, [p - [0, .06, 0] for p in f], (0, -1, 0), "snow", tuple(.6 * v for v in c), F[:, 0])
    posts = [(a, c) for a in (-1, -1 / 3, 1 / 3, 1) for c in (-1, 1)] + [(a, 0) for a in (-1, 1)]
    for a, c in posts:
        p = base + F @ np.array([a * (wide / 2 + 1.0), 0, c * (deep / 2 + 1.0) if c else 0])
        y = gy(p[0], p[2])
        o = F @ np.array([a if abs(a) == 1 else 0, 0, c]) * .35
        t = np.array([p[0], top + .75, p[2]]) + o
        g.tube([p * [1, 0, 1] + [0, y - .8, 0], t], [.17, .12], 7, "beam", STAIN[int(3 * abs(a)) % 3], wobble=.12)
        near = min((Q(i, j) for i in range(nx + 1) for j in (0, nz)) if c else (Q(i, j) for i in (0, nx) for j in range(nz + 1)), key=lambda e: np.linalg.norm(e - t))
        g.tube([t - [0, .25, 0], near], .035, 4, "snow", STRAW[0], cap=False)
        mound(g, p[0], p[2], .9, .25, int(31 * a + 7 * c))
        if abs(a) == 1 and c:
            lantern(t + o * 1.2 + [0, .15, 0], 1.0, False, 10, 18)
            g.tube([t - [0, .1, 0], t + o * 1.2 + [0, .55, 0]], .04, 4, "beam", TAR)
    # a little new snow in the middle, nothing else
    c = np.array([Q(i, j) for i in range(3, 11) for j in range(3, 8)]).reshape(8, 5, 3)
    for i in range(7):
        for j in range(4):
            lift = lambda a, b_: c[a, b_] + [0, .05 + .16 * math.sin(math.pi * a / 7) * math.sin(math.pi * b_ / 4), 0]
            turn_to(g, [lift(i, j), lift(i + 1, j), lift(i + 1, j + 1), lift(i, j + 1)], (0, 1, 0), "snow", (1, 1, 1), F[:, 0])
    walls[chunk(z)].box(base * [1, 0, 1] + [0, top - 1.2, 0], (wide + 2, 2.6, deep + 2), "stone", (1, 1, 1), F, 0)
    busy.append((base[0], base[2], 9))
    return top


def heap(z, u, r, seed):
    """Straw in a heap, a fork left in it, snow on its crown."""
    p, g, q = X3(z, u, 0), props[chunk(z)], np.random.default_rng(seed)
    n, ring = 12, []
    for f, y in ((1.0, -.25), (.93, .22), (.74, .58), (.46, .86), (.14, 1.0)):
        w = 1 + q.uniform(-.09, .09, n)
        ring.append([np.array([p[0] + math.cos(k * 2 * math.pi / n) * r * f * w[k], 0, p[2] + math.sin(k * 2 * math.pi / n) * r * f * w[k]]) for k in range(n)])
        for v in ring[-1]:
            v[1] = (gy(v[0], v[2]) if f > .9 else p[1]) + r * .74 * y * (1 + q.uniform(-.05, .05))
    for i, (lo, hi) in enumerate(zip(ring[:-1], ring[1:])):
        for k in range(n):
            j, o = (k + 1) % n, np.array([math.cos((k + .5) * 2 * math.pi / n), .5, math.sin((k + .5) * 2 * math.pi / n)])
            turn_to(g, [lo[k], lo[j], hi[j], hi[k]], o, "snow", STRAW[(k * 5 + i) % 3], hi[k] - lo[k], (.3 * k, .2 * i))
            if i >= 2:
                turn_to(g, [lo[k] * (.6 if i == 2 else 1) + hi[k] * (.4 if i == 2 else 0) + o * .07, lo[j] * (.6 if i == 2 else 1) + hi[j] * (.4 if i == 2 else 0) + o * .07, hi[j] + o * .10, hi[k] + o * .10], o, "snow", (1, 1, 1))
    for k in range(26):  # loose ends
        a, y = q.uniform(0, 6.28), q.uniform(.1, .7)
        b_ = p + np.array([math.cos(a) * r * (1 - y * .55), r * .74 * y, math.sin(a) * r * (1 - y * .55)])
        b_[1] = max(b_[1], gy(b_[0], b_[2]) + .05)
        g.tube([b_, b_ + [math.cos(a) * .4, q.uniform(.0, .35), math.sin(a) * .4]], [.03, .008], 3, "snow", STRAW[k % 3], cap=False)
    t = p + [r * .3, r * .55, 0]
    g.tube([t, t + [.5, 1.5, .2]], .035, 5, "beam", STAIN[2])
    walls[chunk(z)].lathe([(r, p[1] - .4), (r * .75, p[1] + r * .43), (.1, p[1] + r * .74)], (p[0], 0, p[2]), 8, "stone")
    busy.append((p[0], p[2], r + 1))


if free(4708, -38, 13):
    quilt(4708, -38, 8)
    done_f["quilt"] = 1
for k, (z, u, r) in enumerate(((4694, -28, 1.7), (4722, -29, 2.1), (4728, -37, 2.7), (4731, -46, 2.2), (4698, -50, 2.4), (4716, 44, 2.3), (4724, 47, 1.6))):
    if free(z, u, 7):
        heap(z, u, r, 60 + k)
        done_f["straw"] = done_f.get("straw", 0) + 1
say("from the wood to the village:", done_f)
