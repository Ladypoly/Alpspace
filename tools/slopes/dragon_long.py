"""Dragon's Rest, the country between the teeth and the village: what hunters, wall builders and winter left there. What is sculpted (nest, shells, flames, serpent, the young dragon) comes from dragon_more.py.
Run by dragon_rest_dress.py inside the builder's own names."""
r_l = np.random.default_rng(23)
DK = {d["id"]: d for d in SR.DECKS}
GLASS = {i: [] for i in range(N)}  # near and far shape of everything of crystal
GLASS_FAR = {i: [] for i in range(N)}
on = lambda d, z, q=0.0, up=0.0: np.array([float(vc.centre(z)) + float(d["u"](z)) + q * d["w"], float(d["y"](z)) + up, float(z)])
BLOOD, SAFFRON, JADE, MILK = (.71, .10, .085), (.93, .60, .17), (.23, .60, .46), (.90, .885, .93)  # cloth that swings
FLAGS += [BLOOD, SAFFRON, JADE, MILK]
AGED, TAR, HIDE, RED_ = (.92, .78, .68), (.50, .43, .40), (1.25, 1.02, .86), (.62, .06, .05)


# ---- crystal: frozen fire and whom it caught, the shell in the wood, the little one ------------------------
def crystal(name, at=(0, 0, 0), R=None, glow=lambda v, n: np.ones(len(v)), solid_=True, uv=9.0):
    for tag, store in (("", GLASS), ("f", GLASS_FAR)):
        v, f = LOOSE[f"loose_{name}/{tag}v"].astype(float), LOOSE[f"loose_{name}/{tag}f"]
        if R is not None:
            v = v @ np.asarray(R).T
        v = v + np.asarray(at, float)
        fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
        n = np.zeros_like(v)
        for k in range(3):
            np.add.at(n, f[:, k], fn)
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        g = np.clip(glow(v, n), 0, 1)
        i = chunk(float(v[:, 2].mean()))
        store[i].append((v, f, v[:, [0, 1]] / uv, np.stack([g, np.clip(.5 + n[:, 1] * .4, 0, 1), 0 * g, 0 * g + .5], 1), n))
        if tag and solid_:
            add(solid, float(v[:, 2].mean()), v, f)
            low = v[:, 1] - vc.terrain(v[:, 0], v[:, 2]) < 4
            for a, b_ in np.unique(np.round(v[low][:, [0, 2]] / 4).astype(int), axis=0) * 4:
                busy.append((float(a), float(b_), 4))


up_ = lambda v: v[:, 1] - vc.terrain(v[:, 0], v[:, 2])
fire = lambda v, n: np.interp(up_(v), [0, 2, 9, 16], [1.0, .95, .80, .70])
for q in sorted({k.split("/")[0][6:] for k in LOOSE.files if k.startswith(("loose_glass", "loose_blaze", "loose_lick"))}):
    crystal(q, glow=fire)
for q in sorted({k.split("/")[0][6:] for k in LOOSE.files if k.startswith("loose_man")}):
    crystal(q, glow=lambda v, n: np.interp(up_(v), [.0, .9, 2.3], [.40, .10, .02]), solid_=False)  # they stand in ice to the knee, the rest is a dark shape
for k in range(2):
    c_ = X3((3757, 3766)[k], (-13.5, -17.0)[k], 1.1)
    crystal(f"shell_{k}", glow=lambda v, n, c=c_: np.clip(.25 - 1.6 * np.einsum("ij,ij->i", n, (v - c) / (np.linalg.norm(v - c, axis=1, keepdims=True) + 1e-9)), .04, 1))  # light on the inside only
    LAMPS.append([*(c_ + [.8, .9, -1]).round(2).tolist(), 12, 17, 3])
for z in (2600, 2660, 2715, 2760, 2805, 2850, 2905):  # what the fire throws on the snow
    for s in (-1, 1):
        LAMPS.append([*X3(z, s * 10.5, 2.6).round(2).tolist(), 10, 22, 3])


def yard(u):
    return 12.1 + .9 * (1 - (u / 14.5) ** 2) + .70


crystal("young", DB.X(F_ + .3, 4.2, yard(4.2)), glow=lambda v, n: np.clip(.30 + .35 * np.clip(-n[:, 1], 0, 1), 0, 1), solid_=False)

# ---- the nest: the rope that was cut, the way the sledge took ----------------------------------------------
TRACK = vc.pchip([1856, 1880, 1910, 1944, 2010, 2060, 2100, 2160, 2340, 2440, 2540, 2620, 2960, 3066, 3140, 3220, 3268, 3296], [-14, -12, -8, -3, -4, -9, -16.6, -16.4, -16.4, -10, -1, .5, -.5, 1, 6, 8, 3.5, 2.0])
HATCH = [(3764, -14.5), (3790, -17.5), (3850, -21.0), (3930, -19.5), (4010, -22), (4090, -13), (4180, -7), (4306, -5.5), (4341, -5.5), (4420, -8), (4546, -5.5), (4627, -5.5), (4700, -4), (4793, -5.5)]
STEPS_OF = vc.pchip([p[0] for p in HATCH], [p[1] for p in HATCH])
BELLY = [(4336, -5.5, .85), (4618, -5.5, 1.0)]  # where it came down: after 22 m, after 64 m, and behind the third edge there is nothing


