"""Runaway Express: how its railway is built. Cut stone, riveted steel, track, settled snow, lamps and boards. Run by runaway_express_dress.py inside slope_build.py's own names."""
import rails_train as rt
STONES = json.loads((ROOT / "tools/slopes/rails_stones.json").read_text())
OXIDE, IRON, TIMBER, PALE = (.46, .135, .08), (.15, .16, .18), (.92, .86, .80), (1.0, .97, .91)
ASH = (.86, .83, .80)
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)
UPV = np.array([0, 1.0, 0])
yard, yard_far = {i: rt.Stock() for i in range(N)}, {i: rt.Stock(False) for i in range(N)}  # wagons that stand, and painted boards: they use the trains' own picture


def one_stone(g, q, out, seed=0, tint=(1, 1, 1)):
    """A face that is a single cut stone, its joints at its own edges. Corners go round; the first edge is the long one."""
    q = np.asarray(q, float)
    n = np.cross(q[1] - q[0], q[2] - q[0])
    if np.linalg.norm(n) < 1e-7:
        return
    if n @ np.asarray(out, float) < 0:
        q = q[[1, 0, 3, 2]]
    u0, u1, v0, v1 = STONES[int(abs(seed) * 7 + 3) % len(STONES)]
    g.face(q, [(u0 + .001, (2 + v0) / 8 + .0012), (u1 - .001, (2 + v0) / 8 + .0012), (u1 - .001, (2 + v1) / 8 - .0012), (u0 + .001, (2 + v1) / 8 - .0012)], tint)


