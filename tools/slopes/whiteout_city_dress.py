"""Whiteout City as it stands: streets of towers up to their tenth floor in snow, roofs and a toppled tower to ride, an office, the metro with its train, a broken highway, the clock plaza, the rescue camp.
Run by slope_build.py inside its own names. The parts are whiteout_city_kit.py's, the pictures city_trim.py's."""
exec(compile((ROOT / "tools/slope_caves.py").read_text(encoding="utf-8"), "slope_caves.py", "exec"))
exec(compile((ROOT / "tools/slopes/wild_kit.py").read_text(encoding="utf-8"), "wild_kit.py", "exec"))
exec(compile((ROOT / "tools/slopes/whiteout_city_kit.py").read_text(encoding="utf-8"), "whiteout_city_kit.py", "exec"))
SR = vc.S
g_ = np.random.default_rng(17)
deck = {d["id"]: d for d in SR.DECKS}
road = {r["id"]: r for r in SR.roads}
way = {k: SR.way(k) for k in SR.WAYS}
AT = lambda z, u, up=0.0: ground(z, u) + [0, up, 0]
PAINT = ((.78, .10, .08), (.10, .28, .60), (.88, .88, .86), (1.0, .42, .02), (.10, .11, .13), (.18, .42, .30), (.52, .55, .60), (.30, .62, .70))


def clear(z, u, r, ways=7.0):
    """Is this spot off every way, every deck and the metro's trench?"""
    zz = np.arange(z - r - 4, z + r + 5, 3.0)
    if min(np.abs(u - f(zz)).min() for f in WAYS) < r + ways:
        return False
    if any(d["z0"] - r - 2 < z < d["z1"] + r + 4 and abs(u - float(d["u"](np.clip(z, d["z0"], d["z1"])))) < d["w"] + r + 3.4 for d in SR.DECKS) or any(c[0] - r < z < c[1] + r and abs(u - float(c[2](z))) < c[3] + r for c in CAVES):
        return False
    return not vc.in_cut(z, u, r)


# ---- roofs to ride ---------------------------------------------------------------
def snowdeck(d, flank, thick=.0, step=2.6):
    """The snow a board runs on: smooth, a little higher at its edges, and what slumps down beside it to the height flank(z, side) gives."""
    zz = np.linspace(d["z0"], d["z1"], int((d["z1"] - d["z0"]) / step) + 2)
    e = lambda z, q: np.array([float(vc.centre(z)) + float(d["u"](z)) + q * d["w"], float(d["y"](z)) - d.get("crown", 0) * q * q + float(vc.S.deck_bank(d, q, z)), z])
    cols, rows = (-1, -.93, -.80, -.5, 0, .5, .80, .93, 1), []
    for z in zz:
        r = [e(z, q) for q in cols]
        for sg, end in ((-1, 0), (1, -1)):
            y, out = flank(z, sg)
            p = r[end if end == 0 else len(r) - 1]
            y = min(y, p[1] - .02)
            k = min(out, .25 + .9 * (p[1] - y))
            a, b = p + [sg * k * .35, (y - p[1]) * .42, 0], p + [sg * k, y - p[1], 0]
            r = [b, a] + r if sg < 0 else r + [a, b]
        rows.append(r)
    foot = [np.array([p[0], min(gy(p[0], zz[0] - 2.4) - .18, p[1]), zz[0] - 2.4]) for p in rows[0]]  # it starts under the snow
    rows[0] = [np.array([p[0], min(p[1], gy(p[0], p[2]) + .16), p[2]]) for p in rows[0]]
    rows, zz = [foot] + rows, np.concatenate([[zz[0] - 2.4], zz])
    for i in range(len(zz) - 1):
        g, w = props[chunk(zz[i])], walls[chunk(zz[i])]
        sh = sheets_.setdefault((d["id"], chunk(zz[i])), g.chart())
        for k in range(len(rows[0]) - 1):
            q = [rows[i][k], rows[i][k + 1], rows[i + 1][k + 1], rows[i + 1][k]]
            snowy(g, q, (0, 1, 0), sh, [(p[0], p[2]) for p in q], mass=True)
            turn_to(w, q, (0, 1, 0), "stone")
    return e


sheets_ = {}


def ridden(d, style, tint, trim=CON, seed=0, things=(), n=3):
    """A terrace of three houses stepping down the hill, their roofs drifted into one ramp. Riders leave it over the last cornice."""
    B_ = d["w"] + 2.9
    zz = np.linspace(d["z0"] + 5, d["z1"] - .4, n + 1)
    tops, H = [], []
    fl = BAY[style][1]
    for k in range(n):
        a, b = zz[k], zz[k + 1]
        zm = (a + b) / 2
        xa, xb = [float(vc.centre(z)) + float(d["u"](z)) for z in (a, b)]
        yaw = math.degrees(math.atan2(xb - xa, b - a))
        top = min(float(d["y"](z)) for z in np.linspace(max(a - 1.3, d["z0"]), min(b + 1.3, d["z1"]), 9)) - .62  # under the ramp all along, its cornices too
        s = House(zm, 0, yaw, (0, 0), seed + k, True, None, (xa + xb) / 2)
        plan, t = rect(2 * B_, b - a + .05), top - s.y
        tn = tuple(np.array(tint) * (1, .90, 1.06)[k % 3])
        s.walls_(plan, None, t, style, tn, blank=())
        cornice(s, plan, t - .55, .72, trim)
        s.lid(plan, t - .02, .34, seed=k)
        for sg in (-1, 1):  # low walls along both sides, a tall one with its chimney where two houses meet
            E = [q for q in s.edges(plan) if q[3][0] * sg > .5][0]
            s.slabbox(E[0], E[1], E[3], .2, E[2] - .2, t - .1, t + .62, -.42, -.06, "roof", trim, snow=.22)
            if k:
                s.g.box(s.P(sg * (B_ - .75), t + .7, -(b - a) / 2 + .1), (1.4, 2.2, .5), "stone", tn, s.R, .05)
                s.chimney(sg * (B_ - .95), t + 1.4, -(b - a) / 2 + .1, 1.1, 1.3, 2, tn)
        H.append((s, plan, t)), tops.append((a, b, top))
        s.drift([q for q in plan], 1.5, 1.9)
        for z in (a, zm, b):
            busy.append((float(vc.centre(z)) + float(d["u"](z)), z, B_ + 1))

    def flank(z, sg):
        for a, b, t in tops:
            if a <= z <= b + .5:
                return t + .30, 2.3
        x = float(vc.centre(z)) + float(d["u"](z)) + sg * (d["w"] + 1.0)
        return gy(x, z) - .1, 3.0
    e = snowdeck(d, flank)
    s, plan, t = H[-1]
    z1 = d["z1"]
    for q in np.linspace(-.86, .86, 7):  # lamps along the last cornice: here the roof ends
        c = e(z1 + .12, q) + [0, -.42, 0]
        s.g.lathe([(.05, -.1), (.16, 0), (.16, .22), (.05, .34)], c, 7, "steel", DARK)
        for n in ((0, 0, 1), (0, 0, -1), (0, 1, 0)):
            n = np.array(n, float)
            a, b = (np.array([1.0, 0, 0]), np.array([0, 0, 1.0]) if n[1] else np.array([0, 1.0, 0]))
            m = c + [0, .11, 0] + n * (.17 if not n[1] else .24)
            shine(s.g, [m - a * .10 - b * .07, m + a * .10 - b * .07, m + a * .10 + b * .07, m - a * .10 + b * .07], n, REDL)
    for k, name, *more in things:
        s, plan, t = H[k]
        L = np.ptp([q[1] for q in plan])
        if name == "tank":
            s.tank(more[0] * (B_ + .2), t - .6, more[1] * L, 1.25, 2.6, 2.6)
        elif name == "mast":
            s.mast(more[0] * (B_ - 1.2), t, more[1] * L, 9, False)
        elif name == "dish":
            s.dish(more[0] * (B_ - 1.3), t + 1.3, more[1] * L, .8, 20 * more[0])
        elif name == "escape":
            E = s.edges(plan)
            s.fire_escape(plan, [i for i, q in enumerate(E) if q[3][0] * more[0] > .5][0], t, style, .5)
        elif name == "blade":
            E = s.edges(plan)
            s.blade(plan, [i for i, q in enumerate(E) if q[3][0] * more[0] > .5][0], .5, t - 7.2, more[1], 6.4)
        elif name == "sign":
            E = s.edges(plan)
            s.fascia(plan, [i for i, q in enumerate(E) if q[3][1] > .5][0], .5, t - 3.6, more[0], 11)
    return H


