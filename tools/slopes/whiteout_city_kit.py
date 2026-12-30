"""The parts Whiteout City is built of: houses with real corners, ledges and roofs, drifts swept against them, cars, lamps, signs, a crane. Run by whiteout_city_dress.py in slope_build.py's own names.
A house front is one flat face; Assets/Alpspace/City/City.shader sets its windows back into the wall and shows rooms behind them. What a face is goes with it: see put()."""
from meshkit import STRIP
CON, DIRTY, STEEL, DARK = (.84, .83, .82), (.55, .54, .55), (.42, .43, .47), (.16, .17, .20)
GLOW, REDL, RUST = (1.0, .92, .78), (1.0, .10, .06), (.45, .24, .16)
SNOW1 = (1.0, 1.0, 1.0)
BRICK, GLASSY, STONE, GRID, BALCONY, LOFT = 0, 3, 1, 4, 2, 5
BAY = {0: (2.8, 3.3), 1: (2.4, 3.5), 2: (3.6, 3.2), 3: (1.5, 3.6), 4: (4.2, 4.2), 5: (3.0, 3.1)}
UPV = np.array([0, 1.0, 0])
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)
LOW, GONE = {}, {}  # faces that stand only in the lighter grades (1: middle, 2: bare houses), and faces the middle grade does without
FAR_HEAP, FAR_KEEP = {}, {}  # faces of snow heaps: they throw no shadow in the bake, or the ground under them stays black where the far grades leave them out (CityBuild.Setup). FAR_KEEP: small faces that stay in the far blocks too (CityBuild.Join)
MASS = {}  # faces that also stand in the far version: id(geo) -> set of face numbers


def newell(p):
    n = np.zeros(3)
    for i in range(len(p)):
        n += np.cross(p[i], p[(i + 1) % len(p)])
    return n


def put(g, pts, out, uv, tint=(1, 1, 1), kind=-1, roll=0.0, alpha=0.0, sheet=None, flat=None, mass=False):
    """One face. kind: -1 trim sheet, -2 snow, -3 picture (alpha: glow), 0 to 5 a house front (alpha: snow thrown at it, one number or one for each corner)."""
    p, uv = np.asarray(pts, float), np.asarray(uv, float)
    a = list(alpha) if np.ndim(alpha) else [alpha] * len(p)
    n = newell(p)
    if np.linalg.norm(n) < 1e-7:
        return
    if n @ np.asarray(out, float) < 0:
        p, uv, a = p[::-1], uv[::-1], a[::-1]
        flat = None if flat is None else flat[::-1]
    k = len(g.f)
    g.face(p, uv, tuple(float(q) for q in tint))
    g.__dict__.setdefault("kind", {})[k] = (kind, roll, a)
    if sheet is not None:
        g.light[k] = (sheet, [tuple(map(float, q)) for q in flat])
    if mass:
        MASS.setdefault(id(g), set()).add(k)


def afar(g, n0, least=6.0, keep=False):
    """The faces made since n0 stand in the far version too; those under so many square metres only with keep."""
    for f in range(n0, len(g.f)):
        q = np.array([g.v[i] for i in g.f[f]])
        if keep or np.linalg.norm(np.cross(q, q[np.r_[1:len(q), 0]]).sum(0)) / 2 >= least:
            MASS.setdefault(id(g), set()).add(f)
            if keep:
                FAR_KEEP.setdefault(id(g), set()).add(f)


def plain(g, pts, out, strip="roof", tint=CON, along=None, mass=False):
    """A flat face of the trim sheet, in metres."""
    k = len(g.f)
    turn_to(g, pts, out, strip, tint, along)
    if mass and len(g.f) > k:
        MASS.setdefault(id(g), set()).add(k)


def snowy(g, pts, out, sheet, flat, tint=SNOW1, mass=False):
    p = np.asarray(pts, float)
    put(g, p, out, p[:, [0, 2]] * .25, tint, -2, 0, 0, sheet, flat, mass)


def front(g, pts, n, up, o, style, tint, alpha=0.0, shift=(0, 0), sx=1.0, share=.7, mass=True, sheet=None):
    """A piece of house front in metres from o; up: where the house's own up is."""
    p, n = np.asarray(pts, float), unit(n)
    tu = unit(np.cross(n, up))
    bu = np.cross(tu, n)
    r0 = np.array([0, 0, 1.0]) if abs(n[1]) > .8 else UPV
    t = unit(np.cross(n, r0))
    b = np.cross(t, n)
    uv = np.stack([(p - o) @ tu * sx + shift[0], (p - o) @ bu + shift[1]], 1)
    put(g, p, n, uv, tint, style, math.atan2(tu @ b, tu @ t), alpha, sheet or g.chart(), np.stack([(p - o) @ tu, (p - o) @ bu], 1) * share, mass)


PIC = dict(soup=(0, 0, 640, 320), radio=(640, 0, 640, 320), mittens=(1280, 0, 640, 320), hotel=(0, 320, 640, 320), shovel=(640, 320, 640, 320), boards=(1280, 320, 640, 320),
           bakery=(0, 640, 576, 128), noodle=(576, 640, 576, 128), cabin0=(1152, 640, 192, 128), cabin1=(1344, 640, 192, 128), records=(0, 768, 768, 128), cinema=(768, 768, 768, 128), oldtown=(0, 896, 512, 128), plaza=(512, 896, 512, 128), tenth=(1024, 896, 512, 128),
           v_hotel=(1536, 640, 128, 384), v_bowl=(1664, 640, 128, 384), v_sauna=(1792, 640, 128, 384), v_arcade=(1920, 640, 128, 384),
           metro=(1920, 0, 128, 128), map=(1920, 128, 128, 128), fondue=(1920, 256, 128, 128), outside=(1920, 384, 128, 128), cat=(1920, 512, 128, 128))


def board(g, q, out, name, glow=.0, tint=(1, 1, 1)):
    """One of the painted signs. Corners as the reader sees them: low left, low right, top right, top left."""
    x, y, w, h = PIC[name]
    u0, u1, v0, v1 = (x + 2) / 2048, (x + w - 2) / 2048, .5 - (y + h - 2) / 2048, .5 - (y + 2) / 2048
    put(g, q, out, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], tint, -3, 0, glow)


def cap(g, c, size, R=None, n=(4, 4), lip=0, seed=0):
    """Snow that settled on a thing: a round pillow that thins out to nothing at its edge."""
    R, c = np.eye(3) if R is None else R, np.asarray(c, float)
    knots = lambda m: np.array([-1, -.6, .6, 1.0]) if m < 4 else np.array([-1, -.6, 0, .6, 1]) if m == 4 else np.concatenate([[-1], np.linspace(-.86, .86, m - 1), [1]])
    U, V = [np.sin(knots(m) * np.pi / 2) for m in n]
    rng = np.random.default_rng(abs(int(seed)))
    h = np.sqrt(np.maximum(0, (1 - np.abs(U[:, None]) ** 3.4) * (1 - np.abs(V[None, :]) ** 3.4))) * size[1] * (.86 + .28 * rng.random((len(U), len(V))))
    sh = g.chart() if size[0] * size[2] > 1.2 else None
    P = lambda i, j: c + R @ np.array([U[i] * size[0] / 2, h[i, j] - .05, V[j] * size[2] / 2])
    for i in range(len(U) - 1):
        for j in range(len(V) - 1):
            q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]
            snowy(g, q, R[:, 1], sh, [(U[a] * size[0] / 2, V[b] * size[2] / 2) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))])


