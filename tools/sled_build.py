"""The sled for three: a wooden toboggan of the Davos kind. Two bent ash runners shod with iron, three trestles, seven slats, a cross bar with a rope, iron straps and bolts.
The second one sits higher, on a bench, and sees over the first; the third stands on treads on the long runner tails and holds the bent ash bow.
Two models, one sheet: Sled, as it lies about, its rope on the deck, and SledRide, the rope taut in the hands of whoever steers.
Modelled here, coloured by nodes, baked with its own shadows into one sheet. bash tools/hub_run.sh sled_build.py -> Assets/Alpspace/Ride/Sled.fbx, Sled.png, output/sled/look.png
Blender axes: x across, y ahead, z up, the snow at 0. In Unity z is ahead: it is turned round before the export."""
import math, os, random
from pathlib import Path
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
ROOT = Path(__file__).resolve().parents[1]; OUT = Path(os.environ.get("SLED_OUT") or ROOT / "Assets/Alpspace/Ride"); SHOT = ROOT / "output/sled"; SHOT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); R = random.Random(4)

def material(name, dark, light, rough, grain=None, spots=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; b = n.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough
    uv = n.nodes.new("ShaderNodeUVMap"); uv.uv_map = "Grain"; mp = n.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = grain or (9, 9, 9); n.links.new(uv.outputs[0], mp.inputs[0])
    a = n.nodes.new("ShaderNodeTexNoise"); a.inputs["Scale"].default_value = 1; a.inputs["Detail"].default_value = 7; a.inputs["Roughness"].default_value = .62; a.inputs["Distortion"].default_value = .5; n.links.new(mp.outputs[0], a.inputs["Vector"])
    r = n.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .34; r.color_ramp.elements[1].position = .66; r.color_ramp.elements[0].color = (*dark, 1); r.color_ramp.elements[1].color = (*light, 1); n.links.new(a.outputs[0], r.inputs[0])
    big = n.nodes.new("ShaderNodeTexNoise"); big.inputs["Scale"].default_value = 3.1; big.inputs["Detail"].default_value = 3; n.links.new(uv.outputs[0], big.inputs["Vector"])
    mix = n.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; ramp = n.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position = .35; ramp.color_ramp.elements[0].color = (.62, .58, .55, 1); ramp.color_ramp.elements[1].position = .6; ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
    n.links.new(big.outputs[0], ramp.inputs[0]); mix.inputs[0].default_value = spots; n.links.new(r.outputs[0], mix.inputs[6]); n.links.new(ramp.outputs[0], mix.inputs[7])
    edge = n.nodes.new("ShaderNodeVertexColor"); edge.layer_name = "Worn"; m2 = n.nodes.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.blend_type = "MIX"; m2.inputs[7].default_value = (*[min(1, c * 1.7 + .05) for c in light], 1); sep = n.nodes.new("ShaderNodeSeparateColor"); n.links.new(edge.outputs[0], sep.inputs[0]); k = n.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = .3; n.links.new(sep.outputs[0], k.inputs[0])
    n.links.new(k.outputs[0], m2.inputs[0]); n.links.new(mix.outputs[2], m2.inputs[6]); n.links.new(m2.outputs[2], b.inputs["Base Color"]); return m
WOOD = (2.2, 46, 46)  # u runs along the piece in metres: long fibres
MATS = [material("Ash", (.33, .165, .062), (.60, .345, .15), .5, WOOD, .8), material("Red", (.30, .016, .012), (.50, .035, .022), .4, (3, 60, 60), .7), material("Iron", (.055, .06, .068), (.16, .17, .19), .35, (40, 40, 40), .5), material("Rope", (.36, .27, .15), (.66, .55, .36), .9, (150, 22, 22), .6)]
bm = bmesh.new(); GR = bm.loops.layers.uv.new("Grain"); WO = bm.loops.layers.color.new("Worn")

def section(w, h, c):  # a board's cross-section with broken edges: corners (x, y), and which of its sides are the worn edges
    a, b = w / 2, h / 2; return [(-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c)], [False, True] * 4
def sweep(path, prof, worn, mat, up=(0, 0, 1), caps=True, size=lambda t: 1.0):
    P = [Vector(p) for p in path]; n = len(prof); L = [0]; off = R.uniform(0, 40); rings = []
    for a, b in zip(P, P[1:]): L.append(L[-1] + (b - a).length)
    per = [0]
    for i in range(n): per.append(per[-1] + math.dist(prof[i], prof[(i + 1) % n]))
    for i, p in enumerate(P):
        f = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); s = f.cross(Vector(up)).normalized(); u = s.cross(f).normalized(); k = size(i / (len(P) - 1)); rings.append([bm.verts.new(p + s * x * k + u * y * k) for x, y in prof])
    def face(vs, uvs, wear):
        q = bm.faces.new(vs); q.material_index = mat; q.smooth = True
        for l, uv in zip(q.loops, uvs): l[GR].uv = (uv[0] + off, uv[1] + off * .37); l[WO] = (wear, 0, 0, 1)
    for i in range(len(P) - 1):
        for j in range(n): k = (j + 1) % n; face((rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j]), ((L[i], per[j]), (L[i], per[j + 1]), (L[i + 1], per[j + 1]), (L[i + 1], per[j])), 1.0 if worn[j] else 0.0)
    if caps:
        face(rings[0][::-1], [(p[0] * .3, p[1]) for p in prof[::-1]], .35); face(rings[-1], [(p[0] * .3, p[1]) for p in prof], .35)
