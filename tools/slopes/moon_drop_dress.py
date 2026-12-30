"""Moon Drop, everything that stands on it. This file: the tools of the trade (glass, light, crystals, domes), the hut under glass, craters and crevasses. The ship, the mass driver, the hill and the base have files of their own.
Run by moon_drop_build.py inside the builder's own names. Strips under 0 (hull, inner, conc, machine, foil, crate) are the lower half of this mountain's sheet."""
exec(compile((ROOT / "tools/slope_caves.py").read_text(encoding="utf-8"), "slope_caves.py", "exec"))
exec(compile((ROOT / "tools/slopes/wild_kit.py").read_text(encoding="utf-8"), "wild_kit.py", "exec"))
SR = vc.S
road = {r["id"]: r for r in SR.roads}
deck = {d["id"]: d for d in SR.DECKS}
rail = {r["id"]: np.array(r["points"], float) for r in COURSE["rails"]}
GLOW = {i: [] for i in range(N)}  # quads and triangles that shine: corners, uv, (kind, size), colour
CRYST = {i: [] for i in range(N)}  # crystals: points, faces, colour
r_ = np.random.default_rng(77)
WARM, CYAN, VIOLET, REDL, AMBER, WHITE_ = (1.0, .66, .32), (.22, .85, 1.0), (.62, .38, 1.0), (1.0, .12, .06), (1.0, .55, .08), (.85, .92, 1.0)
GREY, PALE, DARK, ORANGE, SKYB = (.62, .63, .66), (.95, .95, .97), (.24, .25, .28), (.92, .36, .08), (.35, .60, .85)
norm = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-9)
rimy = lambda x, z: float(vc.rim(float(x), float(z)))


# ---- light and glass ---------------------------------------------------------
def quad4(pts, uv, kind, size, col, at=None):
    p = np.asarray(pts, float)
    GLOW[chunk((p[:, 2].mean()) if at is None else at)].append((p, uv, (kind, size), col))


CORNERS = [(-1, -1), (-1, 1), (1, 1), (1, -1)]


def spot(p):
    """Four corners almost in one place, the shader spreads them; Unity throws away what has no area at all."""
    return [np.asarray(p, float) + [a * .01, b * .01, 0] for a, b in CORNERS]


def halo(p, size, col=WARM, how=0.0, seed=None):
    """A soft light that looks at the eye. how: 0 steady, .25 a broken lamp, .5 a beacon, .75 one of a row that chases along (seed: its place in the row, 0 to 1)."""
    s = float(r_.random()) if seed is None else seed
    quad4(spot(p), CORNERS, 0 + min(s, .98), size, (*np.minimum(col, 1), how))


def vapour(p, size, high, col=CYAN, seed=None):
    s = float(r_.random()) if seed is None else seed
    quad4(spot(p), CORNERS, 1 + min(s, .98), size, (*col, high / 60))


def geyser(p, size, speed, col=WHITE_, seed=None):
    s = float(r_.random()) if seed is None else seed
    quad4(spot(p), CORNERS, 2 + min(s, .98), size, (*col, speed / 40))


def glass(tri, col=(.55, .75, .95), body=.10):
    """A pane; it shows on both sides."""
    quad4(tri, [(0, 0)] * len(tri), 3, 1, (*col, body))


def ray(a, b, wa, wb, col, side=None):
    """Light that falls through a hole: two crossed sheets from a to b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = norm(b - a)
    s = norm(np.cross(d, (0, 1, 0) if abs(d[1]) < .95 else (1, 0, 0)))
    for t in (s, np.cross(d, s)):
        quad4([a - t * wa, a + t * wa, b + t * wb, b - t * wb], [(0, -1), (0, 1), (1, 1), (1, -1)], 4, 1, (*col, 1))


def bulb(p, r=.16, col=WARM, glow=1.4, how=0.0, bake=0, reach=20, seed=None, g=None):
    """A lamp: a small lit body and the shine round it."""
    p = np.asarray(p, float)
    g = props[chunk(p[2])] if g is None else g
    c = LIT[2] if col[2] < .5 else LIT[0]
    for k in range(4):
        a, b = k * np.pi / 2, (k + 1) * np.pi / 2
        e = lambda t: p + [math.cos(t) * r, 0, math.sin(t) * r]
        for y in (r * 1.1, -r * 1.1):
            q = np.array([e(a), e(b), p + [0, y, 0]])
            n = np.cross(q[1] - q[0], q[2] - q[0])
            q = q if n @ (q.mean(0) - p) > 0 else q[::-1]
            g.face(q, [c] * 3, tuple(np.minimum(np.array(col) * 1.1, 1)))
    halo(p, glow, col, how, seed)
    if bake:
        LAMPS.append([*p.round(2).tolist(), bake, reach, 2 if col[2] < .5 else 0])


def px(x, y, row):
    """A pixel of the two rows of pictures, as the sheet's own numbers (-1 to 0)."""
    return x / 1024, -(row * 256 + y) / 2048


