"""The Village Run's big pieces: the stone viaduct with its train, the old mine on the Wolf Cut, the frozen falls, the balloons.
Run by village_dress.py inside slope_build.py's own names. What moves goes into its own meshes (Movers), moved by AlpMover.shader; where they stand is in movers.json."""
MOVERS, LAMPS = [], []  # (name, geometry, phases, smooth), and lamps that exist only for the bake: x, y, z, strength, reach, 2 for a lantern


def facing(g, q, out, strip, tint=(1, 1, 1), along=None, off=(0, 0)):
    """A flat face that looks the wanted way."""
    q = np.asarray(q, float)
    n = np.cross(q[1] - q[0], q[2] - q[0]) + (np.cross(q[2] - q[0], q[3] - q[0]) if len(q) > 3 else 0)
    if np.linalg.norm(n) < 1e-6:
        return
    g.poly(q if n @ out > 0 else q[::-1], strip, tint, along, off)


class Masonry:
    """Stone walls in one upright frame: a runs along the wall, y up, s through it. Courses are one metre high, so the stones keep their size."""

    def __init__(self, g, origin, A, S):
        self.g, self.o, self.A, self.S, self.U = g, np.asarray(origin, float), np.asarray(A, float), np.asarray(S, float), np.array([0, 1.0, 0])

    def P(self, a, y, s):
        return self.o + self.A * a + self.U * y + self.S * s

    def wall(self, a0, a1, y0, y1, s, look, openings=(), low=None, step=1.0, tint=(1, 1, 1)):
        """A face with round-headed openings (middle, radius, springing). low(a): nothing is built below the ground."""
        half = lambda c, r, sp, y: r if y <= sp else math.sqrt(max(0.0, r * r - (y - sp) ** 2))
        for k in range(int(round((y1 - y0) / step))):
            ya, yb = y0 + k * step, y0 + (k + 1) * step
            ea, eb = [a0], [a0]
            for c, r, sp in openings:
                wa, wb = half(c, r, sp, ya), half(c, r, sp, yb)
                ea += [c - wa, c + wa]
                eb += [c - wb, c + wb]
            ea.append(a1)
            eb.append(a1)
            for i in range(0, len(ea), 2):
                p, q = min(ea[i], eb[i]), max(ea[i + 1], eb[i + 1])
                n = max(1, int((q - p) / 9))
                for e in range(n):
                    t0, t1 = e / n, (e + 1) / n
                    c4 = [(ea[i] + (ea[i + 1] - ea[i]) * t0, ya), (ea[i] + (ea[i + 1] - ea[i]) * t1, ya), (eb[i] + (eb[i + 1] - eb[i]) * t1, yb), (eb[i] + (eb[i + 1] - eb[i]) * t0, yb)]
                    if low is not None and yb < min(low(c4[0][0]), low(c4[1][0])) - 1.2:
                        continue
                    facing(self.g, [self.P(a, y, s) for a, y in c4], self.S * look, "stone", tuple(np.array(tint) * (.94 + .08 * ((k * 7 + e * 3 + i) % 5) / 4)), self.A, (0, .999 * (k % 2)))

    def block(self, a0, a1, y0, y1, s0, s1, **more):
        """A pier: four faces in courses."""
        for s, look in ((s0, -1), (s1, 1)):
            self.wall(a0, a1, y0, y1, s, look, **more)
        side = Masonry(self.g, self.o, self.S, self.A)
        for a, look in ((a0, -1), (a1, 1)):
            side.wall(s0, s1, y0, y1, a, look, step=more.get("step", 1.0), low=(lambda _, a=a: more["low"](a)) if more.get("low") else None, tint=more.get("tint", (1, 1, 1)))

    def barrel(self, c, r, sp, s0, s1, n, low=None, foot=None, strip="stone", tint=(1, 1, 1), ring=0.0, out=.16):
        """The inside of a round-headed opening, and a ring of cut stones round it."""
        th = np.linspace(0, math.pi, n + 1)
        pts = [(c - r * math.cos(t), sp + r * math.sin(t)) for t in th]
        if foot is not None:
            down = lambda a: list(np.arange(foot(a), sp, 2.0)) if foot(a) < sp else []
            pts = [(c - r, y) for y in down(c - r)] + pts + [(c + r, y) for y in down(c + r)[::-1]]
        mid = self.P(c, sp, 0)
        for k, (p, q) in enumerate(zip(pts[:-1], pts[1:])):
            f = [self.P(p[0], p[1], s0), self.P(p[0], p[1], s1), self.P(q[0], q[1], s1), self.P(q[0], q[1], s0)]
            m = np.mean(f, 0)
            facing(self.g, f, self.P(c, min((p[1] + q[1]) / 2, sp), 0) * [1, 1, 1] - m + self.S * ((m - mid) @ self.S), strip, tint, self.S, (0, .999 * (k % 2)))
        if ring:
            for k in range(n):
                t0, t1 = th[k] + .012, th[k + 1] - .012
                R = lambda t, d, s: self.P(c - (r + d) * math.cos(t), sp + (r + d) * math.sin(t), s)
                shade = tuple(np.array((1.08, 1.05, 1.0)) * (.9 + .16 * ((k * 5) % 7) / 6))
                for s, look in ((s0 - out, -1), (s1 + out, 1)):
                    b = s - look * out
                    facing(self.g, [R(t0, -.06, s), R(t1, -.06, s), R(t1, ring, s), R(t0, ring, s)], self.S * look, "stone", shade)
                    for d, sg in ((-.06, -1), (ring, 1)):
                        radial = R((t0 + t1) / 2, d + 1, s) - R((t0 + t1) / 2, d, s)
                        facing(self.g, [R(t0, d, s), R(t1, d, s), R(t1, d, b), R(t0, d, b)], radial * sg, "stone", shade)


