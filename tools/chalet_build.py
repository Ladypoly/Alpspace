"""Mountain buildings for the slopes: one family, five kinds, each fitted to the snow it stands on.

    building(g, sol, kind, origin, yaw, L, W, up, pitch, fall, ground, seed)

g, sol      meshkit.Geo for what is seen and for the simple solid shape. The solid shape is point for point that of the old chalet().
kind        "chalet"    logs on a stone foot, carved balcony, shutters, chimney
            "farmhouse" stone ground floor, upright boards jutting out over it, a gallery under the eaves, a cross gable
            "stadel"    hay barn of dark logs, standing on stone discs over a stone foot
            "hut"       mountain rescue hut in shingles, striped shutters, a porch, sled, bell and mast
            "barn"      long timber-framed barn whose floors step down with the hill; the one to ride over (fall != 0)
origin      world place of the middle: x, height of eave level 0, z (what chalet() called O)
yaw         degrees; the ridge runs along local z
L, W        length along the ridge and width, roof included; up: height of the wall plate; pitch, fall: as before
ground      ground(x, z) -> height of the snow. Everything is measured against it, so nothing that opens or hangs out is ever buried.

Needs the siding row and window cells of tools/chalet_trim.py in the trim sheet.
Local axes: a across the ridge, b up, c along the ridge. A wall is walked by s (metres along it), y and o (metres out of it).
"""
import math

import numpy as np

from meshkit import STRIP, TILE_U, rot_y

KINDS = ("chalet", "farmhouse", "stadel", "hut", "barn")
_row = lambda a, b: ((256 - b) / 2048, (256 - a) / 2048)
BAND = dict(dark=_row(1, 63), light=_row(65, 127), boards=_row(129, 255), **{k: ((i + .02) / 8, (i + .98) / 8) for k, i in STRIP.items() if k != "siding"})
BAND["calm"] = tuple((STRIP["snow"] + t) / 8 for t in (.44, .64))  # the quietest part of the snow, for the big soft forms
DRIFT = 13.0  # metres along for one repeat of it
CELL = dict(lit=(0, 0, 256, 256), dim=(256, 0, 384, 256), shutter=(384, 0, 448, 128), end=(448, 0, 512, 64), iron=(448, 64, 512, 128), pile=(384, 128, 512, 256))
BOARD = 1.15  # metres across the six boards of the picture
SNOW, WHITE = (1, 1, 1), (1, 1, 1)
mul = lambda t, k: tuple(min(1.0, q * k) for q in t)
mix = lambda a, b, t: a + (b - a) * t
ease = lambda t: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, t)))


def between(poly, a, b):
    """The part of a flat outline (s, y) that lies between two heights."""
    for lim, keep in ((a, 1), (b, -1)):
        out = []
        for (s0, y0), (s1, y1) in zip(poly, poly[1:] + poly[:1]):
            in0, in1 = (y0 - lim) * keep >= -1e-6, (y1 - lim) * keep >= -1e-6
            if in0:
                out.append((s0, y0))
            if in0 != in1:
                t = (lim - y0) / (y1 - y0)
                out.append((s0 + (s1 - s0) * t, lim))
        poly = out
        if len(poly) < 3:
            return []
    return poly


class Wave:
    """Slow, smooth ups and downs, -1 to 1; the same for the same seed."""

    def __init__(self, seed):
        self.p = np.random.default_rng(abs(int(seed))).uniform(0, 2 * math.pi, 6)

    def __call__(self, x, z=0.0):
        p = self.p
        return (math.sin(x * .9 + p[0] + 1.3 * math.sin(z * .45 + p[1])) + .6 * math.sin(x * 2.1 - z * .8 + p[2]) + .5 * math.sin(z * 1.4 + x * .3 + p[3]) + .3 * math.sin(x * 4.3 + z * 2.2 + p[4])) / 2.4


class Shape:
    """Where a part stands: turns local points into the world and hands faces to the Geo."""

    def __init__(self, g, O, R, ground, fall=0.0):
        self.g, self.O, self.R, self.ground, self.fall = g, np.asarray(O, float), R, ground, fall
        self.caps = {}

    def gr(self, a, c):
        x, _, z = self.O + self.R @ np.array([a, 0, c], float)
        return self.ground(x, z) - self.O[1]

    def turned(self, a, b, c, deg):
        """The same building site seen from another corner: for porches and cross gables."""
        q = Shape(self.g, self.O + self.R @ np.array([a, b, c], float), self.R @ rot_y(deg), self.ground)
        q.caps = self.caps
        return q

    def face(self, pts, uv, tint, out, sheet=None):
        """pts local; out: a direction the face looks along; sheet: (chart, the corners there in metres)."""
        p = [np.asarray(q, float) for q in pts]
        keep = [i for i in range(len(p)) if np.abs(p[i] - p[i - 1]).max() > 1e-4]
        if len(keep) < 3:
            return
        p, uv = [p[i] for i in keep], [uv[i] for i in keep]
        light = sheet and [sheet[1][i] for i in keep]
        n = sum((np.cross(p[i] - p[0], p[(i + 1) % len(p)] - p[0]) for i in range(1, len(p))), np.zeros(3))
        if np.linalg.norm(n) < 1e-6:
            return
        if n @ np.asarray(out, float) < 0:
            p, uv, light = p[::-1], uv[::-1], light and light[::-1]
        if sheet:
            self.g.light[len(self.g.f)] = (sheet[0], light)
        self.g.face([self.O + self.R @ q for q in p], uv, tint)

    # ---- mapping -----------------------------------------------------------
    def strip(self, pts, band, tint, out, u=(0, 1), t=(0, 1), sheet=None):
        """A quad low-start, low-end, high-end, high-start; u in metres along, t from the lower to the upper edge of the band."""
        lo, hi = BAND[band]
        q = [lo + (hi - lo) * k for k in t]
        self.face(pts, [(u[0] / TILE_U, q[0]), (u[1] / TILE_U, q[0]), (u[1] / TILE_U, q[1]), (u[0] / TILE_U, q[1])], tint, out, sheet)

    def picture(self, pts, cell, tint, out, su=(0, 1), sv=(0, 1)):
        x0, y0, x1, y1 = CELL[cell]
        x0, y0, x1, y1 = x0 + 1.5, y0 + 1.5, x1 - 1.5, y1 - 1.5
        uv = [((x0 + (x1 - x0) * s) / 1024, 1 - (y1 - (y1 - y0) * t) / 2048) for s, t in ((su[0], sv[0]), (su[1], sv[0]), (su[1], sv[1]), (su[0], sv[1]))]
        self.face(pts, uv, tint, out)

    # ---- timbers -----------------------------------------------------------
    def bar(self, p, q, w, h, band="dark", tint=WHITE, up=(0, 1, 0), faces="tblr", ends="", seed=0, t=(0, 1)):
        """A squared timber from p to q. faces: top, bottom, left, right; ends: s and e where sawn wood shows."""
        p, q = np.asarray(p, float), np.asarray(q, float)
        f = q - p
        n = np.linalg.norm(f)
        f = f / n
        r = np.cross(up, f)
        r /= np.linalg.norm(r)
        v = np.cross(f, r)
        u0 = seed * .37 % 1 * TILE_U
        C = lambda e, x, y: e + r * x * w / 2 + v * y * h / 2
        for k, (x0, y0, x1, y1), d in (("t", (1, 1, -1, 1), v), ("b", (-1, -1, 1, -1), -v), ("r", (1, -1, 1, 1), r), ("l", (-1, 1, -1, -1), -r)):
            if k in faces:
                self.strip([C(p, x0, y0), C(q, x0, y0), C(q, x1, y1), C(p, x1, y1)], band, tint, d, (u0, u0 + n), t)
        for k, e, d in (("s", p, -f), ("e", q, f)):
            if k in ends:
                self.picture([C(e, -1, -1), C(e, 1, -1), C(e, 1, 1), C(e, -1, 1)], "end", mul(tint, 1.25), d, (.14, .86), (.14, .86))

    def pole(self, p, q, r0, r1=None, n=6, band="dark", tint=WHITE, ends="", seed=0):
        """A round timber."""
        p, q = np.asarray(p, float), np.asarray(q, float)
        r1 = r0 if r1 is None else r1
        f = q - p
        ln = np.linalg.norm(f)
        f = f / ln
        x = np.cross((0, 1, 0) if abs(f[1]) < .9 else (1, 0, 0), f)
        x /= np.linalg.norm(x)
        y = np.cross(f, x)
        d = [x * math.cos(k * 2 * math.pi / n) + y * math.sin(k * 2 * math.pi / n) for k in range(n)]
        u0 = seed * .37 % 1 * TILE_U
        for k in range(n):
            a, b = d[k], d[(k + 1) % n]
            wrap = lambda i: abs((i / n * 2) % 2 - 1) * .9 + .05
            lo, hi = BAND[band]
            uv = [(u0 / TILE_U, mix(lo, hi, wrap(k))), ((u0 + ln) / TILE_U, mix(lo, hi, wrap(k))), ((u0 + ln) / TILE_U, mix(lo, hi, wrap(k + 1))), (u0 / TILE_U, mix(lo, hi, wrap(k + 1)))]
            self.face([p + a * r0, q + a * r1, q + b * r1, p + b * r0], uv, tint, a + b)
        for k, e, r, s in (("s", p, r0, -f), ("e", q, r1, f)):
            if k in ends:
                x0, y0, x1, y1 = CELL["end"]
                self.face([e + v * r for v in d], [((mix(x0, x1, .5 + .46 * math.cos(i * 2 * math.pi / n))) / 1024, 1 - mix(y0, y1, .5 + .46 * math.sin(i * 2 * math.pi / n)) / 2048) for i in range(n)], mul(tint, 1.25), s)

    def cap_place(self, long, wide):
        """Room for one snow cap on the sheet that all caps of a building share, so that small things stay round without a sheet each."""
        c = self.caps
        if "sheet" not in c:
            c.update(sheet=self.g.chart(), x=0.0, y=0.0, row=0.0)
        if c["x"] + long > 14 and c["x"] > 0:
            c.update(x=0.0, y=c["y"] + c["row"] + .3, row=0.0)
        at = (c["x"], c["y"])
        c.update(x=c["x"] + long + .3, row=max(c["row"], wide))
        return c["sheet"], at

    def heap(self, line, prof, out, seed=0, tint=SNOW, end=.10):
        """A cushion of snow on something long: line of points, prof (metres towards out, up) round the cross-section. Its ends are rounded off too."""
        P = [np.asarray(p, float) for p in line]
        out = np.asarray(out, float)
        w = Wave(seed)
        d0, d1 = P[1] - P[0], P[-1] - P[-2]
        st = [(P[0], .42), (P[0] + d0 * min(.4, end / np.linalg.norm(d0)), 1.0)] + [(p, 1.0) for p in P[1:-1]] + [(P[-1] - d1 * min(.4, end / np.linalg.norm(d1)), 1.0), (P[-1], .42)]
        oc = sum(o for o, _ in prof) / len(prof)
        rings = []
        for i, (p, k) in enumerate(st):
            f = 1 + .16 * w(i * 1.7)
            rings.append([p + out * (oc + (o - oc) * (k * .45 + .55)) + np.array([0, h * k * f if h > .02 else h, 0]) for o, h in prof])
        run = np.concatenate([[0], np.cumsum([np.linalg.norm(b[0] - a[0]) for a, b in zip(st[:-1], st[1:])])])
        across = np.concatenate([[0], np.cumsum([math.dist(a, b) for a, b in zip(prof[:-1], prof[1:])])])
        sheet, (sx, sy) = self.cap_place(run[-1], across[-1])
        v0, v1 = BAND["calm"]
        core = [p + out * oc for p, _ in st]
        for i in range(len(st) - 1):
            for k in range(len(prof) - 1):
                q = [rings[i][k], rings[i + 1][k], rings[i + 1][k + 1], rings[i][k + 1]]
                t = [(run[i], across[k]), (run[i + 1], across[k]), (run[i + 1], across[k + 1]), (run[i], across[k + 1])]
                self.face(q, [((x + seed) / 5, mix(v0, v1, .2 + min(.7, y))) for x, y in t], tint, sum(q) / 4 - (core[i] + core[i + 1]) / 2, (sheet, [(sx + x, sy + y) for x, y in t]))
        for r, d in ((rings[0], -d0), (rings[-1], d1)):
            self.face(r, [(.02 * i, v0 + .02) for i in range(len(r))], tint, d)

    def icicles(self, spots, tint, r):
        """spots: points on the eaves' edge, already inside the snow."""
        for p in spots:
            ln = r.uniform(.22, .62) * (1.7 if r.random() < .28 else 1)
            w = .03 + ln * .035
            an = r.uniform(0, 6)
            k = [np.asarray(p, float) + np.array([math.cos(an + q * 2.094) * w, 0, math.sin(an + q * 2.094) * w]) for q in range(3)]
            tip = np.asarray(p, float) - [r.uniform(-.02, .02), ln, r.uniform(-.02, .02)]
            for q in range(3):
                a, b = k[q], k[(q + 1) % 3]
                s = BAND["snow"][0]
                self.face([a, b, tip], [(.0, s + .06), (.03, s + .06), (.015, s + .02)], tint, (a + b) / 2 - p)


