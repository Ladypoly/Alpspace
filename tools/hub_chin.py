"""The hide under the dog's chin. In the baked light it lies in the dark, because the dog sleeps on it; once stroked the dog lifts its head, and a black hole would be seen there.
Lifts those texels of HutCorner_final.hdr towards the light of the hide around them. After every bake of the hut: bash tools/hub_run.sh hub_chin.py, then python tools/hub_chin.py (Blender has no cv2)"""
import json, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); HUB = os.path.join(ROOT, 'Assets', 'Alpspace', 'Hub'); KEEP = os.path.join(ROOT, 'output', 'chk', 'chin.npz')
P = os.path.join(HUB, 'Light', 'HutCorner_final.hdr'); d = json.load(open(os.path.join(HUB, 'cosy.json')))['dog']
head = np.array([d['head'][0], d['head'][2]])
try: import bpy
except ImportError: bpy = None
if bpy:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from hub_fort import read
    from hub_dog import raster
    bpy.ops.wm.read_factory_settings(use_empty=True)
    o = next(o for n, o in read(os.path.join(HUB, 'HutCorner.fbx')).items() if n == 'HutCorner_Fur'); me = o.data; me.calc_loop_triangles(); uv = me.uv_layers['lm'].data
    V = np.array([v.co for v in me.vertices]); F = np.array([t.vertices for t in me.loop_triangles]); L = np.array([[tuple(uv[k].uv) for k in t.loops] for t in me.loop_triangles])
    near = np.linalg.norm(V[F].mean(1)[:, :2] - head, axis=1) < 1.0; near &= V[F].mean(1)[:, 2] < .2; F, L = F[near], L[near]; idx, W = raster(L, 2048); k = idx >= 0
    np.savez_compressed(KEEP, k=k, p=(V[F[idx[k]]] * W[k][:, :, None]).sum(1)); print('@ texels', int(k.sum())); sys.exit()
import cv2
q = np.load(KEEP); k, p = q['k'], q['p']; a = cv2.imread(P, cv2.IMREAD_UNCHANGED).astype(np.float64); assert a.shape[:2] == k.shape, a.shape
r = np.linalg.norm(p[:, :2] - head, axis=1); b = a[::-1]; c = b[k]; lum = c.mean(1); ring = np.median(c[(r > .30) & (r < .60) & (lum > np.median(lum) * .5)], 0)
want = np.maximum(c, ring * .42); t = np.clip((.40 - r) / .14, 0, 1)[:, None]; b[k] = c + (want - c) * t; print('@ texels', int(k.sum()), 'lifted', int(((want - c).max(1) * t[:, 0] > .02).sum()), 'ring', ring.round(3), 'darkest was', c[r < .25].mean(1).min().round(3)); cv2.imwrite(P, a.astype(np.float32))