ridden = tally("ridden", ridden)
ridden(deck["roof_a"], BRICK, (.42, .13, .08), seed=11, things=((0, "tank", 1, .1), (1, "dish", -1, .1), (2, "escape", 1), (1, "blade", 1, "v_hotel"), (2, "sign", "bakery")))
ridden(deck["roof_b"], STONE, (.80, .70, .54), seed=21, things=((0, "dish", 1, 0), (1, "tank", -1, .0), (2, "mast", 1, .1), (2, "sign", "records")))
ridden(deck["roof_c"], BRICK, (.33, .15, .10), seed=31, things=((0, "tank", 1, .1), (2, "dish", -1, .1), (2, "sign", "noodle")))
ridden(deck["roof_d"], LOFT, (.74, .70, .60), seed=41, things=((0, "dish", 1, .1), (1, "tank", 1, 0), (2, "sign", "cinema")))
ridden(deck["roof_e"], STONE, (.72, .52, .40), seed=51, things=((0, "tank", 1, 0), (1, "dish", -1, 0), (2, "sign", "records")))
ridden(deck["shops"], LOFT, (.40, .16, .10), seed=61, things=((0, "tank", 1, 0), (1, "dish", 1, .1), (2, "sign", "bakery")))


# ---- the toppled tower ----------------------------------------------------------------
def toppled(d):
    """It fell down the valley and lies on its back: its glass front is the road, its rooms lie on their sides below."""
    zz = np.linspace(d["z0"], d["z1"], 13)
    e = lambda z, q, dy=0.0: np.array([float(vc.centre(z)) + float(d["u"](z)) + q * d["w"], float(d["y"](z)) + dy, z])
    bank = lambda z, q: float(vc.S.deck_bank(d, q, z))
    in_ = .80  # the glass between the swept-up edges
    o = e(zz[0], 0)
    for a, b in zip(zz[:-1], zz[1:]):
        g, w = props[chunk(a)], walls[chunk(a)]
        q = [e(a, -in_), e(b, -in_), e(b, in_), e(a, in_)]
        up = unit(e(b, 0) - e(a, 0))
        n = unit(np.cross(up, (1.0, 0, 0)) if np.cross(up, (1.0, 0, 0))[1] > 0 else np.cross((1.0, 0, 0), up))
        run = np.linalg.norm(np.diff([e(z, 0) for z in zz[:int(np.argmin(np.abs(zz - a))) + 1]], axis=0), axis=1).sum()
        front(g, q, n, up, e(a, 0), GLASSY, (.42, .50, .58), 0.0, (900 * 1.5, run + 144), 1.0, .8, True)
        cols = (-1, -.96, -.88, -in_)
        for sg in (-1, 1):  # snow the wind has laid along both edges
            for c0, c1 in zip(cols[:-1], cols[1:]):
                f = [e(a, c0 * sg, bank(a, c0 * sg)), e(b, c0 * sg, bank(b, c0 * sg)), e(b, c1 * sg, bank(b, c1 * sg) + (.03 if c1 == -in_ else 0)), e(a, c1 * sg, bank(a, c1 * sg) + (.03 if c1 == -in_ else 0))]
                sh = sheets_.setdefault(("edge", sg, chunk(a)), g.chart())
                snowy(g, f, (0, 1, 0), sh, [(p[0], p[2]) for p in f], mass=True)
                turn_to(w, f, (0, 1, 0), "stone")
        turn_to(w, q, (0, 1, 0), "stone")
        for sg in (-1, 1):
            side = [e(a, sg, bank(a, sg)), e(b, sg, bank(b, sg)), e(b, sg * 1.04, -.5), e(a, sg * 1.04, -.5)]
            snowy(g, side, (sg, .3, 0), g.chart(), [(p[2], p[1]) for p in side])
            low = [min(gy(p[0], p[2]), p[1] - 1) - 1.2 for p in (e(a, sg), e(b, sg))]
            f = [e(a, sg) * [1, 0, 1] + [0, low[0], 0], e(b, sg) * [1, 0, 1] + [0, low[1], 0], e(b, sg, -.2), e(a, sg, -.2)]
            front(g, f, (sg, 0, 0), up, e(a, sg), GLASSY, (.42, .50, .58), 0.1, (600, run + 144), 1.0, .6)
            turn_to(w, f, (sg, 0, 0), "stone")
            g.beam(e(a, sg * 1.01, -.25), e(b, sg * 1.01, -.25), .5, .5, "steel", (.62, .66, .70), bevel=0)
    g, sh = props[chunk(zz[0])], props[chunk(zz[0])].chart()  # the snow runs out over its first panes
    qs = np.linspace(-1, 1, 15)
    lip = [[e(zz[0], q) * [1, 0, 0] + [0, y, z] for y, z in ((gy(e(zz[0], q)[0], zz[0] - 3.4) - .2, zz[0] - 3.4), (max(gy(e(zz[0], q)[0], zz[0]), e(zz[0], q, bank(zz[0], q))[1]) + .10, zz[0] - .2), (e(zz[0] + 1.6, q, bank(zz[0] + 1.6, q))[1] + .07, zz[0] + 1.6), (e(zz[0] + 3, q, bank(zz[0] + 3, q))[1] + .015, zz[0] + 2.6 + 1.5 * abs(math.sin(i * 1.9))))] for i, q in enumerate(qs)]
    for r0, r1 in zip(lip[:-1], lip[1:]):
        for k in range(3):
            f = [r0[k], r1[k], r1[k + 1], r0[k + 1]]
            snowy(g, f, (0, 1, 0), sh, [(p[0], p[2]) for p in f])
    # steel ribs that still hold the glass
    for z in np.arange(zz[0] + 9, zz[-1] - 1, 7.2):
        g = props[chunk(z)]
        for sg in (-1, 1):
            g.beam(e(z, sg * in_, .01), e(z, sg * (in_ - .16), .01), .34, .10, "steel", (.62, .66, .70), bevel=0)
    # its head: a crown of steel that now looks down the valley, the lift house, bent aerials
    z1 = d["z1"]
    g, w = props[chunk(z1)], walls[chunk(z1)]
    U = unit(e(z1, 0) - e(z1 - 4, 0))
    deep = 13.0
    c = lambda q, y, out=0.0: e(z1, q, -y) + U * out
    plain(g, [c(-1, 0), c(1, 0), c(1, deep), c(-1, deep)], (0, 0, 1), "roof", DIRTY, None, True)
    turn_to(w, [c(-1, 0), c(1, 0), c(1, deep), c(-1, deep)], (0, 0, 1), "stone")
    for a, b in (((-1.02, -.1), (1.02, -.1)), ((-1.02, 0), (-1.02, deep)), ((1.02, 0), (1.02, deep))):
        g.beam(c(*a, .5), c(*b, .5), 1.3 if a[1] < 0 else .5, .45 if a[1] < 0 else 1.3, "steel", (.62, .66, .70), (0, 1, 0) if a[1] < 0 else (1, 0, 0), 0)
    for q in np.linspace(-.9, .9, 7):
        shine(g, [c(q - .02, -.22, 1.16), c(q + .02, -.22, 1.16), c(q + .02, .0, 1.16), c(q - .02, .0, 1.16)], (0, 0, 1), REDL)
    for a, b, h, s in ((-.45, 5, 2.6, (5.5, 4.5)), (.42, 7, 1.8, (4, 3))):
        g.box(c(a, b, h / 2), (s[0], s[1], h), "siding", (.62, .64, .68), frame(U), .06)
        for k in range(4):
            m = c(a, b, h + .02)
            plain(g, [m + [-s[0] * .4, -1.2 + k * .7, 0], m + [s[0] * .4, -1.2 + k * .7, 0], m + [s[0] * .4, -.8 + k * .7, .12], m + [-s[0] * .4, -.8 + k * .7, .12]], (0, .3, 1), "steel", DARK)
    for q, y in ((-.1, 3), (.12, 9), (.72, 4)):
        p = c(q, y, 0)
        g.tube([p, p + U * 3, p + U * 5 + [.5, -.7, 0], p + U * 6.4 + [1.4, -2.0, 0]], [.09, .07, .05, .03], 5, "steel", REDL)
    lamp(z1 + 6, float(d["u"](z1)), 5, 20, 24, 2)
    # where it broke off: floors torn open, bent iron, looking out of the snow at its foot
    z0 = d["z0"]
    for k in range(9):
        q = -1.25 + k * .31
        if abs(q) < 1.12:
            continue
        p = AT(z0 + g_.uniform(-3, 8), float(d["u"](z0)) + q * d["w"], .4)
        g = props[chunk(p[2])]
        F_ = frame((g_.uniform(-.4, .4), g_.uniform(-.2, .6), 1), (g_.uniform(-.5, .5), 1, 0))
        g.box(p, (4.4, .45, 5), "roof", CON, F_, .05)
        g.box(p + F_ @ np.array([0, .9, .6]), (3.8, .35, 4), "roof", DIRTY, F_, .05)
        for j in range(5):
            r0 = p + F_ @ np.array([-1.8 + j * .9, .1, 2.4])
            g.tube([r0, r0 + F_ @ np.array([.1, .3, 1.2]), r0 + F_ @ np.array([.5, .9, 1.7])], .035, 3, "steel", RUST, cap=False)
        cap(g, p + F_ @ np.array([0, 1.05, .4]), (3.8, .5, 3.6), F_, (4, 4), .15, seed=k)
    for z in zz:
        busy.append((float(vc.centre(z)) + float(d["u"](z)), z, 14))


