"""The Mary Blizzard, a great ship of oak that the first wave broke in three. Her stern half lies in the left trough, riders go in under the lit cabin windows and out through the torn middle; amidships only
the ribs stand; the fore half lies on the right, her deck is a ramp. Run by frozen_wave_dress.py. Local axes of a hull: x to the right, y up, s along, all in metres."""
OAK, TAR, GOLD, TEAL, PALE = (.78, .62, .46), (1.0, .95, .90), (1.0, .66, .20), (.13, .36, .42), (.86, .80, .70)
CLOTH = {i: [] for i in range(N)}
r_s = np.random.default_rng(44)


def cloth(P, uv0, uv1, sun=1.0, through=.6, wrap=None):
    """A sheet that hangs in the wind: points [down][across], its corner of the picture from uv0 to uv1."""
    P = np.asarray(P, float)
    n, m = P.shape[:2]
    a, b = np.meshgrid(np.linspace(1, 0, n), np.linspace(0, 1, m), indexing="ij")
    uv = np.stack([uv0[0] + (uv1[0] - uv0[0]) * b, uv0[1] + (uv1[1] - uv0[1]) * a], -1)
    K = np.arange(n * m).reshape(n, m)
    q = np.stack([K[:-1, :-1], K[1:, :-1], K[1:, 1:], K[:-1, 1:]], -1).reshape(-1, 4)
    col = np.zeros((n * m, 4)) + [sun, 1, 1, through]
    CLOTH[chunk(P[..., 2].mean())].append((P.reshape(-1, 3), q, uv.reshape(-1, 2), col, grid_normals(P).reshape(-1, 3)))


def sail(a, b, drop, belly, wind, seed=0, sun=1.0, narrow=.0):
    """A torn sail between the two ends of its yard."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t, u = np.meshgrid(np.linspace(0, 1, 7), np.linspace(0, 1, 6), indexing="ij")
    P = a + (b - a) * (.5 + (u - .5) * (1 - narrow * t))[..., None] + np.array([0, -drop, 0]) * t[..., None]
    k = (np.sin(np.pi * u) * .75 + .25) * (np.sin(np.pi * np.minimum(t * .72, 1)) + .3 * t)
    P = P + np.asarray(wind, float) * (belly * (k + .22 * noise(u * 9, t * 9, 4, seed)))[..., None]
    f = (seed % 2) * 1.0
    cloth(P, (.5 * f, 0), (.5 * (1 - f), 1), sun)


def shrouds(top, foot0, foot1, sun=1.0):
    """Ropes from the masthead to the ship's side with their ladders of thin line."""
    t = np.linspace(0, 1, 6)[:, None, None]
    u = np.linspace(0, 1, 4)[None, :, None]
    lo = np.asarray(foot0, float) + (np.asarray(foot1, float) - foot0) * u
    hi = np.asarray(top, float) + (np.asarray(foot1, float) - foot0) * (u - .5) * .10
    cloth(hi + (lo - hi) * t, (.52, 1), (.985, .5), sun, .2)


def rope(a, b, slack=0.0, r=.045, ice_=0, seed=0):
    t = np.linspace(0, 1, 7 if slack else 2)[:, None]
    p = np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t - np.array([0, slack * 4, 0]) * t * (1 - t)
    props[chunk(p[len(p) // 2][2])].tube(p, r, 4, "beam", (.55, .48, .40), cap=False)
    if ice_:
        icicles(p, ice_, 1.1, seed, r=.04)


def lantern(p, big=1.0, light=True, post=None, reach=20, strength=12):
    """A ship's lantern: six panes, a cap, a ring."""
    p, g = np.asarray(p, float), props[chunk(p[2])]
    g.lathe([(.05, .62), (.30, .46), (.36, .40), (.30, .36)], p, 6, "steel", (.50, .36, .16)) if big <= 0 else g.lathe([(.36 * big, .36 * big), (.40 * big, .42 * big), (.12 * big, .72 * big), (.05 * big, .95 * big)], p, 6, "steel", (.50, .36, .16))
    g.lathe([(.12 * big, -.62 * big), (.30 * big, -.48 * big), (.30 * big, -.40 * big)], p, 6, "steel", (.50, .36, .16))
    for k in range(6):
        a, b = -k * np.pi / 3, -(k + 1) * np.pi / 3
        e = lambda q, r, y: p + np.array([math.cos(q) * r, y, math.sin(q) * r]) * big
        shine(g, [e(a, .24, -.42), e(b, .24, -.42), e(b, .32, .38), e(a, .32, .38)], e((a + b) / 2, 1, 0) - p)
        g.beam(e(a, .27, -.44), e(a, .35, .40), .035 * big, .035 * big, "steel", (.40, .28, .12), bevel=0)
    if light:
        LAMPS.append([*p.round(2).tolist(), strength, reach, 2])


def barrel(p, R=None, s=1.0, solid_=True):
    g, R = props[chunk(p[2])], np.eye(3) if R is None else R
    prof = [(0, -.57), (.385, -.60), (.48, -.22), (.48, .22), (.385, .60), (0, .57)]
    g.lathe([(a * s, b * s) for a, b in prof], p, 8, "planks", (.62, .46, .34), R)
    for y in (-.36, .36):
        g.lathe([(.478 * s, (y - .05) * s), (.478 * s, (y + .05) * s)], p, 8, "steel", (.36, .32, .30), R)
    if solid_:
        walls[chunk(p[2])].box(p, (.9 * s, 1.2 * s, .9 * s), "stone", (1, 1, 1), R, 0)


def case(p, R, size=1.3, seed=0, solid_=True):
    """A crate: boards in a frame, a cross brace on every side."""
    g, h = props[chunk(p[2])], size / 2
    t = np.array((.80, .64, .48)) * (.8 + .3 * ((seed * 7) % 5) / 4)
    g.box(p, (size * .94,) * 3, "planks", tuple(t * .85), R, 0)
    Q = lambda *q: p + R @ (np.array(q, float) * h)
    for ax in range(3):
        for s in (-1, 1):
            o1, o2 = np.eye(3)[(ax + 1) % 3], np.eye(3)[(ax + 2) % 3]
            n_ = np.eye(3)[ax] * s
            def batten(u, v, wide, out):  # a board nailed on: only its face, a finger's breadth out
                u, v = np.array(u, float), np.array(v, float)
                k = np.cross(n_, v - u)
                k *= wide / np.linalg.norm(k)
                turn_to(g, [Q(*(u - k + n_ * out)), Q(*(v - k + n_ * out)), Q(*(v + k + n_ * out)), Q(*(u + k + n_ * out))], R @ n_, "planks", tuple(t * 1.1), R @ (v - u))
            for e in (-1, 1):
                batten(n_ + o1 * e * .86 - o2, n_ + o1 * e * .86 + o2, .14, .05), batten(n_ + o2 * e * .86 - o1, n_ + o2 * e * .86 + o1, .14, .045)
            batten(n_ - o1 * .8 - o2 * .8, n_ + o1 * .8 + o2 * .8, .13, .03)
    if solid_:
        walls[chunk(p[2])].box(p, (size,) * 3, "stone", (1, 1, 1), R, 0)


def cannon(p, R, s=1.0):
    g = props[chunk(p[2])]
    M = R @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.0]])  # the barrel lies along R's z
    g.lathe([(0, -1.25), (.12, -1.2), (.10, -1.05), (.30, -1.0), (.31, -.5), (.27, -.45), (.24, .5), (.20, 1.15), (.26, 1.25), (.25, 1.42), (.13, 1.44), (.12, 1.0)], p + R @ np.array([0, .62, .2]) * s, 9, "steel", (.20, .21, .23), M * s)
    for e in (-1, 1):
        g.box(p + R @ np.array([e * .34, .34, -.1]) * s, (.14 * s, .5 * s, 1.7 * s), "planks", (.55, .20, .14), R, 0)
        for z in (-.7, .55):
            g.lathe([(0, -.07), (.22, -.07), (.22, .07), (0, .07)], p + R @ np.array([e * .48, .2, z]) * s, 8, "planks", (.40, .30, .22), R @ np.array([[0, 1, 0], [1, 0, 0], [0, 0, 1.0]]) * s)


