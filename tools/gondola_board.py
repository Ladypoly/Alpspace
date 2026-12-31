"""The gondola's way board goes over the door, where everybody looks who arrives in the car; the bell and the enamel plate change to the other end. Each piece only turns half round, so its baked light stays.
Once only (done): bash tools/hub_run.sh gondola_board.py, then RideBuild.CabinPack and the scene"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from hub_fort import read
from hub_lib import export_fbx
import hub_wear as WR
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'Assets', 'Alpspace', 'Cabin', 'Cabin.fbx')
bpy.ops.wm.read_factory_settings(use_empty=True); all_ = read(P); print([(n, len(o.data.vertices)) for n, o in all_.items()]); me = all_['Cabin_Room'].data; V = me.vertices
nor = [Vector(c.vector) for c in me.corner_normals]; turn = set(); n = [0, 0]
for p in WR.pieces(me):
    c = [V[i].co for i in p]; lo = [min(q[k] for q in c) for k in range(3)]; hi = [max(q[k] for q in c) for k in range(3)]
    board = lo[1] > -1.94 and hi[1] < -1.77 and lo[2] > 1.99 and max(-lo[0], hi[0]) < .92; bell = lo[0] > .44 and hi[0] < .60 and lo[1] > 1.90 and hi[1] < 2.06 and lo[2] > 1.9; plate = lo[1] > 2.15 and hi[1] < 2.25 and lo[2] > 2.14 and hi[2] < 2.33 and max(-lo[0], hi[0]) < .45
    if board or bell or plate: turn.update(p); n[0 if board else 1] += 1
print('[board] pieces', n)
if n != [20, 10]: raise SystemExit('[board] not what was expected, nothing written')
for i in turn: V[i].co.x *= -1; V[i].co.y *= -1
for l in me.loops:
    if l.vertex_index in turn: q = nor[l.index]; nor[l.index] = Vector((-q.x, -q.y, q.z))
me.normals_split_custom_set([tuple(q) for q in nor]); export_fbx([all_[k] for k in ('Cabin_Room', 'Cabin_Rest', 'Cabin_Frost', 'Cabin_Outside', 'Cabin_Fog', 'Cabin_Snow') if k in all_], P); print('[board] written')
