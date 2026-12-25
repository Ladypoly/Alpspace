"""Whiteout City: towers up to their tenth floor in snow, roofs and a toppled tower to ride, an office, the metro, a broken highway, buried cars, the clock. Run by slope_build.py inside its own names; its trim sheet is city_trim.py's."""
exec(compile((ROOT / "tools/slope_caves.py").read_text(encoding="utf-8"), "slope_caves.py", "exec"))
exec(compile((ROOT / "tools/slopes/wild_kit.py").read_text(encoding="utf-8"), "wild_kit.py", "exec"))
SR = vc.S
g_ = np.random.default_rng(17)
CON, DIRTY, STEEL = (.92, .92, .95), (.62, .62, .66), (.42, .43, .47)
GLOW, REDL = (1.0, .92, .78), (1.0, .10, .06)
BAND = dict(concrete=(0.0, 1.0), glass=(1.0, 2.0))  # the two house fronts: each 32 m long and two floors of 4 m high


def pane(g, q, out, front, u0, u1, v0=0.0, v1=1.0, tint=(1, 1, 1)):
    """A piece of house front. Corners: low left, low right, top right, top left; u in metres along the house, v 0 to 1 over two floors."""
    q = np.asarray(q, float)
    b = BAND[front][0]
    V_ = lambda v: (b + .008 + v * .984) / 8
    uv = [(u0 / 32, V_(v0)), (u1 / 32, V_(v0)), (u1 / 32, V_(v1)), (u0 / 32, V_(v1))]
    if np.cross(q[1] - q[0], q[3] - q[0]) @ np.asarray(out, float) < 0:
        q, uv = q[[1, 0, 3, 2]], [uv[1], uv[0], uv[3], uv[2]]
    g.face(q, uv, tint)


def clear(z, u, r):
    """Is this spot off every way and every deck?"""
    zz = np.arange(z - r - 6, z + r + 7, 4.0)
    if min(np.abs(u - f(zz)).min() for f in WAYS) < r + 7:
        return False
    return not any(d["z0"] - r < z < d["z1"] + r and abs(u - float(d["u"](np.clip(z, d["z0"], d["z1"])))) < d["w"] + r + 2 for d in SR.DECKS)


