"""The long middle of Moon Drop: the string of craters, the digger, the lift to the planet, the floating rocks, the shadow, the sunflowers, the bob run and the cheese.
Run by moon_drop_dress.py after the base, in the same names. The story it tells stands in output/long_moon/plan.md: a little robot carries a fir tree down to Edelweiss, and riders follow its tracks."""
from meshkit import STRIP  # noqa: E402
r_m = np.random.default_rng(311)
cz_ = lambda z: float(vc.centre(z))
way_gap = lambda z, u: min(abs(u - float(f(z))) for f in WAYS)
GOLD, RIND, LEAF, HAZ = (.98, .70, .20), (.86, .50, .14), (.16, .40, .17), (.95, .66, .12)
snowy = lambda q: rimy(q[0], q[2])
u_of = lambda p: float(p[0]) - cz_(p[2])


def room_(what, z, u, need):
    """Tells of anything that stands in somebody's line."""
    g = min(way_gap(z + e, u) for e in (-need * .7, 0, need * .7))
    if g < need:
        print("TOO CLOSE", what, z, u, "gap", round(g, 1), "wanted", need)
    return g >= need


def skin(P, strip, tint=(1, 1, 1), want=(0, 1, 0), scale=.5, tints=None, collide=False):
    """A surface shaded as one: a net of points, its picture runs on over every fold. want: where it looks, or a function of a face's middle. tints: a colour for each point."""
    P = np.asarray(P, float)
    n, m = P.shape[:2]
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).max(1))])
    t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2).max(0))])
    fold = lambda a: 1 - abs((a % 2) - 1)
    uv = lambda i, j: (s[i] * scale / 4, (STRIP[strip] + .02 + fold(t[j] * scale / 2) * .96) / 8)
    sheets = {}
    for i in range(n - 1):
        for j in range(m - 1):
            ij = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            ij = [a for k, a in enumerate(ij) if np.linalg.norm(P[a] - P[ij[k - 1]]) > 2e-3]
            if len(ij) < 3:
                continue
            q = np.array([P[a] for a in ij])
            nn = np.cross(q[1] - q[0], q[2] - q[0]) + (np.cross(q[2] - q[0], q[3] - q[0]) if len(q) > 3 else 0)
            if np.linalg.norm(nn) < 1e-7:
                continue
            o = want(q.mean(0)) if callable(want) else np.asarray(want, float)
            if nn @ o < 0:
                ij, q = ij[::-1], q[::-1]
            c = chunk(q[:, 2].mean())
            g = props[c]
            sh = sheets.setdefault(c, g.chart())
            g.face(q, [uv(*a) for a in ij], tint if tints is None else tuple(tuple(tints[a]) for a in ij))
            g.light[len(g.f) - 1] = (sh, [(float(s[a]), float(t[b])) for a, b in ij])
            if collide:
                walls[c].poly(q, "stone")


def blob(c, R, rows, strip, tint, power=4.0, sides=16, scale=1.0):
    """A rounded box: loops (half width, half length, height) one over the other, closed at both ends."""
    c = np.asarray(c, float)
    a = np.linspace(0, 2 * np.pi, sides + 1)
    k = (np.abs(np.cos(a)) ** power + np.abs(np.sin(a)) ** power) ** (-1 / power)
    rows = [(.001, .001, rows[0][2])] + list(rows) + [(.001, .001, rows[-1][2])]
    P = np.array([[c + R @ np.array([math.cos(t) * q * w, y, math.sin(t) * q * l]) for t, q in zip(a, k)] for w, l, y in rows])
    mid = P.reshape(-1, 3).mean(0)
    top, low = P[-1, 0], P[0, 0]
    up = R[:, 1]
    skin(P, strip, tint, lambda m: up if (m - top) @ up > -1e-4 else -up if (m - low) @ up < 1e-4 else (m - mid) - up * ((m - mid) @ up) * .5, scale)


def turned_(prof, c, R, strip, tint, sides=18, scale=.6, tints=None):
    """A turned shape, shaded round. prof: (radius, height) from bottom to top; the outside is on the right of the line."""
    c = np.asarray(c, float)
    a = np.linspace(0, 2 * np.pi, sides + 1)
    P = np.array([[c + R @ np.array([math.cos(t) * max(r, .001), y, math.sin(t) * max(r, .001)]) for t in a] for r, y in prof])
    dr = np.gradient(np.array(prof, float), axis=0)
    for i in range(len(prof) - 1):
        d = np.array(prof[i + 1], float) - prof[i]
        yb = (prof[i][1] + prof[i + 1][1]) / 2

        def want(m, d=d, yb=yb):
            e = R.T @ (m - c)
            o = norm([e[0], 0, e[2]])
            return R @ (o * d[1] - np.array([0, d[0], 0]))
        skin(P[i:i + 2], strip, tint, want, scale) if tints is None else skin(P[i:i + 2], strip, tint, want, scale, np.broadcast_to(np.array(tints[i:i + 2])[:, None], (2, sides + 1, 3)))


def rope(a, b, sag, r=.05, tint=DARK, n=12, sides=5):
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.linspace(0, 1, n)[:, None]
    p = a + (b - a) * t - np.array([0, sag, 0]) * (4 * t * (1 - t))
    for i in sorted({chunk(q[2]) for q in p}):
        k = [j for j in range(n) if chunk(p[j][2]) == i]
        lo, hi = max(0, k[0]), min(k[-1] + 2, n)
        if hi - lo > 1:
            props[i].tube(p[lo:hi], r, sides, "steel", tint, cap=False)
    return p


def ground_frame(z, u, yaw):
    """Stands on the slope and looks along yaw (0 down the way, 90 right)."""
    a, b = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    f = X3(z + b * 1.5, u + a * 1.5) - X3(z - b * 1.5, u - a * 1.5)
    r = X3(z - a * 1.5, u + b * 1.5) - X3(z + a * 1.5, u - b * 1.5)
    return frame(f, norm(np.cross(f, r)))


# ==== the one we follow =====================================================================================
def robot(z, u, yaw, s=1.7, eye=True, lamps=9, look=(0, 0), up=0.0, tree=2.3, sled=False, solid_=True, R=None, seed=0):
    """A little carrier: two tracks, a round body, a lantern for a head with one big eye, and a fir tree in a pot on its back."""
    p = X3(z, u, up)
    R = ground_frame(z, u, yaw) if R is None else R
    g = props[chunk(p[2])]
    Q = lambda *q: p + R @ (np.array(q, float) * s)
    YL, WH, BK = (.96, .60, .12), (.93, .93, .95), (.16, .17, .19)
    if sled:  # the lid of its box, bent up in front
        t = np.linspace(-1.6, 1.9, 12)
        y = .06 + np.maximum(0, t - .9) ** 2 * .75
        for sd, w_ in ((1, 1.0), (-1, .98)):
            skin(np.array([[Q(x, b + (.05 if sd > 0 else -.02), a) for x in (-w_, 0, w_)] for a, b in zip(t, y)]), "crate", (.82, .20, .12), R[:, 1] * sd, .8)
        p = p + R[:, 1] * .16 * s
    for sx in (-1, 1):  # the tracks
        a = np.linspace(0, 2 * np.pi, 21)
        ring = lambda k, x: [Q(sx * x, .42 + math.sin(t) * .40 * k, np.clip(math.cos(t) * 3, -1, 1) * .56 + math.cos(t) * .40 * k) for t in a]
        P = np.array([ring(.90, .42), ring(1.0, .47), ring(1.0, .83), ring(.90, .88)])
        mid = lambda m, sx=sx: (m - Q(sx * .65, .42, 0)) - R[:, 0] * ((m - Q(sx * .65, .42, 0)) @ R[:, 0]) - R[:, 2] * np.clip((m - Q(0, 0, 0)) @ R[:, 2], -.56 * s, .56 * s)
        skin(P, "machine", BK, mid, .8)
        for x, o in ((.885, 1), (.415, -1)):
            skin(np.array([ring(.90, x), ring(.001, x)]), "steel", (.30, .31, .34), R[:, 0] * sx * o, .8)
        for k in range(20):  # its treads
            t = (k + .5) / 20 * 2 * np.pi
            c = Q(sx * .65, .42 + math.sin(t) * .41, np.clip(math.cos(t) * 3, -1, 1) * .56 + math.cos(t) * .41)
            o = R @ norm([0, math.sin(t), math.cos(t) if abs(math.cos(t) * 3) > 1 else 0])
            g.box(c, np.array([.40, .07, .06]) * s, "steel", BK, np.stack([R[:, 0], o, np.cross(R[:, 0], o)], 1), 0)
        for w in (-.56, 0, .56):
            turned_([(.24, 0), (.24, .03), (.10, .06), (0, .06)], Q(sx * .885, .42, w), R @ np.array([[0, sx, 0], [0, 0, 1], [1, 0, 0.0]]) * s * (1 if sx > 0 else 1), "steel", YL if w else WH, 12)
    blob(Q(0, 0, 0), R * s, [(.28, .44, .50), (.42, .60, .58), (.47, .66, .74), (.47, .66, 1.02), (.45, .64, 1.10)], "hull", YL, 4)
    blob(Q(0, 0, 0), R * s, [(.45, .64, 1.09), (.45, .63, 1.22), (.36, .53, 1.36), (.18, .30, 1.41)], "hull", WH, 4)
    f = [Q(x * .30, .80 + y * .16, .672) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    pic(g, f, R[:, 2], 256, 512, 1)
    n0, n1 = Q(0, 1.36, .22), Q(0, 1.74, .34)
    g.tube([n0, (n0 + n1) / 2 + R[:, 2] * .03 * s, n1], .075 * s, 8, "steel", (.4, .41, .44))
    hy, hp = math.radians(look[0]), math.radians(look[1])  # its head
    H = R @ np.array([[math.cos(hy), 0, math.sin(hy)], [0, 1, 0], [-math.sin(hy), 0, math.cos(hy)]]) @ np.array([[1, 0, 0], [0, math.cos(hp), math.sin(hp)], [0, -math.sin(hp), math.cos(hp)]])
    hc = n1 + H[:, 1] * .20 * s
    L_ = H @ np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0.0]]) * s  # turned about the way it looks
    L_[:, 0] *= -1
    turned_([(0, -.34), (.22, -.33), (.32, -.24), (.36, -.08), (.36, .20)], hc, L_, "hull", WH, 20)
    turned_([(.36, .20), (.40, .22), (.40, .32), (.33, .34), (.30, .26)], hc, L_, "steel", YL, 20)
    n = 16
    for k in range(n):  # the eye
        a, b = k * 2 * np.pi / n, (k + 1) * 2 * np.pi / n
        e = lambda t, r, d: hc + H @ (np.array([math.cos(t) * r, math.sin(t) * r, d]) * s)
        col = (.75, .95, 1.0) if eye else (.05, .06, .08)
        for tri, tn in (([e(a, .16, .29), e(b, .16, .29), e(0, 0, .31)], 1.0), ([e(a, .31, .265), e(b, .31, .265), e(b, .16, .29), e(a, .16, .29)], .55)):
            q = np.array(tri)
            q = q if np.cross(q[1] - q[0], q[2] - q[0]) @ H[:, 2] > 0 else q[::-1]
            if eye:
                g.face(q, [LIT[0]] * len(q), tuple(np.array(col) * tn))
            else:
                plate_(g, q, H[:, 2], "steel", col)
    lid = -.10 if eye else .16  # and its lid
    for k in range(6):
        a, b = np.pi * (.06 + .147 * k), np.pi * (.06 + .147 * (k + 1))
        e = lambda t, r, d: hc + H @ (np.array([math.cos(t) * r, math.sin(t) * r * (1 if eye else .55) - (0 if eye else .02), d]) * s)
        plate_(g, [e(a, .42, .20), e(b, .42, .20), e(b, .40, .46), e(a, .40, .46)], (e(a, 1, 0) + e(b, 1, 0)) / 2 - hc, "steel", YL, both=True)
    if eye:
        halo(hc + H[:, 2] * .42 * s, 1.9 * s, (.45, .85, 1.0))
        LAMPS.append([*(hc + H[:, 2] * 1.6 * s).round(2).tolist(), 9, 9 * s, 0])
    for sd in (-1, 1):  # ears, arms that hold the straps
        a = hc + H @ (np.array([sd * .37, .0, -.02]) * s)
        g.tube([a, a + H @ (np.array([sd * .10, .26, -.10]) * s)], .022 * s, 5, "steel", BK)
        turned_([(0, -.05), (.05, 0), (0, .05)], a + H @ (np.array([sd * .10, .28, -.10]) * s), H * s, "steel", (.9, .16, .08), 8)
        g.tube([Q(sd * .47, 1.02, .22), Q(sd * .66, .98, .10), Q(sd * .60, 1.22, -.28), Q(sd * .36, 1.52, -.52)], .05 * s, 6, "steel", (.4, .41, .44))
    g.box(Q(0, .98, -.76), np.array([.84, .08, .44]) * s, "planks", (.70, .46, .30), R, .02)  # the carrier
    for sd in (-1, 1):
        g.beam(Q(sd * .36, .98, -.60), Q(sd * .36, 1.75, -.60), .06 * s, .06 * s, "steel", WH, bevel=0)
    g.beam(Q(-.38, 1.72, -.60), Q(.38, 1.72, -.60), .06 * s, .06 * s, "steel", WH, bevel=0)
    turned_([(.20, 1.02), (.27, 1.38), (.30, 1.40), (.30, 1.46), (.24, 1.46), (0, 1.42)], Q(0, 0, -.78), R * s, "foil", (1, .95, .85), 14)
    if tree:
        spruce(Q(0, 1.44, -.78), tree * s, 200 + seed, lamps)
        if lamps > 3:
            LAMPS.append([*(Q(0, 2.2, -1.4)).round(2).tolist(), 8, 8 * s, 2])
    if solid_:
        walls[chunk(p[2])].box(Q(0, 1.2, -.1), np.array([1.9, 2.4, 2.4]) * s, "stone", (1, 1, 1), R, 0)
    busy.append((p[0], p[2], 2.5 * s))
    return p


