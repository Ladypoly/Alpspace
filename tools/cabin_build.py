"""The cable car: the room players wait in while the hut or a slope loads, and the whole vehicle that docks at the hut. Unity axes: x right, y up, z ahead.
blender -b --factory-startup --python-exit-code 1 --python tools/cabin_build.py ; pictures: tools/gondola_shot.py
The parts are modelled in gondola_room.py and gondola_shell.py with gondola_kit.py. Colour: rgb tint (up to 1.35); alpha is how far a part swings in the room, and shade in hollows on the outside.
The storm outside (Cabin_Outside): UV of the passing parts is (phase, kind): 0 still, 1 pylon, 2 cabin coming the other way."""
import bpy, bmesh, sys, os, math, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hub_lib import export_fbx
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import gondola_room, gondola_shell
from gondola_kit import Geo, Outline, rot

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "Assets", "Alpspace", "Cabin")
bpy.ops.wm.read_factory_settings(use_empty=True)
TOP = gondola_room.TOP
T0 = time.time()
said = lambda *a: print(f"{time.time() - T0:5.0f}s", *a, flush=True)


def B(p):
    """Unity to Blender."""
    p = np.asarray(p, float)
    return np.stack([-p[..., 0], -p[..., 2], p[..., 1]], -1)


def make(name, g):
    me = bpy.data.meshes.new(name)
    me.from_pydata(B(g.v).tolist(), [], [f[::-1] for f in g.f])
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array([q for f in g.uv for q in f[::-1]], np.float32).ravel())
    col = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    t = np.array([c for f, c in zip(g.f, g.tint) for _ in f], np.float32)
    col.data.foreach_set("color", np.clip(t * [1 / 1.35, 1 / 1.35, 1 / 1.35, 1], 0, 1).astype(np.float32).ravel())
    me.uv_layers.new(name="In").data.foreach_set("uv", np.array([(r, 0) for f, r in zip(g.f, g.within) for _ in f], np.float32).ravel())
    me.color_attributes.active_color = col
    me.attributes.new("keep", "INT", "FACE").data.foreach_set("value", np.array(g.kept, np.int32))
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.00025)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(me)
    bm.free()
    return o


def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def seen(o, eyes, others=(), far=9e9):
    """Whatever no eye sees goes. Returns that rest as an object, since the bake needs it for shade."""
    q = np.random.default_rng(3)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.faces.ensure_lookup_table()
    trees = [BVHTree.FromBMesh(bm)] + [BVHTree.FromPolygons([v.co for v in k.data.vertices], [tuple(p.vertices) for p in k.data.polygons]) for k in others]
    E = B(eyes)
    keep = bm.faces.layers.int["keep"]
    ok = np.array([f[keep] > 0 for f in bm.faces])
    for f in bm.faces:
        if ok[f.index]:
            continue
        c, n = np.array(f.calc_center_median()), np.array(f.normal)
        co = np.array([v.co for v in f.verts])
        pts = np.concatenate([[c], c + (co - c) * .85])
        area = f.calc_area()
        if area > .008:
            pts = np.concatenate([pts, q.dirichlet(np.ones(len(co)) * .6, int(min(300, area / .005))) @ co])
        front = E[(E - c) @ n > .004]
        if len(pts) > 60:
            front = front[:60]
        for e in front:
            for a in pts:
                d = e - a
                l = np.linalg.norm(d)
                if all(t.ray_cast(Vector(a + n * .0006), Vector(d / l), l)[0] is None for t in trees):
                    ok[f.index] = True
                    break
            if ok[f.index]:
                break
    for _ in range(2):  # no holes: a face mostly among seen ones stays
        more = [f.index for f in bm.faces if not ok[f.index] and sum(any(ok[k.index] for k in e.link_faces if k is not f) for e in f.edges) * 2 > len(f.edges)]
        ok[more] = True
    rest = bm.copy()
    rest.faces.ensure_lookup_table()
    bmesh.ops.delete(rest, geom=[f for f in rest.faces if ok[f.index]], context="FACES")
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not ok[f.index]], context="FACES")
    me = o.data.copy()
    rest.to_mesh(me)
    bm.to_mesh(o.data)
    said(o.name, "seen", int(ok.sum()), "of", len(ok), "faces,", tris(o), "triangles")
    ro = bpy.data.objects.new(o.name.split("_")[0] + "_Rest" if o.name == "Cabin_Room" else o.name + "_rest", me)
    bpy.context.scene.collection.objects.link(ro)
    return ro


