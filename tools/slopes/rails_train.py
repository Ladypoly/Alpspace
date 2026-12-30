"""Runaway Express: its rolling stock, modelled. A train runs along +x, y is up from the rail's head, z its side; its nose is at x = 0 and the rest behind it.
Every corner carries what the shader needs to move it: about where it turns, how, and how far (Assets/Alpspace/Rails/Shaders/RailsTrain.shader).
  kind 0 stands still   1 a wheel, turns about (cx, cy), radius r   2 a rod, goes round with a crank of r   3 a crosshead, goes to and fro by r   (4: a wheel that others drive at the drivers' pace)
express(full), freight(full): Stock objects. full False: for far away.
Alone in Blender it draws them: blender -b --factory-startup --python tools/slopes/rails_train.py -- output/rails/train
"""
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for p in ("tools", "tools/slopes"):
    if str(ROOT / p) not in sys.path:
        sys.path.insert(0, str(ROOT / p))
from meshkit import Geo, frame
from rails_train_tex import CELLS, N, ROWS

RD, CRANK = .92, .32  # the drivers' radius, and how far their crank pin stands out
BLACK, RED, BRASS, STEEL, DARK, CREAM = (.105, .11, .125), (.50, .035, .03), (1.0, .66, .22), (.66, .66, .68), (.045, .045, .05), (.86, .76, .58)
WHITE = (1.0, 1.0, 1.0)
GLOW = (1.0, 1.0, 1.0)


class Stock(Geo):
    """Geo whose strips are the train picture's, and whose faces know how they move."""

    def __init__(self, full=True):
        super().__init__()
        self.full, self.now, self.moves = full, (0, 0, 0, 0), []

    def face(self, pts, uv, tint=WHITE):
        super().face(pts, uv, tint)
        self.moves.append(self.now)

    def strip(self, k, u, v):
        """u in metres along, v 0..1 up the strip."""
        a, b, wide, _ = ROWS[k]
        m = 3.0
        return np.stack([np.asarray(u, float) / wide, 1 - (b - m - np.asarray(v, float) * (b - a - 2 * m)) / N], -1)

    def poly(self, pts, strip, tint=WHITE, along=None, off=(0, 0), scale=1.0):
        p = np.asarray(pts, float)
        n = sum(np.cross(p[i], p[(i + 1) % len(p)]) for i in range(len(p)))
        n = n / (np.linalg.norm(n) + 1e-12)
        if along is None:
            e = np.roll(p, -1, 0) - p
            along = e[np.argmax(np.linalg.norm(e, axis=1))]
        a = np.asarray(along, float) - n * np.dot(along, n)
        a /= np.linalg.norm(a) + 1e-12
        u, v = p @ a, p @ np.cross(n, a)
        v = v - v.min()
        hi = max(v.max(), 1e-6)
        room = min(1.0, hi / ROWS[strip][3])
        self.face(p, self.strip(strip, u + off[0], (abs(off[1]) % 1) * (1 - room) + v / hi * room), tint)

    def quad(self, q, out, strip, tint=WHITE, along=None):
        q = np.asarray(q, float)
        n = np.cross(q[1] - q[0], q[2] - q[0]) + (np.cross(q[2] - q[0], q[3] - q[0]) if len(q) > 3 else 0)
        self.poly(q if n @ np.asarray(out, float) > 0 else q[::-1], strip, tint, along)

    def cell(self, q, out, k, tint=WHITE):
        """A picture on a flat plate. Corners: low, low, top, top, going towards +x where it looks along +z, towards -x where it looks along -z, towards -z where it looks along +x."""
        q = np.asarray(q, float)
        x0, y0, x1, y1 = CELLS[k]
        uv = [(x1 / N, 1 - y1 / N), (x0 / N, 1 - y1 / N), (x0 / N, 1 - y0 / N), (x1 / N, 1 - y0 / N)]  # Unity's z points the other way than a drawing's: who looks along -z has +x on the left
        if np.cross(q[1] - q[0], q[2] - q[0]) @ np.asarray(out, float) < 0:
            q, uv = q[::-1], uv[::-1]
        self.face(q, uv, tint)

    def tube(self, pts, r, sides=8, strip="metal", tint=WHITE, cap=True, **_):
        p = np.asarray(pts, float)
        r = np.broadcast_to(np.asarray(r, float), (len(p),))
        t = np.gradient(p, axis=0)
        ref = np.array([0, 1.0, 0]) if abs(t[0][1]) < .9 * np.linalg.norm(t[0]) else np.array([1.0, 0, 0])
        ang = np.arange(sides) / sides * 2 * math.pi
        rings = []
        for i in range(len(p)):
            M = frame(t[i], ref)
            rings.append(p[i] + (M[:, 0:1] * np.cos(ang) * r[i] + M[:, 1:2] * np.sin(ang) * r[i]).T)
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        for i in range(len(p) - 1):
            for k in range(sides):
                k2 = (k + 1) % sides
                self.face([rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]], self.strip(strip, [L[i], L[i], L[i + 1], L[i + 1]], [k / sides, (k + 1) / sides, (k + 1) / sides, k / sides]), tint)
        if cap:
            self.poly(rings[0][::-1], strip, tint)
            self.poly(rings[-1], strip, tint)

    def drum(self, rows, axis, c, sides=16, strip="plate", tint=WHITE, around=None, a0=0.0, a1=2 * math.pi):
        """A turned body whose axis lies along `axis` ('x' or 'z'): rows of (place on the axis, radius[, strip, tint])."""
        sides = sides if self.full else max(8, sides // 2)
        c = np.asarray(c, float)
        closed = a1 - a0 > 6.28
        ang = np.linspace(a0, a1, sides + 1)
        ring = lambda s, r: np.stack([c[0] + s + 0 * ang, c[1] + r * np.sin(ang), c[2] + r * np.cos(ang)] if axis == "x" else [c[0] + r * np.cos(ang), c[1] + r * np.sin(ang), c[2] + s + 0 * ang], 1)
        run = 0.0
        for p, q in zip(rows[:-1], rows[1:]):
            st, ti = (q[2] if len(q) > 2 else strip), (q[3] if len(q) > 3 else tint)
            A, Bq = ring(p[0], p[1]), ring(q[0], q[1])
            step = math.hypot(q[0] - p[0], q[1] - p[1])
            if step < 1e-6:
                continue
            for k in range(sides):
                f = [A[k], A[k + 1], Bq[k + 1], Bq[k]]
                mid, away = np.mean(f, 0), None
                n = np.cross(f[1] - f[0], f[2] - f[0]) + np.cross(f[2] - f[0], f[3] - f[0])
                radial = mid - c
                radial[0 if axis == "x" else 2] = 0
                ax = np.array([1.0, 0, 0]) if axis == "x" else np.array([0, 0, 1.0])
                away = radial / (np.linalg.norm(radial) + 1e-9) * (q[0] - p[0]) * 1.0 - ax * (q[1] - p[1])  # the profile runs towards + on its axis with the body below it
                rr = max(p[1], q[1])
                wide = ROWS[st][3]
                uvv = np.array([k, k + 1, k + 1, k]) / sides * (a1 - a0) * rr / wide
                base = math.floor(uvv.min() + 1e-6)
                uvv = np.clip(uvv - base, 0, 1) if uvv.max() - base <= 1.001 else (uvv - uvv.min()) / max(1.0, np.ptp(uvv))
                uv = self.strip(st, np.array([run, run, run + step, run + step]), uvv)
                keep = [i for i in range(4) if np.linalg.norm(f[i] - f[i - 1]) > 1e-5]
                if len(keep) < 3:
                    continue
                f, uv = [f[i] for i in keep], [uv[i] for i in keep]
                if n @ away < 0:
                    f, uv = f[::-1], uv[::-1]
                self.face(f, uv, ti)
            run += step

    def bar(self, a, b, w, h, strip="paint", tint=WHITE, up=(0, 1, 0)):
        a, b = np.asarray(a, float), np.asarray(b, float)
        if np.linalg.norm(b - a) < 4 * max(w, h):
            return self.beam(a, b, w, h, strip, tint, up=up, bevel=0)
        M = frame(b - a, up)  # a long bar: its ends sit in something else
        c = [M[:, 0] * x * w / 2 + M[:, 1] * y * h / 2 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4):
            j = (i + 1) % 4
            self.quad([a + c[i], a + c[j], b + c[j], b + c[i]], c[i] + c[j], strip, tint, b - a)

    def block(self, x0, x1, y0, y1, z0, z1, strip="paint", tint=WHITE, bevel=0.0):
        self.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), y1 - y0, abs(z1 - z0)), strip, tint, None, bevel)

    def sheet(self, prof, x0, x1, strip, tint=WHITE, inside=None, thick=None, n=1):
        """A bent sheet along x: prof (y, z) from one edge to the other; it looks away from `inside` (y, z)."""
        inside = np.array(inside if inside is not None else (min(p[0] for p in prof), 0.0))
        L = np.concatenate([[0], np.cumsum([math.dist(p, q) for p, q in zip(prof[:-1], prof[1:])])])
        for (p, q, l0, l1) in zip(prof[:-1], prof[1:], L[:-1], L[1:]):
            m = (np.array(p) + q) / 2 - inside
            f = [(x0, *p), (x1, *p), (x1, *q), (x0, *q)]
            out = np.array([0, *m])
            v = lambda l: (l / ROWS[strip][3]) % 1.0001
            uv = self.strip(strip, [x0, x1, x1, x0], [l0 / max(L[-1], ROWS[strip][3]), l0 / max(L[-1], ROWS[strip][3]), l1 / max(L[-1], ROWS[strip][3]), l1 / max(L[-1], ROWS[strip][3])])
            f = np.array(f, float)
            if np.cross(f[1] - f[0], f[2] - f[0]) @ out < 0:
                f, uv = f[::-1], uv[::-1]
            self.face(f, uv, tint)

    def end(self, prof, x, look, strip, tint=WHITE):
        """The flat end of a body: prof (y, z) all the way round."""
        q = np.array([(x, *p) for p in prof], float)
        n = sum(np.cross(q[i] - q[0], q[(i + 1) % len(q)] - q[0]) for i in range(1, len(q) - 1))
        self.poly(q if n[0] * look > 0 else q[::-1], strip, tint, (0, 1, 0))