# ---- before the new land: what the old sections tell of it ---------------------------------------------------
k = 0
for k in range(6):  # the glass hut's rack of little trees, one place empty
    p = X3(26 + (k - 2.5) * 1.5, 15.2, .0)
    g = props[chunk(p[2])]
    turned_([(.52, -.6), (.52, .55), (.60, .57), (.60, .68), (.44, .70), (0, .66)], p, np.eye(3), "hull", (.90, .22, .12) if k != 3 else PALE, 14)
    turned_([(.50, 2.95), (.56, 2.97), (.56, 3.08), (.20, 3.20), (0, 3.22)], p, np.eye(3), "hull", PALE, 14)
    for j in range(8):
        a, b = j * np.pi / 4, (j + 1) * np.pi / 4
        glass([p + [math.cos(t) * .50, y, math.sin(t) * .50] for t, y in ((a, .68), (b, .68), (b, 2.97), (a, 2.97))], (.6, .85, .95), .07)
    for a in (.4, 2.5, 4.6):
        g.tube([p + [math.cos(a) * .53, .68, math.sin(a) * .53], p + [math.cos(a) * .53, 2.97, math.sin(a) * .53]], .025, 4, "steel", PALE, cap=False)
    if k != 3:
        spruce(p + [0, .66, 0], 1.95, 400 + k, 3)
    else:
        bulb(p + [0, .78, 0], .07, (.3, 1, .5), 1.1, g=g)
busy.append((X3(26, 15.2)[0], 26, 5))
walls[chunk(26)].box(X3(26, 15.2, 1.6), (1.4, 3.6, 9.2), "stone", (1, 1, 1), None, 0)
lamp(26, 13.0, 4.5, 10, 12, 2)
room_("the open box", 846, 10, 6)
crate(846, 10, -.2, 196, None, 5, (.82, .20, .12), 6, True)  # the wreck: its box stands open, green light inside
q = X3(843.4, 10.5, 1.0)
halo(q, 4.2, (.18, .85, .38)), halo(q + [0, 0, 1.6], 2.6, (.18, .85, .38))
LAMPS.append([*(q + [0, .3, -1.2]).round(2).tolist(), 16, 12, 0])

# ==== 1420 to 1790, the string of craters ======================================================================
BOWLS = [c for c in vc.CRATERS if vc.CUT < c[0] < vc.CUT + 380 and abs(c[1]) < 40]
for k, (z, u, R_, deep, high) in enumerate(BOWLS):  # what struck here lies in the high outer rim of each: glass melted out of the ground, still warm
    sd = 1 if u > 0 else -1
    for j, (a, s_) in enumerate(((-.35, 2.6), (.10, 4.2), (.52, 2.0))):
        q, v = z + math.sin(a) * R_ * 1.12, u + sd * math.cos(a) * R_ * 1.12
        if way_gap(q, v) < 8 + s_:
            v = u + sd * (R_ * 1.12 + 5)
        if not room_("melted glass", q, v, 7):
            continue
        x = cz_(q) + v
        put_rock(("boulder_a", "boulder_b")[(j + k) % 2], x, rimy(x, q) - .3 * s_, q, r_m.uniform(0, 360), (s_, s_ * .9, s_), hard=True)
        spikes(X3(q - 1.2 * s_, v, -.3), (-sd * .3, 1, -.4), s_ * .85, 5, (1.0, .52, .16), 700 + k * 5 + j, .8)
        if j == 1:
            halo(X3(q - 1.4 * s_, v - sd * 1.0, s_ * .5), s_ * 1.3, (.85, .38, .10))
            LAMPS.append([*X3(q - 1.8 * s_, v - sd * 1.5, s_ * .7).round(2).tolist(), 14, 16, 2])
        busy.append((x, q, s_ * 1.4))
for z, u, n, s_ in ((1440, 56, 5, 2.4), (1512, 58, 6, 3.0), (1580, -58, 6, 2.8), (1700, 60, 6, 3.0), (1770, -56, 5, 2.4)):
    boulders(z, u, n, s_, 8.0, 5)
for z, u, k, kind, yw in ((1452, -112, 1.9, "tower", 40), (1508, 116, 2.2, "a", -90), (1602, -122, 2.3, "b", 80), (1716, 122, 2.0, "tower", 200), (1770, -118, 2.1, "a", 95), (1862, -112, 2.2, "b", 100), (2010, -116, 2.0, "tower", 10), (2120, 118, 2.2, "a", -90), (2190, -104, 1.8, "b", 90), (2300, 116, 2.3, "tower", 70), (2420, -116, 2.1, "a", 85),
                          (2520, 112, 2.0, "b", -80), (2650, -114, 2.3, "tower", 140), (2790, 126, 2.1, "a", -95), (2960, -118, 2.0, "b", 90), (3050, 112, 2.2, "tower", 20), (3200, -112, 2.4, "a", 90), (3330, 114, 2.0, "b", -90), (3480, -116, 1.9, "tower", 60), (3650, 118, 2.2, "a", -85), (3780, -112, 2.1, "b", 88), (3900, 116, 2.2, "tower", 160), (4030, -114, 2.0, "a", 92), (4150, 122, 2.3, "b", -90), (4300, -118, 2.1, "tower", 30), (4400, 120, 1.9, "a", -90)):  # teeth against the stars
    x, s_ = cz_(z) + u, 1 if u > 0 else -1
    if kind == "tower":
        put_rock("tower", x, rimy(x, z) - 1.5 * k, z, yw, (k * 1.15, k, k), hard=False)
        continue
    one, two = ("boulder_a", "boulder_b") if kind == "a" else ("boulder_b", "boulder_a")
    put_rock(one, x, rimy(x, z) - 1.6 * k, z, yw, (k * 4.2, k * 5.2, k * 3.6), hard=False)
    put_rock(two, x + s_ * 6 * k, rimy(x + s_ * 6 * k, z + 9 * k) - 1.2 * k, z + 9 * k, yw + 70, (k * 3.0, k * 3.2, k * 3.4), hard=False)
room_("robot on the rim", 1744, 47, 9)
x = cz_(1744) + 48.5
put_rock("boulder_b", x, rimy(x, 1745) - 1.6, 1745, 30, (6.2, 3.4, 6.2), hard=True)
robot(1744, 48.5, 215, 1.8, up=1.9, look=(35, 6), R=rot_y(215), seed=1)

# ==== 1790 to 2190, the digger ===================================================================================
d = deck["belt"]  # its conveyor lies in the snow with its lower end up: a high road
slab(d, .55, strip="snow", side="steel", tint=(1, 1, 1), edge=(.92, .52, .12), step=4.0, under="machine")
de = lambda d, z, q, up=0.0: np.array([cz_(z) + float(d["u"](z)) + q * d["w"], float(d["y"](z)) + up, float(z)])
for k, z in enumerate(np.arange(d["z0"] + 8, d["z1"] - 1, 4.0)):
    g = props[chunk(z)]
    for s in (-1, 1):
        a = de(d, z, s * 1.03, -.15)
        g.tube([a, a + [s * .9, .38, 0]], .16, 8, "steel", (.30, .31, .34))
        g.beam(a + [s * .9, .5, 0], a + [s * .9, -.7, 0], .14, .30, "steel", HAZ, bevel=0)
    if k % 4 == 1:
        y0 = min(snowy(de(d, z, q)) for q in (-.8, .8))
        if float(d["y"](z)) - y0 > 1.6:
            for s in (-1, 1):  # trestles
                t = de(d, z, s * .82, -.5)
                f0, f1 = t + [s * 1.6, 0, -1.6], t + [s * 1.6, 0, 1.6]
                f0[1], f1[1] = snowy(f0) - .6, snowy(f1) - .6
                g.beam(f0, t, .30, .30, "steel", HAZ, bevel=0), g.beam(f1, t, .30, .30, "steel", HAZ, bevel=0)
            g.beam(de(d, z, -.82, -.75), de(d, z, .82, -.75), .4, .5, "machine", GREY, bevel=0)
for s in (-1, 1):
    zz = np.arange(d["z0"] + 6, d["z1"] + .1, 4.0)
    for a, b in zip(zz[:-1], zz[1:]):
        props[chunk(a)].beam(de(d, a, s * 1.02, -.42), de(d, b, s * 1.02, -.42), .28, .55, "steel", HAZ, bevel=0)
    for z in np.arange(d["z0"] + 6, d["z1"], 8.0):
        halo(de(d, z, s, 1.2), .8, AMBER if s > 0 else CYAN, 0)
turned_([(.0, -9.6), (.85, -9.6), (.95, -9.4), (.95, 9.4), (.85, 9.6), (0, 9.6)], de(d, d["z1"] - .2, 0, -1.0), np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1.0]]), "machine", (.42, .43, .47), 20)

B0 = X3(1938, 67, 0)  # its body, on three crawlers
YT = max(rimy(B0[0] + a, B0[2] + b) for a in (-10, 0, 12) for b in (-14, 0, 14)) + 7.5


def crawler(z, u, yaw, L=17.0, w=4.6, h=4.2):
    """One foot of the giant: a track taller than a rider."""
    p, R = X3(z, u, -.35), ground_frame(z, u, yaw)
    g = props[chunk(z)]
    a = np.linspace(0, 2 * np.pi, 33)
    ring = lambda k, x: [p + R @ np.array([x, h / 2 + math.sin(t) * h / 2 * k, np.clip(math.cos(t) * 4, -1, 1) * (L - h) / 2 + math.cos(t) * h / 2 * k]) for t in a]
    mid = lambda m: (m - p - R[:, 1] * h / 2) - R[:, 0] * ((m - p) @ R[:, 0]) - R[:, 2] * np.clip((m - p) @ R[:, 2], -(L - h) / 2, (L - h) / 2)
    skin(np.array([ring(.96, -w / 2), ring(1, -w / 2 + .2), ring(1, w / 2 - .2), ring(.96, w / 2)]), "machine", (.34, .35, .38), mid, .6)
    for s in (-1, 1):
        skin(np.array([ring(.96, s * w / 2), ring(.70, s * w / 2)]), "steel", (.24, .25, .28), R[:, 0] * s, .5)
        skin(np.array([ring(.70, s * w / 2), ring(.70, s * (w / 2 - .5))]), "steel", (.15, .15, .17), lambda m: -mid(m), .5)
        skin(np.array([ring(.70, s * (w / 2 - .5)), ring(.001, s * (w / 2 - .5))]), "steel", (.20, .21, .23), R[:, 0] * s, .5)
        M = R @ np.array([[0, s, 0], [0, 0, 1], [1, 0, 0.0]])
        for q in np.linspace(-(L - h) / 2, (L - h) / 2, 5):
            turned_([(1.15, 0), (1.15, .45), (.55, .62), (0, .62)], p + R @ np.array([s * (w / 2 - .5), h / 2 - .35 * (abs(q) < 5), q]), M, "steel", (.95, .62, .14) if abs(q) > 5 else (.5, .5, .54), 14)
    per = 2 * (L - h) + np.pi * h
    n = int(per / 1.05)
    for k in range(n):  # shoes
        q = k / n * per
        if q < L - h:
            c, o = np.array([0, h, -(L - h) / 2 + q]), np.array([0, 1.0, 0])
        elif q < L - h + np.pi * h / 2:
            t = np.pi / 2 - (q - (L - h)) / (h / 2)
            c, o = np.array([0, h / 2 + math.sin(t) * h / 2, (L - h) / 2 + math.cos(t) * h / 2]), np.array([0, math.sin(t), math.cos(t)])
        elif q < 2 * (L - h) + np.pi * h / 2:
            continue  # under it, nobody sees them
        else:
            t = 1.5 * np.pi - (q - 2 * (L - h) - np.pi * h / 2) / (h / 2)
            c, o = np.array([0, h / 2 + math.sin(t) * h / 2, -(L - h) / 2 + math.cos(t) * h / 2]), np.array([0, math.sin(t), math.cos(t)])
        g.box(p + R @ (c + o * .10), (w + .5, .26, .72), "steel", (.42, .43, .47), R @ np.stack([[1, 0, 0], o, np.cross([1, 0, 0], o)], 1), 0)
    g.soft_slab(p + R @ np.array([0, h + .22, 0]), (w * .9, .55, (L - h) * .95), R, (3, 7), .3, seed=int(z))
    walls[chunk(z)].box(p + R @ np.array([0, h / 2, 0]), (w, h, L), "stone", (1, 1, 1), R, 0)
    busy.append((p[0], p[2], 10))
    return p + R[:, 1] * h


feet = [crawler(1922, 58, 4), crawler(1954, 58, -4), crawler(1938, 79, 0)]
g = props[chunk(1938)]
TOP0 = np.array([B0[0], YT, B0[2]])
for f in feet:  # legs up to the turntable
    for e in (-2.2, 2.2):
        g.beam(f + [0, .2, e], TOP0 + norm((f - TOP0) * [1, 0, 1]) * 6.0 + [0, .4, e * .6], 1.3, 1.6, "machine", (.92, .62, .16), bevel=0)
