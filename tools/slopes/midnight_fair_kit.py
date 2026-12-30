"""What Midnight Fair is modelled with. Everything is made in local metres (x right, y up, z ahead) and put where it stands by g.at(). A face knows its paint (strip of Trim.png or cell of Signs.png), its tint, how much light of its own it has,
how far it sways, and in which grades it stands: 1 near, 2 middle, 4 far. Lamps are kept apart: one point each, the shader makes them round and lets them run."""
import math
from contextlib import contextmanager
import numpy as np
import meshkit
from meshkit import Geo, STRIP, frame, rot_y
STRIP.update(pictures=7, carve=8, bead=9, panel=10, stripeb=11, gold=12, fur=13, canvas=14, night=15)
W1, CREAM, REDP, TEALP, BLUEP, PLUMP, GREENP, YELP, DARKP = (1, 1, 1), (1.0, .93, .80), (.62, .045, .040), (.045, .36, .37), (.06, .15, .44), (.30, .055, .30), (.07, .30, .15), (.92, .52, .09), (.10, .09, .12)
AMBER, WARM, ROSE, AQUA, MINT, VIOL, WHITE = (1.0, .50, .13), (1.0, .74, .38), (1.0, .10, .30), (.10, .85, 1.0), (.25, 1.0, .55), (.62, .22, 1.0), (1.0, .93, .80)
NEAR, MID, FAR, VAST = 1, 2, 4, 8  # VAST: two hundred metres of the fair in one piece, from 235 m on
lin = np.linspace
def rx(d): a = math.radians(d); c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def rz(d): a = math.radians(d); c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


TURNED = []


def thin(p, tol):
    """Which points of a line are needed so that it stays within tol of what it was."""
    keep = {0, len(p) - 1}; jobs = [(0, len(p) - 1)]
    while jobs:
        a, b = jobs.pop()
        if b - a < 2: continue
        d = p[b] - p[a]; L = np.linalg.norm(d); q = p[a + 1:b] - p[a]; h = np.linalg.norm(q, axis=1) if L < 1e-6 else np.linalg.norm(q - np.outer(q @ d / L, d / L), axis=1); i = int(np.argmax(h))
        if h[i] > tol: keep.add(a + 1 + i); jobs += [(a, a + 1 + i), (a + 1 + i, b)]
    return sorted(keep)


COUNT = {} if __import__("os").environ.get("FAIR_COUNT") else None  # a trial build that tells who makes the triangles
def count(m, n, kit=None):
    f = __import__("sys")._getframe(2); name = ""
    while f:
        c = f.f_code
        if "midnight_fair_rides" in c.co_filename or "midnight_fair_forms" in c.co_filename or "midnight_fair_giants" in c.co_filename: name = c.co_name
        elif "dress" in c.co_filename or "fair_long" in c.co_filename or c.co_filename.startswith("<"): name = f"{name}@{f.f_lineno}"; break
        f = f.f_back
    q = COUNT.setdefault(name, [0, 0, 0])
    for i, g in enumerate((1, 2, 4)): q[i] += n if m & g else 0
    if kit is not None:
        q = kit.who.setdefault(name, [0, 0, 0, 0])
        for i, g in enumerate((1, 2, 4, 8)): q[i] += n if m & g else 0