# ---- the viaduct over the Pipe: one great arch, small ones at its shoulders, a tunnel mouth in either wall, and the red train ----------------
def viaduct(z0, up, big=25.0, left=-47.0, right=38.5):
    i, x0, yaw = chunk(z0), float(vc.centre(z0)), math.radians(float(vc.yaw(z0)))
    A, S = np.array([math.cos(yaw), 0, -math.sin(yaw)]), np.array([math.sin(yaw), 0, math.cos(yaw)])
    o = np.array([x0, gy(x0, z0), z0])
    low = lambda a: min(gy(*(o + A * a + S * s)[[0, 2]]) for s in (-3.4, 0, 3.4)) - o[1]
    g, w = props[i], 3.0
    top = up - .6
    crown = top - 2.0
    arches = [(-(big + 3.4 + 4.6), 4.6, crown - 4.6), (0.0, big, crown - big), (big + 3.4 + 4.6, 4.6, crown - 4.6)]
    base = math.floor(min(low(a) for a in np.arange(left, right, 3))) - 2
    y0 = top - math.ceil(top - base)
    for m, coarse in ((Masonry(g, o, A, S), False), (Masonry(walls[i], o, A, S), True)):
        for s, look in ((-w, -1), (w, 1)):
            m.wall(left - 3, right + 3, y0, top, s, look, arches, low, 1.0)
        for c, r, sp in arches:
            m.barrel(c, r, sp, -w, w, 14 if coarse else 30 if r > 9 else 10, foot=lambda a: max(y0, low(a) - 1.5), tint=(.86, .86, .92), ring=0 if coarse else 1.25 if r > 9 else .7)
        for a in (-(big + 1.7), big + 1.7):  # the great piers stand out from the wall and carry a small look-out
            m.block(a - 1.5, a + 1.5, y0, top, -w - .7, w + .7, low=low, tint=(1.04, 1.02, 1.0))
        facing(m.g, [m.P(left - 3, up + .03, -w - .5), m.P(left - 3, up + .03, w + .5), m.P(right + 3, up + .03, w + .5), m.P(right + 3, up + .03, -w - .5)], m.U, "snow")
    m = Masonry(g, o, A, S)
    M = np.stack([-S, m.U, A], 1)  # right-handed, or every block would stand inside out
    for sg in (-1, 1):
        g.beam(m.P(left - 3, top + .3, sg * (w + .25)), m.P(right + 3, top + .3, sg * (w + .25)), .9, .6, "stone", (1.1, 1.08, 1.04), bevel=0)
        for a in np.arange(left, right, 2.1):  # corbels under the cornice
            g.box(m.P(a, top - .28, sg * (w + .28)), (.62, .56, .55), "stone", (.95, .93, .92), M, 0)
        for y in (crown - big,):  # a course of longer stones where the great arch springs
            for a in (-(big + 1.7), big + 1.7):
                g.beam(m.P(a - 1.9, y, sg * (w + .7)), m.P(a + 1.9, y, sg * (w + .7)), .5, .6, "stone", (1.12, 1.1, 1.05), bevel=0)
        g.beam(m.P(left - 3, up + .5, sg * (w + .3)), m.P(right + 3, up + .5, sg * (w + .3)), .42, 1.0, "stone", (1.0, .98, .97), bevel=0)
        for k, a in enumerate(np.arange(left - 1, right - 4, 7.1)):
            g.soft_slab(m.P(a + 3.5, up + .98, sg * (w + .3)), (.62, .26, 7.0), M, (1, 4), .12, seed=k + 40 * sg)
        for a in (-(big + 1.7), big + 1.7):
            g.box(m.P(a, up + .6, sg * (w + .95)), (.5, 1.5, 3.4), "stone", (1.06, 1.04, 1.0), M, 0)
            g.soft_slab(m.P(a, up + 1.33, sg * (w + .75)), (1.2, .34, 3.7), M, (2, 3), .14, seed=int(a) + sg)
        g.tube([m.P(left - 5, up + .16, sg * .72), m.P(right + 5, up + .16, sg * .72)], .07, 4, "steel", (.5, .47, .45), cap=False)
    r = np.random.default_rng(77)
    for k in range(80):  # icicles under the great arch and the cornice
        if k < 46:
            t = r.uniform(.22, .78) * math.pi
            q = m.P(-big * math.cos(t), crown - big + big * math.sin(t), r.uniform(-w, w))
        else:
            q = m.P(r.uniform(left + 3, right - 3), top, r.choice((-1, 1)) * (w + .6))
        ln = r.uniform(.5, 1.5) * (1.9 if r.random() < .3 else 1)
        g.lathe([(0, -ln), (.05 + ln * .025, -ln * .45), (.09 + ln * .06, .35)], q, 5, "snow", ICICLE)
    for a, look in ((left, 1), (right, -1)):  # tunnel mouths
        Q = Masonry(g, o + A * a, S * look, A * look)
        R, sp = 2.75, up + 2.3
        Q.wall(-5, 5, up - 1, up + 8, 0, 1, ((0, R, sp),), tint=(1.03, 1.0, .98))
        Q.barrel(0, R, sp, -9, 0, 12, foot=lambda _: up - .4, tint=(.10, .10, .12), ring=.85, out=.2)
        facing(g, [Q.P(-4, up - 1, -8.6), Q.P(4, up - 1, -8.6), Q.P(4, up + 7, -8.6), Q.P(-4, up + 7, -8.6)], Q.S, "steel", (.012, .012, .015))
        side = Masonry(g, o + A * a, A * look, S * look)
        for sg in (-1, 1):
            side.wall(-12, 0, up - 1, up + 8, sg * 5, sg)
        g.beam(Q.P(-5.4, up + 8.2, .1), Q.P(5.4, up + 8.2, .1), .8, .55, "stone", (1.12, 1.1, 1.05), up=(0, 1, 0), bevel=0)
        N_ = np.stack([np.cross(Q.U, Q.S), Q.U, Q.S], 1)
        g.soft_slab(Q.P(0, up + 8.4, -5.6), (11.4, .9, 12.4), N_, (6, 5), .5, seed=int(a))
        W_ = Masonry(walls[i], o + A * a, S * look, A * look)
        W_.block(-5, 5, up + 5, up + 8, -11, 0, step=3.0)
    for a in np.arange(left - 10, right + 10, 5.0):
        q = o + A * a
        if gy(q[0], q[2]) - o[1] > up - 24:
            busy.append((q[0], q[2], 7.0))
    for a in (-(big + 1.7), big + 1.7):
        q = o + A * a
        busy.append((q[0], q[2], 6.0))
    MOVERS.append(dict(name="Train", at=(o + [0, up + .22, 0]).tolist(), yaw=math.degrees(yaw), travel=(right - left) + 13 + 72, lo=left - 6.5, hi=right + 6.5, period=24.0))
    say("viaduct at", z0, "deck", round(up, 1), "foot", y0)


