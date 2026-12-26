"""Midnight Fair as a rider sees it, rendered in Blender while Unity is busy. blender -b output/midnight_fair/midnight_fair.blend --threads 4 --python tools/slopes/midnight_fair_look.py -- outdir name,name W H samples (lines of output/fair/shots.txt)"""
import sys, os, math, json
import bpy, numpy as np
from mathutils import Vector
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path[:0] = [R + "/tools/slopes", R + "/tools"]; D = R + "/Assets/Alpspace/Fair/"
import midnight_fair as c  # noqa: E402
a_ = sys.argv[sys.argv.index("--") + 1:]; out, only, W, H, spp = a_[0], a_[1].split(","), int(a_[2]), int(a_[3]), int(a_[4]); os.makedirs(out, exist_ok=True); sc = bpy.context.scene; B = lambda p: (-p[0], -p[2], p[1])


def backs(m, P, ou):  # FAIR_BACK=1: whatever shows its back (Unity would leave it out) is pink
    if not os.environ.get("FAIR_BACK"): return
    t = m.node_tree; g, e, x = t.nodes.new("ShaderNodeNewGeometry"), t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeMixShader"); e.inputs[0].default_value = (1, 0, .7, 1); e.inputs[1].default_value = 1.5; t.links.new(g.outputs["Backfacing"], x.inputs[0]); t.links.new(P.outputs[0], x.inputs[1]); t.links.new(e.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], ou.inputs[0])


