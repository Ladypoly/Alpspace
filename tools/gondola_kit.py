"""Modelling kit of the cable car, in metres and Unity axes (x right, y up, z ahead). A face winds so that (b-a)x(c-a) points at the viewer.
Everything is mapped onto the strips of gondola_sheet.py at true size: one metre is half the sheet's width."""
import math
import numpy as np
from gondola_sheet import DECAL, SIZE, STRIP, TILE
PAD = 2.5  # pixels kept clear at a strip's edges


def V(*a):
    return np.array(a, float)


def unit(a):
    a = np.asarray(a, float)
    return a / (np.linalg.norm(a) + 1e-12)


def rot(axis, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return {"x": np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), "y": np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]), "z": np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[axis]


def row(strip, f, sub=(0, 1)):
    """Height on the sheet: f from 0 to 1 across the strip, or across its k-th part of n."""
    y, h = STRIP[strip]
    k, n = sub
    h /= n
    return (y + k * h + PAD + np.clip(f, 0, 1) * (h - 2 * PAD)) / SIZE


def facing(n):
    """Axes whose y looks along n: a lathe then stands on that wall."""
    n = unit(n)
    x = unit(np.cross([0, 1.0, 0] if abs(n[1]) < .9 else [1.0, 0, 0], n))
    return np.stack([x, n, np.cross(x, n)], 1)


