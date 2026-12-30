"""Opens the front rail of the terrace between two posts (hub_terrace.DIVE), where one jumps down into the run-out of the trick ramp. Edits the delivered HutTerrace.fbx in place, once; its light stays.
bash tools/hub_run.sh hub_dive.py          afterwards hub_collision.py (its rail comes from hub_terrace.solids)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import hub_lib as B, hub_terrace as T
from hub_fort import read, HUB
X0, X1 = T.DIVE; Z = T.railing()[-1][1]; bpy.ops.wm.read_factory_settings(use_empty=True); all_ = read(os.path.join(HUB, 'HutTerrace.fbx'))
for n, o in sorted(all_.items()):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); seen = set(); hit = 0; rail = set()
    near = lambda v: abs(v.co.y - Z) < .24 and .012 < v.co.z < 1.35
    for v in bm.verts:      # whole pieces that lie in the rail and reach into the gap
        if v.index in seen or not near(v): continue
        todo, part = [v], []; seen.add(v.index)
        while todo:
            q = todo.pop(); part.append(q)
            for e in q.link_edges:
                w = e.other_vert(q)
                if w.index not in seen: seen.add(w.index); todo.append(w)
        xs = [q.co.x for q in part]
        if all(abs(q.co.y - Z) < .30 and q.co.z < 1.4 for q in part) and max(xs) > X0 + .02 and min(xs) < X1 - .02 and max(q.co.z for q in part) > .15: rail |= set(part)
    faces = [f for f in bm.faces if all(v in rail for v in f.verts)]; cut = 0
    for x in (X0, X1):
        geom = list({v for f in faces for v in f.verts}) + list({e for f in faces for e in f.edges}) + faces; r = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(x, 0, 0), plane_no=(1, 0, 0), dist=1e-4); faces = [f for f in r['geom'] if isinstance(f, bmesh.types.BMFace)]; cut += sum(isinstance(q, bmesh.types.BMEdge) for q in r['geom_cut'])
    dead = [f for f in faces if X0 - 1e-3 < f.calc_center_median().x < X1 + 1e-3]; lay = bm.loops.layers.uv.active; k = len(dead); bmesh.ops.delete(bm, geom=dead, context='FACES')
    ends = [e for e in bm.edges if e.is_boundary and abs(e.verts[0].co.y - Z) < .3 and any(abs(e.verts[0].co.x - x) < 2e-3 and abs(e.verts[1].co.x - x) < 2e-3 for x in (X0, X1)) and e.verts[0].co.z > .3]
    new = bmesh.ops.holes_fill(bm, edges=ends, sides=0)['faces'] if ends else []
    for f in new:       # the cut wood takes the picture and the light of the wood beside it
        f.normal_update(); out = -1 if abs(f.calc_center_median().x - X1) < .1 else 1
        if f.normal.x * out < 0: f.normal_flip()
        for l in f.loops:
            other = next((q for q in l.vert.link_loops if q.face not in new), None)
            if other:
                f.material_index = other.face.material_index
                for u in bm.loops.layers.uv.values(): l[u].uv = other[u].uv
                for u in bm.loops.layers.color.values(): l[u] = other[u]
                for u in bm.loops.layers.float_color.values(): l[u] = other[u]
    bm.verts.index_update(); loose = [v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm, geom=loose, context='VERTS'); bm.to_mesh(o.data); bm.free(); o.data.update(); print('[dive]', n, 'faces out', k, 'cut edges', cut, 'ends closed', len(new))
out = os.environ.get('HUB_OUT', HUB); os.makedirs(out, exist_ok=True); B.export_fbx(sorted(all_.values(), key=lambda o: o.name), os.path.join(out, 'HutTerrace.fbx'))