class Cut:
    """Ashlar in one upright frame: a along the wall, y up (metres of the world), s through it. Courses lie level, two metres to a picture, whatever the outline."""

    rows = 2.0  # so many metres of the wall to one picture of stones

    def __init__(self, g, origin, A, S, tint=ASH):
        self.g, self.o, self.A, self.S, self.tint = g, np.asarray(origin, float) * [1, 0, 1], unit(np.asarray(A, float) * [1, 0, 1]), unit(np.asarray(S, float) * [1, 0, 1]), tint

    def P(self, a, y, s):
        return self.o + self.A * a + UPV * y + self.S * s

    def geo(self, p):
        return self.g if self.g is not None else props[chunk(p[2])]

    def poly(self, pts, s, look, tint=None):
        """A convex outline (a, y) at depth s."""
        pts = [tuple(map(float, p)) for p in pts]
        lo, hi = min(p[1] for p in pts), max(p[1] for p in pts)
        t = np.array(self.tint if tint is None else tint)
        R = self.rows
        for k in range(math.floor(lo / R + 1e-6), math.ceil(hi / R - 1e-6)):
            q = pts
            for lim, sg in ((R * k, 1), (R * k + R, -1)):
                r = []
                for i, p in enumerate(q):
                    b = q[(i + 1) % len(q)]
                    pin, bin_ = (p[1] - lim) * sg >= -1e-7, (b[1] - lim) * sg >= -1e-7
                    if pin:
                        r.append(p)
                    if pin != bin_:
                        w = (lim - p[1]) / (b[1] - p[1])
                        r.append((p[0] + (b[0] - p[0]) * w, lim))
                q = r
            q = [p for i, p in enumerate(q) if math.dist(p, q[i - 1]) > 1e-4]
            if len(q) < 3:
                continue
            P = np.array([self.P(a, y, s) for a, y in q])
            uv = [(a / (2 * R) + (k * .377) % 1, (2.004 + .992 * (y - R * k) / R) / 8) for a, y in q]
            n = sum(np.cross(P[i] - P[0], P[i + 1] - P[0]) for i in range(1, len(P) - 1))
            if np.linalg.norm(n) < 1e-6:
                continue
            if n @ self.S * look < 0:
                P, uv = P[::-1], uv[::-1]
            self.geo(P.mean(0)).face(P, uv, tuple(t * (.93 + .10 * ((k * 5) % 7) / 6)))

    def wall(self, a0, a1, y0, top, s, look, arches=(), wide=7.0, tint=None, touch=False):
        """top and y0: metres or functions of a; arches: (middle, radius, springing height)."""
        f, b = top if callable(top) else (lambda a: top), y0 if callable(y0) else (lambda a: y0)
        cut = {a0, a1}
        for c, r, sp in arches:
            cut |= {c - r * math.cos(t) for t in np.linspace(0, math.pi, max(9, int(r * 1.6)) | 1)}
        cut = sorted(q for q in cut if a0 <= q <= a1)
        full = [cut[0]]
        for q in cut[1:]:
            n, p = max(1, math.ceil((q - full[-1]) / wide)), full[-1]
            full += [p + (q - p) * (i + 1) / n for i in range(n)]
        for p, q in zip(full[:-1], full[1:]):
            if q - p < 1e-4:
                continue
            m = (p + q) / 2
            hole = next((h for h in arches if abs(m - h[0]) < h[1]), None)
            low = (lambda a: hole[2] + math.sqrt(max(0.0, hole[1] ** 2 - (a - hole[0]) ** 2))) if hole else b
            if f(p) > low(p) + .02 or f(q) > low(q) + .02:
                c = [(p, low(p)), (q, low(q)), (q, max(f(q), low(q))), (p, max(f(p), low(p)))]
                self.poly(c, s, look, tint)
                if touch:
                    e = [self.P(*w, s) for w in c]
                    turn_to(walls[chunk(np.mean(e, 0)[2])], e, self.S * look, "stone")

    def soffit(self, c, r, sp, s0, s1, foot, tint=None, dark=1.0):
        """The inside of an arch, and of the walls it stands on down to `foot` (None: the arch alone)."""
        n = max(4, int(round(math.pi * r / 4)) * 2)
        t, tint = np.linspace(0, math.pi, n + 1), tuple(np.array(self.tint if tint is None else tint) * dark)
        for i in range(n):
            p, q = [(c - r * math.cos(k), sp + r * math.sin(k)) for k in t[i:i + 2]]
            P = np.array([self.P(*p, s0), self.P(*p, s1), self.P(*q, s1), self.P(*q, s0)])
            v1 = min(1.0, math.pi * r / n / 2)
            uv = [(s0 / 4, 2.004 / 8), (s1 / 4, 2.004 / 8), (s1 / 4, (2.004 + .992 * v1) / 8), (s0 / 4, (2.004 + .992 * v1) / 8)]
            if np.cross(P[1] - P[0], P[2] - P[0]) @ (self.P(c, sp, (s0 + s1) / 2) - P.mean(0)) < 0:
                P, uv = P[::-1], uv[::-1]
            self.geo(P.mean(0)).face(P, uv, tint)
        if foot is not None:
            for a, look in ((c - r, 1), (c + r, -1)):
                Cut(self.g, self.P(a, 0, 0), self.S, self.A, tint).wall(min(s0, s1), max(s0, s1), foot, sp, 0, look)

    def ring(self, c, r, sp, s, look, h=.75, out=.20, n=None, tint=PALE):
        """Cut stones round an arch, every other one longer, and a keystone that stands out."""
        n = (n or max(9, int(math.pi * r / .9))) | 1
        t = np.linspace(0, math.pi, n + 1)
        g = self.geo(self.P(c, sp, s))
        for k in range(n):
            key = k == n // 2
            H, O = (h * 1.45, out * 1.7) if key else (h * (1.0 if k % 2 else 1.22), out)
            a, b = t[k] + .006, t[k + 1] - .006
            Q = lambda w, d, e: self.P(c - (r + d) * math.cos(w), sp + (r + d) * math.sin(w), s + look * e)
            sh = tuple(np.array(tint) * (.86 + .14 * ((k * 5) % 7) / 6))
            one_stone(g, [Q(a, -.03, O), Q(b, -.03, O), Q(b, H, O), Q(a, H, O)], self.S * look, k, sh)
            rad = Q((a + b) / 2, 1, 0) - Q((a + b) / 2, 0, 0)
            one_stone(g, [Q(a, -.03, O), Q(b, -.03, O), Q(b, -.03, -.05), Q(a, -.03, -.05)], -rad, k, sh)
            one_stone(g, [Q(a, H, O), Q(b, H, O), Q(b, H, -.02), Q(a, H, -.02)], rad, k, sh)
            if key:
                for w, sg in ((a, -1), (b, 1)):
                    one_stone(g, [Q(w, -.03, O), Q(w, H, O), Q(w, H, 0), Q(w, -.03, 0)], (Q(b, 0, 0) - Q(a, 0, 0)) * sg, k, sh)

    def course(self, a0, a1, y, s, look, h=.5, out=.3, back=.0, long=1.3, tint=PALE, both=False, touch=False):
        """A row of dressed stones that stands out from the wall: cornice, coping, string course. y: its foot, may follow a function of a. back: how far it reaches behind the face."""
        f = y if callable(y) else (lambda a: y)
        n = max(1, int(round(abs(a1 - a0) / long / 1.75)))
        for k in range(n):
            a, b = a0 + (a1 - a0) * k / n + .012, a0 + (a1 - a0) * (k + 1) / n - .012
            sh = tuple(np.array(tint) * (.86 + .14 * ((k * 5 + int(abs(a0) * 3)) % 7) / 6))
            Q = lambda w, d, e: self.P(w, f(w) + d, s + look * e)
            g, z = self.geo(Q((a + b) / 2, 0, 0)), k + a0
            one_stone(g, [Q(a, 0, out), Q(b, 0, out), Q(b, h, out), Q(a, h, out)], self.S * look, z, sh)
            one_stone(g, [Q(a, 0, out), Q(b, 0, out), Q(b, 0, -back), Q(a, 0, -back)], -UPV, z, tuple(np.array(sh) * .8))
            one_stone(g, [Q(a, h, out), Q(b, h, out), Q(b, h, -back), Q(a, h, -back)], UPV, z, sh)
            if touch:
                turn_to(walls[chunk(Q(a, 0, 0)[2])], [Q(a, h, out), Q(b, h, out), Q(b, h, -back), Q(a, h, -back)], UPV, "stone")
            if both:
                one_stone(g, [Q(a, 0, -back), Q(b, 0, -back), Q(b, h, -back), Q(a, h, -back)], -self.S * look, z, sh)
            for w, sg in ((a, -1), (b, 1)):
                if (k == 0 and sg < 0) or (k == n - 1 and sg > 0):
                    one_stone(g, [Q(w, 0, out), Q(w, 0, -back), Q(w, h, -back), Q(w, h, out)], self.A * sg * np.sign(a1 - a0), k, sh)

    def pier(self, a, half, y0, top, s, look, out=.5, cap=True, tint=None):
        """A pilaster: three faces and a cap."""
        t = tuple(np.minimum(1, np.array(self.tint if tint is None else tint) * 1.05))
        self.wall(a - half, a + half, y0, top, s + look * out, look, tint=t)
        side = Cut(self.g, self.P(a, 0, 0), self.S, self.A, t)
        for sg in (-1, 1):
            side.wall(min(s, s + look * out), max(s, s + look * out), y0, top, sg * half, sg)
        if cap:
            Cut(self.g, self.P(a, 0, 0), self.A, self.S).course(-half - .18, half + .18, top - .05, s, look, .42, .18 + out, .1, long=half * 2 + 1)