class Hull:
    """A side built the way a shipwright does: ribs, planks over them, wales over the planks. P(x, y, s) places a point."""

    def __init__(self, P, half, rows, s0, s1, step=3.4, ends=None, seed=0, holes=.05, ports=None, tint=TAR, top_line=None, inside=True, slits=None):
        self.P, self.half = P, half
        g_h = np.random.default_rng(seed)
        ss = np.linspace(s0, s1, int(round((s1 - s0) / step)) + 1)
        for sd in (-1, 1):
            pt = lambda s, y: P(sd * half(s, y), y, s)
            for j, (y0, y1) in enumerate(zip(rows[:-1], rows[1:])):
                a_end, b_end = ends(j, y0, sd) if ends else (s0, s1)
                for i, (a, b) in enumerate(zip(ss[:-1], ss[1:])):
                    a, b = max(a, a_end), min(b, b_end)
                    if b - a < .3:
                        continue
                    gap = slits(j, i, sd) if slits else 0  # sprung seams: the low sun looks in between the boards
                    q = [pt(a, y0), pt(b, y0), pt(b, y1 - gap), pt(a, y1 - gap)]
                    c = np.mean(q, 0)
                    o = c - P(0, (y0 + y1) / 2, (a + b) / 2)
                    o /= np.linalg.norm(o)
                    g, w = props[chunk(c[2])], walls[chunk(c[2])]
                    port = ports and ports(j, i, sd)
                    if not port and g_h.random() < holes * (1 + 5 * max(0, 1 - min(b_end - b, 99) / 14)):  # stove in: what is left of the boards
                        for e in range(4):
                            y = y0 + (e + .5) * (y1 - y0) / 4
                            for from_, to in ((a, a + g_h.uniform(.05, .45) * (b - a)), (b, b - g_h.uniform(.05, .45) * (b - a))):
                                g.beam(pt(from_, y), pt(to, y) + o * g_h.uniform(-.2, .3), (y1 - y0) / 4 * .94, .12, "beam", tuple(np.array(tint) * g_h.uniform(.8, 1.3)), up=o, bevel=0)
                        continue
                    t = np.array(tint) * g_h.uniform(.84, 1.16)
                    if port:
                        k = .27
                        A, B_ = a + (b - a) * k, b - (b - a) * k
                        for u, v in ((a, A), (B_, b)):
                            turn_to(g, [pt(u, y0), pt(v, y0), pt(v, y1), pt(u, y1)], o, "beam", tuple(t), q[1] - q[0])
                            if inside:
                                turn_to(g, [z - o * .2 for z in (pt(u, y0), pt(v, y0), pt(v, y1), pt(u, y1))], -o, "planks", (.42, .33, .26), q[1] - q[0])
                        yl, yh = y0 + (y1 - y0) * .14, y0 + (y1 - y0) * .84
                        f = [pt(A, yl), pt(B_, yl), pt(B_, yh), pt(A, yh)]
                        for u, v in ((0, 1), (1, 2), (2, 3), (3, 0)):
                            g.beam(f[u] + o * .02, f[v] + o * .02, .16, .34, "planks", (.70, .22, .14), up=o, bevel=0)
                        up_ = (f[3] - f[0]) / np.linalg.norm(f[3] - f[0])
                        g.beam((f[3] + f[2]) / 2 + o * .1, (f[3] + f[2]) / 2 + o * 1.15 + up_ * .55, B_ - A, .12, "beam", tuple(t * 1.2), up=up_, bevel=0)
                        cannon(np.mean(f, 0) - o * .9 - up_ * .75, frame(o), .9)
                        w.poly(q, "stone"), w.poly(q[::-1], "stone")
                        continue
                    turn_to(g, q, o, "beam", tuple(t), q[1] - q[0])
                    if inside:
                        turn_to(g, [z - o * .2 for z in q], -o, "planks", (.42, .33, .26), q[1] - q[0])
                    w.poly(q, "stone"), w.poly(q[::-1], "stone")
                for e, s_ in ((a_end, -1), (b_end, 1)):  # boards that broke at different lengths
                    if ends and (s_ > 0 and e < s1 or s_ < 0 and e > s0):
                        for u in range(4):
                            y = y0 + (u + .5) * (y1 - y0) / 4
                            p = pt(e, y)
                            o = p - P(0, y, e)
                            o /= np.linalg.norm(o)
                            L = g_h.uniform(.3, 3.0)
                            props[chunk(p[2])].beam(pt(e - s_ * .1, y), pt(e + s_ * L, y) + o * g_h.uniform(-.1, .5) * L * .3, (y1 - y0) / 4 * .93, .13, "beam", tuple(np.array(tint) * g_h.uniform(.8, 1.4)), up=o, bevel=0)
        self.ss = ss

    def wale(self, y, a, b, wide=.42, thick=.26, tint=OAK, strip="planks", step=6.0, sides=(-1, 1)):
        n = max(2, int((b - a) / step) + 1)
        for sd in sides:
            p = [self.P(sd * self.half(s, y), y, s) for s in np.linspace(a, b, n)]
            for q, r in zip(p[:-1], p[1:]):
                props[chunk(q[2])].beam(q, r, thick, wide, strip, tint, up=self.P(0, 1, 0) - self.P(0, 0, 0), bevel=0)

    def rib(self, s, y0, y1, w=.42, tint=(.70, .54, .40), inn=.30, sides=(-1, 1), n=4):
        for sd in sides:
            y = np.linspace(y0, y1, n)
            p = [self.P(sd * (self.half(s, q) - inn), q, s) for q in y]
            for q, r in zip(p[:-1], p[1:]):
                props[chunk(q[2])].beam(q, r + (r - q) * .06, w, w * 1.15, "beam", tint, up=self.P(0, 0, 1) - self.P(0, 0, 0), bevel=0)


# ---- the stern half ------------------------------------------------------------------------------
A_, B_s = np.array([-23.0, -252.9, 791.0]), np.array([-3.0, -281.4, 892.0])
RS = frame(B_s - A_) @ np.array([[math.cos(-.05), -math.sin(-.05), 0], [math.sin(-.05), math.cos(-.05), 0], [0, 0, 1.0]])
LS = float(np.linalg.norm(B_s - A_))
PS = lambda x, y, s: A_ + RS @ np.array([x, y, s], float)
_yy = np.array([-3, 0, 3, 6, 10, 13, 16, 20.0])
_xx = np.array([.86, .96, 1.0, 1.0, .95, .88, .83, .79])
halfS = lambda s, y: float((8.8 + 1.7 * smooth(0, 30, s)) * np.interp(y, _yy, _xx))
tear = np.random.default_rng(3).uniform(0, 1, 40)