# ---- running gear --------------------------------------------------------------
def disc(g, x, z, s, r, kind=1, spokes=0, tint=DARK, weight=False):
    """One wheel at the track's side s: tyre, flange, and a face with spokes or a dished plate."""
    g.now = (kind, x, r, r) if g.full else (0, 0, 0, 0)
    n = 20 if r > .7 else 14
    z0, z1 = (z - .07, z + .07)
    if not g.full:
        g.drum([(z0, 0), (z0, r), (z1, r), (z1, 0)], "z", (x, r, 0), n // 2, "metal", (.10, .10, .11))
        g.now = (0, 0, 0, 0)
        return
    o = z + s * .07  # the outer face
    i_ = z - s * .07
    lo, hi = min(o, i_), max(o, i_)
    rim = [(i_, r * .88), (i_, r * 1.035), (i_ + s * .045, r), (o, r), (o, r * .90), (o - s * .04, r * .88)] if spokes else [(i_, 0), (i_, r * 1.035), (i_ + s * .035, r * 1.03), (i_ + s * .05, r), (o, r), (o, r * .82), (o - s * .05, r * .74), (o - s * .06, r * .34), (o + s * .02, r * .26), (o + s * .02, 0)]
    if not spokes:
        rim = [(i_, r * 1.03), (i_ + s * .045, r), (o, r), (o - s * .045, r * .72), (o, 0)]
        n = 12
    if s < 0:
        rim = rim[::-1]
    tread = (.40, .40, .42)
    rows = [(p[0], p[1], "metal", tread if abs(p[1] - r) < r * .05 else tint) for p in rim]
    g.drum(rows, "z", (x, r, 0), n, "paint", tint)
    if spokes:
        g.drum([(lo + .02, r * .88), (hi - .05, r * .88)][::-1], "z", (x, r, 0), n, "paint", tint)
        for k in range(spokes):
            a = 2 * math.pi * k / spokes
            d = np.array([math.cos(a), math.sin(a), 0])
            g.bar(np.array([x, r, z]) + d * r * .16, np.array([x, r, z]) + d * r * .89, .055, .075, "paint", tint, up=(0, 0, 1))
        hub = [(lo - .01, 0), (lo - .01, r * .22), (hi + .03, r * .19), (hi + .03, 0)]
        g.drum(hub, "z", (x, r, 0), 12, "metal", (.36, .36, .38))
        a0 = math.pi if weight else None
        if weight:  # the counterweight stands opposite the crank pin
            t = np.linspace(-.62, .62, 7)
            for zq, look in ((o - s * .012, s),):
                pin = [(x - math.cos(a) * r * .80, r - math.sin(a) * r * .88, zq) for a in t]
                inn = [(x - math.cos(a) * r * .46, r - math.sin(a) * r * .46, zq) for a in (t[-1], t[0])]
                q = np.array(pin + inn)
                nrm = sum(np.cross(q[k] - q[0], q[k + 1] - q[0]) for k in range(1, len(q) - 1))
                g.poly(q if nrm[2] * look > 0 else q[::-1], "paint", RED)
            boss = np.array([x + CRANK, r, o])
            g.drum([(0, .0), (0, .12), (s * .05, .10), (s * .05, 0)] if s > 0 else [(-.05, 0), (-.05, .10), (0, .12), (0, 0)], "z", boss, 8, "metal", STEEL)
    g.now = (0, 0, 0, 0)


def axle(g, x, r, wide=.74):
    if g.full:
        g.tube([(x, r, -wide), (x, r, wide)], .07, 6, "under", (.6, .6, .62), cap=False)


def bogie(g, x, r=.46, base=2.1, tint=(.13, .13, .14), wide=.99):
    """A four-wheeled truck: wheels, side frames with springs and axle boxes, a bolster."""
    for d in (-base / 2, base / 2):
        for s in (-1, 1):
            disc(g, x + d, s * .74, s, r)
        axle(g, x + d, r)
    if not g.full:
        g.block(x - base / 2, x + base / 2, r - .05, r + .2, -wide, wide, "under", tint)
        return
    for s in (-1, 1):
        z = s * wide
        prof = [(-base / 2 - .42, r - .06), (-base / 2 - .42, r + .16), (-base / 2 + .30, r + .20), (-.45, r + .02), (.45, r + .02), (base / 2 - .30, r + .20), (base / 2 + .42, r + .16), (base / 2 + .42, r - .06), (base / 2 - .32, r - .04), (.45, r - .20), (-.45, r - .20), (-base / 2 + .32, r - .04)]
        for zz, look in ((z - s * .05, -s), (z + s * .05, s)):  # a cast side frame, cut in three so that it stays convex
            for part in ((0, 1, 2, 11), (2, 3, 4, 9, 10, 11), (4, 5, 8, 9), (5, 6, 7, 8)):
                g.quad([(x + prof[k][0], prof[k][1], zz) for k in part][:4], (0, 0, look), "under", tint)
        for a, b in zip(prof, prof[1:] + prof[:1]):
            m = np.array([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - r, 0])
            g.quad([(x + a[0], a[1], z - .05), (x + b[0], b[1], z - .05), (x + b[0], b[1], z + .05), (x + a[0], a[1], z + .05)], np.array([b[1] - a[1], -(b[0] - a[0]), 0]) * -1, "under", tint)
        for d in (-base / 2, base / 2):  # axle boxes
            g.box((x + d, r, z + s * .09), (.26, .28, .14), "paint", (.20, .20, .21), None, .03)
        for d in (-.11, .11):  # coil springs
            g.tube([(x + d, r - .16, z + s * .08), (x + d, r + .10, z + s * .08)], .062, 6, "metal", (.30, .29, .28))
    g.block(x - .22, x + .22, r + .02, r + .26, -wide, wide, "under", (.5, .5, .52))


def buffers(g, x, look, y=1.05, beam=RED):
    """The headstock with its two buffers and the coupling."""
    g.block(x - look * .14, x, y - .20, y + .20, -1.32, 1.32, "paint", beam, .02 if g.full else 0)
    if not g.full:
        return
    for s in (-1, 1):
        rows = [(0, .15), (.40, .08), (.40, .235), (.45, .21), (.46, 0)]
        rows = [(look * a, b) for a, b in rows]
        g.drum(rows if look > 0 else rows[::-1], "x", (x, y, s * .86), 9, "metal", (.34, .34, .36))
    g.tube([(x, y - .02, 0), (x + look * .22, y - .05, 0), (x + look * .34, y - .30, 0), (x + look * .24, y - .48, 0)], .04, 5, "metal", (.3, .3, .32))


def snowy(g, x0, x1, half, y, seed, deep=.16, edge=.10, drop=.18, crown=.0):
    """Settled snow along a roof whose height over z is y(z): lumps, and a rounded lip that hangs over both eaves."""
    r = np.random.default_rng(seed)
    n = max(2, int((x1 - x0) / (1.1 if g.full else 4)))
    zz = np.linspace(-half, half, 7 if g.full else 4)
    xs = np.linspace(x0, x1, n + 1)
    H = deep * (.75 + .5 * r.random((n + 1, len(zz))))
    H[[0, -1]] *= .45
    P = np.array([[(x, y(z) + H[i, j] * (1 - .35 * (abs(z) / half) ** 4), z) for j, z in enumerate(zz)] for i, x in enumerate(xs)])
    for i in range(n):
        for j in range(len(zz) - 1):
            g.quad([P[i, j], P[i + 1, j], P[i + 1, j + 1], P[i, j + 1]], (0, 1, 0), "snow", WHITE, (1, 0, 0))
        for s, j in ((-1, 0), (1, -1)):
            a, b = P[i, j], P[i + 1, j]
            da, db = drop * (.5 + r.random()), drop * (.5 + r.random())
            la, lb = a + [0, -H[i, j] * .6, s * edge], b + [0, -H[i + 1, j] * .6, s * edge]
            fa, fb = np.array([a[0], y(half) - da, s * (half + edge * .8)]), np.array([b[0], y(half) - db, s * (half + edge * .8)])
            g.quad([a, b, lb, la], (0, .5, s), "snow", WHITE, (1, 0, 0))
            g.quad([la, lb, fb, fa], (0, 0, s), "snow", (.92, .95, 1), (1, 0, 0))
    for i, look in ((0, -1), (n, 1)):
        for j in range(len(zz) - 1):
            g.quad([P[i, j], P[i, j + 1], (xs[i], y(zz[j + 1]), zz[j + 1]), (xs[i], y(zz[j]), zz[j])], (look, 0, 0), "snow", (.95, .97, 1), (0, 0, 1))


# ---- the engine ----------------------------------------------------------------
def headlamp(g, at):
    """The one great lamp on her smokebox. The Snowgoose loses it on the way: it lies in the furrow."""
    lamp = np.array(at, float)
    g.drum([(-.42, 0), (-.42, .20), (-.36, .27), (0, .27), (.03, .31), (.06, .31), (.06, .26)], "x", lamp, 14, "metal", BRASS)
    q = [lamp + [.03, .26 * math.sin(a), .26 * math.cos(a)] for a in np.arange(8) * math.pi / 4]
    x0, y0, x1, y1 = CELLS["lamp"]
    uv = [((x0 + x1) / 2 / N + math.cos(a) * 26 / N, 1 - (y0 + y1) / 2 / N + math.sin(a) * 26 / N) for a in np.arange(8) * math.pi / 4]
    n = np.cross(q[1] - q[0], q[2] - q[0])
    g.face(q if n[0] > 0 else q[::-1], uv if n[0] > 0 else uv[::-1], GLOW)


def engine(g, plough=False, body=BLACK, trim=RED, at=0.0, lamp=True):
    """A six-coupled express engine. at: where its buffers are; it reaches 13 m back. Returns places the steam needs."""
    X = lambda q: at + q
    full = g.full
    drivers = (-5.5, -7.65, -9.8)
    axis = 2.78
    # frames and what stands on them
    for s in (-1, 1):
        g.block(X(-12.9), X(-.75), .72, 1.32, s * .46 - .04, s * .46 + .04, "under", (.7, .7, .72))
    if not plough:
        buffers(g, X(-.62), 1, beam=trim)
    # the boiler: smokebox, bands of brass, a firebox that widens towards the cab
    tail = -10.7
    lag = lambda k: "plate" if k else "paint"
    rows = [(X(-10.7), 1.16, "paint", body), (X(-8.6), 1.10, "paint", body), (X(-8.55), 1.02, "paint", body), (X(-3.42), .97, "paint", body), (X(-3.40), 1.00, "plate", (.085, .085, .09)), (X(-1.45), 1.00, "plate", (.085, .085, .09)), (X(-1.40), .95, "plate", (.085, .085, .09)), (X(-1.40), .80, "paint", (.09, .09, .095))]
    g.drum(rows, "x", (0, axis, 0), 24, "paint", body)
    g.drum([(X(-1.40), .80, "paint", body), (X(-1.27), .74, "paint", (.10, .10, .11)), (X(-1.17), .50, "paint", (.10, .10, .11)), (X(-1.12), .20, "paint", (.10, .10, .11)), (X(-1.11), 0, "paint", (.10, .10, .11))], "x", (0, axis, 0), 20, "paint", body)  # the dished door
    if full:
        for q in (-8.5, -7.2, -5.9, -4.6, -3.46):
            g.drum([(X(q - .035), 1.015 + (.01 if q > -8 else .05)), (X(q - .035), 1.04 + (.0 if q > -8 else .03)), (X(q + .035), 1.04 + (.0 if q > -8 else .03)), (X(q + .035), 1.0)], "x", (0, axis, 0), 24, "metal", BRASS)
        g.drum([(X(-1.41), .80), (X(-1.38), .86), (X(-1.35), .80)], "x", (0, axis, 0), 20, "metal", (.30, .30, .32))
        for a in np.arange(12) * math.pi / 6:  # door dogs
            g.box((X(-1.34), axis + .80 * math.sin(a), .80 * math.cos(a)), (.08, .07, .07), "metal", (.24, .24, .26))
        g.tube([(X(-1.12), axis, 0), (X(-.98), axis, 0)], .05, 6, "metal", STEEL)
        for a in (.5, 2.6):
            g.bar((X(-1.0), axis, 0), (X(-.98), axis + .34 * math.sin(a), .34 * math.cos(a)), .045, .045, "metal", STEEL)
        for y in (-.35, .35):
            g.bar((X(-1.26), axis + y, -.86), (X(-1.15), axis + y, .30), .05, .07, "metal", (.24, .24, .26))
        g.tube([(X(-1.3), axis + y, -.87) for y in (-.5, .5)], .035, 5, "metal", STEEL)
    # the number, the lamp and its bracket
    g.block(X(-1.62), X(-1.0), axis + .98, axis + 1.05, -.24, .24, "paint", DARK)
    if lamp:
        headlamp(g, [X(-1.05), axis + 1.33, 0])
    if full:
        if lamp:
            g.drum([(-.30, .05), (-.24, .11), (-.12, .11), (-.06, .05)], "x", np.array([X(-1.05), axis + 1.63, 0]), 8, "metal", BRASS)
        g.cell([(X(-1.10), axis - .62, .34), (X(-1.10), axis - .62, -.34), (X(-1.10), axis - .30, -.34), (X(-1.10), axis - .30, .34)], (1, 0, 0), "number")
    # chimney, domes, valves, whistle, bell
    up = np.eye(3)
    sides = 16 if full else 8
    g.lathe([(.46, axis + .86), (.34, axis + 1.02), (.285, axis + 1.10), (.27, axis + 1.62), (.36, axis + 1.70), (.40, axis + 1.78), (.38, axis + 1.86), (.27, axis + 1.86), (.24, axis + 1.55)], (X(-2.45), 0, 0), sides, "paint", (.085, .085, .09), up)
    if full:
        g.lathe([(.375, axis + 1.69), (.42, axis + 1.76), (.42, axis + 1.80), (.375, axis + 1.86)], (X(-2.45), 0, 0), 16, "metal", BRASS, up)
    g.lathe([(.62, axis + .82), (.47, axis + 1.02), (.45, axis + 1.34), (.38, axis + 1.52), (.20, axis + 1.62), (0, axis + 1.64)], (X(-6.45), 0, 0), sides, "metal", BRASS, up)
    g.lathe([(.50, axis + .82), (.36, axis + 1.0), (.34, axis + 1.26), (.26, axis + 1.38), (0, axis + 1.42)], (X(-4.35), 0, 0), sides, "paint", body, up)
    if full:
        for z in (-.16, .16):
            g.lathe([(.10, axis + 1.05), (.09, axis + 1.34), (.12, axis + 1.36), (.12, axis + 1.42), (.05, axis + 1.46), (0, axis + 1.46)], (X(-9.0), 0, z), 8, "metal", BRASS, up)
        g.lathe([(.05, axis + 1.08), (.05, axis + 1.30), (.09, axis + 1.32), (.09, axis + 1.55), (0, axis + 1.60)], (X(-10.0), 0, .3), 8, "metal", BRASS, up)
        g.lathe([(.05, axis + 1.55), (.15, axis + 1.30), (.17, axis + 1.18), (.20, axis + 1.14), (.17, axis + 1.13), (0, axis + 1.16)][::-1], (X(-5.4), .06, 0), 10, "metal", BRASS, up)  # the bell in its yoke
        for z in (-.24, .24):
            g.bar((X(-5.4), axis + .96, z), (X(-5.4), axis + 1.66, z * .8), .05, .05, "metal", STEEL)
        g.bar((X(-5.4), axis + 1.66, -.2), (X(-5.4), axis + 1.66, .2), .05, .05, "metal", STEEL)
        for s in (-1, 1):  # handrails, sand pipes, steam pipes, the feed pump
            zq = s * 1.16
            yq = axis + .32
            g.tube([(X(-1.6), yq, zq * .94), (X(-3.6), yq, zq), (X(-10.6), yq, zq + s * .04)], .028, 5, "metal", STEEL)
            for q in (-1.9, -3.5, -5.2, -6.9, -8.5, -10.3):
                g.bar((X(q), yq, s * .92), (X(q), yq, zq), .04, .04, "metal", BRASS)
            g.tube([(X(-2.45), axis + .30, s * .92), (X(-2.55), axis - .10, s * 1.16), (X(-2.70), 1.9, s * 1.22), (X(-2.75), 1.35, s * 1.12)], .13, 8, "paint", (.09, .09, .10), cap=False)
            g.tube([(X(-4.35), axis + 1.0, s * .30), (X(-4.5), axis + .6, s * .90), (X(-4.7), axis, s * 1.05), (X(-4.72), 1.75, s * 1.02)], .035, 5, "metal", (.30, .30, .32), cap=False)
        g.lathe([(.17, 1.80), (.19, 1.84), (.19, 2.22), (.12, 2.26), (.12, 2.36), (.21, 2.40), (.21, 2.86), (.14, 2.92), (0, 2.94)], (X(-7.0), 0, -1.20), 10, "paint", (.12, .12, .13), up)
        g.tube([(X(-7.0), 2.9, -1.20), (X(-7.0), 3.15, -1.14), (X(-7.8), 3.2, -1.06), (X(-10.4), 3.22, -1.10)], .035, 5, "metal", (1.0, .52, .28), cap=False)
    # the running plate steps up over the cylinders; its edge is red
    for s in (-1, 1):
        a, b = (.92, 1.46) if s > 0 else (-1.46, -.92)
        for x0_, x1_, y in ((-1.2, -4.2, 1.86), (-4.2, -10.7, 2.08)):
            g.block(X(x1_), X(x0_), y - .05, y, a, b, "plate", (.13, .13, .14))
            g.block(X(x1_), X(x0_), y - .16, y - .0, s * 1.46 - .02, s * 1.46 + .02, "paint", trim)
        g.block(X(-4.24), X(-4.16), 1.72, 2.08, a, b, "paint", trim)
        if full and not plough:
            g.bar((X(-1.22), 1.80, s * 1.2), (X(-.70), 1.22, s * 1.2), .46, .05, "plate", (.13, .13, .14))
        for d in drivers:  # splashers over the wheels
            t = np.linspace(0, math.pi, 9 if full else 5)
            R = RD + .10
            pr = [(X(d) + R * math.cos(k), max(2.08, RD + R * math.sin(k) + .16)) for k in t]
            pr = [p for p in pr if p[1] > 2.08 + 1e-6]
            if len(pr) > 1:
                pr = [(pr[0][0] + .12, 2.08)] + pr + [(pr[-1][0] - .12, 2.08)]
                face_ = np.array([(p[0], p[1], s * 1.02) for p in pr])
                nrm = sum(np.cross(face_[k] - face_[0], face_[k + 1] - face_[0]) for k in range(1, len(face_) - 1))
                g.poly(face_ if nrm[2] * s > 0 else face_[::-1], "paint", trim)
                for p, q in zip(pr[:-1], pr[1:]):
                    g.quad([(*p, s * .55), (*q, s * .55), (*q, s * 1.02), (*p, s * 1.02)], (0, 1, 0), "paint", trim)
        # cylinders, and the motion that turns the wheels
        g.drum([(X(-3.75), 0), (X(-3.75), .36), (X(-3.68), .40), (X(-2.12), .40), (X(-2.05), .36), (X(-2.05), 0)], "x", (0, .98, s * 1.16), 14, "paint", trim)
        g.drum([(X(-3.6), 0), (X(-3.6), .19), (X(-2.2), .19), (X(-2.2), 0)], "x", (0, 1.50, s * 1.14), 10, "paint", (.12, .12, .13))
        if full:
            for q in (-3.62, -2.18):
                g.drum([(X(q - .04), .40), (X(q - .04), .425), (X(q + .04), .425), (X(q + .04), .40)], "x", (0, .98, s * 1.16), 14, "metal", BRASS)
            for y in (.80, 1.16):
                g.bar((X(-3.75), y, s * 1.16), (X(-5.10), y, s * 1.16), .07, .07, "metal", STEEL)
            g.bar((X(-5.10), .74, s * 1.16), (X(-5.10), 2.0, s * 1.16), .10, .08, "paint", (.12, .12, .13))
        zc, zr = s * 1.16, s * .93
        pin = CRANK if s > 0 else 0.0  # the two sides stand a quarter turn apart: the shader adds it for s < 0
        if full:
            g.now = (3, X(drivers[1]), CRANK, CRANK)
            g.block(X(-4.55), X(-4.20), .84, 1.12, zc - .09, zc + .09, "metal", STEEL)
            g.tube([(X(-4.3), .98, zc), (X(-3.3), .98, zc)], .045, 6, "metal", (.8, .8, .82))
            # the connecting rod: one end follows the crosshead, the other the crank. The shader blends by how far along a corner is
            a_, b_ = np.array([X(-4.38), .98, zc]), np.array([X(drivers[1]), RD, zc])
            k0 = len(g.f)
            g.now = (5, X(drivers[1]), CRANK, CRANK)
            g.bar(a_, b_, .06, .13, "metal", (.82, .82, .84))
            g.now = (2, X(drivers[1]), CRANK, CRANK)
            g.drum([(-.05, 0), (-.05, .15), (.05, .15), (.05, 0)], "z", b_, 10, "metal", (.82, .82, .84))
            g.bar((X(drivers[0]), RD, zr + s * .05), (X(drivers[2]), RD, zr + s * .05), .06, .12, "metal", (.82, .82, .84))
            for d in drivers:
                g.drum([(-.045, 0), (-.045, .14), (.045, .14), (.045, 0)], "z", (X(d), RD, zr + s * .05), 10, "metal", (.82, .82, .84))
            g.bar((X(drivers[1]), RD, zr), (X(drivers[1]), RD, zc), .10, .10, "metal", STEEL)
            g.now = (0, 0, 0, 0)
    for d in drivers:
        for s in (-1, 1):
            disc(g, X(d), s * .76, s, RD, kind=4, spokes=14, tint=trim, weight=True)
        axle(g, X(d), RD)
    for d in (-1.75, -3.55):
        for s in (-1, 1):
            disc(g, X(d), s * .74, s, .46, spokes=9 if full else 0, tint=trim)
        axle(g, X(d), .46)
    if full:
        for s in (-1, 1):
            g.bar((X(-1.3), .46, s * .60), (X(-4.0), .46, s * .60), .07, .22, "under", (.6, .6, .62))
    # the cab
    roof = lambda half, h: [(h - .42 * (z / half) ** 2, z) for z in np.linspace(-half, half, 9 if full else 5)]
    x0_, x1_ = X(-13.0), X(-10.7)
    for s in (-1, 1):
        z = s * 1.44
        if full:  # a side with a real window in it
            for a, b, c, d in ((x0_, x1_, 1.30, 2.72), (x0_, x0_ + .28, 2.72, 3.52), (x1_ - .24, x1_, 2.72, 3.52), (x0_, x1_, 3.52, 3.86)):
                for zz, look in ((z, s), (z - s * .05, -s)):
                    g.quad([(a, c, zz), (b, c, zz), (b, d, zz), (a, d, zz)], (0, 0, look), "paint", trim if look == s else (.10, .16, .13), (1, 0, 0))
            g.cell([(x1_ - .26 if s < 0 else x0_ + .26, 2.76, z - s * .30), (x0_ + .26 if s < 0 else x1_ - .26, 2.76, z - s * .30), (x0_ + .26 if s < 0 else x1_ - .26, 3.5, z - s * .30), (x1_ - .26 if s < 0 else x0_ + .26, 3.5, z - s * .30)], (0, 0, s), "lamp", GLOW)
            for y0_, y1_ in ((2.66, 2.74), (3.48, 3.56)):
                g.block(x0_ + .2, x1_ - .16, y0_, y1_, z, z + s * .06, "metal", BRASS)
            lo, hi = (x0_ + .30, x1_ - .30) if s > 0 else (x1_ - .30, x0_ + .30)
            g.cell([(lo, 1.72, z + s * .02), (hi, 1.72, z + s * .02), (hi, 1.94, z + s * .02), (lo, 1.94, z + s * .02)], (0, 0, s), "name")
            m = (x0_ + x1_) / 2
            g.cell([(m - s * .30, 2.02, z + s * .02), (m + s * .30, 2.02, z + s * .02), (m + s * .30, 2.60, z + s * .02), (m - s * .30, 2.60, z + s * .02)], (0, 0, s), "badge")
            for y in (.55, .95):  # steps
                g.block(x0_ + .1, x0_ + .62, y, y + .05, z - s * .22, z + s * .04, "plate", (.14, .14, .15))
            g.bar((x0_ + .12, .5, z - s * .02), (x0_ + .12, 1.35, z - s * .02), .05, .05, "paint", (.12, .12, .13))
            g.bar((x0_ + .60, .5, z - s * .02), (x0_ + .60, 1.35, z - s * .02), .05, .05, "paint", (.12, .12, .13))
            g.tube([(x0_ + .03, 1.4, z + s * .05), (x0_ + .03, 2.9, z + s * .05)], .025, 5, "metal", BRASS)
        else:
            g.quad([(x0_, 1.30, z), (x1_, 1.30, z), (x1_, 3.86, z), (x0_, 3.86, z)], (0, 0, s), "paint", trim, (1, 0, 0))
            g.cell([(x0_ + .3, 2.76, z + s * .02), (x1_ - .3, 2.76, z + s * .02), (x1_ - .3, 3.5, z + s * .02), (x0_ + .3, 3.5, z + s * .02)], (0, 0, s), "lamp", GLOW)
    pr = roof(1.44, 4.24)
    front = [(1.30, -1.44)] + pr + [(1.30, 1.44)]
    g.end(front, x1_, 1, "paint", trim)
    if full:
        for z in (-1.0, 1.0):  # spectacles
            g.drum([(0, .25), (.05, .25), (.05, .19)], "x", (x1_, 3.42, z * 1.16), 10, "metal", BRASS)
            q = np.array([(x1_ + .03, 3.42 + .2 * math.sin(a), z * 1.16 + .2 * math.cos(a)) for a in np.arange(8) * math.pi / 4])
            g.face(q[::-1] if np.cross(q[1] - q[0], q[2] - q[0])[0] < 0 else q, [(32 / N, 1 - 880 / N)] * 8, GLOW)
        g.end([(p[0], p[1]) for p in front], x1_ - .06, -1, "paint", (.10, .16, .13))
    g.sheet([(y + .04, z * 1.06) for y, z in pr], x0_ - .45, x1_ + .22, "roof", (.24, .24, .26), inside=(2.0, 0))
    g.sheet([(y - .02, z * 1.04) for y, z in pr], x0_ - .45, x1_ + .22, "paint", (.09, .09, .10), inside=(9.0, 0))
    for s in (-1, 1):
        g.block(x0_ - .45, x1_ + .22, 3.80, 3.90, s * 1.53 - .02, s * 1.53 + .02, "metal", BRASS if full else (.5, .4, .2))
    snowy(g, x0_ - .42, x1_ + .10, 1.44, lambda z: 4.27 - .42 * (z / 1.44) ** 2, 5, .13, .08, .10)
    g.block(x0_ - .5, x1_, 1.18, 1.32, -1.40, 1.40, "plate", (.13, .13, .14))
    # its nose: a pilot of slats, or the great plough
    if plough:
        nose(g, X(-.1), trim)
    else:
        n_ = 9 if full else 3
        for s in (-1, 1):
            for k in range(n_):
                t = (k + .5) / n_
                foot = np.array([X(.62) - t * .95, .16, s * t * 1.28])
                head = np.array([X(-.48) - t * .16, .92, s * t * 1.20])
                g.bar(foot, head, .075 if full else .22, .075, "paint", trim, up=(1, 0, 0))
            g.bar((X(.66), .15, 0), (X(-.36), .15, s * 1.32), .10, .10, "paint", trim)
            g.bar((X(-.48), .94, 0), (X(-.66), .94, s * 1.25), .10, .10, "paint", trim)
    return dict(stack=(X(-2.45), axis + 1.9), lamp=(X(-.98), axis + 1.33), cylinder=(X(-2.0), .75), whistle=(X(-10.0), axis + 1.6))


def nose(g, x, trim):
    """A wedge plough as wide as the line: two bent mouldboards that lift the snow and throw it to both sides."""
    n, m = (9, 7) if g.full else (4, 3)
    top, back = 3.05, -2.0
    P = np.zeros((2, n + 1, m + 1, 3))
    for i, t in enumerate(np.linspace(0, 1, n + 1)):  # from the edge in the middle to the outer wing
        for j, h in enumerate(np.linspace(0, 1, m + 1)):
            wide = 1.62 * t * (1 + .10 * h)
            lean = 1.15 * (1 - h) ** 1.7 * (1 - .15 * t)  # the foot reaches far ahead
            curl = .55 * h ** 3 * t
            y = .10 + (top - .55 * t) * h
            px = x + lean - 1.75 * t + curl * .9 - .15
            for q, s in enumerate((-1, 1)):
                P[q, i, j] = (px, y, s * wide)
    for q, s in enumerate((-1, 1)):
        for i in range(n):
            for j in range(m):
                f = [P[q, i, j], P[q, i + 1, j], P[q, i + 1, j + 1], P[q, i, j + 1]]
                g.quad(f, (1, .4, s * .8), "plate", (.56, .57, .60) if j < 1 else (.95, .40, .05), P[q, i + 1, j] - P[q, i, j])
                g.quad([p - [.05, 0, 0] for p in f], (-1, -.4, -s * .8), "under", (.6, .6, .6))
        for j in range(m):  # the outer edge, with thickness
            f = [P[q, n, j], P[q, n, j] - [.05, 0, 0], P[q, n, j + 1] - [.05, 0, 0], P[q, n, j + 1]]
            g.quad(f, (0, 0, s), "metal", (.6, .6, .62))
        g.tube([P[q, i, m] + [0, .03, 0] for i in range(n + 1)], .055, 6, "metal", (.75, .75, .78))
        if g.full:
            for t in (.35, .8):  # struts to the frame
                i = int(t * n)
                g.bar(P[q, i, 3] - [.05, 0, 0], (x + back, 1.3, s * .9 * t), .10, .10, "paint", (.12, .12, .13))
                g.bar(P[q, i, m - 1] - [.05, 0, 0], (x + back + .1, 2.0, s * .9 * t), .10, .10, "paint", (.12, .12, .13))
    c = P[1, int(n * .62), m - 2]
    if g.full:
        for q, s in enumerate((-1, 1)):  # the railway's sign on either cheek
            i, j = int(n * .45), m - 3
            f = [P[q, i, j], P[q, i + 3, j], P[q, i + 3, j + 2], P[q, i, j + 2]]
            nrm = np.cross(f[1] - f[0], f[2] - f[0])
            nrm = nrm / np.linalg.norm(nrm) * (1 if nrm[0] > 0 else -1) * .035
            f = [p + nrm for p in f]
            g.cell(f if s < 0 else [f[1], f[0], f[3], f[2]], nrm, "brake")


def tender(g, x0, trim=RED, long=6.4, seed=3):
    """The coal wagon behind the engine; x0 its front end."""
    x1 = x0 - long
    half, y0, y1 = 1.42, 1.30, 2.95
    side = [(y0, half), (y1 - .35, half), (y1, half + .16)]
    for s in (-1, 1):
        g.sheet([(y, s * z) for y, z in side], x1, x0, "paint", trim, inside=(1.8, 0))
        g.sheet([(y, s * (z - .06)) for y, z in side], x1 + .05, x0 - .05, "under", (.7, .7, .7), inside=(2.0, s * 4))
        g.bar((x1, y1 + .02, s * (half + .14)), (x0, y1 + .02, s * (half + .14)), .10, .06, "metal", BRASS)
        g.bar((x1, y0 + .1, s * (half + .01)), (x0, y0 + .1, s * (half + .01)), .03, .05, "metal", BRASS)
        if g.full:
            m, w = (x0 + x1) / 2, 2.55
            g.cell([(m - s * w, 1.62, s * (half + .025)), (m + s * w, 1.62, s * (half + .025)), (m + s * w, 2.42, s * (half + .025)), (m - s * w, 2.42, s * (half + .025))], (0, 0, s), "road")
    for x, look in ((x0, 1), (x1, -1)):
        g.quad([(x, y0, -half), (x, y0, half), (x, y1, half + .16), (x, y1, -half - .16)], (look, 0, 0), "paint", trim, (0, 0, 1))
        g.quad([(x - look * .06, y0, -half), (x - look * .06, y0, half), (x - look * .06, y1, half + .1), (x - look * .06, y1, -half - .1)], (-look, 0, 0), "under", (.7, .7, .7), (0, 0, 1))
    r = np.random.default_rng(seed)
    nx, nz = (12, 7) if g.full else (4, 3)
    X, Z = np.linspace(x1 + .06, x0 - .06, nx + 1), np.linspace(-half - .06, half + .06, nz + 1)
    H = np.array([[2.62 + .75 * math.exp(-((x - (x0 + x1) / 2 - .4) / 2.0) ** 2 - (z / 1.0) ** 2) + r.uniform(-.09, .09) * g.full for z in Z] for x in X])
    for i in range(nx):
        for j in range(nz):
            q = [(X[i], H[i, j], Z[j]), (X[i + 1], H[i + 1, j], Z[j]), (X[i + 1], H[i + 1, j + 1], Z[j + 1]), (X[i], H[i, j + 1], Z[j + 1])]
            g.quad(q, (0, 1, 0), "coal", WHITE, (1, 0, 0))
    g.block(x1 + .1, x0 - .1, 1.02, 1.30, -1.2, 1.2, "under", (.8, .8, .82))
    for x in (x0 - 1.45, x1 + 1.45):
        bogie(g, x, .48, 1.9)
    buffers(g, x1 - .06, -1, beam=trim)
    if g.full:  # a ladder and lamps at the back
        for z in (.55, .95):
            g.bar((x1 - .08, 1.3, z), (x1 - .08, 2.95, z), .04, .04, "metal", STEEL)
        for y in np.arange(1.5, 2.9, .3):
            g.bar((x1 - .08, y, .55), (x1 - .08, y, .95), .03, .03, "metal", STEEL)


def carriage(g, x0, long=14.8, seed=0, last=False):
    """A saloon with lit windows, a raised roof light, bogies and end platforms; x0 its front end."""
    x1, half, y0, y1 = x0 - long, 1.45, 1.12, 3.56
    a, b, wide, high = ROWS["side"]
    n = int(round((long - 1.5) / 2.1))
    bay = (long - 1.5) / n
    e0, e1 = x0 - .75, x1 + .75  # the body ends here, open platforms beyond it
    px = 1024 / 4
    vy = lambda row: y0 + (y1 - y0) * (1 - (row - 2) / 316)
    V = lambda row: 1 - (a + row) / N
    wx0, wx1, wr0, wr1 = 42 / px, 1 - 42 / px, 68, 172  # the pane in the picture
    for s in (-1, 1):
        z = s * half
        for k in range(n):
            xa = e0 - bay * k  # towards the back
            pic = (k + seed) % 4 / 4 if s > 0 else (3 - (k + seed + 1) % 4) / 4
            # who stands on the +z side and looks at it has +x on the left: the picture is never mirrored
            left, right = (xa, xa - bay) if s > 0 else (xa - bay, xa)
            X = lambda t: left + (right - left) * t
            U = lambda t: pic + t / 4
            rows, cols = [2, wr0, wr1, 318], [0, wx0, wx1, 1]
            if not g.full:
                q = [(X(0), y0, z), (X(1), y0, z), (X(1), y1, z), (X(0), y1, z)]
                uv = [(U(0), V(318)), (U(1), V(318)), (U(1), V(2)), (U(0), V(2))]
                ok = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))[2] * s > 0
                g.face(q if ok else q[::-1], uv if ok else uv[::-1])
                continue
            for i in range(3):
                for j in range(3):
                    inn = i == 1 and j == 1
                    d = s * .09 if inn else 0
                    q = [(X(cols[j]), vy(rows[i + 1]), z - d), (X(cols[j + 1]), vy(rows[i + 1]), z - d), (X(cols[j + 1]), vy(rows[i]), z - d), (X(cols[j]), vy(rows[i]), z - d)]
                    uv = [(U(cols[j]), V(rows[i + 1])), (U(cols[j + 1]), V(rows[i + 1])), (U(cols[j + 1]), V(rows[i])), (U(cols[j]), V(rows[i]))]
                    ok = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))[2] * s > 0
                    g.face(q if ok else q[::-1], uv if ok else uv[::-1])
            c = [(X(wx0), vy(wr1)), (X(wx1), vy(wr1)), (X(wx1), vy(wr0)), (X(wx0), vy(wr0))]
            m = np.mean(c, 0)
            for p, q in zip(c, c[1:] + c[:1]):  # the reveal round the pane
                g.quad([(*p, z), (*q, z), (*q, z - s * .09), (*p, z - s * .09)], (m[0] - (p[0] + q[0]) / 2, m[1] - (p[1] + q[1]) / 2, 0), "wood", (.42, .24, .12))
            g.block(min(X(wx0 - .05), X(wx1 + .05)), max(X(wx0 - .05), X(wx1 + .05)), vy(wr1 + 12), vy(wr1 + 5), z, z + s * .05, "metal", BRASS)
        g.block(e1, e0, y0 - .10, y0 + .02, z - s * .10, z + s * .03, "metal", BRASS if g.full else (.6, .45, .2))
        g.block(x1, x0, .86, y0 - .10, z - s * .30, z - s * .06, "under", (.75, .75, .78))
    # the ends of the body, with a door each
    lower = lambda z: 3.96 - .40 * (z / half) ** 2
    zz = np.linspace(-half, half, 9 if g.full else 5)
    for x, look in ((e0, 1), (e1, -1)):
        g.end([(y0, -half)] + [(lower(z), z) for z in zz] + [(y0, half)], x, look, "paint", (.46, .04, .035))
        if g.full:
            g.block(min(x, x + look * .04), max(x, x + look * .04), y0, 3.2, -.42, .42, "wood", (.55, .30, .15))
            g.cell([(x + look * .05, 2.25, .28 * look), (x + look * .05, 2.25, -.28 * look), (x + look * .05, 3.02, -.28 * look), (x + look * .05, 3.02, .28 * look)], (look, 0, 0), "lamp")
        xo = x + look * .75
        g.block(min(x, xo), max(x, xo), .98, y0, -1.36, 1.36, "wood", (.36, .26, .2))
        if g.full:
            for s in (-1, 1):  # railings, steps and roof posts of the platform
                for zq in (.50, .92, 1.33):
                    g.bar((xo - look * .05, y0, s * zq), (xo - look * .05, 2.05, s * zq), .035, .035, "metal", (.16, .16, .17))
                g.bar((xo - look * .05, 2.05, s * .46), (xo - look * .05, 2.05, s * 1.36), .05, .05, "metal", BRASS)
                g.bar((xo - look * .05, y0, s * 1.36), (xo - look * .05, 3.64, s * 1.36), .05, .05, "metal", BRASS)
                for e_ in (.13, .62):  # what the steps hang on
                    g.bar((x + look * e_, .42, s * 1.40), (x + look * e_, 1.0, s * 1.34), .035, .05, "paint", (.12, .12, .13), up=(1, 0, 0))
                for k_, y in enumerate((.42, .72)):
                    g.block(min(x + look * .12, xo - look * .10), max(x + look * .12, xo - look * .10), y, y + .05, s * (1.42 - .08 * k_) - .12, s * (1.42 - .08 * k_) + .12, "plate", (.15, .15, .16))
        buffers(g, xo + look * .02, look, beam=(.12, .12, .13))
    # the roof: a low arch, and the long roof light on top of it
    pr = [(lower(z), z * 1.07) for z in zz]
    g.sheet([(y + .05, z) for y, z in pr], x1 - .05, x0 + .05, "roof", (.50, .47, .46), inside=(2.0, 0))
    g.sheet([(y - .02, z * .99) for y, z in pr], x1 - .05, x0 + .05, "paint", (.50, .46, .40), inside=(9.0, 0))
    for x, look in ((x1 - .05, -1), (x0 + .05, 1)):
        q = [(x, y + .05, z) for y, z in pr] + [(x, y - .02, z * .99) for y, z in pr[::-1]]
        for k in range(len(pr) - 1):
            g.quad([(x, pr[k][0] + .05, pr[k][1]), (x, pr[k + 1][0] + .05, pr[k + 1][1]), (x, pr[k + 1][0] - .02, pr[k + 1][1]), (x, pr[k][0] - .02, pr[k][1])], (look, 0, 0), "paint", (.12, .10, .10))
    ca, cb = x1 + 1.5, x0 - 1.5
    for s in (-1, 1):
        g.quad([(ca, 3.86, s * .72), (cb, 3.86, s * .72), (cb, 4.26, s * .72), (ca, 4.26, s * .72)], (0, 0, s), "wood", (.42, .24, .12), (1, 0, 0))
        if g.full:
            m = int((cb - ca) / 1.05)
            for k in range(m):  # its small panes glow
                xa = ca + (cb - ca) * (k + .16) / m
                xb = ca + (cb - ca) * (k + .84) / m
                q = [(xa, 3.99, s * .735), (xb, 3.99, s * .735), (xb, 4.18, s * .735), (xa, 4.18, s * .735)]
                g.cell(q if s > 0 else [q[1], q[0], q[3], q[2]], (0, 0, s), "lamp", GLOW)
        else:
            g.cell([(ca, 3.99, s * .735), (cb, 3.99, s * .735), (cb, 4.18, s * .735), (ca, 4.18, s * .735)], (0, 0, s), "lamp", GLOW)
    cr = lambda z: 4.42 - .16 * (z / .80) ** 2
    zz2 = np.linspace(-.80, .80, 5 if g.full else 3)
    g.sheet([(cr(z), z) for z in zz2], ca - .12, cb + .12, "roof", (.50, .47, .46), inside=(3.0, 0))
    for x, look in ((ca, -1), (cb, 1)):
        g.end([(3.8, -.72)] + [(cr(z) - .02, z * .9) for z in zz2] + [(3.8, .72)], x, look, "wood", (.42, .24, .12))
    snowy(g, ca - .06, cb + .06, .78, cr, seed + 11, .15, .08, .08)
    for s in (-1, 1):  # snow lies along both lower roofs as well
        m = max(2, int((x0 - x1) / (1.6 if g.full else 6)))
        r = np.random.default_rng(seed * 7 + s + 3)
        xs = np.linspace(x1 + .1, x0 - .1, m + 1)
        h0, h1 = .10 + .10 * r.random(m + 1), .05 + .07 * r.random(m + 1)
        for k in range(m):
            I = lambda q, h: np.array([xs[q], lower(.76) + .06 + h[q], s * .74])
            O = lambda q, h: np.array([xs[q], lower(half) + .05 + h[q], s * (half * 1.07 - .02)])
            F_ = lambda q, h: np.array([xs[q], lower(half) - .06 - h[q], s * (half * 1.07 + .06)])
            g.quad([I(k, h0), I(k + 1, h0), O(k + 1, h1), O(k, h1)], (0, 1, 0), "snow", WHITE, (1, 0, 0))
            g.quad([O(k, h1), O(k + 1, h1), F_(k + 1, h1), F_(k, h1)], (0, .2, s), "snow", (.94, .97, 1), (1, 0, 0))
    if g.full:  # vents, truss rods, boxes under the floor
        for k in range(4):
            g.lathe([(.10, 4.36), (.10, 4.57), (.18, 4.61), (.03, 4.72)], (ca + (cb - ca) * (k + .5) / 4, 0, 0), 7, "paint", (.16, .16, .17), np.eye(3))
        m = (x0 + x1) / 2
        for s in (-1, 1):
            z = s * 1.05
            g.tube([(m - 4.4, .98, z), (m - 1.6, .42, z), (m + 1.6, .42, z), (m + 4.4, .98, z)], .03, 5, "metal", (.25, .25, .27), cap=False)
            for d in (-1.6, 1.6):
                g.bar((m + d, .40, z), (m + d, .95, z), .06, .06, "paint", (.12, .12, .13))
        g.block(m - .95, m + .85, .50, .94, -.72, .72, "plate", (.20, .20, .22))
        g.drum([(m + 1.4, 0), (m + 1.42, .20), (m + 2.7, .20), (m + 2.72, 0)], "x", (0, .74, .45), 8, "paint", (.14, .14, .15))
    for x in (x0 - 2.5, x1 + 2.5):
        bogie(g, x, .46, 2.2)
    if last:  # the tail: two red lamps
        for s in (-1, 1):
            x = x1 - .04
            g.box((x, 1.62, s * .95), (.14, .30, .22), "paint", (.10, .10, .11))
            g.cell([(x - .08, 1.51, -.09 + s * .95), (x - .08, 1.51, .09 + s * .95), (x - .08, 1.72, .09 + s * .95), (x - .08, 1.72, -.09 + s * .95)], (-1, 0, 0), "red")


