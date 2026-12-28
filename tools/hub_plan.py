"""Quick pictures of the yard straight out of the models, without Unity: from above, and from any eye.   bash tools/hub_run.sh hub_plan.py <out folder> ["name:ex,ey,ez:lx,ly,lz:fov;..."]     (hut metres: x right, y out of the door, z up)"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Matrix, Vector
import hub_layout as L, hub_fort as FT
a = sys.argv[sys.argv.index("--") + 1:]; out = os.path.abspath(a[0]); shots = a[1] if len(a) > 1 else ''; os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
for n in ('HutYard', 'HutOuter', 'HutTerrace', 'HutTable', 'HutRoom', 'HutFine'):
    for k, o in FT.read(os.path.join(L.OUT, n + '.fbx')).items():
        if n == 'HutTable': o.data.transform(Matrix.Translation((*L.MAP, 0)) @ Matrix.Rotation(math.radians(-L.MAP_YAW), 4, 'Z'))
        if k.endswith('_Far'): o.hide_render = True
        else: o.color = {'Snow': (.9, .93, 1, 1), 'Timber': (.5, .3, .15, 1), 'Boards': (.62, .42, .25, 1), 'Stone': (.45, .45, .5, 1), 'Props': (.8, .2, .2, 1), 'Sway': (.9, .2, .6, 1)}.get(k.split('_')[-1], (.7, .7, .7, 1))
old = set(bpy.data.objects)
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_cavity = True; sh.show_shadows = True
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; sc.render.image_settings.file_format = 'JPEG'
def shoot(n, e, l, fov, size=(1280, 800), ortho=0):
    c.location = e; d = Vector(l) - Vector(e); c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); c.data.type = 'ORTHO' if ortho else 'PERSP'; c.data.clip_start = .05; c.data.clip_end = 400
    if ortho: c.data.ortho_scale = ortho; c.rotation_euler = (0, 0, 0)
    else: c.data.angle = math.radians(fov)
    sc.render.resolution_x, sc.render.resolution_y = size; sc.render.filepath = os.path.join(out, n + '.jpg'); bpy.ops.render.render(write_still=True)
if not shots: shoot('plan', (-4, 11, 30), (-4, 11, 0), 0, (1400, 1000), 42)
for s in filter(None, shots.split(';')): n, e, l, f = s.split(':'); shoot(n, [float(q) for q in e.split(',')], [float(q) for q in l.split(',')], float(f))
