"""What the wild tracks share: the torn walls of an abyss, ridden slabs, straight-running trains, lamps. Run by their *_dress.py after slope_caves.py, in slope_build.py's own names."""
LAMP_UV = (.2535, .8765)  # a spot of plain warm light on the trim sheet: the corner of the second picture
MOVERS, LAMPS, MOVING = [], [], {}  # movers.json, lamps only for the bake (x, y, z, strength (a tenth of it reaches the bake), reach, 0 ice 1 lava 2 lantern), geometry of what moves


def X3(z, u, up=0.0):
    """A place over the snow's edge, not over the bottom of a crack."""
    x = float(vc.centre(z)) + u
    return np.array([x, float(vc.rim(x, z)) + up, float(z)])


def lamp(z, u, up, strength=30, reach=45, kind=0):
    LAMPS.append([*X3(z, u, up).round(2).tolist(), strength, reach, kind])


def walk(c, n):
    """Both edges of a crack as lines of points on the snow, found where the ground really falls."""
    near, far = [], []
    if "path" in c:
        zz = np.linspace(c["z0"] + 1.5, c["z1"] - 1.5, n)
        for z in zz:
            m = float(c["u"](z))
            u = m + np.arange(-c["half"] * 1.6, c["half"] * 1.6, .25)
            gone = vc.pit(float(vc.centre(z)) + u, np.full(len(u), z)) > 1.5
            if gone.any():
                near.append(X3(z, float(u[gone][0]) - .2)), far.append(X3(z, float(u[gone][-1]) + .2))
    else:
        for u in np.linspace(c["a"] + .8, c["b"] - .8, n):
            zz = np.arange(c["z"] - 45, c["z"] + c["w"] + 50, .25)
            gone = vc.pit(vc.centre(zz) + u, zz) > 1.5
            if gone.any():
                near.append(X3(float(zz[gone][0]) - .2, u)), far.append(X3(float(zz[gone][-1]) + .2, u))
    return near, far


def abyss(c, ice=1.0, deep=34.0, seed=0, step=2.6):
    """Dresses the two walls of a crack in broken ice or rock: ledges at the top, smooth and dark further down. The ground's own colour turns black below it."""
    n = max(6, int(((c["z1"] - c["z0"]) if "path" in c else (c["b"] - c["a"])) / step))
    near, far = walk(c, n)
    for k in range(len(near) - 1):  # the end of the light: a black floor nobody ever reaches
        if np.linalg.norm((near[k + 1] - near[k])[[0, 2]]) < step * 4:
            q = [near[k], near[k + 1], far[k + 1], far[k]]
            mid = np.mean(q, 0) * [1, 0, 1]
            turn_to(props[chunk(near[k][2])], [mid + (p * [1, 0, 1] - mid) * 1.08 + [0, p[1] - deep + 1.5, 0] for p in q], (0, 1, 0), "steel", (.0, .0, .0))
    for side, (line, other) in enumerate(((near, far), (far, near))):
        run = [[]]
        for k, (p, q) in enumerate(zip(line, other)):  # a bridge of snow splits the wall
            if run[-1] and np.linalg.norm((p - run[-1][-1][0])[[0, 2]]) > step * 4:
                run.append([])
            run[-1].append((p, q))
        for r in run:
            if len(r) < 3:
                continue
            P, Q = np.array([a for a, _ in r]), np.array([b for _, b in r])
            into = (Q - P) * [1, 0, 1]
            wide = np.linalg.norm(into, axis=1, keepdims=True)
            into = into / (wide + 1e-6)
            rows = np.array([.0, 1.2, 3.0, 5.5, 9.0, 14.0, 21.0, deep])
            t = np.arange(len(r)) * step
            S_ = np.zeros((len(rows), len(r), 3))
            for i, y in enumerate(rows):
                out = .25 + (.9 * noise(t, t * 0 + y, 5.5, seed + side) + .5 * noise(t, t * 0 + y * 1.7, 2.6, seed + 3 + side)) * min(1, y / 2.5) + (.55 if i in (2, 4) else 0) * smooth(1, 4, y)
                out = np.minimum(np.maximum(out, .12), wide[:, 0] * .30)
                S_[i] = P + into * out[:, None] - [0, y - (.05 if i == 0 else 0), 0]
            v, f = sheet(S_)
            f = toward(v, f, lambda m, P=P, into=into: into[np.argmin(((m[:, None, [0, 2]] - P[None, :, [0, 2]]) ** 2).sum(-1), 1)])
            stone(v, f, ice, np.repeat(np.clip(.75 - rows / 26, 0, 1), len(r)), hard=False, angle=38)