def endsS(j, y, sd):
    top = 99 if y < 9.9 else (62 if y < 11 else 44 if y < 13 else 23)  # quarterdeck and poop end earlier
    e = min(LS - 2 - 13 * tear[(j * 2 + (sd > 0)) % 40] * (.4 + .06 * max(y, 0)), top + 30 * (y < 11.5))
    return 0.0, e


ROWS = [-3, -1, 1, 3, 5, 7.2, 9.6, 11.6, 13.6, 15.6, 17.6, 19.2]
stern = Hull(PS, halfS, ROWS, 0, LS, ends=endsS, seed=7, holes=.045, ports=lambda j, i, sd: j == 5 and 3 < i < 24 and i % 3 == (1 if sd > 0 else 2), slits=lambda j, i, sd: (.10 + .11 * tear[(j * 7 + i * 3) % 40]) * (1 < j < 6) * (sd < 0 or j > 3))
for y, b, w in ((4.95, LS - 9, .5), (7.4, LS - 12, .34), (9.7, LS - 14, .6), (11.7, 88, .34), (15.6, 42, .34), (19.3, 22, .42)):
    stern.wale(y, 0, b, w, tint=GOLD if y in (7.4, 15.6) else OAK)
for k, s in enumerate(np.arange(3.4, LS + 1, 3.4)):  # frames, the beams of the deck, knees
    stern.rib(s, -3, 9.4 if s < LS - 8 else 9.4 - 4 * tear[k % 40])
    if s < LS - 10:
        c = PS(0, 9.5, s)
        w_ = halfS(s, 9.5) - .3
        g = props[chunk(c[2])]
        broke = k % 7 == 5
        for a, b in (((-w_, -w_ * .25), (w_ * .4, w_)) if broke else ((-w_, w_),)):
            g.beam(PS(a, 9.55, s), PS(b, 9.55 - (.7 if broke else 0), s), .38, .46, "beam", (.66, .50, .37), up=RS[:, 2], bevel=.05)
        for sd in (-1, 1):
            g.beam(PS(sd * (w_ - .1), 7.4, s), PS(sd * (w_ - 2.0), 9.3, s), .26, .30, "beam", (.62, .47, .35), up=RS[:, 2], bevel=0)
for i, (a, b) in enumerate(zip(np.arange(0, LS - 12, 3.4), np.arange(3.4, LS - 8, 3.4))):  # the deck over the riders, open where it is stove in
    for e, (x0, x1) in enumerate(((-1, -.5), (-.5, 0), (0, .5), (.5, 1))):
        gone = (i in (7, 8, 14, 15, 16, 22, 23) and e in (1, 2)) or r_s.random() < .08 + .5 * max(0, (a - LS + 34) / 34)
        q = [PS(x0 * halfS(a, 10), 9.85, a), PS(x0 * halfS(b, 10), 9.85, b), PS(x1 * halfS(b, 10), 9.85, b), PS(x1 * halfS(a, 10), 9.85, a)]
        g, w = props[chunk(q[0][2])], walls[chunk(q[0][2])]
        if gone:
            for z in range(3):  # board ends round the hole
                x = (x0 + (x1 - x0) * (z + .5) / 3)
                g.beam(PS(x * halfS(a, 10), 9.8, a), PS(x * halfS(a, 10), 9.7 - r_s.uniform(0, .5), a + r_s.uniform(.2, 1.5)), .5, .12, "planks", OAK, up=RS[:, 1], bevel=0)
            continue
        turn_to(g, q, RS[:, 1], "planks", (.92, .86, .78), q[1] - q[0]), turn_to(g, [p - RS[:, 1] * .16 for p in q], -RS[:, 1], "planks", (.50, .40, .32), q[1] - q[0])
        w.poly(q, "stone"), w.poly(q[::-1], "stone")
for y, a, b in ((13.4, 0, 44), (17.2, 0, 22)):  # quarterdeck and poop, their fronts with doors and lit windows
    for s0, s1 in zip(np.arange(a, b, 5.5), np.arange(a + 5.5, b + .1, 5.5)):
        q = [PS(-halfS(s0, y), y, s0), PS(-halfS(s1, y), y, s1), PS(halfS(s1, y), y, s1), PS(halfS(s0, y), y, s0)]
        turn_to(props[chunk(q[0][2])], q, RS[:, 1], "planks", (.92, .86, .78), q[1] - q[0]), walls[chunk(q[0][2])].poly(q, "stone"), walls[chunk(q[0][2])].poly(q[::-1], "stone")
    h0 = 9.9 if y < 14 else 13.4
    g = props[chunk(PS(0, y, b)[2])]
    q = [PS(-halfS(b, h0), h0, b), PS(halfS(b, h0), h0, b), PS(halfS(b, y), y, b), PS(-halfS(b, y), y, b)]
    turn_to(g, q, RS[:, 2], "planks", TEAL, q[1] - q[0])
    for x in (-5.6, -3.2, 3.2, 5.6):
        show(g, [PS(x + e, h0 + f, b + .06) for e, f in ((-.7, .8), (.7, .8), (.7, 2.4), (-.7, 2.4))], RS[:, 2], 0)
    g.box(PS(0, h0 + 1.2, b + .08), (1.5, 2.4, .14), "planks", (.55, .30, .18), RS, .03)
    for x in np.arange(-7, 7.1, 1.0):  # the rail along its edge
        g.beam(PS(x, y, b), PS(x, y + 1.0, b), .13, .13, "planks", GOLD, bevel=0)
    g.beam(PS(-7.2, y + 1.05, b), PS(7.2, y + 1.05, b), .22, .14, "planks", OAK, bevel=0)
# the stern itself: broken open at the water, lit above
g, w = props[chunk(A_[2])], walls[chunk(A_[2])]
tr = lambda x, y, o=0.0: PS(x, y, -.55 * max(0, (y - 8)) * .38 - o)  # it leans out over whoever comes
HS = lambda y: halfS(0, y)
for y0, y1, t in ((9.4, 10.2, OAK), (10.2, 13.1, TEAL), (13.1, 14.3, TAR), (14.3, 17.0, TEAL), (17.0, 19.4, TAR)):
    q = [tr(-HS(y0), y0), tr(HS(y0), y0), tr(HS(y1), y1), tr(-HS(y1), y1)]
    turn_to(g, q, -RS[:, 2], "planks" if t != TAR else "beam", t, q[1] - q[0]), turn_to(g, [p + RS[:, 2] * .3 for p in q], RS[:, 2], "planks", (.4, .3, .24), q[1] - q[0])
    w.poly(q, "stone"), w.poly(q[::-1], "stone")
for y0, n, hh in ((10.55, 6, 2.15), (14.65, 5, 1.95)):  # two rows of great windows between pilasters
    W_ = HS(y0) * 2 - 1.6
    for k in range(n):
        x = (k - (n - 1) / 2) * W_ / n
        h = W_ / n * .36
        show(g, [tr(x - h, y0, .06), tr(x + h, y0, .06), tr(x + h, y0 + hh, .06), tr(x - h, y0 + hh, .06)], -RS[:, 2], 0)
        for e in (-1, 1):
            g.beam(tr(x + e * h, y0 - .1, .1), tr(x + e * h, y0 + hh + .1, .1), .14, .2, "planks", GOLD, up=RS[:, 2], bevel=0)
        for yy in (y0 - .08, y0 + hh + .08):
            g.beam(tr(x - h - .1, yy, .12), tr(x + h + .1, yy, .12), .2, .16, "planks", GOLD, up=RS[:, 2], bevel=0)
    for k in range(n + 1):
        x = (k - n / 2) * W_ / n
        g.tube([tr(x, y0 - .3, .16), tr(x, y0 + .1, .2), tr(x, y0 + hh * .5, .24), tr(x, y0 + hh + .25, .22)], [.24, .15, .17, .22], 6, "planks", GOLD)