class Outline:
    """The car's rounded plan, run through anticlockwise as seen from above, starting at the back of the right side.
    A place is t: whole numbers are the corners of the polygon. The same t means the same part on every outline."""
    def __init__(self, w, front, back, rx, rf, rb, side=(1 / 3, 2 / 3), door=.87, seg=6):
        p, n = [], []
        a0, b0, cx = front - rf, -back + rb, w - rx
        for f in (0, *side):
            p.append((w, b0 + (a0 - b0) * f)); n.append((1, 0))
        def arc(x, z, sx, r, u0, u1):
            for k in range(seg):
                u = math.radians(u0 + (u1 - u0) * k / seg)
                p.append((x + rx * math.cos(u), z + r * math.sin(u)))
                q = V(math.cos(u) / rx, math.sin(u) / r)
                n.append(tuple(q / np.linalg.norm(q)))
        arc(cx, a0, 1, rf, 0, 90)
        p.append((cx, front)); n.append((0, 1))
        arc(-cx, a0, -1, rf, 90, 180)
        for f in (0, *side):
            p.append((-w, a0 + (b0 - a0) * f)); n.append((-1, 0))
        arc(-cx, b0, -1, rb, 180, 270)
        for x in (-cx, -door, door):
            p.append((x, -back)); n.append((0, -1))
        arc(cx, b0, 1, rb, 270, 360)
        self.p, self.n = np.array(p), np.array(n)
        self.N = len(p)
        q = np.vstack([self.p, self.p[:1]])
        self.run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])

    def metres(self, t):
        k = int(math.floor(t))
        f = t - k
        return self.run[-1] * (k // self.N) + self.run[k % self.N] * (1 - f) + self.run[k % self.N + 1] * f

    def go(self, t, m):
        """The place m metres further on."""
        s = self.metres(t) + m
        w = math.floor(s / self.run[-1])
        s -= w * self.run[-1]
        k = min(int(np.searchsorted(self.run, s, side="right")) - 1, self.N - 1)
        return w * self.N + k + (s - self.run[k]) / (self.run[k + 1] - self.run[k])

    def at(self, t, y, out=0.0):
        k = int(math.floor(t))
        f = t - k
        i, j = k % self.N, (k + 1) % self.N
        p, n = self.p[i] * (1 - f) + self.p[j] * f, self.n[i] * (1 - f) + self.n[j] * f
        c = np.linalg.norm(n)
        n = n / c
        if 0 < f < 1:
            n = n / max(c, .9)
        return V(p[0] + n[0] * out, y, p[1] + n[1] * out)

    def nrm(self, t):
        return unit(self.at(t, 0, 1) - self.at(t, 0, 0))

    def cuts(self, a, b, eps=1e-4):
        """a, every corner between, b."""
        return [a] + [k for k in range(math.ceil(a + eps), math.floor(b - eps) + 1)] + [b]


class Geo:
    def __init__(self):
        self.v, self.f, self.uv, self.tint = [], [], [], []
        self.swing, self.stay, self.kept = 0.0, False, []  # stay: these faces are never culled
        self.room, self.within = 0.0, []  # room: a door's inner side, lit like the room

    def face(self, pts, uv, tint=(1, 1, 1)):
        n = len(self.v)
        self.v += [tuple(map(float, p)) for p in pts]
        self.f.append(tuple(range(n, n + len(pts))))
        self.uv.append([tuple(map(float, q)) for q in uv])
        self.tint.append((*tint[:3], self.swing))
        self.kept.append(self.stay)
        self.within.append(self.room)

    def poly(self, pts, strip, tint=(1, 1, 1), along=None, off=(0, 0), sub=(0, 1), scale=1.0):
        """A flat face, mapped in metres with the strip running along `along`."""
        p = np.asarray(pts, float)
        n = np.zeros(3)
        for i in range(len(p)):
            n += np.cross(p[i], p[(i + 1) % len(p)])
        if np.linalg.norm(n) < 1e-10:
            return
        n = unit(n)
        if along is None:
            e = np.roll(p, -1, 0) - p
            along = e[np.argmax(np.linalg.norm(e, axis=1))]
        a = np.asarray(along, float) - n * np.dot(along, n)
        if np.linalg.norm(a) < 1e-6:
            a = np.cross(n, [0, 0, 1.0]) if abs(n[2]) < .9 else np.cross(n, [0, 1.0, 0])
        a = unit(a)
        b = np.cross(n, a)
        u, v = p @ a * scale, p @ b * scale
        v = v - v.min()
        h, room = max(v.max(), 1e-6), (STRIP[strip][1] / sub[1] - 2 * PAD) / 1000
        lo = (abs(off[1]) % 1) * max(0, 1 - h / room)
        self.face(p, np.stack([u / TILE + off[0], row(strip, lo + v / max(h, room), sub)], 1), tint)

    def quads(self, G, strip, tint=(1, 1, 1), u=None, v=None, flip=False, sub=(0, 1), closed=False, alt=None, tints=None):
        """A sheet of points G[i][j]; j runs along the strip, i across. u, v: metres along and 0 to 1 across, else measured."""
        G = np.asarray(G, float)
        a, b = G.shape[:2]
        if u is None:
            m = G[a // 2]
            u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(m, axis=0), axis=1))])
        if v is None:
            m = G[:, b // 2]
            v = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(m, axis=0), axis=1))])
            v = v / max(v[-1], (STRIP[strip][1] / sub[1] - 2 * PAD) / 1000)
        r = [float(row(strip, q, sub)) for q in v]
        for i in range(a - 1):
            for j in range(b - 1):
                q = [G[i, j], G[i, j + 1], G[i + 1, j + 1], G[i + 1, j]]
                w = [(u[j] / TILE, r[i]), (u[j + 1] / TILE, r[i]), (u[j + 1] / TILE, r[i + 1]), (u[j] / TILE, r[i + 1])]
                keep = [k for k in range(4) if np.linalg.norm(q[k] - q[k - 1]) > 1e-6]
                if len(keep) < 3:
                    continue
                q, w = [q[k] for k in keep], [w[k] for k in keep]
                c = tint if tints is None else tints[i][j]
                if flip:
                    q, w = q[::-1], w[::-1]
                if alt is not None and len(q) == 4:  # which way the two triangles lie
                    k = 1 if bool(alt(i, j)) != flip else 0
                    q, w = q[k:] + q[:k], w[k:] + w[:k]
                    self.face([q[0], q[1], q[2]], [w[0], w[1], w[2]], c)
                    self.face([q[0], q[2], q[3]], [w[0], w[2], w[3]], c)
                else:
                    self.face(q, w, c)

    def box(self, c, size, strip, tint=(1, 1, 1), R=None, bevel=.004, off=None, sub=(0, 1), skip="", edge=1.10, grain=None):
        """A block with chamfered edges. skip: sides no one sees, such as "x- y+". Longest side runs along the strip."""
        h, c = np.asarray(size, float) / 2, np.asarray(c, float)
        R = np.eye(3) if R is None else np.asarray(R, float)
        b = min(bevel, h.min() * .9)
        off = off or (float(c @ [.37, .71, .53]) % 1, float(c @ [.61, .29, .83]) % 1)
        long = int(np.argmax(h)) if grain is None else grain
        gone = {("xyz".index(s[0]), 1 if s[1] == "+" else -1) for s in skip.split()}
        P = lambda s, ax: c + R @ (np.asarray(s, float) * (h - np.where(np.arange(3) == ax, 0, b)))
        for ax in range(3):
            o1, o2 = (ax + 1) % 3, (ax + 2) % 3
            for s in (-1, 1):
                if (ax, s) in gone:
                    continue
                pts = []
                for a1, a2 in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    q = [0, 0, 0]
                    q[ax], q[o1], q[o2] = s, a1, a2
                    pts.append(P(q, ax))
                self.poly(pts if s > 0 else pts[::-1], strip, tint, R[:, long] if ax != long else R[:, o1], off, sub)
        if b < .0015:
            return
        t2 = tuple(min(1.35, x * edge) for x in tint[:3])
        for ax in range(3):
            o1, o2 = (ax + 1) % 3, (ax + 2) % 3
            for s1 in (-1, 1):
                for s2 in (-1, 1):
                    if (o1, s1) in gone or (o2, s2) in gone:
                        continue
                    q0, q1 = [0, 0, 0], [0, 0, 0]
                    q0[ax], q1[ax] = -1, 1
                    for q in (q0, q1):
                        q[o1], q[o2] = s1, s2
                    pts = [P(q0, o1), P(q1, o1), P(q1, o2), P(q0, o2)]
                    n = np.cross(pts[1] - pts[0], pts[2] - pts[0])
                    if n @ (R @ (np.eye(3)[o1] * s1 + np.eye(3)[o2] * s2)) < 0:
                        pts = pts[::-1]
                    self.poly(pts, strip, t2, R[:, ax], off, sub)
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    if (0, sx) in gone or (1, sy) in gone or (2, sz) in gone:
                        continue
                    pts = [P((sx, sy, sz), 0), P((sx, sy, sz), 1), P((sx, sy, sz), 2)]
                    if np.cross(pts[1] - pts[0], pts[2] - pts[0]) @ (R @ V(sx, sy, sz)) < 0:
                        pts = pts[::-1]
                    self.poly(pts, strip, t2, None, off, sub)

    def tube(self, pts, r, sides=8, strip="brass", tint=(1, 1, 1), cap=True, closed=False, sub=(0, 1), squash=1.0, up=None):
        """A round bar along a line, its frame carried along without a twist."""
        p = np.asarray(pts, float)
        n = len(p)
        r = np.broadcast_to(np.asarray(r, float), (n,))
        t = np.array([p[(i + 1) % n] - p[i - 1] if closed else p[min(i + 1, n - 1)] - p[max(i - 1, 0)] for i in range(n)])
        t /= np.linalg.norm(t, axis=1)[:, None]
        ref = np.asarray(up, float) if up is not None else (V(0, 1, 0) if abs(t[0][1]) < .9 else V(1, 0, 0))
        x = unit(np.cross(ref, t[0]))
        G = []
        for i in range(n):
            x = unit(x - t[i] * (x @ t[i]))
            y = np.cross(t[i], x)
            a = np.arange(sides + 1) / sides * 2 * math.pi
            G.append(p[i] + (np.outer(np.cos(a), x) + np.outer(np.sin(a), y) * squash) * r[i])
        if closed:
            G.append(G[0])
        G = np.array(G).transpose(1, 0, 2)  # across first, then along
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([p, p[:1]]) if closed else p, axis=0), axis=1))])
        self.quads(G, strip, tint, u=s, v=np.linspace(.1, .9, sides + 1), flip=True, sub=sub)
        if cap and not closed:
            self.poly(G[:-1, 0][::-1], strip, tint, sub=sub)
            self.poly(G[:-1, -1], strip, tint, sub=sub)

    def lathe(self, prof, c, sides=16, strip="brass", tint=(1, 1, 1), R=None, sub=(0, 1), arc=None):
        """A turned shape: (radius, height) from the bottom up is seen from outside."""
        R = np.eye(3) if R is None else np.asarray(R, float)
        a = np.arange(sides + 1) / sides * 2 * math.pi if arc is None else np.linspace(*arc, sides + 1)
        G = np.array([[np.asarray(c, float) + R @ V(math.cos(q) * r, y, math.sin(q) * r) for q in a] for r, y in prof])
        big = max(r for r, _ in prof)
        self.quads(G, strip, tint, u=a * big, sub=sub, flip=True)

    def sweep(self, o, prof, strip, a, b, tint=(1, 1, 1), inside=False, sub=(0, 1), v=None, caps=False, tints=None):
        """Runs a profile of (out, height) along an outline from a to b; from outside it is seen when it climbs, inside when `inside`."""
        ts = o.cuts(a, b)
        G = [[o.at(t, y, q) for t in ts] for q, y in prof]
        u = [o.metres(t) for t in ts]
        self.quads(G, strip, tint, u=u, v=v, flip=not inside, sub=sub)
        if caps:
            for t, turn in ((a, False), (b, True)):
                p = [o.at(t, y, q) for q, y in prof]
                self.poly(p if turn == inside else p[::-1], strip, tint)

    def panel(self, at, s0, s1, y0, y1, cuts, strip, steps, tint=(1, 1, 1), field=None, sub=(0, 1), upright=False, tints=None, strips=None):
        """A framed panel: rings of (inset, depth) from the rim to the field. at(s, y, depth) gives the place; s grows to the viewer's right."""
        F = field or strip
        def ringat(d, z):
            xs = [s0 + d] + [c for c in cuts if s0 + d + 1e-3 < c < s1 - d - 1e-3] + [s1 - d]
            return xs, z
        for i in range(len(steps) - 1):
            (d0, z0), (d1, z1) = steps[i], steps[i + 1]
            wide = max(math.hypot(d1 - d0, z1 - z0), 1e-5)
            st = strip if strips is None else strips[i]
            r0, r1 = float(row(st, .2 + .6 * i / len(steps), sub)), float(row(st, min(.2 + .6 * i / len(steps) + wide * 1000 / STRIP[st][1], 1), sub))
            c = tint if tints is None else tints[i]
            for low in (True, False):
                yo, yi = (y0 + d0, y0 + d1) if low else (y1 - d0, y1 - d1)
                xo = [s0 + d0] + [q for q in cuts if s0 + d1 + 1e-3 < q < s1 - d1 - 1e-3] + [s1 - d0]
                xi = [s0 + d1] + xo[1:-1] + [s1 - d1]
                for k in range(len(xo) - 1):
                    q = [at(xo[k], yo, z0), at(xi[k], yi, z1), at(xi[k + 1], yi, z1), at(xo[k + 1], yo, z0)]
                    w = [(xo[k] / TILE, r0), (xi[k] / TILE, r1), (xi[k + 1] / TILE, r1), (xo[k + 1] / TILE, r0)]
                    self.face(q if low else q[::-1], w if low else w[::-1], c)
            for left in (True, False):
                so, si = (s0 + d0, s0 + d1) if left else (s1 - d0, s1 - d1)
                q = [at(so, y0 + d0, z0), at(so, y1 - d0, z0), at(si, y1 - d1, z1), at(si, y0 + d1, z1)]
                w = [((y0 + d0) / TILE, r0), ((y1 - d0) / TILE, r0), ((y1 - d1) / TILE, r1), ((y0 + d1) / TILE, r1)]
                self.face(q if left else q[::-1], w if left else w[::-1], c)
        d, z = steps[-1]
        xs = [s0 + d] + [q for q in cuts if s0 + d + 1e-3 < q < s1 - d - 1e-3] + [s1 - d]
        off = (s0 * 3.7 + y0) % 1
        for a, b in zip(xs, xs[1:]):
            q = [at(a, y0 + d, z), at(a, y1 - d, z), at(b, y1 - d, z), at(b, y0 + d, z)]
            c = tint if tints is None else tints[-1]
            if upright:
                f = lambda s: float(row(F, (s - xs[0]) / max(xs[-1] - xs[0], (STRIP[F][1] / sub[1] - 2 * PAD) / 1000), sub))
                w = [((y0 + d) / TILE + off, f(a)), ((y1 - d) / TILE + off, f(a)), ((y1 - d) / TILE + off, f(b)), ((y0 + d) / TILE + off, f(b))]
            else:
                f = lambda y: float(row(F, (y - y0 - d) / max(y1 - y0 - 2 * d, (STRIP[F][1] / sub[1] - 2 * PAD) / 1000), sub))
                w = [(a / TILE + off, f(y0 + d)), (a / TILE + off, f(y1 - d)), (b / TILE + off, f(y1 - d)), (b / TILE + off, f(y0 + d))]
            self.face(q, w, c)

    def opening(self, at, s0, s1, y0, y1, m, rad, cuts, strip, steps, tint=(1, 1, 1), cs=4, sub=(0, 1), upright=True):
        """A wall sheet from s0 to s1 with one round-cornered hole, `m` = (sides, bottom, top) in from its rim. steps: further loops of (outwards from
        the hole, depth, strip, tint) after the sheet's own edge, such as a rubber or a reveal."""
        a0, a1, b0, b1 = s0 + m[0], s1 - m[0], y0 + m[1], y1 - m[2]
        def loop(g, turn=False):
            L = []
            r = max(rad + g, .002)
            for cx, cy, u0 in ((a1 - rad, b1 - rad, 0), (a0 + rad, b1 - rad, 90), (a0 + rad, b0 + rad, 180), (a1 - rad, b0 + rad, 270)):
                for k in range(cs + 1):
                    u = math.radians(u0 + 90 * k / cs)
                    L.append((cx + r * math.cos(u), cy + r * math.sin(u), "c"))
                if u0 in (0, 180):
                    e = [c for c in cuts if a0 + rad + 1e-3 < c < a1 - rad - 1e-3]
                    for c in (e[::-1] if u0 == 0 else e):
                        L.append((c, (b1 + g) if u0 == 0 else (b0 - g), "e"))
            return L
        # the hole's loop runs right, top right, top, left, bottom: anticlockwise for the viewer
        L = loop(0)
        n = len(L)
        def rim(q, k):
            s, y, kind = q
            if kind == "e":
                return (s, y1 if y > (y0 + y1) / 2 else y0)
            return (s1 if s > (a0 + a1) / 2 else s0, y1 if y > (b0 + b1) / 2 else y0)
        for k in range(n):
            p, q = L[k], L[(k + 1) % n]
            P, Q = rim(p, k), rim(q, k)
            pts = [p[:2], q[:2]] + [Q] + ([P] if P != Q else [])
            w = [((y / TILE), float(row(strip, .15 + .7 * abs((s - s0) * 1000 / STRIP[strip][1] % 2 - 1), sub))) if upright else (s / TILE, float(row(strip, .1 + .8 * (y - y0) / (y1 - y0), sub))) for s, y in pts]
            self.face([at(s, y, 0) for s, y in pts], w, tint)
        was = (0, 0)
        length = np.concatenate([[0], np.cumsum([math.dist(L[k][:2], L[(k + 1) % n][:2]) for k in range(n)])])
        lo = {}
        for g, z, st, ti, (v0, v1) in steps:
            A, B = loop(was[0]), loop(g)
            for k in range(n):
                j = (k + 1) % n
                q = [at(A[k][0], A[k][1], was[1]), at(B[k][0], B[k][1], z), at(B[j][0], B[j][1], z), at(A[j][0], A[j][1], was[1])]
                r0, r1 = float(row(st, v0)), float(row(st, v1))
                u0, u1 = length[k] / TILE, length[k + 1] / TILE
                self.face(q, [(u0, r0), (u0, r1), (u1, r1), (u1, r0)], ti)
            was = (g, z)
        return [(q[0], q[1]) for q in loop(was[0])]

    def decal(self, name, bl, br, tr, tl, tint=(1, 1, 1), cols=1, bend=None):
        """A picture from the sheet; corners as the viewer sees them. bend(f): the place at a part f of the width, bottom and top, for curved walls."""
        x, y, w, h = DECAL[name]
        u0, u1 = (x + 1.5) / SIZE, (x + w - 1.5) / SIZE
        v0 = (STRIP["decal"][0] + y + 1.5) / SIZE
        v1 = v0 + (h - 3) / SIZE
        for k in range(cols):
            f, g = k / cols, (k + 1) / cols
            L = lambda a, b, t: np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t
            self.face([L(bl, br, f), L(tl, tr, f), L(tl, tr, g), L(bl, br, g)], [(u0 + (u1 - u0) * f, v0), (u0 + (u1 - u0) * f, v1), (u0 + (u1 - u0) * g, v1), (u0 + (u1 - u0) * g, v0)], tint)

    def disc(self, name, c, x, y, r, sides=24, tint=(1, 1, 1), dome=0.0, n=None):
        """A round picture on a slightly domed plate."""
        X, Y_, w, h = DECAL[name]
        v0 = STRIP["decal"][0]
        x, y, c = unit(x), unit(y), np.asarray(c, float)
        n = np.cross(y, x) if n is None else n
        uv = lambda a, q: ((X + w / 2 + math.cos(a) * q * (w / 2 - 2)) / SIZE, (v0 + Y_ + h / 2 + math.sin(a) * q * (h / 2 - 2)) / SIZE)
        P = lambda a, q: c + (x * math.cos(a) + y * math.sin(a)) * r * q + n * dome * (1 - q * q)
        for k in range(sides):
            a, b = 2 * math.pi * k / sides, 2 * math.pi * (k + 1) / sides
            for q0, q1 in ((0, .55), (.55, 1)):
                pts, w_ = [P(a, q1), P(a, q0), P(b, q0), P(b, q1)], [uv(a, q1), uv(a, q0), uv(b, q0), uv(b, q1)]
                if q0 == 0:
                    pts, w_ = [pts[0], pts[1], pts[3]], [w_[0], w_[1], w_[3]]
                self.face(pts, w_, tint)

    def band(self, path, widths, thick, strip, tint=(1, 1, 1), across=(1, 0, 0), sub=(0, 1), under=None):
        """A flat thing along a line: straps, skis, boards. With rounded long edges left to the normals."""
        p, a = np.asarray(path, float), unit(across)
        t = np.array([unit(p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]) for i in range(len(p))])
        up = np.array([unit(np.cross(q, a)) for q in t])
        w = np.broadcast_to(np.asarray(widths, float), (len(p),))[:, None] / 2
        h = np.broadcast_to(np.asarray(thick, float), (len(p),))[:, None] / 2
        A, B, C, D = p - a * w + up * h, p + a * w + up * h, p + a * w - up * h, p - a * w - up * h
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        n0 = len(self.f)
        for G, st in (((A, B), strip), ((B, C), under or strip), ((C, D), under or strip), ((D, A), under or strip)):
            self.quads(G, st, tint, u=s, sub=sub)
        self.poly([A[0], D[0], C[0], B[0]], strip, tint)
        self.poly([A[-1], B[-1], C[-1], D[-1]], strip, tint)
        self.outward(n0, p)

    def outward(self, first, p):
        """Turns the faces since `first` so that they look away from the line p."""
        p = np.asarray(p, float)
        for i in range(first, len(self.f)):
            q = np.array([self.v[k] for k in self.f[i]])
            n = np.zeros(3)
            for k in range(len(q)):
                n += np.cross(q[k], q[(k + 1) % len(q)])
            m = q.mean(0)
            if n @ (m - p[np.argmin(np.linalg.norm(p - m, axis=1))]) < 0:
                a = self.f[i]
                self.v[a[0]:a[-1] + 1] = self.v[a[0]:a[-1] + 1][::-1]
                self.uv[i] = self.uv[i][::-1]

    def add(self, g, R=None, t=(0, 0, 0), mirror=False):
        """Another Geo set into this one, turned, moved or mirrored in x."""
        R = np.eye(3) if R is None else np.asarray(R, float)
        for f, uv, ti in zip(g.f, g.uv, g.tint):
            p = np.array([g.v[k] for k in f])
            if mirror:
                p = p * [-1, 1, 1]
                p, uv = p[::-1], uv[::-1]
            n = len(self.v)
            self.v += [tuple(q) for q in p @ R.T + np.asarray(t, float)]
            self.f.append(tuple(range(n, n + len(f))))
            self.uv.append(uv)
            self.tint.append(ti)
            self.kept.append(self.stay)
            self.within.append(self.room)
