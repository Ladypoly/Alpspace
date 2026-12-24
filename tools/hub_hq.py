"""Hut in high quality: mesh pieces that carry a texture UV (hub_sheets), a metre UV (lightmap) and a tint per corner.
Tint: rgb 0.5 = the picture as it is, alpha 0 matte, 0.5 the sheet's own smoothness, 1 metal. Blender axes: x, y = Unity z, z up."""
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector, Matrix, noise
import hub_sheets as SH
from hub_lib import DET, Part, V, rnd, nz, smooth_path, circ, chamf
S = SH.S
def lerp(a, b, t): return a + (b - a) * t
def clamp(x, a=0.0, b=1.0): return min(b, max(a, x))

class P3(Part):
    """Part plus t (sheet UV per face corner), c (rgba per face corner), n (custom normal per vertex or None), sheet, ld (lightmap density)."""
    def __init__(s, v=None, f=None, uv=None, t=None, c=None, sheet=None, ld=1.0, ang=40, n=None):
        super().__init__(v, f, uv); s.t = t or []; s.c = c or [[(.5, .5, .5, .5)] * len(q) for q in s.f]; s.sheet = sheet; s.ld = ld; s.ang = ang; s.n = n
    def x(s, m):
        flip = m.to_3x3().determinant() < 0
        if s.n: k = m.to_3x3().inverted().transposed(); s.n = [(k @ q).normalized() for q in s.n]
        s.v = [m @ p for p in s.v]
        if flip: s.f = [q[::-1] for q in s.f]; s.uv = [q[::-1] for q in s.uv]; s.t = [q[::-1] for q in s.t]; s.c = [q[::-1] for q in s.c]
        return s
    def copy(s): return P3([p.copy() for p in s.v], [list(q) for q in s.f], [list(q) for q in s.uv], [list(q) for q in s.t], [list(q) for q in s.c], s.sheet, s.ld, s.ang, s.n and [q.copy() for q in s.n])
    def tint(s, r, g=None, b=None, a=None):
        g = r if g is None else g; b = r if b is None else b; s.c = [[(c[0] * r, c[1] * g, c[2] * b, c[3] if a is None else a) for c in q] for q in s.c]; return s
    def shade(s, fn):
        """fn(position) -> brightness factor or (r, g, b) factor."""
        out = []
        for f, q in zip(s.f, s.c):
            w = []
            for i, c in zip(f, q): k = fn(s.v[i]); k = (k, k, k) if not isinstance(k, tuple) else k; w.append((clamp(c[0] * k[0]), clamp(c[1] * k[1]), clamp(c[2] * k[2]), c[3]))
            out.append(w)
        s.c = out; return s

def win(region, u=0.0, v=0.0):
    """Sheet UV of a place in a region: u, v in 0..1 of the region (u in repeats for strips), v from the bottom."""
    r = SH.R[region]; e = 2.5 / S
    if r['tile']: return (u, 1 - (r['y'] + r['h']) / S + e + v * (r['h'] / S - 2 * e))
    return (r['x'] / S + e + u * (r['w'] / S - 2 * e), 1 - (r['y'] + r['h']) / S + e + v * (r['h'] / S - 2 * e))
