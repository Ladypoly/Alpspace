"""The wreck of an old freighter: her hold is a tunnel riders go through, plates gone, lamps still trying; the engines tore off and lie on the left, the nose further down, a wing on the right is a ramp, her cargo is strewn between.
Run by moon_drop_dress.py. Hull places: SH(angle, out, s): angle 0 right, 90 up, 180 left; out metres outside the skin; s metres from her stern."""
rs = np.random.default_rng(91)
Z0s, Z1s = 687.0, 870.0
LSh = Z1s - Z0s
_zz = np.linspace(Z0s - 6, Z1s + 6, 60)
_uu = np.interp(_zz, [Z0s, 740, 820, Z1s], [-20.0, -21.6, -21.0, -17.2])
_yy = np.array([rimy(float(vc.centre(z)) + u, z) for z, u in zip(_zz, _uu)])
_pf = np.polyfit(_zz, _yy, 3)
SCX = lambda s: float(vc.centre(Z0s + s)) + float(np.interp(Z0s + s, _zz, _uu))
SCY = lambda s: float(np.polyval(_pf, Z0s + s))
W_, H_ = 12.2, 14.6


def SH(a, out, s):
    """The skin: a barrel with flat flanks."""
    t = math.radians(a)
    c, q = math.cos(t), math.sin(t)
    n = 2.7
    k = (abs(c) ** n + abs(q) ** n) ** (-1 / n)
    return np.array([SCX(s) + (W_ + out) * k * c, SCY(s) + (H_ + out if q > 0 else 6.0 + out) * k * q, Z0s + s])


mid_ = lambda s: np.array([SCX(s), SCY(s) + 5, Z0s + s])
ANG = np.array([-20, 0, 14, 28, 42, 56, 70, 83, 97, 110, 124, 138, 152, 166, 180, 200.0])
ST = np.linspace(0, LSh, 34)  # a frame every 5.5 m
HOLES = [(5, 7, 1.5), (9, 4, 1.3), (12, 10, 1.7), (16, 6, 1.4), (18, 11, 1.4), (21, 4, 1.8), (24, 8, 2.0), (27, 11, 1.5), (29, 5, 2.0)]  # frame, sector, size
gone = np.zeros((len(ST) - 1, len(ANG) - 1), bool)
for i in range(gone.shape[0]):
    for j in range(gone.shape[1]):
        d = min(math.hypot(i + .5 - a, (j + .5 - b)) - c for a, b, c in HOLES)
        end = min(i, gone.shape[0] - 1 - i)
        gone[i, j] = d < 0 or (end < 3 and rs.random() < (.62, .34, .14)[end] and j > 1)
for i in range(gone.shape[0]):
    a, b = ST[i], ST[i + 1]
    g, w = props[chunk(Z0s + (a + b) / 2)], walls[chunk(Z0s + (a + b) / 2)]
    for j in range(gone.shape[1]):
        t0, t1 = ANG[j], ANG[j + 1]
        q = [SH(t0, 0, a), SH(t0, 0, b), SH(t1, 0, b), SH(t1, 0, a)]
        c = np.mean(q, 0)
        o = norm((c - mid_((a + b) / 2)) * [1, 1, 0])
        if gone[i, j]:
            nb = [(i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)]
            for k, (p0, p1, bend) in enumerate(((q[0], q[3], 1), (q[1], q[2], -1), (q[0], q[1], 0), (q[3], q[2], 0))):  # torn plating curls outwards round the hole
                x, y = nb[k]
                if not (0 <= x < gone.shape[0] and 0 <= y < gone.shape[1]) or gone[x, y]:
                    continue
                into = norm(c - (p0 + p1) / 2)
                n = 4
                for e in range(n):
                    u0, u1 = p0 + (p1 - p0) * e / n, p0 + (p1 - p0) * (e + 1) / n
                    tip = (u0 + u1) / 2 + into * rs.uniform(.3, 1.5) + o * rs.uniform(-.2, 1.3) + (p1 - p0) * rs.uniform(-.06, .06)
                    plate_(g, [u0, u1, tip], o, "hull", (.42, .38, .36), scale=.5, both=True)
            continue
        tone = np.array((.96, .97, 1.0)) * rs.uniform(.78, 1.04)
        plate_(g, [p + o * .22 for p in q], o, "hull", tuple(tone), q[1] - q[0], .5, (i * .17 + j * .31, (j * .5) % 1))
        plate_(g, q, -o, "inner", (.92, .92, .95), q[1] - q[0], .62, (i * .69, 0))
        w.poly(q, "stone"), w.poly(q[::-1], "stone")
        if 3 <= j <= 11 and (i * 5 + j * 3) % 11 == 0:  # housings on her back
            M = np.stack([norm(q[3] - q[0]), o, norm(np.cross(norm(q[3] - q[0]), o))], 1)
            g.box(c + o * .55, (1.7, .8, 2.6), "machine", GREY, M, 0, i + j)