for k, y in enumerate((9.6, 13.35, 14.2, 17.3)):  # mouldings right across, carried round the corners
    g.beam(tr(-HS(y) - .3, y, .2), tr(HS(y) + .3, y, .2), .5, .34, "planks", (GOLD, OAK, GOLD, OAK)[k], up=RS[:, 2], bevel=.05)
for x in np.arange(-HS(9.6) + .5, HS(9.6) - .3, .62):  # balcony under the lower row
    g.tube([tr(x, 9.75, .95), tr(x, 10.05, .95), tr(x, 10.45, .95)], [.05, .10, .05], 5, "planks", GOLD, cap=False)
g.beam(tr(-HS(9.6), 9.7, .6), tr(HS(9.6), 9.7, .6), 1.0, .18, "planks", OAK, up=RS[:, 1], bevel=.04), g.beam(tr(-HS(9.6), 10.5, .95), tr(HS(9.6), 10.5, .95), .18, .14, "planks", OAK, up=RS[:, 1], bevel=0)
show(g, [tr(-3.3, 13.0, .30), tr(3.3, 13.0, .30), tr(3.3, 14.9, .30 + .1), tr(-3.3, 14.9, .30 + .1)], -RS[:, 2], 3) if False else None
b0, b1 = 13.40, 14.16  # her name
u0, u1, v0, v1 = 776 / 1024, 1016 / 1024, .875 + .125 * (74 / 256), .875 + .125 * (182 / 256)
q = [tr(-2.6, 17.35, .22), tr(2.6, 17.35, .22), tr(2.6, 19.55, .22), tr(-2.6, 19.55, .22)]
n_ = np.cross(q[1] - q[0], q[2] - q[0])
uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
g.face(q if n_ @ RS[:, 2] < 0 else q[::-1], uv if n_ @ RS[:, 2] < 0 else uv[::-1], (1.5, 1.5, 1.5))
g.box(tr(0, 18.45, .10), (5.7, 2.5, .18), "planks", OAK, RS, .04)
for sd in (-1, 1):  # scrolls of carved wood either side, like two breaking waves; the taffrail over them
    a = np.linspace(0, 5.2, 13)
    rr = 1.35 * np.exp(-a * .30)
    c = np.array([4.5, 18.2])
    g.tube([tr(sd * (c[0] + r * math.cos(q)), c[1] + r * math.sin(q), .24) for q, r in zip(a, rr)], .20 * np.linspace(1, .5, 13), 6, "planks", GOLD)
    xs = np.linspace(0, 1, 7)
    top_ = [tr(sd * HS(19) * x, 19.5 + 1.5 * (1 - x ** 2) - .5 * math.sin(np.pi * x), .12) for x in xs]
    g.tube(top_, .22, 6, "planks", GOLD)
    for p, q_, x, x2 in zip(top_[:-1], top_[1:], xs[:-1], xs[1:]):
        turn_to(g, [tr(sd * HS(19) * x, 19.3), tr(sd * HS(19) * x2, 19.3), q_, p], -RS[:, 2], "planks", TEAL), turn_to(g, [tr(sd * HS(19) * x, 19.3, -.15), tr(sd * HS(19) * x2, 19.3, -.15), q_, p], RS[:, 2], "planks", OAK)
    # a gallery that bulges out at the quarter, its windows lit too
    for k, y in enumerate((10.4, 14.5)):
        a = np.linspace(-.5 * np.pi, .5 * np.pi, 6)
        ring = lambda yy, r: [PS(sd * (HS(yy) - .15 + r * math.cos(q)), yy, 3.2 + 2.8 * math.sin(q)) for q in a]
        lo, hi, foot, cap = ring(y, 1.5), ring(y + 2.4, 1.4), ring(y - 1.7, .15), ring(y + 3.5, .1)
        o = RS[:, 0] * sd
        for e in range(5):
            f = [lo[e], lo[e + 1], hi[e + 1], hi[e]]
            m_ = np.mean(f, 0)
            show(g, [m_ + (p - m_) * [.86, .86, .86] + o * .05 for p in f], o, 0)
            for p, q_ in ((lo[e], lo[e + 1]), (hi[e], hi[e + 1])):
                g.beam(p, q_, .26, .22, "planks", GOLD, bevel=0)
            g.beam(lo[e], hi[e], .14, .14, "planks", GOLD, bevel=0)
            turn_to(g, [foot[e], foot[e + 1], lo[e + 1], lo[e]], o - RS[:, 1], "planks", TEAL), turn_to(g, [hi[e], hi[e + 1], cap[e + 1], cap[e]], o + RS[:, 1], "roof", (.8, .9, 1.0))
for x, y, k in ((-5.4, 21.0, 1.25), (0, 22.9, 1.7), (5.4, 21.0, 1.25)):
    g.tube([tr(x, 19.4, .1), tr(x, 20.0, .7), tr(x, y - .9 * k, .8)], .09, 6, "steel", (.36, .27, .13))
    lantern(tr(x, y, .8), k, x == 0, strength=26, reach=40)
LAMPS.append([*(PS(0, 13, -7)).round(2).tolist(), 22, 30, 2]), LAMPS.append([*(PS(0, 7.5, 4)).round(2).tolist(), 12, 26, 2])
for k in range(26):  # round the hole the boards stand broken
    x = -HS(8) + (k + .5) * 2 * HS(8) / 26
    g.beam(tr(x, 9.5), tr(x + r_s.uniform(-.25, .25), 9.5 - r_s.uniform(.25, 1.5) * (1 + 1.2 * abs(x / 9) ** 3), r_s.uniform(-.3, .4)), .62, .14, "beam", tuple(np.array(TAR) * r_s.uniform(.8, 1.3)), up=RS[:, 2], bevel=0)
for sd in (-1, 1):
    for y in np.arange(-1, 9, .55):
        g.beam(tr(sd * (HS(y) + .1), y), tr(sd * (HS(y) - r_s.uniform(.3, 1.4)), y + r_s.uniform(-.2, .2), r_s.uniform(-.4, .5)), .14, .5, "beam", tuple(np.array(TAR) * r_s.uniform(.8, 1.3)), up=RS[:, 1], bevel=0)
icicles([tr(x, 9.3, .9) for x in np.linspace(-8, 8, 9)], 44, 1.9, 3), icicles([tr(x, 13.2, .4) for x in np.linspace(-8, 8, 9)], 18, .8, 4), icicles([tr(x, 17.1, .4) for x in np.linspace(-7, 7, 9)], 16, .8, 5)
# inside: shelves of the old gun deck, guns, casks, lanterns that still burn
for sd in (-1, 1):
    for s in np.arange(6, LS - 18, 6.8):
        if r_s.random() < .2:
            continue
        x0, x1 = halfS(s, 5) - .35, halfS(s, 5) - 2.3
        q = [PS(sd * x0, 5.05, s), PS(sd * x0, 5.05, s + 6.6), PS(sd * x1, 5.05, s + 6.6), PS(sd * x1, 5.05, s)]
        g = props[chunk(q[0][2])]
        turn_to(g, q, RS[:, 1], "planks", OAK, q[1] - q[0]), turn_to(g, [p - RS[:, 1] * .14 for p in q], -RS[:, 1], "planks", (.5, .4, .32), q[1] - q[0])
        g.beam(q[3] - RS[:, 1] * .1, q[2] - RS[:, 1] * .1, .2, .3, "beam", OAK, bevel=0)
        if r_s.random() < .6:
            barrel(PS(sd * (x1 + .75) * 1.0, 5.75, s + r_s.uniform(1, 3)), RS, .95, False), barrel(PS(sd * (x1 + .8), 5.75, s + r_s.uniform(4, 5.6)), RS, .9, False)
    for s in np.arange(9, LS - 14, 9.3):
        icicles([PS(sd * x, 9.2, s) for x in (2, 5, 8)], 5, 1.0, int(s) + sd)
