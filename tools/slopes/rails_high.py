"""Runaway Express between the tunnel and the old finale: the avalanche gallery with the express in it, one line crossed three times, the timber trestle that lost a span, the rotary plough and its corridor, the roundhouse, the incline with its rope.
Run by runaway_express_dress.py after everything it uses; how things are built: rails_works.py."""
line_base = lambda z: float(vc.base(np.asarray(float(z))))
WOOD, DARKWOOD = (.80, .62, .46), (.52, .40, .31)


# ---- a trench in the snow for a train that does not cross but runs beside the riders -------------------------------------------
def dig(z0, z1, ua, ub, seg=20.0):
    """Takes the snow away between two lines beside the middle, with clean edges. The snow on both sides stays what it was."""
    cuts = np.linspace(z0, z1, max(2, int((z1 - z0) / seg) + 1))
    for i, o in tiles:
        a = ZB + i * CH
        if a + CH < z0 - 1 or a > z1 + 1:
            continue
        me = o.data
        no = np.empty(len(me.loops) * 3, np.float32)
        me.corner_normals.foreach_get("vector", no)
        li = np.empty(len(me.loops), int)
        me.loops.foreach_get("vertex_index", li)
        keep_ = {}
        for k, n in zip(li, no.reshape(-1, 3)):
            keep_.setdefault(tuple(np.round(me.vertices[int(k)].co, 3)), n.copy())
        bm = bmesh.new()
        bm.from_mesh(me)
        if "custom_normal" in bm.loops.layers.float_vector:
            bm.loops.layers.float_vector.remove(bm.loops.layers.float_vector["custom_normal"])

        def part(p, n, lo, hi):
            f = [q for q in bm.faces if lo - 9 < -q.calc_center_median().y < hi + 9 and ua - 12 < -q.calc_center_median().x - cx(float(np.clip(-q.calc_center_median().y, 21, vc.Z1 - 1))) < ub + 12]
            g_all = f + list({e for q in f for e in q.edges}) + list({v for q in f for v in q.verts})
            bmesh.ops.bisect_plane(bm, geom=g_all, dist=.01, plane_co=tuple(B(np.asarray(p, float))), plane_no=tuple(B(np.asarray(n, float))))

        for z in cuts:
            if a - 2 < z < a + CH + 2:
                part((0, 0, z), (0, 0, 1), z, z)
        for p, q in zip(cuts[:-1], cuts[1:]):
            if q < a or p > a + CH:
                continue
            for u in (ua, ub):
                A, C_ = np.array([cx(p) + u, 0, p]), np.array([cx(q) + u, 0, q])
                part(A, np.cross(C_ - A, UPV), p, q)
        gone = []
        for f in bm.faces:
            c = f.calc_center_median()
            z = -c.y
            if z0 < z < z1:
                k = int(np.clip(np.searchsorted(cuts, z) - 1, 0, len(cuts) - 2))
                t = (z - cuts[k]) / (cuts[k + 1] - cuts[k])
                m = cx(cuts[k]) * (1 - t) + cx(cuts[k + 1]) * t
                if ua < -c.x - m < ub:
                    gone.append(f)
        bmesh.ops.delete(bm, geom=gone, context="FACES")
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        bm.to_mesh(me)
        bm.free()
        out = []
        for v_ in me.vertices:
            n = keep_.get(tuple(np.round(v_.co, 3)))
            if n is None:
                x, z = -v_.co.x, -v_.co.y
                g_x, g_z = rim(x + .6, z) - rim(x - .6, z), rim(x, min(z + .6, vc.Z1)) - rim(x, z - .6)
                n = unit(B(np.array([-g_x / 1.2, 1.0, -g_z / 1.2])))
            out.append(tuple(map(float, n)))
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.normals_split_custom_set_from_vertices(out)
        me.update()


def bed_along(f, z0, z1, left, right, up=(0.0,), seed=0, step=2.6, meet=None):
    """Snow over the ballast along a bending line: f(z) the head of the rails; left and right: metres to the walls. meet: metres to where the snow beside it was cut off; the bed runs on to there and just under its edge, or an arch shows a slot down to the sky."""
    zz = np.linspace(z0, z1, int((z1 - z0) / step) + 1)
    q = sorted({left, right, *(m + d for m in up for d in (-1.2, 0, 1.2)), left + .9, right - .9})
    P = np.zeros((len(zz), len(q), 3))
    c = np.array([f(z) for z in zz])
    for j, w in enumerate(q):
        near = min(abs(w - m) for m in up)
        edge = min(w - left, right - w)
        y = -.27 + (.14 if near > 2 else 0) + .8 * float(1 - smooth(0, 1.4, edge)) * (1 + .5 * noise(zz, zz * 0 + np.sign(w) * 9, 6, seed)) + .06 * noise(zz, zz * 0 + w, 2.4, seed + 2)
        P[:, j] = c + np.stack([zz * 0 + w, y, zz * 0], 1)
    if meet is not None:
        e = c + np.array([meet - .12, 0, 0])
        e[:, 1] = [rim(x, z) - .05 for x, _, z in e]
        P = np.concatenate([e[:, None], P], 1)
    drift(P, hard=True)


def rails_along(f, z0, z1, step=19.0):
    zz = np.linspace(z0, z1, int((z1 - z0) / step) + 1)
    for k, (a, b) in enumerate(zip(zz[:-1], zz[1:])):
        track(f(a), f(b), seed=k)


def hole(c, look, lo, hi, y0, top, r=2.75, high=5.9, deep=9.0):
    """A plain stone wall across the end of a gallery with one arched hole for the train. c: head of the rails in its face."""
    m = Cut(None, c, [1, 0, 0], [0, 0, 1])
    sp = c[1] + high - r
    m.wall(lo, hi, y0, top, 0, look, [(0, r, sp)], wide=4)
    m.ring(0, r, sp, 0, look, .7, .14, n=13)
    m.soffit(0, r, sp, 0, -look * deep, c[1] - 1.2, dark=.6)
    e = [m.P(a, c[1] + b, -look * (deep - .2)) for a, b in ((-r - .1, -1.2), (r + .1, -1.2), (r + .1, high + .1), (-r - .1, high + .1))]
    turn_to(m.geo(e[0]), e, (0, 0, look), "steel", (.004, .004, .005))


# ---- the Snow Gallery ----------------------------------------------------------------------------------------------------------
def gallery():
    z0, z1, d = vc.GA0, vc.GA1, deck["gallery"]
    dig(z0 + .6, z1 - .6, vc.GP - .15, vc.GW + .5)
    f = lambda z: np.array([cx(z) + vc.GT, line_base(z) - .4, z])
    roof = lambda z: float(d["y"](min(max(z, d["z0"] + .01), d["z1"] - .01))) - 1.05  # the slab's belly
    bed_along(f, z0 + .4, z1 - .4, vc.GP - vc.GT + .3, vc.GW - vc.GT, seed=61, meet=vc.GP - .15 - vc.GT)
    rails_along(f, z0 - 8, z1 + 8)
    # bays of four arches; the wall between riders and train, the mountain behind it
    n = 28
    zz = np.linspace(z0 + .3, z1 - .3, n + 1)
    for b in range(0, n, 4):
        p, q = zz[b], zz[b + 4]
        a_, b_ = np.array([cx(p) + vc.GP, 0, p]), np.array([cx(q) + vc.GP, 0, q])
        A = unit(b_ - a_)
        S = np.cross(A, UPV)
        L = float(np.linalg.norm(b_ - a_))
        m = Cut(None, a_, A, S)
        w = L / 4
        top = lambda a: roof(p + a * A[2])
        for s in (-1, 1):
            for k in range(4):
                c, r = w * (k + .5), w / 2 - .85
                sp = min(top(w * k), top(w * (k + 1))) - r - 1.0
                m.wall(w * k, w * (k + 1), lambda a: line_base(p + a * A[2]) - 1.9, top, s * .55, s, [(c, r, sp)], wide=5)
                if s * S[0] < 0:
                    m.ring(c, r, sp, s * .55, s, .55, .10, n=13)
        for k in range(4):
            c, r = w * (k + .5), w / 2 - .85
            m.soffit(c, r, min(top(w * k), top(w * (k + 1))) - r - 1.0, -.55, .55, line_base(p + c * A[2]) - 2.4, dark=.8)
            z = zz[b + k]
            if (b + k) % 2 == 0 and b + k:
                lantern(m.P(w * k, line_base(z) + 3.6, .55 if S[0] < 0 else -.55), (-1, 0, 0), 12)
        for k in range(2):  # nobody gets among the wheels: solid to stand against, clear to look through
            u0, u1 = L * k / 2, L * (k + 1) / 2
            e = [m.P(u, y, .60 if S[0] < 0 else -.60) for u, y in ((u0, line_base(p + u0 * A[2]) - 2), (u1, line_base(p + u1 * A[2]) - 2), (u1, top(u1)), (u0, top(u0)))]
            turn_to(walls[chunk(np.mean(e, 0)[2])], e, (-1, 0, 0), "stone")
        back = Cut(None, [cx(p) + vc.GW, 0, p], A, S)
        back.wall(0, L, lambda a: line_base(p + a * A[2]) - 1.6, top, 0, 1 if S[0] < 0 else -1, wide=9, tint=tuple(np.array(ASH) * .8))
        o = Cut(None, [cx(p) + 7.0, 0, p], A, S)  # the open side: slim piers, a lintel, a dressed edge
        for k in range(4):
            a = w * k
            z = p + a * A[2]
            c = o.P(a, 0, 0)
            y0 = rim(c[0], z) - 1.2
            tall_pier(c, S, 1.15, 1.15, y0, roof(z) - .75, grow=0, step=30, dim=500, touch=True)
            drift_foot(c, 1.7, .6, int(z))
        for s in (-1, 1):
            o.wall(0, L, lambda a: top(a) - .78, lambda a: top(a) + .72, s * .55, s, wide=9)
        o.course(0, L, lambda a: top(a) + .5, .55 if S[0] < 0 else -.55, 1 if S[0] < 0 else -1, .40, .30, .3, long=1.8)
        icicles([o.P(a, top(a) + .5, .8 if S[0] < 0 else -.8) for a in np.linspace(0, L, 14)], int(p), 22, long=1.1)
        for k in range(4):  # the slab, and a beam over every pier
            u, v_ = w * k, w * (k + 1)
            P4 = [o.P(u, roof(p + u * A[2]), 0), o.P(v_, roof(p + v_ * A[2]), 0), back.P(v_, roof(p + v_ * A[2]), 0), back.P(u, roof(p + u * A[2]), 0)]
            g = props[chunk(P4[0][2])]
            for j in range(3):
                e = [P4[0] + (P4[3] - P4[0]) * j / 3, P4[1] + (P4[2] - P4[1]) * j / 3, P4[1] + (P4[2] - P4[1]) * (j + 1) / 3, P4[0] + (P4[3] - P4[0]) * (j + 1) / 3]
                turn_to(g, e, (0, -1, 0), "stone", (.60, .58, .58), (0, 0, 1))
            bar(g, P4[0] - UPV * .3, P4[3] - UPV * .3, .75, .62, "stone", (.72, .70, .68))
    for z, s in ((z0 + .3, -1), (z1 - .3, 1)):  # its two brows
        m = Cut(None, [cx(z), 0, z], [1, 0, 0], [0, 0, 1])
        m.wall(6.4, vc.GP + .6, roof(z) - .8, roof(z) + .62, 0, s, wide=5)
        m.course(6.2, vc.GP + .8, roof(z) + .55, 0, s, .42, .34, .5, long=1.5)
        icicles([m.P(a, roof(z) + .5, s * .3) for a in np.linspace(6.6, vc.GP, 12)], int(z), 20, long=1.3)
    snow_deck(d, over=.35, hang=.30, seed=63)
    for z, look in ((z0 + 1.2, 1), (z1 - 1.2, -1)):
        hole(f(z), look, vc.GP - vc.GT - .4, vc.GW - vc.GT + .6, f(z)[1] - 1.6, roof(z) + .2)
    pts = [f(z) for z in np.linspace(z0 + 1.2, z1 - 1.2, 40)]
    per, share = run("Gallery", "express", pts[0], pts[-1], 27.0, 62, -9, over=1.2)
    TRAINS[-1]["pts"] = np.round(np.array(pts), 3).tolist()
    CAVES.append((z0, z1, lambda z: 20.0, 13))
    for z, u, s in ((z0 - 26, 2.0, -1), (z1 + 16, 26, 1)):
        semaphore(z, u, (per, share, 0.0), 1)
    # the avalanche men's bell, their hut and what they had ready
    chalet("hut", 1446, 44, 8, 6, 4.0, .6, -84, 0, seed=91)
    signpost("road", 1418, -34, 5.2, 3.2, 14)


