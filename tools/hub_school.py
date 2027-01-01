"""Takes the old face of the board TRICK SCHOOL (boards, brass frame, columns, keys: tools/hub_lesson.py) out of the yard: its new face is a model of its own (tools/school/, tools/SchoolBuild.cs).
Posts, beams, name and snow stay. Edits the delivered HutYard.fbx in place, once; its light stays.
bash tools/hub_run.sh hub_school.py"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Matrix
import hub_lib as B, hub_layout as L
from hub_fort import read, HUB
MIDDLE = 1.917      # the face's middle above the yard, as lesson.json had it
MI = (Matrix.Translation((*L.LESSON, MIDDLE)) @ Matrix.Rotation(math.radians(-L.LESSON_YAW), 4, 'Z')).inverted()
bpy.ops.wm.read_factory_settings(use_empty=True); all_ = read(os.path.join(HUB, 'HutYard.fbx'))
for n, o in sorted(all_.items()):
    X = MI @ o.matrix_world; bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); dead = []
    for f in bm.faces:
        v = [X @ q.co for q in f.verts]; c = X @ f.calc_center_median()
        if 'Timber' in n and .078 < math.hypot(abs(c.x) - 1.715, c.y - .06) < .135: continue      # the posts stay
        if abs(c.x) < 1.70 and -.075 < c.y < .105 and abs(c.z) < .90 and max(abs(q.z) for q in v) < .915 and max(abs(q.x) for q in v) < 1.86 and not (abs(c.z) > .855 and min(q.y for q in v) < -.045 and max(abs(q.z) for q in v) > .862): dead.append(f)
    k = sum(len(f.verts) - 2 for f in dead)
    if dead: bmesh.ops.delete(bm, geom=dead, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(o.data)
    bm.free(); print('[school]', n, 'triangles out', k)
out = os.environ.get('HUB_OUT', HUB); os.makedirs(out, exist_ok=True); B.export_fbx(sorted(all_.values(), key=lambda o: o.name), os.path.join(out, 'HutYard.fbx'))