class House:
    """A house standing in the snow. x runs across the valley, z down it, y up from the snow at its middle; lean: degrees forward and sideways."""

    def __init__(s, z, u, yaw=0.0, lean=(0.0, 0.0), seed=0, solid_=True, y=None, at=None):
        s.z, s.x = float(z), float(vc.centre(z)) + u if at is None else at
        s.y = gy(s.x, s.z) if y is None else y
        a, b = math.radians(lean[0]), math.radians(lean[1])
        s.R = rot_y(yaw) @ np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]) @ np.array([[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1]])
        s.o, s.U = np.array([s.x, s.y, s.z]), s.R[:, 1]
        s.g, s.w, s.r, s.solid, s.seed = props[chunk(s.z)], walls[chunk(s.z)], np.random.default_rng(seed + 77), solid_, seed

    def P(s, x, y, z):
        return s.o + s.R @ np.array([x, y, z], float)

    def D(s, x, y, z):
        return s.R @ np.array([x, y, z], float)

    def foot(s, x, z):
        q = s.P(x, 0, z)
        return gy(q[0], q[2]) - q[1]

    def hidden(s, n):
        """Does a wall that looks along n (the house's own axes) turn its back on the valley? Nobody sees what hangs there."""
        u = s.x - float(vc.centre(np.clip(s.z, 0, vc.Z1)))
        return s.w is not None and abs(u) > 18 and s.D(n[0], 0, n[1])[0] * np.sign(u) > .5

    # ---- shapes ----
    def ring(s, plan, prof, strips, tint=CON, mass=False, close=True):
        """Sweeps a profile (metres out of the wall, height) round the house: ledges, cornices, parapets. strips: one name for each piece of it."""
        q = np.asarray(plan, float)
        n = len(q)
        c = q.mean(0)
        e = np.roll(q, -1, 0) - q
        nn = np.stack([e[:, 1], -e[:, 0]], 1) / np.linalg.norm(e, axis=1, keepdims=True)
        nn *= np.sign(((q + e / 2 - c) * nn).sum(1))[:, None]
        m = nn + np.roll(nn, 1, 0)
        m = m / np.maximum((m * np.roll(nn, 1, 0)).sum(1), .35)[:, None]
        for i in range(n if close else n - 1):
            j = (i + 1) % n
            if not mass and s.hidden(nn[i]):
                continue
            for k, ((o0, y0), (o1, y1)) in enumerate(zip(prof[:-1], prof[1:])):
                a0, b0, a1, b1 = q[i] + m[i] * o0, q[j] + m[j] * o0, q[i] + m[i] * o1, q[j] + m[j] * o1
                f = [s.P(a0[0], y0, a0[1]), s.P(b0[0], y0, b0[1]), s.P(b1[0], y1, b1[1]), s.P(a1[0], y1, a1[1])]
                out = s.D(nn[i, 0] * (y1 - y0), o0 - o1, nn[i, 1] * (y1 - y0))
                st = strips if isinstance(strips, str) else strips[k]
                if st == "snow":
                    put(s.g, f, out, np.asarray(f)[:, [0, 2]] * .25, SNOW1, -2)
                else:
                    plain(s.g, f, out, st, tint, np.asarray(f[1]) - f[0], mass)

    def lid(s, plan, y, h=.9, mass=True, seed=0, hang=0.0):
        """Snow on a flat roof: deep in the lee, blown thin at the windward edge."""
        q = np.asarray(plan, float)
        if len(q) >= 4 and np.ptp(q[:, 0]) * np.ptp(q[:, 1]) > 60 and (not getattr(s, "roof_", None) or np.ptp(q[:, 0]) * np.ptp(q[:, 1]) >= s.roof_[2]):
            s.roof_ = [plan, y, 0]
            s.roof_ = (plan, y, np.ptp(q[:, 0]) * np.ptp(q[:, 1]))
        if mass:
            put(s.g, [s.P(a, y + h * .7, b) for a, b in q], s.U, [(0, 0)] * len(q), SNOW1, -2)
            LOW.setdefault(id(s.g), {})[len(s.g.f) - 1] = 2
        mass = False
        c, sh = q.mean(0), s.g.chart()
        if len(q) < 9 and s.solid:  # finer than the house's own corners
            q = np.concatenate([q[i] + (q[(i + 1) % len(q)] - q[i]) * t for i in range(len(q)) for t in ([0.0], [.5])]).reshape(-1, 2)
        rows = []
        for t, k in ((1.0, .12), (.90, .62), (.62, .95)):
            p = c + (q - c) * t
            w = s.o + (s.R @ np.stack([p[:, 0], p[:, 0] * 0, p[:, 1]])).T
            hh = h * k * (1 + .55 * vc.noise(w[:, 0], w[:, 2], 9, 5 + seed)) + (.25 * h * (p[:, 1] - c[1]) / (np.abs(q[:, 1] - c[1]).max() + 1e-6) if k > .5 else 0)
            rows.append([(p[i, 0], y + max(.05, hh[i]), p[i, 1]) for i in range(len(p))])
        mid = (c[0], y + h * (1 + .3 * float(vc.noise(s.x, s.z, 9, 5 + seed))), c[1])
        n = len(q)
        for i in range(n):
            j = (i + 1) % n
            for a, b in zip(rows[:-1], rows[1:]):
                f = [a[i], a[j], b[j], b[i]]
                snowy(s.g, [s.P(*v) for v in f], s.U, sh, [(v[0], v[2]) for v in f], mass=mass)
            f = [rows[-1][i], rows[-1][j], mid]
            snowy(s.g, [s.P(*v) for v in f], s.U, sh, [(v[0], v[2]) for v in f], mass=mass)

    def walls_(s, plan, y0, y1, style, tint, side_tint=None, mass=True, blank=()):
        """The fronts of one storey block. y0 None: down into the snow."""
        q = np.asarray(plan, float)
        c, (bay, floor) = q.mean(0), BAY[style]
        for i in range(len(q)):
            a, b = q[i], q[(i + 1) % len(q)]
            e = b - a
            w = np.linalg.norm(e)
            n = np.array([e[1], -e[0]]) / w
            n = n * np.sign(n @ ((a + b) / 2 - c))
            N3 = s.D(n[0], 0, n[1])
            tu = unit(np.cross(N3, s.U))
            if s.D(e[0], 0, e[1]) @ tu < 0:
                a, b = b, a
            fa, fb = (y0, y0) if y0 is not None else (s.foot(*a) - 1.6, s.foot(*b) - 1.6)
            if max(fa, fb) > y1 - .2 and min(fa, fb) > y1 - .2:
                continue
            fa, fb = min(fa, y1 - .02), min(fb, y1 - .02)  # where the hill is higher than the wall it must not stand up past its roof
            if s.solid:
                turn_to(s.w, [s.P(a[0], min(fa, y1 - .1), a[1]), s.P(b[0], min(fb, y1 - .1), b[1]), s.P(b[0], y1, b[1]), s.P(a[0], y1, a[1])], N3, "stone")
            if w < bay * .8 or i in blank:
                plain(s.g, [s.P(a[0], min(fa, y1 - .1), a[1]), s.P(b[0], min(fb, y1 - .1), b[1]), s.P(b[0], y1, b[1]), s.P(a[0], y1, a[1])], N3, "roof", tuple(np.array(tint) * .95), s.U, mass)
                continue
            nb = max(1, round(w / bay))
            o = s.P(a[0], y1, a[1])
            sh = (6 * bay * int(s.r.integers(1, 9)), floor * (40 + int(s.r.integers(0, 9))))
            one = s.g.chart()
            cut_ = [(fa, fb, .95 if y0 is None else .12)]
            if y0 is None and y1 - max(fa, fb) > 9:
                cut_.append((fa + 6.5, fb + 6.5, .16))
            cut_.append((y1, y1, .08))
            for (a0, b0, k0), (a1, b1, k1) in zip(cut_[:-1], cut_[1:]):
                front(s.g, [s.P(a[0], a0, a[1]), s.P(b[0], b0, b[1]), s.P(b[0], b1, b[1]), s.P(a[0], a1, a[1])], N3, s.U, o, style, tint, (k0, k0, k1, k1), sh, nb * bay / w, .7 if s.solid else .4, mass, one)

    def edges(s, plan):
        """Every side: corner, direction, length, outward normal, all in the house's own axes, left to right as seen from outside."""
        q = np.asarray(plan, float)
        c, out = q.mean(0), []
        for i in range(len(q)):
            a, b = q[i], q[(i + 1) % len(q)]
            w = np.linalg.norm(b - a)
            n = np.array([(b - a)[1], -(b - a)[0]]) / w
            n = n * np.sign(n @ ((a + b) / 2 - c))
            if np.cross(np.array([n[0], 0, n[1]]), UPV) @ np.array([b[0] - a[0], 0, b[1] - a[1]]) < 0:
                a, b = b, a
            out.append((a, (b - a) / w, w, n))
        return out

    def slabbox(s, a, d, n, x0, x1, y0, y1, o0, o1, strip="roof", tint=CON, snow=0.0, back=False, under=True):
        """A block on a wall: from x0 to x1 along it, o0 to o1 out of it."""
        V_ = lambda x, y, o: s.P(a[0] + d[0] * x + n[0] * o, y, a[1] + d[1] * x + n[1] * o)
        N3, T3 = s.D(n[0], 0, n[1]), s.D(d[0], 0, d[1])
        plain(s.g, [V_(x0, y0, o1), V_(x1, y0, o1), V_(x1, y1, o1), V_(x0, y1, o1)], N3, strip, tint)
        for x, k in ((x0, -1), (x1, 1)):
            plain(s.g, [V_(x, y0, o0), V_(x, y0, o1), V_(x, y1, o1), V_(x, y1, o0)], T3 * k, strip, tint)
        if under:
            plain(s.g, [V_(x0, y0, o0), V_(x1, y0, o0), V_(x1, y0, o1), V_(x0, y0, o1)], -s.U, strip, tuple(np.array(tint) * .8))
        if snow:
            t = [V_(x0 - .04, y1 + snow * .5, o0), V_(x1 + .04, y1 + snow * .5, o0), V_(x1 + .04, y1 + snow, (o0 + o1) / 2), V_(x0 - .04, y1 + snow, (o0 + o1) / 2)]
            put(s.g, t, s.U, np.asarray(t)[:, [0, 2]] * .25, SNOW1, -2)
            t = [t[3], t[2], V_(x1 + .04, y1 - .05, o1 + .07), V_(x0 - .04, y1 - .05, o1 + .07)]
            put(s.g, t, s.U + N3, np.asarray(t)[:, [0, 2]] * .25, SNOW1, -2)
        else:
            plain(s.g, [V_(x0, y1, o0), V_(x1, y1, o0), V_(x1, y1, o1), V_(x0, y1, o1)], s.U, strip, tint)

    # ---- what hangs on the walls ----
    def piers(s, plan, y0, y1, style, wide=.5, out=.35, tint=CON, every=1, only_=None, head=True):
        bay = BAY[style][0]
        for i, (a, d, w, n) in enumerate(s.edges(plan)):
            if w < bay * 1.5 or only_ is not None and i not in only_ or s.hidden(n):
                continue
            nb = max(1, round(w / bay))
            for k in range(0, nb + 1, every):
                x = min(max(k * w / nb, wide / 2), w - wide / 2)
                p = a + d * x
                lo = s.foot(*p) - 1 if y0 is None else y0
                if y1 - lo < 1:
                    continue
                V_ = lambda q, y, o: s.P(p[0] + d[0] * q + n[0] * o, y, p[1] + d[1] * q + n[1] * o)
                N3, T3 = s.D(n[0], 0, n[1]), s.D(d[0], 0, d[1])
                h = wide / 2
                plain(s.g, [V_(-h, lo, out), V_(h, lo, out), V_(h, y1, out), V_(-h, y1, out)], N3, "roof", tint, s.U)
                for z in (-1, 1):
                    plain(s.g, [V_(h * z, lo, 0), V_(h * z, lo, out), V_(h * z, y1, out), V_(h * z, y1, 0)], T3 * z, "roof", tint, s.U)
                if head:
                    f = [V_(-h - .05, y1 - .1, out + .05), V_(h + .05, y1 - .1, out + .05), V_(h + .05, y1 + .35, -.05), V_(-h - .05, y1 + .35, -.05)]
                    put(s.g, f, N3 + s.U, np.asarray(f)[:, [0, 2]] * .25, SNOW1, -2)

    def balconies(s, plan, y1, style, sides, tint=(.86, .86, .84), panel=(.55, .20, .12), low=None):
        bay, floor = BAY[style]
        for i, (a, d, w, n) in enumerate(s.edges(plan)):
            if i not in sides:
                continue
            nb = max(1, round(w / bay))
            b = w / nb
            for f in range(1, 40):
                y = y1 - f * floor
                if y < (s.foot(*(a + d * w / 2)) - .8 if low is None else low):
                    break
                for k in range(nb):
                    if (k + f * 7 + s.seed) % 11 == 0:
                        continue
                    x0, x1 = k * b + .25, (k + 1) * b - .25
                    s.slabbox(a, d, n, x0, x1, y - .12, y + .06, 0, 1.5, "roof", tint)
                    s.slabbox(a, d, n, x0, x1, y + .12, y + 1.05, 1.36, 1.46, "steel", panel if (k + f) % 3 else tuple(np.array(panel) * .7 + .2), snow=.16, under=False)
                    if s.r.random() < .3:
                        s.slabbox(a, d, n, x0 + .4, x0 + 1.4, y + .06, y + .85, .15, .8, "steel", (.80, .80, .78), snow=.2, under=False)

    def fire_escape(s, plan, side, y1, style, at=.5, low=None):
        """Iron landings and stairs down one front."""
        bay, floor = BAY[style]
        a, d, w, n = s.edges(plan)[side]
        x0 = w * at - 2.4
        x1, g, T, up = x0 + 4.8, s.g, (.15, .15, .17), s.U
        V_ = lambda x, y, o: s.P(a[0] + d[0] * x + n[0] * o, y, a[1] + d[1] * x + n[1] * o)
        N3 = s.D(n[0], 0, n[1])
        for f in range(1, 7 if s.solid else 1):
            y = y1 - f * floor + .7
            if y < (s.foot(*(a + d * w * at)) - 1 if low is None else low):
                break
            s.slabbox(a, d, n, x0, x1, y - .08, y, 0, 1.3, "steel", T, snow=.12)
            for h in (1.05,):
                for p, q in ((V_(x0, y + h, 0), V_(x0, y + h, 1.27)), (V_(x0, y + h, 1.27), V_(x1, y + h, 1.27)), (V_(x1, y + h, 1.27), V_(x1, y + h, 0))):
                    g.tube([p, q], .03, 3, "steel", T, cap=False)
            for x in (x0, x1):
                g.tube([V_(x, y, 1.27), V_(x, y + 1.05, 1.27)], .02, 3, "steel", T, cap=False)
            if f > 1:  # the stair up to the landing above
                p0, p1 = (x0 + .5, x1 - .6) if f % 2 else (x1 - .5, x0 + .6)
                for o in (.35, .95):
                    q = [V_(p0, y - .05, o), V_(p0, y + .2, o), V_(p1, y + floor + .1, o), V_(p1, y + floor - .15, o)]
                    for sg in (-1, 1):
                        plain(g, q, N3 * sg, "steel", T)
                q = [V_(x0, y + .55, 1.27), V_(x1, y + .55, 1.27), V_(x1, y + .60, 1.27), V_(x0, y + .60, 1.27)]
                for sg in (-1, 1):
                    plain(g, q, N3 * sg, "steel", T)
                for t in np.linspace(.1, .9, 5):
                    x, yy = p0 + (p1 - p0) * t, y + floor * t
                    f4 = [V_(x - .13, yy, .35), V_(x + .13, yy, .35), V_(x + .13, yy, .95), V_(x - .13, yy, .95)]
                    plain(g, f4, up, "steel", (.75, .77, .82) if t < .5 else T)
                    if t < .5:
                        plain(g, f4, -up, "steel", T)

    def coolers(s, plan, y1, style, n_=8, sides=None):
        """Air conditioners under windows, each with its cap of snow."""
        bay, floor = BAY[style]
        E = s.edges(plan)
        for _ in range(n_):
            i = int(s.r.integers(0, len(E))) if sides is None else sides[int(s.r.integers(0, len(sides)))]
            a, d, w, n = E[i]
            if w < bay * 2:
                continue
            nb = max(1, round(w / bay))
            x, f = (int(s.r.integers(0, nb)) + .5) * w / nb, int(s.r.integers(1, 9))
            y = y1 - f * floor + .25
            if y > s.foot(*(a + d * x)) + .5:
                s.slabbox(a, d, n, x - .45, x + .45, y, y + .55, 0, .5, "siding", (.80, .80, .78), snow=.18)

    # ---- what stands on the roofs ----
    def tank(s, x, y, z, r=1.9, h=3.6, legs=3.0):
        g, c, W_ = s.g, s.P(x, y, z), (.62, .44, .32)
        for q in range(4):
            e = np.array([r * .72 * (1 if q in (0, 3) else -1), 0, r * .72 * (1 if q < 2 else -1)])
            e2 = np.array([r * .72 * (1 if (q + 1) % 4 in (0, 3) else -1), 0, r * .72 * (1 if (q + 1) % 4 < 2 else -1)])
            g.tube([c + s.R @ e, c + s.R @ (e + [0, legs, 0])], .11, 4, "steel", RUST, cap=False)
            for p, q2 in ((e + [0, .3, 0], e2 + [0, legs - .2, 0]), (e2 + [0, .3, 0], e + [0, legs - .2, 0])):
                g.tube([c + s.R @ p, c + s.R @ q2], .035, 3, "steel", RUST, cap=False)
        g.lathe([(r * .2, legs - .05), (r * 1.06, legs), (r * 1.06, legs + .14), (r * 1.0, legs + h)], c, 10, "beam", W_, s.R)
        for k in (1, 2):
            g.lathe([(r * 1.03, legs + h * k / 3 - .05), (r * 1.03, legs + h * k / 3 + .05)], c, 10, "steel", RUST, s.R)
        g.lathe([(r * 1.12, legs + h - .05), (r * 1.14, legs + h + .1), (r * .7, legs + h + .9), (0, legs + h + 1.6)], c, 10, "snow", SNOW1, s.R)

    def plant(s, x, y, z, L, W, h=2.8, tint=(.72, .72, .70)):
        """A plant room with louvres, a door and ducts."""
        q = [(x - W / 2, z - L / 2), (x + W / 2, z - L / 2), (x + W / 2, z + L / 2), (x - W / 2, z + L / 2)]
        for a, d, w, n in s.edges(q):
            V_ = lambda t, yy, o=0.0: s.P(a[0] + d[0] * t + n[0] * o, y + yy, a[1] + d[1] * t + n[1] * o)
            N3 = s.D(n[0], 0, n[1])
            plain(s.g, [V_(0, 0), V_(w, 0), V_(w, h), V_(0, h)], N3, "roof", tint, s.U, True)
            for k in range(0 if s.hidden(n) else 5):  # louvres
                f = [V_(w * .22, .8 + k * .3, .16), V_(w * .78, .8 + k * .3, .16), V_(w * .78, 1.06 + k * .3, .02), V_(w * .22, 1.06 + k * .3, .02)]
                plain(s.g, f, N3 + s.U * .4, "steel", (.36, .37, .40))
        s.ring(q, [(0, h - .1), (.18, h - .1), (.18, h + .12), (0, h + .16)], "roof", CON)
        s.lid([(a * 1.0 + (a - x) * .05, b + (b - z) * .05) for a, b in q], y + h, .7, seed=3)

    def duct(s, pts, r=.42):
        s.g.tube([s.P(*p) for p in pts], r, 8, "siding", (.72, .74, .76))
        for p, q in zip(pts[:-1], pts[1:]):
            m, d = (np.array(p) + q) / 2, unit(np.array(q, float) - p)
            if abs(d[1]) < .5:
                s.g.tube([s.P(*(m - d * .06)), s.P(*(m + d * .06))], r * 1.13, 8, "steel", STEEL)

    def mast(s, x, y, z, h=14.0, dish=True):
        """A lattice mast with aerials and a red lamp."""
        g, c, k3 = s.g, np.array([x, y, z], float), [np.array([math.cos(a), 0, math.sin(a)]) for a in (0, 2.094, 4.189)]
        W_ = lambda t: .75 * (1 - t) + .16
        if not s.solid:
            g.tube([s.P(x, y, z), s.P(x, y + h * .6, z), s.P(x, y + h + 3, z)], [.34, .2, .05], 4, "steel", REDL, cap=False)
            return
        n = max(3, int(h / 3.2))
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n
            for i in range(3):
                a, b, a1 = c + k3[i] * W_(t0) + [0, h * t0, 0], c + k3[(i + 1) % 3] * W_(t1) + [0, h * t1, 0], c + k3[i] * W_(t1) + [0, h * t1, 0]
                g.tube([s.P(*a), s.P(*a1)], .055, 3, "steel", REDL if k % 2 else (.92, .92, .92), cap=False)
                g.tube([s.P(*a), s.P(*b)], .03, 3, "steel", REDL if k % 2 else (.92, .92, .92), cap=False)
        g.tube([s.P(x, y + h, z), s.P(x, y + h + 3, z)], .04, 4, "steel", DARK)
        for a in k3:
            g.tube([s.P(*(c + a * 4.2 + [0, .2, 0])), s.P(*(c + a * W_(.75) + [0, h * .75, 0]))], .02, 3, "steel", DARK, cap=False)
        top = s.P(x, y + h, z)
        for sg in (-1, 1):
            for e in ((0, 0, .16 * sg), (.16 * sg, 0, 0)):
                e = np.array(e)
                t = np.array([e[2], 0, e[0]])
                shine(g, [top + e - t, top + e + t, top + e + t + [0, .34, 0], top + e - t + [0, .34, 0]], e, REDL)
        if dish:
            s.dish(x + .2, y + h * .5, z - .4, .9)

    def dish(s, x, y, z, r=.8, yaw=0.0):
        F_ = frame(rot_y(yaw) @ np.array([.2, .45, -1.0]))
        s.g.lathe([(0, 0), (r * .6, .10 * r), (r, .42 * r)], s.P(x, y, z), 8, "steel", (.88, .88, .86), s.R @ F_ @ np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]]).T)
        s.g.lathe([(r * 1.0, .40 * r), (r * .55, .13 * r), (0, .04 * r)], s.P(x, y, z), 8, "steel", (.75, .76, .78), s.R @ F_ @ np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]]).T)
        s.g.tube([s.P(x, y - 1.0, z + .1), s.P(x, y, z)], .05, 4, "steel", STEEL, cap=False)

    def chimney(s, x, y, z, w=1.2, h=2.2, pots=2, tint=(.60, .30, .22)):
        q = [(x - w / 2, z - .45), (x + w / 2, z - .45), (x + w / 2, z + .45), (x - w / 2, z + .45)]
        for a, d, L, n in s.edges(q):
            plain(s.g, [s.P(a[0], y - .3, a[1]), s.P(*(a + d * L)[[0]], y - .3, *(a + d * L)[[1]]), s.P(*(a + d * L)[[0]], y + h, *(a + d * L)[[1]]), s.P(a[0], y + h, a[1])], s.D(n[0], 0, n[1]), "stone", tint)
        s.ring(q, [(0, h + y - .25), (.12, h + y - .15), (.12, h + y), (-.3, h + y + .05)], "roof", CON)
        s.ring(q, [(.14, h + y), (.08, h + y + .16), (-.42, h + y + .2)], "snow")
        for k in range(pots):
            s.g.lathe([(.16, h), (.12, h + .55), (.16, h + .6), (.10, h + .62)], s.P(x + (k - (pots - 1) / 2) * .5, y, z), 5, "steel", (.72, .36, .22), s.R)

    def bill(s, x, y, z, name, w=11.0, h=5.5, yaw=0.0, legs=2.6):
        """A billboard on its steel frame: feet, struts, walkway, lamps, snow."""
        g, F_ = s.g, rot_y(yaw)
        V_ = lambda a, b, c: s.P(*(np.array([x, y, z]) + F_ @ np.array([a, b, c], float)))
        N3 = s.R @ F_ @ np.array([0, 0, -1.0])
        board(g, [V_(-w / 2, legs, -.16), V_(w / 2, legs, -.16), V_(w / 2, legs + h, -.16), V_(-w / 2, legs + h, -.16)], N3, name, .30)
        fr = (.20, .21, .24)
        for a, b, c in ((-w / 2 - .12, w / 2 + .12, legs - .2), (-w / 2 - .12, w / 2 + .12, legs + h)):
            g.beam(V_(a, c + .1, -.08), V_(b, c + .1, -.08), .32, .22, "steel", fr, s.U, 0)
        for a in (-w / 2 - .02, w / 2 + .02):
            g.beam(V_(a, legs - .1, -.08), V_(a, legs + h + .1, -.08), .22, .32, "steel", fr, N3, 0)
        plain(g, [V_(-w / 2, legs, .05), V_(w / 2, legs, .05), V_(w / 2, legs + h, .05), V_(-w / 2, legs + h, .05)], -N3, "siding", (.52, .54, .58))
        for a in np.linspace(-w / 2 + .8, w / 2 - .8, 4):
            g.tube([V_(a, -.3, .25), V_(a, legs + h - .2, .25)], .10, 4, "steel", fr, cap=False)
            g.tube([V_(a, -.2, 2.6), V_(a, legs + h * .72, .3)], .07, 4, "steel", fr, cap=False)
            g.tube([V_(a, legs - .3, .3), V_(a, legs * .2, 2.4)], .05, 3, "steel", fr, cap=False)
            g.tube([V_(a, legs + h + .1, -.1), V_(a, legs + h + .45, -.7), V_(a, legs + h + .3, -1.15)], .035, 3, "steel", fr, cap=False)
            shine(g, [V_(a - .3, legs + h + .24, -1.3), V_(a + .3, legs + h + .24, -1.3), V_(a + .3, legs + h + .28, -1.05), V_(a - .3, legs + h + .28, -1.05)], -s.U)
        cap(s.g, V_(0, legs + h + .18, -.02), (w + .4, .42, .55), s.R @ F_, (6, 2), .06, seed=int(abs(x) * 9 + w))
        for a, b in ((-w / 2, legs - .25),):  # walkway
            f = [V_(a, b, -.25), V_(-a, b, -.25), V_(-a, b, -1.05), V_(a, b, -1.05)]
            put(g, f, s.U, np.asarray(f)[:, [0, 2]] * .25, SNOW1, -2)
            plain(g, [np.asarray(q) - s.U * .08 for q in f], -s.U, "steel", fr)

    def blade(s, plan, side, at, y, name, h=6.0):
        """A tall sign standing out from a wall, lit from inside."""
        a, d, w, n = s.edges(plan)[side]
        x, W_ = w * at, h / 3
        V_ = lambda o, yy, t: s.P(a[0] + d[0] * (x + t) + n[0] * o, y + yy, a[1] + d[1] * (x + t) + n[1] * o)
        T3, N3 = s.D(d[0], 0, d[1]), s.D(n[0], 0, n[1])
        for t in (-.16, .16):
            q = [V_(.5, 0, t), V_(.5 + W_, 0, t), V_(.5 + W_, h, t), V_(.5, h, t)]
            if t > 0:
                q = [q[1], q[0], q[3], q[2]]
            board(s.g, q, T3 * np.sign(t), name, .85)
        for o, e in ((.5, -1), (.5 + W_, 1)):
            plain(s.g, [V_(o, 0, -.16), V_(o, 0, .16), V_(o, h, .16), V_(o, h, -.16)], N3 * e, "steel", DARK)
        plain(s.g, [V_(.5, 0, -.16), V_(.5 + W_, 0, -.16), V_(.5 + W_, 0, .16), V_(.5, 0, .16)], -s.U, "steel", DARK)
        for yy in (.6, h - .6):
            s.g.tube([V_(-.05, yy, 0), V_(.55, yy, 0)], .07, 4, "steel", DARK, cap=False)
        cap(s.g, V_(.5 + W_ / 2, h - .02, 0), (W_ + .1, .35, .5), s.R @ frame(np.array([d[0], 0, d[1]])), (3, 2), .05, seed=int(h * 7))

    def fascia(s, plan, side, at, y, name, w=9.0):
        """A long shop sign on a wall."""
        a, d, L, n = s.edges(plan)[side]
        x0, h = L * at - w / 2, w / 6
        V_ = lambda t, yy, o: s.P(a[0] + d[0] * t + n[0] * o, y + yy, a[1] + d[1] * t + n[1] * o)
        s.slabbox(a, d, n, x0 - .15, x0 + w + .15, y - .15, y + h + .15, 0, .48,  # clear of the piers, which stand .42 out
                    "steel", DARK, snow=.3)
        board(s.g, [V_(x0, 0, .51), V_(x0 + w, 0, .51), V_(x0 + w, h, .51), V_(x0, h, .51)], s.D(n[0], 0, n[1]), name, .8)

    def drift(s, plan, high=2.6, reach=2.4, step=5.2, solid_=None):
        """Snow swept against the foot of a house: piled up where the avalanche came from, scoured in its lee."""
        q, sh, g = np.asarray(plan, float), s.g.chart(), s.g
        c, col = q.mean(0), []
        L = len(q)
        for i in range(L):
            a, b, z_ = q[i], q[(i + 1) % L], q[i - 1]
            e = b - a
            w = np.linalg.norm(e)
            nn = np.array([e[1], -e[0]]) / w
            nn = nn * np.sign(nn @ ((a + b) / 2 - c))
            e0 = a - z_
            n0 = np.array([e0[1], -e0[0]]) / np.linalg.norm(e0)
            n0 = n0 * np.sign(n0 @ ((a + z_) / 2 - c))
            for t in (.5,):  # round the corner
                col.append((a, unit(n0 * (1 - t) + nn * t)))
            for t in np.linspace(0, 1, max(2, int(w / step) + 1)):
                col.append((a + e * t, nn))
        rows, run, hs = [], 0.0, []
        for p, n in col:
            N3 = s.D(n[0], 0, n[1])
            x, z = s.P(p[0], 0, p[1])[[0, 2]]
            up_ = -N3[2]  # 1: this side looks up the valley
            h = high * (.86 + .62 * max(0, up_) - .42 * max(0, -up_)) * (1 + .42 * float(vc.noise(x, z, 12, 91)))
            h, far = max(.25, h), 1.0
            for _ in range(9):  # it stops short of every way and deck
                X, Z = x + N3[0] * h * reach * far, z + N3[2] * h * reach * far
                w_ = X - float(vc.centre(Z))
                if min(abs(w_ - float(f_(Z))) for f_ in WAYS) > 6.5 and not any(d_["z0"] - 2 < Z < d_["z1"] + 6 and abs(w_ - float(d_["u"](np.clip(Z, d_["z0"], d_["z1"])))) < d_["w"] + 1.5 for d_ in vc.S.DECKS):
                    break
                far *= .78
            h *= max(.35, far ** .6)
            for d_ in vc.S.DECKS:
                if d_["z0"] - 1 < z < d_["z1"] + 1 and abs(x - float(vc.centre(z)) - float(d_["u"](z))) < d_["w"] + .6:
                    h = min(h, float(d_["y"](np.clip(z, d_["z0"], d_["z1"]))) - gy(x, z) - .5)
            hs.append([h, far, x, z])
        for _ in range(3):  # it climbs and falls no steeper than snow lies, round the corners too
            for i in list(range(len(hs))) + list(range(len(hs)))[::-1]:
                for j in (i - 1, (i + 1) % len(hs)):
                    hs[i][0] = min(hs[i][0], hs[j][0] + .5 * math.dist(hs[i][2:], hs[j][2:]))
        for (p, n), (h, far, x, z) in zip(col + col[:1], hs + hs[:1]):
            N3 = s.D(n[0], 0, n[1])
            if rows:
                run += np.linalg.norm(rows[-1][0][0][[0, 2]] - [x, z])
            row = []
            for t, y in ((-.05, 1.14), (.09, .62), (.36, .22), (1.0, -.10)):  # hollow, as wind and riders leave it: steep at the wall, running out long
                o = t * h * reach * far
                X, Z = x + N3[0] * o, z + N3[2] * o
                row.append((np.array([X, gy(X, Z) + (h * y if t < 1 else -.12), Z]), (run, o)))
            rows.append(row)
        dark = [s.hidden(n) for p, n in col + col[:1]]
        for k, (r0, r1) in enumerate(zip(rows[:-1], rows[1:])):
            if dark[k] and dark[k + 1]:
                continue
            for j in range(3):
                f = [r0[j], r1[j], r1[j + 1], r0[j + 1]]
                snowy(g, [v[0] for v in f], (0, 1, 0), sh, [v[1] for v in f])
                if s.solid if solid_ is None else solid_:
                    turn_to(s.w, [v[0] for v in f], (0, 1, 0), "stone")

    def body(s, plan):
        for z in np.arange(-12, 13, 8):
            busy.append((s.x, s.z + z, np.linalg.norm(np.ptp(np.asarray(plan), 0)) * .5 + 1))