def mat(name, two):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; N, L = t.nodes, t.links; N.clear(); T = [N.new("ShaderNodeTexImage") for _ in "12"]; T[0].image = bpy.data.images.load(D + "Trim.png", check_existing=True); T[1].image = bpy.data.images.load(D + two, check_existing=True)
    uv = N.new("ShaderNodeUVMap"); uv.uv_map = "UVMap"; ce = N.new("ShaderNodeUVMap"); ce.uv_map = "Cell"; se = N.new("ShaderNodeSeparateXYZ"); L.new(ce.outputs[0], se.inputs[0]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(se.outputs[0], mx.inputs[0])
    for k, q in enumerate(T): L.new(uv.outputs[0], q.inputs[0]); L.new(q.outputs[0], mx.inputs[6 + k])
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "Col"; sq = N.new("ShaderNodeVectorMath"); sq.operation = "MULTIPLY"; L.new(at.outputs[0], sq.inputs[0]); L.new(at.outputs[0], sq.inputs[1]); s2 = N.new("ShaderNodeVectorMath"); s2.operation = "SCALE"; s2.inputs[3].default_value = 2; L.new(sq.outputs[0], s2.inputs[0]); mu = N.new("ShaderNodeVectorMath"); mu.operation = "MULTIPLY"; L.new(mx.outputs[2], mu.inputs[0]); L.new(s2.outputs[0], mu.inputs[1])
    P = N.new("ShaderNodeBsdfPrincipled"); L.new(mu.outputs[0], P.inputs["Base Color"]); P.inputs["Roughness"].default_value = .7; L.new(mu.outputs[0], P.inputs["Emission Color"]); ml = N.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; ml.inputs[1].default_value = 1.7; L.new(se.outputs[1], ml.inputs[0]); L.new(ml.outputs[0], P.inputs["Emission Strength"]); ou = N.new("ShaderNodeOutputMaterial"); L.new(P.outputs[0], ou.inputs[0]); backs(m, P, ou); return m


def plain(name, col):
    m = bpy.data.materials.new(name); m.use_nodes = True; next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (*col, 1); backs(m, next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), next(n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL")); return m


built, yeti, snow, rock = mat("Built", "Signs.png"), mat("Yeti", "Yeti.png"), plain("Snow", (.84, .88, .93)), plain("Stone", (.12, .13, .17)); mv = json.load(open(D + "movers.json"))
for o in list(bpy.data.objects):
    n = o.name; keep = n.startswith(("Terrain_", "Near_", "Rocks_", "Trees_")) or n in [k + "Near" for k in mv]
    if o.type != "MESH" or not keep: o.hide_render = True; continue
    o.hide_render = False
    if n.startswith("Trees_"): continue
    m = snow if n.startswith("Terrain_") or n.endswith("s") else rock if n.startswith("Rocks_") else yeti if n.endswith("y") else built; o.data.materials.clear(); o.data.materials.append(m)
    k = n[:-4]
    if k in mv: o.location = B(mv[k]["at"])
s = bpy.data.lights.new("moon", "SUN"); s.energy, s.color, s.angle = 1.35, (.42, .60, 1), .03; a = bpy.data.objects.new("moon", s); a.rotation_euler = Vector(B((.5505, -.4204, -.7206))).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(a)
wd = bpy.data.worlds.new("w"); sc.world = wd; wd.use_nodes = True; b = next(n for n in wd.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (.035, .062, .16, 1)
bulbs = np.array([l[:7] for q, v in json.load(open(D + "bulbs.json")).items() if q[0].isdigit() for l in v if int(l[9]) & 1], float); pools = json.load(open(D + "lamps.json")); dg = bpy.context.evaluated_depsgraph_get()
em = bpy.data.materials.new("e"); em.use_nodes = True; t = em.node_tree; t.nodes.clear(); e = t.nodes.new("ShaderNodeEmission"); e.inputs[1].default_value = 9; at = t.nodes.new("ShaderNodeAttribute"); at.attribute_name = "Col"; t.links.new(at.outputs[0], e.inputs[0]); q = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(e.outputs[0], q.inputs[0])
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 2; sc.render.use_persistent_data = True; sc.render.threads_mode = "FIXED"; sc.render.threads = 4; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100; sc.view_settings.view_transform = "Standard"; sc.render.image_settings.file_format = "JPEG"; cd = bpy.data.cameras.new("c"); cd.angle = math.radians(88); co = bpy.data.objects.new("c", cd); sc.collection.objects.link(co); sc.camera = co; temp = []
ter = [o for o in bpy.data.objects if o.name.startswith("Terrain_")]
for row in open(R + "/output/fair/shots.txt"):
    r = row.split()
    if not r or not any(r[0].startswith(k) for k in only): continue
    z, u, up, yaw, pitch = map(float, r[1:6]); x = float(c.S.centre(z)) + u; y = None
    for o in bpy.data.objects:
        if o.hide_render or not (o.name.startswith("Terrain_") or len(r) > 6 and o.name.startswith("Near_")): continue
        ok, p, nn, _ = o.ray_cast(Vector(B((x, 900, z))), Vector((0, 0, -1)))
        if ok and (o.name.startswith("Terrain_") or nn.z > .5): y = max(p.z, -9e9 if y is None else y)
    p = np.array([x, (y or 0) + up, z]); yw, pt = math.radians(yaw), math.radians(pitch); d = np.array([math.sin(yw) * math.cos(pt), -math.sin(pt), math.cos(yw) * math.cos(pt)]); co.location = B(p); co.rotation_euler = Vector(B(d)).to_track_quat("-Z", "Y").to_euler()
    for o in temp: bpy.data.objects.remove(o)
    temp = []
    for l in sorted(pools, key=lambda l: np.linalg.norm(np.array(l[:3]) - p - d * 25))[:46]: q = bpy.data.lights.new("p", "POINT"); q.energy = l[6] * 130; q.color = l[3:6]; q.shadow_soft_size = .4; o = bpy.data.objects.new("p", q); o.location = B(l[:3]); sc.collection.objects.link(o); temp.append(o)
    near = bulbs[np.linalg.norm(bulbs[:, :3] - p, axis=1) < 420]; dist = np.linalg.norm(near[:, :3] - p, axis=1); rad = np.maximum(near[:, 6] * .8, dist * .0012); oc = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float); ctr = np.stack([-near[:, 0], -near[:, 2], near[:, 1]], 1); v = (ctr[:, None] + oc[None] * rad[:, None, None]).reshape(-1, 3); f = (np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)])[None] + np.arange(len(near))[:, None, None] * 6).reshape(-1, 3)
    me = bpy.data.meshes.new("b"); me.from_pydata(v.tolist(), [], f.tolist()); me.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.repeat(np.column_stack([near[:, 3:6], np.ones(len(near))]), 6, 0).astype(np.float32).ravel()); me.materials.append(em); o = bpy.data.objects.new("b", me); sc.collection.objects.link(o); temp.append(o); sc.render.filepath = os.path.join(out, r[0] + ".jpg"); bpy.ops.render.render(write_still=True); print("[look]", r[0], flush=True)