turned_([(8.2, 0), (9.2, .5), (9.2, 1.7), (8.4, 1.9), (8.4, 2.5), (7.4, 2.6), (0, 2.6)], TOP0, np.eye(3), "machine", (.80, .80, .84), 32)
W0 = X3(2060, 47, 0)  # the wheel's middle
W0[1] = max(snowy(W0 + [a, 0, b]) for a in (-2, 2) for b in (-10, 0, 10)) + 11.6
way_ = norm((W0 - TOP0) * [1, 0, 1])
RT = frame(way_)
Y1 = TOP0 + [0, 2.6, 0]
blob(Y1, RT, [(6.4, 9.5, 0), (6.6, 9.8, .4), (6.6, 9.8, 5.4), (6.1, 9.2, 6.0)], "hull", (.95, .62, .16), 8, 28, .5)
blob(Y1 + RT @ np.array([0, 6.0, -1.5]), RT, [(4.6, 6.4, 0), (4.6, 6.4, 3.4), (4.2, 6.0, 3.9)], "hull", PALE, 8, 28, .5)
for k in range(7):  # its windows
    for sd in (-1, 1):
        c = Y1 + RT @ np.array([sd * 4.63, 7.9, -6.6 + k * 1.7])
        pic(g, [c + RT @ np.array([0, y * .7, z * .62]) for z, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], RT[:, 0] * sd, 850, 942, 0, (1, .84, .60) if (k * 3 + sd) % 4 else (.10, .12, .16))
        c = Y1 + RT @ np.array([sd * 6.63, 3.4, -6.6 + k * 2.2])
        if k % 2 == 0:
            pic(g, [c + RT @ np.array([0, y * 1.1, z * 1.1]) for z, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], RT[:, 0] * sd, 768, 1024, 1)
g.soft_slab(Y1 + RT @ np.array([0, 9.9, -1.5]), (8.4, .7, 12.0), RT, (4, 6), .35, seed=5)
MT = Y1 + RT @ np.array([0, 33.0, -4.0])  # the mast that carries it all
for sd in (-1, 1):
    for q in (-9.0, 3.0):
        truss(g, Y1 + RT @ np.array([sd * 5.6, 4.5, q]), MT + RT @ np.array([sd * 1.0, 0, 0]), 1.3, tint=(.92, .62, .16), r=.13, n=12)
    g.beam(MT + RT @ np.array([sd * 1.0, -12, .2]), MT + RT @ np.array([-sd * 1.0, -12, .2]), .4, .4, "steel", PALE, bevel=0)
blob(MT, RT, [(1.8, 1.6, -.6), (1.9, 1.7, .6), (1.2, 1.2, 1.0)], "machine", GREY, 6, 16)
g.tube([MT + [0, 1, 0], MT + [0, 7, 0]], .10, 5, "steel", PALE)
bulb(MT + [0, 7.2, 0], .25, REDL, 3.6)
CW = Y1 + RT @ np.array([0, 12.0, -46.0])  # the counterweight
for sd in (-1, 1):
    truss(props[chunk(CW[2])], CW + RT[:, 0] * sd * 2.4, Y1 + RT @ np.array([sd * 2.4, 9.0, -6]), 2.0, tint=(.92, .62, .16), r=.13, n=10)
    rope(MT, CW + RT @ np.array([sd * 2.2, 1.5, 1.0]), 0, .13, (.32, .33, .36), 5, 6)
blob(CW, RT, [(4.2, 4.6, -4.5), (4.4, 4.8, -4.1), (4.4, 4.8, 1.2), (4.0, 4.4, 1.6)], "conc", (.86, .86, .90), 8, 24, .5)
f = [CW + RT @ np.array([x * 3.6, -1.4 + y * 1.8, -4.86]) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
pic(props[chunk(CW[2])], f, -RT[:, 2], 256, 512, 1)
props[chunk(CW[2])].soft_slab(CW + RT @ np.array([0, 1.7, 0]), (8.0, .8, 8.8), RT, (4, 4), .35, seed=6)
BM = frame(W0 - (Y1 + RT @ np.array([0, 4.2, 9.0])))  # the boom to the wheel
b0, b1 = Y1 + RT @ np.array([0, 4.2, 9.0]), W0 - BM[:, 2] * 2.0
nb = 14
for sd in (-1, 1):
    for y in (-1.6, 1.6):
        for k in range(nb):
            p, q = b0 + (b1 - b0) * k / nb, b0 + (b1 - b0) * (k + 1) / nb
            o = BM[:, 0] * sd * 2.6 + BM[:, 1] * y
            props[chunk(p[2])].beam(p + o, q + o, .55, .55, "machine", (.92, .62, .16), bevel=0)
            if y > 0:
                props[chunk(p[2])].tube([p + o, q + o - BM[:, 1] * 3.2] if k % 2 else [p + o - BM[:, 1] * 3.2, q + o], .16, 5, "steel", PALE, cap=False)
for k in range(nb):
    p, q = b0 + (b1 - b0) * k / nb, b0 + (b1 - b0) * (k + 1) / nb
    f = [p - BM[:, 0] * 2.4, q - BM[:, 0] * 2.4, q + BM[:, 0] * 2.4, p + BM[:, 0] * 2.4]
    plate_(props[chunk(p[2])], [v - BM[:, 1] * 1.5 for v in f], BM[:, 1], "machine", (.36, .37, .40), BM[:, 2], .6, both=True)
    if k in (3, 7, 11):
        bulb(p + BM @ np.array([-2.9, 2.2, 0]), .16, WARM, 1.8)
        LAMPS.append([*(p + BM @ np.array([-3.5, -3.0, 0])).round(2).tolist(), 24, 26, 2])
for t, sd in ((.55, -1), (.55, 1), (.97, -1), (.97, 1)):
    rope(MT, b0 + (b1 - b0) * t + BM @ np.array([sd * 2.6, 1.8, 0]), .6, .12, (.32, .33, .36), 10, 6)

# the wheel: eight storeys high, buckets with teeth; its right side stands in the wall it was eating
RW, AX = 11.0, BM[:, 0] * 1.0
gw = props[chunk(W0[2])]
WR = np.stack([norm(BM[:, 2] * [1, 0, 1]), np.array([0, 1.0, 0]), np.cross(norm(BM[:, 2] * [1, 0, 1]), [0, 1.0, 0])], 1)  # its own x forward, y up, z along the axle
spoke = lambda t, r, a: W0 + WR @ np.array([math.cos(t) * r, math.sin(t) * r, a])
for a in (-1.5, 1.5):
    ring_beam(gw, W0 + WR[:, 2] * a, WR, RW, .9, .45, 36, strip="hull", tint=(.90, .30, .12), scale=.6)
    ring_beam(gw, W0 + WR[:, 2] * a, WR, RW * .52, .5, .35, 24, strip="steel", tint=PALE, scale=.6)
    for k in range(12):
        t = k * np.pi / 6
        gw.beam(spoke(t, 1.6, a * .8), spoke(t + (.10 if k % 2 else -.10), RW - .3, a), .42, .30, "machine", (.92, .62, .16), up=WR[:, 2], bevel=0)
for k in range(36):
    t, t2 = k * np.pi / 18, (k + 1) * np.pi / 18
    plate_(gw, [spoke(t, RW, -1.4), spoke(t2, RW, -1.4), spoke(t2, RW, 1.4), spoke(t, RW, 1.4)], spoke((t + t2) / 2, 1, 0) - W0, "machine", (.45, .46, .50), scale=.6, both=True)
turned_([(0, -3.4), (1.2, -3.4), (1.5, -3.0), (1.5, -1.9), (2.3, -1.7), (2.3, 1.7), (1.5, 1.9), (1.5, 3.0), (1.2, 3.4), (0, 3.4)], W0, np.stack([WR[:, 0], WR[:, 2], -WR[:, 1]], 1), "machine", (.62, .63, .68), 22)
NB = 13
for k in range(NB):
    t = k * 2 * np.pi / NB + .21
    fw, o, ax = -np.array([-math.sin(t), math.cos(t), 0.0]), np.array([math.cos(t), math.sin(t), 0.0]), np.array([0, 0, 1.0])
    V = lambda r, f_, a: W0 + WR @ (o * r + fw * f_ + ax * a)
    w_ = 1.75
    n_ = 7
    arc = [(RW + .3 + 2.7 * math.sin(e), -1.5 * math.cos(e) + .1) for e in np.linspace(.0, np.pi * .62, n_)]  # the back of the scoop, round
    for sd, sg in ((1.0, 1), (.90, -1)):
        P = np.array([[V(RW + (r - RW) * (1 if sg > 0 else .93), f_ + (0 if sg > 0 else .10), a * w_ * sd) for a in (-1, -.5, .5, 1)] for r, f_ in arc])
        cen = V(RW + 1.2, .3, 0)
        skin(P, "steel", (.62, .40, .24) if sg > 0 else (.28, .24, .22), lambda m, c=cen, g_=sg: (m - c) * g_, .6)
    for a in (-1, 1):
        q = [V(r, f_, a * w_) for r, f_ in arc]
        plate_(gw, q + [V(RW + .2, 1.1, a * w_)], WR[:, 2] * a, "steel", (.58, .38, .23), both=True)
    for e in range(5):
        r, f_ = arc[-1]
        a = (e - 2) * w_ * .46
        gw.beam(V(r - .1, f_, a), V(r + .25, f_ + .95, a), .26, .20, "steel", (.72, .72, .76), bevel=0)
    if k == 3:
        top = V(RW + 1.7, .5, 0)
        crate(top[2], u_of(top), top[1] - snowy(top) - 1.2, 78, 16, 10, (.16, .42, .62), 6, False, False)
for t in np.arange(8) * np.pi / 4:
    walls[chunk(W0[2])].box(W0 + WR @ np.array([math.cos(t) * 6.5, math.sin(t) * 6.5, 0]), (9, 9, 4.5), "stone", (1, 1, 1), WR @ np.array([[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1.0]]), 0)
busy.append((W0[0], W0[2], 14))
for k in range(9):  # crumbs at its foot
    q = W0 + WR @ np.array([r_m.uniform(-9, 10), 0, r_m.uniform(-6, 5)])
    if way_gap(q[2], u_of(q)) > 14:
        put_rock(("boulder_a", "boulder_b")[k % 2], q[0], snowy(q) - .3, q[2], k * 47, r_m.uniform(.9, 2.3), hard=False)

E0, E1 = Y1 + RT @ np.array([-3.0, 11.5, 2.0]), X3(1928, -14, 0)  # the bridge that throws the heaps, high over the way
E1[1] = rimy(cz_(1928) + 24, 1928) + 20.0
E0[1] = max(E0[1], E1[1] + 1.0)
DM = frame(E1 - E0)
nb = 12
for k in range(nb):
    p, q = E0 + (E1 - E0) * k / nb, E0 + (E1 - E0) * (k + 1) / nb
    g = props[chunk((p[2] + q[2]) / 2)]
    for sd in (-1, 1):
        for y in (0, 2.6):
            g.beam(p + DM @ np.array([sd * 1.7, y, 0]), q + DM @ np.array([sd * 1.7, y, 0]), .34, .34, "machine", (.92, .62, .16), bevel=0)
        g.tube([p + DM @ np.array([sd * 1.7, 0, 0]), (p + q) / 2 + DM @ np.array([sd * 1.7, 2.6, 0]), q + DM @ np.array([sd * 1.7, 0, 0])], .12, 5, "steel", PALE, cap=False)
    plate_(g, [p - DM[:, 0] * 1.5, q - DM[:, 0] * 1.5, q + DM[:, 0] * 1.5, p + DM[:, 0] * 1.5], DM[:, 1], "machine", (.30, .31, .34), DM[:, 2], .6, both=True)
    f = [p + DM @ np.array([x, .35, z]) for x, z in ((-1.1, 0), (-1.1, np.linalg.norm(q - p)), (1.1, np.linalg.norm(q - p)), (1.1, 0))]
    plate_(g, f, DM[:, 1], "stone", (.60, .58, .57), DM[:, 2], .8)
for t in (.45, .92):
    for sd in (-1, 1):
        rope(MT, E0 + (E1 - E0) * t + DM @ np.array([sd * 1.7, 2.7, 0]), .5, .10, (.32, .33, .36), 8, 5)
g = props[chunk(E1[2])]
blob(E1 + [0, -2.4, 0], DM, [(1.0, 1.0, 0), (1.9, 1.9, 2.2), (2.0, 2.0, 3.0)], "steel", HAZ, 8, 16)
bulb(E1 + [0, -.4, 0] + DM[:, 2] * 2.2, .22, WARM, 2.6), LAMPS.append([*(E1 + [0, -4, 0]).round(2).tolist(), 40, 34, 2])
for k in range(5):  # dust that never settles
    vapour(E1 + [0, -4 - 3.0 * k, 0], 1.6 + .5 * k, 5, (.42, .41, .43))
for k, h in enumerate(vc.HEAPS):
    z, u = h[0], h[2]
    for e in range(7):
        a = e * .9 + k
        q, v = z + math.sin(a) * 13.5, u + math.cos(a) * 13.5
        if way_gap(q, v) > 4.5:
            x = cz_(q) + v
            put_rock(("boulder_a", "boulder_b")[e % 2], x, rimy(x, q) - .1, q, e * 63, r_m.uniform(.3, .75), hard=False)

# ==== 2190 to 2560, the lift to the planet =========================================================================
su = lambda z: float(road["station"]["u"](z)) if callable(road["station"].get("u")) else float(np.interp(z, (2204, 2240, 2290, 2340, 2390), (9, 18, 21, 19, 12)))
SZ = np.arange(2244.0, 2341.0, 12.0)
sy = np.polyval(np.polyfit(SZ, [rimy(cz_(z) + su(z), z) for z in SZ], 2), SZ)
HW, EV, TP = 13.0, 8.6, 14.6
SP = lambda i, u, y: np.array([cz_(SZ[i]) + su(SZ[i]) + u, sy[i] + y, SZ[i]])
for i, z in enumerate(SZ):  # frames of red timber, a tie, a post on each side
    g = props[chunk(z)]
    for s in (-1, 1):
        ft = SP(i, s * HW, 0)
        ft[1] = snowy(ft) - .8
        g.beam(ft, SP(i, s * HW, EV), .60, .60, "planks", (.72, .20, .13), up=(0, 0, 1), bevel=.05)
        g.beam(SP(i, s * (HW + 1.8), EV - .75), SP(i, 0, TP), .45, .75, "planks", (.72, .20, .13), up=(0, 0, 1), bevel=.05)
        g.beam(SP(i, s * HW, EV - 3.4), SP(i, s * (HW - 3.6), EV + 1.5), .32, .32, "planks", (.60, .17, .11), up=(0, 0, 1), bevel=0)
        g.box(ft + [0, 1.1, 0], (1.3, 1.0, 1.3), "conc", PALE, None, .08)
    g.beam(SP(i, -7.0, EV + 2.6), SP(i, 7.0, EV + 2.6), .30, .34, "planks", (.60, .17, .11), up=(0, 0, 1), bevel=0)
    if i % 2 == 0:
        q = SP(i, 0, EV + 1.7)
        g.tube([q + [0, .8, 0], q + [0, .2, 0]], .03, 4, "steel", DARK)
        turned_([(.55, -.18), (.40, .10), (.08, .24)], q, np.eye(3), "steel", (.20, .32, .28), 14)
        bulb(q - [0, .16, 0], .16, WARM, 2.2)
        LAMPS.append([*(q - [0, 1.0, 0]).round(2).tolist(), 30, 24, 2])
for i in range(len(SZ) - 1):
    g = props[chunk((SZ[i] + SZ[i + 1]) / 2)]
    for s in (-1, 1):
        a, b, c, e_ = SP(i, s * (HW + 2.0), EV - .45), SP(i + 1, s * (HW + 2.0), EV - .45), SP(i + 1, 0, TP + .4), SP(i, 0, TP + .4)
        o = np.array([s * .42, 1.0, 0])
        plate_(g, [a, b, c, e_], o, "planks", (.62, .44, .30), b - a, .5, both=True)
        n1 = norm(np.cross(b - a, e_ - a))
        n1 = n1 if n1[1] > 0 else -n1
        M = np.stack([norm(e_ - a), n1, np.cross(norm(e_ - a), n1)], 1)
        g.soft_slab((a + b + c + e_) / 4 + n1 * .10, (np.linalg.norm(e_ - a) + .1, .75, np.linalg.norm(b - a) + .05), M, (5, 4), .22, seed=int(SZ[i]) + s)
        lo0, lo1 = SP(i, s * HW, 0), SP(i + 1, s * HW, 0)  # boards below, glass over them
        lo0[1], lo1[1] = snowy(lo0) - .6, snowy(lo1) - .6
        m0, m1, t0, t1 = SP(i, s * HW, 2.6), SP(i + 1, s * HW, 2.6), SP(i, s * HW, EV - .9), SP(i + 1, s * HW, EV - .9)
        for sd in (-1, 1):
            plate_(g, [v + [sd * .12, 0, 0] for v in (lo0, lo1, m1, m0)], (sd, 0, 0), "planks", (.66, .47, .32), (0, 0, 1), .5)
        plate_(g, [m0 + [-.25, 0, 0], m1 + [-.25, 0, 0], m1 + [.25, 0, 0], m0 + [.25, 0, 0]], (0, 1, 0), "snow", (1, 1, 1))
        w = walls[chunk(SZ[i])]
        w.poly([lo0, lo1, t1, t0], "stone"), w.poly([t0, t1, lo1, lo0], "stone")
        if i % 2 == (s > 0):
            glass([m0, m1, t1, t0], (.62, .80, .95), .10)
        for k in range(1, 4):
            t = k / 4
            g.beam(m0 + (m1 - m0) * t, t0 + (t1 - t0) * t, .12, .16, "planks", (.60, .17, .11), up=(0, 0, 1), bevel=0)
        g.beam(t0, t1, .24, .34, "planks", (.72, .20, .13), bevel=0)
CAVES.append((float(SZ[0]), float(SZ[-1]), line_u([(2200, 8), (2240, 18), (2290, 21), (2340, 19), (2400, 11)]), HW + 3))
busy += [(cz_(z) + su(z), z, HW + 4) for z in SZ]
i = 0  # the sign over its gate: a planet with a ring
q = SP(0, 0, EV + 3.0) - [0, 0, .7]
turned_([(0, -.25), (.9, -.2), (1.35, 0), (.9, .2), (0, .25)], q, np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.0]]), "hull", (.95, .66, .30), 22)
ring_beam(props[chunk(SZ[0])], q, frame((.18, .93, -.30), (0, .3, 1)), 2.2, .34, .10, 28, strip="steel", tint=(1, .86, .60))
halo(q - [0, 0, .5], 4.6, (.75, .48, .20))


