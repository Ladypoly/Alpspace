"""The room's pieces as numbers, for output/straps. bash tools/hub_run.sh straps_dump.py <fbx> <out.npz> [mesh]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from hub_fort import read
import hub_wear as WR
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); al = read(os.path.join(R, a[0]))
for k, o in al.items(): o.data.calc_loop_triangles(); print(k, len(o.data.vertices), 'verts', len(o.data.polygons), 'faces', len(o.data.loop_triangles), 'tris', [u.name for u in o.data.uv_layers], [(c.name, c.domain, c.data_type) for c in o.data.color_attributes])
me = al[a[2] if len(a) > 2 else 'Cabin_Room'].data; V = np.array([v.co for v in me.vertices]); part = np.zeros(len(V), int)
for k, p in enumerate(WR.pieces(me)): part[list(p)] = k
q = lambda d, n: d.reshape(-1, n); L = len(me.loops); uv = np.zeros(L * 2); me.uv_layers[0].data.foreach_get('uv', uv); o = dict(uv=q(uv, 2))
if len(me.uv_layers) > 1: l = np.zeros(L * 2); me.uv_layers['Light'].data.foreach_get('uv', l); o['light'] = q(l, 2)
c = np.zeros(L * 4); me.color_attributes[0].data.foreach_get('color', c); vi = np.zeros(L, int); me.loops.foreach_get('vertex_index', vi); st = np.array([p.loop_start for p in me.polygons]); n = np.array([p.loop_total for p in me.polygons]); T = np.array([t.loops for t in me.loop_triangles]); TP = np.array([t.polygon_index for t in me.loop_triangles])
P = np.stack([-V[:, 0], V[:, 2], -V[:, 1]], 1)  # Unity axes
N = np.array([v.vector for v in me.corner_normals]); N = np.stack([-N[:, 0], N[:, 2], -N[:, 1]], 1); np.savez(os.path.join(R, a[1]), v=P, vi=vi, start=st, count=n, tri=T, tripoly=TP, part=part, col=q(c, 4), nor=N, **o); print('[dump]', len(V), part.max() + 1)