for i, s in enumerate(ST):  # frames: a web and its inner flange; every third one heavier
    g = props[chunk(Z0s + s)]
    big = i % 3 == 0
    d, wd = (.75, .5) if big else (.42, .28)
    a = np.linspace(-14, 194, 15)
    lo, hi = 0, len(a) - 1
    if i in (0, 1, 2, len(ST) - 1, len(ST) - 2, len(ST) - 3):  # broken ones at both ends
        lo, hi = int(rs.integers(0, 3)), int(rs.integers(8, 14))
    for t0, t1 in zip(a[lo:hi], a[lo + 1:hi + 1]):
        o0, o1, i0, i1 = SH(t0, 0, s), SH(t1, 0, s), SH(t0, -d, s), SH(t1, -d, s)
        for z in (-1, 1):
            plate_(g, [o0 + [0, 0, z * .05], o1 + [0, 0, z * .05], i1 + [0, 0, z * .05], i0 + [0, 0, z * .05]], (0, 0, z), "machine", (.80, .52, .30) if big else GREY, i1 - i0)
        m = norm(mid_(s) - (i0 + i1) / 2)
        plate_(g, [i0 - [0, 0, wd / 2], i1 - [0, 0, wd / 2], i1 + [0, 0, wd / 2], i0 + [0, 0, wd / 2]], m, "steel", (.86, .44, .16) if big else PALE, i1 - i0)
for t in (24, 48, 132, 156):  # stringers from end to end, a duct and pipes under the roof
    for a, b in zip(ST[1:-2], ST[2:-1]):
        props[chunk(Z0s + a)].beam(SH(t, -.35, a), SH(t, -.35, b), .22, .30, "steel", GREY, up=norm(SH(t, 1, a) - SH(t, 0, a)), bevel=0)
for t, rad, col, a0, b0 in ((76, .42, (.75, .76, .78), 8, 150), (104, .30, (.80, .40, .14), 14, 172), (111, .16, (.30, .45, .62), 4, 120), (66, .16, (.72, .62, .25), 40, 176)):
    pts = [SH(t, -1.1, s) for s in np.arange(a0, b0, 5.55)]
    for k in sorted({chunk(p[2]) for p in pts}):
        part = [i for i, p in enumerate(pts) if chunk(p[2]) == k]
        seg = pts[part[0]:part[-1] + 2]
        if len(seg) > 1:
            props[k].tube(seg, rad, 7, "steel", col)
    for p in pts[::3]:
        props[chunk(p[2])].lathe([(rad * 1.5, -.12), (rad * 1.5, .12)], p, 8, "steel", DARK, frame((0, 1, 0), (0, 0, 1)))
for k in range(26):  # cables that came loose
    s = rs.uniform(6, LSh - 8)
    a, b = SH(rs.uniform(50, 130), -1.0, s), SH(rs.uniform(50, 130), -1.0, s + rs.uniform(3, 11))
    t = np.linspace(0, 1, 8)[:, None]
    sag = rs.uniform(.6, 3.0)
    if k % 3 == 0:  # an end that hangs free
        b = a + [rs.uniform(-.6, .6), -rs.uniform(2.2, 5.0), rs.uniform(-.8, .8)]
        sag = 0
    c = a + (b - a) * t - np.array([0, sag, 0]) * (4 * t * (1 - t))
    c[:, 1] = np.maximum(c[:, 1], SCY(s) + 6.0)
    props[chunk(a[2])].tube(c, rs.uniform(.035, .08), 4, "steel", ((.10, .10, .12), (.70, .28, .08), (.16, .30, .48))[k % 3], cap=False)
    if k % 3 == 0:
        halo(c[-1], 1.1, (.6, .8, 1), .25)