def train():
    """A mountain railway's red train: x along the rails, its head at 0, y above the rail."""
    g = Geo()
    red, dark, cream = (.80, .075, .06), (.05, .05, .06), (.95, .86, .66)
    prof = [(1.34, .85), (1.38, 1.72), (1.38, 1.84), (1.38, 2.78), (1.36, 3.05), (1.08, 3.42), (.55, 3.62), (0, 3.68)]
    X = lambda x, y, z: np.array([x, y, z], float)
    F = np.array([[0, 0, 1.0], [0, 1, 0], [1, 0, 0]])
    for car in range(5):
        x1, L = -car * 12.9 - (0 if car == 0 else .5), 12.2
        x0 = x1 - L
        nose = 1.0 if car == 0 else 0.0
        for sg in (-1, 1):
            for k, ((w0, h0), (w1, h1)) in enumerate(zip(prof[:-1], prof[1:])):
                a1, b1 = x1 - nose * max(0, h0 - 1.7) * .55, x1 - nose * max(0, h1 - 1.7) * .55
                out = X(0, w0 - w1 + (.02 if k > 3 else 0), sg * (h1 - h0))
                q = lambda p0, p1, d0=0., d1=0.: [X(p0, h0, sg * (w0 + d0)), X(p1, h0, sg * (w0 + d0)), X(p1, h1, sg * (w1 + d0)), X(p0, h1, sg * (w1 + d0))]
                if k == 3 and car:
                    n = 7
                    step = (L - .9) / n
                    for e in range(n + 1):  # posts and lit windows
                        p = x0 + .2 + e * step
                        facing(g, q(p - .2 if e else x0, p + .3 if e < n else x1), out, "steel", red)
                        if e < n:
                            c = q(p + .3, p + step - .2)
                            nn = np.cross(c[1] - c[0], c[2] - c[0])
                            g.picture(c if nn @ out > 0 else [c[1], c[0], c[3], c[2]], 0 if (e * 3 + car) % 5 else 1)
                else:
                    c = q(x0, a1)
                    c[2], c[3] = X(b1, h1, sg * w1), X(x0, h1, sg * w1)
                    facing(g, c, out, "snow" if k > 4 else "steel", cream if k == 1 else (1, 1, 1) if k > 4 else red if k < 4 else (.42, .43, .47), X(1, 0, 0))
            if car == 0:  # the engine: grilles and a cab window
                facing(g, [X(x0 + 2.2, 1.95, sg * 1.40), X(x0 + 6.4, 1.95, sg * 1.40), X(x0 + 6.4, 2.7, sg * 1.40), X(x0 + 2.2, 2.7, sg * 1.40)], X(0, 0, sg), "planks", (.16, .16, .18))
                c = [X(x1 - 2.6, 1.95, sg * 1.40), X(x1 - 1.3, 1.95, sg * 1.40), X(x1 - 1.3, 2.75, sg * 1.40), X(x1 - 2.6, 2.75, sg * 1.40)]
                g.picture(c if sg < 0 else [c[1], c[0], c[3], c[2]], 0)
        for x, d in ((x0, -1), (x1, 1)):  # the ends
            nz = nose if d > 0 else 0
            ring = [X(x - nz * max(0, h - 1.7) * .55, h, w_) for w_, h in prof] + [X(x - nz * max(0, h - 1.7) * .55, h, -w_) for w_, h in prof[-2::-1]]
            if nz:
                lowr, upr = [q for q in ring if q[1] < 1.73], [q for q in ring if q[1] > 1.71]
                facing(g, lowr, X(1, 0, 0), "steel", red)
                facing(g, upr, X(1, .5, 0), "steel", red)
                for sg in (-1, 1):
                    f = lambda y, z: X(x - (y - 1.7) * .55 + .03, y, z)
                    c = [f(2.05, sg * .12), f(2.05, sg * 1.18), f(2.95, sg * 1.10), f(2.95, sg * .12)]
                    g.picture(c if sg < 0 else [c[1], c[0], c[3], c[2]], 1)
                    g.picture([X(x + .03, 1.12, sg * .92 + e) for e in (.17, -.17)] + [X(x + .03, 1.44, sg * .92 + e) for e in (-.17, .17)], 0)
                facing(g, [X(x + .02, 1.5, -1.34), X(x + .02, 1.5, 1.34), X(x + .02, 1.68, 1.34), X(x + .02, 1.68, -1.34)], X(1, 0, 0), "steel", cream)
                facing(g, [X(x + .9, .12, 0), X(x, .95, 0), X(x, .95, 1.4), X(x, .12, 1.5)], X(1, .3, 1), "steel", YEL)  # snow plough
                facing(g, [X(x + .9, .12, 0), X(x, .95, 0), X(x, .95, -1.4), X(x, .12, -1.5)], X(1, .3, -1), "steel", YEL)
            else:
                facing(g, ring, X(d, 0, 0), "steel", (.30, .05, .045))
        g.box(X((x0 + x1) / 2, .66, 0), (2.3, .42, L - .3), "steel", dark, F, 0)
        for bx in (x0 + 2.2, x1 - 2.2):
            g.box(X(bx, .42, 0), (2.2, .5, 2.6), "steel", dark, F, 0)
            for e in (-.85, .85):
                for sg in (-1, 1):
                    g.lathe([(.42, 0), (.42, .14), (0, .16)], X(bx + e, .42, sg * .98), 9, "steel", (.22, .21, .22), np.array([[1, 0, 0], [0, 0, -sg], [0, sg, 0]], float))
        if car == 0:  # the arm that reaches for the wire
            g.tube([X(x0 + 3.6, 3.6, 0), X(x0 + 5.0, 4.3, 0), X(x0 + 3.8, 4.9, 0)], .06, 4, "steel", dark)
            g.box(X(x0 + 3.8, 4.95, 0), (1.7, .08, .3), "steel", dark, F, 0)
    return g


