"""Small modelling kit for the headless Blender builds: shapes with bevels, trim-sheet UVs and tints, in Unity axes."""
import math
import numpy as np

STRIP = dict(siding=0, planks=1, stone=2, beam=3, roof=4, steel=5, snow=6)
TILE_U, TILE_V = 4.0, 2.0


def rot_y(deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def frame(forward, up=(0, 1, 0)):
    f = np.asarray(forward, float)
    f = f / np.linalg.norm(f)
    r = np.cross(up, f)
    r /= np.linalg.norm(r) + 1e-9
    return np.stack([r, np.cross(f, r), f], 1)


class Geo:
    """Polygons with UVs and a tint per face; faces wind so (b-a)x(c-a) points outwards in x, y, z."""

    def __init__(self):
        self.v, self.f, self.uv, self.tint = [], [], [], []
        self.light, self.charts = {}, 0  # faces that bring their own place on the lightmap: face -> (chart, corners in metres)

    def face(self, pts, uv, tint=(1, 1, 1)):
        n = len(self.v)
        self.v += [tuple(map(float, p)) for p in pts]
        self.f.append(tuple(range(n, n + len(pts))))
        self.uv.append([tuple(map(float, q)) for q in uv])
        self.tint.append(tuple(tint))

    def chart(self):
        """A new sheet of the lightmap: faces on one sheet share their light and are shaded as one surface."""
        self.charts += 1
        return self.charts

    def poly(self, pts, strip, tint=(1, 1, 1), along=None, off=(0, 0), scale=1.0):
        """A flat face mapped in metres onto a strip."""
        p = np.asarray(pts, float)
        n = np.zeros(3)
        for i in range(len(p)):
            n += np.cross(p[i], p[(i + 1) % len(p)])
        n /= np.linalg.norm(n) + 1e-12
        if along is None:
            e = np.roll(p, -1, 0) - p
            along = e[np.argmax(np.linalg.norm(e, axis=1))]
        a = np.asarray(along, float) - n * np.dot(along, n)
        a /= np.linalg.norm(a) + 1e-12
        b = np.cross(n, a)
        u, v = p @ a, p @ b
        v = v - v.min()
        h = max(v.max(), 1e-6)
        room = min(1.0, h * scale / TILE_V)
        lo = (abs(off[1]) % 1) * (1 - room)
        vv = (STRIP[strip] + .02 + (lo + v / h * room) * .96) / 8
        self.face(p, np.stack([u * scale / TILE_U + off[0], vv], 1), tint)

    def picture(self, pts, cell, tint=(1, 1, 1), flip=False):
        """A quad showing one 256 px picture of band 7: 0 lit window, 1 dark window, 2 chequer (3, the arrows, are for arch_build)."""
        u0, u1 = (cell * 256 + 3) / 1024, (cell * 256 + 253) / 1024
        if flip:
            u0, u1 = u1, u0
        self.face(pts, [(u0, .877), (u1, .877), (u1, .998), (u0, .998)], tint)

    def box(self, c, size, strip, tint=(1, 1, 1), R=None, bevel=.03, seed=0, ends=None):
        """A chamfered block: six faces, twelve edges, eight corners."""
        h = np.asarray(size, float) / 2
        b = min(bevel, h.min() * .6)
        if b < .02 or strip == "steel" or h.max() * h.min() < .035:
            b = 0
        R = np.eye(3) if R is None else R
        c = np.asarray(c, float)
        long = int(np.argmax(h))
        off = (seed * .37 % 1, seed * .61 % 1)

        def P(sx, sy, sz, ax):
            q = np.array([sx, sy, sz]) * h
            for k in range(3):
                if k != ax:
                    q[k] -= np.sign(q[k]) * b
            return c + R @ q
        S = (-1, 1)
        for ax in range(3):
            o1, o2 = (ax + 1) % 3, (ax + 2) % 3
            for s in S:
                pts = []
                for a1, a2 in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    q = [0, 0, 0]
                    q[ax], q[o1], q[o2] = s, a1, a2
                    pts.append(P(*q, ax))
                if s < 0:
                    pts = pts[::-1]
                self.poly(pts, ends if ends and ax == long else strip, tint, R[:, long] if ax != long else R[:, o1], off)
        if b < .02 or strip == "steel" or h.max() * h.min() < .035:
            return
        for ax in range(3):  # edges parallel to ax
            o1, o2 = (ax + 1) % 3, (ax + 2) % 3
            for s1 in S:
                for s2 in S:
                    q0, q1 = [0, 0, 0], [0, 0, 0]
                    q0[ax], q1[ax] = -1, 1
                    for q in (q0, q1):
                        q[o1], q[o2] = s1, s2
                    pts = [P(*q0, o1), P(*q1, o1), P(*q1, o2), P(*q0, o2)]
                    if s1 * s2 > 0:
                        pts = pts[::-1]
                    n = np.cross(pts[1] - pts[0], pts[2] - pts[0])
                    out = R @ (np.eye(3)[o1] * s1 + np.eye(3)[o2] * s2)
                    if n @ out < 0:
                        pts = pts[::-1]
                    self.poly(pts, strip, tuple(np.minimum(1.0, np.array(tint) * 1.12)), R[:, ax], off)
        if h.min() < .2:
            return
        for sx in S:
            for sy in S:
                for sz in S:
                    pts = [P(sx, sy, sz, 0), P(sx, sy, sz, 1), P(sx, sy, sz, 2)]
                    n = np.cross(pts[1] - pts[0], pts[2] - pts[0])
                    if n @ (R @ np.array([sx, sy, sz])) < 0:
                        pts = pts[::-1]
                    self.poly(pts, strip, tint, None, off)

    def beam(self, a, b, w, h, strip="beam", tint=(1, 1, 1), up=(0, 1, 0), bevel=.03, seed=0, ends=None):
        a, b = np.asarray(a, float), np.asarray(b, float)
        self.box((a + b) / 2, (w, h, np.linalg.norm(b - a)), strip, tint, frame(b - a, up), bevel, seed, ends)

    def tube(self, pts, r, sides=8, strip="steel", tint=(1, 1, 1), cap=True, wobble=0, seed=1):
        """A round bar along a line; r may be a list."""
        p = np.asarray(pts, float)
        r = np.broadcast_to(np.asarray(r, float), (len(p),))
        t = np.gradient(p, axis=0)
        rng = np.random.default_rng(abs(int(seed)))
        rings = []
        ref = np.array([0, 1.0, 0]) if abs(t[0][1]) < .9 * np.linalg.norm(t[0]) else np.array([1.0, 0, 0])
        for i in range(len(p)):
            M = frame(t[i], ref)
            ang = np.arange(sides) / sides * 2 * math.pi
            rr = r[i] * (1 + wobble * (rng.random(sides) - .5))
            rings.append(p[i] + (M[:, 0:1] * np.cos(ang) * rr + M[:, 1:2] * np.sin(ang) * rr).T)
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]) / TILE_U
        s0 = STRIP[strip]
        for i in range(len(p) - 1):
            for k in range(sides):
                k2 = (k + 1) % sides
                v0, v1 = (s0 + .1 + .8 * k / sides) / 8, (s0 + .1 + .8 * (k + 1) / sides) / 8
                self.face([rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]], [(L[i], v0), (L[i], v1), (L[i + 1], v1), (L[i + 1], v0)], tint)
        if cap:
            self.poly(rings[0][::-1], strip, tint)
            self.poly(rings[-1], strip, tint)

    def lathe(self, profile, c, sides=16, strip="steel", tint=(1, 1, 1), R=None):
        """Turned shape: profile is (radius, height) from bottom to top."""
        R = np.eye(3) if R is None else R
        c = np.asarray(c, float)
        rings = []
        for r, y in profile:
            a = -np.arange(sides) / sides * 2 * math.pi
            rings.append(c + (R @ np.stack([np.cos(a) * r, np.full(sides, y), np.sin(a) * r])).T)
        for i in range(len(rings) - 1):
            for k in range(sides):
                k2 = (k + 1) % sides
                q = [rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]]
                q = [q[j] for j in range(4) if np.linalg.norm(q[j] - q[j - 1]) > 1e-5]
                if len(q) > 2:
                    self.poly(q, strip, tint)

    def soft_slab(self, c, size, R=None, n=(7, 5), lip=.6, tint=(1, 1, 1), sag=.0, seed=0, rough=.05):
        """Settled snow on a flat thing: domed, with round lips that hang over the edge."""
        R = np.eye(3) if R is None else R
        c = np.asarray(c, float)
        rng = np.random.default_rng(abs(int(seed)))
        sx, sy, sz = size
        U, V = np.linspace(-1, 1, n[0] + 1), np.linspace(-1, 1, n[1] + 1)
        top = np.zeros((n[0] + 1, n[1] + 1, 3))
        jit = rng.random((n[0] + 1, n[1] + 1))
        for i, u in enumerate(U):
            for j, v in enumerate(V):
                e = max(abs(u), abs(v)) ** 5
                y = sy * (1 - .35 * e) * (.86 + rough * 5 * (jit[i, j] - .5) * .4)
                top[i, j] = (u * sx / 2 * (1 - .02 * e), y, v * sz / 2 * (1 - .02 * e))
        out = top.copy()
        P = lambda q: c + R @ q
        for i in range(n[0]):
            for j in range(n[1]):
                self.poly([P(out[i, j]), P(out[i, j + 1]), P(out[i + 1, j + 1]), P(out[i + 1, j])], "snow", tint, R[:, 2])
        ring = [(i, 0) for i in range(n[0], 0, -1)] + [(0, j) for j in range(0, n[1])] + [(i, n[1]) for i in range(0, n[0])] + [(n[0], j) for j in range(n[1], 0, -1)]
        for k in range(len(ring)):
            a, b = out[ring[k]], out[ring[(k + 1) % len(ring)]]

            def low(q, f, y):
                q = q.copy()
                e = np.array([q[0] / (sx / 2), 0, q[2] / (sz / 2)])
                e = np.where(np.abs(e) > .96, np.sign(e), 0)
                return np.array([q[0] + e[0] * lip * f, y, q[2] + e[2] * lip * f])
            drop = -.12 - .16 * jit[ring[k]] * lip
            drop2 = -.12 - .16 * jit[ring[(k + 1) % len(ring)]] * lip
            A = [a, low(a, .28, sy * .32), low(a, .2, drop), low(a, -.12, drop + .06)]
            B = [b, low(b, .28, sy * .32), low(b, .2, drop2), low(b, -.12, drop2 + .06)]
            for m in range(3):
                self.poly([P(A[m]), P(B[m]), P(B[m + 1]), P(A[m + 1])][::-1], "snow", tint if m == 0 else tuple(np.array(tint) * .93))


