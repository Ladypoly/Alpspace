"""HubCollision.fbx: Col_Floor (walkable: hut floor, deck, gondola step, summit snow) and Col_Solid. Early mode also writes a rough HubShell.fbx.
blender -b --factory-startup --python tools/hub_collision.py -- [rough]"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_layout as L, hub_lib as B
from mathutils import Vector
import numpy as np
from hub_bowl import outline, to_line, fits, snow_top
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
def snow_solid(step=1.1, grid=2.4):
    """Closed body of the snow round the hut, with the same soft end as the snow one sees (hub_bowl.py): it goes under the mountain's surface."""
    from mathutils.geometry import delaunay_2d_cdt
    O = [tuple(p) for p in outline(step).tolist()]; n = len(O); front = [(x, 22.0) for x in (-5, 0, 5)]; ring = O + front; n = len(ring); near = lambda x, z, r: any(math.hypot(x - a, z - b) < r for a, b in pts); pts = []
    for w, every in ((.5, 1), (1.3, 2), (2.3, 3)):
        for i in range(1, len(O) - 1, every):
            dx, dz = O[i + 1][0] - O[i - 1][0], O[i + 1][1] - O[i - 1][1]; l = math.hypot(dx, dz); x, z = O[i][0] + dz / l * w, O[i][1] - dx / l * w
            if fits(ring, x, z) and to_line(x, z) > w * .8 and not near(x, z, w * .8): pts.append((x, z))
    for z in [-13.5, -10, -6, -1.3] + [11, 13.8, 16.6, 19.4]:
        for x in (-10, -8, 0, 8, 10):
            if fits(ring, x, z) and to_line(x, z) > 1 and not near(x, z, .9): pts.append((x, z))
    for x, z in [(x, -14.4) for x in np.arange(-9, 9.1, 2.25)] + [(k * 9, z) for k in (-1, 1) for z in np.arange(-12.2, -2, 2.3)]:      # the drift against the walls
        if to_line(x, z) > 1 and not near(x, z, .8): pts.append((float(x), float(z)))
    for i, z in enumerate(np.arange(-30, 21, grid * .87)):
        for x in np.arange(-30 + (i % 2) * grid / 2, 34, grid):
            if fits(ring, x, z) and to_line(x, z) > 2.8 and not near(x, z, 1.2) and not (abs(x) < 7 and -13 < z < 10): pts.append((float(x), float(z)))
    P, _, T, own, _, _ = delaunay_2d_cdt([Vector(p) for p in ring + pts], [(i, (i + 1) % n) for i in range(n)], [], 0, 1e-5); at = {o: k for k, os_ in enumerate(own) for o in os_}; v = []
    for k, p in enumerate(P):
        o = min(own[k], default=n); y = snow_top(p.x, p.y, 0 if o < len(O) and abs(p.x) > 10.01 else None)
        if abs(p.x) < (9.9 if p.y > -1.3 else L.OX) and L.OZ0 - .2 < p.y < 11: y = min(y, -.02)
        v.append(Vector((p.x, p.y, y)))
    f = []
    for t in T:
        c = sum((P[i] for i in t), Vector((0, 0))) / 3
        if fits(ring, c.x, c.y): f.append(list(t) if (P[t[1]] - P[t[0]]).cross(P[t[2]] - P[t[0]]) > 0 else list(t)[::-1])
    b = len(v); v += [Vector((x, z, -4)) for x, z in ring]; c = len(v); v.append(Vector((0, -2, -4)))      # sides and floor, inside the mountain
    for i in range(n): j = (i + 1) % n; f += [[at[i], at[j], b + j, b + i], [c, b + i, b + j]]
    return B.Part(v, f, [[(0, 0)] * len(a) for a in f])

fl = B.Group('Col_Floor', ''); so = B.Group('Col_Solid', '')
fl.add(prism([(-L.OX, L.OZ0), (L.OX, L.OZ0), (L.OX, -1.2), (10, -1.2), (10, 11), (-10, 11), (-10, -1.2), (-L.OX, -1.2)], -.4, 0), 'c')
w = B.bx(19.8, 1.75, .3).mv(0, 11.775, -.3); w.v = [Vector((p.x, p.y, (0 if p.y < 11.5 else -.125) if p.z > -.1 else p.z)) for p in w.v]; fl.add(w, 'c')   # soft way down from the boards to the snow
fl.add(snow_solid(), 'c')
import hub_terrace as T; deck, _ = T.floor()
for poly in (T.BODY, T.PROW): fl.add(prism([p for p in poly], -.4, 0), 'c')      # the terrace over the cliff
w = B.bx(1.44, 1.90, .05).mv(sum(T.DIVE) / 2, 11.93, -.05); w.v = [Vector((p.x, p.y, p.z - (.05 if p.y > 12 else 0))) for p in w.v]; fl.add(w, 'c')      # the jumping plank out through the gap in its rail (practice_shape.py signs)
d, y = L.DOCK, L.DOCK_Y; fl.add(prism([(d[0] - 4.15, d[1] - 1.1), (d[0] + 2.35, d[1] - 1.1), (d[0] + 2.35, d[1] + 1.1), (d[0] - 4.15, d[1] + 1.1)], -.5, y), 'c'); fl.add(prism([(d[0] - 2.3, d[1] - 1.55), (d[0] + 2.35, d[1] - 1.55), (d[0] + 2.35, d[1] + 1.55), (d[0] - 2.3, d[1] + 1.55)], -.5, y), 'c')   # platform and the gondola's floor
import hub_lesson as LS; w = B.bx(LS.X1 - LS.X0, 2.3, .6).mv((LS.X0 + LS.X1) / 2, d[1], -.6); w.v = [Vector((p.x, p.y, (y if p.x > d[0] - 4.4 else L.snow_y(p.x, p.y) - .01) if p.z > -.1 else p.z)) for p in w.v]; fl.add(w, 'c')   # up to it from the snow, under the trodden ramp of hub_lesson.py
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