SHAFTS = []  # light that falls in where the deck is gone: from, to, half its width at both ends
_sun = np.array([-.5505, .4204, .7206])
for i in (7, 8, 14, 15, 16, 22, 23):
    for x in (-2.6, 2.4):
        p = PS(x + r_s.uniform(-.8, .8), 9.7, i * 3.4 + 1.7)
        SHAFTS.append([*p, *(p - _sun * 21), .9, 1.9])
for i in range(3, 27, 2):  # and in thin blades through the seams of her sunny side
    p = PS(-halfS(i * 3.4, 6) + .3, (7.1, 4.95)[i % 4 == 1], i * 3.4 + 1.2)
    SHAFTS.append([*p, *(p - _sun * 13), .10, .55])
for k, s in enumerate(np.arange(9, LS - 12, 11)):
    x = 3.6 * (-1) ** k
    p = PS(x, 7.7, s)
    rope(PS(x, 9.4, s), p + [0, .8, 0], 0, .03)
    lantern(p, 1.15, True, strength=24, reach=28)
# snow lies piled against her, as the storm left it
def pile(edge, s0, s1, out, high, seed, step=2.6):
    """Drift along a wall. edge(s): a point of the wall near the snow, out(s): away from it."""
    R_ = []
    for s in np.arange(s0, s1, step):
        e, o = np.asarray(edge(s), float), np.asarray(out(s), float) * [1, 0, 1]
        o /= np.linalg.norm(o)
        fade = smooth(s0 - .5, s0 + 7, s) * smooth(s1 + .5, s1 - 7, s)
        h = high * fade * (.62 + .55 * float(noise(s, s * 0.0, 9.0, seed)) + .25 * float(noise(s, s * 0.0, 3.6, seed + 1)))
        w = 1.4 + 1.9 * max(h, 0)
        row = []
        for t in np.linspace(0, 1, 6):
            p = e + o * (w * t - .5 * (t == 0))
            row.append((p[0], float(rim(p[0], p[2])) + max(h, .02) * (1 - t) ** 1.8 * (1 + .12 * float(noise(s, t * 5, 2.2, seed + 2))) - .16 * t - .02, p[2]))
        R_.append(row)
    R_ = np.array(R_)
    for i in range(len(R_) - 1):
        for j in range(5):
            f = [R_[i, j], R_[i + 1, j], R_[i + 1, j + 1], R_[i, j + 1]]
            turn_to(props[chunk(R_[i, j, 2])], f, (0, 1, 0), "snow", (.98, 1, 1), np.array([0, 0, 1.0]), (R_[i, j, 0] * .13, R_[i, j, 2] * .13))


for sd in (-1, 1):
    pile(lambda s: PS(sd * (halfS(max(s, 0), 1) + (.0 if s > 0 else -.5 * s)), 1, s), -4, LS - 10, lambda s: RS[:, 0] * sd, 2.7, 60 + sd)
# what broke off lies in the way in, and ropes hang from her stern
r_p = np.random.default_rng(5)
for k in range(16):
    sd = (-1) ** k
    s = r_p.uniform(-15, -2.5)
    p = PS(sd * r_p.uniform(7.4, 12.5), 0, s)
    p[1] = float(rim(p[0], p[2])) - .5
    d_ = np.array([sd * r_p.uniform(-.5, .9), r_p.uniform(.12, 1.5), r_p.uniform(-1, 1)])
    d_ /= np.linalg.norm(d_)
    L_ = r_p.uniform(2.0, 5.2)
    props[chunk(p[2])].beam(p, p + d_ * L_, r_p.uniform(.35, .6), .12, "planks" if k % 3 else "beam", tuple(np.array(OAK) * r_p.uniform(.8, 1.3)), bevel=0)
for x, y, x2, s2, sl in ((-7.8, 9.6, -10.5, -9, 1.1), (7.6, 9.6, 11.5, -7, 1.4), (-8.0, 13.2, -8.3, -.8, 1.9), (8.0, 13.2, 7.4, -.9, 2.3)):
    b_ = PS(x2, 0, s2)
    b_[1] = float(rim(b_[0], b_[2])) + (.1 if s2 < -2 else 5.2)
    rope(PS(x, y, -.6), b_, sl, .06, 9, int(x * 3 + 90))
LAMPS.append([*(PS(0, 5.0, -8)).round(2).tolist(), 34, 34, 2]), LAMPS.append([*(PS(0, 4.0, LS - 8)).round(2).tolist(), 20, 24, 2])
# her masts
def mast(base, top, r, yards, wind, P0=None, sun=1.0, sails=True, seed=0, side=None):
    """A mast with its top, its yards askew, what the storm left of the sails."""
    base, top = np.asarray(base, float), np.asarray(top, float)
    d = (top - base) / np.linalg.norm(top - base)
    L, g = np.linalg.norm(top - base), props[chunk(base[2])]
    t = np.linspace(0, 1, 7)
    g.tube(base + d * (t * L)[:, None], r * (1 - .62 * t), 9, "beam", (.86, .72, .56), wobble=.03, seed=seed)
    walls[chunk(base[2])].tube([base, base + d * min(L, 12)], r * 1.1, 6, "stone")
    for y in np.arange(.08, .6, .09):  # iron bands
        g.tube([base + d * L * y, base + d * (L * y + .22)], r * (1 - .62 * y) * 1.09, 9, "steel", (.32, .30, .29), cap=False)
    M = frame(d, (0, 0, 1))[:, [0, 2, 1]] * [1, 1, -1]
    c = base + d * L * .56
    g.lathe([(r * .7, -.5), (1.5, 0), (1.65, .10), (1.65, .26), (r * .6, .26)], c, 12, "planks", OAK, M)
    for a in np.arange(8) * np.pi / 4:
        g.beam(c + M @ [1.55 * math.cos(a), .2, 1.55 * math.sin(a)], c + M @ [1.62 * math.cos(a), 1.1, 1.62 * math.sin(a)], .08, .08, "planks", OAK, bevel=0)
    for k, (y, half, turn, dip, drop) in enumerate(yards):
        o = base + d * L * y
        e = np.array([math.cos(turn), math.sin(dip), math.sin(turn)])
        a, b = o - e * half + np.asarray(wind) * r, o + e * half + np.asarray(wind) * r
        tt = np.linspace(-1, 1, 7)
        g.tube(o + e * (tt * half)[:, None] + np.asarray(wind) * r, .30 * (half / 9) * (1.05 - .55 * np.abs(tt)), 7, "beam", (.78, .64, .50))
        icicles([a, b], int(half * 1.3), .9, seed + k)
        if drop and sails:
            sail(a * .94 + b * .06 - [0, .15, 0], a * .06 + b * .94 - [0, .15, 0], drop, half * .30, wind, seed + k, sun, .12)
        rope(a, c + d * 4 if y > .5 else c, 0, .035), rope(b, c + d * 4 if y > .5 else c, 0, .035)
    return c, d, L