# ---- one line, met three times -------------------------------------------------------------------------------------------------
def shore(z, y, sg, least=20.0):
    """How far out the hillside reaches this height."""
    u = least
    while rim(cx(z) + sg * u, z) < y and u < 104:
        u += .5
    return u


def steel_tower(c, top, foot, wide=2.1, spread=.16, along=.09):
    """A braced iron leg: four battered corner posts on blocks of stone, storeys of crossed straps."""
    c = np.asarray(c, float)
    h = top - foot
    n = max(1, int(round(h / 6.5)))
    P = lambda k, a, b: np.array([c[0] + a * (wide + spread * h * (1 - k / n)), foot + h * k / n, c[2] + b * (1.5 + along * h * (1 - k / n))])
    g = props[chunk(c[2])]
    K = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for a, b in K:
        bar(g, P(0, a, b), P(n, a, b), .42, .42, "siding", OXIDE)
        q = P(0, a, b)
        g_ = rim(q[0], q[2])
        for s, m in ((1, Cut(None, [q[0], 0, q[2]], [1, 0, 0], [0, 0, 1])), (1, Cut(None, [q[0], 0, q[2]], [0, 0, 1], [1, 0, 0]))):
            for e in (-1, 1):
                m.wall(-.95, .95, min(g_, foot) - 1.6, foot + .35, e * .95, e)
        turn_to(g, [[q[0] + x * .95, foot + .35, q[2] + y * .95] for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], UPV, "stone", PALE)
        drift_foot(q, 2.3, .7, int(q[0]))
        walls[chunk(c[2])].box([q[0], g_ + 3, q[2]], (2.0, 8, 2.0), "stone", (1, 1, 1), None, 0)
        busy.append((q[0], q[2], 3))
    for k in range(n):
        for i in range(4):
            (a, b), (a2, b2) = K[i], K[(i + 1) % 4]
            out = np.array([(a + a2) / 2, 0, (b + b2) / 2])
            strap(g, P(k, a, b), P(k + 1, a2, b2), .20, out, OXIDE), strap(g, P(k, a2, b2), P(k + 1, a, b), .20, out, tuple(np.array(OXIDE) * .75))
            bar(g, P(k + 1, a, b), P(k + 1, a2, b2), .24, .30, "siding", tuple(np.array(OXIDE) * .85))


def ends_of(z, y, foot=-2.5, high=5.8, least=20.0):
    """Portals where a line that crosses high over the way goes into both hillsides."""
    out = []
    for s in (-1, 1):
        u = shore(z, y + .4, s, least)
        p = np.array([cx(z) + s * u, y, z])
        t = lambda q, s=s, p=p: max(rim(p[0] + s * 2.0, z + s * -q), y + 1.0) + .2
        m, _ = mouth(p, (-s, 0, 0), (0.0,), (-4.6, 4.6), t, high=high, deep=8, foot=foot, seed=int(z) + s)
        out.append(p)
    return out