toppled = tally("toppled", toppled)
toppled(deck["tower"])


# ---- the broken highway ------------------------------------------------------------------
def highway(d):
    e = lambda z, q, dy=0.0: np.array([float(vc.centre(z)) + float(d["u"](z)) + q * d["w"], float(d["y"](z)) + dy, z])
    snowdeck(d, lambda z, sg: (float(d["y"](z)) - .35, .22))
    step = 5.2
    zz = np.linspace(d["z0"] + 3, d["z1"], int((d["z1"] - d["z0"]) / step))
    sec = [(-1.03, -.30), (-1.03, -.85), (-.62, -1.25), (-.46, -2.7), (.46, -2.7), (.62, -1.25), (1.03, -.85), (1.03, -.30)]  # a hollow box girder with two wings
    for i, (a, b) in enumerate(zip(zz[:-1], zz[1:])):
        g, w = props[chunk(a)], walls[chunk(a)]
        for (q0, y0), (q1, y1) in zip(sec[:-1], sec[1:]):
            f = [e(a, q0, y0), e(b, q0, y0), e(b, q1, y1), e(a, q1, y1)]
            plain(g, f, ((y1 - y0) * d["w"] * -np.sign(q1 - q0 or -q0) if q0 == q1 else (q0 + q1), -1 if q0 != q1 else 0, 0), "roof", CON if q0 == q1 else tuple(np.array(CON) * .8), f[1] - f[0], True)
        turn_to(w, [e(a, -1, -2), e(b, -1, -2), e(b, 1, -2), e(a, 1, -2)], (0, -1, 0), "stone")
        for sg in (-1, 1):  # the parapet that keeps riders on
            if float(d["y"](a)) - gy(e(a, sg)[0], a) < .6:
                continue
            hi = lambda z: max(1.55, float(vc.S.deck_bank(d, 1.0, z)) + .75)
            prof = [(0, 0), (0, 1), (.16, 1), (.16, 0)]
            f = lambda z, k: e(z, sg * 1.03) + [sg * (prof[k][0] - .16), hi(z) if prof[k][1] else -.3, 0]
            for k, n in ((0, (-sg, 0, 0)), (1, (0, 1, 0)), (2, (sg, 0, 0))):
                plain(g, [f(a, k), f(b, k), f(b, k + 1), f(a, k + 1)], n, "roof", CON, f(b, k) - f(a, k), k == 2)
            q = [e(a, sg * 1.03, hi(a)) + [-sg * .20, 0, 0], e(b, sg * 1.03, hi(b)) + [-sg * .20, 0, 0], e(b, sg * 1.03, hi(b) + .23) + [-sg * .08, 0, 0], e(a, sg * 1.03, hi(a) + .23) + [-sg * .08, 0, 0]]
            snowy(g, q, (-sg, 1, 0), g.chart(), [(p[2], p[1]) for p in q])
            q = [q[3], q[2], e(b, sg * 1.03, hi(b) - .03) + [sg * .05, 0, 0], e(a, sg * 1.03, hi(a) - .03) + [sg * .05, 0, 0]]
            snowy(g, q, (sg, 1, 0), g.chart(), [(p[2], p[1]) for p in q])
            turn_to(w, [e(a, sg, -.2), e(b, sg, -.2), e(b, sg, 1.6), e(a, sg, 1.6)], (-sg, 0, 0), "stone")
            for h in (.55, .95):  # reflector rail
                g.beam(e(a, sg * .985, hi(a) - .75 + h * .5), e(b, sg * .985, hi(b) - .75 + h * .5), .05, .10, "steel", (.62, .64, .68), bevel=0)
    for k, z in enumerate(np.arange(d["z0"] + 34, d["z1"] - 4, 24.0)):
        c = e(z, 0, -2.6)
        f, g = gy(c[0], z), props[chunk(z)]
        if c[1] - f > .4:  # a pier with a hammer head
            loft(g, (np.array([c[0], f - 1.5, z]), np.eye(3)[:, [0, 2, 1]] * [[1, 1, 1], [1, 1, 1], [1, 1, 1]]), [[(x * w_, y * 1.0, l) for x, y in ((-1, -.6), (-.7, -1), (.7, -1), (1, -.6), (1, .6), (.7, 1), (-.7, 1), (-1, .6))] for l, w_ in ((0, 1.7), (max(.6, c[1] - f - .6), 1.5), (c[1] - f + 1.5, 4.2))], "roof", None, CON)
            busy.append((c[0], z, 3))
        s = -1 if k % 2 else 1
        p = e(z + 7, s * 1.02, 1.4)
        lamp_post(z + 7, 0, -s, 7.5, (-s * 3, 0), base=p)
    for z, s, name in ((d["z0"] + 58, -.52, "tenth"), (d["z0"] + 58, .52, "plaza")):  # signs over the road
        g = props[chunk(z)]
        w_, h_ = 8.2, 2.05
        c = e(z, s, 7.2)
        board(g, [c + [-w_ / 2, 0, -.14], c + [w_ / 2, 0, -.14], c + [w_ / 2, h_, -.14], c + [-w_ / 2, h_, -.14]], (0, 0, -1), name, .22)
        plain(g, [c + [-w_ / 2, 0, .06], c + [w_ / 2, 0, .06], c + [w_ / 2, h_, .06], c + [-w_ / 2, h_, .06]], (0, 0, 1), "siding", (.55, .57, .60))
        cap(g, c + [0, h_ - .02, -.04], (w_ + .2, .34, .5), None, (7, 2), .06, seed=int(s * 9))
        if s < 0:
            for q in (-1.06, 1.06):
                g.tube([e(z, q, -.4), e(z, q, 9.7)], .17, 8, "steel", STEEL)
            for y, o in ((7.6, .3), (8.8, .3), (7.6, .9), (8.8, .9)):
                g.tube([e(z, -1.06, y) + [0, 0, o], e(z, 1.06, y) + [0, 0, o]], .07, 5, "steel", STEEL)
            for q in np.linspace(-1, .92, 13):
                g.tube([e(z, q, 7.6) + [0, 0, .3], e(z, q + .08, 8.8) + [0, 0, .3], e(z, q + .16, 7.6) + [0, 0, .3]], .035, 3, "steel", STEEL, cap=False)
    for z0, L_, q0, half in ((d["z0"] + 24, 26, -.18, .40), (d["z0"] + 66, 34, .12, .46), (d["z0"] + 112, 30, -.10, .42), (d["z0"] + 152, 24, .05, .50)):
        n = 40
        rows, wave = [], lambda z, s: .15 * math.sin(z * .46 + s) + .05 * math.sin(z * .93 + 2.1 * s) + .015 * math.sin(z * 1.5 + s)  # the wind's edge in metres of road, never quicker than the rows can show
        for k in range(n + 1):
            t = k / n
            z = z0 + L_ * t
            w_ = half * math.sin(math.pi * (.003 + .994 * t)) ** .6
            wl, wr = (w_ * (1 + wave(z, z0 + 2.4 * sg)) for sg in (-1, 1))
            m = q0 + .10 * math.sin(z * .35 + z0)
            rim = .055 * min(1, w_ / .12)  # trodden snow, thin enough for the road to show through
            f = lambda q, o: e(z, q) + [0, float(vc.S.deck_bank(d, q, z)) - d.get("crown", 0) * q * q + o, 0]
            rows.append((z, m - wl, m + wr, f(m - wl, .015), f(m - wl + rim, .018), f(m - wl + 2 * rim, .02), f(m, .022), f(m + wr - 2 * rim, .02), f(m + wr - rim, .018), f(m + wr, .015)))
        for kk, (r0, r1) in enumerate(zip(rows[:-1], rows[1:])):
            g = props[chunk(r0[0])]
            sh = sheets_.setdefault(("bare road", z0, chunk(r0[0])), g.chart())
            for i, tint in zip(range(3, 9), ((.80, .85, .93), (.52, .56, .64), None, None, (.52, .56, .64), (.80, .85, .93))):
                q = [r0[i], r0[i + 1], r1[i + 1], r1[i]]
                if tint:  # trodden snow: the same grain as the snow beside it
                    snowy(g, q, (0, 1, 0), sh, [(p[0], p[2]) for p in q], tint)
                else:
                    plain(g, q, (0, 1, 0), "steel", (.20, .21, .25), r1[i] - r0[i])
        for z in np.arange(z0 + 2, z0 + L_ - 4, 6.0):  # its lane lines
            for q in (-.33, 0, .33):
                a, b = np.interp(z + 1.4, [r_[0] for r_ in rows], [r_[1] for r_ in rows]), np.interp(z + 1.4, [r_[0] for r_ in rows], [r_[2] for r_ in rows])
                if a + .05 < q < b - .05:
                    y_ = lambda z, q: e(z, q) + [0, .05, 0]
                    plain(props[chunk(z)], [y_(z, q - .009), y_(z, q + .009), y_(z + 2.8, q + .009), y_(z + 2.8, q - .009)], (0, 1, 0), "steel", (1.0, .50, .04) if q == 0 else (.85, .85, .82))
    z = d["z1"]
    g = props[chunk(z)]
    end_ = [e(z, q, y) for q, y in sec]
    plain(g, end_, (0, 0, 1), "roof", DIRTY)
    for k in range(9):  # torn edge: lumps of road on bent iron
        q = -.92 + k * .23
        c = e(z, q, -.55)
        g.box(c + [0, 0, g_.uniform(.1, .7)], (1.9, .5, g_.uniform(.8, 2.0)), "roof", DIRTY, frame((g_.uniform(-.2, .2), -g_.uniform(.05, .4), 1)), .05)
        for j in (-.5, .4):
            r0 = c + [j, 0, .8]
            g.tube([r0, r0 + [g_.uniform(-.2, .2), -.2, 1.1], r0 + [g_.uniform(-.7, .7), -g_.uniform(.6, 1.6), 1.9]], .045, 3, "steel", RUST, cap=False)
    # it goes on across the gap: a second piece lies in the snow further down
    for z in np.arange(d["z0"], d["z1"], 8):
        busy.append((float(vc.centre(z)) + float(d["u"](z)), z, 11))
    for z, q, yaw, t, taxi in ((d["z0"] + 78, .74, 8, 3, True), (d["z0"] + 118, -.76, -12, 1, False), (d["z0"] + 150, .76, 175, 0, False)):
        car(z, float(d["u"](z)) + q * d["w"], yaw, PAINT[t], .30, (-8, 0), taxi, up=float(d["y"](z)) + .1)