def to(part, region, mode='strip', seed=0, u0=None, flipv=None, ld=1.0, ang=40, k=1.0, dirt=None):
    """Give a hub_lib Part (metre UVs, u along the grain) its sheet UV. strip: v is the share of the perimeter span given by the face's
    own v range in metres; window: a random place in a non-repeating region, every island kept inside."""
    r = SH.R[region]; R = rnd(('to', region, seed).__repr__()); u0 = R.random() if u0 is None else u0; fl = R.random() < .5 if flipv is None else flipv; q = P3(part.v, part.f, part.uv, ld=ld, sheet=r['sheet'], ang=ang)
    U = [p for f in part.uv for p in f]; ul, uh = min(p[0] for p in U), max(p[0] for p in U); vl, vh = min(p[1] for p in U), max(p[1] for p in U); q.t = []
    if mode == 'strip':
        for f in part.uv: q.t.append([win(region, u0 + p[0] / (r['mu'] * k), (lambda s: 1 - s if fl else s)(clamp((p[1] - vl) / max(vh - vl, 1e-6)))) for p in f])
    else:      # islands: connected by shared uv corners
        isl = islands(part); 
        for g in isl:
            a = [part.uv[i][j] for i in g for j in range(len(part.uv[i]))]; al, ah, bl, bh = min(p[0] for p in a), max(p[0] for p in a), min(p[1] for p in a), max(p[1] for p in a); w, h = (ah - al) / (r['mu'] * k), (bh - bl) / (r['mv'] * k); s = min(1, .999 / max(w, h, 1e-6)); w *= s; h *= s; ou, ov = R.uniform(0, 1 - w), R.uniform(0, 1 - h)
            for i in g: part.uv[i] = list(part.uv[i]); q_ = [win(region, ou + (p[0] - al) / (r['mu'] * k) * s, ov + (p[1] - bl) / (r['mv'] * k) * s) for p in part.uv[i]]; q.t.append((i, q_))
        q.t = [t for _, t in sorted(q.t, key=lambda e: e[0])]
    q.c = [[(.5, .5, .5, .5)] * len(f) for f in q.f]; return q
def islands(part):
    par = list(range(len(part.f)))
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    seen = {}
    for i, (f, u) in enumerate(zip(part.f, part.uv)):
        for vi, p in zip(f, u):
            k = (vi, round(p[0], 5), round(p[1], 5))
            if k in seen: par[find(i)] = find(seen[k])
            else: seen[k] = i
    g = {}
    for i in range(len(part.f)): g.setdefault(find(i), []).append(i)
    return list(g.values())

def frame(pts, i, up, closed=False):
    n = len(pts); d = (pts[(i + 1) % n] - pts[i - 1]) if closed else pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]; d = d.normalized(); u = Vector(up) - d * Vector(up).dot(d)
    if u.length < 1e-3: u = Vector((1, 0, 0)) - d * d.x
    u.normalize(); return d, u, d.cross(u).normalized()

