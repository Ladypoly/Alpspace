"""The record sleeve on the jukebox, for Assets/Alpspace/HutPlay/Sleeve.fbx: a cardboard sleeve in a little brass tray on the desk's back edge, half in front of the record, so the
record looks out of it. Two parts: Sleeve (tray, cardboard) and Face (the picture side, one square with the whole picture on it; the page puts the song's cover there).
Pivot: middle of the jukebox on the floor; whoever listens stands at -y. Where desk, window and lamp tube are: jukebox() in tools/hub_room.py. Uses places of HutPlay.png like hub_cards.py.
bash tools/hub_run.sh hub_sleeve.py [folder]     Sleeve.fbx (default: output)"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import hub_lib as B, hub_chalk as C
from hub_lib import *
from hub_hq import *
from hub_cards import brass, glaze
SIZE, MID, FOOT, BACK, THICK, LEAN = .335, -.128, .984, -.4585, .0065, math.radians(1.2)      # the square, its middle, its lower edge, its back at the foot, how thick with a record in it, how far it leans back
def at(P): return P.rot('X', -math.degrees(LEAN)).mv(MID, BACK, FOOT)      # built standing on 0 with its back at y 0
def sleeve():
    h = SIZE / 2; card = rbox(SIZE, THICK, SIZE, .0012).mv(0, -THICK / 2, 0)
    q = [glaze(at(card), (.80, .72, .60), .25, 30)]
    q.append(glaze(at(rbox(.0030, THICK - .0024, SIZE - .010, .0006).mv(h - .0002, -THICK / 2, .005)), (.10, .09, .10), .3, 30))      # the slot the record comes out of
    # the tray: a channel sunk into the desk's back edge, its front lip low enough to leave the picture free
    y0, y1 = BACK + .0035, BACK - THICK - .0040; prof = [(y0, .950), (y0, .9905), (y0 - .0018, .9905), (y0 - .0018, FOOT), (y1 + .0018, FOOT), (y1 + .0018, .9950), (y1 + .0009, .9958), (y1, .9950), (y1, .950)]
    w = SIZE / 2 - .030; f, sd = solid2d([prof[::-1]], -w, w, .0008, back=True)
    for p in (f, sd): q.append(brass(p.rot('Z', 90).mv(MID, 0, 0), 1.0, .85))
    return q
def face():
    h = SIZE / 2 - .0014; P = Part(); P.v = [V(x, -THICK - .0004, z) for x, z in ((-h, SIZE / 2 - h), (h, SIZE / 2 - h), (h, SIZE / 2 + h), (-h, SIZE / 2 + h))]; P.f = [[0, 1, 2, 3]]; P.uv = [[(0, 0), (1, 0), (1, 1), (0, 1)]]; return at(P)
if __name__ == '__main__':
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    mat = bpy.data.materials.new('HutPlay'); a = finish('Sleeve', sleeve(), bpy.context.scene.collection, mat); a.data.uv_layers.remove(a.data.uv_layers['lm'])
    F = face(); me = bpy.data.meshes.new('Face'); me.from_pydata([tuple(p) for p in F.v], [], F.f); u = me.uv_layers.new(name='uv')
    for i, p in enumerate(F.uv[0]): u.data[i].uv = p
    me.materials.append(mat); b = bpy.data.objects.new('Face', me); bpy.context.scene.collection.objects.link(b)
    for o in (a, b): o.data.calc_loop_triangles(); v = [p.co for p in o.data.vertices]; print(o.name, len(o.data.loop_triangles), 'triangles', [[round(min(p[k] for p in v), 4), round(max(p[k] for p in v), 4)] for k in range(3)], 'normal', [round(x, 2) for x in o.data.polygons[0].normal])
    B.export_fbx([a, b], os.path.join(C.OUT, 'Sleeve.fbx'))
