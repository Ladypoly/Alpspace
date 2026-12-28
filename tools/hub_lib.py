"""Alpspace hub: mesh builders. Everything is authored in Blender axes: x = Unity x, y = Unity z, z = Unity y (up).
Every builder returns a Part with metre UVs (u along the grain), so textures keep their real size and islands are clean."""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix, noise
from mathutils.geometry import tessellate_polygon

def V(*a): return Vector(a)
def rnd(seed): return random.Random(seed)
def nz(p, s=1.0, o=0.0): return noise.noise(Vector((p[0] * s + o, p[1] * s - o, p[2] * s + o * .7)))

class Part:
    """verts: list of Vector; faces: list of index lists (CCW seen from outside); uvs: per face list of (u,v)."""
    def __init__(s, v=None, f=None, uv=None):
        s.v = v or []; s.f = f or []; s.uv = uv or []; s.src = None      # src: exact 0..1 UVs per face for printed art
    def copy(s):
        q = Part([p.copy() for p in s.v], [list(f) for f in s.f], [list(u) for u in s.uv]); q.src = s.src and [list(u) for u in s.src]; return q
    def art(s, fn):
        s.src = [[fn(s.v[i]) for i in f] for f in s.f]; return s
    def closed(s):
        c = {}
        for f in s.f:
            for a, b in zip(f, f[1:] + f[:1]): c[(a, b)] = c.get((a, b), 0) + 1
        return all(n == 1 and c.get((b, a)) == 1 for (a, b), n in c.items())
    def volume(s):
        t = 0
        for f in s.f:
            for i in range(1, len(f) - 1): t += s.v[f[0]].dot(s.v[f[i]].cross(s.v[f[i + 1]]))
        return t / 6
    def x(s, m):
        flip = m.to_3x3().determinant() < 0
        s.v = [m @ p for p in s.v]
        if flip: s.f = [f[::-1] for f in s.f]; s.uv = [u[::-1] for u in s.uv]; s.src = s.src and [u[::-1] for u in s.src]
        return s
    def mv(s, x=0, y=0, z=0): return s.x(Matrix.Translation((x, y, z)))
    def rot(s, ax, deg, about=(0, 0, 0)):
        c = Matrix.Translation(about); return s.x(c @ Matrix.Rotation(math.radians(deg), 4, ax) @ c.inverted())
    def sc(s, x, y=None, z=None):
        y = x if y is None else y; z = x if z is None else z
        return s.x(Matrix.Diagonal((x, y, z, 1)))
    def fn(s, f): s.v = [Vector(f(p)) for p in s.v]; return s
    def __add__(s, o):
        n = len(s.v); q = Part(s.v + o.v, s.f + [[i + n for i in f] for f in o.f], s.uv + o.uv); q.src = s.src + o.src if s.src and o.src else None; return q
    def tris(s): return sum(len(f) - 2 for f in s.f)
    def boxuv(s, ang=None):
        """Box projection in metres; faces group by dominant axis, each connected group is its own island."""
        ax = []
        for f in s.f:
            n = Vector((0, 0, 0)); P = [s.v[i] for i in f]
            for i in range(len(P)): n += P[i].cross(P[(i + 1) % len(P)])
            a = [abs(n.x), abs(n.y), abs(n.z)]; k = a.index(max(a)); ax.append((k, n[k] >= 0))
        s.uv = []
        for f, (k, pos) in zip(s.f, ax):
            o = (k * 2 + pos) * 137.0
            if k == 0: s.uv.append([((s.v[i].y if pos else -s.v[i].y) + o, s.v[i].z) for i in f])
            elif k == 1: s.uv.append([((-s.v[i].x if pos else s.v[i].x) + o, s.v[i].z) for i in f])
            else: s.uv.append([(s.v[i].x + o, s.v[i].y if pos else -s.v[i].y) for i in f])
        return s

DET = [1.0]      # how round things are: 1 for the corner, less for what is seen from farther away
def smooth_path(pts, n):
    """Catmull-Rom through pts, n points."""
    n = max(4, round(n * (.35 + .65 * DET[0]))) if n >= 5 else n; P = [Vector(p) for p in pts]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; out = []; m = len(P) - 3
    for k in range(n):
        t = k / (n - 1) * m; i = min(int(t), m - 1); t -= i; a, b, c, d = P[i:i + 4]
        out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out