def hewn(pts, w, h, reg='beam_a', seed=0, up=(0, 0, 1), wane=(.010, .040), wob=.006, caps=(True, True), end='end_beam', ld=1.0, worn=1.22, seg=.9, bow=0.0, tint=None):
    """A timber squared with an axe: four faces, each with its own piece of the picture, and corners that are cut wide here and
    narrow there. pts: two points or a path."""
    if DET[0] < 1 and len(pts) == 2 and min(w, h) < .046: return slim(pts, w, h, reg, seed, up, caps, end, ld, worn, tint)
    pts = [Vector(p) for p in pts]; R = rnd(('hewn', seed).__repr__()); o = R.uniform(0, 99)
    if len(pts) == 2:
        L = (pts[1] - pts[0]).length; n = max(1, round(L / seg * DET[0] ** 1.6)); a, b = pts; _, u, r = frame(pts, 0, up); pts = [a.lerp(b, k / n) + u * bow * math.sin(math.pi * k / n) + (u * nz((k * .7, o, 1), 1) + r * nz((k * .7, o, 5), 1)) * wob * 1.5 * (0 < k < n) for k in range(n + 1)]
    m = min(w, h); wane = (min(wane[0], m * .12), min(wane[1], m * .28)); N = len(pts); Q = P3(sheet=SH.R[reg]['sheet'], ld=ld, ang=28); Ls = [0]
    for a, b in zip(pts, pts[1:]): Ls.append(Ls[-1] + (b - a).length)
    # corners in order: right-bottom, right-top, left-top, left-bottom; each gives two ring points
    for i, p in enumerate(pts):
        d, u, r = frame(pts, i, up); c = [lerp(wane[0], wane[1], clamp(.5 + .9 * nz((Ls[i] * .8, k * 7.3, o), 1.1))) for k in range(4)]; c2 = [lerp(wane[0], wane[1], clamp(.5 + .9 * nz((Ls[i] * .8, k * 7.3 + 3, o), 1.1))) for k in range(4)]; e = 0 if i in (0, N - 1) else 1
        j = lambda s: e * wob * nz((Ls[i] * 1.3, s * 3.1, o + 7), 1.0); a, b = w / 2, h / 2
        ring = [(a + j(0), -b + c[0]), (a + j(1), b - c[1]), (a - c2[1], b + j(2)), (-a + c2[2], b + j(3)), (-a + j(4), b - c[2]), (-a + j(5), -b + c[3]), (-a + c2[3], -b + j(6)), (a - c2[0], -b + j(7))]
        Q.v += [p + r * x + u * y for x, y in ring]
    per = [0]; md = N // 2 * 8
    for k in range(8): per.append(per[-1] + (Q.v[md + k] - Q.v[md + (k + 1) % 8]).length)
    uo = [R.random() for _ in range(4)]; fv = [R.random() < .5 for _ in range(4)]; mu = SH.R[reg]['mu']; T = tint or R.uniform(.88, 1.1); hue = R.uniform(-.025, .025)
    for i in range(N - 1):
        for k in range(8):
            a, b, c, d = i * 8 + k, i * 8 + (k + 1) % 8, (i + 1) * 8 + (k + 1) % 8, (i + 1) * 8 + k; Q.f.append([a, d, c, b]); Q.uv.append([(Ls[i], per[k]), (Ls[i + 1], per[k]), (Ls[i + 1], per[k + 1]), (Ls[i], per[k + 1])]); s = k // 2
            v0, v1 = (.07, .93) if k % 2 == 0 else (.93, 1.0); f = fv[s]; v0, v1 = (1 - v0, 1 - v1) if f else (v0, v1); u0 = uo[s]
            Q.t.append([win(reg, u0 + Ls[i] / mu, v0), win(reg, u0 + Ls[i + 1] / mu, v0), win(reg, u0 + Ls[i + 1] / mu, v1), win(reg, u0 + Ls[i] / mu, v1)]); g = .5 * T * (worn if k % 2 else 1.0); Q.c.append([(clamp(g * (1 + hue)), g, clamp(g * (1 - hue)), .5 if k % 2 == 0 else .56)] * 4)
    for e, on in ((0, caps[0]), (N - 1, caps[1])):
        if not on: continue
        idx = [e * 8 + k for k in range(8)]; d, u, r = frame(pts, e, up); q = [((Q.v[i] - pts[e]).dot(r), (Q.v[i] - pts[e]).dot(u)) for i in idx]; k = max(w, h) * 1.04; uv = [(500 + e + x, y) for x, y in q]; t = [win(end, .5 + x / k, .5 + y / k) for x, y in q]
        if e == 0: Q.f.append(idx); Q.uv.append(uv); Q.t.append(t)
        else: Q.f.append(idx[::-1]); Q.uv.append([(-x + 1100, y) for x, y in uv][::-1]); Q.t.append(t[::-1])
        Q.c.append([(.5, .5, .5, .3)] * 8)
    return Q