# ---- snow that has settled -----------------------------------------------------
def drift(P, want=UP, hard=False, tone=.5, angle=60):
    """A sheet of snow; it is lit, shaded and drawn as the mountain's own snow is (RailsBasalt.shader, blue .5)."""
    v, f = sheet(np.asarray(P, float))
    stone(v, toward(v, f, want), .5, np.full(len(v), tone), hard=hard, angle=angle)


ROOF = ((-1.04, -.34), (-1.12, .10), (-.72, .76), (.02, 1.0), (.74, .74), (1.12, .08), (1.04, -.34))


def heap(line, side, half, high, seed=0, prof=ROOF, step=None):
    """Snow along a line of points: rounded, uneven, hanging over both edges. side: which way is across; half and high may change along it."""
    L = np.asarray(line, float)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))])
    n = max(4, int(d[-1] / (step or max(.9, float(np.max(half)) * 1.1))) + 1)
    t = np.linspace(0, d[-1], n)
    C = np.stack([np.interp(t, d, L[:, i]) for i in range(3)], 1)
    side = np.tile(unit(side), (n, 1))
    half, high = np.full(n, float(half)), np.full(n, float(high))
    big = high * (1 + .30 * noise(t, t * 0 + seed, 4.0, seed) + .16 * noise(t, t * 0 + seed, 1.7, seed + 3))
    P = np.zeros((n, len(prof), 3))
    for j, (a, b) in enumerate(prof):
        wob = 1 + .07 * noise(t, t * 0 + j * 3.1, 2.2, seed + 7)
        down = b * big if b > 0 else b * high * (1 + .8 * noise(t, t * 0 + j, 2.0, seed + 11))
        P[:, j] = C + side * (a * half * wob)[:, None] + UPV * down[:, None]
    for k in (0, -1):  # both ends round off
        P[k] = C[k] + (P[k] - C[k]) * [1, .35, 1] - [0, .10, 0]
    drift(P)