LIT = {0: px(640, 60, 0), 2: px(896, 60, 0)}  # spots of the sheet that shine by themselves
LAMP_UV = px(890, 60, 0)


def pic(g, q, out, x0, x1, row, tint=(1, 1, 1), flip=False):
    """Part of a row of pictures on a face: corners low left, low right, top right, top left as seen from the front."""
    q = np.asarray(q, float)
    n = np.cross(q[1] - q[0], q[2] - q[0])
    uv = [px(x0 + 2, 254, row), px(x1 - 2, 254, row), px(x1 - 2, 2, row), px(x0 + 2, 2, row)]
    if n @ np.asarray(out, float) > 0:
        g.face(q, uv, tint)
    else:
        g.face(q[::-1], uv[::-1], tint)


def plate_(g, q, out, strip, tint=(1, 1, 1), along=None, scale=1.0, off=(0, 0), both=False):
    q = np.asarray(q, float)
    n = np.cross(q[1] - q[0], q[2] - q[0]) + (np.cross(q[2] - q[0], q[3] - q[0]) if len(q) > 3 else 0)
    if np.linalg.norm(n) < 1e-6:
        return
    f = q if n @ np.asarray(out, float) > 0 else q[::-1]
    g.poly(f, strip, tint, along, off, scale)
    if both:
        m = np.asarray(f)[::-1] - norm(np.cross(f[1] - f[0], f[2] - f[0])) * .05  # a hand's breadth behind: two faces in one place would shade each other black
        g.poly(m, strip, tuple(np.array(tint) * .7), along, off, scale)


def ring_beam(g, c, R, r, wide, deep, sides=16, a0=0.0, a1=2 * np.pi, strip="machine", tint=(1, 1, 1), scale=1.0):
    """A square-cut ring (or part of one) in the plane of R's x and y; deep along R's z."""
    a = np.linspace(a0, a1, sides + 1)
    e = lambda t, q, z: np.asarray(c, float) + R @ np.array([math.cos(t) * q, math.sin(t) * q, z])
    for k in range(sides):
        s, t = a[k], a[k + 1]
        m = R @ np.array([math.cos((s + t) / 2), math.sin((s + t) / 2), 0])
        for q, o in ((r + wide / 2, m), (r - wide / 2, -m)):
            plate_(g, [e(s, q, -deep / 2), e(t, q, -deep / 2), e(t, q, deep / 2), e(s, q, deep / 2)], o, strip, tint, m * 0 + e(t, q, 0) - e(s, q, 0), scale, (k * .21, 0))
        for z in (-1, 1):
            plate_(g, [e(s, r - wide / 2, z * deep / 2), e(t, r - wide / 2, z * deep / 2), e(t, r + wide / 2, z * deep / 2), e(s, r + wide / 2, z * deep / 2)], R[:, 2] * z, "steel" if strip == "machine" else strip, tuple(np.array(tint) * .8), e(t, r, 0) - e(s, r, 0), scale)
    if a1 - a0 < 6.2:
        for t in (a0, a1):
            plate_(g, [e(t, r - wide / 2, -deep / 2), e(t, r + wide / 2, -deep / 2), e(t, r + wide / 2, deep / 2), e(t, r - wide / 2, deep / 2)], R @ np.array([-math.sin(t), math.cos(t), 0]) * (1 if t == a1 else -1), "steel", tint)