def disc(at, axis, r, h, mat=2, n=8):  # a bolt's round head
    f = Vector(axis).normalized(); s = f.orthogonal().normalized(); u = f.cross(s); A = [2 * math.pi * i / n for i in range(n)]; at = Vector(at)
    a, b = ([bm.verts.new(at + f * z + (s * math.cos(t) + u * math.sin(t)) * q) for t in A] for z, q in ((-.002, r), (h, r * .72)))
    for i in range(n): q = bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])); q.material_index = mat; q.smooth = True
    q = bm.faces.new(b); q.material_index = mat; q.smooth = True

TOP, GAUGE = .285, .205
def bent(y0, y1, z, rise, n=10):  # straight on the snow, then up and over in one curl at the front
    pts = [(y0, z + .035), (y0 + .07, z + .008), (y0 + .16, z), (y0 + .5, z), (y1 - .34, z)]
    for i in range(1, n + 1): a = math.pi * .62 * i / n; pts.append((y1 - .34 + rise * 1.02 * math.sin(a) + .10 * i / n, z + rise * (1 - math.cos(a)) * .74))
    return pts
run = bent(-1.30, .86, .032, .235)
for s in (-1, 1):
    lean = lambda z: GAUGE - .018 * min(1, z / TOP)
    sweep([(s * lean(z), y, z) for y, z in run], *section(.034, .050, .006), 0, up=(s, 0, 0) if False else (0, 0, 1) if False else (1, 0, 0))
    # the iron it runs on, bent up with it and screwed on
    low = []
    for i, (y, z) in enumerate(run): a, b = run[max(i - 1, 0)], run[min(i + 1, len(run) - 1)]; d = Vector((b[0] - a[0], b[1] - a[1])).normalized(); low.append((s * lean(z), y + d.y * .0205, z - d.x * .0205))
    sweep(low, *section(.026, .007, .002), 2, up=(1, 0, 0))
    # the rail under the slats, let into the trestles, with its end in the curl
    sweep([(s * (GAUGE - .03), y, TOP - .034) for y in (-.775, -.4, 0, .4, .66)], *section(.030, .036, .005), 0)
    for y in (-.60, -.02, .50):  # turned legs, a little thicker in the middle, standing astride
        a, b = Vector((s * GAUGE, y, .05)), Vector((s * (GAUGE - .032), y, TOP - .045)); pr = [(.0165 * math.cos(2 * math.pi * i / 8), .0165 * math.sin(2 * math.pi * i / 8)) for i in range(8)]; sweep([a.lerp(b, t) for t in (0, .25, .5, .75, 1)], pr, [False] * 8, 0, up=(0, 1, 0), caps=False, size=lambda t: .88 + .30 * math.sin(math.pi * t))
        sweep([(s * (GAUGE + .0185), y, .020), (s * (GAUGE + .0200), y, .075), (s * (GAUGE - .002), y, .100)], *section(.030, .0045, .0015), 2, up=(s, 0, 0)); disc((s * (GAUGE + .0195), y, .060), (s, 0, .05), .0065, .004)
    sweep([(s * (GAUGE - .010), .505, .110), (s * (GAUGE - .030), .30, TOP - .050)], *section(.012, .022, .003), 2, up=(1, 0, 0))