def prints(u, z):
    """What was pressed into the snow, 0 to 1: the runners of the sledge, small feet with a tail between them, a belly with two wings."""
    k = np.zeros(np.broadcast(u, z).shape)
    on_ = (z > 1856) & (z < 3298)
    if on_.any():
        d = u - TRACK(np.clip(z, 1856, 3296)) - .35 * noise(z, z * 0, 19, 301)
        for s in (-1.25, 1.25):
            k = np.maximum(k, on_ * np.clip(1.4 - np.abs(d - s) / .30, 0, 1) * np.clip(.95 + .5 * noise(u, z, 6, 302), 0, 1))
        k = np.maximum(k, on_ * .28 * np.clip(1.6 - np.abs(d) / .8, 0, 1))
    on_ = (z > 3764) & (z < 4796)
    for z0, u0, s in BELLY:
        on_ = on_ & ((z < z0 - 25 * s) | (z > z0 + 8))
    if on_.any():
        d = u - STEPS_OF(np.clip(z, 3764, 4794)) - .4 * np.sin(z * .19)
        t = z / 3.4
        side_ = np.where(np.floor(t) % 2 == 0, -1.0, 1.0)
        a, b = (t % 1 - .5) * 3.4, d - side_ * 1.05
        foot_ = np.clip(1.5 - np.hypot(a / .72, b / .56) ** 2, 0, 1)
        for w in (-.42, 0, .42):  # three toes, down the hill
            foot_ = np.maximum(foot_, np.clip(1.5 - np.hypot((a - .95) / .62, (b - w * 1.35) / .24) ** 2, 0, 1))
        tail_ = .55 * np.clip(1.4 - np.abs(d - .30 * np.sin(z * .6)) / .24, 0, 1)
        k = np.maximum(k, on_ * np.maximum(foot_, tail_))
    for z0, u0, s in BELLY:
        a, b = (z - z0) / s, (u - u0) / s
        if (np.abs(a) < 14).any():
            body = np.clip(1.6 - np.hypot(a / 3.4, b / 1.25) ** 2, 0, 1)
            head_ = np.clip(1.5 - np.hypot((a - 4.6) / 1.1, b / .72) ** 2, 0, 1)
            slide_ = .75 * np.clip(1.5 - np.abs(b) / .55, 0, 1) * (a < 0) * (a > -11) * np.clip((a + 11) / 5, 0, 1)
            w = np.abs(b)
            lead = 1.8 - .10 * (w - 3.4) ** 2 * (w > 3.4)
            back_ = -2.6 + 1.1 * np.abs(np.sin(w * 1.25))
            wing_ = .8 * np.clip((lead - a) / .4, 0, 1) * np.clip((a - back_) / .4, 0, 1) * (w > .9) * np.clip((6.6 - w) / .5, 0, 1) * (.75 + .25 * np.cos(w * 2.5))
            k = np.maximum.reduce([k, body, head_, slide_, wing_])
    return np.clip(k, 0, 1)


for a, (dz, du, back) in enumerate(((-6.5, -6, (-3, .3, -7)), (4.0, 7.0, (3, .2, 6)), (6.0, -5.0, (2, .2, -6)))):  # stakes and cut ropes round the empty place
    p, g = X3(1856 + dz, -16.5 + du, -.6), props[chunk(1856)]
    g.tube([p, p + [du * .06, 2.3, dz * .06]], [.17, .13], 6, "beam", AGED)
    q = p + [du * .05, 1.9, dz * .05]
    e = q + np.array(back, float)
    e[1] = gy(e[0], e[2]) + .07
    g.tube([q, q * .6 + e * .4 - [0, .75, 0], q * .25 + e * .75 - [0, .55, 0], e, e + [.5, -.02, .7]], [.055, .06, .06, .06, .03], 5, "beam", (.80, .68, .50))

# ---- the camp of the hunters ---------------------------------------------------------------------------------


def harpoon(p, d, L=11.0, r=.17, stuck=True):
    """A shaft as long as a mast with a barbed head. p: the point of the head, d: the way it flew."""
    p, d = np.asarray(p, float), unit3(d)
    g = props[chunk(p[2])]
    s = unit3(np.cross(d, (0, 1.0, .01)))
    n = np.cross(s, d)
    t = p - d * 1.7
    g.tube([t - d * L, t - d * L * .5, t], [r * .75, r, r * 1.05], 7, "beam", AGED)
    for y in (.0, .5, 1.0):
        g.tube([t - d * y * L * .3, t - d * (y * L * .3 + .5)], r * 1.35, 7, "steel", TAR)
    for m in (s, n):
        for q in (-1, 1):
            turn_to(g, [p, t + m * q * .42 - d * .35, t + d * .25 + m * q * .10], np.cross(m, d), "steel", (.50, .48, .52))
            turn_to(g, [p, t + m * q * .42 - d * .35, t + d * .25 + m * q * .10], -np.cross(m, d), "steel", (.50, .48, .52))
    for q in (-1, 1):
        for w in (0, 1):
            m = s if w else n
            turn_to(g, [t - d * L, t - d * (L - 1.6), t - d * (L - .5) + m * q * .5], np.cross(m, d), "beam", RED_)
            turn_to(g, [t - d * L, t - d * (L - 1.6), t - d * (L - .5) + m * q * .5], -np.cross(m, d), "beam", RED_)
    return t - d * L


unit3 = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-9)