def normals(o, smooth=48):
    """Chamfers bend the light, the faces between them stay flat."""
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    o.data.shade_smooth()
    o.data.set_sharp_from_angle(angle=math.radians(smooth))
    m = o.modifiers.new("w", "WEIGHTED_NORMAL")
    m.keep_sharp, m.weight, m.mode = True, 60, "FACE_AREA"
    bpy.ops.object.modifier_apply(modifier="w")


def shade(o, others=(), rays=56, reach=.75, floor=None):
    """Shade in hollows, into the colour's alpha."""
    me = o.data
    V_, P = [v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons]
    trees = [BVHTree.FromPolygons(V_, P)] + [BVHTree.FromPolygons([v.co for v in k.data.vertices], [tuple(p.vertices) for p in k.data.polygons]) for k in others]
    r = np.random.default_rng(5)
    a, b = np.random.default_rng(1).random(rays), np.arange(rays) / rays
    D = np.stack([np.cos(a * 6.2832) * np.sqrt(b), np.sin(a * 6.2832) * np.sqrt(b), np.sqrt(1 - b)], 1)
    col = np.zeros(len(me.loops) * 4, np.float32)
    att = me.color_attributes["Col"]
    att.data.foreach_get("color", col)
    col = col.reshape(-1, 4)
    known = {}
    for p in me.polygons:
        c = np.array(p.center)
        for li in p.loop_indices:
            n, v = np.array(me.corner_normals[li].vector), me.loops[li].vertex_index
            k = (v, *(n * 12).round().astype(int))
            if k not in known:
                x = np.cross(n, (0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0))
                x /= np.linalg.norm(x)
                at = np.array(V_[v])
                d = c - at
                at = at + d * min(.15, .008 / (np.linalg.norm(d) + 1e-9)) + n * .003 + np.array(p.normal) * .002
                hit = 0.0
                for w in D @ np.stack([x, np.cross(n, x), n]):
                    best = 1.0
                    for t in trees:
                        q = t.ray_cast(Vector(at), Vector(w), reach)
                        if q[0] is not None:
                            best = min(best, (q[3] / reach) ** .5)
                    hit += 1 - best
                known[k] = 1 - hit / rays
            col[li, 3] = known[k]
    att.data.foreach_set("color", col.ravel())
    said(o.name, "shaded", len(known), "corners, mean", round(float(col[:, 3].mean()), 3))


q = np.random.default_rng(3)
inside = np.stack([q.uniform(-1.38, 1.38, 400), q.uniform(.35, 2.45, 400), q.uniform(-2.12, 2.12, 400)], 1)
inside = inside[(np.abs(inside[:, 0]) < .90) | (inside[:, 1] > .85)][:200]
a = q.uniform(0, 6.2832, 140)
d = q.uniform(2.6, 9, 140)
around = np.stack([np.cos(a) * d * .85, q.uniform(.35, 2.6, 140), np.sin(a) * (d + .8)], 1)
high = np.stack([np.cos(a[:24]) * 9, np.full(24, 5.5), np.sin(a[:24]) * 9], 1)
dock = np.stack([q.uniform(-1.0, 1.0, 60), q.uniform(1.0, 1.9, 60), q.uniform(-4.4, -2.6, 60)], 1)
ROOM, LAMPS = gondola_room.build()
O_CAB = make("Cabin_Room", ROOM)
O_SHELL = make("Gondola_Shell", gondola_shell.shell())
O_DOOR = make("Gondola_Door", gondola_shell.leaf())
O_DOORL = make("Gondola_DoorL", gondola_shell.leaf(True))
O_FAR = make("Gondola_Far", gondola_shell.far())
O_STAND = make("Gondola_Stand", gondola_shell.stand_())
O_MAST = make("Gondola_Mast", gondola_shell.mast())
said("modelled", [(o.name, tris(o)) for o in (O_CAB, O_SHELL, O_DOOR, O_DOORL, O_FAR, O_STAND)])
O_REST = seen(O_CAB, np.concatenate([inside, dock, around[:70]]), [O_SHELL])
drop = [seen(O_SHELL, np.concatenate([around, high, dock, inside[:60]]), [O_CAB]), seen(O_STAND, np.concatenate([dock + [0, 0, -.3], around * [1.2, 1, 1.2] + [0, 0, -2.5], high * [1, .8, 1]]))]
for o in (O_CAB, O_SHELL, O_DOOR, O_DOORL, O_FAR, O_STAND, O_MAST):
    normals(o)