def truss(g, a, b, w=.8, bars=None, tint=PALE, r=.06, up=(0, 1, 0), n=None):
    """A lattice girder of three chords."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    M = frame(b - a, up)
    n = n or max(2, int(np.linalg.norm(b - a) / (w * 1.5)))
    off = [M[:, 0] * w / 2 - M[:, 1] * w * .29, -M[:, 0] * w / 2 - M[:, 1] * w * .29, M[:, 1] * w * .58]
    for o in off:
        g.tube([a + o, b + o], r, 4, "steel", tint, cap=False)
    for k in range(n):
        p, q = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
        for j in range(3):
            g.tube([p + off[j], q + off[(j + 1) % 3]] if k % 2 else [p + off[(j + 1) % 3], q + off[j]], r * .6, 3, "steel", tint, cap=False)


# ---- a dome of glass -----------------------------------------------------------
def ico(n):
    t = (1 + 5 ** .5) / 2
    v = [norm(q) for q in ((-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1))]
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    M = frame(v[0])[:, [0, 2, 1]]  # a corner straight up
    v = [q @ M for q in v]
    for _ in range(n):
        mid, new = {}, []

        def m(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid:
                v.append(norm(v[a] + v[b]))
                mid[k] = len(v) - 1
            return mid[k]
        for a, b, c in f:
            x, y, z = m(a, b), m(b, c), m(c, a)
            new += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
        f = new
    return np.array(v), f


def dome(c, R, fine=2, low=-.05, gate=None, frame_=PALE, tint=(.55, .75, .95), body=.05, bar=.11, ground=True, solid_=True):
    """A geodesic dome. gate: (direction in degrees from +z to the right, half its width, height) of an opening. It stands on a ring of baked ground."""
    c = np.asarray(c, float)
    V, F = ico(fine)
    P = c + V * R
    open_ = np.zeros(len(P), bool)
    if gate:
        a = math.radians(gate[0])
        fwd, rt = np.array([math.sin(a), 0, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)])
        d = P - c
        open_ = (d @ fwd > 0) & (np.abs(d @ rt) < gate[1]) & (d[:, 1] < gate[2])
    keep = [f for f in F if min(V[k][1] for k in f) > low - .25 and max(V[k][1] for k in f) > low and not any(open_[k] for k in f)]
    P = np.where((V[:, 1] < low + .02)[:, None], np.stack([P[:, 0], np.full(len(P), c[1] + low * R), P[:, 2]], 1), P)
    edges = {(min(a, b), max(a, b)) for f in keep for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0]))}
    for a, b in edges:
        m = (P[a] + P[b]) / 2
        props[chunk(m[2])].tube([P[a], P[b]], bar, 4, "steel", frame_, cap=False)
    for k in {k for e in edges for k in e}:
        o = norm(P[k] - c)
        props[chunk(P[k][2])].lathe([(bar * 2.3, -bar), (bar * 2.0, bar * 1.6), (0, bar * 1.9)], P[k], 6, "steel", frame_, frame(np.cross(o, (0, 0, 1)) if abs(o[2]) < .9 else (1, 0, 0), o))
    for f in keep:
        glass([P[k] for k in f], tint, body)
    if ground:
        n = 40
        rr = math.sqrt(max(0, 1 - low * low)) * R
        for k in range(n):
            a, b = k / n * 2 * np.pi, (k + 1) / n * 2 * np.pi
            am = (a + b) / 2
            if gate and abs((math.degrees(am) - gate[0] + 180) % 360 - 180) < math.degrees(gate[1] / R) + 2:
                continue
            e = lambda t, q, y: np.array([c[0] + math.sin(t) * q, y, c[2] + math.cos(t) * q])
            top = c[1] + low * R + .25
            foot = min(rimy(*e(t, rr + .9, 0)[[0, 2]]) for t in (a, b)) - 1.2
            g, o = props[chunk(e(am, rr, 0)[2])], np.array([math.sin(am), 0, math.cos(am)])
            plate_(g, [e(a, rr + .8, foot), e(b, rr + .8, foot), e(b, rr + .8, top), e(a, rr + .8, top)], o, "conc", PALE)
            plate_(g, [e(a, rr - .7, foot), e(b, rr - .7, foot), e(b, rr - .7, top), e(a, rr - .7, top)], -o, "conc", PALE)
            plate_(g, [e(a, rr - .7, top), e(b, rr - .7, top), e(b, rr + .8, top), e(a, rr + .8, top)], (0, 1, 0), "conc", PALE)
            if solid_:
                q = [e(a, rr, foot), e(b, rr, foot), e(b, rr, top + 7), e(a, rr, top + 7)]
                walls[chunk(q[0][2])].poly(q, "stone"), walls[chunk(q[0][2])].poly(q[::-1], "stone")
    busy.append((c[0], c[2], R + 3))


# ---- small alpine things ---------------------------------------------------------
def spruce(p, h, seed=0, lamps=0):
    """A young spruce in a dome: ragged tiers of twigs with snow on them."""
    g, r = props[chunk(p[2])], np.random.default_rng(seed)
    p = np.asarray(p, float)
    g.tube([p - [0, .3, 0], p + [0, h * .5, 0]], [h * .028, h * .015], 5, "beam", (.5, .38, .3), cap=False)
    tiers, n = max(5, int(h * 1.15)), 9
    for k in range(tiers):
        t = k / tiers
        y0, rad = h * (.10 + .80 * t), h * .235 * (1 - t) ** .85 + .12
        tip = p + [0, y0 + h * .82 / tiers * 1.9 + .1, 0]
        a = (np.arange(n) + r.random()) / n * 2 * np.pi
        rr = rad * (1 + .16 * r.uniform(-1, 1, n))
        out = [p + [math.cos(q) * s, y0 - rad * .22 - .10 * r.random(), math.sin(q) * s] for q, s in zip(a, rr)]
        inn = [p + [math.cos(q + np.pi / n) * s * .62, y0 + rad * .06, math.sin(q + np.pi / n) * s * .62] for q, s in zip(a, rr)]
        for j in range(n):
            for tri, tone in (([out[j], tip, inn[j]], 0), ([inn[j], tip, out[(j + 1) % n]], 1)):
                q = np.array(tri)
                w = q.mean(0) - p
                snow = (j * 3 + k * 5 + tone) % 7 < 3
                plate_(g, q, w * [1, 0, 1] + [0, 1, 0], "snow" if snow else "planks", (.93, .96, 1) if snow else (.10 + .04 * tone, .24 + .05 * tone, .13), scale=.5)
    if lamps:
        for k in range(lamps):
            t = (k + .5) / lamps
            a = k * 2.4
            s = h * .24 * (1 - t) + .15
            bulb(p + [math.cos(a) * s, h * (.12 + .8 * t), math.sin(a) * s], .07, (WARM, REDL, CYAN)[k % 3] if k % 2 else WARM, .55, g=g)


def flower_box(p, yaw, L=2.4, seed=0):
    """Geraniums, red and pink, as on every balcony at home."""
    g, r, R = props[chunk(p[2])], np.random.default_rng(seed), rot_y(yaw)
    p = np.asarray(p, float)
    g.box(p + [0, .2, 0], (L, .40, .46), "planks", (.70, .46, .30), R, .03, seed)
    for k in range(int(L * 7)):
        q = p + R @ np.array([r.uniform(-L / 2 + .1, L / 2 - .1), .42 + r.uniform(0, .10), r.uniform(-.18, .22)])
        s = r.uniform(.13, .22)
        leaf = k % 3 == 0
        col = (.13, .38, .12) if leaf else ((.90, .08, .10), (1.0, .28, .45), (.98, .92, .92))[k % 3 if k % 5 else 2]
        for j in range(4):
            a, b = j * np.pi / 2 + k, (j + 1) * np.pi / 2 + k
            plate_(g, [q + [math.cos(a) * s, -.03, math.sin(a) * s], q + [math.cos(b) * s, -.03, math.sin(b) * s], q + [0, s * .9, 0]], (0, 1, 0), "snow", col, scale=.3)


def cowbell(p, s=1.0, R=None, strap=1.0):
    """A big bell of beaten brass on a red strap."""
    g, R = props[chunk(p[2])], np.eye(3) if R is None else R
    p = np.asarray(p, float)
    prof = [(.05, .52), (.30, .50), (.36, .40), (.36, .15), (.45, -.25), (.50, -.42), (.44, -.42), (.36, -.2)]
    g.lathe([(a * s, b * s) for a, b in prof], p, 12, "steel", (.95, .66, .22), R @ np.diag([1.0, 1.0, .74]))
    g.lathe([(0, -.62 * s), (.10 * s, -.56 * s), (.10 * s, -.46 * s), (.03 * s, -.36 * s), (.03 * s, .2 * s)], p, 6, "steel", (.35, .30, .26), R)
    if strap:
        g.box(p + R @ np.array([0, (.5 + strap / 2) * s, 0]), (.30 * s, strap * s, .07 * s), "planks", (.78, .10, .08), R, 0)
        for k in (.25, .5, .75):
            g.lathe([(.07 * s, -.03), (.05 * s, .03), (0, .045)], p + R @ np.array([0, (.5 + strap * k) * s, -.04 * s]), 5, "steel", (.95, .75, .35), R @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.0]]))


LANDS, LANDS_FREE = np.array(json.loads((ROOT / "tools/slopes/moon_drop_lands.json").read_text())), 22.0  # where the test riders came down (output/moon/lands.py)


def boulders(z, u, n, size, spread=9.0, seed=0, clear=10.0):
    """Rocks thrown out of a crater. Never in a way or where somebody lands."""
    r = np.random.default_rng(seed + int(z * 7 + u))
    for k in range(n):
        dz, du = r.normal(0, spread, 2)
        q, v = z + dz, u + du
        s = size * r.uniform(.3, 1.0) ** 1.6
        if q < 45 or q > END - 40 or min(abs(v - float(w(q))) for w in WAYS) < clear + s * 2:
            continue
        if abs(v) < 62 and any(s_["z"] - 22 < q < s_["z"] + 150 for s_ in vc.STEPS):
            continue
        if len(LANDS) and np.hypot(LANDS[:, 0] - q, LANDS[:, 1] - v).min() < LANDS_FREE + s:
            continue
        x = float(vc.centre(q)) + v
        put_rock(("boulder_a", "boulder_b")[k % 2], x, rimy(x, q) - .15 * s, q, r.uniform(0, 360), (s, s * r.uniform(.8, 1.25), s * r.uniform(.8, 1.2)), hard=abs(v) < 60)


# ---- 1 the hut under glass ---------------------------------------------------------
HOME = X3(3, 0, 0) * [1, 0, 1] + [0, .4, 0]
dome(HOME, 30.0, 2, .0, gate=(0, 10.5, 9.5), body=.10)
chalet("hut", -9, -13.5, 11, 9, 4.4, .42, yaw=24, seed=5)
chalet("stadel", -12, 13.5, 9, 7.5, 4.0, .42, yaw=-30, seed=8)
for k, (z, u, h) in enumerate(((-17, -3, 7.5), (-18, 4, 9.0), (4, -22, 7.0), (10, -20.5, 5.0), (6, 21.5, 7.5), (13, 19.5, 5.2), (-4, 24, 5.6), (-2, -24.5, 5.0))):
    spruce(X3(z, u, -.1), h, k, 9 if k in (0, 3, 4) else 0)
for k, (z, u, yw) in enumerate(((2, -10.5, 24), (4.5, -9.4, 24), (0, 9.5, -30), (18, -13, 40), (18, 13, -40))):
    flower_box(X3(z, u, .0), yw, seed=k)
for s in (-1, 1):  # posts with lanterns down to the gate, a sagging string of lamps between them
    for k, z in enumerate((14, 22, 30)):
        p = X3(z, s * 9.2, 0)
        g = props[chunk(z)]
        g.tube([p - [0, .5, 0], p + [0, 3.0, 0]], [.10, .07], 6, "beam", (.6, .45, .34))
        g.lathe([(.24, .0), (.30, .04), (.05, .34)], p + [0, 3.42, 0], 6, "steel", (.30, .25, .2))
        bulb(p + [0, 3.18, 0], .17, WARM, 1.5, bake=7 if k % 2 == 0 else 0, reach=16)
        if k:
            a, b = X3(z - 8, s * 9.2, 3.0), p + [0, 3.0, 0]
            t = np.linspace(0, 1, 9)[:, None]
            c = a + (b - a) * t - [0, 1.0, 0] * (4 * t * (1 - t))
            g.tube(c, .02, 3, "steel", DARK, cap=False)
            for q in c[1:-1:2]:
                bulb(q - [0, .1, 0], .07, WARM, .6, g=g)
for k, z in enumerate((33.0, 36.0, 39.0)):  # the lock: three frames, one leaves the air behind
    c = X3(33, 0, 0) + [0, .6, z - 33]
    g = props[chunk(z)]
    ring_beam(g, c, np.eye(3), 10.3 - .25 * k, 1.0, 1.1, 18, -.12, np.pi + .12, "machine" if k != 1 else "hull", (.95, .95, 1), .5)
    for q in np.linspace(.12, np.pi - .12, 9):
        halo(c + [math.cos(q) * (9.6 - .25 * k), math.sin(q) * (9.6 - .25 * k), .62], .9, (CYAN, WHITE_, CYAN)[k], .75, k / 3)
def bulkhead(c, R, gate, r0, z1, fine=2):
    """Closes what the gate leaves open in the glass: plates from the dome's edge to the ring of the lock."""
    c = np.asarray(c, float)
    V, F = ico(fine)
    P = c + V * R
    d = P - c
    hole = (d[:, 2] > 0) & (np.abs(d[:, 0]) < gate[1]) & (d[:, 1] < gate[2])
    keep = [f for f in F if max(V[k][1] for k in f) > 0 and min(V[k][1] for k in f) > -.25 and not any(hole[k] for k in f)]
    cnt = {}
    for f in keep:
        for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
            cnt[(min(a, b), max(a, b))] = cnt.get((min(a, b), max(a, b)), 0) + 1
    rim = {k for e, n in cnt.items() if n == 1 for k in e if d[k][2] > R * .5 and abs(d[k][0]) < gate[1] * 1.9 and d[k][1] > -.5}
    o = np.array([c[0], c[1] + .2, z1])
    q = sorted((((math.atan2(P[k][1] - o[1], P[k][0] - o[0]) + np.pi / 2) % (2 * np.pi) - np.pi / 2, P[k]) for k in rim), key=lambda e: e[0])  # from the right foot over the top to the left one
    q = [(-.05, np.array([q[0][1][0], c[1] - .6, q[0][1][2]]))] + q + [(np.pi + .05, np.array([q[-1][1][0], c[1] - .6, q[-1][1][2]]))]
    g = props[chunk(z1)]
    for (a, A), (b, B_) in zip(q[:-1], q[1:]):
        n = max(1, int(abs(b - a) / .16))
        for k in range(n):
            s, e = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
            A1, B1 = A + (B_ - A) * k / n, A + (B_ - A) * (k + 1) / n
            f = [A1, B1, o + [math.cos(e) * r0, math.sin(e) * r0, 0], o + [math.cos(s) * r0, math.sin(s) * r0, 0]]
            plate_(g, f, (0, 0, 1), "hull", (.93, .93, .97), (0, 1, 0), .5, (k * .3, 0))
            plate_(g, [w_ - np.array([0, 0, .30]) for w_ in f], (0, 0, -1), "planks", (.80, .60, .42), (f[2] + f[3] - f[0] - f[1]) * [1, 1, 0], .5)  # boards that fan out round the door
        g.tube([A, o + [math.cos(a) * r0, math.sin(a) * r0, 0]], .13, 5, "steel", PALE, cap=False)