for y in (-.60, -.02, .50): sweep([(x, y, TOP - .060 - .012 * (1 - (x / .19) ** 2)) for x in (-.19, -.09, 0, .09, .19)], *section(.036, .030, .006), 0)  # what holds left and right together
W, gap = .0480, .0105
for i in range(7):  # the slats: rounded ends, no two quite the same length, red on the outside
    x = (i - 3) * (W + gap); y0, y1 = -.79 + .012 * abs(i - 3) + R.uniform(-.003, .003), .70 - .016 * abs(i - 3) + R.uniform(-.003, .003); sag = R.uniform(.0, .002)
    path = [(x, y0, TOP), (x, y0 + .012, TOP), (x, -.3, TOP - sag), (x, .2, TOP - sag), (x, y1 - .012, TOP), (x, y1, TOP)]
    pr, wo = section(W, .017, .0045); sweep(path, pr, wo, 1 if i in (0, 6) else 0, size=lambda t: .80 if t in (0, 1) else 1)
    for y in (-.60, -.02, .50): disc((x, y, TOP + .0072), (0, 0, 1), .0062, .0024)
# --- the bench for the second one ---
for s in (-1, 1): sweep([(s * .1735, y, TOP + .0085 + .093) for y in (-.725, -.715, -.40, -.39)], *section(.020, .190, .005), 0, size=lambda t: .86 if t in (0, 1) else 1)
for i in range(4):
    y = -.685 + i * .0855; pr, wo = section(.0755, .017, .0045); sweep([(x, y, TOP + .204 - .004 * (1 - (x / .205) ** 2)) for x in (-.205, -.195, -.08, .08, .195, .205)], pr, wo, 1 if i in (0, 3) else 0, size=lambda t: .84 if t in (0, 1) else 1)
    for s in (-1, 1): disc((s * .1735, y, TOP + .2112), (0, 0, 1), .0062, .0024)
# --- the bow the third one holds: one piece of ash, up from one runner, over and down to the other ---
def rnd(r, n=10): return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)], [False] * n
half = [(.2035, -.735, .040), (.2080, -.748, .150), (.2130, -.765, .285), (.2150, -.806, .480), (.2150, -.850, .690), (.2140, -.893, .890)]
for k in range(1, 6): a = math.pi / 2 * k / 5; half.append((.2140 - .085 * (1 - math.cos(a)), -.893 - .018 * math.sin(a), .890 + .085 * math.sin(a)))
bow = half + [(0, -.913, .977)] + [(-x, y, z) for x, y, z in half[::-1]]; sweep(bow, *rnd(.0155), 0, up=(0, 1, 0))
def at_bow(z): # where the bow is at a height
    for a, b in zip(half, half[1:]):
        if a[2] <= z <= b[2]: t = (z - a[2]) / (b[2] - a[2]); return Vector(a).lerp(Vector(b), t)
sweep([(-.118 + .236 * i / 32, -.913, .9765) for i in range(33)], *rnd(.0195, 8), 3, up=(0, 1, 0), size=lambda t: 1 if round(t * 32) % 2 else .90)  # wound with cord where the hands are
for z, m in ((.645, 0), (.745, 1)): # what the second one leans on
    e = at_bow(z); pr, wo = section(.015, .062, .0045); sweep([(x, e.y - .030 * (1 - (x / e.x) ** 2), z) for x in (-e.x, -.14, -.05, .05, .14, e.x)], pr, wo, m)
    for s in (-1, 1): disc((s * (e.x + .0150), e.y, z), (s, 0, 0), .0065, .004)
e = at_bow(.222); sweep([(x, e.y, .222) for x in (-e.x, -.09, 0, .09, e.x)], *section(.034, .030, .006), 0)  # across under the rails, or the bow would only stand on the runners
for s in (-1, 1):
    sweep([(s * (GAUGE + .0185), -.737, .020), (s * (GAUGE + .0195), -.740, .075), (s * (GAUGE + .0190), -.747, .130)], *section(.030, .0045, .0015), 2, up=(s, 0, 0)); disc((s * (GAUGE + .0205), -.744, .095), (s, 0, 0), .0065, .004)
    a = at_bow(.430); sweep([(s * (a.x + .0165), a.y, a.z + .012), (s * (a.x + .0150), a.y + .03, a.z - .012), (s * .2055, -.545, TOP + .010), (s * .2020, -.505, TOP - .004)], *section(.004, .018, .0012), 2, up=(0, .3, 1)); disc((s * (a.x + .0175), a.y, a.z), (s, 0, 0), .0065, .004); disc((s * .2030, -.515, TOP - .001), (s, 0, 0), .0058, .004)
    # where the feet stand: a plank on the tail of each runner, with cleats that grip
    pr, wo = section(.088, .015, .004); sweep([(s * .2035, y, .0550) for y in (-1.175, -1.163, -1.02, -.882, -.870)], pr, wo, 0, size=lambda t: .86 if t in (0, 1) else 1)
    for i in range(5): sweep([(s * .2035 + x, -1.140 + i * .058, .0635) for x in (-.036, .036)], *section(.011, .006, .0018), 2)