def sweep(pts, prof, up=(0, 0, 1), caps=(True, True), closed=False, capdepth=0.0, open_prof=False, twist=None):
    """Sweep a 2D profile (list of (side, up), counter-clockwise seen looking against the path) along pts.
    prof may be a function(i, t) -> profile. UV: u = length, v = perimeter."""
    pts = [Vector(p) for p in pts]; N = len(pts); pf = prof if callable(prof) else (lambda i, t: prof)
    rings = []; L = 0; ls = []
    upv = Vector(up)
    for i, p in enumerate(pts):
        if i: L += (p - pts[i - 1]).length
        ls.append(L)
        if closed: d = pts[(i + 1) % N] - pts[i - 1]
        else: d = pts[min(i + 1, N - 1)] - pts[max(i - 1, 0)]
        d.normalize(); u = upv - d * upv.dot(d)
        if u.length < 1e-3: u = Vector((1, 0, 0)) - d * d.x
        u.normalize(); r = d.cross(u); r.normalize()
        # joint widening so mitred corners keep their width
        k = 1.0
        if 0 < i < N - 1 or closed:
            a = (p - pts[i - 1]).normalized(); c = max(.5, a.dot(d)); k = 1 / c
        q = pf(i, i / (N - 1)); tw = twist(i / (N - 1)) if twist else 0
        ct, st = math.cos(tw), math.sin(tw)
        rings.append([p + r * ((a * ct - b * st) * (k if abs(a) > 0 else 1)) + u * (a * st + b * ct) for a, b in q])
    M = len(rings[0]); q0 = pf(N // 2, .5); per = [0]
    for j in range(M if not open_prof else M - 1):
        a, b = q0[j], q0[(j + 1) % M]; per.append(per[-1] + math.hypot(a[0] - b[0], a[1] - b[1]))
    P = Part([v for r in rings for v in r])
    J = M if not open_prof else M - 1
    for i in range(N if closed else N - 1):
        for j in range(J):
            a, b = i * M + j, i * M + (j + 1) % M; i2 = (i + 1) % N; c, d = i2 * M + (j + 1) % M, i2 * M + j
            u0 = ls[i]; u1 = ls[i + 1] if i + 1 < N else L + (pts[0] - pts[-1]).length
            P.f.append([a, d, c, b]); P.uv.append([(u0, per[j]), (u1, per[j]), (u1, per[j + 1]), (u0, per[j + 1])])
    if not closed and not open_prof:
        for e, on in ((0, caps[0]), (N - 1, caps[1])):
            if not on: continue
            q = pf(e, e / (N - 1)); idx = [e * M + j for j in range(M)]; uv = [(500 + e * 7 + a, b) for a, b in q]
            if e == 0: P.f.append(idx); P.uv.append(uv)
            else: P.f.append(idx[::-1]); P.uv.append([(-a + 1100, b) for a, b in uv][::-1])
    return P

def circ(r, n, sx=1, sz=1, ph=0): return [(r * sx * math.cos(2 * math.pi * (k + ph) / n), r * sz * math.sin(2 * math.pi * (k + ph) / n)) for k in range(n)]
def chamf(w, h, c):
    a, b = w / 2, h / 2
    return [(a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c), (-a + c, -b), (a - c, -b)]
def rect(w, h): a, b = w / 2, h / 2; return [(a, -b), (a, b), (-a, b), (-a, -b)]

def beam(a, b, w, h, ch=None, segs=3, wob=.008, seed=0, up=(0, 0, 1), bow=0, caps=(True, True)):
    """Hand-hewn squared timber: chamfered edges, slightly wavy faces, a gentle bow."""
    a, b = Vector(a), Vector(b); ch = min(w, h) * .14 if ch is None else ch; R = rnd(seed)
    pts = [a.lerp(b, k / segs) + Vector(up) * bow * math.sin(math.pi * k / segs) for k in range(segs + 1)]
    base = chamf(w, h, ch) if ch > 0 else rect(w, h)
    def pf(i, t):
        e = 0 if i in (0, segs) else 1
        return [(x + e * R.uniform(-wob, wob), y + e * R.uniform(-wob, wob)) for x, y in base]
    cache = {}
    return sweep(pts, lambda i, t: cache.setdefault(i, pf(i, t)), up, caps)

def log(a, b, r0, r1=None, n=8, segs=4, bow=.02, wob=.05, seed=0, up=(0, 0, 1), caps=(True, True)):
    """Round timber: taper, bow, oval and uneven section."""
    a, b = Vector(a), Vector(b); r1 = r0 if r1 is None else r1; R = rnd(seed); d = (b - a).normalized(); s = d.cross(Vector(up) if abs(d.dot(Vector(up))) < .9 else Vector((1, 0, 0))).normalized()
    A, B = R.uniform(-1, 1), R.uniform(-1, 1)
    pts = [a.lerp(b, k / segs) + (s * A + s.cross(d) * B) * bow * math.sin(math.pi * k / segs) for k in range(segs + 1)]
    cache = {}
    def pf(i, t):
        r = r0 + (r1 - r0) * t; return [(x * (1 + R.uniform(-wob, wob)), y * (1 + R.uniform(-wob, wob))) for x, y in circ(r, n, 1, .96)]
    return sweep(pts, lambda i, t: cache.setdefault(i, pf(i, t)), up, caps)

def tube(pts, r, n=5, caps=(True, True), up=(0, 0, 1), closed=False):
    n = int(n) if isinstance(n, float) else max(3, round(n * DET[0])) if n >= 4 else n; return sweep(pts, circ(r, n) if not callable(r) else (lambda i, t: circ(r(t), n)), up, caps, closed)

def lathe(prof, n=12, jitter=0, seed=0, arc=None, uvr=None):
    """Revolve (r, z) points, bottom outside to top (outside faces out). Flat bands get a planar disc island,
    steep ones a strip."""
    n = int(n) if isinstance(n, float) else max(5, round(n * DET[0])) if n >= 6 else n      # 8.0 means exactly eight sides
    R = rnd(seed); P = Part(); idx = []; full = arc is None; A0, A1 = arc or (0, 360); m = n if full else n + 1
    for k, (r, z) in enumerate(prof):
        if r < 1e-5: idx.append([len(P.v)] * m); P.v.append(Vector((0, 0, z))); continue
        row = []
        for j in range(m):
            t = math.radians(A0 + (A1 - A0) * j / n); q = r * (1 + (R.uniform(-jitter, jitter) if jitter else 0))
            row.append(len(P.v)); P.v.append(Vector((q * math.cos(t), q * math.sin(t), z)))
        idx.append(row)
    band = 0; pv = 0; kind0 = None; rm = 0
    kinds = []
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]): kinds.append('flat' if abs(z1 - z0) < abs(r1 - r0) * .8 else 'side')
    k = 0
    while k < len(kinds):
        e = k
        while e + 1 < len(kinds) and kinds[e + 1] == kinds[k] and (kinds[k] == 'side' or (prof[e + 2][0] - prof[e + 1][0]) * (prof[k + 1][0] - prof[k][0]) > 0): e += 1
        band += 1; o = band * 41.0; rm = max(p[0] for p in prof[k:e + 2]) if uvr is None else uvr; v = 0
        for s in range(k, e + 1):
            (r0, z0), (r1, z1) = prof[s], prof[s + 1]; dv = math.hypot(r1 - r0, z1 - z0)
            for j in range(n):
                a, b = idx[s][j], idx[s][(j + 1) % m]; c, d = idx[s + 1][(j + 1) % m], idx[s + 1][j]
                f = [a, b, c, d]
                if kinds[k] == 'flat':
                    sg = 1 if r1 < r0 else -1
                    uv = [(P.v[i].x + o, sg * P.v[i].y) for i in f]
                else:
                    w = math.radians(A1 - A0) * rm / n; uv = [(o + j * w, v), (o + (j + 1) * w, v), (o + (j + 1) * w, v + dv), (o + j * w, v + dv)]
                g = []; gu = []
                for i, q in zip(f, uv):
                    if i not in g: g.append(i); gu.append(q)
                if len(g) > 2: P.f.append(g); P.uv.append(gu)
            v += dv
        k = e + 1
    return P

