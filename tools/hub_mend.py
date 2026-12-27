"""Lowers the mortar bed round the hearth, which lay a millimetre under the floor boards and flickered through them. Takes what hung in the air out of HutYard: the first, coarse snowman beside the terrace (the snowball field has a new one) and a gate number without its gate.
Runs once or again, after hub_fort.py and before hub_overlap.py fix.      bash tools/hub_run.sh hub_mend.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import hub_lib as B, hub_wear as WR
from hub_fort import read, HUB
bpy.ops.wm.read_factory_settings(use_empty=True); yard = read(os.path.join(HUB, 'HutYard.fbx'))
def gone(x, y, z): return -12.75 < x < -11.05 and 13.2 < y < 15.1 and -.6 < z < 2.0 or 10.2 < x < 10.5 and 2.3 < y < 2.7 and .6 < z < 1.0
for n, o in yard.items():
    k = WR.drop(o, gone)
    if k: print('[mend]', n, 'corners out', k)
B.export_fbx(sorted(yard.values(), key=lambda o: o.name), os.path.join(HUB, 'HutYard.fbx'))
room = read(os.path.join(HUB, 'HutCorner.fbx'))
for n in ('HutCorner_Stone', 'HutCorner_Stone_Far'):
    if n not in room: continue
    me = room[n].data; k = 0
    for p in WR.pieces(me):
        z = [me.vertices[i].co.z for i in p]
        if max(z) < -.0010 and min(z) > -.0020:
            for i in p: me.vertices[i].co.z = -.0040; k += 1
    print('[mend]', n, 'mortar corners lowered', k)
B.export_fbx(sorted(room.values(), key=lambda o: o.name), os.path.join(HUB, 'HutCorner.fbx'))