def chair(p, along, s=1.0, tint=(.86, .20, .12)):
    """A double chair with a wooden seat, hung from its rope: p on the rope."""
    f = norm(np.asarray(along, float) * [1, 0, 1])
    R = frame(f)
    g = props[chunk(p[2])]
    Q = lambda *q: np.asarray(p, float) + R @ (np.array(q, float) * s)
    g.box(Q(0, .02, 0), np.array([.16, .22, .55]) * s, "steel", (.30, .31, .34), R, 0)
    g.tube([Q(0, 0, 0), Q(.0, -.5, -.05), Q(.0, -1.6, -.32), Q(0, -2.2, -.32)], .055 * s, 7, "steel", tint)
    for sd in (-1, 1):
        g.tube([Q(0, -2.2, -.32), Q(sd * .55, -2.22, -.32), Q(sd * .72, -2.36, -.32), Q(sd * .74, -3.0, -.26), Q(sd * .74, -3.28, .05), Q(sd * .74, -3.26, .52)], .045 * s, 6, "steel", tint)
        g.tube([Q(sd * .74, -2.72, -.28), Q(sd * .76, -2.70, .46), Q(sd * .60, -2.74, .56)], .032 * s, 5, "steel", PALE)
    for k in range(5):
        g.box(Q(0, -3.20 + .003 * k, .02 + k * .115), np.array([1.46, .05, .095]) * s, "planks", (.72, .50, .32), R, 0)
    for k in range(4):
        g.box(Q(0, -3.0 + k * .16, -.31), np.array([1.46, .12, .045]) * s, "planks", (.72, .50, .32), R, 0)
    g.soft_slab(Q(0, -3.17, .25), np.array([1.36, .16, .52]) * s, R, (3, 2), .06, seed=int(p[2] * 7))


def lift_mast(z, u, h, yaw):
    """A mast of the chair lift: a tapering tube, ladder, crossarm, rows of wheels under both ropes."""
    p = X3(z, u, 0)
    room_("lift mast", z, u, 9)
    g, R = props[chunk(z)], rot_y(yaw)
    t = p + [0, h, 0]
    turned_([(1.7, -1.4), (1.7, .5), (1.5, .8), (.62, .85), (.55, h * .5), (.42, h)], p, np.eye(3), "hull", (.88, .90, .94), 14)
    turned_([(.60, h * .30), (.58, h * .30 + 1.6)], p, np.eye(3), "hull", (.86, .20, .12), 14)
    g.beam(t - R[:, 0] * 3.4, t + R[:, 0] * 3.4, .5, .6, "machine", (.86, .20, .12), bevel=0)
    for sd in (-1, 1):
        c = t + R[:, 0] * sd * 2.9 - [0, .55, 0]
        g.beam(c - R[:, 2] * 2.1, c + R[:, 2] * 2.1, .16, .34, "steel", (.30, .31, .34), bevel=0)
        for k in range(6):
            turned_([(.12, -.10), (.30, -.10), (.24, 0), (.30, .10), (.12, .10)], c + R[:, 2] * (k - 2.5) * .72 - [0, .10, 0], R @ np.array([[0, 1, 0], [1, 0, 0], [0, 0, -1.0]]), "steel", (.62, .63, .67), 12)
        g.tube([t + R[:, 0] * sd * 2.9, t + R[:, 0] * sd * 2.9 + [0, 1.5, 0]], .05, 4, "steel", PALE)
    for sd in (-.22, .22):
        g.tube([p + R @ np.array([sd, .8, -.95]), t + R @ np.array([sd, .3, -.80])], .03, 4, "steel", GREY, cap=False)
    for k in range(int(h / .8)):
        q = p + R @ np.array([0, 1.2 + k * .8, -.93])
        g.tube([q - R[:, 0] * .22, q + R[:, 0] * .22], .022, 3, "steel", GREY, cap=False)
    bulb(t + [0, .9, 0], .18, WARM, 2.2)
    walls[chunk(z)].box(p + [0, h / 2, 0], (1.7, h, 1.7), "stone", (1, 1, 1), None, 0)
    busy.append((p[0], z, 4))
    return t - [0, .48, 0], R


LW = SP(len(SZ) - 1, 0, EV + .2) + [0, 0, -5.0]  # the great wheel lies under the roof
g = props[chunk(LW[2])]
ring_beam(g, LW, np.stack([[1, 0, 0], [0, 0, 1], [0, -1, 0.0]], 1), 2.9, .5, .42, 28, strip="steel", tint=(.95, .66, .12))
for k in range(8):
    t = k * np.pi / 4
    g.beam(LW, LW + [math.cos(t) * 2.8, 0, math.sin(t) * 2.8], .18, .24, "steel", (.95, .66, .12), bevel=0)
turned_([(.6, -.5), (.7, .5), (.4, 1.6), (.4, 2.2)], LW, np.eye(3), "machine", (.5, .51, .55), 14)
ly = math.degrees(math.atan2(34 - su(2335), 2404 - 2335))
M1, R1 = lift_mast(2404, 34, 17.0, ly)
M2, R2 = lift_mast(2466, 57, 25.0, ly + 4)
ROPE = {}
for sd in (-1, 1):
    a, b, c = LW + rot_y(ly)[:, 0] * sd * 2.9, M1 + R1[:, 0] * sd * 2.9, M2 + R2[:, 0] * sd * 2.9
    pp = np.concatenate([rope(a, b, .7, .05, DARK, 12), rope(b, c, .8, .05, DARK, 12)])
    ROPE[sd] = np.concatenate([pp[:12], pp[13:]]).round(3).tolist()  # its chairs ride up and down on it: tools/act_moon.py
if __import__("os").environ.get("MOON_OUT"):  # from the last mast on it climbs into the sky: built in the finished, bent world by tools/act_moon.py
    (OUT / "lift.json").write_text(json.dumps(dict(top=M2.round(3).tolist(), side=(R2[:, 0] * 2.9).round(3).tolist(), wheel=LW.round(3).tolist(), rope=ROPE)))
for k in range(5):  # chairs that wait for the season, in a row beside the station
    p = X3(2262 + k * 5.0, su(2262 + k * 5) + HW + 6.0, 3.32)
    chair(p, (1, 0, .1), 1.0, ((.86, .20, .12), (.20, .45, .70), (.92, .66, .14))[k % 3])
a, b = X3(2259, su(2259) + HW + 6.0, 3.4), X3(2285, su(2285) + HW + 6.0, 3.4)
props[chunk(2272)].beam(a, b, .2, .2, "steel", GREY, bevel=0)
for q in (a, (a + b) / 2, b):
    f = np.array([q[0], snowy(q) - .5, q[2]])
    props[chunk(q[2])].beam(f, q, .2, .2, "steel", GREY, bevel=0)
room_("robot at the gate", 2226, -6.5, 7)
robot(2226, -6.5, 24, 1.8, look=(18, -34), seed=2)

# ==== 2560 to 3000, the floating rocks ==============================================================================
def deck_floor(d, z):
    return float(d["y"](z))


def belly(d, deep, seed=0, step=2.6):
    """The rock under a ridden piece of a mountain that floats: deep in the middle, thin over everybody's line below it."""
    zz = np.linspace(d["z0"] + (6 if d["id"].endswith("a") else 0), d["z1"], int((d["z1"] - d["z0"]) / step) + 1)
    t = np.linspace(-1, 1, 15)
    P = np.zeros((len(zz), len(t), 3))
    for i, z in enumerate(zz):
        e = (z - zz[0]) / (zz[-1] - zz[0])
        end = max(0.0, 1 - abs(2 * e - 1) ** 3.2) ** .5
        for j, q in enumerate(t):
            w = d["w"] * (1.0 + .04 * float(noise(z, q * 9.0, 7, seed)))
            u = float(d["u"](z)) + q * w * (.90 + .10 * end)
            x = cz_(z) + u
            y = deck_floor(d, z) - .45
            air = y - rimy(x, z)
            h = deep * end * (1 - abs(q) ** 2.4) ** .6 * (1 + .45 * float(noise(z, q * 14.0, 9, seed + 1)) + .25 * float(noise(z, q * 14.0, 3.6, seed + 2)))
            near = way_gap(z, u) if d.get("under") or d["id"] == "rock_c" else 99
            top = np.interp(near, (5, 10), (.55, max(.6, air - 1.7))) if d["id"] == "rock_c" else max(.3, air - 1.7)
            P[i, j] = [x, y - min(max(h, .12), max(top, .12)), z]
    v, f = sheet(P)
    stone(v, toward(v, f, lambda c: np.tile([0, -1.0, 0], (len(c), 1))), 0.0, np.clip(.45 + .4 * noise(v[:, 0], v[:, 2], 6, seed), 0, 1), hard=True, angle=48)