for k, s in enumerate(np.arange(9, LSh - 6, 11.1)):  # lamps: some steady, some broken
    for t in (62, 118) if k % 2 else (90,):
        p = SH(t, -1.0, s)
        g = props[chunk(p[2])]
        o = norm(mid_(s) - p)
        x = np.array([0, 0, 1.0])
        y = np.cross(o, x)
        f = [p + x * e * 1.1 + y * q * .28 + o * .1 for e, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        n = np.cross(f[1] - f[0], f[2] - f[0])
        bad = k % 3 == 1
        g.face(f if n @ o > 0 else f[::-1], [LIT[2]] * 4, (1, .85, .6) if not bad else (.7, .32, .2))
        g.box(p - o * .05, (2.6, .8, .25), "steel", DARK, np.stack([x, y, np.cross(x, y)], 1), 0)
        halo(p + o * .4, 5.2, WARM if not bad else (1, .35, .15), .25 if bad else 0)
        if not bad:
            LAMPS.append([*(p + o * 1.5).round(2).tolist(), 24, 26, 2])
SUN_ = np.array([-.5505, .4204, .7206])
_turns = json.loads((ROOT / ("output/long_moon/bend.json" if __import__("os").environ.get("MOON_OUT") else "Assets/Alpspace/Moon/bend.json")).read_text())["turns"]


def sun_at(z):
    """Where the sun stands as seen from the straight model: the finished run has turned there."""
    h = math.radians(sum(t[2] * (.5 + .5 * math.tanh(.7979 * (z - t[0]) / t[1])) for t in _turns))
    return np.array([math.cos(h) * SUN_[0] - math.sin(h) * SUN_[2], SUN_[1], math.sin(h) * SUN_[0] + math.cos(h) * SUN_[2]])


for i, j, c in HOLES:  # the sun falls in through the holes
    p = SH(float(np.interp(j, range(len(ANG)), ANG)), 0, ST[min(i, len(ST) - 1)])
    if (p - mid_(ST[i])) @ sun_at(p[2]) > 0:
        ray(p, p - sun_at(p[2]) * 19, c * 1.5, c * 1.9, (.62, .58, .52))
CAVES.append((Z0s, Z1s, line_u([(600, -20), (690, -20), (740, -21.6), (820, -21), (866, -17.5), (950, -14)]), 13))


def crate(z, u, up=0.0, yaw=0.0, pitch=None, roll=0.0, col=(.80, .20, .12), L=8.0, open_=False, solid_=True):
    """A cargo box, 2.6 m square: folded walls, corner posts and castings, doors with bolts."""
    p = X3(z, u, up)
    g, w = props[chunk(z)], walls[chunk(z)]
    if pitch is None:
        a, b = X3(z + 3, u), X3(z - 3, u)
        pitch = math.degrees(math.atan2(b[1] - a[1], 6))
    f = rot_y(yaw) @ np.array([0, -math.sin(math.radians(pitch)), math.cos(math.radians(pitch))])
    R = frame(f)
    c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    R = R @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
    Q = lambda *q: p + R @ np.array(q, float)
    h, k = 1.3, L / 2
    y0 = 1.15
    for x in (-1, 1):
        plate_(g, [Q(x * h, y0 - h, -k), Q(x * h, y0 - h, k), Q(x * h, y0 + h, k), Q(x * h, y0 + h, -k)], R[:, 0] * x, "crate", col, R[:, 2], .77, (z * .13, 0))
        plate_(g, [Q(-h, y0 + x * h, -k), Q(h, y0 + x * h, -k), Q(h, y0 + x * h, k), Q(-h, y0 + x * h, k)], R[:, 1] * x, "crate", tuple(np.array(col) * .9), R[:, 2], .77)
    e = [Q(-h, y0 - h, k), Q(h, y0 - h, k), Q(h, y0 + h, k), Q(-h, y0 + h, k)]
    pic(g, e, R[:, 2], 0, 256, 1, col)
    e = [Q(-h, y0 - h, -k), Q(h, y0 - h, -k), Q(h, y0 + h, -k), Q(-h, y0 + h, -k)]
    if open_:
        plate_(g, [q + R[:, 2] * 1.2 for q in e], -R[:, 2], "steel", (.05, .05, .06))
        for x in (-1, 1):
            d = [Q(x * h, y0 - h, -k), Q(x * (h + .9), y0 - h, -k - .95), Q(x * (h + .9), y0 + h, -k - .95), Q(x * h, y0 + h, -k)]
            plate_(g, d, -R[:, 2], "crate", col, both=True)
    else:
        pic(g, e, -R[:, 2], 0, 256, 1, col)
    for x in (-1, 1):
        for y in (-1, 1):
            g.beam(Q(x * h, y0 + y * h, -k), Q(x * h, y0 + y * h, k), .16, .16, "steel", tuple(np.array(col) * .8), up=R[:, 1], bevel=0)
            for q in (-k, k):
                g.box(Q(x * h, y0 + y * h, q), (.26, .26, .26), "steel", GREY, R, 0)
        for q in (-k, k):
            g.beam(Q(x * h, y0 - h, q), Q(x * h, y0 + h, q), .15, .15, "steel", tuple(np.array(col) * .8), up=R[:, 2], bevel=0)
    if solid_:
        w.box(Q(0, y0, 0), (2.7, 2.7, L + .2), "stone", (1, 1, 1), R, 0)
    if abs(roll) < 12 and up < 4:
        g.soft_slab(Q(0, y0 + h, 0), (2.7, .32, L), R, (2, 5), .16, seed=int(z))
    busy.append((p[0], p[2], 6))


TINTS = [(.82, .20, .12), (.16, .42, .62), (.90, .62, .12), (.24, .50, .34), (.86, .86, .88), (.62, .26, .46)]
for k, (z, u, up, yw, ro, L, op) in enumerate(((694, -5.4, -.3, 6, 4, 8, 0), (706, -5.8, -.5, -6, -7, 8, 1), (738, -4.8, -.4, 7, 0, 8, 0), (739, -4.2, 2.3, 24, 3, 6, 0), (772, -4.3, -.5, -11, 6, 8, 0), (803, -5.6, -.4, 12, -5, 6, 1), (690, 13.0, -.4, -14, 5, 8, 0), (827, -5.4, -.6, 5, 11, 8, 0),
                                                (700, 42, -.5, 40, 8, 8, 0), (716, 45, -.3, -30, -4, 8, 1), (745, 48, -.6, 70, 12, 8, 0), (668, -44, -.4, 55, 3, 6, 0), (858, 58, -.5, 20, -6, 8, 0), (884, -46, -.5, -35, 9, 8, 0), (735, 44, -.3, 15, 2, 6, 0), (836, -45, -.4, 80, 4, 8, 0))):
    crate(z, u, up, yw, None, ro, TINTS[k % 6], L, bool(op))


# her spine: a tail fin torn at the top, a bridge tower that leans, masts, a boom with a hook; that is what one sees from far
def fin_(s0, s1, high, back, a=90, thick=.7, seed=0):
    r = np.random.default_rng(seed)
    n, m = 7, 6
    P = np.zeros((n, m, 3))
    for i, t in enumerate(np.linspace(0, 1, n)):
        for j, q in enumerate(np.linspace(0, 1, m)):
            s = s0 + (s1 - s0) * (q * (1 - .45 * t)) + back * t
            P[i, j] = SH(a, -.3, s) + np.array([.10 * high * t, high * t + (r.uniform(-1.6, .8) if i == n - 1 else 0), 0])
    c_ = 0
    for i in range(n - 1):
        for j in range(m - 1):
            if i == n - 2 and r.random() < .45:
                continue
            w_ = thick * (1 - .7 * i / n)
            f = [P[i, j], P[i, j + 1], P[i + 1, j + 1], P[i + 1, j]]
            g = props[chunk(np.mean(f, 0)[2])]
            tone = (.84, .20, .13) if i == 3 else tuple(np.array((.92, .92, .96)) * r.uniform(.8, 1))
            for sd in (-1, 1):
                plate_(g, [q + [sd * w_, 0, 0] for q in f], (sd, 0, 0), "hull", tone, f[1] - f[0], .5, (i * .3 + j * .1, 0))
    for j in (0, m - 1):
        for i in range(n - 1):
            props[chunk(P[i, j][2])].beam(P[i, j], P[i + 1, j], thick * 1.5, .35, "steel", (.62, .42, .30), bevel=0)
    for j in range(m):  # bare ribs above the tear
        if r.random() < .8:
            props[chunk(P[-1, j][2])].beam(P[-2, j], P[-1, j] + [r.uniform(-.4, .6), r.uniform(.6, 2.6), r.uniform(-.5, .5)], .2, .3, "steel", (.70, .42, .24), bevel=0)


fin_(6, 34, 15.0, -7.0, seed=4)
fin_(10, 28, 8.5, -6.0, a=142, thick=.5, seed=5)
fin_(10, 28, 7.0, -6.0, a=34, thick=.5, seed=6)
c = SH(96, 1.6, 128)  # the bridge
R = rot_y(-6) @ frame([0, 0, 1], [.16, 1, .05])
g = props[chunk(c[2])]
g.box(c + R @ np.array([0, 1.2, 0]), (8.5, 4.2, 12), "hull", (.90, .90, .94), R, .4, 3)
g.box(c + R @ np.array([0, 4.9, 1.2]), (7.0, 3.4, 8), "hull", (.95, .95, .98), R, .4, 4)
for k in range(5):
    x = (k - 2) * 1.32
    q = [c + R @ np.array([x + a * .58, 5.2 + b * .72, 5.24]) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    pic(g, q, R[:, 2], 850, 942, 0, (1, .84, .60) if k != 1 else (.08, .10, .14))
    for sd in (-1, 1):
        q = [c + R @ np.array([sd * 3.54, 5.2 + b * .72, -1.6 + k * 1.4 + a * .55]) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        pic(g, q, R[:, 0] * sd, 850, 942, 0, (1, .84, .60) if (k + sd) % 3 else (.08, .10, .14))
for k, (x, y, z, h) in enumerate(((-2, 6.6, -1, 9), (1.8, 6.6, 0, 6.5), (0, 6.6, 3, 4))):
    p = c + R @ np.array([x, y, z])
    e = p + R @ np.array([k * .4, h, -.5 * k])
    truss(g, p, e, .7, tint=(.86, .22, .14) if k == 0 else PALE, r=.06)
    bulb(e, .2, REDL, 3.0, .5, seed=k * .3)
g.lathe([(0, .1), (1.6, .35), (2.6, 1.0), (2.65, .95), (1.6, .2), (0, -.1)], c + R @ np.array([2.2, 8.2, -3]), 16, "hull", PALE, frame([.3, -.6, .5], [.5, .7, .6]))
b0, b1 = SH(80, 1.0, 58), SH(80, 1.0, 58) + np.array([15.0, 11.0, 12.0])  # a crane boom, its hook still swinging over the snow
truss(props[chunk(b0[2])], b0, b1, 1.3, tint=(.95, .66, .12), r=.09)
props[chunk(b1[2])].tube([b1, b1 - [0, 9, 0]], .05, 4, "steel", DARK)
props[chunk(b1[2])].box(b1 - [0, 9.5, 0], (.9, 1.2, .5), "steel", (.95, .66, .12), None, .1)


# ---- the wing: a ramp -----------------------------------------------------------------------
d = deck["wing"]
slab(d, .55, strip="hull", side="hull", tint=(.98, .98, 1.0), edge=(.8, .8, .84), step=4.0, under="hull")
wz = np.arange(d["z0"] + 6, d["z1"], 8.0)
we = lambda z, q: np.array([float(vc.centre(z)) + float(d["u"](z)) + q * d["w"], float(d["y"](z)), z])
for k, z in enumerate(wz):  # her ribs reach out over the edges; where the skin is gone they are bare
    g = props[chunk(z)]
    for s in (-1, 1):
        g.beam(we(z, s) - [0, .35, 0], we(z, s * (1.10 + .10 * (k % 3))) - [0, .35, 0], .3, .5, "machine", GREY, bevel=0)
    g.beam(we(z, -1) - [0, .75, 0], we(z, 1) - [0, .75, 0], .34, .55, "machine", (.75, .5, .32), bevel=0)
    y = rimy(*we(z, 0)[[0, 2]])
    if we(z, 0)[1] - y > 2.2:
        for s in (-.55, .55):  # she lies on what broke under her
            p = we(z, s)
            g.tube([[p[0] + s, rimy(p[0], z) - .6, z + .8], p - [0, .8, 0]], .22, 6, "steel", (.7, .4, .2))
for s in (-1, 1):  # a bright edge so that one sees where she ends
    for z in np.arange(d["z0"] + 3, d["z1"], 6.0):
        halo(we(z, s) + [0, 1.5, 0], .8, AMBER if s > 0 else CYAN, .75, (z - d["z0"]) / 114 % 1)
g = props[chunk(d["z1"] - 1)]
tip = [we(d["z1"], -1), we(d["z1"], 1), we(d["z1"], 1) - [0, .55, 0], we(d["z1"], -1) - [0, .55, 0]]
for k in range(12):
    p0, p1 = tip[0] + (tip[1] - tip[0]) * k / 12, tip[0] + (tip[1] - tip[0]) * (k + 1) / 12
    plate_(g, [p0 - [0, .1, 0], p1 - [0, .1, 0], (p0 + p1) / 2 + [rs.uniform(-.3, .3), -rs.uniform(.2, .9), rs.uniform(.3, 1.3)]], (0, 0, 1), "hull", (.5, .46, .44), both=True)


# ---- engines -------------------------------------------------------------------------------------
def bell(c, R, s=1.0, hot=False):
    """An engine: a bell cooled by ribs, its throat, pump and plumbing. It points along R's -y."""
    g = props[chunk(c[2])]
    c = np.asarray(c, float)
    prof = [(.46, .0), (.62, -.5), (1.05, -1.4), (1.55, -2.6), (1.95, -4.0), (2.15, -5.3)]
    g.lathe([(a * s, b * s) for a, b in prof[::-1]], c, 20, "machine", (.60, .46, .38), R)
    ins = [((a - .10) * s, b * s) for a, b in prof]
    n = 20
    for (r0, y0), (r1, y1) in zip(ins[:-1], ins[1:]):  # inside: soot
        for k in range(n):
            a, b = k / n * 2 * np.pi, (k + 1) / n * 2 * np.pi
            f = [c + R @ np.array([math.cos(t) * q, y, math.sin(t) * q]) for t, q, y in ((a, r0, y0), (b, r0, y0), (b, r1, y1), (a, r1, y1))]
            m = np.mean(f, 0)
            plate_(g, f, (c + R @ np.array([0, (y0 + y1) / 2, 0])) - m, "steel", (.10, .085, .08))
    for a, b in prof[1:]:
        ring_beam(g, c + R @ np.array([0, b * s, 0]), R @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.0]]), a * s + .05, .16 * s, .16 * s, 16, strip="steel", tint=(.62, .40, .28))
    g.lathe([(.46 * s, 0), (.75 * s, .35 * s), (.75 * s, 1.0 * s), (.4 * s, 1.4 * s), (.3 * s, 2.1 * s)], c, 12, "machine", PALE, R)
    for k in range(3):
        a = k * 2.1
        d_ = np.array([math.cos(a), 0, math.sin(a)])
        pts = [c + R @ (d_ * 1.0 * s + [0, 1.6 * s, 0]), c + R @ (d_ * 1.35 * s + [0, .4 * s, 0]), c + R @ (d_ * 1.5 * s + [0, -1.2 * s, 0]), c + R @ (d_ * 1.30 * s + [0, -1.7 * s, 0])]
        g.tube(pts, .13 * s, 6, "steel", (.80, .62, .30))
    if hot:
        halo(c + R @ np.array([0, -2.2 * s, 0]), 4.5 * s, (.9, .22, .06), .25)