shade(O_SHELL, [O_CAB])
shade(O_DOOR, [O_SHELL])
shade(O_DOORL, [O_SHELL])
shade(O_FAR)
shade(O_STAND)
shade(O_MAST)
for o in drop:
    bpy.data.objects.remove(o)
frost_f, frost_u = gondola_room.frost()

# ==== outside ===========================================================================================
out_v, out_f, out_c, out_uv, out_n2 = [], [], [], [], []


def add(v, f, c, phase, kind, a=1.0):
    """c: one colour per vertex, light already in it; the shader adds sun and haze."""
    o = len(out_v)
    out_v.extend(np.asarray(v, float).tolist())
    out_f.extend((np.asarray(f) + o).tolist())
    out_c.extend(np.concatenate([np.asarray(c, float), np.broadcast_to(np.asarray(a, float).reshape(-1, 1), (len(v), 1))], 1).tolist())
    out_n2.extend([(phase, kind)] * len(v))


def solid(g, phase, kind, cols):
    """A Geo as flat-shaded triangles, lit by sun and sky here since it moves and no bake can hold it."""
    sun = np.array([-.5505, .4204, .7206])
    V, F, C = [], [], []
    for f, tint in zip(g.f, g.tint):
        p = np.array([g.v[i] for i in f])
        n = np.cross(p[1] - p[0], p[2] - p[0])
        n /= np.linalg.norm(n) + 1e-12
        lit = np.array([1, .80, .55]) * max(n @ sun, 0) * 1.0 + np.array([.34, .44, .72]) * (.55 + .45 * n[1])
        for k in range(1, len(f) - 1):
            b = len(V)
            V += [p[0], p[k], p[k + 1]]
            C += [np.clip(np.array(tint[:3]) * lit / 1.5, 0, 1)] * 3
            F.append((b, b + 1, b + 2))
    add(V, F, C, phase, kind)


RED, CREAM, IRON, SNOW, GLASS = (.55, .07, .05), (.74, .71, .64), (.30, .32, .36), (.92, .95, 1.0), (.10, .16, .25)
WIRE = 3.75
g = Geo()
for x in (0, -7.0):  # the wires, ours and the one coming back
    g.tube([(x, WIRE, z) for z in np.linspace(-66, 66, 9)], .022, 3, "steel", (.16, .17, .2), False)
g.tube([(0, TOP + .1, 0), (0, WIRE + .1, 0)], .06, 6, "steel", RED)
solid(g, 0, 0, None)


def pylon(phase):
    g = Geo()
    box = lambda c, s, col: g.box(c, s, "steel", col, bevel=0)
    g.tube([(-3.5, -36, 0), (-3.5, -18, 0), (-3.5, 4.6, 0)], [.95, .7, .42], 10, "steel", CREAM)
    g.tube([(-3.5, .9, 0), (-3.5, 1.5, 0)], .475, 10, "steel", RED, False)
    box((-3.5, 4.75, 0), (8.6, .42, .5), RED)
    box((-3.5, 5.02, 0), (8.5, .15, .46), SNOW)
    for x in (0, -7.0):
        box((x, 4.35, 0), (.16, .55, .3), RED)
        box((x, 4.06, 0), (.12, .16, 2.5), IRON)
        for z in (-1.05, -.63, -.21, .21, .63, 1.05):
            g.lathe([(0, -.05), (.17, -.05), (.17, .05), (0, .05)], (x, 3.95, z), 8, "steel", (.2, .2, .23), rot("z", -90))
    for y in np.arange(-6, 4.2, .6):
        box((-3.5, y, -.62), (.42, .035, .035), IRON)
    for x in (-3.71, -3.29):
        g.tube([(x, -7, -.62), (x, 4.4, -.62)], .022, 4, "steel", IRON, False)
    solid(g, phase, 1, None)