def onrun(k): return Vector((0, run[k][0], run[k][1]))
bar = onrun(-3); sweep([(x, bar.y - .002, bar.z - .012) for x in (-GAUGE - .035, -.12, 0, .12, GAUGE + .035)], [(.0165 * math.cos(2 * math.pi * i / 10), .0165 * math.sin(2 * math.pi * i / 10)) for i in range(10)], [False] * 10, 1, size=lambda t: .82 if t in (0, 1) else 1)  # the bar across the front
LOOSE = bm.faces.layers.int.new("Loose")  # 1: only as it lies about, 2: only as it is ridden
bm.faces.ensure_lookup_table(); base = len(bm.faces)
def rest(kind):
    global base
    bm.faces.ensure_lookup_table()
    for f in bm.faces[base:]: f[LOOSE] = kind
    base = len(bm.faces)
for s in (-1, 1): # rope: from the bar back over the slats, in a loop that lies on the deck
    disc((s * (GAUGE + .036), bar.y - .002, bar.z - .012), (s, 0, 0), .012, .006)
    a = [Vector((s * (.135 + .022 * math.cos(t)), bar.y - .002 + .022 * math.sin(t), bar.z - .012)) for t in ()]
rope = [(-.135, bar.y - .004, bar.z + .006), (-.150, bar.y - .10, bar.z + .015), (-.150, .52, TOP + .045), (-.140, .34, TOP + .021), (-.095, .20, TOP + .0185), (0, .150, TOP + .0185), (.095, .20, TOP + .0185), (.140, .34, TOP + .021), (.150, .52, TOP + .045), (.150, bar.y - .10, bar.z + .015), (.135, bar.y - .004, bar.z + .006)]
def smooth(p, n=5):
    p = [Vector(q) for q in p]; o = []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
        for k in range(n): t = k / n; o.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return o + [p[-1]]
sweep(smooth(rope), [(.0068 * math.cos(2 * math.pi * i / 6), .0068 * math.sin(2 * math.pi * i / 6)) for i in range(6)], [False] * 6, 3)
rest(1)
GRIP = Vector((.125, .42, .665)); cord = [(.0068 * math.cos(2 * math.pi * i / 6), .0068 * math.sin(2 * math.pi * i / 6)) for i in range(6)]
for s in (-1, 1): sweep([(s * .135, bar.y - .004, bar.z + .006), (s * .1335, bar.y - .10, bar.z + .110), (s * .129, .56, .525), (s * GRIP.x, GRIP.y + .004, GRIP.z - .004)], cord, [False] * 6, 3)
sweep([(x, GRIP.y, GRIP.z) for x in (-.150, -.140, 0, .140, .150)], *rnd(.0145), 0, up=(0, 1, 0), size=lambda t: .80 if t in (0, 1) else 1)
for s in (-1, 1): sweep([(s * GRIP.x + .0035 * math.sin(t * 2), GRIP.y + .0185 * math.cos(t), GRIP.z + .0185 * math.sin(t)) for t in [2 * math.pi * i / 10 for i in range(11)]], cord, [False] * 6, 3, up=(1, 0, 0), caps=False)
rest(2)
for s in (-1, 1):  # knots round the bar
    sweep([(s * .135 + .004 * math.sin(t * 2), bar.y - .002 + .0215 * math.cos(t), bar.z - .012 + .0215 * math.sin(t)) for t in [2 * math.pi * i / 10 for i in range(11)]], [(.0075 * math.cos(2 * math.pi * i / 6), .0075 * math.sin(2 * math.pi * i / 6)) for i in range(6)], [False] * 6, 3, up=(1, 0, 0), caps=False)