def snow_deck(d, over=.30, hang=.75, step=3.0, seed=0, side_low=None):
    """The drifted road on top of a deck: exactly the surface the course knows, and past its two banks a rounded crest that hangs over what carries it."""
    zz = np.linspace(d["z0"], d["z1"], int((d["z1"] - d["z0"]) / step) + 1)
    k = 2.2 / d["w"]
    q = np.array([-1, -1 + k * .33, -1 + k * .66, -1 + k, -.33, .33, 1 - k, 1 - k * .66, 1 - k * .33, 1])
    rows = []
    for z in zz:
        x, y = float(vc.centre(z)) + float(d["u"](z)), float(d["y"](z))
        in_ = np.stack([x + q * d["w"], y + vc.S.deck_bank(d, q, np.full(len(q), z)), np.full(len(q), z)], 1)
        b = float(vc.S.deck_bank(d, 1.0, z))
        ends = []
        for s in (-1, 1):
            w = 1 + .5 * float(noise(z, s * 9.0, 5, seed))
            ends.append(np.array([[x + s * (d["w"] + a * w), y + h, z] for a, h in ((over * .75, b * .97 + .02), (over * 1.35 + b * .10, b * .62), (over * 1.45 + b * .08, b * .22 - .15), (over, -hang * w), (over - .5, -hang * w + .05))]))
        rows.append(np.concatenate([ends[0][::-1], in_, ends[1]]))
    P = np.array(rows)
    m = len(ends[0])
    drift(P)
    T = P[:, m - 3:m + len(q) + 3]
    for a in range(len(zz) - 1):
        w = walls[chunk(zz[a])]
        for j in range(T.shape[1] - 1):
            turn_to(w, [T[a, j], T[a + 1, j], T[a + 1, j + 1], T[a, j + 1]], (0, 1, 0), "stone")
    for e, s in ((0, -1), (-1, 1)):  # its two ends
        v = np.stack([P[e], P[e] * [1, 0, 1] + UPV * min(P[e][0][1], P[e][-1][1])])
        drift(v, lambda c, s=s: np.tile([0, 0, float(s)], (len(c), 1)))


def strap(g, a, b, w, look, tint=IRON):
    """A flat iron, seen from both sides: a brace of a lattice."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    s = unit(np.cross(b - a, look)) * w / 2
    for e in (-1, 1):
        turn_to(g, [a - s, a + s, b + s, b - s], np.asarray(look, float) * e, "steel", tint, b - a)


def bar(g, a, b, w, h, strip="steel", tint=IRON, up=(0, 1, 0), ends=False):
    """A long piece whose ends sit in something else: four faces."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    M = frame(b - a, up)
    c = [M[:, 0] * x * w / 2 + M[:, 1] * y * h / 2 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4):
        j = (i + 1) % 4
        turn_to(g, [a + c[i], a + c[j], b + c[j], b + c[i]], c[i] + c[j], strip, tint, b - a)
    if ends:
        for p, s in ((a, -1), (b, 1)):
            turn_to(g, [p + q for q in c], (b - a) * s, strip, tint)