ec = X3(676, -47, 3.6)
ER = frame(norm([.55, .22, -.80]), norm([.25, .95, .1]))  # its bells point along -y of EB
EB = np.stack([ER[:, 0], -ER[:, 2], ER[:, 1]], 1)
if np.linalg.det(EB) < 0:
    EB[:, 0] *= -1
g = props[chunk(ec[2])]
ring_beam(g, ec, np.stack([EB[:, 0], EB[:, 2] * np.sign(np.linalg.det(np.stack([EB[:, 0], EB[:, 2], EB[:, 1]], 1))), EB[:, 1]], 1), 6.0, .9, 2.2, 20, strip="hull", tint=(.8, .8, .84), scale=.6)
g.lathe([(0, 0), (5.7, .1), (5.7, 1.4), (4.8, 3.4), (3.6, 5.6), (3.4, 5.6)], ec, 20, "hull", (.74, .74, .78), EB)
for x, z in ((-2.6, -2.6), (2.6, -2.6), (2.6, 2.6), (-2.6, 2.6)):
    bell(ec + EB @ np.array([x, -1.3, z]), EB, 1.05, x > 0 and z < 0)
for k in range(9):  # what held her: broken girders, tanks in gold foil
    a = k * .7
    b0 = ec + EB @ np.array([math.cos(a) * 4.2, 3.6, math.sin(a) * 4.2])
    g.beam(b0, b0 + EB @ np.array([rs.uniform(-.8, .8), rs.uniform(1.4, 5.0), rs.uniform(-.8, .8)]), .26, .26, "steel", (.76, .42, .2), bevel=0)
