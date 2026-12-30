"""The new country of the long run: the elevated line with its hanging train, the park, the galleria, the car park, the fallen bridge, the harbour with its stranded ship, the stadium, the canal.
Run by whiteout_city_dress.py in the same names. Everything stands in straight metres; tools/bend.py winds it afterwards."""
IRON, TEAL, HULL, REDP = (.30, .34, .36), (.16, .36, .36), (.10, .17, .30), (.62, .13, .08)
gr_ = np.random.default_rng(71)


def edge_of(d):
    return lambda z, q, dy=0.0: np.array([float(vc.centre(z)) + float(d["u"](z)) + q * d["w"], float(d["y"](z)) + dy, float(z)])


def deckway(d, deep, tint, strip="roof", step=6.0, wall=True, rail_tint=None, top=.75):
    """What a ridden deck is made of: its snow, two girders, its belly, and a low wall or a railing that keeps riders on."""
    e = edge_of(d)
    snowdeck(d, lambda z, sg: (float(d["y"](z)) - .35, .22))
    zz = np.linspace(d["z0"] + 3, d["z1"], max(2, int((d["z1"] - d["z0"]) / step)) + 1)
    free_ = lambda z: float(d["y"](z)) - gy(e(z, 0)[0], z)
    hi = lambda z: float(vc.S.deck_bank(d, 1.0, z)) + top
    for i, (a, b) in enumerate(zip(zz[:-1], zz[1:])):
        g, w = props[chunk(a)], walls[chunk(a)]
        for sg in (-1, 1):
            f = [e(a, sg * 1.03, -.3), e(b, sg * 1.03, -.3), e(b, sg * 1.03, -deep), e(a, sg * 1.03, -deep)]
            plain(g, f, (sg, 0, 0), strip, tint, f[1] - f[0], True)
            turn_to(w, [e(a, sg, -.2), e(b, sg, -.2), e(b, sg, hi(b)), e(a, sg, hi(a))], (-sg, 0, 0), "stone")
            turn_to(w, [e(a, sg * 1.03, hi(a)), e(b, sg * 1.03, hi(b)), e(b, sg * 1.03, -deep), e(a, sg * 1.03, -deep)], (sg, 0, 0), "stone")
            if wall and free_(a) > .5:
                for q0, y0, q1, y1, n in ((sg * 1.012, None, sg * 1.012, 1, (-sg, 0, 0)), (sg * 1.012, 1, sg * 1.032, 1, (0, 1, 0)), (sg * 1.032, 1, sg * 1.032, None, (sg, 0, 0))):
                    y = lambda z, k: -.3 if k is None else hi(z)
                    plain(g, [e(a, q0, y(a, y0)), e(b, q0, y(b, y0)), e(b, q1, y(b, y1)), e(a, q1, y(a, y1))], n, strip if n[1] == 0 else "snow", tint if n[1] == 0 else SNOW1, e(b, 0) - e(a, 0), n[0] * sg > 0)
            elif free_(a) > .5:
                t = rail_tint or tint
                n_p = len(g.f)
                g.beam(e(a, sg * 1.02, -.3), e(a, sg * 1.02, hi(a)), .14, .14, "steel", t, (0, 0, 1), 0)
                STAYS.setdefault(id(g), set()).update(range(n_p, len(g.f)))  # its foot is dark on the snow: it may not go before the snow is far
                for h in (0, .45):
                    g.beam(e(a, sg * 1.02, hi(a) - h), e(b, sg * 1.02, hi(b) - h), .09, .12, "steel", t, bevel=0)
        f = [e(a, -1.03, -deep), e(b, -1.03, -deep), e(b, 1.03, -deep), e(a, 1.03, -deep)]
        plain(g, f, (0, -1, 0), strip, tuple(np.array(tint) * .7), f[1] - f[0]), turn_to(w, f, (0, -1, 0), "stone")
        if i % 3 == 0:
            busy.append((e(a, 0)[0], a, d["w"] + 2))
    return e, zz, free_


def torn(d, e, tint, seed=0):
    """Where a deck ends: lumps of it on bent iron, red lamps."""
    z, g = d["z1"], props[chunk(d["z1"])]
    r = np.random.default_rng(seed)
    n = int(d["w"] * 1.1)
    for k in range(n):
        q = -.93 + 1.86 * k / (n - 1)
        c = e(z, q, -.62)
        g.box(c + [0, 0, r.uniform(0, .4)], (d["w"] * 1.9 / n, .5, r.uniform(.8, 1.7)), "roof", tint, frame((r.uniform(-.2, .2), -r.uniform(.1, .45), 1)), .04)
        for j in (-.4, .4):
            p = c + [j, 0, .7]
            g.tube([p, p + [r.uniform(-.2, .2), -.2, .9], p + [r.uniform(-.6, .6), -r.uniform(.6, 1.4), 1.6]], .04, 3, "steel", RUST, cap=False)
    for q in np.linspace(-.85, .85, 6):
        c = e(z + .1, q, -.34)
        shine(g, [c + [-.14, -.07, .02], c + [.14, -.07, .02], c + [.14, .07, .02], c + [-.14, .07, .02]], (0, 0, 1), REDL)


# ---- the elevated line -------------------------------------------------------------------
def viaduct(d):
    e, zz, free_ = deckway(d, 1.7, TEAL, "steel", 6.0, False, TEAL)
    TR = -1.0 - 3.1 / d["w"]  # the middle of the second track, on the outer side
    for a, b in zip(zz[:-1], zz[1:]):  # that track: two girders, sleepers, rails, snow between
        g = props[chunk(a)]
        for q in (-1.72, -1.06):
            g.beam(e(a, q, -.5), e(b, q, -.5), .3, 1.1, "steel", TEAL, bevel=0)
        plain(g, [e(a, -1.72, .05), e(b, -1.72, .05), e(b, -1.06, .05), e(a, -1.06, .05)], (0, 1, 0), "snow", SNOW1, None, True)
        plain(g, [e(a, -1.72, -.9), e(b, -1.72, -.9), e(b, -1.06, -.9), e(a, -1.06, -.9)], (0, -1, 0), "steel", IRON)
        for o in (-.72, .72):
            g.beam(e(a, TR + o / d["w"], .14), e(b, TR + o / d["w"], .14), .09, .16, "steel", (.50, .42, .38), bevel=0)
        for sg in (-1, 1):  # stiffeners on the plate girder
            for t in (.25, .75):
                z = a + (b - a) * t
                g.beam(e(z, sg * 1.045, -.35), e(z, sg * 1.045, -1.65), .16, .10, "steel", tuple(np.array(TEAL) * 1.2), (0, 0, 1), 0)
    for k, z in enumerate(np.arange(d["z0"] + 30, d["z1"] - 2, 18.0)):  # bents: two splayed columns of lattice, a cross girder
        g, w = props[chunk(z)], walls[chunk(z)]
        g.beam(e(z, -1.75, -2.2), e(z, 1.06, -2.2), .7, 1.1, "steel", TEAL, (0, 1, 0), 0)
        for q, sp in ((-1.55, -.8), (-.72, 0), (.80, .8)):
            t = e(z, q, -2.6)
            f = np.array([t[0] + sp, gy(t[0] + sp, z) - .8, z])
            if t[1] - f[1] < 1.4:
                continue
            for s in (-.42, .42):
                g.beam(t + [s, 0, 0], f + [s * 1.25, 0, 0], .16, .5, "steel", TEAL, (0, 0, 1), 0)
            n = max(1, int((t[1] - f[1]) / 1.3))
            for i in range(n):
                a, b = t + (f - t) * i / n, t + (f - t) * (i + 1) / n
                g.beam(a + [-.42 if i % 2 else .42, 0, 0], b + [.42 if i % 2 else -.42, 0, 0], .06, .10, "steel", TEAL, (0, 0, 1), 0)
            w.lathe([(.8, 0), (.7, t[1] - f[1])], f, 6, "stone")
            busy.append((f[0], z, 2.2))
            mound(z - 1, f[0] - float(vc.centre(z)), 2.2, 3.2, 1.0, seed=int(z) + int(q * 9))
    # a station: platform on the right, a gull-wing roof over it and over the way
    za, zb = 1474.0, 1522.0
    zs = np.arange(za, zb + .1, 8.0)
    for a, b in zip(zs[:-1], zs[1:]):
        g = props[chunk(a)]
        for q0, y0, q1, y1, n, st, t in ((1.06, .9, 1.42, .9, (0, 1, 0), "roof", CON), (1.42, -.3, 1.42, .9, (1, 0, 0), "roof", DIRTY), (1.06, .35, 1.42, .35, (0, -1, 0), "roof", DIRTY)):
            plain(g, [e(a, q0, y0), e(b, q0, y0), e(b, q1, y1), e(a, q1, y1)], n, st, t, e(b, 0) - e(a, 0), True)
        roof_ = [(-.98, 8.3), (.35, 7.3), (1.44, 8.4)]
        for (q0, y0), (q1, y1) in zip(roof_[:-1], roof_[1:]):
            plain(g, [e(a, q0, y0), e(b, q0, y0), e(b, q1, y1), e(a, q1, y1)], (0, -1, 0), "planks", (.72, .60, .46), e(b, 0) - e(a, 0), True)
            sh = sheets_.setdefault(("canopy", chunk(a)), g.chart())
            f = [e(a, q0, y0 + .5), e(b, q0, y0 + .5), e(b, q1, y1 + .5), e(a, q1, y1 + .5)]
            snowy(g, f, (0, 1, 0), sh, [(p[0], p[2]) for p in f], mass=True)
        for q in (-.98, 1.44):
            g.beam(e(a, q, 8.5), e(b, q, 8.5), .14, .55, "steel", TEAL, bevel=0)
        c = (e(a, 1.40, 2.6) + e(b, 1.40, 2.6)) / 2
        if (a - za) % 16 < 1:
            q = [c + [-.02, y, z] for z, y in ((2.4, -.6), (-2.4, -.6), (-2.4, .6), (2.4, .6))]
            board(g, q, (-1, 0, 0), "tenth", .8)
            plain(g, [p + [.08, 0, 0] for p in q], (1, 0, 0), "siding", (.4, .42, .46))
        shine(g, [e(a + 2, .30, 7.25), e(b - 2, .30, 7.25), e(b - 2, .40, 7.25), e(a + 2, .40, 7.25)], (0, -1, 0), (1.0, .93, .78))
    for z in zs:
        g = props[chunk(z)]
        for (q0, y0), (q1, y1) in (((-1.02, 0), (-1.02, 8.3)), ((1.36, .9), (1.36, 8.3))):
            g.lathe([(.26, 0), (.26, .5), (.15, .62), (.15, y1 - y0 - .7), (.30, y1 - y0)], e(z, q0, y0), 8, "steel", TEAL)
        g.beam(e(z, -1.0, 8.1), e(z, .35, 7.15), .16, .3, "steel", TEAL, (0, 1, 0), 0), g.beam(e(z, .35, 7.15), e(z, 1.44, 8.2), .16, .3, "steel", TEAL, (0, 1, 0), 0)
    # the last train: one car hangs over the end, one lies in the snow below
    (OUT / "track.json").write_text(json.dumps([e(z, TR, .24).round(3).tolist() for z in np.arange(d["z0"] + 8, d["z1"] + .1, 3.0)]), encoding="utf-8")  # where the runaway train of tools/act_city.py drives: this track stays free for it
    z = 1645.0
    tram(z, e(z, TR)[0] - float(vc.centre(z)) - .4, 3, (.72, .20, .10), .4, (-58, 6), float(d["y"](z)) - 2.0, 17.4, True, (.80, .82, .82), True, False, True, 1.5, (.95, 1.0, 1.05))
    z = 1676.0
    tram(z, e(d["z1"], TR)[0] - float(vc.centre(d["z1"])) - 3, 24, (.72, .20, .10), .9, (-25, 16), None, 17.4, False, (.80, .82, .82), True, False, True, 1.5)
    mound(z - 9, float(d["u"](d["z1"])) + TR * d["w"] - 4, 5.5, 6, 2.6, seed=5, solid_=True)
    torn(d, e, IRON, 3)


def live_rail(r):
    """The current rail, lifted off its line and lying down the middle of the deck: low iron chairs, both ends bent down into the snow. Called flume_ so that the shared builder puts no masts beside it."""
    p = np.array(r["points"])
    d = unit(p[1] - p[0]), unit(p[-1] - p[-2])
    for a, b in zip(p[:-1], p[1:]):
        props[chunk(a[2])].tube([a, b], .11, 7, "steel", (1.0, .62, .05), cap=False)
    for e_, dr in ((p[0], -d[0]), (p[-1], d[1])):
        props[chunk(e_[2])].tube([e_ + dr * t - UPV * .9 * t * t for t in np.linspace(0, 1.3, 6)], .11, 7, "steel", (1.0, .62, .05))
    for k in range(1, len(p) - 1, 2):
        g = props[chunk(p[k][2])]
        for s in (-.35, .35):
            g.beam(p[k] - [0, .08, 0], p[k] + [s, -1.5, 0], .09, .12, "steel", DARK, (0, 0, 1), 0)


