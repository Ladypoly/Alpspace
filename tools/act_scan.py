"""Reads a mountain's straight models and writes what the acts need to know to output/acts/<map>.npz: the height of the snow, what stands on it and what hangs over it.
blender -b --factory-startup --python tools/act_scan.py -- Wave [Rails ...]"""
import bpy, sys, json, os, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); STEP = 2.
for name in sys.argv[sys.argv.index('--') + 1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); d = f'{root}/Assets/Alpspace/{name}/'
    def tree(kinds):
        v, f = [], []
        for k in kinds:
            p = d + name + k + '.fbx'
            if not os.path.exists(p): continue
            before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=p)
            for o in set(bpy.data.objects) - before:
                if o.type != 'MESH': continue
                m = o.data; m.calc_loop_triangles(); a = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', a); a = a.reshape(-1, 3) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation)
                t = np.empty(len(m.loop_triangles) * 3, int); m.loop_triangles.foreach_get('vertices', t); f.append(t.reshape(-1, 3) + sum(map(len, v))); v.append(a)
        if not v: return None, None
        V = np.concatenate(v); F = np.concatenate(f); return V, BVHTree.FromPolygons(V.tolist(), F.tolist())
    V, ground = tree(['Terrain']); W, things = tree(['Solid', 'Props', 'Rocks', 'Trees', 'Basalt'])
    print(name, 'terrain', V.min(0).round(), V.max(0).round(), 'things', None if W is None else (W.min(0).round(), W.max(0).round()))
    c = json.load(open(d + 'course.json')); end = c['line'][-1][2]
    # which way the file lies in Blender: found by laying the line on it
    def hit(t, x, y, z, up=False):
        if t is None: return np.nan
        h = t.ray_cast(Vector((sx * x, sz * z, y)), Vector((0, 0, 1 if up else -1)))[0]; return h.z if h else np.nan
    best = None
    for sx in (1, -1):
        for sz in (1, -1):
            e = np.nanmean([abs(hit(ground, p[0], p[1] + 4, p[2]) - p[1]) if not np.isnan(hit(ground, p[0], p[1] + 4, p[2])) else 50 for p in c['line'][::12]])
            if best is None or e < best[0]: best = (e, sx, sz)
    e, sx, sz = best; print('off the line by', round(float(e), 2), sx, sz)
    xs, zs = np.arange(-160, 161, STEP), np.arange(0, end, STEP); H = np.full((len(zs), len(xs)), np.nan); T = H.copy(); R = H.copy()
    ly = np.array(c['line'])
    for i, z in enumerate(zs):
        y0 = np.interp(z, ly[:, 2], ly[:, 1])
        for j, x in enumerate(xs):
            g = hit(ground, x, 900, z); H[i, j] = g
            if not np.isnan(g):
                T[i, j] = hit(things, x, g + 60, z); R[i, j] = hit(things, x, g + 3, z, True)
    np.savez_compressed(f'{root}/output/acts/{name}.npz', x=xs, z=zs, ground=H, top=T, roof=R, line=ly, sx=sx, sz=sz)
