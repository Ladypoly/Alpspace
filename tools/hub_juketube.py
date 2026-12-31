"""The lamp tube round the jukebox as its volume meter: one mesh, half a glass tube up both sides and round the arch, chrome rings between its five pieces on each side.
uv.x: height along a side, 0 at the foot .. 1 in the middle of the arch (rings: 2 + the same); uv.y: across the glass, -1 .. 1. Alpspace/JukeTube fills it.
Axes and place like tools/hub_sleeve.py.      bash tools/hub_run.sh hub_juketube.py"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, hub_lib as B
from hub_fort import HUB
from mathutils import Vector
R, FOOT, MID, Y, r, PARTS = .345, .20, 1.115, -.4490, .0165, 5      # arch, foot of the sides, where the arch begins, the panel's face, glass, pieces a side
SIDE = MID - FOOT; L = SIDE + R * math.pi / 2
def at(d, s):
    """Place, direction and outward side at length d along the side s."""
    if d <= SIDE: return Vector((s * R, 0, FOOT + d)), Vector((0, 0, 1)), Vector((s, 0, 0))
    a = (d - SIDE) / R; return Vector((s * R * math.cos(a), 0, MID + R * math.sin(a))), Vector((-s * math.sin(a), 0, math.cos(a))), Vector((s * math.cos(a), 0, math.sin(a)))
V, F, UV, N = [], [], [], []
def skin(rows, turn):
    b = len(V); n = len(rows[0])
    for q in rows:
        for p, m, u in q: V.append(p); N.append(m.normalized()); UV.append(u)
    for i in range(len(rows) - 1):
        for k in range(n - 1): f = [b + i * n + k, b + i * n + k + 1, b + (i + 1) * n + k + 1, b + (i + 1) * n + k]; F.append(f)
def right():
    """Every face looks the way its normals do."""
    for i, f in enumerate(F):
        a, b, c = (V[k] for k in f[:3]); g = (b - a).cross(c - a)
        if g.length < 1e-12: a, b, c = V[f[0]], V[f[2]], V[f[3]]; g = (b - a).cross(c - a)
        if g.dot(sum((N[k] for k in f), Vector())) < 0: F[i] = f[::-1]
K = 7      # across the front of the glass, a little more than half round: the rest is in the panel
def ring(p, t, o, rad, u, tilt=0): return [(p + o * (rad * math.sin(a)) + Vector((0, Y - rad * math.cos(a), 0)), o * math.sin(a) + Vector((0, -math.cos(a), 0)) + t * tilt, (u, math.sin(a))) for a in (math.radians(-104 + 208 * k / (K - 1)) for k in range(K))]
for s in (-1, 1):
    ds = [0, SIDE] + [SIDE + (L - SIDE) * i / 12 for i in range(1, 13)]; skin([ring(*at(d, s), r, d / L) for d in ds], s)
for s in (-1, 1):
    for k in range(PARTS + 1):
        if k == PARTS and s > 0: continue      # one ring in the middle of the arch
        d = L * k / PARTS; p, t, o = at(d, s); w, R2 = .0095 if k in (0, PARTS) else .0070, r + .0052; u = 2 + k / PARTS
        skin([ring(p - t * w, t, o, r - .001, u, -4), ring(p - t * w, t, o, R2 - .0018, u, -1.6), ring(p - t * (w - .0022), t, o, R2, u, -.35), ring(p + t * (w - .0022), t, o, R2, u, .35), ring(p + t * w, t, o, R2 - .0018, u, 1.6), ring(p + t * w, t, o, r - .001, u, 4)], s)
right(); bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new('JukeTube'); me.from_pydata([tuple(p) for p in V], [], F); u = me.uv_layers.new(name='uv')
for l in me.loops: u.data[l.index].uv = UV[l.vertex_index]
me.polygons.foreach_set('use_smooth', [True] * len(F)); me.update(); me.normals_split_custom_set_from_vertices([tuple(n) for n in N]); me.materials.append(bpy.data.materials.new('HutPlay')); o = bpy.data.objects.new('JukeTube', me); bpy.context.scene.collection.objects.link(o); me.calc_loop_triangles()
print('[tube]', len(me.loop_triangles), 'triangles', len(V), 'corners, a side', round(L, 3)); B.export_fbx([o], os.path.join(os.path.dirname(HUB), 'HutPlay', 'JukeTube.fbx'))