def island(c, rx, rz, deep, seed=0, hard=True, sides=30):
    """A whole piece of a mountain in the air: a torn outline, snow heaped to one side, below it broken ledges that end in several points."""
    c, r = np.asarray(c, float), np.random.default_rng(seed)
    a = np.linspace(0, 2 * np.pi, sides + 1)
    e = np.stack([np.cos(a), np.sin(a)], 1)
    N3 = lambda q, s_, k: noise(q[..., 0] + seed * 3.1, q[..., 1], s_, seed + k)
    wob = 1 + .30 * N3(e * 10, 9, 0) + .16 * N3(e * 10, 3.6, 1)
    peaks = [(np.array([r.uniform(-.22, .22), r.uniform(-.22, .22)]), 1.0, .95)] + [(np.array([math.cos(t) * q, math.sin(t) * q]), r.uniform(.38, .72), r.uniform(.42, .62)) for t, q in zip(r.uniform(0, 2.1, 4) + np.arange(4) * 1.57, r.uniform(.36, .62, 4))]
    rings_ = np.array([1.0, 1.03, .99, .90, .79, .67, .55, .43, .31, .19, .08, .001])
    P = np.zeros((len(rings_), sides + 1, 3))
    for i, w in enumerate(rings_):
        q = e * (w * (1 if i > 2 else 1))
        d_ = np.max([h * np.clip(1 - np.linalg.norm(q - m, axis=1) / R_, 0, 1) ** 1.15 for m, h, R_ in peaks], 0) if i > 2 else np.array([0, .05, .15])[i] * np.ones(sides + 1)
        d_ = np.maximum(d_, .19 + .16 * (1 - w)) if i > 2 else d_  # first a cliff, then the points
        d_ = d_ * (1 + .22 * N3(q * 8, 2.6, 2)) + .045 * N3(q * 8, 1.3, 3) * (i > 1)
        led = np.round(d_ * deep / 2.4) * 2.4 / deep  # it broke along its layers
        d_ = d_ * .45 + led * .55 if i > 2 else d_
        push = 1 + (.10 * N3(e * 9 + w * 7, 2.2, 4)) * (i > 0)
        P[i] = np.stack([c[0] + q[:, 0] * rx * wob * push, c[1] - deep * np.maximum(d_, 0), c[2] + q[:, 1] * rz * wob * push], 1)
    P[:, -1] = P[:, 0]
    v, f = sheet(P)
    ax = lambda m: np.stack([(m[:, 0] - c[0]) / rx, np.full(len(m), -.55), (m[:, 2] - c[2]) / rz], 1)
    stone(v, toward(v, f, ax), 0.0, np.clip(.55 + .45 * noise(v[:, 0] + v[:, 1] * .3, v[:, 1] * 2.2 + v[:, 2] * .4, 5, seed), 0, 1), hard=hard, angle=38)
    lean = np.array([r.uniform(-.35, .35), r.uniform(-.35, .35)])
    top = np.array([(.001, .94), (.25, .92), (.50, .84), (.72, .66), (.88, .40), (.96, .20), (1.005, .02), (1.0, -.10)])
    hi = min(rx, rz) * .30
    S_ = np.array([np.stack([c[0] + (e[:, 0] * w * wob + lean[0] * max(0, 1 - w)) * rx, c[1] + hi * y * (1 + .55 * noise(e[:, 0] * rx * w + seed, e[:, 1] * rz * w, 6, seed + 6)) + .12, c[2] + (e[:, 1] * w * wob + lean[1] * max(0, 1 - w)) * rz], 1) for w, y in top])
    S_[:, -1] = S_[:, 0]
    skin(S_, "snow", (1, 1, 1), lambda m: (m - c) * [1, 0, 1] / max(rx, rz) + [0, .8, 0], .5)
    return c + [0, hi, 0]


def cheek(d, seed=0, step=1.5):
    """The broken side of a ridden rock: three layers, each split into blocks that jut out by different lengths, so that nobody sees a straight wall. It keeps clear of riders below."""
    r = np.random.default_rng(seed)
    n = int((d["z1"] - d["z0"]) / step) + 1
    zz = np.linspace(d["z0"] + 1.0, d["z1"] - .4, n)
    lay = (.0, .34, .68, 1.0)  # where one layer ends and the next begins, share of the depth
    for sd in (-1, 1):
        juts = []
        for k in range(3):  # blocks 2 to 7 m long, their corners a little apart from layer to layer
            a, own = [], 0
            while len(a) < n:
                own = float(np.clip(own + r.uniform(-.9, .9), -.5, .9)) if a else r.uniform(-.3, .8)
                a += [own] * int(r.integers(2, 6))
            juts.append(np.array(a[:n]))
        P = np.zeros((n, 8, 3))
        for i, z in enumerate(zz):
            big, small = float(noise(z, sd * 40, 11, seed + 7)), float(noise(z, sd * 40, 2.4, seed + 8))
            u0 = float(d["u"](z)) + sd * d["w"]
            air = deck_floor(d, z) - rimy(cz_(z) + u0, z)
            room = max(.35, air - (2.6 if way_gap(z, u0) < 9 else .6))
            deep = min(max(1.0, 2.9 + 2.2 * big + .7 * small), room)
            top, y = float(vc.S.deck_bank(d, sd * .97, z)), deck_floor(d, z)
            row = [(-.25, top + .03)]
            for k in range(3):
                out = max(.12, (1.05, .80, .30)[k] + .75 * juts[k][i] + .22 * small + .4 * big)
                lift = .10 * r.uniform(-1, 1)
                row += [(out, (top * .7 - .06) if k == 0 else -(lay[k] + .02) * deep + lift), (out * .93 + .06, -(lay[k + 1] - .05) * deep + lift)]
            row.append((-1.5, -deep))
            for j_, (o, h) in enumerate(row):
                P[i, j_] = [cz_(z) + u0 + sd * o, y + h, z + (r.uniform(-.28, .28) if 0 < i < n - 1 and 0 < j_ < 7 else 0)]
        v, f = sheet(P)
        stone(v, toward(v, f, lambda m: np.tile([sd * 1.0, -.25, 0], (len(m), 1))), 0.0, np.clip(.5 + .5 * noise(v[:, 2], v[:, 1] * 2, 4, seed), 0, 1), hard=True, angle=30)


for id_, deep in (("rock_a", 5.0), ("rock_b", 5.0), ("rock_c", 4.5)):
    d = deck[id_]
    slab(d, .55, strip="snow", side="stone", tint=(1, 1, 1), edge=(.62, .60, .60), step=4.0, under="stone")
    belly(d, deep, 40 + len(id_) + ord(id_[-1]))
    cheek(d, 90 + ord(id_[-1]))


def anchor(z, u):
    p = X3(z, u, 0)
    blob(p, ground_frame(z, u, 20), [(1.2, 1.2, -.8), (1.2, 1.2, .55), (.95, .95, .8)], "conc", PALE, 6, 16)
    ring_beam(props[chunk(z)], p + [0, 1.15, 0], frame((1, 0, .4)), .38, .12, .12, 12, strip="steel", tint=(.92, .40, .12))
    walls[chunk(z)].box(p + [0, .3, 0], (2.2, 1.6, 2.2), "stone", (1, 1, 1), None, 0)
    busy.append((p[0], z, 3))
    return p + [0, 1.4, 0]


TIES = []
for id_, z, q, za, ua in (("rock_a", 2664, 1, 2656, 42), ("rock_a", 2678, 1, 2690, 43), ("rock_b", 2740, 1, 2746, 39), ("rock_c", 2790, 1, 2786, 31), ("rock_c", 2832, 1, 2842, 19), ("rock_a", 2676, -1, 2672, -11)):
    if not room_("anchor", za, ua, 6.5):
        continue
    d = deck[id_]
    e = de(d, z, q * .97, -.7)
    rope(e, anchor(za, ua), .35, .07, (.80, .34, .10), 8, 6)
    ring_beam(props[chunk(z)], e, frame((1, 0, 0)), .3, .10, .10, 10, strip="steel", tint=(.92, .40, .12))
d = deck["rock_b"]  # one rope tore: its end still curls in the snow, and the little one's tracks stop at the edge
e = de(d, 2748, -.99, -.6)
t = np.linspace(0, 1, 14)
props[chunk(e[2])].tube(np.stack([e[0] - .8 * t - .35 * np.sin(t * 9) * t, e[1] - 4.2 * t ** .9, e[2] + .4 * np.cos(t * 7) * t], 1), .07, 6, "steel", (.80, .34, .10))
if room_("torn anchor", 2738, -11.5, 6):
    a = anchor(2738, -11.5)
    pts = [a] + [X3(2738 + 1.8 + 1.2 * k * .8, -11.5 + 1.4 * math.sin(k * 1.1), .10) for k in range(1, 9)]
    props[chunk(2738)].tube(pts, .07, 6, "steel", (.80, .34, .10))
for k in range(0):  # pressed into the snow of the rock: boxes on the snow, they read as steel tiles
    s = k / 25
    z, q = 2712 + 33 * s, .30 - 1.22 * s ** 1.4
    for sd in (-1.1, 1.1):
        a = de(d, z, q + sd / d["w"], .03 + float(vc.S.deck_bank(d, q + sd / d["w"], z)))
        if abs(q + sd / d["w"]) < .99:
            props[chunk(z)].box(a, (.66, .07, .24), "conc", (.62, .66, .76), rot_y(-8 - 22 * s), 0)
for k in range(0):  # crumbs still in the air where the edge broke off: they hung in the way below
    a = de(d, 2745 + k * 1.3, -1.05 - .10 * k, -.8 - 1.0 * k)
    put_rock(("boulder_a", "boulder_b")[k % 2], a[0], a[1], a[2], k * 70, .75 - .1 * k, hard=False, air=True)
for k, (z, u, up, rx, rz, deep) in enumerate(((2606, -52, 13, 9, 11, 16), (2648, 66, 20, 13, 16, 26), (2700, -64, 24, 15, 13, 28), (2742, 52, 12, 7, 8, 11), (2776, -56, 13, 8, 9, 13), (2806, 70, 27, 17, 15, 31), (2862, 46, 14, 9, 10, 15), (2880, -66, 21, 14, 16, 25), (2936, 60, 19, 11, 12, 20), (2950, -50, 11, 6, 7, 9), (2838, -92, 42, 16, 14, 27), (2690, 104, 44, 15, 18, 30))):
    p = X3(z, u, up)
    h = island(p, rx, rz, deep, 500 + k * 11)
    if k in (1, 2, 5, 7):  # ropes down to the snow
        for a in (.5, 2.3, 4.4):
            e = p + [math.cos(a) * rx * .85, -deep * .22, math.sin(a) * rz * .85]
            zq, uq = z + math.sin(a) * rz * .55, u + math.cos(a) * rx * .55
            if way_gap(zq, uq) > 14:
                rope(e, anchor(zq, uq), .5, .08, (.80, .34, .10), 8, 5)
    if k == 3:
        crate(z, u, up + 1.6, 40, 4, -5, (.90, .62, .12), 6, False, False)
    if k in (1, 5, 8):
        for j in range(3):
            put_rock(("boulder_a", "boulder_b", "boulder_a")[j], p[0] + r_m.uniform(-.4, .4) * rx, p[1] + .5, p[2] + r_m.uniform(-.4, .4) * rz, j * 80, r_m.uniform(1.6, 3.2), hard=False, air=True)
VIO = [(.60, .36, 1.0), (.75, .38, .95), (.45, .40, 1.0), (.60, .36, 1.0)]
for k, (z, u, s) in enumerate(((2668, 24, 3.0), (2676, 13.5, 2.6), (2734, 25, 3.0), (2606, -52, 6), (2648, 64, 9), (2700, -62, 9), (2742, 52, 6), (2776, -55, 6), (2806, 66, 10), (2862, 46, 7), (2880, -64, 9), (2936, 58, 8), (2950, -50, 5), (2590, 48, 5), (2900, 36, 4.0), (2980, -44, 4))):  # what holds them up: crystals under every one
    if (z, u) not in ((2668, 24), (2676, 13.5), (2734, 25)) and not room_("lifting crystal", z, u, 7):
        continue
    spikes(X3(z, u, -.4), (r_m.uniform(-.2, .2), 1, r_m.uniform(-.2, .2)), s, 8, VIO[k % 4], 900 + k, .9)
    halo(X3(z, u, s * .5), s * 1.5, tuple(np.array(VIO[k % 4]) * .5), 0)
    vapour(X3(z, u, s * .6), s * .55, 9, tuple(np.array(VIO[k % 4]) * .6))
    LAMPS.append([*X3(z, u, s * .8 + 1).round(2).tolist(), 26, 24, 0])
    busy.append((*X3(z, u)[[0, 2]], s * .7))

# ==== 3000 to 3340, the shadow =======================================================================================
def strip_lamp(z, u, col=WARM, bake=0):
    p = X3(z, u, 0)
    turned_([(.30, -.3), (.30, .10), (.16, .18), (.13, .42), (.22, .46), (.22, .52), (0, .54)], p, np.eye(3), "steel", (.55, .52, .30), 10)
    bulb(p + [0, .66, 0], .15, col, 1.25, bake=bake, reach=11)


for k, z in enumerate(np.arange(3036.0, 3309.0, 13.0)):
    for u in (-15.5, 9.5):
        if way_gap(z, u) > 4.2:
            strip_lamp(z, u, WARM, 7 if k % 2 == 0 else 0)
for k in range(7):  # where it begins: a bar of green, where it ends: a bar of red
    u = -15.5 + 25.0 * k / 6
    for z, col in ((3028, (.25, 1.0, .45)), (3313, REDL)):
        if way_gap(z, u) > 3.2:
            strip_lamp(z, u, col)