pylon(.30)
pylon(.80)


def other(phase):
    """The cabin that comes down the other wire: ours from afar."""
    g = Geo()
    o = Outline(1.62, 2.37, 2.345, .67, .67, .645, seg=3)
    rows = [(-.16, -.31, IRON), (0, -.10, RED), (0, .655, CREAM), (0, .80, GLASS), (0, 2.08, RED), (0, 2.36, SNOW), (-.35, 2.68, SNOW), (-.60, 2.80, SNOW)]
    move = np.array([-7, 0, 0])
    for (a0, y0, c), (a1, y1, _) in zip(rows, rows[1:]):
        g.quads([[o.at(t, y0, a0) + move for t in range(o.N + 1)], [o.at(t, y1, a1) + move for t in range(o.N + 1)]], "steel", c, flip=True)
    g.poly([o.at(t, 2.80, -.60) + move for t in range(o.N)][::-1], "steel", SNOW)
    for sx in (-1, 1):
        for z in (-1.7, -.57, .57, 1.7):
            g.box((sx * 1.62 - 7, 1.44, z), (.05, 1.30, .09), "steel", RED, bevel=0)
    for z in (-.4, .4):
        g.tube([(-7, 2.7, z), (-7, WIRE + .08, z * .15)], .06, 6, "steel", RED)
    solid(g, phase, 2, None)


other(.15)

SUN = np.array([-.5505, .4204, .7206])
# two specks at the ends keep Unity from hiding the moving parts too early
add([(-9, -60, -120), (-9, -60, -120.01), (-8.99, -60, -120)], [(0, 1, 2)], [(0, 0, 0)] * 3, 0, 5)
add([(3, 6, 120), (3, 6, 120.01), (3.01, 6, 120)], [(0, 1, 2)], [(0, 0, 0)] * 3, 0, 5)
v = np.array(out_v)
me = bpy.data.meshes.new("Cabin_Outside")
me.from_pydata(np.stack([-v[:, 0], -v[:, 2], v[:, 1]], 1).tolist(), [], [tuple(f)[::-1] for f in out_f])
vi = np.zeros(len(me.loops), int)
me.loops.foreach_get("vertex_index", vi)
me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(out_n2, np.float32)[vi].ravel())
col = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
col.data.foreach_set("color", np.array(out_c, np.float32)[vi].ravel())
me.color_attributes.active_color = col
O_OUT = bpy.data.objects.new("Cabin_Outside", me)
bpy.context.scene.collection.objects.link(O_OUT)
# ---- the storm: a dome of fog, and cards the shader blows past the windows ---------------------------------


def plain(name, V, F, U, U2=None):
    v = np.array(V, float)
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.stack([-v[:, 0], -v[:, 2], v[:, 1]], 1).tolist(), [], F)
    vi = np.zeros(len(me.loops), int)
    me.loops.foreach_get("vertex_index", vi)
    for n_, u in (("UVMap", U), ("Seed", U2)):
        if u is not None:
            me.uv_layers.new(name=n_).data.foreach_set("uv", np.array(u, np.float32)[vi].ravel())
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


V, F, U = [], [], []
nu, nv = 28, 12
for j in range(nv + 1):
    e = math.radians(-90 + 180 * j / nv)
    for i in range(nu + 1):
        a = 2 * math.pi * i / nu
        V.append((math.sin(a) * math.cos(e) * 140, math.sin(e) * 140, math.cos(a) * math.cos(e) * 140))
        U.append((i / nu, j / nv))