wind_ = np.array([.55, .05, .83])
for s, h, r, lean, yards in ((26, 34, .62, (.05, -.04), ((.42, 7.5, .22, .10, 8.5), (.72, 5.4, .35, -.16, 7.0))), (64, 46, .85, (-.07, .10), ((.36, 11.5, -.12, -.06, 0), (.60, 9.0, .10, .22, 11.0), (.82, 6.0, -.35, .10, 7.0)))):
    y0 = 9.8 if s > 44 else 13.4
    base = PS(0, y0 - .5, s)
    top = base + (RS[:, 1] * .35 + np.array([0, .65, 0]) + RS[:, 0] * lean[0] + RS[:, 2] * lean[1]) * h
    c, d, L = mast(base, top, r, yards, wind_, seed=int(s))
    for sd in (-1, 1):
        shrouds(c - d * .4, PS(sd * (halfS(s, y0 + 1.6) + .1), y0 + 1.7, s + .5), PS(sd * (halfS(s, y0 + 1.6) + .1), y0 + 1.7, s + 8.5))
        rope(top - d * 2, PS(sd * halfS(s, y0 + 1.6), y0 + 1.7, s + 10), .0, .04)
    if s < 40:
        rope(top - d, PS(0, 44, 66), 1.4, .05, 9, 3)
rope(PS(0, 40, 62), PS(10, 0, LS + 3), 2.0, .06, 14, 8)  # the stay that held the foremast, torn, frozen as it fell
busy.extend((float(PS(0, 0, s)[0]), float(PS(0, 0, s)[2]), 14) for s in range(-6, int(LS) + 8, 7))

# ---- the middle: a raft of deck, and the bare ribs of the ship to both sides ----------------------------
d = deck["boxes"]
P0 = lambda z, x=0.0, y=0.0: np.array([float(vc.centre(z)) + float(d["u"](z)) + x, float(d["y"](z)) + y, z])
zz = np.linspace(d["z0"], d["z1"], 13)
qs = np.linspace(-1, 1, 7)
for a, b in zip(zz[:-1], zz[1:]):
    g, w = props[chunk(a)], walls[chunk(a)]
    for q0, q1 in zip(qs[:-1], qs[1:]):
        f = [P0(z, q * d["w"], float(SR.deck_bank(d, q, z))) for z, q in ((a, q0), (b, q0), (b, q1), (a, q1))]
        turn_to(g, f, (0, 1, 0), "snow" if abs(q0 + q1) > 1.2 else "planks", (.98, .96, .92), f[1] - f[0]), turn_to(w, f, (0, 1, 0), "stone")
    f = [P0(a, -d["w"], -.3), P0(b, -d["w"], -.3), P0(b, d["w"], -.3), P0(a, d["w"], -.3)]
    turn_to(g, f, (0, -1, 0), "planks", (.5, .4, .32), f[1] - f[0]), turn_to(w, f, (0, -1, 0), "stone")
    for sd in (-1, 1):
        f = [P0(a, sd * d["w"], -.32), P0(b, sd * d["w"], -.32), P0(b, sd * d["w"], float(SR.deck_bank(d, 1, b))), P0(a, sd * d["w"], float(SR.deck_bank(d, 1, a)))]
        turn_to(g, f, (sd, 0, 0), "snow", (.95, .98, 1)), turn_to(w, f, (sd, 0, 0), "stone")
        g.beam(P0(a, sd * (d["w"] + .05), -.25), P0(b, sd * (d["w"] + .05), -.25), .25, .4, "beam", OAK, bevel=0)
    m_ = (a + b) / 2
    g.beam(P0(m_, -d["w"] - r_s.uniform(.3, 1.8), -.55), P0(m_, d["w"] + r_s.uniform(.3, 1.8), -.55), .36, .44, "beam", (.66, .50, .37), up=(0, 0, 1), bevel=0)
for x in np.arange(-d["w"] + .3, d["w"], .56):  # the end: boards of every length
    L = r_s.uniform(.2, 1.7)
    props[chunk(d["z1"])].beam(P0(d["z1"] - .2, x, -.1), P0(d["z1"], x, -.1) + [0, -.12 * L + .02, L], .52, .13, "planks", tuple(np.array(OAK) * r_s.uniform(.85, 1.2)), bevel=0)
icicles([P0(d["z1"], x, -.3) for x in (-7, 0, 7)], 22, 1.6, 9)
k = 0
for z in np.arange(822, 846, 2.1):  # it lies on the cargo
    for x in (-5.6, -3.6, -1.4, .9, 3.0, 5.2):
        p = P0(z, x + r_s.uniform(-.2, .2), -.8)
        lo = gy(p[0], z)
        k += 1
        if p[1] - lo < .7 or abs(x) < 4.5 and z < 842:
            continue
        for lv in range(int((p[1] - lo) / 1.35) + 1):
            q = np.array([p[0], p[1] - .7 - lv * 1.36, z])
            case(q, rot_y(r_s.uniform(-9, 9)), 1.34, k + lv, lv == 0) if (k + lv) % 3 else barrel(q, None, 1.1, lv == 0)
midP = lambda x, y, s: np.array([float(vc.centre(s)) + float(np.interp(s, (756, 800, 850, 900), (4, 0, .5, 2))) + x, float(rim(float(vc.centre(s)), s)) + y, s])
halfM = lambda s, y: float(np.interp(y, (-3, 0, 2.5, 5, 8, 11), (7.5, 9.2, 10.0, 10.3, 10.0, 9.4)) * (1 - .10 * smooth(840, 900, s)))
cage = Hull.__new__(Hull)
cage.P, cage.half = midP, halfM
for k, s in enumerate(np.arange(770, 893, 5.2)):
    for sd in (-1, 1):
        top = 11 * (.45 + .55 * abs(math.sin(k * 1.7 + sd))) * (1 - .3 * smooth(860, 893, s))
        if sd > 0 and s > 800:  # there the fore half lies close by
            top = min(top, 7)
        cage.rib(s, -2.5, top, .55, (.78, .62, .47), 0.0, (sd,), 6)
        p = midP(sd * halfM(s, top), top, s)
        icicles([midP(sd * (halfM(s, top) - .3), top - .2, s), midP(sd * halfM(s, top * .8), top * .8, s)], 3, .8, k)
for y, a, b in ((1.4, 772, 868), (4.2, 784, 838)):
    for sd in (-1, 1):
        for q, r in zip(np.arange(a, b, 5.2), np.arange(a + 5.2, b + 5.2, 5.2)):
            if r_s.random() < .7:
                props[chunk(q)].beam(midP(sd * (halfM(q, y) + .3), y, q), midP(sd * (halfM(r, y) + .3), y, r), .14, .55, "beam", tuple(np.array(TAR) * r_s.uniform(.9, 1.3)), bevel=0)
busy.extend((float(vc.centre(z)), z, 12) for z in range(766, 900, 6))