class Kit(Geo):
    coarse = False  # what stands up on the banks, never close to a rider: its near grade is the middle one

    def __init__(self):
        super().__init__()
        self.R, self.o, self.k = np.eye(3), np.zeros(3), 1.0
        self.kind, self.glow, self.sway, self.grade = [], [], [], []
        self._g, self._s, self._m, self._d = 0.0, 0.0, 15, None; self.norm = {}; self._keep = 0; self._fine = 1.0; self._hide = None; self.who = {}; self._plain = False
        self.lamps = []      # x y z, r g b, size, pattern, phase, grade
        self.pools = []      # light for the bake: x y z, r g b, strength, reach

    @contextmanager
    def at(self, o=(0, 0, 0), yaw=0.0, tilt=(0, 0), R=None, scale=1.0):
        old = self.R, self.o, self.k
        turn = (rot_y(yaw) @ rx(tilt[0]) @ rz(tilt[1])) if R is None else R
        self.o, self.R, self.k = self.o + self.R @ (np.asarray(o, float) * self.k), self.R @ turn, self.k * scale
        yield self
        self.R, self.o, self.k = old

    @contextmanager
    def only(self, mask):
        old, self._m = self._m, self._m & mask
        yield self
        self._m = old

    @contextmanager
    def lit(self, glow):
        old, self._g = self._g, glow
        yield self
        self._g = old

    def world(self, p):
        return self.o + (np.asarray(p, float) * self.k) @ self.R.T

    def face(self, pts, uv, tint=W1, sheet=0, light=None, sway=None):
        p = self.world(pts)
        if self._m == 0 or len(p) < 3:
            return
        m = self._m
        if self._hide is not None:  # what stands against a wall has no back
            w = np.cross(p[1] - p[0], p[2] - p[0]); w = w / (np.linalg.norm(w) + 1e-12)
            if w @ self._hide > .30 or w[1] < -.80: self.light.pop(len(self.f), None); return
        if light is not None:
            self.light[len(self.f)] = light
        elif m & NEAR and m & 14 and not self._keep:  # a flat face: slivers are only there from near by
            e = np.linalg.norm(p - np.roll(p, 1, 0), axis=1).sum() / 2; w = np.linalg.norm(sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1))) / max(e, 1e-9); m &= NEAR | (MID if w > .09 else 0) | (FAR if w > .42 else 0) | (VAST if w > 1.0 else 0)
        if Kit.coarse and self._d is None: m = m & 14 | (NEAR if m & MID else 0)
        if m == 0:
            self.light.pop(len(self.f), None); return
        super().face(p, uv, W1); self.tint[-1] = tint
        if COUNT is not None: count(m, len(p) - 2, self)
        self.kind.append(sheet); self.glow.append(self._g); self.grade.append(m)
        self.sway.append(np.zeros(len(pts)) if sway is None else np.asarray(sway, float))

    # ---- shapes ----
    def grids(self, P, smooth=True):
        """The rows and columns that each grade keeps of a surface: what would bend it by less than a few centimetres goes, and small things go altogether."""
        n, m = P.shape[:2]; whole = (range(n), range(m)); k = self.k
        if not smooth or not self._m & NEAR or not self._m & 14: return [(self._m, *whole)]
        out = [(NEAR, *whole)]; box = np.sort(np.ptp(P.reshape(-1, 3), axis=0))[1] * k; row = P[int(np.argmax(np.ptp(P, axis=1).sum(1)))]; col = P[:, int(np.argmax(np.ptp(P, axis=0).sum(1)))]
        for g, t in ((MID, .085 * self._fine), (FAR, .24), (VAST, 1.0)):
            if not self._m & g or box < t * (2.2 if g == MID else 2.0): continue
            a, b = thin(col * k, t), thin(row * k, t)
            if len(a) > 1 and len(b) > 1: out.append((g, a, b))
        return out

    def skin(self, P, strip, tint=W1, su=1.0, v=(0, 1), u=None, both=False, sway=None, picture=None, smooth=True, flip=False, off=0.0, tints=None, fold=False):
        """A bent surface through a grid of points P[row][column]; faces look towards (next column) x (next row). u runs along the columns in metres (u: own values in tiles), v from row to row inside the strip."""
        P = np.asarray(P, float); n, m = P.shape[:2]
        rows = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).max(1))]); w = np.linalg.norm(np.diff(P, axis=1), axis=2); cols = np.concatenate([[0], np.cumsum(w.max(0))])
        U = cols / meshkit.TILE_U * su + off if u is None else np.asarray(u, float); V = v[0] + (v[1] - v[0]) * rows / max(rows[-1], 1e-6); S = STRIP.get(strip, 0)
        if fold:  # a wide surface: the strip goes up and down over it again and again, two metres each time, or its picture is drawn out
            V, up = [0.0], 1
            for L in np.diff(rows):
                q = min(L / 2, 1.0)
                if not 0 <= V[-1] + up * q <= 1 and (V[-1] > .5) == (up > 0): up = -up
                V.append(min(max(V[-1] + up * q, 0.0), 1.0))
        N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)) if both and min(n, m) > 1 else np.zeros_like(P); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9; front = P
        grids, mask = self.grids(P, smooth), self._m
        if fold: grids = [(g, range(n), b) for g, a, b in grids]
        for side in ((0, 1) if both else (0,)):
            P = front - N * .016 * side * (-1 if flip else 1)  # a back of its own, a little behind, or the bake shades both black
            ch = self.chart() if smooth else None; wind = bool(side) != flip
            for self._m, i, j, i1, j1 in [(g, i, j, i1, j1) for g, A, B_ in grids for i, i1 in zip(A[:-1], A[1:]) for j, j1 in zip(B_[:-1], B_[1:])]:
                    q = [(i, j), (i, j1), (i1, j1), (i1, j)]; q = [a for k, a in enumerate(q) if k == 0 or np.linalg.norm(P[a] - P[q[k - 1]]) > 1e-5]
                    if len(q) > 2 and np.linalg.norm(P[q[0]] - P[q[-1]]) < 1e-5: q = q[:-1]
                    if len(q) < 3: continue
                    if wind: q = q[::-1]
                    if picture is None: uv = [(U[b], (S + .03 + .94 * V[a]) / 8) for a, b in q] if not self._plain else [(.37, (S + .5) / 8)] * len(q)
                    else: uv = [picture(1 - b / (m - 1), a / (n - 1)) for a, b in q]
                    self.face([P[a] for a in q], uv, tint if tints is None else tints[i][j], 0 if picture is None else 1, (ch, [(cols[b] * self.k, rows[a] * self.k) for a, b in q]) if smooth else None, None if sway is None else [sway[a] for a in q])
            self._m = mask

    def turn(self, profile, sides=16, strip="beam", tint=W1, c=(0, 0, 0), su=1.0, tiles=None, flute=None, arc=(0, 360), v=(0, 1), squash=1.0, both=False, tints=None):
        """Turned on the lathe: profile of (radius, height) from the bottom up. tiles: how many tiles of the strip go round."""
        a = np.radians(lin(arc[0], arc[1], sides + 1)); P = []
        for i, (r, y) in enumerate(profile):
            k = 1.0 if flute is None else np.array([flute(t, i / (len(profile) - 1)) for t in a]); P.append(np.stack([np.cos(a) * r * k, np.full(sides + 1, float(y)), -np.sin(a) * r * k * squash], 1) + c)
        big = max(p[0] for p in profile); u = lin(0, (2 * math.pi * big * abs(arc[1] - arc[0]) / 360 / meshkit.TILE_U * su) if tiles is None else tiles, sides + 1)
        if tiles is None and abs(arc[1] - arc[0]) == 360 and u[-1] > .4: u = u / u[-1] * max(1, round(u[-1] * 4)) / 4
        self.skin(P, strip, tint, v=v, u=u, both=both, tints=tints)

    def ball(self, c, r, strip="canvas", tint=W1, sides=10, rows=6, stretch=(1, 1, 1), R=None, su=1.0):
        a, e = np.radians(lin(0, 360, sides + 1)), np.radians(lin(-90, 90, rows + 1)); R = np.eye(3) if R is None else R; k = np.asarray(stretch, float) * r
        self.skin([[np.asarray(c, float) + R @ (np.array([math.cos(q) * math.cos(t), math.sin(t), -math.cos(t) * math.sin(q)]) * k) for q in a] for t in e], strip, tint, su=su)

    def pipe(self, pts, r, sides=6, strip="steel", tint=W1, cap=True, su=1.0, twist=0.0, flat=1.0):
        """A round bar through points, smooth. r may be a list."""
        p = np.asarray(pts, float); r = np.broadcast_to(np.asarray(r, float), (len(p),)); t = np.gradient(p, axis=0); ref = np.array([0, 1.0, 0]) if abs(t[0][1]) < .9 * np.linalg.norm(t[0]) else np.array([1.0, 0, 0]); rings = []
        along = np.abs(t / (np.linalg.norm(t, axis=1, keepdims=True) + 1e-9)).max(0)
        if along[int(np.argmax(ref))] > .9995: ref = np.eye(3)[int(np.argmin(along))]; TURNED.append((len(p), round(float(np.ptp(p, axis=0).max() * self.k), 1), __import__("sys")._getframe(1).f_code.co_name))  # a ring that somewhere runs along the axis it is turned by would tear there
        for i in range(len(p)):
            M = frame(t[i], ref); a = np.radians(lin(0, 360, sides + 1)) + twist * i; rings.append(p[i] + (M[:, 0:1] * np.cos(a) * r[i] + M[:, 1:2] * np.sin(a) * r[i] * flat).T)
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); G = np.stack(rings, 1); ch = self.chart(); S = STRIP[strip]; mask, big = self._m, float(r.max()) * self.k; jobs = [(mask, range(len(p)), range(sides + 1))]
        if mask & NEAR and mask & 14:
            jobs = [(NEAR, range(len(p)), range(sides + 1))] + [(g, thin(p * self.k, t), sorted({int(round(a)) for a in lin(0, sides, min(sides, c) + 1)})) for g, t, least, c in ((MID, .05, .03, 4), (FAR, .18, .085, 3), (VAST, .7, .30, 3)) if mask & g and big > least]
        for self._m, i, i1, k, k1 in [(g, i, i1, k, k1) for g, A, B_ in jobs for i, i1 in zip(A[:-1], A[1:]) for k, k1 in zip(B_[:-1], B_[1:])]:
                q = [(k, i), (k1, i), (k1, i1), (k, i1)]; self.face([G[a, b] for a, b in q], [(L[b] / 4 * su, (S + .1 + .8 * a / sides) / 8) for a, b in q], tint, 0, (ch, [(L[b] * self.k, a * 2 * math.pi * r[b] / sides * self.k) for a, b in q]))
        self._m = mask & (3 if big < .15 else 7 if big < .5 else 15)
        if cap:
            for e, w in ((0, -1), (-1, 1)): self.poly(rings[e][:-1][::w], strip, tint)
        self._m = mask

    def box(self, c, size, strip, tint=W1, R=None, bevel=.03, seed=0, ends=None):
        """A block with worked edges near by, a plain one further off."""
        b = float(np.sort(np.asarray(size, float))[1]) * self.k; mask = self._m
        if mask & NEAR and mask & 14:
            self._m = NEAR; super().box(c, size, strip, tint, R, bevel, seed, ends); self._m = mask & ((MID if b > .07 else 0) | (FAR if b > .22 else 0) | (VAST if b > .8 else 0))
            if self._m: super().box(c, size, strip, tint, R, 0, seed, ends)
        else: super().box(c, size, strip, tint, R, bevel, seed, ends)
        self._m = mask

    def slab(self, outline, depth, strip, tint=W1, side=None, bevel=.05, picture=None, edge_strip=None, back=True, z=0.0, face_v=None):
        """A thick board cut to an outline (x, y; counter-clockwise seen from the front, which looks to -z), with a worked edge."""
        o = np.asarray(outline, float); c = o.mean(0); n = len(o); lo, hi = o.min(0), o.max(0); d = np.roll(o, -1, 0) - np.roll(o, 1, 0); nrm = np.stack([d[:, 1], -d[:, 0]], 1); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-9; inn = o - nrm * bevel; side = tint if side is None else side; es = edge_strip or strip
        F, E, K = [np.column_stack([q, np.full(n, zz)]) for q, zz in ((inn, z), (o, z + bevel), (o, z + depth))]
        if picture: self.face(F[::-1], [picture((x - lo[0]) / (hi[0] - lo[0]), (y - lo[1]) / (hi[1] - lo[1])) for x, y, _ in F[::-1]], tint, 1)
        else: self.poly(F[::-1], strip, tint, (1, 0, 0))
        for i in range(n):
            j = (i + 1) % n; self.poly([E[j], E[i], F[i], F[j]], es, side, E[j] - E[i], scale=.5); self.poly([K[j], K[i], E[i], E[j]], es, side, E[j] - E[i])
        if back: self.poly(K, "planks", (.7, .66, .62), (1, 0, 0))

    def pillow(self, P, thick=.22, over=.10, tint=W1, seed=0, edge=.3):
        """Settled snow on a bent surface given as a grid of points (the ground it lies on): full in the middle, round and hanging over at the rim."""
        P = np.asarray(P, float); n, m = P.shape[:2]; N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9
        if N[..., 1].mean() < 0: N = -N
        r = np.random.default_rng(abs(int(seed))); wob = r.uniform(.72, 1.18, (n, m)); T = P + np.array([0, 1.0, 0]) * (thick * wob)[..., None]
        ring = [(0, j) for j in range(m)] + [(i, m - 1) for i in range(1, n)] + [(n - 1, j) for j in range(m - 2, -1, -1)] + [(i, 0) for i in range(n - 2, 0, -1)]; mid = P.mean((0, 1)); top, foot = [], []
        for a in ring:
            out = P[a] - mid; out[1] = 0; out /= np.linalg.norm(out) + 1e-9; T[a] = P[a] + out * over * .55 + [0, thick * .72 * wob[a], 0]; top.append(T[a]); foot.append((P[a] + out * over + [0, thick * .25, 0], P[a] + out * over * .7 - [0, thick * (.25 + .5 * wob[a]) + .02, 0], P[a] - out * .03 - [0, thick * .15, 0]))
        flip = np.cross(P[0, -1] - P[0, 0], P[-1, 0] - P[0, 0])[1] < 0; self.skin(T, "snow", tint, flip=flip)
        k = len(ring); rim = [[(top[i % k], *foot[i % k])[e] for i in range(k + 1)] for e in range(4)]; self.skin(rim, "snow", tint, flip=not flip)

    def picture_cell(self, n):  # board n of Signs.png as a function of 0..1, 0..1 (from the left as read, from below)
        if n < 100: x, y, w, h = n // 8, 1 - (n % 8 + 1) / 8, .5, .125; x = x * .5
        else: n -= 100; x, y, w, h = .5 + (n % 2) * .25, .25 - (n // 2) * .25, .25, .25
        return lambda a, b: (x + .002 + a * (w - .004), y + .002 + b * (h - .004))

    def flat_sign(self, n, w, h, c=(0, 0, 0), bend=0.0, R=None, cols=1):  # looks to -z
        q = self.picture_cell(n); a = lin(-1, 1, cols + 1); c = np.asarray(c, float); P = [[c + [x * w / 2, y * h / 2, bend * x * x] for x in a[::-1]] for y in (-1, 1)]; self.skin(P, "canvas", W1, picture=q)

    # ---- light ----
    def lamp(self, p, colour=WARM, size=.055, pattern=1, phase=0.0, grade=None):
        self.lamps.append((*self.world(p), *colour, size * self.k, pattern, phase, self._m if grade is None else grade & self._m))

    def row(self, pts, gap=.42, colour=WARM, size=.055, pattern=1, start=0, colours=None, step=1 / 3, far=3, closed=False):
        """Lamps in a row along a line; every third one burns in the grades further off as well."""
        p = np.asarray(pts, float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); n = max(2, int(round(L[-1] / gap)) + (0 if closed else 1))
        for k in range(n):
            s = L[-1] * k / (n if closed else max(n - 1, 1)); q = [np.interp(s, L, p[:, a]) for a in range(3)]; g = NEAR | (MID if k % 2 == 0 else 0) | (FAR if k % (2 * far) == 0 else 0); self.lamp(q, colours[k % len(colours)] if colours else colour, size, pattern, (start + k * step) % 1, g)

    def pool(self, p, colour=WARM, strength=1.0, reach=12.0):
        self.pools.append((*self.world(p), *colour, strength, reach))


def arc_pts(cx, cy, r, a0, a1, n, ry=None): return [(cx + r * math.cos(math.radians(a)), cy + (ry or r) * math.sin(math.radians(a))) for a in lin(a0, a1, n)]
def sag(a, b, drop, n=8): a, b = np.asarray(a, float), np.asarray(b, float); t = lin(0, 1, n + 1)[:, None]; return a + (b - a) * t - np.array([0, 4 * drop, 0]) * t * (1 - t)
BARLEY = lambda n=2, d=.16: (lambda a, t: 1 + d * math.sin(n * a + t * 26))

# ---- small things ------------------------------------------------------------
def finial(g, y, s=1.0, tint=W1):  # a gilded spike with balls
    g.turn([(0, 0), (.16, .02), (.20, .12), (.10, .22), (.07, .34), (.17, .46), (.20, .58), (.13, .70), (.05, .78), (.04, 1.05), (.075, 1.14), (.05, 1.24), (0, 1.6)] if s < 0 else [(r * s, y + h * s) for r, h in [(.20, 0), (.24, .10), (.10, .22), (.07, .34), (.20, .52), (.13, .70), (.04, .82), (.08, 1.12), (.04, 1.26), (0, 1.62)]], 7, "gold", tint)

def onion(g, y, r, h, strip, gores=8, snow=True, tint=W1, lamps=WARM, sides=13):
    """An onion dome in gores, ribs of lamps, snow lying on its shoulders."""
    pr = [(.80, 0), (.97, .10), (1.04, .22), (1.0, .35), (.84, .48), (.60, .60), (.36, .71), (.18, .82), (.08, .92), (.05, 1.0)]; P = [(a * r, y + b * h) for a, b in pr]; g.turn(P, sides, strip, tint, tiles=gores / 8, flute=lambda a, t: 1 + .035 * abs(math.cos(a * gores / 2)))
    if snow: wave = lambda a: .055 * h * (math.sin(a * 3 + 1) + .6 * math.sin(a * 5)); prof = [(y0, float(np.interp(y0, [q[1] for q in pr], [q[0] for q in pr]))) for y0 in (.44, .47, .54, .62, .70, .77)]; A = np.radians(lin(0, 360, sides + 1)); g.skin([[((k * r + d) * math.cos(a), y + yy * h + wave(a) * (1 - i / 5), -(k * r + d) * math.sin(a)) for a in A] for i, ((yy, k), d) in enumerate(zip(prof, (.02, .13, .16, .15, .11, .0)))], "snow")
    if lamps:
        for k in range(gores):
            if k % 2 == 0: a = 2 * math.pi * k / gores; g.row([(1.10 * q * math.cos(a), yy, -1.10 * q * math.sin(a)) for q, yy in P[1:-1]], .55, lamps, .05, 1)
    finial(g, y + h * .98, r * .55)

def skirt(g, r, y, drop, n, strip="roof", tint=W1, sides=None, squash=1.0, arc=(0, 360)):
    """A hanging valance cut in tongues round a circle."""
    a = np.radians(lin(arc[0], arc[1], n * 4 + 1)); s = [abs(math.sin(k * math.pi / 4)) ** .7 for k in range(n * 4 + 1)]; top = [(r * math.cos(q), y, -r * squash * math.sin(q)) for q in a]; low = [(r * 1.03 * math.cos(q), y - drop * (.45 + .55 * t), -r * 1.03 * squash * math.sin(q)) for q, t in zip(a, s)]
    for q, b in ((NEAR, True), (MID, False)):
        with g.only(q): g.skin([low, top], strip, tint, u=lin(0, n / 8, len(a)), both=b, v=(.1, .9))

def valance(g, a, b, drop, n, strip="roof", tint=W1, back=(0, 0, .01)):  # the same along a straight edge from a to b
    t = lin(0, 1, n * 4 + 1)[:, None]; a, b = np.asarray(a, float), np.asarray(b, float); top = a + (b - a) * t; s = np.abs(np.sin(np.arange(n * 4 + 1) * math.pi / 4)) ** .7; P = [top - np.array([0, 1.0, 0]) * (drop * (.45 + .55 * s))[:, None], top]
    for q, e in ((NEAR, True), (MID, False)):
        with g.only(q): g.skin(P, strip, tint, u=lin(0, n / 8, len(t)), both=e, v=(.1, .9))

def lamp_post(g, h=4.6, tint=TEALP, arms=1, colour=WARM, pool=True):
    g.turn([(.26, -.4), (.27, .10), (.22, .16), (.15, .30), (.17, .44), (.11, .56), (.075, .9), (.06, h - .5), (.09, h - .42), (.05, h - .34), (.04, h)], 8, "steel", tint); g.turn([(.38, -.1), (.34, .10), (.24, .22), (.0, .27)], 9, "snow")
    for k in range(arms):
        s = 1 if k == 0 else -1; c = [(s * x, h - .55 + y, 0) for x, y in [(0, 0), (.22, .16), (.42, .42), (.66, .56), (.86, .48), (.92, .30), (.84, .20)]]; g.pipe(c, [.045, .045, .04, .038, .034, .03, .02], 5, "steel", tint); x = s * .66
        g.pipe([(x, h - .02, 0), (x, h - .16, 0)], .03, 4, "steel", tint); g.turn([(0, h + .02), (.12, h - .02), (.30, h - .20), (.31, h - .24)][::-1], 9, "steel", tint, (x, -.1, 0)); g.turn([(.30, h - .30), (.29, h - .24), (.16, h - .06), (0, h - .01)], 9, "snow", W1, (x, .0, 0))
        with g.lit(1.0): g.ball((x, h - .46, 0), .19, "canvas", colour, 8, 5)
        g.lamp((x, h - .46, 0), colour, .20, 0, .37 * k, 7)
        if pool: g.pool((x, h - .75, 0), colour, 1.0, 13)

def garland(g, a, b, drop, gap=1.15, colours=(REDP, YELP, TEALP, CREAM, BLUEP), lamps=True, size=.34):
    """A rope with pennants that flutter and lamps between them."""
    L = np.linalg.norm(np.asarray(b, float) - a); p = sag(a, b, drop, max(6, int(L / 2.2)))
    with g.only(NEAR | MID): g.pipe(p, .018, 3, "steel", (.10, .08, .08), False)
    n = max(3, int(L / gap)); w = np.array(sag(a, b, drop, n * 2)); r = np.random.default_rng(int(L * 100))
    with g.only(NEAR | MID):
        for k in range(1, 2 * n, 2):
            d = (w[k + 1] - w[k - 1]); d = d / np.linalg.norm(d) * size * .5; q = [w[k] - d, w[k] + d, w[k] - [0, size * 1.5, 0]]; t = colours[(k // 2) % len(colours)]
            for f in (q, q[::-1]): g.poly2(f, "canvas", t, [1.0 if v[1] < w[k][1] - size else 0.0 for v in f])
    if lamps:
        for k in range(0, 2 * n + 1, 2): g.lamp(w[k] - [0, .07, 0], WARM, .055, 1, (k / 2 / 3) % 1, NEAR | (MID if k % 4 == 0 else 0) | (FAR if k % 8 == 0 else 0))
def chain(g, a, b, drop, colours=(AMBER, WARM, ROSE, WARM, AQUA, WARM), gap=.95, size=.095):
    """Big coloured lamps on a cable, no pennants."""
    L = np.linalg.norm(np.asarray(b, float) - a); n = max(4, int(L / gap)); w = np.array(sag(a, b, drop, n))
    with g.only(NEAR | MID): g.pipe(w[::max(1, n // 12)], .035, 3, "steel", (.10, .08, .08), False)
    for k in range(1, n): g.lamp(w[k] - [0, .10, 0], colours[k % len(colours)], size, 1, (k / 3) % 1, NEAR | (MID if k % 2 == 0 else 0) | (FAR if k % 7 == 0 else 0))


def poly2(self, pts, strip, tint, sway): n0 = len(self.f); self.poly(pts, strip, tint); (len(self.f) > n0) and self.sway.__setitem__(n0, np.asarray(sway, float))
Kit.poly2 = poly2

def fence(g, a, b, gy=None, tint=REDP, h=1.0):  # a queue rail with turned posts, snow on the bar
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); n = max(1, int(round(L / 1.7))); P = [a + (b - a) * k / n for k in range(n + 1)]
    if gy: P = [np.array([p[0], gy(p[0], p[2]), p[2]]) for p in P]
    for p in P: g.turn([(.07, -.3), (.07, .2), (.10, .28), (.06, .36), (.05, .75), (.09, .84), (.05, .92), (.09, h + .08), (.06, h + .18), (0, h + .22)], 6, "beam", tint, p)
    for y in (.45, h - .04): g.pipe([p + [0, y, 0] for p in P], .035, 5, "gold" if y > .5 else "steel", W1, False)
    with g.only(NEAR | MID): g.pipe([p + [0, h + .02, 0] for p in P], .06, 5, "snow", W1, False, flat=.8)

def teddy(g, s=1.0, tint=(.50, .27, .12), belly=(.86, .66, .42), ribbon=REDP, look=0.0, sides=8):
    """A sitting prize bear."""
    ro, li, lr = (8, 10, 6) if sides > 9 else (5, li, lr)
    with g.at(scale=s):
        g.ball((0, .30, 0), .27, "canvas", tint, sides, ro, (1, 1.1, .92)); g.ball((0, .29, -.10), .19, "canvas", belly, li, lr, (1, 1.1, .9))
        with g.at((0, .72, -.02), look):
            g.ball((0, 0, 0), .22, "canvas", tint, sides, ro, (1.05, .96, .95)); g.ball((0, -.05, -.17), .10, "canvas", belly, li, lr, (1.1, .85, 1)); g.ball((0, -.005, -.265), .032, "steel", (.04, .03, .04), li, lr)
            for e in (-1, 1): g.ball((e * .17, .17, .01), .085, "canvas", tint, li, lr, (1, 1, .6)); g.ball((e * .085, .045, -.195), .026, "steel", (.03, .02, .03), li, lr)
        for e in (-1, 1): g.ball((e * .27, .40, -.08), .085, "canvas", tint, li, lr, (1, 2.0, 1), rz(e * 34)); g.ball((e * .19, .10, -.24), .10, "canvas", tint, li, lr, (1, 1, 2.0), rot_y(-e * 14)); g.ball((e * .235, .10, -.44), .072, "canvas", belly, 5, 3, (1, 1.1, .4))
        for e in (-1, 1): g.poly([(0, .53, -.20), (e * .15, .60, -.21), (e * .15, .46, -.21)][::e], "canvas", ribbon)

def bear(g, s=.66, tint=(.50, .27, .12), belly=(.86, .66, .42), ribbon=REDP, look=0.0, arms=False):
    """The same bear for shelves and benches, made of a tenth of the faces."""
    with g.at(scale=s):
        g.ball((0, .29, 0), .28, "canvas", tint, 7, 4, (1, 1.1, .92)); g.poly([(-.13, .16, -.262), (0, .08, -.24), (.13, .16, -.262), (.13, .38, -.262), (0, .48, -.22), (-.13, .38, -.262)][::-1], "canvas", belly)
        with g.at((0, .72, -.02), look):
            g.ball((0, 0, 0), .23, "canvas", tint, 7, 4, (1.05, .96, .95)); g.ball((0, -.06, -.17), .11, "canvas", belly, 5, 3, (1.1, .85, 1)); g.poly([(-.035, -.01, -.285), (.035, -.01, -.285), (0, -.055, -.29)], "steel", (.04, .03, .04))
            for e in (-1, 1): g.ball((e * .18, .18, .01), .10, "canvas", tint, 4, 3, (1, 1, .5)); g.poly([(e * .085 - .03, .06, -.222), (e * .085 + .03, .06, -.222), (e * .085, .115, -.215)][::-1], "steel", (.03, .02, .03))
        for e in (-1, 1):
            g.ball((e * .19, .10, -.27), .11, "canvas", tint, 5, 3, (1, 1, 1.7), rot_y(-e * 14)); g.poly([(0, .53, -.24), (e * .15, .60, -.25), (e * .15, .46, -.25)][::e], "canvas", ribbon)
            if arms: g.ball((e * .28, .40, -.08), .095, "canvas", tint, 4, 3, (1, 2.0, 1), rz(e * 34))

def duck(g, tint=(1.0, .62, .05)):
    g.ball((0, .10, 0), .13, "canvas", tint, 6, 3, (.8, .7, 1.2)); g.ball((0, .26, -.09), .08, "canvas", tint, 5, 3); g.turn([(.03, 0), (0, .07)], 3, "canvas", (.95, .25, .03), (0, .25, -.15))

def bench(g, w=1.8, tint=GREENP):
    for y, z in ((.45, -.18), (.45, .0), (.45, .18), (.72, .27), (.90, .31)): g.box((0, y, z), (w, .05, .13), "beam", tint, rx(-70) if z > .2 else None)
    for e in (-1, 1): g.pipe([(e * w * .42, -.1, -.22), (e * w * .42, .42, -.2), (e * w * .42, .44, .22), (e * w * .42, 1.0, .34)], .03, 5, "steel", DARKP); g.pipe([(e * w * .42, -.1, .3), (e * w * .42, .42, .2)], .03, 5, "steel", DARKP)
    g.soft_slab((0, .48, .02), (w * .94, .14, .42), None, (4, 2), .08, seed=3)

def drift(g, L, W, h, seed=0, c=(0, 0, 0), yaw=0.0):
    """Snow blown up against something."""
    r = np.random.default_rng(abs(int(seed))); f = r.uniform(.7, 1.2, 9)
    with g.at(c, yaw): g.skin([[(x * L / 2 * (1 - .15 * (1 - t)), h * (math.sin(t * math.pi) ** .8 if t < .5 else (1 - (2 * t - 1) ** 2) ** .5) * f[int((x + 1) * 4)] * math.sqrt(max(0, 1 - x * x)) - .12, (t - .5) * W) for x in lin(1, -1, 9)] for t in lin(0, 1, 6)], "snow")

def roundel(g, cell, r, c=(0, 0, 0), snow=True):
    """A round painted picture in a gilded frame, snow on its upper rim."""
    with g.at(c):
        g.slab(arc_pts(0, 0, r, 0, 360, 21 if r < 1.6 else 41)[:-1], .16, "gold", W1, W1, .07 * r, z=0, picture=g.picture_cell(100 + cell), back=False)
        if snow:
            with g.only(NEAR | MID): g.pipe([(x, y, .06) for x, y in arc_pts(0, .03, r * 1.02, 25, 155, 8)], [.03, .08, .11, .12, .12, .11, .08, .03], 5, "snow", W1, flat=1.0)

def form(g, F, grades=(NEAR, MID, FAR), glow=.55):
    """A sculpted form from output/fair/<name>_low.npz with its own picture: each grade stands alone. Goes into a kit of its own, whose material holds that picture."""
    for k, grade in enumerate(grades):
        v, f, gl, u, p, isl, nn = [F[a + str(k)] for a in "vfgupin"]; ch = {}
        with g.only(grade):
            if not g._m: continue
            for i, t in enumerate(f):
                s = isl[i]; ch[s] = ch.get(s) or g.chart(); g._g = float(gl[t].mean()) * glow; n0 = len(g.f); g.face(v[t], p[i], W1, 1, (ch[s], [tuple(q) for q in u[i] * g.k], ("form", id(F), k))); g.norm[n0] = nn[t] @ g.R.T
        g._g = 0.0
