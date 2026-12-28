"""What stands on or over the round table indoors: every loose piece of every hut model there. bash tools/hub_run.sh hub_ontable.py"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, hub_layout as L, hub_wear as WR, hub_fort as FT
from mathutils import Vector
tx, ty = L.TABLE; bpy.ops.wm.read_factory_settings(use_empty=True)
for f in sorted(os.listdir(L.OUT)):
    if not f.endswith('.fbx') or f in ('HubCollision.fbx',): continue
    try: g = FT.read(os.path.join(L.OUT, f))
    except Exception as e: print('[on]', f, e); continue
    for n, o in g.items():
        if o.type != 'MESH': continue
        me = o.data; got = []
        for p in WR.pieces(me):
            v = [o.matrix_world @ me.vertices[i].co for i in p]; c = [(min(q[k] for q in v) + max(q[k] for q in v)) / 2 for k in range(3)]; lo, hi = min(q.z for q in v), max(q.z for q in v)
            if math.hypot(c[0] - tx, c[1] - ty) < 1.5 and hi > .80 and lo < 2.1: got.append((round(c[0] - tx, 2), round(c[1] - ty, 2), round(lo, 3), round(hi, 3), round(max(max(q.x for q in v) - min(q.x for q in v), max(q.y for q in v) - min(q.y for q in v)), 2), len(p)))
        if got: print('[on]', f, n, len(got)); [print('[on]    x %5.2f y %5.2f  z %.3f-%.3f  wide %.2f  verts %d' % q) for q in sorted(got, key=lambda q: q[2])[:45]]
