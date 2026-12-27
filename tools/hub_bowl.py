"""Sets the hut on its cliff at the top of First Thaw: behind it and to the right its snow runs up to the mountain, to the left and in front it breaks off at the
edge of the rock, with the terrace (tools/hub_terrace.py) hanging over it. Rocks move with it, and the
cable car's ropes climb over the ridge to a tower of their own. Works on the delivered models kept in output/hub/bowl_src (what hub_export.py wrote), so
it can run again whenever the ground changes (tools/slopes/first_thaw.py, output/first_thaw/ground.npz).
bash tools/hub_run.sh hub_bowl.py"""
import os, sys, math, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_layout as L
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); HUB = os.path.join(ROOT, 'Assets', 'Alpspace', 'Hub'); SRC = os.path.join(ROOT, 'output', 'hub', 'bowl_src')
CELL, X0, Z0 = 4.0, -1536.0, -768.0  # as in tools/slopes/first_thaw.py
GH = np.load(os.path.join(ROOT, 'output', 'first_thaw', 'ground.npz'))['h']
def ground(x, z):
    i, j = (z - Z0) / CELL, (x - X0) / CELL; a, b = int(i), int(j); u, v = i - a, j - b; return float((GH[a, b] * (1 - v) + GH[a, b + 1] * v) * (1 - u) + (GH[a + 1, b] * (1 - v) + GH[a + 1, b + 1] * v) * u)
EG = np.load(os.path.join(ROOT, 'output', 'first_thaw', 'edge.npz'))['off']
def edge(x, z):
    """Metres past the edge of the cliff, below 0 on the rock and on the spur of snow that leads down from it."""
    i, j = min(max((z + 45) * 4, 0), EG.shape[0] - 1.01), min(max((x + 45) * 4, 0), EG.shape[1] - 1.01); a, b = int(i), int(j); u, v = i - a, j - b; return float((EG[a, b] * (1 - v) + EG[a, b + 1] * v) * (1 - u) + (EG[a + 1, b] * (1 - v) + EG[a + 1, b + 1] * v) * u)
def pull(x, z, to):
    """The nearest place inwards that lies no further out than that."""
    for _ in range(400):
        if edge(x, z) <= to: break
        gx, gz = edge(x + .3, z) - edge(x - .3, z), edge(x, z + .3) - edge(x, z - .3); n = math.hypot(gx, gz) or 1; x -= .12 * gx / n; z -= .12 * gz / n
    return x, z
FENCE = -3.1      # what stood past the edge comes in to there
def terraced(x, z, room=0): return -22 - room < x < -9.7 and -2.9 - room < z < 11.3 + room
def outside(x, z):
    """How far beyond the level part, into the mountain (first_thaw.perch, without its noise)."""
    if x < 0: return min(math.hypot(x, z + 2) - 23, -z - 25)
    return math.hypot(x, z + 2) - 23 if z < -2 else abs(x) - 23 - 4 * L.sstep(-2, 22, z)
def level(x, z):
    """The hut's snow as if its rim never fell away."""
    d = L.r_eff(x, z) - 21.5; m = max(L.sstep(8.5, 13.5, abs(x)), 1 - L.sstep(3, 13, z)); return L.snow_y(x, z) + (.09 * d * d * m if d > 0 else 0)
def rim(x, z, sink=True):
    """Height of the hut's snow in the hollow. It lies on the mountain's snow where that begins to rise, then dives under it."""
    lift = .10 * (1 - L.sstep(17, 21.5, z)); y = max(level(x, z), ground(x, z) + lift); return y - (1.6 * L.sstep(1.5, 6, outside(x, z)) if sink else 0)

def mesh_ground(x, z):
    """Height of the mountain as it is drawn and stood on near the hut: squares of 4 m, each cut from its low corner to its high one."""
    i, j = (z - Z0) / CELL, (x - X0) / CELL; a, b = int(i), int(j); u, v = i - a, j - b; p, q, r, t = (float(GH[a + k, b + l]) for k, l in ((0, 0), (0, 1), (1, 0), (1, 1)))
    return p + (q - p) * v + (t - q) * u if v > u else p + (r - p) * u + (t - r) * v