viaduct(954.0, 33.0)
TRAIN = train()


# ---- the old mine: the Wolf Cut goes through the rock, windows look down on the road ----------------------------------------------------------
wolf = vc.CUTS[0]["u"]
mine_u = lambda z: np.asarray(wolf(np.asarray(z, float)), float) - .4
WINDOWS = (428, 452, 476)
mine = Cave(404, 506, mine_u, 8.9, 9.6, 4.0, 2.3, 0.0, holes=tuple((z, .885, 5.4, 2.3) for z in WINDOWS), seed=15, rough=.085, torn=2.4, skirt=3.6)
SITE = dict(z=[], n=0)


def mine_frame(z):
    """Middle of the floor there, the way across, the way along."""
    x = float(vc.centre(z)) + float(wolf(z))
    e = 1.5
    f = np.array([float(vc.centre(z + e) + wolf(z + e) - vc.centre(z - e) - wolf(z - e)), 0, 2 * e])
    f[1] = gy(float(vc.centre(z + e) + wolf(z + e)), z + e) - gy(float(vc.centre(z - e) + wolf(z - e)), z - e)
    f /= np.linalg.norm(f)
    r = np.cross([0, 1.0, 0], f)
    return np.array([x, gy(x, z), z]), r / np.linalg.norm(r), f


