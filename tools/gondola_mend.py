"""The gondola's room, mended where it is so that its baked light stays: the wall beside the doors lay twice in one place, thin gilded lines lay too close to what they are on.
bash tools/hub_run.sh gondola_mend.py      (the same is in gondola_room.py for the next room that gets new light)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from hub_fort import read
from hub_lib import export_fbx
import hub_wear as WR
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'Assets', 'Alpspace', 'Cabin', 'Cabin.fbx')
bpy.ops.wm.read_factory_settings(use_empty=True); all_ = read(P); o = all_['Cabin_Room']; me = o.data; print('[mend] layers', [l.name for l in me.uv_layers], [(c.name, c.data_type, c.domain) for c in me.color_attributes])
nor = [Vector(c.vector) for c in me.corner_normals]; V = me.vertices; new = {}; cut = 0; F0, F1 = .098, 2.08; TOP = .790
for f in me.polygons:      # beside the doors: up to the sill only, light and picture shortened with it
    ys = [V[i].co.z for i in f.vertices]
    if abs(min(ys) - F0) > .001 or abs(max(ys) - F1) > .001 or abs(f.normal.z) > .01 or not all(min(abs(y - F0), abs(y - F1)) < .001 for y in ys): continue
    L = list(f.loop_indices); hi = [l for l in L if V[me.loops[l].vertex_index].co.z > 1]; lo = [l for l in L if l not in hi]; k = (TOP - F0) / (F1 - F0); cut += 1
    print('[mend] wall', [tuple(round(c, 3) for c in V[me.loops[l].vertex_index].co) for l in L])
    for l in hi:
        v = me.loops[l].vertex_index; under = min(lo, key=lambda q: (V[me.loops[q].vertex_index].co.xy - V[v].co.xy).length)
        if (V[me.loops[under].vertex_index].co.xy - V[v].co.xy).length > .01: raise Exception('no corner under it')
        for u in me.uv_layers: new[u.name, l] = u.data[under].uv.lerp(u.data[l].uv, k)
        new['z', v] = TOP
for k, v in new.items():
    if k[0] == 'z': V[k[1]].co.z = v
    else: me.uv_layers[k[0]].data[k[1]].uv = v
# lines that are a piece of their own and flat, by the heights of their two edges
LINES = [(.012, .060), (.770, .780), (2.100, 2.104), (2.140, 2.144)]; pushed = 0
for p in WR.pieces(me):
    ys = [V[i].co.z for i in p]; a, b = min(ys), max(ys)
    if not any(abs(a - q) < .0006 and abs(b - r) < .0006 for q, r in LINES) or not all(min(abs(y - a), abs(y - b)) < .0006 for y in ys): continue
    s = set(p); n = {}
    for f in me.polygons:
        if f.vertices[0] in s:
            for i in f.vertices: n[i] = n.get(i, Vector()) + f.normal
    if len(p) < 40: continue
    for i, q in n.items(): V[i].co += q.normalized() * .0016
    pushed += 1; print('[mend] line', round(a, 3), round(b, 3), len(p))
print('[mend] walls', cut, 'lines', pushed); me.normals_split_custom_set([tuple(n) for n in nor])
if cut == 2: export_fbx([all_[n] for n in ('Cabin_Room', 'Cabin_Rest', 'Cabin_Frost', 'Cabin_Outside', 'Cabin_Fog', 'Cabin_Snow') if n in all_], P)
