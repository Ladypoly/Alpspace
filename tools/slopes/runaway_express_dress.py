"""Runaway Express: cuttings of cut stone with trains in them, a stone viaduct for the riders and a steel bridge for the express beside it, wagons to ride on, a lined tunnel, the station.
Run by slope_build.py inside its own names. How it is built: rails_works.py. The trains: rails_train.py. Unity's side: tools/RailsBuild.cs."""
for q_ in ("tools/slope_caves.py", "tools/slopes/wild_kit.py", "tools/slopes/rails_works.py"):
    exec(compile((ROOT / q_).read_text(encoding="utf-8"), q_, "exec"))
SUN = np.array([.4305, -.3003, -.8510])  # this evening's own light, ahead and to the left; trees are painted for it
TO_SUN = Vector(B(-SUN))
SR = vc.S
g_ = np.random.default_rng(23)
deck = {d["id"]: d for d in SR.DECKS}
road = {r["id"]: r for r in SR.roads}
cx = lambda z: float(vc.centre(z))
rim = lambda x, z: float(vc.rim(x, z))
RED_, GREEN_ = (1.0, .10, .05), (.10, 1.0, .45)
COUNT, _face = {}, Geo.face


def _counted(self, pts, uv, tint=(1, 1, 1)):
    import sys as _s
    f, name, under_ = _s._getframe(1), "?", "?"
    while f:
        if f.f_code.co_filename.endswith("_dress.py") or f.f_code.co_filename.endswith("rails_works.py"):
            under_, name = name if f.f_code.co_name != "<module>" else under_, f.f_code.co_name if f.f_code.co_name != "<module>" else name if name != "?" else f"line {f.f_lineno}"
        f = f.f_back
    if self is props.get(chunk(pts[0][2])):
        name = (f"{name}/{under_}", chunk(pts[0][2]))
        COUNT[name] = COUNT.get(name, 0) + len(pts) - 2
    _face(self, pts, uv, tint)


Geo.face = _counted
TRAINS = []  # trains.json: what runs where


def lift(a, b):
    """Degrees a track falls from a to b, and the way it runs."""
    d = np.asarray(b, float) - np.asarray(a, float)
    flat = math.hypot(d[0], d[2])
    return math.degrees(math.atan2(-d[1], flat)), math.degrees(math.atan2(-d[2], d[0])), float(np.linalg.norm(d))


def run(name, kind, a, b, speed, gap, sun, phase=0.0, period=None, over=1.5):
    """A train from a to b (heads of the rails), again and again. sun: how far down, from the rails, the light reaches it. Returns its rhythm: seconds, and the share of it a place on the line is taken."""
    pitch, yaw, L = lift(a, b)
    long = {"express": 67.6, "freight": 64.4}[kind]
    travel = L + 2 * over + long + gap
    period = period or round(3600 / round(3600 * speed / travel), 6)  # every rhythm fits into one hour: the page may hand in the room's time as a second of that hour
    TRAINS.append(dict(name=name, kind=kind, at=[round(float(q), 3) for q in a], yaw=round(yaw, 3), pitch=round(pitch, 3), lo=-over, hi=round(L + over, 2), travel=round(travel, 2), period=period, phase=phase, sun=round(sun, 2), pts=[np.round(np.asarray(q, float), 3).tolist() for q in (a, b)]))
    return period, (L + 2 * over + long) / travel


# ---- rocks: no broken teeth along the sky, the far mountains take over there; none where masonry stands ----------------------
def keep(p):
    c = p[0].mean(0)
    u = c[0] - cx(min(c[2], vc.Z1 - 1))
    if abs(u) > 104:
        return False
    for k in vc.CRACKS:
        if "path" not in k and k["z"] - 9 < c[2] < k["z"] + k["w"] + 11 and abs(u) > 38:
            return False
    if 322 < c[2] < 347 or c[2] > vc.FINISH + 8 or 835 < c[2] < 1066 and abs(u) < 30:
        return False
    if any(z0 < c[2] < z1 for z0, z1 in ((1950, 1970), (2120, 2140), (2319, 2341))) or 1468 < c[2] < 1764 and 0 < u < 60 or 3560 < c[2] < 3850 and abs(u) < 60 or 3070 < c[2] < 3130 and 20 < u < 62 or 4076 < c[2] < 4500 and abs(u) < 14:
        return False
    return True


for store in (rocks, farrocks):
    for i in store:
        store[i] = [p for p in store[i] if keep(p)]
for st in (solid, shade_only):
    for i in st:
        v_, f_, n_ = [], [], 0
        for v, f in zip(*st[i][:2]):
            c = v.mean(0)
            if keep((v,)):
                v_.append(v), f_.append(np.asarray(f) - np.asarray(f).min() + n_)
                n_ += len(v)
        st[i][:] = [v_, f_, n_]
busy[:] = [b for b in busy if keep((np.array([[b[0], 0, b[1]]]),))]


# ---- signals ------------------------------------------------------------------------------
def semaphore(z, u, beat=None, arm=1, high=6.4, look=-1.0, at=None):
    """A lattice mast with an arm; its lamp turns red and blinks from three seconds before a train comes until it is gone. beat: (seconds, share, phase)."""
    p = X3(z, u, -.7) if at is None else np.asarray(at, float)
    g = props[chunk(z)]
    w0, w1 = .30, .15
    c = lambda y, a, b: p + [a * (w0 + (w1 - w0) * y / high), y, b * (w0 + (w1 - w0) * y / high)]
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        bar(g, c(0, a, b), c(high, a, b), .06, .06, "steel", (.74, .74, .76))
    lv = np.linspace(.7, high, 9)
    for k, (y0, y1) in enumerate(zip(lv[:-1], lv[1:])):
        s = 1 if k % 2 else -1
        for q in (-1, 1):
            bar(g, c(y0, -s, q), c(y1, s, q), .03, .035, "steel", (.62, .62, .65), (0, 0, 1))
            bar(g, c(y0, q, -s), c(y1, q, s), .035, .03, "steel", (.62, .62, .65), (1, 0, 0))
    g.lathe([(.26, high), (.26, high + .06), (.10, high + .12), (.07, high + .5), (.12, high + .6), (.02, high + .95)], p, 8, "steel", IRON)
    f = np.array([0, 0, look])
    o = p + [0, high - .5, 0] + f * .22
    tilt = -.10
    d = np.array([arm * math.cos(tilt), math.sin(tilt), 0])
    n = np.array([-d[1], d[0], 0]) * arm
    Q = lambda a, b, e=0.0: o + d * a + n * b + f * e
    for e in (0, .05):  # the arm: red with a white stripe
        for a0, a1, b0, b1, t in ((.10, 1.10, .11, .14, (.86, .07, .05)), (1.10, 1.28, .14, .15, (.95, .95, .95)), (1.28, 1.62, .15, .165, (.86, .07, .05))):
            turn_to(g, [Q(a0, -b0, e), Q(a1, -b1, e), Q(a1, b1, e), Q(a0, b0, e)], f if e else -f, "steel", t if e else (.9, .9, .9))
    for s, t in ((-1, (.75, .06, .05)), (0, (.08, .55, .30))):  # the glasses it carries across the lamp
        r = o - d * .26 + n * (.02 + s * .34) + f * .04
        a = np.arange(8) * np.pi / 4
        turn_to(g, [r + d * math.cos(k) * .15 + n * math.sin(k) * .15 for k in a], f, "steel", t)
    lp = o - d * .26 + n * .02 - f * .06
    g.lathe([(.13, -.2), (.13, .16), (.07, .24), (.07, .32)], lp, 7, "steel", IRON)
    if beat:
        period, share, start = beat
        warn = 3.0 / period
        glow(lp + f * .3, 1.7, RED_, period, start - warn, min(share + warn, 1), 1)
        if share + warn < .97:
            glow(lp + f * .3 - n * .34, 1.0, GREEN_, period, start + share, 1 - share - warn, 0)
    else:
        glow(lp + f * .3 - n * .34, 1.0, GREEN_)
    heap([p + [-.24, high + .10, 0], p + [.24, high + .10, 0]], (0, 0, 1), .24, .16, int(z + u))
    heap([o + d * .3 + n * .13, o + d * 1.5 + n * .16], (0, 0, 1), .05, .10, int(z + u) + 1, step=.5)
    if at is not None:
        return
    drift_foot(p + [0, .7, 0], .9, .45, int(z * 3 + u))
    walls[chunk(z)].box(p + [0, high / 2, 0], (.5, high, .5), "stone", (1, 1, 1), None, 0)
    busy.append((p[0], p[2], 1.8))


def drift_foot(p, r, h, seed=0):
    """A little heap of snow round the foot of something."""
    a = np.linspace(0, 2 * np.pi, 9)
    P = np.zeros((4, 9, 3))
    for i, (q, y) in enumerate(((.12, 1.0), (.42, .72), (.78, .26), (1.15, -.12))):
        w = 1 + .22 * np.sin(a * 2 + seed) + .12 * np.sin(a * 3 + seed * 2)
        x, z = p[0] + np.cos(a) * r * q * w, p[2] + np.sin(a) * r * q * w
        P[i] = np.stack([x, np.array([rim(k, l) for k, l in zip(x, z)]) + h * y, z], 1)
    drift(P)


