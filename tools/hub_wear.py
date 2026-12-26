"""What people hang up and put down in the hut: jackets on hangers on a coat rail, scarves over a rail, ski helmets, boots. All modelled here.
hub_snug.py calls wear() for HutRoom and HutFine after the hut was made smaller: the old jackets, scarves and helmets leave, the new ones join the meshes
HutFineRight_* and HutFineNook_Soft, their far copies too. On the light map 'Fine' they take free places; nothing else moves there.
hub_flow.py calls boots() for HutFine: the pairs under the coat bench.
Axes as in the other hub scripts: x, y = Unity z, z = height."""
import math
import numpy as np, bpy, bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from hub_lib import V, rnd, nz, Part, sweep, tube, sheet, rbox, rect, circ, lathe
from hub_hq import to, win, finish, clamp, lerp
import hub_ware as W
BLACK = (.05, .05, .055)
RAIL = 7.36, 1.800, .0125, (-8.135, -7.005)      # coat rail: x, height, radius, from .. to
SHELF, BENCH = 2.151, .456
DENS = 125 / 2048      # light map: share of its width per metre


def ss(a, b, x):
    t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t)


def ratio(a, b): return tuple(x / y for x, y in zip(a, b))


def turn_over(P):
    P.f = [f[::-1] for f in P.f]; P.uv = [u[::-1] for u in P.uv]; return P


def grid(f, us, vs, wrap=False):
    """Surface over two lists of parameters, laid out flat in metres. P.ij keeps each face's (i, j). wrap: the last u is the first."""
    G = [[Vector(f(u, v)) for v in vs] for u in us]; n, m = len(vs), len(us); U = [[0.0] * n for _ in us]; Y = [[0.0] * n for _ in us]
    for j in range(n):
        for i in range(1, m): U[i][j] = U[i - 1][j] + (G[i][j] - G[i - 1][j]).length
        half = U[m - 1][j] / 2
        for i in range(m): U[i][j] -= half
    for i in range(m):
        for j in range(1, n): Y[i][j] = Y[i][j - 1] + (G[i][j] - G[i][j - 1]).length
    A = [sum(U[i]) / n for i in range(m)]; B = [sum(Y[i][j] for i in range(m)) / m for j in range(n)]
    P = Part([p for r in (G[:-1] if wrap else G) for p in r]); I = lambda i, j: (i % (m - 1) if wrap else i) * n + j; P.ij = []
    for i in range(m - 1):
        for j in range(n - 1):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; P.f.append([I(*a) for a in q]); P.uv.append([(A[a], B[b]) for a, b in q]); P.ij.append((i, j))
    return P


def facing(P, inside, only=None):
    """Turns a part so that most of it looks away from inside(position). only: the rows that decide."""
    s = 0
    for k, f in enumerate(P.f):
        if only is not None and P.ij[k][1] not in only: continue
        a, b, c = [Vector(P.v[i]) for i in f[:3]]; m = sum((Vector(P.v[i]) for i in f), Vector()) / len(f); s += (b - a).cross(c - a).dot(m - Vector(inside(m)))
    return turn_over(P) if s < 0 else P


def split(P):
    """The first row of a grid in triangles, always over the same corner: two cloths over each other then never cut into each other."""
    F, U, K = [], [], []
    for f, u, k in zip(P.f, P.uv, P.ij):
        if k[1] == 0 and len(f) == 4: t = f.index(min(f)); f = f[t:] + f[:t]; u = u[t:] + u[:t]; F += [f[:3], [f[0], f[2], f[3]]]; U += [u[:3], [u[0], u[2], u[3]]]; K += [k, k]
        else: F.append(f); U.append(u); K.append(k)
    P.f, P.uv, P.ij = F, U, K; return P


def paint(q, fn):
    """fn(face number) -> tint or None."""
    for k in range(len(q.f)):
        T = fn(k)
        if T: q.c[k] = [(c[0] * T[0], c[1] * T[1], c[2] * T[2], c[3]) for c in q.c[k]]
    return q


def hollow(q, fn):
    """fn(vertex) -> brightness: the dark of seams and folds."""
    q.c = [[(c[0] * fn(i), c[1] * fn(i), c[2] * fn(i), c[3]) for i, c in zip(f, cs)] for f, cs in zip(q.f, q.c)]; return q


