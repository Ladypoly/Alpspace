"""First Thaw: the great peak as few triangles: many where its outline and cliffs need them, few on snow. bash tools/hub_run.sh thaw_peak_mesh.py, after thaw_peak.py"""
import os, struct
import bpy, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); O = os.path.join(ROOT, 'output', 'first_thaw'); WANT = 26000
P = np.load(os.path.join(O, 'peak.npz'))['P']; H, W = P.shape[:2]; NX, NY = 385, 449
j, i = np.linspace(0, W - 1, NX).round().astype(int), np.linspace(0, H - 1, NY).round().astype(int); V = P[np.ix_(i, j)].copy()
V[0, :, 1] -= 6; V[:, 0, 1] -= 10; V[:, -1, 1] -= 10; V[-1, :, 1] -= 40  # the rim goes into the ground
uv = np.dstack(np.meshgrid((j + .5) / W, (i + .5) / H)); k = np.arange(NX * NY).reshape(NY, NX); F = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4)
bpy.ops.wm.read_factory_settings(use_empty=True); m = bpy.data.meshes.new('peak'); m.from_pydata(V.reshape(-1, 3).tolist(), [], F.tolist()); l = m.uv_layers.new(name='uv'); l.data.foreach_set('uv', uv.reshape(-1, 2)[F.ravel()].astype(np.float32).ravel())
o = bpy.data.objects.new('peak', m); bpy.context.scene.collection.objects.link(o)
t = o.modifiers.new('t', 'TRIANGULATE'); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = WANT / (len(F) * 2)
m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); n = len(m.vertices); v = np.empty(n * 3, np.float32); m.vertices.foreach_get('co', v); v = v.reshape(-1, 3); m.calc_loop_triangles(); f = np.empty(len(m.loop_triangles) * 3, np.int32); m.loop_triangles.foreach_get('vertices', f); ll = np.empty(len(f), np.int32); m.loop_triangles.foreach_get('loops', ll)
lu = np.empty(len(m.loops) * 2, np.float32); m.uv_layers[0].data.foreach_get('uv', lu); lu = lu.reshape(-1, 2); u = np.zeros((n, 2), np.float32); u[f] = lu[ll]; f = f.reshape(-1, 3)
c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); print('@ up side', float((c[:, 1] > 0).mean()))
if (c[:, 1] > 0).mean() < .5: f = f[:, ::-1]
part = np.clip((u[f].mean(1)[:, 0] * 3).astype(int), 0, 2)
with open(os.path.join(O, 'bin', 'peak.bin'), 'wb') as h:
    def put(a): a = np.ascontiguousarray(a); h.write(struct.pack('<ii', *(a.shape if a.ndim == 2 else (len(a), 1)))); h.write(a.tobytes())
    put(np.array([3], np.int32))
    for q in range(3):
        g = f[part == q]; own, back = np.unique(g, return_inverse=True); put(v[own]); put(u[own]); put(back.reshape(-1).astype(np.int32)); print('@ part', q, len(own), 'corners', len(g), 'triangles')