def rect(W, L, ch=0.0, x=0.0, z=0.0):
    """A plan W across the valley and L along it; ch: how much its corners are cut."""
    a, b = W / 2, L / 2
    if not ch:
        return [(x - a, z - b), (x + a, z - b), (x + a, z + b), (x - a, z + b)]
    return [(x - a + ch, z - b), (x + a - ch, z - b), (x + a, z - b + ch), (x + a, z + b - ch), (x + a - ch, z + b), (x - a + ch, z + b), (x - a, z + b - ch), (x - a, z - b + ch)]


def rounded(W, L, r=4.0, n=4):
    out = []
    for sx, sz, a0 in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            out.append((sx * (W / 2 - r) + r * math.cos(a), sz * (L / 2 - r) + r * math.sin(a)))
    return out


CORNICE = [(0, -.5), (.22, -.38), (.26, -.05), (.95, .42), (.95, .78), (0, .82)]
PLAIN = [(0, -.4), (.95, .42), (.95, .80)]


def cornice(s, plan, y, k=1.0, tint=CON):
    s.ring(plan, [(o * k, y + h * k) for o, h in (CORNICE if s.solid else PLAIN)], "roof", tint)
    s.ring(plan, [(1.05 * k, y + .70 * k), (.9 * k, y + .74 * k + .30), (-.05, y + .74 * k + .50)], "snow")


def belt(s, plan, y, out=.28, h=.4, tint=CON):
    s.ring(plan, [(0, y), (out, y + .06), (out, y + h), (0, y + h + .04)], "roof", tint)
    s.ring(plan, [(out + .06, y + h - .06), (out * .7, y + h + .20), (-.02, y + h + .34)], "snow")


def parapet(s, plan, y, h=1.1, t=.4, tint=CON, mass=False, cap=True):
    """The wall round a roof, with its cap of snow. The roof itself lies at y."""
    s.ring(plan, [(0, y - .02), (0, y + h)], "roof", tint, mass)
    if s.solid:
        s.ring(plan, [(-t, y + h), (-t, y)], "roof", tint)
    if cap:
        s.ring(plan, [(.08, y + h - .08), (.03, y + h + .24), (-t - .06, y + h + .20)] + ([(-t - .03, y + h - .06)] if s.solid else []), "snow")


# ---- six kinds of houses ------------------------------------------------------
def roof_things(s, W, L, y, rich=1.0):
    r = s.r
    k = int(r.integers(0, 4))
    if k == 0 or rich > 1.2:
        s.tank(W * .2, y, -L * .18, 1.7 + r.random() * .5)
    if k == 1 or rich > 1.2:
        s.plant(-W * .16, y, L * .12, L * .34, W * .36)
        s.duct([(-W * .16 + W * .18, y + 1.3, L * .16), (W * .3, y + 1.3, L * .16), (W * .3, y + 1.3, L * .36), (W * .3, y + .2, L * .36)])
    if k == 2:
        s.mast(0, y, 0, 9 + 6 * r.random())
        s.plant(W * .2, y, L * .22, L * .24, W * .26, 2.4)
    if k == 3:
        for q in (-1, 1):
            s.chimney(q * W * .32, y, L * .2 * q, h=2.4, pots=3)
        s.dish(W * .1, y + 1.6, -L * .25)
        s.plant(0, y, L * .05, L * .2, W * .3, 2.3)