def slab(d, thick=1.4, strip="snow", side="stone", tint=(1, 1, 1), edge=(1, 1, 1), step=4.0, solid_too=True, under=None):
    """The body of a ridden deck, from its own path: top, flanks and belly, and the same for the board to stand on."""
    zz = np.arange(d["z0"], d["z1"] + step * .5, step)
    zz[-1] = d["z1"]
    e = lambda z, q: np.array([float(vc.centre(z)) + float(d["u"](z)) + q * d["w"], float(d["y"](z)) - d.get("crown", 0) * q * q + float(vc.S.deck_bank(d, q, z)), z])
    e0 = lambda z, q: e(z, q) - [0, float(vc.S.deck_bank(d, q, z)), 0]  # flanks and belly know nothing of the drifts on top
    k = 2.2 / d["w"]
    cols = (-1, -.5, 0, .5, 1) if d.get("crown") else (-1, -1 + k * .5, -1 + k, 1 - k, 1 - k * .5, 1) if d.get("bank") else (-1, 1)
    for a, b in zip(zz[:-1], zz[1:]):
        g, w = props[chunk(a)], walls[chunk(a)]
        for q0, q1 in zip(cols[:-1], cols[1:]):
            top = [e(a, q0), e(b, q0), e(b, q1), e(a, q1)]
            turn_to(g, top, (0, 1, 0), strip, tint, top[1] - top[0])
            if solid_too:
                turn_to(w, top, (0, 1, 0), "stone")
        for q in (-1, 1):
            f = [e(a, q), e(b, q), e0(b, q) - [0, thick, 0], e0(a, q) - [0, thick, 0]]
            turn_to(g, f, (q, 0, 0), side, edge, f[1] - f[0])
            if solid_too:
                turn_to(w, f, (q, 0, 0), "stone")
        bot = [e0(a, -1) - [0, thick, 0], e0(b, -1) - [0, thick, 0], e0(b, 1) - [0, thick, 0], e0(a, 1) - [0, thick, 0]]
        turn_to(g, bot, (0, -1, 0), under or side, tuple(np.array(edge) * .6), bot[1] - bot[0])
    for z, s in ((zz[0], -1), (zz[-1], 1)):
        f = [e0(z, -1), e0(z, 1), e0(z, 1) - [0, thick, 0], e0(z, -1) - [0, thick, 0]]
        turn_to(props[chunk(z)], f, (0, 0, s), side, edge)


def turn_to(g, q, out, strip, tint=(1, 1, 1), along=None, off=(0, 0)):
    """A flat face that looks the wanted way."""
    q = np.asarray(q, float)
    n = np.cross(q[1] - q[0], q[2] - q[0]) + (np.cross(q[2] - q[0], q[3] - q[0]) if len(q) > 3 else 0)
    if np.linalg.norm(n) > 1e-6:
        g.poly(q if n @ np.asarray(out, float) > 0 else q[::-1], strip, tint, along, off)


def show(g, q, out, cell, tint=(1, 1, 1)):
    """One of the trim sheet's pictures (0 lit window, 1 dark window), looking the wanted way. Corners: low left, low right, top right, top left."""
    q = np.asarray(q, float)
    n = np.cross(q[1] - q[0], q[2] - q[0])
    g.picture(q if n @ np.asarray(out, float) > 0 else [q[1], q[0], q[3], q[2]], cell, tint, flip=True)


