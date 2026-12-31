# Where the planks lie outside the hut, for page/src/wood.ts: draws a map of what is on top at floor height. hub_run.sh hub_wood.py
import bpy, numpy as np, os, collections
H = 'R:/UNITY/Altspace/Alpspace/Assets/Alpspace/Hub/'; X0, X1, Z0, Z1, S = -23, 13, -4, 14, .25
W, D = int((X1 - X0) / S) + 1, int((Z1 - Z0) / S) + 1; top = np.full((W, D), -99.0); who = np.full((W, D), -1); names = []
for n in ('HutTerrace', 'HutYard', 'HutOuter', 'HutFine', 'HutRoom', 'HutShared'):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=H + n + '.fbx')
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        m = o.data; m.calc_loop_triangles(); v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', v); M = np.array(o.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        v = np.stack([-v[:, 0], v[:, 2], -v[:, 1]], 1); t = np.empty(len(m.loop_triangles) * 3, int); m.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3); mi = np.empty(len(m.loop_triangles), int); m.loop_triangles.foreach_get('material_index', mi)
        a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; N = np.cross(b - a, c - a); L = np.linalg.norm(N, axis=1) + 1e-12; lo, hi = np.minimum(np.minimum(a, b), c), np.maximum(np.maximum(a, b), c)
        ok = (abs(N[:, 1]) > .8 * L) & (hi[:, 1] < .6) & (lo[:, 1] > -1.2) & (hi[:, 0] > X0) & (lo[:, 0] < X1) & (hi[:, 2] > Z0) & (lo[:, 2] < Z1); base = len(names); names += [f'{o.name}/{s.name if s else "-"}' for s in (m.materials or [None])]
        for k in np.nonzero(ok)[0]:
            i0, i1 = max(0, int(np.ceil((lo[k, 0] - X0) / S))), min(W - 1, int((hi[k, 0] - X0) // S)); j0, j1 = max(0, int(np.ceil((lo[k, 2] - Z0) / S))), min(D - 1, int((hi[k, 2] - Z0) // S))
            if i1 < i0 or j1 < j0: continue
            A, B, C = a[k], b[k], c[k]; den = (B[2] - C[2]) * (A[0] - C[0]) + (C[0] - B[0]) * (A[2] - C[2])
            if abs(den) < 1e-9: continue
            x, z = np.meshgrid(X0 + np.arange(i0, i1 + 1) * S, Z0 + np.arange(j0, j1 + 1) * S, indexing='ij'); u = ((B[2] - C[2]) * (x - C[0]) + (C[0] - B[0]) * (z - C[2])) / den; w = ((C[2] - A[2]) * (x - C[0]) + (A[0] - C[0]) * (z - C[2])) / den
            y = u * A[1] + w * B[1] + (1 - u - w) * C[1]; hit = (u >= 0) & (w >= 0) & (u + w <= 1); sub = top[i0:i1 + 1, j0:j1 + 1]; wh = who[i0:i1 + 1, j0:j1 + 1]; up = hit & (y > sub); sub[up] = y[up]; wh[up] = base + min(mi[k], len(m.materials or [1]) - 1)
cnt = collections.Counter(names[k] for k in who.ravel() if k >= 0); sym = {n: chr(65 + i) if i < 26 else chr(71 + i) for i, (n, _) in enumerate(cnt.most_common(50))}
for n, c in cnt.most_common(50): ys = top[np.isin(who, [i for i, q in enumerate(names) if q == n])]; print('WOOD', sym[n], n, c, 'y %.2f..%.2f' % (ys.min(), ys.max()))
for j in range(D - 1, -1, -2): print('WOOD %6.2f ' % (Z0 + j * S) + ''.join('.' if who[i, j] < 0 else sym.get(names[who[i, j]], '?') for i in range(0, W, 1)))