def tenement(z, u, W, L, top, yaw=0.0, lean=(0, 0), tint=(.62, .30, .22), seed=0, near=True, style=BRICK, trim=CON, roof=True):
    """Brick, with a heavy cornice, belts, fire escapes and a water tank."""
    s = House(z, u, yaw, lean, seed, near)
    plan, fl = rect(W, L), BAY[style][1]
    s.walls_(plan, None, top, style, tint)
    cornice(s, plan, top, 1.1, trim)
    s.ring(plan, [(0, top + .85), (0, top + 1.5), (-.35, top + 1.5), (-.35, top + .4)], "roof", trim)
    s.ring(plan, [(.05, top + 1.45), (0, top + 1.72), (-.38, top + 1.6), (-.36, top + 1.4)], "snow")
    s.lid(rect(W - .7, L - .7), top + .4, 1.0, seed=seed % 7)
    if near:
        for k in (1, 5):
            if top - k * fl > 3:
                belt(s, plan, top - k * fl - .1, tint=trim)
        s.piers(plan, None, top - .5, style, .7, .16, tuple(np.array(tint) * 1.08), every=99, head=False)
        s.coolers(plan, top, style, 7)
        E = s.edges(plan)
        side = [i for i, e in enumerate(E) if e[3][0] * -np.sign(u) > .5] or [0]
        s.fire_escape(plan, side[0], top, style, .3 + .4 * s.r.random())
        up_ = [i for i, e in enumerate(E) if e[3][1] < -.5]
    if roof:
        roof_things(s, W, L, top + .5, 1.0 if near else .5)
    s.drift(plan, 3.2 + 2.6 * s.r.random(), solid_=near)
    s.body(plan)
    return s, plan