# ---- track ---------------------------------------------------------------------
def track(a, b, step=.80, sleepers=True, seed=0):
    """Rails with head and foot on sleepers that sit in blown snow. a, b: the head of the rails, in the middle."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = unit(b - a)
    s = unit(np.cross(UPV, t))
    n = np.cross(t, s)
    L = float(np.linalg.norm(b - a))
    m = max(1, int(abs(b[2] - a[2]) / 40))
    for k in range(m):
        p, q = a + (b - a) * k / m, a + (b - a) * (k + 1) / m
        g = props[chunk((p[2] + q[2]) / 2)]
        for c in (s * .74, -s * .74):
            bar(g, p + c - n * .025, q + c - n * .025, .075, .05, "steel", (.95, .93, .92), n)
            bar(g, p + c - n * .10, q + c - n * .10, .13, .10, "steel", (.34, .20, .14), n)
    if sleepers:
        r = np.random.default_rng(int(abs(a[2]) + seed))
        for k in np.arange(step / 2, L, step):
            p = a + t * k - n * .23 + s * r.uniform(-.05, .05)
            c = [p + s * x * 1.28 + n * y * .07 + t * z * .12 for x, y, z in ((-1, 1, -1), (1, 1, -1), (1, 1, 1), (-1, 1, 1), (-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1))]
            tint = tuple(np.array((.62, .54, .50)) * r.uniform(.75, 1.1))
            g = props[chunk(p[2])]
            for q, o in (((0, 1, 2, 3), n), ((0, 1, 5, 4), -t), ((3, 2, 6, 7), t), ((0, 3, 7, 4), -s), ((1, 2, 6, 5), s)):
                turn_to(g, [c[i] for i in q], o, "beam", tint, s)


def bed(a, b, half, up=(), seed=0, step=2.6):
    """Snow over the ballast, from wall to wall: worn low between and beside the rails, banked up against the walls. up: where the tracks lie across it."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = unit(b - a)
    s = unit(np.cross(UPV, t))
    zz = np.linspace(0, float(np.linalg.norm(b - a)), int(np.linalg.norm(b - a) / step) + 1)
    q = sorted({-half, half, *(m + d for m in up for d in (-2.2, -1.2, 0, 1.2, 2.2) if abs(m + d) < half - .5), -half + 1.0, half - 1.0})
    P = np.zeros((len(zz), len(q), 3))
    for j, w in enumerate(q):
        near = min([abs(w - m) for m in up] or [9])
        y = -.27 + (.16 if near > 2 else 0) + 1.0 * float(smooth(half - 1.7, half, abs(w))) ** 1.4 * (1 + .6 * noise(zz, zz * 0 + np.sign(w) * 9, 6, seed)) + .06 * noise(zz, zz * 0 + w, 2.4, seed + 2)
        P[:, j] = a + t * zz[:, None] + s * w + UPV * y[:, None]
    drift(P, hard=True)


def icicles(line, seed, count, out=(0, 0, 0), long=1.0):
    r = np.random.default_rng(seed)
    L = np.asarray(line, float)
    for _ in range(count):
        k = r.uniform(0, len(L) - 1.001)
        p = L[int(k)] + (L[int(k) + 1] - L[int(k)]) * (k % 1) + np.asarray(out) * r.uniform(.3, 1)
        ln = r.uniform(.35, 1.15) * (1.8 if r.random() < .2 else 1) * long
        props[chunk(p[2])].lathe([(0, -ln), (.04 + ln * .025, -ln * .45), (.07 + ln * .05, .15)], p, 3, "snow", (.74, .87, .95))


# ---- lamps, boards -------------------------------------------------------------
GLOWS = []  # what the glow shader draws: place, radius, colour, rhythm, start, share of it, flashing
WARM = (1.0, .62, .26)


def glow(p, r=1.1, col=WARM, period=0.0, start=0.0, share=0.0, flash=0):
    GLOWS.append([*np.round(np.asarray(p, float), 3).tolist(), r, *col, round(period, 6), round(start % 1, 4), round(share, 4), flash])


def lantern(p, out, strength=9):
    """A gas lantern on a bracket: a small iron house with glowing panes."""
    p, out = np.asarray(p, float), unit(np.asarray(out, float) * [1, 0, 1])
    g = props[chunk(p[2])]
    c = p + out * .42
    g.tube([p, p + out * .2 + [0, .10, 0], c + [0, .62, 0]], .028, 5, "steel", IRON, cap=False)
    R = frame(out)
    g.lathe([(.05, .52), (.06, .44), (.21, .34), (.22, .30), (.17, .30)], c, 6, "steel", IRON, R)
    g.lathe([(.0, -.16), (.10, -.14), (.115, -.08)], c, 6, "steel", IRON, R)
    a = np.arange(7) / 6 * 2 * math.pi
    lo, hi = [[c + R @ np.array([math.cos(q) * r, y, math.sin(q) * r]) for q in a] for r, y in ((.11, -.08), (.165, .30))]
    for k in range(6):
        shine(g, [lo[k], lo[k + 1], hi[k + 1], hi[k]], (lo[k] + lo[k + 1]) / 2 - c - [0, -.08, 0], (1.0, .86, .62))
    glow(c + [0, .1, 0], 1.25)
    LAMPS.append([*(c + out * .8).round(2).tolist(), strength, 16, 2])


def lamp_post(z, u, out=(0, 0, 1), high=4.2):
    p = X3(z, u, -.6)
    g = props[chunk(z)]
    g.lathe([(.20, 0), (.20, .9), (.13, 1.05), (.10, 1.3), (.065, 1.5), (.055, high), (.09, high + .05), (.03, high + .25)], p, 7, "steel", IRON)
    lantern(p + [0, high - .35, 0], out)
    lantern(p + [0, high - .35, 0], -np.asarray(out, float))
    busy.append((p[0], p[2], 1.5))