class Wall:
    """One side of the house. s runs along it, o points out of it."""

    def __init__(self, sh, A, t, n, width, top, name):
        self.sh, self.A, self.t, self.n, self.width, self.top, self.name = sh, np.array(A, float), np.array(t, float), np.array(n, float), width, top, name
        self.out = np.array([n[0], 0, n[1]], float)
        self.along = np.array([t[0], 0, t[1]], float)
        self.S = np.linspace(0, width, max(8, int(width / .4)) + 1)
        self.G = np.array([[sh.gr(*(self.A + self.t * s + self.n * o)) for s in self.S] for o in (0, .6, 1.3)])
        self.holes, self.block, self.gable, self.jut = [], [], False, 99.0

    def p(self, s, y, o=0.0, mitre=False):
        if mitre:
            s = s - o if s < 1e-3 else s + o if s > self.width - 1e-3 else s
        a, c = self.A + self.t * s + self.n * o
        return np.array([a, y, c])

    def low(self, s):
        return float(np.interp(s, self.S, self.G[0]))

    def snow(self, s0, s1, rows=2, pick=max):
        """The highest (or lowest) snow in front of a stretch of wall."""
        k = (self.S >= s0 - .45) & (self.S <= s1 + .45)
        return float(pick(self.G[:rows, k].ravel())) if k.any() else self.low(s0)

    def free(self, s0, s1, y0, y1, gap=.5):
        return s0 > .55 and s1 < self.width - .55 and min(self.top(s0 - .2), self.top(s1 + .2)) > y1 + .22 and all(s1 + gap < h[0] or s0 - gap > h[1] or y1 + .3 < h[2] or y0 - .3 > h[3] for h in self.holes + self.block)

    def cells(self, lo, hi, cuts, holes):
        """The wall between lo(s) and hi(s) in upright pieces with the openings left out: s0, s1, (low, low), (high, high)."""
        c = sorted({round(q, 4) for q in [0, self.width, *cuts, *[h[k] for h in holes for k in (0, 1)]] if 0 <= q <= self.width})
        for s0, s1 in zip(c[:-1], c[1:]):
            if s1 - s0 < .004:
                continue
            m = (s0 + s1) / 2
            l, h = (lo(s0), lo(s1)), (hi(s0), hi(s1))
            for q in sorted((q for q in holes if q[0] < m < q[1]), key=lambda q: q[2]):
                if q[2] > min(l) and q[3] < max(h) + .01:
                    if q[2] - max(l) > .01:
                        yield s0, s1, l, (min(q[2], h[0]), min(q[2], h[1]))
                    l = (q[3], q[3])
            if max(h[0] - l[0], h[1] - l[1]) > .02:
                yield s0, s1, l, (max(h[0], l[0]), max(h[1], l[1]))


# ---- skins -----------------------------------------------------------------
def log_wall(w, base, h, shift, tint, r, ends=(True, True), out=0.0):
    """Hewn logs, each with its own bulge; they cross at the corners and stop at the openings, under the roof and in the snow."""
    sh, sheet = w.sh, w.sh.g.chart()
    prof = [(0, 0), (.25, .165 * h), (.75, .165 * h), (1, 0)]
    peak = w.top(w.width / 2) if w.gable else w.top(0)
    i = 0
    while True:
        y0 = base + (i - shift) * h
        y1 = min(y0 + h, peak) if not w.gable else y0 + h
        y0 = max(y0, base)  # the half log at the foot stays off the stone
        i += 1
        if y0 > peak - .08 or i > 60:
            break
        if w.gable:
            slope = (w.top(w.width / 2) - w.top(0)) / (w.width / 2)
            half = [min(w.width / 2, max(0.0, (peak - y) / slope)) for y in (y0, y1)]
        else:
            half = [w.width / 2] * 2
        seen = w.S[(y1 > w.G[0] - .12) & (np.abs(w.S - w.width / 2) <= half[0] + .4)]
        if not len(seen):
            continue
        a, b = max(seen[0] - .4, w.width / 2 - half[0]) if seen[0] > .01 else w.width / 2 - half[0], min(seen[-1] + .4, w.width / 2 + half[0]) if seen[-1] < w.width - .01 else w.width / 2 + half[0]
        spans, s = [], a
        for q in sorted(q for q in w.holes if q[2] < y1 - .02 and q[3] > y0 + .02):
            spans.append((s, q[0]))
            s = q[1]
            for ya, yb in ((y0, q[2]), (q[3], y1)):  # what the opening leaves of a log it cuts half through
                if yb - ya > .02:
                    sh.strip([w.p(q[0], ya, .10 * h + out), w.p(q[1], ya, .10 * h + out), w.p(q[1], yb, .10 * h + out), w.p(q[0], yb, .10 * h + out)], "dark", mul(tint, .9), w.out, (q[0], q[1]), (0, (yb - ya) / h))
        spans.append((s, b))
        band = "dark" if r.random() < .62 else "light"
        k = r.uniform(.86, 1.10)
        tone = mul(tint, k)
        flip, u0 = r.random() < .5, r.uniform(0, 4)
        fat = 1 + r.uniform(-.12, .16)
        for s0, s1 in spans:
            if s1 - s0 < .03:
                continue
            x0 = s0 - r.uniform(.25, .36) if s0 < 1e-3 and ends[0] and half[1] > w.width / 2 - .01 else s0
            x1 = s1 + r.uniform(.25, .36) if s1 > w.width - 1e-3 and ends[1] and half[1] > w.width / 2 - .01 else s1

            def edge(t, x, side):  # under the roof the ends follow its slope
                lim = mix(half[0], half[1], t)
                return max(x, w.width / 2 - lim) if side < 0 and x >= 0 else min(x, w.width / 2 + lim) if side > 0 and x <= w.width else x
            for (t0, o0), (t1, o1) in zip(prof[:-1], prof[1:]):
                q = [(edge(t0, x0, -1), mix(y0, y1, t0), o0), (edge(t0, x1, 1), mix(y0, y1, t0), o0), (edge(t1, x1, 1), mix(y0, y1, t1), o1), (edge(t1, x0, -1), mix(y0, y1, t1), o1)]
                shade = mul(tone, .80 if t0 == 0 else 1.0 if t1 < .9 else 1.12)
                lo, hi = BAND[band]
                v = [mix(lo, hi, 1 - t if flip else t) for t in (t0, t0, t1, t1)]
                sh.face([w.p(s_, y_, o_ * fat + out) for s_, y_, o_ in q], [((s_ + u0) / TILE_U, v_) for (s_, _, _), v_ in zip(q, v)], shade, w.out, (sheet, [(s_, y_) for s_, y_, _ in q]))
            for x, corner, d in ((x0, 0.0, -1), (x1, w.width, 1)):  # the ends that cross at the corner: sawn face and back
                if (x < -.01) if d < 0 else (x > w.width + .01):
                    ring = [w.p(x, mix(y0, y1, t), o * fat + out) for t, o in prof] + [w.p(x, y1, out - .15), w.p(x, y0, out - .15)]
                    cx = [(.5 + .9 * (o + .045) / .30, t) for t, o in prof] + [(.10, 1), (.10, 0)]
                    e = CELL["end"]
                    sh.face(ring, [(mix(e[0] + 2, e[2] - 2, np.clip(p, .06, .94)) / 1024, 1 - mix(e[3] - 3, e[1] + 3, mix(.08, .92, q)) / 2048) for p, q in cx], mul(tone, 1.35), w.along * d)
                    sh.strip([w.p(corner, y0, out - .15), w.p(x, y0, out - .15), w.p(x, y1, out - .15), w.p(corner, y1, out - .15)], band, mul(tone, .85), -w.out, (0, .3))


def board_wall(w, lo, hi, tint, r, out=0.0, holes=None, sheet=None, ragged=0.0):
    """Upright boards. ragged: the lower ends are cut to points that hang this far below."""
    sh = w.sh
    sheet = sheet or sh.g.chart()
    n = max(1, round(w.width / BOARD))
    step = w.width / n
    tone = [mul(tint, r.uniform(.84, 1.10)) for _ in range(n)]
    off, flip = r.uniform(0, 4, n), r.random(n) < .5
    mid = [w.width / 2] if w.gable else []
    low = lambda s: max(lo(s), w.low(s) - .35)
    v0, v1 = BAND["boards"]
    for s0, s1, l, h in w.cells(low, hi, [k * step for k in range(n)] + mid, w.holes if holes is None else holes):
        k = min(n - 1, int((s0 + s1) / 2 / step))
        t = [(s - k * step) / step for s in (s0, s1)]
        t = [1 - q for q in t] if flip[k] else t
        v = [mix(v0, v1, q) for q in t]
        ys = (l[0], l[1], h[1], h[0])
        ss = (s0, s1, s1, s0)
        sh.face([w.p(s, y, out, out > 0) for s, y in zip(ss, ys)], [((y + off[k]) / TILE_U, v[j]) for y, j in zip(ys, (0, 1, 1, 0))], tone[k], w.out, (sheet, list(zip(ss, ys))))
    if ragged:
        m = max(4, round(w.width / .24))
        for k in range(m):
            s0, s1 = k * w.width / m + .012, (k + 1) * w.width / m - .012
            y = lo((s0 + s1) / 2)
            if y > w.low((s0 + s1) / 2) + .1:
                q = k % 6
                a, b = mix(v0, v1, (q + .1) / 6), mix(v0, v1, (q + .9) / 6)
                sh.face([w.p(s0, y, out), w.p((s0 + s1) / 2, y - ragged, out), w.p(s1, y, out)], [(y / 4, a), ((y - ragged) / 4, (a + b) / 2), (y / 4, b)], mul(tint, .95), w.out)
    return sheet


JUT = .14


def jetty(w, y, tint, r, sheet):
    """The loft's boards: a hand further out than the wall below, their ends cut to points."""
    board_wall(w, lambda s: y, w.top, tint, r, JUT, [h for h in w.holes if h[3] > y], sheet, .20)
    w.sh.strip([w.p(0, y, 0), w.p(w.width, y, 0), w.p(w.width, y, JUT, True), w.p(0, y, JUT, True)], "dark", mul(tint, .5), (0, -1, 0), (0, w.width), (.4, .5))
    w.jut = y