viaduct = tally("viaduct", viaduct)
viaduct(deck["viaduct"])
for r_ in COURSE["rails"]:
    if r_["id"].startswith("flume_"):
        live_rail(r_)


# ---- the park --------------------------------------------------------------------------------
def carousel(z, u, r=7.0):
    """A merry-go-round nobody took in for the winter: a striped tent roof, mirrors round its middle, its horses to their bellies in snow."""
    p, g, w = AT(z, u, -.4), props[chunk(z)], walls[chunk(z)]
    P_ = lambda rr, a, y: p + [rr * math.cos(a), y, rr * math.sin(a)]
    n = 16
    A = np.arange(n + 1) * 2 * math.pi / n
    for k in range(n):
        a, b = A[k], A[k + 1]
        t = REDP if k % 2 else (.92, .86, .72)
        m = (a + b) / 2
        out = np.array([math.cos(m), .7, math.sin(m)])
        plain(g, [P_(r, a, 5.0), P_(r, b, 5.0), P_(1.1, b, 8.4), P_(1.1, a, 8.4)], out, "steel", t, None, True)
        plain(g, [P_(r, a, 5.0), P_(r, b, 5.0), P_(r + .15, b, 3.95), P_(r + .15, a, 3.95)], out * [1, 0, 1], "steel", (.92, .70, .26) if k % 2 else REDP, None, True)
        plain(g, [P_(r, a, 4.95), P_(r, b, 4.95), P_(1.5, b, 5.2), P_(1.5, a, 5.2)], (0, -1, 0), "planks", (.80, .66, .48))
        shine(g, [P_(r + .2, m - .05, 4.1), P_(r + .2, m + .05, 4.1), P_(r + .2, m + .05, 4.5), P_(r + .2, m - .05, 4.5)], out * [1, 0, 1], (1, .84, .5))
        plain(g, [P_(1.6, a, 0), P_(1.6, b, 0), P_(1.6, b, 5.2), P_(1.6, a, 5.2)], out * [1, 0, 1], "steel", (.62, .74, .78) if k % 2 else (.92, .70, .26))
        q = [P_(r - .4, a, 5.28), P_(r - .4, b, 5.28), P_(2.4, b, 7.75), P_(2.4, a, 7.75)]
        if k % 8 < 5:
            snowy(g, [v + unit(out) * .16 for v in q], out, sheets_.setdefault(("carousel", 0), g.chart()), [(v[0] - p[0], v[2] - p[2]) for v in q])
    g.lathe([(1.2, 8.3), (.5, 9.0), (.3, 9.8), (.45, 10.1), (.1, 10.5), (.04, 12), (0, 12.1)], p, 10, "steel", (.92, .70, .26))
    for k in range(8):
        a = k * math.pi / 4 + .2
        c = P_(5.0 if k % 2 else 3.7, a, 1.35 + .4 * math.sin(k * 2.1))
        M = frame((-math.sin(a), 0, math.cos(a)))
        g.tube([[c[0], p[1] - .3, c[2]], [c[0], p[1] + 5.1, c[2]]], .045, 5, "steel", (.92, .74, .34), cap=False)
        t = ((.90, .86, .80), (.24, .20, .20), (.58, .34, .18))[k % 3]
        skin(g, lambda x, y, l, c=c, M=M: c + M @ np.array([x, y, l]), [[(r_ * math.cos(q), y_ + r_ * 1.15 * math.sin(q), l) for q in np.linspace(0, 2 * math.pi, 9)] for l, r_, y_ in ((-.85, .05, .1), (-.75, .26, .06), (-.3, .29, 0), (.3, .30, 0), (.62, .24, .12), (.86, .15, .52), (1.02, .13, .82), (1.32, .11, .70), (1.5, .04, .62))], t, .2)
        g.box(c + M @ np.array([0, .33, .02]), (.46, .10, .5), "steel", REDP, M, 0)
        for x, l in ((-.16, .5), (.16, .62), (-.16, -.6), (.16, -.72)):
            g.tube([c + M @ np.array([x, -.15, l]), c + M @ np.array([x, -.62, l + .14]), c + M @ np.array([x, -1.05, l - .06])], [.08, .06, .05], 4, "steel", t, cap=False)
    w.lathe([(r * .98, 0), (r * .98, 5.2), (0, 8.4)], p, 10, "stone")
    mound(z - r * .8, u, r * 1.1, 4.4, 1.7, seed=9, solid_=True)
    lamp(z, u, 4.2, 14, 16, 2)
    busy.append((p[0], z, r + 2))


carousel = tally("carousel", carousel)


def arch_bridge(z, u0, u1, high, wide=5.0, tint=(.66, .60, .52), seed=0):
    """A stone bridge across the way: a round arch, cut voussoirs, a parapet under snow."""
    g, w = props[chunk(z)], walls[chunk(z)]
    x0, x1 = float(vc.centre(z)) + u0, float(vc.centre(z)) + u1
    y = max(gy((x0 + x1) / 2, z - wide / 2), gy((x0 + x1) / 2, z + wide / 2)) + high
    foot = min(gy(x0, z + wide / 2), gy(x1, z + wide / 2)) + .4
    m, R_, n = (x0 + x1) / 2, (x1 - x0) / 2, 14
    th = np.linspace(math.pi, 0, n + 1)
    S = [(m + R_ * math.cos(t), foot + (y - foot) * math.sin(t) ** .85) for t in th]
    top = lambda x: y + 1.3 - .9 * ((x - m) / (R_ + 5)) ** 2
    pts = [(x0 - 5.5, foot - 2)] + [(x0, foot - 2)] + S + [(x1, foot - 2), (x1 + 5.5, foot - 2)]
    for zz_, sg in ((z - wide / 2, -1), (z + wide / 2, 1)):
        for a, b in zip(pts[:-1], pts[1:]):
            if abs(a[0] - b[0]) < .01:
                continue
            f = [[a[0], a[1], zz_], [b[0], b[1], zz_], [b[0], top(b[0]), zz_], [a[0], top(a[0]), zz_]]
            plain(g, f, (0, 0, sg), "stone", tint, (1, 0, 0), True), turn_to(w, f, (0, 0, sg), "stone")
        for k in range(n):  # ring of cut stones
            a, b = np.array(S[k]), np.array(S[k + 1])
            c = np.array([m, foot])
            o = lambda p: p + unit(p - c) * .75
            q = [[*a, zz_ + sg * .14], [*b, zz_ + sg * .14], [*o(b), zz_ + sg * .14], [*o(a), zz_ + sg * .14]]
            plain(g, q, (0, 0, sg), "roof", tuple(np.array(tint) * (1.18 if k % 2 else 1.06)))
        xs = np.linspace(x0 - 5.5, x1 + 5.5, 9)
        for a, b in zip(xs[:-1], xs[1:]):
            g.beam([a, top(a) + .42, zz_], [b, top(b) + .42, zz_], .42, .95, "stone", tint, bevel=.04)
            f = [[a, top(a) + .93, zz_ - .3], [b, top(b) + .93, zz_ - .3], [b, top(b) + .93, zz_ + .3], [a, top(a) + .93, zz_ + .3]]
            snowy(g, f, (0, 1, 0), g.chart(), [(p[0], p[2]) for p in f], mass=True)
    for k in range(n):
        a, b = S[k], S[k + 1]
        f = [[a[0], a[1], z - wide / 2], [b[0], b[1], z - wide / 2], [b[0], b[1], z + wide / 2], [a[0], a[1], z + wide / 2]]
        plain(g, f, (m - (a[0] + b[0]) / 2, foot - (a[1] + b[1]) / 2, 0), "stone", tuple(np.array(tint) * .8), (0, 0, 1)), turn_to(w, f, (m - (a[0] + b[0]) / 2, foot - (a[1] + b[1]) / 2, 0), "stone")
        if 2 < k < n - 2 and k % 2:
            ln = gr_.uniform(.4, 1.3)
            g.lathe([(0, -ln), (.05 + ln * .03, -ln * .4), (.09 + ln * .06, .3)], [a[0], a[1] - .1, z - wide / 2 + .3], 5, "snow", ICICLE)
    xs = np.linspace(x0 - 5.5, x1 + 5.5, 7)
    for a, b in zip(xs[:-1], xs[1:]):
        f = [[a, top(a) + .1, z - wide / 2], [b, top(b) + .1, z - wide / 2], [b, top(b) + .1, z + wide / 2], [a, top(a) + .1, z + wide / 2]]
        snowy(g, f, (0, 1, 0), g.chart(), [(p[0], p[2]) for p in f], mass=True), turn_to(w, f, (0, 1, 0), "stone")
    for x in (x0 - 2.7, x1 + 2.7):
        busy.append((x, z, 4.5))


arch_bridge = tally("arch_bridge", arch_bridge)


def park_lamp(z, u):
    p, g = AT(z, u, -.3), props[chunk(z)]
    g.lathe([(.22, 0), (.22, .4), (.09, .7), (.07, 3.0), (.14, 3.1), (.10, 3.2)], p, 7, "steel", (.12, .20, .18))
    g.lathe([(.12, 3.2), (.26, 3.75)], p, 6, "steel", (1.0, .86, .58)), g.lathe([(.32, 3.75), (.20, 4.0), (0, 4.15)], p, 6, "steel", (.12, .20, .18))
    for a in range(3):
        t = a * 2.09
        n = np.array([math.cos(t), 0, math.sin(t)])
        s = np.array([-n[2], 0, n[0]])
        c = p + [0, 3.47, 0] + n * .21
        shine(g, [c - s * .10 - [0, .2, 0], c + s * .10 - [0, .2, 0], c + s * .13 + [0, .2, 0], c - s * .13 + [0, .2, 0]], n)
    cap(g, p + [0, 3.98, 0], (.55, .25, .55), None, (3, 3), .04, seed=int(z))
    busy.append((p[0], z, 1.2))


def bench(z, u, yaw):
    p, g, M = AT(z, u, .05), props[chunk(z)], rot_y(yaw)
    for k in range(3):
        g.beam(p + M @ np.array([-1, .42, -.18 + k * .17]), p + M @ np.array([1, .42, -.18 + k * .17]), .13, .05, "beam", (.60, .42, .28), bevel=0)
        g.beam(p + M @ np.array([-1, .62 + k * .16, .26]), p + M @ np.array([1, .62 + k * .16, .26]), .05, .12, "beam", (.60, .42, .28), bevel=0)
    for s in (-.85, .85):
        g.beam(p + M @ np.array([s, -.4, .24]), p + M @ np.array([s, 1.05, .28]), .07, .10, "steel", DARK, bevel=0), g.beam(p + M @ np.array([s, .38, -.24]), p + M @ np.array([s, .38, .26]), .07, .07, "steel", DARK, bevel=0)
    cap(g, p + [0, .44, 0], (1.8, .26, .5), M, (4, 3), .04, seed=int(z))


def statue(z, u):
    """A rider in bronze on a stone foot, snow on his shoulders: it says from far off that this is the park."""
    p, g, w = AT(z, u, -.6), props[chunk(z)], walls[chunk(z)]
    B0 = (.24, .42, .34)
    for (a, y0, y1) in ((3.4, 0, .9), (2.7, .9, 1.3), (2.2, 1.3, 5.2), (2.7, 5.2, 5.7)):
        g.box(p + [0, (y0 + y1) / 2, 0], (a, y1 - y0, a * 1.35), "stone", (.76, .72, .66), None, .08)
    V_ = lambda x, y, l: p + [x, y + 5.7, l]
    skin(g, V_, [[(r * math.cos(q), y + r * k * math.sin(q), l) for q in np.linspace(0, 2 * math.pi, 11)] for l, r, y, k in ((-2.0, .08, 2.5, 1), (-1.8, .56, 2.35, 1.1), (-.8, .66, 2.2, 1.1), (.4, .62, 2.25, 1.15), (1.1, .52, 2.6, 1.2), (1.6, .34, 3.5, 1.2), (1.9, .27, 4.1, 1.1), (2.5, .22, 3.95, 1.0), (2.9, .10, 3.75, 1))], B0, 2.2, True)
    for x, l, k in ((-.34, 1.0, .9), (.34, 1.2, 1.6), (-.34, -1.4, .2), (.34, -1.6, -.3)):
        g.tube([V_(x, 2.0, l), V_(x, 1.1, l + k * .5), V_(x, .05 if k < 1.5 else .9, l + k * .2)], [.26, .17, .13], 6, "steel", B0)
    g.tube([V_(0, 2.6, -2.0), V_(0, 2.3, -2.5), V_(0, 1.2, -2.7)], [.16, .22, .06], 6, "steel", B0)
    g.tube([V_(0, 2.9, -.2), V_(0, 3.7, -.15), V_(0, 4.5, -.05)], [.42, .44, .36], 8, "steel", B0), g.lathe([(0, 0), (.24, .12), (.27, .34), (.16, .55), (0, .6)], V_(0, 4.75, 0), 8, "steel", B0)
    g.lathe([(.5, 0), (.36, .08), (.24, .1), (.22, .32), (0, .36)], V_(0, 5.16, 0), 9, "steel", B0)
    g.tube([V_(.4, 4.35, 0), V_(.95, 4.7, .6), V_(1.2, 5.6, 1.1)], [.15, .12, .10], 6, "steel", B0), g.tube([V_(-.4, 4.35, 0), V_(-.65, 3.7, .4), V_(-.2, 3.5, .9)], [.15, .12, .10], 6, "steel", B0)
    for x in (-.62, .62):
        g.tube([V_(x * .5, 2.9, -.1), V_(x, 2.5, .35), V_(x, 1.6, .15)], [.22, .18, .12], 6, "steel", B0)
    cap(g, V_(0, 2.84, -1.2), (.9, .2, 1.2), None, (3, 3), .04, 1), cap(g, p + [0, 5.68, 0], (2.6, .3, 3.5), None, (4, 5), .1, 2)
    w.box(p + [0, 4, 0], (2.8, 8, 3.8), "stone", (1, 1, 1), None, 0)
    mound(z - 3.4, u, 3.4, 4.2, 1.6, seed=4, solid_=True)
    busy.append((p[0], z, 5))