def top(x, z):
    """The hut's snow without its end: level round the hut, on the mountain's snow where that rises, lower under the terrace."""
    r = L.r_eff(x, z); wall = max(abs(x) - 8, -13.5 - z, 0); y = L.snow_y(x, z) + .36 * math.exp(-(wall / .9) ** 2) * L.sstep(-.6, -1.6, z) - (.9 * L.sstep(-9.9, -11, x) if terraced(x, z, .6) else 0); k = L.sstep(18.5, 21, r)
    return y * (1 - k) + (rim(x, z, False) - (.9 * L.sstep(-9.9, -11, x) if terraced(x, z, .6) else 0)) * k if k else y
def _wave(t, s): return sum(math.sin(t * f + s * p) * a for f, p, a in ((.9, 1, .5), (2.1, 2.3, .28), (4.7, 3.1, .13), (8.9, 5.3, .07)))
def past(x, z):
    """Metres past the line where the hut's snow ends (below 0: on it): short of the edge of the cliff, on ground that is still level, or a little way up the mountain."""
    g = mesh_ground(x, z); falls = outside(x, z) < 0 and any(g - mesh_ground(x + a, z + b) > .3 for a, b in ((.9, 0), (-.9, 0), (0, .9), (0, -.9), (.64, .64), (-.64, .64), (.64, -.64), (-.64, -.64)))
    return max(edge(x, z) + 1.8, .4 if falls else -9, outside(x, z) - 1.6, z - 21.9)
_out = []
def outline(step=.42):
    """That line, clockwise from the right end of the deck's snow at (10, 22) round behind the hut to its left end at (-10, 22): evenly spaced, soft, finely waved."""
    if not _out:
        a0, a1, n, ox, oz = math.atan2(10, 22 + 2), 2 * math.pi - math.atan2(10, 22 + 2), 1600, 0.0, -2.0; R = []
        for k in range(n + 1):
            a = a0 + (a1 - a0) * k / n; sx, sz = math.sin(a), math.cos(a); d = 9.0
            while past(ox + sx * d, oz + sz * d) < 0 and d < 60: d += .1
            lo, hi = d - .1, d
            for _ in range(12): m = (lo + hi) / 2; lo, hi = (m, hi) if past(ox + sx * m, oz + sz * m) < 0 else (lo, m)
            R.append((a, lo))
        P = np.array([(ox + math.sin(a) * d, oz + math.cos(a) * d) for a, d in R]); l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); m = int(l[-1] / .1); t = np.linspace(0, l[-1], m + 1); Q = np.stack([np.interp(t, l, P[:, i]) for i in (0, 1)], 1)
        for _ in range(130): Q[1:-1] = Q[1:-1] * .5 + (Q[:-2] + Q[2:]) * .25      # corners of the 4 m squares go
        d = np.gradient(Q, axis=0); d /= np.hypot(*d.T)[:, None]; out = np.stack([-d[:, 1], d[:, 0]], 1); e = np.clip(np.minimum(t, l[-1] - t) / 3, 0, 1); w = np.array([_wave(q, 7) for q in t]) * .42 - .12; Q += out * (w * e)[:, None]
        Q[0], Q[-1] = (10, 22), (-10, 22); _out.append((Q, t))
    Q, t = _out[0]; n = round(t[-1] / step); u = np.linspace(0, t[-1], n + 1); return np.stack([np.interp(u, t, Q[:, i]) for i in (0, 1)], 1)
def to_line(x, z):
    """Metres from that line, seen from inside."""
    outline(); Q = _out[0][0]; return float(np.hypot(Q[:, 0] - x, Q[:, 1] - z).min())
def fits(P, x, z):
    c = False; n = len(P)
    for i in range(n):
        (a, b), (p, q) = P[i], P[i - 1]
        if (b > z) != (q > z) and x < (p - a) * (z - b) / (q - b) + a: c = not c
    return c
def snow_top(x, z, d=None, room=9.0):
    """The hut's snow with its end: over the last two metres it rounds off and goes under the mountain's surface. room: metres to the boards."""
    y = top(x, z); g = mesh_ground(x, z) - .06; d = to_line(x, z) if d is None else d; w = min(max(3.2 * (y - g), .7), 1.9, d + room); t = min(d / max(w, 1e-6), 1); return g + (y - g) * (1 - (1 - t) ** 2.3)