def gantry(z, half, beats=(), clear=10.5, cell="name"):
    """A signal bridge right across the way: riders pass under it, its arms and lamps tell them whether a train is crossing beyond the lip."""
    a, b = X3(z, -half), X3(z, half)
    y = gy(cx(z), z) + clear
    g, deep, w = props[chunk(z)], 1.9, .70
    for p, s in ((a, -1), (b, 1)):
        c = lambda h, q, e: np.array([p[0] + q * (.75 if h == 0 else .45), (p[1] - .8) * (1 - h) + (y + deep) * h, z + e * (1.05 if h == 0 else w)])
        for q in (-1, 1):
            for e in (-1, 1):
                bar(g, c(0, q, e), c(1, q, e), .20, .20, "siding", OXIDE)
        n = max(3, int((y - p[1]) / 2.3))
        for k in range(n):
            h0, h1, f = k / n, (k + 1) / n, 1 if k % 2 else -1
            for e in (-1, 1):
                strap(g, c(h0, -f, e), c(h1, f, e), .12, (0, 0, 1), OXIDE), strap(g, c(h0, e, -f), c(h1, e, f), .12, (1, 0, 0), OXIDE)
        Cut(None, [p[0], 0, z], [1, 0, 0], [0, 0, 1])
        for f in (-1, 1):  # its foot of cut stone
            m = Cut(None, [p[0], 0, z], [1, 0, 0], [0, 0, 1])
            m.wall(-1.3, 1.3, p[1] - 2.5, p[1] + .55, f * 1.6, f), Cut(None, [p[0], 0, z], [0, 0, 1], [1, 0, 0]).wall(-1.6, 1.6, p[1] - 2.5, p[1] + .55, f * 1.3, f)
        heap([[p[0] + q, p[1] + .55, z] for q in (-1.2, -.4, .4, 1.2)], (0, 0, 1), 1.6, .45, int(z) + s)
        drift_foot(p, 2.9, .9, int(z) + s)
        walls[chunk(z)].box(p + [0, 3.0, 0], (2.4, 7.0, 3.0), "stone", (1, 1, 1), None, 0)
        busy.append((p[0], p[2], 4))
    L = b[0] - a[0]
    n = int(L / 2.6)
    P = lambda k, h, e: np.array([a[0] + L * k / n, y + deep * h, z + e * w])
    for e in (-1, 1):
        for h in (0, 1):
            bar(g, P(-.25, h, e), P(n + .25, h, e), .22, .24, "siding", OXIDE)
        for k in range(n):
            f = k % 2
            strap(g, P(k, f, e), P(k + 1, 1 - f, e), .16, (0, 0, 1), OXIDE)
            bar(g, P(k, 0, e), P(k, 1, e), .10, .10, "steel", tuple(np.array(OXIDE) * .8), (0, 0, 1))
    for k in range(n):
        strap(g, P(k, 0, -1), P(k + 1, 0, 1), .10, UPV, tuple(np.array(OXIDE) * .7))
    bar(g, P(0, 1.06, 0), P(n, 1.06, 0), 1.5, .07, "planks", TIMBER)
    for e in (-1, 1):  # a rail for the lamp man
        bar(g, P(0, 1.60, e), P(n, 1.60, e), .05, .05, "steel", IRON)
        for k in range(0, n + 1, 2):
            bar(g, P(k, 1, e), P(k, 1.60, e), .038, .038, "steel", IRON, (0, 0, 1))
        heap([P(k, 1.10, e * .75) for k in np.linspace(0, n, 14)], (0, 0, 1), .34, .22, int(z) + e, step=2.4)
    icicles([P(k, 0, -1.1) for k in np.linspace(0, n, 30)], int(z) + 3, 34, long=1.0)
    for k, q in enumerate((-.30, .30)):
        semaphore(z, 0, beats[k % len(beats)] if beats else None, 1 if q > 0 else -1, high=4.6, at=[cx(z) + q * L / 2, y + deep, z])
    board(cell, [cx(z), y + deep * .5, z - w - .25], (0, 0, -1), 9.0 if cell == "name" else 7.0)
    for q in (-.5, .5):
        lantern([cx(z) + q * L * .62, y - .1, z - w], (0, 0, -1), 14)


def lid(m, lo, hi, deep=11.0):
    """The snowed-over roof behind a portal: closes what is still open between its wall and the mountain. Nobody looks or falls in from above."""
    A = np.linspace(lo - 1.2, hi + 1.2, max(5, int((hi - lo + 2.4) / 1.4) + 1))
    B = np.arange(.0, deep + .1, 1.4)
    q = np.array([[m.P(a, 0, -b) for b in B] for a in A])
    gone = vc.pit(q[..., 0].ravel(), q[..., 2].ravel()).reshape(len(A), -1) > .02
    ground = np.array([[rim(p[0], p[2]) for p in row] for row in q])
    def grown(k):
        g_ = np.pad(k, 1)
        return np.any([g_[1 + i:g_.shape[0] - 1 + i, 1 + j:g_.shape[1] - 1 + j] for i in (-1, 0, 1) for j in (-1, 0, 1)], 0)
    near = grown(gone)  # the ground beside the pit is baked dark: the roof covers it too
    wide = grown(near)
    q[..., 1] = ground + np.where(gone, .16, np.where(near, .11, np.where(wide, .05, -.08))) + .10 * noise(q[..., 0], q[..., 2], 4.0, 6) * gone
    last = np.flatnonzero(wide.any(0))
    if not len(last):
        return
    q = q[:, :min(len(B), last.max() + 2)]
    drift(q)
    for i in range(0, len(A) - 1):
        for j in range(q.shape[1] - 1):
            if wide[i:i + 2, j:j + 2].any():
                f = [q[i, j], q[i + 1, j], q[i + 1, j + 1], q[i, j + 1]]
                turn_to(walls[chunk(f[0][2])], f, UPV, "stone")


# ---- the cuttings --------------------------------------------------------------------------
def cutting(c, tracks, kinds, speed, drop=5.9):
    """A railway cutting right across the way: walls of cut stone, portals at both ends, trains that run through it all the time."""
    near, far = walk(c, 90)
    near, far = np.array(near), np.array(far)
    x0 = cx(c["z"])
    e = c["b"] - 4.5  # where the tunnels begin
    n_, f_ = near[abs(near[:, 0] - x0) < e + .5], far[abs(far[:, 0] - x0) < e - .5]  # where the opening closes at its ends its edge runs askew
    zn, zf = float(n_[:, 2].max()) + .18, float(f_[:, 2].min()) - .18
    zm = (zn + zf) / 2
    mid = f_[abs(f_[:, 0] - x0) < 30]
    y = float(mid[:, 1].min()) - drop  # the train's roof stays more than a metre under the lower edge
    for z, line, s in ((zn, n_, 1), (zf, f_, -1)):
        o = np.argsort(line[:, 0])
        lx, ly = line[o, 0] - x0, line[o, 1]
        ly = np.convolve(np.pad(ly, 1, "edge"), [.25, .5, .25], "valid")
        top = lambda a, lx=lx, ly=ly: float(np.interp(a, lx, ly)) - .40
        m = Cut(None, [x0, 0, z], [1, 0, 0], [0, 0, 1])
        m.wall(-e - .6, e + .6, y - 1.2, top, 0, s, wide=5.0, touch=True)  # solid: whoever falls short stays in the cutting and is put down past it at once
        m.course(-e - .6, e + .6, top, 0, s, .44, .22, 1.0, long=1.5, touch=True)
        m.course(-e, e, lambda a: y + 2.2, 0, s, .26, .14, 0, long=2.2)
        for a in np.arange(-e + 5.5, e - 4, 9.0):  # buttresses, and behind each a hollow for the men on the line
            if top(a) - y > 5:
                m.pier(a, .7, y - 1.2, min(top(a - .7), top(a + .7)) - .9, 0, s, .42)
        for a in np.arange(-e + 10, e - 8, 18.0):
            lantern(m.P(a, y + 3.4, 0), [0, 0, s], 10)
        icicles([m.P(a, top(a), s * .2) for a in np.linspace(-e, e, 40)], int(z), 26, long=.8)
    lines = [zm + d for d, _ in tracks]
    bed([x0 - e - 13, y, zm], [x0 + e + 13, y, zm], (zf - zn) / 2 + .05, [d for d, _ in tracks], seed=int(zm))
    beats = []
    for k, ((d, way), kind) in enumerate(zip(tracks, kinds)):
        a, b = np.array([x0 - e, y, zm + d]), np.array([x0 + e, y, zm + d])
        track(a, b, seed=k)
        a, b = (a, b) if way > 0 else (b, a)
        shade = drop - (zf - zm - d) / .89 * .334
        beats.append((*run(f"{kind.title()}_{int(c['z'])}_{k}", kind, a, b, speed, 18 + 16 * k, shade, phase=0.0), 0.0))
    for q in (-1, 1):
        back = x0 + q * (e + 1.0)
        top = lambda a, q=q, back=back: rim(back, min(max(zm + q * a, zn + .1), zf - .1)) + .1 if vc.pit(np.array([back]), np.array([zm + q * a]))[0] < 1 else rim(back, zm + q * a) + .1
        span = (min(q * (zn - zm), q * (zf - zm)) - .8, max(q * (zn - zm), q * (zf - zm)) + .8)
        m, _ = mouth([x0 + q * e, y, zm], (-q, 0, 0), sorted(-d * -q for d, _ in tracks), span, top, high=5.9, name="name" if len(tracks) > 1 else None, seed=int(zm) + q)
        lid(m, *span)
    return y, beats


CUTS = [cutting(vc.CRACKS[0], ((0, 1),), ("freight",), 21.0), cutting(vc.CRACKS[1], ((-3.25, 1), (3.25, -1)), ("express", "freight"), 22.0), cutting(vc.CRACKS[3], ((-3.45, -1), (3.45, 1)), ("freight", "express"), 28.0)]
for c, (_, beats) in zip((vc.CRACKS[0], vc.CRACKS[1], vc.CRACKS[3]), CUTS):
    for u, a in ((-43, 1), (43, -1)):  # signals beside the lips; they look up the slope, at the riders
        semaphore(c["z"] - 5, u, beats[0], a)
    gantry(c["z"] - 56, 27, beats, cell="name" if c is vc.CRACKS[1] else "road")

# ---- the gorge -------------------------------------------------------------------------------
gorge = vc.CRACKS[2]
abyss(gorge, .0, 62, seed=81, step=3.2)


