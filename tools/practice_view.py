"""The trick ramp in its surroundings before Unity: output/practice/shape.bin with its own vertex light, ground, rocks and trees from output/practice/scene4.npz. Processor only.
bash tools/hub_run.sh practice_view.py "name,x,y,z,yaw,pitch,degrees across;..." [lines]"""
import bpy, struct, math, sys, json, numpy as np
from mathutils import Vector
R = "R:/UNITY/Altspace/Alpspace/"; W = R + "output/practice/"; A = sys.argv[sys.argv.index("--") + 1:]; s = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def shape():
    b = open(W + "shape.bin", "rb").read(); o = 4; out = {}
    for _ in range(struct.unpack_from("<i", b)[0]):
        n = struct.unpack_from("<i", b, o)[0]; name = b[o + 4:o + 4 + n].decode(); o += 4 + n; a = []
        for k in range(5): c, w = struct.unpack_from("<ii", b, o); a.append(np.frombuffer(b, "<f4" if k < 4 else "<i4", c * w, o + 8).reshape(c, w)); o += 8 + c * w * 4
        out[name] = a
    return out
def mesh(name, p, f, m, col=None, uv=None, smooth=False, at=None):
    p = np.asarray(p, float); me = bpy.data.meshes.new(name); me.from_pydata(p[:, [0, 2, 1]].tolist(), [], np.asarray(f)[:, ::-1].tolist()); me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons))
    if col is not None: c = me.attributes.new("L", "FLOAT_COLOR", "POINT"); c.data.foreach_set("color", (np.c_[col, np.zeros(len(col))] if col.shape[1] == 3 else col).astype("f4").ravel())
    if uv is not None: u = me.uv_layers.new(name="u"); k = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", k); u.data.foreach_set("uv", uv[k].astype("f4").ravel())
    o = bpy.data.objects.new(name, me); s.collection.objects.link(o); me.materials.append(m)
    if at: o.location = at
    return o