def deco(z, u, W, L, top, yaw=0.0, lean=(0, 0), tint=(.80, .72, .60), seed=0, near=True, crown=True):
    """A stone tower that steps back three times and ends in a crown."""
    s = House(z, u, yaw, lean, seed, near)
    st, y0 = STONE, None
    fl = BAY[st][1]
    steps = [(1.0, .52), (.80, .78), (.58, 1.0)]
    for k, (f, t) in enumerate(steps):
        y1 = round(top * t / fl) * fl
        plan = rect(W * f, L * f, .0 if k == 0 else 1.6)
        s.walls_(plan, y0, y1, st, tint)
        if near or k == 2:
            s.piers(plan, y0, y1 + .7, st, .62, .42, tuple(np.minimum(1, np.array(tint) * 1.12)), every=2)
        s.ring(plan, [(0, y1 - .3), (.5, y1 - .1), (.5, y1 + .5), (0, y1 + .6)], "roof", CON)
        parapet(s, plan, y1 + .5, .9, tint=tint)
        if k < 2:
            s.lid(rect(W * f - .9, L * f - .9), y1 + .5, .9, seed=k)
        y0 = y1 - .1
    if crown:
        w = min(W, L) * .5
        y = y1 + .5
        for k in range(3):
            f = w * (1 - .27 * k)
            q = rect(f, f, f * .22)
            s.ring(q, [(0, y), (0, y + 3.0), (.25, y + 3.1), (.25, y + 3.5), (-.6, y + 3.6)], "roof", tuple(np.minimum(1, np.array(tint) * (1.1 - .1 * k))), True)
            for a, d, L_, n in s.edges(q):
                if L_ > 2:
                    N3 = s.D(n[0], 0, n[1])
                    for t in np.arange(L_ / 2 - (L_ // 1.3 - 1) * .65, L_ - .4, 1.3):
                        p = a + d * t + n * .04
                        shine(s.g, [s.P(p[0] - d[0] * .3, y + .7, p[1] - d[1] * .3), s.P(p[0] + d[0] * .3, y + .7, p[1] + d[1] * .3), s.P(p[0] + d[0] * .3, y + 2.4, p[1] + d[1] * .3), s.P(p[0] - d[0] * .3, y + 2.4, p[1] - d[1] * .3)], N3)
            s.ring(q, [(.28, y + 3.45), (.1, y + 3.8), (-.7, y + 3.9)], "snow")
            y += 3.5
        n0 = len(s.g.f)
        s.g.lathe([(w * .2, y), (w * .15, y + 2.0), (w * .05, y + 6), (.05, y + 10)], s.P(0, 0, 0), 8, "steel", (.70, .62, .42), s.R)
        afar(s.g, n0, keep=True)
    else:
        s.lid(rect(W * .58 - .9, L * .58 - .9), y1 + .5, .9, seed=2)
        roof_things(s, W * .5, L * .5, y1 + .6)
    s.drift(rect(W, L), 3.8 + 2.4 * s.r.random(), solid_=near)
    s.body(rect(W, L))
    return s, rect(W, L)


def slabblock(z, u, W, L, top, yaw=0.0, lean=(0, 0), tint=(.78, .78, .76), panel=(.62, .22, .12), seed=0, near=True):
    """Flats with a balcony before every window."""
    s = House(z, u, yaw, lean, seed, near)
    plan = rect(W, L)
    E = s.edges(plan)
    ends = [i for i, e in enumerate(E) if abs(e[3][1]) > .5]
    s.walls_(plan, None, top, BALCONY, tint)
    if near:
        s.balconies(plan, top, BALCONY, [i for i, e in enumerate(E) if e[3][0] * -np.sign(u) > .5 or e[3][1] < -.5], panel=panel)
    s.ring(plan, [(0, top - .1), (.45, top), (.45, top + .3), (0, top + .3)], "roof", CON)
    parapet(s, plan, top + .3, .8, tint=tint)
    s.lid(rect(W - .8, L - .8), top + .3, 1.0, seed=seed % 5)
    s.plant(0, top + .3, 0, L * .22, W * .5, 3.0)
    s.dish(W * .3, top + 1.8, -L * .3), s.dish(W * .22, top + 1.8, -L * .33, .6)
    if near and ends:
        s.ring(rect(.5, .5, 0, W * .5 - .6, -L * .5 - .2), [(0, top - 30), (0, top + .2)], "steel", DIRTY)
    s.drift(plan, 3.2 + 2.4 * s.r.random(), solid_=near)
    s.body(plan)
    return s, plan


def curtain(z, u, W, L, top, yaw=0.0, lean=(0, 0), tint=(.40, .50, .58), seed=0, near=True, shape=0):
    """A glass tower: round or cut corners, steel fins, a slanted head."""
    s = House(z, u, yaw, lean, seed, near)
    plan = rounded(W, L, min(W, L) * .24, 4) if shape == 0 else rect(W, L, min(W, L) * .2)
    s.walls_(plan, None, top, GLASSY, tint)
    if near:
        s.piers(plan, None, top + 1.2, GLASSY, .14, .38, (.62, .66, .70), every=2, head=False)
        for k in range(4, int(top // 3.6), 6):
            s.ring(plan, [(0, top - k * 3.6 - .25), (.45, top - k * 3.6 - .2), (.45, top - k * 3.6 + .2), (0, top - k * 3.6 + .25)], "steel", (.62, .66, .70))
    s.ring(plan, [(0, top - .1), (.4, top), (.4, top + .35), (0, top + .4)], "steel", (.62, .66, .70))
    parapet(s, plan, top + .3, 1.6, .3, (.55, .58, .62))
    s.lid([(a * .97, b * .97) for a, b in plan], top + .4, 1.1, seed=seed % 5)
    s.plant(0, top + .5, L * .08, L * .4, W * .4, 3.4, (.50, .54, .58))
    if seed % 2 == 0:
        s.mast(-W * .2, top + .5, -L * .25, 12)
    s.drift(rect(W, L, min(W, L) * .2), 3 + 1.5 * s.r.random(), solid_=near)
    s.body(rect(W, L))
    return s, plan


def brute(z, u, W, L, top, yaw=0.0, lean=(0, 0), tint=(.66, .62, .56), seed=0, near=True):
    """A concrete office with a deep frame round every window, wider at its head."""
    s = House(z, u, yaw, lean, seed, near)
    plan, big, fl = rect(W, L), rect(W + 2.4, L + 2.4), BAY[GRID][1]
    y = top - 2 * fl
    s.walls_(plan, None, y, GRID, tint)
    s.walls_(big, y, top, GRID, tuple(np.array(tint) * 1.05))
    s.ring(plan, [(0, y - 1.2), (1.2, y)], "roof", tuple(np.array(tint) * .9), True)
    if near:
        s.piers(plan, None, y - .8, GRID, .9, .7, tint, head=False)
        for k in range(1, int((top + 4) // fl)):
            if y - k * fl > 1:
                s.ring(plan, [(0, y - k * fl - .3), (.55, y - k * fl - .3), (.55, y - k * fl + .3), (0, y - k * fl + .3)], "roof", tint)
                s.ring(plan, [(.58, y - k * fl + .26), (.45, y - k * fl + .5), (0, y - k * fl + .62)], "snow")
    parapet(s, big, top, 1.1, tint=tint)
    s.lid(rect(W + 1.5, L + 1.5), top, 1.1, seed=seed % 5)
    roof_things(s, W, L, top + .1)
    s.drift(plan, 3.6 + 2.4 * s.r.random(), solid_=near)
    s.body(plan)
    return s, plan


def shell_house(z, u, W, L, top, yaw=0.0, seed=0, finished=.45):
    """Still being built: bare floors, columns, stairs, orange nets; its lower storeys already have their walls."""
    s = House(z, u, yaw, (0, 0), seed)
    plan, fl = rect(W, L), BAY[LOFT][1]
    n = int(top // fl)
    y1 = int(n * finished) * fl
    s.walls_(plan, None, y1, LOFT, (.70, .66, .58))
    for k in range(int(n * finished), n + 1):
        y = k * fl
        s.ring(rect(W + .6, L + .6), [(0, y - .28), (0, y)], "roof", CON, True)
        for sg, t in ((1, SNOW1), (-1, DIRTY)):
            f = [s.P(a * 1.02, y - (0 if sg > 0 else .28), b * 1.02) for a, b in plan]
            if sg > 0:
                put(s.g, f, s.U, np.asarray(f)[:, [0, 2]] * .25, SNOW1, -2, mass=k == n)
            else:
                plain(s.g, f, -s.U, "roof", t)
        if k < n:
            for a in np.linspace(-W / 2 + .5, W / 2 - .5, 4):
                for b in np.linspace(-L / 2 + .5, L / 2 - .5, 4):
                    s.g.beam(s.P(a, y, b), s.P(a, y + fl - .2, b), .5, .5, "roof", CON, s.D(0, 0, 1), 0)
            if k % 2:
                for a, d, w, m in s.edges(plan)[:2]:
                    q = [s.P(*(a + m * .1)[[0]], y + .1, *(a + m * .1)[[1]]), s.P(*(a + d * w * .7 + m * .1)[[0]], y + .1, *(a + d * w * .7 + m * .1)[[1]]), s.P(*(a + d * w * .7 + m * .1)[[0]], y + 1.3, *(a + d * w * .7 + m * .1)[[1]]), s.P(*(a + m * .1)[[0]], y + 1.2, *(a + m * .1)[[1]])]
                    for sg in (-1, 1):
                        plain(s.g, q, s.D(m[0], 0, m[1]) * sg, "steel", (1.0, .38, .08))
    for a in np.linspace(-W / 2 + .5, W / 2 - .5, 4):
        for b in (-L / 2 + .5, L / 2 - .5):
            for k in range(3):
                q = s.P(a + .12 * (k - 1), n * fl, b)
                s.g.tube([q, q + s.U * (1.0 + .3 * k)], .035, 3, "steel", RUST, cap=False)
    s.drift(plan, 3.0)
    s.body(plan)
    return s, plan


# ---- the street ---------------------------------------------------------------
def loft(g, M, rows, strip="steel", tints=None, tint=(1, 1, 1)):
    """Skin over cross sections: rows of points in M's axes (4 x 3: middle, then three axes). tints(i, k) may give a face its own colour, or None for a lamp."""
    o, R = M
    P_ = [[o + R @ np.array(p, float) for p in r] for r in rows]
    n = len(rows[0])
    for i in range(len(rows) - 1):
        c = (np.mean(P_[i], 0) + np.mean(P_[i + 1], 0)) / 2
        for k in range(n):
            k2 = (k + 1) % n
            q = [P_[i][k], P_[i][k2], P_[i + 1][k2], P_[i + 1][k]]
            t = tints(i, k) if tints else tint
            m = np.mean(q, 0)
            if np.linalg.norm(newell(np.array(q))) < 1e-5:
                continue
            plain(g, q, m - c, strip, t)
    for r, sg in ((0, -1), (-1, 1)):
        plain(g, P_[r], R[:, 2] * sg, strip, tint)


STAYS = {}  # small faces that belong to a big round thing and stay in the middle grade
FLAT_UV = lambda n, strip="steel": [(.31, (STRIP[strip] + .5) / 8)] * n


def skin(g, V_, rows, tint, mid, mass=False):
    """A smooth skin over cross sections (rows of points in V_'s axes): one sheet, so its light runs round the curves."""
    P_, sh = [[V_(*p) for p in q] for q in rows], g.chart()
    c = [np.mean(q, 0) for q in P_]
    ln = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(c[:-1], c[1:])])])
    ar = [np.concatenate([[0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(q[:-1], q[1:])])]) for q in P_]
    for i in range(len(rows) - 1):
        for k in range(len(rows[0]) - 1):
            q = [P_[i][k], P_[i][k + 1], P_[i + 1][k + 1], P_[i + 1][k]]
            f = [(ar[i][k], ln[i]), (ar[i][k + 1], ln[i]), (ar[i + 1][k + 1], ln[i + 1]), (ar[i + 1][k], ln[i + 1])]
            put(g, q, np.mean(q, 0) - V_(0, mid, np.mean([rows[i][0][2], rows[i + 1][0][2]])), FLAT_UV(4), tint(i, k) if callable(tint) else tint, -1, 0, 0, sh, f, mass)


# length from nose (-) to tail (+): station, half width, underside, waist; then the cabin: foot and head of windscreen and rear window, height, half width at foot and head
CARS = dict(
    sedan=([(-2.22, .66, .42, .60), (-2.14, .80, .28, .70), (-1.75, .87, .22, .80), (-.95, .90, .22, .93), (.2, .91, .22, .97), (1.35, .90, .22, 1.00), (1.95, .86, .24, .99), (2.16, .80, .30, .92), (2.22, .68, .44, .84)], (-1.02, -.22, .82, 1.52, 1.44, .80, .60)),
    hatch=([(-1.95, .64, .42, .62), (-1.87, .78, .28, .74), (-1.5, .85, .22, .86), (-.95, .87, .22, .96), (.2, .88, .22, 1.00), (1.3, .87, .22, 1.02), (1.72, .84, .26, 1.02), (1.82, .74, .42, .96)], (-1.08, -.38, 1.28, 1.74, 1.52, .79, .62)),
    wagon=([(-2.3, .68, .46, .70), (-2.22, .84, .34, .84), (-1.8, .92, .30, .98), (-1.0, .95, .30, 1.08), (.2, .96, .30, 1.12), (1.6, .95, .30, 1.14), (2.12, .92, .34, 1.14), (2.24, .80, .48, 1.06)], (-1.06, -.40, 1.86, 2.16, 1.80, .87, .72)),
    van=([(-2.5, .74, .44, .80), (-2.42, .88, .32, .98), (-2.0, .95, .28, 1.14), (-1.6, .97, .28, 1.22), (.2, .98, .28, 1.24), (2.2, .98, .28, 1.24), (2.5, .96, .32, 1.24)], (-1.92, -1.05, 2.38, 2.50, 2.35, .95, .84)))


def car(z, u, yaw=0.0, tint=(.75, .12, .10), sunk=.6, tilt=(0, 0), taxi=False, van=False, up=None, solid_=True, hazard=False):
    """A car, more or less under the snow: rounded body, cabin with its windows, wheels in their arches, lamps, mirrors, and the pillow of snow on it."""
    x = float(vc.centre(z)) + u
    y = (gy(x, z) if up is None else up) - sunk
    R = rot_y(yaw) @ frame((0, math.sin(math.radians(tilt[0])), 1.0), (math.sin(math.radians(tilt[1])), 1, 0))
    g, o = props[chunk(z)], np.array([x, y, z])
    V_ = lambda a, b, c: o + R @ np.array([a, b, c], float)
    kind = "van" if van else "sedan" if taxi else ("sedan", "hatch", "wagon")[int(abs(z * 7 + u * 3)) % 3]
    st, (f0, f1, b1, b0, H, w0, w1) = CARS[kind]
    n0, black, glass = len(g.f), (.035, .035, .04), (.03, .05, .075)
    waist = lambda l: float(np.interp(l, [q[0] for q in st], [q[3] for q in st]))
    half = lambda l: float(np.interp(l, [q[0] for q in st], [q[1] for q in st]))
    sec = lambda l, w, b, t: [(-w * .93, b, l), (-w, b + .16, l), (-w * 1.0, (b + t) / 2 + .06, l), (-w * .965, t - .07, l), (-w * .86, t, l), (0, t + .035, l), (w * .86, t, l), (w * .965, t - .07, l), (w * 1.0, (b + t) / 2 + .06, l), (w, b + .16, l), (w * .93, b, l)]
    dirty = tuple(np.array(tint) * .55 + .05)
    skin(g, V_, [sec(*q) for q in st], lambda i, k: black if k in (0, 9) else tint, .5)
    for q, sg in ((st[0], -1), (st[-1], 1)):
        put(g, [V_(*p) for p in sec(*q)], R[:, 2] * sg, FLAT_UV(11), tint)
    # the cabin: roof, then its four sides in the car's colour with the panes set on them
    yb = lambda l: waist(l) - .03
    ring_ = lambda l, w, h: [(-w, h - .07, l), (-w * .86, h, l), (0, h + .03, l), (w * .86, h, l), (w, h - .07, l)]
    m = (f1 + b1) / 2
    skin(g, V_, [ring_(f1, w1, H - .02), ring_(m, w1, H - .012), ring_(b1, w1, H - .03)], tint, H - .5)
    head = lambda l, h: [(w1, h - .07, l), (w1 * .86, h, l), (0, h + .03, l), (-w1 * .86, h, l), (-w1, h - .07, l)]
    A = [(-w0, yb(f0), f0), (w0, yb(f0), f0)] + head(f1, H - .02)
    B_ = [(w0, yb(b0), b0), (-w0, yb(b0), b0)] + head(b1, H - .03)[::-1]
    for q, sg in ((A, -1), (B_, 1)):
        q = [np.array(v) for v in q]
        out = R @ np.array([0, .5, sg])
        put(g, [V_(*v) for v in q[2:]], R[:, 2] * sg, FLAT_UV(5), tint)
        q = [q[0], q[1], q[2], q[6]]
        put(g, [V_(*v) for v in q], out, FLAT_UV(4), tint)
        c = np.mean(q, 0)
        put(g, [V_(*(c + (v - c) * [.88, .86, .86] + [0, .012, sg * .02])) for v in q], out, FLAT_UV(4), glass)
    for sx in (-1, 1):
        s_ = [np.array(v, float) for v in ((sx * w0, yb(f0), f0), (sx * w0, yb(b0), b0), (sx * w1, H - .10, b1), (sx * w1, H - .09, f1))]
        out = R @ np.array([sx, .3, 0])
        put(g, [V_(*v) for v in s_], out, FLAT_UV(4), tint)
        side = lambda l, t: s_[0] * [1, 0, 0] + [sx * (w1 - w0) * t, 0, 0] + [sx * .026, waist(l) + .04 + (H - .15 - waist(l) - .04) * t, l]
        lo = lambda t: f0 + (f1 - f0) * t + .16
        hi = lambda t: b0 + (b1 - b0) * t - .14
        cut = [(0, .46), (.50, 1)] if kind in ("sedan", "hatch") else [(0, .30), (.34, .64), (.68, 1)] if kind == "wagon" else [(0, .27)]
        for a, b in cut:
            L_ = lambda e, t: lo(t) + (hi(t) - lo(t)) * e
            put(g, [V_(*side(L_(a, 0), .04)), V_(*side(L_(b, 0), .04)), V_(*side(L_(b, 1), .94)), V_(*side(L_(a, 1), .94))], out, FLAT_UV(4), glass)
    GONE.setdefault(id(g), set()).update(range(n0, len(g.f)))
    STAYS.setdefault(id(g), set()).update(range(n0, len(g.f)))
    ax = (st[2][0] + .28 + (.12 if van else 0), st[-3][0] - (.02 if kind != "hatch" else -.10) - (.55 if van else 0))
    for sx in (-1, 1):
        for l in ax:
            if sunk > .60:
                continue
            w = half(l)
            W3, a_ = R @ np.array([sx, 0, 0]), np.linspace(-.12, math.pi + .12, 8)
            put(g, [V_(sx * (half(l + .41 * math.cos(a)) + .014), .34 + .41 * math.sin(a), l + .41 * math.cos(a)) for a in a_], W3, FLAT_UV(8), black)
            M = R @ np.array([[0, sx, 0], [1, 0, 0], [0, 0, 1.0]])
            g.lathe([(.33, -.06), (.33, .07), (.22, .085)], V_(sx * (w - .02), .33, l), 9, "steel", (.045, .045, .05), M)
            put(g, [V_(sx * (w + .068), .33 + .215 * math.sin(a), l + .215 * math.cos(a)) for a in np.arange(9) * 2 * math.pi / 9], W3, FLAT_UV(9), (.50, .51, .54))
            put(g, [V_(sx * (w + .074), .33 + .075 * math.sin(a), l + .075 * math.cos(a)) for a in np.arange(5) * 2 * math.pi / 5], W3, FLAT_UV(5), black)
        for l in ((f0 + .22, m - .05, b0 - .25) if not van else (f0 + .15, f1 + .55)):  # door seams
            w = half(l) + .008
            put(g, [V_(sx * w, .42, l), V_(sx * w, .42, l + .022), V_(sx * w * .975, waist(l) - .07, l + .022), V_(sx * w * .975, waist(l) - .07, l)], R[:, 0] * sx, FLAT_UV(4), black)
        a, w = f0 + .28, half(f0) - .02
        g.box(V_(sx * (w + .12), waist(a) + .09, a), (.20, .14, .10), "steel", tint, R, 0)
        for q, sg, col in ((st[1], -1, (1.0, .95, .82)), (st[-2], 1, REDL)):  # lamps, wrapped round the corner
            l, w, b, tt = q
            e = st[0] if sg < 0 else st[-1]
            y1, y0 = tt - .10, tt - .26
            put_ = [V_(sx * w * .60, y0, e[0] + sg * .012), V_(sx * e[1] * .98, y0, e[0] + sg * .012), V_(sx * e[1] * .97, min(y1, e[3] - .04), e[0] + sg * .012), V_(sx * w * .60, min(y1, e[3] - .04), e[0] + sg * .012)]
            shine(g, put_, R[:, 2] * sg, col)
    for e, sg in ((st[0], -1), (st[-1], 1)):  # bumper, grille, number plate
        for y0, y1, w, dd, c in ((e[2] - .04, e[2] + .10, e[1] * 1.02, .05, black), (e[2] + .01, e[2] + .09, .24, .06, (.86, .86, .80))):
            put(g, [V_(a, b, e[0] + sg * dd) for a, b in ((-w, y0), (w, y0), (w, y1), (-w, y1))], R[:, 2] * sg, FLAT_UV(4), c)
    if hazard:
        n1 = len(g.f)
        for e, sg in ((st[0], -1), (st[-1], 1)):
            for sx in (-1, 1):
                shine(g, [V_(sx * e[1] * (.80 + .11 * a), b, e[0] + sg * .03) for a, b in ((-1, e[3] - .36), (1, e[3] - .36), (1, e[3] - .24), (-1, e[3] - .24))], R[:, 2] * sg, (1.0, .42, .02))
        moves(g, n1, 30 + (z * .37) % 1)
    L_ = b1 - f1
    n1 = len(g.f)
    cap(g, V_(0, H - .02, m), (w1 * 2.10, .32, L_ + .16), R, (4, 4), seed=int(z * 3 + u))
    if not van:
        a = st[1][0] + .1
        cap(g, V_(0, (waist(a) + waist(f0)) / 2 - .02, (a + f0) / 2), (1.62, .20, f0 - a + .1), R @ frame((0, waist(f0) - waist(a), f0 - a)), (4, 4), seed=int(z * 5 + u))
    GONE[id(g)].update(range(n1, len(g.f)))
    n1, lowz, highz = len(g.f), st[0][0] + .12, st[-1][0] - .12  # from afar: a body, a cabin, a white roof
    a, b, w = f0 + .1, b0 - .1, st[3][1] * .96
    for q, out, c in (([(-w, .3, lowz), (w, .3, lowz), (w, waist(lowz) - .08, lowz), (-w, waist(lowz) - .08, lowz)], (0, 0, -1), tint), ([(-w, waist(lowz) - .08, lowz), (w, waist(lowz) - .08, lowz), (w, waist(f0), f0), (-w, waist(f0), f0)], (0, 1, 0), SNOW1 if not van else tint), ([(-w, waist(b0), b0), (w, waist(b0), b0), (w, waist(highz) - .06, highz), (-w, waist(highz) - .06, highz)], (0, 1, 0), tint), ([(-w, .3, highz), (w, .3, highz), (w, waist(highz) - .06, highz), (-w, waist(highz) - .06, highz)], (0, 0, 1), tint),
                      ([(-w, .3, lowz), (-w, .3, highz), (-w, waist(highz) - .06, highz), (-w, waist(b0), b0), (-w, waist(f0), f0), (-w, waist(lowz) - .08, lowz)], (-1, 0, 0), tint), ([(w, .3, lowz), (w, .3, highz), (w, waist(highz) - .06, highz), (w, waist(b0), b0), (w, waist(f0), f0), (w, waist(lowz) - .08, lowz)], (1, 0, 0), tint),
                      ([(-w0, waist(a), a), (w0, waist(a), a), (w1, H, f1), (-w1, H, f1)], (0, .4, -1), glass), ([(-w0, waist(b), b), (w0, waist(b), b), (w1, H, b1), (-w1, H, b1)], (0, .4, 1), glass), ([(-w0, waist(a), a), (-w0, waist(b), b), (-w1, H, b1), (-w1, H, f1)], (-1, .3, 0), glass if not van else tint), ([(w0, waist(a), a), (w0, waist(b), b), (w1, H, b1), (w1, H, f1)], (1, .3, 0), glass if not van else tint), ([(-w1, H + .15, f1), (w1, H + .15, f1), (w1, H + .15, b1), (-w1, H + .15, b1)], (0, 1, 0), SNOW1)):
        put(g, [V_(*v) for v in q], R @ np.array(out, float), FLAT_UV(len(q)), c)
    LOW.setdefault(id(g), {}).update({f: 1 for f in range(n1, len(g.f))})
    if taxi:
        for sg in (-1, 1):
            q = [V_(a, b, m - .3 + sg * d) for a, b, d in ((-.42, H - .02, .16), (.42, H - .02, .16), (.34, H + .40, .07), (-.34, H + .40, .07))]
            put(g, q, R[:, 2] * sg, FLAT_UV(4), (1.0, .60, .08))
            shine(g, [np.mean(q, 0) + (v - np.mean(q, 0)) * .78 + R[:, 2] * sg * .015 for v in q], R[:, 2] * sg, (1.0, .72, .20))
            put(g, [V_(sg * a, b, m - .3 + d) for a, b, d in ((.42, H - .02, -.16), (.42, H - .02, .16), (.34, H + .40, .07), (.34, H + .40, -.07))], R[:, 0] * sg, FLAT_UV(4), (1.0, .60, .08))
    if solid_:
        w = walls[chunk(z)]
        for sx in (-1, 1):  # leaning in more than the car does: a board glances off and up
            turn_to(w, [V_(*p) for p in ((sx * 1.35, 0, st[0][0]), (sx * 1.35, 0, st[-1][0]), (sx * .8, H, b1), (sx * .8, H, f1))], R[:, 0] * sx, "stone")
        turn_to(w, [V_(*p) for p in ((-.9, .3, st[0][0]), (.9, .3, st[0][0]), (.8, H, f1), (-.8, H, f1))], R[:, 1] - R[:, 2], "stone")
        turn_to(w, [V_(*p) for p in ((-.8, H, f1), (.8, H, f1), (.8, H, b1), (-.8, H, b1))], R[:, 1], "stone")
        turn_to(w, [V_(*p) for p in ((-.8, H, b1), (.8, H, b1), (.9, .3, st[-1][0]), (-.9, .3, st[-1][0]))], R[:, 1] + R[:, 2], "stone")
    busy.append((x, z, 3.5))
    if sunk < 1.4 and up is None:  # the avalanche came from behind and piled up against it
        mound(z - 1.7, u, 2.7, 3.3, .75 + .5 * sunk, seed=int(z + u), n=(5, 5))


def moves(g, n0, code, weight=lambda p: 0.0):
    """Faces made since n0 move in the shader. code 20 to 21: swings (the fraction: its own time), 30 to 31: blinks, 100 and more: snow that slides off as someone comes near, falling code - 100 metres. weight: how much of it a corner gets."""
    for f in range(n0, len(g.f)):
        kd = g.__dict__.setdefault("kind", {}).get(f, (-1, 0, 0))[0]
        if kd in (-1, -2):
            g.kind[f] = (-2 if kd == -2 or min(q[1] for q in g.uv[f]) * 8 > STRIP["snow"] and max(q[1] for q in g.uv[f]) * 8 < STRIP["snow"] + 1 else -1, code, [float(weight(np.asarray(g.v[q]))) for q in g.f[f]][::-1])


def roof_slide(s):
    """A sheet of snow over the edge of a roof that lets go when someone rides by below."""
    if not getattr(s, "roof_", None) or not s.solid:
        return False
    plan, y = s.roof_[:2]
    inward = -np.sign(s.x - float(vc.centre(np.clip(s.z, 0, vc.Z1))))
    best = max(s.edges(plan), key=lambda q: q[2] * (s.D(q[3][0], 0, q[3][1])[0] * inward > .7))
    a, d_, w, n = best
    if s.D(n[0], 0, n[1])[0] * inward < .7 or w < 6:
        return False
    g, n0, sh, m = s.g, len(s.g.f), s.g.chart(), max(3, int(w * .72 / 2.4))
    x0, prof = w * .14, ((-1.5, .1), (-.9, .62), (.2, .66), (.95, .40), (1.05, -.12), (.62, -.30))
    P_ = lambda i, j: (lambda t, o, h: s.P(a[0] + d_[0] * t + n[0] * o, y + h, a[1] + d_[1] * t + n[1] * o))(x0 + w * .72 * i / m, prof[j][0] + .34 * math.sin(i * 2.1 + s.seed) * (j in (3, 4)), prof[j][1] * (.35 if i in (0, m) else 1 + .25 * math.sin(i * 1.7 + s.seed)))
    run = np.concatenate([[0], np.cumsum([math.dist(p, q) for p, q in zip(prof[:-1], prof[1:])])])
    for i in range(m):
        for j in range(len(prof) - 1):
            q = [P_(i, j), P_(i + 1, j), P_(i + 1, j + 1), P_(i, j + 1)]
            snowy(g, q, s.D(n[0], 0, n[1]) * (.2 if j < 2 else 1) + s.U * (1 if j < 3 else -.6 if j == 4 else .1), sh, [(w * .72 * i_ / m, run[j_]) for i_, j_ in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))])
    c = a + d_ * w / 2
    fall = float(s.P(c[0], y, c[1])[1]) - s.foot(*c) - s.y if False else float(s.P(c[0], y, c[1])[1]) - gy(*s.P(c[0], y, c[1])[[0, 2]])
    if fall < 4:
        return False
    A = s.P(a[0], y, a[1])
    moves(g, n0, 100 + min(90, fall + 2.5), lambda p: np.linalg.norm((p - A)[[0, 2]]) / w)
    return True