# ---- the fore half: a deck to ride up, bulwarks, the foremast, the bow ------------------------------------
d = deck["ship_deck"]
zb = d["z1"] + 13.0
cx = lambda z: float(vc.centre(min(z, d["z1"]))) + float(d["u"](min(z, d["z1"]))) + (z - d["z1"]) * .22 * (z > d["z1"])
dy = lambda z: float(d["y"](z)) if z <= d["z1"] else float(d["y"](d["z1"])) - (z - d["z1"]) * .42
PF = lambda x, y, s: np.array([cx(s) + x, dy(s) + y, s])
sharp = lambda s: math.sqrt(max(0.0, 1 - max(0.0, (s - d["z1"] + 5) / 18.4) ** 2.2))
halfF = lambda s, y: float((d["w"] + .25) * (sharp(s) * (1 - .035 * max(0, y)) if y > -2 else sharp(s + min(6, -(y + 2) * .5)) * np.interp(-y, (2, 5, 8, 12), (1.0, .96, .86, .62))) + .05)
low = lambda s: dy(s) - float(rim(cx(s), s))
tearF = np.random.default_rng(12).uniform(0, 1, 40)


def endsF(j, y, sd):
    a = d["z0"] + 3 + 9 * tearF[j * 2 + (sd > 0)] + (0 if y > -2 else 0)
    return a, (d["z1"] - 4 - 3 * tearF[j + 9] if y > -.5 else d["z1"] - 1 if y > -1.5 else zb)  # nothing stands in the way at the bow


fore = Hull(PF, halfF, [-13, -11, -9, -7, -5, -3, -1, .9, 2.9], d["z0"], zb, ends=endsF, seed=19, holes=.03, ports=lambda j, i, sd: j == 5 and 14 < i < 37 and i % 4 == 1, inside=False)
for y, w in ((-.9, .55), (-3.1, .4), (-5.0, .5)):
    fore.wale(y, d["z0"] + 12, zb - 1, w, tint=GOLD if y == -3.1 else OAK)
for sd in (-1, 1):
    fore.wale(3.0, d["z0"] + 10, d["z1"] - 8, .20, .55, OAK, sides=(sd,))
    for z in np.arange(d["z0"] + 9, d["z1"] - 6, 3.4):  # posts of the bulwark, seen from the deck
        g = props[chunk(z)]
        g.beam(PF(sd * (halfF(z, 1) - .12), float(SR.deck_bank(d, 1, z)) - .3, z), PF(sd * (halfF(z, 2.9) - .12), 2.95, z), .26, .24, "beam", OAK, up=(0, 0, 1), bevel=0)
    for a, b in zip(np.arange(d["z0"] + 9, d["z1"] - 9, 3.4), np.arange(d["z0"] + 12.4, d["z1"] - 5, 3.4)):  # and its inner side
        q = [PF(sd * (halfF(z, y) - .08), y, z) for z, y in ((a, .2), (b, .2), (b, 2.9), (a, 2.9))]
        turn_to(props[chunk(a)], q, (-sd, 0, 0), "planks", (.62, .24, .16), q[1] - q[0])
for a, b in zip(np.linspace(d["z1"] - 1.2, zb - .3, 9)[:-1], np.linspace(d["z1"] - 1.2, zb - .3, 9)[1:]):  # the edge of the bow, level with the deck
    for sd in (-1, 1):
        g = props[chunk(a)]
        turn_to(g, [PF(sd * halfF(a, -1), -1.1, a), PF(sd * halfF(b, -1), -1.1, b), PF(sd * halfF(b, 0), .02, b), PF(sd * halfF(a, 0), .02, a)], (sd, 0, .3), "beam", TAR, PF(0, 0, b) - PF(0, 0, a))
        g.beam(PF(sd * halfF(a, 0), .02, a), PF(sd * halfF(b, 0), .02, b), .34, .16, "planks", GOLD, up=(0, 1, 0), bevel=0)
zz = np.concatenate([np.linspace(d["z0"], d["z1"], 38), np.linspace(d["z1"], zb - .4, 6)[1:]])
for a, b in zip(zz[:-1], zz[1:]):
    g, w = props[chunk(a)], walls[chunk(a)]
    for q0, q1 in zip((-1, -.88, -.765, -.38, 0, .38, .765, .88), (-.88, -.765, -.38, 0, .38, .765, .88, 1)):
        bank = lambda z, q: float(SR.deck_bank(d, q, z)) if z <= d["z1"] else 0.0
        half_ = lambda z: d["w"] if z <= d["z1"] else halfF(z, -.5)
        f = [PF(q * half_(z), bank(z, q), z) for z, q in ((a, q0), (b, q0), (b, q1), (a, q1))]
        turn_to(g, f, (0, 1, 0), "snow" if abs(q0 + q1) > 1.5 else "planks", (.98, .95, .90), f[1] - f[0]), turn_to(w, f, (0, 1, 0), "stone")
r_b = np.random.default_rng(77)
for q in np.linspace(-.97, .97, 27):  # her torn end: boards of every length lie out over the snow
    z1, z0 = d["z0"] + r_b.uniform(3, 9), d["z0"] - r_b.uniform(-1.5, 4.5) * (1 - .5 * abs(q))
    n_ = np.linspace(z1, z0, 5)
    x = q * d["w"]
    y = [max(dy(max(z, d["z0"])) + float(SR.deck_bank(d, q, z)), float(rim(cx(z) + x, z))) + .035 for z in n_]
    x2 = x + r_b.uniform(-.5, .5)
    P_ = [np.array([cx(z) + x + (x2 - x) * t, h, z]) for z, h, t in zip(n_, y, np.linspace(0, 1, 5))]
    for u_, v_ in zip(P_[:-1], P_[1:]):
        props[chunk(z1)].beam(u_, v_, .70, .07, "planks", tuple(np.array((.98, .95, .90)) * r_b.uniform(.72, 1.0)), up=(0, 1, 0), bevel=0)
for z in np.arange(d["z0"] + 6, d["z1"], 6.8):  # what one sees of her from below
    g = props[chunk(z)]
    turn_to(g, [PF(-halfF(z, -1), -.5, z), PF(halfF(z, -1), -.5, z), PF(halfF(z + 6.8, -1), -.5, z + 6.8), PF(-halfF(z + 6.8, -1), -.5, z + 6.8)], (0, -1, 0), "planks", (.4, .3, .24))
p = [PF(0, y, zb + .2 + k) for y, k in ((-11, -4.5), (-8, -1.8), (-6, -.6), (-4.2, .3), (-2.9, 1.1))]  # stem, scroll for a figurehead, the stump of the bowsprit
g = props[chunk(zb)]
for q, r in zip(p[:-1], p[1:]):
    g.beam(q, r + (r - q) * .05, .6, 1.0, "beam", OAK, up=(0, 0, 1), bevel=.08)
a = np.linspace(-1.2, 5.6, 17)
c = p[-1] + [0, -.4, 1.5]
g.tube([c + np.array([0, math.sin(-q + 2.2), math.cos(-q + 2.2)]) * 1.9 * math.exp(-.24 * (q + 1.2)) for q in a], np.linspace(.46, .16, 17), 8, "planks", GOLD)
g.tube([PF(0, -1.0, zb - 3), PF(.4, -1.3, zb + 1.8), PF(1.2, -2.6, zb + 4.6)], [.62, .55, .5], 9, "beam", (.8, .66, .52))
for e in range(7):
    q = PF(1.2 + .3 * math.cos(e * .9), -2.6 + .3 * math.sin(e * .9), zb + 4.5)
    g.tube([q, q + [.2, -.35, r_s.uniform(.5, 1.7)]], [.13, .02], 4, "beam", (1, .85, .66))