for k, z in enumerate(np.arange(406.5, 505, 7.9)):  # pit props: two posts, two slants, a head beam
    c, rt, fw = mine_frame(float(z))
    g = props[chunk(z)]
    q = lambda d, y: c + rt * d + np.array([0, y, 0])
    tint = tuple(np.array((.86, .74, .62)) * (.85 + .1 * (k % 3)))
    for sg in (-1, 1):
        ft = gy(*(c + rt * sg * 7.7)[[0, 2]]) - c[1]
        g.beam(q(sg * 7.75, min(ft, 1.5) - 1.2), q(sg * 7.6, 4.0), .46, .46, "beam", tint, up=fw, bevel=.06, seed=k)
        g.beam(q(sg * 7.75, 3.8), q(sg * 4.4, 7.75), .42, .42, "beam", tint, up=fw, bevel=.06, seed=k + 3)
        g.box(q(sg * 7.55, 3.95), (.7, .5, .62), "steel", (.32, .22, .17), np.stack([rt, [0, 1, 0], fw], 1), 0)
        g.box(q(sg * 4.5, 7.6), (.7, .5, .62), "steel", (.32, .22, .17), np.stack([rt, [0, 1, 0], fw], 1), 0)
    g.beam(q(-4.9, 7.85), q(4.9, 7.85), .5, .5, "beam", tint, up=fw, bevel=.06, seed=k + 5)
    s = (-1, 1)[k % 2]
    if k % 2 == 0 or k > 10:  # a lantern on its chain
        p = q(s * 3.4, 6.6)
        M = np.stack([rt, [0, 1, 0], np.cross(rt, [0, 1, 0])], 1)
        g.tube([p + [0, 1.1, 0], p + [0, .42, 0]], .025, 4, "steel", DRK, cap=False)
        g.lathe([(.34, 0), (.30, .06), (.05, .22), (0, .24)], p + [0, .30, 0], 8, "steel", (.35, .22, .14))
        g.lathe([(0, 0), (.27, 0), (.27, .07)], p - [0, .36, 0], 8, "steel", (.35, .22, .14))
        for e in range(4):
            a = [e * math.pi / 2 + math.pi / 4, (e + 1) * math.pi / 2 + math.pi / 4]
            c4 = [p + M @ np.array([math.cos(b) * .25, y, math.sin(b) * .25]) for y, bs in ((-.30, a), (.30, a[::-1])) for b in bs]
            nn = np.cross(np.subtract(c4[1], c4[0]), np.subtract(c4[2], c4[0]))
            g.picture(c4 if nn @ (np.mean(c4, 0) - p) > 0 else [c4[1], c4[0], c4[3], c4[2]], 0)
        LAMPS.append([*(p - [0, .5, 0]).tolist(), 1.9, 14, 2])
        SITE["n"] += 1