def shine(g, q, out, tint=(1.0, .92, .78)):
    """A flat lamp: it glows by itself."""
    q = np.asarray(q, float)
    n = np.cross(q[1] - q[0], q[2] - q[0])
    q = q if n @ np.asarray(out, float) > 0 else q[::-1]
    g.face(q, [(LAMP_UV[0] + .006 * a, LAMP_UV[1] + .003 * b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], tint)


def tube_hall(road_, z0, z1, w, h, ring=5.0, lining="roof", low=(.86, .92, .95), high=(.62, .66, .70), ribs=(.80, .22, .12), mouth="roof", lampy=True, sign=True):
    """A lined tunnel under the snow, ribs, two lines of light, a frame of concrete at both ends."""
    zz = np.linspace(z0, z1, int((z1 - z0) / ring) + 1)
    a = np.linspace(-.10, 1.10, 15) * np.pi
    flo = np.array([gy(float(vc.centre(z) + road_["u"](z)), z) for z in zz])
    flo = np.convolve(np.pad(flo, 2, "edge"), np.ones(5) / 5, "valid")
    pt = lambda i, t, r=0.0: np.array([float(vc.centre(zz[i]) + road_["u"](zz[i])) - math.cos(t) * (w + r), flo[i] + math.sin(t) * (h + r), zz[i]])
    for i in range(len(zz) - 1):
        g, s = props[chunk(zz[i])], walls[chunk(zz[i])]
        c = (pt(i, 0) + pt(i, np.pi) + pt(i + 1, 0) + pt(i + 1, np.pi)) / 4 + [0, 2, 0]
        for k in range(len(a) - 1):
            q = [pt(i, a[k]), pt(i + 1, a[k]), pt(i + 1, a[k + 1]), pt(i, a[k + 1])]
            m = np.mean(q, 0)
            turn_to(g, q, (c - m) * [1, 1, 0], lining, low if k in (0, 1, 2, 11, 12, 13) else high, q[1] - q[0])
            turn_to(s, q, (c - m) * [1, 1, 0], "stone")
            o = [pt(i, a[k], 1.4), pt(i + 1, a[k], 1.4), pt(i + 1, a[k + 1], 1.4), pt(i, a[k + 1], 1.4)]
            if np.mean(o, 0)[1] > gy(m[0], m[2]) - 1:
                turn_to(g, o, (m - c) * [1, 1, 0], "snow", (1, 1, 1), o[1] - o[0])
        if i % 2 == 0:
            for k in range(1, len(a) - 2):
                g.beam(pt(i, a[k], -.12), pt(i, a[k + 1], -.12), .7, .35, "steel", ribs if i % 4 else (.42, .43, .47), up=(0, 0, 1), bevel=0)
        for t in (.30, .70) if lampy else ():
            q = [pt(i, (t - .012) * np.pi, -.1), pt(i + 1, (t - .012) * np.pi, -.1), pt(i + 1, (t + .012) * np.pi, -.1), pt(i, (t + .012) * np.pi, -.1)]
            q = [q[0] * .85 + q[1] * .15, q[1] * .85 + q[0] * .15, q[2] * .85 + q[3] * .15, q[3] * .85 + q[2] * .15]
            shine(g, q, c - np.mean(q, 0))
        if i % 4 == 0:
            LAMPS.append([*(pt(i, .5 * np.pi) - [0, 3.0, 0]).round(2).tolist(), 16, 28, 2])
    for i, s in ((0, -1), (len(zz) - 1, 1)):
        g = props[chunk(zz[i])]
        for k in range(len(a) - 1):
            g.beam(pt(i, a[k], .6), pt(i, a[k + 1], .6), 1.8, 2.2, mouth, (.92, .92, .95), up=(0, 0, 1), bevel=0)
        if not sign:
            continue
        c = pt(i, .5 * np.pi, 3.0) + [0, 0, s * .9]
        for q in (-1, 1):
            turn_to(g, [c + [-3.4, -1.0, q * .25], c + [3.4, -1.0, q * .25], c + [3.4, 1.0, q * .25], c + [-3.4, 1.0, q * .25]], (0, 0, q), "steel", (.05, .30, .62))
            for e_ in (-2.2, 0, 2.2):  # the line's sign: three bright bars
                shine(g, [c + [e_ - .7, -.35, q * .3], c + [e_ + .7, -.35, q * .3], c + [e_ + .7, .35, q * .3], c + [e_ - .7, .35, q * .3]], (0, 0, q))
    CAVES.append((z0, z1, road_["u"], w + 2))


def runs(name, geo, at, yaw, lo, hi, long, period, gap=30.0, pitch=0.0):
    """Something that drives along its own x axis from lo to hi, again and again. `long`: its own length; its head is at x = 0, the rest behind. pitch: degrees its track falls."""
    MOVING[name] = geo
    MOVERS.append(dict(name=name, at=[round(float(q), 3) for q in at], yaw=round(float(yaw), 3), travel=round(hi - lo + long + gap, 2), lo=round(lo, 2), hi=round(hi, 2), period=period, pitch=round(float(pitch), 3)))


def movers():
    """The meshes that move, one for each entry of MOVERS."""
    out = []
    for k, m in enumerate(MOVERS):
        g = MOVING[m["name"]]
        for x in (m["lo"], m["hi"]):  # specks at both ends: they tell the headset how far it goes
            g.face([(x, 1, 0), (x, 1.02, 0), (x, 1, .02)], [(.5, .8)] * 3, (0, 0, 0))
        o = geo_object(m["name"], g, "Props")
        me = o.data
        me.uv_layers.new(name="Light")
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


def done():
    """Last line of a dress: writes what Unity reads beside the meshes."""
    (OUT / "movers.json").write_text(json.dumps(MOVERS), encoding="utf-8")
    (OUT / "lamps.json").write_text(json.dumps([[*l[:3], round(l[3] * (.075 if l[5] == 2 else .10), 2), *l[4:]] for l in LAMPS]), encoding="utf-8")
    if not MOVERS:
        globals().pop("movers", None)


def span(d, belly=5.0, ice=1.0, thin=1.3, step=3.0, seed=0):
    """A natural bridge under a ridden deck: a snowed-over top, and below it a rough arch that is thick at both ends and thin in the middle."""
    slab(d, .25, step=step)
    zz = np.linspace(d["z0"] - 5, d["z1"] + 5, int((d["z1"] - d["z0"] + 10) / step) + 1)
    in_ = np.clip(zz, d["z0"], d["z1"])
    t = np.linspace(-1, 1, 11)
    rows = np.zeros((len(zz), len(t), 3))
    for i, (z, q) in enumerate(zip(zz, in_)):
        k = abs(2 * (q - d["z0"]) / (d["z1"] - d["z0"]) - 1)
        deep = thin + belly * k ** 2.2
        w = d["w"] + .5
        y = float(d["y"](q)) - .22 - d.get("crown", 0) - (1.4 if z != q else 0)
        bend = w * t * (1 + .10 * noise(t * 9, t * 0 + z, 6, seed))
        rows[i] = np.stack([float(vc.centre(z)) + float(d["u"](q)) + bend, y - deep * np.sqrt(np.clip(1 - t ** 2, 0, 1)) * (1 + .22 * noise(t * 7, t * 0 + z, 5, seed + 1)), np.full(len(t), z)], 1)
    v, f = sheet(rows)
    f = toward(v, f, lambda c: np.tile([0, -1.0, 0], (len(c), 1)))
    stone(v, f, ice, np.repeat(.5 + .3 * noise(zz, zz * 0, 9, seed), len(t)), hard=True, angle=40)


def ice_edge(r, wide=.55, seed=0):
    """A rail of ice: the crest of a frozen drift that stands under it."""
    p = np.asarray(r["points"], float)
    d = np.gradient(p, axis=0) * [1, 0, 1]
    side = np.stack([d[:, 2], d[:, 0] * 0, -d[:, 0]], 1) / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-9)
    prof = [(-1, 1.0), (-.62, .55), (-.3, .16), (-.12, .02), (.12, .02), (.3, .16), (.62, .55), (1, 1.0)]
    P = np.zeros((len(p), len(prof), 3))
    for i, q in enumerate(p):
        up = max(.4, q[1] - float(vc.rim(q[0], q[2])))
        for j, (a, b) in enumerate(prof):
            P[i, j] = q + side[i] * a * (wide + up * .55) * (1 + .15 * float(noise(q[2], a * 9.0, 4, seed))) - [0, b * (up + .5), 0]
    v, f = sheet(P)
    stone(v, toward(v, f, UP), 1.0, np.tile([.2, .4, .7, .95, .95, .7, .4, .2], len(p)), hard=False, angle=40)


