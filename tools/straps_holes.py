"""Where one sees through the cable car's room: rays from many heads; a face met from behind before one met from the front is a hole for the eye.
bash tools/hub_run.sh straps_holes.py <Cabin.fbx> <Gondola.fbx>"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from collections import defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from hub_fort import read
import hub_wear as WR
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True)
room = read(os.path.join(R, a[0]))['Cabin_Room'].data; al = read(os.path.join(R, a[1])); part = {}
for k, p in enumerate(WR.pieces(room)):
    for i in p: part[i] = k
V, F, T = [], [], []
for n, me in [('Room', room)] + [(k, o.data) for k, o in al.items() if k in ('Gondola_Shell', 'Gondola_Door', 'Gondola_DoorL')]:
    b = len(V); V += [v.co.copy() for v in me.vertices]
    for p in me.polygons: F.append(tuple(b + i for i in p.vertices)); T.append((n, part[p.vertices[0]] if n == 'Room' else 0))
B = BVHTree.FromPolygons(V, F); seen = defaultdict(list); void = defaultdict(int); N = 26000; g = (1 + 5 ** .5) / 2
heads = [(x, y, z) for x in (-.55, .0, .55) for y in (1.05, 1.62, 1.85) for z in (-1.6, -.8, 0, .8, 1.6)]
for hx, hy, hz in heads:
    o = Vector((-hx, -hz, hy))
    for i in range(N):
        z = 1 - 2 * (i + .5) / N; r = math.sqrt(1 - z * z); q = 2 * math.pi * i / g; d = Vector((r * math.cos(q), r * math.sin(q), z)); at = o.copy(); back = None
        for _ in range(8):
            h, nrm, f, dist = B.ray_cast(at, d)
            if h is None: break
            if nrm.dot(d) < 0: break
            if back is None and T[f][0] == 'Room': back = (T[f][1], (round(-h.x, 2), round(h.z, 2), round(-h.y, 2)))
            at = h + d * 1e-4
        front = T[f][0] if h is not None else 'nothing'
        if back: seen[back[0], front].append(back[1])
        elif h is None:  # out through a window, or through a gap?
            t = min(((1.5 if d.x < 0 else -1.5) - hx) / (-d.x) if abs(d.x) > 1e-6 else 9, ((2.25 if d.y < 0 else -2.25) - hz) / (-d.y) if abs(d.y) > 1e-6 else 9); y = hy + d.z * t; x_, z_ = hx - d.x * t, hz - d.y * t
            if y > 2.03 or y < .84: void[round(x_, 1), round(y, 2), round(z_, 1)] += 1
print('[holes] seen from behind: part, what shows through it, rays, spread')
for k, p in sorted(seen.items(), key=lambda q: -len(q[1])):
    if len(p) > 2: q = np.array(p); print(k, len(p), q.min(0), q.max(0), p[0])
print('[void] above or below the windows', sorted(void.items(), key=lambda q: -q[1])[:25])