def close_end(c, down, deep=62, seed=0, n=9):
    """abyss() builds the two long walls and leaves the short ends open: from the bridge one looked through there into the sky. This closes one end, in the same rock, a little behind the last points of both walls."""
    near, far = walk(c, max(6, int((c["z1"] - c["z0"]) / 3.2)))
    a, b = (near[-1], far[-1]) if down else (near[0], far[0])
    s = 1 if down else -1
    P = []
    for x in np.linspace(min(a[0], b[0]) - .3, max(a[0], b[0]) + .3, n):  # the edge of the snow, found where the ground really falls
        zz = np.arange(a[2] - s * 3, a[2] + s * 5, s * .1)
        gone = vc.pit(np.full(len(zz), x), zz) > 1.5
        z = (float(zz[gone][-1]) if gone.any() else a[2]) + s * .2
        P.append([x, float(rim(x, z)), z])
    P = np.array(P)
    rows = np.array([.0, 1.2, 3.0, 5.5, 9.0, 14.0, 21.0, 32.0, 46.0, deep + 4.0])
    t = np.linspace(0, float(np.ptp(P[:, 0])), n)
    S_ = np.zeros((len(rows), n, 3))
    for i, y in enumerate(rows):
        out = np.maximum(.2 + (.8 * noise(t, t * 0 + y, 5.5, seed) + .4 * noise(t, t * 0 + y * 1.7, 2.6, seed + 3)) * min(1, y / 2.5), .1)
        S_[i] = P + np.stack([out * 0, out * 0 - y + (.05 if i == 0 else 0), -s * out], 1)
    v, f = sheet(S_)
    f = toward(v, f, lambda m: np.tile([0.0, 0.0, -float(s)], (len(m), 1)))
    stone(v, f, .0, np.repeat(np.clip(.75 - rows / 26, 0, 1), n), hard=False, angle=38)


for down in (False, True):
    close_end(gorge, down, seed=91 + down)
v = deck["viaduct"]


def arches(z0, z1, w, side_x, crown_drop, r, thick, foot, top_up=.0):
    """The riders' viaduct: arches between piers that step down with the slope."""


def girders(m, L, yd, half):
    """Riveted lattice girders stand along both edges of the riders' bridge: the gorge and the express show through them. Every fourth panel a portal spans the way."""
    n = 2 * round(L / 14.5)
    st, dark = L / n, tuple(np.array(OXIDE) * .72)
    up = 8.2
    for s in (-1, 1):
        high = 2.55 if s > 0 else 1.0  # low on the express's side: nothing stands between it and the riders
        at = lambda k, h: m.P(st * k, yd(st * k) + h, s * (half - .12))
        for k in range(n):
            a, b = at(k, high), at(k + 1, high)
            g = props[chunk((a[2] + b[2]) / 2)]
            bar(g, a, b, .34, .26, "siding", OXIDE)
            bar(g, at(k, .55 if s > 0 else .1), at(k + 1, .55 if s > 0 else .1), .30, .30, "siding", dark)
            strap(g, at(k, .6 if s > 0 else .2), at(k + 1, high - .1), .20, m.S, OXIDE), strap(g, at(k, high - .1), at(k + 1, .6 if s > 0 else .2), .20, m.S, dark)
        for k in range(n + 1):
            g = props[chunk(at(k, 0)[2])]
            tall = k % 4 == 2
            bar(g, at(k, -.2), at(k, up if tall else high + .1), .34 if tall else .20, .40 if tall else .24, "siding", OXIDE, m.A, ends=True)
        heap([at(k, high + .14) for k in np.linspace(0, n, n + 1)], m.S, .24, .17, 60 + s, step=4.4)
    for k in range(2, n + 1, 4):
        g = props[chunk(m.P(st * k, 0, 0)[2])]
        y = yd(st * k)
        c = lambda q, h: m.P(st * k, y + h, q * (half - .12))
        bar(g, c(-1, up), c(1, up), .34, .30, "siding", OXIDE, ends=True), bar(g, c(-1, up - 1.35), c(1, up - 1.35), .30, .24, "siding", OXIDE)
        w = np.linspace(-1, 1, 9)
        for j in range(8):
            f = j % 2
            strap(g, c(w[j], up - 1.35 * f), c(w[j + 1], up - 1.35 * (1 - f)), .18, m.A, dark)
        for s in (-1, 1):  # knee braces
            bar(g, c(s, up - 3.6), c(s * .78, up - 1.4), .16, .22, "siding", dark, m.A)
        heap([c(q, up + .16) for q in np.linspace(-1, 1, 8)], m.A, .26, .20, int(k), step=2.6)
        icicles([c(q, up - 1.5) for q in np.linspace(-.9, .9, 16)], 70 + k, 14, long=.7)
        lantern(c(0, up - 1.75), -m.A, 14)


def viaduct_down():
    z0, z1 = gorge["z0"] - 1.0, gorge["z1"] + 1.0
    mid = lambda z: np.array([cx(z) + float(v["u"](z)), 0, z])
    A, half = unit(mid(z1) - mid(z0)), v["w"] + .55
    L = float(np.linalg.norm(mid(z1) - mid(z0)))
    m = Cut(None, mid(z0), A, np.cross(A, UPV))
    n, thick = 9, 3.4
    pitch = (L + thick) / n
    r = (pitch - thick) / 2
    yd = lambda a: float(v["y"](z0 + A[2] * a))
    cs = [pitch * k + r for k in range(n)]
    sp = [yd(c + r + .6) - 1.75 - r for c in cs]
    ar = [(c, r, s) for c, s in zip(cs, sp)]
    top = lambda a: yd(min(max(a, 0), L)) - .55
    for s in (-1, 1):
        for k, (c, q) in enumerate(zip(cs, sp)):  # each arch with half the pier on both its sides
            a0, a1 = 0 if k == 0 else c - r - thick / 2, L if k == n - 1 else c + r + thick / 2
            m.wall(a0, a1, lambda a, c=c, k=k: sp[k] if a < c or k == n - 1 else sp[k + 1], top, s * half, s, [ar[k]], wide=5.5)
            m.ring(c, r, q, s * half, s, .85, .20, n=int(math.pi * r / 1.6))
        m.course(0, L, lambda a: top(a) - .75, s * half, s, .40, .30, 0, long=2.2)
        m.course(0, L, lambda a: top(a) + .25, s * half, s, .55, .20, .62, long=2.2, both=True)
        m.wall(0, L, top, lambda a: top(a) + .30, s * half, s, wide=6)
        for k in range(1, n):
            a = pitch * k - thick / 2
            m.pier(a, .95, sp[k] - .6, top(a) - .8, s * half, s, .5, cap=False)
            m.course(a - 1.1, a + 1.1, lambda _, a=a: top(a) - .75, s * half, s, .42, .75, 0, long=2.4)
        icicles([m.P(a, top(a) - .75, s * (half + .25)) for a in np.linspace(0, L, 60)], 40 + s, 44, long=.9)
    for k, (c, q) in enumerate(ar and zip(cs, sp)):
        m.soffit(c, r, q, -half, half, None, dark=.62)
    for k in range(1, n):  # piers down into the dark
        a = pitch * k - thick / 2
        hi, lo = sp[k - 1], sp[k]
        c = m.P(a, 0, 0)
        g = m.g
        up = Cut(None, m.P(a, 0, 0), m.S, A, tuple(np.array(ASH) * .8))
        up.wall(-half, half, lo, hi, -thick / 2, -1)
        z = c[2]
        d = 58 * max(.35, 1 - (2 * abs(a / L - .5)) ** 4)
        tall_pier(c, m.S, half * 2, thick, lo - d, lo, grow=.028, step=8.5, dim=62)
        for s in (-1, 1):
            m.course(a - thick / 2 - .25, a + thick / 2 + .25, lo - .35, s * half, s, .38, .3, 0, long=1.5)
    for s in (-1, 1):  # shade for the light, and stops for a board, along both parapets
        for a in np.arange(0, L - .1, 12.0):
            b = min(a + 12, L)
            turn_to(walls[chunk(m.P(a, 0, 0)[2])], [m.P(a, yd(a) - 4, s * half), m.P(b, yd(b) - 4, s * half), m.P(b, yd(b) + 2.5, s * half), m.P(a, yd(a) + 2.5, s * half)], -m.S * s, "stone")
    snow_deck(v, over=.45, hang=.35, seed=5)
    girders(m, L, yd, half)
    for s in (-1, 1):
        pass


viaduct_down()

# the express on its steel bridge
TU = 10.0
zz = np.arange(gorge["z0"] - 6, gorge["z1"] + 6, .25)
free = [z for z in zz if all(float(vc.pit(np.array([cx(z) + TU + q]), np.array([z]))[0]) > 1.5 for q in (-3.4, 0, 3.4))]
z0, z1 = free[0] + .5, free[-1] - .5
P0 = np.array([cx(z0) + TU, rim(cx(z0) + TU, z0 - 1.2) - 5.2, z0])
P1 = np.array([cx(z1) + TU, rim(cx(z1) + TU, z1 + 1.2) - 5.2, z1])
print("express bridge", P0.round(1), P1.round(1), flush=True)
spans = 5
side = unit(np.cross(UPV, P1 - P0))
for k in range(spans):
    a, b = P0 + (P1 - P0) * k / spans, P0 + (P1 - P0) * (k + 1) / spans
    truss(a - UPV * .35, b - UPV * .35, panels=6, seed=k * 7)
    if k:
        d = 52 * max(.35, 1 - (2 * abs(k / spans - .5)) ** 4)
        tall_pier(a, side, 6.4, 3.0, a[1] - 5.6 - d, a[1] - 5.6, grow=.035, step=8.5, dim=62)
        for s in (-1, 1):
            q = a + side * s * 2.1 - UPV * 5.3
            props[chunk(q[2])].box(q, (.9, .6, 1.3), "siding", tuple(np.array(OXIDE) * .6), None, 0)
track(P0, P1, seed=3)
_, _, L_ = lift(P0, P1)
run("Racer", "express", P0, P1, 27.0, 40, -9, over=1.2)
for p, s in ((P0, 1), (P1, -1)):
    d = unit((P1 - P0) * [1, 0, 1]) * s
    A = np.cross(UPV, d)
    top = lambda a, p=p, d=d, A=A: rim(*(p + A * a - d * 1.6)[[0, 2]]) + .05
    w = [a for a in np.arange(-13, 13.1, .5) if top(a) > p[1] - 2.0]
    m, _ = mouth(p, d, (0.0,), (max(min(w), -9.0), min(max(w), 9.0)), top, high=6.0, deep=9, foot=-6.5, seed=int(p[2]))
    lid(m, max(min(w), -9.0), min(max(w), 9.0))