statue = tally("statue", statue)
carousel(1944, -43)
statue(1772, 31)
arch_bridge(1996, 8.0, 29.5, 8.2, 5.0)
for k, z in enumerate(np.arange(1735, 2090, 16.0)):
    for sg in (-1, 1):
        u = sg * (float(vc.floor_w(z)) * .72 + 4 * math.sin(k * 1.7 + sg))
        if clear(z, u, 1, 4) and all((float(vc.centre(z)) + u - bx) ** 2 + (z - bz) ** 2 > (br + 2) ** 2 for bx, bz, br in busy):
            park_lamp(z, u)
            if k % 2:
                bench(z + 3, u + sg * 1.2, -90 * sg)


# ---- the galleria ------------------------------------------------------------------------------
AWN = ((.66, .14, .10), (.12, .34, .30), (.80, .52, .12), (.16, .24, .44))


def galleria(c, tint=(.80, .70, .56)):
    """A shopping arcade that goes down the hill with the street: shops on both sides, galleries over them, an iron vault that has lost much of its glass."""
    z0, z1, W = c["z0"], c["z1"], c["w"] + .5
    n = int(round((z1 - z0) / 8.6))
    zz = np.linspace(z0, z1, n + 1)
    X = lambda z: float(vc.centre(z)) + float(c["u"](np.clip(z, z0, z1)))
    flo = np.array([gy(X(z), z) for z in zz])
    flo = np.convolve(np.pad(flo, 2, "edge"), np.ones(5) / 5, "valid")
    Y = lambda z: float(np.interp(z, zz, flo))
    H1, H2, RISE = 4.9, 9.0, 5.4
    th = np.linspace(0, math.pi, 11)
    V_ = lambda z, k, o=0.0: np.array([X(z) - (W + o) * math.cos(th[k]), Y(z) + H2 + (RISE + o) * math.sin(th[k]), z])
    names = ("bakery", "records", "noodle", "cinema")
    for i in range(n):
        a, b = float(zz[i]), float(zz[i + 1])
        m, y = (a + b) / 2, Y((a + b) / 2)
        g, w = props[chunk(m)], walls[chunk(m)]
        yaw = (X(b) - X(a)) / (b - a)
        for sg in (-1, 1):
            p = lambda z, o, h: np.array([X(z) + sg * (W + o), h, z])  # o: metres out of the arcade
            low = min(gy(p(a, 0, 0)[0], a), gy(p(b, 0, 0)[0], b)) - 1.0
            out, inn = np.array([sg, 0, -sg * yaw]), np.array([-sg, 0, sg * yaw])
            f = [p(a, 0, low), p(b, 0, low), p(b, 0, y + H1), p(a, 0, y + H1)]
            plain(g, f, inn, "stone", tuple(np.array(tint) * .75), (0, 0, 1), True)
            f = [p(a, 0, low), p(b, 0, low), p(b, 0, y + H2 + 2.4), p(a, 0, y + H2 + 2.4)]
            turn_to(w, f, inn, "stone")
            # the shop: a lit window in a dark frame, a sign over it, an awning that has let its snow go
            k = i * 2 + (sg > 0)
            fy = lambda z: gy(p(z, 0, 0)[0], z)
            s0 = max(fy(a), fy(b)) + .25
            s1 = max(s0 + 1.1, y + 3.1)
            lit = k % 3 != 1
            q = [p(a + 1.1, -.12, s0), p(b - 1.1, -.12, s0), p(b - 1.1, -.12, s1), p(a + 1.1, -.12, s1)]
            shine(g, q, inn, (1.0, .80, .50)) if lit else plain(g, q, inn, "steel", (.10, .14, .18))
            for t in np.linspace(a + 1.1, b - 1.1, 4):
                g.beam(p(t, -.18, s0 - .2), p(t, -.18, s1 + .1), .12, .16, "beam", (.34, .22, .15), (0, 0, 1), 0)
            for h in (s0, s1):
                g.beam(p(a + 1.0, -.2, h), p(b - 1.0, -.2, h), .22, .2, "beam", (.34, .22, .15), bevel=0)
            if lit:  # goods in the window: dark shapes before the light
                for t in np.linspace(a + 1.9, b - 1.9, 4):
                    hh = gr_.uniform(.5, 1.4)
                    g.box(p(t, -.16, s0 + hh / 2), (.05, hh, gr_.uniform(.4, .9)), "steel", PAINT[gr_.integers(0, 8)], None, 0)
            q = [p(a + 1.3, -.3, s1 + .25), p(b - 1.3, -.3, s1 + .25), p(b - 1.3, -.3, s1 + 1.15), p(a + 1.3, -.3, s1 + 1.15)]
            board(g, q if sg < 0 else [q[1], q[0], q[3], q[2]], inn, names[k % 4], .55)
            aw = AWN[k % 4]
            for j in range(4):
                za, zb = a + .9 + (b - a - 1.8) * j / 4, a + .9 + (b - a - 1.8) * (j + 1) / 4
                t = aw if j % 2 else (.90, .88, .82)
                f = [p(za, -.2, s1 + .15), p(zb, -.2, s1 + .15), p(zb, -1.7, s1 - .55), p(za, -1.7, s1 - .55)]
                plain(g, f, (0, 1, 0), "steel", t), plain(g, f, (0, -1, 0), "steel", tuple(np.array(t) * .8))
                plain(g, [f[3], f[2], f[2] - [0, .28, 0], f[3] - [0, .28, 0]], inn, "steel", t)
            # gallery: slab, brackets, iron railing, doors behind it
            f = [p(a, -2.0, y + H1), p(b, -2.0, y + H1), p(b, 0, y + H1), p(a, 0, y + H1)]
            plain(g, f, (0, 1, 0), "snow", SNOW1, None, True), plain(g, [v - [0, .35, 0] for v in f], (0, -1, 0), "roof", CON)
            plain(g, [f[0], f[1], f[1] - [0, .35, 0], f[0] - [0, .35, 0]], inn, "roof", CON, None, True)
            for h in (.55, 1.05):
                g.beam(p(a, -1.95, y + H1 + h), p(b, -1.95, y + H1 + h), .06, .07, "steel", TEAL, bevel=0)
            for t in np.linspace(a + .3, b - .3, 6):
                g.beam(p(t, -1.95, y + H1), p(t, -1.95, y + H1 + 1.05), .05, .05, "steel", TEAL, (0, 0, 1), 0)
            f = [p(a, 0, y + H1), p(b, 0, y + H1), p(b, 0, y + H2), p(a, 0, y + H2)]
            front(g, f, inn, UPV, p(a, 0, y + H2), LOFT, tint, .1, (k * 30, 0), 1.0, .6)
            # piers, cornice, and the back towards the open lanes
            c_ = p(a, -.25, 0)
            g.box([c_[0], (low + y + H2 + 1.6) / 2 + 1.0, a], (1.0, y + H2 + 1.6 - low, 1.1), "stone", tint, None, .08)
            g.box(p(a, -.3, y + H2 + 1.9), (1.4, .6, 1.5), "roof", CON, None, .06)
            g.beam(p(a, -.2, y + H2 + .1), p(b, -.2, y + H2 + .1), .7, .6, "roof", CON, bevel=0)
            lo2 = min(gy(p(a, 1.2, 0)[0], a), gy(p(b, 1.2, 0)[0], b)) - 1.0
            f = [p(a, 1.2, lo2), p(b, 1.2, lo2), p(b, 1.2, y + H2 + 2.4), p(a, 1.2, y + H2 + 2.4)]
            front(g, f, out, UPV, p(a, 1.2, y + H2 + 2.4), STONE, tint, .12, (k * 24, 0), 1.0, .6), turn_to(w, f, out, "stone")
            # relief on the outer wall: a pier at each bay, a string course and a cornice under the snow
            g.beam(p(a + .55, 1.42, lo2), p(a + .55, 1.42, y + H2 + 2.0), 1.0, .5, "stone", tuple(np.array(tint) * 1.08), (0, 0, 1), 0)
            g.beam(p(a + 1.1, 1.34, y + H1), p(b, 1.34, y + H1), .28, .34, "roof", CON, bevel=0)
            g.beam(p(a, 1.45, y + H2 + 2.12), p(b, 1.45, y + H2 + 2.12), .5, .5, "roof", CON, bevel=0)
            f = [p(a, 0, y + H2 + 2.4), p(b, 0, y + H2 + 2.4), p(b, 1.2, y + H2 + 2.4), p(a, 1.2, y + H2 + 2.4)]
            plain(g, f, (0, 1, 0), "snow", SNOW1, None, True), turn_to(w, f, (0, 1, 0), "stone")
            for z_, s_ in ((a, -1), (b, 1)):  # ends of each step
                f = [p(z_, 0, low), p(z_, 1.2, low), p(z_, 1.2, y + H2 + 2.4), p(z_, 0, y + H2 + 2.4)]
                plain(g, f, (0, 0, s_), "stone", tint, (0, 1, 0), True)
            f = [p(a, 0, y + H2 - 4), p(b, 0, y + H2 - 4), p(b, 0, y + H2 + 2.4), p(a, 0, y + H2 + 2.4)]
            plain(g, [v + inn * .02 for v in f][2:] + [v + inn * .02 for v in [p(a, 0, y + H2), p(b, 0, y + H2)]], inn, "stone", tint, (0, 0, 1))
            if i % 2 == 0:
                e_ = p(m, -1.9, y + H1 - .6)
                g.lathe([(.05, .3), (.18, .1), (.20, -.25), (.0, -.35)], e_, 6, "steel", (1.0, .86, .58))
                for nn in ((-sg, 0, 0), (0, 0, -1), (0, 0, 1)):
                    nn = np.array(nn, float)
                    s = np.cross(nn, UPV)
                    shine(g, [e_ + nn * .19 - s * .11 - [0, .22, 0], e_ + nn * .19 + s * .11 - [0, .22, 0], e_ + nn * .19 + s * .11 + [0, .06, 0], e_ + nn * .19 - s * .11 + [0, .06, 0]], nn)
        # the vault: a strong rib at each step, thin ones between, glass, snow on the glass, sky
        for z_, r_ in ((a, .42), (m, .18)):
            for k in range(10):
                g.beam(V_(z_, k), V_(z_, k + 1), r_ * .7, r_, "steel", TEAL, (0, 0, 1), 0)
        for k in (2, 4, 5, 6, 8):
            g.beam(V_(a, k), V_(b, k), .12, .16, "steel", TEAL, bevel=0)
        for h, (za, zb) in enumerate(((a, m), (m, b))):
            for k in range(10):
                r = gr_.random()
                if r < .42:
                    continue
                q = [V_(za, k, .1), V_(zb, k, .1), V_(zb, k + 1, .1), V_(za, k + 1, .1)]
                o = np.mean(q, 0) - np.array([X(m), Y(m) + H2 - 4, m])
                if r < .66:
                    snowy(g, q, o, sheets_.setdefault(("vault", chunk(m)), g.chart()), [(p_[0], p_[2]) for p_ in q], mass=True)
                    plain(g, [v - unit(o) * .05 for v in q], -o, "steel", (.62, .74, .82))
                else:
                    plain(g, q, o, "steel", (.66, .80, .88), None, True), plain(g, [v - unit(o) * .05 for v in q], -o, "steel", (.74, .88, .95))
        if i % 2:  # a lamp of five globes on a long chain, high over the way
            c_ = V_(m, 5) - [0, 4.3, 0]
            g.tube([c_ + [0, .4, 0], c_ + [0, 4.2, 0]], .035, 3, "steel", DARK, cap=False)
            for q in range(6):
                t = q * math.pi / 3
                e_ = c_ + [math.cos(t) * 1.3, 0, math.sin(t) * 1.3]
                g.beam(c_ + [0, .35, 0], e_, .06, .08, "steel", (.80, .62, .28), bevel=0)
                g.lathe([(0, -.3), (.24, -.18), (.28, .04), (.14, .28)], e_, 6, "steel", (1.0, .90, .70))
                shine(g, [e_ + [-.16, -.31, -.16], e_ + [.16, -.31, -.16], e_ + [.16, -.31, .16], e_ + [-.16, -.31, .16]], (0, -1, 0))
            LAMPS.append([*(c_ - [0, .8, 0]).round(2).tolist(), 24, 24.5, 2])
    for z_, s in ((z0, -1), (z1, 1)):  # both gates: a tall arch between two small towers with copper hoods
        g = props[chunk(z_)]
        for k in range(10):
            g.beam(V_(z_ + s * .8, k, .5), V_(z_ + s * .8, k + 1, .5), 1.5, 1.6, "stone", tint, (0, 0, 1), .05)
        c_ = V_(z_ + s * 1.4, 5, 2.2)
        for q in (-1, 1):
            f = [c_ + [x * -q, y, q * .2] for x, y in ((-6, -1.0), (6, -1.0), (6, 1.0), (-6, 1.0))]
            board(g, f, (0, 0, q), "cinema", .8)
        g.beam(c_ + [-6.2, 1.15, 0], c_ + [6.2, 1.15, 0], .5, .3, "steel", DARK, bevel=0), g.beam(c_ + [-6.2, -1.15, 0], c_ + [6.2, -1.15, 0], .5, .3, "steel", DARK, bevel=0)
        cap(g, c_ + [0, 1.28, 0], (12.0, .5, .8), None, (8, 2), .08, seed=3)
        for sg in (-1, 1):
            x = X(z_) + sg * (W + 1.4)
            y = Y(z_)
            t = House(z_, 0, 0, (0, 0), 6, True, gy(x, z_), x)
            pl = rect(3.7, 3.7, .5)
            t.walls_(pl, None, y - t.y + 17.5, STONE, tint)
            cornice(t, pl, y - t.y + 17.5, .6)
            for f_, h0, f2, h1 in ((.94, 18.3, .80, 20.0), (.80, 20.0, .42, 21.6), (.42, 21.6, .04, 23.4)):
                A_, B_ = rect(3.7 * f_, 3.7 * f_, .5 * f_), rect(3.7 * f2, 3.7 * f2, .5 * f2)
                for j in range(8):
                    j2 = (j + 1) % 8
                    md = (np.array(A_[j]) + A_[j2]) / 2
                    plain(t.g, [t.P(A_[j][0], y - t.y + h0, A_[j][1]), t.P(A_[j2][0], y - t.y + h0, A_[j2][1]), t.P(B_[j2][0], y - t.y + h1, B_[j2][1]), t.P(B_[j][0], y - t.y + h1, B_[j][1])], (md[0], 1.2, md[1]), "steel", (.24, .50, .42), None, True)
            t.body(pl)
            busy.append((x, z_, 4))
    for i in range(1, n, 2):  # snow that fell in through the holes lies along the walls
        z_ = float(zz[i])
        sg = 1 if i % 4 == 1 else -1
        mound(z_, float(c["u"](z_)) + sg * (W - 2.4), 2.8, 5.5, 1.3, seed=i, solid_=True)
    CAVES.append((z0, z1, c["u"], W + 1.6))