def slim(pts, w, h, reg, seed, up, caps, end, ld, worn, tint):
    """The same timber for thin boards away from the corner: four faces, the two broad ones each with its own piece of the picture."""
    pts = [Vector(p) for p in pts]; R = rnd(('hewn', seed).__repr__()); L = (pts[1] - pts[0]).length; Q = P3(sheet=SH.R[reg]['sheet'], ld=ld, ang=28); mu = SH.R[reg]['mu']; T = tint or R.uniform(.88, 1.1); hue = R.uniform(-.025, .025); a, b = w / 2, h / 2
    for i, p in enumerate(pts): d, u, r = frame(pts, i, up); Q.v += [p + r * x + u * y for x, y in ((a, -b), (a, b), (-a, b), (-a, -b))]
    per = [0, h, h + w, 2 * h + w, 2 * h + 2 * w]
    for k in range(4):
        u0 = R.random(); n = min(h, w) / max(h, w); broad = (h if k % 2 == 0 else w) >= max(h, w) - 1e-6; v0 = 0 if broad else R.uniform(0, 1 - n); v1 = 1 if broad else v0 + n; v0, v1 = (v1, v0) if R.random() < .5 else (v0, v1); g = .5 * T * (1.0 if broad else 1 + (worn - 1) * .8)
        Q.f.append([k, 4 + k, 4 + (k + 1) % 4, (k + 1) % 4]); Q.uv.append([(0, per[k]), (L, per[k]), (L, per[k + 1]), (0, per[k + 1])]); Q.t.append([win(reg, u0, v0), win(reg, u0 + L / mu, v0), win(reg, u0 + L / mu, v1), win(reg, u0, v1)]); Q.c.append([(clamp(g * (1 + hue)), g, clamp(g * (1 - hue)), .5)] * 4)
    for e, on in ((0, caps[0]), (1, caps[1])):
        if not on: continue
        q = [(a, -b), (a, b), (-a, b), (-a, -b)]; k = max(w, h) * 1.04; uv = [(500 + e + x, y) for x, y in q]; t = [win(end, .5 + x / k, .5 + y / k) for x, y in q]; f = [e * 4 + i for i in range(4)]
        Q.f.append(f if e == 0 else f[::-1]); Q.uv.append(uv if e == 0 else [(-x + 1100, y) for x, y in uv][::-1]); Q.t.append(t if e == 0 else t[::-1]); Q.c.append([(.5, .5, .5, .3)] * 4)
    return Q
def roundlog(a, b, r, reg='log_a', seed=0, n=10, seg=.8, a0=0, a1=360, up=(0, 0, 1), caps=(False, False), ld=1.0, taper=.96, wob=.03, end='end_log', bow=.012, side=None, tint=None):
    """A peeled trunk, whole or only the arc a0..a1 (degrees, 0 = right of the path, 90 = up)."""
    a, b = Vector(a), Vector(b); R = rnd(('log', seed).__repr__()); o = R.uniform(0, 99); L = (b - a).length; N = max(1, round(L / seg)) + 1; _, u, s = frame([a, b], 0, up); full = a1 - a0 >= 359; M = n if full else n + 1; Q = P3(sheet=SH.R[reg]['sheet'], ld=ld, ang=60); Rg = SH.R[reg]
    A, B = R.uniform(-1, 1), R.uniform(-1, 1)
    for i in range(N):
        t = i / (N - 1); p = a.lerp(b, t) + (s * A + u * B) * bow * math.sin(math.pi * t)
        for j in range(M): th = math.radians(a0 + (a1 - a0) * j / n); q = r * lerp(1, taper, t) * (1 + wob * 1.6 * nz((math.cos(th) * 1.2, math.sin(th) * 1.2, t * L * 1.1 + o), 1.0)); Q.v.append(p + s * q * math.cos(th) + u * q * math.sin(th))
    u0 = R.random(); fl = R.random() < .5; T = tint or R.uniform(.86, 1.12); hue = R.uniform(-.03, .03); arc = math.radians(a1 - a0) * r; k = arc / Rg['mv']; rep = max(1, round(k)) if full else 1
    for i in range(N - 1):
        for j in range(n):
            x, y, z, w = i * M + j, i * M + (j + 1) % M, (i + 1) * M + (j + 1) % M, (i + 1) * M + j; Q.f.append([x, w, z, y]); l0, l1 = L * i / (N - 1), L * (i + 1) / (N - 1); Q.uv.append([(l0, arc * j / n), (l1, arc * j / n), (l1, arc * (j + 1) / n), (l0, arc * (j + 1) / n)]); f = lambda q: (lambda m: 1 - m if fl else m)(abs(((q * rep * 2 if rep > 1 else q) + 1) % 2 - 1) if rep > 1 else q)
            Q.t.append([win(reg, u0 + l0 / Rg['mu'], f(j / n)), win(reg, u0 + l1 / Rg['mu'], f(j / n)), win(reg, u0 + l1 / Rg['mu'], f((j + 1) / n)), win(reg, u0 + l0 / Rg['mu'], f((j + 1) / n))] if Rg['tile'] else [win(reg, (l0 / Rg['mu']) % .999, f(j / n)), win(reg, min(1, l0 / Rg['mu'] % .999 + (l1 - l0) / Rg['mu']), f(j / n)), win(reg, min(1, l0 / Rg['mu'] % .999 + (l1 - l0) / Rg['mu']), f((j + 1) / n)), win(reg, (l0 / Rg['mu']) % .999, f((j + 1) / n))]); g = .5 * T; Q.c.append([(clamp(g * (1 + hue)), g, g * (1 - hue), .5)] * 4)
    for e, on in ((0, caps[0]), (N - 1, caps[1])):
        if not on: continue
        idx = [e * M + j for j in range(M)]; ce = sum((Q.v[i] for i in idx), Vector()) / M; q = [((Q.v[i] - ce).dot(s), (Q.v[i] - ce).dot(u)) for i in idx]; uv = [(500 + e + x, y) for x, y in q]; t = [win(end, .5 + x / (r * 2.12), .5 + y / (r * 2.12)) for x, y in q]
        if e == 0: Q.f.append(idx); Q.uv.append(uv); Q.t.append(t)
        else: Q.f.append(idx[::-1]); Q.uv.append([(-x + 1100, y) for x, y in uv][::-1]); Q.t.append(t[::-1])
        Q.c.append([(.5, .5, .5, .3)] * M)
    return Q