# ---- wagons to ride on -----------------------------------------------------------------------
PAINTS = ((.50, .15, .10), (.36, .20, .13), (.17, .26, .33), (.22, .29, .18), (.52, .34, .12))


def loading_bank(d):
    """The stone-faced bank the wagons stand on, level with their rails: it comes out of the snow where the slope falls away."""
    z1 = d["z1"] - .1
    y = lambda z: float(d["y"](z)) - 4.30
    c = lambda z: cx(z) + float(d["u"](z))
    zz = [z for z in np.arange(d["z0"] + 4, z1 + .01, .5) if min(rim(c(z) + q, z) for q in (-d["w"] - .6, d["w"] + .6)) < y(z) + .1]
    if len(zz) < 3:
        return
    z0 = max(d["z0"] + 2, zz[0] - 9)
    A = unit([c(z1) - c(z0), 0, z1 - z0])
    m = Cut(None, [c(z0), 0, z0], A, np.cross(A, UPV))
    L, half = float(np.linalg.norm([c(z1) - c(z0), z1 - z0])) + .9, d["w"] + .75
    top = lambda a: y(z0 + a * A[2]) - .02
    for s in (-1, 1):
        low = lambda a, s=s: min(rim(*m.P(a, 0, s * half)[[0, 2]]), rim(*m.P(a, 0, s * (half + .5))[[0, 2]])) - .8
        m.wall(0, L, low, top, s * half, s, wide=5, touch=True)
        m.course(0, L, lambda a: top(a) - .05, s * half, s, .30, .16, .9, long=1.8)
        heap([m.P(a, top(a) + .22, s * (half - .5)) for a in np.linspace(.5, L - .5, max(4, int(L / 4)))], m.S, .55, .32, int(z0) + s, step=3)
    e = Cut(None, m.P(L, 0, 0), m.S, A)
    e.wall(-half, half, lambda a: rim(*e.P(a, 0, .4)[[0, 2]]) - .8, top(L), 0, 1, wide=5, touch=True)
    e.course(-half - .16, half + .16, top(L) - .05, 0, 1, .30, .16, 1.2, long=1.8)
    drift(np.array([[m.P(a, top(a) + .12 + .08 * float(noise(a, q, 3, 5)), q) for q in np.linspace(-half, half, 7)] for a in np.linspace(0, L, max(3, int(L / 3)))]))
    for k in range(4):  # rails, and a buffer stop at the end of each
        q = (k - 1.5) * 3.62
        track(m.P(0, top(0) + .24, q), m.P(L - .2, top(L) + .24, q), sleepers=False)
        p = m.P(L - .35, top(L) + .2, q)
        g = props[chunk(p[2])]
        for w in (-.74, .74):
            bar(g, p + m.S * w, p + m.S * w + UPV * 1.15, .16, .16, "steel", IRON, A, ends=True)
        bar(g, p + UPV * 1.0 - m.S * 1.3, p + UPV * 1.0 + m.S * 1.3, .20, .34, "steel", (.72, .10, .06), ends=True)
        heap([p + UPV * 1.18 - m.S * 1.25, p + UPV * 1.18 + m.S * 1.25], A, .14, .14, k)


def wagons(d, seed=0):
    """Four rows of goods vans stand side by side in the snow, their roofs one drifted road."""
    snow_deck(d, over=.22, hang=.55, seed=seed)
    r = np.random.default_rng(seed)
    loading_bank(d)
    z0, z1 = d["z0"] + 6, d["z1"] - .1
    n = max(2, int(round((z1 - z0) / 10.5)))
    e = lambda z, q, y: np.array([cx(z) + float(d["u"](z)) + q, float(d["y"](z)) + y, z])
    long = (z1 - z0) / n - .75
    for k in range(n):
        a, b = z0 + (z1 - z0) * k / n + .37, z0 + (z1 - z0) * (k + 1) / n - .37
        for j in range(4):
            q = (j - 1.5) * 3.62
            outer = j in (0, 3)
            last_ = k == n - 1
            A, Z = e(a, q, -4.02), e(b, q, -4.02)
            t = np.array(PAINTS[int(r.integers(0, 5))]) * r.uniform(.85, 1.1)
            if not (outer or last_):  # nobody ever sees the rows between, under the snow
                continue
            # the van's front looks downhill; its right side is where the riders' left is
            R = axes(Z - A)
            s_ = ((1 if R[0, 2] * (1 if j == 3 else -1) > 0 else -1),) if outer else ()
            stand(lambda w: rt.boxcar(w, 0, float(np.linalg.norm(Z - A)), tuple(t), seed * 10 + k * 4 + j, wheels="plain", roof_snow=False, sides=s_), Z, R)
        for s in (-1, 1):  # solid, so nobody slides in under them
            f = [e(a, s * d["w"], -4.4), e(b, s * d["w"], -4.4), e(b, s * d["w"], -.2), e(a, s * d["w"], -.2)]
            turn_to(walls[chunk(a)], f, (s, 0, 0), "stone")
    f = [e(z1, -d["w"], -5), e(z1, d["w"], -5), e(z1, d["w"], -.2), e(z1, -d["w"], -.2)]
    turn_to(walls[chunk(z1)], f, (0, 0, 1), "stone")
    for q in (-5.4, -1.8, 1.8, 5.4):  # tail lamps under the last roofs
        glow(e(z1 + .35, q, -1.2), .9, RED_)
    icicles([e(z1 + .15, q, -.5) for q in np.linspace(-d["w"], d["w"], 9)], seed, 22, long=.8)
    for z in np.arange(d["z0"], d["z1"] + 6, 7):
        busy.append((*e(z, 0, 0)[[0, 2]], d["w"] + 4))


for k, n in enumerate(("wagon_a", "wagon_b", "wagon_c", "wagon_d", "wagon_e")):
    wagons(deck[n], 31 + k)


L_ = lambda z: z + vc.MORE  # what stands near the finale moved down with it


def tipped(z, u, yaw, roll, kind, tint=(.5, .2, .1), up=.5):
    """A wagon that has come off the rails and lies half buried."""
    make = {"van": lambda w: rt.boxcar(w, 4.7, 9.4, tint, int(z), roof_snow=False), "tank": lambda w: rt.tank(w, 4.7, 9.4, seed=int(z)), "logs": lambda w: rt.logs(w, 4.7, 9.4, seed=int(z)), "last": lambda w: rt.carriage(w, 7.4, 14.8, 2, last=True)}[kind]
    c, s = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    p = X3(z, u, up)
    R = rot_y(yaw) @ np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    stand(make, p - R[:, 1] * .9, R)
    walls[chunk(z)].box(p + R[:, 1] * 1.3, (9.4, 3.0, 2.8), "stone", (1, 1, 1), R, 0)
    f, h = R[:, 0], (R[:, 1] * 2.75 if abs(roll) < 25 else R[:, 2] * math.copysign(-1.45, -roll) + R[:, 1] * 1.6)
    if h[1] < 0:
        h = R[:, 1] * 1.6 - (h - R[:, 1] * 1.6)
    heap([p + f * a + h + [0, .05, 0] for a in np.linspace(-4.2, 4.2, 5)], np.cross(f, UPV), .95, .42, int(z))
    for q in (-3.6, 0, 3.6):  # the drift it lies in
        drift_foot(p + f * q, 3.2, .9, int(z + q))
    busy.append((p[0], p[2], 8))


for z, u, yaw, roll, kind, k in ((416, -38, 60, 32, "van", 0), (300, 40, -50, 18, "tank", 0), (524, 35, -58, -48, "van", 2), (570, 26, 14, 14, "logs", 0), (700, -44, 70, -28, "van", 4), (1128, -40, 84, 24, "tank", 0), (1312, -37, 48, -40, "van", 1), (1345, 32, -70, 30, "logs", 0), (L_(1604), -40, 28, 24, "van", 3), (L_(1560), 40, -30, -20, "tank", 0)):
    tipped(z, u, yaw, roll, kind, PAINTS[k])

# ---- the lined tunnel -----------------------------------------------------------------------
tr = road["tunnel"]
tube_hall(tr, 1142, 1296, 9.8, 8.8, lining="stone", low=(.74, .72, .72), high=(.52, .51, .55), ribs=(.26, .10, .07), mouth="stone", lampy=False, sign=False)
for z, s in ((1141.2, -1), (1296.8, 1)):
    q = z - s * 6
    x, xs = cx(z) + float(tr["u"](z)), cx(q) + float(tr["u"](q))
    y = gy(x, z)
    m = Cut(None, [x, 0, z], [1, 0, 0], [0, 0, 1])
    lid = lambda a: y + 8.8 + 1.6 if abs(a) < 12.6 else -1e9
    ground_ = lambda a: rim(x + a, z - s * 1.5)
    top = lambda a: max(lid(a), ground_(a)) + .2
    r_, sp = 9.75, y + 8.8 - 9.75
    m.wall(-12.6, 12.6, y - 1.5, y + 10.6, 0, s, [(0, r_, sp)], wide=4)
    m.ring(0, r_, sp, 0, s, 1.05, .28, n=31)
    m.course(-13, 13, y + 10.6, 0, s, .6, .45, 1.2, long=1.6)
    heap([m.P(a, y + 11.15, -s * .3) for a in np.linspace(-12.8, 12.8, 14)], (0, 0, 1), .95, .9, int(z))
    for a in (-11.6, 11.6):
        m.pier(a, .95, y - 1.5, y + 10.4, 0, s, .5, cap=False)
        lantern(m.P(a, y + 5.0, s * .5), (0, 0, s), 16)
        Cut(None, m.P(a + math.copysign(1.0, a), 0, 0), [0, 0, 1], [1, 0, 0]).wall(min(0, -s * 7), max(0, -s * 7), y - 2, y + 10.6, 0, math.copysign(1, a), wide=4)
    icicles([m.P(a, y + 10.6, s * .3) for a in np.linspace(-12, 12, 20)], int(z), 26, long=1.3)
    board("name", m.P(0, y + 12.8, s * .25), (0, 0, s), 9.0)