bulkhead(HOME, 30.0, (0, 10.5, 9.5), 10.6, X3(33, 0, 0)[2])
for s in (-1, 1):  # its cheeks, striped
    g = props[chunk(36)]
    a = X3(33, s * 10.4, -1.2)
    for z0 in (0.6, 3.6):
        q = [a + [0, 0, z0], a + [0, 0, z0 + 1.9], a + [0, 4.4, z0 + 1.9], a + [0, 4.4, z0]]
        pic(g, q, (-s, 0, 0), 256, 512, 1), pic(g, [w_ + np.array([s * .25, 0, 0]) for w_ in q], (s, 0, 0), 256, 512, 1)  # two skins: in one place they would shade each other black
        w = walls[chunk(36)]
        w.poly(q, "stone"), w.poly(q[::-1], "stone")
lamp(6, 0, 9, 26, 40, 2)

# ---- 2 craters: what was thrown out lies round them -----------------------------------
for z, u, R, deep, high in [q for q in vc.CRATERS if q[2] >= 20 and not (vc.CUT < q[0] < vc.CUT + vc.K and abs(q[1]) < 40)]:
    big = R > 27
    for k in range(9 if big else 5):
        a = k * 2.4 + z
        boulders(z + math.cos(a) * R * 1.06, u + math.sin(a) * R * 1.06, 3 if big else 2, 2.6 if big else 1.2, 4.0, k)