# --- through Blender: sculpt, simulate, thin out, take back -----------------------------------------------------------
def scoped(fn):
    def w(*a, **k): bpy.ops.object.select_all(action='DESELECT') if bpy.context.object else None; return fn(*a, **k)
    return w
def mesh_ob(name, v, f, uvs=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], f)
    if uvs is not None: l = me.uv_layers.new(name='m'); l.data.foreach_set('uv', np.array([c for q in uvs for c in q], np.float32).ravel())
    me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons)); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def kill(*obs):
    for o in obs: me = o.data; bpy.data.objects.remove(o); (bpy.data.meshes.remove(me) if me and me.users == 0 else None)
def evaluated(o):
    dg = bpy.context.evaluated_depsgraph_get(); return bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
def cavity(v, f, k=1.0):
    """How deep a vertex lies among its neighbours: below 0 in a fold, above 0 on a ridge (share of the edge length)."""
    bm = bmesh.new(); [bm.verts.new(p) for p in v]; bm.verts.ensure_lookup_table()
    for q in f:
        try: bm.faces.new([bm.verts[i] for i in q])
        except ValueError: pass
    bm.normal_update(); out = np.zeros(len(v))
    for b in bm.verts:
        if b.link_edges: m = sum((e.other_vert(b).co for e in b.link_edges), Vector()) / len(b.link_edges); l = sum(e.calc_length() for e in b.link_edges) / len(b.link_edges); out[b.index] = (b.co - m).dot(b.normal) / max(l, 1e-6)
    nb = [[e.other_vert(b).index for e in b.link_edges] for b in bm.verts]; bm.free()
    for _ in range(2): out = np.array([(out[i] * 1.0 + sum(out[j] for j in n)) / (1 + len(n)) for i, n in enumerate(nb)])
    return out * k