for z in np.arange(1154, 1290, 15.4):  # lanterns along both its walls
    for s in (-1, 1):
        x = cx(z) + float(tr["u"](z)) + s * 8.75
        lantern([x, gy(cx(z) + float(tr["u"](z)), z) + 4.6, z], (-s, 0, 0), 15)


# ---- the viaduct high over the way ------------------------------------------------------------
def viaduct_over(z, up, big, half=2.6):
    y = gy(cx(z), z) + up  # head of the rails
    x0 = cx(z)
    m = Cut(None, [x0, 0, z], [1, 0, 0], [0, 0, 1])
    top, th, r = y - .45, 3.4, 7.0
    ar, piers = [(0.0, big, top - 1.5 - big)], []
    ends = {}
    for s in (-1, 1):
        a = s * (big + th / 2)
        while True:
            piers.append(a)
            a += s * (r * 2 + th)
            if rim(x0 + a, z) > top - r - 4 or abs(a) > 100:
                break
            ar.append((a - s * (r + th / 2), r, top - 1.4 - r))
        a -= s * (r * 2 + th)
        while rim(x0 + a + s * 1.2, z) < top - .4 and abs(a) < 100:  # solid to where the hillside takes it over
            a += s * .5
        ends[s] = a
    for s in (-1, 1):
        lo = lambda a: max(min(top - 1.4 - r, top - 3), rim(x0 + a, z) - 1.5) if abs(a) > big + th else top - 1.5 - big
        for q, rr, sp in ar:
            a0, a1 = (q - rr - th / 2, q + rr + th / 2)
            m.wall(a0, a1, sp, top, s * half, s, [(q, rr, sp)], wide=3.4)
            m.ring(q, rr, sp, s * half, s, 1.1 if rr > 10 else .8, .22)
        for e in (-1, 1):
            a = max((k for k in piers if k * e > 0), key=abs) + e * th / 2
            if (ends[e] - a) * e > .2:
                m.wall(min(a, ends[e]), max(a, ends[e]), lambda k: min(top - .5, rim(x0 + k, z) - 1.5), top, s * half, s, wide=3)
        m.course(ends[-1], ends[1], top - .15, s * half, s, .42, .36, 0, long=1.6)
        m.wall(ends[-1], ends[1], top + .2, top + 1.05, s * half, s), m.wall(ends[-1], ends[1], top + .2, top + 1.05, s * (half - .5), -s)
        m.course(ends[-1], ends[1], top + 1.0, s * half, s, .28, .14, .64, long=1.6, both=True)
        heap([m.P(a, top + 1.24, s * (half - .25)) for a in np.linspace(ends[-1], ends[1], 60)], (0, 0, 1), .40, .30, 7 + s, step=2.2)
        icicles([m.P(a, top - .15, s * (half + .3)) for a in np.linspace(ends[-1], ends[1], 40)], 60 + s, 40, long=1.2)
    for q, rr, sp in ar:
        m.soffit(q, rr, sp, -half, half, None, dark=.7)
    for a in piers:
        ys = min(sp for q, rr, sp in ar if abs(abs(a - q) - rr - th / 2) < .1)
        yb = max(sp for q, rr, sp in ar if abs(abs(a - q) - rr - th / 2) < .1)
        foot = min(rim(x0 + a + d, z + e) for d in (-2, 2) for e in (-3, 3)) - 1.5
        if yb > ys + .1:  # beside the great arch the pier carries on up to the small one
            for s in (-1, 1):
                m.wall(a if a > 0 else a - th / 2, a + th / 2 if a > 0 else a, ys, yb, s * half, s)
            Cut(None, m.P(a, 0, 0), [0, 0, 1], [1, 0, 0]).wall(-half, half, ys, yb, math.copysign(th / 2, a), math.copysign(1, a))
        if ys > foot:
            tall_pier(m.P(a, 0, 0), [1, 0, 0], th, half * 2, foot, ys, grow=.03, step=9, dim=400, touch=True)
        drift_foot(np.array([x0 + a, 0, z]), 4.6, 1.3, int(a))
        busy.append((x0 + a, z, 6))
    a, b = np.array([x0 + ends[-1], y, z]), np.array([x0 + ends[1], y, z])
    bed(a, b, half - .45, [0.0], seed=9)
    track(a, b)
    for s in (-1, 1):
        p = np.array([x0 + ends[s], y, z])
        t = lambda q, s=s: rim(x0 + ends[s] + s * 2.0, z + s * -q) + .2
        mouth(p, (-s, 0, 0), (0.0,), (-4.6, 4.6), t, high=5.8, deep=8, foot=-2.5, seed=30 + s)
    return a, b


a, b = viaduct_over(334.0, 31.0, 25.0)
run("Sky", "express", b, a, 19.0, 60, -9)


# ---- along the line ----------------------------------------------------------------------------
def poles():
    last_ = None
    for z in np.arange(240, L_(1760), 36.0):  # telegraph poles on the left shoulder
        if any(k["z"] - 8 < z < k["z"] + k["w"] + 8 for k in vc.CRACKS if "path" not in k) or 826 < z < 1062 or 326 < z < 342 or any(a < z < b for a, b in ((1944, 1976), (2114, 2146), (2314, 2346), (2440, 2500), (3120, 3500), (3640, 3850), (4070, 4110), (4462, 4500))):
            last_ = None
            continue
        u = -float(vc.floor_w(z)) - 5
        p, g = X3(z, u), props[chunk(z)]
        q = p + [g_.uniform(-.35, .35), 7.6, g_.uniform(-.35, .35)]
        g.tube([p - [0, 1, 0], (p + q) / 2, q, q + [0, .16, 0]], [.16, .14, .115, .02], 7, "beam", (.62, .52, .44))
        arms = []
        for y, w in ((-.35, 1.15), (-1.0, .95)):
            c = q + UPV * y
            bar(g, c - [w, 0, .14], c + [w, 0, -.14], .10, .13, "beam", (.60, .50, .42), ends=True)
            for s in (-1, 1):
                bar(g, c + [s * w * .62, -.04, -.14], c + [0, -.55, -.1], .035, .05, "steel", IRON)
                for w_ in (.92, .52):
                    a = c + [s * w * w_, .06, -.14]
                    g.lathe([(.05, 0), (.06, .12), (.03, .19)], a, 4, "steel", (.75, .86, .84))
                    arms.append(a + UPV * .13)
            heap([c + [-w, .06, -.14], c + [w, .06, -.14]], (0, 0, 1), .055, .07, int(z), step=.55)
        if last_:
            for a, b in list(zip(last_, arms))[::2]:
                t = np.linspace(0, 1, 6)[:, None]
                props[chunk((a[2] + b[2]) / 2)].tube(a + (b - a) * t - UPV * (4 * t * (1 - t) * 1.2), .02, 3, "steel", (.10, .10, .11), cap=False)
        last_ = arms
        drift_foot(p, .9, .5, int(z))
        busy.append((p[0], p[2], 2.0))


poles()


def water_tower(z, u):
    """A wooden tank with iron hoops on a braced timber stand; a spout, a ladder, a cap of snow, ice where it leaks."""
    p, g = X3(z, u, -.8), props[chunk(z)]
    n = 8
    at_ = lambda k, r, y: p + [r * math.cos(k * 2 * math.pi / n), y, r * math.sin(k * 2 * math.pi / n)]
    for k in range(n):
        bar(g, at_(k, 3.1, 0), at_(k, 2.5, 7.0), .30, .30, "beam", TIMBER, (1, 0, .3))
        for y0, y1 in ((1.0, 3.8), (3.9, 6.7)):
            r = lambda y: 3.1 - .6 * y / 7
            bar(g, at_(k, r(y0), y0), at_(k + 1, r(y1), y1), .09, .16, "beam", TIMBER)
        bar(g, at_(k, 2.85, 3.85), at_(k + 1, 2.85, 3.85), .14, .2, "beam", TIMBER)
        bar(g, at_(k, 2.6, 7.1), at_(k + 1, 2.6, 7.1), .26, .34, "beam", TIMBER)
    for a in np.linspace(-2.7, 2.7, 6):
        w = math.sqrt(3.3 ** 2 - a * a)
        bar(g, p + [a, 7.38, -w], p + [a, 7.38, w], .2, .24, "beam", TIMBER, ends=True)
    g.lathe([(0, 7.5), (3.05, 7.5), (3.12, 7.6), (2.95, 11.8), (2.8, 11.85)], p, 24, "planks", (.72, .42, .30))
    for y in (7.9, 8.8, 9.8, 10.9, 11.6):
        r = 3.12 - .17 * (y - 7.6) / 4.2
        g.lathe([(r, y), (r + .05, y + .02), (r + .05, y + .11), (r, y + .13)], p, 24, "steel", IRON)
    g.lathe([(3.45, 11.7), (3.5, 11.78), (0, 13.7)], p, 16, "roof", (.7, .66, .66))
    a = np.linspace(0, 2 * np.pi, 17)
    P = np.array([[p + [r * math.cos(t) * (1 + .03 * math.sin(3 * t)), y + .10 * math.sin(2 * t + r), r * math.sin(t) * (1 + .03 * math.sin(3 * t))] for t in a] for r, y in ((3.40, 11.62), (3.66, 11.86), (3.4, 12.28), (2.3, 12.95), (1.1, 13.7), (.05, 14.1))])
    drift(P)
    s = -math.copysign(1, u)
    g.tube([p + [s * 2.8, 8.0, 0], p + [s * 3.6, 8.1, 0], p + [s * 4.6, 7.5, 0], p + [s * 4.9, 6.3, 0]], [.20, .20, .19, .17], 9, "steel", IRON)
    g.tube([p + [s * 4.6, 7.6, 0], p + [s * 3.2, 10.6, 0]], .02, 4, "steel", IRON, cap=False)
    icicles([p + [s * 4.9, 6.3, -.1], p + [s * 4.9, 6.3, .1]], int(z), 4, long=1.6)
    icicles([at_(k, 3.1, 7.5) for k in range(n + 1)], int(z) + 1, 22, long=1.1)
    for w in (-.22, .22):
        g.tube([p + [w, .5, s * 3.35], p + [w, 11.9, s * 3.2]], .03, 4, "steel", IRON, cap=False)
    for y in np.arange(1, 11.8, .42):
        g.tube([p + [-.22, y, s * 3.33], p + [.22, y, s * 3.33]], .02, 4, "steel", IRON, cap=False)
    walls[chunk(z)].box(p + [0, 6, 0], (5.4, 12, 5.4), "stone", (1, 1, 1), None, 0)
    drift_foot(p + [0, .8, 0], 5.2, 1.0, int(z))
    busy.append((p[0], p[2], 6))