def boxcar(g, x0, long=9.4, tint=(.42, .16, .10), seed=0, wheels=True, roof_snow=True, sides=(-1, 1), under=True):
    """A plank-sided goods van with steel ribs, a sliding door and a roof walk; x0 its front end. wheels "plain": it has long stood in the snow to its axles, nobody sees its springs."""
    x1, half, y0, y1 = x0 - long, 1.42, 1.16, 3.42
    dark = tuple(np.array(tint) * .5)
    m = (x0 + x1) / 2
    for s in (-1, 1):
        z = s * half
        if s not in sides and g.full:
            g.quad([(x1, y0, z), (x0, y0, z), (x0, y1, z), (x1, y1, z)], (0, 0, s), "wood", tint, (1, 0, 0))
            continue
        for k in range(2):
            ya, yb = y0 + (y1 - y0) * k / 2, y0 + (y1 - y0) * (k + 1) / 2
            g.quad([(x1, ya, z), (x0, ya, z), (x0, yb, z), (x1, yb, z)], (0, 0, s), "wood", tint, (1, 0, 0))
        g.block(m - 1.0, m + 1.0, y0 + .02, y1 - .12, z, z + s * .09, "wood", tuple(np.array(tint) * .82))
        if not g.full:
            continue
        for a in (m - 1.0, m, m + 1.0):
            g.block(a - .045, a + .045, y0 + .02, y1 - .12, z + s * .09, z + s * .14, "paint", dark)
        g.bar((m - 1.0, y0 + .10, z + s * .12), (m + 0, y1 - .22, z + s * .12), .04, .07, "paint", dark, up=(0, 0, 1))
        g.bar((m + 1.0, y0 + .10, z + s * .12), (m + 0, y1 - .22, z + s * .12), .04, .07, "paint", dark, up=(0, 0, 1))
        g.bar((m - 2.3, y1 - .04, z + s * .12), (m + 1.2, y1 - .04, z + s * .12), .05, .07, "metal", STEEL)
        g.bar((m - 1.2, y0 - .02, z + s * .10), (m + 2.0, y0 - .02, z + s * .10), .05, .06, "metal", STEEL)
        g.bar((m + .82, 2.0, z + s * .17), (m + .82, 2.55, z + s * .17), .05, .05, "metal", STEEL)
        for a in np.concatenate([np.linspace(x1 + .05, m - 1.35, 4), np.linspace(m + 1.35, x0 - .05, 4)]):
            g.block(a - .045, a + .045, y0 - .08, y1 + .02, z, z + s * .085, "plate", dark)
        for q0, q1 in ((x1 + .05, x1 + .05 + (m - 1.4 - x1) / 3), (x0 - .05, x0 - .05 - (m - 1.4 - x1) / 3)):
            g.bar((q0, y0, z + s * .05), (q1, y1, z + s * .05), .05, .08, "plate", dark, up=(0, 0, 1))
        c = (m + 1.35 + x0) / 2
        g.cell([(c - s * .62, 2.05, z + s * .10), (c + s * .62, 2.05, z + s * .10), (c + s * .62, 2.62, z + s * .10), (c - s * .62, 2.62, z + s * .10)], (0, 0, s), "herald")
        g.block(x1, x0, y0 - .20, y0 - .02, z - s * .10, z + s * .02, "plate", dark)
    rf = lambda z: 3.80 - .36 * (z / half) ** 2
    zz = np.linspace(-half, half, 7 if g.full else 3)
    for x, look in ((x0, 1), (x1, -1)):
        g.end([(y0, -half)] + [(rf(z), z) for z in zz] + [(y0, half)], x, look, "wood", tint)
        if g.full:
            for zq in (-1.36, -.5, .5, 1.36):
                g.block(min(x, x + look * .07), max(x, x + look * .07), y0 - .05, rf(zq) - .02, zq - .05, zq + .05, "plate", dark)
            for y in np.arange(1.4, 3.6, .34):  # rungs
                g.bar((x + look * .10, y, .62), (x + look * .10, y, 1.08), .03, .03, "metal", STEEL)
            for zq in (.62, 1.08):
                g.bar((x + look * .10, 1.2, zq), (x + look * .10, 3.6, zq), .035, .035, "metal", STEEL)
    g.sheet([(rf(z) + .04, z * 1.06) for z in zz], x1 - .08, x0 + .08, "roof", (.30, .29, .30), inside=(2.0, 0))
    if roof_snow:
        snowy(g, x1 - .02, x0 + .02, half * 1.03, lambda z: rf(z) + .03, seed + 71, .20, .10, .16)
    if under:
        g.block(x1 + .1, x0 - .1, .86, y0, -.42, .42, "under", (.8, .8, .82))
    if wheels:
        full, g.full = g.full, g.full and wheels != "plain"
        for x in (x0 - 1.7, x1 + 1.7):
            bogie(g, x, .44, 1.7)
        g.full = full
        buffers(g, x0 + .04, 1, beam=(.12, .12, .13))
        buffers(g, x1 - .04, -1, beam=(.12, .12, .13))