# ---------------------------------------------------------------------------------------------------------------- jackets
def jacket(kind, T, seed, turn=90):
    """On a wooden hanger that hangs from the rail (origin: middle of the rail). x across the shoulders, y to the front.
    kind: 'down' quilted with a hood, 'shell' smooth with a yoke in a second colour and a stripe. T: main, yoke, stripe.
    turn: how far the hanger is turned about its hook; the hook itself always sits square on the rail."""
    down = kind == 'down'; o = rnd(f'jk{seed}').uniform(0, 30); out = []; add = out.append; nc = 8; long = .70 if down else .74; GL = .30 if down else .22; lining = (.13, .13, .15) if down else (.36, .33, .28)
    rows = [(k + q) / nc for k in range(nc) for q in (0, .30, .72)] + [1.0] if down else [0, .05, .11, .18, .27, .31, .40, .49, .58, .66, .74, .82, .90, .96, 1.0]

    def puff(v, n):
        t = v * n % 1.0 if v < .9999 else 0; return math.sin(math.pi * t ** .85) ** .6 if 0 < t < 1 else 0

    def at(f, v, r=0.0):
        """f: angle round the body, 0 front middle, pi the back; v: 0 shoulder .. 1 hem; r: outwards."""
        s, c = math.sin(f), math.cos(f); sx = math.copysign(abs(s) ** .82, s); cy = math.copysign(abs(c) ** .80, c); front = c > 0
        w = lerp(.150, .212, ss(0, .20, v)) * (1 - .05 * ss(.75, 1, v)); d = .013 + (.082 if front else .060) * ss(-.03, .24, v) ** .8 * (1 - .20 * ss(.6, 1, v)); x = w * sx; y = d * cy * (1 - ss(.042, .066, abs(x)) * (v < .01))      # front and back meet in a shoulder seam, round the neck they stand open
        y = math.copysign(max(abs(y), .054 * math.sqrt(max(0, 1 - (x / .060) ** 2)) * (1 - ss(0, .14, v))), c)
       
        top = -.112 - .60 * max(0, abs(x) - .055) - (.050 if front else .012) * max(0, 1 - (x / .062) ** 2); hem = -.105 - long + .010 * math.sin(2 * f + o) + .012 * max(0, c); z = lerp(top, hem, v); k = 0
        if down: k += .0165 * puff(v, nc) * ss(-.05, .22, min(f % (2 * math.pi) - warp(gap(v, 1)), 2 * math.pi - warp(gap(v, -1)) - f % (2 * math.pi))) * (1 + .45 * nz((f * 5.5, round(v * nc - .5), o), 1.0)) - .004 * (puff(v, nc) == 0) * abs(nz((f * 11, v * 9, o), 1.3))
        fold = ss(.10, .75, v); k += fold * ((.0085 if down else .0160) * math.sin(3 * f + o + 1.4 * v) + (.003 if down else .0050) * math.sin(5 * f - o + 2.1 * v)) + (0 if down else .007) * nz((f * 1.7, v * 4.5, o), 1.0)
        k *= min(1, v * 9); n = Vector((s, c * 1.25)).normalized(); return V(x + n.x * (k + r), y + n.y * (k + r), z)

    def gap(v, sg): return (.25 if sg > 0 else .29) + (.12 if sg > 0 else .24) * v + .05 * math.sin(4 * v + o + sg)      # it hangs open, one side a little more

    def warp(f): return f - .14 * math.sin(2 * f)      # columns closer together in front and behind, where the neck is

    def body(u, v, r=0.0): return at(warp(lerp(gap(v, 1), 2 * math.pi - gap(v, -1), u)), v, r)

    def yoke(v, a, b): return ratio(T[1], T[0]) if v < a else ratio(T[2], T[0]) if v < b else None

    def inner(u, v):      # the lining: inside the shell everywhere, at the edges right behind it
        a = body(u, v); b = body(u, v, -.008 if u in (0, 1) or v > .95 else -.026 if down else -.018); return V(a.x, a.y, a.z - .006 * (abs(a.x) > .068)) if v == 0 else V(b.x, a.y * .4, b.z) if a.y * b.y <= 0 or abs(b.y) < abs(a.y) * .4 else b
    axis = lambda p: (0, 0, p.z); N = 23; P = split(facing(grid(body, [i / N for i in range(N + 1)], rows), axis)); skin = BVHTree.FromPolygons(P.v, P.f); ij = P.ij; q = W.glaze(P, T[0], seed, GL, k=6, ang=100); nr = len(rows)
    if down: hollow(q, lambda i: .60 + .40 * puff(rows[i % nr], nc))
    else:
        paint(q, lambda k: yoke(rows[ij[k][1]], .265, .30)); hollow(q, lambda i: clamp(.90 + .24 * math.sin(3 * lerp(.3, 5.98, (i // nr) / N) + o + 1.4 * rows[i % nr]) * ss(.1, .75, rows[i % nr]), .72, 1.08))
    add(q); add(W.glaze(turn_over(split(facing(grid(inner, [i / N for i in range(N + 1)], [0, rows[1], rows[2], .2, .45, .75, .995]), axis))), lining, seed, .10, k=6, ang=100))
    top = [body(i / N, 0) for i in range(N + 1)]; run = []      # tape round the neck, over the edge of shell and lining
    for i, p in enumerate(top + [V(9, 0, 0)]):
        if abs(p.x) < .080: run.append(p)
        elif run: a, b = i - len(run) - 1, i; run = ([top[a].lerp(run[0], .6)] if a >= 0 else []) + run + ([top[b].lerp(run[-1], .6)] if b <= N else []); add(W.glaze(tube([p + V(0, 0, -.001) for p in run], .0064, 5.0, (True, True), up=(0, 0, 1)), tuple(c * .80 for c in T[0 if down else 1]), seed, GL, k=20, ang=80)); run = []
    ev = [0, .10, .2, .32, .45, .58, .7, .82, .92, .985]
    for u, sg in ((0, 1), (1, -1)):      # both edges of the front: a bound edge, the teeth of the zip on it
        e = [body(u, v, -.007) for v in ev]; add(W.glaze(tube(e, .0100, 6.0, (True, True), up=(0, 1, 0)), tuple(c * .80 for c in T[0]), seed, GL, k=20, ang=80))
        add(W.metal(sweep([p + V(-sg * .0105, .001, 0) for p in e], rect(.0060, .0042), up=(0, 1, 0), caps=(True, True)), (.62, .60, .55), seed, 'metal'))
        if sg > 0: p = e[-2] + V(-.012, .004, 0); add(W.metal(rbox(.010, .008, .014, .002).mv(p.x, p.y, p.z), (.75, .72, .66), 1, 'metal')); add(W.glaze(rbox(.007, .003, .034, .001).mv(p.x, p.y + .004, p.z - .026), T[2], 1, .3))
    add(W.glaze(tube([body(i / N, 1.0, -.005) for i in range(N + 1)], .0125, 5.0, (True, True), up=(0, 0, 1)), tuple(c * .78 for c in T[0]), seed, GL, k=20, ang=80))
    for sg in (-1, 1):
        g = .011 if down else .003; a, m, b = at(sg * .86, .60, g), at(sg * .98, .685, g + .001), at(sg * 1.10, .77, g); add(W.glaze(sweep([a, m, b], rect(.017, .007), up=(0, 1, 0), caps=(True, True)), tuple(c * .52 for c in (T[0] if down else T[1])), (seed, sg), .25, ang=40))      # pocket
        # sleeve: hangs from the end of the hanger, bends a little at the elbow, heavier at the cuff
        sw = .014 * math.sin(o + sg); m = 6; R_ = [(k + t) / m for k in range(m) for t in (0, .30, .72)] + [1.0] if down else [0, .06, .10, .14, .18, .23, .31, .36, .46, .54, .60, .66, .74, .83, .92, 1.0]; M_ = 8 if down else 9
        pt = W.path([V(sg * .078, .002, -.185), V(sg * .130, .003, -.214), V(sg * .187, .003, -.262), V(sg * (.227 + sw * .3), .004 + sw * .4, -.335), V(sg * (.236 + sw), .012 + sw, -.450), V(sg * (.230 + sw), .034 + sw * 1.2, -.580), V(sg * (.222 + sw), .046 + sw * 1.4, -.690)], len(R_))

        def ring(i, t):
            v = R_[i]; bend = math.exp(-((v - .56) / .13) ** 2); na, nb = lerp(.78, 1, ss(0, .20, v)), lerp(.42, 1, ss(-.02, .24, v)); r = []
            for j in range(M_):
                a = 2 * math.pi * j / M_
                if down: e = .95 + .17 * puff(v, m) + .06 * nz((a, round(v * m - .5), o + sg), 1.0)
                else: e = 1 + .09 * bend * math.sin(9 * v * math.pi + 1.5 * math.cos(a) + o) + .05 * nz((math.cos(a) * 1.3, v * 6, o + sg), 1.0)
                r.append((lerp(.066, .043, v ** .8) * e * na * math.cos(a), lerp(.050, .037, v ** .8) * e * nb * math.sin(a)))
            return r
        P = sweep(pt, ring, up=(sg, 0, 0), caps=(True, True))
        for i in range(len(R_) * M_):      # it grows out of the shoulder: close to it the sleeve lies in the body's own surface
            v = R_[i // M_]
            if v < .34:
                c, n_, _, _ = skin.find_nearest(P.v[i]); h = (P.v[i] - c).dot(n_); w = ss(.118, .172, abs(P.v[i].x) + .25 * max(0, -.20 - P.v[i].z))
                if h > -.004: P.v[i] = P.v[i] + n_ * (lerp(-.004, h, w) - h)
        q = W.glaze(P, T[0], (seed, sg, 1), GL, k=6, ang=100)
        if down: hollow(q, lambda i: .62 + .38 * puff(R_[min(i // M_, len(R_) - 1)], m))
        else: paint(q, lambda k: yoke(R_[min(k // M_, len(R_) - 1)], .30, .35))
        add(q); e, d = pt[-1], (pt[-1] - pt[-2]).normalized(); L = .034 if down else .022; sizes = (.0290, .0400, .0375, .0310, .0290, .0005); off = (-.014, -.004, L, L + .002, -.018, -.020); e1 = (V(sg, 0, 0) - d * d.x * sg).normalized(); e2 = d.cross(e1)
        c = facing(grid(lambda a, k: e + d * off[k] + (e1 * 1.10 * math.cos(a) + e2 * .95 * math.sin(a)) * sizes[k], [2 * math.pi * j / 9 for j in range(10)], range(6), wrap=True), lambda p: e + d * (p - e).dot(d))
        if down: add(to(c, 'knit', 'window', (seed, sg), ang=70, k=.6).tint(*[.22 + .45 * k for k in T[0]]))
        else: add(W.glaze(c, tuple(k * .80 for k in T[1]), (seed, sg), .2, k=20, ang=70)); add(W.glaze(rbox(.040, .005, .020, .0015).mv(e.x, e.y + .043, e.z - .002), BLACK, sg, .1))
    if down:      # the hood has fallen back and lies behind the neck, open to the top
        C = V(0, -.012, -.128); K_ = [((0, 0), (0, -.004)), ((.024, -.004), (.040, -.068)), ((.036, .016), (.078, -.128)), ((.036, .040), (.112, -.092)), ((.026, .054), (.104, -.014)), ((.012, .044), (.060, .008)), ((.004, .016), (.022, -.022)), ((0, 0), (0, -.004))]

        def hood(u, v):
            t = lerp(-2.62, 2.62, u); b = max(0, math.cos(t / 2.62 * math.pi / 2)) ** .8; p = W.path([V(lerp(p[0], r[0], b), lerp(p[1], r[1], b), 0) for p, r in K_], 12)[round(v * 11)]
            w = .008 * b * math.sin(5 * t + o) * math.sin(math.pi * v); a = -math.pi / 2 + t; return C + V((.060 + p.x + w) * math.cos(a), (.052 + p.x + w) * math.sin(a), p.y + .7 * w - .026 * (1 - b) ** 2)
        P = facing(grid(hood, [i / 17 for i in range(18)], [i / 11 for i in range(12)]), lambda p: C + V(p.x - C.x, p.y - C.y, 0).normalized() * .090 + V(0, 0, -.02)); ij2 = P.ij + [(0, 0)] * 2
        for i in (0, 17): k = [i * 12 + j for j in range(12)]; m = sum((P.v[j] for j in k), Vector()) / 12; n = sum((P.v[a].cross(P.v[b]) for a, b in zip(k, k[1:] + k[:1])), Vector()); k = k if n.dot(P.v[k[4]] - P.v[(k[4] + 12) if i == 0 else k[4] - 12]) > 0 else k[::-1]; P.f.append(k); P.uv.append([(2 + i + (P.v[j] - m).y, P.v[j].z) for j in k])      # closed at the throat
        q = W.glaze(P, T[0], (seed, 'h'), GL, k=6, ang=110)
        paint(q, lambda k: ratio(lining, T[0]) if ij2[k][1] > 7 else None); add(hollow(q, lambda i: (.62, .9, 1, 1, 1, 1, 1, 1, 1, .9, .7, .5)[i % 12]))
        for sg in (-1, 1):
            p = hood(.5 + .5 * sg, .45); add(W.glaze(tube([p + V(0, .006, 0), p + V(sg * .004, .016, -.03), p + V(sg * .002, .020, -.085)], .0022, 4.0), (.75, .72, .66), 1)); add(W.glaze(rbox(.010, .010, .016, .002).mv(p.x + sg * .002, p.y + .020, p.z - .09), BLACK, 1))
    else:      # stand-up collar, open at the throat
        def col(u, v):
            t = lerp(-2.45, 2.45, u); a = -math.pi / 2 + t; e = 1 + .10 * v + .22 * v * ss(1.7, 2.45, abs(t)); return V((.063 * e + (.026 if v == 0 else 0)) * math.cos(a), -.010 + .058 * e * math.sin(a), -.132 - .032 * ss(1.1, 2.2, abs(t)) + v * (.066 - .012 * ss(1.6, 2.45, abs(t))))
        add(W.glaze(sheet(col, 16, 2, .011), T[1], seed, .2, k=6, ang=75))
    # hanger: wire hook over the rail, waxed wood under the shoulders
    hx_, hy_ = .0168 * math.cos(math.radians(turn)), .0168 * math.sin(math.radians(turn)); add(W.metal(tube([V(hx_ * math.cos(a), hy_ * math.cos(a), .0168 * math.sin(a)) for a in [math.radians(x) for x in (-30, 10, 50, 90, 130, 170, 215, 255)]] + [V(0, 0, -.034), V(0, 0, -.108)], .0022, 5.0, (True, True), up=(-hy_, hx_, 0)), (.75, .74, .72), 1, 'metal'))
    add(W.wood(sweep([V(x, 0, -.127 - .66 * max(0, abs(x) - .03)) for x in (-.128, -.10, -.065, -.025, .025, .065, .10, .128)], lambda i, t: circ((.006, .009, .0105, .0105, .0105, .0105, .009, .006)[i], 5), up=(0, 1, 0), caps=(True, True)), 1.05, seed, .5)); return out


def coatrail():
    x, z, r, (y0, y1) = RAIL; wall = 7.655; out = [W.wood(sweep([V(x, y0 + (y1 - y0) * i / 4, z) for i in range(5)], circ(r, 10), caps=(True, True)), 1.12, 'cr', .55)]
    for y in (y0 + .012, y1 - .012):
        out.append(W.metal(rbox(.006, .034, .125, .002).mv(wall - .003, y, z), 1.1, y, 'iron')); out += [W.metal(lathe([(.0062, 0), (.0058, .0022), (.003, .0036), (0, .004)], 8.0).rot('Y', -90).mv(wall - .006, y, z + s), 1.6, 1, 'iron') for s in (-.050, .050)]
        out.append(W.metal(sweep([V(wall - .004, y, z), V(x + .05, y, z), V(x + .010, y, z)], rect(.014, .010), caps=(True, True)), 1.1, y, 'iron'))
        out.append(W.metal(sweep(W.path([V(wall - .004, y, z + .052), V(wall - .05, y, z + .046), V(x + .13, y, z + .022), V(x + .075, y, z + .004)], 7), rect(.010, .007), up=(0, 1, 0), caps=(True, True)), 1.1, y, 'iron'))
        out.append(W.metal(sweep([V(x, y + d, z) for d in (-.010, -.0095, .0095, .010)], lambda i, t: circ((.0150, .0178, .0178, .0150)[i], 12), caps=(True, True)), 1.1, y, 'iron'))
    return out


# ----------------------------------------------------------------------------------------------------------------- scarf
def scarf(reg, w, front, back, hx, hz, seed, T=1.0):
    """One woven strip over a rail (middle at the origin, along x; half its depth hx, half its height hz): one closed cloth with thickness,
    gathered on the rail, both ends hanging clear of each other, with a fringe."""
    o = rnd(f'sc{seed}').uniform(0, 20); g = .0085; n = 9; nu = 7; h = .0060
    top = [(hx + g, -hz), (hx + g, hz * .55), (hx * .62 + g * .5, hz + g), (0, hz + g * 1.25), (-hx * .62 - g * .5, hz + g), (-hx - g, hz * .55), (-hx - g, -hz)]
    path = [(hx + g, -hz - (front - hz) * (1 - k / n)) for k in range(n)] + top + [(-hx - g, -hz - (back - hz) * (k + 1) / n) for k in range(n)]; mid = n + 3; m = len(path); run = [0]
    for a, b in zip(path, path[1:]): run.append(run[-1] + math.hypot(a[0] - b[0], a[1] - b[1]))

    def at(i, k):
        d, z = path[k]; e = ss(-hz * .5, -.30, z); sg = 1 if k < mid else -1; u = 2 * i / nu - 1; x = u * w * lerp(.76, 1.0, e) / 2 + .010 * math.sin(4.5 * z + o + sg) * e
        wave = (1 + math.cos(u * math.pi * 1.55 + o + sg + 1.2 * z)) * lerp(.0045, .0085, e) + (1 + math.sin(5.5 * z + o * sg)) * .0045 * e
        on = clamp((abs(k - mid) - 1) / 2); return V(x, d + sg * wave * on, z + wave * .7 * (1 - on))
    C = [[at(i, k) for k in range(m)] for i in range(nu + 1)]; out2 = lambda k: V(0, path[k][0], 1.0 if abs(k - mid) < 3 else 0); N_ = [[None] * m for _ in range(nu + 1)]
    for i in range(nu + 1):
        for k in range(m):
            q = (C[min(i + 1, nu)][k] - C[max(i - 1, 0)][k]).cross(C[i][min(k + 1, m - 1)] - C[i][max(k - 1, 0)]).normalized(); N_[i][k] = q if q.dot(out2(k)) > 0 else -q
    P = Part([C[i][k] + N_[i][k] * s * h / 2 for s in (1, -1) for i in range(nu + 1) for k in range(m)]); I = lambda s, i, k: s * (nu + 1) * m + i * m + k; W_ = lambda i: (i / nu - .5) * w; size = {'nordic': .62, 'plaid': .72}[reg]; u0 = rnd(seed).uniform(.03, .97 - w / size); tex = []
    t = lambda i, k, s=0: win(reg, u0 + (i / nu * w + s) / size, clamp(1 - abs(run[k] - run[mid]) / size, .004, .996))

    def face(f, uv, tx, n):
        a, b, c = [P.v[j] for j in f[:3]]; r = (b - a).cross(c - a).dot(n) < 0; P.f.append(f[::-1] if r else f); P.uv.append(uv[::-1] if r else uv); tex.append(tx[::-1] if r else tx)
    for i in range(nu):
        for k in range(m - 1):
            q = [(i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1)]
            for s in (0, 1): face([I(s, *a) for a in q], [(W_(a) + s * 5, run[b]) for a, b in q], [t(*a) for a in q], N_[i][k] * (1 if s == 0 else -1))
    rim = [(i, 0) for i in range(nu)] + [(nu, k) for k in range(m - 1)] + [(i, m - 1) for i in range(nu, 0, -1)] + [(0, k) for k in range(m - 1, 0, -1)]; along = 0
    for (a, b), (c, d) in zip(rim, rim[1:] + rim[:1]):
        L = (C[a][b] - C[c][d]).length; inner = C[nu // 2][b] if a == c else C[a][1 if b == 0 else m - 2]; face([I(0, a, b), I(0, c, d), I(1, c, d), I(1, a, b)], [(10, along), (10, along + L), (10 + h, along + L), (10 + h, along)], [t(a, b), t(c, d), t(c, d, .004), t(a, b, .004)], (C[a][b] + C[c][d]) / 2 - inner); along += L
    q = to(P, reg, 'window', seed, ang=60); q.t = tex; q.tint(T, a=.12)
    F = Part(); R = rnd(f'fr{seed}'); K = 10
    for k, s in ((0, 1), (m - 1, -1)):
        d = (C[0][k] - C[0][1 if k == 0 else m - 2]).normalized()
        for j in range(K):
            x = (j + .5) / K * nu; i = min(int(x), nu - 1); p = C[i][k].lerp(C[i + 1][k], x - i) - d * .004; e = p + V(R.uniform(-.006, .006), R.uniform(0, .005) * s, 0) + d * R.uniform(.050, .062); r = w / K * .36; sz = (r * .9, r * .55, r * .95, r * .6)
            y = sweep([p, p.lerp(e, .22), p.lerp(e, .6), e], lambda i, t, sz=sz: circ(sz[i], 3), up=(1, 0, 0), caps=(False, True)); b = len(F.v); F.v += y.v; F.f += [[a + b for a in f] for f in y.f]; F.uv += [[(a[0] + j * .3 + (3 if s < 0 else 0), a[1]) for a in f] for f in y.uv]
    return [q, to(F, 'felt_red' if reg == 'nordic' else 'tweed', 'window', seed, ang=80).tint(.95, a=.05)]


# ---------------------------------------------------------------------------------------------------------------- helmets
HL, HW, HH, HM = .142, .113, .203, .082      # half its length and width, height, height of its widest line


def shell(t, h, r=0.0):
    """Point of the shell: angle t (270 degrees = forehead), height h, r outside of it."""
    s, c = math.sin(t), math.cos(t); k = (h - HM) / (HH - HM); p = max(0, 1 - k ** 2.35) ** .5 if k > 0 else 1 - .085 * min(1, (HM - h) / HM) ** 1.6
    x, y = HW * p * math.copysign(abs(c) ** .94, c), HL * p * math.copysign(abs(s) ** .94, s) * (1.03 if s > 0 else .97)
    n = V(x / HW ** 2, y / HL ** 2, max(0, k) ** 1.4 * 9).normalized(); spine = .0022 * math.exp(-(x / .026) ** 4) * ss(.13, .17, h) - .0028 * math.exp(-((abs(x) - .046) / .013) ** 2) * ss(.12, .155, h); return V(x, y, h) + n * (r + spine)


def brow(t):
    """Height of the shell's edge: high over the goggles, down in front of the ear, a notch over the ear pad, low at the neck."""
    f = abs(math.remainder(t - 1.5 * math.pi, 2 * math.pi)); return lerp(.086, .040, ss(.80, 1.25, f)) + .016 * math.exp(-((f - 1.75) / .28) ** 2) - .014 * ss(2.2, 2.9, f)


def helmet(T, T2=None, goggles=None, strap='over', seed=0, gloss=.55, reach=.004, turn=270):
    """Ski helmet as it stands on a shelf, looking to -y: shell with cut-in vents, rubber edge, dark liner, ear pads, chin strap with its buckle, goggles.
    strap: 'over' hangs over the shelf's edge, reach in front of the forehead, the helmet turned by turn (270: square to the edge); 'under' lies beside it. goggles: frame, lens, (cloth, tint) of the strap."""
    out = []; add = out.append; n, m = 28, 8; vs = [1 - (1 - j / m) ** 1.22 for j in range(m + 1)]; P = Part()
    for i in range(n):
        t = 2 * math.pi * (i + .5) / n; P.v += [shell(t, lerp(brow(t), HH, vs[j])) for j in range(m)]
    top = len(P.v); P.v.append(shell(1.5 * math.pi, HH)); I = lambda i, j: top if j == m else (i % n) * m + j; vent = {}
    for i in range(n):
        a = math.degrees(2 * math.pi * (i + 1) / n); f = abs((a - 270 + 180) % 360 - 180); b = 180 - f
        if 20 < f < 30: vent[i] = (4, 5)
        elif 45 < f < 56: vent[i] = (3, 4)
        elif 20 < b < 30: vent[i] = (3, 4)
        elif 45 < b < 56: vent[i] = (4, 5)

    def flat(i, j): t, v = 2 * math.pi * (i + .5) / n, vs[min(j, m)]; return (.5 * math.pi - t) * -.125 * (1 - .55 * v ** 1.6), v * .20
    kind = []
    for i in range(n):
        for j in range(m):
            if j in vent.get(i, ()): continue
            f = [I(i, j), I(i + 1, j), I(i + 1, j + 1), I(i, j + 1)]; u = [flat(i, j), flat(i + 1, j), flat(i + 1, j + 1), flat(i, j + 1)]
            if j == m - 1: f = f[:3]; u = u[:2] + [flat(i + .5, m)]
            P.f.append(f); P.uv.append(u); kind.append(1 if T2 and j < 2 else 0)
    for i, (a, b) in vent.items():      # each vent: a chamfer in the shell's colour, dark walls, a dark floor
        ring = [I(i, a), I(i + 1, a), I(i + 1, b), I(i + 1, b + 1), I(i, b + 1), I(i, b)]; c = sum((P.v[k] for k in ring), Vector()) / 6; N_ = V(c.x / HW ** 2, c.y / HL ** 2, 9 * clamp((c.z - HM) / .12)).normalized()
        uv = [flat(i, a), flat(i + 1, a), flat(i + 1, b), flat(i + 1, b + 1), flat(i, b + 1), flat(i, b)]; cu = (sum(p[0] for p in uv) / 6, sum(p[1] for p in uv) / 6); A = len(P.v); B = A + 6; w = lambda k, s: (lerp(cu[0], uv[k][0], s), lerp(cu[1], uv[k][1], s))
        P.v += [c.lerp(P.v[k], .74) - N_ * .0012 for k in ring] + [c.lerp(P.v[k], .62) - N_ * .0085 for k in ring]
        for q in range(6):
            r = (q + 1) % 6; P.f.append([ring[q], ring[r], A + r, A + q]); P.uv.append([uv[q], uv[r], w(r, .74), w(q, .74)]); kind.append(0); P.f.append([A + q, A + r, B + r, B + q]); P.uv.append([w(q, .74), w(r, .74), w(r, .5), w(q, .5)]); kind.append(2)
        P.f.append([B + q for q in range(6)]); P.uv.append([w(q, .5) for q in range(6)]); kind.append(2)
    facing(P, lambda p: (0, 0, .07)); add(paint(W.glaze(P, T, seed, gloss, k=80, ang=48), lambda k: None if kind[k] == 0 else ratio(T2 if kind[k] == 1 else BLACK, T)))
    ts = [2 * math.pi * (i + .5) / n for i in range(n + 1)]; edge = [(-.0040, .0050), (.0040, .0022), (.0032, -.0040), (-.0060, -.0045), (-.0150, .0200)]; big = lambda t: 1.5 if math.sin(t) < -.6 else 1
    P = grid(lambda t, k: shell(t, brow(t) + edge[k][1] * big(t), edge[k][0] * (big(t) if edge[k][0] > 0 else 1)), ts, range(5), wrap=True); add(W.glaze(facing(P, lambda p: V(p.x, p.y, p.z) - V(p.x, p.y, 0).normalized() * .004 + V(0, 0, .004), (0, 1)), BLACK, 1, .15, ang=70))      # rolled rubber edge, a small peak in front
    P = grid(lambda t, k: shell(t, brow(t) + (.004, .014, .055, .100)[k], (-.0085, -.017, -.020, -.026)[k]), ts[::2], range(4), wrap=True); add(W.glaze(turn_over(facing(P, lambda p: (0, 0, p.z))), (.10, .10, .11), 1, .05, ang=90)); add(W.glaze(turn_over(facing(lathe([(.092, .137), (.05, .160), (0, .166)], 10.0), lambda p: (0, 0, .1))), (.07, .07, .08), 1, .05, ang=90))
    for sg in (-1, 1):
        def pad(u, v):      # soft ear pads: the helmet stands on them
            a = 2 * math.pi * u; r = (.004, .70, 1.0, .92, .004)[v]; y = .012 + .043 * r * math.cos(a) * (1 + .10 * math.sin(a)); z = max(.0005, .0445 + (.050 if math.sin(a) > 0 else .046) * r * math.sin(a)); return V(sg * ((.108, .1060, .0975, .087, .085)[v] - .10 * max(0, .045 - z)), y, z)
        add(to(facing(grid(pad, [i / 9 for i in range(10)], range(5), wrap=True), lambda p: (sg * .094, .012, .044)), 'tweed', 'window', (seed, sg), ang=80, k=1).tint(.30, .31, .34, a=.05))
        for y in (-.018, .040): add(W.glaze(sweep(W.path([V(sg * .1035, y, .030), V(sg * .1030, lerp(y, .006, .55) - .006, .014), V(sg * .098, -.012, .004)], 3), rect(.0016, .012), up=(sg, 0, 0), caps=(True, True)), BLACK, 1, .1, ang=40))      # both branches of the strap
        z0 = .0030; A_ = math.radians(turn); e = (HL + reach + .0072 * abs(math.cos(A_)) + sg * .048 * math.cos(A_)) / math.sin(A_); s_ = .0008 * (seed * 2.1 + sg)
        if strap == 'over': p = [(.098, -.010, z0), (.088, -.055, z0), (.070, -.105, z0), (.052, e + .012, z0), (.049, e - .002, z0 - .001), (.048, e - .0062, -.010), (.046 + .005 * sg, e - .0080, -.050), (.040 + .010 * sg, e - .0068, -.096 if sg > 0 else -.120)]; p = [V(sg * a[0] + (s_ if k > 5 else 0), a[1], a[2]) for k, a in enumerate(p)]
        else: p = [V(sg * a, b, z0) for a, b in ((.098, -.010), (.118, -.040), (.124, -.085), (.100, -.130), (.055, -.158), (.016, -.166))]
        pp = W.path(p, 10); S = Part()
        for i, a in enumerate(pp):
            d = (pp[min(i + 1, 9)] - pp[max(i - 1, 0)]).normalized(); w = V(1, 0, 0) if strap == 'over' and i > 5 else d.cross(V(0, 0, 1)).normalized() * (sg if strap != 'over' else 1)
            if strap == 'over' and w.x < 0: w = -w
            w = (w - d * w.dot(d)).normalized(); k = w.cross(d).normalized(); S.v += [a + w * .0072 + k * .0009, a - w * .0072 + k * .0009, a - w * .0072 - k * .0009, a + w * .0072 - k * .0009]
        S.f.append([3, 2, 1, 0]); S.uv.append([(2, .002), (2.015, .002), (2.015, 0), (2, 0)])
        for i in range(9):
            for j in range(4): r = (j + 1) % 4; S.f.append([i * 4 + j, i * 4 + r, i * 4 + 4 + r, i * 4 + 4 + j]); S.uv.append([(i * .02, j * .016), (i * .02, j * .016 + .015), (i * .02 + .02, j * .016 + .015), (i * .02 + .02, j * .016)])
        facing(S, lambda q: min(((a + b) / 2 for a, b in zip(pp, pp[1:])), key=lambda c: (q - c).length)); add(W.glaze(S, (.09, .09, .10), 1, .1, ang=40))
        a = pp[-1]; d = (pp[-1] - pp[-2]).normalized(); B = rbox(.024 if sg > 0 else .019, .0085 if sg > 0 else .0066, .032 if sg > 0 else .026, .0025)      # the two halves of the buckle
        if strap == 'over': B.mv(a.x, a.y - .0005, a.z - .010)
        else: B.rot('X', 90).rot('Z', math.degrees(math.atan2(d.y, d.x)) + 90).mv(a.x, a.y, .0045)
        add(W.glaze(B, (.55, .10, .08) if sg > 0 else (.10, .10, .11), 1, .4, ang=40))
    p = shell(.5 * math.pi, .047); add(W.glaze(lathe([(.0165, 0), (.0175, .003), (.0165, .009), (.0120, .0105), (0, .0105)], 9.0).rot('X', -90).mv(p.x, p.y - .004, p.z), (.12, .12, .13), 1, .25, ang=40))      # the wheel at the neck that makes it fit
    if goggles:
        G1, G2, (cloth, tint) = goggles; hc, hh = .117, .0385; us = [-1 + 2 * i / 12 for i in range(13)]

        def lens(u, v, r):
            """u, v: place on the goggles, -1 .. 1; r: out from the shell, below 0 into it."""
            e = max(0, 1 - abs(u) ** 3) ** .42; t = math.radians(270 + 57 * u); z = hc + v * hh * (.34 + .66 * e) * (1 - .34 * math.exp(-(u / .15) ** 2) * (v < 0)); p = shell(t, hc); d = V(p.x / HW ** 2, p.y / HL ** 2, 0).normalized(); f = V(p.x, p.y, 0)
            q = shell(t, clamp(z, .088, .17)); return V(f.x, f.y, z) + d * (r if r > 0 else V(q.x, q.y, 0).dot(d) - f.dot(d) + r)
        rim = [(.80, .003), (.99, -.002), (1.0, .010), (1.03, .0170), (.92, .0215), (.83, .0180)]
        for s in (1, -1):
            for lo, hi, col, a, side in ((0, 3, BLACK, .05, 1), (2, 6, G1, .45, 0)):      # foam, frame; side: the row that looks up (below: down)
                P = grid(lambda u, k: lens(u, s * rim[k][0], rim[k][1]), us, range(lo, hi)); up = 0
                for q, (_, j) in zip(P.f, P.ij): up += (P.v[q[1]] - P.v[q[0]]).cross(P.v[q[2]] - P.v[q[0]]).z * s * (j == side)
                add(W.glaze(P if up > 0 else turn_over(P), col, seed, a, ang=60))
        P = grid(lambda u, v: lens(u, v, .005), us, (-.86, .86)); add(W.glaze(turn_over(facing(P, lambda p: (0, 0, p.z))), BLACK, 1, .05, ang=60))      # its inner side
        q = W.glaze(facing(grid(lambda u, v: lens(u, v, .0189 + .0075 * max(0, 1 - (v / .85) ** 2) ** .5 * (1 - abs(u) ** 4)), us, (-.85, -.45, 0, .45, .85)), lambda p: (0, 0, p.z)), G2, 2, .95, k=200, ang=90); add(hollow(q, lambda i: (.80, .92, 1.05, 1.18, 1.05)[i % 5]))
        for u in (-1, 1):      # both ends of the frame closed
            v = [lens(u, a, b) for a, b in rim[:-1] + [(.85, .0189)]] + [lens(u, -a, b) for a, b in [(.85, .0189)] + rim[-2::-1]]; P = Part(v, [list(range(len(v)))]); P.uv = [[(p.y, p.z) for p in v]]; n = sum((a.cross(b) for a, b in zip(v, v[1:] + v[:1])), Vector())
            add(W.glaze(P if n.dot(v[0] - lens(u * .8, .8, .003)) > 0 else turn_over(P), BLACK, 1, .3))
        for u in (-.95, .95): t = 270 + 57 * u; p = lens(u, -.06, .0095); add(W.glaze(rbox(.029, .026, .044, .004).rot('Z', t).mv(p.x, p.y, p.z), BLACK, 1, .3, ang=50))
        S = sheet(lambda u, v: shell(math.radians(-32 + 244 * u), hc - .017 + .034 * v + .004 * math.sin(math.pi * u), .0050), 13, 1, .0022); add(to(S, cloth, 'window', seed, ang=60).tint(*tint, a=.08)); p = shell(.5 * math.pi, hc + .004, .0060); add(W.glaze(rbox(.026, .006, .040, .002).mv(p.x, p.y, p.z), BLACK, 1, .3))
    return out


# ------------------------------------------------------------------------------------------------------------------ boots
# A left boot, toe towards -y, its outer side +x, sole on z = 0; the right one is its mirror image. Angles run round the leg: 0 in front, 180 behind.
AROUND = [0, 20, 40, 60, 82, 108, 138, 180, 222, 252, 278, 300, 320, 340, 360]


def table(rows, z):
    """Row of a table (first column z) at height z, in between straight."""
    if z <= rows[0][0]: return rows[0][1:]
    for a, b in zip(rows, rows[1:]):
        if z <= b[0]: return [lerp(p, q, (z - a[0]) / (b[0] - a[0])) for p, q in zip(a[1:], b[1:])]
    return rows[-1][1:]


def plan(deg, f, b, w, m, e, r=0.0):
    """Outline seen from above: f, b its front and back, w half its width, m where it is widest, e how round the front is (1 an ellipse, less: squarer); behind, the longer it is the squarer."""
    s, c = math.sin(math.radians(deg)), math.cos(math.radians(deg)); k = e if c > 0 else clamp(.96 * w / (b - m), .28, .9); x, y = math.copysign(abs(s) ** k, s) if abs(s) > 1e-6 else 0, abs(c) ** k if abs(c) > 1e-6 else 0
    return (w + r) * x, m - (m - f + r) * y if c > 0 else m + (b - m + r) * y


def only(P, keep):
    """Leaves out the faces nobody can see."""
    k = [i for i, q in enumerate(P.ij) if keep(*q)]; P.f, P.uv, P.ij = [[l[i] for i in k] for l in (P.f, P.uv, P.ij)]; return P


def used(P):
    """Without the points no face uses."""
    ix = {i: n for n, i in enumerate(sorted({i for f in P.f for i in f}))}; P.v = [P.v[i] for i in ix]; P.f = [[ix[i] for i in f] for f in P.f]; return P


def sole(side, top, T, a, arch=.010, lug=(-.096, .036)):
    """Thick sole: a flat block under toe and heel, the arch between them off the ground. side: half outline from the toe back; top: how high at y."""
    o = side + [(-x, y) for x, y in side[::-1]]; n = len(o); low = lambda y: arch if lug[0] + .012 < y < lug[1] - .010 else 0; mid = (side[0][1] + side[-1][1]) / 2
    def at(i, k):
        x, y = o[i % n]; s = V(-x, mid - y, 0).normalized(); d = (0, 0, .0028, .030)[k]; return V(x, y, (low(y), top(y) - .0028, top(y), top(y) + .0002)[k]) + V(s.x * d, s.y * d, 0)
    P = facing(grid(at, range(n + 1), range(4), wrap=True), lambda p: (0, clamp(p.y, side[0][1] + .03, side[-1][1] - .03), p.z), (0, 1)); return W.glaze(used(P), T, 1, a, k=60, ang=38)


def ribbon(hits, spec, caps=(True, True)):
    """A raised piece that lies on a surface. hits: (point, normal); spec: (half width, height) at each; its underside is sunk in, so it has none."""
    P = Part(); n = len(hits); L = 0
    for i, ((p, m), (w, h)) in enumerate(zip(hits, spec)):
        d = (hits[min(i + 1, n - 1)][0] - hits[max(i - 1, 0)][0]).normalized(); s = d.cross(m).normalized(); P.v += [p - s * w - m * .003, p - s * w * .86 + m * h, p + s * w * .86 + m * h, p + s * w - m * .003]
    P.ij = []
    for i in range(n - 1):
        l = (hits[i + 1][0] - hits[i][0]).length
        for j in range(3):
            v = (0, .006, .020, .026); P.f.append([i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4]); P.uv.append([(L, v[j]), (L, v[j + 1]), (L + l, v[j + 1]), (L + l, v[j])]); P.ij.append((i, j))
        L += l
    for i, on in ((0, caps[0]), (n - 1, caps[1])):
        if on: q = [i * 4 + j for j in range(4)]; P.f.append(q if i else q[::-1]); P.uv.append([(1 + i + .006 * (j in (1, 2)), .007 * j) for j in (range(4) if i else range(3, -1, -1))]); P.ij.append((i, 9))
    k = (n - 1) // 2; a, b, c = [P.v[i] for i in P.f[k * 3 + 1][:3]]
    return turn_over(P) if (b - a).cross(c - a).dot(hits[k][1]) < 0 else P


def cast(T, o, d, far=.3):
    """Where a surface is, seen from o in direction d, and which way it looks."""
    d = Vector(d).normalized(); p, n, _, _ = T.ray_cast(Vector(o) + d * far, -d); return p, (n * .5 + d * .5).normalized()


def solid(P): return BVHTree.FromPolygons(P.v, P.f)


FOOT = [(.0215, -.128, .106, .0440, -.045, .50), (.0310, -.138, .113, .0485, -.045, .54), (.053, -.135, .114, .0490, -.042, .60), (.0655, -.120, .113, .0470, -.036, .68), (.0735, -.094, .112, .0445, -.022, .78),
    (.091, -.065, .110, .0425, -.004, .88), (.113, -.043, .108, .0410, .015, .94), (.150, -.020, .104, .0410, .030, .94)]      # hard lower shell: z, front, back, half width, widest at, squareness of the toe
CUFF = [(.075, -.030, .1205, .0500, .044, .84), (.125, -.0350, .1090, .0505, .034, .86), (.200, -.0540, .0880, .0520, .010, .88), (.232, -.0610, .0790, .0525, .000, .88)]      # it leans forward


def skiboot(T, T2, seed=0, trim=(.80, .79, .76)):
    """Alpine ski boot: sole with toe and heel lugs, hard lower shell with an overlap, hinged cuff on two pivots, four buckles, power strap, liner with its tongue. T: shell, T2: cuff."""
    out = []; add = out.append; A = AROUND; n = len(A) - 1; side = lambda d: abs((d + 180) % 360 - 180)
    low = lambda d: table([(0, .122), (22, .120), (45, .106), (75, .083), (108, .079), (142, .094), (180, .100)], side(d))[0]; high = lambda d: table([(0, .196), (45, .198), (100, .205), (142, .222), (180, .228)], side(d))[0]
    cuff = lambda d, z, r=0.0: V(*plan(d, *table(CUFF, z), r), z)
    block = [(.0305, -.149), (.0380, -.1420), (.0385, -.099), (.0435, -.080), (.0450, -.045), (.0400, .010), (.0370, .034), (.0370, .115), (.0300, .122)]; add(sole(block, lambda y: .0235, BLACK, .30))

    real = {}

    def shell_(i, j):      # under the cuff it stays inside it
        z = FOOT[j][0]; x, y = plan(A[i], *FOOT[j][1:]); x -= .005 * clamp((-.03 - y) / .10); w = table([(b, a) for a, b in block], y)[0] - .0035; x = clamp(x, -w, w) if j == 0 else x; d = math.degrees(math.atan2(x, table(CUFF, z)[3] - y)); real[i, j] = d
        if z > low(d) - .014: q = cuff(d, max(z, .075), -.0040); k = min(1, math.hypot(q.x, q.y - table(CUFF, z)[3]) / max(1e-6, math.hypot(x, y - table(CUFF, z)[3]))); x *= k; y = lerp(table(CUFF, z)[3], y, k)
        return V(x, y, z)
    P = facing(grid(shell_, range(n + 1), range(len(FOOT)), wrap=True), lambda p: (0, clamp(p.y, -.08, .06), min(p.z, .045))); foot = solid(P); P = used(only(P, lambda i, j: FOOT[j][0] < max(low(real[i, j]), low(real[i + 1, j])) + (.016 if 28 < side((A[i] + A[i + 1]) / 2) < 100 else .004))); near = [low(math.degrees(math.atan2(p.x, .03 - p.y))) - p.z for p in P.v]
    add(hollow(W.glaze(P, T, seed, .55, k=80, ang=66), lambda i: .55 + .45 * ss(-.004, .016, near[i])))

    def wall(i, k):
        d = A[i]; a, b = low(d), high(d); z = (a + .006, a, b, b + .0006)[k]; return cuff(d, z, (-.0075, 0, 0, -.0120)[k])
    P = facing(grid(wall, range(n + 1), range(4), wrap=True), lambda p: (0, table(CUFF, p.z)[3], p.z), (1,)); leg = solid(P); add(W.glaze(used(only(P, lambda i, k: k != 2 or 90 < side((A[i] + A[i + 1]) / 2))), T2, seed + 1, .55, k=80, ang=66))
    # liner: soft, dark, its tongue stands up in front
    B = [0, 20, 40, 82, 138, 180, 222, 278, 320, 340, 360]; rise = lambda d: table([(0, .031), (20, .028), (40, .016), (82, .019), (180, .018)], side(d))[0]

    def sock(i, k):
        d = B[i]; h = high(d); z = (h - .008, h + rise(d) * .72, h + rise(d), h - .045)[k]; p = cuff(d, z, (-.0055, -.0055, -.0120, -.0200)[k]); return p + V(0, -.004 * (side(d) < 30) * (k in (1, 2)), 0)
    P = facing(grid(sock, range(len(B)), range(4), wrap=True), lambda p: (0, table(CUFF, p.z)[3], p.z), (0,)); m = len(B) - 1; P.f.append([i * 4 + 3 for i in range(m)]); P.uv.append([(3 + P.v[i * 4 + 3].x, P.v[i * 4 + 3].y) for i in range(m)]); a, b, c = [P.v[i] for i in P.f[-1][:3]]
    if (b - a).cross(c - a).z < 0: P.f[-1].reverse(); P.uv[-1].reverse()
    add(hollow(to(P, 'tweed', 'window', seed, ang=75, k=1).tint(.42, .43, .47, a=.05), lambda i: (.6, 1.1, 1.2, .30)[i % 4]))
    # power strap round the front, over the edge of the cuff
    S = [-112, -80, -46, -19, 0, 19, 46, 80, 112]; mid = lambda d: high(d) + .001

    def belt(i, k): d = S[i]; e = i in (0, 8); return cuff(d, mid(d) + (-.0135, -.0145, .0135, .0050)[k], (-.001, .0040 - .003 * e, .0040 - .003 * e, -.0120)[k])
    P = facing(grid(belt, range(len(S)), range(4)), lambda p: (0, table(CUFF, p.z)[3], p.z), (1,)); ij = P.ij + [(9, 9)] * 2
    for i in (0, 8): q = [i * 4 + k for k in range(4)]; P.f.append(q[::-1] if i else q); P.uv.append([(4 + i + .005 * (k in (0, 3)), .009 * k) for k in (range(3, -1, -1) if i else range(4))])
    add(paint(W.glaze(P, BLACK, 1, .16, ang=50), lambda f: ratio(trim, BLACK) if ij[f] in ((3, 1), (4, 1)) else None))
    # overlap of the shell along the instep
    over = [cast(foot, (.013, y, .05), (0, -.25 if y > -.10 else -.5, 1)) for y in (-.100, -.082, -.060, -.036)]; add(W.glaze(ribbon(over, [(.0030, .0026), (.0042, .0030), (.0045, .0030), (.0045, .0030)], (True, True)), tuple(c * .62 for c in T), seed, .5, k=80, ang=50))
    # buckles: ladder on the inner side, a bail across, the lever on the outer side
    for o, u, t in (((0, -.070, .040), (0, -.22, 1), foot), ((0, -.012, .064), (0, -.72, 1), foot), ((0, .030, .140), (0, -1, -.05), leg), ((0, .018, .171), (0, -1, -.05), leg)):
        u = Vector(u).normalized(); B_ = [(-62, .0062, .0020), (-44, .0072, .0068), (-24, .0030, .0052), (12, .0030, .0060), (17, .0078, .0072), (43, .0074, .0080), (68, .0040, .0036)]
        q = W.metal(ribbon([cast(t, o, u * math.cos(math.radians(a)) + V(math.sin(math.radians(a)), 0, 0)) for a, _, _ in B_], [b[1:] for b in B_]), (1.25, 1.25, 1.28), seed, 'metal', ang=45); add(paint(q, lambda f: (.42, .42, .44) if f < 3 else None))
    p, m = cast(leg, (0, .045, .101), (1, 0, 0)); add(paint(W.metal(lathe([(.0125, -.003), (.0112, .0036), (.0050, .0040), (0, .0026)], 8.0).rot('Y', 90).mv(p.x, p.y, p.z), (1.25, 1.25, 1.28), 1, 'metal', ang=40), lambda f: (.25, .25, .27) if f >= 16 else None))
    return out


def pairs():
    """Under the coat bench, toes to the room: two pairs of ski boots, one of soft snowboard boots."""
    o = []
    for k, (y, make) in enumerate(((-7.885, lambda: skiboot((.70, .085, .06), (.62, .07, .05), 1)), (-7.575, lambda: skiboot((.86, .84, .78), (.05, .19, .27), 4, (.98, .46, .10))), (-7.265, lambda: snowboot((.17, .20, .17), (.72, .50, .28), 7)))):
        for sg in (1, -1): o += [q.x(turned(7.464, y - sg * .0575, .1452, 270 + sg * (1.5 - k)) @ Matrix.Diagonal((sg, 1, 1, 1))) for q in make()]
    return o


SOFT = [(.020, -.138, .116, .0445, -.045, .66), (.044, -.142, .120, .0508, -.043, .69), (.074, -.116, .117, .0490, -.028, .80), (.090, -.084, .113, .0465, -.008, .88), (.113, -.055, .109, .0460, .014, .92),
    (.146, -.047, .106, .0500, .026, .90), (.190, -.052, .101, .0530, .022, .88), (.216, -.060, .101, .0560, .018, .88), (.232, -.058, .097, .0530, .018, .88), (.230, -.040, .080, .0370, .018, .90), (.165, -.020, .070, .0310, .022, .95)]


def snowboot(T, T2, seed=0):
    """Soft snowboard boot: rubber sole and toe cap, padded upper with a tongue between two lace stays, crossed laces with a bow, a loop behind. T: upper, T2: laces and trim."""
    out = []; add = out.append; A = [0, 25, 44, 64, 86, 110, 140, 180, 220, 250, 274, 296, 316, 335, 360]; n = len(A) - 1; side = lambda d: abs((d + 180) % 360 - 180); m = len(SOFT)
    rim = [(.0200, -.148), (.0375, -.137), (.0480, -.100), (.0500, -.050), (.0470, .005), (.0450, .040), (.0430, .090), (.0320, .115), (.0160, .124)]; add(sole(rim, lambda y: .0235 + .0035 * ss(-.09, -.14, y), (.50, .47, .40), .12, .005))

    def upper(i, j):
        z, *q = SOFT[j]; d = A[i]; r = -.0010 * (d % 360 == 0 and 3 <= j < 8); x, y = plan(d, *q, r); w = table([(b, a) for a, b in rim], y)[0] - .0035; x = clamp(x, -w, w) if j == 0 else x; return V(x - .006 * clamp((-.03 - y) / .10), y, z + .012 * (side(d) < 30) * (j in (7, 8, 9)) - .010 * ss(110, 180, side(d)) * (j == 4))
    P = facing(grid(upper, range(n + 1), range(m), wrap=True), lambda p: (0, clamp(p.y, -.08, .03), min(p.z, .05) if p.z < .1 else p.z), range(7)); skin = solid(P); P.f.append([i * m + m - 1 for i in range(n)]); P.uv.append([(3 + P.v[i * m + m - 1].x, P.v[i * m + m - 1].y) for i in range(n)]); P.ij.append((0, 99)); a, b, c = [P.v[i] for i in P.f[-1][:3]]
    if (b - a).cross(c - a).z < 0: P.f[-1].reverse(); P.uv[-1].reverse()
    ij = P.ij; mids = [side((A[i] + A[i + 1]) / 2) for i in range(n)]

    def part(f):
        i, j = ij[f]; d = mids[i]
        if j < 2 and d < 60 or j < 1: return ratio((.075, .075, .08), T)      # toe cap and rand
        if d < 20 and j < 8: return ratio((.10, .10, .11), T)      # tongue
        if j >= 7: return ratio((.42, .39, .34), T)      # lining
        if d > 120 and j < 4 or j == 6: return ratio(tuple(c * .55 for c in T), T)      # heel cup, padded collar
    add(hollow(paint(W.glaze(P, T, seed, .16, k=40, ang=80), part), lambda i: (.75, 1, .95, .92, .84, .95, 1.05, .95, 1, .7, .3)[i % m]))
    eyes = [(-.070, .045, 62), (-.047, .060, 54), (-.020, .085, 38), (0, .125, 12), (0, .152, 0), (0, .178, 0), (0, .204, 0)]      # rows of the lacing: from where in the boot, how steeply up

    def f(k, a): (y, z, up), q = eyes[int(k)], eyes[min(int(k) + 1, 6)]; t = k % 1; y, z, u, a = lerp(y, q[0], t), lerp(z, q[1], t), math.radians(lerp(up, q[2], t)), math.radians(a); return cast(skin, (0, y, z), (math.sin(a), -math.cos(a) * math.cos(u), math.cos(a) * math.sin(u)))
    for k in range(6):
        for sg in (-1, 1): add(W.glaze(ribbon([f(k, sg * 31), f(k + .5, 0), f(k + 1, -sg * 31)], [(.0027, .0042), (.0027, .0040 if sg > 0 else .0062), (.0027, .0042)]), T2, seed, .12, ang=60))
    p, _ = f(6, 0); p = p + V(0, -.004, 0)
    for sg in (-1, 1):
        add(W.glaze(tube(W.path([p, p + V(sg * .018, -.010, .006), p + V(sg * .036, -.009, -.006), p + V(sg * .026, -.008, -.018), p + V(0, -.002, -.002)], 6), .0021, 3.0, (False, False), up=(0, 1, 0)), T2, seed, .12, ang=130))
        add(W.glaze(tube(W.path([p, p + V(sg * .010, -.009, -.014), p + V(sg * .016, -.004, -.045)], 4), .0021, 3.0, (False, True), up=(0, 1, 0)), T2, seed, .12, ang=130))
    add(W.glaze(rbox(.012, .008, .008, .002).mv(p.x, p.y - .002, p.z - .004), T2, seed, .12, ang=60))
    return out


# ----------------------------------------------------------------------------------------------------- everything in its place
def place(qs, M): return [q.x(M) for q in qs]


def turned(x, y, z, a, tip=0): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.Rotation(math.radians(tip), 4, 'X')


def right():
    """Coat rail, jackets, scarf and helmets on the side of the bar and the boards."""
    x, z = RAIL[:2]; o = coatrail()      # a jacket's front is +y, a helmet's -y: turned so that they look to the given direction
    o += place(jacket('shell', ((.60, .105, .085), (.085, .13, .24), (.82, .78, .68)), 3, 90 - 51), turned(x, -7.870, z - .0019, 231 - 90, 1.5)); o += place(jacket('down', ((.86, .52, .09), (.86, .52, .09), (.16, .15, .15)), 8, 90 - 42), turned(x, -7.440, z - .0019, 222 - 90, -1.0))
    o += place(scarf('plaid', .150, .60, .47, RAIL[2], RAIL[2], 5), turned(x, -7.105, z, 90)); orange, blue, silver = (.98, .46, .10), (.16, .40, .74), (.62, .66, .72); dark = (.12, .12, .13)
    for k, (T, T2, g, y, a) in enumerate((((.86, .84, .78), None, (dark, orange, ('felt_red', (1, 1, 1))), -6.62, 172), ((.055, .20, .24), (.80, .76, .66), None, -6.18, 193), ((.66, .10, .075), None, ((.80, .78, .72), blue, ('tweed', (.5, .5, .55))), -5.02, 180), ((.13, .135, .15), (.86, .50, .09), (dark, silver, ('tweed', (1.5, .85, .2))), -3.10, 164))):
        o += place(helmet(T, T2, g, 'over', k, reach=.0108, turn=a + 90), turned(7.435, y, SHELF, a + 90))
    o += place(helmet((.86, .53, .10), (.10, .16, .28), (dark, blue, ('tweed', (.45, .45, .5))), 'under', 9), turned(7.462, -7.945, BENCH, 170 + 90)); return o


def nook():
    """The scarf on the drying rack beside the front door."""
    return place(scarf('nordic', .160, .52, .43, .027, .032, 9), turned(-3.795, -1.98, 1.42, 180))


# --------------------------------------------------------------------------------------------------- into the finished meshes
def pieces(me):
    import hub_snug; return hub_snug.pieces(me)


def drop(o, test):
    """Takes out the pieces whose middle test(x, y, z) names; the normals of the rest stay."""
    me = o.data; gone = set()
    for p in pieces(me):
        v = [me.vertices[i].co for i in p]; c = [(min(q[k] for q in v) + max(q[k] for q in v)) / 2 for k in range(3)]
        if test(*c): gone |= set(p)
    if not gone: return 0
    nor = [tuple(me.corner_normals[i].vector) for f in me.polygons if f.vertices[0] not in gone for i in f.loop_indices]; b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.verts[i] for i in gone], context='VERTS'); b.to_mesh(me); b.free(); me.normals_split_custom_set(nor); return len(gone)


def old(x, y, z):
    """The jackets, scarves and helmets that were there."""
    if 7.45 < x < 7.75 and -8.25 < y < -6.99 and .95 < z < 1.85: return True
    if 7.2 < x < 7.65 and -8.15 < y < -7.77 and .48 < z < .72: return True
    return 7.3 < x < 7.7 and 2.16 < z < 2.40 and min(abs(y - q) for q in (-6.62, -6.18, -5.02, -3.10)) < .135


SIZE = 2048


def fill(M, L, tris):
    """Marks the light map's texels that are in use."""
    for t in tris:
        a, b, c = [np.array(L[i].uv, float) * SIZE for i in t]; lo = np.maximum(np.floor(np.minimum(np.minimum(a, b), c)).astype(int), 0); hi = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int) + 1; S = M[lo[1]:hi[1], lo[0]:hi[0]]; d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-9 or max(hi - lo) <= 3: S[:] = True; continue
        x, y = np.meshgrid(np.arange(lo[0], lo[0] + S.shape[1]) + .5, np.arange(lo[1], lo[1] + S.shape[0]) + .5); u = ((x - a[0]) * (c[1] - a[1]) - (y - a[1]) * (c[0] - a[0])) / d; v = ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / d; k = 1.5 / math.sqrt(abs(d)); S[(u > -k) & (v > -k) & (u + v < 1 + k)] = True


def settle(obs, M):
    """Puts the islands of new meshes (light map uvs in metres) on free places of the map M."""
    todo = []; g = 4
    for o in obs:
        me = o.data; L = me.uv_layers['lm'].data; par = list(range(len(me.polygons))); seen = {}

        def top(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        for f in me.polygons:
            for i in f.loop_indices:
                k = (me.loops[i].vertex_index, round(L[i].uv[0], 5), round(L[i].uv[1], 5))
                if k in seen: par[top(f.index)] = top(seen[k])
                else: seen[k] = f.index
        isl = {}
        for f in me.polygons: isl.setdefault(top(f.index), []).extend(f.loop_indices)
        for l in isl.values(): q = np.array([L[i].uv for i in l], float); lo = q.min(0); todo.append((o, l, q - lo, (q.max(0) - lo) * DENS))
    todo.sort(key=lambda t: -max(t[3]))
    for o, l, q, s in todo:
        L = o.data.uv_layers['lm'].data
        for turn in (False, True):
            r = q[:, ::-1] if turn else q; w, h = [int(math.ceil(v * SIZE)) + 1 + 2 * g for v in (s[::-1] if turn else s)]; C = np.pad(M.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0))); free = C[h:, w:] - C[:-h, w:] - C[h:, :-w] + C[:-h, :-w] == 0
            if not free.any(): continue
            y, x = np.unravel_index(np.argmax(free), free.shape); M[y + g - 1:y + h - g + 1, x + g - 1:x + w - g + 1] = True
            for i, p in zip(l, r): L[i].uv = ((x + g + .5) / SIZE + p[0] * DENS, (y + g + .5) / SIZE + p[1] * DENS)
            break
        else: raise Exception(f'no room on the light map for {o.name} {s * SIZE}')
    print('[wear] light map:', len(todo), 'islands placed, filled now', round(float(M.mean()), 3))


def join(o, w):
    n = [tuple(l.vector) for l in o.data.corner_normals] + [tuple(l.vector) for l in w.data.corner_normals]; w.data.materials.clear(); w.data.materials.append(o.data.materials[0]); bpy.ops.object.select_all(action='DESELECT'); w.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); o.data.normals_split_custom_set(n)


def apart(o, test):
    """Cloth that lies in the same place as other cloth: where two faces look the same way and nearly touch, the one of the smaller piece goes under."""
    me = o.data; ps = sorted((p for p in pieces(me) if test(*(sum((me.vertices[i].co for i in p), Vector()) / len(p)))), key=len); own = {i: k for k, p in enumerate(ps) for i in p}; faces = [[f for f in me.polygons if own.get(f.vertices[0]) == k] for k in range(len(ps))]; total = 0; nor = [tuple(c.vector) for c in me.corner_normals]
    for _ in range(4):
        co = [v.co.copy() for v in me.vertices]; T = [BVHTree.FromPolygons(co, [list(f.vertices) for f in fs]) for fs in faces]; box = [[(min(co[i][j] for i in p), max(co[i][j] for i in p)) for j in range(3)] for p in ps]; move = {}
        for a in range(len(ps)):
            for f in faces[a]:
                for w in [f.center] + [f.center.lerp(co[i], .66) for i in f.vertices]:
                    for b in range(a + 1, len(ps)):
                        if any(w[j] < box[b][j][0] - .01 or w[j] > box[b][j][1] + .01 for j in range(3)): continue
                        h, m, _, d = T[b].find_nearest(w, .0035)
                        if h is not None and m.dot(f.normal) > .90:
                            for i in f.vertices: move[i] = m
        if not move: break
        for i, m in move.items(): me.vertices[i].co -= m * .004
        total += len(move)
    me.normals_split_custom_set(nor); return total


def wear(objs, f):
    if f == 'HutRoom': print('[wear] old chalk off the ledges:', drop(objs['HutRoom_Stone'], lambda x, y, z: 1.0 < z < 1.03 and -13.02 < y < -12.96 and 1 < abs(x) < 4.2)); print('[wear] scarves out of HutRoom_Soft:', drop(objs['HutRoom_Soft'], lambda x, y, z: 7.5 < x < 7.65 and -7.2 < y < -6.9 and 1.2 < z < 1.6 or -3.95 < x < -3.65 and -2.1 < y < -1.9 and 1 < z < 1.4)); return
    if f != 'HutFine': return
    for n in ('Stone', 'Soft'):
        for far in ('', '_Far'): print('[wear] out of', n + far, drop(objs[f'HutFineRight_{n}{far}'], old))
    print('[wear] cushions apart', [apart(objs['HutFineCorner_Soft' + far], lambda x, y, z: .5 < z < .72 and x < -4.4) for far in ('', '_Far')])
    coll = bpy.context.scene.collection; new = {}; by = {}
    for z, q in [('Right', q) for q in right()] + [('Nook', q) for q in nook()]: by.setdefault((z, q.sheet), []).append(q)
    for (z, sh), ps in by.items(): new[f'HutFine{z}_{sh[3:]}'] = finish('new_' + z + sh, ps, coll, bpy.data.materials.new('x'))
    bring(objs, new)


def bring(objs, new):
    """The new meshes get free places on the light map and join their objects, thinned out for the far copies."""
    coll = bpy.context.scene.collection; M = np.zeros((SIZE, SIZE), bool)
    for n, o in objs.items():
        if not n.endswith('_Far'): o.data.calc_loop_triangles(); fill(M, o.data.uv_layers['lm'].data, [tuple(t.loops) for t in o.data.loop_triangles])
    settle(list(new.values()), M)
    for n, w in new.items():
        w.data.calc_loop_triangles(); k = len(w.data.loop_triangles); fo = objs.get(n + '_Far')
        if fo:
            c = w.copy(); c.data = w.data.copy(); coll.objects.link(c); m = c.modifiers.new('d', 'DECIMATE'); m.ratio = .26; m.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(c.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); c.modifiers.clear(); c.data = me; me.calc_loop_triangles(); print('[wear]', n, k, 'far', len(me.loop_triangles)); join(fo, c)
        else: print('[wear]', n, k)
        join(objs[n], w)


def crisp(w, parts):
    """Normals weighted by the size of the faces: broad faces stay calm, narrow edges take the turn. Parts with normals of their own keep them."""
    m = w.modifiers.new('n', 'WEIGHTED_NORMAL'); m.mode = 'FACE_AREA'; m.weight = 50; m.keep_sharp = True; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(w.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); n = [tuple(c.vector) for c in me.corner_normals]
    k = 0
    for p in parts:
        for f in p.f:
            for i in f:
                if p.n: n[k] = tuple(p.n[i])
                k += 1
    w.modifiers.clear(); w.data.normals_split_custom_set(n); bpy.data.meshes.remove(me)


def boots(objs):
    """HutFine, in hut coordinates: the old boots under the coat bench leave, the new pairs come. hub_flow.py calls it."""
    for n in ('Stone', 'Soft'):
        for far in ('', '_Far'): print('[wear] old boots out of', n + far, drop(objs[f'HutFineRight_{n}{far}'], lambda x, y, z: 7.25 < x < 7.58 and -8.03 < y < -7.18 and .14 < z < .42))
    by = {}; new = {}
    for q in pairs(): by.setdefault(q.sheet, []).append(q)
    for sh, ps in by.items(): w = new[f'HutFineRight_{sh[3:]}'] = finish('new_boots' + sh, ps, bpy.context.scene.collection, bpy.data.materials.new('x')); crisp(w, ps)
    bring(objs, new)