for z, u, s in ((655, -47, 2.4), (690, -54, 1.8), (699, -45, 1.3)):
    p = X3(z, u, s * .62)
    n = [(math.sin(t) * s, -math.cos(t) * s) for t in np.linspace(.02, np.pi - .02, 9)]
    props[chunk(z)].lathe(n, p, 14, "foil", (1, .95, .85), frame((.3, .2, 1), (.4, 1, 0)))
    ring_beam(props[chunk(z)], p, frame((.3, 1, .2)), s * 1.02, .14, .2, 14, strip="steel", tint=GREY)
walls[chunk(ec[2])].box(ec, (13, 10, 13), "stone", (1, 1, 1), EB, 0)
busy.append((ec[0], ec[2], 12))
LAMPS.append([*(ec + EB @ np.array([2.6, -6, -2.6])).round(2).tolist(), 14, 14, 2])

# ---- her nose, further down on the left: cockpit panes, one still lit -----------------------------------------
nc = X3(905, -46, 2.8)
NR = frame(norm([.45, -.42, .8]), norm([.25, 1, .1]))
g = props[chunk(nc[2])]
prof = [(7.4, -9.0), (7.4, -4.5), (6.9, -1.5), (5.8, 1.6), (4.1, 4.4), (2.1, 6.4), (.4, 7.2)]
n = 18
P_ = lambda r, y, a: nc + NR @ np.array([math.cos(a) * r, math.sin(a) * r * .86, y])
for i, ((r0, y0), (r1, y1)) in enumerate(zip(prof[:-1], prof[1:])):
    for k in range(n):
        a, b = k / n * 2 * np.pi, (k + 1) / n * 2 * np.pi
        f = [P_(r0, y0, a), P_(r0, y0, b), P_(r1, y1, b), P_(r1, y1, a)]
        m = np.mean(f, 0)
        o = m - (nc + NR @ np.array([0, 0, (y0 + y1) / 2 - 1.5]))
        if i == 0 and rs.random() < .30:
            continue
        up_ = math.sin((a + b) / 2)
        if i in (3, 4) and .35 < up_:
            pic(g, [m + (v - m) * .82 + norm(o) * .05 for v in f], o, 850, 942, 0, (1, .86, .66) if (k + i) % 3 else (.10, .14, .20))
        plate_(g, f, o, "hull", (.92, .92, .96) if i != 2 else (.80, .22, .14), f[1] - f[0], .5, (k * .2, i * .3))
        plate_(g, [v - norm(o) * .08 for v in f], -o, "inner", (.7, .7, .74), f[1] - f[0], .6)
