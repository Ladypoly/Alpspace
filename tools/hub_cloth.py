"""Cloth and card trees that move in the wind: every sheet gets a back of its own, facing the other way in the very same place, so that their material can leave out what is seen from
behind. Before, front and back of a flag lay a few millimetres apart and both were drawn from both sides: they flickered from further off.
Works on the delivered models and may run again. bash tools/hub_run.sh hub_cloth.py (after hub_tableout.py)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, hub_layout as L, hub_lib as B, hub_wear as WR, hub_fort as FT
from mathutils.bvhtree import BVHTree

def backs(o):
    me = o.data; ps = WR.pieces(me); own = {i: k for k, p in enumerate(ps) for i in p}; t = BVHTree.FromPolygons([v.co for v in me.vertices], [list(p.vertices) for p in me.polygons]); A = [0] * len(ps); has = [0] * len(ps); wrong = [0] * len(ps)
    for p in me.polygons:
        k = own[p.vertices[0]]; A[k] += p.area; got = [(loc - p.center).dot(p.normal) for loc, no, j, d in t.find_nearest_range(p.center, .03) if own[me.polygons[j].vertices[0]] != k and no.dot(p.normal) < -.7]
        if got: has[k] += p.area; wrong[k] += p.area * (max(got, key=abs) > 5e-4)
    nor = [tuple(q.vector) for q in me.corner_normals]; uvs = [[tuple(q.uv) for q in l.data] for l in me.uv_layers]; cols = [[tuple(q.color) for q in a.data] for a in me.color_attributes]; V = [tuple(v.co) for v in me.vertices]; F = []; src = []; N = []; single = turned = 0
    for p in me.polygons:
        k = own[p.vertices[0]]; li = list(p.loop_indices); vi = list(p.vertices); flip = wrong[k] > .5 * A[k]; turned += flip
        a = (vi[::-1], li[::-1], -1) if flip else (vi, li, 1); F.append(a[0]); src += a[1]; up = abs(sum(b * c for b, c in zip(nor[li[0]], p.normal))) < .5; N += [tuple((1 if up else a[2]) * c for c in nor[i]) for i in a[1]]  # firs are lit as a whole, from above: their normals stay
    m = len(V); again = {}
    for p in me.polygons:
        k = own[p.vertices[0]]
        if has[k] > .4 * A[k]: continue
        single += 1; f = []
        for i in reversed(list(p.vertices)):
            if i not in again: again[i] = len(V); V.append(V[i])
            f.append(again[i])
        F.append(f); li = list(p.loop_indices)[::-1]; src += li; up = abs(sum(b * c for b, c in zip(nor[li[0]], p.normal))) < .5; N += [tuple(c if up else -c for c in nor[i]) for i in li]
    if not single and not turned: return 0, 0
    new = bpy.data.meshes.new(me.name); new.from_pydata(V, [], F)
    for l, u in zip(me.uv_layers, uvs): new.uv_layers.new(name=l.name).data.foreach_set('uv', [c for i in src for c in u[i]])
    for a, c in zip(me.color_attributes, cols): new.color_attributes.new(a.name, a.data_type, 'CORNER').data.foreach_set('color', [x for i in src for x in c[i]])
    for q in me.materials: new.materials.append(q)
    new.polygons.foreach_set('use_smooth', [True] * len(F)); new.update(); new.normals_split_custom_set(N); o.data = new; return single, turned

if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for f in ('HutYard', 'HutTerrace'):
        p = os.path.join(L.OUT, f + '.fbx'); g = FT.read(p); did = 0
        for n, o in g.items():
            if 'Sway' in n: assert all(a.domain == 'CORNER' for a in o.data.color_attributes); a, b = backs(o); did += a + b; print('[cloth]', f, n, 'backs made', a, 'turned', b, 'faces now', len(o.data.polygons))
        if did: B.export_fbx(sorted(g.values(), key=lambda o: o.name), p)
