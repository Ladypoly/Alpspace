"""Takes faces of the delivered hut that share one place (they flicker) properly apart: whole flat areas step forward, never single corners, so nothing bends.
The larger one stays, the smaller one steps forward or back: the way it already leans; in one plane cloth and snow lie on stone, stone on timber, timber on boards.
3 mm apart (coarse copies 5). The same triangle twice loses one. First the near models, then the coarse copies against them.
bash tools/hub_run.sh hub_apart.py [look]      look: only counts. hub_overlap.py [mm=2 same far all] checks it. HUB_OUT=<folder> writes elsewhere"""
import time, math, os, sys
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
        print('[apart] areas moved', len(sh), 'furthest mm', round(max((abs(q) for q in sh.values()), default=0) * 1e3, 1), 'faces dropped', len(gone))
        return s.back(gone)

    def back(s, gone=()):
        hit = set()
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

    def local(s, p, faces=None):      # what overlaps round one area, in cm2
        W = faces; T = s.T; P = [s.P[v] for i in W for v in s.F[i]]; F = [(3 * k, 3 * k + 1, 3 * k + 2) for k in range(len(W))]; B_ = BVHTree.FromPolygons(P, F); tot = 0
        for i in W:
            n, area = s.N[i], s.A[i]
            if area < 2e-6: continue
            a, b, c = (s.P[k] for k in s.F[i])
            for w in ((1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4)):
                q = (a * w[0] + b * w[1] + c * w[2]) / sum(w)
                for h, m, j, d in B_.find_nearest_range(q, s.mm):
                    j = W[j]
                    if j == i or s.patch[j] == s.patch[i] or s.A[j] < 2e-6 or s.N[j].dot(n) < .97 or not (s.own[i] in s.free or s.own[j] in s.free): continue
                    if abs((h - q).dot(n)) < d * .7 - 1e-7 or not s.seen(q, n, s.mm): continue
                    tot += area / 4 * 1e4; break
        return tot

    def settle(s, mm, most, least=1.0):
        """The stubborn ones, one at a time: tries where an area can go, as a whole or only the corners that lie too close, and keeps the best."""
        s.mm = mm; L, _ = s.pairs(mm); done = 0; t0 = time.time(); print('[settle] pairs', len(L), 'cm2', round(sum(v[3] for v in L.values()) * 1e4), flush=True); box = np.array([[[min(s.P[v][k] for v in f) for k in range(3)], [max(s.P[v][k] for v in f) for k in range(3)]] for f in s.F])
        for (a, b), (_, _, _, ar) in sorted(L.items(), key=lambda q: -q[1][3]):
            if ar * 1e4 < least or time.time() - t0 > 240: continue
            best = None
            for p, o in ((a, b), (b, a)) if s.size[a] < s.size[b] else ((b, a), (a, b)):
                if s.own[p] not in s.free: continue
                t = np.array(s.tri[p]); q = np.array(s.tri[o]); lo = np.maximum(box[t, 0].min(0), box[q, 0].min(0)) - .04; hi = np.minimum(box[t, 1].max(0), box[q, 1].max(0)) + .04; W = [int(i) for i in np.nonzero(((box[:, 0] < hi) & (box[:, 1] > lo)).all(1))[0]]
                if len(W) > 6000: continue
                vn = defaultdict(Vector)
                for i in s.tri[p]:
                    for v in s.F[i]: vn[v] += s.N[i] * s.A[i]
                vn = {v: n.normalized() for v, n in vn.items() if n.length}; old = {v: s.P[v].copy() for v in vn}; was = s.local(p, W); T = BVHTree.FromPolygons(s.P, [s.F[i] for i in s.tri[o]]); near = {}
                for v, n in vn.items():
                    h, m, _, d = T.find_nearest(s.P[v], .05)
                    if h is not None and (h - s.P[v]).length < .05 and abs((s.P[v] - h).dot(m)) > .8 * d - 1e-6: near[v] = (s.P[v] - h).dot(m), m
                part = [i for i in W if any(v in vn for v in s.F[i])]; keep = {i: (s.N[i], s.A[i]) for i in part}
                if best is None: best = (was, None, None, 0); base = was
                for kind, d in [('all', q * sg) for q in (.003, .005, .007, .009, .012, .015) if q <= most for sg in (1, -1)] + [(k, q) for k in ('split', 'over', 'under') for q in (.005, .008, .012) if near and q <= most]:
                    if kind == 'all': new = {v: old[v] + n * d for v, n in vn.items()}
                    else:
                        new = {}
                        for v, (h, m) in near.items():
                            if abs(h) < d or kind == 'over' and -.03 < h < d or kind == 'under' and -d < h < .03:
                                g = d if kind == 'over' or kind == 'split' and h > 0 else -d; new[v] = old[v] + m * (g - h)
                    if not new or max((new[v] - old[v]).length for v in new) > most * 1.4: continue
                    for v, c in new.items(): s.P[v] = c
                    for i in part: x, y, z = (s.P[v] for v in s.F[i]); k = (y - x).cross(z - x); s.N[i] = k.normalized(); s.A[i] = k.length / 2
                    turn = any(s.N[i].dot(keep[i][0]) < .8 for i in part if keep[i][1] > 1e-4); c = s.local(p, W) - was + base + abs(d) * 200 + (1e6 if turn else 0)
                    if c < best[0] - .5: best = (c, new, (p, kind, d), was)
                    for v in new: s.P[v] = old[v]
                    for i, (n, g) in keep.items(): s.N[i], s.A[i] = n, g
                if best[1] and best[0] < .15 * base: break
            if best and best[1]:
                p, kind, d = best[2]; done += 1
                for v, c in best[1].items(): s.P[v] = c
                s.normals()
                if ar > 20e-4: c = s.P[s.F[s.tri[p][0]][0]]; print('[settle] %6.1f -> %6.1f  %s %s %.0f mm  at %.2f %.2f %.2f' % (base, best[0], s.objs[s.own[p]].name, kind, d * 1e3, c.x, c.z, c.y), flush=True)
            elif best and ar > 20e-4: c = s.P[s.F[s.tri[a][0]][0]]; print('[settle] %6.1f stays  %s / %s  at %.2f %.2f %.2f' % (base, s.objs[s.own[a]].name, s.objs[s.own[b]].name, c.x, c.z, c.y), flush=True)
        L, _ = s.pairs(mm); print('[settle] put right', done, 'left', len(L), 'cm2', round(sum(v[3] for v in L.values()) * 1e4), 'seconds', round(time.time() - t0), flush=True); return s.back()


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); files = {f: read(os.path.join(HUB, f + '.fbx')) for f in ('HutCorner', 'HutRoom', 'HutFine', 'HutShared', 'HutYard', 'HutOuter', 'HutTerrace')}
    every = [o for os_ in files.values() for o in os_.values() if not any(q in o.name for q in ('Glass', 'Fx', 'Wet', 'Pylon'))]; near = [o for o in every if not o.name.endswith('_Far')]; far = {o.name[:-4]: o for o in every if o.name.endswith('_Far')}
    if 'rest' in sys.argv:
        n = [far.get(o.name, o) for o in near]; q = Set_(near, set(range(len(near)))) if 'near' in sys.argv else Set_(n, {i for i, o in enumerate(n) if o.name.endswith('_Far')}); hit = set()
        for k in range(2): hit |= q.settle(.0022, .010 if 'near' in sys.argv else .016)
        out = os.environ.get('HUB_OUT', HUB)
        for f, os_ in files.items():
            if any(o in hit for o in os_.values()): B.export_fbx(sorted(os_.values(), key=lambda o: o.name), os.path.join(out, f + '.fbx')); print('[apart] wrote', f)
        sys.exit()
    hit = Set_(near, set(range(len(near)))).apart(.003); mixed = [far.get(o.name, o) for o in near]
    hit |= Set_(mixed, {i for i, o in enumerate(mixed) if o.name.endswith('_Far')}).apart(.005); out = os.environ.get('HUB_OUT', HUB)
    if not LOOK:
        for f, os_ in files.items():
            if any(o in hit for o in os_.values()): B.export_fbx(sorted(os_.values(), key=lambda o: o.name), os.path.join(out, f + '.fbx')); print('[apart] wrote', f)