def bowstring(p, q, half=2.5, rise=5.2, panels=8, seed=0):
    """A span hung from two bows of riveted iron."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    side, u = unit(np.cross(UPV, q - p)), unit(q - p)
    P = lambda k, s, h=0.0: p + (q - p) * k / panels + side * s * half + UPV * h
    bow = lambda k: rise * (1 - (2 * k / panels - 1) ** 2) + .35
    dark = tuple(np.array(OXIDE) * .72)
    for s in (-1, 1):
        for k in range(panels):
            g = props[chunk(P(k + .5, s)[2])]
            bar(g, P(k, s, bow(k)), P(k + 1, s, bow(k + 1)), .55, .50, "siding", OXIDE)
            bar(g, P(k, s, -.5), P(k + 1, s, -.5), .36, 1.15, "siding", OXIDE)
            if 0 < k:
                bar(g, P(k, s, -.2), P(k, s, bow(k)), .16, .22, "siding", dark, u)
                strap(g, P(k, s, bow(k)), P(k + (1 if k < panels / 2 else -1), s, 0), .15, side, dark)
        heap([P(k, s, bow(k) + .26) for k in np.linspace(.6, panels - .6, 9)], side, .27, .20, seed + s, step=2.4)
    first = tuple(np.round(p, 1)) in JOINTS
    JOINTS.add(tuple(np.round(q, 1)))
    for k in range(panels + 1):
        g = props[chunk(P(k, 0)[2])]
        if k or not first:
            bar(g, P(k, -1, -.62), P(k, 1, -.62), .30, .55, "siding", dark)
        if 2 <= k <= panels - 2 and k % 2 == 0:
            bar(g, P(k, -1, bow(k)), P(k, 1, bow(k)), .26, .30, "siding", OXIDE)
        if k < panels:
            for s in (-1, 1):
                bar(g, P(k, s * .3, -.28), P(k + 1, s * .3, -.28), .26, .40, "siding", dark)
    icicles([P(k, -1, -1.1) for k in np.linspace(0, panels, 12)], seed, 14, long=1.1)


def corkscrew():
    lines = []
    # first, high over everything, on iron legs
    z = 1960.0
    y = gy(cx(z), z) + 34.0
    a, b = ends_of(z, y, least=60)
    legs = [-52.0, -18.0, 12.8, 50.0]
    legs = [u for u in legs if rim(cx(z) + u, z) < y - 8 and a[0] + 9 < cx(z) + u < b[0] - 9]
    xs = [a[0], *(cx(z) + u for u in legs), b[0]]
    for k, (p, q) in enumerate(zip(xs[:-1], xs[1:])):
        truss([p, y - .35, z], [q, y - .35, z], half=1.9, deep=3.4, panels=max(3, int(round((q - p) / 5.6))), seed=200 + k * 7)
    for u in legs:
        x = cx(z) + u
        steel_tower([x, 0, z], y - 4.2, max(rim(x + s * 5, z + e * 4) for s in (-1, 1) for e in (-1, 1)) + .3, *((1.5, .11) if u == 12.8 else ()))
    track(a, b, seed=21)
    lines.append(("Loop_1", b, a, 26))
    # then lower, hung from bows between piers of stone
    z = 2130.0
    y = gy(cx(z), z) + 16.0
    a, b = ends_of(z, y, least=44)
    legs = [u for u in (-14.5, 19.5) if a[0] + 12 < cx(z) + u < b[0] - 12]
    xs = [a[0], *(cx(z) + u for u in legs), b[0]]
    for k, (p, q) in enumerate(zip(xs[:-1], xs[1:])):
        bowstring([p, y - .35, z], [q, y - .35, z], rise=5.6 if k == 1 else 4.6, panels=8, seed=240 + k * 5)
    for u in legs:
        x = cx(z) + u
        foot = min(rim(x + s * 2, z + e * 3) for s in (-1, 1) for e in (-1, 1)) - 1.5
        tall_pier([x, 0, z], [1, 0, 0], 2.6, 6.4, foot, y - 1.55, grow=.03, step=6, dim=400, touch=True)
        drift_foot(np.array([x, 0, z]), 4.4, 1.2, int(x))
        busy.append((x, z, 6))
    track(a, b, seed=22)
    lines.append(("Loop_2", a, b, 25))
    # and last so low that the way leads through its arches
    z = 2330.0
    x0 = cx(z)
    y = gy(x0, z) + 11.0
    a, b = ends_of(z, y, least=44)
    r, th, half = 7.4, 3.2, 2.7
    m = Cut(None, [x0, 0, z], [1, 0, 0], [0, 0, 1])
    top = y - .45
    mids = [k * 18.0 for k in range(-4, 5) if a[0] + 10 < x0 + k * 18.0 < b[0] - 10 and rim(x0 + k * 18.0, z) < top - 6]
    span_ = 18.0 - 2 * r
    for s in (-1, 1):
        for c in mids:
            sp = top - 1.3 - r
            m.wall(c - 9, c + 9, sp, top, s * half, s, [(c, r, sp)], wide=3.4)
            m.ring(c, r, sp, s * half, s, .85, .22)
        for lo, hi in ((mids[0] - 9 - span_ / 2, mids[0] - 9), (mids[-1] + 9, mids[-1] + 9 + span_ / 2)):  # over the last piers
            m.wall(lo, hi, top - 1.3 - r, top, s * half, s)
        for lo, hi in ((a[0] - x0 - .5, mids[0] - 9 - span_ / 2), (mids[-1] + 9 + span_ / 2, b[0] - x0 + .5)):
            m.wall(lo, hi, lambda q: min(rim(x0 + q, z + s * half) - 1.5, top - .5), top, s * half, s, wide=4, touch=True)
        lo, hi = a[0] - x0 - .5, b[0] - x0 + .5
        m.course(lo, hi, top - .15, s * half, s, .42, .36, 0, long=1.7)
        m.wall(lo, hi, top + .2, top + .95, s * half, s), m.wall(lo, hi, top + .2, top + .95, s * (half - .5), -s)
        m.course(lo, hi, top + .9, s * half, s, .28, .14, .64, long=1.7, both=True)
        heap([m.P(q, top + 1.14, s * (half - .25)) for q in np.linspace(lo, hi, 40)], (0, 0, 1), .40, .32, 270 + s, step=2.6)
        icicles([m.P(q, top - .15, s * (half + .3)) for q in np.linspace(lo, hi, 30)], 280 + s, 44, long=1.4)
    for c in mids:
        m.soffit(c, r, top - 1.3 - r, -half, half, None, dark=.72)
    for q in [c - 9 for c in mids] + [mids[-1] + 9]:
        foot = min(rim(x0 + q + d, z + e) for d in (-1.5, 1.5) for e in (-3, 3)) - 1.5
        tall_pier(m.P(q, 0, 0), [1, 0, 0], span_, half * 2, foot, top - 1.3 - r, grow=0, step=30, dim=400, touch=True)
        drift_foot(np.array([x0 + q, 0, z]), 3.6, .8, int(q))
        busy.append((x0 + q, z, 5))
        for s in (-1, 1):
            m.pier(q, .8, top - 2.2 - r, top - .2, s * half, s, .45, cap=False)
    for c in mids[len(mids) // 2 - 1:len(mids) // 2 + 2]:
        lantern(m.P(c, top - 2.4, -half), (0, 0, -1), 12)
    bed(a, b, half - .45, [0.0], seed=29)
    track(a, b, seed=23)
    lines.append(("Loop_3", b, a, 26))
    # the same train on all three: one rhythm, and as long between them as the line takes round the bends
    period, travel = 21.176471, 430.0  # 170 rounds an hour
    for k, (n, p, q, _) in enumerate(lines):
        L = float(np.linalg.norm(q - p))
        run(n, "express", p, q, travel / period, travel - L - 3.0 - 67.6, -9, phase=round((-.33 * k) % 1, 4), period=period)
        beat = (period, (L + 3 + 67.6) / TRAINS[-1]["travel"], (.33 * k) % 1)
        zz_ = p[2] - 26
        for u, s in ((-43, 1), (43, -1)):
            semaphore(zz_, u, beat, s)
    fence(2010, 2050, -44, -43, 21), fence(2210, 2250, 41, 43, 22)


# ---- the Great Trestle ---------------------------------------------------------------------------------------------------------
def timber(a, b, w=.34, h=.34, tint=WOOD, up=(1, 0, .1), ends=False):
    a, b = np.asarray(a, float), np.asarray(b, float)
    bar(props[chunk((a[2] + b[2]) / 2)], a, b, w, h, "beam", tint, up, ends=ends)


def trestle(d, z0, z1, step, seed, brace=True):
    """Bents of squared timber under a ridden deck, wide enough for the way that leads through them like the nave of a church."""
    way_ = vc.way("ledge")
    r = np.random.default_rng(seed)
    zz = np.linspace(z0, z1, int(round((z1 - z0) / step)) + 1)
    last_ = None
    for k, z in enumerate(zz):
        c, m = cx(z) + float(d["u"](z)), cx(z) + float(way_(z))
        y = float(d["y"](z)) - 1.75
        top = [c - d["w"] + .5, c + d["w"] - .5]
        foot = [min(top[0] - .8, m - 8.6), max(top[1] + .8, m + 8.6)]
        row = []
        t = tuple(np.array(WOOD) * r.uniform(.82, 1.08))
        timber([top[0] - 1.1, y, z], [top[1] + 1.1, y, z], .50, .52, t, (0, 1, 0), True)
        for s in (0, 1):
            sg = s * 2 - 1
            f0, f1 = foot[s], foot[s] + sg * 2.6
            y0, y1 = rim(f0, z) - .7, rim(f1, z) - .7
            A, B_ = np.array([top[s] - sg * .5, y, z]), np.array([top[s] + sg * .35, y, z])
            F0, F1 = np.array([f0, y0, z]), np.array([f1, y1, z])
            timber(F0, A, .42, .42, t, (0, 0, 1)), timber(F1, B_, .42, .42, t, (0, 0, 1))
            hgt = y - max(y0, y1)
            m_ = max(1, int(hgt / 4.2))
            for j in range(m_):  # crossed braces between the two legs of a side
                p, q = (j + .12) / m_, (j + .95) / m_
                e = 1 if j % 2 else -1
                for u, v_ in ((F0 + (A - F0) * p, F1 + (B_ - F1) * q), (F1 + (B_ - F1) * p, F0 + (A - F0) * q)):
                    e = -e
                    timber(u + [0, 0, e * .26], v_ + [0, 0, e * .26], .10, .24, DARKWOOD, (0, 0, 1))
            # a knee from the leg to the cap, high over the way
            kn = F0 + (A - F0) * max(.62, 1 - 3.2 / max(hgt, 3.3))
            timber(kn, [top[s] - sg * 3.4, y - .2, z], .30, .30, t, (0, 0, 1))
            q = (F0 + F1) / 2
            drift_foot(np.array([q[0], 0, z]), 2.5, .8, int(z) + s)
            walls[chunk(z)].box([q[0], (rim(q[0], z) + y) / 2, z], (3.2, max(1.0, y - rim(q[0], z)), 1.0), "stone", (1, 1, 1), None, 0)
            busy.append((q[0], z, 3))
            row.append((F0, A, F1, B_))
        if last_ is not None and brace:
            for s in (0, 1):
                (F0, A, F1, B_), (G0, C_, G1, D_) = last_[s], row[s]
                lo, hi = (.18, .92) if k % 2 else (.92, .18)
                timber(F1 + (B_ - F1) * lo, G1 + (D_ - G1) * hi, .12, .30, DARKWOOD, (1, 0, 0))
                timber(F1 + (B_ - F1) * .52, G1 + (D_ - G1) * .52, .22, .30, t, (0, 1, 0))
        last_ = row
    return zz


def deck_timbers(d, z0, z1, seed, deep=1.35):
    """What carries the rails: beams, and the ends of the sleepers standing out of the snow on both sides."""
    zz = np.linspace(z0, z1, int((z1 - z0) / 4) + 1)
    P = lambda z, q, y: np.array([cx(z) + float(d["u"](z)) + q, float(d["y"](z)) + y, z])
    for a, b in zip(zz[:-1], zz[1:]):
        for q in (-d["w"] + .55, -d["w"] * .4, d["w"] * .4, d["w"] - .55):
            timber(P(a, q, -.95), P(b, q, -.95), .46, 1.0, DARKWOOD if abs(q) < d["w"] * .5 else WOOD, (0, 1, 0))
        g = props[chunk(a)]
        turn_to(g, [P(a, -d["w"] + .5, -.50), P(b, -d["w"] + .5, -.50), P(b, d["w"] - .5, -.50), P(a, d["w"] - .5, -.50)], (0, -1, 0), "planks", (.44, .33, .26), (1, 0, 0))
    r = np.random.default_rng(seed)
    for z in np.arange(z0 + .4, z1, 1.55):
        t = tuple(np.array(WOOD) * r.uniform(.6, .95))
        for s in (-1, 1):
            timber(P(z, s * (d["w"] - .4), -.36), P(z, s * (d["w"] + r.uniform(.55, .95)), -.36), .30, .26, t, (0, 1, 0), True)


def broken(d, z, s, seed):
    """Where the span tore away: splintered timbers, rails that hang into the air."""
    r = np.random.default_rng(seed)
    P = lambda q, y, a: np.array([cx(z) + float(d["u"](min(max(z, d["z0"]), d["z1"]))) + q, float(d["y"](min(max(z, d["z0"] + .02), d["z1"] - .02))) + y, z + s * a])
    for q in np.arange(-d["w"] + .6, d["w"], 1.25):
        L = r.uniform(.5, 2.1)
        a, b = P(q, -.95 + r.uniform(-.2, .2), -1.2), P(q + r.uniform(-.3, .3), -1.1 - .25 * L + r.uniform(-.2, .3), L)
        props[chunk(z)].tube([a, a + (b - a) * .7, b], [.24, .20, .03], 5, "beam", tuple(np.array((.95, .74, .50)) * r.uniform(.75, 1.05)), cap=False)
    for q in (-1.4, .2, 1.9):
        L = r.uniform(3.0, 5.4)
        c = [P(q, -.18, -.6), P(q, -.22, L * .35), P(q + .1, -.22 - .16 * L, L * .72), P(q + .35, -.22 - .46 * L, L)]
        props[chunk(z)].tube(c, .065, 5, "steel", (.30, .20, .15))
    icicles([P(-d["w"], -.9, .1), P(d["w"], -.9, .1)], seed, 26, long=1.3)


def great_trestle():
    a, b = deck["trestle_a"], deck["trestle_b"]
    # the stone end the timbers start from
    zs_, ze_ = 2549.0, 2566.0
    c = lambda z: np.array([cx(z) + float(a["u"](z)), 0, z])
    A = unit(c(ze_) - c(zs_))
    m = Cut(None, c(zs_), A, np.cross(A, UPV))
    L, half = float(np.linalg.norm(c(ze_) - c(zs_))), a["w"] + .15
    top = lambda q: float(a["y"](zs_ + q * A[2])) - .5
    for s in (-1, 1):
        m.wall(0, L, lambda q: min(rim(*m.P(q, 0, s * (half + .3))[[0, 2]]) - 1.2, top(q) - .2), top, s * half, s, wide=5, touch=True)
        m.course(0, L, lambda q: top(q) - .30, s * half, s, .36, .24, 0, long=1.6)
    e = Cut(None, m.P(L, 0, 0), m.S, A)
    e.wall(-half, half, lambda q: rim(*e.P(q, 0, .3)[[0, 2]]) - 1.2, top(L), 0, 1, wide=5, touch=True)
    e.course(-half - .2, half + .2, top(L) - .30, 0, 1, .36, .24, 0, long=1.6)
    snow_deck(a, over=.25, hang=.34, seed=71), snow_deck(b, over=.25, hang=.34, seed=72)
    deck_timbers(a, ze_ - .5, a["z1"] - .2, 73), deck_timbers(b, b["z0"] + .2, b["z1"] - .2, 74)
    for s in (-1, 1):  # the first span has no legs: a truss of timber under each edge, over the heads of who joins from the right
        P = lambda z, y: np.array([cx(z) + float(a["u"](z)) + s * (a["w"] - .5), float(a["y"](z)) + y, z])
        zz = np.linspace(ze_, 2600.0, 8)
        for k, (p, q) in enumerate(zip(zz[:-1], zz[1:])):
            timber(P(p, -2.7), P(q, -2.7), .40, .40, WOOD, (0, 1, 0))
            u, v_ = (-2.7, -1.2) if k % 2 else (-1.2, -2.7)
            timber(P(p, u), P(q, v_), .28, .28, DARKWOOD, (1, 0, 0))
            timber(P(q, -2.7), P(q, -1.2), .20, .24, WOOD, (0, 0, 1))
    trestle(a, 2600.0, a["z1"] - 1.6, 9.6, 75)
    trestle(b, b["z0"] + 1.6, b["z1"] - 1.6, 9.8, 76)
    broken(a, a["z1"], 1, 77), broken(b, b["z0"], -1, 78)
    e = b["z1"]  # the far end stops short of the ground: worn planks, a buffer beam
    for q in (-6, -2, 2, 6):
        glow([cx(e) + float(b["u"](e)) + q, float(b["y"](e)) - .9, e + .4], .8, RED_)
    # her last van went down with the span and lies in the snow below; beams of the bridge round it
    tipped(2748, 5.5, 52, 38, "last", up=1.0)
    r = np.random.default_rng(79)
    for k in range(13):
        z, u = 2722 + r.uniform(0, 40), r.uniform(.5, 12)
        p, yw, tl = X3(z, u, .1), r.uniform(0, 180), r.uniform(-.35, .5)
        dr = rot_y(yw) @ np.array([math.cos(tl), math.sin(tl), 0])
        ln = r.uniform(2.2, 5.2)
        timber(p - dr * ln * .4, p + dr * ln * .6, .36, .36, tuple(np.array(WOOD) * r.uniform(.6, 1)), (0, 1, 0), True)
    signpost("road", 2470, 34, 5.2, 3.2, -14)
    water_tower(2478, -44)
    fence(2640, 2684, 43, 42, 24)


# ---- the Furrow ----------------------------------------------------------------------------------------------------------------
def rotary(g):
    """A rotary plough: a wheelhouse with a great fan of steel scoops in front of a boxcar with a chimney; it is pushed by an engine. Its front is at x = 0."""
    red, black = (.62, .10, .05), (.13, .13, .14)
    g.block(-3.0, 0, .55, 3.95, -1.62, 1.62, "paint", red)
    for s in (-1, 1):  # cheeks that lead the snow to the wheel
        g.quad([(0, .35, s * 1.62), (1.25, .20, s * 1.95), (1.25, 3.9, s * 1.95), (0, 3.95, s * 1.62)], (0, 0, s), "paint", red)
        g.quad([(0, .35, s * 1.58), (1.25, .20, s * 1.91), (1.25, 3.9, s * 1.91), (0, 3.95, s * 1.58)], (0, 0, -s), "plate", (.55, .55, .58))
    g.quad([(0, 3.95, -1.62), (1.25, 3.9, -1.95), (1.25, 3.9, 1.95), (0, 3.95, 1.62)], (0, 1, 0), "paint", red)
    g.quad([(0, .35, -1.62), (1.35, .15, -1.95), (1.35, .15, 1.95), (0, .35, 1.62)], (0, 1, 0), "plate", (.5, .5, .52))
    c = np.array([.30, 2.1, 0])
    g.drum([(-.28, 1.60), (-.10, 1.60), (-.10, 0)], "x", c, 24, "plate", (.09, .09, .10))
    for k in range(10):  # the scoops
        a, b = k * .6283, k * .6283 + .36
        f = lambda r, w, x: c + [x, math.sin(w) * r, math.cos(w) * r]
        g.quad([f(.34, a, .02), f(1.52, a, .02), f(1.52, b, .46), f(.34, b, .30)], (1, 0, 0), "plate", (.70, .70, .74))
        g.quad([f(.34, a, .0), f(1.52, a, .0), f(1.52, b, .44), f(.34, b, .28)], (-1, 0, 0), "plate", (.35, .35, .38))
    g.drum([(0, .36), (.42, .34), (.60, .16), (.62, 0)], "x", c, 12, "paint", (.80, .55, .12))
    g.block(-2.5, -.9, 3.95, 4.75, -.85, .85, "paint", black)  # the chute it throws from
    g.quad([(-2.4, 4.76, -.75), (-1.0, 4.76, -.75), (-1.0, 4.76, .75), (-2.4, 4.76, .75)], (0, 1, 0), "under", (.3, .3, .3))
    rt.boxcar(g, -3.1, 9.0, (.30, .09, .06), 5)
    g.lathe([(.26, 3.6), (.24, 4.9), (.32, 4.95), (.30, 5.1), (0, 5.1)], (-9.6, 0, 0), 12, "paint", black, np.eye(3))


def furrow():
    c = next(q for q in vc.STEPS if abs(q["z"] - 3062) < 1)
    # the plough stands just before the lip, above the way, seen from far up, its nose up the hill, and throws a bow of powder right across it
    z, u = 3052.0, 38.0
    p = X3(z, u, .35)
    f = rot_y(100) @ np.array([1.0, 0, 0])  # towards the riders, a little to the left
    f = unit([f[0], (rim(p[0], p[2]) - rim(p[0] - f[0] * 14, p[2] - f[2] * 14)) / 14, f[2]])
    R = axes(f)

    def both(w):
        rotary(w)
        rt.engine(w, body=(.085, .09, .10), trim=(.50, .07, .04), at=-13.4)
        w.now = (0, 0, 0, 0)
    stand(both, p, R, only_above=False)
    ends = [p + f * k - UPV * .02 for k in (2.5, -23.0)]
    track(ends[0], ends[1], seed=31)
    for e, k in zip(ends, (9.0, -32.0)):  # both ends run down into the snow: straight on they would hang a metre over it
        q = p + f * k
        track(e, [q[0], float(rim(q[0], q[2])) - .35, q[2]], seed=32)
    for k in range(6):
        q = p - f * (k * 4.6 - 1)
        drift_foot(q, 3.0, .85, k + 30)
        walls[chunk(q[2])].box(q + [0, 2, 0], (5.0, 4.6, 3.2), "stone", (1, 1, 1), R, 0)
        busy.append((q[0], q[2], 6))
    chute = p + R @ np.array([-1.7, 4.8, 0])
    to = X3(3076.0, -34.0, 1.0)
    BOWS.append(dict(a=chute.round(2).tolist(), b=to.round(2).tolist(), rise=round(float(max(9.0, X3(3074, 0, 10)[1] - (chute[1] + to[1]) / 2)), 2)))
    STANDS.append(dict(kind="express", at=[round(float(q), 3) for q in p - f * 12.7], yaw=round(-math.degrees(math.atan2(f[2], f[0])), 2), pitch=round(-math.degrees(math.asin(f[1])), 2), sun=-9))
    heap([to + [q, .2, r_] for q, r_ in ((-6, -5), (-2, -2), (3, 1), (7, 4))], (0, 0, 1), 4.2, 1.5, 33)
    # both walls of the corridor as the blades left them
    d = road["corridor"]
    zz = np.arange(d["z0"] + 22, d["z1"] - 20, 2.6)
    for s in (-1, 1):
        rows = []
        for z in zz:
            m, k = cx(z) + float(d["u"](z)), float(smooth(d["z0"] + 22, d["z0"] + 46, z) * (1 - smooth(d["z1"] - 44, d["z1"] - 20, z)))
            e = [d["w"] - .9, d["w"] - .1, d["w"] + .5, d["w"] + 1.0, d["w"] + 1.5, d["w"] + 2.3, d["w"] + 3.6]
            y = [rim(m + s * q, z) for q in e]
            lo, hi = y[0], y[-1]
            wall = [0, .06, .32, .62, .90, 1.0, 1.0]
            row = []
            for j, (q, w) in enumerate(zip(e, wall)):
                yy = y[j] * (1 - k) + (lo + (hi - lo) * w) * k + .10
                cutm = .16 * math.sin(yy * 2.6 + z * .05) * k * (1 if 1 < j < 5 else 0) + .22 * float(noise(z, yy, 7, 40 + s)) * k
                row.append([m + s * (q + cutm), yy + (.22 * float(noise(z, s * 5.0, 3, 41)) * k if j > 4 else 0) + (-.35 if j == 6 else 0) * 1.0 + (-.3 if j == 0 else 0), z])
            rows.append(row)
        drift(np.array(rows), lambda q, s=s: np.stack([np.full(len(q), -s * .8), np.full(len(q), .6), np.zeros(len(q))], 1), angle=50)
    # what the snow has swallowed: only the tops of the poles and a signal stand out of it along the rim
    for z in np.arange(3232, 3440, 34.0):
        p = X3(z, 17.5 + 2 * math.sin(z), 0)
        g = props[chunk(z)]
        bar(g, p - UPV * .8, p + UPV * 1.5 + [.15, 0, 0], .22, .22, "beam", (.62, .52, .44), (1, 0, 0), ends=True)
        bar(g, p + [-1.1, 1.15, 0], p + [1.1, 1.15, 0], .10, .13, "beam", (.60, .50, .42), ends=True)
        heap([p + [-1.05, 1.24, 0], p + [1.05, 1.24, 0]], (0, 0, 1), .06, .10, int(z), step=.6)
        for q in (-.95, -.5, .5, .95):
            g.lathe([(.05, 0), (.06, .12), (.03, .19)], p + [q, 1.2, 0], 5, "steel", (.75, .86, .84))
        drift_foot(p, .9, .4, int(z))
    # the wall of snow blocks the men had built across the line; she went straight through it
    r = np.random.default_rng(83)
    for s in (-1, 1):
        for i in range(5):
            for j in range(3):
                if r.random() < .16 * j + .05 * (4 - i):
                    continue
                p = X3(3163 + r.uniform(-.2, .2), s * (26.5 + i * 1.75), .55 + j * 1.08)
                props[chunk(p[2])].box(p, (1.62, 1.02, 1.5), "snow", tuple(np.array((.93, .96, 1.0)) * r.uniform(.9, 1)), rot_y(r.uniform(-7, 7)), .10)
        for i in range(6):
            q = X3(3170 + r.uniform(0, 16), s * r.uniform(7, 14), .3)
            props[chunk(q[2])].box(q, (1.4, .95, 1.2), "snow", (.92, .95, 1.0), rot_y(r.uniform(0, 90)) @ frame([.3, 1, r.uniform(-.5, .5)]), .12)
        c_ = X3(3163, s * 30.0, 1)  # both outer lines pass 18 m from the middle, riders swing 6 m further out
        walls[chunk(3163)].box(c_, (8.6, 3.0, 1.6), "stone", (1, 1, 1), None, 0)
        busy.append((c_[0], c_[2], 6))
        lamp_post(3158, s * 37.0)


# ---- the Roundhouse ------------------------------------------------------------------------------------------------------------
def lost_coaches(z0=3322.0, z1=3396.0, u=22.2, count=5, roll=28.0, high=1.5):
    """Five old coaches the avalanche pushed over, half buried in the bank right of the corridor. They lie tilted, so the upper edge of their roofs is one long sharp line to grind,
    about 1.5 m over the snow (a full jump lifts 2.2 m, a tap .65 m); at its top end it comes out of the snow by itself. What is drawn and what is solid are made of the same cross-sections."""
    SO = np.array([0, 1.0, 0])
    wide, deep, long = 2.9, 2.55, (z1 - z0) / (count + (count - 1) * .065)
    ends = [(z0 + k * long * 1.065, z0 + k * long * 1.065 + long) for k in range(count)]
    joints = np.array([q for e in ends for q in e])
    zz = np.arange(z0, z1 + .1, .5)
    ground = lambda x, z: float(rim(x, z))
    want = np.array([ground(cx(z) + u - .8, z) for z in zz]) + high
    want = np.where(zz < ends[0][1], want - (high + .15) * (1 - (zz - z0) / long), want)  # the first one climbs out of the snow
    hat = np.array([np.interp(zz, joints, row) for row in np.eye(len(joints))]).T
    bend_ = np.zeros((len(joints) - 2, len(joints)))
    for i in range(len(joints) - 2):  # they lie nearly in line: a rider's rail must not kink
        a, b = joints[i + 1] - joints[i], joints[i + 2] - joints[i + 1]
        bend_[i, i:i + 3] = 1 / a, -1 / a - 1 / b, 1 / b
    y = np.linalg.lstsq(np.concatenate([hat, bend_ * 9]), np.concatenate([want, np.zeros(len(bend_))]), rcond=None)[0]
    y[0] = want[0]
    push = np.interp(joints, np.linspace(z0, z1, 6), (0, .16, -.10, .18, -.04, .10))
    E = np.array([[cx(z) + u + d, h, z] for z, h, d in zip(joints, y, push)])
    c, s_ = math.cos(math.radians(roll)), math.sin(math.radians(roll))
    arch = lambda t: .14 * 4 * (t / wide) * (1 - t / wide)
    roof_t = (0.0, .16, .85, 1.55, 2.25, wide)
    st = []  # stations: the edge's point, across, up, and what lies between this one and the next
    for k in range(count):
        a, b = E[2 * k], E[2 * k + 1]
        f = unit(b - a)
        r = unit(np.cross(SO, f))
        m = np.cross(f, r)
        for j in range(8):
            st.append((a + (b - a) * j / 7, c * r - s_ * m, s_ * r + c * m, ("coach", k, j) if j < 7 else ("bellows", k, 0)))
    tint = [np.array(q) for q in ((.36, .08, .07), (.16, .22, .18), (.38, .11, .08), (.32, .23, .14), (.33, .07, .065))]  # paint that has faded
    IRON_, RIM = (.13, .12, .12), (.60, .47, .27)
    at = lambda q, t, h: q[0] + q[1] * t + q[2] * h

    def both(w):
        for i, (p, q) in enumerate(zip(st[:-1], st[1:])):
            kind, k, j = p[3]
            if not w.full and kind == "coach":  # from afar a coach is one piece
                if j:
                    continue
                q = st[i + 7]
            out = -p[1]
            quad = lambda t0, h0, t1, h1, o, strip, col: w.quad([at(p, t0, h0), at(q, t0, h0), at(q, t1, h1), at(p, t1, h1)], o, strip, tuple(col), q[0] - p[0])
            coach = kind == "coach"
            quad(0, 0, 0, -.12, out, "metal", RIM), quad(0, 0, roof_t[1], arch(roof_t[1]), p[2], "metal", RIM)
            for t0, t1 in zip(roof_t[1:-1], roof_t[2:]):
                quad(t0, arch(t0), t1, arch(t1), p[2], "roof" if coach else "paint", (.44, .42, .42) if coach else IRON_)
            quad(wide, 0, wide, -deep, p[1], "paint", (.22, .05, .045) if coach else IRON_)
            if not coach:
                quad(0, -.12, 0, -deep, out, "paint", IRON_)
                continue
            for g_ in range(1 if w.full else 7):
                a, b = (p, q) if w.full else tuple((p[0] + (q[0] - p[0]) * e / 7, p[1], p[2]) for e in (g_, g_ + 1))
                mix = lambda e, h: at(a, 0, h) + (at(b, 0, h) - at(a, 0, h)) * e  # empty and dark: nobody sits in these any more
                panel = lambda e0, e1, h0, h1, col: w.quad([mix(e0, h0), mix(e1, h0), mix(e1, h1), mix(e0, h1)], out, "paint", tuple(col), b[0] - a[0])
                panel(0, 1, -.12, -.60, tint[k]), panel(0, .16, -.60, -1.42, tint[k]), panel(.84, 1, -.60, -1.42, tint[k]), panel(0, 1, -1.42, -deep, tint[k])
                panel(.16, .84, -.60, -1.42, (.055, .07, .09))
        p = st[-1]
        shape = [at(p, 0, -deep)] + [at(p, t, arch(t)) for t in roof_t] + [at(p, wide, -deep)]
        look = unit(np.cross(p[1], p[2]))
        w.quad(shape[:1] + shape[1:2] + shape[-2:], look, "paint", (.24, .05, .045), p[1])
        w.quad(shape[1:-1], look, "paint", (.24, .05, .045), p[1])
        door = [at(p, t, h) + look * .03 for t, h in ((1.0, -2.4), (1.9, -2.4), (1.9, -.35), (1.0, -.35))]
        w.quad(door, look, "wood", (.40, .24, .13), p[2])
    stand(both, np.zeros(3), np.eye(3))
    # snow that lies on the lower half of the roofs and runs out into the bank, and the drift at the foot of their windows
    right, left = [], []
    for i, p in enumerate(st):
        k = float(smooth(.15, 1.0, p[0][1] - ground(p[0][0] - .8, p[0][2])))
        lump = 1 + .35 * float(noise(p[0][2], 3.0, 5.0, 91))
        top = [at(p, 1.45, arch(1.45)) - SO * .03] + [at(p, t, arch(t)) + SO * h * lump * k for t, h in ((1.75, .06), (2.3, .15), (wide, .24))]
        e = top[-1]
        for d, h in ((.9, .26), (2.0, .06), (3.0, -.30)):
            q = e + [d, 0, 0]
            top.append(np.array([q[0], ground(q[0], q[2]) + (h * lump * k if h > 0 and 0 < i < len(st) - 1 else min(h, 0) - .22), q[2]]))
        for q in top[3:4]:
            q[1] = max(q[1], ground(q[0], q[2]) + .10 * k - .05)
        right.append(top)
        low = max(0.0, (p[0][1] - ground(p[0][0] - .8, p[0][2]) - .34 * lump * k) / p[2][1])
        w0 = at(p, 0, -low)
        row = [w0 + p[1] * .05]
        for d, h in ((.75, .15), (1.6, -.02), (2.3, -.30)):
            q = w0 - [d, 0, 0]
            row.append(np.array([q[0], ground(q[0], q[2]) + (h * lump * k if h > 0 and 0 < i < len(st) - 1 else min(h, 0) - .22), q[2]]))
        left.append(row)
    drift(np.array(right)), drift(np.array(left))
    # the same shape, solid
    for i, (p, q) in enumerate(zip(st[:-1], st[1:])):
        w = walls[chunk((p[0][2] + q[0][2]) / 2)]
        face = lambda a, b, c_, d, o: turn_to(w, [a, b, c_, d], o, "stone")
        face(at(p, 0, 0), at(q, 0, 0), at(q, 0, -deep), at(p, 0, -deep), -p[1])
        A, B = [[at(e, t, arch(t)) for t in roof_t[:3]] + right[k][:-1] for e, k in ((p, i), (q, i + 1))]
        for a, b, a2, b2 in zip(A[:-1], B[:-1], A[1:], B[1:]):
            face(a, b, b2, a2, SO)
        for a, b, a2, b2 in zip(left[i][:-2], left[i + 1][:-2], left[i][1:-1], left[i + 1][1:-1]):
            face(a, b, b2, a2, SO)
        busy.append((p[0][0] + 1.2, p[0][2], 5))
    p = st[-1]
    face_ = [at(p, 0, -deep), at(p, 0, 0), at(p, wide, 0), at(p, wide, -deep)]
    turn_to(walls[chunk(p[0][2])], face_, (0, 0, 1), "stone")
    over = [q[0][1] - ground(q[0][0] - .8, q[0][2]) for q in st]
    print("[coaches] edge over the snow", [round(float(h), 2) for h in over], "u", round(min(q[-2][0] - cx(q[-2][2]) for q in left), 1), round(max(q[-2][0] - cx(q[-2][2]) for q in right), 1))


def turntable(z, u, r=9.4, yaw=-62.0):
    c = X3(z, u)
    x, y = c[0], rim(c[0], z - r * .72) + .25
    g = props[chunk(z)]
    a = np.linspace(0, 2 * np.pi, 33)
    ring = lambda q, h, k: np.array([x + math.cos(q) * k, y + h, z + math.sin(q) * k])
    for p, q in zip(a[:-1], a[1:]):
        m = np.array([math.cos((p + q) / 2), 0, math.sin((p + q) / 2)])
        lo = lambda w: rim(x + math.cos(w) * (r + .9), z + math.sin(w) * (r + .9)) - 1.0
        if min(lo(p), lo(q)) < y - .1:
            e = [ring(p, lo(p) - y, r + .9), ring(q, lo(q) - y, r + .9), ring(q, .1, r + .9), ring(p, .1, r + .9)]
            t = Cut(g, (e[0] + e[1]) / 2, e[1] - e[0], m)
            w = float(np.linalg.norm((e[1] - e[0]) * [1, 0, 1])) / 2
            t.wall(-w, w, min(lo(p), lo(q)), y + .1, 0, 1 if t.S @ m > 0 else -1, touch=True)
        one_stone(g, [ring(p, .1, r + 1.05), ring(q, .1, r + 1.05), ring(q, .1, r), ring(p, .1, r)], UPV, p, PALE)
        one_stone(g, [ring(p, .1, r), ring(q, .1, r), ring(q, -1.0, r), ring(p, -1.0, r)], -m, p, ASH)
    P = np.array([[ring(q, -1.0 + .5 * (k == 3) + .10 * float(noise(q * 3, k, 2, 5)), r * w) for q in a] for k, w in enumerate((.02, .45, .8, 1.0))])
    drift(P)
    turn_to(walls[chunk(z)], [ring(q, .4, r + .9) for q in np.linspace(0, 2 * np.pi, 9)[:-1]], UPV, "stone")
    f = rot_y(yaw) @ np.array([1.0, 0, 0])
    s = np.cross(UPV, f)
    o = np.array([x, y, z])
    for q in (-1, 1):  # the bridge that turns: two girders, planks, rails, a railing, the winch men's crank
        for h, w, d in ((-.42, .30, .62),):
            bar(g, o - f * (r - .25) + s * q * 1.05 + UPV * h, o + f * (r - .25) + s * q * 1.05 + UPV * h, w, d, "siding", OXIDE, ends=True)
        bar(g, o - f * (r - .3) + s * q * 1.95 + UPV * .02, o + f * (r - .3) + s * q * 1.95 + UPV * .02, 1.3, .08, "planks", TIMBER, ends=True)
        for k in np.linspace(-r + .6, r - .6, 8):
            bar(g, o + f * k + s * q * 2.5, o + f * k + s * q * 2.5 + UPV * 1.05, .06, .06, "steel", (.9, .72, .12), f)
        bar(g, o - f * (r - .6) + s * q * 2.5 + UPV * 1.05, o + f * (r - .6) + s * q * 2.5 + UPV * 1.05, .06, .06, "steel", (.9, .72, .12))
        bar(g, o + f * q * (r - .8) + s * 2.7 + UPV * .1, o + f * q * (r + 1.6) + s * 2.7 + UPV * 1.3, .12, .12, "beam", TIMBER, ends=True)
    track(o - f * (r - .2) + UPV * .14, o + f * (r - .2) + UPV * .14, sleepers=False)
    R = axes(f)
    stand(lambda w: rt.engine(w, body=(.10, .16, .13), trim=(.50, .07, .04), at=0), o + f * 7.0 + UPV * .16, R, only_above=False)
    walls[chunk(z)].box(o + UPV * 2.4, (14, 4.4, 2.8), "stone", (1, 1, 1), R, 0)
    STANDS.append(dict(kind="express", at=[round(float(q), 3) for q in o + f * 7.7 + UPV * .16], yaw=round(-math.degrees(math.atan2(f[2], f[0])), 2), pitch=0.0, sun=-9))
    busy.append((x, z, r + 5))


def roundhouse():
    turntable(3702.0, 12.5)
    d = deck["shed_roof"]
    z0, z1 = 3789.0, 3828.0
    slope = lambda u: (lambda a: rim(cx(z0 + a) + u, z0 + a))
    L = z1 - z0
    X_ = lambda u: Cut(None, [cx(z0) + u, 0, z0], [cx(z1) - cx(z0), 0, L], [1, 0, 0])
    roof = lambda a, u: rim(cx(z0 + a) + u, z0 + a)
    base_ = lambda z: line_base(z)
    top = lambda a: base_(z0 + min(max(a, 0), L)) + 8.35  # the belly of the roof runs down with the hill
    snow_deck(d, over=.3, hang=.5, seed=85)
    dt = lambda z, q: np.array([cx(z) + float(d["u"](z)) + q, float(d["y"](z)), z])
    # walls along the hill: the ridden block, the middle bay, two bays more
    lines_ = (-43.6, -11.6, 9.6, 20.2)
    for k, u in enumerate(lines_):
        m = X_(u)
        s0 = -1 if m.S[0] > 0 else 1
        up = (lambda a: float(d["y"](min(max(z0 + a, d["z0"] + 9), d["z1"] - .02))) - .55) if k < 2 else top
        for s in (-1, 1):
            side_ = s * .55
            if k in (0, 1) and s == (1 if k == 0 else -1):
                continue  # inside the closed block nobody looks
            m.wall(0, L, lambda a: rim(cx(z0 + a) + u, z0 + a) - 1.5, up, side_, s, wide=6.5, touch=True)
            m.course(0, L, lambda a: up(a) - .5, side_, s, .34, .22, 0, long=1.8)
            for a in np.arange(5.0, L - 3, 6.5):
                m.pier(a - 3.2, .55, rim(cx(z0 + a) + u, z0 + a) - 1.5, up(a - 3.2) - .5, side_, s, .32, cap=False)
                if k < 2 and float(d["y"](z0 + a - 1.1)) - .9 < rim(cx(z0 + a) + u, z0 + a) + 5.6:
                    continue  # the ramp is lower than a window here
                foot = rim(cx(z0 + a) + u, z0 + a)
                sill = foot + 2.6 if k < 2 else min(foot + 2.6, up(a + 1.1) - .75 - 3.0)  # the bays' walls end under the roof, however high the snow lies
                if k >= 2 and sill < rim(cx(z0 + a) + u + side_ * 1.6, z0 + a) - .4:
                    continue  # no wall left over the snow
                w = [m.P(a + x, sill + y, side_ + s * .06) for x, y in ((-1.1, 0), (1.1, 0), (1.1, 3.0), (-1.1, 3.0))]
                show(props[chunk(z0 + a)], w, m.S * s, 0 if (int(a) + k) % 3 else 1)
    # the ends of the walls, the front over the bays, the back
    for z, s in ((z0, -1), (z1, 1)):
        a = 0 if s < 0 else L
        m = Cut(None, [cx(z), 0, z], [1, 0, 0], [0, 0, 1])
        for u in lines_[1:]:
            m.wall(u - .9, u + .9, rim(cx(z) + u, z) - 1.5, top(a) + 1.6, s * .3, s, touch=True)
            for e in (-1, 1):
                Cut(None, [cx(z) + u, 0, z], [0, 0, 1], [1, 0, 0]).wall(min(0, s * .3), max(0, s * .3), rim(cx(z) + u, z) - 1.5, top(a) + 1.6, e * .9, e)
        for u0, u1 in ((-10.7, 8.7), (10.5, 19.3)):  # a flat arch over each bay
            c, w = (u0 + u1) / 2, (u1 - u0) / 2
            r = w - .02
            m.wall(u0, u1, top(a) - .15, top(a) + 1.6, s * .25, s, wide=5)
            m.course(u0 - .9, u1 + .9, top(a) + 1.5, s * .3, s, .5, .42, .8, long=1.6)
            m.course(u0, u1, top(a) - .25, s * .25, s, .5, .18, .5, long=1.2, both=True)
            icicles([m.P(q, top(a) + 1.5, s * .6) for q in np.linspace(u0, u1, 12)], int(z + u0), 16, long=1.2)
            lantern(m.P(c, top(a) + .6, s * .3), (0, 0, s), 14)
    m = Cut(None, [cx(z1), 0, z1], [1, 0, 0], [0, 0, 1])  # the closed block's back, with doors for three engines
    yb_ = lambda q: float(d["y"](d["z1"] - .02)) - .55
    mids = (-38.0, -28.0, -18.0)
    for c in mids:
        g0 = min(rim(cx(z1) + c + e, z1 + .5) for e in (-3, 0, 3))
        m.wall(c - 5, c + 5, g0 - 1.6, yb_, .0, 1, [(c, 2.9, g0 + 3.4)], wide=4, touch=False)
        m.ring(c, 2.9, g0 + 3.4, 0, 1, .75, .16, n=13)
        q = [m.P(c + x, g0 + y, -.35) for x, y in ((-4.6, -1), (4.6, -1), (4.6, 7.4), (-4.6, 7.4))]  # wider than its arch: from the side nobody looks past it
        turn_to(props[chunk(z1)], q, (0, 0, 1), "planks", (.36, .16, .10), UPV)
        glow(m.P(c, g0 + 7.4, .5), 1.4), lantern(m.P(c - 4.2, g0 + 4.2, .1), (0, 0, 1), 12)
    m.wall(-43.6, -43, rim(cx(z1) - 43.3, z1) - 1.6, yb_, 0, 1), m.wall(-13, -11.0, rim(cx(z1) - 12, z1) - 1.6, yb_, 0, 1)
    m.course(-43.8, -11.4, yb_(0) - .1, 0, 1, .4, .3, 0, long=1.7)
    e = [m.P(a, b, .05) for a, b in ((-43.6, yb_(0) - 11), (-11.4, yb_(0) - 11), (-11.4, yb_(0)), (-43.6, yb_(0)))]
    turn_to(walls[chunk(z1)], e, (0, 0, 1), "stone")
    # the roof over the bays: iron trusses, planks, snow
    A = np.linspace(0, L, 7)
    for k, a in enumerate(A):
        g = props[chunk(z0 + min(a, L - .1))]
        for u0, u1 in ((-11.0, 9.0), (10.2, 19.6)):
            P = lambda q, h: np.array([cx(z0 + a) + q, top(a) + h, z0 + a])
            if 0 < k < len(A) - 1:
                n = 6 if u1 - u0 > 15 else 4
                bar(g, P(u0, .85), P(u1, .85), .22, .26, "siding", FE_), bar(g, P(u0, .05), P(u1, .05), .20, .20, "siding", FE_)
                for j in range(n):
                    p, q = u0 + (u1 - u0) * j / n, u0 + (u1 - u0) * (j + 1) / n
                    strap(g, P(p, .05 if j % 2 else .85), P(q, .85 if j % 2 else .05), .14, (0, 0, 1), FE_)
                if k % 2:  # both bays: without a lamp of its own the snow at the second one's exit is black
                    h = P((u0 + u1) / 2, -.55)
                    g.lathe([(.52, 0), (.36, .24), (.10, .36), (.04, .60)], h, 10, "steel", FE_)
                    glow(h - [0, .05, 0], 1.4)
                    LAMPS.append([*h.round(2).tolist(), 24, 24, 2])
    for a, b in zip(A[:-1], A[1:]):
        for u0, u1 in ((-11.2, 9.2), (10.0, 19.8)):
            q = [np.array([cx(z0 + w) + u, top(w) + 1.02, z0 + w]) for w, u in ((a, u0), (b, u0), (b, u1), (a, u1))]
            turn_to(props[chunk(z0 + a)], q, (0, -1, 0), "planks", (.36, .25, .18), (1, 0, 0))
    uu = np.linspace(-11.5, 21.0, 15)
    aa = np.linspace(-.5, L + .5, 14)
    snow = np.array([[[cx(z0 + a) + u, top(a) + 1.65 + .16 * float(noise(u, a, 6, 86)) - (.35 if a in (aa[0], aa[-1]) or u == uu[-1] else 0), z0 + a] for u in uu] for a in aa])
    for row in snow:  # its left edge lies tucked under the crest of the ramp's snow: no slot between the two
        z = min(max(row[0][2], d["z0"]), d["z1"])
        row[0][:2] = cx(z) + float(d["u"](z)) + d["w"] + .25, float(d["y"](z)) + .62 * float(vc.S.deck_bank(d, 1.0, z)) - .10
    drift(snow)
    # the same shape, solid, led on under the ramp's own solid
    hold = np.concatenate([snow[:, :1] - [1.3, .4, 0], snow], 1)
    for i in range(len(hold) - 1):
        w = walls[chunk(float(hold[i, 0, 2]))]
        for j in range(hold.shape[1] - 1):
            turn_to(w, [hold[i, j], hold[i + 1, j], hold[i + 1, j + 1], hold[i, j + 1]], (0, 1, 0), "stone")
    # her sisters look out of their bays
    for z, u, t, trim in ((z0 + 1.5, 15.8, (.12, .10, .09), (.62, .42, .08)),):
        p = X3(z, u, .30)
        fz = unit([cx(z - 14) - cx(z), rim(p[0], z) - rim(p[0], z + 13), -13.0])
        stand(lambda w: rt.engine(w, body=t, trim=trim, at=0), p, axes(fz), only_above=False)
        track(p + fz * 4, p - fz * 22, seed=35)
        STANDS.append(dict(kind="express", at=[round(float(q), 3) for q in p + fz * .7], yaw=round(-math.degrees(math.atan2(fz[2], fz[0])), 2), pitch=round(-math.degrees(math.asin(fz[1])), 2), sun=-9))
        walls[chunk(z)].box(p - fz * 6 + UPV * 2.2, (13, 4.4, 2.9), "stone", (1, 1, 1), axes(fz), 0)
    CAVES.append((z0, z1, lambda z: -11.0, 34))
    signpost("name", 3578, -30, 6.4, 3.4, 12)
    water_tower(3604, -44)
    for z, u in ((3640, -46), (3676, 24), (3726, 25), (3764, 14), (3764, -14), (3850, 26)):
        lamp_post(z, u)
    for z, u, yw, kind, k in ((3624, 48, 80, "van", 2), (3866, -43, 96, "tank", 0)):
        tipped(z, u, yw, 4, kind, PAINTS[k])


# ---- the Incline ---------------------------------------------------------------------------------------------------------------
def incline():
    z0, z1, up, half = 4092.0, 4482.0, 13.5, 5.4
    f = lambda z: np.array([cx(z), line_base(z) + up, z])
    legs = [4116, 4152, 4188, 4224, 4256, 4334, 4370, 4406, 4442]
    for z in legs:
        c = f(z)
        y0 = rim(cx(z), z) - 1.4
        tall_pier(c, [1, 0, 0], 1.5, 1.9, y0, y0 + 4.4, grow=.05, step=9, dim=500, touch=True)
        g = props[chunk(z)]
        for s in (-1, 1):
            for e in (-1, 1):
                bar(g, [c[0] + s * .62, y0 + 4.4, z + e * .75], [c[0] + s * .30, c[1] - .5, z + e * .36], .20, .20, "siding", OXIDE)
        n = 4
        P = lambda k, a, e: np.array([c[0] + a * (.62 - .32 * k / n), y0 + 4.4 + (c[1] - 5.0 - y0 + .1) * k / n, z + e * (.75 - .39 * k / n)])
        for k in range(n):
            w = 1 if k % 2 else -1
            for e in (-1, 1):
                strap(g, P(k, -w, e), P(k + 1, w, e), .12, (0, 0, e), OXIDE), strap(g, P(k, e, -w), P(k + 1, e, w), .12, (e, 0, 0), OXIDE)
        for e in (-.36, .36):
            bar(g, [c[0] - half - .7, c[1] - .35, z + e], [c[0] + half + .7, c[1] - .35, z + e], .16, .42, "siding", OXIDE, ends=True)
        for s in (-1, 1):
            strap(g, [c[0], c[1] - 3.2, z], [c[0] + s * half, c[1] - .5, z], .20, (0, 0, 1), OXIDE)
            for e in (-.7, .7):  # sheaves the rope runs on
                q = np.array([c[0] + s * half, c[1] - .20, z + e])
                g.lathe([(.0, -.07), (.26, -.07), (.22, 0), (.26, .07), (0, .07)], q, 10, "steel", IRON, np.array([[0, 1.0, 0], [1, 0, 0], [0, 0, -1]]))
        heap([[c[0] - half - .6, c[1] - .12, z], [c[0] + half + .6, c[1] - .12, z]], (0, 0, 1), .5, .30, int(z), step=1.4)
        drift_foot(np.array([c[0], 0, z]), 2.6, .9, int(z))
        busy.append((c[0], z, 4))
    # the ropes, and a winding house at both ends that swallows the cars
    zz = np.linspace(z0, z1, 40)
    for s in (-1, 1):
        for a, b in zip(zz[:-1], zz[1:]):
            props[chunk(a)].tube([f(a) + [s * half, 0, 0], f(b) + [s * half, 0, 0]], .055, 4, "steel", (.12, .12, .13), cap=False)
    for z, s in ((z0, 1), (z1, -1)):  # s: the way its mouth looks
        c = f(z)
        g0 = min(rim(c[0] + u, z - s * v_) for u in (-8, 0, 8) for v_ in (0, 9))
        y0, y1 = c[1] - 4.6, c[1] + 2.4
        W = half + 2.4
        feet = (-4.65, 1.85) if s > 0 else (.95, W - .5)  # three lines pass here: no leg nearer than 4 m to one of them
        for v_ in (.8, 8.2):  # struts carry the overhang
            for u, e, to in ((feet[0], -1, -W + .8), (feet[1], 1, W - 1.5)) if s > 0 else ((feet[0], -1, -W + 1.8),):
                bar(props[chunk(z)], [c[0] + u + e * .6, y0 - (3.0 if s > 0 else 4.2), z - s * v_], [c[0] + to, y0 - .15, z - s * v_], .30, .30, "siding", OXIDE)
        for u in feet:
            for v_ in (.8, 8.2):
                q = np.array([c[0] + u, 0, z - s * v_])
                tall_pier(q, [1, 0, 0], 1.5, 1.5, rim(q[0], q[2]) - 1.4, y0 + .05, grow=.02, step=12, dim=500, touch=True)
                busy.append((q[0], q[2], 4))
                drift_foot(q, 2.4, .8, int(z + u))
        g = props[chunk(z)]
        P = lambda u, y, v_: np.array([c[0] + u, y, z - s * v_])
        turn_to(g, [P(-W, y0, 0), P(W, y0, 0), P(W, y0, 9), P(-W, y0, 9)], (0, -1, 0), "planks", (.42, .31, .24), (1, 0, 0))
        for e in (-1, 1):
            turn_to(g, [P(e * W, y0, 0), P(e * W, y0, 9), P(e * W, y1, 9), P(e * W, y1, 0)], (e, 0, 0), "planks", (.50, .17, .10), UPV)
            turn_to(g, [P(e * (W - .1), y0, 0), P(e * (W - .1), y0, 9), P(e * (W - .1), y1, 9), P(e * (W - .1), y1, 0)], (-e, 0, 0), "planks", (.10, .07, .06), UPV)
            show(g, [P(e * (W + .05), y0 + 2.6, 3.2), P(e * (W + .05), y0 + 2.6, 5.8), P(e * (W + .05), y0 + 5.0, 5.8), P(e * (W + .05), y0 + 5.0, 3.2)], (e, 0, 0), 0)
        turn_to(g, [P(-W, y0, 9), P(W, y0, 9), P(W, y1, 9), P(-W, y1, 9)], (0, 0, -s), "planks", (.50, .17, .10), UPV)
        turn_to(g, [P(-W, y0, 8.9), P(W, y0, 8.9), P(W, y1, 8.9), P(-W, y1, 8.9)], (0, 0, s), "steel", (.01, .01, .012))
        for e in (-1, 1):  # what comes down the hill sees its back: two windows, corner posts, its name, a lantern
            show(g, [P(e * 4.3 - 1.3, y0 + 2.4, 9.05), P(e * 4.3 + 1.3, y0 + 2.4, 9.05), P(e * 4.3 + 1.3, y0 + 4.8, 9.05), P(e * 4.3 - 1.3, y0 + 4.8, 9.05)], (0, 0, -s), 0)
            bar(g, P(e * W, y0, 9.05), P(e * W, y1, 9.05), .34, .34, "beam", WOOD, (0, 0, 1)), strap(g, P(e * W, y0 + .3, 9.1), P(e * (W - 2.2), y0 + 2.2, 9.1), .22, (0, 0, -s), WOOD)
        bar(g, P(-W, y0 + .1, 9.05), P(W, y0 + .1, 9.05), .34, .34, "beam", WOOD, ends=True), bar(g, P(-W, y1, 9.05), P(W, y1, 9.05), .30, .30, "beam", WOOD, ends=True)
        board("road", P(0, y1 + 1.2, 9.35), (0, 0, -s), 4.6), lantern(P(0, y0 + 3.9, 9.15), (0, 0, -s), 12)
        icicles([P(q, y1 - .6, 10.0) for q in np.linspace(-W - .8, W + .8, 14)], int(z) + 1, 14, long=1.0)
        for lo, hi in ((-W, -half - 1.7), (-half + 1.7, half - 1.7), (half + 1.7, W)):  # the front with two openings
            turn_to(g, [P(lo, y0, 0), P(hi, y0, 0), P(hi, y1, 0), P(lo, y1, 0)], (0, 0, s), "planks", (.50, .17, .10), UPV)
        turn_to(g, [P(-W, y1 - .9, -.02), P(W, y1 - .9, -.02), P(W, y1, -.02), P(-W, y1, -.02)], (0, 0, s), "planks", (.50, .17, .10), UPV)
        for e in (-1, 1):  # the roof
            q = [P(0, y1 + 3.4, -1.0), P(0, y1 + 3.4, 10), P(e * (W + .9), y1 - .5, 10), P(e * (W + .9), y1 - .5, -1.0)]
            turn_to(g, q, (e * .3, -1, 0), "planks", (.36, .25, .18), (0, 0, 1))
            n_ = 7
            drift(np.array([[q[0] + (q[3] - q[0]) * t + (q[1] - q[0]) * k / n_ + UPV * (.42 + .12 * float(noise(k * 3, t * 8, 3, 9)) - (.40 if t in (0.0, 1.0) and t or k in (0, n_) else 0)) for k in range(n_ + 1)] for t in (0.0, .3, .65, 1.0)]))
        for v_, o_ in ((0, s), (9, -s)):
            turn_to(g, [P(-W, y1, v_), P(W, y1, v_), P(0, y1 + 3.3, v_)], (0, 0, o_), "planks", (.50, .17, .10), UPV)
            b_ = v_ + (.1 if v_ == 0 else -.1)  # its inside, seen through the openings
            turn_to(g, [P(-W, y1, b_), P(W, y1, b_), P(0, y1 + 3.3, b_)], (0, 0, -o_), "planks", (.14, .09, .07), UPV)
        bar(g, P(-W - .1, y1 - .02, -.05), P(W + .1, y1 - .02, -.05), .3, .3, "beam", WOOD, ends=True)
        icicles([P(q, y1 - .6, -1.0) for q in np.linspace(-W - .8, W + .8, 14)], int(z), 14, long=1.0)
        board("road", P(0, y1 + 1.2, -.35), (0, 0, s), 4.6)
        for e in (-1, 1):
            lantern(P(e * W * .98, y0 + 3.4, -.15), (0, 0, s), 12)
    pts = [f(z) for z in np.linspace(z0 - 5, z1 + 5, 40)]
    for n, s, v_ in (("Rope_down", 1, 1), ("Rope_up", -1, -1)):
        q = [p + [s * half, 0, 0] for p in pts][::v_]
        L = float(np.linalg.norm(q[-1] - q[0]))
        gap = L / 8  # eight cars on each rope; after one gap the picture repeats
        pitch, yaw, _ = lift(q[0], q[-1])
        per = 3600 / round(3600 * 6.5 / gap)
        TRAINS.append(dict(name=n, kind="cars", at=[round(float(w), 3) for w in q[0]], yaw=round(yaw, 3), pitch=round(pitch, 3), lo=0.0, hi=round(L, 2), travel=round(gap, 3), period=round(per, 6), phase=0.0 if s > 0 else .5, sun=-9, pts=np.round(np.array(q), 3).tolist(), places={}, long=round(L + gap, 2), gap=round(gap, 3)))
    signpost("road", 4080, -30, 5.2, 3.2, 14)
    fence(4140, 4176, 42, 44, 25), fence(4380, 4420, -43, -41, 26)


def cable_cars(full=True):
    """What hangs on the rope: every other one a tub, every other one a small cabin with a lamp. Heads at 0, one gap apart from the end of the line back to its start, one more than fits, so that the row never ends."""
    q = next(t for t in TRAINS if t["kind"] == "cars")
    g = rt.Stock(full)
    pitch = math.radians(q["pitch"])
    # they hang plumb although the rope falls: every car is turned back by the rope's own fall
    c, s = math.cos(pitch), math.sin(pitch)
    n = int(round(q["hi"] / q["gap"])) + 1
    for k in range(n):
        o = rt.Stock(full)
        cab = k % 2 == 0
        o.bar((0, .10, 0), (0, -1.5, .32), .10, .10, "metal", (.3, .3, .32), (0, 0, 1))
        for x in (-.35, .35):
            o.drum([(-.05, 0), (-.05, .17), (.05, .17), (.05, 0)], "z", (x, .15, 0), 8, "metal", (.4, .4, .42))
        if cab:
            t = ((.52, .035, .03), (.10, .24, .30))[k // 2 % 2]
            o.block(-1.35, 1.35, -3.75, -2.85, -.85, .85, "paint", t), o.block(-1.35, 1.35, -1.75, -1.62, -.95, .95, "paint", (.85, .82, .74))
            for x in (-1.30, 1.30):
                for z in (-.80, .80):
                    o.bar((x, -2.85, z), (x, -1.7, z), .10, .10, "wood", (.42, .24, .12), (1, 0, 0))
            for w in (-1, 1):
                p = [(-1.25, -2.85, w * .80), (1.25, -2.85, w * .80), (1.25, -1.75, w * .80), (-1.25, -1.75, w * .80)]
                o.cell(p if w > 0 else [p[1], p[0], p[3], p[2]], (0, 0, w), "lamp")
            rt.snowy(o, -1.4, 1.4, .92, lambda z: -1.60, k, .16, .08, .12)
        else:
            t = (.20, .20, .22)
            for w in (-1, 1):
                o.quad([(-.95, -3.6, w * .5), (.95, -3.6, w * .5), (1.2, -2.35, w * .78), (-1.2, -2.35, w * .78)], (0, -.2, w), "plate", t)
                o.quad([(w * .95, -3.6, -.5), (w * .95, -3.6, .5), (w * 1.2, -2.35, .78), (w * 1.2, -2.35, -.78)], (w, -.2, 0), "plate", t)
                o.bar((w * 1.0, -2.4, 0), (0, -1.45, 0), .07, .07, "metal", (.3, .3, .32), (0, 0, 1))
            o.quad([(-.95, -3.6, -.5), (.95, -3.6, -.5), (.95, -3.6, .5), (-.95, -3.6, .5)], (0, -1, 0), "under", (.5, .5, .5))
            o.quad([(-1.15, -2.45, -.74), (1.15, -2.45, -.74), (1.15, -2.45, .74), (-1.15, -2.45, .74)], (0, 1, 0), "coal", rt.WHITE)
        sg = 1 if q["pitch"] > 0 else -1
        for f, uv, t in zip(o.f, o.uv, o.tint):
            v = np.array([o.v[i] for i in f], float)
            v = np.stack([v[:, 0] * c - v[:, 1] * s, v[:, 0] * s + v[:, 1] * c, v[:, 2]], 1)
            g.face(v + [q["hi"] - k * q["gap"], 0, 0], uv, t)
    g.places, g.long = {}, q["long"]
    return g


def home_at_last(w):
    """The Snowgoose at the end of the way: one saloon short, her lamp gone, snow on her nose."""
    rt.express(w, 2, False)
    rt.snowy(w, -2.3, -1.55, .62, lambda z: 2.78 + math.sqrt(max(.0, 1.0 - z * z)) - .02, 5, .26, .05, .10)
    rt.snowy(w, -1.45, -.62, 1.3, lambda z: 1.30, 6, .30, .06, .10)
    rt.snowy(w, -10.5, -7.2, .60, lambda z: 2.78 + math.sqrt(max(.0, 1.2 - z * z)) - .02, 7, .12, .04, .08)


def hand_lantern(p, yaw=0.0, k=1.9):
    """The driver's lantern: a brass base, glass, a hood, a wire to carry it by. A size larger than life, so that it is seen in passing."""
    p, g, R = np.asarray(p, float), props[chunk(p[2])], rot_y(yaw)
    brass = (.95, .66, .24)
    g.lathe([(.16 * k, 0), (.17 * k, .04 * k), (.13 * k, .10 * k), (.10 * k, .12 * k)], p, 12, "steel", brass)
    a = np.arange(9) / 8 * 2 * math.pi
    lo, hi = [[p + np.array([math.cos(q) * r * k, y * k, math.sin(q) * r * k]) for q in a] for r, y in ((.10, .12), (.10, .32))]
    for j in range(8):
        shine(g, [lo[j], lo[j + 1], hi[j + 1], hi[j]], (lo[j] + lo[j + 1]) / 2 - p - [0, .12 * k, 0], (1.0, .80, .48))
    g.lathe([(.13 * k, .32 * k), (.12 * k, .37 * k), (.06 * k, .44 * k), (.05 * k, .48 * k), (0, .49 * k)], p, 12, "steel", brass)
    g.tube([p + R @ np.array([math.cos(q) * .19 * k, (.30 + math.sin(q) * .30) * k, 0]) for q in np.linspace(-.3, math.pi + .3, 9)], .012 * k, 4, "steel", IRON, cap=False)
    glow(p + [0, .22 * k, 0], 1.3)
    LAMPS.append([*(p + [0, .5 * k, 0]).round(2).tolist(), 10, 12, 2])