galleria = tally("galleria", galleria)
galleria(next(c for c in SR.CEILINGS if c.get("kind") == "gallery"))
ridden(deck["gallery"], STONE, (.76, .66, .54), seed=101, n=9, things=((1, "tank", -1, 0), (3, "dish", -1, 0), (5, "tank", -1, .1), (7, "mast", -1, 0), (8, "sign", "cinema")))


# ---- the car park ----------------------------------------------------------------------------------
def parking(d, seed=0):
    """One floor of a car park that folded down the hill: a thick slab with its beams, the floor under it, posts, cars nobody came back for."""
    e, zz, free_ = deckway(d, .95, CON, "roof", 6.0, True)
    for k, (a, b) in enumerate(zip(zz[:-1], zz[1:])):
        g, w = props[chunk(a)], walls[chunk(a)]
        for sg in (-1, 1):
            for dy in (3.3, 6.6):  # the floors below
                if free_(a) > dy - 2.6:
                    f = [e(a, sg * 1.02, -dy), e(b, sg * 1.02, -dy), e(b, sg * 1.02, -dy - .6), e(a, sg * 1.02, -dy - .6)]
                    plain(g, f, (sg, 0, 0), "roof", DIRTY, f[1] - f[0], True)
            f = [e(a, sg * .99, -.9), e(b, sg * .99, -.9), e(b, sg * .99, -min(9, free_(b) + 1.5)), e(a, sg * .99, -min(9, free_(a) + 1.5))]
            plain(g, f, (sg, 0, 0), "roof", (.12, .12, .14)), turn_to(w, f, (sg, 0, 0), "stone")
            t = e(a, sg * 1.0, -.9)
            fy = gy(t[0], a) - 1
            if t[1] - fy > 1.2:
                g.box([t[0], (t[1] + fy) / 2, a], (.8, t[1] - fy, .8), "roof", CON, None, .05)
            if k % 2 == 0 and free_(a) > .4:  # yellow stripe on the wall
                g.beam(e(a, sg * 1.035, .45), e(b, sg * 1.035, .45), .04, .28, "steel", (1.0, .62, .05), bevel=0)
    f = [e(d["z1"], -1, -.3), e(d["z1"], 1, -.3), e(d["z1"], 1, -min(9, free_(d["z1"]) + 2)), e(d["z1"], -1, -min(9, free_(d["z1"]) + 2))]
    plain(props[chunk(d["z1"])], f, (0, 0, 1), "roof", (.12, .12, .14)), turn_to(walls[chunk(d["z1"])], f, (0, 0, 1), "stone")
    torn(d, e, CON, seed)
    for k, (t, sg) in enumerate(((.45, -1), (.62, 1), (.86, -1))):
        z = d["z0"] + (d["z1"] - d["z0"]) * t
        car(z, float(d["u"](z)) + sg * (d["w"] - 1.5), 6 * sg, PAINT[(k + seed) % 8], .28, (-14, 0), False, up=float(d["y"](z)) + .1)


parking = tally("parking", parking)
parking(deck["park_a"], 1), parking(deck["park_b"], 4)
office(2558, 2612, 26, half=10.4, high=7.2, storeys=3, garage=True)
office(2616, 2670, 25.5, half=10.4, high=7.2, storeys=2, garage=True)


# ---- the fallen bridge ---------------------------------------------------------------------------------
def hung_bridge(d, z_a=3012.0, z_b=3262.0, tall=74.0, tint=(.58, .15, .07)):
    """A great suspension bridge the avalanche took off its second anchor: both towers stand, the roadway hangs down into the harbour's valley."""
    e, zz, free_ = deckway(d, 2.6, tint, "steel", 7.0, False, tint)
    B1 = 1.03 + 2.4 / d["w"]
    for i, (a, b) in enumerate(zip(zz[:-1], zz[1:])):  # stiffening truss on both sides, floor beams
        g = props[chunk(a)]
        for sg in (-1, 1):
            m = (a + b) / 2
            for p, q in ((e(a, sg * 1.05, -.4), e(m, sg * 1.05, -2.6)), (e(m, sg * 1.05, -2.6), e(b, sg * 1.05, -.4))):
                g.beam(p, q, .22, .3, "steel", tuple(np.array(tint) * 1.15), bevel=0)
            g.beam(e(a, sg * 1.05, -2.6), e(b, sg * 1.05, -2.6), .4, .4, "steel", tint, bevel=0)
        g.beam(e(a, -1.0, -2.2), e(a, 1.0, -2.2), .4, .9, "steel", tuple(np.array(tint) * .8), bevel=0)
    # towers: two stepped legs, portals, crosses
    tops = {}
    for z in (z_a, z_b):
        g, w = props[chunk(z)], walls[chunk(z)]
        n_t = len(g.f)
        yd = float(d["y"](z))
        for sg in (-1, 1):
            f = e(z, sg * B1) * [1, 0, 1]
            fy = gy(f[0], z) - 3
            for w0, y0, y1 in ((4.0, fy, yd - 1), (3.3, yd - 1, yd + 24), (2.7, yd + 24, yd + 50), (2.2, yd + 50, yd + tall)):
                g.box(f + [0, (y0 + y1) / 2, 0], (w0 * .72, y1 - y0, w0), "steel", tint, None, .12)
                g.box(f + [0, y1, 0], (w0 * .72 + .5, .7, w0 + .5), "steel", tuple(np.array(tint) * 1.15), None, .05)
                for s in (-1, 1):
                    g.box(f + [0, (y0 + y1) / 2, s * w0 * .5], (w0 * .26, y1 - y0 - 1.4, .25), "steel", tuple(np.array(tint) * .75), None, 0)
            w.box(f + [0, (fy + yd + 20) / 2, 0], (3.2, yd + 20 - fy, 4.2), "stone", (1, 1, 1), None, 0)
            tops[z, sg] = f + [0, yd + tall + .6, 0]
            g.lathe([(1.4, 0), (1.1, 1.2), (.4, 1.8), (.1, 5), (0, 5.1)], tops[z, sg], 8, "steel", tint)
            shine(g, [tops[z, sg] + v for v in ([-.35, 1.0, -1.3], [.35, 1.0, -1.3], [.35, 1.7, -1.2], [-.35, 1.7, -1.2])], (0, 0, -1), REDL)
            cap(g, f + [0, yd + 50.3, 0], (2.2, .7, 3.0), None, (3, 3), .1, seed=int(z))
            busy.append((f[0], z, 5))
            mound(z - 5, float(d["u"](z)) + sg * (B1 * d["w"]), 4.4, 6, 2.6, seed=int(z) + sg, solid_=True)
        L, R_ = e(z, -B1) * [1, 0, 1], e(z, B1) * [1, 0, 1]
        for y in (yd + 13, yd + 24, yd + 50, yd + tall - 2):
            g.beam(L + [0, y, 0], R_ + [0, y, 0], 1.8, 2.6 if y < yd + 60 else 3.4, "steel", tint, (0, 1, 0), .08)
            cap(g, (L + R_) / 2 + [0, y + (1.3 if y < yd + 60 else 1.7), 0], (2 * B1 * d["w"] - 3, .7, 1.6), None, (8, 3), .06, seed=int(y))
        for y0, y1 in ((yd + 26, yd + 48), (yd + 52, yd + tall - 4)):
            g.beam(L + [0, y0, 0], R_ + [0, y1, 0], .7, .9, "steel", tint, (0, 0, 1), 0), g.beam(L + [0, y1, 0], R_ + [0, y0, 0], .7, .9, "steel", tint, (0, 0, 1), 0)
        afar(g, n_t)  # the city's landmark: it stands at any distance
    # the cables with their hangers; behind the second tower the left one has snapped
    def cable(p, q, sag, sg, hang=True, r=.42):
        n = max(8, int(abs(q[2] - p[2]) / 9))
        t = np.linspace(0, 1, n + 1)
        P_ = p + (q - p) * t[:, None] - UPV * (4 * sag * t * (1 - t))[:, None]
        for i in range(n):
            g = props[chunk((P_[i][2] + P_[i + 1][2]) / 2)]
            g.tube([P_[i], P_[i + 1]], r, 7, "steel", tint, cap=False)
            for f in range(len(g.f) - 7, len(g.f)):
                MASS.setdefault(id(g), set()).add(f)
            if hang and i and d["z0"] + 12 < P_[i][2] < d["z1"] - 4:
                z = P_[i][2]
                foot = e(z, sg * 1.05, .4)
                if P_[i][1] - foot[1] > 2 and gr_.random() > .10:
                    g.tube([P_[i], foot], .055, 3, "steel", IRON, cap=False)
    for sg in (-1, 1):
        A = e(z_a, sg * B1) * [1, 0, 1] - [0, 0, 118]
        A = A + [0, gy(A[0], A[2]) - .6, 0]
        cable(A, tops[z_a, sg], 6, sg)
        cable(tops[z_a, sg], tops[z_b, sg], 66, sg)
        g = props[chunk(A[2])]
        g.box(A + [0, .8, 0], (4.6, 4.0, 7), "roof", CON, frame((0, .5, 1)), .15), walls[chunk(A[2])].box(A + [0, .8, 0], (4.6, 4.0, 7), "stone", (1, 1, 1), frame((0, .5, 1)), 0)
        cap(g, A + [0, 2.6, .8], (4.4, .8, 6), frame((0, .5, 1)), (4, 5), .1, seed=2), busy.append((A[0], A[2], 6))
        if sg > 0:
            B_ = e(z_b, sg * B1) * [1, 0, 1] + [2.5, 0, 112]
            cable(tops[z_b, sg], B_ + [0, gy(B_[0], B_[2]) - .5, 0], 8, sg)
        else:  # it lies where it fell
            t = tops[z_b, sg]
            pts = [t, t + [-2, -20, 5], t + [-5, -52, 9]]
            for z in (z_b + 16, z_b + 34, z_b + 58, z_b + 84):
                x = float(vc.centre(z)) + float(d["u"](z)) - d["w"] - 5.5 + 1.6 * math.sin(z)
                pts.append(np.array([x, gy(x, z) + .35, z]))
            for a, b in zip(pts[:-1], pts[1:]):
                props[chunk((a[2] + b[2]) / 2)].tube([a, b], .42, 7, "steel", tint, cap=False)
    for k, z in enumerate(np.arange(d["z0"] + 24, d["z1"] - 10, 34.0)):
        s = -1 if k % 2 else 1
        lamp_post(z, 0, -s, 7.0, (-s * 3, 0), base=e(z, s * 1.02, .6))
    for t, sg, c_ in ((.36, 1, 2), (.55, -1, 0), (.80, 1, 5)):
        z = d["z0"] + (d["z1"] - d["z0"]) * t
        car(z, float(d["u"](z)) + sg * (d["w"] - 1.9), 170 if sg < 0 else 8, PAINT[c_], .30, (0, 0), t == .55, up=float(d["y"](z)) + .1)
    torn(d, e, tint, 9)