def rock(seed, r=1.0, height=1.6, cuts=26, lean=.12, spike=0.0, detail=3):
    """A chiselled rock: a ball cut by many random planes, layered and tapered. Returns vertices and triangles."""
    rng = np.random.default_rng(abs(int(seed)))
    t = (1 + 5 ** .5) / 2
    v = np.array([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)], float)
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    v /= np.linalg.norm(v[0])
    v = list(map(tuple, v))
    for _ in range(detail):
        cache, nf = {}, []

        def mid(a, b):
            k = (min(a, b), max(a, b))
            if k not in cache:
                m = (np.array(v[a]) + np.array(v[b])) / 2
                v.append(tuple(m / np.linalg.norm(m)))
                cache[k] = len(v) - 1
            return cache[k]
        for a, b, c in f:
            x, y, z = mid(a, b), mid(b, c), mid(c, a)
            nf += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
        f = nf
    p = np.array(v)
    for _ in range(cuts):
        n = rng.normal(size=3)
        n[1] *= .45
        n /= np.linalg.norm(n)
        d = rng.uniform(.52, .9)
        over = p @ n - d
        p = p - np.outer(np.clip(over, 0, None), n) * .97
    y = (p[:, 1] + 1) / 2
    taper = 1 - spike * np.clip(y, 0, 1) ** 1.3
    ledge = 1 + .07 * np.sign(np.sin(y * 17 + p[:, 0] * 2 + seed)) * (1 - y * .4)
    p = np.stack([p[:, 0] * taper * ledge, y * height, p[:, 2] * taper * ledge], 1)
    p[:, 0] += p[:, 1] * lean * rng.uniform(-1, 1)
    p[:, 2] += p[:, 1] * lean * rng.uniform(-1, 1)
    return p * [r, r, r], np.array(f)