def board(cell, c, out, wide, back=True, thick=.12, snow=True):
    """A painted board in an iron frame; whoever stands behind it reads it the right way round as well."""
    c, out = np.asarray(c, float), unit(out)
    x0, y0, x1, y1 = rt.CELLS[cell]
    h = wide * (y1 - y0) / (x1 - x0)
    side = unit(np.cross(UPV, out))
    for s in (1, -1) if back else (1,):
        o = out * s
        r = unit(np.cross(UPV, o)) * wide / 2  # Unity is left-handed: for whoever looks at it this points left
        q = [c + r - UPV * h / 2 + o * thick / 2, c - r - UPV * h / 2 + o * thick / 2, c - r + UPV * h / 2 + o * thick / 2, c + r + UPV * h / 2 + o * thick / 2]
        uv = [(u / rt.N, 1 - v / rt.N) for u, v in ((x0 + 2, y1 - 2), (x1 - 2, y1 - 2), (x1 - 2, y0 + 2), (x0 + 2, y0 + 2))]
        if np.cross(q[1] - q[0], q[2] - q[0]) @ o < 0:
            q, uv = q[::-1], uv[::-1]
        for y_ in (yard, yard_far):
            y_[chunk(c[2])].face(q, uv, (1, 1, 1))
    g = props[chunk(c[2])]
    for dy in (-h / 2 - .05, h / 2 + .05):
        bar(g, c - side * (wide / 2 + .1) + UPV * dy, c + side * (wide / 2 + .1) + UPV * dy, thick + .08, .12, "steel", IRON, ends=True)
    for s in (-1, 1):
        bar(g, c + side * s * (wide / 2 + .05) - UPV * h / 2, c + side * s * (wide / 2 + .05) + UPV * h / 2, thick + .08, .10, "steel", IRON, up=out)
    if snow:
        heap([c - side * (wide / 2) + UPV * (h / 2 + .1), c + side * (wide / 2) + UPV * (h / 2 + .1)], out, .13, .17, int(c[2]))
    return h


# ---- a mouth in the mountain ---------------------------------------------------
def mouth(c, out, tracks=(0.0,), span=(-6.0, 6.0), top=None, r=2.75, high=6.0, deep=13.0, lamps=True, name=None, seed=0, foot=-1.2):
    """A tunnel's portal: a wall that closes the opening from side to side and follows the ground behind it, arches with cut stones, pilasters, a cornice, snow on top.
    c: head of the rails in the wall's face; out: the way it looks; tracks: where they run across it; span: the wall's ends across it; top(a): how high the ground stands behind it."""
    out = unit(np.asarray(out, float) * [1, 0, 1])
    A = np.cross(UPV, out)
    m = Cut(None, c, A, out)
    y = float(c[1])
    crown = y + high
    sp = crown - r
    arches = [(t, r, sp) for t in tracks]
    lo, hi = min(tracks) - r - 1.55, max(tracks) + r + 1.55
    lo, hi = max(lo, span[0]) if lo - span[0] < 1.0 else lo, min(hi, span[1]) if span[1] - hi < 1.0 else hi
    flat = crown + 1.5  # over the arches it stands out and ends level
    m.wall(lo, hi, y + foot, flat, .45, 1, arches)
    for a, sg in ((lo, -1), (hi, 1)):
        Cut(None, m.P(a, 0, 0), out, A).wall(-.6, .45, y + foot, flat, 0, sg)
    runs_ = [(p, q) for p, q in ((span[0], lo), (hi, span[1])) if q - p > .15]
    for p, q in runs_:
        m.wall(p, q, y + foot, top, 0, 1, wide=2.5)
        m.course(p, q, top, 0, 1, .42, .28, .6)
        if q - p > 1:
            heap([m.P(a, top(a) + .40, -.12) for a in np.linspace(p, q, max(3, int((q - p) / 1.5)))], out, .52, .5, seed + int(p * 3))
    if max(top(a) for a in (lo, (lo + hi) / 2, hi)) > flat + .3:  # the ground stands higher behind: the wall goes on above the cornice, further back
        m.wall(lo, hi, flat - .2, lambda a: max(top(a), flat), 0, 1, wide=2.5)
        m.course(lo, hi, lambda a: max(top(a), flat), 0, 1, .42, .28, .6)
        heap([m.P(a, max(top(a), flat) + .40, -.12) for a in np.linspace(lo, hi, 7)], out, .52, .5, seed + 9)
    m.course(lo - .35, hi + .35, flat, .45, 1, .55, .42, 1.0, long=1.5)
    m.course(lo - .1, hi + .1, flat - 1.15, .45, 1, .28, .16, 0, long=1.8)
    for k in range(int((hi - lo) / .9)):  # small blocks carry the cornice
        p = m.P(lo + .45 + k * .9, flat - .18, .62)
        m.geo(p).box(p, (.34, .36, .40), "stone", PALE, np.stack([A, UPV, out], 1), 0)
    t_ = sorted(tracks)
    for a in (lo + .75, hi - .75, *((p + q) / 2 for p, q in zip(t_[:-1], t_[1:]))):
        m.pier(a, .62, y + foot, flat - 1.15, .45, 1, .34, cap=False)
        m.course(a - .8, a + .8, sp - .1, .45, 1, .34, .52, 0, long=1.7)
    for t in tracks:
        m.soffit(t, r, sp, -deep, .45, y + foot, dark=.62)
        m.ring(t, r, sp, .45, 1, .78, .19, n=13)
        e = [m.P(t + a, y + b, -deep + .2) for a, b in ((-r - .1, foot), (r + .1, foot), (r + .1, high + .1), (-r - .1, high + .1))]
        turn_to(m.geo(e[0]), e, out, "steel", (.004, .004, .005))
    heap([m.P(a, flat + .52, .22) for a in np.linspace(lo - .3, hi + .3, 9)], out, .66, .60, seed + 3)
    icicles([m.P(a, flat, .82) for a in np.linspace(lo, hi, 6)], seed + 5, 12, long=.9)
    if name:
        board(name, m.P((lo + hi) / 2, flat + 1.75, .50), out, min(4.6, hi - lo - 1))
    for t in (lo + .75, hi - .75) if lamps else ():
        lantern(m.P(t, y + 3.0, .80), out)
    return m, flat