def smooth_ramp(z, u, w, L, h, side=1.6, seed=0):
    """Snow the avalanche packed up the hill side of a thing to its top: rides like a kicker. It ends at z, h high."""
    X = float(vc.centre(z)) + u
    cols = [(-w - side * 1.35, 0), (-w - side * .95, .07), (-w - side * .62, .30), (-w - side * .25, .80), (-w, 1), (0, 1), (w, 1), (w + side * .25, .80), (w + side * .62, .30), (w + side * .95, .07), (w + side * 1.35, 0)]
    rows = np.linspace(0, 1, 7)
    G = {}
    for i, a in enumerate(rows):
        for j, (o, k) in enumerate(cols):
            zz = z - L * (1 - a)
            o = o * (1 + .10 * math.sin(i * 1.9 + j + seed) * (abs(o) > w))
            hh = h * a * a * (3 - 2 * a) * k
            G[i, j] = np.array([X + o, gy(X + o, zz) + (hh if hh > .01 else -.04), zz])
    for i in range(6):
        g = props[chunk(G[i, 5][2])]
        sh = sheets_.setdefault(("ramp", z, u, chunk(G[i, 5][2])), g.chart())
        for j in range(10):
            q = [G[i, j], G[i + 1, j], G[i + 1, j + 1], G[i, j + 1]]
            snowy(g, q, (0, 1, 0), sh, [(p[0] - X, p[2] - z) for p in q])
            turn_to(walls[chunk(q[0][2])], q, (0, 1, 0), "stone")
    g, sh = props[chunk(z)], props[chunk(z)].chart()  # its steep end
    e = [G[6, j] for j in range(11)]
    for a, b in zip(e[:-1], e[1:]):
        f = [a, b, np.array([b[0], gy(b[0], z + .7) - .1, z + .7]), np.array([a[0], gy(a[0], z + .7) - .1, z + .7])]
        snowy(g, f, (0, .3, 1), sh, [(a[0] - X, 0), (b[0] - X, 0), (b[0] - X, 2), (a[0] - X, 2)])
        turn_to(walls[chunk(z)], f, (0, .3, 1), "stone")


def prow(z, u, half, L, H, seed=0):
    """The avalanche split on this house: a sharp steep wedge of snow before its front that turns riders to either side. It ends at z."""
    X = float(vc.centre(z)) + u
    cols = [(-1.0, -1.3, 0), (-.94, -.35, .42), (-.62, 0, .80), (0, 0, 1), (.62, 0, .80), (.94, .35, .42), (1.0, 1.3, 0)]
    n = max(4, int(L / 2.6))
    G = {}
    for i in range(n + 1):
        a = i / n
        w, h = half * (.05 + .95 * a ** .85), H * (.12 + .88 * a ** .5) * (1 + .10 * math.sin(i * 2.3 + seed))
        for j, (k, o, y) in enumerate(cols):
            x, zz = X + k * w + o * (.35 + .65 * a), z - L * (1 - a)
            G[i, j] = np.array([x, gy(x, zz) + (h * y if y else -.15), zz])
    tip = np.array([X, gy(X, z - L - 1.2) - .1, z - L - 1.2])
    for i in range(-1, n):
        g, w_ = props[chunk(G[max(i, 0), 3][2])], walls[chunk(G[max(i, 0), 3][2])]
        sh = sheets_.setdefault(("prow", z, u, chunk(G[max(i, 0), 3][2])), g.chart())
        for j in range(6):
            q = [G[i, j], G[i + 1, j], G[i + 1, j + 1], G[i, j + 1]] if i >= 0 else [tip, G[0, j], G[0, j + 1]]
            out = (cols[j][0] + cols[j + 1][0], .8, -.4)
            snowy(g, q, out, sh, [(p[0] - X, p[2] - z) for p in q])
            turn_to(w_, q, out, "stone")


def fend(z, inner, sg, H=5.6, L=27.0, out=6.5):
    """Snow swept in a slanting bank against a house that stands further into the street than its neighbour: it turns riders back into the street. It ends at the house's front, z; inner: metres from the middle."""
    n, cols, G = 6, ((-3.4, 0), (-1.5, .40), (-.3, .92), (1.2, 1.0), (5.0, .70), (9.5, 0)), {}
    for i in range(n + 1):
        a = i / n
        zz = z - L * (1 - a) + .4
        X = float(vc.centre(zz)) + sg * (inner + .3 + out * (1 - a) ** 1.15)
        h = H * (.02 + .98 * math.sin(a * math.pi / 2)) * (1 + .12 * math.sin(i * 2.6 + z))
        for j, (o, y) in enumerate(cols):
            x = X + sg * o
            G[i, j] = np.array([x, gy(x, zz) + (h * y if y else -.15), zz])
    for i in range(n):
        k = chunk(G[i, 0][2])
        sh = sheets_.setdefault(("fend", z, sg, k), props[k].chart())
        for j in range(5):
            q = [G[i, j], G[i + 1, j], G[i + 1, j + 1], G[i, j + 1]]
            snowy(props[k], q, (-sg if j < 3 else sg * (j == 4), .7, -.3), sh, [(p[0] - G[0, 0][0], p[2] - z) for p in q])
            if j < 3:
                turn_to(walls[k], q, (-sg, .7, -.3), "stone")