def tank(g, x0, long=9.4, tint=(.16, .17, .19), seed=0):
    """A tank wagon on saddles, with a dome, a walk and straps."""
    x1, m = x0 - long, x0 - long / 2
    c, R = 2.36, 1.08
    a, b = x1 + .45, x0 - .45
    g.drum([(a, 0), (a + .05, R * .55), (a + .22, R * .88), (a + .45, R), (b - .45, R), (b - .22, R * .88), (b - .05, R * .55), (b, 0)], "x", (0, c, 0), 20, "plate", tint)
    g.block(x1, x0, .92, 1.16, -1.2, 1.2, "under", (.9, .9, .92))
    if g.full:
        for q in (a + .9, a + 2.6, b - 2.6, b - .9):
            g.drum([(q - .05, R), (q - .05, R + .03), (q + .05, R + .03), (q + .05, R)], "x", (0, c, 0), 20, "metal", STEEL)
        for s in (-1, 1):
            g.tube([(a + .2, 2.55, s * 1.22), (b - .2, 2.55, s * 1.22)], .028, 5, "metal", STEEL)
            for q in np.linspace(a + .4, b - .4, 5):
                g.bar((q, 2.50, s * R * .98), (q, 2.55, s * 1.22), .035, .035, "metal", STEEL)
            for q in (a + 1.2, b - 1.2):
                g.quad([(q - .22, 1.16, s * 1.0), (q + .22, 1.16, s * 1.0), (q + .18, 1.72, s * .92), (q - .18, 1.72, s * .92)], (0, 0, s), "plate", (.14, .14, .15))
            g.cell([(m - s * .95, 2.02, s * 1.115), (m + s * .95, 2.02, s * 1.115), (m + s * .95, 2.72, s * 1.10), (m - s * .95, 2.72, s * 1.10)], (0, 0, s), "herald")
            for z in (m + 1.0, m + 1.45):
                g.bar((z, 1.1, s * 1.16), (z, 3.3, s * .52), .035, .035, "metal", STEEL)
            for t in np.linspace(.08, .95, 7):
                g.bar((m + 1.0, 1.1 + 2.2 * t, s * (1.16 - .64 * t)), (m + 1.45, 1.1 + 2.2 * t, s * (1.16 - .64 * t)), .03, .03, "metal", STEEL)
    g.lathe([(.50, c + R - .16), (.46, c + R + .34), (.52, c + R + .36), (.44, c + R + .46), (0, c + R + .50)], (m, 0, 0), 14 if g.full else 8, "plate", tint, np.eye(3))
    r = np.random.default_rng(seed)
    n = 8 if g.full else 3
    for p, q in ((a + .5, m - .62), (m + .62, b - .5)):  # snow along the ridge
        xs = np.linspace(p, q, n + 1)
        hh = .10 + .12 * r.random(n + 1)
        hh[[0, -1]] = .02
        t = np.linspace(-.62, .62, 5)
        ring = lambda i: np.array([(xs[i], c + (R + hh[i] * (1 - (k / .68) ** 2) + .01) * math.cos(k), (R + hh[i] * (1 - (k / .68) ** 2) + .01) * math.sin(k)) for k in t])
        for i in range(n):
            A, Bq = ring(i), ring(i + 1)
            for k in range(4):
                g.quad([A[k], Bq[k], Bq[k + 1], A[k + 1]], (0, 1, 0), "snow", WHITE, (1, 0, 0))
    for x in (x0 - 1.7, x1 + 1.7):
        bogie(g, x, .44, 1.7)
    buffers(g, x0 + .04, 1, beam=(.12, .12, .13))
    buffers(g, x1 - .04, -1, beam=(.12, .12, .13))