for a, b in zip(np.arange(404, 500, 6.0), np.arange(410, 506, 6.0)):  # the ore track along the mountain side
    g = props[chunk(a)]
    (ca, ra, _), (cb, rb, _) = mine_frame(float(a)), mine_frame(float(b))
    on = lambda c, r, d: np.array([(c + r * d)[0], gy(*(c + r * d)[[0, 2]]) + .16, (c + r * d)[2]])
    for d in (-6.75, -5.95):
        g.tube([on(ca, ra, d), on(cb, rb, d)], .055, 4, "steel", (.42, .26, .19), cap=False)
    for t in (.15, .4, .65, .9):
        c, r = ca + (cb - ca) * t, ra
        g.beam(on(c, r, -7.05) - [0, .12, 0], on(c, r, -5.65) - [0, .12, 0], .22, .14, "beam", (.62, .52, .45), bevel=0, seed=int(a + t * 9))


def cart(z, d, seed):
    """An ore cart full of blue ice."""
    c, r, f = mine_frame(z)
    p = c + r * d
    p[1] = gy(p[0], p[2]) + .22
    g = props[chunk(z)]
    M = np.stack([r, np.cross(f, r), f], 1)
    lo, hi = [(-.38, -.62), (.38, -.62), (.38, .62), (-.38, .62)], [(-.62, -.92), (.62, -.92), (.62, .92), (-.62, .92)]
    A_, B_ = [p + M @ np.array([a, .42, b]) for a, b in lo], [p + M @ np.array([a, 1.22, b]) for a, b in hi]
    mid = p + M @ np.array([0, .8, 0])
    for e in range(4):
        q = [A_[e], A_[(e + 1) % 4], B_[(e + 1) % 4], B_[e]]
        facing(g, q, np.mean(q, 0) - mid, "steel", (.50, .24, .13))
        g.beam(B_[e], B_[(e + 1) % 4], .10, .10, "steel", (.28, .20, .17))
    facing(g, B_, np.array([0, 1.0, 0]), "steel", (.05, .07, .09))
    for a in (-.40, .40):
        for b in (-.45, .45):
            g.lathe([(.24, 0), (.24, .09), (0, .11)], p + M @ np.array([a, .24, b]), 10, "steel", (.25, .22, .22), M @ np.array([[0, np.sign(a), 0], [-np.sign(a), 0, 0], [0, 0, 1.0]]))
    n = np.random.default_rng(seed)
    v, fs = [], []
    for k in range(7):  # lumps of ice
        q = p + M @ np.array([n.uniform(-.38, .38), 1.22 + n.uniform(-.05, .22), n.uniform(-.62, .62)])
        s, k0 = n.uniform(.20, .36), len(v)
        v += [q + s * n.uniform(.8, 1.2) * np.array(e) for e in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
        fs += [[k0 + a, k0 + b, k0 + c_] for a in (0, 1) for b in (2, 3) for c_ in (4, 5)]
    v = np.array(v)
    mids = np.repeat(v.reshape(-1, 6, 3).mean(1), 8, 0)
    fs = [q if np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]]) @ (v[q].mean(0) - m_) > 0 else q[::-1] for q, m_ in zip(fs, mids)]
    stone(v, fs, 1.0, np.full(len(v), .8), hard=False)


for z, s in ((418, 1), (440, 2), (442.4, 3), (490, 4)):
    cart(z, -6.35, s)
for k, (z, d, s) in enumerate(((411, 7.9, 1.9), (423, -8.1, 2.3), (439, 8.0, 2.4), (464, 7.8, 2.5), (468, -8.2, 2.8), (487, 7.9, 2.0), (498, -8.0, 2.4))):  # blue ice grows where water came in
    crystals(z, float(wolf(z)) + d, s, -np.sign(d) * .35, 60 + k, 7, clear=5.5)
mine.hang(34, 3.0, .20, room=8.6, lo=.2)
for z, yaw, row in ((mine.zc[0] + .6, 180, ((-11, "cliff_c", .30), (-3.5, "cliff_a", .27), (5, "cliff_b", .28), (11.5, "cliff_c", .26))), (mine.zc[-1] - .6, 0, ((-10, "cliff_a", .30), (-1, "cliff_b", .27), (8, "cliff_c", .28)))):
    for u, name, k in row:  # broken rock crowns both mouths
        x = float(vc.centre(z) + mine_u(z)) + u
        put_rock(name, x, mine.roof(x, z) + 2.6, z, yaw + float(vc.yaw(z)) + 14 * math.sin(u), (k * 1.3, k * 1.1, k * 1.3), hard=False, air=True)