def mug(p, yaw=0.0, k=2.0):
    p, g = np.asarray(p, float), props[chunk(np.asarray(p, float)[2])]
    g.lathe([(.045 * k, 0), (.05 * k, .01 * k), (.052 * k, .10 * k), (.047 * k, .10 * k), (.045 * k, .085 * k), (0, .085 * k)], p, 12, "steel", (.75, .16, .12))
    g.tube([p + rot_y(yaw) @ np.array([(.05 + math.sin(q) * .035) * k, (.055 + math.cos(q) * .03) * k, 0]) for q in np.linspace(0, math.pi, 6)], .008 * k, 4, "steel", (.75, .16, .12), cap=False)


def crate(p, yaw, size=(.9, .7, .7)):
    p = np.asarray(p, float)
    props[chunk(p[2])].box(p + [0, size[1] / 2, 0], size, "planks", (.58, .36, .20), rot_y(yaw), .03)
    return p + [0, size[1], 0]


def tale(nose):
    """What tells the story without a word: her driver's mug and lantern on the platform at the top, the empty rails she ran off on, her lamp in the furrow, and the lantern beside her at the end."""
    c, z = cx(43.4), 43.4  # on the platform behind the start
    y = rim(c - 24.5, z - 2.3) + 1.60
    t = crate([c - 14.2, y + .16, z + 1.0], 14)
    mug(t + [.18, 0, -.12], 200), hand_lantern(t + [-.20, 0, .05], 30)
    p, r_ = X3(3292, 13.5, .22), rot_y(118) @ frame([.35, 1, .2])
    def lost(w):
        rt.headlamp(w, [0, 0, 0])
    stand(lost, p + [0, .22, 0], r_, only_above=False)
    glow(p + [0, .3, 0], 1.0)
    drift_foot(p, 1.1, .30, 91)
    q = np.array([nose[0] - 3.4, rim(x0 - 18.6, nose[2] + 3.0) + 1.17, nose[2] + 3.0])
    t = crate(q, -12)
    mug(t + [.16, 0, .14], 40), hand_lantern(t + [-.18, 0, -.05], 10)


BOWS = []  # what the rotary plough throws: from, to, how high