# ---- riveted steel -------------------------------------------------------------
JOINTS = set()  # where two spans meet, one of them brings the frame


def truss(p, q, half=2.1, deep=4.6, panels=7, tint=OXIDE, seed=0):
    """One span of a deck bridge between two piers: two riveted lattice girders under the track, cross beams, wind bracing, a footway with a rail."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    t, side = (q - p) / panels, unit(np.cross(UPV, q - p))
    first = 1 if tuple(np.round(p, 1)) in JOINTS else 0
    JOINTS.add(tuple(np.round(q, 1)))
    dn, u, dark = -UPV * deep, unit(q - p), tuple(np.array(tint) * .72)
    for s in (-1, 1):
        o = side * s * half
        for k in range(panels):
            a, b = p + t * k + o, p + t * (k + 1) + o
            g = props[chunk((a[2] + b[2]) / 2)]
            bar(g, a, b, .42, .50, "siding", tint), bar(g, a + dn, b + dn, .42, .46, "siding", tint)
            strap(g, a, b + dn, .30, side, tint), strap(g, a + dn, b, .30, side, dark)
        for k in range(first, panels + 1):
            a = p + t * k + o
            g = props[chunk(a[2])]
            bar(g, a, a + dn, .30, .34, "siding", tint, u)
            for y, e in ((y, e) for y in (0, -deep) for e in (-1, 1)):  # gussets: plates riveted over the joints
                f = [a + side * e * .225 + u * x + UPV * (y + v) for x, v in (((-.75, .20), (.75, .20), (.42, -.66), (-.42, -.66)) if y == 0 else ((-.75, -.20), (.75, -.20), (.42, .66), (-.42, .66)))]
                turn_to(g, f, side * e, "siding", tuple(np.array(tint) * 1.12), u)
    for k in range(panels + 1):
        a = p + t * k
        g = props[chunk(a[2])]
        if k >= first:
            bar(g, a - side * (half + 1.25) - UPV * .30, a + side * (half + .3) - UPV * .30, .24, .40, "siding", dark, ends=True)
            bar(g, a - side * half + dn, a + side * half + dn, .20, .30, "steel", dark)
        if k < panels:
            for s in (-1, 1):
                strap(g, a - side * s * half + dn, a + t + side * s * half + dn, .16, UPV, dark)
                bar(g, a + side * s * .74 - UPV * .02, a + t + side * s * .74 - UPV * .02, .26, .36, "siding", dark)  # stringers right under the rails
    foot, e = -side * (half + .80), -side * .46  # the footway: planks, posts, two rails
    for k in range(panels):
        a, b = p + t * k + foot, p + t * (k + 1) + foot
        g = props[chunk(a[2])]
        bar(g, a - UPV * .03, b - UPV * .03, .95, .07, "planks", TIMBER)
        for c in (a, (a + b) / 2):
            bar(g, c + e, c + e + UPV * 1.1, .06, .06, "steel", tint, u)
        for y in (.58, 1.1):
            bar(g, a + e + UPV * y, b + e + UPV * y, .05, .05, "steel", tint)
    for s in (-1, 1):
        heap([p + side * s * half + UPV * .24, q + side * s * half + UPV * .24], side, .25, .17, seed + s, step=2.6)
    heap([p + foot, q + foot], side, .44, .14, seed + 5, step=2.6)


def tall_pier(c, A, wide, thick, y0, y1, grow=.045, step=9.0, dim=70.0, touch=False):
    """A stone pier that grows wider towards its foot in stages, each under a course of dressed stone. A: the way across it. dim: how deep the light reaches."""
    A = unit(np.asarray(A, float) * [1, 0, 1])
    S = np.cross(A, UPV)
    y, k = y1, 0
    while y > y0 + .01:
        b = max(y0, y - step * (1 + .25 * k))
        w, h = wide / 2 + grow * (y1 - y), thick / 2 + grow * .7 * (y1 - y)
        dark = float(np.clip(1.05 - (y1 - y) / dim, .25, 1))
        m, n = Cut(None, c, A, S, tuple(np.array(ASH) * dark)), Cut(None, c, S, A, tuple(np.array(ASH) * dark * .97))
        pale = tuple(np.array(PALE) * dark)
        if k > (dim > 100):  # far below, in the gloom, twice the stone
            m.rows = n.rows = 4.0
        for s in (-1, 1):
            m.wall(-w, w, b, y, s * h, s, wide=9, touch=touch), n.wall(-h, h, b, y, s * w, s, wide=9, touch=touch)
            if k < 2 and k + touch > 0 or k == 0:
                m.course(-w, w, y - .02, s * h, s, .40, .24, h if s > 0 else 0, tint=pale, long=1.6)
                n.course(-h - .24, h + .24, y - .02, s * w, s, .40, .24, 0, tint=pale, long=1.6)
        y, k = b, k + 1


# ---- wagons that stand ------------------------------------------------------------
def stand(make, p, R, only_above=True):
    """Puts rolling stock down, in full and as it is seen from afar: p the head of the rails under its x = 0, R its axes in columns (ahead, up, to its right). What lies under the snow is left out."""
    for store, full in ((yard, True if only_above else .5), (yard_far, False)):
        g = rt.Stock(full)
        make(g)
        v = np.array(g.v, float) @ R.T + p
        for f, uv, t in zip(g.f, g.uv, g.tint):
            q = v[list(f)]
            c = q.mean(0)
            if only_above and all(a[1] < float(vc.rim(a[0], a[2])) - .30 for a in q):
                continue
            store[chunk(c[2])].face(q, uv, t)


def axes(ahead, up=(0, 1, 0)):
    f = unit(ahead)
    r = unit(np.cross(f, up))
    return np.stack([f, np.cross(r, f), r], 1)


def stock_objects(yard, name):
    """One object for each section; how much sun a corner gets is in the colour's alpha."""
    out = []
    for i in range(N):
        if not yard[i].f:
            continue
        o = rt.mesh(bpy, f"{name}_{i:02d}", yard[i])
        me = o.data
        co = np.array([v.co for v in me.vertices])
        no = np.array([v.normal for v in me.vertices])
        sun = np.zeros(len(co))
        for k, (c, n) in enumerate(zip(co, no)):
            if n @ np.array(TO_SUN) > -.25:
                sun[k] = np.mean([CAST.ray_cast(Vector(c + n * .12) + d * .05, d, 900)[0] is None for d in SUNS[:3]])
        li = np.empty(len(me.loops), int)
        me.loops.foreach_get("vertex_index", li)
        a = me.color_attributes["Col"]
        q = np.empty(len(me.loops) * 4, np.float32)
        a.data.foreach_get("color", q)
        q = q.reshape(-1, 4)
        q[:, 3] = sun[li]
        a.data.foreach_set("color", q.ravel())
        out.append((i, o))
    return out
