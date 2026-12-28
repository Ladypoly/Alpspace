"""The bulbs of the string that hung where the board TRICK SCHOOL stands now go too (hub_lesson.py took its cable out of HutYard.fbx; the bulbs live in HutShared.fbx), and so do two flames whose lanterns are long gone. Safe to run twice.
bash tools/hub_run.sh hub_bulbs.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import hub_layout as L, hub_fort as FT, hub_wear as WR, hub_lib as B
p = os.path.join(L.OUT, 'HutShared.fbx'); bpy.ops.wm.read_factory_settings(use_empty=True); all_ = FT.read(p); count = lambda: {n: len(o.data.polygons) for n, o in all_.items()}; was = count()
seen = [tuple(round(c, 2) for c in v.co) for v in all_['HutAll_Bulbs'].data.vertices if 8.3 < v.co.x < 9.78 and 2.3 < v.co.z < 3.0]; print('[bulbs] in reach y', min(q[1] for q in seen) if seen else None, max(q[1] for q in seen) if seen else None)
gone = WR.drop(all_['HutAll_Bulbs'], lambda x, y, z: 8.3 < x < 9.72 and -1.1 < y < 5.22 and 2.3 < z < 3.0 or abs(x - 8.57) < .15 and min(abs(y - 3.38), abs(y - 6.62)) < .15 and 2.1 < z < 2.3); print('[bulbs] gone', gone)
if gone: B.export_fbx(sorted(all_.values(), key=lambda o: o.name), p)
print('[bulbs]', was, count())