water_tower(506, 40), water_tower(1106, -38), water_tower(L_(1552), -40), water_tower(270, -44)
for z, u, a in ((346, 34, -1), (760, 44, -1), (1072, -30, 1), (1118, 38, -1), (L_(1384), 32, -1), (L_(1532), 38, -1), (L_(1676), -34, 1)):
    semaphore(z, u, None, a)
for z, u in ((720, -40), (742, 38), (764, -42), (1096, 30), (L_(1380), -34), (L_(1640), 32), (L_(1700), -32), (L_(1740), 30), (L_(1770), -30)):
    lamp_post(z, u)


def signpost(cell, z, u, wide, up=3.4, turn=0.0):
    """A painted board on two timber posts, square to the way down."""
    p = X3(z, u)
    out = rot_y(turn) @ np.array([0, 0, -1.0])
    s = unit(np.cross(UPV, out))
    h = board(cell, p + UPV * (up + .3), out, wide)
    g = props[chunk(z)]
    for q in (-1, 1):
        f = p + s * q * wide * .36 - out * .16
        bar(g, f * [1, 0, 1] + UPV * (rim(f[0], f[2]) - .8), f + UPV * (up + .3 + h / 2 + .25), .20, .20, "beam", TIMBER, out, ends=True)
        drift_foot(f, .8, .5, int(z + q))
        busy.append((f[0], f[2], 1.6))


signpost("name", 92, -26, 7.0, 3.6, 12)
signpost("road", 318, 30, 5.2, 3.2, -14)
signpost("road", 640, -36, 5.2, 3.2, 14)
signpost("name", 748, 0, 7.0, 4.6) if False else None
signpost("road", 1084, 24, 4.6, 3.0, -16)
signpost("road", L_(1396), -34, 5.2, 3.2, 14)


def rest(z, u, yaw):
    """The old plough engine has been put out to rest up here, its nose in the wind."""
    p = X3(z, u, .55)
    f = rot_y(yaw) @ np.array([1.0, 0, 0])
    q = p + f * 17
    f = unit([f[0], (rim(p[0], p[2]) - rim(p[0] - f[0] * 18, p[2] - f[2] * 18)) / 18, f[2]])
    def both(w):
        rt.engine(w, plough=True, body=(.085, .09, .10), trim=(.50, .07, .04), at=-1.2)
        w.now = (0, 0, 0, 0)
        rt.tender(w, -14.9, (.50, .07, .04), seed=9)
    stand(both, p, axes(f), only_above=False)
    STANDS.append(dict(kind="freight", at=[round(float(q), 3) for q in p - f * 1.2], yaw=round(-math.degrees(math.atan2(f[2], f[0])), 2), pitch=round(-math.degrees(math.asin(f[1])), 2), sun=-9))
    track(p + f * 6 - UPV * .02, p - f * 27 - UPV * .02, seed=4)
    for k in range(6):
        drift_foot(p - f * (k * 4.2 - 2), 2.6, .75, k)
    for k in range(4):
        c = p - f * (3 + k * 5)
        walls[chunk(c[2])].box(c + [0, 2, 0], (5.2, 4.4, 2.8), "stone", (1, 1, 1), axes(f), 0)
        busy.append((c[0], c[2], 6))


STANDS = []  # trains that wait under steam: head of the engine, which way it looks, how far down the sun reaches it
rest(41, -11.5, 8)


def halt(z, u0, u1):
    """The little station at the top: a platform of cut stone behind the waiting train, a shelter, its name, lamps."""
    c = cx(z)
    m = Cut(None, [c, 0, z], [1, 0, 0], [0, 0, 1])
    y = rim(c + (u0 + u1) / 2, z - 2.3) + .55 + 1.05
    low = lambda s: (lambda a: rim(c + a, z + s) - 1.0)
    m.wall(u0, u1, low(0), y, 0, -1, wide=6, touch=True), m.wall(u0, u1, low(5), y, 5, 1, wide=6, touch=True)
    m.course(u0, u1, y - .02, 0, -1, .16, .12, .8, long=1.6), m.course(u0, u1, y - .02, 5, 1, .16, .12, .5, long=1.6)
    for a, s in ((u0, -1), (u1, 1)):
        Cut(None, [c + a, 0, z], [0, 0, 1], [1, 0, 0]).wall(0, 5, min(low(0)(a), low(5)(a)), y, 0, s, touch=True)
    A = np.linspace(u0 + .1, u1 - .1, 16)
    drift(np.array([[[c + a, y + .15 + .16 * abs(float(noise(a, q, 4, 9))) + .22 * max(0, q - 3), z + q] for q in (.75, 1.6, 2.8, 4.0, 5.05)] for a in A]))
    turn_to(walls[chunk(z)], [[c + u0, y, z], [c + u1, y, z], [c + u1, y, z + 5], [c + u0, y, z + 5]], UPV, "stone")
    g, w, a0, a1 = props[chunk(z)], (.52, .30, .19), u0 + 5.5, u1 - 5.5
    for a in (a0, (a0 + a1) / 2, a1):  # the shelter: posts with braces, a back of planks, a lean-to roof
        bar(g, [c + a, y, z + 1.5], [c + a, y + 3.5, z + 1.5], .18, .18, "beam", w), bar(g, [c + a, y, z + 4.3], [c + a, y + 2.7, z + 4.3], .18, .18, "beam", w)
        strap(g, [c + a, y + 2.7, z + 1.5], [c + a, y + 3.4, z + .7], .14, (1, 0, 0), IRON)
    for s in (-1, 1):
        turn_to(g, [[c + a0, y, z + 4.35], [c + a1, y, z + 4.35], [c + a1, y + 2.7, z + 4.35], [c + a0, y + 2.7, z + 4.35]], (0, 0, s), "planks", (.46, .20, .13), (0, 1, 0))
        turn_to(g, [[c + a0 - .5, y + 3.72, z + .5], [c + a1 + .5, y + 3.72, z + .5], [c + a1 + .5, y + 2.62, z + 4.8], [c + a0 - .5, y + 2.62, z + 4.8]], UPV * s, "planks", (.40, .27, .19), (0, 0, 1))
    bar(g, [c + a0 - .5, y + 3.66, z + .5], [c + a1 + .5, y + 3.66, z + .5], .10, .30, "planks", FE_, ends=True)
    drift(np.array([[[c + a, y + 3.78 - (q - .4) * .255 + h + .06 * float(noise(a, q, 2, 4)), z + q] for q, h in ((.32, -.02), (.42, .30), (1.6, .46), (3.4, .46), (4.9, .22), (4.98, -.04))] for a in np.linspace(a0 - .6, a1 + .6, 9)]))
    icicles([[c + a, y + 3.5, z + .46] for a in np.linspace(a0, a1, 14)], 11, 16, long=.6)
    bar(g, [c + a0 + .3, y + .45, z + 3.9], [c + a1 - .3, y + .45, z + 3.9], .42, .06, "planks", (.55, .28, .17), ends=True)
    for a in (a0 + .6, (a0 + a1) / 2, a1 - .6):
        bar(g, [c + a, y, z + 3.9], [c + a, y + .43, z + 3.9], .07, .34, "steel", IRON)
    for a in (a0 + 1.6, a1 - 1.6):
        lantern([c + a, y + 2.9, z + 1.5], (0, 0, -1), 14)
    for a in (u1 - 3.6, u1 - .6):
        bar(g, [c + a, y, z + 3.6], [c + a, y + 3.0, z + 3.6], .13, .13, "beam", w, ends=True)
    board("name", [c + u1 - 2.1, y + 2.35, z + 3.5], (0, 0, -1), 3.6)
    busy.extend((c + a, z + 2.5, 6) for a in np.arange(u0, u1 + 1, 5))


FE_ = (.10, .19, .17)
halt(43.4, -36, -13)
gantry(706, 30, cell="road")
chalet("stadel", 74, 33, 11, 8, 4.6, .6, -104, 0, seed=87)
lamp_post(30, -13), lamp_post(30, 13), lamp_post(104, 22)


def fence(z0, z1, u0, u1, seed=0):
    """A snow fence: leaning slats wired to posts, a drift behind."""
    n = int(math.hypot(z1 - z0, u1 - u0) / 2.4)
    r = np.random.default_rng(seed)
    P = [X3(z0 + (z1 - z0) * k / n, u0 + (u1 - u0) * k / n) for k in range(n + 1)]
    for a, b in zip(P[:-1], P[1:]):
        g = props[chunk(a[2])]
        bar(g, a - UPV * .5, a + [r.uniform(-.1, .1), 1.55, 0], .10, .10, "beam", (.72, .60, .50), (1, 0, 0), ends=True)
        for k in range(5):
            q = a + (b - a) * (k + .5) / 5
            bar(g, q - UPV * .2, q + [r.uniform(-.06, .06), r.uniform(1.05, 1.42), r.uniform(-.06, .06)], .11, .03, "planks", tuple(np.array((.86, .58, .42)) * r.uniform(.7, 1.05)), (1, 0, 0))
        for y in (.45, 1.05):
            bar(g, a + UPV * y, b + UPV * y, .02, .03, "steel", IRON)
    heap([p + UPV * .05 for p in P], (1, 0, .2), 1.0, .75, seed, step=2.2)
    for p in P[::2]:
        busy.append((p[0], p[2], 2.4))