def chain(P, link=1.9, w=.30, r=.075, g=None):
    """Links as long as an arm, every second one on edge."""
    P = np.asarray(P, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    at_ = lambda x: np.array([np.interp(x, s, P[:, k]) for k in range(3)])
    n = max(2, int(s[-1] / (link * .78)))
    for k in range(n):
        a, b_ = at_(s[-1] * k / n), at_(s[-1] * (k + 1) / n)
        d, m = unit3(b_ - a), (a + b_) / 2
        x = unit3(np.cross((0, 1.0, 0), d))
        x = x if k % 2 else unit3(np.cross(d, x))
        h = link / 2
        L = [m - d * h, m - d * h * .72 + x * w, m + d * h * .72 + x * w, m + d * h, m + d * h * .72 - x * w, m - d * h * .72 - x * w, m - d * h]
        (g or props[chunk(m[2])]).tube(L, r, 4, "steel", (.46, .44, .50), cap=False)


for r_ in COURSE["rails"]:
    if r_["kind"] != "chain":
        continue
    p = np.array(r_["points"])
    chain(p - [0, .30, 0])
    i0, i1 = unit3(p[1] - p[0]), unit3(p[-1] - p[-2])
    a, e = p[0] - i0 * 2.6, p[-1] + i1 * 3.0
    a[1], e[1] = gy(a[0], a[2]) - .9, gy(e[0], e[2]) - .9
    chain([p[0] - [0, .30, 0], a]), chain([p[-1] - [0, .30, 0], e])
    harpoon(e + i1 * 1.6 - [0, .8, 0], i1 * .72 - [0, .62, 0] + [i1[2] * .2, 0, 0], 8.0)
    busy.append((e[0], e[2], 3))
    for q in np.arange(24, len(p) - 6, 9):  # forked posts carry it
        c = p[q]
        y = gy(c[0], c[2])
        if c[1] - y > 1.0:
            g = props[chunk(c[2])]
            for s in (-1, 1):
                g.tube([[c[0] + s * .75, y - .5, c[2]], [c[0] + s * .10, c[1] - .42, c[2]]], [.15, .10], 6, "beam", AGED)


def ballista(z, u, yaw, pitch=16.0, k=1.0):
    """A crossbow as wide as a house on a frame of trunks, its harpoon still on it."""
    p, g, w = X3(z, u, 0), props[chunk(z)], walls[chunk(z)]
    R = rot_y(yaw)
    y = max(gy(*(p + R @ np.array([a, 0, c]) * k)[[0, 2]]) for a in (-2.2, 2.2) for c in (-3, 3)) + .5
    P = lambda a, b_, c: np.array([p[0], y, z]) + R @ np.array([a, b_, c], float) * k
    for s in (-1, 1):
        g.beam(P(s * 2.1, .1, -3.6), P(s * 2.1, .1, 3.8), .55 * k, .55 * k, "beam", AGED)
        for c in (-2.6, 2.6):
            q = P(s * 2.1, 0, c)
            g.tube([[q[0], gy(q[0], q[2]) - .8, q[2]], q], .30 * k, 6, "beam", TAR)
        g.beam(P(s * 2.0, .3, 2.6), P(s * .55, 3.1, 1.0), .34 * k, .34 * k, "beam", AGED)
        g.beam(P(s * 2.0, .3, -2.8), P(s * .55, 2.0, -.6), .30 * k, .30 * k, "beam", AGED)
    for c in (-3.0, 0, 3.0):
        g.beam(P(-2.6, .35, c), P(2.6, .35, c), .40 * k, .40 * k, "beam", TAR)
    t = math.radians(pitch)
    f, n = np.array([0, math.sin(t), math.cos(t)]), np.array([0, math.cos(t), -math.sin(t)])
    S = lambda c, h=0.0, a=0.0: P(*(np.array([0, 2.7, 0]) + f * c + n * h + [a, 0, 0]))
    g.beam(S(-4.6), S(4.4), .62 * k, .62 * k, "beam", HIDE, up=R @ n)
    g.beam(S(-4.2, .36), S(4.2, .36), .30 * k, .14 * k, "steel", TAR, up=R @ n)
    for s in (-1, 1):  # the bow, bound with iron, and its string
        arm = [S(3.7, .25), S(3.5, .32, s * 1.6), S(2.6, .36, s * 3.4), S(1.1, .36, s * 4.9), S(.6, .36, s * 5.3)]
        g.tube(arm, [.40 * k, .36 * k, .27 * k, .17 * k, .10 * k], 7, "beam", (.50, .34, .28))
        for q in (.35, 1.6):
            j = int(q)
            c = np.array(arm[j]) * (1 - q + j) + np.array(arm[j + 1]) * (q - j)
            g.tube([c, c + unit3(np.array(arm[j + 1]) - arm[j]) * .34], .43 * k - .07 * j, 7, "steel", TAR)
        g.tube([arm[-1], S(-2.6, .52)], .045 * k, 4, "beam", (.80, .70, .55), cap=False)
        g.lathe([(.0, -.12), (.62, -.12), (.62, .12), (.0, .12)], S(-3.6, 0, s * .62), 9, "beam", AGED, R @ np.array([[0, 1.0, 0], [1, 0, 0], [0, 0, -1]]).T)
    harpoon(S(6.6, .62), R @ f, 8.4 * k, .17 * k ** .7)
    for a, b_, c in ((-2.4, 0, 0), (2.4, 0, 0)):
        bank(g, P(a, 0, -3.5), P(a, 0, 3.6), R @ np.array([a, 0, 0]) / 2.4, .9, 2.0, int(abs(z + a)))
    w.box(P(0, 1.2, 0), (5.0 * k, 3.6 * k, 8.0 * k), "stone", (1, 1, 1), R, 0)
    busy.append((p[0], z, 8 * k))


for z, u, yaw, pi in ((2052, -47, 152, 24), (2088, 61, 206, 18), (2212, 63, 214, 24), (2262, -58, 150, 20), (2392, -46, 160, 16), (2446, 48, 200, 26)):  # they all still aim up the hill, at her
    ballista(z, u, yaw, pi, 1.9)


def stakes(z, u0, u1, seed, gone=.12, high=8.0):
    """A fence of sharpened trunks, leaning, some broken."""
    q = np.random.default_rng(seed)
    inner = u0 if abs(u0) < abs(u1) else u1
    at = lambda u: z - .75 * abs(u - inner)  # set at a slant, so whoever runs into it slides along it back to the way
    for u in np.arange(u0, u1, 1.0):
        if q.random() < gone:
            continue
        zz_ = at(u) + 1.6 * math.sin(u * .21 + seed) + q.uniform(-.12, .12)
        if any(abs(u - float(f(zz_))) < 9 for f in WAYS):
            continue
        p, g = X3(zz_, u, -.7), props[chunk(zz_)]
        h, r = high * q.uniform(.72, 1.1), q.uniform(.40, .58)
        t = p + [q.uniform(-.25, .25), h, -h * q.uniform(.10, .30)]
        broken = q.random() < .16
        t = p * .55 + t * .45 if broken else t
        g.tube([p, t, t + (t - p) / h * (.25 if broken else .85)], [r, r * .92, r * .55 if broken else .02], 6, "beam", AGED if q.random() < .7 else TAR)
        if not broken and q.random() < .55:
            g.tube([t - [0, .02, 0], t + [0, .20, 0]], [r * 1.05, r * .3], 6, "snow", (1, 1, 1))
        busy.append((p[0], zz_, 1.2))
    n = max(2, int((u1 - u0) / 5))
    for k in range(n):
        ua, ub = u0 + (u1 - u0) * k / n, u0 + (u1 - u0) * (k + 1) / n
        if any(abs((ua + ub) / 2 - float(f(at((ua + ub) / 2)))) < 11 for f in WAYS):
            continue
        ya, yb = X3(at(ua) + 1.6 * math.sin(ua * .21 + seed) + .3, ua, 1.5), X3(at(ub) + 1.6 * math.sin(ub * .21 + seed) + .3, ub, 1.5)
        props[chunk(at(ua))].tube([ya, yb], .11, 5, "beam", TAR)
        w = [ya - [0, 2, 0], yb - [0, 2, 0], yb + [0, 2.4, 0], ya + [0, 2.4, 0]]
        walls[chunk(at(ua))].poly(w, "stone"), walls[chunk(at(ua))].poly(w[::-1], "stone")
        bank(props[chunk(at(ua))], ya - [0, 1.4, 0], yb - [0, 1.4, 0], (0, 0, -1.0), .8, 1.6, int(z + ua))


for z, a, b_, s in ((2032, -66, -27, 3), (2036, 27, 66, 4), (2430, -66, -30, 5), (2424, 30, 66, 6), (2196, 58, 72, 7), (2310, -70, -45, 8)):
    stakes(z, a, b_, s)


def tent(z, u, yaw, r=3.6, h=6.2, seed=0):
    p, g = X3(z, u, 0), props[chunk(z)]
    q = np.random.default_rng(seed)
    y = min(gy(p[0] + r * math.cos(a), z + r * math.sin(a)) for a in np.arange(0, 6.3, .8))
    n = 9
    a = np.arange(n + 1) * 2 * np.pi / n + math.radians(yaw)
    rings_ = [np.stack([p[0] + np.cos(a) * r * f * (1 + .05 * np.sin(a * 3 + seed)), np.full(n + 1, y - .4 + (h + .4) * t), z + np.sin(a) * r * f * (1 + .05 * np.sin(a * 3 + seed))], 1) for f, t in ((1.0, 0), (.80, .20), (.52, .52), (.20, .88))]
    for k, (lo, hi) in enumerate(zip(rings_[:-1], rings_[1:])):
        for j in range(n):
            if k < 2 and j == 0:
                continue  # the way in
            o_ = np.array([math.cos((a[j] + a[j + 1]) / 2), .4, math.sin((a[j] + a[j + 1]) / 2)])
            turn_to(g, [lo[j], lo[j + 1], hi[j + 1], hi[j]], o_, "siding", HIDE if (j + k) % 3 else (.55, .46, .42), hi[j] - lo[j])
            turn_to(g, [lo[j] - o_ * .07, lo[j + 1] - o_ * .07, hi[j + 1] - o_ * .07, hi[j] - o_ * .07], -o_, "siding", (.34, .27, .24), hi[j] - lo[j])
            if k < 2 and math.sin((a[j] + a[j + 1]) / 2) < .3:
                turn_to(g, [lo[j] * .4 + hi[j] * .6 + o_ * .13, lo[j + 1] * .4 + hi[j + 1] * .6 + o_ * .13, hi[j + 1] + o_ * .16, hi[j] + o_ * .16], o_, "snow", (1, 1, 1))
    for j in range(5):
        e = a[0] + j * 2 * np.pi / 5
        g.tube([[p[0] + math.cos(e) * r * .3, y + h * .80, z + math.sin(e) * r * .3], [p[0] - math.cos(e) * r * .22, y + h * 1.20, z - math.sin(e) * r * .22]], [.09, .05], 5, "beam", TAR)
    walls[chunk(z)].lathe([(r, y - .5), (.3, y + h)], (p[0], 0, z), 7, "stone")
    mound(g, p[0], z, r * 1.25, .5, seed)
    busy.append((p[0], z, r + 2))


for k, (z, u, yaw) in enumerate(((2110, -56, 40), (2140, -65, 100), (2126, -48, 70), (2152, 62, 200), (2292, 62, 180), (2312, 54, 215), (2346, -58, 20), (2370, -66, 70), (2352, 64, 150))):
    tent(z, u, yaw, r_l.uniform(5.0, 6.6), r_l.uniform(8.8, 11.5), k)
for z, u in ((2168, -46), (2182, 58), (2330, -46), (2072, 47), (2434, -34), (2018, 30), (2022, -32), (2330, 50), (2236, -50), (2476, 34), (2482, -36), (1996, 41), (1992, -44)):  # their colours: torn red, no dragon asleep on them
    if near_way(z, u, 7):
        continue
    p, g, s = X3(z, u, -.7), props[chunk(z)], -np.sign(u)
    t = p + [r_l.uniform(-.5, .5), r_l.uniform(12, 15), r_l.uniform(-.4, .4)]
    g.tube([p, t], [.24, .12], 7, "beam", TAR)
    tear = r_l.uniform(.45, 1.0, 5)
    F = lambda a, q: t + [s * a * (.55 * math.sin(q * 4 + z) + .25 * math.sin(a * 5 + z)), -.3 - (5.6 + .8 * a) * q * (.80 + .20 * tear[int(a * 4)]) - .5 * a * a, a * (3.9 - 1.6 * tear[int(q * 4)] * max(q - .3, 0))]
    for i_ in range(4):
        for j_ in range(6):
            f = [F(i_ / 4, (j_ + 1) / 6), F((i_ + 1) / 4, (j_ + 1) / 6), F((i_ + 1) / 4, j_ / 6), F(i_ / 4, j_ / 6)]
            for sg in (-1, 1):
                turn_to(g, [e + [sg * .02, 0, 0] for e in f], (sg, 0, 0), "snow", BLOOD)
    mound(g, p[0], z, 1.0, .3, int(z))
    busy.append((p[0], z, 2))

# ---- the tower they climbed her with: it fell, the snow lies on its side now ----------------------------------
d = DK["siege"]
slab(d, .55, "snow", "beam", (1, 1, 1), AGED, 5.0, True, "siding")
for z in np.arange(d["z0"] + 18, d["z1"] - 14, 9.5):
    g = props[chunk(z)]
    for q in (-.94, .94):
        a = on(d, z, q, -.5)
        y = gy(a[0], a[2])
        g.tube([[a[0] + q * .5, y - .8, a[2]], a + [0, .1, 0]], [.30, .26], 7, "beam", AGED)
        g.tube([a + [q * .55, -.05, 0], a + [q * .55, 2.4, 0]], [.17, .12], 6, "beam", TAR)  # the ends of its floors stand out of the snow
        b_ = on(d, z + 9.5, q, -.5)
        g.beam([a[0], y - .3, a[2]], b_ - [0, .2, 0], .24, .24, "beam", TAR)
        if a[1] - y > 1.2:
            walls[chunk(z)].tube([[a[0], y - .8, a[2]], a], .32, 5, "stone", cap=False)
    g.beam(on(d, z, -1, -.75), on(d, z, 1, -.75), .34, .34, "beam", AGED)
for q in (-1, 1):  # two of its wheels
    for z in (2322, 2336):
        c, g = on(d, z, q * 1.16, .5), props[chunk(z)]
        Rw = turned(90, 0, r_l.uniform(-14, 14)) @ np.array([[1, 0, 0], [0, 0, -1.0], [0, 1, 0]])
        g.lathe([(1.75, -.18), (2.05, -.18), (2.05, .18), (1.75, .18), (1.75, -.18)], c, 13, "beam", AGED, Rw)
        g.lathe([(0, -.34), (.34, -.34), (.34, .34), (0, .34)], c, 7, "steel", TAR, Rw)
        for k in range(6):
            v = Rw @ np.array([math.cos(k * 1.047), 0, math.sin(k * 1.047)])
            g.beam(c + v * .3, c + v * 1.8, .20, .16, "beam", TAR, bevel=0)

# ---- the serpent wall -------------------------------------------------------------------------------------------
d = DK["serpent"]
slab(d, 1.9, "snow", "stone", (1, 1, 1), (.92, .92, 1.0), 4.0, True, "stone")
PIER_SNOW = []  # the snow against the piers: (piece, first face, last face, foot of the wall from, to, out). It keeps its place in the light maps, then the ground takes over (dragon_drift.py)
PIERS = [3150, 3172, 3196, 3222, 3293, 3306, 3330, 3354, 3376, 3398, 3420, 3442, 3464, 3486, 3506]
HALF = {z: 1.9 for z in PIERS}
side3 = lambda z: unit3(np.cross((0, 1.0, 0), on(d, z + 1) - on(d, z - 1)))  # across the wall at z
def tall(g, q, out, strip, tint=(1, 1, 1), along=None, row=2.2):
    """A face of many courses: corners foot a, foot b, top b, top a. No course is taller than the picture of it."""
    a, b_, c, e = (np.asarray(p, float) for p in q)
    n = max(1, round(max(np.linalg.norm(e - a), np.linalg.norm(c - b_)) / row))
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        turn_to(g, [a + (e - a) * t0, b_ + (c - b_) * t0, b_ + (c - b_) * t1, a + (e - a) * t1], out, strip, tint, b_ - a if along is None else along, (.37 * k, 0))


for z in PIERS:
    g, w, s, f = props[chunk(z)], walls[chunk(z)], side3(z), unit3(np.cross(side3(z), (0, 1.0, 0)))
    c = on(d, z, 0, -1.7)
    h_ = HALF[z]
    C = lambda a, y_, b_: on(d, z + b_, a) * [1, 0, 1] + [0, y_, 0]  # cut like the deck and the arches: straight across the hill, along the wall
    foot_ = min(gy(*C(a, 0, b_)[[0, 2]]) for a in (-1, 1) for b_ in (-h_, h_)) - 1.0
    for a, n, wide in ((-1, -s, 1), (1, s, 1)):
        tall(g, [C(a * 1.06, foot_, -h_ * 1.25), C(a * 1.06, foot_, h_ * 1.25), C(a, c[1], h_), C(a, c[1], -h_)], n, "stone", (.95, .95, 1.03), f)
        turn_to(w, [C(a * 1.06, foot_, -h_ * 1.25), C(a * 1.06, foot_, h_ * 1.25), C(a, c[1], h_), C(a, c[1], -h_)], n, "stone")
    for b_ in (-1, 1):
        q = [C(-1.06, foot_, b_ * h_ * 1.25), C(1.06, foot_, b_ * h_ * 1.25), C(1, c[1], b_ * h_), C(-1, c[1], b_ * h_)]
        tall(g, q, f * b_, "stone", (.88, .88, .98)), turn_to(w, q, f * b_, "stone")
    for a in (-1, 1):
        e0_, e1_ = C(a * 1.03, 0, -h_ * 1.2), C(a * 1.03, 0, h_ * 1.2)
        if abs(e0_[1] - e1_[1]) < 9:
            n0_ = len(g.f)
            bank(g, e0_, e1_, s * a, 1.2, 2.4, int(z + a))
            PIER_SNOW.append((chunk(z), n0_, len(g.f), e0_, e1_, s * a))
    for a in np.arange(-1.1, 1.11, .37):
        q = C(a, 0, 0)
        busy.append((q[0], q[2], 4))
ENDS = [3118] + PIERS + [3536]
for za, zb in zip(ENDS[:-1], ENDS[1:]):  # arches from pier to pier
    a0, a1 = za + (.3 if za in HALF else 0), zb - (.3 if zb in HALF else 0)  # the arch springs from inside the pier
    n = 12 if zb - za > 40 else 8
    zz_ = np.linspace(a0, a1, n + 1)
    t = np.linspace(-1, 1, n + 1)
    g = props[chunk((za + zb) / 2)]
    for q in (-1, 1):
        top_ = np.array([on(d, z, q * .985, -1.85) for z in zz_])
        room = np.array([max(p[1] - gy(p[0], p[2]), .2) for p in top_])
        full = za not in HALF or zb not in HALF  # where the wall runs out into the snow there is no arch
        drop = room + .8 if full else np.minimum(.35 + (np.abs(t) ** 2.6) * min(4.6, .75 * room.mean()), room + .5)
        low = top_ - np.stack([0 * drop, drop, 0 * drop], 1)
        for j in range(n):
            nn = side3((zz_[j] + zz_[j + 1]) / 2) * q
            f = [low[j], low[j + 1], top_[j + 1], top_[j]]
            tall(props[chunk(zz_[j])], f, nn, "stone", (1.0, 1.0, 1.06), f[2] - f[3])
            if full:
                turn_to(walls[chunk(zz_[j])], f, nn, "stone")
        if q < 0:
            low_l = low
    if not full:
        for j in range(n):
            f = [low_l[j], low_l[j + 1], low[j + 1], low[j]]
            tall(props[chunk(zz_[j])], f, (0, -1, 0), "stone", (.70, .72, .84), None, 3.2)
zz_ = np.arange(3118, 3548, 3.6)
for q in (-1, 1):  # scales of slate hang down both sides, battlements stand above them
    for k, (a, b_) in enumerate(zip(zz_[:-1], zz_[1:])):
        g, n = props[chunk(a)], side3(a) * q
        for row, (y0, y1, o0, o1) in enumerate(((-1.75, -.55, .85, .30), (-.75, .35, .62, .10))):
            sh = 1.8 * (row % 2)
            A, B2 = on(d, a + sh, q), on(d, b_ + sh, q)
            m = (A + B2) / 2
            f = [A + n * o0 + [0, y0 + .25, 0], m + n * (o0 + .05) + [0, y0 - .15, 0], B2 + n * o0 + [0, y0 + .25, 0], B2 + n * o1 + [0, y1, 0], A + n * o1 + [0, y1, 0]]
            turn_to(g, f, n + [0, .5, 0], "roof", (.72, .92, .88) if (k + row) % 3 else (.60, .80, .78), B2 - A)
            turn_to(g, [p_ - n * .08 for p_ in f[:3]] + [f[3] - n * .2, f[4] - n * .2], -n - [0, .5, 0], "roof", (.35, .42, .42), B2 - A)
        if k % 2 == 0:
            A, B2 = on(d, a + .3, q * .985), on(d, b_ - .4, q * .985)
            m, e = (A + B2) / 2, unit3(B2 - A)
            Rm = np.stack([n, np.cross(e, n) * np.sign(np.cross(e, n)[1]), e], 1)
            g.box(m + [0, 1.25, 0], (.62, 2.5, np.linalg.norm(B2 - A)), "stone", (.98, .98, 1.05), Rm, .06)
            g.box(m + [0, 2.62, 0], (.78, .26, np.linalg.norm(B2 - A) + .1), "snow", (1, 1, 1), Rm, .08)


def tower(z, q, up=8.5, r=2.7, seed=0):
    """A round watch tower on the wall's flank: two roofs that swing out, a green light."""
    p = on(d, z, q * 1.0) + side3(z) * q * (r * .55)
    g = props[chunk(z)]
    y0, y1 = gy(p[0], p[2]) - 1.5, p[1] + up
    g.lathe([(r * 1.18, y0), (r, y0 + 5), (r * .93, y1 - 2.4)], (p[0], 0, p[2]), 12, "stone", (.95, .95, 1.03))
    g.lathe([(r * .80, y1 - 2.4), (r * .80, y1)], (p[0], 0, p[2]), 8, "siding", (1.0, .92, .86))
    for k in range(8):
        a = k * math.pi / 4
        n = np.array([math.cos(a), 0, math.sin(a)])
        g.tube([p * [1, 0, 1] + n * r * .93 + [0, y1 - 2.4, 0], p * [1, 0, 1] + n * r * .93 + [0, y1 + .1, 0]], .13, 5, "beam", STAIN[1], cap=False)
    for y, R1, h in ((y1 - 2.5, r * 1.5, 1.0), (y1, r * 1.62, 4.6)):
        full_ = h > 2
        prof = [(R1, y - .35), (R1 * .84, y - .02), (R1 * .52, y + h * .38), (R1 * .22, y + h * .78), (.05, y + h)] if full_ else [(R1, y - .30), (R1 * .84, y), (R1 * .60, y + h * .55)]
        g.lathe(prof, (p[0], 0, p[2]), 12, "roof", (.80, .95, .92))
        g.lathe([(r * .7, y - .10), (R1 * .99, y - .37)], (p[0], 0, p[2]), 12, "beam", (.5, .42, .4))
        g.lathe([(a + .02, b_ + .16) for a, b_ in prof[1:]], (p[0], 0, p[2]), 12, "snow", (1, 1, 1))
    carve(g, [p[0], y1 + 4.5, p[2]], turned(180 + 40 * q), .8)
    walls[chunk(z)].lathe([(r * 1.1, y0), (r, y1 + 1)], (p[0], 0, p[2]), 7, "stone")
    lantern(p * [1, 0, 1] + [0, y1 - 2.9, 0] + side3(z) * -q * (r * 1.25), 1.5, True, 16, 24)
    busy.append((p[0], p[2], r + 3))


for k, (z, q) in enumerate(((3164, -1), (3226, -1), (3342, 1), (3434, -1), (3494, 1))):
    tower(z, q, (8.0, 9.5, 8.5, 9.0, 7.5)[k], seed=k)
for z in np.arange(3140, 3530, 26.0):  # small lights along its back
    q = -1 if int(z / 26) % 2 else 1
    if all(abs(z - t) > 8 for t in (3164, 3226, 3342, 3434, 3494)):
        p, g = on(d, z, q * .97, 2.8), props[chunk(z)]
        g.tube([p - [0, .4, 0], p + [0, 2.6, 0], p + [-q * .8, 3.0, 0]], [.10, .08, .05], 5, "beam", STAIN[1])
        lantern(p + [-q * .8, 2.55, 0], 1.0, True, 8, 16)

# the gate that stayed shut, in the arch between two piers, and what stands before it
za, zb = 3306 + 1.9, 3330 - 1.9
A, B2 = on(d, za, -.93), on(d, zb, -.93)
n_, e_ = -side3((za + zb) / 2), unit3((B2 - A) * [1, 0, 1])
yb = min(gy(A[0], A[2]), gy(B2[0], B2[2])) - .6
yt = min(A[1], B2[1]) - 2.2
g, W3 = props[chunk(3318)], np.linalg.norm((B2 - A) * [1, 0, 1])
for k in range(10):
    a, b_ = A + e_ * (W3 * k / 10), A + e_ * (W3 * (k + 1) / 10 - .05)
    f = [a * [1, 0, 1] + [0, yb, 0], b_ * [1, 0, 1] + [0, yb, 0], b_ * [1, 0, 1] + [0, yt, 0], a * [1, 0, 1] + [0, yt, 0]]
    turn_to(g, [p + n_ * (.10 if k % 2 else .0) for p in f], n_, "siding", (1.25, .80, .66), np.array([0, 1.0, 0]))
    turn_to(g, [p - n_ * .3 for p in f], -n_, "siding", (.7, .5, .45), np.array([0, 1.0, 0]))
f = [A * [1, 0, 1] + [0, yb, 0], B2 * [1, 0, 1] + [0, yb, 0], B2 * [1, 0, 1] + [0, yt, 0], A * [1, 0, 1] + [0, yt, 0]]
turn_to(walls[chunk(3318)], f, n_, "stone")
for y in np.linspace(yb + 1.5, yt - .7, 4):
    a, b_ = A * [1, 0, 1] + [0, y, 0] + n_ * .16, B2 * [1, 0, 1] + [0, y, 0] + n_ * .16
    turn_to(g, [a - [0, .28, 0], b_ - [0, .28, 0], b_ + [0, .28, 0], a + [0, .28, 0]], n_, "steel", (.60, .56, .60), e_)
m_ = (A + B2) / 2
g.beam(m_ * [1, 0, 1] + [0, yb, 0] + n_ * .2, m_ * [1, 0, 1] + [0, yt, 0] + n_ * .2, .40, .30, "steel", (.75, .66, .56), up=n_)
for s in (-1, 1):
    carve(g, m_ * [1, 0, 1] + [0, yb + (yt - yb) * .50, 0] + n_ * .45 + e_ * s * 1.7, np.stack([-n_ * s, (0, 1.0, 0), e_ * -s], 1), 1.15, (1.2, .9, .5), strip="steel")


def sledge(z, u, yaw, roll):
    """The hunters' sledge as it lies there: on its side, straps torn, the hollow the egg lay in filled with snow."""
    p, g = X3(z, u, 1.35), props[chunk(z)]
    R = turned(yaw, 6, roll)
    P = lambda a, y, c: p + R @ np.array([a, y, c], float)
    for s in (-1, 1):
        g.tube([P(s * 1.25, -.9, 4.0), P(s * 1.25, -.95, 2.6), P(s * 1.25, -.95, -3.0), P(s * 1.25, -.6, -4.1), P(s * 1.25, .2, -4.8), P(s * 1.25, .9, -4.6)], [.16, .18, .18, .17, .15, .10], 6, "beam", AGED)
        g.beam(P(s * 1.25, -1.15, 3.8), P(s * 1.25, -1.15, -3.4), .20, .06, "steel", (.7, .68, .74), up=R[:, 1])
        for c in (-2.6, 0, 2.6):
            g.beam(P(s * 1.25, -.9, c), P(s * 1.45, .3, c), .20, .20, "beam", TAR)
        g.beam(P(s * 1.5, .35, -3.6), P(s * 1.5, .35, 3.7), .24, .24, "beam", AGED)
        g.beam(P(s * 1.9, 1.3, -3.2), P(s * 1.9, 1.3, 3.4), .16, .16, "beam", AGED)
        for c in (-3.0, -1, 1, 3.2):
            g.beam(P(s * 1.5, .35, c), P(s * 1.9, 1.35, c), .13, .13, "beam", TAR)
    for k in range(9):
        c = -3.4 + k * .85
        g.beam(P(-1.6, .42, c), P(1.6, .42, c), .12, .62, "beam", AGED if k % 2 else HIDE, up=R[:, 1])
    for rr, y in ((1.85, .75), (1.45, .62), (1.95, 1.05)):  # a nest of straw and hide: something round lay in here
        a = np.linspace(0, 2 * np.pi, 13)
        g.tube([P(math.cos(q) * rr * .92, y, math.sin(q) * rr * 1.25) for q in a], .20, 5, "beam", (.86, .72, .50), cap=False)
    for k, c in enumerate((-1.6, .4, 1.9)):
        q = [P(-1.9, 1.3, c), P(-1.3, 1.9, c + .2), P(-.7 + k * .3, 1.5, c + .5), P(-.3 + k * .4, .75 + .4 * k, c + .9)]
        g.tube(q, [.05, .06, .06, .03], 5, "beam", (.35, .20, .16))
    walls[chunk(z)].box(p, (3.4, 2.4, 7.6), "stone", (1, 1, 1), R, 0)
    mound(g, p[0], p[2], 3.4, .8, 6, 13, (1.0, 1.5), yaw)
    busy.append((p[0], z, 6))


sledge(3302, .5, 12, 64)
harpoon(X3(3296, 4.0, -.5), (.35, -.80, .5), 7.0)
LAMPS.append([*X3(3308, 2.0, 5.5).round(2).tolist(), 16, 26, 3])

# ---- the bowed wood ---------------------------------------------------------------------------------------------
LANE = next(r_ for r_ in SR.roads if r_["id"] == "hoops")
BARK = [(.80, .66, .60), (.95, .80, .72), (.68, .57, .55)]


def trunk(g, P, r, sides, strip, tint, seed=0, wobble=0.0):
    """A round bar whose rings turn with the line: meshkit's tube twists where a line that starts upright runs level."""
    P, q = np.asarray(P, float), np.random.default_rng(seed)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    a = unit3(np.cross(T[0], (0, 0, 1.0) if abs(T[0][2]) < .9 else (1.0, 0, 0)))
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    ring, w = [], 1 + wobble * (q.random(sides) - .5)
    for i in range(len(P)):
        a = unit3(a - T[i] * (a @ T[i]))
        e = np.cross(T[i], a)
        k = np.arange(sides) * 2 * math.pi / sides
        ring.append(P[i] + (np.outer(np.cos(k), a) + np.outer(np.sin(k), e)) * (r[i] * w)[:, None])
    for i in range(len(P) - 1):
        for k in range(sides):
            j = (k + 1) % sides
            m = (ring[i][k] + ring[i][j] + ring[i + 1][j] + ring[i + 1][k]) / 4
            turn_to(g, [ring[i][k], ring[i][j], ring[i + 1][j], ring[i + 1][k]], m - (P[i] + P[i + 1]) / 2, strip, tint, T[i], (L[i] % 7, .13 * k))


def hoop(P, r0, tint, seed, twigs=15, snow=1.02, solid_=3.5):
    """A tree the snow has bent down until its top froze fast."""
    q = np.random.default_rng(seed)
    P = np.asarray(P, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    t = np.linspace(0, 1, 13)
    fine = np.linspace(0, 1, 23)
    c = np.stack([vc.pchip(s / s[-1], P[:, k])(t) for k in range(3)], 1)
    c[1:-1] += q.uniform(-.14, .14, (11, 3)) * .5
    r = r0 * np.interp(t, [0, .05, .5, 1], [1.5, 1.0, .62, .13])
    g = lambda p: props[chunk(p[2])]
    k_ = np.stack([vc.pchip(t, c[:, k])(fine) for k in range(3)], 1)
    for _ in range(3):  # wood bends, it has no corners
        k_[1:-1] = k_[1:-1] * .5 + (k_[:-2] + k_[2:]) * .25
    rf = np.interp(fine, t, r) * (1 + .07 * np.sin(fine * 41 + seed))
    trunk(g(c[0]), k_, rf, 10, "beam", tint, seed, .16)
    lie = np.clip(1 - np.abs(np.gradient(k_[:, 1]) / (np.linalg.norm(np.gradient(k_, axis=0), axis=1) + 1e-9)) ** 3, 0, 1)  # snow lies where the trunk lies
    a0, a1 = 4, 22
    lie[[a0, a1 - 1]] = .2
    trunk(g(c[0]), (k_ + np.stack([0 * rf, rf * (.25 + .42 * lie), 0 * rf], 1))[a0:a1], (rf * snow * (.55 + .45 * lie) + .03)[a0:a1], 6, "snow", (1, 1, 1), seed, .2)
    for k in range(twigs):  # twigs that hang, white with frost
        x = q.uniform(.30, .97)
        p = np.array([np.interp(x, t, c[:, j]) for j in range(3)])
        L = q.uniform(1.8, 4.4) * (1 - .3 * abs(x - .6))
        o = np.array([q.uniform(-.5, .5), 0, q.uniform(-1, 1)])
        e = p + o * L * .35 - [0, L * .55, 0]
        room = 5.4 if near_way(e[2], e[0] - float(vc.centre(e[2])), 7) else 1.0
        if e[1] - gy(e[0], e[2]) < room:
            continue
        g(p).tube([p, p + o * L * .25 - [0, L * .10, 0], e], [.12, .08, .02], 4, "beam", tint, cap=False)
        for j in range(4):
            a = p * (1 - (j + 1) / 5) + e * ((j + 1) / 5)
            b_ = a + [q.uniform(-.7, .7), -q.uniform(.5, 1.2), q.uniform(-.7, .7)]
            g(p).tube([a, b_], [.075, .012], 3, "snow", (.92, .96, 1.0), cap=False)
    b_ = [p for p in c if p[1] - gy(p[0], p[2]) < solid_]
    if len(b_) > 1:
        walls[chunk(c[0][2])].tube([c[0], c[min(4, len(c) - 1)]], r0, 5, "stone", cap=False)
    busy.append((c[0][0], c[0][2], 2.5)), busy.append((c[-1][0], c[-1][2], 2.0))
    mound(g(c[0]), c[0][0], c[0][2], r0 * 3.4, r0 * 1.1, seed)


for k, z in enumerate(np.arange(3692, 4028, 15.5)):  # over the sunken way
    s = 1 if (k * 7 + k // 3) % 3 else -1
    m, a, b_ = float(LANE["u"](z)), r_l.uniform(13.2, 15.2), r_l.uniform(11.8, 13.6)
    dz = r_l.uniform(-3, 5)
    h = r_l.uniform(9.0, 11.5)
    y = max(gy(float(vc.centre(z)) + m + x, z) for x in (-6, 0, 6))
    X_ = lambda u, zz: float(vc.centre(zz)) + u
    root = X3(z, m + s * a, -.6)
    tip = X3(z + dz * 1.4, m - s * b_, .2)
    P = [root, [X_(m + s * (a - 1.0), z), root[1] + 4.6, z], [X_(m + s * a * .50, z + dz * .3), y + h * .93, z + dz * .3], [X_(m - s * .5, z + dz * .6), y + h, z + dz * .6], [X_(m - s * b_ * .62, z + dz), max(tip[1] + 3.6, y + h * .66), z + dz], tip]
    hoop(P, r_l.uniform(.72, 1.02), (.34, .28, .28) if abs(z - 3764) < 12 else BARK[k % 3], 500 + k)
for k in range(26):  # beside it: every one bows down the hill
    z = 3650 + k * 17.5 + r_l.uniform(-5, 5)
    s = -1 if k % 2 else 1
    u = s * r_l.uniform(43, 60)
    if near_way(z, u, 8) or near_way(z + 9, u - s * 3, 8):
        continue
    h = r_l.uniform(6, 10)
    y = gy(float(vc.centre(z)) + u, z)
    q = [X3(z, u, -.6), [X3(z, u)[0], y + h * .55, z + .8], [X3(z, u - s * 1.2)[0], y + h * .92, z + h * .42], [X3(z, u - s * 2.2)[0], y + h * .70, z + h * .95], X3(z + h * 1.35, u - s * 2.8, .3)]
    q[3][1] = max(q[3][1], q[4][1] + h * .35)
    hoop(q, r_l.uniform(.52, .80), BARK[k % 3], 600 + k, 7)
for r_ in COURSE["rails"]:
    if r_["id"] == "coping":  # a trunk from the wall's scaffold
        p = np.array(r_["points"])
        for k in range(0, len(p) - 1, 6):
            q = p[k:k + 7] - [0, .30, 0]
            props[chunk(q[0][2])].tube(q, .30, 8, "beam", (.75, .60, .50), wobble=.06, seed=k, cap=True)
        for k in range(3, len(p) - 1, 6):
            y = gy(p[k][0], p[k][2])
            for s in (-1, 1):
                props[chunk(p[k][2])].tube([p[k] - [0, .40, 0], [p[k][0] + s * .9, y - .5, p[k][2]]], [.14, .18], 6, "beam", AGED)
    if r_["id"] == "spine":  # the ridge of the serpent's back: glazed tiles on a kerb
        p = np.array(r_["points"])
        for a, b_ in zip(p[:-1:2], p[2::2]):
            s = unit3(np.cross((0, 1.0, 0), b_ - a))
            for q in (-1, 1):
                turn_to(props[chunk(a[2])], [a + s * q * .62 - [0, 1.25, 0], b_ + s * q * .62 - [0, 1.25, 0], b_ + s * q * .16 - [0, .04, 0], a + s * q * .16 - [0, .04, 0]], s * q + [0, .4, 0], "roof", (.60, .92, .86), b_ - a)
            turn_to(props[chunk(a[2])], [a - s * .16 - [0, .04, 0], b_ - s * .16 - [0, .04, 0], b_ + s * .16 - [0, .04, 0], a + s * .16 - [0, .04, 0]], (0, 1, 0), "steel", (1.0, .92, .66), b_ - a)
        for e, f in ((p[0], p[0] - p[1]), (p[-1], p[-1] - p[-2])):
            f = unit3(f)
            s = unit3(np.cross((0, 1.0, 0), f))
            turn_to(props[chunk(e[2])], [e - s * .62 - [0, 1.25, 0], e + s * .62 - [0, 1.25, 0], e + s * .16 - [0, .04, 0], e - s * .16 - [0, .04, 0]], f, "stone")

for z, u in ((1112, 32), (1118, -32)):  # tall lights at the neck: which side of it
    pole(z, u, 11.0, True, True)
exec(compile((ROOT / "tools/slopes/dragon_flight.py").read_text(encoding="utf-8"), "dragon_flight.py", "exec"))
# ---- the slope where it learnt to fly: the village's own marks lead down ------------------------------------------
def line(a, b_, sag, k0):
    """A cord from mark to mark with small cloths on it, all blown one way."""
    n = max(4, int(np.linalg.norm(b_ - a) / 4))
    at = lambda t: a + (b_ - a) * t - [0, sag * 4 * t * (1 - t), 0]
    for i in range(n):
        g = props[chunk(at((i + .5) / n)[2])]
        g.tube([at(i / n), at((i + 1) / n)], .035, 3, "beam", TAR, cap=False)
    e = unit3((b_ - a) * [1, 0, 1])
    o = np.cross(e, (0, 1.0, 0))
    m = int(np.linalg.norm(b_ - a) / 1.45)
    for i in range(1, m):
        p, h, w = at(i / m), r_l.uniform(.75, 1.05), .36
        q = o * r_l.uniform(.10, .45) + e * r_l.uniform(-.1, .1)
        f = [p - e * w + q - [0, h, 0], p + e * w + q - [0, h, 0], p + e * w - [0, .03, 0], p - e * w - [0, .03, 0]]
        for sg in (-1, 1):
            turn_to(props[chunk(p[2])], [v + o * sg * .012 for v in f], o * sg, "snow", (BLOOD, SAFFRON, MILK, JADE)[(i + k0) % 4], e)


n_p, mark_ = 0, {}
for z in np.arange(4150, 4800, 34.0):
    for s in (-1, 1):
        edge = near_lip(z)  # beside a jump the marks stand outside its width
        for u in ((s * 62, s * 66, s * 70) if edge else (s * 27, s * 32, s * 38, s * 45, s * 50, s * 58)):
            x = float(vc.centre(z)) + u
            if near_way(z, u, 9) or any((x - a) ** 2 + (z - b_) ** 2 < (r_ + 1) ** 2 for a, b_, r_ in busy):
                continue
            top = pole(z + r_l.uniform(-4, 4), u + r_l.uniform(-1.5, 1.5), r_l.uniform(8.6, 10.2) if edge else r_l.uniform(6.6, 8.2), n_p % 3 != 1, n_p % 2 == 0)
            if s in mark_ and top[2] - mark_[s][2] < 44:
                a, b_ = mark_[s] + [0, .1, 0], top + [0, .1, 0]
                low = min((a + (b_ - a) * t)[1] - gy(*(a + (b_ - a) * t)[[0, 2]]) - 1.7 * 4 * t * (1 - t) for t in (.25, .5, .75))
                if low > 3.4 and a[2] > 4540:  # cloths on cords only on the last stretch, the ones before have their own sight
                    line(a, b_, 1.7, n_p)
            mark_[s] = top
            n_p += 1
            break
say("the long way: props", sum(len(g.f) for g in props.values()), "lamps", len(LAMPS))
exec(compile((ROOT / "tools/slopes/dragon_mend.py").read_text(encoding="utf-8"), "dragon_mend.py", "exec"))