def logs(g, x0, long=9.4, seed=0):
    """A flat wagon stacked with tree trunks between stakes."""
    x1, r = x0 - long, np.random.default_rng(seed)
    g.block(x1, x0, .96, 1.20, -1.38, 1.38, "wood", (.34, .25, .19))
    for s in (-1, 1):
        g.block(x1, x0, .92, 1.16, s * 1.38 - .02, s * 1.38 + .06, "plate", (.16, .16, .17))
        for x in np.linspace(x1 + .5, x0 - .5, 5 if g.full else 3):
            g.bar((x, 1.0, s * 1.42), (x, 3.0, s * 1.42), .11, .11, "wood", (.30, .22, .17))
    rows = [(-.98, 1.52), (-.33, 1.52), (.33, 1.52), (.98, 1.52), (-.66, 2.07), (0, 2.07), (.66, 2.07), (-.33, 2.62), (.33, 2.62)]
    for z, y in rows:
        R, d = r.uniform(.27, .33), r.uniform(-.35, .35)
        xs = [x1 + .25 + d * .5, (x0 + x1) / 2, x0 - .25 + d * .5]
        c = tuple(np.array((.40, .27, .19)) * r.uniform(.8, 1.15))
        k = 9 if g.full else 5
        g.tube([(x, y + r.uniform(-.02, .02), z) for x in xs], [R, R * .96, R * .90], k, "wood", c, cap=False)
        for x, look, q in ((xs[0], -1, R), (xs[2], 1, R * .90)):
            f = np.array([(x, y + q * math.sin(a), z + q * math.cos(a)) for a in np.arange(k) / k * 2 * math.pi])
            g.poly(f if np.cross(f[1] - f[0], f[2] - f[0])[0] * look > 0 else f[::-1], "wood", (.92, .72, .46))
    g_ = lambda z: 2.90 - .20 * (abs(z) / .8) ** 2
    snowy(g, x1 + .5, x0 - .5, .62, g_, seed + 9, .13, .10, .22)
    if g.full:
        for x in np.linspace(x1 + 2, x0 - 2, 2):
            g.tube([(x, 1.1, -1.42), (x, 2.4, -1.12), (x, 2.98, -.45), (x, 2.98, .45), (x, 2.4, 1.12), (x, 1.1, 1.42)], .025, 4, "metal", (.3, .3, .32), cap=False)
    for x in (x0 - 1.7, x1 + 1.7):
        bogie(g, x, .44, 1.7)
    buffers(g, x0 + .04, 1, beam=(.12, .12, .13))
    buffers(g, x1 - .04, -1, beam=(.12, .12, .13))