for z0, z1, u0, u1, s in ((254, 290, 40, 44, 1), (372, 404, -36, -39, 2), (690, 722, 44, 41, 3), (1100, 1126, 40, 42, 4), (1326, 1356, -30, -33, 5), (L_(1500), L_(1536), 40, 44, 6), (L_(1570), L_(1600), -34, -40, 7), (L_(1640), L_(1676), -42, -38, 8), (L_(1650), L_(1690), 42, 40, 9)):
    fence(z0, z1, u0, u1, s)

exec(compile((ROOT / "tools/slopes/rails_high.py").read_text(encoding="utf-8"), "rails_works.py", "exec"))
gallery(), corkscrew(), great_trestle(), furrow(), lost_coaches(), roundhouse(), incline()
water_tower(3738, 47), chalet("stadel", 3688, 51, 11, 8, 4.4, .55, -100, 0, seed=93), fence(3770, 3815, 45, 43, 27)  # what an engine shed needs: water, coal

# ---- the station: riders finish under its great roof ----------------------------------------------
F = vc.FINISH
x0, zs, ze, HW = cx(F + 40), F + 26, F + 86, 30.0
base = lambda z: gy(x0, z)
yb = base(F + 40)
FE = (.10, .19, .17)
rib = lambda z, t, r=0.0: np.array([x0 - math.cos(t) * (HW + r), yb + 2.6 + math.sin(t) * (17.0 + r), z])
th = np.linspace(0, np.pi, 19)
zr = np.linspace(zs, ze, 5)
for i, z in enumerate(zr):
    g = props[chunk(z)]
    for k, (a, b) in enumerate(zip(th[:-1], th[1:])):  # ribs: two flanges, a lattice between them
        bar(g, rib(z, a), rib(z, b), .42, .16, "siding", FE, (0, 0, 1)), bar(g, rib(z, a, -1.3), rib(z, b, -1.3), .36, .16, "siding", FE, (0, 0, 1))
        bar(g, rib(z, a), rib(z, (a + b) / 2, -1.3), .10, .10, "steel", FE, (0, 0, 1)), bar(g, rib(z, (a + b) / 2, -1.3), rib(z, b), .10, .10, "steel", FE, (0, 0, 1))
        bar(g, rib(z, a), rib(z, a, -1.3), .12, .12, "steel", FE, (0, 0, 1))
        if i < len(zr) - 1:
            z2 = zr[i + 1]
            q = [rib(z, a, .1), rib(z2, a, .1), rib(z2, b, .1), rib(z, b, .1)]
            o = np.mean(q, 0) - [x0, yb + 2.6, np.mean(q, 0)[2]]
            glass = k in (5, 6, 11, 12)
            for w in (0, 1, 2):
                e = [q[0] + (q[1] - q[0]) * w / 3, q[0] + (q[1] - q[0]) * (w + 1) / 3, q[3] + (q[2] - q[3]) * (w + 1) / 3, q[3] + (q[2] - q[3]) * w / 3]
                if glass:
                    turn_to(g, e, -o, "steel", (.62, .50, .40)), turn_to(g, e, o, "steel", (.52, .42, .36))
                    bar(g, e[0], e[3], .07, .10, "steel", FE, (0, 0, 1))
                else:
                    turn_to(g, e, -o, "planks", (.50, .37, .29), q[1] - q[0])
            bar(g, rib(z, a, -.1), rib(z2, a, -.1), .14, .24, "steel", FE, o)
    for s in (-1, 1):  # the feet: stone piers with a cap; hanging lamps
        p = np.array([x0 + s * HW, 0, z])
        tall_pier(p, [1, 0, 0], 1.7, 1.7, base(z) - 1.0, yb + 2.7, grow=0, step=20, dim=900, touch=True)
        for a in ((.30, .62) if s < 0 else (np.pi - .30, np.pi - .62)):
            h = rib(z, a, -1.4) - [0, 1.5, 0]
            g.tube([h + [0, 1.6, 0], h + [0, .4, 0]], .03, 4, "steel", IRON, cap=False)
            g.lathe([(.52, 0), (.36, .24), (.10, .36), (.05, .46)], h, 10, "steel", FE)
            g.lathe([(.0, -.10), (.13, -.04), (.13, .1)], h, 6, "steel", IRON)
            glow(h - [0, .05, 0], 1.5)
            LAMPS.append([*h.round(2).tolist(), 24, 26, 2])
P = []  # the snow on the roof
for t in np.linspace(.0, np.pi, 25):
    skip = .5 if .82 < t < 1.18 or .82 < np.pi - t < 1.18 else 1
    P.append([rib(z, t, .32 + skip * (.28 + .16 * float(noise(t * 24, z, 6, 3)))) for z in np.linspace(zs - .7, ze + .7, 15)])
drift(np.array(P))
P = np.array(P)
for e, s in ((0, -1), (-1, 1)):
    q = P[:, e]
    drift(np.stack([q, np.array([rib(a[2] - s * .1, t, .05) for a, t in zip(q, np.linspace(0, np.pi, 25))])]), lambda c, s=s: np.tile([0, 0, float(s)], (len(c), 1)))
icicles([rib(zs - .6, t, .05) for t in np.linspace(.1, np.pi - .1, 40)], 90, 60, long=1.4)


def front(z, s, clock):
    """The fan of iron and glass over the entrance."""
    g = props[chunk(z)]
    c = np.array([x0, yb + 9.4, z])
    low = [rib(z, t, -.9) for t in th if rib(z, t)[1] > yb + 9.0]
    for a, b in zip(low[:-1], low[1:]):
        for k in range(3):
            q = [c + (a - c) * k / 3, c + (b - c) * k / 3, c + (b - c) * (k + 1) / 3, c + (a - c) * (k + 1) / 3]
            q = q[1:] if k == 0 else q
            t = (.66, .52, .38) if (k + int(a[0] * 7)) % 3 else (.52, .44, .40)
            turn_to(g, q, (0, 0, s), "steel", t), turn_to(g, q, (0, 0, -s), "steel", t)
            bar(g, c + (a - c) * (k + 1) / 3, c + (b - c) * (k + 1) / 3, .10, .16, "steel", FE, (0, 0, 1))
        bar(g, c, a, .12, .2, "steel", FE, (0, 0, 1))
    bar(g, low[0], low[-1], .5, .6, "siding", FE, (0, 1, 0)), bar(g, low[0] - UPV * .9, low[-1] - UPV * .9, .3, .2, "siding", FE)
    for x in np.linspace(low[0][0], low[-1][0], 22)[1:-1]:
        bar(g, [x, low[0][1] - .9, z], [x + .7, low[0][1] - .3, z], .06, .06, "steel", FE, (0, 0, 1))
    if clock:
        o = c + [0, 4.4, s * .4]
        r = np.linspace(0, 2 * np.pi, 17)
        ring = lambda a, k, e=0.0: o + [math.cos(a) * k, math.sin(a) * k, s * e]
        for a, b in zip(r[:-1], r[1:]):
            bar(g, ring(a, 2.55), ring(b, 2.55), .34, .34, "steel", (.80, .55, .20), (0, 0, 1))
            shine(g, [o + [0, 0, s * .05], ring(a, 2.45, .05), ring((a + b) / 2, 2.45, .05), ring(b, 2.45, .05)], (0, 0, s), (1, .93, .80))
        for k in range(12):
            bar(g, ring(k * np.pi / 6, 1.8, .1), ring(k * np.pi / 6, 2.2, .1), .15 if k % 3 == 0 else .08, .05, "steel", (.03, .03, .035), (0, 0, 1), ends=True)
        for a, k, w in ((np.pi / 2 + s * .52, 1.2, .18), (np.pi / 2 + s * 2.6, 1.9, .11)):
            bar(g, o + [0, 0, s * .14], ring(a, k, .14), w, .05, "steel", (.03, .03, .035), (0, 0, 1), ends=True)
        glow(o + [0, 0, s * .6], 4.2, (.55, .36, .16))
        heap([ring(np.pi / 2 + d, 2.75) for d in (.8, .4, 0, -.4, -.8)], (0, 0, 1), .30, .26, 5)


