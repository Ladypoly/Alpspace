"""Faces of the delivered hut that lie in the same place looking the same way (they flicker) and pieces that hang in the air.
bash tools/hub_run.sh hub_overlap.py [mm=1.2] [same] [far] [all] [fix]      same: also inside one piece; far: the coarse copies; all: the whole list; fix: the one in front steps another 2.5 mm forward there; where neither is, cloth and snow before stone,
stone before timber, timber before boards, else the smaller one; far copies with it; writes the files it touched"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import hub_lib as B
HUB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'Assets', 'Alpspace', 'Hub'); MM = next((float(a[3:]) for a in sys.argv if a.startswith('mm=')), 1.2) / 1000; FIX = 'fix' in sys.argv; SAME = 'same' in sys.argv; FAR = 'far' in sys.argv; TOP = 400 if 'all' in sys.argv else 45
V, F, own, piece, home, obs, files = [], [], [], [], [], [], {}; np_ = 0; bpy.ops.wm.read_factory_settings(use_empty=True)
for f in ('HutCorner', 'HutRoom', 'HutFine', 'HutShared', 'HutTable', 'HutYard', 'HutOuter', 'HutTerrace'):
    was = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(HUB, f + '.fbx'), colors_type='LINEAR'); files[f] = [o for o in bpy.data.objects if o not in was and o.type == 'MESH']
    for o in files[f]: o.data.transform(Matrix.Rotation(math.pi, 4, 'Z') @ o.matrix_world); o.matrix_world = Matrix()
    for o in files[f]:
        if o.name.endswith('_Far') != FAR and (not FAR or files[f] and any(q.name == o.name + '_Far' for q in files[f])) or any(q in o.name for q in ('Glass', 'Fx', 'Wet', 'Pylon')): continue
        me = o.data; b = len(V); V += [v.co.copy() for v in me.vertices]; home += [(len(obs), i) for i in range(len(me.vertices))]; me.calc_loop_triangles(); at = {}; par = list(range(len(me.vertices)))
        def top(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        for i, v in enumerate(me.vertices): k = tuple(round(c, 5) for c in v.co); par[top(i)] = top(at.setdefault(k, i))
        for e in me.edges: par[top(e.vertices[0])] = top(e.vertices[1])
        num = {}; n = len(obs); obs.append(o)
        for t in me.loop_triangles: F.append(tuple(i + b for i in t.vertices)); own.append(n); piece.append(num.setdefault(top(t.vertices[0]), np_ + len(num)))
        np_ += len(num)
T = BVHTree.FromPolygons(V, F); name = lambda i: obs[own[i]].name; nor = []; size = np.zeros(np_)
for i, (a, b, c) in enumerate(F): k = (V[b] - V[a]).cross(V[c] - V[a]); nor.append((k.normalized(), k.length / 2)); size[piece[i]] += k.length / 2
print('@ triangles', len(F), 'pieces', np_)
SEE = [Vector((0, 0, 1)), Vector((.8, 0, .6)), Vector((-.8, 0, .6)), Vector((0, .8, .6)), Vector((0, -.8, .6))]
def seen_at(p, n):
    q = n.to_track_quat('Z', 'Y')
    for d in SEE:
        d = q @ d; h, m, _, _ = T.ray_cast(p + n * (MM * 1.5), d, 60)
        if h is None or (m.dot(d) < 0 and (h - p).length > .10): return True
    return False
hits = {}; step = {}; RANK = {q: k for k, q in enumerate(('Floor', 'Boards', 'Timber', 'Stone', 'Props', 'Snow', 'Soft', 'Fur'))}
def front(i): return (-RANK.get(name(i).split('_')[1], 2), size[piece[i]], -piece[i])      # who steps forward: the lowest
for i, (a, b, c) in enumerate(F):
    n, area = nor[i]
    if area < 2e-6 or 'HutTable' in name(i): continue
    for w in ((1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4)):
        s = sum(w); p = (V[a] * w[0] + V[b] * w[1] + V[c] * w[2]) / s; done = set()
        for h, m, j, d in T.find_nearest_range(p, MM):
            if j != i and (piece[j] != piece[i] or SAME) and nor[j][1] > 2e-6 and nor[j][0].dot(n) > .97 and piece[j] not in done and abs((h - p).dot(n)) > d * .7 - 1e-7 and seen_at(p, n):
                done.add(piece[j]); k = tuple(sorted((piece[i], piece[j]))); q = hits.setdefault(k, [0, Vector(), 0, name(i), name(j), n]); q[0] += area / 4 if size[piece[i]] <= size[piece[j]] else 0; q[1] += p; q[2] += 1
                d_ = (h - p).dot(n); small = j if d_ > .0003 else i if d_ < -.0003 else i if front(i) < front(j) else j
                for v in F[small]: step.setdefault((v, tuple(round(x, 1) for x in nor[small][0])), nor[small][0])
L = sorted(hits.values(), key=lambda q: -q[0]); look = lambda n: 'up' if n.z > .7 else 'down' if n.z < -.7 else 'right' if n.x > .7 else 'left' if n.x < -.7 else 'front' if n.y > 0 else 'back'
print('@ pairs of pieces with faces in one place', len(L), 'cm2 in all', round(sum(q[0] for q in L) * 1e4))
for a, p, k, x, y, n in L[:TOP]: p = p / k; print('@ %7.1f cm2  at %6.2f %5.2f %6.2f  %s / %s look %s' % (a * 1e4, p.x, p.z, p.y, x, y, look(n)))
# what hangs in the air: pieces grouped by touching (cutting each other, or within 4 mm)
par = list(range(np_))
def top(a):
    while par[a] != a: par[a] = par[par[a]]; a = par[a]
    return a
for i, j in T.overlap(T):
    if piece[i] != piece[j]: par[top(piece[i])] = top(piece[j])
for i, t in enumerate(F):
    for v in t:
        for h, m, j, d in T.find_nearest_range(V[v], .004):
            if piece[j] != piece[i]: par[top(piece[i])] = top(piece[j])
g = {}
for i, t in enumerate(F): g.setdefault(top(piece[i]), []).append(i)
G = sorted(g.values(), key=len, reverse=True); print('@ groups', len(G), 'largest', len(G[0]))
for q in G[1:60]:
    vs = [V[v] for i in q for v in F[i]]; lo = [min(v[k] for v in vs) for k in range(3)]; hi = [max(v[k] for v in vs) for k in range(3)]; I = set(q); gap = 9
    for v in vs[::max(1, len(vs) // 60)]:
        for h, m, j, d in T.find_nearest_range(v, .3):
            if j not in I: gap = min(gap, d)
    print('@  in the air: %d triangles %s  x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f  gap %s cm' % (len(q), '/'.join(sorted({name(i) for i in q})), lo[0], hi[0], lo[2], hi[2], lo[1], hi[1], 'over 30' if gap > 1 else round(gap * 100, 1)))
if FIX:
    touched = set(); far = {o.name: o for os_ in files.values() for o in os_ if o.name.endswith('_Far')}; moved = {}
    for (v, _), n in step.items(): o, i = home[v]; moved.setdefault(o, []).append((obs[o].data.vertices[i].co.copy(), n)); obs[o].data.vertices[i].co += n * .0025; touched.add(o)
    for o, L_ in moved.items():      # the far copy keeps what is left of the same corners
        q = far.get(obs[o].name + '_Far')
        if not q: continue
        t = KDTree(len(L_)); [t.insert(p, k) for k, (p, _) in enumerate(L_)]; t.balance()
        for v in q.data.vertices:
            _, k, d = t.find(v.co)
            if d < .002: v.co += L_[k][1] * .0025
    for f, os_ in files.items():
        if any(obs[o] in os_ for o in touched): B.export_fbx(sorted(os_, key=lambda o: o.name), os.path.join(HUB, f + '.fbx')); print('@ wrote', f)