highway = tally("highway", highway)
highway(deck["highway"])


# ---- the metro ------------------------------------------------------------------------
def tiled(g, q, out, tint):
    """Glazed tiles, a third of a metre each."""
    q = np.asarray(q, float)
    a, b = unit(q[1] - q[0]), unit(q[3] - q[0])
    h = max((p - q[0]) @ b for p in q)
    put(g, q, out, [(((p - q[0]) @ a + q[0][2]) / 5.3, (1 + .02 + .96 * np.clip((p - q[0]) @ b / max(h, 2.65), 0, 1)) / 8) for p in q], tint)


def metro(r, z0, z1):
    """A station under the snow: coffered vault, tiled walls, a platform on the right, a train standing on the left."""
    zz = np.linspace(z0, z1, int((z1 - z0) / 5.0) + 1)
    W, HH = 12.4, 8.4
    flo = np.array([gy(float(vc.centre(z) + r["u"](z)), z) for z in zz])
    flo = np.convolve(np.pad(flo, 2, "edge"), np.ones(5) / 5, "valid")
    F = lambda z: float(np.interp(z, zz, flo))
    X = lambda z: float(vc.centre(z) + r["u"](z))
    # its section: skirting, tiles, a band of colour, tiles, then the vault
    th = np.linspace(.0, np.pi, 11)
    sec = [(-W, -1.0), (-W, 1.1), (-W, 2.5), (-W, 2.95), (-W, 3.6)] + [(-W * math.cos(t), 3.6 + (HH - 3.6) * math.sin(t)) for t in th[1:-1]] + [(W, 3.6), (W, 2.95), (W, 2.5), (W, 1.1), (W, -1.0)]
    m = len(sec)
    P = lambda i, k, o=0.0: np.array([X(zz[i]) + sec[k][0] * (1 + o / W), flo[i] + sec[k][1] + (o if 4 < k < m - 5 else 0), zz[i]])
    stat = lambda z: z0 + 38 < z < z1 - 44  # the station proper; before and behind it the bare tunnel
    for i in range(len(zz) - 1):
        zc = (zz[i] + zz[i + 1]) / 2
        g, w, S_ = props[chunk(zc)], walls[chunk(zc)], stat(zc)
        c = np.array([X(zc), F(zc) + 3, zc])
        for k in range(m - 1):
            q = [P(i, k), P(i + 1, k), P(i + 1, k + 1), P(i, k + 1)]
            mid = np.mean(q, 0)
            into = (c - mid) * [1, 1, 0]
            side = k < 4 or k >= m - 5
            band = k in (2, m - 4)
            tint = ((1.0, .44, .04) if band else (.86, .92, .95) if side else (.80, .82, .84)) if S_ else ((.52, .16, .10) if band else (.50, .50, .52))
            if side:
                tiled(g, q, into, tint) if S_ and not band else put(g, q, into, [((p[2] - z0) / 4 * 1.0, (5 + .02 + .96 * .5) / 8) for p in q], tint)
            else:
                if S_:
                    tiled(g, q, into, (.88, .92, .94))
                else:
                    plain(g, q, into, "roof", tint, q[1] - q[0])
                if S_ and 5 <= k <= m - 7:  # coffers: a frame round a sunk field that holds a lamp
                    a0, a1, b1, b0 = [mid + (p - mid) * .70 + unit(-into) * .0 for p in q]
                    N = unit(into)
                    r_ = [mid + (p - mid) * .74 + N * .02 for p in q]
                    d_ = [mid + (p - mid) * .60 + N * .02 for p in q]
                    for j in range(4):
                        plain(g, [r_[j], r_[(j + 1) % 4], d_[(j + 1) % 4], d_[j]], N, "roof", (.46, .50, .55))
                    if k in (7, m - 9) or (k + i) % 4 == 0:
                        l_ = [mid + (p - mid) * .34 + N * .03 for p in q]
                        shine(g, l_, N, (.80, .92, 1.0))
            turn_to(w, q, into, "stone")
            o = [P(i, k, 1.6), P(i + 1, k, 1.6), P(i + 1, k + 1, 1.6), P(i, k + 1, 1.6)]
            if min(np.array(o)[:, 1] - [gy(p[0], p[2]) for p in o]) > -2.5 and not side:  # its back, where it shows above the street
                snowy(g, o, (mid - c) * [1, 1, 0] + [0, .4, 0], sheets_.setdefault(("hump", chunk(zc)), g.chart()), [(p[0], p[2]) for p in o])
                turn_to(w, o, (0, 1, 0), "stone")
        if i % (2 if S_ else 1) == 0:  # ribs
            for k in range(4, m - 5):
                g.beam(P(i, k, -.12), P(i, k + 1, -.12), .42 if S_ else .3, .34, "roof" if S_ else "steel", (.78, .81, .84) if S_ else (.40, .20, .14), up=(0, 0, 1), bevel=0)
            for sg, k in ((-1, 0), (1, m - 1)):
                x = X(zz[i]) + sg * (W - .22)
                g.beam([x, flo[i] - 1, zz[i]], [x, flo[i] + 3.7, zz[i]], .5, .42, "roof" if S_ else "steel", (.78, .81, .84) if S_ else (.40, .20, .14), up=(0, 0, 1), bevel=0)
        if not S_:
            for sg in (-1, 1):  # tunnel lamps in cages, and cables on their brackets
                a = np.array([X(zc) + sg * (W - .12), F(zc) + 2.7, zc])
                shine(g, [a + [0, -.12, -.7], a + [0, -.12, .7], a + [0, .12, .7], a + [0, .12, -.7]], (-sg, 0, 0), (1.0, .80, .52))
                for h in (1.5, 1.75, 2.0):
                    g.beam([X(zz[i]) + sg * (W - .1), flo[i] + h, zz[i]], [X(zz[i + 1]) + sg * (W - .1), flo[i + 1] + h, zz[i + 1]], .09, .09, "steel", (.06, .06, .08), bevel=0)
        if i % 4 == 2:
            LAMPS.append([X(zc), F(zc) + (6.6 if S_ else 4.5), float(zc), 30 if S_ else 15, 30.25, 2])
    # the platform: an edge with a yellow line, tiles, columns, benches, signs
    a_, b_ = z0 + 40, z1 - 46
    pz = np.arange(a_, b_ + .1, 5.0)
    x_ = lambda z, o: X(z) + o
    top = lambda z: F(z) + 1.35
    for a, b in zip(pz[:-1], pz[1:]):
        g, w = props[chunk(a)], walls[chunk(a)]
        A = lambda z, o, h: np.array([x_(z, o), top(z) + h, z])
        for o0, h0, o1, h1, n, st, t in ((7.5, -2.2, 7.5, 0, (-1, 0, 0), "roof", CON), (7.5, 0, 7.95, 0, (0, 1, 0), "steel", (1.0, .50, .03)), (7.95, 0, 12.4, 0, (0, 1, 0), "steel", (.62, .60, .57))):
            q = [A(a, o0, h0), A(b, o0, h0), A(b, o1, h1), A(a, o1, h1)]
            plain(g, q, n, st, t, q[1] - q[0])
            turn_to(w, q, n, "stone")
    for z, sg in ((pz[0], -1), (pz[-1], 1)):  # it ends in ramps of blown snow, nothing to run into
        for k in range(1):
            q = [[x_(z, 7.4), top(z) + .02, z], [x_(z, 12.4), top(z) + .02, z], [x_(z + sg * 7, 12.4), F(z + sg * 7) - .3, z + sg * 7], [x_(z + sg * 7, 7.0), F(z + sg * 7) - .3, z + sg * 7]]
            g = props[chunk(z)]
            snowy(g, q, (0, 1, 0), g.chart(), [(p[0], p[2]) for p in q])
            turn_to(walls[chunk(z)], q, (0, 1, 0), "stone")
            q = [q[0], q[3], [x_(z, 7.4), F(z) - 1, z]]
            snowy(g, q, (-1, 0, 0), g.chart(), [(p[2], p[1]) for p in q])
            turn_to(walls[chunk(z)], q, (-1, 0, 0), "stone")
    for k, z in enumerate(pz[1:-1:2]):  # columns with a capital, clad in tiles
        c, g = np.array([x_(z, 9.0), top(z), z]), props[chunk(z)]
        g.lathe([(.44, 0), (.44, .22), (.34, .26), (.34, 3.1), (.44, 3.3), (.78, 3.9), (.80, 4.1)], c, 10, "steel", (.12, .36, .52) if k % 2 else (.86, .88, .88))
        yv = F(z) + 3.6 + (HH - 3.6) * math.sqrt(max(0, 1 - (9.0 / W) ** 2))
        g.lathe([(.30, 4.0), (.30, yv - top(z) + .6)], c, 8, "roof", CON)
        walls[chunk(z)].lathe([(1.1, -.1), (.45, 1.9), (.45, 4)], c, 6, "stone")
        g.lathe([(1.22, -.12), (.86, .30), (.58, .85), (.42, 1.45)], c, 8, "snow", SNOW1)  # what riders before threw against it
        g.lathe([(.36, 2.05), (.37, 2.1), (.37, 2.5), (.36, 2.55)], c, 10, "steel", (1.0, .50, .03))
        if k % 2 == 0:  # hanging sign with the line's mark
            for s in (-1, 1):
                q = [c + [a - 1.6, b + 2.55, s * .09] for a, b in ((-1.0, 0), (1.0, 0), (1.0, .5), (-1.0, .5))]
                board(g, q if s < 0 else [q[1], q[0], q[3], q[2]], (0, 0, s), "oldtown", .7)
            g.tube([c + [-2.4, 3.05, 0], c + [-2.4, 4.6, 0]], .03, 3, "steel", DARK, cap=False), g.tube([c + [-.8, 3.05, 0], c + [-.8, 4.2, 0]], .03, 3, "steel", DARK, cap=False)
    for k, z in enumerate(np.arange(pz[0] + 5, pz[-1] - 2, 5.0)):  # posters and maps in lit frames, benches below
        g = props[chunk(z)]
        for sg in (1, -1):
            x = X(z) + sg * (W - .06)
            y, dx = (top(z) + .62 if sg > 0 else F(z) + 1.25), (X(z + 1.5) - X(z - 1.5)) / 3
            Rb, x = frame((dx, 0, 1.0)), x - sg * .10
            nm = ("fondue", "outside", "map", "cat", "soup", "mittens", "boards", "radio")[(k * 2 + (sg > 0)) % 8]
            w_, h_ = (1.7, 1.7) if (k * 2 + (sg > 0)) % 8 < 4 else (3.4, 1.7)
            if sg < 0:
                y += 1.1
            f = [np.array([x + a * dx, y + b, z + a]) for a, b in ((-w_ / 2, 0), (w_ / 2, 0), (w_ / 2, h_), (-w_ / 2, h_))]
            f = f if sg < 0 else [f[1], f[0], f[3], f[2]]
            board(g, f, (-sg, 0, 0), nm, .75)
            for a, b, l, h in ((0, -.05, w_ + .2, .1), (0, h_ + .05, w_ + .2, .1), (-w_ / 2 - .05, h_ / 2, .1, h_), (w_ / 2 + .05, h_ / 2, .1, h_)):
                g.box([x + a * dx - sg * .02, y + b, z + a], (.10, h, l), "steel", DARK, Rb, 0)
        if k % 2:
            c = np.array([X(z) + 11.6, top(z), z])
            B_ = frame((0, top(z + 1) - top(z - 1), 2.0))
            g.box(c + B_ @ np.array([0, .46, 0]), (.5, .07, 2.4), "steel", (.62, .30, .12), B_, .02), g.box(c + B_ @ np.array([.28, .85, 0]), (.06, .4, 2.4), "steel", (.62, .30, .12), B_, .02)
            for s in (-.9, .9):
                g.box(c + B_ @ np.array([0, .20, s]), (.44, .5, .08), "steel", DARK, B_, 0)
    # the train on the left track: three cars, two of them lit; snow has blown in as far as its first door
    for k in range(4):
        z = a_ + 5 + k * 16.4
        yaw = math.degrees(math.atan2(X(z + 7) - X(z - 7), 14))
        fall = math.degrees(math.atan2(F(z + 7) - F(z - 7), 14))
        tram(z, X(z) - float(vc.centre(z)) - 7.6, yaw, (.12, .36, .62), .55, (fall, 0), F(z), 15.6, True, (.88, .90, .90), True, False, False, 1.42, (.92, 1.0, 1.10))
        if k in (1, 3):
            LAMPS.append([X(z) - 5.4, F(z) + 2.2, z, 9, 12.5, 2])
    # both mouths: a concrete portal, the line's sign over it, icicles
    for i, s in ((0, -1), (len(zz) - 1, 1)):
        g = props[chunk(zz[i])]
        for k in range(3, m - 4):
            g.beam(P(i, k, .5), P(i, k + 1, .5), 1.7, 1.5, "roof", CON, up=(0, 0, 1), bevel=0)
        for k in (0, m - 2):
            g.beam(P(i, k, .5), P(i, k + (3 if k == 0 else 1), .5) + [0, (3.0 if k else 0), 0], 1.7, 1.5, "roof", CON, up=(0, 0, 1), bevel=0)
        for t in np.linspace(.25, .75, 15):
            ln = g_.uniform(.4, 1.6)
            a = np.array([X(zz[i]) - W * math.cos(t * np.pi), flo[i] + 3.6 + (HH - 3.6) * math.sin(t * np.pi) - .2, zz[i] + s * .85])
            g.lathe([(0, -ln), (.05 + ln * .025, -ln * .45), (.09 + ln * .06, .35)], a, 5, "snow", ICICLE)
        c = np.array([X(zz[i]), flo[i] + HH + 2.6, zz[i] + s * .9])
        for q in (-1, 1):
            f = [c + [a * -q, b, q * .16] for a, b in ((-4.4, -1.1), (4.4, -1.1), (4.4, 1.1), (-4.4, 1.1))]
            board(g, f, (0, 0, q), "oldtown" if s < 0 else "plaza", .8)
        g.beam(c + [-4.6, -1.2, 0], c + [4.6, -1.2, 0], .4, .2, "steel", DARK, bevel=0), g.beam(c + [-4.6, 1.2, 0], c + [4.6, 1.2, 0], .4, .2, "steel", DARK, bevel=0)
        for a in (-3.4, 3.4):
            g.tube([c + [a, -2.6, 0], c + [a, -1.1, 0]], .12, 5, "steel", DARK)
        cap(g, c + [0, 1.25, 0], (9.0, .45, .7), None, (8, 2), .08, seed=i)
    CAVES.append((z0, z1, r["u"], W + 1.4))