rest(0); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new("Both"); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new("Both", me); bpy.context.collection.objects.link(ob); [me.materials.append(m) for m in MATS]
bpy.context.view_layer.objects.active = ob; ob.select_set(True); me.set_sharp_from_angle(angle=math.radians(38)); me.calc_loop_triangles(); print("sled", len(me.loop_triangles), "triangles", [round(v, 3) for v in ob.dimensions])
me.uv_layers.new(name="UVMap"); me.uv_layers.active = me.uv_layers["UVMap"]; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=.003, area_weight=.2); bpy.ops.uv.pack_islands(margin=.003, rotate=True); bpy.ops.object.mode_set(mode="OBJECT")
sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 48; sc.render.threads_mode = "FIXED"; sc.render.threads = 2; sc.world = bpy.data.worlds.new("w"); S = 1024; img = {}
snow = bpy.data.meshes.new("Snow"); snow.from_pydata([(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [], [(0, 1, 2, 3)]); floor = bpy.data.objects.new("Snow", snow); bpy.context.collection.objects.link(floor)
for kind in ("DIFFUSE", "AO"):
    im = img[kind] = bpy.data.images.new(kind, S, S, float_buffer=True); im.colorspace_settings.name = "Non-Color"
    for m in MATS: t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = im; m.node_tree.nodes.active = t
    kw = dict(pass_filter={"COLOR"}) if kind == "DIFFUSE" else {}; bpy.ops.object.bake(type=kind, margin=6, use_clear=True, **kw)
a, b = (np.array(img[k].pixels[:], np.float32).reshape(S, S, 4)[..., :3] for k in ("DIFFUSE", "AO")); c = a * (.30 + .70 * np.clip(b * 1.15, 0, 1)) * 1.25; c = np.where(c <= .0031308, c * 12.92, 1.055 * np.power(np.clip(c, 1e-6, 1), 1 / 2.4) - .055)
fin = bpy.data.images.new("Sled", S, S); fin.pixels = np.dstack([np.clip(c, 0, 1), np.ones((S, S))]).astype(np.float32).ravel(); fin.filepath_raw = str(OUT / "Sled.png"); fin.file_format = "PNG"; fin.save()
# what the shader reads: white, with how much each part shines in alpha
col = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); shine = (.22, .40, .85, .12)
for p in me.polygons:
    for l in p.loop_indices: col.data[l].color = (1, 1, 1, shine[p.material_index])
me.color_attributes.remove(me.color_attributes["Worn"]); me.color_attributes.active_color = me.color_attributes["Col"]; me.uv_layers.remove(me.uv_layers["Grain"])
one = bpy.data.materials.new("Sled"); one.use_nodes = True; t = one.node_tree.nodes.new("ShaderNodeTexImage"); t.image = fin; one.node_tree.links.new(t.outputs[0], one.node_tree.nodes["Principled BSDF"].inputs["Base Color"]); one.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .45
for p in me.polygons: p.material_index = 0
me.materials.clear(); me.materials.append(one); floor.select_set(False)
# the two models, turned so that their nose is at Unity's +z
def only(kind, name):
    b = bmesh.new(); b.from_mesh(me); L = b.faces.layers.int["Loose"]; bmesh.ops.delete(b, geom=[f for f in b.faces if f[L] not in (0, kind)], context="FACES"); b.faces.layers.int.remove(b.faces.layers.int["Loose"]); m = bpy.data.meshes.new(name); b.to_mesh(m); b.free()
    m.materials.append(one); m.color_attributes.active_color = m.color_attributes["Col"]; m.calc_loop_triangles(); print(name, len(m.loop_triangles), "triangles"); o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o); return o
two = [only(1, "Sled"), only(2, "SledRide")]; ob.hide_render = True; bpy.ops.object.select_all(action="DESELECT")
for o in two: o.data.transform(Matrix.Rotation(math.pi, 4, "Z")); o.select_set(True)
bpy.context.view_layer.objects.active = two[0]
bpy.ops.export_scene.fbx(filepath=str(OUT / "Sled.fbx"), use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", bake_space_transform=True, mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=False, colors_type="LINEAR", path_mode="STRIP")
for o in two: o.data.transform(Matrix.Rotation(math.pi, 4, "Z"))
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); sun.data.energy = 3.2; sun.data.angle = .02; sun.rotation_euler = (.8, .25, .6); bpy.context.collection.objects.link(sun); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.45, .6, .9, 1); sc.world.node_tree.nodes["Background"].inputs[1].default_value = .7
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); bpy.context.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 50; sc.render.resolution_x, sc.render.resolution_y = 900, 620; sc.cycles.samples = 24; sc.view_settings.view_transform = "Standard"
for i, (at, shown) in enumerate((((2.4, 2.1, 1.35), 0), ((-2.1, -2.3, 1.3), 0), ((2.9, -.3, .7), 1), ((.9, -2.1, 1.5), 1))):
    two[0].hide_render, two[1].hide_render = shown == 1, shown == 0; cam.location = at; cam.rotation_euler = (Vector((0, -.12, .36)) - cam.location).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = str(SHOT / f"look{i}.png"); bpy.ops.render.render(write_still=True)