def under(d, z0, strip, tint, seed, lit_=True, wood=False):
    """What a ridden roof stands on: walls down to the snow on both sides, ribs or windows, a front at its lower end with a door light falls out of."""
    zz = np.arange(z0, d["z1"] - .3, 6.0)
    zz = np.append(zz, d["z1"] - .5)
    E = lambda z, q, y: np.array([cz_(z) + float(d["u"](z)) + q * d["w"], y, z])
    for a, b in zip(zz[:-1], zz[1:]):
        g = props[chunk(a)]
        for s in (-1, 1):
            f = [E(a, s * .95, 0), E(b, s * .95, 0), E(b, s * .95, float(d["y"](b)) - .4), E(a, s * .95, float(d["y"](a)) - .4)]
            f[0][1], f[1][1] = snowy(f[0]) - .5, snowy(f[1]) - .5
            if f[3][1] - f[0][1] < .8:
                continue
            plate_(g, f, (s, 0, 0), strip, tint, (0, 0, 1), .6, (seed + a * .13, 0))
            walls[chunk(a)].poly(f, "stone"), walls[chunk(a)].poly(f[::-1], "stone")
            g.beam(f[0] + [s * .15, 0, 0], f[3] + [s * .15, 0, 0], .30, .36, "planks" if wood else "steel", (.72, .20, .13) if wood else GREY, up=(0, 0, 1), bevel=0)
            h = f[3][1] - snowy(f[0])
            if h > 3.0 and lit_:
                c = (f[0] + f[1]) / 2 * [1, 0, 1] + [s * .10, snowy((f[0] + f[1]) / 2) + min(h * .55, 2.6), 0]
                pic(g, [c + [0, y * .75, z * 1.0] for z, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (s, 0, 0), 850, 942, 0, (1, .82, .56) if (int(a) // 6) % 3 else (.10, .12, .17))
                if wood:
                    g.box(c + [s * .12, -.95, 0], (.3, .14, 2.5), "planks", (.72, .20, .13), None, 0)
    z = d["z1"] - .5
    g = props[chunk(z)]
    y1 = float(d["y"](d["z1"])) - .5
    lo = min(snowy(E(z, q, 0)) for q in (-.95, 0, .95)) - .4
    hd = min(4.6, y1 - lo - .9)
    for a, b, y0 in ((-.95, -.45, lo), (.45, .95, lo), (-.45, .45, lo + hd)):
        plate_(g, [E(z, a, y0), E(z, b, y0), E(z, b, y1), E(z, a, y1)], (0, 0, 1), strip, tint, (1, 0, 0), .6)
        walls[chunk(z)].poly([E(z, a, y0), E(z, b, y0), E(z, b, y1), E(z, a, y1)], "stone"), walls[chunk(z)].poly([E(z, a, y1), E(z, b, y1), E(z, b, y0), E(z, a, y0)], "stone")
    back = [E(z - 3.0, -.45, lo), E(z - 3.0, .45, lo), E(z - 3.0, .45, lo + hd), E(z - 3.0, -.45, lo + hd)]
    plate_(g, back, (0, 0, 1), "inner", (1.0, .72, .42), scale=.6)
    for s in (-1, 1):
        plate_(g, [E(z - 3.0, s * .45, lo), E(z, s * .45, lo), E(z, s * .45, lo + hd), E(z - 3.0, s * .45, lo + hd)], (-s, 0, 0), "inner", (.95, .68, .42), (0, 0, 1), .6)
        g.beam(E(z + .1, s * .47, lo), E(z + .1, s * .47, lo + hd), .35, .35, "steel", HAZ, up=(0, 0, 1), bevel=0)
    plate_(g, [E(z - 3.0, -.45, lo + hd), E(z - 3.0, .45, lo + hd), E(z, .45, lo + hd), E(z, -.45, lo + hd)], (0, -1, 0), "inner", (.8, .58, .38), scale=.6)
    walls[chunk(z)].poly(back, "stone")
    g.beam(E(z + .1, -.49, lo + hd), E(z + .1, .49, lo + hd), .35, .35, "steel", HAZ, up=(0, 0, 1), bevel=0)
    c = E(z - 1.4, 0, lo + hd - .5)
    halo(c, 5.0, (.9, .55, .25)), LAMPS.append([*c.round(2).tolist(), 40, 26, 2])
    busy.append((c[0], z, d["w"]))


d = deck["hangar"]
slab(d, .55, strip="snow", side="steel", tint=(1, 1, 1), edge=(.55, .56, .60), step=4.0, under="machine")
under(d, 3128, "machine", (.62, .63, .68), 3, True)


def lander(z, u, s, yaw, tint, seed=0):
    """One of the old ones that never flew home: a foil belly on four legs, a cabin with a dark eye."""
    room_("lander", z, u, 12)
    p, R = X3(z, u, 0), rot_y(yaw)
    g = props[chunk(z)]
    Q = lambda *q: p + R @ (np.array(q, float) * s)
    turned_([(0, 1.5), (1.9, 1.5), (2.1, 1.7), (2.1, 3.0), (1.9, 3.2), (0, 3.2)], p, R * s, "foil", (.95, .80, .55), 10, .6)
    blob(p, R * s, [(1.3, 1.3, 3.2), (1.5, 1.6, 3.6), (1.5, 1.6, 4.7), (1.1, 1.1, 5.4), (.5, .5, 5.6)], "hull", tint, 3, 18)
    turned_([(.85, .55), (.62, 1.1), (.35, 1.55)], p, R * s, "machine", (.45, .36, .32), 14)
    for k in range(4):
        a = np.pi / 4 + k * np.pi / 2
        o = np.array([math.cos(a), 0, math.sin(a)])
        ft = Q(*(o * 4.0))
        ft[1] = snowy(ft) + .05
        g.tube([Q(*(o * 1.9 + [0, 2.9, 0])), ft], .13 * s, 7, "steel", (.70, .62, .42)), g.tube([Q(*(o * 1.8 + [0, 1.6, 0])), ft + [0, .9 * s, 0]], .07 * s, 5, "steel", (.70, .62, .42))
        turned_([(.55, -.12), (.60, .04), (.18, .20)], ft, np.eye(3) * s, "steel", (.70, .62, .42), 12)
    f = [Q(x * .55, 4.2 + y * .45, 1.66) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    pic(g, f, R[:, 2], 768, 1024, 0, (.5, .55, .65))
    g.tube([Q(.6, 5.4, -.4), Q(.8, 7.4, -.5)], .04 * s, 4, "steel", PALE)
    g.soft_slab(Q(0, 5.5, 0), np.array([1.7, .35, 1.7]) * s, R, (3, 3), .12, seed=seed)
    walls[chunk(z)].box(p + [0, 2.8 * s, 0], np.array([4.4, 5.6, 4.4]) * s, "stone", (1, 1, 1), R, 0)
    busy.append((p[0], p[2], 5 * s))


lander(3082, 52, 1.5, 200, (.70, .72, .78), 1), lander(3172, -58, 1.9, 60, (.66, .70, .80), 2), lander(3262, 50, 1.35, 240, (.74, .72, .74), 3)
p = X3(3140, 60, 0)  # the tower that waits for them
room_("control tower", 3140, 60, 14)
turned_([(3.4, -1.5), (3.2, 1.0), (1.7, 3.0), (1.5, 13.0), (2.4, 15.0), (4.4, 16.4), (4.6, 17.0)], p, np.eye(3), "hull", (.72, .73, .78), 20)
turned_([(4.4, 19.8), (4.9, 20.1), (4.6, 20.9), (1.2, 21.8), (0, 21.9)], p, np.eye(3), "hull", (.72, .73, .78), 20)
g = props[chunk(3140)]
for k in range(10):
    a, b = k * np.pi / 5, (k + 1) * np.pi / 5
    e = lambda t, r, y: p + [math.cos(t) * r, y, math.sin(t) * r]
    pic(g, [e(b, 4.5, 17.0), e(a, 4.5, 17.0), e(a, 4.4, 19.9), e(b, 4.4, 19.9)], e((a + b) / 2, 1, 0) - p, 850, 942, 0, (.35, .55, .52) if k in (4, 5, 6) else (.09, .11, .15))
turned_([(0, 0), (1.4, .35), (2.1, 1.0), (2.05, 1.0), (1.3, .5), (0, .2)], p + [0, 23.0, 0], frame((-.7, .5, -.4), (.4, .8, 0)), "hull", (.72, .73, .78), 18)
g.tube([p + [0, 21.8, 0], p + [0, 23.2, 0]], .25, 8, "steel", GREY)
walls[chunk(3140)].box(p + [0, 9, 0], (4.4, 20, 4.4), "stone", (1, 1, 1), None, 0)
busy.append((p[0], 3140, 6))
LAMPS.append([*(p + [-6.5, 18, 0]).round(2).tolist(), 10, 20, 0])
room_("robot in the dark", 3262, -9.5, 7)
robot(3262, -9.5, 8, 1.8, eye=False, lamps=0, look=(0, 38), seed=3)
q = X3(3262, -9.5, 0) + ground_frame(3262, -9.5, 8) @ (np.array([.12, 3.55, -.62]) * 1.8)  # one lamp is left
bulb(q, .16, WARM, 2.6), LAMPS.append([*(q + [0, .3, -.6]).round(2).tolist(), 14, 12, 2])

# ==== 3340 to 3680, the sunflowers ====================================================================================
SUNF = []


def leaf(a, out, L, w, tint, droop=.55):
    a, out = np.asarray(a, float), norm(out)
    sd = norm(np.cross(out, (0, 1, 0)))
    t = np.linspace(0, 1, 7)
    P = np.array([[a + out * L * q + [0, L * (.34 * q - droop * q * q), 0] + sd * e * w * math.sin(np.pi * min(1, .08 + q * .92)) ** .8 + [0, abs(e) * w * .30, 0] for e in (-1, 0, 1)] for q in t])
    skin(P, "planks", tint, (0, 1, 0), .5), skin(P - [0, .035, 0], "planks", tuple(np.array(tint) * .7), (0, -1, 0), .5)


def sunflower(z, u, h, seed=0, need=5.6, act=False):
    """As high as a house: a stalk with leaves, a dark round face, petals that are sun panels in a golden frame. It looks at the sun."""
    if not room_("sunflower", z, u, need):
        return
    r = np.random.default_rng(seed)
    p, s_ = X3(z, u, 0), sun_at(z)
    g = props[chunk(z)]
    hd = norm(s_ + [r.uniform(-.12, .12), .10, r.uniform(-.12, .12)])
    lean = norm(s_ * [1, 0, 1])
    k_ = h / 11.0
    t = np.linspace(0, 1, 9)
    top = p + [0, h, 0] + lean * .5
    stem = np.array([p - [0, .6, 0] + ([0, h + .6, 0]) * np.array([1, q, 1]) + lean * (-1.1 * k_ * math.sin(q * np.pi * .9) + .4 * q ** 3) + np.array([.25 * math.sin(q * 5 + seed), 0, .2 * math.cos(q * 4 + seed)]) * q * (1 - q) * 2 for q in t])
    g.tube(np.concatenate([stem, [top - hd * .30 * k_]]), np.append(np.interp(t, (0, 1), (.34, .20)), .24) * k_ ** .5, 9, "planks", (.30, .50, .20), cap=False)
    for j in range(3):
        i = 2 + j * 2
        a = seed * 1.3 + j * 2.3
        leaf(stem[i], (math.cos(a), 0, math.sin(a)), (3.0 - .45 * j) * k_, .85 * k_, tuple(np.array(LEAF) * r.uniform(.85, 1.25)))
    M = frame(hd)
    if act and len(SUNF) < 10 and z > 3400:  # its head moves, so the act holds it (tools/act_moon.py)
        SUNF.append([*top.round(3).tolist(), *hd.round(4).tolist(), round(k_, 3)])
        walls[chunk(z)].box(p + [0, h / 2, 0], (.8, h, .8), "stone", (1, 1, 1), None, 0)
        busy.append((p[0], p[2], 2.2))
        return
    Q = lambda x, y, d_: top + M @ (np.array([x, y, d_]) * k_)
    turned_([(0, -.62), (.75, -.55), (1.25, -.25), (1.42, .05), (1.36, .24)], top, np.stack([M[:, 0], M[:, 2], -M[:, 1]], 1) * k_, "planks", (.26, .42, .18), 20)
    turned_([(1.36, .22), (1.16, .34), (.80, .30), (.42, .20), (0, .16)], top, np.stack([M[:, 0], M[:, 2], -M[:, 1]], 1) * k_, "machine", (.34, .20, .11), 20, .8, [(.62, .36, .12), (.40, .22, .10), (.22, .13, .08), (.16, .10, .07), (.30, .20, .10)])
    n = 13
    for k in range(n):
        for row in (0, 1):
            t_ = (k + .5 * row) * 2 * np.pi / n
            o, sd = np.array([math.cos(t_), math.sin(t_), 0]), np.array([-math.sin(t_), math.cos(t_), 0])
            r0, r1, w0, w1, lift = 1.25, 3.05 - .25 * row, .26, .52, .10 + .22 * row
            pt = lambda rr, w, d_=0.0: Q(*(o * rr + sd * w + np.array([0, 0, .12 - lift * .55 + lift * 1.6 * (rr - r0) + d_])))
            if row == 0:
                pic(g, [pt(r0, -w0), pt(r0, w0), pt(r1 - .45, w1), pt(r1 - .45, -w1)], hd, 512, 768, 1)
            else:
                plate_(g, [pt(r0, -w0), pt(r0, w0), pt(r1 - .45, w1), pt(r1 - .45, -w1)], hd, "foil", (1.0, .80, .30), scale=.8)
            plate_(g, [pt(r1 - .45, -w1), pt(r1 - .45, w1), pt(r1, .06), pt(r1, -.06)], hd, "foil", (1.0, .78, .28), scale=.8)
            plate_(g, [pt(r0, -w0, -.05), pt(r0, w0, -.05), pt(r1 - .45, w1, -.05), pt(r1 - .45, -w1, -.05)], -hd, "steel", (.92, .58, .12), scale=.8)
            plate_(g, [pt(r1 - .45, -w1, -.05), pt(r1 - .45, w1, -.05), pt(r1, .06, -.05), pt(r1, -.06, -.05)], -hd, "steel", (.92, .58, .12), scale=.8)
    walls[chunk(z)].box(p + [0, h / 2, 0], (.8, h, .8), "stone", (1, 1, 1), None, 0)
    busy.append((p[0], p[2], 2.2))


k = 0
for z in np.arange(3372.0, 3664.0, 15.5):  # between the lines, and thicker towards the edges
    ways = sorted(float(f(z)) for f in WAYS)
    spots = [(a + b) / 2 for a, b in zip(ways[:-1], ways[1:]) if b - a > 13] + [ways[0] - 12 - 5 * (k % 3), ways[-1] + 12 + 5 * ((k + 1) % 3)]
    for j, u in enumerate(spots):
        if (k + j) % 2 == 0 or abs(u) > 40:
            sunflower(z + (j * 3.7) % 6 - 3, u, (12.5, 9.5, 14.0, 10.5, 11.5)[(k + j) % 5], 60 + k * 5 + j, 5.4, act=True)
    k += 1
for k, (z, u, h) in enumerate(((3392, 50, 13), (3424, -48, 15), (3466, 54, 14), (3498, -52, 12.5), (3540, 56, 15), (3574, -46, 13), (3612, 52, 13.5), (3640, -50, 14), (3516, -66, 16), (3440, 70, 16), (3590, 72, 16.5))):
    sunflower(z, u, h, 300 + k, 9)
if __import__("os").environ.get("MOON_OUT"):
    (OUT / "sunflowers.json").write_text(json.dumps(SUNF))
room_("robot awake", 3412, -5.0, 6.5)
robot(3412, -5.0, 20, 1.8, look=(-10, -20), seed=4)

# ==== 3680 to 4060, the bob run =======================================================================================
bu = lambda z: float(np.interp(z, *np.array([(a, b) for a, b, _ in next(q["path"] for q in vc.ROADS if q["id"] == "bob")]).T)) if not callable(road["bob"].get("u")) else float(road["bob"]["u"](z))
HZ = np.arange(3754.0, 4006.0, 14.0)  # further up the way from the rocks still comes in from the side
HR = 13.2
hoop = []
for k, z in enumerate(HZ):
    c = np.array([cz_(z) + bu(z), max(rimy(cz_(z) + bu(z) + s * 12.4, z) for s in (-1, 1)) - 1.0, z])
    a, b = np.array([cz_(z - 3) + bu(z - 3), 0, z - 3]), np.array([cz_(z + 3) + bu(z + 3), 0, z + 3])
    R = frame(b - a)
    hoop.append((c, R))
    ring_beam(props[chunk(z)], c, R, HR, .55, .70, 26, -.13, np.pi + .13, "hull", (.92, .92, .96) if k % 3 else (.88, .20, .12), .6)
    for t in (-.10, np.pi + .10):
        q = c + R @ np.array([math.cos(t) * HR, math.sin(t) * HR, 0])
        blob(np.array([q[0], snowy(q) - .7, q[2]]), R, [(.9, .9, 0), (.9, .9, 1.2), (.7, .7, 1.4)], "conc", PALE, 6, 12)
    if k % 2 == 0:
        q = c + R @ np.array([0, HR - .55, 0])
        bulb(q, .15, WHITE_, 1.6), LAMPS.append([*(q - [0, 1.2, 0]).round(2).tolist(), 26, 24, 0])
HP = lambda i, t, r: hoop[i][0] + hoop[i][1] @ np.array([math.cos(t) * r, math.sin(t) * r, 0])
for i in range(len(HZ) - 1):
    g = props[chunk((HZ[i] + HZ[i + 1]) / 2)]
    for t in np.linspace(.28, np.pi - .28, 5):
        g.tube([HP(i, t, HR), HP(i + 1, t, HR)], .09, 5, "steel", (.90, .91, .95), cap=False)
    if (i + 2) % 5 in (1, 2, 3):  # glass over the three turns
        tt = np.linspace(.28, np.pi - .28, 5)
        for a, b in zip(tt[:-1], tt[1:]):
            glass([HP(i, a, HR), HP(i + 1, a, HR), HP(i + 1, b, HR), HP(i, b, HR)], (.55, .78, .98), .07)
d = deck["stands"]  # the start house: its long roof is the way beside
slab(d, .55, strip="snow", side="planks", tint=(1, 1, 1), edge=(.70, .22, .15), step=4.0, under="planks")
under(d, 3770, "planks", (.66, .46, .31), 7, True, True)
for z in (3806, 3820, 3834):
    for s in (-1, 1):
        q = de(d, z, s * .95, 0)
        y = snowy(q) + 1.4
        if float(d["y"](z)) - y > 1.6:
            flower_box([q[0] + s * .45, y - .2, z], 90, 2.2, int(z) + s)
c = np.array([cz_(3728) + bu(3728), 0, 3728.0])  # where the clock starts and where it stops: a chequered beam
for z, up in ((3718.0, 10.5), (4012.0, 10.5)):
    y = rimy(cz_(z) + bu(z), z) + up
    x = cz_(z) + bu(z)
    g = props[chunk(z)]
    for s in (-1, 1):
        truss(g, (x + s * 13.5, snowy([x + s * 13.5, 0, z]) - .6, z), (x + s * 13.5, y + .8, z), 1.0, tint=(.88, .20, .12), r=.08)
    truss(g, (x - 13.5, y, z), (x + 13.5, y, z), 1.1, tint=PALE, r=.08)
    for sg in (-1, 1):
        for k in range(4):
            a, b = -8 + k * 4.0, -4 + k * 4.0
            pic(g, [(x + a, y - 1.4, z + sg * .75), (x + b, y - 1.4, z + sg * .75), (x + b, y + .9, z + sg * .75), (x + a, y + .9, z + sg * .75)], (0, 0, sg), 256, 512, 1)
    for k in range(5):
        halo((x - 8 + 4 * k, y + 1.5, z), 1.1, WARM)
room_("robot beside us", 3886, -9.5, 7)
robot(3886, -9.5, 2, 1.7, look=(-30, -6), sled=True, seed=5)
for k in range(5):  # snow it throws up
    vapour(X3(3881 - k * 1.7, -9.5 + r_m.uniform(-1.3, 1.3), .3), 1.3 + .35 * k, 2.6, (.75, .80, .90))

# ==== 4060 to 4420, the cheese =========================================================================================
SHELL = ([], [])  # its inside and its outside, for the bubbles


def cheese(v, f, ice=0.0, tone=None, hard=True, angle=50, tint=GOLD):
    """Takes the vault's net and makes it cheese: golden, soft, with a darker rind outside, snow only where it looks up."""
    v = np.asarray(v, float)
    ax = np.stack([np.interp(v[:, 2], CZ_, CX_), np.interp(v[:, 2], CZ_, CY_)], 1)
    ang = np.arctan2(v[:, 1] - ax[:, 1], -(v[:, 0] - ax[:, 0]))
    ang = np.where(ang < -np.pi * .6, ang + 2 * np.pi, ang)
    sheets, inner = {}, []
    big = noise(v[:, 0] + v[:, 1], v[:, 2], 11, 77)
    for s in f:
        p = v[s]
        c = p.mean(0)
        n_ = np.cross(p[1] - p[0], p[2] - p[0]) + (np.cross(p[2] - p[0], p[3] - p[0]) if len(s) > 3 else 0)
        n_ = norm(n_)
        o = norm([c[0] - np.interp(c[2], CZ_, CX_), c[1] - np.interp(c[2], CZ_, CY_), 0])
        k = 0 if n_ @ o < -.45 else 1 if n_ @ o > .45 else 2
        if k < 2:
            SHELL[k].append(p[list(range(len(p)))].tolist())
        i = chunk(c[2])
        g = props[i]
        uv = np.stack([v[s, 2] / 8, (STRIP["snow"] + .02 + (1 - np.abs(((ang[s] * 18 / 4) % 2) - 1)) * .96) / 8], 1)
        col = np.array(GOLD if k == 0 else RIND if k == 1 else (1.0, .80, .36))
        tn = tuple(tuple(np.minimum(col * (1 + .16 * big[q]), 1)) for q in s)
        g.face(p, uv, tn)
        if k < 2:
            g.light[len(g.f) - 1] = (sheets.setdefault((i, k), g.chart()), [(float(ang[q] * 18), float(v[q, 2])) for q in s])
        if hard:
            walls[i].poly(p, "stone")


ru = lambda z: np.interp(z, (4080, 4118, 4164, 4214, 4264, 4312, 4356), (0, -6, 5, -8, 6, -4, 0)) if not callable(road["rooms"].get("u")) else road["rooms"]["u"](z)
CZ_ = np.linspace(4090, 4340, 251)
CX_ = vc.centre(CZ_) + ru(CZ_)
CY_ = np.array([rimy(x, z) for x, z in zip(CX_, CZ_)]) + 5.0
NECK = (4150.0, 4189.0, 4228.0, 4267.0)
pinch = lambda z: sum(np.exp(-((np.asarray(z, float) - q) / 5.0) ** 2) for q in NECK)
_stone = stone
stone = cheese
HOLES_ = [(4131, .30, 4.6, 5.0), (4133, .72, 3.8, 4.0), (4141, .52, 3.2, 3.4), (4166, .80, 4.8, 5.2), (4172, .44, 5.0, 4.8), (4160, .24, 3.2, 3.4), (4205, .26, 5.0, 5.2), (4212, .62, 5.4, 5.6), (4218, .86, 3.4, 3.2), (4244, .42, 4.6, 5.0), (4250, .78, 5.0, 4.8), (4256, .20, 3.4, 3.6), (4283, .60, 5.0, 5.2), (4289, .28, 4.4, 4.6), (4294, .84, 3.6, 3.8)]
rooms = Cave(4114, 4310, ru, lambda z: np.interp(z, (4116, 4142, 4230, 4246, 4310), (13.6, 17.4, 17.4, 13.4, 13.4)) - np.interp(z, (4230, 4246), (3.4, 1.4)) * pinch(z), lambda z: 19.5 - 5.5 * pinch(z), 2.8, 2.35, 0.0, holes=HOLES_, seed=61, rough=.045, torn=2.0)
stone = _stone
def bubbles(many, k, seed, small, big):
    """Bubbles the cut went through: round hollows, drawn as they are lit - dark under their upper edge, bright at the bottom."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    co, fa = [], []
    for q in SHELL[k]:
        fa.append(list(range(len(co), len(co) + len(q))))
        co += q
    if not fa:
        return 0
    tree, r, put_, made = BVHTree.FromPolygons(co, fa), np.random.default_rng(seed), [], 0
    for _ in range(many * 6):
        if made >= many:
            break
        z, a, R_ = r.uniform(4116, 4308), np.pi * r.uniform(.07, .93), r.uniform(small, big) * r.uniform(.6, 1)
        o = np.array([-math.cos(a), math.sin(a), 0])
        ax = np.array([np.interp(z, CZ_, CX_), np.interp(z, CZ_, CY_), z])
        if any(abs(z - h[0]) < h[2] * .5 + R_ + .5 and abs(a / np.pi - h[1]) * 34 < h[3] * .5 + R_ + .5 for h in HOLES_) or any(np.linalg.norm(ax + o * 14 - q) < R_ + e + .4 for q, e in put_):
            continue
        st, dr = (ax + o * 40, -o) if k else (ax, o)
        hit = tree.ray_cast(Vector(st), Vector(dr))
        if hit[0] is None:
            continue
        n = np.array(hit[1])
        n = n if n @ dr < 0 else -n
        up = norm(np.array([0, 1.0, 0]) - n * n[1] + 1e-6)
        sd = np.cross(up, n)
        P, C_, ok = [], [], True
        for rr in (.02, .55, .86, 1.0):
            row, cr = [], []
            for t in np.linspace(0, 2 * np.pi, 15):
                e = R_ * rr * (1 + .06 * math.sin(2 * t + z))
                h_ = tree.ray_cast(Vector(np.array(hit[0]) + n * 2.2 + (sd * math.cos(t) + up * math.sin(t)) * e), Vector(-n), 4.4)
                if h_[0] is None:
                    ok = False
                    break
                row.append(np.array(h_[0]) + n * (.05 if rr < .99 else .02))
                w = np.clip(.5 - .5 * rr * math.sin(t), 0, 1) ** 1.3
                cr.append(tuple(np.array((.34, .16, .03)) * (1 - w) + np.array((1.0, .78, .32)) * w))
            if not ok:
                break
            P.append(row)
            C_.append(cr)
        if not ok:
            continue
        skin(np.array(P), "snow", GOLD, tuple(n), .5, np.array(C_))
        put_.append((ax + o * 14, R_))
        made += 1
    return made


print("bubbles outside", bubbles(46, 1, 5, .7, 2.6), "inside", bubbles(34, 0, 6, .6, 1.9), flush=True)
for hz, ha, rz, ra in HOLES_:  # the sun looks in
    i = int(np.argmin(abs(rooms.zc - hz)))
    p = np.array([rooms.ax[i] - math.cos(np.pi * ha) * rooms.W[i], rooms.flo[i] + math.sin(np.pi * ha) * rooms.H[i], hz])
    o = norm([-math.cos(np.pi * ha), math.sin(np.pi * ha), 0])
    if o @ sun_at(hz) > .25:
        ray(p + sun_at(hz) * 1.5, p - sun_at(hz) * 24, ra * .62, ra * .72, (.55, .42, .20))
for q in (4132, 4170, 4208, 4247, 4288):
    LAMPS.append([*(np.array([np.interp(q, CZ_, CX_), np.interp(q, CZ_, CY_) + 6, q])).round(2).tolist(), 34, 30, 2])
d = deck["rind"]
slab(d, .8, strip="snow", side="snow", tint=(1, 1, 1), edge=RIND, step=4.0, under="snow")


def cheese_wheel(z, u, R_, h, a0, a1, tilt, seed=0):
    """A loaf as big as a house with one piece cut out: smooth rind, and two clean faces full of round hollows."""
    c = X3(z, u, 0)
    M = frame([math.sin(math.radians(tilt)), .10, 1], [.16, 1, -.12])
    e = lambda t, r, y: c + M @ np.array([math.cos(t) * r, y - 1.2, math.sin(t) * r])
    prof = [(R_ * .985, 0), (R_, h * .14), (R_, h * .82), (R_ * .985, h * .93), (R_ * .95, h * .985), (R_ * .90, h), (R_ * .45, h * 1.01), (.01, h * 1.01)]
    tt = np.linspace(a1, a0 + 2 * np.pi, 44)
    P = np.array([[e(t, r, y) for t in tt] for r, y in prof])
    skin(P, "snow", RIND, lambda m: (m - c) @ M[:, 0] * M[:, 0] * .06 + (m - c) @ M[:, 2] * M[:, 2] * .06 + M[:, 1] * (((m - c) @ M[:, 1] + 1.2) / h > .95) * 3, .5, collide=True)
    r = np.random.default_rng(seed)
    for t, sg in ((a0, 1), (a1, -1)):
        o = M @ np.array([-math.sin(t), 0, math.cos(t)]) * sg  # out of the cut
        cups = [(r.uniform(.12, .88) * R_, r.uniform(.15, .85) * h, r.uniform(.8, 2.1)) for _ in range(13)]
        rr, yy = np.linspace(.01, R_ * .985, 30), np.linspace(0, h * .985, 17)
        A, Y = np.meshgrid(rr, yy, indexing="ij")
        deep = np.zeros(A.shape)
        for cr, cy, w in cups:
            deep = np.maximum(deep, np.sqrt(np.clip(w * w - (A - cr) ** 2 - (Y - cy) ** 2, 0, None)) * .8)
        P = np.array([[e(t, A[i, j], Y[i, j]) - o * deep[i, j] for j in range(A.shape[1])] for i in range(A.shape[0])])
        col = np.array(GOLD) * (1 - .30 * np.clip(deep / 1.4, 0, 1))[..., None] * [1, 1, .9]
        skin(P, "snow", GOLD, o, .5, col, collide=True)
    busy.append((c[0], c[2], R_ + 2))


room_("cheese wheel", 4368, 54, 22)
cheese_wheel(4368, 56, 17.0, 10.5, math.radians(196), math.radians(252), 10, 3)
for k, (z, u, s) in enumerate(((4106, 44, 1.6), (4096, -50, 2.0), (4338, 30, 1.3), (4390, 36, 1.8), (4350, -50, 2.1), (4326, -46, 1.2), (4300, 44, 1.7))):  # crumbs of it in the snow
    if room_("crumb", z, u, 7):
        turned_([(0, -.9), (.85, -.8), (1.15, -.2), (1.1, .35), (.75, .8), (.3, .95), (0, .97)], X3(z, u, .3 * s), frame((r_m.uniform(-1, 1), .3, 1), (r_m.uniform(-.4, .4), 1, 0)) * s, "snow", GOLD if k % 2 else RIND, 14)
        walls[chunk(z)].box(X3(z, u, .4 * s), (1.9 * s, 1.8 * s, 1.9 * s), "stone", (1, 1, 1), None, 0)

# ---- dikes: veins of dark rock that the snow wore free, sharp on top. Whoever jumps up grinds them like a rail (tools/EdgeBuild.cs finds them) ----
def dike(z0, u0, z1, u1, h, seed, step=1.3):
    """A knife of rock down the hill: its crest runs clean and even, its sides are broken. It rises out of the snow at its upper end, so that a jump gets on."""
    r = np.random.default_rng(seed)
    n = int((z1 - z0) / step) + 1
    t = np.linspace(0, 1, n)
    z = z0 + (z1 - z0) * t
    u = u0 + (u1 - u0) * t + .9 * np.sin(t * np.pi) * (1 if seed % 2 else -1)
    x = np.array([cz_(q) for q in z]) + u
    g = np.asarray(vc.rim(x, z), float)
    w = np.exp(-.5 * ((z[:, None] - z[None]) / 4.0) ** 2)
    w /= w.sum(1, keepdims=True)
    lin = g[0] + (g[-1] - g[0]) * t
    even = lin + w @ (g - lin)
    even = even + max(0.0, float((g - even).max()))  # never under the snow
    y = even + h * np.interp(t, (0, .22, .75, 1), (.42, .92, 1, .55))
    prof = ((-1.9, 1.35), (-1.0, .86), (-.62, .50), (-.20, .17), (0, 0), (.20, .17), (.62, .50), (1.0, .86), (1.9, 1.35))
    P = np.zeros((n, 9, 3))
    for j, (a, b) in enumerate(prof):
        far = abs(j - 4)
        k = 0 if far == 0 else (.03, .16, .22, .25)[far - 1]
        o = a * (.55 + .32 * h) * (1 + k * 1.6 * r.uniform(-1, 1, n))
        d = b * (y - even + .35) * (1 + k * r.uniform(-1, 1, n))
        P[:, j] = np.stack([x + o, y - d - (.7 if far == 4 else 0), z + (0 if far < 2 else r.uniform(-.3, .3, n))], 1)
    v, f = sheet(P)
    stone(v, toward(v, f, lambda m: np.tile([0, 1.0, 0], (len(m), 1))), 0.0, np.clip(.45 + .5 * noise(v[:, 2], v[:, 0] * 2, 3, seed), 0, 1), hard=True, angle=26)
    for k in range(0, n, 4):
        busy.append((x[k], z[k], 2.2))


def dike_room(z0, u0, z1, u1):
    for t in np.linspace(-.12, 1.25, 12):  # and room to land behind it
        z, u = z0 + (z1 - z0) * t, u0 + (u1 - u0) * t
        x = cz_(z) + u
        if way_gap(z, u) < 5.0 or abs(u) > 27 or any(abs(z - g_) < 5 for g_ in vc.GATES):
            return False
        if any(d["z0"] - 12 < z < d["z1"] + 16 and abs(u - float(d["u"](min(max(z, d["z0"]), d["z1"])))) < d["w"] + 3.5 for d in deck.values()):
            return False
        if any(-10 < z - s_["z"] < 46 and s_["a"] - 3 < u < s_["b"] + 3 for s_ in vc.STEPS):
            return False
        if any(math.hypot(x - q[0], z - q[1]) < q[2] + 1.6 for q in busy):
            return False
        for r_ in COURSE["rails"]:
            q = np.array(r_["points"], float)
            if q[0, 2] - 8 < z < q[-1, 2] + 8 and abs(x - np.interp(z, q[:, 2], q[:, 0])) < 4:
                return False
    return True


r_d, n_d = np.random.default_rng(77), []
for a, b, many in ((215, 430, 3), (1165, 1410, 3), (1440, 1780, 4), (2900, 2995, 1), (3015, 3330, 4), (3700, 4040, 2), (4430, 4700, 3)):
    got = 0
    for _ in range(900):
        if got >= many:
            break
        z0, L_, u0 = r_d.uniform(a, b), r_d.uniform(13, 22), r_d.uniform(5, 24) * r_d.choice([-1, 1])
        u1 = u0 + r_d.uniform(-.14, .14) * L_
        if z0 + L_ > b or any(abs(z0 - q) < 34 for q in n_d) or not dike_room(z0, u0, z0 + L_, u1):
            continue
        near = min(way_gap(z0 + e, u0 + (u1 - u0) * e / L_) for e in (0, L_ / 2, L_))
        if near > 11:
            continue
        dike(z0, u0, z0 + L_, u1, r_d.uniform(.9, 1.7), 7000 + len(n_d))
        n_d.append(z0)
        got += 1
    print("dikes", a, b, "got", got, "of", many, flush=True)
# ---- home: it stands in the dome beside its tree, with a piece of the moon ------------------------------------------------
robot(4835, 67.5, 232, 1.7, look=(18, 0), tree=0, solid_=False, R=rot_y(232), seed=6)
p = X3(4848, 67, .1)
tt, w_ = np.linspace(-.38, .38, 7), 3.4
for y, o in ((1.5, 1), (.02, -1)):
    skin(np.array([[p + [math.sin(t) * r, y, -math.cos(t) * r] for t in tt] for r in (.01, w_ * .5, w_)]), "planks", GOLD, (0, o, 0), .4)
skin(np.array([[p + [math.sin(t) * w_, y, -math.cos(t) * w_] for t in tt] for y in (0, .75, 1.5)]), "planks", RIND, lambda m: m - p, .4)
for t, s in ((tt[0], -1), (tt[-1], 1)):
    skin(np.array([[p + [math.sin(t) * r, y, -math.cos(t) * r] for y in (0, .75, 1.5)] for r in (.01, w_ * .5, w_)]), "planks", GOLD, (s * math.cos(t), 0, s * math.sin(t)), .4)

# ==== the ground's colours in the new land ===================================================================================
TRAIL = [[(842, 10), (880, 11), (930, 4), (985, -22), (1060, -24), (1120, -22), (1165, -4), (1190, -3), (1420, -40), (1500, 10), (1560, 40), (1640, 47), (1734, 48)], [(1752, 48), (1800, 40), (1850, 44), (1938, 67), (2000, 54), (2080, 34), (2150, 6), (2216, -8)],
         [(2228, -8), (2300, -14), (2400, 0), (2480, 4), (2580, 14), (2606, 18)], [(2766, -6), (2850, -14), (2950, -4), (3060, -9), (3150, -8), (3256, -9.5)], [(3268, -9), (3330, -4), (3406, 1)], [(3418, 3), (3500, 6), (3600, 2), (3700, -4), (3790, -9), (3880, -9.5)], [(3890, -9.5), (3990, -6), (4080, 2), (4130, -3), (4190, 0), (4250, 2), (4320, -3), (4420, 12), (4560, 30), (4700, 44), (4824, 58)]]


def long_colour(x, z, u, out, n1, n2, n3):
    """Tracks of the little one, rays round the string of craters, an old landing strip under blown snow, cheese that shows through."""
    x, z, u = (np.asarray(q, float) for q in (x, z, u))
    out = np.asarray(out, float).copy()
    for path in TRAIL:
        a = np.array(path, float)
        k = (z > a[0, 0]) & (z < a[-1, 0])
        if not k.any():
            continue
        f = vc.pchip(a[:, 0], a[:, 1])
        m = np.asarray(f(np.clip(z, a[0, 0], a[-1, 0])))
        s = (np.asarray(f(np.clip(z + 2, a[0, 0], a[-1, 0]))) - np.asarray(f(np.clip(z - 2, a[0, 0], a[-1, 0])))) / 4
        e = np.abs(np.abs((u - m) / np.sqrt(1 + s * s)) - 1.12)
        w = np.where(k, smooth(.62, .22, e) if smooth(.62, .22, .0) == 1 else 1 - smooth(.22, .62, e), 0) * (.75 + .25 * np.sin(z * 9))
        out = out * (1 - w[..., None] * np.array([.36, .31, .22]))
    for cz, cu, R_, deep, high in BOWLS:
        d_, a = np.hypot(z - cz, u - cu) / R_, np.arctan2(u - cu, z - cz)
        ray_ = smooth(.25, .75, np.sin(a * 11 + cz) * .5 + .5 + .25 * n2) * (d_ > .92) * np.clip(1 - (d_ - .92) / .75, 0, 1) * smooth(.80, 1.0, d_)
        out = out * (1 - (ray_ * .20)[..., None] * np.array([1.0, 1.02, 1.0]))
    k = smooth(3020, 3030, z) * smooth(3326, 3314, z) if smooth(3326, 3314, 3300.0) > .5 else smooth(3020, 3030, z) * (1 - smooth(3314, 3326, z))
    on_ = k * (1 - smooth(11.4, 12.4, np.abs(u + 3.0)))  # the strip lies between its lamps
    out = out * (1 - (on_ * (.24 + .16 * n1 + .10 * n2))[..., None])
    dash = on_ * (np.abs(u + 3.0) < .55) * ((z % 26) < 14) + on_ * (np.abs(np.abs(u + 3.0) - 10.6) < .30) + on_ * ((z > 3034) & (z < 3050)) * (((u + 3.0) % 2.6) < 1.3) * (np.abs(u + 3.0) < 10)
    out = out * (1 - np.clip(dash, 0, 1)[..., None] * .55) + np.array([.96, .90, .66]) * np.clip(dash, 0, 1)[..., None] * .55
    c = smooth(4085, 4125, z) * (1 - smooth(4390, 4425, z)) * np.clip(smooth(.05, .55, n1 * .7 + n2 * .4) * smooth(10, 24, np.abs(u)) + .55 * smooth(34, 60, np.abs(u)), 0, 1)
    rooms_ = ((z > 4112) & (z < 4312)) * (1 - smooth(13, 18, np.abs(u - ru(np.clip(z, 4080, 4356)))))
    c = np.clip(np.maximum(c * .75, rooms_ * (.30 + .35 * n2)), 0, .85)[..., None]
    return out * (1 - c) + np.array([.90, .62, .20]) * (1 + .12 * n2 + .08 * n3)[..., None] * c