for j in range(nv):
    for i in range(nu):
        a = j * (nu + 1) + i
        F.append((a, a + 1, a + nu + 2, a + nu + 1))
O_FOG = plain("Cabin_Fog", V, F, U)
V, F, U, U2 = [], [], [], []
sr = np.random.default_rng(17)
FLAKES, GUSTS = 1150, 12
for k in range(FLAKES + GUSTS):
    gust = k >= FLAKES
    if gust:
        x, y = (1 if k % 2 else -1) * sr.uniform(3.2, 7), sr.uniform(-.5, 3)
    else:
        x, y = math.copysign(abs(sr.normal(0, 1)) ** 1.2 * 4.2 + (1.95 if k % 5 else 0), sr.random() - .5), sr.uniform(-2.5, 5)
    ph, sz = sr.random(), sr.random()
    o_ = len(V)
    for cx, cy in ((0, 0), (1, 0), (1, 1), (0, 1)):
        V.append((x + cx - .5, y + cy - .5, 0))  # a metre wide only for the export, which throws away cards without a size
        U.append((cx, cy))
        U2.append((ph, sz + (2 if gust else 0)))
    F.append((o_, o_ + 1, o_ + 2, o_ + 3))
for q in (-14, 14):
    o_ = len(V)
    V += [(q, q / 3, q), (q, q / 3, q + .001), (q + .001, q / 3, q)]
    U += [(0, 0)] * 3
    U2 += [(0, 9)] * 3
    F.append((o_, o_ + 1, o_ + 2))
O_SNOW = plain("Cabin_Snow", V, F, U, U2)
O_FROST = plain("Cabin_Frost", [p for f in frost_f for p in f], [tuple(range(k * 4, k * 4 + 4)) for k in range(len(frost_f))], [q for u in frost_u for q in u])
mist_f, mist_u = gondola_room.mist()
O_MIST = plain("Gondola_Mist", [p for f in mist_f for p in f], [tuple(range(k * 4, k * 4 + 4))[::-1] for k in range(len(mist_f))], [q for u in mist_u for q in u])
bpy.context.view_layer.update()

# ---- second UV of the room, for the baked light: big faces get more room than knobs --------------------------------------
bpy.ops.object.select_all(action="DESELECT")
O_CAB.select_set(True)
bpy.context.view_layer.objects.active = O_CAB
for o in (O_CAB, O_REST):
    o.data.uv_layers.remove(o.data.uv_layers["In"])
O_CAB.data.uv_layers.new(name="Light")
O_CAB.data.uv_layers.active = O_CAB.data.uv_layers["Light"]
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0015, area_weight=.4, correct_aspect=True, scale_to_bounds=False)
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.pack_islands(margin=.002, margin_method="FRACTION", rotate=True, scale=True)
bpy.ops.object.mode_set(mode="OBJECT")
O_CAB.data.uv_layers.active = O_CAB.data.uv_layers["UVMap"]
O_CAB.data.uv_layers["UVMap"].active_render = True
uv = np.zeros(len(O_CAB.data.loops) * 2, np.float32)
O_CAB.data.uv_layers["Light"].data.foreach_get("uv", uv)
print("light uv from", uv.min().round(3), "to", uv.max().round(3))
GONDOLA = (O_SHELL, O_DOOR, O_DOORL, O_FAR, O_STAND, O_MAST, O_MIST)
for o in (O_CAB, O_REST, O_FROST, O_OUT, O_FOG, O_SNOW, *GONDOLA):
    p = np.array([v.co for v in o.data.vertices])
    said(o.name, "triangles", tris(o), "vertices", len(p), "from", p.min(0).round(2), "to", p.max(0).round(2))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "output", "gondola", "gondola.blend"))
if "outside" not in sys.argv:  # "outside": only the gondola's own file; the room's keeps the light baked for it
    export_fbx([O_CAB, O_REST, O_FROST, O_OUT, O_FOG, O_SNOW], os.path.join(OUT, "Cabin.fbx"))
export_fbx(list(GONDOLA), os.path.join(OUT, "Gondola.fbx"))
print("lamps", LAMPS)
