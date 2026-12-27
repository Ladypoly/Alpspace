"""Where the hut lets light through: from many places inside, rays to every side. A ray that meets nothing, or first the back of a face, sees out. Doors and window panes do not count.
bash tools/hub_run.sh hub_gaps.py [n=6000] [out=output/hub/gaps.json]"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
A = dict(a.split('=') for a in sys.argv[sys.argv.index('--') + 1:] if '=' in a) if '--' in sys.argv else {}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); HUB = os.path.join(ROOT, 'Assets', 'Alpspace', 'Hub'); N = int(A.get('n', 6000))
bpy.ops.wm.read_factory_settings(use_empty=True); V, F, own, names = [], [], [], []
for f in ('HutCorner', 'HutRoom', 'HutFine', 'HutShared', 'HutTable', 'HutYard', 'HutOuter', 'HutTerrace'):
    was = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(HUB, f + '.fbx'), colors_type='LINEAR')
    for o in [o for o in bpy.data.objects if o not in was and o.type == 'MESH']:
        if o.name.endswith('_Far') or any(q in o.name for q in ('Fx', 'Wet', 'Sway', 'Fur')): continue
        me = o.data; me.transform(Matrix.Rotation(math.pi, 4, 'Z') @ o.matrix_world); me.calc_loop_triangles(); b = len(V); V += [v.co.copy() for v in me.vertices]; F += [tuple(i + b for i in t.vertices) for t in me.loop_triangles]; own += [len(names)] * len(me.loop_triangles); names.append(o.name)
T = BVHTree.FromPolygons(V, F); rs = np.random.default_rng(3)
def look(e, d):
    """(what, place) for a ray out of the room: None if a face looks at us"""
    p = Vector(e); far = 0
    h, n, i, k = T.ray_cast(p, d)
    if h is None: return 'sky', p + d * 12, ''
    if n.dot(d) > 0: return 'back', h, names[own[i]]
    return None
if __name__ == '__main__':
    E = [(x, y, z) for x in (-6.4, -3.4, 0, 3.4, 6.2) for y in (-12.4, -9.6, -6.0, -2.4) for z in (.5, 1.15, 1.65, 2.1)]; hits = []; total = 0
    for e in E:
        d = rs.normal(size=(N, 3)); d /= np.linalg.norm(d, axis=1)[:, None]
        for q in d:
            q = Vector(q); total += 1; r = look(e, q)
            if r is None: continue
            # where the ray leaves the room
            t = min(x for x in ((7.75 * math.copysign(1, q.x) - e[0]) / q.x if abs(q.x) > 1e-6 else 99, ((-13.4 if q.y < 0 else -1.4) - e[1]) / q.y if abs(q.y) > 1e-6 else 99, (-e[2]) / q.z if q.z < -1e-6 else 99) if x > 0); s = Vector(e) + q * t; roof = 3.3 + (7.7 - abs(s.x)) * math.tan(math.radians(28))
            if s.z > 2.4 + 0: # goes through the roof
                f = lambda k: (Vector(e) + q * k).z - (2.75 + (7.7 - abs((Vector(e) + q * k).x)) * math.tan(math.radians(28))); a, b = 0, t
                if f(t) > 0:
                    for _ in range(30): m = (a + b) / 2; a, b = (m, b) if f(m) < 0 else (a, m)
                    s = Vector(e) + q * a; hits.append(('roof', r[0], r[2], tuple(round(c, 2) for c in s), e)); continue
            hits.append(('floor' if s.z < .02 else 'front' if s.y > -1.6 else 'back wall' if s.y < -13.2 else 'side', r[0], r[2], tuple(round(c, 2) for c in s), e))
    from collections import Counter
    print('@ rays', total, 'through', len(hits)); print('@', Counter((h[0], h[1], h[2]) for h in hits).most_common(40))
    cl = Counter((h[0], h[1], round(h[3][0] * 2) / 2, round(h[3][1] * 2) / 2, round(h[3][2] * 2) / 2) for h in hits)
    for k, c in cl.most_common(60): print('@ %4d' % c, k)
    json.dump(hits, open(os.path.join(ROOT, A.get('out', 'output/hub/gaps.json')), 'w'))