for z, u, n, s in ((150, 44, 5, 2.4), (150, -46, 5, 2.4), (420, -52, 7, 3.2), (640, 46, 6, 2.6), (905, 44, 7, 3.0), (1105, 40, 6, 2.8), (1130, -48, 7, 3.4), (4430, 46, 6, 3.0), (4450, -44, 6, 2.6), (4700, 58, 5, 2.6), (4700, -58, 6, 3.0)):
    boulders(z, u, n, s, 8.0, 5)
for z, u, k, yw in ((286, 66, 1.25, -80), (372, -78, 1.1, 84), (655, -62, .95, 90), (930, 72, 1.3, -94), (1015, -70, 1.05, 88), (1160, 74, 1.4, -86), (1400, -72, 1.2, 92), (4640, -90, 1.4, 86), (240, -60, .85, 96), (800, 74, 1.0, -88)):  # bare rock where the slope is too steep for snow
    x = float(vc.centre(z)) + u
    put_rock(("cliff_a", "cliff_b", "cliff_c")[int(z) % 3], x, rimy(x, z) - 1.2, z, yw, (k * 1.2, k * .8, k), hard=False)


for z, u, k, kind, yw in ((262, 104, 1.7, "tower", 20), (290, -118, 2.1, "cliff_b", 80), (420, 112, 2.0, "cliff_a", -96), (520, -110, 1.8, "tower", 200), (545, 118, 2.2, "cliff_c", -84), (700, -98, 1.7, "cliff_a", 92), (770, 116, 1.9, "tower", 140), (880, 108, 2.2, "cliff_b", -90), (985, -112, 2.3, "cliff_c", 84),
                          (1075, 112, 1.9, "cliff_a", -88), (1180, -108, 2.0, "tower", 60), (1300, 118, 2.4, "cliff_b", -92), (1340, -112, 2.2, "cliff_a", 94), (4470, -116, 1.8, "cliff_c", 88), (4530, 128, 2.0, "tower", 10), (4690, 104, 1.6, "cliff_a", -90), (4745, -112, 1.9, "cliff_b", 86), (170, -112, 1.5, "cliff_c", 90), (100, 108, 1.6, "cliff_b", -90)):  # teeth on the ridges, against the stars
    x = float(vc.centre(z)) + u
    if kind != "tower":  # a cliff has no back: out here, seen from all sides, only what is whole
        s_ = 1 if u > 0 else -1
        put_rock("boulder_a" if kind == "cliff_a" else "boulder_b", x, rimy(x, z) - 1.6 * k, z, yw, (k * 4.2, k * 5.2, k * 3.6), hard=False)
        put_rock("boulder_b" if kind == "cliff_a" else "boulder_a", x + s_ * 6 * k, rimy(x + s_ * 6 * k, z + 9 * k) - 1.2 * k, z + 9 * k, yw + 70, (k * 3.0, k * 3.2, k * 3.4), hard=False)
        continue
    put_rock(kind, x, rimy(x, z) - 1.5 * k, z, yw, (k * 1.15, k, k), hard=False)


