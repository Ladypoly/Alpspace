"""HubCollision.fbx: Col_Floor (walkable: hut floor, deck, gondola step, summit snow) and Col_Solid. Early mode also writes a rough HubShell.fbx.
blender -b --factory-startup --python tools/hub_collision.py -- [rough]"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_layout as L, hub_lib as B
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)

def prism(poly, z0, z1):
    n = len(poly); v = [Vector((x, y, z)) for z in (z0, z1) for x, y in poly]; from mathutils.geometry import tessellate_polygon
    t = [list(a) for a in tessellate_polygon([[Vector((x, y, 0)) for x, y in poly]])]; f = []
    for a in t:
        p, q, r = [v[i] for i in a]; a = a if (q - p).cross(r - p).z > 0 else a[::-1]; f += [[i + n for i in a], a[::-1]]
    f += [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)]; return B.Part(v, f, [[(0, 0)] * len(a) for a in f])
def solid(b):
    c, s, t = b['c'], b['s'], math.radians(b['rotY']); P = B.bx(s[0], s[2], s[1]); ct, st = math.cos(t), math.sin(t)
    return P.fn(lambda p: Vector((c[0] + p.x * ct + p.y * st, c[2] - p.x * st + p.y * ct, c[1] - s[1] / 2 + p.z)))
def snow_solid(rings=(9, 11, 13.5, 16, 18.5, 20, 21.5, 22.7, 24, 26, 29), n=56):
    """Closed snow body: contour rings of the cap's distance measure round (0,-2)."""
    angs = [2 * math.pi * i / n for i in range(n)]; ca = math.atan2(24, 10)
    for t in (ca, math.pi - ca): angs[min(range(n), key=lambda i: abs(angs[i] - t))] = t
    v = []; 
    for R in rings:
        for a in angs:
            dx, dz = math.cos(a), math.sin(a); lo, hi = 0, 80
            for _ in range(40):
                m = (lo + hi) / 2
                if L.r_eff(dx * m, -2 + dz * m) < R: lo = m
                else: hi = m
            x, z = dx * lo, -2 + dz * lo; over = max(0, z - 21.98); z = 22 if over else z; y = L.snow_y(x, z) - over * .9
            if abs(x) < 9.9 and -15.2 < z < 11: y = min(y, -.02)
            v.append(Vector((x, z, y)))
    N = len(rings); top = len(v); v.append(Vector((0, -2, -.4))); f = [[top, i, (i + 1) % n] for i in range(n)]
    for r in range(N - 1):
        for i in range(n): f.append([r * n + i, (r + 1) * n + i, (r + 1) * n + (i + 1) % n, r * n + (i + 1) % n])
    b = len(v); v += [Vector((v[(N - 1) * n + i].x * .97, v[(N - 1) * n + i].y * .97, -12)) for i in range(n)]; c = len(v); v.append(Vector((0, -2, -12)))
    for i in range(n): f += [[(N - 1) * n + i, b + i, b + (i + 1) % n, (N - 1) * n + (i + 1) % n], [c, b + (i + 1) % n, b + i]]
    return B.Part(v, f, [[(0, 0)] * len(a) for a in f])

fl = B.Group('Col_Floor', ''); so = B.Group('Col_Solid', '')
c0, c1 = L.CABLE[1] - .9, L.CABLE[1] + .9
fl.add(prism([(-10, -15), (10, -15), (10, c0), (11.3, c0), (11.3, c1), (10, c1), (10, 11), (-10, 11)], -.4, 0), 'c')
w = B.bx(19.8, 1.75, .3).mv(0, 11.775, -.3); w.v = [Vector((p.x, p.y, (0 if p.y < 11.5 else -.125) if p.z > -.1 else p.z)) for p in w.v]; fl.add(w, 'c')   # soft way down from the boards to the snow
fl.add(snow_solid(), 'c')
for b in L.solids(): so.add(solid(b), 'c')
for sg in (-1, 1):   # roof slabs keep fliers out
    e, zz = L.EAVE_X, L.roof_y(0); P = B.bx(1, L.ROOF_Z1 - L.ROOF_Z0, .5)
    P.fn(lambda p: Vector((sg * (p.x + .5) * e, p.y + (L.ROOF_Z0 + L.ROOF_Z1) / 2, L.roof_y((p.x + .5) * e) + .15 + p.z)))
    if sg < 0: P.f = [f[::-1] for f in P.f]
    so.add(P, 'c')
m = bpy.data.materials.new('Col'); objs = [B.build(g, lambda n: m) for g in (fl, so)]
for o in objs:
    o.data.uv_layers.remove(o.data.uv_layers['bake']); o.data.color_attributes.remove(o.data.color_attributes[0]); o.data.calc_loop_triangles(); print(o.name, len(o.data.loop_triangles), 'tris', [round(x, 2) for x in o.dimensions])
B.export_fbx(objs, os.path.join(L.OUT, 'HubCollision.fbx'))
if 'rough' in sys.argv:
    g = B.Group('HubShell', '')
    for b in L.solids(): g.add(solid(b), 'HubShell')
    for it in fl.items + so.items[-2:]: g.add(it[0], 'HubShell')
    m = bpy.data.materials.new('HubShell'); B.export_fbx([B.build(g, lambda n: m)], os.path.join(L.OUT, 'HubShell.fbx'))