for k in range(n):
    if k % 2:
        a = k / n * 2 * np.pi
        g.beam(P_(7.2, -9.2, a), P_(7.0, -9.2 - rs.uniform(.8, 3.5), a + .06), .24, .3, "steel", (.75, .42, .2), bevel=0)
ring_beam(g, nc + NR @ np.array([0, 0, -8.6]), NR @ np.diag([1, .86, 1]), 7.1, .5, .5, 18, strip="steel", tint=(.8, .45, .2))
walls[chunk(nc[2])].box(nc - [0, .5, 1], (13, 11, 14), "stone", (1, 1, 1), NR, 0)
busy.append((nc[0], nc[2], 13))
bulb(nc + NR @ np.array([0, 5.2, 2.2]), .22, REDL, 3.2, .5)
for k in range(34):  # scraps in the snow between her and where she struck
    z, u = rs.uniform(645, 930), rs.choice([-1, 1]) * rs.uniform(36, 60)
    p = X3(z, u, rs.uniform(-.1, .25))
    R = frame(rs.normal(size=3), rs.normal(size=3))
    s = rs.uniform(.6, 2.2)
    q = [p + R @ np.array([x * s, y * s * .6, rs.uniform(-.15, .15)]) for x, y in ((-1, -1), (1, -.8), (.8, 1), (-.7, .9))]
    plate_(props[chunk(z)], q, (0, 1, 0), "hull", tuple(np.array(PALE) * rs.uniform(.5, .95)), scale=.5, both=True)