def warn(z, u, w=2.6):
    """Two arrows on poles and a pair of blinking lamps before something that parts the riders: go left or right."""
    p, g = AT(z, u), props[chunk(z)]
    for sg in (-1, 1):
        c = p + [sg * w * .62, 2.5, 0]
        q = [c + [a * w * .55, b * .62, abs(a + sg) * -.10] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        u0, u1 = (.7515, .8735)
        uv = [((u0 if (a < 0) == (sg > 0) else u1), v) for a, v in ((-1, .8785), (1, .8785), (1, .9965), (-1, .9965))]
        put(g, q, (0, 0, -1), uv, (1.15, 1.1, 1.05), -1)
        plain(g, [v + [0, 0, .06] for v in q], (0, 0, 1), "steel", DARK)
        for a in (-1, 1):
            g.beam(q[0] + [0, 0, .03] if a < 0 else q[3] + [0, 0, .03], q[1] + [0, 0, .03] if a < 0 else q[2] + [0, 0, .03], .12, .12, "steel", DARK, bevel=0)
        g.tube([c * [1, 0, 1] + [0, p[1] - 1.2, .12], c + [0, .95, .12]], .07, 6, "steel", STEEL, cap=False)
        m = c + [0, 1.12, 0]
        g.lathe([(.20, -.20), (.22, .10), (.12, .24), (0, .27)], m + [0, 0, .08], 8, "steel", (.9, .34, .02))
        n0, rim = len(g.f), [m + [.24 * math.cos(a), .02 + .24 * math.sin(a), -.24] for a in np.arange(8) * math.pi / 4 + math.pi / 8]
        for i in (0, 1, 2):  # a round lens in three strips
            shine(g, [rim[i], rim[i + 1], rim[6 - i], rim[7 - i]], (0, 0, -1), (1.0, .46, .03))
        moves(g, n0, 30 + (.0 if sg < 0 else .08))
    busy.append((p[0], z, 4))


def down(z, u, L=6.0):
    """How many degrees the snow falls here, down the valley."""
    x0, x1 = float(vc.centre(z - L)) + u, float(vc.centre(z + L)) + u
    return math.degrees(math.atan2(gy(x1, z + L) - gy(x0, z - L), 2 * L)), math.degrees(math.atan2(x1 - x0, 2 * L))


def ride_car(z, u, tint, taxi=False):
    """A car the snow has buried from behind: up over its roof and off."""
    fall, yaw = down(z, u, 3)
    car(z, u, 180 + yaw, tint, .30, (-fall, 0), taxi, False, None, True, True)
    smooth_ramp(z - .15, u, 1.15, 6.2, 1.46 if taxi else 1.36, seed=int(z))
    busy.append((float(vc.centre(z)) + u, z - 2, 6.5))


def ride_bus(z, u, tint, name="plaza"):
    """A city bus in the snow to its windows, a ramp blown up its back: a long table to ride and leave."""
    L, sunk = 11.4, 1.25
    fall, yaw = down(z + L / 2, u, L / 2)
    x = lambda q: float(vc.centre(q)) + u
    y = (gy(x(z), z) + gy(x(z + L), z + L)) / 2
    o, R = tram(z + L / 2, x(z + L / 2) - float(vc.centre(z + L / 2)), yaw, tint, sunk, (fall, 0), y, L, True, (.90, .90, .88), True, False, True, 1.30)
    g = props[chunk(z + L / 2)]
    for sg, n_ in ((1, R[:, 2]),):  # where it was going
        q = [o + R @ np.array([a * .98, b, sg * (L / 2 + .06)]) for a, b in ((-1, 2.56), (1, 2.56), (1, 2.94), (-1, 2.94))]
        board(g, q if sg < 0 else [q[1], q[0], q[3], q[2]], n_, name, .8)
    n0 = len(g.f)
    for sg in (-1, 1):
        for a in (-1.02, 1.02):
            q = [o + R @ np.array([a + b * .14, c_, L / 2 + .05]) for b, c_ in ((-1, 1.02), (1, 1.02), (1, 1.24), (-1, 1.24))]
            shine(g, q, R[:, 2], (1.0, .42, .02)) if sg > 0 else None
        for e in (-L / 2 + .5, L / 2 - .5):  # on its flanks, where the snow does not reach
            q = [o + R @ np.array([sg * 1.36, 2.62 + b * .10, e + a * .20]) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            shine(g, q, R[:, 0] * sg, (1.0, .42, .02))
    moves(g, n0, 30 + (z * .37) % 1)
    top = float((o + R @ np.array([0, 3.60, -L / 2]))[1]) - gy(x(z), z)
    smooth_ramp(z + .35, u, 1.35, 9.5, top, 2.2, seed=int(z))
    for q in (z - 6, z, z + 6, z + 11):
        busy.append((x(q), q, 7))


def chunk_(g, c, r, rnd, tint=(.95, .97, 1.0)):
    n0 = len(g.f)
    lump_(g, c, r, rnd, tint)
    if r > .8:  # the ground under it is dark in the light bake, so a big one may not go where the ground can still be seen
        STAYS.setdefault(id(g), set()).update(range(n0, len(g.f)))
    if r > 1.6:
        afar(g, n0, 0)


def lump_(g, c, r, rnd, tint):
    """A lump of packed snow with broken faces; only what looks out."""
    n, polar = (9, (.42, .86, 1.32, 1.9)) if r > 1.0 else (7, (.62, 1.18, 1.85)) if r > .75 else (6, (.85, 1.8))  # the big ones are seen from close by
    a0, sq = rnd.uniform(0, 6), rnd.uniform(.78, 1.2, 3) * [1, .86, 1]
    v = [np.array([0, rnd.uniform(.9, 1.05), 0])]
    for i_, t in enumerate(polar):
        for k in range(n):
            a = a0 + (k + .5 * i_) * 2 * math.pi / n
            v.append(np.array([math.sin(t) * math.cos(a), math.cos(t), math.sin(t) * math.sin(a)]) * rnd.uniform(.9, 1.08))
    v = np.array(v)
    for _ in range(int(rnd.integers(0, 3))):  # split where it hit something: a flat face with an edge
        m = unit(rnd.normal(0, 1, 3) * [1, .6, 1] + [0, .25, 0])
        v = v - np.maximum(v @ m - rnd.uniform(.5, .75), 0)[:, None] * m
    e = v / np.linalg.norm(v, axis=1)[:, None]
    flat = np.arccos(np.clip(e[:, 1], -1, 1))[:, None] * r * e[:, [0, 2]] / np.maximum(1e-6, np.linalg.norm(e[:, [0, 2]], axis=1))[:, None]
    v, sh = c + (v * r * sq) @ (rot_y(rnd.uniform(0, 360)) @ frame((rnd.uniform(-.25, .25), rnd.uniform(-.25, .25), 1))).T, g.chart()
    f = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    for i_ in range(len(polar) - 1):
        A, B = 1 + i_ * n, 1 + (i_ + 1) * n
        for k in range(n):
            f += [(A + k, B + k, A + (k + 1) % n), (B + k, B + (k + 1) % n, A + (k + 1) % n)]
    for t in f:
        q = v[list(t)]
        put(g, q, q.mean(0) - c, q[:, [0, 2]] * .25, tint, -2, 0, 0, sh, flat[list(t)])


def wreck(z, u, w, L, h, seed=0):
    """What an avalanche leaves in a street: a heap of blocks with beams, sheets of roof, pipes and window frames sticking out of it."""
    rnd, x0 = np.random.default_rng(seed + 500), float(vc.centre(z)) + u
    heap = mound(z, u, w, L, h, seed=seed, solid_=True, n=(6, 6))
    g = props[chunk(z)]

    def spot(k=1.0):
        return heap(math.sqrt(rnd.uniform(0, 1)) * k, rnd.uniform(0, 2 * math.pi)) - [0, .04, 0]
    for _ in range(int(7 + w * L * .28)):
        r = rnd.uniform(.22, .5) * (2.0 if rnd.random() < .22 else 1)
        chunk_(g, spot(1.08) + [0, r * .25, 0], r, rnd)
    for _ in range(int(rnd.integers(2, 6))):  # beams and pipes
        p, a = spot(.75), unit(rnd.uniform(-1, 1, 3) * [1, .55, 1] + [0, .5, 0])
        ln = rnd.uniform(1.6, 4.2)
        if rnd.random() < .6:
            g.beam(p - a * .8, p + a * ln, .20, .24, "beam", (.60, .46, .36), bevel=0)
        else:
            g.tube([p - a * .8, p + a * ln * .7, p + a * ln + [0, -.3, .2]], .07, 5, "steel", RUST)
    k = rnd.random()
    p, a, b = spot(.55), unit(rnd.uniform(-1, 1, 3) + [0, .9, 0]), rnd.uniform(-1, 1, 3)
    b = unit(b - a * (b @ a))
    n = np.cross(a, b)
    if k < .5:  # a torn sheet of roof, rolled at its end
        rows = [(p + a * t + n * c_) for t, c_ in ((-.6, 0), (.8, .05), (1.7, .28), (2.2, .75))]
        for q0, q1 in zip(rows[:-1], rows[1:]):
            f = [q0 - b * 1.1, q0 + b * 1.1, q1 + b * 1.05, q1 - b * 1.05]
            for sg in (-1, 1):
                plain(g, f, n * sg, "siding", ((.50, .14, .10), (.20, .36, .40), (.62, .64, .66))[int(rnd.integers(0, 3))], a)
    elif k < .85:  # a window that fell out whole
        c4 = [p + a * (t * 1.0 + .5) + b * s * .7 for t, s in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
        for q0, q1 in zip(c4, c4[1:] + c4[:1]):
            g.beam(q0, q1, .10, .10, "steel", (.80, .80, .76), n, 0)
        g.beam(p - a * .5, p + a * 1.5, .06, .06, "steel", (.80, .80, .76), n, 0)
    busy.append((x0, z, max(w, L) * .8))


def mound(z, u, w, L, h, seed=0, solid_=False, n=(6, 7)):
    """A swell of blown snow on the snow: round, steep to the lee, its foot runs out flat so that no edge shows where it begins. n: how fine, as (rings, spokes / 2)."""
    x0, g = float(vc.centre(z)) + u, props[chunk(z)]
    sh, spokes = g.chart(), 2 * n[1]
    rings = (.30, .56, .80, 1.0) if n[0] > 5 else (.42, .74, 1.0)
    lean = lambda r: .22 * L * max(0.0, 1 - r) ** 1.5  # the top lies further down the run than the middle

    def on(r, t):
        wob = 1 + .13 * math.sin(2 * t + seed) + .08 * math.sin(3 * t + 1.7 * seed)
        x, zz = x0 + math.cos(t) * w * r * wob, z + math.sin(t) * L * r * wob + lean(r)
        f = max(0.0, 1 - r * r) ** 2.1
        return np.array([x, gy(x, zz) + h * f * (1.12 + .5 * float(vc.noise(x, zz, 4, seed))) - (.05 if r > .99 else 0), zz])

    at = lambda r, k: on(r, 2 * math.pi * (k + .5 * (r < .7)) / spokes)
    zt = z + lean(0)
    top = np.array([x0, gy(x0, zt) + h * (1.12 + .5 * float(vc.noise(x0, zt, 4, seed))), zt])
    R = [[at(r, k) for k in range(spokes)] for r in rings]
    faces = [[top, R[0][k], R[0][(k + 1) % spokes]] for k in range(spokes)]
    for i in range(len(rings) - 1):
        turned = rings[i] < .7 <= rings[i + 1]  # here the outer ring starts half a spoke earlier
        for k in range(spokes):
            j = (k + 1) % spokes
            if turned:
                faces += [[R[i][k], R[i + 1][k], R[i + 1][j]], [R[i][k], R[i + 1][j], R[i][j]]]
            else:
                faces.append([R[i][k], R[i + 1][k], R[i + 1][j], R[i][j]])
    n0 = len(g.f)
    for q in faces:
        snowy(g, q, (0, 1, 0), sh, [(p[0] - x0, p[2] - z) for p in q])
        if solid_:
            turn_to(walls[chunk(z)], q, (0, 1, 0), "stone")
    FAR_HEAP.setdefault(id(g), set()).update(range(n0, len(g.f)))
    return on


def tram(z, u, yaw=0.0, tint=(.80, .16, .10), sunk=1.4, tilt=(0, 0), y=None, long=13.0, lit_=True, cream=(.93, .88, .76), solid_=True, pole=True, snow=True, half=1.28, glass=(1.0, .95, .88)):
    """A rail car with rounded ends: windows all along, a lamp in front, its collector on the roof."""
    x = float(vc.centre(z)) + u
    o = np.array([x, (gy(x, z) if y is None else y) - sunk, z])
    R = rot_y(yaw) @ frame((0, math.sin(math.radians(tilt[0])), 1.0), (math.sin(math.radians(tilt[1])), 1, 0))
    g, h2 = props[chunk(z)], long / 2
    sec = lambda l, k, d=0.0: [(-half * k, .45, l), (-half * k, 1.25, l), (-half * k, 2.55 - d, l), (-half * k * .92, 3.0 - d, l), (-half * k * .6, 3.25 - d, l), (half * k * .6, 3.25 - d, l), (half * k * .92, 3.0 - d, l), (half * k, 2.55 - d, l), (half * k, 1.25, l), (half * k, .45, l)]
    st = [(-h2, .60, .22), (-h2 + .35, .86, .06), (-h2 + 1.1, 1.0, 0)] + [(l, 1.0, 0) for l in np.linspace(-h2 + 1.1, h2 - 1.1, max(4, int(long / 2.2)))[1:]] + [(h2 - .35, .86, .06), (h2, .60, .22)]
    rows = [sec(l, k, d) for l, k, d in st]
    paint = lambda i, k: tuple(np.array(tint)) if k in (0, 8) else cream if k in (1, 7, 2, 6) else (.60, .60, .62) if k in (3, 4, 5) else DARK
    loft(g, (o, R), rows, "steel", paint, tint)
    for i in range(2, len(st) - 3):  # windows, set into the side
        l0, l1 = st[i][0] + .14, st[i + 1][0] - .14
        for sx in (-1, 1):
            q = [o + R @ np.array([sx * (half + .012), yy, l]) for l, yy in ((l0, 1.45), (l1, 1.45), (l1, 2.45), (l0, 2.45))]
            if lit_:  # the cabin behind its frosted panes; some of it has gone dark
                on = (i * 7 + sx) % 5
                board(g, q if sx < 0 else [q[1], q[0], q[3], q[2]], R[:, 0] * sx, "cabin" + str((i + (sx > 0)) % 2), .62 if on else .16, glass if on else (.34, .42, .56))
            else:
                plain(g, q, R[:, 0] * sx, "steel", (.06, .09, .12))
            for l in (l0, l1):
                g.beam(o + R @ np.array([sx * (half + .03), 1.42, l]), o + R @ np.array([sx * (half + .03), 2.48, l]), .06, .07, "steel", DARK, R[:, 2], 0)
            g.beam(o + R @ np.array([sx * (half + .03), 1.40, l0]), o + R @ np.array([sx * (half + .03), 1.40, l1]), .06, .07, "steel", DARK, R[:, 1], 0)
    for sg, L_ in ((-1, st[0]), (1, st[-1])):
        k = half * L_[1]
        plain(g, [o + R @ np.array([a, b, L_[0] + sg * .02]) for a, b in ((-k * .85, 1.4), (k * .85, 1.4), (k * .85, 2.5), (-k * .85, 2.5))], R[:, 2] * sg, "steel", (.06, .09, .12))
        shine(g, [o + R @ np.array([a, b, L_[0] + sg * .03]) for a, b in ((-.2, .75), (.2, .75), (.2, 1.1), (-.2, 1.1))], R[:, 2] * sg, GLOW if sg < 0 else REDL)
    if pole:
        a = o + R @ np.array([0, 3.3, 0])
        g.tube([a + R @ np.array([-.5, 0, -.8]), a + R @ np.array([-.5, .9, .3]), a + R @ np.array([-.5, 1.7, -.5]), a + R @ np.array([.5, 1.7, -.5]), a + R @ np.array([.5, .9, .3]), a + R @ np.array([.5, 0, -.8])], .035, 3, "steel", DARK, cap=False)
    if snow:
        cap(g, o + R @ np.array([0, 3.12, 0]), (half * 1.75, .55, long - .9), R, (4, 8), .16, seed=int(z))
    if solid_:
        w = walls[chunk(z)]
        A = [o + R @ np.array(p) for p in ((-half - 1.2, 0, -h2 - .9), (half + 1.2, 0, -h2 - .9), (half + 1.2, 0, h2), (-half - 1.2, 0, h2), (-half, 3.6, -h2), (half, 3.6, -h2), (half, 3.6, h2), (-half, 3.6, h2))]
        for q, n in (((0, 1, 5, 4), -R[:, 2]), ((2, 3, 7, 6), R[:, 2]), ((1, 2, 6, 5), R[:, 0]), ((3, 0, 4, 7), -R[:, 0]), ((4, 5, 6, 7), R[:, 1])):
            turn_to(w, [A[k] for k in q], n, "stone")
    for a in np.linspace(-h2, h2, 4):
        q = o + R[:, 2] * a
        busy.append((q[0], q[2], 4))
    return o, R


def ground(z, u):
    x = float(vc.centre(z)) + u
    return np.array([x, gy(x, z), z])


def lamp_post(z, u, side=1, h=5.2, lean=(0, 0), two=False, base=None):
    """What still looks out of a street lamp: a tapered post, a curved arm, a lamp with its hood of snow."""
    p = ground(z, u) if base is None else np.asarray(base, float)
    g, up = props[chunk(z)], unit((math.sin(math.radians(lean[0])), 1, math.sin(math.radians(lean[1]))))
    g.tube([p - up, p + up * h * .5, p + up * h], [.13, .10, .08], 7, "steel", (.20, .24, .24), cap=False)
    g.lathe([(.22, -.1), (.2, .5), (.13, .62)], p, 7, "steel", (.20, .24, .24))
    for s in ((-1, 1) if two else (side,)):
        a = p + up * h
        q = [a - up * .1, a + up * .55 + [s * .35, 0, 0], a + up * .85 + [s * 1.0, 0, 0], a + up * .80 + [s * 1.7, 0, 0]]
        g.tube(q, [.075, .06, .05, .05], 5, "steel", (.20, .24, .24), cap=False)
        c = q[-1] + [s * .3, -.02, 0]
        loft(g, (c, frame((s, 0, 0))), [[(-.10, -.05, -.5), (-.06, .06, -.5), (.06, .06, -.5), (.10, -.05, -.5)], [(-.24, -.08, -.1), (-.16, .12, -.1), (.16, .12, -.1), (.24, -.08, -.1)], [(-.2, -.08, .45), (-.1, .06, .45), (.1, .06, .45), (.2, -.08, .45)]], "steel", None, (.24, .27, .28))
        shine(g, [c + [-.38, -.10, -.17], c + [.4, -.10, -.17], c + [.4, -.10, .17], c + [-.38, -.10, .17]], (0, -1, 0))
        shine(g, [c + [-.3, -.16, -.10], c + [.34, -.16, -.10], c + [.4, -.09, -.18], c + [-.38, -.09, -.18]], (0, -.4, -1))
        cap(g, c + [.0, .08, 0], (1.05, .24, .42), None, (3, 2), .05, seed=int(z * 2))
    busy.append((p[0], z, 1.6))


def traffic_light(z, u, side=-1, h=3.6, on=0, arm=3.0):
    """Red, amber, green: each lamp with its hood."""
    p, g, T = ground(z, u), props[chunk(z)], (.12, .13, .12)
    g.tube([p - [0, 1, 0], p + [0, h, 0], p + [side * .5, h + .45, 0], p + [side * arm, h + .55, 0]], [.11, .09, .08, .06], 6, "steel", T, cap=False)
    for q, k in ((p + [side * arm * .94, h + .25, -.08], 0), (p + [-side * .30, h - 1.2, -.08], 1)):
        n0 = len(g.f)
        g.box(q + [0, -.45, 0], (.42, 1.15, .28), "steel", T, None, 0)
        for j, c in enumerate((REDL, (1, .62, .08), (.10, .95, .35))):
            m = q + [0, -.10 - j * .35, -.15]
            t = [m + [.13 * math.cos(a), .13 * math.sin(a), 0] for a in np.arange(6) * 1.0472]
            lit_ = (j == (on + k) % 3)
            if lit_:
                g.face((t if newell(np.array(t))[2] < 0 else t[::-1]), [(LAMP_UV[0] + .001 * i, LAMP_UV[1]) for i in range(6)], c)
            else:
                plain(g, t, (0, 0, -1), "steel", tuple(np.array(c) * .22))
            for a0, a1 in ((.2, 1.2), (1.2, 1.95), (1.95, 2.95)):
                e0, e1 = [np.array([.16 * math.cos(a), .16 * math.sin(a), 0]) for a in (a0, a1)]
                f = [m + e0, m + e1, m + e1 + [0, 0, -.24], m + e0 + [0, 0, -.24]]
                for sg in (-1, 1):
                    plain(g, f, (e0 + e1) * sg, "steel", T)
        cap(g, q + [0, .12, 0], (.5, .28, .42), None, (2, 2), .04, seed=int(z + j))
        if k == 0:
            moves(g, n0, 20 + (z * .37) % 1, lambda v: (q[1] + .3 - v[1]) / 1.4)
    cap(g, p + [side * arm * .5, h + .56, 0], (arm * .8, .14, .16), None, (5, 2), .02, seed=int(z))
    busy.append((p[0], z, 1.8))


def street_sign(z, u, name="plaza", h=2.4, yaw=0.0):
    p, g, R = ground(z, u), props[chunk(z)], rot_y(yaw)
    g.tube([p - [0, 1, 0], p + [0, h + .7, 0]], .05, 6, "steel", STEEL)
    for s in (-1, 1):
        q = [p + R @ np.array([a, h + b, s * .06]) for a, b in ((-1.1, 0), (1.1, 0), (1.1, .55), (-1.1, .55))]
        board(g, q if s < 0 else [q[1], q[0], q[3], q[2]], R[:, 2] * s, name, .12)
    cap(g, p + [0, h + .56, 0], (2.2, .2, .2), R, (5, 2), .02, seed=int(z))


def wires(a, b, sag=2.0, n=3, r=.03, apart=.5, torn=False, tint=(.05, .05, .07)):
    """Lines hanging from a to b, or torn off halfway."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    side = unit(np.cross(b - a, UPV)) * apart
    for k in range(n):
        t = np.linspace(0, 1, 9)
        p = a + side * (k - (n - 1) / 2) + (b - a) * t[:, None] - UPV * (4 * sag * (t * (1 - t)))[:, None] * (1 + .12 * k)
        if torn and k == n - 1:
            p = np.concatenate([p[:4], p[3] + (np.array([[0, -1.2, 0], [0, -2.6, 0], [0, -3.8, 0]]) + unit(b - a) * np.array([[.5], [.7], [.6]]))])
        props[chunk((a[2] + b[2]) / 2)].tube(p, r, 3, "steel", tint, cap=False)


def crane(z, u, h=46.0, jib=40.0, back=13.0, yaw=0.0, load=16.0, tint=(1.0, .42, .03)):
    """A tower crane: latticed mast, cab, jib with its ties, a load that hangs still."""
    p, g, R = ground(z, u), props[chunk(z)], rot_y(yaw)
    bars = lambda a, b, r=.05: g.tube([a, b], r, 3, "steel", tint, cap=False)
    C4 = [np.array([x, 0, y]) for x, y in ((-.9, -.9), (.9, -.9), (.9, .9), (-.9, .9))]
    n = int(h / 2.6)
    for k in range(n):
        y0, y1 = h * k / n - 1, h * (k + 1) / n - 1
        for i in range(4):
            a, b = p + R @ C4[i], p + R @ C4[(i + 1) % 4]
            bars(a + [0, y0, 0], a + [0, y1, 0], .085)
            bars(a + [0, y0, 0] if (k + i) % 2 else b + [0, y0, 0], b + [0, y1, 0] if (k + i) % 2 else a + [0, y1, 0], .04)
            bars(a + [0, y1, 0], b + [0, y1, 0], .04)
    t = p + [0, h - 1, 0]
    V_ = lambda x, y, z_: t + R @ np.array([x, y, z_], float)
    head = V_(0, 8.0, 0)
    for i in range(4):
        bars(t + R @ (C4[i] * .8), head, .08)
    for x0, x1 in ((0, jib), (0, -back)):  # three chords and their zigzag
        m = int(abs(x1) / 2.4)
        xs = np.linspace(x0, x1, m + 1)
        taper = lambda x: 1 - .45 * abs(x) / max(jib, 1)
        for a, b in zip(xs[:-1], xs[1:]):
            A = [V_(a, .3, -.7), V_(a, .3, .7), V_(a, .3 + 1.5 * taper(a), 0)]
            B_ = [V_(b, .3, -.7), V_(b, .3, .7), V_(b, .3 + 1.5 * taper(b), 0)]
            M_ = V_((a + b) / 2, .3 + 1.5 * taper((a + b) / 2), 0)
            for i in range(3):
                bars(A[i], B_[i], .06)
            for i in (0, 1):
                bars(A[i], M_, .035), bars(M_, B_[i], .035)
            bars(A[0], B_[1], .03)
    for x in (jib * .42, jib * .85, -back * .9):
        g.tube([head, V_(x, 1.9, 0)], .045, 3, "steel", DARK, cap=False)
    for k in range(3):
        g.box(V_(-back + 1.0 + k * .95, -.6, 0), (.85, 2.6, 1.6), "roof", CON, R, .06)
    loft(g, (V_(1.6, -1.2, 1.3), R), [[(-.8, -1, -.7), (-.8, .9, -.6), (.8, .9, -.6), (.9, -.2, -.7), (.7, -1, -.7)], [(-.8, -1, .7), (-.8, .9, .7), (.8, .9, .7), (.9, -.2, .7), (.7, -1, .7)]], "steel", lambda i, k: (.10, .16, .20) if k in (2, 3) else tint, tint)
    cap(g, V_(1.6, -.35, 1.3), (1.7, .4, 1.5), R, (3, 3), .1, seed=3)
    x = jib * .62
    g.box(V_(x, .12, 0), (1.2, .3, 1.3), "steel", DARK, R, 0)
    q = V_(x, -load, 0)
    for s in (-.25, .25):
        g.tube([V_(x + s, 0, 0), q + R @ np.array([s * .3, .8, 0])], .03, 3, "steel", DARK, cap=False)
    g.lathe([(0, 0), (.25, .15), (.25, .7), (0, .85)], q, 7, "steel", tint)
    for s in (-1, 1):
        g.tube([q, q + R @ np.array([s * 2.2, -1.9, 0])], .025, 3, "steel", DARK, cap=False)
    for k in range(3):
        g.beam(q + R @ np.array([-3, -2.05 - k * .32, .25 * (k - 1)]), q + R @ np.array([3, -2.05 - k * .32, .25 * (k - 1)]), .22, .28, "steel", (.52, .20, .10), (0, 1, 0), 0)
    cap(g, q + [0, -1.92, 0], (6, .25, .6), R, (6, 2), .04, seed=2)
    shine(g, [head + [-.2, .1, -.12], head + [.2, .1, -.12], head + [.2, .5, -.12], head + [-.2, .5, -.12]], (0, 0, -1), REDL)
    busy.append((p[0], z, 4))
    return p


def kinds():
    """Runs after the first export: hands every face's kind to the shader in a third UV set, and cuts the light far version out of the same faces, with the same place on the lightmap."""
    out, mid, more = [], [], []
    fine_mat = bpy.data.materials.new("PropsFine")
    for i, o in P_OBJ:
        me, g = o.data, props[i]
        me.materials.append(fine_mat)
        n = len(me.loops)
        cell, col = np.full((n, 2), (-1.0, 0.0), np.float32), np.empty(n * 4, np.float32)
        ca = me.color_attributes["Col"]
        ca.data.foreach_get("color", col)
        col = col.reshape(-1, 4)
        kind, keep, k = getattr(g, "kind", {}), MASS.get(id(g), set()), 0
        heaps, stays_ = FAR_HEAP.get(id(g), set()), FAR_KEEP.get(id(g), set())
        lo, hi = (STRIP["snow"] + .0) / 8, (STRIP["snow"] + 1.0) / 8
        tag = np.zeros(len(me.polygons), bool)
        for f, uv in enumerate(g.uv):
            m = len(uv)
            if f in kind:
                a, roll, al = kind[f]
                cell[k:k + m] = (a, roll)
                col[k:k + m, 3] = al[::-1]
            elif lo < uv[0][1] < hi and np.abs(np.array(g.tint[f]) - ICICLE).max() > .004:
                cell[k:k + m] = (-2, 0)
            if f in heaps:
                cell[k:k + m, 1] = 1
            elif f in stays_ and cell[k, 0] == -1:
                cell[k:k + m, 1] = 2
            tag[f] = f in keep
            k += m
        assert k == n, (o.name, k, n)
        ca.data.foreach_set("color", np.clip(col, 0, 1).ravel())
        me.uv_layers.new(name="Cell")
        me.uv_layers["Cell"].data.foreach_set("uv", cell.ravel())
        me.uv_layers.active = me.uv_layers["UVMap"]
        size = np.empty(len(me.polygons))
        me.polygons.foreach_get("area", size)
        fine = FINE.get(id(g), set())
        stay = STAYS.get(id(g), set())
        half = np.array([tag[f] or f in stay or size[f] > (2.0 if f in fine else .45) for f in range(len(tag))])
        low = LOW.get(id(g), {})
        lo1, lo2, gone = [np.isin(np.arange(len(tag)), list(q)) for q in ([f for f in low if low[f] == 1], [f for f in low if low[f] == 2], GONE.get(id(g), []))]
        who = OWNER.get(id(g), {})
        for f in np.nonzero((half & ~gone & ~lo2) | lo1)[0]:
            SEEN_MID[who.get(int(f), "-")] = SEEN_MID.get(who.get(int(f), "-"), 0) + len(g.f[f]) - 2
        full = ~(lo1 | lo2)
        for f in np.nonzero((tag & full) | lo2)[0]:
            SEEN_MASS[who.get(int(f), "-")] = SEEN_MASS.get(who.get(int(f), "-"), 0) + len(g.f[f]) - 2
        # one mesh for two grades: first what the middle distance needs too, then the fine things. The middle grade draws only the first part (CityBuild.Place)
        me.polygons.foreach_set("material_index", np.where(half & ~gone & full, 0, 1).astype(np.int32))
        cz_ = np.empty(len(me.polygons) * 3, np.float32)
        me.polygons.foreach_get("center", cz_)
        late = -cz_.reshape(-1, 3)[:, 1] > ZB + i * 100 + 50
        for store, name, on in [(st_, nm + b_, on_ & h_) for st_, nm, on_ in ((out, "Mass", (tag & full) | lo2), (mid, "Mid", lo1), (more, "Props", full & late)) for b_, h_ in (("", ~late), ("B", late)) if nm != "Props" or b_]:
            if on.any():
                c = o.copy()
                c.data = me.copy()
                c.name = c.data.name = f"{name}_{i:02d}"
                scene.collection.objects.link(c)
                b = bmesh.new()
                b.from_mesh(c.data)
                b.faces.ensure_lookup_table()
                bmesh.ops.delete(b, geom=[b.faces[f] for f in range(len(on)) if not on[f]], context="FACES")
                bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context="VERTS")
                b.to_mesh(c.data)
                b.free()
                store.append((i, c))
        full &= ~late
        if not full.any():  # it must not be empty: the light needs its name
            full[np.nonzero(~(lo1 | lo2))[0][:1]] = True
        if not full.all():
            b = bmesh.new()
            b.from_mesh(me)
            b.faces.ensure_lookup_table()
            bmesh.ops.delete(b, geom=[b.faces[f] for f in np.nonzero(~full)[0]], context="FACES")
            bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context="VERTS")
            b.to_mesh(me)
            b.free()
    exec(compile((ROOT / "tools/slopes/whiteout_city_seen.py").read_text(encoding="utf-8"), "whiteout_city_seen.py", "exec"), globals())
    dark = part([o for _, o in P_OBJ + more], [o for _, o in tiles])
    export(f"{PRE}Shade", dark, "OFF")
    for _, o in P_OBJ + more:  # Unity numbers the parts as they come: what the middle distance needs has to come first
        b = bmesh.new()
        b.from_mesh(o.data)
        b.faces.sort(key=lambda f: f.material_index)
        b.to_mesh(o.data)
        b.free()
    export(f"{PRE}Props", [o for _, o in P_OBJ] + [o for _, o in more], "FACE")
    (OUT / "grades.json").write_text(json.dumps({o.name: int(sum(q.loop_total - 2 for q in o.data.polygons if q.material_index == 0)) for _, o in P_OBJ + more}), encoding="utf-8")
    say("bare grade", sorted(((t, n) for n, t in SEEN_MASS.items()), reverse=True)[:14])
    say("middle grade", sorted(((t, n) for n, t in SEEN_MID.items()), reverse=True)[:22])
    return out, mid


# where the triangles go: every part's own share, without what it calls
SPENT, STACK_ = {}, [0]
OWNER, SEEN_MID, SEEN_MASS = {}, {}, {}
FINE = {}  # faces nobody misses from 130 m: id(geo) -> set of face numbers
SMALL = {"House.fire_escape", "House.coolers", "House.dish", "wires", "street_sign", "office", "metro", "lumps", "wreck"}


def tally(name, fn):
    def run(*a, **k):
        for g in (props.values() if isinstance(props, dict) else props):
            g.total_ = getattr(g, "total_", 0) + sum(len(f) - 2 for f in g.f[getattr(g, "seen_", 0):])
            g.seen_ = len(g.f)
        from_ = [len(g.f) for g in (props.values() if isinstance(props, dict) else props)]
        a0 = sum(g.total_ for g in (props.values() if isinstance(props, dict) else props))
        STACK_.append(0)
        r = fn(*a, **k)
        for g in (props.values() if isinstance(props, dict) else props):
            g.total_ += sum(len(f) - 2 for f in g.f[g.seen_:])
            g.seen_ = len(g.f)
        d = sum(g.total_ for g in (props.values() if isinstance(props, dict) else props)) - a0
        for g, a in zip((props.values() if isinstance(props, dict) else props), from_):
            o_ = OWNER.setdefault(id(g), {})
            for f in range(a, len(g.f)):
                o_.setdefault(f, name)
        if name in SMALL:
            for g, a in zip((props.values() if isinstance(props, dict) else props), from_):
                FINE.setdefault(id(g), set()).update(range(a, len(g.f)))
        own = d - STACK_.pop()
        STACK_[-1] += d
        n, t = SPENT.get(name, (0, 0))
        SPENT[name] = (n + 1, t + own)
        return r
    return run


for n_ in ("tenement", "deco", "slabblock", "curtain", "brute", "shell_house", "car", "mound", "wreck", "tram", "lamp_post", "traffic_light", "street_sign", "wires", "crane", "cornice", "belt", "parapet", "roof_things"):
    globals()[n_] = tally(n_, globals()[n_])
for n_ in ("ring", "lid", "walls_", "edges", "slabbox", "piers", "balconies", "fire_escape", "coolers", "tank", "plant", "duct", "mast", "dish", "chimney", "bill", "blade", "fascia", "drift", "body"):
    if n_ != "edges":
        setattr(House, n_, tally("House." + n_, getattr(House, n_)))
