"""Room of the gondola as plain triangles with their place in the light picture, for output/gondola/relight.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from hub_fort import read
import hub_wear as WR
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = os.path.join(R, 'Assets', 'Alpspace', 'Cabin', 'Cabin.fbx')
bpy.ops.wm.read_factory_settings(use_empty=True); me = read(P)['Cabin_Room'].data; me.calc_loop_triangles(); V = np.array([v.co for v in me.vertices]); part = np.zeros(len(V), int)
for k, p in enumerate(WR.pieces(me)): part[list(p)] = k
uv = np.zeros(len(me.loops) * 2); me.uv_layers['Light'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
T = me.loop_triangles; L = np.array([t.loops for t in T]); I = np.array([t.vertices for t in T]); N = np.array([t.normal for t in T])
np.savez(os.path.join(R, 'output', 'gondola', 'room.npz'), uv=uv[L], pos=V[I], n=N, part=part[I[:, 0]]); print('[dump]', len(T), uv.min(0), uv.max(0))