hung_bridge = tally("bridge", hung_bridge)
hung_bridge(deck["bridge"])


# ---- the harbour ------------------------------------------------------------------------------------------
CRATE = ((.62, .16, .08), (.10, .28, .46), (.86, .46, .06), (.14, .36, .24), (.70, .70, .68), (.40, .14, .20))


def container(g, c, R, tint, long=12.2, ends=True, sides=(1, 1), w=None):
    """A freight container: ribbed steel, corner posts, doors with their bars. c: the middle of its floor."""
    P_ = lambda x, y, l: c + R @ np.array([x, y, l], float)
    W, H, L = 1.22, 2.59, long / 2
    for sg in (-1, 1):
        if sides[(sg + 1) // 2]:
            plain(g, [P_(sg * W, 0, -L), P_(sg * W, 0, L), P_(sg * W, H, L), P_(sg * W, H, -L)], R[:, 0] * sg, "siding", tint, R[:, 1], True)
            for y in (.06, H - .06):
                g.beam(P_(sg * W, y, -L), P_(sg * W, y, L), .09, .13, "steel", tuple(np.array(tint) * .8), R[:, 1], 0)
        if ends:
            plain(g, [P_(-W, 0, sg * L), P_(W, 0, sg * L), P_(W, H, sg * L), P_(-W, H, sg * L)], R[:, 2] * sg, "siding", tuple(np.array(tint) * .92), R[:, 1], True)
            for x in (.055 - W, W - .055):  # two containers side by side: their posts must not lie in one place
                g.beam(P_(x, 0, sg * L), P_(x, H, sg * L), .16, .16, "steel", tuple(np.array(tint) * .75), R[:, 2], 0)
            if sg < 0:
                for x in (-.75, -.3, .3, .75):
                    g.beam(P_(x, .1, -L - .05), P_(x, H - .1, -L - .05), .05, .05, "steel", STEEL, R[:, 2], 0)
                g.beam(P_(0, .1, -L - .02), P_(0, H - .1, -L - .02), .05, .04, "steel", DARK, R[:, 2], 0)
    plain(g, [P_(-W, H, -L), P_(W, H, -L), P_(W, H, L), P_(-W, H, L)], R[:, 1], "siding", tint, R[:, 0])
    if w is not None:
        w.box(P_(0, H / 2, 0), (2 * W, H, 2 * L), "stone", (1, 1, 1), R, 0)


container = tally("container", container)


def boxes(d, seed=0):
    """Rows of containers stepping down the quay; the snow has made one ramp of their lids."""
    r = np.random.default_rng(seed)
    n = max(2, int(round((d["z1"] - d["z0"] - 5) / 12.4)))
    zz = np.linspace(d["z0"] + 4.5, d["z1"] - .4, n + 1)
    m = int(np.ceil((2 * d["w"] + 2.0) / 2.5))
    tops = []
    for a, b in zip(zz[:-1], zz[1:]):
        zm, x = (a + b) / 2, (float(vc.centre(a)) + float(d["u"](a)) + float(vc.centre(b)) + float(d["u"](b))) / 2
        top = min(float(d["y"](z)) for z in np.linspace(max(a - 1, d["z0"]), min(b + 1, d["z1"]), 9)) - .5
        R = rot_y(math.degrees(math.atan2(float(vc.centre(b) - vc.centre(a)), b - a)))
        for i in range(m):
            for k in range(3):
                c = np.array([x, top - 2.6 * (k + 1), zm]) + R @ np.array([(i - (m - 1) / 2) * 2.5, 0, 0])
                if c[1] + 2.4 < min(gy(c[0], a), gy(c[0], b)):
                    break
                container(props[chunk(zm)], c, R, CRATE[r.integers(0, 6)], b - a - .1, True, (i == 0, i == m - 1))
        h = top + .02
        w = walls[chunk(zm)]
        w.box([x, top - 4, zm], (m * 2.5, 8, b - a), "stone", (1, 1, 1), R, 0)
        tops.append((a, b, top))
        busy.append((x, zm, d["w"] + 4))

    def flank(z, sg):
        for a, b, t in tops:
            if a <= z <= b + .5:
                return t + .06, 2.0
        x = float(vc.centre(z)) + float(d["u"](z)) + sg * (d["w"] + 1.0)
        return gy(x, z) - .1, 3.0
    e = snowdeck(d, flank)
    for q in np.linspace(-.85, .85, 6):
        c = e(d["z1"] + .1, q) + [0, -.36, 0]
        shine(props[chunk(d["z1"])], [c + [-.14, -.07, .02], c + [.14, -.07, .02], c + [.14, .07, .02], c + [-.14, .07, .02]], (0, 0, 1), REDL)


boxes = tally("boxes", boxes)
boxes(deck["boxes_a"], 1), boxes(deck["boxes_b"], 2), boxes(deck["boxes_c"], 3)


def ship(z0=3516.0, z1=3690.0, u=23.2, half=14.0, inner=12.4, high=15.5):
    """The middle and stern of a container ship that broke in two on the quay. The way goes in where its bow is gone and out where its stern was cut open: frames, stringers, rust, daylight through the hatches."""
    zz = np.arange(z0, z1 + .1, 6.0)
    z1 = float(zz[-1])
    X = lambda z: float(vc.centre(z)) + u
    k_ = np.polyfit(zz, [gy(X(z), z) for z in zz], 2)
    Y = lambda z: float(np.polyval(k_, z))
    P_ = lambda z, x, y: np.array([X(z) + x, Y(z) + y, z])
    outer = [(-half * .86, -4), (-half, -1.0), (-half, 3.2), (-half, 9), (-half, high)]
    skin_ = [(-inner * .93, -3), (-inner, -.4), (-inner, 3.6), (-inner, 7.8), (-inner, high - 2.4)]
    for i, (a, b) in enumerate(zip(zz[:-1], zz[1:])):
        g, w, m = props[chunk(a)], walls[chunk(a)], (a + b) / 2
        for sg in (-1, 1):
            for k in range(4):
                f = [P_(a, -sg * outer[k][0], outer[k][1]), P_(b, -sg * outer[k][0], outer[k][1]), P_(b, -sg * outer[k + 1][0], outer[k + 1][1]), P_(a, -sg * outer[k + 1][0], outer[k + 1][1])]
                plain(g, f, (sg, -.1, 0), "siding" if k > 5 else "steel", REDP if k < 2 else HULL, f[1] - f[0], True)
                f = [P_(a, -sg * skin_[k][0], skin_[k][1]), P_(b, -sg * skin_[k][0], skin_[k][1]), P_(b, -sg * skin_[k + 1][0], skin_[k + 1][1]), P_(a, -sg * skin_[k + 1][0], skin_[k + 1][1])]
                plain(g, f, (-sg, .1, 0), "steel", ((.40, .22, .15), (.44, .26, .18), (.36, .30, .28), (.34, .33, .33))[k], f[1] - f[0])
            g.beam(P_(a, sg * (half + .06), 3.25), P_(b, sg * (half + .06), 3.25), .06, .30, "steel", (.88, .88, .86), bevel=0)
            f = [P_(a, sg * inner, -2), P_(b, sg * inner, -2), P_(b, sg * inner, high), P_(a, sg * inner, high)]
            turn_to(w, f, (-sg, 0, 0), "stone")
            f = [P_(a, sg * half, -3), P_(b, sg * half, -3), P_(b, sg * half, high), P_(a, sg * half, high)]
            turn_to(w, f, (sg, 0, 0), "stone")
            for y in (2.2, 5.0, 8.2):  # stringers
                g.beam(P_(a, sg * (inner - .2), y), P_(b, sg * (inner - .2), y), .42, .16, "steel", (.52, .27, .16), bevel=0)
            g.beam(P_(a, sg * (inner - .32), -1), P_(a, sg * (inner - .32), high - 2.4), .5, .28, "steel", (.50, .24, .14), (0, 0, 1), 0)  # frame
            g.beam(P_(a, sg * (inner - .3), high - 5.0), P_(a, sg * (inner - 3.0), high - 2.7), .3, .3, "steel", (.50, .24, .14), (0, 0, 1), 0)  # its knee
            f = [P_(a, sg * half, high), P_(b, sg * half, high), P_(b, sg * (inner - 2.6), high), P_(a, sg * (inner - 2.6), high)]  # side deck
            plain(g, f, (0, 1, 0), "snow", SNOW1, None, True), turn_to(w, f, (0, 1, 0), "stone")
            f = [v - [0, 2.4, 0] for v in f]
            plain(g, f, (0, -1, 0), "steel", (.34, .30, .28)), turn_to(w, f, (0, -1, 0), "stone")
            f = [P_(a, sg * (inner - 2.6), high - 2.4), P_(b, sg * (inner - 2.6), high - 2.4), P_(b, sg * (inner - 2.6), high + 1.1), P_(a, sg * (inner - 2.6), high + 1.1)]
            plain(g, f, (-sg, 0, 0), "steel", (.42, .36, .32), f[1] - f[0]), plain(g, f, (sg, 0, 0), "steel", (.52, .30, .20), f[1] - f[0])
            for y in (.55, 1.1):  # railing
                g.beam(P_(a, sg * (half - .1), high + y), P_(b, sg * (half - .1), high + y), .05, .06, "steel", (.86, .86, .84), bevel=0)
            g.beam(P_(a, sg * (half - .1), high), P_(a, sg * (half - .1), high + 1.1), .06, .06, "steel", (.86, .86, .84), (0, 0, 1), 0)
            if i % 3 == 1:
                c = P_(m, sg * (inner - .34), 6.6)
                shine(g, [c + [0, -.16, -.7], c + [0, -.16, .7], c + [0, .16, .7], c + [0, .16, -.7]], (-sg, 0, 0), (1.0, .80, .52))
        I = inner - 2.57  # the beams end 3 cm behind the coaming, not in one plane with it
        g.beam(P_(a, -I, high - 1.6), P_(a, I, high - 1.6), .55, 1.5, "steel", (.50, .24, .14), (0, 1, 0), 0)  # the beam between two hatches
        g.beam(P_(a, -I, high - .8), P_(a, I, high - .8), 1.0, .14, "steel", (.44, .22, .14), (0, 1, 0), 0)
        if i % 5 not in (1, 2) or i > 23:  # hatch covers; two in five are gone
            I = inner - 2.6
            f = [P_(a, -I, high + 1.1), P_(b, -I, high + 1.1), P_(b, I, high + 1.1), P_(a, I, high + 1.1)]
            plain(g, f, (0, 1, 0), "snow", SNOW1, None, True), plain(g, [v - [0, .4, 0] for v in f], (0, -1, 0), "siding", (.46, .42, .40)), turn_to(w, f, (0, 1, 0), "stone")
        else:
            c = P_(m, 0, high - 1.0)
            LAMPS.append([*c.round(2).tolist(), 16, 22.5, 0])
        if i % 4 == 0:
            LAMPS.append([*P_(m, 0, 6.5).round(2).tolist(), 20, 24.5, 2])
    # cargo still lashed on its lids
    r = np.random.default_rng(12)
    for i in range(0, 19):
        a = z0 + 6 * i
        if i % 5 != 3:
            continue
        zc = a + 6.0
        R = frame((X(zc + 6) - X(zc - 6), Y(zc + 6) - Y(zc - 6), 12.0))
        for j in range(8):
            for k in range(int(r.integers(1, 3))):
                container(props[chunk(zc)], P_(zc, (j - 3.5) * 2.5, high + 1.2) + R[:, 1] * 2.62 * k, R, CRATE[r.integers(0, 6)], 12.0, True, (True, True))
        cap(props[chunk(zc)], P_(zc, 0, high + 1.2) + R[:, 1] * 2.62, (18, .5, 11), R, (6, 5), .1, seed=i)
    # deckhouse on the stern: white storeys, a bridge with wings, funnel, masts
    zc = z1 - 17.0
    s = House(zc, u, 0, (0, 0), 14, True, Y(zc) + high - 5.0)
    plan, t = rect(20, 13), 5 + 15.5
    s.foot = lambda a, b: Y(s.P(a, 0, b)[2]) + high + 1.5 - s.y  # it stands on the deck, the way out leads through under it
    s.walls_(plan, None, t, BALCONY, (.90, .90, .88))
    for k in range(1, 5):
        s.ring(plan, [(0, t - k * 3.2 - .12), (.9, t - k * 3.2 - .12), (.9, t - k * 3.2 + .10), (0, t - k * 3.2 + .10)], "steel", (.92, .92, .90))
    s.lid(plan, t, .5, seed=2)
    s.g.box(s.P(0, t + 1.7, -2.5), (30, 3.0, 5.5), "steel", (.92, .92, .90), s.R, 0)
    for sg in (-1, 1):
        plain(s.g, [s.P(-14.6, t + 1.2, -2.5 + sg * 2.78), s.P(14.6, t + 1.2, -2.5 + sg * 2.78), s.P(14.6, t + 2.7, -2.5 + sg * 2.78), s.P(-14.6, t + 2.7, -2.5 + sg * 2.78)], (0, 0, sg), "steel", (.06, .09, .12), None, True)
        for x in np.linspace(-14.6, 14.6, 13):
            s.g.beam(s.P(x, t + 1.2, -2.5 + sg * 2.8), s.P(x, t + 2.7, -2.5 + sg * 2.8), .14, .08, "steel", (.92, .92, .90), (0, 0, 1), 0)
    cap(s.g, s.P(0, t + 3.2, -2.5), (29.5, .7, 5.2), s.R, (8, 4), .1, seed=6)
    loft(s.g, (s.P(0, t, 4.0), s.R @ np.array([[1, 0, 0], [0, 0, 1], [0, -1.0, 0]])), [[(x * k, y * k, l) for x, y in ((-2.6, -1.4), (-1.6, -2.4), (1.6, -2.4), (2.6, -1.4), (2.6, 1.4), (1.6, 2.4), (-1.6, 2.4), (-2.6, 1.4))] for l, k in ((0, 1), (3.4, .96), (4.8, .95), (7.4, .9))], "steel", lambda i, k: REDP if i == 1 else HULL, HULL)
    s.mast(0, t + 3.2, -2.5, 11)
    # both torn ends: ragged plate, frames that stick out, icicles
    for z_, s_ in ((z0, -1), (z1, 1)):
        g = props[chunk(z_)]
        for sg in (-1, 1):
            for k in range(4):
                A = [P_(z_, -sg * q[0], q[1]) for q in (outer[k], outer[k + 1], skin_[k + 1], skin_[k])]
                plain(g, A, (0, 0, s_), "steel", RUST)
            ys = np.linspace(-1, high, 12)
            for y0, y1 in zip(ys[:-1], ys[1:]):
                o = r.uniform(.5, 2.6)
                f = [P_(z_, sg * (half - .03), y0), P_(z_, sg * (half - .03), y1), P_(z_, sg * (half + r.uniform(-.2, .7)), y1 - .3) + [0, 0, s_ * o], P_(z_, sg * (half + r.uniform(-.2, .7)), y0 + .3) + [0, 0, s_ * o * .7]]
                for q in (-1, 1):
                    plain(g, f, (sg * q, 0, 0), "steel", REDP if y0 < 3 else HULL)
        for x in np.linspace(-I, I, 11):
            ln = r.uniform(.5, 2.0)
            g.lathe([(0, -ln), (.05 + ln * .025, -ln * .45), (.09 + ln * .06, .35)], P_(z_, x, high - 2.4) + [0, 0, s_ * .2], 5, "snow", ICICLE)
        g.beam(P_(z_, -I - .03, high - 1.4), P_(z_, I + .03, high - 1.4), 1.1, 2.0, "steel", (.50, .24, .14), (0, 1, 0), 0)
    CAVES.append((z0, z1, line_u([(z0 - 60, u), (z1 + 60, u)]), half + 1.0))
    for z in np.arange(z0 - 4, z1 + 8, 8):
        busy.append((X(z), z, half + 3))


ship = tally("ship", ship)
ship()


def bow(z, u, yaw=-24.0, roll=16.0):
    """What broke off: the bow lies on its cheek further down, both anchors still in their pockets."""
    p, g = AT(z, u, -1.0), props[chunk(z)]
    R = rot_y(yaw) @ np.array([[math.cos(math.radians(roll)), -math.sin(math.radians(roll)), 0], [math.sin(math.radians(roll)), math.cos(math.radians(roll)), 0], [0, 0, 1]]) @ frame((0, -.30, 1.0))
    V_ = lambda x, y, l: p + R @ np.array([x, y, l], float)
    st = ((-13, .96, 12.5, -3.0), (-6, .90, 12.8, -3), (0, .74, 13.4, -3), (5, .52, 14.0, -2.6), (9, .28, 14.6, -1), (11.6, .06, 15.2, 2.5))
    sec = [(-.55, 0), (-.86, .22), (-.94, .42), (-1.0, .75), (-1.12, 1.0)]
    for (l0, k0, h0, b0), (l1, k1, h1, b1) in zip(st[:-1], st[1:]):
        for sg in (-1, 1):
            for j, ((x0, y0), (x1, y1)) in enumerate(zip(sec[:-1], sec[1:])):
                P_ = lambda l, k, h, b, x, y: V_(sg * x * 13 * k, b + (h - b) * y, l)
                q = [P_(l0, k0, h0, b0, -x0, y0), P_(l1, k1, h1, b1, -x0, y0), P_(l1, k1, h1, b1, -x1, y1), P_(l0, k0, h0, b0, -x1, y1)]
                plain(g, q, R @ np.array([sg, -.2, .3]), "steel", REDP if j == 0 else HULL, q[1] - q[0], True)
                turn_to(walls[chunk(z)], q, R @ np.array([sg, -.2, .3]), "stone")
                plain(g, [v - R @ np.array([sg * .3, 0, 0]) for v in q], R @ np.array([-sg, .2, -.3]), "steel", (.42, .24, .16), q[1] - q[0])
        f = [V_(-13 * 1.1 * k0, h0 - 1.2, l0), V_(13 * 1.1 * k0, h0 - 1.2, l0), V_(13 * 1.1 * k1, h1 - 1.2, l1), V_(-13 * 1.1 * k1, h1 - 1.2, l1)]
        plain(g, f, R[:, 1], "snow", SNOW1, None, True)
        for x in np.linspace(-12 * k0, 12 * k0, 5):
            g.beam(V_(x, -2, l0), V_(x, h0 - 1.2, l0), .3, .3, "steel", (.50, .24, .14), (0, 0, 1), 0)
    for sg in (-1, 1):
        c = V_(sg * 9.3, 9.6, 3.6)
        N3 = unit(R @ np.array([sg, -.1, .55]))
        g.lathe([(1.2, 0), (1.1, .25), (.7, .3)], c, 9, "steel", DARK, frame(np.cross(N3, UPV), N3))
        g.beam(c + N3 * .5 + [0, .8, 0], c + N3 * .5 - [0, 2.6, 0], .35, .35, "steel", IRON, bevel=0)
        t = unit(np.cross(N3, UPV))
        for q in (-1, 1):
            g.tube([c + N3 * .5 - [0, 2.6, 0], c + N3 * .6 - [0, 2.4, 0] + t * q * 1.1, c + N3 * .7 - [0, 1.5, 0] + t * q * 1.6], [.24, .2, .08], 5, "steel", IRON)
    busy.append((p[0], z, 17))
    mound(z - 15, u + 3, 11, 7, 3.4, seed=2, solid_=True)


bow = tally("bow", bow)
bow(3748, 44)


def quay_crane(z=3488.0, u0=-17.0, u1=7.6, tall=40.0, tint=(.12, .32, .52)):
    """A ship-to-shore crane over the way: two tall portals, a boom of lattice out over the ship, a box still in its grip."""
    g, w = props[chunk(z)], walls[chunk(z)]
    x0, x1 = float(vc.centre(z)) + u0, float(vc.centre(z)) + u1
    y = max(gy(x0, z), gy(x1, z)) + tall
    zz = (z - 7.5, z + 7.5)
    for x in (x0, x1):
        for z_ in zz:
            fy = gy(x, z_) - 1.2
            g.box([x, (fy + y) / 2, z_], (1.5, y - fy, 1.3), "steel", tint, None, .08)
            for s in (-1, 1):
                g.box([x, fy + 1.9, z_ + s * 1.4], (1.1, 1.3, 2.0), "steel", (.90, .66, .10), None, 0)
            w.box([x, (fy + y) / 2, z_], (1.7, y - fy, 1.5), "stone", (1, 1, 1), None, 0)
            busy.append((x, z_, 3.0))
        for h in (12.0, tall - 1):
            g.beam([x, y - tall + h, zz[0]], [x, y - tall + h, zz[1]], 1.0, 1.5, "steel", tint, bevel=0)
        g.beam([x, y - tall + 13, zz[0]], [x, y - 2, zz[1]], .5, .5, "steel", tint, (1, 0, 0), 0)
        g.beam([x, y - tall + 13, zz[1]], [x, y - 2, zz[0]], .5, .5, "steel", tint, (1, 0, 0), 0)
    for z_ in zz:
        g.beam([x0, y - tall + 14, z_], [x1, y - tall + 14, z_], 1.2, 1.8, "steel", tint, bevel=0), g.beam([x0, y - .8, z_], [x1, y - .8, z_], 1.2, 1.8, "steel", tint, bevel=0)
        cap(g, [(x0 + x1) / 2, y - tall + 14.9, z_], (x1 - x0 - 2, .5, 1.0), None, (7, 2), .05, seed=int(z_))
    a_, b_ = x0 - 16, x1 + 44
    xs = np.linspace(a_, b_, 23)
    for s in (-2.6, 2.6):  # the boom: two trusses
        for i, (p, q) in enumerate(zip(xs[:-1], xs[1:])):
            g.beam([p, y + 1, z + s], [q, y + 1, z + s], .35, .45, "steel", tint, bevel=0), g.beam([p, y + 3.8, z + s], [q, y + 3.8, z + s], .28, .32, "steel", tint, bevel=0)
            m = (p + q) / 2
            g.beam([p, y + 1, z + s], [m, y + 3.8, z + s], .16, .16, "steel", tint, (0, 0, 1), 0), g.beam([m, y + 3.8, z + s], [q, y + 1, z + s], .16, .16, "steel", tint, (0, 0, 1), 0)
    for x in xs[::2]:
        g.beam([x, y + 1, z - 2.6], [x, y + 1, z + 2.6], .25, .3, "steel", tint, bevel=0)
    top = np.array([x1 - 1, y + 17, z])
    for s in (-2.6, 2.6):
        g.beam([x1, y + 3, z + s], top + [0, 0, s * .3], .7, .7, "steel", tint, (1, 0, 0), 0)
        for x in (b_ - 3, x1 + 20, a_ + 3):
            g.beam(top + [0, 0, s * .3], [x, y + 3.8, z + s], .16, .2, "steel", IRON, bevel=0)
    shine(g, [top + v for v in ([-.3, .5, -1.2], [.3, .5, -1.2], [.3, 1.1, -1.2], [-.3, 1.1, -1.2])], (0, 0, -1), REDL)
    g.box([x0 - 6, y + 5.4, z], (9, 3.4, 5.0), "siding", (.86, .86, .84), None, .06), cap(g, [x0 - 6, y + 7.05, z], (8.8, .7, 4.8), None, (5, 4), .1, seed=3)
    g.box([x1 + 9.5, y - 1.0, z + 2.4], (2.6, 2.6, 2.2), "steel", (.90, .66, .10), None, 0), plain(g, [[x1 + 8.3, y - 2.0, z + 1.28], [x1 + 10.7, y - 2.0, z + 1.28], [x1 + 10.7, y - .3, z + 1.28], [x1 + 8.3, y - .3, z + 1.28]], (0, 0, -1), "steel", (.06, .09, .12))


quay_crane = tally("quay_crane", quay_crane)
quay_crane()


def lighthouse(z, u, h=34.0):
    p, g = AT(z, u, -3), props[chunk(z)]
    n = 7
    for k in range(n):
        g.lathe([(4.2 - 1.7 * k / n, 3 + h * k / n), (4.2 - 1.7 * (k + 1) / n, 3 + h * (k + 1) / n)], p, 14, "roof", REDP if k % 2 else (.92, .90, .86))
        for f in range(len(g.f) - 14, len(g.f)):
            MASS.setdefault(id(g), set()).add(f)
    y = 3 + h
    g.lathe([(2.4, y - .8), (3.5, y), (3.5, y + .3), (0, y + .3)], p, 14, "roof", CON)
    for t in np.arange(10) * math.pi / 5:
        a, b = p + [3.4 * math.cos(t), y + .3, 3.4 * math.sin(t)], p + [3.4 * math.cos(t + .628), y + .3, 3.4 * math.sin(t + .628)]
        g.beam(a, a + [0, 1.1, 0], .06, .06, "steel", DARK, (0, 0, 1), 0), g.beam(a + [0, 1.1, 0], b + [0, 1.1, 0], .06, .07, "steel", DARK, bevel=0)
        n_ = np.array([math.cos(t), 0, math.sin(t)])
        s = np.array([-n_[2], 0, n_[0]])
        shine(g, [p + [0, y + .5, 0] + n_ * 1.7 - s * .5, p + [0, y + .5, 0] + n_ * 1.7 + s * .5, p + [0, y + 2.9, 0] + n_ * 1.7 + s * .5, p + [0, y + 2.9, 0] + n_ * 1.7 - s * .5], n_, (1, .90, .62))
    g.lathe([(2.1, y + 2.9), (1.9, y + 3.4), (.9, y + 4.6), (.12, y + 5.0), (.08, y + 6.4), (0, y + 6.5)], p, 12, "steel", REDP)
    cap(g, p + [0, y + 3.6, 0], (3.0, 1.0, 3.0), None, (4, 4), .06, seed=2)
    for k in range(4):
        q = p + [0, 6 + k * 7.4, -(4.2 - 1.7 * (3 + k * 7.4) / h) - .05]
        shine(g, [q + [-.4, -.7, 0], q + [.4, -.7, 0], q + [.4, .7, .04], q + [-.4, .7, .04]], (0, 0, -1))
    walls[chunk(z)].lathe([(4.4, 0), (3, h)], p, 8, "stone")
    busy.append((p[0], z, 7))


lighthouse = tally("lighthouse", lighthouse)
lighthouse(3806, -58)


def shed(z, u, W, L, h, tint, seed=0):
    """A long warehouse on the quay: brick walls, a saw-tooth roof that carries its snow in steps."""
    yaw = math.degrees(math.atan2(float(vc.centre(z + L / 2) - vc.centre(z - L / 2)), L))
    s = House(z, u, yaw, (0, 0), seed)
    p = rect(W, L)
    s.walls_(p, None, h, LOFT, tint)
    belt(s, p, h - .3, .35, .5)
    n = int(L / 7)
    for k in range(n):
        a, b = -L / 2 + L * k / n, -L / 2 + L * (k + 1) / n
        sh = s.g.chart()
        q = [s.P(-W / 2 - .3, h + 3.4, a), s.P(W / 2 + .3, h + 3.4, a), s.P(W / 2 + .3, h + .2, b), s.P(-W / 2 - .3, h + .2, b)]
        snowy(s.g, [v + s.U * .4 for v in q], s.U, sh, [(v[0], v[2]) for v in q], mass=True)
        q = [s.P(-W / 2, h, a + .1), s.P(W / 2, h, a + .1), s.P(W / 2, h + 3.4, a + .1), s.P(-W / 2, h + 3.4, a + .1)]
        plain(s.g, q, s.D(0, 0, -1), "steel", (.20, .28, .32), None, True)
        for x in np.linspace(-W / 2, W / 2, 7):
            s.g.beam(s.P(x, h, a + .04), s.P(x, h + 3.4, a + .04), .12, .12, "steel", CON, (0, 0, 1), 0)
        for sg in (-1, 1):
            plain(s.g, [s.P(sg * W / 2, h, a), s.P(sg * W / 2, h, b), s.P(sg * W / 2, h + 3.6, a)], s.D(sg, 0, 0), "stone", tint, None, True)
    s.drift(p, 2.6), s.body(p)
    busy.append((s.x, z, max(W, L) * .5))


shed = tally("shed", shed)
for k, (z, u, W, L, h) in enumerate(((3458, 64, 22, 40, 11), (3466, -66, 24, 42, 10), (3520, -68, 26, 48, 12), (3580, -68, 26, 48, 11), (3640, -66, 24, 46, 12), (3700, -64, 22, 44, 10), (3524, 66, 24, 48, 12), (3584, 66, 24, 48, 10), (3644, 66, 24, 46, 12), (3818, 66, 24, 50, 12), (3872, -64, 22, 30, 10))):
    shed(z, u, W, L, h, ((.40, .125, .075), (.52, .32, .19), (.35, .16, .10))[k % 3], k)
for k, (z, u, yaw, tl) in enumerate(((3446, 22, 34, (6, 8)), (3452, -20, -28, (-4, 5)), (3728, 25, 62, (-10, 4)), (3768, -26, 20, (-14, -6)), (3782, 27, -34, (-12, 9)), (3826, -24, 74, (-8, 4)), (3846, 24, 12, (-14, 7)), (3712, -17, 80, (-6, 0)))):
    if not clear(z, u, 5, 2.4):
        say("no room for the container at", z, u)
        continue
    c, f = AT(z, u, -.55), rot_y(yaw) @ np.array([0, 0, 1.0])
    rise = (gy(c[0] + 6 * f[0], z + 6 * f[2]) - gy(c[0] - 6 * f[0], z - 6 * f[2])) / 12  # it lies along the slope, a little askew, all four lower corners in the snow
    R = rot_y(yaw) @ frame((0, rise + .5 * math.sin(math.radians(tl[0])), 1), (.6 * math.sin(math.radians(tl[1])), 1, 0))
    free = [q[1] - gy(q[0], q[2]) for q in (c + R @ np.array([a, 0, b]) for a in (-1.22, 1.22) for b in (-6.1, 0, 6.1))]
    c = c - [0, max(0, max(free) + .15), 0]
    say("container", z, u, "lowered", round(max(0, max(free) + .15), 2), "deepest corner", round(-min(free) + max(0, max(free) + .15), 2))
    container(props[chunk(z)], c, R, CRATE[k % 6], 12.2, True, (True, True), walls[chunk(z)])
    cap(props[chunk(z)], c + R[:, 1] * 2.58, (2.3, .55, 11.4), R, (4, 7), .12, seed=k)
    mound(z - 5, u, 4.4, 4.5, 1.7, seed=k + 3, solid_=True), busy.append((c[0], z, 6))
for k, (z, u) in enumerate(((3436, -14), (3700, 14), (3756, 14), (3800, -14), (3860, 16), (3420, 16))):  # buoys, washed ashore
    p, g = AT(z, u, -.3), props[chunk(z)]
    if clear(z, u, 1.4, 3.4):
        M = frame((gr_.uniform(-.4, .4), gr_.uniform(-.2, .2), 1), (gr_.uniform(-.4, .4), 1, gr_.uniform(-.3, .3)))
        g.lathe([(0, 0), (.9, .1), (1.2, .5), (1.2, 1.1), (.8, 1.4), (.3, 1.5)], p, 10, "steel", (REDP, (.14, .40, .22), (.90, .66, .10))[k % 3], M)
        for t in range(3):
            a = t * 2.09
            g.tube([p + M @ np.array([.7 * math.cos(a), 1.3, .7 * math.sin(a)]), p + M @ np.array([.15 * math.cos(a), 3.4, .15 * math.sin(a)])], .05, 4, "steel", DARK, cap=False)
        g.lathe([(.0, 3.3), (.22, 3.35), (.22, 3.7), (0, 3.85)], p, 6, "steel", (1.0, .3, .1), M), busy.append((p[0], z, 2))


# ---- the stadium ---------------------------------------------------------------------------------------------
def stadium(z0=3984.0, z1=4238.0, rows=11):
    """Two long stands that go down the hill with the pitch, coloured seats in blocks, a roof of white sails on masts, four towers of light."""
    r = np.random.default_rng(8)
    zz = np.linspace(z0, z1, int((z1 - z0) / 12) + 1)
    TEAM = ((.70, .13, .09), (.92, .90, .86), (.12, .26, .50))
    for sg in (-1, 1):
        for i, (a, b) in enumerate(zip(zz[:-1], zz[1:])):
            m = (a + b) / 2
            g, w = props[chunk(m)], walls[chunk(m)]
            o = float(vc.floor_w(m)) + 2.5
            X = lambda z, q: float(vc.centre(z)) + sg * (o + q)
            y = max(gy(X(a, 0), a), gy(X(b, 0), b)) + .6
            low = min(gy(X(z, 0), z) for z in (a, b)) - 1.2
            f = [[X(a, 0), low, a], [X(b, 0), low, b], [X(b, 0), y + .9, b], [X(a, 0), y + .9, a]]
            plain(g, f, (-sg, 0, 0), "roof", CON, (0, 0, 1), True), turn_to(w, f, (-sg, 0, 0), "stone")
            q = [[X(z, -.05), y_, z] for z, y_ in ((a + .4, y + .05), (b - .4, y + .05), (b - .4, y + .85), (a + .4, y + .85))]
            plain(g, q, (-sg, 0, 0), "steel", TEAM[(i + (sg > 0)) % 3])
            for k in range(rows):
                q0, y0 = .1 + k * .95, y + k * .62
                f = [[X(a, q0), y0 + .62, a], [X(b, q0), y0 + .62, b], [X(b, q0 + .95), y0 + .62, b], [X(a, q0 + .95), y0 + .62, a]]
                snowed = r.random() < .34
                plain(g, f, (0, 1, 0), "snow" if snowed else "roof", SNOW1 if snowed else CON, (0, 0, 1), k % 3 == 0)
                plain(g, [[X(a, q0), y0, a], [X(b, q0), y0, b], f[1], f[0]], (-sg, 0, 0), "roof", DIRTY, (0, 0, 1), k % 3 == 0)
                if not snowed:  # the seats: a row of backs with gaps where the stairs go
                    for s0, s1 in ((.6, 3.9), (4.2, 7.6), (7.9, b - a - .6)):
                        t = TEAM[(i + k // 4 + (sg > 0)) % 3]
                        p = [[X(a + s0, q0 + .62), y0 + .95, a + s0], [X(a + s1, q0 + .62), y0 + .95, a + s1], [X(a + s1, q0 + .74), y0 + 1.42, a + s1], [X(a + s0, q0 + .74), y0 + 1.42, a + s0]]
                        plain(g, p, (-sg, .2, 0), "steel", t), plain(g, p, (sg, 0, 0), "steel", tuple(np.array(t) * .6))
                        plain(g, [[X(a + s0, q0 + .25), y0 + .98, a + s0], [X(a + s1, q0 + .25), y0 + .98, a + s1], p[1], p[0]], (0, 1, 0), "steel", t)
            Q, T = .1 + rows * .95, y + rows * .62
            f = [[X(a, Q), min(gy(X(a, Q), a), T) - 1, a], [X(b, Q), min(gy(X(b, Q), b), T) - 1, b], [X(b, Q), T + 2.6, b], [X(a, Q), T + 2.6, a]]
            plain(g, f, (-sg, 0, 0), "roof", CON, (0, 0, 1)), plain(g, [np.array(v) + [sg * .4, 0, 0] for v in f], (sg, 0, 0), "siding", (.52, .55, .60), (0, 0, 1), True), turn_to(w, f, (-sg, 0, 0), "stone")
            for z_, s_ in ((a, -1), (b, 1)):  # the step to the next block
                f = [[X(z_, 0), low, z_], [X(z_, Q), T - 6, z_], [X(z_, Q), T + .2, z_], [X(z_, 0), y + .2, z_]]
                plain(g, f, (0, 0, s_), "roof", DIRTY, (0, 1, 0), True), turn_to(w, f, (0, 0, s_), "stone")
            # the roof: a sail between two arms, held by a mast behind the stand
            A = lambda z, q, h: np.array([X(z, q), T + h, z])
            N_ = [(Q + 1.5, 5.6), (Q - 4, 7.4), (Q - 9, 8.2)]
            for (q0, h0), (q1, h1) in zip(N_[:-1], N_[1:]):
                f = [A(a, q0, h0), A(b, q0, h0), A(b, q1, h1), A(a, q1, h1)]
                f2 = [f[0], (f[0] + f[1]) / 2 - [0, 1.0, 0], (f[2] + f[3]) / 2 - [0, 1.0, 0], f[3]]
                for q in (f2, [f2[1], f[1], f[2], f2[2]]):
                    snowy(g, [np.array(v) + [0, .22, 0] for v in q], (0, 1, 0), sheets_.setdefault(("sail", sg, chunk(m)), g.chart()), [(v[0], v[2]) for v in q], mass=True)
                    plain(g, q, (0, -1, 0), "steel", (.88, .87, .84), None, True)
            g.beam(A(a, Q + 1.5, 5.6), A(a, Q - 9, 8.2), .28, .5, "steel", (.80, .82, .84), bevel=0)
            mast_ = A(a, Q + 2.2, 0)
            g.tube([mast_ - [0, 9, 0], mast_ + [0, 17, 0]], [.34, .2], 7, "steel", (.80, .82, .84))
            for q, h in ((Q - 9, 8.2), (Q - 4, 7.4)):
                g.tube([mast_ + [0, 16.6, 0], A(a, q, h)], .06, 3, "steel", IRON, cap=False)
            if i % 3 == 1:
                c = A(m, Q - 8.6, 7.3)
                shine(g, [c + [0, -.3, -1.6], c + [0, -.3, 1.6], c + [0, .2, 1.6], c + [0, .2, -1.6]], (-sg, -.4, 0), (1, .97, .90))
            busy.append((X(m, 6), m, 9))
    for z in (z0 + 4, z1 - 8):  # floodlights on four tall lattice masts
        for sg in (-1, 1):
            u = sg * (float(vc.floor_w(z)) + 20)
            p, g = AT(z, u, -1), props[chunk(z)]
            H = 46
            for k in range(8):
                s0, s1, y0, y1 = 1.6 - .14 * k, 1.6 - .14 * (k + 1), H * k / 8, H * (k + 1) / 8
                C = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
                for j in range(4):
                    a, b = np.array([C[j][0], 0, C[j][1]]), np.array([C[(j + 1) % 4][0], 0, C[(j + 1) % 4][1]])
                    n_l = len(g.f)
                    g.tube([p + a * s0 + [0, y0, 0], p + a * s1 + [0, y1, 0]], .12, 4, "steel", STEEL, cap=False)
                    afar(g, n_l, keep=True)
                    g.tube([p + a * s0 + [0, y0, 0], p + b * s1 + [0, y1, 0]], .06, 3, "steel", STEEL, cap=False)
            M = frame((-sg * .9, -.42, -.35 if z > 4100 else .35))
            c, n_l = p + [0, H + 2.2, 0], len(g.f)
            g.box(c, (9.5, 6.2, .5), "steel", DARK, M, 0)
            afar(g, n_l)
            for x in np.linspace(-3.8, 3.8, 5):
                for y_ in (-2, 0, 2):
                    shine(g, [c + M @ np.array([x + a * .72, y_ + b * .72, .3]) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], M[:, 2], (1, .97, .90))
            cap(g, c + M[:, 1] * 3.1, (9.4, .6, .8), M, (6, 2), .05, seed=int(z))
            walls[chunk(z)].box(p + [0, 8, 0], (3.2, 18, 3.2), "stone", (1, 1, 1), None, 0), busy.append((p[0], z, 4))
    for z, u, s_ in ((4066.0, -28.0, 1), (4196.0, 1.0, -1)):  # goals: white posts, a net heavy with rime
        p, g = AT(z, u, 0), props[chunk(z)]
        hw, hh, dp = 5.6, 3.7, 2.2
        for x in (-hw, hw):
            g.tube([p + [x, -.8, 0], p + [x, hh, 0]], .10, 7, "steel", (.94, .94, .92)), g.tube([p + [x, hh, 0], p + [x, hh, s_ * -.9], p + [x, -.4, s_ * -dp]], .05, 4, "steel", (.80, .82, .84), cap=False)
        g.tube([p + [-hw, hh, 0], p + [hw, hh, 0]], .10, 7, "steel", (.94, .94, .92))
        cap(g, p + [0, hh + .05, 0], (2 * hw, .22, .3), None, (8, 2), .03, seed=1)
        for x in np.arange(-hw, hw + .1, .8):
            g.tube([p + [x, hh, s_ * -.9], p + [x, -.3, s_ * -dp]], .014, 3, "steel", (.90, .93, .96), cap=False) if s_ > 0 else None
        for h in np.arange(.3, hh, .7) if s_ > 0 else ():
            t = 1 - h / hh
            g.tube([p + [-hw, h, s_ * -(.9 + (dp - .9) * t)], p + [hw, h, s_ * -(.9 + (dp - .9) * t)]], .014, 3, "steel", (.90, .93, .96), cap=False)
    # the board over the players' tunnel
    z = 4231.0
    p, g = AT(z, 0, 11.6), props[chunk(z)]
    for q in (-1, 1):
        board(g, [p + [x * -q, y_, q * .4] for x, y_ in ((-8, -2.4), (8, -2.4), (8, 5.6), (-8, 5.6))], (0, 0, q), "radio", .8)
    for x0, y0, x1, y1 in ((-8.3, -2.6, 8.3, -2.6), (-8.3, 5.8, 8.3, 5.8), (-8.2, -2.6, -8.2, 5.8), (8.2, -2.6, 8.2, 5.8)):
        g.beam(p + [x0, y0, 0], p + [x1, y1, 0], 1.1, .5, "steel", DARK, (0, 0, 1), 0)
    cap(g, p + [0, 6.0, 0], (16.6, .8, 1.3), None, (9, 3), .08, seed=5)
    for x in (-13.2, 13.2):  # it hangs between two pillars, clear of the way
        f = AT(z, x, -2)
        g.box([f[0], (f[1] + p[1] + 6) / 2, z], (1.6, p[1] + 6 - f[1], 1.6), "roof", CON, None, .08), walls[chunk(z)].box([f[0], (f[1] + p[1] + 6) / 2, z], (1.6, p[1] + 6 - f[1], 1.6), "stone", (1, 1, 1), None, 0)
        g.beam([f[0], p[1] + 5.2, z], p + [math.copysign(8, x), 5.2, 0], .5, .8, "steel", DARK, bevel=0), g.beam([f[0], p[1] - 1.6, z], p + [math.copysign(8, x), -1.6, 0], .5, .8, "steel", DARK, bevel=0)
        busy.append((f[0], z, 2))


stadium = tally("stadium", stadium)
stadium()
tube_hall(road["tunnel"], 4234, 4300, 11.6, 8.6, low=(.70, .16, .10), high=(.80, .80, .78), ribs=(.90, .88, .84), sign=False)


def gate_wall(z0=4224.0, z1=4314.0):
    """The stadium's own wall between the bus gate and the players' tunnel: concrete bays with the club's stripe, posters and lamps, the bank's snow lying level behind it.
    It keeps a fast rider on the way: without it the sharp bank threw whoever steered up it over the tunnel."""
    r = road["bus_gate"]
    zz = np.linspace(z0, z1, 19)
    F_ = lambda z: float(vc.centre(z)) + float(r["u"](z)) - r["w"] - .5  # its face
    back = np.arange(0, 6.1, .5)
    rows = []
    for z in zz:
        x, y = F_(z), gy(F_(z), z)
        top = max(gy(x - q, z) for q in back) - y
        h = float(np.clip(.62 * top, 1.0, 5.2))
        deep = next((q for q in back if gy(x - q, z) - y >= h), 1.5)
        rows.append((x, y, h, max(.9, deep + .25)))
    h_ = np.convolve(np.pad([q[2] for q in rows], 1, "edge"), (.25, .5, .25), "valid")
    for i, (a, b) in enumerate(zip(zz[:-1], zz[1:])):
        g, w = props[chunk(a)], walls[chunk(a)]
        (xa, ya, _, da), (xb, yb, _, db) = rows[i], rows[i + 1]
        A = lambda t, q=0.0: np.array([xa - q, ya + t, a])
        B = lambda t, q=0.0: np.array([xb - q, yb + t, b])
        ha, hb = h_[i], h_[i + 1]
        for t0, t1, c in ((-1.2, .34, CON), (.34, .46, (.70, .16, .10)), (.46, 1, (.80, .80, .78))):  # in shares of its height
            f = [A(t0 if t0 < 0 else t0 * ha), B(t0 if t0 < 0 else t0 * hb), B(t1 * hb), A(t1 * ha)]
            plain(g, f, (1, 0, 0), "roof", c, f[1] - f[0], True)
        turn_to(w, [A(-1.2), B(-1.2), B(hb), A(ha)], (1, 0, 0), "stone")
        sh = sheets_.setdefault(("gate wall", chunk(a)), g.chart())
        for q0, q1, e0, e1 in ((-.18, .5, .0, .22), (.5, 1, .22, .30)):  # what lies on it, out to the bank
            f = [A(ha + e0, q0 * da if q0 > 0 else q0), B(hb + e0, q0 * db if q0 > 0 else q0), B(hb + e1, q1 * db), A(ha + e1, q1 * da)]
            snowy(g, f, (0, 1, 0), sh, [(p[0], p[2]) for p in f], mass=True), turn_to(w, f, (0, 1, 0), "stone")
        f = [A(ha - .12, -.02), B(hb - .12, -.02), B(hb, -.18), A(ha, -.18)]
        plain(g, f, (.3, -1, 0), "snow", SNOW1)
        n0 = len(g.f)
        g.box(A((ha + .1) / 2 - .5, -.16), (.5, ha + 1.1, .7), "roof", tuple(np.array(CON) * .92), None, .05)
        STAYS.setdefault(id(g), set()).update(range(n0, len(g.f)))
        if i % 3 == 1 and ha > 2.6:  # a lamp over every third pillar
            p = A(ha - .5, -.55)
            g.box(p, (.5, .16, .34), "steel", DARK, None, .03)
            shine(g, [p + [x, -.10, y] for x, y in ((-.2, -.14), (.2, -.14), (.2, .14), (-.2, .14))], (0, -1, 0), (1, .92, .78))
            LAMPS.append([float(p[0]) + .6, float(p[1]) - .5, float(p[2]), 9, 12.5, 2])
        if i % 4 == 2 and min(ha, hb) > 3.6:
            m, lo = ((A(0, -.05) + B(0, -.05)) / 2), 1.05
            t = unit(B(0) - A(0))
            up = np.array([0, 1.0, 0])
            board(g, [m + t * s + up * (lo + v) for s, v in ((2.1, 0), (-2.1, 0), (-2.1, 2.1), (2.1, 2.1))], (1, 0, 0), ("mittens", "soup", "shovel")[i // 4 % 3], .25)
    for i, s in ((0, -1), (len(zz) - 1, 1)):  # its ends
        x, y, _, d_ = rows[i]
        g, h = props[chunk(zz[i] - .1 * s)], h_[i]
        f = [np.array([x, y - 1.2, zz[i]]), np.array([x - d_, y - 1.2, zz[i]]), np.array([x - d_, y + h + .3, zz[i]]), np.array([x, y + h, zz[i]])]
        plain(g, f, (0, 0, s), "roof", CON), turn_to(walls[chunk(zz[i] - .1 * s)], f, (0, 0, s), "stone")
    for z in zz[::2]:
        busy.append((F_(z), z, 2.5))
    say("wall at the bus gate, heights", [round(float(q), 1) for q in h_[::3]])


tally("gate_wall", gate_wall)()


# ---- the old quarter by the canal -----------------------------------------------------------------------------------
def barge(z, u, yaw, tint):
    """A narrow boat, frozen in: a long cabin with small windows, a stove pipe, a tiller."""
    p, g, R = AT(z, u, -.5), props[chunk(z)], rot_y(yaw) @ frame((0, -.36, 1.0))
    loft(g, (p, R), [[(-1.1 * k, 0, l), (-1.5 * k, 1.2, l), (1.5 * k, 1.2, l), (1.1 * k, 0, l)] for l, k in ((-7.5, .25), (-6, .8), (-4, 1), (5, 1), (7, .7))], "planks", None, DARK)
    loft(g, (p, R), [[(-1.2, 1.2, l), (-1.05, 2.3, l), (1.05, 2.3, l), (1.2, 1.2, l)] for l in (-4.2, 4.4)], "planks", None, tint)
    for sg in (-1, 1):
        for l in (-3, -1, 1, 3):
            c = p + R @ np.array([sg * 1.15, 1.78, l])
            shine(g, [c + R @ np.array([sg * .02, y, x]) for x, y in ((-.4, -.25), (.4, -.25), (.4, .25), (-.4, .25))], R[:, 0] * sg, (1, .82, .5))
    g.tube([p + R @ np.array([.4, 2.3, -2]), p + R @ np.array([.4, 3.3, -2])], .1, 6, "steel", DARK)
    cap(g, p + R @ np.array([0, 2.3, .1]), (2.1, .5, 8.4), R, (4, 7), .1, seed=int(z)), walls[chunk(z)].box(p + R @ np.array([0, 1.2, 0]), (3.0, 2.4, 13), "stone", (1, 1, 1), R, 0)
    mound(z - 7, u, 2.6, 4, 1.4, seed=int(z), solid_=True), busy.append((p[0], z, 5))


barge = tally("barge", barge)
arch_bridge(4374, -17, 20.5, 9.2, 5.4, (.62, .52, .44), 2)
arch_bridge(4684, -18, 18, 9.0, 5.4, (.62, .52, .44), 3)
for z, u, yaw, t in ((4438, -9, 4, (.12, .30, .24)), (4560, 12, -5, (.62, .16, .10))):
    if clear(z, u, 1.5, 2.5):
        barge(z, u, yaw, t)
    else:
        say("no room for the barge at", z, u)
for z0_, z1_ in ((4392, 4470), (4478, 4606)):  # railings on both quays, wherever no line crosses them
    for sg in (-1, 1):
        zs = np.arange(z0_, z1_, 3.2)
        for a, b in zip(zs[:-1], zs[1:]):
            ua, ub = [2 + sg * 12.4 for z in (a, b)]
            if min(np.abs(ua - f(np.array([a, b]))).min() for f in WAYS) < 3.6 or not clear(a, ua, .3, 2.6):
                continue
            p, q = AT(a, ua, -.2), AT(b, ub, -.2)
            g = props[chunk(a)]
            g.lathe([(.10, 0), (.07, .2), (.06, 1.1), (.12, 1.18), (0, 1.3)], p, 6, "steel", DARK)
            for h in (.55, 1.08):
                g.beam(p + [0, h, 0], q + [0, h, 0], .05, .07, "steel", DARK, bevel=0)


exec(compile((ROOT / "tools/slopes/whiteout_city_story.py").read_text(encoding="utf-8"), "whiteout_city_story.py", "exec"), globals())
