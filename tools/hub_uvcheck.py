"""Check the hut's lightmap UVs: inside 0..1, no overlaps, at least 4 texels between pieces.
1) blender -b --factory-startup output/hub/corner/hut.blend --python tools/hub_uvcheck.py -- dump     2) python tools/hub_uvcheck.py [size=2048]"""
import sys, os
import numpy as np
D = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'output', 'hub', 'corner', 'lm'))
if 'dump' in sys.argv:
    import bpy
    for cell in ('Corner', 'Room', 'Yard'):
        T, G, base = [], [], 0; names = []
        for o in sorted((o for o in bpy.data.objects if o.type == 'MESH' and o.get('space') == cell), key=lambda o: o.name):
            me = o.data; me.calc_loop_triangles(); uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['lm'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2).astype(np.float64); vi = np.empty(len(me.loops), np.int64); me.loops.foreach_get('vertex_index', vi); tri = np.empty(len(me.loop_triangles) * 3, np.int64); me.loop_triangles.foreach_get('loops', tri); tri = tri.reshape(-1, 3)
            key = np.column_stack([vi, np.round(uv * 1e6)]); _, node = np.unique(key, axis=0, return_inverse=True); T.append(uv[tri]); G.append(node.ravel()[tri] + base); base += node.max() + 1; names.append((o.name, len(tri)))
            uv0 = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['tex'].data.foreach_get('uv', uv0); print('UV0', o.name, 'finite', bool(np.isfinite(uv0).all()), 'v range %.3f..%.3f' % (uv0[1::2].min(), uv0[1::2].max()))
        np.savez(os.path.join(D, cell + '_uv.npz'), t=np.concatenate(T), g=np.concatenate(G), names=np.array([n for n, k in names for _ in range(k)])); print('dumped', cell, sum(n for _, n in names))
else:
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy import ndimage as ndi
    A = dict(a.split('=') for a in sys.argv[1:] if '=' in a); S = int(A.get('size', 2048)); bad = 0
    for cell in ('Corner', 'Room', 'Yard'):
        z = np.load(os.path.join(D, cell + '_uv.npz')); t, g = z['t'], z['g']; n = g.max() + 1; _, lab = connected_components(coo_matrix((np.ones(len(g) * 2), (np.r_[g[:, 0], g[:, 1]], np.r_[g[:, 1], g[:, 2]])), shape=(n, n)), directed=False); isl = lab[g[:, 0]] + 1
        out = int(((t < 0) | (t > 1)).any((1, 2)).sum()); own = np.zeros((S, S), np.int64); who = np.full((S, S), -1, np.int64); over = 0; self_ = 0; fold = {}; p = t * S; area = np.abs((p[:, 1, 0] - p[:, 0, 0]) * (p[:, 2, 1] - p[:, 0, 1]) - (p[:, 2, 0] - p[:, 0, 0]) * (p[:, 1, 1] - p[:, 0, 1])) / 2
        for k, q in enumerate(p):
            x0, y0 = np.floor(q.min(0) - .5).astype(int); x1, y1 = np.ceil(q.max(0) + .5).astype(int); x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, S), min(y1, S); X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); d = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (q[1, 1] - q[0, 1])
            if abs(d) < 1e-9 or not X.size: continue
            a = ((q[1, 0] - X) * (q[2, 1] - Y) - (q[2, 0] - X) * (q[1, 1] - Y)) / d; b = ((q[2, 0] - X) * (q[0, 1] - Y) - (q[0, 0] - X) * (q[2, 1] - Y)) / d; m = np.minimum(np.minimum(a, b), 1 - a - b) > 1e-4; w = who[y0:y1, x0:x1]; o = own[y0:y1, x0:x1]; h = m & (w >= 0); over += int((h & (o != isl[k])).sum()); y_ = int((h & (o == isl[k])).sum()); self_ += y_; fold.update({(str(z['names'][k]), int(isl[k])): fold.get((str(z['names'][k]), int(isl[k])), 0) + y_} if y_ else {}); w[m] = k; o[m] = isl[k]
        big = np.where(own > 0, own, 0); mx = ndi.maximum_filter(big, 7); mn = ndi.minimum_filter(np.where(own > 0, own, own.max() + 9), 7); near = (own > 0) & ((mx != own) | (mn != own)); pieces = len(np.unique(isl)); tiny = int((np.bincount(isl, area) [1:] < 1).sum())
        print(f'{cell}: triangles {len(t)}, pieces {pieces}, outside 0..1: {out}, overlap texels between pieces: {over}, inside a piece: {self_}, texels closer than 4 to another piece: {int(near.sum())}, filled {100 * (own > 0).mean():.1f}%, pieces under 1 texel: {tiny}'); fold and print('  folded:', fold); bad += out + over + self_ + int(near.sum())
    print('UV2 OK' if not bad else f'UV2 FAULTS {bad}')