def thin(o, tris, ang=60, planar=False):
    """Decimate to a triangle count, then take normals and fold depth from the full mesh. Returns v, f, uv, normals, depth."""
    from mathutils.bvhtree import BVHTree
    hi = evaluated(o); hi.calc_loop_triangles(); n0 = len(hi.loop_triangles); hv = [x.co.copy() for x in hi.vertices]; hf = [tuple(p.vertices) for p in hi.polygons]; cav = cavity(hv, hf); hn = [x.normal.copy() for x in hi.vertices]; T = BVHTree.FromPolygons([tuple(p) for p in hv], hf)
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tris / n0); m.use_collapse_triangulate = True; lo = evaluated(o); o.modifiers.remove(m); v = [x.co.copy() for x in lo.vertices]; f = [list(p.vertices) for p in lo.polygons]; lay = lo.uv_layers[0].data; uv = [[tuple(lay[i].uv) for i in p.loop_indices] for p in lo.polygons]; N = []; C = []
    for k, p in enumerate(v):
        _, _, fi, _ = T.find_nearest(p); q = hf[fi]; w = [1 / ((hv[i] - p).length + 1e-4) for i in q]; s = sum(w); nn = sum((hn[i] * a for i, a in zip(q, w)), Vector()).normalized(); N.append(nn if nn.dot(lo.vertices[k].normal) > .2 else lo.vertices[k].normal.copy()); C.append(sum(cav[i] * a for i, a in zip(q, w)) / s)
    bpy.data.meshes.remove(hi); bpy.data.meshes.remove(lo); return v, f, uv, N, C

def cubesphere(n):
    """Unit cube directions, n quads along an edge, shared vertices."""
    ix = {}; v = []; f = []
    def at(p):
        k = tuple(round(c * n) for c in p)
        if k not in ix: ix[k] = len(v); v.append(Vector(p))
        return ix[k]
    for ax in range(3):
        for s in (-1, 1):
            for i in range(n):
                for j in range(n):
                    q = []
                    for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)): c = [0, 0, 0]; c[ax] = s; c[(ax + 1) % 3] = 2 * a / n - 1; c[(ax + 2) % 3] = 2 * b / n - 1; q.append(at(c))
                    f.append(q if s > 0 else q[::-1])
    return v, f
_cs = {}
def rock(w, d, h, seed, tris=56, cuts=9, rough=.06, reg=None, k=1.0, tint=None, cut_in=(.72, .98), square=7, ld=1.0, soften=.045):
    """Split building stone: a block with random flat breaks, softened edges and small pits. Centred on x, y, standing on z = 0."""
    R = rnd(('rock', seed).__repr__()); o = R.uniform(0, 99); v0, f0 = _cs.setdefault(10, cubesphere(10)); pl = []
    for _ in range(cuts): n = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized(); e = sum(abs(c) ** square for c in n) ** (1 / square); pl.append((n, R.uniform(*cut_in) * (abs(n.x) + abs(n.y) + abs(n.z)) * .86))
    out = []
    for p in v0:
        e = sum(abs(c) ** square for c in p) ** (1 / square); q = p / e
        for n, c in pl:
            s = q.dot(n) - c
            if s > -soften: q = q - n * ((s + soften) ** 2 / (4 * soften) if s < soften else s)
        q = q * (1 + rough * nz(q, 1.7, o) + rough * .45 * nz(q, 5.0, o + 4)); out.append(Vector((q.x * w / 2, q.y * d / 2, q.z * h / 2)))
    ob = mesh_ob('rk', out, f0, [[(0, 0)] * 4 for _ in f0]); v, f, _, N, C = thin(ob, tris); kill(ob); P = Part(v, f).boxuv(); Q = to(P, reg or R.choice(('stone_a', 'stone_b')), 'window', seed, ld=ld, ang=180, k=k); Q.n = N; T = tint or (R.uniform(.72, 1.14)); hu = R.uniform(-.05, .05)
    Q.c = [[(clamp(.5 * T * (1 + hu) * (1 + clamp(C[i] * 1.6, -.4, .35))), clamp(.5 * T * (1 + clamp(C[i] * 1.6, -.4, .35))), clamp(.5 * T * (1 - hu) * (1 + clamp(C[i] * 1.6, -.4, .35))), .5) for i in q] for q in f]; return Q.mv(0, 0, h / 2)

