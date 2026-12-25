"""Finds pieces of the hut that touch nothing: triangles -> connected pieces -> groups that touch within 6 mm -> how far each group is from the rest.
bash tools/hub_run.sh hub_hut.py all=1 nopack=1   (all=1: nothing trimmed away, so a gap is a real one), then
bash tools/hub_run.sh hub_float.py [least gap in cm]      Unity hub-local metres are printed (x right, y up, z forward)."""
import bpy, sys, os, collections, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_layout as L
arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
EPS, LEAST = .006, float(arg[0]) / 100 if arg else .015
bpy.ops.wm.open_mainfile(filepath=os.path.join(L.WORK, 'corner', 'hut.blend')); isl = []
def tops(par):
    def top(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    return top
for o in bpy.context.scene.objects:
    if o.type != 'MESH' or o.get('cell') == 'Skin' or o.name.startswith('HutAll_Fx'): continue      # sparks and dust are meant to float
    me = o.data; me.calc_loop_triangles(); M = np.array(o.matrix_world); v = np.array([q.co for q in me.vertices]) @ M[:3, :3].T + M[:3, 3]; t = np.array([q.vertices for q in me.loop_triangles])
    _, first, inv = np.unique(np.round(v * 2000).astype(np.int64), axis=0, return_index=True, return_inverse=True); tt = inv.ravel()[t]; par = list(range(len(first))); top = tops(par)
    for a, c, d in tt: x = top(a); par[top(c)] = x; par[top(d)] = x
    lab = np.array([top(a) for a in tt[:, 0]])
    for l in np.unique(lab): T = tt[lab == l]; u, ii = np.unique(T, return_inverse=True); isl.append((o.name, v[first[u]], ii.reshape(-1, 3)))
trees = [BVHTree.FromPolygons([tuple(p) for p in P], [tuple(int(q) for q in f) for f in F], epsilon=0) for _, P, F in isl]
lo = np.array([P.min(0) for _, P, _ in isl]) - EPS; hi = np.array([P.max(0) for _, P, _ in isl]) + EPS; par = list(range(len(isl))); top = tops(par)
def near(i, j):
    P, Q = isl[i][1], isl[i][2]; c = [P]
    if len(Q) < 400: c += [(P[Q[:, 0]] + P[Q[:, 1]] + P[Q[:, 2]]) / 3] + [(P[Q[:, a]] + P[Q[:, b]]) / 2 for a, b in ((0, 1), (1, 2), (0, 2))]
    for p in np.concatenate(c):
        if (p < lo[j] - EPS).any() or (p > hi[j] + EPS).any(): continue
        if trees[j].find_nearest(Vector(p), EPS)[0] is not None: return True
    return False
for i in range(len(isl)):
    for j in np.where(((lo[i] <= hi) & (hi[i] >= lo)).all(1))[0]:
        if j <= i or top(i) == top(j): continue
        if trees[i].overlap(trees[j]) or near(i, j) or near(j, i): par[top(i)] = top(j)
g = collections.defaultdict(list)
for i in range(len(isl)): g[top(i)].append(i)
gs = sorted(g.values(), key=lambda q: -sum(len(isl[i][2]) for i in q)); print(len(isl), 'pieces', len(gs), 'groups'); n = 0
for q in gs[1:]:
    P = np.concatenate([isl[i][1] for i in q]); c = (P.min(0) + P.max(0)) / 2; s = P.max(0) - P.min(0); d = 9; w = ''; own = set(q)
    for j in range(len(isl)):
        if j in own or (P.min(0) - hi[j] > d).any() or (lo[j] - P.max(0) > d).any(): continue
        for p in P[::max(1, len(P) // 200)]:
            r = trees[j].find_nearest(Vector(p), d)
            if r[0] is not None and r[3] < d: d = r[3]; w = isl[j][0]
    if d > LEAST: n += 1; print(f"FLOATS {d * 100:5.1f} cm  at x {c[0]:6.2f} y {c[2]:5.2f} z {c[1]:6.2f}  size {s[0]:.2f} {s[2]:.2f} {s[1]:.2f}  {','.join(sorted(set(isl[i][0] for i in q)))} (next: {w})")
print(n, 'groups float')