def rover(z, u, yaw, s=1.0):
    """The moon's own snow groomer: a cabin like a lantern on four tracks, a plough in front, a tiller behind."""
    p = X3(z, u, 0)
    a, b = X3(z + 3, u, 0), X3(z - 3, u, 0)
    R = frame([math.sin(math.radians(yaw)), (a[1] - b[1]) / 6 * math.cos(math.radians(yaw)), math.cos(math.radians(yaw))])
    g = props[chunk(z)]
    Q = lambda *q: p + R @ (np.array(q, float) * s)
    for sx in (-1, 1):
        for sz in (-1.9, 1.9):
            prof = [(-1.5, .25), (-1.15, 0), (1.15, 0), (1.5, .25), (1.35, .75), (.55, 1.2), (-.55, 1.2), (-1.35, .75)]
            for (z0, y0), (z1, y1) in zip(prof, prof[1:] + prof[:1]):
                f = [Q(sx * 1.35, y0, sz + z0), Q(sx * 2.25, y0, sz + z0), Q(sx * 2.25, y1, sz + z1), Q(sx * 1.35, y1, sz + z1)]
                plate_(g, f, np.mean(f, 0) - Q(sx * 1.8, .6, sz), "machine", (.32, .33, .36), scale=.8)
            for sd in (-1, 1):
                f = [Q(sx * 1.8 + sd * .45, y_, sz + z_) for z_, y_ in prof]
                plate_(g, f, R[:, 0] * sd, "steel", (.20, .21, .23))
            for w in (-.8, 0, .8):
                g.lathe([(0, .02), (.3, .05), (.36, -.05)], Q(sx * 2.27, .45, sz + w), 8, "steel", (.75, .45, .12), R @ np.array([[0, sx, 0], [0, 0, 1], [1, 0, 0.0]]) * s)
    g.box(Q(0, 1.35, 0), np.array([2.5, .7, 6.2]) * s, "hull", ORANGE, R, .12)
    g.box(Q(0, 2.0, -1.8), np.array([2.4, 1.0, 2.4]) * s, "machine", PALE, R, .1)
    ring = [(-1.05, 1.7, .1), (1.05, 1.7, .1), (1.2, 1.7, 2.6), (-1.2, 1.7, 2.6)]
    top = [(-.8, 3.3, .3), (.8, 3.3, .3), (.85, 3.2, 1.9), (-.85, 3.2, 1.9)]
    for k in range(4):
        k2 = (k + 1) % 4
        f = [Q(*ring[k]), Q(*ring[k2]), Q(*top[k2]), Q(*top[k])]
        m = np.mean(f, 0)
        pic(g, [m + (v - m) * .86 for v in f], m - Q(0, 2.4, 1.2), 850, 942, 0, (1, .92, .8))
        plate_(g, [v - (m - Q(0, 2.4, 1.2)) * .03 for v in f], m - Q(0, 2.4, 1.2), "steel", ORANGE)
        g.tube([Q(*ring[k]), Q(*top[k])], .07 * s, 5, "steel", PALE)
    plate_(g, [Q(*t) for t in top], R[:, 1], "steel", PALE)
    for x in (-.6, .6):
        bulb(Q(x, 3.45, 1.7), .13, WHITE_, 1.6)
    bulb(Q(0, 3.5, .5), .14, AMBER, 1.6, .5)
    f = [Q(-2.4, .1, 4.2), Q(2.4, .1, 4.2), Q(2.4, 1.5, 4.35), Q(-2.4, 1.5, 4.35)]
    pic(g, f, R[:, 2], 256, 512, 1), pic(g, [v - R[:, 2] * .07 for v in f], -R[:, 2], 256, 512, 1)
    for x in (-1, 1):
        g.beam(Q(x, .9, 3.0), Q(x, .8, 4.2), .2 * s, .25 * s, "steel", DARK, bevel=0)
    walls[chunk(z)].box(Q(0, 1.5, 0), np.array([4.6, 3.2, 8.4]) * s, "stone", (1, 1, 1), R, 0)
    busy.append((p[0], p[2], 7))