def sim_cloth(ob, frames, pressure=0, shrink=0.0, bend=.5, stiff=15, mass=.3, gravity=0.0, collide=(), quality=8, pin=None, selfc=False, thick=.012, damp=5):
    sc = bpy.context.scene; sc.gravity = (0, 0, -9.81); sc.frame_start = 1; sc.frame_end = frames + 1
    for c in collide:
        if 'col' not in c.modifiers: m = c.modifiers.new('col', 'COLLISION'); c.collision.thickness_outer = thick; c.collision.cloth_friction = 30; c.collision.damping = .6
    m = ob.modifiers.new('cl', 'CLOTH'); s = m.settings; s.quality = quality; s.mass = mass; s.tension_stiffness = s.compression_stiffness = stiff; s.shear_stiffness = stiff * .4; s.bending_stiffness = bend; s.tension_damping = s.compression_damping = damp; s.air_damping = 1.5
    if pressure: s.use_pressure = True; s.uniform_pressure_force = pressure
    s.shrink_min = shrink; s.effector_weights.gravity = gravity; m.collision_settings.use_collision = bool(collide); m.collision_settings.distance_min = thick; m.collision_settings.use_self_collision = selfc; m.collision_settings.self_distance_min = thick * .7
    if pin: g = ob.vertex_groups.new(name='pin'); [g.add([i], w, 'REPLACE') for i, w in pin.items()]; s.vertex_group_mass = 'pin'
    m.point_cache.frame_start = 1; m.point_cache.frame_end = frames + 1
    for f in range(1, frames + 2): sc.frame_set(f)
    me = evaluated(ob); ob.modifiers.remove(m); old = ob.data; ob.data = me; bpy.data.meshes.remove(old); return ob

def finish(name, parts, coll, mats, lm_name='lm'):
    """Join pieces of one sheet into a mesh: uv 'tex' (UV0), 'lm' in metres (packed later), colour 'tint', custom normals."""
    vs, fs, t, u, c, sm, nn = [], [], [], [], [], [], []; b = 0; k = 0
    for p in parts:
        vs += p.v; k += 1; assert len(p.t) == len(p.f) == len(p.uv) == len(p.c), (name, len(p.f), len(p.t), len(p.uv), len(p.c)); us = np.array([q for f in p.uv for q in f]); 
        for f, a, l, q in zip(p.f, p.t, p.uv, p.c): fs.append([i + b for i in f]); t += a; u += [(x, y) if p.sheet == 'HutFire' else (x * p.ld, y * p.ld) for x, y in l]; c += q; sm.append(p.ang); nn += [p.n[i] if p.n else None for i in f]
        b += len(p.v)
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in vs], [], fs); a = me.uv_layers.new(name='tex'); a.data.foreach_set('uv', np.array(t, np.float32).ravel()); l = me.uv_layers.new(name=lm_name); l.data.foreach_set('uv', np.array(u, np.float64).astype(np.float32).ravel())
    ca = me.color_attributes.new('tint', 'FLOAT_COLOR', 'CORNER'); ca.data.foreach_set('color', np.array(c, np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True] * len(fs)); ob = bpy.data.objects.new(name, me); coll.objects.link(ob); me.materials.append(mats)
    bm = bmesh.new(); bm.from_mesh(me); bm.edges.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    for e in bm.edges:
        if len(e.link_faces) == 2: e.smooth = e.calc_face_angle(0) < math.radians(min(sm[g.index] for g in e.link_faces))
        else: e.smooth = False
    bm.to_mesh(me); bm.free(); me.update()
    if any(x is not None for x in nn): cn = [tuple(q.vector) for q in me.corner_normals]; me.normals_split_custom_set([tuple(x) if x is not None else y for x, y in zip(nn, cn)])
    return ob