def mat(name, kind, col=(1, 1, 1)):
    """light comes from the points alone, as in the game's own shaders"""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; L = t.links.new; e = N("ShaderNodeEmission"); L(e.outputs[0], N("ShaderNodeOutputMaterial").inputs[0]); a = N("ShaderNodeAttribute"); a.attribute_name = "L"
    def mul(x, y, k=1.): q = N("ShaderNodeVectorMath"); q.operation = "MULTIPLY"; L(x, q.inputs[0]); L(y, q.inputs[1]); return q.outputs[0]
    if kind == "flat": e.inputs[0].default_value = (*col, 1); return m
    if kind == "sun": n = N("ShaderNodeNewGeometry"); d = N("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; d.inputs[1].default_value = Vector((-.47, .45, .76)).normalized(); L(n.outputs["Normal"], d.inputs[0]); r = N("ShaderNodeMapRange"); r.inputs[1].default_value = -1; r.inputs[3].default_value = .22; r.inputs[4].default_value = 1; L(d.outputs["Value"], r.inputs[0]); e.inputs[0].default_value = (*col, 1); L(r.outputs[0], e.inputs[1]); return m
    if kind == "snow":
        g = N("ShaderNodeNewGeometry"); z = N("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = 1.3; z.inputs["Detail"].default_value = 6; L(g.outputs["Position"], z.inputs["Vector"]); r = N("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (.72, .80, .94, 1); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].color = (1.05, 1.04, 1, 1); r.color_ramp.elements[1].position = .65; L(z.outputs["Fac"], r.inputs[0]); L(mul(a.outputs["Color"], r.outputs[0]), e.inputs[0]); e.inputs[1].default_value = 1.25 if col[0] else 1; return m
    i = N("ShaderNodeTexImage"); i.image = bpy.data.images.load(R + "Assets/Alpspace/Hub/Textures/HutTimber.png"); i.image.alpha_mode = "CHANNEL_PACKED"; wood = mul(i.outputs["Color"], a.outputs["Color"]); b = N("ShaderNodeRGBToBW"); L(i.outputs["Color"], b.inputs[0]); k = N("ShaderNodeMapRange"); k.inputs[2].default_value = .45; k.inputs[3].default_value = .55; k.inputs[4].default_value = 1.15; L(b.outputs[0], k.inputs[0]); paint = mul(a.outputs["Color"], k.outputs[0])
    def pick(over, x, y): c = N("ShaderNodeMath"); c.operation = "GREATER_THAN"; c.inputs[1].default_value = over; L(a.outputs["Alpha"], c.inputs[0]); q = N("ShaderNodeMix"); q.data_type = "RGBA"; L(c.outputs[0], q.inputs[0]); L(y, q.inputs[6]); L(x, q.inputs[7]); return q.outputs[2]
    L(pick(.75, a.outputs["Color"], pick(.25, paint, wood)), e.inputs[0]); e.inputs[1].default_value = 1.25; return m
D = np.load(W + "scene4.npz"); S = shape(); J = json.load(open(W + "shape.json")); snow, ground, wood = mat("snow", "snow"), mat("ground", "snow", (0, 0, 0)), mat("wood", "wood")
mesh("Ground", D["g"], [q for a in D["gf"].tolist() for q in ((a[0], a[1], a[2]), (a[0], a[2], a[3]))], ground, D["gc"], smooth=True); mesh("Rocks", D["rv"], D["rf"], mat("rock", "sun", (.36, .33, .31)))
tint = dict(Snow=(.80, .84, .92), Boards=(.23, .13, .07), Timber=(.26, .15, .08), Bulbs=(1, .8, .4), Stone=(.3, .3, .32)); hm = {k: mat(k, "sun", c) for k, c in tint.items()}; other = mat("other", "sun", (.35, .12, .10))
for i, n in enumerate(D["hn"]): p = D["h%d" % i]; mesh(str(n), p, np.arange(len(p)).reshape(-1, 3), next((m for k, m in hm.items() if str(n).endswith(k)), other))
v = []; f = []; n = 9
for x, y, z, h, *_ in D["trees"]:
    for a, b, w in ((.06, .5, .21), (.32, .76, .155), (.58, 1.02, .10)):
        o = len(v); v += [(x + math.cos(t) * w * h, y + a * h, z + math.sin(t) * w * h) for t in np.linspace(0, 6.283, n, False)] + [(x, y + b * h, z)]; f += [(o + i, o + n, o + (i + 1) % n) for i in range(n)]
mesh("Trees", v, f, mat("tree", "sun", (.24, .33, .36)))
for n, a in S.items():
    if n.endswith("_Far") or n in ("Board", "School"): continue
    mesh(n, a[0], a[4], snow if n in ("Run", "Edge", "Hill", "Roof", "Feet") else wood, a[2], a[3], n in ("Run", "Edge", "Hill", "Roof", "Feet"))
q = J["boards"][2]; a = S["Board"]; o = mesh("Board", a[0], a[4], wood, a[2], a[3]); o.location = (q["x"], q["z"], q["y"]); o.rotation_euler = (0, 0, -math.radians(q["yaw"]))
# three riders where their flight takes them, each with its streak
F = json.load(open(W + "flight4.json")); air = [q for q in F if q[4] > .5 and q[1] > J["lip"] - .3]; bpy.ops.import_scene.fbx(filepath=R + "Assets/Alpspace/Ride/Gear.fbx"); G = {o.name: o for o in bpy.context.selected_objects}
own = [(.05, .26, .9), (1, .42, .03), (.95, .06, .36), (.03, .6, .25), (.45, .14, .85)]
for lane, z, turn, wear in ((0, 1.8, (150, 0, 10), (.75, .05, .15)), (1, 7.5, (0, 14, 105), (.9, .85, .7)), (3, -1.5, (25, 0, 200), (.06, .2, .6))):
    k = next(i for i, q in enumerate(air) if q[1] > z); x = J["places"][lane]["x"]; e = bpy.data.objects.new("rider", None); s.collection.objects.link(e); e.location = (x, air[k][1], air[k][2] + .9); e.rotation_euler = [math.radians(t) for t in turn]
    for n, c in (("Rider", wear), ("Board_Free", (.02, .02, .03))):
        o = bpy.data.objects.new(n + str(lane), G[n].data.copy()); s.collection.objects.link(o); w0 = G[n].matrix_world.copy(); o.parent = e; o.matrix_local = w0; o.location.z -= .9; o.data.materials.clear(); o.data.materials.append(mat(n + str(lane), "sun", c))
    pts = [q for q in air[:k + 1] if q[0] > air[k][0] - .8]; m = mat("streak%d" % lane, "flat", own[lane]); m.node_tree.nodes["Emission"].inputs[1].default_value = .9; mv = []; mf = []
    for i, q in enumerate(pts): w = .06 + .20 * i / len(pts); mv += [(x, q[2] + .9 - w, q[1]), (x, q[2] + .9 + w, q[1])]
    mf = [(2 * i, 2 * i + 1, 2 * i + 3) for i in range(len(pts) - 1)] + [(2 * i, 2 * i + 3, 2 * i + 2) for i in range(len(pts) - 1)]; mesh("streak", mv, mf, m)
for o in G.values(): bpy.data.objects.remove(o)
if len(A) > 1:      # the way of every lane, from above
    sys.path.insert(0, R + "tools"); import practice_clear as C
    for i, p in enumerate(J["places"]):
        c = bpy.data.curves.new("line", "CURVE"); c.dimensions = "3D"; c.bevel_depth = .10; sp = c.splines.new("POLY"); pts = [(float(p["x"] - J["mid"] + C.middle(q[1])), q[1], q[2] + .5) for q in F[::6]]; sp.points.add(len(pts) - 1)
        for a, b in zip(sp.points, pts): a.co = (*b, 1)
        o = bpy.data.objects.new("line", c); s.collection.objects.link(o); c.materials.append(mat("line%d" % i, "flat", own[i]))
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.20, .42, .80, 1)
s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = 12; s.cycles.max_bounces = 0; s.cycles.use_denoising = False; s.render.threads_mode = "FIXED"; s.render.threads = 4; s.render.resolution_x, s.render.resolution_y = 1280, 800; s.view_settings.view_transform = "Standard"; s.render.image_settings.file_format = "JPEG"
cam = bpy.data.cameras.new("c"); cam.clip_end = 2000; cam.clip_start = .1; co = bpy.data.objects.new("c", cam); s.collection.objects.link(co); s.camera = co
for one in A[0].split(";"):
    n, *k = one.split(","); x, y, z, yaw, pitch, fov = map(float, k); a, b = math.radians(yaw), math.radians(pitch); co.location = (x, z, y); co.rotation_euler = Vector((math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), -math.sin(b))).to_track_quat("-Z", "Y").to_euler(); cam.angle = math.radians(fov); s.render.filepath = W + n + ".jpg"; bpy.ops.render.render(write_still=True); print("picture", n)
