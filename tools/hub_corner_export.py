"""Write the hut's delivered models from output/hub/corner/corner.blend and read them back to compare.
blender -b --factory-startup --python-exit-code 1 --python tools/hub_corner_export.py"""
import bpy, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_layout as L, hub_lib as B
OUT = os.path.join(L.WORK, 'deliver', 'Assets', 'Alpspace', 'Hub'); bpy.ops.wm.open_mainfile(filepath=os.path.join(L.WORK, 'corner', 'corner.blend')); F = {}
for o in [o for o in bpy.context.scene.objects if o.type == 'MESH']:
    if o.name.startswith('Proxy_Snow'): continue
    F.setdefault('HutBakeOnly' if o.name.startswith('Proxy') else o.name.split('_')[0], []).append(o)
def facts(o): me = o.data; me.calc_loop_triangles(); p = np.array([o.matrix_world @ v.co for v in me.vertices]); return len(me.loop_triangles), p.min(0).round(2).tolist(), p.max(0).round(2).tolist(), [u.name for u in me.uv_layers], [c.name for c in me.color_attributes]
want = {f: {o.name: facts(o) for o in obs} for f, obs in F.items()}
for f, obs in sorted(F.items()): B.export_fbx(sorted(obs, key=lambda o: o.name), os.path.join(OUT, f + '.fbx'))
for f, w in want.items():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(OUT, f + '.fbx')); got = {o.name: facts(o) for o in bpy.context.scene.objects if o.type == 'MESH'}
    for n, a in w.items():
        b = got.get(n); turned = b and np.allclose([-b[2][0], -b[2][1], b[1][2]], a[1], atol=.03); print(f, n, 'triangles', a[0], 'read back', b and b[0], 'same place' if turned else f'PLACE {a[1:3]} {b and b[1:3]}', b and b[3], b and b[4])
    print(f, sum(a[0] for a in w.values()), 'triangles', len(w), 'meshes', '%.2f MB' % (os.path.getsize(os.path.join(OUT, f + '.fbx')) / 1e6))