icicles([PF(x * halfF(zb - 6, -1), -1.2, zb - 6 + abs(x) * -5) for x in (-1, -.5, .5, 1)], 10, 1.5, 21)
for sd in (-1, 1):  # her anchors
    q = PF(sd * (halfF(884, -2) + .45), -1.6, 884)
    g = props[chunk(884)]
    g.tube([q, q + [0, -4.2, 0]], .17, 7, "steel", (.34, .30, .28)), g.beam(q + [0, -.3, -1.5], q + [0, -.3, 1.5], .32, .34, "beam", OAK, bevel=0)
    a = np.linspace(-1.15, 1.15, 9)
    g.tube([q + [0, -2.9 - 1.5 * math.cos(e), 2.0 * math.sin(e)] for e in a], .18 - .06 * np.abs(a), 6, "steel", (.34, .30, .28))
    for e in (-1, 1):
        g.beam(q + [0, -3.6, e * 1.75], q + [0, -2.7, e * 1.62], .7, .12, "steel", (.34, .30, .28), bevel=0)
base = PF(8.3, -.5, 836)
c, dr, L = mast(base, base + np.array([.17, .97, .05]) * 38, .78, ((.40, 10.5, .05, .20, 0), (.62, 8.6, .16, -.12, 10.5), (.84, 5.6, -.1, .14, 6.5)), wind_, seed=77)
shrouds(c - dr * .3, PF(halfF(838, 2.9) + .2, 3.0, 838), PF(halfF(846, 2.9) + .2, 3.0, 847))
for z in (812, 884):
    rope(c + dr * 12, PF(-halfF(z, 2.9), 3.0, z), .9, .05, 8, z)
for z, x in ((800, 8.0), (824, -8.0), (858, 8.0), (872, -8.0)):  # lanterns on posts along her side
    q = PF(x * 1.13, 3.0, z)
    props[chunk(z)].tube([q, q + [0, 1.4, 0], q + [-.45 * np.sign(x), 1.7, 0]], .06, 5, "steel", (.36, .27, .13))
    lantern(q + [-.5 * np.sign(x), 1.05, 0], .8, strength=9, reach=16)
for z in np.arange(d["z0"], zb, 7):
    busy.append((cx(z), z, 13))
CAVES.append((791, 892, lambda z: road["hull"]["u"](z), 11))

for sd in (-1, 1):
    pile(lambda s: PF(sd * halfF(s, max(-11.5, float(rim(cx(s) + sd * 8, s)) - dy(s))), float(rim(cx(s) + sd * 8, s)) - dy(s), s), d["z0"] + 24, zb - 4, lambda s: np.array([sd, 0, 0]), 2.4, 70 + sd)

# ---- what the sea took off her ---------------------------------------------------------------------------
def litter(z, u, up=-.25):
    q = X3(z, u, up)
    return q if min(math.hypot(u - float(f(k)), k - z) for f in WAYS for k in (z - 5, z, z + 5)) > 7 and not any(math.hypot(q[0] - bx, z - bz) < br * .7 for bx, bz, br in busy) else None


for z, u, kind in ((676, -30, 0), (690, -36, 1), (704, 32, 2), (722, -34, 0), (736, 4, 1), (744, 43, 0), (752, -40, 2), (766, 42, 1), (912, 30, 0), (926, 12, 1), (934, -34, 2), (946, 28, 1), (958, 14, 0), (972, -32, 1), (1000, 24, 0), (1068, 38, 1), (1090, -28, 0), (1210, 40, 1), (1340, 24, 0), (1340 + K_, 24, 0), (1460 + K_, -30, 1), (232, -30, 1), (226, 33, 0), (640, 34, 0), (612, 24, 1)):
    p = litter(z, u)
    if p is None:
        continue
    if kind < 2:  # a cluster of casks and crates, half sunk in the snow
        for e in range(int(r_s.integers(3, 6))):
            q = X3(z + r_s.uniform(-2.2, 2.2), u + r_s.uniform(-2.2, 2.2), r_s.uniform(-.1, .4))
            R = turned(r_s.uniform(0, 360), r_s.uniform(-35, 35), r_s.uniform(-35, 35))
            case(q, R, r_s.uniform(1.0, 1.5), e) if (e + kind) % 2 else barrel(q, R @ turned(0, 90 * (e % 2)), 1.1)
    else:  # a broken yard with a rag of sail
        a = p + [-5, 1.0, -2]
        b = p + [5, 3.4, 2.5]
        props[chunk(z)].tube([a, (a + b) / 2, b], [.28, .25, .14], 7, "beam", (.78, .64, .50))
        sail(a * .8 + b * .2, b, 3.0, 1.0, (.2, 0, .9), int(z), .8)
    busy.append((p[0], z, 6))


def rowboat(z, u, yaw, pitch, roll, tint, L=6.2, oars=True):
    """A ship's boat, clinker built."""
    p, R, g = X3(z, u, .35), turned(yaw, pitch, roll), props[chunk(z)]
    P = lambda *q: p + R @ np.array(q, float)
    t = np.linspace(-1, 1, 8)
    half = .98 * np.sqrt(np.clip(1 - np.abs(t) ** np.where(t > 0, 2.2, 5), .0, 1)) + .04
    sheer = .95 + .42 * np.maximum(0, t) ** 2 + .12 * t ** 2
    prof = [(0, 0), (.52, .10), (.80, .34), (.94, .66), (1.0, 1.0)]
    for sd in (-1, 1):
        F = np.array([[P(sd * half[i] * a + sd * .02 * k, sheer[i] * b, t[i] * L / 2 + .25 * b * max(0, t[i]) ** 4) for k, (a, b) in enumerate(prof)] for i in range(8)])
        for i in range(7):
            for j in range(4):
                q = [F[i, j], F[i + 1, j], F[i + 1, j + 1], F[i, j + 1]]
                o = R @ np.array([sd * .9, -.4, 0])
                turn_to(g, q, o, "planks", tint if j > 1 else PALE, q[1] - q[0]), turn_to(g, [e - o * .05 for e in q], -o, "planks", (.60, .46, .34), q[1] - q[0])
            g.beam(F[i, 4], F[i + 1, 4], .12, .10, "planks", OAK, bevel=0)
    for z_ in (-1.7, -.2, 1.3):
        g.beam(P(-.86, .62, z_), P(.86, .62, z_), .3, .07, "planks", OAK, bevel=0)
    turn_to(g, [P(-.7, .42, -L * .46), P(.7, .42, -L * .46), P(.7, .46, L * .34), P(-.7, .46, L * .34)], R[:, 1], "snow")
    if oars:
        g.tube([P(.3, .8, -2.4), P(.75, .95, 1.6)], .04, 5, "beam", OAK), g.box(P(.8, .97, 1.95), (.16, .04, .7), "planks", OAK, R, 0)
    walls[chunk(z)].box(P(0, .5, 0), (1.7, 1.0, L * .8), "stone", (1, 1, 1), R, 0)
    busy.append((p[0], z, 5))


for z, u, yaw, pt, rl, t in ((262, 30, 40, -8, 24, (.20, .42, .52)), (664, -34, -60, 6, -34, (.74, .40, .16)), (1002, -30, 20, -16, 18, (.24, .46, .34)), (1108, 34, 110, 4, -26, (.68, .24, .17)), (1336, -30, -24, -6, 26, (.20, .42, .52)), (1470 + K_, 36, 60, 10, -16, (.24, .46, .34))):
    if litter(z, u) is not None:
        rowboat(z, u, yaw, pt, rl, t)