for z, name, k in ((406, "cliff_b", .56), (415.5, "cliff_a", .50), (440, "cliff_b", .58), (464, "cliff_a", .50), (488, "cliff_b", .56), (499, "cliff_a", .50)):  # the mine's outside is a crag, broken by its windows
    u = float(mine_u(z)) + 14.6 + (k - .5) * 5
    x = float(vc.centre(z)) + u
    put_rock(name, x, gy(x + 2.5, z) - .4, z, float(vc.yaw(z)) + 90 + rng.uniform(-9, 9), (k * .92, k * 1.35, k), hard=False)
banner_arch(400, 8.3, 6.6, 4, (1.0, .72, .10), title="OLD MINE", u=float(wolf(400)))


# ---- the frozen falls: ice that ran down the canyon walls and stopped ------------------------------------------------------------------------
def icefall(z0, z1, ua, ub, seed, thick=1.7, cell=.8, rows=15):
    """A curtain of ice over a cliff. ua, ub: from the foot of the cliff to above its edge."""
    zz = np.arange(z0, z1 + .01, cell)
    uu = np.linspace(ua, ub, 90)
    P, W = np.zeros((len(zz), rows, 3)), np.zeros((len(zz), rows))
    normal = np.zeros_like(P)
    for i, z in enumerate(zz):
        x = float(vc.centre(z)) + uu
        y = np.array([snow_at(a, z) for a in x[::3]])
        y = np.interp(np.arange(90), np.arange(0, 90, 3), y)
        L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(uu), np.diff(y)))])
        t = np.linspace(0, L[-1], rows)
        U_, Y_ = np.interp(t, L, uu), np.interp(t, L, y)
        P[i] = np.stack([float(vc.centre(z)) + U_, Y_, np.full(rows, z)], 1)
        du_, dy_ = np.gradient(U_), np.gradient(Y_)
        n = np.stack([-dy_ * np.sign(ub - ua), np.abs(du_)], 1)
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        normal[i, :, 0], normal[i, :, 1] = n[:, 0], n[:, 1]
        W[i] = smooth(.75, 1.7, np.abs(dy_) / (np.abs(du_) + 1e-6))
    for _ in range(2):
        W[:, 1:-1] = (W[:, :-2] + 2 * W[:, 1:-1] + W[:, 2:]) / 4
        W[1:-1] = (W[:-2] + 2 * W[1:-1] + W[2:]) / 4
    Z_, T_ = np.meshgrid(zz, np.linspace(0, 1, rows), indexing="ij")
    col = lambda wide, s: np.abs(np.cos(np.pi * Z_ / wide + 1.3 * noise(Z_, T_ * 6, wide * 2.4, s))) ** .55  # round pillars, a sharp crease between two
    body = .55 * col(3.7, seed) + .45 * col(1.9, seed + 1)
    where = smooth(-.30, .12, noise(Z_, T_ * 9, 15, seed + 2)) * smooth(z0, z0 + 6, Z_) * (1 - smooth(z1 - 6, z1, Z_))
    d = W * where * thick * (.30 + body) * (1 + .7 * np.maximum(0, 1 - T_ * 4)) - .35
    P += normal * d[..., None]
    v, f = sheet(P)
    show = d.reshape(-1)
    f = [q for q in f if show[q].max() > -.12]
    out = normal.reshape(-1, 3)
    f = [q if np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]]) @ out[q[0]] > 0 else q[::-1] for q in f]
    stone(v, f, 1.0, np.clip(body.ravel() * .6 + .2 * noise(Z_, T_ * 5, 6, seed + 4).ravel() + .15, 0, 1), angle=70)
    return len(f) * 2


falls = [icefall(*q) for q in ((1674, 1842, -47, -60, 1, 1.5), (1690, 1838, -72, -92, 5, 2.1), (1700, 1850, 80, 106, 9, 2.2), (884, 936, -40, -64, 13, 1.7), (1386, 1440, 32, 58, 17, 1.6))]
say("frozen falls", falls)