def depth_light(c, count=26, seed=0, water=1.0):
    """Threads of cold light in the walls of a crack, so that its depth can be read before it turns black."""
    near, far = walk(c, 60)
    g = np.random.default_rng(seed + 5)
    for _ in range(count):
        k = int(g.integers(3, len(near) - 4))
        a, b = (near, far) if g.random() < .5 else (far, near)
        into = (b[k] - a[k]) * [1, 0, 1]
        w = np.linalg.norm(into)
        if w < 5:
            continue
        into, y = into / w, -g.uniform(3, 9)
        p = []
        for s in range(7):
            j = int(np.clip(k + s - 3, 0, len(near) - 1))
            if np.linalg.norm((a[j] - a[k])[[0, 2]]) > 14:
                break
            p.append(a[j] + into * min(2.2, w * .32) + [0, y, 0])
            y -= g.uniform(-.6, 3.4)
        if len(p) < 4:
            continue
        p = np.array(p) + g.normal(0, .12, (len(p), 3))
        e = np.array([-1.0, 0, 1])
        h = g.uniform(.10, .26) * np.sin(np.pi * np.linspace(.06, .94, len(p)))
        flow(p[:, None] + np.array([0, 1.0, 0]) * (e * h[:, None])[..., None], np.arange(len(p)) * 1.0, e, np.abs(e), .3, water, want=lambda q, i=into: np.tile(i, (len(q), 1)))
