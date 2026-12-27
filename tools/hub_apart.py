"""Takes faces of the delivered hut that share one place (they flicker) properly apart: whole flat areas step forward, never single corners, so nothing bends.
The larger one stays, the smaller one steps forward or back: the way it already leans; in one plane cloth and snow lie on stone, stone on timber, timber on boards.
3 mm apart (coarse copies 5). The same triangle twice loses one. First the near models, then the coarse copies against them.
bash tools/hub_run.sh hub_apart.py [look]      look: only counts. hub_overlap.py [mm=2 same far all] checks it. HUB_OUT=<folder> writes elsewhere"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bmesh, bpy, numpy as np
from collections import defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from hub_fort import read, HUB
import hub_lib as B
LOOK = 'look' in sys.argv; CAP = .012
RANK = {q: k for k, q in enumerate(('Floor', 'Boards', 'Timber', 'Stone', 'Props', 'Snow', 'Soft', 'Fur'))}
SEE = [Vector((0, 0, 1)), Vector((.8, 0, .6)), Vector((-.8, 0, .6)), Vector((0, .8, .6)), Vector((0, -.8, .6))]


class Set_:
    def __init__(s, objs, free):
        s.objs, s.free = objs, free; s.P, s.F, s.own, s.src = [], [], [], []; s.node = []; at = {}
        for n, o in enumerate(objs):
            me = o.data; ids = []
            for v in me.vertices:
                k = (n, *(round(c, 5) for c in v.co)); i = at.setdefault(k, len(s.P))
                if i == len(s.P): s.P.append(v.co.copy())
                ids.append(i)
            s.node.append(ids); me.calc_loop_triangles()
            for t in me.loop_triangles: s.F.append(tuple(ids[i] for i in t.vertices)); s.own.append(n); s.src.append(t.polygon_index)
        s.normals(); s.patches()

    def normals(s):
        s.N, s.A = [], []
        for a, b, c in s.F: k = (s.P[b] - s.P[a]).cross(s.P[c] - s.P[a]); s.N.append(k.normalized()); s.A.append(k.length / 2)

    def patches(s):      # what hangs together and turns by less than 25 degrees from one face to the next
        par = list(range(len(s.F)))
        def top(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        edge = defaultdict(list); lim = math.cos(math.radians(25))
        for i, f in enumerate(s.F):
            for k in range(3): edge[tuple(sorted((f[k], f[k - 1])))].append(i)
        for L in edge.values():
            for a in L[1:]:
                if s.N[a].dot(s.N[L[0]]) > lim: par[top(a)] = top(L[0])
        s.patch = [top(i) for i in range(len(s.F))]; s.tri = defaultdict(list); s.size = defaultdict(float)
        for i, p in enumerate(s.patch): s.tri[p].append(i); s.size[p] += s.A[i]

    def seen(s, p, n, mm):
        q = n.to_track_quat('Z', 'Y')
        for d in SEE:
            d = q @ d; h, m, _, _ = s.T.ray_cast(p + n * (mm * 1.5), d, 60)
            if h is None or (m.dot(d) < 0 and (h - p).length > .10): return True
        return False

    def pairs(s, mm, which=None):      # {(behind or before, the other): (how far the second lies before the first, area)}
        s.T = BVHTree.FromPolygons(s.P, s.F); out = defaultdict(list); twin = set()
        for i in (range(len(s.F)) if which is None else sorted(which)):
            n, area = s.N[i], s.A[i]
            if area < 2e-6: continue
            a, b, c = (s.P[k] for k in s.F[i])
            for w in ((1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4)):
                p = (a * w[0] + b * w[1] + c * w[2]) / sum(w); done = set()
                for h, m, j, d in s.T.find_nearest_range(p, mm):
                    q = s.patch[j]
                    if j == i or q in done or s.A[j] < 2e-6 or s.N[j].dot(n) < .97 or not (s.own[i] in s.free or s.own[j] in s.free): continue
                    d_ = (h - p).dot(n)
                    if abs(d_) < d * .7 - 1e-7: continue
                    if q == s.patch[i]:
                        if set(s.F[i]) == set(s.F[j]): twin.add(max(i, j))
                        continue
                    if not s.seen(p, n, mm): continue
                    done.add(q); k = (s.patch[i], q); out[k if k[0] < k[1] else k[::-1]].append((d_ if k[0] < k[1] else -d_, area / 4))
        return {k: (sum(d * a for d, a in v) / sum(a for _, a in v), min(d for d, _ in v), max(d for d, _ in v), sum(a for _, a in v)) for k, v in out.items()}, twin

    def rank(s, p): return RANK.get(s.objs[s.own[p]].name.split('_')[1], 2)

    def apart(s, gap, rounds=6):
        which = None; gone = set(); sh = defaultdict(float); first = lambda p: (s.own[p] in s.free, -s.size[p], p)
        for r in range(rounds):
            L, twin = s.pairs(gap * .8, which); gone |= twin; move = defaultdict(float); rule = defaultdict(list); cross = 0
            for (a, b), (m, lo, hi, _) in L.items():      # b lies m before a. The smaller one goes; two that cut through each other meet in a line and stay
                if first(a) > first(b): a, b, m, lo, hi = b, a, -m, -hi, -lo
                if lo < -.0008 and hi > .0008:
                    cross += 1; k = s.rank(b) - s.rank(a)
                    if r < 3 and RANK['Snow'] in (s.rank(a), s.rank(b)) and k: rule[b].append((a, 1, gap - lo) if k > 0 else (a, -1, -gap - hi))      # a drift that dips into the wood lies on it instead
                    continue
                if m > .0004 or m > -.0004 and s.rank(b) >= s.rank(a): rule[b].append((a, 1, gap - lo))
                else: rule[b].append((a, -1, -gap - hi))
            print('[apart] round', r, 'pairs', len(L), 'of them crossing', cross, 'cm2', round(sum(v[3] for v in L.values() if not (v[1] < -.0008 and v[2] > .0008)) * 1e4), 'twins', len(twin), flush=True)
            if r == rounds - 1 or LOOK or not rule:
                for (a, b), (m, lo, hi, ar) in sorted(L.items(), key=lambda q: -q[1][3])[:40 if LOOK else 25]: c = s.P[s.F[s.tri[a if s.size[a] < s.size[b] else b][0]][0]]; print('[apart]   left %6.1f cm2  %s %.0f / %s %.0f  mm %.1f %.1f %.1f  at %.2f %.2f %.2f%s' % (ar * 1e4, s.objs[s.own[a]].name, s.size[a] * 1e4, s.objs[s.own[b]].name, s.size[b] * 1e4, lo * 1e3, m * 1e3, hi * 1e3, c.x, c.z, c.y, '  crossing' if lo < -.0008 and hi > .0008 else ''))
                break
            for p in sorted(rule, key=first):
                up = [move[q] + d for q, w, d in rule[p] if w > 0]; dn = [move[q] + d for q, w, d in rule[p] if w < 0]; move[p] = max(up) if up else min(dn)
                if abs(sh[p] + move[p]) > CAP: move[p] = 0; print('[apart]   too far', s.objs[s.own[p]].name, tuple(round(c, 2) for c in s.P[s.F[s.tri[p][0]][0]]), round(s.size[p] * 1e4), 'cm2')
            which = set()
            for p, d in move.items():
                if abs(d) < 1e-6: continue
                sh[p] += d; vn = defaultdict(Vector)
                for t in s.tri[p]:
                    for v in s.F[t]: vn[v] += s.N[t] * s.A[t]
                for v, n in vn.items():
                    if n.length: s.P[v] = s.P[v] + n.normalized() * d
                which |= set(s.tri[p])
            for a, b in L: which |= set(s.tri[a]) if len(s.tri[a]) < 3000 else set(); which |= set(s.tri[b]) if len(s.tri[b]) < 3000 else set()
            s.normals()
        if LOOK: return set()
        print('[apart] areas moved', len(sh), 'furthest mm', round(max((abs(q) for q in sh.values()), default=0) * 1e3, 1), 'faces dropped', len(gone)); hit = set()
        for n, o in enumerate(s.objs):
            if n not in s.free: continue
            me = o.data; ids = s.node[n]; k = [i for i in range(len(ids)) if (s.P[ids[i]] - me.vertices[i].co).length > 1e-5]; out = {s.src[t] for t in gone if s.own[t] == n}
            if not k and not out: continue
            nor = [tuple(q.vector) for q in me.corner_normals]; hit.add(o)
            for i in k: me.vertices[i].co = s.P[ids[i]]
            if out:
                b = bmesh.new(); b.from_mesh(me); N = b.loops.layers.float_vector.new('nn')
                for l, q in zip((l for f in b.faces for l in f.loops), nor): l[N] = q
                b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.faces[i] for i in out], context='FACES'); b.to_mesh(me); b.free(); nor = [tuple(q.vector) for q in me.attributes['nn'].data]; me.attributes.remove(me.attributes['nn'])
            me.normals_split_custom_set(nor)
        return hit


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); files = {f: read(os.path.join(HUB, f + '.fbx')) for f in ('HutCorner', 'HutRoom', 'HutFine', 'HutShared', 'HutYard', 'HutOuter', 'HutTerrace')}
    every = [o for os_ in files.values() for o in os_.values() if not any(q in o.name for q in ('Glass', 'Fx', 'Wet', 'Pylon'))]; near = [o for o in every if not o.name.endswith('_Far')]; far = {o.name[:-4]: o for o in every if o.name.endswith('_Far')}
    hit = Set_(near, set(range(len(near)))).apart(.003); mixed = [far.get(o.name, o) for o in near]
    hit |= Set_(mixed, {i for i, o in enumerate(mixed) if o.name.endswith('_Far')}).apart(.005); out = os.environ.get('HUB_OUT', HUB)
    if not LOOK:
        for f, os_ in files.items():
            if any(o in hit for o in os_.values()): B.export_fbx(sorted(os_.values(), key=lambda o: o.name), os.path.join(out, f + '.fbx')); print('[apart] wrote', f)