# ---- whole trains ---------------------------------------------------------------
def cars(g, k):
    """Carriages and wagons at three depths: full, and in a train that is only flown over their far shape under a full engine."""
    g.full = True if k is True else False


def express(g=None, saloons=3, lamp=True):
    """The red express: engine, tender, three saloons. About 66 m. At the end of the way she has lost her last one, and her lamp."""
    g = g or Stock()
    deep = g.full
    g.places = engine(g, body=(.105, .11, .125), trim=(.52, .035, .03), at=-.7, lamp=lamp)
    tender(g, -14.4, (.52, .035, .03))
    cars(g, deep)
    for k in range(saloons):
        carriage(g, -21.4 - k * 15.4, 14.8, k, last=k == 2)
    g.long = 21.4 + saloons * 15.4
    return g


def freight(g=None):
    """The snow-plough goods: a black engine behind its orange plough, vans, a tank, logs. About 66 m."""
    g = g or Stock()
    deep = g.full
    g.places = engine(g, plough=True, body=(.085, .09, .10), trim=(.10, .20, .24), at=-1.2)
    tender(g, -14.9, (.10, .20, .24), seed=9)
    cars(g, deep)
    x = -22.0
    for k, make in enumerate((lambda x: boxcar(g, x, seed=1, tint=(.44, .16, .10)), lambda x: tank(g, x, seed=2), lambda x: logs(g, x, seed=3), lambda x: boxcar(g, x, seed=4, tint=(.20, .28, .22)))):
        make(x)
        x -= 10.6
    g.long = -x
    return g


