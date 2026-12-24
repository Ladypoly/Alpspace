"""Scan the real slope for the hut's table model: height and rock mask on a 4 m grid, the run's line, the village houses.
blender -b --factory-startup --python tools/hub_table_scan.py    reads output/village/village.blend, writes output/hub/corner/table_scan.npz"""
import bpy, os, sys, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_layout as L
bpy.ops.wm.open_mainfile(filepath=os.path.join(L.ROOT, 'output', 'village', 'village.blend')); V, F, K = [], [], []; b = 0
for o in bpy.data.objects:
    if o.type != 'MESH' or o.name.rsplit('_', 1)[0] not in ('Terrain', 'Rocks'): continue
    me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); M = np.array(o.matrix_world); v = v @ M[:3, :3].T + M[:3, 3]; V.append(v); me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int64); me.loop_triangles.foreach_get('vertices', t); F.append(t.reshape(-1, 3) + b); K += [o.name[0] == 'R'] * len(me.loop_triangles); b += len(v)
V = np.concatenate(V); F = np.concatenate(F); T = BVHTree.FromPolygons(V.tolist(), F.tolist()); xs = np.arange(-340, 341, 4.0); ys = np.arange(-20, -2521, -4.0); H = np.full((len(ys), len(xs)), np.nan, np.float32); R = np.zeros(H.shape, bool)
for j, y in enumerate(ys):
    for i, x in enumerate(xs):
        h = T.ray_cast(Vector((x, y, 500)), Vector((0, 0, -1)))
        if h[0]: H[j, i] = h[0].z; R[j, i] = K[h[2]]
c = json.load(open(os.path.join(L.ROOT, 'Assets', 'Alpspace', 'Village', 'course.json'))); print({k: (type(v).__name__, str(v)[:160]) for k, v in c.items()})
np.savez(os.path.join(L.WORK, 'corner', 'table_scan.npz'), H=H, R=R, xs=xs, ys=ys); print('scan', H.shape, 'hit', np.isfinite(H).mean().round(3), np.nanmin(H), np.nanmax(H))