def block(z, u, L, W, top, yaw=0.0, front="concrete", lean=(0.0, 0.0), tint=(1, 1, 1), seed=0, roof=True, ledge=True):
    """A house up to its waist in snow. L along the valley, W across, top: metres it stands out of the snow at its middle. lean: degrees forward and sideways."""
    r = np.random.default_rng(seed + int(z * 7 + u))
    x = float(vc.centre(z)) + u
    o = np.array([x, gy(x, z), z])
    a, b = math.radians(lean[0]), math.radians(lean[1])
    R = rot_y(float(vc.yaw(z)) + yaw) @ np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]]) @ np.array([[math.cos(b), math.sin(b), 0], [-math.sin(b), math.cos(b), 0], [0, 0, 1.0]])
    P = lambda sx, y, sz: o + R @ np.array([sx * W / 2, y, sz * L / 2])
    g, w = props[chunk(z)], walls[chunk(z)]
    low = min(gy(*P(sx, 0, sz)[[0, 2]]) for sx in (-1, 1) for sz in (-1, 1)) - o[1] - 2.0
    off = r.integers(0, 16) * 2.0
    for (ax, az), (bx, bz), long in (((-1, -1), (1, -1), W), ((1, -1), (1, 1), L), ((1, 1), (-1, 1), W), ((-1, 1), (-1, -1), L)):
        out = R @ np.array([(ax + bx) / 2.0, 0, (az + bz) / 2.0])
        ground_ = min(gy(*P(ax, 0, az)[[0, 2]]), gy(*P(bx, 0, bz)[[0, 2]])) - o[1] - 1.5
        y = top
        while y > ground_:
            pane(g, [P(ax, y - 8, az), P(bx, y - 8, bz), P(bx, y, bz), P(ax, y, az)], out, front, off, off + round(long / 2) * 2, tint=tint)
            y -= 8
        off += 6
        turn_to(w, [P(ax, low, az), P(bx, low, bz), P(bx, top, bz), P(ax, top, az)], out, "stone")
    turn_to(w, [P(-1, top, -1), P(1, top, -1), P(1, top, 1), P(-1, top, 1)], R[:, 1], "stone")
    if ledge and front == "concrete":  # pillars at the corners and a band every four floors give the flat fronts some depth
        for sx in (-1, 1):
            for sz in (-1, 1):
                g.beam(P(sx, low, sz), P(sx, top, sz), 1.1, 1.1, "roof", tuple(np.array(tint) * .9), up=R[:, 2], bevel=0)
        for y in np.arange(top - 16, low + 4, -16):
            for s in (-1, 1):
                g.box(P(s, y, 0), (.7, .8, L + .9), "roof", tint, R, 0)
                g.box(P(0, y, s), (W + .9, .8, .7), "roof", tint, R, 0)
    elif ledge:
        for k in range(1, int(W // 6)):  # steel fins
            for s in (-1, 1):
                g.beam(P(-1 + 2 * k / int(W // 6), max(low, top - 44), s), P(-1 + 2 * k / int(W // 6), top + 1.2, s), .3, .5, "steel", STEEL, up=R[:, 0], bevel=0)
    for s in (-1, 1):  # parapet
        g.box(P(s, top + .4, 0), (.8, 1.5, L + .9), "roof", CON, R, 0)
        g.box(P(0, top + .4, s), (W + .9, 1.5, .8), "roof", CON, R, 0)
    g.soft_slab(P(0, top - .1, 0), (W - .4, 1.5, L - .4), R, (4, 4), .1, seed=seed + int(z))
    if roof:
        k = r.integers(0, 4)
        if k == 0:  # a water tank on legs
            c = P(.3, top, .2)
            for q in range(4):
                e = R @ np.array([1.6 * (-1) ** q, 0, 1.6 * (1 if q > 1 else -1)])
                g.beam(c + e, c + e + R[:, 1] * 3.4, .22, .22, "steel", STEEL, bevel=0)
            g.lathe([(2.3, 3.2), (2.4, 3.4), (2.4, 7.0), (2.2, 7.1), (0, 8.7)], c, 12, "beam", (.7, .5, .4), R)
            g.lathe([(2.5, 7.1), (2.3, 7.6), (0, 9.2)], c, 12, "snow", (1, 1, 1), R)
        elif k == 1:  # plant room and air ducts
            g.box(P(-.2, top + 2.0, -.15), (W * .42, 4.4, L * .36), "roof", DIRTY, R, 0)
            g.soft_slab(P(-.2, top + 4.1, -.15), (W * .42 + .4, .9, L * .36 + .4), R, (3, 3), .3, seed=int(z))
            g.tube([P(.5, top + 1.6, -.6), P(.5, top + 1.6, .55), P(.1, top + 1.6, .6)], .7, 7, "steel", (.6, .62, .66))
        elif k == 2:  # a mast with its red lamp
            for e in range(3):
                q = R @ np.array([1.3 * math.cos(e * 2.09), 0, 1.3 * math.sin(e * 2.09)])
                g.tube([P(0, top, 0) + q, P(0, top + 15, 0) + q * .15], .12, 4, "steel", REDL if e else WHT, cap=False)
            c = P(0, top + 15.2, 0)
            for s in (-1, 1):
                shine(g, [c + R @ np.array(p) for p in ((-.4, 0, s * .3), (.4, 0, s * .3), (.4, .8, s * .3), (-.4, .8, s * .3))], R[:, 2] * s, REDL)
    busy.append((x, z, max(L, W) * .62))
    return P, R


def ridden(d, front, tint=(1, 1, 1)):
    """A house whose roof is ridden: drifted over at its upper end, standing free at its lower one."""
    slab(d, .5, strip="snow", side="roof")
    z0, z1 = d["z0"] + 2, d["z1"] - .5
    n = max(2, int(round((z1 - z0) / 8)))
    zz = np.linspace(z0, z1, n + 1)
    e = lambda z, q, y: np.array([float(vc.centre(z)) + float(d["u"](z)) + q * (d["w"] - .35), y, z])
    top = lambda z: float(d["y"](z)) - .45
    foot = lambda z, q: gy(float(vc.centre(z)) + float(d["u"](z)) + q * d["w"], z) - 1.2
    for a, b in zip(zz[:-1], zz[1:]):
        for q in (-1, 1):
            low = min(foot(a, q), foot(b, q))
            k = 0
            while max(top(a), top(b)) - k * 8 > low:
                pane(props[chunk(a)], [e(a, q, top(a) - (k + 1) * 8), e(b, q, top(b) - (k + 1) * 8), e(b, q, top(b) - k * 8), e(a, q, top(a) - k * 8)], (q, 0, 0), front, a, a + 8, tint=tint)
                k += 1
            turn_to(walls[chunk(a)], [e(a, q, low), e(b, q, low), e(b, q, top(b)), e(a, q, top(a))], (q, 0, 0), "stone")
    k = 0
    while top(z1) - k * 8 > min(foot(z1, -1), foot(z1, 1)):
        pane(props[chunk(z1)], [e(z1, -1, top(z1) - (k + 1) * 8), e(z1, 1, top(z1) - (k + 1) * 8), e(z1, 1, top(z1) - k * 8), e(z1, -1, top(z1) - k * 8)], (0, 0, 1), front, 0, round(d["w"]) * 2, tint=tint)
        k += 1
    turn_to(walls[chunk(z1)], [e(z1, -1, top(z1) - 12), e(z1, 1, top(z1) - 12), e(z1, 1, top(z1)), e(z1, -1, top(z1))], (0, 0, 1), "stone")
    g = props[chunk((z0 + z1) / 2)]
    for q in (-1, 1):  # a low parapet along the sides, none at the end: that is the jump
        for a, b in zip(zz[:-1], zz[1:]):
            if (a - z0) > 9:
                g.beam(e(a, q, top(a) + .55), e(b, q, top(b) + .55), .6, .9, "roof", CON, bevel=0)
    for q in np.linspace(-.8, .8, 5):  # a string of warning lamps on the edge shows where the roof ends
        c = e(z1 + .1, q, top(z1) - .1)
        shine(g, [c + p for p in ((-.35, -.35, .15), (.35, -.35, .15), (.35, .1, .15), (-.35, .1, .15))], (0, 0, 1), REDL)
        shine(g, [c + p for p in ((-.3, .52, -.3), (.3, .52, -.3), (.3, .52, .1), (-.3, .52, .1))], (0, 1, 0), REDL)
    for z in zz:
        busy.append((float(vc.centre(z)) + float(d["u"](z)), z, d["w"] + 4))


# ---- what is ridden --------------------------------------------------------------
deck = {d["id"]: d for d in SR.DECKS}
for k, (n, front, tint) in enumerate((("roof_a", "concrete", (1, .93, .84)), ("roof_b", "glass", (1, 1, 1)), ("roof_c", "concrete", (.98, .72, .60)), ("roof_d", "concrete", (.86, .95, 1)), ("roof_e", "concrete", (1, .88, .66)))):
    ridden(deck[n], front, tint)

# the toppled tower lies on its back: its front is the road
d = deck["tower"]
e = lambda z, q, dy=0.0: np.array([float(vc.centre(z)) + float(d["u"](z)) + q * d["w"], float(d["y"](z)) + dy, z])
zz = np.arange(d["z0"], d["z1"] + .1, 8.0)
zz[-1] = d["z1"]
for a, b in zip(zz[:-1], zz[1:]):
    g, w = props[chunk(a)], walls[chunk(a)]
    pane(g, [e(b, -1), e(b, 1), e(a, 1), e(a, -1)], (0, 1, 0), "glass", 0, 2 * d["w"], tint=(1.05, 1.05, 1.1))
    turn_to(w, [e(a, -1), e(b, -1), e(b, 1), e(a, 1)], (0, 1, 0), "stone")
    for q in (-1, 1):
        for k in range(2):
            pane(g, [e(b, q, -8 * k - 8), e(b, q, -8 * k), e(a, q, -8 * k), e(a, q, -8 * k - 8)][::-1], (q, 0, 0), "glass", 8 * k, 8 * k + 8)
        turn_to(w, [e(a, q, -12), e(b, q, -12), e(b, q), e(a, q)], (q, 0, 0), "stone")
        g.beam(e(a, q, .1), e(b, q, .1), .8, .8, "roof", CON, bevel=0)
    g.beam(e(b, -1, -.28), e(b, 1, -.28), .5, .62, "roof", CON, bevel=0)
for q, z, s in ((-.62, 850, 5), (.58, 864, 6), (-.5, 880, 5.5), (.66, 890, 4)):  # snow that has stayed on it
    props[chunk(z)].soft_slab(e(z, q, -.12), (s, .42, s * 1.5), None, (4, 5), .5, seed=z)
z1 = d["z1"]
g = props[chunk(z1)]
turn_to(g, [e(z1, -1, -11), e(z1, 1, -11), e(z1, 1), e(z1, -1)], (0, 0, 1), "roof", DIRTY)
turn_to(walls[chunk(z1)], [e(z1, -1, -11), e(z1, 1, -11), e(z1, 1), e(z1, -1)], (0, 0, 1), "stone")
for q in np.linspace(-.9, .9, 7):  # torn floors and bent iron
    g.beam(e(z1, q, -1.2), e(z1, q, -1.2) + [0, 0, g_.uniform(.8, 2.4)], 1.6, .5, "roof", CON, bevel=0)
    for k in range(2):
        c = e(z1, q + g_.uniform(-.08, .08), -g_.uniform(1, 5))
        g.tube([c, c + [g_.uniform(-.4, .4), g_.uniform(-.2, .5), 1.4], c + [g_.uniform(-1, 1), g_.uniform(-.9, 1.1), 2.6]], .07, 4, "steel", (.45, .24, .16), cap=False)
for z in zz:
    busy.append((float(vc.centre(z)) + float(d["u"](z)), z, 14))

# the broken highway
d = deck["highway"]
slab(d, 1.5, strip="snow", side="roof", edge=(.9, .9, .92))
e = lambda z, q, dy=0.0: np.array([float(vc.centre(z)) + float(d["u"](z)) + q * d["w"], float(d["y"](z)) + dy, z])
for z in np.arange(d["z0"] + 26, d["z1"], 6.0):
    b = min(z + 6, d["z1"])
    g = props[chunk(z)]
    for q in (-1, 1):
        g.beam(e(z, q, .45), e(b, q, .45), .45, 1.0, "roof", CON, bevel=0)
        turn_to(walls[chunk(z)], [e(z, q, -.2), e(b, q, -.2), e(b, q, .95), e(z, q, .95)], (-q, 0, 0), "stone")
for k, z in enumerate(np.arange(d["z0"] + 44, d["z1"], 26.0)):
    c = e(z, 0, -1.5)
    f = gy(c[0], z)
    g = props[chunk(z)]
    if c[1] - f > 1.5:
        g.beam([c[0], f - 1, z], c - [0, 1.0, 0], 2.6, 1.6, "roof", CON, bevel=0)
        g.beam(e(z, -.8, -2.1), e(z, .8, -2.1), 1.7, 1.3, "roof", CON, bevel=0)
    s = -1 if k % 2 else 1  # lamp posts lean over the road
    p = e(z + 6, s * 1.03, .4)
    g.tube([p, p + [0, 7, 0], p + [-s * 1.2, 8.2, 0], p + [-s * 3.2, 8.4, 0]], [.16, .12, .1, .1], 6, "steel", STEEL)
    h = p + [-s * 3.0, 8.28, 0]
    shine(g, [h + [-.7, 0, -.25], h + [.7, 0, -.25], h + [.7, 0, .25], h + [-.7, 0, .25]], (0, -1, 0))
    g.soft_slab(h + [0, .1, 0], (1.7, .25, .6), None, (3, 2), .05, seed=k)
z = d["z1"]
g = props[chunk(z)]
for q in np.linspace(-.92, .92, 11):
    c = e(z, q, -g_.uniform(.4, 1.2))
    g.tube([c, c + [g_.uniform(-.3, .3), -.2, 1.2], c + [g_.uniform(-.7, .7), -g_.uniform(.5, 1.6), 2.3]], .07, 4, "steel", (.45, .24, .16), cap=False)
zg = d["z0"] + 34  # the sign over the road
for q in (-1.05, 1.05):
    props[chunk(zg)].beam(e(zg, q, -1), e(zg, q, 9.4), .5, .5, "steel", STEEL, bevel=0)
g = props[chunk(zg)]
g.beam(e(zg, -1.1, 9.2), e(zg, 1.1, 9.2), .5, .7, "steel", STEEL, bevel=0)
for a, b in ((-.9, -.08), (.08, .9)):
    q = [e(zg, a, 6.4) - [0, 0, .4], e(zg, b, 6.4) - [0, 0, .4], e(zg, b, 9.6) - [0, 0, .4], e(zg, a, 9.6) - [0, 0, .4]]
    turn_to(g, q, (0, 0, -1), "steel", (.05, .30, .62))
    m = np.mean(q, 0) - [0, 0, .06]
    for dx, dy, wx in ((-1.4, .7, 4.2), (-.6, -.1, 5.6)):
        turn_to(g, [m + [dx - wx / 2, dy - .16, 0], m + [dx + wx / 2, dy - .16, 0], m + [dx + wx / 2, dy + .16, 0], m + [dx - wx / 2, dy + .16, 0]], (0, 0, -1), "steel", WHT)
    g.soft_slab((q[2] + q[3]) / 2 + [0, 0, .2], (6.6, .35, .7), None, (4, 2), .1, seed=int(a * 9))


road = {r["id"]: r for r in SR.roads}
tube_hall(road["metro"], 950, 1130, 9.8, 8.6)


def office(z0, z1, u, half=10.5, high=7.0, rise=26):
    """A house the way goes through: two rows of pillars, ceilings that step down with the snow, desks thrown about, all windows gone."""
    n = 3
    zz = np.linspace(z0, z1, n + 1)
    X0 = lambda z: float(vc.centre(z)) + u
    top = gy(X0(z0), z0) + high + rise
    W = half + 5.5
    for k in range(n):
        a, b = zz[k], zz[k + 1]
        g, s = props[chunk(a)], walls[chunk(a)]
        y = gy(X0(a), a) + high
        p = lambda z, q, h: np.array([X0(z) + q, h, z])
        turn_to(g, [p(a, -W, y), p(b, -W, y), p(b, W, y), p(a, W, y)], (0, -1, 0), "roof", CON)
        turn_to(s, [p(a, -W, y), p(b, -W, y), p(b, W, y), p(a, W, y)], (0, -1, 0), "stone")
        for sg in (-1, 1):
            low = min(gy(X0(a) + sg * W, a), gy(X0(b) + sg * W, b)) - 1.5
            h = top
            while h > low:
                pane(g, [p(a, sg * W, h - 8), p(b, sg * W, h - 8), p(b, sg * W, h), p(a, sg * W, h)], (sg, 0, 0), "concrete", a, a + round(b - a), tint=(.93, .97, 1.0))
                if h - 8 < y:
                    pane(g, [p(a, sg * (W - .5), h - 8), p(b, sg * (W - .5), h - 8), p(b, sg * (W - .5), h), p(a, sg * (W - .5), h)], (-sg, 0, 0), "concrete", a, a + round(b - a), tint=(.55, .56, .60))
                h -= 8
            turn_to(s, [p(a, sg * W, low), p(b, sg * W, low), p(b, sg * W, top), p(a, sg * W, top)], (sg, 0, 0), "stone")
            turn_to(s, [p(a, sg * (W - .6), low), p(b, sg * (W - .6), low), p(b, sg * (W - .6), top), p(a, sg * (W - .6), top)], (-sg, 0, 0), "stone")
            for z in (a + 3, (a + b) / 2, b - 3):
                f = gy(X0(z) + sg * half, z)
                g.beam(p(z, sg * half, f - 1), p(z, sg * half, y), 1.0, 1.0, "roof", CON, bevel=0)
                s.beam(p(z, sg * half, f - 1), p(z, sg * half, y), 1.0, 1.0, "stone", bevel=0)
                q = p(z + 4, sg * half * .5, y - .12)
                shine(g, [q + [-1.6, 0, -.4], q + [1.6, 0, -.4], q + [1.6, 0, .4], q + [-1.6, 0, .4]], (0, -1, 0))
            LAMPS.append([X0(a + 6), y - 1.5, float(a + 6), 18, 26, 2])
        if k < n - 1:  # the step down to the next ceiling, seen from inside
            y2 = gy(X0(b), b) + high
            turn_to(g, [p(b, -W, y2), p(b, W, y2), p(b, W, y), p(b, -W, y)], (0, 0, -1), "roof", DIRTY)
            turn_to(s, [p(b, -W, y2), p(b, W, y2), p(b, W, y), p(b, -W, y)], (0, 0, -1), "stone")
    for z, sg, y in ((z0, -1, gy(X0(z0), z0) + high), (z1, 1, gy(X0(zz[-2]), zz[-2]) + high)):
        g = props[chunk(z)]
        h = top
        while h > y + .5:
            lo = max(h - 8, y)
            pane(g, [np.array([X0(z) - W, lo, z]), np.array([X0(z) + W, lo, z]), np.array([X0(z) + W, h, z]), np.array([X0(z) - W, h, z])], (0, 0, sg), "concrete", 0, round(2 * W), v0=1 - (h - lo) / 8, tint=(.93, .97, 1.0))
            h -= 8
        turn_to(walls[chunk(z)], [[X0(z) - W, y, z], [X0(z) + W, y, z], [X0(z) + W, top, z], [X0(z) - W, top, z]], (0, 0, sg), "stone")
        g.beam([X0(z) - W, y, z], [X0(z) + W, y, z], 1.4, 1.2, "roof", CON, bevel=0)
        for q in np.arange(-W + 2, W - 1, 1.7):  # torn blinds and icicles over the way in
            ln = g_.uniform(.4, 1.7)
            g.lathe([(0, -ln), (.05 + ln * .025, -ln * .45), (.09 + ln * .06, .35)], np.array([X0(z) + q, y - .6, z + sg * .5]), 5, "snow", ICICLE)
        if sg < 0:
            c = np.array([X0(z), y + 3.4, z - .6])
            for q in (-1, 1):  # two boards that say which way
                show_cell(g, [c + [q * 7 - 3, -2.4, 0], c + [q * 7 + 3, -2.4, 0], c + [q * 7 + 3, 3.2, 0], c + [q * 7 - 3, 3.2, 0]], (0, 0, -1), 0)
    zm = (z0 + z1) / 2
    g = props[chunk(zm)]
    roof_ = [[X0(z0) - W, top, z0], [X0(z1) - W, top, z1], [X0(z1) + W, top, z1], [X0(z0) + W, top, z0]]
    turn_to(g, roof_, (0, 1, 0), "snow")
    turn_to(walls[chunk(zm)], roof_, (0, 1, 0), "stone")
    for k in range(9):  # desks and chairs along the walls
        z, sg = z0 + 4 + k * (z1 - z0 - 8) / 9, (-1) ** k
        c = np.array([X0(z) + sg * (half + 2.2), 0, z])
        c[1] = gy(c[0], z) + .35
        R = rot_y(g_.uniform(0, 360)) @ frame((g_.uniform(-.3, .3), g_.uniform(-.2, .2), 1))
        g.box(c + [0, .4, 0], (1.7, .08, .8), "beam", (.9, .8, .7), R, 0)
        for q in (-1, 1):
            g.box(c + R @ np.array([q * .75, 0, 0]), (.06, .75, .7), "steel", STEEL, R, 0)
    CAVES.append((z0, z1, line_u([(z0 - 60, u), (z1 + 60, u)]), W))
    for z in np.arange(z0, z1 + 1, 8):
        busy.append((X0(z), z, W + 3))


def show_cell(g, q, out, cell, tint=(1, 1, 1)):
    show(g, q, out, cell, tint)


office(384, 432, 33)

# ---- the city round it ----------------------------------------------------------------
tints = ((1, .95, .88), (.95, .76, .64), (.86, .93, 1), (1, .88, .70), (.82, .84, .88), (1, 1, 1))
count = 0
for sg in (-1, 1):
    for row, (off, high, step) in enumerate(((13, (13, 34), 27), (44, (30, 62), 34), (84, (44, 92), 44))):
        z = 318.0 + row * 9
        while z < 1590:
            L, W = g_.uniform(17, 25) + row * 3, g_.uniform(16, 23) + row * 3
            u = sg * (float(vc.floor_w(z)) + off + g_.uniform(-3, 5) + W / 2 - 6)
            if clear(z, u, max(L, W) * .55):
                f = "glass" if g_.random() < (.3 if row == 0 else .5) else "concrete"
                hit = g_.random() < (.34, .22, .10)[row]  # the avalanche pushed it: down the valley and off its feet
                block(z, u, L, W, g_.uniform(*high), g_.uniform(-26, 26) if hit else g_.uniform(-14, 14), f, (g_.uniform(6, 15), g_.uniform(-3, 9) * sg) if hit else (g_.normal(0, 1.6), g_.normal(0, 1.8)), tints[g_.integers(0, 6)] if f == "concrete" else (1, 1, 1), seed=count, ledge=row < 2)
                count += 1
            z += L + step - 17 + g_.uniform(0, 8)
# towers in the middle that part the ways, and two that lean over them
for z, u, L, W, top, yaw, f, lean, t in ((412, -9.5, 15, 8, 0, 0, "glass", (0, 0), 0), (596, -4, 16, 9, 26, 3, "glass", (1, 2), 5), (872, 44, 24, 22, 62, 8, "glass", (3, 13), 5), (604, 52, 22, 20, 58, -6, "concrete", (-2, 14), 1), (1112, -54, 24, 20, 50, 6, "concrete", (0, -11), 3)):
    if top:
        block(z, u, L, W, top, yaw, f, lean, tints[t], seed=900 + int(z))

# what the avalanche left: heaps of broken snow against the houses, thinning out down the valley
lumps = 0
for z in np.arange(300, 1560, 7.5):
    for sg in (-1, 1):
        if g_.random() > .85 - (z - 300) / 2400:
            continue
        u0 = sg * (float(vc.floor_w(z)) + g_.uniform(-2, 7))
        for k in range(g_.integers(3, 7)):
            zz, u = z + g_.normal(0, 3.2), u0 + g_.normal(0, 2.6)
            if min(abs(u - float(f_(zz))) for f_ in WAYS) < 7 or float(vc.pit(float(vc.centre(zz)) + u, zz)) > .1 or vc.in_cut(zz, u, 3):
                continue
            x, r = float(vc.centre(zz)) + u, g_.uniform(.7, 2.1) * (1.5 if k == 0 else 1)
            R = frame((g_.uniform(-1, 1), g_.uniform(-.5, .5), 1), (g_.uniform(-.5, .5), 1, 0))
            props[chunk(zz)].box((x, gy(x, zz) + r * .12, zz), (r * g_.uniform(.9, 1.5), r, r * g_.uniform(.9, 1.6)), "snow", (.93, .96, 1.0), R, r * .22)
            lumps += 1
say("lumps", lumps)

# the clock tower on the plaza
def clock_tower(z, u, top=44, w=9.0, lean=(2, 5)):
    x = float(vc.centre(z)) + u
    o = np.array([x, gy(x, z) - 2, z])
    a, b = math.radians(lean[0]), math.radians(lean[1])
    R = np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]]) @ np.array([[math.cos(b), math.sin(b), 0], [-math.sin(b), math.cos(b), 0], [0, 0, 1.0]])
    g = props[chunk(z)]
    for s_, hw, y0, y1 in ((0, w, 0, top - 13), (1, w + 1.6, top - 13, top)):
        g.box(o + R @ np.array([0, (y0 + y1) / 2, 0]), (hw, y1 - y0, hw), "stone", (1.12, 1.05, .95), R, .2)
    walls[chunk(z)].box(o + R @ np.array([0, top / 2, 0]), (w + 1.6, top, w + 1.6), "stone", (1, 1, 1), R, 0)
    h = (w + 1.6) / 2
    for k in range(4):
        M = R @ rot_y(90 * k)
        c = o + M @ np.array([0, top - 6.5, h + .12])
        show(g, [c + M @ np.array(p) for p in ((-4.4, -4.4, 0), (4.4, -4.4, 0), (4.4, 4.4, 0), (-4.4, 4.4, 0))], M[:, 2], 1)
        for y in (top - 13, top):
            g.box(o + M @ np.array([0, y, h + .1]), (w + 3, .9, .9), "roof", CON, M, 0)
        for y in (10, 20):
            for s in (-1, 1):
                c2 = o + M @ np.array([s * 1.7, y, w / 2 + .06])
                shine(g, [c2 + M @ np.array(p) for p in ((-.6, -2, 0), (.6, -2, 0), (.6, 2, 0), (-.6, 2, 0))], M[:, 2])
    k = [o + R @ np.array(p) for p in ((-h - .7, top + .4, -h - .7), (h + .7, top + .4, -h - .7), (h + .7, top + .4, h + .7), (-h - .7, top + .4, h + .7), (0, top + 15, 0))]
    for e_ in range(4):
        q = [k[e_], k[(e_ + 1) % 4], k[4]]
        m = np.mean(q, 0) - (o + R @ np.array([0, top, 0]))
        turn_to(g, q, m, "snow" if e_ != 2 else "steel", (1, 1, 1) if e_ != 2 else (.20, .42, .36))
    g.tube([k[4] - R[:, 1], k[4] + R[:, 1] * 4], .16, 5, "steel", YEL)
    busy.append((x, z, 12))


clock_tower(1392, 34)


# ---- small things that say how big everything is ------------------------------------------
def car(z, u, yaw, tint, bus=False, sink=.55, up=None):
    """A car or a bus, most of it under the snow."""
    x = float(vc.centre(z)) + u
    y = gy(x, z) if up is None else up
    R = frame((math.sin(math.radians(yaw)), g_.uniform(-.12, .05), math.cos(math.radians(yaw))), (g_.uniform(-.12, .12), 1, 0))
    g = props[chunk(z)]
    L, W = (11.5, 2.5) if bus else (4.3, 1.8)
    side = [(-1, .3), (1, .3), (1, 2.95), (.96, 3.15), (-.97, 3.15), (-1, 2.9)] if bus else [(-1, .35), (1, .35), (1, .8), (.52, .98), (.22, 1.45), (-.5, 1.48), (-.84, 1.0), (-1, .92)]
    o = np.array([x, y - (1.6 if bus else sink), z])
    p = lambda a, h, s: o + R @ np.array([s * (W / 2 - (max(0, h - (2.0 if bus else .95)) * (.06 if bus else .32))), h, a * L / 2])
    for s in (-1, 1):
        turn_to(g, [p(a, h, s) for a, h in side], R[:, 0] * s, "steel", tint)
        if bus:
            for k in range(6):
                a0 = -.92 + k * .31
                turn_to(g, [p(a0, 1.55, s) + R[:, 0] * s * .03, p(a0 + .27, 1.55, s) + R[:, 0] * s * .03, p(a0 + .27, 2.6, s) + R[:, 0] * s * .03, p(a0, 2.6, s) + R[:, 0] * s * .03], R[:, 0] * s, "steel", (.07, .10, .14))
        else:
            turn_to(g, [p(-.74, 1.02, s) + R[:, 0] * s * .03, p(.42, 1.02, s) + R[:, 0] * s * .03, p(.18, 1.38, s) + R[:, 0] * s * .03, p(-.48, 1.40, s) + R[:, 0] * s * .03], R[:, 0] * s, "steel", (.06, .08, .11))
    for (a0, h0), (a1, h1) in zip(side[1:], side[2:] + side[:1]):
        q = [p(a0, h0, -1), p(a0, h0, 1), p(a1, h1, 1), p(a1, h1, -1)]
        glass = not bus and (abs(h0 - h1) > .3 and h1 != side[0][1] and h0 != side[0][1])
        turn_to(g, q, np.mean(q, 0) - (o + R[:, 1] * (1.6 if bus else .8)), "steel", (.06, .08, .11) if glass else tint)
    top = 3.12 if bus else 1.44
    g.soft_slab(o + R @ np.array([0, top, 0 if bus else -.3]), (W * (.96 if bus else .8), .3, L * (.97 if bus else .36)), R, (3, 4), .12, seed=int(z))
    if not bus and g_.random() < .4:  # its hazard lights are still blinking away
        for s in (-1, 1):
            c = p(-1, .72, s * .75) - R[:, 2] * .03
            shine(g, [c + R @ np.array(q) for q in ((-.16, -.08, 0), (.16, -.08, 0), (.16, .08, 0), (-.16, .08, 0))], -R[:, 2], (1, .35, .05))


paint = ((.85, .12, .10), (.10, .30, .62), (.92, .92, .92), (.95, .66, .08), (.12, .13, .15), (.20, .46, .32), (.55, .58, .62))
spots = [(z, s) for z in np.arange(306, 1600, 15) for s in (-1, 1)]
for z, s in spots:
    z, u = z + g_.uniform(-5, 5), s * g_.uniform(8, float(vc.floor_w(z)) - 3)
    if min(abs(u - float(f(z))) for f in WAYS) < 6.5 or not all(not (dd["z0"] - 4 < z < dd["z1"] + 4 and abs(u - float(dd["u"](z))) < dd["w"] + 3) for dd in SR.DECKS) or float(vc.pit(float(vc.centre(z)) + u, z)) > .1 or vc.in_cut(z, u, 3) or any(c[0] - 2 < z < c[1] + 2 and abs(u - float(c[2](z))) < c[3] + 2 for c in CAVES) or any(math.hypot(float(vc.centre(z)) + u - b[0], z - b[1]) < b[2] * .8 for b in busy):
        continue
    k = g_.random()
    if k < .16:
        car(z, u, g_.uniform(-40, 40), ((.86, .14, .10), (.95, .72, .10))[int(z) % 2], bus=True)
    elif k < .62:
        car(z, u, g_.uniform(0, 360), paint[g_.integers(0, 7)], sink=g_.uniform(.35, .75))
    elif k < .86:  # a street lamp, only its head out
        x = float(vc.centre(z)) + u
        p, sg = np.array([x, gy(x, z) - .5, z]), -np.sign(u)
        h = g_.uniform(2.6, 5)
        g = props[chunk(z)]
        g.tube([p, p + [0, h, 0], p + [sg * .7, h + .8, 0], p + [sg * 1.9, h + .9, 0]], [.12, .1, .08, .08], 5, "steel", STEEL)
        c = p + [sg * 1.8, h + .8, 0]
        shine(g, [c + [-.5, 0, -.2], c + [.5, 0, -.2], c + [.5, 0, .2], c + [-.5, 0, .2]], (0, -1, 0))
        g.soft_slab(c + [0, .1, 0], (1.3, .22, .5), None, (3, 2), .05, seed=int(z))
    else:  # traffic lights, still at work
        x = float(vc.centre(z)) + u
        p = np.array([x, gy(x, z) - .5, z])
        g = props[chunk(z)]
        g.tube([p, p + [0, 3.0, 0]], .09, 5, "steel", STEEL)
        g.box(p + [0, 3.5, 0], (.5, 1.4, .4), "steel", (.08, .08, .09), None, 0)
        for e_, t in ((.45, REDL), (0, (1, .55, .06)), (-.45, (.1, 1, .3))):
            c = p + [0, 3.5 + e_, -.23]
            if e_ > .3 or g_.random() < .3:
                shine(g, [c + [-.15, -.15, 0], c + [.15, -.15, 0], c + [.15, .15, 0], c + [-.15, .15, 0]], (0, 0, -1), t)
        g.soft_slab(p + [0, 4.2, 0], (.6, .2, .5), None, (2, 2), .05, seed=int(z))

for z, u, yaw, s in ((336, -14, 0, 9), (640, -30, 14, 11), (806, 36, -16, 12), (1200, -26, 12, 12), (1480, 30, -14, 12)):  # billboards
    x = float(vc.centre(z)) + u
    if clear(z, u, 5):
        g, M = props[chunk(z)], rot_y(yaw)
        o = np.array([x, gy(x, z), z])
        for q in (-1, 1):
            g.beam(o + M @ np.array([q * s * .32, -1, .5]), o + M @ np.array([q * s * .32, 4.5, .5]), .5, .5, "steel", STEEL, bevel=0)
        g.box(o + M @ np.array([0, 4 + s / 2, .35]), (s + .8, s + .8, .5), "steel", (.10, .10, .12), M, 0)
        show(g, [o + M @ np.array(p) for p in ((-s / 2, 4, .06), (s / 2, 4, .06), (s / 2, 4 + s, .06), (-s / 2, 4 + s, .06))], -M[:, 2], 0)
        g.soft_slab(o + M @ np.array([0, 4.4 + s, .35]), (s + 1.1, .5, 1.0), M, (6, 2), .2, seed=int(z))
        busy.append((x, z, 7))


def crane(z, u, high, yaw, tip=16):
    """A building crane that leans over the street."""
    x = float(vc.centre(z)) + u
    o = np.array([x, gy(x, z) - 2, z])
    R = rot_y(yaw) @ frame((0, math.sin(math.radians(tip)) * .4, 1), (math.sin(math.radians(tip)), 1, 0))
    g = props[chunk(z)]

    def lattice(a, b, w):
        d_ = (b - a) / np.linalg.norm(b - a)
        M = frame(d_, R[:, 1] if abs(d_ @ R[:, 1]) < .9 else R[:, 0])
        n = max(2, int(np.linalg.norm(b - a) / (w * 1.5)))
        c = [[a + (b - a) * k / n + M[:, 0] * sx * w / 2 + M[:, 1] * sy * w / 2 for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for k in range(n + 1)]
        for e_ in range(4):
            g.beam(c[0][e_], c[n][e_], .24, .24, "steel", YEL, bevel=0)
            for k in range(n):
                g.beam(c[k][e_], c[k + 1][(e_ + 1) % 4], .12, .12, "steel", YEL, bevel=0)
    top = o + R[:, 1] * high
    lattice(o, top, 2.0)
    lattice(top - R[:, 0] * 12, top + R[:, 0] * 40, 1.6)
    g.box(top - R[:, 0] * 11 - R[:, 1] * 1.6, (3, 3, 2.4), "roof", DIRTY, R, 0)
    g.box(top + R @ np.array([1.6, -1.8, 0]), (2, 2.2, 2), "steel", WHT, R, 0)
    peak = top + R[:, 1] * 7
    g.beam(top, peak, .5, .5, "steel", YEL, bevel=0)
    for e_ in (-11, 22, 38):
        g.tube([peak, top + R[:, 0] * e_], .06, 4, "steel", STEEL, cap=False)
    h = top + R[:, 0] * 30
    g.tube([h, h - [0, high * .35, 0]], .05, 4, "steel", STEEL, cap=False)
    g.box(h - [0, high * .35 + .8, 0], (3.0, 1.4, 1.4), "roof", CON, None, 0)
    busy.append((x, z, 5))


for z, u, h, yaw in ((566, 58, 46, 176), (1016, -60, 48, -8), (1330, 62, 44, 170)):
    crane(z, u, h, yaw)
for a, b, h in (((452, -52), (462, 52), 24), ((700, -56), (690, 54), 22), ((1180, -52), (1196, 56), 22), ((1500, -54), (1490, 56), 20)):  # lamps on wires across the street
    p, q = X3(*a, h), X3(*b, h + 2)
    t = np.linspace(0, 1, 25)[:, None]
    ln = p + (q - p) * t - [0, 1, 0] * (4 * t * (1 - t) * 8)
    for i in range(0, 24, 6):
        props[chunk(ln[i][2])].tube(ln[i:i + 7], .05, 3, "steel", DRK, cap=False)
    for k in range(2, 23, 2):
        g, c = props[chunk(ln[k][2])], ln[k] - [0, .5, 0]
        g.lathe([(0, -.32), (.26, -.12), (.26, .14), (.05, .36)], c, 6, "steel", STEEL)
        for s in (-1, 1):
            shine(g, [c + [-.2, -.2, s * .28], c + [.2, -.2, s * .28], c + [.2, .16, s * .28], c + [-.2, .16, s * .28]], (0, 0, s))

# the rescue camp at the end: tents, a big screen, search lights
F = vc.FINISH
for k, (z, u, yw) in enumerate(((F + 24, -44, 60), (F + 40, -34, 30), (F + 24, 44, -60), (F + 40, 34, -30), (F + 60, -14, 8), (F + 60, 14, -8))):
    x = float(vc.centre(z)) + u
    o, M, g = np.array([x, gy(x, z) - .3, z]), rot_y(yw), props[chunk(z)]
    n = 9
    th = np.linspace(0, np.pi, n)
    p = lambda i, a: o + M @ np.array([-math.cos(th[i]) * 5.0, math.sin(th[i]) * 4.6, a])
    for i in range(n - 1):
        for a in range(3):
            q = [p(i, -6 + a * 4), p(i, -2 + a * 4), p(i + 1, -2 + a * 4), p(i + 1, -6 + a * 4)]
            turn_to(g, q, np.mean(q, 0) - o, "snow" if a == 1 or 2 < i < 5 else "steel", WHT if a == 1 or 2 < i < 5 else (1.0, .30, .08))
    for a, s in ((-6, -1), (6, 1)):
        turn_to(g, [p(i, a) for i in range(n)], M[:, 2] * s, "steel", (1.0, .30, .08))
        c = o + M @ np.array([0, 0, a + s * .05])
        shine(g, [c + M @ np.array(q) for q in ((-1.1, 0, 0), (1.1, 0, 0), (1.1, 2.6, 0), (-1.1, 2.6, 0))], M[:, 2] * s)
    walls[chunk(z)].box(o + [0, 2.2, 0], (8.6, 4.4, 12), "stone", (1, 1, 1), M, 0)
    busy.append((x, z, 9))
z = F + 92
x = float(vc.centre(z))
g, o = props[chunk(z)], np.array([x, gy(x, z), z])
for q in (-9, 9):
    g.beam(o + [q, -1, .6], o + [q, 21, .6], .9, .9, "steel", STEEL, bevel=0)
g.box(o + [0, 13, .4], (18.6, 16.6, .6), "steel", (.07, .07, .09), None, 0)
show(g, [o + p for p in ((-8.8, 5, .05), (8.8, 5, .05), (8.8, 21, .05), (-8.8, 21, .05))], (0, 0, -1), 0)
g.soft_slab(o + [0, 21.4, .4], (19.4, .7, 1.4), None, (8, 2), .3, seed=3)
busy.append((x, z, 14))

for k, c in enumerate(vc.CRACKS):  # the street has fallen into the ground
    abyss(c, .35, 30, seed=70 + 5 * k)
    near, far = walk(c, 40)
    for line, s in ((near, -1), (far, 1)):
        for k2 in range(4, len(line) - 4, 3):  # broken pipes and slabs of the street
            p = line[k2]
            into = (far[min(k2, len(far) - 1)] - near[min(k2, len(near) - 1)]) * [1, 0, 1]
            into = into / (np.linalg.norm(into) + 1e-6) * -s
            g = props[chunk(p[2])]
            g.box(p + into * .5 - [0, 1.6 + g_.uniform(0, .4), 0], (3.6, .5, 2.6), "roof", DIRTY, frame(into + [0, g_.uniform(-.3, .1), 0]), 0)
            if g_.random() < .5:
                q = p - [0, g_.uniform(3.5, 7), 0]
                g.tube([q - into * 1.5, q + into * g_.uniform(1.2, 2.8)], g_.uniform(.25, .6), 8, "steel", (.5, .30, .20))

# a rescue helicopter goes round and round over the avenue
heli = Geo()
FX_ = np.array([[0, 0, 1.0], [0, 1, 0], [1, 0, 0]])
turn = np.array([[0, 1.0, 0], [-1, 0, 0], [0, 0, 1]])
heli.lathe([(0, 0), (.7, .25), (1.25, 1.2), (1.35, 2.6), (1.1, 4.2), (.5, 5.6), (.28, 7), (.2, 10.6), (0, 10.8)], (0, 0, 0), 10, "steel", (.92, .18, .08), turn)
heli.box((-10.4, 1.0, 0), (.16, 2.2, 1.3), "steel", WHT, FX_, 0)
for a in range(4):
    t = a * math.pi / 2 + .4
    heli.beam((-2.4, 1.85, 0), (-2.4 + 6.4 * math.cos(t), 1.75, 6.4 * math.sin(t)), .4, .06, "steel", DRK, bevel=0)
heli.tube([(-2.4, 1.0, 0), (-2.4, 1.95, 0)], .16, 5, "steel", DRK)
for s in (-1, 1):
    heli.tube([(-.4, -1.75, s * 1.1), (-4.6, -1.75, s * 1.1)], .08, 4, "steel", DRK)
    for x_ in (-1.4, -3.6):
        heli.beam((x_, -1.7, s * 1.1), (x_, -.8, s * .7), .08, .08, "steel", DRK, bevel=0)
shine(heli, [(.2, -.45, -.4), (.2, -.45, .4), (.05, .25, .4), (.05, .25, -.4)], (1, 0, 0))
c0 = X3(1010, 0, 58)
runs("Helicopter", heli, c0, float(vc.yaw(1000)) - 62, -330, 330, 12, 34, 60)


def ground_colour(x, z, u, col, ice):
    """City snow: tracks and grit where the streets are."""
    k = smooth(300, 380, z) * (1 - smooth(1560, 1620, z)) * np.clip(.35 + noise(x, z, 9, 80) * .5 + noise(x, z, 2.3, 81) * .35, 0, 1) * smooth(4, 26, np.abs(u))
    return col * (1 - .22 * k[..., None]) + np.array([.52, .50, .50]) * .22 * k[..., None]


done()
say("houses", count)