metro = tally("metro", metro)
metro(road["metro"], 994, 1170)


# ---- the office --------------------------------------------------------------------------
def office(z0, z1, u, half=10.5, high=7.0, storeys=7, n=3, garage=False):
    """The street goes in through its front and out at its back: open floors between two rows of columns, desks thrown together by the snow, daylight through empty window frames."""
    zz, W, fl = np.linspace(z0, z1, n + 1), half + 5.0, BAY[GRID][1]
    X0 = lambda z: float(vc.centre(z)) + u
    s = House((z0 + z1) / 2, u, 0, (0, 0), 5, True)
    base = gy(X0(z0), z0) + high
    top, plan = base - s.y + storeys * fl, rect(2 * W, z1 - z0)
    tint, inner = (.74, .70, .62), (.84, .86, .88)
    big = rect(2 * W + 2.2, z1 - z0 + 2.2)
    s.walls_(plan, base - s.y - .1, top, GRID, tint)
    s.piers(plan, base - s.y, top + .4, GRID, .9, .7, tint, head=True)
    for k in range(1, storeys):
        s.ring(plan, [(0, top - k * fl - .3), (.55, top - k * fl - .3), (.55, top - k * fl + .3), (0, top - k * fl + .3)], "roof", tint)
        s.ring(plan, [(.58, top - k * fl + .26), (.45, top - k * fl + .5), (0, top - k * fl + .62)], "snow")
    cornice(s, plan, top, 1.0, CON)
    parapet(s, plan, top + .8, .9, tint=tint)
    s.lid(rect(2 * W - .9, z1 - z0 - .9), top + .8, 1.2, seed=4)
    s.bill(-3, top + .8, -(z1 - z0) / 2 + 5, "radio" if garage else "soup", 15, 7.5, 0, 3)
    s.plant(4, top + .8, 10, 12, 10, 3.4), s.mast(9, top + .8, 0, 13), s.tank(-9, top + .8, 12)
    up_ = [i for i, e in enumerate(s.edges(plan)) if e[3][1] < -.5][0]
    s.fascia(big, up_, .5, base - s.y + .8, "cinema", 15)
    st_ = [i for i, e in enumerate(s.edges(plan)) if e[3][0] < -.5][0]
    s.blade(plan, st_, .2, base - s.y + 3, "v_arcade", 9), s.blade(plan, st_, .8, base - s.y + 6, "v_bowl", 7.5)
    for k in range(n):
        a, b = float(zz[k]), float(zz[k + 1])
        g, w = props[chunk(a)], walls[chunk(a)]
        y = gy(X0(a), a) + high
        p = lambda z, q, h: np.array([X0(z) + q, h, z])
        # ceiling: the slab, beams, and what is left of the hung tiles with their lights
        f = [p(a, -W, y), p(b, -W, y), p(b, W, y), p(a, W, y)]
        plain(g, f, (0, -1, 0), "roof", inner), turn_to(w, f, (0, -1, 0), "stone")
        for z in np.linspace(a + 1, b - 1, 4):
            g.beam(p(z, -W, y - .22), p(z, W, y - .22), .45, .5, "roof", inner, bevel=0)
        for i in range(12):
            for j in range(7):
                if garage or g_.random() < .42:
                    continue
                q0, z_ = -W + 2 + i * 2.35, a + 1.2 + j * 2.35
                tilt = g_.uniform(-.7, 0) if g_.random() < .10 else 0
                f = [p(z_, q0, y - .85), p(z_, q0 + 2.2, y - .85 + tilt), p(z_ + 2.2, q0 + 2.2, y - .85 + tilt), p(z_ + 2.2, q0, y - .85)]
                if (i % 3 == 1 and j % 2) and not tilt:
                    shine(g, [np.mean(f, 0) + (v - np.mean(f, 0)) * [.9, 1, .45] for v in f], (0, -1, 0), (1.0, .95, .84))
                else:
                    plain(g, f, (0, -1, 0), "steel", (.90, .89, .86))
        g.tube([p(a, -half - 2.2, y - 1.0), p(b, -half - 2.2, y - 1.0)], .38, 8, "siding", (.70, .72, .74))
        for sg in (-1, 1):
            if base - y > .3:  # the storeys between this ceiling and the block above
                f = [p(a, sg * W, y - .2), p(b, sg * W, y - .2), p(b, sg * W, base + .1), p(a, sg * W, base + .1)]
                front(g, f, (sg, 0, 0), UPV, p(a, sg * W, base + storeys * fl), GRID, tint, .1, (0, fl * 50), 1.0), turn_to(w, f, (sg, 0, 0), "stone")
            # outer wall: sill, piers and lintel round open bays; torn glass, snow on every sill
            for j in range(3):
                za, zb = a + (b - a) * j / 3, a + (b - a) * (j + 1) / 3
                ga, gb = gy(X0(za) + sg * W, za), gy(X0(zb) + sg * W, zb)
                sill = max(ga, gb) + .7
                head = y - 1.1
                for zc, wd in ((za, .55), (zb, .55)):
                    g.box((p(zc, sg * W, 0) * [1, 0, 1]) + [0, (min(ga, gb) - 1 + y) / 2, 0], (.8, y - min(ga, gb) + 1, wd * 2), "roof", tint, None, 0)
                g.box(p((za + zb) / 2, sg * W, (min(ga, gb) - 1 + sill) / 2), (.6, sill - min(ga, gb) + 1, zb - za), "roof", tint, None, 0)
                g.box(p((za + zb) / 2, sg * W, (head + y) / 2 + .2), (.7, y - head + .4, zb - za - .04), "roof", tint, None, 0)
                cap(g, p((za + zb) / 2, sg * W, sill), (.95, .4, zb - za - 1.1), None, (2, 5), .1, seed=int(za + sg))
                for fz in np.linspace(za + .6, zb - .6, 4)[1:-1]:
                    g.beam(p(fz, sg * W, sill), p(fz, sg * W, head), .10, .10, "steel", DARK, (0, 0, 1), 0)
                turn_to(w, [p(za, sg * W, min(ga, gb) - 1), p(zb, sg * W, min(ga, gb) - 1), p(zb, sg * W, y), p(za, sg * W, y)], (-sg, 0, 0), "stone")
                turn_to(w, [p(za, sg * (W + .4), min(ga, gb) - 1), p(zb, sg * (W + .4), min(ga, gb) - 1), p(zb, sg * (W + .4), y), p(za, sg * (W + .4), y)], (sg, 0, 0), "stone")
                # blown in through it: a tongue of snow
                for face in (-1, 1):  # and as much on the other side of the wall: hollow banks a board runs up on
                  sh = g.chart()
                  gr = {}
                  for i0, t in enumerate((0, .12, .42, 1.0)):
                    for j0, v in enumerate(np.linspace(0, 1, 5)):
                        x_ = sg * (W + face * (.35 + t * 5.0 * (.8 + .3 * math.sin(v * 3.1))))
                        z_ = za + (zb - za) * v
                        h_ = 2.7 * (1.0, .56, .18, 0)[i0] * (.86 + .2 * math.sin(v * math.pi + za))
                        gr[i0, j0] = np.array([X0(z_) + x_, gy(X0(z_) + x_, z_) + (h_ if t < 1 else -.12), z_])
                  for i0 in range(3):
                    for j0 in range(4):
                        q = [gr[i0, j0], gr[i0 + 1, j0], gr[i0 + 1, j0 + 1], gr[i0, j0 + 1]]
                        snowy(g, q, (0, 1, 0), sh, [(v[0], v[2]) for v in q])
                        turn_to(w, q, (0, 1, 0), "stone")
            for z in (a + 2.5, (a + b) / 2, b - 2.5):  # columns
                f0 = gy(X0(z) + sg * half, z)
                c = p(z, sg * half, f0 - .6)
                g.lathe([(.60, 0), (.56, y - f0 - .3), (.95, y - f0 + .2), (.95, y - f0 + .6)], c, 8, "roof", inner)
                g.lathe([(.62, 2.6), (.62, 3.0)], c, 8, "steel", (1.0, .42, .04))
                w.lathe([(.6, 0), (.6, y - f0 + .6)], c, 6, "stone")
                prow(z - .5, u + sg * half, 1.0, 4.4, 1.9, seed=int(z))  # snow split on it: a board slides off to the side
            LAMPS.append([X0(a + 7) + sg * 5, y - 1.6, float(a + 7), 24, 24.5, 2])
        if k < n - 1:  # down to the next storey's ceiling
            y2 = gy(X0(b), b) + high
            f = [p(b, -W, y2), p(b, W, y2), p(b, W, y), p(b, -W, y)]
            plain(g, f, (0, 0, -1), "roof", inner), turn_to(w, f, (0, 0, -1), "stone")
            g.beam(p(b, -W, y2 - .1), p(b, W, y2 - .1), .9, .8, "roof", tint, bevel=0)
            for q in (0,):  # exit lamp
                board(g, [p(b, q + a_, y2 + .9 + b_) - [0, 0, .06] for a_, b_ in ((-1.7, 0), (1.7, 0), (1.7, .8), (-1.7, .8))], (0, 0, -1), "tenth", .9)
        # what stood in the rooms, pushed to the sides
        if garage:  # cars that were left here, and lamps along the beams
            for sg in (-1, 1):
                zc = (a + b) / 2 + sg * 3.5
                car(zc, u + sg * (half + 2.0), 90 + g_.uniform(-14, 14), PAINT[(k * 3 + sg) % 8], .25, (0, 0), hazard=k % 3 == 0)
                shine(g, [p(zc - 2, sg * 6 - .12, y - .5), p(zc + 2, sg * 6 - .12, y - .5), p(zc + 2, sg * 6 + .12, y - .5), p(zc - 2, sg * 6 + .12, y - .5)], (0, -1, 0), (1.0, .93, .78))
        for j in range(0 if garage else 5):
            sg = -1 if j % 2 else 1
            z, q = a + 1.8 + j * (b - a - 3) / 5, sg * g_.uniform(half + .7, W - 2.0)
            c = p(z, q, gy(X0(z) + q, z) + g_.uniform(-.15, .2))
            R = frame((g_.uniform(-.5, .5), g_.uniform(-.35, .2), 1), (g_.uniform(-.4, .4), 1, 0)) @ rot_y(90 * g_.integers(0, 4))
            v = lambda x_, y_, z_: c + R @ np.array([x_, y_, z_], float)
            if j % 3 < 2:  # a desk with its screen
                g.box(v(0, .74, 0), (1.6, .06, .8), "steel", (.70, .46, .26), R, .02)
                for e_ in (-1, 1):
                    g.box(v(e_ * .72, .36, 0), (.06, .72, .7), "steel", (.52, .54, .58), R, 0)
                g.box(v(.45, .42, .05), (.42, .56, .55), "steel", (.70, .71, .73), R, 0)
                g.box(v(-.1, .82, .15), (.24, .04, .2), "steel", DARK, R, 0), g.box(v(-.1, 1.12, .18), (.72, .46, .05), "steel", DARK, R, 0)
                shine(g, [v(-.1 + a_ * .33, 1.12 + b_ * .2, .15) for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))], -R[:, 2], (.35, .65, 1.0))
                cap(g, v(.1, .77, 0), (1.3, .16, .6), R, (3, 2), .05, seed=j + k * 5)
                o = c + [-sg * 1.5, 0, .4]
                g.lathe([(.30, .04), (.05, .10), (.05, .42), (.24, .46), (.25, .54), (0, .55)], o, 7, "steel", DARK), g.box(o + [sg * -.2, .85, 0], (.08, .55, .46), "steel", (.75, .22, .10), None, .03)
            else:  # shelves with files
                g.box(v(0, 1.0, .2), (1.8, 2.0, .04), "steel", (.50, .52, .55), R, 0)
                for h in range(5):
                    g.box(v(0, .05 + h * .48, 0), (1.8, .04, .42), "steel", (.60, .62, .65), R, 0)
                    if h < 4:
                        x_ = -.85
                        while x_ < .7:
                            w_ = g_.uniform(.06, .22)
                            tn_ = PAINT[g_.integers(0, 8)]
                            for q_, n_ in (([(0, 0, -1), (1, 0, -1), (1, 1, -1), (0, 1, -1)], -R[:, 2]), ([(0, 1, -1), (1, 1, -1), (1, 1, 1), (0, 1, 1)], R[:, 1])):
                                plain(g, [v(x_ + w_ * .9 * e0, .08 + e1 * .34 + h * .48, e2 * .14) for e0, e1, e2 in q_], n_, "steel", tn_)
                            x_ += w_ + (0 if g_.random() < .8 else .25)
                for e_ in (-1, 1):
                    g.box(v(e_ * .9, 1.0, 0), (.04, 2.0, .44), "steel", (.50, .52, .55), R, 0)
    for z, sg, y in ((z0, -1, gy(X0(z0), z0) + high), (z1, 1, gy(X0(zz[-2]), zz[-2]) + high)):  # the torn front and back
        g = props[chunk(z)]
        if sg > 0:
            f = [[X0(z) - W, y, z], [X0(z) + W, y, z], [X0(z) + W, base + .1, z], [X0(z) - W, base + .1, z]]
            front(g, f, (0, 0, 1), UPV, np.array([X0(z) - W, base + storeys * fl, z]), GRID, tint, .1, (0, fl * 50), round(2 * W / 4.2) * 4.2 / (2 * W)), turn_to(walls[chunk(z)], f, (0, 0, 1), "stone")
        for k in range(13):
            q = -W + 1 + k * (2 * W - 2) / 12
            c = np.array([X0(z) + q, y, z])
            g.box(c + [0, -g_.uniform(.1, .5), 0], (2.5, g_.uniform(.6, 1.5), .8), "roof", tint, frame((g_.uniform(-.1, .1), g_.uniform(-.15, .15), 1)), 0)
            for j in range(2):
                r0 = c + [g_.uniform(-1, 1), -.5, 0]
                g.tube([r0, r0 + [g_.uniform(-.2, .2), -.5, sg * .5], r0 + [g_.uniform(-.5, .5), -g_.uniform(.8, 1.7), sg * 1.0]], .035, 3, "steel", RUST, cap=False)
            ln = g_.uniform(.4, 1.8)
            g.lathe([(0, -ln), (.05 + ln * .025, -ln * .45), (.09 + ln * .06, .35)], c + [g_.uniform(-.6, .6), -.7, sg * .3], 5, "snow", ICICLE)
        for q in (-W, W):
            g.box([X0(z) + q, (gy(X0(z) + q, z) - 1.5 + base) / 2, z], (1.5, base - gy(X0(z) + q, z) + 1.5, 1.5), "roof", tint, None, .08)
    CAVES.append((z0, z1, line_u([(z0 - 60, u), (z1 + 60, u)]), W + .4))
    for z in np.arange(z0, z1 + 1, 8):
        busy.append((X0(z), z, W + 3))


office = tally("office", office)
office(420, 474, 33)
exec(compile((ROOT / "tools/slopes/whiteout_city_more.py").read_text(encoding="utf-8"), "whiteout_city_more.py", "exec"))
exec(compile((ROOT / "tools/slopes/whiteout_city_town.py").read_text(encoding="utf-8"), "whiteout_city_town.py", "exec"))