rover(168, 38, 200)
rover(4560, -42, 160)


def solar(z, u, yaw, n=3, tilt=.55):
    """Sun panels on a trestle."""
    p = X3(z, u, 0)
    g, R = props[chunk(z)], rot_y(yaw)
    Rt = R @ np.array([[1, 0, 0], [0, math.cos(tilt), -math.sin(tilt)], [0, math.sin(tilt), math.cos(tilt)]])  # its face looks along -z, up
    c = p + [0, 3.6, 0]
    w = 3.2
    for k in range(n):
        o = c + Rt @ np.array([(k - (n - 1) / 2) * (w + .15), 0, 0])
        f = [o + Rt @ np.array([a * w / 2, b * w / 2, 0]) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        pic(g, f, -Rt[:, 2], 512, 768, 1)
        plate_(g, [q + Rt[:, 2] * .08 for q in f], Rt[:, 2], "steel", GREY)
    g.beam(c + Rt @ np.array([-n * w / 2, 0, .2]), c + Rt @ np.array([n * w / 2, 0, .2]), .22, .22, "steel", PALE, bevel=0)
    for x in (-n * w / 3, n * w / 3):
        q = c + R @ np.array([x, 0, .2])
        for s in (-1, 1):
            f = q + R @ np.array([0, 0, s * 1.5])
            g.tube([[f[0], rimy(f[0], f[2]) - .5, f[2]], q], .09, 5, "steel", PALE)


for z, u in ((108, -50), (122, -52), (136, -52), (1330, -56), (1344, -56)):
    solar(z, u, 143)

for q in COURSE["lips"]:  # posts beside every lip: a bell-shaped lamp that blinks
    x, y, z = q["position"]
    g = props[chunk(z)]
    s = q["side"]
    g.tube([[x, y - .8, z], [x, y + 3.4, z]], [.10, .07], 6, "steel", PALE)
    for k in range(3):
        g.lathe([(.115, .5 + k), (.115, .95 + k)], (x, y, z), 6, "steel", (.9, .14, .08))
    g.lathe([(.34, 3.35), (.22, 3.62), (.05, 3.72)], (x, y, z), 8, "steel", (.95, .66, .22))
    bulb([x, y + 3.25, z], .17, REDL, 2.4, .5, seed=.1)
for gz in vc.GATES[1:]:  # posts of light where the race gates stand
    pass

# ---- 3 crevasses that breathe ----------------------------------------------------------
for k, c in enumerate(SR.CRACKS):
    abyss(c, 1.0, seed=k * 7)
    near, far = walk(c, 9)
    for j, (p, q) in enumerate(zip(near, far)):
        m = (p + q) / 2
        w = np.linalg.norm((q - p)[[0, 2]])
        if w < 3:
            continue
        for e in range(3):
            vapour(m + [r_.uniform(-2, 2), -r_.uniform(5, 12), r_.uniform(-.25, .25) * w], r_.uniform(3.2, 5.2), r_.uniform(16, 26), CYAN if (j + e) % 4 else (.45, .60, 1.0), seed=(k * .23 + r_.uniform(0, .5)) % 1)
        if j % 3 == 1:
            LAMPS.append([*(m - [0, 7, 0]).round(2).tolist(), 40, 30, 0])
            halo(m - [0, 8, 0], w * .9, (.10, .55, .75), 0)

for part in ("ship", "driver", "hill", "base", "long"):
    f_ = ROOT / f"tools/slopes/moon_drop_{part}.py"
    if part == "long" and __import__("os").environ.get("MOON_TRY"):
        f_ = ROOT / "output/long_moon/try_long.py"
    if f_.exists():
        exec(compile(f_.read_text(encoding="utf-8"), f_.name, "exec"))


# ---- the ground's colours --------------------------------------------------------------
def ground_colour(x, z, u, col, ic):
    """White where one rides; warm grey ground shows on steep flanks and crater walls; young craters throw bright rays."""
    e = 1.5
    sl = np.hypot((vc.rim(x + e, z) - vc.rim(x - e, z)) / (2 * e), (vc.rim(x, z + e) - vc.rim(x, z - e)) / (2 * e) * .55)
    n1, n2, n3 = noise(x, z, 31, 51), noise(x, z, 9, 52), noise(x, z, 2.6, 53)
    bare = smooth(.52, .85, sl + .16 * n1 + .10 * n2 + .05 * n3) * smooth(30, 62, np.abs(u))
    dust = smooth(.15, .75, n1 * .6 + n2 * .35 + .2 * n3) * smooth(40, 80, np.abs(u)) * .55
    k = np.clip(np.maximum(bare, dust), 0, 1)[..., None]
    grey = np.array([.41, .385, .37]) * (1 + .22 * n2 + .14 * n3)[..., None]
    snow = col * (np.array([.985, .99, 1.0]) + .025 * n1[..., None])
    out = snow * (1 - k) + grey * k
    return long_colour(x, z, u, out, n1, n2, n3) if "long_colour" in globals() else out


# ---- the meshes only this mountain has ---------------------------------------------------
_stone_extra = extra


def extra():
    out = {k: v for k, v in _stone_extra().items() if k == "Basalt"}
    out["Glow"], out["Crystal"] = [], []
    for i in range(N):
        if GLOW[i]:
            v, f, uv, k2, col = [], [], [], [], []
            lo = np.min([q[0].min(0) for q in GLOW[i]], 0) - 9
            hi = np.max([q[0].max(0) for q in GLOW[i]], 0) + 9
            hi[1] += 45 if any(1 <= q[2][0] < 3 for q in GLOW[i]) else 0
            for p, a, k, c in GLOW[i] + [(np.array([q, q, q]), [(0, 0)] * 3, (3, 0), (0, 0, 0, 0)) for q in (lo, hi)]:  # two specks tell the headset how far it all reaches
                n = len(v)
                v += p.tolist()
                m = len(p)
                f.append(list(range(n, n + m)))
                uv += list(a)
                k2 += [k] * m
                col += [c] * m
            me = bpy.data.meshes.new(f"Glow_{i:02d}")
            me.from_pydata(B(np.array(v)).tolist(), [], f)
            li = np.empty(len(me.loops), int)
            me.loops.foreach_get("vertex_index", li)
            me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(uv, np.float32)[li].ravel())
            me.uv_layers.new(name="Kind").data.foreach_set("uv", np.array(k2, np.float32)[li].ravel())
            paint_verts(me, li, np.array(col, float))
            o = bpy.data.objects.new(me.name, me)
            scene.collection.objects.link(o)
            out["Glow"].append((i, o))
        if CRYST[i]:
            v, f, col, n = [], [], [], 0
            for p, q, c in CRYST[i]:
                v.append(p), col.append(c)
                f += [[k + n for k in s] for s in q]
                n += len(p)
            o = new_object(f"Crystal_{i:02d}", np.concatenate(v), f)
            me = o.data
            li = np.empty(len(me.loops), int)
            me.loops.foreach_get("vertex_index", li)
            me.uv_layers.new(name="UVMap")
            paint_verts(me, li, np.concatenate(col))
            out["Crystal"].append((i, o))
    return {k: v for k, v in out.items() if v}


done()
