"""Write the hut's delivered models from output/hub/corner/hut.blend and read them back to compare.
blender -b --factory-startup --python-exit-code 1 --python tools/hub_export.py"""
import bpy, sys, os, json, math
import numpy as np
from mathutils import Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_layout as L, hub_lib as B
OUT = os.path.join(L.WORK, 'deliver', 'Assets', 'Alpspace', 'Hub'); bpy.ops.wm.open_mainfile(filepath=os.path.join(L.WORK, 'corner', 'hut.blend'))
FILE = {'Corner': 'HutCorner', 'Room': 'HutRoom', 'Fine': 'HutFine', 'All': 'HutShared', 'Yard': 'HutYard', 'Outer': 'HutOuter', 'Summit': 'HutSummit', 'Skin': 'HutBakeOnly', 'Toy': 'HutToys'}; F = {}; place = []
for o in [o for o in bpy.context.scene.objects if o.type == 'MESH' and not o.get('copy')]:
    F.setdefault(FILE[o['cell']], []).append(o)
    if o['cell'] == 'Toy': place.append(dict(name=o.name, material=o.data.materials[0].name, cullDistance=15 if o.name in ('HutToyBell', 'HutToyBellRope', 'HutToyGong') else 14, places=[dict(position=[round(p[0], 4), round(p[2], 4), round(p[1], 4)], rotY=round(-p[3], 1)) for p in json.loads(o['at'])])); o.matrix_world = Matrix.Identity(4); [o.data.uv_layers.remove(u) for u in [u for u in o.data.uv_layers if u.name == 'lm']]
def facts(o): me = o.data; me.calc_loop_triangles(); p = np.array([o.matrix_world @ v.co for v in me.vertices]); return len(me.loop_triangles), p.min(0).round(3).tolist(), p.max(0).round(3).tolist(), [u.name for u in me.uv_layers], [c.name for c in me.color_attributes]
want = {f: {o.name: facts(o) for o in obs} for f, obs in F.items()}; mats = {o.name: o.data.materials[0].name for obs in F.values() for o in obs}
for f, obs in sorted(F.items()): B.export_fbx(sorted(obs, key=lambda o: o.name), os.path.join(OUT, f + '.fbx'))
NEW = [('long_table', (4.7, .40, -6.9), (3.4, .80, .70)), ('long_bench_back', (4.7, .225, -7.6), (3.1, .45, .32)), ('long_bench_front', (4.7, .225, -6.2), (3.1, .45, .32)), ('jukebox', (-8.72, .78, -2.66), (.50, 1.56, .90)), ('jukebox_desk', (-8.36, .80, -2.66), (.24, .20, .68)), ('drying_rack', (-3.15, .76, -1.98), (1.75, 1.52, .50)),
       ('window_bench', (5.67, .225, -1.98), (2.1, .45, .46)), ('coat_bench', (8.76, .225, -7.76), (.38, .45, 1.46)), ('snow_trough', (3.05, .32, 5.5), (.60, .64, 1.70)), ('bell_frame', (-3.05, 1.05, 10.05), (1.10, 2.10, .30)), ('gong_frame', (3.05, 1.0, 10.05), (1.20, 2.0, .30))]
t = json.dumps(dict(about='Hut meshes: material of each, and where the loose pieces stand (Unity, hut-local metres, turn about Y). Written by tools/hub_export.py', materials=mats, toys=place, colliders=NEW), indent=1)
import re; t = re.sub(r'\[\s+([^\[\]{}]*?)\s+\]', lambda m: '[' + re.sub(r'\s+', ' ', m.group(1)) + ']', t); open(os.path.join(OUT, 'hut_parts.json'), 'w', encoding='utf-8', newline='\n').write(t + '\n'); bad = 0
for f, w in want.items():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(OUT, f + '.fbx')); got = {o.name: facts(o) for o in bpy.context.scene.objects if o.type == 'MESH'}
    for n, a in w.items(): b = got.get(n); ok = b and b[0] == a[0] and np.allclose([-b[2][0], -b[2][1], b[1][2]], a[1], atol=.004) and b[3] == a[3] and b[4] == a[4]; bad += not ok; ok or print('DIFFERS', f, n, a, b)
    print(f, sum(a[0] for a in w.values()), 'triangles', len(w), 'meshes', '%.2f MB' % (os.path.getsize(os.path.join(OUT, f + '.fbx')) / 1e6))
print('READ BACK', 'all equal' if not bad else f'{bad} differ')
