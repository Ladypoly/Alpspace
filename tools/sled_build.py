"""The sled for two: a wooden toboggan of the Davos kind. Two bent ash runners shod with iron, three trestles, seven slats, a cross bar with a rope, iron straps and bolts.
Modelled here, coloured by nodes, baked with its own shadows into one sheet. bash tools/hub_run.sh sled_build.py -> Assets/Alpspace/Ride/Sled.fbx, Sled.png, output/sled/look.png
Blender axes: x across, y ahead, z up, the snow at 0. In Unity z is ahead."""
import math, os, random
from pathlib import Path
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / "Assets/Alpspace/Ride"; SHOT = ROOT / "output/sled"; SHOT.mkdir(parents=True, exist_ok=True)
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
run = bent(-.80, .86, .032, .235)
for s in (-1, 1):
    lean = lambda z: GAUGE - .018 * min(1, z / TOP)
    sweep([(s * lean(z), y, z) for y, z in run], *section(.034, .050, .006), 0, up=(s, 0, 0) if False else (0, 0, 1) if False else (1, 0, 0))
    # the iron it runs on, bent up with it and screwed on
    low = []
    for i, (y, z) in enumerate(run): a, b = run[max(i - 1, 0)], run[min(i + 1, len(run) - 1)]; d = Vector((b[0] - a[0], b[1] - a[1])).normalized(); low.append((s * lean(z), y + d.y * .0205, z - d.x * .0205))
    sweep(low, *section(.026, .007, .002), 2, up=(1, 0, 0))
    # the rail under the slats, let into the trestles, with its end in the curl
    sweep([(s * (GAUGE - .03), y, TOP - .034) for y in (-.74, -.4, 0, .4, .66)], *section(.030, .036, .005), 0)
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
def onrun(k): return Vector((0, run[k][0], run[k][1]))
bar = onrun(-3); sweep([(x, bar.y - .002, bar.z - .012) for x in (-GAUGE - .035, -.12, 0, .12, GAUGE + .035)], [(.0165 * math.cos(2 * math.pi * i / 10), .0165 * math.sin(2 * math.pi * i / 10)) for i in range(10)], [False] * 10, 1, size=lambda t: .82 if t in (0, 1) else 1)  # the bar across the front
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
for s in (-1, 1):  # knots round the bar
    sweep([(s * .135 + .004 * math.sin(t * 2), bar.y - .002 + .0215 * math.cos(t), bar.z - .012 + .0215 * math.sin(t)) for t in [2 * math.pi * i / 10 for i in range(11)]], [(.0075 * math.cos(2 * math.pi * i / 6), .0075 * math.sin(2 * math.pi * i / 6)) for i in range(6)], [False] * 6, 3, up=(1, 0, 0), caps=False)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new("Sled"); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new("Sled", me); bpy.context.collection.objects.link(ob); [me.materials.append(m) for m in MATS]
bpy.context.view_layer.objects.active = ob; ob.select_set(True); me.set_sharp_from_angle(angle=math.radians(38)); me.calc_loop_triangles(); print("sled", len(me.loop_triangles), "triangles", [round(v, 3) for v in ob.dimensions])
me.uv_layers.new(name="UVMap"); me.uv_layers.active = me.uv_layers["UVMap"]; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=.003, area_weight=.2); bpy.ops.uv.pack_islands(margin=.003, rotate=True); bpy.ops.object.mode_set(mode="OBJECT")
sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 48; sc.render.threads_mode = "FIXED"; sc.render.threads = 6; sc.world = bpy.data.worlds.new("w"); S = 1024; img = {}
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
# into Unity's axes as numbers: x across, y up, z ahead
keep = me.copy()
bpy.ops.export_scene.fbx(filepath=str(OUT / "Sled.fbx"), use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", bake_space_transform=True, mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=False, colors_type="LINEAR", path_mode="STRIP")
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); sun.data.energy = 3.2; sun.data.angle = .02; sun.rotation_euler = (.8, .25, .6); bpy.context.collection.objects.link(sun); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.45, .6, .9, 1); sc.world.node_tree.nodes["Background"].inputs[1].default_value = .7
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); bpy.context.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 50; sc.render.resolution_x, sc.render.resolution_y = 900, 620; sc.cycles.samples = 24; sc.view_settings.view_transform = "Standard"
for i, at in enumerate(((2.0, 2.0, 1.25), (-1.9, -1.7, 1.0))): cam.location = at; cam.rotation_euler = (Vector((0, 0, .15)) - cam.location).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = str(SHOT / f"look{i}.png"); bpy.ops.render.render(write_still=True)
