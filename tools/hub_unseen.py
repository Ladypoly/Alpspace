"""Where one walks against or onto something nobody sees, and where one sinks into what one sees: heights of the colliders against the heights of the models, from above, on a grid.
bash tools/hub_run.sh hub_unseen.py [x0 x1 y0 y1 step]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import hub_layout as L, hub_fort as FT
a = sys.argv[sys.argv.index('--') + 1:]; x0, x1, y0, y1, st = [float(q) for q in a] if len(a) == 5 else (-11, 15, 11, 21, .5)
bpy.ops.wm.read_factory_settings(use_empty=True)
def tree(objs):
    v, f = [], []
    for o in objs: n = len(v); v += [o.matrix_world @ q.co for q in o.data.vertices]; f += [[n + i for i in q.vertices] for q in o.data.polygons]
    return BVHTree.FromPolygons(v, f)
import re
H = L.OUT
seen = {}
for n in ('HutYard', 'HutOuter', 'HutTerrace', 'HutTable'):
    if os.path.exists(os.path.join(H, n + '.fbx')): seen.update({k: o for k, o in FT.read(os.path.join(H, n + '.fbx')).items() if not k.endswith('_Far')})
print('[unseen] models', sorted(seen))
col = FT.read(os.path.join(H, 'HubCollision.fbx')); print('[unseen] colliders', sorted(col)); S, F, C = tree(seen.values()), tree([o for n, o in col.items() if 'Floor' in n]), tree([o for n, o in col.items() if 'Solid' in n])
def top(t, x, y, z=2.2): h = t.ray_cast(Vector((x, y, z)), Vector((0, 0, -1)), 6)[0]; return h.z if h else None
nx, ny = int((x1 - x0) / st) + 1, int((y1 - y0) / st) + 1
print('[unseen] floor above what one sees, cm (. = within 4); S: a solid with nothing to see', 'x from', x0, 'step', st)
for j in range(ny - 1, -1, -1):
    y = y0 + j * st; row = []
    for i in range(nx):
        x = x0 + i * st; s, f, c = top(S, x, y), top(F, x, y), top(C, x, y); hi = max(q for q in (f, c, -9) if q is not None); d = (hi - s) * 100 if s is not None else None
        row.append('  ?' if d is None else ('  .' if abs(d) < 4 else ('S' if c is not None and c >= (f if f is not None else -9) else ' ') + f'{max(-99, min(99, round(d))):>2}'))
    print(f'{y:6.2f}', ' '.join(row))