front(zs - .1, -1, True), front(ze + .1, 1, False)
board("name", [x0, yb + 7.0, zs - .55], (0, 0, -1), 13.0)
for s in (-1, 1):  # platforms with a dressed edge; benches, lamps, trunks
    xa, xb = x0 + s * 18.6, x0 + s * 28.6
    Y = lambda a, lo=rim(xa, zs + 1) + 1.05, hi=rim(xa, ze) + 1.05: lo + (hi - lo) * (a - zs - 1) / (ze - zs - 1)  # it falls with the ground
    m = Cut(None, [xa, 0, 0], [0, 0, 1], [1, 0, 0])
    m.wall(zs + 1, ze, base(zs) - 3.5, Y, 0, -s), m.course(zs + 1, ze, lambda a: Y(a) - .02, 0, -s, .16, .10, .9, long=1.4)
    e = Cut(None, [0, 0, zs + 1], [1, 0, 0], [0, 0, 1])
    e.wall(min(xa, xb), max(xa, xb), base(zs) - 3.5, Y(zs + 1), 0, -1)
    for a in np.arange(zs + 1, ze, 10.0):
        b = min(a + 10, ze)
        turn_to(props[chunk(a)], [[xa + s * .9, Y(a) + .12, a], [xa + s * .9, Y(b) + .12, b], [xb, Y(b) + .12, b], [xb, Y(a) + .12, a]], UPV, "stone", (.66, .64, .62), (0, 0, 1.0))
        turn_to(walls[chunk(a)], [[xa, Y(a) + .1, a], [xa, Y(b) + .1, b], [xb, Y(b) + .1, b], [xb, Y(a) + .1, a]], UPV, "stone")
        walls[chunk(a)].box([(xa + xb) / 2, Y(b) - 1.4, (a + b) / 2], (10, 2.9, b - a), "stone", (1, 1, 1), None, 0)
        p = np.array([x0 + s * 24.6, Y(a + 5) + .12, a + 5])
        g = props[chunk(p[2])]
        for k in (-1, 1):  # a bench with cast-iron ends
            g.tube([p + [s * .30, 0, k * 1.0], p + [s * .22, .42, k * 1.0], p + [s * .36, 1.0, k * 1.0]], .035, 5, "steel", FE)
            g.tube([p + [-s * .22, 0, k * 1.0], p + [-s * .26, .42, k * 1.0], p + [s * .22, .42, k * 1.0]], .035, 5, "steel", FE)
        for d, h in ((-.20, .44), (-.02, .45), (.16, .44), (.27, .66), (.32, .84), (.36, 1.0)):
            q = p + [s * d, h, 0]
            bar(g, q - [0, 0, 1.15], q + [0, 0, 1.15], .15 if h < .5 else .04, .04 if h < .5 else .13, "planks", (.55, .28, .17), ends=True)
        q = np.array([x0 + s * 20.4, Y(a + .6) + .12, a + .6])
        if a > zs + 5:
            g.lathe([(.18, 0), (.18, .7), (.12, .85), (.06, 1.2), (.05, 3.7), (.02, 3.95)], q, 8, "steel", FE)
            for k in (-1, 1):
                lantern(q + [0, 3.0, 0], (0, 0, k), 7)
        for k in range(3):  # trunks that wait for somebody
            if (int(a) + k) % 3 == 0:
                c = q + [s * (1.9 + k * .9), .30 + .0 * k, 2.2]
                g.box(c, (.78, .56, .50), "planks", ((.42, .20, .12), (.20, .24, .16), (.50, .34, .16))[k], rot_y(k * 23 + a), .03)
                for w in (-.24, .24):
                    g.box(c + rot_y(k * 23 + a) @ np.array([w, 0, 0]), (.07, .59, .53), "steel", (.55, .40, .20), rot_y(k * 23 + a), 0)
    heap([[xa - s * .10, Y(a) + .14, a] for a in np.linspace(zs + 1.4, zs + 9, 6)], (1, 0, 0), .8, .35, 3 + s)
# the last express waits at the left platform, its nose towards the riders
R = axes((0, 0, -1.0))
wx = x0 - 16.4
p = np.array([wx, rim(wx, zs + 4) + .42, zs + 4.0])
stand(home_at_last, p, axes([0, rim(wx, zs + 4) - rim(wx, ze), zs + 4 - ze]), only_above=False)
tale(p)
STANDS.append(dict(kind="express", at=[round(float(q), 3) for q in p], yaw=90.0, pitch=0.0, sun=99))
track([p[0], rim(wx, zs - 3) + .40, zs - 3], [p[0], rim(wx, ze) + .40, ze], seed=8)
o = np.array([x0 + 23.5, yb + 7.4, zs + 9])
g = props[chunk(o[2])]
g.box(o, (6.6, 6.6, .4), "steel", (.05, .05, .06), None, 0)
show(g, [o + q for q in ((-3.05, -3.05, -.24), (3.05, -3.05, -.24), (3.05, 3.05, -.24), (-3.05, 3.05, -.24))], (0, 0, -1), 1)
for a in (-3.35, 3.35):
    bar(g, o + [a, -3.4, -.1], o + [a, 3.4, -.1], .16, .5, "siding", FE, (0, 0, 1)), bar(g, o + [-3.4, a, -.1], o + [3.4, a, -.1], .16, .5, "siding", FE, (0, 0, 1))
for q in (-2.6, 2.6):
    g.tube([o + [q, 3.4, 0], o + [q, 9.0, 0]], .05, 4, "steel", IRON, cap=False)
chalet("farmhouse", F + 34, 47, 17, 10, 5.6, .5, -90, 0, seed=77)  # the station master's house and the goods shed, deep in snow
chalet("hut", F + 60, -46, 12, 8, 4.8, .5, 90, 0, seed=79)
chalet("hut", L_(1420), 43, 8, 6, 4.0, .6, -100, 0, seed=81)
chalet("hut", 648, 46, 8, 6, 4.0, .6, -80, 0, seed=83)
chalet("stadel", 318, -47, 11, 8, 4.4, .55, 96, 0, seed=85)
for z in np.arange(zs, ze + 1, 8):
    for u in (-30, -15, 0, 15, 30):
        busy.append((x0 + u, z, 9))


def ground_colour(x, z, u, col, ice):
    """Soot lies along the lines; along both edges of the way stones come through the snow (green tells the shader where)."""
    k = np.zeros_like(np.asarray(z, float))
    for a in (215, 606, L_(1464)):
        k = np.maximum(k, np.exp(-((z - a) / 13) ** 2))
    k = np.maximum(k, 1.5 * np.exp(-((z - 3790) / 62) ** 2) * np.exp(-((np.asarray(u, float) + 4) / 26) ** 2))  # ash of the engines round their house
    k = np.clip(k * (.25 + noise(x, z, 7, 80) * .6), 0, 1)
    col = col * (1 - .16 * k[..., None]) + np.array([.42, .40, .40]) * .16 * k[..., None]
    off = np.abs(np.asarray(u, float)) - vc.floor_w(np.asarray(z, float))
    # long drifts and wind ripples lie in the picture: lit on the side the sun is on, blue behind
    X, Z = np.asarray(x, float), np.asarray(z, float)
    h = lambda a, b: 1.5 * noise(a * .95 - b * .31, (a * .31 + b * .95) * .34, 7.0, 101) + .42 * noise(a * .31 + b * .95, (a * .95 - b * .31) * .16, 1.5, 102) * np.clip(.5 + 1.2 * noise(a, b, 23, 103), 0, 1)
    r = np.clip((h(X - .14, Z + .28) - h(X, Z)) * 1.1, -.15, .10)
    col = col * (1 + r[..., None] * np.array([1.0, .86, .62]))
    m = .9 * np.clip(1 - np.abs(off - 5) / 7, 0, 1) * np.clip((noise(x, z, 9, 91) + .5 * noise(x, z, 3.1, 92) - .22) * 3, 0, 1)
    g = col[..., 1:2]
    return col * (1 - m[..., None]) + np.concatenate([g * .82, g, g * .82], -1) * m[..., None]


_extra = extra


def extra():
    for n, c in sorted(TAIL.items(), key=lambda q: -q[1])[:24]:
        print("LATE", n, c, flush=True)
    out = _extra()
    out["Stock"], out["StockFar"] = stock_objects(yard, "Stock"), stock_objects(yard_far, "StockFar")
    return out


for n, make in (("express", rt.express), ("freight", rt.freight)):  # the trains themselves, near and far
    for full in (True, .5, False):
        g = make(rt.Stock(full))
        for t in TRAINS:
            if t["kind"] == n and full is True:
                t["places"] = {k: np.round(np.asarray(q, float), 3).tolist() for k, q in g.places.items()}
                t["long"] = round(g.long, 2)
        o = rt.mesh(bpy, f"{n}_{'full' if full is True else 'mid' if full else 'far'}", g)
        for q in bpy.context.selected_objects:
            q.select_set(False)
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.fbx(filepath=str(OUT / f"RailsTrain_{o.name}.fbx"), use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", bake_space_transform=True,
                                 use_mesh_modifiers=False, mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False, colors_type="LINEAR", path_mode="STRIP")
        bpy.data.objects.remove(o)
for full in (True, False):  # the cars on the incline's rope
    o = rt.mesh(bpy, f"cars_{'full' if full else 'far'}", cable_cars(full))
    for q in bpy.context.selected_objects:
        q.select_set(False)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=str(OUT / f"RailsTrain_{o.name}.fbx"), use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", bake_space_transform=True,
                             use_mesh_modifiers=False, mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False, colors_type="LINEAR", path_mode="STRIP")
    bpy.data.objects.remove(o)
(OUT / "bows.json").write_text(json.dumps(BOWS), encoding="utf-8")
TAIL = {}


def _late(self, pts, uv, tint=(1, 1, 1)):
    import sys as _s
    f, name = _s._getframe(1), "?"
    while f:
        if f.f_code.co_filename.endswith("slope_build.py"):
            name = f.f_code.co_name if f.f_code.co_name != "<module>" else name if name != "?" else f"line {f.f_lineno}"
        f = f.f_back
    if self is props.get(chunk(pts[0][2])):
        TAIL[name, chunk(pts[0][2])] = TAIL.get((name, chunk(pts[0][2])), 0) + len(pts) - 2
    _face(self, pts, uv, tint)


Geo.face = _late
for n, c in sorted(COUNT.items(), key=lambda q: -q[1])[:110]:
    print("BUDGET", n, c, flush=True)
_lathe, _tube, _box, _skip = Geo.lathe, Geo.tube, Geo.box, [0, False]


def lathe_(self, profile, c, sides=16, strip="steel", *a, **k):
    """What slope_build adds after this file: the crowd of snowmen at the finish, half as many and a little plainer."""
    if strip == "snow" and len(profile) > 10:
        _skip[0] += 1
        _skip[1] = _skip[0] % 2 == 0
    if not _skip[1]:
        _lathe(self, profile, c, min(sides, 7), strip, *a, **k)


def tube_(self, pts, *a, **k):
    _skip[1] = _skip[1] and len(pts) < 5
    if not _skip[1]:
        _tube(self, pts, *a, **k)


def box_(self, *a, **k):
    if not _skip[1]:
        _box(self, *a, **k)


Geo.lathe, Geo.tube, Geo.box = lathe_, tube_, box_
_banner = banner


def banner(g, foot, up, out, *a, **k):
    """The boards along the run-out are nearly straight: a third of the pieces does."""
    if len(foot) == 9:
        foot, up, out = foot[::4], up[::4], out[::4]
    _banner(g, foot, up, out, *a, **k)


(OUT / "stands.json").write_text(json.dumps(STANDS), encoding="utf-8")
(OUT / "trains.json").write_text(json.dumps(TRAINS), encoding="utf-8")
(OUT / "glows.json").write_text(json.dumps(GLOWS), encoding="utf-8")
done()
