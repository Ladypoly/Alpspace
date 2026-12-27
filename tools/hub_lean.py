"""Takes triangles out of small, dense things where nobody can see it: a corner is pulled onto its neighbour only inside one piece of both uv maps, only when its colour is the
same, and only while the surface moves by less than `tol` (metres). Normals, uv and light map places of all corners that stay are untouched, so nothing has to be baked anew.
lean(object, tol) -> (triangles before, after)."""
import heapq, math
import bpy
from mathutils import Vector


def lean(o, tol=.0016, dense=1500):
    me = o.data; me.calc_loop_triangles(); tx, lm, col = me.uv_layers['tex'].data, me.uv_layers['lm'].data, me.color_attributes['tint']; per = col.domain == 'CORNER'; cn = me.corner_normals; V = [v.co.copy() for v in me.vertices]; T = []; C = []
    for t in me.loop_triangles: T.append(list(t.vertices)); C.append([(tuple(tx[i].uv), tuple(lm[i].uv), tuple(col.data[i if per else me.loops[i].vertex_index].color), tuple(cn[i].vector)) for i in t.loops])
    at = [set() for _ in V]
    for k, t in enumerate(T):
        for i in t: at[i].add(k)
    par = list(range(len(V)))
    def top(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for t in T: par[top(t[0])] = top(t[1]); par[top(t[1])] = top(t[2])
    area = {}; num = {}
    def nor(a, b, c): return (b - a).cross(c - a)
    for t in T: k = top(t[0]); area[k] = area.get(k, 0) + nor(*[V[i] for i in t]).length / 2; num[k] = num.get(k, 0) + 1
    was = len(T); same = lambda a, b: max(abs(p - q) for p, q in zip(a[0] + a[1], b[0] + b[1])) < 1e-5 and max(abs(p - q) for p, q in zip(a[2], b[2])) < .05 and sum(p * q for p, q in zip(a[3], b[3])) > .995
    corner = lambda k, i: C[k][T[k].index(i)]
    def best(v):
        fs = at[v]
        if len(fs) < 3: return None
        c = [corner(k, v) for k in fs]
        if any(not same(c[0], q) for q in c[1:]): return None
        ring = {}
        for k in fs:
            for i in T[k]:
                if i != v: ring.setdefault(i, []).append(k)
        if any(len(ks) != 2 for ks in ring.values()): return None      # an open edge
        out = None
        for u, (a, b) in ring.items():
            ca, cb = corner(a, u), corner(b, u)
            if not same(ca, cb) or max(abs(p - q) for p, q in zip(ca[2], c[0][2])) > .12: continue
            if len({i for k in at[u] for i in T[k]} & set(ring)) != 3: continue      # u itself and the two corners the edge's triangles share
            l = (V[u] - V[v]).length; turn = 1 - max(-1, min(1, sum(p * q for p, q in zip(ca[3], c[0][3])))); e = l * turn * .2
            for k in fs:
                if k in (a, b): continue
                P = [V[u] if i == v else V[i] for i in T[k]]; n0, n1 = nor(*[V[i] for i in T[k]]), nor(*P); s = n1.length
                if s < 1e-10 or n0.length < 1e-12 or n0.dot(n1) < .85 * n0.length * s: e = 9; break
                h = max((P[i] - P[i - 1]).length for i in range(3))
                if s / (h * h) < .02: e = 9; break
                e = max(e, abs((V[v] - P[0]).dot(n1)) / s)
            if e < tol and (out is None or e < out[0]): out = (e, u)
        return out
    done = [False] * len(V); H = []; mark = [0] * len(V)
    for v in range(len(V)):
        if at[v] and num[top(v)] / max(area[top(v)], 1e-9) > dense:
            b = best(v)
            if b: heapq.heappush(H, (b[0], v, 0))
    dead = set()
    while H:
        e, v, m = heapq.heappop(H)
        if done[v] or m != mark[v]: continue
        b = best(v)
        if not b: continue
        if b[0] > e + 1e-6: heapq.heappush(H, (b[0], v, m)); continue
        u = b[1]; ring = {i for k in at[v] for i in T[k]} - {v}; edge = [k for k in at[v] if u in T[k]]; new = corner(edge[0], u)
        for k in edge:
            dead.add(k)
            for i in T[k]:
                if i != v: at[i].discard(k)
        for k in at[v]:
            if k in dead: continue
            j = T[k].index(v); T[k][j] = u; C[k][j] = new; at[u].add(k)
        at[v] = set(); done[v] = True
        for i in ring:
            mark[i] += 1; b = best(i)
            if b: heapq.heappush(H, (b[0] + e * .5, i, mark[i]))
    keep = [k for k in range(len(T)) if k not in dead]
    if len(keep) == was: return was, was
    ix = {}; F = [[ix.setdefault(i, len(ix)) for i in T[k]] for k in keep]; n = bpy.data.meshes.new(me.name); n.from_pydata([V[i] for i in ix], [], F)
    for l in me.uv_layers: n.uv_layers.new(name=l.name)
    ca = n.color_attributes.new('tint', col.data_type, 'CORNER')
    for m in me.materials: n.materials.append(m)
    L = [c for k in keep for c in C[k]]
    for i, c in enumerate(L): n.uv_layers['tex'].data[i].uv = c[0]; n.uv_layers['lm'].data[i].uv = c[1]; ca.data[i].color = c[2]
    n.color_attributes.active_color = ca; n.color_attributes.render_color_index = 0; n.polygons.foreach_set('use_smooth', [True] * len(F)); n.normals_split_custom_set([c[3] for c in L]); name = me.name; o.data = n; bpy.data.meshes.remove(me); n.name = name
    return was, len(keep)