# ---- balloons over the valley --------------------------------------------------------------------------------------------------------------
def balloon(g, c, size, paint, turn=0.0):
    prof = [(1.0, 0), (2.5, 2.1), (4.7, 5.0), (6.5, 8.2), (7.4, 11.2), (7.2, 13.9), (5.8, 16.4), (3.4, 18.1), (0, 18.8)]
    n, c = 16, np.asarray(c, float)
    R = lambda k, r, y: c + size * np.array([math.cos(k * 2 * math.pi / n + turn) * r, y, math.sin(k * 2 * math.pi / n + turn) * r])
    for j, ((r0, y0), (r1, y1)) in enumerate(zip(prof[:-1], prof[1:])):
        for k in range(n):
            q = [R(k, r0, y0), R(k + 1, r0, y0), R(k + 1, r1, y1), R(k, r1, y1)][:4 if r1 else 3]
            facing(g, q, np.mean(q, 0) - c - [0, 9 * size, 0], "snow", paint(j, k), off=(.31, .4))
    b = c - [0, 3.1 * size, 0]
    for e in range(4):
        a = e * math.pi / 2 + turn
        g.tube([b + size * np.array([math.cos(a) * .72, .9, math.sin(a) * .72]), R(e * 4, 1.0, 0)], .035 * size, 3, "steel", DRK, cap=False)
    g.box(b + [0, .35 * size, 0], (1.25 * size, 1.1 * size, 1.25 * size), "planks", (.72, .55, .40), rot_y(-math.degrees(turn)), 0)
    g.box(b + [0, .95 * size, 0], (1.4 * size, .16 * size, 1.4 * size), "beam", (.5, .3, .2), rot_y(-math.degrees(turn)), 0)


SKY = Geo()
PHASE = []
R_, Y_, W_, B_, K_ = (.86, .07, .05), (1.0, .62, .06), (.95, .93, .88), (.05, .25, .62), (.95, .20, .42)
for k, (z, u, up, size, paint) in enumerate((
        (318, 62, 96, 1.0, lambda j, k: (R_, W_)[k // 2 % 2]), (704, -58, 88, 1.15, lambda j, k: (Y_, R_)[(k // 2 + j) % 2]), (1130, 66, 84, .95, lambda j, k: B_ if 2 < j < 5 else (W_, B_)[k // 2 % 2]),
        (1262, -64, 100, 1.1, lambda j, k: (K_, Y_, W_, Y_)[j % 4]), (1520, 52, 92, .9, lambda j, k: (R_, Y_)[(k + j) // 2 % 2]), (2230 + vc.MORE, -62, 86, 1.2, lambda j, k: W_ if j in (3, 4) else R_),
        (2440, 74, 104, 1.0, lambda j, k: (Y_, W_)[(k // 2) % 2]), (2960, -84, 80, 1.25, lambda j, k: (R_, W_, R_, Y_)[j % 4]), (3080, 96, 96, .95, lambda j, k: (B_, W_)[(k // 2 + j) % 2]), (3560, 70, 110, 1.1, lambda j, k: (K_, W_)[k // 2 % 2]))):
    n0 = len(SKY.f)
    balloon(SKY, [float(vc.centre(z)) + u, gy(float(vc.centre(z)), z) + up, z], size, paint, k * .7)
    PHASE += [(k * .37 + .05) % 1] * (len(SKY.f) - n0)
MOVERS.append(dict(name="Balloons", at=[0, 0, 0], yaw=0, travel=0, lo=0, hi=0, period=1))
(OUT / "movers.json").write_text(json.dumps(MOVERS), encoding="utf-8")
(OUT / "lamps.json").write_text(json.dumps(LAMPS), encoding="utf-8")


def movers():
    """The meshes that move. The second UV set holds each one's own phase."""
    out = []
    g = TRAIN
    for x in (MOVERS[0]["lo"], MOVERS[0]["hi"]):  # specks in the dark of the tunnels: they tell the headset how far the train goes
        g.face([(x, 1, 0), (x, 1.02, 0), (x, 1, .02)], [(.5, .8)] * 3, (0, 0, 0))
    for k, (name, geo, phase) in enumerate((("Train", g, None), ("Balloons", SKY, PHASE))):
        o = geo_object(name, geo, "Props")
        me = o.data
        ph = np.zeros(len(me.polygons)) if phase is None else np.array(phase)
        me.uv_layers.new(name="Light").data.foreach_set("uv", np.stack([np.repeat(ph, [len(p.vertices) for p in me.polygons]), np.zeros(len(me.loops))], 1).astype(np.float32).ravel())
        b = bmesh.new()
        b.from_mesh(me)
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=.004)
        b.to_mesh(me)
        b.free()
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.set_sharp_from_angle(angle=math.radians(34))
        q = np.empty(len(me.loops) * 4, np.float32)
        me.color_attributes["Tint"].data.foreach_get("color", q)
        for a in list(me.color_attributes):
            me.color_attributes.remove(a)
        ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
        ca.data.foreach_set("color", np.clip(q, 0, 1))
        me.color_attributes.active_color = ca
        me.uv_layers.active = me.uv_layers["UVMap"]
        out.append((k, o))
    return out


say("mine lanterns", SITE["n"], "stone", sum(len(q[1]) for s in basalt.values() for q in s))