def mesh(bpy, name, g, material=None, specks=None):
    """The Blender mesh with everything the shader reads: colour (tint), UV 1 the picture, UV 2 where a wheel's middle is (x along, y up), UV 3 its kind and radius."""
    import bmesh
    v = np.array(g.v, float)
    B = np.stack([-v[:, 0], -v[:, 2], v[:, 1]], 1)
    me = bpy.data.meshes.new(name)
    me.from_pydata(B.tolist(), [], [tuple(reversed(f)) for f in g.f])
    uv, a, b = (me.uv_layers.new(name=n) for n in ("UVMap", "Turn", "Kind"))
    col = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    U, A, K, C = [], [], [], []
    for f, q, t, m in zip(g.f, g.uv, g.tint, g.moves):
        n = len(f)
        U += [tuple(p) for p in q[::-1]]
        A += [(m[1], m[2])] * n
        K += [(m[0], m[3])] * n
        C += [(*t, 1.0)] * n
    uv.data.foreach_set("uv", np.array(U, np.float32).ravel())
    a.data.foreach_set("uv", np.array(A, np.float32).ravel())
    b.data.foreach_set("uv", np.array(K, np.float32).ravel())
    col.data.foreach_set("color", np.clip(np.array(C, np.float32), 0, 1).ravel())
    me.color_attributes.active_color = col
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0008)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(37))
    me.uv_layers.active = me.uv_layers["UVMap"]
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    if material:
        me.materials.append(material)
    return o