def rbox(w, d, h, c=.02, seed=None, wob=0):
    """Box centred on x,y, standing on z=0, with chamfered edges and corners (44 triangles)."""
    P = Part(); X, Y, Z = w / 2, d / 2, h / 2; ix = {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                for ax in range(3):
                    q = [sx * (X - c), sy * (Y - c), sz * (Z - c)]; q[ax] = (sx * X, sy * Y, sz * Z)[ax]
                    ix[(sx, sy, sz, ax)] = len(P.v); P.v.append(Vector(q))
    def face(vs):
        n = Vector((0, 0, 0)); pts = [P.v[i] for i in vs]; ce = sum(pts, Vector()) / len(pts)
        for i in range(len(pts)): n += pts[i].cross(pts[(i + 1) % len(pts)])
        P.f.append(vs if n.dot(ce) > 0 else vs[::-1])
    S = (-1, 1)
    for ax in range(3):
        o = [a for a in range(3) if a != ax]
        for s in S:
            def k(a, b): t = [0, 0, 0]; t[ax] = s; t[o[0]] = a; t[o[1]] = b; return ix[(*t, ax)]
            face([k(-1, -1), k(1, -1), k(1, 1), k(-1, 1)])
    for ax in range(3):
        o = [a for a in range(3) if a != ax]
        for a in S:
            for b in S:
                def k(s, w): t = [0, 0, 0]; t[ax] = s; t[o[0]] = a; t[o[1]] = b; return ix[(*t, w)]
                face([k(-1, o[0]), k(1, o[0]), k(1, o[1]), k(-1, o[1])])
    for sx in S:
        for sy in S:
            for sz in S: face([ix[(sx, sy, sz, 0)], ix[(sx, sy, sz, 1)], ix[(sx, sy, sz, 2)]])
    if wob:
        R = rnd(seed or 0)
        for p in P.v: p += Vector((R.uniform(-wob, wob), R.uniform(-wob, wob), R.uniform(-wob, wob)))
    P.mv(0, 0, Z); return P.boxuv()

def bx(w, d, h):
    P = Part([V(sx * w / 2, sy * d / 2, z) for z in (0, h) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
             [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]); return P.boxuv()

def stone(w, d, h, seed=0, rough=.13, rows=3, n=8):
    """A rounded, uneven boulder standing on z=0."""
    R = rnd(seed); P = Part(); o = R.uniform(0, 90); prof = []
    for k in range(rows + 1):
        t = k / rows; prof.append((math.sin(math.pi * (.16 + .84 * t)) ** .55 if k < rows else 0, t))
    prof[0] = (.86, 0); rg = []
    for r, t in prof:
        if r == 0: rg.append([len(P.v)]); P.v.append(V(R.uniform(-.1, .1) * w, R.uniform(-.1, .1) * d, h)); continue
        row = []
        for j in range(n):
            a = 2 * math.pi * (j + .3 * k) / n; q = V(math.cos(a), math.sin(a), t); e = abs(q.x) ** 4 + abs(q.y) ** 4; q2 = 1 / e ** .25 * .55 + .45
            f = r * q2 * (1 + rough * 2.4 * nz((q.x, q.y, t * 1.7), 1.6, o)); row.append(len(P.v)); P.v.append(V(q.x * f * w / 2, q.y * f * d / 2, h * t * (1 + rough * nz(q, 1.3, o + 9))))
        rg.append(row)
    for a, b in zip(rg, rg[1:]):
        for j in range(n):
            if len(b) == 1: P.f.append([a[j], a[(j + 1) % n], b[0]])
            else: P.f.append([a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]])
    P.f.append(rg[0][::-1]); return P.boxuv()

def faceblock(w, h, d, seed=0, bul=.35):
    """Building stone seen from its front (front = -y): a chamfered, bulging face, open at the back (in the wall)."""
    R = rnd(seed); c = min(w, h) * .2; j = lambda s=1: R.uniform(-1, 1) * min(w, h) * .055 * s
    out = [(-w / 2 + c, -h / 2), (w / 2 - c, -h / 2), (w / 2, -h / 2 + c), (w / 2, h / 2 - c), (w / 2 - c, h / 2), (-w / 2 + c, h / 2), (-w / 2, h / 2 - c), (-w / 2, -h / 2 + c)]
    out = [(x + j(), z + j()) for x, z in out]; P = Part()
    for x, z in out: P.v.append(V(x, 0, z))
    for x, z in out: P.v.append(V(x * .8 + j(.6), -d * (1 - bul) + j(.5), z * .74 + j(.6)))
    P.v.append(V(j(2), -d, j(2)))
    for i in range(8):
        k = (i + 1) % 8; P.f.append([i, k, 8 + k, 8 + i]); P.f.append([8 + i, 8 + k, 16])
    u = R.uniform(0, 5)
    P.uv = [[(P.v[i].x * (1 + abs(P.v[i].y) * 0) * 1.12 + u, P.v[i].z * 1.12) for i in f] for f in P.f]
    # widen the rim so the sides get texels
    for f, uv in zip(P.f, P.uv):
        for k, i in enumerate(f):
            if i < 8: uv[k] = (P.v[i].x * 1.12 + math.copysign(d * .4, P.v[i].x) + u, P.v[i].z * 1.12 + math.copysign(d * .4, P.v[i].z))
    return P

def sheet(f, nu, nv, thick=0, closed_u=False, flip=False):
    """Grid surface f(u,v)->xyz with arc-length UVs; optional thickness gives a closed slab."""
    G = [[Vector(f(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
    U = [0]; Vv = [0]; mj, mi = nv // 2, nu // 2
    for i in range(nu): U.append(U[-1] + max((G[i + 1][j] - G[i][j]).length for j in (0, mj, nv)))
    for j in range(nv): Vv.append(Vv[-1] + max((G[i][j + 1] - G[i][j]).length for i in (0, mi, nu)))
    P = Part([G[i][j] for i in range(nu + 1) for j in range(nv + 1)]); I = lambda i, j: i * (nv + 1) + j
    for i in range(nu):
        for j in range(nv):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; q = q[::-1] if flip else q
            P.f.append([I(*a) for a in q]); P.uv.append([(U[a], Vv[b]) for a, b in q])
    if thick:
        n0 = len(P.v); nrm = [Vector((0, 0, 0)) for _ in P.v]
        for fc in P.f:
            n = (P.v[fc[1]] - P.v[fc[0]]).cross(P.v[fc[2]] - P.v[fc[0]]); n += (P.v[fc[2]] - P.v[fc[0]]).cross(P.v[fc[3]] - P.v[fc[0]])
            for i in fc: nrm[i] += n
        P.v += [p - n.normalized() * thick for p, n in zip(P.v, nrm)]
        fs = [(f[::-1], [(a + 300, b) for a, b in u][::-1]) for f, u in zip(P.f, P.uv)]
        for f, u in fs: P.f.append([i + n0 for i in f]); P.uv.append(u)
        rim = [I(i, 0) for i in range(nu)] + [I(nu, j) for j in range(nv)] + [I(i, nv) for i in range(nu, 0, -1)] + [I(0, j) for j in range(nv, 0, -1)]
        if flip: rim = rim[::-1]
        l = 0
        for a, b in zip(rim, rim[1:] + rim[:1]):
            s = (P.v[a] - P.v[b]).length; P.f.append([b, a, a + n0, b + n0]); P.uv.append([(l + s + 700, 0), (l + 700, 0), (l + 700, thick), (l + s + 700, thick)]); l += s
    return P

def cushion(w, d, h, seed=0, nu=5, nv=5, sag=.25, pinch=.5):
    """A stuffed cushion lying flat, pillow-shaped with pulled corners and an uneven, used top."""
    R = rnd(seed); o = R.uniform(0, 50)
    def s(u, v, top):
        a, b = 2 * u - 1, 2 * v - 1; e = max(abs(a), abs(b)); rim = (1 - a ** 4) * (1 - b ** 4)
        x, y = a * w / 2 * (1 - .07 * pinch * (1 - b * b)), b * d / 2 * (1 - .07 * pinch * (1 - a * a))
        z = (rim ** .45) * h / 2; z *= 1 + .35 * nz((a, b, top), 1.5, o)
        if top: z *= 1 - sag * math.exp(-3 * (a * a + b * b))
        return (x, y, z if top else -z * .85)
    A = sheet(lambda u, v: s(u, v, 1), nu, nv); B = sheet(lambda u, v: s(u, v, 0), nu, nv, flip=True); B.uv = [[(a + 60, b) for a, b in u] for u in B.uv]
    return (A + B).mv(0, 0, h * .42)

def dome(rx, ry, h, n=12, rings=3, seed=0, irr=.18, lip=.15, dx=0, dy=0, base=None):
    """A soft drift of snow: a flattened dome with a rounded, slightly undercut lip and an uneven outline."""
    R = rnd(seed); o = R.uniform(0, 60); P = Part([V(dx * rx, dy * ry, h * (1 + .1 * R.uniform(-1, 1)))]); rg = []
    for k in range(1, rings + 2):
        t = k / rings; row = []
        for j in range(n):
            a = 2 * math.pi * (j + .5 * (k % 2)) / n; q = 1 + irr * 2 * nz((math.cos(a), math.sin(a), 0), 1.2, o)
            if k <= rings: rr = t; z = h * max(0, 1 - t ** 2.4) ** .75 if t < 1 else 0; z = z if t < 1 else h * lip
            else: rr = 1 - lip * .35; z = -.03
            row.append(len(P.v)); P.v.append(V(math.cos(a) * rx * rr * q + dx * rx * (1 - rr), math.sin(a) * ry * rr * q + dy * ry * (1 - rr), z * (1 + .22 * nz((math.cos(a) * rr, math.sin(a) * rr, 1), 1.9, o))))
        rg.append(row)
    for j in range(n): P.f.append([0, rg[0][j], rg[0][(j + 1) % n]])
    for k in range(len(rg) - 1):
        a, b = rg[k], rg[k + 1]
        for j in range(n):
            # rows are offset half a step: stitch with triangles
            if k % 2 == 1: P.f.append([a[j], b[j], a[(j + 1) % n]]); P.f.append([a[(j + 1) % n], b[j], b[(j + 1) % n]])
            else: P.f.append([a[j], b[j], b[(j + 1) % n]]); P.f.append([a[j], b[(j + 1) % n], a[(j + 1) % n]])
    s = len(rg)
    def uv(i):
        p = P.v[i]
        if i < 1 + rings * n: return (p.x, p.y)
        rr = 1 - lip * .35; e = 1.2 * (h * lip + .03)   # the tucked-under lip unfolds outwards
        return (p.x / rr * (1.07 + e / rx), p.y / rr * (1.07 + e / ry))
    P.uv = [[uv(i) for i in f] for f in P.f]
    if base: P.fn(lambda p: V(p.x, p.y, p.z + base(p.x, p.y)))
    return P

def icicle(l, r, n=5, seed=0):
    R = rnd(seed); a, b = R.uniform(-.1, .1), R.uniform(-.1, .1)
    prof = [(r, .02), (r * .62, -l * .3), (r * .34, -l * .66), (0, -l)] if l > .5 else [(r, .02), (r * .55, -l * .42), (0, -l)]
    P = lathe([(q, z) for q, z in prof][::-1], n, .12, seed); return P.fn(lambda p: V(p.x + a * abs(p.z) * .2, p.y + b * abs(p.z) * .2, p.z))

# --- letters: our own chunky, chamfered block capitals (unit height 1; outline CCW, holes CW) -----------------------
_c = .16
GL = {
 'A': (.86, [(0, 0), (.27, 0), (.31, .2), (.55, .2), (.59, 0), (.86, 0), (.64, 1), (.22, 1)], [[(.36, .42), (.43, .76), (.50, .42)]]),
 'L': (.66, [(0, 0), (.66, 0), (.66, .27), (.28, .27), (.28, 1), (0, 1)], []),
 'P': (.76, [(0, 0), (.28, 0), (.28, .3), (.6, .3), (.76, .46), (.76, .84), (.6, 1), (0, 1)], [[(.28, .53), (.28, .77), (.5, .77), (.5, .53)]]),
 'S': (.74, [(0, 0), (.58, 0), (.74, .16), (.74, .46), (.6, .61), (.28, .61), (.28, .75), (.74, .75), (.7, 1), (.16, 1), (0, .84), (0, .53), (.14, .38), (.46, .38), (.46, .25), (0, .25)], []),
 'C': (.74, [(.16, 0), (.74, 0), (.70, .26), (.28, .26), (.28, .74), (.70, .74), (.74, 1), (.16, 1), (0, .84), (0, .16)], []),
 'E': (.68, [(0, 0), (.68, 0), (.64, .25), (.28, .25), (.28, .385), (.58, .385), (.58, .615), (.28, .615), (.28, .75), (.64, .75), (.68, 1), (0, 1)], []),
 'R': (.78, [(0, 0), (.28, 0), (.28, .28), (.36, .28), (.49, 0), (.8, 0), (.64, .33), (.77, .47), (.77, .84), (.61, 1), (0, 1)], [[(.28, .52), (.28, .77), (.5, .77), (.5, .52)]]),
 'T': (.74, [(.23, 0), (.51, 0), (.51, .74), (.74, .74), (.74, 1), (0, 1), (0, .74), (.23, .74)], []),
 'H': (.80, [(0, 0), (.28, 0), (.28, .37), (.52, .37), (.52, 0), (.80, 0), (.80, 1), (.52, 1), (.52, .63), (.28, .63), (.28, 1), (0, 1)], []),
 'O': (.78, [(.16, 0), (.62, 0), (.78, .16), (.78, .84), (.62, 1), (.16, 1), (0, .84), (0, .16)], [[(.28, .26), (.28, .74), (.5, .74), (.5, .26)]]),
 'I': (.28, [(0, 0), (.28, 0), (.28, 1), (0, 1)], []),
 'K': (.82, [(0, 0), (.28, 0), (.28, .33), (.35, .4), (.5, 0), (.82, 0), (.58, .56), (.8, 1), (.49, 1), (.33, .68), (.28, .63), (.28, 1), (0, 1)], []),
 'F': (.66, [(0, 0), (.28, 0), (.28, .35), (.58, .35), (.58, .6), (.28, .6), (.28, .75), (.62, .75), (.66, 1), (0, 1)], []),
 'N': (.80, [(0, 0), (.27, 0), (.27, .50), (.52, 0), (.80, 0), (.80, 1), (.53, 1), (.53, .50), (.28, 1), (0, 1)], []),
 'W': (1.12, [(.14, 0), (.44, 0), (.56, .42), (.68, 0), (.98, 0), (1.12, 1), (.84, 1), (.79, .46), (.67, .80), (.45, .80), (.33, .46), (.28, 1), (0, 1)], []),
 '1': (.50, [(.18, 0), (.46, 0), (.46, 1), (.24, 1), (0, .80), (.08, .60), (.18, .68)], []),
 '2': (.74, [(0, 0), (.74, 0), (.74, .25), (.36, .25), (.74, .54), (.74, .84), (.58, 1), (.04, 1), (0, .75), (.46, .75), (.46, .64), (0, .27)], []),
 '3': (.74, [(.04, 0), (.58, 0), (.74, .16), (.74, .42), (.65, .52), (.74, .62), (.74, .84), (.58, 1), (.04, 1), (0, .76), (.46, .76), (.46, .62), (.16, .62), (.16, .40), (.46, .40), (.46, .25), (0, .25)], []),
 '4': (.80, [(.42, 0), (.69, 0), (.69, .20), (.80, .20), (.80, .42), (.69, .42), (.69, 1), (.36, 1), (0, .40), (0, .20), (.42, .20)], [[(.25, .42), (.42, .70), (.42, .42)]]),
 '5': (.74, [(0, 0), (.58, 0), (.74, .16), (.74, .52), (.60, .66), (.28, .66), (.28, .76), (.70, .76), (.74, 1), (0, 1), (0, .44), (.46, .44), (.46, .25), (0, .25)], []),
 '6': (.76, [(.16, 0), (.60, 0), (.76, .16), (.76, .48), (.60, .64), (.28, .64), (.28, .75), (.66, .75), (.70, 1), (.16, 1), (0, .84), (0, .16)], [[(.28, .24), (.28, .42), (.49, .42), (.49, .24)]]),
 'D': (.78, [(0, 0), (.6, 0), (.78, .18), (.78, .82), (.6, 1), (0, 1)], [[(.28, .26), (.28, .74), (.5, .74), (.5, .26)]]),
}
def inset(poly, d):
    n = len(poly); out = []
    for i in range(n):
        a, b, c = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n]); e, f = (b - a).normalized(), (c - b).normalized()
        n1, n2 = Vector((-e.y, e.x)), Vector((-f.y, f.x)); m = n1 + n2; k = max(.45, 1 + n1.dot(n2)); out.append(tuple(b + m * (d / k)))
    return out
def text_width(s, sp=.1): return sum(GL[c][0] for c in s) + sp * (len(s) - 1)
def glyph(c): return GL[c]

def solid2d(loops, y0, y1, bevel=.02, back=False, front_only_uv=None):
    """Extrude 2D loops (outer CCW, holes CW, in x,z) from y1 (back) to y0 (front, facing -y) with a bevelled front.
    Returns (face Part, sides Part)."""
    F = Part(); S = Part()
    ins = [inset(l, bevel) if bevel else l for l in loops]
    pts = [V(x, z, 0) for l in ins for x, z in l]; tri = tessellate_polygon([[V(x, z, 0) for x, z in l] for l in ins])
    F.v = [V(p.x, y0, p.y) for p in pts]
    for t in tri:
        a, b, c = [pts[i] for i in t]; t = list(t) if (b - a).cross(c - a).z > 0 else list(t)[::-1]; F.f.append(t); F.uv.append([(pts[i].x, pts[i].y) for i in t])
    for l, i in zip(loops, ins):
        n = len(l); b = len(S.v); rows = [(i, y0)] + ([(l, y0 + bevel)] if bevel else []) + [(l, y1)]
        for q, y in rows: S.v += [V(x, y, z) for x, z in q]
        acc = 0
        for k in range(n):
            m = (k + 1) % n; w = math.dist(l[k], l[m]); vv = 0
            for r in range(len(rows) - 1):
                h = (bevel * 1.41 if r == 0 and bevel else y1 - y0 - bevel)
                S.f.append([b + r * n + m, b + r * n + k, b + (r + 1) * n + k, b + (r + 1) * n + m]); o = 80 + b
                S.uv.append([(o + acc + w, vv), (o + acc, vv), (o + acc, vv + h), (o + acc + w, vv + h)]); vv += h
            acc += w
    if back:
        p2 = [V(x, z, 0) for l in loops for x, z in l]; n0 = len(S.v); S.v += [V(p.x, y1, p.y) for p in p2]
        for t in tessellate_polygon([[V(x, z, 0) for x, z in l] for l in loops]):
            a, b, c = [p2[i] for i in t]; t = list(t) if (b - a).cross(c - a).z < 0 else list(t)[::-1]; S.f.append([i + n0 for i in t]); S.uv.append([(-p2[i].x - 40, p2[i].y) for i in t])
    return F, S

def word(s, h, depth, bevel=.02, sp=.1, shear=.0, fn=None, back=False):
    """A word centred on x=0, baseline z=0, front facing -y. fn(x,z)->(x,z) bends the outline (height units)."""
    W = text_width(s, sp); x0 = -W / 2; F, S = Part(), Part()
    for c in s:
        w, o, holes = GL[c]; m = lambda p: ((p[0] + x0 + shear * p[1]) * h, p[1] * h)
        ls = [[m(p) for p in l] for l in [o] + holes]
        if fn: ls = [[fn(*p) for p in l] for l in ls]
        f, q = solid2d(ls, 0, depth, bevel, back); F += f; S += q; x0 += w + sp
    return F, S

def offset_poly(poly, d): return inset(poly, -d)

# --- scene side -----------------------------------------------------------------------------------------------------
class Group:
    """One exported mesh: parts with a source material each."""
    def __init__(s, name, atlas): s.name = name; s.atlas = atlas; s.items = []
    def add(s, part, mat, dens=1.0, tint=None, flat=False, ang=38):
        s.items.append((part, mat, dens, tint, flat, ang)); return part
    def tris(s): return sum(i[0].tris() for i in s.items)

def build(group, mats, coll=None):
    """Join a group into one Blender mesh. UV 'src' = metres plus a random shift per part, 'bake' = metres times density
    (packed later). Colour attribute 'part' = random r,g, tint b."""
    vs, fs, us, bs, mi, cols, sm, crease = [], [], [], [], [], [], [], []; names = []
    R = rnd(group.name); base = 0; isl = 0
    for part, mat, dens, tint, flat, ang in group.items:
        if mat not in names: names.append(mat)
        m = names.index(mat); r1, r2 = R.random(), R.random(); su, sv = R.uniform(0, 40), R.uniform(0, 40); isl += 1
        if callable(dens): df = dens
        else: df = lambda c, d=dens: d
        vs += part.v; t = r2 if tint is None else tint
        if part.closed() and part.volume() < 0: print('INSIDE OUT', group.name, mat, len(part.f), [round(x, 2) for x in part.v[0]])
        for k, (f, uv) in enumerate(zip(part.f, part.uv)):
            fs.append([i + base for i in f]); us += part.src[k] if part.src else [(u + su, w + sv) for u, w in uv]
            d = df(sum((part.v[i] for i in f), Vector()) / len(f)); bs += [(u * d, w * d) for u, w in uv]
            mi.append(m); cols += [(r1, r2, t, 1)] * len(f); sm.append((not flat, ang))
        base += len(part.v)
    me = bpy.data.meshes.new(group.name); me.from_pydata([tuple(v) for v in vs], [], fs)
    a = me.uv_layers.new(name='src'); a.data.foreach_set('uv', np.array(us, np.float32).ravel())
    b = me.uv_layers.new(name='bake'); b.data.foreach_set('uv', np.array(bs, np.float32).ravel())
    c = me.color_attributes.new('part', 'FLOAT_COLOR', 'CORNER'); c.data.foreach_set('color', np.array(cols, np.float32).ravel())
    me.polygons.foreach_set('material_index', mi); me.polygons.foreach_set('use_smooth', [s[0] for s in sm])
    ob = bpy.data.objects.new(group.name, me); (coll or bpy.context.scene.collection).objects.link(ob)
    for n in names: me.materials.append(mats(n) if callable(mats) else mats[n])
    bm = bmesh.new(); bm.from_mesh(me); bm.edges.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    dead = [f for f in bm.faces if f.calc_area() < 1e-8]
    for e in bm.edges:
        if len(e.link_faces) == 2: e.smooth = e.calc_face_angle(0) < math.radians(sm[e.link_faces[0].index][1])
    if dead: bmesh.ops.delete(bm, geom=dead, context='FACES_ONLY')
    bm.to_mesh(me); bm.free(); me.update()
    return ob

def export_fbx(objs, path):
    """Unity gets (x, y, z) = (Blender x, z, y): turn 180 degrees about the vertical into the vertices, then the standard
    -Z forward, Y up export with Apply Transform and FBX Units Scale. Object transforms stay identity."""
    import os
    os.makedirs(os.path.dirname(path), exist_ok=True); tmp = []
    names = {}
    for o in objs:
        n = o.name; o.name = n + '__src'; d = o.copy(); d.data = o.data.copy(); d.data.name = n; d.name = n; bpy.context.scene.collection.objects.link(d)
        d.data.transform(Matrix.Rotation(math.pi, 4, 'Z')); d.data.update(); tmp.append(d); names[o] = n
    bpy.ops.object.select_all(action='DESELECT')
    for d in tmp: d.hide_set(False); d.select_set(True)
    bpy.context.view_layer.objects.active = tmp[0]; bpy.context.view_layer.update()
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'MESH'}, axis_forward='-Z', axis_up='Y', apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_UNITS', bake_space_transform=True, use_mesh_modifiers=True, mesh_smooth_type='OFF', use_tspace=False,
        add_leaf_bones=False, bake_anim=False, path_mode='STRIP', colors_type='LINEAR', global_scale=1.0)
    for d in tmp: me = d.data; bpy.data.objects.remove(d); bpy.data.meshes.remove(me)
    for o, n in names.items(): o.name = n
    print('FBX', path, [names[o] for o in objs])