def tuck(P, out=.28, deep=.5):
    """A second line outside the first, well inside the mountain: far away the mountain is drawn in coarser squares."""
    d = np.gradient(P, axis=0); d /= np.hypot(*d.T)[:, None]; q = P + np.stack([-d[:, 1], d[:, 0]], 1) * out; q[0] = P[0]; q[-1] = P[-1]; return [(x, z, min(mesh_ground(x, z), mesh_ground(a, b)) - deep) for (x, z), (a, b) in zip(q.tolist(), P.tolist())]
def snowfield(inner, step=.42, grid=1.7, rows=(.20, .50, .95, 1.6)):
    """Points and triangles of the snow between the boards (inner: x, z, y from (-10, 22) round behind the hut to (10, 22)) and its line."""
    from mathutils import Vector; from mathutils.geometry import delaunay_2d_cdt
    O = outline(step); n = len(O); hole = [p[:2] for p in inner]; ring = [tuple(p) for p in O.tolist()] + hole[1:-1]; H_ = np.array([(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(hole, hole[1:]) for t in np.linspace(0, 1, 12)]); room = lambda x, z: float(np.hypot(H_[:, 0] - x, H_[:, 1] - z).min())
    d = np.gradient(O, axis=0); d /= np.hypot(*d.T)[:, None]; pts = []; near = lambda x, z, r: any(abs(x - a) < r and abs(z - b) < r and math.hypot(x - a, z - b) < r for a, b in pts)
    for k, w in enumerate(rows):
        for i in range(1 if k % 2 else 0, n, (1, 1, 2, 3)[k]):
            x, z = O[i, 0] + d[i, 1] * w, O[i, 1] - d[i, 0] * w
            if fits(ring, x, z) and to_line(x, z) > w * .8 and room(x, z) > .22 and not near(x, z, (.16, .22, .40, .7)[k]): pts.append((x, z))
    for i, z in enumerate(np.arange(-30, 24, grid * .87)):
        for x in np.arange(-30 + (i % 2) * grid / 2, 34, grid):
            if fits(ring, x, z) and to_line(x, z) > 2.3 and room(x, z) > .6 and not near(x, z, .8): pts.append((float(x), float(z)))
    P = ring + pts; m = len(ring); v, _, f, own, _, _ = delaunay_2d_cdt([Vector(p) for p in P], [(i, (i + 1) % m) for i in range(m)], [], 0, 1e-5); back = {o: k for k, os_ in enumerate(own) for o in os_}; F = []
    for t in f:
        c = sum((v[i] for i in t), Vector((0, 0))) / 3
        if fits(ring, c.x, c.y): F.append(list(t) if (v[t[1]] - v[t[0]]).cross(v[t[2]] - v[t[0]]) > 0 else list(t)[::-1])
    y = [None] * len(v)
    for i, p in enumerate(inner): y[back[(0 if i == len(inner) - 1 else n - 1 if i == 0 else n + i - 1)]] = p[2]
    V = [(p.x, p.y, y[k] if y[k] is not None else snow_top(p.x, p.y, 0 if min(own[k], default=n) < n else None, room(p.x, p.y))) for k, p in enumerate(v)]; T = tuck(O); b = len(V); V += T
    F += [[back[i], b + i, b + i + 1, back[i + 1]] for i in range(n - 1)]; F = [f if (Vector(V[f[1]]) - Vector(V[f[0]])).cross(Vector(V[f[2]]) - Vector(V[f[0]])).z > 0 else f[::-1] for f in F]; return V, F
def close_ridge(o):
    """The snow on the roof was left open along the ridge, because nobody could see it while the hut stood on a summit. Closes it again, before anything moves; its place on the light map was still free."""
    import bmesh, bpy; me = o.data; nor = [tuple(q.vector) for q in me.corner_normals]; n0 = len(me.polygons); bm = bmesh.new(); bm.from_mesh(me); T, Lm = bm.loops.layers.uv['tex'], bm.loops.layers.uv['lm']; Cc = bm.loops.layers.float_color[0]
    P = [v for v in bm.verts if v.co.z > 5 and abs(v.co.x) < 3.2 and -16.4 < v.co.y < 1.3]; fit = [(l.vert.co.x, l.vert.co.y, *l[T].uv, *l[Lm].uv) for f in bm.faces if f.normal.z > .7 and all(abs(v.co.x) < 5.1 and v.co.z > 5 and -15.9 < v.co.y < .9 for v in f.verts) and len(f.verts) == 4 for l in f.loops]; A = np.array(fit); M = np.linalg.lstsq(np.c_[A[:, :2], np.ones(len(A))], A[:, 2:], rcond=None); C = M[0]; print('[bowl] ridge: pictures fit to', np.abs(np.c_[A[:, :2], np.ones(len(A))] @ C - A[:, 2:]).max(0).round(4))
    def at(x, y, rim_=False): return max((v for v in P if abs(v.co.x - x) < .12 and abs(v.co.y - y) < .13 and not (rim_ and v.co.y > -16.12)), key=lambda v: v.co.z)
    ys = [-16.17, -16.0, -15.3, -13.8, -11.8, -9.6, -7.4, -5.2, -3.0, -1.2, .2, .85]; mid = []
    for y in ys:
        if y in (-16.17, .2, .85): mid.append(at(0, y)); continue
        a, b = at(-1.1, y), at(1.1, y); mid.append(bm.verts.new((0, (a.co.y + b.co.y) / 2, (a.co.z + b.co.z) / 2 + .35)))
    q = [];
    for i in range(len(ys) - 1):
        for x0, x1 in ((-1.1, 0), (0, 1.1), (1.1, 2.9)):
            g = [mid[k] if x == 0 else at(x, ys[k], k == 0) for x, k in ((x0, i), (x1, i), (x1, i + 1), (x0, i + 1))]
            if len(set(g)) == 4 and not bm.faces.get(g) and (x1 < 2 or any(e and len(e.link_faces) == 1 for e in (bm.edges.get((g[k], g[k - 1])) for k in range(4)))): q.append(g)
    for g in q:
        f = bm.faces.new(g); f.smooth = True
        for l in f.loops: w = np.array([l.vert.co.x, l.vert.co.y, 1]) @ C; l[T].uv = w[:2]; l[Lm].uv = w[2:]; l[Cc] = (.5, .5, .5, .5)
    print('[bowl] ridge:', len(q), 'faces'); bm.to_mesh(me); bm.free(); me.update(); vn = [Vector_(v.vector) for v in me.vertex_normals]; new = {i for p in me.polygons if p.index >= n0 for i in p.vertices}
    me.normals_split_custom_set([vn[l.vertex_index] if l.vertex_index in new else nor[l.index] for l in me.loops])
def Vector_(v): return tuple(v)
# Pieces whose hidden faces were left out (hub_seen.py) while the hut stood on its summit and that are seen from other sides now: from the lift, the slope behind, the terrace.
OPEN = ((8.77, 5.0, 3.6), (8.80, 5.0, 3.6), (-6.64, 8.59, 3.86), (-4.48, 8.60, 3.85), (-.53, 8.59, 4.45), (8.87, 5.0, 3.29), (13.60, 14.03, 5.48), (13.60, 14.08, 4.72), (13.60, 14.03, 5.61), (8.89, 4.98, 3.86))
def seen_now(yard, c):
    if yard: return any(math.dist(c, p) < .16 for p in OPEN) or any(math.hypot(c[0] - x, c[1] - z) < .95 for x, z in ((12.67, 10.85), (-12, 10.73), (-11.9, 14.2)))
    return c[2] < 3 and (abs(c[0]) > 9.6 or c[1] < -15.6 or c[1] > 12) or c[2] > 5 and math.hypot(c[0] + 4.1, c[1] + 9.1) < 1.2
def rings(es):
    """The openings between these edges, each once round the way its new faces have to run."""
    go = {}
    for e in es: l = e.link_loops[0]; go.setdefault(l.link_loop_next.vert, []).append(l.vert)
    while go:
        v = next(iter(go)); path = [v]
        while True:
            to = go.get(path[-1])
            if not to: break
            n = to.pop()
            if not to: del go[path[-1]]
            if n in path: k = path.index(n); yield path[k:]; path = path[:k + 1]
            else: path.append(n)
            if len(path) == 1 and path[0] not in go: break
def skin(P, taken):
    """Triangles of the smallest skin over a ring of points; taken(i, j, k): these three already share a face."""
    n = len(P); W = {}; K = {}; area = lambda i, j, k: (P[j] - P[i]).cross(P[k] - P[i]).length / 2 + (9 if taken(i, j, k) else 0)
    for i in range(n - 1): W[i, i + 1] = 0
    for d in range(2, n):
        for i in range(n - d): j = i + d; W[i, j], K[i, j] = min((W[i, k] + W[k, j] + area(i, k, j), k) for k in range(i + 1, j))
    out, todo = [], [(0, n - 1)]
    while todo:
        i, j = todo.pop()
        if j - i > 1: k = K[i, j]; out.append((i, k, j)); todo += [(i, k), (k, j)]
    return out
def shut(o, yard):
    """Closes the openings of these pieces. A new face takes a bit of the picture of the face beside it and the light at that face's middle: nothing moves on the light map."""
    import bmesh; from mathutils import Vector
    me = o.data; nor = [tuple(l.vector) for l in me.corner_normals]; n0 = len(me.polygons); bm = bmesh.new(); bm.from_mesh(me); T, Lm = bm.loops.layers.uv['tex'], bm.loops.layers.uv['lm']; Cc = bm.loops.layers.float_color[0]; seen, made = set(), []; bm.verts.ensure_lookup_table()
    for v0 in list(bm.verts):
        if v0 in seen: continue
        P, todo = {v0}, [v0]
        while todo:
            for e in todo.pop().link_edges:
                for v in e.verts:
                    if v not in P: P.add(v); todo.append(v)
        seen |= P; c = [(min(v.co[k] for v in P) + max(v.co[k] for v in P)) / 2 for k in range(3)]
        if min(max(v.co[k] for v in P) - min(v.co[k] for v in P) for k in range(3)) < .004 or not seen_now(yard, c): continue
        for ring in list(rings([e for e in {e for v in P for e in v.link_edges} if len(e.link_faces) == 1])):
            if not 3 <= len(ring) <= 70: continue
            on = [set(v.link_faces) for v in ring]; new = []
            for t in skin([v.co for v in ring], lambda i, j, k: bool(on[i] & on[j] & on[k])):
                g = [ring[i] for i in t]
                if bm.faces.get(g) is None and (g[1].co - g[0].co).cross(g[2].co - g[0].co).length > 1e-7: new.append(bm.faces.new(g))
            for f in new:
                f.normal_update(); near = [g for v in f.verts for g in v.link_faces if g not in new]
                if not near: continue
                g = max(near, key=lambda g: g.normal.dot(f.normal)); a = [l[T].uv.copy() for l in g.loops]; lm = sum((l[Lm].uv for l in g.loops), Vector((0, 0))) / len(g.loops); lo = Vector((min(q.x for q in a), min(q.y for q in a))); size = Vector((max(q.x for q in a), max(q.y for q in a))) - lo; col = sum((Vector(l[Cc]) for l in g.loops), Vector((0, 0, 0, 0))) / len(g.loops)
                u = (f.verts[1].co - f.verts[0].co).normalized(); w = f.normal.cross(u); q = [(l.vert.co.dot(u), l.vert.co.dot(w)) for l in f.loops]; x0, y0 = min(p[0] for p in q), min(p[1] for p in q); wide, tall = max(max(p[0] for p in q) - x0, 1e-4), max(max(p[1] for p in q) - y0, 1e-4)
                for l, p in zip(f.loops, q): l[T].uv = (lo.x + (p[0] - x0) / wide * size.x, lo.y + (p[1] - y0) / tall * size.y); l[Lm].uv = lm; l[Cc] = col
                f.smooth = False; f.material_index = g.material_index; made.append(f)
    if made:
        bm.to_mesh(me); me.update(); fn = [tuple(p.normal) for p in me.polygons]
        me.normals_split_custom_set([nor[i] if p.index < n0 else fn[p.index] for p in me.polygons for i in p.loop_indices]); print('[bowl] closed', o.name, len(made))
    bm.free()

def lay(o, old, C, normals):
    """Puts the new snow sheet in the old one's place. It keeps the old one's pictures: both are laid flat from above."""
    import bpy; me = o.data
    a = [p for p in old if abs(p[0]) < 10.02 and -13.95 < p[1] < 22.01 and (abs(p[0]) > 9.8 and p[1] > -1.25 or p[1] < -1.1 and (abs(abs(p[0]) - 8) < .1 or p[1] < -13.4 and abs(p[0]) < 8.1))]; a = list({(round(x, 2), round(z, 2)): (x, z, y) for x, z, y in a}.values())
    left, right = [sorted((p for p in a if s * p[0] > 9), key=lambda p: p[1]) for s in (-1, 1)]; wl, wr = [sorted((p for p in a if 7.9 < s * p[0] < 8.1), key=lambda p: p[1]) for s in (-1, 1)]; back = sorted((p for p in a if abs(p[0]) < 7.9), key=lambda p: p[0])
    inner = left[::-1] + wl[::-1] + back + wr + right; inner = [(x, z, y - .12 if z > 21.9 else y) for x, z, y in inner]; inner[0] = (-10, 22, inner[0][2]); inner[-1] = (10, 22, inner[-1][2]); V, F = snowfield(inner); n = len(me.polygons)
    d = bpy.data.meshes.new('sheet'); d.from_pydata(V, [], F); t, l = d.uv_layers.new(name='tex'), d.uv_layers.new(name='lm'); d.color_attributes.new('tint', 'FLOAT_COLOR', 'CORNER'); [setattr(p, 'use_smooth', True) for p in d.polygons]; d.update()
    for i, q in enumerate(d.loops): p = d.vertices[q.vertex_index].co; w = np.array([p.x, p.y, 1]) @ C; t.data[i].uv = w[:2]; l.data[i].uv = w[2:]; d.color_attributes[0].data[i].color = (.5, .5, .5, .5)
    d.materials.append(me.materials[0]); more = [tuple(d.vertex_normals[q.vertex_index].vector) for q in d.loops]; w = bpy.data.objects.new('sheet', d); bpy.context.scene.collection.objects.link(w); bpy.ops.object.select_all(action='DESELECT'); w.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join()
    o.data.normals_split_custom_set(normals + more); print('[bowl] snow sheet', len(V), 'points,', sum(len(f) - 2 for f in F), 'triangles, x', round(min(v[0] for v in V), 1), round(max(v[0] for v in V), 1), 'z', round(min(v[1] for v in V), 1), round(max(v[1] for v in V), 1))
def main():
    import bpy, hub_lib as B, hub_snug
    from mathutils import Matrix, Vector
    def read(f):
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(SRC, f + '.fbx'), colors_type='LINEAR'); out = {}
        for o in [o for o in bpy.context.scene.objects if o.type == 'MESH']: m = Matrix.Rotation(math.pi, 4, 'Z') @ o.matrix_world; o.data.transform(m); o.matrix_world = Matrix(); out[o.name] = o
        return out
    def parts(me):
        par = list(range(len(me.vertices)))
        def top(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        for e in me.edges: par[top(e.vertices[0])] = top(e.vertices[1])
        g = {}; [g.setdefault(top(i), []).append(i) for i in range(len(par))]; return list(g.values())
    def cut(o, keep, name):
        """A copy of some of the pieces of a mesh, with their pictures and light."""
        d = o.copy(); d.data = o.data.copy(); d.name = d.data.name = name; bpy.context.scene.collection.objects.link(d); import bmesh; b = bmesh.new(); b.from_mesh(d.data); b.verts.ensure_lookup_table()
        bmesh.ops.delete(b, geom=[v for v in b.verts if v.index not in keep], context='VERTS'); b.to_mesh(d.data); b.free(); return d

    # the tower on the ridge is the hut's own mast, twice as tall
    yard = read('HutYard'); hub_snug.yard(yard); a0, zs, z0, x0 = 12.35, L.CABLE[1] + .55, L.DOCK[1] + .68, L.DOCK[0]; ridge = max(np.arange(58, 118, 1.0), key=lambda x: ground(x, z0) - .12 * x); S = 2.2; foot = ground(ridge - .95 * S, z0 - 3.25 * S); high = foot - .3 * S + 4.72 * S
    print('[bowl] tower at', ridge, 'ground', round(ground(ridge, z0), 1), 'foot', round(foot, 1), 'ropes', round(high, 1))
    stone = yard['HutYard_Stone']; me = stone.data; ropes = 0; mast = set()
    for p in parts(me):
        c = [me.vertices[i].co for i in p]; lo, hi = [min(q[k] for q in c) for k in range(3)], [max(q[k] for q in c) for k in range(3)]
        if hi[0] > 40:
            ropes += 1; rings = {}; [rings.setdefault(round(min((abs(me.vertices[i].co.x - (12.35 + 65.65 * t)), n) for n, t in enumerate((0, .02, .1, .3, .6, 1)))[1]), []).append(i) for i in p]; side = -1 if lo[1] < -13 else 1
            for n, ids in rings.items():
                m = sum((me.vertices[i].co for i in ids), Vector()) / len(ids); w = [0, .06, .30, .62, 1, 1.35][n]; k = min(w, 1); x = x0 + (ridge - x0) * w; h = 4.72 + (high - 4.72) * k - 4 * 2.2 * k * (1 - k) - (30 * (w - 1) if w > 1 else 0); at = Vector((x, z0 + side * .68 * (1 + (S - 1) * k), h))
                for i in ids: me.vertices[i].co = at + (me.vertices[i].co - m) * (1 + .8 * k)
                if n in (2, 3): print('[bowl] rope', side, 'at', round(x), 'is', round(h - ground(x, z0), 1), 'm over the snow')
        elif lo[0] > 10.6 and hi[0] < 13.1 and lo[1] > -.85 and hi[1] < 3.9 and hi[2] - lo[2] > .05 and not (11.2 < lo[0] < 11.25 and lo[1] > 1.6) and not (len(p) == 12): mast.update(p)
    assert ropes == 2, ropes
    prop = yard['HutYard_Props']; arm = set()
    for p in parts(prop.data):
        c = [prop.data.vertices[i].co for i in p]; lo, hi = [min(q[k] for q in c) for k in range(3)], [max(q[k] for q in c) for k in range(3)]
        if lo[0] > 11 and hi[0] < 13 and lo[2] > 4 and hi[1] - lo[1] > .52: arm.update(p)
    tower = [cut(stone, mast, 'HutOuter_PylonStone'), cut(prop, arm, 'HutOuter_PylonProps')]; move = Matrix.Translation((ridge, z0, high)) @ Matrix.Scale(S, 4) @ Matrix.Translation((-a0, -zs, -4.72))
    for t in tower: t.data.transform(move); print('[bowl]', t.name, len(t.data.polygons), 'faces')
    tmp = os.path.join(SRC, 'tower.blend'); bpy.data.libraries.write(tmp, set(t for t in tower)); [bpy.data.objects.remove(t) for t in tower]
    # the station moves out in front of the gates: its little cabin and step go (the walk-in gondola is tools/DockBuild.cs), mast and wheel come along
    import bmesh; up = L.snow_y(x0 - .95, L.DOCK[1] - 2.57) - L.snow_y(11.4, -.1)
    for o in yard.values():
        gone, moved = [], []
        for p in parts(o.data):
            c = [o.data.vertices[i].co for i in p]; lo, hi = [min(q[k] for q in c) for k in range(3)], [max(q[k] for q in c) for k in range(3)]
            if hi[0] - lo[0] > 3 or hi[1] - lo[1] > 3: continue
            if (lo[0] > 11.1 and hi[0] < 13.6 and lo[1] > 1.5 and hi[1] < 3.67 and hi[2] < 4.74) or (lo[0] > 9.98 and hi[0] < 11.55 and lo[1] > 1.6 and hi[1] < 3.6 and hi[2] < 1.25): gone += p
            elif lo[0] > 10.4 and hi[0] < 13.4 and lo[1] > -1.0 and hi[1] < 4.2: moved += p
        for i in moved: o.data.vertices[i].co += Vector((x0 - a0, z0 - zs, up if o.data.vertices[i].co.z < 1 else 0))
        if gone:
            b = bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.verts[i] for i in gone], context='VERTS'); b.to_mesh(o.data); b.free()
        if gone or moved: print('[bowl] station,', o.name + ':', len(gone), 'points gone,', len(moved), 'moved')
    for n in ('HutYard_Snow', 'HutYard_Snow_Far'):      # the front of the deck's snow goes under the mountain's
        for v in yard[n].data.vertices:
            if v.co.y > 21.9 and abs(v.co.x) < 10.05 and v.co.z < 0: v.co.z = -.72
    import hub_terrace; hub_terrace.terrace(yard)      # the old left rail opens onto the new terrace. Afterwards: hub_ski.py (skis and boards)
    import hub_flow; hub_flow.flow(yard)      # gates, podium, bell and gong to where they stand now
    for o in yard.values(): shut(o, True)
    B.export_fbx(sorted(yard.values(), key=lambda o: o.name), os.path.join(os.environ.get('HUB_OUT') or HUB, 'HutYard.fbx'))

    out = read('HutOuter'); src = out['HutOuter_Snow'].data; big = max(parts(src), key=len); S_ = set(big)
    W = np.array([(src.vertices[src.loops[i].vertex_index].co.x, src.vertices[src.loops[i].vertex_index].co.y, 1, *src.uv_layers['tex'].data[i].uv, *src.uv_layers['lm'].data[i].uv) for f in src.polygons if f.vertices[0] in S_ for i in f.loop_indices]); C = np.linalg.lstsq(W[:, :3], W[:, 3:], rcond=None)[0]; print('[bowl] snow sheet: pictures fit to', np.abs(W[:, :3] @ C - W[:, 3:]).max(0).round(4))
    close_ridge(out['HutOuter_Snow']); hub_snug.outer(out); moved = 0
    for o in out.values():
        me = o.data; ps = parts(me); big = max(ps, key=len) if o.name == 'HutOuter_Snow' else None; lost = []; normals = [tuple(l.vector) for l in me.corner_normals]; sheet = None
        for p in ps:
            c = [me.vertices[i].co for i in p]; x, z = [sum(q[k] for q in c) / len(c) for k in (0, 1)]
            if p is big: sheet = [tuple(me.vertices[i].co) for i in p]; lost += p; continue
            if outside(x, z) < 3 and (terraced(x, z) or edge(x, z) > FENCE):  # what stood there: the fence comes in to the edge, the rest goes
                lo, hi = [min(q[k] for q in c) for k in (0, 1, 2)], [max(q[k] for q in c) for k in (0, 1, 2)]; wide = max(hi[0] - lo[0], hi[1] - lo[1]); tall = hi[2] - lo[2]
                if terraced(x, z, .4) or any(terraced(*pull(q.x, q.y, FENCE), .4) for q in c) or o.name != 'HutOuter_Timber' or not (wide > 1.2 and tall < .7 or wide < .35 and .5 < tall < 2): lost += p; continue
                if wide < .35:
                    a, b = pull(x, z, FENCE); dy = L.snow_y(a, b) - L.snow_y(x, z)
                    for i in p: me.vertices[i].co += Vector((a - x, b - z, dy))
                else:
                    ax = max(((q - c[0]) for q in c), key=lambda d: d.length).normalized(); far = [q.dot(ax) for q in c]; go = []      # a rail keeps its thickness: each cut moves as one
                    for t in far: m = [q for q, u in zip(c, far) if abs(u - t) < .12]; mx, mz = [sum(q[k] for q in m) / len(m) for k in (0, 1)]; a, b = pull(mx, mz, FENCE); go.append(Vector((a - mx, b - mz, L.snow_y(a, b) - L.snow_y(mx, mz))))
                    for i, d in zip(p, go): me.vertices[i].co += d
            elif L.r_eff(x, z) > 21.2:
                dy = max(level(x, z), ground(x, z)) - L.snow_y(x, z); moved += 1
                for i in p: me.vertices[i].co.z += dy
        if lost:
            gone_ = set(lost); normals = [normals[i] for f in me.polygons if not gone_ & set(f.vertices) for i in f.loop_indices]; b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.verts[i] for i in lost], context='VERTS'); b.to_mesh(me); b.free(); print('[bowl]', o.name, len(lost), 'points gone at the cliff')
        if sheet: lay(o, sheet, C, normals)
    for o in list(out.values()): shut(o, False)
    with bpy.data.libraries.load(tmp) as (src, dst): dst.objects = src.objects
    for t in dst.objects: bpy.context.scene.collection.objects.link(t); out[t.name] = t
    B.export_fbx(sorted(out.values(), key=lambda o: o.name), os.path.join(os.environ.get('HUB_OUT') or HUB, 'HutOuter.fbx')); print('[bowl]', moved, 'loose pieces lifted')
    f = os.path.join(HUB, 'hut_parts.json'); s = open(f, encoding='utf-8').read(); f = os.path.join(os.environ.get('HUB_OUT') or HUB, 'hut_parts.json')
    if 'HutOuter_PylonStone' not in s: s = s.replace('"HutOuter_Stone":', '"HutOuter_PylonStone": "HutStoneOut",\n  "HutOuter_PylonProps": "HutPropsOut",\n  "HutOuter_Stone":', 1); json.loads(s); open(f, 'w', encoding='utf-8', newline='\n').write(s)
    os.remove(tmp)
if __name__ == '__main__': main()