if __name__ == "__main__":
    import bpy
    from mathutils import Vector
    out = ROOT / (sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "output/rails/train")
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    m = bpy.data.materials.new("Train")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n.get("Principled BSDF") or n.new("ShaderNodeBsdfPrincipled")
    im = n.new("ShaderNodeTexImage")
    im.image = bpy.data.images.load(str(ROOT / "Assets/Alpspace/Rails/Train.png"))
    im.image.alpha_mode = "CHANNEL_PACKED"
    vc = n.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    mix = n.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs[0].default_value = 1
    l.new(im.outputs[0], mix.inputs[6]), l.new(vc.outputs[0], mix.inputs[7])
    l.new(mix.outputs[2], p.inputs["Base Color"])
    l.new(im.outputs[0], p.inputs["Emission Color"])
    l.new(im.outputs[1], p.inputs["Emission Strength"])
    p.inputs["Roughness"].default_value = .42
    objs = {}
    for k, make in (("express", express), ("freight", freight)):
        for full in (True, False):
            g = make(Stock(full))
            o = objs[k, full] = mesh(bpy, f"{k}_{'full' if full else 'far'}", g, m)
            print("TRAIN", o.name, "triangles", sum(len(q.vertices) - 2 for q in o.data.polygons), "corners", len(o.data.vertices), "length", round(g.long, 2), g.places, flush=True)
            o.location = (0, {"express": 0, "freight": -9}[k] - (0 if full else 40), 0)
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy, sun.angle, sun.color = 5, .02, (1, .78, .52)
    so = bpy.data.objects.new("Sun", sun)
    so.rotation_euler = (math.radians(62), 0, math.radians(-140))
    sc.collection.objects.link(so)
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background") or w.node_tree.nodes.new("ShaderNodeBackground")
    wo = w.node_tree.nodes.get("World Output") or w.node_tree.nodes.new("ShaderNodeOutputWorld")
    w.node_tree.links.new(bg.outputs[0], wo.inputs[0])
    bg.inputs[0].default_value, bg.inputs[1].default_value = (.45, .58, .9, 1), .9
    fl = bpy.data.meshes.new("floor")
    fl.from_pydata([(-60, -80, 0), (120, -80, 0), (120, 40, 0), (-60, 40, 0)], [], [(0, 1, 2, 3)])
    sc.collection.objects.link(bpy.data.objects.new("floor", fl))
    sc.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in {e.identifier for e in type(sc.render).bl_rna.properties["engine"].enum_items} else "BLENDER_EEVEE_NEXT"
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    sc.render.image_settings.file_format = "JPEG"
    sc.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    # Blender: x = -train x, y = -z
    for name, eye, to, f in (("express_front", (-7, 9, 3.2), (4, .2, 2.0), 30), ("express_side", (9, 15, 3.4), (9, 0, 2.2), 30), ("express_cars", (30, 12, 5.5), (37, 0, 2.4), 30), ("express_back", (75, 8, 3.5), (62, 0, 2.2), 30), ("express_wheels", (7, 6.5, 1.8), (7.6, 0, 1.4), 30),
                             ("freight_front", (-8, 0, 3.0), (3, -9, 1.9), 30), ("freight_cars", (28, 4, 5.0), (40, -9, 2.0), 30), ("far", (10, -20, 6.0), (30, -44, 1.0), 26)):
        cam.location = eye
        cam.rotation_euler = (Vector(to) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = f
        sc.render.filepath = str(out / f"{name}.jpg")
        bpy.ops.render.render(write_still=True)