def shingle_wall(w, lo, hi, tint, r, sheet=None, course=.92):
    """Split shingles in deep courses that flare out a little at the foot of each."""
    sh = w.sh
    sheet = sheet or sh.g.chart()
    base = lo(0)
    low = lo
    v0, v1 = BAND["roof"]
    cuts = ([w.width / 2] if w.gable else [])
    for s0, s1, l, h in w.cells(low, hi, cuts, w.holes):
        k = int((min(l) - base) // course)
        while base + k * course < max(h) - .01:
            a, b = base + k * course, base + (k + 1) * course
            q = between([(s0, l[0]), (s1, l[1]), (s1, h[1]), (s0, h[0])], a, b)
            if q and b > w.G[0][(w.S > s0 - .5) & (w.S < s1 + .5)].min() - .15:
                o = lambda y: .015 + .05 * (1 - (y - a) / course)
                t0 = (k * .46) % .5
                tone = mul(tint, .92 + .16 * ((k * 7 + 3) % 5) / 5)
                sh.face([w.p(s, y, o(y), True) for s, y in q], [((s + k * .83) / TILE_U, mix(v0, v1, t0 + (y - a) / 2)) for s, y in q], tone, w.out, (sheet, q))
                if max(l) <= a + .001:
                    e = [s for s, y in q if y < a + .001]
                    if len(e) > 1:
                        sh.strip([w.p(min(e), a, 0), w.p(max(e), a, 0), w.p(max(e), a, .065, True), w.p(min(e), a, .065, True)], "roof", mul(tint, .5), (0, -1, 0), (s0, s1), (0, .04))
            k += 1
    return sheet


def stone_wall(w, lo, hi, tint, r, sheet, holes=(), lean=.05, out=.07, run=0.0, deep=0.0):
    """Rubble masonry leaning in a little, its face uneven. hi: one level along this stretch."""
    sh = w.sh
    v0, v1 = BAND["stone"]
    row = 1.9
    bump = lambda s, y: 0 if s < .01 or s > w.width - .01 or y > hi - .01 else (math.sin(s * 5.1 + y * 3.7 + w.width) * .035)
    o = lambda s, y: out + lean * min(hi - y, 5) + bump(s, y)
    a, b = lo
    low = lambda s: min(hi, w.low(s) - .55)
    cuts = [a + (b - a) * k / max(1, round((b - a) / 1.9)) for k in range(max(1, round((b - a) / 1.9)) + 1)]
    for s0, s1, l, h in w.cells(low, lambda s: hi, cuts, holes):
        if s0 < a - .01 or s1 > b + .01:
            continue
        for k in range(8):
            top, bot = hi - k * row, hi - (k + 1) * row
            q = between([(s0, l[0]), (s1, l[1]), (s1, h[1]), (s0, h[0])], bot, top)
            if q:
                t = lambda y: (top - y) / row if k % 2 else 1 - (top - y) / row
                sh.face([w.p(s, y, o(s, y), True) for s, y in q], [((s + run) / TILE_U, mix(v0, v1, t(y))) for s, y in q], tint, w.out, (sheet, [(s + run, y) for s, y in q]))
    ledge = [w.p(a, hi, out, True), w.p(b, hi, out, True), w.p(b, hi, -deep), w.p(a, hi, -deep)]
    sh.strip(ledge, "stone", mul(tint, .95), (0, 1, 0), (a, b), (.4, .5))
    return o


# ---- openings --------------------------------------------------------------
def casing(w, h, out, inn, wide, tint, bottom=True, band="light", back=.16, hidden=()):
    """The frame round an opening, mitred, and its reveal going into the wall."""
    s0, s1, y0, y1 = h[:4]
    band = "calm" if min(tint) > .8 else band  # white paint
    I = [(s0, y0), (s1, y0), (s1, y1), (s0, y1)]
    lo = y0 - wide if bottom else y0
    J = [(s0 - wide, lo), (s1 + wide, lo), (s1 + wide, y1 + wide), (s0 - wide, y1 + wide)]
    sh = w.sh
    for k in range(4):
        j = (k + 1) % 4
        if k == 0 and not bottom:
            continue
        ln = abs(J[j][0] - J[k][0]) + abs(J[j][1] - J[k][1])
        side = w.along * (I[j][1] - I[k][1]) + np.array([0, I[k][0] - I[j][0], 0])  # away from the opening
        sh.strip([w.p(*J[k], out), w.p(*J[j], out), w.p(*I[j], out), w.p(*I[k], out)], band, tint, w.out, (k, k + ln), (.12, .55))
        if k not in hidden:
            sh.strip([w.p(*J[k], out - back), w.p(*J[j], out - back), w.p(*J[j], out), w.p(*J[k], out)], band, mul(tint, .8), side, (k, k + ln), (.6, .8))
        if k or 0 not in hidden:  # the snow on the sill lies over the lowest one
            sh.strip([w.p(*I[k], -inn), w.p(*I[j], -inn), w.p(*I[j], out), w.p(*I[k], out)], band, mul(tint, .72), -side, (k, k + ln), (.6, .9))


def window(w, h, lit, frame, shut=None, out=.13, inn=.10, sill=True, seed=0):
    s0, s1, y0, y1 = h[:4]
    if y1 > w.jut:
        out, inn = out + JUT, inn - JUT
    sh = w.sh
    casing(w, h, out, inn, .11, frame, hidden=((0,) if sill else ()) + ((1, 3) if shut else ()))
    if lit:
        sh.picture([w.p(s0, y0, -inn), w.p(s1, y0, -inn), w.p(s1, y1, -inn), w.p(s0, y1, -inn)], "lit", WHITE, w.out, (1, 0) if seed % 2 else (0, 1))
    else:
        m = (s0 + s1) / 2
        for a, b, su in ((s0, m, (0, 1)), (m, s1, (1, 0))):
            sh.picture([w.p(a, y0, -inn), w.p(b, y0, -inn), w.p(b, y1, -inn), w.p(a, y1, -inn)], "dim", WHITE, w.out, su)
    if sill:
        P = [w.p(s0 - .13, y0, 0), w.p(s1 + .13, y0, 0)]
        sh.heap(P, [(out + .02, -.06), (out + .12, .0), (out + .05, .14), (-inn, .17)], w.out, seed)
    if shut:
        sw = (s1 - s0) / 2 + .02
        for k, d in ((s0 - .12, -1), (s1 + .12, 1)):
            a, b = sorted((k, k + d * sw))
            lo, hi, o = y0 - .06, y1 + .06, out + .015
            sh.picture([w.p(a, lo, o), w.p(b, lo, o), w.p(b, hi, o), w.p(a, hi, o)], "shutter", shut, w.out)
            e = k + d * sw
            sh.strip([w.p(e, lo, o - .09), w.p(e, lo, o), w.p(e, hi, o), w.p(e, hi, o - .09)], "light", mul(shut, .55), w.along * d, (0, .06), (.2, .8))
            sh.strip([w.p(a, hi, o), w.p(b, hi, o), w.p(b, hi, o - .09), w.p(a, hi, o - .09)], "light", mul(shut, .7), (0, 1, 0), (0, .5), (.2, .4))


def door(w, h, tint, frame, out=.13, inn=.14, leaves=1, glass=True, seed=0, steps=True, hung=None):
    """Plank door with a braced leaf or two, its threshold and, where the snow lies lower, stone steps."""
    if h[3] > w.jut:
        out, inn = out + JUT, inn - JUT
    s0, s1, y0, y1 = h[:4]
    sh = w.sh
    casing(w, h, out, inn, .14, frame, bottom=h[4] == "hatch")
    sh.strip([w.p(s0, y0, out), w.p(s1, y0, out), w.p(s1, y0, -inn), w.p(s0, y0, -inn)], "light", mul(tint, .7), (0, 1, 0), (0, s1 - s0), (.2, .7))
    n = leaves
    for k in range(n):
        a, b = mix(s0, s1, k / n), mix(s0, s1, (k + 1) / n)
        v0, v1 = BAND["boards"]
        t = min(1.0, (b - a) / BOARD)
        sh.face([w.p(a, y0, -inn), w.p(b, y0, -inn), w.p(b, y1, -inn), w.p(a, y1, -inn)], [(y0 / 4, v0), (y0 / 4, mix(v0, v1, t)), (y1 / 4, mix(v0, v1, t)), (y1 / 4, v0)], tint, w.out)
        rail = [y0 + .22, y1 - .24] if glass else [y0 + .30, (y0 + y1) / 2, y1 - .30] if steps else [y0 + .2, y1 - .2]
        for y in rail:
            sh.bar(w.p(a + .03, y, .035 - inn), w.p(b - .03, y, .035 - inn), .07, .15, "light", mul(tint, .85), faces="tblr"[0] + "b" + ("l" if (np.cross((0, 1, 0), w.along) @ w.out) < 0 else "r"), seed=seed + k)
        c0, c1 = (a + .06, b - .06) if k % 2 == 0 else (b - .06, a + .06)
        for q0, q1 in ((rail[0], rail[1]),) if glass and n == 1 and False else [(rail[j], rail[j + 1]) for j in range(len(rail) - 1)]:
            if glass or not steps and q0 > rail[0]:
                break
            q1 = q1 if steps else rail[-1]
            sh.bar(w.p(c0, q0 + .06, .03 - inn), w.p(c1, q1 - .06, .03 - inn), .13, .06, "light", mul(tint, .8), up=w.out, faces="tlr", seed=seed + 3)
        if glass:
            m, g0 = (a + b) / 2, mix(y0, y1, .56)
            q = (m - (b - a) * .28, m + (b - a) * .28, g0, y1 - .36)
            sh.picture([w.p(q[0], q[2], .012 - inn), w.p(q[1], q[2], .012 - inn), w.p(q[1], q[3], .012 - inn), w.p(q[0], q[3], .012 - inn)], "lit", WHITE, w.out)
        hx = b - .13 if k == 0 else a + .13
        if steps:
            sh.bar(w.p(hx, y0 + .92, .05 - inn), w.p(hx, y0 + 1.16, .05 - inn), .04, .05, "steel", (.16, .16, .18), up=w.along, faces="tblr")
    if steps:
        lo = min(w.snow(s0, s1, 3, min), y0)
        n = int(np.clip(math.ceil((y0 - .02 - lo) / .21), 1, 6))
        for k in range(n):
            y, d = y0 - .02 - k * .2, out + .30 + k * .30
            o = .22 + .04 * k  # each step a little wider than the one on it, so no two sides share a face
            sh.bar(w.p(s0 - o, y - .26, d - .36), w.p(s1 + o, y - .26, d - .36), .72, .52, "stone", (.92, .92, .94), faces="tlr", ends="", seed=seed + k, t=(.1, .36))
            for e, q in ((s0 - o, -1), (s1 + o, 1)):
                sh.strip([w.p(e, y - .52, 0), w.p(e, y - .52, d), w.p(e, y, d), w.p(e, y, 0)], "stone", (.8, .8, .82), w.along * q, (0, d), (.1, .36))
    if hung:
        lamp(w, s1 + .42, y1 - .10, out)


def lamp(w, s, y, out=.12):
    """A lantern on an iron arm."""
    sh = w.sh
    sh.bar(w.p(s, y + .20, 0), w.p(s, y + .20, out + .26), .03, .03, "steel", (.1, .1, .12), faces="tblr")
    c = w.p(s, y, out + .22)
    k = [c + np.array([math.cos(q) * .085, 0, math.sin(q) * .085]) for q in (.4, 1.97, 3.54, 5.11)]
    for i in range(4):
        a, b = k[i], k[(i + 1) % 4]
        d = (a + b) / 2 - c
        sh.picture([a * [1, 1, 1] - [0, .14, 0], b - [0, .14, 0], b + [0, .10, 0], a + [0, .10, 0]], "lit", WHITE, d, (.32, .45), (.45, .75))
        sh.face([a + d * .5 + [0, .10, 0], b + d * .5 + [0, .10, 0], c + [0, .20, 0]], [(0, .66), (.01, .66), (0, .67)], (.1, .1, .12), d + np.array([0, .1, 0]))


def cellar_arch(w, m, half, y0, high, tint, wood, inn=.30, out=.16):
    """A round-headed barn door in the masonry: dressed stones round it, two braced leaves in it. Returns the hole."""
    sh, n = w.sh, 6
    spring = y0 + high - half * .72
    arc = [(m - half * math.cos(math.pi * k / n), spring + half * .72 * math.sin(math.pi * k / n)) for k in range(n + 1)]
    line = [(m - half, y0 - .3)] + arc + [(m + half, y0 - .3)]
    wide = .30
    far = [(m - half - wide, y0 - .3)] + [(m - (half + wide) * math.cos(math.pi * k / n), spring + (half * .72 + wide) * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(m + half + wide, y0 - .3)]
    top = max(q[1] for q in far)
    for k in range(len(line) - 1):
        a, b, c, d = line[k], line[k + 1], far[k + 1], far[k]
        ln = math.dist(a, b)
        side = w.along * (a[1] - b[1]) * -1 + np.array([0, (b[0] - a[0]) * -1, 0])
        t = mul(tint, .94 + .12 * (k % 2))
        sh.strip([w.p(*a, out), w.p(*b, out), w.p(*c, out), w.p(*d, out)], "stone", t, w.out, (k * 1.1, k * 1.1 + ln), (.06, .20))
        inward = w.along * (m - (a[0] + b[0]) / 2) + np.array([0, (y0 + spring) / 2 - (a[1] + b[1]) / 2, 0])
        sh.strip([w.p(*a, -inn), w.p(*b, -inn), w.p(*b, out), w.p(*a, out)], "stone", mul(tint, .7), inward, (k, k + ln), (.06, .25))
        sh.strip([w.p(*d, out - .3), w.p(*c, out - .3), w.p(*c, out), w.p(*d, out)], "stone", mul(tint, .85), -inward, (k, k + ln), (.06, .2))
    lift = lambda y: out - .13 + .05 * (top - y)
    for d in (-1, 1):  # the corners between the ring and the square hole
        c = (m + d * (half + wide * .5), top - .12)
        q = [(m + d * (half + wide * .75) * math.cos(math.pi * k / n), spring + (half * .72 + wide * .75) * math.sin(math.pi * k / n)) for k in range(n // 2 + 1)]
        for a, b in zip(q[:-1], q[1:]):
            sh.face([w.p(*c, lift(c[1])), w.p(*a, lift(a[1])), w.p(*b, lift(b[1]))], [(e[0] / 4, BAND["stone"][0] + .02 + (e[1] - y0) / 16 * .9) for e in (c, a, b)], tint, w.out)
    v0, v1 = BAND["boards"]
    poly = [(m - half, y0 - .3)] + arc + [(m + half, y0 - .3)]
    for d in (-1, 1):
        q = [(s, y) for s, y in poly if (s - m) * d >= -1e-6]
        q = q if any(abs(s - m) < 1e-6 and y < y0 for s, y in q) else q + [(m, y0 - .3)]
        c = np.mean(q, 0)
        q = sorted(q, key=lambda e: math.atan2(e[1] - c[1], e[0] - c[0]))
        sh.face([w.p(s, y, -inn) for s, y in q], [(y / 4, mix(v0, v1, min(1, abs(s - m) / BOARD))) for s, y in q], wood, w.out)
        a, b = sorted((m + d * .05, m + d * (half - .04)))
        for y in (y0 + .35, spring - .1):
            sh.bar(w.p(a, y, .03 - inn), w.p(b, y, .03 - inn), .06, .16, "light", mul(wood, .8), faces="tblr", seed=int(y * 7))
        sh.bar(w.p(m + d * .08, y0 + .45, .03 - inn), w.p(m + d * (half - .08), spring - .2, .03 - inn), .13, .05, "light", mul(wood, .78), up=w.out, faces="tlr")
    return (m - half - wide * .5, m + half + wide * .5, y0 - .3, top - .12)


# ---- outside woodwork ------------------------------------------------------
def railing(sh, p, q, out, tint, trim, seed, high=.98, snow=True):
    """Posts are set by the caller: this is the rail, the fretted boards and the snow on it."""
    p, q, out = np.asarray(p, float), np.asarray(q, float), np.asarray(out, float)
    f = q - p
    n = np.linalg.norm(f)
    f /= n
    up = np.array([0, 1.0, 0])
    sh.bar(p + up * high, q + up * high, .15, .075, "light", trim, faces="tblr", seed=seed)
    sh.bar(p + up * .13, q + up * .13, .06, .09, "light", trim, faces="tblr", seed=seed + 1)
    m = max(2, round(n / .265))
    v0, v1 = BAND["light"]
    for k in range(m):
        c = p + f * (k + .5) * n / m
        wide, slim = .108, .046
        tone = mul(tint, .92 + .16 * ((k * 7 + seed) % 4) / 4)
        pts = [(wide, .10), (slim, .50), (wide, high - .02)]
        for d in (1, -1):
            for (w0, y0), (w1, y1) in zip(pts[:-1], pts[1:]):
                o = out * .012 * d
                sh.face([c - f * w0 + up * y0 + o, c + f * w0 + up * y0 + o, c + f * w1 + up * y1 + o, c - f * w1 + up * y1 + o], [(y0 / 4, v0 + .004), (y0 / 4, v1 - .004), (y1 / 4, v1 - .004), (y1 / 4, v0 + .004)], tone, out * d)
    if snow:
        k = max(2, int(n / 1.3) + 1)
        sh.heap([p + f * n * t + up * (high + .035) for t in np.linspace(.0, 1, k)], [(.085, -.04), (.115, .03), (.05, .125), (-.05, .125), (-.115, .03), (-.085, -.04)], out, seed)


def balcony(w, s0, s1, y, deep, tint, trim, seed, posts_to=None, base=.0):
    """A floor on beams that come out of the wall, braced, with a railing on three sides. posts_to(s, o): height the posts go on to."""
    sh, out = w.sh, w.out
    o0, o1 = base, base + deep
    F = lambda s, o, yy=0: w.p(s, y + yy, o)
    ln = s1 - s0
    sh.strip([F(s0, o0), F(s1, o0), F(s1, o1), F(s0, o1)], "planks", (.80, .72, .66), (0, 1, 0), (0, ln), (0, deep / 2))
    sh.strip([F(s0, o0, -.07), F(s1, o0, -.07), F(s1, o1, -.07), F(s0, o1, -.07)], "planks", (.62, .52, .46), (0, -1, 0), (0, ln), (0, deep / 2))
    sh.strip([F(s0, o1, -.07), F(s1, o1, -.07), F(s1, o1), F(s0, o1)], "light", trim, out, (0, ln), (.3, .6))
    for s, d in ((s0, -1), (s1, 1)):
        sh.strip([F(s, o0, -.07), F(s, o1, -.07), F(s, o1), F(s, o0)], "light", trim, w.along * d, (0, deep), (.3, .6))
    n = max(2, round(ln / 2.0) + 1)
    at = [mix(s0 + .14, s1 - .14, k / (n - 1)) for k in range(n)]
    for k, s in enumerate(at):
        sh.bar(F(s, 0, -.18), F(s, o1 + .14, -.18), .18, .21, "dark", trim, faces="tblr", ends="e", seed=seed + k)
        sh.bar(F(s, .06, -1.0), F(s, o1 - .22, -.27), .14, .15, "dark", mul(trim, .92), faces="tblr", ends="se", seed=seed + k + 5)
        top = 1.0 if posts_to is None else posts_to(s, o1 - .08) - y
        sh.bar(F(s, o1 - .08), F(s, o1 - .08, top), .13, .13, "light", trim, up=out, faces="tblr", seed=seed + k + 9)
    railing(sh, F(s0 + .05, o1 - .08), F(s1 - .05, o1 - .08), out, tint, trim, seed)
    for s, d in ((s0 + .07, -1), (s1 - .07, 1)):
        railing(sh, F(s, o0 + .06), F(s, o1 - .10), w.along * d, tint, trim, seed + 2 + d)


def woodpile(w, s0, s1, y0, high, deep=.42, base=.0):
    """Split wood stacked against the wall, snow blown over it."""
    sh, o = w.sh, base + deep
    n = max(1, round((s1 - s0) / .95))
    Y = [y0 + high * (1 + .07 * math.sin(k * 2.3 + s0)) for k in range(n + 1)]
    S = np.linspace(s0, s1, n + 1)
    lo = min(y0, w.snow(s0, s1, 3, min) - .2)
    for k in range(n):
        x0, py0, x1, py1 = CELL["pile"]
        fit = lambda y, q: 1 - mix(py1 - 2, py0 + 2, min(1, max(0, (y - y0) / max(high * 1.08, 1e-3)))) / 2048
        ys = (y0, y0, Y[k + 1], Y[k])
        u = [(x0 + 2) / 1024, (x1 - 2) / 1024]
        u = u[::-1] if k % 2 else u
        sh.face([w.p(S[k], ys[0], o), w.p(S[k + 1], ys[1], o), w.p(S[k + 1], ys[2], o), w.p(S[k], ys[3], o)], [(u[0], fit(ys[0], 0)), (u[1], fit(ys[1], 0)), (u[1], fit(ys[2], 0)), (u[0], fit(ys[3], 0))], WHITE, w.out)
    sh.heap([w.p(S[k], Y[k] - .02, base) for k in range(n + 1)], [(deep - .02, -.06), (deep + .10, -.02), (deep + .08, .13), (deep * .62, .25), (0, .27)], w.out, int(s0 * 10))
    for s, d in ((s0, -1), (s1, 1)):
        sh.bar(w.p(s + d * .05, lo, o - .06), w.p(s + d * .05, y0 + high + .12, o - .06), .1, .1, "dark", (.7, .62, .55), up=w.out)
        sh.strip([w.p(s, y0, base), w.p(s, y0, o), w.p(s, Y[0 if d < 0 else -1], o), w.p(s, Y[0 if d < 0 else -1], base)], "light", (.8, .66, .5), w.along * d, (0, deep), (.1, .9))


# ---- roof ------------------------------------------------------------------
class Roof:
    """Two leaves with a ridge along c. y(a, c) is the top of the boards."""

    def __init__(self, sh, over, half, ridge, edge, thick=.16):
        self.sh, self.over, self.half, self.ridge, self.edge, self.thick = sh, over, half, ridge, edge, thick
        self.slope = (ridge - edge) / over

    def y(self, a, c):
        return self.ridge - abs(a) * self.slope - c * self.sh.fall

    def under(self, a, c):
        return self.y(a, c) - self.thick

    def snow(self, seed, ride, bare=None, full=.42, step=2.5, back=True):
        """One quilt over both leaves. ride: dead flat along the hill and exactly `full` above the boards. bare: leaf (-1, 1) that has slid off in places."""
        sh, sheet = self.sh, self.sh.g.chart()
        W, V, r = Wave(seed), Wave(seed + 1), np.random.default_rng(seed)
        run = self.over * math.hypot(1, self.slope)
        n = max(2, round(run / 1.75))
        near = .13 if ride else .30
        rows = [0.0, near] + [self.over * k / n for k in range(1, n + 1)]
        if not ride and n > 1:
            rows.insert(-1, self.over - .42)
        m = max(3, round(2 * self.half / step))
        cols = [-self.half + 2 * self.half * k / m for k in range(m + 1)]
        if not ride and self.half > 2:
            cols = [cols[0], cols[0] + .45] + cols[1:-1] + [cols[-1] - .45, cols[-1]]
        lip = [(.13, .80), (.21, .40), (.16, None), (-.07, -.05)] if ride else [(.16, .80), (.25, .36), (.17, None), (-.07, -.05)]
        A = [(-self.over, k) for k in (4, 3, 2, 1)] + [(-q, 0) for q in rows[:0:-1]] + [(q, 0) for q in rows] + [(self.over, k) for k in (1, 2, 3, 4)]
        C = [(-self.half, k) for k in (4, 3, 2, 1)] + [(q, 0) for q in cols] + [(self.half, k) for k in (1, 2, 3, 4)]
        gone = r.uniform(-.35, .35) * self.half
        span = r.uniform(.16, .26) * self.half + .8

        def slid(a, c):
            return ease((span - abs(c - gone + .5 * W(c * 1.3, 4))) / .8 + .35) if bare and a * bare > 0 else 0.0

        def thick(a, c):
            if ride:
                return full - (.027 if a == 0 else 0)
            e = abs(a) / self.over
            rim = max(0, 1 - (self.over - abs(a)) / .5) * .5 + max(0, 1 - (self.half - abs(c)) / .5) * .75
            return full * (1 - .26 * min(1, rim)) * (1 + .16 * W(a * .8, c * .7) + .14 * math.sin(math.pi * min(1, e)) + (.10 if e > .7 else 0)) - (.12 if a == 0 else .0) * self.slope

        def at(i, j):
            (a, ka), (c, kc) = A[i], C[j]
            s = np.sign(a) or 1
            gap = slid(a, c)
            edge = 1 - gap * 1.05 / self.over
            t = thick(a * edge, c)
            droop = lambda q, k: -(.05 + k * (.5 + .5 * V(q * 1.1, k)))
            oa, ha = (0, t) if not ka else (lip[ka - 1][0], droop(c, .16) if lip[ka - 1][1] is None else lip[ka - 1][1] * (t if lip[ka - 1][1] > 0 else 1))
            oc, hc = (0, t) if not kc else (-.03, -.07) if kc == 3 else (lip[kc - 1][0], droop(a, .11) if lip[kc - 1][1] is None else lip[kc - 1][1] * (t if lip[kc - 1][1] > 0 else 1) - (.10 + .08 * V(a * 1.1, 3) if kc == 2 else 0))
            if ka and kc:
                oa, oc = oa * .72, oc * .72
            h = min(ha, hc)
            if gap > .02 and ka:  # broken off: a steep face that ends on the boards
                oa, h = oa * (1 - .75 * gap), mix(h, max(h, -.02 if ka < 4 else -.04), gap)
            x = a * edge
            return np.array([x + s * oa, self.y(x if ka else x, max(-self.half, min(self.half, c))) + h, c + np.sign(c) * oc])
        P = [[at(i, j) for j in range(len(C))] for i in range(len(A))]
        mj, mi = len(C) // 2, len(A) // 2
        X = np.concatenate([[0], np.cumsum([np.linalg.norm(P[i + 1][mj] - P[i][mj]) for i in range(len(A) - 1)])])
        X -= X[[k for k, q in enumerate(A) if q == (0.0, 0)][0]]
        Z = np.concatenate([[0], np.cumsum([np.linalg.norm(P[mi][j + 1] - P[mi][j]) for j in range(len(C) - 1)])])
        v0, v1 = BAND["calm"]
        far = max(abs(X[0]), abs(X[-1]))
        phase = r.uniform(0, 4)
        centre = np.array([0, self.ridge - 1.2, 0])
        for i in range(len(A) - 1):
            lo_i = max(A[i][1], A[i + 1][1])
            for j in range(len(C) - 1):
                lo_j = max(C[j][1], C[j + 1][1])
                if lo_i >= 3 and lo_j >= 3 or (lo_j == 4) or (lo_i == 4 and not back):
                    continue
                q = [P[i][j], P[i][j + 1], P[i + 1][j + 1], P[i + 1][j]]
                mid = sum(q) / 4
                # which way is out: up on the leaves, sideways on the lips, down where the snow curls under
                sa, sc = np.sign(A[i][0] + A[i + 1][0]), np.sign(C[j][0] + C[j + 1][0])
                out = np.array([0, 1.0, 0]) if max(lo_i, lo_j) == 0 else np.array([sa if lo_i else 0, .8 if max(lo_i, lo_j) == 1 else .15 if max(lo_i, lo_j) == 2 else -.2 if max(lo_i, lo_j) == 3 else -3, sc if lo_j else 0])
                xs = [X[i], X[i], X[i + 1], X[i + 1]]
                zs = [Z[j], Z[j + 1], Z[j + 1], Z[j]]
                sh.face(q, [((z + phase + x * .85) / DRIFT, mix(*BAND["snow"], .06 + .88 * abs(x) / max(far, 5.8))) for x, z in zip(xs, zs)], SNOW, out, (sheet, list(zip(xs, zs))))
        self.bare = (bare, gone, span) if bare else None

    def wood(self, inner_a, inner_c, tint, trim, seed, purlins, rafters=1.95, corbels=True, back=.0):
        """What is seen under the overhang: boards, rafters, purlins on corbels, eaves board and bargeboards. inner: where the walls stand."""
        sh, o, l, th = self.sh, self.over, self.half, self.thick
        P = lambda a, c, dy=0: np.array([a, self.y(a, c) + dy, c], float)
        for s in (-1, 1):
            q = [P(s * (inner_a - .1), -l, -th), P(s * (inner_a - .1), l, -th), P(s * o, l, -th), P(s * o, -l, -th)]
            sh.strip(q, "planks", (.60, .47, .39), (0, -1, 0), (0, 2 * l), (0, (o - inner_a) / 1.8))
            n = max(3, round(2 * l / rafters))
            for k in range(n + 1):
                c = mix(-l + .22, l - .22, k / n)
                sh.bar(P(s * (inner_a - .05), c, -th - .07), P(s * (o - .06), c, -th - .07), .11, .15, "dark", trim, faces="blr", ends="e", seed=seed + k)
            sh.bar(P(s * (o - .01), -l, -th / 2 - .02), P(s * (o - .01), l, -th / 2 - .02), .06, th + .10, "light", trim, faces="tblr", seed=seed)
            if self.bare and self.bare[0] == s:
                _, m, sp = self.bare
                a0, a1, c0, c1 = o - 1.6, o, max(-l, m - sp - 1.6), min(l, m + sp + 1.6)
                sh.strip([P(s * a1, c0), P(s * a1, c1), P(s * a0, c1), P(s * a0, c0)], "roof", (.95, .80, .72), (0, 1, 0), (c0, c1), (0, .85))
        for e in (-1, 1):
            c0, c1 = e * (inner_c - .1), e * l
            for s in (-1, 1):  # gable overhang, in board-wide strips
                for k in range(2 if inner_a > 3 else 1):
                    n = 2 if inner_a > 3 else 1
                    a0, a1 = s * inner_a * k / n, s * inner_a * (k + 1) / n
                    sh.strip([P(a0, c0, -th), P(a1, c0, -th), P(a1, c1, -th), P(a0, c1, -th)], "planks", (.60, .47, .39), (0, -1, 0), (0, abs(a1 - a0)), (.1 * k, .1 * k + abs(c1 - c0) / 1.9))
                a1 = s * (o + .02)
                top, wide, t = .0, .32, .07
                line = [(0, 0), (a1 * .5, 0), (a1, 0)]
                C = e * (l - .01)
                for (x0, _), (x1, _) in zip(line[:-1], line[1:]):
                    w0, w1 = [wide * (1.0 if abs(x) < o * .9 else .80) for x in (x0, x1)]
                    a, b = P(x0, C), P(x1, C)
                    run = abs(x1 - x0)
                    dn = lambda q, w_: q - np.array([0, w_, 0])
                    f = np.array([0, 0, e * t])
                    u = (abs(x0), abs(x0) + run)
                    sh.strip([dn(a, w0), dn(b, w1), b, a], "light", trim, (0, 0, e), u, (.06, .94))
                    sh.strip([dn(a, w0) - f, dn(b, w1) - f, dn(b, w1), dn(a, w0)], "light", mul(trim, .8), (0, -1, 0), u, (.3, .6))
                    sh.strip([dn(a, w0) - f, dn(b, w1) - f, b - f, a - f], "light", mul(trim, .8), (0, 0, -e), u, (.06, .94))
            for k, a in enumerate(purlins):
                r = .15
                y = self.y(a, 0) - th - (r + .01 if a else r + .06)
                p = lambda c, dy=0: np.array([a, y - c * sh.fall + dy, c], float)
                sh.pole(p(e * (inner_c - .05)), p(e * (l - .16)), r, r * .95, 5, "light", trim, "e", seed + k)
                if corbels:
                    sh.bar(p(e * (inner_c - .05), -r - .10), p(e * (inner_c + (l - inner_c) * .52), -r - .10), .22, .22, "dark", mul(trim, .95), faces="blr", ends="e", seed=seed + k)

    def drips(self, r, tint, share=.46, start=-99.0):
        """Icicles along both eaves, in clusters; their tops are inside the snow's lip."""
        P = []
        for s in (-1, 1):
            c = -self.half + r.uniform(.2, .8)
            while c < self.half - .1:
                n = r.integers(2, 6) if r.random() < share else 0
                for k in range(n):
                    q = c + k * r.uniform(.10, .19)
                    if start < q < self.half - .05 and not (self.bare and self.bare[0] == s and abs(q - self.bare[1]) < self.bare[2] + .5):
                        P.append((s * (self.over + .05), self.y(self.over, q) - .02, q))
                c += r.uniform(.7, 1.7)
        self.sh.icicles(P, tint, r)


def drift(sh, walls, seed, high=(.30, .75), reach=2.0, tops=None):
    """The snow that lies up against the house: one form all round, low in front of doors, never up to a sill, running out level with the slope."""
    W = Wave(seed)
    st, run = [], 0.0
    for i, w in enumerate(walls):
        doors = [h for h in w.holes if h[4] == "door"]
        cuts = {round(float(q), 3) for q in np.linspace(0, w.width, max(2, round(w.width / 2.3)) + 1)}
        for h in doors:
            cuts = {q for q in cuts if not h[0] - 1.3 < q < h[1] + 1.3 or q in (0.0, round(w.width, 3))} | {round(min(max(q, 0), w.width), 3) for q in (h[0] - 1.1, h[0] - .25, h[1] + .25, h[1] + 1.1)}
        for s in sorted(cuts):
            g0 = w.low(s)
            most = 9.0
            for h in w.holes:
                if h[0] - .9 < s < h[1] + .9 and h[2] > g0:
                    most = min(most, max(.05, h[2] - g0 - .18))
            if tops and tops > g0:
                most = min(most, max(.10, tops - g0 - .05))
            if any(h[0] - .3 <= s <= h[1] + .3 and h[2] < g0 + 1.4 for h in doors):
                most = .02
            u = run + s
            d = mix(high[0], high[1], .5 + .5 * W(u * .30, 2))
            st.append([w.A + w.t * s, w.n, g0, d, most, u])
            if s == round(w.width, 3):  # round the corner
                n = w.n + walls[(i + 1) % 4].n
                st.append([w.A + w.t * w.width, n / np.linalg.norm(n) * 1.12, g0, d, most, u])
        run += w.width
    N = len(st)
    D = np.minimum([q[3] for q in st], [q[4] for q in st])
    for _ in range(3):
        D = np.minimum(.5 * D + .25 * np.roll(D, 1) + .25 * np.roll(D, -1), [q[4] for q in st])
    prof = [(-.10, 1.0), (.22, .90), (.66, .48), (1.30, .10), (reach, 0.0), (reach + 1.5, None)]  # the last one dives under the slope so flatly that the light on the rim does not turn
    ring, x, last = [], 0.0, None
    for k in range(N + 1):
        base, n, g0, *_ = st[k % N]
        pts = []
        for o, f in prof:
            a, c = base + n * (o + .10)
            y = sh.gr(a, c)
            y = g0 if o < 0 else mix(g0, y, min(1, o / .5))
            pts.append(np.array([a, y + D[k % N] * f + .012 if f is not None else y - .30, c]))
        if last is not None:
            x += np.linalg.norm(pts[2] - last[2])
        ring.append((x, pts, n))
        steep = min(1.0, max(0.0, abs(sh.gr(*(base + n * (reach + 1.6))) - sh.gr(*(base + n * .5))) / (reach + 1.1) - .7) * 2)
        if steep > 0:  # on a hillside too steep for a drift the sheet goes into the snow, not along its face
            for k, (o, f) in enumerate(prof):
                pts[k][1] -= steep * .9 * min(1, max(0, o) / .7)
        last = pts
    sheet = sh.g.chart()
    v0, v1 = BAND["calm"]
    X = [o + .10 for o, _ in prof]
    for (r0, p0, n0), (r1, p1, n1) in zip(ring[:-1], ring[1:]):
        if r1 - r0 < .02:
            continue
        for k in range(len(prof) - 1):
            t = [(r0, X[k]), (r1, X[k]), (r1, X[k + 1]), (r0, X[k + 1])]
            sh.face([p0[k], p1[k], p1[k + 1], p0[k + 1]], [((u + 1.1 * o) / DRIFT, mix(*BAND["snow"], .28 + .15 * o)) for u, o in t], SNOW, np.array([n0[0] + n1[0], 5, n0[1] + n1[1]]), (sheet, t))


def chimney(sh, roof, a, c, seed, top, w=.86, d=.70):
    """A rubble stack with a cap stone on its feet, snow on both."""
    y0 = min(roof.y(a - w / 2, c), roof.y(a + w / 2, c)) - .1
    K = lambda k, y: [np.array([a + sa * w / 2 * k, y, c + sc * d / 2 * k]) for sa, sc in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

    def ring(k0, y0, k1, y1, tint, t=(0, 1), band="stone"):
        A, B = K(k0, y0), K(k1, y1)
        for i in range(4):
            j = (i + 1) % 4
            m = (A[i] + A[j] + B[i] + B[j]) / 4 - np.array([a, (y0 + y1) / 2, c])
            sh.strip([A[i], A[j], B[j], B[i]], band, tint, m * [1, 0, 1] + np.array([0, (k0 - k1) * .5, 0]), (i * .8, i * .8 + (w if i % 2 == 0 else d)), t)
    h = top - y0
    tone = (.95, .93, .92)
    ring(1.0, y0, .94, top, tone, (0, min(1, h / 2)))
    ring(.94, top, 1.2, top + .05, mul(tone, .7), (.3, .4))
    ring(1.2, top + .05, 1.2, top + .17, tone, (.4, .5))
    sh.face(K(1.2, top + .17), [(0, .31), (.1, .31), (.1, .33), (0, .33)], (.30, .27, .26), (0, 1, 0))
    for s in (-1, 1):
        sh.bar((a + s * w * .38, top + .17, c - d * .42), (a + s * w * .38, top + .47, c - d * .42), .12, .12, "stone", mul(tone, .7), up=(1, 0, 0), t=(.1, .2))
        sh.bar((a + s * w * .38, top + .17, c + d * .42), (a + s * w * .38, top + .47, c + d * .42), .12, .12, "stone", mul(tone, .7), up=(1, 0, 0), t=(.1, .2))
    sh.face(K(1.12, top + .47), [(0, .31), (.1, .31), (.1, .33), (0, .33)], mul(tone, .5), (0, -1, 0))
    ring(1.12, top + .47, 1.12, top + .55, tone, (.4, .46))
    ring(1.17, top + .55, 1.12, top + .69, SNOW, (.3, .4), "snow")
    ring(1.12, top + .69, .55, top + .82, SNOW, (.4, .6), "snow")
    sh.face(K(.55, top + .82), [(0, .80), (.1, .80), (.1, .83), (0, .83)], SNOW, (0, 1, 0))


# ---- the buildings ---------------------------------------------------------
def solid(sol, O, R, L, W, up, pitch, fall, ground):
    """The simple shape riders meet: the same points as ever, two roof leaves on top of the snow and four walls."""
    P = lambda a, b, c: O + R @ np.array([a, b - c * fall, c], float)
    D = lambda a, b, c: O + R @ np.array([a, b, c], float)
    hw, hl, over = W / 2 - 1.0, L / 2 - 1.2, W / 2 + .3
    ridge, edge = up + W * pitch, up - (over - hw) * pitch * 2
    foot = min(ground(*(D(a, 0, c)[[0, 2]])) for a in (-hw, hw) for c in (-hl, hl)) - O[1] - .6
    for sx in (-1, 1):
        q = [P(0, ridge + .40, -L / 2), P(0, ridge + .40, L / 2), P(sx * over, edge + .42, L / 2), P(sx * over, edge + .42, -L / 2)]
        sol.poly(q if sx > 0 else q[::-1], "snow")
    c8 = [D(sx * hw, h, sz * hl) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)) for h in (foot, up)]
    for k in range(4):
        i, j = k * 2, (k * 2 + 2) % 8
        sol.poly([c8[i + 1], c8[j + 1], c8[j], c8[i]], "stone")


WOODS = dict(dark=(.50, .36, .27), brown=(.66, .47, .34), honey=(.92, .68, .45), silver=(.80, .80, .82), umber=(.42, .31, .25))
PAINT = [(.62, .12, .09), (.16, .34, .24), (.13, .27, .42), (.72, .42, .12)]


def building(g, sol, kind, origin, yaw, L, W, up, pitch, fall, ground, seed, icicle=(.561, .841, .961)):
    """See the top of this file. Returns what it settled on: heights, openings, balconies."""
    r = np.random.default_rng(1000 + seed)
    O, R = np.asarray(origin, float), rot_y(yaw)
    sh = Shape(g, O, R, ground, fall)
    solid(sol, O, R, L, W, up, pitch, fall, ground)
    hw, hl, over = W / 2 - 1.0, L / 2 - 1.2, W / 2 + .3
    ridge, edge = up + W * pitch, up - (over - hw) * pitch * 2
    roof = Roof(sh, over, L / 2, ridge - .02, edge)
    top_side = lambda sx: lambda s: roof.under(hw, (-hl + s) if sx > 0 else (hl - s)) + .03
    walls = [Wall(sh, (-hw, -hl), (1, 0), (0, -1), 2 * hw, lambda s: roof.under(s - hw, -hl) + .03, "-c"),
             Wall(sh, (hw, -hl), (0, 1), (1, 0), 2 * hl, top_side(1), "+a"),
             Wall(sh, (hw, hl), (-1, 0), (0, 1), 2 * hw, lambda s: roof.under(hw - s, hl) + .03, "+c"),
             Wall(sh, (-hw, hl), (0, -1), (-1, 0), 2 * hl, top_side(-1), "-a")]
    walls[0].gable = walls[2].gable = True
    ride = fall != 0
    info = dict(kind=kind, windows=0, doors=0, balconies=0)
    make = dict(chalet=_chalet, farmhouse=_farmhouse, stadel=_stadel, hut=_hut, barn=_barn)[kind]
    make(sh, walls, roof, hw, hl, up, r, seed, ride, info, icicle)
    return info


def _levels(walls, up, most, least=2.35, want=2.65):
    """Top of the stone foot and the storeys above it: the foot shows `most` metres at the low corner, the house is dug in at the high one."""
    G = np.concatenate([w.G[0] for w in walls])
    base = float(np.clip(np.percentile(G, 12) + most, G.min() + .5, min(G.max() + .45, up - least)))
    n = max(1, round((up - base) / want))
    return base, (up - base) / n, n


def _course(up, base, storey, size=.40):
    """Log height, so that a whole number of logs makes a storey."""
    k = round(storey / size)
    return storey / k, k


def _windows(w, ys, size, r, gap=3.05, drop=.12, rim=.6):
    """Even rows of openings; those that would look into the snow or stick out of the roof are left out."""
    out = []
    gap += max(0, w.width - 13.5) * .36
    for y0, y1 in ys:
        n = max(1, int((w.width - 2 * rim + gap - size) / gap))
        for k in range(n):
            m = w.width / 2 + (k - (n - 1) / 2) * gap
            s0, s1 = m - size / 2, m + size / 2
            if r.random() > drop and y0 > w.snow(s0 - .6, s1 + .6, 3) + .30 and w.free(s0 - .5, s1 + .5, y0, y1, .1):
                h = (s0, s1, y0, y1, "window")
                w.holes.append(h)
                out.append(h)
    return out


def _braces(a, b, y):
    """Where the braces of a balcony stand against the wall: no window may open behind them."""
    n = max(2, round((b - a) / 2.0) + 1)
    return [(mix(a, b, k / (n - 1)) - .02, mix(a, b, k / (n - 1)) + .02, y - .9, y - .35) for k in range(n)]


def _entry(walls, floors, wide, high, r):
    """The place where a door fits best: the snow outside lies just under a floor."""
    best = None
    for w in walls:
        for y in floors:
            for s in np.arange(.9 + wide / 2, w.width - .9 - wide / 2, .4):
                a, b = s - wide / 2, s + wide / 2
                hi, lo = w.snow(a, b, 3), w.snow(a, b, 3, min)
                if not w.free(a - .3, b + .5, y, y + high) or hi > y + .02 or y - lo > 1.15:
                    continue
                cost = (y - lo) + abs(s - w.width / 2) * .04 + (hi - lo) * .5
                if best is None or cost < best[0]:
                    best = (cost, w, (a, b, y, y + high, "door"))
    return best and best[1:]


def _terrace(w, y, deep, r, least=3.0, clear=1.75):
    """The longest stretch of a wall where a balcony at height y hangs well clear of the snow."""
    S = np.arange(.35, w.width - .3, .25)
    ok = [w.snow(s, s, 3) < y - clear and w.top(s) > y + 2.15 for s in S]
    best, a = None, None
    for s, k in zip([*S, w.width], [*ok, False]):
        if k and a is None:
            a = s
        if not k and a is not None:
            if s - .25 - a >= least and (best is None or s - .25 - a > best[1] - best[0]):
                best = (a, s - .25)
            a = None
    return best


def _foot(sh, walls, base, r, tint, deep=.0):
    sheet, run = sh.g.chart(), 0.0
    for w in walls:
        stone_wall(w, (0, w.width), base, tint, r, sheet, [h for h in w.holes if h[2] < base - .3], run=run, deep=deep)
        run += w.width


def _purlins(hw):
    return (-hw, -hw / 2, 0, hw / 2, hw)


def _chalet(sh, walls, roof, hw, hl, up, r, seed, ride, info, ice):
    wood = WOODS[("dark", "brown", "umber")[seed % 3]]
    trim, paint = WOODS["honey"] if seed % 3 != 1 else (.78, .56, .38), PAINT[seed % 4]
    frame = (.95, .92, .86) if seed % 2 else (.95, .72, .50)
    base, storey, n = _levels(walls, up, 1.5)
    h, k = _course(up, base, storey, .48 if hl > 9 else .40)  # big house, big logs
    floors = [base + i * storey for i in range(n)]
    if roof.ridge - up > 2.9:
        floors.append(up + .1)
    # the balcony hangs on the side that looks down the hill, one floor up
    spots = []
    for y in floors:
        y = base + round((y - base) / h) * h
        for w in walls:
            t = _terrace(w, y, 1.25, r)
            if t and y > base - .1:
                spots.append(((t[1] - t[0]) * (1.6 if w.gable else 1) - abs(y - w.snow(*t, 3, min) - 2.7) * 1.1, w, y, t))
    spots.sort(key=lambda q: -q[0])
    bal = spots[:1]
    for _, w, y, (a, b) in bal:
        m = (a + b) / 2
        a, b = (max(a, m - 3.6), min(b, m + 3.6)) if b - a > 7.2 else (a, b)
        bal[0] = (0, w, y, (a, b))
        up0 = lambda q: y + round(q / h) * h
        w.block += _braces(a, b, y)
        w.holes.append((m - .48, m + .48, y, up0(2.05), "balcony"))
        for d in (-1, 1):
            c = m + d * min(1.75, (b - a) / 2 - .75)
            if abs(c - m) > 1.15 and w.free(c - .5, c + .5, up0(.9), up0(2.05), .1):
                w.holes.append((c - .5, c + .5, up0(.9), up0(2.05), "window"))
    e = _entry(walls, floors, 1.0, round(2.05 / h) * h, r)
    if e:
        e[0].holes.append(e[1])
    else:
        e = _entry(walls, [base - 2.15], .98, 2.0, r)  # else the cellar door in the stone
        if e:
            e[0].holes.append(e[1])
    for w in walls:
        shift = 0 if w.gable else .5
        rows = []
        for y in floors:
            i = round((y + .92 - base) / h + shift)
            rows.append((base + (i - shift) * h, base + (i - shift + 3) * h))
        _windows(w, rows, 1.08, r)
        _windows(w, [(base - 1.35, base - .55)], .72, r, 3.0, .1)
    for w in walls:
        log_wall(w, base, h, 0 if w.gable else .5, wood, r)
    _foot(sh, walls, base, r, (1, .98, .97))
    _fit(walls, base, r, seed, frame, paint, info)
    for _, w, y, (a, b) in bal:
        balcony(w, a, b, y, 1.25, mul(trim, .95), trim, seed, base=.05)
        info["balconies"] += 1
    _pile(walls, base, r)
    roof.snow(seed, ride, None if ride else (1 if seed % 2 else -1))
    roof.wood(hw, hl, wood, trim, seed, _purlins(hw))
    roof.drips(r, ice)
    if not ride:
        chimney(sh, roof, hw * .45, -hl * .4, seed, roof.ridge + .35)
    drift(sh, walls, seed)


def _fit(walls, base, r, seed, frame, paint, info, wood=(.80, .56, .38)):
    """Puts windows and doors into the holes."""
    for w in walls:
        for q, h in enumerate(w.holes):
            stone = h[3] < base + .05 if base is not None else False
            if h[4] == "window":
                info["windows"] += 1
                if stone:
                    window(w, h, r.random() < .4, mul(frame, .8), None, .19, .16, True, seed + q)
                else:
                    window(w, h, r.random() < .55, frame, paint if h[3] - h[2] > .95 else None, seed=seed + q)
            elif h[4] in ("door", "balcony"):
                info["doors"] += 1
                door(w, h, wood if h[4] == "door" else mul(frame, .85), frame, .20 if stone else .13, .16, seed=seed + q, steps=h[4] == "door", hung=h[4] == "door")


def _pile(walls, base, r, out=.0):
    """Firewood where a side wall has room for it and the snow lies low."""
    for w in sorted((w for w in walls if not w.gable), key=lambda w: abs(w.snow(1, w.width - 1) - base + .4)):
        for a in np.arange(.8, w.width - 3.2, .5):
            b = a + 2.4
            y = w.snow(a, b, 2)
            if y - w.snow(a, b, 2, min) < .7 and all(b + .5 < h[0] or a - .5 > h[1] or y + 1.35 < h[2] or h[3] < y - .2 for h in w.holes) and w.top(a) > y + 1.9:
                woodpile(w, a, b, y - .12, 1.15, base=.11 + (.05 * max(0, base - y)) * .5)
                w.pile = (a, b)
                return


def _farmhouse(sh, walls, roof, hw, hl, up, r, seed, ride, info, ice):
    wood, trim = WOODS[("brown", "silver", "dark")[seed % 3]], ((.86, .62, .42), (.62, .46, .36), (.90, .66, .44))[seed % 3]
    frame, paint = (.92, .88, .82), PAINT[(seed + 1) % 4]
    base, storey, n = _levels(walls, up, 2.75, 2.45, 2.7)
    floors = [base + i * storey for i in range(n)]
    if roof.ridge - up > 2.7:
        floors.append(up + .12)
    # the round cellar door goes where the foot stands highest out of the snow
    best = None
    for w in walls:
        for s in np.arange(1.9, w.width - 1.8, .4):
            hi, lo = w.snow(s - 1.1, s + 1.1, 3), w.snow(s - 1.1, s + 1.1, 3, min)
            room = base - hi
            if room > 2.35 and hi - lo < .9 and (best is None or room - (hi - lo) * 2 - abs(s - w.width / 2) * .15 > best[0]):
                best = (room - (hi - lo) * 2 - abs(s - w.width / 2) * .15, w, s, hi)
    arch = None
    if best:
        _, w, s, y = best
        high = min(2.55, base - y - .42)
        arch = (w, s, y)
        w.holes.append((*cellar_arch(w, s, 1.05, y, high, (1, .97, .92), mul(wood, 1.1), out=.13 + .05 * (base - y)), "arch"))
    spots = []
    for y in floors[:2]:
        for w in walls:
            t = _terrace(w, y, 1.15, r, 3.4)
            if t:
                spots.append((t[1] - t[0] + (0 if w.gable else 4) - max(0, y - w.snow(*t, 3, min) - 4.5) * 2, w, y, t))
    spots.sort(key=lambda q: -q[0])
    bal = spots[:1]
    for _, w, y, (a, b) in bal:
        m = (a + b) / 2
        if b - a > 9:
            a, b = m - 4.5, m + 4.5
            bal[0] = (0, w, y, (a, b))
        w.block += _braces(a, b, y)
        w.holes.append((m - .5, m + .5, y + .02, y + 2.05, "balcony"))
    e = _entry(walls, [f + .02 for f in floors], 1.05, 2.05, r)
    if e:
        e[0].holes.append(e[1])
    for w in walls:
        _windows(w, [(y + .92, y + 2.12) for y in floors[:2 if n > 1 else 1]], .95, r, 2.9, .15)
        for y in floors[2 if n > 1 else 1:]:
            _windows(w, [(y + 1.0, y + 1.72)], .62, r, 3.4, .35)
        _windows(w, [(base - 1.62, base - .72)], .66, r, 2.4, .1)
    loft = up - .10
    for w in walls:
        w.holes = [h for h in w.holes if not (w.gable and h[2] < loft < h[3])]
        sheet = board_wall(w, lambda s: base, (lambda s, w=w: min(w.top(s), loft)) if w.gable else w.top, wood, r)
        if w.gable:
            jetty(w, loft, mul(trim, .92), r, sheet)
    for w in walls:  # the sill beam and pointed board ends over the stone, a beam at every floor
        lift = lambda s, y: y > w.low(s) + .1
        for q, y in enumerate([base] + floors[1:]):
            if w.gable and y > loft - .3:
                continue
            a = [s for s in w.S if lift(s, y) and w.top(s) > y + .35]
            if not a:
                continue
            spans, s = [], a[0]
            for h in sorted(h for h in w.holes if h[2] - .1 < y < h[3] + .1):
                spans.append((s, h[0] - .14))
                s = h[1] + .14
            spans.append((s, a[-1]))
            for s0, s1 in spans:
                if s1 - s0 > .3:
                    x0, x1 = (s0 - .24 if s0 < .01 else s0), (s1 + .24 if s1 > w.width - .01 else s1)
                    sh.bar(w.p(x0, y + .02, .06), w.p(x1, y + .02, .06), .30 if q == 0 else .22, .27 if q == 0 else .19, "dark", mul(trim, .8), faces="tb" + ("r" if np.cross((0, 1, 0), w.along) @ w.out > 0 else "l"), ends=("s" if x0 < 0 else "") + ("e" if x1 > w.width else ""), seed=seed + q)
    for k in range(4):  # corner posts
        w = walls[k]
        y0 = max(base, w.low(0) - .3)
        if y0 < w.top(0) - .3:
            sh.bar(w.p(.0, y0, .0), w.p(.0, w.top(0) + .05, .0), .26, .26, "light", mul(trim, .85), up=w.out, faces="tblr", seed=seed + k)
    _foot(sh, walls, base, r, (1, .97, .92))
    _quoins(walls, base, r)
    _fit(walls, base, r, seed, frame, paint, info, mul(paint, 1.1))
    for _, w, y, (a, b) in bal:
        reach = (lambda s, o: roof.under(hw + o, 0) - .10) if not w.gable else None
        balcony(w, a, b, y, 1.05, mul(trim, .9), trim, seed, reach if reach and y > up - 3 else None, base=.05)
        info["balconies"] += 1
    if not ride and roof.ridge - up > 2.2:  # a cross gable breaks the long roof
        side = -1 if seed % 2 else 1
        w = walls[1 if side > 0 else 3]
        c = hl * (.25 if seed % 3 else -.2)
        s = (c + hl) if side > 0 else (hl - c)
        _gablet(sh, roof, w, s, side, c, hw, up, wood, trim, frame, r, seed, ice)
    _pile(walls, base, r)
    roof.snow(seed, ride, None)
    roof.wood(hw, hl, wood, trim, seed, _purlins(hw))
    roof.drips(r, ice)
    if not ride:
        chimney(sh, roof, -hw * .30, hl * .45, seed, roof.ridge + .45, .95, .8)
    drift(sh, walls, seed)


def _quoins(walls, base, r):
    """Dressed corner stones, long and short in turn."""
    for k, w in enumerate(walls):
        y, i = base - .02, 0
        v = walls[k - 1]  # its end is this wall's start
        while y > w.low(0) - .1 and i < 9:
            h = .48
            a, b = (.66, .36) if i % 2 else (.36, .66)
            o = .07 + .05 * (base - y + h / 2) + .035
            m = [(w, 0, a), (v, v.width, -b)]
            for q, s, d in m:
                p = [q.p(s, y - h, o, True), q.p(s + d, y - h, o), q.p(s + d, y - .02, o), q.p(s, y - .02, o, True)]
                w.sh.strip(p, "stone", (1, .98, .95), q.out, (i * .9, i * .9 + abs(d)), (.55, .72))
                w.sh.strip([q.p(s + d, y - h, o - .09), q.p(s + d, y - h, o), q.p(s + d, y - .02, o), q.p(s + d, y - .02, o - .09)], "stone", (.8, .78, .76), q.along * np.sign(d), (0, .1), (.55, .7))
            c = [w.p(0, y - .02, o, True), w.p(a, y - .02, o), w.p(a, y - .02, o - .1), v.p(v.width - b, y - .02, o - .1), v.p(v.width - b, y - .02, o)]
            w.sh.face(c, [(0, .32), (.1, .32), (.1, .33), (.05, .33), (0, .34)], (1, .98, .95), (0, 1, 0))
            y -= h
            i += 1


def _gablet(sh, roof, w, s, side, c, hw, up, wood, trim, frame, r, seed, ice):
    """A small gable that looks out of the long side of the roof."""
    wide = 1.75
    ridge = min(roof.ridge - .35, up + 2.75)
    a_in = (roof.ridge - ridge) / roof.slope  # where its ridge meets the big roof
    face = hw + .02
    edge = ridge - (wide + .55) * .72
    length = face + .95 - a_in + .7
    mid = side * (a_in - .7 + length / 2)
    q = sh.turned(mid, 0, c, 90 * side)
    small = Roof(q, wide + .55, length / 2, ridge, edge, .13)
    front = length / 2 - .95
    fw = Wall(q, (wide, front), (-1, 0), (0, 1), 2 * wide, lambda s_: small.under(wide - s_, front) + .02, "g")
    fw.gable = True
    y0 = up - .35
    h = (wide - .55, wide + .55, up + .55, up + 1.72, "window")
    fw.holes.append(h)
    fw.G[:] = -99
    board_wall(fw, lambda s_: y0, fw.top, wood, r)
    window(fw, h, True, frame, None, seed=seed)
    for d in (-1, 1):  # cheeks, down to the big roof's snow
        A = [(d * wide, y0, front), (d * wide, y0, front - 2.2), (d * wide, small.under(wide, 0) + .02, front - 2.2), (d * wide, small.under(wide, 0) + .02, front)]
        q.strip(A, "boards", mul(wood, .9), (d, 0, 0), (0, 2.2), (0, 1))
    small.snow(seed + 5, False, None, .36, 2.2)
    small.wood(wide, front, wood, trim, seed, (-wide, 0, wide), 1.7, False)
    small.drips(r, ice, .4, (roof.ridge + .5 - edge) / roof.slope - abs(mid))  # only where it stands clear of the big roof


def _stadel(sh, walls, roof, hw, hl, up, r, seed, ride, info, ice):
    """Raised off its stone foot on posts with stone discs, so that no mouse gets at the hay."""
    wood, trim = WOODS["umber" if seed % 2 else "dark"], (.62, .47, .36)
    G = np.concatenate([w.G[0] for w in walls])
    base = float(min(G.max() + .12, up - 3.3))
    legs = .92
    floor = base + legs
    storey = up - floor
    h, k = _course(up, floor, storey)
    # dark round doors and hatches; no glass
    gates = []
    for w in walls:
        if w.gable:
            m = w.width / 2
            hi = floor + round(2.0 / h) * h
            if w.snow(m - 1, m + 1) < floor + .3:
                w.holes.append((m - .75, m + .75, floor, hi, "gate"))
            y = floor + math.ceil((up - floor + .25) / h) * h
            if roof.ridge - up > 2.2:
                w.holes.append((m - .55, m + .55, y, y + round(1.1 / h) * h, "gate"))
    cellar = _entry(walls, [base - y for y in (2.2, 2.6, 3.0, 3.4)], 1.15, 1.95, r)
    if cellar:
        cellar[0].holes.append((*cellar[1][:4], "door"))
        door(cellar[0], cellar[1], mul(wood, 1.5), trim, .22, .14, 1, False, seed, hung=False)
        info["doors"] += 1
    for w in walls:
        log_wall(w, floor, h, 0 if w.gable else .5, wood, r)
    for w in walls:
        for q, hole in enumerate(h_ for h_ in w.holes if h_[4] == "gate"):
            info["doors"] += 1
            door(w, hole, mul(wood, 1.25), mul(trim, .9), .12, .12, 1, False, seed + q, steps=False)
        if not w.gable:  # a rack of slats under the eaves lets air to the hay
            a, b = w.width * .30, w.width * .70
            y = w.top(0) - .62
            for q in range(int((b - a) / .42)):
                sh.bar(w.p(a + q * .42, y - .75, .13), w.p(a + q * .42, y + .30, .13), .10, .07, "light", mul(trim, .95), up=w.out, faces="tlr", seed=q)
            for yy in (y - .55, y + .12):
                sh.bar(w.p(a - .1, yy, .11), w.p(b, yy, .11), .08, .09, "dark", mul(trim, .8), seed=seed)
    # floor over the posts: seen from below in the light that the snow throws back
    P = lambda a, y, c: (a, y, c)
    sh.strip([P(-hw - .05, floor, -hl - .05), P(-hw - .05, floor, hl + .05), P(hw + .05, floor, hl + .05), P(hw + .05, floor, -hl - .05)], "planks", (.72, .56, .45), (0, -1, 0), (0, 2 * hl), (0, 1))
    rows, cols = (-hw + .12, 0, hw - .12), np.linspace(-hl + .15, hl - .15, max(3, round(2 * hl / 3.2) + 1))
    for a in rows:
        sh.bar((a, floor - .13, -hl - .28), (a, floor - .13, hl + .28), .24, .24, "dark", mul(wood, 1.1), faces="blr", ends="se", seed=int(a * 3))
        for c in cols:
            _staddle(sh, a, c, base, legs - .25, r)
    _foot(sh, walls, base, r, (.97, .96, .98), 0)
    # the foot's top: trodden snow, a hand thick
    t = sh.g.chart()
    q = [(-hw - .02, -hl - .02), (-hw - .02, hl + .02), (hw + .02, hl + .02), (hw + .02, -hl - .02)]
    sh.face([(a, base + .07, c) for a, c in q], [((c + 9) / DRIFT, mix(*BAND["calm"], .5 + a / (2.1 * hw))) for a, c in q], SNOW, (0, 1, 0), (t, q))
    ring = [walls[i].p(0, base, 0) for i in range(4)]
    for i in range(4):
        a, b, w = ring[i], ring[(i + 1) % 4], walls[i]
        sh.strip([w.p(0, base + .0, .075, True), w.p(w.width, base + .0, .075, True), w.p(w.width, base + .07, .02, True), w.p(0, base + .07, .02, True)], "snow", SNOW, w.out + np.array([0, 1, 0]), (0, w.width), (.4, .46))
    # a ladder to the door that looks down the hill
    w = min((w for w in walls if w.gable), key=lambda w: w.snow(1, w.width - 1))
    m, lo = w.width / 2, w.snow(w.width / 2 - .5, w.width / 2 + .5, 3, min)
    if floor - lo > .5:
        n = int((floor - lo) / .32) + 1
        foot = .35 + (floor - lo) * .32
        for d in (-.27, .27):
            sh.bar(w.p(m + d, lo - .25, foot + .08), w.p(m + d, floor + .15, .10), .07, .09, "light", trim, up=w.along, faces="tblr", seed=3)
        for q in range(n):
            t_ = (q + .4) / n
            y = mix(lo, floor, t_)
            sh.bar(w.p(m - .30, y, mix(foot, .12, t_)), w.p(m + .30, y, mix(foot, .12, t_)), .05, .05, "light", trim, faces="tblr", seed=q)
    roof.snow(seed, ride, None)
    roof.wood(hw, hl, wood, trim, seed, _purlins(hw))
    roof.drips(r, ice, .4)
    drift(sh, walls, seed, tops=base)


def _staddle(sh, a, c, y, high, r, n=7):
    """A short tapered post under a round flat stone."""
    sh.pole((a, y - .05, c), (a, y + high - .12, c), .17, .12, 5, "light", (.62, .50, .42), seed=int(abs(a * 7 + c)))
    w = r.uniform(.36, .43)
    D = [(math.cos(q * 2 * math.pi / n + a), math.sin(q * 2 * math.pi / n + a)) for q in range(n)]
    ring = lambda k, yy: [np.array([a + x * w * k, y + high + yy, c + z * w * k]) for x, z in D]
    lo, mid, hi = ring(.80, -.13), ring(1.0, -.06), ring(.92, .02)
    v0 = BAND["stone"][0]
    for i in range(n):
        j = (i + 1) % n
        d = np.array([D[i][0] + D[j][0], 0, D[i][1] + D[j][1]])
        sh.strip([mid[i], mid[j], hi[j], hi[i]], "stone", (1, .98, .95), d, (i * .3, i * .3 + .3), (.3, .36))
    sh.face(lo, [(.5 + x * .05, v0 + .04 + z * .02) for x, z in D], (.72, .70, .68), (0, -1, 0))
    for i in range(n):
        j = (i + 1) % n
        d = np.array([D[i][0] + D[j][0], -1, D[i][1] + D[j][1]])
        sh.strip([lo[i], lo[j], mid[j], mid[i]], "stone", (.8, .78, .76), d, (i * .3, i * .3 + .3), (.26, .3))
    sh.face(hi, [(.5 + x * .05, v0 + .04 + z * .02) for x, z in D], (1, 1, 1), (0, 1, 0))


def _hut(sh, walls, roof, hw, hl, up, r, seed, ride, info, ice):
    """The rescue post: shingles, red and white shutters, a wind porch, and what the crew needs hanging on the wall."""
    wood, trim, red = (1.0, .96, .74), (.80, .58, .40), (.70, .10, .07)
    frame = (.97, .95, .90)
    base, storey, n = _levels(walls, up, 1.9, 2.45, 2.65)
    floors = [base + i * storey for i in range(n)]
    if roof.ridge - up > 2.6:
        floors.append(up + .15)
    e = _entry(walls, [f + .02 for f in floors] + [base - 2.1], 1.05, 2.05, r)
    if e:
        e[0].holes.append(e[1])
    for w in walls:
        _windows(w, [(y + .92, y + 2.06) for y in floors], 1.0, r, 3.3, .30)
        _windows(w, [(base - 1.4, base - .6)], .7, r, 3.0, .1)
    for w in walls:
        shingle_wall(w, lambda s: base, w.top, wood, r)
        for q, y in enumerate([base]):
            a = [s for s in w.S if y > w.low(s) + .1]
            if a:
                sh.bar(w.p(a[0] - (.10 if a[0] < .01 else 0), y, .05), w.p(a[-1] + (.10 if a[-1] > w.width - .01 else 0), y, .05), .20, .20, "dark", mul(trim, .8), faces="tblr", seed=seed)
        y0 = max(base, w.low(0) - .3)
        sh.bar(w.p(0, y0, 0), w.p(0, w.top(0) + .05, 0), .24, .24, "light", mul(red, 1.15), up=w.out, faces="tblr", seed=seed)
    _foot(sh, walls, base, r, (.98, .97, .98))
    for w in walls:
        for q, h in enumerate(w.holes):
            stone = h[3] < base + .05
            if h[4] == "window":
                info["windows"] += 1
                window(w, h, r.random() < .7, frame, None if stone else red, .19 if stone else .13, .14, True, seed + q)
                if not stone:  # the white cross pieces of the shutters
                    sw = (h[1] - h[0]) / 2 + .02
                    for k, d in ((h[0] - .12, -1), (h[1] + .12, 1)):
                        a, b = sorted((k + d * .03, k + d * (sw - .03)))
                        for lo, hi in ((h[2] + .02, h[3] - .02),):
                            sh.strip([w.p(a, lo, .155), w.p(a + .12, lo, .155), w.p(b, hi, .155), w.p(b - .12, hi, .155)] if d < 0 else [w.p(b - .12, lo, .155), w.p(b, lo, .155), w.p(a + .12, hi, .155), w.p(a, hi, .155)], "calm", (.96, .95, .92), w.out, (0, .1), (.3, .6))
            elif h[4] == "door":
                info["doors"] += 1
                door(w, h, red, frame, .20 if stone else .13, .14, seed=seed + q, hung=True)
    if e and not walls[walls.index(e[0])].gable or e and e[1][3] + 1.2 < e[0].top(e[1][0]):
        _canopy(e[0], e[1], wood, trim, r, seed, ice)
    _gear(walls, base, r, seed, red)
    # bell under the front gable and the weather mast behind it
    w = min((w for w in walls if w.gable), key=lambda w: w.snow(1, w.width - 1))
    m, y = w.width / 2, w.top(w.width / 2) - .95
    sh.bar(w.p(m, y + .28, 0), w.p(m, y + .28, .62), .08, .10, "dark", trim, ends="e")
    B = [(.05, .17), (.10, .13), (.12, -.02), (.185, -.13)]
    c = w.p(m, y, .46)
    for (r0, y0), (r1, y1) in zip(B[:-1], B[1:]):
        for k in range(7):
            a0, a1 = k * 2 * math.pi / 7, (k + 1) * 2 * math.pi / 7
            f = lambda rr, a, yy: c + np.array([math.cos(a) * rr, yy, math.sin(a) * rr])
            sh.strip([f(r1, a0, y1), f(r1, a1, y1), f(r0, a1, y0), f(r0, a0, y0)], "steel", (.85, .55, .20), f(1, (a0 + a1) / 2, 0) - c, (k * .1, k * .1 + .1), (.4, .5))
    if not ride:
        a, cc = -hw * .5, -hl + .8
        y0 = roof.y(a, cc)
        sh.pole((a, y0, cc), (a, roof.ridge + 1.7, cc), .045, .03, 5, "steel", (.75, .75, .78))
        for q, (dx, dz) in enumerate(((.38, 0), (-.19, .33), (-.19, -.33))):
            sh.bar((a, roof.ridge + 1.62, cc), (a + dx, roof.ridge + 1.62, cc + dz), .025, .025, "steel", (.2, .2, .22))
            sh.bar((a + dx, roof.ridge + 1.55, cc + dz), (a + dx, roof.ridge + 1.69, cc + dz), .12, .12, "steel", red, up=(1, 0, 0))
        chimney(sh, roof, hw * .42, hl * .15, seed, roof.ridge + .3, .7, .62)
    _pile(walls, base, r)
    roof.snow(seed, ride, None if ride else -1)
    roof.wood(hw, hl, wood, trim, seed, _purlins(hw))
    roof.drips(r, ice)
    drift(sh, walls, seed)


def _canopy(w, h, wood, trim, r, seed, ice):
    """A little gabled roof on two posts over the door."""
    sh = w.sh
    m = (h[0] + h[1]) / 2
    deep = 1.15
    c = w.p(m, 0, deep / 2 + .05)
    deg = math.degrees(math.atan2(w.n[0], w.n[1]))
    q = sh.turned(c[0], 0, c[2], deg)
    ridge = h[3] + 1.05
    small = Roof(q, 1.35, deep / 2 + .28, ridge, ridge - .92, .10)
    small.snow(seed + 9, False, None, .26, 1.0)
    small.wood(.95, deep / 2 - .1, wood, trim, seed, (-.95, 0, .95), 1.4, False)
    for d in (-1, 1):
        lo = q.gr(d * .95, deep / 2 - .1)
        q.bar((d * .95, lo - .4, deep / 2 - .1), (d * .95, small.under(.95, 0) - .25, deep / 2 - .1), .15, .15, "light", trim, up=(0, 0, 1), seed=seed)
        q.bar((d * .95, small.under(.95, 0) - 1.0, deep / 2 - .1), (d * .35, small.under(.35, 0) - .35, deep / 2 - .1), .10, .10, "light", trim, seed=seed)
    small.drips(r, ice, .4)


def _gear(walls, base, r, seed, red):
    """Rescue sled on the wall, skis in the snow beside it."""
    for w in sorted(walls, key=lambda w: w.gable):
        for s in np.arange(1.2, w.width - 1.2, .4):
            y = max(base + .55, w.snow(s - .5, s + .5) + .55)
            if w.free(s - .5, s + .5, y, y + 1.9, .85) and w.snow(s - 1, s + 1, 3) - w.snow(s - 1, s + 1, 3, min) < 1.0:
                sh = w.sh
                w.holes.append((s - .5, s + .5, y, y + 1.9, "gear"))
                for d in (-1, 1):  # runners with a curl, rungs across
                    P = [w.p(s + d * .26, y, .15), w.p(s + d * .26, y + 1.45, .15), w.p(s + d * .24, y + 1.75, .30)]
                    for a, b in zip(P[:-1], P[1:]):
                        sh.bar(a, b, .05, .07, "light", (1, .74, .46), up=w.along, seed=seed)
                for k in range(5):
                    yy = y + .16 + k * .28
                    sh.bar(w.p(s - .34, yy, .20), w.p(s + .34, yy, .20), .03, .15, "light", red if k in (1, 3) else (1, .78, .52), seed=k)
                x = s + .95 if s < w.width / 2 else s - .95
                g0 = w.snow(x, x, 2, min)
                if g0 < base + .3 or w.free(x - .3, x + .3, g0, g0 + 1.9, 0):
                    for d, t in ((-.07, (.10, .35, .75)), (.07, (.10, .35, .75))):
                        sh.bar(w.p(x + d, g0 - .15, .42), w.p(x + d * 1.4, g0 + 1.62, .20), .10, .03, "steel", t, up=w.out, faces="tblr")
                return


def _barn(sh, walls, roof, hw, hl, up, r, seed, ride, info, ice):
    """The long barn: heavy frame, upright boards, stone where it digs into the hill. Its floors step down bay by bay under one straight roof."""
    wood = WOODS[("brown", "silver", "dark", "umber")[seed % 4]]
    trim = ((.80, .58, .42), (.52, .40, .33), (.86, .62, .43), (.74, .53, .39))[seed % 4]
    n = max(3, round(2 * hl / 5.4))
    E = [-hl + 2 * hl * k / n for k in range(n + 1)]
    left, right = walls[3], walls[1]
    span = lambda w, k: (E[k] + hl, E[k + 1] + hl) if w is right else (hl - E[k + 1], hl - E[k])
    lv = []
    for k in range(n):
        hi = max(right.snow(*span(right, k), 1), left.snow(*span(left, k), 1))
        lo = min(right.snow(*span(right, k), 1, min), left.snow(*span(left, k), 1, min))
        for w, on in ((walls[0], k == 0), (walls[2], k == n - 1)):
            if on:
                hi, lo = max(hi, w.snow(0, w.width, 1)), min(lo, w.snow(0, w.width, 1, min))
        eave = roof.under(hw, E[k + 1])
        lv.append(float(min(hi + .30, lo + 3.3, eave - 2.3)))
    tall = lambda k: roof.under(hw, (E[k] + E[k + 1]) / 2) - lv[k]
    vert = "r"
    inside = lambda w: "tb" + ("r" if np.cross((0, 1, 0), w.along) @ w.out > 0 else "l")
    step = 2.5
    y_top = lambda w, a, b: min(w.top(a), w.top(b))
    big = 0
    for w in (right, left):  # openings, bay by bay
        for k in range(n):
            s0, s1 = span(w, k)
            m = (s0 + s1) / 2
            f = lv[k] + .12
            hi, lo = w.snow(m - 1.3, m + 1.3, 3), w.snow(m - 1.3, m + 1.3, 3, min)
            if big < 2 and hi < f + .05 and f - lo < 1.6 and tall(k) > 3.0 and (k + (w is left)) % 2 == 0:
                w.holes.append((m - 1.2, m + 1.2, f, f + 2.45, "gates"))
                big += 1
                continue
            for q in range(3):
                y = lv[k] + 1.0 + q * step
                if min(w.top(s0), w.top(s1)) < y + 1.35 or y < hi + .45:
                    continue
                if (k + 2 * q + seed) % 4 == 2:
                    if q:
                        w.holes.append((m - .62, m + .62, y - .35, y + 1.05, "hatch"))
                    continue
                if (k * 3 + q * 2 + seed + (w is left)) % 5 in (0, 3):
                    continue
                for d in ((-.95, .95) if (k + q) % 3 == 1 else (0,)):
                    w.holes.append((m + d - .42, m + d + .42, y, y + .95, "window"))
    for w, k in ((walls[0], 0), (walls[2], n - 1)):  # gables
        m, f = w.width / 2, lv[k] + .12
        hi, lo = w.snow(m - 1.6, m + 1.6, 3), w.snow(m - 1.6, m + 1.6, 3, min)
        y = f
        if hi < f + .05 and f - lo < 1.0 and w.top(m - 1.7) > f + 3.0:
            w.holes.append((m - 1.45, m + 1.45, f, f + 2.7, "gates"))
            y = f + 1.2
        elif f - hi > 2.6:  # a cellar big enough for a cart
            w.holes.append((*cellar_arch(w, m, 1.15, hi, min(2.5, f - hi - .55), (.98, .97, .98), mul(wood, 1.15), out=.13 + .05 * (f - hi)), "arch"))
        q = 0
        while q < 4:
            y0 = lv[k] + 1.0 + q * step
            for d in (-2.55, 2.55, 0):
                if (abs(d) < .1) != (q % 2 == 1):  # pairs below, a hatch in the middle above
                    continue
                if y0 > w.snow(m + d - .5, m + d + .5) + .45 and w.free(m + d - .5, m + d + .5, y0, y0 + 1.0, .3):
                    if d == 0:
                        if w.top(m) - y0 > 1.7:
                            w.holes.append((m - .7, m + .7, y0 - .30, y0 + 1.25, "hatch"))
                    elif w.top(m + d - .55) > y0 + 1.3 and w.top(m + d + .55) > y0 + 1.3:
                        w.holes.append((m + d - .42, m + d + .42, y0, y0 + .95, "window"))
            q += 1
    for w in walls:
        if w.gable:
            k = 0 if w is walls[0] else n - 1
            loft = roof.under(hw, E[0] if k == 0 else E[-1]) - .12
            w.holes = [h for h in w.holes if not h[2] - .1 < loft < h[3] + .1]
            sheet = board_wall(w, lambda s, k=k: lv[k], lambda s, w=w, loft=loft: min(w.top(s), loft), wood, r)
            jetty(w, loft, mul(trim, .9), r, sheet)
        else:
            lo = lambda s, w=w: lv[min(n - 1, max(0, next((k for k in range(n) if span(w, k)[0] <= s <= span(w, k)[1]), 0)))]
            # each bay is its own piece of wall, so that its foot is level
            sheet = sh.g.chart()
            for k in range(n):
                s0, s1 = span(w, k)
                part = Wall(sh, w.A + w.t * s0, w.t, w.n, s1 - s0, lambda s, s0=s0, w=w: w.top(s + s0), "bay")
                part.holes = [(h[0] - s0, h[1] - s0, *h[2:]) for h in w.holes if s0 < (h[0] + h[1]) / 2 < s1]
                board_wall(part, lambda s, k=k: lv[k], part.top, mul(wood, 1 + .06 * ((k + seed) % 2)), r)
    # stone, each bay to its own level
    sheet, run = sh.g.chart(), 0.0
    for w in walls:
        for k in ([0] if w is walls[0] else [n - 1] if w is walls[2] else range(n)):
            a, b = (0, w.width) if w.gable else span(w, k)
            stone_wall(w, (a, b), lv[k], (.98, .96, .97), r, sheet, [h for h in w.holes if h[2] < lv[k] - .3], run=run)
            for e, j in ((a, k + (1 if w is left else -1)), (b, k - (1 if w is left else -1))):  # the step down to the next bay
                if not w.gable and 0 <= j < n and lv[j] < lv[k] - .02:
                    y0, y1 = w.low(e) - .5, lv[k]
                    if y1 > y0:
                        o = lambda y: .07 + .05 * min(y1 - y, 5) + math.sin(e * 5.1 + y * 3.7 + w.width) * .035 * (y < y1 - .01)
                        sh.strip([w.p(e, y0, -.05), w.p(e, y0, o(y0) + .04), w.p(e, y1, o(y1) + .01), w.p(e, y1, -.05)], "stone", (.8, .78, .78), w.along * (-1 if e == a else 1), (0, .2), (.1, .1 + min(.8, (y1 - y0) / 2)))
        run += w.width + 1
    # frame
    for w in (right, left):
        for k in range(n + 1):
            s = (E[k] + hl) if w is right else (hl - E[k])
            f = min(lv[max(0, k - 1)], lv[min(n - 1, k)])
            f = max(f, w.low(s) - .3)
            if w.top(s) - f > .3:
                sh.bar(w.p(s, f - .02, .02), w.p(s, w.top(s) + .03, .02), .30, .30, "dark", trim, up=w.out, faces="tlr" if 0 < k < n else "tblr", seed=seed + k)
        for k in range(n):
            s0, s1 = span(w, k)
            for q in range(4):
                y = lv[k] + (.02 if q == 0 else .50 + q * step - .42)
                if y > min(w.top(s0), w.top(s1)) - .5 or y < w.snow(s0, s1, 1, min) - .1:
                    continue
                runs, s = [], s0 + .15
                for h in sorted(h for h in w.holes if h[2] - .12 < y < h[3] + .12 and s0 < h[0] < s1):
                    runs.append((s, h[0] - .13))
                    s = h[1] + .13
                runs.append((s, s1 - .15))
                for a, b in runs:
                    if b - a > .2:
                        sh.bar(w.p(a, y, .03), w.p(b, y, .03), .20, .28 if q == 0 else .20, "dark", mul(trim, .95), faces=inside(w), seed=seed + k + q)
                if q < 3 and k % 2 != seed % 2 and lv[k] + .5 + (q + 1) * step - .5 < y_top(w, s0, s1) and w.free(max(.6, s0 + .3), min(w.width - .6, s1 - .3), y + .2, y + step - .5, 0) and y + .4 > w.snow(s0, s1, 1):
                    for a, b in ((s0 + .15, s1 - .15), (s1 - .15, s0 + .15)):  # a cross where nothing opens
                        sh.bar(w.p(a, y + .12, .03), w.p(b, y + step - .52 if q else y + step + .02 - .12, .03), .15, .13, "dark", mul(trim, .9), up=w.out, faces="tlr", seed=k)
            # braces in the top corners of every other bay
            y = min(w.top(s0), w.top(s1))
            if tall(k) > 3 and k % 2 == seed % 2:
                for a, d in ((s0 + .15, 1), (s1 - .15, -1)):
                    if w.free(max(.6, min(a, a + d * 1.0)), min(w.width - .6, max(a, a + d * 1.0)), y - 1.3, y - .25, 0):
                        sh.bar(w.p(a, y - 1.35, .05), w.p(a + d * 1.05, y - .12, .05), .16, .14, "dark", mul(trim, .9), up=w.out, faces="tlr", seed=k)
        a, b = w.p(0, w.top(0) - .06, .05), w.p(w.width, w.top(w.width) - .06, .05)
        sh.bar(a, b, .22, .24, "dark", trim, faces=inside(w), seed=seed)
    for w, k in ((walls[0], 0), (walls[2], n - 1)):
        q = 0
        while q < 5:
            y = lv[k] + (.02 if q == 0 else .08 + q * step)
            half = min(w.width / 2, (w.top(w.width / 2) - y) / roof.slope)
            if half > .8 and y > w.snow(0, w.width, 1, min) and y < w.jut - .3:
                runs, s = [], w.width / 2 - half + (.15 if half >= w.width / 2 - .01 else .1)
                for h in sorted(h for h in w.holes if h[2] - .12 < y < h[3] + .12):
                    runs.append((s, h[0] - .13))
                    s = h[1] + .13
                runs.append((s, w.width - s if not runs else w.width / 2 + half - .12))
                for a, b in runs:
                    if b - a > .2:
                        sh.bar(w.p(a, y, .03), w.p(b, y, .03), .20, .28 if q == 0 else .20, "dark", mul(trim, .95), faces=inside(w), seed=seed + q)
            q += 1
    for w in walls:
        for q, h in enumerate(w.holes):
            if h[4] == "window":
                info["windows"] += 1
                window(w, h, r.random() < .35, mul(trim, 1.25), None, .12, .08, True, seed + q)
            elif h[4] in ("gates", "hatch"):
                info["doors"] += 1
                door(w, h, mul(wood, 1.2) if h[4] == "hatch" else PAINT[seed % 4], mul(trim, 1.1), .14, .10, 2, False, seed + q, steps=h[4] == "gates")
    for w in walls:
        w.holes = [(*h[:4], "door") if h[4] in ("gates", "arch") else h for h in w.holes]
    roof.snow(seed, ride, None, step=3.6)
    roof.wood(hw, hl, wood, trim, seed, _purlins(hw), 2.4)
    roof.drips(r, ice, .5)
    drift(sh, walls, seed)
